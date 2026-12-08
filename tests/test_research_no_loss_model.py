"""Phase 12 step B2: the no-loss calibration step and the domestic study's events (offline; nothing live reads them)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import research_no_loss_calibration as nlc  # noqa: E402


def synthetic(n, a, b, start='2023-08-01', family='win', seed=1):
    rng = np.random.default_rng(seed)
    p = rng.uniform(0.3, 0.9, n)
    true = nlc.apply(p, (a, b))
    kickoff = pd.date_range(start, periods=n, freq='h')
    return pd.DataFrame({'kickoff': kickoff, 'family': family, 'p': p, 'y': (rng.uniform(size=n) < true).astype(int)})


class FamilyTest(unittest.TestCase):
    def test_families_come_from_the_bet_identity(self):
        self.assertEqual(nlc.family('Home win'), 'win')
        self.assertEqual(nlc.family('Away win'), 'win')
        self.assertEqual(nlc.family('Double Chance 1X'), 'dc')
        self.assertEqual(nlc.family('Double Chance X2'), 'dc')
        self.assertEqual(nlc.family('Asian Handicap Home +0.25', .25), 'ah_plus')
        self.assertEqual(nlc.family('Asian Handicap Away +1.00'), 'ah_plus')
        self.assertEqual(nlc.family('Asian Handicap Home +0.00', 0.0), 'ah_zero_minus')
        self.assertEqual(nlc.family('Asian Handicap Away -0.50', -.5), 'ah_zero_minus')
        self.assertEqual(nlc.family('Asian Handicap Home -0.75'), 'ah_zero_minus')
        for label in ('Over 1.5', 'Double Chance 12'):
            with self.assertRaises(ValueError):
                nlc.family(label)


class FitTest(unittest.TestCase):
    def test_fit_recovers_known_parameters(self):
        frame = synthetic(40000, 0.3, 0.8)
        a, b = nlc.fit(frame.p, frame.y)
        self.assertAlmostEqual(a, 0.3, delta=0.08)
        self.assertAlmostEqual(b, 0.8, delta=0.08)

    def test_calibrated_data_fits_the_identity(self):
        frame = synthetic(40000, 0.0, 1.0, seed=3)
        a, b = nlc.fit(frame.p, frame.y)
        self.assertAlmostEqual(a, 0.0, delta=0.08)
        self.assertAlmostEqual(b, 1.0, delta=0.08)

    def test_identity_below_the_minimum(self):
        frame = synthetic(499, 1.0, 0.5)
        fits = nlc.fit_families(frame)
        self.assertTrue(fits['win']['identity'])
        self.assertEqual((fits['win']['a'], fits['win']['b']), nlc.IDENTITY)
        self.assertTrue(np.allclose(nlc.apply(frame.p, nlc.IDENTITY), frame.p))

    def test_deterministic(self):
        frame = synthetic(3000, 0.2, 0.9)
        self.assertEqual(nlc.fit(frame.p, frame.y), nlc.fit(frame.p, frame.y))


class WalkForwardTest(unittest.TestCase):
    def setUp(self):
        self.frame = synthetic(6000, 0.4, 0.7, start='2024-01-01')  # hourly: 1 Jan to 9 Sep 2024
        self.origins = list(pd.date_range('2024-01-01', '2024-10-01', freq='14D'))
        self.fit_end = pd.Timestamp('2024-06-01')

    def test_each_window_uses_only_earlier_events(self):
        calibrated, fits = nlc.walk_forward(self.frame, self.origins, self.fit_end, min_events=500)
        for window in fits:
            origin = pd.Timestamp(window['origin'])
            used = window['families']['win']['events']
            cut = min(origin, self.fit_end)
            self.assertEqual(used, int((self.frame.kickoff < cut).sum()))

    def test_future_outcomes_do_not_change_earlier_forecasts(self):
        base, _ = nlc.walk_forward(self.frame, self.origins, self.fit_end, min_events=500)
        flipped = self.frame.copy()
        later = flipped.kickoff >= pd.Timestamp('2024-04-01')
        flipped.loc[later, 'y'] = 1 - flipped.loc[later, 'y']
        changed, _ = nlc.walk_forward(flipped, self.origins, self.fit_end, min_events=500)
        early = (self.frame.kickoff < pd.Timestamp('2024-04-01')).to_numpy()
        self.assertTrue(np.array_equal(base[early], changed[early]))

    def test_outcomes_after_the_fit_end_never_count(self):
        base, fits = nlc.walk_forward(self.frame, self.origins, self.fit_end, min_events=500)
        flipped = self.frame.copy()
        after = flipped.kickoff >= self.fit_end
        flipped.loc[after, 'y'] = 1 - flipped.loc[after, 'y']
        changed, _ = nlc.walk_forward(flipped, self.origins, self.fit_end, min_events=500)
        self.assertTrue(np.array_equal(base, changed))
        frozen = [w['families']['win'] for w in fits if w['frozen']]
        self.assertTrue(frozen and all(f == frozen[0] for f in frozen))

    def test_early_windows_are_the_identity(self):
        calibrated, fits = nlc.walk_forward(self.frame, self.origins, self.fit_end, min_events=500)
        first = (self.frame.kickoff < self.origins[1]).to_numpy()
        self.assertTrue(np.allclose(calibrated[first], self.frame.p[first]))
        self.assertTrue(fits[0]['families']['win']['identity'])

    def test_events_before_the_first_origin_are_refused(self):
        with self.assertRaises(ValueError):
            nlc.walk_forward(self.frame, self.origins[1:], self.fit_end)


class OddsIndependenceTest(unittest.TestCase):
    """Prices decide which bets are events; they never enter a forecast or a calibration fit."""

    def fixture(self, scale=1.0):
        margins = ([-2, -1, 0, 1, 2, 3], [0.05, 0.15, 0.25, 0.3, 0.17, 0.08])
        m = ([-2, -1, 0, 1, 2, 3], [0.06, 0.16, 0.26, 0.28, 0.16, 0.08])
        return {'fixture_key': 'Premier League|2024-01-06|A|B', 'league': 'Premier League', 'week': '2024-W01',
                'date': '2024-01-06', 'phase': 'development', 'margin': 1,
                'hda': [1.80 * scale, 3.6, 4.4], 'ah': (-0.25, 1.85 * scale, 2.02), 'M': m}, margins

    def test_forecast_and_outcome_do_not_move_with_the_price(self):
        import research_no_loss_model as nlm
        lines = [x / 4 for x in range(-8, 9)]
        rows = {}
        for scale in (1.0, 1.04):
            fixture, margins = self.fixture(scale)
            frame = nlm.events([fixture], {'C6': {fixture['fixture_key']: margins},
                                           nlm.XG: {fixture['fixture_key']: margins}},
                               {fixture['fixture_key']: True}, lines)
            rows[scale] = frame.set_index('market')
        common = rows[1.0].index.intersection(rows[1.04].index)
        self.assertGreater(len(common), 3)
        for column in ('p_C6', f'p_{nlm.XG}', 'family'):
            self.assertTrue(rows[1.0].loc[common, column].equals(rows[1.04].loc[common, column]), column)
        for frame in rows.values():
            self.assertTrue(((frame.price > 1.20) & (frame.price <= 2.00)).all())

    def test_no_loss_probability_is_win_half_win_and_push(self):
        import research_no_loss_model as nlm
        margins = ([-1, 0, 1], [0.3, 0.3, 0.4])
        self.assertAlmostEqual(nlm.no_loss_probability(margins, 'home', 0.0), 0.7)
        self.assertAlmostEqual(nlm.no_loss_probability(margins, 'home', -0.5), 0.4)
        self.assertAlmostEqual(nlm.no_loss_probability(margins, 'home', -0.25), 0.4)  # draw: half loss
        self.assertAlmostEqual(nlm.no_loss_probability(margins, 'away', 0.25), 0.6)   # draw: half win
        self.assertAlmostEqual(nlm.no_loss_probability(margins, 'home', -1.0), 0.4)   # win by one: push

    def test_calibration_inputs_carry_no_price(self):
        import inspect
        import research_no_loss_model as nlm
        source = inspect.getsource(nlm.calibrate)
        self.assertIn("[['kickoff', 'family', f'p_{base}', 'y']]", source)
        self.assertNotIn('price', source)


class LevelStepTest(unittest.TestCase):
    """Step B7 (level_rule.md): no-loss-calibration-level-v1, the slope fixed at 1 and one intercept per family."""

    def test_level_fit_recovers_the_intercept_with_slope_one(self):
        frame = synthetic(40000, 0.35, 1.0, seed=5)
        a, b = nlc.fit_level(frame.p, frame.y)
        self.assertEqual(b, 1.0)
        self.assertAlmostEqual(a, 0.35, delta=0.06)

    def test_level_fits_never_move_the_slope(self):
        frame = synthetic(20000, 0.2, 0.6, seed=6)  # a true slope of 0.6 is still fitted with slope 1
        fits = nlc.fit_families(frame, level_only=True)
        self.assertEqual(fits['win']['b'], 1.0)
        self.assertFalse(fits['win']['identity'])

    def test_identity_below_the_minimum(self):
        fits = nlc.fit_families(synthetic(499, 1.0, 1.0), level_only=True)
        self.assertTrue(fits['win']['identity'])
        self.assertEqual((fits['win']['a'], fits['win']['b']), nlc.IDENTITY)

    def test_ranking_within_a_family_is_unchanged(self):
        frame = synthetic(6000, 0.4, 1.0, start='2024-01-01')
        origins = list(pd.date_range('2024-01-01', '2024-10-01', freq='14D'))
        calibrated, fits = nlc.walk_forward(frame, origins, pd.Timestamp('2024-06-01'), min_events=500,
                                            level_only=True)
        self.assertTrue(all(f['families']['win']['b'] == 1.0 for f in fits))
        first_frozen = min(o for o in origins if o >= pd.Timestamp('2024-06-01'))  # one frozen fit from here on
        frozen = (frame.kickoff >= first_frozen).to_numpy()
        order = np.argsort(frame.p.to_numpy()[frozen])
        self.assertTrue(np.all(np.diff(calibrated[frozen][order]) >= 0))

    def test_level_check(self):
        import research_no_loss_model as nlm
        rng = np.random.default_rng(7)
        rows = []
        for fam in nlc.FAMILIES:
            p = rng.uniform(0.4, 0.8, 4000)
            y = (rng.uniform(size=4000) < nlc.apply(p, (0.3, 1.0))).astype(int)
            rows.append(pd.DataFrame({'family': fam, 'fixture_key': np.arange(4000), 'y': y, 'p_C6': p,
                                      'p_good': nlc.apply(p, (0.3, 1.0)), 'p_flat': nlc.apply(p, (0.3, 0.5))}))
        frame = pd.concat(rows, ignore_index=True)
        self.assertFalse(nlm.level_check(frame, 'C6')['passes'])  # about 5 points low
        good = nlm.level_check(frame, 'good')
        self.assertTrue(good['passes'])
        self.assertTrue(all(abs(e['level_gap']) <= 0.02 for e in good['families'].values()))
        self.assertFalse(nlm.level_check(frame, 'flat')['passes'])  # its slope is further from 1 than C6's

    def test_level_inputs_carry_no_price(self):
        import inspect
        import research_no_loss_model as nlm
        source = inspect.getsource(nlm.calibrate_level)
        self.assertIn("[['kickoff', 'family', f'p_{base}', 'y']]", source)
        self.assertIn('level_only=True', source)
        self.assertNotIn('price', source)


if __name__ == '__main__':
    unittest.main()
