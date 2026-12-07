"""Look-ahead priority: collect the fixtures that kick off within the next N hours first.

The look-ahead list is any CSV with ``kickoff_utc``, ``home_team`` and ``away_team`` columns (the forecast
pipeline's ``football_output_v2/raw/all_leagues_predictions.csv`` in the FotMob workflows). A FotMob reference is
in the look-ahead when the collector's index already knows its kickoff falls in the window, or when its match-URL
slug (``home-vs-away``) names the two teams of a look-ahead fixture. Matching is by normalised team names only;
nothing here makes a request.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Iterable

DEFAULT_LOOKAHEAD_HOURS = 48.0  # FotMob automated (3 Dec 2026): the forecast run refreshes 48 hours ahead
# Kickoffs within this many hours of a look-ahead kickoff count as the same fixture.
KICKOFF_TOLERANCE_HOURS = 3.0
_NOISE = {
    "fc", "cf", "afc", "sc", "ac", "as", "ss", "ssc", "us", "fk", "sk", "bk", "club", "de", "the", "cd", "rc",
    "sv", "vfb", "vfl", "tsg", "1", "calcio", "sporting", "clube", "futebol", "sad",
}
IN_WINDOW, UNKNOWN, OUT_OF_WINDOW = 0, 1, 2


@dataclass(frozen=True)
class LookaheadFixture:
    league: str | None
    kickoff_utc: datetime
    home_team: str
    away_team: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "league": self.league,
            "kickoff_utc": self.kickoff_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "home_team": self.home_team,
            "away_team": self.away_team,
        }


def parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def team_key(name: Any) -> str:
    """Lower-case, accent-free team name without club-type noise words."""
    text = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode("ascii").lower()
    tokens = [token for token in re.split(r"[^a-z0-9]+", text) if token and token not in _NOISE]
    return " ".join(tokens)


def same_team(a: Any, b: Any) -> bool:
    ka, kb = team_key(a), team_key(b)
    if not ka or not kb:
        return False
    if ka == kb or ka in kb or kb in ka:
        return True
    return SequenceMatcher(None, ka, kb).ratio() >= 0.8


def slug_teams(slug: str | None) -> tuple[str, str] | None:
    """Split a FotMob match slug ``home-team-vs-away-team`` into two team names."""
    if not slug or "-vs-" not in slug:
        return None
    home, away = slug.split("-vs-", 1)
    return home.replace("-", " "), away.replace("-", " ")


# The forecast file carries long JSON columns (team_research_json passed csv's default limit of 131,072 characters
# per field in the 6 Dec 2026 file, so reading it raised and every look-ahead refresh stopped before its first
# request). Only the identity columns are read here; the limit is raised for this process.
FIELD_SIZE_LIMIT = 2**31 - 1  # the largest a C long holds on every platform


def load_lookahead(
    path: str | Path | None,
    now: datetime | None = None,
    hours: float = DEFAULT_LOOKAHEAD_HOURS,
) -> list[LookaheadFixture]:
    """Fixtures in the CSV kicking off after ``now`` and within ``hours``; missing file -> empty list."""
    if path is None:
        return []
    source = Path(path)
    if not source.is_file():
        return []
    now = now or datetime.now(timezone.utc)
    end = now + timedelta(hours=hours)
    fixtures: list[LookaheadFixture] = []
    seen: set[tuple[str, str, str]] = set()
    csv.field_size_limit(max(csv.field_size_limit(), FIELD_SIZE_LIMIT))
    with source.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            kickoff = parse_utc(row.get("kickoff_utc"))
            home, away = (row.get("home_team") or "").strip(), (row.get("away_team") or "").strip()
            if kickoff is None or not home or not away or not now < kickoff <= end:
                continue
            key = (team_key(home), team_key(away), kickoff.isoformat())
            if key in seen:
                continue
            seen.add(key)
            fixtures.append(LookaheadFixture((row.get("league") or "").strip() or None, kickoff, home, away))
    return sorted(fixtures, key=lambda fixture: fixture.kickoff_utc)


def match_fixture(
    home: Any,
    away: Any,
    lookahead: Iterable[LookaheadFixture],
    kickoff: datetime | None = None,
) -> LookaheadFixture | None:
    """The look-ahead fixture with these two teams (and, if given, a kickoff within the tolerance)."""
    for fixture in lookahead:
        if not (same_team(home, fixture.home_team) and same_team(away, fixture.away_team)):
            continue
        if kickoff is not None and abs((kickoff - fixture.kickoff_utc).total_seconds()) > KICKOFF_TOLERANCE_HOURS * 3600:
            continue
        return fixture
    return None


def in_window(kickoff: datetime | None, now: datetime, hours: float) -> bool:
    return kickoff is not None and now < kickoff <= now + timedelta(hours=hours)


def priority(
    slug: str | None,
    index_entry: dict[str, Any] | None,
    lookahead: list[LookaheadFixture],
    now: datetime,
    hours: float = DEFAULT_LOOKAHEAD_HOURS,
) -> int:
    """IN_WINDOW, UNKNOWN or OUT_OF_WINDOW for one FotMob reference (lower is collected first)."""
    kickoff = parse_utc((index_entry or {}).get("kickoff_utc"))
    if kickoff is not None:
        return IN_WINDOW if in_window(kickoff, now, hours) else OUT_OF_WINDOW
    teams = slug_teams(slug)
    if teams and match_fixture(teams[0], teams[1], lookahead) is not None:
        return IN_WINDOW
    return UNKNOWN
