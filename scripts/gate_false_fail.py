"""How often does the release gate fail a good model? (Evaluation only; rule evaluation/gate_false_fail/rule.md.)

    python scripts/gate_false_fail.py build --output DIR            # locked harness pass, development + validation
    python scripts/gate_false_fail.py report --build DIR --output evaluation/gate_false_fail

`build` runs evaluation_harness.evaluate_league for the eight leagues and the Championship as a plain (locked) run,
which never forecasts or scores a holdout match, and keeps each development and validation match's goal-margin
distributions (D_pow2, D, M, C, C6), Pinnacle's main AH quote, its week, its result and its bettable AH events
(cagey-events-v1 pricing, odds (1.20, 2.00]). `report` simulates a perfectly calibrated model on those matches,
runs Pinnacle's margin-free AH probabilities through the same gate, computes the log-loss rule's power and scores the
revised gates. Nothing live reads it; no config, ledger or gate changes.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / 'scripts'):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import evaluation_harness as eh  # noqa: E402
import release_gate as rg  # noqa: E402
from release_gate import (  # noqa: E402,F401  PR #326's statistics, moved unchanged into release_gate
    AH_LINES, BOOT_SAMPLES, BOOT_SEED, SUPPORT, Z80, Z95, EventSet, ah_all_log_loss, aligned, category_table, chunked,
    log_loss_rules, logistic_batch, logit, settle, week_counts, week_interval)

CHAMPIONSHIP = 'Championship'
PERIODS = ('development', 'validation')
MODELS = ('D_pow2', 'D', 'M', 'C', 'C6')
SEED = 20261214
REPS = 1000


# ---------------------------------------------------------------------------
# Build: one locked harness pass per league
# ---------------------------------------------------------------------------

def league_config(league: str, cache: Path) -> dict:
    import championship_release_gate as crg
    if league == CHAMPIONSHIP:
        return crg.harness_config(cache)  # the gate's own run: end moved to the day after the last E1 result
    return json.loads(eh.CONFIG.read_text(encoding='utf-8'))


def build_league(league: str, cache: str) -> list[dict]:
    import championship_release_gate as crg
    cache = Path(cache)
    cfg = league_config(league, cache)
    master: list = []
    _, _, _, _, _, calib, research = eh.evaluate_league(
        league, str(cache), cfg, False, keep={'C', 'M', 'D', 'D_pow2'}, master_rows=master, cagey=('D_pow2',))
    gate = crg.load_config()['gate']
    rule = crg.bet_rule(gate, cfg)
    fits = eh.c6_harness_fits()
    windows = eh.fold_windows(cfg, pd.Timestamp(cfg['end_exclusive']))
    market = {(r['phase'], r['fixture_key']): r['cagey'] for r in calib if r['candidate'] == 'M' and 'cagey' in r}
    rates = {(r['identity']['phase'], r['fixture_key']): r for r in research if r.get('scored')}
    rows = []
    for m in master:
        key = (m['phase'], m['fixture_key'])
        if m['phase'] not in PERIODS:
            continue
        if m['phase'] == 'holdout':  # never: a locked run makes no holdout row
            raise RuntimeError('holdout row in a locked run')
        quote = market.get(key)
        if quote is None or not np.isfinite(quote['margin']) or key not in rates or 'D_pow2' not in m:
            continue
        r = rates[key]
        fit = crg.c6_fit_for(crg.fold_origin(pd.Timestamp(r['date']), windows), fits)
        c6 = eh._margins(eh.c6_matrix(r['goal_rates'], fit))
        dists = {name: aligned(*m[name]) for name in ('D_pow2', 'D', 'M', 'C')}
        dists['C6'] = aligned(*c6)
        bettable = eh.cagey_bettable(quote, quote, rule)
        rows.append({'league': league, 'phase': m['phase'], 'fixture_key': m['fixture_key'], 'week': m['week'],
                     'margin': int(m['margin']), 'book': quote['book'], 'main_ah': list(quote['main_ah']),
                     'dists': dists,
                     'events': [(side, float(line), float(price)) for side, lines in sorted(bettable.items())
                                for line, price, _ in lines]})
    return rows


def build(cache: Path, output: Path, workers: int | None, leagues=None) -> Path:
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    leagues = list(leagues or [*cfg['leagues'], CHAMPIONSHIP])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(build_league, leagues, [str(cache)] * len(leagues)))
    rows = [r for part in parts for r in part]
    output.mkdir(parents=True, exist_ok=True)
    target = output / 'build.pkl.gz'
    with gzip.open(target, 'wb') as handle:
        pickle.dump({'leagues': leagues, 'rows': rows}, handle)
    print({lg: sum(r['league'] == lg for r in rows) for lg in leagues})
    return target


# ---------------------------------------------------------------------------
# Shared pieces
# ---------------------------------------------------------------------------

HOLDOUT_SIZES = {'first domestic holdout (~640)': 640, 'first forward holdout (401)': 401, 'minimum (300)': 300}
GATE = rg.PR326
BAD_TEMPERS = {'too sharp (t 1.25)': 1.25, 'too flat (t 0.8)': 0.8}
TRUTHS = {'cagey-shaped (D_pow2)': ('D_pow2', 'D'), 'research-shaped (C6)': ('C6', 'C')}
RULES = ('S0', 'S1', 'B0', 'B1', 'B2', 'B3', 'L0', 'L1', 'P-NL', 'P-ROI')
COMPOSITES = {'G0 current (S0+B0+L0)': ('S0', 'B0', 'L0'), 'G1 (S0+B1+L0)': ('S0', 'B1', 'L0'),
              'G2 (S0+B2+L0)': ('S0', 'B2', 'L0'), 'G3 (S0+B3+L0)': ('S0', 'B3', 'L0'),
              'G4 (S1+B2+L1)': ('S1', 'B2', 'L1'), 'G5 (G4+P-NL)': ('S1', 'B2', 'L1', 'P-NL'),
              'G6 (G5+P-ROI)': ('S1', 'B2', 'L1', 'P-NL', 'P-ROI')}
CALIBRATION_ONLY = {'S0+B0 (current calibration)': ('S0', 'B0'), 'S0+B2': ('S0', 'B2'), 'S1+B2': ('S1', 'B2'),
                    'S1+B2+P-NL': ('S1', 'B2', 'P-NL')}


def one_x_two_v2(probs: np.ndarray, margins: np.ndarray) -> np.ndarray:
    """The main gate's calibration v2 on 1X2 forecasts: pass per repetition."""
    outcome = np.where(margins > 0, 0, np.where(margins == 0, 1, 2))
    ok = np.ones(len(margins), bool)
    for k in (0, 2):
        slopes, _ = logistic_batch(logit(probs[:, k]), (outcome == k).astype(float))
        ok &= (slopes >= 0.9) & (slopes <= 1.1)
    bands = []
    for k in range(3):
        tenth = np.minimum(9, (probs[:, k] * 10).astype(int))
        for b in np.unique(tenth):
            m = tenth == b
            if m.sum() >= 30:
                bands.append((k, m, probs[m, k].mean(), int(m.sum())))
    bar = NormalDist().inv_cdf(1 - 0.05 / (2 * max(1, len(bands))))
    for k, m, mean, n in bands:
        observed = (outcome[:, m] == k).mean(1)
        gap = np.abs(observed - mean)
        ok &= ~((gap > 0.05) & (gap / math.sqrt(mean * (1 - mean) / n) > bar))
    return ok


# ---------------------------------------------------------------------------
# Data views
# ---------------------------------------------------------------------------

def frame_for(rows, leagues, period):
    part = [r for r in rows if r['league'] in leagues and r['phase'] == period]
    weeks = sorted({r['week'] for r in part})
    index = {w: i for i, w in enumerate(weeks)}
    return part, np.array([index[r['week']] for r in part]), len(weeks)


def no_loss_events(part, dists, weeks, n_weeks) -> EventSet:
    match, sign, line, price, p = [], [], [], [], []
    for i, r in enumerate(part):
        for side, ln, pr in r['events']:
            s = 1 if side == 'home' else -1
            k = int(np.floor(round(ln * 4) / 4))
            match.append(i), sign.append(s), line.append(ln), price.append(pr)
            p.append(dists[i][s * SUPPORT >= -k].sum())
    return EventSet(match, sign, line, price, p, len(part), weeks, n_weeks)


def tempered(dists: np.ndarray, t: float) -> np.ndarray:
    out = np.power(np.maximum(dists, 1e-300), t)
    return out / out.sum(1, keepdims=True)


def summarise(passes: dict, names) -> dict:
    out = {name: float(1 - np.mean(passes[name])) for name in names if name in passes}
    for label, combo in {**COMPOSITES, **CALIBRATION_ONLY}.items():
        if all(c in passes for c in combo):
            out[label] = float(1 - np.mean(np.all([passes[c] for c in combo], axis=0)))
    return out


# ---------------------------------------------------------------------------
# 1. Simulation
# ---------------------------------------------------------------------------

def simulate(rows, leagues, reps: int, seed: int) -> dict:
    part, weeks, n_weeks = frame_for(rows, leagues, 'development')
    counts = week_counts(n_weeks)
    out = {'matches': len(part), 'weeks': n_weeks}
    rng = np.random.default_rng(seed)
    for t_index, (label, (truth, baseline)) in enumerate(TRUTHS.items()):
        dists = np.array([r['dists'][truth] for r in part])
        base = np.array([r['dists'][baseline] for r in part])
        cdf = np.cumsum(dists, 1)
        draws = rng.random((reps, len(part)))
        margins = np.empty((reps, len(part)), int)
        for i in range(len(part)):
            margins[:, i] = SUPPORT[np.minimum(np.searchsorted(cdf[i], draws[:, i], side='right'), len(SUPPORT) - 1)]
        ll_truth, ll_base = ah_all_log_loss(dists), ah_all_log_loss(base)
        idx = margins - SUPPORT[0]
        rows_idx = np.arange(len(part))[None]
        diff = ll_base[rows_idx, idx] - ll_truth[rows_idx, idx]
        true_gain = float(((ll_base - ll_truth) * dists).sum(1).mean())
        events = no_loss_events(part, dists, weeks, n_weeks)
        result = {**chunked(events, margins, counts), **log_loss_rules(diff, weeks, n_weeks, counts)}
        result['v2_1x2'] = one_x_two_v2(np.column_stack([dists[:, SUPPORT > 0].sum(1), dists[:, SUPPORT == 0].sum(1),
                                                        dists[:, SUPPORT < 0].sum(1)]), margins)
        entry = {'truth': truth, 'baseline': baseline, 'events': int(len(events.p)),
                 'bands_checked': result['bands_checked'], 'true_gain': true_gain,
                 'mean_gain': float(result['mean_gain'].mean()),
                 'fail': summarise(result, RULES), 'fail_v2_1x2_calibration': float(1 - result['v2_1x2'].mean()),
                 'slope_quantiles': [float(v) for v in np.nanquantile(result['slope'], [.025, .5, .975])],
                 'band_failure_share': {f'{b:+d} {t / 10:.1f}-{(t + 1) / 10:.1f} ({m} matches)': float(f / reps)
                                        for (b, t), m, f in zip(events.g_label, events.g_matches,
                                                                result['band_failures'])
                                        if m >= GATE['band_min_matches'] and f / reps >= 0.05},
                 'bad_models': {}}
        for bad_label, t in BAD_TEMPERS.items():
            bad = tempered(dists, t)
            ll_bad = ah_all_log_loss(bad)
            bad_diff = ll_base[rows_idx, idx] - ll_bad[rows_idx, idx]
            bad_result = {**chunked(no_loss_events(part, bad, weeks, n_weeks), margins, counts),
                          **log_loss_rules(bad_diff, weeks, n_weeks, counts)}
            entry['bad_models'][bad_label] = {'pass': {k: 1 - v for k, v in summarise(bad_result, RULES).items()},
                                              'true_gain_vs_baseline': float(((ll_base - ll_bad) * dists).sum(1).mean()),
                                              'slope_median': float(np.nanmedian(bad_result['slope']))}
        base_result = chunked(no_loss_events(part, base, weeks, n_weeks), margins, counts)
        entry['bad_models'][f'the baseline {baseline}'] = {
            'pass': {k: 1 - v for k, v in summarise(base_result, [r for r in RULES if not r.startswith('L')]).items()},
            'slope_median': float(np.nanmedian(base_result['slope']))}
        # release-gate-v2 (adopted 14 Dec 2026): written to adopted_release_gate_v2.json, never into results.json
        decision = rg.v2_passes(result, base_result['slope'], result, 'inclusion', GATE_V2)
        entry['_adopted'] = {'truth': truth, 'baseline': baseline, 'fail': adopted_shares(decision, result),
                             'bad_models': {}}
        for bad_label, t in BAD_TEMPERS.items():
            bad = tempered(dists, t)
            ll_bad = ah_all_log_loss(bad)
            bad_result = {**chunked(no_loss_events(part, bad, weeks, n_weeks), margins, counts),
                          **log_loss_rules(ll_base[rows_idx, idx] - ll_bad[rows_idx, idx], weeks, n_weeks, counts)}
            bad_decision = rg.v2_passes(bad_result, base_result['slope'], bad_result, 'inclusion', GATE_V2)
            entry['_adopted']['bad_models'][bad_label] = {
                k: 1 - v for k, v in adopted_shares(bad_decision, bad_result).items()}
        # release-gate-v2.1 (15 Dec 2026): the same draws, v2's slope rule fixed where the slope is unmeasurable
        decision21 = rg.v2_passes(result, base_result['slope'], result, 'inclusion', GATE_V21, base_result['slope_se'])
        entry['_adopted21'] = {'truth': truth, 'baseline': baseline, 'fail': adopted_shares(decision21, result, True),
                               'bad_models': {}}
        for bad_label, t in BAD_TEMPERS.items():
            bad = tempered(dists, t)
            ll_bad = ah_all_log_loss(bad)
            bad_result = {**chunked(no_loss_events(part, bad, weeks, n_weeks), margins, counts),
                          **log_loss_rules(ll_base[rows_idx, idx] - ll_bad[rows_idx, idx], weeks, n_weeks, counts)}
            bad_decision = rg.v2_passes(bad_result, base_result['slope'], bad_result, 'inclusion', GATE_V21,
                                        base_result['slope_se'])
            entry['_adopted21']['bad_models'][bad_label] = {
                k: 1 - v for k, v in adopted_shares(bad_decision, bad_result, True).items()}
        entry['_bits'] = {k: np.asarray(v, bool) for k, v in (
            ('S0', result['S0']), ('S1', result['S1']), ('B2', result['B2']), ('L0', result['L0']),
            ('L1', result['L1']), ('P-NL', result['P-NL']), ('slope_v2', decision['slope']),
            ('gate_v2', decision['passes']), ('slope_v21', decision21['slope']),
            ('slope_assessable_v21', decision21['slope_assessable']), ('gate_v21', decision21['passes']))}
        if leagues == [CHAMPIONSHIP]:
            k = FIXTURE_REPS
            entry['_fixture'] = {'match': events.match, 'sign': events.sign, 'line': events.line,
                                 'price': events.price, 'p': events.p,
                                 'p_baseline': no_loss_events(part, base, weeks, n_weeks).p,
                                 'weeks': weeks, 'n_weeks': np.array(n_weeks), 'margins': margins[:k].astype(np.int8),
                                 'll_diff': diff[:k]}
        out[label] = entry
    return out


FIXTURE_REPS = 20
GATE_V2 = rg.gate(rg.V2)
GATE_V21 = rg.gate(rg.V21)
ADOPTED = ('gate', 'calibration', 'slope', 'bands', 'log_loss_no_worse', 'picks_not_overconfident')


def adopted_shares(decision: dict, rules: dict, assessable: bool = False) -> dict:
    """release-gate-v2's fail shares: the gate (inclusion or simplification: pooled calibration, no worse, picks)
    and each part, the improvement precondition (development gain clear of zero) and the per-scope warnings."""
    out = {'gate': float(1 - decision['passes'].mean())}
    out.update({k: float(1 - decision[k].mean()) for k in ADOPTED[1:]})
    out['improvement_precondition'] = float(1 - rules['L0'].mean())
    out['warning_slope_clearly_outside'] = float(1 - rules['S1'].mean())
    out['warning_clear_bands'] = float(1 - rules['B2'].mean())
    if assessable:  # release-gate-v2.1: how often the slope does not decide
        out['slope_not_assessable'] = float(1 - decision['slope_assessable'].mean())
    return out


# ---------------------------------------------------------------------------
# 2. Pinnacle's margin-free AH probabilities, quoted lines only
# ---------------------------------------------------------------------------

def effective(dist: np.ndarray, line: float) -> float:
    won, lost = settle(SUPPORT, line)
    w, l = (dist * won).sum(), (dist * lost).sum()
    return float(w / (w + l)) if w + l > 0 else 0.5


PINNACLE_FIELDS = ('league', 'phase', 'week', 'book', 'main_ah', 'margin', 'p_C6', 'p_M')


def pinnacle_rows(rows) -> list[dict]:
    """The compact view the Pinnacle part reads: per match its quote, result and C6's and M's effective probability
    of the home side at the quoted line (the away side's is its complement)."""
    return [{'league': r['league'], 'phase': r['phase'], 'week': r['week'], 'book': r['book'],
             'main_ah': list(r['main_ah']), 'margin': r['margin'],
             'p_C6': effective(r['dists']['C6'], r['main_ah'][0]), 'p_M': effective(r['dists']['M'], r['main_ah'][0])}
            for r in rows]


def pinnacle_inputs(rows, leagues, period, half_only=False):
    part, weeks, n_weeks = frame_for(rows, leagues, period)
    part_idx = [i for i, r in enumerate(part) if r['book'] == 'pinnacle']
    if not part_idx:
        return None
    match, sign, line, price, p, p_base = [], [], [], [], [], {'C6': [], 'M': []}
    ll = {'Pinnacle': [], 'C6': [], 'M': []}
    for i in part_idx:
        r = part[i]
        home_line, home_price, away_price = r['main_ah']
        if half_only and round(home_line * 4) % 4 != 2:
            continue
        inverse = 1 / home_price + 1 / away_price
        p_home = (1 / home_price) / inverse
        for s, ln, pr, pp in ((1, home_line, home_price, p_home), (-1, -home_line, away_price, 1 - p_home)):
            if 1.2 < pr <= 2.0:
                match.append(i), sign.append(s), line.append(ln), price.append(pr), p.append(pp)
                for base in p_base:
                    p_base[base].append(r[f'p_{base}'] if s == 1 else 1 - r[f'p_{base}'])
        won, lost = settle(np.array([r['margin']]), home_line)
        for name, prob in (('Pinnacle', p_home), ('C6', r['p_C6']), ('M', r['p_M'])):
            prob = min(max(prob, 1e-12), 1 - 1e-12)
            ll[name].append(float(-(won[0] * math.log(prob) + lost[0] * math.log(1 - prob))))
    if not match:
        return None
    events = EventSet(match, sign, line, price, p, len(part), weeks, n_weeks, weighted=True)
    margins = np.array([[r['margin'] for r in part]])
    used = sorted({i for i in part_idx if not half_only or round(part[i]['main_ah'][0] * 4) % 4 == 2})
    return {'part': part, 'weeks': weeks, 'n_weeks': n_weeks, 'events': events, 'margins': margins, 'used': used,
            'lls': {k: np.array(v) for k, v in ll.items()}, 'p_base': {k: np.array(v) for k, v in p_base.items()}}


def pinnacle(rows, leagues, period, half_only=False) -> dict | None:
    inputs = pinnacle_inputs(rows, leagues, period, half_only)
    if inputs is None:
        return None
    part, weeks, n_weeks, events, margins = (inputs[k] for k in ('part', 'weeks', 'n_weeks', 'events', 'margins'))
    result = events.rules(margins)
    used, lls = inputs['used'], inputs['lls']
    w_idx = weeks[used]
    versus = {}
    for base in ('C6', 'M'):
        lr = log_loss_rules((lls[base] - lls['Pinnacle'])[None], w_idx, n_weeks)
        versus[base] = {'L0': bool(lr['L0'][0]), 'L1': bool(lr['L1'][0]), 'mean_gain': float(lr['mean_gain'][0]),
                        'interval': [float(v) for v in lr['interval'][0]]}
    y, w = events.outcome(margins)
    passes = {k: result[k] for k in ('S0', 'S1', 'B0', 'B1', 'B2', 'B3', 'P-NL', 'P-ROI')}
    for base in ('C6', 'M'):
        for rule in ('L0', 'L1'):
            passes[f'{rule} vs {base}'] = np.array([versus[base][rule]])
    fails = [k for k, v in passes.items() if not v[0]]
    composite = {}
    for label, combo in COMPOSITES.items():
        for base in ('C6', 'M'):
            names = [f'{c} vs {base}' if c.startswith('L') else c for c in combo]
            composite[f'{label}, L vs {base}'] = bool(all(passes[n][0] for n in names))
    return {'matches': len(used), 'events': int(len(events.p)), 'weeks': n_weeks,
            'event_weight': float(w.sum()), 'mean_forecast': float((events.p * w[0]).sum() / w.sum()),
            'observed': float((y[0] * w[0]).sum() / w.sum()), 'slope': float(result['slope'][0]),
            'bands_checked': result['bands_checked'], 'failing_bands_B0': int(result['band_failures'].sum()),
            'pick_gap': float(result['pick_gap'][0]), 'roi': float(result['roi'][0]),
            'log_loss': versus, 'failed_rules': fails, 'composites_pass': composite}


def pinnacle_adopted(rows, leagues, period, gate: dict | None = None) -> dict | None:
    """release-gate-v2 on Pinnacle's margin-free view of one scope and period (all quoted lines): pooled calibration
    with the slope relative to the baseline's on the same events, "no worse" log loss with its power, the pick check,
    the warnings; with the baseline C6 and, as context, M."""
    inputs = pinnacle_inputs(rows, leagues, period)
    if inputs is None:
        return None
    events, margins, weeks, n_weeks = (inputs[k] for k in ('events', 'margins', 'weeks', 'n_weeks'))
    counts = week_counts(n_weeks)
    cand = events.rules(margins, counts)
    league_of = np.array([r['league'] for r in inputs['part']])
    warnings = rg.league_warnings(events, league_of, margins, counts)
    out = {}
    for base in ('C6', 'M'):
        base_rules = events.subset(None, inputs['p_base'][base]).rules(margins, counts)
        loss = log_loss_rules((inputs['lls'][base] - inputs['lls']['Pinnacle'])[None], weeks[inputs['used']],
                              n_weeks, counts)
        gate = gate or GATE_V2
        decision = rg.v2_passes(cand, base_rules['slope'], loss, 'inclusion', gate, base_rules['slope_se'])
        extra = {} if gate['name'] == rg.V2 else {
            'slope_assessable': bool(decision['slope_assessable'][0]),
            'pinnacle_slope_interval_width': float(rg.interval_width(cand['slope_se'])[0]),
            'baseline_slope_interval_width': float(rg.interval_width(base_rules['slope_se'])[0])}
        out[f'against {base}'] = {**extra,
            'passes': bool(decision['passes'][0]), 'pinnacle_slope': float(cand['slope'][0]),
            'baseline_slope': float(base_rules['slope'][0]),
            **{k: bool(decision[k][0]) for k in ADOPTED[1:]},
            'log_loss': {'mean_gain': float(loss['mean_gain'][0]), 'interval_95': [float(v) for v in loss['interval'][0]],
                         'smallest_detectable_gain_80': float(loss['mde_80'][0])},
            'improvement_precondition': bool(loss['L0'][0])}
    out['warnings'] = {lg: {'slope_clearly_outside': bool(w['slope_clearly_outside'][0]),
                            'clear_bands': bool(w['clear_bands'][0]),
                            **({} if (gate or GATE_V2)['name'] == rg.V2 else
                               {'slope_interval_width': float(w['slope_interval_width'][0])})}
                       for lg, w in warnings.items()}
    return out


# ---------------------------------------------------------------------------
# 3. Power of the log-loss rule
# ---------------------------------------------------------------------------

POWER_PAIRS = (('C6', 'C'), ('D_pow2', 'D'), ('M', 'C6'))


def power(rows, eight, championship) -> dict:
    out = {}
    for cand, base in POWER_PAIRS:
        entry = {}
        for scope, leagues in (('eight leagues', eight), ('Championship', [championship])):
            part, weeks, n_weeks = frame_for(rows, leagues, 'development')
            if not part:
                continue
            idx = np.array([r['margin'] for r in part]) - SUPPORT[0]
            lc = ah_all_log_loss(np.array([r['dists'][cand] for r in part]))[np.arange(len(part)), idx]
            lb = ah_all_log_loss(np.array([r['dists'][base] for r in part]))[np.arange(len(part)), idx]
            diff = lb - lc
            onehot = np.zeros((len(part), n_weeks))
            onehot[np.arange(len(part)), weeks] = 1
            counts = week_counts(n_weeks)
            means = ((diff @ onehot) @ counts) / ((np.ones(len(part)) @ onehot) @ counts)
            se = float(means.std(ddof=1))
            sigma = se * math.sqrt(len(part))
            interval = [float(v) for v in np.quantile(means, [.025, .975])]
            entry[scope] = {'fixtures': len(part), 'weeks': n_weeks, 'observed_gain': float(diff.mean()),
                            'interval': interval, 'se': se, 'sigma_per_fixture': sigma,
                            'mean_log_loss_baseline': float(lb.mean()),
                            'mde_at_own_size': (Z95 + Z80) * se}
        sigma = entry['eight leagues']['sigma_per_fixture']
        sizes = {'development, eight leagues pooled': entry['eight leagues']['fixtures']}
        sizes.update({f'development, {lg}': sum(r['league'] == lg and r['phase'] == 'development' for r in rows)
                      for lg in eight})
        sizes['validation, eight leagues pooled'] = sum(r['league'] in eight and r['phase'] == 'validation'
                                                        for r in rows)
        sizes.update(HOLDOUT_SIZES)
        entry['mde'] = {k: (Z95 + Z80) * sigma / math.sqrt(n) for k, n in sizes.items() if n}
        entry['sizes'] = sizes
        out[f'{cand} vs {base}'] = entry
    return out


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def load_builds(build_dirs) -> list[dict]:
    rows = []
    for build_dir in build_dirs:
        with gzip.open(Path(build_dir) / 'build.pkl.gz', 'rb') as handle:
            rows.extend(pickle.load(handle)['rows'])
    return rows


def report_main(build_dirs, output: Path, reps: int) -> None:
    rows = load_builds(build_dirs)
    if any(r['phase'] not in PERIODS for r in rows):
        raise SystemExit('only development and validation rows may be read')
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    eight = list(cfg['leagues'])
    scopes = {**{lg: [lg] for lg in eight}, CHAMPIONSHIP: [CHAMPIONSHIP], 'Eight leagues pooled': eight}
    results = {'rule': 'evaluation/gate_false_fail/rule.md', 'reps': reps, 'seed': SEED,
               'simulation': {}, 'pinnacle': {}, 'power': power(rows, eight, CHAMPIONSHIP)}
    adopted = {'release_gate': rg.V2, 'gate': GATE_V2, 'reps': reps, 'seed': SEED,
               'simulation': {}, 'pinnacle': {}}
    adopted21 = {'release_gate': rg.V21, 'gate': GATE_V21, 'reps': reps, 'seed': SEED,
                 'simulation': {}, 'pinnacle': {}}
    bits, fixture = {}, {}
    for i, (scope, leagues) in enumerate(scopes.items()):
        print('simulating', scope, flush=True)
        entry = simulate(rows, leagues, reps, SEED + i)
        adopted['simulation'][scope] = {}
        adopted21['simulation'][scope] = {}
        for label in TRUTHS:
            adopted['simulation'][scope][label] = entry[label].pop('_adopted')
            adopted21['simulation'][scope][label] = entry[label].pop('_adopted21')
            for rule, values in entry[label].pop('_bits').items():
                bits[f'{scope}|{label}|{rule}'] = values
            for key, values in entry[label].pop('_fixture', {}).items():
                fixture[f'{label}|{key}'] = values
        results['simulation'][scope] = entry
    compact = pinnacle_rows(rows)
    for scope, leagues in scopes.items():
        results['pinnacle'][scope] = {}
        adopted['pinnacle'][scope] = {}
        adopted21['pinnacle'][scope] = {}
        for period in PERIODS:
            results['pinnacle'][scope][period] = pinnacle(compact, leagues, period)
            results['pinnacle'][scope][f'{period}, half lines only'] = pinnacle(compact, leagues, period, True)
            adopted['pinnacle'][scope][period] = pinnacle_adopted(compact, leagues, period)
            adopted21['pinnacle'][scope][period] = pinnacle_adopted(compact, leagues, period, GATE_V21)
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps(results, indent=2, sort_keys=True, default=float) + '\n',
                                         encoding='utf-8', newline='\n')
    for name, value in ((ADOPTED_FILE, adopted), (ADOPTED_V21_FILE, adopted21)):
        (output / name).write_text(json.dumps(value, indent=2, sort_keys=True, default=float) + '\n',
                                   encoding='utf-8', newline='\n')
    write_npz(output / BITS_FILE, {k: np.packbits(v) for k, v in bits.items()})
    write_npz(output / SIMULATION_FIXTURE, fixture)
    write_gzip_json(output / PINNACLE_FIXTURE, [{k: r[k] for k in PINNACLE_FIELDS} for r in compact])
    render_report(output)  # from the files just written (sorted keys), as the render command


ADOPTED_FILE = 'adopted_release_gate_v2.json'
ADOPTED_V21_FILE = 'adopted_release_gate_v2_1.json'
BITS_FILE = 'adopted_decisions.npz'            # per repetition: PR #326's rules and release-gate-v2's decisions
SIMULATION_FIXTURE = 'fixture_championship_simulation.npz'  # the Championship scope, first FIXTURE_REPS draws
PINNACLE_FIXTURE = 'fixture_pinnacle.json.gz'  # every development and validation match's quote view


def write_npz(path: Path, arrays: dict) -> None:
    """Deterministic npz (fixed zip timestamps), so a rerun writes the same bytes."""
    import io
    import zipfile
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(arrays):
            buffer = io.BytesIO()
            np.save(buffer, np.asarray(arrays[name]), allow_pickle=False)
            info = zipfile.ZipInfo(f'{name}.npy', date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, buffer.getvalue())


def write_gzip_json(path: Path, value) -> None:
    text = json.dumps(value, sort_keys=True, separators=(',', ':')).encode('utf-8')
    with open(path, 'wb') as raw, gzip.GzipFile(fileobj=raw, mode='wb', mtime=0, filename='') as handle:
        handle.write(text)


def unpack_bits(path: Path) -> dict:
    with np.load(path) as data:
        return {k: np.unpackbits(data[k]).astype(bool) for k in data.files}


def pct(v) -> str:
    return '-' if v is None or (isinstance(v, float) and not np.isfinite(v)) else f'{100 * v:.1f}%'


def num(v, digits=4) -> str:
    return '-' if v is None or (isinstance(v, float) and not np.isfinite(v)) else f'{v:+.{digits}f}'


def render(results: dict) -> str:
    sim, pin, pw = results['simulation'], results['pinnacle'], results['power']
    out = ['# How often does the release gate fail a good model?', '',
           f"Rule `{results['rule']}` (fixed before any figure). Evaluation only; no holdout read. "
           f"{results['reps']:,} repetitions per league and truth, seed {results['seed']}. "
           'Written by `scripts/gate_false_fail.py`. A share is the share of repetitions that FAIL the rule; '
           'a perfectly calibrated model should fail rarely.', '']
    out += ['## 1. A perfectly calibrated model on the development matches', '',
            'Gate G0 = S0 (no-loss slope 0.90-1.10) + B0 (no line band x tenth with 30+ matches off by more than 5 '
            'points) + L0 (AH all lines log loss better than the baseline, week-resampled 95% interval above zero). '
            "The 1X2 v2 column is the main gate's calibration rule (context).", '']
    for label in TRUTHS:
        first = next(iter(sim.values()))[label]
        out += [f"### Truth {label}; log-loss baseline {first['baseline']}", '',
                '| Scope | Matches | Events | Bands checked | Slope 95% range | True gain | S0 fails | B0 fails | '
                'S0 or B0 | L0 fails | G0 fails | 1X2 v2 fails |',
                '| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        for scope, entry in sim.items():
            e = entry[label]
            f = e['fail']
            lo, mid, hi = e['slope_quantiles']
            out.append(f"| {scope} | {entry['matches']:,} | {e['events']:,} | {e['bands_checked']} | "
                       f"{lo:.2f}-{hi:.2f} | {num(e['true_gain'])} | {pct(f['S0'])} | {pct(f['B0'])} | "
                       f"{pct(f['S0+B0 (current calibration)'])} | {pct(f['L0'])} | {pct(f['G0 current (S0+B0+L0)'])} | "
                       f"{pct(e['fail_v2_1x2_calibration'])} |")
        out.append('')
        often = [(scope, b, v) for scope, entry in sim.items() for b, v in entry[label]['band_failure_share'].items()]
        if often:
            out += ['Bands that fail B0 in at least 5% of repetitions (line band, tenth, matches): ' +
                    '; '.join(f'{scope} {b} {pct(v)}' for scope, b, v in sorted(often, key=lambda t: -t[2])[:12]) +
                    '.', '']
    out += ['## 2. Pinnacle margin-free AH probabilities (quoted lines only)', '',
            "Pinnacle's main line, margin removed proportionally; each side priced in (1.20, 2.00] is an event, "
            'scored on the settlement the price is fair for (half lines: exactly the no-loss event). L0 here is '
            'the quoted line\'s log loss against C6 and against M. "Failed" lists every rule that fails.', '',
            '| Scope | Period | Matches | Events | Slope | B0 failing bands | Gain vs C6 (95% interval) | '
            'Gain vs M (95% interval) | Picks: observed minus forecast | Picks ROI | Failed |',
            '| --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |']
    for scope, periods in pin.items():
        for period, e in periods.items():
            if e is None:
                continue
            c6, m = e['log_loss']['C6'], e['log_loss']['M']
            out.append(f"| {scope} | {period} | {e['matches']:,} | {e['events']:,} | {e['slope']:.2f} | "
                       f"{e['failing_bands_B0']} | {num(c6['mean_gain'])} ({num(c6['interval'][0])} to "
                       f"{num(c6['interval'][1])}) | {num(m['mean_gain'])} ({num(m['interval'][0])} to "
                       f"{num(m['interval'][1])}) | {num(e['pick_gap'], 3)} | {pct(e['roi'])} | "
                       f"{', '.join(e['failed_rules']) or 'none'} |")
    out.append('')
    out += ['## 3. Power of the log-loss rule (L0)', '',
            'Minimum detectable gain (AH all lines, mean per fixture) at 80% power, one-sided 2.5%: '
            '2.80 x SE, SE the week-resampled standard error on development scaled by 1 / sqrt(fixtures). '
            'Observed: the real development gain of the pair (already inspected data).', '']
    pairs = list(pw)
    out += ['| Dataset | Fixtures | ' + ' | '.join(f'MDE {p}' for p in pairs) + ' |',
            '| --- | ---: | ' + ' | '.join('---:' for _ in pairs) + ' |']
    for size_label, n in pw[pairs[0]]['sizes'].items():
        out.append(f'| {size_label} | {n:,} | ' + ' | '.join(f"{pw[p]['mde'][size_label]:.4f}" for p in pairs) + ' |')
    out += ['', '| Pair | Scope | Fixtures | Observed gain (95% interval) | MDE at own size | Baseline mean log loss |',
            '| --- | --- | ---: | --- | ---: | ---: |']
    for p in pairs:
        for scope in ('eight leagues', 'Championship'):
            e = pw[p].get(scope)
            if e:
                out.append(f"| {p} | {scope} | {e['fixtures']:,} | {num(e['observed_gain'])} "
                           f"({num(e['interval'][0])} to {num(e['interval'][1])}) | {e['mde_at_own_size']:.4f} | "
                           f"{e['mean_log_loss_baseline']:.4f} |")
    out.append('')
    out += ['## 4. Revised gates', '',
            'S1: slope fails only when its 95% interval (clustered by match) is entirely outside 0.90-1.10. '
            'B1: band off by more than 5 points AND z > 1.96; B2: same with a Bonferroni bar; B3: 100+ matches. '
            'L1: "no worse" (fails only when clearly worse). P-NL / P-ROI: one pick per match (highest no-loss '
            'probability), fails when observed minus forecast no-loss / ROI is clearly below zero.', '']
    names = [*RULES, *CALIBRATION_ONLY, *COMPOSITES]
    for label in TRUTHS:
        out += [f'### False-fail rate, truth {label}', '',
                '| Scope | ' + ' | '.join(names) + ' |', '| --- | ' + ' | '.join('---:' for _ in names) + ' |']
        for scope, entry in sim.items():
            f = entry[label]['fail']
            out.append(f'| {scope} | ' + ' | '.join(pct(f.get(n)) for n in names) + ' |')
        out.append('')
        bad_names = [*RULES, *CALIBRATION_ONLY, *COMPOSITES]
        out += [f'Known-bad models under the same truth: share of repetitions that PASS (a miss). Truth {label}.', '',
                '| Scope | Model | Median slope | ' + ' | '.join(bad_names) + ' |',
                '| --- | --- | ---: | ' + ' | '.join('---:' for _ in bad_names) + ' |']
        for scope, entry in sim.items():
            for model, b in entry[label]['bad_models'].items():
                out.append(f"| {scope} | {model} | {b['slope_median']:.2f} | " +
                           ' | '.join(pct(b['pass'].get(n)) for n in bad_names) + ' |')
        out.append('')
    out += ['### Pinnacle: does each version pass?', '',
            'Scopes x periods (nine leagues and the eight pooled, development and validation, all quoted lines) '
            'that each version passes, with L against C6 and against M.', '']
    cells = [(scope, period, e) for scope, periods in pin.items() for period, e in periods.items()
             if e is not None and 'half' not in period]
    out += ['| Version | Passes, L vs C6 | Passes, L vs M |', '| --- | ---: | ---: |']
    for label in COMPOSITES:
        a = sum(e['composites_pass'][f'{label}, L vs C6'] for _, _, e in cells)
        b = sum(e['composites_pass'][f'{label}, L vs M'] for _, _, e in cells)
        out.append(f'| {label} | {a} of {len(cells)} | {b} of {len(cells)} |')
    out.append('')
    return '\n'.join(out) + '\n'


def render_adopted(adopted: dict) -> str:
    sim, pin = adopted['simulation'], adopted['pinnacle']
    out = ['## 5. The adopted version, release-gate-v2 (Paul, 14 Dec 2026)', '',
           'Added after Paul adopted the revised gate; computed by `release_gate.py`, the code the harness runs, on the '
           'same draws as sections 1-4 (whose figures are unchanged). Gate (league inclusion or simplification): '
           'pooled calibration (slope 0.90-1.10 or closer to 1 than the baseline\'s on the same events; bands more '
           'than 5 points off AND Bonferroni-clear) + log loss "no worse" + picks not overconfident. An improvement '
           'needs its development + validation gain clear of zero first ("Improvement precondition" = L0 on '
           'development here), then the gate on the holdout. Warnings (per league, never failing): slope clearly '
           'outside, statistically clear bands. Shares are of repetitions that FAIL.', '']
    parts = [('gate', 'Gate fails'), ('calibration', 'Calibration'), ('slope', 'Slope'), ('bands', 'Bands'),
             ('log_loss_no_worse', 'No worse'), ('picks_not_overconfident', 'Picks'),
             ('improvement_precondition', 'Improvement precondition'),
             ('warning_slope_clearly_outside', 'Warning: slope'), ('warning_clear_bands', 'Warning: bands')]
    for label in TRUTHS:
        first = next(iter(sim.values()))[label]
        out += [f"### Perfect model, truth {label}; baseline {first['baseline']}", '',
                '| Scope | ' + ' | '.join(h for _, h in parts) + ' |', '| --- | ' + ' | '.join('---:' for _ in parts) + ' |']
        for scope, entry in sim.items():
            f = entry[label]['fail']
            out.append(f'| {scope} | ' + ' | '.join(pct(f[k]) for k, _ in parts) + ' |')
        out += ['', 'Known-bad models: share of repetitions that PASS the gate (a miss).', '',
                '| Scope | ' + ' | '.join(BAD_TEMPERS) + ' |', '| --- | ' + ' | '.join('---:' for _ in BAD_TEMPERS) + ' |']
        for scope, entry in sim.items():
            out.append(f'| {scope} | ' + ' | '.join(pct(entry[label]['bad_models'][b]['gate']) for b in BAD_TEMPERS)
                       + ' |')
        out.append('')
    out += ['### Pinnacle margin-free AH probabilities (quoted lines), release-gate-v2', '',
            'Each scope judged as if it were the scope of a decision; for the pooled scope the per-league warnings '
            'are listed.', '',
            '| Scope | Period | Baseline | Passes | Slope (baseline) | Slope ok | Bands ok | No worse: gain (95% interval), '
            'smallest detectable | Picks ok | Improvement precondition |',
            '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    yes = lambda v: 'yes' if v else 'no'  # noqa: E731
    for scope, periods in pin.items():
        for period, e in periods.items():
            if e is None:
                continue
            for base in ('C6', 'M'):
                a = e[f'against {base}']
                ll = a['log_loss']
                out.append(f"| {scope} | {period} | {base} | {yes(a['passes'])} | {a['pinnacle_slope']:.2f} "
                           f"({a['baseline_slope']:.2f}) | {yes(a['slope'])} | {yes(a['bands'])} | "
                           f"{yes(a['log_loss_no_worse'])}: {num(ll['mean_gain'])} ({num(ll['interval_95'][0])} to "
                           f"{num(ll['interval_95'][1])}), {ll['smallest_detectable_gain_80']:.4f} | "
                           f"{yes(a['picks_not_overconfident'])} | {yes(a['improvement_precondition'])} |")
    pooled = [(period, e) for period, e in pin.get('Eight leagues pooled', {}).items() if e]
    for period, e in pooled:
        flagged = [f"{lg} ({', '.join(n for n, v in (('slope', w['slope_clearly_outside']), ('bands', w['clear_bands'])) if v)})"
                   for lg, w in e['warnings'].items() if w['slope_clearly_outside'] or w['clear_bands']]
        out.append(f"\nEight leagues pooled, {period}: per-league warnings: {'; '.join(flagged) or 'none'}.")
    out.append('')
    return '\n'.join(out) + '\n'


def render_report(output: Path) -> None:
    """report.md from the files in `output`: sections 1-4 (results.json), 5 (release-gate-v2) and 6 (v2.1)."""
    def read(name):
        path = output / name
        return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    results, adopted, adopted21 = read('results.json'), read(ADOPTED_FILE), read(ADOPTED_V21_FILE)
    text = render(results) + (render_adopted(adopted) if adopted else '')
    if adopted and adopted21:
        text += render_v21(adopted, adopted21)
    (output / 'report.md').write_text(text, encoding='utf-8', newline='\n')


def render_v21(v2: dict, v21: dict) -> str:
    """Section 6: release-gate-v2.1 beside release-gate-v2 on the same draws and the same Pinnacle views."""
    yes = lambda v: 'yes' if v else 'no'  # noqa: E731
    out = ['## 6. release-gate-v2.1: the slope rule where the slope cannot be measured (Paul, 15 Dec 2026)', '',
           'Same draws and views as sections 1-5, computed by `release_gate.py`. A candidate slope whose 95% interval '
           '(clustered sandwich standard error) is wider than 0.5 is "not assessable" and does not decide: calibration '
           'then rests on the statistically clear band rule. A measurable slope passes inside 0.90-1.10, or closer to 1 '
           'than the baseline\'s when the baseline\'s slope is measurable too and the candidate\'s is within '
           '0.80-1.25. Log loss and the pick check as in v2.', '']
    for label in TRUTHS:
        first = next(iter(v21['simulation'].values()))[label]
        out += [f"### Perfect model, truth {label}; baseline {first['baseline']}", '',
                'Gate fails: share of repetitions. Known-bad models: share that PASS (a miss).', '',
                '| Scope | Gate fails, v2 | Gate fails, v2.1 | Slope fails, v2 | Slope fails, v2.1 | Slope not assessable, '
                'v2.1 | ' + ' | '.join(f'{b}: v2 / v2.1' for b in BAD_TEMPERS) + ' |',
                '| --- | ---: | ---: | ---: | ---: | ---: | ' + ' | '.join('---:' for _ in BAD_TEMPERS) + ' |']
        for scope in v21['simulation']:
            a, b = v2['simulation'][scope][label], v21['simulation'][scope][label]
            out.append(f"| {scope} | {pct(a['fail']['gate'])} | {pct(b['fail']['gate'])} | {pct(a['fail']['slope'])} | "
                       f"{pct(b['fail']['slope'])} | {pct(b['fail']['slope_not_assessable'])} | "
                       + ' | '.join(f"{pct(a['bad_models'][t]['gate'])} / {pct(b['bad_models'][t]['gate'])}"
                                    for t in BAD_TEMPERS) + ' |')
        out.append('')
    out += ['### Pinnacle margin-free AH probabilities (quoted lines), release-gate-v2.1', '',
            '| Scope | Period | Baseline | Passes v2 | Passes v2.1 | Slope (interval width) | Baseline slope (width) | '
            'Slope, v2.1 | Bands ok | No worse | Picks ok |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for scope, periods in v21['pinnacle'].items():
        for period, e in periods.items():
            if e is None:
                continue
            for base in ('C6', 'M'):
                a, old = e[f'against {base}'], v2['pinnacle'][scope][period][f'against {base}']
                status = 'not assessable' if not a['slope_assessable'] else 'passes' if a['slope'] else 'fails'
                out.append(f"| {scope} | {period} | {base} | {yes(old['passes'])} | {yes(a['passes'])} | "
                           f"{a['pinnacle_slope']:.2f} ({a['pinnacle_slope_interval_width']:.2f}) | "
                           f"{a['baseline_slope']:.2f} ({a['baseline_slope_interval_width']:.2f}) | {status} | "
                           f"{yes(a['bands'])} | {yes(a['log_loss_no_worse'])} | {yes(a['picks_not_overconfident'])} |")
    out += ['', 'Passes, single leagues (nine leagues x two periods) and pooled (two periods):', '',
            '| Baseline | Single leagues, v2 | Single leagues, v2.1 | Pooled, v2 | Pooled, v2.1 |', '| --- | ---: | ---: | ---: | ---: |']
    for base in ('C6', 'M'):
        counts = []
        for version in (v2, v21):
            cells = [(scope, e[f'against {base}']['passes']) for scope, periods in version['pinnacle'].items()
                     for e in periods.values() if e]
            counts.append((sum(p for s, p in cells if s != 'Eight leagues pooled'),
                           sum(s != 'Eight leagues pooled' for s, _ in cells),
                           sum(p for s, p in cells if s == 'Eight leagues pooled'),
                           sum(s == 'Eight leagues pooled' for s, _ in cells)))
        (a1, a2, a3, a4), (b1, b2, b3, b4) = counts
        out.append(f'| {base} | {a1} of {a2} | {b1} of {b2} | {a3} of {a4} | {b3} of {b4} |')
    out.append('')
    return '\n'.join(out) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    b = sub.add_parser('build')
    b.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    b.add_argument('--output', type=Path, required=True)
    b.add_argument('--workers', type=int, default=None)
    b.add_argument('--leagues', nargs='*')
    r = sub.add_parser('report')
    r.add_argument('--build', type=Path, nargs='+', required=True)
    r.add_argument('--output', type=Path, required=True)
    r.add_argument('--reps', type=int, default=REPS)
    sub.add_parser('render', help='rewrite report.md from results.json').add_argument('--output', type=Path,
                                                                                    required=True)
    args = parser.parse_args(argv)
    if args.command == 'build':
        build(args.cache, args.output, args.workers, args.leagues)
    elif args.command == 'render':
        render_report(args.output)
    else:
        report_main(args.build, args.output, args.reps)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
