"""Phase 12 step B8.2: the research shortlist replayed with C6-NL0's and C6S's (or C6S2's) no-loss probabilities against C6's.

Report only; nothing live reads it. Rule: evaluation/research_no_loss_model/c6s_rule.md ("Practical comparison"),
committed before any figure. The value rule is local-research-no-loss-120-200-v1, unchanged: one pick per match and
market group (Asian handicap, match winner, double chance; by label), ranked by the research no-loss probability,
then expected return, positive-return probability and odds. Only the research no-loss probability changes:

- C6: C6's settlement distribution;
- C6-NL0: C6's distribution (expected return and positive-return chance are C6's), its no-loss probability
  calibrated by B7's level step;
- C6S: its blended distribution (expected return and positive-return chance from it), its no-loss probability
  calibrated by c6s-v1. With --model C6S2 the blended model is C6S2 (c6s2-v1: the same, wins level-only), written
  to c6s2_shortlist_*.json.

Two setups:

1. historical (step A3's support setup, labelled as priced from M): the locked master backtest's development and
   validation matches where all three models exist, on step 2b's live-like ladder; 15 picks per kickoff day plus the
   uncapped lists; actual no-loss rate, strict win rate, return per bet (week-resampled 95% intervals, differences
   against C6), average odds, market mix, share priced from M, overlap with the cagey tier, and the master picks that
   would change (Phase 11 step 2b's ladder master, market ratio on, with each model's value nominations; the cagey
   tier and the master's research view (C6) unchanged). Parameters as scored: walk-forward on development, the development freeze on validation.
2. live (saved live runs, Pinnacle's full ladder): picks only (see research_no_loss_c6s_live in this script).

    python scripts/research_no_loss_c6s_shortlist.py --stage historical --fixtures FIXTURES.pkl
    python scripts/research_no_loss_c6s_shortlist.py --stage live [--model C6S2]
    python scripts/research_no_loss_c6s_shortlist.py --stage report
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402
import research_no_loss_model as nlm  # noqa: E402
import research_no_loss_support as sup  # noqa: E402

OUT = nlm.OUT
MODELS = ('C6', 'C6-NL0', 'C6S')


def models(blend: str = nlm.C6S) -> tuple:
    """C6, C6-NL0 and the blended model (C6S or C6S2)."""
    if blend not in nlm.VARIANTS:
        raise ValueError(f'unknown blended model {blend}')
    return ('C6', 'C6-NL0', blend)
FAMILY_LABELS = {'ah_plus': 'AH plus', 'ah_zero_minus': 'AH 0 and minus', 'dc': '1X/X2', 'win': 'wins'}


# ---------------------------------------------------------------------------
# Historical setup
# ---------------------------------------------------------------------------

def scored_frame(fixtures_path: Path, workers=None, blend: str = nlm.C6S):
    """B8's event frame (both periods, every model's no-loss p as scored), the inputs and the C6S window records."""
    if not (OUT / f"{nlm.VARIANTS[blend]['prefix']}_validation.json").exists():
        raise ValueError('the practical comparison reads outcomes: score development and validation first')
    margins, ah, fresh, coverage, leakage, last_fit, cfg, end = nlm.cached_base(workers)
    inputs = nlm.cached_c6s_inputs(workers)
    fixtures = pickle.loads(fixtures_path.read_bytes())
    if any(f['phase'] == 'holdout' for f in fixtures):
        raise ValueError('holdout rows reached the comparison')
    lines = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']['lines']
    frame = nlm.events(fixtures, margins, fresh, lines)
    frame, fits, _, _ = nlm.calibrate_c6s(frame, inputs['rows'], cfg, end, model=blend)
    return frame, fixtures, margins, inputs, fits[blend], cfg, lines


def model_lookups(frame: pd.DataFrame, margins: dict, inputs: dict, records: list, blend: str = nlm.C6S) -> dict:
    """{model: {(fixture_key, market): (no-loss p, expected return, positive-return p)}} for every event."""
    keys = sorted(set(frame.fixture_key))
    ws = dict(zip(keys, nlm.window_w([inputs['rows'][k]['identity']['date'] for k in keys], records)))
    c6s_margins = {k: nlm.margins_of(nlm.blended_matrix(inputs['rows'][k], ws[k])) for k in keys}
    out = {m: {} for m in models(blend)}
    for r in frame[['fixture_key', 'market', 'side', 'line', 'price', 'p_C6', 'p_C6-NL0', f'p_{blend}']].to_numpy():
        key_, market, side, line, price, p6, p0, ps = r
        c6 = mr.scored(eh._mass(margins['C6'][key_], side, line), price, 0.)
        scored = mr.scored(eh._mass(c6s_margins[key_], side, line), price, 0.)
        out['C6'][(key_, market)] = (float(p6), c6['expected_return'], c6['profit'])
        out['C6-NL0'][(key_, market)] = (float(p0), c6['expected_return'], c6['profit'])
        out[blend][(key_, market)] = (float(ps), scored['expected_return'], scored['profit'])
    return out


def nominations(fixtures: list, lines, lookups: dict, keys: set) -> pd.DataFrame:
    """Per model, one pick per fixture and value group by the no-loss ranking (step A3's support, sup.nominations,
    with each model's probabilities), and whether the cagey tier nominated the same offer."""
    from ah_close_backtest import settle
    rows = []
    for f in fixtures:
        if f['fixture_key'] not in keys:
            continue
        offers = []
        for o in sup.ladder_offers(f, lines):
            if not sup.LOW < o['price'] <= sup.HIGH:
                continue
            cagey = mr.scored(eh._mass(f['D'], o['side'], o['line']), o['price'], 0.)
            won, lost = settle(f['margin'] if o['side'] == 'home' else -f['margin'], o['line'])
            offers.append({**o, 'cagey_no_loss': cagey['no_loss'], 'cagey_expected_return': cagey['expected_return'],
                           'cagey_fair_odds': cagey['fair_odds'], 'return': float(won * (o['price'] - 1) - lost)})
        cagey_pick = {}
        for o in offers:
            guard = 1 / o['binary'] if o['binary'] is not None else o['cagey_fair_odds']
            if o['price'] > sup.GUARD * guard:
                continue
            key, group = (-o['cagey_no_loss'], -o['cagey_expected_return'], -o['price']), sup.cagey_group(o)
            if group not in cagey_pick or key < cagey_pick[group][0]:
                cagey_pick[group] = (key, o['market'])
        cagey_markets = {m for _, m in cagey_pick.values()}
        for model in lookups:
            best = {}
            for o in offers:
                no_loss, expected, profit = lookups[model][(f['fixture_key'], o['market'])]
                rank = (-no_loss, -expected, -profit, -o['price'])
                group = sup.value_group(o['market'])
                if group not in best or rank < best[group][0]:
                    best[group] = (rank, o, no_loss, expected, profit)
            for group, (_, o, no_loss, expected, profit) in best.items():
                rows.append({'list': model, 'phase': f['phase'], 'week': str(f['week']),
                             'day': str(pd.Timestamp(f['date']).date()), 'kickoff_utc': f['date'],
                             'league': f['league'], 'fixture_key': f['fixture_key'], 'group': group,
                             'market': o['market'], 'family': nlc.family(o['market'], o['line']), 'odds': o['price'],
                             'price_kind': o['kind'], 'predicted_no_loss': no_loss, 'predicted_profit': profit,
                             'expected_return': expected, 'return': o['return'],
                             'in_cagey_tier': o['market'] in cagey_markets})
    frame = pd.DataFrame(rows)
    frame['no_loss'] = (frame['return'] >= -sup.TOL).astype(int)
    frame['strict_win'] = (frame['return'] > sup.TOL).astype(int)
    frame['loss'] = (frame['return'] < -sup.TOL).astype(int)
    return frame


def capped(frame: pd.DataFrame) -> pd.DataFrame:
    """15 per kickoff day, each list ranked by the no-loss ranking (step A3's support, for every model)."""
    keys = ['predicted_no_loss', 'expected_return', 'predicted_profit', 'odds']
    ordered = frame.sort_values(['list', *keys, 'kickoff_utc', 'fixture_key', 'market'],
                                ascending=[True] + [False] * len(keys) + [True, True, True], kind='stable')
    return ordered.groupby(['list', 'phase', 'day'], sort=False).head(sup.PER_DAY).reset_index(drop=True)


def mix(p: pd.DataFrame) -> dict:
    counts = p.family.value_counts()
    return {FAMILY_LABELS[f]: {'picks': int(counts.get(f, 0)), 'share': float(counts.get(f, 0) / len(p)) if len(p)
                               else None} for f in nlc.FAMILIES}


def pick_overlap(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    ka, kb = set(zip(a.fixture_key, a.market)), set(zip(b.fixture_key, b.market))
    return {'same_picks': len(ka & kb), 'only_model': len(ka - kb), 'only_C6': len(kb - ka)}


def evaluate(frame: pd.DataFrame, names: tuple = MODELS, periods=('all', 'development', 'validation')) -> dict:
    out = {}
    for period in periods:
        part = frame if period == 'all' else frame[frame.phase.eq(period)]
        lists = {m: part[part.list.eq(m)] for m in names}
        entry = {}
        for m, p in lists.items():
            entry[m] = {**sup.figures(p), 'market_mix': mix(p),
                        'no_loss_rate_interval': sup.boot({m: p}, lambda s, m=m: sup.mean('no_loss')(s[m])),
                        'strict_win_interval': sup.boot({m: p}, lambda s, m=m: sup.mean('strict_win')(s[m])),
                        'return_interval': sup.boot({m: p}, lambda s, m=m: sup.mean('return')(s[m])),
                        'by_family': {FAMILY_LABELS[k]: sup.figures(g) for k, g in p.groupby('family')},
                        'by_price_kind': {k: sup.figures(g) for k, g in p.groupby('price_kind')}}
        for m in names[1:]:
            pair = {m: lists[m], 'C6': lists['C6']}
            entry[f'{m}_minus_C6'] = {
                'no_loss_rate': sup.boot(pair, lambda s, m=m: sup.mean('no_loss')(s[m]) - sup.mean('no_loss')(s['C6'])),
                'strict_win_rate': sup.boot(pair, lambda s, m=m: sup.mean('strict_win')(s[m])
                                            - sup.mean('strict_win')(s['C6'])),
                'return_per_bet': sup.boot(pair, lambda s, m=m: sup.mean('return')(s[m]) - sup.mean('return')(s['C6'])),
                'picks': pick_overlap(lists[m], lists['C6'])}
        out[period] = entry
    return out


def master_changes(fixtures: list, lookups: dict, keys: set, cfg) -> dict:
    """Phase 11 step 2b's ladder master (market ratio on, the live master rule) with each model's value nominations
    (no-loss ranking), the cagey tier and the master's research view unchanged: picks added and removed against
    C6's, per period."""
    import master_ratio_backtest as mrb
    import master_ratio_ladder_backtest as mrbl
    rule, ratio_rule = mrbl.events_rule(cfg), mrb.rule()
    chosen = [f for f in fixtures if f['fixture_key'] in keys]
    picks = {}
    for model in lookups:
        def key(fixture, offer, model=model):
            values = lookups[model].get((fixture['fixture_key'], offer['market']))
            if values is None or offer['market'] == 'Double Chance 12':
                return None  # the no-loss rule never nominates 12
            no_loss, expected, profit = values
            return (-no_loss, -expected, -profit, -offer['price'])
        table = mrbl.select_lists(mrbl.ladder_frame(chosen, rule, value_key=key), ratio_rule)
        sel = table[table.ratio_decision.eq('SHORTLISTED')]
        picks[model] = sel[['phase', 'pool', 'fixture_key', 'market', 'return']].copy()
    out = {}
    for period in ('all', 'development', 'validation'):
        base = picks['C6'] if period == 'all' else picks['C6'][picks['C6'].phase.eq(period)]
        kb = set(zip(base.pool, base.fixture_key, base.market))
        entry = {'C6_picks': len(kb), 'pools': int(base.pool.nunique())}
        for model in list(lookups)[1:]:
            p = picks[model] if period == 'all' else picks[model][picks[model].phase.eq(period)]
            ka = set(zip(p.pool, p.fixture_key, p.market))
            changed_pools = {x[0] for x in ka ^ kb}
            entry[model] = {'picks': len(ka), 'added': len(ka - kb), 'removed': len(kb - ka),
                            'pools_changed': len(changed_pools)}
        out[period] = entry
    return out


def historical(fixtures_path: Path, workers=None, blend: str = nlm.C6S) -> dict:
    frame, fixtures, margins, inputs, records, cfg, lines = scored_frame(fixtures_path, workers, blend)
    lookups = model_lookups(frame, margins, inputs, records, blend)
    keys = set(frame.fixture_key)
    noms = nominations(fixtures, lines, lookups, keys)
    out = {'setup': 'step A3 support (historical, priced from M where not quoted); development and validation',
           'fixtures': len(keys), 'capped_15_per_day': evaluate(capped(noms), models(blend)),
           'uncapped': evaluate(noms, models(blend)),
           'master': master_changes(fixtures, lookups, keys, cfg)}
    return out


# ---------------------------------------------------------------------------
# Live setup: saved live runs, picks only (every live fixture lies inside a locked forward holdout)
# ---------------------------------------------------------------------------

LIVE_START = '2026-11-14'  # research v5 (C6) prices domestic leagues from this run on


def live_inputs(predictions: pd.DataFrame, clock: pd.Timestamp, freeze: dict, blend: str = nlm.C6S) -> dict:
    """Per domestic v5 forecast row (league, home, away, kickoff): the blended model's margin distribution at the run, its group,
    and whether C6's own grid reproduces the frozen one. FotMob as collected before the run's clock (B2's live parity),
    the run day's training histories, C6F2xg's development-frozen coefficients, w frozen on development plus
    validation; the cutoff is the start of the match day (as in the harness), never after the clock."""
    import fotmob_features as ff
    import research_fotmob_v2 as rf
    import research_low_score_sharpen as c6
    from asian_handicap import margins as margin_json
    from team_research import decode
    index = json.loads((REPO / 'fotmob_collector' / 'data' / 'index.json').read_text(encoding='utf-8'))['fixtures']
    collected = {v['fixture_id']: pd.Timestamp(v.get('collected_at_utc')) for v in index.values()
                 if v.get('collected_at_utc')}
    full = _export()
    store = ff.FotmobStore([m for m in full.matches if m.match_id in collected and collected[m.match_id] < clock],
                           full.summary)
    keys = ff._league_keys_by_name()
    rows = []
    for p in predictions.to_dict('records'):
        key = keys.get(str(p.get('league') or '').casefold())
        evidence = decode(p.get('team_research_json'))
        # domestic v5 rows only: priced on C6's grid under a frozen fit (team_research_json['c6_fit'])
        if key not in rf.LEAGUES or not evidence.get('c6_fit') or not evidence.get('goal_rates') \
                or not evidence.get('margin_distribution'):
            continue
        rows.append((p, key, evidence))
    histories = {key: ff.training_history(key, clock) for key in sorted({k for _, k, _ in rows})}
    v2 = ff.FotmobFeaturesV2(ff.FotmobFeatures(store, histories))
    s = rf.spec(['xg'])
    fit = freeze['C6F2xg_fit']
    scales = {k: tuple(v) for k, v in fit['scales'].items()}
    w = float(freeze[blend]['w'])
    out, checks = {}, Counter()
    for p, key, evidence in rows:
        home = p.get('model_home_team') or p['home_team']
        away = p.get('model_away_team') or p['away_team']
        day = str(pd.Timestamp(p['kickoff_utc']).date())
        value = rf.row_values(v2, key, home, away, day, None)
        feature = rf.candidate_features([value], s)[0]
        rates = [float(x) for x in evidence['goal_rates']]
        own = json.loads(margin_json(c6.live_grid(rates, evidence['c6_fit'])))
        frozen = evidence['margin_distribution']
        gap = (max(abs(float(own.get(k, 0)) - float(frozen.get(k, 0))) for k in set(own) | set(frozen))
               if isinstance(own, dict) and isinstance(frozen, dict) else float('inf'))
        checks['c6_grid_reproduced_1e-9' if gap <= 1e-9 else 'c6_grid_differs'] += 1
        if feature is not None:
            xg = rf.adjusted_rates(rates, fit, rf.vectors(feature, s, scales), s)
            blended = [(1 - w) * a + w * b for a, b in zip(rates, xg)]
            dist = json.loads(margin_json(c6.live_grid(blended, evidence['c6_fit'])))
        else:
            dist = evidence['margin_distribution']
        checks['blend' if feature is not None else 'c6_fallback'] += 1
        out[(str(p['league']), str(p['home_team']), str(p['away_team']), str(p['kickoff_utc']))] = {
            'c6s_margins': dist, 'fresh': feature is not None}
    return {'rows': out, 'checks': dict(checks)}


_EXPORT = None


def _export():
    global _EXPORT
    if _EXPORT is None:
        import fotmob_features as ff
        _EXPORT = ff.load_export()
    return _EXPORT


def calibrated(model: str, p: float, family: str, fresh: bool, freeze: dict) -> float:
    if model == 'C6-NL0':
        return float(nlc.apply([p], (freeze['C6-NL0']['families'][family]['a'], 1.0))[0])
    group = 'blend' if fresh else 'c6_fallback'
    params = freeze[model]['groups'][group][family]
    return float(nlc.apply([p], (params['a'], params['b']))[0])


def replay_model(folder: Path, summary: dict, model: str, inputs: dict, freeze: dict):
    """The run rebuilt under the no-loss rule with `model`'s research no-loss probabilities (domestic v5 rows)."""
    import profit_shortlist as ps
    import research_no_loss_compare as cmp
    original_probabilities, original_fields = ps.probabilities, ps.no_loss_fields

    def ident(row):
        return (str(row.get('league')), str(row.get('home_team')), str(row.get('away_team')),
                str(row.get('kickoff_utc')))

    def probabilities(row, item, evidence):
        info = inputs['rows'].get(ident(row))
        if model in nlm.VARIANTS and info is not None:
            evidence = {**evidence, 'margin_distribution': info['c6s_margins']}
        return original_probabilities(row, item, evidence)

    def no_loss_fields(item, row, evidence, now, rule, probs, price, cost):
        original_fields(item, row, evidence, now, rule, probs, price, cost)
        info = inputs['rows'].get(ident(row))
        p = item.get('research_no_loss_probability')
        if model != 'C6' and info is not None and p is not None and ps.no_loss_market(item):
            family = nlc.family(item['market'], item.get('handicap_line'))
            q = calibrated(model, p, family, info['fresh'], freeze)
            item.update(research_no_loss_probability=q, rank_probability=q, predicted_probability=q)

    ps.probabilities, ps.no_loss_fields = probabilities, no_loss_fields
    try:
        return cmp.replay(folder, summary, ps.RULE_NO_LOSS)
    finally:
        ps.probabilities, ps.no_loss_fields = original_probabilities, original_fields


def live_one(root: str, sha: str, freeze: dict, blend: str = nlm.C6S, keep_rows: bool = False) -> dict:
    """One saved run: each model's value list, the run's cagey tier and the rebuilt master (picks only)."""
    import master_shortlist
    import price_edge_cagey_shortlist as v28
    import profit_shortlist as ps
    import research_no_loss_compare as cmp
    import shortlist_window
    folder = Path(root) / 'performance' / 'snapshots' / sha[:16]
    path = folder / 'selection_summary.json'
    if not path.exists():
        return {'note': 'no selection summary'}
    summary = json.loads(path.read_text(encoding='utf-8'))
    if (summary.get('selection_policy_version') != v28.POLICY
            or summary.get('value_rule') not in (*cmp.REPLAYED_RULES, ps.RULE_NO_LOSS)):
        return {'note': 'not a v28 local-research run'}
    clock = pd.Timestamp(summary['generated_at_utc'])
    if clock < pd.Timestamp(LIVE_START, tz='UTC'):
        return {'note': 'before research v5'}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    inputs = live_inputs(predictions, clock, freeze, blend)
    out = {'note': 'rebuilt', 'generated_at_utc': summary['generated_at_utc'], 'checks': inputs['checks'],
           'lists': {}, 'master': {}}
    c6_decisions = None
    for model in models(blend):
        preds, (selected, decisions, _) = replay_model(folder, summary, model, inputs, freeze)
        if model == 'C6':
            c6_decisions = decisions
        else:
            # The master keeps C6's research view (research_p_*, as a release in the research shortlist only would):
            # C6's decision rows with only the value list's decision (its nominations) taken from this model.
            ident = ['home_team', 'away_team', 'kickoff_utc', 'market', 'bookmaker', 'offered_decimal_odds']
            if len(decisions) != len(c6_decisions) or not decisions[ident].astype(str).reset_index(drop=True).equals(
                    c6_decisions[ident].astype(str).reset_index(drop=True)):
                raise ValueError(f'{model} decision rows do not align with those of C6')
            decisions = c6_decisions.assign(decision=decisions['decision'].to_numpy())
        picks = []
        for r in selected.to_dict('records'):
            line = r.get('handicap_line')
            line = None if line is None or (isinstance(line, float) and np.isnan(line)) else float(line)
            try:
                family = nlc.family(r['market'], line)
            except ValueError:
                family = 'other'
            picks.append({'fixture_key': cmp.pt.fixture_key(r), 'market': str(r['market']), 'family': family,
                          'odds': float(r['offered_decimal_odds']), 'kickoff_utc': str(r.get('kickoff_utc')),
                          'league': str(r.get('league')),
                          'no_loss': r.get('research_no_loss_probability')})
        out['lists'][model] = picks
        if keep_rows:  # B8.4's grading reads the full rows (performance_tracking.frozen_rows)
            out.setdefault('built', {})[model] = cmp.clean(selected.to_dict('records'))
        if model == 'C6':
            tier = v28.cagey_tier_list(decisions, summary.get('cagey_tier_labels_version'))
            out['cagey'] = sorted({cmp.offer_key(r) for r in cmp.clean(tier.to_dict('records'))})
            if summary['value_rule'] == ps.RULE_NO_LOSS:
                stored = pd.read_csv(folder / 'shortlist.csv', low_memory=False)
                out['identity'] = sorted(zip(stored.market.astype(str), stored.home_team.astype(str))) == sorted(
                    zip(selected.market.astype(str), selected.home_team.astype(str)))
        try:
            with shortlist_window.scope(summary['shortlist_lookahead_hours']):
                frame, _ = master_shortlist.previous_live(
                    decisions, summary['generated_at_utc'], preds, summary.get('cagey_model_version'),
                    master_shortlist.cagey_settings(summary), None,
                    master_shortlist.recorded_ratio(summary.get('master_shortlist')))
            chosen = frame[frame.new_master_decision.eq('SHORTLISTED')]
            out['master'][model] = sorted({cmp.offer_key(r) for r in cmp.clean(chosen.to_dict('records'))})
        except Exception as exc:  # counted, never hidden
            out['master'][model] = {'error': f'{type(exc).__name__}: {exc}'}
    return out


def live(workers=None, blend: str = nlm.C6S) -> dict:
    """Every saved run since research v5, picks only: no outcome is read (the fixtures are holdout matches)."""
    from concurrent.futures import ProcessPoolExecutor
    import performance_tracking as pt
    freeze = json.loads((OUT / f"{nlm.VARIANTS[blend]['prefix']}_frozen_parameters.json").read_text(encoding='utf-8'))
    root = REPO / 'football_output_v2'
    shas = [meta['git_commit_sha'] for meta, _, _ in pt.snapshots(root)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(live_one, [str(root)] * len(shas), shas, [freeze] * len(shas), [blend] * len(shas)))
    runs = [r for r in results if r.get('note') == 'rebuilt']
    notes = Counter(r['note'] for r in results)
    checks = Counter()
    for r in runs:
        checks.update(r['checks'])
    picks = {m: pd.DataFrame([{**p, 'run': r['generated_at_utc'],
                               'in_cagey_tier': (p['fixture_key'], p['market']) in {tuple(k) for k in r['cagey']}}
                              for r in runs for p in r['lists'][m]]) for m in models(blend)}
    out = {'runs': len(runs), 'notes': dict(notes), 'inputs': dict(checks),
           'c6_identity_on_no_loss_runs': {'checked': sum('identity' in r for r in runs),
                                           'same': sum(bool(r.get('identity')) for r in runs)},
           'first_run': min((r['generated_at_utc'] for r in runs), default=None),
           'last_run': max((r['generated_at_utc'] for r in runs), default=None),
           'outcomes': 'not read: every fixture lies inside a locked forward holdout (c6s_rule.md); graded only in '
                       'B8.4, for fixtures before 2 Dec 2026', 'lists': {}}
    for m in models(blend):
        p = picks[m]
        fixtures = p.drop_duplicates(['fixture_key', 'market']) if len(p) else p
        out['lists'][m] = {'picks_all_runs': int(len(p)), 'distinct_offers': int(len(fixtures)),
                           'average_odds': float(p.odds.mean()) if len(p) else None,
                           'market_mix': mix(p[p.family.isin(nlc.FAMILIES)]) if len(p) else None,
                           'in_cagey_tier': float(p.in_cagey_tier.mean()) if len(p) else None}
        if m != 'C6':
            changed = Counter()
            for r in runs:
                a = {(p_['fixture_key'], p_['market']) for p_ in r['lists'][m]}
                b = {(p_['fixture_key'], p_['market']) for p_ in r['lists']['C6']}
                changed['added'] += len(a - b)
                changed['removed'] += len(b - a)
                changed['runs_changed'] += bool(a ^ b)
                ma, mb = r['master'].get(m), r['master'].get('C6')
                if isinstance(ma, list) and isinstance(mb, list):
                    sa, sb = {tuple(k) for k in ma}, {tuple(k) for k in mb}
                    changed['master_added'] += len(sa - sb)
                    changed['master_removed'] += len(sb - sa)
                    changed['master_runs_changed'] += bool(sa ^ sb)
                    changed['master_runs_rebuilt'] += 1
                    changed['master_picks_C6'] += len(sb)
                else:
                    changed['master_not_rebuilt'] += 1
            out['lists'][m]['against_C6'] = dict(changed)
    return out


# ---------------------------------------------------------------------------
# B8.4: the practical comparison on the first forward holdout (reported only; declaration "reported_only")
# ---------------------------------------------------------------------------

HOLDOUT_MODELS = ('C6', 'C6-NL0', nlm.C6S2)
LIVE_GRADED_BEFORE = '2026-12-02'  # forward holdout 2 starts here and is never read


def holdout_support() -> dict:
    """(a) step A3's support setup on the scored holdout events (Bet365 real quotes, the rest priced from M): the
    research shortlist with C6's, C6-NL0's and C6S2's no-loss probabilities, 15 picks per kickoff day and uncapped."""
    data = pickle.loads((nlm.HOLDOUT_OUT / 'events.pkl').read_bytes())
    frame, fixtures, margins, blend = data['frame'], data['fixtures'], data['margins'], data['c6s2_margins']
    lookups = {m: {} for m in HOLDOUT_MODELS}
    for r in frame[['fixture_key', 'market', 'side', 'line', 'price', 'p_C6', 'p_C6-NL0', f'p_{nlm.C6S2}']].to_numpy():
        key_, market, side, line, price, p6, p0, p2 = r
        c6 = mr.scored(eh._mass(margins['C6'][key_], side, line), price, 0.)
        scored = mr.scored(eh._mass(blend[key_], side, line), price, 0.)
        lookups['C6'][(key_, market)] = (float(p6), c6['expected_return'], c6['profit'])
        lookups['C6-NL0'][(key_, market)] = (float(p0), c6['expected_return'], c6['profit'])
        lookups[nlm.C6S2][(key_, market)] = (float(p2), scored['expected_return'], scored['profit'])
    keys = set(frame.fixture_key)
    noms = nominations(fixtures, data['lines'], lookups, keys)
    return {'setup': 'step A3 support on the first forward holdout (Bet365 real quotes, the rest priced from M)',
            'fixtures': len(keys), 'capped_15_per_day': evaluate(capped(noms), HOLDOUT_MODELS, ('all',)),
            'uncapped': evaluate(noms, HOLDOUT_MODELS, ('all',))}


def live_graded(workers=None) -> dict:
    """(b) the saved live runs' value lists under C6, C6-NL0 and C6S2 (rebuilt as in B8.2, frozen parameters on
    development plus validation), graded on verified results as the weekly review grades the value list, for
    fixtures kicking off before 2 Dec 2026 only."""
    from concurrent.futures import ProcessPoolExecutor
    import performance_tracking as pt
    import research_no_loss_compare as cmp
    blend = nlm.C6S2
    freeze = json.loads((OUT / f"{nlm.VARIANTS[blend]['prefix']}_frozen_parameters.json").read_text(encoding='utf-8'))
    root = REPO / 'football_output_v2'
    archive = pt.snapshots(root)
    shas = [meta['git_commit_sha'] for meta, _, _ in archive]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(live_one, [str(root)] * len(shas), shas, [freeze] * len(shas), [blend] * len(shas),
                                [True] * len(shas)))
    built = {m: [] for m in HOLDOUT_MODELS}
    cagey = {}
    for (meta, _, _), r in zip(archive, results):
        if r.get('note') != 'rebuilt':
            continue
        for m in HOLDOUT_MODELS:
            built[m].append((meta, [], r['built'][m]))
        cagey[meta['git_commit_sha']] = {tuple(k) for k in r['cagey']}
    clock = pd.Timestamp.now(tz='UTC')
    graded = cmp.graded_picks(root, archive, built, cagey, clock)
    cut = pd.Timestamp(LIVE_GRADED_BEFORE, tz='UTC')
    lists = {}
    for m, frame in graded.items():
        if len(frame):
            frame = frame[pd.to_datetime(frame.kickoff_utc, utc=True) < cut].copy()
        lists[m] = frame
    out = {'runs': len(built['C6']), 'graded_at_utc': clock.isoformat(), 'kickoff_before': LIVE_GRADED_BEFORE,
           'lists': {m: cmp.figures(f) for m, f in lists.items()}, 'against_C6': {}}
    for m in HOLDOUT_MODELS[1:]:
        if not len(lists[m]) or not len(lists['C6']):
            continue
        pair = {m: lists[m], 'C6': lists['C6']}
        out['against_C6'][m] = {
            'no_loss_rate': cmp.week_bootstrap(pair, lambda x, m=m: x[m].no_loss.mean() - x['C6'].no_loss.mean()),
            'strict_win_rate': cmp.week_bootstrap(pair, lambda x, m=m: x[m].strict_win.mean()
                                                  - x['C6'].strict_win.mean()),
            'return_per_bet': cmp.week_bootstrap(pair, lambda x, m=m: x[m].unit_profit.mean()
                                                 - x['C6'].unit_profit.mean())}
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--stage', choices=('historical', 'live', 'holdout', 'report'), required=True)
    parser.add_argument('--fixtures', type=Path)
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--model', choices=tuple(nlm.VARIANTS), default=nlm.C6S,
                        help='the blended model compared with C6 and C6-NL0 (default C6S)')
    args = parser.parse_args(argv)
    prefix = nlm.VARIANTS[args.model]['prefix']
    if args.stage == 'historical':
        result = historical(args.fixtures, args.workers, args.model)
        (OUT / f'{prefix}_shortlist_historical.json').write_text(json.dumps(result, indent=1, default=str) + '\n',
                                                           encoding='utf-8', newline='\n')
        print(json.dumps({p: {m: {k: e[m].get(k) for k in ('picks', 'no_loss_rate', 'return_per_bet', 'average_odds')}
                              for m in models(args.model)} for p, e in result['capped_15_per_day'].items()}, indent=1))
        print(json.dumps(result['master'], indent=1))
    elif args.stage == 'holdout':  # B8.4, after the declaration is scored: reported only
        result = {'support': holdout_support(), 'live_graded': live_graded(args.workers)}
        (nlm.HOLDOUT_OUT / 'practical.json').write_text(json.dumps(result, indent=1, default=str) + '\n',
                                                       encoding='utf-8', newline='\n')
        print(json.dumps(result['live_graded'], indent=1, default=str))
    elif args.stage == 'live':
        result = live(args.workers, args.model)
        (OUT / f'{prefix}_shortlist_live.json').write_text(json.dumps(result, indent=1, default=str) + '\n',
                                                     encoding='utf-8', newline='\n')
        print(json.dumps(result, indent=1, default=str))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
