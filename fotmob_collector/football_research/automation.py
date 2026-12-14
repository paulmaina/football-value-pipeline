"""Automated FotMob runs (Paul, 3 Dec 2026): the weekly top-up's request budget and the forecast run's look-ahead check.

Nothing here makes a request. Both read what the collector already stored: the league-season fixture lists
(``data/checkpoints/league_<key>_<season>.json``), the normalised records and the pre-kickoff captures
(``<features_dir>/prematch/<yyyy-mm>.jsonl``). Settings live in ``fotmob_automation_config.json`` at the
repository root.

*Top-up budget.* The weekly top-up collects every finished match of the current season of the competitions in league_registry.py
that is not stored yet. Its budget is the configured default (300 since 8 Dec 2026) unless the backlog needs more:
then robots.txt,
the fixture pages and the missing matches, plus a margin for retries, never above the hard cap (600). The override
is returned (and logged by the caller) so it is never silent.

*Look-ahead freshness.* For every match of the competitions in league_registry.py kicking off within the next ``hours`` (48), the
latest capture taken before kickoff must be recent: at most ``capture_max_age_hours`` (12) old, or, for a kickoff
within ``near_kickoff_hours`` (3), at most ``near_kickoff_max_age_hours`` (1) old unless it already shows a
confirmed lineup. The matches come from the stored fixture lists and, so a fixture the lists miss is not missed,
from the forecast's own fixture list (matched by team names and kickoff; one without a match counts as missing,
because only reading the league pages again can find it). Matches that kicked off between ``finished_days`` (7)
ago and ``finished_after_minutes`` (150) ago must be stored as finished matches.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

from . import leagues as lg
from . import lookahead as la
from .normalization import record_phase, unmet_requirements
from .reporting import load_requirements
from .timing import PREMATCH_DIR

CONFIG_FILE = Path(__file__).resolve().parents[2] / "fotmob_automation_config.json"
TOP_UP_PROFILE = "backfill"  # what a stored finished match must have, as collect-league judges it
FRESH, STALE, MISSING = "fresh", "stale", "missing"
# Worst case per league-season list read: the ?season= value is tried in two formats.
PAGES_PER_SEASON_LIST = 2


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    """The automation settings (``top_up`` and ``lookahead_refresh``), checked for the keys every caller reads."""
    data = json.loads(Path(path or CONFIG_FILE).read_text(encoding="utf-8"))
    needed = {
        "top_up": ("default_budget", "hard_cap", "margin_min", "margin_share", "finished_after_minutes"),
        "lookahead_refresh": ("hours", "capture_max_age_hours", "near_kickoff_hours", "near_kickoff_max_age_hours",
                              "finished_days", "finished_after_minutes", "budget", "wall_clock_minutes",
                              "forecast_wait_minutes"),
    }
    for section, keys in needed.items():
        missing = [k for k in keys if k not in (data.get(section) or {})]
        if missing:
            raise ValueError(f"fotmob_automation_config.json {section} lacks {', '.join(missing)}")
    top = data["top_up"]
    if not 1 <= int(top["default_budget"]) <= int(top["hard_cap"]):
        raise ValueError("fotmob_automation_config.json top_up needs 1 <= default_budget <= hard_cap")
    return data


def _utc(value: Any) -> datetime | None:
    return la.parse_utc(value)


def _stamp(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ----- stored fixture lists -----------------------------------------------------------------------------------


def league_lists(checkpoints_dir: Path, league_keys: Iterable[str] | None = None) -> dict[str, list[dict[str, Any]]]:
    """League key -> its stored league-season checkpoints that carry a fixture list, oldest season first."""
    wanted = set(league_keys) if league_keys is not None else None
    found: dict[str, list[dict[str, Any]]] = {}
    for path in sorted(Path(checkpoints_dir).glob("league_*.json")):
        try:
            checkpoint = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        key, season = checkpoint.get("league_key"), checkpoint.get("season")
        if not key or not season or not isinstance(checkpoint.get("fixture_list"), list):
            continue
        if wanted is not None and key not in wanted:
            continue
        found.setdefault(key, []).append(checkpoint)
    for checkpoints in found.values():
        checkpoints.sort(key=lambda c: lg.parse_season(c["season"]))
    return found


def _called_off(entry: dict[str, Any]) -> bool:
    return bool(entry.get("cancelled") or entry.get("postponed"))


def stored_finished(storage: Any, provider: str, fixture_id: str, requirements: dict[str, Any] | None = None) -> bool:
    """A stored, usable record of a finished match (meeting ``requirements`` when given)."""
    record = storage.load_normalized(provider, fixture_id)
    if not record or record.get("collection_status") == "failed" or record_phase(record) != "post_match":
        return False
    return requirements is None or not unmet_requirements(record, requirements)


def next_season(season: str) -> str:
    start, end = lg.parse_season(season)
    return f"{start + 1}/{end + 1}"


# ----- weekly top-up -----------------------------------------------------------------------------------------


def top_up_plan(storage: Any, provider: str, league_keys: list[str], now: datetime,
                config: dict[str, Any]) -> dict[str, Any]:
    """What the top-up will need, from the stored lists alone: per league, the seasons and missing matches.

    A league's seasons are its latest stored season (the one its fixtures page shows by default is read again
    anyway) and every older stored season with a listed match that kicked off at least ``finished_after_minutes``
    ago and is not stored as finished. Pages: the default page per league, two per older season whose list is not
    settled (it is read again with ``?season=``), and two for the next season once every listed match of the
    latest one has kicked off (the season rollover).
    """
    settings = config["top_up"]
    finished_before = now - timedelta(minutes=float(settings["finished_after_minutes"]))
    requirements = load_requirements(profile=TOP_UP_PROFILE)
    lists = league_lists(storage.config.checkpoints_dir, league_keys)
    leagues: dict[str, Any] = {}
    pages = matches = 0
    for key in league_keys:
        checkpoints = lists.get(key, [])
        entry: dict[str, Any] = {"seasons": {}, "pages": 1}  # the default fixtures page
        for index, checkpoint in enumerate(checkpoints):
            done = set(checkpoint.get("completed_ids") or [])
            missing = []
            for match in checkpoint["fixture_list"]:
                kickoff = _utc(match.get("kickoff_utc"))
                fid = str(match.get("fixture_id"))
                if kickoff is None or kickoff > finished_before or _called_off(match) or fid in done:
                    continue
                if not stored_finished(storage, provider, fid, requirements):
                    missing.append(fid)
            latest = index == len(checkpoints) - 1
            if not missing and not latest:
                continue
            settled = all(m.get("finished") or _called_off(m) for m in checkpoint["fixture_list"])
            season_pages = 0 if latest or settled else PAGES_PER_SEASON_LIST
            entry["seasons"][checkpoint["season"]] = {"missing": len(missing), "pages": season_pages}
            entry["pages"] += season_pages
            matches += len(missing)
            if latest:
                kickoffs = [_utc(m.get("kickoff_utc")) for m in checkpoint["fixture_list"] if not _called_off(m)]
                if kickoffs and all(k is not None and k <= now for k in kickoffs):
                    entry["next_season"] = next_season(checkpoint["season"])
                    entry["pages"] += PAGES_PER_SEASON_LIST
        if not checkpoints:
            entry["note"] = "no stored fixture list: the default page is read and its finished matches counted then"
        pages += entry["pages"]
        leagues[key] = entry
    needed = 1 + pages + matches  # robots.txt, fixture pages, missing matches
    return {"leagues": leagues, "pages": pages, "missing_matches": matches, **top_up_budget(needed, config)}


def top_up_budget(needed: int, config: dict[str, Any]) -> dict[str, Any]:
    """The run's request budget for ``needed`` requests: the default, or needed plus a margin up to the hard cap.

    The margin (the larger of ``margin_min`` and ``margin_share`` of ``needed``, rounded up) covers retries and
    matches the stored lists do not know about yet.
    """
    settings = config["top_up"]
    default, cap = int(settings["default_budget"]), int(settings["hard_cap"])
    margin = max(int(settings["margin_min"]), math.ceil(float(settings["margin_share"]) * needed))
    wanted = needed + margin
    budget = default if wanted <= default else min(cap, wanted)
    override = budget != default
    capped = wanted > cap
    if not override:
        note = f"budget {default} (default): {needed} requests needed, {wanted} with the margin"
    elif capped:
        note = (f"budget raised from {default} to the hard cap {cap}: {needed} requests needed, {wanted} with the "
                f"margin; the rest waits for the next run")
    else:
        note = f"budget raised from {default} to {budget}: {needed} requests needed plus a margin of {margin}"
    return {"needed": needed, "margin": margin, "default_budget": default, "hard_cap": cap, "budget": budget,
            "override": override, "capped": capped, "note": note}


# ----- forecast run: 48-hour look-ahead --------------------------------------------------------------------


def load_captures(features_dir: Path | None, now: datetime, hours: float) -> dict[str, dict[str, Any]]:
    """Match ID -> its latest pre-kickoff capture, from the capture files of the months the window touches."""
    if features_dir is None:
        return {}
    folder = Path(features_dir) / PREMATCH_DIR
    if not folder.is_dir():
        return {}
    months = {(now - timedelta(days=days)).strftime("%Y-%m") for days in range(0, 3)}
    months |= {(now + timedelta(hours=hours)).strftime("%Y-%m")}
    latest: dict[str, dict[str, Any]] = {}
    for path in sorted(folder.glob("*.jsonl")):
        if path.stem not in months:
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                capture = json.loads(line)
            except ValueError:
                continue
            fid, captured = str(capture.get("match_id") or ""), _utc(capture.get("captured_at_utc"))
            if not fid or captured is None or captured > now:
                continue
            seen = latest.get(fid)
            if seen is None or captured > _utc(seen["captured_at_utc"]):
                latest[fid] = capture
    return latest


def capture_status(kickoff: datetime, capture: dict[str, Any] | None, now: datetime,
                   settings: dict[str, Any]) -> tuple[str, str]:
    """(fresh, stale or missing, reason) for one upcoming match and its latest pre-kickoff capture."""
    if capture is None:
        return MISSING, "no pre-kickoff capture"
    captured = _utc(capture.get("captured_at_utc"))
    if captured is None or captured >= kickoff:
        return MISSING, "no pre-kickoff capture"
    age = (now - captured).total_seconds() / 3600
    to_kickoff = (kickoff - now).total_seconds() / 3600
    if to_kickoff <= float(settings["near_kickoff_hours"]):
        if capture.get("lineup") == "confirmed":
            return FRESH, "confirmed lineup captured"
        limit = float(settings["near_kickoff_max_age_hours"])
        if age <= limit:
            return FRESH, f"captured {age:.1f} h ago, kickoff within {settings['near_kickoff_hours']} h"
        return STALE, f"captured {age:.1f} h ago, over {limit:g} h with kickoff within {settings['near_kickoff_hours']} h"
    limit = float(settings["capture_max_age_hours"])
    if age <= limit:
        return FRESH, f"captured {age:.1f} h ago"
    return STALE, f"captured {age:.1f} h ago, over {limit:g} h"


def lookahead_plan(storage: Any, provider: str, features_dir: Path | None, forecast_file: Path | None,
                   now: datetime, config: dict[str, Any], league_keys: list[str] | None = None) -> dict[str, Any]:
    """Which upcoming matches need a new capture and which recent matches are not stored as finished.

    Returns ``needed`` (anything stale, missing or unlisted), the upcoming matches with their status, the forecast
    fixtures no stored list names (``unlisted``), the leagues whose pages must be read again, the IDs already fresh
    (not fetched again) and the finished matches to fetch by ID.
    """
    settings = config["lookahead_refresh"]
    hours = float(settings["hours"])
    end = now + timedelta(hours=hours)
    lists = league_lists(storage.config.checkpoints_dir, league_keys)
    captures = load_captures(features_dir, now, hours)
    finished_from = now - timedelta(days=float(settings["finished_days"]))
    finished_before = now - timedelta(minutes=float(settings["finished_after_minutes"]))
    upcoming: list[dict[str, Any]] = []
    finished_missing: list[dict[str, Any]] = []
    seen: set[str] = set()
    for key, checkpoints in sorted(lists.items()):
        for checkpoint in checkpoints:
            for match in checkpoint["fixture_list"]:
                fid = str(match.get("fixture_id"))
                kickoff = _utc(match.get("kickoff_utc"))
                if kickoff is None or fid in seen or _called_off(match):
                    continue
                if now < kickoff <= end and not match.get("finished"):
                    seen.add(fid)
                    status, reason = capture_status(kickoff, captures.get(fid), now, settings)
                    upcoming.append({"fixture_id": fid, "league_key": key, "kickoff_utc": _stamp(kickoff),
                                     "home_team": match.get("home_team"), "away_team": match.get("away_team"),
                                     "status": status, "reason": reason})
                elif finished_from <= kickoff <= finished_before:
                    seen.add(fid)
                    if not stored_finished(storage, provider, fid):
                        finished_missing.append({"fixture_id": fid, "league_key": key, "kickoff_utc": _stamp(kickoff)})
    upcoming.sort(key=lambda m: (m["kickoff_utc"], m["fixture_id"]))
    finished_missing.sort(key=lambda m: (m["kickoff_utc"], m["fixture_id"]))
    unlisted = []
    for fixture in la.load_lookahead(forecast_file, now=now, hours=hours):
        listed = [la.LookaheadFixture(m["league_key"], _utc(m["kickoff_utc"]), m["home_team"] or "", m["away_team"] or "")
                  for m in upcoming]
        if la.match_fixture(fixture.home_team, fixture.away_team, listed, kickoff=fixture.kickoff_utc) is None:
            unlisted.append(fixture.to_dict())
    due = [m for m in upcoming if m["status"] != FRESH]
    leagues = sorted({m["league_key"] for m in due})
    if unlisted:
        # A forecast fixture no stored list names: only reading the pages again can find it (every league's).
        leagues = sorted(league_keys or lg.load_leagues())
    counts = {status: sum(1 for m in upcoming if m["status"] == status) for status in (FRESH, STALE, MISSING)}
    return {
        "hours": hours,
        "window_start_utc": _stamp(now),
        "window_end_utc": _stamp(end),
        "needed": bool(due or unlisted or finished_missing),
        "upcoming": upcoming,
        "counts": counts,
        "unlisted": unlisted,
        "leagues_to_read": leagues,
        "fresh_ids": [m["fixture_id"] for m in upcoming if m["status"] == FRESH],
        "finished_missing": finished_missing,
    }
