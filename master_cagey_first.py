"""Cagey-first master (rule master-cagey-first-v1; Paul, 30 Nov 2026; docs/plan.md, Phase 4e). OFFLINE CANDIDATE.

Nothing live reads this module: master_shortlist.csv, both shortlists, every probability, pick and stake are
unchanged. It is replayed against today's master (master-new-fill-rule-v4) by scripts/master_cagey_first_report.py
on development and validation (holdout never read); release is Paul's decision after that report.

The rule (master_cagey_first_config.json):
  * Pool: every executable Pinnacle offer the cagey tier can score (all AH lines, Home/Away win, DC 1X/X2, odds
    above 1.20 and up to 2.00, today's timing checks), nominated by a list or not. Screens are tags only.
  * Best line per match: highest cagey no-loss (win + half win + push), then cagey profit chance (win + half win),
    then price. Matches ranked the same way; 'safe' at no-loss >= 0.75, 'fill' below; fill until the target or until
    every cagey-scored match is used. No edge gate, no below-fair exclusion (shown only).
  * Research fill, last resort: only matches where the cagey tier has no view on any offer, only after every
    cagey-scored match is placed, research no-loss >= 0.70 on the exact bet, ranked below every cagey pick.
  * Research on cagey picks: labels only ('agrees' / 'disagrees', a flag at 8+ points below); it never adds,
    removes or reorders a pick. No Pinnacle stand-in picks.
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import numpy as np
import pandas as pd

import market_screens
import master_reconciliation as mr

CONFIG = Path(__file__).with_name('master_cagey_first_config.json')
VERSION = 'master-cagey-first-v1'
PREFIX = 'cagey_first'
TIER_SAFE, TIER_FILL = 'safe', 'fill'
DECISIONS = ('SHORTLISTED', 'BEYOND_TARGET', 'NOT_SELECTED', 'LEFT_OUT', 'NOT_EXECUTABLE')
TOLERANCE = 1e-9
# The cagey tier's data-quality guard (cagey_market_basis.annotate): an offer far above Pinnacle's own fair price is
# more likely a bad quote than a bet, so it is not executable here either.
PRICE_GUARD = 'offered price above 1.15 x'
ASSESSMENT_COLUMNS = ['cagey_no_loss_probability', 'cagey_profit_probability', 'cagey_expected_return',
                      'cagey_fair_odds', 'cagey_price_label', 'cagey_missing_reason',
                      'research_no_loss_probability', 'research_profit_probability', 'research_expected_return',
                      'research_missing_reason', 'gap_points', 'research_check', 'research_warning']
SELECTION_COLUMNS = [f'{PREFIX}_{k}' for k in ('rank', 'tier', 'decision', 'reason', 'executable')]
IDENTITY_COLUMNS = ['kickoff_utc', 'league', 'home_team', 'away_team', 'fixture_id', 'market', 'market_to_bet',
                    'handicap_side', 'handicap_line', 'bookmaker', 'offered_decimal_odds', 'offered_last_update_utc',
                    'source_market', 'per_stake_cost', 'evaluated_at_utc', 'in_value_shortlist', 'in_cagey_tier']
COLUMNS = [*SELECTION_COLUMNS, *IDENTITY_COLUMNS, *ASSESSMENT_COLUMNS, 'screen_tags', 'timing_check',
           f'{PREFIX}_version']


def load_config(path: Optional[Path] = None) -> Dict[str, object]:
    config = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if config.get('version') != VERSION:
        raise ValueError('Unknown cagey-first master rule version')
    return config


def _number(value) -> Optional[float]:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) else None


def assess(research: Optional[np.ndarray], cagey: Optional[np.ndarray], price: float, cost: float,
           config: Mapping, research_reason: Optional[str] = None,
           cagey_reason: Optional[str] = None) -> Dict[str, object]:
    """Both views on one offer at its exact line and price. Only the cagey figures can ever rank a cagey pick; the
    research figures label it (and rank research fill only)."""
    out: Dict[str, object] = dict.fromkeys(ASSESSMENT_COLUMNS)
    out['research_warning'] = False
    labels, margin = config['research_labels'], config['price_label']['pinnacle_average_margin']
    if cagey is not None:
        c = mr.scored(cagey, price, cost)
        out.update(cagey_no_loss_probability=c['no_loss'], cagey_profit_probability=mr.profit_chance(cagey),
                   cagey_expected_return=c['expected_return'], cagey_fair_odds=c['fair_odds'],
                   cagey_price_label='fair' if price * (1 + margin) + TOLERANCE >= c['fair_odds'] else 'below fair')
    else:
        out['cagey_missing_reason'] = cagey_reason or 'cagey settlement probabilities unavailable'
    if research is not None:
        r = mr.scored(research, price, cost)
        out.update(research_no_loss_probability=r['no_loss'], research_profit_probability=mr.profit_chance(research),
                   research_expected_return=r['expected_return'])
    else:
        out['research_missing_reason'] = research_reason or 'research settlement probabilities unavailable'
    if cagey is not None and research is not None:
        g = 100 * (out['research_no_loss_probability'] - out['cagey_no_loss_probability'])
        out.update(gap_points=g,
                   research_check='agrees' if abs(g) < labels['agrees_max_abs_gap_points'] - TOLERANCE
                   else 'disagrees',
                   research_warning=bool(g - TOLERANCE <= labels['warning_max_gap_points']))
    return out


def _tail(row: Mapping) -> tuple:
    price = _number(row.get('offered_decimal_odds'))
    return (-price if price is not None else math.inf, str(row.get('kickoff_utc') or ''), str(row.get('league') or ''),
            str(row.get('home_team') or ''), str(row.get('away_team') or ''), str(row.get('market') or ''),
            str(row.get('handicap_side') or ''), _number(row.get('handicap_line')) or 0.)


def _key(row: Mapping, view: str) -> tuple:
    """Highest no-loss, then profit chance (both to 9 decimals, so equal chances by different paths tie), then
    higher price and the offer identity."""
    nl, profit = (_number(row.get(f'{view}_{k}_probability')) for k in ('no_loss', 'profit'))
    return (-round(nl, 9) if nl is not None else math.inf, -round(profit, 9) if profit is not None else math.inf,
            *_tail(row))


def select(rows: List[Dict[str, object]], config: Mapping, match_key: str = '_match') -> List[Dict[str, object]]:
    """The selection (one pick per match, at most target_fixtures). Mutates and returns `rows`.

    Reads only `<PREFIX>_executable`, the cagey figures (cagey picks) and, for matches with no cagey view on any
    offer, the research figures (research fill). Labels and flags are never read."""
    target = int(config['target_fixtures'])
    safe_floor = float(config['tiers']['safe_min_cagey_no_loss'])
    research_floor = float(config['research_fill']['min_research_no_loss'])
    rank, tier, decision, reason, executable = SELECTION_COLUMNS
    has_cagey = lambda r: _number(r.get('cagey_no_loss_probability')) is not None
    cagey_matches = {r[match_key] for r in rows if has_cagey(r)}
    best: Dict[object, Dict[str, object]] = {}
    for row in rows:
        row.update({rank: None, tier: None})
        if row.get(executable) is not False and has_cagey(row):
            current = best.get(row[match_key])
            if current is None or _key(row, 'cagey') < _key(current, 'cagey'):
                best[row[match_key]] = row
    fill: Dict[object, Dict[str, object]] = {}
    for row in rows:
        nl = _number(row.get('research_no_loss_probability'))
        if (row.get(executable) is not False and row[match_key] not in cagey_matches and nl is not None
                and nl + TOLERANCE >= research_floor):
            current = fill.get(row[match_key])
            if current is None or _key(row, 'research') < _key(current, 'research'):
                fill[row[match_key]] = row
    ordered = [(r, 'cagey') for r in sorted(best.values(), key=lambda r: _key(r, 'cagey'))]
    ordered += [(r, 'research') for r in sorted(fill.values(), key=lambda r: _key(r, 'research'))]
    chosen = set()
    for position, (row, view) in enumerate(ordered, start=1):
        chosen.add(id(row))
        if view == 'cagey':
            name = TIER_SAFE if row['cagey_no_loss_probability'] + TOLERANCE >= safe_floor else TIER_FILL
        else:
            name = config['research_fill']['label']
        if position <= target:
            row.update({rank: position, tier: name, decision: 'SHORTLISTED', reason: ''})
        else:
            row.update({tier: name, decision: 'BEYOND_TARGET', reason: f'beyond the {target}-match target'})
    for row in rows:
        if id(row) in chosen:
            continue
        if row.get(executable) is False:
            row.update({decision: 'NOT_EXECUTABLE', reason: row.get(reason) or 'not executable'})
        elif row[match_key] in best or row[match_key] in fill:
            row.update({decision: 'NOT_SELECTED', reason: 'another offer chosen for this match'})
        elif row[match_key] in cagey_matches:
            row.update({decision: 'LEFT_OUT', reason: 'no executable offer with a cagey view in this match'})
        else:
            row.update({decision: 'LEFT_OUT', reason: 'no cagey view and research no-loss below '
                        f'{research_floor:.2f} or unavailable'})
    return rows


def build(decisions: pd.DataFrame, predictions: Optional[pd.DataFrame] = None, generated_at_utc=None,
          config: Optional[Mapping] = None) -> pd.DataFrame:
    """The candidate list of one run from its decision rows: every offer with both views, screen tags, timing
    check and selection. `predictions` (the run's forecasts) supply the cagey inputs' quote stamps for the timing
    check, exactly as the live master reads them (master_reconciliation.timing); without them no cagey row is
    executable."""
    from performance_tracking import fixture_key
    config = config or load_config()
    records = mr._records(decisions)
    clock = mr.run_clock(records, generated_at_utc)
    by_fixture, fits = mr.forecasts(predictions), {}
    from master_selection import identity
    groups = defaultdict(list)
    for record in records:
        record['_match'] = fixture_key(record)
        groups[record['_match']].append(record)
    rows = []
    for record in records:
        price = _number(record.get('offered_decimal_odds'))
        cost = _number(record.get('per_stake_cost')) or 0.
        research, research_reason = mr.research_view(record)
        cagey, cagey_reason = mr.cagey_view(record)
        if price is None or price <= 1:
            research = cagey = None
            research_reason = cagey_reason = 'no valid offered price'
        row = {k: record.get(k) for k in IDENTITY_COLUMNS}
        row.update(in_value_shortlist=record.get('decision') == 'SHORTLISTED',
                   in_cagey_tier=record.get('cagey_tier_decision') == 'SHORTLISTED', _match=record['_match'])
        row.update(assess(research, cagey, price or 0., cost, config, research_reason, cagey_reason))
        prices = market_screens.fixture_prices(groups[record['_match']])
        row['screen_tags'] = ';'.join(market_screens.screen_tags(record, prices, config['screens']))
        blocked = mr.executable(record, config)
        if blocked is None and PRICE_GUARD in str(record.get('cagey_tier_reasons') or ''):
            blocked = 'suspected price error (cagey price guard)'
        late = mr.timing(record, clock, by_fixture.get(identity(record)), 'cagey' if cagey is not None else None,
                         fits)
        row['timing_check'] = late or 'ok'
        if blocked is None and late is not None:
            blocked = f'timing: {late}'
        row[f'{PREFIX}_executable'] = blocked is None
        if blocked is not None:
            row[f'{PREFIX}_reason'] = blocked
        rows.append(row)
    select(rows, config)
    frame = pd.DataFrame(rows, columns=[*COLUMNS, '_match'])
    frame[f'{PREFIX}_version'] = config['version']
    order = frame.assign(_rank=pd.to_numeric(frame[f'{PREFIX}_rank'], errors='coerce'),
                         _dec=frame[f'{PREFIX}_decision'].map({d: i for i, d in enumerate(DECISIONS)}),
                         _nl=-pd.to_numeric(frame.cagey_no_loss_probability, errors='coerce').round(9))
    order = order.sort_values(['_rank', '_dec', '_nl', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market'],
                              na_position='last', kind='stable')
    return order.reindex(columns=COLUMNS).reset_index(drop=True)
