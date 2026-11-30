"""AH blend study (docs/plan.md, Phase 7): how much weight the research model deserves on top of the cagey tier.

Offline evaluation only. The live master, the cagey tier, the value shortlist and every pick are unchanged. No
holdout row is read: the training set comes from a locked harness run (evaluate_league with include_holdout False
skips every holdout match before its prices or result are read), and the script refuses any holdout row.

Training set, one row per scored match (development, validation and retrospective):
  * cagey tier: D_pow2 (live for domestic leagues since 17 Nov 2026); where D_pow2's power fit fails its check the
    match falls back to D, as live does (counted). D is also kept, as a sensitivity.
  * research: C6 (live research v5 for domestic leagues), the harness's walk-forward C6; C (v4) as a sensitivity.
  * market reference: M, the margin-free fit to 1X2, totals and the main AH line of the period bookmaker
    (Pinnacle to 15 Jan 2026, Bet365 with the margin removed after, the existing backtest convention).
  * the period bookmaker's 1X2, O/U 2.5 and main AH line and prices, and the final score.

    python scripts/ah_blend_report.py --dataset <path.jsonl.gz> --output evaluation/ah_blend

The dataset is built (about an hour: one locked harness pass over 8 leagues) when the file does not exist, and
reused when it does; its sha256 goes in the summary.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ah_blend as ab  # noqa: E402
import evaluation_harness as eh  # noqa: E402

VERSION = 'ah-blend-report-v1'
GRIDS = ('M', 'D', 'D_pow2', 'C')  # computed in the harness pass; C6 is added from the walk-forward fits
CAGEY = 'D_pow2'


# ---------------------------------------------------------------------------
# Training set
# ---------------------------------------------------------------------------

def league_rows(league, cache, cfg):
    """One league's rows from a locked harness pass: C, D, M and D_pow2 margin distributions, prices and result,
    and C's research rows for C6's walk-forward fits."""
    rows = []
    out = eh.evaluate_league(league, cache, cfg, False, keep=set(GRIDS), master_rows=rows, cagey=(CAGEY,))
    research = list(out[6])
    if any(r['phase'] == 'holdout' for r in rows) or any(r['identity']['phase'] == 'holdout' for r in research):
        raise ValueError('Locked holdout rows leaked into the AH blend training set')
    return rows, research


def build_dataset(cache, cfg, workers=None) -> list:
    leagues = list(cfg['leagues'])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(league_rows, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for rows, _ in parts for f in rows]
    eh.master_attach_c6(fixtures, [r for _, research in parts for r in research], cfg)
    out = []
    for f in fixtures:
        if f['phase'] == 'holdout':
            raise ValueError('holdout row in the training set')
        dist = {}
        for name in (*GRIDS, 'C6'):
            value = f.get(name)
            dist[name] = None if value is None else [round(float(v), 12) for v in ab.align(*value)]
        out.append({k: f[k] for k in ('fixture_key', 'league', 'date', 'week', 'phase', 'market_book', 'margin',
                                      'total_goals', 'hda', 'ou', 'ah')} | {'dist': dist})
    out.sort(key=lambda r: (r['date'], r['fixture_key']))
    return out


def save_dataset(rows, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, 'wt', encoding='utf-8') as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + '\n')


def load_dataset(path: Path) -> list:
    with gzip.open(path, 'rt', encoding='utf-8') as handle:
        rows = [json.loads(line) for line in handle]
    if any(r['phase'] == 'holdout' for r in rows):
        raise ValueError('holdout row in the training set')
    return rows


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Folds and arrays
# ---------------------------------------------------------------------------

# Time-ordered folds (expanding window; train on every earlier development or validation match, test on the next
# block; nothing shuffled). The cagey correction was fitted on matches to 30 Jun 2025, so on the 2023/24 and
# 2024/25 test folds the cagey tier is in-sample (it has seen those results); validation is the first fold where
# both inputs are out-of-sample. Retrospective is Bet365-priced and already scored elsewhere: diagnostic only.
FOLDS = (
    {'name': '2023/24', 'train_end': '2023-07-01', 'test_start': '2023-07-01', 'test_end': '2024-07-01'},
    {'name': '2024/25', 'train_end': '2024-07-01', 'test_start': '2024-07-01', 'test_end': '2025-07-01'},
    {'name': 'validation', 'train_end': '2025-07-01', 'test_start': '2025-07-01', 'test_end': '2026-01-16'},
    {'name': 'retrospective', 'train_end': '2026-01-16', 'test_start': '2026-01-16', 'test_end': None},
)
HELD_OUT = ('2023/24', '2024/25', 'validation')  # Pinnacle-priced held-out folds, pooled in the main tables
MODELS = ('M', 'cagey', 'cagey_sharp', 'blend', 'blend_draw')
MODEL_LABELS = {'M': 'Pinnacle alone (M)', 'cagey': 'Cagey tier (D_pow2)', 'cagey_sharp': 'Cagey sharpened (p^a)',
                'blend': 'Blend', 'blend_draw': 'Blend + draw term'}
AH_LINES = tuple(i / 4 for i in range(-8, 9))  # the harness's AH all lines (research_backtest.AH_LINES)
LINE_BUCKETS = (('0 to 0.25', 0., .25), ('0.5 to 0.75', .5, .75), ('1.0 to 1.25', 1., 1.25), ('1.5 and above', 1.5, 99.))
THRESHOLDS = (0., .02, .04, .06)
COST = .01  # per unit staked, deducted from every bet's return and from its edge before the threshold
BALANCED = (2.0, 3.5)  # balanced match: home and away 1X2 odds both in [2.00, 3.50]
DRAW_BAND = .02  # draw calibration bands (draw probabilities sit in 0.15-0.35, so tenths would give 2 bands)
SAMPLES, SEED = 2000, 136  # paired differences and returns: the harness's week bootstrap
WEIGHT_SAMPLES = 1000  # week bootstrap refits of the pool and logistic weights
SENSITIVITY_SAMPLES = 400
V2 = 'slopes-0.90-1.10-bands-30-5pp-bonferroni-v2'
V3 = 'slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3'


def arrays(rows, cfg) -> dict:
    """Column arrays of the usable rows: research C6, a cagey grid (D_pow2, else D as live falls back) and M."""
    usable = [r for r in rows if r['dist']['C6'] is not None and r['dist']['M'] is not None
              and (r['dist']['D_pow2'] is not None or r['dist']['D'] is not None)]
    out = {'dropped_no_research_or_market': len(rows) - len(usable)}
    out['date'] = pd.to_datetime([r['date'] for r in usable]).to_numpy()
    for key in ('fixture_key', 'league', 'week', 'phase', 'market_book'):
        out[key] = np.array([r[key] for r in usable])
    out['margin'] = np.array([int(r['margin']) for r in usable])
    out['y'] = np.array([ab.margin_index(m) for m in out['margin']])
    out['hda'] = np.array([r['hda'] for r in usable], dtype=float)
    out['ah'] = np.array([r['ah'] for r in usable], dtype=float)
    out['fallback'] = np.array([r['dist']['D_pow2'] is None for r in usable])
    for name in ('M', 'D', 'C', 'C6'):
        out[name] = np.array([r['dist'][name] if r['dist'][name] is not None else [np.nan] * len(ab.SUPPORT)
                              for r in usable], dtype=float)
    out['cagey'] = np.array([r['dist']['D_pow2'] if r['dist']['D_pow2'] is not None else r['dist']['D']
                             for r in usable], dtype=float)
    # Main-line AH price per side: the period bookmaker's real price with Pinnacle; in the Bet365 period a
    # synthetic Pinnacle-like price (Bet365 margin-free plus Pinnacle's average main-line AH margin, frozen in the
    # config for rule cagey-events-v1), as the master backtest and the cagey check price it.
    margin = eh.calibration_rules(cfg)['cagey-events-v1']['synthetic_ah_margin']['pinnacle']['margin']
    line, ph, pa = out['ah'].T
    q_home = (1 / ph) / (1 / ph + 1 / pa)
    synthetic = out['market_book'] != 'pinnacle'
    out['price_home'] = np.where(synthetic, 1 / (q_home * (1 + margin)), ph)
    out['price_away'] = np.where(synthetic, 1 / ((1 - q_home) * (1 + margin)), pa)
    out['line'] = line
    out['synthetic_ah_margin'] = margin
    return out


def subset(data: dict, mask: np.ndarray) -> dict:
    return {k: (v[mask] if isinstance(v, np.ndarray) and v.shape[:1] == mask.shape else v) for k, v in data.items()}


def fold_masks(data, fold) -> tuple:
    date = data['date']
    start = np.datetime64(pd.Timestamp('2022-08-01'))
    train = (date >= start) & (date < np.datetime64(pd.Timestamp(fold['train_end']))) \
        & np.isin(data['phase'], ('development', 'validation'))
    test = date >= np.datetime64(pd.Timestamp(fold['test_start']))
    if fold['test_end']:
        test &= date < np.datetime64(pd.Timestamp(fold['test_end']))
    return train, test


# ---------------------------------------------------------------------------
# Scores
# ---------------------------------------------------------------------------

def kind_map(line: float, side: str = 'home') -> np.ndarray:
    """(SUPPORT, 5) indicator: which settlement each margin gives `side` at `line`."""
    margins = ab.SUPPORT if side == 'home' else -ab.SUPPORT
    won, lost = ab.settle(margins, float(line))
    out = np.zeros((len(ab.SUPPORT), 5))
    for i, (w, lo) in enumerate(zip(won, lost)):
        out[i, ab.SETTLEMENT_INDEX[(float(w), float(lo))]] = 1.
    return out


def settlements(p, lines, side='home') -> np.ndarray:
    """(n, 5) settlement probabilities of `side` at each row's own line."""
    out = np.zeros((len(p), 5))
    for line in np.unique(lines):
        m = lines == line
        out[m] = p[m] @ kind_map(line, side)
    return out


def realised(margins, lines, side='home') -> np.ndarray:
    return np.array([ab.realised_settlement(int(m), side, float(l)) for m, l in zip(margins, lines)])


def log_loss_rows(probs, index) -> np.ndarray:
    return -np.log(np.clip(probs[np.arange(len(index)), index], 1e-15, None))


def brier_rows(probs, index) -> np.ndarray:
    onehot = np.zeros_like(probs)
    onehot[np.arange(len(index)), index] = 1.
    return ((probs - onehot) ** 2).sum(axis=1)


def binary_scores(p, y):
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p)), (p - y) ** 2


def scores(p, data) -> dict:
    """Per-fixture scores of one model's margin distributions: margin, main-line AH (5-way settlement), AH all
    lines (the harness's 17 lines, -2 to +2), 1X2, double chance (mean of 1X, X2, 12) and the draw."""
    y, margin = data['y'], data['margin']
    out = {'margin_log_loss': log_loss_rows(p, y), 'margin_brier': brier_rows(p, y)}
    s, r = settlements(p, data['line']), realised(margin, data['line'])
    out['main_ah_log_loss'], out['main_ah_brier'] = log_loss_rows(s, r), brier_rows(s, r)
    all_lines = []
    for line in AH_LINES:
        k = kind_map(line)
        all_lines.append(log_loss_rows(p @ k, k[y].argmax(axis=1)))
    out['ah_all_log_loss'] = np.mean(all_lines, axis=0)
    hda = ab.one_x_two(p)
    outcome = np.where(margin > 0, 0, np.where(margin == 0, 1, 2))
    out['1x2_log_loss'], out['1x2_brier'] = log_loss_rows(hda, outcome), brier_rows(hda, outcome)
    dc = ab.double_chance(p)
    dc_y = np.stack([outcome != 2, outcome != 0, outcome != 1], axis=1).astype(float)
    ll, br = binary_scores(dc, dc_y)
    out['dc_log_loss'], out['dc_brier'] = ll.mean(axis=1), br.mean(axis=1)
    out['draw_log_loss'], out['draw_brier'] = binary_scores(hda[:, 1], (outcome == 1).astype(float))
    return out


METRICS = ('margin_log_loss', 'margin_brier', 'main_ah_log_loss', 'main_ah_brier', 'ah_all_log_loss',
           '1x2_log_loss', '1x2_brier', 'dc_log_loss', 'dc_brier', 'draw_log_loss', 'draw_brier')


def week_ratio(num, den, weeks, samples=SAMPLES, seed=SEED):
    """sum(num) / sum(den) with a whole-week bootstrap 95% interval."""
    frame = pd.DataFrame({'num': num, 'den': den, 'week': weeks}).groupby('week')[['num', 'den']].sum()
    value = float(frame.num.sum() / frame.den.sum()) if frame.den.sum() else float('nan')
    interval = None
    if len(frame) >= 2 and frame.den.sum():
        draws = np.random.default_rng(seed).integers(0, len(frame), size=(samples, len(frame)))
        den = frame.den.to_numpy()[draws].sum(1)
        ratios = np.where(den > 0, frame.num.to_numpy()[draws].sum(1) / np.where(den > 0, den, 1), np.nan)
        interval = [float(v) for v in np.nanquantile(ratios, [.025, .975])]
    return value, interval


def paired(base, cand, weeks) -> dict:
    """Mean of base minus cand (positive: cand better) with the week-bootstrap 95% interval."""
    gain = np.asarray(base) - np.asarray(cand)
    mean, interval = week_ratio(gain, np.ones(len(gain)), weeks)
    return {'fixtures': int(len(gain)), 'weeks': int(len(np.unique(weeks))), 'mean': mean, 'interval_95': interval,
            'clear_above_zero': bool(interval and interval[0] > 0), 'clear_below_zero': bool(interval and interval[1] < 0)}


# ---------------------------------------------------------------------------
# Fits
# ---------------------------------------------------------------------------

def interval(values) -> list:
    values = np.asarray([v for v in values if np.isfinite(v)])
    return [float(v) for v in np.quantile(values, [.025, .975])] if len(values) else None


def pool_fit(cagey, research, margins, weeks, samples, seed=SEED, draw=False) -> dict:
    """The pool's weights and their whole-week bootstrap intervals."""
    point = ab.fit_pool(cagey, research, margins, draw=draw)
    keys = ('w1', 'w2', 'delta') if draw else ('w1', 'w2')
    boot = {k: [] for k in keys}
    failed = 0
    for weights in ab.week_weights(weeks, samples, seed):
        fit = ab.fit_pool(cagey, research, margins, weights=weights, draw=draw)
        if not fit['converged']:
            failed += 1
            continue
        for k in keys:
            boot[k].append(fit[k])
    out = {**point, 'weeks': int(len(np.unique(weeks))), 'bootstrap_samples': samples, 'bootstrap_failed': failed}
    for k in keys:
        out[k + '_interval_95'] = interval(boot[k])
    out['w2_clear_above_zero'] = bool(out['w2_interval_95'] and out['w2_interval_95'][0] > 0)
    out['w2_clear_below_zero'] = bool(out['w2_interval_95'] and out['w2_interval_95'][1] < 0)
    return out


def power_fit(p, margins, weeks, samples, seed=SEED) -> dict:
    """The cagey tier sharpened on its own (p^a; research weight held at zero), with a whole-week bootstrap
    interval for a."""
    point = ab.fit_power(p, margins)
    boot = [fit['a'] for fit in (ab.fit_power(p, margins, w) for w in ab.week_weights(weeks, samples, seed))
            if fit['converged']]
    return {**point, 'a_interval_95': interval(boot), 'bootstrap_samples': samples}


def cover_rows(data, p):
    """Home side at the main line: P(cover) with refunds excluded, and the realised cover (pushes dropped)."""
    s = settlements(p, data['line'])
    q = (s[:, 0] + s[:, 1]) / np.clip(1 - s[:, 2], 1e-12, None)
    r = realised(data['margin'], data['line'])
    keep = r != 2
    return q, (r <= 1).astype(float), keep


def logistic_fit(data, research_key, weeks, samples, seed=SEED) -> dict:
    """logit P(home covers the main line) = c0 + c1 logit(cagey) + c2 logit(research), pushes dropped."""
    q_c, y, keep = cover_rows(data, data['cagey'])
    q_r, _, _ = cover_rows(data, data[research_key])
    x = np.column_stack([np.ones(len(y)), ab.logit(q_c), ab.logit(q_r)])[keep]
    y, weeks = y[keep], np.asarray(weeks)[keep]
    beta, converged = ab.fit_logistic(x, y)
    boot = []
    for weights in ab.week_weights(weeks, samples, seed):
        b, ok = ab.fit_logistic(x, y, weights)
        if ok:
            boot.append(b)
    boot = np.array(boot)
    out = {'fixtures': int(len(y)), 'converged': bool(converged)}
    for i, name in enumerate(('intercept', 'cagey', 'research')):
        out[name] = float(beta[i])
        out[name + '_interval_95'] = interval(boot[:, i]) if len(boot) else None
    out['research_clear_above_zero'] = bool(out['research_interval_95'] and out['research_interval_95'][0] > 0)
    return out


# ---------------------------------------------------------------------------
# Calibration, returns and the draw
# ---------------------------------------------------------------------------

def calib_rows(data, p):
    hda = ab.one_x_two(p)
    outcome = np.where(data['margin'] > 0, 0, np.where(data['margin'] == 0, 1, 2))
    return [{'fixture_key': k, 'probs': [float(v) for v in h], 'outcome': int(o)}
            for k, h, o in zip(data['fixture_key'], hda, outcome)]


def calibration_section(data, preds, rules) -> dict:
    """1X2 calibration (v2 for every model; v3 for the blends with the cagey tier as baseline, and for the cagey tier
    with M as baseline), and binary calibration of the main-line cover and of each double chance event."""
    rows = {m: calib_rows(data, preds[m]) for m in MODELS}
    out = {}
    for m in MODELS:
        entry = {'v2': eh.calibration_check(rows[m], rules['v2'])}
        base = 'M' if m == 'cagey' else 'cagey' if m != 'M' else None
        if base:
            entry['v3_against_' + base] = eh.calibration_check(rows[m], rules['v3'], rows[base])
        entry['slope_draw'] = eh.calibration_slope([r['probs'][1] for r in rows[m]],
                                                   [r['outcome'] == 1 for r in rows[m]])
        q, y, keep = cover_rows(data, preds[m])
        entry['main_ah_cover'] = binary_check(q[keep], y[keep], rules['v2'])
        dc = ab.double_chance(preds[m])
        outcome = np.where(data['margin'] > 0, 0, np.where(data['margin'] == 0, 1, 2))
        entry['double_chance'] = {name: binary_check(dc[:, i], (outcome != j).astype(float), rules['v2'])
                                  for i, (name, j) in enumerate((('1X', 2), ('X2', 0), ('12', 1)))}
        out[m] = entry
    return out


def binary_check(p, y, rule, band_width=None) -> dict:
    """Slope and bands (at least the rule's minimum matches) of one binary event, failing as v2 fails a band."""
    rule = dict(rule, band_width=band_width or rule['band_width'])
    bands = eh.binary_bands(p, y, rule)
    bar = eh.band_z_threshold(rule['band_alpha'], len(bands)) if bands else None
    failing = [b for b in bands if abs(b['observed_minus_forecast']) > rule['band_max_deviation'] and b['z'] > bar]
    return {'events': int(len(p)), 'forecast': float(np.mean(p)) if len(p) else None,
            'observed': float(np.mean(y)) if len(y) else None, 'slope': eh.calibration_slope(p, y),
            'bands': bands, 'band_z_threshold': bar, 'failing_bands': failing, 'bands_pass': not failing}


def side_rows(data, p, side):
    """Expected and realised return of one side of every fixture's main line at the (real or synthetic) price."""
    line = data['line'] if side == 'home' else -data['line']
    price = data['price_home'] if side == 'home' else data['price_away']
    s = settlements(p, line, side)
    ev = (s[:, 0] + s[:, 1] / 2) * (price - 1) - s[:, 4] - s[:, 3] / 2
    r = realised(data['margin'], line, side)
    returns = np.choose(r, [price - 1, (price - 1) / 2, np.zeros(len(r)), -.5 * np.ones(len(r)), -np.ones(len(r))])
    other = data['price_away'] if side == 'home' else data['price_home']
    favourite = (line < 0) | ((line == 0) & (price < other))
    return ev, returns, favourite


def returns_section(data, preds, models=('cagey', 'cagey_sharp', 'blend', 'blend_draw'), cost=COST) -> dict:
    """Flat one-unit stakes on every main-line side whose edge after `cost` beats each threshold."""
    out = {}
    for m in models:
        by_side = [side_rows(data, preds[m], s) for s in ('home', 'away')]
        ev = np.concatenate([b[0] for b in by_side]) - cost
        ret = np.concatenate([b[1] for b in by_side]) - cost
        fav = np.concatenate([b[2] for b in by_side])
        weeks = np.concatenate([data['week'], data['week']])
        out[m] = {}
        for t in THRESHOLDS:
            entry = {}
            for group, mask in (('all', np.ones(len(ev), bool)), ('favourite', fav), ('underdog', ~fav)):
                chosen = (ev > t) & mask
                value, ci = week_ratio(ret[chosen], np.ones(chosen.sum()), weeks[chosen]) if chosen.any() else (None, None)
                entry[group] = {'bets': int(chosen.sum()), 'roi': value, 'interval_95': ci,
                                'mean_edge': float(ev[chosen].mean()) if chosen.any() else None}
            out[m][f'{t:.2f}'] = entry
    return out


def draw_section(data, preds, rule) -> dict:
    """Draw calibration by band (DRAW_BAND wide, 30+ matches) and draw log loss, overall, by main-line size and on
    balanced matches."""
    groups = {'all': np.ones(len(data['y']), bool)}
    size = np.abs(data['line'])
    for label, low, high in LINE_BUCKETS:
        groups['line ' + label] = (size >= low - 1e-9) & (size <= high + 1e-9)
    h, a = data['hda'][:, 0], data['hda'][:, 2]
    groups['balanced'] = (h >= BALANCED[0]) & (h <= BALANCED[1]) & (a >= BALANCED[0]) & (a <= BALANCED[1])
    drawn = (data['margin'] == 0).astype(float)
    out = {}
    for name, mask in groups.items():
        if not mask.any():
            continue
        entry = {'fixtures': int(mask.sum()), 'observed': float(drawn[mask].mean())}
        for m in MODELS:
            p = ab.one_x_two(preds[m])[:, 1]
            ll, _ = binary_scores(p[mask], drawn[mask])
            entry[m] = {'forecast': float(p[mask].mean()) if mask.any() else None,
                        'log_loss': float(ll.mean()) if mask.any() else None,
                        'calibration': binary_check(p[mask], drawn[mask], rule, DRAW_BAND)}
        if mask.any():
            base = binary_scores(ab.one_x_two(preds['cagey'])[:, 1][mask], drawn[mask])[0]
            entry['cagey_minus_blend_log_loss'] = paired(base, binary_scores(ab.one_x_two(preds['blend'])[:, 1][mask],
                                                                             drawn[mask])[0], data['week'][mask])
        out[name] = entry
    return out


def by_line_size(data, sc) -> dict:
    size = np.abs(data['line'])
    out = {}
    for label, low, high in LINE_BUCKETS:
        mask = (size >= low - 1e-9) & (size <= high + 1e-9)
        if not mask.any():
            continue
        entry = {'fixtures': int(mask.sum())}
        for metric in ('margin_log_loss', 'main_ah_log_loss', 'ah_all_log_loss', '1x2_log_loss'):
            entry[metric] = {m: float(sc[m][metric][mask].mean()) for m in MODELS}
            entry[metric]['cagey_minus_blend'] = paired(sc['cagey'][metric][mask], sc['blend'][metric][mask],
                                                        data['week'][mask])
        out[label] = entry
    return out


def returns_by_line_size(data, preds) -> dict:
    size = np.abs(data['line'])
    out = {}
    for label, low, high in LINE_BUCKETS:
        mask = (size >= low - 1e-9) & (size <= high + 1e-9)
        if mask.any():
            out[label] = returns_section(subset(data, mask), {m: preds[m][mask] for m in preds})
    return out


# ---------------------------------------------------------------------------
# The study
# ---------------------------------------------------------------------------

def held_out_section(data, preds) -> dict:
    sc = {m: scores(preds[m], data) for m in MODELS}
    out = {'fixtures': int(len(data['y'])), 'weeks': int(len(np.unique(data['week']))),
           'means': {metric: {m: float(sc[m][metric].mean()) for m in MODELS} for metric in METRICS},
           'differences': {}}
    for metric in METRICS:
        out['differences'][metric] = {
            'cagey_minus_blend': paired(sc['cagey'][metric], sc['blend'][metric], data['week']),
            'M_minus_blend': paired(sc['M'][metric], sc['blend'][metric], data['week']),
            'M_minus_cagey': paired(sc['M'][metric], sc['cagey'][metric], data['week']),
            'cagey_minus_cagey_sharp': paired(sc['cagey'][metric], sc['cagey_sharp'][metric], data['week']),
            'cagey_sharp_minus_blend': paired(sc['cagey_sharp'][metric], sc['blend'][metric], data['week']),
            'blend_minus_blend_draw': paired(sc['blend'][metric], sc['blend_draw'][metric], data['week'])}
    out['by_line_size'] = by_line_size(data, sc)
    return out


def study(rows, cfg, weight_samples=WEIGHT_SAMPLES, sensitivity_samples=SENSITIVITY_SAMPLES) -> dict:
    data = arrays(rows, cfg)
    rules = {'v2': cfg['calibration_tolerance'], 'v3': eh.calibration_rules(cfg)[V3]}
    if rules['v2']['name'] != V2:
        raise ValueError('calibration_tolerance is not rule v2')
    summary = {'version': VERSION, 'blend_version': ab.VERSION, 'support': [int(ab.SUPPORT[0]), int(ab.SUPPORT[-1])],
               'dataset': {'fixtures': int(len(data['y'])),
                           'dropped_no_research_or_market': data['dropped_no_research_or_market'],
                           'by_phase': {k: int(v) for k, v in zip(*np.unique(data['phase'], return_counts=True))},
                           'cagey_fallback_to_D': int(data['fallback'].sum()),
                           'first_date': str(pd.Timestamp(data['date'].min()).date()),
                           'last_date': str(pd.Timestamp(data['date'].max()).date())},
               'settings': {'cost_per_unit': COST, 'thresholds': THRESHOLDS, 'balanced_odds': BALANCED,
                            'draw_band_width': DRAW_BAND, 'synthetic_ah_margin': data['synthetic_ah_margin'],
                            'weight_bootstrap_samples': weight_samples, 'difference_bootstrap_samples': SAMPLES,
                            'seed': SEED},
               'folds': {}}
    pooled = {m: [] for m in MODELS}
    pooled_masks = np.zeros(len(data['y']), bool)
    for fold in FOLDS:
        train_mask, test_mask = fold_masks(data, fold)
        train, test = subset(data, train_mask), subset(data, test_mask)
        fit = pool_fit(train['cagey'], train['C6'], train['margin'], train['week'], weight_samples)
        fit_draw = pool_fit(train['cagey'], train['C6'], train['margin'], train['week'], weight_samples, draw=True)
        on_test = pool_fit(test['cagey'], test['C6'], test['margin'], test['week'], weight_samples)
        sharp = power_fit(train['cagey'], train['margin'], train['week'], weight_samples)
        sensitivity = {
            'D_with_C6': pool_fit(train['D'], train['C6'], train['margin'], train['week'], sensitivity_samples),
            'D_pow2_with_C': pool_fit(train['cagey'], train['C'], train['margin'], train['week'], sensitivity_samples),
            'M_with_C6': pool_fit(train['M'], train['C6'], train['margin'], train['week'], sensitivity_samples)}
        preds = {'M': test['M'], 'cagey': test['cagey'],
                 'cagey_sharp': ab.log_pool(test['cagey'], test['cagey'], sharp['a'], 0.),
                 'blend': ab.log_pool(test['cagey'], test['C6'], fit['w1'], fit['w2']),
                 'blend_draw': ab.log_pool(test['cagey'], test['C6'], fit_draw['w1'], fit_draw['w2'],
                                           fit_draw['delta'])}
        entry = {'train': {'fixtures': int(train_mask.sum()), 'start': '2022-08-01', 'end_exclusive': fold['train_end']},
                 'test': {'fixtures': int(test_mask.sum()), 'start': fold['test_start'],
                          'end_exclusive': fold['test_end'] or cfg['end_exclusive'],
                          'books': {k: int(v) for k, v in zip(*np.unique(test['market_book'], return_counts=True))}},
                 'pool_fit_on_train': fit, 'pool_with_draw_fit_on_train': fit_draw, 'pool_fit_on_test': on_test,
                 'sharpen_fit_on_train': sharp,
                 'pool_sensitivity_on_train': sensitivity,
                 'logistic_main_line_on_train': logistic_fit(train, 'C6', train['week'], weight_samples),
                 'logistic_main_line_on_test': logistic_fit(test, 'C6', test['week'], weight_samples),
                 'held_out': held_out_section(test, preds),
                 'calibration': calibration_section(test, preds, rules),
                 'returns': returns_section(test, preds),
                 'returns_no_cost': returns_section(test, preds, cost=0.),
                 'returns_by_line_size': returns_by_line_size(test, preds),
                 'draw': draw_section(test, preds, rules['v2'])}
        summary['folds'][fold['name']] = entry
        if fold['name'] in HELD_OUT:
            for m in MODELS:
                pooled[m].append(preds[m])
            pooled_masks |= test_mask
    # The Pinnacle-priced held-out folds pooled, each match forecast with its own fold's weights. The folds are
    # contiguous and in date order, so the stacked predictions line up with the rows under pooled_masks.
    test = subset(data, pooled_masks)
    preds = {m: np.concatenate(pooled[m]) for m in MODELS}
    summary['pooled_held_out'] = {'folds': list(HELD_OUT), 'held_out': held_out_section(test, preds),
                                  'calibration': calibration_section(test, preds, rules),
                                  'returns': returns_section(test, preds),
                                  'returns_no_cost': returns_section(test, preds, cost=0.),
                                  'returns_by_line_size': returns_by_line_size(test, preds),
                                  'draw': draw_section(test, preds, rules['v2'])}
    summary['line_pricing_example'] = line_pricing_example(data, summary)
    summary['verdict'] = verdict(summary)
    return summary


def line_pricing_example(data, summary) -> dict:
    """Step 3 shown on the last validation match: every AH line from -2.5 to +2.5 priced from the blend, with the edge
    against the quoted main line (the files quote only the main line)."""
    mask = data['phase'] == 'validation'
    if not mask.any():
        return {}
    i = np.flatnonzero(mask)[-1]
    fit = summary['folds']['validation']['pool_fit_on_train']
    p = ab.log_pool(data['cagey'][i], data['C6'][i], fit['w1'], fit['w2'])
    main = float(data['line'][i])
    quotes = {line: (None, None) for line in np.arange(-2.5, 2.75, .25)}
    quotes[main] = (float(data['ah'][i][1]), float(data['ah'][i][2]))
    return {'fixture_key': str(data['fixture_key'][i]), 'main_line_home': main,
            'rows': [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
                     for r in ab.price_lines(p, quotes)]}


def verdict(summary) -> dict:
    """The plain reading, mechanically: does the research weight clear zero, and does the blend beat the cagey tier
    on the held-out folds?"""
    folds = summary['folds']
    w2 = {name: {'w2': f['pool_fit_on_train']['w2'], 'interval_95': f['pool_fit_on_train']['w2_interval_95'],
                 'clear_above_zero': f['pool_fit_on_train']['w2_clear_above_zero'],
                 'clear_below_zero': f['pool_fit_on_train']['w2_clear_below_zero']} for name, f in folds.items()}
    held = summary['pooled_held_out']['held_out']['differences']
    gain = {metric: held[metric]['cagey_minus_blend'] for metric in
            ('margin_log_loss', 'main_ah_log_loss', 'ah_all_log_loss', '1x2_log_loss')}
    research_part = {metric: held[metric]['cagey_sharp_minus_blend'] for metric in gain}
    sharpening_part = {metric: held[metric]['cagey_minus_cagey_sharp'] for metric in gain}
    clear_weight = all(v['clear_above_zero'] for k, v in w2.items() if k in HELD_OUT)
    clear_gain = gain['ah_all_log_loss']['clear_above_zero'] and gain['margin_log_loss']['clear_above_zero']
    # The research view's own share: the blend against the cagey tier sharpened on its own, so a gain that comes
    # only from sharpening the market view (w1 above 1) is not credited to the research model.
    clear_research = research_part['ah_all_log_loss']['clear_above_zero'] \
        and research_part['margin_log_loss']['clear_above_zero']
    adds = bool(clear_weight and clear_gain and clear_research)
    pooled = summary['pooled_held_out']
    draw_cal = pooled['draw']['all']['blend']['calibration']
    cover = pooled['calibration']['blend']['main_ah_cover']
    draw = {'blend_draw_slope': draw_cal['slope'], 'blend_draw_bands_pass': draw_cal['bands_pass'],
            'blend_draw_miscalibrated': bool(not draw_cal['bands_pass'] or not .9 <= draw_cal['slope'] <= 1.1),
            'blend_main_ah_cover_slope': cover['slope'], 'blend_main_ah_cover_bands_pass': cover['bands_pass'],
            'blend_main_ah_fine': bool(cover['bands_pass'] and .9 <= cover['slope'] <= 1.1),
            'draw_term_gain': {metric: held[metric]['blend_minus_blend_draw']
                               for metric in ('margin_log_loss', 'draw_log_loss', '1x2_log_loss', 'ah_all_log_loss')}}
    draw['condition_met'] = bool(draw['blend_draw_miscalibrated'] and draw['blend_main_ah_fine'])
    return {'research_weight_by_fold': w2, 'held_out_cagey_minus_blend': gain,
            'held_out_cagey_minus_sharpened_cagey': sharpening_part,
            'held_out_sharpened_cagey_minus_blend': research_part, 'draw_check': draw,
            'research_weight_clear_above_zero_every_held_out_fold': clear_weight,
            'blend_clearly_better_than_cagey_held_out': bool(clear_gain),
            'blend_clearly_better_than_sharpened_cagey_held_out': bool(clear_research),
            'research_adds_information': adds}


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def f(value, digits=4, sign=False):
    if value is None or (isinstance(value, float) and not np.isfinite(value)):
        return 'n/a'
    return f'{value:+.{digits}f}' if sign else f'{value:.{digits}f}'


def ci(entry, digits=4, key='interval_95'):
    iv = entry.get(key) if entry else None
    return f'({f(iv[0], digits, True)} to {f(iv[1], digits, True)})' if iv else ''


def diff(entry, digits=5):
    if not entry:
        return 'n/a'
    mark = ' **clear**' if entry['clear_above_zero'] else ' **clearly worse**' if entry['clear_below_zero'] else ''
    return f"{f(entry['mean'], digits, True)} {ci(entry, digits)}{mark}"


def roi_ci(iv):
    return f'({100 * iv[0]:+.1f}% to {100 * iv[1]:+.1f}%)' if iv else ''


def pct(value):
    return 'n/a' if value is None else f'{100 * value:+.1f}%'


def table(header, rows) -> list:
    return ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)] + ['| ' + ' | '.join(map(str, r)) + ' |'
                                                                              for r in rows]


METRIC_LABELS = {'margin_log_loss': 'Goal margin log loss', 'margin_brier': 'Goal margin Brier',
                 'main_ah_log_loss': 'Main-line AH log loss', 'main_ah_brier': 'Main-line AH Brier',
                 'ah_all_log_loss': 'AH all lines log loss (release metric)', '1x2_log_loss': '1X2 log loss',
                 '1x2_brier': '1X2 Brier', 'dc_log_loss': 'Double chance log loss', 'dc_brier': 'Double chance Brier',
                 'draw_log_loss': 'Draw log loss', 'draw_brier': 'Draw Brier'}


def held_out_lines(section) -> list:
    lines = table(['Metric', *(MODEL_LABELS[m] for m in MODELS)],
                  [[METRIC_LABELS[k], *(f(section['means'][k][m], 5) for m in MODELS)] for k in METRICS])
    lines += ['', 'Differences (positive: the second model is better), 95% interval, whole weeks resampled:', '']
    lines += table(['Metric', 'Cagey minus blend', 'Of which: cagey minus sharpened cagey',
                    'Of which: sharpened cagey minus blend (research)', 'M minus blend', 'M minus cagey',
                    'Blend minus blend + draw'],
                   [[METRIC_LABELS[k], *(diff(section['differences'][k][c]) for c in
                                         ('cagey_minus_blend', 'cagey_minus_cagey_sharp', 'cagey_sharp_minus_blend',
                                          'M_minus_blend', 'M_minus_cagey', 'blend_minus_blend_draw'))]
                    for k in METRICS])
    return lines


def calibration_lines(cal) -> list:
    rows = []
    for m in MODELS:
        e = cal[m]
        v2 = e['v2']
        rel = next((v for k, v in e.items() if k.startswith('v3_against_')), None)
        rel_key = next((k for k in e if k.startswith('v3_against_')), None)
        worst = v2['worst_band']
        rows.append([MODEL_LABELS[m], f(v2['slopes'].get('home'), 3), f(v2['slopes'].get('away'), 3),
                     f(e['slope_draw'], 3), 'pass' if v2['passes'] else 'fail',
                     f"{'pass' if rel['passes'] else 'fail'} (vs {rel_key.split('_')[-1]})" if rel else 'n/a',
                     f"{v2['bands_checked']}, {len(v2['failing_bands'])} failing"
                     + (f"; widest {worst['outcome']} {worst['band_lower']:.1f}+ {pct(worst['observed_minus_forecast'])}"
                        f" (n {worst['n']}, z {worst['z']:.2f})" if worst else ''),
                     f"{f(e['main_ah_cover']['slope'], 3)}; bands {'pass' if e['main_ah_cover']['bands_pass'] else 'fail'}",
                     ' / '.join(f"{'pass' if e['double_chance'][k]['bands_pass'] else 'fail'} "
                                f"({len(e['double_chance'][k]['bands'])})" for k in ('1X', 'X2', '12'))])
    return table(['Model', '1X2 home slope', 'away slope', 'draw slope', 'Rule v2', 'Rule v3', '1X2 bands (30+)',
                  'Main-line cover: slope; bands', 'DC bands 1X / X2 / 12 (bands checked)'], rows) + [
        '', 'A double chance event is the complement of one 1X2 outcome (1X = not away), so its calibration slope '
            'equals that outcome\'s: 1X the away slope, X2 the home slope, 12 the draw slope. Its bands differ, and '
            'are checked separately (tenths, 30+ matches, failing as v2 fails a band).']


def returns_lines(ret, threshold_keys=None) -> list:
    rows = []
    for m, by_t in ret.items():
        for t, entry in by_t.items():
            if threshold_keys and t not in threshold_keys:
                continue
            rows.append([MODEL_LABELS[m], t, *(f"{entry[g]['bets']}: {pct(entry[g]['roi'])} "
                                               f"{roi_ci(entry[g]['interval_95'])}"
                                               if entry[g]['bets'] else '0' for g in ('all', 'favourite', 'underdog'))])
    return table(['Model choosing the bets', 'Edge threshold', 'All: bets, ROI (95%)', 'Favourite side',
                  'Underdog side'], rows)


def fold_table(summary) -> list:
    rows = []
    for name, fold in summary['folds'].items():
        fit, test_fit, draw = fold['pool_fit_on_train'], fold['pool_fit_on_test'], fold['pool_with_draw_fit_on_train']
        sharp = fold['sharpen_fit_on_train']
        rows.append([name, f"{fold['train']['fixtures']:,} / {fold['test']['fixtures']:,}",
                     f"{f(fit['w1'], 3)} {ci({'interval_95': fit['w1_interval_95']}, 3)}",
                     f"{f(fit['w2'], 3)} {ci({'interval_95': fit['w2_interval_95']}, 3)}",
                     'yes' if fit['w2_clear_above_zero'] else 'below zero' if fit['w2_clear_below_zero'] else 'no',
                     f"{f(test_fit['w2'], 3)} {ci({'interval_95': test_fit['w2_interval_95']}, 3)}",
                     f"{f(draw['delta'], 3)} {ci({'interval_95': draw['delta_interval_95']}, 3)}",
                     f"{f(sharp['a'], 3)} {ci({'interval_95': sharp['a_interval_95']}, 3)}"])
    return table(['Test fold', 'Train / test fixtures', 'w1 cagey (train fit)', 'w2 research (train fit)',
                  'w2 clear above zero', 'w2 fitted on the test fold itself', 'Draw term delta (train fit)',
                  'Cagey alone sharpened: a (train fit)'], rows)


def report(summary, dataset_sha) -> str:
    d = summary['dataset']
    pooled = summary['pooled_held_out']
    v = summary['verdict']
    out = ['# AH blend: cagey tier plus research model', '',
           f"Offline evaluation only ({summary['version']}, blend {summary['blend_version']}). The live master, the "
           'cagey tier, the value shortlist and every pick are unchanged. No holdout row was read: the training set comes '
           'from a locked harness pass, which skips every holdout match before its prices or result are read. The '
           'holdout has not been scored (Step 5 waits for the review of these folds).', '',
           '- Cagey tier: D_pow2, live for domestic leagues (D where D_pow2\'s power fit fails its check, as live '
           f"falls back; {d['cagey_fallback_to_D']} matches).",
           '- Research: C6, live research v5 for domestic leagues (the harness\'s walk-forward C6, no odds).',
           '- Pinnacle alone: M, the margin-free fit to the period bookmaker\'s 1X2, totals and main AH line '
           '(Pinnacle to 15 Jan 2026; Bet365 with the margin removed after, the existing convention).',
           '- Blend: p(margin) proportional to p_cagey^w1 x p_research^w2 on margins -10 to +10, renormalised; w1 '
           'and w2 by maximum likelihood of the realised margin on the training fold only.',
           '- Blend + draw term: the same with the margin-0 probability times exp(delta), all three fitted jointly '
           'on the training fold.', '',
           f"Dataset: {d['fixtures']:,} matches, {d['first_date']} to {d['last_date']} "
           f"({', '.join(f'{k} {n:,}' for k, n in d['by_phase'].items())}); "
           f"{d['dropped_no_research_or_market']} dropped (no C6 or market grid). sha256 `{dataset_sha}`.", '',
           'Folds are time-ordered (expanding window, nothing shuffled): train on every development or validation '
           'match before the test block, test on the block. **Caveat:** the cagey correction was fitted on matches to '
           '30 Jun 2025, so on the 2023/24 and 2024/25 test folds the cagey tier is in-sample and the blend is '
           'compared with a cagey tier that has seen those results; that biases the research weight towards zero '
           'there. Validation is the first fold where both inputs are out-of-sample. Retrospective is Bet365-priced '
           'and already scored elsewhere: diagnostic only, never release evidence.', '']
    out += ['## Verdict', '']
    out += verdict_lines(summary)
    out += ['', '## Research weight by fold (Step 2)', '',
            'Week-bootstrap 95% intervals (whole weeks of the training fold resampled, weights refitted '
            f"{summary['settings']['weight_bootstrap_samples']} times).", '']
    out += fold_table(summary)
    out += ['', 'Sensitivity (train fit, w2 with interval): other cagey and research inputs, and M as the market view.', '']
    rows = []
    for name, fold in summary['folds'].items():
        s = fold['pool_sensitivity_on_train']
        rows.append([name, *(f"{f(s[k]['w1'], 3)} / {f(s[k]['w2'], 3)} {ci({'interval_95': s[k]['w2_interval_95']}, 3)}"
                             for k in ('D_with_C6', 'D_pow2_with_C', 'M_with_C6'))])
    out += table(['Test fold', 'D with C6: w1 / w2', 'D_pow2 with C (v4): w1 / w2', 'M with C6: w1 / w2'], rows)
    out += ['', '### Logistic check at the main line', '',
            'logit P(home covers the main line) = c0 + c1 logit(cagey) + c2 logit(research); refunds dropped, '
            'half-wins count as covers and half-losses as not.', '']
    rows = []
    for name, fold in summary['folds'].items():
        for where in ('train', 'test'):
            lg = fold[f'logistic_main_line_on_{where}']
            rows.append([name, where, f"{lg['fixtures']:,}", f"{f(lg['cagey'], 3)} {ci({'interval_95': lg['cagey_interval_95']}, 3)}",
                         f"{f(lg['research'], 3)} {ci({'interval_95': lg['research_interval_95']}, 3)}",
                         'yes' if lg['research_clear_above_zero'] else 'no'])
    out += table(['Test fold', 'Fitted on', 'Fixtures', 'c1 cagey', 'c2 research', 'c2 clear above zero'], rows)
    out += ['', f"## Held-out folds pooled: {', '.join(pooled['folds'])} (Step 4)", '',
            f"{pooled['held_out']['fixtures']:,} matches, {pooled['held_out']['weeks']} weeks, Pinnacle prices; each "
            'match forecast with the weights of its own fold.', '']
    out += held_out_lines(pooled['held_out'])
    out += ['', '### Each fold', '', 'Cagey minus blend (positive: blend better).', '']
    rows = []
    for name, fold in summary['folds'].items():
        dd = fold['held_out']['differences']
        rows.append([name, f"{fold['test']['fixtures']:,}", *(diff(dd[k]['cagey_minus_blend']) for k in
                                                               ('margin_log_loss', 'main_ah_log_loss', 'ah_all_log_loss', '1x2_log_loss'))])
    out += table(['Test fold', 'Fixtures', 'Goal margin', 'Main-line AH', 'AH all lines', '1X2'], rows)
    out += ['', '### Calibration', '',
            'Rule v2: home and away 1X2 slopes in 0.90-1.10 and no Bonferroni-clear band more than 5 points off '
            '(tenths, 30+ matches). Rule v3: a slope outside 0.90-1.10 also passes when closer to 1 than the baseline\'s '
            '(the blends against the cagey tier, the cagey tier against M).', '']
    out += calibration_lines(pooled['calibration'])
    out += ['', '### Flat-stake returns at the main line', '',
            f"One unit on every main-line side (home and away) whose edge after a cost of {COST:.0%} of stake beats the "
            'threshold; the cost is also deducted from each return. Pinnacle prices; the favourite is the side giving '
            'goals (at line 0, the shorter price). Week-bootstrap 95% intervals.', '']
    out += returns_lines(pooled['returns'])
    out += ['', 'Without the cost (edge > threshold at the quoted price):', '']
    out += returns_lines(pooled['returns_no_cost'], ('0.00', '0.02'))
    out += ['', '### By main-line size', '', 'Log loss, cagey minus blend (positive: blend better).', '']
    rows = []
    for label, entry in pooled['held_out']['by_line_size'].items():
        rows.append([label, f"{entry['fixtures']:,}", *(diff(entry[k]['cagey_minus_blend']) for k in
                                                        ('margin_log_loss', 'main_ah_log_loss', 'ah_all_log_loss', '1x2_log_loss'))])
    out += table(['Main line (absolute)', 'Fixtures', 'Goal margin', 'Main-line AH', 'AH all lines', '1X2'], rows)
    out += ['', 'Returns by main-line size, edge threshold 0.02 after cost:', '']
    rows = []
    for label, ret in pooled['returns_by_line_size'].items():
        for m in ('cagey', 'cagey_sharp', 'blend'):
            e = ret[m]['0.02']
            rows.append([label, MODEL_LABELS[m], *(f"{e[g]['bets']}: {pct(e[g]['roi'])} {roi_ci(e[g]['interval_95'])}"
                                                   if e[g]['bets'] else '0' for g in ('all', 'favourite', 'underdog'))])
    out += table(['Main line', 'Model', 'All', 'Favourite', 'Underdog'], rows)
    out += ['', '## 1X2, double chance and the draw (Step 4b)', '',
            'All from the same margin distributions: home = margin > 0, draw = margin 0, away = margin < 0; '
            'double chance the sums of two. No separate model. Log loss and Brier are in the held-out table above; '
            'calibration slopes for 1X2 and double chance are in the calibration table.', '']
    out += draw_lines(pooled['draw'])
    out += ['', '## Retrospective (Bet365 margin removed, synthetic Pinnacle-like prices; diagnostic only)', '']
    retro = summary['folds'].get('retrospective')
    if retro:
        out += held_out_lines(retro['held_out'])
        out += ['', 'Calibration:', '']
        out += calibration_lines(retro['calibration'])
        out += ['', 'Returns (edge after cost):', '']
        out += returns_lines(retro['returns'], ('0.00', '0.02', '0.04'))
    ex = summary.get('line_pricing_example')
    if ex:
        out += ['', '## Pricing every line from the blend (Step 3)', '',
                f"Last validation match, `{ex['fixture_key']}`, validation-fold weights. The files quote only the main "
                f"line (home {ex['main_line_home']:+.2f}), so only that line has an edge; live, the feed quotes every "
                'line and `ah_blend.price_lines` prices each one the same way.', '']
        rows = [[r['side'], f"{r['line'] + 0.:+.2f}", *(f(r[k], 3) for k in ab.KINDS), f(r['fair_odds'], 3),
                 f(r.get('price'), 2) if 'price' in r else '', pct(r['edge']) if 'edge' in r else '']
                for r in ex['rows'] if abs(r['line']) <= 1.5]
        out += table(['Side', 'Line', 'Win', 'Half win', 'Refund', 'Half loss', 'Loss', 'Fair odds', 'Price', 'Edge'], rows)
    out += ['', '## Holdout (Step 5): not scored', '',
            'The frozen blend is scored once on the untouched holdout only after these folds are reviewed. That needs '
            'the blend registered as a harness candidate and a declaration (candidate, baseline D_pow2, primary metric, '
            'calibration rule) committed before the run; neither is in this PR.', '']
    return '\n'.join(out)


def draw_lines(draw) -> list:
    rows = []
    for name, e in draw.items():
        rows.append([name, f"{e['fixtures']:,}", pct(e['observed'])[1:] if e['observed'] is not None else 'n/a',
                     *(f"{100 * e[m]['forecast']:.1f}% / {f(e[m]['log_loss'], 4)}" for m in MODELS),
                     diff(e.get('cagey_minus_blend_log_loss'))])
    lines = table(['Group', 'Fixtures', 'Draws observed', *(f'{MODEL_LABELS[m]}: forecast / log loss' for m in MODELS),
                   'Draw log loss, cagey minus blend'], rows)
    lines += ['', f'Draw calibration by band ({DRAW_BAND:.0%} wide, 30+ matches), all held-out matches; failing = '
                  'more than 5 points off and Bonferroni-clear:', '']
    rows = []
    for m in MODELS:
        c = draw['all'][m]['calibration']
        bands = '; '.join(f"{b['band_lower']:.2f}: {100 * b['mean_forecast']:.1f}% vs {100 * b['observed_rate']:.1f}% "
                          f"(n {b['n']}, z {b['z']:.1f})" for b in c['bands'])
        rows.append([MODEL_LABELS[m], f(c['slope'], 3), 'pass' if c['bands_pass'] else 'fail', bands])
    lines += table(['Model', 'Draw slope', 'Bands', 'Band: forecast vs observed'], rows)
    return lines


def verdict_lines(summary) -> list:
    v = summary['verdict']
    w = v['research_weight_by_fold']
    g = v['held_out_cagey_minus_blend']
    lines = []
    weights = '; '.join(f"{k} {f(e['w2'], 3)} {ci(e, 3)}" for k, e in w.items())
    if v['research_weight_clear_above_zero_every_held_out_fold']:
        lines.append(f'- The research weight w2 is clearly above zero in every Pinnacle-priced fold ({weights}).')
    else:
        lines.append(f'- **The research weight w2 is not clearly above zero in every Pinnacle-priced fold** ({weights}).')
    lines.append(f"- Held-out folds pooled, cagey minus blend (positive: blend better): AH all lines "
                 f"{diff(g['ah_all_log_loss'])}; goal margin {diff(g['margin_log_loss'])}; main-line AH "
                 f"{diff(g['main_ah_log_loss'])}; 1X2 {diff(g['1x2_log_loss'])}.")
    s, r = v['held_out_cagey_minus_sharpened_cagey'], v['held_out_sharpened_cagey_minus_blend']
    lines.append(f"- Split of that difference: sharpening the cagey tier alone (p^a, no research) gives AH all lines "
                 f"{diff(s['ah_all_log_loss'])}, goal margin {diff(s['margin_log_loss'])}; the research view on top of "
                 f"the sharpened cagey tier gives AH all lines {diff(r['ah_all_log_loss'])}, goal margin "
                 f"{diff(r['margin_log_loss'])}.")
    d = v['draw_check']
    gain = d['draw_term_gain']
    lines.append(f"- Draw (Step 4b): the blend's draw slope is {f(d['blend_draw_slope'], 2)} and its draw bands "
                 f"{'pass' if d['blend_draw_bands_pass'] else 'fail'}; its main-line cover slope is "
                 f"{f(d['blend_main_ah_cover_slope'], 2)} with bands {'passing' if d['blend_main_ah_cover_bands_pass'] else 'failing'}. "
                 f"The condition for a draw term (draw miscalibrated while AH is fine) is "
                 f"{'met' if d['condition_met'] else 'not met'}. The draw term was fitted on the training folds anyway; "
                 f"held out, blend minus blend + draw (positive: the draw term helps): goal margin "
                 f"{diff(gain['margin_log_loss'])}, draw {diff(gain['draw_log_loss'])}, AH all lines "
                 f"{diff(gain['ah_all_log_loss'])}.")
    if v['research_adds_information']:
        lines.append('- **Reading: the research model adds information beyond the market view.**')
    else:
        lines.append('- **Reading: the research model does not add measurable information beyond the cagey tier.** '
                     'By the ground rules a mixed or small result keeps the current rule; no production change is '
                     'proposed.')
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'ah_blend')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--collect-only', action='store_true')
    parser.add_argument('--weight-samples', type=int, default=WEIGHT_SAMPLES)
    parser.add_argument('--sensitivity-samples', type=int, default=SENSITIVITY_SAMPLES)
    args = parser.parse_args(argv)
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    if not args.dataset.exists():
        save_dataset(build_dataset(args.cache, cfg, args.workers), args.dataset)
    if args.collect_only:
        print(f'dataset {args.dataset} sha256 {file_sha256(args.dataset)}')
        return 0
    sha = file_sha256(args.dataset)
    summary = study(load_dataset(args.dataset), cfg, args.weight_samples, args.sensitivity_samples)
    summary['dataset']['sha256'] = sha
    summary['commit'] = eh.git_commit()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=1, default=_json) + '\n', encoding='utf-8')
    (args.output / 'report.md').write_text(report(summary, sha), encoding='utf-8')
    print(f"wrote {args.output / 'report.md'}")
    return 0


def _json(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(type(value))


if __name__ == '__main__':
    raise SystemExit(main())
