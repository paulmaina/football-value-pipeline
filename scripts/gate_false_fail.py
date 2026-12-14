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

CHAMPIONSHIP = 'Championship'
PERIODS = ('development', 'validation')
MODELS = ('D_pow2', 'D', 'M', 'C', 'C6')
SUPPORT = np.arange(-40, 41)  # goal margins, home minus away: market_implied grids reach 2 x MAX_GOALS
SEED = 20261214
REPS = 1000
BOOT_SAMPLES, BOOT_SEED = 2000, 136  # evaluation_harness.paired
Z95, Z80 = NormalDist().inv_cdf(0.975), NormalDist().inv_cdf(0.80)


# ---------------------------------------------------------------------------
# Build: one locked harness pass per league
# ---------------------------------------------------------------------------

def aligned(margins, probs) -> np.ndarray:
    out = np.zeros(len(SUPPORT))
    # Margins beyond +-40 (never seen; none expected) fold into the end bins: every event (lines up to +-3) and
    # the log-loss lines (+-2) settle them exactly as the end bin, so nothing scored changes.
    index = np.clip(np.asarray(margins, int), SUPPORT[0], SUPPORT[-1]) - SUPPORT[0]
    np.add.at(out, index, np.asarray(probs, float))
    return out / out.sum()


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

AH_LINES = tuple(i / 4 for i in range(-8, 9))  # research_backtest.AH_LINES: the primary metric's 17 lines
HOLDOUT_SIZES = {'first domestic holdout (~640)': 640, 'first forward holdout (401)': 401, 'minimum (300)': 300}
GATE = {'slope_min': 0.9, 'slope_max': 1.1, 'band_min_matches': 30, 'band_max_deviation': 0.05}
BAD_TEMPERS = {'too sharp (t 1.25)': 1.25, 'too flat (t 0.8)': 0.8}
TRUTHS = {'cagey-shaped (D_pow2)': ('D_pow2', 'D'), 'research-shaped (C6)': ('C6', 'C')}
RULES = ('S0', 'S1', 'B0', 'B1', 'B2', 'B3', 'L0', 'L1', 'P-NL', 'P-ROI')
COMPOSITES = {'G0 current (S0+B0+L0)': ('S0', 'B0', 'L0'), 'G1 (S0+B1+L0)': ('S0', 'B1', 'L0'),
              'G2 (S0+B2+L0)': ('S0', 'B2', 'L0'), 'G3 (S0+B3+L0)': ('S0', 'B3', 'L0'),
              'G4 (S1+B2+L1)': ('S1', 'B2', 'L1'), 'G5 (G4+P-NL)': ('S1', 'B2', 'L1', 'P-NL'),
              'G6 (G5+P-ROI)': ('S1', 'B2', 'L1', 'P-NL', 'P-ROI')}
CALIBRATION_ONLY = {'S0+B0 (current calibration)': ('S0', 'B0'), 'S0+B2': ('S0', 'B2'), 'S1+B2': ('S1', 'B2'),
                    'S1+B2+P-NL': ('S1', 'B2', 'P-NL')}


def settle(margin, line):
    from ah_close_backtest import settle as s
    return s(margin, line)


def category_table() -> np.ndarray:
    """(lines, margins) -> five-way settlement index (win, half win, push, half loss, loss) as score_fixture."""
    table = np.zeros((len(AH_LINES), len(SUPPORT)), int)
    index = {(1., 0.): 0, (.5, 0.): 1, (0., 0.): 2, (0., .5): 3, (0., 1.): 4}
    for i, line in enumerate(AH_LINES):
        won, lost = settle(SUPPORT, line)
        table[i] = [index[(float(w), float(l))] for w, l in zip(won, lost)]
    return table


def ah_all_log_loss(dists: np.ndarray) -> np.ndarray:
    """(matches, margins) -> each match's AH-all log loss (mean over the 17 lines) at every possible margin."""
    table = category_table()
    onehot = np.eye(5)[table]                       # lines, margins, 5
    masses = np.einsum('lmk,nm->nlk', onehot, dists)  # matches, lines, 5
    picked = np.take_along_axis(masses, np.broadcast_to(table[None], (len(dists), *table.shape)), axis=2)
    return (-np.log(np.maximum(picked, 1e-15))).mean(axis=1)


def week_counts(n_weeks: int) -> np.ndarray:
    """(weeks, samples) counts of each week in evaluation_harness.paired's resamples (same rng, seed, size)."""
    draws = np.random.default_rng(BOOT_SEED).integers(0, n_weeks, size=(BOOT_SAMPLES, n_weeks))
    counts = np.zeros((n_weeks, BOOT_SAMPLES))
    for s in range(BOOT_SAMPLES):
        counts[:, s] = np.bincount(draws[s], minlength=n_weeks)
    return counts


def week_interval(values: np.ndarray, weights: np.ndarray, week_index: np.ndarray, n_weeks: int,
                  counts: np.ndarray | None = None) -> np.ndarray:
    """Weighted mean's week-resampled 95% interval for each row of `values` (reps, items): (reps, 2)."""
    values = np.atleast_2d(values)
    onehot = np.zeros((values.shape[1], n_weeks))
    onehot[np.arange(values.shape[1]), week_index] = 1
    sums = (values * weights) @ onehot
    totals = weights @ onehot
    counts = week_counts(n_weeks) if counts is None else counts
    means = (sums @ counts) / (totals @ counts)
    return np.quantile(means, [.025, .975], axis=1).T


def logistic_batch(x: np.ndarray, y: np.ndarray, w: np.ndarray | None = None, clusters: np.ndarray | None = None):
    """Weighted logistic calibration fits logit P(y) = a + b x for each row of y (reps, events), Newton's method
    as evaluation_harness.calibration_slope. Returns slopes and, with clusters, the clustered sandwich SE of b."""
    y = np.atleast_2d(np.asarray(y, float))
    reps, n = y.shape
    w = np.ones(n) if w is None else np.asarray(w, float)
    coef = np.zeros((reps, 2))
    ok = np.ones(reps, bool)
    for _ in range(50):
        eta = coef[:, :1] + coef[:, 1:] * x[None]
        q = 1 / (1 + np.exp(-eta))
        v = w * q * (1 - q)
        h00, h01, h11 = v.sum(1), (v * x).sum(1), (v * x * x).sum(1)
        r = w * (y - q)
        g0, g1 = r.sum(1), (r * x).sum(1)
        det = h00 * h11 - h01 ** 2
        bad = ~(np.isfinite(det) & (np.abs(det) > 1e-12))
        ok &= ~bad
        det = np.where(bad, 1., det)
        step = np.column_stack([(h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det])
        step[~np.isfinite(step)] = 0
        coef += np.where(ok[:, None], step, 0)
        if np.abs(step[ok]).max(initial=0) < 1e-10:
            break
    slopes = np.where(ok, coef[:, 1], np.nan)
    if clusters is None:
        return slopes, None
    eta = coef[:, :1] + coef[:, 1:] * x[None]
    q = 1 / (1 + np.exp(-eta))
    v = w * q * (1 - q)
    h = np.stack([[v.sum(1), (v * x).sum(1)], [(v * x).sum(1), (v * x * x).sum(1)]])  # 2, 2, reps
    r = w * (y - q)
    from scipy import sparse
    k = clusters.max() + 1
    onehot = sparse.csr_matrix((np.ones(n), (np.arange(n), clusters)), shape=(n, k))
    g0, g1 = (onehot.T @ r.T).T, (onehot.T @ (r * x).T).T                             # reps, clusters
    meat = np.stack([[(g0 * g0).sum(1), (g0 * g1).sum(1)], [(g0 * g1).sum(1), (g1 * g1).sum(1)]])
    se = np.empty(reps)
    for i in range(reps):
        try:
            inv = np.linalg.inv(h[:, :, i])
            se[i] = math.sqrt(max((inv @ meat[:, :, i] @ inv)[1, 1], 0))
        except np.linalg.LinAlgError:
            se[i] = np.nan
    return slopes, se


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


# ---------------------------------------------------------------------------
# The gate's rules on fixed forecasts and many outcome draws
# ---------------------------------------------------------------------------

class EventSet:
    """Fixed events (one row each): match index, side sign, line, line band, price, settlement weights by margin;
    forecasts fixed, so band membership and distinct-match counts are fixed and computed once."""

    def __init__(self, match, sign, line, price, p, n_matches, weeks, n_weeks, weighted=False):
        self.match, self.sign, self.line, self.price = map(np.asarray, (match, sign, line, price))
        self.p = np.asarray(p, float)
        self.band = np.floor(np.round(self.line * 4) / 4).astype(int)
        self.weighted = weighted
        self.weeks, self.n_weeks, self.n_matches = weeks, n_weeks, n_matches
        self.x = logit(self.p)
        tenth = np.minimum(9, (self.p * 10).astype(int))
        keys = self.band * 10 + tenth
        self.groups = np.unique(keys, return_inverse=True)[1]
        self.n_groups = self.groups.max() + 1 if len(self.groups) else 0
        self.g_onehot = np.zeros((len(self.p), self.n_groups))
        self.g_onehot[np.arange(len(self.p)), self.groups] = 1
        self.g_matches = np.array([len(set(self.match[self.groups == g])) for g in range(self.n_groups)])
        self.g_sides = np.array([len(set(zip(self.match[self.groups == g], self.sign[self.groups == g])))
                                 for g in range(self.n_groups)])
        self.g_label = [(int(self.band[self.groups == g][0]), int(tenth[self.groups == g][0]))
                        for g in range(self.n_groups)]
        # picks: per match, highest forecast, then higher price
        order = np.lexsort((-self.price, -self.p, self.match))
        first = np.ones(len(order), bool)
        first[1:] = self.match[order][1:] != self.match[order][:-1]
        self.picks = order[first]

    def outcome(self, margins: np.ndarray):
        """margins (reps, matches) -> (y, weights) for every event: (reps, events) each."""
        side_margin = self.sign[None] * margins[:, self.match]
        if not self.weighted:
            y = (side_margin >= -self.band[None]).astype(float)
            return y, np.ones_like(y)
        won, lost = np.zeros_like(side_margin, float), np.zeros_like(side_margin, float)
        for line in np.unique(self.line):
            m = self.line == line
            won[:, m], lost[:, m] = settle(side_margin[:, m], line)
        weight = won + lost
        return np.where(weight > 0, won / np.where(weight > 0, weight, 1), 0.), weight

    def returns(self, margins: np.ndarray) -> np.ndarray:
        side_margin = self.sign[None] * margins[:, self.match]
        out = np.zeros_like(side_margin, float)
        for line in np.unique(self.line):
            m = self.line == line
            won, lost = settle(side_margin[:, m], line)
            out[:, m] = won * (self.price[m] - 1) - lost
        return out

    def rules(self, margins: np.ndarray, counts=None) -> dict:
        """Pass (True) / fail (False) per repetition for S0, S1, B0-B3, P-NL, P-ROI; plus slopes."""
        y, w = self.outcome(margins)
        slopes, se = logistic_batch(self.x, y, w if self.weighted else None, clusters=self.match)
        out = {'slope': slopes}
        inside = (slopes >= GATE['slope_min']) & (slopes <= GATE['slope_max'])
        out['S0'] = inside
        low, high = slopes - Z95 * se, slopes + Z95 * se
        out['S1'] = ~((high < GATE['slope_min']) | (low > GATE['slope_max']))
        wsum = w @ self.g_onehot
        observed = (y * w) @ self.g_onehot / np.where(wsum > 0, wsum, 1)
        mean = (self.p[None] * w) @ self.g_onehot / np.where(wsum > 0, wsum, 1)
        gap = np.abs(observed - mean)
        n_eff = self.g_sides[None] * (wsum / np.maximum(self.g_onehot.sum(0)[None], 1))
        se_band = np.sqrt(np.clip(mean * (1 - mean), 1e-12, None) / np.maximum(n_eff, 1e-9))
        z = gap / se_band
        checked = self.g_matches >= GATE['band_min_matches']
        off = gap > GATE['band_max_deviation']
        bar = NormalDist().inv_cdf(1 - 0.05 / (2 * max(1, int(checked.sum()))))
        out['B0'] = ~(off & checked[None]).any(1)
        out['B1'] = ~(off & checked[None] & (z > Z95)).any(1)
        out['B2'] = ~(off & checked[None] & (z > bar)).any(1)
        out['B3'] = ~(off & (self.g_matches >= 100)[None]).any(1)
        out['bands_checked'] = int(checked.sum())
        out['band_failures'] = (off & checked[None]).sum(0)
        picks = self.picks
        pw = w[:, picks]
        weeks = self.weeks[self.match[picks]]
        counts = week_counts(self.n_weeks) if counts is None else counts
        gap_ci = week_interval(y[:, picks] - self.p[picks][None], pw, weeks, self.n_weeks, counts)
        out['P-NL'] = ~(gap_ci[:, 1] < 0)
        ret = self.returns(margins)[:, picks]
        roi_ci = week_interval(ret, np.ones_like(ret), weeks, self.n_weeks, counts)
        out['P-ROI'] = ~(roi_ci[:, 1] < 0)
        out['pick_gap'] = ((y[:, picks] - self.p[picks][None]) * pw).sum(1) / pw.sum(1)
        out['roi'] = ret.mean(1)
        return out


def log_loss_rules(diff: np.ndarray, weeks: np.ndarray, n_weeks: int, counts=None) -> dict:
    """diff (reps, matches): baseline minus candidate log loss. L0 better, L1 no worse."""
    ci = week_interval(diff, np.ones_like(diff), weeks, n_weeks, counts)
    return {'L0': ci[:, 0] > 0, 'L1': ~(ci[:, 1] < 0), 'mean_gain': diff.mean(1), 'interval': ci}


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


def chunked(events: 'EventSet', margins: np.ndarray, counts, size: int = 50) -> dict:
    """EventSet.rules over blocks of repetitions (memory), merged."""
    parts = [events.rules(margins[i:i + size], counts) for i in range(0, len(margins), size)]
    out = {}
    for key in parts[0]:
        if key == 'bands_checked':
            out[key] = parts[0][key]
        elif key == 'band_failures':
            out[key] = sum(p[key] for p in parts)
        else:
            out[key] = np.concatenate([p[key] for p in parts])
    return out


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
        out[label] = entry
    return out


# ---------------------------------------------------------------------------
# 2. Pinnacle's margin-free AH probabilities, quoted lines only
# ---------------------------------------------------------------------------

def effective(dist: np.ndarray, line: float) -> float:
    won, lost = settle(SUPPORT, line)
    w, l = (dist * won).sum(), (dist * lost).sum()
    return float(w / (w + l)) if w + l > 0 else 0.5


def pinnacle(rows, leagues, period, half_only=False) -> dict | None:
    part, weeks, n_weeks = frame_for(rows, leagues, period)
    part_idx = [i for i, r in enumerate(part) if r['book'] == 'pinnacle']
    if not part_idx:
        return None
    match, sign, line, price, p = [], [], [], [], []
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
        won, lost = settle(np.array([r['margin']]), home_line)
        for name, prob in (('Pinnacle', p_home), ('C6', effective(r['dists']['C6'], home_line)),
                           ('M', effective(r['dists']['M'], home_line))):
            prob = min(max(prob, 1e-12), 1 - 1e-12)
            ll[name].append(float(-(won[0] * math.log(prob) + lost[0] * math.log(1 - prob))))
    if not match:
        return None
    events = EventSet(match, sign, line, price, p, len(part), weeks, n_weeks, weighted=True)
    margins = np.array([[r['margin'] for r in part]])
    result = events.rules(margins)
    used = sorted({i for i in part_idx if not half_only or round(part[i]['main_ah'][0] * 4) % 4 == 2})
    w_idx = weeks[used]
    lls = {k: np.array(v) for k, v in ll.items()}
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
    for i, (scope, leagues) in enumerate(scopes.items()):
        print('simulating', scope, flush=True)
        results['simulation'][scope] = simulate(rows, leagues, reps, SEED + i)
    for scope, leagues in scopes.items():
        results['pinnacle'][scope] = {}
        for period in PERIODS:
            results['pinnacle'][scope][period] = pinnacle(rows, leagues, period)
            results['pinnacle'][scope][f'{period}, half lines only'] = pinnacle(rows, leagues, period, True)
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps(results, indent=2, sort_keys=True, default=float) + '\n',
                                         encoding='utf-8', newline='\n')
    (output / 'report.md').write_text(render(results), encoding='utf-8', newline='\n')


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
        results = json.loads((args.output / 'results.json').read_text(encoding='utf-8'))
        (args.output / 'report.md').write_text(render(results), encoding='utf-8', newline='\n')
    else:
        report_main(args.build, args.output, args.reps)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
