"""Versioned 67% narrow-margin cagey selection across real quoted markets."""
import numpy as np
import pandas as pd

import shortlist_window

RULE = 'narrow-67-per-market-v3'
RULE_NO_GATE = 'corrected-no-loss-per-market-v4'
RULE_MARKET_BASIS = 'no-loss-market-reference-v5'
# v5 with the odds floor raised from 1.15 to 1.20 (Paul, 24 Nov 2026; docs/plan.md Phase 4d, Part 1). v5 stays for replay.
RULE_MARKET_BASIS_120 = 'no-loss-market-reference-120-200-v6'
# v6 with the odds ceiling lowered from 2.00 to 1.50 (Paul, 20 Dec 2026; docs/plan.md Decisions, "Odds capped at
# 1.50"). v6 stays for replay.
RULE_MARKET_BASIS_150 = 'no-loss-market-reference-120-150-v7'
MARKET_BASIS_RULES = (RULE_MARKET_BASIS, RULE_MARKET_BASIS_120, RULE_MARKET_BASIS_150)
EXPANDED_RULES = (RULE, RULE_NO_GATE, *MARKET_BASIS_RULES)
# Offered odds must be above the floor and at most the ceiling. Rules v3-v5 use 1.15 and every rule before v7 2.00.
ODDS_FLOOR = {RULE_MARKET_BASIS_120: 1.20, RULE_MARKET_BASIS_150: 1.20}
DEFAULT_ODDS_FLOOR = 1.15
MAX_ODDS = 2.0
ODDS_CEILING = {RULE_MARKET_BASIS_150: 1.50}


def odds_floor(rule) -> float:
    return ODDS_FLOOR.get(rule, DEFAULT_ODDS_FLOOR)


def odds_ceiling(rule) -> float:
    """The highest offered odds a cagey rule takes (inclusive): MAX_ODDS unless ODDS_CEILING says."""
    return ODDS_CEILING.get(rule, MAX_ODDS)
BASIS = 'pinnacle_cagey_corrected_matrix_v1'
MIN_NARROW = .67
COLUMNS = ['cagey_tier_rule', 'cagey_market_group', 'cagey_probability_basis']
KINDS = ('win', 'half_win', 'push', 'half_loss', 'loss')


def corrected_grid(context, matrix):
    """Preserve P(score | margin), replacing only margin mass with the correction.

    A margin-only correction does not identify a unique total-goals model. This
    explicit lift retains the original Pinnacle grid's within-margin structure.
    """
    matrix = np.asarray(matrix, float)
    if matrix.ndim != 2 or not np.isfinite(matrix).all() or (matrix < 0).any() or abs(matrix.sum()-1) > 1e-6:
        raise ValueError('Invalid Pinnacle score grid')
    delta = np.subtract.outer(np.arange(matrix.shape[0]), np.arange(matrix.shape[1]))
    corrected = np.zeros_like(matrix)
    for margin, probability in zip(context['margins'], context['probs']):
        mask = delta == margin
        old = matrix[mask].sum()
        if probability > 0 and old <= 0:
            raise ValueError('Corrected margin outside Pinnacle grid support')
        if old > 0:
            corrected[mask] = matrix[mask] * probability / old
    if not np.isfinite(corrected).all() or (corrected < 0).any() or abs(corrected.sum()-1) > 1e-6:
        raise ValueError('Invalid corrected score grid')
    return corrected


def columns(rule):
    if rule in (RULE_NO_GATE, *MARKET_BASIS_RULES):
        from narrow_support import COLUMNS as support_columns
        from cagey_market_basis import COLUMNS as basis_columns
        return [*COLUMNS, *support_columns, *(basis_columns if rule in MARKET_BASIS_RULES else [])]
    return list(COLUMNS)


def annotate(item, context, row, now, policy, cost, rule=RULE, pin=None, method='proportional', min_odds=None,
             max_odds=None):
    """`min_odds` (exclusive floor) and `max_odds` (inclusive ceiling) default to the rule's own (odds_floor,
    odds_ceiling); the market-basis rules pass theirs."""
    if rule in MARKET_BASIS_RULES:
        from cagey_market_basis import annotate as market_annotate
        return market_annotate(item,context,row,now,policy,cost,pin,method=method,rule=rule)
    if method != 'proportional':
        raise ValueError('Only the market-basis rule (v5) has a margin-removal method')
    import price_edge_cagey_shortlist as v28
    from quote_freshness import quote_is_fresh, quote_utc
    from quote_policy import usable_bookmaker
    from team_research import number
    from profit_shortlist import probabilities
    label = str(item.get('market') or '')
    group = v28.market_group(item, rule=v28.VALUE_RULE_LOCAL_RESEARCH)
    item.update(cagey_tier_rule=rule, cagey_market_group=group, cagey_probability_basis=BASIS,
                cagey_tier_decision='REJECTED', cagey_tier_reasons='', price_flag=None)
    reasons = []
    if not (label in ('Home win', 'Away win', 'Double Chance 1X', 'Double Chance X2', 'Double Chance 12', 'Over 1.5')
            or label.startswith('Asian Handicap ')):
        reasons.append('market outside cagey rule')
    kick, offer = quote_utc(row.get('kickoff_utc')), quote_utc(item.get('offered_last_update_utc'))
    if kick is None or not now+pd.Timedelta(minutes=20) <= kick <= now+pd.Timedelta(hours=shortlist_window.hours()):
        reasons.append(shortlist_window.rejection_reason())
    price = number(item.get('offered_decimal_odds'))
    floor = odds_floor(rule) if min_odds is None else min_odds
    ceiling = odds_ceiling(rule) if max_odds is None else max_odds
    if price is None or not floor < price <= ceiling:
        reasons.append(f'cagey offered odds outside ({floor:.2f}, {ceiling:.2f}]')
    if not usable_bookmaker(item.get('bookmaker'), policy):
        reasons.append('bookmaker unavailable')
    if offer is None or not quote_is_fresh(offer, now) or offer > now or (kick is not None and offer >= kick):
        reasons.append('offered quote stale or not observed before evaluation and kickoff')
    if context is None or 'matrix' not in context:
        reasons.append('corrected Pinnacle distribution unavailable')
    else:
        stamps = [quote_utc(s) for s in context['input_stamps']]
        synchronized = (bool(stamps) and offer is not None and all(s is not None and s <= now and
                        quote_is_fresh(s, now) for s in stamps))
        if synchronized:
            synchronized = (max([offer, *stamps])-min([offer, *stamps])).total_seconds() <= 600
        item['corrected_input_timing_status'] = 'SYNCHRONIZED' if synchronized else 'UNAVAILABLE_OR_UNSYNCHRONIZED'
        if not synchronized:
            reasons.append('corrected distribution inputs unavailable, stale, future or more than 10 minutes apart')
        item.update(corrected_cagey_score=context['score'], corrected_fit=context['fit'])
        if rule == RULE and 1-context['score'] + 1e-9 < MIN_NARROW:
            reasons.append('P(narrow) below 67%')
        matrix = context['matrix']
        evidence = {'margin_distribution': {str(int(m)): float(p) for m, p in zip(context['margins'], context['probs'])},
                    'p_over_1_5': float(matrix[np.add.outer(np.arange(matrix.shape[0]), np.arange(matrix.shape[1])) >= 2].sum())}
        try:
            probs = probabilities(row, item, evidence)
        except (ValueError, TypeError):
            probs = None
        if probs is None:
            reasons.append('corrected market settlement unavailable')
        else:
            item.update({'corrected_p_'+k: probs['p_'+k] for k in KINDS})
            if price is not None:
                mass = np.array([probs['p_'+k] for k in KINDS])
                returns = np.array([price-1, (price-1)/2, 0, -.5, -1])-cost
                ev = float(mass @ returns)
                win_stake, loss_stake = mass[0]+mass[1]/2, mass[4]+mass[3]/2
                fair = 1+loss_stake/win_stake if win_stake > 0 else np.inf
                item.update(corrected_no_loss_probability=float(mass[returns >= -1e-12].sum()),
                            corrected_p_profit=float(mass[returns > 1e-12].sum()),
                            corrected_expected_profit=ev, corrected_fair_odds=fair,
                            price_flag='value' if ev >= -1e-9 else 'below fair')
                if price > 1.15*fair:
                    reasons.append('offered price above 1.15 x corrected fair odds')
    if rule == RULE_NO_GATE:
        from narrow_support import supplement
        item.update(supplement(item, context, cost))
    item['cagey_tier_reasons'] = '; '.join(reasons)
    item['cagey_tier_decision'] = 'REJECTED' if reasons else 'ELIGIBLE'


def select(decisions, selected, rule=RULE):
    from performance_tracking import fixture_key
    from price_edge_cagey_shortlist import _tier_rank
    for column in ('cagey_tier_decision', 'cagey_tier_reasons', 'in_value_tier'):
        decisions[column] = decisions[column].astype(object)
    keys = decisions.apply(fixture_key, axis=1) if len(decisions) else pd.Series(dtype=str)
    picked = set(selected.apply(fixture_key, axis=1)) if len(selected) else set()
    decisions['in_value_tier'] = keys.isin(picked)
    eligible = decisions.loc[decisions.cagey_tier_decision.eq('ELIGIBLE')].copy()
    eligible['_group'] = keys.reindex(eligible.index) + '#' + eligible.cagey_market_group
    chosen = _tier_rank(eligible).drop_duplicates('_group').index
    decisions.loc[eligible.index, 'cagey_tier_decision'] = 'NOT_SELECTED'
    decisions.loc[chosen, 'cagey_tier_decision'] = 'SHORTLISTED'
    flags = decisions.loc[chosen, 'price_flag']
    result = dict(enabled=True, rule_version=rule, min_p_narrow=MIN_NARROW if rule == RULE else None, n_shortlisted=len(chosen),
                value_picks=int(flags.eq('value').sum()), below_fair_picks=int(flags.eq('below fair').sum()),
                probability_basis=BASIS, selection_objective='NO_LOSS_PROBABILITY',
                rule='P(narrow) >= 67%; real quoted win/DC/AH/Over 1.5; odds (1.15, 2.00]; one per fixture/market group; no-loss then expected return then odds; no EV or no-loss floor; no cap')

    if rule in (RULE_NO_GATE, *MARKET_BASIS_RULES):
        result.update(narrow_general_gate=False, narrow_supplement_threshold=MIN_NARROW,
                      narrow_supplement_version='corrected-narrow-support-v1',
                      rule='No P(narrow) eligibility gate; corrected no-loss then expected return then odds; real quoted win/DC/AH/Over 1.5; odds (1.15, 2.00]; one per fixture/market group; no EV or no-loss floor; no cap; 67% narrow is market-specific supporting information only')
    if rule in MARKET_BASIS_RULES:
        from cagey_market_basis import UNCORRECTED
        result.update(probability_basis='market_specific_pinnacle_v1',
                      probability_basis_by_market={'Over 1.5':UNCORRECTED,'other_markets':BASIS},
                      rule='No narrow gate; per-market-source no-loss then expected return then odds; Over 1.5 uses uncorrected Pinnacle grid; binary price guard uses independent Pinnacle prices; narrow support is informational')
    if rule in (RULE_MARKET_BASIS_120, RULE_MARKET_BASIS_150):
        result.update(min_offered_odds_exclusive=odds_floor(rule), max_offered_odds=odds_ceiling(rule))
        result['rule'] += f'; odds ({odds_floor(rule):.2f}, {odds_ceiling(rule):.2f}]'
    return result
