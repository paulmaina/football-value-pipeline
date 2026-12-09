"""Phase 13: the master reliability study's rules (offline; nothing live reads scripts/master_reliability.py)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import poisson

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import master_ratio_backtest as mrb  # noqa: E402
import master_ratio_ladder_backtest as mrbl  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_reliability as rel  # noqa: E402


def margins(home: float, away: float):
    goals = np.arange(11)
    grid = np.outer(poisson.pmf(goals, home), poisson.pmf(goals, away))
    grid /= grid.sum()
    out = {}
    for h in goals:
        for a in goals:
            out[int(h - a)] = out.get(int(h - a), 0.) + float(grid[h, a])
    keys = sorted(out)
    return [keys, [out[k] for k in keys]]


def fixture(key='EPL|2024-01-06|A|B', home=1.6, away=1.0, margin=1, date='2024-01-06', fresh=True):
    m = margins(home, away)
    f = {'phase': 'development', 'week': '2024-W01', 'league': 'EPL', 'fixture_key': key, 'market_book': 'pinnacle',
         'home_team': key.split('|')[2], 'away_team': key.split('|')[3], 'date': date, 'margin': margin,
         'hda': [2.0, 3.6, 4.2], 'ah': [-0.25, 1.95, 1.95], 'M': m, 'D': m, 'D_pow2': margins(home * 1.02, away),
         'C6': margins(home * 0.98, away * 1.02)}
    return f, {'fresh': fresh, 'margins': margins(home * 1.05, away * 0.97) if fresh else None}


def groups():
    import research_no_loss_live as nll
    return nll.parameters()[nll.LIVE]['groups']


def row(match, market, no_loss, profit, group='included', odds=1.5, side='home', line=None, c6s2=None, family='ah_plus'):
    return {'_match': match, 'fixture_key': match, 'market': market, 'ranking_no_loss_probability': no_loss,
            'ranking_profit_probability': profit, 'new_master_group': group, 'offered_decimal_odds': odds,
            'kickoff_utc': '2024-01-06', 'league': 'EPL', 'home_team': match, 'away_team': 'X', 'handicap_side': side,
            'handicap_line': line, 'new_master_labels': None, 'new_master_nominated': True,
            'new_master_executable': True, 'c6s2_no_loss': c6s2, 'cagey_no_loss_probability': no_loss,
            'family': family}


class NominationTest(unittest.TestCase):
    def test_settlement_identical_offers_share_a_line(self):
        self.assertEqual(rel.line_key({'side': 'home', 'line': -.5}), rel.line_key({'side': 'home', 'line': -0.5}))
        ranked = [((1,), {'side': 'home', 'line': -.5, 'market': 'Home win'}),
                  ((2,), {'side': 'home', 'line': -.5, 'market': 'Asian Handicap Home -0.50'}),
                  ((3,), {'side': 'away', 'line': .5, 'market': 'Double Chance X2'}),
                  ((4,), {'side': 'away', 'line': 1.0, 'market': 'Asian Handicap Away +1.00'})]
        top = rel.top_distinct(ranked, 2)
        self.assertEqual([o['market'] for _, o in top], ['Home win', 'Double Chance X2'])
        self.assertEqual(len(rel.top_distinct(ranked, 3)), 3)

    def test_top_k_nominations_nest_and_respect_groups(self):
        f, view = fixture()
        rcfg, rule = mr.load_config(), mrbl.events_rule(rel.run_config())
        rows = pd.DataFrame(rel.fixture_rows(f, view, rcfg, rule, groups(), k=3))
        self.assertFalse(rows.market.eq('Double Chance 12').any())
        self.assertTrue(rows.offered_decimal_odds.gt(1.20).all() and rows.offered_decimal_odds.le(2.00).all())
        one, two = rel.pool_rows(rows, 1), rel.pool_rows(rows, 2)
        self.assertTrue(set(one.market) <= set(two.market) <= set(rows.market))
        for name, grouper in (('value_place', lambda m, s, l: mrbl.value_group({'market': m})),
                              ('cagey_place', lambda m, s, l: mrbl.cagey_group({'market': m, 'line': l}))):
            nominated = rows[rows[name].notna()]
            for _, g in nominated.groupby([grouper(m, s, l) for m, s, l in
                                           zip(nominated.market, nominated.handicap_side, nominated.handicap_line)]):
                self.assertEqual(sorted(g[name].astype(int)), list(range(1, len(g) + 1)))
                self.assertEqual(len({(s, round(l * 4)) for s, l in zip(g.handicap_side, g.handicap_line)}), len(g))
        self.assertLessEqual(one.value_place.fillna(9).clip(upper=9).min(), 1)

    def test_value_list_ranks_by_the_live_research_view(self):
        """Fresh features: C6S2's blend calibration; otherwise C6's distribution with the fallback calibration."""
        f, view = fixture()
        rcfg, rule = mr.load_config(), mrbl.events_rule(rel.run_config())
        fresh = pd.DataFrame(rel.fixture_rows(f, view, rcfg, rule, groups(), k=1))
        stale = pd.DataFrame(rel.fixture_rows(f, {'fresh': False, 'margins': None}, rcfg, rule, groups(), k=1))
        self.assertTrue(fresh.research_group.eq('blend').all() and fresh.c6s2_no_loss.notna().all())
        self.assertTrue(stale.research_group.eq('c6_fallback').all() and stale.c6s2_no_loss.isna().all())
        import research_no_loss_calibration as nlc
        for r in stale[stale.value_place.eq(1)].itertuples():
            raw = rel.no_loss_of(rel.eh._mass(f['C6'], r.handicap_side, r.handicap_line))
            expected = nlc.apply_c6s(np.array([raw]), np.array([r.family]), np.array([False]), groups())[0]
            self.assertAlmostEqual(r.value_no_loss, float(expected), places=12)

    def test_cagey_view_falls_back_to_d(self):
        f, view = fixture()
        rcfg, rule = mr.load_config(), mrbl.events_rule(rel.run_config())
        f['D_pow2'] = None
        rows = pd.DataFrame(rel.fixture_rows(f, view, rcfg, rule, groups(), k=1))
        self.assertTrue(rows.cagey_source.eq('D').all())


class SelectionTest(unittest.TestCase):
    def rows(self, n=30, seed=4):
        rng = np.random.default_rng(seed)
        out = []
        for i in range(n):
            for market, side, line in (('Asian Handicap Home +0.50', 'home', .5), ('Home win', 'home', -.5),
                                       ('Asian Handicap Away +1.00', 'away', 1.0), ('Double Chance X2', 'away', .5)):
                nl = float(rng.uniform(0.3, 0.95))
                out.append(row(f'M{i:02d}', market, nl, nl * float(rng.uniform(0.6, 1.0)),
                               'included' if nl >= 0.75 else 'left_out', float(rng.uniform(1.21, 2.0)), side, line,
                               float(rng.uniform(0.3, 0.95))))
        return out

    def test_defaults_reproduce_master_reconciliation(self):
        rule = mrb.rule()
        mine, theirs = self.rows(), self.rows()
        rel.select_ratio(mine, rule)
        mr.select_ratio(theirs, rule)
        self.assertEqual([(r['sel_decision'] == 'SHORTLISTED', r['sel_rank'], r['sel_tier']) for r in mine],
                         [(r['new_master_decision'] == 'SHORTLISTED', r['new_master_rank'], r['new_master_tier'])
                          for r in theirs])

    def test_one_pick_per_match_and_ratio(self):
        rows = rel.select_ratio(self.rows(), mrb.rule())
        picks = [r for r in rows if r['sel_decision'] == 'SHORTLISTED']
        self.assertEqual(len(picks), 15)
        self.assertEqual(len({r['_match'] for r in picks}), 15)
        own = [r for r in picks if not r['sel_cross']]
        self.assertLessEqual(sum(mr.ratio_group(r) == 'asian_handicap' for r in own), 10)
        self.assertLessEqual(sum(mr.ratio_group(r) == 'other' for r in own), 5)
        self.assertTrue(all(r['sel_tier'] in ('safe', 'fill') for r in picks if r['sel_cross']))

    def test_a1_ranks_fill_by_no_loss_and_a2_raises_the_floor(self):
        rule = {'slots': {'asian_handicap': 1, 'other': 0}, 'cross_fill_tiers': ['safe', 'fill']}
        make = lambda: [row('M1', 'Asian Handicap Home +0.50', 0.70, 0.40, 'left_out', line=.5),
                        row('M2', 'Asian Handicap Home +0.25', 0.58, 0.55, 'left_out', line=.25)]
        b0 = rel.select_ratio(make(), rule)
        self.assertEqual([r['_match'] for r in b0 if r['sel_decision']], ['M2'])  # chance of profit
        a1 = rel.select_ratio(make(), rule, **rel.AB['A1'][1])
        self.assertEqual([r['_match'] for r in a1 if r['sel_decision']], ['M1'])  # cagey no-loss
        rule2 = {'slots': {'asian_handicap': 2, 'other': 0}, 'cross_fill_tiers': ['safe', 'fill']}
        a2 = rel.select_ratio(make(), rule2, **rel.AB['A2'][1])
        tiers = {r['_match']: r['sel_tier'] for r in a2 if r['sel_decision']}
        self.assertEqual(tiers, {'M1': 'fill', 'M2': 'risky fill'})  # 0.58 is below A2's floor of 0.60
        b0b = rel.select_ratio(make(), rule2)
        self.assertEqual({r['_match']: r['sel_tier'] for r in b0b if r['sel_decision']}, {'M1': 'fill', 'M2': 'fill'})

    def test_safe_tier_unchanged_by_a1(self):
        rows = self.rows()
        b0 = {(r['_match'], r['market']) for r in rel.select_ratio(self.rows(), mrb.rule())
              if r['sel_tier'] == 'safe'}
        a1 = {(r['_match'], r['market']) for r in rel.select_ratio(rows, mrb.rule(), **rel.AB['A1'][1])
              if r['sel_tier'] == 'safe'}
        self.assertEqual(a1, b0)

    def test_choose_breaks_ties_towards_the_simpler_rule(self):
        verdicts = {n: {'qualifies': True} for n in rel.AB_ORDER}
        gains = {'A1': 0.0101, 'A2': 0.0099, 'B2': 0.0104, 'B3': 0.0, 'A1B2': 0.0, 'A1B3': 0.0}
        self.assertEqual(rel.choose(verdicts, gains, rel.AB_ORDER), 'A1')  # 1.0 = 1.0 points: the simpler
        gains['B2'] = 0.012
        self.assertEqual(rel.choose(verdicts, gains, rel.AB_ORDER), 'B2')
        self.assertIsNone(rel.choose({n: {'qualifies': False} for n in rel.AB_ORDER}, gains, rel.AB_ORDER))


class PartRTest(unittest.TestCase):
    def setUp(self):
        self.samples, rel.SAMPLES = rel.SAMPLES, 200

    def tearDown(self):
        rel.SAMPLES = self.samples

    def events(self, n, c=0.8, seed=3, start='2026-01-20'):
        rng = np.random.default_rng(seed)
        fam = rng.choice(['ah_plus', 'ah_zero_minus', 'win', 'dc'], n)
        pc, pr = rng.uniform(0.4, 0.9, n), rng.uniform(0.4, 0.9, n)
        eta = 0.1 + 0.9 * rel._logit(pc) + c * rel._logit(pr)
        y = (rng.uniform(size=n) < 1 / (1 + np.exp(-eta))).astype(float)
        days = pd.date_range(start, periods=n, freq='37min')
        return pd.DataFrame({'family': fam, 'p_cagey': pc, 'p_c6s2': pr, 'y': y, 'kickoff_utc': days.astype(str),
                             'week': [f'{d.isocalendar().year}-W{d.isocalendar().week:02d}' for d in days],
                             'fixture_key': [f'F{i // 4}' for i in range(n)]})

    def test_logistic_recovers_the_research_coefficient(self):
        e = self.events(20000, c=0.8)
        beta = rel.logistic(rel.design(e, 'shared'), e.y.to_numpy())
        self.assertAlmostEqual(beta[-1], 0.8, delta=0.08)

    def test_r0_fit_never_reads_test_rows(self):
        fit, test = self.events(3000, seed=5), self.events(1500, seed=6, start='2026-07-02')
        flipped = test.assign(y=1 - test.y)
        a, b = rel.r0(fit, test), rel.r0(fit, flipped)
        self.assertEqual(a['c'], b['c'])
        self.assertEqual(a['coefficients'], b['coefficients'])
        self.assertNotEqual(a['test_log_loss'], b['test_log_loss'])

    def test_r0_fails_without_information(self):
        e = self.events(6000, c=0.0, seed=8)
        out = rel.r0(e.iloc[:4000], e.iloc[4000:])
        self.assertFalse(out['passes'])

    def test_r1_thresholds_apply_to_the_stacked_figure(self):
        beta = [0.] * 4 + [0.] * 4 + [1.]  # stacked = C6S2's no-loss
        t = rel.stacked_transform(beta)
        out = t(row('M1', 'Asian Handicap Home +0.50', 0.60, 0.5, 'left_out', line=.5, c6s2=0.80))
        self.assertEqual(out['new_master_group'], 'included')
        self.assertAlmostEqual(out['ranking_no_loss_probability'], 0.80, places=6)

    def test_r2_is_a_tie_break_within_bands(self):
        keys = rel.r2_keys()
        a = row('M1', 'Asian Handicap Home +0.50', 0.810, 0.5, line=.5, c6s2=0.60)
        b = row('M2', 'Asian Handicap Home +0.25', 0.805, 0.5, line=.25, c6s2=0.90)  # same 2.5-point band
        c = row('M3', 'Asian Handicap Home +0.75', 0.830, 0.5, line=.75, c6s2=0.10)  # higher band
        order = sorted([a, b, c], key=keys['safe_key'])
        self.assertEqual([r['_match'] for r in order], ['M3', 'M2', 'M1'])
        self.assertEqual(sorted([a, b, c], key=mr._tie_key)[0]['_match'], 'M3')

    def test_r3_needs_both_views_fill_worthy(self):
        rule = {'slots': {'asian_handicap': 2, 'other': 0}, 'cross_fill_tiers': ['safe', 'fill']}
        make = lambda: [row('M1', 'Asian Handicap Home +0.50', 0.65, 0.60, 'left_out', line=.5, c6s2=0.40),
                        row('M2', 'Asian Handicap Home +0.25', 0.62, 0.55, 'left_out', line=.25, c6s2=0.70)]
        params = rel.r_candidates([0.] * 9)['R3'][0]
        out = {r['_match']: r['sel_tier'] for r in rel.select_ratio(make(), rule, **params) if r['sel_decision']}
        self.assertEqual(out, {'M2': 'fill', 'M1': 'risky fill'})
        base = {r['_match']: r['sel_tier'] for r in rel.select_ratio(make(), rule) if r['sel_decision']}
        self.assertEqual(base, {'M1': 'fill', 'M2': 'fill'})

    def test_windows_never_reach_forward_holdout_2(self):
        self.assertLessEqual(rel.FORWARD_1[1], rel.FORWARD_2)
        self.assertLessEqual(rel.R_FIT[0], rel.R_TEST[0])
        self.assertEqual(rel.R_FIT[1], rel.R_TEST[0])
        self.assertGreaterEqual(rel.R_FIT[0], rel.C6S2_FIT_END)
        self.assertEqual(rel.run_config()['end_exclusive'], '2026-12-02')


class LiveCalibrationTest(unittest.TestCase):
    def test_forward_holdout_2_picks_are_never_read(self):
        frame = pd.DataFrame({
            'kickoff_utc': ['2026-11-25T15:00:00+00:00', '2026-12-01T20:00:00+00:00', '2026-12-02T12:00:00+00:00'],
            'result_status': ['WON', 'LOST', 'WON'], 'unit_profit': [0.5, -1.0, 0.4],
            'market': ['Home win', 'Asian Handicap Away +1.00', 'Home win'], 'handicap_line': [None, 1.0, None],
            'ranking_no_loss_probability': [0.8, 0.7, 0.9], 'new_master_tier': ['safe', 'fill', 'safe']})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'picks.csv'
            frame.to_csv(path, index=False)
            out = rel.live_calibration(path)
        self.assertEqual(out['picks'], 2)
        self.assertEqual(out['kickoff_last'][:10], '2026-12-01')


if __name__ == '__main__':
    unittest.main()
