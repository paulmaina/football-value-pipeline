"""FotMob automated (Paul, 3 Dec 2026): the weekly top-up and the forecast run's 48-hour look-ahead refresh.

Covers the freshness decision (fresh, stale and missing captures, the tighter rule near kickoff), the top-up's
budget maths and hard cap, the top-up itself (resume, season rollover, budget as a normal end) and
``refresh-lookahead`` (no request when fresh, only stale matches fetched, finished matches by ID, the wall clock).
"""

from __future__ import annotations

import io
import json
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from football_research import automation as au
from football_research import cli
from football_research import lookahead as la
from tests.test_collect_upcoming import LEAGUES, Base, FakeFotMob, listing_entry

CONFIG = au.load_config()
SETTINGS = CONFIG["lookahead_refresh"]


def stamp(value: datetime) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


class ConfigTests(unittest.TestCase):
    def test_the_committed_settings(self) -> None:
        top, refresh = CONFIG["top_up"], CONFIG["lookahead_refresh"]
        # Paul, 8 Dec 2026: default budget 300 (was 150), hard cap 600 unchanged.
        self.assertEqual((top["default_budget"], top["hard_cap"]), (300, 600))
        self.assertEqual((refresh["hours"], refresh["capture_max_age_hours"], refresh["near_kickoff_hours"]), (48, 12, 3))
        # Paul, 8 Dec 2026: 300 requests (was 150), 30 minutes of collecting (was 10), forecast wait 35 (was 15).
        self.assertEqual((refresh["budget"], refresh["wall_clock_minutes"], refresh["finished_days"]), (300, 30, 7))
        self.assertEqual(refresh["forecast_wait_minutes"], 35)
        # The collector's own look-ahead default is the same 48 hours.
        self.assertEqual(la.DEFAULT_LOOKAHEAD_HOURS, float(refresh["hours"]))

    def test_a_config_missing_a_key_or_with_a_default_above_the_cap_is_refused(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "c.json"
            broken = json.loads(json.dumps(CONFIG))
            del broken["top_up"]["hard_cap"]
            path.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "hard_cap"):
                au.load_config(path)
            broken = json.loads(json.dumps(CONFIG))
            broken["top_up"]["default_budget"] = 700
            path.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "default_budget <= hard_cap"):
                au.load_config(path)


class BudgetTests(unittest.TestCase):
    def test_the_default_while_the_backlog_fits(self) -> None:
        budget = au.top_up_budget(100, CONFIG)  # margin max(10, 10) = 10 -> 110 <= 300
        self.assertEqual((budget["budget"], budget["override"], budget["capped"], budget["margin"]), (300, False, False, 10))
        self.assertEqual(au.top_up_budget(272, CONFIG)["budget"], 300)  # 272 + ceil(27.2) = 300: still the default
        self.assertEqual(au.top_up_budget(273, CONFIG)["budget"], 301)  # 273 + 28 = 301: raised

    def test_override_is_needed_plus_margin_and_says_so(self) -> None:
        budget = au.top_up_budget(500, CONFIG)
        self.assertEqual((budget["needed"], budget["margin"], budget["budget"]), (500, 50, 550))
        self.assertTrue(budget["override"])
        self.assertFalse(budget["capped"])
        self.assertIn("raised from 300 to 550", budget["note"])
        small = au.top_up_budget(280, CONFIG)  # 280 + 28 = 308
        self.assertEqual((small["margin"], small["budget"], small["override"]), (28, 308, True))
        tiny_margin = au.top_up_budget(5, CONFIG)
        self.assertEqual(tiny_margin["margin"], 10)  # never below margin_min

    def test_never_above_the_hard_cap(self) -> None:
        for needed in (546, 600, 2000):
            with self.subTest(needed=needed):
                budget = au.top_up_budget(needed, CONFIG)
                self.assertEqual((budget["budget"], budget["capped"], budget["override"]), (600, True, True))
                self.assertIn("hard cap 600", budget["note"])
        self.assertEqual(au.top_up_budget(545, CONFIG)["budget"], 600)  # 545 + 55 = 600, exactly the cap
        self.assertFalse(au.top_up_budget(545, CONFIG)["capped"])


class FreshnessTests(unittest.TestCase):
    now = datetime(2026, 12, 5, 6, 0, tzinfo=timezone.utc)

    def status(self, kickoff_in_hours: float, captured_hours_ago: float | None, lineup: str | None = None) -> str:
        kickoff = self.now + timedelta(hours=kickoff_in_hours)
        capture = None
        if captured_hours_ago is not None:
            capture = {"captured_at_utc": stamp(self.now - timedelta(hours=captured_hours_ago)), "lineup": lineup}
        return au.capture_status(kickoff, capture, self.now, SETTINGS)[0]

    def test_fresh_stale_and_missing(self) -> None:
        self.assertEqual(self.status(30, None), au.MISSING)
        self.assertEqual(self.status(30, 2), au.FRESH)
        self.assertEqual(self.status(30, 12), au.FRESH)
        self.assertEqual(self.status(30, 12.5), au.STALE)
        self.assertEqual(self.status(40, 24), au.STALE)

    def test_tighter_within_three_hours_of_kickoff_unless_the_lineup_is_confirmed(self) -> None:
        self.assertEqual(self.status(2, 0.5), au.FRESH)
        self.assertEqual(self.status(2, 2), au.STALE)  # fresh by the 12-hour rule, not near kickoff
        self.assertEqual(self.status(2.5, 6, lineup="predicted"), au.STALE)
        self.assertEqual(self.status(2.5, 6, lineup="confirmed"), au.FRESH)
        self.assertEqual(self.status(3.5, 2), au.FRESH)  # outside the near-kickoff window

    def test_a_capture_at_or_after_kickoff_is_not_a_pre_kickoff_capture(self) -> None:
        kickoff = self.now + timedelta(hours=5)
        capture = {"captured_at_utc": stamp(kickoff), "lineup": "confirmed"}
        self.assertEqual(au.capture_status(kickoff, capture, self.now, SETTINGS)[0], au.MISSING)


class Fixtures(Base):
    """A current EPL season stored as checkpoints, with matches around ``now``."""

    def setUp(self) -> None:
        super().setUp()
        self.now = datetime.now(timezone.utc).replace(microsecond=0)
        self.epl = LEAGUES["EPL"]
        self.site = FakeFotMob(matches_per_season=0)
        self.ids = {"played": "8200001", "played2": "8200002", "soon": "8200003", "later": "8200004",
                    "beyond": "8200005", "old": "8200006"}
        times = {"played": -26, "played2": -5, "soon": 2, "later": 30, "beyond": 60, "old": -24 * 10}
        self.entries = []
        for name, hours in times.items():
            when = self.now + timedelta(hours=hours)
            finished = hours < 0
            self.entries.append(listing_entry(self.ids[name], stamp(when), finished=finished))
            self.site.kickoffs[self.ids[name]] = (stamp(when), self.epl.fotmob_id, finished)
        self.site.current[self.epl.fotmob_id] = ("2026/2027", self.entries)

    def store_list(self, collector) -> None:
        """The season's list as a past run stored it (one league page read)."""
        collector.store_league_list(self.epl, "2026/2027", collector.provider.fetch_league_current(self.epl))
        self.site.requests.clear()

    def capture(self, fid: str, hours_ago: float, lineup: str | None = None) -> None:
        captured = self.now - timedelta(hours=hours_ago)
        kickoff = self.site.kickoffs[fid][0]
        folder = self.features / "prematch"
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / f"{captured:%Y-%m}.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"match_id": fid, "captured_at_utc": stamp(captured), "kickoff_utc": kickoff,
                                     "lineup": lineup}) + "\n")


class LookaheadPlanTests(Fixtures):
    def plan(self, collector, forecast: Path | None = None) -> dict:
        return au.lookahead_plan(collector.storage, "fotmob", self.features, forecast, self.now, CONFIG)

    def test_matches_in_48_hours_and_finished_matches_of_the_last_week(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        plan = self.plan(collector)
        self.assertTrue(plan["needed"])
        self.assertEqual([m["fixture_id"] for m in plan["upcoming"]], [self.ids["soon"], self.ids["later"]])
        self.assertEqual({m["status"] for m in plan["upcoming"]}, {au.MISSING})
        # Played 26 h and 5 h ago, not stored; 10 days ago is outside the week.
        self.assertEqual([m["fixture_id"] for m in plan["finished_missing"]], [self.ids["played"], self.ids["played2"]])
        self.assertEqual(plan["leagues_to_read"], ["EPL"])
        self.assertEqual(self.site.requests, [])  # deciding makes no request

    def test_everything_fresh_and_stored_needs_nothing(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        collector.collect_fixtures([self.ids["played"], self.ids["played2"]])
        self.capture(self.ids["soon"], 0.5)
        self.capture(self.ids["later"], 6)
        plan = self.plan(collector)
        self.assertEqual(plan["counts"], {au.FRESH: 2, au.STALE: 0, au.MISSING: 0})
        self.assertEqual(plan["finished_missing"], [])
        self.assertFalse(plan["needed"])
        self.assertEqual(plan["fresh_ids"], [self.ids["soon"], self.ids["later"]])

    def test_a_stale_capture_is_due_and_a_fresh_one_is_kept(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        collector.collect_fixtures([self.ids["played"], self.ids["played2"]])
        self.capture(self.ids["soon"], 0.5)
        self.capture(self.ids["later"], 20)
        plan = self.plan(collector)
        self.assertTrue(plan["needed"])
        self.assertEqual([(m["fixture_id"], m["status"]) for m in plan["upcoming"]],
                         [(self.ids["soon"], au.FRESH), (self.ids["later"], au.STALE)])
        self.assertEqual(plan["fresh_ids"], [self.ids["soon"]])

    def test_a_pre_match_record_of_a_match_played_since_is_not_a_finished_match(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        self.site.kickoffs[self.ids["played2"]] = (self.site.kickoffs[self.ids["played2"]][0], self.epl.fotmob_id, False)
        collector.collect_fixtures([self.ids["played2"]])  # stored while FotMob still showed it unfinished
        plan = self.plan(collector)
        self.assertIn(self.ids["played2"], [m["fixture_id"] for m in plan["finished_missing"]])

    def test_forecast_fixtures_the_stored_lists_miss_count_as_missing(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        forecast = self.tmp / "all_leagues_predictions.csv"
        soon = self.site.kickoffs[self.ids["soon"]][0]
        forecast.write_text("league,kickoff_utc,home_team,away_team\n"
                            f"Premier League,{soon},Home,Away\n"
                            f"Premier League,{stamp(self.now + timedelta(hours=20))},Arsenal,Chelsea\n"
                            f"Premier League,{stamp(self.now + timedelta(hours=70))},Leeds,Fulham\n",
                            encoding="utf-8")
        plan = self.plan(collector, forecast)
        self.assertEqual([(f["home_team"], f["away_team"]) for f in plan["unlisted"]], [("Arsenal", "Chelsea")])
        self.assertEqual(plan["leagues_to_read"], sorted(LEAGUES))  # only the pages can find it


class RefreshTests(Fixtures):
    def run_cli(self, *argv: str, collector=None) -> tuple[int, dict]:
        collector = collector or self.collector(self.site)
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = cli.main(["refresh-lookahead", "--data-dir", str(self.data), *argv], collector_override=collector)
        return code, json.loads(out.getvalue())

    def test_fresh_means_no_request_at_all(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        collector.collect_fixtures([self.ids["played"], self.ids["played2"]])
        self.capture(self.ids["soon"], 0.5)
        self.capture(self.ids["later"], 6)
        self.site.requests.clear()
        code, result = self.run_cli()
        self.assertEqual((code, result["refresh"]["status"]), (0, "fresh"))
        self.assertEqual(self.site.requests, [])

    def test_stale_and_missing_are_captured_fresh_ones_kept_and_finished_matches_fetched_by_id(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        self.capture(self.ids["soon"], 0.5)  # fresh: not fetched again
        code, result = self.run_cli(collector=collector)
        self.assertEqual(code, 0, result)
        refresh = result["refresh"]
        self.assertEqual(refresh["status"], "refreshed")
        self.assertEqual(self.site.league_requests(), [self.epl.fotmob_id])  # only the league with a stale match
        self.assertEqual(self.site.match_requests(), [self.ids["later"], self.ids["played"], self.ids["played2"]])
        self.assertEqual(refresh["upcoming"]["skipped_fresh"], [self.ids["soon"]])
        self.assertEqual(refresh["finished_fetched"], [self.ids["played"], self.ids["played2"]])
        captures = au.load_captures(self.features, datetime.now(timezone.utc), 48)
        self.assertIn(self.ids["later"], captures)
        self.assertEqual(collector.config.max_requests_per_run, SETTINGS["budget"])
        # The next run finds everything fresh and stored.
        self.site.requests.clear()
        code, again = self.run_cli()
        self.assertEqual((code, again["refresh"]["status"], self.site.requests), (0, "fresh", []))

    def test_the_budget_defers_what_it_cannot_reach(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        collector = self.collector(self.site)  # a new run: its own request count
        # robots.txt + one league page = 2; collect-upcoming keeps 5 back, so a budget of 8 leaves room for one
        # upcoming match (the soonest); the finished matches then keep 2 back: 8 - 3 - 2 = 3, room for both.
        code, result = self.run_cli("--max-requests", "8", collector=collector)
        self.assertEqual(code, 0, result)
        refresh = result["refresh"]
        self.assertEqual(refresh["status"], "partial")
        self.assertEqual(self.site.match_requests(), [self.ids["soon"], self.ids["played"], self.ids["played2"]])
        self.assertEqual(refresh["deferred"], [self.ids["later"]])
        # The next run picks up what was deferred (the soonest match's capture is still fresh).
        self.site.requests.clear()
        code, result = self.run_cli("--max-requests", "8", collector=self.collector(self.site))
        self.assertEqual((code, self.site.match_requests()), (0, [self.ids["later"]]))
        self.assertEqual(result["refresh"]["status"], "refreshed")

    def test_the_wall_clock_cap_starts_no_new_fetch(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        collector.stop_at = time.monotonic() - 1
        result = collector.refresh_lookahead(config=CONFIG)
        self.assertEqual(result["aborted_reason"], "Wall-clock cap reached; no further fetch started.")
        self.assertEqual(result["refresh"]["status"], "stopped")
        self.assertEqual(self.site.requests, [])

    def test_a_block_stops_the_refresh_with_exit_2(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        self.site.responses[self.ids["soon"]] = 403
        code, result = self.run_cli(collector=collector)
        self.assertEqual(code, 2)
        self.assertEqual(result["refresh"]["status"], "stopped")
        self.assertIn("403", result["aborted_reason"])

    def test_wall_clock_minutes_must_be_positive(self) -> None:
        out = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(out):
            code = cli.main(["refresh-lookahead", "--data-dir", str(self.data), "--wall-clock-minutes", "0"],
                            collector_override=self.collector(self.site))
        self.assertEqual(code, 2)
        self.assertEqual(self.site.requests, [])


class TopUpTests(Fixtures):
    def run_cli(self, *argv: str, collector=None) -> tuple[int, dict, str]:
        collector = collector or self.collector(self.site)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["top-up", "--leagues", "EPL", "--data-dir", str(self.data), *argv],
                            collector_override=collector)
        text = out.getvalue()
        return code, json.loads(text) if text.strip().startswith("{") else {}, err.getvalue()

    def test_finished_matches_not_stored_are_collected_and_a_second_run_resumes(self) -> None:
        code, result, err = self.run_cli()
        self.assertEqual(code, 0, err)
        top = result["top_up"]
        self.assertEqual(self.site.league_requests(), [self.epl.fotmob_id])  # the default page, read once
        # Every finished match of the season, the one ten days ago included (the top-up is about completeness).
        self.assertEqual(sorted(self.site.match_requests()),
                         sorted([self.ids["played"], self.ids["played2"], self.ids["old"]]))
        self.assertEqual(top["leagues"]["EPL"]["current_season"], "2026/2027")
        self.assertEqual(top["stored_now"], 3)
        self.assertEqual(top["left_for_next_run"], 0)
        self.assertFalse(top["budget"]["override"])
        self.assertIn("FotMob top-up: budget 300 (default)", err)
        report = (self.data / "reports" / "top_up_report.md").read_text(encoding="utf-8")
        self.assertIn("| EPL | 2026/2027 | 6 | 3 | 0 | 3 | 3 | 0 |", report)
        self.site.requests.clear()
        code, again, _ = self.run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(self.site.match_requests(), [])  # stored: nothing fetched again
        self.assertEqual(again["top_up"]["leagues"]["EPL"]["seasons"]["2026/2027"]["already_stored"], 3)

    def test_the_budget_override_comes_from_the_stored_lists(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        many = []
        for n in range(400):
            fid = str(8300000 + n)
            when = stamp(self.now - timedelta(days=20, hours=n))
            many.append(listing_entry(fid, when, finished=True))
            self.site.kickoffs[fid] = (when, self.epl.fotmob_id, True)
        self.site.current[self.epl.fotmob_id] = ("2026/2027", self.entries + many)
        collector.store_league_list(self.epl, "2026/2027", collector.provider.fetch_league_current(self.epl))
        plan = au.top_up_plan(collector.storage, "fotmob", ["EPL"], self.now, CONFIG)
        # robots.txt + one page + 403 missing finished matches = 405, plus a margin of 41.
        self.assertEqual((plan["needed"], plan["margin"], plan["budget"], plan["override"]), (405, 41, 446, True))
        self.site.requests.clear()
        code, result, err = self.run_cli(collector=self.collector(self.site))
        self.assertEqual(code, 0, err)
        self.assertIn("budget raised from 300 to 446", err)
        self.assertEqual(result["top_up"]["stored_now"], 403)
        self.assertIn("(**override**)", (self.data / "reports" / "top_up_report.md").read_text(encoding="utf-8"))

    def test_reaching_the_capped_budget_ends_the_run_normally_with_the_rest_counted(self) -> None:
        self.store_list(self.collector(self.site))
        plan = au.top_up_budget(1000, CONFIG)
        plan.update({"leagues": {"EPL": {"seasons": {"2026/2027": {}}}}})
        collector = self.collector(self.site, max_requests_per_run=4)  # robots, page, two matches
        result = collector.top_up(["EPL"], plan=plan, config=CONFIG)
        self.assertIsNone(result["aborted_reason"])
        self.assertTrue(result["top_up"]["budget_reached"])
        self.assertEqual(result["top_up"]["left_for_next_run"], 1)
        self.assertTrue(result["top_up"]["budget"]["capped"])

    def outdate(self, collector, *names: str) -> None:
        """Mark stored records as normalised under an older record schema (raw page not at hand)."""
        index = collector.storage.load_index()
        for name in names:
            index["fixtures"][f"fotmob:{self.ids[name]}"]["schema_version"] = "1.1.0"
        collector.storage.save_index(index)

    def test_outdated_records_are_fetched_again_with_the_budget_left_newest_first(self) -> None:
        code, _, err = self.run_cli()
        self.assertEqual(code, 0, err)
        collector = self.collector(self.site)
        self.assertEqual(collector.outdated_records(["EPL"], self.now, CONFIG), [])  # all on the current schema
        self.outdate(collector, "played", "old")
        self.site.requests.clear()
        code, result, err = self.run_cli(collector=collector)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.site.match_requests(), [self.ids["played"], self.ids["old"]])  # newest first
        outdated = result["top_up"]["outdated_records"]
        self.assertEqual((outdated["found"], outdated["refreshed"], outdated["left"]), (2, 2, 0))
        self.assertEqual(collector.outdated_records(["EPL"], self.now, CONFIG), [])
        report = (self.data / "reports" / "top_up_report.md").read_text(encoding="utf-8")
        self.assertIn("found `2`, refreshed `2`, left `0`", report)

    def test_outdated_records_never_raise_the_budget_and_respect_the_limit(self) -> None:
        self.run_cli()
        collector = self.collector(self.site)
        self.outdate(collector, "played", "played2", "old")
        plan = au.top_up_plan(collector.storage, "fotmob", ["EPL"], self.now, CONFIG)
        self.assertFalse(plan["override"])  # outdated records are not part of what the budget is set from
        limited = json.loads(json.dumps(CONFIG))
        limited["top_up"]["outdated_refresh_max"] = 1
        self.site.requests.clear()
        result = collector.top_up(["EPL"], plan=plan, config=limited)
        self.assertEqual(self.site.match_requests(), [self.ids["played2"]])
        self.assertEqual(result["top_up"]["outdated_records"]["left"], 2)
        # No budget left after the missing matches: nothing is fetched, everything is left for the next run.
        tight = self.collector(self.site, max_requests_per_run=3)
        self.site.requests.clear()
        result = tight.top_up(["EPL"], plan=plan, config=CONFIG)
        self.assertEqual(self.site.match_requests(), [])
        self.assertEqual((result["top_up"]["outdated_records"]["refreshed"],
                          result["top_up"]["outdated_records"]["left"]), (0, 2))

    def test_a_block_is_not_a_normal_end(self) -> None:
        self.site.responses[self.ids["old"]] = 403
        code, result, _ = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("403", result["aborted_reason"])

    def test_season_rollover_follows_the_default_page_and_finishes_the_old_season(self) -> None:
        """20 Jul 2027: FotMob's default page has moved to 2027/2028; 2026/2027 still has a finished match missing."""
        now = datetime(2027, 7, 20, 6, 0, tzinfo=timezone.utc)
        old = {"8500001": "2027-05-16T14:00:00Z", "8500002": "2027-05-23T14:00:00Z"}
        new = {"8500101": ("2027-07-18T14:00:00Z", True), "8500102": ("2027-07-25T14:00:00Z", False)}
        site = FakeFotMob(matches_per_season=0)
        site.current[self.epl.fotmob_id] = ("2026/2027", [listing_entry(fid, when) for fid, when in old.items()])
        for fid, when in old.items():
            site.kickoffs[fid] = (when, self.epl.fotmob_id, True)
        first = self.collector(site)
        first._now = lambda: now  # type: ignore[method-assign]
        first.store_league_list(self.epl, "2026/2027", first.provider.fetch_league_current(self.epl))
        first.collect_fixtures(["8500001"])  # stored; 8500002 is not
        site.listings[(self.epl.fotmob_id, "2026/2027")] = [listing_entry(fid, when) for fid, when in old.items()]
        site.current[self.epl.fotmob_id] = ("2027/2028", [listing_entry(fid, when, finished=done)
                                                          for fid, (when, done) in new.items()])
        for fid, (when, done) in new.items():
            site.kickoffs[fid] = (when, self.epl.fotmob_id, done)
        site.requests.clear()
        collector = self.collector(site)
        collector._now = lambda: now  # type: ignore[method-assign]
        code, result, err = self.run_cli(collector=collector)
        self.assertEqual(code, 0, err)
        league = result["top_up"]["leagues"]["EPL"]
        self.assertEqual(league["current_season"], "2027/2028")
        self.assertEqual(list(league["seasons"]), ["2026/2027", "2027/2028"])
        self.assertEqual(sorted(site.match_requests()), ["8500002", "8500101"])  # the old season finished, the new begun
        self.assertNotIn("next_season", league)  # the new season is under way
        self.assertTrue((self.data / "checkpoints" / "league_EPL_2027-2028.json").is_file())
        # The old season's list was settled when stored again, so a later run reads no page for it.
        self.assertEqual(league["seasons"]["2026/2027"]["remaining"], 0)

    def test_once_the_season_is_over_the_next_seasons_page_is_tried(self) -> None:
        ended = [listing_entry(e["id"], stamp(self.now - timedelta(days=3)), finished=True) for e in self.entries]
        for e in ended:
            self.site.kickoffs[e["id"]] = (e["status"]["utcTime"], self.epl.fotmob_id, True)
        self.site.current[self.epl.fotmob_id] = ("2026/2027", ended)
        code, result, err = self.run_cli()
        self.assertEqual(code, 0, err)
        nxt = result["top_up"]["leagues"]["EPL"]["next_season"]
        self.assertEqual((nxt["season"], nxt["listed"]), ("2027/2028", False))  # FotMob has no page yet: noted
        self.assertTrue(any("season=2027-2028" in u for u in self.site.requests))
        report = (self.data / "reports" / "top_up_report.md").read_text(encoding="utf-8")
        self.assertIn("next season 2027/2028: not listed yet", report)

    def test_top_up_refuses_a_hand_set_budget(self) -> None:
        code, _, err = self.run_cli("--max-requests", "900")
        self.assertEqual(code, 2)
        self.assertIn("sets its own request budget", err)
        self.assertEqual(self.site.requests, [])


if __name__ == "__main__":
    unittest.main()
