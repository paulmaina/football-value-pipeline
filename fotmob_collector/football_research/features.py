"""Compact per-match feature export (FotMob integration step 4, part A).

One JSON line per finished match in ``<features_dir>/<league_key>/<season>.jsonl`` (season as ``2024-2025`` in the
file name), sorted by kickoff then match ID, built only from the normalised records, so the whole export can be
regenerated offline from the store. The same records always give byte-identical files.

Fields come from an explicit allowlist and nothing else: identity, FotMob and pipeline team names, and the
post-match block (goals, xG, xGOT, shots, shots on target, big chances, big chances missed, possession, corners,
fouls, yellow and red cards; from schema 2, 3 Dec 2026, also non-penalty xG, open-play and set-piece xG, touches in
the opposition box and regulation-time penalty goals, the last counted from the record's shot map). A value the record does not have stays null, never zero. Nothing odds-like is
exported (no betting odds, win probabilities, momentum or prediction widgets): every key is checked against
``FORBIDDEN_KEY`` before a line is written.

Pipeline team names come only from ``fotmob_team_aliases.json`` (``team_aliases``); an unresolved team is null.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .storage import season_slug
from .team_aliases import pipeline_name
from .timing import POST_MATCH, PREMATCH_DIR

SCHEMA_VERSION = "fotmob-features-2"
FORBIDDEN_KEY = re.compile(r"odds|probab|predict|momentum|bet", re.IGNORECASE)

IDENTITY_KEYS: tuple[str, ...] = (
    "schema_version",
    "match_id",
    "league_key",
    "fotmob_league_id",
    "season",
    "kickoff_utc",
    "round",
    "home_fotmob_team_id",
    "away_fotmob_team_id",
    "home_fotmob_name",
    "away_fotmob_name",
    "home_team",
    "away_team",
)
# Export name -> FotMob statistic key in the record's team_statistics["All"] (goals and xG come from the record's
# own teams and xg blocks).
STATISTICS: tuple[tuple[str, str | None], ...] = (
    ("goals", None),
    ("xg", "expected_goals"),
    ("xgot", "expected_goals_on_target"),
    ("shots", "total_shots"),
    ("shots_on_target", "ShotsOnTarget"),
    ("big_chances", "big_chance"),
    ("big_chances_missed", "big_chance_missed_title"),
    ("possession", "BallPossesion"),
    ("corners", "corners"),
    ("fouls", "fouls"),
    ("yellow_cards", "yellow_cards"),
    ("red_cards", "red_cards"),
    # Schema 2 (3 Dec 2026; research candidate C6F-xG, plan Phase 9 step 7).
    ("npxg", "expected_goals_non_penalty"),
    ("xg_open_play", "expected_goals_open_play"),
    ("xg_set_play", "expected_goals_set_play"),
    ("touches_opp_box", "touches_opp_box"),
    ("penalty_goals", None),
)
REGULATION_PERIODS = ("FirstHalf", "SecondHalf")
POST_MATCH_KEYS: tuple[str, ...] = tuple(f"{side}_{name}" for name, _ in STATISTICS for side in ("home", "away"))
TRAILER_KEYS: tuple[str, ...] = ("source_collected_at_utc",)
# Every key a line may carry, in order; the post-match block is the phase marker of every field inside it.
ALLOWED_KEYS: tuple[str, ...] = IDENTITY_KEYS + (POST_MATCH,) + TRAILER_KEYS

_NUMBER = re.compile(r"^-?\d+(\.\d+)?$")


def _number(value: Any) -> int | float | None:
    """A statistic as a number; anything else (missing, "464 (87%)", text) is None, never zero."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip()
    if not _NUMBER.match(text):
        return None
    return float(text) if "." in text else int(text)


def _statistic(record: dict[str, Any], key: str) -> tuple[Any, Any]:
    """(home, away) for a FotMob statistic key over the whole match; the first entry that carries a value wins."""
    groups = ((record.get("team_statistics") or {}).get("All") or {})
    if not isinstance(groups, dict):
        return None, None
    for items in groups.values():
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict) or item.get("key") != key or item.get("type") == "title":
                continue
            home, away = _number(item.get("home")), _number(item.get("away"))
            if home is not None or away is not None:
                return home, away
    return None, None


def _penalty_goals(record: dict[str, Any], home_id: Any, away_id: Any) -> tuple[Any, Any]:
    """(home, away) penalties scored in regulation time, from the record's shot map; None when it has no shot map.

    A shot counts when its situation is "Penalty", its event a goal and its period the first or second half (a
    penalty shootout is never a goal of the match)."""
    shots = (record.get("additional_match_data") or {}).get("shots")
    if not isinstance(shots, list) or not shots or home_id is None or away_id is None:
        return None, None
    counts = {str(home_id): 0, str(away_id): 0}
    for shot in shots:
        if (isinstance(shot, dict) and shot.get("situation") == "Penalty" and shot.get("eventType") == "Goal"
                and shot.get("period") in REGULATION_PERIODS and str(shot.get("teamId")) in counts):
            counts[str(shot["teamId"])] += 1
    return counts[str(home_id)], counts[str(away_id)]


def skip_reason(record: dict[str, Any]) -> str | None:
    """Why a stored record has no export line (None when it has one)."""
    if record.get("collection_status") == "failed":
        return "failed"
    status = record.get("kickoff_and_status") or {}
    if status.get("finished") is not True or status.get("cancelled"):
        return "not_finished"
    league = record.get("league_season") or {}
    if not league.get("league_key"):
        return "competition_not_mapped"
    if not league.get("season"):
        return "no_season"
    return None


def build_line(record: dict[str, Any], aliases: dict[str, dict[str, str]]) -> dict[str, Any]:
    """The export line of one finished match, allowlisted keys only."""
    league = record.get("league_season") or {}
    teams = record.get("teams") or {}
    home, away = teams.get("home") or {}, teams.get("away") or {}
    ident = record.get("match_identity") or {}
    league_key = league["league_key"]
    xg = record.get("xg") or {}
    post: dict[str, Any] = {}
    for name, key in STATISTICS:
        if name == "goals":
            values = (_number(home.get("score")), _number(away.get("score")))
        elif name == "penalty_goals":
            values = _penalty_goals(record, home.get("team_id"), away.get("team_id"))
        elif name == "xg" and (xg.get("home_xg") is not None or xg.get("away_xg") is not None):
            values = (_number(xg.get("home_xg")), _number(xg.get("away_xg")))
        else:
            values = _statistic(record, key) if key else (None, None)
        if name == "red_cards" and values == (None, None):
            values = (_number(home.get("red_cards")), _number(away.get("red_cards")))
        post[f"home_{name}"], post[f"away_{name}"] = values
    fotmob_league_id = league.get("parent_league_id") or league.get("league_id")
    line = {
        "schema_version": SCHEMA_VERSION,
        "match_id": str(record["fixture_id"]),
        "league_key": league_key,
        "fotmob_league_id": str(fotmob_league_id) if fotmob_league_id is not None else None,
        "season": league["season"],
        "kickoff_utc": (record.get("kickoff_and_status") or {}).get("kickoff_utc"),
        "round": ident.get("match_round") or league.get("league_round_name"),
        "home_fotmob_team_id": home.get("team_id"),
        "away_fotmob_team_id": away.get("team_id"),
        "home_fotmob_name": home.get("name"),
        "away_fotmob_name": away.get("name"),
        "home_team": pipeline_name(aliases, league_key, home.get("team_id")),
        "away_team": pipeline_name(aliases, league_key, away.get("team_id")),
        POST_MATCH: {k: post[k] for k in POST_MATCH_KEYS},
        "source_collected_at_utc": (record.get("freshness") or {}).get("fetched_at_utc"),
    }
    check_line(line)
    return line


def check_line(line: dict[str, Any]) -> None:
    """Refuse a line with a key outside the allowlist or any odds-like key."""
    if tuple(line) != ALLOWED_KEYS or tuple(line[POST_MATCH]) != POST_MATCH_KEYS:
        raise ValueError("Export line keys differ from the allowlist")
    for key in (*line, *line[POST_MATCH]):
        if FORBIDDEN_KEY.search(key):
            raise ValueError(f"Odds-like key {key!r} may not be exported")


def _sort_key(line: dict[str, Any]) -> tuple[str, int, str]:
    match_id = line["match_id"]
    return (line["kickoff_utc"] or "", int(match_id) if match_id.isdigit() else 0, match_id)


def export_features(
    records: list[dict[str, Any]],
    features_dir: Path,
    aliases: dict[str, dict[str, str]],
    leagues: list[str] | None = None,
    seasons: list[str] | None = None,
    prune: bool = False,
) -> dict[str, Any]:
    """Write one ``.jsonl`` per league and season from the records; returns what was written.

    ``leagues``/``seasons`` limit the files written (None: all). ``prune`` also removes compact files whose
    league-season has no exportable record left (the prematch folder is never touched). A file whose content is
    unchanged is not rewritten.
    """
    features_dir = Path(features_dir)
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    skipped: Counter[str] = Counter()
    for record in records:
        reason = skip_reason(record)
        if reason:
            skipped[reason] += 1
            continue
        line = build_line(record, aliases)
        groups[(line["league_key"], line["season"])].append(line)
    files: dict[str, dict[str, Any]] = {}
    unresolved = 0
    for (league_key, season), lines in sorted(groups.items()):
        if (leagues and league_key not in leagues) or (seasons and season not in seasons):
            continue
        lines.sort(key=_sort_key)
        path = features_dir / league_key / f"{season_slug(season)}.jsonl"
        data = b"".join(canonical_line(line) for line in lines)
        changed = not (path.exists() and path.read_bytes() == data)
        if changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        unresolved += sum((line["home_team"] is None) + (line["away_team"] is None) for line in lines)
        files[path.relative_to(features_dir).as_posix()] = {"lines": len(lines), "bytes": len(data), "changed": changed}
    removed: list[str] = []
    if prune and features_dir.exists():
        for path in sorted(features_dir.glob("*/*.jsonl")):
            relative = path.relative_to(features_dir).as_posix()
            if path.parent.name != PREMATCH_DIR and relative not in files:
                path.unlink()
                removed.append(relative)
    total_lines = sum(f["lines"] for f in files.values())
    total_bytes = sum(f["bytes"] for f in files.values())
    return {
        "features_dir": features_dir.as_posix(),
        "files": files,
        "lines": total_lines,
        "bytes": total_bytes,
        "bytes_per_line": round(total_bytes / total_lines, 1) if total_lines else None,
        "skipped": dict(sorted(skipped.items())),
        "unresolved_team_sides": unresolved,
        "removed": removed,
    }


def canonical_line(line: dict[str, Any]) -> bytes:
    """One export line: keys in allowlist order (not sorted), no spaces, UTF-8, newline."""
    return (json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
