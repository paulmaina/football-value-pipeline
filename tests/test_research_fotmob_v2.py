"""Phase 10 step 4 candidates (research_fotmob_v2): stale rows equal C6, the fit reads development only, a planted
effect is recovered, match features reach their own side only, and nothing reads odds."""
from __future__ import annotations

import ast
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import research_fotmob_v2 as rf

REPO = Path(__file__).resolve().parents[1]


def side(value, n=8, names=None):
    return {name: (value, n) for name in (names or [x[0] for x in rf.SIDE_FEATURES['squad']])}


def synthetic(n_rows, seed=7, effect=0.0, family='squad'):
    """Research rows with C's rates and goals drawn with a planted alpha on the first squad feature."""
    rng = np.random.default_rng(seed)
    s = rf.spec([family])
    names = [x[0] for x in s['side']]
    research, features = [], []
    for i in range(n_rows):
        fh, fa = rng.normal(size=len(names)), rng.normal(size=len(names))
        home, away = 1.5, 1.1
        lh = np.log(home) + effect * fh[0]
        la = np.log(away) + effect * fa[0]
        research.append({'date': pd.Timestamp('2023-09-01') + pd.Timedelta(days=i // 10),
                         'goal_rates': [home, away], 'home_goals': int(rng.poisson(np.exp(lh))),
                         'away_goals': int(rng.poisson(np.exp(la)))})
        features.append(({n: (float(v), 8) for n, v in zip(names, fh)}, {n: (float(v), 8) for n, v in zip(names, fa)},
                         {}))
    return research, features, s


class SpecTest(unittest.TestCase):
    def test_parameters_cover_side_and_match_features(self):
        s = rf.spec(['rest', 'context'])
        names = rf.parameters(s)
        self.assertEqual(len(names), 2 * len(rf.SIDE_FEATURES['rest']) + 2 * len(rf.MATCH_FEATURES['context']))
        self.assertIn('delta_home_artificial_surface', names)
        self.assertEqual(rf.spec(['context', 'xg'])['families'], ('xg', 'context'))

    def test_the_follow_up_family_leaves_step_4_alone(self):
        self.assertEqual(rf.FAMILIES, ('xg', 'shots', 'team', 'squad', 'rest', 'context'))
        s = rf.spec(['dominance', 'xg'])
        self.assertEqual(s['families'], ('xg', 'dominance'))
        self.assertEqual([n for n, _, _ in s['side']],
                         ['npxg_for', 'npxg_against', 'finishing', 'goalkeeping', 'dominance', 'xpts_minus_points'])
        self.assertEqual([n for n, _, _ in rf.spec(['xg'])['side']],  # step 4's candidate, unchanged
                         ['npxg_for', 'npxg_against', 'finishing', 'goalkeeping'])
        with self.assertRaises(ValueError):
            rf.spec(['odds'])

    def test_side_values_read_the_dominance_family(self):
        team = {'stale': False, 'dominance': {'dominance': {'value': -0.12, 'n': 8},
                                              'xpts_minus_points': {'value': 0.3, 'n': 7}}}
        out = rf.side_values(team)
        self.assertEqual((out['dominance'], out['xpts_minus_points']), ((-0.12, 8), (0.3, 7)))
        self.assertEqual(rf.side_values({'stale': False})['dominance'], (None, 0))

    def test_a_missing_feature_on_either_side_gives_no_features(self):
        s = rf.spec(['squad'])
        full = {'home': side(1.0), 'away': side(2.0), 'match': {}}
        gap = {'home': side(1.0), 'away': {**side(2.0), 'xi_average_age': (None, 0)}, 'match': {}}
        out = rf.candidate_features([full, gap, None], s)
        self.assertIsNotNone(out[0])
        self.assertIsNone(out[1])
        self.assertIsNone(out[2])


class RatesTest(unittest.TestCase):
    def test_neutral_parameters_and_stale_rows_keep_c_rates_exactly(self):
        research, features, s = synthetic(50)
        features[3] = None
        adjusted, fits = rf.walk_forward(research, features, s, [(pd.Timestamp('2023-08-01'), pd.Timestamp('2024-01-01'))],
                                         pd.Timestamp('2025-07-01'), rf.PRIOR_SD)
        self.assertEqual(fits[0]['status'], 'warm_up')  # 0 rows before the origin
        np.testing.assert_array_equal(adjusted, np.array([r['goal_rates'] for r in research]))

    def test_match_features_reach_their_own_side_only(self):
        s = rf.spec(['context'])
        params = {p: 0. for p in rf.parameters(s)}
        params['delta_home_artificial_surface'] = 0.1
        vec = (np.zeros(0), np.zeros(0), np.array([0., 0., 0., 0., 1., 0.]))
        home, away = rf.adjusted_rates([1.5, 1.0], params, vec, s)
        self.assertAlmostEqual(home, 1.5 * np.exp(0.1))
        self.assertEqual(away, 1.0)


class FitTest(unittest.TestCase):
    def test_a_planted_effect_is_recovered_and_the_fit_reads_development_only(self):
        research, features, s = synthetic(4000, effect=0.15)
        fit_end = pd.Timestamp('2024-06-01')
        windows = [(pd.Timestamp('2024-09-01'), pd.Timestamp('2024-10-01'))]
        _, fits = rf.walk_forward(research, features, s, windows, fit_end, rf.PRIOR_SD)
        fit = fits[0]
        self.assertEqual(fit['status'], 'fitted')
        self.assertLess(fit['fit_rows_last_date'], '2024-06-01')
        first = s['side'][0][0]
        self.assertAlmostEqual(fit[f'alpha_{first}'], 0.15, delta=0.05)
        for name, *_ in s['side'][1:]:
            self.assertLess(abs(fit[f'alpha_{name}']), 0.06)

    def test_below_the_minimum_the_fit_is_neutral(self):
        research, features, s = synthetic(200, effect=0.3)
        out = rf.fit([r['goal_rates'] for r in research], [r['home_goals'] for r in research],
                     [r['away_goals'] for r in research], [rf.vectors(f, s, {}) for f in features], s, rf.PRIOR_SD)
        self.assertEqual(out['status'], 'warm_up')
        self.assertTrue(all(out[p] == 0 for p in rf.parameters(s)))


class IndependenceTest(unittest.TestCase):
    def test_the_module_reads_no_odds_market_or_published_grid(self):
        tree = ast.parse((REPO / 'research_fotmob_v2.py').read_text(encoding='utf-8'))
        imported = {a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        imported |= {n.module.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertEqual(imported - {'__future__', 'math', 'typing', 'numpy', 'pandas'}, {'research_xg', 'league_registry'})  # names only
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        names |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        self.assertFalse({x for x in names if any(w in x.lower() for w in ('odds', 'market', 'price', 'grid'))})


if __name__ == '__main__':
    unittest.main()
