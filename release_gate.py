"""The release gate's statistics and decisions, by version (docs/release-gate.md).

Versions live in evaluation_harness_config.json `release_gates`:

- release-gate-v1: the gate every decision before 14 Dec 2026 was judged under (a declaration's calibration rule and
  deciding criterion, evaluation_harness.holdout_verdict; the Championship's championship-ah-no-loss-v1). Kept by
  version id so past declarations, ledgers and verdicts stay readable and reproducible; no new declaration may use it.
- release-gate-v2 (Paul, 14 Dec 2026, from evaluation/gate_false_fail, PR #326): calibration judged pooled across the
  leagues in scope on the Asian handicap no-loss events (slope 0.90-1.10 or closer to 1 than the baseline's on the
  same events; a band fails only when more than 5 points off AND Bonferroni-clear); per-league calibration reported
  as warnings ("clearly outside" slope, statistically clear bands); log loss "no worse" (margin 0) for league
  inclusion and simplifications, and for an improvement a development + validation gain clear of zero first, then
  "no worse" on the holdout; the pick-level no-loss check (not overconfident: observed minus predicted on the picks
  not clearly below zero); pick return reported, never gating; every log-loss result with its power.
- release-gate-v2.1 (Paul, 15 Dec 2026): v2 with the slope rule fixed where the slope cannot be measured. A candidate
  slope whose 95% interval is wider than 0.5 is "not assessable" and does not decide (calibration then rests on the
  band rule; the report says so). A measurable slope passes inside 0.90-1.10, or closer to 1 than the baseline's only
  when the baseline's slope is measurable too and the candidate's is within 0.80-1.25. Declarations from 15 Dec 2026
  name it; a v2 declaration stays judged as v2.

The statistics here are PR #326's, moved unchanged (scripts/gate_false_fail.py imports them), and are vectorised over
repetitions: a real run is one repetition. Standard library, numpy and scipy only; no odds-reading module, no harness
import (the harness assembles the events and calls in).
"""
from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path
from statistics import NormalDist

import numpy as np

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'evaluation_harness_config.json'
V1, V2, V21 = 'release-gate-v1', 'release-gate-v2', 'release-gate-v2.1'
V2_FAMILY = (V2, V21)  # judged by holdout_verdict_v2; each by its own slope rule
CLAIMS = ('improvement', 'inclusion', 'simplification')
AH_LINES = tuple(i / 4 for i in range(-8, 9))  # research_backtest.AH_LINES: the primary metric's 17 lines
SUPPORT = np.arange(-40, 41)  # goal margins, home minus away: market_implied grids reach 2 x MAX_GOALS
BOOT_SAMPLES, BOOT_SEED = 2000, 136  # evaluation_harness.paired
Z95, Z80 = NormalDist().inv_cdf(0.975), NormalDist().inv_cdf(0.80)
# PR #326's thresholds (rule.md); release-gate-v2 states the same values in the config, checked by gate()
PR326 = {'slope_min': 0.9, 'slope_max': 1.1, 'band_min_matches': 30, 'band_max_deviation': 0.05, 'band_alpha': 0.05}
# release-gate-v2.1's slope fix (Paul, 15 Dec 2026), checked against the config by gate()
V21_SLOPE = {'slope_measurable_max_width': 0.5, 'relative_slope_min': 0.8, 'relative_slope_max': 1.25}


# ---------------------------------------------------------------------------
# Versions
# ---------------------------------------------------------------------------

def gates(cfg: dict | None = None) -> dict:
    cfg = cfg if cfg is not None else json.loads(CONFIG.read_text(encoding='utf-8'))
    block = cfg['release_gates']
    if block['current'] not in block['versions']:
        raise ValueError(f"release_gates.current {block['current']!r} is not a configured version")
    for name, gate in block['versions'].items():
        if gate['name'] != name:
            raise ValueError(f'Release gate {name!r} is misnamed in the config')
    return block


def gate(version: str, cfg: dict | None = None) -> dict:
    block = gates(cfg)
    if version not in block['versions']:
        raise ValueError(f"Unknown release gate {version!r}; configured: {', '.join(block['versions'])}")
    out = block['versions'][version]
    if version in V2_FAMILY:
        cal = out['calibration']
        if {k: cal[k] for k in PR326} != PR326:
            raise ValueError(f'{version} thresholds differ from PR #326 (evaluation/gate_false_fail/rule.md)')
        if version == V21 and {k: cal.get(k) for k in V21_SLOPE} != V21_SLOPE:
            raise ValueError("release-gate-v2.1's slope fix differs from Paul's decision of 15 Dec 2026")
    return out


def declared_gate(declaration: dict, cfg: dict | None = None) -> str:
    """The gate a declaration is judged under: the version in force on its `declared_at` date, the latest whose
    `applies_from` is on or before it (release-gate-v1 has none: every declaration before 14 Dec 2026, which names no
    `release_gate`). A declaration must name exactly that version: none named is release-gate-v1, so a later
    declaration without one is refused, and so is one naming a version not in force on its date."""
    block = gates(cfg)
    version = declaration.get('release_gate', V1)
    if version not in block['versions']:
        raise ValueError(f"Unknown release gate {version!r}; configured: {', '.join(block['versions'])}")
    declared = str(declaration.get('declared_at', ''))[:10]
    if declared:  # absent: the harness refuses it as a missing field; present, it must be a date
        try:
            date.fromisoformat(declared)
        except ValueError:
            raise ValueError(f'declared_at {declaration["declared_at"]!r} is not an ISO date') from None
    in_force = V1
    for name, entry in block['versions'].items():  # oldest first
        if entry.get('applies_from') and declared >= entry['applies_from']:
            in_force = name
    if version != in_force:
        if in_force == V1:
            raise ValueError(f'A declaration made before {block["versions"][V2]["applies_from"]} is a release-gate-v1 '
                             'declaration and is not re-judged')
        raise ValueError(f'Declarations made on {declared or "an unknown date"} are judged under {in_force}: name it as '
                         f'`release_gate` (earlier versions stay only to read past declarations)')
    return version


# ---------------------------------------------------------------------------
# Statistics (PR #326, unchanged)
# ---------------------------------------------------------------------------

def settle(margin, line):
    from ah_close_backtest import settle as s
    return s(margin, line)


def category_table(support=SUPPORT) -> np.ndarray:
    """(lines, margins) -> five-way settlement index (win, half win, push, half loss, loss) as score_fixture."""
    table = np.zeros((len(AH_LINES), len(support)), int)
    index = {(1., 0.): 0, (.5, 0.): 1, (0., 0.): 2, (0., .5): 3, (0., 1.): 4}
    for i, line in enumerate(AH_LINES):
        won, lost = settle(support, line)
        table[i] = [index[(float(w), float(l))] for w, l in zip(won, lost)]
    return table


def ah_all_log_loss(dists: np.ndarray, support=SUPPORT) -> np.ndarray:
    """(matches, margins) -> each match's AH-all log loss (mean over the 17 lines) at every possible margin."""
    table = category_table(support)
    onehot = np.eye(5)[table]                       # lines, margins, 5
    masses = np.einsum('lmk,nm->nlk', onehot, dists)  # matches, lines, 5
    picked = np.take_along_axis(masses, np.broadcast_to(table[None], (len(dists), *table.shape)), axis=2)
    return (-np.log(np.maximum(picked, 1e-15))).mean(axis=1)


def aligned(margins, probs, support=SUPPORT) -> np.ndarray:
    """A goal-margin distribution on `support`. Margins beyond it fold into the end bins: every no-loss event (lines
    up to +-3) and every log-loss line (+-2) settles them exactly as the end bin, so nothing scored changes."""
    out = np.zeros(len(support))
    index = np.clip(np.asarray(margins, int), support[0], support[-1]) - support[0]
    np.add.at(out, index, np.asarray(probs, float))
    return out / out.sum()


def week_counts(n_weeks: int) -> np.ndarray:
    """(weeks, samples) counts of each week in evaluation_harness.paired's resamples (same rng, seed, size)."""
    draws = np.random.default_rng(BOOT_SEED).integers(0, n_weeks, size=(BOOT_SAMPLES, n_weeks))
    counts = np.zeros((n_weeks, BOOT_SAMPLES))
    for s in range(BOOT_SAMPLES):
        counts[:, s] = np.bincount(draws[s], minlength=n_weeks)
    return counts


def week_means(values: np.ndarray, weights: np.ndarray, week_index: np.ndarray, n_weeks: int,
               counts: np.ndarray | None = None) -> np.ndarray:
    """(reps, samples): each row's weighted mean in every week resample."""
    values = np.atleast_2d(values)
    onehot = np.zeros((values.shape[1], n_weeks))
    onehot[np.arange(values.shape[1]), week_index] = 1
    sums = (values * weights) @ onehot
    totals = weights @ onehot
    counts = week_counts(n_weeks) if counts is None else counts
    return (sums @ counts) / (totals @ counts)


def week_interval(values: np.ndarray, weights: np.ndarray, week_index: np.ndarray, n_weeks: int,
                  counts: np.ndarray | None = None) -> np.ndarray:
    """Weighted mean's week-resampled 95% interval for each row of `values` (reps, items): (reps, 2)."""
    return np.quantile(week_means(values, weights, week_index, n_weeks, counts), [.025, .975], axis=1).T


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


class EventSet:
    """Fixed events (one row each): match index, side sign, line, line band, price, settlement weights by margin;
    forecasts fixed, so band membership and distinct-match counts are fixed and computed once. Unweighted events
    are the gate's no-loss events (y = side margin >= -floor(line)); weighted ones settle the quoted line (won stake
    fraction as y = 1, lost as y = 0), PR #326's view of a bookmaker quote."""

    def __init__(self, match, sign, line, price, p, n_matches, weeks, n_weeks, weighted=False, params=None):
        self.match, self.sign, self.line, self.price = map(np.asarray, (match, sign, line, price))
        self.p = np.asarray(p, float)
        self.params = {**PR326, **(params or {})}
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

    def subset(self, mask, p=None) -> 'EventSet':
        """The same events restricted to `mask` (e.g. one league), or the same events with other forecasts `p`."""
        mask = np.ones(len(self.p), bool) if mask is None else np.asarray(mask, bool)
        return EventSet(self.match[mask], self.sign[mask], self.line[mask], self.price[mask],
                        (self.p if p is None else np.asarray(p, float))[mask], self.n_matches, self.weeks,
                        self.n_weeks, self.weighted, self.params)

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
        g = self.params
        y, w = self.outcome(margins)
        slopes, se = logistic_batch(self.x, y, w if self.weighted else None, clusters=self.match)
        out = {'slope': slopes, 'slope_se': se}
        inside = (slopes >= g['slope_min']) & (slopes <= g['slope_max'])
        out['S0'] = inside
        low, high = slopes - Z95 * se, slopes + Z95 * se
        out['S1'] = ~((high < g['slope_min']) | (low > g['slope_max']))
        wsum = w @ self.g_onehot
        observed = (y * w) @ self.g_onehot / np.where(wsum > 0, wsum, 1)
        mean = (self.p[None] * w) @ self.g_onehot / np.where(wsum > 0, wsum, 1)
        gap = np.abs(observed - mean)
        n_eff = self.g_sides[None] * (wsum / np.maximum(self.g_onehot.sum(0)[None], 1))
        se_band = np.sqrt(np.clip(mean * (1 - mean), 1e-12, None) / np.maximum(n_eff, 1e-9))
        z = gap / se_band
        checked = self.g_matches >= g['band_min_matches']
        off = gap > g['band_max_deviation']
        bar = NormalDist().inv_cdf(1 - g['band_alpha'] / (2 * max(1, int(checked.sum()))))
        out['B0'] = ~(off & checked[None]).any(1)
        out['B1'] = ~(off & checked[None] & (z > Z95)).any(1)
        out['B2'] = ~(off & checked[None] & (z > bar)).any(1)
        out['B3'] = ~(off & (self.g_matches >= 100)[None]).any(1)
        out['bands_checked'] = int(checked.sum())
        out['band_failures'] = (off & checked[None]).sum(0)
        out['band_detail'] = {'observed': observed, 'mean': mean, 'z': z, 'checked': checked, 'bar': bar,
                              'clear': off & checked[None] & (z > bar)}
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
        out['pick_gap_interval'] = gap_ci
        out['roi'] = ret.mean(1)
        out['roi_interval'] = roi_ci
        out['picks'] = int(len(picks))
        return out


def log_loss_rules(diff: np.ndarray, weeks: np.ndarray, n_weeks: int, counts=None) -> dict:
    """diff (reps, matches): baseline minus candidate log loss. L0 better, L1 no worse (margin 0). With the power:
    the smallest true gain detectable at 80% power (one-sided 2.5%), (1.960 + 0.842) x the week-resampled SE."""
    diff = np.atleast_2d(diff)
    means = week_means(diff, np.ones_like(diff), weeks, n_weeks, counts)
    ci = np.quantile(means, [.025, .975], axis=1).T
    se = means.std(axis=1, ddof=1)
    return {'L0': ci[:, 0] > 0, 'L1': ~(ci[:, 1] < 0), 'mean_gain': diff.mean(1), 'interval': ci,
            'se': se, 'mde_80': (Z95 + Z80) * se}


def chunked(events: EventSet, margins: np.ndarray, counts, size: int = 50) -> dict:
    """EventSet.rules over blocks of repetitions (memory), merged."""
    parts = [events.rules(margins[i:i + size], counts) for i in range(0, len(margins), size)]
    out = {}
    for key in parts[0]:
        if key in ('bands_checked', 'picks'):
            out[key] = parts[0][key]
        elif key == 'band_failures':
            out[key] = sum(p[key] for p in parts)
        elif key == 'band_detail':
            out[key] = None
        else:
            out[key] = np.concatenate([p[key] for p in parts])
    return out


# ---------------------------------------------------------------------------
# release-gate-v2 decisions
# ---------------------------------------------------------------------------

def slope_passes(slope, baseline_slope, gate_v2: dict):
    """release-gate-v2: 0.90-1.10, or (slope_relative_to_baseline) closer to 1 than the baseline's on the same events.
    Per repetition."""
    cal = gate_v2['calibration']
    slope = np.asarray(slope, float)
    inside = (slope >= cal['slope_min']) & (slope <= cal['slope_max'])
    if not cal.get('slope_relative_to_baseline') or baseline_slope is None:
        return inside
    base = np.asarray(baseline_slope, float)
    closer = np.isfinite(slope) & np.isfinite(base) & (np.abs(slope - 1) < np.abs(base - 1))
    return inside | closer


def interval_width(se) -> np.ndarray:
    """A slope's 95% interval width, 2 x 1.960 x its clustered sandwich standard error (nan: unknown)."""
    return 2 * Z95 * np.asarray(se, float)


def slope_decision(slope, se, baseline_slope, baseline_se, gate: dict) -> dict:
    """The slope rule of a v2-family gate, per repetition: `passes` (True also when the slope does not decide) and
    `assessable`. release-gate-v2: slope_passes, always assessable. release-gate-v2.1: a slope whose 95% interval is
    wider than slope_measurable_max_width (or unknown) is not assessable and does not decide; a measurable one passes
    inside slope_min-slope_max, or closer to 1 than the baseline's when the baseline's slope is measurable too and the
    candidate's is within relative_slope_min-relative_slope_max."""
    cal = gate['calibration']
    slope = np.asarray(slope, float)
    if 'slope_measurable_max_width' not in cal:
        passes = slope_passes(slope, baseline_slope, gate)
        return {'passes': passes, 'assessable': np.ones_like(passes, bool)}
    limit = cal['slope_measurable_max_width']
    width = interval_width(se)
    assessable = np.isfinite(slope) & np.isfinite(width) & (width <= limit)
    inside = (slope >= cal['slope_min']) & (slope <= cal['slope_max'])
    base, base_width = np.asarray(baseline_slope, float), interval_width(baseline_se)
    relative = (np.isfinite(base) & np.isfinite(base_width) & (base_width <= limit)
                & (slope >= cal['relative_slope_min']) & (slope <= cal['relative_slope_max'])
                & (np.abs(slope - 1) < np.abs(base - 1)))
    return {'passes': ~assessable | inside | relative, 'assessable': assessable}


def v2_passes(cand: dict, base_slope, loss: dict | None, claim: str, gate_v2: dict, base_se=None) -> dict:
    """A v2-family gate per repetition from the candidate's pooled rules (EventSet.rules on the scope's events), the
    baseline's slope (and, for release-gate-v2.1, its standard error) on the same events, and the log-loss rules
    (log_loss_rules; None: not computed). `slope` is True also where the slope is not assessable (`slope_assessable`
    False: calibration then rests on the bands). For an improvement the holdout needs "no worse"; its development +
    validation gain is checked before the holdout is scored (improvement_evidence)."""
    if claim not in CLAIMS:
        raise ValueError(f'claim must be one of {", ".join(CLAIMS)}')
    if 'slope_measurable_max_width' in gate_v2['calibration'] and base_se is None:
        raise ValueError(f"{gate_v2['name']} needs the baseline slope's standard error")
    slope = slope_decision(cand['slope'], cand.get('slope_se'), base_slope, base_se, gate_v2)
    out = {'slope': slope['passes'], 'slope_assessable': slope['assessable'], 'bands': cand['B2'],
           'picks_not_overconfident': cand['P-NL']}
    out['calibration'] = out['slope'] & out['bands']
    gating = [out['calibration'], out['picks_not_overconfident']]
    if loss is not None:
        out['log_loss_no_worse'] = loss['L1']
        gating.append(out['log_loss_no_worse'])
    out['passes'] = np.all(gating, axis=0)
    return out


def league_warnings(events: EventSet, leagues: np.ndarray, margins: np.ndarray, counts=None) -> dict:
    """Per-league calibration, reported as warnings under release-gate-v2: the slope 'clearly outside' (S1 fails)
    and statistically clear bands (B2 fails, Bonferroni over the league's own bands). Per league, per repetition."""
    out = {}
    leagues = np.asarray(leagues)
    for league in sorted(set(leagues[events.match].tolist())):
        part = events.subset(leagues[events.match] == league)
        rules = part.rules(margins, counts)
        out[league] = {'slope': rules['slope'], 'slope_clearly_outside': ~rules['S1'],
                       'slope_interval_width': interval_width(rules['slope_se']),
                       'clear_bands': ~rules['B2'], 'events': int(len(part.p)),
                       'matches': int(len(set(part.match.tolist())))}
    return out


def improvement_evidence(loss: dict) -> bool:
    """An improvement claim's precondition: the development + validation gain clear of zero (L0, one repetition)."""
    return bool(np.asarray(loss['L0'])[0])


def one_report(events: EventSet, base_p, leagues, margin, ll_diff, weeks, n_weeks, claim, gate_v2) -> dict:
    """release-gate-v2 on one real period (one repetition): the decision and everything it reports. `leagues` and
    `margin` are per match of `events`; `ll_diff` (baseline minus candidate log loss per fixture both scored) with its
    own week index `weeks` of `n_weeks` (None: log loss not computed)."""
    margins = np.asarray(margin, int)[None]
    counts = week_counts(events.n_weeks)
    cand = events.rules(margins, counts)
    base = events.subset(None, base_p).rules(margins, counts)
    loss = log_loss_rules(np.asarray(ll_diff, float)[None], np.asarray(weeks), n_weeks) if ll_diff is not None else None
    decision = v2_passes(cand, base['slope'], loss, claim, gate_v2, base['slope_se'])
    warnings = league_warnings(events, leagues, margins, counts)
    assessable = bool(decision['slope_assessable'][0])
    width = float(interval_width(cand['slope_se'])[0])
    limit = gate_v2['calibration'].get('slope_measurable_max_width')
    detail = cand['band_detail']
    failing = [{'line_band': b, 'band_lower': t / 10, 'matches': int(m), 'mean_forecast': float(detail['mean'][0, g]),
                'observed_rate': float(detail['observed'][0, g]), 'z': float(detail['z'][0, g])}
               for g, ((b, t), m) in enumerate(zip(events.g_label, events.g_matches)) if detail['clear'][0, g]]
    return {
        'release_gate': gate_v2['name'], 'claim': claim, 'passes': bool(decision['passes'][0]),
        'notes': [] if assessable else [
            f'Slope not assessable (95% interval {width:.2f} wide, more than {limit}): it does not decide; calibration '
            'rests on the statistically clear band rule.'],
        'calibration': {'events': int(len(events.p)), 'matches': int(len(set(events.match.tolist()))),
                        'slope': float(cand['slope'][0]), 'baseline_slope': float(base['slope'][0]),
                        'slope_interval_width': width,
                        'baseline_slope_interval_width': float(interval_width(base['slope_se'])[0]),
                        'slope_status': ('not assessable' if not assessable else
                                         'passes' if bool(decision['slope'][0]) else 'fails'),
                        'slope_passes': bool(decision['slope'][0]), 'bands_checked': cand['bands_checked'],
                        'band_z_threshold': float(detail['bar']), 'failing_bands': failing,
                        'bands_pass': bool(decision['bands'][0]), 'passes': bool(decision['calibration'][0])},
        'league_warnings': {lg: {'slope': float(w['slope'][0]), 'events': w['events'], 'matches': w['matches'],
                                 'slope_interval_width': float(w['slope_interval_width'][0]),
                                 'slope_clearly_outside': bool(w['slope_clearly_outside'][0]),
                                 'clear_bands': bool(w['clear_bands'][0])} for lg, w in warnings.items()},
        'log_loss': None if loss is None else {
            'mean_gain': float(loss['mean_gain'][0]), 'interval_95': [float(v) for v in loss['interval'][0]],
            'clear_of_zero': bool(loss['L0'][0]), 'no_worse': bool(loss['L1'][0]),
            'non_inferiority_margin': gate_v2['log_loss']['non_inferiority_margin'],
            'power': {'smallest_detectable_gain_80': float(loss['mde_80'][0]), 'se': float(loss['se'][0]),
                      'fixtures': int(np.asarray(ll_diff).size)}},
        'picks': {'picks': cand['picks'], 'observed_minus_predicted': float(cand['pick_gap'][0]),
                  'interval_95': [float(v) for v in cand['pick_gap_interval'][0]],
                  'not_overconfident': bool(decision['picks_not_overconfident'][0])},
        'pick_return': {'roi': float(cand['roi'][0]), 'interval_95': [float(v) for v in cand['roi_interval'][0]],
                        'role': 'reported, never gating'},
    }
