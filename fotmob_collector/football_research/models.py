"""Provider-independent data models for football research collection."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format with Z suffix."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass
class FixtureCandidate:
    """Fixture reference discovered prior to detail retrieval."""

    provider: str
    fixture_id: str
    url: str | None = None
    slug: str | None = None
    match_name: str | None = None
    league_id: str | None = None
    league_name: str | None = None
    season: str | None = None
    kickoff_utc: str | None = None
    home_team: str | None = None
    away_team: str | None = None
    status: str | None = None
    source_endpoint: str | None = None
    discovered_at_utc: str = field(default_factory=utc_now_iso)
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class TeamSummary:
    """Normalized team details for a fixture."""

    team_id: str | None = None
    name: str | None = None
    short_name: str | None = None
    score: int | None = None
    red_cards: int | None = None
    formation: str | None = None
    coach: str | None = None
    xg: float | None = None
    xga: float | None = None
    form: list[str] = field(default_factory=list)
    recent_results: list[dict[str, Any]] = field(default_factory=list)
    goals_scored_recent: int | None = None
    goals_conceded_recent: int | None = None


@dataclass
class UnavailablePlayer:
    """Injury, suspension, or other unavailability entry."""

    player_id: str | None = None
    name: str | None = None
    team_side: str | None = None  # "home" | "away" | None
    team_name: str | None = None
    category: str | None = None  # "injury" | "suspension" | "unavailable" | "doubtful"
    reason: str | None = None
    expected_return: str | None = None


@dataclass
class LineupPlayer:
    """Player lineup entry."""

    player_id: str | None = None
    name: str | None = None
    team_side: str | None = None
    role: str | None = None  # "starter" | "substitute"
    position: str | None = None
    shirt_number: int | str | None = None
    rating: float | None = None
    captain: bool | None = None


@dataclass
class PlayerStatRecord:
    """Per-player match statistics entry."""

    player_id: str
    name: str | None = None
    team_id: str | None = None
    team_side: str | None = None
    stats: dict[str, Any] = field(default_factory=dict)


@dataclass
class FieldProvenance:
    """Tracks where a normalized field came from and whether it was derived."""

    field_name: str
    source_path: str | None = None
    derived: bool = False
    note: str | None = None


@dataclass
class ExtractedMatchPayload:
    """Intermediate provider-extracted match research data before normalization."""

    provider: str
    fixture_id: str
    source_url: str | None
    access_method: str
    fetched_at_utc: str
    raw_content_type: str
    raw_payload: dict[str, Any]
    extracted_fields: dict[str, Any]
    field_provenance: dict[str, dict[str, Any]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    http_status: int | None = None
    # The match ID the page itself carries (FotMob general.matchId); None when it carries none. A fetch is accepted
    # only when it equals the ID requested (FotMob step 2b).
    served_match_id: str | None = None


@dataclass
class NormalizedFixtureRecord:
    """Canonical provider-independent research record for one fixture."""

    schema_version: str
    provider: str
    fixture_id: str
    collection_status: str  # "complete" | "partial" | "failed"
    collected_at_utc: str
    updated_at_utc: str
    freshness: dict[str, Any]
    source: dict[str, Any]
    match_identity: dict[str, Any]
    league_season: dict[str, Any]
    kickoff_and_status: dict[str, Any]
    teams: dict[str, Any]  # {"home": ..., "away": ...}
    xg: dict[str, Any]
    team_statistics: dict[str, Any]
    injuries_and_availability: list[dict[str, Any]]
    suspensions: list[dict[str, Any]]
    team_news: list[dict[str, Any]]
    lineups_and_formations: dict[str, Any]
    player_statistics: list[dict[str, Any]]
    head_to_head: dict[str, Any]
    additional_match_data: dict[str, Any]
    missing_fields: list[str]
    field_provenance: dict[str, dict[str, Any]]
    validation_issues: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    # Each field's phase relative to kickoff (timing.field_timing; FotMob step 4): post-match fields "post_match",
    # absences and lineups "pre_match" only when the page was captured before kickoff.
    field_timing: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
