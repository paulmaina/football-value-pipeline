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


def mixed(n=6000, start='2023-08-01', seed=3, slope=0.6, shift=0.3):
    """Every family, fresh and stale, true probability sigmoid(shift + slope logit q)."""
    rng = np.random.default_rng(seed)
    q = rng.uniform(0.35, 0.85, n)
    y = (rng.uniform(size=n) < nlc.apply(q, (shift, slope))).astype(int)
    return pd.DataFrame({'kickoff': pd.date_range(start, periods=n, freq='2h'),
                         'family': np.array(nlc.FAMILIES)[rng.integers(0, 4, n)], 'y': y,
                         'fresh': rng.uniform(size=n) < 0.7, 'q': q})


class C6SStepTest(unittest.TestCase):
    """Phase 12 step B8 (c6s_rule.md): the shrunk, bounded step and the blend weight."""

    def test_shrinkage_and_bounds(self):
        self.assertEqual(nlc.shrunk_slope(0.5, 0.0), 1.0)
        self.assertEqual(nlc.shrunk_slope(None, 1.0), 1.0)
        self.assertAlmostEqual(nlc.shrunk_slope(0.9, 0.5), 0.95)
        self.assertEqual(nlc.shrunk_slope(0.5, 1.0), 0.85)
        self.assertEqual(nlc.shrunk_slope(2.6, 1.0), 1.25)
        self.assertEqual(nlc.GRID[0], 0.0)
        self.assertEqual(nlc.GRID[-1], 1.0)
        self.assertEqual(len(nlc.GRID), 21)

    def test_win_family_takes_the_dc_slope_and_keeps_its_own_intercept(self):
        frame = mixed().rename(columns={'q': 'p'})
        slopes = nlc.fitted_slopes(frame)
        self.assertEqual(slopes['win'], slopes['dc'])
        fits = nlc.shrunk_families(frame, 0.5, slopes)
        self.assertEqual(fits['win']['b'], fits['dc']['b'])
        win = frame.loc[frame.family.eq('win')]
        self.assertAlmostEqual(fits['win']['a'], nlc.fit_intercept(win.p, win.y, fits['dc']['b']), places=12)

    def test_c6s2_wins_are_level_only(self):
        frame = mixed().rename(columns={'q': 'p'})
        slopes = nlc.fitted_slopes(frame, win_level=True)
        self.assertIsNone(slopes['win'])
        self.assertEqual(slopes['dc'], nlc.fitted_slopes(frame)['dc'])
        fits = nlc.shrunk_families(frame, 1.0, slopes)
        win = frame.loc[frame.family.eq('win')]
        self.assertEqual(fits['win']['b'], 1.0)
        self.assertAlmostEqual(fits['win']['a'], nlc.fit_level(win.p, win.y)[0], places=12)
        self.assertEqual(fits['dc'], nlc.shrunk_families(frame, 1.0)['dc'])

    def test_k_zero_is_a_level_step_and_identity_below_the_minimum(self):
        frame = mixed().rename(columns={'q': 'p'})
        zero = nlc.shrunk_families(frame, 0.0)
        level = nlc.fit_families(frame, level_only=True)
        for name in nlc.FAMILIES:
            self.assertEqual(zero[name]['b'], 1.0)
            self.assertAlmostEqual(zero[name]['a'], level[name]['a'], places=12)
        small = nlc.shrunk_families(frame.iloc[:400], 1.0)
        self.assertTrue(all(v['identity'] and v['a'] == 0.0 and v['b'] == 1.0 for v in small.values()))

    def test_level_fit_is_unchanged_by_the_refactor(self):
        frame = synthetic(5000, 0.4, 1.0)
        a, b = nlc.fit_level(frame.p, frame.y)
        self.assertEqual(b, 1.0)
        self.assertEqual(a, nlc.fit_intercept(frame.p, frame.y, 1.0))

    def walk(self, frame, fit_end='2024-06-01', **kw):
        origins = pd.date_range('2023-08-01', '2025-01-01', freq='14D')
        p_by_w = {w: np.where(frame.fresh, np.clip(frame.q + (w - 0.5) * 0.3, 0.02, 0.98), frame.q)
                  for w in nlc.GRID}
        return nlc.c6s_walk_forward(frame, p_by_w, origins, pd.Timestamp(fit_end), **kw)

    def test_w_is_the_raw_log_loss_minimum_and_zero_below_the_minimum(self):
        rng = np.random.default_rng(5)
        frame = mixed()
        frame['y'] = (rng.uniform(size=len(frame)) < frame.q).astype(int)  # the w = 0.5 column is the truth
        _, records, frozen = self.walk(frame)
        self.assertAlmostEqual(frozen['w'], 0.5, delta=0.051)
        self.assertEqual(records[0]['w'], 0.0)  # no fresh event before the first origin
        self.assertEqual(records[0]['k'], 0.0)

    def test_groups_are_fitted_separately(self):
        frame = mixed()
        frame.loc[~frame.fresh, 'y'] = 1 - frame.loc[~frame.fresh, 'y']  # the fallback group is inverted
        _, _, frozen = self.walk(frame)
        blend, fallback = frozen['groups']['blend'], frozen['groups']['c6_fallback']
        self.assertTrue(all(blend[f]['b_hat'] is None or blend[f]['b_hat'] > 0 for f in nlc.FAMILIES))
        self.assertTrue(all(fallback[f]['b_hat'] is None or fallback[f]['b_hat'] < 0 for f in nlc.FAMILIES))

    def test_outcomes_after_the_fit_end_never_count(self):
        frame = mixed()
        out, _, frozen = self.walk(frame)
        late = frame.kickoff >= pd.Timestamp('2024-06-01')
        flipped = frame.assign(y=np.where(late, 1 - frame.y, frame.y))
        out2, _, frozen2 = self.walk(flipped)
        np.testing.assert_array_equal(out, out2)
        self.assertEqual(frozen, frozen2)

    def test_future_outcomes_do_not_change_earlier_forecasts(self):
        frame = mixed()
        out, _, _ = self.walk(frame)
        cut = pd.Timestamp('2024-01-01')
        later = frame.kickoff >= cut + pd.Timedelta(days=14)
        out2, _, _ = self.walk(frame.assign(y=np.where(later, 1 - frame.y, frame.y)))
        np.testing.assert_array_equal(out[(frame.kickoff < cut).to_numpy()], out2[(frame.kickoff < cut).to_numpy()])

    def test_events_before_the_first_origin_are_refused(self):
        frame = mixed(start='2023-07-01')
        with self.assertRaises(ValueError):
            self.walk(frame)

    def test_c6s_inputs_carry_no_price(self):
        import inspect
        import research_no_loss_model as nlm
        for fn in (nlm.calibrate_c6s, nlm.c6s_freeze, nlm.blended_matrix, nlc.c6s_walk_forward, nlc.shrunk_families,
                   nlc.choose_w):
            self.assertNotIn('price', inspect.getsource(fn))
        self.assertIn("[['kickoff', 'family', 'y']]", inspect.getsource(nlm.calibrate_c6s))

    def test_c6s_check_allows_five_hundredths_of_slope(self):
        import research_no_loss_model as nlm
        rng = np.random.default_rng(7)
        rows = []
        for fam in nlc.FAMILIES:
            p = rng.uniform(0.4, 0.8, 4000)
            y = (rng.uniform(size=4000) < nlc.apply(p, (0.0, 1.0))).astype(int)
            rows.append(pd.DataFrame({'family': fam, 'fixture_key': np.arange(4000), 'y': y, 'p_C6': p,
                                      'p_near': nlc.apply(p, (0.0, 0.97)), 'p_flat': nlc.apply(p, (0.0, 0.6)),
                                      'p_low': nlc.apply(p, (-0.3, 1.0))}))
        frame = pd.concat(rows, ignore_index=True)
        self.assertTrue(nlm.c6s_check(frame, 'near')['passes'])
        self.assertFalse(nlm.c6s_check(frame, 'flat')['passes'])
        self.assertFalse(nlm.c6s_check(frame, 'low')['passes'])


class C6SShortlistTest(unittest.TestCase):
    """Phase 12 step B8.2: the practical comparison's calibration and the ladder master's value nominations."""

    def test_calibrated_uses_each_model_frozen_parameters(self):
        import research_no_loss_c6s_shortlist as cs
        freeze = {'C6-NL0': {'families': {'win': {'a': 0.2}}},
                  'C6S': {'groups': {'blend': {'win': {'a': 0.1, 'b': 0.85}},
                                     'c6_fallback': {'win': {'a': 0.0, 'b': 1.0}}}}}
        self.assertAlmostEqual(cs.calibrated('C6-NL0', 0.6, 'win', True, freeze), float(nlc.apply([0.6], (0.2, 1.0))[0]))
        self.assertAlmostEqual(cs.calibrated('C6S', 0.6, 'win', True, freeze), float(nlc.apply([0.6], (0.1, 0.85))[0]))
        self.assertAlmostEqual(cs.calibrated('C6S', 0.6, 'win', False, freeze), 0.6)

    def test_master_keeps_the_c6_research_view(self):
        import inspect
        import research_no_loss_c6s_shortlist as cs
        source = inspect.getsource(cs.live_one)
        self.assertIn("c6_decisions.assign(decision=decisions['decision'].to_numpy())", source)
        self.assertNotIn('verified_results', inspect.getsource(cs))

    def test_ladder_value_key_default_is_the_profit_ranking(self):
        import inspect
        import master_ratio_ladder_backtest as mrbl
        source = inspect.getsource(mrbl.ladder_fixture)
        self.assertIn("(-o['r']['profit'], -o['r']['expected_return'], -o['price']) if o['r'] is not None else None",
                      source)
        for fn in (mrbl.ladder_fixture, mrbl.ladder_frame):
            self.assertIsNone(inspect.signature(fn).parameters['value_key'].default)


class HoldoutScorerTest(unittest.TestCase):
    """Phase 12 step B8.4: the forward holdout scorer (declaration c6_nl0_c6s2_forward_holdout.json), synthetic."""

    @classmethod
    def setUpClass(cls):
        global nlm, json
        import json
        import research_no_loss_model as nlm

    def test_outcome_follows_the_declaration(self):
        o = nlm.holdout_outcome
        self.assertEqual(o(True, {'C6-NL0': True, 'C6S2': True})['name'], 'both_pass')
        self.assertEqual(o(True, {'C6-NL0': True, 'C6S2': False})['name'], 'only_c6_nl0_passes')
        self.assertEqual(o(True, {'C6-NL0': False, 'C6S2': True})['name'], 'only_c6s2_passes')
        self.assertEqual(o(True, {'C6-NL0': False, 'C6S2': False})['name'], 'neither_passes')
        self.assertEqual(o(False, {'C6-NL0': True, 'C6S2': True})['name'], 'neither_passes')

    def test_frozen_parameters_are_the_declared_ones(self):
        declaration = json.loads(nlm.HOLDOUT_DECLARATION.read_text(encoding='utf-8'))
        frozen = nlm.holdout_freeze()
        self.assertEqual(declaration['candidates'], list(nlm.HOLDOUT_MODELS))
        self.assertEqual(declaration['models_declared'], 2)
        self.assertAlmostEqual(nlm.HOLDOUT_ALPHA, 0.025)
        self.assertIn(nlm.HOLDOUT_FROZEN_SHA256, declaration['frozen_parameters']['source'])
        for family, a in declaration['frozen_parameters']['C6-NL0']['intercepts'].items():
            self.assertEqual(frozen['C6-NL0']['families'][family]['a'], a)
        declared = declaration['frozen_parameters']['C6S2']
        self.assertEqual((frozen['C6S2']['w'], frozen['C6S2']['k']), (declared['w'], declared['k']))
        for group, families in declared['groups'].items():
            for family, v in families.items():
                self.assertEqual(frozen['C6S2']['groups'][group][family]['a'], v['a'])
                self.assertEqual(frozen['C6S2']['groups'][group][family]['b'], v['b'])

    def test_frozen_probabilities(self):
        from unittest import mock
        freeze = nlm.holdout_freeze()
        c6 = {'a': ([-1, 0, 1], [0.3, 0.3, 0.4]), 'b': ([-1, 0, 1], [0.2, 0.3, 0.5])}
        frame = pd.DataFrame({'fixture_key': ['a', 'a', 'b'], 'side': ['home', 'away', 'home'],
                              'line': [-0.5, 0.5, -0.5], 'family': ['win', 'ah_plus', 'win'],
                              'fresh_features': [False, False, True]})
        frame['p_C6'] = [nlm.no_loss_probability(c6[k], s, l) for k, s, l in zip(frame.fixture_key, frame.side,
                                                                                 frame.line)]
        blended = np.zeros((3, 3))
        blended[1, 0] = 0.6
        blended[0, 0] = 0.4  # home by one: 0.6, draw 0.4
        with mock.patch.object(nlm, 'blended_matrix', return_value=blended):
            out, margins = nlm.holdout_probabilities(frame.copy(), {'a': {'fresh': False}, 'b': {'fresh': True}},
                                                     freeze, c6)
        self.assertEqual(margins['a'], c6['a'])
        nl0 = freeze['C6-NL0']['families']
        self.assertAlmostEqual(out['p_C6-NL0'][0], float(nlc.apply([frame.p_C6[0]], (nl0['win']['a'], 1.0))[0]))
        fallback, blend = freeze['C6S2']['groups']['c6_fallback'], freeze['C6S2']['groups']['blend']
        self.assertAlmostEqual(out['p_C6S2'][0], frame.p_C6[0], places=6)  # fallback wins: identity
        self.assertAlmostEqual(out['p_C6S2'][1], float(nlc.apply([frame.p_C6[1]], (fallback['ah_plus']['a'],
                                                                                    fallback['ah_plus']['b']))[0]))
        self.assertAlmostEqual(out['p_C6S2_raw'][2], 0.6)
        self.assertAlmostEqual(out['p_C6S2'][2], float(nlc.apply([0.6], (blend['win']['a'], 1.0))[0]))

    def test_verdict_conditions(self):
        rng = np.random.default_rng(3)
        rows = []
        for fam in nlc.FAMILIES:
            p = rng.uniform(0.3, 0.8, 3000)
            y = (rng.uniform(size=3000) < p).astype(int)
            rows.append(pd.DataFrame({'family': fam, 'fixture_key': np.arange(3000), 'week': np.arange(3000) % 20,
                                      'y': y, 'p_C6': nlc.apply(p, (-0.2, 1.0)), 'p_C6-NL0': p,
                                      'p_C6S2': nlc.apply(p, (0.0, 0.6))}))
        frame = pd.concat(rows, ignore_index=True)
        good, flat = nlm.holdout_verdict(frame, 'C6-NL0'), nlm.holdout_verdict(frame, 'C6S2')
        self.assertTrue(good['passes'] and good['1_no_loss_log_loss'] and good['2_levels'] and good['3_slopes'])
        self.assertFalse(flat['3_slopes'])
        self.assertFalse(flat['passes'])

    def test_scorer_reads_no_holdout_without_the_declaration_and_count(self):
        import inspect
        source = inspect.getsource(nlm.run_holdout)
        self.assertLess(source.index('holdout_count()'), source.index('forward_inputs('))
        self.assertLess(source.index("already been scored"), source.index('forward_inputs('))
        self.assertIn("eh.candidates = original", inspect.getsource(nlm.forward_league))


if __name__ == '__main__':
    unittest.main()
