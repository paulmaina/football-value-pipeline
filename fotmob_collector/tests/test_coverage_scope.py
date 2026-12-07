"""Coverage check scope (Paul, 1 Dec 2026; follow-up to FotMob step 5).

"current" judges only matches kicking off within the next 48 hours or kicked off within the last 7 days; every
other stored match is history, judged by "backfill". The report gives both verdicts and a run fails only on the
profile its command uses: current for collect-fixture, collect-upcoming and update-fixtures; backfill for top-up and collect-league.
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from football_research.cli import main as cli_main
from football_research.collector import ResearchCollector
from football_research.reporting import (
    CURRENT_SCOPE,
    HISTORY_SCOPE,
    CoverageReporter,
    coverage_scope,
    load_scope,
)
from tests.fixtures import REPORT_NOW, build_rich_next_data_payload, with_kickoff

NOW = REPORT_NOW
WINDOW = {"upcoming_hours": 48.0, "recent_days": 7.0}


def iso(moment) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def finished(match_id: str, kickoff, drop: tuple[str, ...] = (), **kwargs) -> dict:
    """A finished match at ``kickoff``; ``drop`` removes content blocks ("playerStats", "stats", "shotmap")."""
    payload = with_kickoff(build_rich_next_data_payload(match_id=match_id, **kwargs), kickoff)
    for key in drop:
        payload["props"]["pageProps"]["content"].pop(key, None)
    return payload


def upcoming(match_id: str, kickoff) -> dict:
    """A complete fixture before kickoff (no score, xG, statistics or lineups yet)."""
    payload = with_kickoff(build_rich_next_data_payload(match_id=match_id), kickoff)
    page = payload["props"]["pageProps"]
    page["general"].update(started=False, finished=False)
    page["header"]["status"].update(started=False, finished=False, scoreStr=None, reason=None)
    for team in page["header"]["teams"]:
        team.pop("score", None)
    for key in ("stats", "playerStats", "shotmap"):
        page["content"].pop(key, None)
    for side in ("homeTeam", "awayTeam"):
        page["content"]["lineup"][side].update(starters=[], subs=[], formation=None)
    return payload


def record_at(kickoff=None, fetched=None) -> dict:
    return {
        "kickoff_and_status": {"kickoff_utc": iso(kickoff) if kickoff else None},
        "freshness": {"fetched_at_utc": iso(fetched) if fetched else None},
    }


class WindowTests(unittest.TestCase):
    def test_window_comes_from_the_requirements_file(self) -> None:
        self.assertEqual(load_scope(), WINDOW)

    def test_window_edges_are_inside(self) -> None:
        second = timedelta(seconds=1)
        cases = {
            "exactly 48 hours ahead": (NOW + timedelta(hours=48), CURRENT_SCOPE),
            "48 hours and a second ahead": (NOW + timedelta(hours=48) + second, HISTORY_SCOPE),
            "kicking off now": (NOW, CURRENT_SCOPE),
            "exactly 7 days ago": (NOW - timedelta(days=7), CURRENT_SCOPE),
            "7 days and a second ago": (NOW - timedelta(days=7) - second, HISTORY_SCOPE),
            "last season": (NOW - timedelta(days=400), HISTORY_SCOPE),
        }
        for name, (kickoff, scope) in cases.items():
            with self.subTest(name):
                self.assertEqual(coverage_scope(record_at(kickoff), NOW, WINDOW), scope)

    def test_a_record_without_kickoff_is_placed_by_when_it_was_fetched(self) -> None:
        self.assertEqual(coverage_scope(record_at(fetched=NOW - timedelta(days=1)), NOW, WINDOW), CURRENT_SCOPE)
        self.assertEqual(coverage_scope(record_at(fetched=NOW - timedelta(days=30)), NOW, WINDOW), HISTORY_SCOPE)
        self.assertEqual(coverage_scope(record_at(), NOW, WINDOW), CURRENT_SCOPE)

    def test_a_profile_must_judge_a_scope(self) -> None:
        self.assertEqual(CoverageReporter(profile="backfill").profile, "backfill")
        with self.assertRaisesRegex(ValueError, "Unknown coverage profile"):
            CoverageReporter(profile="lenient")


class ScopedCheckTests(unittest.TestCase):
    """`report --check` as the workflow runs it after a collection: --profile current unless the command is a
    top-up or collect-league (fotmob_run_args.coverage)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.data = Path(self._tmp.name) / "data"

    def ingest(self, payload: dict) -> None:
        match_id = payload["props"]["pageProps"]["general"]["matchId"]
        raw = Path(self._tmp.name) / f"{match_id}.json"
        raw.write_text(json.dumps(payload), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            # A temporary features folder: an upcoming match's prematch capture must not reach the repository's cache.
            self.assertEqual(cli_main(["ingest-raw", "--file", str(raw), "--data-dir", str(self.data),
                                       "--features-dir", str(Path(self._tmp.name) / "features")]), 0)

    def check(self, profile: str = "current") -> tuple[int, dict, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch.object(ResearchCollector, "_now", lambda self: NOW):
            code = cli_main(["report", "--data-dir", str(self.data), "--check", "--profile", profile,
                             "--features-dir", str(Path(self._tmp.name) / "features")])
        return code, json.loads(out.getvalue()), err.getvalue()

    def report(self) -> dict:
        return json.loads((self.data / "reports" / "coverage_report.json").read_text(encoding="utf-8"))

    def markdown(self) -> str:
        return (self.data / "reports" / "coverage_report.md").read_text(encoding="utf-8")

    def test_an_old_record_missing_player_statistics_does_not_fail_a_collect_upcoming_run(self) -> None:
        self.ingest(finished("8001", NOW - timedelta(days=200), drop=("playerStats",)))
        self.ingest(upcoming("8002", NOW + timedelta(hours=20)))
        code, printed, err = self.check("current")
        self.assertEqual(code, 0, err)
        self.assertEqual(printed["requirements_scopes"]["current"], {"verdict": "MET", "met": True, "matches": 1})
        self.assertEqual(printed["requirements_scopes"]["backfill"], {"verdict": "MET", "met": True, "matches": 1})
        info = self.report()["requirements"]["information"]
        self.assertEqual((info["matches"], info["by_field"].get("player_statistics")), (1, 1))
        self.assertEqual(info["fixtures"][0]["fixture_id"], "8001")
        self.assertIn("player_statistics", info["fixtures"][0]["missing_current_only_fields"])
        self.assertEqual(self.report()["requirements"]["fixtures_missing_required_fields"], [])
        md = self.markdown()
        self.assertIn("### Information: history missing current-only fields (1 match; never a failure)", md)
        self.assertNotIn("fixtures missing required fields", md)

    def test_a_match_finished_three_days_ago_missing_xg_fails_a_current_run(self) -> None:
        self.ingest(finished("8003", NOW - timedelta(days=3), drop=("stats", "shotmap")))
        code, printed, err = self.check("current")
        self.assertEqual(code, 3)
        self.assertEqual(printed["requirements_verdict"], "NOT MET")
        missing = self.report()["requirements"]["scopes"]["current"]["fixtures_missing_required_fields"]
        self.assertEqual([row["fixture_id"] for row in missing], ["8003"])
        self.assertIn("xg_match", missing[0]["missing_required_fields"])
        self.assertIn("Coverage requirements not met", err)
        # The same match is not history, so a backfill-profile run has nothing of its own to check.
        code, printed, _ = self.check("backfill")
        self.assertEqual((code, printed["requirements_verdict"]), (0, "NO MATCHES"))

    def test_window_edges_in_a_run(self) -> None:
        """Exactly 7 days ago and exactly 48 hours ahead are current; a second further out is history."""
        self.ingest(finished("8004", NOW - timedelta(days=7), drop=("stats", "shotmap")))
        code, printed, _ = self.check("current")
        self.assertEqual((code, printed["requirements_scopes"]["current"]["matches"]), (3, 1))
        self.ingest(finished("8004", NOW - timedelta(days=7, seconds=1), drop=("stats", "shotmap")))
        code, printed, _ = self.check("current")
        self.assertEqual((code, printed["requirements_scopes"]["backfill"]["matches"]), (0, 1))
        self.ingest(upcoming("8005", NOW + timedelta(hours=48)))
        self.assertEqual(self.check("current")[1]["requirements_scopes"]["current"]["matches"], 1)
        self.ingest(upcoming("8005", NOW + timedelta(hours=48, seconds=1)))
        self.assertEqual(self.check("current")[1]["requirements_scopes"]["backfill"]["matches"], 2)

    def test_the_report_shows_both_verdicts(self) -> None:
        self.ingest(finished("8006", NOW - timedelta(days=1)))  # recent and complete
        self.ingest(finished("8007", NOW - timedelta(days=90), drop=("stats", "shotmap")))  # history, no xG
        code, printed, err = self.check("current")
        self.assertEqual(code, 0, err)
        self.assertIn("current (upcoming and recent): MET, 1 match", err)
        self.assertIn("backfill (history): NOT MET, 1 match", err)
        self.assertIn("This run is judged by: current", err)
        md = self.markdown()
        self.assertIn("- Verdict: **MET**", md)
        self.assertIn("- current (upcoming and recent): MET, 1 match", md)
        self.assertIn("- backfill (history): NOT MET, 1 match", md)
        self.assertIn("### backfill (history): fixtures missing required fields (1; does not fail this run)", md)
        code, printed, err = self.check("backfill")
        self.assertEqual((code, printed["requirements_verdict"]), (3, "NOT MET"))
        self.assertIn("This run is judged by: backfill", err)
        self.assertIn("(1; fails this run)", self.markdown())


if __name__ == "__main__":
    unittest.main()
