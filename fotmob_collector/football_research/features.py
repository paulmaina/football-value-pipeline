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

Schema 3 (plan Phase 10 step 1, 7 Dec 2026) keeps every schema 2 key in place and appends what the Phase 10 feature
builder needs: in the post-match block, team statistics (shots inside and outside the box, accurate passes and pass
accuracy, passes in the opposition and own half, duels, ground and aerial duels won, tackles, interceptions,
clearances, keeper saves, blocked shots, offsides), first- and second-half goals (from the event list's half-time
and full-time markers) and xG, shot-map aggregates (shots, xG, shots with an inside-the-box flag and those inside,
headers, fast breaks and their xG, penalty kicks taken in regulation time; own goals and shootout kicks left out), passes into the final third summed over
the players' statistics, and the attendance; then three blocks: ``lineups`` (per side the FotMob team ID, formation,
FotMob's average starter age and total starter market value, and one row per listed player in ``LINEUP_COLUMNS``
order: ID, starter, position ID, age, market value at the match, minutes played, minute subbed on, minute subbed
off), ``venue`` (referee name and ID, stadium name, city, country, latitude, longitude, capacity and surface) and
``weather`` (as FotMob shows it; whether it is a forecast or an observation is plan Phase 10 step 2's question).
Schema 4 (plan Phase 10, F-dominance, 7 Dec 2026) appends one post-match value per side, ``shotmap_xpts``: expected
points from the shot map, every regulation-time shot an independent chance at its xG (``_shot_xpts``).
None of them carries the injury and suspension lists (collection-time on historical pages), the info box's referee
statistics, team news, the poll, momentum, top players or scorers, or fantasy fields.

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

SCHEMA_VERSION = "fotmob-features-4"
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
    # Schema 3 (7 Dec 2026; plan Phase 10 step 1). Team statistics over the whole match.
    ("shots_inside_box", "shots_inside_box"),
    ("shots_outside_box", "shots_outside_box"),
    ("passes_accurate", "accurate_passes"),
    ("pass_accuracy_pct", "accurate_passes"),
    ("passes_opposition_half", "opposition_half_passes"),
    ("passes_own_half", "own_half_passes"),
    ("duels_won", "duel_won"),
    ("ground_duels_won", "ground_duels_won"),
    ("aerials_won", "aerials_won"),
    ("tackles", "matchstats.headers.tackles"),
    ("interceptions", "interceptions"),
    ("clearances", "clearances"),
    ("keeper_saves", "keeper_saves"),
    ("blocked_shots", "blocked_shots"),
    ("offsides", "Offsides"),
    # Halves: goals from the event list's markers, xG from the half's statistics.
    ("goals_first_half", None),
    ("goals_second_half", None),
    ("xg_first_half", "expected_goals"),
    ("xg_second_half", "expected_goals"),
    # Shot map (own goals and shootout kicks left out).
    ("shotmap_shots", None),
    ("shotmap_xg", None),
    ("shotmap_box_flagged", None),
    ("shotmap_inside_box", None),
    ("shotmap_headers", None),
    ("shotmap_headers_xg", None),
    ("shotmap_fast_breaks", None),
    ("shotmap_fast_breaks_xg", None),
    ("shotmap_penalties", None),
    # Summed over the players' statistics.
    ("passes_final_third", None),
    # Schema 4 (7 Dec 2026; plan Phase 10, F-dominance). Expected points from the shot map (``_shot_xpts``).
    ("shotmap_xpts", None),
)
REGULATION_PERIODS = ("FirstHalf", "SecondHalf")
HALF_PERIODS = {"xg_first_half": "FirstHalf", "xg_second_half": "SecondHalf"}
# Statistics FotMob gives as "290 (79%)": the count is the first number, the share the second. Only these are read
# that way; every other statistic must be a plain number (a schema 2 value never changes).
SHARE_STATISTICS = frozenset({"pass_accuracy_pct"})
COUNT_STATISTICS = frozenset({"passes_accurate", "ground_duels_won", "aerials_won"})
COUNT_WITH_SHARE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*\((-?\d+(?:\.\d+)?)%\)\s*$")
FINAL_THIRD_PLAYER_STAT = "Passes into final third"
POST_MATCH_KEYS: tuple[str, ...] = tuple(f"{side}_{name}" for name, _ in STATISTICS for side in ("home", "away")) + (
    "attendance",
)
LINEUPS, VENUE, WEATHER = "lineups", "venue", "weather"
LINEUP_TEAM_KEYS: tuple[str, ...] = ("team_id", "formation", "average_starter_age", "total_starter_market_value",
                                     "players")
# One row per listed player (starters first, then substitutes, in FotMob's order).
LINEUP_COLUMNS: tuple[str, ...] = ("player_id", "starter", "position_id", "age", "market_value", "minutes",
                                   "sub_in_minute", "sub_out_minute")
VENUE_KEYS: tuple[str, ...] = ("referee_name", "referee_id", "stadium_name", "stadium_city", "stadium_country",
                               "stadium_lat", "stadium_long", "stadium_capacity", "stadium_surface")
WEATHER_KEYS: tuple[str, ...] = ("temperature", "precipitation", "snow", "wind_speed", "wind_direction",
                                 "relative_humidity", "cloud_cover", "description", "api_used", "last_updated_utc",
                                 "valid_time_utc")
WEATHER_SOURCE = {"temperature": "temperature", "precipitation": "precipitation", "snow": "snow",
                  "wind_speed": "windSpeed", "wind_direction": "windDirectionCardinal",
                  "relative_humidity": "relativeHumidity", "cloud_cover": "cloudCover", "description": "description",
                  "api_used": "apiUsed", "last_updated_utc": "lastUpdated", "valid_time_utc": "validTimeUtc"}
TRAILER_KEYS: tuple[str, ...] = ("source_collected_at_utc",)
# Every key a line may carry, in order; the post-match block is the phase marker of every field inside it.
ALLOWED_KEYS: tuple[str, ...] = IDENTITY_KEYS + (POST_MATCH, LINEUPS, VENUE, WEATHER) + TRAILER_KEYS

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


def _count_or_share(value: Any, mode: str | None) -> int | float | None:
    """A plain number (``mode`` None), or from "290 (79%)" the count ("count", a plain number also accepted) or the
    share ("share")."""
    if mode is None:
        return _number(value)
    found = COUNT_WITH_SHARE.match(value) if isinstance(value, str) else None
    if found:
        return _number(found.group(2 if mode == "share" else 1))
    return None if mode == "share" else _number(value)


def _statistic(record: dict[str, Any], key: str, period: str = "All", mode: str | None = None) -> tuple[Any, Any]:
    """(home, away) for a FotMob statistic key in one period (the whole match by default); the first entry that
    carries a value wins. ``mode`` reads a "count (share%)" value (``_count_or_share``)."""
    groups = ((record.get("team_statistics") or {}).get(period) or {})
    if not isinstance(groups, dict):
        return None, None
    for items in groups.values():
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict) or item.get("key") != key or item.get("type") == "title":
                continue
            home, away = _count_or_share(item.get("home"), mode), _count_or_share(item.get("away"), mode)
            if home is not None or away is not None:
                return home, away
    return None, None


def _half_goals(record: dict[str, Any]) -> dict[str, tuple[Any, Any]]:
    """First- and second-half goals from the event list: the score at the half-time marker, and the score at the
    full-time marker minus it. Both null when a marker is missing (own goals count for the side credited)."""
    events = (record.get("additional_match_data") or {}).get("events")
    items = events.get("events") if isinstance(events, dict) else events
    score: tuple[int, int] = (0, 0)
    marks: dict[str, tuple[int, int]] = {}
    for event in items if isinstance(items, list) else []:
        if not isinstance(event, dict) or event.get("isPenaltyShootoutEvent"):
            continue
        if event.get("type") == "Goal":
            new = event.get("newScore")
            if isinstance(new, list) and len(new) == 2 and all(_number(v) is not None for v in new):
                score = (int(new[0]), int(new[1]))
        elif event.get("type") == "Half" and event.get("halfStrShort") in ("HT", "FT") and \
                event.get("halfStrShort") not in marks:
            marks[event["halfStrShort"]] = score
    if "HT" not in marks or "FT" not in marks:
        return {"goals_first_half": (None, None), "goals_second_half": (None, None)}
    first, full = marks["HT"], marks["FT"]
    return {"goals_first_half": first, "goals_second_half": (full[0] - first[0], full[1] - first[1])}


def _shotmap(record: dict[str, Any], home_id: Any, away_id: Any) -> dict[str, tuple[Any, Any]]:
    """Shot-map aggregates per side; all null when the record has no shot map. Own goals and shootout kicks are
    left out; a shot's xG counts only when it has one."""
    names = ("shotmap_shots", "shotmap_xg", "shotmap_box_flagged", "shotmap_inside_box", "shotmap_headers",
             "shotmap_headers_xg", "shotmap_fast_breaks", "shotmap_fast_breaks_xg", "shotmap_penalties")
    shots = (record.get("additional_match_data") or {}).get("shots")
    if not isinstance(shots, list) or not shots or home_id is None or away_id is None:
        return {name: (None, None) for name in names}
    totals = {str(home_id): dict.fromkeys(names, 0), str(away_id): dict.fromkeys(names, 0)}
    for shot in shots:
        if not isinstance(shot, dict) or shot.get("isOwnGoal") or shot.get("period") == "PenaltyShootout":
            continue
        side = totals.get(str(shot.get("teamId")))
        if side is None:
            continue
        xg = _number(shot.get("expectedGoals"))
        side["shotmap_shots"] += 1
        side["shotmap_xg"] += xg or 0
        if isinstance(shot.get("isFromInsideBox"), bool):
            side["shotmap_box_flagged"] += 1
            side["shotmap_inside_box"] += shot["isFromInsideBox"]
        if shot.get("shotType") == "Header":
            side["shotmap_headers"] += 1
            side["shotmap_headers_xg"] += xg or 0
        if shot.get("situation") == "FastBreak":
            side["shotmap_fast_breaks"] += 1
            side["shotmap_fast_breaks_xg"] += xg or 0
        if shot.get("situation") == "Penalty" and shot.get("period") in REGULATION_PERIODS:
            side["shotmap_penalties"] += 1  # penalty kicks taken in regulation time, scored or not
    out = {}
    for name in names:
        values = [totals[str(team)][name] for team in (home_id, away_id)]
        out[name] = tuple(round(v, 4) if name.endswith("_xg") else int(v) for v in values)
    return out


def _player_minutes(record: dict[str, Any]) -> dict[str, Any]:
    """Player ID -> minutes played, from the record's player statistics (absent when FotMob gives none)."""
    out: dict[str, Any] = {}
    for entry in record.get("player_statistics") or []:
        if isinstance(entry, dict) and entry.get("player_id") is not None:
            minutes = _number((entry.get("stats") or {}).get("Minutes played"))
            if minutes is not None:
                out[str(entry["player_id"])] = minutes
    return out


def _final_third(record: dict[str, Any], home_id: Any, away_id: Any) -> tuple[Any, Any]:
    """Passes into the final third summed per side over the players' statistics; null for a side none of whose
    players has the statistic."""
    sums: dict[str, Any] = {str(home_id): None, str(away_id): None}
    for entry in record.get("player_statistics") or []:
        if not isinstance(entry, dict) or str(entry.get("team_id")) not in sums:
            continue
        value = _count_or_share((entry.get("stats") or {}).get(FINAL_THIRD_PLAYER_STAT), "count")
        if value is not None:
            team = str(entry["team_id"])
            sums[team] = (sums[team] or 0) + value
    return sums[str(home_id)], sums[str(away_id)]


def _sub_minute(player: dict[str, Any], kind: str) -> Any:
    for event in player.get("substitution_events") or []:
        if isinstance(event, dict) and event.get("type") == kind:
            return _number(event.get("time"))
    return None


def _lineups(record: dict[str, Any]) -> dict[str, Any]:
    """The lineup block: per side the team figures and one row per listed player (``LINEUP_COLUMNS``)."""
    lineups = record.get("lineups_and_formations") or {}
    minutes = _player_minutes(record)
    out: dict[str, Any] = {"lineup_type": lineups.get("lineup_type")}
    for side in ("home", "away"):
        team = lineups.get(side) or {}
        rows = []
        for role, starter in (("starters", True), ("substitutes", False)):
            for player in team.get(role) or []:
                if not isinstance(player, dict) or player.get("player_id") is None:
                    continue
                pid = str(player["player_id"])
                rows.append([pid, starter, _number(player.get("position_id")), _number(player.get("age")),
                             _number(player.get("market_value")), minutes.get(pid),
                             _sub_minute(player, "subIn"), _sub_minute(player, "subOut")])
        out[side] = {
            "team_id": team.get("team_id"),
            "formation": team.get("formation"),
            "average_starter_age": _number(team.get("average_starter_age")),
            "total_starter_market_value": _number(team.get("total_starter_market_value")),
            "players": rows,
        }
    return out


def _venue(record: dict[str, Any]) -> dict[str, Any]:
    """Referee and stadium from the info box (the referee's own statistics are never read)."""
    box = (record.get("additional_match_data") or {}).get("info_box")
    box = box if isinstance(box, dict) else {}
    referee = box.get("Referee") if isinstance(box.get("Referee"), dict) else {}
    stadium = box.get("Stadium") if isinstance(box.get("Stadium"), dict) else {}
    referee_id = referee.get("id")
    return {
        "referee_name": referee.get("text") if isinstance(referee.get("text"), str) else None,
        "referee_id": str(referee_id) if referee_id not in (None, "") else None,
        "stadium_name": stadium.get("name"),
        "stadium_city": stadium.get("city"),
        "stadium_country": stadium.get("country"),
        "stadium_lat": _number(stadium.get("lat")),
        "stadium_long": _number(stadium.get("long")),
        "stadium_capacity": _number(stadium.get("capacity")),
        "stadium_surface": stadium.get("surface"),
    }


def _attendance(record: dict[str, Any]) -> Any:
    box = (record.get("additional_match_data") or {}).get("info_box")
    return _number(box.get("Attendance")) if isinstance(box, dict) else None


def _weather(record: dict[str, Any]) -> dict[str, Any] | None:
    """FotMob's weather block, allowlisted fields only; null when the page has none."""
    weather = (record.get("additional_match_data") or {}).get("weather")
    if not isinstance(weather, dict) or not weather:
        return None
    out = {}
    for key in WEATHER_KEYS:
        value = weather.get(WEATHER_SOURCE[key])
        out[key] = value if isinstance(value, str) else _number(value)
    return out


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


def _goal_distribution(chances: list[float]) -> list[float]:
    """P(0), P(1), ... goals when each chance is scored independently with its own probability."""
    dist = [1.0]
    for p in chances:
        new = [0.0] * (len(dist) + 1)
        for goals, mass in enumerate(dist):
            new[goals] += mass * (1 - p)
            new[goals + 1] += mass * p
        dist = new
    return dist


def _shot_xpts(record: dict[str, Any], home_id: Any, away_id: Any) -> tuple[Any, Any]:
    """(home, away) expected points from the shot map: every shot of regulation time (own goals left out) an
    independent chance at its xG, giving each side's goal distribution and from them P(win), P(draw), P(loss);
    expected points 3 P(win) + P(draw). None for both when the record has no shot map or any of those shots lacks an
    xG between 0 and 1 (a missing xG is never taken as zero)."""
    shots = (record.get("additional_match_data") or {}).get("shots")
    if not isinstance(shots, list) or not shots or home_id is None or away_id is None:
        return None, None
    chances: dict[str, list[float]] = {str(home_id): [], str(away_id): []}
    for shot in shots:
        if not isinstance(shot, dict) or shot.get("isOwnGoal") or shot.get("period") not in REGULATION_PERIODS:
            continue
        side = chances.get(str(shot.get("teamId")))
        if side is None:
            continue
        xg = _number(shot.get("expectedGoals"))
        if xg is None or not 0 <= xg <= 1:
            return None, None
        side.append(float(xg))
    home, away = _goal_distribution(chances[str(home_id)]), _goal_distribution(chances[str(away_id)])
    below = 0.0  # P(away goals < home goals so far)
    win = draw = 0.0
    for goals, mass in enumerate(home):
        draw += mass * (away[goals] if goals < len(away) else 0.0)
        win += mass * below
        below += away[goals] if goals < len(away) else 0.0
    loss = max(0.0, 1.0 - win - draw)
    return round(3 * win + draw, 4), round(3 * loss + draw, 4)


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
    halves = _half_goals(record)
    shotmap = _shotmap(record, home.get("team_id"), away.get("team_id"))
    post: dict[str, Any] = {}
    for name, key in STATISTICS:
        if name == "goals":
            values = (_number(home.get("score")), _number(away.get("score")))
        elif name == "penalty_goals":
            values = _penalty_goals(record, home.get("team_id"), away.get("team_id"))
        elif name == "xg" and (xg.get("home_xg") is not None or xg.get("away_xg") is not None):
            values = (_number(xg.get("home_xg")), _number(xg.get("away_xg")))
        elif name in halves:
            values = halves[name]
        elif name in shotmap:
            values = shotmap[name]
        elif name == "shotmap_xpts":
            values = _shot_xpts(record, home.get("team_id"), away.get("team_id"))
        elif name == "passes_final_third":
            values = _final_third(record, home.get("team_id"), away.get("team_id"))
        elif name in HALF_PERIODS:
            values = _statistic(record, key, period=HALF_PERIODS[name])
        else:
            mode = "share" if name in SHARE_STATISTICS else "count" if name in COUNT_STATISTICS else None
            values = _statistic(record, key, mode=mode) if key else (None, None)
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
        POST_MATCH: {**{k: post[k] for k in POST_MATCH_KEYS if k in post}, "attendance": _attendance(record)},
        LINEUPS: _lineups(record),
        VENUE: _venue(record),
        WEATHER: _weather(record),
        "source_collected_at_utc": (record.get("freshness") or {}).get("fetched_at_utc"),
    }
    check_line(line)
    return line


def _keys(value: Any) -> list[str]:
    """Every key at any depth of a line."""
    if isinstance(value, dict):
        return [k for key, item in value.items() for k in (str(key), *_keys(item))]
    if isinstance(value, list):
        return [k for item in value for k in _keys(item)]
    return []


def check_line(line: dict[str, Any]) -> None:
    """Refuse a line with a key outside the allowlist or any odds-like key, at any depth."""
    if tuple(line) != ALLOWED_KEYS or tuple(line[POST_MATCH]) != POST_MATCH_KEYS:
        raise ValueError("Export line keys differ from the allowlist")
    lineups, venue, weather = line[LINEUPS], line[VENUE], line[WEATHER]
    if (tuple(lineups) != ("lineup_type", "home", "away")
            or any(tuple(lineups[side]) != LINEUP_TEAM_KEYS for side in ("home", "away"))
            or any(len(row) != len(LINEUP_COLUMNS) for side in ("home", "away") for row in lineups[side]["players"])
            or tuple(venue) != VENUE_KEYS or (weather is not None and tuple(weather) != WEATHER_KEYS)):
        raise ValueError("Export line keys differ from the allowlist")
    for key in (*_keys(line), *LINEUP_COLUMNS):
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
