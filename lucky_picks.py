"""Lucky_Picks (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 3): display only, released directly.

Six picks drawn at random from a run's master shortlist only: 4 of its Asian handicap picks and 2 of its home win,
away win, 1X and X2 picks (master_reconciliation.ratio_group); if a group has too few, the other group fills its
places; a master with fewer than six picks gives them all. The master itself is unchanged and nothing reads Lucky_Picks
to decide anything.

The draw is seeded from the run's own identity: sha256 of the version, the run's generation clock (canonical UTC) and
the master's version, so a workbook rebuilt for the same run always shows the same six and a different run draws again.
Each pick's draw key is sha256(seed, its fixture and market) read as a number u in (0, 1); with weight w the key is
u ** (1 / w) (weighted sampling without replacement, Efraimidis-Spirakis). No random-number generator is involved,
so the draw is the same on every platform and Python.

Weights (Paul, 8 Dec 2026; docs/plan.md Phase 10 step 6 decision): runs generated from the config's weights.from_utc
are `lucky-picks-v2`: a master pick weighs 1 plus 1 for each approved Heads-up fact that favours it (xi_value and
referee, read from the pick's heads_up_for, the fact keys the Heads-up recorded for the pick), so 2 if either favours
it, 3 if both, otherwise 1. Earlier runs are `lucky-picks-v1`, equal weights, and replay exactly as they were drawn.
The seed keeps its `lucky-picks-v1` prefix for every run, so the seeding is unchanged.

Asian handicap only (Paul, 14 Dec 2026; docs/plan.md Decisions, "Asian-handicap-only pipeline"): a run whose master
is the Asian-handicap-only master (its master file's version is the config's asian_handicap_only.master_version) is
`lucky-picks-v3`: six of the master's Asian handicap picks (all of them if it has fewer), highest key first, with the
same seed and the same weights; no group places and no filling from another market. The group rules below are kept
for the earlier runs only (lucky-picks-v1 and v2), which the weekly review still grades.

Best picks with research agreement first (Paul, 15 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: research agreement
tiers"): `lucky-picks-v4`, on an Asian-handicap-only master. Every master pick gets a tier and a score, and exactly six are drawn (tiered_draw):
  "both agree"      from the cagey tier; research no-loss at least 0.70 on the same line and no more than 8 points
                    below the cagey no-loss; every research-list nomination in the match backs the same team
  "cagey-backed"    from the cagey tier otherwise, a missing research figure included
  "research fill"   the rest (nominated by the research list only)
The score is the market no-loss the master ranks by: the cagey tier's, else Pinnacle's margin-free. Research decides
the tier only, never the score. The tiers are used in that order: while a tier has more picks than the slots left, the
slots are drawn from its best (slots + 4) by score (six from the best ten of "both agree"), otherwise all of it is
taken. A pick's weight is its score times the Heads-up weight above, capped at 3 times the smallest weight of its draw
pool. A master with fewer than six picks is topped up the same way from the two lists' nominations in other matches
(the master file holds them all), one per match, odds in (1.20, 2.00], Asian handicap only. Fewer than six only when
fewer than six picks qualify. One pick per match throughout. Same seed and draw key as before. The run records the
rule in its run summary (`lucky_picks`), and every replay draws under the recorded rule (recorded()); a run that
records none replays under v1, v2 or v3 exactly as it was drawn.

The top-up meets the master's research-fill floor (Paul, 15 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: the top-up
meets the master's research-fill floor"): `lucky-picks-v5` is v4 except that an offer from outside the
master which only the research list nominated needs a market no-loss on that line (master_reconciliation.market_no_loss,
the figure the master's own floor reads) of at least the config's tiers.outside_floor.min_market_no_loss (0.75).
Cagey-tier offers are unaffected, so a run may hold fewer than six.

Plus lines first, then research agreement (Paul, 16 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: plus lines first"):
`lucky-picks-v6` is v5 with the tiers split by line group: "plus" (the backed team's Asian handicap line is +0.25 or
above) or "other" (AH 0 and minus lines). The draw groups are used in the config's tiers.line_order.draw_order: Tier 1
plus, Tier 2 plus, Tier 1 other, Tier 2 other, Tier 3 plus, Tier 3 other (Tier 1 "both agree", 2 "cagey-backed", 3
"research fill"), each taken whole or drawn from its best (slots + 4) by score exactly as a tier was: six from the best
ten while the first group with picks has six or more. The master's picks first, then the top-up in the same order; a
match outside the master keeps its offer in the earliest draw group. Scores, weights, the floor, one pick per match and
the seed are v5's.

One set per betting round (Paul, 17 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: one set per betting round"):
`lucky-picks-v7` (config `live` until 19 Dec 2026; rolling back to it from v8, or to v6 or an earlier rule) draws exactly as
v6 does, but with the seed of its Lucky set instead of the run's, and the set is locked from its first kickoff until its
last match has finished. lucky_sets.py holds the sets: when one starts, the seed, the lock, what changed and why.

Home picks preferred (Paul, 19 Dec 2026; docs/plan.md Decisions, "Home preference"): `lucky-picks-v8`, the live rule, is v7 (sets
included) with one change. Inside each draw group, a home-side pick goes ahead of an away-side pick whose score is at
most the config's tiers.home_preference.max_no_loss_behind (0.02) higher, both when a group's best (slots + 4) are
chosen for its draw and when a match outside the master keeps one offer (home_order). Any line, plus or minus. The draw
groups, their order, the draw inside a pool, the weights and the seed are v7's, so a home pick is never forced: a safer
away pick keeps its place and away picks fill whatever home picks leave. The master's own home preference
(master_shortlist_config.json home_preference) already chooses each master pick's side; this applies the same rule
to Lucky's own choices.

No price-drift check (Paul, 22 Dec 2026; docs/plan.md Decisions, "No price-drift skip, no fill below 0.75"):
`lucky-picks-v13`, the live rule, is v10 below without its price-drift check, and nothing else (tiers.no_drift_check):
a pick is never left out for its price move, which stays recorded (lucky_price_move_points). It has no part of v11 or
v12. The check's off switch is the config's live: "lucky-picks-v10" switches it back on.

Back to v10 (Paul, 21 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: back to v10"): `lucky-picks-v10` was the live
rule again on 21-22 Dec 2026. v11 and v12 below stay so their recorded sets replay; an open set is drawn again under
the live rule at the next run, a locked one keeps its rule until it finishes (lucky_sets.py).

Both agree, then research-confirmed (Paul, 20 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: both agree, then
research-confirmed"): `lucky-picks-v12`, live 20-21 Dec 2026, is v11 below with the "Research-backed" group split in two. The
master's both_agree picks are drawn first ("Research-backed", as under v9 and v10), then the other picks in v11's band
("Research-confirmed"), then the tier and line groups, with "Fill" last; the safe score still decides first
(tiers.research_tiered, RESEARCH_CONFIRMED, TIERED). Everything else is v11's. Switching live from v11 to v12 starts a
new set at the next run.

Research-confirmed picks first (Paul, 20 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: research-confirmed picks
first"): `lucky-picks-v11`, live 20 Dec 2026, is v10 below with one change. The "Research-backed" draw group holds the
picks whose research no-loss is above the cagey tier's on the same line by more than 0 and less than 4 points (the
config's tiers.research_confirmed; the master's gap_points) in place of the master's both_agree (research_backed). A
pick without gap_points is not in it. "Fill" still decides first and is drawn last, and the tier and line groups, the
draw inside each group, the weights, the home preference, the sets, the seed and the trebles are v10's. Switching live
from v10 to v11 starts a new set at the next run.

Odds cap (Paul, 20 Dec 2026; docs/plan.md Decisions, "Odds capped at 1.50"): `lucky-picks-v10`, live 20 Dec 2026, is v9
below with the odds window above 1.20 and at most 1.50 (tiers.odds_cap), which also holds the master's own picks
(under v4-v9 the window applied to the top-up only, as the master had the same one); a set's pick whose price leaves
it is replaced before the lock (lucky_sets.py). Everything else is v9's.

Safety changes (Paul, 19 Dec 2026; docs/plan.md Decisions, "Safety changes"): `lucky-picks-v9`, live 19-20 Dec 2026, is v8
(sets and home preference included) with four changes, all aimed at fewer lost bets, and the weighted random draw kept:
  nine picks       three trebles need nine (the config's tiers.safety.picks), from the run's master shortlist only
                   (tiers.safety.master_only: never topped up from the cagey tier or the research list, Paul, 19 Dec
                   2026); fewer when the master has fewer that qualify.
  three trebles    the set's picks are dealt into bets of three legs (tiers.safety.bet_legs) in a random order seeded
                   from the set (bets()): lucky_bet says which bet a pick is in, lucky_bet_legs how many legs that bet
                   has; with fewer than nine picks the last bet is a double or a single.
  price drift      a pick whose Pinnacle price drifted against it by at least tiers.safety.max_price_move_against
                   points (price_move: the master's new_master_price_move_points, else the Heads-up's
                   heads_up_price_move_points, both from the line history's opening price) is never drawn. A pick with
                   no recorded move is kept.
  safest first     every pick below tiers.safety.min_safe_score (the master's own step-1 bar) goes to "Fill", last,
                   whatever research says; of the rest, "Research-backed" first (the master's both_agree: research
                   within 5 points of the cagey tier with a positive research edge), then v8's groups.
Scores, the weights and their cap, one pick per match, the home preference, the sets and the seed are v8's, so the
draw inside each group stays random; with no top-up, v8's top-up floor has nothing to apply to.

Draw order (v1, v2): the group draws first (Asian handicap places, then the other group's, each by key), then any places
filled from the other group (by key). The run writes raw/lucky_picks.csv (the master's columns plus the draw columns)
and raw/lucky_picks_summary.json; both are frozen in the run bundle, and the reports check draws again from the run's
master file and requires the same six.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional, Tuple

import pandas as pd

CONFIG = Path(__file__).with_name('lucky_picks_config.json')
VERSION = 'lucky-picks-v1'  # the equal-weights rule; also the seed's prefix for every run
FILE, SUMMARY_FILE = 'lucky_picks.csv', 'lucky_picks_summary.json'
DRAW_COLUMNS = ['lucky_draw_order', 'lucky_group', 'lucky_place', 'lucky_filled_from_other_group', 'lucky_draw_key',
                'lucky_seed', 'lucky_version']
GROUPS = ('asian_handicap', 'other')
SUMMARY_KEY = 'lucky_picks'  # the run summary's record of the rule the run drew under (since lucky-picks-v4)
BOTH_AGREE, CAGEY_BACKED, RESEARCH_FILL = TIERS = ('both agree', 'cagey-backed', 'research fill')
MASTER, OUTSIDE = 'master', 'outside the master'
TIER_COLUMNS = ['lucky_tier', 'lucky_score', 'lucky_weight', 'lucky_from']  # after DRAW_COLUMNS, since v4
PLUS, OTHER = LINE_GROUPS = ('plus', 'other')  # the backed team's line: +0.25 and above, or AH 0 and minus lines
LINE_COLUMNS = ['lucky_line_group', 'lucky_draw_group']  # after TIER_COLUMNS, since v6
ORDER = 'draw_order'  # in the tiers of a lucky-picks-v6 or v7 rule only (tiered_config)
FLOOR = 'min_outside_market_no_loss'  # in the tiers of a lucky-picks-v5, v6 or v7 rule only (tiered_config)
SET = 'set'  # in the tiers of a lucky-picks-v7 or v8 rule only (tiered_config): its lucky_sets.py settings
HOME = 'home_margin'  # in the tiers of a lucky-picks-v8 or v9 rule only (tiered_config): tiers.home_preference's margin
SAFETY = 'safety_rule'  # in the tiers of a lucky-picks-v9 rule only (tiered_config): tiers.safety's settings
DRIFT = 'max_price_move_against'  # in SAFETY: the price-drift check's limit in points; None under lucky-picks-v13
RESEARCH_BACKED, FILL = 'Research-backed', 'Fill'  # lucky-picks-v9's draw groups beside the tier and line groups
SAFETY_COLUMNS = ['lucky_price_move_points', 'lucky_bet', 'lucky_bet_legs']  # after LINE_COLUMNS, since v9
CAP = 'odds_capped'  # in the tiers of a lucky-picks-v10 or v11 rule only (tiered_config): the window holds the master's picks too
CONFIRMED = 'research_confirmed_band'  # in the tiers of a lucky-picks-v11 or v12 rule (tiered_config): (low, high) points
TIERED = 'research_tiered'  # in the tiers of a lucky-picks-v12 rule only (tiered_config): both_agree first, then the band
RESEARCH_CONFIRMED = 'Research-confirmed'  # lucky-picks-v12's draw group after "Research-backed"
TOLERANCE = 1e-9


def load_config(path: Optional[Path] = None) -> dict:
    config = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if config.get('version') != VERSION:
        raise ValueError('Unknown Lucky_Picks version')
    counts = {g: int(config['picks'][g]) for g in GROUPS}
    if any(n < 0 for n in counts.values()):
        raise ValueError('Lucky_Picks counts must not be negative')
    weights = config.get('weights') or {}
    if weights.get('facts_for'):
        import master_heads_up as hu
        unknown = sorted(set(weights['facts_for']) - set(hu.ORDER))
        if unknown:
            raise ValueError(f'Unknown Heads-up facts for Lucky_Picks weights: {unknown}')
        if float(weights['per_fact']) <= 0:
            raise ValueError('Lucky_Picks weights must be positive')
        if not weights.get('version') or weights['version'] == VERSION:
            raise ValueError('Weighted Lucky_Picks need their own version')
        canonical_clock(weights['from_utc'])  # must be a clock
    ah_only = config.get('asian_handicap_only')
    if ah_only is not None:
        if ah_only.get('version') in (VERSION, weights.get('version')) or not ah_only.get('master_version'):
            raise ValueError('The Asian-handicap-only Lucky_Picks need their own version and master version')
        if int(ah_only['picks']) < 0:
            raise ValueError('Lucky_Picks counts must not be negative')
    tiers = config.get('tiers')
    if tiers is not None:
        earlier = (VERSION, weights.get('version'), (ah_only or {}).get('version'))
        if not tiers.get('version') or tiers['version'] in earlier:
            raise ValueError('The tiered Lucky_Picks need their own version')
        if int(tiers['picks']) < 0 or int(tiers['extra_pool_picks']) < 0:
            raise ValueError('Lucky_Picks counts must not be negative')
        if float(tiers['max_weight_ratio']) < 1:
            raise ValueError('Lucky_Picks weight cap must be at least 1')
        floor = tiers.get('outside_floor')
        if floor is not None:
            if not floor.get('version') or floor['version'] in (*earlier, tiers['version']):
                raise ValueError('The Lucky_Picks with a top-up floor need their own version')
            if not 0 < float(floor['min_market_no_loss']) < 1:
                raise ValueError('The Lucky_Picks top-up floor must be a probability')
        order = tiers.get('line_order')
        if order is not None:
            taken = (*earlier, tiers['version'], (floor or {}).get('version'))
            if not order.get('version') or order['version'] in taken:
                raise ValueError('The Lucky_Picks with line groups need their own version')
            if sorted(order[ORDER]) != sorted(draw_group(t, g) for t in TIERS for g in LINE_GROUPS):
                raise ValueError('The Lucky_Picks draw order must name every tier and line group once')
        sets = tiers.get('lucky_set')
        if sets is not None:
            if order is None or not sets.get('version') or sets['version'] in (*taken, order['version']):
                raise ValueError('The Lucky_Picks sets need their own version beside the line groups')
            if float(sets['match_minutes']) < 90 or float(sets['lock_minutes_before_kickoff']) < 0 or float(
                    sets['postponed_after_hours']) <= 0:
                raise ValueError('The Lucky_Picks set times must be a full match, a lock and a postponement limit')
        home = tiers.get('home_preference')
        if home is not None:
            if sets is None or not home.get('version') or home['version'] in (*taken, order['version'],
                                                                             sets['version']):
                raise ValueError('The Lucky_Picks home preference needs its own version beside the sets')
            margin = home.get('max_no_loss_behind')
            if isinstance(margin, bool) or not isinstance(margin, (int, float)) or not 0 <= float(margin) < 1:
                raise ValueError('The Lucky_Picks home preference must be a no-loss margin from 0 to below 1')
        safety = tiers.get('safety')
        if safety is not None:
            if home is None or not safety.get('version') or safety['version'] in (
                    *taken, order['version'], sets['version'], home['version']):
                raise ValueError('The Lucky_Picks safety changes need their own version beside the home preference')
            if int(safety['picks']) < 1 or int(safety['bet_legs']) < 1:
                raise ValueError('The Lucky_Picks safety changes need at least one pick and one leg per bet')
            if not 0 < float(safety['max_price_move_against']) < 100 or not 0 < float(safety['min_safe_score']) < 1:
                raise ValueError('The Lucky_Picks price-drift limit must be in points and the safe score a probability')
            if not isinstance(safety.get('master_only'), bool):
                raise ValueError('The Lucky_Picks safety changes must say whether picks come from the master only')
            groups = [RESEARCH_BACKED, *(draw_group(t, g) for t in TIERS for g in LINE_GROUPS), FILL]
            if sorted(safety[ORDER]) != sorted(groups):
                raise ValueError('The Lucky_Picks safety draw order must name every draw group once')
        cap = tiers.get('odds_cap')
        if cap is not None:
            if safety is None or not cap.get('version') or cap['version'] in (
                    *taken, order['version'], sets['version'], home['version'], safety['version']):
                raise ValueError('The Lucky_Picks odds cap needs its own version beside the safety changes')
            low, high = cap.get('min_odds_exclusive'), cap.get('max_odds_inclusive')
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in (low, high)) or not 1 <= low < high:
                raise ValueError('The Lucky_Picks odds cap must be odds with min_odds_exclusive below max_odds_inclusive')
        confirmed = tiers.get('research_confirmed')
        if confirmed is not None:
            if cap is None or not confirmed.get('version') or confirmed['version'] in (
                    *taken, order['version'], sets['version'], home['version'], safety['version'], cap['version']):
                raise ValueError('The Lucky_Picks research-confirmed group needs its own version beside the odds cap')
            low = confirmed.get('min_points_above_cagey_exclusive')
            high = confirmed.get('max_points_above_cagey_exclusive')
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in (low, high)) or not low < high:
                raise ValueError('The Lucky_Picks research-confirmed group must be a band of points, low below high')
        tiered = tiers.get('research_tiered')
        if tiered is not None:
            if confirmed is None or not tiered.get('version') or tiered['version'] in (
                    *taken, order['version'], sets['version'], home['version'], safety['version'], cap['version'],
                    confirmed['version']):
                raise ValueError('The Lucky_Picks both-agree-first rule needs its own version beside the confirmed group')
        undrifted = tiers.get('no_drift_check')
        if undrifted is not None:
            if cap is None or not undrifted.get('version') or undrifted['version'] in (
                    *taken, *(part['version'] for part in (order, sets, home, safety, cap, confirmed, tiered) if part)):
                raise ValueError('The Lucky_Picks without a price-drift check need their own version beside the odds cap')
    if config.get('live') not in (None, (ah_only or {}).get('version'), *tiered_versions(config)):
        raise ValueError('Unknown live Lucky_Picks rule')
    return config


def ah_only(master_version_: Optional[str], config: Mapping) -> bool:
    """Whether a run's draw is the Asian-handicap-only rule: its master is the Asian-handicap-only master."""
    rule = config.get('asian_handicap_only') or {}
    return master_version_ is not None and master_version_ == rule.get('master_version')


def weighted(generated_at_utc, config: Mapping) -> bool:
    """Whether a run's draw uses the approved weights: runs generated from weights.from_utc (earlier runs: equal)."""
    weights = config.get('weights') or {}
    if not weights.get('facts_for') or generated_at_utc is None:
        return False
    return pd.Timestamp(canonical_clock(generated_at_utc)) >= pd.Timestamp(canonical_clock(weights['from_utc']))


def run_version(generated_at_utc, config: Mapping, master_version_: Optional[str] = None) -> str:
    """The rule a run's draw follows: Asian handicap only for an Asian-handicap-only master, else the weighted version
    from weights.from_utc, else lucky-picks-v1."""
    if ah_only(master_version_, config):
        return config['asian_handicap_only']['version']
    return config['weights']['version'] if weighted(generated_at_utc, config) else VERSION


def live_rule(generated_at_utc, config: Mapping, master_version_: Optional[str]) -> str:
    """The rule a new run draws under: the config's `live` on an Asian-handicap-only master (or on one with no rows,
    which records no version and has nothing to draw), else the earlier rules."""
    if config.get('live') and (master_version_ is None or ah_only(master_version_, config)):
        return config['live']
    return run_version(generated_at_utc, config, master_version_)


def tiered_versions(config: Mapping) -> List[str]:
    """The tiered rules the config holds, oldest first: lucky-picks-v4 to v13."""
    tiers = config.get('tiers') or {}
    parts = (tiers, tiers.get('outside_floor') or {}, tiers.get('line_order') or {},
             tiers.get('lucky_set') or {}, tiers.get('home_preference') or {}, tiers.get('safety') or {},
             tiers.get('odds_cap') or {}, tiers.get('research_confirmed') or {}, tiers.get('research_tiered') or {},
             tiers.get('no_drift_check') or {})
    return [part['version'] for part in parts if part.get('version')]


def tiered_config(config: Mapping, rule: Optional[str]) -> Optional[dict]:
    """The config a tiered rule draws under: `tiers` as they stand for lucky-picks-v4, with the version and floor of
    tiers.outside_floor for lucky-picks-v5, and the version, status and draw order of tiers.line_order beside that
    floor for lucky-picks-v6; lucky-picks-v7 is v6 with the settings of tiers.lucky_set (SET); lucky-picks-v8 is v7
    with tiers.home_preference's margin (HOME); lucky-picks-v9 is v8 with tiers.safety's picks, draw order and
    settings (SAFETY); lucky-picks-v10 is v9 with tiers.odds_cap's window, which then holds the master's picks too
    (CAP); lucky-picks-v11 is v10 with tiers.research_confirmed's band for the "Research-backed" group (CONFIRMED);
    lucky-picks-v12 is v11 with both_agree back in "Research-backed" and the rest of the band in "Research-confirmed"
    after it (TIERED, with that group in the draw order); lucky-picks-v13 is v10 without the price-drift check (DRIFT
    None in SAFETY; nothing of v11 or v12); None for any other rule."""
    tiers = config.get('tiers') or {}
    floor, order = tiers.get('outside_floor') or {}, tiers.get('line_order') or {}
    sets, home = tiers.get('lucky_set') or {}, tiers.get('home_preference') or {}
    safety, cap = tiers.get('safety') or {}, tiers.get('odds_cap') or {}
    confirmed, tiered = tiers.get('research_confirmed') or {}, tiers.get('research_tiered') or {}
    undrifted = tiers.get('no_drift_check') or {}
    if rule is None or rule not in tiered_versions(config):
        return None
    plain = {k: v for k, v in tiers.items()
             if k not in ('outside_floor', 'line_order', 'lucky_set', 'home_preference', 'safety', 'odds_cap',
                          'research_confirmed', 'research_tiered', 'no_drift_check', FLOOR, ORDER, SET, HOME,
                          SAFETY, CAP, CONFIRMED, TIERED)}
    later = (sets.get('version'), home.get('version'), safety.get('version'), cap.get('version'),
             confirmed.get('version'), tiered.get('version'), undrifted.get('version'))
    if rule in (floor.get('version'), order.get('version'), *later) and floor:
        plain.update({'version': rule, FLOOR: float(floor['min_market_no_loss'])})
    if rule in (order.get('version'), *later) and order:
        plain.update({'version': rule, 'status': order['status'], ORDER: list(order[ORDER])})
    if rule in later and sets:
        plain.update({'status': sets['status'], SET: {k: sets[k] for k in (
            'lock_minutes_before_kickoff', 'match_minutes', 'postponed_after_hours')}})
    if rule in later[1:] and home:  # v8 and every rule after it
        plain.update({'status': home['status'], HOME: float(home['max_no_loss_behind'])})
    if rule in later[2:] and safety:
        plain.update({'status': safety['status'], 'picks': int(safety['picks']), ORDER: list(safety[ORDER]),
                      SAFETY: {k: safety[k] for k in ('bet_legs', 'max_price_move_against', 'min_safe_score',
                                                      'master_only')}})
    if rule in later[3:] and cap:
        plain.update({'status': cap['status'], 'min_odds_exclusive': float(cap['min_odds_exclusive']),
                      'max_odds_inclusive': float(cap['max_odds_inclusive']), CAP: True})
    if rule in (confirmed.get('version'), tiered.get('version')) and confirmed:
        plain.update({'status': confirmed['status'], CONFIRMED: (float(confirmed['min_points_above_cagey_exclusive']),
                                                                 float(confirmed['max_points_above_cagey_exclusive']))})
    if rule == tiered.get('version'):
        order_ = list(plain[ORDER])
        order_.insert(order_.index(RESEARCH_BACKED) + 1, RESEARCH_CONFIRMED)
        plain.update({'status': tiered['status'], TIERED: True, ORDER: order_})
    if rule == undrifted.get('version'):
        plain.update({'status': undrifted['status'], SAFETY: {**plain[SAFETY], DRIFT: None}})
    return {**config, 'tiers': plain}


def in_sets(rule: Optional[str], config: Mapping) -> bool:
    """Whether a rule draws one set per betting round (lucky-picks-v7 to v13, lucky_sets.py)."""
    tiers = config.get('tiers') or {}
    version = (tiers.get('lucky_set') or {}).get('version')
    if version is None or rule is None:
        return False
    return rule in (version, (tiers.get('home_preference') or {}).get('version'),
                    (tiers.get('safety') or {}).get('version'), (tiers.get('odds_cap') or {}).get('version'),
                    (tiers.get('research_confirmed') or {}).get('version'),
                    (tiers.get('research_tiered') or {}).get('version'),
                    (tiers.get('no_drift_check') or {}).get('version'))


def recorded(run_summary: Optional[Mapping]) -> Optional[str]:
    """The rule a run recorded in its run summary; None for runs before lucky-picks-v4 (drawn under v1, v2 or v3)."""
    return ((run_summary or {}).get(SUMMARY_KEY) or {}).get('version')


def canonical_clock(value) -> str:
    """The run's generation clock as one canonical UTC string (the run summary writes +00:00, snapshot metadata Z)."""
    stamp = pd.Timestamp(value)
    stamp = stamp.tz_localize('UTC') if stamp.tzinfo is None else stamp.tz_convert('UTC')
    return stamp.strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def seed(generated_at_utc, master_version: str) -> str:
    """The run's seed: sha256 of lucky-picks-v1, the canonical generation clock and the master version (the prefix
    stays lucky-picks-v1 under the weighted rule too)."""
    text = '|'.join((VERSION, canonical_clock(generated_at_utc), str(master_version)))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _identity(row: Mapping) -> str:
    kickoff = row.get('kickoff_utc')
    kickoff = canonical_clock(kickoff) if kickoff is not None and str(kickoff).strip() else ''
    return '|'.join((kickoff, *(str(row.get(k) or '') for k in ('league', 'home_team', 'away_team', 'market'))))


def facts_for(row: Mapping, config: Mapping) -> List[str]:
    """The approved Heads-up facts that favour the pick (in the config's order), from its recorded heads_up_for."""
    value = row.get('heads_up_for')
    recorded = set() if value is None or (isinstance(value, float) and value != value) else {
        part.strip() for part in str(value).split(';')}
    return [fact for fact in (config.get('weights') or {}).get('facts_for') or [] if fact in recorded]


def weight(row: Mapping, config: Mapping) -> float:
    """A weighted run's pick weight: 1 plus per_fact for each approved fact that favours it (2 for one, 3 for both)."""
    weights = config.get('weights') or {}
    return 1.0 + float(weights.get('per_fact') or 0) * len(facts_for(row, config))


def draw_key(run_seed: str, row: Mapping, w: float = 1.0, identity: Callable[[Mapping], str] = _identity) -> float:
    digest = hashlib.sha256(f'{run_seed}|{identity(row)}'.encode('utf-8')).hexdigest()
    u = (int(digest[:15], 16) + 0.5) / 16 ** 15  # in (0, 1)
    return u ** (1.0 / w)


def master_picks(master: Optional[pd.DataFrame]) -> List[dict]:
    """The master's ranked picks (SHORTLISTED rows of a new-schema master file), in rank order."""
    if master is None or master.empty or 'new_master_decision' not in master.columns:
        return []
    picks = master.loc[master.new_master_decision.eq('SHORTLISTED')].copy()
    picks['_rank'] = pd.to_numeric(picks.new_master_rank, errors='coerce')
    picks = picks.sort_values('_rank', kind='stable').drop(columns='_rank')
    return picks.astype(object).where(picks.notna(), None).to_dict('records')


def master_version(master: Optional[pd.DataFrame]) -> Optional[str]:
    if master is None or 'new_master_version' not in getattr(master, 'columns', []):
        return None
    versions = master.new_master_version.dropna().astype(str).unique()
    return versions[0] if len(versions) == 1 else None


# --- lucky-picks-v4: research agreement tiers (Paul, 15 Dec 2026) ---------------------------------------------------

def _number(value) -> Optional[float]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _yes(value) -> bool:
    return value is True or str(value) == 'True'


def _match(row: Mapping) -> str:
    return _identity({**row, 'market': None})


def backed_side(row: Mapping) -> Optional[str]:
    """The team an Asian handicap pick backs ('home' or 'away'), read from its market."""
    from asian_handicap import parse_label
    found = parse_label(row.get('market'))
    return found[0] if found else None


def line_group(row: Mapping) -> Optional[str]:
    """"plus" when the backed team's Asian handicap line is +0.25 or above, "other" for AH 0 and minus lines."""
    from asian_handicap import parse_label
    found = parse_label(row.get('market'))
    return None if found is None else PLUS if found[1] > 0 else OTHER


def draw_group(tier_: str, line_group_: str) -> str:
    """"Tier 2 plus": the tier's number (its place in TIERS) and the line group."""
    return f'Tier {TIERS.index(tier_) + 1} {line_group_}'


def research_backed(row: Mapping, rule: Optional[Mapping] = None) -> bool:
    """A research-backed pick (lucky-picks-v9 and v10): the master's both_agree, research within 5 points of the cagey
    tier on the same line with a positive research edge. lucky-picks-v11 (Paul, 20 Dec 2026): research-confirmed
    instead, the pick's research no-loss above the cagey tier's by more than the band's low and less than its high
    points (the master's gap_points; CONFIRMED); a pick without gap_points is not."""
    band = (rule or {}).get(CONFIRMED)
    if band is None or (rule or {}).get(TIERED):  # lucky-picks-v12: both_agree again; the band is RESEARCH_CONFIRMED
        return _yes(row.get('both_agree'))
    return in_band(row, band)


def in_band(row: Mapping, band) -> bool:
    """The pick's research no-loss is above the cagey tier's by more than band[0] and less than band[1] points (the
    master's gap_points); a pick without gap_points is not."""
    gap = _number(row.get('gap_points'))
    return gap is not None and float(band[0]) + TOLERANCE < gap < float(band[1]) - TOLERANCE


def price_move(row: Mapping) -> Optional[float]:
    """The points the pick's Pinnacle price moved since its earliest recorded price (negative: against it): the
    master's new_master_price_move_points (every nominated offer, since the price-drift skip), else the Heads-up's
    heads_up_price_move_points (ranked master picks); None when neither is recorded."""
    for column in ('new_master_price_move_points', 'heads_up_price_move_points'):
        value = _number(row.get(column))
        if value is not None:
            return value
    return None


def drifted(row: Mapping, rule: Mapping) -> bool:
    """Whether lucky-picks-v9 to v12 skip the pick: its price drifted against it by at least max_price_move_against
    points. Never under lucky-picks-v13, which has no price-drift check (DRIFT None)."""
    limit, move = (rule.get(SAFETY) or {}).get(DRIFT), price_move(row)
    return limit is not None and move is not None and move <= -float(limit) + TOLERANCE


def safety_group(row: Mapping, rule: Mapping) -> str:
    """lucky-picks-v9's draw group: "Fill" for a pick below min_safe_score, whatever research says; otherwise
    "Research-backed" for a research-backed pick, else its v8 group. The floor comes first, so research agreement never
    lifts a pick below it ahead of a safe one."""
    if row['lucky_score'] is not None and row['lucky_score'] + TOLERANCE < float(rule[SAFETY]['min_safe_score']):
        return FILL
    if research_backed(row, rule):
        return RESEARCH_BACKED
    if rule.get(TIERED) and in_band(row, rule[CONFIRMED]):  # lucky-picks-v12: the rest of the band, second
        return RESEARCH_CONFIRMED
    return draw_group(row['lucky_tier'], row['lucky_line_group'])


def bet_key(run_seed: str, row: Mapping, identity: Callable[[Mapping], str] = _identity) -> str:
    """The pick's place in the random order the set's picks are dealt into bets (lucky-picks-v9)."""
    return hashlib.sha256(f'{run_seed}|bet|{identity(row)}'.encode('utf-8')).hexdigest()


def bets(rows: List[dict], run_seed: str, legs: int, identity: Callable[[Mapping], str] = _identity) -> List[dict]:
    """The picks with lucky_bet (1, 2, 3, ...) and lucky_bet_legs: dealt `legs` to a bet in the random order of
    bet_key, so nine picks make three trebles and a short set ends with a double or a single. The bets follow the
    picks: the same picks under the same seed always make the same bets."""
    order = sorted(range(len(rows)), key=lambda i: (bet_key(run_seed, rows[i], identity), identity(rows[i])))
    number = {i: position // legs + 1 for position, i in enumerate(order)}
    size = {n: sum(1 for m in number.values() if m == n) for n in set(number.values())}
    return [{**row, 'lucky_bet': number[i], 'lucky_bet_legs': size[number[i]]} for i, row in enumerate(rows)]


def _order_key(rule: Mapping) -> Tuple[str, Tuple[str, ...]]:
    """(the field a rule draws in turn by, its values in order): tiers, or draw groups since lucky-picks-v6."""
    return ('lucky_draw_group', tuple(rule[ORDER])) if rule.get(ORDER) else ('lucky_tier', TIERS)


def home_order(rule: Mapping, identity: Callable[[Mapping], str] = _identity) -> Callable[[Mapping], tuple]:
    """Best first by score; under lucky-picks-v8 (HOME in the rule) a home-side pick ranks as if its score were the
    margin higher, against away-side picks only (two home picks, or two away picks, still compare by their own scores),
    and goes first at an exact tie, so "within the margin" includes it."""
    margin = rule.get(HOME)
    if margin is None:
        return lambda r: (-r['lucky_score'], identity(r))

    def key(row: Mapping) -> tuple:
        home = backed_side(row) == 'home'
        return (-round(row['lucky_score'] + (float(margin) if home else 0.), 9), 0 if home else 1, identity(row))
    return key


def score(row: Mapping) -> Optional[float]:
    """The pick's market no-loss: the cagey tier's on its line, else the figure the master ranks by (Pinnacle's
    margin-free where the cagey tier has no view). Never a research figure. Rounded to 9 decimals, so a draw repeated
    from the written file is the same."""
    import master_reconciliation as mr
    value = _number(row.get('cagey_no_loss_probability'))
    value = mr.market_no_loss(row) if value is None else value
    return round(value, 9) if value is not None and value > 0 else None


def tier(row: Mapping, research_sides: Mapping, rule: Mapping) -> str:
    """The pick's tier. `research_sides`: match -> the teams the research list nominated there."""
    if not _yes(row.get('in_cagey_tier')):
        return RESEARCH_FILL
    research = _number(row.get('research_no_loss_probability'))
    cagey = _number(row.get('cagey_no_loss_probability'))
    agree = (research is not None and cagey is not None
             and research + TOLERANCE >= float(rule['min_research_no_loss'])
             and 100 * (cagey - research) <= float(rule['max_points_below_cagey']) + TOLERANCE
             and not research_sides.get(_match(row), set()) - {backed_side(row)})
    return BOTH_AGREE if agree else CAGEY_BACKED


def capped_weights(pool: List[dict], config: Mapping) -> List[float]:
    """Score times the Heads-up weight, none more than max_weight_ratio times the pool's smallest."""
    raw = [row['lucky_score'] * weight(row, config) for row in pool]
    top = float(config['tiers']['max_weight_ratio']) * min(raw, default=0.0)
    return [round(min(w, top), 9) for w in raw]


def _tier_stage(rows: List[dict], slots: int, run_seed: str, config: Mapping,
                identity: Callable[[Mapping], str] = _identity) -> List[dict]:
    """Up to `slots` of `rows`: each tier (each draw group, v6) in turn, all of it when it fits, else a weighted draw
    from its best."""
    chosen: List[dict] = []
    field, names = _order_key(config['tiers'])
    for name in names:
        need = slots - len(chosen)
        if need <= 0:
            break
        pool = sorted((r for r in rows if r[field] == name), key=home_order(config['tiers'], identity))
        if len(pool) > need:
            pool = pool[:need + int(config['tiers']['extra_pool_picks'])]
        pool = [{**r, 'lucky_weight': w} for r, w in zip(pool, capped_weights(pool, config))]
        pool = [{**r, 'lucky_draw_key': draw_key(run_seed, r, r['lucky_weight'], identity)} for r in pool]
        chosen += sorted(pool, key=lambda r: (-r['lucky_draw_key'], identity(r)))[:need]
    return chosen


def candidates(master: Optional[pd.DataFrame], config: Mapping) -> Tuple[List[dict], List[dict]]:
    """(the master's picks, the picks outside it), each with its tier and score, one per match. Outside: offers either
    list nominated in a match the master has no pick in, Asian handicap, Pinnacle, odds in the window, with a market
    no-loss (without one a pick has no score); since lucky-picks-v5 one only the research list nominated needs a market
    no-loss at the master's research-fill floor; lucky-picks-v6 adds each pick's line and draw group; lucky-picks-v9
    leaves out picks whose price drifted against them (drifted) and puts research-backed picks first and picks below
    the safe score last (safety_group). `config`: the rule's own (tiered_config)."""
    import master_reconciliation as mr
    rule = config['tiers']
    if master is None or master.empty or 'new_master_decision' not in master.columns:
        return [], []
    rows = master.astype(object).where(master.notna(), None).to_dict('records')
    research_sides: Dict[str, set] = {}
    for row in rows:
        if _yes(row.get('in_value_shortlist')):
            research_sides.setdefault(_match(row), set()).add(backed_side(row))

    field, names = _order_key(rule)

    def marked(row: dict) -> dict:
        row = {**row, 'lucky_tier': tier(row, research_sides, rule), 'lucky_score': score(row)}
        if rule.get(ORDER):
            row['lucky_line_group'] = line_group(row)
            row['lucky_draw_group'] = draw_group(row['lucky_tier'], row['lucky_line_group'])
        if rule.get(SAFETY):
            row['lucky_draw_group'] = safety_group(row, rule)
            row['lucky_price_move_points'] = price_move(row)
        return row

    def best(offers: List[dict]) -> List[dict]:
        kept: Dict[str, dict] = {}
        offers = [marked(r) for r in offers if backed_side(r) is not None and not drifted(r, rule)]
        within = home_order(rule)
        order = lambda r: (names.index(r[field]), *within(r))
        for row in sorted((r for r in offers if r['lucky_score'] is not None), key=order):
            kept.setdefault(_match(row), row)
        return list(kept.values())

    def meets_floor(row: Mapping) -> bool:
        if rule.get(FLOOR) is None or not mr.research_only(row):
            return True
        value = mr.market_no_loss(row)
        return value is not None and value + TOLERANCE >= rule[FLOOR]

    def in_window(row: Mapping) -> bool:
        odds = _number(row.get('offered_decimal_odds'))
        return odds is not None and float(rule['min_odds_exclusive']) < odds <= float(rule['max_odds_inclusive'])

    def qualifies(row: Mapping) -> bool:
        return ((_yes(row.get('in_cagey_tier')) or _yes(row.get('in_value_shortlist')))
                and row.get('bookmaker') in (None, rule['bookmaker']) and in_window(row) and meets_floor(row))

    # lucky-picks-v10 (odds cap, 20 Dec 2026): the master's own picks must be inside the window too
    inside = best([r for r in master_picks(master) if not rule.get(CAP) or in_window(r)])
    if (rule.get(SAFETY) or {}).get('master_only'):  # lucky-picks-v9: the master's picks only, never a top-up
        return inside, []
    taken = {_match(r) for r in master_picks(master)}
    outside = best([r for r in rows if r.get('new_master_decision') != 'SHORTLISTED' and _match(r) not in taken
                    and qualifies(r)])
    return inside, outside


def tiered_draw(master: Optional[pd.DataFrame], run_seed: str, config: Mapping,
                identity: Callable[[Mapping], str] = _identity) -> List[dict]:
    """A tiered rule's picks in draw order: the master's, then (master under six picks) those outside it. `identity`:
    the offer's name in its draw key (a Lucky set keeps one per match however a run spells the teams)."""
    inside, outside = candidates(master, config)
    slots = int(config['tiers']['picks'])
    chosen = [{**r, 'lucky_from': MASTER} for r in _tier_stage(inside, slots, run_seed, config, identity)]
    chosen += [{**r, 'lucky_from': OUTSIDE}
               for r in _tier_stage(outside, slots - len(chosen), run_seed, config, identity)]
    if config['tiers'].get(SAFETY):  # lucky-picks-v9: the picks dealt into trebles
        chosen = bets(chosen, run_seed, int(config['tiers'][SAFETY]['bet_legs']), identity)
    return [{**row, 'lucky_draw_order': order, 'lucky_group': GROUPS[0], 'lucky_place': GROUPS[0],
             'lucky_filled_from_other_group': False, 'lucky_seed': run_seed,
             'lucky_version': config['tiers']['version']}
            for order, row in enumerate(chosen, start=1)]


def draw(master: Optional[pd.DataFrame], generated_at_utc, config: Optional[Mapping] = None,
         version: Optional[str] = None, rule: Optional[str] = None, run_seed: Optional[str] = None,
         identity: Callable[[Mapping], str] = _identity) -> pd.DataFrame:
    """The run's Lucky_Picks: the drawn master rows (every master column) with DRAW_COLUMNS, in draw order.

    `rule`: the rule the run draws under (live_rule) or recorded (recorded()); the tiered rules (since v4) add
    TIER_COLUMNS, and v6 and v7 LINE_COLUMNS. `run_seed`, `identity`: a Lucky set's (lucky_sets.py), only for
    lucky-picks-v7; without a seed the run starts its own set. None: a run that recorded none, drawn under v1, v2 or
    v3 as its clock and master
    say."""
    import master_reconciliation as mr
    config = config or load_config()
    tiered = tiered_config(config, rule)
    if tiered is not None:
        columns = [*(list(master.columns) if master is not None else []), *DRAW_COLUMNS, *TIER_COLUMNS,
                   *(LINE_COLUMNS if tiered['tiers'].get(ORDER) else []),
                   *(SAFETY_COLUMNS if tiered['tiers'].get(SAFETY) else [])]
        version = version or master_version(master)
        if generated_at_utc is None or version is None:
            return pd.DataFrame(columns=columns)
        if run_seed is None:
            import lucky_sets
            run_seed = (lucky_sets.seed(generated_at_utc, version) if in_sets(rule, config)
                        else seed(generated_at_utc, version))
        return pd.DataFrame(tiered_draw(master, run_seed, tiered, identity), columns=columns)
    known = version or master_version(master)
    if rule is not None and known is not None and rule != run_version(generated_at_utc, config, known):
        raise ValueError(f'Lucky_Picks rule {rule} does not match the run')
    picks = master_picks(master)
    columns = [*(list(master.columns) if master is not None else []), *DRAW_COLUMNS]
    version = version or master_version(master)
    if not picks or generated_at_utc is None or version is None:
        return pd.DataFrame(columns=columns)
    run_seed = seed(generated_at_utc, version)
    rule = run_version(generated_at_utc, config, version)
    weigh = weighted(generated_at_utc, config)
    if ah_only(version, config):  # lucky-picks-v3: six of the master's Asian handicap picks, nothing else
        keyed = sorted(((-draw_key(run_seed, row, weight(row, config) if weigh else 1.0), _identity(row), row)
                        for row in picks if mr.asian_handicap(row)), key=lambda item: (item[0], item[1]))
        out = [{**row, 'lucky_draw_order': order, 'lucky_group': GROUPS[0], 'lucky_place': GROUPS[0],
                'lucky_filled_from_other_group': False, 'lucky_draw_key': -key, 'lucky_seed': run_seed,
                'lucky_version': rule}
               for order, (key, _, row) in enumerate(keyed[:int(config['asian_handicap_only']['picks'])], start=1)]
        return pd.DataFrame(out, columns=columns)
    counts = {g: int(config['picks'][g]) for g in GROUPS}
    by_group: Dict[str, List[tuple]] = {g: [] for g in GROUPS}
    for row in picks:
        group = mr.ratio_group(row)
        if group is None:
            continue  # never happens live: the master's markets are all in one of the two groups
        by_group[group].append((-draw_key(run_seed, row, weight(row, config) if weigh else 1.0), _identity(row), row))
    for group in GROUPS:
        by_group[group].sort(key=lambda item: (item[0], item[1]))
    chosen = []
    for group in GROUPS:
        for key, _, row in by_group[group][:counts[group]]:
            chosen.append((row, group, group, False, -key))
    for group in GROUPS:  # places a short group leaves, filled from the other group's remaining picks
        other = GROUPS[1 - GROUPS.index(group)]
        short = counts[group] - min(counts[group], len(by_group[group]))
        for key, _, row in by_group[other][counts[other]:counts[other] + short]:
            chosen.append((row, other, group, True, -key))
    out = []
    for order, (row, group, place, filled, key) in enumerate(chosen, start=1):
        out.append({**row, 'lucky_draw_order': order, 'lucky_group': group, 'lucky_place': place,
                    'lucky_filled_from_other_group': filled, 'lucky_draw_key': key, 'lucky_seed': run_seed,
                    'lucky_version': rule})
    return pd.DataFrame(out, columns=columns)


def drift_skipped(master: Optional[pd.DataFrame], rule: Mapping) -> int:
    """How many offers lucky-picks-v9 could have drawn it leaves out for price drift: the master's picks (master_only),
    else every offer either list nominated in the run's master file."""
    if master is None or master.empty:
        return 0
    if (rule.get(SAFETY) or {}).get('master_only'):
        return sum(drifted(r, rule) for r in master_picks(master))
    rows = master.astype(object).where(master.notna(), None).to_dict('records')
    return sum(drifted(r, rule) for r in rows if _yes(r.get('in_cagey_tier')) or _yes(r.get('in_value_shortlist')))


def tier_summary(lucky: pd.DataFrame, master: Optional[pd.DataFrame], config: Mapping) -> dict:
    """A tiered rule's section of the summary: each tier's (and, since v6, each draw group's and line group's) picks
    available and drawn, inside and outside the master."""
    rule = config['tiers']
    count = lambda rows, name: sum(r['lucky_tier'] == name for r in rows)
    inside, outside = candidates(master, config)
    drawn = lucky.to_dict('records')
    wanted, available = int(rule['picks']), len(inside) + len(outside)
    by = lambda field, names: {'master': {n: sum(r[field] == n for r in inside) for n in names},
                               'outside_the_master': {n: sum(r[field] == n for r in outside) for n in names},
                               'drawn': {n: sum(r[field] == n for r in drawn) for n in names}}
    groups = {'draw_groups': by('lucky_draw_group', rule[ORDER]),
              'line_groups': by('lucky_line_group', LINE_GROUPS)} if rule.get(ORDER) else {}
    if rule.get(SAFETY):
        if rule[SAFETY][DRIFT] is not None:  # lucky-picks-v13 has no price-drift check
            groups.update(skipped_price_drift=drift_skipped(master, rule))
        groups.update(bets=[{'bet': n, 'legs': sum(r['lucky_bet'] == n for r in drawn)}
                            for n in sorted({r['lucky_bet'] for r in drawn})])
    return {'min_research_no_loss': rule['min_research_no_loss'],
            'max_points_below_cagey': rule['max_points_below_cagey'], 'max_weight_ratio': rule['max_weight_ratio'],
            **({FLOOR: rule[FLOOR]} if rule.get(FLOOR) is not None else {}),
            'master': {name: count(inside, name) for name in TIERS},
            'outside_the_master': {name: count(outside, name) for name in TIERS},
            'drawn': {name: count(drawn, name) for name in TIERS},
            'drawn_outside_the_master': sum(r['lucky_from'] == OUTSIDE for r in drawn),
            **groups, 'qualifying_picks': available, 'short': len(drawn) < wanted,
            'short_reason': (f'only {available} qualifying picks across all lists in this run'
                             if len(drawn) < wanted else None)}


def summary(lucky: pd.DataFrame, master: Optional[pd.DataFrame], generated_at_utc, config: Mapping,
            rule: Optional[str] = None) -> dict:
    import master_reconciliation as mr
    version = master_version(master)
    tiered = tiered_config(config, rule)
    if tiered is not None:
        config = tiered
        info = {**summary(lucky, master, generated_at_utc, config), 'version': rule,
                'status': config['tiers']['status'], 'picks_wanted': {GROUPS[0]: int(config['tiers']['picks'])},
                'tiers': tier_summary(lucky, master, config)}
        for pick, row in zip(info['picks'], lucky.astype(object).where(lucky.notna(), None).to_dict('records')):
            pick.update(tier=row['lucky_tier'], score=row['lucky_score'], weight=row['lucky_weight'],
                        facts_for=facts_for(row, config), taken_from=row['lucky_from'],
                        cagey_no_loss=row.get('cagey_no_loss_probability'),
                        research_no_loss=row.get('research_no_loss_probability'),
                        **({'line_group': row['lucky_line_group'], 'draw_group': row['lucky_draw_group']}
                           if config['tiers'].get(ORDER) else {}),
                        **({'price_move_points': row['lucky_price_move_points'], 'bet': row['lucky_bet'],
                            'bet_legs': row['lucky_bet_legs']} if config['tiers'].get(SAFETY) else {}))
        return info
    picks = master_picks(master)
    weigh = weighted(generated_at_utc, config)
    only = ah_only(version, config)
    wanted = ({GROUPS[0]: int(config['asian_handicap_only']['picks'])} if only
              else {g: int(config['picks'][g]) for g in GROUPS})
    return {'version': run_version(generated_at_utc, config, version), 'status': config['status'],
            'generated_at_utc': generated_at_utc,
            'master_version': version,
            'seed': seed(generated_at_utc, version) if version and generated_at_utc else None,
            'seed_source': 'sha256 of "lucky-picks-v1|<generation clock, canonical UTC>|<master version>"',
            'picks_wanted': wanted, 'master_picks': len(picks),
            'master_picks_by_group': {g: sum(mr.ratio_group(r) == g for r in picks) for g in GROUPS},
            'drawn': int(len(lucky)),
            'filled_from_other_group': int(lucky.lucky_filled_from_other_group.eq(True).sum()) if len(lucky) else 0,
            'weights': {'facts_for': list(config['weights']['facts_for']),
                        'per_fact': config['weights']['per_fact']} if weigh else 'equal',
            'picks': [{'draw_order': int(r['lucky_draw_order']), 'group': r['lucky_group'], 'place': r['lucky_place'],
                       'filled_from_other_group': bool(r['lucky_filled_from_other_group']),
                       'master_rank': r.get('new_master_rank'), 'kickoff_utc': r.get('kickoff_utc'),
                       'league': r.get('league'), 'home_team': r.get('home_team'), 'away_team': r.get('away_team'),
                       'market': r.get('market'), 'offered_decimal_odds': r.get('offered_decimal_odds'),
                       **({'weight': weight(r, config), 'facts_for': facts_for(r, config)} if weigh else {})}
                      for r in lucky.astype(object).where(lucky.notna(), None).to_dict('records')]}


def write(master: Optional[pd.DataFrame], out_dir, generated_at_utc, record: Optional[Mapping] = None) -> pd.DataFrame:
    """Write raw/lucky_picks.csv and its summary from the run's master frame under the live rule (display only).
    `record`: the run's Lucky set (lucky_sets.advance), only under lucky-picks-v7; without one the run starts a set."""
    config = load_config()
    rule = live_rule(generated_at_utc, config, master_version(master))
    if in_sets(rule, config):
        import lucky_sets
        record = record or lucky_sets.advance(master, generated_at_utc, config)
        lucky, info = lucky_sets.frame(record, master), lucky_sets.summary(record, master, config)
    else:
        lucky = draw(master, generated_at_utc, config, rule=rule)
        info = summary(lucky, master, generated_at_utc, config, rule)
    out = Path(out_dir)
    lucky.to_csv(out / FILE, index=False)
    info = json.loads(json.dumps(info, default=str))
    (out / SUMMARY_FILE).write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    return lucky


def remove(out_dir) -> None:
    for name in (FILE, SUMMARY_FILE):
        (Path(out_dir) / name).unlink(missing_ok=True)
