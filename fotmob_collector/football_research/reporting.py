"""Data coverage and quality reporting module."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from . import lookahead as la
from .models import utc_now_iso
from .normalization import (
    TRACKED_RESEARCH_FIELDS,
    applicable_fields,
    evaluate_field_presence,
    is_record_stale,
    record_phase,
    required_fields,
    unmet_requirements,
)

REQUIREMENTS_PATH = Path(__file__).with_name("coverage_requirements.json")
PHASES = ("pre_match", "post_match")
NO_FIXTURES = "NO FIXTURES STORED"
# Key Feature Availability rows: report key -> (label, tracked field).
KEY_FEATURES: dict[str, tuple[str, str]] = {
    "xg_availability": ("xG availability", "xg_match"),
    "injury_availability": ("Injury availability", "injuries_availability"),
    "suspension_availability": ("Suspension availability", "suspensions"),
    "team_news_availability": ("Team news availability", "team_news"),
    "form_availability": ("Form availability", "team_form"),
    "statistics_availability": ("Team statistics availability", "team_statistics"),
    "player_statistics_availability": ("Player statistics availability", "player_statistics"),
}


DEFAULT_PROFILE = "current"
# Coverage scopes (Paul, 1 Dec 2026): upcoming and recent matches are judged by "current", every other stored match
# (history) by "backfill". The scope names are the profile names that judge them.
CURRENT_SCOPE = "current"
HISTORY_SCOPE = "backfill"
SCOPES = (CURRENT_SCOPE, HISTORY_SCOPE)
SCOPE_LABELS = {CURRENT_SCOPE: "current (upcoming and recent)", HISTORY_SCOPE: "backfill (history)"}
NO_MATCHES = "NO MATCHES"
INFORMATION_LISTED = 25  # history matches missing a current-only field listed in the report (all are counted)


def profile_names(path: str | Path | None = None) -> list[str]:
    """The named coverage profiles in ``coverage_requirements.json``."""
    data = json.loads(Path(path or REQUIREMENTS_PATH).read_text(encoding="utf-8"))
    return list((data.get("profiles") or {DEFAULT_PROFILE: data}).keys())


def load_requirements(path: str | Path | None = None, profile: str | None = None) -> dict[str, Any]:
    """One coverage profile (``current`` unless named) from ``coverage_requirements.json`` beside this module.

    Returns ``{"profile", "description", "minimum_coverage_percent", "phases"}``; a file without profiles is a single
    ``current`` profile. An unknown profile raises ``ValueError``.
    """
    data = json.loads(Path(path or REQUIREMENTS_PATH).read_text(encoding="utf-8"))
    profiles = data.get("profiles") or {DEFAULT_PROFILE: data}
    name = profile or data.get("default_profile") or DEFAULT_PROFILE
    if name not in profiles:
        raise ValueError(f"Unknown coverage profile {name!r}; choose from {', '.join(profiles)}")
    chosen = profiles[name]
    return {
        "profile": name,
        "description": chosen.get("description") or data.get("description"),
        "minimum_coverage_percent": float(
            chosen.get("minimum_coverage_percent", data.get("minimum_coverage_percent", 100.0))
        ),
        "phases": chosen.get("phases") or {},
    }


def load_scope(path: str | Path | None = None) -> dict[str, float]:
    """The "current" window from ``coverage_requirements.json``: ``{"upcoming_hours", "recent_days"}``."""
    data = json.loads(Path(path or REQUIREMENTS_PATH).read_text(encoding="utf-8"))
    scope = data.get("scope") or {}
    window = {
        "upcoming_hours": float(scope.get("current_upcoming_hours", 48)),
        "recent_days": float(scope.get("current_recent_days", 7)),
    }
    if any(value <= 0 for value in window.values()):
        raise ValueError(f"The coverage scope's window must be positive; got {window}")
    return window


def coverage_scope(record: dict[str, Any], now: datetime, window: dict[str, float]) -> str:
    """CURRENT_SCOPE for a match kicking off within the next ``upcoming_hours`` or kicked off within the last
    ``recent_days`` (both edges inside), else HISTORY_SCOPE.

    FotMob's page carries no full-time timestamp, so a finished match's kickoff stands in for when it finished. A
    record without a kickoff (a failed fetch, say) is placed by when it was fetched; with neither it stays current,
    since nothing shows it is history.
    """
    recent = timedelta(days=window["recent_days"])
    kickoff = la.parse_utc((record.get("kickoff_and_status") or {}).get("kickoff_utc"))
    if kickoff is None:
        fetched = la.parse_utc(
            (record.get("freshness") or {}).get("fetched_at_utc")
            or record.get("updated_at_utc")
            or record.get("collected_at_utc")
        )
        return CURRENT_SCOPE if fetched is None or fetched >= now - recent else HISTORY_SCOPE
    upcoming = timedelta(hours=window["upcoming_hours"])
    return CURRENT_SCOPE if now - recent <= kickoff <= now + upcoming else HISTORY_SCOPE


def _match_name(rec: dict[str, Any]) -> str:
    teams = rec.get("teams") or {}
    return (rec.get("match_identity") or {}).get("match_name") or (
        f"{(teams.get('home') or {}).get('name') or 'Home'} vs {(teams.get('away') or {}).get('name') or 'Away'}"
    )


class CoverageReporter:
    """Builds JSON and Markdown data coverage & quality reports from stored records.

    Each stored match is judged by the profile of its scope (``coverage_scope``): "current" for upcoming and recent
    matches, "backfill" for history. ``profile`` (or ``requirements["profile"]``) names the scope whose verdict is the
    report's own, the one ``report --check`` fails on.
    """

    def __init__(
        self,
        stale_after_hours: float = 12.0,
        requirements: dict[str, Any] | None = None,
        profile: str | None = None,
        requirements_path: str | Path | None = None,
    ) -> None:
        self.stale_after_hours = stale_after_hours
        self.requirements = requirements or load_requirements(requirements_path, profile=profile)
        self.profile = self.requirements.get("profile") or DEFAULT_PROFILE
        if self.profile not in SCOPES:
            raise ValueError(f"Coverage profile {self.profile!r} judges no scope; choose from {', '.join(SCOPES)}")
        self.scope_requirements = {
            name: self.requirements if name == self.profile else load_requirements(requirements_path, profile=name)
            for name in SCOPES
        }
        self.window = load_scope(requirements_path)

    def build_report(
        self,
        records: list[dict[str, Any]],
        run_errors: list[dict[str, Any]] | None = None,
        limitations: list[str] | None = None,
        attempted_override: int | None = None,
        lookahead: list[la.LookaheadFixture] | None = None,
        lookahead_hours: float = la.DEFAULT_LOOKAHEAD_HOURS,
        now: datetime | None = None,
        served_other_match: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Compute aggregate coverage, availability, freshness, failure metrics and the requirement verdict.

        ``served_other_match`` are the index's notes of requests that served another match (listed, never counted).
        """
        now = now or datetime.now(timezone.utc)
        requirements = self.requirements
        minimum = float(requirements.get("minimum_coverage_percent", 100.0))
        run_errors = run_errors or []
        attempted = attempted_override if attempted_override is not None else len(records)

        complete_count = sum(1 for r in records if r.get("collection_status") == "complete")
        partial_count = sum(1 for r in records if r.get("collection_status") == "partial")
        failed_record_count = sum(1 for r in records if r.get("collection_status") == "failed")
        extra_failed = max(0, attempted - len(records))
        total_failures = failed_record_count + extra_failed

        field_counts: dict[str, int] = {f: 0 for f in TRACKED_RESEARCH_FIELDS}
        applicable_counts: dict[str, int] = {f: 0 for f in TRACKED_RESEARCH_FIELDS}
        # Per scope and phase: records in it, and how many have each field.
        phase_records: dict[str, int] = {phase: 0 for phase in PHASES}
        scope_records: dict[str, dict[str, int]] = {s: {phase: 0 for phase in PHASES} for s in SCOPES}
        scope_present: dict[str, dict[str, dict[str, int]]] = {
            s: {phase: {f: 0 for f in TRACKED_RESEARCH_FIELDS} for phase in PHASES} for s in SCOPES
        }
        scope_missing: dict[str, list[dict[str, Any]]] = {s: [] for s in SCOPES}
        information: list[dict[str, Any]] = []
        information_by_field: dict[str, int] = {}
        current_requirements = self.scope_requirements[CURRENT_SCOPE]
        fresh_count = 0
        stale_count = 0
        timestamps: list[str] = []
        fixture_summaries: list[dict[str, Any]] = []
        failure_details: list[dict[str, Any]] = list(run_errors)

        for rec in records:
            presence = evaluate_field_presence(rec)
            phase = record_phase(rec)
            scope = coverage_scope(rec, now, self.window)
            scope_reqs = self.scope_requirements[scope]
            failed = rec.get("collection_status") == "failed"
            phase_records[phase] += 1
            scope_records[scope][phase] += 1
            applicable = set(applicable_fields(rec, scope_reqs))
            for fname in TRACKED_RESEARCH_FIELDS:
                has = presence.get(fname, False) and not failed
                if fname in applicable:
                    applicable_counts[fname] += 1
                    if has:
                        field_counts[fname] += 1
                if has:
                    scope_present[scope][phase][fname] += 1
            kickoff_utc = (rec.get("kickoff_and_status") or {}).get("kickoff_utc")
            missing_required = unmet_requirements(rec, scope_reqs)
            if missing_required:
                scope_missing[scope].append(
                    {
                        "fixture_id": rec.get("fixture_id"),
                        "match_name": _match_name(rec),
                        "phase": phase,
                        "kickoff_utc": kickoff_utc,
                        "missing_required_fields": missing_required,
                    }
                )
            # History judged by "backfill": what "current" alone would ask for is information, never a failure.
            current_only: list[str] = []
            if scope == HISTORY_SCOPE:
                current_only = [
                    f for f in unmet_requirements(rec, current_requirements) if f not in missing_required
                ]
                if current_only:
                    for fname in current_only:
                        information_by_field[fname] = information_by_field.get(fname, 0) + 1
                    information.append(
                        {
                            "fixture_id": rec.get("fixture_id"),
                            "match_name": _match_name(rec),
                            "phase": phase,
                            "kickoff_utc": kickoff_utc,
                            "missing_current_only_fields": current_only,
                        }
                    )

            fetched_at = (rec.get("freshness") or {}).get("fetched_at_utc") or rec.get(
                "updated_at_utc"
            ) or rec.get("collected_at_utc")
            if isinstance(fetched_at, str) and fetched_at:
                timestamps.append(fetched_at)
            stale = is_record_stale(str(fetched_at or ""), self.stale_after_hours, now=now)
            if stale:
                stale_count += 1
            else:
                fresh_count += 1

            if rec.get("collection_status") == "failed":
                failure_details.append(
                    {
                        "fixture_id": rec.get("fixture_id"),
                        "errors": rec.get("errors", []),
                    }
                )

            teams = rec.get("teams") or {}
            home_name = (teams.get("home") or {}).get("name")
            away_name = (teams.get("away") or {}).get("name")
            fixture_summaries.append(
                {
                    "provider": rec.get("provider"),
                    "fixture_id": rec.get("fixture_id"),
                    "match_name": _match_name(rec),
                    "status": rec.get("collection_status"),
                    "phase": phase,
                    "coverage_scope": scope,
                    "kickoff_utc": kickoff_utc,
                    "home_team": home_name,
                    "away_team": away_name,
                    "missing_required_fields": missing_required,
                    "missing_current_only_fields": current_only,
                    "xg_available": presence.get("xg_match", False),
                    "injuries_available": presence.get("injuries_availability", False),
                    "suspensions_available": presence.get("suspensions", False),
                    "team_news_available": presence.get("team_news", False),
                    "form_available": presence.get("team_form", False),
                    "stats_available": presence.get("team_statistics", False),
                    "missing_fields_count": len(rec.get("missing_fields") or []),
                    "is_stale": stale,
                }
            )

        def pct(count: int, denom: int) -> float:
            return round((count / denom) * 100.0, 2) if denom > 0 else 0.0

        # Requirement check, scope by scope and phase by phase: each field its profile requires must reach the
        # minimum share of the scope's records in that phase.
        scope_unmet: dict[str, list[dict[str, Any]]] = {s: [] for s in SCOPES}
        required_in: dict[str, list[tuple[str, str]]] = {f: [] for f in TRACKED_RESEARCH_FIELDS}
        for scope in SCOPES:
            for phase in PHASES:
                phase_cfg = (self.scope_requirements[scope].get("phases") or {}).get(phase) or {}
                for fname in phase_cfg.get("required", []):
                    if fname not in TRACKED_RESEARCH_FIELDS:
                        continue
                    required_in[fname].append((scope, phase))
                    total = scope_records[scope][phase]
                    present = scope_present[scope][phase][fname]
                    if total and pct(present, total) < minimum:
                        scope_unmet[scope].append(
                            {
                                "field": fname,
                                "phase": phase,
                                "present_count": present,
                                "total_records": total,
                                "coverage_percent": pct(present, total),
                            }
                        )
        unmet_keys = {(s, item["field"], item["phase"]) for s in SCOPES for item in scope_unmet[s]}

        def status(fname: str) -> str:
            judged = [(s, p) for s, p in required_in[fname] if scope_records[s][p]]
            if not judged:
                return "n/a" if not applicable_counts[fname] else "reported"
            return "NOT MET" if any((s, fname, p) in unmet_keys for s, p in judged) else "met"

        field_coverage = {
            fname: {
                "present_count": field_counts[fname],
                "total_records": applicable_counts[fname],
                "not_applicable_records": len(records) - applicable_counts[fname],
                "coverage_percent": pct(field_counts[fname], applicable_counts[fname]),
                "required_in": sorted({p for _, p in required_in[fname]}, key=PHASES.index),
                "status": status(fname),
            }
            for fname in TRACKED_RESEARCH_FIELDS
        }

        key_highlights = {
            key: {
                "label": label,
                "field": fname,
                "count": field_counts[fname],
                "applicable": applicable_counts[fname],
                "percent": pct(field_counts[fname], applicable_counts[fname]),
                "status": status(fname),
            }
            for key, (label, fname) in KEY_FEATURES.items()
        }

        lookahead_section = self._lookahead_readiness(records, lookahead, lookahead_hours, current_requirements)

        def scope_verdict(scope: str) -> dict[str, Any]:
            matches = sum(scope_records[scope].values())
            met = None if not matches else (not scope_unmet[scope] and not scope_missing[scope])
            return {
                "label": SCOPE_LABELS[scope],
                "profile": scope,
                "matches": matches,
                "verdict": NO_MATCHES if met is None else ("MET" if met else "NOT MET"),
                "met": met,
                "unmet_fields": scope_unmet[scope],
                "fixtures_missing_required_fields": scope_missing[scope],
                "records_by_phase": scope_records[scope],
            }

        scopes = {scope: scope_verdict(scope) for scope in SCOPES}
        own = scopes[self.profile]
        # An empty store has nothing to check: its verdict is "no fixtures stored" and `met` is None, neither a
        # pass nor a failure, so `report --check` neither fails nor claims the requirements were met. A store with no
        # match in the profile's own scope is "no matches" there, likewise neither.
        empty = not records
        information.sort(key=lambda row: str(row.get("kickoff_utc") or ""), reverse=True)
        requirement_verdict = {
            "profile": self.profile,
            "minimum_coverage_percent": minimum,
            "verdict": NO_FIXTURES if empty else own["verdict"],
            "met": None if empty else own["met"],
            "window": {
                "current_upcoming_hours": self.window["upcoming_hours"],
                "current_recent_days": self.window["recent_days"],
            },
            "scopes": scopes,
            "unmet_fields": own["unmet_fields"],
            "fixtures_missing_required_fields": own["fixtures_missing_required_fields"],
            "records_by_phase": phase_records,
            "information": {
                "description": "History matches (judged by backfill) missing a field only the current profile "
                "requires; listed for information, never a failure.",
                "matches": len(information),
                "by_field": dict(sorted(information_by_field.items())),
                "listed": min(len(information), INFORMATION_LISTED),
                "fixtures": information[:INFORMATION_LISTED],
            },
        }

        default_limitations = limitations or [
            "FotMob provides no official public developer API or authorized OAuth/API-key data access.",
            "FotMob Terms of Use state that automated/systematic use is not permitted.",
            "FotMob robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, and /api/matchDetails returned HTTP 404 in probing.",
            "Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.",
        ]

        sorted_ts = sorted(timestamps)
        competitions = self._competitions(records)
        served_other = sorted(
            served_other_match or [], key=lambda n: (str(n.get("recorded_at_utc") or ""), str(n.get("requested_id")))
        )
        return {
            "generated_at_utc": utc_now_iso(),
            "summary": {
                "fixtures_attempted": attempted,
                "fixtures_stored": len(records),
                "fixtures_successfully_collected": complete_count,
                "fixtures_partially_collected": partial_count,
                "collection_failures": total_failures,
            },
            "requirements": requirement_verdict,
            "competitions": competitions,
            "served_other_match": served_other,
            "lookahead": lookahead_section,
            "key_availability": key_highlights,
            "field_coverage": field_coverage,
            "data_freshness": {
                "stale_after_hours": self.stale_after_hours,
                "fresh_records": fresh_count,
                "stale_records": stale_count,
                "oldest_fetched_at_utc": sorted_ts[0] if sorted_ts else None,
                "newest_fetched_at_utc": sorted_ts[-1] if sorted_ts else None,
            },
            "collection_limitations": default_limitations,
            "failures": failure_details,
            "fixtures": fixture_summaries,
        }

    @staticmethod
    def _competitions(records: list[dict[str, Any]]) -> dict[str, Any]:
        """Stored records by league_registry key (set by number at extraction); records without one are listed."""
        by_key: dict[str, int] = {}
        unmapped: list[dict[str, Any]] = []
        for rec in records:
            league = rec.get("league_season") or {}
            key = league.get("league_key")
            if key:
                by_key[key] = by_key.get(key, 0) + 1
            elif rec.get("collection_status") != "failed":
                unmapped.append(
                    {
                        "fixture_id": rec.get("fixture_id"),
                        "league_id": league.get("league_id"),
                        "parent_league_id": league.get("parent_league_id"),
                        "league_name": league.get("league_name"),
                    }
                )
        return {"by_league_key": dict(sorted(by_key.items())), "unmapped": unmapped}

    @staticmethod
    def _lookahead_readiness(
        records: list[dict[str, Any]],
        lookahead: list[la.LookaheadFixture] | None,
        hours: float,
        requirements: dict[str, Any],
    ) -> dict[str, Any] | None:
        """For each forecast fixture in the look-ahead: the FotMob record found and what it still misses."""
        if lookahead is None:
            return None
        rows: list[dict[str, Any]] = []
        for fixture in lookahead:
            found = None
            for rec in records:
                teams = rec.get("teams") or {}
                kickoff = la.parse_utc((rec.get("kickoff_and_status") or {}).get("kickoff_utc"))
                if la.match_fixture(
                    (teams.get("home") or {}).get("name"), (teams.get("away") or {}).get("name"), [fixture], kickoff
                ):
                    found = rec
                    break
            missing = unmet_requirements(found, requirements) if found else []
            rows.append(
                {
                    **fixture.to_dict(),
                    "fotmob_fixture_id": found.get("fixture_id") if found else None,
                    "state": "not collected" if found is None else ("missing fields" if missing else "ready"),
                    "missing_required_fields": missing,
                }
            )
        return {
            "hours": hours,
            "fixtures": len(rows),
            "ready": sum(1 for row in rows if row["state"] == "ready"),
            "missing_fields": sum(1 for row in rows if row["state"] == "missing fields"),
            "not_collected": sum(1 for row in rows if row["state"] == "not collected"),
            "rows": rows,
        }

    def render_markdown(self, report: dict[str, Any]) -> str:
        """Render a human-readable Markdown coverage report."""
        s = report["summary"]
        ka = report["key_availability"]
        fresh = report["data_freshness"]

        lines = [
            "# Football Research Data Coverage Report",
            "",
            f"- Generated at (UTC): `{report['generated_at_utc']}`",
            "",
            "## Collection Summary",
            "",
            "| Metric | Count |",
            "|---|---:|",
            f"| Fixtures attempted | {s['fixtures_attempted']} |",
            f"| Fixtures stored | {s['fixtures_stored']} |",
            f"| Successfully collected (complete) | {s['fixtures_successfully_collected']} |",
            f"| Partially collected | {s['fixtures_partially_collected']} |",
            f"| Collection failures | {s['collection_failures']} |",
            "",
        ]
        req = report.get("requirements") or {}
        if req:
            lines.extend(self._render_requirements(req))

        comps = report.get("competitions")
        if comps is not None:
            counts = ", ".join(f"{key} `{n}`" for key, n in comps["by_league_key"].items()) or "none"
            lines.extend(
                [
                    "## Competitions",
                    "",
                    "- Mapped by FotMob number (parentLeagueId, else leagueId) to a league_registry key, never by name.",
                    f"- Stored records by league: {counts}",
                    f"- Unmapped records: `{len(comps['unmapped'])}`",
                    "",
                ]
            )
            if comps["unmapped"]:
                lines.extend(["| Fixture ID | League ID | Parent league ID | FotMob league name |", "|---|---|---|---|"])
                for row in comps["unmapped"]:
                    lines.append(
                        f"| `{row['fixture_id']}` | {row['league_id'] or ''} | {row['parent_league_id'] or ''} | "
                        f"{row['league_name'] or ''} |"
                    )
                lines.append("")

        served = report.get("served_other_match")
        if served:
            lines.extend(
                [
                    "## Served Another Match",
                    "",
                    "- Requests whose page carried a different match ID: never counted as the match requested. "
                    "The served page is kept under its own ID only when it is a finished match in one of our "
                    "competitions.",
                    "",
                    "| Requested ID | Served ID | Served kickoff (UTC) | Action | Recorded (UTC) |",
                    "|---|---|---|---|---|",
                ]
            )
            for note in served:
                lines.append(
                    f"| `{note.get('requested_id')}` | `{note.get('served_id')}` | {note.get('served_kickoff_utc') or ''} | "
                    f"{note.get('action') or ''} | {note.get('recorded_at_utc') or ''} |"
                )
            lines.append("")

        look = report.get("lookahead")
        if look:
            lines.extend(
                [
                    f"## Look-ahead Readiness (next {look['hours']:g} hours)",
                    "",
                    f"- Forecast fixtures: `{look['fixtures']}`; ready `{look['ready']}`, missing fields "
                    f"`{look['missing_fields']}`, not collected `{look['not_collected']}`",
                    "",
                ]
            )
            if look["rows"]:
                lines.extend(
                    [
                        "| Kickoff (UTC) | League | Match | FotMob ID | State | Missing required fields |",
                        "|---|---|---|---|---|---|",
                    ]
                )
                for row in look["rows"]:
                    fid = f"`{row['fotmob_fixture_id']}`" if row["fotmob_fixture_id"] else ""
                    lines.append(
                        f"| {row['kickoff_utc']} | {row['league'] or ''} | {row['home_team']} vs {row['away_team']} | "
                        f"{fid} | {row['state']} | {', '.join(row['missing_required_fields'])} |"
                    )
                lines.append("")

        lines.extend(
            [
                "## Key Feature Availability",
                "",
                "| Feature | Available | Applicable | Coverage | Requirement |",
                "|---|---:|---:|---:|---|",
            ]
        )
        for info in ka.values():
            lines.append(
                f"| {info['label']} | {info['count']} | {info['applicable']} | {info['percent']}% | {info['status']} |"
            )
        lines.extend(
            [
                "",
                "## Per-Field Coverage",
                "",
                "| Field | Present | Applicable | Coverage | Requirement |",
                "|---|---:|---:|---:|---|",
            ]
        )
        for fname, info in report["field_coverage"].items():
            lines.append(
                f"| `{fname}` | {info['present_count']} | {info['total_records']} | {info['coverage_percent']}% | "
                f"{info.get('status', '')} |"
            )

        lines.extend(
            [
                "",
                "## Data Freshness",
                "",
                f"- Stale threshold: `{fresh['stale_after_hours']} hours`",
                f"- Fresh records: `{fresh['fresh_records']}`",
                f"- Stale records: `{fresh['stale_records']}`",
                f"- Oldest fetched timestamp: `{fresh['oldest_fetched_at_utc']}`",
                f"- Newest fetched timestamp: `{fresh['newest_fetched_at_utc']}`",
                "",
                "## Collection Limitations",
                "",
            ]
        )
        for item in report.get("collection_limitations", []):
            lines.append(f"- {item}")

        if report.get("failures"):
            lines.extend(["", "## Failures", ""])
            for err in report["failures"]:
                lines.append(f"- `{json.dumps(err, ensure_ascii=False)}`")

        if report.get("fixtures"):
            lines.extend(
                [
                    "",
                    "## Fixture Breakdown",
                    "",
                    "| Fixture ID | Match | Status | xG | Injuries | Team News | Form | Stats | Missing Fields |",
                    "|---|---|---|---|---|---|---|---|---:|",
                ]
            )
            for fx in report["fixtures"]:
                lines.append(
                    f"| `{fx['fixture_id']}` | {fx['match_name']} | {fx['status']} | "
                    f"{'Yes' if fx['xg_available'] else 'No'} | "
                    f"{'Yes' if fx['injuries_available'] else 'No'} | "
                    f"{'Yes' if fx['team_news_available'] else 'No'} | "
                    f"{'Yes' if fx['form_available'] else 'No'} | "
                    f"{'Yes' if fx['stats_available'] else 'No'} | "
                    f"{fx['missing_fields_count']} |"
                )

        lines.append("")
        return "\n".join(lines)

    @staticmethod
    def scope_lines(req: dict[str, Any]) -> list[str]:
        """One line per scope: "current (upcoming and recent): MET, 3 matches"."""
        lines = []
        for name in SCOPES:
            scope = (req.get("scopes") or {}).get(name)
            if scope:
                n = scope["matches"]
                lines.append(f"{scope['label']}: {scope['verdict']}, {n} match{'' if n == 1 else 'es'}")
        return lines

    def _render_requirements(self, req: dict[str, Any]) -> list[str]:
        profile = req.get("profile") or DEFAULT_PROFILE
        verdict = req.get("verdict") or ("MET" if req.get("met") else "NOT MET")
        phases = req.get("records_by_phase") or {}
        window = req.get("window") or {}
        scopes = req.get("scopes") or {}
        rule = (
            "the store holds no fixtures, so there is nothing to check"
            if verdict == NO_FIXTURES
            else f"the `{profile}` profile's scope decides this run; every required field at "
            f"{req.get('minimum_coverage_percent')}% of the fixtures in its phase"
        )
        lines = [
            "## Coverage Requirements",
            "",
            f"- Verdict: **{verdict}** ({rule})",
            f"- Coverage profile: `{profile}`",
        ]
        lines.extend(f"- {line}" for line in self.scope_lines(req))
        lines.extend(
            [
                f"- Upcoming and recent: kickoff within the next {window.get('current_upcoming_hours', 48):g} hours "
                f"or within the last {window.get('current_recent_days', 7):g} days (both edges inside), judged by "
                "`current`: before kickoff xG, team and player statistics do not apply (n/a); lineups are reported, "
                "not required, until the match is played.",
                "- History: every other stored match, judged by `backfill`: finished matches need identity, status, "
                "goals, xG, xGA and team statistics; everything else is reported, not required. A match not yet "
                "played needs only identity and status.",
                f"- Fixtures by phase: pre-match `{phases.get('pre_match', 0)}`, "
                f"post-match `{phases.get('post_match', 0)}`",
                "",
            ]
        )
        for name in SCOPES:
            scope = scopes.get(name) or {}
            missing = scope.get("fixtures_missing_required_fields") or []
            if not missing:
                continue
            fails = "fails this run" if name == profile else "does not fail this run"
            lines.extend(
                [
                    f"### {scope['label']}: fixtures missing required fields ({len(missing)}; {fails})",
                    "",
                    "| Fixture ID | Match | Phase | Kickoff (UTC) | Missing required fields |",
                    "|---|---|---|---|---|",
                ]
            )
            for fx in missing:
                lines.append(
                    f"| `{fx['fixture_id']}` | {fx['match_name']} | {fx['phase']} | {fx.get('kickoff_utc') or ''} | "
                    f"{', '.join(fx['missing_required_fields'])} |"
                )
            lines.append("")
        info = req.get("information") or {}
        if info.get("matches"):
            counts = ", ".join(f"`{field}` {n}" for field, n in info["by_field"].items())
            lines.extend(
                [
                    f"### Information: history missing current-only fields ({info['matches']} "
                    f"match{'' if info['matches'] == 1 else 'es'}; never a failure)",
                    "",
                    f"- By field: {counts}",
                    f"- Most recent {info['listed']} listed:",
                    "",
                    "| Fixture ID | Match | Phase | Kickoff (UTC) | Missing current-only fields |",
                    "|---|---|---|---|---|",
                ]
            )
            for fx in info["fixtures"]:
                lines.append(
                    f"| `{fx['fixture_id']}` | {fx['match_name']} | {fx['phase']} | {fx.get('kickoff_utc') or ''} | "
                    f"{', '.join(fx['missing_current_only_fields'])} |"
                )
            lines.append("")
        return lines

    def write_report(
        self, report: dict[str, Any], output_dir: Path, stem: str = "coverage_report"
    ) -> tuple[Path, Path]:
        """Write JSON and Markdown coverage reports to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)
        json_path = output_dir / f"{stem}.json"
        md_path = output_dir / f"{stem}.md"
        # newline="\n": the same bytes on Windows and Linux (line endings, 3 Dec 2026).
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
        md_path.write_text(self.render_markdown(report), encoding="utf-8", newline="\n")
        return json_path, md_path
