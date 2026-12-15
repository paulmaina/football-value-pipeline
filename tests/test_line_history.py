"""The Pinnacle price history (line_history.py): parsing, de-duplication, the budget skip, drops, the plan step's
window (8 hours before a UTC day's first kickoff to its last), the relay, the duplicate-hour skip, the retry, the
coverage log and LINE HISTORY COVERAGE LOW, the derived table and the Heads-up's use of the recorded opening price.

Temporary folders only: nothing reads or writes the live line_history/, usage log or pipeline_health.json.

Every response is mocked; no request reaches a provider and no real key is used.
"""
from __future__ import annotations

from offline_test_case import OfflineQuotePolicyTestCase
from datetime import datetime, timedelta, timezone
import copy
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import requests

import line_history as lh
import odds_provider as op
from test_odds_provider import COMMITTED, KEYS, SPEC, Clock, KitSession, kit_board, response

ROOT = Path(lh.__file__).resolve().parent
NOW = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
KICKOFF = NOW + timedelta(days=2)
NAMES = {'EPL': 'Premier League'}


def config(**changes):
    data = lh.load_config()
    data.update(changes)
    return data


def board(**spec_changes):
    spec = copy.deepcopy(SPEC)
    spec.update(spec_changes)
    payload = kit_board(KICKOFF, spec)
    for event in payload['events']:
        event['last'] = 7  # each event's own change stamp, as on the live board
    return payload


class Drops:
    """A pinnodds session that serves the board through kit_board's replies and /api/drops by URL."""

    def __init__(self, board_payload, drops_payload, *, drops_status=200):
        self.board, self.drops, self.status, self.calls = board_payload, drops_payload, drops_status, []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append({'url': url, 'params': params, 'headers': headers})
        if url.endswith('/api/drops'):
            return response(self.status, self.drops)
        return response(200, self.board, headers={'X-Data-Status': 'fresh'})


def router(pinnapi, pinnodds, clock=None, seed=()):
    return op.OddsProviderRouter(op.load_config(COMMITTED), clock=clock or Clock(NOW), aliases={},
                                 sessions={'pinnapi': pinnapi, 'pinnodds': pinnodds}, seed=seed)


class LineHistoryCase(OfflineQuotePolicyTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        (self.repo / '.github' / 'workflows').mkdir(parents=True)
        self.keys = patch.dict(os.environ, KEYS)
        self.keys.start()

    def tearDown(self):
        self.keys.stop()
        self.temp.cleanup()

    def rows(self, payload, at=NOW, provider='pinnapi', status='fresh'):
        return lh.board_rows(payload, provider=provider, data_status=status, fetched_at=at, config=config(),
                             leagues=op.load_config(COMMITTED)['leagues'], aliases={}, names=NAMES)

    def run_once(self, pinnapi, pinnodds=None, clock=None, records=()):
        clock = clock or Clock(NOW)
        r = router(pinnapi, pinnodds or KitSession(board()), clock=clock)
        return lh.record(self.repo, router=r, clock=clock, records=list(records), names=NAMES), r


class ParsingTest(LineHistoryCase):
    def test_every_line_of_a_configured_fixture_with_limit_version_and_main(self):
        rows, fixtures = self.rows(board())
        self.assertEqual(len(fixtures), 1)  # the corner child and the other league are never fixtures
        by = {(r['market'], r['line']): r for r in rows}
        self.assertEqual(sorted(by), sorted([('1X2', '')] + [('AH', f'{k:g}') for k in SPEC['spreads']]
                                            + [('OU', f'{k:g}') for k in SPEC['totals']]))
        self.assertEqual((by[('1X2', '')]['home'], by[('1X2', '')]['draw'], by[('1X2', '')]['away']), SPEC['ml'])
        self.assertEqual((by[('AH', '-0.25')]['home'], by[('AH', '-0.25')]['away']), SPEC['spreads'][-0.25])
        self.assertEqual(by[('OU', '2.5')]['max_limit'], 1000)
        self.assertEqual([k for k, r in by.items() if r['main']], [('1X2', ''), ('AH', '-0.25'), ('OU', '2.5')])
        self.assertTrue(all(r['version'] == '7' for r in rows))  # the event's change stamp (no line_meta on boards)
        self.assertTrue(all(r['data_status'] == 'fresh' and r['provider'] == 'pinnapi' for r in rows))

    def test_fixture_key_is_the_performance_key(self):
        from performance_tracking import fixture_key
        _, fixtures = self.rows(board())
        item = fixtures[0]
        self.assertEqual(item['fixture_key'], fixture_key({'league': 'Premier League', 'home_team': 'Arsenal',
                                                           'away_team': 'Chelsea', 'kickoff_utc': item['kickoff_utc']}))

    def test_line_version_wins_when_the_board_carries_one(self):
        payload = board()
        payload['events'][0]['periods']['num_0']['spreads']['-0.5']['version'] = 3800718797
        rows, _ = self.rows(payload)
        self.assertEqual({r['line']: r['version'] for r in rows if r['market'] == 'AH'}['-0.5'], '3800718797')

    def test_only_fixtures_within_the_look_ahead(self):
        far = kit_board(NOW + timedelta(days=8))
        past = kit_board(NOW - timedelta(minutes=1))
        self.assertEqual(self.rows(far), ([], []))
        self.assertEqual(self.rows(past), ([], []))


class DeduplicationTest(LineHistoryCase):
    def test_unchanged_rows_skipped_changed_and_withdrawn_recorded(self):
        first, fixtures = self.rows(board())
        state = lh.latest_state(first)
        same, _ = self.rows(board(), at=NOW + timedelta(hours=1))
        self.assertEqual(lh.changes(same, fixtures, state, fetched_at=NOW, provider='pinnapi', data_status='fresh'), [])
        # A new event stamp with the same prices is still unchanged; one moved price is one row, whatever the stamp.
        moved = board(spreads={-0.5: (2.12, 1.80), -0.25: (1.85, 2.07), -0.75: (2.40, 1.62)})
        moved['last'] = 8
        for event in moved['events']:
            event['last'] = 8
        later, fixtures2 = self.rows(moved, at=NOW + timedelta(hours=1))
        out = lh.changes(later, fixtures2, state, fetched_at=NOW + timedelta(hours=1), provider='pinnapi',
                         data_status='fresh')
        self.assertEqual([(r['market'], r['line']) for r in out], [('AH', '-0.5')])
        # A line that leaves the board is recorded once as withdrawn.
        gone = board(totals={2.5: (1.95, 1.95), 1.5: (1.30, 3.60), 3.5: (3.10, 1.38)})
        rows3, fixtures3 = self.rows(gone, at=NOW + timedelta(hours=2))
        out = lh.changes(rows3, fixtures3, state, fetched_at=NOW + timedelta(hours=2), provider='pinnapi',
                         data_status='fresh')
        self.assertEqual([(r['market'], r['line'], r['status']) for r in out], [('OU', '2.75', 'withdrawn')])
        state = lh.latest_state(first + out)
        self.assertEqual(lh.changes(rows3, fixtures3, state, fetched_at=NOW, provider='pinnapi', data_status=''), [])

    def test_a_main_line_change_is_recorded_even_with_the_same_version(self):
        first, fixtures = self.rows(board())
        payload = board(spreads={-0.5: (1.95, 1.95), -0.25: (1.85, 2.07), -0.75: (2.40, 1.62)})
        for item in payload['events'][0]['periods']['num_0']['spreads'].values():
            item.pop('is_alternate')
        rows, _ = self.rows(payload)
        out = lh.changes(rows, fixtures, lh.latest_state(first), fetched_at=NOW, provider='pinnapi', data_status='')
        self.assertIn(('AH', '-0.5'), [(r['market'], r['line']) for r in out])
        self.assertTrue(next(r for r in out if r['line'] == '-0.5')['main'])

    def test_files_are_deterministic_gzip_and_round_trip(self):
        rows, _ = self.rows(board())
        data = lh.gzip_csv(rows, lh.COLUMNS)
        self.assertEqual(data, lh.gzip_csv(rows, lh.COLUMNS))
        self.assertEqual(data[4:8], b'\0\0\0\0')  # mtime 0
        self.assertNotIn(b'\r\n', gzip.decompress(data))
        path = self.repo / 'x_20261209T100000Z.csv.gz'
        path.write_bytes(data)
        back = lh.read_gzip_csv(path)
        self.assertEqual(len(back), len(rows))
        self.assertEqual(back[0]['main'], '1')
        self.assertEqual(lh.stamp_of(path), NOW)


class RecordTest(LineHistoryCase):
    def test_first_snapshot_is_the_opening_and_an_unchanged_board_writes_no_lines(self):
        pinnapi = KitSession(board())
        drops = Drops(board(), {'drops': []})
        outcome, r = self.run_once(pinnapi, drops)
        self.assertEqual(outcome['outcome'], 'RECORDED')
        self.assertEqual(outcome['new_fixtures'], 1)
        lines = lh.files(self.repo / lh.ROOT)
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0].parent.name, '2026-12')
        tracked = json.loads((self.repo / lh.ROOT / 'tracked.json').read_text(encoding='utf-8'))
        self.assertEqual(len(tracked['fixtures']), 1)
        # The usage line carries the router's kit counts: the shared daily counter.
        record = outcome['usage_record']
        self.assertEqual(record['workflow'], 'line-history')
        self.assertEqual(record['odds_provider']['providers']['pinnapi']['requests_by_utc_day'], {'2026-12-09': 1})
        self.assertEqual(record['odds_provider']['providers']['pinnodds']['requests_by_utc_day'], {'2026-12-09': 1})
        self.assertEqual(record['odds_provider']['providers']['the-odds-api']['requests'], 0)
        clock = Clock(NOW + timedelta(hours=1))
        again, _ = self.run_once(KitSession(board()), Drops(board(), {'drops': []}), clock=clock)
        self.assertEqual(again['rows_recorded'], 0)
        self.assertEqual(again['new_fixtures'], 0)
        self.assertEqual(len(lh.files(self.repo / lh.ROOT)), 1)

    def test_one_board_request_pinnodds_after_pinnapi_fails_never_the_odds_api(self):
        pinnapi = KitSession(board(), response(503, {'error': 'down'}))
        pinnodds = Drops(board(), {'drops': []})
        outcome, r = self.run_once(pinnapi, pinnodds)
        self.assertEqual(outcome['provider'], 'pinnodds')
        self.assertEqual(len(pinnapi.calls), 1)
        self.assertEqual([c['url'].rsplit('/', 1)[-1] for c in pinnodds.calls], ['fixtures', 'drops'])
        self.assertEqual(r.state['the-odds-api'].requests_by_day, {})

    def test_no_board_when_both_kit_providers_fail_or_are_empty(self):
        empty = {'events': [], 'last': 1}
        outcome, r = self.run_once(KitSession(empty), KitSession(board(), response(503, {})))
        self.assertEqual(outcome['outcome'], 'NO_BOARD')
        self.assertEqual(outcome['written'], [])
        self.assertIn('pinnapi: empty', outcome['detail'])
        self.assertEqual(outcome['usage_record']['line_history']['outcome'], 'NO_BOARD')

    def test_no_usage_line_when_no_request_was_made(self):
        with patch.dict(os.environ, {'PINNAPI_API_KEY': '', 'PINNODDS_API_KEY': ''}):
            outcome, _ = self.run_once(KitSession(board()), KitSession(board()))
        self.assertEqual(outcome['outcome'], 'NO_BOARD')
        self.assertNotIn('usage_record', outcome)

    def test_budget_skip_makes_no_request(self):
        records = [{'workflow': 'scheduled-forecasts', 'odds_provider': {'providers': {
            'pinnapi': {'requests': 100, 'requests_by_utc_day': {'2026-12-09': 100}},
            'pinnodds': {'requests': 49, 'requests_by_utc_day': {'2026-12-09': 49}}}}}]
        pinnapi = KitSession(board())
        outcome, _ = self.run_once(pinnapi, records=records)
        self.assertEqual(outcome['outcome'], 'BUDGET_SKIP')
        self.assertEqual(pinnapi.calls, [])
        self.assertNotIn('usage_record', outcome)
        self.assertEqual(outcome['budget']['projected'], 151)

    def test_budget_keeps_room_for_forecast_runs_later_today(self):
        (self.repo / '.github/workflows/scheduled-forecasts.yml').write_text(
            "on:\n  schedule:\n    - cron: '45 5 * * *'\n    - cron: '0 18 * * *'\n", encoding='utf-8')
        records = [{'workflow': 'scheduled-forecasts', 'odds_provider': {'providers': {
            'pinnapi': {'requests': 3, 'requests_by_utc_day': {'2026-12-08': 3}}}}}]
        result = lh.budget(records, NOW, config(), this_run=2, workflows_dir=self.repo / '.github/workflows')
        self.assertEqual((result['used_today'], result['forecast_runs_later_today'], result['forecast_reserve']),
                         (0, 1, 3))
        self.assertTrue(result['within_cap'])
        tight = lh.budget(records, NOW, config(daily_request_cap=4), this_run=2,
                          workflows_dir=self.repo / '.github/workflows')
        self.assertFalse(tight['within_cap'])

    def test_drops_kept_for_tracked_fixtures_and_deduplicated(self):
        drop = {'event_id': int(SPEC['kit_id']), 'market': 'spread', 'period': 0, 'side': 'home', 'points': -0.5,
                'from': 2.08, 'to': 1.98, 'drop_pct': 4.8}
        other = {**drop, 'event_id': 1}
        pinnodds = Drops(board(), {'total': 2, 'drops': [drop, other]})
        outcome, _ = self.run_once(KitSession(board()), pinnodds)
        self.assertEqual(outcome['drops']['new'], 1)
        params = next(c['params'] for c in pinnodds.calls if c['url'].endswith('/api/drops'))
        self.assertEqual(params, {'mode': 'prematch', 'sport_id': 1, 'min_drop_pct': 2, 'max_age_sec': 10800})
        self.assertNotIn('x-portal-apikey', next(c['headers'] for c in pinnodds.calls if c['url'].endswith('drops')))
        again, _ = self.run_once(KitSession(board()), Drops(board(), {'drops': [drop]}),
                                 clock=Clock(NOW + timedelta(minutes=15)))
        self.assertEqual(again['drops']['new'], 0)
        self.assertEqual(len(lh.files(self.repo / lh.ROOT, 'drops')), 1)

    def test_a_failed_drops_request_never_fails_the_run(self):
        outcome, r = self.run_once(KitSession(board()), Drops(board(), {}, drops_status=500))
        self.assertEqual(outcome['outcome'], 'RECORDED')
        self.assertEqual(outcome['drops']['status'], 'error')
        self.assertEqual(r.state['pinnodds'].failures, {'error': 1})


def usage(at, outcome='RECORDED', workflow='line-history'):
    """A usage-log line as a line-history run writes it (only the fields the plan and coverage read)."""
    return {'workflow': workflow, 'recorded_at_utc': lh.iso(at),
            'line_history': {'outcome': outcome, 'fetched_at_utc': lh.iso(at)}}


class PlanTest(LineHistoryCase):
    def plan(self, when, kickoffs=(), event='schedule', forecast=(), records=(), **kinds):
        self.write_kickoffs(kickoffs, forecast)
        return lh.plan(self.repo, when, event=event, records=list(records), **kinds)

    def write_kickoffs(self, kickoffs=(), forecast=()):
        root = self.repo / lh.ROOT
        root.mkdir(parents=True, exist_ok=True)
        (root / 'tracked.json').write_text(json.dumps({'fixtures': [
            {'fixture_key': f'k{i}', 'kickoff_utc': lh.iso(k)} for i, k in enumerate(kickoffs)]}), encoding='utf-8')
        raw = self.repo / 'football_output_v2' / 'raw'
        raw.mkdir(parents=True, exist_ok=True)
        (raw / 'all_leagues_predictions.csv').write_text(
            'league,kickoff_utc\n' + ''.join(f'Premier League,{lh.iso(k)}\n' for k in forecast), encoding='utf-8')

    def test_window_runs_from_eight_hours_before_the_first_kickoff_to_the_last(self):
        first = NOW.replace(hour=12, minute=30)
        day = [first, first + timedelta(hours=5), first + timedelta(hours=7)]  # 12:30, 17:30, 19:30
        self.assertEqual(self.plan(NOW.replace(hour=3, minute=59), day)['reason'], 'OUTSIDE_WINDOW')
        # The window opens at 04:30; its first hour slot is 04:00.
        result = self.plan(NOW.replace(hour=4), day)
        self.assertEqual((result['ready'], result['reason'], result['window_opens_utc'],
                          result['window_last_kickoff_utc']),
                         (True, 'INSIDE_WINDOW', lh.iso(first - timedelta(hours=8)), lh.iso(day[-1])))
        # It no longer closes at the first kickoff: every hour until the last kickoff records.
        self.assertTrue(self.plan(first + timedelta(hours=1), day)['ready'])
        self.assertTrue(self.plan(NOW.replace(hour=19, minute=29), day)['ready'])
        self.assertEqual(self.plan(NOW.replace(hour=19, minute=30), day)['reason'], 'OUTSIDE_WINDOW')
        self.assertFalse(self.plan(NOW.replace(hour=20), day)['ready'])
        window = lh.day_windows(day, config())[0]
        self.assertEqual((window['slots'][0], window['slots'][-1], len(window['slots'])),
                         (NOW.replace(hour=4), NOW.replace(hour=19), 16))
        self.assertEqual(self.plan(NOW.replace(hour=3), event='workflow_dispatch')['reason'], 'MANUAL')
        self.assertEqual(lh.plan(self.repo, NOW, config=config(enabled=False), records=[])['reason'], 'DISABLED')

    def test_a_day_with_one_match_records_its_eight_hours(self):
        kick = NOW.replace(hour=20)
        self.assertEqual(len(lh.day_windows([kick], config())[0]['slots']), 8)  # 12:00 .. 19:00
        self.assertFalse(self.plan(NOW.replace(hour=11, minute=59), [kick])['ready'])
        self.assertTrue(self.plan(NOW.replace(hour=12), [kick])['ready'])
        self.assertTrue(self.plan(NOW.replace(hour=19, minute=59), [kick])['ready'])
        self.assertFalse(self.plan(kick, [kick])['ready'])

    def test_a_late_last_kickoff_and_the_next_days_window_before_midnight(self):
        day = [NOW.replace(hour=14), NOW.replace(hour=23, minute=30)]
        slots = lh.day_windows(day, config())[0]['slots']
        self.assertEqual((slots[0], slots[-1], len(slots)), (NOW.replace(hour=6), NOW.replace(hour=23), 18))
        self.assertTrue(self.plan(NOW.replace(hour=23, minute=10), day)['ready'])
        self.assertFalse(self.plan(NOW.replace(hour=23, minute=40), day)['ready'])
        # The next UTC day's 02:00 kickoff opens its window at 18:00 today: 23:40 records for it.
        early = (NOW + timedelta(days=1)).replace(hour=2)
        result = self.plan(NOW.replace(hour=23, minute=40), day + [early])
        self.assertEqual((result['ready'], result['window_day']), (True, early.date().isoformat()))

    def test_the_latest_forecast_opens_a_window_for_fixtures_not_tracked_yet(self):
        first = NOW.replace(hour=15)
        self.assertFalse(self.plan(first - timedelta(hours=2))['ready'])
        self.assertTrue(self.plan(first - timedelta(hours=2), forecast=[first])['ready'])

    def test_an_hour_slot_already_recorded_is_skipped(self):
        day = [NOW.replace(hour=18)]
        done = [usage(NOW.replace(hour=13, minute=4))]
        # A scheduled backup start in an hour a relay run already recorded: skipped, no request.
        self.assertEqual(self.plan(NOW.replace(hour=13, minute=40), day, records=done)['reason'],
                         'SLOT_ALREADY_RECORDED')
        self.assertTrue(self.plan(NOW.replace(hour=14), day, records=done)['ready'])
        # A run that got no board leaves the slot open; another workflow's line never counts.
        open_ = [usage(NOW.replace(hour=13, minute=4), 'NO_BOARD'), usage(NOW.replace(hour=13), workflow='x')]
        self.assertTrue(self.plan(NOW.replace(hour=13, minute=40), day, records=open_)['ready'])
        # A plain manual start always records.
        self.assertTrue(self.plan(NOW.replace(hour=13, minute=40), day, records=done,
                                  event='workflow_dispatch')['ready'])

    def test_a_retry_records_only_when_its_slot_holds_no_snapshot(self):
        day = [NOW.replace(hour=18)]
        at = NOW.replace(hour=13, minute=20)
        failed = self.plan(at, day, event='workflow_dispatch', retry_of='42', records=[usage(at, 'NO_BOARD')])
        self.assertEqual((failed['kind'], failed['ready']), ('retry', True))
        published = self.plan(at, day, event='workflow_dispatch', retry_of='42', records=[usage(at)])
        self.assertEqual((published['kind'], published['reason']), ('retry', 'SLOT_ALREADY_RECORDED'))
        # A relay or retry follows the window like a scheduled start, unlike a plain manual one.
        self.assertEqual(self.plan(NOW.replace(hour=3), day, event='workflow_dispatch', relay_of='41')['reason'],
                         'OUTSIDE_WINDOW')

    def test_relay_hands_off_to_the_next_hour_inside_a_window(self):
        day = [NOW.replace(hour=12, minute=30), NOW.replace(hour=20, minute=30)]
        self.write_kickoffs(day)
        hand_off = lambda when, **kw: lh.next_relay(self.repo, when, **kw)
        self.assertEqual(hand_off(NOW.replace(hour=10, minute=3)), NOW.replace(hour=11))
        self.assertEqual(hand_off(NOW.replace(hour=19, minute=3)), NOW.replace(hour=20))  # 20:00 < 20:30
        self.assertIsNone(hand_off(NOW.replace(hour=20, minute=3)))  # the window ends at the last kickoff
        # A start in the hour before the window opens (04:30; slot 04:00) starts the chain.
        self.assertEqual(hand_off(NOW.replace(hour=3, minute=50)), NOW.replace(hour=4))
        # Earlier that day it starts a waiting hop instead (until 15 Dec 2026 nothing started the window).
        self.assertEqual(hand_off(NOW.replace(hour=1)), NOW.replace(hour=2, minute=10))
        self.assertIsNone(hand_off(NOW.replace(hour=10), config=config(enabled=False)))

    def test_relay_hops_towards_a_window_opening_within_24_hours(self):
        # Kickoff 17:30 on the 18th: the window opens at 09:30, its first hour slot is 09:00.
        kick = NOW.replace(hour=17, minute=30) + timedelta(days=3)
        opens = kick - timedelta(hours=8)
        self.write_kickoffs([kick])
        hand_off = lambda when: lh.next_relay(self.repo, when)
        self.assertIsNone(hand_off(opens - timedelta(hours=24, seconds=1)))
        first = opens - timedelta(hours=24)
        self.assertEqual(hand_off(first), first + timedelta(minutes=70))
        # The last hop ends on the first hour slot, never after it.
        self.assertEqual(hand_off(opens - timedelta(minutes=100)), opens - timedelta(minutes=30))
        # After a day's last kickoff the chain goes on to the next day's window; with none near, it ends.
        self.assertIsNone(hand_off(kick + timedelta(minutes=1)))
        tomorrow = kick + timedelta(hours=19)  # 12:30 the next day: opens 04:30
        self.write_kickoffs([kick, tomorrow])
        self.assertEqual(hand_off(kick + timedelta(minutes=1)), kick + timedelta(minutes=71))

    def test_a_chain_started_a_day_ahead_records_every_hour_of_the_window_and_nothing_before_it(self):
        kicks = [NOW.replace(hour=17, minute=30) + timedelta(days=3), NOW.replace(hour=19, minute=45) + timedelta(days=3)]
        window = lh.day_windows(kicks, config())[0]
        when, done, waits = window['opens'] - timedelta(hours=23), [], []
        while when is not None:
            result = self.plan(when, kicks, event='workflow_dispatch', relay_of='1', records=done)
            if result['ready']:
                done.append(usage(when))
            else:
                self.assertEqual(result['reason'], 'OUTSIDE_WINDOW')  # a waiting hop: no record step, no request
            ended = when + timedelta(seconds=40)
            when = lh.next_relay(self.repo, ended)
            if when is not None:
                waits.append(when - ended)
        self.assertEqual(lh.recorded_slots(done), set(window['slots']))
        self.assertEqual(len(done), len(window['slots']))
        self.assertLessEqual(max(waits), timedelta(minutes=70))

    def start(self, when, kickoffs, runs=(), error=None, **kwargs):
        calls = []
        def runner(command, **_):
            calls.append(command)
            if error:
                raise error
            return subprocess.CompletedProcess(command, 0, json.dumps(list(runs)), '')
        with patch.dict(os.environ, {'GITHUB_REPOSITORY': 'o/r', 'GITHUB_RUN_ID': '77'}):
            return lh.start(self.repo, when, kickoffs=kickoffs, runner=runner, **kwargs), calls

    def test_start_dispatches_one_run_only_when_a_window_is_near_and_none_is_active(self):
        kick = NOW.replace(hour=17, minute=30)
        for when in (kick - timedelta(hours=32), kick - timedelta(hours=2)):  # opening in 24 hours; open
            result, calls = self.start(when, [kick], runs=[{'databaseId': 1, 'status': 'completed'}])
            self.assertEqual((result['started'], result['reason']), (True, 'STARTED'))
            # A relay, not a plain manual start: outside the window it records nothing.
            self.assertEqual(calls[1], ['gh', 'workflow', 'run', 'line-history.yml', '--repo', 'o/r', '--ref', 'main',
                                        '-f', 'relay_of=77'])
        for status in ('queued', 'in_progress', 'pending', 'waiting', 'requested'):
            result, calls = self.start(kick - timedelta(hours=2), [kick], runs=[{'databaseId': 5, 'status': status}])
            self.assertEqual((result['reason'], result['active_runs'], len(calls)), ('RUN_ALREADY_ACTIVE', [5], 1))
        for when in (kick - timedelta(hours=32, minutes=1), kick):
            self.assertEqual(self.start(when, [kick])[0]['reason'], 'NO_WINDOW_WITHIN_24_HOURS')
        result, calls = self.start(kick, [kick], config=config(enabled=False))
        self.assertEqual((result['reason'], calls), ('DISABLED', []))

    def test_start_reports_a_github_fault_and_never_raises(self):
        fault = subprocess.CalledProcessError(1, ['gh'], stderr='HTTP 502\n')
        result, _ = self.start(NOW, [NOW + timedelta(hours=3)], error=fault)
        self.assertEqual((result['started'], result['reason'], result['detail']), (False, 'GITHUB_FAILED', 'HTTP 502'))

    def test_the_forecast_and_closing_workflows_start_the_line_history(self):
        for name, before in (('scheduled-forecasts.yml', 'python publish_scheduled_forecasts.py'),
                             ('closing-odds.yml', 'github_closing_odds.py plan')):
            with self.subTest(workflow=name):
                source = (ROOT / '.github/workflows' / name).read_text(encoding='utf-8')
                step = source[source.index('- name: Start the line history when a window is near'):].split('- name:')[1]
                self.assertIn('python line_history.py start', step)
                self.assertIn('if: always()', step)
                self.assertIn('continue-on-error: true', step)
                self.assertIn('actions: write', source)
                self.assertLess(source.index(before), source.index('line_history.py start\n'))
        # Before the closing collector's 5-hour standby, so the chain does not wait for it.
        self.assertLess(source.index('line_history.py start\n'), source.index('github_closing_odds.py standby'))

    def command(self, *args, env=None):
        """Run the command line in the temporary repository (never the live checkout) with GitHub's output file."""
        output = self.repo / 'github_output.txt'
        output.write_text('', encoding='utf-8')
        environment = {**os.environ, 'PYTHONPATH': str(ROOT), 'GITHUB_OUTPUT': str(output),
                       'GITHUB_STEP_SUMMARY': str(self.repo / 'summary.md'), 'LINE_HISTORY_RELAY_OF': '',
                       'LINE_HISTORY_RETRY_OF': '', **(env or {})}
        result = subprocess.run([sys.executable, str(ROOT / 'line_history.py'), *args], cwd=self.repo, env=environment,
                                capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return dict(line.split('=', 1) for line in output.read_text(encoding='utf-8').splitlines())

    def test_the_plan_and_relay_commands_write_their_outputs(self):
        now = datetime.now(timezone.utc)
        self.write_kickoffs([now + timedelta(hours=3)])
        self.assertEqual(self.command('plan', '--event', 'schedule'), {'ready': 'true', 'reason': 'INSIDE_WINDOW'})
        retry = self.command('plan', '--event', 'workflow_dispatch', env={'LINE_HISTORY_RETRY_OF': '7'})
        self.assertEqual(retry['ready'], 'true')
        relay = self.command('relay')
        self.assertEqual(relay, {'relay': 'true', 'relay_at': lh.iso(lh.floor_hour(now) + timedelta(hours=1))})
        self.write_kickoffs([now + timedelta(days=3)])
        self.assertEqual(self.command('relay'), {'relay': 'false', 'relay_at': ''})

    def test_the_plan_and_relay_steps_import_the_standard_library_only(self):
        code = ("import sys, line_history; line_history.plan('.', event='schedule'); "
                "line_history.next_relay('.', line_history.datetime.now(line_history.timezone.utc)); "
                "bad = [m for m in ('pandas', 'numpy', 'requests', 'scipy') if m in sys.modules]; "
                "print(bad); raise SystemExit(1 if bad else 0)")
        result = subprocess.run([sys.executable, '-c', code], cwd=self.repo, capture_output=True, text=True,
                                env={**os.environ, 'PYTHONPATH': str(ROOT)}, stdin=subprocess.DEVNULL)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_workflow_relays_retries_once_and_never_names_the_odds_api(self):
        source = (ROOT / '.github/workflows/line-history.yml').read_text(encoding='utf-8')
        self.assertLess(source.index('line_history.py plan'), source.index('pip install'))
        self.assertIn("cron: '0 * * * *'", source)  # the schedule stays as a backup
        self.assertNotIn('THE_ODDS_API', source)
        self.assertIn('group: line-history', source)
        self.assertIn('cancel-in-progress: false', source)
        self.assertIn('actions: write', source)
        # A relay run waits for its hour before the checkout, so it plans and budgets from main at that hour.
        self.assertLess(source.index('sleep "$wait"'), source.index('actions/checkout'))
        # The relay: after every run that is not about to be retried; the retry: once, never of a retry.
        self.assertIn("if: ${{ !cancelled() && !(failure() && !inputs.retry_of) }}\n        run: python line_history.py "
                      "relay", source)
        self.assertIn('-f relay_of="$GITHUB_RUN_ID" -f relay_at="$RELAY_AT"', source)
        self.assertIn('if: failure() && !inputs.retry_of', source)
        self.assertIn('-f retry_of="$GITHUB_RUN_ID"', source)
        for name in ('relay_of', 'relay_at', 'retry_of'):
            self.assertIn(f'      {name}:', source)


class CoverageTest(LineHistoryCase):
    """Expected vs recorded snapshots per window, the coverage log and LINE HISTORY COVERAGE LOW."""

    def setUp(self):
        super().setUp()
        self.root = self.repo / lh.ROOT
        self.root.mkdir(parents=True)

    def day(self, offset, first_hour=12, last_hour=20):
        """Kickoffs of a day `offset` days after NOW's: windows of last-first+8 slots (first at :00)."""
        base = (NOW + timedelta(days=offset)).replace(hour=first_hour)
        return [base, base.replace(hour=last_hour)]

    def recorded(self, kickoffs, skip=0):
        """Usage lines recording every slot of the windows, less the first `skip` slots of each."""
        return [usage(slot + timedelta(minutes=2)) for w in lh.day_windows(kickoffs, config())
                for slot in w['slots'][skip:]]

    def test_expected_and_recorded_per_closed_window(self):
        kicks = self.day(-2) + self.day(-1) + self.day(1)
        records = [usage(NOW - timedelta(days=30))] + self.recorded(kicks, skip=2)
        windows = lh.closed_windows(kicks, records, NOW)
        self.assertEqual([(w['day'], w['expected'], w['recorded']) for w in windows],
                         [('2026-12-07', 16, 14), ('2026-12-08', 16, 14)])  # tomorrow's is still open
        self.assertEqual(windows[0]['missing_slots_utc'], ['2026-12-07T04:00:00Z', '2026-12-07T05:00:00Z'])
        # Slots before the recorder's first run are never expected.
        late = [usage((NOW - timedelta(days=1)).replace(hour=10))]
        self.assertEqual([(w['day'], w['expected'], w['recorded']) for w in lh.closed_windows(kicks, late, NOW)],
                         [('2026-12-08', 10, 1)])
        self.assertEqual(lh.closed_windows(kicks, [], NOW), [])

    def test_alarm_under_80_percent_of_expected_snapshots_in_seven_days(self):
        kicks = self.day(-2) + self.day(-1)  # 32 slots expected
        ok = lh.coverage(self.root, self.recorded(kicks)[:26] + [usage(NOW - timedelta(days=30))], NOW, kickoffs=kicks)
        self.assertEqual((ok['expected'], ok['recorded'], ok['low'], ok['status']), (32, 26, False, 'OK'))  # 81%
        low = lh.coverage(self.root, self.recorded(kicks)[:25] + [usage(NOW - timedelta(days=30))], NOW,
                          kickoffs=kicks)
        self.assertEqual((low['recorded'], low['low'], low['status']), (25, True, 'LINE HISTORY COVERAGE LOW'))
        self.assertIn('25 of 32', low['message'])
        self.assertTrue(lh.coverage_line(low).startswith('**LINE HISTORY COVERAGE LOW**: '))
        # 7 of 9 (78%) is under the floor; exactly 80% (8 of 10) is not.
        five = self.day(-1, 12, 13)  # 9 slots
        records = self.recorded(five)
        self.assertEqual(lh.coverage(self.root, records[:7] + [usage(NOW - timedelta(days=30))], NOW,
                                     kickoffs=five)['low'], True)
        ten = self.day(-1, 12, 14)  # 10 slots
        self.assertEqual(lh.coverage(self.root, self.recorded(ten)[:8] + [usage(NOW - timedelta(days=30))], NOW,
                                     kickoffs=ten)['status'], 'OK')

    def test_no_alarm_when_nothing_was_expected(self):
        old = self.day(-9)  # closed more than 7 days ago
        for records, kicks in (([], self.day(-1)), (self.recorded(old, skip=10), old), (self.recorded([]), [])):
            result = lh.coverage(self.root, records, NOW, kickoffs=kicks)
            self.assertEqual((result['expected'], result['low'], result['status']), (0, False, 'NOTHING_EXPECTED'))
            self.assertIn('No line-history snapshot was expected', lh.coverage_line(result))

    def test_coverage_reads_kickoffs_from_the_recorded_files_and_tracked_json(self):
        rows, fixtures = self.rows(board(), at=KICKOFF - timedelta(hours=6))
        lh.write_bytes(lh.snapshot_path(self.root, KICKOFF - timedelta(hours=6)), lh.gzip_csv(rows, lh.COLUMNS))
        lh.write_tracked(self.root, [])
        records = [usage(slot) for slot in lh.day_windows([KICKOFF], config())[0]['slots'][:4]]
        result = lh.coverage(self.root, records, KICKOFF + timedelta(hours=1))
        self.assertEqual((result['expected'], result['recorded'], result['low']), (8, 4, True))

    def test_the_coverage_log_adds_each_closed_window_once_and_keeps_90_days(self):
        path = self.root / lh.COVERAGE_LOG
        kicks = self.day(-100) + self.day(-2) + self.day(-1)
        records = [usage(NOW - timedelta(days=101))] + self.recorded(kicks, skip=1)
        windows = lh.closed_windows(kicks, records, NOW)
        self.assertEqual(len(windows), 3)
        self.assertTrue(lh.update_coverage_log(path, windows, NOW))
        lines = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
        self.assertEqual([(l['day'], l['expected'], l['recorded']) for l in lines],
                         [('2026-12-07', 16, 15), ('2026-12-08', 16, 15)])  # 31 Aug is past 90 days
        self.assertNotIn(b'\r', path.read_bytes())
        # Logged once: the same windows again change nothing; a logged day is final.
        self.assertFalse(lh.update_coverage_log(path, windows, NOW))
        changed = [{**windows[2], 'recorded': 0}]
        self.assertFalse(lh.update_coverage_log(path, changed, NOW))
        # A later window is added in day order; old lines leave as the clock moves on.
        tomorrow = lh.closed_windows(self.day(1), self.recorded(self.day(1)), NOW + timedelta(days=2))
        self.assertTrue(lh.update_coverage_log(path, tomorrow, NOW + timedelta(days=89)))
        days = [json.loads(line)['day'] for line in path.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(days, ['2026-12-08', '2026-12-10'])

    def test_weekly_review_and_pipeline_health_carry_the_alarm(self):
        import pipeline_health
        kick = NOW - timedelta(hours=2)
        lh.write_tracked(self.root, [{'fixture_key': 'k', 'kickoff_utc': lh.iso(kick)}])
        slots = lh.day_windows([kick], config())[0]['slots']
        log = self.repo / 'football_output_v2' / 'odds_api_usage' / 'usage_log.jsonl'
        log.parent.mkdir(parents=True)
        log.write_text(''.join(json.dumps(usage(s)) + '\n' for s in slots[:5]), encoding='utf-8')
        health = pipeline_health.line_history_coverage(self.repo / 'football_output_v2', NOW)
        self.assertEqual((health['expected'], health['recorded'], health['status']),
                         (8, 5, 'LINE HISTORY COVERAGE LOW'))
        summary = lh.review(self.root, NOW)
        self.assertEqual(summary['coverage']['status'], 'LINE HISTORY COVERAGE LOW')
        self.assertIn('**LINE HISTORY COVERAGE LOW**: 5 of 8', '\n'.join(lh.report_lines(summary)))
        empty = tempfile.mkdtemp(dir=self.repo)
        self.assertEqual(pipeline_health.line_history_coverage(Path(empty), NOW)['status'], 'NOTHING_EXPECTED')


class DerivedTableTest(LineHistoryCase):
    def setUp(self):
        super().setUp()
        self.root = self.repo / lh.ROOT

    def snapshot(self, payload, at, drops=()):
        rows, fixtures = self.rows(payload, at=at)
        state = lh.latest_state(lh.history(self.root, until=at + timedelta(seconds=1)))
        changed = lh.changes(rows, fixtures, state, fetched_at=at, provider='pinnapi', data_status='fresh')
        if changed:
            lh.write_bytes(lh.snapshot_path(self.root, at), lh.gzip_csv(changed, lh.COLUMNS))
        if drops:
            lh.write_bytes(lh.snapshot_path(self.root, at, 'drops'),
                           lh.gzip_csv(lh.drop_rows({'drops': list(drops)}, fixtures, fetched_at=at, provider='pinnodds'),
                                       lh.DROP_COLUMNS))
        return fixtures

    def test_opening_freeze_latest_moves_shifts_and_drops(self):
        t0, t1, t2 = NOW, NOW + timedelta(hours=10), NOW + timedelta(hours=20)
        fixtures = self.snapshot(board(), t0)
        self.snapshot(board(ml=(1.95, 3.60, 3.90)), t1)
        moved = board(ml=(1.80, 3.80, 4.40),
                      spreads={-0.5: (1.95, 1.95), -0.25: (1.70, 2.25), -0.75: (2.20, 1.72)})
        for item in moved['events'][0]['periods']['num_0']['spreads'].values():
            item['is_alternate'] = item['hdp'] != -0.5
        drop = {'event_id': int(SPEC['kit_id']), 'market': 'moneyline', 'period': 0, 'side': 'home', 'from': 1.95,
                'to': 1.80, 'drop_pct': 7.7}
        self.snapshot(moved, t2, drops=[drop])
        # One archived forecast run, generated between t0 and t1 (the freeze).
        snaps = self.repo / 'snapshots' / 'abc'
        snaps.mkdir(parents=True)
        generated = NOW + timedelta(hours=5)
        (snaps / 'metadata.json').write_text(json.dumps({'generated_at_utc': lh.iso(generated),
                                                         'captured_at_utc': lh.iso(generated)}), encoding='utf-8')
        (snaps / 'predictions.csv').write_text(
            'league,home_team,away_team,kickoff_utc\nPremier League,Arsenal,Chelsea,' + fixtures[0]['kickoff_utc']
            + '\n', encoding='utf-8')
        table = lh.derive(self.root, NOW + timedelta(hours=21), snapshots=self.repo / 'snapshots')
        home = next(r for r in table if r['market'] == '1X2' and r['selection'] == 'home')
        self.assertEqual((home['opening_price'], home['freeze_price'], home['latest_price']), (2.10, 2.10, 1.80))
        self.assertEqual(home['freeze_at_utc'], lh.iso(generated))
        open_fair = lh.fair_shares({'status': 'quoted', 'market': '1X2', 'home': 2.10, 'draw': 3.50, 'away': 3.60})
        last_fair = lh.fair_shares({'status': 'quoted', 'market': '1X2', 'home': 1.80, 'draw': 3.80, 'away': 4.40})
        mid_fair = lh.fair_shares({'status': 'quoted', 'market': '1X2', 'home': 1.95, 'draw': 3.60, 'away': 3.90})
        self.assertAlmostEqual(home['move_since_open_points'], 100 * (last_fair['home'] - open_fair['home']), 2)
        # Last 6 hours: from the price in force 6 hours before the latest (t1's) to the latest.
        self.assertAlmostEqual(home['move_recent_points'], 100 * (last_fair['home'] - mid_fair['home']), 2)
        self.assertEqual(home['drops'], 1)
        ah = next(r for r in table if r['market'] == 'AH')
        self.assertEqual(ah['main_line_shifts'], 1)  # -0.25 to -0.5
        ou = next(r for r in table if r['market'] == 'OU')
        self.assertEqual(ou['main_line_shifts'], 0)
        summary = lh.weekly_summary(table, NOW - timedelta(days=2), NOW + timedelta(days=5), self.root)
        self.assertEqual((summary['fixtures'], summary['ah_main_line_shifts'], summary['drops']), (1, 1, 1))
        self.assertTrue(any('## Price history' == line for line in lh.report_lines(summary)))
        path = lh.write_derived(self.repo / 'out.csv', table)
        self.assertEqual(path.read_text(encoding='utf-8').splitlines()[0].split(','), list(lh.DERIVED_COLUMNS))

    def test_rows_after_the_clock_are_never_read(self):
        self.snapshot(board(), NOW)
        self.snapshot(board(ml=(1.80, 3.80, 4.40)), NOW + timedelta(hours=3))
        table = lh.derive(self.root, NOW + timedelta(hours=1))
        home = next(r for r in table if r['market'] == '1X2' and r['selection'] == 'home')
        self.assertEqual(home['latest_price'], 2.10)


class HeadsUpTest(LineHistoryCase):
    def test_opening_prices_read_as_a_forecast_and_only_before_the_clock(self):
        import master_heads_up
        import weak_links
        root = self.repo / lh.ROOT
        fixtures = None
        for at, spreads in ((NOW, SPEC['spreads']),
                            (NOW + timedelta(hours=2), {-0.5: (1.90, 2.00), -0.25: (1.70, 2.25), -0.75: (2.40, 1.62)})):
            rows, fixtures = self.rows(board(spreads=spreads), at=at)
            state = lh.latest_state(lh.history(root, until=at + timedelta(seconds=1)))
            lh.write_bytes(lh.snapshot_path(root, at), lh.gzip_csv(
                lh.changes(rows, fixtures, state, fetched_at=at, provider='pinnapi', data_status=''), lh.COLUMNS))
        key = fixtures[0]['fixture_key']
        import pandas as pd
        opened = master_heads_up.recorded_openings({key}, pd.Timestamp(NOW + timedelta(hours=3)), root)
        self.assertEqual(opened[key]['opened_at_utc'], lh.iso(NOW))
        share = master_heads_up.fair_share(opened[key], 'Asian Handicap', 'home', -0.5)
        self.assertAlmostEqual(share, weak_links._power([2.08, 1.84])[0])  # the opening pair, not the later one
        self.assertEqual(master_heads_up.recorded_openings({key}, pd.Timestamp(NOW), root), {})
        self.assertEqual(master_heads_up.recorded_openings({key}, pd.Timestamp(NOW), self.repo / 'missing'), {})


class KitBoardTest(LineHistoryCase):
    def test_a_429_blocks_the_provider_and_the_board_comes_from_the_next(self):
        pinnapi = KitSession(board(), response(429, {'window': 'minute'}, headers={'Retry-After': '30'}))
        r = router(pinnapi, KitSession(board()))
        provider, payload, status, _ = r.kit_board()
        self.assertEqual(provider, 'pinnodds')
        self.assertIsNotNone(r.state['pinnapi'].blocked_until)
        self.assertEqual(r.summary()['switches'][0]['to'], 'pinnodds')

    def test_data_status_header_is_returned(self):
        session = KitSession(board(), response(200, board(), headers={'X-Data-Status': 'stale'}))
        provider, _, status, _ = router(session, KitSession(board())).kit_board()
        self.assertEqual((provider, status), ('pinnapi', 'stale'))
