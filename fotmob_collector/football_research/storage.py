"""Local JSON storage, indexing, deduplication, checkpoints, and exports."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from .config import CollectorConfig
from .models import NormalizedFixtureRecord, utc_now_iso
from .normalization import compute_raw_sha256, is_record_stale


def safe_filename(value: str) -> str:
    """Convert an arbitrary identifier into a filesystem-safe filename stem."""
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value)).strip("_")
    return cleaned[:100] or "fixture"


class ResearchStorage:
    """Manages separated raw/normalized JSON storage, deduplication index, and checkpoints."""

    def __init__(self, config: CollectorConfig) -> None:
        self.config = config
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

    def raw_path(self, provider: str, fixture_id: str) -> Path:
        return self.config.raw_dir / safe_filename(provider) / f"{safe_filename(fixture_id)}.json"

    def normalized_path(self, provider: str, fixture_id: str) -> Path:
        return (
            self.config.normalized_dir
            / safe_filename(provider)
            / f"{safe_filename(fixture_id)}.json"
        )

    def load_index(self) -> dict[str, Any]:
        if not self.config.index_path.exists():
            return {"schema_version": "1.0.0", "updated_at_utc": None, "fixtures": {}}
        try:
            data = json.loads(self.config.index_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("fixtures"), dict):
                return data
        except Exception:
            pass
        return {"schema_version": "1.0.0", "updated_at_utc": None, "fixtures": {}}

    def save_index(self, index_data: dict[str, Any]) -> None:
        index_data["updated_at_utc"] = utc_now_iso()
        self.config.index_path.write_text(
            json.dumps(index_data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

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
        norm_file = Path(entry["normalized_path"]) if entry.get("normalized_path") else None
        if norm_file is None or not norm_file.exists():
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
        """
        path = self.raw_path(provider, fixture_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        sha = compute_raw_sha256(raw_payload)

        if path.exists():
            try:
                existing = json.loads(path.read_text(encoding="utf-8"))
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

    def save_normalized(self, record: NormalizedFixtureRecord) -> Path:
        """Persist normalized fixture record and update index."""
        path = self.normalized_path(record.provider, record.fixture_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = record.to_dict()
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

        index = self.load_index()
        key = self.record_key(record.provider, record.fixture_id)
        home_name = (record.teams.get("home") or {}).get("name")
        away_name = (record.teams.get("away") or {}).get("name")
        index["fixtures"][key] = {
            "provider": record.provider,
            "fixture_id": record.fixture_id,
            "match_name": record.match_identity.get("match_name")
            or (f"{home_name} vs {away_name}" if home_name or away_name else None),
            "league_id": record.league_season.get("league_id"),
            "league_name": record.league_season.get("league_name"),
            "league_key": record.league_season.get("league_key"),
            "kickoff_utc": record.kickoff_and_status.get("kickoff_utc"),
            "source_url": record.source.get("url"),
            "collection_status": record.collection_status,
            "collected_at_utc": record.collected_at_utc,
            "updated_at_utc": record.updated_at_utc,
            "raw_path": record.source.get("raw_file"),
            "raw_sha256": record.source.get("raw_sha256"),
            "normalized_path": str(path),
            "missing_count": len(record.missing_fields),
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
        """Load all stored normalized fixture records."""
        records: list[dict[str, Any]] = []
        base = self.config.normalized_dir
        if not base.exists():
            return records
        pattern = (
            f"{safe_filename(provider)}/*.json" if provider else "*/*.json"
        )
        for path in sorted(base.glob(pattern)):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data.get("fixture_id"):
                    records.append(data)
            except Exception:
                continue
        return records

    def load_raw_envelope(self, provider: str, fixture_id: str) -> dict[str, Any] | None:
        path = self.raw_path(provider, fixture_id)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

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
        checkpoint["updated_at_utc"] = utc_now_iso()
        path = self.checkpoint_path(checkpoint["run_id"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(checkpoint, indent=2, ensure_ascii=False), encoding="utf-8")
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
