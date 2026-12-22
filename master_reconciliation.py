"""The new master shortlist, in shadow (Phase 4, fill rule, rule master-new-fill-rule-v4).

Scores both views on every offer either list nominates, at its exact Pinnacle line and price: the research
probability (p_r) and the cagey tier's corrected probability (p_c) that the bet does not lose; g = p_r - p_c in
percentage points. A bet is on the list only if the cagey tier rates it safe (no-loss >= 0.75; Pinnacle's
margin-free no-loss where the cagey score is missing), and the list is ranked by that chance alone. The research
view never removes or reorders a bet: it only labels rows ("both agree", "research too optimistic") and flags
the ones it strongly disputes ("research strongly disagrees", g <= -8 with cagey >= 0.85) for inspection.
Decided by Paul on 13 Nov 2026, replacing the 4-point rule (master-new-paul-rule-v1, frozen in master_rule_v1.py
for the offline comparison) on the backtest evidence of PR #171.

Fill rule (decided by Paul, 13 Nov 2026; pools decided by Paul, 14 Nov 2026; rule master-new-fill-rule-v4): those
safe picks are step 1. If fewer than 15 matches have one, step 2 fills the remaining slots, one per match, with each
match's best nominated executable Pinnacle offer that is not risky (market no-loss >= 0.50), ranked by the market
chance of profit (P(win) + P(half win)); only if still short, step 3 adds each remaining match's best nominated offer
by the same chance, labelled "risky fill". Every step draws only from the two lists' nominations, so when they cover
fewer than 15 matches the list is shorter (recorded in the summary). Every pick carries its tier (safe, fill, risky
fill). The cagey probabilities used are the current ones: the sharpening (cagey_sharpen.py) failed its pass rule and
stays off (config cagey_sharpening.use_sharpened).

Quote timing (config `timing`): before any tier is assigned, the offer and the reference that supplies its ranking
probabilities (the cagey tier's corrected distribution, or the Pinnacle stand-in) must pass exactly the live master's
timing checks (master_selection: the run's single generation clock, `_fresh` with MAX_AGE_MINUTES = 15, which also
rejects any stamp after evaluation, and the 10-minute input synchronisation). The reference's stamps come from the
run's own forecast, as the live master reads them. An offer or reference that fails is ineligible (NOT_EXECUTABLE),
with its reason in `timing_check`, counted in the summary.

Since the release (decided by Paul, 14 Nov 2026) this rule is the live master: master_shortlist.release writes its
output as master_shortlist.csv (version master_shortlist.VERSION_NEW_LIVE) and the old master runs in shadow. With
master_shortlist_config.json live "old" (the pre-release state) it writes master_shortlist_new.csv beside the live
master_shortlist.csv, shadow only: the live master file, every
probability, every pick and every stake are untouched; this module only reads the run's decision rows and the
live master frame.

Definitions live in master_reconciliation_config.json (and docs/plan.md, Phase 4). The same `classify` and
`select` serve the live shadow and the offline backtest (evaluation_harness.py --mode master), so the two
can't drift apart.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence

import numpy as np
import pandas as pd

from master_selection import MAX_AGE_MINUTES

CONFIG = Path(__file__).with_name('master_reconciliation_config.json')
VERSION = 'master-new-fill-rule-v4'
KINDS = ('win', 'half_win', 'push', 'half_loss', 'loss')
GROUPS = ('included', 'left_out')
RANKED = ('included',)
GAP_CHECKS = ('agree', 'research_too_optimistic', 'research_more_pessimistic', 'no_research_check',
              'one_view_missing', 'no_view')
LEFT_OUT_REASONS = ('risky', 'in between (not safe)', 'one view missing: no Pinnacle reference', 'no view')
# Row labels, in the order they are written to `new_master_labels` (column name, label text).
LABELS = (('both_agree', 'both agree'), ('research_too_optimistic', 'research too optimistic'),
          ('inspection_flag', 'research strongly disagrees'), ('one_view_missing', 'one view missing'),
          ('no_research_check', 'no research check'), ('unvalidated_view', 'unvalidated view'),
          ('risky_fill', 'risky fill'))
TIERS = ('safe', 'fill', 'risky fill')  # the picks of step 1, step 2 and step 3
DECISIONS = ('SHORTLISTED', 'BEYOND_TARGET', 'NOT_SELECTED', 'LEFT_OUT', 'NOT_EXECUTABLE')
TOLERANCE = 1e-9
IDENTITY_COLUMNS = ['kickoff_utc', 'league', 'home_team', 'away_team', 'fixture_id', 'market', 'market_to_bet',
                    'handicap_side', 'handicap_line', 'bookmaker', 'offered_decimal_odds', 'offered_last_update_utc',
                    'source_market', 'per_stake_cost', 'fair_odds', 'reference_type', 'evaluated_at_utc',
                    'selection_policy_version', 'in_value_shortlist', 'in_cagey_tier']
CLASSIFICATION_COLUMNS = [
    'research_no_loss_probability', 'cagey_no_loss_probability', 'gap_points', 'gap_check',
    'pinnacle_no_loss_probability', 'pinnacle_fair_odds',
    'research_expected_return', 'research_edge', 'cagey_expected_return', 'cagey_fair_odds',
    'line_type', 'cagey_profit_probability', 'cagey_sharpened_no_loss_probability',
    'cagey_sharpened_profit_probability', 'pinnacle_profit_probability', 'probability_source',
    'market_basis', 'market_safety', 'market_price', 'ranking_no_loss_probability', 'ranking_profit_probability',
    'new_master_labels',
    *[column for column, _ in LABELS], 'missing_view', 'missing_evidence_reason', 'new_master_group',
    'left_out_reason']
# Quote timing reasons (the live master's wording, master_selection.evaluate / _reference, where it has one).
TIMING_REASONS = ('missing, mixed or outdated evaluation generation',
                  'offered quote missing, future or older than fifteen minutes',
                  'unique same-generation fixture forecast unavailable',
                  'reference inputs missing, future or older than fifteen minutes',
                  'reference inputs and offer more than 10 minutes apart')
SYNC_SECONDS = 600  # master_selection._reference: Pinnacle inputs and the offer at most 10 minutes apart
COLUMNS = ['new_master_rank', 'new_master_tier', 'new_master_step', 'new_master_group', 'new_master_decision',
           'new_master_reason', 'timing_check', *IDENTITY_COLUMNS,
           *[c for c in CLASSIFICATION_COLUMNS if c != 'new_master_group'],
           'in_live_master', 'live_master_rank', 'live_master_same_offer', 'new_master_version']
# Reporting only: the totals line that fed the fixture's Pinnacle fit (price_edge_shortlist.TOTALS_LINE_COLUMN; 2.5,
# the main line under the totals-line fallback, or blank), copied from the decision row; nothing reads it to decide.
# Written after the identity columns only where the run's decision rows carry it (runs that record the totals-line
# fallback switch), so every earlier run, and the pre-release output live "old" restores, keeps COLUMNS exactly.
FIT_COLUMNS = ['fit_totals_line']
# C6S2 everywhere (9 Dec 2026): where the run's decision rows were priced through the research view (research_model),
# the research no-loss, gap, gap check and labels above are C6S2's (research_no_loss_live.view_no_loss); these raw
# columns keep the research model of the row and C6's classification beside them (classify on c6_research_p_*).
# Written last, only for such runs; never in the readable master (master_readable.COLUMNS).
VIEW_COLUMNS = ['research_model', 'c6_research_no_loss_probability', 'c6_gap_points', 'c6_gap_check', 'c6_both_agree',
                'c6_inspection_flag']


def columns_for(fit: bool, ratio: bool = False, view: bool = False) -> List[str]:
    """COLUMNS, with FIT_COLUMNS after the identity columns when `fit` (the decision rows carry them),
    RATIO_COLUMNS after them when `ratio` (the market ratio is on; never while it is off) and VIEW_COLUMNS last when
    `view` (the decision rows were priced through the research view)."""
    out = list(COLUMNS)
    if fit:
        at = COLUMNS.index(IDENTITY_COLUMNS[-1]) + 1
        out = [*COLUMNS[:at], *FIT_COLUMNS, *COLUMNS[at:]]
    return out + (list(RATIO_COLUMNS) if ratio else []) + (list(VIEW_COLUMNS) if view else [])


def has_fit_columns(decisions: pd.DataFrame) -> bool:
    return all(c in decisions.columns for c in FIT_COLUMNS)


def has_view_columns(decisions: pd.DataFrame) -> bool:
    """The run's decision rows were priced through the research view (research_model; C6S2 everywhere)."""
    return decisions is not None and VIEW_COLUMNS[0] in decisions.columns


def load_config(path: Optional[Path] = None) -> Dict[str, object]:
    config = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if config.get('version') != VERSION:
        raise ValueError('Unknown master rule version')
    return config


def _number(value) -> Optional[float]:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) else None


def settlement_mass(values: Sequence) -> Optional[np.ndarray]:
    """A valid five-way settlement distribution (win, half win, push, half loss, loss), or None."""
    numbers = [_number(v) for v in values]
    if len(numbers) != 5 or any(n is None for n in numbers):
        return None
    mass = np.array(numbers, float)
    if (mass < -1e-12).any() or (mass > 1 + 1e-12).any() or abs(mass.sum() - 1) > 1e-6:
        return None
    win = mass[0] + mass[1] / 2
    return mass if win > 0 else None


def no_loss(mass: np.ndarray) -> float:
    """P(the bet does not lose): win, half win or push (for bets with no push, P(win))."""
    return float(mass[0] + mass[1] + mass[2])


def scored(mass: np.ndarray, price: float, cost: float) -> Dict[str, float]:
    """Expected return after cost, profit and no-loss probabilities and fair odds of one view."""
    returns = np.array([price - 1, (price - 1) / 2, 0., -.5, -1.]) - cost
    win, loss = mass[0] + mass[1] / 2, mass[4] + mass[3] / 2
    return {'expected_return': float(mass @ returns), 'profit': float(mass[returns > 1e-12].sum()),
            'no_loss': no_loss(mass), 'fair_odds': float(1 + loss / win)}


def _probability(value) -> Optional[float]:
    n = _number(value)
    return n if n is not None and 0 <= n <= 1 else None


def profit_chance(mass: np.ndarray) -> float:
    """Chance of profit: P(the bet returns more than the stake) = P(win) + P(half win) on this exact line. A push
    returns the stake, a half win stake + (odds - 1) / 2, a half loss half the stake (config chance_of_profit)."""
    return float(mass[0] + mass[1])


def classify(research: Optional[np.ndarray], cagey: Optional[np.ndarray], price: float, cost: float,
             pinnacle_no_loss: Optional[float] = None, pinnacle_fair_odds: Optional[float] = None, *,
             european: bool, config: Mapping, research_reason: Optional[str] = None,
             cagey_reason: Optional[str] = None, pinnacle_profit: Optional[float] = None,
             cagey_sharpened: Optional[Sequence[float]] = None, use_sharpened: Optional[bool] = None,
             line_kind: Optional[str] = None, research_no_loss: Optional[float] = None) -> Dict[str, object]:
    """Both views on one offer, its step-1 inclusion, its market view for the fill and its labels, exactly as
    master_reconciliation_config.json says.

    `research` / `cagey` are the views' settlement distributions on this exact line, or None when that view
    can't score the offer (`*_reason` says why). `pinnacle_no_loss` / `pinnacle_fair_odds` / `pinnacle_profit` are
    Pinnacle's margin-free no-loss probability, fair odds and chance of profit for the same bet (the market view
    when the cagey score is missing; never sharpened). `cagey_sharpened` is the sharpened cagey (no-loss, chance of
    profit), used for the thresholds, the ranking and the chance of profit only when `use_sharpened` (default: the
    config's cagey_sharpening.use_sharpened). Labels and flags always read the current cagey probabilities, as in
    #172. Inclusion and fill read the market view only; the research view only labels and flags.
    `research_no_loss` replaces the research view's no-loss probability (p_r, so the gap, gap check and labels) where
    the row was priced through the research view (C6S2's calibrated no-loss; None: win, half win or push of `research`).
    """
    gap, view, edge_rule = config['gap'], config['market_view'], config['research_edge']
    flag, include = config['inspection_flag'], config['inclusion']
    if use_sharpened is None:
        use_sharpened = bool(config['cagey_sharpening']['use_sharpened'])
    out: Dict[str, object] = dict.fromkeys(CLASSIFICATION_COLUMNS)
    out.update({column: False for column, _ in LABELS})
    out['unvalidated_view'] = bool(european)
    out['line_type'] = line_kind
    pin, pin_profit = _probability(pinnacle_no_loss), _probability(pinnacle_profit)
    pin_fair = _number(pinnacle_fair_odds)
    pin_fair = pin_fair if pin_fair is not None and pin_fair > 1 else None
    out.update(pinnacle_no_loss_probability=pin, pinnacle_fair_odds=pin_fair, pinnacle_profit_probability=pin_profit)
    r = scored(research, price, cost) if research is not None else None
    if r is not None and research_no_loss is not None:
        r['no_loss'] = float(research_no_loss)
    c = scored(cagey, price, cost) if cagey is not None else None
    sharp = None
    if c is not None and cagey_sharpened is not None:
        sharp = tuple(_probability(v) for v in cagey_sharpened)
        sharp = sharp if len(sharp) == 2 and None not in sharp else None
    if r is not None:
        out.update(research_no_loss_probability=r['no_loss'], research_expected_return=r['expected_return'],
                   research_edge=bool(r['expected_return'] > edge_rule['min_expected_return_exclusive']))
    if c is not None:
        out.update(cagey_no_loss_probability=c['no_loss'], cagey_expected_return=c['expected_return'],
                   cagey_fair_odds=c['fair_odds'], cagey_profit_probability=profit_chance(cagey))
    if sharp is not None:
        out.update(cagey_sharpened_no_loss_probability=sharp[0], cagey_sharpened_profit_probability=sharp[1])
    reasons = []
    if r is None:
        reasons.append('research: ' + (research_reason or 'settlement probabilities unavailable'))
    if c is None:
        reasons.append('cagey: ' + (cagey_reason or 'settlement probabilities unavailable'))
    if reasons:
        out['missing_evidence_reason'] = '; '.join(reasons)

    def finish(group, reason=None):
        out.update(new_master_group=group, left_out_reason=reason,
                   new_master_labels='; '.join(text for column, text in LABELS if out[column]) or None)
        return out

    if r is None and c is None:
        out.update(missing_view='both', gap_check='no_view')
        return finish('left_out', 'no view')
    # The market view: the cagey tier's figures (sharpened only if the pass rule passed), or Pinnacle's margin-free
    # ones when the cagey score is missing (never sharpened).
    if c is not None and use_sharpened and sharp is not None:
        basis, source, (chance, chance_profit) = 'cagey', 'cagey sharpened', sharp
    elif c is not None:
        basis, source, chance, chance_profit = 'cagey', 'cagey', c['no_loss'], profit_chance(cagey)
    else:
        basis, source, chance, chance_profit = 'pinnacle', 'pinnacle stand-in', pin, pin_profit
    fair_odds = c['fair_odds'] if c is not None else pin_fair
    safe = risky = fair = False
    if chance is not None:
        safe = chance + TOLERANCE >= include['min_cagey_no_loss']
        risky = chance < view['risky']['max_no_loss_exclusive']
        fair = fair_odds is not None and \
            price * (1 + view['fair']['pinnacle_average_margin']) + TOLERANCE >= fair_odds
        out.update(market_basis=basis, probability_source=source, ranking_no_loss_probability=chance,
                   ranking_profit_probability=chance_profit,
                   market_safety='safe' if safe else 'risky' if risky else 'middle',
                   market_price='fair' if fair else 'below fair')
    # Labels read the current cagey no-loss chance exactly as #172 (the same as `safe` unless sharpened is used).
    label_safe = c is not None and c['no_loss'] + TOLERANCE >= include['min_cagey_no_loss']
    if r is not None and c is not None:
        g = 100 * (r['no_loss'] - c['no_loss'])
        out['gap_points'] = g
        optimistic = g + TOLERANCE >= gap['research_too_optimistic_min_points']
        out['gap_check'] = ('research_too_optimistic' if optimistic else 'research_more_pessimistic'
                            if g - TOLERANCE <= gap['report_more_pessimistic_max_points'] else 'agree')
        out['research_too_optimistic'] = optimistic
        out['both_agree'] = bool(out['gap_check'] == 'agree' and out['research_edge'] and (label_safe or fair)
                                 and not european)
        out['inspection_flag'] = bool(g - TOLERANCE <= flag['max_gap_points']
                                      and c['no_loss'] + TOLERANCE >= flag['min_cagey_no_loss'])
    elif c is not None:
        out.update(missing_view='research', gap_check='no_research_check', no_research_check=True)
    else:
        out.update(missing_view='cagey', gap_check='one_view_missing', one_view_missing=True)
        if pin is None:
            return finish('left_out', 'one view missing: no Pinnacle reference')
    if safe:
        return finish('included')
    return finish('left_out', 'risky' if risky else 'in between (not safe)')


def _tie_key(row: Mapping) -> tuple:
    chance = _number(row.get('ranking_no_loss_probability'))
    odds = _number(row.get('offered_decimal_odds'))
    # Rounded so that equal chances computed by different paths (e.g. AH +0.25 and 1X) tie and go to the odds.
    return (-round(chance, 9) if chance is not None else math.inf, -odds if odds is not None else math.inf,
            str(row.get('kickoff_utc') or ''), str(row.get('league') or ''), str(row.get('home_team') or ''),
            str(row.get('away_team') or ''), str(row.get('market') or ''), str(row.get('handicap_side') or ''),
            _number(row.get('handicap_line')) or 0.)


def _fill_key(row: Mapping) -> tuple:
    """Steps 2-3: chance of profit (9 decimals), then higher odds, kickoff, league, teams, market, side, line."""
    chance = _number(row.get('ranking_profit_probability'))
    return (-round(chance, 9) if chance is not None else math.inf, *_tie_key(row)[1:])


def _best_per_match(rows, match_key, key, eligible) -> Dict[object, Dict[str, object]]:
    best: Dict[object, Dict[str, object]] = {}
    for row in rows:
        if not eligible(row):
            continue
        current = best.get(row[match_key])
        if current is None or key(row) < key(current):
            best[row[match_key]] = row
    return best


def home_side(row: Mapping) -> bool:
    """Whether an offer backs the home team on an Asian handicap line (any line, plus or minus; AH 0 included)."""
    from asian_handicap import parse_label
    found = parse_label(row.get('market'))
    return found is not None and found[0] == 'home'


def _home_key(margin: float):
    """Step 1's order under the home preference (Paul, 19 Dec 2026): a home-side offer ranks as if its no-loss chance
    were `margin` higher, against away-side offers only (two home offers, or two away offers, still compare by their
    own chances, because both or neither get the margin); at an exact tie the home offer goes first, so "within the
    margin" includes it. Then the usual tie keys (_tie_key)."""
    def key(row: Mapping) -> tuple:
        chance, home = _number(row.get('ranking_no_loss_probability')), home_side(row)
        lead = -round(chance + (margin if home else 0.), 9) if chance is not None else math.inf
        return (lead, 0 if home else 1, *_tie_key(row)[1:])
    return key


def select(rows: List[Dict[str, object]], target: int, match_key: str = '_match', prefix: str = 'new_master',
           fill: bool = True, fill_min_no_loss: float = 0.5,
           home_margin: Optional[float] = None, fill_floor: Optional[float] = None) -> List[Dict[str, object]]:
    """The fill rule (config `fill`), one pick per match, at most `target` matches; labels and flags never read.

    Every step draws only from nominated rows (`<prefix>_nominated`, default True; rule v4). Step 1 (#172): among
    rows in group 'included' (safe), each match's offer with the highest no-loss chance; ranked by that chance alone.
    Only if fewer than `target` matches got one (and `fill`): step 2, among the executable rows of the matches without
    a step-1 pick, each match's not-risky
    offer (ranking no-loss >= `fill_min_no_loss`) with the highest chance of profit, ranked by that chance; then,
    only if still short, step 3, each remaining match's offer with the highest chance of profit (risky fill). Rows
    with `<prefix>_executable` False are never picked. With `fill` False this is exactly #172's selection.

    `home_margin` (the home preference, since 19 Dec 2026; None: exactly as before): in step 1 only, both when each
    match's offer is chosen and when the matches are ranked, a home-side Asian handicap offer goes ahead of an
    away-side one whose no-loss chance is at most `home_margin` higher (_home_key). Only safe offers take part, so a
    home offer still has to pass every check; away offers keep every place no home offer takes. Steps 2 and 3 (ranked
    by the chance of profit) are unchanged.

    `fill_floor` (the fill floor, since 22 Dec 2026; None: exactly as before): steps 2 and 3 only draw offers whose
    no-loss chance is at least it. At 0.75, step 1's own bar, that leaves them nothing, so a short list stays short.

    Mutates and returns `rows`, adding <prefix>_rank, _tier, _step (the step a row is its match's candidate in),
    _decision and _reason; step-3 picks get risky_fill True and the 'risky fill' label."""
    group, rank, decision, reason, tier, step = (f'{prefix}_{k}' for k in
                                                 ('group', 'rank', 'decision', 'reason', 'tier', 'step'))
    executable = lambda r: r.get(f'{prefix}_executable', True) is not False
    nominated = lambda r: r.get(f'{prefix}_nominated', True) is not False
    for row in rows:
        row.update({rank: None, tier: None, step: None})
    first_key = _tie_key if home_margin is None else _home_key(float(home_margin))
    first = _best_per_match(rows, match_key, first_key,
                            lambda r: executable(r) and nominated(r) and r[group] in RANKED)
    steps = [(1, sorted(first.values(), key=first_key))]
    if fill:
        taken = set(first)
        has_view = lambda r: (executable(r) and nominated(r) and r[match_key] not in taken
                              and _number(r.get('ranking_no_loss_probability')) is not None
                              and _number(r.get('ranking_profit_probability')) is not None
                              and (fill_floor is None or _number(r.get('ranking_no_loss_probability')) + TOLERANCE
                                   >= float(fill_floor)))
        second = _best_per_match(rows, match_key, _fill_key, lambda r: has_view(r) and _number(
            r.get('ranking_no_loss_probability')) + TOLERANCE >= fill_min_no_loss)
        taken |= set(second)
        third = _best_per_match(rows, match_key, _fill_key, has_view)
        steps += [(2, sorted(second.values(), key=_fill_key)), (3, sorted(third.values(), key=_fill_key))]
    names = {1: 'safe', 2: 'fill', 3: 'risky fill'}
    chosen, position = set(), 0
    for number, candidates in steps:  # a later step runs only if the earlier ones left the list short
        for row in candidates:
            chosen.add(id(row))
            row[step] = number
            if position < target:
                position += 1
                row.update({rank: position, tier: names[number], decision: 'SHORTLISTED', reason: ''})
                if number == 3:
                    row['risky_fill'] = True
                    row['new_master_labels'] = '; '.join(t for t in (row.get('new_master_labels'), 'risky fill') if t)
            else:
                row.update({decision: 'BEYOND_TARGET', reason: f'beyond the {target}-match target' if number == 1
                            else f'step {number} candidate ({names[number]}) beyond the {target}-match target'})
    for row in rows:
        if id(row) in chosen:
            continue
        if not executable(row):
            row.update({decision: 'NOT_EXECUTABLE', reason: row.get(reason) or 'not executable'})
        elif not nominated(row):  # never picked (rule v4: every step uses the nominations only)
            row.update({decision: 'NOT_SELECTED', reason: PRICE_DRIFT_REASON if row.get(_DRIFT_REFUSED)
                        else RESEARCH_GAP_REASON if row.get(_GAP_REFUSED)
                        else RESEARCH_FILL_REASON if row.get(_FILL_REFUSED) else 'not nominated by either list'})
        elif row[group] in RANKED:
            row.update({decision: 'NOT_SELECTED', reason: 'another offer chosen for this match'})
        else:
            row.update({decision: 'LEFT_OUT', reason: row.get('left_out_reason') or 'left out by rule'})
    return rows


# ---------------------------------------------------------------------------
# Asian-handicap-only master (Paul, 14 Dec 2026; docs/plan.md Decisions, "Asian-handicap-only pipeline"): every
# master pick is an Asian handicap line on Pinnacle's ladder (AH 0 and +/-0.5 included), one per match, by select()
# above, unchanged. Both lists nominate Asian handicap lines only (cagey_correction_config.json excluded_markets), and
# the master refuses any other nominated offer itself (not executable, AH_ONLY_REASON), so a short list stays short
# and is never filled from another market. Runs record it as master_shortlist.VERSION_AH_LIVE and replay with it.
# ---------------------------------------------------------------------------

AH_ONLY_VERSION = 'master-asian-handicap-only-v1'
AH_ONLY_REASON = 'market other than an Asian handicap line (Asian-handicap-only master)'


def asian_handicap(row: Mapping) -> bool:
    """An Asian handicap line ('Asian Handicap <side> <line>', AH 0 and +/-0.5 included). Whether it is a native
    Pinnacle spreads quote is the execution rule's question (master_selection_pinnacle_markets.allowed)."""
    from asian_handicap import parse_label
    return parse_label(row.get('market')) is not None


def asian_handicap_only(rows: List[Dict[str, object]], prefix: str = 'new_master') -> int:
    """Mark every offer that is not an Asian handicap line not executable (AH_ONLY_REASON, unless already blocked);
    returns how many offers that refused. Mutates `rows`."""
    refused = 0
    for row in rows:
        if asian_handicap(row):
            continue
        refused += 1
        if row.get(f'{prefix}_executable', True) is not False:
            row.update({f'{prefix}_executable': False, f'{prefix}_reason': AH_ONLY_REASON})
    return refused


def ah_only_summary(frame: pd.DataFrame) -> Dict[str, object]:
    """The Asian-handicap-only section of a run's master summary."""
    reasons = frame.new_master_reason if 'new_master_reason' in frame else pd.Series(dtype=object)
    return {'version': AH_ONLY_VERSION,
            'rule': 'Every pick is an Asian handicap line on Pinnacle\'s ladder (AH 0 and +/-0.5 included), one per '
                    'match, by the fill rule unchanged; any other market is refused, and a short list is never filled '
                    'from another market.',
            'refused_offers': int(reasons.eq(AH_ONLY_REASON).sum())}


# ---------------------------------------------------------------------------
# Market ratio (Paul, 7 Dec 2026; docs/plan.md Phase 11): live from 7 to 14 Dec 2026, retired by the
# Asian-handicap-only master. select_ratio stays for two uses only: replaying the runs it made (their master summary
# records the rule: master_shortlist.recorded_ratio) and the completed offline studies of Phases 11-13
# (scripts/master_ratio_backtest.py and the scripts built on it, rule frozen in evaluation/master_market_ratio/).
# ---------------------------------------------------------------------------

RATIO_VERSION = 'master-market-ratio-v1'
RATIO_GROUPS = ('asian_handicap', 'other')
RATIO_GROUP_NAMES = {'asian_handicap': 'Asian handicap', 'other': 'home win, away win, 1X and X2'}
RATIO_OTHER_MARKETS = ('Home win', 'Away win', 'Double Chance 1X', 'Double Chance X2')
# Written after new_master_version, only when the ratio is on (columns_for(..., ratio=True)).
RATIO_COLUMNS = ['market_ratio_group', 'market_ratio_slot', 'market_ratio_cross_fill']
RATIO_INELIGIBLE = 'market outside the ratio groups (not eligible under the market ratio)'
RATIO_EMPTY_REASONS = ('only risky-fill picks of the other group were left (not good enough to fill across groups)',
                       'no unused match left with an eligible offer in either group')


def ratio_group(row: Mapping) -> Optional[str]:
    """The ratio group of an offer: 'asian_handicap' for any Asian handicap line (0 and +/-0.5 included), 'other' for
    home win, away win, 1X and X2, None for any other market (not eligible under the ratio)."""
    from asian_handicap import parse_label
    market = row.get('market')
    if market in RATIO_OTHER_MARKETS:
        return 'other'
    return 'asian_handicap' if parse_label(market) is not None else None


def ratio_slots(rule: Mapping) -> Dict[str, int]:
    slots = {g: int(rule['slots'][g]) for g in RATIO_GROUPS}
    if any(n < 0 for n in slots.values()):
        raise ValueError('market ratio slots must not be negative')
    return slots


def select_ratio(rows: List[Dict[str, object]], rule: Mapping, match_key: str = '_match', prefix: str = 'new_master',
                 fill_min_no_loss: float = 0.5) -> List[Dict[str, object]]:
    """The market ratio's selection (rule master-market-ratio-v1; `rule` is the one a ratio run recorded, or the frozen
    evaluation/master_market_ratio/rule.json for the offline studies): today's fill rule (select) with the 15 picks split into group slots, 10 Asian handicap and 5
    home win / away win / 1X / X2. Deterministic, in four steps:

    1. Candidates: for each group, each match's best offer among that group's offers, by exactly today's three steps
       (select) restricted to the group: safe (step 1, highest no-loss), else fill (step 2, not risky, highest chance
       of profit), else risky fill (step 3). A match can have one candidate per group. Only nominated, executable
       offers of the two groups are candidates; any other market is not eligible (RATIO_INELIGIBLE).
    2. Today's ranking: every candidate ordered as today's master orders its picks: step, then step 1 by no-loss and
       steps 2-3 by chance of profit (9 decimals), then the same deterministic ties (higher odds, kickoff, league,
       teams, market, side, line). Each match's best offer overall is its first candidate in this order.
    3. Walk the ranking once: a candidate takes a slot of its own group while the group has room and its match has
       no pick yet. So a match whose best offer lands in a full group is considered with its best offer in the other
       group, at that offer's own place in the ranking.
    4. Filling across groups: if one group still has empty slots, walk the ranking again and give them to unused
       matches' candidates of the other group, only if their tier is good enough (`cross_fill_tiers`: safe or fill,
       never risky fill). Slots still empty stay empty (the summary gives the reason).

    The picks are ranked by today's ordering (step 2's order). Mutates and returns `rows` with select's fields
    (<prefix>_rank, _tier, _step, _decision, _reason) and RATIO_COLUMNS: market_ratio_group (the offer's group),
    market_ratio_slot (the group whose slot a pick takes) and market_ratio_cross_fill (True when that is the other
    group's slot)."""
    group, rank, decision, reason, tier, step = (f'{prefix}_{k}' for k in
                                                 ('group', 'rank', 'decision', 'reason', 'tier', 'step'))
    slots = ratio_slots(rule)
    cross_tiers = set(rule['cross_fill_tiers'])
    if not cross_tiers <= {'safe', 'fill'}:
        raise ValueError('market ratio: only safe and fill picks may fill across groups')
    executable = lambda r: r.get(f'{prefix}_executable', True) is not False
    nominated = lambda r: r.get(f'{prefix}_nominated', True) is not False
    names = {1: 'safe', 2: 'fill', 3: 'risky fill'}
    for row in rows:
        row.update({rank: None, tier: None, step: None, 'market_ratio_group': ratio_group(row),
                    'market_ratio_slot': None, 'market_ratio_cross_fill': None})
    candidates = []  # (step, key, row): one per match and group
    for g in RATIO_GROUPS:
        mine = [r for r in rows if r['market_ratio_group'] == g and executable(r) and nominated(r)]
        first = _best_per_match(mine, match_key, _tie_key, lambda r: r[group] in RANKED)
        taken = set(first)
        has_view = lambda r: (r[match_key] not in taken and _number(r.get('ranking_no_loss_probability')) is not None
                              and _number(r.get('ranking_profit_probability')) is not None)
        second = _best_per_match(mine, match_key, _fill_key, lambda r: has_view(r) and _number(
            r.get('ranking_no_loss_probability')) + TOLERANCE >= fill_min_no_loss)
        taken |= set(second)
        third = _best_per_match(mine, match_key, _fill_key, has_view)
        for number, best, key in ((1, first, _tie_key), (2, second, _fill_key), (3, third, _fill_key)):
            for row in best.values():
                row[step] = number
                candidates.append((number, key(row), row))
    candidates.sort(key=lambda c: (c[0], c[1]))  # stable: equal keys keep group, then decision-row order
    filled, used, picked = dict.fromkeys(RATIO_GROUPS, 0), set(), {}
    for number, _, row in candidates:  # step 3: own group only
        g = row['market_ratio_group']
        if row[match_key] not in used and filled[g] < slots[g]:
            filled[g] += 1
            used.add(row[match_key])
            picked[id(row)] = (g, False)
    for g in RATIO_GROUPS:  # step 4: across groups, safe or fill only
        for number, _, row in candidates:
            if filled[g] >= slots[g]:
                break
            if (row['market_ratio_group'] != g and row[match_key] not in used and names[number] in cross_tiers):
                filled[g] += 1
                used.add(row[match_key])
                picked[id(row)] = (g, True)
    position = 0
    for number, _, row in candidates:
        if id(row) in picked:
            position += 1
            slot, cross = picked[id(row)]
            row.update({rank: position, tier: names[number], decision: 'SHORTLISTED', reason: '',
                        'market_ratio_slot': slot, 'market_ratio_cross_fill': cross})
            if number == 3:
                row['risky_fill'] = True
                row['new_master_labels'] = '; '.join(t for t in (row.get('new_master_labels'), 'risky fill') if t)
        elif row[match_key] in used:
            row.update({decision: 'NOT_SELECTED', reason: 'another offer chosen for this match'})
        else:
            g = row['market_ratio_group']
            other = RATIO_GROUPS[1 - RATIO_GROUPS.index(g)]
            text = f"{RATIO_GROUP_NAMES[g]} group full ({slots[g]} slots)"
            if filled[other] < slots[other]:
                text += f'; {names[number]}: not good enough to fill the {RATIO_GROUP_NAMES[other]} group'
            row.update({decision: 'BEYOND_TARGET', reason: text})
    chosen = {id(row) for _, _, row in candidates}
    for row in rows:
        if id(row) in chosen:
            continue
        if not executable(row):
            row.update({decision: 'NOT_EXECUTABLE', reason: row.get(reason) or 'not executable'})
        elif not nominated(row):
            row.update({decision: 'NOT_SELECTED', reason: 'not nominated by either list'})
        elif row['market_ratio_group'] is None:
            row.update({decision: 'NOT_SELECTED', reason: RATIO_INELIGIBLE})
        elif row[group] in RANKED:
            row.update({decision: 'NOT_SELECTED', reason: 'another offer chosen for this match'})
        else:
            row.update({decision: 'LEFT_OUT', reason: row.get('left_out_reason') or 'left out by rule'})
    return rows


def ratio_summary(frame: pd.DataFrame, rule: Mapping, match_key=None) -> Dict[str, object]:
    """The market ratio's section of a run summary: slots, picks per group (own and across groups), empty slots with
    their reason, and the nominated offers the ratio leaves out because their market is in neither group."""
    from performance_tracking import fixture_key
    slots = ratio_slots(rule)
    key = match_key or (lambda r: fixture_key(r))
    records = frame.astype(object).where(frame.notna(), None).to_dict('records') if len(frame) else []
    picks = [r for r in records if r.get('new_master_decision') == 'SHORTLISTED']
    used = {key(r) for r in picks}
    leftover = [r for r in records if r.get('new_master_step') is not None and r.get('market_ratio_group') is not None
                and key(r) not in used]
    groups = {}
    for g in RATIO_GROUPS:
        mine = [r for r in picks if r.get('market_ratio_slot') == g]
        cross = sum(r.get('market_ratio_cross_fill') is True for r in mine)
        empty = slots[g] - len(mine)
        other = [r for r in leftover if r.get('market_ratio_group') != g]
        groups[g] = {'name': RATIO_GROUP_NAMES[g], 'slots': slots[g], 'filled': len(mine),
                     'filled_by_own_group': len(mine) - cross, 'filled_across_groups': cross, 'empty': empty,
                     'empty_reason': None if empty <= 0 else RATIO_EMPTY_REASONS[0] if other else RATIO_EMPTY_REASONS[1]}
    outside = [r for r in records if r.get('market_ratio_group') is None]
    return {'version': rule['version'], 'switch': 'on', 'slots': slots, 'cross_fill_tiers': list(rule['cross_fill_tiers']),
            'picks': len(picks), 'all_slots_filled': len(picks) == sum(slots.values()),
            'filled_across_groups': sum(v['filled_across_groups'] for v in groups.values()), 'groups': groups,
            'ineligible_market_offers': {
                'nominated': len(outside),
                'executable_under_todays_rule': sum(r.get('new_master_decision') != 'NOT_EXECUTABLE' for r in outside),
                'by_market': {m: sum(r.get('market') == m for r in outside)
                              for m in sorted({str(r.get('market')) for r in outside})}}}


# ---------------------------------------------------------------------------
# Live shadow: a pure function of one run's decision rows (and, for overlap only, its live master list)
# ---------------------------------------------------------------------------

def _records(decisions: pd.DataFrame) -> List[Dict[str, object]]:
    if decisions is None or decisions.empty:
        return []
    return decisions.astype(object).where(decisions.notna(), None).to_dict('records')


def nominated(record: Mapping) -> bool:
    return record.get('decision') == 'SHORTLISTED' or record.get('cagey_tier_decision') == 'SHORTLISTED'


def pool(decisions: pd.DataFrame) -> List[Dict[str, object]]:
    """Every offer either list nominated (shortlisted): the live master's starting union and, under rule v4, the
    only pool of every step (safe, fill, risky fill), in decision order."""
    return [r for r in _records(decisions) if nominated(r)]


def forecasts(predictions: Optional[pd.DataFrame]) -> Dict[object, Optional[Mapping]]:
    """The run's forecasts by fixture identity, as the live master reads them (master_selection.evaluate): an
    ambiguous fixture maps to None (fails closed)."""
    from master_selection import identity
    out: Dict[object, Optional[Mapping]] = {}
    if predictions is not None and len(predictions):
        for r in predictions.astype(object).where(predictions.notna(), None).to_dict('records'):
            key = identity(r)
            out[key] = r if key not in out else None
    return out


def run_clock(records: Sequence[Mapping], generated_at_utc=None):
    """The run's generation clock, as the live master takes it: the given clock, else the decision rows' single
    evaluation clock; None when it is missing or mixed."""
    from quote_freshness import quote_utc
    if generated_at_utc is not None:
        return quote_utc(generated_at_utc)
    clocks = {quote_utc(r.get('evaluated_at_utc')) for r in records}
    return next(iter(clocks)) if len(clocks) == 1 else None


def reference_stamps(row: Mapping, forecast: Mapping, clock, source: str, fits: Dict) -> List[object]:
    """The quote stamps behind the probabilities a row is ranked by, from the run's forecast, read exactly as the
    live master and the cagey tier read them (price_edge_shortlist.pinnacle_quotes, market_fit with the
    observed-by-cutoff rule).

    Cagey: the corrected distribution's inputs (price_edge_cagey_shortlist.corrected_context: fit B's 1X2, O/U 2.5 and
    main AH line; fit A's 1X2 and O/U 2.5 when fit B is unusable). Pinnacle stand-in: the live master's reference
    (master_selection._reference: the Pinnacle 1X2 quote for wins and double chance, fit B's inputs for other AH
    lines), plus fit B's inputs where its chance of profit comes from the uncorrected fit."""
    from cagey_market_basis import binary_market
    from master_selection import identity
    from price_edge_shortlist import market_fit, pinnacle_quotes
    pin = pinnacle_quotes(forecast)
    key = identity(row)
    if key not in fits:
        fits[key] = market_fit(pin, clock, cutoff=True)
    fit, info = fits[key]
    inputs = info.get('input_stamps') or {}
    if source.startswith('cagey'):
        return [stamp for name, stamp in inputs.items() if fit.usable or name != 'ah_main']
    binary = binary_market(row)
    if binary is None:
        return list(inputs.values())
    record = pin.get('ou15' if binary == 'Over 1.5' else 'h2h')
    stamps = [record[-1] if record else None]
    if settlement_mass([row.get('uncorrected_p_' + k) for k in KINDS]) is not None:
        stamps += list(inputs.values())
    return stamps


def timing(row: Mapping, clock, forecast: Optional[Mapping], source: Optional[str], fits: Dict) -> Optional[str]:
    """None when the offer and the reference supplying its ranking probabilities pass the live master's timing
    checks, else the reason (TIMING_REASONS). `source` is the row's probability_source (None: no market view, so
    no reference to check)."""
    from master_selection import _fresh
    from quote_freshness import quote_utc
    if clock is None or quote_utc(row.get('evaluated_at_utc')) != clock:
        return TIMING_REASONS[0]
    if not _fresh(row.get('offered_last_update_utc'), clock):
        return TIMING_REASONS[1]
    if source is None:
        return None
    if forecast is None:
        return TIMING_REASONS[2]
    stamps = reference_stamps(row, forecast, clock, source, fits)
    if not stamps or not all(_fresh(stamp, clock) for stamp in stamps):
        return TIMING_REASONS[3]
    times = [quote_utc(stamp) for stamp in stamps] + [quote_utc(row.get('offered_last_update_utc'))]
    if (max(times) - min(times)).total_seconds() > SYNC_SECONDS:
        return TIMING_REASONS[4]
    return None


# The master's odds window (Paul, 20 Dec 2026; docs/plan.md Decisions, "Odds capped at 1.50"; master_shortlist_config.json
# odds_window): in place of execution's 1.15 to 2.00. Runs record it in their master summary (odds_window) and replay
# under it (master_shortlist.recorded_odds_window); none recorded: execution's window, so earlier runs replay byte for
# byte.
ODDS_WINDOW_VERSION = 'master-odds-window-v1'


def window_bounds(window: Mapping) -> Dict[str, float]:
    return {k: float(window[k]) for k in ('min_odds_exclusive', 'max_odds_inclusive')}


def with_odds_window(config: Mapping, window: Optional[Mapping]) -> Mapping:
    """The rule's config with `window` (min_odds_exclusive, max_odds_inclusive) as its execution window; `config`
    itself when there is none."""
    if window is None:
        return config
    return {**config, 'execution': {**config['execution'], **window_bounds(window)}}


def executable(row: Mapping, config: Mapping) -> Optional[str]:
    """None when the offer meets the live master's execution rule, else the reason."""
    from master_selection_pinnacle_markets import allowed
    rule = config['execution']
    price = _number(row.get('offered_decimal_odds'))
    if row.get('bookmaker') != rule['bookmaker']:
        return 'bookmaker other than Pinnacle'
    if price is None or not rule['min_odds_exclusive'] < price <= rule['max_odds_inclusive']:
        return f"offered odds outside ({rule['min_odds_exclusive']:.2f}, {rule['max_odds_inclusive']:.2f}]"
    if not allowed({**row, 'master_offer_source_market': row.get('source_market')}):
        return 'market outside the native Pinnacle master markets'
    return None


def research_view(row: Mapping):
    mass = settlement_mass([row.get('research_p_' + k) for k in KINDS])
    if mass is None:
        return None, 'research settlement probabilities unavailable (team or goal rates unknown to the research model)'
    return mass, None


def cagey_view(row: Mapping):
    mass = settlement_mass([row.get('cagey_p_' + k) for k in KINDS])
    if mass is None:
        return None, 'cagey settlement probabilities unavailable'
    if row.get('cagey_input_timing_status') != 'SYNCHRONIZED':
        return None, 'cagey Pinnacle inputs unavailable, stale or unsynchronized with the offer'
    return mass, None


def pinnacle_reference(row: Mapping):
    """Pinnacle's margin-free no-loss probability on this bet (pinnacle_no_loss_probability: the uncorrected
    Pinnacle fit, on half lines the margin-free win share) and its margin-free fair odds where the fair reference
    is Pinnacle's own price (reference types a and b); None where unavailable."""
    chance = _number(row.get('pinnacle_no_loss_probability'))
    fair = _number(row.get('fair_odds'))
    return chance, (fair if row.get('reference_type') in ('a', 'b') and fair is not None and fair > 1 else None)


def pinnacle_profit(row: Mapping, line_kind: Optional[str]) -> Optional[float]:
    """Pinnacle's margin-free chance of profit on this bet (config chance_of_profit.pinnacle_stand_in): P(win) +
    P(half win) of the uncorrected Pinnacle fit (uncorrected_p_*, the fit behind pinnacle_no_loss_probability); where
    that settlement is unavailable, pinnacle_no_loss_probability on lines that can't push (half and quarter lines,
    wins, double chance); None on a whole line without it."""
    mass = settlement_mass([row.get('uncorrected_p_' + k) for k in KINDS])
    if mass is not None:
        return profit_chance(mass)
    if line_kind in ('half', 'quarter'):
        return _probability(row.get('pinnacle_no_loss_probability'))
    return None


def offer_row(record: Mapping, config: Mapping, clock, by_fixture: Mapping, fits: Dict) -> Dict[str, object]:
    """One decision row as the new master sees it, before selection: its identity, both lists' nominations, both
    views (classify on its exact line and price), its timing check and whether it is executable. `clock` is
    run_clock(), `by_fixture` forecasts() and `fits` a cache shared across a run's rows. reconcile builds every
    nominated row with this function; the readable league reports call it on every Pinnacle offer (display only),
    so the two can't differ."""
    from master_selection import identity
    from cagey_sharpen import offer_line_type
    from performance_tracking import fixture_key
    price = _number(record.get('offered_decimal_odds'))
    cost = _number(record.get('per_stake_cost')) or 0.
    research, research_reason = research_view(record)
    cagey, cagey_reason = cagey_view(record)
    blocked = executable(record, config)
    if price is None or price <= 1:
        research = cagey = None
        research_reason = cagey_reason = 'no valid offered price'
    kind = offer_line_type(record.get('market'), record.get('handicap_line'))
    row = {k: record.get(k) for k in [*IDENTITY_COLUMNS, *FIT_COLUMNS]}
    row.update(in_value_shortlist=record.get('decision') == 'SHORTLISTED',
               in_cagey_tier=record.get('cagey_tier_decision') == 'SHORTLISTED')
    european = record.get('league') in set(config['european']['leagues'])
    model = record.get('research_model')
    model = model if isinstance(model, str) else None  # set only for rows priced through the research view
    view_no_loss = None
    if model is not None and research is not None:
        from research_no_loss_live import view_no_loss as calibrated_view
        view_no_loss = calibrated_view(record)
    row.update(classify(research, cagey, price or 0., cost, *pinnacle_reference(record), european=european,
                        config=config, research_reason=research_reason, cagey_reason=cagey_reason,
                        pinnacle_profit=pinnacle_profit(record, kind), line_kind=kind, research_no_loss=view_no_loss))
    if model is not None:  # C6's classification beside C6S2's (raw columns only; nothing reads them to decide)
        c6 = settlement_mass([record.get('c6_research_p_' + k) for k in KINDS]) if research is not None else None
        c6_view = classify(c6, cagey, price or 0., cost, *pinnacle_reference(record), european=european,
                           config=config, pinnacle_profit=pinnacle_profit(record, kind), line_kind=kind)
        row.update(research_model=model, c6_research_no_loss_probability=c6_view['research_no_loss_probability'],
                   c6_gap_points=c6_view['gap_points'], c6_gap_check=c6_view['gap_check'],
                   c6_both_agree=c6_view['both_agree'], c6_inspection_flag=c6_view['inspection_flag'])
    late = timing(record, clock, by_fixture.get(identity(record)), row.get('probability_source'), fits)
    row['timing_check'] = late or 'ok'
    if blocked is None and late is not None:
        blocked = f'timing: {late}'
    row.update(new_master_executable=blocked is None, _match=fixture_key(record))
    if blocked is not None:
        row['new_master_reason'] = blocked
    return row


# ---------------------------------------------------------------------------
# Research-fill floor (Paul, 15 Dec 2026, a direct release; docs/plan.md Decisions, "Master fill policy (b)"): the
# research (value) list may fill a master slot only when the market no-loss on that same line is at least the floor
# (master_shortlist_config.json research_fill.min_market_no_loss, 0.75): the figure the master ranks by
# (ranking_no_loss_probability: the cagey tier's no-loss where it has a view, otherwise Pinnacle's margin-free), else
# the cagey column. A value-only nomination below it (or with no market figure) is not nominated, so no step draws on
# it and its slot stays empty if nothing else qualifies (RESEARCH_FILL_REASON). Cagey-tier nominations are untouched.
# One floor for every league. Runs record it (summary research_fill, column RESEARCH_FILL_COLUMN) and replay with it;
# without it (None) the selection and columns are exactly as before. PR #328 policy (b).
# ---------------------------------------------------------------------------

RESEARCH_FILL_VERSION = 'master-research-fill-market-no-loss-v1'
RESEARCH_FILL_REASON = 'research fill refused: market no-loss on this line below the research-fill floor'
RESEARCH_FILL_COLUMN = 'new_master_research_fill_floor'
_FILL_REFUSED = '_research_fill_refused'


def research_only(row: Mapping) -> bool:
    """Nominated by the research (value) list and not by the cagey tier: a research fill if picked."""
    return bool(row.get('in_value_shortlist') is True or str(row.get('in_value_shortlist')) == 'True') and not (
        row.get('in_cagey_tier') is True or str(row.get('in_cagey_tier')) == 'True')


def market_no_loss(row: Mapping) -> Optional[float]:
    """The line's market no-loss as the master reads it: ranking_no_loss_probability, else the cagey column."""
    for column in ('ranking_no_loss_probability', 'cagey_no_loss_probability'):
        value = _number(row.get(column))
        if value is not None:
            return value
    return None


def research_fill(rows: List[Dict[str, object]], floor: float, prefix: str = 'new_master') -> int:
    """Withdraw the nomination of every research-only offer whose market no-loss is below `floor` (or missing);
    returns how many. Mutates `rows`."""
    refused = 0
    for row in rows:
        if not research_only(row) or row.get(f'{prefix}_nominated', True) is False:
            continue
        value = market_no_loss(row)
        if value is not None and value + TOLERANCE >= floor:
            continue
        row.update({f'{prefix}_nominated': False, _FILL_REFUSED: True})
        refused += 1
    return refused


def research_fill_summary(frame: pd.DataFrame, floor: float) -> Dict[str, object]:
    """The research-fill section of a run's master summary."""
    reasons = frame.new_master_reason if 'new_master_reason' in frame else pd.Series(dtype=object)
    ranked = frame.loc[frame.new_master_decision.eq('SHORTLISTED')] if 'new_master_decision' in frame else frame
    fills = sum(research_only(r) for r in ranked.astype(object).where(ranked.notna(), None).to_dict('records'))
    return {'version': RESEARCH_FILL_VERSION, 'min_market_no_loss': floor,
            'rule': 'The research list may fill a master slot only when the market no-loss on that same line (the '
                    'cagey tier\'s where it has a view, otherwise Pinnacle\'s margin-free: the figure the master ranks '
                    'by) is at least the floor; otherwise the slot stays empty. Cagey-tier picks are unchanged.',
            'refused_offers': int(reasons.eq(RESEARCH_FILL_REASON).sum()), 'research_fills': int(fills)}


# ---------------------------------------------------------------------------
# Home preference (Paul, 19 Dec 2026, a direct change; docs/plan.md Decisions, "Home preference"): a home-side pick
# takes an away-side pick's place when it passes every existing check (step 1: safe, nominated, executable) and its
# market no-loss chance is no more than `max_no_loss_behind` (0.02, 2 points) below the away pick's. It applies to
# every Asian handicap line, plus and minus, to each match's choice of offer and to the ranking of the matches, in
# every league and in UCL/UEL ties. It is not forced: a safer away pick keeps its place, and away picks fill every
# place home picks don't take. Runs record it (summary home_preference, HOME_PREFERENCE_COLUMNS last) and replay under
# it (master_shortlist.recorded_home_preference); none recorded: no preference, so earlier runs replay byte for byte.
# ---------------------------------------------------------------------------

HOME_PREFERENCE_VERSION = 'master-home-preference-v1'
HOME_PREFERENCE_COLUMN, HOME_PREFERRED_COLUMN = 'new_master_home_preference', 'new_master_home_preferred'
HOME_PREFERENCE_COLUMNS = [HOME_PREFERENCE_COLUMN, HOME_PREFERRED_COLUMN]


def _pick_keys(rows: List[Dict[str, object]], prefix: str = 'new_master') -> set:
    return {(row['_match'], _offer_key(row)) for row in rows if row.get(f'{prefix}_decision') == 'SHORTLISTED'}


def mark_home_preferred(rows: List[Dict[str, object]], without: List[Dict[str, object]],
                        prefix: str = 'new_master') -> int:
    """HOME_PREFERRED_COLUMN on every row: True on a pick that is on the list only because of the home preference
    (`without`: the same rows selected without it), False on every other row; returns how many. Mutates `rows`."""
    before = _pick_keys(without, prefix)
    moved = 0
    for row in rows:
        row[HOME_PREFERRED_COLUMN] = bool(row.get(f'{prefix}_decision') == 'SHORTLISTED'
                                          and (row['_match'], _offer_key(row)) not in before)
        moved += row[HOME_PREFERRED_COLUMN]
    return moved


def home_preference_summary(frame: pd.DataFrame, margin: float) -> Dict[str, object]:
    """The home-preference section of a run's master summary."""
    ranked = frame.loc[frame.new_master_decision.eq('SHORTLISTED')] if 'new_master_decision' in frame else frame
    records = ranked.astype(object).where(ranked.notna(), None).to_dict('records')
    home = sum(home_side(r) for r in records)
    preferred = (int(ranked[HOME_PREFERRED_COLUMN].eq(True).sum()) if HOME_PREFERRED_COLUMN in ranked else 0)
    return {'version': HOME_PREFERENCE_VERSION, 'max_no_loss_behind': float(margin),
            'rule': 'A home-side Asian handicap pick (any line, plus or minus) goes ahead of an away-side pick when it '
                    'passes every existing check and its market no-loss (the figure the master ranks by) is at most '
                    f'{100 * float(margin):g} points below the away pick\'s, both for each match\'s choice of offer '
                    'and for the ranking of the matches; otherwise the safer pick keeps its place, and away picks '
                    'fill every place home picks do not take. Fill steps 2 and 3 are unchanged.',
            'home_picks': int(home), 'away_picks': int(len(records) - home), 'picks_by_preference': preferred}



# ---------------------------------------------------------------------------
# Price-drift skip (Paul, 19 Dec 2026, a direct change; docs/plan.md Decisions, "Safety changes"; off since 22 Dec 2026,
# "No price-drift skip, no fill below 0.75", so it only replays the runs that recorded it): a nomination from
# either list (cagey tier or research list) is withdrawn before select() when its Pinnacle margin-free chance moved
# against the bet by at least `max_points_against` (0.5 point since 20 Dec 2026, 1 point before) between its earliest
# recorded price and this run's selection: the line history's opening price (line_history.py), else the earliest
# archived forecast snapshot, as the Heads-up's price fact reads it (master_heads_up.price_move from the run's frozen
# heads-up inputs, which hold every nominated offer). An offer without both prices is never withdrawn. Graded master picks of 30 Nov to 18 Dec 2026 that
# had drifted against by a point or more lost 31% of the time, the rest 11%, in both halves of the period. Runs record
# it (summary price_drift, PRICE_DRIFT_COLUMNS last of all: each nominated offer's move, and the limit) and replay
# under it (master_shortlist.recorded_price_drift); none recorded: no skip, so earlier runs replay byte for byte.
# ---------------------------------------------------------------------------

PRICE_DRIFT_VERSION = 'master-price-drift-skip-v1'
PRICE_DRIFT_REASON = 'price drifted against the bet since its earliest recorded price (price-drift skip)'
PRICE_MOVE_COLUMN, PRICE_DRIFT_COLUMN = 'new_master_price_move_points', 'new_master_price_drift_limit'
PRICE_DRIFT_COLUMNS = [PRICE_MOVE_COLUMN, PRICE_DRIFT_COLUMN]
_DRIFT_REFUSED = '_price_drift_refused'


def drifted(move: Optional[float], limit: float) -> bool:
    """Whether a price move (points; negative: against the bet) reaches the skip: at least `limit` points against."""
    return move is not None and move <= -float(limit) + TOLERANCE


def price_drift(rows: List[Dict[str, object]], limit: float, heads_up: Optional[Mapping],
                prefix: str = 'new_master') -> int:
    """PRICE_MOVE_COLUMN on every row (from the run's frozen heads-up inputs; None without both prices), and the
    nomination of every row that drifted against the bet by at least `limit` points withdrawn; returns how many.
    Mutates `rows`."""
    import master_heads_up
    refused = 0
    for row in rows:
        row[PRICE_MOVE_COLUMN] = move = master_heads_up.price_move(row, heads_up)
        if row.get(f'{prefix}_nominated', True) is False or not drifted(move, limit):
            continue
        row.update({f'{prefix}_nominated': False, _DRIFT_REFUSED: True})
        refused += 1
    return refused


def price_drift_summary(frame: pd.DataFrame, limit: float) -> Dict[str, object]:
    """The price-drift section of a run's master summary."""
    reasons = frame.new_master_reason if 'new_master_reason' in frame else pd.Series(dtype=object)
    moves = pd.to_numeric(frame[PRICE_MOVE_COLUMN], errors='coerce') if PRICE_MOVE_COLUMN in frame else \
        pd.Series(dtype=float)
    return {'version': PRICE_DRIFT_VERSION, 'max_points_against': float(limit),
            'rule': 'A nomination from either list is withdrawn before the master is chosen when its Pinnacle '
                    'margin-free chance moved against the bet by at least '
                    f'{float(limit):g} point{"" if float(limit) == 1 else "s"} between its earliest recorded price '
                    '(the line history\'s opening, else the earliest archived snapshot) and this run; an offer '
                    'without both prices is kept.',
            'refused_offers': int(reasons.eq(PRICE_DRIFT_REASON).sum()),
            'offers_with_a_price_move': int(moves.notna().sum()),
            'offers_without_a_price_move': int(moves.isna().sum())}


# ---------------------------------------------------------------------------
# Research-gap skip (Paul, 20 Dec 2026, a direct change; docs/plan.md Decisions, "Research-gap skip and a half-point
# price-drift skip"): a nomination from either list is withdrawn before select() when the research view rates its
# line at least `min_points_above_cagey` (4) points safer than the cagey tier (gap_points, the same gap as the
# 'research too optimistic' label) while the cagey tier rates it safer than Pinnacle's margin-free price
# (cagey_no_loss_probability above pinnacle_no_loss_probability). An offer without all three figures is kept. Master
# picks of 20 Nov to 19 Dec 2026 like this lost 13 of 40 (7 of 21 before 5 Dec, 6 of 19 from 5 Dec), the rest about
# 1 in 7. Runs record it (summary research_gap, RESEARCH_GAP_COLUMN after everything) and replay under it
# (master_shortlist.recorded_research_gap); none recorded: no skip, so earlier runs replay byte for byte.
# ---------------------------------------------------------------------------

RESEARCH_GAP_VERSION = 'master-research-gap-skip-v1'
RESEARCH_GAP_REASON = ('research view far above the cagey tier while the cagey tier is above Pinnacle '
                       '(research-gap skip)')
RESEARCH_GAP_COLUMN = 'new_master_research_gap_limit'
_GAP_REFUSED = '_research_gap_refused'


def research_gap_flagged(row: Mapping, min_points: float) -> bool:
    """Whether the research-gap skip withdraws the offer: research at least `min_points` points above the cagey tier
    (gap_points) and the cagey no-loss above Pinnacle's margin-free one on the same line; False without all three."""
    gap = _number(row.get('gap_points'))
    cagey, pinnacle = _number(row.get('cagey_no_loss_probability')), _number(row.get('pinnacle_no_loss_probability'))
    return (gap is not None and cagey is not None and pinnacle is not None
            and gap + TOLERANCE >= float(min_points) and cagey > pinnacle + TOLERANCE)


def research_gap(rows: List[Dict[str, object]], min_points: float, prefix: str = 'new_master') -> int:
    """Withdraw the nomination of every offer research_gap_flagged; returns how many. Mutates `rows`."""
    refused = 0
    for row in rows:
        if row.get(f'{prefix}_nominated', True) is False or not research_gap_flagged(row, min_points):
            continue
        row.update({f'{prefix}_nominated': False, _GAP_REFUSED: True})
        refused += 1
    return refused


def research_gap_summary(frame: pd.DataFrame, min_points: float) -> Dict[str, object]:
    """The research-gap section of a run's master summary."""
    reasons = frame.new_master_reason if 'new_master_reason' in frame else pd.Series(dtype=object)
    return {'version': RESEARCH_GAP_VERSION, 'min_points_above_cagey': float(min_points),
            'rule': 'A nomination from either list is withdrawn before the master is chosen when the research view '
                    f'rates its line at least {float(min_points):g} points safer than the cagey tier while the cagey '
                    'tier rates it safer than Pinnacle\'s margin-free price; an offer without all three figures is '
                    'kept.',
            'refused_offers': int(reasons.eq(RESEARCH_GAP_REASON).sum())}


# ---------------------------------------------------------------------------
# Fill floor (Paul, 22 Dec 2026, a direct change; docs/plan.md Decisions, "No price-drift skip, no fill below 0.75"):
# no step of select() fills a place with an offer whose market no-loss (ranking_no_loss_probability, the figure the
# master ranks by) is below `min_market_no_loss` (0.75, step 1's own bar), so steps 2 and 3 add nothing and a list
# short of 15 safe picks stays short. Runs record it (summary fill_floor, FILL_FLOOR_COLUMN after everything) and
# replay under it (master_shortlist.recorded_fill_floor); none recorded: the fill as before, so earlier runs replay
# byte for byte.
# ---------------------------------------------------------------------------

FILL_FLOOR_VERSION = 'master-fill-floor-v1'
FILL_FLOOR_COLUMN = 'new_master_fill_floor'


def matches_below_the_floor(frame: pd.DataFrame) -> int:
    """The matches the fill floor kept off the list: a nominated, executable offer with a market view, none of them at
    or above the floor (left out, and the match a candidate in no step). `frame`: a master file's rows, selected under
    the floor."""
    from performance_tracking import fixture_key
    if not len(frame):
        return 0
    keys = pd.Series([fixture_key(r) for r in frame.astype(object).where(frame.notna(), None).to_dict('records')],
                     index=frame.index)
    left = (frame.new_master_decision.eq('LEFT_OUT')
            & pd.to_numeric(frame.ranking_no_loss_probability, errors='coerce').notna()
            & pd.to_numeric(frame.ranking_profit_probability, errors='coerce').notna())
    return len(set(keys[left]) - set(keys[frame.new_master_step.notna()]))


def fill_floor_summary(frame: pd.DataFrame, floor: float) -> Dict[str, object]:
    """The fill-floor section of a run's master summary."""
    return {'version': FILL_FLOOR_VERSION, 'min_market_no_loss': float(floor),
            'rule': 'No place is filled with a pick whose market no-loss (the figure the master ranks by) is below '
                    f'{float(floor):.2f}: a list short of safe picks stays short.',
            'matches_below_the_floor': matches_below_the_floor(frame)}


def reconcile(decisions: pd.DataFrame, live_master: Optional[pd.DataFrame] = None,
              config: Optional[Mapping] = None, predictions: Optional[pd.DataFrame] = None,
              generated_at_utc=None, version: Optional[str] = None,
              ratio: Optional[Mapping] = None, ah_only: bool = False,
              research_fill_floor: Optional[float] = None,
              home_margin: Optional[float] = None, price_drift_limit: Optional[float] = None,
              heads_up: Optional[Mapping] = None, research_gap_points: Optional[float] = None,
              fill_floor: Optional[float] = None) -> pd.DataFrame:
    """The new master of one run: every nominated offer with both views, its timing check, gap check, group, tier
    and decision.

    Reads the run's decision rows and, for the quote timing of each row's reference, the run's forecasts
    (`predictions`; without them no reference can be timed, so no row with a market view is eligible) at the run's
    generation clock (`generated_at_utc`, else the rows' single evaluation clock). `live_master` (the run's
    master_shortlist.csv frame) is used for the overlap columns only and never changes a group, a rank or a decision.
    `version` (default: the rule's) is what each row records in new_master_version; since the release the live
    master_shortlist.csv records master_shortlist.VERSION_NEW_LIVE, with the old master as `live_master`.
    `ratio`: the market ratio's rule (master_shortlist_config.json market_ratio_rule) when the ratio is on: picks by
    select_ratio and RATIO_COLUMNS last; None (the switch "off") is exactly the selection and columns before it.
    `ah_only` (the Asian-handicap-only master, since 14 Dec 2026): any nominated offer that is not an Asian handicap
    line is not executable (AH_ONLY_REASON) before select() runs; columns unchanged.
    `research_fill_floor` (since 15 Dec 2026): research-only nominations below the floor are withdrawn before select()
    (research_fill); columns unchanged (the live master appends RESEARCH_FILL_COLUMN last). None: exactly as before.
    `home_margin` (the home preference, since 19 Dec 2026): select() with it, and HOME_PREFERRED_COLUMN last (the
    live master then appends HOME_PREFERENCE_COLUMNS last of all). None: exactly as before.
    `price_drift_limit` (the price-drift skip, since 19 Dec 2026) with `heads_up` (the run's frozen heads-up inputs):
    nominations that drifted against the bet by at least the limit are withdrawn before select() (price_drift), and
    PRICE_MOVE_COLUMN last (the live master then appends PRICE_DRIFT_COLUMNS after everything). None: exactly as before.
    `research_gap_points` (the research-gap skip, since 20 Dec 2026): nominations research_gap_flagged are withdrawn
    before select() (research_gap), after the price-drift skip; columns unchanged (the live master appends
    RESEARCH_GAP_COLUMN after everything). None: exactly as before.
    `fill_floor` (the fill floor, since 22 Dec 2026): select() fills no place below it; columns unchanged (the live
    master appends FILL_FLOOR_COLUMN after everything). None: exactly as before.
    """
    if ratio is not None and ah_only:
        raise ValueError('The market ratio and the Asian-handicap-only master exclude each other')
    config = config or load_config()
    records = pool(decisions)
    clock = run_clock(_records(decisions), generated_at_utc)
    by_fixture, fits = forecasts(predictions), {}
    rows = [offer_row(record, config, clock, by_fixture, fits) for record in records]
    if ah_only:
        asian_handicap_only(rows)
    if research_fill_floor is not None:
        research_fill(rows, float(research_fill_floor))
    if price_drift_limit is not None:
        price_drift(rows, float(price_drift_limit), heads_up)
    if research_gap_points is not None:
        research_gap(rows, float(research_gap_points))
    if home_margin is not None and ratio is not None:
        raise ValueError('The home preference runs on the fill rule, not the market ratio')
    if fill_floor is not None and ratio is not None:
        raise ValueError('The fill floor runs on the fill rule, not the market ratio')
    if ratio is None:
        without = [dict(row) for row in rows] if home_margin is not None else None
        select(rows, int(config['target_fixtures']), fill_min_no_loss=float(config['fill']['step_2_min_no_loss']),
               home_margin=home_margin, fill_floor=fill_floor)
        if without is not None:
            select(without, int(config['target_fixtures']),
                   fill_min_no_loss=float(config['fill']['step_2_min_no_loss']), fill_floor=fill_floor)
            mark_home_preferred(rows, without)
    else:
        select_ratio(rows, ratio, fill_min_no_loss=float(config['fill']['step_2_min_no_loss']))
    wanted = columns_for(has_fit_columns(decisions), ratio is not None, has_view_columns(decisions))
    if home_margin is not None:
        wanted = [*wanted, HOME_PREFERRED_COLUMN]
    if price_drift_limit is not None:
        wanted = [*wanted, PRICE_MOVE_COLUMN]
    frame = pd.DataFrame(rows, columns=[*wanted, '_match'])
    frame['new_master_version'] = version or config['version']
    frame = overlap(frame, live_master)
    order = frame.assign(_rank=pd.to_numeric(frame.new_master_rank, errors='coerce'),
                         _dec=frame.new_master_decision.map({d: i for i, d in enumerate(DECISIONS)}),
                         _grp=frame.new_master_group.map({g: i for i, g in enumerate(GROUPS)}),
                         _nl=-pd.to_numeric(frame.ranking_no_loss_probability, errors='coerce'))
    order = order.sort_values(['_rank', '_dec', '_grp', '_nl', 'kickoff_utc', 'league', 'home_team', 'away_team',
                               'market'], na_position='last', kind='stable')
    return order.reindex(columns=wanted).reset_index(drop=True)


def stable_order(frame: pd.DataFrame) -> pd.DataFrame:
    """reconcile's row order with the ranking no-loss chance rounded to 9 decimals (as select's tie keys), then the
    full offer identity: rows whose chances are equal in theory (e.g. Home win and AH Home -1.00) keep one order on
    every platform instead of one decided by floating-point noise. Ranks, tiers and decisions are unchanged; only the
    order of the file's rows can differ from reconcile's. Used for the live master (master_shortlist.new_live)."""
    if frame.empty:
        return frame.reset_index(drop=True)
    order = frame.assign(_rank=pd.to_numeric(frame.new_master_rank, errors='coerce'),
                         _dec=frame.new_master_decision.map({d: i for i, d in enumerate(DECISIONS)}),
                         _grp=frame.new_master_group.map({g: i for i, g in enumerate(GROUPS)}),
                         _nl=-pd.to_numeric(frame.ranking_no_loss_probability, errors='coerce').round(9),
                         _line=pd.to_numeric(frame.handicap_line, errors='coerce'),
                         _odds=pd.to_numeric(frame.offered_decimal_odds, errors='coerce'))
    keys = ['_rank', '_dec', '_grp', '_nl', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market',
            'handicap_side', '_line', '_odds', 'bookmaker', 'offered_last_update_utc']
    order = order.sort_values(keys, na_position='last', kind='stable')
    return order.drop(columns=['_rank', '_dec', '_grp', '_nl', '_line', '_odds']).reset_index(drop=True)


def _offer_key(row: Mapping) -> tuple:
    line = _number(row.get('handicap_line'))
    return (str(row.get('market') or ''), str(row.get('handicap_side') or ''),
            None if line is None else round(line, 4), round(_number(row.get('offered_decimal_odds')) or 0., 6))


def overlap(frame: pd.DataFrame, live_master: Optional[pd.DataFrame]) -> pd.DataFrame:
    from performance_tracking import fixture_key
    frame = frame.copy()
    frame['in_live_master'], frame['live_master_rank'], frame['live_master_same_offer'] = False, None, False
    if live_master is None or live_master.empty or frame.empty:
        return frame.drop(columns=['_match'], errors='ignore')
    live = {}
    for r in live_master.astype(object).where(live_master.notna(), None).to_dict('records'):
        live[fixture_key(r)] = (r.get('master_rank'), _offer_key(r))
    hits = [live.get(m) for m in frame['_match']]
    frame['in_live_master'] = [h is not None for h in hits]
    frame['live_master_rank'] = [h[0] if h else None for h in hits]
    frame['live_master_same_offer'] = [bool(h) and h[1] == _offer_key(r)
                                       for h, r in zip(hits, frame.to_dict('records'))]
    return frame.drop(columns=['_match'])


INSPECTION_FIELDS = ('new_master_rank', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market_to_bet',
                     'offered_decimal_odds', 'research_no_loss_probability', 'cagey_no_loss_probability', 'gap_points',
                     'new_master_labels')


def summary(frame: pd.DataFrame, live_master: Optional[pd.DataFrame] = None, config: Optional[Mapping] = None,
            generated_at_utc: Optional[str] = None, top: int = 15,
            ratio: Optional[Mapping] = None, ah_only: bool = False,
            research_fill_floor: Optional[float] = None,
            home_margin: Optional[float] = None, price_drift_limit: Optional[float] = None,
            research_gap_points: Optional[float] = None, fill_floor: Optional[float] = None) -> Dict[str, object]:
    """Counts of included and left-out offers, labels and flags, the "For inspection" section (ranked picks the
    research view strongly disputes, with p_r, p_c and g) and overlap with the live master. Counts are over the
    executable (Pinnacle, native market, odds window) offers; others are counted apart. `ratio` (the market ratio's
    rule, when it is on) adds its section, market_ratio (ratio_summary); None leaves the summary exactly as before."""
    from performance_tracking import fixture_key
    config = config or load_config()
    ranked = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
    listed = frame.loc[~frame.new_master_decision.eq('NOT_EXECUTABLE')]
    offers = listed  # nominated, executable (as #172; rule v4: the only offers any step draws from)
    keys = lambda f: {fixture_key(r) for r in f.astype(object).where(f.notna(), None).to_dict('records')}
    viewed = listed.loc[pd.to_numeric(listed.ranking_no_loss_probability, errors='coerce').notna()
                        & pd.to_numeric(listed.ranking_profit_probability, errors='coerce').notna()]
    nominated_keys = keys(frame) if len(frame) else set()
    executable_keys = keys(listed) if len(listed) else set()
    viewed_keys = keys(viewed) if len(viewed) else set()
    target = int(config['target_fixtures'])
    timed = frame['timing_check'].fillna('ok') if 'timing_check' in frame else pd.Series('ok', index=frame.index)
    blocked_by_timing = frame.loc[timed.ne('ok')]
    timed_out_keys = (keys(blocked_by_timing) if len(blocked_by_timing) else set()) - executable_keys
    live = live_master if live_master is not None else pd.DataFrame()
    live_keys, ranked_keys = (keys(live) if len(live) else set()), keys(ranked) if len(ranked) else set()
    count = lambda f, column, names: {n: int(f[column].eq(n).sum()) for n in names}
    labels = lambda f: {text: int(f[column].eq(True).sum()) for column, text in LABELS}
    clean = lambda r, fields: {k: (None if pd.isna(r[k]) else r[k]) for k in fields}
    picks = [clean(r, ('new_master_rank', 'new_master_tier', 'kickoff_utc', 'league', 'home_team', 'away_team',
                       'market_to_bet', 'offered_decimal_odds', 'cagey_no_loss_probability',
                       'ranking_no_loss_probability', 'ranking_profit_probability', 'probability_source',
                       'research_no_loss_probability', 'gap_points', 'research_expected_return', 'market_price',
                       'new_master_labels', 'in_live_master', 'live_master_same_offer'))
             for r in ranked.head(top).to_dict('records')]
    flag = config['inspection_flag']
    sharpening = config['cagey_sharpening']
    out = {
        'version': config['version'], 'status': config['status'], 'generated_at_utc': generated_at_utc,
        'config_sha256': hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
        'target_fixtures': int(config['target_fixtures']), 'ranked_fixtures': int(len(ranked)),
        'shortfall': max(0, target - int(len(ranked))),
        'nominated_fixtures': len(nominated_keys),
        'nominated_executable_fixtures': len(executable_keys),
        'fixtures_with_market_view': len(viewed_keys),
        'fixtures_without_market_view': len(executable_keys - viewed_keys),
        'short_reason': (None if len(ranked) >= target else
                         f'nominations cover fewer than {target} matches' if len(nominated_keys) < target else
                         f'nominations cover {len(nominated_keys)} matches but only {len(viewed_keys)} with an '
                         f'eligible offer (execution and timing checks) that has a market view'),
        'timing_check': {
            'rule': f"the live master's: one generation clock; offer and ranking reference quoted 0-"
                    f"{MAX_AGE_MINUTES} minutes before evaluation (none after it); reference inputs and offer at most "
                    f"{SYNC_SECONDS // 60} minutes apart",
            'ineligible_offers': int(timed.ne('ok').sum()),
            'by_reason': {reason: int(timed.eq(reason).sum()) for reason in TIMING_REASONS},
            'fixtures_losing_every_eligible_offer': len(timed_out_keys)},
        'picks_by_tier': count(ranked, 'new_master_tier', TIERS),
        'fill_candidates': {f'step_{n}': int(listed.new_master_step.eq(n).sum()) for n in (1, 2, 3)},
        'probabilities': ('sharpened cagey probabilities' if sharpening['use_sharpened']
                          else 'current cagey probabilities') + f" ({sharpening['version']}: {sharpening['status']})",
        'nominated_offers': int(len(frame)),
        'not_executable_offers': int(len(frame) - len(listed)), 'offers': int(len(offers)),
        'matches_with_a_pick_or_candidate': int(listed.loc[listed.new_master_step.notna(),
                                                           ['league', 'home_team', 'away_team', 'kickoff_utc']]
                                                .drop_duplicates().shape[0]),
        'matches': int(offers[['league', 'home_team', 'away_team', 'kickoff_utc']].drop_duplicates().shape[0])
        if len(offers) else 0,
        'offers_by_group': count(offers, 'new_master_group', GROUPS),
        'gap_checks': count(offers, 'gap_check', GAP_CHECKS),
        'left_out_by_reason': count(offers, 'left_out_reason', LEFT_OUT_REASONS),
        'labels_offers': labels(offers),
        'labels_ranked': labels(ranked),
        'decisions': count(frame, 'new_master_decision', DECISIONS),
        'european_offers': int(offers.unvalidated_view.eq(True).sum()),
        'european_ranked': int(ranked.unvalidated_view.eq(True).sum()),
        'for_inspection': {
            'rule': f"research strongly disagrees: g <= {flag['max_gap_points']:+.1f} points and cagey no-loss "
                    f">= {flag['min_cagey_no_loss']:.2f}; the bet keeps its place (the flag never removes or "
                    f"reorders a bet)",
            'flagged_offers': int(offers.inspection_flag.eq(True).sum()),
            'picks': [clean(r, INSPECTION_FIELDS) for r in ranked.loc[ranked.inspection_flag.eq(True)]
                      .to_dict('records')]},
        'overlap_with_live_master': {
            'live_master_fixtures': len(live_keys), 'new_master_fixtures': len(ranked_keys),
            'same_fixture': len(live_keys & ranked_keys),
            'same_offer': int(ranked.live_master_same_offer.eq(True).sum()),
            'live_only': len(live_keys - ranked_keys), 'new_only': len(ranked_keys - live_keys)},
        'top_picks': picks,
        'note': 'Shadow only: master_shortlist.csv, every probability, pick and stake are unchanged.'}
    if ratio is not None:
        out['market_ratio'] = ratio_summary(frame, ratio)
    if ah_only:
        out['asian_handicap_only'] = ah_only_summary(frame)
    if research_fill_floor is not None:
        out['research_fill'] = research_fill_summary(frame, float(research_fill_floor))
    if home_margin is not None:
        out['home_preference'] = home_preference_summary(frame, float(home_margin))
    if price_drift_limit is not None:
        out['price_drift'] = price_drift_summary(frame, float(price_drift_limit))
    if research_gap_points is not None:
        out['research_gap'] = research_gap_summary(frame, float(research_gap_points))
    if fill_floor is not None:
        out['fill_floor'] = section = fill_floor_summary(frame, float(fill_floor))
        below = section['matches_below_the_floor']
        if len(ranked) < target and below:  # the floor kept the list short, on top of too few matches with a view
            reasons = [out['short_reason']] if len(viewed_keys) < target else []
            out['short_reason'] = '; '.join([*reasons, f"{below} match{'' if below == 1 else 'es'} had no offer at "
                                             f'{float(fill_floor):.0%} market no-loss or above, and the list is not '
                                             'filled below that'])
    return out


def write_shadow(decisions: pd.DataFrame, out_dir, live_master: Optional[pd.DataFrame] = None,
                 generated_at_utc: Optional[str] = None, predictions: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Write the new master CSV and its summary beside master_shortlist.csv. Never touches the live files."""
    config = load_config()
    frame = reconcile(decisions, live_master, config, predictions, generated_at_utc)
    for name in SUPERSEDED_FILES:
        (Path(out_dir) / name).unlink(missing_ok=True)
    frame.to_csv(Path(out_dir) / config['file'], index=False)
    (Path(out_dir) / config['summary_file']).write_text(
        json.dumps(summary(frame, live_master, config, generated_at_utc), indent=2, default=str) + '\n',
        encoding='utf-8')
    return frame


# #170's shadow files: removed wherever a run writes or clears the new master (one shadow list only).
SUPERSEDED_FILES = ('master_shortlist_reconciled.csv', 'master_shortlist_reconciled_summary.json')


def remove_shadow(out_dir) -> None:
    config = load_config()
    for name in (config['file'], config['summary_file'], *SUPERSEDED_FILES):
        (Path(out_dir) / name).unlink(missing_ok=True)
