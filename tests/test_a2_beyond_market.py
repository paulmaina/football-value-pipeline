"""A2 beyond the market study (scripts/a2_beyond_market.py; evaluation only): locked inputs, fits, decision, report."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import a2_beyond_market as study  # noqa: E402


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def rows(n=20000, weight=0.0, seed=3):
    """Events whose outcome follows logit(cagey) + weight x logit(A2)."""
    rng = np.random.default_rng(seed)
    cagey, a2 = rng.normal(.7, .6, n), rng.normal(.7, .6, n)
    return pd.DataFrame({'p_cagey': sigmoid(cagey), 'p_A2': sigmoid(a2), 'family': 'ah_plus',
                         'y': (rng.random(n) < sigmoid(cagey + weight * a2)).astype(int),
                         'fixture_key': [f'f{i // 4}' for i in range(n)], 'week': [f'w{i % 50:02d}' for i in range(n)]})


class LockedTest(unittest.TestCase):
    def data(self, **changes):
        fixtures = [{'fixture_key': 'a', 'phase': 'development', 'date': '2024-01-01'},
                    {'fixture_key': 'b', 'phase': 'validation', 'date': '2026-01-15'},
                    {'fixture_key': 'c', 'phase': 'retrospective', 'date': '2026-02-01'}]
        return {'fixtures': fixtures, 'inputs': {k: {} for k in 'abc'}, 'leakage': {'holdout_fixtures_built': 0}, **changes}

    def test_only_development_and_validation_are_read(self):
        out = study.locked(self.data())
        self.assertEqual([f['fixture_key'] for f in out['fixtures']], ['a', 'b'])
        self.assertEqual(set(out['inputs']), {'a', 'b'})

    def test_leakage_or_a_late_match_is_refused(self):
        with self.assertRaises(ValueError):
            study.locked(self.data(leakage={'holdout_fixtures_built': 1}))
        with self.assertRaises(ValueError):
            study.locked(self.data(fixtures=[{'fixture_key': 'd', 'phase': 'validation', 'date': '2026-01-16'}]))


class WeightTest(unittest.TestCase):
    def test_a_real_weight_is_found_and_a_null_one_is_not(self):
        real = study.weights(rows(weight=.5), 'p_cagey', samples=200)['a2']
        self.assertTrue(real['clear_above_zero'])
        self.assertAlmostEqual(real['value'], .5, delta=.1)
        self.assertFalse(study.weights(rows(weight=0.), 'p_cagey', samples=200)['a2']['clear_above_zero'])

    def test_a_drawn_week_counts_as_its_rows_repeated(self):
        part = rows(400)
        x, y = study.design(part, ('p_cagey', 'p_A2')), part.y.to_numpy(float)
        w = np.random.default_rng(1).integers(0, 4, len(part))
        np.testing.assert_allclose(study.fit(x, y, w.astype(float)), study.fit(np.repeat(x, w, 0), np.repeat(y, w)),
                                   atol=1e-8)

    def test_gain_is_positive_when_the_candidate_is_better(self):
        part = rows()
        self.assertGreater(study.gain(part, part.p_A2, part.p_cagey)['low'], 0)


class PinnacleTest(unittest.TestCase):
    def test_the_quoted_pair_prices_a_half_goal_main_line_only(self):
        events = pd.DataFrame({'fixture_key': ['a'] * 3, 'price_kind': ['quoted main line'] * 2 + ['priced from M'],
                               'line': [-.5, .5, -1.5], 'side_sign': [1, -1, 1], 'p_grid_M': [.1, .2, .3]})
        data = {'fixtures': [{'fixture_key': 'a', 'ah': (-.5, 1.8, 2.1)}]}
        home = (1 / 1.8) / (1 / 1.8 + 1 / 2.1)
        np.testing.assert_allclose(study.pinnacle(events, data), [home, 1 - home, .3])
        quarter = events.assign(line=[-.25, .25, 0.])
        np.testing.assert_allclose(study.pinnacle(quarter, data), events.p_grid_M)


class CommittedResultTest(unittest.TestCase):
    def setUp(self):
        self.result = json.loads((study.OUT / 'results.json').read_text(encoding='utf-8'))

    def test_the_decision_needs_both_periods_beside_the_cagey_tier(self):
        self.assertEqual(self.result['decision'], study.decision(self.result))
        one = json.loads(json.dumps(self.result))
        one['events']['views']['cagey']['development']['a2']['clear_above_zero'] = True
        one['events']['views']['cagey']['validation']['a2']['clear_above_zero'] = False
        self.assertFalse(study.decision(one)['a2_adds'])
        one['events']['views']['cagey']['validation']['a2']['clear_above_zero'] = True
        self.assertTrue(study.decision(one)['a2_adds'])

    def test_the_report_is_the_results(self):
        self.assertEqual((study.OUT / 'report.md').read_text(encoding='utf-8'), study.report(self.result))

    def test_no_leakage_and_gains_add_up(self):
        self.assertFalse(any(self.result['leakage'].values()))
        for part in ('events', 'master_picks'):
            for v in self.result[part]['views'].values():
                self.assertAlmostEqual(v['gain_over_raw']['value'], v['recalibrated_over_raw']['value']
                                       + v['gain_over_recalibrated']['value'], places=6)


if __name__ == '__main__':
    unittest.main()
