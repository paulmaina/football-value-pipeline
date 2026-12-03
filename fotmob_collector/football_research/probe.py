"""Probe: which fields FotMob carries for each league and season, from a few finished matches spread across it.

The probe report (``data/reports/probe_report.{json,md}``) is merged across runs: a run replaces the entries of the
league-seasons it probed and keeps every other entry, so the probe can be split by league to stay within the
per-run request budget.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .models import utc_now_iso
from .normalization import evaluate_field_presence

# Probe fields in report order: label and how a stored normalised record shows it.
PROBE_FIELDS: tuple[tuple[str, str], ...] = (
    ("xg", "xG"),
    ("xgot", "xGOT"),
    ("shots", "Shots"),
    ("shots_on_target", "Shots on target"),
    ("big_chances", "Big chances"),
    ("possession", "Possession"),
    ("team_statistics", "Team statistics"),
    ("lineups", "Lineups"),
    ("unavailable_players", "Unavailable players"),
    ("player_statistics", "Player statistics"),
)
# Team-statistic rows (FotMob key or title, compared without case or punctuation) that show each statistic.
_STAT_NAMES: dict[str, tuple[str, ...]] = {
    "xgot": ("expectedgoalsontarget", "xgot", "xgontargetxgot", "expectedgoalsontargetxgot"),
    "shots": ("totalshots", "shots"),
    "shots_on_target": ("shotsontarget", "shotsontargetinclwoodwork"),
    "big_chances": ("bigchance", "bigchances", "bigchancescreated"),
    "possession": ("ballpossesion", "ballpossession", "possession"),
}


def _norm(text: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(text or "").lower())


def _stat_rows(record: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for period in (record.get("team_statistics") or {}).values():
        if isinstance(period, dict):
            for group in period.values():
                if isinstance(group, list):
                    rows.extend(row for row in group if isinstance(row, dict))
    return rows


def probe_fields(record: dict[str, Any]) -> dict[str, bool]:
    """Which probe fields a stored normalised record has (a failed record has none)."""
    if record.get("collection_status") == "failed":
        return {key: False for key, _ in PROBE_FIELDS}
    presence = evaluate_field_presence(record)
    names: set[str] = set()
    for row in _stat_rows(record):
        if row.get("home") is None and row.get("away") is None:
            continue
        names.update({_norm(row.get("key")), _norm(row.get("title"))})
    found = {key: any(alias in names for alias in aliases) for key, aliases in _STAT_NAMES.items()}
    return {
        "xg": presence["xg_match"],
        "xgot": found["xgot"],
        "shots": found["shots"],
        "shots_on_target": found["shots_on_target"],
        "big_chances": found["big_chances"],
        "possession": found["possession"],
        "team_statistics": presence["team_statistics"],
        "lineups": presence["lineups_formations"],
        "unavailable_players": presence["injuries_availability"],
        "player_statistics": presence["player_statistics"],
    }


def entry_key(league_key: str, season: str) -> str:
    return f"{league_key} {season}"


def load_report(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) and isinstance(data.get("entries"), dict) else {}


def merge_report(path: Path, entries: dict[str, dict[str, Any]], league_order: list[str]) -> dict[str, Any]:
    """The stored report with these entries replaced (others kept), sorted by league (registry order), season."""
    merged = dict(load_report(path).get("entries") or {})
    merged.update(entries)
    rank = {key: i for i, key in enumerate(league_order)}
    ordered = dict(
        sorted(merged.items(), key=lambda kv: (rank.get(kv[1].get("league_key"), len(rank)), kv[1].get("season", "")))
    )
    return {
        "generated_at_utc": utc_now_iso(),
        "description": "FotMob probe: for each league and season, how many of the sampled finished matches carry "
        "each field. Merged across runs; each run replaces only the league-seasons it probed.",
        "fields": [{"key": key, "label": label} for key, label in PROBE_FIELDS],
        "entries": ordered,
    }


def render_markdown(report: dict[str, Any]) -> str:
    labels = [label for _, label in PROBE_FIELDS]
    lines = [
        "# FotMob Probe Report",
        "",
        f"- Generated at (UTC): `{report.get('generated_at_utc')}`",
        "- Each cell: sampled finished matches that carry the field / matches sampled (fetched or already stored).",
        "- Merged across runs: each run replaces only the league-seasons it probed.",
        "",
        "| League | Season | Finished in season | Sampled | " + " | ".join(labels) + " | Probed (UTC) |",
        "|---|---|---:|---:|" + "---:|" * len(labels) + "---|",
    ]
    notes: list[str] = []
    for entry in (report.get("entries") or {}).values():
        sampled = int(entry.get("sampled") or 0)
        counts = entry.get("fields") or {}
        cells = [f"{counts.get(key, 0)}/{sampled}" if sampled else "-" for key, _ in PROBE_FIELDS]
        lines.append(
            f"| {entry.get('league_key')} | {entry.get('season')} | {entry.get('finished_in_season', '-')} | "
            f"{sampled} | " + " | ".join(cells) + f" | {entry.get('probed_at_utc') or ''} |"
        )
        for error in entry.get("errors") or []:
            notes.append(f"- {entry.get('league_key')} {entry.get('season')}: {error}")
        for other in entry.get("served_other_match") or []:
            notes.append(
                f"- {entry.get('league_key')} {entry.get('season')}: served_other_match, requested "
                f"`{other.get('requested_id')}`, served `{other.get('served_id')}` (kickoff "
                f"{other.get('served_kickoff_utc') or 'unknown'}; {other.get('action')}); not counted"
            )
    if notes:
        lines.extend(["", "## Problems", "", *notes])
    lines.append("")
    return "\n".join(lines)


def write_report(reports_dir: Path, entries: dict[str, dict[str, Any]], league_order: list[str],
                 stem: str = "probe_report") -> tuple[dict[str, Any], Path, Path]:
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_path, md_path = reports_dir / f"{stem}.json", reports_dir / f"{stem}.md"
    report = merge_report(json_path, entries, league_order)
    # newline="\n": the same bytes on Windows and Linux (line endings, 3 Dec 2026).
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    md_path.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    return report, json_path, md_path
