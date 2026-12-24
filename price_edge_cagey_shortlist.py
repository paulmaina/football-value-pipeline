"""Versioned shortlist v28: v27 price edge with the cagey-match correction.

Current cagey rule no-loss-market-reference-120-200-v6 ranks market-source no-loss
across win/DC/AH/Over 1.5 at odds (1.20, 2.00], with no P(narrow) gate, one per
fixture/market group (v5, the same at (1.15, 2.00], until 24 Nov 2026). Over 1.5 uses the uncorrected grid; see docs/cagey-market-basis-v5.md. The rules
below describe historical runs, which remain replayable; v3 retains its 67% gate.

VALUE TIER (identical to v27 except):
  * a plus line (line >= +1.0) whose fair reference is the derived matrix
    (type c) is priced from the CORRECTED matrix (narrow_margin) instead:
    reference type "c-cagey", threshold still 3%;
  * where Pinnacle quotes the line (types a/b), Pinnacle stays the fair
    reference; the corrected-vs-Pinnacle gap is recorded;
  * minus lines never use the correction.
Each row records the uncorrected fair odds and whether it qualified only
because of the correction.

CAGEY TIER (a separate list, never merged into the value tier):
  * eligible fixtures: the cagiest 20% by corrected_cagey_score among this
    run's fixtures in the 48h window (cutoff = that 20th percentile, never
    above the training-data 20th percentile; both recorded);
  * candidates: AH +1 .. +2.25, either side, at Pinnacle or 1xBet, with v27's
    freshness, sync, overround and odds guards, and the suspicious-price guard
    (offered <= 1.15 x fair) against both v27's fair odds and the corrected fair odds;
  * qualify if expected profit under the corrected matrix >= 0 (1e-9) AND
    corrected no-loss probability >= 0.85;
  * one row per fixture (highest corrected no-loss, then expected profit, then
    odds), no cap, safest first; a fixture may also be in the value tier.
  The rule above is "value-v1". cagey_correction_config.json may select
  "narrow-63-flagged-v2" instead (cagey_tier_rule):
  * eligible fixtures: P(narrow) = 1 - corrected_cagey_score >= 63%, in the
    48h window (a fixed cutoff, not a share of the run);
  * the same candidates and data guards, but expected profit >= 0 and
    no-loss >= 85% are NOT required: price_flag records "value" or
    "below fair" instead; same one-per-fixture safest-first ranking.
  A run records the rule in its summary (cagey_tier_rule); a run with none
  used value-v1, so earlier runs replay unchanged.

v27 stays registered and replayable. The switches in
cagey_correction_config.json turn the correction and the cagey tier on; with
both off, v28 returns exactly v27's picks and decisions.

WHICH CORRECTION (cagey_correction_config.json, cagey_correction_live; docs/plan.md, Phase 3b-3):
  * D: the proportional market grid with the production correction (model_version). Every run before
    17 Nov 2026 used D everywhere and records no cagey_correction_live, so it replays exactly as before.
  * D_pow2: the power-method market grid, the correction fitted on that grid and the 1X2 set from the power
    quote (cagey-correction-through-2425-power-1x2-v1). Released for domestic leagues on 17 Nov 2026 after
    passing its declared holdout test against D; UCL and UEL keep D (never validated on European fixtures).
  * Per scope (domestic, european); a run records the switch and the models in its summary. Where D_pow2
    prices a row, D's no-loss probability for the same line is kept beside it (shadow). Rolling back is
    setting cagey_correction_live.domestic to "D" (research_monitoring's cagey trigger says when).
  * Fallback (Paul, 17 Nov 2026): D_pow2 prices a fixture only on its power-method fit B, the grid it was
    tested on. When that fit fails its fit check (market_implied.fit unusable: residual above 3pp, missing or
    late quotes), the fixture is priced by D, D's own grid with D's own correction, and its rows say so in
    cagey_correction_fallback (cagey_basis). A fixture D cannot price either has no cagey figures and no flag. D_pow2's correction is never applied to another grid: not the
    power fit A, not D's grid. research_monitoring counts the fallbacks.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import numpy as np
import pandas as pd

import shortlist_window

import market_implied as mi
import narrow_margin as nm
import price_edge_shortlist as v27
from ah_close_backtest import devig_proportional

POLICY = '48h-ah-price-edge-cagey-v28'
# Display only: how a bet settles under the corrected matrix (never used for selection).
SETTLEMENT_COLUMNS = ['corrected_p_win', 'corrected_p_half_win', 'corrected_p_push', 'corrected_p_half_loss',
                      'corrected_p_loss', 'corrected_p_profit']
OBJECTIVE = v27.OBJECTIVE
VALIDATION_REQUIRED = v27.VALIDATION_REQUIRED
CORRECTED_MIN_LINE = 1.0
TOLERANCE = v27.EDGE_TOLERANCE
REFERENCES = {**v27.REFERENCES, 'c-cagey': 'market-implied, cagey-corrected (derived)'}
VALUE_COLUMNS = ['fair_odds_uncorrected', 'qualified_only_by_correction', 'corrected_fair_probability',
                 'corrected_fair_odds', 'corrected_no_loss_probability', 'corrected_expected_profit',
                 'corrected_vs_pinnacle_gap', 'corrected_cagey_score', 'corrected_fit', *SETTLEMENT_COLUMNS,
                 'uncorrected_matrix_fair_odds']
OUTPUT_COLUMNS = [*v27.OUTPUT_COLUMNS[:-1], 'fair_odds_uncorrected', 'qualified_only_by_correction',
                  'corrected_cagey_score', v27.OUTPUT_COLUMNS[-1]]
# v27's guard order, so corrected rows list their reasons the same way.
REASON_ORDER = ('kickoff outside 20-minute to 48-hour window', 'kickoff outside 20-minute to 24-hour window', v27.NO_OFFER, 'offered quote stale',
                v27.NO_REFERENCE, 'Pinnacle quote stale', 'Pinnacle overround outside [1.00, 1.10]',
                'offered and Pinnacle quotes more than 10 minutes apart', 'offered price above 1.15 x fair odds',
                'offered odds above 3.00', 'edge below 2%', 'edge below 3%')
PRICE_REASONS = ('offered price above 1.15 x fair odds', 'edge below 3%')
# Cagey-tier selection rules. A run records the rule it used; runs that record none used TIER_RULE_VALUE.
TIER_RULE_VALUE = 'value-v1'
TIER_RULE_NARROW = 'narrow-63-flagged-v2'
from cagey_tier_v3 import RULE as TIER_RULE_EXPANDED, RULE_NO_GATE as TIER_RULE_NO_GATE, RULE_MARKET_BASIS as TIER_RULE_MARKET_BASIS, EXPANDED_RULES
from cagey_tier_v3 import RULE_MARKET_BASIS_120 as TIER_RULE_MARKET_BASIS_120, MARKET_BASIS_RULES as TIER_MARKET_BASIS_RULES
from cagey_tier_v3 import RULE_MARKET_BASIS_150 as TIER_RULE_MARKET_BASIS_150
TIER_RULES = (TIER_RULE_VALUE, TIER_RULE_NARROW, *EXPANDED_RULES)
# Value-tier selection rules. A run records the rule it used; runs that record none used VALUE_RULE_ONE.
VALUE_RULE_ONE = 'one-per-fixture-v1'
VALUE_RULE_PER_MARKET = 'per-market-v2'
VALUE_RULE_PROFIT = 'team-research-profit-v1'
VALUE_RULE_LOCAL_RESEARCH = 'local-research-profit-115-200-dc12-v2'
# The same with the odds floor raised to 1.20 (Paul, 24 Nov 2026; docs/plan.md Phase 4d, Part 1).
VALUE_RULE_LOCAL_RESEARCH_120 = 'local-research-profit-120-200-dc12-v3'
# v3's eligibility ranked by the research no-loss probability, without Over 1.5 and Double Chance 12 (Paul, 7 Dec 2026;
# docs/plan.md Phase 12 Part A; profit_shortlist.RULE_NO_LOSS).
VALUE_RULE_LOCAL_NO_LOSS = 'local-research-no-loss-120-200-v1'
# The same with the odds ceiling lowered to 1.50 (Paul, 20 Dec 2026; profit_shortlist.RULE_NO_LOSS_150).
VALUE_RULE_LOCAL_NO_LOSS_150 = 'local-research-no-loss-120-150-v2'
LOCAL_RESEARCH_RULES = (VALUE_RULE_LOCAL_RESEARCH, VALUE_RULE_LOCAL_RESEARCH_120, VALUE_RULE_LOCAL_NO_LOSS,
                        VALUE_RULE_LOCAL_NO_LOSS_150)
PROFIT_RULES = (VALUE_RULE_PROFIT, *LOCAL_RESEARCH_RULES)
VALUE_RULES = (VALUE_RULE_ONE, VALUE_RULE_PER_MARKET, *PROFIT_RULES)
# Quote timing rules. skew-5min-v1 (runs that record none): a quote may be stamped up to 5 minutes after the
# evaluation clock (the shared freshness allowance for provider clock skew). observed-by-cutoff-v2: every quote a
# decision uses must be stamped at or before the evaluation clock, which live runs read after fetching the odds;
# the 5-minute allowance remains for capture and diagnostics only.
TIMING_RULE_SKEW = 'skew-5min-v1'
TIMING_RULE_CUTOFF = 'observed-by-cutoff-v2'
TIMING_RULES = (TIMING_RULE_SKEW, TIMING_RULE_CUTOFF)
FUTURE_REASON = 'quote timestamped after evaluation'
FUTURE_TIER_REASON = 'corrected distribution input timestamped after evaluation'
DEFAULT_SETTINGS = {'cagey_correction_enabled': True, 'cagey_tier_enabled': True, 'cagey_tier_rule': TIER_RULE_VALUE,
                    'value_rule': VALUE_RULE_ONE, 'quote_timing_rule': TIMING_RULE_SKEW}
CONFIG = Path(__file__).with_name('cagey_correction_config.json')
SWITCHES = ('cagey_correction_enabled', 'cagey_tier_enabled')
# Everything a replay needs from a run's summary to reproduce its selection.
REPLAY_SETTINGS = (*SWITCHES, 'cagey_tier_rule', 'value_rule', 'quote_timing_rule', 'excluded_markets',
                   'cagey_correction_live', 'cagey_corrections', v27.TOTALS_FALLBACK_SETTING, 'excluded_leagues',
                   'finals_left_out')
# Rules the live config must state (load_settings). Each has a default for replaying old run summaries, which in
# the live config would silently bring back an older rule (cagey_correction_live: D everywhere, undoing D_pow2).
LIVE_REQUIRED = ('cagey_tier_rule', 'value_rule', 'quote_timing_rule', 'excluded_markets', 'cagey_correction_live',
                 v27.TOTALS_FALLBACK_SETTING)
# Summary key counting the fixtures by the totals line that fed their fit (runs that record the switch only).
TOTALS_FALLBACK_COUNTS = 'totals_line_fallback_fixtures'
# Summary key listing fixtures whose fallback fit (fit B on the main totals line) hit the residual limit and failed
# closed, with the main line it tried; written only when there is one.
TOTALS_FALLBACK_FAILURES = 'totals_line_fallback_residual_failures'
# The cagey correction live per scope (module docstring, WHICH CORRECTION). A run that records no
# cagey_correction_live used D, the proportional grid with the run's model, everywhere.
CORRECTION_D = 'D'
CORRECTION_D_POW2 = 'D_pow2'
CORRECTION_METHODS = {CORRECTION_D: mi.DEVIG_PROPORTIONAL, CORRECTION_D_POW2: mi.DEVIG_POWER}
CORRECTION_SCOPES = ('domestic', 'european')
# The European competitions (team_research.EUROPEAN_COMPETITIONS, master_reconciliation_config.json european).
EUROPEAN_LEAGUES = frozenset({'UEFA Champions League', 'UEFA Europa League'})
# Decision columns of a run that records cagey_correction_live: which correction priced the row's cagey figures,
# why D priced a fixture the switch gave to D_pow2 (its power grid failed its fit check; else empty), and, where
# the pricing correction is not D, D's no-loss probability for the same line (the shadow).
FALLBACK_COLUMN = 'cagey_correction_fallback'
SHADOW_COLUMNS = ['cagey_correction', FALLBACK_COLUMN, 'shadow_cagey_correction', 'shadow_corrected_no_loss_probability']
FALLBACK_REASON = 'power grid failed its fit check'


def correction_scope(league) -> str:
    return 'european' if str(league) in EUROPEAN_LEAGUES else 'domestic'


def correction_live(settings: Mapping) -> Optional[Dict[str, str]]:
    """The correction live per scope, or None (D everywhere, exactly as every run before 17 Nov 2026)."""
    live = settings.get('cagey_correction_live')
    if live is None:
        return None
    if not isinstance(live, Mapping) or set(live) != set(CORRECTION_SCOPES) \
            or any(value not in CORRECTION_METHODS for value in live.values()):
        raise ValueError(f'cagey_correction_live must give each of {CORRECTION_SCOPES} one of '
                         f'{tuple(CORRECTION_METHODS)}')
    if live['european'] != CORRECTION_D:
        raise ValueError('UCL and UEL keep D: D_pow2 was tested on domestic leagues only')
    if settings.get('devig_method', mi.DEVIG_PROPORTIONAL) != mi.DEVIG_PROPORTIONAL:
        raise ValueError('devig_method is for offline candidates and cannot be combined with cagey_correction_live')
    return dict(live)


def correction_models(settings: Mapping, model: Optional[Mapping]) -> Dict[str, tuple]:
    """name -> (correction model, margin-removal method) for every correction the settings put live. D is the
    run's model on the proportional grid; another correction's model comes from settings['cagey_corrections'] and
    must have been fitted on its own grid (narrow_margin.require_method): any other pairing is refused."""
    live = correction_live(settings)
    out = {CORRECTION_D: (model, mi.DEVIG_PROPORTIONAL)}
    if live is None:
        return out
    table = settings.get('cagey_corrections') or {}
    named = (table.get(CORRECTION_D) or {}).get('model_version')
    if model is not None and named is not None and named != model['version']:
        raise ValueError(f"cagey_corrections.D names {named!r}, but the run's model is {model['version']!r}")
    for name in sorted(set(live.values()) - {CORRECTION_D}):
        spec = table.get(name) or {}
        if spec.get('devig_method') != CORRECTION_METHODS[name] or not spec.get('model_version'):
            raise ValueError(f'cagey_corrections.{name} must name its model and devig_method '
                             f'{CORRECTION_METHODS[name]!r}')
        if model is None:
            out[name] = (None, spec['devig_method'])
            continue
        candidate = nm.load(spec['model_version'])
        nm.require_method(candidate, spec['devig_method'])
        if name == CORRECTION_D_POW2 and nm.one_x_two(candidate) is None:
            raise ValueError('D_pow2 needs the correction model that carries the 1X2 rule')
        out[name] = (candidate, spec['devig_method'])
    return out


def cagey_basis(name: Optional[str], corrections: Mapping[str, tuple], pin: Mapping, fit: mi.Fit,
                fit_info: Mapping, now, strict: bool = False, method: str = mi.DEVIG_PROPORTIONAL):
    """(correction, model, method, grid fit, grid fit info, fallback) that price one fixture's cagey figures.

    `name` is the switch's correction for the fixture's scope (None: no switch, the run's model on its `method`
    grid, exactly as before 17 Nov 2026; offline candidates keep their B-else-A refit). `corrections` is
    correction_models(). D is the fixture's own fit (`fit`, `fit_info`: fit B, else fit A, as always).

    D_pow2 is priced on its power-method fit B only, the grid it was tested on (evaluation_harness.market_matrix).
    When that fit fails its fit check, the fixture falls back to D, D's grid with D's own correction, and
    `fallback` says why; D_pow2's correction is never paired with another grid (not the power fit A, not D's)."""
    if name is None:
        model = corrections[CORRECTION_D][0]
        if method == mi.DEVIG_PROPORTIONAL:
            return None, model, method, fit, fit_info, None
        return (None, model, method, *v27.market_fit(pin, now, strict, method=method), None)
    if name == CORRECTION_D:
        return (CORRECTION_D, *corrections[CORRECTION_D], fit, fit_info, None)
    model, row_method = corrections[name]
    cagey_fit, cagey_info = v27.market_fit(pin, now, strict, method=row_method)
    if cagey_fit.usable:
        return name, model, row_method, cagey_fit, cagey_info, None
    reasons = '; '.join(dict.fromkeys(cagey_fit.reasons)) or 'no fit'
    return (CORRECTION_D, *corrections[CORRECTION_D], fit, fit_info,
            f'{name} {FALLBACK_REASON} ({reasons}); priced by D')


def excluded_markets(settings: Mapping) -> list:
    """Missing in historical summaries means no exclusions, never today's config."""
    markets = settings.get('excluded_markets')
    if markets is None:
        return []
    if not isinstance(markets, list) or any(not isinstance(m, str) or not m.strip() for m in markets):
        raise ValueError('excluded_markets must be a list of nonempty market labels')
    return sorted(set(markets))


def text_or_none(value):
    """A reason cell as text; NaN (a row the tier gave no reason) as None."""
    return value if isinstance(value, str) else None


def apply_market_exclusions(item: dict, settings: Mapping) -> None:
    excluded = excluded_markets(settings)
    if item.get('market') not in excluded and item.get('market_to_bet') not in excluded:
        return
    reason = 'market excluded by shortlist configuration'
    item['decision'] = 'REJECTED'
    item['rejection_reasons'] = '; '.join(dict.fromkeys(filter(None, [
        *str(item.get('rejection_reasons') or '').split('; '), reason])))
    item['qualified_only_by_correction'] = False
    if item.get('cagey_tier_decision'):
        item['cagey_tier_decision'] = 'REJECTED'
        item['cagey_tier_reasons'] = '; '.join(filter(None, [text_or_none(item.get('cagey_tier_reasons')), reason]))


def tier_rule(settings: Mapping) -> str:
    rule = settings.get('cagey_tier_rule') or TIER_RULE_VALUE
    if rule not in TIER_RULES:
        raise ValueError(f'Unknown cagey_tier_rule {rule!r}; expected one of {", ".join(TIER_RULES)}')
    return rule


def timing_rule(settings: Mapping) -> str:
    rule = settings.get('quote_timing_rule') or TIMING_RULE_SKEW
    if rule not in TIMING_RULES:
        raise ValueError(f'Unknown quote_timing_rule {rule!r}; expected one of {", ".join(TIMING_RULES)}')
    return rule


def after(stamp, now) -> bool:
    """True when a quote's timestamp is later than the evaluation clock (not observable at the cutoff)."""
    from quote_freshness import quote_utc
    when = quote_utc(stamp)
    return when is not None and when > now


def value_rule(settings: Mapping) -> str:
    rule = settings.get('value_rule') or VALUE_RULE_ONE
    if rule not in VALUE_RULES:
        raise ValueError(f'Unknown value_rule {rule!r}; expected one of {", ".join(VALUE_RULES)}')
    return rule


# per-market-v2: one value pick per fixture AND market group (Asian handicap, home/away win = AH -0.5,
# double chance = AH +0.5, over 1.5). Every group qualifies at a 1% edge, whatever the fair reference;
# over 1.5 is priced only against Pinnacle's own over/under 1.5.
GROUP_AH = 'asian_handicap'
GROUP_WIN = 'match_winner'
GROUP_DC = 'double_chance'
GROUP_OVER_1_5 = 'over_1_5'
MARKET_GROUPS = (GROUP_AH, GROUP_WIN, GROUP_DC, GROUP_OVER_1_5)
GROUP_MIN_EDGE = 0.01
OVER_1_5 = 'Over 1.5'
VALUE_GROUP_COLUMNS = ['value_market_group']
# The market labels of each non-AH value group: a group every label of which is in excluded_markets is dropped from
# the run summary's groups (Over 1.5 since its exclusion; home/away win and double chance since the
# Asian-handicap-only pipeline, 14 Dec 2026). Runs that excluded fewer markets keep exactly their groups.
GROUP_MARKETS = {GROUP_WIN: ('Home win', 'Away win'),
                 GROUP_DC: ('Double Chance 1X', 'Double Chance X2', 'Double Chance 12'),
                 GROUP_OVER_1_5: (OVER_1_5,)}


def excluded_groups(exclusions) -> List[str]:
    """The value market groups whose every market is excluded, in MARKET_GROUPS order."""
    return [g for g in MARKET_GROUPS if g in GROUP_MARKETS and set(GROUP_MARKETS[g]) <= set(exclusions)]


def market_group(item: Mapping, rule=None) -> str:
    if rule in LOCAL_RESEARCH_RULES:
        label = str(item.get('market') or '')
        if label.startswith('Asian Handicap '):
            return GROUP_AH
        if label.startswith('Double Chance '):
            return GROUP_DC
        if label in ('Home win', 'Away win'):
            return GROUP_WIN
    if item.get('market') == OVER_1_5:
        return GROUP_OVER_1_5
    if item.get('market') == 'Double Chance 12':
        return GROUP_DC
    try:
        line = float(item.get('handicap_line'))
    except (TypeError, ValueError):
        return GROUP_AH
    return GROUP_WIN if line == -0.5 else GROUP_DC if line == 0.5 else GROUP_AH


# Missing in old immutable summaries: replay the original v28 execution rules.
EXECUTION_VERSION = 2
EXECUTION_COLUMNS = ['price_edge_execution_version', 'corrected_input_timing_status',
                     'corrected_input_quote_skew_minutes', 'uncorrected_input_timing_status',
                     'uncorrected_input_quote_skew_minutes', 'uncorrected_fit', 'uncorrected_expected_profit',
                     'value_probability_basis', 'value_expected_profit',
                     *['uncorrected_p_' + kind for kind in ('win', 'half_win', 'push', 'half_loss', 'loss')]]


def settlement_basis(row: Mapping, tier='value') -> str:
    """Choose a single distribution; overlap between lists never changes a value pick's source."""
    if tier not in ('value', 'cagey'):
        raise ValueError('Unknown shortlist tier')
    if tier == 'cagey' and row.get('cagey_tier_rule') in TIER_MARKET_BASIS_RULES:
        return 'uncorrected_matrix' if row.get('market') == 'Over 1.5' else 'corrected_matrix'
    return 'corrected_matrix' if tier == 'cagey' or row.get('reference_type') == 'c-cagey' else 'uncorrected_matrix'


def load_settings(path: Optional[Path] = None) -> Dict[str, object]:
    """Switches, tier and value rules, model version. A switch may be on only when the recorded holdout gate passed.

    The live config must state every rule in LIVE_REQUIRED (missing or null is refused). The defaults in
    tier_rule(), value_rule(), timing_rule(), excluded_markets() and correction_live() are for replaying run
    summaries written before a rule existed; in the live config they would silently bring back an older rule.
    The documented rollback states cagey_correction_live explicitly: {"domestic": "D", "european": "D"}."""
    path = Path(path or CONFIG)
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    missing = [name for name in LIVE_REQUIRED if data.get(name) is None]
    if missing:
        raise ValueError(f'{path.name} must set {", ".join(missing)}: a missing rule would silently fall back '
                         f'to the rule older runs replay under')
    if any(not isinstance(data.get(name), bool) for name in SWITCHES):
        raise ValueError('cagey_correction_enabled and cagey_tier_enabled must be true or false')
    if any(data[name] for name in SWITCHES) and nm.versions()['gate'].get('gate_result') != 'PASS':
        raise ValueError('The cagey correction may only be switched on after GATE: PASS')
    settings = {**{name: data[name] for name in (*SWITCHES, 'model_version')}, 'cagey_tier_rule': tier_rule(data),
                'value_rule': value_rule(data), 'quote_timing_rule': timing_rule(data),
                'excluded_markets': excluded_markets(data)}
    settings.update(cagey_correction_live=data['cagey_correction_live'],
                    cagey_corrections=data.get('cagey_corrections'))
    # The totals-line fallback switch (price_edge_shortlist.fallback_totals); off unless Paul switches it on.
    settings[v27.TOTALS_FALLBACK_SETTING] = v27.recorded_totals_fallback(data)
    # Leagues their own release gate keeps out of the lists (league_shortlists.py, championship_config.json).
    import league_shortlists
    settings[league_shortlists.SETTING] = league_shortlists.configured()
    # Refuse a bad switch or pairing when the config is read, not halfway through a run.
    correction_models(settings, nm.load(data['model_version']))
    return settings
TIER_LINES = (1.0, 1.25, 1.5, 1.75, 2.0, 2.25)
TIER_MIN_NO_LOSS = 0.85
TIER_QUANTILE = 0.20
TIER_GUARDS = ('kickoff outside 20-minute to 48-hour window', 'kickoff outside 20-minute to 24-hour window', 'offered quote stale', v27.NO_REFERENCE,
               'Pinnacle quote stale', 'Pinnacle overround outside [1.00, 1.10]',
               'offered and Pinnacle quotes more than 10 minutes apart', 'offered price above 1.15 x fair odds',
               'offered odds above 3.00')
TIER_FILE = 'cagey_tier_shortlist.csv'
# Reporting only. A cagey row shares its decision row with the value tier, which writes the research model's
# figures into p_no_loss, predicted_probability and rank_probability (profit_shortlist.annotate). On the cagey
# list those columns show the cagey tier's own no-loss probability, the figure it ranks by, and
# probability_basis names its source. The research no-loss figure stays visible as research_p_no_loss.
# Recorded in the run summary so replays of earlier runs reproduce their files (None = written before this).
TIER_LABELS_VERSION = 'cagey-own-probabilities-v1'
TIER_LABELS_VERSIONS = (None, TIER_LABELS_VERSION)
TIER_OWN_PROBABILITY_COLUMNS = ('p_no_loss', 'predicted_probability', 'rank_probability')
TIER_COLUMNS =['cagey_tier_decision', 'cagey_tier_reasons', 'pinnacle_fair_odds', 'in_value_tier']
TIER_OUTPUT_COLUMNS = [*OUTPUT_COLUMNS[:-1], 'corrected_no_loss_probability', *SETTLEMENT_COLUMNS,
                       'corrected_fair_odds', 'uncorrected_matrix_fair_odds', 'corrected_expected_profit',
                       'pinnacle_fair_odds', 'in_value_tier']
# narrow-63-flagged-v2: every fixture with P(narrow) >= 63% (corrected cagey score <= 0.37) is listed with its
# safest AH +1..+2.25 line; the price is flagged, not filtered. Data-quality guards still reject.
TIER_MIN_NARROW = 0.63
PRICE_VALUE = 'value'
PRICE_BELOW_FAIR = 'below fair'
NARROW_COLUMNS = ['price_flag']


def tier_columns(rule: str) -> List[str]:
    """Decision columns a tier rule adds; value-v1 adds none, so its runs replay unchanged."""
    if rule in EXPANDED_RULES:
        from cagey_tier_v3 import columns
        return [*TIER_COLUMNS, *NARROW_COLUMNS, *columns(rule)]
    return [*TIER_COLUMNS, *(NARROW_COLUMNS if rule == TIER_RULE_NARROW else [])]


def tier_output_columns(rule: str) -> List[str]:
    if rule in EXPANDED_RULES:
        return list(dict.fromkeys([*TIER_OUTPUT_COLUMNS, *tier_columns(rule)]))
    if rule != TIER_RULE_NARROW:
        return list(TIER_OUTPUT_COLUMNS)
    at = TIER_OUTPUT_COLUMNS.index('corrected_expected_profit') + 1
    return [*TIER_OUTPUT_COLUMNS[:at], 'price_flag', *TIER_OUTPUT_COLUMNS[at:]]


def devig_method(settings: Mapping) -> str:
    """How the cagey tier's grid removes the bookmaker margin. Live is proportional: the setting is absent from
    cagey_correction_config.json and from every recorded run. Offline candidates (docs/plan.md, Phase 3b) pass
    'power' or 'shin' together with the correction model fitted on that grid."""
    return mi.check_devig_method(settings.get('devig_method', mi.DEVIG_PROPORTIONAL))


def corrected_context(pin: Mapping, fit: mi.Fit, fit_info: Mapping, model: Mapping,
                      method: str = mi.DEVIG_PROPORTIONAL) -> Optional[Dict[str, object]]:
    """Corrected margin distribution for a fixture: fit B, else fit A; None when neither is usable.

    `fit` and `fit_info` must come from the same margin-removal `method`, and `model` must be the correction
    fitted on that method's grid (narrow_margin.require_method)."""
    nm.require_method(model, method)
    source = fit if fit.usable else fit_info['fit_a'] if fit_info['fit_a'].usable else None
    fallback = fit_info.get('totals_line') not in (None, 2.5)
    if source is None or pin['h2h'] is None or (pin['ou25'] is None and not fallback):
        return None
    margins, probs = mi.margin_distribution(source.matrix)
    p_home, p_draw, p_away = mi.devig_three_way(*pin['h2h'][:3], method=method)
    if fit_info.get('totals_line') in (None, 2.5):
        p_over = mi.devig_two_way(*pin['ou25'][:2], method=method)[0]
    else:
        # Totals-line fallback: no usable 2.5 pair, so the correction reads the fitted grid's P(over 2.5).
        p_over = mi.model_inputs(source.matrix, None)['over_2_5']
    inputs = {'p_over_2_5': p_over, 'p_home': p_home, 'p_away': p_away, 'p_draw': p_draw}
    p2, p3 = nm.corrected_tails(model, nm.margin_tail(margins, probs, 2), nm.margin_tail(margins, probs, 3), inputs)
    corrected = nm.correct_distribution(margins, probs, p2, p3)
    spec = nm.one_x_two(model)
    if spec is not None:
        # Offline candidate D_pow2 only: the 1X2 set separately and the corrected grid moved onto it, exactly as
        # evaluation_harness.cagey_matrix does; the score is the final grid's P(|margin| >= 2).
        grid = nm.set_one_x_two(nm.correct_matrix(source.matrix, p2, p3),
                                nm.one_x_two_target(spec, p_home, p_draw, p_away))
        corrected = mi.margin_distribution(grid)[1]
        p2 = nm.margin_tail(margins, corrected, 2)
    return {'fit': source.kind, 'fit_b': fit.usable, 'margins': margins, 'uncorrected_probs': probs,
            'probs': corrected, 'score': p2,
            'input_stamps': [stamp for key, stamp in fit_info.get('input_stamps', {}).items()
                             if source.kind == 'B' or key != 'ah_main']}


def shadow_fields(name: Optional[str], context: Optional[Mapping], shadow: Optional[Mapping],
                  item: Mapping, fallback: Optional[str] = None) -> Dict[str, object]:
    """SHADOW_COLUMNS for one decision row: the correction that priced the row's cagey figures (None when it has
    none), why D priced a fixture the switch gave to D_pow2 (cagey_basis), and D's no-loss probability for the
    same line and price wherever another correction priced the row."""
    out = {'cagey_correction': name if context is not None else None, FALLBACK_COLUMN: fallback,
           'shadow_cagey_correction': None, 'shadow_corrected_no_loss_probability': None}
    if shadow is None or name in (None, CORRECTION_D):
        return out
    out['shadow_cagey_correction'] = CORRECTION_D
    try:
        side, line = item.get('handicap_side'), float(item.get('handicap_line'))
    except (TypeError, ValueError):
        return out
    if side in ('home', 'away') and np.isfinite(line):
        out['shadow_corrected_no_loss_probability'] = corrected_price(
            shadow, side, line, item.get('offered_decimal_odds'), item.get('per_stake_cost', 0.0) or 0.0
        )['corrected_no_loss_probability']
    return out


def corrected_price(context: Mapping, side: str, line: float, price=None, cost=0.0) -> Dict[str, object]:
    priced = nm.price_distribution(context['margins'], context['probs'], side, line)
    expected = None
    no_loss = priced['p_no_loss']
    profit_probability = priced['p_win'] + priced['p_half_win']
    if price is not None:
        expected = ((priced['p_win'] + priced['p_half_win'] / 2) * (price - 1)
                    - priced['p_loss'] - priced['p_half_loss'] / 2 - cost)
        if cost:
            returns = {'p_win': price - 1 - cost, 'p_half_win': (price - 1) / 2 - cost,
                       'p_push': -cost, 'p_half_loss': -0.5 - cost, 'p_loss': -1 - cost}
            no_loss = sum(priced[key] for key, gain in returns.items() if gain >= -TOLERANCE)
            profit_probability = sum(priced[key] for key, gain in returns.items() if gain > TOLERANCE)
    uncorrected = (nm.price_distribution(context['margins'], context['uncorrected_probs'], side, line)['fair_odds']
                   if 'uncorrected_probs' in context else None)
    return {'corrected_fair_probability': priced['win_share'], 'corrected_fair_odds': priced['fair_odds'],
            'corrected_no_loss_probability': no_loss, 'corrected_expected_profit': expected,
            'corrected_p_win': priced['p_win'], 'corrected_p_half_win': priced['p_half_win'],
            'corrected_p_push': priced['p_push'], 'corrected_p_half_loss': priced['p_half_loss'],
            'corrected_p_loss': priced['p_loss'], 'corrected_p_profit': profit_probability,
            'uncorrected_matrix_fair_odds': uncorrected}


def _ordered(reasons) -> str:
    unique = list(dict.fromkeys(r for r in reasons if r))
    return '; '.join(sorted(unique, key=lambda r: REASON_ORDER.index(r) if r in REASON_ORDER else len(REASON_ORDER)))


def tier_candidate(item: Mapping, out: Dict[str, object], context: Optional[Mapping],
                   rule: str = TIER_RULE_VALUE) -> Dict[str, object]:
    """Per-candidate cagey-tier checks; the run-level fixture cutoff is applied afterwards.

    value-v1: expected profit >= 0 and no-loss >= 85% are requirements.
    narrow-63-flagged-v2: they are not; the price is recorded in price_flag instead.
    """
    line = float(item['handicap_line'])
    empty = {'cagey_tier_decision': None, 'cagey_tier_reasons': None,
             **({'price_flag': None} if rule == TIER_RULE_NARROW else {})}
    if line not in TIER_LINES or item.get('offered_decimal_odds') is None:
        return empty
    reasons = [r for r in str(item.get('rejection_reasons') or '').split('; ') if r in TIER_GUARDS]
    flag = None
    if context is None:
        reasons.append('no corrected price')
    else:
        # Data-quality guard: a price far above the corrected fair odds is more likely a bad quote than value.
        if (item['offered_decimal_odds'] > v27.MAX_FAIR_RATIO * out['corrected_fair_odds']
                and 'offered price above 1.15 x fair odds' not in reasons):
            reasons.append('offered price above 1.15 x fair odds')
        below_fair = out['corrected_expected_profit'] + TOLERANCE < 0
        if rule == TIER_RULE_NARROW:
            flag = PRICE_BELOW_FAIR if below_fair else PRICE_VALUE
        else:
            if below_fair:
                reasons.append('expected profit below 0 under the corrected matrix')
            if out['corrected_no_loss_probability'] + TOLERANCE < TIER_MIN_NO_LOSS:
                reasons.append('corrected no-loss probability below 85%')
    result = {'cagey_tier_decision': 'REJECTED' if reasons else 'ELIGIBLE', 'cagey_tier_reasons': '; '.join(reasons)}
    if rule == TIER_RULE_NARROW:
        result['price_flag'] = flag
    return result


def value_tier_item(item: Dict[str, object], context: Optional[Mapping], correction: bool,
                    tier=False) -> Dict[str, object]:
    """`tier`: False (no cagey tier), True (value-v1) or a tier rule name."""
    """Annotate one v27 row; re-price derived plus lines (>= +1.0) from the corrected matrix."""
    out = {**item, **{c: None for c in VALUE_COLUMNS}, 'qualified_only_by_correction': False,
           'fair_odds_uncorrected': item.get('fair_odds'), 'selection_policy_version': POLICY,
           'cagey_tier_decision': None, 'cagey_tier_reasons': None, 'in_value_tier': None,
           'pinnacle_fair_odds': item.get('fair_odds') if item.get('reference_type') == 'a' else None}
    if context is not None:
        out.update(corrected_cagey_score=context['score'], corrected_fit=context['fit'])
        out.update(corrected_price(context, item['handicap_side'], float(item['handicap_line']),
                                   item.get('offered_decimal_odds'), item.get('per_stake_cost', 0.0)))
    if tier:
        out.update(tier_candidate(item, out, context, TIER_RULE_VALUE if tier is True else tier))
    if context is None:
        return out
    line, price = float(item['handicap_line']), item.get('offered_decimal_odds')
    if item.get('reference_type') in ('a', 'b') and item.get('fair_probability') is not None:
        out['corrected_vs_pinnacle_gap'] = out['corrected_fair_probability'] - item['fair_probability']
    if not (correction and item.get('reference_type') == 'c' and line >= CORRECTED_MIN_LINE and context['fit_b']):
        return out
    q = out['corrected_fair_probability']
    fair = 1 / q
    reasons = [r for r in str(item.get('rejection_reasons') or '').split('; ') if r and r not in PRICE_REASONS]
    out.update(reference_type='c-cagey', reference_market='market-implied fit B, cagey-corrected',
               fair_probability=q, fair_probability_shin=None, fair_odds=fair,
               minimum_odds=fair * (1 + v27.MIN_EDGE_DERIVED), predicted_probability=q)
    if price is not None:
        out['edge'] = price * q - 1
        if price > v27.MAX_FAIR_RATIO * fair:
            reasons.append('offered price above 1.15 x fair odds')
        if out['edge'] + TOLERANCE < v27.MIN_EDGE_DERIVED:
            reasons.append('edge below 3%')
    out['rejection_reasons'] = _ordered(reasons)
    out['decision'] = 'REJECTED' if out['rejection_reasons'] else 'ELIGIBLE'
    out['qualified_only_by_correction'] = item.get('decision') == 'REJECTED' and out['decision'] == 'ELIGIBLE'
    return out


# ---------------------------------------------------------------------------
# Correction monitoring (evidence only; never read by a decision)
# ---------------------------------------------------------------------------

MONITOR_FILE = 'cagey_correction_monitoring.csv'
MONITOR_VERSION = 'cagey-correction-monitoring-v1'
MONITOR_LINES = (1.0, 1.25, 1.5, 1.75, 2.0)
MONITOR_BOOKS = ('Pinnacle', '1xBet')


def _line_key(side: str, line: float) -> str:
    return f'{side}_plus_{line:g}'.replace('.', '_')


MONITOR_PRICE_COLUMNS = [f'{_line_key(side, line)}_{kind}' for side in ('home', 'away') for line in MONITOR_LINES
                         for kind in ('corrected_fair_odds', 'uncorrected_fair_odds', 'pinnacle_odds', 'pinnacle_odds_utc',
                                      'onexbet_odds', 'onexbet_odds_utc')]
BOOK_COLUMNS = {'Pinnacle': 'pinnacle_odds', '1xBet': 'onexbet_odds'}


def usable_quote(stamp, generated, kickoff, strict=False) -> bool:
    """A bookmaker price counts as pre-match evidence only if its quote was fresh at generation
    (the selection freshness rule) and timestamped before kickoff; `strict` (observed-by-cutoff-v2)
    also requires it to be stamped at or before generation."""
    from quote_freshness import quote_is_fresh, quote_utc
    when, kick = quote_utc(stamp), quote_utc(kickoff)
    return (when is not None and kick is not None and when < kick and quote_is_fresh(stamp, generated)
            and not (strict and when > quote_utc(generated)))
MONITOR_COLUMNS = ['monitoring_version', 'generated_at_utc', 'league', 'home_team', 'away_team', 'fixture_id',
                   'kickoff_utc', 'model_version', 'quintile_model_sha256', 'status', 'exclusion_reason', 'fit',
                   'latest_input_quote_utc', 'corrected_p2', 'corrected_p3', 'uncorrected_p2', 'uncorrected_p3',
                   'corrected_cagey_quintile', *MONITOR_PRICE_COLUMNS]


def monitoring_record(row: Mapping, items: List[Mapping], fit: mi.Fit, fit_info: Mapping, now: pd.Timestamp,
                      context: Optional[Mapping], model: Mapping, quintiles: Mapping,
                      *, used_inputs_only=False, strict=False) -> Dict[str, object]:
    """One fixture's pre-match evidence, from the distribution and correction this run already computed."""
    from quote_freshness import quote_utc
    inputs = context['input_stamps'] if used_inputs_only and context is not None else fit_info['stamps']
    stamps = [t for t in (quote_utc(s) for s in inputs) if t is not None]
    record = {c: None for c in MONITOR_COLUMNS}
    record.update({k: row.get(k) for k in ('league', 'home_team', 'away_team', 'fixture_id', 'kickoff_utc')},
                  monitoring_version=MONITOR_VERSION, generated_at_utc=now.isoformat(), model_version=model['version'],
                  quintile_model_sha256=quintiles['model_sha256'],
                  latest_input_quote_utc=max(stamps).isoformat() if stamps else None)
    if used_inputs_only and context is not None and (
            not stamps or (max(stamps) - min(stamps)).total_seconds() / 60 > v27.MAX_QUOTE_SKEW_MINUTES):
        record.update(status='UNUSABLE', exclusion_reason='corrected distribution inputs unavailable or more than 10 minutes apart')
        return record
    if strict and stamps and max(stamps) > now:
        record.update(status='UNUSABLE', exclusion_reason='distribution inputs timestamped after evaluation')
        return record
    if context is None:
        reasons = '; '.join(dict.fromkeys(fit.reasons + fit_info['fit_a'].reasons))
        record.update(status='UNUSABLE', exclusion_reason=f'no usable market-implied fit ({reasons or "missing quotes"})')
        return record
    margins, corrected, raw = context['margins'], context['probs'], context['uncorrected_probs']
    record.update(status='USABLE', exclusion_reason='', fit=context['fit'],
                  corrected_p2=context['score'], corrected_p3=nm.margin_tail(margins, corrected, 3),
                  uncorrected_p2=nm.margin_tail(margins, raw, 2), uncorrected_p3=nm.margin_tail(margins, raw, 3),
                  corrected_cagey_quintile=nm.quintile_label(context['score'], quintiles['boundaries']))
    # Only prices whose own quote passes the freshness and pre-kickoff checks; each keeps its timestamp.
    offered = {}
    for item in items:
        book, price, stamp = item.get('bookmaker'), item.get('offered_decimal_odds'), item.get('offered_last_update_utc')
        if (book in MONITOR_BOOKS and pd.notna(price) and item.get('handicap_side') in ('home', 'away')
                and usable_quote(stamp, now, row.get('kickoff_utc'), strict)):
            offered.setdefault((item['handicap_side'], float(item['handicap_line']), book), (price, stamp))
    for side in ('home', 'away'):
        for line in MONITOR_LINES:
            key = _line_key(side, line)
            record[f'{key}_corrected_fair_odds'] = nm.price_distribution(margins, corrected, side, line)['fair_odds']
            record[f'{key}_uncorrected_fair_odds'] = nm.price_distribution(margins, raw, side, line)['fair_odds']
            for book, column in BOOK_COLUMNS.items():
                price, stamp = offered.get((side, line, book), (None, None))
                record[f'{key}_{column}'], record[f'{key}_{column}_utc'] = price, stamp
    return record


def write_monitoring(records: List[Mapping], raw: Path) -> List[Mapping]:
    from performance_tracking import write_csv
    write_csv(Path(raw) / MONITOR_FILE, list(records), MONITOR_COLUMNS)
    return list(records)


def record_monitoring(summary: Dict[str, object], records: List[Mapping], raw: Path) -> None:
    """Write a v28 run's monitoring records and bind their version into its immutable summary.

    Runs generated before monitoring existed carry no version, so their replay never requires the file.
    """
    if summary.get('selection_policy_version') != POLICY:
        return
    write_monitoring(records, raw)
    summary['correction_monitoring_version'] = MONITOR_VERSION


def make_transform(model: Optional[Mapping], settings: Mapping, monitor: Optional[list] = None, cost=0.0,
                   policy: Optional[Mapping] = None):
    quintiles = nm.load_quintiles(model) if monitor is not None and model is not None else None
    per_market = value_rule(settings) in (VALUE_RULE_PER_MARKET, *PROFIT_RULES)
    strict = timing_rule(settings) == TIMING_RULE_CUTOFF
    method = devig_method(settings)
    live = correction_live(settings)
    corrections = correction_models(settings, model)
    quintile_sets = {CORRECTION_D: quintiles}

    def transform(row, items, pin, fit, fit_info, now) -> List[Dict[str, object]]:
        # The cagey tier's own grid. Live D (proportional) it is the fixture's fit, exactly as before. Another
        # method (D_pow2 where cagey_correction_live puts it, or an offline candidate's devig_method) refits it:
        # the cagey context changes (and with it the c-cagey fair price of derived plus lines, which is the
        # corrected grid's by definition); every other value figure keeps `fit`. D_pow2 whose power fit B fails
        # its fit check falls back to D for the fixture (cagey_basis).
        name = None if live is None else live[correction_scope(row.get('league'))]
        name, row_model, row_method, cagey_fit, cagey_info, fallback = cagey_basis(
            name, corrections, pin, fit, fit_info, now, strict, method)
        context = corrected_context(pin, cagey_fit, cagey_info, row_model, row_method) if row_model is not None else None
        if context is None:
            fallback = None  # D could not price it either (e.g. no Pinnacle 1X2 or O/U 2.5): no cagey figures, as before
        # Shadow: D on the same fixture wherever another correction is live (reporting and the rollback trigger).
        shadow = (corrected_context(pin, fit, fit_info, model) if name not in (None, CORRECTION_D) and model is not None
                  else None)
        raw_context = None
        if fit.usable:
            margins, probs = mi.margin_distribution(fit.matrix)
            raw_context = {'margins': margins, 'probs': probs, 'input_stamps': list(fit_info['input_stamps'].values())}
        if monitor is not None and row_model is not None:
            if name not in quintile_sets:
                quintile_sets[name] = nm.load_quintiles(row_model)
            record_fit, record_info = (fit, fit_info) if name in (None, CORRECTION_D) else (cagey_fit, cagey_info)
            monitor.append(monitoring_record(row, items, record_fit, record_info, now, context, row_model,
                           quintile_sets[CORRECTION_D if name is None else name],
                           used_inputs_only=settings['price_edge_execution_version'] >= EXECUTION_VERSION,
                           strict=strict))
        expanded = settings['cagey_tier_enabled'] and tier_rule(settings) in EXPANDED_RULES
        if expanded and context is not None:
            from cagey_tier_v3 import corrected_grid
            source = cagey_fit if cagey_fit.usable else cagey_info['fit_a']
            context = {**context, 'matrix': corrected_grid(context, source.matrix)}
            if tier_rule(settings) in TIER_MARKET_BASIS_RULES:
                context['uncorrected_matrix'] = source.matrix
        tier = tier_rule(settings) if settings['cagey_tier_enabled'] and not expanded else False
        out = []
        for item in items:
            if settings['price_edge_execution_version'] >= EXECUTION_VERSION:
                item = {**item, 'per_stake_cost': cost}
            decision = value_tier_item(item, context, settings['cagey_correction_enabled'], tier)
            if live is not None:
                decision.update(shadow_fields(name, context, shadow, item, fallback))
            if per_market:
                apply_group_threshold(decision)
            if settings['price_edge_execution_version'] >= EXECUTION_VERSION:
                if raw_context is not None:
                    priced = nm.price_distribution(raw_context['margins'], raw_context['probs'],
                                                   item['handicap_side'], float(item['handicap_line']))
                    decision.update({'uncorrected_' + key: priced[key]
                                     for key in ('p_win', 'p_half_win', 'p_push', 'p_half_loss', 'p_loss')})
                    price = item.get('offered_decimal_odds')
                    decision.update(uncorrected_fit='B', uncorrected_expected_profit=None if price is None else
                        (priced['p_win'] + priced['p_half_win'] / 2) * (price - 1)
                        - priced['p_loss'] - priced['p_half_loss'] / 2 - cost)
                apply_execution_checks(decision, context, raw_context)
            out.append(decision)
        if per_market:
            execution = settings['price_edge_execution_version'] >= EXECUTION_VERSION
            for decision in over_1_5_items(row, pin, fit, fit_info, now, policy, cost if execution else 0.0, execution):
                if execution:
                    apply_execution_checks(decision, context, raw_context)
                out.append(decision)
        if value_rule(settings) in LOCAL_RESEARCH_RULES:
            from profit_shortlist import dc12_candidates
            extra = dc12_candidates(row, pin, fit, fit_info, now, policy)
            if live is not None:
                extra = [{**item, **shadow_fields(name, context, shadow, item, fallback)} for item in extra]
            out.extend(extra)
        if strict:
            for decision in out:
                apply_cutoff_timing(decision, fit_info, context, now)
        if expanded:
            from cagey_tier_v3 import annotate
            for decision in out:
                annotate(decision, context, row, now, policy, cost, rule=tier_rule(settings), pin=pin,
                         **({} if method == mi.DEVIG_PROPORTIONAL else {'method': method}))
        for decision in out:
            apply_market_exclusions(decision, settings)
        return out
    return transform


def apply_cutoff_timing(item: Dict[str, object], fit_info: Mapping, context: Optional[Mapping], now) -> None:
    """observed-by-cutoff-v2: reject a decision that uses any quote stamped after the evaluation clock.

    Value decision: the offer, its Pinnacle reference and, for fit-priced lines (c, c-cagey), the fit's
    inputs. Cagey tier: the offer, its Pinnacle reference and the corrected distribution's inputs.
    """
    own = [item.get('offered_last_update_utc'), item.get('pinnacle_last_update_utc')]
    fit_inputs = list((fit_info.get('input_stamps') or {}).values())
    used = own + (fit_inputs if item.get('reference_type') in ('c', 'c-cagey') else [])
    if any(after(s, now) for s in used):
        item['rejection_reasons'] = _ordered([*str(item.get('rejection_reasons') or '').split('; '), FUTURE_REASON])
        item['decision'] = 'REJECTED'
        item['qualified_only_by_correction'] = False
    if item.get('cagey_tier_decision'):
        tier_inputs = own + (list(context['input_stamps']) if context is not None else [])
        if any(after(s, now) for s in tier_inputs):
            reason = FUTURE_REASON if any(after(s, now) for s in own) else FUTURE_TIER_REASON
            item['cagey_tier_reasons'] = '; '.join(filter(None, [text_or_none(item.get('cagey_tier_reasons')), reason]))
            item['cagey_tier_decision'] = 'REJECTED'


def apply_group_threshold(item: Dict[str, object]) -> None:
    """per-market-v2: tag the market group; every priced candidate qualifies at a 1% edge.

    That covers every group and every fair reference: Pinnacle (a/b), the market-implied fit (c) and the
    cagey-corrected fit (c-cagey). The data guards and their reasons are untouched.
    """
    item['value_market_group'] = market_group(item)
    edge, fair = item.get('edge'), item.get('fair_odds')
    if item.get('reference_type') is None or edge is None:
        return
    reasons = [r for r in str(item.get('rejection_reasons') or '').split('; ') if r and not r.startswith('edge below ')]
    if edge + TOLERANCE < GROUP_MIN_EDGE:
        reasons.append(f'edge below {GROUP_MIN_EDGE:.0%}')
    item.update(min_edge=GROUP_MIN_EDGE, minimum_odds=fair * (1 + GROUP_MIN_EDGE) if fair else None,
                rejection_reasons=_ordered(reasons), decision='REJECTED' if reasons else 'ELIGIBLE')
    if item.get('reference_type') == 'c-cagey':
        # Qualified only because of the correction: the uncorrected fair price would not give 1%.
        price, uncorrected = item.get('offered_decimal_odds'), item.get('fair_odds_uncorrected')
        plain = price / uncorrected - 1 if price and uncorrected else None
        item['qualified_only_by_correction'] = bool(
            item['decision'] == 'ELIGIBLE' and (plain is None or plain + TOLERANCE < GROUP_MIN_EDGE))


def over_1_5_offers(row: Mapping, policy: Mapping) -> List[tuple]:
    """Allowed-book over 1.5 prices: (bookmaker, price, stamp), newest per book (main market on ties)."""
    from asian_handicap import bookmaker
    from quote_freshness import quote_utc
    from quote_policy import usable_bookmaker
    best = {}
    for quote in v27._json_list(row.get('price_edge_quotes')):
        if not isinstance(quote, dict) or quote.get('market') != 'totals' or quote.get('point') != 1.5:
            continue
        name = bookmaker(quote.get('bookmaker'))
        price = v27._price((quote.get('prices') or {}).get('over'))
        if name is None or price is None or not usable_bookmaker(name, policy):
            continue
        when = quote_utc(quote.get('last_update_utc'))
        rank = (when or pd.Timestamp.min.tz_localize('UTC'), quote.get('market_key') == 'totals')
        if name not in best or rank > best[name][0]:
            best[name] = (rank, (name, price, quote.get('last_update_utc')))
    return [offer for _, offer in sorted(best.values(), key=lambda v: v[1][0])]


def over_1_5_items(row: Mapping, pin: Mapping, fit: mi.Fit, fit_info: Mapping, now: pd.Timestamp, policy: Mapping,
                   cost: float, settlement: bool) -> List[Dict[str, object]]:
    """per-market-v2 over 1.5 candidates priced against Pinnacle's own over/under 1.5 (fail closed).

    Guards are v27's: kick-off window, fresh offer, fresh Pinnacle pair, Pinnacle overround [1.00, 1.10],
    quotes at most 10 minutes apart, offered <= 1.15 x fair, odds <= 3.00; then edge >= 1%.
    """
    from ah_close_backtest import devig_shin
    from quote_freshness import quote_is_fresh, quote_utc
    base = {**v27.fixture_base(row, pin, fit, fit_info, now), 'selection_policy_version': POLICY,
            **{c: None for c in VALUE_COLUMNS}, 'qualified_only_by_correction': False,
            'cagey_tier_decision': None, 'cagey_tier_reasons': None, 'in_value_tier': None, 'pinnacle_fair_odds': None}
    kickoff = quote_utc(row.get('kickoff_utc'))
    in_window = kickoff is not None and (now + pd.Timedelta(minutes=v27.MIN_MINUTES) <= kickoff
                                         <= now + pd.Timedelta(hours=shortlist_window.hours()))
    ref = pin.get('ou15')
    p_over_fit = None
    if settlement and fit.usable:
        goals = np.arange(fit.matrix.shape[0])
        p_over_fit = float(fit.matrix[(goals[:, None] + goals[None, :]) >= 2].sum() / fit.matrix.sum())
    model_p = v27._price(row.get('p_over_1_5'))
    model_p = None if model_p is None else float(row.get('p_over_1_5'))
    items = []
    for name, price, stamp in over_1_5_offers(row, policy):
        reasons = [] if in_window else [shortlist_window.rejection_reason()]
        item = {**base, 'market': OVER_1_5, 'market_to_bet': OVER_1_5, 'ah_equivalent': None, 'handicap_side': None,
                'handicap_line': None, 'side_role': None, 'source_market': 'totals', 'bookmaker': name,
                'offered_decimal_odds': price, 'offered_last_update_utc': stamp,
                'offered_quote_age_minutes': v27._age_minutes(stamp, now), 'tagged_probe': False,
                'value_market_group': GROUP_OVER_1_5, 'per_stake_cost': cost}
        if not quote_is_fresh(stamp, now):
            reasons.append('offered quote stale')
        if ref is None:
            reasons.append(v27.NO_REFERENCE)
            item.update(fair_probability=None, fair_odds=None, edge=None, reference_type=None)
        else:
            over, under, ref_stamp = ref
            q = devig_proportional(over, under)[0]
            fair = 1 / q
            overround = 1 / over + 1 / under
            item.update(reference_type='a', reference_market='Pinnacle O/U 1.5', fair_probability=q,
                        fair_probability_shin=devig_shin(over, under)[0], fair_odds=fair, min_edge=GROUP_MIN_EDGE,
                        minimum_odds=fair * (1 + GROUP_MIN_EDGE), pinnacle_overround=overround,
                        pinnacle_last_update_utc=ref_stamp, pinnacle_quote_age_minutes=v27._age_minutes(ref_stamp, now),
                        edge=price * q - 1, edge_shin=price * devig_shin(over, under)[0] - 1)
            if not quote_is_fresh(ref_stamp, now):
                reasons.append('Pinnacle quote stale')
            low, high = v27.PINNACLE_OVERROUND
            if not low <= overround <= high:
                reasons.append('Pinnacle overround outside [1.00, 1.10]')
            offered, pinned = quote_utc(stamp), quote_utc(ref_stamp)
            skew = abs((offered - pinned).total_seconds()) / 60 if offered is not None and pinned is not None else None
            item['quote_skew_minutes'] = skew
            if skew is None or skew > v27.MAX_QUOTE_SKEW_MINUTES:
                reasons.append('offered and Pinnacle quotes more than 10 minutes apart')
            if price > v27.MAX_FAIR_RATIO * fair:
                reasons.append('offered price above 1.15 x fair odds')
            if price > v27.MAX_ODDS:
                reasons.append('offered odds above 3.00')
            if item['edge'] + TOLERANCE < GROUP_MIN_EDGE:
                reasons.append(f'edge below {GROUP_MIN_EDGE:.0%}')
        q = item.get('fair_probability')
        item.update(pinnacle_no_loss_probability=q, p_no_loss=q, rank_probability=q, predicted_probability=q,
                    probability_basis='pinnacle_fair_win_share', model_win_share=model_p,
                    model_vs_pinnacle_gap=None if model_p is None or q is None else model_p - q,
                    rejection_reasons=_ordered(reasons), decision='REJECTED' if reasons else 'ELIGIBLE')
        if settlement:
            # Execution v2 settlement fields from fit B, as for every other uncorrected value pick (staking).
            if p_over_fit is not None:
                item.update(uncorrected_fit='B', uncorrected_p_win=p_over_fit, uncorrected_p_half_win=0.0,
                            uncorrected_p_push=0.0, uncorrected_p_half_loss=0.0, uncorrected_p_loss=1 - p_over_fit,
                            uncorrected_expected_profit=p_over_fit * (price - 1) - (1 - p_over_fit) - cost)
        items.append(item)
    return items


def apply_execution_checks(item: Dict[str, object], context: Optional[Mapping], raw_context: Optional[Mapping] = None) -> None:
    """v28 execution v2: synchronise every used correction input with the offer.

    Cost qualification/sizing use the distribution matching the fair reference;
    direct Pinnacle price edge remains separately reported as a gross statistic.
    """
    from quote_freshness import quote_utc
    offer = quote_utc(item.get('offered_last_update_utc'))
    for prefix, distribution in (('corrected', context), ('uncorrected', raw_context)):
        stamps = [quote_utc(s) for s in distribution['input_stamps']] if distribution else []
        times = [offer, *stamps]
        skew = (max(times) - min(times)).total_seconds() / 60 if times and all(t is not None for t in times) else None
        synchronized = bool(stamps) and skew is not None and skew <= v27.MAX_QUOTE_SKEW_MINUTES
        item[prefix + '_input_timing_status'] = 'SYNCHRONIZED' if synchronized else 'UNAVAILABLE_OR_UNSYNCHRONIZED'
        item[prefix + '_input_quote_skew_minutes'] = skew
    item['price_edge_execution_version'] = EXECUTION_VERSION
    basis = settlement_basis(item)
    prefix = basis.removesuffix('_matrix')
    item.update(value_probability_basis=basis, value_expected_profit=item.get(prefix + '_expected_profit'))
    if item.get('cagey_tier_decision') and item['corrected_input_timing_status'] != 'SYNCHRONIZED':
        item['cagey_tier_reasons'] = '; '.join(filter(None, [item['cagey_tier_reasons'],
                                            'corrected distribution inputs and offer more than 10 minutes apart or unavailable']))
        item['cagey_tier_decision'] = 'REJECTED'
    if item.get('per_stake_cost', 0) > 0:
        expected = item['value_expected_profit']
        reason = ('net profit unavailable without synchronized settlement inputs' if item[prefix + '_input_timing_status'] != 'SYNCHRONIZED'
                  else 'expected profit after stake cost below 0' if expected is None or expected + TOLERANCE < 0 else None)
        if reason:
            item['rejection_reasons'] = '; '.join(filter(None, [item.get('rejection_reasons'), reason]))
            item['decision'] = 'REJECTED'
            item['qualified_only_by_correction'] = False


def _tier_rank(frame: pd.DataFrame) -> pd.DataFrame:
    """Safest first: corrected no-loss probability, then expected profit, then odds."""
    if 'cagey_no_loss_probability' in frame:
        return frame.sort_values(['cagey_no_loss_probability','cagey_expected_return','offered_decimal_odds',
                                  'kickoff_utc','market','bookmaker'],ascending=[False,False,False,True,True,True],kind='stable')
    return frame.sort_values(['corrected_no_loss_probability', 'corrected_expected_profit', 'offered_decimal_odds',
                              'kickoff_utc', 'market', 'bookmaker'],
                             ascending=[False, False, False, True, True, True], kind='stable')


def apply_cagey_tier(decisions: pd.DataFrame, selected: pd.DataFrame, now: pd.Timestamp,
                     model: Mapping, rule: str = TIER_RULE_VALUE) -> Dict[str, object]:
    """Run-level cutoff and one-per-fixture selection for the cagey tier (updates `decisions`)."""
    if rule in EXPANDED_RULES:
        from cagey_tier_v3 import select
        return select(decisions, selected, rule=rule)
    if rule == TIER_RULE_NARROW:
        return _apply_narrow_tier(decisions, selected, now)
    from performance_tracking import fixture_key
    for column in TIER_COLUMNS:
        decisions[column] = decisions[column].astype(object)
    keys = decisions.apply(fixture_key, axis=1) if len(decisions) else pd.Series(dtype=str)
    kick = pd.to_datetime(decisions.kickoff_utc, utc=True, errors='coerce')
    in_window = (kick >= now + pd.Timedelta(minutes=v27.MIN_MINUTES)) & (kick <= now + pd.Timedelta(hours=shortlist_window.hours()))
    scored = in_window & decisions.corrected_cagey_score.notna()
    scores = (pd.DataFrame({'_fixture': keys[scored], 'score': decisions.corrected_cagey_score[scored]})
              .drop_duplicates('_fixture').score.astype(float))
    run_p20 = float(scores.quantile(TIER_QUANTILE)) if len(scores) else None
    training_p20 = float(model['training_cagey_p20'])
    cutoff = min(run_p20, training_p20) if run_p20 is not None else None
    candidates = decisions.cagey_tier_decision.notna()
    picked = set(selected.apply(fixture_key, axis=1)) if len(selected) else set()
    decisions.loc[candidates, 'in_value_tier'] = keys[candidates].isin(picked)
    score = pd.to_numeric(decisions.corrected_cagey_score, errors='coerce')
    cagey = score <= cutoff + TOLERANCE if cutoff is not None else pd.Series(False, index=decisions.index)
    for idx in decisions.index[candidates & ~cagey]:
        prior = decisions.at[idx, 'cagey_tier_reasons']
        decisions.at[idx, 'cagey_tier_reasons'] = '; '.join(filter(None, [prior, 'not among the cagiest 20% of fixtures']))
        decisions.at[idx, 'cagey_tier_decision'] = 'REJECTED'
    eligible = decisions.loc[decisions.cagey_tier_decision == 'ELIGIBLE'].copy()
    # Index-aligned: assign() of a Series onto an empty frame would adopt every row.
    eligible['_fixture'] = keys.reindex(eligible.index)
    chosen = _tier_rank(eligible).drop_duplicates('_fixture').index
    decisions.loc[eligible.index, 'cagey_tier_decision'] = 'NOT_SELECTED'
    decisions.loc[chosen, 'cagey_tier_decision'] = 'SHORTLISTED'
    return {'enabled': True, 'n_shortlisted': int(len(chosen)), 'fixtures_in_window': int(len(scores)),
            'cutoff_run_p20': run_p20, 'cutoff_training_p20': training_p20, 'cutoff_used': cutoff,
            'in_both_tiers': int(decisions.loc[chosen, 'in_value_tier'].fillna(False).astype(bool).sum()),
            'even_odds_picks': int(decisions.loc[chosen, 'even_odds'].fillna(False).astype(bool).sum()),
            'rule': 'cagiest 20% of this run (never above the training 20th percentile); AH +1..+2.25 at Pinnacle '
                    'or 1xBet; expected profit >= 0 and no-loss >= 85% under the corrected matrix; one per fixture'}


def _apply_narrow_tier(decisions: pd.DataFrame, selected: pd.DataFrame, now: pd.Timestamp) -> Dict[str, object]:
    """narrow-63-flagged-v2: every in-window fixture with P(narrow) >= 63%, its safest guarded line, price flagged."""
    from performance_tracking import fixture_key
    for column in tier_columns(TIER_RULE_NARROW):
        decisions[column] = decisions[column].astype(object)
    keys = decisions.apply(fixture_key, axis=1) if len(decisions) else pd.Series(dtype=str)
    kick = pd.to_datetime(decisions.kickoff_utc, utc=True, errors='coerce')
    in_window = (kick >= now + pd.Timedelta(minutes=v27.MIN_MINUTES)) & (kick <= now + pd.Timedelta(hours=shortlist_window.hours()))
    score = pd.to_numeric(decisions.corrected_cagey_score, errors='coerce')
    scored = in_window & score.notna()
    fixtures = pd.DataFrame({'_fixture': keys[scored], 'score': score[scored]}).drop_duplicates('_fixture')
    cutoff = 1 - TIER_MIN_NARROW
    candidates = decisions.cagey_tier_decision.notna()
    picked = set(selected.apply(fixture_key, axis=1)) if len(selected) else set()
    decisions.loc[candidates, 'in_value_tier'] = keys[candidates].isin(picked)
    narrow = score <= cutoff + TOLERANCE
    for idx in decisions.index[candidates & ~narrow]:
        prior = decisions.at[idx, 'cagey_tier_reasons']
        decisions.at[idx, 'cagey_tier_reasons'] = '; '.join(
            filter(None, [prior, f'P(narrow) below {TIER_MIN_NARROW:.0%}']))
        decisions.at[idx, 'cagey_tier_decision'] = 'REJECTED'
    eligible = decisions.loc[decisions.cagey_tier_decision == 'ELIGIBLE'].copy()
    eligible['_fixture'] = keys.reindex(eligible.index)
    chosen = _tier_rank(eligible).drop_duplicates('_fixture').index
    decisions.loc[eligible.index, 'cagey_tier_decision'] = 'NOT_SELECTED'
    decisions.loc[chosen, 'cagey_tier_decision'] = 'SHORTLISTED'
    flags = decisions.loc[chosen, 'price_flag']
    return {'enabled': True, 'n_shortlisted': int(len(chosen)), 'fixtures_in_window': int(len(fixtures)),
            'fixtures_at_or_above_cutoff': int((fixtures.score <= cutoff + TOLERANCE).sum()),
            'min_p_narrow': TIER_MIN_NARROW, 'cutoff_used': cutoff,
            'value_picks': int((flags == PRICE_VALUE).sum()), 'below_fair_picks': int((flags == PRICE_BELOW_FAIR).sum()),
            'in_both_tiers': int(decisions.loc[chosen, 'in_value_tier'].fillna(False).astype(bool).sum()),
            'even_odds_picks': int(decisions.loc[chosen, 'even_odds'].fillna(False).astype(bool).sum()),
            'rule': f'every fixture with P(narrow) >= {TIER_MIN_NARROW:.0%} (corrected cagey score <= {cutoff:.2f}) in '
                    f'the 20-minute to {shortlist_window.hours():g}-hour window; its safest AH +1..+2.25 line at Pinnacle or 1xBet after the data '
                    'guards; price_flag says whether expected profit after stake cost under the corrected matrix is >= 0 (value) or '
                    'not (below fair); one per fixture',
            'rule_version': TIER_RULE_NARROW}


def tier_no_loss_column(frame: pd.DataFrame) -> str:
    """The cagey tier's own no-loss probability: the column `_tier_rank` ranks by."""
    return 'cagey_no_loss_probability' if 'cagey_no_loss_probability' in frame else 'corrected_no_loss_probability'


def label_tier_probabilities(picks: pd.DataFrame) -> pd.DataFrame:
    """Cagey rows show the cagey tier's own probabilities in the shared probability columns (reporting only).

    Reads only columns already on the rows and writes only the relabelled ones; every cagey decision, rank,
    settlement probability and stake is computed before this and never reads these columns.
    """
    out = picks.copy()
    research = out.get('profit_probability', pd.Series(index=out.index, dtype=float)).notna()
    original = out.get('p_no_loss', pd.Series(index=out.index, dtype=float))
    out['research_p_no_loss'] = pd.to_numeric(original.where(research), errors='coerce')
    own = pd.to_numeric(out.get(tier_no_loss_column(out), pd.Series(index=out.index, dtype=float)), errors='coerce')
    for column in TIER_OWN_PROBABILITY_COLUMNS:
        out[column] = own
    basis = out.get('cagey_probability_basis', pd.Series(index=out.index, dtype=object))
    out['probability_basis'] = basis.astype(object).where(basis.notna(), 'corrected_matrix')
    return out


def cagey_tier_list(decisions: pd.DataFrame, labels: Optional[str] = TIER_LABELS_VERSION) -> pd.DataFrame:
    """The cagey-tier shortlist (separate from the value tier), safest first.

    `labels` is the run's recorded `cagey_tier_labels_version`; None reproduces files written before it.
    """
    if labels not in TIER_LABELS_VERSIONS:
        raise ValueError('Unknown cagey-tier labels version')
    expanded = 'cagey_tier_rule' in decisions and (decisions.empty or decisions.cagey_tier_rule.isin(EXPANDED_RULES).any())
    recorded = decisions.cagey_tier_rule.dropna() if expanded else pd.Series(dtype=str)
    rule = (recorded.iloc[0] if len(recorded) else TIER_RULE_NO_GATE if 'narrow_support_version' in decisions else TIER_RULE_EXPANDED) if expanded else TIER_RULE_NARROW if 'price_flag' in decisions else TIER_RULE_VALUE
    if 'cagey_tier_decision' not in decisions:
        return pd.DataFrame(columns=tier_output_columns(rule))
    picks = _tier_rank(decisions.loc[decisions.cagey_tier_decision == 'SHORTLISTED'])
    # The no-loss research rule's own columns stay on the value list, so the cagey file keeps its columns.
    from profit_shortlist import NO_LOSS_COLUMNS
    from research_no_loss_live import A2_COLUMNS, NO_LOSS_MODEL_COLUMNS
    picks = picks.drop(columns=[c for c in [*NO_LOSS_COLUMNS, *NO_LOSS_MODEL_COLUMNS, *A2_COLUMNS] if c in picks])
    columns = tier_output_columns(rule)
    result = picks.reindex(columns=list(dict.fromkeys([*columns, *picks.columns]))).reset_index(drop=True)
    if labels is not None:
        result = label_tier_probabilities(result)
    if expanded:
        from shortlist_schema import harmonize
        result = harmonize(result, 'cagey')
    return result


def no_loss_model_summary(decisions: pd.DataFrame) -> dict:
    """The run summary's record of C6S2 (Phase 12 B8): its version and fixtures per group (blend, C6 fallback,
    unavailable). Written only when a forecast carried the block."""
    from performance_tracking import fixture_key
    from research_no_loss_live import (A2_CALIBRATION_VERSION, A2_COLUMNS, A2_PARAMETERS_SHA256, A2_VERSION,
                                       CALIBRATION_VERSION, PARAMETERS_SHA256, VERSION)
    rows = decisions.loc[decisions['research_no_loss_group'].notna()]
    groups = {}
    for key, group in zip(rows.apply(fixture_key, axis=1) if len(rows) else [], rows['research_no_loss_group']):
        groups.setdefault(key, str(group))
    counts = pd.Series(list(groups.values()), dtype=object).value_counts()
    by_group = {str(k): int(v) for k, v in sorted(counts.items())}
    if A2_COLUMNS[0] in decisions:  # A2 (15 Dec 2026): the run's forecasts were frozen with A2 blocks
        return {'version': A2_VERSION, 'calibration_version': A2_CALIBRATION_VERSION,
                'parameters_sha256': A2_PARAMETERS_SHA256, 'fixtures_by_group': by_group,
                'offers_priced_by_a2': int(decisions['research_no_loss_model'].eq(A2_VERSION).sum())}
    return {'version': VERSION, 'calibration_version': CALIBRATION_VERSION, 'parameters_sha256': PARAMETERS_SHA256,
            'fixtures_by_group': by_group,
            'offers_priced_by_c6s2': int(decisions['research_no_loss_model'].eq(VERSION).sum())}


def research_view_summary(decisions: pd.DataFrame) -> dict:
    """The run summary's record of the research view (C6S2 everywhere, 9 Dec 2026): the view, and fixtures and
    offers per research_model (C6S2, C6 fallback). Written only when a forecast was frozen under the view; a replay
    reads the view from each forecast's own block, which is what this records."""
    from performance_tracking import fixture_key
    from research_no_loss_live import A2, A2_COLUMNS, VIEW_LIVE
    rows = decisions.loc[decisions['research_model'].notna()]
    fixtures = {}
    for key, model in zip(rows.apply(fixture_key, axis=1) if len(rows) else [], rows['research_model']):
        fixtures.setdefault(key, set()).add(str(model))
    by_fixture = pd.Series([' + '.join(sorted(v)) for v in fixtures.values()], dtype=object).value_counts()
    by_offer = rows['research_model'].astype(str).value_counts()
    return {'view': A2 if A2_COLUMNS[0] in decisions else VIEW_LIVE, 'fixtures_by_model': {str(k): int(v) for k, v in sorted(by_fixture.items())},
            'offers_by_model': {str(k): int(v) for k, v in sorted(by_offer.items())}}


def build_shortlist(predictions: pd.DataFrame, as_of, market_reliability=None, execution_policy=None, *,
                    settings: Optional[Mapping] = None, model: Optional[Mapping] = None,
                    monitor: Optional[list] = None):
    """Value tier and cagey tier. Returns (shortlist, decisions, summary); the tier is in `decisions`.

    `settings` defaults to cagey_correction_config.json; replays pass the run's recorded settings.
    `monitor`, when a list, receives one correction-monitoring record per fixture (evidence only).
    """
    lookahead = (shortlist_window.DEFAULT_HOURS if settings is None
                 else settings.get('shortlist_lookahead_hours', shortlist_window.LEGACY_HOURS))
    import finals  # nor does a final (finals.py), or an excluded league's forecast (league_shortlists.py), reach selection
    import league_shortlists
    if settings is None:  # the live run looks for finals; a replay leaves out the ones the run recorded
        settings = {**load_settings(), finals.SETTING: finals.found(predictions)}
    every = predictions
    listed = league_shortlists.apply(predictions, settings)
    predictions = finals.apply(listed, settings)
    with shortlist_window.scope(lookahead), v27.totals_fallback_scope(v27.recorded_totals_fallback(settings)):
        result = _build_shortlist(predictions, as_of, market_reliability, execution_policy, settings, model, monitor)
    return finals.record(league_shortlists.count_fixtures(result, every, listed), settings, every)


def totals_line_counts(decisions: pd.DataFrame) -> Dict[str, int]:
    """Fixtures by the totals line that fed their fit: 2.5, another line (the fallback) or none."""
    from performance_tracking import fixture_key
    if not len(decisions):
        return {'fitted_on_2_5': 0, 'fitted_on_main_line': 0, 'no_totals_line': 0}
    lines = decisions.assign(_fixture=decisions.apply(fixture_key, axis=1)).groupby('_fixture', sort=True)[
        v27.TOTALS_LINE_COLUMN].first()
    lines = pd.to_numeric(lines, errors='coerce')
    return {'fitted_on_2_5': int(lines.eq(2.5).sum()), 'fitted_on_main_line': int((lines.notna() & lines.ne(2.5)).sum()),
            'no_totals_line': int(lines.isna().sum())}


def totals_line_failures(decisions: pd.DataFrame) -> List[Dict[str, object]]:
    """Fixtures whose fallback fit B (on the main totals line) hit the residual limit and failed closed: one entry each,
    with the main line it tried and a one-line message for the run summary."""
    from performance_tracking import fixture_key
    if not len(decisions) or v27.TOTALS_LINE_COLUMN not in decisions:
        return []
    line = pd.to_numeric(decisions[v27.TOTALS_LINE_COLUMN], errors='coerce')
    reasons = decisions['fit_reasons'].fillna('').astype(str)
    failed = decisions.loc[line.notna() & line.ne(2.5) & reasons.str.contains(f'above {mi.MAX_RESIDUAL:.2f}')
                           & ~decisions['fit_usable'].fillna(False).astype(bool)]
    out = []
    for _, row in failed.assign(_fixture=failed.apply(fixture_key, axis=1) if len(failed) else None)             .drop_duplicates('_fixture').iterrows():
        main = float(row[v27.TOTALS_LINE_COLUMN])
        residual = pd.to_numeric(row.get('fit_max_residual'), errors='coerce')
        out.append({'league': row.get('league'), 'home_team': row.get('home_team'), 'away_team': row.get('away_team'),
                    'kickoff_utc': row.get('kickoff_utc'), 'main_line': main,
                    'max_residual': None if pd.isna(residual) else float(residual), 'fit_reasons': row.get('fit_reasons'),
                    'message': f"Totals-line fallback fit failed closed: {row.get('home_team')} v {row.get('away_team')} "
                               f"({row.get('league')}, {row.get('kickoff_utc')}) on Pinnacle's main totals line "
                               f"{main:g}, max residual {residual:.4f} above {mi.MAX_RESIDUAL:.2f}; no market fit for "
                               'this fixture.'})
    return out


def _build_shortlist(predictions, as_of, market_reliability, execution_policy, settings, model, monitor):
    settings = {**DEFAULT_SETTINGS, 'price_edge_execution_version': EXECUTION_VERSION,
                **(settings if settings is not None else load_settings())}
    exclusions = excluded_markets(settings)
    execution_version = settings['price_edge_execution_version']
    if type(execution_version) is not int or execution_version not in (1, EXECUTION_VERSION):
        raise ValueError('Unknown v28 price-edge execution version')
    from quote_policy import load_policy, validate_policy
    policy = load_policy() if execution_policy is None else validate_policy(dict(execution_policy))
    cost = policy['per_stake_cost_bps'] / 10000 if execution_version == EXECUTION_VERSION else 0.0
    switched_on = settings['cagey_correction_enabled'] or settings['cagey_tier_enabled']
    # Runs that record the totals-line fallback switch (on or off) carry the fit_totals_line column; older runs don't.
    totals_recorded = settings.get(v27.TOTALS_FALLBACK_SETTING) is not None
    fit_columns = [v27.TOTALS_LINE_COLUMN] if totals_recorded else []
    per_market = value_rule(settings) in (VALUE_RULE_PER_MARKET, *PROFIT_RULES)
    group = dict(group_column='value_market_group') if per_market else {}
    groups = VALUE_GROUP_COLUMNS if per_market else []
    if not switched_on:
        uses_transform = bool(exclusions) or execution_version == EXECUTION_VERSION or per_market or timing_rule(settings) != TIMING_RULE_SKEW
        selected, decisions, summary = v27.build_shortlist(
            predictions, as_of, market_reliability, policy,
            transform=make_transform(None, settings, cost=cost, policy=policy) if uses_transform else None,
            extra_columns=[*VALUE_COLUMNS, *TIER_COLUMNS, *groups,
                           *(EXECUTION_COLUMNS if execution_version == EXECUTION_VERSION else []), *fit_columns]
            if uses_transform else fit_columns, cutoff=timing_rule(settings) == TIMING_RULE_CUTOFF, **group)
    else:
        model = model or (nm.load(settings['model_version']) if settings.get('model_version') else nm.production_model())
        live = correction_live(settings)
        selected, decisions, summary = v27.build_shortlist(
            predictions, as_of, market_reliability, policy,
            transform=make_transform(model, settings, monitor, cost, policy=policy),
            extra_columns=[*VALUE_COLUMNS, *tier_columns(tier_rule(settings)), *groups,
                           *(EXECUTION_COLUMNS if execution_version == EXECUTION_VERSION else []),
                           *(SHADOW_COLUMNS if live is not None else []), *fit_columns],
            cutoff=timing_rule(settings) == TIMING_RULE_CUTOFF, **group)
        if live is not None:
            # Recorded so replays reproduce it; runs before 17 Nov 2026 record nothing and used D everywhere.
            table = settings.get('cagey_corrections') or {}
            summary.update(cagey_correction_live=live, cagey_corrections={
                name: {'model_version': model['version'] if name == CORRECTION_D else table[name]['model_version'],
                       'devig_method': CORRECTION_METHODS[name]} for name in sorted(set(live.values()) | {CORRECTION_D})})
    if value_rule(settings) in PROFIT_RULES:
        from profit_shortlist import columns as profit_columns, annotate, select
        from performance_tracking import fixture_key
        PROFIT_COLUMNS = profit_columns(value_rule(settings))
        roster = {fixture_key(r): r for r in predictions.astype(object).where(predictions.notna(), None).to_dict('records')}
        records = [annotate(roster[fixture_key(item)], item, pd.Timestamp(summary['generated_at_utc']), cost, rule=value_rule(settings))
                   for item in decisions.to_dict('records')]
        for item in records:
            apply_market_exclusions(item, settings)
        from research_no_loss_live import A2_COLUMNS, NO_LOSS_MODEL_COLUMNS, OFFER_VIEW_COLUMNS
        # C6S2's columns only when a forecast carried its block, so runs before the release replay byte for byte.
        model_columns = NO_LOSS_MODEL_COLUMNS if any(NO_LOSS_MODEL_COLUMNS[0] in r for r in records) else []
        if any(A2_COLUMNS[0] in r for r in records):  # only for forecasts frozen with an A2 block (15 Dec 2026)
            model_columns = [*model_columns, *A2_COLUMNS]
        # The research view's columns (C6S2 everywhere, 9 Dec 2026) only when a forecast was frozen under it.
        view_columns = OFFER_VIEW_COLUMNS if any(OFFER_VIEW_COLUMNS[0] in r for r in records) else []
        decisions = pd.DataFrame(records, columns=list(dict.fromkeys([*decisions.columns, *PROFIT_COLUMNS,
                                                                      *model_columns, *view_columns])))
        selected, decisions = select(decisions, value_rule(settings))
        if model_columns:
            summary['research_no_loss_model'] = no_loss_model_summary(decisions)
        if view_columns:
            summary['research_view'] = research_view_summary(decisions)
    for frame in (selected, decisions):
        if 'selection_policy_version' in frame:
            frame['selection_policy_version'] = POLICY
    tier = {'enabled': False, 'n_shortlisted': 0}
    if settings['cagey_tier_enabled']:
        tier = apply_cagey_tier(decisions, selected, pd.Timestamp(summary['generated_at_utc']), model,
                                tier_rule(settings))
    only = selected.get('qualified_only_by_correction', pd.Series(dtype=bool)).fillna(False).astype(bool)
    if settings['cagey_tier_enabled'] and tier_rule(settings) != TIER_RULE_VALUE:
        # Recorded so replays reproduce it; value-v1 runs record nothing, exactly as before.
        summary['cagey_tier_rule'] = tier_rule(settings)
    if per_market:
        # Recorded so replays reproduce it; one-per-fixture-v1 runs record nothing, exactly as before.
        counts = selected['value_market_group'].value_counts() if len(selected) else pd.Series(dtype=int)
        summary.update(
            value_rule=VALUE_RULE_PER_MARKET,
            eligible_markets=[*summary['eligible_markets'], OVER_1_5],
            value_market_groups=list(MARKET_GROUPS),
            min_edge=GROUP_MIN_EDGE, min_edge_derived=GROUP_MIN_EDGE,
            min_edge_by_market_group={GROUP_AH: f'{GROUP_MIN_EDGE:.0%} vs Pinnacle (a/b) or the market-implied fit (c/c-cagey)',
                                      GROUP_WIN: f'{GROUP_MIN_EDGE:.0%} vs Pinnacle 1X2 or AH -0.5 (a/b)',
                                      GROUP_DC: f'{GROUP_MIN_EDGE:.0%} vs Pinnacle 1X2 or AH +0.5 (a/b)',
                                      GROUP_OVER_1_5: f'{GROUP_MIN_EDGE:.0%} vs Pinnacle O/U 1.5 (a); no Pinnacle quote, no pick'},
            value_market_group_counts={k: int(counts.get(k, 0)) for k in MARKET_GROUPS},
            selection_method='Per fixture and market group (asian_handicap, match_winner, double_chance, over_1_5): '
                             'qualifying candidate with the highest Pinnacle no-loss probability, then edge, then odds; '
                             'shortlist sorted safest first; no cap')
    summary.update(selection_policy_version=POLICY, cagey_correction_enabled=bool(settings['cagey_correction_enabled']),
                   cagey_tier_enabled=bool(settings['cagey_tier_enabled']),
                   cagey_model_version=model['version'] if switched_on else None, reference_order=REFERENCES,
                   correction_only_value_picks=int(only.sum()), cagey_tier=tier,
                   reference_type_counts={k: int(v) for k, v in selected.reference_type.value_counts().items()}
                   if len(selected) else {},
                   correction_rule='Derived plus lines (>= +1.0) are priced from the cagey-corrected matrix (c-cagey, '
                                   '3% threshold); Pinnacle-quoted lines keep Pinnacle as the fair price; minus lines '
                                   'are never corrected.')
    # Reporting only: how cagey_tier_list labels the shared probability columns, so replays reproduce the file.
    summary['cagey_tier_labels_version'] = TIER_LABELS_VERSION
    if totals_recorded:
        # Recorded so replays reproduce it; runs before the switch existed record nothing and ran with it off.
        summary[v27.TOTALS_FALLBACK_SETTING] = v27.recorded_totals_fallback(settings)
        summary[TOTALS_FALLBACK_COUNTS] = totals_line_counts(decisions)
        failures = totals_line_failures(decisions)
        if failures:
            summary[TOTALS_FALLBACK_FAILURES] = failures
    if execution_version == EXECUTION_VERSION:
        summary['price_edge_execution_version'] = EXECUTION_VERSION
    if timing_rule(settings) != TIMING_RULE_SKEW:
        # Recorded so replays reproduce it; skew-5min-v1 runs record nothing, exactly as before.
        summary['quote_timing_rule'] = timing_rule(settings)
    if value_rule(settings) in PROFIT_RULES:
        from profit_shortlist import BASIS, NO_LOSS_RULES
        no_loss = value_rule(settings) in NO_LOSS_RULES
        rejected = decisions.loc[decisions.decision.eq('REJECTED'), 'rejection_reasons']
        reasons = pd.Series([r for text in rejected for r in str(text).split('; ') if r]).value_counts()
        summary.update(value_rule=value_rule(settings), selection_objective='TEAM_RESEARCH_PROFIT_PROBABILITY',
            probability_basis=BASIS, min_edge=None, min_edge_derived=None,
            min_edge_by_market_group={}, n_shortlisted=len(selected), n_strict_qualified=len(selected),
            n_total_candidates=len(selected), n_markets_evaluated=len(decisions),
            status='QUALIFIED' if len(selected) else 'NO BET',
            ev_required_for_selection=False, ranking_metric='probability of positive net return descending',
            selection_method='Highest positive-return probability per fixture and market group; expected return then odds break ties; no cap',
            value_market_group_counts={k: int(selected.value_market_group.eq(k).sum()) for k in MARKET_GROUPS},
            rejection_counts={str(k): int(v) for k, v in reasons.items()},
            research_missing_policy='eligible with visible coverage warnings',
            research_rule='ten recent games weighted newest first; venue splits; verified xG if supplied; Poisson goal rates; context evidence shown separately')
        if no_loss:
            summary.update(selection_objective='TEAM_RESEARCH_NO_LOSS_PROBABILITY',
                ranking_metric='research no-loss probability (P(net return >= 0); a push counts) descending',
                selection_method='Highest research no-loss probability per fixture and market group; expected return, '
                                 'positive-return probability, higher odds and earlier kickoff break ties; no cap, '
                                 'no minimum no-loss chance, no expected-value gate, no filling')
            # Over 1.5 is not a market of this rule (its rows stay in the decisions, rejected, for the cagey tier).
            summary['value_market_groups'] = [g for g in summary.get('value_market_groups', []) if g != GROUP_OVER_1_5]
            summary['value_market_group_counts'].pop(GROUP_OVER_1_5, None)
    if value_rule(settings) in LOCAL_RESEARCH_RULES:
        from profit_shortlist import ODDS_FLOOR, odds_ceiling
        from profit_shortlist import NO_LOSS_RULES, no_loss_market
        floor, ceiling = ODDS_FLOOR[value_rule(settings)], odds_ceiling(value_rule(settings))
        no_loss = value_rule(settings) in NO_LOSS_RULES
        summary.update(min_offered_odds_exclusive=floor, max_offered_odds=ceiling,
            eligible_markets=[m for m in summary['eligible_markets'] if no_loss_market({'market': m})] if no_loss
            else [*summary['eligible_markets'], 'Double Chance 12'],
            asian_handicap_selection=f'Highest {"research no-loss" if no_loss else "positive-net-return"} probability among available quoted AH lines within ({floor:.2f}, {ceiling:.2f}]; one per fixture/group',
            training_rule='Verified local competition history plus pre-cutoff free-source research; refresh failure retains valid cache with a warning',
            model_role='Researched settlement probabilities select and rank the main shortlist',
            warning='Research probabilities are model estimates and have not passed a forward calibration gate. Negative expected return remains eligible and flagged.')
    if exclusions:
        summary['excluded_markets'] = exclusions
        summary['eligible_markets'] = [m for m in summary['eligible_markets'] if m not in exclusions]
        for gone in excluded_groups(exclusions):
            summary['value_market_groups'] = [g for g in summary.get('value_market_groups', []) if g != gone]
            for key in ('value_market_group_counts', 'min_edge_by_market_group'):
                summary.get(key, {}).pop(gone, None)
        summary['selection_method'] += '; configured excluded markets are rejected before selection'
        tier['excluded_markets'] = exclusions
        if tier.get('rule'):
            tier['rule'] += '; configured excluded markets are rejected before selection'
        for market in exclusions:
            tier.get('probability_basis_by_market', {}).pop(market, None)
    import league_shortlists
    if league_shortlists.recorded(settings):  # recorded only when a league is excluded, so other runs are unchanged
        summary[league_shortlists.SETTING] = league_shortlists.recorded(settings)
    if settings['cagey_tier_enabled'] and tier_rule(settings) in EXPANDED_RULES:
        from shortlist_schema import harmonize
        selected = harmonize(selected, 'value', value_rule(settings))
        summary['shortlist_schema_version'] = 'comparable-shortlist-v1'
    return selected, decisions, summary
