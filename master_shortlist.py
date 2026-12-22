"""Master shortlist and immutable legacy replay.

Since 28 Nov 2026 (Paul): live "previous" — the previous master (master_reconciliation, rule master-new-fill-rule-v4)
is the only master list, written as master_shortlist.csv with no shadow list: VERSION_PREVIOUS_LIVE, then
VERSION_RATIO_LIVE (the market ratio, 7-14 Dec 2026) and, since 14 Dec 2026, VERSION_AH_LIVE (Asian handicap lines
only). The strong-team master and old master code below stays for rollback and archived replay only.

Release (decided by Paul on 14 Nov 2026, a deliberate exception: released without waiting for the live comparison
verdict; docs/plan.md, Phase 5): the new master rule (master_reconciliation, rule master-new-fill-rule-v4 with the
fill and quote timing checks) writes the live master_shortlist.csv, recorded as VERSION_NEW_LIVE. The old master
logic below keeps running in shadow as master_shortlist_old.csv (with master_shortlist_old_audit.csv).
master_shortlist_config.json `live` is the single switch: "old" restores the pre-release live output byte for byte
(old master in master_shortlist.csv, new master in shadow as master_shortlist_new.csv).

The old master uses master-profit-15-pinnacle-markets-v9. The source
shortlist union supplies native Pinnacle Asian Handicap, win and 1X/X2
offers for fifteen distinct fixtures, ranked by market profit probability.
The master keeps the original offered price and shows frozen context for review.
"""

import io
import contextlib
import json
import math
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import numpy as np
import pandas as pd

import shortlist_window

VERSION_V1 = 'master-10-v1'
VERSION = 'master-10-v2'
VERSION_MARKET = 'master-profit-market-v5'
VERSION_AH = 'master-profit-no-dc-v6'
VERSION_NO_TOTALS = 'master-profit-no-dc-no-over15-v7'
VERSION_CONTEXT = 'master-profit-15-context-v8'
VERSION_PINNACLE_MARKETS = 'master-profit-15-pinnacle-markets-v9'
CONTEXT_VERSIONS = (VERSION_CONTEXT, VERSION_PINNACLE_MARKETS)
MARKET_VERSIONS = (VERSION_MARKET, VERSION_AH, VERSION_NO_TOTALS, *CONTEXT_VERSIONS)
VERSIONS = (VERSION_V1, VERSION, *MARKET_VERSIONS)
BASIS_PINNACLE = 'Pinnacle fair price'
BASIS_FIT = 'market-implied fit B'
BASIS_CORRECTED = 'cagey-corrected fit'
BASIS_UNAVAILABLE = 'unavailable'


def _flag_true(value) -> bool:
    return value is True or str(value).strip().lower() in ('true', '1')


def basis(row: Mapping) -> str:
    """Where a candidate's ranking no-loss probability came from (see the module docstring)."""
    if row.get('reference_type') == 'c-cagey':
        return BASIS_CORRECTED
    if row.get('reference_type') == 'c':
        return BASIS_FIT  # priced from fit B, which exists only when usable
    if row.get('market') != 'Over 1.5' and _flag_true(row.get('fit_usable')):
        return BASIS_FIT
    return BASIS_PINNACLE
FILE = 'master_shortlist.csv'
SIZE = 10
MIN_EDGE = 0.01
TOLERANCE = 1e-9
PRICE_VALUE = 'value'
PRICE_BELOW_THRESHOLD = 'below value threshold'
COST_REASON = 'expected profit after stake cost below 0'
NOT_SELECTED_PREFIX = 'other qualifying line chosen for this fixture'
COLUMNS = ['master_rank', 'kickoff_utc', 'league', 'home_team', 'away_team', 'fixture_id', 'market_to_bet',
           'market', 'value_market_group', 'handicap_side', 'handicap_line', 'bookmaker', 'offered_decimal_odds',
           'fair_odds', 'minimum_odds_master', 'edge', 'reference_type', 'master_no_loss_probability',
           'master_price_flag', 'p_narrow', 'in_value_shortlist', 'in_cagey_tier', 'per_stake_cost',
           'offered_last_update_utc', 'pinnacle_last_update_utc', 'evaluated_at_utc', 'selection_policy_version',
           'master_version']
COLUMNS_V1 = COLUMNS
# v2: the event the price belongs to (closing-price lookups bind to it) and the ranking basis.
COLUMNS_V2 = [*COLUMNS[:COLUMNS.index('fixture_id') + 1], 'odds_event_id',
              *COLUMNS[COLUMNS.index('fixture_id') + 1:COLUMNS.index('master_no_loss_probability') + 1],
              'master_probability_basis', *COLUMNS[COLUMNS.index('master_no_loss_probability') + 1:]]
from master_selection import EXTRA_COLUMNS
COLUMNS_V3 = [*COLUMNS_V2, *EXTRA_COLUMNS]
from master_selection_ah import EXTRA_COLUMNS as AH_COLUMNS
COLUMNS_AH = [*COLUMNS_V3, *AH_COLUMNS]
from master_context_review import COLUMNS as CONTEXT_COLUMNS
COLUMNS_CONTEXT = [*COLUMNS_AH, *CONTEXT_COLUMNS]
COLUMNS = COLUMNS_V2  # legacy schema; columns(version) supplies each recorded version


CONFIG = Path(__file__).with_name('master_shortlist_config.json')
# Release of the new master (decided by Paul, 14 Nov 2026). The live file's rows carry this version in
# new_master_version; the rule itself is master_reconciliation.VERSION (master-new-fill-rule-v4), unchanged.
VERSION_NEW_LIVE = 'master-new-fill-rule-v4-live-v10'
LIVE_NEW, LIVE_OLD = 'new', 'old'
# Release of the strong-team master (decided by Paul, 23 Nov 2026, as a deliberate exception to the release gate):
# live "strong" writes it as master_shortlist.csv (rows carry this version in new_master_version; the rule is
# master_strong.VERSION) and today's master (master-new-fill-rule-v4) runs in shadow as master_shortlist_new.csv, the
# comparison and rollback baseline. Rolling back is setting live to "new".
LIVE_STRONG = 'strong'
# The live version of each strong-master rule (master_strong.VERSIONS; Paul's rule changes of 24 Nov 2026 are edits of
# the live rule, each a new rule version and a new live version). A run records both (summary 'version' and 'rule'),
# and replays under the rule it recorded.
STRONG_LIVE_VERSIONS = {'master-strong-team-v1': 'master-strong-team-v1-live-v11',
                        'master-strong-team-v2': 'master-strong-team-v2-live-v12',
                        'master-strong-team-v3': 'master-strong-team-v3-live-v13',
                        'master-strong-team-v4': 'master-strong-team-v4-live-v14',
                        'master-strong-team-v5': 'master-strong-team-v5-live-v15',
                        'master-strong-team-v6': 'master-strong-team-v6-live-v16',
                        'master-strong-team-v7': 'master-strong-team-v7-live-v17'}
VERSION_STRONG_LIVE = STRONG_LIVE_VERSIONS['master-strong-team-v7']
STRONG_FAILED = "STRONG MASTER FAILED - TODAY'S MASTER PUBLISHED"
STRONG_LIVE_STATUS = ('live master: the strong-team master, released by Paul on 23 Nov 2026 as a deliberate exception '
                      'to the release gate (offline: no measurable difference from today\'s master); graded beside '
                      'today\'s master (master_shortlist_new.csv) with the rollback rule in master_shortlist_config.json')
STRONG_LIVE_NOTE = ('Live: master_shortlist.csv is the strong-team master. Today\'s master (master-new-fill-rule-v4) '
                    'runs in shadow as master_shortlist_new.csv, the comparison and rollback baseline; the columns '
                    'in_old_master, old_master_rank and old_master_same_offer and overlap_with_old_master compare '
                    'with it. Rolling back is master_shortlist_config.json live "new".')
# The previous master back live alone (decided by Paul, 28 Nov 2026): live "previous" writes today's master (rule
# master-new-fill-rule-v4, unchanged) as master_shortlist.csv, recorded as VERSION_PREVIOUS_LIVE, with no shadow list:
# neither the strong-team master nor the old master (v9) runs, and nothing is compared with it. Its rows count with
# the same rule's earlier rows (price_edge_tracking.new_master_versions), so its graded history continues. The strong
# and old masters' code, configs and graded files stay, dormant; rolling back is setting live to "strong" or "new".
LIVE_PREVIOUS = 'previous'
VERSION_PREVIOUS_LIVE = 'master-new-fill-rule-v4-live-v18'
PREVIOUS_LIVE_STATUS = ('live master: the previous master (master-new-fill-rule-v4), back live as the only master list '
                        "by Paul's decision of 28 Nov 2026; no shadow list")
PREVIOUS_LIVE_NOTE = ('Live: master_shortlist.csv is the previous master (master-new-fill-rule-v4), the only master '
                      'list. No shadow list runs, so nothing is compared with it; in_old_master, old_master_rank and '
                      'old_master_same_offer are always empty.')
# The market ratio (Paul, 7 Dec 2026; docs/plan.md Phase 11): live from 7 to 14 Dec 2026 (10 Asian handicap and 5 home
# win / away win / 1X / X2 slots, master_reconciliation.select_ratio), recorded as VERSION_RATIO_LIVE with its rule in
# the summary's market_ratio section. Retired by the Asian-handicap-only master: its runs still replay from the rule
# they recorded (recorded_ratio), and their graded picks stay in the master's history.
VERSION_RATIO_LIVE = 'master-market-ratio-v1-live-v19'
RATIO_LIVE_STATUS = ('live master: the previous master (master-new-fill-rule-v4) with the market ratio '
                     '(master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks)')
# The Asian-handicap-only master (Paul, 14 Dec 2026; docs/plan.md Decisions, "Asian-handicap-only pipeline"): the
# previous master (master-new-fill-rule-v4, unchanged) on Asian handicap lines only (master_reconciliation
# AH_ONLY_VERSION: any other nominated market is not executable, so a short list stays short), recorded as
# VERSION_AH_LIVE with the summary section asian_handicap_only. Its graded picks continue the master's history. No
# switch: runs before it replay under the version they recorded.
VERSION_AH_LIVE = 'master-asian-handicap-only-v1-live-v20'
AH_LIVE_STATUS = ('live master: the previous master (master-new-fill-rule-v4) on Asian handicap lines only '
                  '(master-asian-handicap-only-v1: every pick an Asian handicap line on Pinnacle\'s ladder, one per match)')
OLD_FILE = 'master_shortlist_old.csv'
OLD_AUDIT_FILE = 'master_shortlist_old_audit.csv'
SUMMARY_FILE = 'master_shortlist_summary.json'
OLD_SUMMARY_KEY = 'master_shortlist_old'
RELEASE_FILES = (OLD_FILE, OLD_AUDIT_FILE, SUMMARY_FILE)
# A run's release incidents (run summary key `master_release`, absent when both masters ran): the new master failed
# and the old master was published as the live list for that run, or the old master (shadow) failed and the run has
# no comparison baseline. Reported by the run's readable report, the weekly report and the reports check.
RELEASE_STATUS_KEY = 'master_release'
NEW_MASTER_FAILED = 'NEW MASTER FAILED - OLD MASTER PUBLISHED'
BASELINE_MISSING = 'COMPARISON BASELINE MISSING'
LIVE_STATUS = ('live master: released by Paul on 14 Nov 2026 as a deliberate exception, without waiting for the live '
               'comparison verdict; graded beside the old master with the rollback rule in master_shortlist_config.json')
LIVE_NOTE = ('Live: master_shortlist.csv is this list. The old master runs in shadow as master_shortlist_old.csv; the '
             'columns in_old_master, old_master_rank and old_master_same_offer and overlap_with_old_master compare '
             'with it.')
# The live file names its overlap columns after the old master it compares with; in shadow (live "old") the new
# master keeps the shadow-period names (in_live_master, ...), so the pre-release output is restored byte for byte.
LIVE_RENAMES = {'in_live_master': 'in_old_master', 'live_master_rank': 'old_master_rank',
                'live_master_same_offer': 'old_master_same_offer'}
SUMMARY_RENAMES = {'overlap_with_live_master': 'overlap_with_old_master', 'live_master_fixtures': 'old_master_fixtures',
                   'live_only': 'old_only', **LIVE_RENAMES}


def live_columns(fit: bool = False, heads_up: bool = False, absences: bool = False, ratio: bool = False,
                 fotmob: bool = False, view: bool = False, research_fill: bool = False,
                 home_preference: bool = False, price_drift: bool = False,
                 research_gap: bool = False, fill_floor: bool = False) -> List[str]:
    """The live (released) new master file's columns: the rule's, with the overlap columns renamed, then the
    inspection details of flagged picks (master_inspection.COLUMNS; empty on every other row). `fit`: the run's
    decision rows carry fit_totals_line (master_reconciliation.columns_for). `heads_up`: the run recorded heads-up
    inputs (master_heads_up.SUMMARY_KEY, since 30 Nov 2026): its columns last, filled on ranked picks only.
    `absences`: those inputs include FotMob absences (since 3 Dec 2026): master_heads_up.ABSENCE_COLUMNS after them.
    `ratio`: the run used the market ratio (master_reconciliation.RATIO_COLUMNS after the rule's columns). `fotmob`:
    the heads-up inputs include the FotMob facts (Phase 10 step 5, since 7 Dec 2026): master_heads_up.FOTMOB_COLUMNS
    last. `view`: the decision rows were priced through the research view (C6S2 everywhere, 9 Dec 2026):
    master_reconciliation.VIEW_COLUMNS after the rule's (and the ratio's) columns. `research_fill`: the run recorded
    the research-fill floor (since 15 Dec 2026): master_reconciliation.RESEARCH_FILL_COLUMN last. `home_preference`:
    the run recorded the home preference (since 19 Dec 2026): master_reconciliation.HOME_PREFERENCE_COLUMNS last of
    all. `price_drift`: the run recorded the price-drift skip (since 19 Dec 2026): master_reconciliation.
    PRICE_DRIFT_COLUMNS after everything. `research_gap`: the run recorded the research-gap skip (since 20 Dec 2026):
    master_reconciliation.RESEARCH_GAP_COLUMN after those. `fill_floor`: the run recorded the fill floor (since 22 Dec
    2026): master_reconciliation.FILL_FLOOR_COLUMN after those."""
    import master_reconciliation as mr
    import master_inspection
    import master_heads_up
    return ([LIVE_RENAMES.get(c, c) for c in mr.columns_for(fit, ratio, view)] + list(master_inspection.COLUMNS)
            + (list(master_heads_up.COLUMNS) if heads_up else [])
            + (list(master_heads_up.ABSENCE_COLUMNS) if heads_up and absences else [])
            + (list(master_heads_up.FOTMOB_COLUMNS) if heads_up and fotmob else [])
            + ([mr.RESEARCH_FILL_COLUMN] if research_fill else [])
            + (list(mr.HOME_PREFERENCE_COLUMNS) if home_preference else [])
            + (list(mr.PRICE_DRIFT_COLUMNS) if price_drift else [])
            + ([mr.RESEARCH_GAP_COLUMN] if research_gap else [])
            + ([mr.FILL_FLOOR_COLUMN] if fill_floor else []))


def _renamed(value):
    """A shadow-period summary in the live names (keys only; values unchanged)."""
    if isinstance(value, dict):
        return {SUMMARY_RENAMES.get(k, k): _renamed(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_renamed(v) for v in value]
    return value


def selection_module(version):
    if version == VERSION_PINNACLE_MARKETS:
        import master_selection_pinnacle_markets
        return master_selection_pinnacle_markets
    if version == VERSION_CONTEXT:
        import master_selection_fifteen
        return master_selection_fifteen
    if version == VERSION_NO_TOTALS:
        import master_selection_no_totals
        return master_selection_no_totals
    if version == VERSION_AH:
        import master_selection_ah
        return master_selection_ah
    if version == VERSION_MARKET:
        import master_selection
        return master_selection
    raise ValueError(f'No market selector for {version!r}')


def load_config() -> Dict[str, object]:
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    if not isinstance(config, dict):
        raise ValueError('Unknown master shortlist config')
    return config


def configured_version():
    """The old master's selector (live before the release, shadow since). Archived replay never reads this config."""
    config = load_config()
    if config.get('version') not in VERSIONS:
        raise ValueError('Unknown configured master shortlist version')
    return config['version']


def configured_live() -> str:
    """The single release switch: "new" (the new master writes master_shortlist.csv, the old one runs in shadow) or
    "old" (the pre-release behaviour, byte for byte)."""
    live = load_config().get('live')
    if live not in (LIVE_PREVIOUS, LIVE_NEW, LIVE_OLD, LIVE_STRONG):
        raise ValueError('master_shortlist_config.json: live must be "previous", "strong", "new" or "old"')
    return live


def recorded_ah_only(info: Optional[Mapping]) -> bool:
    """Whether a run's master summary records the Asian-handicap-only master (VERSION_AH_LIVE)."""
    return (info or {}).get('version') == VERSION_AH_LIVE


def odds_window(config: Optional[Mapping] = None) -> Optional[dict]:
    """The live master's odds window (master_shortlist_config.json odds_window; Paul, 20 Dec 2026): an offer is
    executable only at odds above min_odds_exclusive and at most max_odds_inclusive, in place of
    master_reconciliation_config.json execution's. None (null or no block): the master exactly as before (the
    rollback)."""
    block = (load_config() if config is None else config).get('odds_window')
    if block is None:
        return None
    if not isinstance(block, dict) or not {'min_odds_exclusive', 'max_odds_inclusive'} <= set(block):
        raise ValueError('master_shortlist_config.json: odds_window needs min_odds_exclusive and max_odds_inclusive')
    low, high = block['min_odds_exclusive'], block['max_odds_inclusive']
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in (low, high)) or not 1 <= low < high:
        raise ValueError('master_shortlist_config.json: odds_window must be odds with min_odds_exclusive below '
                         'max_odds_inclusive')
    return {'min_odds_exclusive': float(low), 'max_odds_inclusive': float(high)}


_WINDOW_SCOPE: List[Optional[dict]] = []


@contextlib.contextmanager
def odds_window_scope(window: Optional[Mapping]):
    """Replays through refresh(): the odds window a run recorded (recorded_odds_window; None: none) in place of the
    live config's."""
    _WINDOW_SCOPE.append(None if window is None else dict(window))
    try:
        yield
    finally:
        _WINDOW_SCOPE.pop()


def live_odds_window() -> Optional[dict]:
    """The odds window the live master applies: a replay's odds_window_scope, else the live config's."""
    return _WINDOW_SCOPE[-1] if _WINDOW_SCOPE else odds_window()


def recorded_odds_window(info: Optional[Mapping]) -> Optional[dict]:
    """The odds window a run recorded in its master summary (odds_window), or None: the run used
    master_reconciliation_config.json execution's."""
    section = (info or {}).get('odds_window')
    return None if not section else {k: float(section[k]) for k in ('min_odds_exclusive', 'max_odds_inclusive')}


def research_fill_floor(config: Optional[Mapping] = None) -> Optional[float]:
    """The live research-fill floor (master_shortlist_config.json research_fill.min_market_no_loss; Paul, 15 Dec 2026):
    research may fill a master slot only when the market no-loss on that line is at least it. None (null or no block):
    no floor, the master exactly as on 14 Dec 2026 (the rollback)."""
    block = (load_config() if config is None else config).get('research_fill')
    if block is None:
        return None
    if not isinstance(block, dict) or 'min_market_no_loss' not in block:
        raise ValueError('master_shortlist_config.json: research_fill needs min_market_no_loss (a number, or null)')
    floor = block['min_market_no_loss']
    if floor is None:
        return None
    if isinstance(floor, bool) or not isinstance(floor, (int, float)) or not 0 < float(floor) < 1:
        raise ValueError('master_shortlist_config.json: research_fill.min_market_no_loss must be between 0 and 1')
    return float(floor)


_FLOOR_SCOPE: List[Optional[float]] = []


@contextlib.contextmanager
def research_fill_scope(floor: Optional[float]):
    """Replays through refresh(): the floor a run recorded (recorded_research_fill; None: none) in place of the live
    config's, as workflow_checks replays previous_live with it."""
    _FLOOR_SCOPE.append(floor)
    try:
        yield
    finally:
        _FLOOR_SCOPE.pop()


def live_research_fill() -> Optional[float]:
    """The floor the live master applies: a replay's research_fill_scope, else the live config's."""
    return _FLOOR_SCOPE[-1] if _FLOOR_SCOPE else research_fill_floor()


def recorded_research_fill(info: Optional[Mapping]) -> Optional[float]:
    """The research-fill floor a run recorded in its master summary (research_fill), or None: the run ran without it."""
    section = (info or {}).get('research_fill')
    return None if not section else float(section['min_market_no_loss'])


def home_preference(config: Optional[Mapping] = None) -> Optional[float]:
    """The live home preference (master_shortlist_config.json home_preference.max_no_loss_behind; Paul, 19 Dec 2026):
    a home-side pick goes ahead of an away-side one whose market no-loss is at most this much higher
    (master_reconciliation.select). None (null or no block): no preference, the master exactly as before (the
    rollback)."""
    block = (load_config() if config is None else config).get('home_preference')
    if block is None:
        return None
    if not isinstance(block, dict) or 'max_no_loss_behind' not in block:
        raise ValueError('master_shortlist_config.json: home_preference needs max_no_loss_behind (a number, or null)')
    margin = block['max_no_loss_behind']
    if margin is None:
        return None
    if isinstance(margin, bool) or not isinstance(margin, (int, float)) or not 0 <= float(margin) < 1:
        raise ValueError('master_shortlist_config.json: home_preference.max_no_loss_behind must be from 0 to below 1')
    return float(margin)


_HOME_SCOPE: List[Optional[float]] = []


@contextlib.contextmanager
def home_preference_scope(margin: Optional[float]):
    """Replays through refresh(): the home preference a run recorded (recorded_home_preference; None: none) in place
    of the live config's."""
    _HOME_SCOPE.append(margin)
    try:
        yield
    finally:
        _HOME_SCOPE.pop()


def live_home_preference() -> Optional[float]:
    """The home preference the live master applies: a replay's home_preference_scope, else the live config's."""
    return _HOME_SCOPE[-1] if _HOME_SCOPE else home_preference()


def recorded_home_preference(info: Optional[Mapping]) -> Optional[float]:
    """The home preference a run recorded in its master summary (home_preference), or None: the run ran without it."""
    section = (info or {}).get('home_preference')
    return None if not section else float(section['max_no_loss_behind'])


def price_drift_limit(config: Optional[Mapping] = None) -> Optional[float]:
    """The live price-drift skip (master_shortlist_config.json price_drift.max_points_against; Paul, 19 Dec 2026): a
    nomination whose Pinnacle price drifted against the bet by at least this many points is withdrawn before the
    master is chosen (master_reconciliation.price_drift). None (null, live since 22 Dec 2026, or no block): no skip and
    no price-drift columns; each pick's move stays recorded in heads_up_price_move_points."""
    block = (load_config() if config is None else config).get('price_drift')
    if block is None:
        return None
    if not isinstance(block, dict) or 'max_points_against' not in block:
        raise ValueError('master_shortlist_config.json: price_drift needs max_points_against (a number, or null)')
    limit = block['max_points_against']
    if limit is None:
        return None
    if isinstance(limit, bool) or not isinstance(limit, (int, float)) or not 0 < float(limit) < 100:
        raise ValueError('master_shortlist_config.json: price_drift.max_points_against must be above 0 and below 100')
    return float(limit)


_DRIFT_SCOPE: List[Optional[float]] = []


@contextlib.contextmanager
def price_drift_scope(limit: Optional[float]):
    """Replays through refresh(): the price-drift skip a run recorded (recorded_price_drift; None: none) in place of
    the live config's."""
    _DRIFT_SCOPE.append(limit)
    try:
        yield
    finally:
        _DRIFT_SCOPE.pop()


def live_price_drift() -> Optional[float]:
    """The price-drift skip the live master applies: a replay's price_drift_scope, else the live config's."""
    return _DRIFT_SCOPE[-1] if _DRIFT_SCOPE else price_drift_limit()


def recorded_price_drift(info: Optional[Mapping]) -> Optional[float]:
    """The price-drift skip a run recorded in its master summary (price_drift), or None: the run ran without it."""
    section = (info or {}).get('price_drift')
    return None if not section else float(section['max_points_against'])


def research_gap_points(config: Optional[Mapping] = None) -> Optional[float]:
    """The live research-gap skip (master_shortlist_config.json research_gap.min_points_above_cagey; Paul, 20 Dec
    2026): a nomination whose research no-loss is at least this many points above the cagey tier's, while the cagey
    tier's is above Pinnacle's margin-free one, is withdrawn before the master is chosen (master_reconciliation.
    research_gap). None (null or no block): no skip, the master exactly as before (the rollback)."""
    block = (load_config() if config is None else config).get('research_gap')
    if block is None:
        return None
    if not isinstance(block, dict) or 'min_points_above_cagey' not in block:
        raise ValueError('master_shortlist_config.json: research_gap needs min_points_above_cagey (a number, or null)')
    points = block['min_points_above_cagey']
    if points is None:
        return None
    if isinstance(points, bool) or not isinstance(points, (int, float)) or not 0 < float(points) < 100:
        raise ValueError('master_shortlist_config.json: research_gap.min_points_above_cagey must be above 0 and below '
                         '100')
    return float(points)


_GAP_SCOPE: List[Optional[float]] = []


@contextlib.contextmanager
def research_gap_scope(points: Optional[float]):
    """Replays through refresh(): the research-gap skip a run recorded (recorded_research_gap; None: none) in place
    of the live config's."""
    _GAP_SCOPE.append(points)
    try:
        yield
    finally:
        _GAP_SCOPE.pop()


def live_research_gap() -> Optional[float]:
    """The research-gap skip the live master applies: a replay's research_gap_scope, else the live config's."""
    return _GAP_SCOPE[-1] if _GAP_SCOPE else research_gap_points()


def recorded_research_gap(info: Optional[Mapping]) -> Optional[float]:
    """The research-gap skip a run recorded in its master summary (research_gap), or None: the run ran without it."""
    section = (info or {}).get('research_gap')
    return None if not section else float(section['min_points_above_cagey'])


def fill_floor(config: Optional[Mapping] = None) -> Optional[float]:
    """The live fill floor (master_shortlist_config.json fill_floor.min_market_no_loss; Paul, 22 Dec 2026): no place is
    filled with a pick whose market no-loss is below it, so a short list stays short (master_reconciliation.select).
    None (null or no block): the fill steps as before (the rollback)."""
    block = (load_config() if config is None else config).get('fill_floor')
    if block is None:
        return None
    if not isinstance(block, dict) or 'min_market_no_loss' not in block:
        raise ValueError('master_shortlist_config.json: fill_floor needs min_market_no_loss (a number, or null)')
    floor = block['min_market_no_loss']
    if floor is None:
        return None
    if isinstance(floor, bool) or not isinstance(floor, (int, float)) or not 0 < float(floor) < 1:
        raise ValueError('master_shortlist_config.json: fill_floor.min_market_no_loss must be between 0 and 1')
    return float(floor)


_FILL_SCOPE: List[Optional[float]] = []


@contextlib.contextmanager
def fill_floor_scope(floor: Optional[float]):
    """Replays through refresh(): the fill floor a run recorded (recorded_fill_floor; None: none) in place of the live
    config's."""
    _FILL_SCOPE.append(floor)
    try:
        yield
    finally:
        _FILL_SCOPE.pop()


def live_fill_floor() -> Optional[float]:
    """The fill floor the live master applies: a replay's fill_floor_scope, else the live config's."""
    return _FILL_SCOPE[-1] if _FILL_SCOPE else fill_floor()


def recorded_fill_floor(info: Optional[Mapping]) -> Optional[float]:
    """The fill floor a run recorded in its master summary (fill_floor), or None: the run filled as before."""
    section = (info or {}).get('fill_floor')
    return None if not section else float(section['min_market_no_loss'])


def recorded_ratio(info: Optional[Mapping]) -> Optional[dict]:
    """The market ratio rule a run recorded in its master summary (market_ratio), or None: the run ran without it."""
    section = (info or {}).get('market_ratio')
    if not section:
        return None
    return {'version': section['version'], 'slots': dict(section['slots']),
            'cross_fill_tiers': list(section['cross_fill_tiers'])}


def strong_rule(live_version: Optional[str]) -> Optional[str]:
    """The strong-master rule a live version belongs to (None: not a strong-master live version)."""
    return next((rule for rule, live in STRONG_LIVE_VERSIONS.items() if live == live_version), None)


def strong_live_columns(rule: Optional[str] = None) -> List[str]:
    """The live file's columns under live "strong": master_strong.live_columns() with the overlap columns named after
    the baseline (LIVE_RENAMES), then the inspection details (master_inspection.COLUMNS). `rule`: the strong-master
    rule (the current one when omitted); weak_link and weak_link_reasons exist since master-strong-team-v5."""
    import master_inspection
    import master_strong
    config = master_strong.load_config(version=rule)
    return [LIVE_RENAMES.get(c, c) for c in master_strong.live_columns(config)] + list(master_inspection.COLUMNS)


def strong_live(decisions: pd.DataFrame, baseline: Optional[pd.DataFrame], generated_at_utc=None,
                predictions: Optional[pd.DataFrame] = None, cagey_model_version: Optional[str] = None,
                cagey: Optional[Mapping] = None, rule: Optional[str] = None):
    """The live master under live "strong": (frame, summary). The strong-team master (master_strong.live_frame) in the
    live file's schema, ordered as the live master is (master_reconciliation.stable_order), with the live master's
    summary of it (master_reconciliation.summary) plus the strong master's own (key 'strong') and the inspection
    details of flagged picks. `baseline` is today's master (shadow), for the overlap columns only. `rule`: the
    strong-master rule (master_strong.VERSIONS; the current one when omitted): a replay passes the run's own."""
    import master_reconciliation as mr
    import master_inspection
    import master_strong
    config = mr.load_config()
    strong_config = master_strong.load_config(version=rule)
    live_version = STRONG_LIVE_VERSIONS[strong_config['version']]
    frame = master_strong.live_frame(decisions, predictions, baseline, generated_at_utc, version=live_version,
                                     config=strong_config)
    frame = mr.stable_order(frame)
    strong_info = master_strong.summary(frame, strong_config, generated_at_utc=generated_at_utc)
    picked = (baseline.loc[baseline.new_master_decision.eq('SHORTLISTED')]
              if baseline is not None and len(baseline) else baseline)  # overlap counts: the baseline's picks
    info = _renamed(mr.summary(frame, picked, config, generated_at_utc))
    clock = mr.run_clock(mr._records(decisions), generated_at_utc)
    frame, details = master_inspection.annotate(frame, predictions, clock, config, cagey_model_version, cagey)
    by_rank = {frame.at[i, 'new_master_rank']: d for i, d in details.items()}
    for pick in info['for_inspection']['picks']:
        pick['detail'] = by_rank.get(pick['new_master_rank'])
    info.update(version=live_version, rule=strong_config['version'], status=STRONG_LIVE_STATUS,
                note=STRONG_LIVE_NOTE, strong=_renamed(strong_info))
    frame = frame.rename(columns=LIVE_RENAMES).reindex(columns=strong_live_columns(strong_config['version']))
    return frame, json.loads(json.dumps(info, default=str))


def matches_strong(frame: pd.DataFrame, expected: pd.DataFrame, rule: Optional[str] = None) -> bool:
    """The written live strong-master file carries exactly the replayed one (strong_live_columns(rule)), with the
    same tolerances as matches()."""
    wanted = strong_live_columns(rule)
    if list(frame.columns) != wanted:
        return False
    left, right = _as_csv(frame), _as_csv(expected.reindex(columns=wanted))
    if len(left) != len(right):
        return False
    return all(_same(got, want) for column in wanted
               for got, want in zip(left[column].astype(object), right[column].astype(object)))


def strong_release(decisions: pd.DataFrame, out_dir, run_summary: Mapping,
                   predictions: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Live "strong": today's master in shadow first (master_shortlist_new.csv and its summary, the baseline), then the
    strong-team master as the live FILE, its summary in SUMMARY_FILE and run_summary['master_shortlist']. The old
    master (v9) is no longer written. If the strong master fails, today's master is published as the live FILE for
    that run (STRONG_FAILED); if the baseline fails, the strong master is live and the run has no baseline
    (BASELINE_MISSING)."""
    import warnings
    import master_reconciliation as mr
    import master_strong
    from master_selection import AUDIT_FILE
    out = Path(out_dir)
    for name in (AUDIT_FILE, OLD_FILE, OLD_AUDIT_FILE, *mr.SUPERSEDED_FILES):
        (out / name).unlink(missing_ok=True)
    master_strong.remove_shadow(out)  # the separate strong shadow: the strong master is FILE itself now
    run_summary.pop(RELEASE_STATUS_KEY, None)
    run_summary.pop(OLD_SUMMARY_KEY, None)
    generated = run_summary.get('generated_at_utc')
    baseline = None
    try:
        baseline = mr.write_shadow(decisions, out, None, generated, predictions)
    except Exception as exc:  # the baseline must never break or alter the live run
        warnings.warn(f'{BASELINE_MISSING}: today\'s master (shadow) failed ({error_text(exc)})')
        mr.remove_shadow(out)
        run_summary[RELEASE_STATUS_KEY] = {
            'status': BASELINE_MISSING, 'error': error_text(exc), 'baseline': mr.VERSION,
            'note': "Today's master (shadow, the strong master's baseline) failed in this run: the strong master is "
                    'live as usual, its overlap columns have nothing to compare with, and this run has no comparison '
                    'baseline for the rollback rule.'}
    try:
        frame, info = strong_live(decisions, baseline, generated, predictions, run_summary.get('cagey_model_version'),
                                  cagey_settings(run_summary))
    except Exception as exc:
        if baseline is None:  # nothing to publish: both failed
            raise
        warnings.warn(f'{STRONG_FAILED} ({error_text(exc)})')
        mr.remove_shadow(out)
        frame, info = new_live(decisions, None, generated, predictions, run_summary.get('cagey_model_version'),
                               cagey_settings(run_summary))
        run_summary[RELEASE_STATUS_KEY] = {
            'status': STRONG_FAILED, 'error': error_text(exc),
            'note': "The strong master failed in this run, so master_shortlist.csv is today's master for this run (as "
                    'with live "new", without the old master shadow); the switch is unchanged and the next run tries '
                    'the strong master again.'}
    frame.to_csv(out / FILE, index=False)
    (out / SUMMARY_FILE).write_text(json.dumps(info, indent=2, default=str) + '\n', encoding='utf-8')
    run_summary['master_shortlist'] = info
    return frame


def is_new_schema(row: Mapping) -> bool:
    """A row of the new master's file (every nominated offer), as opposed to an old-master pick row."""
    return 'new_master_decision' in row


def is_pick(row: Mapping) -> bool:
    """A master pick: every row of an old-master file; in a new-master file only the ranked picks (SHORTLISTED)."""
    return not is_new_schema(row) or row.get('new_master_decision') == 'SHORTLISTED'


def columns(version: str = VERSION) -> List[str]:
    if version not in VERSIONS:
        raise ValueError(f'Unknown master shortlist version {version!r}')
    if version in CONTEXT_VERSIONS:
        return COLUMNS_CONTEXT
    if version in (VERSION_AH, VERSION_NO_TOTALS):
        return COLUMNS_AH
    if version == VERSION_MARKET:
        return COLUMNS_V3
    return COLUMNS_V2 if version == VERSION else COLUMNS_V1


def _reasons(text) -> List[str]:
    return [r for r in str(text or '').split('; ') if r and r != 'nan']


def price_only(reasons: List[str]) -> bool:
    """True when every rejection reason is about the price, never about the data."""
    return all(r.startswith('edge below ') or r == COST_REASON or r.startswith(NOT_SELECTED_PREFIX) for r in reasons)


def _number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors='coerce')


def pool(decisions: pd.DataFrame, version: str = VERSION) -> pd.DataFrame:
    """Candidates that passed the data checks, with their value flag and safety."""
    if decisions is None or decisions.empty:
        return pd.DataFrame()
    frame = decisions.copy()
    # Master keeps its existing price-edge pool while the main shortlist can
    # independently qualify by team-research profit probability.
    if 'price_edge_rejection_reasons' in frame:
        frame['rejection_reasons'] = frame['price_edge_rejection_reasons']
    price, edge = _number(frame.get('offered_decimal_odds')), _number(frame.get('edge'))
    reasons = frame.get('rejection_reasons', pd.Series('', index=frame.index)).map(_reasons)
    usable = price.notna() & edge.notna() & frame.get('reference_type').notna() & reasons.map(price_only)
    frame = frame.loc[usable].copy()
    if frame.empty:
        return frame
    reasons = reasons.loc[frame.index]
    value = (_number(frame.edge) + TOLERANCE >= MIN_EDGE) & ~reasons.map(lambda r: COST_REASON in r)
    frame['master_price_flag'] = np.where(value, PRICE_VALUE, PRICE_BELOW_THRESHOLD)
    pinnacle = _number(frame.get('pinnacle_no_loss_probability'))
    corrected = _number(frame['corrected_no_loss_probability']) if 'corrected_no_loss_probability' in frame \
        else pd.Series(np.nan, index=frame.index)
    if version == VERSION_V1:
        frame['master_no_loss_probability'] = pinnacle.fillna(corrected)
        return frame
    cagey = frame.reference_type.eq('c-cagey')
    safety = corrected.where(cagey, pinnacle)
    frame['master_no_loss_probability'] = safety
    labels = pd.Series([basis(r) for r in frame.to_dict('records')], index=frame.index, dtype=object)
    frame['master_probability_basis'] = labels.where(safety.notna(), BASIS_UNAVAILABLE)
    return frame


def _order(frame: pd.DataFrame) -> pd.DataFrame:
    """Value bets first, safest first (then edge); below-threshold fill next, closest to fair first (then safest).

    Odds descending and stable keys break any remaining ties deterministically.
    """
    value = frame.master_price_flag == PRICE_VALUE
    safe = frame.master_no_loss_probability.astype(float).fillna(-1.0)
    edge = _number(frame.edge)
    return frame.assign(
        _value=value.astype(int), _first=np.where(value, safe, edge), _second=np.where(value, edge, safe),
        _odds=_number(frame.offered_decimal_odds),
    ).sort_values(['_value', '_first', '_second', '_odds', 'kickoff_utc', 'market', 'bookmaker'],
                  ascending=[False, False, False, False, True, True, True], kind='stable')


def _event_ids(predictions: Optional[pd.DataFrame]) -> Dict[tuple, str]:
    from performance_tracking import fixture_key, utc
    if predictions is None or not len(predictions) or 'odds_event_id' not in predictions:
        return {}
    events = {}
    for row in predictions.astype(object).where(predictions.notna(), None).to_dict('records'):
        event = str(row.get('odds_event_id') or '').strip()
        if event:
            events[(fixture_key(row), utc(row.get('kickoff_utc')))] = event
    return events


def build(decisions: pd.DataFrame, predictions: Optional[pd.DataFrame] = None, version: str = None, *,
          execution_policy: Optional[Mapping] = None) -> pd.DataFrame:
    """The master shortlist of one run (empty frame with the version's columns when nothing qualifies).

    `predictions` (the run's forecasts) supplies each pick's odds event id under v2.
    """
    if execution_policy is not None:
        from quote_policy import policy_scope
        with policy_scope(execution_policy):
            return build(decisions, predictions, version)
    from performance_tracking import fixture_key, utc
    if version is None:
        version = VERSION  # historical API default; live writes use the explicit config
    if version in MARKET_VERSIONS:
        module = selection_module(version)
        return module.select(module.evaluate(decisions, predictions))
    wanted = columns(version)
    candidates = pool(decisions, version)
    if candidates.empty:
        return pd.DataFrame(columns=wanted)
    candidates['_fixture'] = candidates.apply(fixture_key, axis=1)
    best = _order(candidates).drop_duplicates('_fixture')
    top = _order(best).head(SIZE).copy()
    fair = _number(top.fair_odds)
    score = _number(top.get('corrected_cagey_score', pd.Series(np.nan, index=top.index)))
    top['master_rank'] = range(1, len(top) + 1)
    top['minimum_odds_master'] = fair * (1 + MIN_EDGE)
    top['p_narrow'] = 1 - score
    top['in_value_shortlist'] = top.get('decision', pd.Series(index=top.index, dtype=object)).eq('SHORTLISTED')
    top['in_cagey_tier'] = top.get('cagey_tier_decision', pd.Series(index=top.index, dtype=object)).eq('SHORTLISTED')
    top['master_version'] = version
    if version == VERSION:
        events = _event_ids(predictions)
        top['odds_event_id'] = [events.get((fixture_key(r), utc(r.get('kickoff_utc'))))
                                for r in top.to_dict('records')]
    return top.reindex(columns=wanted).reset_index(drop=True)


def summary(frame: pd.DataFrame, version: str = None) -> Dict[str, object]:
    if version is None:
        version = str(frame.master_version.iloc[0]) if len(frame) else frame.attrs.get('master_version', VERSION)
    if version in MARKET_VERSIONS:
        return selection_module(version).summary(frame)
    flags = frame['master_price_flag'] if len(frame) else pd.Series(dtype=object)
    extra = {} if version == VERSION_V1 else {
        'probability_basis': 'no-loss probability labelled by its source: cagey-corrected fit (c-cagey), '
                             'market-implied fit B (whenever usable), else the Pinnacle fair win share (half '
                             'lines and over 1.5 only); none -> ranked last'}
    return {'version': version, 'size': SIZE, 'n_bets': int(len(frame)),
            'value_bets': int((flags == PRICE_VALUE).sum()),
            'below_threshold_bets': int((flags == PRICE_BELOW_THRESHOLD).sum()),
            'min_edge_for_value': MIN_EDGE,
            'rule': 'the run\'s evaluated candidates that passed the data checks (a candidate may fail only on price); '
                    'one per match: value bets (edge >= 1% vs their fair reference) first, safest first; then '
                    'below-value-threshold bets (edge under 1%, possibly still positive) closest to fair price '
                    'first; first 10 matches; fewer only when fewer matches qualify', **extra}


def _as_csv(frame: pd.DataFrame) -> pd.DataFrame:
    """The frame as the CSV file holds it, so written and replayed lists compare like for like."""
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False)
    buffer.seek(0)
    try:
        return pd.read_csv(buffer, low_memory=False)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=list(frame.columns))


def _same(got, want) -> bool:
    numeric = (int, float, np.integer, np.floating)
    if isinstance(want, numeric) and not isinstance(want, (bool, np.bool_)):
        if not isinstance(got, numeric) or isinstance(got, (bool, np.bool_)):
            return False
        if math.isnan(want) or math.isnan(got):
            return math.isnan(want) and math.isnan(got)
        return math.isclose(float(got), float(want), abs_tol=1e-7, rel_tol=1e-8)
    if isinstance(want, float) and math.isnan(want):
        return isinstance(got, float) and math.isnan(got)
    return type(got) is type(want) and got == want


def matches(frame: pd.DataFrame, expected: pd.DataFrame, version: str = None) -> bool:
    """The written list carries exactly the replayed one: the full schema, every field.

    Text, flags, identities, timestamps and booleans must be identical; numbers
    (prices, fair odds, edge, probabilities, line, stake cost) agree within
    max(1e-7 absolute, 1e-8 relative), the solver tolerance used elsewhere.
    """
    if version is None:
        recorded = expected.get('master_version', pd.Series(dtype=str)).dropna()
        version = (recorded.iloc[0] if len(recorded) else expected.attrs.get('master_version'))
        version = version or (VERSION_AH if 'master_replacement_status' in expected else VERSION_MARKET if 'master_profit_probability' in expected else VERSION)
    wanted = columns(version)
    if list(frame.columns) != wanted:
        return False
    left, right = _as_csv(frame), _as_csv(expected.reindex(columns=wanted))
    if len(left) != len(right) or list(left.columns) != list(right.columns):
        return False
    for column in wanted:
        for got, want in zip(left[column].astype(object), right[column].astype(object)):
            if not _same(got, want):
                return False
    return True


def _old_master(decisions: pd.DataFrame, run_summary: Mapping, predictions: Optional[pd.DataFrame], version: str):
    """The old master logic of one run: (list, selection audit or None, selector module or None)."""
    if version in MARKET_VERSIONS:
        from master_selection import require_generation_clock
        module = selection_module(version)
        clock = require_generation_clock(decisions, run_summary.get('generated_at_utc'))
        from quote_policy import policy_scope, load_policy
        lookahead = run_summary.get('shortlist_lookahead_hours', shortlist_window.LEGACY_HOURS)
        with shortlist_window.scope(lookahead), policy_scope(run_summary.get('quote_execution_policy') or load_policy()):
            audit = module.evaluate(decisions, predictions, clock)
            frame = module.select(audit)
        return frame, audit, module
    return build(decisions, predictions, version), None, None


def matches_new(frame: pd.DataFrame, expected: pd.DataFrame) -> bool:
    """The written live new-master file carries exactly the replayed one (every nominated offer, every column of
    live_columns()), with the same tolerances as matches()."""
    import master_reconciliation as mr
    import master_heads_up
    wanted = live_columns(all(c in expected.columns for c in mr.FIT_COLUMNS),
                          all(c in expected.columns for c in master_heads_up.COLUMNS),
                          all(c in expected.columns for c in master_heads_up.ABSENCE_COLUMNS),
                          all(c in expected.columns for c in mr.RATIO_COLUMNS),
                          all(c in expected.columns for c in master_heads_up.FOTMOB_COLUMNS),
                          all(c in expected.columns for c in mr.VIEW_COLUMNS),
                          mr.RESEARCH_FILL_COLUMN in expected.columns,
                          all(c in expected.columns for c in mr.HOME_PREFERENCE_COLUMNS),
                          all(c in expected.columns for c in mr.PRICE_DRIFT_COLUMNS),
                          mr.RESEARCH_GAP_COLUMN in expected.columns, mr.FILL_FLOOR_COLUMN in expected.columns)
    if list(frame.columns) != wanted:
        return False
    left, right = _as_csv(frame), _as_csv(expected.reindex(columns=wanted))
    if len(left) != len(right):
        return False
    return all(_same(got, want) for column in wanted
               for got, want in zip(left[column].astype(object), right[column].astype(object)))


def write(decisions: pd.DataFrame, out_dir, run_summary: Mapping,
          predictions: Optional[pd.DataFrame] = None, *, version: Optional[str] = None) -> pd.DataFrame:
    """Write FILE with the old master logic and record its summary in the run summary (mutates `run_summary`).

    The live path while master_shortlist_config.json says live "old" (the pre-release behaviour)."""
    if version is None:
        version = configured_version()
    columns(version)  # reject unknown versions before writing any output
    frame, audit, module = _old_master(decisions, run_summary, predictions, version)
    if audit is not None:
        audit.to_csv(Path(out_dir)/module.AUDIT_FILE, index=False)
    else:
        from master_selection import AUDIT_FILE
        (Path(out_dir)/AUDIT_FILE).unlink(missing_ok=True)
    frame.to_csv(Path(out_dir) / FILE, index=False)
    with shortlist_window.scope(run_summary.get('shortlist_lookahead_hours', shortlist_window.LEGACY_HOURS)):
        run_summary['master_shortlist'] = summary(frame, version)
    return frame


def write_old_shadow(decisions: pd.DataFrame, out_dir, run_summary: Mapping,
                     predictions: Optional[pd.DataFrame] = None) -> Optional[pd.DataFrame]:
    """The old master in shadow (live "new"): OLD_FILE and OLD_AUDIT_FILE, byte for byte what write() puts in FILE
    and its audit, and its summary in run_summary[OLD_SUMMARY_KEY]. A failure only warns and removes them."""
    import warnings
    out = Path(out_dir)
    version = None
    try:
        version = configured_version()
        frame, audit, _ = _old_master(decisions, run_summary, predictions, version)
        if audit is not None:
            audit.to_csv(out / OLD_AUDIT_FILE, index=False)
        else:
            (out / OLD_AUDIT_FILE).unlink(missing_ok=True)
        frame.to_csv(out / OLD_FILE, index=False)
        with shortlist_window.scope(run_summary.get('shortlist_lookahead_hours', shortlist_window.LEGACY_HOURS)):
            run_summary[OLD_SUMMARY_KEY] = summary(frame, version)
        return frame
    except Exception as exc:  # the shadow must never break or alter the live run
        warnings.warn(f'{BASELINE_MISSING}: old master shadow failed ({error_text(exc)})')
        for name in (OLD_FILE, OLD_AUDIT_FILE):
            (out / name).unlink(missing_ok=True)
        run_summary.pop(OLD_SUMMARY_KEY, None)
        run_summary[RELEASE_STATUS_KEY] = {
            'status': BASELINE_MISSING, 'error': error_text(exc), 'old_master_version': version,
            'note': 'The old master (shadow) failed in this run: the new master is live as usual, its overlap columns '
                    'have nothing to compare with, and this run has no comparison baseline for the rollback rule.'}
        return None


def cagey_settings(summary: Mapping) -> Optional[dict]:
    """The run's per-scope cagey correction from its summary (price_edge_cagey_shortlist.correction_live), or None
    for runs that record none (D everywhere)."""
    if not summary or summary.get('cagey_correction_live') is None:
        return None
    return {'cagey_correction_live': summary['cagey_correction_live'],
            'cagey_corrections': summary.get('cagey_corrections')}


def new_live(decisions: pd.DataFrame, old_master: Optional[pd.DataFrame], generated_at_utc=None,
             predictions: Optional[pd.DataFrame] = None, cagey_model_version: Optional[str] = None,
             cagey: Optional[Mapping] = None, *, version: str = VERSION_NEW_LIVE, status: str = LIVE_STATUS,
             note: str = LIVE_NOTE, ratio: Optional[Mapping] = None, ah_only: bool = False,
             research_fill: Optional[float] = None, home: Optional[float] = None,
             price_drift: Optional[float] = None, heads_up: Optional[Mapping] = None,
             research_gap: Optional[float] = None, odds_window: Optional[Mapping] = None,
             fill_floor: Optional[float] = None):
    """The live master under the release: (frame, summary). Exactly the new master's shadow output (the rule's
    reconcile and summary on the same inputs) with VERSION_NEW_LIVE in place of the rule version and the live status
    and note; the overlap columns compare with the old master and are named after it (LIVE_RENAMES). Each pick the
    research view strongly disputes gets its inspection details (master_inspection: reporting only) in its row and in
    the summary's "For inspection" section; no pick, rank or decision depends on them."""
    import master_reconciliation as mr
    import master_inspection
    config = mr.with_odds_window(mr.load_config(), odds_window)
    frame = mr.reconcile(decisions, old_master, config, predictions, generated_at_utc, version=version, ratio=ratio,
                         ah_only=ah_only, research_fill_floor=research_fill, home_margin=home,
                         price_drift_limit=price_drift, heads_up=heads_up, research_gap_points=research_gap,
                         fill_floor=fill_floor)
    frame = mr.stable_order(frame)  # platform-independent row order (ties in theory no longer follow float noise)
    info = _renamed(mr.summary(frame, old_master, config, generated_at_utc, ratio=ratio, ah_only=ah_only,
                               research_fill_floor=research_fill, home_margin=home,
                               price_drift_limit=price_drift, research_gap_points=research_gap,
                               fill_floor=fill_floor))
    clock = mr.run_clock(mr._records(decisions), generated_at_utc)
    frame, details = master_inspection.annotate(frame, predictions, clock, config, cagey_model_version, cagey)
    by_rank = {frame.at[i, 'new_master_rank']: d for i, d in details.items()}
    for pick in info['for_inspection']['picks']:
        pick['detail'] = by_rank.get(pick['new_master_rank'])
    info.update(version=version, status=status, note=note)
    return frame.rename(columns=LIVE_RENAMES), json.loads(json.dumps(info, default=str))


def previous_live(decisions: pd.DataFrame, generated_at_utc=None, predictions: Optional[pd.DataFrame] = None,
                  cagey_model_version: Optional[str] = None, cagey: Optional[Mapping] = None,
                  heads_up: Optional[Mapping] = None, ratio: Optional[Mapping] = None, ah_only: bool = False,
                  research_fill: Optional[float] = None, home: Optional[float] = None,
                  price_drift: Optional[float] = None, research_gap: Optional[float] = None,
                  odds_window: Optional[Mapping] = None, fill_floor: Optional[float] = None):
    """The live master under live "previous": (frame, summary). Exactly new_live with no old master (the rule's
    reconcile, ranks, tiers, labels and inspection details on the same inputs), recorded as VERSION_PREVIOUS_LIVE with
    the rule in 'rule'. The summary carries no overlap section: no other list runs.

    `heads_up`: the run's frozen heads-up inputs (master_heads_up.recorded(run summary); None for runs before 30 Nov
    2026). With them, master_heads_up.columns(heads_up) are appended (filled on the ranked picks; the absence columns
    only for runs that recorded absences, since 3 Dec 2026) and the summary gets their counts; every other column,
    row and decision is the same either way (display and reporting only).

    `ratio`: the market ratio's rule (recorded_ratio(), replaying a run of 7-14 Dec 2026): the picks come from
    master_reconciliation.select_ratio, the rows record VERSION_RATIO_LIVE and the summary gets market_ratio.
    `ah_only` (live since 14 Dec 2026; recorded_ah_only() in a replay): Asian handicap lines only, the rows record
    VERSION_AH_LIVE and the summary gets asian_handicap_only. Neither: exactly the output of 28 Nov - 7 Dec 2026
    (VERSION_PREVIOUS_LIVE).
    `research_fill` (the research-fill floor, live since 15 Dec 2026: research_fill_floor(); recorded_research_fill()
    in a replay): research-only nominations below it are withdrawn, master_reconciliation.RESEARCH_FILL_COLUMN is
    appended last and the summary gets research_fill; the version is unchanged. None: exactly
    the output without it.
    `home` (the home preference, live since 19 Dec 2026: home_preference(); recorded_home_preference() in a replay):
    step 1 prefers home-side picks within it (master_reconciliation.select), master_reconciliation.HOME_PREFERENCE_COLUMNS
    are appended last of all and the summary gets home_preference; the version is unchanged. None: exactly the output
    without it.
    `price_drift` (the price-drift skip, live 19-22 Dec 2026: price_drift_limit(); recorded_price_drift() in a
    replay): nominations whose price drifted against the bet by at least it, as `heads_up` recorded, are withdrawn
    before selection (master_reconciliation.price_drift), master_reconciliation.PRICE_DRIFT_COLUMNS are appended after
    everything and the summary gets price_drift; the version is unchanged. None: exactly the output without it.
    `research_gap` (the research-gap skip, live since 20 Dec 2026: research_gap_points(); recorded_research_gap() in a
    replay): nominations the research view rates at least it points above the cagey tier while the cagey tier is above
    Pinnacle are withdrawn before selection (master_reconciliation.research_gap), master_reconciliation.
    RESEARCH_GAP_COLUMN is appended after everything and the summary gets research_gap; the version is unchanged.
    None: exactly the output without it.
    `odds_window` (the master's odds window, live since 20 Dec 2026: odds_window(); recorded_odds_window() in a
    replay): offers outside it are not executable (master_reconciliation.with_odds_window) and the summary gets
    odds_window; the version and columns are unchanged. None: exactly the output without it
    (master_reconciliation_config.json execution's window).
    `fill_floor` (the fill floor, live since 22 Dec 2026: fill_floor(); recorded_fill_floor() in a replay): no place is
    filled with a pick whose market no-loss is below it (master_reconciliation.select), master_reconciliation.
    FILL_FLOOR_COLUMN is appended after everything and the summary gets fill_floor; the version is unchanged. None:
    exactly the output without it."""
    import master_reconciliation as mr
    import master_heads_up
    if ah_only:
        version, status = VERSION_AH_LIVE, AH_LIVE_STATUS
    elif ratio is None:
        version, status = VERSION_PREVIOUS_LIVE, PREVIOUS_LIVE_STATUS
    else:
        version, status = VERSION_RATIO_LIVE, RATIO_LIVE_STATUS
    frame, info = new_live(decisions, None, generated_at_utc, predictions, cagey_model_version, cagey,
                           version=version, status=status, note=PREVIOUS_LIVE_NOTE, ratio=ratio, ah_only=ah_only,
                           research_fill=research_fill, home=home, price_drift=price_drift, heads_up=heads_up,
                           research_gap=research_gap, odds_window=odds_window, fill_floor=fill_floor)
    info.pop(SUMMARY_RENAMES['overlap_with_live_master'], None)
    for pick in info.get('top_picks') or []:
        pick.pop('in_old_master', None)
        pick.pop('old_master_same_offer', None)
    info['rule'] = mr.VERSION
    if odds_window is not None:  # the master's odds window (20 Dec 2026): only runs made under it record it
        info['odds_window'] = {'version': mr.ODDS_WINDOW_VERSION, **mr.window_bounds(odds_window)}
    if heads_up is not None:
        frame = master_heads_up.annotate(frame, heads_up)
        info['heads_up'] = json.loads(json.dumps(master_heads_up.summary(frame), default=str))
    if research_fill is not None:  # last, after the Heads-up: only runs made under the floor have it
        frame[mr.RESEARCH_FILL_COLUMN] = float(research_fill)
    if home is not None:  # last of all: only runs made under the home preference have them
        preferred = frame.pop(mr.HOME_PREFERRED_COLUMN)
        frame[mr.HOME_PREFERENCE_COLUMN] = float(home)
        frame[mr.HOME_PREFERRED_COLUMN] = preferred
    if price_drift is not None:  # after everything: only runs made under the price-drift skip have them
        moves = frame.pop(mr.PRICE_MOVE_COLUMN)
        frame[mr.PRICE_MOVE_COLUMN] = moves
        frame[mr.PRICE_DRIFT_COLUMN] = float(price_drift)
    if research_gap is not None:  # after everything: only runs made under the research-gap skip have it
        frame[mr.RESEARCH_GAP_COLUMN] = float(research_gap)
    if fill_floor is not None:  # after everything: only runs made under the fill floor have it
        frame[mr.FILL_FLOOR_COLUMN] = float(fill_floor)
    return frame, info


def previous_release(decisions: pd.DataFrame, out_dir, run_summary: Mapping,
                     predictions: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Live "previous": the previous master as the live FILE, its summary in SUMMARY_FILE and
    run_summary['master_shortlist'], and nothing else: every shadow file and shadow summary key is removed. With no
    other list to publish, a failure fails the run, as when both masters failed before."""
    import master_reconciliation as mr
    import master_strong
    from master_selection import AUDIT_FILE
    out = Path(out_dir)
    for name in (AUDIT_FILE, OLD_FILE, OLD_AUDIT_FILE):
        (out / name).unlink(missing_ok=True)
    mr.remove_shadow(out)  # master_shortlist_new.csv: the same list is FILE itself now
    master_strong.remove_shadow(out)
    run_summary.pop(RELEASE_STATUS_KEY, None)
    run_summary.pop(OLD_SUMMARY_KEY, None)
    import master_heads_up
    frame, info = previous_live(decisions, run_summary.get('generated_at_utc'), predictions,
                                run_summary.get('cagey_model_version'), cagey_settings(run_summary),
                                master_heads_up.recorded(run_summary), ah_only=True,
                                research_fill=live_research_fill(), home=live_home_preference(),
                                price_drift=live_price_drift(), research_gap=live_research_gap(),
                                odds_window=live_odds_window(), fill_floor=live_fill_floor())
    frame.to_csv(out / FILE, index=False)
    (out / SUMMARY_FILE).write_text(json.dumps(info, indent=2, default=str) + '\n', encoding='utf-8')
    run_summary['master_shortlist'] = info
    return frame


def release(decisions: pd.DataFrame, out_dir, run_summary: Mapping,
            predictions: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Live "new": the old master in shadow first (OLD_FILE), then the new master as the live FILE, its summary in
    SUMMARY_FILE and run_summary['master_shortlist']. Shadow-period files are removed."""
    import master_reconciliation as mr
    from master_selection import AUDIT_FILE
    out = Path(out_dir)
    config = mr.load_config()
    for name in (AUDIT_FILE, config['file'], config['summary_file'], *mr.SUPERSEDED_FILES):
        (out / name).unlink(missing_ok=True)
    run_summary.pop(RELEASE_STATUS_KEY, None)
    old = write_old_shadow(decisions, out, run_summary, predictions)
    generated = run_summary.get('generated_at_utc')
    try:
        frame, info = new_live(decisions, old, generated, predictions, run_summary.get('cagey_model_version'),
                               cagey_settings(run_summary))
    except Exception as exc:
        if old is None:  # nothing to publish: both masters failed
            raise
        return _publish_old_after_new_failure(decisions, out, run_summary, predictions, exc)
    frame.to_csv(out / FILE, index=False)
    (out / SUMMARY_FILE).write_text(json.dumps(info, indent=2, default=str) + '\n', encoding='utf-8')
    run_summary['master_shortlist'] = info
    return frame


def error_text(exc: BaseException) -> str:
    return f'{type(exc).__name__}: {exc}'


def _publish_old_after_new_failure(decisions: pd.DataFrame, out: Path, run_summary: Mapping,
                                   predictions: Optional[pd.DataFrame], exc: BaseException) -> pd.DataFrame:
    """The new master failed: publish the old master as the live FILE for this run, exactly as live "old" writes it
    (FILE, its audit, run_summary['master_shortlist']), with no shadow or release file, and record the failure."""
    import warnings
    warnings.warn(f'{NEW_MASTER_FAILED} ({error_text(exc)})')
    for name in RELEASE_FILES:
        (out / name).unlink(missing_ok=True)
    run_summary.pop(OLD_SUMMARY_KEY, None)
    frame = write(decisions, out, run_summary, predictions)
    run_summary[RELEASE_STATUS_KEY] = {
        'status': NEW_MASTER_FAILED, 'error': error_text(exc),
        'note': 'The new master failed in this run, so master_shortlist.csv is the old master for this run (as with '
                'live "old"); the switch is unchanged and the next run tries the new master again.'}
    return frame


def refresh(decisions: pd.DataFrame, out_dir, run_summary: Mapping, predictions: Optional[pd.DataFrame] = None):
    """Write the master lists for a v28 run; otherwise remove any copy seeded from an earlier run.

    Live "new" (the release): the new master in FILE, the old master in shadow (OLD_FILE). Live "old": exactly the
    pre-release behaviour (old master in FILE, new master in shadow). Used by both the full forecast and the
    stored-forecast refresh so neither can publish a master list that is missing or belongs to a previous run.
    """
    from price_edge_cagey_shortlist import POLICY
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    with totals_fallback_scope(recorded_totals_fallback(run_summary)):  # the run's switch, for every fit rebuilt here
        frame = _refresh(decisions, out_dir, run_summary, predictions, POLICY)
    lucky(frame, out_dir, run_summary, decisions, predictions)
    return frame


def lucky(frame: Optional[pd.DataFrame], out_dir, run_summary: Mapping, decisions: Optional[pd.DataFrame] = None,
          predictions: Optional[pd.DataFrame] = None) -> None:
    """Lucky_Picks (Paul, 7 Dec 2026; display only): six picks drawn from the master just written (lucky_picks.py),
    written beside it as raw/lucky_picks.csv and its summary. Only a new-schema master (master-new-fill-rule-v4, live
    or with the market ratio) has them; otherwise any copy seeded from an earlier run is removed. The run summary
    records the rule the run drew under (lucky_picks.SUMMARY_KEY, since 15 Dec 2026), which every replay reads,
    and since lucky-picks-v7 (17 Dec 2026) its whole Lucky set, carried on from the run before (lucky_sets.advance;
    `decisions` and `predictions` only name why a pick changed and which match was postponed; a run that draws under a
    rule without sets carries the set on, lucky_sets.carry). It
    never changes the master or any decision, and a failure only warns and removes its own files."""
    import warnings
    import lucky_picks
    run_summary.pop(lucky_picks.SUMMARY_KEY, None)
    try:
        if frame is None or 'new_master_decision' not in frame.columns:
            lucky_picks.remove(out_dir)
        else:
            generated = run_summary.get('generated_at_utc')
            config = lucky_picks.load_config()
            rule = lucky_picks.live_rule(generated, config, lucky_picks.master_version(frame))
            if lucky_picks.in_sets(rule, config):
                import lucky_sets
                import shortlist_window
                record = lucky_sets.advance(
                    frame, generated, config, decisions=decisions, predictions=predictions,
                    hours=run_summary.get('shortlist_lookahead_hours') or shortlist_window.DEFAULT_HOURS,
                    **lucky_sets.live_context())
                lucky_picks.write(frame, out_dir, generated, record)
            else:
                record = {'version': rule}
                if lucky_picks.in_sets(config.get('live'), config):  # keep a running set going past this run
                    import lucky_sets
                    record.update(lucky_sets.carry(lucky_sets.live_context().get('previous')))
                lucky_picks.write(frame, out_dir, generated)
            run_summary[lucky_picks.SUMMARY_KEY] = record
    except Exception as exc:  # display only: never break or alter the run
        warnings.warn(f'Lucky_Picks skipped ({type(exc).__name__}: {exc})')
        try:
            lucky_picks.remove(out_dir)
        except Exception:
            pass


def _refresh(decisions, out_dir, run_summary, predictions, POLICY):
    if run_summary.get('selection_policy_version') == POLICY:
        if configured_live() == LIVE_PREVIOUS:
            return previous_release(decisions, out_dir, run_summary, predictions)
        if configured_live() == LIVE_STRONG:
            return strong_release(decisions, out_dir, run_summary, predictions)
        if configured_live() == LIVE_NEW:
            frame = release(decisions, out_dir, run_summary, predictions)
            strong_shadow(decisions, out_dir, run_summary, predictions, frame)
            return frame
        for name in RELEASE_FILES:
            (Path(out_dir) / name).unlink(missing_ok=True)
        run_summary.pop(RELEASE_STATUS_KEY, None)
        frame = write(decisions, out_dir, run_summary, predictions)
        shadow(decisions, out_dir, frame, run_summary.get('generated_at_utc'), predictions)
        strong_shadow(decisions, out_dir, run_summary, predictions, None)
        return frame
    from master_selection import AUDIT_FILE
    (Path(out_dir) / AUDIT_FILE).unlink(missing_ok=True)
    (Path(out_dir) / FILE).unlink(missing_ok=True)
    for name in RELEASE_FILES:
        (Path(out_dir) / name).unlink(missing_ok=True)
    run_summary.pop('master_shortlist', None)
    run_summary.pop(OLD_SUMMARY_KEY, None)
    run_summary.pop(RELEASE_STATUS_KEY, None)
    shadow(None, out_dir)
    strong_shadow(None, out_dir, run_summary)
    return None


def is_previous_live(info: Optional[Mapping]) -> bool:
    """A run summary's master_shortlist section belongs to the previous master live alone (live "previous")."""
    return (info or {}).get('version') in (VERSION_PREVIOUS_LIVE, VERSION_RATIO_LIVE, VERSION_AH_LIVE)


def strong_shadow(decisions, out_dir, run_summary: Mapping, predictions=None, live=None) -> None:
    """The strong-team master (master_strong.py, rule master-strong-team-v1), in shadow: master_shortlist_strong.csv
    and its summary beside FILE, written after the live master from the same decision rows. `live` is the live
    master frame (for overlap columns only). It never changes FILE, the run summary or any decision; a failure only
    warns and removes its own files."""
    import warnings
    import master_strong
    try:
        if decisions is None:
            master_strong.remove_shadow(out_dir)
        else:
            master_strong.write_shadow(decisions, out_dir, predictions, live, run_summary.get('generated_at_utc'))
    except Exception as exc:  # shadow output must never break or alter the live run
        warnings.warn(f'Strong master shadow skipped ({type(exc).__name__}: {exc})')
        try:
            master_strong.remove_shadow(out_dir)
        except Exception:
            pass


def shadow(decisions, out_dir, live=None, generated_at_utc=None, predictions=None) -> None:
    """Live "old" only: the new master (Phase 4, fill rule), in shadow: master_shortlist_new.csv and its summary
    beside FILE, written after it from the same decision rows.

    It never changes FILE, the run summary or any decision, and a failure here only warns.
    """
    import warnings
    import master_reconciliation
    try:
        if decisions is None:
            master_reconciliation.remove_shadow(out_dir)
        else:
            master_reconciliation.write_shadow(decisions, out_dir, live, generated_at_utc, predictions)
    except Exception as exc:  # shadow output must never break or alter the live run
        warnings.warn(f'New master shadow skipped ({type(exc).__name__}: {exc})')
        try:
            master_reconciliation.remove_shadow(out_dir)
        except Exception:
            pass
