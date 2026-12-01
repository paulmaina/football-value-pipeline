"""High-level collection pipeline orchestrator."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .auth import SessionExpiredError, SessionManager
from .config import CollectorConfig
from .extraction import MatchResearchExtractor
from . import lookahead as la
from .http_client import (
    AccessBlockedError,
    EndpointNotAvailableError,
    PoliteHttpClient,
    TransientRequestError,
)
from .models import FixtureCandidate, NormalizedFixtureRecord, utc_now_iso
from .normalization import DataNormalizer, record_phase, unmet_requirements
from .providers import DiscoveryUnavailableError, ResearchProvider, get_provider
from .reporting import CoverageReporter, load_requirements
from .storage import ResearchStorage

logger = logging.getLogger("football_research.collector")


class LeagueNotAllowedError(ValueError):
    """Raised when a fixture belongs to a league outside the configured allowlist."""


class ResearchCollector:
    """Coordinates discovery, retrieval, normalization, storage, checkpoints, and reporting."""

    def __init__(
        self,
        config: CollectorConfig,
        provider: ResearchProvider | None = None,
        http_client: PoliteHttpClient | None = None,
    ) -> None:
        self.config = config
        self.storage = ResearchStorage(config)
        self.normalizer = DataNormalizer(stale_after_hours=config.stale_after_hours)
        self.reporter = CoverageReporter(stale_after_hours=config.stale_after_hours)

        if provider is not None:
            self.provider = provider
            self.http_client = http_client
        else:
            from .providers.fotmob import FotMobAuthProvider

            auth_provider = FotMobAuthProvider()
            session_manager = SessionManager(
                auth_provider=auth_provider,
                session_file=config.session_file,
                token_env=config.auth_token_env,
                cookie_env=config.cookie_header_env,
            )
            self.http_client = http_client or PoliteHttpClient(
                config=config, session_manager=session_manager
            )
            self.provider = get_provider(config.provider, self.http_client, config)

        self.extractor = MatchResearchExtractor(self.provider)
        self.lookahead_file: Path | None = None
        self.lookahead_hours: float = la.DEFAULT_LOOKAHEAD_HOURS

    # ----- look-ahead priority -------------------------------------------------------------------------

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)

    def lookahead_fixtures(self) -> list[la.LookaheadFixture]:
        return la.load_lookahead(self.lookahead_file, now=self._now(), hours=self.lookahead_hours)

    def prioritize(self, candidates: list[FixtureCandidate]) -> tuple[list[FixtureCandidate], dict[str, int]]:
        """Stable order: fixtures known or named to kick off within the look-ahead first, unknown next, the rest last."""
        now = self._now()
        upcoming = self.lookahead_fixtures()
        tiers: dict[str, int] = {}
        for candidate in candidates:
            entry = self.storage.get_index_entry(self.provider.provider_name, candidate.fixture_id)
            tiers[candidate.fixture_id] = la.priority(candidate.slug, entry, upcoming, now, self.lookahead_hours)
        ordered = sorted(candidates, key=lambda c: tiers[c.fixture_id])
        return ordered, tiers

    def _record_in_window(self, record: NormalizedFixtureRecord) -> bool:
        kickoff = la.parse_utc(record.kickoff_and_status.get("kickoff_utc"))
        return la.in_window(kickoff, self._now(), self.lookahead_hours)

    def _candidate_league_allowed(self, candidate: FixtureCandidate) -> bool:
        """Check a candidate when discovery already provided its league name."""
        return candidate.league_name is None or self.config.is_allowed_league(candidate.league_name)

    def _filter_candidates_by_allowed_leagues(
        self, candidates: list[FixtureCandidate]
    ) -> tuple[list[FixtureCandidate], list[dict[str, str]]]:
        allowed: list[FixtureCandidate] = []
        skipped: list[dict[str, str]] = []
        for candidate in candidates:
            if self._candidate_league_allowed(candidate):
                allowed.append(candidate)
            else:
                skipped.append(
                    {
                        "fixture_id": candidate.fixture_id,
                        "reason": "league_not_allowed",
                    }
                )
        return allowed, skipped

    def collect_candidates(
        self,
        candidates: list[FixtureCandidate],
        run_id: str | None = None,
        force_refresh: bool = False,
        save_failed_records: bool = True,
    ) -> dict[str, Any]:
        """Collect, normalize, and store a list of FixtureCandidates with checkpoints."""
        effective_run_id = run_id or (
            f"run_{utc_now_iso().replace(':', '').replace('-', '')}_{uuid.uuid4().hex[:8]}"
        )
        checkpoint = self.storage.load_checkpoint(effective_run_id)
        already_done = set(checkpoint.get("completed_ids", []))

        processed_records: list[NormalizedFixtureRecord] = []
        errors: list[dict[str, Any]] = []
        skipped: list[dict[str, str]] = []
        seen_ids: set[str] = set()
        attempted = 0
        aborted_reason: str | None = None
        consecutive_failures = 0
        failure_limit = max(0, int(self.config.max_consecutive_failures or 0))
        retry_candidates: list[FixtureCandidate] = []

        for candidate in candidates:
            fid = candidate.fixture_id
            if fid in seen_ids:
                skipped.append({"fixture_id": fid, "reason": "duplicate_in_batch"})
                continue
            seen_ids.add(fid)

            if not self._candidate_league_allowed(candidate):
                skipped.append({"fixture_id": fid, "reason": "league_not_allowed"})
                continue

            if fid in already_done and not force_refresh:
                skipped.append({"fixture_id": fid, "reason": "checkpoint_already_completed"})
                continue

            should_skip, skip_reason = self.storage.should_skip_fixture(
                self.provider.provider_name, fid, force_refresh=force_refresh
            )
            if should_skip:
                skipped.append({"fixture_id": fid, "reason": skip_reason or "cached"})
                checkpoint.setdefault("skipped_ids", [])
                if fid not in checkpoint["skipped_ids"]:
                    checkpoint["skipped_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                continue

            attempted += 1
            try:
                extracted = self.extractor.collect_and_extract(candidate)
                extracted_league = (extracted.extracted_fields.get("league_season") or {}).get(
                    "league_name"
                )
                if not self.config.is_allowed_league(extracted_league):
                    skipped.append({"fixture_id": fid, "reason": "league_not_allowed"})
                    continue
                raw_path, _, _ = self.storage.save_raw(
                    provider=extracted.provider,
                    fixture_id=extracted.fixture_id,
                    raw_payload=extracted.raw_payload,
                    source_url=extracted.source_url,
                    fetched_at_utc=extracted.fetched_at_utc,
                )
                existing_entry = self.storage.get_index_entry(
                    extracted.provider, extracted.fixture_id
                )
                existing_collected = (
                    existing_entry.get("collected_at_utc") if existing_entry else None
                )
                record = self.normalizer.normalize(
                    extracted=extracted,
                    raw_path=str(raw_path),
                    existing_collected_at_utc=existing_collected,
                )
                self.storage.save_normalized(record)
                processed_records.append(record)
                consecutive_failures = 0

                checkpoint.setdefault("completed_ids", [])
                if fid not in checkpoint["completed_ids"]:
                    checkpoint["completed_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                logger.info(
                    "Collected fixture %s (%s) status=%s missing=%d",
                    record.fixture_id,
                    record.match_identity.get("match_name") or "unknown",
                    record.collection_status,
                    len(record.missing_fields),
                )
            except (AccessBlockedError, SessionExpiredError) as exc:
                err_msg = str(exc)
                logger.error("Stopping batch due to access/auth block on %s: %s", fid, err_msg)
                errors.append({"fixture_id": fid, "error": err_msg, "fatal_block": True})
                if save_failed_records:
                    failed_rec = self.normalizer.build_failed_record(
                        self.provider.provider_name, fid, candidate.url, err_msg
                    )
                    self.storage.save_normalized(failed_rec)
                    processed_records.append(failed_rec)
                checkpoint.setdefault("failed_ids", [])
                if fid not in checkpoint["failed_ids"]:
                    checkpoint["failed_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                aborted_reason = err_msg
                break
            except (EndpointNotAvailableError, TransientRequestError, ValueError, json.JSONDecodeError) as exc:
                err_msg = str(exc)
                logger.warning("Failed fixture %s: %s", fid, err_msg)
                errors.append({"fixture_id": fid, "error": err_msg, "fatal_block": False})
                if save_failed_records:
                    failed_rec = self.normalizer.build_failed_record(
                        self.provider.provider_name, fid, candidate.url, err_msg
                    )
                    self.storage.save_normalized(failed_rec)
                    processed_records.append(failed_rec)
                checkpoint.setdefault("failed_ids", [])
                if fid not in checkpoint["failed_ids"]:
                    checkpoint["failed_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                if isinstance(exc, TransientRequestError):
                    # Only transient errors (timeouts, 5xx) suggest a strained site; a bad ID (404) does not.
                    retry_candidates.append(candidate)
                    consecutive_failures += 1
                if failure_limit and consecutive_failures >= failure_limit:
                    aborted_reason = (
                        f"{consecutive_failures} fixtures failed in a row on transient errors; "
                        "stopping to avoid straining the site."
                    )
                    logger.error(aborted_reason)
                    break

        return {
            "run_id": effective_run_id,
            "attempted": attempted,
            "processed_count": len(processed_records),
            "skipped": skipped,
            "errors": errors,
            "aborted_reason": aborted_reason,
            "records": [r.to_dict() for r in processed_records],
            "_retry_candidates": retry_candidates,
        }

    def collect_by_date(
        self,
        date_str: str,
        max_matches: int | None = None,
        listing_file: Path | None = None,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        """Discover fixtures for a date (or local listing file) and collect details."""
        if listing_file is not None:
            payload = json.loads(listing_file.read_text(encoding="utf-8"))
            if hasattr(self.provider, "discover_from_local_listing"):
                candidates = self.provider.discover_from_local_listing(
                    payload, source_label=str(listing_file)
                )
            else:
                raise DiscoveryUnavailableError("Provider does not support local listing files.")
            candidates, _ = self._filter_candidates_by_allowed_leagues(candidates)
            if max_matches is not None:
                candidates = candidates[:max_matches]
        else:
            candidates = self.provider.discover_by_date(date_str, max_matches=max_matches)
            candidates, _ = self._filter_candidates_by_allowed_leagues(candidates)
        return self.collect_candidates(
            candidates, run_id=f"date_{date_str}", force_refresh=force_refresh
        )

    def collect_by_league_date(
        self,
        league: str,
        date_str: str,
        max_matches: int | None = None,
        listing_file: Path | None = None,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        """Discover fixtures for a league and date and collect details."""
        if listing_file is not None:
            payload = json.loads(listing_file.read_text(encoding="utf-8"))
            candidates = self.provider.discover_from_local_listing(
                payload, source_label=str(listing_file)
            )
            needle = league.strip().lower()
            candidates = [
                c
                for c in candidates
                if (c.league_id and str(c.league_id).lower() == needle)
                or (c.league_name and needle in c.league_name.lower())
            ]
            candidates, _ = self._filter_candidates_by_allowed_leagues(candidates)
            if max_matches is not None:
                candidates = candidates[:max_matches]
        else:
            candidates = self.provider.discover_by_league_date(
                league, date_str, max_matches=max_matches
            )
            candidates, _ = self._filter_candidates_by_allowed_leagues(candidates)
        return self.collect_candidates(
            candidates,
            run_id=f"league_{league}_{date_str}",
            force_refresh=force_refresh,
        )

    def collect_fixtures(
        self, fixture_refs: list[str], force_refresh: bool = False
    ) -> dict[str, Any]:
        """Collect one or more fixtures given match IDs or URLs."""
        candidates = [self.provider.resolve_fixture(ref) for ref in fixture_refs]
        return self._collect_prioritized(candidates, run_id=None, force_refresh=force_refresh)

    def _collect_prioritized(
        self, candidates: list[FixtureCandidate], run_id: str | None, force_refresh: bool
    ) -> dict[str, Any]:
        """Collect look-ahead fixtures first, then retry look-ahead fixtures that failed on a transient error once."""
        ordered, tiers = self.prioritize(candidates)
        result = self.collect_candidates(ordered, run_id=run_id, force_refresh=force_refresh)
        retry = [
            c for c in result.pop("_retry_candidates", [])
            if tiers.get(c.fixture_id) == la.IN_WINDOW
        ]
        retried: list[str] = []
        if retry and not result.get("aborted_reason"):
            second = self.collect_candidates(retry, run_id=f"{result['run_id']}_retry", force_refresh=True)
            second.pop("_retry_candidates", None)
            recovered = {r["fixture_id"] for r in second["records"] if r.get("collection_status") != "failed"}
            retried = [c.fixture_id for c in retry]
            result["errors"] = [e for e in result["errors"] if e.get("fixture_id") not in recovered] + second["errors"]
            result["records"] = [r for r in result["records"] if r["fixture_id"] not in recovered] + second["records"]
            result["attempted"] += second["attempted"]
            result["aborted_reason"] = second.get("aborted_reason")
        # Look-ahead readiness of what this run stored: in-window records still missing a required field.
        requirements = load_requirements()
        gaps = {}
        for record in result["records"]:
            kickoff = la.parse_utc((record.get("kickoff_and_status") or {}).get("kickoff_utc"))
            if la.in_window(kickoff, self._now(), self.lookahead_hours):
                missing = unmet_requirements(record, requirements)
                if missing:
                    gaps[record["fixture_id"]] = missing
        result["lookahead"] = {
            "hours": self.lookahead_hours,
            "file": str(self.lookahead_file) if self.lookahead_file else None,
            "in_window": [fid for fid, tier in tiers.items() if tier == la.IN_WINDOW],
            "order": [c.fixture_id for c in ordered],
            "retried": retried,
            "missing_required_fields": gaps,
        }
        return result

    def collect_from_sitemap(
        self, limit: int = 5, sitemap_index: int = 1, force_refresh: bool = False
    ) -> dict[str, Any]:
        """Discover fixtures from FotMob's public match sitemap and collect them."""
        if not hasattr(self.provider, "discover_from_sitemap"):
            raise DiscoveryUnavailableError("Provider does not support sitemap discovery.")
        candidates = self.provider.discover_from_sitemap(
            limit=limit, sitemap_index=sitemap_index
        )
        candidates, _ = self._filter_candidates_by_allowed_leagues(candidates)
        return self._collect_prioritized(
            candidates, run_id=f"sitemap_{sitemap_index}", force_refresh=force_refresh
        )

    def ingest_raw_file(
        self, raw_file: Path, fixture_id: str | None = None, source_url: str | None = None
    ) -> NormalizedFixtureRecord:
        """Normalize and store an already-retrieved raw JSON (or raw envelope) file."""
        loaded = json.loads(raw_file.read_text(encoding="utf-8"))
        if isinstance(loaded, dict) and "payload" in loaded and "fixture_id" in loaded:
            raw_payload = loaded["payload"]
            resolved_id = fixture_id or str(loaded["fixture_id"])
            resolved_url = source_url or loaded.get("source_url")
            fetched_at = loaded.get("fetched_at_utc")
        else:
            raw_payload = loaded
            resolved_id = fixture_id or raw_file.stem.removeprefix("match_")
            resolved_url = source_url
            fetched_at = None

        extracted = self.extractor.extract_from_raw(
            raw_payload=raw_payload,
            fixture_id=resolved_id,
            source_url=resolved_url or str(raw_file),
            access_method="local_raw_file",
            fetched_at_utc=fetched_at,
        )
        extracted_league = (extracted.extracted_fields.get("league_season") or {}).get(
            "league_name"
        )
        if not self.config.is_allowed_league(extracted_league):
            raise LeagueNotAllowedError(
                f"Fixture {resolved_id!r} belongs to disallowed league {extracted_league!r}. "
                f"Allowed leagues: {', '.join(self.config.allowed_leagues)}"
            )
        raw_path, _, _ = self.storage.save_raw(
            provider=extracted.provider,
            fixture_id=extracted.fixture_id,
            raw_payload=extracted.raw_payload,
            source_url=extracted.source_url,
            fetched_at_utc=extracted.fetched_at_utc,
        )
        existing_entry = self.storage.get_index_entry(extracted.provider, extracted.fixture_id)
        record = self.normalizer.normalize(
            extracted=extracted,
            raw_path=str(raw_path),
            existing_collected_at_utc=(
                existing_entry.get("collected_at_utc") if existing_entry else None
            ),
        )
        self.storage.save_normalized(record)
        return record

    def update_collected_fixtures(
        self,
        stale_only: bool = True,
        max_fixtures: int | None = None,
    ) -> dict[str, Any]:
        """Re-collect stored fixtures, most useful first.

        Order: fixtures kicking off within the look-ahead, then stored records that miss a field their phase
        requires (for example a match stored before kickoff that has finished since, so its post-match statistics
        are due), then stale or failed ones. With ``stale_only`` a fresh record is skipped unless it is in the
        look-ahead and misses a required field, or misses a required field and its phase changed since it was stored.
        """
        index = self.storage.load_index()
        requirements = load_requirements()
        now = self._now()
        ranked: list[tuple[int, str, FixtureCandidate]] = []
        for entry in index.get("fixtures", {}).values():
            if entry.get("provider") != self.provider.provider_name:
                continue
            fid = entry.get("fixture_id")
            if not fid:
                continue
            record = self._load_record(fid)
            kickoff = la.parse_utc(entry.get("kickoff_utc"))
            window = la.in_window(kickoff, now, self.lookahead_hours)
            missing = unmet_requirements(record, requirements) if record else ["record"]
            phase_due = bool(
                record
                and record_phase(record) == "pre_match"
                and kickoff is not None
                and kickoff + timedelta(hours=3) < now
            )
            if stale_only:
                should_skip, _ = self.storage.should_skip_fixture(
                    self.provider.provider_name, fid, force_refresh=False
                )
                if should_skip and not ((window and missing) or phase_due):
                    continue
            src_url = entry.get("source_url")
            if isinstance(src_url, str) and src_url.startswith(("http://", "https://")):
                ref = src_url
            elif isinstance(src_url, str) and Path(src_url).exists():
                # Local raw file record: re-ingest locally rather than requesting HTTP
                self.ingest_raw_file(Path(src_url), fixture_id=fid)
                continue
            else:
                ref = fid
            rank = 0 if window else (1 if (missing or phase_due) else 2)
            ranked.append((rank, entry.get("kickoff_utc") or "", self.provider.resolve_fixture(ref)))

        ranked.sort(key=lambda item: (item[0], item[1]))
        candidates = [candidate for _, _, candidate in ranked]
        if max_fixtures is not None:
            candidates = candidates[:max_fixtures]
        result = self.collect_candidates(
            candidates, run_id="update_fixtures", force_refresh=True
        )
        result.pop("_retry_candidates", None)
        return result

    def _load_record(self, fixture_id: str) -> dict[str, Any] | None:
        path = self.storage.normalized_path(self.provider.provider_name, fixture_id)
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def renormalize_stored(self) -> dict[str, Any]:
        """Re-extract every stored raw payload with the current rules; makes no request."""
        index = self.storage.load_index()
        updated: list[str] = []
        skipped: list[dict[str, str]] = []
        for entry in index.get("fixtures", {}).values():
            if entry.get("provider") != self.provider.provider_name:
                continue
            fid = entry.get("fixture_id")
            envelope = self.storage.load_raw_envelope(self.provider.provider_name, fid) if fid else None
            if not envelope or "payload" not in envelope:
                skipped.append({"fixture_id": str(fid), "reason": "no_raw_payload"})
                continue
            extracted = self.extractor.extract_from_raw(
                raw_payload=envelope["payload"],
                fixture_id=fid,
                source_url=envelope.get("source_url") or entry.get("source_url"),
                access_method="stored_raw_payload",
                fetched_at_utc=envelope.get("fetched_at_utc"),
            )
            record = self.normalizer.normalize(
                extracted=extracted,
                raw_path=str(self.storage.raw_path(self.provider.provider_name, fid).as_posix()),
                existing_collected_at_utc=entry.get("collected_at_utc"),
            )
            self.storage.save_normalized(record)
            updated.append(fid)
        return {"renormalized": updated, "skipped": skipped}

    def generate_coverage_report(
        self,
        run_errors: list[dict[str, Any]] | None = None,
        stem: str = "coverage_report",
    ) -> tuple[dict[str, Any], Path, Path]:
        """Generate and save coverage report across all normalized records."""
        records = self.storage.load_all_normalized(provider=self.provider.provider_name)
        caps = self.provider.capabilities()
        limitations = [
            f"Provider: {caps.get('provider')} | Official API: {caps.get('official_api')} | Official Auth: {caps.get('official_auth')}",
            caps.get("terms_of_use_restriction", ""),
            "robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.",
            "Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.",
        ]
        report = self.reporter.build_report(
            records=records,
            run_errors=run_errors,
            limitations=[line for line in limitations if line],
            lookahead=self.lookahead_fixtures() if self.lookahead_file else None,
            lookahead_hours=self.lookahead_hours,
            now=self._now(),
        )
        json_path, md_path = self.reporter.write_report(
            report, self.config.reports_dir, stem=stem
        )
        return report, json_path, md_path
