"""The research-gap skip and the half-point price-drift skip (Paul, 20 Dec 2026; docs/plan.md Decisions, "Research-gap
skip and a half-point price-drift skip"), for fewer lost bets: a nomination whose research no-loss is 4+ points above the
cagey tier's while the cagey tier's is above Pinnacle's margin-free one is withdrawn before the master is chosen, and the
price-drift skip withdraws from half a point (1 point on 19-20 Dec 2026). Runs record both and replay under them;
earlier runs replay as they were.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import unittest

import pandas as pd

import master_reconciliation as mr
import master_shortlist as ms


def offer(match, chance, gap=None, cagey=None, pinnacle=None, line=1.0, group='included', **extra):
    """One master row for select(): a nominated, executable offer in `match` with its gap (research minus cagey,
    points), cagey and Pinnacle no-loss."""
    return {'_match': match, 'new_master_group': group, 'ranking_no_loss_probability': chance,
            'ranking_profit_probability': 0.6, 'offered_decimal_odds': 1.5, 'kickoff_utc': '2026-12-21T15:00:00Z',
            'league': 'Premier League', 'home_team': f'Home {match}', 'away_team': f'Away {match}',
            'market': f'Asian Handicap Home {line:+.2f}', 'handicap_side': 'home', 'handicap_line': line,
            'gap_points': gap, 'cagey_no_loss_probability': cagey, 'pinnacle_no_loss_probability': pinnacle, **extra}


class FlagTest(unittest.TestCase):
    def test_research_four_points_above_cagey_and_cagey_above_pinnacle(self):
        flagged = lambda **k: mr.research_gap_flagged(offer('m', 0.8, **k), 4.0)
        self.assertTrue(flagged(gap=4.0, cagey=0.80, pinnacle=0.79))
        self.assertTrue(flagged(gap=12.0, cagey=0.80, pinnacle=0.70))
        self.assertFalse(flagged(gap=3.99, cagey=0.80, pinnacle=0.79))  # research within 4 points
        self.assertFalse(flagged(gap=-6.0, cagey=0.80, pinnacle=0.79))  # research below cagey
        self.assertFalse(flagged(gap=8.0, cagey=0.80, pinnacle=0.80))  # cagey level with Pinnacle
        self.assertFalse(flagged(gap=8.0, cagey=0.78, pinnacle=0.80))  # cagey below Pinnacle
        for missing in ({'gap': None, 'cagey': 0.8, 'pinnacle': 0.7}, {'gap': 8.0, 'cagey': None, 'pinnacle': 0.7},
                        {'gap': 8.0, 'cagey': 0.8, 'pinnacle': None}):
            self.assertFalse(flagged(**missing))  # an offer without all three figures is kept


class MasterGapTest(unittest.TestCase):
    def test_withdrawn_before_selection_and_another_offer_takes_the_match(self):
        rows = [offer('m', 0.86, gap=6.0, cagey=0.86, pinnacle=0.84),  # the safest line, withdrawn
                offer('m', 0.82, gap=1.0, cagey=0.82, pinnacle=0.83, line=0.75),
                offer('n', 0.80, gap=9.0, cagey=0.80, pinnacle=0.78)]  # the match's only offer: no pick
        self.assertEqual(mr.research_gap(rows, 4.0), 2)
        mr.select(rows, 15)
        picks = [(r['_match'], r['handicap_line']) for r in rows if r['new_master_decision'] == 'SHORTLISTED']
        self.assertEqual(picks, [('m', 0.75)])
        self.assertEqual([r['new_master_reason'] for r in (rows[0], rows[2])], [mr.RESEARCH_GAP_REASON] * 2)

    def test_an_offer_the_drift_skip_withdrew_keeps_that_reason(self):
        rows = [offer('m', 0.86, gap=6.0, cagey=0.86, pinnacle=0.84, new_master_nominated=False,
                      _price_drift_refused=True)]
        self.assertEqual(mr.research_gap(rows, 4.0), 0)
        mr.select(rows, 15)
        self.assertEqual(rows[0]['new_master_reason'], mr.PRICE_DRIFT_REASON)

    def test_summary_counts_withdrawn_offers(self):
        frame = pd.DataFrame([{**offer('m', 0.86), 'new_master_reason': mr.RESEARCH_GAP_REASON},
                              {**offer('n', 0.80), 'new_master_reason': ''}])
        info = mr.research_gap_summary(frame, 4.0)
        self.assertEqual((info['version'], info['min_points_above_cagey'], info['refused_offers']),
                         (mr.RESEARCH_GAP_VERSION, 4.0, 1))


class MasterConfigTest(unittest.TestCase):
    def test_live_at_four_points_and_rolls_back_to_null(self):
        self.assertEqual(ms.research_gap_points(), 4.0)
        block = ms.load_config()['research_gap']
        self.assertIn('Paul, 20 Dec 2026', block['decided'])
        self.assertIn('null', block['note'])
        self.assertIsNone(ms.research_gap_points({'research_gap': {'min_points_above_cagey': None}}))
        self.assertIsNone(ms.research_gap_points({}))
        for bad in ({'research_gap': {}}, {'research_gap': {'min_points_above_cagey': 0}},
                    {'research_gap': {'min_points_above_cagey': '4'}},
                    {'research_gap': {'min_points_above_cagey': True}}, {'research_gap': 4.0}):
            with self.assertRaises(ValueError):
                ms.research_gap_points(bad)

    def test_the_drift_skip_is_half_a_point(self):
        self.assertEqual(ms.price_drift_limit(), 0.5)
        self.assertTrue(mr.drifted(-0.5, ms.price_drift_limit()))
        self.assertFalse(mr.drifted(-0.49, ms.price_drift_limit()))

    def test_runs_record_it_replay_under_it_and_earlier_runs_none(self):
        self.assertEqual(ms.recorded_research_gap({'research_gap': {'min_points_above_cagey': 4.0}}), 4.0)
        self.assertIsNone(ms.recorded_research_gap({'version': ms.VERSION_AH_LIVE}))
        self.assertIsNone(ms.recorded_research_gap(None))
        self.assertEqual(ms.live_research_gap(), 4.0)
        with ms.research_gap_scope(None):
            self.assertIsNone(ms.live_research_gap())
        self.assertEqual(ms.live_research_gap(), 4.0)

    def test_its_column_comes_after_everything_only_for_runs_made_under_it(self):
        self.assertEqual(ms.live_columns(research_fill=True, home_preference=True, price_drift=True,
                                         research_gap=True)[-3:],
                         [*mr.PRICE_DRIFT_COLUMNS, mr.RESEARCH_GAP_COLUMN])
        self.assertNotIn(mr.RESEARCH_GAP_COLUMN,
                         ms.live_columns(research_fill=True, home_preference=True, price_drift=True))


if __name__ == '__main__':
    unittest.main()
