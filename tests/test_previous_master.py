"""Live "previous" (Paul, 28 Nov 2026): the previous master (master-new-fill-rule-v4) is the only master list, written
as master_shortlist.csv with no shadow list, and nothing is compared with it."""
from __future__ import annotations

import contextlib
import json
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import pandas as pd

import master_reconciliation as mr
import lucky_picks
import master_shortlist
import master_strong
from master_switch import switched

SHADOWS = (master_shortlist.OLD_FILE, master_shortlist.OLD_AUDIT_FILE, 'master_shortlist_audit.csv',
           'master_shortlist_new.csv', 'master_shortlist_new_summary.json', 'master_shortlist_strong.csv',
           'master_shortlist_strong_summary.json')


def refresh(out, *failing):
    from test_master_reconciliation import production_run
    predictions, decisions, summary = production_run()
    run = dict(summary)
    for name in SHADOWS:  # copies seeded from an earlier run must go
        (Path(out) / name).write_text('seeded', encoding='utf-8')
    with contextlib.ExitStack() as stack, warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for target, name in failing:
            stack.enter_context(mock.patch.object(target, name, side_effect=RuntimeError('boom')))
        master_shortlist.refresh(decisions, out, run, predictions)
    return run, predictions, decisions


class CommittedSwitchTest(unittest.TestCase):
    def test_the_committed_switch_is_previous_with_its_decision_recorded(self):
        self.assertEqual(master_shortlist.configured_live(), master_shortlist.LIVE_PREVIOUS)
        config = master_shortlist.load_config()
        self.assertIn('Paul, 28 Nov 2026: previous master back live as the only master list',
                      config['previous_release']['decided'])
        self.assertIn('no shadow lists', config['previous_release']['decided'])

    def test_the_rule_and_its_settings_are_unchanged(self):
        self.assertEqual(mr.VERSION, 'master-new-fill-rule-v4')
        config = mr.load_config()
        self.assertEqual(config['execution']['min_odds_exclusive'], 1.15)
        self.assertEqual(config['execution']['max_odds_inclusive'], 2.0)
        self.assertEqual(config['target_fixtures'], 15)
        self.assertEqual(config['fill']['step_2_min_no_loss'], 0.5)


class PreviousReleaseTest(unittest.TestCase):
    def setUp(self):
        context = switched('previous')
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def test_only_the_live_file_and_its_summary_are_written(self):
        with tempfile.TemporaryDirectory() as out:
            run, predictions, decisions = refresh(out)
            files = sorted(p.name for p in Path(out).iterdir())
            live = pd.read_csv(Path(out) / master_shortlist.FILE)
            summary = json.loads((Path(out) / master_shortlist.SUMMARY_FILE).read_text(encoding='utf-8'))
        # Lucky_Picks (Phase 11 step 3) is drawn from the master and written beside it, display only.
        self.assertEqual(files, sorted([master_shortlist.FILE, master_shortlist.SUMMARY_FILE,
                                        lucky_picks.FILE, lucky_picks.SUMMARY_FILE]))
        # fit_totals_line follows the run's decision rows (runs that record the totals-line fallback switch).
        # The research-fill floor (15 Dec 2026) adds its column, then the home preference (19 Dec 2026) its two, the
        # research-gap skip (20 Dec 2026) its one and the fill floor (22 Dec 2026) its one last of all. The price-drift
        # skip is off since 22 Dec 2026, so its two columns are gone.
        self.assertEqual(list(live.columns), master_shortlist.live_columns(mr.has_fit_columns(decisions),
                                                                           research_fill=True, home_preference=True,
                                                                           research_gap=True, fill_floor=True))
        self.assertTrue(live[mr.RESEARCH_FILL_COLUMN].eq(0.75).all())
        self.assertTrue(live[mr.HOME_PREFERENCE_COLUMN].eq(0.02).all())
        self.assertFalse(set(mr.PRICE_DRIFT_COLUMNS) & set(live.columns))
        self.assertTrue(live[mr.RESEARCH_GAP_COLUMN].eq(4.0).all())
        self.assertTrue(live[mr.FILL_FLOOR_COLUMN].eq(0.75).all())
        # Since 14 Dec 2026 the previous master runs on Asian handicap lines only (VERSION_AH_LIVE).
        self.assertTrue(live.new_master_version.eq(master_shortlist.VERSION_AH_LIVE).all())
        info = run['master_shortlist']
        self.assertEqual(info, summary)
        self.assertEqual((info['version'], info['rule']), (master_shortlist.VERSION_AH_LIVE, mr.VERSION))
        self.assertEqual(info['asian_handicap_only']['version'], mr.AH_ONLY_VERSION)
        self.assertEqual((info['research_fill']['version'], info['research_fill']['min_market_no_loss']),
                         (mr.RESEARCH_FILL_VERSION, 0.75))
        self.assertEqual((info['home_preference']['version'], info['home_preference']['max_no_loss_behind']),
                         (mr.HOME_PREFERENCE_VERSION, 0.02))
        self.assertNotIn('price_drift', info)
        self.assertEqual((info['fill_floor']['version'], info['fill_floor']['min_market_no_loss']),
                         (mr.FILL_FLOOR_VERSION, 0.75))
        self.assertEqual((info['research_gap']['version'], info['research_gap']['min_points_above_cagey']),
                         (mr.RESEARCH_GAP_VERSION, 4.0))
        # The master's odds window (20 Dec 2026): odds above 1.20 and at most 1.50, recorded in the summary only.
        self.assertEqual(info['odds_window'], {'version': mr.ODDS_WINDOW_VERSION, 'min_odds_exclusive': 1.2,
                                               'max_odds_inclusive': 1.5})
        self.assertNotIn('overlap_with_old_master', info)
        self.assertNotIn(master_shortlist.OLD_SUMMARY_KEY, run)
        self.assertNotIn(master_shortlist.RELEASE_STATUS_KEY, run)
        self.assertFalse(live.in_old_master.any())

    def test_the_list_is_the_previous_masters_exactly(self):
        """Every row and column the previous master's rule gives on the same decisions, on Asian handicap lines only
        since 14 Dec 2026 (the shadow writer's reconcile with the Asian-handicap-only refusal)."""
        with tempfile.TemporaryDirectory() as out:
            run, predictions, decisions = refresh(out)
            live = pd.read_csv(Path(out) / master_shortlist.FILE)
            shadow = Path(out) / 'shadow'
            shadow.mkdir()
            config = mr.with_odds_window(mr.load_config(), master_shortlist.odds_window())  # the 1.50 cap (20 Dec)
            mr.reconcile(decisions, None, config, predictions, run['generated_at_utc'], ah_only=True,
                         research_fill_floor=master_shortlist.research_fill_floor(),
                         home_margin=master_shortlist.home_preference(),
                         research_gap_points=master_shortlist.research_gap_points(),
                         fill_floor=master_shortlist.fill_floor()).to_csv(shadow / 'baseline.csv', index=False)
            baseline = pd.read_csv(shadow / 'baseline.csv')
        named = live.rename(columns={v: k for k, v in master_shortlist.LIVE_RENAMES.items()})
        columns = [c for c in baseline.columns if c != 'new_master_version']
        key = lambda f: f[columns].astype(str).sort_values(columns).reset_index(drop=True)
        pd.testing.assert_frame_equal(key(named), key(baseline))
        self.assertTrue(baseline.new_master_version.eq(mr.VERSION).all())

    def test_a_failure_fails_the_run_with_nothing_else_published(self):
        with tempfile.TemporaryDirectory() as out:
            with self.assertRaises(RuntimeError):
                refresh(out, (master_shortlist, 'previous_live'))
            self.assertFalse((Path(out) / master_shortlist.FILE).exists())
            self.assertFalse(any((Path(out) / name).exists() for name in SHADOWS))

    def test_the_strong_and_new_switches_still_roll_back(self):
        for live in ('strong', 'new'):
            with tempfile.TemporaryDirectory() as out, switched(live):
                run, _, _ = refresh(out)
                files = {p.name for p in Path(out).iterdir()}
            self.assertIn(mr.load_config()['file'] if live == 'strong' else master_shortlist.OLD_FILE, files)


class RawCheckTest(unittest.TestCase):
    """workflow_checks raw check: the live previous master is bound to the replay; any shadow file is refused."""

    def setUp(self):
        context = switched('previous')
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def test_raw_check_replays_the_master_and_refuses_shadows(self):
        from test_master_strong import StrongRawCheckTest
        helper = StrongRawCheckTest('test_raw_check_replays_the_strong_master_and_its_baseline')
        with tempfile.TemporaryDirectory() as tmp:
            raw, summary, check = helper.pipeline_run(tmp)
            self.addCleanup(helper.doCleanups)
            self.assertEqual(summary['master_shortlist']['version'], master_shortlist.VERSION_AH_LIVE)
            check()
            live = (raw / master_shortlist.FILE).read_bytes()
            frame = pd.read_csv(raw / master_shortlist.FILE)
            frame.assign(new_master_tier='tampered').to_csv(raw / master_shortlist.FILE, index=False)
            with self.assertRaisesRegex(Exception, 'Current master shortlist differs from deterministic replay'):
                check()
            (raw / master_shortlist.FILE).write_bytes(live)
            for name in (mr.load_config()['file'], master_strong.load_config()['file'], master_shortlist.OLD_FILE):
                (raw / name).write_text('x', encoding='utf-8')
                with self.assertRaisesRegex(Exception, 'Unexpected shadow master files'):
                    check()
                (raw / name).unlink()
            check()


class TrackingTest(unittest.TestCase):
    def test_its_rows_count_with_the_rules_graded_history(self):
        import price_edge_tracking as tracking
        self.assertEqual(tracking.new_master_versions(),
                         (mr.VERSION, master_shortlist.VERSION_NEW_LIVE, master_shortlist.VERSION_PREVIOUS_LIVE,
                          master_shortlist.VERSION_RATIO_LIVE,  # the ratio continues the history (7 Dec 2026)
                          master_shortlist.VERSION_AH_LIVE))  # and Asian handicap only (14 Dec 2026)

    def test_the_weekly_report_shows_the_master_alone(self):
        import price_edge_tracking as tracking
        stat = {'n': 3, 'mean': 0.02, 'standard_error': 0.01}
        summary = {'live_master_list': 'previous', 'new_master_picks': 3,
                   'new_master': {'clv': stat, 'profit': stat, 'by_tier': {'safe': {'clv': stat, 'profit': stat}},
                                  'by_labels': {}}}
        lines = tracking.previous_master_report(summary)
        self.assertTrue(lines[0].startswith('## Master shortlist: the previous master (the only master list'))
        self.assertIn('| safe |', '\n'.join(lines))
        self.assertEqual(tracking.new_master_report(summary), [])
        self.assertEqual(tracking.strong_master_report(summary), [])
        self.assertEqual(tracking.previous_master_report({**summary, 'live_master_list': 'strong'}), [])

    def test_review_grades_only_the_live_master_and_keeps_the_shadow_files(self):
        import price_edge_tracking as tracking
        with tempfile.TemporaryDirectory() as tmp, switched('previous'):
            root = Path(tmp)
            dest = root / tracking.OUTPUT_DIR
            dest.mkdir(parents=True)
            for name in (tracking.GRADED_FILES['old'], tracking.STRONG_GRADED_FILE):
                (dest / name).write_text('kept as last written\n', encoding='utf-8')
            with mock.patch.object(tracking, 'frozen_old_master_picks', side_effect=AssertionError('graded')), \
                    mock.patch.object(tracking, 'frozen_strong_master_picks', side_effect=AssertionError('graded')):
                summary = tracking.review(root, [], [], pd.Timestamp('2026-11-29T12:00:00Z'))
            for name in (tracking.GRADED_FILES['old'], tracking.STRONG_GRADED_FILE):
                self.assertEqual((dest / name).read_text(encoding='utf-8'), 'kept as last written\n')
            report = (dest / 'report.md').read_text(encoding='utf-8')
        for key in ('master_comparison', 'master_rollback', 'master_release_incidents', 'strong_master',
                    'master_picks', 'master'):
            self.assertNotIn(key, summary)
        self.assertEqual(list(summary['headline'])[-1], 'master (live)')
        self.assertEqual(len(summary['headline']), 3)
        self.assertIn('## Master shortlist: the previous master', report)
        for gone in ('Old master (shadow', 'Strong-team master', 'ROLLBACK', 'beside the old master'):
            self.assertNotIn(gone, report)


class PerformanceWorkbookTest(unittest.TestCase):
    def test_one_list_under_previous(self):
        import performance_report_data as data
        from performance_report_technical import release_status
        with tempfile.TemporaryDirectory() as tmp, switched('previous'):
            self.assertEqual(data.graded_file(Path(tmp), 'master').name, 'master_shortlist_picks.csv')
            self.assertTrue(release_status(Path(tmp), 'master').startswith(
                'Live (previous master on Asian handicap lines only, the only master list; no shadow)'))


class ActivityLogTest(unittest.TestCase):
    def test_the_release_line_names_the_previous_master(self):
        import model_activity as ma
        line = ma.master_release_event([], {'master_live': 'previous'}, '2026-11-28T20:00:00Z', ma.SOURCE_RELEASE)
        self.assertEqual(line['model'], 'master shortlist (previous master, the only master list)')
        self.assertEqual(line['data']['versions'], {'before': 'master-strong-team-v7-live-v17',
                                                    'after': master_shortlist.VERSION_PREVIOUS_LIVE})


if __name__ == '__main__':
    unittest.main()
