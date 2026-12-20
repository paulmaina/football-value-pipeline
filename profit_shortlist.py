"""Versioned qualification by positive-return probability (v1-v3) or no-loss probability, with frozen team research.

Full/half settlement is evaluated at the offered odds after the recorded stake
cost. A push is never a profitable outcome. Expected value is displayed but is
not a qualification gate. Missing context is a warning, not an invented fact.
"""
from __future__ import annotations

import json
import math
import numpy as np
import pandas as pd

import shortlist_window

RULE = 'team-research-profit-v1'
RULE_V2 = 'local-research-profit-115-200-dc12-v2'
# Odds floor raised from 1.15 to 1.20 (Paul, 24 Nov 2026; docs/plan.md Phase 4d, Part 1). v2 stays for replay.
RULE_V3 = 'local-research-profit-120-200-dc12-v3'
# No-loss first (Paul, 7 Dec 2026; docs/plan.md Phase 12 Part A): v3's eligibility, ranked by the research no-loss
# probability; home win, away win, 1X, X2 and Asian handicap only (no Over 1.5, no Double Chance 12). v3 stays for replay.
RULE_NO_LOSS = 'local-research-no-loss-120-200-v1'
# The no-loss rule with the odds ceiling lowered from 2.00 to 1.50 (Paul, 20 Dec 2026; docs/plan.md Decisions, "Odds
# capped at 1.50"). v1 stays for replay.
RULE_NO_LOSS_150 = 'local-research-no-loss-120-150-v2'
NO_LOSS_RULES = (RULE_NO_LOSS, RULE_NO_LOSS_150)
LOCAL_RULES = (RULE_V2, RULE_V3, RULE_NO_LOSS, RULE_NO_LOSS_150)
RULES = (RULE, *LOCAL_RULES)
# Offered odds must be above the floor and at most the ceiling (local-research rules): 2.00 unless ODDS_CEILING says.
ODDS_FLOOR = {RULE_V2: 1.15, RULE_V3: 1.20, RULE_NO_LOSS: 1.20, RULE_NO_LOSS_150: 1.20}
ODDS_CEILING = {RULE_NO_LOSS_150: 1.50}
DEFAULT_ODDS_CEILING = 2.0


def odds_ceiling(rule) -> float:
    """The highest offered odds a local-research rule takes (inclusive)."""
    return ODDS_CEILING.get(rule, DEFAULT_ODDS_CEILING)
# The markets the no-loss rule may nominate: these labels and every 'Asian Handicap <side> <line>' label.
NO_LOSS_MARKETS = ('Home win', 'Away win', 'Double Chance 1X', 'Double Chance X2')
NO_LOSS_MARKET_REASON = 'market not eligible under the no-loss research rule'
BASIS = 'team_form_poisson_v1'
COLUMNS = ['profit_model_fair_odds', 'profit_model_edge', 'profit_probability', 'profit_expected_return', 'profit_price_flag', 'research_probability_basis',
           'research_coverage', 'research_warnings', 'research_summary', 'research_details', 'research_sources',
           'research_p_win', 'research_p_half_win', 'research_p_push', 'research_p_half_loss', 'research_p_loss',
           'price_edge_decision', 'price_edge_rejection_reasons']
# Written only by the no-loss rule, so v2 and v3 runs replay byte for byte. research_no_loss_probability is P(net >= 0)
# (a push counts), research_positive_return_probability P(net > 0), research_expected_return the expected net return
# per unit staked after the stake cost, research_expected_value the expected gross payout per unit staked (stake back
# included; 1 + expected return). Identifiers: the rule, the research version frozen with the forecast, the
# evaluation clock, the research data cutoff (the evidence's observation time), the sha256 of the frozen research
# JSON, the quote's identity and the odds provider that supplied it. Eligibility: before selection (select()).
NO_LOSS_COLUMNS = ['research_no_loss_probability', 'research_positive_return_probability', 'research_expected_return',
                   'research_expected_value', 'research_rule_version', 'research_model_version',
                   'research_evaluated_at_utc', 'research_data_cutoff_utc', 'research_snapshot_id', 'research_quote_id',
                   'research_quote_provenance', 'research_eligibility_status', 'research_exclusion_reasons']


def columns(rule) -> list:
    """The columns annotate() adds under `rule`."""
    return [*COLUMNS, *(NO_LOSS_COLUMNS if rule in NO_LOSS_RULES else [])]


def no_loss_market(item) -> bool:
    label = str(item.get('market') or '')
    return label in NO_LOSS_MARKETS or label.startswith('Asian Handicap ')


def context(row, now):
    from team_research import decode, utc, prepare
    evidence = decode(row.get('team_research_json'))
    stamp = utc(evidence.get('observed_at_utc'))
    if evidence and (pd.isna(stamp) or stamp > now):
        return {}, ['research evidence observed after evaluation or missing observation time']
    if not evidence:
        # Legacy cached forecasts stay eligible with an explicit coverage gap.
        # prepare() projects the row onto team_research.INPUT_SCHEMA, so no odds field is read.
        evidence = prepare(row, now, {'errors': ['research not collected for this forecast']})
    warnings = list(evidence.get('warnings', []))
    from research_quality import VERSION as QUALITY_VERSION, assess
    if evidence.get('evidence_quality_version') == QUALITY_VERSION:
        # Reassess frozen facts at this selection cutoff; never fetch fresh news in replay.
        import copy
        evidence = copy.deepcopy(evidence)
        review = assess(row, evidence, now)
        evidence.setdefault('evidence', {})['quality_review'] = review
        warnings = [w for w in warnings if not w.startswith('Research review:')] + review['warnings']
    if pd.notna(stamp) and now-stamp > pd.Timedelta(hours=24):
        warnings.append('research older than 24 hours; refresh team news')
    warnings.append('research probability model has not passed a forward calibration gate')
    return evidence, warnings


# The only parts of an offer the research probabilities may read: what the bet is,
# never its price. The price is used afterwards, in annotate(), to qualify the bet.
OFFER_TERMS = ('market', 'handicap_side', 'handicap_line')


def probabilities(row, item, evidence):
    """Settlement probabilities from the research distribution alone (value model input schema).

    `row` is accepted for compatibility and never read; `item` is reduced to OFFER_TERMS.
    """
    from narrow_margin import price_distribution
    from asian_handicap import distribution
    item = {k: item.get(k) for k in OFFER_TERMS}
    if item.get('market') == 'Over 1.5':
        p = evidence.get('p_over_1_5')
        if p is None:
            return None
        return {'p_win': float(p), 'p_half_win': 0., 'p_push': 0., 'p_half_loss': 0., 'p_loss': 1-float(p)}
    values = distribution(evidence.get('margin_distribution'))
    if not values:
        return None
    margins, mass = np.array(list(values), float), np.array(list(values.values()), float)
    if not np.isfinite(mass).all() or (mass < 0).any() or abs(mass.sum()-1) > 1e-6:
        return None
    if item.get('market') == 'Double Chance 12':
        p = float(mass[margins != 0].sum())
        return {'p_win': p, 'p_half_win': 0., 'p_push': 0., 'p_half_loss': 0., 'p_loss': 1-p}
    if item.get('handicap_side') not in ('home', 'away'):
        return None
    return price_distribution(margins, mass, item['handicap_side'], float(item['handicap_line']))


def annotate(row, item, now, cost, rule=RULE):
    """Leave the cagey decision and original Pinnacle fields available for their own lists."""
    from quote_freshness import quote_is_fresh, quote_utc
    from team_research import number
    from price_edge_shortlist import MAX_ODDS, MIN_MINUTES
    if rule not in RULES:
        raise ValueError('Unknown researched shortlist rule')
    maximum = odds_ceiling(rule) if rule in LOCAL_RULES else MAX_ODDS
    item.update(price_edge_decision=item.get('decision'), price_edge_rejection_reasons=item.get('rejection_reasons'))
    evidence, warnings = context(row, now)
    item.update(value_market_group=__import__('price_edge_cagey_shortlist').market_group(item, rule=rule),
                research_probability_basis=BASIS, research_coverage=json.dumps(evidence.get('coverage', {}), sort_keys=True),
                research_warnings='; '.join(warnings), research_summary=json.dumps(evidence.get('form', {}), sort_keys=True),
                research_details=json.dumps({k: v for k, v in evidence.get('evidence', {}).items()
                                            if k not in ('sources', 'recent', 'standings')}, sort_keys=True),
                research_sources=json.dumps(evidence.get('evidence', {}).get('sources', []), sort_keys=True),
                probability_basis='net_profit', value_probability_basis=BASIS, per_stake_cost=cost)
    reasons = []
    if rule in LOCAL_RULES:
        from europa_training import eligibility
        reasons.extend(eligibility(row))
    if rule in NO_LOSS_RULES and not no_loss_market(item):
        reasons.append(NO_LOSS_MARKET_REASON)
    price = number(item.get('offered_decimal_odds'))
    kickoff, offered = quote_utc(row.get('kickoff_utc')), quote_utc(item.get('offered_last_update_utc'))
    if kickoff is None or not now+pd.Timedelta(minutes=MIN_MINUTES) <= kickoff <= now+pd.Timedelta(hours=shortlist_window.hours()):
        reasons.append(shortlist_window.rejection_reason())
    if price is None or price <= 1:
        reasons.append('no offered quote at an allowed bookmaker')
    elif rule in LOCAL_RULES and price <= ODDS_FLOOR[rule]:
        reasons.append(f'offered odds must be greater than {ODDS_FLOOR[rule]:.2f}')
    elif price > maximum:
        reasons.append(f'offered odds above {maximum:.2f}')
    if offered is None or not quote_is_fresh(offered, now):
        reasons.append('offered quote stale or unavailable')
    elif offered > now or (kickoff is not None and offered >= kickoff):
        reasons.append('offered quote not observed before evaluation and kickoff')
    try:
        probs = probabilities(row, item, evidence)
    except (ValueError, TypeError):
        probs = None
    c6_probs = probs  # the research no-loss columns keep reading C6 (and their own C6S2 block), as before
    probs = view_probabilities(row, item, evidence, probs)
    if probs is None:
        reasons.append('team goal-rate distribution unavailable at evaluation')
    else:
        kinds = ('win', 'half_win', 'push', 'half_loss', 'loss')
        mass = np.array([probs['p_' + k] for k in kinds])
        if price is not None:
            returns = np.array([price-1, (price-1)/2, 0, -.5, -1]) - cost
            p_profit = float(mass[returns > 1e-12].sum())
            ev = float(mass @ returns)
            win_stake = mass[0] + mass[1]/2
            model_fair = 1 + (mass[4] + mass[3]/2 + cost)/win_stake if win_stake > 0 else None
            item.update(profit_model_fair_odds=model_fair,
                        profit_model_edge=price/model_fair-1 if model_fair else None, profit_probability=p_profit, profit_expected_return=ev,
                        profit_price_flag='nonnegative expected value' if ev >= 0 else 'negative expected value',
                        predicted_probability=p_profit, rank_probability=p_profit,
                        p_no_loss=float(mass[returns >= -1e-12].sum()))
        item.update({'research_p_' + k: probs['p_' + k] for k in kinds})
    if rule in NO_LOSS_RULES:
        no_loss_fields(item, row, evidence, now, rule, c6_probs, price, cost)
    item.update(rejection_reasons='; '.join(reasons), decision='REJECTED' if reasons else 'ELIGIBLE',
                qualified_only_by_correction=False)
    return item


def view_probabilities(row, item, evidence, probs):
    """The offer's research settlement probabilities under the research view (C6S2 everywhere, 9 Dec 2026).

    A forecast frozen under the "C6S2" view (research_no_loss_live.view_block) is priced on C6S2's blended grid, with
    research_model 'C6S2' and C6's five probabilities kept in c6_research_p_* (OFFER_VIEW_COLUMNS); a C6 fallback or
    unavailable block gives C6 exactly, research_model 'C6 fallback'. Any other forecast returns `probs` (C6)
    untouched and writes nothing, so runs made without the view replay byte for byte. An A2 block (15 Dec 2026) is
    priced on A2's grid the same way, research_model 'A2' or, without fresh features, 'A2 fallback'. Reads no price."""
    import research_no_loss_live as nll
    found = nll.view_block(evidence)
    if found is None:
        return probs
    item.update(research_model=nll.MODEL_FALLBACK,
                **{'c6_research_p_' + k: None if probs is None else probs['p_' + k] for k in nll.KINDS})
    context = nll.view_context(evidence)
    if probs is None or context is None:
        return probs
    try:
        view = probabilities(row, item, context)
    except (ValueError, TypeError):
        view = None
    if view is None:
        return probs
    item['research_model'] = nll.view_model(found)
    return view


def no_loss_fields(item, row, evidence, now, rule, probs, price, cost):
    """NO_LOSS_COLUMNS for one offer; the ranking metric goes into rank_probability and predicted_probability."""
    import hashlib
    import research_no_loss_live as nll
    item.update({column: None for column in NO_LOSS_COLUMNS})
    # C6S2 (Phase 12 B8, 8 Dec 2026): a forecast frozen with its block is read through it for these columns only;
    # these columns read C6's settlement (`probs`) and the block, never the research view's research_p_* (C6S2
    # everywhere, 9 Dec 2026: view_probabilities). Without a block nothing differs, columns included.
    block = nll.active_block(evidence)
    view = None
    if block is not None:
        item.update(research_no_loss_model=nll.ROLLBACK, research_no_loss_group=block.get('group'),
                    research_no_loss_probability_c6=None)
        if nll.is_a2(block):  # A2 (15 Dec 2026): C6S2's no-loss beside it, read from the C6S2 block inside A2's
            item[nll.A2_COLUMNS[0]] = None
        if probs is not None and no_loss_market(item):
            try:
                view = nll.no_loss_view(block, item, probs)
            except (ValueError, TypeError, KeyError):
                view = None
    if probs is not None and price is not None:
        kinds = ('win', 'half_win', 'push', 'half_loss', 'loss')
        mass = np.array([probs['p_' + k] for k in kinds])
        returns = np.array([price-1, (price-1)/2, 0, -.5, -1]) - cost
        no_loss = float(mass[returns >= -1e-12].sum())
        if block is not None:
            item['research_no_loss_probability_c6'] = no_loss
        if view is not None:
            mass = np.array([view[0]['p_' + k] for k in kinds])
            no_loss = nll.calibrated(float(mass[returns >= -1e-12].sum()), view[2], view[1], nll.version_of(block))
            item['research_no_loss_model'] = nll.version_of(block)
            if nll.is_a2(block):
                replaced = nll.no_loss_view(block[nll.C6S2_KEY], item, probs)
                c6s2_mass = np.array([replaced[0]['p_' + k] for k in kinds])
                item[nll.A2_COLUMNS[0]] = nll.calibrated(float(c6s2_mass[returns >= -1e-12].sum()), replaced[2],
                                                         replaced[1])
        expected = float(mass @ returns)
        item.update(research_no_loss_probability=no_loss,
                    research_positive_return_probability=float(mass[returns > 1e-12].sum()),
                    research_expected_return=expected, research_expected_value=1+expected,
                    rank_probability=no_loss, predicted_probability=no_loss)
    frozen = row.get('team_research_json')
    item.update(research_rule_version=rule,
                research_model_version=evidence.get('version') or row.get('research_version'),
                research_evaluated_at_utc=pd.Timestamp(now).isoformat(),
                research_data_cutoff_utc=evidence.get('observed_at_utc'),
                research_snapshot_id=hashlib.sha256(frozen.encode('utf-8')).hexdigest()
                if isinstance(frozen, str) and frozen else None,
                research_quote_id='|'.join(str(item.get(k)) for k in (
                    'bookmaker', 'source_market', 'market', 'handicap_side', 'handicap_line', 'offered_decimal_odds',
                    'offered_last_update_utc')),
                research_quote_provenance=row.get('odds_provider'))


def dc12_candidates(row, pin, fit, fit_info, now, policy):
    """Real quoted 12 prices only. It has no equivalent Asian handicap line.

    Kept out of the legacy price-edge/master pool; the researched rule prices
    it directly as P(home goals != away goals). No synthetic 12 odds.
    """
    import price_edge_shortlist as v27
    from quote_policy import usable_bookmaker
    base = v27.fixture_base(row, pin, fit, fit_info, now)
    offers = []
    for quote in v27._json_list(row.get('price_edge_quotes')):
        if quote.get('market') == 'double_chance':
            price = v27._price((quote.get('prices') or {}).get('home_away'))
            if price and usable_bookmaker(quote.get('bookmaker'), policy):
                offers.append((quote['bookmaker'], price, quote.get('last_update_utc')))
    if not offers:
        price = v27._price(row.get('market_home_away_odds'))
        book = row.get('best_home_away_bookmaker')
        if price and usable_bookmaker(book, policy):
            offers.append((book, price, row.get('market_best_home_away_last_update_utc')))
    return [{**base, 'market': 'Double Chance 12', 'market_to_bet': 'Double Chance 12',
             'source_market': 'double_chance', 'handicap_side': None, 'handicap_line': None,
             'bookmaker': book, 'offered_decimal_odds': price, 'offered_last_update_utc': stamp,
             'offered_quote_age_minutes': v27._age_minutes(stamp, now), 'tagged_probe': False,
             'decision': 'REJECTED', 'rejection_reasons': 'research-only market outside legacy price-edge pool',
             'value_market_group': 'double_chance'} for book, price, stamp in offers]


def rank(frame, rule=RULE_V3):
    """v1-v3: positive-return probability, expected return, odds, kickoff. The no-loss rule: research no-loss
    probability, expected return, positive-return probability, higher odds, earlier kickoff (market and bookmaker
    only make the order total)."""
    if rule in NO_LOSS_RULES:
        return frame.sort_values(['research_no_loss_probability', 'research_expected_return',
                                  'research_positive_return_probability', 'offered_decimal_odds', 'kickoff_utc',
                                  'market', 'bookmaker'],
                                 ascending=[False, False, False, False, True, True, True], kind='stable')
    return frame.sort_values(['profit_probability', 'profit_expected_return', 'offered_decimal_odds',
                              'kickoff_utc', 'market', 'bookmaker'],
                             ascending=[False, False, False, True, True, True], kind='stable')


def select(decisions, rule=RULE_V3):
    """One pick per match and existing market group. No forced quota, minimum edge or minimum no-loss chance."""
    from performance_tracking import fixture_key
    frame = decisions.copy()
    frame['selection_tier'] = frame['selection_tier'].astype(object)
    if rule in NO_LOSS_RULES:
        # Eligibility before selection, after every exclusion (the configured market exclusions included).
        eligible_rows = frame.decision.eq('ELIGIBLE')
        frame['research_eligibility_status'] = np.where(eligible_rows, 'ELIGIBLE', 'NOT_ELIGIBLE')
        frame['research_exclusion_reasons'] = frame.rejection_reasons.where(~eligible_rows, '')
    eligible = frame.loc[frame.decision.eq('ELIGIBLE')].copy()
    if eligible.empty:
        return frame.iloc[0:0].copy(), frame
    eligible['_identity'] = eligible.apply(fixture_key, axis=1) + '#' + eligible.value_market_group
    chosen = rank(eligible, rule).drop_duplicates('_identity').index
    frame.loc[eligible.index, 'decision'] = 'NOT_SELECTED'
    frame.loc[eligible.index, 'rejection_reasons'] = ('higher no-loss-probability pick chosen in this market group'
                                                      if rule in NO_LOSS_RULES else
                                                      'higher profit-probability pick chosen in this market group')
    frame.loc[chosen, ['decision', 'rejection_reasons', 'selection_tier']] = ['SHORTLISTED', '', 'STRICT']
    return rank(frame.loc[chosen], rule).reset_index(drop=True), frame
