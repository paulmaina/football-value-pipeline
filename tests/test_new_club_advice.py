"""What a run says about a match it dropped because the league's model does not know a club (Paul, 24 Dec 2026; the season
rehearsal's fault 18), and the kickoff times of the last-resort fixture list (fault 16). Every file here is invented."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
import warnings

import football_value_pipeline_v2_standalone as fv
import refresh_training_data as refresh

OPENER = datetime(2027, 8, 7, 14, tzinfo=timezone.utc)
BEFORE = OPENER - timedelta(hours=32)


class AdviceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.lists = self.root / refresh.FOTMOB_LISTS
        self.lists.mkdir(parents=True)
        (self.root / refresh.CACHE).mkdir()
        self.stored(2026, (OPENER - timedelta(days=364), 'Watford', 'Wrexham'))
        self.stored(2027, (OPENER, 'Stockport County', 'Watford'), (OPENER + timedelta(days=7), 'Wrexham', 'Stockport County'))

    def stored(self, year, *matches):
        (self.lists / f'league_Championship_{year}-{year + 1}.json').write_text(json.dumps({'fixture_list': [
            {'kickoff_utc': f'{when:%Y-%m-%dT%H:%M:%SZ}', 'home_team': home, 'away_team': away} for when, home, away in matches]}))

    def said(self, now=BEFORE, home='Stockport County', away='Watford', unresolved=('home',), kickoff=OPENER, league='Championship'):
        return fv.missing_match_warning([{'home_team': home, 'away_team': away, 'league': league, 'unresolved': list(unresolved),
                                          'kickoff_utc': kickoff.isoformat()}], self.root, now)

    def test_a_new_club_only_needs_its_first_result(self):
        self.assertEqual(self.said(), (
            'MATCH WITHOUT A FORECAST: Stockport County v Watford (Championship, kickoff 2027-08-07T14:00:00+00:00; no result in '
            'the league yet: Stockport County). The other forecasts are published. New to its league, and forecast once the '
            'first result there is in: Stockport County (Championship). Nothing to do.'))
        # Its second match, before the results file has the first one.
        results = self.root / refresh.CACHE / '2728_E1.csv'
        results.write_text('Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nE1,06/08/2027,Wrexham,Hull,1,0\n')
        self.assertIn('Nothing to do', self.said(OPENER + timedelta(days=2), 'Wrexham', 'Stockport County', ['away'],
                                                 OPENER + timedelta(days=7)))

    def test_after_its_first_result_the_name_needs_an_entry(self):
        results = self.root / refresh.CACHE / '2728_E1.csv'
        results.write_text('Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nE1,07/08/2027,Stockport,Watford,1,0\n')
        said = self.said(OPENER + timedelta(days=2), 'Wrexham', 'Stockport County', ['away'], OPENER + timedelta(days=7))
        self.assertIn('name not recognised: Stockport County', said)
        self.assertIn('needs a reviewed entry', said)
        self.assertNotIn('Nothing to do', said)

    def test_a_club_the_league_knew_needs_an_entry(self):
        """In last season's list, or in an earlier one: it has results there under another spelling."""
        self.assertIn('needs a reviewed entry', self.said(unresolved=['away']))
        self.stored(2023, (OPENER - timedelta(days=1456), 'Stockport County', 'Watford'))
        self.assertIn('needs a reviewed entry', self.said())

    def test_both_in_one_match(self):
        said = self.said(unresolved=['home', 'away'])
        self.assertIn('name not recognised: Watford; no result in the league yet: Stockport County)', said)
        self.assertIn('needs a reviewed entry', said)
        self.assertIn('Stockport County (Championship). Nothing to do.', said)

    def test_without_proof_the_name_is_unknown(self):
        cases = [lambda: self.said(home='Hatters', away='Hornets'),                         # no such match in the list
                 lambda: self.said(kickoff=OPENER + timedelta(days=3)),                    # not on that day
                 lambda: self.said(league='UEFA Champions League'),                        # no domestic league
                 lambda: self.said(kickoff=OPENER + timedelta(days=400))]                  # no list of that season
        for case in cases:
            self.assertIn('needs a reviewed entry', case())
        (self.lists / 'league_Championship_2026-2027.json').write_text('broken')
        self.assertIn('needs a reviewed entry', self.said())
        (self.lists / 'league_Championship_2026-2027.json').unlink()
        self.assertIn('needs a reviewed entry', self.said())


class LastResortFixtureTests(unittest.TestCase):
    def fixtures(self, text, now):
        with tempfile.TemporaryDirectory() as tmp:
            source = fv.FootballDataUK(tmp)
            source.http.get_bytes = lambda *args, **kwargs: text.encode()
            return source.fixtures(fv.LEAGUES['EPL'], 3, now)

    def test_uk_time_becomes_utc_in_summer_and_in_winter(self):
        head = 'Div,Date,Time,HomeTeam,AwayTeam\n'
        for day, now, expected in (('17/04/2027', datetime(2027, 4, 16, 6, tzinfo=timezone.utc), '2027-04-17T14:00:00+00:00'),
                                   ('16/01/2027', datetime(2027, 1, 15, 6, tzinfo=timezone.utc), '2027-01-16T15:00:00+00:00')):
            found = self.fixtures(f'{head}E0,{day},15:00,Northtown,Southport\nSP1,{day},21:00,Este,Oeste\n', now)
            self.assertEqual(list(found.kickoff_utc), [expected])

    def test_a_match_without_a_time_is_left_out_and_the_others_stay(self):
        now = datetime(2027, 1, 15, 6, tzinfo=timezone.utc)
        text = 'Div,Date,Time,HomeTeam,AwayTeam\nE0,16/01/2027,,Eastham,Westbury\nE0,16/01/2027,15:00,Northtown,Southport\n'
        with self.assertWarnsRegex(RuntimeWarning, 'no kickoff time for Eastham v Westbury: left out'):
            found = self.fixtures(text, now)
        self.assertEqual(list(found.HomeTeam), ['Northtown'])
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            self.assertTrue(self.fixtures('Div,Date,HomeTeam,AwayTeam\nE0,16/01/2027,Northtown,Southport\n', now).empty)


if __name__ == '__main__':
    unittest.main()
