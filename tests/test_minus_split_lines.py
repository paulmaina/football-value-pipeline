"""Two changes of 20 Dec 2026 (Paul, direct changes with no shadow test; docs/plan.md Decisions, "Minus quarter and half
lines left out" and "Lucky_Picks: research-confirmed picks first"), both for fewer lost bets:

- Both lists (and so the master and Lucky_Picks) leave out Asian handicap lines on the backed side that are minus and
  not whole: -0.25, -0.5, -0.75, -1.25 and so on (cagey_correction_config.json excluded_markets). Whole lines (AH 0,
  -1, -2) and plus lines stay. Runs record their exclusions and replay under them.
- Lucky_Picks lucky-picks-v11 is v10 with the "Research-backed" draw group holding the picks whose research no-loss is
  more than 0 and less than 4 points above the cagey tier's (the master's gap_points) in place of the master's
  both_agree. Everything else is v10's.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import lucky_picks as lp
import lucky_review as lr
import lucky_sets as ls
import price_edge_cagey_shortlist as v28
from test_safety_changes import CLOCK, SEED, lucky_offer

V10, V11 = 'lucky-picks-v10', 'lucky-picks-v11'
MINUS_SPLIT = [f'Asian Handicap {side} {line:+.2f}' for side in ('Home', 'Away')
               for line in (-0.25, -0.5, -0.75, -1.25, -1.5, -1.75, -2.25, -2.5, -2.75)]


class MinusLinesTest(unittest.TestCase):
    def test_both_lists_exclude_every_minus_split_line_and_nothing_whole_or_plus(self):
        excluded = v28.load_settings()['excluded_markets']
        self.assertTrue(set(MINUS_SPLIT) <= set(excluded))
        for kept in ('Asian Handicap Home +0.00', 'Asian Handicap Away -1.00', 'Asian Handicap Home -2.00',
                     'Asian Handicap Away +0.25', 'Asian Handicap Home +0.50', 'Asian Handicap Away +1.75'):
            self.assertNotIn(kept, excluded)
        # Every Asian handicap label it excludes is a minus line that is not a whole number, on the ladder.
        from asian_handicap import LINES
        for label in (m for m in excluded if m.startswith('Asian Handicap ')):
            line = float(label.split()[-1])
            self.assertTrue(line < 0 and line != int(line) and line in LINES, label)
        self.assertEqual(len([m for m in excluded if m.startswith('Asian Handicap ')]), 18)

    def test_an_excluded_line_is_rejected_by_both_lists_and_a_whole_line_is_kept(self):
        settings = v28.load_settings()
        for market, rejected in (('Asian Handicap Home -0.75', True), ('Asian Handicap Away -0.50', True),
                                 ('Asian Handicap Home -1.00', False), ('Asian Handicap Away +0.25', False)):
            item = {'market': market, 'market_to_bet': market, 'decision': 'SELECTED', 'rejection_reasons': None,
                    'cagey_tier_decision': 'SELECTED', 'cagey_tier_reasons': None}
            v28.apply_market_exclusions(item, settings)
            with self.subTest(market=market):
                self.assertEqual(item['decision'] == 'REJECTED', rejected)
                self.assertEqual(item['cagey_tier_decision'] == 'REJECTED', rejected)

    def test_runs_before_it_replay_under_the_exclusions_they_recorded(self):
        before = [m for m in v28.load_settings()['excluded_markets'] if m not in MINUS_SPLIT]
        self.assertEqual(before, ['Away win', 'Double Chance 12', 'Double Chance 1X', 'Double Chance X2',
                                  'Draw No Bet Away', 'Draw No Bet Home', 'Home win', 'Over 1.5'])
        item = {'market': 'Asian Handicap Home -0.75', 'decision': 'SELECTED', 'rejection_reasons': None}
        v28.apply_market_exclusions(item, {'excluded_markets': before})
        self.assertEqual(item['decision'], 'SELECTED')
        # No exclusion empties a value market group: they are all Asian handicap lines.
        self.assertEqual(v28.excluded_groups(v28.load_settings()['excluded_markets']), v28.excluded_groups(before))


class ConfirmedFirstTest(unittest.TestCase):
    def setUp(self):
        self.config = lp.load_config()
        self.v11 = lp.tiered_config(self.config, V11)

    def draw(self, rows, rule=V11):
        return lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=rule, run_seed=SEED).to_dict('records')

    def test_v11_is_v10_with_the_band(self):
        # live 20 Dec 2026 until lucky-picks-v12 (both agree, then research-confirmed) the same day
        self.assertEqual(lp.tiered_versions(self.config)[-4:-2], [V10, V11])
        self.assertTrue(lp.in_sets(V11, self.config))
        self.assertEqual(ls.set_version({**self.config, 'live': V11}), V11)
        v10, v11 = (copy.deepcopy(lp.tiered_config(self.config, rule)['tiers']) for rule in (V10, V11))
        self.assertEqual(v11.pop(lp.CONFIRMED), (0.0, 4.0))
        self.assertNotIn(lp.CONFIRMED, v10)
        for tiers in (v10, v11):
            tiers.pop('version'), tiers.pop('status')
        self.assertEqual(v10, v11)

    def test_the_band_is_more_than_0_and_less_than_4_points(self):
        rule = self.v11['tiers']
        for gap, inside in ((0.0, False), (0.01, True), (2.0, True), (3.99, True), (4.0, False), (-1.0, False),
                            (None, False), (float('nan'), False), ('', False)):
            with self.subTest(gap=gap):
                self.assertEqual(lp.research_backed({'gap_points': gap, 'both_agree': True}, rule), inside)
        # v9 and v10 keep the master's both_agree
        v10 = lp.tiered_config(self.config, V10)['tiers']
        self.assertTrue(lp.research_backed({'gap_points': -1.0, 'both_agree': True}, v10))
        self.assertFalse(lp.research_backed({'gap_points': 2.0, 'both_agree': False}, v10))

    def test_confirmed_picks_are_drawn_first_and_both_agree_alone_is_not(self):
        rows = [*(lucky_offer(i, 0.95, rank=i + 1, gap_points=-6.0) for i in range(9)),  # nine safe picks fill the set
                lucky_offer(20, 0.78, rank=10, gap_points=2.5),
                lucky_offer(21, 0.78, rank=11, both_agree=True, gap_points=-2.0)]
        groups = lambda rule: {r['home_team']: r['lucky_draw_group']
                               for r in lp.candidates(pd.DataFrame(rows), lp.tiered_config(self.config, rule))[0]}
        self.assertEqual((groups(V11)['Home 20'], groups(V11)['Home 21']), (lp.RESEARCH_BACKED, 'Tier 1 plus'))
        self.assertEqual((groups(V10)['Home 20'], groups(V10)['Home 21']), ('Tier 1 plus', lp.RESEARCH_BACKED))
        v11, v10 = self.draw(rows), self.draw(rows, V10)
        self.assertEqual((v11[0]['home_team'], v11[0]['lucky_draw_group']), ('Home 20', lp.RESEARCH_BACKED))
        self.assertEqual((v10[0]['home_team'], v10[0]['lucky_draw_group']), ('Home 21', lp.RESEARCH_BACKED))
        self.assertEqual(len(v11), 9)

    def test_the_safe_score_still_comes_first(self):
        rows = [lucky_offer(1, 0.70, rank=1, gap_points=2.0), lucky_offer(2, 0.85, rank=2, gap_points=-5.0)]
        groups = {r['home_team']: r['lucky_draw_group'] for r in self.draw(rows)}
        self.assertEqual(groups, {'Home 1': lp.FILL, 'Home 2': 'Tier 1 plus'})

    def test_the_band_needs_its_own_version_and_low_below_high(self):
        for change in ({'version': V10}, {'max_points_above_cagey_exclusive': 0},
                       {'min_points_above_cagey_exclusive': None}, {'max_points_above_cagey_exclusive': True}):
            bad = copy.deepcopy(self.config)
            bad['tiers']['research_confirmed'].update(change)
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'lucky_picks_config.json'
                path.write_text(json.dumps(bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    lp.load_config(path)


class ConfirmedReviewTest(unittest.TestCase):
    """The weekly report grades lucky-picks-v11's research-confirmed group apart, with lost bets."""

    def rows(self):
        def pick(i, group, status, version=V11):
            return {**lucky_offer(i, 0.8, rank=i + 1), 'lucky_version': version, 'lucky_draw_group': group,
                    'lucky_tier': lp.BOTH_AGREE, 'lucky_line_group': lp.PLUS, 'lucky_score': 0.8,
                    'result_status': status, 'unit_profit': -1.0 if status == 'LOST' else 0.4,
                    'snapshot_generated_utc': '2026-12-21T06:00:00Z'}
        return [pick(0, lp.RESEARCH_BACKED, 'WON'), pick(1, lp.RESEARCH_BACKED, 'LOST'),
                pick(2, lp.RESEARCH_BACKED, 'REFUNDED'), pick(3, 'Tier 1 plus', 'LOST'),
                pick(4, 'Tier 1 plus', 'LOST'), pick(5, lp.RESEARCH_BACKED, 'LOST', version=V10)]

    def test_the_v11_groups_apart_with_lost_bets(self):
        lucky, master = lr.tagged(pd.DataFrame(self.rows()), pd.DataFrame())
        info = lr.review(lucky, master)
        groups = info['research_confirmed']['groups']
        self.assertEqual(info['research_confirmed']['version'], V11)
        confirmed, others = groups[lr.CONFIRMED_GROUPS[0]], groups[lr.CONFIRMED_GROUPS[1]]
        self.assertEqual((confirmed['picks'], confirmed['graded'], confirmed['lost']), (3, 3, 1))  # not the v10 pick
        self.assertEqual((others['picks'], others['lost']), (2, 2))
        self.assertAlmostEqual(confirmed['return_per_bet'], (0.4 - 1.0 + 0.4) / 3)
        text = '\n'.join(lr.lines({lr.KEY: info}))
        self.assertIn('research-confirmed group (lucky-picks-v11', text)
        self.assertIn(f'| {lr.CONFIRMED_GROUPS[0]} | 3 | 3 | 1 |', text)

    def test_earlier_rules_have_no_v11_rows(self):
        self.assertIsNone(lr.confirmed_tag({'lucky_version': V10, 'lucky_draw_group': lp.RESEARCH_BACKED}, V11))
        self.assertIsNone(lr.confirmed_tag({'lucky_version': V11, 'lucky_draw_group': None}, V11))
        info = lr.review(*lr.tagged(pd.DataFrame(), pd.DataFrame()))
        self.assertEqual({g['picks'] for g in info['research_confirmed']['groups'].values()}, {0})


if __name__ == '__main__':
    unittest.main()
