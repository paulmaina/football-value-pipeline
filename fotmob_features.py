"""FotMob feature builder for the research model (docs/plan.md, Phase 9 step 6). Read live and offline.

Live, the domestic research model reads its xG (``FotmobFeaturesV2``, research_no_loss_live.py): C6S2's goal rates
blend C6's with FotMob xG rates, and A2 is built on C6S2's, so the domestic research probabilities and the value
shortlist's no-loss probability depend on it (C6's rates without fresh features). UCL and UEL's do not. The live
forecast run's master Heads-up freezes in its run summary each master pick's pre-kickoff absences
(``FotmobFeatures.absences`` with the alias file's team IDs, ``load_aliases``; step 8, 3 Dec 2026) and FotMob facts
(``FotmobFeaturesV2``). The weekly performance review reports the store ("FotMob store", report only). Offline,
research candidate C6F-xG (step 7, research_xg.py; harness feature candidates) reads it.

Input: the compact export the FotMob collector writes (``.football_cache/fotmob/<league_key>/<yyyy-yyyy>.jsonl``,
schema ``fotmob-features-2`` or ``-3``), read through pipeline team names only. A line whose home or away pipeline name is
null (a FotMob team not yet in ``fotmob_collector/fotmob_team_aliases.json``) can't be matched to the training
history, so it is skipped and counted. Only the fields in ``IDENTITY_FIELDS`` and ``STATISTICS`` are read; a line
carrying any key that looks like odds, a probability, a prediction, momentum or a bet is refused, so the module
fails rather than passes such a value on (the research model stays independent of bookmaker odds).

``FotmobFeatures.as_of(team, league_key, cutoff_utc, window=N)`` uses only matches that finished before the cutoff
(kickoff plus ``match_duration_minutes`` before it; a match finished at or after the cutoff is never used):

* rolling means of goals, xG, xGOT, shots, shots on target, big chances, non-penalty xG, open-play and set-piece
  xG, touches in the opposition box and penalty goals, for and against, over the team's last N league matches, each
  with the number of matches that had the value (missing stays missing, never zero), each used match's own values
  (``per_match``), and the xG form shrunk towards the goals form by ``xg_shrinkage_matches`` (0: no shrinkage);
* days since the last match and matches in the last 7 and 14 days across every stored competition (the eight
  leagues, UCL and UEL; domestic cups aren't collected), identified across competitions by FotMob team ID;
* the kickoff of the latest match used;
* pre-kickoff absences, from prematch captures taken before the cutoff only, newest first ("not captured" when
  there is none, which is every team today).

Staleness: the team's last N league matches in the training history the research model uses (domestic:
``training_history``, the pipeline's own loaders down to ``combined_training_history``; UCL/UEL:
``european_results.load``), each matched by pairing and date to a stored match finished before the cutoff. If any
is missing the result is ``stale=True`` with the missing matches listed and no features at all: features are never
computed from an incomplete window. The same export, history and cutoff always give the same output.
"""
from __future__ import annotations

import json
import math
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / 'fotmob_features_config.json'
EXPORT_DIR = ROOT / '.football_cache' / 'fotmob'
ALIASES_PATH = ROOT / 'fotmob_collector' / 'fotmob_team_aliases.json'
PREMATCH = 'prematch'
SCHEMA_VERSION = 'fotmob-features-4'  # the collector's current export schema
# Schemas read: 3 (plan Phase 10 step 1, 7 Dec 2026) keeps every schema 2 field in place and appends blocks only the
# v2 builder reads, so the fields v1 reads are the same in every schema; 4 (Phase 10 F-dominance) appends one
# post-match value per side, shotmap_xpts (expected points from the shot map), read by the v2 builder only.
SCHEMA_VERSIONS = ('fotmob-features-2', 'fotmob-features-3', 'fotmob-features-4')
PREMATCH_SCHEMAS = ('fotmob-prematch-1', 'fotmob-prematch-2')
# The collector's own guard (fotmob_collector/football_research/features.py, FORBIDDEN_KEY), repeated here so the
# reader refuses what the writer must never write; tests keep the two identical.
FORBIDDEN_KEY = re.compile(r'odds|probab|predict|momentum|bet', re.IGNORECASE)
POST_MATCH = 'post_match'
# The only export fields this module reads.
IDENTITY_FIELDS = ('schema_version', 'match_id', 'league_key', 'season', 'kickoff_utc',
                   'home_fotmob_team_id', 'away_fotmob_team_id', 'home_team', 'away_team')
STATISTICS = ('goals', 'xg', 'xgot', 'shots', 'shots_on_target', 'big_chances',
              'npxg', 'xg_open_play', 'xg_set_play', 'touches_opp_box', 'penalty_goals')  # the last five: schema 2
POST_MATCH_FIELDS = tuple(f'{side}_{name}' for name in STATISTICS for side in ('home', 'away'))
PREMATCH_FIELDS = ('schema_version', 'match_id', 'league_key', 'kickoff_utc', 'home_fotmob_team_id',
                   'away_fotmob_team_id', 'captured_at_utc', 'injured', 'suspended', 'doubtful', 'lineup')
ABSENCE_LISTS = ('injured', 'suspended', 'doubtful')
PLAYER_FIELDS = ('player_id', 'name', 'reason', 'expected_return')
NOT_CAPTURED = 'not captured'
CAPTURED = 'captured'
STALE_MISSING = 'missing matches'
STALE_NO_HISTORY = 'no training history'
STALE_NO_MATCHES = 'no league matches in the training history'
EUROPEAN = ('UCL', 'UEL')
CONFIG_KEYS = ('version', 'window', 'match_duration_minutes', 'date_tolerance_days', 'congestion_days',
               'xg_shrinkage_matches')
ROUND = 6


# --- configuration ------------------------------------------------------------------------------------------------

def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """The feature settings; every key is required and checked (nothing in it is fitted)."""
    cfg = json.loads(Path(path).read_text(encoding='utf-8'))
    missing = [k for k in CONFIG_KEYS if k not in cfg]
    if missing:
        raise ValueError(f'fotmob_features_config.json lacks {", ".join(missing)}')
    for key in ('window', 'match_duration_minutes'):
        if not _positive_int(cfg[key]):
            raise ValueError(f'{key} must be a positive whole number')
    if not (_positive_int(cfg['date_tolerance_days']) or cfg['date_tolerance_days'] == 0):
        raise ValueError('date_tolerance_days must be a whole number of days')
    days = cfg['congestion_days']
    if not (isinstance(days, list) and days and all(_positive_int(d) for d in days)):
        raise ValueError('congestion_days must list positive whole numbers of days')
    shrink = cfg['xg_shrinkage_matches']
    if isinstance(shrink, bool) or not isinstance(shrink, (int, float)) or not math.isfinite(shrink) or shrink < 0:
        raise ValueError('xg_shrinkage_matches must be a number at least 0')
    return cfg


def _positive_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


# --- the export -----------------------------------------------------------------------------------------------------

def utc(value: Any) -> datetime:
    """An aware UTC datetime from an ISO string or datetime (a naive value is read as UTC)."""
    if isinstance(value, datetime):
        stamp = value
    elif isinstance(value, str) and value.strip():
        stamp = datetime.fromisoformat(value.strip().replace('Z', '+00:00'))
    elif hasattr(value, 'to_pydatetime'):
        stamp = value.to_pydatetime()
    else:
        raise ValueError(f'Not a timestamp: {value!r}')
    return stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp.astimezone(timezone.utc)


def iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def refuse_odds_keys(value: Any, where: str) -> None:
    """Raise on any key, at any depth, that looks like odds, a probability, a prediction, momentum or a bet."""
    if isinstance(value, dict):
        for key, item in value.items():
            if FORBIDDEN_KEY.search(str(key)):
                raise ValueError(f'{where}: odds-like key {key!r} refused (the research model stays odds-free)')
            refuse_odds_keys(item, where)
    elif isinstance(value, list):
        for item in value:
            refuse_odds_keys(item, where)


@dataclass(frozen=True)
class Match:
    """One stored, finished match with both pipeline names resolved (allowlisted fields only)."""
    match_id: str
    league_key: str
    season: str
    kickoff: datetime
    home_team: str
    away_team: str
    home_id: str | None
    away_id: str | None
    stats: tuple[tuple[str, float | None], ...]  # POST_MATCH_FIELDS order
    # Schema 3 only (plan Phase 10 step 1): the other post-match values, the lineups and the venue; read by the v2
    # builder below, never by the v1 features (whose output is the same for schema 2 and 3).
    detail: Any = field(default=None, compare=False, repr=False)

    def stat(self, side: str, name: str) -> float | None:
        return dict(self.stats)[f'{side}_{name}']

    def extra(self, side: str | None, name: str) -> float | None:
        """A schema 3 post-match value (``side`` None for a match-level value such as the attendance)."""
        if not self.detail:
            return None
        key = name if side is None else f'{side}_{name}'
        values = self.detail['post']
        return values[key] if key in values else (dict(self.stats).get(key) if side else None)


def _value(value: Any, where: str, key: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{where}: {key} is not a number or null')
    return float(value)


def _season_slug(season: str) -> str:
    return str(season).replace('/', '-')


def parse_line(line: dict[str, Any], where: str) -> dict[str, Any]:
    """The allowlisted fields of one export line, schema checked; odds-like keys refused."""
    if not isinstance(line, dict):
        raise ValueError(f'{where}: not a JSON object')
    refuse_odds_keys(line, where)
    if line.get('schema_version') not in SCHEMA_VERSIONS:
        raise ValueError(f'{where}: schema {line.get("schema_version")!r}, expected one of {", ".join(SCHEMA_VERSIONS)}')
    missing = [k for k in IDENTITY_FIELDS if k not in line]
    post = line.get(POST_MATCH)
    if not isinstance(post, dict):
        missing.append(POST_MATCH)
    else:
        missing += [f'{POST_MATCH}.{k}' for k in POST_MATCH_FIELDS if k not in post]
    if missing:
        raise ValueError(f'{where}: missing {", ".join(missing)}')
    out = {k: line[k] for k in IDENTITY_FIELDS}
    for key in ('match_id', 'league_key', 'season', 'kickoff_utc'):
        if not isinstance(out[key], str) or not out[key]:
            raise ValueError(f'{where}: {key} must be text')
    for key in ('home_team', 'away_team', 'home_fotmob_team_id', 'away_fotmob_team_id'):
        if out[key] is not None and (not isinstance(out[key], str) or not out[key]):
            raise ValueError(f'{where}: {key} must be text or null')
    out['kickoff'] = utc(out['kickoff_utc'])
    out[POST_MATCH] = {k: _value(post[k], where, k) for k in POST_MATCH_FIELDS}
    out['detail'] = _detail(line, where) if line['schema_version'] in DETAIL_SCHEMAS else None
    return out


SCHEMA_3 = 'fotmob-features-3'
DETAIL_SCHEMAS = (SCHEMA_3, 'fotmob-features-4')  # lines carrying the lineups, venue and the other post-match values
LINEUP_COLUMNS = ('player_id', 'starter', 'position_id', 'age', 'market_value', 'minutes', 'sub_in_minute',
                  'sub_out_minute')
VENUE_FIELDS = ('referee_name', 'referee_id', 'stadium_name', 'stadium_city', 'stadium_country', 'stadium_lat',
                'stadium_long', 'stadium_capacity', 'stadium_surface')


def _detail(line: dict[str, Any], where: str) -> dict[str, Any]:
    """A schema 3 line's other post-match values, lineups and venue (weather is not read: plan Phase 10 step 2)."""
    post = {k: _value(v, where, k) for k, v in line[POST_MATCH].items() if k not in POST_MATCH_FIELDS}
    lineups = line.get('lineups')
    if not isinstance(lineups, dict):
        raise ValueError(f'{where}: lineups missing')
    sides = {}
    for side in ('home', 'away'):
        team = lineups.get(side)
        if not isinstance(team, dict) or not isinstance(team.get('players'), list):
            raise ValueError(f'{where}: lineups.{side} malformed')
        rows = []
        for row in team['players']:
            if not isinstance(row, list) or len(row) != len(LINEUP_COLUMNS) or not isinstance(row[0], str):
                raise ValueError(f'{where}: lineups.{side} row malformed')
            rows.append((row[0], bool(row[1]), *(_value(v, where, c) for v, c in zip(row[2:], LINEUP_COLUMNS[2:]))))
        sides[side] = {'team_id': team.get('team_id'), 'players': tuple(rows)}
    venue = line.get('venue')
    if not isinstance(venue, dict):
        raise ValueError(f'{where}: venue missing')
    return {'post': post, 'lineups': sides, 'venue': {k: venue.get(k) for k in VENUE_FIELDS}}


class FotmobStore:
    """The compact export as read through pipeline team names (see ``load_export``)."""

    def __init__(self, matches: Iterable[Match], summary: dict[str, Any]):
        self.matches = tuple(sorted(matches, key=lambda m: (m.kickoff, m.match_id)))
        self.summary = summary
        self._by_league: dict[tuple[str, str], list[Match]] = defaultdict(list)
        self._ids: dict[tuple[str, str], set[str]] = defaultdict(set)
        self._by_id: dict[str, list[Match]] = defaultdict(list)
        for m in self.matches:
            for side, team, team_id in (('home', m.home_team, m.home_id), ('away', m.away_team, m.away_id)):
                self._by_league[(m.league_key, team)].append(m)
                if team_id:
                    self._ids[(m.league_key, team)].add(team_id)
                    self._by_id[team_id].append(m)

    def league_matches(self, team: str, league_key: str) -> list[Match]:
        """The team's stored matches in that competition, oldest first."""
        return list(self._by_league.get((league_key, team), ()))

    def team_ids(self, team: str, league_key: str) -> frozenset[str]:
        """FotMob team IDs behind a pipeline name in one competition (the same club carries one ID everywhere)."""
        return frozenset(self._ids.get((league_key, team), ()))

    def all_matches(self, team_ids: Iterable[str]) -> list[Match]:
        """Every stored match, in any competition, of these FotMob team IDs, oldest first."""
        seen: dict[str, Match] = {}
        for team_id in sorted(team_ids):
            for m in self._by_id.get(team_id, ()):
                seen[m.match_id] = m
        return sorted(seen.values(), key=lambda m: (m.kickoff, m.match_id))


def load_export(export_dir: Path = EXPORT_DIR) -> FotmobStore:
    """Every ``<league_key>/<yyyy-yyyy>.jsonl`` under the export folder (prematch captures excluded).

    Raises on a schema error, an odds-like key, a file holding another league or season, or a duplicate match.
    Lines with a null pipeline name are skipped and counted (``summary['skipped']``, ``unresolved_team_sides``)."""
    export_dir = Path(export_dir)
    matches: list[Match] = []
    seen: set[str] = set()
    lines: Counter[tuple[str, str]] = Counter()
    unresolved: Counter[str] = Counter()
    skipped: Counter[str] = Counter()
    files = sorted(p for p in export_dir.glob('*/*.jsonl') if p.parent.name != PREMATCH) if export_dir.exists() else []
    for path in files:
        league_dir, season_slug = path.parent.name, path.stem
        for number, text in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if not text.strip():
                continue
            where = f'{path.parent.name}/{path.name}:{number}'
            try:
                raw = json.loads(text)
            except ValueError as exc:
                raise ValueError(f'{where}: not JSON ({exc})') from None
            line = parse_line(raw, where)
            if line['league_key'] != league_dir or _season_slug(line['season']) != season_slug:
                raise ValueError(f'{where}: line for {line["league_key"]} {line["season"]} in the wrong file')
            if line['match_id'] in seen:
                raise ValueError(f'{where}: match {line["match_id"]} stored twice')
            seen.add(line['match_id'])
            lines[(line['league_key'], line['season'])] += 1
            nulls = (line['home_team'] is None) + (line['away_team'] is None)
            if nulls:
                unresolved[line['league_key']] += nulls
                skipped['unresolved_pipeline_name'] += 1
                continue
            matches.append(Match(line['match_id'], line['league_key'], line['season'], line['kickoff'],
                                 line['home_team'], line['away_team'], line['home_fotmob_team_id'],
                                 line['away_fotmob_team_id'], tuple(line[POST_MATCH].items()), line['detail']))
    summary = {
        'export_dir': export_dir.as_posix(),
        'lines': sum(lines.values()),
        'matches_by_league_season': {f'{k[0]} {k[1]}': v for k, v in sorted(lines.items())},
        'unresolved_team_sides': dict(sorted(unresolved.items())),
        'skipped': dict(sorted(skipped.items())),
        'matches_read': len(matches),
    }
    return FotmobStore(matches, summary)


# --- training history -----------------------------------------------------------------------------------------------

def history_rows(frame: Any) -> list[tuple[date, str, str]]:
    """(match day, home, away) of a training history (a DataFrame with Date, HomeTeam and AwayTeam, or rows)."""
    if frame is None:
        return []
    records = frame.to_dict('records') if hasattr(frame, 'to_dict') else list(frame)
    out = []
    for r in records:
        day = r['Date']
        if isinstance(day, datetime):  # pandas Timestamps are datetimes
            day = day.date()
        elif isinstance(day, str):
            day = date.fromisoformat(day[:10])
        elif not isinstance(day, date):
            raise ValueError(f'Training history date {day!r} is not a date')
        out.append((day, str(r['HomeTeam']), str(r['AwayTeam'])))
    return sorted(out)


def training_history(league_key: str, now: Any, cache: Path | None = None) -> Any:
    """The results the research model trains on for this league at ``now``, from the committed cache only.

    Domestic: the pipeline's own offline season loader (``FootballDataUK.history`` with downloads off, as the live
    forecast run builds it: each season file validated and tagged with its ``Season`` code, results dated before
    ``now``'s day only) over the live run's domestic season count, then
    ``bbs_integration.combined_training_history`` and ``api_football_integration.augment_history``, in the order
    ``FootballValuePipelineV2._history_for_league`` applies them. UCL/UEL: ``european_results.load``. No network
    request is made."""
    import pandas as pd
    import league_registry
    cache = Path(cache or ROOT / '.football_cache')
    if not cache.is_dir():  # checked here: the season loader would create the folder
        raise FileNotFoundError(f'No cache folder {cache}')
    clock = pd.Timestamp(utc(now))
    if league_key in EUROPEAN:
        import european_results
        return european_results.load(cache, league_key, clock)
    from api_football_integration import augment_history
    from bbs_integration import combined_training_history
    from football_value_pipeline_v2_standalone import LEAGUES, FootballDataUK
    # The live run's domestic default (football_value_pipeline_v2_standalone.history_windows).
    seasons_back = league_registry.history_seasons(league_registry.FOOTBALL_DATA_UK)
    moment = clock.to_pydatetime()
    source = FootballDataUK(cache_dir=cache, force_refresh=False, allow_training_download=False)
    history = source.history(LEAGUES[league_key], seasons_back=seasons_back, now=moment)
    result = combined_training_history(history, cache, league_key, moment, seasons_back)
    return augment_history(result, cache, league_key, moment, seasons_back)


# --- prematch captures ---------------------------------------------------------------------------------------------

def load_prematch(export_dir: Path = EXPORT_DIR) -> list[dict[str, Any]]:
    """Every pre-kickoff capture (``prematch/<yyyy-mm>.jsonl``), allowlisted fields only; odds-like keys refused."""
    folder = Path(export_dir) / PREMATCH
    out = []
    for path in sorted(folder.glob('*.jsonl')) if folder.exists() else []:
        for number, text in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if not text.strip():
                continue
            where = f'{PREMATCH}/{path.name}:{number}'
            raw = json.loads(text)
            refuse_odds_keys(raw, where)
            if raw.get('schema_version') not in PREMATCH_SCHEMAS:
                raise ValueError(f'{where}: schema {raw.get("schema_version")!r}')
            missing = [k for k in PREMATCH_FIELDS if k not in raw]
            if missing:
                raise ValueError(f'{where}: missing {", ".join(missing)}')
            entry = {k: raw[k] for k in PREMATCH_FIELDS}
            entry['captured'], entry['kickoff'] = utc(raw['captured_at_utc']), utc(raw['kickoff_utc'])
            out.append(entry)
    return out


def load_aliases(path: Path = ALIASES_PATH) -> dict[tuple[str, str], frozenset[str]]:
    """FotMob team IDs per (league key, pipeline team name), from ``fotmob_team_aliases.json`` only (the collector's
    alias file: domestic football-data.co.uk names, UCL/UEL ``european_results.py`` names)."""
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    leagues = data.get('leagues') if isinstance(data, dict) else None
    if not isinstance(leagues, dict):
        raise ValueError(f'{Path(path).name}: no leagues')
    out: dict[tuple[str, str], set[str]] = defaultdict(set)
    for league_key, teams in leagues.items():
        for team_id, entry in (teams or {}).items():
            name = (entry or {}).get('pipeline_name') if isinstance(entry, dict) else None
            if isinstance(name, str) and name:
                out[(str(league_key), name)].add(str(team_id))
    return {key: frozenset(ids) for key, ids in out.items()}


def _players(entries: Any, side: str) -> list[dict[str, Any]]:
    return [{k: p.get(k) for k in PLAYER_FIELDS} for p in entries or []
            if isinstance(p, dict) and p.get('team_side') == side]


# --- features -------------------------------------------------------------------------------------------------------

def _mean(values: list[float | None]) -> dict[str, Any]:
    present = [v for v in values if v is not None]
    return {'mean': round(sum(present) / len(present), ROUND) if present else None, 'n': len(present)}


class FotmobFeatures:
    """Features from one export, checked against the training histories the research model uses.

    ``histories`` maps a league key to that league's training history (a DataFrame or rows with Date, HomeTeam and
    AwayTeam), or is a callable ``(league_key) -> history``; a league without one gives ``stale=True``. ``aliases``
    (``load_aliases``) adds the alias file's FotMob team IDs to those of the store, so a team with no stored match yet
    is still found in the prematch captures."""

    def __init__(self, store: FotmobStore, histories: Mapping[str, Any] | Callable[[str], Any] | None = None,
                 config: dict[str, Any] | None = None, prematch: list[dict[str, Any]] | None = None,
                 aliases: Mapping[tuple[str, str], Iterable[str]] | None = None):
        self.store = store
        self.config = config or load_config()
        self.prematch = list(prematch or [])
        self.aliases = {key: frozenset(ids) for key, ids in (aliases or {}).items()}
        self._histories = histories
        self._rows: dict[str, list[tuple[date, str, str]] | None] = {}

    def team_ids(self, team: str, league_key: str) -> frozenset[str]:
        """FotMob team IDs behind a pipeline name in one competition: the store's and the alias file's."""
        return self.store.team_ids(team, league_key) | self.aliases.get((league_key, team), frozenset())

    @classmethod
    def from_export(cls, export_dir: Path = EXPORT_DIR, histories=None, config=None) -> 'FotmobFeatures':
        return cls(load_export(export_dir), histories, config, load_prematch(export_dir))

    def history(self, league_key: str) -> list[tuple[date, str, str]] | None:
        if league_key not in self._rows:
            source = self._histories
            frame = source(league_key) if callable(source) else (source or {}).get(league_key)
            self._rows[league_key] = None if frame is None else history_rows(frame)
        return self._rows[league_key]

    def finished_before(self, match: Match, cutoff: datetime) -> bool:
        """True only when the match had finished before the cutoff (kickoff plus the configured duration)."""
        return match.kickoff + timedelta(minutes=self.config['match_duration_minutes']) < cutoff

    def staleness(self, team: str, league_key: str, cutoff_utc: Any, window: int | None = None) -> dict[str, Any]:
        """The team's last N league matches in the training history (match days before the cutoff's day), each
        matched to a stored match finished before the cutoff. Any unmatched one makes the window stale."""
        cutoff = utc(cutoff_utc)
        window = window or self.config['window']
        rows = self.history(league_key)
        if rows is None:
            return {'stale': True, 'stale_reason': STALE_NO_HISTORY, 'history_matches': 0, 'missing': [],
                    'matched': []}
        played = [r for r in rows if r[0] < cutoff.date() and team in (r[1], r[2])][-window:]
        if not played:
            return {'stale': True, 'stale_reason': STALE_NO_MATCHES, 'history_matches': 0, 'missing': [],
                    'matched': []}
        stored = self.store.league_matches(team, league_key)
        tolerance = self.config['date_tolerance_days']
        matched, missing, used = [], [], set()
        for day, home, away in played:
            options = [m for m in stored if m.home_team == home and m.away_team == away and m.match_id not in used
                       and abs((m.kickoff.date() - day).days) <= tolerance and self.finished_before(m, cutoff)]
            if options:
                best = min(options, key=lambda m: (abs((m.kickoff.date() - day).days), m.kickoff, m.match_id))
                used.add(best.match_id)
                matched.append(best)
            else:
                missing.append({'date': day.isoformat(), 'home_team': home, 'away_team': away})
        return {'stale': bool(missing), 'stale_reason': STALE_MISSING if missing else None,
                'history_matches': len(played), 'missing': missing, 'matched': matched}

    def absences(self, team: str, league_key: str, cutoff_utc: Any, match_id: str | None = None, *,
                 side: str | None = None, kickoff_utc: Any = None,
                 kickoff_tolerance_hours: float | None = None) -> dict[str, Any]:
        """The newest pre-kickoff capture taken before the cutoff of a match not yet kicked off at the cutoff
        (``match_id`` narrows it to one match; ``side`` to captures with the team on that side; ``kickoff_utc`` to
        matches kicking off within ``kickoff_tolerance_hours`` of it, so a team's later match is never read for an
        earlier one); the team's own absences from it. "not captured" when none."""
        cutoff = utc(cutoff_utc)
        ids = self.team_ids(team, league_key)
        kickoff = utc(kickoff_utc) if kickoff_utc is not None else None
        tolerance = timedelta(hours=float(kickoff_tolerance_hours or 0))
        options = []
        for entry in self.prematch:
            if not (entry['captured'] < cutoff <= entry['kickoff']) or entry['league_key'] != league_key:
                continue
            if match_id is not None and str(entry['match_id']) != str(match_id):
                continue
            if kickoff is not None and abs(entry['kickoff'] - kickoff) > tolerance:
                continue
            found = ('home' if str(entry['home_fotmob_team_id']) in ids else
                     'away' if str(entry['away_fotmob_team_id']) in ids else None)
            if found and (side is None or found == side):
                options.append((entry['captured'], str(entry['match_id']), found, entry))
        if not options:
            return {'status': NOT_CAPTURED}
        options.sort(key=lambda o: (o[0], o[1]), reverse=True)
        captured, found_id, side, entry = options[0]
        return {'status': CAPTURED, 'match_id': found_id, 'captured_at_utc': iso(captured), 'side': side,
                **{name: _players(entry[name], side) for name in ABSENCE_LISTS}, 'lineup': entry['lineup'],
                'captures_before_cutoff': len(options)}

    def as_of(self, team: str, league_key: str, cutoff_utc: Any, window: int | None = None,
              match_id: str | None = None) -> dict[str, Any]:
        """Features for one team at one cutoff; ``features`` is None whenever the window is stale."""
        cutoff = utc(cutoff_utc)
        window = window or self.config['window']
        check = self.staleness(team, league_key, cutoff, window)
        out = {
            'version': self.config['version'],
            'team': team,
            'league_key': league_key,
            'cutoff_utc': iso(cutoff),
            'window': window,
            'stale': check['stale'],
            'stale_reason': check['stale_reason'],
            'history_matches': check['history_matches'],
            'missing': check['missing'],
            'features': None,
            'absences': self.absences(team, league_key, cutoff, match_id),
        }
        if not check['stale']:
            out['features'] = self._features(team, league_key, cutoff, check['matched'])
        return out

    def _features(self, team: str, league_key: str, cutoff: datetime, used: list[Match]) -> dict[str, Any]:
        sides = [('home', 'away') if m.home_team == team else ('away', 'home') for m in used]
        features: dict[str, Any] = {'matches_used': len(used)}
        for name in STATISTICS:
            features[f'{name}_for'] = _mean([m.stat(own, name) for m, (own, _) in zip(used, sides)])
            features[f'{name}_against'] = _mean([m.stat(other, name) for m, (_, other) in zip(used, sides)])
        k = self.config['xg_shrinkage_matches']
        for direction in ('for', 'against'):
            pairs = [(m.stat(own if direction == 'for' else other, 'xg'),
                      m.stat(own if direction == 'for' else other, 'goals'))
                     for m, (own, other) in zip(used, sides)]
            pairs = [(x, g) for x, g in pairs if x is not None and g is not None]
            n = len(pairs)
            value = ((sum(x for x, _ in pairs) + k * sum(g for _, g in pairs) / n) / (n + k)) if n else None
            goals = sum(g for _, g in pairs) / n if n else None  # the goals form of the same matches
            features[f'xg_{direction}_shrunk'] = {'mean': round(value, ROUND) if value is not None else None,
                                                  'n': n, 'shrinkage_matches': k,
                                                  'goals_mean': round(goals, ROUND) if goals is not None else None}
        features['per_match'] = [{'match_id': m.match_id, 'kickoff_utc': iso(m.kickoff),
                                  'for': {name: m.stat(own, name) for name in STATISTICS},
                                  'against': {name: m.stat(other, name) for name in STATISTICS}}
                                 for m, (own, other) in sorted(zip(used, sides), key=lambda x: (x[0].kickoff, x[0].match_id))]
        features['latest_match_utc'] = iso(max(m.kickoff for m in used))
        features['match_ids'] = [m.match_id for m in sorted(used, key=lambda m: (m.kickoff, m.match_id))]
        features['congestion'] = self._congestion(team, league_key, cutoff)
        return features

    def _congestion(self, team: str, league_key: str, cutoff: datetime) -> dict[str, Any]:
        played = [m for m in self.store.all_matches(self.store.team_ids(team, league_key))
                  if self.finished_before(m, cutoff)]
        last = played[-1] if played else None
        out: dict[str, Any] = {
            'days_since_last_match': round((cutoff - last.kickoff).total_seconds() / 86400, 3) if last else None,
            'last_match_utc': iso(last.kickoff) if last else None,
            'last_match_league_key': last.league_key if last else None,
        }
        for days in self.config['congestion_days']:
            out[f'matches_last_{days}_days'] = sum(cutoff - timedelta(days=days) <= m.kickoff for m in played)
        out['competitions'] = sorted({m.league_key for m in played})
        return out


# --- feature builder v2 (plan Phase 10 step 3) ----------------------------------------------------------------------
#
# Read live by the domestic research model (research_no_loss_live.py: C6S2 and A2, the xg family) and the master
# Heads-up's FotMob facts (master_heads_up.py), and offline by the harness. Families, each switchable
# (fotmob_features_v2_config.json ``families``):
#
# * xg: rolling means for and against (goals, xG, npxG, xGOT, open-play and set-piece xG, big chances, box touches)
#   over the team's last N league matches, plus finishing (goals minus xG) and goalkeeping (xGOT faced minus goals
#   conceded), each sum(x) / (n + k), i.e. shrunk towards zero;
# * shots (shot map): share of shots from inside the box, xG per shot, set-piece share of xG, header and fast-break
#   shares of shots, for and against;
# * team: possession, pass accuracy, passes into the final third, share of duels won, tackles, interceptions and
#   clearances, and first- against second-half xG and goal difference (late strength or collapse);
# * squad (lineup variant "expected", plan Phase 10 step 2): an expected XI from the team's earlier lineups only, each
#   player's market value and age from their most recent earlier match (never the match's own), the XI's value against
#   the team's usual XI value, its average age, its minutes over the last 7 and 14 days, and regular starters missing
#   from the latest matchday squad (lineups only, never FotMob's injury lists);
# * rest: days since the last match and matches in the last 7 and 14 days across the stored competitions, travel
#   from the previous match's stadium to this one (great-circle km), a UCL/UEL away match within 4 days;
# * europe (UCL/UEL fixtures): the team's domestic xG form from its domestic league matches in the store, with the
#   league named so a candidate can scale it by league strength;
# * dominance (plan Phase 10, F-dominance, 7 Dec 2026): (a) a performance rating, the mean of the team's shares of
#   xG, shots on target, touches in the opposition box, big chances, accurate passes and corners over the window
#   (each sum(own) / sum(own + opponent)), minus a result rating, the mean of its share of the goals and of the points
#   available, both as shares minus 0.5, so a team out-playing its results is positive and one flattered by them
#   negative; (b) expected points from the shot map (the export's shotmap_xpts: every regulation shot an independent
#   chance at its xG) against the points won, the mean difference shrunk towards zero like finishing;
# * context (match level): referee tendencies from earlier stored matches (home wins, goals, cards, penalties, red
#   cards; each shrunk towards the competition's rate over the same earlier matches), stadium capacity and surface,
#   and the home side's average earlier attendance as a share of capacity. Weather is left out (step 2).
#
# Every statistic of a match is used only as an aggregate of matches that finished before the cutoff; a missing value
# stays missing and is counted (``n``), never zero; the staleness check is v1's; the same export, histories, cutoff
# and settings always give the same output. Nothing here reads odds: the export refuses odds-like keys.

V2_CONFIG_PATH = ROOT / 'fotmob_features_v2_config.json'
FAMILIES = ('xg', 'shots', 'team', 'squad', 'rest', 'europe', 'context', 'dominance')
V2_CONFIG_KEYS = ('version', 'window', 'families', 'shrinkage_matches', 'squad', 'rest', 'context')
LINEUP_VARIANTS = ('expected', 'confirmed')
XG_STATISTICS = ('goals', 'xg', 'npxg', 'xgot', 'xg_open_play', 'xg_set_play', 'big_chances', 'touches_opp_box')
EARTH_KM = 6371.0088
PERFORMANCE_STATISTICS = ('xg', 'shots_on_target', 'touches_opp_box', 'big_chances', 'passes_accurate', 'corners')


def load_v2_config(path: Path = V2_CONFIG_PATH) -> dict[str, Any]:
    """The v2 settings; every key is required and checked (nothing in it is fitted)."""
    cfg = json.loads(Path(path).read_text(encoding='utf-8'))
    missing = [k for k in V2_CONFIG_KEYS if k not in cfg]
    if missing:
        raise ValueError(f'{Path(path).name} lacks {", ".join(missing)}')
    if not _positive_int(cfg['window']):
        raise ValueError('window must be a positive whole number')
    if set(cfg['families']) != set(FAMILIES) or not all(isinstance(v, bool) for v in cfg['families'].values()):
        raise ValueError(f'families must switch each of {", ".join(FAMILIES)} on or off')
    k = cfg['shrinkage_matches']
    if isinstance(k, bool) or not isinstance(k, (int, float)) or not math.isfinite(k) or k < 0:
        raise ValueError('shrinkage_matches must be a number at least 0')
    squad = cfg['squad']
    for key in ('expected_xi_matches', 'usual_xi_matches', 'regular_window', 'regular_min_starts',
                'full_match_minutes', 'lineup_max_age_days'):
        if not _positive_int(squad.get(key)):
            raise ValueError(f'squad.{key} must be a positive whole number')
    if squad.get('lineup_variant') not in LINEUP_VARIANTS:
        raise ValueError(f'squad.lineup_variant must be one of {", ".join(LINEUP_VARIANTS)}')
    if not (isinstance(squad.get('minutes_days'), list) and squad['minutes_days']
            and all(_positive_int(d) for d in squad['minutes_days'])):
        raise ValueError('squad.minutes_days must list positive whole numbers of days')
    if not _positive_int(cfg['rest'].get('european_trip_days')):
        raise ValueError('rest.european_trip_days must be a positive whole number')
    context = cfg['context']
    shrink = context.get('referee_shrinkage_matches')
    if not (_positive_int(context.get('attendance_matches')) and isinstance(shrink, (int, float))
            and not isinstance(shrink, bool) and math.isfinite(shrink) and shrink >= 0):
        raise ValueError('context needs attendance_matches (positive) and referee_shrinkage_matches (>= 0)')
    return cfg


def _value_n(value: float | None, n: int) -> dict[str, Any]:
    return {'value': round(value, ROUND) if value is not None else None, 'n': n}


def _ratio(pairs: list[tuple[float | None, float | None]]) -> dict[str, Any]:
    """sum(numerator) / sum(denominator) over the matches carrying both (and a denominator above zero)."""
    kept = [(a, b) for a, b in pairs if a is not None and b is not None]
    total = sum(b for _, b in kept)
    return _value_n(sum(a for a, _ in kept) / total if kept and total > 0 else None, len(kept))


def _mean_n(values: list[float | None]) -> dict[str, Any]:
    present = [v for v in values if v is not None]
    return _value_n(sum(present) / len(present) if present else None, len(present))


def _shrunk(values: list[float | None], k: float) -> dict[str, Any]:
    """sum(x) / (n + k): the mean shrunk towards zero by k matches."""
    present = [v for v in values if v is not None]
    value = sum(present) / (len(present) + k) if present and len(present) + k > 0 else None
    return {**_value_n(value, len(present)), 'shrinkage_matches': k}


def great_circle_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_KM * math.asin(min(1.0, math.sqrt(h)))


def _coordinates(venue: Mapping[str, Any] | None) -> tuple[float, float] | None:
    if not venue:
        return None
    lat, lon = venue.get('stadium_lat'), venue.get('stadium_long')
    ok = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (lat, lon))
    return (float(lat), float(lon)) if ok else None


def _referee_key(name: Any) -> str | None:
    return ' '.join(name.casefold().split()) if isinstance(name, str) and name.strip() else None


def _post(match: Match, side: str, name: str) -> float | None:
    """One side's post-match value: a schema 2 statistic, else a schema 3 or 4 extra."""
    return match.stat(side, name) if name in STATISTICS else match.extra(side, name)


def _points(match: Match, own: str, other: str) -> float | None:
    a, b = match.stat(own, 'goals'), match.stat(other, 'goals')
    return None if a is None or b is None else 3. if a > b else 1. if a == b else 0.


def _pair_sum(match: Match, name: str) -> float | None:
    """Home plus away of a post-match value (schema 2 statistic or schema 3 extra); None when either is missing."""
    if name in STATISTICS:
        a, b = match.stat('home', name), match.stat('away', name)
    else:
        a, b = match.extra('home', name), match.extra('away', name)
    return a + b if a is not None and b is not None else None


REFEREE_MEASURES = ('home_win_share', 'goals_per_match', 'cards_per_match', 'penalties_per_match',
                    'red_cards_per_match')


def _referee_measures(m: Match) -> tuple[float | None, ...]:
    """One match's values for REFEREE_MEASURES (None where the match lacks one)."""
    home, away = m.stat('home', 'goals'), m.stat('away', 'goals')
    yellow, red = _pair_sum(m, 'yellow_cards'), _pair_sum(m, 'red_cards')
    return (float(home > away) if home is not None and away is not None else None,
            _pair_sum(m, 'goals'),
            yellow + red if yellow is not None and red is not None else None,
            _pair_sum(m, 'shotmap_penalties'),
            red)


class _PrefixIndex:
    """Matches in kickoff order with running sums and counts of each referee measure, so the totals over every
    match kicked off before a moment are one lookup."""

    def __init__(self, rows: list[tuple[datetime, tuple[float | None, ...]]]):
        self.kickoffs = [k for k, _ in rows]
        width = len(REFEREE_MEASURES)
        running = [0.0] * (2 * width)
        self.prefix = [tuple(running)]
        for _, values in rows:
            for i, v in enumerate(values):
                if v is not None:
                    running[2 * i] += v
                    running[2 * i + 1] += 1
            self.prefix.append(tuple(running))

    def before(self, moment: datetime) -> tuple[float, ...]:
        """(sum, count) per measure over the matches kicked off strictly before ``moment``."""
        return self.prefix[bisect_left(self.kickoffs, moment)]


class FotmobFeaturesV2:
    """Phase 10 features from the same store, histories and staleness rule as ``FotmobFeatures`` (``base``)."""

    def __init__(self, base: FotmobFeatures, config: dict[str, Any] | None = None):
        self.base = base
        self.store = base.store
        self.config = config or load_v2_config()
        self.duration = timedelta(minutes=base.config['match_duration_minutes'])
        # Every stored lineup appearance of a player: (kickoff, match_id, team_id, age, market value), oldest first.
        appearances: dict[str, list[tuple[datetime, str, str | None, float | None, float | None]]] = defaultdict(list)
        for m in self.store.matches:
            if not m.detail:
                continue
            for side in ('home', 'away'):
                team_id = m.home_id if side == 'home' else m.away_id
                for row in m.detail['lineups'][side]['players']:
                    appearances[row[0]].append((m.kickoff, m.match_id, team_id, row[3], row[4]))
        self._appearances = {pid: sorted(rows, key=lambda r: (r[0], r[1])) for pid, rows in appearances.items()}
        self._kickoffs = {pid: [r[0] for r in rows] for pid, rows in self._appearances.items()}
        self._by_id = {m.match_id: m for m in self.store.matches}
        by_competition: dict[str, list] = defaultdict(list)
        by_referee: dict[str, list] = defaultdict(list)
        for m in self.store.matches:  # already in kickoff order
            if not m.detail:
                continue
            row = (m.kickoff, _referee_measures(m))
            by_competition[m.league_key].append(row)
            key = _referee_key(m.detail['venue'].get('referee_name'))
            if key:
                by_referee[key].append(row)
        self._competition_index = {k: _PrefixIndex(v) for k, v in by_competition.items()}
        self._referee_index = {k: _PrefixIndex(v) for k, v in by_referee.items()}

    # ----- helpers ------------------------------------------------------------------------------------------------

    def finished_before(self, match: Match, cutoff: datetime) -> bool:
        return match.kickoff + self.duration < cutoff

    def _played(self, team: str, league_key: str, cutoff: datetime) -> list[Match]:
        """Every stored match of the team's FotMob IDs, any competition, finished before the cutoff, oldest first."""
        return [m for m in self.store.all_matches(self.base.team_ids(team, league_key))
                if self.finished_before(m, cutoff)]

    @staticmethod
    def _side(match: Match, ids: frozenset[str]) -> str:
        return 'home' if match.home_id in ids else 'away'

    def _earlier(self, player_id: str, cutoff: datetime) -> list[tuple]:
        """The player's stored appearances in matches finished before the cutoff, newest first."""
        rows = self._appearances.get(player_id, [])
        end = bisect_right(self._kickoffs.get(player_id, []), cutoff - self.duration)
        return [r for r in reversed(rows[:end]) if r[0] + self.duration < cutoff]

    def player_value(self, player_id: str, cutoff_utc: Any) -> tuple[float | None, float | None]:
        """(market value, age at the cutoff), each from the player's most recent earlier stored match carrying it;
        never a match that had not finished before the cutoff (values may be revised right after a match)."""
        cutoff = utc(cutoff_utc)
        value = age = None
        for kickoff, _, _, row_age, row_value in self._earlier(player_id, cutoff):
            if value is None and row_value is not None:
                value = row_value
            if age is None and row_age is not None:
                age = row_age + (cutoff - kickoff).days / 365.25
            if value is not None and age is not None:
                break
        return value, age

    def last_team_of(self, player_id: str, cutoff: datetime) -> str | None:
        earlier = self._earlier(player_id, cutoff)
        return earlier[0][2] if earlier else None

    # ----- public ---------------------------------------------------------------------------------------------------

    def team(self, team: str, league_key: str, cutoff_utc: Any, families: Iterable[str] | None = None,
             venue: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """One team's features at one cutoff; every family is None whenever the window is stale. ``venue`` (the
        match's stadium, ``venue_for``) is used only by the travel feature."""
        cutoff = utc(cutoff_utc)
        wanted = self._families(families)
        window = self.config['window']
        check = self.base.staleness(team, league_key, cutoff, window)
        out: dict[str, Any] = {'version': self.config['version'], 'team': team, 'league_key': league_key,
                               'cutoff_utc': iso(cutoff), 'window': window, 'stale': check['stale'],
                               'stale_reason': check['stale_reason'], 'missing': check['missing'],
                               'families': sorted(wanted)}
        for name in FAMILIES:
            if name != 'context':
                out[name] = None
        if check['stale']:
            return out
        used = sorted(check['matched'], key=lambda m: (m.kickoff, m.match_id))
        sides = [('home', 'away') if m.home_team == team else ('away', 'home') for m in used]
        if 'xg' in wanted:
            out['xg'] = self._xg(used, sides)
        if 'shots' in wanted:
            out['shots'] = self._shots(used, sides)
        if 'team' in wanted:
            out['team'] = self._team(used, sides)
        if 'squad' in wanted:
            out['squad'] = self.squad(team, league_key, cutoff)
        if 'rest' in wanted:
            out['rest'] = self._rest(team, league_key, cutoff, venue)
        if 'europe' in wanted and league_key in EUROPEAN:
            out['europe'] = self._europe(team, league_key, cutoff)
        if 'dominance' in wanted:
            out['dominance'] = self._dominance(used, sides)
        return out

    def match(self, home: str, away: str, league_key: str, cutoff_utc: Any, *, referee: str | None = None,
              families: Iterable[str] | None = None) -> dict[str, Any]:
        """Both teams' features and the match-level ones. ``referee`` is the match's referee as known before the
        cutoff (the backtest passes the stored match's, ``referee_of``; live, a referee named on a record captured
        before the forecast clock); None leaves the referee features missing."""
        cutoff = utc(cutoff_utc)
        wanted = self._families(families)
        venue = self.venue_for(home, league_key, cutoff)
        out: dict[str, Any] = {'home': self.team(home, league_key, cutoff, wanted, venue),
                               'away': self.team(away, league_key, cutoff, wanted, venue), 'match': {}}
        if 'squad' in wanted:
            values = [((out[s].get('squad') or {}).get('xi_value') or {}).get('value') for s in ('home', 'away')]
            ratio = math.log(values[0] / values[1]) if all(v and v > 0 for v in values) else None
            out['match']['squad_log_value_ratio'] = _value_n(ratio, int(ratio is not None))
        if 'context' in wanted:
            out['match']['context'] = self.context(home, league_key, cutoff, referee, venue)
        return out

    def _families(self, families: Iterable[str] | None) -> set[str]:
        on = {k for k, v in self.config['families'].items() if v}
        if families is None:
            return on
        asked = set(families)
        unknown = asked - set(FAMILIES)
        if unknown:
            raise ValueError(f'Unknown families {", ".join(sorted(unknown))}')
        return asked & on

    # ----- families -----------------------------------------------------------------------------------------------

    def _xg(self, used: list[Match], sides: list[tuple[str, str]]) -> dict[str, Any]:
        out: dict[str, Any] = {'matches_used': len(used)}
        for name in XG_STATISTICS:
            out[f'{name}_for'] = _mean_n([m.stat(own, name) for m, (own, _) in zip(used, sides)])
            out[f'{name}_against'] = _mean_n([m.stat(other, name) for m, (_, other) in zip(used, sides)])
        k = self.config['shrinkage_matches']
        finishing, keeping = [], []
        for m, (own, other) in zip(used, sides):
            goals, xg = m.stat(own, 'goals'), m.stat(own, 'xg')
            finishing.append(goals - xg if goals is not None and xg is not None else None)
            faced, conceded = m.stat(other, 'xgot'), m.stat(other, 'goals')
            keeping.append(faced - conceded if faced is not None and conceded is not None else None)
        out['finishing'] = _shrunk(finishing, k)
        out['goalkeeping'] = _shrunk(keeping, k)
        out['match_ids'] = [m.match_id for m in used]
        return out

    def _shots(self, used: list[Match], sides: list[tuple[str, str]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for direction in ('for', 'against'):
            pick = [own if direction == 'for' else other for own, other in sides]

            def pairs(numerator: str, denominator: str) -> list[tuple[float | None, float | None]]:
                return [(m.extra(s, numerator), m.extra(s, denominator)) for m, s in zip(used, pick)]

            # A page without box flags (most of 2023/24) says nothing about the inside-box share.
            box = [(a, b) for a, b in pairs('shotmap_inside_box', 'shotmap_box_flagged') if b]
            out[f'inside_box_share_{direction}'] = _ratio(box)
            out[f'xg_per_shot_{direction}'] = _ratio(pairs('shotmap_xg', 'shotmap_shots'))
            out[f'set_piece_xg_share_{direction}'] = _ratio(
                [(m.stat(s, 'xg_set_play'), m.stat(s, 'xg')) for m, s in zip(used, pick)])
            out[f'header_share_{direction}'] = _ratio(pairs('shotmap_headers', 'shotmap_shots'))
            out[f'fast_break_share_{direction}'] = _ratio(pairs('shotmap_fast_breaks', 'shotmap_shots'))
        return out

    def _team(self, used: list[Match], sides: list[tuple[str, str]]) -> dict[str, Any]:
        own = [s for s, _ in sides]
        other = [o for _, o in sides]

        def duels(m: Match, s: str, o: str) -> tuple[float | None, float | None]:
            a, b = m.extra(s, 'duels_won'), m.extra(o, 'duels_won')
            return (a, a + b) if a is not None and b is not None else (None, None)

        out: dict[str, Any] = {
            'possession': _mean_n([m.extra(s, 'possession') for m, s in zip(used, own)]),
            'pass_accuracy_pct': _mean_n([m.extra(s, 'pass_accuracy_pct') for m, s in zip(used, own)]),
            'passes_final_third': _mean_n([m.extra(s, 'passes_final_third') for m, s in zip(used, own)]),
            'duels_won_share': _ratio([duels(m, s, o) for m, s, o in zip(used, own, other)]),
        }
        for name in ('tackles', 'interceptions', 'clearances'):
            out[name] = _mean_n([m.extra(s, name) for m, s in zip(used, own)])

        def diff(name: str) -> list[float | None]:
            values = []
            for m, s, o in zip(used, own, other):
                a, b = m.extra(s, name), m.extra(o, name)
                values.append(a - b if a is not None and b is not None else None)
            return values

        first_goals, second_goals = diff('goals_first_half'), diff('goals_second_half')
        out['xg_diff_first_half'] = _mean_n(diff('xg_first_half'))
        out['xg_diff_second_half'] = _mean_n(diff('xg_second_half'))
        out['goal_diff_first_half'] = _mean_n(first_goals)
        out['goal_diff_second_half'] = _mean_n(second_goals)
        out['late_swing'] = _mean_n([b - a if a is not None and b is not None else None
                                     for a, b in zip(first_goals, second_goals)])
        return out

    def _dominance(self, used: list[Match], sides: list[tuple[str, str]]) -> dict[str, Any]:
        """F-dominance over the window's league matches: (a) performance rating minus result rating, (b) expected
        points from the shot map against points won. A rating is None (n 0) unless every share in it is present."""
        out: dict[str, Any] = {'matches_used': len(used), 'performance_shares': {}}

        def share(name: str) -> dict[str, Any]:
            pairs = []
            for m, (own, other) in zip(used, sides):
                a, b = _post(m, own, name), _post(m, other, name)
                pairs.append((a, a + b) if a is not None and b is not None else (None, None))
            return _ratio(pairs)

        for name in PERFORMANCE_STATISTICS:
            out['performance_shares'][name] = share(name)
        points = [_points(m, own, other) for m, (own, other) in zip(used, sides)]
        out['goal_share'] = share('goals')
        out['points_share'] = _mean_n([p / 3 if p is not None else None for p in points])

        def rating(parts: list[dict[str, Any]]) -> dict[str, Any]:
            if any(p['value'] is None for p in parts):
                return _value_n(None, 0)
            return _value_n(sum(p['value'] for p in parts) / len(parts) - 0.5, min(p['n'] for p in parts))

        performance = rating(list(out['performance_shares'].values()))
        result = rating([out['goal_share'], out['points_share']])
        out['performance_rating'], out['result_rating'] = performance, result
        both = performance['value'] is not None and result['value'] is not None
        out['dominance'] = _value_n(performance['value'] - result['value'] if both else None,
                                    min(performance['n'], result['n']) if both else 0)
        xpts = [m.extra(own, 'shotmap_xpts') for m, (own, _) in zip(used, sides)]
        out['xpts'] = _mean_n(xpts)
        out['points'] = _mean_n(points)
        out['xpts_minus_points'] = _shrunk([x - p if x is not None and p is not None else None
                                            for x, p in zip(xpts, points)], self.config['shrinkage_matches'])
        return out

    def _lineup_matches(self, team: str, league_key: str, cutoff: datetime) -> list[Match]:
        """The team's stored matches with lineups, finished before the cutoff and kicked off at most
        ``lineup_max_age_days`` before it, oldest first."""
        start = cutoff - timedelta(days=self.config['squad']['lineup_max_age_days'])
        return [m for m in self._played(team, league_key, cutoff) if m.detail and m.kickoff >= start]

    def _lineup(self, match: Match, ids: frozenset[str]) -> tuple:
        return match.detail['lineups'][self._side(match, ids)]['players']

    def _minutes(self, row: tuple) -> float | None:
        """Minutes played: FotMob's figure, else from the substitution minutes (a starter never subbed off plays
        ``full_match_minutes``); None for an unused substitute without minutes."""
        full = self.config['squad']['full_match_minutes']
        if row[5] is not None:
            return row[5]
        if row[1]:
            return row[7] if row[7] is not None else full
        if row[6] is not None:
            return max(0.0, (row[7] if row[7] is not None else full) - row[6])
        return None

    def expected_xi(self, team: str, league_key: str, cutoff_utc: Any) -> dict[str, Any]:
        """Variant (a): the eleven players with the most starts in the team's latest ``expected_xi_matches``
        stored matches (any competition) finished before the cutoff; ties go to the more recent last start, then
        more minutes, then the player ID. A player whose latest appearance before the cutoff is for another team
        has left and is skipped. Only lineups within ``lineup_max_age_days`` of the cutoff count."""
        cutoff = utc(cutoff_utc)
        ids = self.base.team_ids(team, league_key)
        recent = self._lineup_matches(team, league_key, cutoff)[-self.config['squad']['expected_xi_matches']:]
        starts: Counter[str] = Counter()
        last_start: dict[str, int] = {}
        minutes: dict[str, float] = defaultdict(float)
        for position, m in enumerate(recent):
            for row in self._lineup(m, ids):
                if row[1]:
                    starts[row[0]] += 1
                    last_start[row[0]] = position
                    minutes[row[0]] += self._minutes(row) or 0
        ranked = sorted(starts, key=lambda p: (-starts[p], -last_start[p], -minutes[p], p))
        xi = [p for p in ranked if self.last_team_of(p, cutoff) in ids][:11]
        return {'players': xi, 'matches_used': len(recent), 'match_ids': [m.match_id for m in recent]}

    def squad(self, team: str, league_key: str, cutoff_utc: Any) -> dict[str, Any]:
        cutoff = utc(cutoff_utc)
        cfg = self.config['squad']
        if cfg['lineup_variant'] != 'expected':
            raise ValueError('Only the expected-XI variant is built (plan Phase 10 step 2)')
        ids = self.base.team_ids(team, league_key)
        expected = self.expected_xi(team, league_key, cutoff)
        valued = [self.player_value(p, cutoff) for p in expected['players']]
        values = [v for v, _ in valued if v is not None]
        ages = [a for _, a in valued if a is not None]
        xi_value = sum(values) / len(values) * 11 if values else None  # the XI's value, unknown players at the mean
        played = self._lineup_matches(team, league_key, cutoff)
        usual = []
        for m in played[-cfg['usual_xi_matches']:]:
            known = [v for v in (self.player_value(row[0], cutoff)[0] for row in self._lineup(m, ids) if row[1])
                     if v is not None]
            usual.append(sum(known) / len(known) * 11 if known else None)
        usual_value = _mean_n(usual)
        out: dict[str, Any] = {
            'lineup_variant': 'expected',
            'expected_xi': expected,
            'xi_value': _value_n(xi_value, len(values)),
            'usual_xi_value': usual_value,
            'xi_value_vs_usual': _value_n(xi_value / usual_value['value']
                                          if xi_value and usual_value['value'] else None, len(values)),
            'xi_average_age': _value_n(sum(ages) / len(ages) if ages else None, len(ages)),
        }
        chosen = set(expected['players'])
        for days in cfg['minutes_days']:
            start = cutoff - timedelta(days=days)
            total, counted = 0.0, 0
            for m in played:
                if m.kickoff < start:
                    continue
                for row in self._lineup(m, ids):
                    value = self._minutes(row) if row[0] in chosen else None
                    if value is not None:
                        total += value
                        counted += 1
            out[f'xi_minutes_last_{days}_days'] = {'value': round(total, ROUND), 'n': counted}
        # Regular starters: at least regular_min_starts starts in the regular_window matches before the latest one;
        # missing: not in the latest matchday squad at all (lineups only).
        window = cfg['regular_window']
        latest, before = (played[-1], played[-window - 1:-1]) if played else (None, [])
        regulars: Counter[str] = Counter(row[0] for m in before for row in self._lineup(m, ids) if row[1])
        regular = sorted(p for p, c in regulars.items() if c >= cfg['regular_min_starts'])
        squad_ids = {row[0] for row in self._lineup(latest, ids)} if latest else set()
        missing = [p for p in regular if p not in squad_ids]
        out['regulars_missing_latest_squad'] = {'value': len(missing) if latest and before else None,
                                                'n': len(before), 'players': missing,
                                                'latest_match_id': latest.match_id if latest else None}
        return out

    def _rest(self, team: str, league_key: str, cutoff: datetime,
              venue: Mapping[str, Any] | None) -> dict[str, Any]:
        played = self._played(team, league_key, cutoff)
        ids = self.base.team_ids(team, league_key)
        last = played[-1] if played else None
        out: dict[str, Any] = {
            'days_since_last_match': round((cutoff - last.kickoff).total_seconds() / 86400, 3) if last else None,
            'last_match_league_key': last.league_key if last else None,
        }
        for days in self.base.config['congestion_days']:
            out[f'matches_last_{days}_days'] = sum(cutoff - timedelta(days=days) <= m.kickoff for m in played)
        start = _coordinates(last.detail['venue'] if last is not None and last.detail else None)
        end = _coordinates(venue)
        out['travel_km'] = round(great_circle_km(start, end), 1) if start and end else None
        trip = self.config['rest']['european_trip_days']
        out['european_away_within_days'] = bool(
            last is not None and last.league_key in EUROPEAN and self._side(last, ids) == 'away'
            and cutoff - (last.kickoff + self.duration) <= timedelta(days=trip))
        out['european_trip_days'] = trip
        return out

    def _europe(self, team: str, league_key: str, cutoff: datetime) -> dict[str, Any]:
        """The team's domestic xG form for a UCL/UEL fixture: its stored domestic league matches (by FotMob team
        ID), checked against that league's training history under its domestic pipeline name."""
        ids = self.base.team_ids(team, league_key)
        domestic = [m for m in self._played(team, league_key, cutoff) if m.league_key not in EUROPEAN]
        if not domestic:
            return {'domestic_league_key': None, 'domestic_team': None, 'stale': True,
                    'stale_reason': 'no domestic matches stored', 'missing': [], 'xg': None}
        latest = domestic[-1]
        key = latest.league_key
        name = latest.home_team if latest.home_id in ids else latest.away_team
        check = self.base.staleness(name, key, cutoff, self.config['window'])
        out: dict[str, Any] = {'domestic_league_key': key, 'domestic_team': name, 'stale': check['stale'],
                               'stale_reason': check['stale_reason'], 'missing': check['missing'], 'xg': None}
        if not check['stale']:
            used = sorted(check['matched'], key=lambda m: (m.kickoff, m.match_id))
            sides = [('home', 'away') if m.home_team == name else ('away', 'home') for m in used]
            out['xg'] = self._xg(used, sides)
        return out

    def venue_for(self, home: str, league_key: str, cutoff_utc: Any) -> dict[str, Any] | None:
        """The stadium of the home side's most recent earlier home match in the store (any competition). A stadium
        is known before kickoff, and this rule is one the live run can follow for a match not yet played."""
        cutoff = utc(cutoff_utc)
        ids = self.base.team_ids(home, league_key)
        for m in reversed(self._played(home, league_key, cutoff)):
            if m.detail and m.home_id in ids and _coordinates(m.detail['venue']):
                return dict(m.detail['venue'], match_id=m.match_id)
        return None

    def referee_of(self, match_id: str) -> str | None:
        """The referee the store names for a match (the backtest's referee for that match)."""
        m = self._by_id.get(str(match_id))
        return m.detail['venue'].get('referee_name') if m is not None and m.detail else None

    def context(self, home: str, league_key: str, cutoff_utc: Any, referee: str | None,
                venue: Mapping[str, Any] | None) -> dict[str, Any]:
        cutoff = utc(cutoff_utc)
        cfg = self.config['context']
        k = cfg['referee_shrinkage_matches']
        key = _referee_key(referee)
        # Matches finished before the cutoff are exactly those kicked off before cutoff - duration.
        moment = cutoff - self.duration
        empty = (0.0,) * (2 * len(REFEREE_MEASURES))
        competition = self._competition_index.get(league_key)
        prior_totals = competition.before(moment) if competition else empty
        own = self._referee_index.get(key) if key else None
        own_totals = own.before(moment) if own else empty
        referee_out: dict[str, Any] = {'name': referee if key else None, 'shrinkage_matches': k}
        for i, name in enumerate(REFEREE_MEASURES):
            prior_sum, prior_n = prior_totals[2 * i], int(prior_totals[2 * i + 1])
            own_sum, n = own_totals[2 * i], int(own_totals[2 * i + 1])
            prior = prior_sum / prior_n if prior_n else None
            value = (own_sum + k * prior) / (n + k) if key and prior is not None and n + k > 0 else None
            referee_out[name] = {'value': round(value, ROUND) if value is not None else None, 'n': n,
                                 'competition_rate': round(prior, ROUND) if prior is not None else None,
                                 'competition_n': prior_n}
        capacity = (venue or {}).get('stadium_capacity')
        surface = (venue or {}).get('stadium_surface')
        ids = self.base.team_ids(home, league_key)
        homes = [m for m in self._played(home, league_key, cutoff) if m.detail and m.home_id in ids]
        shares = []
        for m in homes[-cfg['attendance_matches']:]:
            crowd, room = m.extra(None, 'attendance'), m.detail['venue'].get('stadium_capacity')
            if crowd is not None and isinstance(room, (int, float)) and room > 0:
                shares.append(crowd / room)
        return {
            'referee': referee_out,
            'stadium_capacity': capacity if isinstance(capacity, (int, float)) else None,
            'stadium_surface': surface if isinstance(surface, str) else None,
            'artificial_surface': (None if not isinstance(surface, str)
                                   else surface.casefold() not in ('grass', 'natural grass')),
            'home_attendance_share': _mean_n(shares),
            'venue_match_id': (venue or {}).get('match_id'),
        }


# --- weekly report (report only) ------------------------------------------------------------------------------------

def _league_keys_by_name() -> dict[str, str]:
    import league_registry
    names: dict[str, str] = {}
    for league in league_registry.REGISTRY:
        for name in (league.key, league.name, league.fotmob_name):
            if name:
                names[name.casefold()] = league.key
    return names


def week_fixtures(predictions: Iterable[dict[str, Any]], clock: datetime, days: int = 7) -> list[dict[str, Any]]:
    """Distinct forecast fixtures kicking off from ``days`` before the review to ``days`` after it."""
    names = _league_keys_by_name()
    start, stop = clock - timedelta(days=days), clock + timedelta(days=days)
    out: dict[tuple, dict[str, Any]] = {}
    for row in predictions:
        try:
            kickoff = utc(row.get('kickoff_utc'))
        except (ValueError, TypeError):
            continue
        key = names.get(str(row.get('league') or '').casefold())
        if key is None or not start <= kickoff < stop:
            continue
        home = row.get('model_home_team') or row.get('home_team')
        away = row.get('model_away_team') or row.get('away_team')
        if home and away:
            out[(key, home, away, kickoff)] = {'league_key': key, 'home_team': home, 'away_team': away,
                                               'kickoff': kickoff}
    return [out[k] for k in sorted(out, key=lambda k: (k[3], k[0], k[1], k[2]))]


def store_coverage(predictions: Iterable[dict[str, Any]], clock: datetime, export_dir: Path = EXPORT_DIR,
                   history_loader: Callable[[str, datetime], Any] | None = None) -> dict[str, Any]:
    """The weekly "FotMob store" view: matches stored per league and season, unresolved team sides, and for the
    week's forecast fixtures how many teams have fresh vs stale features. Reporting only."""
    clock = utc(clock)
    loader = history_loader or (lambda key, now: training_history(key, now))
    store = load_export(export_dir)
    failures: dict[str, str] = {}

    def history(key: str) -> Any:
        try:
            return loader(key, clock)
        except Exception as exc:  # report only: an unreadable history is listed, never fatal
            failures[key] = f'{type(exc).__name__}: {exc}'
            return None

    builder = FotmobFeatures(store, history, load_config(), [])
    teams: dict[str, Counter[str]] = defaultdict(Counter)
    fixtures = week_fixtures(predictions, clock)
    for fixture in fixtures:
        for team in (fixture['home_team'], fixture['away_team']):
            check = builder.staleness(team, fixture['league_key'], fixture['kickoff'])
            counts = teams[fixture['league_key']]
            counts['teams'] += 1
            counts['fresh' if not check['stale'] else
                   'no history' if check['stale_reason'] == STALE_NO_HISTORY else 'stale'] += 1
    return {
        'reviewed_at_utc': iso(clock),
        'window': builder.config['window'],
        'store': store.summary,
        'fixtures': len(fixtures),
        'teams_by_league': {k: dict(sorted(v.items())) for k, v in sorted(teams.items())},
        'history_failures': dict(sorted(failures.items())),
    }


def report_lines(summary: dict[str, Any] | None) -> list[str]:
    """The weekly report's "FotMob store" section (no decision reads it)."""
    lines = ['## FotMob store (report only)', '']
    if not summary or summary.get('unavailable'):
        reason = (summary or {}).get('unavailable')
        return lines + ['FotMob store view unavailable this week' + (f': {reason}.' if reason else '.'), '']
    store = summary['store']
    lines += ['Research data (docs/plan.md, Phase 9): the live domestic research model reads its xG (A2, through '
              "C6S2's goal rates). Matches stored in the compact "
              'export per league and season, team sides FotMob names that have no pipeline name yet, and, for the '
              "forecast fixtures from 7 days before this review to 7 days after it, how many teams' last "
              f"{summary['window']} league matches in the research training history are all in the store (fresh) "
              'or not (stale).', '',
              '| league | season | matches stored |', '|---|---|---|']
    by_league = store.get('matches_by_league_season') or {}
    lines += [f"| {key.split(' ', 1)[0]} | {key.split(' ', 1)[1]} | {n} |" for key, n in by_league.items()] or [
        '| none | | 0 |']
    unresolved = store.get('unresolved_team_sides') or {}
    lines += ['', 'Unresolved team sides: ' + (', '.join(f'{k} {v}' for k, v in unresolved.items()) or 'none') +
              f" ({(store.get('skipped') or {}).get('unresolved_pipeline_name', 0)} matches skipped).", '']
    teams = summary.get('teams_by_league') or {}
    lines += [f"Forecast fixtures: {summary['fixtures']}.", '', '| league | teams | fresh | stale | no history |',
              '|---|---|---|---|---|']
    lines += [f"| {k} | {v.get('teams', 0)} | {v.get('fresh', 0)} | {v.get('stale', 0)} | {v.get('no history', 0)} |"
              for k, v in teams.items()] or ['| none | 0 | 0 | 0 | 0 |']
    for key, reason in (summary.get('history_failures') or {}).items():
        lines.append(f'Training history for {key} unavailable: {reason}.')
    return lines + ['']
