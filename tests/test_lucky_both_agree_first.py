"""lucky-picks-v12 (Paul, 20 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: both agree, then research-confirmed"), a
direct change for fewer lost bets: v11 with its "Research-backed" group split in two. The master's both_agree picks are
"Research-backed" and drawn first, the other picks in v11's band (research 0 to 4 points above the cagey tier) are
"Research-confirmed" and drawn second, then the tier and line groups, and "Fill" last; the safe score still decides
first. The weekly report grades v12's three groups apart, with lost bets.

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
from test_safety_changes import CLOCK, SEED, lucky_offer

V11, V12 = 'lucky-picks-v11', 'lucky-picks-v12'


class RuleTest(unittest.TestCase):
    def setUp(self):
        self.config = lp.load_config()
        self.v12 = lp.tiered_config(self.config, V12)

    def draw(self, rows, rule=V12):
        return lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=rule, run_seed=SEED).to_dict('records')

    def groups(self, rows, rule=V12):
        return {r['home_team']: r['lucky_draw_group']
                for r in lp.candidates(pd.DataFrame(rows), lp.tiered_config(self.config, rule))[0]}

    def test_v12_is_v11_with_the_split(self):
        # live 20-21 Dec 2026; back to lucky-picks-v10 since 21 Dec 2026 (Paul), v12 kept so its sets replay
        self.assertEqual(self.config['live'], 'lucky-picks-v10')
        self.assertEqual(lp.tiered_versions(self.config)[-2:], [V11, V12])
        self.assertTrue(lp.in_sets(V12, self.config))
        self.assertEqual(ls.set_version({**self.config, 'live': V12}), V12)
        v11, v12 = (copy.deepcopy(lp.tiered_config(self.config, rule)['tiers']) for rule in (V11, V12))
        self.assertTrue(v12.pop(lp.TIERED))
        self.assertNotIn(lp.TIERED, v11)
        self.assertEqual(v12[lp.CONFIRMED], v11[lp.CONFIRMED])
        order = v12.pop(lp.ORDER)
        self.assertEqual(order[:2], [lp.RESEARCH_BACKED, lp.RESEARCH_CONFIRMED])
        self.assertEqual([g for g in order if g != lp.RESEARCH_CONFIRMED], v11.pop(lp.ORDER))
        self.assertEqual(order[-1], lp.FILL)
        for tiers in (v11, v12):
            tiers.pop('version'), tiers.pop('status')
        self.assertEqual(v11, v12)

    def test_both_agree_first_then_the_rest_of_the_band(self):
        rows = [lucky_offer(1, 0.80, rank=1, both_agree=True, gap_points=-2.0),  # both agree, outside the band
                lucky_offer(2, 0.80, rank=2, both_agree=True, gap_points=2.0),  # both
                lucky_offer(3, 0.80, rank=3, gap_points=2.0),  # the band only
                lucky_offer(4, 0.80, rank=4, gap_points=-6.0)]  # neither
        self.assertEqual(self.groups(rows), {'Home 1': lp.RESEARCH_BACKED, 'Home 2': lp.RESEARCH_BACKED,
                                             'Home 3': lp.RESEARCH_CONFIRMED, 'Home 4': 'Tier 1 plus'})
        self.assertEqual(self.groups(rows, V11), {'Home 1': 'Tier 1 plus', 'Home 2': lp.RESEARCH_BACKED,
                                                  'Home 3': lp.RESEARCH_BACKED, 'Home 4': 'Tier 1 plus'})

    def test_the_draw_takes_both_agree_then_the_band_before_any_other_group(self):
        rows = [*(lucky_offer(i, 0.95, rank=i + 1, gap_points=-6.0) for i in range(9)),  # nine safe picks
                lucky_offer(20, 0.78, rank=10, both_agree=True, gap_points=-1.0),
                lucky_offer(21, 0.78, rank=11, gap_points=3.0)]
        out = self.draw(rows)
        self.assertEqual([(r['home_team'], r['lucky_draw_group']) for r in out[:2]],
                         [('Home 20', lp.RESEARCH_BACKED), ('Home 21', lp.RESEARCH_CONFIRMED)])
        self.assertEqual(len(out), 9)
        self.assertEqual(sorted(r['lucky_bet'] for r in out), [1, 1, 1, 2, 2, 2, 3, 3, 3])

    def test_the_safe_score_still_comes_first(self):
        rows = [lucky_offer(1, 0.70, rank=1, both_agree=True, gap_points=2.0),
                lucky_offer(2, 0.70, rank=2, gap_points=2.0)]
        self.assertEqual(set(self.groups(rows).values()), {lp.FILL})

    def test_v12_needs_its_own_version_beside_the_band(self):
        for change in ({'version': V11}, {'version': None}):
            bad = copy.deepcopy(self.config)
            bad['tiers']['research_tiered'].update(change)
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'lucky_picks_config.json'
                path.write_text(json.dumps(bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    lp.load_config(path)
        bad = copy.deepcopy(self.config)
        del bad['tiers']['research_confirmed']
        bad['live'] = 'lucky-picks-v10'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'lucky_picks_config.json'
            path.write_text(json.dumps(bad), encoding='utf-8')
            with self.assertRaises(ValueError):
                lp.load_config(path)


class ReviewTest(unittest.TestCase):
    def test_v12s_three_groups_apart_with_lost_bets(self):
        def pick(i, group, status, version=V12):
            return {**lucky_offer(i, 0.8, rank=i + 1), 'lucky_version': version, 'lucky_draw_group': group,
                    'lucky_tier': lp.BOTH_AGREE, 'lucky_line_group': lp.PLUS, 'lucky_score': 0.8,
                    'result_status': status, 'unit_profit': -1.0 if status == 'LOST' else 0.4,
                    'snapshot_generated_utc': '2026-12-21T06:00:00Z'}
        rows = [pick(0, lp.RESEARCH_BACKED, 'WON'), pick(1, lp.RESEARCH_BACKED, 'WON'),
                pick(2, lp.RESEARCH_CONFIRMED, 'LOST'), pick(3, 'Tier 1 plus', 'LOST'),
                pick(4, 'Tier 2 plus', 'WON'), pick(5, lp.RESEARCH_BACKED, 'LOST', version=V11)]
        info = lr.review(*lr.tagged(pd.DataFrame(rows), pd.DataFrame()))
        groups = info['research_tiered']['groups']
        self.assertEqual(info['research_tiered']['version'], V12)
        self.assertEqual([(g['picks'], g['lost']) for g in groups.values()], [(2, 0), (1, 1), (2, 1)])
        self.assertEqual(info['research_confirmed']['groups'][lr.CONFIRMED_GROUPS[0]]['picks'], 1)  # the v11 pick
        text = '\n'.join(lr.lines({lr.KEY: info}))
        self.assertIn('both agree, then research-confirmed (lucky-picks-v12', text)
        self.assertIn(f'| {lr.TIERED_GROUPS[0]} | 2 | 2 | 0 |', text)
        self.assertIsNone(lr.tiered_tag({'lucky_version': V11, 'lucky_draw_group': lp.RESEARCH_BACKED}, V12))


if __name__ == '__main__':
    unittest.main()
