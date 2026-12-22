"""The home preference (Paul, 19 Dec 2026; docs/plan.md Decisions, "Home preference"): a home-side Asian handicap pick
goes ahead of an away-side pick when it passes every check and its market no-loss is at most 2 points below the away
pick's, in the master (master_shortlist_config.json home_preference) and in Lucky_Picks (lucky-picks-v8); not forced.
Runs record it and replay under it; earlier runs replay as they were. The weekly report compares home and away picks.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import copy
import unittest

import pandas as pd

import home_away_review as har
import lucky_picks as lp
import lucky_sets
import master_reconciliation as mr
import master_shortlist as ms

V7, V8 = 'lucky-picks-v7', 'lucky-picks-v8'
CLOCK = '2026-12-19T06:00:00+00:00'


def offer(match, side, chance, line=1.0, group='included', profit=0.6, odds=1.5, **extra):
    """One master row for select(): a nominated, executable offer in `match`."""
    return {'_match': match, 'new_master_group': group, 'ranking_no_loss_probability': chance,
            'ranking_profit_probability': profit, 'offered_decimal_odds': odds, 'kickoff_utc': '2026-12-20T15:00:00Z',
            'league': 'Premier League', 'home_team': f'Home {match}', 'away_team': f'Away {match}',
            'market': f'Asian Handicap {side} {line:+.2f}', 'handicap_side': side.lower(), 'handicap_line': line,
            **extra}


def picked(rows, margin, target=15):
    rows = [dict(r) for r in rows]
    mr.select(rows, target, home_margin=margin)
    ranked = sorted((r for r in rows if r['new_master_decision'] == 'SHORTLISTED'), key=lambda r: r['new_master_rank'])
    return [(r['_match'], r['market']) for r in ranked]


class MasterSelectTest(unittest.TestCase):
    def test_a_home_pick_within_two_points_goes_ahead_of_an_away_pick(self):
        rows = [offer('a', 'Away', 0.85), offer('h', 'Home', 0.835)]
        self.assertEqual(picked(rows, None)[0][0], 'a')
        self.assertEqual(picked(rows, 0.02)[0][0], 'h')

    def test_exactly_two_points_counts_and_more_does_not(self):
        self.assertEqual(picked([offer('a', 'Away', 0.85), offer('h', 'Home', 0.83)], 0.02)[0][0], 'h')
        self.assertEqual(picked([offer('a', 'Away', 0.85), offer('h', 'Home', 0.829)], 0.02)[0][0], 'a')

    def test_not_forced_a_safer_away_pick_keeps_its_place_and_away_picks_fill(self):
        rows = [offer('a1', 'Away', 0.90), offer('a2', 'Away', 0.89), offer('h', 'Home', 0.80)]
        self.assertEqual([m for m, _ in picked(rows, 0.02, target=2)], ['a1', 'a2'])
        self.assertEqual([m for m, _ in picked(rows, 0.02)], ['a1', 'a2', 'h'])

    def test_home_against_home_and_away_against_away_keep_their_own_order(self):
        rows = [offer('h1', 'Home', 0.82), offer('h2', 'Home', 0.83), offer('a1', 'Away', 0.84),
                offer('a2', 'Away', 0.85)]
        self.assertEqual([m for m, _ in picked(rows, 0.02)], ['h2', 'a2', 'h1', 'a1'])

    def test_the_cut_at_fifteen_lets_a_home_match_in(self):
        rows = [offer(f'a{i}', 'Away', 0.90 - i / 1000) for i in range(15)] + [offer('h', 'Home', 0.875)]
        before, after = picked(rows, None), picked(rows, 0.02)
        self.assertNotIn('h', [m for m, _ in before])
        self.assertIn('h', [m for m, _ in after])
        self.assertEqual(len(after), 15)

    def test_each_match_prefers_its_home_offer_within_the_margin(self):
        rows = [offer('m', 'Away', 0.86, line=0.75), offer('m', 'Home', 0.845, line=0.25)]
        self.assertEqual(picked(rows, None), [('m', 'Asian Handicap Away +0.75')])
        self.assertEqual(picked(rows, 0.02), [('m', 'Asian Handicap Home +0.25')])

    def test_minus_lines_count_too(self):
        rows = [offer('a', 'Away', 0.80, line=1.5), offer('h', 'Home', 0.79, line=-0.25)]
        self.assertEqual(picked(rows, 0.02)[0][0], 'h')

    def test_only_safe_offers_take_part(self):
        rows = [offer('a', 'Away', 0.80), offer('h', 'Home', 0.79, group='left_out')]
        self.assertEqual([m for m, _ in picked(rows, 0.02, target=1)], ['a'])

    def test_fill_steps_are_unchanged(self):
        rows = [offer('a', 'Away', 0.70, group='left_out', profit=0.62),
                offer('h', 'Home', 0.69, group='left_out', profit=0.60)]
        self.assertEqual(picked(rows, 0.02), picked(rows, None))

    def test_no_margin_is_exactly_the_old_selection(self):
        rows = [offer(f'm{i}', 'Home' if i % 2 else 'Away', 0.76 + i / 100) for i in range(20)]
        plain, none = [dict(r) for r in rows], [dict(r) for r in rows]
        mr.select(plain, 15)
        mr.select(none, 15, home_margin=None)
        self.assertEqual(plain, none)

    def test_the_picks_that_only_the_preference_put_on_the_list_are_marked(self):
        rows = [offer('a', 'Away', 0.85), offer('h', 'Home', 0.84)]
        with_, without = [dict(r) for r in rows], [dict(r) for r in rows]
        mr.select(with_, 1, home_margin=0.02)
        mr.select(without, 1)
        self.assertEqual(mr.mark_home_preferred(with_, without), 1)
        self.assertEqual({r['_match']: r[mr.HOME_PREFERRED_COLUMN] for r in with_}, {'a': False, 'h': True})

    def test_the_summary_section(self):
        frame = pd.DataFrame([{**offer('h', 'Home', 0.84), 'new_master_decision': 'SHORTLISTED',
                               mr.HOME_PREFERRED_COLUMN: True},
                              {**offer('a', 'Away', 0.85), 'new_master_decision': 'SHORTLISTED',
                               mr.HOME_PREFERRED_COLUMN: False}])
        info = mr.home_preference_summary(frame, 0.02)
        self.assertEqual((info['version'], info['max_no_loss_behind'], info['home_picks'], info['away_picks'],
                          info['picks_by_preference']), (mr.HOME_PREFERENCE_VERSION, 0.02, 1, 1, 1))


class MasterConfigTest(unittest.TestCase):
    def test_live_at_two_points_and_rolls_back_to_null(self):
        self.assertEqual(ms.home_preference(), 0.02)
        block = ms.load_config()['home_preference']
        self.assertIn('Paul, 19 Dec 2026', block['decided'])
        self.assertIn('null', block['note'])
        self.assertIsNone(ms.home_preference({'home_preference': {'max_no_loss_behind': None}}))
        self.assertIsNone(ms.home_preference({}))
        for bad in ({'home_preference': {}}, {'home_preference': {'max_no_loss_behind': 1.5}},
                    {'home_preference': {'max_no_loss_behind': '0.02'}},
                    {'home_preference': {'max_no_loss_behind': True}}, {'home_preference': 0.02}):
            with self.assertRaises(ValueError):
                ms.home_preference(bad)

    def test_runs_record_it_and_earlier_runs_none(self):
        self.assertEqual(ms.recorded_home_preference({'home_preference': {'max_no_loss_behind': 0.02}}), 0.02)
        self.assertIsNone(ms.recorded_home_preference({'version': ms.VERSION_AH_LIVE}))
        self.assertIsNone(ms.recorded_home_preference(None))

    def test_a_replay_scope_replaces_the_live_value(self):
        self.assertEqual(ms.live_home_preference(), 0.02)
        with ms.home_preference_scope(None):
            self.assertIsNone(ms.live_home_preference())
        self.assertEqual(ms.live_home_preference(), 0.02)

    def test_its_columns_come_last_only_for_runs_made_under_it(self):
        self.assertEqual(ms.live_columns(research_fill=True, home_preference=True)[-3:],
                         [mr.RESEARCH_FILL_COLUMN, *mr.HOME_PREFERENCE_COLUMNS])
        self.assertFalse(set(mr.HOME_PREFERENCE_COLUMNS) & set(ms.live_columns(research_fill=True)))


def lucky_offer(i, side, score, rank=None, line=1.0, **extra):
    return {'new_master_rank': rank, 'new_master_decision': 'SHORTLISTED' if rank else 'LEFT_OUT',
            'new_master_tier': 'safe' if rank else None, 'kickoff_utc': f'2026-12-{20 + i % 3:02d}T15:00:00+00:00',
            'league': 'Premier League', 'home_team': f'Home {i}', 'away_team': f'Away {i}',
            'market': f'Asian Handicap {side} {line:+.2f}', 'market_to_bet': f'{side} {line:+.2f}',
            'bookmaker': 'Pinnacle', 'offered_decimal_odds': 1.5, 'in_cagey_tier': True, 'in_value_shortlist': False,
            'cagey_no_loss_probability': score, 'ranking_no_loss_probability': score,
            'research_no_loss_probability': score, 'heads_up_for': None, 'new_master_version': ms.VERSION_AH_LIVE,
            **extra}


class LuckyTest(unittest.TestCase):
    def setUp(self):
        self.config = lp.load_config()

    def test_v8_is_v7_with_the_margin(self):
        # lucky-picks-v9 (safety changes), v10 (odds cap), v11 (research-confirmed first), v12 and v13 follow
        self.assertEqual(lp.tiered_versions(self.config)[-7:-5], [V7, V8])
        v7, v8 = (lp.tiered_config(self.config, rule)['tiers'] for rule in (V7, V8))
        self.assertEqual(v8.pop(lp.HOME), 0.02)
        self.assertNotIn(lp.HOME, v7)
        for tiers in (v7, v8):
            tiers.pop('version'), tiers.pop('status')
        self.assertEqual(v7, v8)
        self.assertTrue(lp.in_sets(V8, self.config) and lp.in_sets(V7, self.config))

    def test_v8_and_its_successor_start_new_sets(self):
        # Paul, 19 Dec 2026: v8 was switched live in its release, then v9 (the safety changes) the same day, then
        # v10 (the odds cap) on 20 Dec 2026.
        # v12 on 20-21 Dec 2026, v10 again on 21-22 Dec, then v13 (v10 without its price-drift check)
        self.assertEqual(self.config['live'], 'lucky-picks-v13')
        self.assertEqual(lucky_sets.set_version({**self.config, 'live': V8}), V8)
        self.assertEqual(lucky_sets.set_version({**self.config, 'live': V7}), V7)
        self.assertEqual(lucky_sets.set_version({**self.config, 'live': 'lucky-picks-v6'}), V7)

    def test_a_set_of_another_set_rule_carries_on(self):
        # 20 Dec 2026 fix: a new rule no longer starts a set of its own while one is running (lucky_sets.advance).
        previous = {'version': V7, 'set': {'locks_utc': '2026-12-20T14:40:00+00:00'}, 'picks': [{}]}
        now = lucky_sets.clock(CLOCK)
        self.assertIsNotNone(lucky_sets.usable(previous, now, {**self.config, 'live': V7}))
        self.assertIsNotNone(lucky_sets.usable(previous, now, self.config))
        self.assertIsNone(lucky_sets.usable({**previous, 'version': 'lucky-picks-v6'}, now, self.config))

    def test_home_order_prefers_home_within_the_margin_only_under_v8(self):
        rows = [{**lucky_offer(1, 'Away', 0.85), 'lucky_score': 0.85}, {**lucky_offer(2, 'Home', 0.83), 'lucky_score': 0.83},
                {**lucky_offer(3, 'Home', 0.82), 'lucky_score': 0.82}]
        v7, v8 = (lp.tiered_config(self.config, rule)['tiers'] for rule in (V7, V8))
        order = lambda rule: [r['home_team'] for r in sorted(rows, key=lp.home_order(rule))]
        self.assertEqual(order(v7), ['Home 1', 'Home 2', 'Home 3'])
        self.assertEqual(order(v8), ['Home 2', 'Home 1', 'Home 3'])

    def test_the_pool_of_a_crowded_group_takes_the_home_pick_under_v8(self):
        # eleven plus-line picks in the first draw group: six drawn from the best ten, so the eleventh never takes part
        # under v7; a home pick within two points of the tenth takes its place in the pool under v8.
        rows = [lucky_offer(i, 'Away', 0.90 - i / 1000, rank=i + 1) for i in range(10)]
        rows.append(lucky_offer(10, 'Home', 0.885, rank=11))
        frame = pd.DataFrame(rows)
        pool = lambda rule: lp.candidates(frame, lp.tiered_config(self.config, rule))[0]
        key = lambda rule: [r['home_team'] for r in sorted(pool(rule), key=lp.home_order(
            lp.tiered_config(self.config, rule)['tiers']))][:10]
        self.assertNotIn('Home 10', key(V7))
        self.assertIn('Home 10', key(V8))

    def test_v8_needs_its_own_version_and_a_margin(self):
        for change in ({'version': V7}, {'max_no_loss_behind': 1.2}, {'max_no_loss_behind': None}):
            bad = copy.deepcopy(self.config)
            bad['tiers']['home_preference'].update(change)
            path = self._write(bad)
            with self.assertRaises(ValueError):
                lp.load_config(path)

    def _write(self, config):
        import json
        import tempfile
        from pathlib import Path
        folder = tempfile.mkdtemp()
        path = Path(folder) / 'lucky.json'
        path.write_text(json.dumps(config), encoding='utf-8')
        return path


class ReviewTest(unittest.TestCase):
    def graded(self, side, status, line=1.0, week=0, profit=None, **extra):
        profit = {'WON': 0.5, 'LOST': -1.0, 'REFUNDED': 0.0}[status] if profit is None else profit
        return {'market': f'Asian Handicap {side} {line:+.2f}', 'result_status': status, 'unit_profit': profit,
                'kickoff_utc': f'2026-12-{1 + 7 * week:02d}T15:00:00Z', 'ranking_no_loss_probability': 0.8, **extra}

    def test_home_and_away_side_by_side(self):
        master = pd.DataFrame([self.graded('Home', 'WON'), self.graded('Home', 'LOST', line=-0.5),
                               self.graded('Away', 'WON'), self.graded('Away', 'REFUNDED'),
                               {**self.graded('Home', 'WON'), 'market': 'Home win'}])
        info = har.review(pd.DataFrame(), master)
        groups = info['master_all']['groups']
        self.assertEqual((groups['home']['graded'], groups['away']['graded']), (2, 2))
        self.assertEqual((groups['home']['no_loss_rate'], groups['away']['no_loss_rate']), (0.5, 1.0))
        self.assertEqual(groups['home plus lines']['graded'], 1)
        self.assertEqual(info['master_since_preference']['groups']['home']['graded'], 0)
        self.assertAlmostEqual(info['master_all']['home_minus_away']['no_loss']['difference'], -0.5)
        self.assertFalse(info['automatic_production_change'])

    def test_runs_under_the_preference_are_shown_apart(self):
        master = pd.DataFrame([self.graded('Home', 'WON', **{mr.HOME_PREFERENCE_COLUMN: 0.02}),
                               self.graded('Away', 'LOST', **{mr.HOME_PREFERENCE_COLUMN: None})])
        info = har.review(pd.DataFrame(), master)
        self.assertEqual(info['master_since_preference']['groups']['home']['graded'], 1)
        self.assertEqual(info['master_since_preference']['groups']['away']['graded'], 0)

    def test_the_report_lines(self):
        master = pd.DataFrame([self.graded('Home', 'WON', week=w) for w in range(3)]
                              + [self.graded('Away', 'LOST', week=w) for w in range(3)])
        lucky = pd.DataFrame([{**self.graded('Away', 'WON'), 'lucky_score': 0.81, 'lucky_version': V8}])
        text = '\n'.join(har.lines({har.KEY: har.review(lucky, master)}))
        self.assertIn('Home against away picks', text)
        self.assertIn('Home minus away', text)
        self.assertIn(f'1 of Lucky\'s picks were drawn under {V8}', text)
        self.assertEqual(har.lines({}), [])


if __name__ == '__main__':
    unittest.main()
