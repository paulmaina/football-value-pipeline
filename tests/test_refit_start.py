"""Which leagues a research refit may leave out of a new season (Paul, 24 Dec 2026): only one that has not played its first
match. A league that has started and has no results file still stops the refit.

Only the starting rule is run: no fit is built here. Every file and fixture list is invented, except in the last test, which
reads the first match days of the stored lists.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import pandas as pd

import evaluation_harness as eh
import historical_benchmark as hb
import league_registry
import model_activity as ma
import refresh_training_data as refresh
from tests.test_model_activity import script

REPO = Path(__file__).resolve().parents[1]
LEAGUES = json.loads(eh.CONFIG.read_text(encoding='utf-8'))['leagues']
OTHERS = [league for league in LEAGUES if league != 'Bundesliga']
AUGUST = datetime(2027, 8, 24, 17, 5, tzinfo=timezone.utc)      # the refit of the window from 23 August
GERMANY = datetime(2027, 8, 27, 18, 30, tzinfo=timezone.utc)
CHECKED, SUMMER = '2027-08-24T16:20:00+00:00', '2027-06-30T20:20:00+00:00'


class StartingRuleTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.cache, self.lists = self.root / '.football_cache', self.root / refresh.FOTMOB_LISTS
        (self.cache / 'europa').mkdir(parents=True)
        self.lists.mkdir(parents=True)
        self.c6, self.ce3n = script('build_research_c6_fits'), script('build_research_ce3n_fits')

    def files(self, *new, checked=CHECKED):
        """Last season's file for every league, last checked in June, and a new one for `new`."""
        entries = [(f'2627_{hb.CODES[league]}.csv', SUMMER) for league in LEAGUES]
        entries += [(f'2728_{hb.CODES[league]}.csv', checked) for league in new]
        for name, _ in entries:
            (self.cache / name).write_text('')
        self.status = self.root / 'status.json'
        self.status.write_text(json.dumps({'files': [{'path': f'.football_cache/{name}', 'checked_at_utc': stamp}
                                                     for name, stamp in entries]}))

    def first_match(self, league, kickoff, season='2027-2028'):
        (self.lists / f'league_{league}_{season}.json').write_text(json.dumps({'fixture_list': [
            {'kickoff_utc': f'{kickoff:%Y-%m-%dT%H:%M:%SZ}', 'postponed': False, 'cancelled': False}]}))

    def rule(self, clock):
        """(cfg as the refit would build with, the leagues that have not started, results known through)."""
        cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
        waiting = self.c6.set_seasons(self.cache, cfg, clock)
        return cfg, waiting, self.c6.results_known_through(cfg, self.status, clock)

    def seasons_read(self, cfg, league):
        """The seasons each script asks its results loader for, for one league; the loader itself is not run."""
        found = []

        def loader(cache, wanted, given, **kwargs):
            found.append((wanted, given['seasons'][-1]))
            raise InterruptedError
        with mock.patch.object(hb, 'load_history', loader):
            for read in (lambda: self.c6.league_rows(league, self.cache, cfg),
                         lambda: self.ce3n.identities(self.cache, {**cfg, 'leagues': [league]}, [], True)):
                with self.assertRaises(InterruptedError):
                    read()
        with mock.patch.object(self.ce3n, 'ProcessPoolExecutor') as pool:
            pool.return_value.__enter__.return_value.map = lambda job, jobs: found.extend(
                (name, given['seasons'][-1]) for name, _, given, *_ in jobs) or []
            self.ce3n.strengths(self.cache, cfg, {league: {'2027-08-23': {'A'}}}, True)
        self.assertEqual({name for name, _ in found}, {league})
        self.assertEqual(len(found), 3)
        return {season for _, season in found}

    def test_a_league_that_has_not_started_is_left_out_and_the_refit_is_not_late(self):
        self.files(*OTHERS)
        self.first_match('Bundesliga', GERMANY)
        cfg, waiting, known = self.rule(AUGUST)
        self.assertEqual(waiting, {'Bundesliga': "first match 27 Aug 2027 (FotMob's stored fixture list)"})
        self.assertEqual((cfg['seasons'][-2:], cfg['not_started']), (['2627', '2728'], {'Bundesliga': '2728'}))
        self.assertEqual(known, pd.Timestamp('2027-08-24 16:20'))  # Germany's June check doesn't hold it back
        self.c6.require_settled(pd.Timestamp('2027-08-23'), known, 'C6', 'training cache for every league')
        self.assertEqual(self.seasons_read(cfg, 'Bundesliga'), {'2627'})
        self.assertEqual(self.seasons_read(cfg, 'EPL'), {'2728'})
        self.assertEqual(self.c6.waiting_lines(waiting), [
            "- Not started yet, so on earlier seasons only: Bundesliga, first match 27 Aug 2027 (FotMob's stored fixture list)"])

    def test_a_league_that_has_started_without_a_file_stops_it(self):
        self.files(*OTHERS)
        self.first_match('Bundesliga', GERMANY)
        self.assertTrue(self.rule(GERMANY - timedelta(minutes=1))[1])
        for clock in (GERMANY, GERMANY + timedelta(days=1), GERMANY + timedelta(days=40)):
            with self.assertRaisesRegex(ValueError, 'No 2728 results file for Bundesliga, and nothing stored shows'):
                self.rule(clock)
        # And a league beside it that has not started doesn't change that.
        (self.cache / f"2728_{hb.CODES['SerieA']}.csv").unlink()
        self.first_match('SerieA', GERMANY + timedelta(days=9))
        with self.assertRaisesRegex(ValueError, 'No 2728 results file for Bundesliga, and'):
            self.rule(GERMANY)

    def test_a_started_league_s_late_check_still_holds_it_back(self):
        self.files(*OTHERS, checked='2027-08-23T04:17:00+00:00')
        self.first_match('Bundesliga', GERMANY)
        _, _, known = self.rule(AUGUST)
        with mock.patch.object(self.c6, 'write_summary'), self.assertRaisesRegex(ValueError, 'checked 12 hours after 2027-08-23'):
            self.c6.require_settled(pd.Timestamp('2027-08-23'), known, 'C6', 'training cache for every league')

    def test_without_a_list_a_league_is_left_out_only_well_before_last_season_s_first_match_a_year_on(self):
        self.files(*OTHERS)
        with self.assertRaisesRegex(ValueError, 'Bundesliga'):  # nothing stored says when it starts
            self.rule(AUGUST)
        self.first_match('Bundesliga', datetime(2026, 8, 28, 18, 30, tzinfo=timezone.utc), '2026-2027')
        with self.assertRaisesRegex(ValueError, 'Bundesliga'):  # expected on 27 August, and it may be earlier
            self.rule(AUGUST)
        waiting = self.rule(datetime(2027, 8, 6, 17, 5, tzinfo=timezone.utc))[1]
        self.assertEqual(waiting, {'Bundesliga': 'first match 27 Aug 2027 (last season\'s first match, a year on)'})

    def test_before_any_league_has_started_the_refit_uses_last_season(self):
        """12 July: the last files are from 30 June, and nothing has been played since."""
        self.files()
        for league in LEAGUES:
            self.first_match(league, GERMANY)
        clock = datetime(2027, 7, 12, 17, 5, tzinfo=timezone.utc)
        cfg, waiting, known = self.rule(clock)
        self.assertEqual((cfg['seasons'][-1], sorted(waiting)), ('2627', sorted(LEAGUES)))
        self.assertEqual(known, pd.Timestamp('2027-07-12 17:05'))
        self.assertEqual(self.seasons_read(cfg, 'EPL'), {'2627'})
        # A league without its last-season file in the status still stops it.
        self.status.write_text(json.dumps({'files': []}))
        with self.assertRaisesRegex(ValueError, 'No training refresh status for EPL 2627'):
            self.rule(clock)

    def test_with_every_file_there_nothing_changes(self):
        self.files(*LEAGUES)
        cfg, waiting, known = self.rule(GERMANY + timedelta(days=9))
        self.assertEqual((cfg['seasons'][-1], waiting, 'not_started' in cfg), ('2728', {}, False))
        self.assertEqual(known, pd.Timestamp('2027-08-24 16:20'))
        self.assertIs(self.c6.league_cfg(cfg, 'EPL'), cfg)
        # And in a season the harness settings name, a missing file still stops the loader itself.
        before = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
        after = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
        self.assertEqual(self.c6.set_seasons(self.root / 'empty', after, datetime(2026, 12, 24, tzinfo=timezone.utc)), {})
        self.assertEqual(after, before)
        with self.assertRaises(FileNotFoundError):
            hb.load_history(self.root / 'empty', 'EPL', {**after, 'test_end_exclusive': '2100-01-01'})

    def test_a_european_competition_waits_only_once_it_has_started(self):
        """The Champions League's file and the Europa snapshot were last checked at the end of last season."""
        status = self.root / 'ucl.json'
        status.write_text(json.dumps({'checked_at_utc': SUMMER, 'overdue_unfinished_match_ids': []}))
        (self.cache / 'europa' / 'training.json').write_text(json.dumps({'verified_at_utc': CHECKED}))
        self.first_match('UCL', datetime(2027, 9, 14, 16, 45, tzinfo=timezone.utc))
        self.first_match('UEL', datetime(2027, 9, 22, 16, 45, tzinfo=timezone.utc))
        known = lambda clock: self.ce3n.european_known_through(self.cache, status, clock)
        self.assertEqual(known(AUGUST), pd.Timestamp('2027-08-24 17:05'))
        self.assertEqual(sorted(self.ce3n.european_not_started(self.cache, AUGUST)), ['UCL', 'UEL'])
        september = datetime(2027, 9, 20, 17, 5, tzinfo=timezone.utc)
        self.assertEqual(sorted(self.ce3n.european_not_started(self.cache, september)), ['UEL'])
        self.assertEqual(known(september), pd.Timestamp('2027-06-30 20:20'))  # the Champions League has started
        status.write_text(json.dumps({'checked_at_utc': '2027-09-20T16:27:00+00:00', 'overdue_unfinished_match_ids': []}))
        self.assertEqual(known(september), pd.Timestamp('2027-09-20 16:27'))
        self.assertEqual(known(datetime(2027, 9, 23, 17, 5, tzinfo=timezone.utc)), pd.Timestamp('2027-08-24 16:20'))

    def test_a_stopped_refit_is_red_logged_and_leaves_the_committed_fit(self):
        """Both scripts, 28 August: Germany has started and has no file. Nothing is built."""
        import research_ce3n
        import research_low_score_sharpen
        self.files(*OTHERS)
        self.first_match('Bundesliga', GERMANY)
        fits, log = self.root / 'fits.json', self.root / 'log.jsonl'
        committed = json.dumps({'windows': [{'origin': '2027-08-09'}]})
        fits.write_text(committed)
        environment = {k: v for k, v in os.environ.items() if k != 'GITHUB_STEP_SUMMARY'}
        for builder, name in ((self.c6, 'C6'), (self.ce3n, 'CE3n')):
            log.unlink(missing_ok=True)
            with mock.patch.dict(os.environ, environment, clear=True), \
                    mock.patch.object(research_low_score_sharpen, 'FITS', fits), \
                    mock.patch.object(research_ce3n, 'FITS', fits), \
                    mock.patch.object(ma, 'commit_events', side_effect=lambda repo, events, message: bool(ma.append(log, events))), \
                    mock.patch.object(builder, 'build', side_effect=AssertionError('built')), \
                    self.assertRaisesRegex(ValueError, 'No 2728 results file for Bundesliga'):
                builder.main(['--scheduled', '--publish', '--today', '2027-08-28', '--cache', str(self.cache)])
            item, = ma.read(log)
            self.assertEqual((item['key'], item['data']['outcome']), (f'refit:{name}', ma.FAILED))
            self.assertEqual(fits.read_text(), committed)

    def test_the_run_s_time(self):
        self.assertEqual(self.c6.run_clock('2027-06-30'), datetime(2027, 6, 30, 23, 59, 59, tzinfo=timezone.utc))
        self.assertLess(abs(datetime.now(timezone.utc) - self.c6.run_clock()), timedelta(minutes=5))

    def test_no_league_has_begun_as_early_as_the_estimate_s_margin(self):
        """The stored lists of 2023/24 to 2026/27, all eleven competitions."""
        seen = 0
        for league in league_registry.keys():
            for year in (2024, 2025, 2026):
                (start, source), (before, _) = (refresh.first_match(REPO, league, y) for y in (year, year - 1))
                self.assertEqual(source, refresh.STORED_LIST)
                self.assertLess(before + refresh.A_YEAR - start, timedelta(days=8), (league, year))
                seen += 1
        self.assertEqual(seen, 33)
        self.assertGreaterEqual(self.c6.ESTIMATE_MARGIN, 2 * timedelta(days=8))


if __name__ == '__main__':
    unittest.main()
