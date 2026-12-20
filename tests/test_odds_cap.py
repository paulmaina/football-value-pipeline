"""Odds capped at 1.50 (Paul, 20 Dec 2026; docs/plan.md Decisions, "Odds capped at 1.50"): the value list
(local-research-no-loss-120-150-v2), the cagey tier (no-loss-market-reference-120-150-v7), the master's executable pool
(master_shortlist_config.json odds_window) and Lucky_Picks (lucky-picks-v10) take odds above 1.20 and at most 1.50. The
rules they replace stay registered, and runs replay under the window they recorded.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

import pandas as pd

from offline_test_case import OfflineQuotePolicyTestCase
import cagey_tier_v3 as tier
import lucky_picks as lp
import lucky_sets as ls
import master_reconciliation as mr
import master_shortlist as ms
import price_edge_cagey_shortlist as v28
import profit_shortlist as ps
from test_safety_changes import CLOCK, SEED, lucky_offer

REPO = Path(__file__).resolve().parents[1]
V9, V10 = 'lucky-picks-v9', 'lucky-picks-v10'


class RulesTest(unittest.TestCase):
    def test_the_capped_rules_are_the_uncapped_ones_with_a_lower_ceiling(self):
        self.assertEqual((ps.odds_ceiling(ps.RULE_NO_LOSS_150), ps.odds_ceiling(ps.RULE_NO_LOSS)), (1.5, 2.0))
        self.assertEqual(ps.ODDS_FLOOR[ps.RULE_NO_LOSS_150], ps.ODDS_FLOOR[ps.RULE_NO_LOSS])
        self.assertEqual(ps.columns(ps.RULE_NO_LOSS_150), ps.columns(ps.RULE_NO_LOSS))
        self.assertIn(ps.RULE_NO_LOSS_150, ps.NO_LOSS_RULES)
        self.assertEqual(v28.VALUE_RULE_LOCAL_NO_LOSS_150, ps.RULE_NO_LOSS_150)
        self.assertIn(v28.VALUE_RULE_LOCAL_NO_LOSS_150, v28.LOCAL_RESEARCH_RULES)
        self.assertEqual((tier.odds_ceiling(tier.RULE_MARKET_BASIS_150), tier.odds_ceiling(tier.RULE_MARKET_BASIS_120)),
                         (1.5, 2.0))
        self.assertEqual(tier.odds_floor(tier.RULE_MARKET_BASIS_150), tier.odds_floor(tier.RULE_MARKET_BASIS_120))
        self.assertEqual(tier.columns(tier.RULE_MARKET_BASIS_150), tier.columns(tier.RULE_MARKET_BASIS_120))
        self.assertIn(tier.RULE_MARKET_BASIS_150, tier.MARKET_BASIS_RULES)
        self.assertEqual(v28.TIER_RULE_MARKET_BASIS_150, tier.RULE_MARKET_BASIS_150)

    def test_the_live_config_and_its_rollback(self):
        config = json.loads((REPO / 'cagey_correction_config.json').read_text(encoding='utf-8'))
        self.assertEqual((config['value_rule'], config['cagey_tier_rule']),
                         (ps.RULE_NO_LOSS_150, tier.RULE_MARKET_BASIS_150))
        for rollback in (ps.RULE_NO_LOSS, tier.RULE_MARKET_BASIS_120):
            self.assertIn(rollback, config['odds_window'])

    def test_the_release_is_logged_once(self):
        import model_activity as ma
        line = ma.value_rule_release_event([], {'value_rule': ps.RULE_NO_LOSS_150}, '2026-12-20T12:00:00Z')
        self.assertIn('1.50', line['details'])
        self.assertIsNone(ma.value_rule_release_event([line], {'value_rule': ps.RULE_NO_LOSS_150}))


class ValueCapTest(OfflineQuotePolicyTestCase):
    def test_the_capped_rule_takes_odds_up_to_1_50(self):
        from test_price_edge_shortlist import NOW
        from test_team_research_profit import researched
        row = researched()
        for rule, price, eligible in [(ps.RULE_NO_LOSS_150, 1.2001, True), (ps.RULE_NO_LOSS_150, 1.5, True),
                                      (ps.RULE_NO_LOSS_150, 1.5001, False), (ps.RULE_NO_LOSS_150, 1.20, False),
                                      (ps.RULE_NO_LOSS, 1.5001, True), (ps.RULE_NO_LOSS, 2.0, True)]:
            item = {'market': 'Asian Handicap Home +0.50', 'handicap_side': 'home', 'handicap_line': .5,
                    'offered_decimal_odds': price, 'offered_last_update_utc': NOW.isoformat()}
            with self.subTest(rule=rule, price=price):
                out = ps.annotate(row, item, NOW, 0, rule=rule)
                self.assertEqual(out['decision'] == 'ELIGIBLE', eligible, out['rejection_reasons'])
        out = ps.annotate(row, {'market': 'Asian Handicap Home +0.50', 'handicap_side': 'home', 'handicap_line': .5,
                                'offered_decimal_odds': 1.6, 'offered_last_update_utc': NOW.isoformat()}, NOW, 0,
                          rule=ps.RULE_NO_LOSS_150)
        self.assertEqual(out['rejection_reasons'], 'offered odds above 1.50')


class CageyCapTest(OfflineQuotePolicyTestCase):
    def test_v7_takes_odds_up_to_1_50_and_v6_keeps_2_00(self):
        from test_cagey_market_basis_v5 import context, pin
        from test_cagey_no_loss_v4 import sample, POLICY, item, NOW as CAGEY_NOW
        for rule, price, accepted in [(tier.RULE_MARKET_BASIS_150, 1.200001, True),
                                      (tier.RULE_MARKET_BASIS_150, 1.5, True),
                                      (tier.RULE_MARKET_BASIS_150, 1.500001, False),
                                      (tier.RULE_MARKET_BASIS_120, 1.500001, True)]:
            candidate = item(price=price)
            tier.annotate(candidate, context(), sample(), CAGEY_NOW, POLICY, 0., rule=rule, pin=pin())
            with self.subTest(rule=rule, price=price):
                self.assertEqual(candidate['cagey_tier_decision'] == 'ELIGIBLE', accepted, candidate['cagey_tier_reasons'])
                self.assertEqual(candidate['cagey_tier_rule'], rule)
        candidate = item(price=1.6)
        tier.annotate(candidate, context(), sample(), CAGEY_NOW, POLICY, 0., rule=tier.RULE_MARKET_BASIS_150, pin=pin())
        self.assertIn('cagey offered odds outside (1.20, 1.50]', candidate['cagey_tier_reasons'])


class MasterWindowTest(unittest.TestCase):
    ROW = {'bookmaker': 'Pinnacle', 'source_market': 'spreads', 'market': 'Asian Handicap Home +0.50',
           'handicap_side': 'home', 'handicap_line': 0.5}

    def test_the_window_replaces_the_rules_own(self):
        config = mr.load_config()
        window = ms.odds_window()
        self.assertEqual(window, {'min_odds_exclusive': 1.2, 'max_odds_inclusive': 1.5})
        capped = mr.with_odds_window(config, window)
        self.assertIs(mr.with_odds_window(config, None), config)
        self.assertEqual(config['execution']['max_odds_inclusive'], 2.0)  # the rule's own stays for replays
        for price, ok_capped, ok_rule in [(1.5, True, True), (1.51, False, True), (1.2, False, True),
                                          (1.18, False, True), (2.0, False, True)]:
            row = {**self.ROW, 'offered_decimal_odds': price}
            with self.subTest(price=price):
                self.assertEqual(mr.executable(row, capped) is None, ok_capped)
                self.assertEqual(mr.executable(row, config) is None, ok_rule)
        self.assertEqual(mr.executable({**self.ROW, 'offered_decimal_odds': 1.6}, capped),
                         'offered odds outside (1.20, 1.50]')

    def test_switch_record_and_replay(self):
        self.assertIsNone(ms.odds_window({'odds_window': None}))
        self.assertIsNone(ms.odds_window({}))
        for bad in ({'max_odds_inclusive': 1.5}, {'min_odds_exclusive': 1.5, 'max_odds_inclusive': 1.2},
                    {'min_odds_exclusive': True, 'max_odds_inclusive': 1.5}, 'yes'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ms.odds_window({'odds_window': bad})
        info = {'odds_window': {'version': mr.ODDS_WINDOW_VERSION, 'min_odds_exclusive': 1.2,
                                'max_odds_inclusive': 1.5}}
        self.assertEqual(ms.recorded_odds_window(info), {'min_odds_exclusive': 1.2, 'max_odds_inclusive': 1.5})
        self.assertIsNone(ms.recorded_odds_window({'version': ms.VERSION_AH_LIVE}))
        self.assertEqual(ms.live_odds_window(), {'min_odds_exclusive': 1.2, 'max_odds_inclusive': 1.5})
        with ms.odds_window_scope(None):
            self.assertIsNone(ms.live_odds_window())
        self.assertEqual(ms.live_odds_window(), {'min_odds_exclusive': 1.2, 'max_odds_inclusive': 1.5})


class LuckyCapTest(unittest.TestCase):
    def setUp(self):
        self.config = lp.load_config()

    def draw(self, rows, rule):
        return lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=rule, run_seed=SEED).to_dict('records')

    def test_v10_is_v9_with_the_window(self):
        # live 20 Dec 2026 until lucky-picks-v11 (research-confirmed picks first) the same day
        self.assertEqual(lp.tiered_versions(self.config)[-4:-2], [V9, V10])
        self.assertTrue(lp.in_sets(V10, self.config))
        self.assertEqual(ls.set_version({**self.config, 'live': V10}), V10)
        v9, v10 = (copy.deepcopy(lp.tiered_config(self.config, rule)['tiers']) for rule in (V9, V10))
        self.assertEqual((v10['min_odds_exclusive'], v10['max_odds_inclusive']), (1.2, 1.5))
        self.assertEqual((v9['min_odds_exclusive'], v9['max_odds_inclusive']), (1.2, 2.0))
        self.assertTrue(v10.pop(lp.CAP))
        self.assertNotIn(lp.CAP, v9)
        for tiers in (v9, v10):
            for key in ('version', 'status', 'min_odds_exclusive', 'max_odds_inclusive'):
                tiers.pop(key)
        self.assertEqual(v9, v10)

    def test_a_master_pick_above_1_50_is_not_drawn_under_v10(self):
        rows = [lucky_offer(i, 0.80 + i / 100, rank=i + 1) for i in range(4)]
        rows[0]['offered_decimal_odds'] = 1.6
        v9, v10 = self.draw(rows, V9), self.draw(rows, V10)
        self.assertIn('Home 0', [r['home_team'] for r in v9])
        self.assertNotIn('Home 0', [r['home_team'] for r in v10])
        self.assertEqual(len(v10), 3)

    def test_the_cap_needs_its_own_version(self):
        import tempfile
        for change in ({'version': V9}, {'max_odds_inclusive': 1.2}, {'max_odds_inclusive': None}):
            bad = copy.deepcopy(self.config)
            bad['tiers']['odds_cap'].update(change)
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'lucky_picks_config.json'
                path.write_text(json.dumps(bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    lp.load_config(path)


if __name__ == '__main__':
    unittest.main()
