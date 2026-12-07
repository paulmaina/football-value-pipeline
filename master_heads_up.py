"""Heads-up: pre-kickoff facts on every master pick, as an alert for manual review (Paul, 30 Nov 2026; docs/plan.md
Phase 4e). Display and reporting only: no pick, rank, tier, label or grade depends on it.

Two halves, so a replay reproduces every cell from frozen inputs:

record()   at the live forecast run, before the master is built: the facts that come from sources which change over
           time are frozen in the run summary under SUMMARY_KEY, with the config used. Per fixture with a nominated
           offer: for both teams, the last competitive match and any European or domestic cup match within the window
           (research evidence's ESPN results, which carry the competition, plus a light fetch of ESPN's upcoming
           fixture list per team; data/feature_cache, which research_rest.py reads, is git-ignored and never on a
           runner), and the league table from the run's own training history (combined_training_history, BBS fresh
           results included). Per nominated offer: Pinnacle's margin-free share for the bet at selection (the run's
           forecast row) and at the earliest archived snapshot that quotes it (football_output_v2/performance/
           snapshots, generated and captured before the run's clock). Per fixture, both teams' pre-kickoff absences
           (since 3 Dec 2026, docs/plan.md Phase 9 step 8): FotMob's prematch captures on disk at record time
           (.football_cache/fotmob/prematch/<yyyy-mm>.jsonl) taken before the run's clock, of the fixture itself
           (kickoff within the configured hours), read through fotmob_features.FotmobFeatures.absences with team
           names mapped only through fotmob_collector/fotmob_team_aliases.json: injured, suspended and doubtful
           players (name, reason, expected return), the lineup status (predicted or confirmed) and the capture time,
           or "not captured".
annotate() on the master's ranked picks: the backed side, each fact's direction relative to it, the verdict and the
           one-cell text, from the frozen facts and the row's research gap only. Runs whose summary has no SUMMARY_KEY
           (every run before 30 Nov 2026) get no heads-up columns, and runs that recorded no absences (before 3 Dec
           2026) get no absence columns and keep "absences: no source", so their files replay byte for byte.

Absences are display and reporting only, like every other fact: the config's count rule (players out against the
backed side) can turn the cell red or amber, and the weekly "Heads-up vs losses" section reviews it; nothing else
reads it.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

CONFIG = Path(__file__).with_name('master_heads_up_config.json')
VERSION = 'master-heads-up-v1'
SUMMARY_KEY = 'master_heads_up'
FACTS = ('congestion', 'rest', 'price', 'stakes', 'research', 'absences')
VERDICTS = ('RED FLAG', 'GREEN', 'MIXED', 'No flags')
DIRECTIONS = {'RED FLAG': 'against', 'GREEN': 'for', 'MIXED': 'mixed', 'No flags': 'none'}
SEP = ' · '
MINUS = '−'
SIDES = ('home', 'away')
TEAM_FIELDS = ('rest_days', 'last_match_utc', 'nearby', 'position', 'points', 'played', 'points_from_title',
               'points_from_europe', 'points_above_drop', 'nothing_to_play_for', 'fighting')
# Raw master file and graded picks only (never the workbook or readable views, which show `heads_up` alone).
COLUMNS = ['heads_up', 'heads_up_direction', 'heads_up_version', 'heads_up_backed_side', 'heads_up_against',
           'heads_up_for', 'heads_up_unavailable', 'heads_up_price_selection_fair', 'heads_up_price_earliest_fair',
           'heads_up_price_earliest_utc', 'heads_up_price_move_points',
           *[f'heads_up_{side}_{field}' for side in SIDES for field in TEAM_FIELDS], 'heads_up_absences']
# Absences (since 3 Dec 2026): appended after COLUMNS only for runs that recorded them (absences_recorded).
ABSENCES_VERSION = 'master-heads-up-absences-v1'
ABSENCE_FIELDS = ('out', 'out_players', 'doubtful')
ABSENCE_COLUMNS = ['heads_up_absences_version', 'heads_up_absences_direction', 'heads_up_absences_captured_utc',
                   'heads_up_absences_lineup', 'heads_up_absences_match_id',
                   *[f'heads_up_{side}_{field}' for side in SIDES for field in ABSENCE_FIELDS]]
CAPTURED, NOT_CAPTURED, NOT_MAPPED, ABSENCES_UNAVAILABLE = 'captured', 'not captured', 'not mapped', 'unavailable'
NOT_RECORDED = 'not recorded'
TOLERANCE = 1e-9
_TEAM_ID = re.compile(r'/teams/(\d+)/schedule')


def load_config(path: Optional[Path] = None) -> Dict[str, object]:
    config = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if config.get('version') != VERSION:
        raise ValueError('master_heads_up_config.json: unknown heads-up version')
    return config


def recorded(run_summary: Optional[Mapping]) -> Optional[Mapping]:
    """The run's frozen heads-up inputs, or None for runs recorded before the heads-up existed."""
    value = (run_summary or {}).get(SUMMARY_KEY)
    return value if isinstance(value, Mapping) and value.get('version') == VERSION else None


def absences_recorded(inputs: Optional[Mapping]) -> bool:
    """True when the run froze FotMob absences with its heads-up inputs (since 3 Dec 2026)."""
    value = (inputs or {}).get('absences')
    return isinstance(value, Mapping) and value.get('version') == ABSENCES_VERSION


def columns(inputs: Optional[Mapping]) -> List[str]:
    """The heads-up columns a run's master file carries: COLUMNS, then ABSENCE_COLUMNS if it recorded absences."""
    return list(COLUMNS) + (list(ABSENCE_COLUMNS) if absences_recorded(inputs) else [])


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _number(value) -> Optional[float]:
    if value is None or isinstance(value, bool):
        return None
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) else None


def _utc(value) -> Optional[pd.Timestamp]:
    if value is None or isinstance(value, float) and math.isnan(value):
        return None
    try:
        stamp = pd.Timestamp(str(value).strip().replace('Z', '+00:00') if isinstance(value, str) else value)
    except (TypeError, ValueError):
        return None
    if pd.isna(stamp):
        return None
    return stamp.tz_localize('UTC') if stamp.tzinfo is None else stamp.tz_convert('UTC')


def _iso(stamp: Optional[pd.Timestamp]) -> Optional[str]:
    return None if stamp is None else stamp.strftime('%Y-%m-%dT%H:%MZ')


def whole_days(a, b) -> Optional[int]:
    """Whole days between two kickoffs: elapsed time floored, so the count never depends on where midnight UTC
    falls (Tue 23:30 to Sat 00:30 is 3 days, not 4)."""
    a, b = _utc(a), _utc(b)
    if a is None or b is None:
        return None
    return int(abs((b - a).total_seconds()) // 86400)


def _ordinal(n: int) -> str:
    suffix = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{suffix}'


def _pts(n) -> str:
    n = int(round(n))
    return f'{n} pt' if abs(n) == 1 else f'{n} pts'


def signed(value: float, digits: int = 1) -> str:
    """+3.1 / −3.1 (a true minus sign, as the cell text uses)."""
    text = f'{abs(value):.{digits}f}'
    return (MINUS if value < 0 else '+') + text


# ---------------------------------------------------------------------------
# (b) Rest and congestion
# ---------------------------------------------------------------------------

def competition(slug, config: Mapping) -> Optional[Tuple[str, str]]:
    """('european' | 'cup', display name) for a European or domestic cup competition; None for a league match, a
    friendly or no competition. Every competitive slug that is neither a league (config league_pattern, e.g.
    'eng.1') nor European is a domestic cup (cups, league cups and super cups)."""
    from team_research import is_friendly
    slug = str(slug or '').strip()
    if not slug or slug.lower() in ('none', 'nan') or is_friendly(slug):
        return None
    rule = config['congestion']
    name = rule['names'].get(slug, slug)
    if slug.startswith(rule['european_prefix']):
        return 'european', name
    if re.fullmatch(rule['league_pattern'], slug):
        return None
    return 'cup', name


def _competitive(slug) -> bool:
    from team_research import is_friendly
    slug = str(slug or '').strip()
    return bool(slug) and slug.lower() not in ('none', 'nan') and not is_friendly(slug)


def research_evidence(forecast: Optional[Mapping]) -> Mapping:
    raw = (forecast or {}).get('team_research_json')
    try:
        context = json.loads(raw) if isinstance(raw, str) and raw.strip() else raw
    except ValueError:
        return {}
    evidence = (context or {}).get('evidence') if isinstance(context, Mapping) else None
    return evidence if isinstance(evidence, Mapping) else {}


def team_id(evidence: Mapping, side: str) -> Optional[str]:
    """The team's ESPN id, from the schedule URL its research results came from."""
    for row in (evidence.get('recent') or {}).get(side) or []:
        found = _TEAM_ID.search(str((row or {}).get('source') or ''))
        if found:
            return found.group(1)
    return None


def past_matches(evidence: Mapping, side: str) -> List[dict]:
    """Completed competitive matches from the research evidence (ESPN results, which carry the competition)."""
    out = []
    for row in (evidence.get('recent') or {}).get(side) or []:
        when = _utc((row or {}).get('date'))
        if when is not None and _competitive(row.get('competition')):
            out.append({'kickoff_utc': when, 'competition': str(row['competition'])})
    return out


def upcoming_matches(payload: Optional[Mapping]) -> List[dict]:
    """Scheduled matches from ESPN's team fixture list (?fixture=true), with their competition."""
    from team_research import events
    out = []
    for event in events(payload or {}):
        when = _utc(event.get('date'))
        league = event.get('league') if isinstance(event.get('league'), Mapping) else {}
        if when is not None and _competitive(league.get('slug')):
            out.append({'kickoff_utc': when, 'competition': str(league['slug'])})
    return out


def schedule_facts(kickoff, past: Iterable[Mapping], upcoming: Iterable[Mapping], config: Mapping) -> dict:
    """Rest days (whole days since the last competitive match before kickoff) and every European or cup match within
    window_days before or after kickoff. A match within same_match_hours of kickoff is the fixture itself."""
    kick = _utc(kickoff)
    rule = config['congestion']
    same = pd.Timedelta(hours=float(rule['same_match_hours']))
    matches, seen = [], set()
    for m in [*past, *upcoming]:
        when = _utc(m.get('kickoff_utc'))
        if when is None or kick is None or abs(when - kick) < same or not _competitive(m.get('competition')):
            continue
        key = (when.isoformat(), m.get('competition'))
        if key not in seen:
            seen.add(key)
            matches.append({'kickoff_utc': when, 'competition': m.get('competition')})
    before = [m for m in matches if m['kickoff_utc'] < kick]
    last = max(before, key=lambda m: m['kickoff_utc']) if before else None
    nearby = []
    for m in sorted(matches, key=lambda m: m['kickoff_utc']):
        kind = competition(m['competition'], config)
        days = whole_days(m['kickoff_utc'], kick)
        if kind is None or days is None or days > int(rule['window_days']):
            continue
        nearby.append({'kind': kind[0], 'competition': kind[1], 'slug': m['competition'],
                       'kickoff_utc': _iso(m['kickoff_utc']), 'days': days,
                       'when': 'before' if m['kickoff_utc'] < kick else 'after'})
    return {'rest_days': whole_days(last['kickoff_utc'], kick) if last else None,
            'last_match_utc': _iso(last['kickoff_utc']) if last else None, 'nearby': nearby}


FETCHED, FAILED, NOT_FETCHED, SKIPPED = 'available', 'failed', 'not fetched', 'skipped'


class FixtureFetcher:
    """ESPN's upcoming fixture list per team, failing soft: one request (no retries), a short timeout, and after
    stop_after_consecutive_failures failures in a row the remaining teams are skipped, so a slow or broken source
    never delays the run by more than a few timeouts. Every outcome is a dict; nothing raises."""

    def __init__(self, config: Mapping, *, online: bool = True, session=None, clock=None):
        rule = config['congestion']['fetch']
        self.timeout = float(rule['timeout_seconds'])
        self.stop_after = int(rule['stop_after_consecutive_failures'])
        self.online = online
        self.session = session
        self._clock = clock or (lambda: pd.Timestamp.now(tz='UTC'))
        self.consecutive = 0

    def clock(self):
        return self._clock()

    def get(self, url: str) -> dict:
        now = _utc(self.clock())
        out = {'url': url, 'observed_at_utc': now.isoformat() if now is not None else None}
        if not self.online:
            return {**out, 'status': NOT_FETCHED, 'reason': 'online research off'}
        if self.consecutive >= self.stop_after:
            return {**out, 'status': SKIPPED, 'reason': f'skipped after {self.stop_after} failed requests in a row'}
        try:
            if self.session is None:
                import requests
                self.session = requests.Session()
            response = self.session.get(url, timeout=(self.timeout, self.timeout),
                                        headers={'User-Agent': 'football-value-pipeline/1.0'})
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError('answer is not an object')
        except Exception as exc:  # noqa: BLE001 - timeout, connection, HTTP or parse error: fail soft
            self.consecutive += 1
            return {**out, 'status': FAILED, 'reason': type(exc).__name__}
        self.consecutive = 0
        return {**out, 'status': FETCHED, 'data': data}


def fetch_upcoming(client, url: str) -> Tuple[List[dict], dict]:
    """(upcoming matches, source record); never raises. A failed, skipped or empty answer is a failure ("fixtures:
    fetch failed" in the cell) and the affected facts stay blank."""
    try:
        got = client.get(url) or {}
    except Exception as exc:  # noqa: BLE001 - a client that raises is a failed fetch, never a failed run
        got = {'url': url, 'status': FAILED, 'reason': type(exc).__name__}
    source = {k: got.get(k) for k in ('url', 'observed_at_utc', 'status', 'reason') if got.get(k)}
    if got.get('status') != FETCHED:
        source['status'] = got.get('status') if got.get('status') in (NOT_FETCHED, SKIPPED) else FAILED
        return [], source
    from team_research import events
    if not events(got.get('data')):
        return [], {**source, 'status': FAILED, 'reason': 'empty answer'}
    return upcoming_matches(got.get('data')), source


# ---------------------------------------------------------------------------
# (c) Table and stakes
# ---------------------------------------------------------------------------

def season_start(clock, month: int) -> pd.Timestamp:
    clock = _utc(clock)
    year = clock.year if clock.month >= month else clock.year - 1
    return pd.Timestamp(year=year, month=month, day=1, tz='UTC')


def league_table(history: Optional[pd.DataFrame], clock, month: int = 7) -> pd.DataFrame:
    """The current season's table from the training history (Date, HomeTeam, AwayTeam, FTHG, FTAG), results before
    the clock only: 3 points a win, 1 a draw; ordered by points, goal difference, goals scored, then name (a
    deterministic stand-in for each league's own tie-breaks). Points deductions are not known to the history."""
    cols = ['position', 'team', 'played', 'points', 'goal_difference', 'goals_for']
    if history is None or not len(history) or not {'Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG'} <= set(history):
        return pd.DataFrame(columns=cols)
    clock = _utc(clock)
    dates = pd.to_datetime(history['Date'], errors='coerce', utc=True)
    hg, ag = pd.to_numeric(history['FTHG'], errors='coerce'), pd.to_numeric(history['FTAG'], errors='coerce')
    keep = dates.notna() & hg.notna() & ag.notna() & (dates >= season_start(clock, month)) & (dates < clock)
    rows = {}
    for home, away, h, a in zip(history.loc[keep, 'HomeTeam'], history.loc[keep, 'AwayTeam'], hg[keep], ag[keep]):
        for team, gf, ga in ((str(home), h, a), (str(away), a, h)):
            r = rows.setdefault(team, {'team': team, 'played': 0, 'points': 0, 'goal_difference': 0, 'goals_for': 0})
            r['played'] += 1
            r['points'] += 3 if gf > ga else 1 if gf == ga else 0
            r['goal_difference'] += int(gf - ga)
            r['goals_for'] += int(gf)
    if not rows:
        return pd.DataFrame(columns=cols)
    table = pd.DataFrame(list(rows.values()))
    table['_name'] = table.team.str.lower()
    table = table.sort_values(['points', 'goal_difference', 'goals_for', '_name'],
                              ascending=[False, False, False, True], kind='stable').reset_index(drop=True)
    table['position'] = range(1, len(table) + 1)
    return table[cols]


def _find(table: pd.DataFrame, team: str) -> Optional[int]:
    from team_research import name
    exact = table.index[table.team.eq(team)]
    if len(exact):
        return int(exact[0])
    loose = table.index[table.team.map(name).eq(name(team))]
    return int(loose[0]) if len(loose) == 1 else None


def table_facts(table: pd.DataFrame, team: str, places: Mapping, stakes: Mapping) -> Tuple[Optional[dict], Optional[str]]:
    """(facts, reason unavailable) for one team: position, points, games played, points from the title place, from
    the last European place and above the relegation zone, whether it is fighting (title, Europe or relegation within
    fighting_within_points) and whether it has nothing to play for (last_rounds only)."""
    if not len(table):
        return None, 'no results this season'
    i = _find(table, team)
    if i is None:
        return None, f'{team} not in the season table'
    n = len(table)
    europe, relegation = int(places['european_places']), int(places['relegation_places'])
    if n < max(europe, relegation) + 2:
        return None, 'season table incomplete'
    pts = table.points.astype(int).tolist()
    played = table.played.astype(int).tolist()
    pos = i + 1
    me = pts[i]
    remaining = [max(0, 2 * (n - 1) - p) for p in played]
    within = float(stakes['fighting_within_points'])
    # "Fighting" only once the round being played is past the configured share of the season (0.5: the second half,
    # round > half the season's 2(n-1) rounds): early on nearly every team is within 3 points of something.
    fighting_applies = played[i] + 1 > float(stakes.get('fighting_after_season_fraction', 0)) * 2 * (n - 1)
    zone = n - relegation + 1  # first relegation place
    at = lambda position: pts[position - 1]
    from_title = at(1) - me
    from_europe = at(europe) - me
    above_drop = me - at(zone) if pos < zone else me - at(zone - 1)
    fighting = []
    title_gap = (me - at(2)) if pos == 1 else from_title
    if title_gap <= within + TOLERANCE:
        fighting.append('title')
    europe_gap = (me - at(europe + 1)) if pos <= europe else from_europe
    if europe_gap <= within + TOLERANCE:
        fighting.append('Europe')
    drop_gap = (at(zone - 1) - me) if pos >= zone else (me - at(zone))
    if drop_gap <= within + TOLERANCE:
        fighting.append('relegation')
    if not fighting_applies:
        fighting = []
    best = me + 3 * remaining[i]
    # Ties count as still possible (league tie-breaks are not modelled), so a decided target is a certain one.
    certain_above = sum(1 for j in range(i) if pts[j] > best)
    could_pass = sum(1 for j in range(i + 1, n) if pts[j] + 3 * remaining[j] >= me)

    def decided(target: int) -> bool:  # cannot reach it from below, or cannot lose it from inside
        return certain_above + 1 > target if pos > target else pos + could_pass <= target
    safe = pos < zone and pos + could_pass < zone
    nothing = bool(remaining[i] <= int(stakes['last_rounds']) and decided(1) and decided(europe) and safe)
    return {'position': pos, 'points': me, 'played': played[i], 'teams': n, 'remaining': remaining[i],
            'points_from_title': from_title, 'points_from_europe': from_europe, 'points_above_drop': above_drop,
            'lead': me - at(2) if pos == 1 else None, 'in_europe': pos <= europe, 'in_drop_zone': pos >= zone,
            'fighting': fighting, 'fighting_applies': bool(fighting_applies), 'nothing_to_play_for': nothing}, None


def table_text(facts: Mapping) -> str:
    """'2nd (1 pt off top)', '15th (4 pts above drop)': the position and its nearest target (title, the European
    places when outside them, the relegation zone; on equal distance in that order)."""
    pos = int(facts['position'])
    if pos == 1:
        return f"1st ({_pts(facts['lead'])} clear)" if facts.get('lead') is not None else '1st'
    if facts.get('in_drop_zone'):
        return f"{_ordinal(pos)} (in the drop zone, {_pts(-facts['points_above_drop'])} from safety)"
    off = lambda n, what: f'level with {what}' if n == 0 else f'{_pts(n)} off {what}'
    options = [(facts['points_from_title'], off(facts['points_from_title'], 'top'))]
    if not facts.get('in_europe'):
        options.append((facts['points_from_europe'], off(facts['points_from_europe'], 'Europe')))
    options.append((facts['points_above_drop'], f"{_pts(facts['points_above_drop'])} above drop"))
    return f'{_ordinal(pos)} ({min(options, key=lambda o: o[0])[1]})'


# ---------------------------------------------------------------------------
# (a) Price movement
# ---------------------------------------------------------------------------

def fair_share(forecast: Optional[Mapping], market, side, line) -> Optional[float]:
    """Pinnacle's margin-free share for the bet, read as the closing-line grading reads its close
    (price_edge_tracking.close_win_share): the bet as an Asian handicap (wins and double chance at -0.5 / +0.5), the
    same line's two-way pair first, for +-0.5 lines the 1X2 otherwise; power method (weak_links.fair_probability)."""
    from price_edge_tracking import ah_line
    import weak_links
    target = ah_line(str(market or ''), side, line)
    if forecast is None or target is None:
        return None
    s, l = target
    share = weak_links.fair_probability(forecast, 'Asian Handicap', s, l)
    if share is None and abs(abs(l) - 0.5) < TOLERANCE:
        win = weak_links.fair_probability(forecast, 'Home win' if s == 'home' else 'Away win', s, l)
        other = weak_links.fair_probability(forecast, 'Away win' if s == 'home' else 'Home win', s, l)
        share = win if l < 0 else (None if other is None else 1 - other)
    return share


def offer_key(row: Mapping) -> str:
    from performance_tracking import fixture_key
    line = _number(row.get('handicap_line'))
    side = str(row.get('handicap_side') or '').strip()
    side = '' if side.lower() in ('nan', 'none') else side
    return '|'.join([fixture_key(row), str(row.get('market') or ''), side, '' if line is None else f'{line:.4f}'])


# ---------------------------------------------------------------------------
# (d) Absences: FotMob pre-kickoff captures
# ---------------------------------------------------------------------------

def _text(value) -> Optional[str]:
    if value is None or isinstance(value, float) and math.isnan(value):
        return None
    text = str(value).strip()
    return text if text and text.lower() not in ('nan', 'none') else None


def record_absences(rows: Mapping[str, Mapping], by_fixture: Mapping, clock: pd.Timestamp, config: Mapping,
                    prematch_dir: Optional[Path] = None, aliases_path: Optional[Path] = None) -> Tuple[dict, dict]:
    """(source record, absences per fixture key) for the heads-up inputs. Reads the prematch captures on disk now
    (a FotMob refresh earlier in the run may have just written them), keeps captures taken before the run's clock
    of the fixture itself, per side, and never raises: an unreadable capture or alias file makes every fixture
    "unavailable" with the reason."""
    import fotmob_features as ff
    from master_selection import identity
    rule = config['absences']
    folder = Path(prematch_dir) if prematch_dir is not None else ff.EXPORT_DIR
    cutoff = clock.to_pydatetime()
    meta = {'version': ABSENCES_VERSION, 'source': rule['source']}
    try:
        prematch = ff.load_prematch(folder)
        aliases = ff.load_aliases(Path(aliases_path) if aliases_path is not None else ff.ALIASES_PATH)
        keys = ff._league_keys_by_name()
        features = ff.FotmobFeatures(ff.FotmobStore([], {}), None, prematch=prematch, aliases=aliases)
    except Exception as exc:  # noqa: BLE001 - display only: a broken source never stops the heads-up
        reason = f'{type(exc).__name__}: {exc}'
        meta.update(status=ABSENCES_UNAVAILABLE, reason=reason)
        return meta, {key: {'status': ABSENCES_UNAVAILABLE, 'reason': reason} for key in rows}
    captures = folder / ff.PREMATCH
    files = sorted(path.name for path in captures.glob('*.jsonl')) if captures.is_dir() else []
    meta.update(status='read', prematch_files=files, captures_on_disk=len(prematch),
                captures_before_clock=sum(1 for entry in prematch if entry['captured'] < cutoff))
    tolerance = float(rule['kickoff_tolerance_hours'])
    out = {}
    for key, row in rows.items():
        forecast = by_fixture.get(identity(row)) or {}
        league = row.get('league')
        league_key = keys.get(str(league or '').casefold())
        kickoff = _utc(row.get('kickoff_utc'))
        entry: Dict[str, object] = {'league_key': league_key}
        for side in SIDES:
            shown = _text(row.get(f'{side}_team')) or side
            if league_key is None:
                entry[side] = {'status': NOT_MAPPED, 'team': shown, 'reason': f'{league} has no FotMob league key'}
                continue
            # The forecast's own model names first (the pipeline names the alias file maps), then the row's.
            names = [n for n in (_text(forecast.get(f'model_{side}_team')), _text(row.get(f'{side}_team'))) if n]
            team = next((n for n in names if features.team_ids(n, league_key)), None)
            if team is None:
                entry[side] = {'status': NOT_MAPPED, 'team': names[0] if names else shown,
                               'reason': 'not in fotmob_team_aliases.json'}
                continue
            got = features.absences(team, league_key, cutoff, side=side,
                                    kickoff_utc=None if kickoff is None else kickoff.to_pydatetime(),
                                    kickoff_tolerance_hours=tolerance)
            entry[side] = {'team': team, 'fotmob_team_ids': sorted(features.team_ids(team, league_key)), **got}
        statuses = [entry[s]['status'] for s in SIDES]
        status = next((x for x in (ABSENCES_UNAVAILABLE, NOT_MAPPED, NOT_CAPTURED) if x in statuses), CAPTURED)
        if status == CAPTURED and entry['home'].get('match_id') != entry['away'].get('match_id'):
            status, entry['reason'] = NOT_CAPTURED, 'home and away captures are of different matches'
        entry['status'] = status
        out[key] = entry
    return meta, out


def _player_text(player: Mapping, kind: str) -> str:
    """'Saka (injury, return: A few days)': FotMob's reason (else the list) and the expected return when known."""
    name = _text(player.get('name')) or 'unnamed'
    bits = [_text(player.get('reason')) or kind]
    back = _text(player.get('expected_return'))
    if back and back.casefold() != 'unknown':
        bits.append(f'return: {back}')
    return f"{name} ({', '.join(bits)})"


def _side_text(side: str, out: Sequence[Mapping], doubtful: Sequence[Mapping], shown: int) -> str:
    """'home 3 out incl. A, B', 'away 2 out (A, B)', 'home none'; ', 1 doubtful' when FotMob lists any."""
    names = [_text(p.get('name')) or 'unnamed' for p in out]
    if not names:
        text = f'{side} none'
    elif len(names) <= shown:
        text = f"{side} {len(names)} out ({', '.join(names)})"
    else:
        text = f"{side} {len(names)} out incl. {', '.join(names[:shown])}"
    return text + (f', {len(doubtful)} doubtful' if doubtful else '')


def absence_facts(recorded_: Mapping, backed: Optional[str], rule: Mapping, clock) -> Dict[str, object]:
    """The absences fact for one pick: its direction ('against' / 'for' the backed side, 'none', or why there is
    none), the cell phrase and the raw columns. Count rule (FotMob captures carry no importance marker): against
    when the backed side has at least min_out players out (the counted lists) and at least min_margin more than the
    opponent; for in the mirror case."""
    status = recorded_.get('status')
    sides = {s: recorded_.get(s) or {} for s in SIDES}
    cols: Dict[str, object] = {'heads_up_absences_version': ABSENCES_VERSION, 'heads_up_absences_direction': None,
                               'heads_up_absences_captured_utc': None, 'heads_up_absences_lineup': None,
                               'heads_up_absences_match_id': None,
                               **{f'heads_up_{s}_{f}': None for s in SIDES for f in ABSENCE_FIELDS}}
    if status != CAPTURED:
        if status == NOT_MAPPED:
            value = 'not mapped (' + ', '.join(str(sides[s].get('team') or s) for s in SIDES
                                               if sides[s].get('status') == NOT_MAPPED) + ')'
        elif status == ABSENCES_UNAVAILABLE:
            reason = recorded_.get('reason') or next((sides[s].get('reason') for s in SIDES if sides[s].get('reason')),
                                                     None)
            value = f"unavailable ({str(reason).split(':', 1)[0]})" if reason else 'unavailable'
        elif status == NOT_CAPTURED:
            value = NOT_CAPTURED
        else:
            status, value = NOT_RECORDED, NOT_RECORDED
        cols['heads_up_absences_direction'] = status
        return {'direction': status, 'text': f'absences: {value}', 'value': value, 'columns': cols}
    counted = list(rule['counted'])
    out = {s: [(p, kind) for kind in counted for p in sides[s].get(kind) or []] for s in SIDES}
    doubtful = {s: list(sides[s].get('doubtful') or []) for s in SIDES}
    n = {s: len(out[s]) for s in SIDES}
    captured = min(_utc(sides[s].get('captured_at_utc')) for s in SIDES)
    clock = _utc(clock)
    lineup = _text(sides['home'].get('lineup')) or _text(sides['away'].get('lineup'))
    when = captured.strftime('%H:%M') if clock is not None and captured.date() == clock.date() else \
        captured.strftime('%a %H:%M')
    phrase = '; '.join(_side_text(s, [p for p, _ in out[s]], doubtful[s], int(rule['names_shown'])) for s in SIDES)
    value = f"{phrase} (FotMob {when}" + (f', {lineup} lineup' if lineup else '') + ')'
    direction = 'none'
    if backed in SIDES:
        other = 'away' if backed == 'home' else 'home'
        least, margin = int(rule['min_out']), int(rule['min_margin'])
        if n[backed] >= least and n[backed] >= n[other] + margin:
            direction = 'against'
        elif n[other] >= least and n[other] >= n[backed] + margin:
            direction = 'for'
    cols.update({'heads_up_absences_direction': direction, 'heads_up_absences_captured_utc': _iso(captured),
                 'heads_up_absences_lineup': lineup, 'heads_up_absences_match_id': sides['home'].get('match_id')})
    for s in SIDES:
        cols[f'heads_up_{s}_out'] = n[s]
        cols[f'heads_up_{s}_out_players'] = '; '.join(_player_text(p, kind) for p, kind in out[s]) or None
        cols[f'heads_up_{s}_doubtful'] = '; '.join(_player_text(p, 'doubtful') for p in doubtful[s]) or None
    return {'direction': direction, 'text': f'absences: {value}', 'value': value, 'columns': cols}


# ---------------------------------------------------------------------------
# record(): the live run freezes its inputs in the run summary
# ---------------------------------------------------------------------------

def _config_digest(config: Mapping) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()


def record(decisions: pd.DataFrame, predictions: Optional[pd.DataFrame], run_summary: dict,
           histories: Optional[Mapping[str, pd.DataFrame]] = None, *, online: bool = False,
           client=None, snapshots: Optional[Path] = None, config: Optional[Mapping] = None,
           prematch_dir: Optional[Path] = None, aliases_path: Optional[Path] = None) -> dict:
    """Freeze this run's heads-up inputs in run_summary[SUMMARY_KEY] (and return them). Only the live forecast run
    calls this; replays read what it froze. `histories` maps league name to the run's training history.
    `prematch_dir` (default fotmob_features.EXPORT_DIR) holds the FotMob prematch captures read for absences,
    `aliases_path` (default fotmob_features.ALIASES_PATH) the alias file that maps team names."""
    import master_reconciliation as mr
    import weak_links
    from master_selection import identity
    from performance_tracking import fixture_key
    config = dict(config or load_config())
    clock = _utc(run_summary.get('generated_at_utc'))
    if clock is None:
        raise ValueError('heads-up: the run has no generation clock')
    pool = mr.pool(decisions)
    by_fixture = mr.forecasts(predictions)
    if client is None:
        client = FixtureFetcher(config, online=online)
    # Fixture-list requests this run (failures counted; the run never waits on retries).
    fetch = {'requests': 0, 'fetched': 0, 'failed': 0, 'skipped': 0, 'not_fetched': 0,
             'timeout_seconds': config['congestion']['fetch']['timeout_seconds'],
             'retries': config['congestion']['fetch']['retries']}
    stakes = config['stakes']
    tables = {league: league_table(frame, clock, int(stakes['season_start_month']))
              for league, frame in (histories or {}).items() if league in stakes['leagues']}
    first = {}
    for row in pool:
        first.setdefault(fixture_key(row), row)
    earlier = weak_links.earlier_forecasts(set(first), clock, snapshots,
                                           int(config['price_movement']['lookback_days']))
    fixtures = {}
    for key, row in first.items():
        forecast = by_fixture.get(identity(row))
        evidence = research_evidence(forecast)
        kickoff = _utc(row.get('kickoff_utc'))
        entry = {'league': row.get('league'), 'home_team': row.get('home_team'), 'away_team': row.get('away_team'),
                 'kickoff_utc': _iso(kickoff)}
        for side in SIDES:
            team = str(row.get(f'{side}_team') or '')
            past = past_matches(evidence, side)
            ident = team_id(evidence, side)
            upcoming, source = [], {'status': NOT_FETCHED}
            if ident is None:
                source['reason'] = 'ESPN team not identified in the research evidence'
            elif kickoff is None or _utc(client.clock()) >= kickoff:
                source['reason'] = 'kickoff passed'
            else:
                upcoming, source = fetch_upcoming(client, config['congestion']['upcoming_source'].format(team_id=ident))
                fetch['requests'] += int(source['status'] in (FETCHED, FAILED))
            fetch[{FETCHED: 'fetched', FAILED: 'failed', SKIPPED: 'skipped'}.get(source['status'], 'not_fetched')] += 1
            facts = schedule_facts(kickoff, past, upcoming, config)
            facts['rest_reason'] = None if facts['rest_days'] is not None else (
                'no research schedule evidence' if not evidence else 'no earlier competitive match found')
            facts['upcoming_source'] = source
            facts['past_matches_known'] = len(past)
            league = row.get('league')
            if league in stakes['leagues']:
                table = tables.get(league)
                if table is None:
                    facts['table'], facts['table_reason'] = None, 'training history not available to the heads-up'
                else:
                    # The history's own team names (the forecast's model_*_team), as the model was fitted on.
                    name = str((forecast or {}).get(f'model_{side}_team') or team)
                    facts['table'], facts['table_reason'] = table_facts(table, name, stakes['leagues'][league], stakes)
            entry[side] = facts
        fixtures[key] = entry
    absences_source, absences = record_absences(first, by_fixture, clock, config, prematch_dir, aliases_path)
    for key, entry in fixtures.items():
        entry['absences'] = absences.get(key)
    offers = {}
    for row in pool:
        key = offer_key(row)
        if key in offers:
            continue
        forecast = by_fixture.get(identity(row))
        now = fair_share(forecast, row.get('market'), row.get('handicap_side'), row.get('handicap_line'))
        then, when = None, None
        for generated, old in earlier.get(fixture_key(row), []):
            share = fair_share(old, row.get('market'), row.get('handicap_side'), row.get('handicap_line'))
            if share is not None:
                then, when = share, generated
                break
        offers[key] = {'selection_fair': now, 'earliest_fair': then, 'earliest_generated_utc': _iso(_utc(when)),
                       'reason': None if now is not None and then is not None else
                       'no Pinnacle quote for the bet in this run' if now is None else 'no earlier quote'}
    inputs = {'version': VERSION, 'config': config, 'config_sha256': _config_digest(config),
              'clock': clock.isoformat(),
              'sources': {
                  'rest_and_congestion': 'research evidence (ESPN results with competition) and ESPN fixture lists',
                  'table': 'the run\'s training history (combined_training_history, BBS fresh results included)',
                  'price_movement': 'archived forecast snapshots generated and captured before the run (Pinnacle)',
                  'absences': config['absences']['source']},
              'fixture_fetch': fetch, 'absences': absences_source, 'fixtures': fixtures, 'offers': offers}
    run_summary[SUMMARY_KEY] = json.loads(json.dumps(inputs, default=_json_default, allow_nan=False))
    return run_summary[SUMMARY_KEY]


def _json_default(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    raise TypeError(f'not serialisable: {type(value).__name__}')


# ---------------------------------------------------------------------------
# annotate(): the master's ranked picks
# ---------------------------------------------------------------------------

def backed_side(row: Mapping) -> Optional[str]:
    """The team the bet needs to do well: the winner or double-chance side, or the handicap side backed."""
    market = str(row.get('market') or '')
    if market in ('Home win', 'Double Chance 1X'):
        return 'home'
    if market in ('Away win', 'Double Chance X2'):
        return 'away'
    side = str(row.get('handicap_side') or '').strip().lower()
    return side if market.startswith('Asian Handicap') and side in SIDES else None


def _nearest(nearby: Sequence[Mapping]) -> Optional[Mapping]:
    return min(nearby, key=lambda m: (m['days'], m['kickoff_utc'])) if nearby else None


def _match_text(team: str, m: Mapping) -> str:
    day = _utc(m['kickoff_utc']).strftime('%a')
    days = int(m['days'])
    span = 'same day' if days == 0 else f"{days} day{'s' if days != 1 else ''} {m['when']}"
    return f"{team} {m['competition']} {day} ({span})"


def assess(row: Mapping, inputs: Mapping) -> Dict[str, object]:
    """Every heads-up column for one ranked pick."""
    config = inputs['config']
    from performance_tracking import fixture_key
    fixture = (inputs.get('fixtures') or {}).get(fixture_key(row)) or {}
    offer = (inputs.get('offers') or {}).get(offer_key(row)) or {}
    backed = backed_side(row)
    other = None if backed is None else ('away' if backed == 'home' else 'home')
    first, second = (backed, other) if backed else ('home', 'away')
    team = {s: str(row.get(f'{s}_team') or '') for s in SIDES}
    facts = {s: fixture.get(s) or {} for s in SIDES}
    against, for_, context, unavailable = [], [], [], []
    fired = {'against': [], 'for': []}

    def add(fact, direction, text):
        (against if direction == 'against' else for_).append((FACTS.index(fact), f"{MINUS if direction == 'against' else '+'} {text}"))
        if fact not in fired[direction]:
            fired[direction].append(fact)

    # Congestion and rest need both teams' fixture lists: with either missing (fetch failed, skipped, not fetched)
    # both facts and their fields stay blank, and the cell says why instead of showing a half-known comparison.
    fetched = {s: (facts[s].get('upcoming_source') or {}).get('status') == FETCHED for s in SIDES}
    schedules = bool(fixture) and all(fetched.values())
    if not schedules:
        facts = {s: {k: v for k, v in facts[s].items() if k not in ('nearby', 'rest_days', 'last_match_utc')}
                 for s in SIDES}
    near = {s: facts[s].get('nearby') or [] for s in SIDES}
    if backed:
        if near[backed] and not near[other]:
            add('congestion', 'against', _match_text(team[backed], _nearest(near[backed])))
        elif near[other] and not near[backed]:
            add('congestion', 'for', _match_text(team[other], _nearest(near[other])))
    statuses = [(facts[s].get('upcoming_source') or {}).get('status') for s in SIDES]
    if fixture and not schedules:
        if FAILED in statuses or SKIPPED in statuses:
            unavailable.append('fixtures: fetch failed')
        else:
            unavailable.append('fixtures: not fetched (' + ', '.join(
                f"{team[s]}: {(facts[s].get('upcoming_source') or {}).get('reason') or 'unknown'}"
                for s in SIDES if not fetched[s]) + ')')
    # Rest.
    rest = {s: facts[s].get('rest_days') for s in SIDES}
    rule = config['rest']
    short, gap = int(rule['short_rest_max_days']), int(rule['advantage_min_days'])
    if backed and rest[backed] is not None and rest[other] is not None:
        if rest[backed] <= short and rest[other] >= rest[backed] + gap:
            add('rest', 'against', f"{team[backed]} short rest ({rest[backed]}d vs {rest[other]}d)")
        elif rest[other] <= short and rest[backed] >= rest[other] + gap:
            add('rest', 'for', f"{team[other]} short rest ({rest[other]}d vs {rest[backed]}d)")
    if rest[first] is not None and rest[second] is not None:
        context.append(f"rest {rest[first]}d vs {rest[second]}d")
    elif schedules:
        unavailable.append('rest: ' + ', '.join(f"{team[s]} ({facts[s].get('rest_reason') or 'unknown'})"
                                                for s in SIDES if rest[s] is None))
    # Price movement before selection.
    now, then = _number(offer.get('selection_fair')), _number(offer.get('earliest_fair'))
    move = None if now is None or then is None else 100 * (now - then)
    limit = float(config['price_movement']['min_points'])
    if move is not None and move <= -limit + TOLERANCE:
        add('price', 'against', f"price moved against since open ({signed(move)} pts)")
    elif move is not None and move >= limit - TOLERANCE:
        add('price', 'for', f"price moved towards the pick since open ({signed(move)} pts)")
    elif move is None:
        unavailable.append(f"price movement: {offer.get('reason') or 'not recorded'}")
    # Table and stakes (domestic leagues).
    table = {s: facts[s].get('table') for s in SIDES}
    ntp = {s: bool((table[s] or {}).get('nothing_to_play_for')) for s in SIDES}
    fight = {s: list((table[s] or {}).get('fighting') or []) for s in SIDES}
    within = config['stakes']['fighting_within_points']
    if backed and table[backed] and table[other]:
        if ntp[backed] and not ntp[other]:
            add('stakes', 'against', f"{team[backed]} nothing to play for")
        elif fight[other] and not fight[backed]:
            add('stakes', 'against', f"{team[other]} fighting for {', '.join(fight[other])} (within {within} pts), "
                                     f"{team[backed]} not")
        elif fight[backed] and ntp[other]:
            add('stakes', 'for', f"{team[other]} nothing to play for, {team[backed]} fighting for "
                                 f"{', '.join(fight[backed])}")
    league_rules = config['stakes']['leagues']
    if table[first] and table[second]:
        context.append(f"table {table_text(table[first])} vs {table_text(table[second])}")
    elif fixture and row.get('league') in league_rules:
        unavailable.append('table: ' + ', '.join(f"{team[s]} ({facts[s].get('table_reason') or 'unknown'})"
                                                 for s in SIDES if not table[s]))
    # Research gap (research minus cagey no-loss, points).
    gap = _number(row.get('gap_points'))
    need = float(config['research_gap']['min_points'])
    if gap is not None and gap <= -need + TOLERANCE:
        add('research', 'against', f"research {abs(gap):.0f} pts lower")
    elif gap is not None and gap >= need - TOLERANCE:
        add('research', 'for', f"research {gap:.0f} pts higher")
    elif gap is None:
        unavailable.append('research gap: one view missing')
    # Absences: FotMob pre-kickoff captures for runs that recorded them (since 3 Dec 2026); earlier runs replay
    # their recorded reason ("no source") unchanged.
    absence_columns = {}
    if absences_recorded(inputs):
        found = absence_facts(fixture.get('absences') or {}, backed, config['absences'], inputs.get('clock'))
        if found['direction'] in ('against', 'for'):
            add('absences', found['direction'], found['text'])
        elif found['direction'] == 'none':
            context.append(found['text'])
        else:
            unavailable.append(found['text'])
        absences_value, absence_columns = found['value'], found['columns']
    else:
        absences_value = config['absences'].get('reason') or 'no source'  # what every earlier run recorded
        unavailable.append(f'absences: {absences_value}')
    verdict = ('MIXED' if against and for_ else 'RED FLAG' if against else 'GREEN' if for_ else 'No flags')
    parts = [verdict, *[t for _, t in sorted(against, key=lambda x: x[0])], *[t for _, t in sorted(for_, key=lambda x: x[0])],
             *context, *unavailable]
    out = {'heads_up': SEP.join(parts), 'heads_up_direction': DIRECTIONS[verdict], 'heads_up_version': VERSION,
           'heads_up_backed_side': backed or 'none', 'heads_up_against': '; '.join(fired['against']) or None,
           'heads_up_for': '; '.join(fired['for']) or None, 'heads_up_unavailable': '; '.join(unavailable) or None,
           'heads_up_price_selection_fair': now, 'heads_up_price_earliest_fair': then,
           'heads_up_price_earliest_utc': offer.get('earliest_generated_utc'), 'heads_up_price_move_points': move,
           'heads_up_absences': absences_value}
    for s in SIDES:
        t = table[s] or {}
        nearby = facts[s].get('nearby') or []
        out.update({f'heads_up_{s}_rest_days': rest[s], f'heads_up_{s}_last_match_utc': facts[s].get('last_match_utc'),
                    f'heads_up_{s}_nearby': '; '.join(f"{m['competition']} {m['kickoff_utc']} ({m['days']}d {m['when']})"
                                                      for m in nearby) or None,
                    f'heads_up_{s}_position': t.get('position'), f'heads_up_{s}_points': t.get('points'),
                    f'heads_up_{s}_played': t.get('played'), f'heads_up_{s}_points_from_title': t.get('points_from_title'),
                    f'heads_up_{s}_points_from_europe': t.get('points_from_europe'),
                    f'heads_up_{s}_points_above_drop': t.get('points_above_drop'),
                    f'heads_up_{s}_nothing_to_play_for': (None if not t else 'yes' if ntp[s] else 'no'),
                    f'heads_up_{s}_fighting': (None if not t else ', '.join(fight[s]) or
                                               ('no' if t.get('fighting_applies', True) else 'first half'))})
    out.update(absence_columns)
    return out


def verdict(text) -> Optional[str]:
    """The verdict word a heads-up cell starts with (None for a blank cell)."""
    head = str(text or '').split(SEP, 1)[0].strip()
    return head if head in VERDICTS else None


def annotate(frame: pd.DataFrame, inputs: Optional[Mapping]) -> pd.DataFrame:
    """The frame with COLUMNS appended: filled on ranked picks (SHORTLISTED), blank elsewhere. `inputs` None (runs
    before the heads-up): the frame unchanged."""
    if inputs is None:
        return frame
    frame = frame.copy()
    for column in columns(inputs):
        frame[column] = None
    for i, row in zip(frame.index, frame.to_dict('records')):
        if row.get('new_master_decision') == 'SHORTLISTED':
            for column, value in assess(row, inputs).items():
                frame.at[i, column] = value
    return frame


def summary(frame: pd.DataFrame) -> Dict[str, object]:
    """The run's ranked picks by verdict and by fact (against / for)."""
    picks = frame.loc[frame.get('heads_up_version', pd.Series(index=frame.index, dtype=object)).eq(VERSION)] \
        if len(frame) else frame
    words = picks['heads_up'].map(verdict) if len(picks) else pd.Series(dtype=object)
    count = lambda column, fact: int(picks[column].fillna('').str.split('; ').map(lambda xs: fact in xs).sum()) \
        if len(picks) else 0
    out = {'version': VERSION, 'picks': int(len(picks)), 'by_verdict': {v: int(words.eq(v).sum()) for v in VERDICTS},
           'against': {f: count('heads_up_against', f) for f in FACTS},
           'for': {f: count('heads_up_for', f) for f in FACTS},
           'note': 'An alert to check a pick, not a verdict: no pick, rank, tier or label depends on it.'}
    if 'heads_up_absences_direction' in frame:  # runs that recorded absences (since 3 Dec 2026)
        directions = picks['heads_up_absences_direction'].fillna(NOT_RECORDED).astype(str) if len(picks) else \
            pd.Series(dtype=str)
        out['absences'] = {'version': ABSENCES_VERSION,
                           'by_direction': {d: int(directions.eq(d).sum()) for d in
                                            ('against', 'for', 'none', NOT_CAPTURED, NOT_MAPPED,
                                             ABSENCES_UNAVAILABLE, NOT_RECORDED)}}
    return out


# ---------------------------------------------------------------------------
# Weekly report: heads-up vs losses
# ---------------------------------------------------------------------------

def _week(value) -> str:
    when = _utc(value)
    if when is None:
        return 'unknown'
    iso = when.isocalendar()
    return f'{iso.year}-W{iso.week:02d}'


def losses_frame(graded: pd.DataFrame) -> pd.DataFrame:
    """Graded heads-up picks with lost (1/0), expected loss (1 - cagey no-loss, Pinnacle stand-in where the cagey
    view is missing), their difference, the kickoff week and the selection-to-close movement (points)."""
    from price_edge_tracking import NO_LOSS_STATUSES
    if not len(graded) or 'heads_up_version' not in graded or 'result_status' not in graded:
        return pd.DataFrame()
    frame = graded.loc[graded.heads_up_version.eq(VERSION) & graded.result_status.notna()].copy()
    if not len(frame):
        return frame
    column = lambda name: pd.to_numeric(frame[name], errors='coerce') if name in frame else         pd.Series(np.nan, index=frame.index)
    cagey, pinnacle = column('cagey_no_loss_probability'), column('pinnacle_no_loss_probability')
    frame['_lost'] = (~frame.result_status.isin(NO_LOSS_STATUSES)).astype(float)
    frame['_expected'] = 1 - cagey.fillna(pinnacle)
    frame = frame.loc[frame._expected.notna()].copy()
    frame['_diff'] = frame._lost - frame._expected
    frame['_week'] = frame.kickoff_utc.map(_week)
    frame['_kick'] = pd.to_datetime(frame.kickoff_utc, utc=True, errors='coerce')
    frame['_close_move'] = close_movement(frame)
    return frame


def close_movement(frame: pd.DataFrame) -> pd.Series:
    """Selection-to-close movement in points (grading only, never part of the heads-up): Pinnacle's fair close share
    for the bet (pinnacle_close_win_share, from the closing-odds collector) minus its fair share at selection;
    negative = moved against the pick."""
    close = pd.to_numeric(frame.get('pinnacle_close_win_share', pd.Series(index=frame.index, dtype=float)),
                          errors='coerce')
    at = pd.to_numeric(frame.get('heads_up_price_selection_fair', pd.Series(index=frame.index, dtype=float)),
                       errors='coerce')
    return 100 * (close - at)


def week_interval(values: pd.Series, weeks: pd.Series, draws: int, seed: int) -> Tuple[Optional[float], Optional[float]]:
    """95% interval of the group total, resampling whole kickoff weeks."""
    if not len(values):
        return None, None
    totals = pd.Series(values.to_numpy(), index=weeks.to_numpy()).groupby(level=0).sum().to_numpy()
    rng = np.random.default_rng(seed)
    sums = totals[rng.integers(0, len(totals), size=(int(draws), len(totals)))].sum(axis=1)
    return float(np.quantile(sums, 0.025)), float(np.quantile(sums, 0.975))


def group_figures(group: pd.DataFrame, halves: pd.Series, draws: int, seed: int) -> Dict[str, object]:
    low, high = week_interval(group['_diff'], group['_week'], draws, seed)
    first = group.loc[halves.loc[group.index]]
    second = group.loc[~halves.loc[group.index]]
    return {'picks': int(len(group)), 'losses': float(group._lost.sum()), 'expected': float(group._expected.sum()),
            'difference': float(group._diff.sum()), 'low95': low, 'high95': high,
            'first_half': float(first._diff.sum()), 'second_half': float(second._diff.sum())}


def review(graded: pd.DataFrame, config: Optional[Mapping] = None) -> Dict[str, object]:
    """Heads-up vs losses: for each fact (against and for), each verdict, red flags vs the rest and the
    selection-to-close movement against the pick, graded picks split into groups with actual losses, expected losses
    from the cagey no-loss probability, actual minus expected and its 95% interval (whole kickoff weeks resampled).
    A group is a proven warning sign only under the bar declared in the config before any data: at least
    min_graded_picks graded picks in total, at least min_flagged_picks in the group, the interval entirely above zero
    and actual minus expected above zero in both halves of the sample (split by kickoff date)."""
    config = config or load_config()
    bar = config['report']
    draws, seed = int(bar['draws']), int(bar['seed'])
    frame = losses_frame(graded)
    total = int(len(frame))
    if total:
        order = frame.sort_values('_kick', kind='stable').index
        halves = pd.Series(False, index=frame.index)
        halves.loc[order[:math.ceil(total / 2)]] = True
    else:
        halves = pd.Series(dtype=bool)
    min_total, min_group = int(bar['min_graded_picks']), int(bar['min_flagged_picks'])

    def status(fig: Mapping, warning: bool) -> str:
        if total < min_total or fig['picks'] < min_group:
            return 'collecting'
        if not warning:
            return 'context'
        proven = (fig['low95'] is not None and fig['low95'] > 0 and fig['first_half'] > 0 and fig['second_half'] > 0)
        return 'PROVEN WARNING SIGN' if proven else 'not proven'

    def split(mask: pd.Series, flagged: str, rest: str, warning: bool) -> List[dict]:
        out = []
        for name, part, warn in ((flagged, frame.loc[mask], warning), (rest, frame.loc[~mask], False)):
            fig = group_figures(part, halves, draws, seed) if len(part) else {
                'picks': 0, 'losses': 0.0, 'expected': 0.0, 'difference': 0.0, 'low95': None, 'high95': None,
                'first_half': 0.0, 'second_half': 0.0}
            fig.update(group=name, status=status(fig, warn), warning_test=warn)
            out.append(fig)
        return out

    def has(column: str, fact: str) -> pd.Series:
        if not total:
            return pd.Series(dtype=bool)
        return frame.get(column, pd.Series(index=frame.index, dtype=object)).fillna('').astype(str).str.split('; ') \
            .map(lambda xs: fact in xs)
    tables = {}
    for fact in FACTS:
        tables[f'against: {fact}'] = split(has('heads_up_against', fact), f'{fact} against the pick', 'the rest', True)
        tables[f'for: {fact}'] = split(has('heads_up_for', fact), f'{fact} for the pick', 'the rest', False)
    words = frame['heads_up'].map(verdict) if total else pd.Series(dtype=object)
    verdicts = []
    for word in VERDICTS:
        part = frame.loc[words.eq(word)] if total else frame
        fig = group_figures(part, halves, draws, seed) if len(part) else {
            'picks': 0, 'losses': 0.0, 'expected': 0.0, 'difference': 0.0, 'low95': None, 'high95': None,
            'first_half': 0.0, 'second_half': 0.0}
        fig.update(group=word, status=status(fig, word == 'RED FLAG'), warning_test=word == 'RED FLAG')
        verdicts.append(fig)
    tables['verdict: red flags vs the rest'] = split(words.eq('RED FLAG') if total else pd.Series(dtype=bool),
                                                     'RED FLAG', 'the rest', True)
    # Absences (since 3 Dec 2026) by their own direction and the cell's verdict (red / amber / green); picks from
    # runs before absences were recorded form their own group.
    absent = (frame.get('heads_up_absences_direction', pd.Series(index=frame.index, dtype=object))
              .fillna(BEFORE_ABSENCES).astype(str)) if total else pd.Series(dtype=str)
    groups = []
    for name, mask, warn in absence_groups(absent, words):
        part = frame.loc[mask] if total else frame
        fig = group_figures(part, halves, draws, seed) if len(part) else {
            'picks': 0, 'losses': 0.0, 'expected': 0.0, 'difference': 0.0, 'low95': None, 'high95': None,
            'first_half': 0.0, 'second_half': 0.0}
        fig.update(group=name, status=status(fig, warn), warning_test=warn)
        groups.append(fig)
    tables['absences: by verdict'] = groups
    limit = float(config['close_movement']['min_points'])
    moved = frame['_close_move'] <= -limit + TOLERANCE if total else pd.Series(dtype=bool)
    closes = int(frame['_close_move'].notna().sum()) if total else 0
    tables['grading fact: selection-to-close movement'] = split(
        moved, f'price moved {limit:.0f}+ pts against the pick after selection', 'the rest (or no close)', True)
    proven = [f"{key}: {fig['group']}" for key, rows in tables.items() for fig in rows
              if fig['status'] == 'PROVEN WARNING SIGN']
    proven += [f"verdict: {fig['group']}" for fig in verdicts if fig['status'] == 'PROVEN WARNING SIGN']
    return {'version': VERSION, 'graded_picks': total, 'picks_with_close': closes,
            'bar': {'min_graded_picks': min_total, 'min_flagged_picks': min_group, 'declared': bar['declared']},
            'status': 'collecting' if total < min_total else ('PROVEN WARNING SIGN' if proven else 'nothing proven'),
            'proven': proven, 'verdicts': verdicts, 'tables': tables,
            'rule': (f'a proven warning sign needs at least {min_total} graded master picks in total, at least '
                     f'{min_group} in the flagged group, actual minus expected losses with a 95% interval (whole '
                     'kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves '
                     'of the sample split by kickoff date'),
            'note': ('Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is '
                     'missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many '
                     'facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule '
                     'for Paul\'s decision through the release gate; nothing changes automatically.')}


BEFORE_ABSENCES = 'before absences'


def absence_groups(absent: pd.Series, words: pd.Series) -> List[Tuple[str, pd.Series, bool]]:
    """(group, mask, warning test) for the review's absences table: absences against the pick by the cell's verdict
    (RED FLAG red, MIXED amber), for the pick (GREEN, MIXED), captured but neither way, not captured / not mapped /
    unavailable, and picks from runs before absences were recorded."""
    against, for_ = absent.eq('against'), absent.eq('for')
    return [('absences against the pick, RED FLAG (red)', against & words.eq('RED FLAG'), True),
            ('absences against the pick, MIXED (amber)', against & words.eq('MIXED'), True),
            ('absences for the pick, GREEN', for_ & words.eq('GREEN'), False),
            ('absences for the pick, MIXED (amber)', for_ & words.eq('MIXED'), False),
            ('absences captured, neither way', absent.eq('none'), False),
            ('absences not captured, not mapped or unavailable',
             absent.isin([NOT_CAPTURED, NOT_MAPPED, ABSENCES_UNAVAILABLE, NOT_RECORDED]), False),
            ('runs before absences were recorded (3 Dec 2026)', absent.eq(BEFORE_ABSENCES), False)]


def report_lines(review_: Optional[Mapping]) -> List[str]:
    """The weekly report's "Heads-up vs losses" section."""
    if not review_:
        return []
    fmt = lambda v: 'n/a' if v is None else f'{v:+.1f}'

    def row(fig):
        interval = 'n/a' if fig['low95'] is None else f"{fmt(fig['low95'])} to {fmt(fig['high95'])}"
        return (f"| {fig['group']} | {fig['picks']} | {fig['losses']:.0f} | {fig['expected']:.1f} | "
                f"{fmt(fig['difference'])} | {interval} | {fmt(fig['first_half'])} / {fmt(fig['second_half'])} | "
                f"{fig['status']} |")
    head = ['| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |',
            '|---|---|---|---|---|---|---|---|']
    lines = ['## Heads-up vs losses', '',
             f"Graded master picks with a heads-up: {review_['graded_picks']} (closes known for "
             f"{review_['picks_with_close']}). Status: **{review_['status']}**"
             + (f" ({review_['graded_picks']} of {review_['bar']['min_graded_picks']} graded picks)"
                if review_['status'] == 'collecting' else '') + '.',
             f"Bar (declared {review_['bar']['declared']}): {review_['rule']}.",
             review_['note'], '']
    if review_['proven']:
        lines += ['Proven warning signs (candidate rules for Paul\'s decision): ' + '; '.join(review_['proven']), '']
    lines += ['Verdicts:', '', *head, *[row(fig) for fig in review_['verdicts']], '']
    for key, rows in review_['tables'].items():
        lines += [f'{key[0].upper()}{key[1:]}:', '', *head, *[row(fig) for fig in rows], '']
    return lines
