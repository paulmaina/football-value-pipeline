"""Live progress lines for the FotMob jobs (Paul, 8 Dec 2026; docs/plan.md, Decisions, "FotMob budgets and live
progress (8 Dec 2026)").

The collector writes one line to stderr per step, flushed at once, so the workflow log shows a run as it happens: a
plan line at the start, one line per fixtures page or match (UTC time, phase, n of total, competition, home v away,
kickoff, outcome, requests used of the budget, minutes elapsed of the collecting cap) and a closing line (totals by
outcome, requests, minutes, why it stopped). The JSON result on stdout is untouched: nothing here writes to stdout.
In a GitHub Actions run (``GITHUB_ACTIONS=true``) each phase is wrapped in ``::group::``/``::endgroup::`` so it can
be folded; the plan and closing lines stay outside the groups.

A reporter is off unless the command enables it (the CLI does for the collecting commands), so library callers and
tests see no extra output. The stream is looked up when a line is written, so a redirected ``sys.stderr`` gets it.
"""

from __future__ import annotations

import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Callable, TextIO

PREFIX = "FotMob"
# The closing line's reasons.
DONE, BUDGET, WALL_CLOCK, BLOCKED, FAILED_FIXTURES = "done", "budget", "wall clock", "blocked", "failed fixtures"


def stop_reason(aborted: str | None, *, budget_reached: bool = False, deferred: bool = False,
                wall_clock_reason: str | None = None) -> str:
    """Why a run stopped: done, budget, wall clock, blocked or failed fixtures."""
    if aborted and wall_clock_reason and aborted == wall_clock_reason:
        return WALL_CLOCK
    if budget_reached:
        return BUDGET
    if aborted and "failed in a row" in aborted:
        return FAILED_FIXTURES
    if aborted:
        return BLOCKED
    if deferred:
        return BUDGET
    return DONE


def _short(value: Any, limit: int = 120) -> str:
    text = " ".join(str(value or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def kickoff_label(value: Any) -> str:
    """``KO 2026-12-08 15:00Z`` from an ISO time, or ``KO ?``."""
    text = str(value or "").strip()
    if not text:
        return "KO ?"
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return f"KO {_short(text, 25)}"
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return "KO " + moment.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%MZ")


class Progress:
    """One-line progress reports on stderr; a no-op unless ``enabled``."""

    def __init__(
        self,
        enabled: bool = False,
        stream: TextIO | None = None,
        requests: Callable[[], int | None] | None = None,
        budget: Callable[[], int | None] | None = None,
        clock: Callable[[], float] = time.monotonic,
        now: Callable[[], datetime] | None = None,
        github: bool | None = None,
    ) -> None:
        self.enabled = enabled
        self._stream = stream
        self._requests = requests or (lambda: None)
        self._budget = budget or (lambda: None)
        self._clock = clock
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._github = github
        self.cap_minutes: float | None = None
        self.started: float | None = None
        self.outcomes: Counter[str] = Counter()
        self._group_open = False

    # ----- plumbing ---------------------------------------------------------------------------------------

    @property
    def github(self) -> bool:
        """A GitHub Actions log (``GITHUB_ACTIONS=true``, read when a line is written) unless set explicitly."""
        return (os.environ.get("GITHUB_ACTIONS") == "true") if self._github is None else self._github

    def _write(self, line: str) -> None:
        if not self.enabled:
            return
        stream = self._stream or sys.stderr
        stream.write(line + "\n")
        stream.flush()

    def start(self, cap_minutes: float | None = None) -> None:
        """Start the clock (once); ``cap_minutes`` is the collecting cap, None for a run without one."""
        if self.started is None:
            self.started = self._clock()
        if cap_minutes is not None:
            self.cap_minutes = float(cap_minutes)

    def elapsed_minutes(self) -> float:
        if self.started is None:
            return 0.0
        return max(0.0, self._clock() - self.started) / 60

    def _requests_text(self) -> str:
        used, budget = self._requests(), self._budget()
        if used is None:
            return "requests ?"
        return f"requests {used}/{budget}" if budget else f"requests {used}"

    def _minutes_text(self) -> str:
        elapsed = self.elapsed_minutes()
        if self.cap_minutes is None:
            return f"{elapsed:.1f} min elapsed"
        return f"{elapsed:.1f} of {self.cap_minutes:g} min"

    def _stamp(self) -> str:
        return self._now().astimezone(timezone.utc).strftime("%H:%M:%SZ")

    # ----- lines --------------------------------------------------------------------------------------------

    def plan(self, text: str) -> None:
        self.start()
        self._write(f"{PREFIX} plan: {text}")

    def note(self, text: str) -> None:
        self._write(f"{PREFIX} {self._stamp()} | {text} | {self._requests_text()} | {self._minutes_text()}")

    def step(self, phase: str, outcome: str, *, n: int | None = None, total: int | None = None,
             league: Any = None, home: Any = None, away: Any = None, kickoff: Any = None,
             ref: Any = None, category: str | None = None) -> None:
        """One line for one fixtures page or match; ``category`` (default: the outcome's first word) is counted."""
        self.start()
        self.outcomes[category or outcome.split(" ", 1)[0].rstrip(":,")] += 1
        if not self.enabled:
            return
        parts = [f"{PREFIX} {self._stamp()}", phase if n is None else f"{phase} {n}/{total}"]
        if league:
            parts.append(_short(league, 40))
        if ref:
            parts.append(f"#{ref}")
        if home or away:
            parts.append(f"{_short(home, 40) or '?'} v {_short(away, 40) or '?'}")
        if kickoff is not None or home or away:
            parts.append(kickoff_label(kickoff))
        parts += [_short(outcome, 160), self._requests_text(), self._minutes_text()]
        self._write(" | ".join(parts))

    def group(self, title: str) -> None:
        if not self.github:
            self._write(f"{PREFIX} -- {title}")
            return
        self.endgroup()
        self._write(f"::group::{PREFIX} {title}")
        self._group_open = True

    def endgroup(self) -> None:
        if self.github and self._group_open:
            self._write("::endgroup::")
        self._group_open = False

    def close(self, reason: str, detail: str | None = None) -> None:
        """The closing line: totals by outcome, requests used, minutes taken and why the run stopped."""
        self.endgroup()
        totals = ", ".join(f"{name} {count}" for name, count in sorted(self.outcomes.items())) or "nothing fetched"
        line = (f"{PREFIX} closing: {totals} | {self._requests_text()} | {self.elapsed_minutes():.1f} min taken"
                f" | stopped: {reason}")
        if detail:
            line += f" ({_short(detail, 200)})"
        self._write(line)
