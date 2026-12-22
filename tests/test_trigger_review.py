"""scripts/trigger_review.py (evaluation only): the locks, the settlement, the simulated lives and the saved figures."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import trigger_review as tr  # noqa: E402


def week_frame(weeks, days, per_day, seed=1):
    rng = np.random.default_rng(seed)
    return pd.DataFrame([{'week': f'2023-W{w:02d}', 'date': f'2023-W{w:02d}-{d}', 'x': rng.normal(0, 1) + shift}
                         for w in range(weeks) for shift in [rng.normal(0, .1)] for d in range(days) for _ in range(per_day)])


class TriggerReview(unittest.TestCase):
    def test_a_match_outside_the_two_periods_stops_the_script(self):
        frame = pd.DataFrame({'league': ['EPL'], 'phase': ['validation'], 'date': ['2026-01-15']})
        self.assertIs(tr.refuse_locked(frame, tr.VALIDATION_END), frame)
        for change in ({'date': ['2026-01-16']}, {'phase': ['retrospective']}):
            with self.assertRaises(ValueError):
                tr.refuse_locked(frame.assign(**change), tr.VALIDATION_END)
        ucl = pd.DataFrame({'league': ['UCL'], 'phase': ['validation'], 'date': ['2025-01-21']})   # the European holdout starts
        with self.assertRaises(ValueError):
            tr.refuse_locked(ucl, tr.EUROPEAN_END)

    def test_committed_inputs_hold_no_locked_match(self):
        self.assertLess(pd.to_datetime(tr.load('matches').date).max(), tr.VALIDATION_END)
        european = tr.load('european')
        for league, end in tr.EUROPEAN_END.items():
            self.assertLess(pd.to_datetime(european.date[european.league == league]).max(), end)

    def test_settlement_losses_are_the_harness_ones(self):
        import research_backtest as rb
        import research_calibration_fix as rcf
        rng = np.random.default_rng(3)
        for home, away in ((2, 0), (1, 1), (0, 3)):
            grid = rng.random((9, 9))
            grid /= grid.sum()
            want = [r['log_loss'] for r in rb.score_fixture({}, {'X': grid}, home, away) if r['market'].startswith('AH ')]
            got = tr.settlement_losses(rcf.matrix_margins(grid)[None], np.array([home - away]), np.array(rb.AH_LINES)[None])
            np.testing.assert_allclose(got[0], want, atol=1e-12)

    def test_lives_fire_exactly_when_the_d_pow2_study_says_so(self):
        import cagey_dpow2_trigger_check as cdt
        blocks = cdt.week_days(week_frame(30, 3, 18), 'x')
        draws = np.random.default_rng(5).integers(0, len(blocks), (300, 6))
        path, first = tr.low_path(blocks, draws, cdt.MIN_MATCHES, cdt.MIN_WEEKS)
        fired = cdt.fired_within([[blocks[i] for i in life] for life in draws])
        self.assertTrue(0 < fired.sum() < len(fired))
        np.testing.assert_array_equal(path.max(axis=1) > 0, fired)
        self.assertTrue((first <= path.max(axis=1) + 1e-12).all())

    def test_alarm_stays_quiet_when_ratings_are_right_and_notices_a_fault(self):
        rng = np.random.default_rng(11)
        p = rng.uniform(.1, .28, 40 * 40)
        frame = pd.DataFrame({'phase': 'development', 'week': np.repeat([f'w{i:02d}' for i in range(40)], 40),
                              'p_market': p, 'lost': (rng.random(len(p)) < p).astype(int)})
        seasons = tr.Seasons([frame], runs=400)
        design = tr.designs(1.)['D3']
        quiet = seasons.noticed(seasons.null('ratings'), design, 1., 2.15)['share_percent']
        faulty = seasons.noticed(seasons.fault(.10), design, 1., 2.15)
        self.assertLess(quiet, 10)
        self.assertGreater(faulty['share_percent'], 95)
        self.assertLessEqual(faulty['median_picks'], 300)

    def test_saved_figures_were_recomputed_and_the_proposed_alarms_stay_quiet_on_real_seasons(self):
        check = json.loads((tr.OUT / 'check.json').read_text(encoding='utf-8'))
        self.assertGreater(check['figures'], 40)
        self.assertEqual(check['wrong'], 0)
        alarms = json.loads((tr.OUT / 'results_b.json').read_text(encoding='utf-8'))['b1']
        for name, design in (('master', 'D3'), ('master', 'D1'), ('lucky', 'D1'), ('cagey', 'D2')):
            found = alarms[name]['designs'][design]
            self.assertLessEqual(max(found['false_alarm_percent'].values()), 5)
            self.assertFalse(any(x['fires'] for x in found['history'].values()))

    def test_the_alarms_hold_when_the_count_runs_across_rule_changes(self):
        saved = json.loads((tr.OUT / 'results_carry.json').read_text(encoding='utf-8'))
        for name, line in (('master', 2.4), ('lucky', 2.5), ('cagey', 3.05)):       # the lines the report gives
            found = saved[name]
            self.assertEqual(found['line'], line)
            self.assertGreaterEqual(found['line'], found['line_needed'])
            for season in found['seasons'].values():
                for rates in season['false_alarm_percent'].values():
                    self.assertLessEqual(rates[f'line {line:.2f}'], 5)
            self.assertFalse(any(x['fires'] for x in found['today_quiet'].values()))
        self.assertEqual({k: len(v) for k, v in tr.rule_versions().items()}, {'master': 5, 'lucky': 3, 'cagey': 3})

    def test_lost_that_fire_is_the_smallest_number_above_the_line(self):
        rows = pd.DataFrame({'p_market': np.full(10, .2)})
        found = tr.lost_that_fire(rows, 100, 1.21, 2.)          # 20 predicted, one standard error is 4.4
        self.assertEqual((round(found['predicted'], 9), found['lost']), (20, 29))


if __name__ == '__main__':
    unittest.main()
