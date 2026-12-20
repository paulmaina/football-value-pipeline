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


class GapSkipReviewTest(unittest.TestCase):
    """The picks the research-gap skip left out, graded beside the master's picks and apart from the drift skip's
    (report only; the PR #355 review: each reason on its own)."""
    EARLY, LATE = '2026-12-20T09:00:00+00:00', '2026-12-21T09:00:00+00:00'
    PLUS = 'Asian Handicap Home +0.50'

    @staticmethod
    def row(generated, match, market, reason, decision='NOT_SELECTED', **extra):
        return {'snapshot_generated_utc': generated, 'league': 'Ligue 1', 'home_team': f'Home {match}',
                'away_team': f'Away {match}', 'kickoff_utc': '2026-12-22T19:00:00+00:00', 'market': market,
                'new_master_decision': decision, 'new_master_reason': reason, **extra}

    def test_each_skip_keeps_its_own_offers(self):
        import price_drift_review as pdr
        rows = [self.row(self.EARLY, 1, self.PLUS, mr.RESEARCH_GAP_REASON, offered_decimal_odds=1.40),
                self.row(self.LATE, 1, self.PLUS, mr.RESEARCH_GAP_REASON, offered_decimal_odds=1.38),
                self.row(self.LATE, 2, self.PLUS, mr.PRICE_DRIFT_REASON),
                self.row(self.EARLY, 3, self.PLUS, mr.RESEARCH_GAP_REASON),  # later picked: the master's already
                self.row(self.LATE, 3, self.PLUS, 'step 1', decision='SHORTLISTED')]
        gap = pdr.frozen_rows(rows, mr.RESEARCH_GAP_REASON)
        self.assertEqual([(r['home_team'], r['offered_decimal_odds']) for r in gap], [('Home 1', 1.38)])
        self.assertEqual([r['home_team'] for r in pdr.frozen_rows(rows)], ['Home 2'])  # the drift skip's alone

    def test_figures_beside_the_masters_picks_under_the_skip_and_the_weekly_report(self):
        import price_drift_review as pdr
        import price_edge_tracking as pet
        from test_safety_changes import DriftSkipReviewTest
        g = DriftSkipReviewTest.graded
        skipped = pd.DataFrame([g(1, 'LOST', -1.0, 0.80), g(2, 'WON', 0.4, 0.78)])
        master = pd.DataFrame([g(4, 'WON', 0.3, 0.85, **{mr.RESEARCH_GAP_COLUMN: 4.0, mr.PRICE_DRIFT_COLUMN: 0.5}),
                               g(5, 'LOST', -1.0, 0.85, **{mr.RESEARCH_GAP_COLUMN: None, mr.PRICE_DRIFT_COLUMN: 1.0})])
        info = pdr.review(skipped, master, mr.RESEARCH_GAP_COLUMN)
        self.assertEqual((info['skipped_matches']['picks'], info['skipped_matches']['graded']), (2, 2))
        self.assertAlmostEqual(info['skipped_matches']['no_loss_rate'], 0.5)
        self.assertEqual(info['master_picks']['picks'], 1)  # only the run made under the research-gap skip
        text = pet.report({**DriftSkipReviewTest.summary(), pdr.GAP_KEY: info})
        self.assertIn('## Master picks skipped for the research gap (since 20 Dec 2026; report only)', text)
        self.assertIn('| match level: skipped matches | 2 | 2 | 0 | 50.0% |', text)
        self.assertEqual(pdr.gap_lines({}), [])

    def test_the_weekly_review_writes_its_own_skipped_picks_file(self):
        import tempfile
        from pathlib import Path
        import price_drift_review as pdr
        import price_edge_tracking as pet
        with tempfile.TemporaryDirectory() as tmp:
            summary = pet.review(Path(tmp), [], [], pd.Timestamp('2026-12-21T12:00:00Z'))
            self.assertTrue((Path(tmp) / pet.OUTPUT_DIR / pdr.GAP_GRADED_FILE).exists())
        self.assertEqual(summary[pdr.GAP_KEY]['skipped']['picks'], 0)


if __name__ == '__main__':
    unittest.main()
