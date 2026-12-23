"""Pinnacle price history: a recorder of every line's price over time (recording and reporting only).

Its readers are the weekly report's "Price history" section and the master Heads-up's price movement, which prefers the
recorded opening price and falls back to archived forecast snapshots as before. The run freezes that movement for every
nominated offer before the master is chosen; it is recorded with each pick, and the weekly report grades the picks that
drifted against the bet beside the rest. From 19 to 22 Dec 2026 the master and Lucky_Picks skipped such offers; both
skips are off (master_shortlist_config.json price_drift, lucky-picks-v13; docs/plan.md Decisions, "No price-drift skip,
no fill below 0.75"). Nothing that decides a forecast, a list, a rank, a label or a grade reads it.

One run (`record`, `.github/workflows/line-history.yml`):

1. ONE kit board request through the odds-provider router (`OddsProviderRouter.kit_board`: pinnapi, then pinnodds;
   never The Odds API), with the same daily counts, Retry-After blocks and switches as every other routed request.
2. Fixtures in the configured leagues (domestic, UCL, UEL) kicking off within `lookahead_days` (7) are kept. One row
   per line: 1X2, every Asian handicap line (the home handicap), every goal line; prices, max limit, version stamp,
   main flag, fetch time, provider and the board's X-Data-Status.
3. A row unchanged since the line's previous snapshot is skipped: the same prices, limit and main flag. The version
   stamp is recorded (each line's own when the board gives one, else the event's change stamp `last`) but not
   compared, because the full board carries one stamp per event, which moves whenever any of its lines moves. A line
   that leaves the board while its fixture is still on it is recorded once as `withdrawn`. The first snapshot that sees
   a fixture is its recorded opening price; a line first offered later opens at its own first snapshot.
4. One request to pinnodds `/api/drops` (prematch, soccer, drops of 2% or more in the last 3 hours): drops of tracked
   fixtures, de-duplicated against the last two days, in `drops/`. A failed drops request never fails the run.
5. The daily request counter is the committed usage log (`odds_api_usage.LOG`), shared with the forecast and closing
   runs: every run appends its `odds_provider` block there, as they do, so each sees the others' requests. A run is
   skipped, before any request, when today's projected kit requests (made so far today by every workflow, plus this
   run's, plus the forecast runs still scheduled today at their median) would pass `daily_request_cap` (150).

Storage (football_output_v2/line_history/, committed; deterministic gzip, LF):
    <YYYY-MM>/lines_<YYYYMMDDTHHMMSSZ>.csv.gz   one file per snapshot that changed something (COLUMNS)
    drops/<YYYY-MM>/drops_<stamp>.csv.gz        new drops only (DROP_COLUMNS)
    tracked.json                                the fixtures on the board within the look-ahead, with kickoffs, which
                                                the workflow's plan step reads (standard library only) with the latest
                                                forecast's kickoffs to decide whether an hourly start records
    coverage_log.jsonl                          expected vs recorded snapshots per closed window (90 days)

Schedule (Paul, 9 Dec 2026; window to the last kickoff 14 Dec 2026): one snapshot an hour inside each UTC day's
window, from 8 hours before its first kickoff (`hours_before_first_kickoff`) until its last kickoff (`day_windows`),
decided before any dependency is installed. GitHub drops most scheduled starts, so a run that ends with the next hour
inside a window starts that hour's run itself (the relay, as the closing collector's, #314; it waits for the hour), and
since 15 Dec 2026 a run that ends with the next window opening within 24 hours starts a waiting hop: a relay run that
waits up to 70 minutes, makes no provider request before the window, and starts the next hop until the window opens.
The forecast and closing-odds workflows start a run (`start`) when a window is open or opens within 24 hours and no
line-history run is queued, waiting or running; the hourly schedule stays as a backup; a failed run is retried once.
One snapshot per hour slot: the concurrency group serialises runs and a start whose slot already holds a recorded
snapshot (usage log) is skipped.

Record-only leagues (23 Dec 2026; config `record_only`): leagues whose prices are recorded and nothing else, Segunda and
Serie B, for the check in evaluation/segunda_serie_b_prices/rule.md. Their rows go to `record_only/` below, never to the
files above, so no reader of the line history (weekly report, Heads-up, CLV scoreboard, coverage and missing-match
alarms) sees them; no other module may read that folder. In an hour today's leagues record anyway they come from the same
board, at no extra request. An hour only they need makes one board request and no drops request, and only when the cap
still leaves room for everything today's leagues may ask for that day (`record_only_budget`); it writes nothing to
today's files. Names stay as Pinnacle spells them (no alias), and a match is refused rather than recorded when a reserve
side could be taken for its first team (`refused`). `python line_history.py record-only` prints counts, never a price.
    record_only/<YYYY-MM>/lines_<stamp>.csv.gz, record_only/tracked.json   as above, for these leagues alone

Coverage (`coverage_log.jsonl`, report only): each closed window's expected and recorded hourly snapshots, one line per
UTC day, trimmed to 90 days. LINE HISTORY COVERAGE LOW (pipeline_health.json and the weekly report) when under 80% of
the snapshots expected in the windows closed in the last 7 days were recorded; nothing expected, no alert.

The derived table (`derive`, report only): per fixture and selection, the opening price, the price at the forecast
freeze (the latest archived forecast run generated before kickoff), the latest price, the move since opening and in
the last 6 hours (margin-free probability points, power method), main-line step shifts and the drop count.

No key value, URL with a key, or response text is ever stored. Standard library only at import time, so the plan step
runs before dependencies are installed.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

CONFIG = Path(__file__).with_name('line_history_config.json')
SCHEMA = 'line-history-config-v1'
VERSION = 'line-history-v1'
ROOT = Path('football_output_v2') / 'line_history'
TRACKED = 'tracked.json'
WORKFLOW = 'line-history'
FORECAST_WORKFLOW = 'scheduled-forecasts'
# How far ahead a window starts its chain, and the longest one relay run waits (the workflow's 4200-second wait).
START_LEAD, HOP = timedelta(hours=24), timedelta(minutes=70)

# The record-only leagues' own folder under ROOT, the scope of an hour only they need, and that run's outcome (never
# RECORDED, which marks an hour as recorded for today's leagues).
RECORD_ONLY, RECORD_ONLY_SCOPE, RECORD_ONLY_RUN = 'record_only', 'record-only', 'RECORD_ONLY'
RECORD_ONLY_WINDOW = 'RECORD_ONLY_WINDOW'
# How providers mark a club's reserve side: "Real Sociedad II", "Barcelona B".
RESERVE_SIDE = re.compile(r'\s+(?:II|III|B|C|2|3|Reserves?|U-?\d{2})$', re.IGNORECASE)

ONE_X_TWO, AH, OU = '1X2', 'AH', 'OU'
QUOTED, WITHDRAWN = 'quoted', 'withdrawn'
PRICES = ('home', 'draw', 'away', 'over', 'under')
COLUMNS = ('fixture_key', 'league_key', 'kickoff_utc', 'provider_event_id', 'home_team', 'away_team', 'market', 'line',
           'status', 'home', 'draw', 'away', 'over', 'under', 'max_limit', 'main', 'version', 'fetched_at_utc',
           'provider', 'data_status', 'recorder')
DROP_COLUMNS = ('drop_key', 'fixture_key', 'league_key', 'kickoff_utc', 'provider_event_id', 'market', 'period', 'side',
                'points', 'from_price', 'to_price', 'drop_pct', 'dropped_at_utc', 'fetched_at_utc', 'provider')
# Selections per market, and the prices each margin-free share is computed from.
SELECTIONS = {ONE_X_TWO: ('home', 'draw', 'away'), AH: ('home', 'away'), OU: ('over', 'under')}
DERIVED_COLUMNS = ('fixture_key', 'league_key', 'kickoff_utc', 'home_team', 'away_team', 'market', 'line', 'selection',
                   'opening_price', 'opening_at_utc', 'freeze_price', 'freeze_at_utc', 'latest_price', 'latest_at_utc',
                   'opening_fair', 'freeze_fair', 'latest_fair', 'move_since_open_points', 'move_recent_points',
                   'main_line_shifts', 'drops')
USER_AGENT = 'football-value-pipeline/2.0 (+research; line-history)'


# --- configuration -----------------------------------------------------------------------------------------------

def load_config(path: Path | str | None = None) -> dict:
    """The recorder's settings; refuses a file that leaves a rule out rather than guessing it."""
    path = Path(CONFIG if path is None else path)
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('schema') != SCHEMA:
        raise ValueError(f'{path}: schema must be {SCHEMA}')
    for key in ('enabled', 'leagues', 'lookahead_days', 'hours_before_first_kickoff', 'daily_request_cap', 'drops',
                'derived', 'rebuild_days', 'record_only'):
        if key not in data:
            raise ValueError(f'{path}: missing {key}')
    if not isinstance(data['enabled'], bool):
        raise ValueError(f'{path}: enabled must be true or false')
    cap = data['daily_request_cap']
    if isinstance(cap, bool) or not isinstance(cap, int) or cap < 1:
        raise ValueError(f'{path}: daily_request_cap must be a positive whole number')
    if not 0 < float(data['hours_before_first_kickoff']) <= 24:
        raise ValueError(f'{path}: hours_before_first_kickoff must be in (0, 24]')
    if not 0 < float(data['lookahead_days']) <= 14:
        raise ValueError(f'{path}: lookahead_days must be in (0, 14]')
    if not data['leagues'] or not isinstance(data['leagues'], list):
        raise ValueError(f'{path}: leagues must list league keys')
    extra = data['record_only']
    if not isinstance(extra, dict) or not isinstance(extra.get('enabled'), bool) or not isinstance(
            extra.get('leagues'), dict):
        raise ValueError(f'{path}: record_only needs enabled (true or false) and leagues')
    for key, spec in extra['leagues'].items():
        if key in data['leagues']:
            raise ValueError(f'{path}: {key} is record-only and must not be in leagues')
        if not spec.get('name') or not spec.get('pinnacle_league_names') or spec.get('first_team_league') not in data[
                'leagues']:
            raise ValueError(f'{path}: record_only {key} needs name, pinnacle_league_names and a recorded '
                             'first_team_league')
    return data


def record_only_leagues(config: Mapping) -> Dict[str, dict]:
    """The leagues whose prices are recorded and nothing else, {} when that is switched off."""
    extra = config.get('record_only') or {}
    return dict(extra.get('leagues') or {}) if extra.get('enabled') else {}


# --- time and number helpers ---------------------------------------------------------------------------------------

def utc(value: Any) -> Optional[datetime]:
    if value in (None, '') or isinstance(value, bool):
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, (int, float)):
        if not math.isfinite(float(value)):
            return None
        return datetime.fromtimestamp(float(value) / (1000.0 if float(value) > 1e11 else 1.0), timezone.utc)
    try:
        stamp = datetime.fromisoformat(str(value).strip().replace('Z', '+00:00'))
    except ValueError:
        return None
    return (stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def iso(value: Optional[datetime]) -> str:
    return '' if value is None else value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace(
        '+00:00', 'Z')


def number(value: Any) -> Optional[float]:
    if value is None or isinstance(value, bool) or value == '':
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out + 0.0 if math.isfinite(out) else None


def price(value: Any) -> Optional[float]:
    out = number(value)
    return out if out is not None and out > 1.0 else None


def text(value: Optional[float]) -> str:
    """A number as the files store it: shortest exact form, '' for missing."""
    if value is None:
        return ''
    value = float(value) + 0.0
    return str(int(value)) if value.is_integer() else repr(value)


def line_text(value: Optional[float]) -> str:
    return '' if value is None else f'{float(value) + 0.0:g}'


def version_text(value: Any) -> str:
    if value is None or isinstance(value, bool):
        return ''
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    out = str(value).strip()
    return out[:40] if re.fullmatch(r'[A-Za-z0-9_.:-]+', out or '-') and out else ''


# --- the plan step (standard library only, before dependencies) ----------------------------------------------------

def tracked_kickoffs(root: Path) -> List[datetime]:
    try:
        data = json.loads((root / TRACKED).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    out = []
    for item in data.get('fixtures') or [] if isinstance(data, dict) else []:
        kick = utc(item.get('kickoff_utc')) if isinstance(item, dict) else None
        if kick is not None:
            out.append(kick)
    return out


def forecast_kickoffs(repo: Path) -> List[datetime]:
    """Kickoffs in the latest forecast run (all_leagues_predictions.csv), so a fixture the recorder has not seen yet
    still opens a window. Standard library only; an unreadable file is no kickoff."""
    try:
        from prediction_runs import resolve_raw
        path = resolve_raw(Path(repo) / 'football_output_v2' / 'raw') / 'all_leagues_predictions.csv'
        csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
        with path.open(encoding='utf-8-sig', newline='') as handle:
            return [k for k in (utc(row.get('kickoff_utc')) for row in csv.DictReader(handle)) if k is not None]
    except (OSError, ValueError, csv.Error):
        return []


def floor_hour(value: datetime) -> datetime:
    return value.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)


def day_windows(kickoffs: Iterable[datetime], config: Optional[Mapping] = None) -> List[dict]:
    """One recording window per UTC day with a kickoff: from `hours_before_first_kickoff` (8) hours before the day's
    first kickoff until its last kickoff. Its hour slots are the UTC hours that overlap it (a window opening at 02:30
    has the 02:00 slot; one whose last kickoff is 20:30 has the 20:00 slot, one ending at 20:00 does not)."""
    config = dict(config or load_config())
    lead = timedelta(hours=float(config['hours_before_first_kickoff']))
    days: Dict[str, List[datetime]] = {}
    for kick in kickoffs:
        kick = kick.astimezone(timezone.utc)
        days.setdefault(kick.date().isoformat(), []).append(kick)
    out = []
    for day in sorted(days):
        first, last = min(days[day]), max(days[day])
        opens = first - lead
        slots, slot = [], floor_hour(opens)
        while slot < last:
            slots.append(slot)
            slot += timedelta(hours=1)
        out.append({'day': day, 'first_kickoff': first, 'last_kickoff': last, 'opens': opens, 'slots': slots})
    return out


def window_at(windows: Iterable[Mapping], clock: datetime) -> Optional[Mapping]:
    """The window this moment records for: its hour slot is one of the window's and its last kickoff is still ahead."""
    slot = floor_hour(clock)
    for window in windows:
        if slot in window['slots'] and clock < window['last_kickoff']:
            return window
    return None


def recorded_slots(records: Iterable[Mapping]) -> set:
    """Hour slots (UTC) holding a recorded snapshot: line-history usage lines whose run recorded a board."""
    out = set()
    for record in records:
        if not isinstance(record, Mapping) or record.get('workflow') != WORKFLOW:
            continue
        block = record.get('line_history') if isinstance(record.get('line_history'), Mapping) else {}
        when = utc(block.get('fetched_at_utc'))
        if block.get('outcome') == 'RECORDED' and when is not None:
            out.add(floor_hour(when))
    return out


def record_only_slots(records: Iterable[Mapping]) -> set:
    """Hour slots (UTC) in which a run recorded the record-only leagues, in an hour of today's leagues or of their own."""
    out = set()
    for record in records:
        block = record.get('line_history') if isinstance(record, Mapping) else None
        extra = block.get('record_only') if isinstance(block, Mapping) else None
        when = utc(block.get('fetched_at_utc')) if isinstance(block, Mapping) else None
        if isinstance(extra, Mapping) and extra.get('outcome') == 'RECORDED' and when is not None:
            out.add(floor_hour(when))
    return out


def record_only_windows(repo: Path | str, config: Mapping) -> List[dict]:
    """The record-only leagues' own windows (`day_windows` on their tracked kickoffs), [] when switched off."""
    if not record_only_leagues(config):
        return []
    return day_windows(tracked_kickoffs(Path(repo) / ROOT / RECORD_ONLY), config)


def read_usage(repo: Path) -> List[dict]:
    from odds_api_usage import read_log  # standard library only
    return read_log(repo)


def known_kickoffs(repo: Path) -> List[datetime]:
    """The kickoffs that open windows: the fixtures the recorder tracks and the latest forecast run's."""
    return tracked_kickoffs(Path(repo) / ROOT) + forecast_kickoffs(Path(repo))


def run_kind(event: str, relay_of: str = '', retry_of: str = '') -> str:
    if relay_of:
        return 'relay'
    if retry_of:
        return 'retry'
    return 'manual' if event == 'workflow_dispatch' else 'schedule'


def plan(repo: Path | str = '.', clock: Optional[datetime] = None, *, event: str = 'schedule', relay_of: str = '',
         retry_of: str = '', config: Optional[Mapping] = None, records: Optional[Sequence[Mapping]] = None,
         kickoffs: Optional[Sequence[datetime]] = None) -> dict:
    """Whether this start records: only inside a day's window (8 hours before the UTC day's first kickoff until its
    last kickoff; `day_windows`), from the fixtures the recorder tracks (tracked.json) and the latest forecast run, and
    only once per hour slot (a scheduled backup start after a relay run, or a retry of a run that had already recorded,
    skips). A plain manual start always records. No request, no dependency; the request budget is checked later.
    Outside today's leagues' window, an hour inside the record-only leagues' own window records them alone."""
    clock = (clock or datetime.now(timezone.utc)).astimezone(timezone.utc)
    config = dict(config or load_config())
    repo = Path(repo)
    kind = run_kind(event, relay_of, retry_of)
    kickoffs = list(known_kickoffs(repo) if kickoffs is None else kickoffs)
    windows = day_windows(kickoffs, config)
    window = window_at(windows, clock)
    later = [w for w in windows if w['last_kickoff'] > clock and w is not window]
    records = list(read_usage(repo) if records is None else records)
    slot_done = floor_hour(clock) in recorded_slots(records)
    extra = window_at(record_only_windows(repo, config), clock) if window is None else None
    if extra is not None:
        slot_done = floor_hour(clock) in record_only_slots(records)
    if not config['enabled']:
        ready, reason = False, 'DISABLED'
    elif kind == 'manual':
        ready, reason = True, 'MANUAL'
    elif window is None and extra is None:
        ready, reason = False, 'OUTSIDE_WINDOW'
    elif slot_done:
        ready, reason = False, 'SLOT_ALREADY_RECORDED'
    elif window is None:
        ready, reason = True, RECORD_ONLY_WINDOW
    else:
        ready, reason = True, 'INSIDE_WINDOW'
    return {'checked_at_utc': iso(clock), 'ready': ready, 'reason': reason, 'kind': kind,
            'slot_utc': iso(floor_hour(clock)), 'known_kickoffs': len(kickoffs),
            'window_day': window['day'] if window else '',
            'window_opens_utc': iso(window['opens']) if window else '',
            'window_last_kickoff_utc': iso(window['last_kickoff']) if window else '',
            'next_window_opens_utc': iso(min(w['opens'] for w in later)) if later else ''}


def upcoming_window(windows: Iterable[Mapping], clock: datetime) -> Optional[Mapping]:
    """The next window that has not reached its first hour slot and opens within `START_LEAD` (24 hours), else None."""
    ahead = [w for w in windows if w['slots'][0] > clock and w['opens'] - clock <= START_LEAD]
    return min(ahead, key=lambda w: w['opens']) if ahead else None


def next_relay(repo: Path | str, clock: datetime, config: Optional[Mapping] = None,
               kickoffs: Optional[Sequence[datetime]] = None) -> Optional[datetime]:
    """The relay's hand-off: when the run started now waits until. The next hour slot when it lies inside a window;
    else, when a window opens within 24 hours, its first hour slot or `HOP` (70 minutes) from now, whichever is sooner
    (a waiting hop: before the window that run records nothing and hands off again); else None. From the kickoffs on
    disk after this run (its own tracked.json included)."""
    config = dict(config or load_config())
    if not config['enabled']:
        return None
    slot = floor_hour(clock) + timedelta(hours=1)
    windows = day_windows(known_kickoffs(Path(repo)) if kickoffs is None else kickoffs, config)
    windows += record_only_windows(repo, config)
    if window_at(windows, slot) is not None:
        return slot
    window = upcoming_window(windows, clock)
    return None if window is None else min(window['slots'][0], clock.replace(microsecond=0) + HOP)


def start(repo: Path | str, clock: datetime, *, config: Optional[Mapping] = None,
          kickoffs: Optional[Sequence[datetime]] = None, runner=None) -> dict:
    """Start the chain from another workflow (forecast and closing odds): dispatch one line-history run when a window is
    open or opens within 24 hours and no line-history run is queued, waiting or running. The run is a relay
    (`relay_of`), so outside the window it records nothing and only hands off. Makes no provider request, and a GitHub
    fault is reported, never raised: the calling workflow's own work is done."""
    config = dict(config or load_config())
    runner = runner or subprocess.run
    windows = day_windows(known_kickoffs(Path(repo)) if kickoffs is None else kickoffs, config)
    windows += record_only_windows(repo, config)
    window = window_at(windows, clock) or upcoming_window(windows, clock)
    out = {'checked_at_utc': iso(clock), 'window_day': window['day'] if window else '',
           'window_opens_utc': iso(window['opens']) if window else '', 'started': False}
    if not config['enabled'] or window is None:
        return {**out, 'reason': 'NO_WINDOW_WITHIN_24_HOURS' if config['enabled'] else 'DISABLED'}
    target = ['--repo', os.getenv('GITHUB_REPOSITORY', '')]
    gh = lambda *args: runner(['gh', *args], check=True, capture_output=True, text=True, timeout=60).stdout
    try:
        runs = json.loads(gh('run', 'list', '--workflow', f'{WORKFLOW}.yml', *target, '--limit', '20',
                             '--json', 'databaseId,status'))
        active = [r['databaseId'] for r in runs if r['status'] != 'completed']
        if active:
            return {**out, 'reason': 'RUN_ALREADY_ACTIVE', 'active_runs': active}
        gh('workflow', 'run', f'{WORKFLOW}.yml', *target, '--ref', 'main',
           '-f', f"relay_of={os.getenv('GITHUB_RUN_ID') or 'start'}")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        detail = ' '.join(str(getattr(error, 'stderr', None) or error).split())[:300]
        return {**out, 'reason': 'GITHUB_FAILED', 'detail': detail}
    return {**out, 'started': True, 'reason': 'STARTED'}


def write_outputs(values: Mapping[str, Any]) -> None:
    path = os.getenv('GITHUB_OUTPUT')
    if path:
        with open(path, 'a', encoding='utf-8') as handle:
            for key, value in values.items():
                handle.write(f"{key}={str(value).lower() if isinstance(value, bool) else value}\n")


def write_step_summary(lines: Iterable[str]) -> None:
    path = os.getenv('GITHUB_STEP_SUMMARY')
    if path:
        with open(path, 'a', encoding='utf-8') as handle:
            handle.write('\n'.join(lines) + '\n')


# --- the shared daily request counter ------------------------------------------------------------------------------

def kit_requests_on(records: Iterable[Mapping], day: str) -> int:
    """Kit requests (pinnapi and pinnodds) every logged run made on one UTC day: the shared daily counter."""
    total = 0
    for record in records:
        block = record.get('odds_provider') if isinstance(record, Mapping) else None
        for name, item in ((block or {}).get('providers') or {}).items():
            if name != 'the-odds-api' and isinstance(item, Mapping):
                total += int((item.get('requests_by_utc_day') or {}).get(day) or 0)
    return total


def _median(values: Sequence[float]) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    middle = len(ordered) // 2
    return float(ordered[middle]) if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2.0


def scheduled_starts_after(clock: datetime, workflow: str, directory: Path) -> int:
    """Scheduled starts of a workflow later today (UTC), from its cron lines."""
    from odds_provider import CRON, _cron_values
    try:
        source = (Path(directory) / f'{workflow}.yml').read_text(encoding='utf-8')
    except OSError:
        return 0
    now = clock.hour * 60 + clock.minute
    starts = set()
    for line in CRON.findall(source):
        fields = line.split()
        if len(fields) == 5:
            starts |= {h * 60 + m for h in _cron_values(fields[1], 0, 23) for m in _cron_values(fields[0], 0, 59)}
    return sum(1 for s in starts if s > now)


def budget(records: Sequence[Mapping], clock: datetime, config: Mapping, *, this_run: int,
           workflows_dir: Path) -> dict:
    """Today's projected kit requests against the cap: used so far by every workflow (the usage log), this run's own
    requests, and the forecast runs still scheduled today at their median routed requests (at least one each)."""
    day = clock.date().isoformat()
    used = kit_requests_on(records, day)
    forecast_runs = [r for r in records if isinstance(r, Mapping) and r.get('workflow') == FORECAST_WORKFLOW
                     and isinstance(r.get('odds_provider'), Mapping)]
    per_forecast = max(1.0, _median([sum(int((i or {}).get('requests') or 0) for n, i in
                                         (r['odds_provider'].get('providers') or {}).items()
                                         if n != 'the-odds-api' and isinstance(i, Mapping))
                                     for r in forecast_runs]))
    later = scheduled_starts_after(clock, FORECAST_WORKFLOW, workflows_dir)
    reserve = math.ceil(per_forecast * later)
    projected = used + this_run + reserve
    cap = int(config['daily_request_cap'])
    return {'day': day, 'used_today': used, 'this_run': this_run, 'forecast_runs_later_today': later,
            'forecast_reserve': reserve, 'projected': projected, 'cap': cap, 'within_cap': projected <= cap}


def record_only_budget(records: Sequence[Mapping], clock: datetime, config: Mapping, *, windows: Iterable[Mapping],
                       workflows_dir: Path) -> dict:
    """Whether an hour only the record-only leagues need may ask for a board: today's leagues come first. On top of
    `budget`, everything they may still ask for this UTC day is set aside: the hours of their own windows not recorded
    yet (a board and a drops request each), and the forecast and closing runs up to their busiest day in the log."""
    from odds_provider import CLOSING_WORKFLOW
    base = budget(records, clock, config, this_run=1, workflows_dir=workflows_dir)
    day = base['day']
    spent: Dict[str, Dict[str, int]] = {FORECAST_WORKFLOW: {}, CLOSING_WORKFLOW: {}}
    for record in records:
        block = record.get('odds_provider') if isinstance(record, Mapping) else None
        if isinstance(block, Mapping) and record.get('workflow') in spent:
            for name, item in (block.get('providers') or {}).items():
                if name != 'the-odds-api' and isinstance(item, Mapping):
                    days = spent[record['workflow']]
                    for when, count in (item.get('requests_by_utc_day') or {}).items():
                        days[when] = days.get(when, 0) + int(count or 0)
    left = {name: max([0, *days.values()]) - days.get(day, 0) for name, days in spent.items()}
    done, now = recorded_slots(records), floor_hour(clock)
    hours = {s for w in windows for s in w['slots'] if s >= now and s.date().isoformat() == day and s not in done}
    kept = {'forecast_reserve': max(base['forecast_reserve'], left[FORECAST_WORKFLOW]),
            'closing_reserve': left[CLOSING_WORKFLOW],
            'line_history_reserve': len(hours) * (1 + int(bool(config['drops'].get('enabled'))))}
    projected = base['used_today'] + base['this_run'] + sum(kept.values())
    return {**base, **kept, 'projected': projected, 'within_cap': projected <= base['cap']}


# --- rows from one kit board -------------------------------------------------------------------------------------

def fixture_key(league_name: str, home: str, away: str, kickoff_utc: str) -> str:
    """performance_tracking.fixture_key's formula, so a row joins the forecasts, picks and grades."""
    from odds_provider import team_key
    return '|'.join((str(league_name).strip(), team_key(home), team_key(away), str(kickoff_utc)[:10]))


def league_names() -> Dict[str, str]:
    import league_registry
    return {key: league_registry.get(key).name for key in league_registry.keys()}


def _main_line(lines: List[dict], first: str, second: str) -> Optional[float]:
    """The main line as the adapter marks it (odds_provider._main_flags): the provider's own flag, otherwise the most
    balanced pair, ties to the higher limit and then the lower line."""
    from odds_provider import _main_flags
    copies = [{'line': x['line'], first: x[first], second: x[second], '_alternate': x.get('_alternate'),
               '_max': x.get('max_limit')} for x in lines]
    _main_flags(copies, first, second)
    return next((x['line'] for x in copies if x.get('main')), None)


def _pairs(block: Any, line_key: str, first: str, second: str, fallback_version: str) -> List[dict]:
    from odds_provider import _alternate_flag
    values = block.values() if isinstance(block, dict) else block if isinstance(block, list) else []
    out, seen = [], set()
    for item in values:
        if not isinstance(item, dict):
            continue
        line, a, b = number(item.get(line_key)), price(item.get(first)), price(item.get(second))
        if line is None or a is None or b is None or line in seen:
            continue
        seen.add(line)
        out.append({'line': line, first: a, second: b, 'max_limit': number(item.get('max')),
                    'version': version_text(item.get('version')) or fallback_version,
                    '_alternate': _alternate_flag(item)})
    out.sort(key=lambda x: x['line'])
    return out


def board_rows(payload: Any, *, provider: str, data_status: Optional[str], fetched_at: datetime,
               config: Mapping, leagues: Mapping[str, Mapping], aliases: Mapping[str, Mapping[str, str]],
               names: Optional[Mapping[str, str]] = None) -> Tuple[List[dict], List[dict]]:
    """(rows, fixtures) for every prematch fixture on the board kicking off within the look-ahead, in the leagues this
    recorder keeps (config) as the odds-provider config maps them to Pinnacle (`leagues`, the router's). Child events
    (corners, specials) are never fixtures."""
    from odds_provider import _kit_period, canonical_name, kit_events, league_of
    names = dict(names or league_names())
    wanted = set(config['leagues'])
    leagues = {k: v for k, v in leagues.items() if k in wanted}
    horizon = fetched_at + timedelta(days=float(config['lookahead_days']))
    base = {'fetched_at_utc': iso(fetched_at), 'provider': provider, 'data_status': data_status or '',
            'recorder': VERSION}
    rows, fixtures = [], []
    for event in kit_events(payload):
        if event.get('parent_id') or event.get('event_type') not in (None, 'prematch'):
            continue
        key = league_of(event, leagues)
        kickoff = utc(event.get('starts') if event.get('starts') is not None else event.get('start_ts'))
        if key is None or kickoff is None or not fetched_at < kickoff <= horizon:
            continue
        if not event.get('home') or not event.get('away') or event.get('event_id') in (None, ''):
            continue
        home = canonical_name(event['home'], key, aliases)[0]
        away = canonical_name(event['away'], key, aliases)[0]
        fixture = {'fixture_key': fixture_key(names.get(key, key), home, away, iso(kickoff)), 'league_key': key,
                   'kickoff_utc': iso(kickoff), 'provider_event_id': str(event['event_id']), 'home_team': home,
                   'away_team': away}
        fixtures.append(fixture)
        period = _kit_period(event) or {}
        stamp = version_text(period.get('version')) or version_text(event.get('last'))
        money = period.get('money_line') if isinstance(period.get('money_line'), dict) else {}
        meta = period.get('money_line_meta') if isinstance(period.get('money_line_meta'), dict) else {}
        if all(price(money.get(k)) is not None for k in ('home', 'draw', 'away')):
            rows.append({**fixture, 'market': ONE_X_TWO, 'line': '', 'status': QUOTED,
                         **{k: price(money[k]) for k in ('home', 'draw', 'away')},
                         'max_limit': number(money.get('max', period.get('max_money_line'))), 'main': True,
                         'version': version_text(meta.get('version')) or version_text(money.get('version')) or stamp,
                         **base})
        for market, block, line_key, first, second in ((AH, period.get('spreads'), 'hdp', 'home', 'away'),
                                                       (OU, period.get('totals'), 'points', 'over', 'under')):
            lines = _pairs(block, line_key, first, second, stamp)
            main = _main_line(lines, first, second)
            for item in lines:
                rows.append({**fixture, 'market': market, 'line': line_text(item['line']), 'status': QUOTED,
                             first: item[first], second: item[second], 'max_limit': item['max_limit'],
                             'main': item['line'] == main, 'version': item['version'], **base})
    return rows, fixtures


# --- files ---------------------------------------------------------------------------------------------------------

def _cell(column: str, value: Any) -> str:
    if value is None:
        return ''
    if column == 'main':
        return '1' if value in (True, '1', 1) else '0'
    if isinstance(value, float):
        return text(value)
    return str(value)


def gzip_csv(rows: Sequence[Mapping], columns: Sequence[str]) -> bytes:
    """Deterministic bytes: LF rows, a fixed gzip header (no name, mtime 0)."""
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(columns), lineterminator='\n', extrasaction='ignore')
    writer.writeheader()
    for row in rows:
        writer.writerow({c: _cell(c, row.get(c)) for c in columns})
    out = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=out, mtime=0, compresslevel=9) as handle:
        handle.write(buffer.getvalue().encode('utf-8'))
    return out.getvalue()


def read_gzip_csv(path: Path) -> List[dict]:
    csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))


def stamp_of(path: Path) -> Optional[datetime]:
    match = re.search(r'_(\d{8}T\d{6}Z)\.csv\.gz$', path.name)
    return datetime.strptime(match.group(1), '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc) if match else None


def snapshot_path(root: Path, fetched_at: datetime, kind: str = 'lines') -> Path:
    stamp = fetched_at.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = root / 'drops' if kind == 'drops' else root
    return folder / fetched_at.strftime('%Y-%m') / f'{kind}_{stamp}.csv.gz'


def files(root: Path, kind: str = 'lines', *, since: Optional[datetime] = None,
          until: Optional[datetime] = None) -> List[Path]:
    """Snapshot files, oldest first, fetched in [since, until)."""
    folder = root / 'drops' if kind == 'drops' else root
    out = []
    for path in folder.glob(f'????-??/{kind}_*.csv.gz'):
        when = stamp_of(path)
        if when is None or (since is not None and when < since) or (until is not None and when >= until):
            continue
        out.append((when, path))
    return [p for _, p in sorted(out)]


def history(root: Path, *, since: Optional[datetime] = None, until: Optional[datetime] = None) -> List[dict]:
    """Every recorded row fetched in [since, until), oldest first."""
    rows = []
    for path in files(root, since=since, until=until):
        rows += read_gzip_csv(path)
    return rows


# --- de-duplication ------------------------------------------------------------------------------------------------

def row_key(row: Mapping) -> Tuple[str, str, str]:
    return str(row['fixture_key']), str(row['market']), str(row.get('line') or '')


def _content(row: Mapping) -> Tuple:
    return (tuple(_cell(k, number(row.get(k))) for k in PRICES), _cell('max_limit', number(row.get('max_limit'))),
            _cell('main', row.get('main')))


def latest_state(rows: Iterable[Mapping]) -> Dict[Tuple[str, str, str], Mapping]:
    """The latest recorded row per (fixture, market, line)."""
    state: Dict[Tuple[str, str, str], Mapping] = {}
    for row in rows:
        state[row_key(row)] = row
    return state


def changes(rows: Sequence[dict], fixtures: Sequence[Mapping], state: Mapping[Tuple[str, str, str], Mapping],
            *, fetched_at: datetime, provider: str, data_status: Optional[str]) -> List[dict]:
    """The rows to record: new lines, changed lines, and lines that left the board while their fixture is still on
    it (once, as withdrawn). Unchanged: the same prices, limit and main flag as the line's last recorded row. The
    version stamp is recorded but not compared: the full board carries one stamp per event (line_meta is ignored on
    full boards), which moves whenever any of the event's lines moves, so comparing it would re-record every line of
    the event; and a price that changed under an unchanged stamp must still be recorded."""
    out, current = [], set()
    for row in rows:
        key = row_key(row)
        current.add(key)
        before = state.get(key)
        if before is not None and before.get('status') == QUOTED and _content(before) == _content(row):
            continue
        out.append(row)
    on_board = {f['fixture_key']: f for f in fixtures}
    for key, before in sorted(state.items()):
        if key in current or key[0] not in on_board or before.get('status') != QUOTED:
            continue
        fixture = on_board[key[0]]
        out.append({**fixture, 'market': key[1], 'line': key[2], 'status': WITHDRAWN, 'main': False,
                    'version': '', 'fetched_at_utc': iso(fetched_at), 'provider': provider,
                    'data_status': data_status or '', 'recorder': VERSION})
    return out


# --- drops ---------------------------------------------------------------------------------------------------------

DROP_TIME_FIELDS = ('ts', 'at', 'time', 'timestamp', 'created_at', 'detected_at', 'dropped_at')


def drop_rows(payload: Any, fixtures: Sequence[Mapping], *, fetched_at: datetime, provider: str) -> List[dict]:
    """Drops of tracked fixtures (Pinnacle event id, which pinnapi and pinnodds share)."""
    by_event = {str(f['provider_event_id']): f for f in fixtures}
    items = payload.get('drops') if isinstance(payload, dict) else payload
    out = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        fixture = by_event.get(str(item.get('event_id')))
        if fixture is None:
            continue
        when = next((utc(item[k]) for k in DROP_TIME_FIELDS if item.get(k) not in (None, '')), None)
        row = {'fixture_key': fixture['fixture_key'], 'league_key': fixture['league_key'],
               'kickoff_utc': fixture['kickoff_utc'], 'provider_event_id': fixture['provider_event_id'],
               'market': str(item.get('market') or '')[:20], 'period': _cell('period', number(item.get('period'))),
               'side': str(item.get('side') or item.get('participant_name') or '')[:60],
               'points': line_text(number(item.get('points'))),
               'from_price': price(item.get('from', item.get('from_price'))),
               'to_price': price(item.get('to', item.get('to_price'))), 'drop_pct': number(item.get('drop_pct')),
               'dropped_at_utc': iso(when), 'fetched_at_utc': iso(fetched_at), 'provider': provider}
        identity = '|'.join(_cell(c, row.get(c)) for c in ('provider_event_id', 'market', 'period', 'side', 'points',
                                                            'from_price', 'to_price', 'dropped_at_utc'))
        row['drop_key'] = hashlib.sha256(identity.encode('utf-8')).hexdigest()[:20]
        out.append(row)
    return out


def new_drops(rows: Sequence[dict], seen: Iterable[str]) -> List[dict]:
    known, out = set(seen), []
    for row in rows:
        if row['drop_key'] not in known:
            known.add(row['drop_key'])
            out.append(row)
    return out


def fetch_drops(router, config: Mapping) -> Tuple[Optional[Any], dict]:
    """One /api/drops request to the configured kit provider, counted on the router like any kit request. Never
    raises: (payload or None, outcome)."""
    import requests
    from odds_provider import ERROR, RATE_LIMITED, TIMEOUT, ProviderFailure, retry_after
    spec = config['drops']
    name = str(spec['provider'])
    if not spec.get('enabled'):
        return None, {'status': 'disabled'}
    if name not in getattr(router, 'kit', {}):
        return None, {'status': 'not_configured'}
    why = router._available(name)
    if why is not None:
        router._fail(name, why)
        return None, {'status': why}
    provider = router.kit[name]
    router._count(name)
    try:
        response = provider.session.get(
            str(provider.spec['base_url']).rstrip('/') + str(spec['path']), params=dict(spec['params']),
            headers={'x-api-key': provider.key(), 'User-Agent': USER_AGENT, 'Accept': 'application/json'},
            timeout=float(provider.spec['timeout_seconds']))
    except requests.Timeout:
        router._fail(name, TIMEOUT)
        return None, {'status': TIMEOUT}
    except requests.RequestException as exc:
        router._fail(name, ERROR)
        return None, {'status': ERROR, 'detail': type(exc).__name__}
    if response.status_code == 429:
        seconds, window = retry_after(response, router.clock())
        router._block(name, ProviderFailure(RATE_LIMITED, 'HTTP 429', retry_after_seconds=seconds, http_status=429,
                                            window=window))
        router._fail(name, RATE_LIMITED)
        return None, {'status': RATE_LIMITED, 'http_status': 429}
    if not 200 <= response.status_code < 300:
        router._fail(name, ERROR)
        return None, {'status': ERROR, 'http_status': response.status_code}
    try:
        payload = response.json()
    except ValueError:
        router._fail(name, ERROR)
        return None, {'status': ERROR, 'detail': 'invalid JSON'}
    status = str(response.headers.get('X-Data-Status', '') or '').strip()[:16]
    return payload, {'status': 'ok', 'provider': name, 'data_status': status or None}


# --- the record-only leagues ---------------------------------------------------------------------------------------

def first_team_keys(payload: Any, league: Mapping, aliases: Mapping[str, str]) -> set:
    """The team keys of every match of one league on the board, under Pinnacle's spelling and our own."""
    from odds_provider import kit_events, league_of, team_key
    out = set()
    for event in kit_events(payload):
        if league_of(event, {'first': league}):
            for name in (event.get('home'), event.get('away')):
                if name:
                    out |= {team_key(name), team_key(aliases.get(str(name).strip(), name))}
    return out


def taken_for_first_team(name: str, first_teams: Iterable[str]) -> bool:
    """Whether a team of a record-only league could be taken for a club's first team: its key is one of the top league's
    on this board, or its reserve mark ("Real Sociedad II") is lost in the key."""
    from odds_provider import team_key
    first = RESERVE_SIDE.sub('', str(name).strip())
    return team_key(name) in first_teams or (first != str(name).strip() and team_key(name) == team_key(first))


def record_extra(repo: Path, router, config: Mapping, payload: Any, *, provider: str, data_status: Optional[str],
                 fetched: datetime) -> Tuple[dict, List[Path]]:
    """The record-only leagues from a board already fetched, into their own folder: (outcome, files written). Counts
    only in the outcome, never a price. A match whose team could be taken for a first team is refused."""
    leagues, root = record_only_leagues(config), Path(repo) / ROOT / RECORD_ONLY
    rows, fixtures = board_rows(payload, provider=provider, data_status=data_status, fetched_at=fetched,
                                config={**config, 'leagues': list(leagues)}, leagues=leagues, aliases={},
                                names={key: spec['name'] for key, spec in leagues.items()})
    refused = set()
    for key, spec in leagues.items():
        top = spec['first_team_league']
        firsts = first_team_keys(payload, router.leagues.get(top) or {}, router.aliases.get(top) or {})
        refused |= {f['fixture_key'] for f in fixtures if f['league_key'] == key
                    and any(taken_for_first_team(f[side], firsts) for side in ('home_team', 'away_team'))}
    rows = [r for r in rows if r['fixture_key'] not in refused]
    kept = [f for f in fixtures if f['fixture_key'] not in refused]
    state = latest_state(history(root, since=fetched - timedelta(days=float(config['rebuild_days'])),
                                 until=fetched + timedelta(seconds=1)))
    changed = changes(rows, kept, state, fetched_at=fetched, provider=provider, data_status=data_status)
    written = []
    if changed:
        path = snapshot_path(root, fetched)
        write_bytes(path, gzip_csv(changed, COLUMNS))
        written.append(path)
    written.append(write_tracked(root, kept))
    return {'outcome': 'RECORDED', 'fixtures': {k: sum(f['league_key'] == k for f in kept) for k in leagues},
            'lines_on_board': len(rows), 'rows_recorded': len(changed), 'refused': sorted(refused)}, written


def record_only_status(repo: Path | str, clock: datetime, config: Optional[Mapping] = None) -> dict:
    """How the record-only leagues' recording stands, in counts and never a price: per league the first snapshot, the
    matches seen, those kicked off and those of them with a 1X2, handicap and goal line recorded before kickoff; and the
    hours expected and recorded in their closed windows since the first one."""
    config, repo = dict(config or load_config()), Path(repo)
    root = repo / ROOT / RECORD_ONLY
    out: Dict[str, Any] = {'checked_at_utc': iso(clock), 'leagues': {}}
    matches: Dict[str, Dict[str, dict]] = {key: {} for key in record_only_leagues(config)}
    for row in history(root, until=clock):
        fetched, kick = utc(row['fetched_at_utc']), utc(row['kickoff_utc'])
        # Pinnacle's event id, so a moved match counts once, at its latest recorded kickoff.
        item = matches.setdefault(row['league_key'], {}).setdefault(row['provider_event_id'],
                                                                    {'first': fetched, 'markets': set()})
        item['kick'] = kick
        if row['status'] == QUOTED and fetched < kick:
            item['markets'].add(row['market'])
    for key, items in matches.items():
        played = [m for m in items.values() if m['kick'] <= clock]
        out['leagues'][key] = {'first_snapshot_utc': iso(min((m['first'] for m in items.values()), default=None)),
                               'matches_seen': len(items), 'kicked_off': len(played),
                               'kicked_off_with_all_three_markets': sum(len(m['markets']) == 3 for m in played)}
    done = record_only_slots(read_usage(repo))
    windows = [w for w in day_windows([m['kick'] for v in matches.values() for m in v.values()], config)
               if done and w['last_kickoff'] <= clock]
    expected = {s for w in windows for s in w['slots'] if s >= min(done)}
    return {**out, 'hours_expected': len(expected), 'hours_recorded': len(expected & done)}


# --- one run -------------------------------------------------------------------------------------------------------

def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_tracked(root: Path, fixtures: Sequence[Mapping]) -> Path:
    """The fixtures on the board within the look-ahead (the plan step reads it). No clock in it, so an unchanged
    board leaves it byte-identical."""
    items = sorted({(f['kickoff_utc'], f['fixture_key']) for f in fixtures})
    data = {'schema': 'line-history-tracked-v1',
            'fixtures': [{'fixture_key': key, 'kickoff_utc': kick} for kick, key in items]}
    path = root / TRACKED
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='\n') as handle:
        handle.write(json.dumps(data, indent=1, sort_keys=True) + '\n')
    return path


def record(repo: Path | str = '.', *, router=None, clock=None, config: Optional[Mapping] = None,
           records: Optional[Sequence[Mapping]] = None, aliases=None, names=None, scope: str = 'all') -> dict:
    """One recording run in `repo`: budget check, one board, the drops, the files written. Returns the run's outcome
    (with `written`: the paths to publish, and `usage_record`: the line for the shared usage log, when any request
    was made). `scope` 'record-only' (the plan step's RECORD_ONLY_WINDOW): one board for the record-only leagues alone,
    unless an hour of today's leagues has begun meanwhile; then the run records everything."""
    import odds_api_usage
    import odds_provider
    repo = Path(repo)
    config = dict(config or load_config())
    clock = clock or (lambda: datetime.now(timezone.utc))
    root = repo / ROOT
    now = clock()
    out: Dict[str, Any] = {'version': VERSION, 'started_at_utc': iso(now), 'written': []}
    if not config['enabled']:
        return {**out, 'outcome': 'DISABLED'}
    records = list(odds_api_usage.read_log(repo) if records is None else records)
    workflows_dir = repo / '.github' / 'workflows'
    windows = day_windows(known_kickoffs(repo), config) if scope == RECORD_ONLY_SCOPE else []
    alone = scope == RECORD_ONLY_SCOPE and (window_at(windows, now) is None
                                            or floor_hour(now) in recorded_slots(records))
    if alone:
        out['scope'] = RECORD_ONLY_SCOPE
        out['budget'] = record_only_budget(records, now, config, windows=windows, workflows_dir=workflows_dir)
    else:
        this_run = 1 + int(bool(config['drops'].get('enabled')))
        out['budget'] = budget(records, now, config, this_run=this_run, workflows_dir=workflows_dir)
    if not out['budget']['within_cap']:
        return {**out, 'outcome': 'BUDGET_SKIP'}
    if router is None:
        router = odds_provider.OddsProviderRouter(odds_provider.load_config(), seed=records, clock=clock)
    try:
        provider, payload, data_status, fetched = router.kit_board()
    except odds_provider.ProviderFailure as failure:
        out.update(outcome='NO_BOARD', reason=failure.reason, detail=failure.detail)
        if any(sum(state.requests_by_day.values()) for state in router.state.values()):
            out['usage_record'] = usage_record(router, out, now)  # requests were made: they count today
        return out
    extra: List[Path] = []
    if record_only_leagues(config):
        try:
            out['record_only'], extra = record_extra(repo, router, config, payload, provider=provider,
                                                     data_status=data_status, fetched=fetched)
        except Exception as error:  # noqa: BLE001 - today's leagues are recorded whatever happens here
            out['record_only'] = {'outcome': 'FAILED', 'detail': type(error).__name__}
    if alone:
        out['written'] += extra
        out.update(outcome=RECORD_ONLY_RUN, provider=provider, data_status=data_status, fetched_at_utc=iso(fetched))
        out['usage_record'] = usage_record(router, out, now)
        return out
    rows, fixtures = board_rows(payload, provider=provider, data_status=data_status, fetched_at=fetched,
                                config=config, leagues=router.leagues,
                                aliases=router.aliases if aliases is None else aliases, names=names)
    since = fetched - timedelta(days=float(config['rebuild_days']))
    state = latest_state(history(root, since=since, until=fetched + timedelta(seconds=1)))
    changed = changes(rows, fixtures, state, fetched_at=fetched, provider=provider, data_status=data_status)
    if changed:
        path = snapshot_path(root, fetched)
        write_bytes(path, gzip_csv(changed, COLUMNS))
        out['written'].append(path)
    out['written'].append(write_tracked(root, fixtures))
    drops_payload, drops = fetch_drops(router, config)
    if drops_payload is not None:
        seen = [r['drop_key'] for p in files(root, 'drops', since=fetched - timedelta(days=2)) for r in read_gzip_csv(p)]
        fresh = new_drops(drop_rows(drops_payload, fixtures, fetched_at=router.clock(),
                                    provider=drops.get('provider') or ''), seen)
        drops['new'] = len(fresh)
        if fresh:
            path = snapshot_path(root, router.clock(), 'drops')
            write_bytes(path, gzip_csv(fresh, DROP_COLUMNS))
            out['written'].append(path)
    out['written'] += extra
    out.update(outcome='RECORDED', provider=provider, data_status=data_status, fetched_at_utc=iso(fetched),
               fixtures=len(fixtures), lines_on_board=len(rows), rows_recorded=len(changed),
               new_fixtures=len({f['fixture_key'] for f in fixtures} - {k[0] for k in state}), drops=drops)
    out['usage_record'] = usage_record(router, out, now)
    return out


def usage_record(router, outcome: Mapping, clock: datetime) -> dict:
    """The run's line in the shared usage log: no Odds API call, the router's kit counts (the daily counter)."""
    import odds_api_usage
    summary = {k: v for k, v in outcome.items() if k not in ('written', 'usage_record', 'budget')}
    return odds_api_usage.run_record(WORKFLOW, None, outcome=str(outcome.get('outcome') or ''), clock=clock,
                                     odds_provider=router.summary(), line_history=json.loads(json.dumps(summary)))


def summary_lines(outcome: Mapping) -> List[str]:
    lines = ['### Line history', '']
    budget_ = outcome.get('budget') or {}
    alone = outcome.get('scope') == RECORD_ONLY_SCOPE
    if alone and budget_:
        kept = budget_['forecast_reserve'] + budget_['closing_reserve'] + budget_['line_history_reserve']
        lines.append(f"An hour only the record-only leagues need. Kit requests today: {budget_['used_today']} used, "
                     f"{budget_['this_run']} this run, {kept} kept for today's leagues: {budget_['projected']} projected "
                     f"against a cap of {budget_['cap']}.")
    elif budget_:
        lines.append(f"Kit requests today: {budget_['used_today']} used, {budget_['this_run']} this run, "
                     f"{budget_['forecast_reserve']} kept for {budget_['forecast_runs_later_today']} forecast run(s) "
                     f"later today: {budget_['projected']} projected against a cap of {budget_['cap']}.")
    state = outcome.get('outcome')
    if state == 'BUDGET_SKIP':
        lines.append('Skipped: the projected total would pass the cap. No request made.')
    elif state == 'NO_BOARD':
        lines.append(f"No board: {outcome.get('detail') or outcome.get('reason')}. Nothing recorded.")
    elif state == 'RECORDED':
        drops = outcome.get('drops') or {}
        lines.append(f"Board from {outcome['provider']} (X-Data-Status {outcome.get('data_status') or 'absent'}) at "
                     f"{outcome['fetched_at_utc']}: {outcome['fixtures']} fixtures within the look-ahead "
                     f"({outcome['new_fixtures']} first seen: their opening prices), {outcome['lines_on_board']} lines, "
                     f"{outcome['rows_recorded']} rows recorded (the rest unchanged). Drops: {drops.get('status')}"
                     f"{', ' + str(drops['new']) + ' new' if 'new' in drops else ''}.")
    elif state != RECORD_ONLY_RUN:
        lines.append(f'Outcome: {state}.')
    extra = outcome.get('record_only') or {}
    if extra.get('outcome') == 'RECORDED':
        lines.append('Record-only leagues: ' + ', '.join(f'{k} {n}' for k, n in extra['fixtures'].items())
                     + f" fixtures, {extra['lines_on_board']} lines, {extra['rows_recorded']} rows recorded."
                     + (f" Refused, a team could be taken for a first team: {'; '.join(extra['refused'])}."
                        if extra['refused'] else ''))
    elif extra:
        lines.append(f"Record-only leagues: {extra['outcome']} ({extra.get('detail')}).")
    return lines


def publish(repo: Path | str, outcome: Mapping, *, attempts: int = 3, remote: str = 'origin',
            branch: str = 'main') -> bool:
    """Commit the run's new files, tracked.json and its usage line on latest main (no rebase, no force): the snapshot
    files are new names, tracked.json is this run's, the usage line is appended to main's log, and the windows closed
    by now are added to main's coverage log (trimmed to 90 days)."""
    import shutil
    import tempfile
    import odds_api_usage
    from github_closing_odds import commit_push, merge_usage_log
    from publish_performance import git
    repo = Path(repo).resolve()
    record_ = outcome.get('usage_record')
    if record_:
        odds_api_usage.append_log(record_, repo)
    written = [Path(p).resolve().relative_to(repo) for p in outcome.get('written') or []]
    if not written and not record_:
        return True
    clock = utc(outcome.get('started_at_utc')) or datetime.now(timezone.utc)
    coverage_path = ROOT / COVERAGE_LOG
    kickoffs = window_kickoffs(repo / ROOT, clock)
    with tempfile.TemporaryDirectory(prefix='line-history-') as directory:
        for attempt in range(attempts):
            git(repo, 'fetch', remote, branch)
            base = git(repo, 'rev-parse', 'FETCH_HEAD').stdout.strip()
            work = Path(directory) / f'publish-{attempt}'
            git(repo, 'worktree', 'add', '--detach', str(work), base)
            try:
                for path in written:
                    (work / path).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(repo / path, work / path)
                usage = merge_usage_log(repo, work) if record_ else []
                # The coverage log on main: windows closed by now, from main's usage log with this run's line.
                closed = closed_windows(kickoffs, odds_api_usage.read_log(work), clock)
                logs = [coverage_path] if update_coverage_log(work / coverage_path, closed, clock) else []
                if commit_push(work, [*written, *usage, *logs], 'Record Pinnacle line history', remote, branch):
                    return True
            finally:
                git(repo, 'worktree', 'remove', '--force', str(work))
    raise RuntimeError('Line history publication failed after retries')


# --- coverage: expected vs recorded snapshots per window ----------------------------------------------------------

COVERAGE_LOG = 'coverage_log.jsonl'
COVERAGE_SCHEMA = 'line-history-coverage-v1'
COVERAGE_ALARM = 'LINE HISTORY COVERAGE LOW'
COVERAGE_FLOOR = 0.80
COVERAGE_DAYS = 7
COVERAGE_KEEP_DAYS = 90


def window_kickoffs(root: Path, clock: datetime, days: float = 21.0) -> List[datetime]:
    """Kickoffs of the fixtures the recorder has seen (each fixture's latest recorded kickoff) and tracks now."""
    latest: Dict[str, Tuple[datetime, datetime]] = {}
    for row in history(root, since=clock - timedelta(days=days), until=clock):
        fetched, kick = utc(row.get('fetched_at_utc')), utc(row.get('kickoff_utc'))
        if fetched is None or kick is None:
            continue
        if row['fixture_key'] not in latest or fetched >= latest[row['fixture_key']][0]:
            latest[row['fixture_key']] = (fetched, kick)
    return [k for _, k in latest.values()] + tracked_kickoffs(root)


def first_run(records: Sequence[Mapping]) -> Optional[datetime]:
    starts = [utc(r.get('recorded_at_utc')) for r in records
              if isinstance(r, Mapping) and r.get('workflow') == WORKFLOW]
    starts = [s for s in starts if s is not None]
    return floor_hour(min(starts)) if starts else None


def closed_windows(kickoffs: Iterable[datetime], records: Sequence[Mapping], clock: datetime,
                   config: Optional[Mapping] = None) -> List[dict]:
    """Every closed window (its last kickoff at or before `clock`): the hour slots it expected, from the recorder's
    first run on, and those a run recorded a board in. A window wholly before the recorder's first run expects nothing
    and is left out."""
    begin = first_run(records)
    if begin is None:
        return []
    done = recorded_slots(records)
    out = []
    for window in day_windows(kickoffs, config):
        if window['last_kickoff'] > clock:
            continue
        expected = [s for s in window['slots'] if s >= begin]
        if not expected:
            continue
        missing = [s for s in expected if s not in done]
        out.append({'schema': COVERAGE_SCHEMA, 'day': window['day'], 'opens_utc': iso(window['opens']),
                    'first_kickoff_utc': iso(window['first_kickoff']), 'last_kickoff_utc': iso(window['last_kickoff']),
                    'expected': len(expected), 'recorded': len(expected) - len(missing),
                    'missing_slots_utc': [iso(s) for s in missing]})
    return out


def coverage(root: Path | str, records: Sequence[Mapping], clock: datetime, *, days: int = COVERAGE_DAYS,
             config: Optional[Mapping] = None, kickoffs: Optional[Sequence[datetime]] = None) -> dict:
    """LINE HISTORY COVERAGE LOW when under 80% of the hourly snapshots expected in the windows that closed in the
    `days` (7) days to `clock` were recorded; no alert when nothing was expected. Computed from the recorded files,
    tracked.json and the usage log (not from the coverage log), so a window no run reached counts as none of its
    slots. Reporting only: a missed snapshot stays missing."""
    root = Path(root)
    kickoffs = window_kickoffs(root, clock) if kickoffs is None else kickoffs
    closed = [w for w in closed_windows(kickoffs, records, clock, config)
              if clock - timedelta(days=days) < utc(w['last_kickoff_utc']) <= clock]
    expected = sum(w['expected'] for w in closed)
    recorded = sum(w['recorded'] for w in closed)
    share = recorded / expected if expected else None
    low = share is not None and share < COVERAGE_FLOOR
    day = clock.date().isoformat()
    return {'window_days': days, 'floor': COVERAGE_FLOOR, 'window_end_utc': iso(clock), 'windows': len(closed),
            'expected': expected, 'recorded': recorded, 'share': None if share is None else round(share, 4),
            'low': low, 'status': COVERAGE_ALARM if low else 'OK' if expected else 'NOTHING_EXPECTED',
            'message': (f"{recorded} of {expected} hourly line-history snapshots expected in the {len(closed)} "
                        f"window(s) closed in the {days} days to {day} were recorded ({share:.0%}; alarm under "
                        f"{COVERAGE_FLOOR:.0%})." if expected else
                        f"No line-history snapshot was expected in the {days} days to {day}."),
            'windows_detail': [{k: w[k] for k in ('day', 'expected', 'recorded')} for w in closed]}


def read_jsonl(path: Path) -> List[dict]:
    out = []
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if isinstance(item, dict):
                out.append(item)
    return out


def update_coverage_log(path: Path, windows: Iterable[Mapping], clock: datetime,
                        keep_days: int = COVERAGE_KEEP_DAYS) -> bool:
    """Add each closed window the log lacks (one line per UTC day; a logged day is final) and drop lines whose day is
    more than `keep_days` (90) days before `clock`, so the log stays small. Rewritten sorted by day, LF. Returns whether
    the file changed."""
    path = Path(path)
    cutoff = (clock - timedelta(days=keep_days)).date().isoformat()
    lines = {item['day']: item for item in read_jsonl(path) if isinstance(item.get('day'), str)}
    for window in windows:
        lines.setdefault(window['day'], dict(window))
    kept = [lines[d] for d in sorted(lines) if d >= cutoff]
    text = ''.join(json.dumps(item, sort_keys=True, allow_nan=False) + '\n' for item in kept)
    before = path.read_text(encoding='utf-8') if path.exists() else ''
    if text == before:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)
    return True


# --- the derived table (report only) -------------------------------------------------------------------------------

def fair_shares(row: Mapping) -> Dict[str, Optional[float]]:
    """Margin-free shares of a recorded row's selections (power method), {} when withdrawn or incomplete."""
    if row.get('status') != QUOTED:
        return {}
    selections = SELECTIONS[str(row['market'])]
    prices_ = [price(row.get(s)) for s in selections]
    if any(p is None for p in prices_):
        return {}
    from football_value_pipeline_v2_standalone import devig
    try:
        fair = devig(prices_, method='power')
    except Exception:  # noqa: BLE001 - an unusable quote is no reference
        return {}
    return {s: (None if f is None else float(f)) for s, f in zip(selections, fair)}


def _at(rows: Sequence[Mapping], when: Optional[datetime]) -> Optional[Mapping]:
    """The row in force at `when` (the last one fetched at or before it), None before the first."""
    found = None
    for row in rows:
        if when is not None and utc(row['fetched_at_utc']) > when:
            break
        found = row
    return found


def freeze_times(snapshots: Optional[Path], keys: Iterable[str], kickoffs: Mapping[str, datetime],
                 clock: datetime) -> Dict[str, datetime]:
    """fixture key -> generation time of the latest archived forecast run (performance/snapshots) that holds the
    fixture, generated and captured before both its kickoff and `clock`."""
    wanted, out = set(keys), {}
    if snapshots is None or not Path(snapshots).exists() or not wanted:
        return out
    earliest = min(kickoffs[k] for k in wanted if k in kickoffs) - timedelta(days=8) if kickoffs else None
    csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
    for meta_path in sorted(Path(snapshots).glob('*/metadata.json')):
        if meta_path.parent.name.startswith('.capture-'):
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        generated, captured = utc(meta.get('generated_at_utc')), utc(meta.get('captured_at_utc'))
        if generated is None or captured is None or generated >= clock or captured >= clock:
            continue
        if earliest is not None and generated < earliest:
            continue
        path = meta_path.parent / 'predictions.csv'
        if not path.exists():
            continue
        from odds_provider import team_key
        with path.open(encoding='utf-8-sig', newline='') as handle:
            for row in csv.DictReader(handle):
                key = '|'.join((str(row.get('league', '')).strip(), team_key(row.get('home_team', '')),
                                team_key(row.get('away_team', '')), str(row.get('kickoff_utc', ''))[:10]))
                kick = kickoffs.get(key)
                if key in wanted and kick is not None and generated < kick and captured < kick:
                    if key not in out or generated > out[key]:
                        out[key] = generated
    return out


def main_line_shifts(rows: Sequence[Mapping]) -> int:
    """How many times a fixture's main line (one market) changed between its recorded snapshots."""
    main: Dict[str, bool] = {}
    by_time: Dict[str, List[Mapping]] = {}
    for row in rows:
        by_time.setdefault(row['fetched_at_utc'], []).append(row)
    shifts, current = 0, None
    for stamp in sorted(by_time, key=lambda s: utc(s)):
        for row in by_time[stamp]:
            main[str(row.get('line') or '')] = row.get('status') == QUOTED and _cell('main', row.get('main')) == '1'
        lines = sorted(k for k, v in main.items() if v)
        now = lines[-1] if lines else None
        if now is not None and current is not None and now != current:
            shifts += 1
        current = now if now is not None else current
    return shifts


def _drop_selection(drop: Mapping) -> Optional[Tuple[str, str, str]]:
    """(market, line, selection) of a period-0 drop, in the recorded rows' terms."""
    if str(drop.get('period') or '0') not in ('0', ''):
        return None
    market, side, points = str(drop.get('market')), str(drop.get('side')), number(drop.get('points'))
    if market == 'moneyline' and side in ('home', 'draw', 'away'):
        return ONE_X_TWO, '', side
    if market == 'spread' and side in ('home', 'away') and points is not None:
        return AH, line_text(points if side == 'home' else -points), side
    if market == 'total' and side in ('over', 'under') and points is not None:
        return OU, line_text(points), side
    return None


def derive(root: Path | str, clock: datetime, *, snapshots: Optional[Path] = None, recent_hours: float = 6.0,
           since: Optional[datetime] = None) -> List[dict]:
    """The derived table over every row fetched before `clock` (and at or after `since`)."""
    root = Path(root)
    rows = history(root, since=since, until=clock)
    by_key: Dict[Tuple[str, str, str], List[Mapping]] = {}
    fixtures: Dict[str, Mapping] = {}
    for row in rows:
        by_key.setdefault(row_key(row), []).append(row)
        fixtures.setdefault(row['fixture_key'], row)
    kickoffs = {k: utc(v['kickoff_utc']) for k, v in fixtures.items()}
    freezes = freeze_times(snapshots, fixtures, {k: v for k, v in kickoffs.items() if v is not None}, clock)
    drops: Dict[Tuple[str, str, str, str], int] = {}
    for path in files(root, 'drops', since=since, until=clock):
        for drop in read_gzip_csv(path):
            selection = _drop_selection(drop)
            if selection is not None:
                key = (drop['fixture_key'], *selection)
                drops[key] = drops.get(key, 0) + 1
    shifts: Dict[Tuple[str, str], int] = {}
    for market in (AH, OU):
        grouped: Dict[str, List[Mapping]] = {}
        for (fixture, m, _), items in by_key.items():
            if m == market:
                grouped.setdefault(fixture, []).extend(items)
        for fixture, items in grouped.items():
            shifts[(fixture, market)] = main_line_shifts(items)
    out = []
    for (fixture, market, line), items in sorted(by_key.items()):
        info = fixtures[fixture]
        kickoff = kickoffs.get(fixture)
        latest = items[-1]
        latest_time = min(clock, kickoff) if kickoff is not None else clock
        recent = _at(items, latest_time - timedelta(hours=recent_hours)) or items[0]
        freeze_at = freezes.get(fixture)
        freeze = _at(items, freeze_at) if freeze_at is not None else None
        shares = {name: fair_shares(r) if r is not None else {} for name, r in
                  (('open', items[0]), ('freeze', freeze), ('latest', latest), ('recent', recent))}
        for selection in SELECTIONS[market]:
            def points(a, b):
                x, y = shares[a].get(selection), shares[b].get(selection)
                return None if x is None or y is None else round(100 * (x - y), 3)
            out.append({'fixture_key': fixture, 'league_key': info['league_key'], 'kickoff_utc': info['kickoff_utc'],
                        'home_team': info['home_team'], 'away_team': info['away_team'], 'market': market,
                        'line': line, 'selection': selection,
                        'opening_price': price(items[0].get(selection)), 'opening_at_utc': items[0]['fetched_at_utc'],
                        'freeze_price': price((freeze or {}).get(selection)) if freeze else None,
                        'freeze_at_utc': iso(freeze_at) if freeze is not None else '',
                        'latest_price': price(latest.get(selection)) if latest.get('status') == QUOTED else None,
                        'latest_at_utc': latest['fetched_at_utc'],
                        'opening_fair': shares['open'].get(selection), 'freeze_fair': shares['freeze'].get(selection),
                        'latest_fair': shares['latest'].get(selection),
                        'move_since_open_points': points('latest', 'open'),
                        'move_recent_points': points('latest', 'recent'),
                        'main_line_shifts': shifts.get((fixture, market), 0) if market != ONE_X_TWO else 0,
                        'drops': drops.get((fixture, market, line, selection), 0)})
    return out


def write_derived(path: Path, table: Sequence[Mapping]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(DERIVED_COLUMNS), lineterminator='\n')
        writer.writeheader()
        for row in table:
            writer.writerow({c: _cell(c, round(row[c], 6) if isinstance(row.get(c), float) else row.get(c))
                             for c in DERIVED_COLUMNS})
    return path


def opening_forecast(rows: Sequence[Mapping]) -> Optional[dict]:
    """The fixture's recorded opening prices as a forecast row's frozen quotes (price_edge_quotes, asian_handicap_offers),
    so weak_links.fair_probability and master_heads_up.fair_share read them as they read a forecast: each line at its
    first recorded snapshot. Also `opened_at_utc`, the fixture's first snapshot."""
    first: Dict[Tuple[str, str], Mapping] = {}
    for row in rows:
        if row.get('status') == QUOTED:
            first.setdefault((row['market'], str(row.get('line') or '')), row)
    if not first:
        return None
    quotes = []
    one = first.get((ONE_X_TWO, ''))
    if one is not None:
        quotes.append({'bookmaker': 'Pinnacle', 'market': 'h2h',
                       'prices': {k: price(one.get(k)) for k in ('home', 'draw', 'away')}})
    offers = [{'bookmaker': 'Pinnacle', 'side': 'home', 'line': number(line), 'price': price(row.get('home')),
               'opposite_price': price(row.get('away'))}
              for (market, line), row in sorted(first.items()) if market == AH]
    opened = min(utc(r['fetched_at_utc']) for r in first.values())
    return {'price_edge_quotes': quotes, 'asian_handicap_offers': offers, 'opened_at_utc': iso(opened)}


def openings(root: Path | str, keys: Iterable[str], clock: datetime, *, days: float = 30.0) -> Dict[str, dict]:
    """fixture key -> opening_forecast over the rows fetched before `clock` (within `days` of it). Empty when nothing
    is recorded, so the Heads-up falls back to archived forecast snapshots."""
    wanted = set(keys)
    grouped: Dict[str, List[Mapping]] = {}
    root = Path(root)
    if not wanted or not root.exists():
        return {}
    for row in history(root, since=clock - timedelta(days=days), until=clock):
        if row['fixture_key'] in wanted and utc(row['fetched_at_utc']) < clock:
            grouped.setdefault(row['fixture_key'], []).append(row)
    return {k: v for k, v in ((k, opening_forecast(rows)) for k, rows in grouped.items()) if v is not None}


def weekly_summary(table: Sequence[Mapping], week_start: datetime, week_end: datetime, root: Path | str) -> dict:
    """Figures for the weekly report: fixtures kicking off in [week_start, week_end) with recorded prices."""
    root = Path(root)
    rows = [r for r in table if (k := utc(r['kickoff_utc'])) is not None and week_start <= k < week_end]
    fixtures = sorted({r['fixture_key'] for r in rows})
    snapshots = files(root, since=week_start - timedelta(days=7), until=week_end)
    moves = [r for r in rows if r['move_since_open_points'] is not None and r['market'] in (ONE_X_TWO, AH)]
    biggest = sorted(moves, key=lambda r: -abs(r['move_since_open_points']))[:10]
    shifts = {}
    for r in rows:
        if r['market'] in (AH, OU):
            shifts[(r['fixture_key'], r['market'])] = r['main_line_shifts']
    return {'fixtures': len(fixtures), 'snapshots': len(snapshots),
            'drops': sum(int(r['drops'] or 0) for r in rows),
            'ah_main_line_shifts': sum(v for (f, m), v in shifts.items() if m == AH),
            'ou_main_line_shifts': sum(v for (f, m), v in shifts.items() if m == OU),
            'with_freeze_price': len({r['fixture_key'] for r in rows if r['freeze_fair'] is not None}),
            'biggest_moves': [{k: r[k] for k in ('home_team', 'away_team', 'kickoff_utc', 'market', 'line',
                                                 'selection', 'opening_price', 'latest_price',
                                                 'move_since_open_points', 'move_recent_points')} for r in biggest]}


def report_lines(summary: Optional[Mapping]) -> List[str]:
    """The weekly report's "Price history" section (report only)."""
    if not summary:
        return []
    lines = ['## Price history', '', 'Pinnacle prices recorded by the line history (line_history.py). Its opening '
             "prices give each pick's price move, which is recorded and graded only (the master and Lucky_Picks "
             'skipped picks by it on 19-22 Dec 2026); nothing that decides a forecast, list, rank or grade reads it.',
             '']
    if summary.get('unavailable'):
        return lines + [f"Unavailable: {summary['unavailable']}.", '']
    if summary.get('coverage'):
        lines += [coverage_line(summary['coverage']), '']
    if not summary.get('fixtures'):
        return lines + ['No fixture kicking off this week has recorded prices yet.', '']
    lines += [f"Fixtures kicking off this week with recorded prices: {summary['fixtures']} ({summary['snapshots']} "
              f"snapshots; {summary['with_freeze_price']} with a price at the forecast freeze). Main-line step shifts: "
              f"Asian handicap {summary['ah_main_line_shifts']}, goal line {summary['ou_main_line_shifts']}. "
              f"Drops of 2% or more on a recorded selection: {summary['drops']}.", '']
    if summary.get('biggest_moves'):
        lines += ['Largest moves since opening (margin-free probability points; 1X2 and Asian handicap):', '',
                  '| Match | Kickoff (UTC) | Selection | Opening | Latest | Since opening | Last 6 h |',
                  '|---|---|---|---:|---:|---:|---:|']
        for r in summary['biggest_moves']:
            selection = f"{r['market']} {r['line'] + ' ' if r['line'] else ''}{r['selection']}"
            recent = '—' if r['move_recent_points'] is None else f"{r['move_recent_points']:+.1f}"
            lines.append(f"| {r['home_team']} – {r['away_team']} | {r['kickoff_utc'][:16]} | {selection} | "
                         f"{r['opening_price'] or '—'} | {r['latest_price'] or '—'} | "
                         f"{r['move_since_open_points']:+.1f} | {recent} |")
        lines.append('')
    return lines


def review(root: Path | str, clock: datetime, *, snapshots: Optional[Path] = None, output: Optional[Path] = None,
           config: Optional[Mapping] = None, records: Optional[Sequence[Mapping]] = None) -> dict:
    """The weekly review's view: the derived table over the last five weeks (written to `output` as a CSV), the latest
    ISO week's summary and the last 7 days' coverage (`records`: the usage log, default the one beside `root`)."""
    config = dict(config or load_config())
    since = clock - timedelta(days=35)
    table = derive(root, clock, snapshots=snapshots, recent_hours=float(config['derived']['recent_hours']),
                   since=since)
    if output is not None:
        write_derived(Path(output), table)
    day = clock.astimezone(timezone.utc)
    start = datetime.combine((day - timedelta(days=day.weekday())).date(), datetime.min.time(), timezone.utc)
    summary = weekly_summary(table, start, start + timedelta(days=7), root)
    summary['coverage'] = coverage(root, usage_records(root) if records is None else records, clock, config=config)
    return summary


def usage_records(root: Path | str) -> List[dict]:
    """The shared usage log beside the line history (football_output_v2/odds_api_usage/usage_log.jsonl)."""
    from odds_api_usage import read_log
    return read_log(Path(root).parent, Path('odds_api_usage') / 'usage_log.jsonl')


def coverage_line(result: Optional[Mapping]) -> str:
    if not result:
        return ''
    if result.get('low'):
        return f"**{COVERAGE_ALARM}**: {result['message']}"
    return f"Line-history coverage: {result['message']}"


# --- command line --------------------------------------------------------------------------------------------------

def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n', 1)[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('plan', help='decide whether this start records (standard library only)')
    p.add_argument('--event', default='schedule')
    p.add_argument('--relay-of', default=os.getenv('LINE_HISTORY_RELAY_OF', ''))
    p.add_argument('--retry-of', default=os.getenv('LINE_HISTORY_RETRY_OF', ''))
    sub.add_parser('relay', help="print when the next run waits until: the next hour inside a window, or a waiting hop "
                                 "towards a window opening within 24 hours (the relay's hand-off)")
    sub.add_parser('start', help='dispatch a line-history run when a window is open or near and none is active '
                                 '(forecast and closing-odds workflows)')
    r = sub.add_parser('record', help='record one snapshot (and publish it with --publish)')
    r.add_argument('--publish', action='store_true')
    r.add_argument('--scope', choices=('all', RECORD_ONLY_SCOPE), default='all',
                   help="record-only: an hour only the record-only leagues need (the plan step's RECORD_ONLY_WINDOW)")
    sub.add_parser('record-only', help="how the record-only leagues' recording stands, in counts and never a price")
    d = sub.add_parser('derive', help='write the derived table (report only)')
    d.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    if args.command == 'plan':
        result = plan('.', event=args.event, relay_of=args.relay_of.strip(), retry_of=args.retry_of.strip())
        print(json.dumps(result, sort_keys=True))
        write_outputs({'ready': result['ready'], 'reason': result['reason']})
        if not result['ready']:
            write_step_summary(['### Line history', '', f"Not recording this start ({result['kind']}, slot "
                                f"{result['slot_utc']}): {result['reason']}. Next window opens "
                                f"{result['next_window_opens_utc'] or 'when a kickoff is known'}."])
        return 0
    if args.command == 'relay':
        relay_at = next_relay('.', datetime.now(timezone.utc))
        print(json.dumps({'relay': relay_at is not None, 'relay_at': iso(relay_at)}, sort_keys=True))
        write_outputs({'relay': relay_at is not None, 'relay_at': iso(relay_at)})
        write_step_summary([f'Relay: the next run is started now and waits until {iso(relay_at)}.' if relay_at
                            else 'Relay: no window is open or opens within 24 hours; nothing started.'])
        return 0
    if args.command == 'start':
        result = start('.', datetime.now(timezone.utc))
        print(json.dumps(result, sort_keys=True))
        if result['reason'] == 'GITHUB_FAILED':
            print(f"::warning::Line history not started: {result['detail']}")
        write_step_summary([f"Line history: {result['reason']}" + (f" (window opens {result['window_opens_utc']})."
                                                                  if result['window_opens_utc'] else '.')])
        return 0
    if args.command == 'record-only':
        print(json.dumps(record_only_status('.', datetime.now(timezone.utc)), indent=1))
        return 0
    if args.command == 'record':
        outcome = record('.', scope=args.scope)
        printable = {k: v for k, v in outcome.items() if k not in ('written', 'usage_record')}
        printable['written'] = [str(Path(p).as_posix()) for p in outcome.get('written') or []]
        print(json.dumps(printable, sort_keys=True, default=str))
        write_step_summary(summary_lines(outcome))
        if args.publish:
            publish('.', outcome)
        # No board from either kit provider is an outage worth seeing: the run fails, after its usage line is
        # published. A budget skip is not a failure.
        return 1 if outcome.get('outcome') == 'NO_BOARD' else 0
    table = derive(ROOT, datetime.now(timezone.utc), snapshots=ROOT.parent / 'performance' / 'snapshots')
    write_derived(Path(args.output), table)
    print(f'{len(table)} rows -> {args.output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
