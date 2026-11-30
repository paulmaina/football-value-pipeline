"""Cagey margin sharpening (docs/plan.md, Phase 3e): the offline candidate S1, S2 and the #248 reference.

  * s = 1 and a = 1 return today's distribution byte for byte;
  * S1 and S2 keep the draw mass exactly, every result sums to 1, S1's non-zero mean is s times today's;
  * no-loss stays monotone across the AH ladder; quarter and whole lines settle as before;
  * the fit recovers a known s, stays inside its bounds and only uses the matches it is given;
  * the switch is off, nothing live imports the module, and harness candidate S1 is D_pow2's grid tilted.
"""
from __future__ import annotations

import ast
import json
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import skellam

import ah_blend as ab
import cagey_margin_sharpen as cms
import evaluation_harness as eh

REPO = Path(__file__).resolve().parents[1]


def skellam_dist(home, away):
    return ab.align(ab.SUPPORT, skellam.pmf(ab.SUPPORT, home, away))


DISTS = np.stack([skellam_dist(1.9, 0.8), skellam_dist(0.7, 1.6), skellam_dist(1.3, 1.1), skellam_dist(2.8, 0.4)])


class IdentityTest(unittest.TestCase):
    def test_parameter_one_is_today_byte_for_byte(self):
        for name in cms.TRANSFORMS:
            out = cms.apply(name, DISTS, 1.)
            self.assertEqual(out.tobytes(), DISTS.tobytes(), name)
            self.assertIsNot(out, DISTS)
            self.assertEqual(cms.apply(name, DISTS[0], 1.).tobytes(), DISTS[0].tobytes(), name)

    def test_grid_tilt_at_one_is_the_grid(self):
        grid = np.outer([.3, .4, .2, .1], [.4, .35, .2, .05])
        self.assertEqual(cms.tilt_grid(grid, 1.).tobytes(), grid.tobytes())


class ShapeTest(unittest.TestCase):
    def test_s1_keeps_the_draw_and_scales_the_non_zero_mean(self):
        for s in (.8, .95, 1.07, 1.25, 1.5):
            q = cms.tilt(DISTS, s)
            np.testing.assert_array_equal(q[:, ab.ZERO], DISTS[:, ab.ZERO])
            np.testing.assert_allclose(q.sum(axis=1), 1., atol=1e-12)
            self.assertTrue((q >= 0).all())
            np.testing.assert_allclose(cms.mean_margin_nonzero(q), s * cms.mean_margin_nonzero(DISTS), atol=1e-11)

    def test_s1_moves_the_favourite_away_from_the_draw(self):
        q = cms.tilt(DISTS, 1.2)
        before, after = ab.one_x_two(DISTS), ab.one_x_two(q)
        np.testing.assert_allclose(after[:, 1], before[:, 1], atol=0)
        fav = before[:, 0] > before[:, 2]
        self.assertTrue((after[fav, 0] > before[fav, 0]).all())
        self.assertTrue((after[~fav, 2] > before[~fav, 2]).all())
        flat = cms.tilt(DISTS, .85)
        self.assertTrue((ab.one_x_two(flat)[fav, 0] < before[fav, 0]).all())

    def test_s1_leaves_a_level_match_level(self):
        level = ab.align(ab.SUPPORT, skellam.pmf(ab.SUPPORT, 1.2, 1.2))
        level = (level + level[::-1]) / 2
        np.testing.assert_allclose(cms.tilt(level, 1.4), level, atol=1e-15)

    def test_s2_keeps_the_draw_and_sums_to_one(self):
        for a in (.8, 1.1, 1.5):
            q = cms.temper_nonzero(DISTS, a)
            np.testing.assert_array_equal(q[:, ab.ZERO], DISTS[:, ab.ZERO])
            np.testing.assert_allclose(q.sum(axis=1), 1., atol=1e-12)

    def test_ref_is_prs_248_power(self):
        q = cms.temper_all(DISTS, 1.04)
        np.testing.assert_array_equal(q, ab.log_pool(DISTS, DISTS, 1.04, 0.))
        self.assertFalse(np.allclose(q[:, ab.ZERO], DISTS[:, ab.ZERO]))

    def test_grid_tilt_prices_the_tilted_margins(self):
        rng = np.random.default_rng(3)
        grid = rng.random((8, 8)) * np.outer(np.exp(-np.arange(8) / 1.5), np.exp(-np.arange(8) / 1.1))
        grid /= grid.sum()
        tilted = cms.tilt_grid(grid, 1.3)
        h, a = np.indices(grid.shape)
        margins = np.arange(-7, 8)
        p = np.array([grid[h - a == m].sum() for m in margins])
        q = np.array([tilted[h - a == m].sum() for m in margins])
        np.testing.assert_allclose(q, cms.tilt(p, 1.3, margins), atol=1e-14)
        self.assertAlmostEqual(tilted.sum(), 1., places=12)
        for m in (-2, 1, 3):  # each margin keeps its shape across scores
            cells = h - a == m
            np.testing.assert_allclose(tilted[cells] / tilted[cells].sum(), grid[cells] / grid[cells].sum(), atol=1e-12)

    def test_bad_inputs_are_refused(self):
        with self.assertRaises(ValueError):
            cms.tilt(DISTS, 0.)
        with self.assertRaises(ValueError):
            cms.tilt(DISTS, 9.)  # the mean would leave the support
        with self.assertRaises(ValueError):
            cms.apply('S9', DISTS, 1.1)
        with self.assertRaises(ValueError):
            cms.tilt(np.full(len(ab.SUPPORT), np.nan), 1.1)


class PricingTest(unittest.TestCase):
    LINES = tuple(i / 4 for i in range(-12, 13))

    def no_loss(self, p, side, line):
        out = ab.ah_outcomes(p, side, line)
        return out['p_win'] + out['p_half_win'] + out['p_push']

    def test_no_loss_stays_monotone_across_lines(self):
        for name, parameter in (('S1', 1.3), ('S1', .85), ('S2', 1.2), ('REF', 1.05)):
            for p in cms.apply(name, DISTS, parameter):
                for side in ('home', 'away'):
                    curve = [self.no_loss(p, side, line) for line in self.LINES]
                    self.assertTrue(all(b >= a - 1e-12 for a, b in zip(curve, curve[1:])), (name, side))

    def test_quarter_and_whole_lines_settle_from_the_margins(self):
        q = cms.tilt(DISTS[0], 1.2)
        P = dict(zip(ab.SUPPORT.tolist(), q))
        whole = ab.ah_outcomes(q, 'home', -1.)  # wins on 2+, push on 1
        self.assertAlmostEqual(whole['p_win'], sum(v for m, v in P.items() if m >= 2), places=14)
        self.assertAlmostEqual(whole['p_push'], P[1], places=14)
        self.assertAlmostEqual(whole['p_loss'], sum(v for m, v in P.items() if m <= 0), places=14)
        quarter = ab.ah_outcomes(q, 'home', -.75)  # wins on 2+, half win on 1
        self.assertAlmostEqual(quarter['p_win'], sum(v for m, v in P.items() if m >= 2), places=14)
        self.assertAlmostEqual(quarter['p_half_win'], P[1], places=14)
        plus = ab.ah_outcomes(q, 'away', .25)  # away +0.25: wins when home margin < 0, half win on a draw
        self.assertAlmostEqual(plus['p_win'], sum(v for m, v in P.items() if m < 0), places=14)
        self.assertAlmostEqual(plus['p_half_win'], P[0], places=14)
        self.assertAlmostEqual(plus['p_loss'], sum(v for m, v in P.items() if m > 0), places=14)
        minus = ab.ah_outcomes(q, 'home', -.25)  # home -0.25: half loss on a draw
        self.assertAlmostEqual(minus['p_half_loss'], P[0], places=14)
        for out in (whole, quarter, plus, minus):
            self.assertAlmostEqual(sum(out[k] for k in ab.KINDS), 1., places=12)

    def test_double_chance_and_draw_no_bet_follow_the_kept_draw(self):
        q = cms.tilt(DISTS, 1.25)
        np.testing.assert_allclose(ab.double_chance(q)[:, 2], ab.double_chance(DISTS)[:, 2], atol=1e-15)
        dnb = [ab.ah_outcomes(x, 'home', 0.)['p_push'] for x in q]
        np.testing.assert_allclose(dnb, DISTS[:, ab.ZERO], atol=0)


class FitTest(unittest.TestCase):
    def sample(self, s, n=6000, seed=11):
        rng = np.random.default_rng(seed)
        rates = rng.uniform(.6, 2.4, size=(n, 2))
        p = np.stack([skellam_dist(h, a) for h, a in rates])
        truth = cms.tilt(p, s)
        margins = [int(rng.choice(ab.SUPPORT, p=row)) for row in truth]
        return p, margins

    def test_the_fit_recovers_a_known_s(self):
        p, margins = self.sample(1.2)
        fitted = cms.fit('S1', p, margins)
        self.assertAlmostEqual(fitted['parameter'], 1.2, delta=.06)
        self.assertGreater(fitted['in_sample_gain_x1000'], 0)
        self.assertFalse(fitted['at_bound'])

    def test_the_fit_stays_inside_its_bounds(self):
        p, margins = self.sample(1.)
        flipped = [-m for m in margins]  # every favourite loses: the likelihood wants s far below 0.8
        fitted = cms.fit('S1', p, flipped)
        self.assertGreaterEqual(fitted['parameter'], cms.BOUNDS[0])
        self.assertTrue(fitted['at_bound'])
        for name in ('S2', 'REF'):
            out = cms.fit(name, p[:500], margins[:500])
            self.assertTrue(cms.BOUNDS[0] <= out['parameter'] <= cms.BOUNDS[1])

    def test_month_lookup(self):
        self.assertEqual(cms.month_key('2026-03-17'), '2026-03-01')
        self.assertIsNone(cms.parameter_for('S1', '2026-03-17', REPO / 'no_such_fits.json'))


class OfflineOnlyTest(unittest.TestCase):
    def test_switch_is_off(self):
        config = cms.load_config()
        self.assertFalse(config['enabled'])
        self.assertFalse(cms.enabled())
        self.assertEqual(config['bounds'], list(cms.BOUNDS))

    def test_nothing_live_imports_it(self):
        allowed = {'evaluation_harness.py', 'cagey_margin_sharpen.py'}
        for path in REPO.glob('*.py'):
            if path.name in allowed:
                continue
            tree = ast.parse(path.read_text(encoding='utf-8'))
            names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            names |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
            self.assertNotIn('cagey_margin_sharpen', names, path.name)

    def test_harness_registers_s1_on_d_pow2s_model(self):
        self.assertIn('S1', eh.CAGEY_CANDIDATES)
        self.assertNotIn('S1', eh.CANDIDATES)
        models = eh.cagey_candidate_models(['S1', 'D_pow2'])
        self.assertEqual(models['S1'][0], models['D_pow2'][0])
        self.assertEqual(models['S1'][1], models['D_pow2'][1])
        self.assertIn('cagey_margin_sharpen.py', eh.SETUP_FILES)
        self.assertIn('cagey_margin_sharpen_fits.json', eh.SETUP_FILES)

    def test_harness_s1_grid_is_d_pow2_tilted_by_the_months_fit(self):
        grid = np.outer([.25, .4, .2, .1, .05], [.45, .3, .15, .1])
        tilted = eh.margin_sharpened_grid('S1', grid, '2025-09-14', lambda name, date: 1.18)
        np.testing.assert_array_equal(tilted, cms.tilt_grid(grid, 1.18))
        with self.assertRaises(ValueError):
            eh.margin_sharpened_grid('S1', grid, '2025-09-14', lambda name, date: None)

    def test_committed_fits_use_only_earlier_matches(self):
        fits = json.loads(cms.FITS.read_text(encoding='utf-8'))
        self.assertEqual(fits['bounds'], list(cms.BOUNDS))
        self.assertEqual(set(fits['fits']), set(cms.TRANSFORMS))
        for name, months in fits['fits'].items():
            self.assertTrue(months, name)
            for month, entry in months.items():
                self.assertLess(entry['training_last_date'], month, (name, month))
                self.assertTrue(cms.BOUNDS[0] <= entry['parameter'] <= cms.BOUNDS[1])
        self.assertEqual(cms.parameter_for('S1', '2025-09-14'), fits['fits']['S1']['2025-09-01']['parameter'])
        self.assertIsNone(cms.parameter_for('S1', '2021-09-14'))

    def test_the_validation_declaration_is_not_a_holdout_declaration(self):
        path = REPO / 'evaluation' / 'declarations' / 'cagey_margin_sharpen_s1_validation.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual((data['candidate'], data['baseline']), ('S1', 'D_pow2'))
        self.assertIn('not a holdout declaration', data['scope'])
        cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
        with self.assertRaises(ValueError):  # the harness refuses it: a cagey candidate is never the baseline
            eh.validate_declaration(path, cfg, {'sha256': 'x'}, REPO / 'no_such_ledger.json')


if __name__ == '__main__':
    unittest.main()
