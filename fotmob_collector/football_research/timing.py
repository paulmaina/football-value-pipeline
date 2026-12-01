"""When each field of a FotMob record becomes known, relative to kickoff (FotMob integration step 4, part C).

Post-match fields (goals, xG, team and player statistics) are marked ``post_match``. Lists FotMob shows before a
match (absences, lineups, form, team news, head-to-head) are marked ``pre_match`` only when the page was captured
before kickoff; read from a page captured at or after kickoff they are marked ``captured_after_kickoff`` (a
finished match's page shows them as they stood at the end, not as anyone could have known them beforehand), and
``unknown`` when the capture or kickoff time is missing.

A pre-kickoff capture's absences and lineup are also appended to ``<features_dir>/prematch/<yyyy-mm>.jsonl``
(month of the capture; append-only, one line per capture). A list from a page captured after kickoff is never
written there.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

PRE_MATCH = "pre_match"
POST_MATCH = "post_match"
AFTER_KICKOFF = "captured_after_kickoff"
UNKNOWN = "unknown"

# Fields that exist only once the match is played.
POST_MATCH_FIELDS: tuple[str, ...] = ("goals", "xg", "team_statistics", "player_statistics")
# Fields FotMob shows before kickoff: pre-match only when captured before kickoff.
PRE_KICKOFF_FIELDS: tuple[str, ...] = (
    "injuries_and_availability",
    "suspensions",
    "lineups_and_formations",
    "team_form",
    "recent_results",
    "team_news",
    "head_to_head",
)
# 2 (FotMob step 5): adds the lineup lists (starters per side with formation); lines written as 1 stay as they are.
PREMATCH_SCHEMA_VERSION = "fotmob-prematch-2"
PREMATCH_DIR = "prematch"


def _parse(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def field_timing(captured_at_utc: Any, kickoff_and_status: dict[str, Any] | None) -> dict[str, Any]:
    """Each field's phase for a page captured at ``captured_at_utc`` (the fetch time) of a match with this status."""
    status = kickoff_and_status or {}
    kickoff_utc = status.get("kickoff_utc")
    captured, kickoff = _parse(captured_at_utc), _parse(kickoff_utc)
    seconds = (kickoff - captured).total_seconds() if captured and kickoff else None
    before = bool(
        seconds is not None and seconds > 0 and not status.get("started") and not status.get("finished")
    )
    lists = PRE_MATCH if before else (UNKNOWN if seconds is None else AFTER_KICKOFF)
    return {
        "captured_at_utc": captured_at_utc,
        "kickoff_utc": kickoff_utc,
        "minutes_before_kickoff": round(seconds / 60.0, 1) if seconds is not None else None,
        "captured_before_kickoff": before,
        "fields": {**{f: POST_MATCH for f in POST_MATCH_FIELDS}, **{f: lists for f in PRE_KICKOFF_FIELDS}},
    }


def record_field_timing(record: dict[str, Any]) -> dict[str, Any]:
    """``field_timing`` for a stored record, from its own fetch time and status (no request)."""
    return field_timing((record.get("freshness") or {}).get("fetched_at_utc"), record.get("kickoff_and_status"))


def _player(entry: dict[str, Any]) -> dict[str, Any]:
    return {k: entry.get(k) for k in ("player_id", "name", "team_side", "reason", "expected_return")}


def lineup_status(lineups: dict[str, Any] | None) -> str | None:
    """"predicted" when FotMob labels the lineup predicted, "confirmed" for any other lineup with starters, else None."""
    lineups = lineups or {}
    if str(lineups.get("lineup_type") or "").casefold() == "predicted":
        return "predicted"
    has_starters = any((lineups.get(side) or {}).get("starters") for side in ("home", "away"))
    return "confirmed" if has_starters else None


def _starter(entry: dict[str, Any]) -> dict[str, Any]:
    return {k: entry.get(k) for k in ("player_id", "name", "position", "shirt_number")}


def lineup_lists(lineups: dict[str, Any] | None) -> dict[str, Any]:
    """Each side's formation and starting players as FotMob shows them (empty lists before a lineup is out)."""
    lineups = lineups or {}
    out: dict[str, Any] = {}
    for side in ("home", "away"):
        team = lineups.get(side) if isinstance(lineups.get(side), dict) else {}
        out[side] = {
            "formation": team.get("formation"),
            "starters": [_starter(p) for p in team.get("starters") or [] if isinstance(p, dict)],
        }
    return out


def prematch_entry(record: dict[str, Any]) -> dict[str, Any] | None:
    """The prematch line for a record captured before kickoff; None for any other capture.

    ``suspended``: absences FotMob types as suspensions. ``doubtful``: other absences whose expected return is
    "Doubtful". ``injured``: every other absence, with FotMob's reason (injury, international duty, ...).
    ``lineup``: the lineup's status (confirmed, predicted or None); ``lineups``: each side's formation and starters.
    """
    timing = record.get("field_timing") or record_field_timing(record)
    if not timing.get("captured_before_kickoff"):
        return None
    absences = [a for a in record.get("injuries_and_availability") or [] if isinstance(a, dict)]
    suspended = [a for a in absences if a.get("category") == "suspension"]
    others = [a for a in absences if a.get("category") != "suspension"]
    doubtful = [a for a in others if str(a.get("expected_return") or "").strip().casefold() == "doubtful"]
    injured = [a for a in others if a not in doubtful]
    teams = record.get("teams") or {}
    league = record.get("league_season") or {}
    return {
        "schema_version": PREMATCH_SCHEMA_VERSION,
        "match_id": str(record.get("fixture_id")),
        "league_key": league.get("league_key"),
        "season": league.get("season"),
        "kickoff_utc": timing.get("kickoff_utc"),
        "home_fotmob_team_id": (teams.get("home") or {}).get("team_id"),
        "away_fotmob_team_id": (teams.get("away") or {}).get("team_id"),
        "captured_at_utc": timing.get("captured_at_utc"),
        "minutes_before_kickoff": timing.get("minutes_before_kickoff"),
        "injured": [_player(a) for a in injured],
        "suspended": [_player(a) for a in suspended],
        "doubtful": [_player(a) for a in doubtful],
        "lineup": lineup_status(record.get("lineups_and_formations")),
        "lineups": lineup_lists(record.get("lineups_and_formations")),
    }


def prematch_path(features_dir: Path, captured_at_utc: str) -> Path:
    return Path(features_dir) / PREMATCH_DIR / f"{captured_at_utc[:7]}.jsonl"


def append_prematch(features_dir: Path, entry: dict[str, Any]) -> Path | None:
    """Append one capture to its month's file; a capture already there (same match and time) is not repeated."""
    captured = str(entry.get("captured_at_utc") or "")
    if len(captured) < 7:
        return None
    path = prematch_path(features_dir, captured)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                seen = json.loads(line)
            except ValueError:
                continue
            if seen.get("match_id") == entry["match_id"] and seen.get("captured_at_utc") == captured:
                return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as handle:
        handle.write((json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
    return path
