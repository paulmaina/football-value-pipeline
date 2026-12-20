"""Lucky_Picks: home picks move up (Paul, 20 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: home picks move up").
`lucky-picks-v11` is `lucky-picks-v10` with one change: a home pick in a tier and line group is drawn in the earliest
such group whose weakest away pick scores at most 2 points above it. "Research-backed" and "Fill" neither give nor take
picks, and away picks never move.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import lucky_picks as lp
import lucky_sets as ls
from test_safety_changes import CLOCK, SEED, lucky_offer

V10, V11 = 'lucky-picks-v10', 'lucky-picks-v11'


def away(i, score, **extra):
    return lucky_offer(i, score, rank=i + 1, side='Away', line=1.0, **extra)


def home(i, score, line=0.0, **extra):
    return lucky_offer(i, score, rank=i + 1, side='Home', line=line, **extra)


class HomeGroupsTest(unittest.TestCase):
    def setUp(self):
        self.config = lp.load_config()

    def groups(self, rows, rule=V11):
        inside, outside = lp.candidates(pd.DataFrame(rows), lp.tiered_config(self.config, rule))
        self.assertEqual(outside, [])  # the master's picks only
        return {r['home_team']: (r['lucky_draw_group'], r['lucky_line_group']) for r in inside}

    def draw(self, rows, rule=V11):
        return lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=rule, run_seed=SEED).to_dict('records')

    def test_v11_is_live_and_is_v10_with_the_margin(self):
        self.assertEqual(self.config['live'], V11)
        self.assertEqual(lp.tiered_versions(self.config)[-2:], [V10, V11])
        self.assertTrue(lp.in_sets(V11, self.config))
        self.assertEqual(ls.set_version(self.config), V11)  # switching to it starts a new set
        v10, v11 = (copy.deepcopy(lp.tiered_config(self.config, rule)['tiers']) for rule in (V10, V11))
        self.assertEqual(v11.pop(lp.HOME_UP), 0.02)
        self.assertNotIn(lp.HOME_UP, v10)
        for tiers in (v10, v11):
            tiers.pop('version')
            tiers.pop('status')
        self.assertEqual(v10, v11)  # the window, nine picks, trebles, drift skip and home preference stay

    def test_a_home_pick_within_two_points_is_drawn_in_the_earlier_group(self):
        # nine away plus lines fill Tier 1 plus; a home AH 0 pick (Tier 1 other) scores 1.5 points below the weakest
        rows = [away(i, 0.80 + i / 100) for i in range(9)] + [home(9, 0.785)]
        self.assertEqual(self.groups(rows, V10)['Home 9'], ('Tier 1 other', 'other'))
        self.assertEqual(self.groups(rows)['Home 9'], ('Tier 1 plus', 'other'))  # keeps its own line group
        self.assertNotIn('Home 9', [r['home_team'] for r in self.draw(rows, V10)])  # v10: never reached
        drawn = self.draw(rows)
        self.assertEqual(len(drawn), 9)
        # ten picks for nine places in Tier 1 plus: the weighted draw decides which nine
        self.assertTrue(all(r['lucky_draw_group'] == 'Tier 1 plus' for r in drawn))

    def test_the_home_pick_takes_a_place_on_most_seeds(self):
        rows = [away(i, 0.80 + i / 100) for i in range(9)] + [home(9, 0.83)]
        seeds = [f'{n:064x}' for n in range(40)]
        taken = sum('Home 9' in [r['home_team'] for r in lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=V11,
                                                                   run_seed=s).to_dict('records')] for s in seeds)
        self.assertGreater(taken, 20)  # one of ten for nine places, never under v10
        self.assertEqual(sum('Home 9' in [r['home_team'] for r in lp.draw(
            pd.DataFrame(rows), CLOCK, self.config, rule=V10, run_seed=s).to_dict('records')] for s in seeds), 0)

    def test_a_home_pick_further_behind_stays_in_its_group(self):
        rows = [away(i, 0.80 + i / 100) for i in range(9)] + [home(9, 0.779)]
        self.assertEqual(self.groups(rows)['Home 9'], ('Tier 1 other', 'other'))

    def test_the_earliest_group_within_the_margin_takes_it(self):
        # Tier 1 plus's weakest away pick is 0.90; Tier 2 plus's is 0.80 (cagey-backed: research too far below)
        rows = [away(0, 0.90), away(1, 0.92), away(2, 0.80, research_no_loss_probability=0.60),
                home(3, 0.79, line=1.0, in_cagey_tier=False, in_value_shortlist=True)]  # Tier 3 plus
        before = self.groups(rows, V10)
        self.assertEqual((before['Home 2'], before['Home 3']), (('Tier 2 plus', 'plus'), ('Tier 3 plus', 'plus')))
        self.assertEqual(self.groups(rows)['Home 3'], ('Tier 2 plus', 'plus'))

    def test_research_backed_and_fill_neither_give_nor_take(self):
        rows = [away(0, 0.80, both_agree=True),  # research-backed: not a group's weakest away pick
                away(1, 0.86),
                home(2, 0.79),  # within 2 points of the research-backed pick, not of Tier 1 plus's 0.86: stays
                home(3, 0.74, line=1.0),  # below the safe score: Fill, last
                home(4, 0.85, both_agree=True)]  # research-backed home pick stays first
        groups = self.groups(rows)
        self.assertEqual(groups['Home 0'], (lp.RESEARCH_BACKED, 'plus'))
        self.assertEqual(groups['Home 2'], ('Tier 1 other', 'other'))
        self.assertEqual(groups['Home 3'], (lp.FILL, 'plus'))
        self.assertEqual(groups['Home 4'], (lp.RESEARCH_BACKED, 'other'))

    def test_away_picks_never_move(self):
        rows = [away(0, 0.80), lucky_offer(1, 0.85, rank=2, side='Away', line=0.0)]  # away AH 0: Tier 1 other
        self.assertEqual(self.groups(rows)['Home 1'], ('Tier 1 other', 'other'))

    def test_a_set_drawn_under_v11_checks_against_its_rule(self):
        rows = [away(i, 0.80 + i / 100) for i in range(9)] + [home(9, 0.83)]
        drawn = self.draw(rows)
        self.assertEqual({r['lucky_version'] for r in drawn}, {V11})
        again = self.draw(rows)
        self.assertEqual([lp._identity(r) for r in drawn], [lp._identity(r) for r in again])

    def test_the_rule_needs_its_own_version_and_a_margin(self):
        for change in ({'version': V10}, {'max_no_loss_behind': 1.5}, {'max_no_loss_behind': None},
                       {'max_no_loss_behind': True}):
            bad = copy.deepcopy(self.config)
            bad['tiers']['home_groups'].update(change)
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'lucky_picks_config.json'
                path.write_text(json.dumps(bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    lp.load_config(path)


if __name__ == '__main__':
    unittest.main()
