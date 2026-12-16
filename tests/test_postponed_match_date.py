"""A postponed match that football-data.co.uk publishes under its original date (Rayo Vallecano v Athletic Club,
dated 10 Oct 2026, played 9 Dec 2026). Synthetic fixtures only: no archived run, no real result file."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from bbs_data import Store, normal_match
from bbs_integration import build_dataset, combined_training_history, training_provenance, write_dataset

NOW = datetime(2026, 12, 10, 9, tzinfo=timezone.utc)
ORIGINAL, PLAYED = '2026-10-10', '2026-12-09'


def primary(day=ORIGINAL, score=(0, 5)):
    """The primary history: the postponed match and one ordinary later match of the home side."""
    def row(date, away, goals):
        return {'league': 'EPL', 'Date': date, 'HomeTeam': 'Man United', 'AwayTeam': away, 'FTHG': goals[0],
                'FTAG': goals[1], 'Season': '2627', 'B365H': 2.7}
    return [row(day, 'Arsenal', score), row('2026-12-05', 'Chelsea', (2, 1))]


def provider(mid='m1', day=PLAYED, score=(0, 5), status='finished'):
    return {'id': mid, 'sport': 'football', 'league': 'Premier League', 'kickoff_utc': day + 'T19:00:00Z',
            'status': status, 'home': {'id': 'h1', 'name': 'Manchester United'}, 'away': {'id': 'a1', 'name': 'Arsenal'},
            'score': {'home': score[0], 'away': score[1]} if score else None}


class PostponedMatchDateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name) / '.football_cache'
        self.store = Store(self.cache / 'bbs/state')
        self.addCleanup(self.store.close)

    def load(self, *matches, rows=None, now=NOW, observed=NOW - timedelta(hours=11), export=None):
        for item in matches:
            value = normal_match(item, 'EPL', observed.isoformat(), {})
            value['requested_season'] = 2026
            self.store.put('match', 'EPL', item['id'], observed.isoformat(), value)
        rows = rows or primary()
        self.dataset = build_dataset(self.store, export or rows, NOW.isoformat())
        self.dataset['report']['collection'] = {'status': 'complete'}
        write_dataset(self.dataset, self.cache / 'bbs/combined')
        frame = pd.DataFrame(rows)
        frame['Date'] = pd.to_datetime(frame['Date'])
        return combined_training_history(frame, self.cache, 'EPL', now, 3)

    def dates(self, history):
        return [(d.date().isoformat(), a) for d, a in zip(history['Date'], history['AwayTeam'])]

    def test_the_row_moves_to_the_day_it_was_played_and_is_counted_once(self):
        history = self.load(provider())
        self.assertEqual(self.dates(history), [('2026-12-05', 'Chelsea'), (PLAYED, 'Arsenal')])
        row = history.iloc[1]
        self.assertEqual((row['FTHG'], row['FTAG'], row['B365H'], row['Season']), (0, 5, 2.7, '2627'))
        self.assertEqual((row['primary_date'], row['integration_status']), (ORIGINAL, 'played_later'))
        self.assertEqual(training_provenance(history)['bbs_dates_corrected'], 1)
        # The export keeps the primary date and the disagreement stays reported.
        self.assertIn(ORIGINAL, {r['Date'] for r in self.dataset['matches']})
        self.assertEqual([i['type'] for i in self.dataset['report']['issues']], ['kickoff_date_conflict'])
        again = combined_training_history(history, self.cache, 'EPL', NOW, 3)
        self.assertEqual(self.dates(again), self.dates(history))

    def test_it_does_nothing_once_the_primary_date_is_right(self):
        history = self.load(provider(), rows=primary(PLAYED), export=primary())
        self.assertEqual(self.dates(history), [('2026-12-05', 'Chelsea'), (PLAYED, 'Arsenal')])
        self.assertNotIn('bbs_dates_corrected', training_provenance(history))

    def test_every_other_date_disagreement_is_left_alone(self):
        cases = {'another score': [provider(score=(1, 5))],
                 'not played yet': [provider(status='scheduled', score=None)],
                 'an earlier date': [provider(day='2026-10-09')],
                 # A play-off repeats the regular-season pairing: two finished matches, so neither is the other.
                 'play-off rematch': [provider(), provider('m2', ORIGINAL)],
                 'original entry still listed': [provider(), provider('m2', ORIGINAL, None, 'postponed')]}
        for label, matches in cases.items():
            with self.subTest(label):
                self.setUp()
                history = self.load(*matches)
                self.assertEqual(self.dates(history), [(ORIGINAL, 'Arsenal'), ('2026-12-05', 'Chelsea')])
                self.assertNotIn('bbs_dates_corrected', training_provenance(history))

    def test_a_revised_primary_score_is_a_conflict_not_a_move(self):
        history = self.load(provider(), rows=primary(score=(0, 4)), export=primary())
        self.assertEqual(self.dates(history)[0], (ORIGINAL, 'Arsenal'))
        self.assertEqual(history.iloc[0]['integration_status'], 'conflict')

    def test_nothing_moves_before_the_result_was_observed(self):
        observed = NOW - timedelta(hours=1)
        history = self.load(provider(), observed=observed, now=NOW)
        self.assertEqual(self.dates(history)[1], (PLAYED, 'Arsenal'))
        frame = pd.DataFrame(primary())
        frame['Date'] = pd.to_datetime(frame['Date'])
        earlier = combined_training_history(frame, self.cache, 'EPL', observed - timedelta(hours=1), 3)
        self.assertEqual(self.dates(earlier)[0], (ORIGINAL, 'Arsenal'))


if __name__ == '__main__':
    unittest.main()
