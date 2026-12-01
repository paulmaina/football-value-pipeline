"""Tests for storage, duplicates, checkpoints, exports, coverage reports, and CLI."""

from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from football_research.cli import main as cli_main
from football_research.collector import ResearchCollector
from football_research.config import CollectorConfig
from football_research.http_client import HttpResponse, PoliteHttpClient
from football_research.providers.fotmob import FotMobProvider
from football_research.fotmob_research import main as legacy_entry_main
from tests.fixtures import REPORT_NOW, build_rich_next_data_payload, wrap_next_data_html


class StorageCollectorCliTests(unittest.TestCase):
    def _make_collector(self, tmp_dir: Path, transport) -> ResearchCollector:
        cfg = CollectorConfig(
            data_dir=tmp_dir,
            min_request_interval_seconds=0.0,
            retry_backoff_seconds=0.0,
            stale_after_hours=12.0,
        )
        client = PoliteHttpClient(cfg, transport=transport)
        provider = FotMobProvider(client, cfg)
        return ResearchCollector(config=cfg, provider=provider, http_client=client)

    def test_storage_duplicates_incremental_update_and_checkpoints(self) -> None:
        fetch_count = 0

        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            nonlocal fetch_count
            if url.endswith("/robots.txt"):
                return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
            fetch_count += 1
            payload = build_rich_next_data_payload(match_id="1001")
            return HttpResponse(url=url, status=200, headers={"Content-Type": "text/html"}, text=wrap_next_data_html(payload))

        with tempfile.TemporaryDirectory() as tmp:
            collector = self._make_collector(Path(tmp), transport)

            # Duplicate IDs in same batch -> only fetched once
            res1 = collector.collect_fixtures(
                [
                    "https://www.fotmob.com/matches/a-vs-b/1001",
                    "https://www.fotmob.com/matches/a-vs-b/1001",
                ]
            )
            self.assertEqual(fetch_count, 1)
            self.assertEqual(res1["attempted"], 1)
            self.assertEqual(len(res1["skipped"]), 1)
            self.assertEqual(res1["skipped"][0]["reason"], "duplicate_in_batch")

            # Raw and normalized saved separately
            raw_file = collector.storage.raw_path("fotmob", "1001")
            norm_file = collector.storage.find_normalized_path("fotmob", "1001")
            self.assertTrue(raw_file.exists())
            self.assertTrue(norm_file is not None and norm_file.name.endswith(".json.gz"))

            first_norm = collector.storage.load_normalized("fotmob", "1001")
            first_collected_at = first_norm["collected_at_utc"]

            # Second run without force -> skipped due to fresh cache
            res2 = collector.collect_fixtures(["https://www.fotmob.com/matches/a-vs-b/1001"])
            self.assertEqual(fetch_count, 1)
            self.assertEqual(res2["skipped"][0]["reason"], "fresh_cache_hit")

            # Force update preserves original collected_at_utc
            res3 = collector.collect_fixtures(
                ["https://www.fotmob.com/matches/a-vs-b/1001"], force_refresh=True
            )
            self.assertEqual(fetch_count, 2)
            self.assertEqual(res3["attempted"], 1)
            updated_norm = collector.storage.load_normalized("fotmob", "1001")
            self.assertEqual(updated_norm["collected_at_utc"], first_collected_at)

            # Checkpoint file persisted
            cp_file = collector.storage.checkpoint_path(res1["run_id"])
            self.assertTrue(cp_file.exists())

    def test_coverage_report_and_exports(self) -> None:
        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            if url.endswith("/robots.txt"):
                return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
            if "2001" in url:
                p = build_rich_next_data_payload(match_id="2001", include_stats_xg=True)
            elif "2002" in url:
                p = build_rich_next_data_payload(
                    match_id="2002",
                    include_stats_xg=False,
                    include_shotmap=False,
                    include_unavailable=False,
                    include_news=False,
                )
                p["props"]["pageProps"]["content"].pop("playerStats", None)
                p["props"]["pageProps"]["content"].pop("lineup", None)
            else:
                return HttpResponse(url=url, status=404, headers={}, text="")
            return HttpResponse(url=url, status=200, headers={"Content-Type": "text/html"}, text=wrap_next_data_html(p))

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            collector = self._make_collector(tmp_path, transport)
            collector.collect_fixtures(
                [
                    "https://www.fotmob.com/matches/a-vs-b/2001",
                    "https://www.fotmob.com/matches/c-vs-d/2002",
                    "https://www.fotmob.com/matches/e-vs-f/9999",
                ]
            )

            collector._now = lambda: REPORT_NOW  # type: ignore[method-assign]  # keeps 30 Nov 2026 "recent"
            report, json_path, md_path = collector.generate_coverage_report()
            self.assertTrue(json_path.exists())
            self.assertTrue(md_path.exists())
            self.assertEqual(report["summary"]["fixtures_attempted"], 3)
            self.assertEqual(report["summary"]["fixtures_successfully_collected"], 1)
            self.assertEqual(report["summary"]["fixtures_partially_collected"], 1)
            self.assertEqual(report["summary"]["collection_failures"], 1)
            self.assertEqual(report["key_availability"]["xg_availability"]["count"], 1)
            # The failed fixture has no finished flag, so xG does not apply to it: one of two applicable records.
            self.assertEqual(report["key_availability"]["xg_availability"]["applicable"], 2)
            self.assertAlmostEqual(report["key_availability"]["xg_availability"]["percent"], 50.0)
            self.assertFalse(report["requirements"]["met"])
            missing = {f["fixture_id"]: f["missing_required_fields"]
                       for f in report["requirements"]["fixtures_missing_required_fields"]}
            self.assertEqual(missing["9999"], ["collection_failed"])
            self.assertIn("xg_match", missing["2002"])
            self.assertNotIn("2001", missing)

            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("Football Research Data Coverage Report", md_text)
            self.assertIn("xG availability", md_text)
            self.assertIn("Collection Limitations", md_text)
            self.assertIn("Verdict: **NOT MET**", md_text)

            # Test exports (JSON, JSONL, CSV)
            records = collector.storage.load_all_normalized()
            csv_out = collector.storage.export_records(records, tmp_path / "out.csv", fmt="csv")
            jsonl_out = collector.storage.export_records(records, tmp_path / "out.jsonl", fmt="jsonl")
            self.assertTrue(csv_out.exists())
            self.assertTrue(jsonl_out.exists())
            with csv_out.open("r", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 3)

    def test_cli_commands_and_local_listing_and_sitemap(self) -> None:
        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            if url.endswith("/robots.txt"):
                return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\nDisallow: /api/*\n")
            if url.endswith("/sitemap/en/matches.xml"):
                return HttpResponse(
                    url=url,
                    status=200,
                    headers={"Content-Type": "application/xml"},
                    text='<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>https://www.fotmob.com/sitemap/en/matches/1.xml</loc></sitemap></sitemapindex>',
                )
            if url.endswith("/sitemap/en/matches/1.xml"):
                return HttpResponse(
                    url=url,
                    status=200,
                    headers={"Content-Type": "application/xml"},
                    text='<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://www.fotmob.com/matches/a-vs-b/3001</loc></url></urlset>',
                )
            if "3001" in url or "3002" in url:
                fid = "3001" if "3001" in url else "3002"
                return HttpResponse(
                    url=url,
                    status=200,
                    headers={"Content-Type": "text/html"},
                    text=wrap_next_data_html(build_rich_next_data_payload(match_id=fid)),
                )
            if url.startswith("https://www.fotmob.com/?date="):
                return HttpResponse(
                    url=url,
                    status=200,
                    headers={"Content-Type": "text/html"},
                    text=wrap_next_data_html({"props": {"pageProps": {"appFallback": {}}}}),
                )
            return HttpResponse(url=url, status=404, headers={}, text="")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            collector = self._make_collector(tmp_path, transport)

            # 1. capabilities
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["capabilities", "--data-dir", str(tmp_path)], collector_override=collector)
            self.assertEqual(rc, 0)
            self.assertIn('"official_api": false', buf.getvalue())

            # 2. collect-date without listing file -> cleanly returns code 2 (DiscoveryUnavailableError)
            rc_date_fail = cli_main(
                ["collect-date", "--date", "20261130", "--data-dir", str(tmp_path)],
                collector_override=collector,
            )
            self.assertEqual(rc_date_fail, 2)

            # 3. collect-date with a local listing file (league filter: allowed leagues only)
            listing_path = tmp_path / "listing.json"
            listing_path.write_text(
                json.dumps(
                    {
                        "leagues": [
                            {
                                "id": 47,
                                "name": "Premier League",
                                "matches": [
                                    {"id": "3002", "pageUrl": "/matches/arsenal-vs-chelsea/3002"}
                                ],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_league = cli_main(
                    [
                        "collect-date",
                        "--date",
                        "20261130",
                        "--listing-file",
                        str(listing_path),
                        "--data-dir",
                        str(tmp_path),
                    ],
                    collector_override=collector,
                )
            self.assertEqual(rc_league, 0)
            self.assertEqual(json.loads(buf.getvalue())["attempted"], 1)

            # 4. collect-sitemap
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_site = cli_main(
                    ["collect-sitemap", "--limit", "1", "--data-dir", str(tmp_path)],
                    collector_override=collector,
                )
            self.assertEqual(rc_site, 0)
            self.assertEqual(json.loads(buf.getvalue())["attempted"], 1)

            # 5. ingest-raw
            raw_input = tmp_path / "raw_input.json"
            raw_input.write_text(
                json.dumps(build_rich_next_data_payload(match_id="4001")), encoding="utf-8"
            )
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_raw = cli_main(
                    ["ingest-raw", "--file", str(raw_input), "--data-dir", str(tmp_path)],
                    collector_override=collector,
                )
            self.assertEqual(rc_raw, 0)
            self.assertEqual(json.loads(buf.getvalue())["fixture_id"], "4001")

            # 6. inspect-fields (catalog + specific fixture)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_insp1 = cli_main(["inspect-fields", "--data-dir", str(tmp_path)], collector_override=collector)
            self.assertEqual(rc_insp1, 0)
            self.assertTrue(len(json.loads(buf.getvalue())) >= 10)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_insp2 = cli_main(
                    ["inspect-fields", "--fixture-id", "4001", "--data-dir", str(tmp_path)],
                    collector_override=collector,
                )
            self.assertEqual(rc_insp2, 0)
            self.assertEqual(json.loads(buf.getvalue())["fixture_id"], "4001")

            # 7. report & export & update-fixtures
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_rep = cli_main(["report", "--data-dir", str(tmp_path)], collector_override=collector)
            self.assertEqual(rc_rep, 0)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_exp = cli_main(
                    ["export", "--format", "json", "--data-dir", str(tmp_path)],
                    collector_override=collector,
                )
            self.assertEqual(rc_exp, 0)
            self.assertEqual(json.loads(buf.getvalue())["exported_records"], 3)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_upd = cli_main(
                    ["update-fixtures", "--all", "--data-dir", str(tmp_path)],
                    collector_override=collector,
                )
            self.assertEqual(rc_upd, 0)

            # 8. legacy wrapper help check
            buf = io.StringIO()
            with redirect_stdout(buf):
                with self.assertRaises(SystemExit) as cm:
                    legacy_entry_main(["--help"])
            self.assertEqual(cm.exception.code, 0)
            self.assertIn("collect-fixture", buf.getvalue())

    def test_collection_is_limited_to_configured_leagues(self) -> None:
        fetch_count = 0

        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            nonlocal fetch_count
            if url.endswith("/robots.txt"):
                return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
            fetch_count += 1
            fixture_id = "5001" if "5001" in url else "5002"
            payload = build_rich_next_data_payload(match_id=fixture_id)
            if fixture_id == "5001":
                payload["props"]["pageProps"]["general"]["leagueName"] = "MLS"
                payload["props"]["pageProps"]["content"]["matchFacts"]["infoBox"]["Tournament"]["leagueName"] = "MLS"
            return HttpResponse(
                url=url,
                status=200,
                headers={"Content-Type": "text/html"},
                text=wrap_next_data_html(payload),
            )

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            collector = self._make_collector(tmp_path, transport)
            listing_path = tmp_path / "listing.json"
            listing_path.write_text(
                json.dumps(
                    {
                        "leagues": [
                            {
                                "id": 999,
                                "name": "MLS",
                                "matches": [{"id": "5001", "pageUrl": "/matches/a-vs-b/5001"}],
                            },
                            {
                                "id": 47,
                                "name": "Premier League",
                                "matches": [{"id": "5002", "pageUrl": "/matches/a-vs-b/5002"}],
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )

            result = collector.collect_by_date(
                "20261130", listing_file=listing_path, max_matches=10
            )

            self.assertEqual(result["attempted"], 1)
            self.assertEqual(fetch_count, 1)
            self.assertTrue(all(r["reason"] != "league_not_allowed" for r in result["skipped"]))
            self.assertIsNotNone(collector.storage.find_normalized_path("fotmob", "5002"))
            self.assertIsNone(collector.storage.find_normalized_path("fotmob", "5001"))


if __name__ == "__main__":
    unittest.main()
