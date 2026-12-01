"""FotMob league identities and league-season fixture lists.

League identities come from the pipeline's league registry (``league_registry.py`` at the repository root, the
single source of truth): each league's ``fotmob_id``, ``fotmob_slug``, ``fotmob_name`` and season format, confirmed
on 1 Dec 2026 from FotMob's public league pages. Nothing here makes a request; the provider fetches the league page
and :func:`parse_league_season` reads its ``__NEXT_DATA__``.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

REGISTRY_FILE = Path(__file__).resolve().parents[2] / "league_registry.py"
BASE_URL = "https://www.fotmob.com"
_SEASON_RE = re.compile(r"^(\d{4})/(\d{4})$")
_ID_RE = re.compile(r"^\d{4,12}$")
# FotMob statuses for a match that was called off before it was played.
_POSTPONED = ("pp", "ppd", "postp", "postp.", "postponed", "postponed_short", "abandoned", "ab", "aban")


class LeagueSeasonError(ValueError):
    """The league page cannot give the requested league's fixture list for that season."""


class SeasonMismatchError(LeagueSeasonError):
    """FotMob served a different season than the one requested (another URL format may work)."""


@dataclass(frozen=True)
class FotMobLeague:
    key: str
    name: str
    fotmob_id: int
    slug: str
    fotmob_name: str
    season_format: str

    def fixtures_url(self) -> str:
        return f"{BASE_URL}/leagues/{self.fotmob_id}/fixtures/{self.slug}"


def _load_registry(path: Path):
    if not path.is_file():
        raise LeagueSeasonError(f"League registry not found at {path}; the collector reads league identities there")
    name = "_fotmob_collector_league_registry"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses resolve their module while the file runs
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(name, None)
    return module


def load_leagues(registry_file: str | Path | None = None) -> dict[str, FotMobLeague]:
    """Registry key -> FotMob identity, for every league with a confirmed FotMob page, in registry order."""
    module = _load_registry(Path(registry_file or REGISTRY_FILE))
    return {
        key: FotMobLeague(key, entry.name, entry.fotmob_id, entry.fotmob_slug, entry.fotmob_name,
                          entry.fotmob_season_format)
        for key, entry in module.fotmob_leagues().items()
    }


def match_url(fixture_id: Any) -> str:
    """The public page that serves exactly this match: ``/match/<id>`` (confirmed 1 Dec 2026, FotMob step 2b).

    The listing's ``/matches/<slug>/<code>#<id>`` form does not: the ``#<id>`` fragment never reaches the server,
    which serves the team pair's latest or next meeting instead.
    """
    fid = str(fixture_id or "").strip()
    if not _ID_RE.match(fid):
        raise ValueError(f"Not a FotMob match ID: {fixture_id!r}")
    return f"{BASE_URL}/match/{fid}"


@lru_cache(maxsize=4)
def _keys_by_fotmob_id(registry_file: str) -> dict[str, str]:
    return {str(league.fotmob_id): key for key, league in load_leagues(registry_file).items()}


def league_key_for(league_id: Any, parent_league_id: Any, registry_file: str | Path | None = None) -> str | None:
    """The league_registry key of a FotMob page, by number: its ``parentLeagueId``, or its ``leagueId`` without one.

    FotMob's names vary ("Super Lig" / "Süper Lig", "Champions League Grp. B", "Europa League Final Stage") and a
    season or stage has its own ``leagueId`` (Eredivisie 2026/2027 is 937276 under parent 57), so names are never
    used. Returns None when the number is not one of ours: the report lists it, nothing guesses.
    """
    number = parent_league_id if parent_league_id not in (None, "") else league_id
    if number in (None, ""):
        return None
    return _keys_by_fotmob_id(str(Path(registry_file or REGISTRY_FILE))).get(str(number).strip())


def get_league(key: str, registry_file: str | Path | None = None) -> FotMobLeague:
    leagues = load_leagues(registry_file)
    if key not in leagues:
        raise LeagueSeasonError(f"Unknown league {key!r}; choose from {', '.join(leagues)}")
    return leagues[key]


def parse_season(text: str) -> tuple[int, int]:
    """'2024/2025' -> (2024, 2025); anything else (or non-consecutive years) raises."""
    match = _SEASON_RE.match(str(text or "").strip())
    if not match or int(match.group(2)) != int(match.group(1)) + 1:
        raise LeagueSeasonError(f"Season must look like 2024/2025 (consecutive years), not {text!r}")
    return int(match.group(1)), int(match.group(2))


def season_window(season: str) -> tuple[datetime, datetime]:
    """Kickoffs a season can hold: 1 June of its first year up to (not including) 1 September of its second.

    Wide enough for seasons that finished late (2019/2020 ended in August 2020) and narrow enough to keep a match
    from two seasons away out; the page's own season label is checked first.
    """
    start, end = parse_season(season)
    return datetime(start, 6, 1, tzinfo=timezone.utc), datetime(end, 9, 1, tzinfo=timezone.utc)


def season_url_values(season: str) -> list[str]:
    """Values tried for the page's ``?season=`` parameter, in order; the served season is always checked."""
    start, end = parse_season(season)
    return [f"{start}-{end}", f"{start}/{end}"]


def _parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _raw_matches(page_props: dict[str, Any]) -> list[dict[str, Any]] | None:
    """Every match entry on the page: the fixture list, then knockout matches (UEFA competitions)."""
    fixtures = page_props.get("fixtures")
    all_matches = _dict(fixtures).get("allMatches")
    if not isinstance(all_matches, list):
        return None
    found = [m for m in all_matches if isinstance(m, dict)]
    for round_ in _list(_dict(page_props.get("playoff")).get("rounds")):
        for matchup in _list(_dict(round_).get("matchups")):
            found.extend(m for m in _list(_dict(matchup).get("matches")) if isinstance(m, dict))
    return found


def _status(match: dict[str, Any]) -> dict[str, Any]:
    status = _dict(match.get("status"))
    reason = _dict(status.get("reason"))
    short = reason.get("short") if isinstance(reason.get("short"), str) else None
    labels = " ".join(str(reason.get(k) or "") for k in ("short", "shortKey", "long", "longKey")).lower()
    finished = status.get("finished") if status.get("finished") is not None else match.get("finished")
    cancelled = bool(status.get("cancelled") if status.get("cancelled") is not None else match.get("cancelled"))
    postponed = any(word in labels.split() for word in _POSTPONED) or "postpon" in labels
    kickoff = status.get("utcTime") or match.get("utcTime") or match.get("time")
    return {
        "status": short,
        "finished": finished is True and not postponed and not cancelled,
        "cancelled": cancelled,
        "postponed": postponed,
        "awarded": bool(status.get("awarded")),
        "kickoff": kickoff if isinstance(kickoff, str) else None,
    }


def parse_league_season(next_data: Any, league: FotMobLeague, season: str, source_url: str | None = None) -> dict[str, Any]:
    """The requested league's matches in the requested season from a league page's ``__NEXT_DATA__``.

    Raises :class:`LeagueSeasonError` when the page is malformed, belongs to another league or FotMob has no such
    season, and :class:`SeasonMismatchError` when it served a different season. Matches of another competition,
    another season (kickoff outside :func:`season_window`), without an ID or without a kickoff are left out and
    counted in ``excluded``.
    """
    parse_season(season)
    page_props = _dict(_dict(_dict(next_data).get("props")).get("pageProps"))
    details = _dict(page_props.get("details"))
    if not page_props or not details:
        raise LeagueSeasonError(f"League page for {league.key} has no pageProps.details (malformed page)")
    try:
        page_id = int(details.get("id"))
    except (TypeError, ValueError):
        raise LeagueSeasonError(f"League page for {league.key} has no league id (malformed page)") from None
    if page_id != league.fotmob_id:
        raise LeagueSeasonError(f"League page shows FotMob league {page_id}, not {league.key} ({league.fotmob_id})")
    available = [s for s in _list(page_props.get("allAvailableSeasons")) if isinstance(s, str)]
    if available and season not in available:
        raise LeagueSeasonError(
            f"FotMob has no {season} season for {league.key}; available: {', '.join(available[:15])}"
        )
    served = details.get("selectedSeason")
    if served != season:
        raise SeasonMismatchError(f"FotMob served season {served!r} for {league.key}, not {season}")
    raw = _raw_matches(page_props)
    if raw is None:
        raise LeagueSeasonError(f"League page for {league.key} {season} has no fixture list (fixtures.allMatches)")

    window_start, window_end = season_window(season)
    matches: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    seen: set[str] = set()
    for match in raw:
        fid = str(match.get("id") or match.get("matchId") or "").strip()
        if not _ID_RE.match(fid):
            excluded.append({"fixture_id": fid, "reason": "no_match_id"})
            continue
        if fid in seen:
            continue
        other_ids = {str(match[k]) for k in ("leagueId", "parentLeagueId") if match.get(k) is not None}
        if other_ids and str(league.fotmob_id) not in other_ids:
            excluded.append({"fixture_id": fid, "reason": "other_competition"})
            continue
        state = _status(match)
        kickoff = _parse_utc(state["kickoff"])
        if kickoff is None:
            excluded.append({"fixture_id": fid, "reason": "no_kickoff"})
            continue
        if not window_start <= kickoff < window_end:
            excluded.append({"fixture_id": fid, "reason": "other_season"})
            continue
        seen.add(fid)
        home, away = _dict(match.get("home")), _dict(match.get("away"))
        matches.append(
            {
                "fixture_id": fid,
                # Never the listing's pageUrl: its "#<id>" is not sent, so it serves another meeting of the pair.
                "url": match_url(fid),
                "kickoff_utc": kickoff.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "status": state["status"],
                "finished": state["finished"],
                "cancelled": state["cancelled"],
                "postponed": state["postponed"],
                "awarded": state["awarded"],
                "home_team": home.get("name"),
                "away_team": away.get("name"),
                "round": match.get("round") if match.get("round") is not None else match.get("roundName"),
            }
        )
    matches.sort(key=lambda m: (m["kickoff_utc"], m["fixture_id"]))
    return {
        "league_key": league.key,
        "fotmob_league_id": league.fotmob_id,
        "league_name": details.get("name") or league.fotmob_name,
        "season": season,
        "source_url": source_url,
        "available_seasons": available,
        "matches": matches,
        "excluded": excluded,
    }


def spread_sample(matches: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    """Up to ``count`` finished matches spread evenly across the season (earliest to latest kickoff)."""
    finished = sorted((m for m in matches if m.get("finished")), key=lambda m: (m["kickoff_utc"], m["fixture_id"]))
    if count <= 0 or not finished:
        return []
    if count >= len(finished):
        return finished
    picks = sorted({min(len(finished) - 1, int((i + 0.5) * len(finished) / count)) for i in range(count)})
    return [finished[i] for i in picks]
