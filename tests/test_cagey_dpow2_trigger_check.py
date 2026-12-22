"""scripts/cagey_dpow2_trigger_check.py scores the trigger as the live check does, and its committed evidence says what
docs/plan.md records."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

import evaluation_harness as eh
from scripts import cagey_dpow2_trigger_check as check

EVIDENCE = Path(__file__).resolve().parents[1] / 'evaluation' / 'cagey_dpow2_trigger'


def season(weeks, per_day, shift, seed):
    """Synthetic matches: three match days a week, one D_pow2 minus D difference each."""
    rng, rows = np.random.default_rng(seed), []
    for week in range(weeks):
        for day in range(3):
            date = str((pd.Timestamp('2025-08-04') + pd.Timedelta(days=7 * week + 2 * day)).date())
            rows += [{'week': f'w{week:02d}', 'date': date, 'gap': shift + rng.normal(0, .02)} for _ in range(per_day)]
    return pd.DataFrame(rows)


def live_lower_end(frame):
    """The lower end the live check would use (evaluation_harness.paired) on these matches."""
    scores = pd.concat([frame.assign(candidate=name, log_loss=frame.gap * (name == 'D_pow2'), group='Asian handicap',
                                     fixture_key=frame.index.astype(str)) for name in ('D_pow2', 'D')])
    return eh.paired(scores, 'D_pow2', 'D')['interval_95'][0]


class TriggerCheckTest(unittest.TestCase):
    def test_the_lower_end_is_the_live_one(self):
        frame = season(6, 12, .001, 3)
        days = check.week_days(frame, 'gap')
        got = check.lower_end(np.array([[s[-1] for s, _ in days]]), np.array([[float(c[-1]) for _, c in days]]))[0]
        self.assertAlmostEqual(got, live_lower_end(frame), places=12)

    def test_the_trigger_is_rechecked_every_match_day_and_the_review_looks_once(self):
        seen = set()
        for seed in range(12):
            frame = season(14, 15, .001, seed)
            sequence = check.week_days(frame, 'gap')
            looks = [frame[frame.date <= day] for day in sorted(frame.date.unique())]
            trigger = any(live_lower_end(part) > 0 for part in looks if len(part) >= 150 and part.week.nunique() >= 3)
            first = next(part for part in looks if len(part) >= 600 and part.week.nunique() >= 12)
            review = live_lower_end(first) > 0
            self.assertEqual((bool(check.fired_within([sequence])[0]), bool(check.reviewed([sequence])[0])),
                             (trigger, review))
            seen.add((trigger, review))
        self.assertIn((True, False), seen)  # the case the change is for: fired on some day, not at the review

    def test_the_evidence_reads_no_locked_match_and_supports_the_change(self):
        frame = pd.read_csv(EVIDENCE / 'matches.csv.gz')
        self.assertEqual((len(frame), set(frame.phase)), (9451, {'development', 'validation'}))
        self.assertLess(frame.date.max(), '2026-01-16')
        results = json.loads((EVIDENCE / 'results.json').read_text(encoding='utf-8'))
        self.assertTrue(results['verdict']['supported'] and all(results['verdict']['checks'].values()))
        self.assertEqual('\n'.join(check.report(results)) + '\n', (EVIDENCE / 'report.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
