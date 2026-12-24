"""The European knockout rounds through the whole path, on invented matches: both result loaders, grading, and the
two-weekly CE3n refit (its 22 Feb and 8 Mar 2027 windows). No request is made and no real 2026/27 result is read.

Fixture Download and Cornerflick give the final score, extra time included, so the Europa rows need FotMob's stored
record of the same match for the score after 90 minutes. That reading is also checked against every reviewed
extra-time match of the completed Europa seasons (which no holdout covers)."""
import contextlib
import gzip
import importlib.util
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

from offline_test_case import OfflineQuotePolicyTestCase
import europa_training as europa
import european_candidates as ec
import european_results as er
import performance_tracking as pt
from pipeline_health import current_health
import refresh_training_data as job
import ucl_training as ucl
from scripts.europa_research import audit_cornerflick, fotmob_matches, identity, ninety_minutes

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.football_cache'
FOTMOB = ROOT / europa.FOTMOB_DATA
RESOLVE = europa.resolver()
IDS = {RESOLVE(v['pipeline_name']): k for k, v in json.loads(
    (ROOT / 'fotmob_collector/fotmob_team_aliases.json').read_text(encoding='utf-8'))['leagues']['UEL'].items()}
MARCH = datetime(2027, 3, 8, 16, tzinfo=timezone.utc)

# (round at Fixture Download, kick-off, home, away, final score, score after 90 minutes, how it ended)
UEL = [
    ('1', '2026-09-24T19:00', 'Roma', 'Lyon', (2, 1), (2, 1), 'Full-Time'),
    ('1', '2026-09-24T19:00', 'Freiburg', 'Lille', (0, 0), (0, 0), 'Full-Time'),
    ('8', '2027-01-28T20:00', 'Porto', 'Real Betis', (1, 1), (1, 1), 'Full-Time'),
    ('8', '2027-01-28T20:00', 'Aston Villa', 'Feyenoord', (3, 0), (3, 0), 'Full-Time'),
    ('Play-off Game 1', '2027-02-18T20:00', 'Lyon', 'Roma', (1, 0), (1, 0), 'Full-Time'),
    ('Play-off Game 1', '2027-02-18T20:00', 'Lille', 'Freiburg', (2, 2), (2, 2), 'Full-Time'),
    ('Play-off Game 1', '2027-02-18T20:00', 'Porto', 'Aston Villa', (0, 1), (0, 1), 'Full-Time'),
    ('Play-off Game 2', '2027-02-25T20:00', 'Roma', 'Lyon', (2, 1), (1, 0), 'Pen 4 - 2'),
    ('Play-off Game 2', '2027-02-25T20:00', 'Freiburg', 'Lille', (3, 2), (1, 1), 'After extra time'),
    ('Play-off Game 2', '2027-02-25T20:00', 'Aston Villa', 'Porto', (2, 0), (2, 0), 'Full-Time'),
    ('Final', '2027-05-26T19:00', 'Roma', 'Freiburg', (2, 1), (1, 1), 'After extra time'),
]
FIRST_LEG, PENALTIES, EXTRA_TIME, ORDINARY, FINAL = UEL[4], UEL[7], UEL[8], UEL[9], UEL[10]


def when(row):
    return datetime.fromisoformat(row[1]).replace(tzinfo=timezone.utc)


def ident(row):
    return when(row).date().isoformat(), RESOLVE(row[2]), RESOLVE(row[3])


def fotmob_record(row):
    """The stored FotMob match: its goals up to minute 90, then those of extra time."""
    goals = [(m, home) for side, home in ((0, True), (1, False))
             for m in [30 + i for i in range(row[5][side])] + [105 + i for i in range(row[4][side] - row[5][side])]]
    events = [{'type': 'Goal', 'time': m, 'isHome': home, 'isPenaltyShootoutEvent': None} for m, home in goals]
    if row[6].startswith('Pen'):
        events += [{'type': 'Goal', 'time': 120, 'isHome': True, 'isPenaltyShootoutEvent': True}] * 4
    return {'kickoff_and_status': {'finished': True, 'cancelled': False, 'kickoff_utc': row[1] + ':00.000Z',
                                   'score_str': '%d - %d' % row[4], 'status_text': row[6]},
            'teams': {side: {'team_id': IDS[RESOLVE(name)]} for side, name in (('home', row[2]), ('away', row[3]))},
            'additional_match_data': {'events': {'events': events}}}


def corner_row(row):
    # Cornerflick labels the league phase only; its qualifying rounds come without a round name.
    return {'round': f'League Stage - {row[0]}' if row[0].isdigit() else None, 'status': 'finished',
            'kickoff_at': when(row).isoformat(), 'home_team': row[2], 'away_team': row[3],
            'home_score': row[4][0], 'away_score': row[4][1]}


class EuropaSeason:
    """An invented 2026/27 Europa season as the three sources would hold it at `now`, under a temporary repository."""

    def __init__(self, root, now=MARCH, rows=UEL):
        self.root, self.now = Path(root), now
        self.cache = self.root / '.football_cache'
        self.sources = self.cache / 'europa' / 'sources'
        self.sources.mkdir(parents=True, exist_ok=True)
        self.played = [r for r in rows if when(r) < now]
        self.corner = [corner_row(r) for r in self.played]
        self.corner.append({'round': None, 'status': 'finished', 'kickoff_at': '2026-08-06T18:00:00+00:00',
                            'home_team': 'Qualifier A', 'away_team': 'Qualifier B', 'home_score': 1, 'away_score': 1})
        self.fixtures = [(r[0], when(r).strftime('%d/%m/%Y %H:%M'), r[2], r[3],
                          '%d - %d' % r[4] if when(r) < now else '') for r in rows]
        self.fixtures.append(('R16 Game 1', '11/03/2027 20:00', 'To be announced', 'To be announced', ''))
        self.stored = {ident(r): fotmob_record(r) for r in self.played if not r[0].isdigit()}

    def write(self):
        payload = {'competition': {'slug': 'europa-league'}, 'matches': self.corner,
                   'meta': {'match_count': len(self.corner), 'last_updated_at': self.now.isoformat()}}
        (self.sources / 'cornerflick.json').write_text(json.dumps(payload), encoding='utf-8')
        lines = ['Match Number,Round Number,Date,Location,Home Team,Away Team,Result']
        lines += [f'{i},{r},{d},Ground,{h},{a},{s}' for i, (r, d, h, a, s) in enumerate(self.fixtures, 1)]
        (self.sources / 'fixture-2026.csv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        folder = self.root / europa.fotmob_folder(2026)
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob('*.json.gz'):
            old.unlink()
        for i, match in enumerate(self.stored.values()):
            (folder / f'{i}.json.gz').write_bytes(gzip.compress(json.dumps(match).encode()))
        return self

    def audit(self):
        self.write()
        return audit_cornerflick(self.sources, RESOLVE, self.now, self.root / europa.fotmob_folder(2026))

    def with_history(self):
        """The completed seasons' files, which the refresh reconciles again on every run."""
        for path in (CACHE / 'europa' / 'sources').iterdir():
            if path.name not in ('cornerflick.json', 'fixture-2026.csv'):
                shutil.copyfile(path, self.sources / path.name)
        return self.write()

    def session(self):
        """A download that returns the invented files, and refuses anything else."""
        season = self

        class Session:
            def get(self, url, timeout):
                name = {'https://fixturedownload.com/download/europa-league-2026-UTC.csv': 'fixture-2026.csv',
                        'https://cornerflick.com/football/leagues/europa-league/results/season.json': 'cornerflick.json'}[url]
                return type('Response', (), {'content': (season.sources / name).read_bytes(),
                                             'raise_for_status': lambda self: None})()
        return Session()


def ucl_match(number, kickoff, home, away, status='FINISHED', stage='LEAGUE_STAGE', score=(1, 0), regular=None):
    full = {'home': score[0], 'away': score[1]} if status == 'FINISHED' else {'home': None, 'away': None}
    out = {'id': number, 'utcDate': kickoff, 'status': status, 'stage': stage, 'season': {'startDate': '2026-09-08'},
           'homeTeam': {'id': None, 'name': home}, 'awayTeam': {'id': None, 'name': away},
           'score': {'duration': 'REGULAR', 'fullTime': full}}
    if regular:
        out['score'].update(duration='EXTRA_TIME', regularTime={'home': regular[0], 'away': regular[1]})
    return out


UCL_CLUBS = ['Arsenal FC', 'FC Barcelona', 'Juventus FC', 'Lille OSC', 'FC Bayern München', 'Liverpool FC']


def ucl_season(now=MARCH):
    """An invented 2026/27 Champions League season: league phase, play-offs (one after extra time), then the round of
    16 before its draw, in the three ways a provider can leave the teams out."""
    rows = []
    for k in range(5):
        for h in range(6):
            day = datetime(2026, 9, 15, 19, tzinfo=timezone.utc) + timedelta(days=21 * k)
            rows.append(ucl_match(len(rows) + 1, day.isoformat(), UCL_CLUBS[h], UCL_CLUBS[(h + 1 + k) % 6],
                                  score=((h + k) % 3, h % 2)))
    for kickoff, home, away, score, regular in (('2027-02-16T20:00:00Z', 'Arsenal FC', 'Juventus FC', (1, 1), None),
                                                ('2027-02-23T20:00:00Z', 'Juventus FC', 'Arsenal FC', (3, 2), (2, 2))):
        done = ucl.utc(kickoff) < now
        rows.append(ucl_match(len(rows) + 1, kickoff, home, away, 'FINISHED' if done else 'TIMED', 'PLAYOFFS', score,
                              regular if done else None))
    undrawn = [ucl_match(len(rows) + 1 + i, '2027-03-16T20:00:00Z', None, None, status, 'LAST_16')
               for i, status in enumerate(('SCHEDULED', 'TIMED', 'POSTPONED', 'CANCELLED', 'SCHEDULED'))]
    undrawn[4].update(utcDate=None)  # not dated either
    undrawn[1].update(homeTeam=None, awayTeam=None)
    undrawn[2]['homeTeam']['name'] = undrawn[2]['awayTeam']['name'] = 'To be decided'
    rows += undrawn
    return {'competition': {'code': 'CL'}, 'resultSet': {'count': len(rows)}, 'matches': rows}


class ChampionsLeagueLoaderTest(OfflineQuotePolicyTestCase):
    def test_unplayed_matches_without_teams_are_skipped_and_counted(self):
        checked = ucl.inspect_payload(ucl_season(), 2026, MARCH)
        self.assertEqual((checked['completed_matches'], checked['fixtures_without_teams']), (32, 5))
        self.assertEqual(checked['source_schedule_matches'], 37)
        self.assertEqual(checked['overdue_unfinished_match_ids'], [])

    def test_a_match_without_teams_that_should_have_been_played_still_counts_as_overdue(self):
        after = datetime(2027, 3, 17, 12, tzinfo=timezone.utc)
        checked = ucl.inspect_payload(ucl_season(after), 2026, after)
        self.assertEqual(checked['overdue_unfinished_match_ids'], [33, 34])  # the postponed and cancelled ones are not

    def test_a_played_match_without_teams_still_rejects_the_download(self):
        for status in ('FINISHED', 'IN_PLAY', 'PAUSED', 'SUSPENDED', 'AWARDED'):
            for teams in ({'homeTeam': {'name': None}}, {'awayTeam': None}, {'homeTeam': {'name': 'Juventus FC'}}):
                payload = ucl_season()
                payload['matches'][31].update(status=status, **teams)  # Juventus FC v Arsenal FC
                if teams['homeTeam' if 'homeTeam' in teams else 'awayTeam'] == {'name': 'Juventus FC'}:
                    payload['matches'][31]['awayTeam'] = {'name': 'Juventus FC'}
                with self.subTest(status=status, teams=teams), self.assertRaisesRegex(ValueError, 'team identities'):
                    ucl.inspect_payload(payload, 2026, MARCH)

    def test_every_reader_of_the_saved_file_copes_with_matches_without_teams(self):
        from bbs_integration import read_existing
        from football_value_pipeline_v2_standalone import FootballDataOrg, LEAGUES
        import sys
        sys.path.insert(0, str(ROOT / 'fotmob_collector'))
        try:
            from football_research.team_aliases import pipeline_team_names
        finally:
            sys.path.remove(str(ROOT / 'fotmob_collector'))
        payload = ucl_season()
        with tempfile.TemporaryDirectory() as tmp:
            repo, cache = Path(tmp), Path(tmp) / '.football_cache'
            for added in (32, 0):  # the second time, the file already saved is read back and compared too
                self.assertEqual(ucl.apply_payload(repo, payload, 2026, MARCH)['added_matches'], added)
            saved = json.loads((cache / 'fdorg_history_UCL_2026.json').read_text(encoding='utf-8'))
            self.assertEqual(saved, payload)  # as received: the season count must still reconcile
            self.assertEqual(ucl.health(repo, '2027-02-23', MARCH)['status'], 'CURRENT_WITHIN_PROVIDER_SCHEDULE')
            history = FootballDataOrg('', cache_dir=cache, cache_only=True).history(LEAGUES['UCL'], 1, MARCH)
            self.assertEqual(len(history), 32)
            last = history.sort_values('Date').iloc[-1]
            self.assertEqual((last.HomeTeam, last.FTHG, last.FTAG), ('Juventus FC', 2, 2))  # 3-2 after extra time
            self.assertEqual(len([r for r in read_existing(cache) if r['league'] == 'UCL']), 32)
            self.assertEqual(er.cached_ucl_names(cache) - {'To be decided'}, set(UCL_CLUBS))
            with patch.object(er, 'datetime', clock_at(MARCH)):
                self.assertEqual(er.ucl_inventory(cache, MARCH)['total'], 32)
            self.assertLessEqual(set(UCL_CLUBS), set(pipeline_team_names(cache)['UCL']))
            graded = [pt.verified_record('CL', m) for m in saved['matches']]
            self.assertEqual(len([r for r in graded if r]), 32)
            # The live fixture list comes from the same provider, in a file of its own.
            source = FootballDataOrg('key', cache_dir=cache)
            with patch.object(source.http, 'get_json', return_value={'matches': payload['matches'][-7:]}):
                self.assertTrue(source.fixtures(LEAGUES['UCL'], 14, MARCH).empty)


def clock_at(now):
    return type('Clock', (datetime,), {'now': classmethod(lambda cls, tz=None: now)})


class EuropaLoaderTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.season = EuropaSeason(tmp.name)

    def test_knockout_matches_count_with_their_90_minute_score(self):
        for now, matches in ((datetime(2027, 2, 22, 16, tzinfo=timezone.utc), 7), (MARCH, 10),
                             (datetime(2027, 5, 27, 12, tzinfo=timezone.utc), 11)):
            season = EuropaSeason(self.season.root, now)
            audit, rows = season.audit()
            self.assertTrue(audit['verified_for_research'])
            self.assertEqual((audit['left_out'], len(rows), audit['unclassified_rows_quarantined']), ([], matches, 1))
            self.assertEqual((audit['league_phase_rows'], audit['knockout_rows']), (4, matches - 4))
            found = {identity(r): r for r in rows}
            for row in season.played:
                got = found[ident(row)]
                self.assertEqual((got['regulation'], got['reported']), (row[5], row[4]), row)
                self.assertEqual(er.stage_group('UEL', got['stage']), 'league phase' if row[0].isdigit() else 'knockout')
        self.assertEqual({found[ident(r)]['duration'] for r in (EXTRA_TIME, FINAL)}, {'AET'})
        self.assertEqual(found[ident(PENALTIES)]['duration'], 'AET_PEN')
        self.assertEqual({found[ident(r)]['duration'] for r in (FIRST_LEG, ORDINARY)}, {'REGULAR'})
        self.assertEqual(found[ident(FIRST_LEG)]['source'], 'Cornerflick + Fixture Download')
        self.assertEqual(found[ident(ORDINARY)]['source'], 'Cornerflick + Fixture Download + FotMob')

    def test_an_unconfirmed_90_minute_score_leaves_out_that_match_only(self):
        def events(match):
            return match['additional_match_data']['events']['events']
        cases = {
            'no stored FotMob match': lambda s: s.stored.pop(ident(EXTRA_TIME)),
            'another final score': lambda s: s.stored[ident(EXTRA_TIME)]['kickoff_and_status'].update(score_str='3 - 1'),
            'has no final score': lambda s: s.stored[ident(EXTRA_TIME)]['kickoff_and_status'].update(score_str=None),
            'does not say how the match ended':
                lambda s: s.stored[ident(EXTRA_TIME)]['kickoff_and_status'].update(status_text='Abandoned'),
            'do not add up': lambda s: events(s.stored[ident(EXTRA_TIME)]).pop(),
            'no minute or team': lambda s: events(s.stored[ident(EXTRA_TIME)])[0].update(time=None),
            'not level after 90 minutes': lambda s: events(s.stored[ident(EXTRA_TIME)])[0].update(time=95),
            'more than one': lambda s: s.stored.update(again=fotmob_record(EXTRA_TIME)),
        }
        for reason, spoil in cases.items():
            season = EuropaSeason(self.season.root)
            spoil(season)
            audit, rows = season.audit()
            with self.subTest(reason=reason):
                self.assertTrue(audit['verified_for_research'])
                self.assertEqual({ident(r) for r in season.played} - {identity(r) for r in rows}, {ident(EXTRA_TIME)})
                (out,) = audit['left_out']
                self.assertEqual((out['date'], out['home'], out['away']), ident(EXTRA_TIME))
                self.assertIn(reason, out['reason'])
                self.assertEqual(audit['unconfirmed_90_minute_scores'], 1)

    def test_no_fotmob_record_at_all_never_stops_the_refresh(self):
        self.season.stored = {}
        audit, rows = self.season.audit()
        self.assertTrue(audit['verified_for_research'])
        self.assertEqual((len(rows), len(audit['left_out'])), (7, 3))  # the league phase and the first legs stay

    def test_one_bad_row_at_either_source_leaves_out_that_match_only(self):
        last = 3  # Aston Villa v Feyenoord, league phase

        def fixture(season, **change):
            row = dict(zip(('round', 'date', 'home', 'away', 'result'), season.fixtures[last]))
            season.fixtures[last] = tuple({**row, **change}.values())
        cases = {
            'different scores': lambda s: s.corner[last].update(home_score=4),
            'finished at Cornerflick only': lambda s: fixture(s, result=''),
            'finished at Fixture Download only': lambda s: s.corner.pop(last),
            'Fixture Download row cannot be used': lambda s: fixture(s, result='3 - 0 (awarded)'),
            'no usable score': lambda s: s.corner[last].update(home_score=None),
            'no usable kick-off time': lambda s: s.corner[last].update(kickoff_at=None),
            'dates it in the future': lambda s: s.corner[last].update(status='live'),
            'more than one score': lambda s: s.corner.append({**s.corner[last], 'home_score': 4}),
        }
        for reason, spoil in cases.items():
            season = EuropaSeason(self.season.root)
            spoil(season)
            audit, rows = season.audit()
            with self.subTest(reason=reason):
                self.assertTrue(audit['verified_for_research'])
                self.assertEqual({ident(r) for r in season.played} - {identity(r) for r in rows}, {ident(UEL[last])})
                self.assertIn(reason, ' | '.join(x['reason'] for x in audit['left_out']))

    def test_a_match_listed_twice_with_the_same_score_counts_once(self):
        self.season.corner.append({**self.season.corner[3], 'round': None})
        self.season.fixtures.append(self.season.fixtures[3])
        audit, rows = self.season.audit()
        self.assertEqual((audit['left_out'], len(rows)), ([], 10))

    def test_a_fault_of_a_whole_source_still_refuses_the_refresh(self):
        for spoil in (lambda s: s.fixtures.clear(), lambda s: s.corner.__delitem__(slice(0, 5)),
                      lambda s: [r.update(home_score=9) for r in s.corner]):
            season = EuropaSeason(self.season.root)
            spoil(season)
            self.assertFalse(season.audit()[0]['verified_for_research'])

    def test_every_reviewed_knockout_score_of_the_completed_seasons_is_read_from_the_stored_matches(self):
        history = json.loads((CACHE / 'europa/training.json').read_text(encoding='utf-8'))['matches']
        ended = {}
        for year in (2023, 2024, 2025):
            stored, legs = fotmob_matches(FOTMOB / f'{year}-{year + 1}', RESOLVE), {}
            for row in sorted((r for r in history if r['season'] == year), key=identity):
                if er.stage_group('UEL', row['stage']) != 'knockout':
                    continue
                row = {**row, 'reported': tuple(row['reported'])}
                score, duration = ninety_minutes(row, stored[identity(row)], legs.get((row['away'], row['home'])))
                self.assertEqual(list(score), row['regulation'], row)
                legs[row['home'], row['away']] = row
                ended[duration] = ended.get(duration, 0) + 1
        self.assertEqual(ended, {'REGULAR': 121, 'AET': 8, 'AET_PEN': 6})


class GradingAndRefreshTest(OfflineQuotePolicyTestCase):
    """The refresh job, the forecast run's own check and the grading of picks, on one snapshot."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.season = EuropaSeason(tmp.name).with_history()
        cls.season.stored.pop(ident(ORDINARY))  # not stored yet: this one is left out
        cls.season.write()
        with patch.object(europa.requests, 'Session', cls.season.session), contextlib.redirect_stdout(io.StringIO()) as out:
            cls.entry = job.apply_europa(cls.season.root, MARCH)
        cls.printed = out.getvalue()

    def test_the_refresh_job_names_the_match_it_left_out(self):
        self.assertEqual(self.entry['latest_completed_date'], '2027-02-25')
        (line,) = self.entry['left_out']
        self.assertEqual(line, '2027-02-25 aston villa v porto: score after 90 minutes not confirmed: '
                               'no stored FotMob match')
        self.assertIn(line, self.printed)

    def test_the_forecast_run_keeps_the_league_and_passes_the_warning_on(self):
        histories = {}
        with self.assertWarnsRegex(RuntimeWarning, 'left out of training: 2027-02-25 aston villa v porto'):
            leagues, status = europa.forecast_availability(['EPL', 'UEL'], self.season.cache, MARCH, histories=histories)
        self.assertEqual((leagues, status['excluded_leagues']), (['EPL', 'UEL'], {}))
        self.assertEqual(status['matches_left_out']['UEL'], self.entry['left_out'])
        self.assertNotIn('training_warnings', status)
        # A forecast row's own training warning changes its research review; one match left out must not.
        self.assertIsNone(histories['UEL'].attrs['training_refresh_warning'])
        this = histories['UEL'].loc[lambda d: d.Season == '2026']
        self.assertEqual(len(this), 9)

    def test_the_health_report_names_the_match_too(self):
        raw = self.season.root / 'football_output_v2' / 'raw'
        raw.mkdir(parents=True, exist_ok=True)
        (raw / 'UEL_diagnostics.json').write_text(json.dumps({'training_end': '2027-02-25', 'training_matches': 669}))
        health = current_health(raw.parent, MARCH)['training']['UEL']['current_source_health']
        self.assertEqual((health['status'], health['left_out_matches']), ('VERIFIED_WITHIN_24_HOURS', self.entry['left_out']))

    def test_picks_on_knockout_matches_are_graded_on_90_minutes(self):
        def pick(row, market):
            return {'fixture_key': 'k', 'league': 'UEFA Europa League', 'home_team': row[2], 'away_team': row[3],
                    'kickoff_utc': when(row).isoformat(), 'snapshot_commit': 'c', 'snapshot_captured_utc': '',
                    'market': market, 'offered_decimal_odds': 2.0, 'p_no_loss': .6}
        with patch.object(europa.requests, 'Session', self.season.session):
            records, errors = pt.collect_results([pick(EXTRA_TIME, 'Home win')], root=self.season.root / 'football_output_v2',
                                                 token='', clock=MARCH)
        self.assertEqual(errors, {})
        self.assertTrue(all(pt.verified_result_source(r) for r in records))
        self.assertEqual({(r['source_duration'], r['source'].endswith('FotMob')) for r in records},
                         {('REGULAR', False), ('EXTRA_TIME', True), ('PENALTY_SHOOTOUT', True)})

        def graded(row, market):
            chosen = pick(row, market)
            return pt.score_shortlist(chosen, *pt.fixture_match(chosen, records))
        # Freiburg v Lille: 1-1 after 90 minutes, 3-2 after extra time.
        self.assertEqual([graded(EXTRA_TIME, m)['status'] for m in ('Home win', 'Draw', 'Under 3.5')], ['LOST', 'WON', 'WON'])
        self.assertEqual(graded(EXTRA_TIME, 'Home win')['final_score'], '1-1')
        self.assertEqual(graded(PENALTIES, 'Over 1.5')['status'], 'LOST')  # 1-0, then 2-1 and penalties
        self.assertEqual(graded(FIRST_LEG, 'Home win')['status'], 'WON')
        self.assertEqual(graded(ORDINARY, 'Home win')['status'], 'UNVERIFIED_FIXTURE_OR_RESULT')

    def test_a_score_past_90_minutes_needs_the_confirming_source(self):
        record = {'league_code': 'EL', 'source_status': 'FINISHED', 'source': 'Cornerflick + Fixture Download'}
        for source, duration, ok in (('', 'REGULAR', True), ('', 'EXTRA_TIME', False), (' + FotMob', 'EXTRA_TIME', True),
                                     (' + FotMob', 'PENALTY_SHOOTOUT', True), (' + FotMob', '', False),
                                     (' + UEFA', 'EXTRA_TIME', False)):
            self.assertIs(pt.verified_result_source({**record, 'source': record['source'] + source,
                                                     'source_duration': duration}), ok, (source, duration))

    def test_undrawn_fixtures_are_not_offered_for_forecasting(self):
        season = EuropaSeason(tempfile.mkdtemp(dir=self.season.root))
        season.fixtures += [('R16 Game 1', '11/03/2027 20:00', 'Roma', 'Freiburg', ''),
                            ('R16 Game 1', '11/03/2027 20:00', 'Lyon', 'To be announced', ''),
                            ('R16 Game 2', '', 'Lyon', 'Porto', '')]
        season.write()
        rows = europa.fixtures(season.cache, MARCH, 7)
        self.assertEqual([(r.HomeTeam, r.AwayTeam) for r in rows.itertuples()], [('roma', 'freiburg')])


class RefitTest(unittest.TestCase):
    """scripts/build_research_ce3n_fits.py itself, on both loaders' invented seasons. Only the domestic strengths are
    invented too: they are one Dixon-Coles fit per league and window (most of an hour), and read no European match."""

    def test_the_22_february_and_8_march_windows_are_built(self):
        spec = importlib.util.spec_from_file_location('build_research_ce3n_fits', ROOT / 'scripts/build_research_ce3n_fits.py')
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        rows, frames = [], {}
        real_rows, real_frame = build.european_rows, ec.league_frame

        def frame(cache, league, *args):  # the clubs' domestic names, from the committed league files, read once
            if league not in frames:
                frames[league] = real_frame(CACHE, league, *args)
            return frames[league]

        def strengths(cache, cfg, requests, include_holdout, workers=None):
            return {(origin, league, team): {'league': league, 'goals': (.1, -.1), 'domestic_matches': 20,
                                             'matches_in_form': 10}
                    for league, wanted in requests.items() for origin, teams in wanted.items() for team in teams}

        def seen(*args):
            rows[:] = real_rows(*args)
            return rows

        for day, uel_playoffs, ucl_playoffs in ((datetime(2027, 2, 22, 16, tzinfo=timezone.utc), 3, 1), (MARCH, 6, 2)):
            with self.subTest(day=day), tempfile.TemporaryDirectory() as tmp:
                season = EuropaSeason(tmp, day).with_history()
                season.fixtures[2] = (*season.fixtures[2][:4], '4 - 4')  # and the sources disagree on one match
                season.write()
                europa.refresh(season.cache, day, download=False)
                ucl.apply_payload(season.root, ucl_season(day), 2026, day)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    known = build.european_known_through(season.cache, season.root / ucl.STATUS)
                self.assertIn('left out of the refit: 2027-01-28 porto v real betis', out.getvalue())
                origin = pd.Timestamp(day.date())
                build.c6b.require_settled(origin, known, 'CE3n', 'training data')  # as the publishing run asks
                target = season.root / 'fits.json'
                with patch.object(build, 'strengths', strengths), patch.object(build, 'european_rows', seen), \
                        patch.object(ec, 'league_frame', frame), \
                        patch.object(er, 'load_with_backfill', er.load), patch.object(er, 'datetime', clock_at(day)), \
                        patch.object(build.c6b, 'write_summary'):
                    self.assertEqual(build.main(['--cache', str(season.cache), '--today', str(day.date()),
                                                 '--known-through', known.isoformat(), '--output', str(target)]), 0)
                fit = json.loads(target.read_text(encoding='utf-8'))
                build.validate(fit, None, str(day.date()))
                last = fit['windows'][-1]
                self.assertEqual((last['origin'], last['factors']['status']), (str(day.date()), 'fitted'))
                before = [r for r in rows if r['date'] < origin]
                self.assertEqual(last['factors']['matches'], len([r for r in before if all(
                    r[s] in fit['identities'] for s in ('home', 'away'))]))
                knockout = {(r['competition'], r['home'], r['away']): (r['home_goals'], r['away_goals'])
                            for r in before if r['date'] >= pd.Timestamp('2027-02-01')}
                self.assertEqual(sum(k[0] == 'UEL' for k in knockout), uel_playoffs)
                self.assertEqual(sum(k[0] == 'UCL' for k in knockout), ucl_playoffs)
        self.assertEqual(knockout['UEL', 'freiburg', 'lille'], (1, 1))            # 3-2 after extra time
        self.assertEqual(knockout['UEL', 'roma', 'lyon'], (1, 0))                 # 2-1, then penalties
        self.assertEqual(knockout['UCL', 'Juventus FC', 'Arsenal FC'], (2, 2))    # 3-2 after extra time


if __name__ == '__main__':
    unittest.main()
