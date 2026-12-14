"""collect-upcoming (FotMob integration step 5, 1 Dec 2026) and reading the finished backfill's compressed raw pages.

The one-time local backfill itself was retired on 3 Dec 2026 (FotMob automated): it finished, and the weekly top-up
(``test_automation.py``) keeps the current season complete. ``FakeFotMob`` and ``Base`` are shared with those tests.
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import unquote

from football_research import cli
from football_research import leagues as lg
from football_research import storage as st
from football_research import timing as tm
from football_research.collector import ResearchCollector
from football_research.config import CollectorConfig
from football_research.http_client import HttpResponse, PoliteHttpClient
from football_research.providers.fotmob import FotMobProvider
from tests.fixtures import wrap_next_data_html
from tests.test_match_by_id import ROBOTS, page

LEAGUES = lg.load_leagues()
SEASONS = ["2023/2024", "2024/2025"]


def match_id(league: lg.FotMobLeague, season: str, n: int) -> str:
    return str(7_000_000 + league.fotmob_id * 1000 + (int(season[:4]) - 2000) * 10 + n)


def match_page(fid: str, kickoff: str, league_id: int, finished: bool) -> dict:
    """A rich match page in the competition and season of its kickoff (the shared fixture says 2026/2027)."""
    payload = page(fid, finished=finished, league_id=league_id, parent_league_id=league_id, kickoff=kickoff)
    year, month = int(kickoff[:4]), int(kickoff[5:7])
    start = year if month >= 7 else year - 1
    payload["props"]["pageProps"]["content"]["matchFacts"]["infoBox"]["Tournament"]["seasonName"] = f"{start}/{start + 1}"
    return payload


def listing_entry(fid: str, kickoff: str, finished: bool = True, postponed: bool = False) -> dict:
    reason = {"short": "PP", "long": "Postponed"} if postponed else {"short": "FT" if finished else "", "long": ""}
    return {"id": fid, "home": {"name": "Home", "id": "1"}, "away": {"name": "Away", "id": "2"}, "round": "1",
            "status": {"utcTime": kickoff, "finished": finished, "started": finished, "cancelled": False,
                       "reason": reason}}


def league_page(league: lg.FotMobLeague, season: str, matches: list[dict]) -> dict:
    return {"props": {"pageProps": {
        "details": {"id": league.fotmob_id, "name": league.fotmob_name, "selectedSeason": season},
        "allAvailableSeasons": ["2027/2028", "2026/2027", "2025/2026", "2024/2025", "2023/2024"],
        "fixtures": {"allMatches": matches},
    }}}


class FakeFotMob:
    """robots.txt, league pages (by league ID and ?season=, or the current season without it) and match pages.

    ``responses`` maps a match ID to an HTTP status served for it (403, 429, 503, ...); ``headers`` adds response
    headers to those. Match pages are finished pages in the right competition unless ``upcoming`` names the ID.
    """

    def __init__(self, matches_per_season: int = 2, seasons: list[str] = SEASONS) -> None:
        self.requests: list[str] = []
        self.responses: dict[str, int] = {}
        self.headers: dict[str, str] = {}
        self.listings: dict[tuple[int, str], list[dict]] = {}
        self.kickoffs: dict[str, tuple[str, int, bool]] = {}
        self.current: dict[int, tuple[str, list[dict]]] = {}
        for league in LEAGUES.values():
            for season in seasons:
                entries = []
                for n in range(matches_per_season):
                    fid = match_id(league, season, n)
                    kickoff = f"{season[:4]}-09-{10 + n:02d}T15:00:00Z"
                    entries.append(listing_entry(fid, kickoff))
                    self.kickoffs[fid] = (kickoff, league.fotmob_id, True)
                self.listings[(league.fotmob_id, season)] = entries

    def __call__(self, url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
        self.requests.append(url)
        if url.endswith("/robots.txt"):
            return HttpResponse(url, 200, {}, ROBOTS)
        if "/leagues/" in url:
            league_id = int(url.split("/leagues/")[1].split("/")[0])
            league = next(v for v in LEAGUES.values() if v.fotmob_id == league_id)
            if "season=" in url:
                season = unquote(url.split("season=")[1]).replace("-", "/")
                entries = self.listings.get((league_id, season))
            else:
                season, entries = self.current.get(league_id, ("2026/2027", []))
            if entries is None:
                return HttpResponse(url, 404, {}, "not found")
            return HttpResponse(url, 200, {"Content-Type": "text/html"},
                                wrap_next_data_html(league_page(league, season, entries)))
        fid = url.rstrip("/").rsplit("/", 1)[-1]
        if fid in self.responses:
            return HttpResponse(url, self.responses[fid], dict(self.headers), "refused")
        kickoff, league_id, finished = self.kickoffs[fid]
        return HttpResponse(url, 200, {"Content-Type": "text/html"},
                            wrap_next_data_html(match_page(fid, kickoff, league_id, finished)))

    def match_requests(self) -> list[str]:
        return [u.rsplit("/", 1)[-1] for u in self.requests if "/match/" in u]

    def league_requests(self) -> list[int]:
        return [int(u.split("/leagues/")[1].split("/")[0]) for u in self.requests if "/leagues/" in u]


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.data = self.tmp / "data"
        self.features = self.tmp / "features"
        self.aliases = self.tmp / "aliases.json"
        self.cache = self.tmp / "cache"
        self.cache.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def collector(self, site: FakeFotMob, **overrides) -> ResearchCollector:
        cfg = CollectorConfig(data_dir=self.data, min_request_interval_seconds=0.0, request_jitter_seconds=0.0,
                              retry_backoff_seconds=0.0, features_dir=self.features, **overrides)
        client = PoliteHttpClient(cfg, transport=site)
        return ResearchCollector(config=cfg, provider=FotMobProvider(client, cfg), http_client=client)

    def all_ids(self) -> set[str]:
        return {match_id(league, season, n) for league in LEAGUES.values() for season in SEASONS for n in range(2)}

    def stored_ids(self, collector: ResearchCollector) -> set[str]:
        return {r["fixture_id"] for r in collector.storage.load_all_normalized("fotmob")
                if r.get("collection_status") != "failed"}

class RawPageTests(Base):
    def test_compressed_raw_pages_of_the_finished_backfill_are_read_by_renormalize(self) -> None:
        """New raw pages are plain .json; the backfill's .json.gz pages (on Paul's disk) stay readable."""
        site = FakeFotMob()
        collector = self.collector(site)
        fid = match_id(LEAGUES["EPL"], "2024/2025", 0)
        collector.collect_fixtures([fid])
        raw_dir = self.data / "raw" / "fotmob"
        plain = raw_dir / f"{fid}.json"
        self.assertTrue(plain.is_file())
        envelope = json.loads(plain.read_text(encoding="utf-8"))
        st.write_json_gz(raw_dir / f"{fid}.json.gz", envelope)
        plain.unlink()
        self.assertEqual(collector.storage.find_raw_path("fotmob", fid).name, f"{fid}.json.gz")
        redone = collector.renormalize_stored()
        self.assertEqual((redone["renormalized"], redone["skipped"]), ([fid], []))
        self.assertFalse(plain.exists())  # reading never rewrites a page

    def test_renormalize_writes_the_index_once_and_brings_every_record_to_the_current_schema(self) -> None:
        """Plan Phase 10 step 1: the index is kept in memory during renormalize and written once at the end."""
        from football_research.normalization import SCHEMA_VERSION
        site = FakeFotMob()
        collector = self.collector(site)
        ids = [match_id(LEAGUES["EPL"], "2024/2025", n) for n in range(2)]
        collector.collect_fixtures(ids)
        index = collector.storage.load_index()
        for fid in ids:
            index["fixtures"][f"fotmob:{fid}"]["schema_version"] = "1.1.0"
        collector.storage.save_index(index)
        writes = []
        original = st.write_text_atomic

        def counting(path, text, *args, **kwargs):
            if path == collector.config.index_path:
                writes.append(path)
            return original(path, text, *args, **kwargs)

        with mock.patch.object(st, "write_text_atomic", counting):
            redone = collector.renormalize_stored()
        self.assertEqual(sorted(redone["renormalized"]), sorted(ids))
        self.assertEqual(len(writes), 1)
        on_disk = json.loads(collector.config.index_path.read_text(encoding="utf-8"))
        self.assertEqual({on_disk["fixtures"][f"fotmob:{fid}"]["schema_version"] for fid in ids}, {SCHEMA_VERSION})
        self.assertEqual({r["schema_version"] for r in collector.storage.load_all_normalized("fotmob")},
                         {SCHEMA_VERSION})

    def test_renormalize_never_replaces_a_record_built_from_another_page(self) -> None:
        """A record refreshed from a page that is not on this disk keeps its content; renormalize skips it."""
        site = FakeFotMob()
        collector = self.collector(site)
        fid = match_id(LEAGUES["EPL"], "2024/2025", 0)
        collector.collect_fixtures([fid])
        index = collector.storage.load_index()
        index["fixtures"][f"fotmob:{fid}"]["raw_sha256"] = "0" * 64  # built from a newer page fetched elsewhere
        collector.storage.save_index(index)
        before = {p: p.read_bytes() for p in (self.data / "normalized").rglob("*.json.gz")}
        redone = collector.renormalize_stored()
        self.assertEqual(redone["renormalized"], [])
        self.assertEqual(redone["skipped"], [{"fixture_id": fid, "reason": "raw_page_is_not_the_records_source"}])
        self.assertEqual({p: p.read_bytes() for p in (self.data / "normalized").rglob("*.json.gz")}, before)


class CollectUpcomingTests(Base):
    def setUp(self) -> None:
        super().setUp()
        self.now = datetime.now(timezone.utc).replace(microsecond=0)
        self.site = FakeFotMob(matches_per_season=0)
        epl = LEAGUES["EPL"]
        soon, later, beyond = (self.now + timedelta(hours=h) for h in (2, 20, 30))
        self.ids = {"soon": "8100001", "later": "8100002", "beyond": "8100003", "done": "8100004", "pp": "8100005"}
        stamp = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
        entries = [
            listing_entry(self.ids["soon"], stamp(soon), finished=False),
            listing_entry(self.ids["later"], stamp(later), finished=False),
            listing_entry(self.ids["beyond"], stamp(beyond), finished=False),
            listing_entry(self.ids["done"], stamp(self.now - timedelta(hours=20)), finished=True),
            listing_entry(self.ids["pp"], stamp(self.now + timedelta(hours=3)), finished=False, postponed=True),
        ]
        self.site.current[epl.fotmob_id] = ("2026/2027", entries)
        for name, when in (("soon", soon), ("later", later), ("beyond", beyond)):
            self.site.kickoffs[self.ids[name]] = (stamp(when), epl.fotmob_id, False)

    def run_cli(self, *argv: str, **overrides) -> tuple[int, dict]:
        collector = self.collector(self.site, **overrides)
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = cli.main(["collect-upcoming", *argv], collector_override=collector)
        return code, json.loads(out.getvalue()) if out.getvalue().strip().startswith("{") else {}

    def test_one_page_per_competition_then_matches_in_the_window_to_prematch(self) -> None:
        code, result = self.run_cli("--hours", "24")
        self.assertEqual(code, 0, result)
        pages = [u for u in self.site.requests if "/leagues/" in u]
        self.assertEqual(len(pages), len(LEAGUES))
        self.assertFalse(any("season=" in u for u in pages))
        self.assertEqual(self.site.match_requests(), [self.ids["soon"], self.ids["later"]])
        self.assertEqual(result["upcoming"]["in_window"], [self.ids["soon"], self.ids["later"]])
        self.assertEqual(result["upcoming"]["leagues"]["EPL"], {"season": "2026/2027", "listed": 5, "in_window": 2})
        self.assertEqual(sorted(result["upcoming"]["prematch_captures"]), sorted([self.ids["soon"], self.ids["later"]]))
        files = list((self.features / "prematch").glob("*.jsonl"))
        self.assertEqual(len(files), 1)
        lines = [json.loads(t) for t in files[0].read_text(encoding="utf-8").splitlines()]
        self.assertEqual([line["match_id"] for line in lines], [self.ids["soon"], self.ids["later"]])
        first = lines[0]
        self.assertEqual(first["schema_version"], tm.PREMATCH_SCHEMA_VERSION)
        self.assertEqual(tm.PREMATCH_SCHEMA_VERSION, "fotmob-prematch-2")
        self.assertTrue(first["captured_at_utc"])
        self.assertTrue(100 < first["minutes_before_kickoff"] <= 120)
        self.assertEqual([p["name"] for p in first["injured"]], ["Player A"])
        self.assertEqual(len(first["suspended"]), 1)
        self.assertTrue(first["lineups"]["home"]["starters"])
        self.assertEqual(set(first["lineups"]["home"]["starters"][0]), {"player_id", "name", "position", "shirt_number"})
        self.assertIn("formation", first["lineups"]["away"])
        # Stored as pre-match records: xG and statistics do not apply yet.
        stored = self.collector(self.site).storage.load_normalized("fotmob", self.ids["soon"])
        self.assertTrue(stored["field_timing"]["captured_before_kickoff"])

    def test_a_shorter_window_and_the_budget_defers_the_latest(self) -> None:
        code, result = self.run_cli("--hours", "3")
        self.assertEqual((code, self.site.match_requests()), (0, [self.ids["soon"]]))
        self.site.requests.clear()
        # robots.txt and eleven league pages are 12 requests; 5 are kept back for retries; room for one match.
        code, result = self.run_cli("--hours", "24", max_requests_per_run=18)
        self.assertEqual(code, 0, result)
        self.assertEqual(self.site.match_requests(), [self.ids["soon"]])
        self.assertEqual(result["upcoming"]["deferred_for_budget"], [self.ids["later"]])

    def test_hours_outside_1_to_48_are_refused(self) -> None:
        for hours in ("0", "49", "-2"):
            with self.subTest(hours=hours):
                code, _ = self.run_cli("--hours", hours)
                self.assertEqual(code, 2)
        self.assertEqual(self.site.requests, [])

    def test_a_failed_capture_is_reported_not_stored(self) -> None:
        self.site.responses[self.ids["soon"]] = 503
        code, result = self.run_cli("--hours", "24")
        self.assertEqual(code, 0)
        self.assertEqual([e["fixture_id"] for e in result["errors"]], [self.ids["soon"]])
        self.assertFalse(list((self.data / "normalized" / "fotmob").glob("_unmapped/*/*")))


if __name__ == "__main__":
    unittest.main()
