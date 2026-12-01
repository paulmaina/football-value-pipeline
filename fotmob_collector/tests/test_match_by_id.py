"""Fetching a match by its ID and never accepting another match (FotMob integration step 2b, 1 Dec 2026).

On 1 Dec 2026 the probe requested listing URLs such as /matches/arsenal-vs-manchester-united/3c3mu0#4193490. The
"#<id>" fragment never reaches the server, so FotMob served the pair's latest or next meeting (112 of 186 pages).
The collector now fetches /match/<id>, verifies the served general.matchId and identifies competitions by number.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from football_research import leagues as lg
from football_research.collector import ResearchCollector
from football_research.config import CollectorConfig
from football_research.http_client import HttpResponse, PoliteHttpClient
from football_research.providers.fotmob import FotMobProvider
from tests.fixtures import build_rich_next_data_payload, wrap_next_data_html

ROBOTS = "User-agent: *\nAllow: /\nDisallow: /api/*\nDisallow: /auth/*\n"
REQUESTED, SERVED = "4193490", "5795566"


def page(match_id: str, finished: bool = True, league_id=47, parent_league_id=47, league_name="Premier League",
         kickoff: str = "2023-09-03T15:30:00.000Z") -> dict:
    payload = build_rich_next_data_payload(match_id=match_id)
    general = payload["props"]["pageProps"]["general"]
    general.update(leagueId=league_id, parentLeagueId=parent_league_id, leagueName=league_name,
                   matchTimeUTCDate=kickoff, started=finished, finished=finished)
    payload["props"]["pageProps"]["header"]["status"].update(utcTime=kickoff, started=finished, finished=finished)
    return payload


class Site:
    """robots.txt, then whatever page ``serve`` gives for the requested ID (taken from /match/<id>)."""

    def __init__(self, serve) -> None:
        self.serve = serve
        self.requests: list[str] = []

    def __call__(self, url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
        self.requests.append(url)
        if url.endswith("/robots.txt"):
            return HttpResponse(url, 200, {}, ROBOTS)
        if "/leagues/" in url:
            return HttpResponse(url, 200, {"Content-Type": "text/html"}, wrap_next_data_html(self.serve("league")))
        requested = url.rsplit("/", 1)[-1]
        return HttpResponse(url, 200, {"Content-Type": "text/html"}, wrap_next_data_html(self.serve(requested)))

    def match_requests(self) -> list[str]:
        return [u for u in self.requests if "/match/" in u]


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmp_dir.name)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def collector(self, site: Site) -> ResearchCollector:
        cfg = CollectorConfig(data_dir=self.tmp, min_request_interval_seconds=0.0, request_jitter_seconds=0.0,
                              retry_backoff_seconds=0.0)
        client = PoliteHttpClient(cfg, transport=site)
        return ResearchCollector(config=cfg, provider=FotMobProvider(client, cfg), http_client=client)

    def index(self) -> dict:
        return json.loads((self.tmp / "index.json").read_text(encoding="utf-8"))


class MatchUrlTests(Base):
    def test_the_working_url_form_builds_from_the_id(self) -> None:
        self.assertEqual(lg.match_url("4193490"), "https://www.fotmob.com/match/4193490")
        self.assertEqual(lg.match_url(4216402), "https://www.fotmob.com/match/4216402")
        for bad in ("3c3mu0", "", None, "12", "4193490#x"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                lg.match_url(bad)

    def test_every_reference_resolves_to_its_match_id_and_the_match_url(self) -> None:
        provider = FotMobProvider(PoliteHttpClient(CollectorConfig(data_dir=self.tmp)), CollectorConfig(data_dir=self.tmp))
        cases = {
            "4193490": (REQUESTED, None),
            "https://www.fotmob.com/match/4193490": (REQUESTED, None),
            "https://www.fotmob.com/en-GB/match/4193490": (REQUESTED, None),
            "https://www.fotmob.com/matches/arsenal-vs-manchester-united/3c3mu0#4193490": (
                REQUESTED, "arsenal-vs-manchester-united"),
            "/matches/arsenal-vs-manchester-united/3c3mu0#4193490": (REQUESTED, "arsenal-vs-manchester-united"),
            "https://www.fotmob.com/matches/a-vs-b/4193490": (REQUESTED, "a-vs-b"),
        }
        for ref, (fid, slug) in cases.items():
            with self.subTest(ref=ref):
                candidate = provider.resolve_fixture(ref)
                self.assertEqual((candidate.fixture_id, candidate.slug), (fid, slug))
                self.assertEqual(candidate.url, "https://www.fotmob.com/match/4193490")
        # A slug URL without "#<id>" names a team pair, not a match.
        with self.assertRaisesRegex(ValueError, "names no FotMob match ID"):
            provider.resolve_fixture("https://www.fotmob.com/matches/arsenal-vs-manchester-united/3c3mu0")

    def test_the_fetch_uses_the_id_even_when_the_listing_gave_a_fragment_url(self) -> None:
        site = Site(lambda requested: page(requested))
        collector = self.collector(site)
        result = collector.collect_fixtures(
            ["https://www.fotmob.com/matches/arsenal-vs-manchester-united/3c3mu0#4193490"])
        self.assertEqual(site.match_requests(), ["https://www.fotmob.com/match/4193490"])
        self.assertEqual([r["fixture_id"] for r in result["records"]], [REQUESTED])
        self.assertEqual(result["served_other_match"], [])

    def test_update_fixtures_refetches_by_id_not_by_the_stored_url(self) -> None:
        site = Site(lambda requested: page(requested))
        collector = self.collector(site)
        collector.collect_fixtures([REQUESTED])
        index = self.index()
        index["fixtures"][f"fotmob:{REQUESTED}"]["source_url"] = (
            "https://www.fotmob.com/matches/arsenal-vs-manchester-united/3c3mu0#4193490")
        (self.tmp / "index.json").write_text(json.dumps(index), encoding="utf-8")
        site.requests.clear()
        collector.update_collected_fixtures(stale_only=False)
        self.assertEqual(site.match_requests(), ["https://www.fotmob.com/match/4193490"])


class ServedOtherMatchTests(Base):
    def test_an_unfinished_served_page_is_recorded_not_counted_and_dropped(self) -> None:
        site = Site(lambda requested: page(SERVED, finished=False, kickoff="2026-12-20T16:30:00.000Z"))
        collector = self.collector(site)
        result = collector.collect_fixtures([REQUESTED])

        self.assertEqual(result["records"], [])
        self.assertEqual(result["errors"], [])
        [note] = result["served_other_match"]
        self.assertEqual(
            {k: note[k] for k in ("requested_id", "served_id", "served_kickoff_utc", "served_finished", "action")},
            {"requested_id": REQUESTED, "served_id": SERVED, "served_kickoff_utc": "2026-12-20T16:30:00.000Z",
             "served_finished": False, "action": "discarded_unfinished"},
        )
        index = self.index()
        self.assertEqual(index["fixtures"], {})  # neither the requested nor the served match is stored
        self.assertEqual(index["served_other_match"][f"fotmob:{REQUESTED}"]["served_id"], SERVED)
        for fid in (REQUESTED, SERVED):
            self.assertFalse(collector.storage.normalized_path("fotmob", fid).exists())
            self.assertFalse(collector.storage.raw_path("fotmob", fid).exists())
        self.assertEqual(len(site.match_requests()), 1)  # not retried in the same run

        report, _, md_path = collector.generate_coverage_report()
        self.assertEqual(report["summary"]["fixtures_stored"], 0)
        self.assertEqual(report["served_other_match"][0]["requested_id"], REQUESTED)
        md = md_path.read_text(encoding="utf-8")
        self.assertIn("## Served Another Match", md)
        self.assertIn(f"| `{REQUESTED}` | `{SERVED}` | 2026-12-20T16:30:00.000Z | discarded_unfinished |", md)

    def test_a_finished_served_page_in_our_competitions_is_kept_under_its_own_id(self) -> None:
        site = Site(lambda requested: page("5781773", league_id=937276, parent_league_id=57, league_name="Eredivisie",
                                           kickoff="2026-10-18T18:00:00.000Z"))
        collector = self.collector(site)
        result = collector.collect_fixtures([REQUESTED])

        self.assertEqual(result["records"], [])  # the run collected nothing for the match it asked for
        self.assertEqual(result["served_other_match"][0]["action"], "kept_under_own_id")
        self.assertFalse(collector.storage.normalized_path("fotmob", REQUESTED).exists())
        kept = json.loads(collector.storage.normalized_path("fotmob", "5781773").read_text(encoding="utf-8"))
        self.assertEqual((kept["fixture_id"], kept["league_season"]["league_key"]), ("5781773", "Eredivisie"))
        self.assertEqual(set(self.index()["fixtures"]), {"fotmob:5781773"})

    def test_a_finished_served_page_of_another_competition_is_dropped(self) -> None:
        site = Site(lambda requested: page(SERVED, league_id=9999, parent_league_id=130, league_name="MLS"))
        collector = self.collector(site)
        result = collector.collect_fixtures([REQUESTED])
        self.assertEqual(result["served_other_match"][0]["action"], "discarded_other_competition")
        self.assertEqual(self.index()["fixtures"], {})

    def test_a_page_without_a_match_id_is_never_accepted(self) -> None:
        def serve(requested):
            payload = page(requested)
            payload["props"]["pageProps"]["general"].pop("matchId")
            return payload

        collector = self.collector(Site(serve))
        result = collector.collect_fixtures([REQUESTED])
        self.assertIn("carries no general.matchId", result["errors"][0]["error"])
        self.assertTrue(all(r["collection_status"] == "failed" for r in result["records"]))

    def test_collect_league_leaves_a_served_other_match_pending(self) -> None:
        listing = json.loads((Path(__file__).with_name("payloads") / "league_season_normal.json").read_text(
            encoding="utf-8"))
        first_id = "4506001"

        def serve(requested):
            if requested == "league":
                return listing
            return page(SERVED, finished=False) if requested == first_id else page(requested)

        collector = self.collector(Site(serve))
        result = collector.collect_league("EPL", "2024/2025", limit=2)
        self.assertEqual([n["requested_id"] for n in result["served_other_match"]], [first_id])
        self.assertEqual([r["fixture_id"] for r in result["records"]], ["4506002"])
        checkpoint = json.loads((self.tmp / "checkpoints" / "league_EPL_2024-2025.json").read_text(encoding="utf-8"))
        self.assertEqual(checkpoint["completed_ids"], ["4506002"])
        self.assertEqual(result["league"]["remaining"], 5)  # 6 listed, only 4506002 done

    def test_a_probe_sample_served_another_match_is_not_counted(self) -> None:
        listing = json.loads((Path(__file__).with_name("payloads") / "league_season_normal.json").read_text(
            encoding="utf-8"))
        finished = [m for m in lg.parse_league_season(listing, lg.get_league("EPL"), "2024/2025")["matches"]
                    if m["finished"]]
        sample = [m["fixture_id"] for m in lg.spread_sample(finished, 2)]

        def serve(requested):
            if requested == "league":
                return listing
            return page(SERVED, finished=False) if requested == sample[0] else page(requested)

        collector = self.collector(Site(serve))
        result = collector.probe(["EPL"], ["2024/2025"], per_season=2)
        entry = result["entries"]["EPL 2024/2025"]
        self.assertEqual(entry["sampled"], 1)
        self.assertEqual(entry["fields"]["xg"], 1)
        self.assertEqual(entry["served_other_match"][0]["requested_id"], sample[0])
        md = Path(result["markdown_report"]).read_text(encoding="utf-8")
        self.assertIn(f"served_other_match, requested `{sample[0]}`, served `{SERVED}`", md)


class LeagueByNumberTests(Base):
    def test_parent_league_id_maps_to_the_registry_key(self) -> None:
        cases = [
            ((47, 47), "EPL"),
            (("937276", "57"), "Eredivisie"),         # a season's own leagueId under its parent
            ((887366, 42), "UCL"),                    # "Champions League Grp. B"
            ((888669, 73), "UEL"),                    # "Europa League Final Stage"
            ((61, 61), "PrimeiraLiga"),               # FotMob "Liga Portugal"
            ((71, 71), "SuperLig"),                   # "Super Lig" and "Süper Lig" alike
            ((87, None), "LaLiga"),                   # no parent: the leagueId itself
            ((9999, 130), None),                      # not one of ours
            ((47, 130), None),                        # the parent decides, never the leagueId beside it
            ((None, None), None),
        ]
        for (league_id, parent), key in cases:
            with self.subTest(league_id=league_id, parent=parent):
                self.assertEqual(lg.league_key_for(league_id, parent), key)

    def test_names_never_decide_and_an_unmapped_record_is_listed_in_the_report(self) -> None:
        def serve(requested):
            if requested == "4300001":  # renamed, still ours by number
                return page(requested, league_id=71, parent_league_id=71, league_name="Trendyol Süper Lig")
            # allowed by its name, but its number is not one of ours: stored without a key and listed, not guessed
            return page(requested, league_id=9999, parent_league_id=130, league_name="Premier League")

        collector = self.collector(Site(serve))
        collector.collect_fixtures(["4300001", "4300002"])
        keys = {
            fid: json.loads(collector.storage.normalized_path("fotmob", fid).read_text(encoding="utf-8"))[
                "league_season"]["league_key"]
            for fid in ("4300001", "4300002")
        }
        self.assertEqual(keys, {"4300001": "SuperLig", "4300002": None})
        self.assertEqual(self.index()["fixtures"]["fotmob:4300001"]["league_key"], "SuperLig")
        report, _, md_path = collector.generate_coverage_report()
        self.assertEqual(report["competitions"]["by_league_key"], {"SuperLig": 1})
        self.assertEqual(report["competitions"]["unmapped"], [
            {"fixture_id": "4300002", "league_id": "9999", "parent_league_id": "130", "league_name": "Premier League"}])
        md = md_path.read_text(encoding="utf-8")
        self.assertIn("- Unmapped records: `1`", md)
        self.assertIn("| `4300002` | 9999 | 130 | Premier League |", md)


if __name__ == "__main__":
    unittest.main()
