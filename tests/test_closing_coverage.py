"""Closing-odds coverage fixes (9 Dec 2026): fixture-level failures, the stale budget day, the relay, per-session
coverage and the weekly CLOSING COVERAGE LOW alarm. Offline: no provider is called."""
from datetime import timedelta
import json
import math
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import pandas as pd

import closing_odds as c
import github_closing_odds as g
from odds_provider_health import OddsProviderError, alert_summary
from offline_test_case import OfflineQuotePolicyTestCase
from publish_performance import git
from tests.test_closing_odds import setup, payload
from tests.test_github_closing_odds import seeded


def not_found(*args):
    raise OddsProviderError('safe', 'HTTP_ERROR', [{'credential': 'THE_ODDS_API_KEY', 'http_status': 404}])


def remote_file(source, path):
    git(source, 'fetch', 'origin', 'main')
    return git(source, 'show', 'FETCH_HEAD:'+Path(path).as_posix(), check=False)


class FixtureFailureTests(OfflineQuotePolicyTestCase):
    def test_event_not_found_is_one_fixture_and_counts_towards_its_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row, clock = setup(root)
            first = c.collect_once(root, None, clock, fetcher=not_found)
            self.assertEqual(first['errors'][0]['category'], 'EVENT_NOT_FOUND')
            self.assertEqual(first['errors'][0]['attempts'], [{'credential': 'THE_ODDS_API_KEY', 'http_status': 404}])
            # No outage is recorded, so neither the collector nor the workflow's alert step stops the session.
            self.assertEqual(json.loads((root/'closing_odds/provider_status.json').read_text())['state'], 'AVAILABLE')
            self.assertEqual(alert_summary(root), '')
            self.assertEqual(c.load_failures(root), {c.failure_key(row): 1})
            self.assertTrue(c.pending_window(root, clock+timedelta(minutes=5), clock))
            c.collect_once(root, None, clock+timedelta(seconds=30), fetcher=not_found)
            self.assertEqual(c.load_failures(root), {c.failure_key(row): 2})
            # Two failed requests reach the per-fixture cap: no third request, and no reason to stay awake.
            third = c.collect_once(root, None, clock+timedelta(seconds=40), fetcher=lambda *a: self.fail('no request'))
            self.assertEqual((third['requests'], third['retry_cap_reached_fixtures']), (0, 1))
            self.assertFalse(c.pending_window(root, clock+timedelta(minutes=5), clock))

    def test_mismatched_response_counts_and_provider_outage_still_stops_without_counting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row, clock = setup(root)
            moved = lambda api, source, markets: {**payload(source, clock), 'commence_time': (clock+timedelta(hours=2)).isoformat()}
            result = c.collect_once(root, None, clock, fetcher=moved)
            self.assertEqual(result['errors'][0]['category'], 'COLLECTION_ERROR')
            self.assertEqual(c.load_failures(root), {c.failure_key(row): 1})
            throttled = OddsProviderError('safe', 'RATE_LIMITED', [{'credential': 'THE_ODDS_API_KEY', 'http_status': 429}])
            def throttle(*args): raise throttled
            result = c.collect_once(root, None, clock+timedelta(seconds=30), fetcher=throttle)
            self.assertEqual(result['errors'][0]['category'], 'RATE_LIMITED')
            self.assertIn('RATE_LIMITED', alert_summary(root))
            self.assertEqual(c.load_failures(root), {c.failure_key(row): 1})  # an outage is not the fixture's fault
            # Any other HTTP error is still an outage.
            server = OddsProviderError('safe', 'HTTP_ERROR', [{'credential': 'THE_ODDS_API_KEY', 'http_status': 500}])
            self.assertFalse(c.event_not_found(server))
            self.assertFalse(c.event_not_found(OddsProviderError('safe', 'HTTP_ERROR', [])))
            self.assertFalse(c.event_not_found(ValueError('404')))

    def test_failure_file_is_validated_merged_and_pruned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row, clock = setup(root)
            path = root/c.FAILED_REQUESTS; path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(['not', 'a', 'map']))
            self.assertEqual(c.load_failures(root), {})
            path.write_text(json.dumps({'a|': True, 'b|': 0, 'c|': 'x', 'd|': 2}))
            self.assertEqual(c.load_failures(root), {'d|': 2})
            old = f"1|{(clock-timedelta(days=4)).isoformat()}"
            recent = f"2|{clock.isoformat()}"
            self.assertEqual(c.merge_failures({old: 1, recent: 1}, {recent: 2, 'odd|': 1}, clock=clock),
                             {recent: 2, 'odd|': 1})

    def test_failure_counts_are_published_with_the_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, _, row, clock = seeded(tmp)
            def runner(cmd, cwd, check):
                c.collect_once(Path(cwd)/g.ROOT, None, clock, fetcher=not_found, reservation_id='id')
            g.collect(source, 'id', runner=runner, clock=lambda: clock)
            shown = remote_file(source, g.ROOT/c.FAILED_REQUESTS)
            self.assertEqual(json.loads(shown.stdout), {c.failure_key(row): 1})
            budget = json.loads(remote_file(source, g.BUDGET).stdout)
            self.assertEqual((budget['requests'], budget['reservations']['id']['status']), (1, 'complete'))


class StaleBudgetDayTests(OfflineQuotePolicyTestCase):
    def test_budget_file_from_an_earlier_day_resets_to_a_full_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp); root = base/g.ROOT; root.mkdir(); row, clock = setup(root)
            earlier = (clock-timedelta(days=2)).date().isoformat()
            g.write(base/g.BUDGET, {'date': earlier, 'requests': 100, 'daily_request_cap': 100,
                                    'reservations': {'old': {'allowance': 100, 'used': 100, 'status': 'reserved'}}})
            assessment = g.plan(base, clock)
            self.assertEqual((assessment['ready'], assessment['daily_allowance_remaining']), (True, 100))
            state, amount = g.reserve(g.read(base/g.BUDGET), 'today', clock, 10)
            self.assertEqual((state['date'], state['requests'], amount), (clock.date().isoformat(), 10, 10))
            self.assertEqual(set(state['reservations']), {'today'})
            g.write(base/g.BUDGET, state)
            result = c.collect_once(root, None, clock, fetcher=lambda *a: payload(row, clock), reservation_id='today')
            self.assertEqual((result['written'], result['reservation_used']), (1, 1))
            # The earlier day's leftover reservation is never spent today.
            with self.assertRaises(ValueError):
                c.collect_once(root, None, clock, reservation_id='old')

    def test_collector_stops_cleanly_when_its_reservation_day_ends(self):
        with tempfile.TemporaryDirectory() as tmp, patch('api_key_config.load_api_keys'),\
                patch.dict(os.environ, {'THE_ODDS_API_KEY': 'dummy'}),\
                patch('football_value_pipeline_v2_standalone.TheOddsAPI') as api,\
                patch.object(c, 'collect_once', return_value={'requests': 0, 'reason': c.RESERVATION_DAY_ENDED}) as once,\
                patch.object(c.time, 'sleep') as sleep:
            api.KEY_ENV_NAMES = ('THE_ODDS_API_KEY',)
            self.assertEqual(c.main(['--root', tmp, '--watch', '--api-key-source', 'environment',
                                     '--budget-reservation', 'id']), 0)
            once.assert_called_once(); sleep.assert_not_called()


class RelayTests(OfflineQuotePolicyTestCase):
    def test_session_stands_by_for_a_later_kickoff_and_reports_relay(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, _, row, observed = seeded(tmp)
            start = g.utc(row['kickoff_utc'])-timedelta(hours=7); elapsed = [0]; published = []
            clock = lambda: start+timedelta(seconds=elapsed[0])
            def sleep(seconds): elapsed[0] += seconds
            # Before: nothing within the session's own five hours ends it at once.
            self.assertFalse(g.plan(source, start, horizon_hours=5)['ready'])
            result = g.standby(source, 'session', hours=1, poll_seconds=60, clock=clock, monotonic=lambda: elapsed[0],
                               sleep=sleep, collector=lambda *a, **k: self.fail('no collection yet'),
                               lookahead_hours=24, publisher=lambda repo, record: published.append(record) or True)
            self.assertEqual(result, {'reason': 'STANDBY_SESSION_COMPLETE', 'collection_groups': 0, 'relay': True})
            self.assertEqual(elapsed[0], 3600)
            self.assertEqual(published, [])  # nothing was due and nothing collected
            # Nothing within the look-ahead: the session ends at once and starts no next run.
            far = g.standby(source, 'far', hours=1, clock=lambda: start-timedelta(hours=20), sleep=lambda _: None,
                            lookahead_hours=24, publisher=lambda *a: self.fail('nothing to publish'))
            self.assertEqual(far['reason'], 'NO_UPCOMING_FIXTURES')
            self.assertNotIn('relay', far)
            for hours, lookahead in [(5, 4), (5, 25)]:
                with self.assertRaises(ValueError):
                    g.standby(source, 'id', hours=hours, lookahead_hours=lookahead)

    def test_cli_writes_relay_output_and_plan_uses_the_look_ahead(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp); root = base/g.ROOT; root.mkdir(); row, clock = setup(root)
            output = base/'output'
            with patch.dict(os.environ, {'GITHUB_OUTPUT': str(output)}):
                for relay in (True, False):
                    with patch.object(g, 'standby', return_value={'reason': 'STANDBY_SESSION_COMPLETE', 'relay': relay}) as standby:
                        g.main(['standby', '--reservation-id', 'id', '--standby-hours', '5', '--lookahead-hours', '24'])
                        self.assertEqual(standby.call_args.kwargs['lookahead_hours'], 24)
            self.assertEqual(output.read_text().splitlines(), ['relay=true', 'relay=false'])
            with patch.object(g, 'plan', return_value={'ready': False, 'reason': 'NO_UPCOMING_FIXTURES'}) as plan:
                g.main(['plan', '--repo', str(base), '--standby-hours', '5', '--lookahead-hours', '24'])
                self.assertEqual(plan.call_args.kwargs['horizon_hours'], 24)


class SessionCoverageTests(OfflineQuotePolicyTestCase):
    def test_session_logs_and_publishes_picks_due_against_quotes_captured(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, _, row, observed = seeded(tmp)
            kick = g.utc(row['kickoff_utc']); start = kick-timedelta(minutes=30); elapsed = [0]
            clock = lambda: start+timedelta(seconds=elapsed[0])
            def sleep(seconds): elapsed[0] += seconds
            def collector(repo, reservation_id, clock):
                def runner(cmd, cwd, check):
                    elapsed[0] = (kick-timedelta(minutes=6)-start).total_seconds()
                    c.collect_once(Path(cwd)/g.ROOT, None, clock(), fetcher=lambda *a: payload(row, clock()),
                                   reservation_id=reservation_id)
                g.collect(repo, reservation_id, runner=runner, clock=clock)
            summary = Path(tmp)/'summary.md'
            with patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(summary), 'GITHUB_RUN_ID': '42'}):
                g.standby(source, 'session', hours=1, poll_seconds=60, clock=clock, monotonic=lambda: elapsed[0],
                          sleep=sleep, collector=collector)
            lines = remote_file(source, g.COVERAGE_LOG).stdout.splitlines()
            record = json.loads(lines[-1])
            self.assertEqual((record['picks_due'], record['picks_with_pinnacle_quote'], record['picks_complete']), (1, 1, 1))
            self.assertEqual((record['run_id'], record['collection_groups'], record['session_end']),
                             ('42', 1, 'NO_UPCOMING_FIXTURES'))  # it ends once the kickoff has passed
            self.assertIn('1 of 1 pick fixtures due have a Pinnacle quote', summary.read_text())
            artifact = json.loads((source/'workflow_artifacts/closing-odds-recovery/session_coverage.json').read_text())
            self.assertEqual(artifact, record)

    def test_missing_quotes_are_listed_and_logging_never_hides_the_outcome(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row, clock = setup(root)
            kick = g.utc(row['kickoff_utc'])
            coverage = c.session_coverage(root, kick-timedelta(hours=1), kick)
            self.assertEqual((coverage['picks_due'], coverage['picks_with_pinnacle_quote']), (1, 0))
            self.assertEqual(coverage['missing'][0]['odds_event_id'], row['odds_event_id'])
            self.assertEqual(c.session_coverage(root, kick, kick+timedelta(hours=1))['picks_due'], 0)
            self.assertIn('- missing: ', g.coverage_markdown({**coverage, 'session_end': 'X', 'collection_groups': 0}))
        with tempfile.TemporaryDirectory() as tmp:
            source, _, row, observed = seeded(tmp)
            kick = g.utc(row['kickoff_utc'])
            with patch.object(c, 'session_coverage', side_effect=RuntimeError('boom')):
                self.assertIsNone(g.log_coverage(source, source, kick, kick, 0, None, lambda *a: True))
            # A failed publication leaves the line in the artifact with a warning.
            with patch.object(g, 'refresh'):
                record = g.log_coverage(source, source/'.', kick-timedelta(hours=1), kick, 0, None, lambda *a: False)
            self.assertEqual((record['picks_due'], record['session_end']), (1, 'SESSION_FAILED'))

    def test_coverage_publication_retries_a_lost_push(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, _, _, _ = seeded(tmp)
            original = g.commit_push; calls = []
            def lose_first(*args):
                calls.append(1)
                return False if len(calls) == 1 else original(*args)
            with patch.object(g, 'commit_push', side_effect=lose_first):
                self.assertTrue(g.publish_coverage(source, {'picks_due': 1}))
            self.assertEqual(len(calls), 2)
            self.assertEqual(remote_file(source, g.COVERAGE_LOG).stdout, '{"picks_due": 1}\n')
            with patch.object(g, 'commit_push', return_value=False):
                self.assertFalse(g.publish_coverage(source, {'picks_due': 2}, attempts=1))


def pick(day, close, status='WON', market='Asian Handicap Home -0.5', home='A'):
    return {'kickoff_utc': f'2026-12-0{day}T15:00:00+00:00', 'home_team': home, 'away_team': 'B', 'market': market,
            'result_status': status, 'pinnacle_close_win_share': close}


class CoverageAlarmTests(OfflineQuotePolicyTestCase):
    def test_share_of_graded_picks_with_a_pinnacle_close(self):
        clock = g.utc('2026-12-09T12:00:00+00:00')
        master = [pick(3, 0.5), pick(3, ''), pick(3, 0.5, home='C'), pick(4, 0.5, home='D'),  # A twice: two runs
                  pick(9, '', status=''),                              # not graded yet
                  pick(1, '', home='E')]                               # before the window (2 Dec 12:00 onwards)
        cagey = [pick(5, float('nan')), pick(5, 0.4, home='F'), pick(6, None, home='G')]
        result = c.close_coverage({'master': master, 'cagey tier': cagey}, clock)
        self.assertEqual(result['lists']['master'], {'graded': 3, 'with_close': 3, 'share': 1.0})
        self.assertEqual(result['lists']['cagey tier']['with_close'], 1)
        self.assertEqual((result['graded'], result['with_close']), (6, 4))
        self.assertTrue(math.isclose(result['share'], 4/6))
        self.assertEqual((result['low'], result['status']), (True, c.COVERAGE_ALARM))
        self.assertIn('4 of 6 graded master and cagey picks', result['message'])
        fine = c.close_coverage({'master': master}, clock)
        self.assertEqual((fine['low'], fine['status']), (False, 'OK'))
        empty = c.close_coverage({'master': [], 'cagey tier': []}, clock)
        self.assertEqual((empty['status'], empty['share'], empty['low']), ('NO_GRADED_PICKS', None, False))
        self.assertIn('No graded', empty['message'])

    def test_weekly_report_and_pipeline_health_carry_the_alarm(self):
        import pipeline_health
        import price_edge_tracking as pet
        clock = g.utc('2026-12-09T12:00:00+00:00')
        low = c.close_coverage({'master': [pick(3, '')], 'cagey tier': [pick(4, 0.5)]}, clock)
        # A real weekly price-edge summary, frozen (the review of 13 Dec 2026 20:34 UTC): the committed summary.json is
        # rewritten by every capture, so reading it made this test depend on whatever the last run wrote.
        frozen = Path(__file__).with_name('fixtures')/'price_edge_summary_2026-12-13.json'
        summary = {k: v for k, v in json.loads(frozen.read_text(encoding='utf-8')).items() if k != 'closing_coverage'}
        text = pet.report({**summary, 'closing_coverage': low})
        self.assertIn(f'> **{c.COVERAGE_ALARM}**: 1 of 2 graded', text.split('## ')[0])
        self.assertIn('Closing coverage: 1 of 2 graded', text)
        ok = c.close_coverage({'master': [pick(3, 0.5)]}, clock)
        self.assertNotIn(c.COVERAGE_ALARM, pet.report({**summary, 'closing_coverage': ok}))
        self.assertNotIn('Closing coverage:', pet.report(summary))  # earlier summaries render as before
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); folder = root/pet.OUTPUT_DIR; folder.mkdir(parents=True)
            pd.DataFrame([pick(3, '')]).to_csv(folder/pet.GRADED_FILES['new'], index=False)
            pd.DataFrame([pick(4, 0.5), pick(5, 0.5, home='F')]).to_csv(folder/'cagey_tier_picks.csv', index=False)
            health = pipeline_health.closing_coverage(root, clock)
            self.assertEqual((health['graded'], health['with_close'], health['status']), (3, 2, c.COVERAGE_ALARM))
            self.assertEqual(pipeline_health.closing_coverage(Path(tmp)/'none', clock)['status'], 'NO_GRADED_PICKS')
