"""Walk-forward refit study of the cagey correction (scripts/cagey_refit_walk_forward.py): the split never fits on
the test month or anything later, and never on a holdout row."""
import json
import unittest

import numpy as np
import pandas as pd

import ah_blend as ab
import evaluation_harness as eh
import market_implied as mi
from scripts import cagey_refit_walk_forward as wf

CFG = json.loads(eh.CONFIG.read_text(encoding='utf-8'))


def synthetic_frame(start='2023-07-01', end='2026-03-01', per_day=3, seed=7):
    """Training rows in narrow_margin.train's shape, with outcomes loosely tied to the inputs."""
    rng = np.random.default_rng(seed)
    dates = np.repeat(pd.date_range(start, end, freq='D', inclusive='left'), per_day)
    n = len(dates)
    p_home = rng.uniform(.2, .65, n)
    p_draw = rng.uniform(.18, .32, n)
    p_away = np.clip(1 - p_home - p_draw, .05, None)
    total = p_home + p_draw + p_away
    p_home, p_draw, p_away = p_home / total, p_draw / total, p_away / total
    p2 = np.clip(.25 + .5 * np.abs(p_home - p_away) + rng.normal(0, .03, n), .05, .9)
    p3 = np.clip(p2 * .45, .01, None)
    margin = np.where(rng.uniform(size=n) < p2, rng.choice([-3, -2, 2, 3], n), rng.choice([-1, 0, 1], n))
    frame = pd.DataFrame({'date': dates, 'Date': dates, 'p_home': p_home, 'p_draw': p_draw, 'p_away': p_away,
                          'p_over_2_5': rng.uniform(.35, .7, n), 'matrix_p2': p2, 'matrix_p3': p3, 'margin': margin,
                          'abs_margin': np.abs(margin), 'fit': 'B', 'book': 'pinnacle',
                          'Division': 'E0', 'HomeTeam': [f'H{i}' for i in range(n)],
                          'AwayTeam': [f'A{i}' for i in range(n)], 'FTHG': np.clip(margin, 0, None),
                          'FTAG': np.clip(-margin, 0, None)})
    frame['devig_method'] = mi.DEVIG_POWER
    return frame


class WindowTest(unittest.TestCase):
    def test_r1_uses_every_earlier_row_and_nothing_from_the_cutoff_on(self):
        frame = synthetic_frame()
        cutoff = pd.Timestamp('2025-11-01')
        rows = wf.window_rows(frame, cutoff, 'R1')
        self.assertEqual(len(rows), int((frame.date < cutoff).sum()))
        self.assertLess(rows.date.max(), cutoff)
        self.assertEqual(rows.date.min(), frame.date.min())

    def test_r2_keeps_only_the_two_years_before_the_cutoff(self):
        frame = synthetic_frame()
        cutoff = pd.Timestamp('2025-11-01')
        rows = wf.window_rows(frame, cutoff, 'R2')
        self.assertLess(rows.date.max(), cutoff)
        self.assertGreaterEqual(rows.date.min(), pd.Timestamp('2023-11-01'))
        self.assertEqual(len(rows), int(((frame.date >= '2023-11-01') & (frame.date < cutoff)).sum()))

    def test_july_2025_r2_window_is_exactly_the_two_previous_seasons(self):
        frame = synthetic_frame(start='2021-08-01', end='2025-08-01', per_day=1)
        rows = wf.window_rows(frame, pd.Timestamp('2025-07-01'), 'R2')
        self.assertEqual(rows.date.min(), pd.Timestamp('2023-07-01'))
        self.assertEqual(rows.date.max(), pd.Timestamp('2025-06-30'))

    def test_unknown_scheme_is_refused(self):
        with self.assertRaises(ValueError):
            wf.window_rows(synthetic_frame(), pd.Timestamp('2025-11-01'), 'R3')

    def test_fit_refuses_rows_on_or_after_its_cutoff(self):
        frame = synthetic_frame()
        with self.assertRaises(AssertionError):
            wf.fit_model(frame.loc[frame.date <= '2025-11-01'], pd.Timestamp('2025-11-01'), 'x')

    def test_month_start(self):
        self.assertEqual(wf.month_start(pd.Timestamp('2025-09-17')), pd.Timestamp('2025-09-01'))
        self.assertEqual(wf.month_start(pd.Timestamp('2025-09-01')), pd.Timestamp('2025-09-01'))


class NoFutureMatchesTest(unittest.TestCase):
    def test_a_month_model_ignores_results_from_that_month_on(self):
        frame = synthetic_frame()
        months = [pd.Timestamp('2025-08-15'), pd.Timestamp('2025-12-03'), pd.Timestamp('2026-02-10')]
        before = wf.walk_forward(frame, months)
        self.assertEqual(sorted({m for _, m in before}),
                         [pd.Timestamp('2025-08-01'), pd.Timestamp('2025-12-01'), pd.Timestamp('2026-02-01')])
        changed = frame.copy()
        future = changed.date >= '2025-12-01'
        changed.loc[future, 'margin'] = 0  # rewrite every result from December 2025 on
        changed.loc[future, 'abs_margin'] = 0
        changed.loc[future, 'p_draw'] = .4
        after = wf.walk_forward(changed, months)
        for scheme in wf.SCHEMES:
            for month in (pd.Timestamp('2025-08-01'), pd.Timestamp('2025-12-01')):
                self.assertEqual(wf.model_gap(before[(scheme, month)], after[(scheme, month)]), 0.0)
                self.assertEqual(before[(scheme, month)]['training_fingerprint'],
                                 after[(scheme, month)]['training_fingerprint'])
            self.assertGreater(wf.model_gap(before[(scheme, pd.Timestamp('2026-02-01'))],
                                            after[(scheme, pd.Timestamp('2026-02-01'))]), 1e-6)

    def test_every_model_was_trained_before_its_month(self):
        frame = synthetic_frame()
        models = wf.walk_forward(frame, [pd.Timestamp('2025-10-20'), pd.Timestamp('2026-01-05')])
        for (scheme, month), model in models.items():
            self.assertLess(pd.Timestamp(model['training_last_date']), month)
            self.assertEqual(model['training_until_exclusive'], month.date().isoformat())
            self.assertEqual(model['one_x_two']['training_matches'], model['training_matches'])
            if scheme == 'R2':
                self.assertGreaterEqual(pd.Timestamp(model['training_first_date']),
                                        month - pd.DateOffset(years=wf.WINDOW_YEARS))


class HoldoutTest(unittest.TestCase):
    def test_locked_holdout_and_forward_holdout_are_never_admissible(self):
        for league in CFG['holdout_leagues']:
            self.assertFalse(wf.admissible('2026-01-16', league, CFG))
            self.assertFalse(wf.admissible('2026-10-10', league, CFG))
            self.assertTrue(wf.admissible('2026-01-15', league, CFG))
        for league in CFG['leagues']:
            self.assertFalse(wf.admissible(CFG['forward_holdout']['start'], league, CFG))
            self.assertFalse(wf.admissible('2026-11-01', league, CFG))
        self.assertTrue(wf.admissible('2026-05-01', 'EPL', CFG))


def price_row(date, pinnacle=True, bet365=True):
    row = {'Division': 'E0', 'Date': pd.Timestamp(date), 'HomeTeam': 'Home', 'AwayTeam': 'Away', 'FTHG': 1,
           'FTAG': 1, 'Season': '2526', 'AHCh': -0.25}
    if pinnacle:
        row.update({'PSCH': 2.10, 'PSCD': 3.40, 'PSCA': 3.70, 'PC>2.5': 1.95, 'PC<2.5': 1.95, 'PCAHH': 1.93,
                    'PCAHA': 1.97})
    if bet365:
        row.update({'B365CH': 2.05, 'B365CD': 3.40, 'B365CA': 3.60, 'B365C>2.5': 1.90, 'B365C<2.5': 1.90,
                    'B365CAHH': 1.90, 'B365CAHA': 1.95})
    return pd.Series(row)


class TrainingRecordTest(unittest.TestCase):
    def test_pinnacle_close_is_used_when_present(self):
        record = wf.training_record(price_row('2025-09-01'))
        self.assertEqual(record['book'], 'pinnacle')
        self.assertEqual(record['home_odds'], 2.10)

    def test_bet365_close_stands_in_only_after_pinnacle_stops(self):
        record = wf.training_record(price_row('2026-02-01', pinnacle=False))
        self.assertEqual(record['book'], 'bet365')
        self.assertEqual(record['home_odds'], 2.05)
        self.assertIsNone(wf.training_record(price_row('2025-09-01', pinnacle=False)))


class SelectionTest(unittest.TestCase):
    def test_thresholds_match_the_no_loss_families_of_rule_cagey_events_v1(self):
        for line in wf.EVENT_LINES:
            self.assertEqual(wf.threshold(line, 'no_loss'), -eh.no_loss_family(line))
            self.assertLessEqual(wf.threshold(line, 'no_loss'), wf.threshold(line, 'profit'))

    def test_pick_takes_highest_no_loss_then_higher_price(self):
        p = np.zeros(len(ab.SUPPORT))
        p[ab.SUPPORT == 0], p[ab.SUPPORT == 1], p[ab.SUPPORT == -1] = .3, .4, .3
        offers = [('home', 0.0, 1.5), ('home', 0.25, 1.4), ('home', 0.5, 1.3), ('away', 0.5, 1.9)]
        # Home 0.0, +0.25 and +0.5 all avoid a loss unless home loses (0.7; away +0.5 only 0.6): the tie goes to the
        # best price, home 0.0.
        self.assertEqual(wf.pick(p, offers), {'side': 'home', 'line': 0.0, 'price': 1.5})
        self.assertIsNone(wf.pick(p, []))

    def test_main_line(self):
        self.assertTrue(wf.is_main_line({'side': 'home', 'line': -0.25}, -0.25))
        self.assertTrue(wf.is_main_line({'side': 'away', 'line': 0.25}, -0.25))
        self.assertFalse(wf.is_main_line({'side': 'away', 'line': -0.25}, -0.25))

    def test_verdict(self):
        self.assertEqual(wf.verdict({'interval_95': [.0001, .0003]}, True), 'clearly better')
        self.assertEqual(wf.verdict({'interval_95': [.0001, .0003]}, False), 'about the same')
        self.assertEqual(wf.verdict({'interval_95': [-.0003, .0003]}, True), 'about the same')
        self.assertEqual(wf.verdict({'interval_95': [-.0003, -.0001]}, True), 'worse')


if __name__ == '__main__':
    unittest.main()
