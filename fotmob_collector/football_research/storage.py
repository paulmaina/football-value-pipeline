"""Local JSON storage, indexing, deduplication, checkpoints, and exports.

Normalised records are stored gzip-compressed, one file per match, in league-season folders:
``normalized/<provider>/<league_key>/<season>/<match_id>.json.gz`` (FotMob step 4, Paul's decision 2 of
1 Dec 2026: the committed records are the backup of the collected dataset). Every reader also reads a plain
``.json`` record, in this layout or the old flat one (``normalized/<provider>/<match_id>.json``).
"""

from __future__ import annotations

import copy
import csv
import gzip
import json
import os
import re
import struct
import zlib
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .config import CollectorConfig
from .models import NormalizedFixtureRecord, utc_now_iso
from .normalization import compute_raw_sha256, is_record_stale, record_phase

GZ_SUFFIX = ".json.gz"
# Folder names for a record whose competition or season is unknown (a failed fetch, an unmapped competition).
UNMAPPED_LEAGUE = "_unmapped"
UNKNOWN_SEASON = "_unknown"
# A fixed gzip header (RFC 1952): magic, deflate, no flags, mtime 0, XFL 2 (best compression), OS 255 (unknown).
# No file name and no time, so the same record always gives the same header on every platform.
GZIP_HEADER = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff"
# Parts of a finished match's record that change on every fetch although the match does not: a re-fetched
# finished match whose record differs only here keeps its stored file (no rewrite, no commit).
VOLATILE_PATHS: tuple[tuple[str, ...], ...] = (
    ("updated_at_utc",),
    ("freshness",),
    ("source", "raw_sha256"),
    ("field_timing", "captured_at_utc"),
    ("field_timing", "minutes_before_kickoff"),
)
_READ_ERRORS = (OSError, EOFError, ValueError, zlib.error)


def safe_filename(value: str) -> str:
    """Convert an arbitrary identifier into a filesystem-safe filename stem."""
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value)).strip("_")
    return cleaned[:100] or "fixture"


def season_slug(season: Any) -> str | None:
    """"2024/2025" -> "2024-2025" (a folder or file name); None when there is no season."""
    text = str(season or "").strip()
    return text.replace("/", "-") if text else None


def canonical_json_bytes(payload: Any) -> bytes:
    """Sorted keys, no spaces, UTF-8, one trailing newline: the same payload always gives the same bytes."""
    return (json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def gzip_bytes(data: bytes) -> bytes:
    """Gzip ``data`` with a fixed header (no file name, mtime 0) at the best compression level.

    Byte-identical for the same input and the same zlib. Python on Windows bundles zlib-ng and Linux uses zlib,
    which may compress the same input differently, so ``write_json_gz`` compares decompressed content before it
    rewrites a file: a record written on one platform is never rewritten on the other just for that.
    """
    compressor = zlib.compressobj(9, zlib.DEFLATED, -zlib.MAX_WBITS)
    body = compressor.compress(data) + compressor.flush()
    return GZIP_HEADER + body + struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF)


def read_json_file(path: Path) -> Any:
    """Read a JSON file, gzip-compressed (``.json.gz``) or plain (``.json``)."""
    path = Path(path)
    raw = path.read_bytes()
    if path.name.endswith(".gz"):
        raw = gzip.decompress(raw)
    return json.loads(raw.decode("utf-8"))


def write_json_gz(path: Path, payload: Any) -> bool:
    """Write ``payload`` as canonical, deterministically gzipped JSON; False when the file already held it.

    An existing file whose decompressed content equals the new content is left untouched, whichever zlib wrote
    it. The write goes through a temporary file, so a reader never sees half a record.
    """
    path = Path(path)
    data = canonical_json_bytes(payload)
    if path.exists():
        try:
            if gzip.decompress(path.read_bytes()) == data:
                return False
        except _READ_ERRORS:
            pass
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(gzip_bytes(data))
    os.replace(temporary, path)
    return True


def write_text_atomic(path: Path, text: str) -> None:
    """Write UTF-8 text through a temporary file and ``os.replace``: a reader never sees a half-written file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(text.encode("utf-8"))
    os.replace(temporary, path)


def content_signature(record: dict[str, Any]) -> bytes:
    """The record without the parts that change on every fetch (``VOLATILE_PATHS``), as canonical bytes."""
    trimmed = copy.deepcopy(record)
    for path in VOLATILE_PATHS:
        node: Any = trimmed
        for key in path[:-1]:
            node = node.get(key) if isinstance(node, dict) else None
        if isinstance(node, dict):
            node.pop(path[-1], None)
    return canonical_json_bytes(trimmed)


class ResearchStorage:
    """Manages separated raw/normalized JSON storage, deduplication index, and checkpoints."""

    def __init__(self, config: CollectorConfig) -> None:
        self.config = config
        self._index_cache: tuple[tuple[int, int], dict[str, Any]] | None = None
        self._index_deferred = False
        self._index_pending: dict[str, Any] | None = None
        self.ensure_directories()

    def ensure_directories(self) -> None:
        for path in (
            self.config.data_dir,
            self.config.raw_dir,
            self.config.normalized_dir,
            self.config.reports_dir,
            self.config.checkpoints_dir,
            self.config.exports_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def record_key(provider: str, fixture_id: str) -> str:
        return f"{provider.lower()}:{fixture_id}"

    def raw_path(self, provider: str, fixture_id: str, mode: str = "json") -> Path:
        """Where a raw page is written (``raw/<provider>/<id>.json``) or, with ``mode`` "gz", where a compressed one
        is read: the pages of the finished one-time backfill (git-ignored, on Paul's disk) are ``<id>.json.gz``."""
        suffix = GZ_SUFFIX if mode == "gz" else ".json"
        return self.config.raw_dir / safe_filename(provider) / f"{safe_filename(fixture_id)}{suffix}"

    def find_raw_path(self, provider: str, fixture_id: str) -> Path | None:
        """The stored raw page of one fixture, plain or gzip-compressed (the plain one wins when both exist)."""
        for mode in ("json", "gz"):
            path = self.raw_path(provider, fixture_id, mode=mode)
            if path.is_file():
                return path
        return None

    def raw_disk_usage(self) -> dict[str, int]:
        """Files and bytes under ``raw/`` (git-ignored; never published)."""
        files = [p for p in self.config.raw_dir.rglob("*") if p.is_file()] if self.config.raw_dir.exists() else []
        return {"files": len(files), "bytes": sum(p.stat().st_size for p in files)}

    def normalized_target(self, provider: str, record: dict[str, Any]) -> Path:
        """Where a record is stored: ``normalized/<provider>/<league_key>/<season>/<match_id>.json.gz``.

        A record without a mapped competition or a season (a failed fetch, another competition) goes under
        ``_unmapped`` / ``_unknown``.
        """
        league = record.get("league_season") or {}
        return (
            self.config.normalized_dir
            / safe_filename(provider)
            / safe_filename(league.get("league_key") or UNMAPPED_LEAGUE)
            / safe_filename(season_slug(league.get("season")) or UNKNOWN_SEASON)
            / f"{safe_filename(record['fixture_id'])}{GZ_SUFFIX}"
        )

    def stored_copies(self, provider: str, fixture_id: str) -> list[Path]:
        """Every stored file of one fixture: compressed or plain, in the league-season layout or the old flat one."""
        base = self.config.normalized_dir / safe_filename(provider)
        stem = safe_filename(fixture_id)
        found = [base / f"{stem}{GZ_SUFFIX}", base / f"{stem}.json"]
        found += sorted(base.glob(f"*/*/{stem}{GZ_SUFFIX}")) + sorted(base.glob(f"*/*/{stem}.json"))
        return [p for p in found if p.is_file()]

    def find_normalized_path(self, provider: str, fixture_id: str) -> Path | None:
        """The stored record's file (``.json.gz`` preferred, a plain ``.json`` still read), or None."""
        entry = self.get_index_entry(provider, fixture_id) or {}
        if entry.get("league_key") or entry.get("season"):
            hint = {"fixture_id": fixture_id,
                    "league_season": {"league_key": entry.get("league_key"), "season": entry.get("season")}}
            target = self.normalized_target(provider, hint)
            if target.is_file():
                return target
        copies = self.stored_copies(provider, fixture_id)
        compressed = [p for p in copies if p.name.endswith(GZ_SUFFIX)]
        return (compressed or copies or [None])[0]

    def load_normalized(self, provider: str, fixture_id: str) -> dict[str, Any] | None:
        """The stored normalised record of one fixture, or None."""
        path = self.find_normalized_path(provider, fixture_id)
        if path is None:
            return None
        try:
            data = read_json_file(path)
        except _READ_ERRORS:
            return None
        return data if isinstance(data, dict) else None

    def _index_stamp(self) -> tuple[int, int] | None:
        try:
            stat = self.config.index_path.stat()
        except OSError:
            return None
        return stat.st_mtime_ns, stat.st_size

    def load_index(self) -> dict[str, Any]:
        """The index, parsed once and reused while the file is unchanged (a backfill's index holds every match).

        The parsed copy is handed out, so a caller that changes it must save it (as ``save_normalized`` does).
        """
        if self._index_pending is not None:
            return self._index_pending
        stamp = self._index_stamp()
        cached = self._index_cache
        if stamp is not None and cached is not None and cached[0] == stamp:
            return cached[1]
        empty = {"schema_version": "1.0.0", "updated_at_utc": None, "fixtures": {}}
        if stamp is None:
            return empty
        try:
            data = json.loads(self.config.index_path.read_text(encoding="utf-8"))
        except Exception:
            return empty
        if not (isinstance(data, dict) and isinstance(data.get("fixtures"), dict)):
            return empty
        self._index_cache = (stamp, data)
        return data

    @contextmanager
    def deferred_index(self) -> Iterator[None]:
        """Keep index changes in memory and write the index once at the end (``renormalize`` saves every stored
        record, and rewriting the whole index after each of 10,000 records takes over an hour). The index is
        written even when the block raises, so every record saved before the error stays indexed."""
        self._index_deferred = True
        try:
            yield
        finally:
            self._index_deferred = False
            pending, self._index_pending = self._index_pending, None
            if pending is not None:
                self.save_index(pending)

    def save_index(self, index_data: dict[str, Any]) -> None:
        if self._index_deferred:
            self._index_pending = index_data
            return
        index_data["updated_at_utc"] = utc_now_iso()
        write_text_atomic(self.config.index_path, json.dumps(index_data, indent=2, ensure_ascii=False))
        stamp = self._index_stamp()
        self._index_cache = (stamp, index_data) if stamp is not None else None

    def get_index_entry(self, provider: str, fixture_id: str) -> dict[str, Any] | None:
        index = self.load_index()
        return index["fixtures"].get(self.record_key(provider, fixture_id))

    def should_skip_fixture(
        self,
        provider: str,
        fixture_id: str,
        force_refresh: bool = False,
        only_if_stale: bool = True,
    ) -> tuple[bool, str | None]:
        """Determine whether a fixture already exists and is still fresh."""
        if force_refresh:
            return False, None
        entry = self.get_index_entry(provider, fixture_id)
        if not entry:
            return False, None
        status = entry.get("collection_status")
        if status == "failed":
            return False, None
        if self.find_normalized_path(provider, fixture_id) is None:
            return False, None
        if not only_if_stale:
            return True, "duplicate_already_collected"
        collected_at = entry.get("updated_at_utc") or entry.get("collected_at_utc") or ""
        if not is_record_stale(collected_at, self.config.stale_after_hours):
            return True, "fresh_cache_hit"
        return False, None

    def save_raw(
        self,
        provider: str,
        fixture_id: str,
        raw_payload: dict[str, Any],
        source_url: str | None = None,
        fetched_at_utc: str | None = None,
    ) -> tuple[Path, str, bool]:
        """Persist raw provider payload separately from normalized data.

        Returns `(path, sha256, changed)` and avoids unnecessary disk writes when
        the raw payload SHA-256 is unchanged.

        Written as ``<id>.json``; a compressed page of the same match (the finished backfill's) is read, never
        written, by ``load_raw_envelope`` and ``renormalize``.
        """
        sha = compute_raw_sha256(raw_payload)
        path = self.raw_path(provider, fixture_id)
        path.parent.mkdir(parents=True, exist_ok=True)

        if path.exists():
            try:
                existing = read_json_file(path)
                if existing.get("raw_sha256") == sha:
                    return path, sha, False
            except Exception:
                pass

        envelope = {
            "provider": provider,
            "fixture_id": fixture_id,
            "source_url": source_url,
            "fetched_at_utc": fetched_at_utc or utc_now_iso(),
            "raw_sha256": sha,
            "payload": raw_payload,
        }
        path.write_text(json.dumps(envelope, indent=2, ensure_ascii=False), encoding="utf-8")
        return path, sha, True

    def save_normalized(self, record: NormalizedFixtureRecord | dict[str, Any]) -> Path:
        """Persist a normalised record gzip-compressed in its league-season folder and update the index.

        The file is written deterministically (``write_json_gz``). A finished match whose stored record differs only
        in what changes on every fetch (``VOLATILE_PATHS``) keeps its stored file, so an unchanged match never
        creates a commit. Any other copy of the fixture (the old flat layout, a plain ``.json``, another
        league-season folder) is removed, so each fixture has exactly one file.
        """
        payload = record.to_dict() if isinstance(record, NormalizedFixtureRecord) else record
        provider = payload["provider"]
        fixture_id = str(payload["fixture_id"])
        path = self.normalized_target(provider, payload)
        existing = None
        if path.is_file():
            try:
                existing = read_json_file(path)
            except _READ_ERRORS:
                existing = None
        keep = (
            isinstance(existing, dict)
            and record_phase(existing) == "post_match"
            and record_phase(payload) == "post_match"
            and content_signature(existing) == content_signature(payload)
        )
        if not keep:
            write_json_gz(path, payload)
        for other in self.stored_copies(provider, fixture_id):
            if other != path:
                other.unlink()

        index = self.load_index()
        key = self.record_key(provider, fixture_id)
        teams = payload.get("teams") or {}
        league = payload.get("league_season") or {}
        source = payload.get("source") or {}
        home_name = (teams.get("home") or {}).get("name")
        away_name = (teams.get("away") or {}).get("name")
        index["fixtures"][key] = {
            "provider": provider,
            "fixture_id": fixture_id,
            "match_name": (payload.get("match_identity") or {}).get("match_name")
            or (f"{home_name} vs {away_name}" if home_name or away_name else None),
            "league_id": league.get("league_id"),
            "league_name": league.get("league_name"),
            "league_key": league.get("league_key"),
            "season": league.get("season"),
            "kickoff_utc": (payload.get("kickoff_and_status") or {}).get("kickoff_utc"),
            "source_url": source.get("url"),
            "collection_status": payload.get("collection_status"),
            "collected_at_utc": payload.get("collected_at_utc"),
            "updated_at_utc": payload.get("updated_at_utc"),
            "raw_path": source.get("raw_file"),
            "raw_sha256": source.get("raw_sha256"),
            "normalized_path": path.as_posix(),
            "missing_count": len(payload.get("missing_fields") or []),
            # The record schema it was normalised under (plan Phase 10 step 1): the weekly top-up re-fetches stored
            # records of an older schema whose raw page is not at hand, with the budget it has left.
            "schema_version": payload.get("schema_version"),
        }
        self.save_index(index)
        return path

    def record_served_other_match(self, provider: str, note: dict[str, Any]) -> None:
        """Note in the index that asking for one match served another (FotMob step 2b), keyed by the ID requested.

        The latest note per requested ID is kept; the requested fixture gets no index entry or record from it.
        """
        index = self.load_index()
        index.setdefault("served_other_match", {})[self.record_key(provider, str(note["requested_id"]))] = note
        self.save_index(index)

    def served_other_matches(self, provider: str | None = None) -> list[dict[str, Any]]:
        notes = (self.load_index().get("served_other_match") or {}).values()
        return [n for n in notes if isinstance(n, dict) and (provider is None or n.get("provider") == provider)]

    def load_all_normalized(self, provider: str | None = None) -> list[dict[str, Any]]:
        """Load all stored normalized fixture records (``.json.gz``, and any plain ``.json`` still present).

        One record per provider and fixture (a compressed copy wins over a plain one), ordered by provider and
        fixture ID.
        """
        base = self.config.normalized_dir
        if not base.exists():
            return []
        roots = [base / safe_filename(provider)] if provider else sorted(p for p in base.iterdir() if p.is_dir())
        chosen: dict[tuple[str, str], Path] = {}
        for root in roots:
            if not root.exists():
                continue
            for path in sorted(root.rglob(f"*{GZ_SUFFIX}")) + sorted(root.rglob("*.json")):
                stem = path.name[: -len(GZ_SUFFIX)] if path.name.endswith(GZ_SUFFIX) else path.stem
                chosen.setdefault((root.name, stem), path)
        records: list[dict[str, Any]] = []
        for _, path in sorted(chosen.items()):
            try:
                data = read_json_file(path)
            except _READ_ERRORS:
                continue
            if isinstance(data, dict) and data.get("fixture_id"):
                records.append(data)
        return records

    def load_raw_envelope(self, provider: str, fixture_id: str) -> dict[str, Any] | None:
        path = self.find_raw_path(provider, fixture_id)
        if path is None:
            return None
        return read_json_file(path)

    # --- Checkpoints ---

    def checkpoint_path(self, run_id: str) -> Path:
        return self.config.checkpoints_dir / f"{safe_filename(run_id)}.json"

    def load_checkpoint(self, run_id: str) -> dict[str, Any]:
        path = self.checkpoint_path(run_id)
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return {
            "run_id": run_id,
            "created_at_utc": utc_now_iso(),
            "updated_at_utc": utc_now_iso(),
            "completed_ids": [],
            "failed_ids": [],
            "skipped_ids": [],
        }

    def save_checkpoint(self, checkpoint: dict[str, Any]) -> Path:
        """Write a checkpoint through a temporary file, so a stopped run (Ctrl+C) never leaves half a checkpoint."""
        checkpoint["updated_at_utc"] = utc_now_iso()
        path = self.checkpoint_path(checkpoint["run_id"])
        write_text_atomic(path, json.dumps(checkpoint, indent=2, ensure_ascii=False))
        return path

    # --- Exports ---

    def export_records(
        self,
        records: list[dict[str, Any]],
        output_path: Path,
        fmt: str = "json",
    ) -> Path:
        """Export normalized fixture records to JSON, JSONL, or flat summary CSV."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fmt_lower = fmt.lower()
        if fmt_lower == "json":
            output_path.write_text(
                json.dumps(records, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        elif fmt_lower == "jsonl":
            lines = [json.dumps(r, ensure_ascii=False) for r in records]
            output_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        elif fmt_lower == "csv":
            fieldnames = [
                "provider",
                "fixture_id",
                "collection_status",
                "league_name",
                "season",
                "kickoff_utc",
                "home_team",
                "away_team",
                "home_score",
                "away_score",
                "home_xg",
                "away_xg",
                "injuries_count",
                "suspensions_count",
                "team_news_count",
                "player_stats_count",
                "h2h_matches_count",
                "missing_fields_count",
                "collected_at_utc",
                "updated_at_utc",
            ]
            with output_path.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=fieldnames)
                writer.writeheader()
                for rec in records:
                    teams = rec.get("teams") or {}
                    home = teams.get("home") or {}
                    away = teams.get("away") or {}
                    xg = rec.get("xg") or {}
                    h2h = rec.get("head_to_head") or {}
                    writer.writerow(
                        {
                            "provider": rec.get("provider"),
                            "fixture_id": rec.get("fixture_id"),
                            "collection_status": rec.get("collection_status"),
                            "league_name": (rec.get("league_season") or {}).get("league_name"),
                            "season": (rec.get("league_season") or {}).get("season"),
                            "kickoff_utc": (rec.get("kickoff_and_status") or {}).get("kickoff_utc"),
                            "home_team": home.get("name"),
                            "away_team": away.get("name"),
                            "home_score": home.get("score"),
                            "away_score": away.get("score"),
                            "home_xg": xg.get("home_xg"),
                            "away_xg": xg.get("away_xg"),
                            "injuries_count": len(rec.get("injuries_and_availability") or []),
                            "suspensions_count": len(rec.get("suspensions") or []),
                            "team_news_count": len(rec.get("team_news") or []),
                            "player_stats_count": len(rec.get("player_statistics") or []),
                            "h2h_matches_count": len(h2h.get("matches") or []),
                            "missing_fields_count": len(rec.get("missing_fields") or []),
                            "collected_at_utc": rec.get("collected_at_utc"),
                            "updated_at_utc": rec.get("updated_at_utc"),
                        }
                    )
        else:
            raise ValueError(f"Unsupported export format {fmt!r}; use json, jsonl, or csv.")
        return output_path
