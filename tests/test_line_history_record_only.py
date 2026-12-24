"""The record-only leagues (Segunda and Serie B; line_history_config.json record_only): their prices are recorded in
their own folder and nothing else changes. Today's files stay byte-identical, no other module knows the leagues or reads
the folder, today's leagues come first in the day's requests, and a reserve side is never taken for its first team.

Every response is mocked; temporary folders only.
"""
from __future__ import annotations

import copy
from datetime import timedelta
import json
from pathlib import Path
import re
from unittest.mock import patch

import line_history as lh
import odds_provider as op
from test_line_history import NAMES, NOW, ROOT, Drops, LineHistoryCase, board, config, usage
from test_odds_provider import COMMITTED, SPEC, Clock, KitSession, kit_board, response

KICK = NOW.replace(hour=19)  # nine hours after NOW: the first slot of its window is 11:00
SEGUNDA, SERIE_B = 'Spain - Segunda Division', 'Italy - Serie B'


def match(home, away, league, number, kickoff=KICK, **spec):
    """One match with every line, and its corner child, as the kit board carries them."""
    payload = kit_board(kickoff, {**copy.deepcopy(SPEC), 'home': home, 'away': away, 'kit_id': str(number), **spec},
                        league=league)
    return payload['events'][:2]


def both(*extra, base=None):
    """Today's board (one Premier League match) with record-only matches on it."""
    payload = base or board()
    for events in extra:
        payload['events'] += events
    return payload


def new_leagues():
    return (match('Real Sociedad II', 'Celta Vigo II', SEGUNDA, 500),
            match('Bari', 'Palermo', SERIE_B, 600, kickoff=KICK + timedelta(days=1)))


class RecordOnlyCase(LineHistoryCase):
    def setUp(self):
        super().setUp()
        self.root = self.repo / lh.ROOT
        self.extra = self.root / lh.RECORD_ONLY

    def record(self, payload, *, at=NOW, scope='all', records=(), aliases=None, pinnodds=None, **changes):
        clock = Clock(at)
        self.pinnapi = KitSession(payload)
        self.pinnodds = pinnodds or Drops(payload, {'drops': []})
        router = op.OddsProviderRouter(op.load_config(COMMITTED), clock=clock, aliases=aliases or {},
                                       sessions={'pinnapi': self.pinnapi, 'pinnodds': self.pinnodds})
        return lh.record(self.repo, router=router, clock=clock, config=config(**changes), records=list(records),
                         names=NAMES, scope=scope)

    def today_files(self):
        """Every file of today's leagues, with its bytes."""
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*')
                if p.is_file() and lh.RECORD_ONLY not in p.relative_to(self.root).parts}

    def track(self, *kickoffs, extra=()):
        for root, kicks in ((self.root, kickoffs), (self.extra, extra)):
            lh.write_tracked(root, [{'fixture_key': f'k{i}', 'kickoff_utc': lh.iso(k)} for i, k in enumerate(kicks)])


def off():
    return {**lh.load_config()['record_only'], 'enabled': False}


class RecordingTest(RecordOnlyCase):
    def test_every_line_is_recorded_in_their_own_folder(self):
        outcome = self.record(both(*new_leagues()))
        self.assertEqual(outcome['outcome'], 'RECORDED')
        self.assertEqual(outcome['record_only']['fixtures'], {'Segunda': 1, 'SerieB': 1})
        self.assertEqual(outcome['record_only']['refused'], [])
        rows = lh.history(self.extra)
        lines = sorted((r['market'], r['line']) for r in rows if r['league_key'] == 'Segunda')
        self.assertEqual(lines, sorted([('1X2', '')] + [('AH', f'{k:g}') for k in SPEC['spreads']]
                                       + [('OU', f'{k:g}') for k in SPEC['totals']]))
        self.assertEqual({r['fixture_key'] for r in rows},
                         {'Segunda Division|real sociedad ii|celta vigo ii|2026-12-09', 'Serie B|bari|palermo|2026-12-10'})
        # The files the run publishes hold both folders; the usage line holds counts, never a price.
        self.assertIn(self.extra / lh.TRACKED, outcome['written'])
        self.assertEqual(set(outcome['usage_record']['line_history']['record_only']),
                         {'outcome', 'fixtures', 'lines_on_board', 'rows_recorded', 'refused'})
        self.assertIn('Segunda 1, SerieB 1 fixtures', '\n'.join(lh.summary_lines(outcome)))
        # Unchanged prices an hour later write no new file.
        again = self.record(both(*new_leagues()), at=NOW + timedelta(hours=1))
        self.assertEqual((again['record_only']['rows_recorded'], len(lh.files(self.extra))), (0, 1))

    def test_todays_files_requests_and_readers_are_the_same_with_and_without_them(self):
        seen = {}
        for name, changes in (('with', {}), ('without', {'record_only': off()})):
            with self.subTest(name):
                self.tearDown()
                self.setUp()
                outcome = self.record(both(*new_leagues()), **changes)
                keys = {r['fixture_key'] for r in lh.history(self.root)}
                seen[name] = (self.today_files(), len(self.pinnapi.calls), len(self.pinnodds.calls), outcome['fixtures'],
                              outcome['rows_recorded'], outcome['new_fixtures'], lh.derive(self.root, NOW + timedelta(hours=1)),
                              lh.openings(self.root, keys | {'Segunda Division|real sociedad ii|celta vigo ii|2026-12-09'},
                                          NOW + timedelta(hours=1)), lh.window_kickoffs(self.root, NOW))
                self.assertEqual(('record_only' in outcome, self.extra.exists()), (name == 'with', name == 'with'))
        self.assertEqual(seen['with'], seen['without'])
        self.assertEqual(seen['with'][1:4], (1, 1, 1))  # one board, one drops request, today's one fixture

    def test_a_fault_with_them_never_stops_todays_recording(self):
        with patch.object(lh, 'record_extra', side_effect=RuntimeError('x')):
            outcome = self.record(both(*new_leagues()))
        self.assertEqual((outcome['outcome'], outcome['record_only']), ('RECORDED', {'outcome': 'FAILED', 'detail': 'RuntimeError'}))
        self.assertEqual(len(lh.files(self.root)), 1)

    def test_an_hour_only_they_need_makes_one_request_and_leaves_todays_files_alone(self):
        self.record(both(*new_leagues()))
        before = self.today_files()
        moved = both(match('Real Sociedad II', 'Celta Vigo II', SEGUNDA, 500, ml=(1.90, 3.50, 4.20)),
                     base=board(ml=(1.70, 3.90, 5.00)))
        outcome = self.record(moved, at=NOW + timedelta(hours=1), scope='record-only')
        self.assertEqual(outcome['outcome'], 'RECORD_ONLY')
        self.assertEqual((len(self.pinnapi.calls), len(self.pinnodds.calls)), (1, 0))  # no drops request
        self.assertEqual(self.today_files(), before)
        self.assertEqual([(r['market'], r['home']) for r in lh.read_gzip_csv(lh.files(self.extra)[-1])], [('1X2', '1.9')])
        # That hour is done for them and still open for today's leagues.
        record = outcome['usage_record']
        self.assertEqual(lh.record_only_slots([record]), {NOW + timedelta(hours=1)})
        self.assertEqual(lh.recorded_slots([record]), set())
        self.assertEqual(record['odds_provider']['providers']['pinnapi']['requests_by_utc_day'], {'2026-12-09': 1})

    def test_switched_off_and_a_wrong_setting(self):
        self.track(extra=[KICK])
        self.assertEqual(lh.record_only_windows(self.repo, config(record_only=off())), [])
        path = self.repo / 'config.json'
        good = json.loads((ROOT / 'line_history_config.json').read_text(encoding='utf-8'))
        spec = good['record_only']['leagues']['Segunda']
        for broken in ({k: v for k, v in good.items() if k != 'record_only'},
                       {**good, 'leagues': good['leagues'] + ['Segunda']},
                       {**good, 'record_only': {'enabled': 'yes', 'leagues': {}}},
                       {**good, 'record_only': {'enabled': True, 'leagues': {'Segunda': {**spec, 'first_team_league': 'X'}}}}):
            path.write_text(json.dumps(broken), encoding='utf-8')
            with self.assertRaises(ValueError):
                lh.load_config(path)


class ReserveSideTest(RecordOnlyCase):
    def test_a_reserve_side_and_its_first_team_on_one_board_never_share_a_key(self):
        top = 'Spain - La Liga'
        payload = both(match('Real Sociedad', 'Celta Vigo', top, 400), match('Real Sociedad II', 'Celta Vigo II', SEGUNDA, 500))
        outcome = self.record(payload)
        today, extra = lh.history(self.root), lh.history(self.extra)
        self.assertEqual({r['home_team'] for r in today if r['league_key'] == 'LaLiga'}, {'Real Sociedad'})
        self.assertEqual({(r['home_team'], r['away_team']) for r in extra}, {('Real Sociedad II', 'Celta Vigo II')})
        self.assertFalse({r['fixture_key'] for r in today} & {r['fixture_key'] for r in extra})
        self.assertFalse({r['provider_event_id'] for r in today} & {r['provider_event_id'] for r in extra})
        self.assertEqual(outcome['record_only']['refused'], [])
        for name, first in (('Real Sociedad II', 'Real Sociedad'), ('Celta Vigo II', 'Celta Vigo'), ('Barcelona B', 'Barcelona')):
            self.assertNotEqual(op.team_key(name), op.team_key(first))

    def test_a_match_that_could_be_the_first_teams_is_refused(self):
        payload = both(match('Real Sociedad', 'Osasuna', 'Spain - La Liga', 400),
                       match('Real Sociedad', 'Eibar', SEGUNDA, 500),     # the reserve side under the first team's name
                       match('CA Osasuna', 'Huesca', SEGUNDA, 501),       # under the first team's other spelling
                       match('Albacete', 'Cadiz', SEGUNDA, 502))
        outcome = self.record(payload, aliases={'LaLiga': {'Osasuna': 'CA Osasuna'}})
        self.assertEqual(outcome['record_only']['refused'], ['Segunda Division|ca osasuna|huesca|2026-12-09',
                                                             'Segunda Division|real sociedad|eibar|2026-12-09'])
        self.assertEqual({r['home_team'] for r in lh.history(self.extra)}, {'Albacete'})
        self.assertIn('Refused', '\n'.join(lh.summary_lines(outcome)))
        tracked = json.loads((self.extra / lh.TRACKED).read_text(encoding='utf-8'))
        self.assertEqual(len(tracked['fixtures']), 1)

    def test_a_reserve_mark_lost_in_the_key_is_refused_even_without_the_first_team_on_the_board(self):
        real = op.team_key
        with patch.object(op, 'team_key', lambda name: re.sub(r' ii$', '', real(name))):
            self.assertTrue(lh.taken_for_first_team('Celta Vigo II', set()))
            self.assertFalse(lh.taken_for_first_team('Huesca', set()))
        self.assertFalse(lh.taken_for_first_team('Celta Vigo II', {'celta vigo'}))

    def test_no_alias_of_any_league_touches_their_names(self):
        self.record(both(*new_leagues()), aliases={'*': {'Real Sociedad II': 'Real Sociedad'}, 'LaLiga': {'Bari': 'Barcelona'}})
        self.assertEqual({r['home_team'] for r in lh.history(self.extra)}, {'Real Sociedad II', 'Bari'})


class ScheduleTest(RecordOnlyCase):
    def test_an_hour_outside_todays_window_records_them_alone(self):
        self.track(NOW.replace(hour=12), extra=[KICK])  # today's window 04:00-11:59, theirs 11:00-18:59
        plan = lambda hour, records=(), **kw: lh.plan(self.repo, NOW.replace(hour=hour), records=list(records), **kw)
        self.assertEqual([plan(h)['reason'] for h in (3, 5, 11, 12, 18, 19)],
                         ['OUTSIDE_WINDOW', 'INSIDE_WINDOW', 'INSIDE_WINDOW', 'RECORD_ONLY_WINDOW', 'RECORD_ONLY_WINDOW',
                          'OUTSIDE_WINDOW'])
        self.assertTrue(plan(12)['ready'])
        own = {'workflow': 'line-history', 'line_history': {'outcome': 'RECORD_ONLY', 'fetched_at_utc': '2026-12-09T12:01:00Z',
                                                           'record_only': {'outcome': 'RECORDED'}}}
        self.assertEqual(plan(12, [own])['reason'], 'SLOT_ALREADY_RECORDED')
        self.assertEqual(plan(12, [usage(NOW.replace(hour=11))])['reason'], 'RECORD_ONLY_WINDOW')
        # A hour of theirs never marks an hour of today's leagues as recorded.
        own['line_history']['fetched_at_utc'] = '2026-12-09T11:01:00Z'
        self.assertEqual(plan(11, [own])['reason'], 'INSIDE_WINDOW')
        self.assertEqual(plan(12, event='workflow_dispatch')['reason'], 'MANUAL')

    def test_the_relay_and_the_start_reach_their_hours(self):
        self.track(NOW.replace(hour=12), extra=[KICK])
        self.assertEqual(lh.next_relay(self.repo, NOW.replace(hour=11, minute=5)), NOW.replace(hour=12))
        self.assertEqual(lh.next_relay(self.repo, NOW.replace(hour=17, minute=5)), NOW.replace(hour=18))
        self.assertIsNone(lh.next_relay(self.repo, NOW.replace(hour=18, minute=5)))
        self.assertIsNone(lh.next_relay(self.repo, NOW.replace(hour=12, minute=5), config(record_only=off())))
        from subprocess import CompletedProcess
        started = lh.start(self.repo, NOW.replace(hour=13), runner=lambda command, **_: CompletedProcess(command, 0, '[]', ''))
        self.assertEqual(started['reason'], 'STARTED')

    def test_an_hour_of_todays_leagues_that_began_meanwhile_records_everything(self):
        self.track(KICK, extra=[KICK])
        outcome = self.record(both(*new_leagues()), at=KICK - timedelta(hours=3), scope='record-only')
        self.assertEqual((outcome['outcome'], len(self.pinnodds.calls)), ('RECORDED', 1))
        done = [usage(KICK - timedelta(hours=3))]
        outcome = self.record(both(*new_leagues()), at=KICK - timedelta(hours=3), scope='record-only', records=done)
        self.assertEqual(outcome['outcome'], 'RECORD_ONLY')

    def test_the_workflow_passes_the_plans_answer(self):
        source = (ROOT / '.github/workflows/line-history.yml').read_text(encoding='utf-8')
        self.assertIn("SCOPE: ${{ steps.plan.outputs.reason == 'RECORD_ONLY_WINDOW' && 'record-only' || 'all' }}", source)
        self.assertIn('python -u line_history.py record --publish --scope "$SCOPE"', source)
        self.assertEqual(lh.RECORD_ONLY_WINDOW, 'RECORD_ONLY_WINDOW')

    def test_today_coverage_does_not_expect_their_hours(self):
        self.track(NOW - timedelta(hours=1), extra=[NOW - timedelta(hours=20)])
        kicks = lh.window_kickoffs(self.root, NOW)
        self.assertEqual(kicks, [NOW - timedelta(hours=1)])


def spent(workflow, day, pinnapi=0, pinnodds=0):
    return {'workflow': workflow, 'odds_provider': {'providers': {
        'pinnapi': {'requests': pinnapi, 'requests_by_utc_day': {day: pinnapi}},
        'pinnodds': {'requests': pinnodds, 'requests_by_utc_day': {day: pinnodds}},
        'the-odds-api': {'requests': 9, 'requests_by_utc_day': {day: 9}}}}}


class BudgetTest(RecordOnlyCase):
    """An hour only they need is given up before anything today's leagues may still ask for."""

    def budget(self, records, at=NOW.replace(hour=13), kickoffs=(), **changes):
        return lh.record_only_budget(records, at, config(**changes), windows=lh.day_windows(kickoffs, config()),
                                     workflows_dir=self.repo / '.github' / 'workflows')

    def test_room_is_kept_for_todays_hours_forecasts_and_closing_prices(self):
        records = [spent('closing-odds', '2026-12-05', 20, 8), spent('closing-odds', '2026-12-09', 3),
                   spent('scheduled-forecasts', '2026-12-05', 6, 5), spent('scheduled-forecasts', '2026-12-09', 1, 1),
                   spent('line-history', '2026-12-05', 40)]
        # Today's leagues still have the hours 16:00 to 23:00 (kickoff 00:00 the next day): 8 hours, 2 requests each.
        kicks = [NOW.replace(hour=0) + timedelta(days=1)]
        result = self.budget(records, kickoffs=kicks)
        self.assertEqual((result['used_today'], result['this_run'], result['line_history_reserve'], result['closing_reserve'],
                          result['forecast_reserve']), (5, 1, 16, 25, 9))
        self.assertEqual((result['projected'], result['within_cap']), (56, True))
        self.assertTrue(self.budget(records, kickoffs=kicks, daily_request_cap=56)['within_cap'])
        self.assertFalse(self.budget(records, kickoffs=kicks, daily_request_cap=55)['within_cap'])
        # Today's own hour would still record under that cap: it keeps to the old rule.
        self.assertTrue(lh.budget(records, NOW, config(daily_request_cap=55), this_run=2,
                                  workflows_dir=self.repo / '.github' / 'workflows')['within_cap'])

    def test_a_full_day_skips_their_hour_without_a_request(self):
        self.track(extra=[KICK])
        records = [spent('closing-odds', '2026-12-05', 90, 55)] + [spent('scheduled-forecasts', '2026-12-09', 5)]
        outcome = self.record(both(*new_leagues()), at=NOW.replace(hour=13), scope='record-only', records=records)
        self.assertEqual((outcome['outcome'], outcome['scope'], self.pinnapi.calls), ('BUDGET_SKIP', 'record-only', []))
        self.assertNotIn('usage_record', outcome)
        self.assertIn("kept for today's leagues", '\n'.join(lh.summary_lines(outcome)))

    def test_no_board_in_their_hour_counts_the_requests_made(self):
        self.track(extra=[KICK])
        failing = Drops(board(), {}, drops_status=500)
        failing.get = lambda *a, **k: response(503, {})
        with patch.object(KitSession, 'get', lambda *a, **k: response(503, {})):
            outcome = self.record(board(), at=NOW.replace(hour=13), scope='record-only', pinnodds=failing)
        self.assertEqual(outcome['outcome'], 'NO_BOARD')
        self.assertEqual(outcome['usage_record']['odds_provider']['providers']['pinnapi']['requests'], 1)


class StatusTest(RecordOnlyCase):
    def test_counts_and_never_a_price(self):
        log = self.repo / 'football_output_v2' / 'odds_api_usage' / 'usage_log.jsonl'
        log.parent.mkdir(parents=True)
        lines = []
        for hour in (11, 12, 14):
            outcome = self.record(both(*new_leagues()), at=NOW.replace(hour=hour))
            lines.append(json.dumps(outcome['usage_record']))
        log.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        status = lh.record_only_status(self.repo, KICK + timedelta(hours=1), config())
        self.assertEqual(status['leagues'], {
            'Segunda': {'first_snapshot_utc': '2026-12-09T11:00:00Z', 'matches_seen': 1, 'kicked_off': 1,
                        'kicked_off_with_all_three_markets': 1},
            'SerieB': {'first_snapshot_utc': '2026-12-09T11:00:00Z', 'matches_seen': 1, 'kicked_off': 0,
                       'kicked_off_with_all_three_markets': 0}})
        self.assertEqual((status['hours_expected'], status['hours_recorded']), (8, 3))
        empty = lh.record_only_status(self.repo / 'none', KICK, config())
        self.assertEqual((empty['hours_expected'], empty['leagues']['Segunda']['matches_seen']), (0, 0))


class NothingElseKnowsThemTest(RecordOnlyCase):
    """No forecast, list, pick or grade: no other setting names the leagues and no other module reads their prices."""

    def test_no_league_list_holds_them(self):
        import league_registry
        extra = lh.record_only_leagues(lh.load_config())
        self.assertEqual(set(extra), {'Segunda', 'SerieB'})
        load = lambda name: json.loads((ROOT / name).read_text(encoding='utf-8'))
        for keys in (league_registry.keys(), load('line_history_config.json')['leagues'], load('odds_provider_config.json')['leagues'],
                     load('odds_provider_team_aliases.json')['aliases'], load('evaluation_harness_config.json')['leagues']):
            self.assertFalse(set(extra) & set(keys))
        names = {n.casefold() for s in extra.values() for n in (s['name'], *s['pinnacle_league_names'])}
        self.assertFalse(names & {league_registry.get(k).name.casefold() for k in league_registry.keys()})
        self.assertFalse(names & {n.casefold() for s in load('odds_provider_config.json')['leagues'].values()
                                  for n in s['pinnacle_league_names']})
        # The router every forecast and closing run uses drops their matches.
        payload = both(*new_leagues())
        events = op.normalise_kit_board(payload, provider='pinnapi', fetched_at=NOW, leagues=op.load_config(COMMITTED)['leagues'],
                                        aliases={})
        self.assertEqual({e['league_key'] for e in events}, {'EPL'})

    def test_no_other_module_reads_their_folder(self):
        own = {'line_history.py', 'tests/test_line_history_record_only.py'}
        found = sorted(p.relative_to(ROOT).as_posix() for folder in ('.', 'scripts', 'tests', 'fotmob_collector', 'evaluation')
                       for p in ((ROOT / folder).glob('*.py') if folder == '.' else (ROOT / folder).rglob('*.py'))
                       if re.search(r'record_only|record-only|RECORD_ONLY', p.read_text(encoding='utf-8', errors='replace')))
        self.assertEqual([f for f in found if f not in own], [])

    def test_the_missing_match_alarm_and_the_weekly_report_never_see_them(self):
        import pipeline_health
        self.record(both(*new_leagues()))
        out = self.repo / 'football_output_v2'
        (out / 'performance').mkdir(parents=True)
        (out / 'performance' / 'prediction_grades.csv').write_text('fixture_key\nx\n', encoding='utf-8')
        clock = KICK + timedelta(days=3)
        missed = pipeline_health.missed_matches(out, clock)
        self.assertNotIn('Segunda', json.dumps(missed, default=str))
        self.assertNotIn('Serie B', json.dumps(missed, default=str))
        summary = lh.review(self.root, clock, records=[])
        self.assertNotIn('Segunda', json.dumps(summary, default=str))
