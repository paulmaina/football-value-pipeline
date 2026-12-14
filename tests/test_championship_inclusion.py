"""Championship included (Paul, 14 Dec 2026; a direct release): the weekly Championship line (championship_review.py)
and the replay of the archived runs since 14 Dec 2026, which recorded the Championship as excluded and must replay
exactly under their own settings now that the config includes it.

The review tests use fixtures only. The replay test names its runs by snapshot id (tests/pinned_runs.py) and is @slow;
it asserts byte identity on Linux, where the archived files were written, and the same values (floats to 1e-7, line
endings aside) elsewhere: a Windows replay differs in the last digits of some fitted floats.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import championship_review as cr
import pinned_runs
from slow import slow

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))

# Archived runs from 14 Dec 2026, each recording excluded_leagues ["Championship"] (scripts/championship_inclusion_check.py).
EXCLUDED_RUNS = ('1cae94bc4999b384',)


def picks(league, statuses, profits, predicted, column):
    return pd.DataFrame({'league': league, 'result_status': statuses, 'unit_profit': profits, column: predicted})


class ReviewTest(unittest.TestCase):
    def config(self, folder, threshold=50):
        path = Path(folder) / 'championship_config.json'
        path.write_text(json.dumps({'league': 'Championship', 'review': {'review_after_master_picks': threshold}}),
                        encoding='utf-8')
        return path

    def test_committed_threshold_is_fifty(self):
        self.assertEqual(cr.settings()['review_after_master_picks'], 50)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'championship_config.json'
            path.write_text(json.dumps({'league': 'Championship', 'review': {}}), encoding='utf-8')
            with self.assertRaises(ValueError):
                cr.settings(path)

    def test_figures_split_the_championship_from_every_other_league(self):
        master = pd.concat([
            picks('Championship', ['WON', 'LOST', 'REFUNDED', 'HALF_LOST'], [0.8, -1, 0, -0.5], [0.8, 0.7, 0.75, 0.75],
                  'ranking_no_loss_probability'),
            picks('Premier League', ['WON', 'HALF_WON'], [0.5, 0.25], [0.7, 0.9], 'ranking_no_loss_probability'),
            picks('Championship', [None], [None], [0.8], 'ranking_no_loss_probability')])  # not graded yet
        research = picks('Championship', ['WON'], [0.6], [0.7], 'p_no_loss').assign(research_no_loss_probability=0.9)
        with tempfile.TemporaryDirectory() as folder:
            out = cr.review({'cagey tier': pd.DataFrame(), 'research list': research, 'master': master},
                            self.config(folder))
        c = out['lists']['master']['championship']
        self.assertEqual(c['graded'], 4)
        self.assertAlmostEqual(c['no_loss_rate'], 0.5)  # won and refunded; half lost is a loss
        self.assertAlmostEqual(c['predicted_no_loss'], 0.75)
        self.assertAlmostEqual(c['gap_points'], -25.0)
        self.assertAlmostEqual(c['return_per_bet'], (0.8 - 1 + 0 - 0.5) / 4)
        other = out['lists']['master']['other_leagues']
        self.assertEqual((other['graded'], other['no_loss_rate']), (2, 1.0))
        # The research list is judged by its research no-loss where recorded.
        self.assertAlmostEqual(out['lists']['research list']['championship']['predicted_no_loss'], 0.9)
        self.assertEqual(out['lists']['cagey tier']['championship']['graded'], 0)
        self.assertFalse(out['due'])

    def test_review_due_after_the_threshold_and_reported_at_the_top(self):
        master = picks('Championship', ['WON'] * 3, [0.5] * 3, [0.8] * 3, 'ranking_no_loss_probability')
        with tempfile.TemporaryDirectory() as folder:
            due = cr.review({'master': master}, self.config(folder, threshold=3))
            not_due = cr.review({'master': master}, self.config(folder, threshold=4))
        self.assertTrue(due['due'])
        self.assertFalse(not_due['due'])
        self.assertEqual(cr.alert({'championship_review': due})[0][:len(cr.REVIEW_DUE) + 4],
                         f'> **{cr.REVIEW_DUE}')
        self.assertEqual(cr.alert({'championship_review': not_due}), [])
        text = '\n'.join(cr.lines({'championship_review': due}))
        self.assertIn('| master | Championship | 3 | 100.0% | 80.0% | +20.0 | +0.500 |', text)
        self.assertIn(cr.REVIEW_DUE, text)
        self.assertEqual(cr.lines({}), [])

    def test_weekly_report_carries_the_line_and_the_alert(self):
        import price_edge_tracking as pet
        master = picks('Championship', ['WON'] * 3, [0.5] * 3, [0.8] * 3, 'ranking_no_loss_probability')
        with tempfile.TemporaryDirectory() as folder:
            info = cr.review({'master': master}, self.config(folder, threshold=3))
        # A real weekly summary, frozen (13 Dec 2026), as tests/test_closing_coverage.py reads it.
        frozen = Path(__file__).with_name('fixtures') / 'price_edge_summary_2026-12-13.json'
        summary = json.loads(frozen.read_text(encoding='utf-8'))
        self.assertNotIn('## Championship', pet.report(summary))  # earlier summaries render as before
        text = pet.report({**summary, 'championship_review': info})
        self.assertIn('## Championship (included since 14 Dec 2026; report only)', text)
        self.assertLess(text.index(cr.REVIEW_DUE), text.index('## Championship'))


@slow
class ExcludedRunsReplayTest(unittest.TestCase):
    """The runs that recorded the Championship as excluded replay under their own settings with today's config."""

    def test_pinned_runs_replay_exactly(self):
        """The release changes no byte of their replay (rebuilt under the config before and after it, on the same
        machine), and the replay matches the archived files up to floating-point noise: the fits are not bit-stable
        across machines (a CI Linux runner and the forecast runner differ near the 9th digit)."""
        import championship_inclusion_check as check
        for name in EXCLUDED_RUNS:
            folder = pinned_runs.snapshot(name, *check.FILES.values())
            summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
            self.assertEqual(summary.get('excluded_leagues'), ['Championship'], name)
            after = check.rebuilt_files(folder, summary, 'included')
            before = check.rebuilt_files(folder, summary, 'excluded')
            self.assertEqual(after['excluded_leagues'], ['Championship'], name)
            for label, file in check.FILES.items():
                self.assertIsNotNone(after[label], f'{name} {label}')
                self.assertEqual(after[label], before[label], f'{name} {label}: the release changed the replay')
                self.assertTrue(check.same_values((folder / file).read_bytes(), after[label]), f'{name} {label}')

    def test_a_relabelled_fixture_follows_the_same_rules(self):
        """Stand-in for a Championship fixture: the run's best-ranked domestic master pick's league renamed
        "Championship" gives the same decisions, lists and master under today's settings, and leaves every list under
        the settings before the release."""
        import championship_inclusion_check as check
        import price_edge_cagey_shortlist as v28
        folder = pinned_runs.snapshot(EXCLUDED_RUNS[0], *check.FILES.values())
        summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
        predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
        today = {**v28.load_settings(), 'shortlist_lookahead_hours': summary['shortlist_lookahead_hours']}
        result = check.same_rules(predictions, summary, today)
        self.assertIsNotNone(result['league'])
        for name, v in result['lists'].items():
            self.assertTrue(v['same_as_under_its_own_league'], name)
            self.assertGreater(v['championship_rows_today'], 0, name)
            self.assertEqual(v['championship_rows_before_release'], 0, name)
        self.assertGreater(result['master_picks']['today'], 0)
        self.assertEqual(result['master_picks']['before_release'], 0)
        self.assertEqual(result['before_release_summary']['excluded_leagues'], ['Championship'])

if __name__ == '__main__':
    unittest.main()
