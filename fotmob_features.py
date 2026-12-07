"""FotMob feature builder for the research model (docs/plan.md, Phase 9 step 6). Offline, except one display read.

No forecast, research probability, shortlist pick, rank, tier, label or grade reads this module. Research candidate
C6F-xG (step 7, research_xg.py; harness feature candidates) reads it offline. Two other readers, both display or
reporting only: the weekly performance review ("FotMob store", report only) and, since step 8 (3 Dec 2026), the live
forecast run's master Heads-up, which freezes each master pick's pre-kickoff absences (``FotmobFeatures.absences``
with the alias file's team IDs, ``load_aliases``) in its run summary.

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
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / 'fotmob_features_config.json'
EXPORT_DIR = ROOT / '.football_cache' / 'fotmob'
ALIASES_PATH = ROOT / 'fotmob_collector' / 'fotmob_team_aliases.json'
PREMATCH = 'prematch'
SCHEMA_VERSION = 'fotmob-features-3'  # the collector's current export schema
# Schemas read: 3 (plan Phase 10 step 1, 7 Dec 2026) keeps every schema 2 field in place and appends blocks this
# module does not read yet, so the fields read here are the same in both.
SCHEMA_VERSIONS = ('fotmob-features-2', 'fotmob-features-3')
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

    def stat(self, side: str, name: str) -> float | None:
        return dict(self.stats)[f'{side}_{name}']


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
    return out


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
                                 line['away_fotmob_team_id'], tuple(line[POST_MATCH].items())))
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
    lines += ['Offline research data (docs/plan.md, Phase 9): nothing live reads it. Matches stored in the compact '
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
