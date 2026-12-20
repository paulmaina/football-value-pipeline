"""The no-loss calibration section of the weekly price-edge report (Paul, 20 Dec 2026; docs/plan.md Decisions,
"No-loss calibration check"), report only: the market and research no-loss ratings against graded Asian handicap
results, by list, by research model and by rating band, with A2 CALIBRATION REVIEW DUE at 150 graded A2 offers.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import ast
import json
import unittest
from pathlib import Path

import pandas as pd

import calibration_review as cr

REPO = Path(__file__).resolve().parents[1]


def pick(n, status, market_nl=None, research_nl=None, model=None, week=0, market='Asian Handicap Home +1.00',
         evaluated='2026-11-30T10:00:00Z', **extra):
    kickoff = pd.Timestamp('2026-11-02T15:00:00Z') + pd.Timedelta(days=7 * week)
    return {'fixture_id': n, 'market': market, 'result_status': status, 'kickoff_utc': kickoff.isoformat(),
            'evaluated_at_utc': evaluated, 'cagey_no_loss_probability': market_nl,
            'research_no_loss_probability': research_nl, 'research_model': model, **extra}


class RatingsTest(unittest.TestCase):
    def test_market_rating_prefers_ranking_then_cagey_then_pinnacle(self):
        frame = pd.DataFrame([{'ranking_no_loss_probability': 0.8, 'cagey_no_loss_probability': 0.7,
                               'pinnacle_no_loss_probability': 0.6},
                              {'cagey_no_loss_probability': 0.7, 'pinnacle_no_loss_probability': 0.6},
                              {'pinnacle_no_loss_probability': 0.6}])
        self.assertEqual(list(cr.market_rating(frame)), [0.8, 0.7, 0.6])

    def test_research_rating_falls_back_to_research_p_no_loss(self):
        frame = pd.DataFrame([{'research_no_loss_probability': 0.81, 'research_p_no_loss': 0.7},
                              {'research_p_no_loss': 0.7}])
        self.assertEqual(list(cr.research_rating(frame)), [0.81, 0.7])

    def test_only_graded_asian_handicap_rows_count(self):
        frame = pd.DataFrame([pick(1, 'WON', 0.8), pick(2, 'LOST', 0.8, market='Home win'), pick(3, None, 0.8),
                              pick(4, 'HALF_LOST', 0.8), pick(5, 'REFUNDED', 0.8), pick(6, 'HALF_WON', 0.8)])
        rows = cr.graded_ah(frame)
        self.assertEqual(sorted(rows['fixture_id']), [1, 4, 5, 6])
        self.assertEqual(dict(zip(rows['fixture_id'], rows['_no_loss'])), {1: 1.0, 4: 0.0, 5: 1.0, 6: 1.0})


class FiguresTest(unittest.TestCase):
    def test_ranking(self):
        self.assertEqual(cr.ranking([0.9, 0.8, 0.7, 0.6], [1, 1, 0, 0]), 1.0)
        self.assertEqual(cr.ranking([0.6, 0.7, 0.8, 0.9], [1, 1, 0, 0]), 0.0)
        self.assertEqual(cr.ranking([0.8, 0.8], [1, 0]), 0.5)
        self.assertIsNone(cr.ranking([0.8, 0.7], [1, 1]))

    def test_wilson(self):
        low, high = cr.wilson(8, 10)
        self.assertAlmostEqual(low, 0.4902, places=3)
        self.assertAlmostEqual(high, 0.9433, places=3)
        self.assertEqual(cr.wilson(0, 0), (None, None))

    def test_block_level_gap_and_interval_needs_four_weeks(self):
        rows = [pick(i, 'WON' if i % 4 else 'LOST', 0.75, week=i % 3) for i in range(12)]
        b = cr.block(cr.graded_ah(pd.DataFrame(rows)), '_market')
        self.assertEqual((b['graded'], b['hit_rate']), (12, 0.75))
        self.assertAlmostEqual(b['gap_points'], 0.0)
        self.assertEqual(b['ranking'], 0.5)
        self.assertIsNone(b['ranking_low'])
        rows = [pick(i, 'WON' if i % 2 else 'LOST', 0.9 if i % 2 else 0.7, week=i % 5) for i in range(20)]
        b = cr.block(cr.graded_ah(pd.DataFrame(rows)), '_market')
        self.assertEqual((b['ranking'], b['ranking_low'], b['ranking_high']), (1.0, 1.0, 1.0))

    def test_bands(self):
        rows = cr.graded_ah(pd.DataFrame([pick(1, 'WON', 0.72), pick(2, 'LOST', 0.74), pick(3, 'WON', 0.86)]))
        out = cr.bands(rows, '_market')
        self.assertEqual((out['0.70-0.75']['graded'], out['0.70-0.75']['hit_rate']), (2, 0.5))
        self.assertEqual(out['0.85 and over']['graded'], 1)
        self.assertEqual(out['under 0.70']['graded'], 0)


class ReviewTest(unittest.TestCase):
    def test_combined_keeps_one_row_per_match_and_line_latest_evaluated(self):
        early = pick(1, 'WON', 0.7, evaluated='2026-11-30T08:00:00Z')
        late = pick(1, 'WON', 0.8, evaluated='2026-11-30T09:00:00Z')
        both = cr.combined({'a': pd.DataFrame([late]), 'b': pd.DataFrame([early, pick(2, 'LOST', 0.75)])})
        self.assertEqual(len(both), 2)
        self.assertEqual(both.set_index('fixture_id').loc[1, 'cagey_no_loss_probability'], 0.8)

    def test_review_by_model_and_review_due(self):
        a2 = [pick(i, 'WON', 0.8, 0.8, 'A2', week=i % 4) for i in range(149)]
        lists = {'master': pd.DataFrame(a2[:100]), 'cagey tier': pd.DataFrame(a2[50:]),
                 'research list': pd.DataFrame([pick(500, 'LOST', 0.8, 0.9, 'C6S2')])}
        out = cr.review(lists)
        self.assertEqual(out['a2_graded_offers'], 149)
        self.assertFalse(out['a2_review_due'])
        self.assertIs(out['automatic_production_change'], False)
        ratings = out['lists'][cr.ALL]['ratings']
        self.assertEqual((ratings['research, C6S2']['graded'], ratings['research, other']['graded']), (1, 0))
        self.assertEqual(ratings['market']['graded'], 150)
        lists['research list'] = pd.DataFrame([pick(500, 'LOST', 0.8, 0.9, 'A2')])
        out = cr.review(lists)
        self.assertTrue(out['a2_review_due'])
        text = '\n'.join(cr.lines({cr.KEY: out}))
        self.assertIn('A2 CALIBRATION REVIEW DUE', text)
        json.dumps(out)

    def test_empty_lists_still_write_a_section(self):
        out = cr.review({'master': pd.DataFrame(), 'cagey tier': pd.DataFrame(), 'research list': pd.DataFrame()})
        self.assertEqual(out['a2_graded_offers'], 0)
        text = cr.lines({cr.KEY: out})
        self.assertEqual(text[0], '### No-loss calibration (since 20 Dec 2026; report only)')
        self.assertEqual(cr.lines({}), [])

    def test_nothing_that_decides_imports_it(self):
        """Report only: the weekly review is its only importer."""
        importers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'calibration_review' in names:
                    importers.add(path.name)
        self.assertEqual(importers, {'price_edge_tracking.py'})


if __name__ == '__main__':
    unittest.main()
