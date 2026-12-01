"""FotMob team ID -> the pipeline's team name, per competition (FotMob integration step 4, part B).

``fotmob_collector/fotmob_team_aliases.json`` maps each FotMob team ID to the pipeline's name for it, separately
for every league key: domestic leagues use the football-data.co.uk names in ``.football_cache`` (``<yyyy>_<div>.csv``),
UCL and UEL the names ``european_results.py`` reads (football-data.org's UCL files, the reconciled Europa League
file). The compact export resolves names only through this file.

Seeding (``seed-team-aliases``) adds a team only on an exact match after the pipeline's own name normalisation,
``canonical_team_key`` in ``football_value_pipeline_v2_standalone.py``, read from that file so the two can never
drift: no fuzzy matching, no similarity score. A team with no exact match, with several pipeline names behind one
key, or whose pipeline name another FotMob team also matches, is not added: it is listed in
``data/reports/unresolved_teams.md`` with a few candidate pipeline names for review. Entries already in the file
(seeded or reviewed) are never changed by seeding. The look-ahead's fuzzy team matching orders fetches only;
nothing here uses it.
"""

from __future__ import annotations

import ast
import csv
import json
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
ALIASES_FILE = Path(__file__).resolve().parents[1] / "fotmob_team_aliases.json"
PIPELINE_FILE = REPO_ROOT / "football_value_pipeline_v2_standalone.py"
REGISTRY_FILE = REPO_ROOT / "league_registry.py"
FOOTBALL_CACHE = REPO_ROOT / ".football_cache"
# Backfill starts at 2023/24 (Paul, decision 4, 1 Dec 2026): pipeline names from that season on.
FIRST_SEASON = 2023
MAX_CANDIDATES = 8
EXACT = "exact"
REVIEWED = "reviewed"
_PIPELINE_NAMES = ("TRANSLITERATE", "normalize_team_name", "TEAM_ALIASES", "canonical_team_key")
RULE = (
    "FotMob team ID -> pipeline team name, per league key. Seeded only from exact matches of the pipeline's "
    "canonical_team_key (football_value_pipeline_v2_standalone.py); source 'exact' = seeded, 'reviewed' = chosen "
    "by review. Teams without an exact match are listed in data/reports/unresolved_teams.md, never guessed."
)


# --- the pipeline's name normalisation ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _pipeline_namespace(path: str = str(PIPELINE_FILE)) -> dict[str, Any]:
    """``TRANSLITERATE``, ``normalize_team_name``, ``TEAM_ALIASES`` and ``canonical_team_key``, exactly as the
    pipeline defines them (read from its source; the pipeline module itself needs pandas)."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    nodes: list[ast.stmt] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in _PIPELINE_NAMES:
            nodes.append(node)
        elif isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id in _PIPELINE_NAMES for t in node.targets
        ):
            nodes.append(node)
    namespace: dict[str, Any] = {"re": re, "unicodedata": unicodedata, "__name__": "pipeline_team_names"}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), path, "exec"), namespace)
    missing = [name for name in _PIPELINE_NAMES if name not in namespace]
    if missing:
        raise RuntimeError(f"{Path(path).name} no longer defines {', '.join(missing)}")
    return namespace


def canonical_team_key(name: str) -> str:
    return _pipeline_namespace()["canonical_team_key"](name)


def name_tokens(name: str) -> set[str]:
    return set(_pipeline_namespace()["normalize_team_name"](name).split())


# --- the alias file ------------------------------------------------------------------------------------------------

def empty_aliases() -> dict[str, Any]:
    return {"schema_version": 1, "rule": RULE, "leagues": {}}


def read_alias_file(path: Path | None = None) -> dict[str, Any]:
    path = Path(path or ALIASES_FILE)
    if not path.exists():
        return empty_aliases()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("leagues"), dict):
        raise ValueError(f"{path} is not a FotMob team alias file")
    return data


def load_aliases(path: Path | None = None) -> dict[str, dict[str, str]]:
    """League key -> {FotMob team ID -> pipeline name}."""
    data = read_alias_file(path)
    return {
        league: {str(tid): entry["pipeline_name"] for tid, entry in teams.items() if entry.get("pipeline_name")}
        for league, teams in data["leagues"].items()
    }


def pipeline_name(aliases: dict[str, dict[str, str]], league_key: str | None, team_id: Any) -> str | None:
    """The pipeline's name for a FotMob team in this competition, or None when it is not in the alias file."""
    if not league_key or team_id is None:
        return None
    return (aliases.get(league_key) or {}).get(str(team_id))


def write_alias_file(data: dict[str, Any], path: Path | None = None) -> Path:
    path = Path(path or ALIASES_FILE)
    text = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if not (path.exists() and path.read_text(encoding="utf-8") == text):
        path.write_bytes(text.encode("utf-8"))
    return path


# --- the pipeline's names --------------------------------------------------------------------------------------------

def _registry():
    from .leagues import _load_registry

    return _load_registry(REGISTRY_FILE)


def pipeline_team_names(cache_dir: Path | None = None, first_season: int = FIRST_SEASON) -> dict[str, dict[str, set[int]]]:
    """League key -> {pipeline team name -> season start years}, from ``first_season`` on. Names only: no score
    or result is read into anything."""
    cache = Path(cache_dir or FOOTBALL_CACHE)
    registry = _registry()
    out: dict[str, dict[str, set[int]]] = {}
    for league in registry.REGISTRY:
        if not getattr(league, "fotmob_id", None):
            continue
        names: dict[str, set[int]] = defaultdict(set)
        if league.football_data_div:
            for path in sorted(cache.glob(f"[0-9][0-9][0-9][0-9]_{league.football_data_div}.csv")):
                start = 2000 + int(path.name[:2])
                if start < first_season:
                    continue
                with path.open(encoding="utf-8-sig", newline="") as handle:
                    for row in csv.DictReader(handle):
                        for side in ("HomeTeam", "AwayTeam"):
                            if (row.get(side) or "").strip():
                                names[row[side].strip()].add(start)
        elif league.key == "UCL":
            for path in sorted(cache.glob("fdorg_history_UCL_*.json")):
                year = path.stem.rsplit("_", 1)[-1]
                if not year.isdigit() or int(year) < first_season:
                    continue
                for match in json.loads(path.read_text(encoding="utf-8-sig")).get("matches", []):
                    for side in ("homeTeam", "awayTeam"):
                        name = ((match or {}).get(side) or {}).get("name")
                        if name:
                            names[name].add(int(year))
        elif league.key == "UEL":
            path = cache / "europa" / "training.json"
            if path.exists():
                for match in json.loads(path.read_text(encoding="utf-8")).get("matches", []):
                    season = match.get("season")
                    if isinstance(season, int) and season >= first_season:
                        for side in ("home", "away"):
                            if match.get(side):
                                names[match[side]].add(season)
        out[league.key] = dict(names)
    return out


# --- seeding -------------------------------------------------------------------------------------------------------

def fotmob_teams(records: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, Any]]]:
    """League key -> {FotMob team ID -> {"name" (latest), "names", "seasons"}} from the stored records."""
    teams: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    ordered = sorted(records, key=lambda r: ((r.get("kickoff_and_status") or {}).get("kickoff_utc") or "",
                                             str(r.get("fixture_id"))))
    for record in ordered:
        league = record.get("league_season") or {}
        key, season = league.get("league_key"), str(league.get("season") or "")
        if not key or record.get("collection_status") == "failed":
            continue
        for side in ("home", "away"):
            team = (record.get("teams") or {}).get(side) or {}
            tid, name = team.get("team_id"), team.get("name")
            if tid is None or not name:
                continue
            info = teams[key].setdefault(str(tid), {"name": name, "names": set(), "seasons": set()})
            info["name"] = name
            info["names"].add(name)
            if season[:4].isdigit():
                info["seasons"].add(int(season[:4]))
    return teams


def _prefixes(tokens: set[str]) -> set[str]:
    return {t[:3] for t in tokens if len(t) >= 3}


def _candidates(name: str, seasons: set[int], pipeline: dict[str, set[int]], claimed: set[str]) -> list[str]:
    """Unclaimed pipeline names of the same competition and seasons, to choose from (never a match): those sharing a
    word with the FotMob name; else those sharing a word's first three letters; else all of them, uncapped, so the
    right name is always on the list."""
    pool = sorted(n for n, s in pipeline.items() if n not in claimed and (not seasons or s & seasons))
    tokens = name_tokens(name)
    sharing = [n for n in pool if name_tokens(n) & tokens]
    if sharing:
        return sharing[:MAX_CANDIDATES]
    prefixed = [n for n in pool if _prefixes(name_tokens(n)) & _prefixes(tokens)]
    return prefixed[:MAX_CANDIDATES] if prefixed else pool


def seed(
    records: list[dict[str, Any]],
    pipeline: dict[str, dict[str, set[int]]],
    data: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Add exact matches to the alias data; return (data, unresolved teams). Existing entries are kept as they are."""
    data = data or empty_aliases()
    data["rule"] = RULE
    leagues = data.setdefault("leagues", {})
    unresolved: list[dict[str, Any]] = []
    for league_key, teams in sorted(fotmob_teams(records).items()):
        existing = leagues.setdefault(league_key, {})
        names = pipeline.get(league_key) or {}
        by_key: dict[str, set[str]] = defaultdict(set)
        for pipeline_team in names:
            by_key[canonical_team_key(pipeline_team)].add(pipeline_team)
        proposals: dict[str, str] = {}
        misses: dict[str, str] = {}
        for tid, info in sorted(teams.items()):
            if tid in existing:
                continue
            matches = sorted(by_key.get(canonical_team_key(info["name"]), set()))
            if len(matches) == 1:
                proposals[tid] = matches[0]
            elif matches:
                misses[tid] = "several pipeline names share its key: " + ", ".join(matches)
            else:
                misses[tid] = "no exact match" if names else "no pipeline names found for this competition"
        taken = [e.get("pipeline_name") for e in existing.values()] + list(proposals.values())
        for tid, name in sorted(proposals.items()):
            if taken.count(name) > 1:
                misses[tid] = f"{name!r} is also matched by another FotMob team"
            else:
                existing[tid] = {"fotmob_name": teams[tid]["name"], "pipeline_name": name, "source": EXACT}
        claimed = {e.get("pipeline_name") for e in existing.values()}
        for tid, reason in sorted(misses.items(), key=lambda item: teams[item[0]]["name"]):
            info = teams[tid]
            unresolved.append({
                "league_key": league_key,
                "fotmob_team_id": tid,
                "fotmob_name": info["name"],
                "other_fotmob_names": sorted(info["names"] - {info["name"]}),
                "seasons": [f"{s}/{s + 1}" for s in sorted(info["seasons"])],
                "reason": reason,
                "candidates": _candidates(info["name"], info["seasons"], names, claimed),
            })
        if not existing:
            leagues.pop(league_key)
    return data, unresolved


def unresolved_markdown(unresolved: list[dict[str, Any]], data: dict[str, Any], records: int) -> str:
    resolved = {league: len(teams) for league, teams in data.get("leagues", {}).items()}
    missing: dict[str, int] = defaultdict(int)
    for row in unresolved:
        missing[row["league_key"]] += 1
    lines = [
        "# FotMob teams without a pipeline name",
        "",
        "FotMob integration step 4 (part B). A FotMob team is added to `fotmob_collector/fotmob_team_aliases.json` "
        "only on an exact match of the pipeline's `canonical_team_key`; every other team is listed here, with a few "
        "candidate pipeline names (same competition and seasons, not yet taken) to choose from. Nothing is guessed: "
        "until a team is added by review (`\"source\": \"reviewed\"`), the compact export leaves its pipeline name null.",
        "",
        f"Built from {records} stored records. Domestic names: football-data.co.uk (`.football_cache/<yyyy>_<div>.csv`); "
        f"UCL/UEL: the names `european_results.py` reads. Seasons from {FIRST_SEASON}/{FIRST_SEASON + 1} on.",
        "",
        "| League | In the alias file | Unresolved |",
        "|---|---:|---:|",
    ]
    for league in sorted(set(resolved) | set(missing)):
        lines.append(f"| {league} | {resolved.get(league, 0)} | {missing.get(league, 0)} |")
    lines.append("")
    if not unresolved:
        lines.append("Every FotMob team in the store has a pipeline name.")
    else:
        lines += [
            "| League | FotMob ID | FotMob name | Seasons | Why | Candidate pipeline names |",
            "|---|---|---|---|---|---|",
        ]
        for row in unresolved:
            name = row["fotmob_name"] + (f" (also {', '.join(row['other_fotmob_names'])})" if row["other_fotmob_names"] else "")
            lines.append(
                f"| {row['league_key']} | {row['fotmob_team_id']} | {name} | {', '.join(row['seasons'])} | "
                f"{row['reason']} | {', '.join(row['candidates']) or '-'} |"
            )
    return "\n".join(lines) + "\n"


def seed_and_report(
    records: list[dict[str, Any]],
    reports_dir: Path,
    aliases_file: Path | None = None,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    """Seed the alias file from the stored records and write ``unresolved_teams.md``; returns a summary."""
    data, unresolved = seed(records, pipeline_team_names(cache_dir), read_alias_file(aliases_file))
    path = write_alias_file(data, aliases_file)
    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    report = reports_dir / "unresolved_teams.md"
    text = unresolved_markdown(unresolved, data, len(records))
    if not (report.exists() and report.read_text(encoding="utf-8") == text):
        report.write_bytes(text.encode("utf-8"))
    return {
        "aliases_file": path.as_posix(),
        "resolved": {league: len(teams) for league, teams in sorted(data["leagues"].items())},
        "unresolved": len(unresolved),
        "report": report.as_posix(),
    }
