"""Live progress lines (Paul, 8 Dec 2026): stderr only, one line per step, the JSON result on stdout unchanged."""

from __future__ import annotations

import io
import json
import re
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from unittest.mock import patch

from football_research import cli
from football_research import progress as pg
from tests.test_automation import Fixtures

LINE = re.compile(r"^FotMob \d\d:\d\d:\d\dZ \| ")


class ProgressUnitTests(unittest.TestCase):
    def reporter(self, **kwargs):
        stream = io.StringIO()
        clock = [100.0]
        made = [0]
        reporter = pg.Progress(enabled=True, stream=stream, requests=lambda: made[0], budget=lambda: 300,
                               clock=lambda: clock[0], now=lambda: datetime(2026, 12, 8, 5, 46, 12, tzinfo=timezone.utc),
                               **kwargs)
        return reporter, stream, clock, made

    def test_off_by_default_writes_nothing(self) -> None:
        stream = io.StringIO()
        reporter = pg.Progress(stream=stream)
        reporter.plan("x")
        reporter.step("capture", "captured, lineup predicted", n=1, total=2, category="captured")
        reporter.close(pg.DONE)
        self.assertEqual(stream.getvalue(), "")
        self.assertEqual(reporter.outcomes["captured"], 1)  # still counted

    def test_a_step_line_carries_every_field(self) -> None:
        reporter, stream, clock, made = self.reporter(github=False)
        reporter.start(cap_minutes=30)
        clock[0] += 90
        made[0] = 7
        reporter.step("capture", "captured, lineup predicted", n=3, total=41, league="EPL", ref="4813", home="Arsenal",
                      away="Chelsea", kickoff="2026-12-08T15:00:00Z", category="captured")
        self.assertEqual(stream.getvalue(),
                         "FotMob 05:46:12Z | capture 3/41 | EPL | #4813 | Arsenal v Chelsea | KO 2026-12-08 15:00Z | "
                         "captured, lineup predicted | requests 7/300 | 1.5 of 30 min\n")

    def test_closing_line_totals_by_outcome_and_reason(self) -> None:
        reporter, stream, clock, made = self.reporter(github=False)
        reporter.start()
        for category in ("captured", "captured", "stored", "failed"):
            reporter.step("fixture", category, category=category)
        clock[0] += 300
        made[0] = 12
        stream.truncate(0); stream.seek(0)
        reporter.close(pg.BUDGET, "3 matches left for the next run")
        self.assertEqual(stream.getvalue(), "FotMob closing: captured 2, failed 1, stored 1 | requests 12/300 | 5.0 min "
                                            "taken | stopped: budget (3 matches left for the next run)\n")

    def test_groups_only_in_a_github_log_and_closed_before_the_closing_line(self) -> None:
        reporter, stream, _, _ = self.reporter(github=True)
        reporter.group("capture: 2 matches")
        reporter.group("finished: 1 match")
        reporter.close(pg.DONE)
        lines = stream.getvalue().splitlines()
        self.assertEqual(lines[:4], ["::group::FotMob capture: 2 matches", "::endgroup::",
                                     "::group::FotMob finished: 1 match", "::endgroup::"])
        self.assertTrue(lines[4].startswith("FotMob closing: "))
        plain, stream, _, _ = self.reporter(github=False)
        plain.group("capture: 2 matches")
        plain.endgroup()
        self.assertEqual(stream.getvalue(), "FotMob -- capture: 2 matches\n")

    def test_stop_reasons(self) -> None:
        wall = "Wall-clock cap reached; no further fetch started."
        self.assertEqual(pg.stop_reason(None), pg.DONE)
        self.assertEqual(pg.stop_reason(None, deferred=True), pg.BUDGET)
        self.assertEqual(pg.stop_reason("Request budget reached", budget_reached=True), pg.BUDGET)
        self.assertEqual(pg.stop_reason(wall, wall_clock_reason=wall), pg.WALL_CLOCK)
        self.assertEqual(pg.stop_reason("Access blocked (HTTP 403)"), pg.BLOCKED)
        self.assertEqual(pg.stop_reason("3 fixtures failed in a row on transient errors; stopping"), pg.FAILED_FIXTURES)

    def test_the_stream_is_looked_up_when_writing(self) -> None:
        reporter = pg.Progress(enabled=True, github=False)
        err = io.StringIO()
        with redirect_stderr(err):
            reporter.plan("2 fixtures")
        self.assertEqual(err.getvalue(), "FotMob plan: 2 fixtures\n")


class CliProgressTests(Fixtures):
    """The CLI's collecting commands write the lines to stderr; stdout is the same JSON as before."""

    def run_cli(self, command: list[str], collector) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}):
            code = cli.main([*command, "--data-dir", str(self.data)], collector_override=collector)
        return code, out.getvalue(), err.getvalue()

    def test_refresh_lookahead_plan_steps_and_closing_line(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        self.capture(self.ids["soon"], 0.5)  # fresh: skipped
        code, out, err = self.run_cli(["refresh-lookahead"], collector)
        self.assertEqual(code, 0, err)
        result = json.loads(out)  # stdout is only the JSON result
        self.assertEqual(result["refresh"]["status"], "refreshed")
        self.assertNotIn("FotMob plan", out)
        lines = err.splitlines()
        plan = next(i for i, line in enumerate(lines) if line.startswith("FotMob plan: "))
        self.assertIn("2 fixtures in the next 48 h, 1 need a capture (0 stale, 1 missing)", lines[plan])
        self.assertIn("2 finished matches missing; budget 300 requests, collecting cap 30 min", lines[plan])
        steps = [line for line in lines if LINE.match(line)]
        self.assertTrue(any("| fixtures page 1/1 | EPL |" in line and "1 already fresh" in line for line in steps),
                        steps)
        capture = [line for line in steps if "| capture 1/1 |" in line]
        self.assertEqual(len(capture), 1, steps)
        self.assertRegex(capture[0], r"\| captured, lineup (predicted|confirmed|not out yet) \| requests \d+/300 \| "
                                     r"\d+\.\d of 30 min$")
        finished = [line for line in steps if "| finished " in line]
        self.assertEqual([f"finished {n}/2" in line for n, line in enumerate(finished, 1)], [True, True])
        self.assertTrue(all("stored (" in line for line in finished), finished)
        self.assertIn("::group::FotMob capture: 1 matches kicking off in the next 48 h", lines)
        closing = [line for line in lines if line.startswith("FotMob closing: ")]
        self.assertEqual(len(closing), 1)
        self.assertRegex(closing[0], r"^FotMob closing: captured 1, pages 1, stored 2 \| requests \d+/300 \| "
                                     r"\d+\.\d min taken \| stopped: done$")
        self.assertEqual(lines[-1], closing[0])
        # Every group opened is closed, and none is open around the closing line.
        self.assertEqual(sum(l.startswith("::group::") for l in lines), lines.count("::endgroup::"))
        self.assertEqual(lines[-2], "::endgroup::")
        # The per-fixture log line drops to debug while progress is on: no duplicate of the progress line.
        self.assertNotIn("Collected fixture", err)

    def test_fresh_says_so_with_no_request(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        collector.collect_fixtures([self.ids["played"], self.ids["played2"]])
        self.capture(self.ids["soon"], 0.5)
        self.capture(self.ids["later"], 6)
        self.site.requests.clear()
        code, out, err = self.run_cli(["refresh-lookahead"], self.collector(self.site))
        self.assertEqual((code, json.loads(out)["refresh"]["status"]), (0, "fresh"))
        self.assertEqual(self.site.requests, [])
        self.assertRegex(err.splitlines()[-1], r"^FotMob closing: nothing fetched \| requests 0/300 \| .* \| "
                                               r"stopped: done \(everything fresh; no request\)$")

    def test_the_budget_is_named_as_the_reason(self) -> None:
        collector = self.collector(self.site)
        self.store_list(collector)
        code, out, err = self.run_cli(["refresh-lookahead", "--max-requests", "8"], self.collector(self.site))
        self.assertEqual(json.loads(out)["refresh"]["status"], "partial")
        self.assertIn("capture: 1 matches left for the next run (request budget)", err)
        self.assertRegex(err.splitlines()[-1], r"stopped: budget \(1 matches left for the next run\)$")

    def test_top_up_plan_steps_per_competition_and_closing_line(self) -> None:
        code, out, err = self.run_cli(["top-up", "--leagues", "EPL"], self.collector(self.site))
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["top_up"]["stored_now"], 3)
        lines = err.splitlines()
        plan = next(line for line in lines if line.startswith("FotMob plan: "))
        self.assertIn("weekly top-up of 1 competitions", plan)
        self.assertIn("budget 300 (default)", plan)
        self.assertIn("::group::FotMob top-up EPL: fixtures page and finished matches", lines)
        self.assertTrue(any("| fixtures page | EPL |" in line and "(2026/2027, current)" in line for line in lines))
        finished = [line for line in lines if "| finished 2026/2027 " in line]
        self.assertEqual(len(finished), 3, lines)
        self.assertRegex(lines[-1], r"^FotMob closing: pages 1, stored 3 \| requests \d+/300 \| \d+\.\d min taken \| "
                                    r"stopped: done$")


if __name__ == "__main__":
    unittest.main()
