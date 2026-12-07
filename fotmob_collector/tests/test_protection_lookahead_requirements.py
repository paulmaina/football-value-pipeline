"""Request protection, look-ahead priority and coverage requirements (Paul, 1 Dec 2026)."""

from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from football_research import lookahead as la
from football_research.cli import main as cli_main
from football_research.collector import ResearchCollector
from football_research.config import CollectorConfig
from football_research.http_client import (
    AccessBlockedError,
    HttpResponse,
    PoliteHttpClient,
    RateLimiter,
    RequestBudgetExceeded,
)
from football_research.normalization import evaluate_field_presence, record_phase, unmet_requirements
from football_research.providers.fotmob import FotMobProvider, derive_season
from football_research.reporting import load_requirements
from tests.fixtures import REPORT_NOW, build_rich_next_data_payload, wrap_next_data_html

ROBOTS = "User-agent: *\nAllow: /\nDisallow: /api/*\n"


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def pre_match_payload(match_id: str, kickoff: datetime, home: str = "Arsenal", away: str = "Chelsea") -> dict:
    """A fixture before kickoff: no score, xG, team or player statistics, and no lineups yet."""
    payload = build_rich_next_data_payload(match_id=match_id, home_name=home, away_name=away)
    page = payload["props"]["pageProps"]
    for key in ("matchTimeUTCDate",):
        page["general"][key] = iso(kickoff)
    page["general"].update(started=False, finished=False)
    page["header"]["status"].update(utcTime=iso(kickoff), started=False, finished=False, scoreStr=None,
                                    reason=None)
    for team in page["header"]["teams"]:
        team.pop("score", None)
    content = page["content"]
    for key in ("stats", "playerStats", "shotmap"):
        content.pop(key, None)
    for side in ("homeTeam", "awayTeam"):
        content["lineup"][side].update(starters=[], subs=[], formation=None)
    return payload


class RateLimiterTests(unittest.TestCase):
    def test_gap_is_one_to_two_seconds_from_the_end_of_the_last_response(self) -> None:
        limiter = RateLimiter(1.0, 1.0, max_interval_seconds=8.0)
        clock = [100.0]
        sleeps: list[float] = []
        with patch("football_research.http_client.time.monotonic", side_effect=lambda: clock[0]), patch(
            "football_research.http_client.time.sleep", side_effect=sleeps.append
        ), patch("football_research.http_client.random.uniform", side_effect=[0.0, 1.0, 0.4]):
            limiter.wait_if_needed()  # first request: no wait
            clock[0] = 105.0  # a slow response finishes 5 s later
            limiter.mark_done()
            limiter.wait_if_needed()  # gap 1.0 + 0.0 from the response's end
            limiter.mark_done()
            limiter.wait_if_needed()  # 1.0 + 1.0
            limiter.mark_done()
            clock[0] = 105.2
            limiter.wait_if_needed()  # 1.0 + 0.4, 0.2 s already idle
        self.assertEqual([round(s, 2) for s in sleeps], [1.0, 2.0, 1.2])
        self.assertTrue(all(1.0 <= s <= 2.0 for s in sleeps[:2]))

    def test_slow_down_doubles_to_the_ceiling_and_crawl_delay_raises_the_floor(self) -> None:
        limiter = RateLimiter(1.0, 1.0, max_interval_seconds=8.0)
        for expected in (2.0, 4.0, 8.0, 8.0):
            limiter.slow_down()
            self.assertEqual(limiter.min_interval_seconds, expected)
        limiter = RateLimiter(1.0, 1.0, max_interval_seconds=8.0)
        limiter.respect_at_least(5)
        self.assertEqual(limiter.min_interval_seconds, 5.0)
        limiter.respect_at_least(None)
        limiter.respect_at_least(0.5)
        self.assertEqual(limiter.min_interval_seconds, 5.0)

    def test_defaults_are_one_second_plus_up_to_one_second_of_jitter(self) -> None:
        cfg = CollectorConfig()
        self.assertEqual((cfg.min_request_interval_seconds, cfg.request_jitter_seconds), (1.0, 1.0))
        with patch.dict("os.environ", {}, clear=True):
            cfg = CollectorConfig.from_env()
        self.assertEqual((cfg.min_request_interval_seconds, cfg.request_jitter_seconds), (1.0, 1.0))


class HttpProtectionTests(unittest.TestCase):
    def client(self, transport, **overrides) -> PoliteHttpClient:
        cfg = CollectorConfig(min_request_interval_seconds=0.0, retry_backoff_seconds=0.0, **overrides)
        return PoliteHttpClient(cfg, transport=transport)

    def test_robots_crawl_delay_is_honoured(self) -> None:
        def transport(url, headers, timeout):
            if url.endswith("/robots.txt"):
                return HttpResponse(url, 200, {}, "User-agent: *\nCrawl-delay: 4\nAllow: /\n")
            return HttpResponse(url, 200, {}, "<html></html>")

        client = PoliteHttpClient(CollectorConfig(), transport=transport)
        with patch("football_research.http_client.time.sleep"):
            client.get("https://www.fotmob.com/matches/a-vs-b/1")
        self.assertEqual(client._rate_limiter.min_interval_seconds, 4.0)

    def test_request_budget_stops_the_run(self) -> None:
        client = self.client(lambda url, h, t: HttpResponse(url, 200, {}, ROBOTS if "robots" in url else "ok"),
                             max_requests_per_run=3)
        client.get("https://www.fotmob.com/matches/a-vs-b/1")
        client.get("https://www.fotmob.com/matches/a-vs-b/2")
        with self.assertRaises(RequestBudgetExceeded):
            client.get("https://www.fotmob.com/matches/a-vs-b/3")
        self.assertEqual(client.requests_made, 3)
        self.assertTrue(issubclass(RequestBudgetExceeded, AccessBlockedError))

    def test_429_stops_without_retry_and_reports_retry_after(self) -> None:
        calls: list[str] = []

        def transport(url, headers, timeout):
            calls.append(url)
            if url.endswith("/robots.txt"):
                return HttpResponse(url, 200, {}, ROBOTS)
            return HttpResponse(url, 429, {"retry-after": "120"}, "")

        with self.assertRaisesRegex(AccessBlockedError, "Retry-After: 120"):
            self.client(transport, max_retries=3).get("https://www.fotmob.com/matches/a-vs-b/1")
        self.assertEqual(len(calls), 2)

    def test_server_errors_back_off_exponentially_and_widen_the_gap(self) -> None:
        def transport(url, headers, timeout):
            if url.endswith("/robots.txt"):
                return HttpResponse(url, 200, {}, ROBOTS)
            return HttpResponse(url, 503, {}, "")

        cfg = CollectorConfig(min_request_interval_seconds=1.0, request_jitter_seconds=0.0, max_retries=2,
                              retry_backoff_seconds=2.0)
        client = PoliteHttpClient(cfg, transport=transport)
        sleeps: list[float] = []
        with patch("football_research.http_client.time.sleep", side_effect=sleeps.append), patch(
            "football_research.http_client.random.uniform", side_effect=lambda a, b: b
        ):
            with self.assertRaises(Exception):
                client.get("https://www.fotmob.com/matches/a-vs-b/1")
        backoffs = [s for s in sleeps if s in (2.0, 4.0)]
        self.assertEqual(backoffs[:2], [2.0, 4.0])
        self.assertEqual(client._rate_limiter.min_interval_seconds, 8.0)


class ExtractionFixTests(unittest.TestCase):
    def setUp(self) -> None:
        cfg = CollectorConfig(min_request_interval_seconds=0.0)
        self.provider = FotMobProvider(PoliteHttpClient(cfg, transport=lambda *a: None), cfg)

    def extract(self, payload: dict) -> dict:
        return self.provider.extract_from_raw(payload, fixture_id="1", source_url="x").extracted_fields

    def test_a_suspension_typed_absence_counts_as_a_suspension(self) -> None:
        payload = build_rich_next_data_payload()
        payload["props"]["pageProps"]["content"]["lineup"]["homeTeam"]["unavailable"] = [
            {"id": 7, "name": "Banned Player", "unavailability": {"type": "suspension", "expectedReturn": "Next"}}
        ]
        fields = self.extract(payload)
        self.assertIn("Banned Player", [s["name"] for s in fields["suspensions"]])
        self.assertEqual(
            [s["category"] for s in fields["injuries_and_availability"] if s["name"] == "Banned Player"],
            ["suspension"],
        )

    def test_lineup_blocks_without_absences_are_a_known_zero_but_no_lineup_is_missing(self) -> None:
        payload = build_rich_next_data_payload()
        for side in ("homeTeam", "awayTeam"):
            payload["props"]["pageProps"]["content"]["lineup"][side].pop("unavailable")
        fields = self.extract(payload)
        presence = evaluate_field_presence(fields)
        self.assertTrue(presence["injuries_availability"])
        self.assertTrue(presence["suspensions"])
        payload["props"]["pageProps"]["content"].pop("lineup")
        presence = evaluate_field_presence(self.extract(payload))
        self.assertFalse(presence["injuries_availability"])
        self.assertFalse(presence["suspensions"])

    def test_season_is_derived_from_kickoff_and_flagged(self) -> None:
        self.assertEqual(derive_season("2026-11-30T17:30:00Z", "ENG"), "2026/2027")
        self.assertEqual(derive_season("2027-03-01T17:30:00Z", "ESP"), "2026/2027")
        self.assertEqual(derive_season("Sat, Nov 28, 2026, 19:30 UTC", "USA"), "2026")
        self.assertIsNone(derive_season("", "ENG"))
        payload = build_rich_next_data_payload()
        extracted = self.provider.extract_from_raw(payload, fixture_id="1", source_url="x")
        self.assertNotIn("season_derived", extracted.extracted_fields["league_season"])  # FotMob's own label wins
        payload["props"]["pageProps"]["content"]["matchFacts"]["infoBox"]["Tournament"].pop("seasonName")
        extracted = self.provider.extract_from_raw(payload, fixture_id="1", source_url="x")
        self.assertEqual(extracted.extracted_fields["league_season"]["season"], "2026/2027")
        self.assertTrue(extracted.field_provenance["season"]["derived"])


class LookaheadTests(unittest.TestCase):
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.csv = self.root / "predictions.csv"
        with self.csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["league", "kickoff_utc", "home_team", "away_team"])
            writer.writerow(["EPL", iso(self.now + timedelta(hours=10)), "Arsenal", "Chelsea"])
            writer.writerow(["SerieA", iso(self.now + timedelta(hours=60)), "Inter", "Milan"])  # beyond 48 h
            writer.writerow(["LaLiga", iso(self.now - timedelta(hours=1)), "Sevilla", "Betis"])

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_a_field_longer_than_csvs_default_limit_is_read(self) -> None:
        """The forecast file's team_research_json passed 131,072 characters (6 Dec 2026): reading it raised."""
        path = self.root / "long.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["league", "kickoff_utc", "home_team", "away_team", "team_research_json"])
            writer.writerow(["EPL", iso(self.now + timedelta(hours=10)), "Arsenal", "Chelsea", "x" * 200_000])
        previous = csv.field_size_limit(131072)  # the default, whatever an earlier test set
        try:
            fixtures = la.load_lookahead(path, now=self.now)
        finally:
            csv.field_size_limit(max(previous, csv.field_size_limit()))
        self.assertEqual([(f.home_team, f.away_team) for f in fixtures], [("Arsenal", "Chelsea")])

    def test_loads_only_the_window_and_matches_names_loosely(self) -> None:
        fixtures = la.load_lookahead(self.csv, now=self.now)  # the 48-hour default (FotMob automated, 3 Dec 2026)
        self.assertEqual([(f.home_team, f.away_team) for f in fixtures], [("Arsenal", "Chelsea")])
        self.assertEqual(len(la.load_lookahead(self.csv, now=self.now, hours=72)), 2)
        self.assertTrue(la.same_team("Arsenal FC", "arsenal"))
        self.assertTrue(la.same_team("FC Bayern München", "Bayern Munchen"))
        self.assertFalse(la.same_team("Arsenal", "Chelsea"))
        self.assertEqual(la.slug_teams("arsenal-vs-chelsea"), ("arsenal", "chelsea"))
        self.assertEqual(la.load_lookahead(self.root / "missing.csv"), [])
        self.assertEqual(la.priority("arsenal-vs-chelsea", None, fixtures, self.now), la.IN_WINDOW)
        self.assertEqual(la.priority("inter-vs-milan", None, fixtures, self.now), la.UNKNOWN)
        known_late = {"kickoff_utc": iso(self.now + timedelta(hours=50))}
        self.assertEqual(la.priority("arsenal-vs-chelsea", known_late, fixtures, self.now), la.OUT_OF_WINDOW)

    def collector(self, transport) -> ResearchCollector:
        cfg = CollectorConfig(data_dir=self.root / "data", min_request_interval_seconds=0.0,
                              retry_backoff_seconds=0.0)
        client = PoliteHttpClient(cfg, transport=transport)
        collector = ResearchCollector(cfg, provider=FotMobProvider(client, cfg), http_client=client)
        collector.lookahead_file = self.csv
        collector._now = lambda: self.now  # type: ignore[method-assign]
        return collector

    def test_collect_fixture_fetches_the_look_ahead_first_and_reports_readiness(self) -> None:
        fetched: list[str] = []

        def transport(url, headers, timeout):
            if url.endswith("/robots.txt"):
                return HttpResponse(url, 200, {}, ROBOTS)
            fid = url.rsplit("/", 1)[-1]
            fetched.append(fid)
            if fid == "3001":
                payload = pre_match_payload("3001", self.now + timedelta(hours=10))
            else:
                payload = build_rich_next_data_payload(match_id=fid, home_name="Inter", away_name="Milan")
            return HttpResponse(url, 200, {}, wrap_next_data_html(payload))

        collector = self.collector(transport)
        result = collector.collect_fixtures([
            "https://www.fotmob.com/matches/inter-vs-milan/3002",
            "https://www.fotmob.com/matches/arsenal-vs-chelsea/3001",
        ])
        self.assertEqual(fetched, ["3001", "3002"])
        self.assertEqual(result["lookahead"]["in_window"], ["3001"])
        self.assertEqual(result["lookahead"]["missing_required_fields"], {})

        report, _, md_path = collector.generate_coverage_report()
        self.assertTrue(report["requirements"]["met"], report["requirements"])
        self.assertEqual(report["requirements"]["records_by_phase"], {"pre_match": 1, "post_match": 1})
        self.assertEqual(report["key_availability"]["xg_availability"]["applicable"], 1)
        self.assertEqual(report["field_coverage"]["lineups_formations"]["status"], "met")
        self.assertEqual(report["lookahead"]["ready"], 1)
        self.assertEqual(report["lookahead"]["rows"][0]["fotmob_fixture_id"], "3001")
        md = md_path.read_text(encoding="utf-8")
        self.assertIn("Verdict: **MET**", md)
        self.assertIn("Look-ahead Readiness (next 48 hours)", md)

    def test_transient_failures_trip_the_breaker_and_look_ahead_failures_are_retried(self) -> None:
        attempts: dict[str, int] = {}

        def transport(url, headers, timeout):
            if url.endswith("/robots.txt"):
                return HttpResponse(url, 200, {}, ROBOTS)
            fid = url.rsplit("/", 1)[-1]
            attempts[fid] = attempts.get(fid, 0) + 1
            if fid == "3001" and attempts[fid] <= 3:  # first pass fails all retries, the end-of-run retry works
                return HttpResponse(url, 502, {}, "")
            return HttpResponse(url, 200, {}, wrap_next_data_html(
                pre_match_payload(fid, self.now + timedelta(hours=10))))

        collector = self.collector(transport)
        result = collector.collect_fixtures(["https://www.fotmob.com/matches/arsenal-vs-chelsea/3001"])
        self.assertEqual(result["lookahead"]["retried"], ["3001"])
        self.assertEqual(result["errors"], [])
        self.assertIsNone(result["aborted_reason"])

        collector = self.collector(lambda url, h, t: HttpResponse(url, 200, {}, ROBOTS) if "robots" in url
                                   else HttpResponse(url, 500, {}, ""))
        refs = [f"https://www.fotmob.com/matches/x-vs-y/{4000 + i}" for i in range(5)]
        result = collector.collect_fixtures(refs)
        self.assertIn("3 fixtures failed in a row", result["aborted_reason"])
        self.assertEqual(result["attempted"], 3)

        # Unknown match IDs (404) are not a sign of strain: the run carries on through all of them.
        collector = self.collector(lambda url, h, t: HttpResponse(url, 200, {}, ROBOTS) if "robots" in url
                                   else HttpResponse(url, 404, {}, ""))
        result = collector.collect_fixtures(refs)
        self.assertIsNone(result["aborted_reason"])
        self.assertEqual(result["attempted"], 5)

    def test_update_fixtures_refreshes_the_look_ahead_and_finished_pre_match_records_first(self) -> None:
        state = {"finished": False}

        def transport(url, headers, timeout):
            if url.endswith("/robots.txt"):
                return HttpResponse(url, 200, {}, ROBOTS)
            fid = url.rsplit("/", 1)[-1]
            if fid == "5001":
                payload = pre_match_payload("5001", self.now + timedelta(hours=10))
            elif state["finished"]:
                payload = build_rich_next_data_payload(match_id=fid, home_name="Inter", away_name="Milan")
                payload["props"]["pageProps"]["general"]["matchTimeUTCDate"] = iso(self.now - timedelta(hours=8))
            else:
                payload = pre_match_payload(fid, self.now - timedelta(hours=8), "Inter", "Milan")
            return HttpResponse(url, 200, {}, wrap_next_data_html(payload))

        collector = self.collector(transport)
        collector.collect_fixtures([
            "https://www.fotmob.com/matches/inter-vs-milan/5002",
            "https://www.fotmob.com/matches/arsenal-vs-chelsea/5001",
        ])
        # Nothing in the look-ahead misses a field and both are fresh: only the pre-match record that has
        # kicked off since is due (its post-match statistics).
        state["finished"] = True
        result = collector.update_collected_fixtures(stale_only=True)
        self.assertEqual([r["fixture_id"] for r in result["records"]], ["5002"])
        record = collector.storage.load_normalized("fotmob", "5002")
        self.assertEqual(record_phase(record), "post_match")
        self.assertEqual(unmet_requirements(record, load_requirements()), [])
        result = collector.update_collected_fixtures(stale_only=False)
        self.assertEqual([r["fixture_id"] for r in result["records"]], ["5001", "5002"])


class CliTests(unittest.TestCase):
    def test_jitter_and_budget_flags_override_the_environment_only_when_given(self) -> None:
        from football_research.cli import _build_collector, build_parser

        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            "os.environ", {"RESEARCH_REQUEST_JITTER_SECONDS": "0.5", "RESEARCH_MAX_REQUESTS": "40"}
        ):
            args = build_parser().parse_args(["report", "--data-dir", tmp])
            cfg = _build_collector(args).config
            self.assertEqual((cfg.min_request_interval_seconds, cfg.request_jitter_seconds,
                              cfg.max_requests_per_run), (1.0, 0.5, 40))
            args = build_parser().parse_args(["report", "--data-dir", tmp, "--jitter", "1", "--max-requests", "9"])
            cfg = _build_collector(args).config
            self.assertEqual((cfg.request_jitter_seconds, cfg.max_requests_per_run), (1.0, 9))

    def test_report_check_exits_3_when_requirements_fail_and_renormalize_needs_no_network(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            raw = Path(tmp) / "raw.json"
            payload = build_rich_next_data_payload(match_id="7001", include_news=False)
            raw.write_text(json.dumps(payload), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli_main(["ingest-raw", "--file", str(raw), "--data-dir", str(data)]), 0)
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err), patch.object(
                ResearchCollector, "_now", lambda self: REPORT_NOW
            ):
                self.assertEqual(cli_main(["report", "--data-dir", str(data), "--check"]), 3)
            self.assertFalse(json.loads(out.getvalue())["requirements_met"])
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli_main(["report", "--data-dir", str(data)]), 0)
            out = io.StringIO()
            with redirect_stdout(out), patch(
                "football_research.http_client.PoliteHttpClient._raw_request",
                side_effect=AssertionError("no request"),
            ):
                self.assertEqual(cli_main(["renormalize", "--data-dir", str(data)]), 0)
            self.assertEqual(json.loads(out.getvalue())["renormalized"], ["7001"])

    def test_report_check_on_an_empty_store_says_no_fixtures_stored_and_does_not_fail(self) -> None:
        """No store at all, then an index with no fixtures (the committed store after the 1 Dec 2026 clean-up)."""
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            fixtures = Path(tmp) / "lookahead.csv"
            kickoff = iso(datetime.now(timezone.utc) + timedelta(hours=3))
            fixtures.write_text(f"league,kickoff_utc,home_team,away_team\nE0,{kickoff},Arsenal,Chelsea\n",
                                encoding="utf-8")
            for setup in ("no data folder", "empty index"):
                if setup == "empty index":
                    data.mkdir(parents=True, exist_ok=True)
                    (data / "index.json").write_text(
                        json.dumps({"schema_version": "1.0.0", "updated_at_utc": None, "fixtures": {}}),
                        encoding="utf-8")
                with self.subTest(setup=setup):
                    out, err = io.StringIO(), io.StringIO()
                    with redirect_stdout(out), redirect_stderr(err):
                        code = cli_main(["report", "--data-dir", str(data), "--check",
                                         "--lookahead-file", str(fixtures), "--lookahead-hours", "24"])
                    self.assertEqual(code, 0)
                    printed = json.loads(out.getvalue())
                    self.assertIsNone(printed["requirements_met"])
                    self.assertEqual(printed["requirements_verdict"], "NO FIXTURES STORED")
                    self.assertEqual(printed["summary"]["fixtures_stored"], 0)
                    self.assertIn("No fixtures stored; nothing to check.", err.getvalue())
                    report = json.loads((data / "reports" / "coverage_report.json").read_text(encoding="utf-8"))
                    self.assertEqual(report["lookahead"]["not_collected"], 1)
                    markdown = (data / "reports" / "coverage_report.md").read_text(encoding="utf-8")
                    self.assertIn("- Verdict: **NO FIXTURES STORED** (the store holds no fixtures", markdown)
                    self.assertNotIn("**MET**", markdown)
                    # The workflow's summary step quotes this section; it must still be there.
                    self.assertIn("## Data Freshness", markdown)


if __name__ == "__main__":
    unittest.main()
