"""AH reliability study helpers (scripts/ah_reliability.py; evaluation only): line bands, the L1 anchor, the checks."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import ah_reliability as ahr  # noqa: E402
import evaluation_harness as eh  # noqa: E402


def distribution(mean=0.4, sd=1.6):
    margins = np.arange(-8, 9, dtype=float)
    probs = np.exp(-0.5 * ((margins - mean) / sd) ** 2)
    return margins, probs / probs.sum()


class BandTest(unittest.TestCase):
    def test_line_bands_follow_the_rule(self):
        cases = {-2.5: 'minus_big', -1.5: 'minus_big', -1.25: 'minus', -0.5: 'minus', -0.25: 'minus', 0.0: 'zero',
                 0.25: 'plus', 0.5: 'plus', 1.25: 'plus', 1.5: 'plus_big', 2.0: 'plus_big'}
        for line, expected in cases.items():
            self.assertEqual(ahr.band(line), expected, line)

    def test_half_lines(self):
        self.assertTrue(ahr.is_half(-0.5) and ahr.is_half(1.5))
        self.assertFalse(ahr.is_half(0.0) or ahr.is_half(0.25) or ahr.is_half(-1.0) or ahr.is_half(0.75))


class AnchorTest(unittest.TestCase):
    def test_the_tilt_matches_the_main_lines_margin_free_price(self):
        dist = distribution()
        for line, ph, pa in ((-0.25, 1.95, 1.93), (-1.0, 2.10, 1.80), (0.5, 1.55, 2.55), (-1.5, 2.40, 1.62)):
            s = ahr.anchor(dist, (line, ph, pa))
            self.assertIsNotNone(s)
            fair = ahr.fair_home_odds(eh._mass(ahr.tilted(dist, s), 'home', line))
            self.assertAlmostEqual(fair, ph * (1 / ph + 1 / pa), places=6)

    def test_no_usable_pair_keeps_the_distribution(self):
        self.assertIsNone(ahr.anchor(distribution(), (np.nan, 1.9, 1.9)))
        self.assertIsNone(ahr.anchor(distribution(), (-0.5, 1.0, 1.9)))
        self.assertIsNone(ahr.anchor(distribution(), None))

    def test_zero_tilt_is_the_distribution(self):
        margins, probs = distribution()
        np.testing.assert_allclose(ahr.tilted((margins, probs), 0.0)[1], probs)


class CheckTest(unittest.TestCase):
    def table(self, slope, base_slope, gap, fixtures=40, failing=()):
        row = lambda s, g, f: {'slope': s, 'level_gap': g, 'fixtures': fixtures, 'failing_tenths': list(f)}
        return {'plus': {'K1': row(slope, gap, failing), 'cagey': row(base_slope, 0.0, ())}}

    def test_slope_inside_or_closer_than_the_baseline(self):
        self.assertTrue(ahr.calibration_check(self.table(1.05, 1.30, 0.01), 'K1', 'cagey')['passes'])
        self.assertTrue(ahr.calibration_check(self.table(1.20, 1.30, 0.01), 'K1', 'cagey')['passes'])
        self.assertFalse(ahr.calibration_check(self.table(1.35, 1.30, 0.01), 'K1', 'cagey')['passes'])

    def test_level_gap_and_tenths_fail_a_judged_band(self):
        self.assertFalse(ahr.calibration_check(self.table(1.0, 1.0, 0.06), 'K1', 'cagey')['passes'])
        self.assertFalse(ahr.calibration_check(self.table(1.0, 1.0, 0.0, failing=({'fails': True},)), 'K1',
                                               'cagey')['passes'])

    def test_a_small_band_is_reported_but_not_judged(self):
        check = ahr.calibration_check(self.table(1.6, 1.0, 0.2, fixtures=10), 'K1', 'cagey')
        self.assertTrue(check['passes'])
        self.assertFalse(check['bands']['plus']['judged'])

    def test_one_pick_per_fixture_by_the_views_no_loss(self):
        frame = pd.DataFrame({'fixture_key': ['a', 'a', 'b'], 'p_cagey': [0.7, 0.8, 0.6], 'price': [1.5, 1.4, 1.6],
                              'cagey_fair_odds': [1.4, 1.3, 1.5], 'cagey_expected_return': [0.0, 0.0, 0.0]})
        chosen = ahr.picks(frame, 'cagey', 'cagey')
        self.assertEqual(list(chosen.p_cagey), [0.8, 0.6])
        guarded = ahr.picks(frame.assign(cagey_fair_odds=[1.4, 1.1, 1.5]), 'cagey', 'cagey')  # 1.4 > 1.15 x 1.1
        self.assertEqual(list(guarded.p_cagey), [0.7, 0.6])


if __name__ == '__main__':
    unittest.main()
