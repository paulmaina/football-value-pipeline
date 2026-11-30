"""Data coverage and quality reporting module."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import utc_now_iso
from .normalization import TRACKED_RESEARCH_FIELDS, evaluate_field_presence, is_record_stale


class CoverageReporter:
    """Builds JSON and Markdown data coverage & quality reports from stored records."""

    def __init__(self, stale_after_hours: float = 12.0) -> None:
        self.stale_after_hours = stale_after_hours

    def build_report(
        self,
        records: list[dict[str, Any]],
        run_errors: list[dict[str, Any]] | None = None,
        limitations: list[str] | None = None,
        attempted_override: int | None = None,
    ) -> dict[str, Any]:
        """Compute aggregate coverage, availability, freshness, and failure metrics."""
        now = datetime.now(timezone.utc)
        run_errors = run_errors or []
        attempted = attempted_override if attempted_override is not None else len(records)

        complete_count = sum(1 for r in records if r.get("collection_status") == "complete")
        partial_count = sum(1 for r in records if r.get("collection_status") == "partial")
        failed_record_count = sum(1 for r in records if r.get("collection_status") == "failed")
        extra_failed = max(0, attempted - len(records))
        total_failures = failed_record_count + extra_failed

        field_counts: dict[str, int] = {f: 0 for f in TRACKED_RESEARCH_FIELDS}
        fresh_count = 0
        stale_count = 0
        timestamps: list[str] = []
        fixture_summaries: list[dict[str, Any]] = []
        failure_details: list[dict[str, Any]] = list(run_errors)

        for rec in records:
            presence = evaluate_field_presence(rec)
            for fname in TRACKED_RESEARCH_FIELDS:
                if presence.get(fname, False):
                    field_counts[fname] += 1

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
                    "match_name": (rec.get("match_identity") or {}).get("match_name")
                    or f"{home_name or 'Home'} vs {away_name or 'Away'}",
                    "status": rec.get("collection_status"),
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

        denom = len(records) if records else 0

        def pct(count: int) -> float:
            return round((count / denom) * 100.0, 2) if denom > 0 else 0.0

        field_coverage = {
            fname: {
                "present_count": field_counts[fname],
                "total_records": denom,
                "coverage_percent": pct(field_counts[fname]),
            }
            for fname in TRACKED_RESEARCH_FIELDS
        }

        key_highlights = {
            "xg_availability": {
                "count": field_counts["xg_match"],
                "percent": pct(field_counts["xg_match"]),
            },
            "injury_availability": {
                "count": field_counts["injuries_availability"],
                "percent": pct(field_counts["injuries_availability"]),
            },
            "suspension_availability": {
                "count": field_counts["suspensions"],
                "percent": pct(field_counts["suspensions"]),
            },
            "team_news_availability": {
                "count": field_counts["team_news"],
                "percent": pct(field_counts["team_news"]),
            },
            "form_availability": {
                "count": field_counts["team_form"],
                "percent": pct(field_counts["team_form"]),
            },
            "statistics_availability": {
                "count": field_counts["team_statistics"],
                "percent": pct(field_counts["team_statistics"]),
            },
            "player_statistics_availability": {
                "count": field_counts["player_statistics"],
                "percent": pct(field_counts["player_statistics"]),
            },
        }

        default_limitations = limitations or [
            "FotMob provides no official public developer API or authorized OAuth/API-key data access.",
            "FotMob Terms of Use state that automated/systematic use is not permitted.",
            "FotMob robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, and /api/matchDetails returned HTTP 404 in probing.",
            "Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.",
        ]

        sorted_ts = sorted(timestamps)
        return {
            "generated_at_utc": utc_now_iso(),
            "summary": {
                "fixtures_attempted": attempted,
                "fixtures_stored": len(records),
                "fixtures_successfully_collected": complete_count,
                "fixtures_partially_collected": partial_count,
                "collection_failures": total_failures,
            },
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
            "## Key Feature Availability",
            "",
            "| Feature | Available | Coverage |",
            "|---|---:|---:|",
            f"| xG availability | {ka['xg_availability']['count']} | {ka['xg_availability']['percent']}% |",
            f"| Injury availability | {ka['injury_availability']['count']} | {ka['injury_availability']['percent']}% |",
            f"| Suspension availability | {ka['suspension_availability']['count']} | {ka['suspension_availability']['percent']}% |",
            f"| Team news availability | {ka['team_news_availability']['count']} | {ka['team_news_availability']['percent']}% |",
            f"| Form availability | {ka['form_availability']['count']} | {ka['form_availability']['percent']}% |",
            f"| Team statistics availability | {ka['statistics_availability']['count']} | {ka['statistics_availability']['percent']}% |",
            f"| Player statistics availability | {ka['player_statistics_availability']['count']} | {ka['player_statistics_availability']['percent']}% |",
            "",
            "## Per-Field Coverage",
            "",
            "| Field | Present | Total | Coverage |",
            "|---|---:|---:|---:|",
        ]
        for fname, info in report["field_coverage"].items():
            lines.append(
                f"| `{fname}` | {info['present_count']} | {info['total_records']} | {info['coverage_percent']}% |"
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

    def write_report(
        self, report: dict[str, Any], output_dir: Path, stem: str = "coverage_report"
    ) -> tuple[Path, Path]:
        """Write JSON and Markdown coverage reports to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)
        json_path = output_dir / f"{stem}.json"
        md_path = output_dir / f"{stem}.md"
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        md_path.write_text(self.render_markdown(report), encoding="utf-8")
        return json_path, md_path
