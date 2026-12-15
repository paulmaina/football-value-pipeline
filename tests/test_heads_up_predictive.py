"""The Heads-up predictive study (scripts/heads_up_predictive.py): its estimator, flag coding and result guard."""
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import heads_up_predictive as study  # noqa: E402


class FirthTest(unittest.TestCase):
    def test_two_groups_match_the_half_added_table(self):
        """With one yes/no column Firth's estimate is the log odds ratio after adding 0.5 to every cell, also when a
        group never loses."""
        for a, b, c, d in ((9, 0, 60, 28), (7, 3, 46, 24)):
            y = np.repeat([1., 0., 1., 0.], [a, b, c, d])
            flag = np.repeat([1., 1., 0., 0.], [a, b, c, d])
            beta, low, high, _ = study.interval(np.column_stack([np.ones(len(y)), flag]), y, 1)
            self.assertAlmostEqual(beta[1], math.log((a + .5) * (d + .5) / ((b + .5) * (c + .5))), places=6)
            self.assertLess(low, beta[1])
            self.assertGreater(high, beta[1])

    def test_power_needs_four_times_the_picks_for_half_the_effect_or_more(self):
        p = np.tile([.65, .75, .85, .8], 30)
        found = study.power(p, np.resize([-1., 0., 1., 0., 0.], len(p)))
        need = found['picks_needed']
        self.assertGreater(need['5'], 3.5 * need['10'])
        self.assertLess(found['detectable_points_at_300'], found['detectable_points'])


class FlagTest(unittest.TestCase):
    def test_directions(self):
        flags = pd.DataFrame({
            'heads_up': ['RED FLAG · x', 'MIXED · x', 'GREEN · x', 'No flags'],
            'heads_up_against': ['rest; congestion', 'congestion', None, None],
            'heads_up_for': [None, 'rest', 'price', None],
            'heads_up_unavailable': [None, None, 'fixtures: fetch failed', None],
            'heads_up_home_position': [1, 1, np.nan, 1], 'heads_up_away_position': [2, 2, 2, 2],
            'heads_up_price_move_points': [0., np.nan, 3., 0.]})
        got = study.directions(flags, pd.DataFrame({'gap_points': [0., np.nan, 1., 1.]}))
        self.assertEqual(got['rest / congestion'].fillna(9).tolist(), [-1, 0, 9, 0])
        self.assertEqual(got['price movement'].fillna(9).tolist(), [0, 9, 1, 0])
        self.assertEqual(got['table stakes'].fillna(9).tolist(), [0, 0, 9, 0])
        self.assertEqual(got['research gap'].fillna(9).tolist(), [0, 9, 0, 0])
        self.assertTrue(got['absences'].isna().all())
        self.assertEqual(got['verdict'].tolist(), [-1, 0, 1, 0])


class GuardTest(unittest.TestCase):
    def test_no_result_from_2_december_is_loaded(self):
        before = study.graded('master_shortlist_picks.csv', True)
        self.assertTrue((pd.to_datetime(before.kickoff_utc, utc=True) < study.END).all())
        self.assertFalse(set(study.OUTCOMES) & set(study.graded('master_shortlist_picks.csv', False)))

    def test_committed_picks_and_results_agree(self):
        picks = pd.read_csv(study.OUT / 'picks.csv')
        results = json.loads((study.OUT / 'results.json').read_text(encoding='utf-8'))
        self.assertTrue((pd.to_datetime(picks.kickoff_utc, utc=True) < study.END).all())
        primary = picks.loc[picks['sample'].eq('primary')]
        self.assertEqual(len(primary), results['all_picks']['picks'])
        for name, entry in results['primary'].items():
            self.assertEqual((int(primary[name].eq(-1).sum()), int(primary[name].eq(1).sum())),
                             (entry['against'], entry['for']))


if __name__ == '__main__':
    unittest.main()
