"""Picks still ungraded 48 hours after kickoff in the weekly price-edge report (Paul, 20 Dec 2026), report only.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import ast
import json
import unittest
from pathlib import Path

import pandas as pd

import ungraded_review as ur

REPO = Path(__file__).resolve().parents[1]
CLOCK = pd.Timestamp('2026-12-20T19:00:00Z')


def pick(home, kickoff, status=None, league='Super Lig', market='Asian Handicap Home +0.50'):
    return {'league': league, 'home_team': home, 'away_team': 'Away', 'kickoff_utc': kickoff, 'market': market,
            'result_status': status}


class UngradedReviewTest(unittest.TestCase):
    def test_lists_matches_past_48_hours_without_a_result_once(self):
        master = pd.DataFrame([pick('A', '2026-12-18T17:00:00+00:00'), pick('B', '2026-12-18T17:00:00+00:00', 'WON'),
                               pick('C', '2026-12-19T20:00:00+00:00')])
        tier = pd.DataFrame([pick('A', '2026-12-18T17:00:00+00:00', market='Asian Handicap Home +1.00'),
                             pick('D', '2026-10-25T15:00:00+00:00', league='Primeira Liga')])
        info = ur.review({'master': master, 'cagey tier': tier, 'research list': pd.DataFrame()}, CLOCK)
        self.assertEqual(info['count'], 2)
        self.assertEqual(info['picks'], 3)
        first, second = info['matches']
        self.assertEqual((first['home_team'], first['leaving_window']), ('D', True))
        self.assertEqual((second['home_team'], second['lists'], second['picks']), ('A', ['master', 'cagey tier'], 2))
        alert = ur.alert({ur.KEY: info})
        self.assertIn(ur.ALERT, alert[0])
        self.assertIn('never be graded', alert[0])
        text = '\n'.join(ur.lines({ur.KEY: info}))
        self.assertIn('A v Away', text)
        self.assertIn('(leaving soon)', text)
        json.dumps(info)

    def test_nothing_ungraded(self):
        info = ur.review({'master': pd.DataFrame([pick('A', '2026-12-18T17:00:00Z', 'LOST')])},
                         CLOCK.tz_localize(None))
        self.assertEqual((info['count'], ur.alert({ur.KEY: info})), (0, []))
        self.assertIn('None.', ur.lines({ur.KEY: info}))
        self.assertEqual(ur.lines({}), [])

    def test_nothing_that_decides_imports_it(self):
        importers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'ungraded_review' in names:
                    importers.add(path.name)
        self.assertEqual(importers, {'price_edge_tracking.py'})


if __name__ == '__main__':
    unittest.main()
