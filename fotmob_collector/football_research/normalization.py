"""Data normalization, validation, missing-field tracking, and provenance."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from .models import ExtractedMatchPayload, NormalizedFixtureRecord, utc_now_iso
from .timing import field_timing

# 1.1.0 (FotMob step 4, 1 Dec 2026): every record carries field_timing.
# 1.2.0 (plan Phase 10 step 1, 7 Dec 2026): lineup players carry market value, age, position ID, primary team ID and
# substitution events; each lineup team its FotMob ID, average starter age and total starter market value.
SCHEMA_VERSION = "1.2.0"

# Tracked research fields used for per-field coverage calculation.
TRACKED_RESEARCH_FIELDS: tuple[str, ...] = (
    "match_id",
    "league_name",
    "season",
    "kickoff_utc",
    "home_team",
    "away_team",
    "match_status",
    "team_form",
    "recent_results",
    "goals_scored_conceded",
    "xg_match",
    "xga_match",
    "team_statistics",
    "injuries_availability",
    "suspensions",
    "team_news",
    "lineups_formations",
    "player_statistics",
    "head_to_head",
    "weather_or_venue",
)


def compute_raw_sha256(raw_payload: dict[str, Any]) -> str:
    """Compute stable SHA-256 hex digest of a raw JSON payload."""
    canonical = json.dumps(raw_payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _is_valid_iso_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def evaluate_field_presence(record: dict[str, Any]) -> dict[str, bool]:
    """Evaluate boolean availability for every tracked research field."""
    ident = record.get("match_identity") or {}
    league = record.get("league_season") or {}
    ks = record.get("kickoff_and_status") or {}
    teams = record.get("teams") or {}
    home = teams.get("home") or {}
    away = teams.get("away") or {}
    xg = record.get("xg") or {}
    lineups = record.get("lineups_and_formations") or {}
    h2h = record.get("head_to_head") or {}
    add = record.get("additional_match_data") or {}

    has_goals = (
        (home.get("score") is not None and away.get("score") is not None)
        or home.get("goals_scored_recent") is not None
        or away.get("goals_scored_recent") is not None
    )
    has_form = bool(home.get("form") or away.get("form"))
    has_recent = bool(home.get("recent_results") or away.get("recent_results"))
    has_lineups = bool(
        (lineups.get("home") or {}).get("starters")
        or (lineups.get("away") or {}).get("starters")
        or (lineups.get("home") or {}).get("formation")
        or (lineups.get("away") or {}).get("formation")
    )
    checked = add.get("availability_checked") if isinstance(add.get("availability_checked"), dict) else {}
    # A team's lineup block without an "unavailable" list means FotMob reports no absences for it: a known zero.
    availability_checked = bool(checked) and all(checked.get(side) for side in ("home", "away"))
    has_weather_venue = bool(
        add.get("weather")
        or ((add.get("info_box") or {}).get("Stadium") if isinstance(add.get("info_box"), dict) else None)
    )

    return {
        "match_id": bool(ident.get("match_id")),
        "league_name": bool(league.get("league_name")),
        "season": bool(league.get("season")),
        "kickoff_utc": bool(ks.get("kickoff_utc")),
        "home_team": bool(home.get("name")),
        "away_team": bool(away.get("name")),
        "match_status": bool(
            ks.get("status_text")
            or ks.get("started") is not None
            or ks.get("finished") is not None
        ),
        "team_form": has_form,
        "recent_results": has_recent,
        "goals_scored_conceded": has_goals,
        "xg_match": xg.get("home_xg") is not None or xg.get("away_xg") is not None,
        "xga_match": xg.get("home_xga") is not None or xg.get("away_xga") is not None,
        "team_statistics": bool(record.get("team_statistics")),
        "injuries_availability": bool(record.get("injuries_and_availability")) or availability_checked,
        "suspensions": bool(record.get("suspensions")) or availability_checked,
        "team_news": bool(record.get("team_news")),
        "lineups_formations": has_lineups,
        "player_statistics": bool(record.get("player_statistics")),
        "head_to_head": bool(h2h.get("summary") or h2h.get("matches")),
        "weather_or_venue": has_weather_venue,
    }


# Fields that only exist once a match has been played; they do not apply to a fixture before kickoff.
POST_MATCH_ONLY_FIELDS: tuple[str, ...] = (
    "xg_match",
    "xga_match",
    "team_statistics",
    "player_statistics",
)


def record_phase(record: dict[str, Any]) -> str:
    """"post_match" once FotMob marks the match finished, otherwise "pre_match"."""
    status = record.get("kickoff_and_status") or {}
    return "post_match" if status.get("finished") is True else "pre_match"


def required_fields(record: dict[str, Any], requirements: dict[str, Any]) -> list[str]:
    phase = (requirements.get("phases") or {}).get(record_phase(record)) or {}
    return [f for f in phase.get("required", []) if f in TRACKED_RESEARCH_FIELDS]


def applicable_fields(record: dict[str, Any], requirements: dict[str, Any]) -> list[str]:
    phase = (requirements.get("phases") or {}).get(record_phase(record)) or {}
    excluded = set(phase.get("not_applicable", []))
    return [f for f in TRACKED_RESEARCH_FIELDS if f not in excluded]


def unmet_requirements(record: dict[str, Any] | None, requirements: dict[str, Any]) -> list[str]:
    """Required fields (for the record's phase) that the record does not have."""
    if not record:
        return []
    if record.get("collection_status") == "failed":
        return ["collection_failed"]
    presence = evaluate_field_presence(record)
    return [f for f in required_fields(record, requirements) if not presence.get(f, False)]


def is_record_stale(collected_at_utc: str, stale_after_hours: float, now: datetime | None = None) -> bool:
    """Return True if collected_at_utc is older than stale_after_hours."""
    if not _is_valid_iso_timestamp(collected_at_utc):
        return True
    current = now or datetime.now(timezone.utc)
    ts = datetime.fromisoformat(collected_at_utc.replace("Z", "+00:00"))
    age_hours = (current - ts).total_seconds() / 3600.0
    return age_hours >= stale_after_hours


class DataNormalizer:
    """Normalizes extracted payloads into canonical research records and validates them."""

    def __init__(self, stale_after_hours: float = 12.0) -> None:
        self.stale_after_hours = stale_after_hours

    def normalize(
        self,
        extracted: ExtractedMatchPayload,
        raw_path: str | None = None,
        existing_collected_at_utc: str | None = None,
    ) -> NormalizedFixtureRecord:
        """Convert ExtractedMatchPayload into a validated NormalizedFixtureRecord."""
        ef = extracted.extracted_fields
        now_iso = utc_now_iso()
        collected_at = existing_collected_at_utc or extracted.fetched_at_utc or now_iso
        raw_sha256 = compute_raw_sha256(extracted.raw_payload)

        draft = {
            "match_identity": ef.get("match_identity") or {"match_id": extracted.fixture_id},
            "league_season": ef.get("league_season") or {},
            "kickoff_and_status": ef.get("kickoff_and_status") or {},
            "teams": ef.get("teams") or {"home": {}, "away": {}},
            "xg": ef.get("xg") or {},
            "team_statistics": ef.get("team_statistics") or {},
            "injuries_and_availability": ef.get("injuries_and_availability") or [],
            "suspensions": ef.get("suspensions") or [],
            "team_news": ef.get("team_news") or [],
            "lineups_and_formations": ef.get("lineups_and_formations") or {},
            "player_statistics": ef.get("player_statistics") or [],
            "head_to_head": ef.get("head_to_head") or {},
            "additional_match_data": ef.get("additional_match_data") or {},
        }

        presence = evaluate_field_presence(draft)
        missing_fields = [k for k in TRACKED_RESEARCH_FIELDS if not presence.get(k, False)]
        validation_issues = self._validate(draft)

        core_ok = all(
            presence.get(k, False)
            for k in ("match_id", "home_team", "away_team", "kickoff_utc")
        )
        present_count = sum(1 for v in presence.values() if v)
        coverage_ratio = present_count / len(TRACKED_RESEARCH_FIELDS)

        if not (presence.get("match_id") and (presence.get("home_team") or presence.get("away_team"))):
            status = "failed"
        elif core_ok and not extracted.warnings and not validation_issues and coverage_ratio >= 0.70:
            status = "complete"
        else:
            status = "partial"

        return NormalizedFixtureRecord(
            schema_version=SCHEMA_VERSION,
            provider=extracted.provider,
            fixture_id=extracted.fixture_id,
            collection_status=status,
            collected_at_utc=collected_at,
            updated_at_utc=now_iso,
            freshness={
                "fetched_at_utc": extracted.fetched_at_utc,
                "stale_after_hours": self.stale_after_hours,
                "is_stale": is_record_stale(extracted.fetched_at_utc, self.stale_after_hours),
            },
            source={
                "provider": extracted.provider,
                "url": extracted.source_url,
                "access_method": extracted.access_method,
                "http_status": extracted.http_status,
                "raw_content_type": extracted.raw_content_type,
                "raw_file": raw_path,
                "raw_sha256": raw_sha256,
            },
            match_identity=draft["match_identity"],
            league_season=draft["league_season"],
            kickoff_and_status=draft["kickoff_and_status"],
            teams=draft["teams"],
            xg=draft["xg"],
            team_statistics=draft["team_statistics"],
            injuries_and_availability=draft["injuries_and_availability"],
            suspensions=draft["suspensions"],
            team_news=draft["team_news"],
            lineups_and_formations=draft["lineups_and_formations"],
            player_statistics=draft["player_statistics"],
            head_to_head=draft["head_to_head"],
            additional_match_data=draft["additional_match_data"],
            missing_fields=missing_fields,
            field_provenance=extracted.field_provenance,
            validation_issues=validation_issues,
            errors=list(extracted.warnings),
            field_timing=field_timing(extracted.fetched_at_utc, draft["kickoff_and_status"]),
        )

    def build_failed_record(
        self,
        provider: str,
        fixture_id: str,
        source_url: str | None,
        error_message: str,
    ) -> NormalizedFixtureRecord:
        """Create an explicit failed record when retrieval or parsing fails."""
        now_iso = utc_now_iso()
        return NormalizedFixtureRecord(
            schema_version=SCHEMA_VERSION,
            provider=provider,
            fixture_id=fixture_id,
            collection_status="failed",
            collected_at_utc=now_iso,
            updated_at_utc=now_iso,
            freshness={
                "fetched_at_utc": now_iso,
                "stale_after_hours": self.stale_after_hours,
                "is_stale": True,
            },
            source={
                "provider": provider,
                "url": source_url,
                "access_method": "failed_attempt",
                "http_status": None,
                "raw_content_type": None,
                "raw_file": None,
                "raw_sha256": None,
            },
            match_identity={"match_id": fixture_id},
            league_season={},
            kickoff_and_status={},
            teams={"home": {}, "away": {}},
            xg={},
            team_statistics={},
            injuries_and_availability=[],
            suspensions=[],
            team_news=[],
            lineups_and_formations={},
            player_statistics=[],
            head_to_head={},
            additional_match_data={},
            missing_fields=list(TRACKED_RESEARCH_FIELDS),
            field_provenance={},
            validation_issues=[],
            errors=[error_message],
            field_timing=field_timing(now_iso, {}),
        )

    def _validate(self, draft: dict[str, Any]) -> list[str]:
        issues: list[str] = []
        teams = draft.get("teams") or {}
        home = teams.get("home") or {}
        away = teams.get("away") or {}

        if home.get("team_id") and away.get("team_id") and home["team_id"] == away["team_id"]:
            issues.append("home and away team_id are identical.")

        for side_name, side in (("home", home), ("away", away)):
            score = side.get("score")
            if score is not None and score < 0:
                issues.append(f"{side_name} score is negative ({score}).")
            xg_val = side.get("xg")
            if xg_val is not None and xg_val < 0:
                issues.append(f"{side_name} xG is negative ({xg_val}).")

        kickoff = (draft.get("kickoff_and_status") or {}).get("kickoff_utc")
        if kickoff is not None and not _is_valid_iso_timestamp(kickoff):
            issues.append(f"kickoff_utc is not valid ISO-8601: {kickoff!r}")
        return issues
