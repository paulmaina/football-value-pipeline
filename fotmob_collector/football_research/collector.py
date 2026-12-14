"""High-level collection pipeline orchestrator."""

from __future__ import annotations

import json
import logging
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .auth import SessionExpiredError, SessionManager
from .config import CollectorConfig
from .extraction import MatchResearchExtractor
from . import automation as au
from . import lookahead as la
from .http_client import (
    AccessBlockedError,
    EndpointNotAvailableError,
    PoliteHttpClient,
    TransientRequestError,
)
from . import leagues as lg
from . import features as ft
from . import team_aliases as ta
from . import timing as tm
from . import progress as pg
from .models import FixtureCandidate, NormalizedFixtureRecord, utc_now_iso
from .normalization import SCHEMA_VERSION as RECORD_SCHEMA
from .normalization import DataNormalizer, compute_raw_sha256, is_record_stale, record_phase, unmet_requirements
from .providers import DiscoveryUnavailableError, ResearchProvider, get_provider
from .reporting import CoverageReporter, load_requirements
from .storage import ResearchStorage

logger = logging.getLogger("football_research.collector")


WALL_CLOCK_REASON = "Wall-clock cap reached; no further fetch started."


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
        # Wall-clock cap (``time.monotonic()`` value): no new fetch starts after it (the forecast run's FotMob step).
        self.stop_at: float | None = None
        # Live progress lines on stderr (8 Dec 2026); off unless the CLI enables it, so the JSON on stdout is untouched.
        self.progress = pg.Progress(requests=self._requests_made, budget=lambda: self.config.max_requests_per_run)

    def _requests_made(self) -> int | None:
        made = getattr(self.http_client, "requests_made", None)
        return made if isinstance(made, int) else None

    def past_wall_clock(self) -> bool:
        return self.stop_at is not None and time.monotonic() >= self.stop_at

    def budget_reached(self) -> bool:
        """The run used its whole request budget (a normal end for the top-up, not a block)."""
        client = self.http_client
        return client is not None and client.requests_made >= self.config.max_requests_per_run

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
        """Check a candidate when discovery already provided its league (name or FotMob league ID)."""
        if candidate.league_name is None and candidate.league_id is None:
            return True
        return self.config.is_allowed_league(candidate.league_name, candidate.league_id)

    def _extracted_league_allowed(self, extracted: Any) -> bool:
        league = extracted.extracted_fields.get("league_season") or {}
        return self.config.is_allowed_league(
            league.get("league_name"), league.get("league_id"), league.get("parent_league_id")
        )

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
        initial_failures: int = 0,
        phase: str = "fixture",
    ) -> dict[str, Any]:
        """Collect, normalize, and store a list of FixtureCandidates with checkpoints.

        ``phase`` names the batch in the progress lines (capture, finished, ...).

        ``initial_failures`` carries failed fixtures in a row over from an earlier batch (the backfill runs one
        league-season after another), so "3 failed in a row" counts across batches; the result's
        ``consecutive_failures`` is the count at the end of this batch.
        """
        effective_run_id = run_id or (
            f"run_{utc_now_iso().replace(':', '').replace('-', '')}_{uuid.uuid4().hex[:8]}"
        )
        checkpoint = self.storage.load_checkpoint(effective_run_id)
        already_done = set(checkpoint.get("completed_ids", []))

        processed_records: list[NormalizedFixtureRecord] = []
        errors: list[dict[str, Any]] = []
        served_other: list[dict[str, Any]] = []
        skipped: list[dict[str, str]] = []
        seen_ids: set[str] = set()
        attempted = 0
        aborted_reason: str | None = None
        consecutive_failures = max(0, int(initial_failures or 0))
        failure_limit = max(0, int(self.config.max_consecutive_failures or 0))
        retry_candidates: list[FixtureCandidate] = []
        total = len(candidates)

        for n, candidate in enumerate(candidates, 1):
            fid = candidate.fixture_id
            if fid in seen_ids:
                skipped.append({"fixture_id": fid, "reason": "duplicate_in_batch"})
                self._report(phase, n, total, candidate, "skipped: duplicate in this batch", "skipped")
                continue
            seen_ids.add(fid)

            if not self._candidate_league_allowed(candidate):
                skipped.append({"fixture_id": fid, "reason": "league_not_allowed"})
                self._report(phase, n, total, candidate, "skipped: league not allowed", "skipped")
                continue

            if fid in already_done and not force_refresh:
                skipped.append({"fixture_id": fid, "reason": "checkpoint_already_completed"})
                self._report(phase, n, total, candidate, "already done in this checkpoint", "already")
                continue

            should_skip, skip_reason = self.storage.should_skip_fixture(
                self.provider.provider_name, fid, force_refresh=force_refresh
            )
            if should_skip:
                self._report(phase, n, total, candidate, f"already fresh ({skip_reason or 'cached'})", "already")
                skipped.append({"fixture_id": fid, "reason": skip_reason or "cached"})
                checkpoint.setdefault("skipped_ids", [])
                if fid not in checkpoint["skipped_ids"]:
                    checkpoint["skipped_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                continue

            if self.past_wall_clock():
                aborted_reason = WALL_CLOCK_REASON
                logger.warning(aborted_reason)
                self.progress.note(f"{phase}: wall-clock cap reached; {total - n + 1} of {total} not started")
                break
            attempted += 1
            try:
                extracted = self.extractor.collect_and_extract(candidate)
                if extracted.served_match_id is None:
                    raise ValueError(f"The page for match {fid} carries no general.matchId, so it cannot be verified.")
                if extracted.served_match_id != fid:
                    # Never accepted as the match requested, never counted, never retried in this run.
                    served_other.append(self._handle_served_other_match(candidate, extracted))
                    consecutive_failures = 0  # the site answered; this is not strain
                    self._report(phase, n, total, candidate,
                                 f"skipped: FotMob served match {extracted.served_match_id} instead", "skipped")
                    continue
                if not self._extracted_league_allowed(extracted):
                    skipped.append({"fixture_id": fid, "reason": "league_not_allowed"})
                    self._report(phase, n, total, candidate, "skipped: league not allowed", "skipped")
                    continue
                record = self._store_extracted(extracted)
                processed_records.append(record)
                consecutive_failures = 0

                checkpoint.setdefault("completed_ids", [])
                if fid not in checkpoint["completed_ids"]:
                    checkpoint["completed_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                self._report(phase, n, total, candidate, *self._stored_outcome(record), record=record)
                # The progress line above says the same, so the log line drops to debug while progress is on.
                (logger.debug if self.progress.enabled else logger.info)(
                    "Collected fixture %s (%s) status=%s missing=%d",
                    record.fixture_id,
                    record.match_identity.get("match_name") or "unknown",
                    record.collection_status,
                    len(record.missing_fields),
                )
            except (AccessBlockedError, SessionExpiredError) as exc:
                err_msg = str(exc)
                logger.error("Stopping batch due to access/auth block on %s: %s", fid, err_msg)
                self._report(phase, n, total, candidate,
                             ("stopped: request budget reached" if self.budget_reached() else f"failed: blocked: {err_msg}"),
                             "budget" if self.budget_reached() else "failed")
                errors.append({"fixture_id": fid, "error": err_msg, "fatal_block": True})
                if save_failed_records:
                    self._record_failure(candidate, err_msg, processed_records, errors[-1])
                checkpoint.setdefault("failed_ids", [])
                if fid not in checkpoint["failed_ids"]:
                    checkpoint["failed_ids"].append(fid)
                self.storage.save_checkpoint(checkpoint)
                aborted_reason = err_msg
                break
            except (EndpointNotAvailableError, TransientRequestError, ValueError, json.JSONDecodeError) as exc:
                err_msg = str(exc)
                logger.warning("Failed fixture %s: %s", fid, err_msg)
                self._report(phase, n, total, candidate, f"failed: {err_msg}", "failed")
                errors.append({"fixture_id": fid, "error": err_msg, "fatal_block": False})
                if save_failed_records:
                    self._record_failure(candidate, err_msg, processed_records, errors[-1])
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
            "served_other_match": served_other,
            "aborted_reason": aborted_reason,
            "consecutive_failures": consecutive_failures,
            "records": [r.to_dict() for r in processed_records],
            "_retry_candidates": retry_candidates,
        }

    def _report(self, phase: str, n: int, total: int, candidate: FixtureCandidate, outcome: str, category: str,
                record: Any = None) -> None:
        """One progress line for one match (``progress.Progress.step``), described from the candidate or the record."""
        if record is not None and not isinstance(record, dict):
            record = record.to_dict()
        record = record or {}
        teams = record.get("teams") or {}
        league = (record.get("league_season") or {}).get("league_key") or candidate.league_name
        kickoff = candidate.kickoff_utc or (record.get("kickoff_and_status") or {}).get("kickoff_utc")
        self.progress.step(phase, outcome, n=n, total=total, league=league, ref=candidate.fixture_id,
                           home=candidate.home_team or (teams.get("home") or {}).get("name"),
                           away=candidate.away_team or (teams.get("away") or {}).get("name"),
                           kickoff=kickoff or "", category=category)

    @staticmethod
    def _stored_outcome(record: NormalizedFixtureRecord) -> tuple[str, str]:
        """(outcome, category) for a stored record: a pre-kickoff capture with its lineup's status, else stored."""
        data = record.to_dict()
        if (data.get("field_timing") or {}).get("captured_before_kickoff"):
            lineup = tm.lineup_status(data.get("lineups_and_formations"))
            return f"captured, lineup {lineup or 'not out yet'}", "captured"
        return f"stored ({data.get('collection_status') or 'unknown'})", "stored"

    def _record_failure(self, candidate: FixtureCandidate, err_msg: str, processed: list[NormalizedFixtureRecord],
                        error: dict[str, Any]) -> None:
        """Store a failed record, unless a usable record of the fixture is already stored.

        The stored records are the backup of the collected dataset (Paul, decision 2, 1 Dec 2026): a failed re-fetch
        (FotMob unreachable, a timeout) never replaces a good record; the error is reported and the record kept.
        """
        stored = self.storage.load_normalized(self.provider.provider_name, candidate.fixture_id)
        if stored and stored.get("collection_status") != "failed":
            error["kept_stored_record"] = True
            return
        failed_rec = self.normalizer.build_failed_record(
            self.provider.provider_name, candidate.fixture_id, candidate.url, err_msg
        )
        self.storage.save_normalized(failed_rec)
        processed.append(failed_rec)

    def _store_extracted(self, extracted: Any) -> NormalizedFixtureRecord:
        """Save the raw page and its normalised record under the page's own match ID.

        A page captured before kickoff also appends its absences and lineup to the prematch captures
        (``timing.append_prematch``) when ``config.features_dir`` is set.
        """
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
            raw_path=raw_path.as_posix() if raw_path is not None else None,
            existing_collected_at_utc=existing_entry.get("collected_at_utc") if existing_entry else None,
        )
        self.storage.save_normalized(record)
        if self.config.features_dir is not None:
            entry = tm.prematch_entry(record.to_dict())
            if entry is not None:
                tm.append_prematch(self.config.features_dir, entry)
        return record

    def _handle_served_other_match(self, candidate: FixtureCandidate, extracted: Any) -> dict[str, Any]:
        """Asking for one match served another: note it, and keep the served page only if it is worth keeping.

        The served page is kept, under its own ID, only when it is a finished match in one of our competitions
        (by number, ``league_season.league_key``); an unfinished page or another competition's is discarded. The
        requested match gets nothing: no record, no checkpoint completion, no coverage or probe count.
        """
        status = extracted.extracted_fields.get("kickoff_and_status") or {}
        league = extracted.extracted_fields.get("league_season") or {}
        finished = status.get("finished") is True and not status.get("cancelled")
        league_key = league.get("league_key")
        if not finished:
            action = "discarded_unfinished"
        elif not league_key:
            action = "discarded_other_competition"
        else:
            action = "kept_under_own_id"
            self._store_extracted(extracted)
        note = {
            "provider": self.provider.provider_name,
            "requested_id": candidate.fixture_id,
            "served_id": extracted.served_match_id,
            "served_kickoff_utc": status.get("kickoff_utc"),
            "served_finished": finished,
            "served_league_key": league_key,
            "action": action,
            "source_url": extracted.source_url,
            "recorded_at_utc": utc_now_iso(),
        }
        self.storage.record_served_other_match(self.provider.provider_name, note)
        logger.warning(
            "Asked for match %s, served %s (kickoff %s): served_other_match, %s",
            candidate.fixture_id, extracted.served_match_id, status.get("kickoff_utc"), action,
        )
        return note

    # ----- league seasons (collect-league, top-up) -------------------------------------------------------

    @staticmethod
    def league_checkpoint_id(league_key: str, season: str) -> str:
        return f"league_{league_key}_{season.replace('/', '-')}"

    def league_season_fixtures(self, league: lg.FotMobLeague, season: str, refresh: bool = False) -> tuple[dict[str, Any], bool]:
        """The league-season checkpoint with its fixture list, fetched only when needed; returns (checkpoint, fetched).

        The stored list (``data/checkpoints/league_<key>_<season>.json``) is reused while every listed match is
        finished, cancelled or postponed (a past season) or it is younger than the stale threshold; otherwise the
        league page is read again (one request, two if the first ``?season=`` format is not honoured).
        """
        run_id = self.league_checkpoint_id(league.key, season)
        checkpoint = self.storage.load_checkpoint(run_id)
        listing = checkpoint.get("fixture_list")
        if isinstance(listing, list) and listing and not refresh:
            settled = all(m.get("finished") or m.get("cancelled") or m.get("postponed") for m in listing)
            fresh = not is_record_stale(str(checkpoint.get("list_fetched_at_utc") or ""), self.config.stale_after_hours,
                                        now=self._now())
            if settled or fresh:
                return checkpoint, False
        if not hasattr(self.provider, "fetch_league_season"):
            raise DiscoveryUnavailableError("Provider does not support league-season fixture lists.")
        fetched = self.provider.fetch_league_season(league, season)
        return self.store_league_list(league, season, fetched), True

    def store_league_list(self, league: lg.FotMobLeague, season: str, fetched: dict[str, Any]) -> dict[str, Any]:
        """Save a fixture list just read into its league-season checkpoint (completions and failures kept)."""
        checkpoint = self.storage.load_checkpoint(self.league_checkpoint_id(league.key, season))
        checkpoint.update(
            {
                "league_key": league.key,
                "fotmob_league_id": league.fotmob_id,
                "league_name": fetched.get("league_name"),
                "season": season,
                "list_fetched_at_utc": self._now().strftime("%Y-%m-%dT%H:%M:%SZ"),  # the clock the staleness check reads
                "list_source_url": fetched.get("source_url"),
                "season_param": fetched.get("season_param"),
                "fixture_list": fetched["matches"],
                "excluded_from_list": fetched["excluded"],
            }
        )
        self.storage.save_checkpoint(checkpoint)
        return checkpoint

    def _league_candidate(self, league: lg.FotMobLeague, season: str, entry: dict[str, Any],
                          source: str | None) -> FixtureCandidate:
        return FixtureCandidate(
            provider=self.provider.provider_name,
            fixture_id=str(entry["fixture_id"]),
            url=entry.get("url"),
            league_id=str(league.fotmob_id),
            league_name=league.fotmob_name,
            season=season,
            kickoff_utc=entry.get("kickoff_utc"),
            home_team=entry.get("home_team"),
            away_team=entry.get("away_team"),
            status=entry.get("status"),
            source_endpoint=source,
        )

    def _stored_complete(self, fixture_id: str, requirements: dict[str, Any]) -> bool:
        """A stored finished match that meets the profile needs no new request."""
        record = self._load_record(fixture_id)
        return bool(record) and record_phase(record) == "post_match" and not unmet_requirements(record, requirements)

    def collect_league(
        self,
        league_key: str,
        season: str,
        limit: int | None = None,
        finished_only: bool = False,
        profile: str = "backfill",
        force_refresh: bool = False,
        initial_failures: int = 0,
        save_failed_records: bool = True,
        phase: str = "match",
    ) -> dict[str, Any]:
        """Collect one league's matches in one season from its public fixtures page, oldest first.

        The fixture list is stored in the league-season checkpoint, so a later run resumes where this one stopped:
        matches the checkpoint completed, or stored finished matches that already meet ``profile``, are skipped
        (unless ``force_refresh``). ``limit`` caps the matches fetched in this run. Without ``save_failed_records``
        (the backfill) a failed fetch is left in the checkpoint's ``failed_ids`` only, never stored as a record.
        """
        league = lg.get_league(league_key)
        lg.parse_season(season)
        requirements = load_requirements(profile=profile)
        checkpoint, list_fetched = self.league_season_fixtures(league, season)
        listing = list(checkpoint.get("fixture_list") or [])
        if list_fetched:
            self.progress.step("fixtures page", f"listed {len(listing)} matches ({season})", league=league.key,
                               category="pages")
        wanted = [m for m in listing if m.get("finished")] if finished_only else listing
        done = set(checkpoint.get("completed_ids") or [])
        pending: list[dict[str, Any]] = []
        already = 0
        for entry in wanted:
            fid = str(entry["fixture_id"])
            if not force_refresh and (fid in done or self._stored_complete(fid, requirements)):
                already += 1
                continue
            pending.append(entry)
        batch = pending[:limit] if limit is not None else pending
        candidates = [self._league_candidate(league, season, e, checkpoint.get("list_source_url")) for e in batch]
        run_id = self.league_checkpoint_id(league.key, season)
        result = self.collect_candidates(candidates, run_id=run_id, force_refresh=force_refresh,
                                         initial_failures=initial_failures, save_failed_records=save_failed_records,
                                         phase=phase)
        result.pop("_retry_candidates", None)
        gaps = {
            r["fixture_id"]: missing
            for r in result["records"]
            if (missing := unmet_requirements(r, requirements))
        }
        stored_now = {r["fixture_id"] for r in result["records"] if r.get("collection_status") != "failed"}
        result["league"] = {
            "key": league.key,
            "fotmob_league_id": league.fotmob_id,
            "season": season,
            "list_fetched": list_fetched,
            "listed": len(listing),
            "finished": sum(1 for m in listing if m.get("finished")),
            "excluded_from_list": len(checkpoint.get("excluded_from_list") or []),
            "finished_only": finished_only,
            "already_stored": already,
            "this_run": len(batch),
            "remaining": len(pending) - len([c for c in candidates if c.fixture_id in stored_now]),
        }
        result["profile"] = requirements["profile"]
        result["missing_required_fields"] = gaps
        return result

    # ----- upcoming matches (collect-upcoming, FotMob step 5) ---------------------------------------------

    UPCOMING_RUN_ID = "upcoming"
    # Requests kept back from the budget for retries once the league pages are read.
    UPCOMING_RESERVE = 5

    def collect_upcoming(self, hours: float, league_keys: list[str] | None = None,
                         skip_ids: set[str] | None = None) -> dict[str, Any]:
        """Fetch every match of our competitions that kicks off within the next ``hours`` (pre-kickoff captures).

        Reads each competition's public fixtures page for its current season (one request each, no ``?season=``),
        saves the list in that season's checkpoint, keeps matches not yet started, finished, postponed or cancelled
        whose kickoff is within the window, and fetches them from ``/match/<id>``, soonest first. Each page captured
        before kickoff appends its absences and lineup lists to the prematch captures (``timing.append_prematch``,
        step 4's timing rules); xG and statistics do not exist yet. Matches in ``skip_ids`` (a capture still fresh,
        the forecast run's look-ahead check) are not fetched again. Matches the request budget cannot reach are
        listed as ``deferred``; no page or match is requested once the wall-clock cap has passed.
        """
        if not 0 < hours <= 48:
            raise ValueError("--hours must be more than 0 and at most 48")
        if not hasattr(self.provider, "fetch_league_current"):
            raise DiscoveryUnavailableError("Provider does not support current-season fixture lists.")
        all_leagues = lg.load_leagues()
        keys = league_keys or list(all_leagues)
        unknown = [key for key in keys if key not in all_leagues]
        if unknown:
            raise lg.LeagueSeasonError(f"Unknown league(s) {', '.join(unknown)}; choose from {', '.join(all_leagues)}")
        skip_ids = set(skip_ids or ())
        now = self._now()
        end = now + timedelta(hours=hours)
        pages: dict[str, dict[str, Any]] = {}
        upcoming: list[tuple[str, lg.FotMobLeague, str, dict[str, Any], str | None]] = []
        skipped_fresh: list[str] = []
        aborted: str | None = None
        self.progress.group(f"fixtures pages: {len(keys)} competitions")
        for n, key in enumerate(keys, 1):
            if self.past_wall_clock():
                aborted = WALL_CLOCK_REASON
                self.progress.note("fixtures pages: wall-clock cap reached")
                break
            league = all_leagues[key]
            try:
                fetched = self.provider.fetch_league_current(league)
            except AccessBlockedError as exc:
                aborted = str(exc)
                pages[key] = {"error": aborted}
                self.progress.step("fixtures page", f"failed: blocked: {aborted}", n=n, total=len(keys), league=key,
                                   category="failed")
                break
            except (lg.LeagueSeasonError, EndpointNotAvailableError, TransientRequestError, ValueError) as exc:
                pages[key] = {"error": str(exc)}
                self.progress.step("fixtures page", f"failed: {exc}", n=n, total=len(keys), league=key,
                                   category="failed")
                continue
            season = fetched["season"]
            self.store_league_list(league, season, fetched)
            in_window = []
            fresh_here = 0
            for entry in fetched["matches"]:
                kickoff = la.parse_utc(entry.get("kickoff_utc"))
                settled = entry.get("finished") or entry.get("cancelled") or entry.get("postponed")
                if kickoff is not None and not settled and now < kickoff <= end:
                    if str(entry["fixture_id"]) in skip_ids:
                        skipped_fresh.append(str(entry["fixture_id"]))
                        fresh_here += 1
                    else:
                        in_window.append(entry)
            pages[key] = {"season": season, "listed": len(fetched["matches"]), "in_window": len(in_window)}
            self.progress.step("fixtures page", f"listed {len(fetched['matches'])} ({season}): {len(in_window)} to "
                               f"capture in the next {hours:g} h, {fresh_here} already fresh", n=n, total=len(keys),
                               league=key, category="pages")
            upcoming.extend((e["kickoff_utc"], league, season, e, fetched.get("source_url")) for e in in_window)
        upcoming.sort(key=lambda item: (item[0], str(item[3]["fixture_id"])))
        candidates = [self._league_candidate(league, season, e, src) for _, league, season, e, src in upcoming]
        deferred: list[str] = []
        budget = self.config.max_requests_per_run
        if self.http_client is not None:
            room = max(0, budget - self.http_client.requests_made - self.UPCOMING_RESERVE)
            deferred = [c.fixture_id for c in candidates[room:]]
            candidates = candidates[:room]
        # A capture is always a new snapshot: start the run's checkpoint afresh and fetch even a fresh record.
        self.storage.save_checkpoint({"run_id": self.UPCOMING_RUN_ID, "completed_ids": [], "failed_ids": [],
                                      "skipped_ids": [], "created_at_utc": utc_now_iso()})
        if deferred:
            self.progress.note(f"capture: {len(deferred)} matches left for the next run (request budget)")
        if aborted is None and candidates:
            self.progress.group(f"capture: {len(candidates)} matches kicking off in the next {hours:g} h")
            # A failed capture is reported, never stored as a record (it has no competition or season to file under).
            result = self.collect_candidates(candidates, run_id=self.UPCOMING_RUN_ID, force_refresh=True,
                                             save_failed_records=False, phase="capture")
            result.pop("_retry_candidates", None)
        else:
            result = {"run_id": self.UPCOMING_RUN_ID, "attempted": 0, "processed_count": 0, "skipped": [],
                      "errors": [], "served_other_match": [], "aborted_reason": aborted, "consecutive_failures": 0,
                      "records": []}
        prematch = [
            r["fixture_id"] for r in result["records"]
            if (r.get("field_timing") or {}).get("captured_before_kickoff")
        ]
        result["upcoming"] = {
            "hours": hours,
            "window_start_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "window_end_utc": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "leagues": pages,
            "in_window": [c.fixture_id for c in candidates] + deferred,
            "fetched": [c.fixture_id for c in candidates] if aborted is None else [],
            "deferred_for_budget": deferred,
            "skipped_fresh": skipped_fresh,
            "prematch_captures": prematch,
        }
        self.progress.endgroup()
        return result

    # ----- weekly top-up (FotMob automated, 3 Dec 2026) ---------------------------------------------------

    TOP_UP_REPORT = "top_up_report"

    def top_up(self, league_keys: list[str] | None = None, plan: dict[str, Any] | None = None,
               config: dict[str, Any] | None = None) -> dict[str, Any]:
        """Collect every finished match of the current season of our competitions that is not stored yet.

        Per competition: its fixtures page for the season FotMob shows by default (one request; the list is saved
        in that season's checkpoint, so the season rollover follows FotMob), then ``collect-league --finished-only``
        for that season and for every older stored season the plan (:func:`automation.top_up_plan`) found a missing
        finished match in, oldest first. Once every listed match of the current season is finished, cancelled or
        postponed, the next season's page is tried too (``?season=``; "not listed yet" until FotMob has it). The
        request budget is set by the caller from the plan; reaching it ends the run normally, with the matches
        left for the next run counted. With the budget left, stored records normalised under an older record schema
        are fetched again (``_refresh_outdated``; plan Phase 10 step 1). Writes ``reports/top_up_report.{json,md}``.
        """
        all_leagues = lg.load_leagues()
        keys = league_keys or list(all_leagues)
        unknown = [key for key in keys if key not in all_leagues]
        if unknown:
            raise lg.LeagueSeasonError(f"Unknown league(s) {', '.join(unknown)}; choose from {', '.join(all_leagues)}")
        config = config or au.load_config()
        started = self._now()
        if plan is None:
            plan = au.top_up_plan(self.storage, self.provider.provider_name, keys, started, config)
        self.progress.start()
        self.progress.plan(
            f"weekly top-up of {len(keys)} competitions: {plan.get('pages', '?')} fixtures pages, "
            f"{plan.get('missing_matches', '?')} finished matches missing, {plan.get('needed', '?')} requests needed; "
            f"{plan.get('note') or 'budget ' + str(self.config.max_requests_per_run)}; no collecting cap (the job's "
            "timeout only)")
        out: dict[str, Any] = {}
        records: list[dict[str, Any]] = []
        errors: list[dict[str, Any]] = []
        served_other: list[dict[str, Any]] = []
        stopped: str | None = None
        failures = 0
        for key in keys:
            league = all_leagues[key]
            entry: dict[str, Any] = {"seasons": {}}
            out[key] = entry
            if stopped:
                entry["not_reached"] = True
                continue
            self.progress.group(f"top-up {key}: fixtures page and finished matches")
            try:
                fetched = self.provider.fetch_league_current(league)
            except AccessBlockedError as exc:
                stopped = str(exc)
                entry["error"] = stopped
                self.progress.step("fixtures page", ("stopped: request budget reached" if self.budget_reached()
                                                     else f"failed: blocked: {stopped}"), league=key, category="failed")
                continue
            except (lg.LeagueSeasonError, EndpointNotAvailableError, TransientRequestError, ValueError) as exc:
                entry["error"] = str(exc)
                self.progress.step("fixtures page", f"failed: {exc}", league=key, category="failed")
                continue
            current = fetched["season"]
            self.store_league_list(league, current, fetched)
            self.progress.step("fixtures page", f"listed {len(fetched['matches'])} matches ({current}, current)",
                               league=key, category="pages")
            entry["current_season"] = current
            seasons = set((plan.get("leagues", {}).get(key) or {}).get("seasons") or {}) | {current}
            if all(m.get("finished") or m.get("cancelled") or m.get("postponed") for m in fetched["matches"]):
                following = au.next_season(current)
                try:
                    self.store_league_list(league, following, self.provider.fetch_league_season(league, following))
                    seasons.add(following)
                    entry["next_season"] = {"season": following, "listed": True}
                    self.progress.step("fixtures page", f"next season {following} listed", league=key, category="pages")
                except AccessBlockedError as exc:
                    stopped = str(exc)
                    entry["next_season"] = {"season": following, "error": stopped}
                    self.progress.step("fixtures page", f"next season {following}: failed: blocked: {stopped}",
                                       league=key, category="failed")
                    continue
                except (lg.LeagueSeasonError, EndpointNotAvailableError, TransientRequestError, ValueError) as exc:
                    entry["next_season"] = {"season": following, "listed": False, "note": str(exc)}
                    self.progress.step("fixtures page", f"next season {following}: not listed yet", league=key,
                                       category="pages")
            for season in sorted(seasons, key=lg.parse_season):
                try:
                    result = self.collect_league(key, season, finished_only=True, profile=au.TOP_UP_PROFILE,
                                                 initial_failures=failures, phase=f"finished {season}")
                except AccessBlockedError as exc:
                    stopped = str(exc)
                    entry["seasons"][season] = {"error": stopped}
                    break
                except (lg.LeagueSeasonError, EndpointNotAvailableError, TransientRequestError, ValueError) as exc:
                    entry["seasons"][season] = {"error": str(exc)}
                    continue
                failures = result.get("consecutive_failures", 0)
                records.extend(result["records"])
                errors.extend(result["errors"])
                served_other.extend(result["served_other_match"])
                summary = result["league"]
                entry["seasons"][season] = {k: summary[k] for k in ("listed", "finished", "already_stored",
                                                                     "this_run", "remaining")}
                entry["seasons"][season]["stored_now"] = sum(
                    1 for r in result["records"] if r.get("collection_status") != "failed")
                if result.get("aborted_reason"):
                    stopped = result["aborted_reason"]
                    break
        self.progress.endgroup()
        outdated = self._refresh_outdated(keys, started, config) if not stopped else {
            "found": len(self.outdated_records(keys, started, config)), "fetched": [], "refreshed": 0, "left": None,
            "note": "not reached"}
        if outdated.get("result"):
            result = outdated.pop("result")
            records.extend(result["records"])
            errors.extend(result["errors"])
            served_other.extend(result["served_other_match"])
            if result.get("aborted_reason"):
                stopped = result["aborted_reason"]
        budget_stop = bool(stopped) and self.budget_reached()
        left = sum(s.get("remaining", 0) for e in out.values() for s in e["seasons"].values())
        report = {
            "generated_at_utc": utc_now_iso(),
            "started_at_utc": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "budget": {k: plan[k] for k in ("needed", "margin", "default_budget", "hard_cap", "budget", "override",
                                             "capped", "note") if k in plan},
            "requests_made": self.http_client.requests_made if self.http_client is not None else None,
            "stored_now": sum(1 for r in records if r.get("collection_status") != "failed"),
            "left_for_next_run": left,
            "stopped": stopped,
            "budget_reached": budget_stop,
            "leagues": out,
            "outdated_records": outdated,
        }
        self._write_top_up_report(report)
        self.progress.close(
            pg.stop_reason(stopped, budget_reached=budget_stop, wall_clock_reason=WALL_CLOCK_REASON),
            "; ".join(x for x in (f"{left} matches left for the next run" if left else "",
                                  "" if budget_stop or not stopped else str(stopped)) if x) or None)
        return {
            "top_up": report,
            "aborted_reason": None if budget_stop else stopped,
            "errors": errors,
            "served_other_match": served_other,
            "records": records,
        }

    # Requests kept back from the budget once the missing matches are collected (retries, robots.txt).
    OUTDATED_RESERVE = 5
    OUTDATED_RUN_ID = "top_up_outdated"

    def outdated_records(self, league_keys: list[str], now: datetime, config: dict[str, Any]) -> list[dict[str, Any]]:
        """Index entries of usable stored records of a match already played whose record schema is older than the
        extractor's (plan Phase 10 step 1), newest kickoff first. Their raw page is not at hand in a workflow run, so
        only fetching the match again brings them up to date."""
        cutoff = now - timedelta(minutes=float(config["top_up"]["finished_after_minutes"]))
        wanted = set(league_keys)
        found = []
        for entry in self.storage.load_index().get("fixtures", {}).values():
            if (entry.get("provider") != self.provider.provider_name or entry.get("league_key") not in wanted
                    or entry.get("collection_status") == "failed" or entry.get("schema_version") == RECORD_SCHEMA):
                continue
            kickoff = la.parse_utc(entry.get("kickoff_utc"))
            if kickoff is not None and kickoff <= cutoff:
                found.append(entry)
        found.sort(key=lambda e: (e.get("kickoff_utc") or "", str(e.get("fixture_id"))), reverse=True)
        return found

    def _refresh_outdated(self, league_keys: list[str], now: datetime, config: dict[str, Any]) -> dict[str, Any]:
        """Fetch outdated stored records again (``outdated_records``) with the budget left after the missing matches,
        never more than ``top_up.outdated_refresh_max``; they never raise the budget. A failed fetch keeps the stored
        record."""
        entries = self.outdated_records(league_keys, now, config)
        limit = int(config["top_up"].get("outdated_refresh_max", 0) or 0)
        room = limit
        if self.http_client is not None:
            room = min(limit, max(0, self.config.max_requests_per_run - self.http_client.requests_made
                                  - self.OUTDATED_RESERVE))
        batch = entries[:room]
        out: dict[str, Any] = {"record_schema": RECORD_SCHEMA, "found": len(entries), "fetched": [],
                               "refreshed": 0, "left": len(entries) - len(batch), "limit": limit}
        if not batch:
            return out
        candidates = [FixtureCandidate(provider=self.provider.provider_name, fixture_id=str(e["fixture_id"]),
                                       url=lg.match_url(str(e["fixture_id"])), season=e.get("season"),
                                       kickoff_utc=e.get("kickoff_utc"), source_endpoint=self.OUTDATED_RUN_ID)
                      for e in batch]
        self.storage.save_checkpoint({"run_id": self.OUTDATED_RUN_ID, "completed_ids": [], "failed_ids": [],
                                      "skipped_ids": [], "created_at_utc": utc_now_iso()})
        self.progress.group(f"top-up: {len(candidates)} stored records on an older schema, fetched again")
        result = self.collect_candidates(candidates, run_id=self.OUTDATED_RUN_ID, force_refresh=True,
                                         save_failed_records=False, phase="older schema")
        self.progress.endgroup()
        result.pop("_retry_candidates", None)
        refreshed = [r["fixture_id"] for r in result["records"] if r.get("schema_version") == RECORD_SCHEMA]
        out.update(fetched=[c.fixture_id for c in candidates], refreshed=len(refreshed),
                   left=len(entries) - len(refreshed), result=result)
        return out

    def _write_top_up_report(self, report: dict[str, Any]) -> None:
        folder = self.config.reports_dir
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{self.TOP_UP_REPORT}.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        budget = report["budget"]
        lines = [
            "# FotMob weekly top-up",
            "",
            "FotMob automated (Paul, 3 Dec 2026): every finished match of the current season of the competitions in league_registry.py "
            "not stored yet, resumed from the league-season checkpoints. Written by the latest top-up run.",
            "",
            f"- Run: started `{report['started_at_utc']}`",
            f"- Budget: {budget.get('note', '')}" + (" (**override**)" if budget.get("override") else ""),
            f"- Requests made: `{report['requests_made']}`; matches stored: `{report['stored_now']}`; "
            f"left for the next run: `{report['left_for_next_run']}`",
            f"- Stopped: {report['stopped'] or 'no'}" + (" (request budget reached)" if report["budget_reached"] else ""),
        ]
        outdated = report.get("outdated_records") or {}
        if outdated:
            lines.append(
                f"- Stored records on an older schema (fetched again with the budget left, at most "
                f"{outdated.get('limit', 0)} a run): found `{outdated.get('found')}`, refreshed "
                f"`{outdated.get('refreshed')}`, left `{outdated.get('left')}`"
                + (f" ({outdated['note']})" if outdated.get("note") else ""))
        lines += [
            "",
            "| Competition | Season | Listed | Finished | Already stored | Fetched | Stored now | Left | Note |",
            "|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
        for key, entry in report["leagues"].items():
            notes = []
            if entry.get("error"):
                notes.append(f"page: {entry['error']}")
            if entry.get("not_reached"):
                notes.append("not reached")
            following = entry.get("next_season")
            if following:
                notes.append(f"next season {following['season']}: "
                             + ("listed" if following.get("listed") else "not listed yet"))
            if not entry["seasons"]:
                lines.append(f"| {key} | - | | | | | | | {'; '.join(notes)} |")
            for season, s in entry["seasons"].items():
                if "error" in s:
                    lines.append(f"| {key} | {season} | | | | | | | {s['error']} |")
                    continue
                lines.append(f"| {key} | {season} | {s['listed']} | {s['finished']} | {s['already_stored']} | "
                             f"{s['this_run']} | {s['stored_now']} | {s['remaining']} | {'; '.join(notes)} |")
                notes = []
        (folder / f"{self.TOP_UP_REPORT}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ----- forecast run: look-ahead refresh (FotMob automated, 3 Dec 2026) -------------------------------

    FINISHED_RUN_ID = "lookahead_finished"
    FINISHED_RESERVE = 2

    def refresh_lookahead(self, forecast_file: Path | None = None, config: dict[str, Any] | None = None) -> dict[str, Any]:
        """Keep the 48-hour look-ahead's pre-kickoff captures fresh and the last week's finished matches stored.

        Decides from what is stored (:func:`automation.lookahead_plan`, no request). When nothing is stale or
        missing it returns ``status`` "fresh" without a request. Otherwise: ``collect_upcoming`` over the leagues
        with a stale or missing capture (matches still fresh are not fetched again), then, with the budget left,
        the missing finished matches by ID (a pre-match record of a match played since is replaced). The budget
        and the wall-clock cap (``stop_at``) are the caller's.
        """
        config = config or au.load_config()
        settings = config["lookahead_refresh"]
        plan = au.lookahead_plan(self.storage, self.provider.provider_name, self.config.features_dir, forecast_file,
                                 self._now(), config)
        summary = {k: plan[k] for k in ("hours", "window_start_utc", "window_end_utc", "counts", "unlisted",
                                        "leagues_to_read")}
        summary["finished_missing"] = [m["fixture_id"] for m in plan["finished_missing"]]
        summary["due"] = [{k: m[k] for k in ("fixture_id", "league_key", "kickoff_utc", "status", "reason")}
                          for m in plan["upcoming"] if m["status"] != au.FRESH]
        refresh: dict[str, Any] = {"plan": summary}
        result: dict[str, Any] = {"refresh": refresh, "aborted_reason": None, "errors": [], "served_other_match": [],
                                  "records": []}
        counts = plan["counts"]
        cap = self.progress.cap_minutes
        self.progress.plan(
            f"{len(plan['upcoming'])} fixtures in the next {plan['hours']:g} h, {len(summary['due'])} need a capture "
            f"({counts.get(au.STALE, 0)} stale, {counts.get(au.MISSING, 0)} missing), {len(plan['unlisted'])} forecast "
            f"fixtures not in the stored lists, {len(summary['finished_missing'])} finished matches missing; "
            f"budget {self.config.max_requests_per_run} requests, collecting cap "
            + (f"{cap:g} min" if cap is not None else "none"))
        if not plan["needed"]:
            refresh["status"] = "fresh"
            self.progress.close(pg.DONE, "everything fresh; no request")
            return result
        aborted: str | None = None
        deferred: list[str] = []
        if summary["due"] or plan["unlisted"]:
            upcoming = self.collect_upcoming(float(settings["hours"]), league_keys=plan["leagues_to_read"],
                                             skip_ids=set(plan["fresh_ids"]))
            aborted = upcoming.get("aborted_reason")
            deferred += upcoming["upcoming"]["deferred_for_budget"]
            refresh["upcoming"] = upcoming["upcoming"]
            for key in ("errors", "served_other_match", "records"):
                result[key] += upcoming[key]
        missing = summary["finished_missing"]
        fetched: list[str] = []
        if missing and aborted is None:
            room = len(missing)
            if self.http_client is not None:
                room = max(0, self.config.max_requests_per_run - self.http_client.requests_made - self.FINISHED_RESERVE)
            fetched, later = missing[:room], missing[room:]
            deferred += later
            self.storage.save_checkpoint({"run_id": self.FINISHED_RUN_ID, "completed_ids": [], "failed_ids": [],
                                          "skipped_ids": [], "created_at_utc": utc_now_iso()})
            if later:
                self.progress.note(f"finished: {len(later)} matches left for the next run (request budget)")
            if fetched:
                self.progress.group(f"finished: {len(fetched)} matches of the last {settings['finished_days']} days")
                finished = self.collect_candidates([self.provider.resolve_fixture(fid) for fid in fetched],
                                                   run_id=self.FINISHED_RUN_ID, force_refresh=True,
                                                   save_failed_records=False, phase="finished")
                self.progress.endgroup()
                finished.pop("_retry_candidates", None)
                aborted = finished.get("aborted_reason")
                for key in ("errors", "served_other_match", "records"):
                    result[key] += finished[key]
        elif missing:
            deferred += missing
        refresh["finished_fetched"] = fetched
        refresh["deferred"] = deferred
        if aborted:
            refresh["status"] = "stopped"
        elif deferred or result["errors"]:
            refresh["status"] = "partial"
        else:
            refresh["status"] = "refreshed"
        result["aborted_reason"] = aborted
        self.progress.close(
            pg.stop_reason(aborted, budget_reached=self.budget_reached(), deferred=bool(deferred),
                           wall_clock_reason=WALL_CLOCK_REASON),
            "; ".join(x for x in (f"{len(deferred)} matches left for the next run" if deferred else "",
                                  f"{len(result['errors'])} fetches failed" if result["errors"] else "",
                                  str(aborted) if aborted and aborted != WALL_CLOCK_REASON else "") if x) or None)
        return result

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
            result["served_other_match"] += second["served_other_match"]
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
        if not self._extracted_league_allowed(extracted):
            raise LeagueNotAllowedError(
                f"Fixture {resolved_id!r} belongs to disallowed league {extracted_league!r}. "
                f"Allowed leagues: {', '.join(self.config.allowed_leagues)}"
            )
        return self._store_extracted(extracted)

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
            if (
                isinstance(src_url, str)
                and not src_url.startswith(("http://", "https://"))
                and Path(src_url).exists()
            ):
                # Local raw file record: re-ingest locally rather than requesting HTTP
                self.ingest_raw_file(Path(src_url), fixture_id=fid)
                continue
            # Always by the stored ID (fetched from /match/<id>), never the stored URL: an old "#<id>" URL served
            # another meeting of the pair.
            rank = 0 if window else (1 if (missing or phase_due) else 2)
            ranked.append((rank, entry.get("kickoff_utc") or "", self.provider.resolve_fixture(fid)))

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
        return self.storage.load_normalized(self.provider.provider_name, fixture_id)

    def seed_team_aliases(self, aliases_file: Path | None = None, cache_dir: Path | None = None) -> dict[str, Any]:
        """Add exact-match FotMob team aliases from the store and rewrite ``unresolved_teams.md`` (no request)."""
        records = self.storage.load_all_normalized(provider=self.provider.provider_name)
        return ta.seed_and_report(records, self.config.reports_dir, aliases_file=aliases_file, cache_dir=cache_dir)

    def export_features(self, features_dir: Path, aliases_file: Path | None = None, leagues: list[str] | None = None,
                        seasons: list[str] | None = None, prune: bool = False) -> dict[str, Any]:
        """Write the compact per-match export from the stored records (no request)."""
        records = self.storage.load_all_normalized(provider=self.provider.provider_name)
        return ft.export_features(records, features_dir, ta.load_aliases(aliases_file), leagues=leagues,
                                  seasons=seasons, prune=prune)

    def renormalize_stored(self) -> dict[str, Any]:
        """Re-extract every stored raw payload with the current rules; makes no request."""
        with self.storage.deferred_index():
            return self._renormalize_stored()

    def _renormalize_stored(self) -> dict[str, Any]:
        index = self.storage.load_index()
        updated: list[str] = []
        skipped: list[dict[str, str]] = []
        for entry in list(index.get("fixtures", {}).values()):
            if entry.get("provider") != self.provider.provider_name:
                continue
            fid = entry.get("fixture_id")
            envelope = self.storage.load_raw_envelope(self.provider.provider_name, fid) if fid else None
            if not envelope or "payload" not in envelope:
                skipped.append({"fixture_id": str(fid), "reason": "no_raw_payload"})
                continue
            # Only the page the stored record was built from: a record refreshed since (by a workflow, from a page
            # that is not on this disk) is never replaced by an older local page. The top-up refreshes it instead.
            if entry.get("raw_sha256") and compute_raw_sha256(envelope["payload"]) != entry["raw_sha256"]:
                skipped.append({"fixture_id": str(fid), "reason": "raw_page_is_not_the_records_source"})
                continue
            extracted = self.extractor.extract_from_raw(
                raw_payload=envelope["payload"],
                fixture_id=fid,
                source_url=envelope.get("source_url") or entry.get("source_url"),
                access_method="stored_raw_payload",
                fetched_at_utc=envelope.get("fetched_at_utc"),
            )
            raw_file = self.storage.find_raw_path(self.provider.provider_name, fid)
            record = self.normalizer.normalize(
                extracted=extracted,
                raw_path=raw_file.as_posix() if raw_file is not None else None,
                existing_collected_at_utc=entry.get("collected_at_utc"),
            )
            self.storage.save_normalized(record)
            updated.append(fid)
        return {"renormalized": updated, "skipped": skipped}

    def generate_coverage_report(
        self,
        run_errors: list[dict[str, Any]] | None = None,
        stem: str = "coverage_report",
        profile: str | None = None,
    ) -> tuple[dict[str, Any], Path, Path]:
        """Generate and save coverage report across all normalized records.

        Upcoming and recent matches are judged by "current", history by "backfill"; ``profile`` names the scope whose
        verdict is the report's own (the one ``report --check`` fails on).
        """
        reporter = (
            CoverageReporter(stale_after_hours=self.config.stale_after_hours, profile=profile)
            if profile
            else self.reporter
        )
        records = self.storage.load_all_normalized(provider=self.provider.provider_name)
        caps = self.provider.capabilities()
        limitations = [
            f"Provider: {caps.get('provider')} | Official API: {caps.get('official_api')} | Official Auth: {caps.get('official_auth')}",
            caps.get("terms_of_use_restriction", ""),
            "robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.",
            "Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.",
        ]
        report = reporter.build_report(
            records=records,
            run_errors=run_errors,
            limitations=[line for line in limitations if line],
            lookahead=self.lookahead_fixtures() if self.lookahead_file else None,
            lookahead_hours=self.lookahead_hours,
            now=self._now(),
            served_other_match=self.storage.served_other_matches(self.provider.provider_name),
        )
        json_path, md_path = reporter.write_report(
            report, self.config.reports_dir, stem=stem
        )
        return report, json_path, md_path
