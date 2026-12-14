"""The research fill-policy study (scripts/research_fill_policy.py): fixtures only, no archived run or graded file read."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))

import master_reconciliation as mr  # noqa: E402
import research_fill_policy as rfp  # noqa: E402


def graded(weeks, no_loss, profit=None, source='cagey tier'):
    n = len(weeks)
    return pd.DataFrame({'week': weeks, 'no_loss': no_loss, 'profit': profit if profit is not None else [0.0] * n,
                         'source': source})


class SourceTest(unittest.TestCase):
    def test_cagey_wins_and_value_only_is_a_research_fill(self):
        self.assertEqual(rfp.source({'in_cagey_tier': True, 'in_value_shortlist': True}), rfp.CAGEY)
        self.assertEqual(rfp.source({'in_cagey_tier': 'False', 'in_value_shortlist': 'True'}), rfp.RESEARCH)
        self.assertIsNone(rfp.source({'in_cagey_tier': False, 'in_value_shortlist': False}))

    def test_prepared_keeps_settled_picks_before_the_cutoff(self):
        frame = pd.DataFrame({
            'kickoff_utc': ['2026-11-20T19:00:00Z', '2026-12-01T19:00:00Z', '2026-12-02T12:00:00Z',
                            '2026-11-21T12:00:00Z'],
            'unit_profit': [0.5, -1.0, 0.4, None], 'result_status': ['WON', 'LOST', 'WON', None],
            'market': ['Asian Handicap Home -0.5', 'Home win', 'Asian Handicap Away +0.25', 'Away win'],
            'in_cagey_tier': [True, False, True, True], 'in_value_shortlist': [False, True, False, False]})
        out = rfp.prepared(frame)
        self.assertEqual(len(out), 2)  # 2 Dec is forward holdout 2; the unsettled pick is not graded
        self.assertEqual(out.no_loss.tolist(), [1, 0])
        self.assertEqual(out.source.tolist(), [rfp.CAGEY, rfp.RESEARCH])
        self.assertEqual(out.ah.tolist(), [True, False])
        self.assertEqual(out.week.tolist(), ['2026-11-16', '2026-11-30'])


class PolicyTest(unittest.TestCase):
    def row(self, match, ranking, value=True, cagey=False, profit=0.6):
        return {'_match': match, 'new_master_group': 'included' if ranking >= 0.75 else 'fill',
                'ranking_no_loss_probability': ranking, 'ranking_profit_probability': profit,
                'cagey_no_loss_probability': None, 'offered_decimal_odds': 1.8, 'in_value_shortlist': value,
                'in_cagey_tier': cagey, 'kickoff_utc': '2026-11-20T19:00:00Z', 'market': 'Asian Handicap Home -0.5'}

    def test_market_no_loss_reads_the_master_ranking_view(self):
        self.assertEqual(rfp.market_no_loss({'ranking_no_loss_probability': 0.8, 'cagey_no_loss_probability': 0.7}),
                         0.8)
        self.assertEqual(rfp.market_no_loss({'ranking_no_loss_probability': None, 'cagey_no_loss_probability': 0.7}),
                         0.7)
        self.assertIsNone(rfp.market_no_loss({}))

    def test_policies_drop_only_value_only_nominations_below_the_threshold(self):
        def picked(threshold):
            rows = [self.row('m1', 0.82), self.row('m2', 0.77), self.row('m3', 0.70),
                    self.row('m4', 0.60, value=True, cagey=True)]
            with rfp.with_policy(threshold):
                mr.select(rows, 15)
            return sorted(r['_match'] for r in rows if r.get('new_master_decision') == 'SHORTLISTED')
        self.assertEqual(picked(None), ['m1', 'm2', 'm3', 'm4'])
        self.assertEqual(picked(0.75), ['m1', 'm2', 'm4'])
        self.assertEqual(picked(0.80), ['m1', 'm4'])
        self.assertEqual(picked(0.85), ['m4'])  # a cagey-tier nomination is never a research fill
        self.assertEqual(picked('none'), ['m4'])
        self.assertIs(mr.select.__name__, 'select')  # the wrapper is gone after the scope

    def test_five_policies(self):
        self.assertEqual(list(rfp.POLICIES), ['a', 'b', 'c', 'd', 'e'])
        self.assertEqual([rfp.POLICIES[k] for k in 'bcd'], [0.75, 0.80, 0.85])


class MeasureTest(unittest.TestCase):
    def test_week_draws_match_a_direct_resample(self):
        f = graded(['w1'] * 3 + ['w2'] * 2 + ['w3'] * 5, [1, 0, 1, 1, 1, 0, 0, 1, 0, 1])
        point, sampled, weeks = rfp.week_draws({'x': (f, 'no_loss')}, draws=500, seed=7)
        self.assertEqual(weeks, 3)
        self.assertAlmostEqual(point['x'], 0.6)
        rng = np.random.default_rng(7)
        counts = rng.multinomial(3, np.full(3, 1 / 3), size=500)
        by_week = {w: g.no_loss.to_numpy() for w, g in f.groupby('week')}
        direct = [np.concatenate([np.tile(by_week[w], c) for w, c in zip(['w1', 'w2', 'w3'], row)]).mean()
                  for row in counts]
        np.testing.assert_allclose(sampled['x'], direct)

    def test_difference_power_and_needed_count(self):
        rng = np.random.default_rng(3)
        weeks = [f'w{i % 10}' for i in range(400)]
        a = graded(weeks[:100], (rng.random(100) < 0.70).astype(int), source=rfp.RESEARCH)
        b = graded(weeks, (rng.random(400) < 0.78).astype(int))
        d = rfp.difference(a, b)
        p = (a.no_loss.sum() + b.no_loss.sum()) / 500
        binomial = (rfp.Z_ALPHA + rfp.Z_POWER) * math.sqrt(p * (1 - p) * (1 / 100 + 1 / 400))
        self.assertAlmostEqual(d['mde_80_binomial'], binomial)
        self.assertEqual(d['mde_80'], max(d['mde_80_weeks'], binomial))
        self.assertLess(d['pick_level_interval']['low'], d['estimate'])
        # n grows with (mde / target)^2: halving the target quadruples the count.
        self.assertEqual(rfp.needed(d, 0.05), math.ceil(100 * (d['mde_80'] / 0.05) ** 2))
        self.assertAlmostEqual(rfp.needed(d, 0.05) / rfp.needed(d, 0.10), 4, delta=0.05)
        self.assertIsNone(rfp.needed({'n_a': 0, 'n_b': 3, 'mde_80': 0.1}, 0.05))

    def test_changed_compares_dropped_fills_with_their_replacements(self):
        def frame(rows):
            return pd.DataFrame(rows, columns=['fixture_key', 'market', 'no_loss', 'source', 'week'])
        base = frame([('f1', 'AH', 1, rfp.CAGEY, 'w1'), ('f2', 'AH', 0, rfp.RESEARCH, 'w1'),
                      ('f3', 'AH', 0, rfp.RESEARCH, 'w2')])
        policy = frame([('f1', 'AH', 1, rfp.CAGEY, 'w1'), ('f2', 'AH2', 1, rfp.CAGEY, 'w1')])
        c = rfp.changed(policy, base)
        self.assertEqual((c['dropped'], c['dropped_research_fills'], c['added']), (2, 2, 1))
        self.assertEqual((c['dropped_no_loss_rate'], c['added_no_loss_rate']), (0.0, 1.0))
        self.assertAlmostEqual(c['added_minus_dropped']['estimate'], 1.0)
        p = rfp.paired(policy, base)
        self.assertAlmostEqual(p['estimate'], 1.0 - 1 / 3)


class AhReliabilityLabelTest(unittest.TestCase):
    def test_benchmark_label_says_positive_is_m_worse(self):
        text = (REPO / 'scripts' / 'ah_reliability.py').read_text(encoding='utf-8')
        self.assertIn('M minus model, no-loss log loss per event (positive = M worse, the model better)', text)
        self.assertNotIn('positive = M better', text)


if __name__ == '__main__':
    unittest.main()
