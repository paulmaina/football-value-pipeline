"""The AH blend (ah_blend.py) and its offline study (scripts/ah_blend_report.py). Offline only; nothing live reads
either."""
import gzip
import json
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

import ah_blend as ab
import evaluation_harness as eh
from scripts import ah_blend_report as report


def margin_dist(lam_home, lam_away):
    """Independent Poisson margin distribution on SUPPORT."""
    goals = np.arange(15)
    ph = np.exp(-lam_home) * lam_home ** goals / np.array([math.factorial(int(g)) for g in goals])
    pa = np.exp(-lam_away) * lam_away ** goals / np.array([math.factorial(int(g)) for g in goals])
    grid = np.outer(ph, pa)
    h, a = np.indices(grid.shape)
    return ab.align((h - a).ravel(), grid.ravel())


def synthetic(n, w1, w2, delta=0., seed=1):
    """Cagey and research views of n matches, and margins drawn from their pool with the given weights."""
    rng = np.random.default_rng(seed)
    cagey, research, margins = [], [], []
    for _ in range(n):
        lh, la = rng.uniform(.8, 2.2), rng.uniform(.6, 1.8)
        c = margin_dist(lh, la)
        r = margin_dist(lh * rng.lognormal(0, .25), la * rng.lognormal(0, .25))
        p = ab.log_pool(c, r, w1, w2, delta)
        cagey.append(c)
        research.append(r)
        margins.append(int(rng.choice(ab.SUPPORT, p=p)))
    return np.array(cagey), np.array(research), np.array(margins)


class AlignTest(unittest.TestCase):
    def test_tails_are_lumped_and_normalised(self):
        out = ab.align([-12, -1, 0, 1, 11], [.1, .2, .3, .2, .2])
        self.assertAlmostEqual(out.sum(), 1.)
        self.assertAlmostEqual(out[0], .1)
        self.assertAlmostEqual(out[-1], .2)
        self.assertAlmostEqual(out[ab.ZERO], .3)

    def test_refuses_invalid(self):
        with self.assertRaises(ValueError):
            ab.align([0, 1], [.5, float('nan')])
        with self.assertRaises(ValueError):
            ab.align([0, .5], [.5, .5])
        with self.assertRaises(ValueError):
            ab.align([0, 1], [0., 0.])


class PoolTest(unittest.TestCase):
    def test_pool_identities(self):
        c, r = margin_dist(1.5, 1.), margin_dist(1.1, 1.3)
        np.testing.assert_allclose(ab.log_pool(c, r, 1., 0.), c, atol=1e-12)
        np.testing.assert_allclose(ab.log_pool(c, r, 0., 1.), r, atol=1e-12)
        geometric = np.sqrt(c * r) / np.sqrt(c * r).sum()
        np.testing.assert_allclose(ab.log_pool(c, r, .5, .5), geometric, atol=1e-12)
        stacked = ab.log_pool(np.array([c, r]), np.array([r, c]), .7, .2)
        np.testing.assert_allclose(stacked[0], ab.log_pool(c, r, .7, .2), atol=1e-12)

    def test_draw_term_moves_only_margin_zero(self):
        c = margin_dist(1.4, 1.1)
        out = ab.with_draw(c, .2)
        ratio = out / c
        self.assertAlmostEqual(ratio[ab.ZERO] / ratio[ab.ZERO + 1], math.exp(.2))
        np.testing.assert_allclose(np.delete(ratio, ab.ZERO), ratio[0])
        np.testing.assert_allclose(ab.log_pool(c, c, 1., 0., .2), out, atol=1e-12)

    def test_fit_recovers_weights(self):
        c, r, m = synthetic(6000, .8, .3)
        fit = ab.fit_pool(c, r, m)
        self.assertTrue(fit['converged'])
        self.assertAlmostEqual(fit['w1'], .8, delta=.12)
        self.assertAlmostEqual(fit['w2'], .3, delta=.12)

    def test_research_without_information_gets_no_weight(self):
        c, r, m = synthetic(6000, 1., 0., seed=2)
        fit = ab.fit_pool(c, r, m)
        self.assertAlmostEqual(fit['w1'], 1., delta=.12)
        self.assertAlmostEqual(fit['w2'], 0., delta=.1)

    def test_power_fit_recovers_sharpening(self):
        c, r, m = synthetic(6000, 1.2, 0., seed=6)
        fit = ab.fit_power(c, m)
        self.assertTrue(fit['converged'])
        self.assertAlmostEqual(fit['a'], 1.2, delta=.1)
        np.testing.assert_allclose(ab.log_pool(c[0], r[0], fit['a'], 0.),
                                   c[0] ** fit['a'] / (c[0] ** fit['a']).sum(), atol=1e-12)

    def test_joint_draw_fit_and_delta_alone(self):
        c, r, m = synthetic(8000, 1., 0., delta=.25, seed=3)
        joint = ab.fit_pool(c, r, m, draw=True)
        self.assertTrue(joint['converged'])
        self.assertAlmostEqual(joint['delta'], .25, delta=.1)
        alone = ab.fit_draw_delta(c, m)
        self.assertAlmostEqual(alone['delta'], .25, delta=.1)

    def test_week_weights_resample_whole_weeks(self):
        weeks = np.array(['a', 'a', 'b', 'c', 'c', 'c'])
        draws = list(ab.week_weights(weeks, 50, seed=7))
        self.assertEqual(len(draws), 50)
        for w in draws:
            self.assertEqual(w[0], w[1])
            self.assertTrue(w[3] == w[4] == w[5])
            self.assertEqual(w[0] + w[2] + w[3], 3)  # three weeks drawn per sample
        again = list(ab.week_weights(weeks, 50, seed=7))
        np.testing.assert_array_equal(np.array(draws), np.array(again))

    def test_logistic_recovers_coefficients(self):
        rng = np.random.default_rng(4)
        x = np.column_stack([np.ones(20000), rng.normal(size=20000), rng.normal(size=20000)])
        beta = np.array([.1, 1.2, -.4])
        y = (rng.uniform(size=20000) < 1 / (1 + np.exp(-x @ beta))).astype(float)
        fit, ok = ab.fit_logistic(x, y)
        self.assertTrue(ok)
        np.testing.assert_allclose(fit, beta, atol=.06)


class PricingTest(unittest.TestCase):
    def test_quarter_and_whole_lines(self):
        draw = np.zeros(len(ab.SUPPORT))
        draw[ab.ZERO] = 1.
        self.assertEqual(ab.ah_outcomes(draw, 'home', -.25)['p_half_loss'], 1.)
        self.assertEqual(ab.ah_outcomes(draw, 'home', .25)['p_half_win'], 1.)
        self.assertEqual(ab.ah_outcomes(draw, 'away', 0.)['p_push'], 1.)
        self.assertEqual(ab.ah_outcomes(draw, 'home', .5)['p_win'], 1.)
        with self.assertRaises(ValueError):
            ab.ah_outcomes(draw, 'home', .3)

    def test_sides_mirror_and_sum_to_one(self):
        p = margin_dist(1.7, 1.)
        for line in np.arange(-2.5, 2.75, .25):
            home = ab.ah_outcomes(p, 'home', line)
            away = ab.ah_outcomes(p, 'away', -line)
            self.assertAlmostEqual(sum(home.values()), 1.)
            for a, b in zip(ab.KINDS, reversed(ab.KINDS)):
                self.assertAlmostEqual(home[a], away[b])

    def test_fair_odds_have_zero_edge(self):
        p = margin_dist(1.6, 1.2)
        for line in (-1.25, -.75, -.5, 0., .25, 1.):
            out = ab.ah_outcomes(p, 'home', line)
            self.assertAlmostEqual(ab.edge(out, ab.fair_odds(out)), 0., places=10)

    def test_price_lines(self):
        p = margin_dist(1.6, 1.2)
        rows = ab.price_lines(p, {-.5: (1.9, 2.0), -1.: (None, None)})
        self.assertEqual([(r['side'], r['line']) for r in rows],
                         [('home', -1.), ('away', 1.), ('home', -.5), ('away', .5)])
        self.assertNotIn('edge', rows[0])
        quoted = rows[2]
        self.assertAlmostEqual(quoted['edge'], quoted['p_win'] * .9 - quoted['p_loss'])

    def test_realised_settlement_matches_outcomes(self):
        for margin in range(-4, 5):
            point = np.zeros(len(ab.SUPPORT))
            point[ab.margin_index(margin)] = 1.
            for side in ('home', 'away'):
                for line in np.arange(-2., 2.25, .25):
                    out = ab.ah_outcomes(point, side, line)
                    self.assertEqual(out[ab.KINDS[ab.realised_settlement(margin, side, line)]], 1.)

    def test_one_x_two_and_double_chance(self):
        p = margin_dist(1.5, 1.2)
        hda = ab.one_x_two(p)
        self.assertAlmostEqual(hda.sum(), 1.)
        self.assertAlmostEqual(hda[1], p[ab.ZERO])
        dc = ab.double_chance(p)
        np.testing.assert_allclose(dc, [hda[0] + hda[1], hda[1] + hda[2], hda[0] + hda[2]])
        self.assertAlmostEqual(ab.cover_probability(p, 'home', -.5), hda[0])


def synthetic_rows(seed=5):
    """Dataset rows across every fold, shaped as build_dataset writes them; margins drawn from a pool that gives the
    research view some weight."""
    rng = np.random.default_rng(seed)
    rows = []
    phases = (('2022-08-06', '2025-06-28', 'development', 'pinnacle'), ('2025-07-05', '2026-01-10', 'validation', 'pinnacle'),
              ('2026-01-17', '2026-05-30', 'retrospective', 'bet365'))
    for start, end, phase, book in phases:
        for date in pd.date_range(start, end, freq='7D'):
            for k in range(4):
                lh, la = rng.uniform(.8, 2.2), rng.uniform(.6, 1.8)
                c = margin_dist(lh, la)
                r = margin_dist(lh * rng.lognormal(0, .3), la * rng.lognormal(0, .3))
                margin = int(rng.choice(ab.SUPPORT, p=ab.log_pool(c, r, .8, .3)))
                ph = 1 / (c[ab.SUPPORT > 0].sum() * 1.03)
                pd_ = 1 / (c[ab.ZERO] * 1.03)
                pa = 1 / (c[ab.SUPPORT < 0].sum() * 1.03)
                line = -.5 if c[ab.SUPPORT > 0].sum() > .45 else .25
                cover = ab.cover_probability(c, 'home', line)
                week = f'{date.isocalendar().year}-W{date.isocalendar().week:02d}'
                rows.append({'fixture_key': f'L|{date.date()}|H{k}|A{k}', 'league': 'L', 'date': str(date.date()),
                             'week': week, 'phase': phase, 'market_book': book, 'margin': margin,
                             'total_goals': abs(margin), 'hda': [ph, pd_, pa], 'ou': [1.9, 1.9],
                             'ah': [line, 1 / (cover * 1.027), 1 / ((1 - cover) * 1.027)],
                             'dist': {'M': c.tolist(), 'D': c.tolist(), 'D_pow2': None if k == 0 else c.tolist(),
                                      'C': r.tolist(), 'C6': r.tolist()}})
    return rows


class StudyTest(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))

    def test_study_runs_end_to_end(self):
        rows = synthetic_rows()
        summary = report.study(rows, self.cfg, weight_samples=20, sensitivity_samples=10)
        self.assertEqual(set(summary['folds']), {f['name'] for f in report.FOLDS})
        self.assertEqual(summary['dataset']['cagey_fallback_to_D'], len(rows) // 4)
        for fold in report.FOLDS:
            entry = summary['folds'][fold['name']]
            self.assertGreater(entry['train']['fixtures'], 0)
            self.assertGreater(entry['test']['fixtures'], 0)
        pooled = summary['pooled_held_out']['held_out']
        self.assertEqual(pooled['fixtures'], sum(summary['folds'][n]['test']['fixtures'] for n in report.HELD_OUT))
        self.assertEqual(set(pooled['means']['margin_log_loss']), set(report.MODELS))
        text = report.report(json.loads(json.dumps(summary, default=report._json)), 'abc')
        self.assertIn('## Verdict', text)
        self.assertIn('Holdout (Step 5): not scored', text)

    def test_folds_are_time_ordered_and_never_train_on_their_test_block(self):
        data = report.arrays(synthetic_rows(), self.cfg)
        for fold in report.FOLDS:
            train, test = report.fold_masks(data, fold)
            self.assertFalse((train & test).any())
            self.assertLess(data['date'][train].max(), data['date'][test].min())
            self.assertTrue(set(data['phase'][train]) <= {'development', 'validation'})

    def test_synthetic_prices_in_the_bet365_period(self):
        data = report.arrays(synthetic_rows(), self.cfg)
        bet365 = data['market_book'] == 'bet365'
        margin = data['synthetic_ah_margin']
        implied = 1 / data['price_home'][bet365] + 1 / data['price_away'][bet365]
        np.testing.assert_allclose(implied, 1 + margin)
        np.testing.assert_allclose(data['price_home'][~bet365], data['ah'][~bet365, 1])

    def test_main_line_settlements_match_the_harness(self):
        data = report.arrays(synthetic_rows()[:40], self.cfg)
        s = report.settlements(data['cagey'], data['line'])
        for i in range(len(s)):
            out = ab.ah_outcomes(data['cagey'][i], 'home', data['line'][i])
            np.testing.assert_allclose(s[i], [out[k] for k in ab.KINDS], atol=1e-12)

    def test_holdout_rows_are_refused(self):
        rows = synthetic_rows()[:3]
        rows[1]['phase'] = 'holdout'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'd.jsonl.gz'
            report.save_dataset(rows, path)
            with self.assertRaises(ValueError):
                report.load_dataset(path)


class MasterInputsTest(unittest.TestCase):
    def test_cagey_candidate_stored_only_when_computed(self):
        grid = np.full((3, 3), 1 / 9)
        row = pd.Series({'HomeTeam': 'H', 'AwayTeam': 'A', 'FTHG': 1, 'FTAG': 0})
        prices = {'hda': (2., 3.5, 4.), 'ou': (1.9, 1.9), 'ah': (-.5, 1.95, 1.95)}
        plain = eh.master_inputs({}, {k: grid for k in eh.MASTER_CANDIDATES}, prices, row)
        self.assertNotIn('D_pow2', plain)
        with_cagey = eh.master_inputs({}, {**{k: grid for k in eh.MASTER_CANDIDATES}, 'D_pow2': grid}, prices, row)
        self.assertEqual(with_cagey['D_pow2'], with_cagey['D'])
        self.assertEqual({k: v for k, v in with_cagey.items() if k != 'D_pow2'}, plain)


if __name__ == '__main__':
    unittest.main()
