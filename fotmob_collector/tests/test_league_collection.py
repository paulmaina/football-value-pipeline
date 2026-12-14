"""League identities, collect-league and coverage profiles (FotMob integration step 2, 1 Dec 2026; the probe was retired
3 Dec 2026)."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote

from football_research import leagues as lg
from football_research.cli import main as cli_main
from football_research.collector import ResearchCollector
from football_research.config import DEFAULT_ALLOWED_LEAGUE_IDS, DEFAULT_ALLOWED_LEAGUES, CollectorConfig
from football_research.http_client import HttpResponse, PoliteHttpClient
from football_research.normalization import TRACKED_RESEARCH_FIELDS
from football_research.providers.fotmob import FotMobProvider
from football_research.reporting import load_requirements, profile_names
from tests.fixtures import REPORT_NOW, build_rich_next_data_payload, with_kickoff, wrap_next_data_html

PAYLOADS = Path(__file__).with_name("payloads")
ROBOTS = "User-agent: *\nAllow: /\nDisallow: /api/*\nDisallow: /auth/*\n"
NORMAL_IDS = ["4506001", "4506002", "4506003", "4506004", "4506005", "4506006"]


def payload(name: str) -> dict:
    return json.loads((PAYLOADS / f"league_season_{name}.json").read_text(encoding="utf-8"))


LEAGUES = lg.load_leagues()
EPL, SERIE_A = LEAGUES["EPL"], LEAGUES["SerieA"]


class FakeSite:
    """Serves robots.txt, league pages by (league id, season) and a rich match page for any match URL."""

    def __init__(self, pages: dict[tuple[int, str], dict]) -> None:
        self.pages = pages
        self.requests: list[str] = []

    def __call__(self, url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
        self.requests.append(url)
        if url.endswith("/robots.txt"):
            return HttpResponse(url=url, status=200, headers={}, text=ROBOTS)
        if "/leagues/" in url:
            league_id = int(url.split("/leagues/")[1].split("/")[0])
            season = unquote(url.split("season=")[1]).replace("-", "/") if "season=" in url else None
            page = self.pages.get((league_id, season))
            if page is None:
                return HttpResponse(url=url, status=404, headers={}, text="not found")
            return HttpResponse(url=url, status=200, headers={"Content-Type": "text/html"}, text=wrap_next_data_html(page))
        fid = url.split("#")[-1] if "#" in url else url.rstrip("/").split("/")[-1]
        return HttpResponse(
            url=url, status=200, headers={"Content-Type": "text/html"},
            text=wrap_next_data_html(build_rich_next_data_payload(match_id=fid)),
        )

    def count(self, part: str) -> int:
        return sum(1 for url in self.requests if part in url)


def make_collector(tmp: Path, site: FakeSite, **overrides) -> ResearchCollector:
    cfg = CollectorConfig(data_dir=tmp, min_request_interval_seconds=0.0, request_jitter_seconds=0.0,
                          retry_backoff_seconds=0.0, **overrides)
    client = PoliteHttpClient(cfg, transport=site)
    return ResearchCollector(config=cfg, provider=FotMobProvider(client, cfg), http_client=client)


def quiet(argv: list[str], collector: ResearchCollector) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli_main(argv, collector_override=collector)
    return code, out.getvalue(), err.getvalue()


class LeagueIdentityTests(unittest.TestCase):
    def test_the_registry_gives_every_league_its_confirmed_fotmob_page(self) -> None:
        self.assertEqual(
            {k: (v.fotmob_id, v.slug, v.fotmob_name, v.season_format) for k, v in LEAGUES.items()},
            {
                "EPL": (47, "premier-league", "Premier League", "YYYY/YYYY"),
                "LaLiga": (87, "laliga", "LaLiga", "YYYY/YYYY"),
                "Bundesliga": (54, "bundesliga", "Bundesliga", "YYYY/YYYY"),
                "SerieA": (55, "serie", "Serie A", "YYYY/YYYY"),
                "Ligue1": (53, "ligue-1", "Ligue 1", "YYYY/YYYY"),
                "UCL": (42, "champions-league", "Champions League", "YYYY/YYYY"),
                "UEL": (73, "europa-league", "Europa League", "YYYY/YYYY"),
                "Eredivisie": (57, "eredivisie", "Eredivisie", "YYYY/YYYY"),
                "PrimeiraLiga": (61, "liga-portugal", "Liga Portugal", "YYYY/YYYY"),
                "SuperLig": (71, "super-lig", "Süper Lig", "YYYY/YYYY"),
                "Championship": (48, "championship", "Championship", "YYYY/YYYY"),
            },
        )
        self.assertEqual(EPL.fixtures_url(), "https://www.fotmob.com/leagues/47/fixtures/premier-league")

    def test_the_collection_allowlist_covers_the_registry_leagues_by_id_and_fotmob_name(self) -> None:
        self.assertEqual(set(DEFAULT_ALLOWED_LEAGUE_IDS), {str(v.fotmob_id) for v in LEAGUES.values()})
        self.assertTrue({v.fotmob_name for v in LEAGUES.values()} <= set(DEFAULT_ALLOWED_LEAGUES))
        cfg = CollectorConfig()
        self.assertTrue(cfg.is_allowed_league("Champions League Final Stage", "10000", "42"))
        self.assertFalse(cfg.is_allowed_league("Major League Soccer Playoff", "10000002", "130"))

    def test_seasons(self) -> None:
        self.assertEqual(lg.parse_season("2024/2025"), (2024, 2025))
        for bad in ("2024-2025", "2024/2026", "24/25", "2024", "", "2024/2025; rm"):
            with self.subTest(bad=bad), self.assertRaises(lg.LeagueSeasonError):
                lg.parse_season(bad)
        self.assertEqual(lg.season_url_values("2024/2025"), ["2024-2025", "2024/2025"])
        with self.assertRaises(lg.LeagueSeasonError):
            lg.get_league("MLS")


class ParseLeagueSeasonTests(unittest.TestCase):
    def test_a_normal_season_finds_every_match_and_none_from_another_season_or_competition(self) -> None:
        listing = lg.parse_league_season(payload("normal"), EPL, "2024/2025", source_url="u")
        self.assertEqual([m["fixture_id"] for m in listing["matches"]], NORMAL_IDS)
        self.assertTrue(all(m["finished"] for m in listing["matches"]))
        self.assertEqual(
            sorted((e["fixture_id"], e["reason"]) for e in listing["excluded"]),
            [("", "no_match_id"), ("4300001", "other_season"), ("4599001", "other_competition")],
        )
        first = listing["matches"][0]
        # Fetched from /match/<id>, never the listing's pageUrl, whose "#<id>" never reaches the server (step 2b).
        self.assertEqual(first["url"], "https://www.fotmob.com/match/4506001")
        self.assertEqual((first["kickoff_utc"], first["home_team"], first["away_team"], first["status"]),
                         ("2024-08-17T14:00:00Z", "Arsenal", "Wolves", "FT"))

    def test_postponed_and_cancelled_matches_are_listed_but_not_finished(self) -> None:
        listing = lg.parse_league_season(payload("postponed"), SERIE_A, "2023/2024")
        state = {m["fixture_id"]: (m["finished"], m["postponed"], m["cancelled"]) for m in listing["matches"]}
        self.assertEqual(state, {
            "4200001": (True, False, False),
            "4200002": (False, True, False),
            "4200003": (False, False, True),
            "4200004": (True, False, False),
            "4200005": (True, False, False),
            "4200006": (False, False, False),
        })
        self.assertEqual(listing["excluded"], [])

    def test_a_malformed_page_wrong_league_or_unavailable_season_raises(self) -> None:
        with self.assertRaisesRegex(lg.LeagueSeasonError, "no fixture list"):
            lg.parse_league_season(payload("malformed"), EPL, "2024/2025")
        with self.assertRaisesRegex(lg.LeagueSeasonError, "not SerieA"):
            lg.parse_league_season(payload("normal"), SERIE_A, "2024/2025")
        with self.assertRaisesRegex(lg.LeagueSeasonError, "no 2014/2015 season"):
            lg.parse_league_season(payload("normal"), EPL, "2014/2015")
        with self.assertRaises(lg.SeasonMismatchError):
            lg.parse_league_season(payload("normal"), EPL, "2023/2024")
        with self.assertRaisesRegex(lg.LeagueSeasonError, "malformed"):
            lg.parse_league_season({"props": {}}, EPL, "2024/2025")

    def test_uefa_knockout_matches_come_from_the_bracket_once(self) -> None:
        page = payload("normal")
        props = page["props"]["pageProps"]
        props["details"].update(id=42, name="Champions League")
        props["fixtures"]["allMatches"] = props["fixtures"]["allMatches"][:1]
        knockout = {"id": "4600001", "home": {"name": "Inter"}, "away": {"name": "Barcelona"},
                    "status": {"utcTime": "2025-05-06T19:00:00Z", "finished": True, "reason": {"short": "FT"}}}
        props["playoff"] = {"rounds": [{"matchups": [{"matches": [knockout, dict(knockout)]}]}]}
        listing = lg.parse_league_season(page, LEAGUES["UCL"], "2024/2025")
        self.assertEqual([m["fixture_id"] for m in listing["matches"]], ["4506001", "4600001"])

class CollectLeagueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.tmp = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_collects_oldest_first_stores_the_list_and_resumes_without_refetching(self) -> None:
        site = FakeSite({(47, "2024/2025"): payload("normal")})
        collector = make_collector(self.tmp, site)
        first = collector.collect_league("EPL", "2024/2025", limit=2)
        self.assertEqual([r["fixture_id"] for r in first["records"]], NORMAL_IDS[:2])
        self.assertEqual((first["league"]["listed"], first["league"]["this_run"], first["league"]["remaining"]), (6, 2, 4))
        self.assertEqual(first["profile"], "backfill")
        checkpoint = json.loads((self.tmp / "checkpoints" / "league_EPL_2024-2025.json").read_text(encoding="utf-8"))
        self.assertEqual([m["fixture_id"] for m in checkpoint["fixture_list"]], NORMAL_IDS)
        self.assertEqual((checkpoint["season_param"], checkpoint["fotmob_league_id"]), ("2024-2025", 47))
        self.assertEqual(sorted(checkpoint["completed_ids"]), NORMAL_IDS[:2])

        second = make_collector(self.tmp, site).collect_league("EPL", "2024/2025")
        self.assertEqual([r["fixture_id"] for r in second["records"]], NORMAL_IDS[2:])
        self.assertEqual(second["league"]["already_stored"], 2)
        self.assertFalse(second["league"]["list_fetched"])  # a finished season's stored list is reused
        third = make_collector(self.tmp, site).collect_league("EPL", "2024/2025")
        self.assertEqual((third["attempted"], third["league"]["already_stored"], third["league"]["remaining"]), (0, 6, 0))
        self.assertEqual(site.count("/leagues/"), 1)
        self.assertEqual(sorted(u.rsplit("/", 1)[-1] for u in site.requests if "/match/" in u), NORMAL_IDS)

    def test_a_stored_finished_match_is_skipped_even_without_the_checkpoint(self) -> None:
        site = FakeSite({(47, "2024/2025"): payload("normal")})
        make_collector(self.tmp, site).collect_league("EPL", "2024/2025", limit=1)
        path = self.tmp / "checkpoints" / "league_EPL_2024-2025.json"
        checkpoint = json.loads(path.read_text(encoding="utf-8"))
        checkpoint["completed_ids"] = []
        path.write_text(json.dumps(checkpoint), encoding="utf-8")
        again = make_collector(self.tmp, site).collect_league("EPL", "2024/2025", limit=1)
        self.assertEqual([r["fixture_id"] for r in again["records"]], ["4506002"])
        self.assertEqual(again["league"]["already_stored"], 1)

    def test_finished_only_skips_postponed_cancelled_and_unplayed_matches(self) -> None:
        site = FakeSite({(55, "2023/2024"): payload("postponed")})
        result = make_collector(self.tmp, site).collect_league("SerieA", "2023/2024", finished_only=True)
        self.assertEqual([r["fixture_id"] for r in result["records"]], ["4200001", "4200004", "4200005"])

    def test_the_second_season_format_is_tried_when_the_first_is_not_honoured(self) -> None:
        current = payload("normal")
        current["props"]["pageProps"]["details"]["selectedSeason"] = "2026/2027"

        class SlashOnly(FakeSite):
            def __call__(self, url, headers, timeout):
                if "season=2024-2025" in url:
                    self.requests.append(url)
                    return HttpResponse(url=url, status=200, headers={}, text=wrap_next_data_html(current))
                return super().__call__(url, headers, timeout)

        site = SlashOnly({(47, "2024/2025"): payload("normal")})
        result = make_collector(self.tmp, site).collect_league("EPL", "2024/2025", limit=1)
        self.assertEqual(site.count("/leagues/"), 2)
        self.assertEqual(result["league"]["listed"], 6)
        checkpoint = json.loads((self.tmp / "checkpoints" / "league_EPL_2024-2025.json").read_text(encoding="utf-8"))
        self.assertEqual(checkpoint["season_param"], "2024/2025")

        wrong = FakeSite({})
        wrong.pages = {(47, "2024/2025"): current}
        with self.assertRaisesRegex(lg.LeagueSeasonError, "served season '2026/2027'"):
            make_collector(Path(self.temp.name) / "other", wrong).collect_league("EPL", "2024/2025")

    def test_cli_collect_league(self) -> None:
        site = FakeSite({(47, "2024/2025"): payload("normal")})
        collector = make_collector(self.tmp, site)
        code, out, _ = quiet(["collect-league", "--league", "EPL", "--season", "2024/2025", "--limit", "1",
                              "--data-dir", str(self.tmp)], collector)
        self.assertEqual(code, 0)
        printed = json.loads(out)
        self.assertEqual((printed["league"]["this_run"], printed["profile"]), (1, "backfill"))
        self.assertNotIn("records", printed)
        for argv in (["--league", "MLS", "--season", "2024/2025"], ["--league", "EPL", "--season", "2024-2025"],
                     ["--league", "EPL", "--season", "2024/2025", "--limit", "0"]):
            with self.subTest(argv=argv):
                code, _, err = quiet(["collect-league", *argv, "--data-dir", str(self.tmp)], collector)
                self.assertEqual(code, 2)
                self.assertIn("ERROR", err)


class CoverageProfileTests(unittest.TestCase):
    def test_profiles(self) -> None:
        self.assertEqual(profile_names(), ["current", "backfill"])
        current = load_requirements()
        self.assertEqual(current["profile"], "current")
        self.assertEqual(current, load_requirements(profile="current"))
        self.assertEqual(len(current["phases"]["post_match"]["required"]), len(TRACKED_RESEARCH_FIELDS))
        backfill = load_requirements(profile="backfill")
        self.assertEqual(backfill["phases"]["post_match"]["required"], [
            "match_id", "league_name", "season", "kickoff_utc", "home_team", "away_team", "match_status",
            "goals_scored_conceded", "xg_match", "xga_match", "team_statistics",
        ])
        with self.assertRaisesRegex(ValueError, "Unknown coverage profile"):
            load_requirements(profile="lenient")

    def _ingest(self, data: Path, match_id: str, kickoff=None, **kwargs) -> None:
        payload = build_rich_next_data_payload(match_id=match_id, **kwargs)
        if kickoff is not None:
            with_kickoff(payload, kickoff)
        raw = data.parent / f"{match_id}.json"
        raw.write_text(json.dumps(payload), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli_main(["ingest-raw", "--file", str(raw), "--data-dir", str(data)]), 0)

    def _check(self, data: Path, *profile: str) -> tuple[int, dict]:
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()), patch.object(
            ResearchCollector, "_now", lambda self: REPORT_NOW
        ):
            code = cli_main(["report", "--data-dir", str(data), "--check", *profile])
        return code, json.loads(out.getvalue())

    def test_report_check_by_profile(self) -> None:
        """History (kickoff in 2025) is judged by backfill; --profile picks the verdict that fails the run."""
        old = REPORT_NOW.replace(year=2025)
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            self._ingest(data, "7001", kickoff=old, include_news=False)  # history, no team news: backfill meets
            code, printed = self._check(data, "--profile", "backfill")
            self.assertEqual((code, printed["requirements_profile"], printed["requirements_verdict"]), (0, "backfill", "MET"))
            markdown = (data / "reports" / "coverage_report.md").read_text(encoding="utf-8")
            self.assertIn("- Coverage profile: `backfill`", markdown)
            code, printed = self._check(data)  # current: no match in its scope, nothing to check
            self.assertEqual((code, printed["requirements_profile"], printed["requirements_verdict"]),
                             (0, "current", "NO MATCHES"))
            self._ingest(data, "7002", kickoff=old, include_stats_xg=False, include_shotmap=False)  # no xG
            code, printed = self._check(data, "--profile", "backfill")
            self.assertEqual(code, 3)
            code, printed = self._check(data)  # history missing xG never fails a current run
            self.assertEqual(code, 0)
            out = io.StringIO()
            with redirect_stdout(io.StringIO()), redirect_stderr(out):
                self.assertEqual(cli_main(["report", "--data-dir", str(data), "--profile", "lenient"]), 2)


if __name__ == "__main__":
    unittest.main()
