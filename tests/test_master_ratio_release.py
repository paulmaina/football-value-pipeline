"""The market ratio's release (Paul, 7 Dec 2026; docs/plan.md Phase 11): market_ratio "on" is live, no shadow list,
and the weekly review replays the previous master with the ratio off from each ratio run's frozen inputs for the
rollback rule (ratio minus previous: flat-stake return per bet and no-loss rate, 150 graded matches over 3 weeks,
whole kickoff weeks resampled, 95%; either interval entirely below zero is ROLLBACK TRIGGERED)."""
from __future__ import annotations

import json
import tempfile
import unittest
import warnings
from pathlib import Path

import pandas as pd

import decision_history
import master_reconciliation as mr
import master_shortlist as ms
import model_activity as ma
import price_edge_tracking as pet
from master_switch import switched


def graded(n, start='2027-01-04T15:00:00Z', weeks=4, status='WON', profit=0.3, price=1.3):
    """`n` graded picks spread over `weeks` kickoff weeks (status and profit per pick, or a callable of the index)."""
    rows = []
    base = pd.Timestamp(start)
    for i in range(n):
        kick = base + pd.Timedelta(days=7 * (i % weeks), minutes=i)
        rows.append({'kickoff_utc': kick.isoformat(), 'home_team': f'H{i}', 'away_team': f'A{i}',
                     'result_status': status(i) if callable(status) else status,
                     'unit_profit': profit(i) if callable(profit) else profit, 'offered_decimal_odds': price})
    return pd.DataFrame(rows)


class ConfigTest(unittest.TestCase):
    def test_the_ratio_is_live_with_its_rollback_rule(self):
        config = ms.load_config()
        self.assertEqual(config['market_ratio'], 'on')
        self.assertEqual(config['live'], 'previous')
        release = config['ratio_release']
        self.assertIn('Paul, 7 Dec 2026', release['decided'])
        self.assertIn('market variety', release['decided'])
        rule = release['rollback']
        self.assertEqual((rule['min_graded_matches'], rule['min_weeks']), (150, 3))
        self.assertEqual(rule['measures'], ['flat_stake_return_per_bet', 'no_loss_rate'])
        self.assertIn('ROLLBACK TRIGGERED', rule['rule'])
        self.assertIn('market_ratio to "off"', rule['rule'])
        self.assertEqual(ms.market_ratio()['slots'], {'asian_handicap': 10, 'other': 5})

    def test_its_picks_continue_the_masters_graded_history(self):
        self.assertIn(ms.VERSION_RATIO_LIVE, pet.new_master_versions())
        frame = pd.DataFrame({'new_master_version': [ms.VERSION_RATIO_LIVE, ms.VERSION_PREVIOUS_LIVE]})
        self.assertEqual(list(pet.ratio_master_picks(frame).index), [0])

    def test_the_performance_workbook_names_the_ratio(self):
        import performance_report_layout as layout
        with tempfile.TemporaryDirectory() as tmp, switched('previous', market_ratio='on'):
            self.assertTrue(layout.release_status(Path(tmp), 'master').startswith(
                'Live (previous master with the market ratio: 10 Asian handicap / 5 other picks; no shadow)'))
        with tempfile.TemporaryDirectory() as tmp, switched('previous'):
            self.assertTrue(layout.release_status(Path(tmp), 'master').startswith(
                'Live (previous master, the only master list; no shadow)'))


class RollbackTest(unittest.TestCase):
    def test_waiting_below_150_graded_matches_or_3_weeks(self):
        out = pet.ratio_rollback(graded(149), graded(160), switch='on')
        self.assertEqual(out['status'], 'WAITING')
        out = pet.ratio_rollback(graded(160, weeks=2), graded(160), switch='on')
        self.assertEqual(out['status'], 'WAITING')
        self.assertFalse(out['triggered'])

    def test_the_rule_does_not_apply_with_the_ratio_off(self):
        out = pet.ratio_rollback(graded(10, status='LOST', profit=-1.), graded(160), switch='off')
        self.assertEqual(out['status'], 'RATIO OFF')
        self.assertFalse(out['triggered'])

    def test_not_triggered_when_the_lists_are_alike(self):
        same = graded(160, status=lambda i: 'WON' if i % 3 else 'LOST', profit=lambda i: 0.3 if i % 3 else -1.)
        out = pet.ratio_rollback(same, same.copy(), switch='on')
        self.assertEqual(out['status'], 'NOT TRIGGERED')
        self.assertEqual(set(out['measures']), {'flat_stake_return_per_bet', 'no_loss_rate'})
        self.assertEqual(out['weeks_resampled'], 4)

    def test_triggered_by_return(self):
        # i % 4 is the kickoff week; (i // 4) % 2 alternates inside every week, so each week mixes wins and losses.
        ratio = graded(160, status=lambda i: 'WON' if (i // 4) % 2 else 'LOST',
                       profit=lambda i: 0.3 if (i // 4) % 2 else -1.)
        out = pet.ratio_rollback(ratio, graded(160), switch='on')
        self.assertEqual(out['status'], pet.ROLLBACK_TRIGGERED)
        self.assertTrue(out['measures']['flat_stake_return_per_bet']['below_zero'])
        self.assertIn('market_ratio to "off"', out['message'])

    def test_triggered_by_no_loss_alone(self):
        # The same return (0 per bet in every week), but half the ratio's picks lose against none of the previous's.
        ratio = graded(160, status=lambda i: 'WON' if (i // 4) % 2 else 'LOST',
                       profit=lambda i: 1. if (i // 4) % 2 else -1.)
        previous = graded(160, status='REFUNDED', profit=0.)
        out = pet.ratio_rollback(ratio, previous, switch='on')
        self.assertFalse(out['measures']['flat_stake_return_per_bet']['below_zero'])
        self.assertTrue(out['measures']['no_loss_rate']['below_zero'])
        self.assertTrue(out['triggered'])
        self.assertIn('no-loss rate', out['message'])
        self.assertNotIn('flat-stake return per bet', out['message'])

    def review(self, rollback=None):
        """The weekly review on an empty archive with the ratio on (optionally with a given rollback result)."""
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp, switched('previous', market_ratio='on'):
            root = Path(tmp)
            patch = (mock.patch.object(pet, 'ratio_rollback', return_value=rollback) if rollback
                     else mock.patch.object(pet, 'ratio_rollback', wraps=pet.ratio_rollback))
            with patch:
                summary = pet.review(root, [], [], pd.Timestamp('2026-12-14T12:00:00Z'))
            report = (root / pet.OUTPUT_DIR / 'report.md').read_text(encoding='utf-8')
            baseline_written = (root / pet.OUTPUT_DIR / pet.RATIO_BASELINE_GRADED_FILE).exists()
        return summary, report, baseline_written

    def test_the_review_reports_waiting_but_not_at_the_top(self):
        summary, report, baseline_written = self.review()
        self.assertEqual(summary['ratio_rollback']['status'], 'WAITING')
        self.assertEqual(summary['ratio_rollback']['runs']['ratio_runs'], 0)
        self.assertTrue(baseline_written)
        self.assertNotIn(f'> **{pet.ROLLBACK_TRIGGERED}**', report)  # the rule's own text names it
        self.assertIn('## Market ratio (live since 7 Dec 2026): rollback check', report)
        self.assertIn('**Rollback status: WAITING.**', report)

    def test_triggered_is_at_the_top_of_the_report(self):
        ratio = graded(160, status='LOST', profit=-1.)
        triggered = pet.ratio_rollback(ratio, graded(160), {'ratio_runs': 3, 'replayed': 3}, switch='on')
        self.assertTrue(triggered['triggered'])
        _, report, _ = self.review(triggered)
        self.assertTrue(report.split('\n')[2].startswith(f'> **{pet.ROLLBACK_TRIGGERED}** (master market ratio)'))
        self.assertIn('3 of 3 runs replayed', report)

    def test_no_ratio_section_with_the_ratio_off(self):
        with tempfile.TemporaryDirectory() as tmp, switched('previous'):
            summary = pet.review(Path(tmp), [], [], pd.Timestamp('2026-12-14T12:00:00Z'))
        self.assertNotIn('ratio_rollback', summary)


class ReplayTest(unittest.TestCase):
    """The baseline is the previous master with the ratio off on the run's own frozen inputs."""

    @classmethod
    def setUpClass(cls):
        from test_master_reconciliation import production_run
        cls.predictions, cls.decisions, cls.summary = production_run()
        with tempfile.TemporaryDirectory() as tmp, switched('previous', market_ratio='on'), warnings.catch_warnings():
            warnings.simplefilter('ignore')
            cls.live_run = json.loads(json.dumps(cls.summary, default=str))
            ms.refresh(cls.decisions, tmp, cls.live_run, cls.predictions)
        cls.generated = cls.live_run['generated_at_utc']

    def snapshot(self, root: Path, version=None, with_decisions=True):
        sha = 'ab' * 20
        directory = root / 'performance' / 'snapshots' / sha[:16]
        directory.mkdir(parents=True)
        run = json.loads(json.dumps(self.live_run))
        if version:
            run['master_shortlist']['version'] = version
        (directory / 'selection_summary.json').write_text(json.dumps(run), encoding='utf-8')
        self.predictions.to_csv(directory / 'predictions.csv', index=False)
        stamp = (pd.Timestamp(self.generated).tz_convert('UTC') + pd.Timedelta(minutes=1)).strftime(
            '%Y%m%dT%H%M%S%fZ')
        name = f'{decision_history.FOLDER}/{decision_history.PREFIX}{stamp}{decision_history.GZ}'
        (directory / 'run_manifest.json').write_text(json.dumps({'sha256': {name: 'recorded'}}), encoding='utf-8')
        if with_decisions:
            decision_history.write(self.decisions, root / 'raw' / decision_history.FOLDER, stamp)
        captured = (pd.Timestamp(self.generated) + pd.Timedelta(minutes=5)).isoformat()
        return [({'git_commit_sha': sha, 'captured_at_utc': captured, 'generated_at_utc': self.generated,
                  'sha256': {ms.FILE: 'x'}}, None, None)]

    def test_the_run_is_replayed_with_the_ratio_off(self):
        self.assertEqual(self.live_run['master_shortlist']['version'], ms.VERSION_RATIO_LIVE)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            picks, runs = pet.frozen_ratio_baseline_picks(root, self.snapshot(root))
        self.assertEqual((runs['ratio_runs'], runs['replayed'], runs['missing_inputs']), (1, 1, 0))
        expected, info = ms.previous_live(self.decisions, self.generated, self.predictions,
                                          self.live_run.get('cagey_model_version'), ms.cagey_settings(self.live_run))
        self.assertEqual(info['version'], ms.VERSION_PREVIOUS_LIVE)
        chosen = expected.loc[expected.new_master_decision.eq('SHORTLISTED')]
        key = lambda r: (r['home_team'], r['away_team'], r['market'], str(r['offered_decimal_odds']))
        self.assertEqual(sorted(key(r) for r in picks), sorted(key(r) for r in chosen.to_dict('records')))
        self.assertTrue(all(r['new_master_version'] == ms.VERSION_PREVIOUS_LIVE for r in picks))
        self.assertTrue(all('market_ratio_group' not in r or r['market_ratio_group'] is None for r in picks))

    def test_runs_without_the_ratio_are_not_replayed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            picks, runs = pet.frozen_ratio_baseline_picks(root, self.snapshot(root, ms.VERSION_PREVIOUS_LIVE))
        self.assertEqual((picks, runs['ratio_runs'], runs['replayed']), ([], 0, 0))

    def test_a_run_without_its_recorded_decisions_is_counted_not_replayed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            picks, runs = pet.frozen_ratio_baseline_picks(root, self.snapshot(root, with_decisions=False))
        self.assertEqual((picks, runs['ratio_runs'], runs['replayed'], runs['missing_inputs']), ([], 1, 0, 1))
        self.assertEqual(runs['missing_snapshots'], ['ab' * 8])


class DecisionFileTest(unittest.TestCase):
    def test_the_manifest_names_the_file_else_the_stamp_window(self):
        frame = pd.DataFrame({'a': [1]})
        with tempfile.TemporaryDirectory() as tmp:
            history = Path(tmp) / 'shortlist_history'
            early = decision_history.write(frame, history, '20261207T100500000000Z')
            late = decision_history.write(frame, history, '20261207T101000000000Z')
            manifest = Path(tmp) / 'run_manifest.json'
            manifest.write_text(json.dumps({'sha256': {
                'shortlist_history/conservative_decisions_20261207T101000000000Z.csv': 'plain hash'}}))
            self.assertEqual(decision_history.recorded_for_run(history, manifest, '2026-12-07T10:00:00Z'), late)
            self.assertEqual(decision_history.recorded_for_run(history, None, '2026-12-07T10:00:00Z'), early)
            self.assertIsNone(decision_history.recorded_for_run(history, None, '2026-12-07T09:00:00Z'))
            self.assertIsNone(decision_history.recorded_for_run(history))


class ActivityTest(unittest.TestCase):
    def test_the_switch_and_release_are_logged_once(self):
        state = ma.switch_state(ms.CONFIG, 'research_config.json', 'cagey_correction_config.json')
        self.assertEqual(state['master_market_ratio'], 'on')
        line = ma.ratio_release_event([], state, '2026-12-07T19:00:00Z', ma.SOURCE_RELEASE)
        self.assertEqual(line['key'], 'release:master market ratio')
        self.assertEqual(line['data']['versions'], {'before': ms.VERSION_PREVIOUS_LIVE,
                                                    'after': ms.VERSION_RATIO_LIVE})
        self.assertIsNone(ma.ratio_release_event([line], state))
        self.assertIsNone(ma.ratio_release_event([], {**state, 'master_market_ratio': 'off'}))
        self.assertIn('master market ratio on', ma.switch_settings_text(state))

    def test_the_committed_log_records_the_release_and_matches_the_switches(self):
        log = ma.read(Path(__file__).resolve().parents[1] / ma.LOG)
        release = ma.last(log, 'release:master market ratio')
        self.assertIsNotNone(release)
        self.assertEqual(release['source'], ma.SOURCE_RELEASE)
        switches = ma.last(log, 'switches')
        self.assertEqual(switches['data']['state_after']['master_market_ratio'], 'on')
        state = ma.switch_state(ms.CONFIG, 'research_config.json', 'cagey_correction_config.json')
        self.assertEqual(state['master_market_ratio'], switches['data']['state_after']['master_market_ratio'])


class LuckyTest(unittest.TestCase):
    def test_lucky_picks_draw_four_and_two_from_the_ratio_masters_groups(self):
        import lucky_picks
        rows = [{'kickoff_utc': f'2026-12-12T{12 + i % 8:02d}:00:00Z', 'league': 'EPL', 'home_team': f'H{i}',
                 'away_team': f'A{i}', 'market': f'Asian Handicap Home +{i % 3}.00' if i < 10 else 'Home win',
                 'market_to_bet': 'x', 'new_master_decision': 'SHORTLISTED', 'new_master_rank': i + 1,
                 'new_master_version': ms.VERSION_RATIO_LIVE,
                 'market_ratio_slot': 'asian_handicap' if i < 10 else 'other'} for i in range(15)]
        drawn = lucky_picks.draw(pd.DataFrame(rows), '2026-12-12T08:00:00Z', lucky_picks.load_config())
        groups = [mr.ratio_group(r) for r in drawn.to_dict('records')]
        self.assertEqual((groups.count('asian_handicap'), groups.count('other')), (4, 2))


if __name__ == '__main__':
    unittest.main()
