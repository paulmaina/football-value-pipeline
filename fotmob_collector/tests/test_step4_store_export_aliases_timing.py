"""FotMob integration step 4: compressed store, compact export, team aliases and per-field timing (1 Dec 2026)."""

from __future__ import annotations

import copy
import csv
import gzip
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from football_research import cli
from football_research import features as ft
from football_research import storage as st
from football_research import team_aliases as ta
from football_research import timing as tm
from football_research.config import CollectorConfig
from football_research.storage import ResearchStorage
from tests.test_match_by_id import Base, Site, page


def stats(**values) -> dict:
    """team_statistics with one "Top stats" group; each value is (home, away)."""
    return {"All": {"Top stats": [{"key": k, "title": k, "home": h, "away": a, "type": "text"}
                                  for k, (h, a) in values.items()]}}


def record(fid: str, league: str | None = "EPL", season: str | None = "2024/2025", kickoff: str = "2024-09-01T15:00:00Z",
           home=("9825", "Arsenal"), away=("10260", "Manchester United"), finished: bool = True,
           status: str = "complete", team_statistics: dict | None = None, xg=(1.5, 0.7)) -> dict:
    return {
        "schema_version": "1.1.0", "provider": "fotmob", "fixture_id": fid, "collection_status": status,
        "collected_at_utc": "2026-12-01T10:00:00Z", "updated_at_utc": "2026-12-01T10:00:00Z",
        "freshness": {"fetched_at_utc": "2026-12-01T10:00:00Z", "stale_after_hours": 12.0, "is_stale": False},
        "source": {"provider": "fotmob", "url": f"https://www.fotmob.com/match/{fid}", "raw_sha256": "a" * 64},
        "match_identity": {"match_id": fid, "match_round": "3"},
        "league_season": {"league_id": "47", "parent_league_id": "47", "league_key": league, "season": season},
        "kickoff_and_status": {"kickoff_utc": kickoff, "started": finished, "finished": finished, "cancelled": False},
        "teams": {"home": {"team_id": home[0], "name": home[1], "score": 2 if finished else None},
                  "away": {"team_id": away[0], "name": away[1], "score": 0 if finished else None}},
        "xg": {"home_xg": xg[0], "away_xg": xg[1]} if xg else {},
        "team_statistics": team_statistics if team_statistics is not None else stats(
            expected_goals_on_target=("1.20", "0.30"), total_shots=(14, 6), ShotsOnTarget=(5, 1),
            big_chance=(3, 0), big_chance_missed_title=(1, 0), BallPossesion=(61, 39), corners=(7, 2),
            fouls=(9, 12), yellow_cards=(1, 3), red_cards=(0, 0)),
        "injuries_and_availability": [], "suspensions": [], "team_news": [], "lineups_and_formations": {},
        "player_statistics": [], "head_to_head": {}, "additional_match_data": {"momentum_present": True},
        "missing_fields": [], "field_provenance": {}, "validation_issues": [], "errors": [],
    }


class TempDir(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()


# --- Part A: the compact export -----------------------------------------------------------------------------------

class ExportTests(TempDir):
    ALIASES = {"EPL": {"9825": "Arsenal", "10260": "Man United"}}

    def test_allowlist_only_and_no_odds_like_key_ever(self) -> None:
        rec = record("1001")
        # Odds-like material in the record never reaches the export.
        rec["team_statistics"]["All"]["Top stats"].append({"key": "win_probability", "home": 0.6, "away": 0.4})
        rec["additional_match_data"]["odds"] = {"home": 1.8}
        line = ft.build_line(rec, self.ALIASES)
        self.assertEqual(tuple(line), ft.ALLOWED_KEYS)
        self.assertEqual(tuple(line["post_match"]), ft.POST_MATCH_KEYS)
        for key in (*ft.ALLOWED_KEYS, *ft.POST_MATCH_KEYS):
            self.assertIsNone(ft.FORBIDDEN_KEY.search(key), key)
        for forbidden in ("home_odds", "win_probability", "predicted_score", "momentum", "best_bet"):
            bad = copy.deepcopy(line)
            bad["post_match"][forbidden] = 1
            with self.subTest(key=forbidden), self.assertRaises(ValueError):
                ft.check_line(bad)
        extra = {**line, "notes": "x"}
        with self.assertRaisesRegex(ValueError, "allowlist"):
            ft.check_line(extra)

    def test_every_written_key_is_checked_against_the_odds_pattern(self) -> None:
        summary = ft.export_features([record("1001"), record("1002", season="2023/2024")], self.tmp, self.ALIASES)
        self.assertEqual(summary["lines"], 2)
        for path in self.tmp.rglob("*.jsonl"):
            for text in path.read_text(encoding="utf-8").splitlines():
                line = json.loads(text)
                for key in (*line, *line["post_match"]):
                    self.assertIsNone(ft.FORBIDDEN_KEY.search(key), key)

    def test_missing_stays_null_and_zero_stays_zero(self) -> None:
        rec = record("1001", team_statistics=stats(total_shots=(0, 4), accurate_passes=("464 (87%)", "1")),
                     xg=None)
        post = ft.build_line(rec, self.ALIASES)["post_match"]
        self.assertEqual((post["home_shots"], post["away_shots"]), (0, 4))
        self.assertEqual((post["home_goals"], post["away_goals"]), (2, 0))
        for name in ("xg", "xgot", "big_chances", "possession", "corners", "fouls", "yellow_cards", "red_cards"):
            self.assertEqual((post[f"home_{name}"], post[f"away_{name}"]), (None, None), name)
        self.assertEqual(ft._number("464 (87%)"), None)
        self.assertEqual(ft._number("1.60"), 1.6)
        self.assertEqual(ft._number(True), None)

    def test_one_file_per_league_and_season_sorted_and_only_finished_mapped_matches(self) -> None:
        records = [
            record("1003", kickoff="2024-09-02T15:00:00Z"),
            record("1001", kickoff="2024-09-01T15:00:00Z"),
            record("1002", kickoff="2024-09-01T15:00:00Z"),
            record("2001", league="UCL", kickoff="2024-10-01T19:00:00Z"),
            record("3001", season="2023/2024"),
            record("4001", finished=False),
            record("4002", status="failed"),
            record("4003", league=None),
        ]
        summary = ft.export_features(records, self.tmp, self.ALIASES)
        self.assertEqual(sorted(summary["files"]), ["EPL/2023-2024.jsonl", "EPL/2024-2025.jsonl", "UCL/2024-2025.jsonl"])
        self.assertEqual(summary["skipped"], {"competition_not_mapped": 1, "failed": 1, "not_finished": 1})
        lines = [json.loads(t) for t in (self.tmp / "EPL" / "2024-2025.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([l["match_id"] for l in lines], ["1001", "1002", "1003"])
        self.assertEqual(lines[0]["season"], "2024/2025")
        # UCL names resolve through the UCL aliases only: none here, so null (never the EPL entry).
        ucl = json.loads((self.tmp / "UCL" / "2024-2025.jsonl").read_text(encoding="utf-8"))
        self.assertEqual((ucl["home_team"], ucl["away_team"]), (None, None))
        self.assertEqual(lines[0]["home_team"], "Arsenal")
        self.assertEqual(summary["unresolved_team_sides"], 2)

    def test_deterministic_whatever_the_record_order(self) -> None:
        records = [record("1001"), record("1002", kickoff="2024-09-03T15:00:00Z"), record("2001", league="UCL")]
        first = self.tmp / "a"
        second = self.tmp / "b"
        ft.export_features(records, first, self.ALIASES)
        summary = ft.export_features(list(reversed(records)), second, self.ALIASES)
        for name in summary["files"]:
            self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
        again = ft.export_features(records, first, self.ALIASES)
        self.assertFalse(any(f["changed"] for f in again["files"].values()))
        self.assertNotIn(b"\r\n", (first / "EPL" / "2024-2025.jsonl").read_bytes())

    def test_prune_removes_compact_files_without_records_but_never_prematch(self) -> None:
        (self.tmp / "EPL").mkdir(parents=True)
        (self.tmp / "EPL" / "2019-2020.jsonl").write_text("{}\n")
        (self.tmp / "prematch").mkdir()
        (self.tmp / "prematch" / "2026-12.jsonl").write_text("{}\n")
        summary = ft.export_features([record("1001")], self.tmp, self.ALIASES, prune=True)
        self.assertEqual(summary["removed"], ["EPL/2019-2020.jsonl"])
        self.assertTrue((self.tmp / "prematch" / "2026-12.jsonl").exists())


# --- Part B: team aliases ------------------------------------------------------------------------------------------

class AliasTests(TempDir):
    PIPELINE = {
        "EPL": {"Arsenal": {2024}, "Man United": {2024}, "Leverkusen": {2024}, "Nott'm Forest": {2024}},
        "Bundesliga": {"Leverkusen": {2024}, "Dortmund": {2024}},
        "UCL": {"Bayer 04 Leverkusen": {2024}},
    }

    def test_exact_match_after_the_pipeline_normalisation_is_resolved(self) -> None:
        recs = [record("1", home=("9825", "Arsenal"), away=("10260", "Manchester United")),
                record("2", home=("10203", "Nottingham Forest"), away=("9825", "Arsenal"))]
        data, unresolved = ta.seed(recs, self.PIPELINE)
        epl = data["leagues"]["EPL"]
        self.assertEqual({tid: e["pipeline_name"] for tid, e in epl.items()},
                         {"9825": "Arsenal", "10260": "Man United", "10203": "Nott'm Forest"})
        self.assertTrue(all(e["source"] == ta.EXACT for e in epl.values()))
        self.assertEqual(unresolved, [])

    def test_anything_else_is_unresolved_listed_with_candidates_never_guessed(self) -> None:
        recs = [record("1", league="Bundesliga", home=("8178", "Bayer Leverkusen"), away=("9789", "Borussia Dortmund"))]
        data, unresolved = ta.seed(recs, self.PIPELINE)
        self.assertNotIn("Bundesliga", data["leagues"])
        self.assertEqual([u["fotmob_team_id"] for u in unresolved], ["8178", "9789"])
        self.assertEqual(unresolved[0]["candidates"], ["Leverkusen"])
        self.assertEqual(unresolved[0]["reason"], "no exact match")
        text = ta.unresolved_markdown(unresolved, data, 1)
        self.assertIn("| Bundesliga | 8178 | Bayer Leverkusen | 2024/2025 | no exact match | Leverkusen |", text)
        line = ft.build_line(recs[0], ta.load_aliases(self.write(data)))
        self.assertEqual((line["home_team"], line["away_team"]), (None, None))

    def test_european_names_resolve_separately_from_domestic_names(self) -> None:
        recs = [record("1", league="UCL", home=("8178", "Bayer 04 Leverkusen"), away=("9825", "Arsenal")),
                record("2", league="EPL", home=("9825", "Arsenal"), away=("10260", "Manchester United"))]
        data, unresolved = ta.seed(recs, self.PIPELINE)
        self.assertEqual(data["leagues"]["UCL"]["8178"]["pipeline_name"], "Bayer 04 Leverkusen")
        self.assertEqual(data["leagues"]["EPL"]["9825"]["pipeline_name"], "Arsenal")
        # No UCL pipeline name matches "Arsenal": unresolved for UCL although the EPL alias exists.
        self.assertNotIn("9825", data["leagues"]["UCL"])
        self.assertEqual([(u["league_key"], u["fotmob_team_id"]) for u in unresolved], [("UCL", "9825")])
        aliases = ta.load_aliases(self.write(data))
        self.assertIsNone(ta.pipeline_name(aliases, "UCL", "9825"))
        self.assertEqual(ta.pipeline_name(aliases, "EPL", "9825"), "Arsenal")

    def test_a_pipeline_name_two_fotmob_teams_match_and_ambiguous_keys_are_unresolved(self) -> None:
        recs = [record("1", home=("1", "Arsenal"), away=("2", "Arsenal FC"))]
        data, unresolved = ta.seed(recs, {"EPL": {"Arsenal": {2024}}})
        self.assertNotIn("EPL", data["leagues"])
        self.assertEqual({u["fotmob_team_id"] for u in unresolved}, {"1", "2"})
        data, unresolved = ta.seed([record("3", home=("1", "Arsenal"))], {"EPL": {"Arsenal": {2024}, "Arsenal FC": {2024}}})
        self.assertIn("several pipeline names", unresolved[0]["reason"])

    def test_reviewed_entries_are_kept_and_seeding_is_idempotent(self) -> None:
        existing = ta.empty_aliases()
        existing["leagues"]["Bundesliga"] = {"8178": {"fotmob_name": "Bayer Leverkusen", "pipeline_name": "Leverkusen",
                                                      "source": ta.REVIEWED}}
        recs = [record("1", league="Bundesliga", home=("8178", "Bayer Leverkusen"), away=("9789", "Dortmund"))]
        data, unresolved = ta.seed(recs, self.PIPELINE, copy.deepcopy(existing))
        self.assertEqual(data["leagues"]["Bundesliga"]["8178"]["source"], ta.REVIEWED)
        self.assertEqual(data["leagues"]["Bundesliga"]["9789"]["pipeline_name"], "Dortmund")
        self.assertEqual(unresolved, [])
        path = self.write(data)
        before = path.read_bytes()
        again, _ = ta.seed(recs, self.PIPELINE, ta.read_alias_file(path))
        ta.write_alias_file(again, path)
        self.assertEqual(path.read_bytes(), before)

    def test_the_normalisation_is_the_pipeline_s_own_canonical_team_key(self) -> None:
        namespace = ta._pipeline_namespace()
        self.assertEqual(set(ta._PIPELINE_NAMES) <= set(namespace), True)
        self.assertEqual(ta.canonical_team_key("Manchester United"), ta.canonical_team_key("Man United"))
        self.assertEqual(ta.canonical_team_key("Bodø/Glimt"), "bodo glimt")
        self.assertNotEqual(ta.canonical_team_key("Bayer Leverkusen"), ta.canonical_team_key("Leverkusen"))

    def test_pipeline_names_come_from_the_football_data_and_european_files(self) -> None:
        cache = self.tmp / "cache"
        (cache / "europa").mkdir(parents=True)
        for name, rows in (("2324_E0.csv", [("Arsenal", "Man United")]), ("2223_E0.csv", [("Old Team", "Arsenal")])):
            with (cache / name).open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["Div", "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"])
                writer.writerows([["E0", "01/09/2023", h, a, "1", "0"] for h, a in rows])
        (cache / "fdorg_history_UCL_2024.json").write_text(json.dumps(
            {"matches": [{"homeTeam": {"name": "Arsenal FC"}, "awayTeam": {"name": "Stade Brestois 29"}}]}))
        (cache / "europa" / "training.json").write_text(json.dumps(
            {"matches": [{"home": "leverkusen", "away": "roma", "season": 2025},
                         {"home": "old club", "away": "roma", "season": 2021}]}))
        names = ta.pipeline_team_names(cache)
        self.assertEqual(names["EPL"], {"Arsenal": {2023}, "Man United": {2023}})
        self.assertEqual(names["UCL"], {"Arsenal FC": {2024}, "Stade Brestois 29": {2024}})
        self.assertEqual(names["UEL"], {"leverkusen": {2025}, "roma": {2025}})

    def write(self, data: dict) -> Path:
        return ta.write_alias_file(data, self.tmp / "aliases.json")


# --- Part C: per-field timing -------------------------------------------------------------------------------------

class TimingTests(Base):
    def collector_with_features(self, site: Site):
        collector = self.collector(site)
        collector.config.features_dir = self.tmp / "features"
        return collector

    def test_a_pre_kickoff_capture_goes_to_prematch_with_minutes_before_kickoff(self) -> None:
        kickoff = (datetime.now(timezone.utc) + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        site = Site(lambda requested: page(requested, finished=False, kickoff=kickoff))
        collector = self.collector_with_features(site)
        collector.collect_fixtures(["4193490"])
        stored = collector.storage.load_normalized("fotmob", "4193490")
        timing = stored["field_timing"]
        self.assertTrue(timing["captured_before_kickoff"])
        self.assertEqual(timing["fields"]["injuries_and_availability"], tm.PRE_MATCH)
        self.assertEqual(timing["fields"]["xg"], tm.POST_MATCH)
        files = list((self.tmp / "features" / "prematch").glob("*.jsonl"))
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].name, f"{timing['captured_at_utc'][:7]}.jsonl")
        lines = [json.loads(t) for t in files[0].read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(lines), 1)
        entry = lines[0]
        self.assertGreater(entry["minutes_before_kickoff"], 0)
        self.assertEqual((entry["match_id"], entry["league_key"]), ("4193490", "EPL"))
        self.assertEqual((entry["home_fotmob_team_id"], entry["away_fotmob_team_id"]), ("9825", "8455"))
        self.assertEqual([p["name"] for p in entry["injured"]], ["Player A"])
        self.assertEqual(len(entry["suspended"]), 1)
        self.assertEqual(entry["doubtful"], [])
        self.assertEqual(entry["lineup"], "confirmed")
        # Append-only, and the same capture is not repeated.
        self.assertEqual(tm.append_prematch(self.tmp / "features", entry), files[0])
        self.assertEqual(len(files[0].read_text(encoding="utf-8").splitlines()), 1)

    def test_a_list_from_a_finished_page_never_goes_to_prematch(self) -> None:
        site = Site(lambda requested: page(requested, finished=True))
        collector = self.collector_with_features(site)
        collector.collect_fixtures(["4193490"])
        stored = collector.storage.load_normalized("fotmob", "4193490")
        self.assertTrue(stored["injuries_and_availability"])  # kept in the record ...
        self.assertFalse(stored["field_timing"]["captured_before_kickoff"])
        for name in ("injuries_and_availability", "suspensions", "lineups_and_formations"):
            self.assertEqual(stored["field_timing"]["fields"][name], tm.AFTER_KICKOFF)  # ... marked after kickoff
        self.assertIsNone(tm.prematch_entry(stored))
        self.assertFalse((self.tmp / "features" / "prematch").exists())

    def test_phase_rules(self) -> None:
        future = {"kickoff_utc": "2026-12-05T15:00:00Z", "started": False, "finished": False}
        live = {"kickoff_utc": "2026-12-01T09:00:00Z", "started": True, "finished": False}
        self.assertEqual(tm.field_timing("2026-12-01T10:00:00Z", future)["minutes_before_kickoff"], 6060.0)
        self.assertEqual(tm.field_timing("2026-12-01T10:00:00Z", live)["fields"]["suspensions"], tm.AFTER_KICKOFF)
        # Started early by the status although the clock says before kickoff: never pre-match.
        early = {**future, "started": True}
        self.assertFalse(tm.field_timing("2026-12-01T10:00:00Z", early)["captured_before_kickoff"])
        self.assertEqual(tm.field_timing(None, future)["fields"]["team_news"], tm.UNKNOWN)
        rec = record("1", finished=False, kickoff="2026-12-05T15:00:00Z")
        rec["injuries_and_availability"] = [
            {"player_id": "1", "name": "A", "category": "injury_or_unavailable", "reason": "injury",
             "expected_return": "Doubtful"},
            {"player_id": "2", "name": "B", "category": "injury_or_unavailable", "reason": "internationalDuty",
             "expected_return": None},
        ]
        rec["lineups_and_formations"] = {"lineup_type": "predicted", "home": {"starters": [{}]}}
        entry = tm.prematch_entry(rec)
        self.assertEqual(([p["name"] for p in entry["doubtful"]], [p["name"] for p in entry["injured"]]), (["A"], ["B"]))
        self.assertEqual(entry["lineup"], "predicted")


# --- Part D: compressed storage -----------------------------------------------------------------------------------

class CompressedStoreTests(TempDir):
    def storage(self) -> ResearchStorage:
        return ResearchStorage(CollectorConfig(data_dir=self.tmp / "data"))

    def test_deterministic_json_gz(self) -> None:
        payload = {"b": [1, 2], "a": "Süper Lig", "c": None}
        reordered = {"c": None, "a": "Süper Lig", "b": [1, 2]}
        one, two = self.tmp / "one.json.gz", self.tmp / "two.json.gz"
        self.assertTrue(st.write_json_gz(one, payload))
        self.assertTrue(st.write_json_gz(two, reordered))
        self.assertEqual(one.read_bytes(), two.read_bytes())
        self.assertEqual(one.read_bytes()[:10], st.GZIP_HEADER)  # no file name, mtime 0
        self.assertEqual(gzip.decompress(one.read_bytes()), st.canonical_json_bytes(payload))
        self.assertEqual(st.gzip_bytes(b"x" * 1000), st.gzip_bytes(b"x" * 1000))
        self.assertFalse(st.write_json_gz(one, reordered))  # same content: not rewritten
        self.assertEqual(st.read_json_file(one), payload)

    def test_records_live_in_league_season_folders_and_an_unchanged_finished_match_is_not_rewritten(self) -> None:
        storage = self.storage()
        rec = record("1001")
        path = storage.save_normalized(rec)
        self.assertEqual(path.relative_to(storage.config.normalized_dir).as_posix(), "fotmob/EPL/2024-2025/1001.json.gz")
        before = (path.read_bytes(), path.stat().st_mtime_ns)
        refetched = copy.deepcopy(rec)
        refetched["updated_at_utc"] = "2026-12-02T10:00:00Z"
        refetched["freshness"]["fetched_at_utc"] = "2026-12-02T10:00:00Z"
        refetched["source"]["raw_sha256"] = "b" * 64
        storage.save_normalized(refetched)
        self.assertEqual((path.read_bytes(), path.stat().st_mtime_ns), before)
        self.assertEqual(storage.get_index_entry("fotmob", "1001")["updated_at_utc"], "2026-12-02T10:00:00Z")
        changed = copy.deepcopy(refetched)
        changed["xg"]["home_xg"] = 1.9
        storage.save_normalized(changed)
        self.assertEqual(storage.load_normalized("fotmob", "1001")["xg"]["home_xg"], 1.9)

    def test_plain_json_is_read_transparently_and_migrated(self) -> None:
        storage = self.storage()
        flat = storage.config.normalized_dir / "fotmob" / "1001.json"
        flat.parent.mkdir(parents=True)
        legacy = record("1001")
        legacy["schema_version"] = "1.0.0"
        flat.write_text(json.dumps(legacy, indent=2), encoding="utf-8")
        nested = storage.config.normalized_dir / "fotmob" / "EPL" / "2024-2025" / "1002.json"
        nested.parent.mkdir(parents=True)
        nested.write_text(json.dumps(record("1002")), encoding="utf-8")
        storage.save_normalized(record("1003"))
        self.assertEqual(storage.find_normalized_path("fotmob", "1001"), flat)
        self.assertEqual(storage.load_normalized("fotmob", "1001")["fixture_id"], "1001")
        self.assertEqual([r["fixture_id"] for r in storage.load_all_normalized("fotmob")], ["1001", "1002", "1003"])

        from football_research.collector import ResearchCollector
        from football_research.http_client import PoliteHttpClient
        from football_research.providers.fotmob import FotMobProvider

        cfg = storage.config
        client = PoliteHttpClient(cfg, transport=lambda *a, **k: (_ for _ in ()).throw(AssertionError("no request")))
        collector = ResearchCollector(config=cfg, provider=FotMobProvider(client, cfg), http_client=client)
        summary = collector.migrate_store()
        self.assertEqual((summary["migrated"], summary["plain_records_left"]), (2, 0))
        self.assertFalse(flat.exists() or nested.exists())
        migrated = storage.load_normalized("fotmob", "1001")
        self.assertEqual(migrated["schema_version"], "1.1.0")
        self.assertEqual(migrated["field_timing"]["fields"]["suspensions"], tm.AFTER_KICKOFF)
        trimmed = {k: v for k, v in migrated.items() if k not in ("field_timing", "schema_version")}
        self.assertEqual(trimmed, {k: v for k, v in legacy.items() if k != "schema_version"})
        self.assertTrue(storage.find_normalized_path("fotmob", "1001").name.endswith(".json.gz"))

    def test_export_from_store_rebuilds_byte_identically_without_any_request(self) -> None:
        storage = self.storage()
        for rec in (record("1001"), record("1002", season="2023/2024"), record("2001", league="UCL")):
            storage.save_normalized(rec)
        aliases = ta.write_alias_file({"schema_version": 1, "rule": "", "leagues": {
            "EPL": {"9825": {"fotmob_name": "Arsenal", "pipeline_name": "Arsenal", "source": "exact"}}}},
            self.tmp / "aliases.json")
        first, second = self.tmp / "first", self.tmp / "second"
        (second / "EPL").mkdir(parents=True)
        (second / "EPL" / "2018-2019.jsonl").write_text("{}\n")  # a stale file the rebuild removes
        common = ["--data-dir", str(storage.config.data_dir), "--aliases", str(aliases)]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["export-features", *common, "--features-dir", str(first)]), 0)
        with patch.object(cli, "_build_collector", side_effect=AssertionError("no collector")), \
                patch("football_research.http_client.PoliteHttpClient.__init__",
                      side_effect=AssertionError("no HTTP client")), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["export-features", "--from-store", *common, "--features-dir", str(second)]), 0)
        summary = json.loads(out.getvalue())
        self.assertEqual(summary["removed"], ["EPL/2018-2019.jsonl"])
        names = sorted(p.relative_to(first).as_posix() for p in first.rglob("*.jsonl"))
        self.assertEqual(names, sorted(p.relative_to(second).as_posix() for p in second.rglob("*.jsonl")))
        self.assertEqual(names, ["EPL/2023-2024.jsonl", "EPL/2024-2025.jsonl", "UCL/2024-2025.jsonl"])
        for name in names:
            self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())


class FailedRefetchKeepsTheBackupTests(Base):
    def test_a_failed_refetch_never_replaces_a_stored_record(self) -> None:
        served = {"page": page("4193490")}
        collector = self.collector(Site(lambda requested: served["page"]))
        collector.collect_fixtures(["4193490"])
        broken = page("4193490")
        del broken["props"]["pageProps"]["general"]["matchId"]
        served["page"] = broken
        result = collector.collect_fixtures(["4193490"], force_refresh=True)
        self.assertTrue(result["errors"][0]["kept_stored_record"])
        self.assertEqual(collector.storage.load_normalized("fotmob", "4193490")["collection_status"], "complete")


if __name__ == "__main__":
    unittest.main()
