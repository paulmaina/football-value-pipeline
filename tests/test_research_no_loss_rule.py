"""Research shortlist no-loss first (Paul, 7 Dec 2026; docs/plan.md Phase 12 Part A, step A2).

Rule local-research-no-loss-120-200-v1: v3's eligibility, ranked by the research model's no-loss probability
(P(net >= 0), a push counts), then expected return, then positive-return probability, then higher odds, then earlier
kickoff; home win, away win, 1X, X2 and Asian handicap only. v3 stays registered and replays byte for byte.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from offline_test_case import OfflineQuotePolicyTestCase
from test_price_edge_shortlist import NOW, FRESH, quote, offer
from test_team_research_profit import researched
from test_value_per_market import run, V2
import price_edge_cagey_shortlist as v28
import profit_shortlist as ps

REPO = Path(__file__).resolve().parents[1]
SETTINGS = {**V2, 'value_rule': ps.RULE_NO_LOSS}
KINDS = ('win', 'half_win', 'push', 'half_loss', 'loss')
# Home goals minus away goals.
DISTRIBUTION = {'-2': .1, '-1': .2, '0': .3, '1': .25, '2': .15}


def evidence_row(distribution=DISTRIBUTION, **extra):
    row = researched(**extra)
    evidence = json.loads(row['team_research_json'])
    evidence['margin_distribution'] = dict(distribution)
    row['team_research_json'] = json.dumps(evidence)
    return row


def item(market, side, line, price=1.5, stamp=None, **extra):
    return {'market': market, 'handicap_side': side, 'handicap_line': line, 'offered_decimal_odds': price,
            'offered_last_update_utc': stamp or NOW.isoformat(), 'bookmaker': 'Pinnacle', **extra}


class SettlementTest(unittest.TestCase):
    """Every outcome type on whole, half and quarter lines, from the research distribution alone."""
    CASES = [  # market, side, line, (win, half win, push, half loss, loss)
        ('Home win', 'home', -.5, (.4, 0, 0, 0, .6)),
        ('Away win', 'away', -.5, (.3, 0, 0, 0, .7)),
        ('Double Chance 1X', 'home', .5, (.7, 0, 0, 0, .3)),
        ('Double Chance X2', 'away', .5, (.6, 0, 0, 0, .4)),
        ('Asian Handicap Home +0.00', 'home', 0., (.4, 0, .3, 0, .3)),
        ('Asian Handicap Home -0.25', 'home', -.25, (.4, 0, 0, .3, .3)),
        ('Asian Handicap Home +0.25', 'home', .25, (.4, .3, 0, 0, .3)),
        ('Asian Handicap Home -0.75', 'home', -.75, (.15, .25, 0, 0, .6)),
        ('Asian Handicap Home -1.00', 'home', -1., (.15, 0, .25, 0, .6)),
        ('Asian Handicap Home -1.25', 'home', -1.25, (.15, 0, 0, .25, .6)),
        ('Asian Handicap Home +1.25', 'home', 1.25, (.7, .2, 0, 0, .1)),
        ('Asian Handicap Away +1.00', 'away', 1., (.6, 0, .25, 0, .15)),
        ('Asian Handicap Away -1.50', 'away', -1.5, (.1, 0, 0, 0, .9)),
    ]

    def test_every_outcome_type_sums_to_one_within_bounds(self):
        evidence = json.loads(evidence_row()['team_research_json'])
        for market, side, line, expected in self.CASES:
            with self.subTest(market=market):
                probs = ps.probabilities({}, item(market, side, line), evidence)
                values = [probs['p_' + k] for k in KINDS]
                np.testing.assert_allclose(values, expected, atol=1e-12)
                self.assertAlmostEqual(sum(values), 1., places=12)
                self.assertTrue(all(0 <= v <= 1 for v in values))

    def test_no_loss_is_net_return_at_least_zero_after_the_stake_cost(self):
        row = evidence_row()
        whole = ps.annotate(row, item('Asian Handicap Home +0.00', 'home', 0.), NOW, 0., rule=ps.RULE_NO_LOSS)
        self.assertAlmostEqual(whole['research_no_loss_probability'], .7)  # a push nets exactly zero at Pinnacle
        self.assertAlmostEqual(whole['research_positive_return_probability'], .4)  # a push is not a positive return
        self.assertAlmostEqual(whole['research_expected_return'], .4 * .5 - .3)
        self.assertAlmostEqual(whole['research_expected_value'], 1 + .4 * .5 - .3)
        quarter = ps.annotate(row, item('Asian Handicap Home -0.25', 'home', -.25), NOW, 0., rule=ps.RULE_NO_LOSS)
        self.assertAlmostEqual(quarter['research_no_loss_probability'], .4)  # a half loss is a loss
        half_win = ps.annotate(row, item('Asian Handicap Home +0.25', 'home', .25), NOW, 0., rule=ps.RULE_NO_LOSS)
        self.assertAlmostEqual(half_win['research_no_loss_probability'], .7)
        costly = ps.annotate(row, item('Asian Handicap Home +0.00', 'home', 0.), NOW, .01, rule=ps.RULE_NO_LOSS)
        self.assertAlmostEqual(costly['research_no_loss_probability'], .4)  # with a cost a push nets below zero
        self.assertEqual(whole['rank_probability'], whole['research_no_loss_probability'])

    def test_the_live_stake_cost_is_zero(self):
        policy = json.loads((REPO / 'shortlist_quote_policy.json').read_text(encoding='utf-8'))
        self.assertEqual(policy['per_stake_cost_bps'], 0)
        self.assertEqual(policy['allowed_bookmakers'], ['Pinnacle'])


def eligible_frame(rows):
    base = {'league': 'Premier League', 'decision': 'ELIGIBLE', 'rejection_reasons': '', 'selection_tier': None,
            'value_market_group': 'asian_handicap', 'bookmaker': 'Pinnacle', 'fixture_id': None, 'research_p_win': .5}
    return pd.DataFrame([{**base, **r} for r in rows])


def fixture_fields(name, kickoff='2026-11-08T15:00:00+00:00'):
    return {'home_team': name, 'away_team': name + ' B', 'kickoff_utc': kickoff, 'date': kickoff[:10]}


class RankingTest(unittest.TestCase):
    def test_no_loss_first_then_expected_return_positive_return_odds_kickoff(self):
        figures = dict(research_no_loss_probability=.8, research_expected_return=.0,
                       research_positive_return_probability=.5, offered_decimal_odds=1.5)
        rows = [
            {**fixture_fields('A'), **figures, 'market': 'a', 'research_no_loss_probability': .9},
            {**fixture_fields('B'), **figures, 'market': 'b', 'research_expected_return': .05},
            {**fixture_fields('C'), **figures, 'market': 'c', 'research_positive_return_probability': .6},
            {**fixture_fields('D'), **figures, 'market': 'd', 'offered_decimal_odds': 1.6},
            {**fixture_fields('E', '2026-11-08T12:00:00+00:00'), **figures, 'market': 'e'},
            {**fixture_fields('F'), **figures, 'market': 'f'},
            # Lower no-loss beats nothing, however good its expected return: no EV gate, no fill.
            {**fixture_fields('G'), **figures, 'market': 'g', 'research_no_loss_probability': .2,
             'research_expected_return': -.4},
        ]
        selected, frame = ps.select(eligible_frame(rows), ps.RULE_NO_LOSS)
        self.assertEqual(selected.market.tolist(), list('abcdefg'))

    def test_one_per_match_and_group_and_no_filling(self):
        same = fixture_fields('A')
        rows = [{**same, 'market': 'safer', 'research_no_loss_probability': .8, 'research_expected_return': -.2,
                 'research_positive_return_probability': .4, 'offered_decimal_odds': 1.3},
                {**same, 'market': 'richer', 'research_no_loss_probability': .7, 'research_expected_return': .2,
                 'research_positive_return_probability': .7, 'offered_decimal_odds': 1.9},
                {**same, 'market': 'win', 'value_market_group': 'match_winner', 'research_no_loss_probability': .4,
                 'research_expected_return': -.3, 'research_positive_return_probability': .4,
                 'offered_decimal_odds': 1.8},
                {**fixture_fields('B'), 'market': 'rejected', 'decision': 'REJECTED', 'rejection_reasons': 'x',
                 'research_no_loss_probability': .99, 'research_expected_return': .5,
                 'research_positive_return_probability': .9, 'offered_decimal_odds': 1.5}]
        selected, frame = ps.select(eligible_frame(rows), ps.RULE_NO_LOSS)
        self.assertEqual(selected.market.tolist(), ['safer', 'win'])  # three qualify-able rows, two groups, no fill
        loser = frame.set_index('market').loc['richer']
        self.assertEqual(loser.decision, 'NOT_SELECTED')
        self.assertEqual(loser.rejection_reasons, 'higher no-loss-probability pick chosen in this market group')
        self.assertEqual(frame.set_index('market').loc['rejected', 'research_eligibility_status'], 'NOT_ELIGIBLE')
        self.assertEqual(frame.set_index('market').loc['rejected', 'research_exclusion_reasons'], 'x')
        self.assertEqual(frame.set_index('market').loc['safer', 'research_eligibility_status'], 'ELIGIBLE')
        # v3 on the same rows still ranks by positive-return probability.
        v3_frame = eligible_frame(rows).assign(profit_probability=lambda f: f.research_positive_return_probability,
                                               profit_expected_return=lambda f: f.research_expected_return)
        selected, _ = ps.select(v3_frame)
        self.assertIn('richer', selected.market.tolist())


class EligibilityTest(OfflineQuotePolicyTestCase):
    def test_odds_bounds(self):
        row = evidence_row()
        for price, eligible in [(1.20, False), (1.2001, True), (2.0, True), (2.0001, False)]:
            with self.subTest(price=price):
                out = ps.annotate(row, item('Home win', 'home', -.5, price), NOW, 0, rule=ps.RULE_NO_LOSS)
                self.assertEqual(out['decision'] == 'ELIGIBLE', eligible, out['rejection_reasons'])

    def test_missing_stale_and_future_quotes_and_missing_distributions_are_excluded(self):
        row = evidence_row()
        cases = {
            'missing price': (item('Home win', 'home', -.5, None), 'no offered quote at an allowed bookmaker'),
            'stale': (item('Home win', 'home', -.5, stamp=(NOW - pd.Timedelta(hours=25)).isoformat()),
                      'offered quote stale or unavailable'),
            'future': (item('Home win', 'home', -.5, stamp=(NOW + pd.Timedelta(minutes=2)).isoformat()),
                       'offered quote not observed before evaluation and kickoff'),
        }
        for name, (offer_, reason) in cases.items():
            with self.subTest(name):
                out = ps.annotate(row, offer_, NOW, 0, rule=ps.RULE_NO_LOSS)
                self.assertEqual(out['decision'], 'REJECTED')
                self.assertIn(reason, out['rejection_reasons'])
        bare = evidence_row()
        evidence = json.loads(bare['team_research_json'])
        evidence.pop('margin_distribution')
        bare['team_research_json'] = json.dumps(evidence)
        out = ps.annotate(bare, item('Home win', 'home', -.5), NOW, 0, rule=ps.RULE_NO_LOSS)
        self.assertIn('team goal-rate distribution unavailable at evaluation', out['rejection_reasons'])
        self.assertIsNone(out['research_no_loss_probability'])

    def test_over_1_5_and_double_chance_12_are_not_markets_of_the_rule(self):
        row = evidence_row()
        for market, side, line in [('Over 1.5', None, None), ('Double Chance 12', None, None),
                                   ('Under 3.5', None, None)]:
            with self.subTest(market=market):
                out = ps.annotate(row, item(market, side, line), NOW, 0, rule=ps.RULE_NO_LOSS)
                self.assertEqual(out['decision'], 'REJECTED')
                self.assertIn(ps.NO_LOSS_MARKET_REASON, out['rejection_reasons'])
                if market != 'Under 3.5':  # v3 still takes them (and the live config excludes them)
                    self.assertNotIn(ps.NO_LOSS_MARKET_REASON,
                                     ps.annotate(row, item(market, side, line), NOW, 0, rule=ps.RULE_V3)['rejection_reasons'])
        for market, *_ in SettlementTest.CASES:
            self.assertTrue(ps.no_loss_market({'market': market}), market)

    def test_end_to_end_markets_and_summary(self):
        row = evidence_row()
        row['price_edge_quotes'] = json.dumps(json.loads(row['price_edge_quotes']) + [
            quote('h2h', {'home': 1.8, 'draw': 4., 'away': 1.9}, book='1xBet'),
            quote('double_chance', {'home_draw': 1.5, 'draw_away': 1.6, 'home_away': 1.7}, book='1xBet')])
        row['asian_handicap_offers'] = json.dumps([offer('home', .25, 1.45), offer('home', 1., 1.30),
                                                   offer('away', 1., 1.35)])
        selected, decisions, summary = run(row, settings=SETTINGS)
        self.assertTrue(len(selected))
        self.assertFalse(selected.market.isin(['Over 1.5', 'Double Chance 12']).any())
        for market in ('Over 1.5', 'Double Chance 12'):
            rows = decisions[decisions.market.eq(market)]
            self.assertTrue(len(rows), market)  # still built (the cagey tier sees the same rows), never eligible
            self.assertTrue(rows.rejection_reasons.str.contains(ps.NO_LOSS_MARKET_REASON).all())
        self.assertTrue(((selected.offered_decimal_odds > 1.2) & (selected.offered_decimal_odds <= 2)).all())
        for group, picks in selected.groupby('value_market_group'):
            pool = decisions[decisions.value_market_group.eq(group) & decisions.decision.isin(['SHORTLISTED', 'NOT_SELECTED'])]
            self.assertAlmostEqual(picks.research_no_loss_probability.max(), pool.research_no_loss_probability.max())
        self.assertEqual(summary['value_rule'], ps.RULE_NO_LOSS)
        self.assertEqual(summary['selection_objective'], 'TEAM_RESEARCH_NO_LOSS_PROBABILITY')
        self.assertNotIn('Double Chance 12', summary['eligible_markets'])
        self.assertNotIn('Over 1.5', summary['eligible_markets'])
        self.assertNotIn(v28.GROUP_OVER_1_5, summary['value_market_group_counts'])
        self.assertFalse(summary['ev_required_for_selection'])
        for column in ps.NO_LOSS_COLUMNS:
            self.assertIn(column, selected.columns)
        pick = selected.iloc[0]
        self.assertEqual(pick.research_rule_version, ps.RULE_NO_LOSS)
        self.assertEqual(pick.research_model_version, json.loads(row['team_research_json'])['version'])
        self.assertEqual(pick.research_eligibility_status, 'ELIGIBLE')
        self.assertIn('research probability model has not passed a forward calibration gate', pick.research_warnings)
        self.assertEqual(len(pick.research_snapshot_id), 64)
        # v3 on the same inputs writes none of the new columns.
        old, old_decisions, _ = run(row, settings={**V2, 'value_rule': ps.RULE_V3})
        self.assertFalse(set(ps.NO_LOSS_COLUMNS) & set(old_decisions.columns))


class IndependenceTest(OfflineQuotePolicyTestCase):
    def test_changing_every_cagey_and_odds_field_leaves_research_probabilities_identical(self):
        row = evidence_row()
        base = ps.annotate(dict(row), item('Asian Handicap Home +0.25', 'home', .25, 1.5), NOW, 0, rule=ps.RULE_NO_LOSS)
        changed_row = dict(row, price_edge_quotes=json.dumps([]), asian_handicap_offers=json.dumps([]),
                           **{k: 9.9 for k in row if 'odds' in k or k.startswith('market_') or k.startswith('pinnacle')})
        cagey = {k: .123 for k in ('cagey_p_win', 'cagey_p_half_win', 'cagey_p_push', 'cagey_p_half_loss',
                                     'cagey_p_loss', 'cagey_no_loss_probability', 'corrected_no_loss_probability',
                                     'pinnacle_no_loss_probability', 'fair_odds', 'corrected_fair_odds')}
        other = ps.annotate(changed_row, item('Asian Handicap Home +0.25', 'home', .25, 1.9, **cagey), NOW, 0,
                            rule=ps.RULE_NO_LOSS)
        for kind in KINDS:
            self.assertEqual(base['research_p_' + kind], other['research_p_' + kind])
        # The price enters only the net figures of the selection layer.
        self.assertEqual(base['research_no_loss_probability'], other['research_no_loss_probability'])
        self.assertNotEqual(base['research_expected_return'], other['research_expected_return'])


def snapshots_with_rule(rule):
    root = REPO / 'football_output_v2' / 'performance' / 'snapshots'
    found = []
    for summary in sorted(root.glob('*/selection_summary.json')):
        data = json.loads(summary.read_text(encoding='utf-8'))
        if data.get('value_rule') == rule and data.get('selection_policy_version') == v28.POLICY:
            found.append((summary.parent, data))
    return sorted(found, key=lambda pair: pair[1]['generated_at_utc'])


def replay(folder, summary, rule):
    import narrow_margin
    from performance_tracking import utc
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], 'value_rule': rule}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    return predictions, v28.build_shortlist(
        predictions, utc(summary['generated_at_utc']), None, summary.get('quote_execution_policy'), settings=settings,
        model=narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None)


class StoredRunTest(unittest.TestCase):
    """A real stored v3 run: v3 replays byte for byte, the new rule leaves the cagey tier's picks alone, and the
    master takes nominations from both lists."""

    @classmethod
    def setUpClass(cls):
        runs = snapshots_with_rule(ps.RULE_V3)
        if not runs:
            raise unittest.SkipTest('no stored v3 run')
        cls.folder, cls.summary = runs[-1]
        cls.predictions, cls.v3 = replay(cls.folder, cls.summary, ps.RULE_V3)
        _, cls.no_loss = replay(cls.folder, cls.summary, ps.RULE_NO_LOSS)

    def test_v3_replays_byte_identically_from_the_stored_snapshot(self):
        from shortlist_replay import READ_IDS_AS_TEXT, clean, equivalent, difference
        expected = self.v3[0]
        actual = pd.read_csv(self.folder / 'shortlist.csv', low_memory=False, dtype=READ_IDS_AS_TEXT)
        written, replayed = clean(actual[list(expected.columns)]), clean(expected.replace('', None))
        self.assertTrue(equivalent(written, replayed), difference(written, replayed))
        self.assertEqual(list(actual.columns), list(expected.columns))

    def test_the_cagey_tier_keeps_its_picks_and_figures(self):
        labels = self.summary.get('cagey_tier_labels_version')
        before = v28.cagey_tier_list(self.v3[1], labels)
        after = v28.cagey_tier_list(self.no_loss[1], labels)
        self.assertEqual(list(before.columns), list(after.columns))
        # Only the value list's own decision on the shared offer row may differ.
        own = [c for c in before.columns if c not in ('decision', 'rejection_reasons', 'selection_tier')]
        pd.testing.assert_frame_equal(before[own], after[own])

    def test_research_probabilities_are_the_same_under_both_rules(self):
        columns = ['research_p_' + k for k in KINDS]
        pd.testing.assert_frame_equal(self.v3[1][columns], self.no_loss[1][columns])

    def test_the_master_takes_research_only_cagey_only_and_shared_nominations(self):
        import master_shortlist
        import shortlist_window
        with shortlist_window.scope(self.summary['shortlist_lookahead_hours']):
            frame, _ = master_shortlist.previous_live(
                self.no_loss[1], self.summary['generated_at_utc'], self.predictions,
                self.summary.get('cagey_model_version'), master_shortlist.cagey_settings(self.summary), None, None)
        value = frame.in_value_shortlist.astype(bool)
        cagey = frame.in_cagey_tier.astype(bool)
        self.assertTrue((value & ~cagey).any())
        self.assertTrue((~value & cagey).any())
        shared = frame[value & cagey]
        self.assertTrue(len(shared))
        self.assertTrue(shared.research_no_loss_probability.notna().all())
        self.assertTrue(shared.cagey_no_loss_probability.notna().all())
        picked = set(map(tuple, self.no_loss[0][['home_team', 'market']].values))
        nominated = set(map(tuple, frame.loc[value, ['home_team', 'market']].values))
        self.assertTrue(nominated <= picked)


if __name__ == '__main__':
    unittest.main()


class OutputFilesTest(OfflineQuotePolicyTestCase):
    """Raw and readable files and the reports check's replay under the no-loss rule (the workbook's value tab shows the readable file)."""

    def test_raw_replay_and_readable(self):
        import tempfile
        from unittest.mock import patch
        from test_cagey_no_loss_v4 import sample, NOW as CAGEY_NOW, POLICY
        from test_cagey_market_basis_v5 import V5
        from workflow_checks import raw_check
        from pipeline_health import write_generation_metadata
        from format_football_output import process_conservative_shortlist
        import master_shortlist as master
        import cagey_tier_v3 as tier
        settings = dict(V5, cagey_tier_rule=tier.RULE_MARKET_BASIS_120, value_rule=ps.RULE_NO_LOSS)
        data, monitor = sample(), []
        selected, decisions, summary = v28.build_shortlist(pd.DataFrame([data]), CAGEY_NOW, execution_policy=POLICY,
                                                           settings=settings, monitor=monitor)
        self.assertTrue(len(selected))
        picks = v28.cagey_tier_list(decisions)
        self.assertFalse(set(ps.NO_LOSS_COLUMNS) & set(picks.columns))
        self.assertTrue(selected.selection_objective.eq('NO_LOSS_PROBABILITY').all())
        self.assertTrue(selected.selection_rule.eq(ps.RULE_NO_LOSS).all())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw, out = root / 'raw', root / 'readable'
            raw.mkdir()
            out.mkdir()
            pd.DataFrame([data]).to_csv(raw / 'all_leagues_predictions.csv', index=False)
            selected.to_csv(raw / 'conservative_bet_shortlist.csv', index=False)
            selected.to_csv(raw / 'conservative_strict_qualifiers.csv', index=False)
            decisions.to_csv(raw / 'conservative_bet_rejections.csv', index=False)
            picks.to_csv(raw / v28.TIER_FILE, index=False)
            master.refresh(decisions, raw, summary, pd.DataFrame([data]))
            v28.record_monitoring(summary, monitor, raw)
            (raw / 'conservative_bet_summary.json').write_text(json.dumps(summary), encoding='utf-8')
            write_generation_metadata(raw, summary)
            with patch('requests.sessions.Session.request', side_effect=AssertionError('offline replay')):
                raw_check(root)
            process_conservative_shortlist(raw, out)
            frame = pd.read_csv(out / 'conservative_bet_shortlist_readable.csv')
            for column in ('Chance of no loss', 'Chance of positive return', 'Expected return after cost',
                           'Expected value (payout per unit)', 'Push', 'Rule', 'Research version', 'Evaluated (UTC)',
                           'Research data cutoff (UTC)', 'Research snapshot', 'Quote', 'Odds provider', 'Eligibility',
                           'Exclusion reasons', 'Coverage warnings'):
                self.assertIn(column, frame.columns)
            self.assertEqual(len(frame.columns), len(set(frame.columns)))
            self.assertTrue(frame['Rule'].eq(ps.RULE_NO_LOSS).all())
            self.assertTrue(frame['Coverage warnings'].str.contains('forward calibration gate').all())
