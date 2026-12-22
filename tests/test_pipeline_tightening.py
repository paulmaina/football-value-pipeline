"""Pipeline tightening audit (scripts/pipeline_tightening.py; evaluation only): settlement, the chain's rules, the Lucky
replay, the resampling, and that no locked match reached a saved file."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import pipeline_tightening as study  # noqa: E402

SAVED = ROOT / 'evaluation' / 'pipeline_tightening'


def margins(seed=1):
    """A goal-margin distribution on the study's support."""
    x = np.random.default_rng(seed).random(len(study.SUPPORT)) * np.exp(-np.abs(study.SUPPORT - .6) / 1.3)
    return x / x.sum()


def settled(line, price, margin):
    """What one unit returns, minus the stake, straight from the live settlement."""
    from ah_close_backtest import settle
    won, lost = settle(margin, line)
    return float(won) * (price - 1) - float(lost)


def offers(count=12, seed=4):
    """Offers one per match with the study's columns, priced from a margin distribution each."""
    rng, rows = np.random.default_rng(seed), []
    lines = [1.0, .75, .5, .25, 0., -1., 1.25, 1.5, 1.75, 2.]
    for i in range(count):
        dist, line, side = margins(seed + i), lines[i % len(lines)], 1 if i % 2 else -1
        f = {k: v[0, 0 if side > 0 else 1, int(round((line + 3) * 4))]
             for k, v in study.figures(study.ladder_mass(dist[None]), 1.3).items()}
        ret = settled(line, 1.3, side * int(rng.choice(study.SUPPORT, p=dist)))
        rows.append({'fi': i, 'mkt': 'AH', 'side': side, 'line': line, 'price': 1.3, 'c_nl': f['nl'], 'c_pp': f['pp'], 'c_er': f['er'],
                     'ret': ret, 'lost': int(ret < 0), 'dist': dist})
    return pd.DataFrame(rows)


class SettlementTests(unittest.TestCase):
    def test_ladder_figures_match_the_live_settlement(self):
        dist = margins()
        got = study.figures(study.ladder_mass(dist[None]), 1.4)
        for side, line in itertools.product((1, -1), (-1.0, -.25, 0., .25, .75, 1.5)):
            back = np.array([settled(line, 1.4, side * m) for m in study.SUPPORT])
            i, j = 0 if side > 0 else 1, int(round((line + 3) * 4))
            self.assertAlmostEqual(got['nl'][0, i, j], dist[back > -1e-9].sum(), places=12)
            self.assertAlmostEqual(got['pp'][0, i, j], dist[back > 1e-9].sum(), places=12)
            self.assertAlmostEqual(got['er'][0, i, j], (dist * back).sum(), places=12)

    def test_a_half_loss_is_lost_and_a_refund_is_not(self):
        won, lost = study.settle_rows([-1, -1, 0], [.75, 1., 0.])
        self.assertEqual(list(won * .3 - lost < -1e-9), [True, False, False])

    def test_a_leg_s_results_are_recovered_from_its_three_figures(self):
        o = offers(20)
        chance, back = study.leg_outcomes(o)
        np.testing.assert_allclose(chance.sum(1), 1, atol=1e-12)
        for row, p, r in zip(o.itertuples(), chance, back):
            real = {}
            for m, q in zip(study.SUPPORT, row.dist):
                key = round(1 + settled(row.line, row.price, row.side * m), 9)
                real[key] = real.get(key, 0) + q
            for value, probability in zip(r, p):
                self.assertAlmostEqual(real.get(round(value, 9), 0), probability, places=9)


class ChainRuleTests(unittest.TestCase):
    def rows(self, **changes):
        base = {'fi': 0, 'mkt': 'AH', 'side': 1, 'line': 1., 'price': 1.3, 'c_nl': .8, 'm_nl': .79, 'r_nl': .81, 'c_pp': .6, 'c_er': 0.,
                'r_er': .05, 'c_fair': 1.3, 'move': 0., 'in_value': True, 'in_cagey': True}
        return pd.DataFrame([{**base, **changes}])

    def flag(self, name, **changes):
        return bool(study.flags(self.rows(**changes), study.FULL)[name].iloc[0])

    def test_the_skips_fire_at_their_thresholds(self):
        self.assertTrue(self.flag('f_drift', move=-.5))
        self.assertFalse(self.flag('f_drift', move=-.49))
        self.assertTrue(self.flag('f_gap', r_nl=.84))
        self.assertFalse(self.flag('f_gap', r_nl=.839))
        self.assertFalse(self.flag('f_gap', r_nl=.90, m_nl=.80))  # the cagey rating is not above Pinnacle's
        self.assertTrue(self.flag('f_fill', in_cagey=False, c_nl=.74, r_nl=.74))
        self.assertFalse(self.flag('f_fill', in_cagey=True, c_nl=.74, r_nl=.74))

    def test_nominations_keep_the_window_and_leave_out_minus_split_lines(self):
        o = pd.concat([self.rows(line=line, price=price, fi=i) for i, (line, price) in enumerate(
            [(1., 1.2), (1., 1.21), (1., 1.5), (1., 1.51), (-.25, 1.4), (-.5, 1.4), (-1., 1.4)])], ignore_index=True)
        o = o.drop(columns=['in_value', 'in_cagey']).assign(r_pp=.6, guard_ok=True)
        self.assertEqual(sorted(study.nominate(o, study.FULL).fi), [1, 2, 6])
        self.assertEqual(sorted(study.nominate(o, {**study.FULL, 'high': 2.}).fi), [1, 2, 3, 6])
        self.assertEqual(sorted(study.nominate(o, {**study.FULL, 'minus_split': True}).fi), [1, 2, 4, 5, 6])

    def test_dates_that_may_be_read(self):
        at = lambda x: pd.Timestamp(x, tz='UTC')
        self.assertTrue(study.capture_allowed('Premier League', at('2026-12-01 20:00')))
        self.assertFalse(study.capture_allowed('Premier League', at('2026-12-02 00:00')))
        self.assertTrue(study.capture_allowed('UEFA Europa League', at('2026-12-10 20:00')))
        self.assertFalse(study.capture_allowed('UEFA Champions League', at('2026-10-20 20:00')))


class LuckyTests(unittest.TestCase):
    def records(self):
        o = offers(14)
        frame = pd.DataFrame({
            'pick': o.index, 'kickoff_utc': '2025-03-01T12:00:00Z', 'league': 'EPL', 'home_team': [f'H{i}' for i in o.index],
            'away_team': [f'A{i}' for i in o.index], 'market': [study.market('AH', s, x) for s, x in zip(o.side, o.line)],
            'bookmaker': 'Pinnacle', 'offered_decimal_odds': 1.3, 'in_value_shortlist': [i % 3 == 0 for i in o.index],
            'in_cagey_tier': True, 'cagey_no_loss_probability': np.linspace(.72, .9, len(o)), 'research_no_loss_probability': .8,
            'ranking_no_loss_probability': np.linspace(.72, .9, len(o)), 'both_agree': [i % 4 == 0 for i in o.index], 'gap_points': 1.,
            'heads_up_for': ['xi_value' if i % 5 == 0 else '' for i in o.index], 'new_master_price_move_points': 0.,
            'new_master_rank': range(1, len(o) + 1), 'new_master_decision': 'SHORTLISTED'})
        return o, frame

    def test_the_replay_is_the_live_draw(self):
        import lucky_picks as lp
        _, frame = self.records()
        _, drawn, _ = study._lucky_day(('2025-03-01', frame, {}, 4))
        for s in range(4):
            seed = hashlib.sha256(f'pipeline-tightening|2025-03-01|{s}'.encode()).hexdigest()
            live = [(r['pick'], r['lucky_bet']) for r in lp.tiered_draw(frame, seed, study.lucky_config({}))]
            self.assertEqual(live, [tuple(int(v) for v in x[1:]) for x in drawn if x[0] == s])
            self.assertEqual(len(live), 9)

    def test_one_pool_without_extra_picks_is_the_nine_highest_ratings(self):
        _, frame = self.records()
        _, drawn, _ = study._lucky_day(('2025-03-01', frame, {'one_pool': True, 'pool': 0}, 3))
        for s in range(3):
            self.assertEqual(sorted(x[1] for x in drawn if x[0] == s), list(range(5, 14)))

    def test_a_treble_s_chance_and_return(self):
        o = offers(3)
        draws = pd.DataFrame({'seed': 0, 'pick': [0, 1, 2], 'bet': 1, 'day': 'd'})
        got = study.bet_table(draws, o).iloc[0]
        backs = [np.array([1 + settled(line, 1.3, side * m) for m in study.SUPPORT]) for line, side in zip(o.line, o.side)]
        back = np.einsum('i,j,k->ijk', *backs)
        expected = np.einsum('i,j,k->ijk', *o.dist)[back < 1 - 1e-6].sum()
        self.assertAlmostEqual(got.chance, expected, places=9)
        self.assertAlmostEqual(got.back, np.prod(1 + o.ret), places=12)
        self.assertEqual(got.lost, int(np.prod(1 + o.ret) < 1))

    def test_longest_losing_run(self):
        bets = pd.DataFrame({'seed': [0] * 6 + [1] * 3, 'day': list('aabbcc') + list('abc'), 'bet': [1, 2] * 3 + [1] * 3,
                             'lost': [1, 0, 1, 1, 1, 0, 0, 0, 1]})
        self.assertEqual(study.losing_run(bets), {'median': 2.0, 'worst': 3})


class StatisticsTests(unittest.TestCase):
    def test_correction_for_the_number_of_tests(self):
        self.assertAlmostEqual(study.z_for('c'), 2.394, places=3)
        self.assertAlmostEqual(study.z_for('d'), 3.008, places=3)

    def test_week_resampling_of_a_difference(self):
        rng = np.random.default_rng(0)
        week = np.repeat([f'w{i:03d}' for i in range(150)], 40)
        a = pd.DataFrame({'week': week, 'lost': (rng.random(6000) < .20).astype(int)})
        b = pd.DataFrame({'week': week, 'lost': (rng.random(6000) < .25).astype(int)})
        got = study.paired(a, b, study.Weeks(week), 'd')
        self.assertAlmostEqual(got['value'], 100 * (a.lost.mean() - b.lost.mean()), places=9)
        self.assertAlmostEqual(got['se'], 100 * np.sqrt(.2 * .8 / 6000 + .25 * .75 / 6000), delta=.1)
        self.assertLess(got['high_corrected'], 0)
        self.assertLess(got['low_corrected'], got['low'])

    def test_the_european_step_never_reads_a_later_match(self):
        rng = np.random.default_rng(5)
        n = 6000
        kick = pd.Timestamp('2022-07-01') + pd.to_timedelta(np.sort(rng.integers(0, 930, n)), unit='D')
        p = rng.uniform(.4, .95, n)
        f = pd.DataFrame({'kickoff': kick, 'p': p, 'y': (rng.random(n) < p).astype(int), 'fixture_key': [f'f{i // 8}' for i in range(n)],
                          'family': np.where(np.arange(n) % 2 == 0, 'ah_plus', 'ah_zero_minus'),
                          'phase': np.where(kick < pd.Timestamp('2024-07-01'), 'development', 'validation')})
        origins = pd.date_range('2022-07-01', '2025-01-20', freq='28D')
        first, fits = study.step_walk_forward(f, origins)
        self.assertTrue(np.isfinite(first).all())
        cut = pd.Timestamp('2023-12-01')
        changed = f.assign(y=np.where(f.kickoff >= cut, 1 - f.y, f.y))
        second, _ = study.step_walk_forward(changed, origins)
        before = (f.kickoff < origins[origins <= cut][-1]).to_numpy()
        np.testing.assert_array_equal(first[before], second[before])
        validation = f.phase.eq('validation').to_numpy()
        third, _ = study.step_walk_forward(f.assign(y=np.where(validation, 1 - f.y, f.y)), origins)
        np.testing.assert_array_equal(first, third)  # validation outcomes never change a fit


class SavedFileTests(unittest.TestCase):
    """The committed evidence holds no match of a locked period, and the headline figures follow from it."""

    def test_no_locked_match_was_saved(self):
        for name in ('picks_master.csv.gz', 'picks_chain.csv.gz', 'picks_lists.csv.gz', 'picks_a5.csv.gz', 'lucky_days.csv.gz'):
            f = pd.read_csv(SAVED / name, usecols=['day', 'phase'])
            self.assertTrue(f.phase.isin(study.PHASES).all(), name)
            self.assertGreaterEqual(f.day.min(), '2022-08-01', name)
            self.assertLessEqual(f.day.max(), '2026-01-15', name)
        live = pd.read_csv(SAVED / 'european_live_offers.csv')
        self.assertTrue(live.league.isin(study.EUROPE).all())
        self.assertTrue((live.fixture_key.str[-10:] >= '2026-11-03').all())
        step = pd.read_csv(SAVED / 'european_step.csv.gz')
        self.assertTrue((step.fixture_key.str.split('|').str[1].str[:10] < '2025-01-21').all())

    def test_the_headline_figures_follow_from_the_saved_files(self):
        wrong = [r[:3] for r in study.check() if not r[3]]
        self.assertEqual(wrong, [])

    def test_the_rule_and_results_agree_on_the_number_of_tests(self):
        rule = [line.strip('| ').split('|') for line in (SAVED / 'rule.md').read_text(encoding='utf-8').splitlines()
                if line.startswith('| ')]
        counted = {row[0].strip().lower(): int(row[1].split()[0]) for row in rule if len(row) == 3 and row[0].strip() in 'ABCDE'}
        self.assertEqual(counted, study.TESTS)
        self.assertEqual(study.TESTS, {'a': 7, 'b': 10, 'c': 3, 'd': 19, 'e': 12})
        for part in 'abcde':
            self.assertEqual(json.loads((SAVED / f'results_{part}.json').read_text(encoding='utf-8'))['rule'], study.RULE)


if __name__ == '__main__':
    unittest.main()
