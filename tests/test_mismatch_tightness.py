"""Mismatch tightness study helpers (scripts/mismatch_tightness.py; evaluation only): bands, quotes, the cover gap."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import mismatch_tightness as mt  # noqa: E402


def row(line=-0.5, ph=1.95, pa=1.95, hda=(1.8, 3.8, 4.5)):
    return {'AHCh': line, 'PCAHH': ph, 'PCAHA': pa, 'PSCH': hda[0], 'PSCD': hda[1], 'PSCA': hda[2]}


class BandTest(unittest.TestCase):
    def test_lower_edges_are_inclusive(self):
        cases = {0.0: 'lt35', 0.3499: 'lt35', 0.35: '35-50', 0.5: '50-65', 0.65: '65-80', 0.7999: '65-80',
                 0.8: 'ge80', 1.0: 'ge80'}
        for p, expected in cases.items():
            self.assertEqual(mt.mismatch_band(p), expected, p)


class QuoteTest(unittest.TestCase):
    def test_margin_is_removed_proportionally(self):
        q = mt.quote(row(ph=1.90, pa=2.00), mt.QUOTES['closing'])
        self.assertAlmostEqual(q['q'], (1 / 1.90) / (1 / 1.90 + 1 / 2.00))
        self.assertAlmostEqual(q['pH'] + q['pD'] + q['pA'], 1.0)

    def test_invalid_quotes_are_refused(self):
        cols = mt.QUOTES['closing']
        self.assertIsNone(mt.quote(row(line=-0.3), cols))           # not a quarter line
        self.assertIsNone(mt.quote(row(ph=1.0), cols))              # price not above 1
        self.assertIsNone(mt.quote(row(ph=1.5, pa=1.5), cols))      # overround above 1.20
        self.assertIsNone(mt.quote({**row(), 'PSCD': float('nan')}, cols))

    def test_pinnacle_no_loss_only_where_its_prices_fix_it(self):
        q, pH, pD = 0.55, 0.45, 0.27
        self.assertEqual(mt.implied_no_loss(-1.5, q, pH, pD), q)
        self.assertEqual(mt.implied_no_loss(0.5, q, pH, pD), q)
        for line in (0.0, 0.25, 0.75):
            self.assertAlmostEqual(mt.implied_no_loss(line, q, pH, pD), pH + pD)
        for line in (-0.25, -0.75, -1.0):
            self.assertEqual(mt.implied_no_loss(line, q, pH, pD), pH)
        for line in (1.0, -1.25, 1.25, -1.75, -2.0):
            self.assertIsNone(mt.implied_no_loss(line, q, pH, pD))


class CoverGapTest(unittest.TestCase):
    def frame(self, rows):
        return pd.DataFrame([{'week': f'2023-W{i:02d}', 'line': -1.0, 'p_home_win': 0.6, 'q': q, 'w_home': w,
                              'l_home': l, 'w_away': l, 'l_away': w, 'no_loss_home': float(l == 0),
                              'implied_no_loss_home': None, 'fav_home': True} for i, (q, w, l) in enumerate(rows)])

    def test_pushes_carry_no_weight(self):
        g = self.frame([(0.5, 1, 0), (0.5, 0, 1), (0.5, 0, 0), (0.5, 0, 0)])
        r = mt.priced_vs_actual(g)
        self.assertAlmostEqual(r['home']['priced_cover'], 0.5)
        self.assertAlmostEqual(r['home']['observed_cover'], 0.5)
        self.assertAlmostEqual(r['home']['cover_gap'], 0.0)
        self.assertEqual(r['home']['pushes'], 2)

    def test_half_results_and_direction(self):
        g = self.frame([(0.5, 0.5, 0), (0.5, 0, 1), (0.5, 0, 1)])
        r = mt.priced_vs_actual(g)
        self.assertAlmostEqual(r['home']['observed_cover'], 0.5 / 2.5)
        self.assertLess(r['home']['cover_gap'], 0)
        self.assertEqual(r['favourite']['direction'], 'less')

    def test_fair_price_breaks_even(self):
        g = self.frame([(0.25, 1, 0), (0.25, 0, 1), (0.25, 0, 1), (0.25, 0, 1)])
        r = mt.priced_vs_actual(g)
        self.assertAlmostEqual(r['home']['cover_gap'], 0.0)
        self.assertAlmostEqual(r['home']['fair_return'], 0.0)

    def test_bets_settle_at_the_offered_odds_inside_the_window(self):
        g = pd.DataFrame({'ph': [1.9, 2.1, 1.5], 'pa': [1.95, 1.8, 2.6], 'w_home': [1, 1, 0.5], 'l_home': [0, 0, 0],
                          'w_away': [0, 0, 0], 'l_away': [1, 1, 0.5], 'week': ['a', 'b', 'c']})
        b = mt.bets(g, 'home')
        self.assertEqual(list(b.price), [1.9, 1.5])
        self.assertEqual([round(x, 6) for x in b.ret], [0.9, 0.25])


class LockedPeriodsTest(unittest.TestCase):
    def test_only_development_and_validation_are_read(self):
        with mock.patch.object(mt.eh, 'phase', return_value='holdout'):
            with self.assertRaises(ValueError):
                mt.matches('closing')

    def test_window_ends_before_the_holdout(self):
        self.assertEqual(mt.END, pd.Timestamp('2026-01-16'))


if __name__ == '__main__':
    unittest.main()
