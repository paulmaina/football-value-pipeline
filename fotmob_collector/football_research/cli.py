"""Command-line interface for the standalone football research collector."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Sequence

from . import automation as au
from .collector import ResearchCollector
from .config import DEFAULT_FEATURES_DIR, CollectorConfig
from .features import export_features
from .http_client import AccessBlockedError
from .leagues import load_leagues
from .logging_utils import configure_logging
from .providers import DiscoveryUnavailableError
from .reporting import CoverageReporter
from .storage import ResearchStorage
from .team_aliases import load_aliases


def _add_common_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--provider",
        default="fotmob",
        help="Data provider name (default: fotmob).",
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="Root directory for raw, normalized, checkpoint, and report files (default: data).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Minimum idle gap in seconds between one response and the next request (default: 1.0).",
    )
    parser.add_argument(
        "--jitter",
        type=float,
        default=None,
        help="Extra random gap, uniform between 0 and this many seconds, added to --delay "
        "(default: RESEARCH_REQUEST_JITTER_SECONDS or 1.0).",
    )
    parser.add_argument(
        "--max-requests",
        type=int,
        default=None,
        help="Stop the run after this many HTTP requests, robots.txt included "
        "(default: RESEARCH_MAX_REQUESTS or 150).",
    )
    parser.add_argument(
        "--lookahead-file",
        type=Path,
        default=None,
        help="CSV of upcoming fixtures (kickoff_utc, home_team, away_team); fixtures in its look-ahead go first.",
    )
    parser.add_argument(
        "--lookahead-hours",
        type=float,
        default=48.0,
        help="Look-ahead window in hours for --lookahead-file (default: 48).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="HTTP request timeout in seconds (default: 20.0).",
    )
    parser.add_argument(
        "--stale-hours",
        type=float,
        default=12.0,
        help="Hours before a collected fixture is considered stale (default: 12.0).",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO).",
    )
    parser.add_argument(
        "--log-json",
        action="store_true",
        help="Emit structured single-line JSON logs.",
    )
    parser.add_argument(
        "--features-dir",
        type=Path,
        default=None,
        help="Compact export and pre-kickoff captures (default: <repo>/.football_cache/fotmob).",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fotmob_research",
        description="Standalone football research data collector and feasibility toolkit.",
    )
    subparsers = parser.add_subparsers(dest="command")

    # 2. collect-fixture
    p_fix = subparsers.add_parser(
        "collect-fixture",
        help="Collect research data for one or more fixture IDs or FotMob match URLs.",
    )
    _add_common_flags(p_fix)
    p_fix.add_argument(
        "--fixture",
        dest="fixtures",
        nargs="+",
        required=True,
        help="One or more FotMob match IDs, /matches/<slug>/<id> paths, or full URLs.",
    )
    p_fix.add_argument("--force", action="store_true", help="Ignore fresh cache and re-fetch.")

    # 3. collect-league
    p_league = subparsers.add_parser(
        "collect-league",
        help="Collect one league's matches in one season from its public FotMob fixtures page (resumable).",
    )
    _add_common_flags(p_league)
    p_league.add_argument("--league", required=True, help="League key from league_registry.py (e.g. EPL, UCL).")
    p_league.add_argument("--season", required=True, help="Season, e.g. 2024/2025.")
    p_league.add_argument("--limit", type=int, default=None, help="Max matches fetched in this run.")
    p_league.add_argument("--finished-only", action="store_true", help="Only matches FotMob lists as finished.")
    p_league.add_argument(
        "--profile",
        default="backfill",
        help="Coverage profile used to decide which stored matches are complete (default: backfill).",
    )
    p_league.add_argument("--force", action="store_true", help="Re-fetch matches already stored.")

    # 3d. collect-upcoming
    p_up = subparsers.add_parser(
        "collect-upcoming",
        help="Fetch every match of our competitions kicking off within the next N hours (pre-kickoff captures).",
    )
    _add_common_flags(p_up)
    p_up.add_argument("--hours", type=float, default=48.0, help="Window from now, 1 to 48 hours (default: 48).")
    p_up.add_argument("--leagues", default=None, help="Comma-separated league keys (default: every competition).")

    # 3e. top-up (weekly schedule; FotMob automated, 3 Dec 2026)
    p_top = subparsers.add_parser(
        "top-up",
        help="Collect every finished match of the current season of our competitions not stored yet (resumable); "
        "the request budget comes from fotmob_automation_config.json.",
    )
    _add_common_flags(p_top)
    p_top.add_argument("--leagues", default=None, help="Comma-separated league keys (default: every competition).")
    p_top.add_argument("--config", type=Path, default=None, help=argparse.SUPPRESS)

    # 3f. refresh-lookahead (the forecast run's FotMob step)
    p_ref = subparsers.add_parser(
        "refresh-lookahead",
        help="Capture matches of the next 48 hours whose pre-kickoff capture is stale or missing, and fetch the last "
        "week's finished matches not stored yet; no request when everything is fresh.",
    )
    _add_common_flags(p_ref)
    p_ref.add_argument(
        "--wall-clock-minutes",
        type=float,
        default=None,
        help="Start no fetch after this many minutes (default: fotmob_automation_config.json).",
    )
    p_ref.add_argument("--config", type=Path, default=None, help=argparse.SUPPRESS)

    # 5. ingest-raw
    p_raw = subparsers.add_parser(
        "ingest-raw",
        help="Normalize and store a locally saved raw match JSON file.",
    )
    _add_common_flags(p_raw)
    p_raw.add_argument("--file", type=Path, required=True, help="Path to raw JSON file.")
    p_raw.add_argument("--fixture-id", default=None, help="Optional explicit fixture ID.")

    # 6. update-fixtures
    p_upd = subparsers.add_parser(
        "update-fixtures",
        help="Update previously collected fixtures.",
    )
    _add_common_flags(p_upd)
    p_upd.add_argument(
        "--all",
        dest="all_fixtures",
        action="store_true",
        help="Re-fetch all stored fixtures instead of only stale/failed ones.",
    )
    p_upd.add_argument("--max-fixtures", type=int, default=None, help="Limit number updated.")

    # 7. report
    p_rep = subparsers.add_parser(
        "report",
        help="Generate a readable JSON and Markdown data coverage report.",
    )
    _add_common_flags(p_rep)
    p_rep.add_argument("--stem", default="coverage_report", help="Output report filename stem.")
    p_rep.add_argument(
        "--check",
        action="store_true",
        help="Exit with code 3 when the coverage requirements are not met.",
    )
    p_rep.add_argument(
        "--profile",
        default="current",
        help="Which verdict --check fails on: current (default; upcoming and recent matches) or backfill "
        "(history). Both are always reported.",
    )

    # 7b. renormalize
    p_ren = subparsers.add_parser(
        "renormalize",
        help="Re-extract every stored raw payload with the current rules (no network request).",
    )
    _add_common_flags(p_ren)

    # 8. inspect-fields
    p_insp = subparsers.add_parser(
        "inspect-fields",
        help="Inspect documented provider fields or keys observed in stored fixtures.",
    )
    _add_common_flags(p_insp)
    p_insp.add_argument(
        "--fixture-id",
        default=None,
        help="Optional stored fixture ID to inspect normalized/raw fields from.",
    )

    # 9. export
    p_exp = subparsers.add_parser(
        "export",
        help="Export collected normalized fixture records to JSON, JSONL, or CSV.",
    )
    _add_common_flags(p_exp)
    p_exp.add_argument(
        "--format",
        dest="fmt",
        default="json",
        choices=["json", "jsonl", "csv"],
        help="Export format (default: json).",
    )
    p_exp.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output file path (default: <data-dir>/exports/fixtures.<format>).",
    )

    # 9b. export-features
    p_feat = subparsers.add_parser(
        "export-features",
        help="Write the compact per-match export (<features-dir>/<league>/<season>.jsonl) from the stored records.",
    )
    _add_common_flags(p_feat)
    p_feat.add_argument(
        "--from-store",
        action="store_true",
        help="Rebuild every file from the normalised store alone (no collector, no HTTP client) and remove compact "
        "files whose league-season has no exportable record.",
    )
    p_feat.add_argument("--league", action="append", default=None, help="Only this league key (repeatable).")
    p_feat.add_argument("--season", action="append", default=None, help="Only this season, e.g. 2024/2025 (repeatable).")
    p_feat.add_argument("--aliases", type=Path, default=None, help="Team alias file (default: fotmob_team_aliases.json).")

    # 9c. seed-team-aliases
    p_seed = subparsers.add_parser(
        "seed-team-aliases",
        help="Add exact-match FotMob team aliases from the store; list the rest in reports/unresolved_teams.md.",
    )
    _add_common_flags(p_seed)
    p_seed.add_argument("--aliases", type=Path, default=None, help="Team alias file (default: fotmob_team_aliases.json).")
    p_seed.add_argument("--football-cache", type=Path, default=None, help="Pipeline name source (default: <repo>/.football_cache).")

    # 10. capabilities
    p_cap = subparsers.add_parser(
        "capabilities",
        help="Print provider capabilities, auth support, and access constraints.",
    )
    _add_common_flags(p_cap)

    return parser


# Commands that fetch pages: they write live progress lines to stderr (football_research.progress).
PROGRESS_COMMANDS = frozenset({"collect-fixture", "update-fixtures", "collect-league", "collect-upcoming", "top-up",
                               "refresh-lookahead"})


def _build_collector(args: argparse.Namespace) -> ResearchCollector:
    cfg = CollectorConfig.from_env(data_dir=args.data_dir)
    cfg.provider = args.provider
    cfg.min_request_interval_seconds = args.delay
    if args.jitter is not None:
        cfg.request_jitter_seconds = args.jitter
    if args.max_requests is not None:
        cfg.max_requests_per_run = args.max_requests
    if cfg.max_requests_per_run < 1:
        # Every command has a budget; 0 never means "no limit".
        raise ValueError("--max-requests (or RESEARCH_MAX_REQUESTS) must be at least 1")
    cfg.timeout_seconds = args.timeout
    cfg.stale_after_hours = args.stale_hours
    cfg.log_level = args.log_level
    cfg.log_json = args.log_json
    cfg.features_dir = args.features_dir or DEFAULT_FEATURES_DIR
    configure_logging(level=cfg.log_level, json_logs=cfg.log_json)
    return ResearchCollector(config=cfg)


def _features_dir(args: argparse.Namespace, collector: ResearchCollector | None) -> Path:
    if args.features_dir is not None:
        return args.features_dir
    if collector is not None and collector.config.features_dir is not None:
        return collector.config.features_dir
    return DEFAULT_FEATURES_DIR


def _export_from_store(args: argparse.Namespace, collector_override: ResearchCollector | None) -> dict:
    """``export-features --from-store``: the normalised store alone; no collector, provider or HTTP client is built."""
    if collector_override is not None:
        storage, provider = collector_override.storage, collector_override.provider.provider_name
    else:
        storage, provider = ResearchStorage(CollectorConfig.from_env(data_dir=args.data_dir)), args.provider
    records = storage.load_all_normalized(provider=provider)
    return export_features(records, _features_dir(args, collector_override), load_aliases(args.aliases),
                           leagues=args.league, seasons=args.season, prune=True)


def _apply_lookahead(collector: ResearchCollector, args: argparse.Namespace) -> None:
    if getattr(args, "lookahead_file", None) is not None:
        collector.lookahead_file = args.lookahead_file
    if getattr(args, "lookahead_hours", None) is not None:
        collector.lookahead_hours = args.lookahead_hours


def main(
    argv: Sequence[str] | None = None,
    collector_override: ResearchCollector | None = None,
) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    if not args.command:
        parser.print_help()
        return 0

    if args.command == "export-features" and args.from_store:
        try:
            print(json.dumps(_export_from_store(args, collector_override), indent=2, ensure_ascii=False))
        except (ValueError, FileNotFoundError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        return 0

    try:
        collector = collector_override or _build_collector(args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    _apply_lookahead(collector, args)
    if args.command in PROGRESS_COMMANDS:
        # Live progress lines on stderr (8 Dec 2026); the JSON result on stdout is unchanged.
        collector.progress.enabled = True

    try:
        if args.command == "capabilities":
            payload = {
                "capabilities": collector.provider.capabilities(),
                "auth_support": collector.provider.auth_provider.describe_auth_support(),
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 0

        if args.command == "collect-league":
            if args.limit is not None and args.limit < 1:
                raise ValueError("--limit must be at least 1")
            result = collector.collect_league(
                league_key=args.league,
                season=args.season,
                limit=args.limit,
                finished_only=args.finished_only,
                profile=args.profile,
                force_refresh=args.force,
            )
            print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2, ensure_ascii=False))
            return 2 if result.get("aborted_reason") else 0

        if args.command == "collect-upcoming":
            keys = [k.strip() for k in (args.leagues or "").split(",") if k.strip()] or None
            result = collector.collect_upcoming(hours=args.hours, league_keys=keys)
            print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2, ensure_ascii=False))
            return 2 if result.get("aborted_reason") else 0

        if args.command == "top-up":
            if args.max_requests is not None:
                raise ValueError("top-up sets its own request budget from fotmob_automation_config.json")
            config = au.load_config(args.config)
            keys = [k.strip() for k in (args.leagues or "").split(",") if k.strip()] or list(load_leagues())
            plan = au.top_up_plan(collector.storage, collector.provider.provider_name, keys, collector._now(), config)
            collector.config.max_requests_per_run = plan["budget"]
            print(f"FotMob top-up: {plan['note']}", file=sys.stderr)
            result = collector.top_up(league_keys=keys, plan=plan, config=config)
            print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2, ensure_ascii=False))
            return 2 if result.get("aborted_reason") else 0

        if args.command == "refresh-lookahead":
            config = au.load_config(args.config)
            settings = config["lookahead_refresh"]
            collector.config.max_requests_per_run = (int(settings["budget"]) if args.max_requests is None
                                                     else args.max_requests)
            minutes = args.wall_clock_minutes if args.wall_clock_minutes is not None else settings["wall_clock_minutes"]
            if float(minutes) <= 0:
                raise ValueError("--wall-clock-minutes must be more than 0")
            collector.stop_at = time.monotonic() + float(minutes) * 60
            collector.progress.start(cap_minutes=float(minutes))
            collector.lookahead_hours = float(settings["hours"])
            result = collector.refresh_lookahead(forecast_file=args.lookahead_file, config=config)
            print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2, ensure_ascii=False))
            return 2 if result.get("aborted_reason") else 0

        if args.command == "collect-fixture":
            result = collector.collect_fixtures(
                fixture_refs=args.fixtures,
                force_refresh=args.force,
            )
            print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
            return 2 if result.get("aborted_reason") else 0

        if args.command == "ingest-raw":
            rec = collector.ingest_raw_file(
                raw_file=args.file,
                fixture_id=args.fixture_id,
            )
            print(
                json.dumps(
                    {
                        "fixture_id": rec.fixture_id,
                        "collection_status": rec.collection_status,
                        "missing_fields_count": len(rec.missing_fields),
                    },
                    indent=2,
                )
            )
            return 0

        if args.command == "update-fixtures":
            result = collector.update_collected_fixtures(
                stale_only=not args.all_fixtures,
                max_fixtures=args.max_fixtures,
            )
            print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
            return 2 if result.get("aborted_reason") else 0

        if args.command == "report":
            report, json_path, md_path = collector.generate_coverage_report(stem=args.stem, profile=args.profile)
            print(
                json.dumps(
                    {
                        "summary": report["summary"],
                        "requirements_met": report["requirements"]["met"],
                        "requirements_verdict": report["requirements"]["verdict"],
                        "requirements_profile": report["requirements"]["profile"],
                        "requirements_scopes": {
                            name: {key: scope[key] for key in ("verdict", "met", "matches")}
                            for name, scope in report["requirements"]["scopes"].items()
                        },
                        "key_availability": report["key_availability"],
                        "json_report": str(json_path),
                        "markdown_report": str(md_path),
                    },
                    indent=2,
                )
            )
            # Both verdicts, always; only the one of the profile this command uses can fail it.
            for line in CoverageReporter.scope_lines(report["requirements"]):
                print(line, file=sys.stderr)
            print(f"This run is judged by: {report['requirements']['profile']}", file=sys.stderr)
            if args.check and report["requirements"]["met"] is None:
                if report["summary"]["fixtures_stored"]:
                    print(f"No matches in the {report['requirements']['profile']} scope; nothing to check.",
                          file=sys.stderr)
                else:
                    print("No fixtures stored; nothing to check.", file=sys.stderr)
            if args.check and report["requirements"]["met"] is False:
                print("Coverage requirements not met; see the report.", file=sys.stderr)
                return 3
            return 0

        if args.command == "renormalize":
            print(json.dumps(collector.renormalize_stored(), indent=2))
            return 0

        if args.command == "seed-team-aliases":
            summary = collector.seed_team_aliases(aliases_file=args.aliases, cache_dir=args.football_cache)
            print(json.dumps(summary, indent=2, ensure_ascii=False))
            return 0

        if args.command == "export-features":
            summary = collector.export_features(
                _features_dir(args, collector), aliases_file=args.aliases, leagues=args.league, seasons=args.season
            )
            print(json.dumps(summary, indent=2, ensure_ascii=False))
            return 0

        if args.command == "inspect-fields":
            if args.fixture_id:
                rec = collector.storage.load_normalized(collector.provider.provider_name, args.fixture_id)
                if rec is None:
                    print(f"No stored normalized record found for fixture {args.fixture_id!r}.", file=sys.stderr)
                    return 1
                out = {
                    "fixture_id": rec["fixture_id"],
                    "collection_status": rec["collection_status"],
                    "present_sections": [
                        k for k, v in rec.items() if k not in ("missing_fields", "errors") and v
                    ],
                    "missing_fields": rec.get("missing_fields", []),
                    "field_provenance": rec.get("field_provenance", {}),
                }
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                catalog = collector.provider.known_fields_catalog()
                print(json.dumps(catalog, indent=2, ensure_ascii=False))
            return 0

        if args.command == "export":
            records = collector.storage.load_all_normalized(
                provider=collector.provider.provider_name
            )
            out_path = args.output or (
                collector.config.exports_dir / f"fixtures.{args.fmt}"
            )
            saved = collector.storage.export_records(records, out_path, fmt=args.fmt)
            print(
                json.dumps(
                    {
                        "exported_records": len(records),
                        "format": args.fmt,
                        "output_path": str(saved),
                    },
                    indent=2,
                )
            )
            return 0

    except (DiscoveryUnavailableError, AccessBlockedError, ValueError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
