"""What a run says about a match it dropped because the league's model does not know a club (Paul, 24 Dec 2026; the season
rehearsal's fault 18), and the kickoff times of the last-resort fixture list (fault 16). Every file here is invented."""
from __future__ import annotations

from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import warnings

import football_value_pipeline_v2_standalone as fv
import line_history
import pipeline_health as ph
import publish_scheduled_forecasts as publisher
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

    def found(self, now=BEFORE, home='Stockport County', away='Watford', unresolved=('home',), kickoff=OPENER, league='Championship'):
        return fv.missing_matches([{'home_team': home, 'away_team': away, 'league': league, 'unresolved': list(unresolved),
                                    'kickoff_utc': kickoff.isoformat()}], self.root, now)

    def said(self, *args, **kwargs):
        """The warning that ends the run red, or the line that does not: never both for one match."""
        found = self.found(*args, **kwargs)
        self.assertEqual(len(found), 2)
        return found.get('missing_match_warning') or found['no_result_note']

    def test_a_new_club_only_needs_its_first_result(self):
        self.assertEqual(self.found(), {
            'no_result_note': 'No forecast yet: Stockport County v Watford (Championship, kickoff 2027-08-07T14:00:00+00:00). '
                              'New to its league, with no result there yet: Stockport County (Championship). Forecast once the '
                              'first result there is in; nothing to do.',
            'matches_without_forecast': [{'league': 'Championship', 'home_team': 'Stockport County', 'away_team': 'Watford',
                                          'kickoff_utc': OPENER.isoformat(), 'only_new_clubs': True,
                                          'new_clubs': {'Stockport County': OPENER.isoformat()}}]})
        # Its second match, before the results file has the first one.
        results = self.root / refresh.CACHE / '2728_E1.csv'
        results.write_text('Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nE1,06/08/2027,Wrexham,Hull,1,0\n')
        second = ('Wrexham', 'Stockport County', ['away'], OPENER + timedelta(days=7))
        self.assertIn('nothing to do', self.said(OPENER + timedelta(days=2), *second))
        # Three days after the first match the file should have it: another reason, so red.
        said = self.found(OPENER + timedelta(days=3), *second)['missing_match_warning']
        self.assertIn('first result in the league overdue: Stockport County)', said)
        self.assertIn('check "Refresh league training data"', said)
        self.assertNotIn('needs a reviewed entry', said)

    def test_after_its_first_result_the_name_needs_an_entry(self):
        results = self.root / refresh.CACHE / '2728_E1.csv'
        results.write_text('Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\nE1,07/08/2027,Stockport,Watford,1,0\n')
        said = self.said(OPENER + timedelta(days=2), 'Wrexham', 'Stockport County', ['away'], OPENER + timedelta(days=7))
        self.assertIn('name not recognised: Stockport County', said)
        self.assertIn('needs a reviewed entry', said)
        self.assertNotIn('nothing to do', said)

    def test_a_club_the_league_knew_needs_an_entry(self):
        """In last season's list, or in an earlier one: it has results there under another spelling."""
        self.assertIn('needs a reviewed entry', self.said(unresolved=['away']))
        self.stored(2023, (OPENER - timedelta(days=1456), 'Stockport County', 'Watford'))
        self.assertIn('needs a reviewed entry', self.said())

    def test_both_in_one_match(self):
        found = self.found(unresolved=['home', 'away'])
        self.assertIn('name not recognised: Watford; no result in the league yet: Stockport County)', found['missing_match_warning'])
        self.assertIn('needs a reviewed entry', found['missing_match_warning'])
        self.assertNotIn('no_result_note', found)
        self.assertFalse(found['matches_without_forecast'][0]['only_new_clubs'])

    def test_a_line_for_one_match_and_a_red_run_for_the_other(self):
        dropped = [{'home_team': home, 'away_team': away, 'league': 'Championship', 'unresolved': [side],
                    'kickoff_utc': (OPENER + timedelta(days=later)).isoformat()}
                   for home, away, side, later in (('Stockport County', 'Watford', 'home', 0), ('Wrexham', 'Stockport County', 'home', 7))]
        found = fv.missing_matches(dropped, self.root, BEFORE)
        self.assertIn('Wrexham v Stockport County', found['missing_match_warning'])
        self.assertNotIn('Stockport County v Watford', found['missing_match_warning'])
        self.assertIn('Stockport County v Watford', found['no_result_note'])
        self.assertNotIn('Wrexham', found['no_result_note'])

    def test_the_line_never_ends_the_run_red(self):
        outcome = {'status': 'NO_FIXTURES', 'message': 'No fixtures', **self.found()}
        written, out = [], io.StringIO()
        with mock.patch.object(publisher.odds_api_usage, 'write_step_summary', written.append), redirect_stdout(out):
            record = publisher.usage_record(outcome, 0)
            publisher.report(outcome, record)
        self.assertIn(outcome['no_result_note'], written[0])
        self.assertNotIn('##', written[0].split(outcome['no_result_note'])[0])
        self.assertNotIn('::warning', out.getvalue())
        self.assertEqual(record['matches_without_forecast'], outcome['matches_without_forecast'])
        self.assertFalse(publisher.missing_match_alert(outcome, self.root / 'out'))
        self.assertTrue(publisher.missing_match_alert(self.found(unresolved=['away']), self.root / 'out'))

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


class ReviewTests(unittest.TestCase):
    """The daily review, the morning after: the same match, judged as things stood at its kickoff."""
    FIRST = ('Stockport County', 'Watford', OPENER)

    def dropped(self, home, away, kickoff, first=OPENER, club='Stockport County', only=True):
        return {'league': 'Championship', 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff.isoformat(),
                'new_clubs': {club: first.isoformat()}, 'only_new_clubs': only}

    def review(self, match, *runs, forecast=()):
        """missed_matches after a board match; each run is (when, the matches it recorded as dropped)."""
        home, away, kickoff = match
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'football_output_v2'
            key = lambda h, a: line_history.fixture_key('Championship', h, a, line_history.iso(kickoff))
            seen = kickoff - timedelta(hours=2)
            path = line_history.snapshot_path(root / 'line_history', seen)
            path.parent.mkdir(parents=True)
            path.write_bytes(line_history.gzip_csv([
                {'fixture_key': key(h, a), 'league_key': 'Championship', 'home_team': h, 'away_team': a, 'market': '1X2',
                 'kickoff_utc': line_history.iso(kickoff), 'provider_event_id': h, 'status': line_history.QUOTED, 'home': 2.0,
                 'draw': 3.4, 'away': 3.9, 'fetched_at_utc': line_history.iso(seen)}
                for h, a in ((home, away), ('Eastham', 'Westbury'))], line_history.COLUMNS))
            (root / 'performance').mkdir()
            (root / 'performance/prediction_grades.csv').write_text('\n'.join(['fixture_key', key('Eastham', 'Westbury')]) + '\n')
            (root / 'odds_api_usage').mkdir()
            (root / 'odds_api_usage/usage_log.jsonl').write_text(''.join(json.dumps(
                {'recorded_at_utc': when.isoformat(), 'workflow': 'scheduled-forecasts', 'outcome': outcome,
                 **({'matches_without_forecast': matches} if matches else {})}) + '\n' for when, outcome, matches in runs))
            return ph.missed_matches(root, kickoff + timedelta(hours=16))

    def emailed(self, got):
        self.assertEqual((got['status'], got['alert'], 'no_result_yet' in got), (ph.MISSED, True, False), got['message'])

    def test_the_same_match_is_a_line_and_no_email(self):
        """Also when it was the only match of the run, which publishes nothing."""
        for outcome in ('FORECASTS_PRODUCED', 'NO_FIXTURES'):
            got = self.review(self.FIRST, (OPENER - timedelta(hours=8), outcome, [self.dropped(*self.FIRST)]))
            self.assertEqual((got['status'], got['alert'], got['events'], got['missed']), ('OK', False, [], []))
            self.assertEqual(ph.alerts({'missed_matches': got}), [])
            self.assertEqual(got['message'], (
                "0 of 2 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff. Not "
                'counted, nothing to do: a club was new to its league, with no result there yet at kickoff: Stockport County v '
                'Watford (Championship, 07 Aug 14:00 UTC; new: Stockport County).'))

    def test_a_club_is_judged_at_that_kickoff(self):
        second = ('Wrexham', 'Stockport County', OPENER + timedelta(days=3))
        morning = second[2] - timedelta(hours=9)
        said = [self.dropped(*second)]
        # The run that morning still had no result of the club, whatever the results file says by now.
        self.assertFalse(self.review(second, (morning, 'FORECASTS_PRODUCED', said))['alert'])
        # The last run that listed it was days before: its first result may have come in since, so a run was missing.
        self.emailed(self.review(second, (second[2] - timedelta(days=2), 'FORECASTS_PRODUCED', said)))
        self.emailed(self.review(second, (morning - timedelta(hours=1), 'FORECASTS_PRODUCED', said), (morning, 'FORECASTS_PRODUCED', [])))
        # Its first match: no result could exist, however old the run is.
        early = (OPENER - timedelta(days=2), 'FORECASTS_PRODUCED', [self.dropped(*self.FIRST)])
        self.assertFalse(self.review(self.FIRST, early)['alert'])

    def test_every_other_reason_is_still_emailed(self):
        run = OPENER - timedelta(hours=8)
        self.emailed(self.review(self.FIRST))                                                       # no run at all
        self.emailed(self.review(self.FIRST, (run, 'FORECASTS_PRODUCED', [])))                      # not listed by the run
        self.emailed(self.review(self.FIRST, (run, 'FORECASTS_PRODUCED', [self.dropped(*self.FIRST, only=False)])))  # a name too
        self.emailed(self.review(self.FIRST, (OPENER + timedelta(hours=1), 'FORECASTS_PRODUCED', [self.dropped(*self.FIRST)])))  # after kickoff
        self.emailed(self.review(self.FIRST, (run, 'FAILED', [self.dropped(*self.FIRST)])))          # a run that failed
        other = self.dropped('Wrexham', 'Hull', OPENER, club='Wrexham')
        self.emailed(self.review(self.FIRST, (run, 'FORECASTS_PRODUCED', [other])))                 # another match
        # An older run said new club, the last one a name that is not recognised.
        self.emailed(self.review(self.FIRST, (run - timedelta(days=1), 'FORECASTS_PRODUCED', [self.dropped(*self.FIRST)]),
                                 (run, 'FORECASTS_PRODUCED', [self.dropped(*self.FIRST, only=False)])))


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
