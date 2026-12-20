"""Test helper: the master release switch (master_shortlist_config.json, live).

Tests of the pre-release behaviour (the old master writing master_shortlist.csv, the new master in shadow) run under
live "old", which is exactly the rollback state: the committed config with only its `live` field changed.
"""
from __future__ import annotations

import contextlib
import json
import tempfile
from pathlib import Path
from unittest import mock

import master_shortlist as ms

# The lists' market exclusions before the Asian-handicap-only change (14 Dec 2026): tests about other behaviour (Pinnacle
# scope, frozen replay, research checks) on home win, away win and double chance offers pin these.
PRE_AH_ONLY_EXCLUSIONS = ('Double Chance 12', 'Draw No Bet Away', 'Draw No Bet Home', 'Over 1.5')


# The lists' rules before the odds cap at 1.50 (20 Dec 2026): tests about other behaviour on offers priced above 1.50
# pin these, and the master's own window before it (none: master_reconciliation_config.json execution's).
PRE_CAP_RULES = {'value_rule': 'local-research-no-loss-120-200-v1', 'cagey_tier_rule': 'no-loss-market-reference-120-200-v6'}


def pre_cap_settings() -> dict:
    """The live cagey/value settings with the lists' rules as they were before the 1.50 cap."""
    import price_edge_cagey_shortlist as v28
    return {**v28.load_settings(), **PRE_CAP_RULES}


@contextlib.contextmanager
def pre_cap():
    """The live configs with the lists' rules and the master's odds window as they were before the 1.50 cap."""
    import price_edge_cagey_shortlist as v28
    settings = pre_cap_settings()
    with mock.patch.object(v28, 'load_settings', return_value=settings), ms.odds_window_scope(None):
        yield


def pre_ah_only_settings() -> dict:
    """The live cagey/value settings with the exclusions as they were before 14 Dec 2026."""
    import price_edge_cagey_shortlist as v28
    return {**v28.load_settings(), 'excluded_markets': list(PRE_AH_ONLY_EXCLUSIONS)}


@contextlib.contextmanager
def switched(live: str):
    """The committed master_shortlist_config.json with only its `live` switch set to `live`."""
    config = json.loads(ms.CONFIG.read_text(encoding='utf-8'))
    config['live'] = live
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'master_shortlist_config.json'
        path.write_text(json.dumps(config), encoding='utf-8')
        with mock.patch.object(ms, 'CONFIG', path):
            yield


class OldMasterLive:
    """Mixin for TestCase classes about the pre-release behaviour: every test runs under live "old"."""

    def setUp(self):
        super().setUp()
        self._master_switch = switched('old')
        self._master_switch.__enter__()
        self.addCleanup(self._master_switch.__exit__, None, None, None)


class NewMasterLive:
    """Mixin for TestCase classes about the 14 Nov 2026 release (the new master live, the old master in shadow): every
    test runs under live "new", the state before the strong-team release (23 Nov 2026) and its rollback state."""

    def setUp(self):
        super().setUp()
        self._master_switch = switched('new')
        self._master_switch.__enter__()
        self.addCleanup(self._master_switch.__exit__, None, None, None)


class StrongMasterLive:
    """Mixin for TestCase classes about the strong-team release (23 Nov 2026: the strong master live, today's master in
    shadow): every test runs under live "strong", the state before live "previous" (28 Nov 2026) and a rollback state."""

    def setUp(self):
        super().setUp()
        self._master_switch = switched('strong')
        self._master_switch.__enter__()
        self.addCleanup(self._master_switch.__exit__, None, None, None)


_MODULE_SWITCHES = []


def pin_module(live: str) -> None:
    """setUpModule helper: the whole test module runs under live `live` (undo with unpin_module in tearDownModule).
    Classes inside may still switch again (e.g. OldMasterLive)."""
    context = switched(live)
    context.__enter__()
    _MODULE_SWITCHES.append(context)


def unpin_module() -> None:
    if _MODULE_SWITCHES:
        _MODULE_SWITCHES.pop().__exit__(None, None, None)
