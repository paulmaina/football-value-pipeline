"""FotMob integration step 5 (1 Dec 2026): the local full backfill and collect-upcoming.

Paul's decision 3: option C, the whole backfill in one continuous local run with no daily cap. Every other
politeness rule stays; the run is resumable, publishes as it goes when asked and holds a lock the workflow honours.
"""

from __future__ import annotations

import gzip
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote

from football_research import backfill as bf
from football_research import cli
from football_research import leagues as lg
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
        "allAvailableSeasons": ["2026/2027", "2025/2026", "2024/2025", "2023/2024"],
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


class FakePublisher:
    def __init__(self, lock_path: Path, refuse: str | None = None, fail_publish: bool = False) -> None:
        self.lock_path = lock_path
        self.refuse = refuse
        self.fail_publish = fail_publish
        self.calls: list[tuple] = []

    def check_start(self, lock_id):
        self.calls.append(("check", lock_id))
        if self.refuse:
            raise bf.BackfillRefused(self.refuse)

    def publish(self, lock_id):
        self.calls.append(("publish", lock_id, self.lock_path.exists()))
        if self.fail_publish:
            raise bf.PublishFailed("Another FotMob run published since this checkout")
        return "Published FotMob data."

    def release(self):
        self.calls.append(("release",))
        return "Backfill lock released."


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.data = self.tmp / "data"
        self.features = self.tmp / "features"
        self.aliases = self.tmp / "aliases.json"
        self.cache = self.tmp / "cache"
        self.cache.mkdir()
        # CI runs these tests under GitHub Actions, where the backfill rightly refuses to run; the test of that
        # refusal sets the variable itself.
        environ = patch.dict(os.environ)
        environ.start()
        self.addCleanup(environ.stop)
        os.environ.pop("GITHUB_ACTIONS", None)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def collector(self, site: FakeFotMob, **overrides) -> ResearchCollector:
        cfg = CollectorConfig(data_dir=self.data, min_request_interval_seconds=0.0, request_jitter_seconds=0.0,
                              retry_backoff_seconds=0.0, features_dir=self.features, **overrides)
        client = PoliteHttpClient(cfg, transport=site)
        return ResearchCollector(config=cfg, provider=FotMobProvider(client, cfg), http_client=client)

    def backfill(self, site: FakeFotMob, publish: bool = False, raw: str = "gz", publisher=None, seasons=SEASONS,
                 **overrides) -> tuple[int, str, FakePublisher, ResearchCollector]:
        collector = self.collector(site, **overrides)
        collector.config.unlimited_requests = True  # as the CLI sets for the backfill
        collector.config.raw_mode = raw
        publisher = publisher or FakePublisher(self.data / bf.LOCK_NAME)
        lines: list[str] = []
        runner = bf.Backfill(collector, seasons, publish=publish, raw_mode=raw, publisher=publisher,
                             out=lines.append, aliases_file=self.aliases, football_cache=self.cache)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = runner.run()
        return code, "\n".join(lines), publisher, collector

    def all_ids(self) -> set[str]:
        return {match_id(league, season, n) for league in LEAGUES.values() for season in SEASONS for n in range(2)}

    def stored_ids(self, collector: ResearchCollector) -> set[str]:
        return {r["fixture_id"] for r in collector.storage.load_all_normalized("fotmob")
                if r.get("collection_status") != "failed"}

    def progress(self) -> dict:
        return json.loads((self.data / "reports" / "backfill_progress.json").read_text(encoding="utf-8"))


class OrderAndCompletionTests(Base):
    def test_pauls_order_every_season_finished_matches_only_then_report_aliases_and_summary(self) -> None:
        self.assertEqual(bf.ORDER, ("Eredivisie", "PrimeiraLiga", "SuperLig", "EPL", "LaLiga", "Bundesliga",
                                    "SerieA", "Ligue1", "UCL", "UEL"))
        self.assertEqual(set(bf.ORDER), set(LEAGUES))
        site = FakeFotMob()
        # An unfinished match on a list is never fetched by the backfill.
        epl = LEAGUES["EPL"]
        site.listings[(epl.fotmob_id, "2024/2025")].append(listing_entry("7999999", "2025-05-30T15:00:00Z", False))
        code, out, _, collector = self.backfill(site)
        self.assertEqual(code, bf.EXIT_OK, out)
        expected_pages = [LEAGUES[key].fotmob_id for key in bf.ORDER for _ in SEASONS]
        self.assertEqual(site.league_requests(), expected_pages)
        self.assertNotIn("7999999", site.match_requests())
        self.assertEqual(self.stored_ids(collector), self.all_ids())
        # Each competition-season is exported; the progress file lists all of them, nothing left.
        for key in bf.ORDER:
            for season in SEASONS:
                self.assertTrue((self.features / key / f"{season.replace('/', '-')}.jsonl").is_file(), (key, season))
        progress = self.progress()
        self.assertEqual(len(progress["entries"]), len(bf.ORDER) * len(SEASONS))
        self.assertTrue(all(e["status"] == "done" for e in progress["entries"].values()))
        self.assertEqual((progress["totals"]["listed"], progress["totals"]["stored"]), (40, 40))
        self.assertEqual(progress["runs"][-1]["outcome"], "completed")
        md = (self.data / "reports" / "backfill_progress.md").read_text(encoding="utf-8")
        self.assertIn("| Eredivisie | 2023/2024 | done | 2 | 2 | 0 | 0 |", md)
        self.assertIn("Est. left", md)
        self.assertIn("Raw pages", md)
        # At the end: backfill coverage report, unresolved teams refreshed, a final summary.
        report = json.loads((self.data / "reports" / "coverage_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["requirements"]["profile"], "backfill")
        self.assertTrue((self.data / "reports" / "unresolved_teams.md").is_file())
        summary = json.loads(out[out.index("{"):out.rindex("}") + 1])
        self.assertEqual(summary["stored"]["EPL"], {"2023/2024": 2, "2024/2025": 2})
        self.assertEqual(summary["requests_this_run"], len(site.requests))
        self.assertIn("duration_this_run", summary)

    def test_a_season_fotmob_does_not_have_is_noted_and_the_backfill_goes_on(self) -> None:
        site = FakeFotMob()
        del site.listings[(LEAGUES["Eredivisie"].fotmob_id, "2023/2024")]  # 404 on the league page
        code, out, _, collector = self.backfill(site)
        self.assertEqual(code, bf.EXIT_OK, out)
        entry = self.progress()["entries"]["Eredivisie 2023/2024"]
        self.assertEqual(entry["status"], "unavailable")
        self.assertEqual(len(self.stored_ids(collector)), 38)


class ResumeAndStopTests(Base):
    def test_interrupted_mid_season_resumes_without_refetching(self) -> None:
        site = FakeFotMob()
        second_portugal = match_id(LEAGUES["PrimeiraLiga"], "2023/2024", 1)
        site.responses[second_portugal] = 403
        code, out, publisher, collector = self.backfill(site, publish=True)
        self.assertEqual(code, bf.EXIT_STOPPED)
        self.assertIn("Backfill stopped", out)
        self.assertIn("HTTP 403", out)
        resume = "python -m football_research.fotmob_research backfill --seasons 2023/2024,2024/2025 --publish"
        self.assertIn(resume, out)
        first = self.stored_ids(collector)
        self.assertEqual(len(first), 4 + 1)  # Eredivisie's two seasons, then one Portuguese match
        self.assertFalse(list((self.data / "normalized" / "fotmob").glob("_unmapped/*/*")))  # no failed record
        # Published at the start (lock), after Eredivisie and on the stop; the lock stays.
        self.assertEqual([c[0] for c in publisher.calls], ["check", "publish", "publish", "publish"])
        self.assertTrue(all(c[2] for c in publisher.calls if c[0] == "publish"))
        self.assertTrue((self.data / bf.LOCK_NAME).exists())
        lock_id = json.loads((self.data / bf.LOCK_NAME).read_text(encoding="utf-8"))["lock_id"]
        self.assertEqual(self.progress()["entries"]["PrimeiraLiga 2023/2024"]["status"], "stopped")

        # Rerunning the same command continues from the checkpoints: nothing stored is fetched again.
        again = FakeFotMob()
        code, out, publisher, collector = self.backfill(again, publish=True)
        self.assertEqual(code, bf.EXIT_OK, out)
        self.assertFalse(set(again.match_requests()) & first)
        self.assertEqual(self.stored_ids(collector), self.all_ids())
        # Settled lists are reused: Eredivisie's pages are not read again.
        self.assertNotIn(LEAGUES["Eredivisie"].fotmob_id, again.league_requests())
        # Same lock throughout; the last publication runs without the lock file, which removes it from main.
        self.assertEqual(publisher.calls[0], ("check", lock_id))
        self.assertEqual(publisher.calls[-1], ("publish", lock_id, False))
        self.assertFalse((self.data / bf.LOCK_NAME).exists())
        runs = self.progress()["runs"]
        self.assertEqual([r["outcome"] for r in runs], ["stopped", "completed"])

    def test_429_stops_and_names_the_wait(self) -> None:
        site = FakeFotMob()
        site.responses[match_id(LEAGUES["Eredivisie"], "2023/2024", 0)] = 429
        site.headers["Retry-After"] = "120"
        code, out, publisher, collector = self.backfill(site)
        self.assertEqual(code, bf.EXIT_STOPPED)
        self.assertIn("HTTP 429", out)
        self.assertIn("Retry-After: 120", out)
        self.assertIn("wait at least that long", out)
        self.assertIn("not published (run without --publish)", out)
        self.assertEqual(publisher.calls, [("check", None)])
        self.assertEqual(len(site.match_requests()), 1)  # never retried

    def test_three_failed_matches_in_a_row_stop_counting_across_seasons(self) -> None:
        site = FakeFotMob(matches_per_season=3)
        ere = LEAGUES["Eredivisie"]
        for fid in (match_id(ere, "2023/2024", 1), match_id(ere, "2023/2024", 2), match_id(ere, "2024/2025", 0)):
            site.responses[fid] = 503
        code, out, _, collector = self.backfill(site)
        self.assertEqual(code, bf.EXIT_STOPPED)
        self.assertIn("3 fixtures failed in a row", out)
        self.assertEqual(self.stored_ids(collector), {match_id(ere, "2023/2024", 0)})
        self.assertEqual(self.progress()["totals"]["failed"], 3)
        self.assertFalse(list((self.data / "normalized" / "fotmob").glob("_unmapped/*/*")))

    def test_ctrl_c_saves_publishes_and_prints_the_resume_command(self) -> None:
        site = FakeFotMob()
        collector = self.collector(site)
        collector.config.unlimited_requests = True
        real = collector.collect_league
        calls = []

        def interrupted(**kwargs):
            calls.append(kwargs["league_key"])
            if len(calls) == 3:
                raise KeyboardInterrupt
            return real(**kwargs)

        collector.collect_league = interrupted
        publisher = FakePublisher(self.data / bf.LOCK_NAME)
        lines: list[str] = []
        code = bf.Backfill(collector, SEASONS, publish=True, publisher=publisher, out=lines.append,
                           aliases_file=self.aliases, football_cache=self.cache).run()
        self.assertEqual(code, bf.EXIT_INTERRUPTED)
        self.assertIn("interrupted (Ctrl+C)", "\n".join(lines))
        self.assertEqual(publisher.calls[-1][0], "publish")
        self.assertTrue((self.data / bf.LOCK_NAME).exists())

    def test_a_failed_publish_stops_the_run(self) -> None:
        publisher = FakePublisher(self.data / bf.LOCK_NAME, fail_publish=True)
        code, out, _, _ = self.backfill(FakeFotMob(), publish=True, publisher=publisher)
        self.assertEqual(code, bf.EXIT_STOPPED)
        self.assertIn("Another FotMob run published", out)


class BudgetAndPolitenessTests(Base):
    def test_the_backfill_has_no_request_budget(self) -> None:
        code, out, _, collector = self.backfill(FakeFotMob(), max_requests_per_run=5)
        self.assertEqual(code, bf.EXIT_OK, out)
        self.assertGreater(collector.http_client.requests_made, 5)

    def test_every_other_command_keeps_its_budget_and_cannot_switch_it_off(self) -> None:
        collector = self.collector(FakeFotMob(), max_requests_per_run=3)  # robots, league page, one match
        result = collector.collect_league("EPL", "2024/2025", finished_only=True)
        self.assertIn("budget of 3", result["aborted_reason"])
        for argv, env in ((["--max-requests", "0"], {}), ([], {"RESEARCH_MAX_REQUESTS": "0"})):
            with self.subTest(argv=argv, env=env), patch.dict(os.environ, env), \
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
                code = cli.main(["collect-fixture", "--fixture", "4506398", "--data-dir", str(self.data), *argv])
            self.assertEqual(code, 2)
            self.assertIn("at least 1", err.getvalue())
        self.assertFalse(CollectorConfig.from_env().unlimited_requests)
        parser = cli.build_parser()
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parser.parse_args(["backfill", "--seasons", "2024/2025", "--max-requests", "1000"])

    def test_the_backfill_collector_keeps_every_other_politeness_rule(self) -> None:
        env = {"RESEARCH_MIN_DELAY_SECONDS": "0", "RESEARCH_REQUEST_JITTER_SECONDS": "0", "RESEARCH_RESPECT_ROBOTS": "0",
               "RESEARCH_ALLOW_UNOFFICIAL_API": "1", "RESEARCH_MAX_REQUESTS": "0"}
        args = cli.build_parser().parse_args(["backfill", "--seasons", "2024/2025", "--data-dir", str(self.data)])
        with patch.dict(os.environ, env):
            cfg = cli._build_backfill_collector(args).config
        self.assertEqual((cfg.min_request_interval_seconds, cfg.request_jitter_seconds, cfg.max_interval_seconds),
                         (1.0, 1.0, 8.0))
        self.assertEqual((cfg.respect_robots_txt, cfg.allow_unofficial_api_endpoints), (True, False))
        self.assertEqual((cfg.max_consecutive_failures, cfg.unlimited_requests, cfg.raw_mode), (3, True, "gz"))

    def test_the_backfill_runs_locally_only(self) -> None:
        site = FakeFotMob()
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            code, out, publisher, _ = self.backfill(site)
        self.assertEqual(code, bf.EXIT_STOPPED)
        self.assertIn("local machine only", out)
        self.assertEqual((site.requests, publisher.calls), ([], []))

    def test_seasons_and_the_resume_command(self) -> None:
        self.assertEqual(bf.parse_seasons("2023/2024, 2024/2025,2023/2024"), ["2023/2024", "2024/2025"])
        for bad in ("", "2024-2025", "2024/2026"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bf.parse_seasons(bad)
        self.assertEqual(bf.resume_command(["2023/2024"], False, "none", "other"),
                         "python -m football_research.fotmob_research backfill --seasons 2023/2024 --raw none "
                         "--data-dir other")

    def test_the_cli_wires_the_backfill(self) -> None:
        seen = {}

        def fake_run(runner):
            seen.update(seasons=runner.seasons, publish=runner.publish, raw=runner.raw_mode,
                        unlimited=runner.config.unlimited_requests, resume=runner.resume)
            return 0

        collector = self.collector(FakeFotMob())
        with patch.object(bf.Backfill, "run", fake_run):
            code = cli.main(["backfill", "--seasons", "2023/2024,2024/2025", "--publish", "--raw", "none"],
                            collector_override=collector, publisher_override=FakePublisher(self.data / "x"))
        self.assertEqual(code, 0)
        self.assertEqual(seen, {"seasons": SEASONS, "publish": True, "raw": "none", "unlimited": True,
                                "resume": "python -m football_research.fotmob_research backfill --seasons "
                                          "2023/2024,2024/2025 --publish --raw none"})
        with redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["backfill"], collector_override=collector), 2)
        self.assertIn("--seasons", err.getvalue())


class RawPageTests(Base):
    def test_raw_pages_are_gzip_compressed_and_renormalize_reads_them(self) -> None:
        code, out, _, collector = self.backfill(FakeFotMob(), seasons=["2024/2025"])
        self.assertEqual(code, bf.EXIT_OK, out)
        raw_dir = self.data / "raw" / "fotmob"
        gz = sorted(raw_dir.glob("*.json.gz"))
        self.assertEqual(len(gz), 20)
        self.assertEqual(list(raw_dir.glob("*.json")), [])
        envelope = json.loads(gzip.decompress(gz[0].read_bytes()))
        self.assertEqual(envelope["fixture_id"], gz[0].name[: -len(".json.gz")])
        self.assertIn("props", envelope["payload"])
        record = collector.storage.load_normalized("fotmob", envelope["fixture_id"])
        self.assertTrue(record["source"]["raw_file"].endswith(".json.gz"))
        redone = collector.renormalize_stored()
        self.assertEqual((len(redone["renormalized"]), redone["skipped"]), (20, []))
        usage = self.progress()["totals"]
        self.assertEqual(usage["raw_files"], 20)
        self.assertEqual(usage["raw_bytes"], sum(p.stat().st_size for p in gz))

    def test_raw_none_keeps_no_raw_page(self) -> None:
        code, out, _, collector = self.backfill(FakeFotMob(), raw="none", seasons=["2024/2025"])
        self.assertEqual(code, bf.EXIT_OK, out)
        self.assertEqual([p for p in (self.data / "raw").rglob("*") if p.is_file()], [])
        record = collector.storage.load_all_normalized("fotmob")[0]
        self.assertIsNone(record["source"]["raw_file"])
        with self.assertRaises(ValueError):
            bf.Backfill(collector, SEASONS, raw_mode="json", publisher=FakePublisher(self.tmp))


class LockTests(Base):
    def test_the_lock_is_committed_by_the_first_publication_and_removed_by_the_last(self) -> None:
        code, out, publisher, _ = self.backfill(FakeFotMob(), publish=True, seasons=["2024/2025"])
        self.assertEqual(code, bf.EXIT_OK, out)
        publishes = [c for c in publisher.calls if c[0] == "publish"]
        self.assertEqual(len(publishes), 1 + len(bf.ORDER) + 1)  # start, each competition, end
        self.assertTrue(publishes[0][2])
        self.assertFalse(publishes[-1][2])
        self.assertEqual(len({c[1] for c in publishes}), 1)
        self.assertFalse((self.data / bf.LOCK_NAME).exists())

    def test_refused_start_makes_no_request_and_no_lock(self) -> None:
        site = FakeFotMob()
        publisher = FakePublisher(self.data / bf.LOCK_NAME, refuse="a FotMob run published to main under 10 minutes ago")
        code, out, _, _ = self.backfill(site, publish=True, publisher=publisher)
        self.assertEqual(code, bf.EXIT_STOPPED)
        self.assertIn("refused to start", out)
        self.assertIn("10 minutes", out)
        self.assertEqual(site.requests, [])
        self.assertFalse((self.data / bf.LOCK_NAME).exists())

    def test_release_lock_removes_it_locally_and_asks_main_to_drop_it(self) -> None:
        self.data.mkdir(parents=True)
        (self.data / bf.LOCK_NAME).write_text('{"lock_id": "abc"}', encoding="utf-8")
        publisher = FakePublisher(self.data / bf.LOCK_NAME)
        with redirect_stdout(io.StringIO()):
            code = cli.main(["backfill", "--release-lock"], collector_override=self.collector(FakeFotMob()),
                            publisher_override=publisher)
        self.assertEqual(code, 0)
        self.assertFalse((self.data / bf.LOCK_NAME).exists())
        self.assertEqual(publisher.calls, [("release",)])

    def test_the_git_publisher_calls_publish_fotmob_data(self) -> None:
        commands = []

        class Done:
            def __init__(self, code=0, out="", err=""):
                self.returncode, self.stdout, self.stderr = code, out, err

        def runner(command, **kwargs):
            commands.append(command[2:])
            return Done(2, err="A local FotMob backfill holds it") if "--check-backfill-start" in command else Done()

        publisher = bf.GitPublisher(repo=self.tmp, script=self.tmp / "publish_fotmob_data.py", runner=runner)
        with self.assertRaisesRegex(bf.BackfillRefused, "holds it"):
            publisher.check_start("id1")
        publisher.publish("id1")
        publisher.release()
        repo = str(self.tmp)
        self.assertEqual(commands, [
            ["--repo", repo, "--check-backfill-start", "--backfill-lock-id", "id1"],
            ["--repo", repo, "--backfill-lock-id", "id1"],
            ["--repo", repo, "--release-backfill-lock"],
        ])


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
        # robots.txt and ten league pages are 11 requests; 5 are kept back for retries; room for one match.
        code, result = self.run_cli("--hours", "24", max_requests_per_run=17)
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
