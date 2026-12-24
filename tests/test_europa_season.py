"""The Europa League loader takes the season from the date (Paul, 24 Dec 2026): a new one begins on 1 July. Fixture Download's
address for it is added by hand and never guessed. While it is missing the refresh job says so, and is red only from three
days after the season's first match.

Every match, address and fixture list here is invented, and no request is made.
"""
from __future__ import annotations

import contextlib
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import warnings

import europa_training as europa
import pipeline_health
import refresh_training_data as job

START = datetime(2027, 9, 15, 16, 45, tzinfo=timezone.utc)      # the first match of 2027/28
JULY, JUNE = datetime(2027, 7, 1, 4, 20, tzinfo=timezone.utc), datetime(2027, 6, 30, 20, 20, tzinfo=timezone.utc)
ADDRESS = 'https://fixtures.test/europa-2027.csv'
HISTORY = [{'date': f'2024-09-{day:02d}', 'home': f'h{day}', 'away': f'a{day}', 'regulation': [1, 0], 'season': 2024}
           for day in range(1, 31)]
LAST = [{'date': f'2027-02-{day:02d}', 'home': f'h{day}', 'away': f'a{day}', 'regulation': [0, 0], 'season': 2026,
         'source': 'Cornerflick + Fixture Download'} for day in range(1, 21)]


class SeasonTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name)
        self.cache = self.repo / '.football_cache'
        self.sources, self.snapshot = self.cache / 'europa' / 'sources', self.cache / 'europa' / 'training.json'
        self.sources.mkdir(parents=True)
        self.lists = self.repo / job.FOTMOB_LISTS
        self.lists.mkdir(parents=True)
        self.first_match(START)
        self.stored(JUNE)
        self.asked = []
        history = patch.object(europa, 'reconcile', side_effect=lambda *a, **k: ([dict(r) for r in HISTORY], {}))
        history.start()
        self.addCleanup(history.stop)

    def first_match(self, kickoff, season='2027-2028'):
        (self.lists / f'league_UEL_{season}.json').write_text(json.dumps({'fixture_list': [
            {'kickoff_utc': f'{kickoff:%Y-%m-%dT%H:%M:%SZ}', 'postponed': False, 'cancelled': False}]}))

    def stored(self, verified, matches=HISTORY + LAST):
        self.snapshot.write_text(json.dumps({'schema_version': 1, 'score_basis': 'REGULATION_90_MINUTES',
                                             'verified_at_utc': verified.isoformat(), 'matches': matches}))
        self.before = self.snapshot.read_bytes()

    def with_address(self):
        return patch.dict(europa.FIXTURE_DOWNLOAD, {2027: ADDRESS})

    def session(self, corner=(), fixtures=()):
        """What the two sites answer: (kickoff, home, away, score or None), and 2027/28's list."""
        case = self

        class Session:
            def get(self, url, timeout):
                case.asked.append(url)
                if 'cornerflick' in url:
                    rows = [{'round': label, 'status': 'finished' if score else 'scheduled', 'kickoff_at': kickoff.isoformat(),
                             'home_team': home, 'away_team': away, 'home_score': score and score[0],
                             'away_score': score and score[1]} for label, kickoff, home, away, score in corner]
                    body = json.dumps({'competition': {'slug': 'europa-league'}, 'meta': {'match_count': len(rows)}, 'matches': rows})
                elif url == ADDRESS:
                    body = 'Match Number,Round Number,Date,Location,Home Team,Away Team,Result\n' + ''.join(
                        f"{i},1,{kickoff:%d/%m/%Y %H:%M},Ground,{home},{away},{'%d - %d' % score if score else ''}\n"
                        for i, (kickoff, home, away, score) in enumerate(fixtures, 1))
                else:
                    body = 'a finished season'
                return type('Response', (), {'content': body.encode(), 'raise_for_status': lambda self: None})()
        return Session()

    def run_job(self, clock):
        """(whether the run is red, the run page, the log) of the refresh job, for the Europa League only."""
        page, log = self.repo / 'page.md', io.StringIO()
        page.unlink(missing_ok=True)
        with patch.object(job, 'datetime', type('Clock', (datetime,), {'now': classmethod(lambda cls, tz=None: clock)})), \
                patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(page), 'GITHUB_ACTIONS': 'true'}), \
                patch.object(europa.requests, 'Session', side_effect=AssertionError('a request was made')), \
                contextlib.redirect_stdout(log):
            try:
                job.main(['--repo', str(self.repo), '--method', 'europa-reconciled'])
                red = False
            except ValueError:
                red = True
        return red, page.read_text(encoding='utf-8'), log.getvalue()

    # The address is missing ------------------------------------------------------------------------------------------

    def test_until_three_days_after_the_first_match_the_run_says_so_and_stays_green(self):
        for clock in (JULY, START - timedelta(minutes=1), START + timedelta(days=3, minutes=-1)):
            red, page, log = self.run_job(clock)
            self.assertFalse(red, clock)
            for words in ('Europa League 2027/28: the address of its results at Fixture Download is not set',
                          'add its address to FIXTURE_DOWNLOAD in europa_training.py',
                          "on 15 Sep 2027 (FotMob's stored fixture list)", 'Until 18 Sep 2027 at 16:45 UTC this is normal'):
                self.assertIn(words, page)
                self.assertIn(words, log)
            self.assertNotIn('::error', log)
        self.assertEqual(self.snapshot.read_bytes(), self.before)

    def test_from_three_days_after_the_first_match_the_run_is_red(self):
        for clock in (START + timedelta(days=3), START + timedelta(days=30)):
            red, page, log = self.run_job(clock)
            self.assertTrue(red, clock)
            self.assertIn('Its first match was on 15 Sep 2027', page)
            self.assertNotIn('this is normal', page)
            self.assertIn('::error title=Europa League season not read::Europa League 2027/28', log)
        self.assertEqual(self.snapshot.read_bytes(), self.before)

    def test_without_a_list_the_first_match_is_last_season_s_a_year_on(self):
        (self.lists / 'league_UEL_2027-2028.json').unlink()
        self.first_match(START - timedelta(days=364), '2026-2027')
        self.assertIn("on 15 Sep 2027 (last season's first match, a year on)", self.run_job(JULY)[1])
        (self.lists / 'league_UEL_2026-2027.json').unlink()
        red, page, _ = self.run_job(JULY)
        self.assertTrue(red)
        self.assertIn('Nothing stored says when the season starts', page)

    def test_no_address_is_guessed_and_none_is_asked(self):
        self.assertEqual(sorted(europa.FIXTURE_DOWNLOAD), [2022, 2023, 2024, 2025, 2026])
        session = self.session()
        with self.assertRaises(europa.AddressMissing):
            europa.refresh(self.cache, JULY, session=session)
        self.assertEqual((self.asked, list(self.sources.iterdir())), ([], []))

    def test_forecasts_use_the_finished_season_until_the_new_one_starts(self):
        """Nothing is played in between, so it is complete: no warning, however long ago it was checked."""
        with warnings.catch_warnings():
            warnings.simplefilter('error')
            for clock in (JULY + timedelta(days=5), START - timedelta(hours=1)):
                history = europa.load(self.cache, clock)
                self.assertEqual((len(history), history.attrs['training_refresh_warning']), (50, None))
                self.assertEqual(history.attrs['training_cache_status'], 'VERIFIED_CACHED_HISTORY')
        with self.assertWarnsRegex(RuntimeWarning, 'Europa League 2027/28: the address'):
            history = europa.load(self.cache, START + timedelta(days=9))
        self.assertEqual(len(history), 50)
        leagues, status = europa.forecast_availability(['EPL', 'UEL'], self.cache, START + timedelta(days=11))
        self.assertEqual(leagues, ['EPL'])
        self.assertIn('Europa League 2027/28: the address', status['excluded_leagues']['UEL']['reason'])
        # A snapshot from before the last season's final is not complete.
        self.stored(datetime(2027, 5, 3, tzinfo=timezone.utc))
        with self.assertRaises(europa.AddressMissing):
            europa.load(self.cache, JULY)

    def test_the_daily_review_does_not_call_it_stale_before_the_season(self):
        raw = self.repo / 'football_output_v2' / 'raw'
        raw.mkdir(parents=True)
        (raw / 'UEL_diagnostics.json').write_text(json.dumps({'training_end': '2027-05-19', 'training_matches': 50}))
        state = lambda clock: pipeline_health.current_health(raw.parent, clock)['training']['UEL']['current_source_health']['status']
        self.assertEqual(state(JUNE + timedelta(hours=1)), 'VERIFIED_WITHIN_24_HOURS')
        self.assertEqual(state(JULY + timedelta(days=20)), 'COMPLETE_UNTIL_THE_NEW_SEASON')
        self.assertEqual(state(START), 'STALE')

    # The address is there --------------------------------------------------------------------------------------------

    def test_before_the_season_the_finished_one_stays_as_it_was(self):
        """1 July: Fixture Download has the new list without a result, and Cornerflick still lists last season."""
        old = [('League Stage - 1', datetime(2026, 9, 16, 19, tzinfo=timezone.utc), f'h{i}', f'a{i}', (0, 0)) for i in range(40)]
        qualifying = [(None, datetime(2027, 7, 8, 18, tzinfo=timezone.utc), 'Club Q', 'Club R', (1, 0))]
        for corner, clock in ((old, JULY), (qualifying, JULY + timedelta(days=30)), ([], START)):
            with self.with_address():
                payload = europa.refresh(self.cache, clock, session=self.session(corner, [(START, 'Leverkusen', 'Celje', None)]))
            self.assertEqual(payload['matches'], HISTORY + LAST)
            self.assertEqual((payload['current_audit']['season'], payload['current_audit']['left_out']), (2027, []))
            self.assertEqual(payload['evidence']['kept_from_the_last_snapshot'], {'2026': 20})
            self.assertEqual(json.loads(self.snapshot.read_text())['verified_at_utc'], clock.isoformat())
        self.assertEqual(set(self.asked[-2:]), {ADDRESS, payload['sources']['cornerflick.json']})  # finished seasons aren't asked again
        self.assertEqual(payload['sources']['fixture-2027.csv'], ADDRESS)

    def test_the_new_season_s_results_are_read_trained_on_and_graded(self):
        clock = START + timedelta(days=1)
        corner = [('League Stage - 1', START, 'Leverkusen', 'Celje', (2, 0)),
                  ('League Stage - 1', clock + timedelta(hours=2), 'Roma', 'Lyon', None)]
        fixtures = [(START, 'Leverkusen', 'Celje', (2, 0)), (clock + timedelta(hours=2), 'Roma', 'Lyon', None)]
        with self.with_address(), patch.object(europa.requests, 'Session', return_value=self.session(corner, fixtures)):
            result, = europa.results(self.cache, clock)
            history = europa.load(self.cache, clock)
        self.assertEqual((result['kickoff_utc'], result['home_goals'], result['away_goals']), (START.isoformat(), 2, 0))
        self.assertEqual(sorted(set(history.Season)), ['2024', '2026', '2027'])
        self.assertEqual(len(history), 51)
        coming = europa.fixtures(self.cache, clock, 2)
        self.assertEqual(list(coming.kickoff_utc), [(clock + timedelta(hours=2)).isoformat()])

    def test_no_result_at_all_is_a_fault_from_three_days_after_the_first_match(self):
        """Fixture Download's own date is used: the season's first match on its list."""
        fixtures = [(START, 'Leverkusen', 'Celje', None)]
        with self.with_address():
            europa.refresh(self.cache, START + timedelta(days=2), session=self.session([], fixtures))
            kept = self.snapshot.read_bytes()
            with self.assertRaisesRegex(ValueError, 'prior snapshot retained'):
                europa.refresh(self.cache, START + timedelta(days=3), session=self.session([], fixtures))
        self.assertEqual(self.snapshot.read_bytes(), kept)

    def test_a_snapshot_without_the_finished_season_is_not_replaced(self):
        self.stored(JUNE, HISTORY)
        with self.with_address(), self.assertRaisesRegex(ValueError, 'no Europa League match of 2026/27; prior snapshot retained'):
            europa.refresh(self.cache, JULY, session=self.session())
        self.snapshot.unlink()
        with self.with_address(), self.assertRaisesRegex(ValueError, 'no Europa League match of 2026/27'):
            europa.refresh(self.cache, JULY, session=self.session())
        self.assertEqual(self.asked, [])

    def test_the_season_changes_on_1_july(self):
        self.assertEqual([europa.season_of(day) for day in (JUNE, JULY)], [2026, 2027])
        self.assertEqual(europa.fotmob_folder(2027).as_posix(), 'fotmob_collector/data/normalized/fotmob/UEL/2027-2028')


if __name__ == '__main__':
    unittest.main()
