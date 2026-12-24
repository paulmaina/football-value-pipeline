"""Süper Lig results from the FotMob collector's stored matches when the Football-Data.co.uk T1 CSV is late (Paul,
20 Dec 2026; docs/plan.md Decisions, "Süper Lig results from FotMob when the CSV is late"): finished, full-time,
not cancelled, both FotMob team IDs mapped, the archived kickoff's UTC date; evidence retained and replayed; the CSV's
record replaces a FotMob one and a FotMob record never replaces the CSV's.

Fixtures only: no test reads the latest live run."""
from offline_test_case import OfflineQuotePolicyTestCase
from datetime import datetime, timedelta, timezone
import gzip
import json
from pathlib import Path
import tempfile
from unittest.mock import Mock

import requests

import turkey_results as tr
import performance_tracking as pt
from test_performance_tracking import fixture

CLOCK = datetime(2026, 10, 26, 21, tzinfo=timezone.utc)
KICK = datetime(2026, 10, 24, 17, tzinfo=timezone.utc)
HEADER = b'Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HTHG,HTAG,HTR,HS,AS\n'
CSV = HEADER + b'T1,24/10/2026,18:00,Buyuksehyr,Fenerbahce,2,1,H,1,0,H,14,9\n'
EMPTY_CSV = HEADER + b'T1,01/09/2026,18:00,Galatasaray,Konyaspor,1,0,H,0,0,D,11,6\n'


def forecast():
    return {**fixture(KICK), 'league': 'Super Lig', 'home_team': 'Basaksehir', 'away_team': 'Fenerbahce'}


def match(fixture_id=5904704, score='1 - 1', finished=True, cancelled=False, status='Full-Time',
          kickoff='2026-10-24T17:00:00.000Z', home='1933', away='8695'):
    return {'fixture_id': fixture_id,
            'kickoff_and_status': {'finished': finished, 'cancelled': cancelled, 'status_text': status,
                                   'score_str': score, 'kickoff_utc': kickoff},
            'teams': {'home': {'team_id': home, 'name': 'Başakşehir'}, 'away': {'team_id': away, 'name': 'Fenerbahçe'}}}


def session(content=CSV):
    response = Mock(content=content)
    response.raise_for_status.return_value = None
    return Mock(get=Mock(return_value=response))


class FotMobFallbackTests(OfflineQuotePolicyTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)/'football_output_v2'
        self.data = Path(self.temp.name)/tr.FOTMOB_DATA/'2026-2027'

    def store(self, *matches):
        self.data.mkdir(parents=True, exist_ok=True)
        for m in matches:
            (self.data/f"{m['fixture_id']}.json.gz").write_bytes(gzip.compress(json.dumps(m).encode('utf-8')))

    def test_evidence_needs_a_finished_full_time_mapped_match(self):
        names = tr._fotmob_names()
        evidence = tr.fotmob_evidence(match(), names)
        self.assertEqual((evidence['home_team'], evidence['away_team'], evidence['home_goals'], evidence['away_goals']),
                         ('Buyuksehyr', 'Fenerbahce', 1, 1))
        for changed in (match(finished=False), match(cancelled=True), match(cancelled=None),
                        match(status='After extra time'), match(score=None), match(score='1-x'),
                        match(home='999999'), match(away='1933'), match(kickoff='soon')):
            self.assertIsNone(tr.fotmob_evidence(changed, names))

    def test_results_for_wanted_dates_with_retained_evidence(self):
        self.store(match(), match(fixture_id=1, kickoff='2026-10-25T17:00:00.000Z'),
                   match(fixture_id=2, kickoff='2026-10-24T20:00:00.000Z', home='8695', away='1933', finished=False))
        (self.data/'broken.json.gz').write_bytes(b'not gzip')
        records = tr.fotmob_results(self.root, [KICK], CLOCK)
        self.assertEqual(len(records), 1)
        record = records[0]
        self.assertTrue(tr.verified(record))
        self.assertTrue(pt.verified_result_source(record))
        self.assertEqual(record['source_url'], 'https://www.fotmob.com/match/5904704')
        tr.validate_evidence(self.root, record, CLOCK)
        found, state = pt.fixture_match(forecast(), records)
        self.assertEqual((state, found['home_goals']), ('VERIFIED_FINISHED', 1))
        self.assertEqual(tr.fotmob_results(self.root, [KICK], CLOCK, known={record['match_id']}), [])
        self.assertEqual(tr.fotmob_results(self.root, [KICK], KICK + timedelta(hours=1)), [])
        self.assertEqual(tr.fotmob_results(self.root, [datetime(2025, 10, 24, tzinfo=timezone.utc)], CLOCK), [])
        with self.assertRaisesRegex(ValueError, 'differs from source'):
            tr.validate_evidence(self.root, {**record, 'home_goals': 3}, CLOCK)
        self.assertFalse(tr.verified({**record, 'source_url': 'https://example.com/match/1'}))
        path = tr.fotmob_evidence_path(self.root, 2026, record['source_sha256'])
        path.write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            tr.validate_evidence(self.root, record, CLOCK)
        path.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            tr.validate_evidence(self.root, record, CLOCK)

    def test_an_awarded_match_is_graded_from_neither_source(self):
        """The CSV's awarded row is no result (turkey_results.played), and FotMob does not call it full time."""
        awarded = EMPTY_CSV + b'T1,24/10/2026,18:00,Buyuksehyr,Fenerbahce,0,3,A,,,,,\n'
        self.store(match(score='0 - 3', status='Awarded win'))
        records, errors = pt.collect_results([forecast()], root=self.root, token='', clock=CLOCK, session=session(awarded))
        self.assertEqual(([r['home_team'] for r in records], errors), (['Galatasaray'], {}))
        self.assertEqual(pt.fixture_match(forecast(), records), (None, 'UNVERIFIED_FIXTURE_OR_RESULT'))

    def test_collector_uses_fotmob_until_the_csv_lists_the_match(self):
        self.store(match())
        mine = lambda records: [r for r in records if r['home_team'] == 'Buyuksehyr']
        records, errors = pt.collect_results([forecast()], root=self.root, token='', clock=CLOCK,
                                             session=session(EMPTY_CSV))
        self.assertEqual(errors, {})
        self.assertEqual([(r['source'], r['home_goals']) for r in mine(records)], [(tr.FOTMOB_SOURCE, 1)])
        records, errors = pt.collect_results([forecast()], root=self.root, token='', clock=CLOCK + timedelta(hours=1),
                                             session=session(CSV))
        self.assertEqual([(r['source'], r['home_goals']) for r in mine(records)], [(tr.SOURCE, 2)])
        self.assertIn('revised_at_utc', mine(records)[0])
        records, errors = pt.collect_results([forecast()], root=self.root, token='', clock=CLOCK + timedelta(hours=2),
                                             session=session(EMPTY_CSV))
        self.assertEqual([r['source'] for r in mine(records)], [tr.SOURCE])

    def test_fotmob_still_grades_when_the_csv_download_fails(self):
        self.store(match())
        client = session()
        client.get.side_effect = requests.ConnectionError('offline')
        records, errors = pt.collect_results([forecast()], root=self.root, token='', clock=CLOCK, session=client)
        self.assertIn('SuperLig', errors)
        self.assertEqual([r['source'] for r in records], [tr.FOTMOB_SOURCE])
