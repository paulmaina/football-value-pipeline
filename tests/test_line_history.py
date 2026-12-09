"""The Pinnacle price history (line_history.py): parsing, de-duplication, the budget skip, drops, the plan step, the
derived table and the Heads-up's use of the recorded opening price.

Every response is mocked; no request reaches a provider and no real key is used.
"""
from __future__ import annotations

from offline_test_case import OfflineQuotePolicyTestCase
from datetime import datetime, timedelta, timezone
import copy
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import requests

import line_history as lh
import odds_provider as op
from test_odds_provider import COMMITTED, KEYS, SPEC, Clock, KitSession, kit_board, response

ROOT = Path(lh.__file__).resolve().parent
NOW = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
KICKOFF = NOW + timedelta(days=2)
NAMES = {'EPL': 'Premier League'}


def config(**changes):
    data = lh.load_config()
    data.update(changes)
    return data


def board(**spec_changes):
    spec = copy.deepcopy(SPEC)
    spec.update(spec_changes)
    payload = kit_board(KICKOFF, spec)
    for event in payload['events']:
        event['last'] = 7  # each event's own change stamp, as on the live board
    return payload


class Drops:
    """A pinnodds session that serves the board through kit_board's replies and /api/drops by URL."""

    def __init__(self, board_payload, drops_payload, *, drops_status=200):
        self.board, self.drops, self.status, self.calls = board_payload, drops_payload, drops_status, []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append({'url': url, 'params': params, 'headers': headers})
        if url.endswith('/api/drops'):
            return response(self.status, self.drops)
        return response(200, self.board, headers={'X-Data-Status': 'fresh'})


def router(pinnapi, pinnodds, clock=None, seed=()):
    return op.OddsProviderRouter(op.load_config(COMMITTED), clock=clock or Clock(NOW), aliases={},
                                 sessions={'pinnapi': pinnapi, 'pinnodds': pinnodds}, seed=seed)


class LineHistoryCase(OfflineQuotePolicyTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        (self.repo / '.github' / 'workflows').mkdir(parents=True)
        self.keys = patch.dict(os.environ, KEYS)
        self.keys.start()

    def tearDown(self):
        self.keys.stop()
        self.temp.cleanup()

    def rows(self, payload, at=NOW, provider='pinnapi', status='fresh'):
        return lh.board_rows(payload, provider=provider, data_status=status, fetched_at=at, config=config(),
                             leagues=op.load_config(COMMITTED)['leagues'], aliases={}, names=NAMES)

    def run_once(self, pinnapi, pinnodds=None, clock=None, records=()):
        clock = clock or Clock(NOW)
        r = router(pinnapi, pinnodds or KitSession(board()), clock=clock)
        return lh.record(self.repo, router=r, clock=clock, records=list(records), names=NAMES), r


class ParsingTest(LineHistoryCase):
    def test_every_line_of_a_configured_fixture_with_limit_version_and_main(self):
        rows, fixtures = self.rows(board())
        self.assertEqual(len(fixtures), 1)  # the corner child and the other league are never fixtures
        by = {(r['market'], r['line']): r for r in rows}
        self.assertEqual(sorted(by), sorted([('1X2', '')] + [('AH', f'{k:g}') for k in SPEC['spreads']]
                                            + [('OU', f'{k:g}') for k in SPEC['totals']]))
        self.assertEqual((by[('1X2', '')]['home'], by[('1X2', '')]['draw'], by[('1X2', '')]['away']), SPEC['ml'])
        self.assertEqual((by[('AH', '-0.25')]['home'], by[('AH', '-0.25')]['away']), SPEC['spreads'][-0.25])
        self.assertEqual(by[('OU', '2.5')]['max_limit'], 1000)
        self.assertEqual([k for k, r in by.items() if r['main']], [('1X2', ''), ('AH', '-0.25'), ('OU', '2.5')])
        self.assertTrue(all(r['version'] == '7' for r in rows))  # the event's change stamp (no line_meta on boards)
        self.assertTrue(all(r['data_status'] == 'fresh' and r['provider'] == 'pinnapi' for r in rows))

    def test_fixture_key_is_the_performance_key(self):
        from performance_tracking import fixture_key
        _, fixtures = self.rows(board())
        item = fixtures[0]
        self.assertEqual(item['fixture_key'], fixture_key({'league': 'Premier League', 'home_team': 'Arsenal',
                                                           'away_team': 'Chelsea', 'kickoff_utc': item['kickoff_utc']}))

    def test_line_version_wins_when_the_board_carries_one(self):
        payload = board()
        payload['events'][0]['periods']['num_0']['spreads']['-0.5']['version'] = 3800718797
        rows, _ = self.rows(payload)
        self.assertEqual({r['line']: r['version'] for r in rows if r['market'] == 'AH'}['-0.5'], '3800718797')

    def test_only_fixtures_within_the_look_ahead(self):
        far = kit_board(NOW + timedelta(days=8))
        past = kit_board(NOW - timedelta(minutes=1))
        self.assertEqual(self.rows(far), ([], []))
        self.assertEqual(self.rows(past), ([], []))


class DeduplicationTest(LineHistoryCase):
    def test_unchanged_rows_skipped_changed_and_withdrawn_recorded(self):
        first, fixtures = self.rows(board())
        state = lh.latest_state(first)
        same, _ = self.rows(board(), at=NOW + timedelta(hours=1))
        self.assertEqual(lh.changes(same, fixtures, state, fetched_at=NOW, provider='pinnapi', data_status='fresh'), [])
        # A new event stamp with the same prices is still unchanged; one moved price is one row, whatever the stamp.
        moved = board(spreads={-0.5: (2.12, 1.80), -0.25: (1.85, 2.07), -0.75: (2.40, 1.62)})
        moved['last'] = 8
        for event in moved['events']:
            event['last'] = 8
        later, fixtures2 = self.rows(moved, at=NOW + timedelta(hours=1))
        out = lh.changes(later, fixtures2, state, fetched_at=NOW + timedelta(hours=1), provider='pinnapi',
                         data_status='fresh')
        self.assertEqual([(r['market'], r['line']) for r in out], [('AH', '-0.5')])
        # A line that leaves the board is recorded once as withdrawn.
        gone = board(totals={2.5: (1.95, 1.95), 1.5: (1.30, 3.60), 3.5: (3.10, 1.38)})
        rows3, fixtures3 = self.rows(gone, at=NOW + timedelta(hours=2))
        out = lh.changes(rows3, fixtures3, state, fetched_at=NOW + timedelta(hours=2), provider='pinnapi',
                         data_status='fresh')
        self.assertEqual([(r['market'], r['line'], r['status']) for r in out], [('OU', '2.75', 'withdrawn')])
        state = lh.latest_state(first + out)
        self.assertEqual(lh.changes(rows3, fixtures3, state, fetched_at=NOW, provider='pinnapi', data_status=''), [])

    def test_a_main_line_change_is_recorded_even_with_the_same_version(self):
        first, fixtures = self.rows(board())
        payload = board(spreads={-0.5: (1.95, 1.95), -0.25: (1.85, 2.07), -0.75: (2.40, 1.62)})
        for item in payload['events'][0]['periods']['num_0']['spreads'].values():
            item.pop('is_alternate')
        rows, _ = self.rows(payload)
        out = lh.changes(rows, fixtures, lh.latest_state(first), fetched_at=NOW, provider='pinnapi', data_status='')
        self.assertIn(('AH', '-0.5'), [(r['market'], r['line']) for r in out])
        self.assertTrue(next(r for r in out if r['line'] == '-0.5')['main'])

    def test_files_are_deterministic_gzip_and_round_trip(self):
        rows, _ = self.rows(board())
        data = lh.gzip_csv(rows, lh.COLUMNS)
        self.assertEqual(data, lh.gzip_csv(rows, lh.COLUMNS))
        self.assertEqual(data[4:8], b'\0\0\0\0')  # mtime 0
        self.assertNotIn(b'\r\n', gzip.decompress(data))
        path = self.repo / 'x_20261209T100000Z.csv.gz'
        path.write_bytes(data)
        back = lh.read_gzip_csv(path)
        self.assertEqual(len(back), len(rows))
        self.assertEqual(back[0]['main'], '1')
        self.assertEqual(lh.stamp_of(path), NOW)


class RecordTest(LineHistoryCase):
    def test_first_snapshot_is_the_opening_and_an_unchanged_board_writes_no_lines(self):
        pinnapi = KitSession(board())
        drops = Drops(board(), {'drops': []})
        outcome, r = self.run_once(pinnapi, drops)
        self.assertEqual(outcome['outcome'], 'RECORDED')
        self.assertEqual(outcome['new_fixtures'], 1)
        lines = lh.files(self.repo / lh.ROOT)
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0].parent.name, '2026-12')
        tracked = json.loads((self.repo / lh.ROOT / 'tracked.json').read_text(encoding='utf-8'))
        self.assertEqual(len(tracked['fixtures']), 1)
        # The usage line carries the router's kit counts: the shared daily counter.
        record = outcome['usage_record']
        self.assertEqual(record['workflow'], 'line-history')
        self.assertEqual(record['odds_provider']['providers']['pinnapi']['requests_by_utc_day'], {'2026-12-09': 1})
        self.assertEqual(record['odds_provider']['providers']['pinnodds']['requests_by_utc_day'], {'2026-12-09': 1})
        self.assertEqual(record['odds_provider']['providers']['the-odds-api']['requests'], 0)
        clock = Clock(NOW + timedelta(hours=1))
        again, _ = self.run_once(KitSession(board()), Drops(board(), {'drops': []}), clock=clock)
        self.assertEqual(again['rows_recorded'], 0)
        self.assertEqual(again['new_fixtures'], 0)
        self.assertEqual(len(lh.files(self.repo / lh.ROOT)), 1)

    def test_one_board_request_pinnodds_after_pinnapi_fails_never_the_odds_api(self):
        pinnapi = KitSession(board(), response(503, {'error': 'down'}))
        pinnodds = Drops(board(), {'drops': []})
        outcome, r = self.run_once(pinnapi, pinnodds)
        self.assertEqual(outcome['provider'], 'pinnodds')
        self.assertEqual(len(pinnapi.calls), 1)
        self.assertEqual([c['url'].rsplit('/', 1)[-1] for c in pinnodds.calls], ['fixtures', 'drops'])
        self.assertEqual(r.state['the-odds-api'].requests_by_day, {})

    def test_no_board_when_both_kit_providers_fail_or_are_empty(self):
        empty = {'events': [], 'last': 1}
        outcome, r = self.run_once(KitSession(empty), KitSession(board(), response(503, {})))
        self.assertEqual(outcome['outcome'], 'NO_BOARD')
        self.assertEqual(outcome['written'], [])
        self.assertIn('pinnapi: empty', outcome['detail'])
        self.assertEqual(outcome['usage_record']['line_history']['outcome'], 'NO_BOARD')

    def test_no_usage_line_when_no_request_was_made(self):
        with patch.dict(os.environ, {'PINNAPI_API_KEY': '', 'PINNODDS_API_KEY': ''}):
            outcome, _ = self.run_once(KitSession(board()), KitSession(board()))
        self.assertEqual(outcome['outcome'], 'NO_BOARD')
        self.assertNotIn('usage_record', outcome)

    def test_budget_skip_makes_no_request(self):
        records = [{'workflow': 'scheduled-forecasts', 'odds_provider': {'providers': {
            'pinnapi': {'requests': 100, 'requests_by_utc_day': {'2026-12-09': 100}},
            'pinnodds': {'requests': 49, 'requests_by_utc_day': {'2026-12-09': 49}}}}}]
        pinnapi = KitSession(board())
        outcome, _ = self.run_once(pinnapi, records=records)
        self.assertEqual(outcome['outcome'], 'BUDGET_SKIP')
        self.assertEqual(pinnapi.calls, [])
        self.assertNotIn('usage_record', outcome)
        self.assertEqual(outcome['budget']['projected'], 151)

    def test_budget_keeps_room_for_forecast_runs_later_today(self):
        (self.repo / '.github/workflows/scheduled-forecasts.yml').write_text(
            "on:\n  schedule:\n    - cron: '45 5 * * *'\n    - cron: '0 18 * * *'\n", encoding='utf-8')
        records = [{'workflow': 'scheduled-forecasts', 'odds_provider': {'providers': {
            'pinnapi': {'requests': 3, 'requests_by_utc_day': {'2026-12-08': 3}}}}}]
        result = lh.budget(records, NOW, config(), this_run=2, workflows_dir=self.repo / '.github/workflows')
        self.assertEqual((result['used_today'], result['forecast_runs_later_today'], result['forecast_reserve']),
                         (0, 1, 3))
        self.assertTrue(result['within_cap'])
        tight = lh.budget(records, NOW, config(daily_request_cap=4), this_run=2,
                          workflows_dir=self.repo / '.github/workflows')
        self.assertFalse(tight['within_cap'])

    def test_drops_kept_for_tracked_fixtures_and_deduplicated(self):
        drop = {'event_id': int(SPEC['kit_id']), 'market': 'spread', 'period': 0, 'side': 'home', 'points': -0.5,
                'from': 2.08, 'to': 1.98, 'drop_pct': 4.8}
        other = {**drop, 'event_id': 1}
        pinnodds = Drops(board(), {'total': 2, 'drops': [drop, other]})
        outcome, _ = self.run_once(KitSession(board()), pinnodds)
        self.assertEqual(outcome['drops']['new'], 1)
        params = next(c['params'] for c in pinnodds.calls if c['url'].endswith('/api/drops'))
        self.assertEqual(params, {'mode': 'prematch', 'sport_id': 1, 'min_drop_pct': 2, 'max_age_sec': 10800})
        self.assertNotIn('x-portal-apikey', next(c['headers'] for c in pinnodds.calls if c['url'].endswith('drops')))
        again, _ = self.run_once(KitSession(board()), Drops(board(), {'drops': [drop]}),
                                 clock=Clock(NOW + timedelta(minutes=15)))
        self.assertEqual(again['drops']['new'], 0)
        self.assertEqual(len(lh.files(self.repo / lh.ROOT, 'drops')), 1)

    def test_a_failed_drops_request_never_fails_the_run(self):
        outcome, r = self.run_once(KitSession(board()), Drops(board(), {}, drops_status=500))
        self.assertEqual(outcome['outcome'], 'RECORDED')
        self.assertEqual(outcome['drops']['status'], 'error')
        self.assertEqual(r.state['pinnodds'].failures, {'error': 1})


class PlanTest(LineHistoryCase):
    def plan(self, when, kickoffs=(), event='schedule', forecast=()):
        root = self.repo / lh.ROOT
        root.mkdir(parents=True, exist_ok=True)
        (root / 'tracked.json').write_text(json.dumps({'fixtures': [
            {'fixture_key': f'k{i}', 'kickoff_utc': lh.iso(k)} for i, k in enumerate(kickoffs)]}), encoding='utf-8')
        raw = self.repo / 'football_output_v2' / 'raw'
        raw.mkdir(parents=True, exist_ok=True)
        (raw / 'all_leagues_predictions.csv').write_text(
            'league,kickoff_utc\n' + ''.join(f'Premier League,{lh.iso(k)}\n' for k in forecast), encoding='utf-8')
        return lh.plan(self.repo, when, event=event)

    def test_hourly_only_in_the_eight_hours_before_the_days_first_kickoff(self):
        first = NOW.replace(hour=12, minute=30)
        later = [first, first + timedelta(hours=5), first + timedelta(hours=7)]
        self.assertFalse(self.plan(first - timedelta(hours=8, minutes=30), later)['ready'])
        result = self.plan(first - timedelta(hours=8), later)
        self.assertEqual((result['ready'], result['reason'], result['first_kickoff_utc']),
                         (True, 'FIRST_KICKOFF_WITHIN_WINDOW', lh.iso(first)))
        self.assertTrue(self.plan(first - timedelta(minutes=30), later)['ready'])
        # Once the day's first game has kicked off, its later games open no window.
        self.assertFalse(self.plan(first + timedelta(hours=1), later)['ready'])
        # The next day's first kickoff opens its own window, even before midnight.
        early = (NOW + timedelta(days=1)).replace(hour=2, minute=0)
        self.assertTrue(self.plan(NOW.replace(hour=20), later + [early])['ready'])
        self.assertEqual(self.plan(NOW.replace(hour=3))['reason'], 'NO_FIRST_KICKOFF_WITHIN_WINDOW')
        self.assertEqual(self.plan(NOW.replace(hour=3), event='workflow_dispatch')['reason'], 'MANUAL')

    def test_the_latest_forecast_opens_a_window_for_fixtures_not_tracked_yet(self):
        first = NOW.replace(hour=15)
        self.assertFalse(self.plan(first - timedelta(hours=2))['ready'])
        self.assertTrue(self.plan(first - timedelta(hours=2), forecast=[first])['ready'])

    def test_the_plan_step_imports_the_standard_library_only(self):
        code = ("import sys, line_history; line_history.plan('.', event='schedule'); "
                "bad = [m for m in ('pandas', 'numpy', 'requests', 'scipy') if m in sys.modules]; "
                "print(bad); raise SystemExit(1 if bad else 0)")
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, capture_output=True, text=True,
                                stdin=subprocess.DEVNULL)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_workflow_decides_before_installing_and_never_names_the_odds_api(self):
        source = (ROOT / '.github/workflows/line-history.yml').read_text(encoding='utf-8')
        self.assertLess(source.index('line_history.py plan'), source.index('pip install'))
        self.assertIn("cron: '0 * * * *'", source)
        self.assertNotIn('THE_ODDS_API', source)


class DerivedTableTest(LineHistoryCase):
    def setUp(self):
        super().setUp()
        self.root = self.repo / lh.ROOT

    def snapshot(self, payload, at, drops=()):
        rows, fixtures = self.rows(payload, at=at)
        state = lh.latest_state(lh.history(self.root, until=at + timedelta(seconds=1)))
        changed = lh.changes(rows, fixtures, state, fetched_at=at, provider='pinnapi', data_status='fresh')
        if changed:
            lh.write_bytes(lh.snapshot_path(self.root, at), lh.gzip_csv(changed, lh.COLUMNS))
        if drops:
            lh.write_bytes(lh.snapshot_path(self.root, at, 'drops'),
                           lh.gzip_csv(lh.drop_rows({'drops': list(drops)}, fixtures, fetched_at=at, provider='pinnodds'),
                                       lh.DROP_COLUMNS))
        return fixtures

    def test_opening_freeze_latest_moves_shifts_and_drops(self):
        t0, t1, t2 = NOW, NOW + timedelta(hours=10), NOW + timedelta(hours=20)
        fixtures = self.snapshot(board(), t0)
        self.snapshot(board(ml=(1.95, 3.60, 3.90)), t1)
        moved = board(ml=(1.80, 3.80, 4.40),
                      spreads={-0.5: (1.95, 1.95), -0.25: (1.70, 2.25), -0.75: (2.20, 1.72)})
        for item in moved['events'][0]['periods']['num_0']['spreads'].values():
            item['is_alternate'] = item['hdp'] != -0.5
        drop = {'event_id': int(SPEC['kit_id']), 'market': 'moneyline', 'period': 0, 'side': 'home', 'from': 1.95,
                'to': 1.80, 'drop_pct': 7.7}
        self.snapshot(moved, t2, drops=[drop])
        # One archived forecast run, generated between t0 and t1 (the freeze).
        snaps = self.repo / 'snapshots' / 'abc'
        snaps.mkdir(parents=True)
        generated = NOW + timedelta(hours=5)
        (snaps / 'metadata.json').write_text(json.dumps({'generated_at_utc': lh.iso(generated),
                                                         'captured_at_utc': lh.iso(generated)}), encoding='utf-8')
        (snaps / 'predictions.csv').write_text(
            'league,home_team,away_team,kickoff_utc\nPremier League,Arsenal,Chelsea,' + fixtures[0]['kickoff_utc']
            + '\n', encoding='utf-8')
        table = lh.derive(self.root, NOW + timedelta(hours=21), snapshots=self.repo / 'snapshots')
        home = next(r for r in table if r['market'] == '1X2' and r['selection'] == 'home')
        self.assertEqual((home['opening_price'], home['freeze_price'], home['latest_price']), (2.10, 2.10, 1.80))
        self.assertEqual(home['freeze_at_utc'], lh.iso(generated))
        open_fair = lh.fair_shares({'status': 'quoted', 'market': '1X2', 'home': 2.10, 'draw': 3.50, 'away': 3.60})
        last_fair = lh.fair_shares({'status': 'quoted', 'market': '1X2', 'home': 1.80, 'draw': 3.80, 'away': 4.40})
        mid_fair = lh.fair_shares({'status': 'quoted', 'market': '1X2', 'home': 1.95, 'draw': 3.60, 'away': 3.90})
        self.assertAlmostEqual(home['move_since_open_points'], 100 * (last_fair['home'] - open_fair['home']), 2)
        # Last 6 hours: from the price in force 6 hours before the latest (t1's) to the latest.
        self.assertAlmostEqual(home['move_recent_points'], 100 * (last_fair['home'] - mid_fair['home']), 2)
        self.assertEqual(home['drops'], 1)
        ah = next(r for r in table if r['market'] == 'AH')
        self.assertEqual(ah['main_line_shifts'], 1)  # -0.25 to -0.5
        ou = next(r for r in table if r['market'] == 'OU')
        self.assertEqual(ou['main_line_shifts'], 0)
        summary = lh.weekly_summary(table, NOW - timedelta(days=2), NOW + timedelta(days=5), self.root)
        self.assertEqual((summary['fixtures'], summary['ah_main_line_shifts'], summary['drops']), (1, 1, 1))
        self.assertTrue(any('## Price history' == line for line in lh.report_lines(summary)))
        path = lh.write_derived(self.repo / 'out.csv', table)
        self.assertEqual(path.read_text(encoding='utf-8').splitlines()[0].split(','), list(lh.DERIVED_COLUMNS))

    def test_rows_after_the_clock_are_never_read(self):
        self.snapshot(board(), NOW)
        self.snapshot(board(ml=(1.80, 3.80, 4.40)), NOW + timedelta(hours=3))
        table = lh.derive(self.root, NOW + timedelta(hours=1))
        home = next(r for r in table if r['market'] == '1X2' and r['selection'] == 'home')
        self.assertEqual(home['latest_price'], 2.10)


class HeadsUpTest(LineHistoryCase):
    def test_opening_prices_read_as_a_forecast_and_only_before_the_clock(self):
        import master_heads_up
        import weak_links
        root = self.repo / lh.ROOT
        fixtures = None
        for at, spreads in ((NOW, SPEC['spreads']),
                            (NOW + timedelta(hours=2), {-0.5: (1.90, 2.00), -0.25: (1.70, 2.25), -0.75: (2.40, 1.62)})):
            rows, fixtures = self.rows(board(spreads=spreads), at=at)
            state = lh.latest_state(lh.history(root, until=at + timedelta(seconds=1)))
            lh.write_bytes(lh.snapshot_path(root, at), lh.gzip_csv(
                lh.changes(rows, fixtures, state, fetched_at=at, provider='pinnapi', data_status=''), lh.COLUMNS))
        key = fixtures[0]['fixture_key']
        import pandas as pd
        opened = master_heads_up.recorded_openings({key}, pd.Timestamp(NOW + timedelta(hours=3)), root)
        self.assertEqual(opened[key]['opened_at_utc'], lh.iso(NOW))
        share = master_heads_up.fair_share(opened[key], 'Asian Handicap', 'home', -0.5)
        self.assertAlmostEqual(share, weak_links._power([2.08, 1.84])[0])  # the opening pair, not the later one
        self.assertEqual(master_heads_up.recorded_openings({key}, pd.Timestamp(NOW), root), {})
        self.assertEqual(master_heads_up.recorded_openings({key}, pd.Timestamp(NOW), self.repo / 'missing'), {})


class KitBoardTest(LineHistoryCase):
    def test_a_429_blocks_the_provider_and_the_board_comes_from_the_next(self):
        pinnapi = KitSession(board(), response(429, {'window': 'minute'}, headers={'Retry-After': '30'}))
        r = router(pinnapi, KitSession(board()))
        provider, payload, status, _ = r.kit_board()
        self.assertEqual(provider, 'pinnodds')
        self.assertIsNotNone(r.state['pinnapi'].blocked_until)
        self.assertEqual(r.summary()['switches'][0]['to'], 'pinnodds')

    def test_data_status_header_is_returned(self):
        session = KitSession(board(), response(200, board(), headers={'X-Data-Status': 'stale'}))
        provider, _, status, _ = router(session, KitSession(board())).kit_board()
        self.assertEqual((provider, status), ('pinnapi', 'stale'))
