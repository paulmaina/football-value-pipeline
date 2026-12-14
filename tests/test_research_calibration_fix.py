"""The research calibration fix study (scripts/research_calibration_fix.py): fixtures only, no archived run read."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import research_calibration_fix as rcf  # noqa: E402

LINES = [x / 4 for x in range(-12, 13)]


def distribution(seed: int = 0) -> tuple:
    rng = np.random.default_rng(seed)
    margins = np.arange(-6, 7)
    probs = rng.random(len(margins)) + 0.05
    return margins, probs / probs.sum()


class NoLossTest(unittest.TestCase):
    def test_threshold_matches_settlement_on_every_line(self):
        margins, probs = distribution()
        dist = rcf.on_support(margins, probs)[None, :]
        for side, sign in (('home', 1), ('away', -1)):
            for line in LINES:
                mass = eh._mass((margins, probs), side, line)
                expected = mass[0] + mass[1] + mass[2]  # won, half won or pushed: net >= 0
                got = rcf.no_loss(dist, np.array([0]), np.array([sign]),
                                  np.array([-int(np.floor(line + 1e-9))]))[0]
                self.assertAlmostEqual(got, expected, places=12, msg=(side, line))

    def test_support_folds_tails(self):
        out = rcf.on_support([-20, 0, 20], [0.25, 0.5, 0.25])
        self.assertAlmostEqual(out[0], 0.25)
        self.assertAlmostEqual(out[-1], 0.25)
        self.assertAlmostEqual(out.sum(), 1.0)

    def test_bands(self):
        self.assertEqual([rcf.band(x) for x in (-2.0, -1.5, -1.25, -0.25, 0.0, 0.25, 1.25, 1.5, 2.5)],
                         ['minus_big', 'minus_big', 'minus', 'minus', 'zero', 'plus', 'plus', 'plus_big',
                          'plus_big'])


class LeverTest(unittest.TestCase):
    def test_supremacy_scale_keeps_total(self):
        rates = [1.9, 0.8]
        for k in (0.8, 0.9, 1.0, 1.1):
            h, a = rcf.lever_rates(rates, 'S', k)
            self.assertAlmostEqual(h + a, 2.7)
            self.assertAlmostEqual(h - a, k * 1.1)

    def test_neutral_values_are_identity(self):
        self.assertEqual(rcf.lever_rates([1.4, 1.1], 'S', 1.0), [1.4, 1.1])
        self.assertEqual(rcf.lever_rates([1.4, 1.1], 'V', 0.3), [1.4, 1.1])


def frame(p, y, keys=None, weeks=None, band='plus'):
    n = len(p)
    return pd.DataFrame({'p_base': p, 'y': y, 'fixture_key': keys if keys is not None else [f'f{i}' for i in range(n)],
                         'week': weeks if weeks is not None else [f'w{i % 10}' for i in range(n)], 'band': band})


class MeasureTest(unittest.TestCase):
    def test_tenth_band_fails_on_gap_alone_with_30_matches(self):
        p = np.full(40, 0.75)
        y = np.r_[np.ones(26), np.zeros(14)]  # 65% observed: 10 points off
        bands = rcf.tenth_bands(p, y, [f'f{i}' for i in range(40)])
        self.assertTrue(bands[0]['fails'])
        few = rcf.tenth_bands(p[:20], y[:20], [f'f{i}' for i in range(20)])
        self.assertFalse(few[0]['fails'])  # under 30 matches: not checked
        nested = rcf.tenth_bands(p, y, [f'f{i % 20}' for i in range(40)])
        self.assertFalse(nested[0]['fails'])  # 40 events but only 20 distinct matches

    def test_gain_sign_and_verdict(self):
        rng = np.random.default_rng(3)
        n = 4000
        truth = rng.uniform(0.3, 0.9, n)
        y = (rng.random(n) < truth).astype(int)
        sharp = np.clip(0.5 + 1.6 * (truth - 0.5), 0.02, 0.98)  # overconfident baseline
        f = frame(sharp, y)
        f['p_cand'] = truth
        g = rcf.gain(f, 'p_cand', 'p_base', 0.05)
        self.assertGreater(g['log_loss_gain'], 0)
        self.assertGreater(g['interval']['low'], 0)
        cal = rcf.calibration_verdict(f, 'p_cand', 'p_base')
        self.assertTrue(cal['cells']['all']['slope_ok'])
        self.assertFalse(rcf.calibration_verdict(f, 'p_base', 'p_base')['cells']['all']['slope_ok'])

    def test_verdict_needs_both_groups(self):
        rng = np.random.default_rng(5)
        rows = []
        for group in rcf.GROUPS:
            for phase in rcf.SCORED_PERIODS:
                n = 3000
                truth = rng.uniform(0.3, 0.9, n)
                y = (rng.random(n) < truth).astype(int)
                f = frame(np.clip(0.5 + 1.6 * (truth - 0.5), 0.02, 0.98), y,
                          keys=[f'{group}{phase}{i}' for i in range(n)], weeks=[f'{phase}{i % 12}' for i in range(n)])
                f['p_cand'] = truth if group == rcf.EIGHT else f.p_base
                f['group'], f['phase'], f['in_window'] = group, phase, True
                rows.append(f)
        events = pd.concat(rows, ignore_index=True)
        out = rcf.verdict(events, 'p_cand', 'p_base', 0.05 / 4)
        self.assertTrue(out['groups'][rcf.EIGHT]['passes'])
        self.assertFalse(out['groups'][rcf.CHAMPIONSHIP]['passes'])
        self.assertFalse(out['qualifies'])


class CandidateStepTest(unittest.TestCase):
    """Step 5's per-offer no-loss: C6S2's frozen step for the baseline arm, the candidate's own step (and A3's league
    offsets) for the other; the candidate steps are fitted from synthetic events only."""

    PARAMS = {'A1': {'steps': {'blend|ah_plus': {'a': 0.2, 'b': 0.7}, 'c6_fallback|ah_plus': {'a': 0.3, 'b': 0.5}}},
              'A3': {'steps': {'blend|ah_plus': {'a': 0.2, 'b': 0.7}},
                     'offsets': {'Bundesliga': {'da': 0.1, 'db': -0.2}}}}

    def test_baseline_arm_is_live_c6s2(self):
        import research_no_loss_live as nll
        info = {'fresh': True, 'league_key': 'Bundesliga'}
        self.assertAlmostEqual(rcf.arm_no_loss(0.8, 'ah_plus', info, 'C6S2', self.PARAMS, 'A1'),
                               nll.calibrated(0.8, 'ah_plus', 'blend'), places=12)

    def test_candidate_step_and_offsets(self):
        p = 0.8
        x = math.log(p / (1 - p))
        fresh = {'fresh': True, 'league_key': 'Bundesliga'}
        stale = {'fresh': False, 'league_key': 'EPL'}
        self.assertAlmostEqual(rcf.arm_no_loss(p, 'ah_plus', fresh, 'candidate', self.PARAMS, 'A1'),
                               1 / (1 + math.exp(-(0.2 + 0.7 * x))), places=12)
        self.assertAlmostEqual(rcf.arm_no_loss(p, 'ah_plus', stale, 'candidate', self.PARAMS, 'A1'),
                               1 / (1 + math.exp(-(0.3 + 0.5 * x))), places=12)
        self.assertAlmostEqual(rcf.arm_no_loss(p, 'ah_plus', fresh, 'candidate', self.PARAMS, 'A3'),
                               1 / (1 + math.exp(-(0.3 + 0.5 * x))), places=12)
        other = {'fresh': True, 'league_key': 'EPL'}  # no offset fitted: the pooled step
        self.assertAlmostEqual(rcf.arm_no_loss(p, 'ah_plus', other, 'candidate', self.PARAMS, 'A3'),
                               1 / (1 + math.exp(-(0.2 + 0.7 * x))), places=12)


if __name__ == '__main__':
    unittest.main()
