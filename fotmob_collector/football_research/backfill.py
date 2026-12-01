"""The one-time full FotMob backfill, run locally (FotMob integration step 5; Paul's decision 3 of 1 Dec 2026).

Option C: the whole backfill in one continuous local run with no daily cap. ``backfill --seasons ...`` works through
every competition in ``ORDER`` and, for each, every season given, finished matches only, through ``collect-league``.
It has no request budget (``config.unlimited_requests``; no other command and never the workflow), and every other
politeness rule of PR #256 stays: a 1-2 s jittered gap from the end of each response (a longer robots.txt
Crawl-delay wins), the gap doubled on slow answers or 5xx (cap 8 s), Retry-After honoured on retries, a stop on
401/403/429 or 3 failed matches in a row, robots.txt checked, never ``/api/*`` or ``/auth/*``, no user-agent
rotation or proxies, every match fetched from ``/match/<id>`` and accepted only when it serves that ID.

Resumable: matches already stored are skipped and each league-season continues from its checkpoint, so rerunning
the same command after any stop picks up where it left off. After each competition-season the compact export is
written for it and ``data/reports/backfill_progress.{json,md}`` updated. With ``publish`` the data is published
(``publish_fotmob_data.py``) at the start, which commits the lock file ``data/backfill.lock``, after each
competition, on a stop and at the end, when the lock is removed. While main holds the lock the manual workflow
refuses to start, and only the lock's holder may publish.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from . import leagues as lg
from .http_client import AccessBlockedError, EndpointNotAvailableError, TransientRequestError
from .models import utc_now_iso
from .storage import write_text_atomic

# Paul's order (step 5): the holdout leagues first, then the big five, then UEFA.
ORDER: tuple[str, ...] = (
    "Eredivisie", "PrimeiraLiga", "SuperLig", "EPL", "LaLiga", "Bundesliga", "SerieA", "Ligue1", "UCL", "UEL",
)
LOCK_NAME = "backfill.lock"
LOCK_SCHEMA = "fotmob-backfill-lock-1"
PROGRESS_STEM = "backfill_progress"
PROGRESS_SCHEMA = "fotmob-backfill-progress-1"
# Assumed seconds per match until the run has timed enough matches of its own (1-2 s gap plus the page itself).
DEFAULT_SECONDS_PER_MATCH = 3.0
MIN_TIMED_MATCHES = 20
# A competition-season not listed yet is assumed to hold this many finished matches in the overall estimate.
DEFAULT_MATCHES_PER_SEASON = 300
REPO_ROOT = Path(__file__).resolve().parents[2]
PUBLISH_SCRIPT = REPO_ROOT / "publish_fotmob_data.py"

EXIT_OK = 0
EXIT_STOPPED = 2
EXIT_COVERAGE = 3
EXIT_INTERRUPTED = 130


class BackfillRefused(RuntimeError):
    """The backfill must not start (a recent workflow publication, another lock, the workflow itself)."""


class PublishFailed(RuntimeError):
    """publish_fotmob_data.py did not publish (another run published, the lock is held elsewhere, git failed)."""


class _Stop(Exception):
    """A stop the backfill reports and can resume from."""


@dataclass
class GitPublisher:
    """Runs ``publish_fotmob_data.py`` from the repository root (start check, publish, lock release)."""

    repo: Path = REPO_ROOT
    script: Path = PUBLISH_SCRIPT
    runner: Callable[..., subprocess.CompletedProcess] = subprocess.run
    log: list[str] = field(default_factory=list)

    def _run(self, *args: str) -> subprocess.CompletedProcess:
        command = [sys.executable, str(self.script), "--repo", str(self.repo), *args]
        self.log.append(" ".join(args))
        return self.runner(command, cwd=str(self.repo), capture_output=True, text=True, stdin=subprocess.DEVNULL)

    @staticmethod
    def _message(result: subprocess.CompletedProcess) -> str:
        return ((result.stderr or "") + (result.stdout or "")).strip() or f"exit code {result.returncode}"

    def check_start(self, lock_id: str | None) -> None:
        args = ["--check-backfill-start"] + (["--backfill-lock-id", lock_id] if lock_id else [])
        result = self._run(*args)
        if result.returncode != 0:
            raise BackfillRefused(self._message(result))

    def publish(self, lock_id: str) -> str:
        result = self._run("--backfill-lock-id", lock_id)
        if result.returncode != 0:
            raise PublishFailed(self._message(result))
        return (result.stdout or "").strip()

    def release(self) -> str:
        result = self._run("--release-backfill-lock")
        if result.returncode != 0:
            raise PublishFailed(self._message(result))
        return (result.stdout or "").strip()


def parse_seasons(text: str) -> list[str]:
    """``2023/2024,2024/2025`` -> the seasons in the order given, de-duplicated; each must look like 2024/2025."""
    seasons = [s for s in re.split(r"[\s,]+", text or "") if s]
    if not seasons:
        raise ValueError("--seasons needs at least one season, e.g. 2023/2024,2024/2025")
    for season in seasons:
        lg.parse_season(season)
    return list(dict.fromkeys(seasons))


def resume_command(seasons: list[str], publish: bool, raw_mode: str, data_dir: str = "data") -> str:
    """The exact command that resumes this backfill (run from ``fotmob_collector``)."""
    parts = ["python", "-m", "football_research.fotmob_research", "backfill", "--seasons", ",".join(seasons)]
    if publish:
        parts.append("--publish")
    if raw_mode != "gz":
        parts += ["--raw", raw_mode]
    if str(data_dir) != "data":
        parts += ["--data-dir", str(data_dir)]
    return " ".join(parts)


def _duration(seconds: float | None) -> str:
    if seconds is None:
        return "-"
    seconds = int(round(max(0.0, seconds)))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}"


def _megabytes(count: int) -> str:
    return f"{count / 1_000_000:.1f} MB"


class Backfill:
    """One backfill run over ``ORDER`` x ``seasons``; see the module docstring."""

    def __init__(
        self,
        collector: Any,
        seasons: list[str],
        publish: bool = False,
        raw_mode: str = "gz",
        publisher: Any | None = None,
        clock: Callable[[], float] = time.monotonic,
        out: Callable[[str], None] | None = None,
        order: tuple[str, ...] = ORDER,
        data_dir_arg: str = "data",
        aliases_file: Path | None = None,
        football_cache: Path | None = None,
    ) -> None:
        if raw_mode not in ("gz", "none"):
            raise ValueError("--raw must be gz or none")
        self.collector = collector
        self.seasons = list(seasons)
        self.publish = publish
        self.raw_mode = raw_mode
        self.publisher = publisher if publisher is not None else GitPublisher()
        self.clock = clock
        self.out = out or (lambda text: print(text, flush=True))
        self.order = order
        self.aliases_file = aliases_file  # None: fotmob_team_aliases.json (tests pass their own)
        self.football_cache = football_cache
        self.resume = resume_command(self.seasons, publish, raw_mode, data_dir_arg)
        self.config = collector.config
        self.storage = collector.storage
        self.provider_name = collector.provider.provider_name
        self.lock_path = self.config.data_dir / LOCK_NAME
        self.progress_json = self.config.reports_dir / f"{PROGRESS_STEM}.json"
        self.progress_md = self.config.reports_dir / f"{PROGRESS_STEM}.md"
        self.state = self._load_state()
        self.lock_id: str | None = None
        self.run_entry: dict[str, Any] = {}
        self.requests_at_start = self._requests()
        self.started = self.clock()

    # ----- state -----------------------------------------------------------------------------------------------

    def _load_state(self) -> dict[str, Any]:
        try:
            state = json.loads(self.progress_json.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            state = {}
        if not isinstance(state, dict) or state.get("schema_version") != PROGRESS_SCHEMA:
            state = {"schema_version": PROGRESS_SCHEMA, "runs": [], "entries": {}}
        state.setdefault("runs", [])
        state.setdefault("entries", {})
        return state

    @staticmethod
    def entry_key(league_key: str, season: str) -> str:
        return f"{league_key} {season}"

    def _entry(self, league_key: str, season: str) -> dict[str, Any]:
        entries = self.state["entries"]
        key = self.entry_key(league_key, season)
        if key not in entries:
            entries[key] = {"league_key": league_key, "season": season, "status": "pending",
                            "elapsed_seconds": 0.0, "requests": 0, "fetched": 0, "error": None}
        return entries[key]

    def _requests(self) -> int:
        client = getattr(self.collector, "http_client", None)
        return int(getattr(client, "requests_made", 0) or 0)

    # ----- lock ------------------------------------------------------------------------------------------------

    def _read_lock(self) -> dict[str, Any] | None:
        try:
            data = json.loads(self.lock_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return data if isinstance(data, dict) and data.get("lock_id") else None

    def _write_lock(self) -> None:
        existing = self._read_lock()
        self.lock_id = (existing or {}).get("lock_id") or uuid.uuid4().hex
        lock = {
            "schema_version": LOCK_SCHEMA,
            "lock_id": self.lock_id,
            "started_at_utc": (existing or {}).get("started_at_utc") or utc_now_iso(),
            "seasons": self.seasons,
            "note": "A local FotMob backfill (docs/plan.md Phase 9 step 5) holds this lock: the manual workflow "
                    "refuses to start and only this backfill publishes until it finishes. If the backfill is "
                    "abandoned, release it from fotmob_collector with: "
                    "python -m football_research.fotmob_research backfill --release-lock",
        }
        write_text_atomic(self.lock_path, json.dumps(lock, indent=2, ensure_ascii=False) + "\n")

    def _publish(self, why: str) -> None:
        if not self.publish:
            return
        self.out(f"Publishing ({why}) ...")
        message = self.publisher.publish(self.lock_id)
        self.out(message or "Published.")

    # ----- counts per competition-season (from the checkpoints and the index, never from counters) ---------------

    def counts(self, league_key: str, season: str) -> dict[str, Any]:
        checkpoint_id = self.collector.league_checkpoint_id(league_key, season)
        path = self.storage.checkpoint_path(checkpoint_id)
        if not path.exists():
            return {"listed": None, "stored": 0, "failed": 0, "served_other_match": 0, "not_played": None}
        checkpoint = self.storage.load_checkpoint(checkpoint_id)
        listing = checkpoint.get("fixture_list") or []
        finished = [str(m["fixture_id"]) for m in listing if m.get("finished")]
        index = self.storage.load_index()
        fixtures = index.get("fixtures") or {}
        served = index.get("served_other_match") or {}
        failed_ids = set(str(i) for i in checkpoint.get("failed_ids") or [])
        stored = failed = other = 0
        for fid in finished:
            key = self.storage.record_key(self.provider_name, fid)
            entry = fixtures.get(key)
            if entry and entry.get("collection_status") != "failed":
                stored += 1
            elif key in served:
                other += 1
            elif fid in failed_ids or (entry and entry.get("collection_status") == "failed"):
                failed += 1
        return {"listed": len(finished), "stored": stored, "failed": failed, "served_other_match": other,
                "not_played": len(listing) - len(finished)}

    def seconds_per_match(self) -> float:
        entries = self.state["entries"].values()
        fetched = sum(int(e.get("fetched") or 0) for e in entries)
        elapsed = sum(float(e.get("elapsed_seconds") or 0.0) for e in entries)
        return elapsed / fetched if fetched >= MIN_TIMED_MATCHES and elapsed > 0 else DEFAULT_SECONDS_PER_MATCH

    # ----- progress file ---------------------------------------------------------------------------------------

    def write_progress(self) -> None:
        self.state.update(seasons=self.seasons, order=list(self.order), raw_mode=self.raw_mode,
                          updated_at_utc=utc_now_iso())
        rows = []
        per_match = self.seconds_per_match()
        listed_sizes = []
        for league_key in self.order:
            for season in self.seasons:
                counts = self.counts(league_key, season)
                if counts["listed"] is not None:
                    listed_sizes.append(counts["listed"])
                rows.append((league_key, season, self._entry(league_key, season), counts))
        typical = round(sum(listed_sizes) / len(listed_sizes)) if listed_sizes else DEFAULT_MATCHES_PER_SEASON
        total_left = 0.0
        totals = {"listed": 0, "stored": 0, "failed": 0, "served_other_match": 0}
        lines = []
        for league_key, season, entry, counts in rows:
            if entry.get("status") == "unavailable":
                left_matches, approx = 0, False
            elif counts["listed"] is None:
                left_matches, approx = typical, True
            else:
                left_matches, approx = max(0, counts["listed"] - counts["stored"]), False
            left = left_matches * per_match
            total_left += left
            for name in totals:
                totals[name] += int(counts[name] or 0)
            listed = "-" if counts["listed"] is None else str(counts["listed"])
            lines.append(
                f"| {league_key} | {season} | {entry.get('status')} | {listed} | {counts['stored']} | "
                f"{counts['failed']} | {counts['served_other_match']} | {_duration(entry.get('elapsed_seconds'))} | "
                f"{('~' if approx else '') + _duration(left)} | {entry.get('error') or ''} |"
            )
        raw = self.storage.raw_disk_usage()
        runs = self.state["runs"]
        all_requests = sum(int(r.get("requests") or 0) for r in runs)
        elapsed_all = sum(float(e.get("elapsed_seconds") or 0.0) for e in self.state["entries"].values())
        self.state["totals"] = {**totals, "requests": all_requests, "elapsed_seconds": round(elapsed_all, 1),
                                "estimated_seconds_left": round(total_left, 1), "seconds_per_match": round(per_match, 2),
                                "raw_files": raw["files"], "raw_bytes": raw["bytes"]}
        for entry in self.state["entries"].values():
            entry["elapsed_seconds"] = round(float(entry.get("elapsed_seconds") or 0.0), 1)
        write_text_atomic(self.progress_json, json.dumps(self.state, indent=2, ensure_ascii=False) + "\n")
        last = runs[-1] if runs else {}
        text = "\n".join([
            "# FotMob backfill progress",
            "",
            "Phase 9 step 5 (Paul's decision 3, 1 Dec 2026): the whole backfill in one continuous local run, finished "
            "matches only. Counts come from each league-season's checkpoint and the index, so they stay right "
            "across stops and resumes. Elapsed time adds up every run; the time left is the matches not stored yet "
            "times the average time per fetched match so far (~: the season's list is not read yet, so a typical "
            "season's size is assumed).",
            "",
            f"- Seasons: `{', '.join(self.seasons)}`",
            f"- Updated: `{self.state['updated_at_utc']}`",
            f"- Latest run: started `{last.get('started_at_utc')}`, outcome `{last.get('outcome') or 'running'}`"
            + (f" ({last.get('reason')})" if last.get("reason") else ""),
            f"- Finished matches listed `{totals['listed']}`, stored `{totals['stored']}`, failed "
            f"`{totals['failed']}`, served_other_match `{totals['served_other_match']}`",
            f"- Requests, all runs: `{all_requests}`; elapsed `{_duration(elapsed_all)}`; "
            f"average `{per_match:.2f}` s a match; estimated time left `{_duration(total_left)}`",
            f"- Raw pages (`data/raw/`, git-ignored, never published; mode `{self.raw_mode}`): "
            f"`{raw['files']}` files, `{_megabytes(raw['bytes'])}`",
            f"- Resume: `{self.resume}` (from `fotmob_collector`)",
            "",
            "| Competition | Season | Status | Listed (finished) | Stored | Failed | served_other_match | Elapsed | "
            "Est. left | Note |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---|",
            *lines,
            "",
        ])
        write_text_atomic(self.progress_md, text)

    # ----- the run ---------------------------------------------------------------------------------------------

    def _collect_season(self, league_key: str, season: str, failures: int) -> int:
        entry = self._entry(league_key, season)
        entry.update(status="in_progress", last_run_at_utc=utc_now_iso())
        started, requests = self.clock(), self._requests()
        self.out(f"{league_key} {season}: collecting finished matches ...")
        try:
            result = self.collector.collect_league(
                league_key=league_key, season=season, finished_only=True, profile="backfill",
                initial_failures=failures, save_failed_records=False,
            )
        except AccessBlockedError as exc:
            entry.update(status="stopped", error=str(exc))
            raise _Stop(str(exc)) from exc
        except TransientRequestError as exc:
            entry.update(status="stopped", error=str(exc))
            raise _Stop(f"The {league_key} {season} fixtures page failed after retries: {exc}") from exc
        except (lg.LeagueSeasonError, EndpointNotAvailableError, ValueError) as exc:
            # FotMob has no such season, or its page could not be read: noted, and the backfill goes on.
            entry.update(status="unavailable", error=str(exc))
            self.out(f"{league_key} {season}: skipped ({exc})")
            return failures
        finally:
            entry["elapsed_seconds"] = float(entry.get("elapsed_seconds") or 0.0) + (self.clock() - started)
            entry["requests"] = int(entry.get("requests") or 0) + (self._requests() - requests)
        entry["fetched"] = int(entry.get("fetched") or 0) + int(result.get("attempted") or 0)
        entry.update(status="stopped" if result.get("aborted_reason") else "done", error=result.get("aborted_reason"))
        league = result.get("league") or {}
        self.out(f"{league_key} {season}: fetched {result.get('attempted', 0)} this run, "
                 f"{league.get('already_stored', 0)} already stored, {league.get('remaining', 0)} left")
        if result.get("aborted_reason"):
            raise _Stop(str(result["aborted_reason"]))
        return int(result.get("consecutive_failures") or 0)

    def _export(self, league_key: str, season: str) -> None:
        if self.config.features_dir is not None:
            self.collector.export_features(self.config.features_dir, aliases_file=self.aliases_file,
                                           leagues=[league_key], seasons=[season])

    def run(self) -> int:
        if os.environ.get("GITHUB_ACTIONS", "").lower() == "true":
            self.out("ERROR: the backfill runs on a local machine only, never in a workflow.")
            return EXIT_STOPPED
        known = lg.load_leagues()
        missing = [key for key in self.order if key not in known]
        if missing:
            raise ValueError(f"League(s) {', '.join(missing)} have no FotMob identity in league_registry.py")
        if self.publish:
            existing = self._read_lock()
            self.lock_id = (existing or {}).get("lock_id") or uuid.uuid4().hex
        try:
            self.publisher.check_start(self.lock_id if self.publish else None)
        except BackfillRefused as exc:
            self.out(f"Backfill refused to start: {exc}")
            return EXIT_STOPPED
        self.run_entry = {"started_at_utc": utc_now_iso(), "requests": 0, "outcome": None, "reason": None}
        self.state["runs"].append(self.run_entry)
        self.out(f"FotMob backfill: {', '.join(self.order)} x {', '.join(self.seasons)}; finished matches only; "
                 f"no request budget; raw pages {self.raw_mode}; publish {'on' if self.publish else 'off'}.")
        failures = 0
        current: tuple[str, str] | None = None
        try:
            if self.publish:
                self._write_lock()
                self.write_progress()
                self._publish("start: commits the lock file")
            for league_key in self.order:
                for season in self.seasons:
                    current = (league_key, season)
                    failures = self._collect_season(league_key, season, failures)
                    self._export(league_key, season)
                    self._finish_run_entry(None, None)
                    self.write_progress()
                current = None
                self._publish(f"{league_key} done")
        except _Stop as exc:
            return self._stopped(str(exc), current, EXIT_STOPPED)
        except PublishFailed as exc:
            return self._stopped(f"publishing failed: {exc}", current, EXIT_STOPPED)
        except KeyboardInterrupt:
            return self._stopped("interrupted (Ctrl+C)", current, EXIT_INTERRUPTED)
        return self._finish()

    def _finish_run_entry(self, outcome: str | None, reason: str | None) -> None:
        self.run_entry.update(requests=self._requests() - self.requests_at_start, ended_at_utc=utc_now_iso(),
                              outcome=outcome, reason=reason)

    def _stopped(self, reason: str, current: tuple[str, str] | None, code: int) -> int:
        if current is not None:
            entry = self._entry(*current)
            if entry.get("status") == "in_progress":
                entry["status"] = "stopped"
            try:
                self._export(*current)
            except Exception as exc:  # pragma: no cover - the stop is reported whatever the export does
                self.out(f"Compact export for {current[0]} {current[1]} failed: {exc}")
        self._finish_run_entry("stopped", reason)
        self.write_progress()
        published = "not published (run without --publish)"
        if self.publish:
            try:
                self._publish("stop: what was collected so far; the lock stays until the backfill finishes")
                published = "published; the lock stays on main until the backfill finishes"
            except PublishFailed as exc:
                published = f"NOT published: {exc}"
        wait = re.search(r"Retry-After:\s*([^\s.]+)", reason)
        self.out("")
        self.out(f"Backfill stopped: {reason}")
        self.out(f"Data collected so far is saved locally and {published}.")
        if wait:
            self.out(f"FotMob asked to wait (Retry-After: {wait.group(1)}); wait at least that long before resuming.")
        self.out("Resume with exactly this command, from the fotmob_collector folder:")
        self.out(f"  {self.resume}")
        return code

    def _finish(self) -> int:
        self.out("All competitions done: seeding team aliases, rebuilding the compact export, checking coverage ...")
        aliases = self.collector.seed_team_aliases(aliases_file=self.aliases_file, cache_dir=self.football_cache)
        if self.config.features_dir is not None:
            self.collector.export_features(self.config.features_dir, aliases_file=self.aliases_file, prune=True)
        report, _, md_path = self.collector.generate_coverage_report(profile="backfill")
        met = report["requirements"]["met"]
        self._finish_run_entry("completed", None if met is not False else "coverage requirements not met")
        self.write_progress()
        lock_note = ""
        if self.publish:
            if self.lock_path.exists():
                self.lock_path.unlink()
            try:
                self._publish("end: removes the lock")
                lock_note = "Published; the lock file is removed from main."
            except PublishFailed as exc:
                self.out(f"Final publish failed: {exc}")
                self.out(f"Fix the cause and rerun: {self.resume}")
                self._write_lock()  # still held: the next run publishes and removes it
                return EXIT_STOPPED
        summary = self.summary(report, aliases)
        self.out(json.dumps(summary, indent=2, ensure_ascii=False))
        if lock_note:
            self.out(lock_note)
            self.out("Bring this checkout up to date (the published files are already on main): git stash push "
                     "--include-untracked -- fotmob_collector .football_cache/fotmob; git pull; git stash drop")
        if met is False:
            self.out(f"Coverage requirements (backfill profile) NOT MET: see {md_path.as_posix()}")
            return EXIT_COVERAGE
        return EXIT_OK

    def summary(self, report: dict[str, Any], aliases: dict[str, Any]) -> dict[str, Any]:
        stored: dict[str, dict[str, int]] = {}
        failed: dict[str, dict[str, int]] = {}
        for league_key in self.order:
            for season in self.seasons:
                counts = self.counts(league_key, season)
                stored.setdefault(league_key, {})[season] = counts["stored"]
                if counts["failed"] or counts["served_other_match"]:
                    failed.setdefault(league_key, {})[season] = counts["failed"] + counts["served_other_match"]
        runs = self.state["runs"]
        return {
            "stored": stored,
            "failed_or_served_other_match": failed,
            "requests_this_run": self._requests() - self.requests_at_start,
            "requests_all_runs": sum(int(r.get("requests") or 0) for r in runs),
            "duration_this_run": _duration(self.clock() - self.started),
            "elapsed_all_runs": _duration(self.state.get("totals", {}).get("elapsed_seconds")),
            "coverage_backfill": report["requirements"]["verdict"],
            # Recent matches are judged by "current": reported here, never a reason for the backfill to fail.
            "coverage_current_recent": report["requirements"]["scopes"]["current"]["verdict"],
            "unresolved_teams": aliases.get("unresolved"),
            "progress": self.progress_md.as_posix(),
        }


def release_lock(data_dir: Path, publisher: Any | None = None, out: Callable[[str], None] = print) -> int:
    """Remove the backfill lock locally and from main (``backfill --release-lock``), publishing what is stored."""
    lock = Path(data_dir) / LOCK_NAME
    if lock.exists():
        lock.unlink()
    try:
        message = (publisher or GitPublisher()).release()
    except PublishFailed as exc:
        out(f"Releasing the lock failed: {exc}")
        return EXIT_STOPPED
    out(message or "Backfill lock released.")
    return EXIT_OK


__all__ = [
    "Backfill", "BackfillRefused", "GitPublisher", "LOCK_NAME", "ORDER", "PublishFailed", "parse_seasons",
    "release_lock", "resume_command",
]
