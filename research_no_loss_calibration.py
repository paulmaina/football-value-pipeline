"""No-loss calibration step for the research model (docs/plan.md Phase 12 Part B). The live domestic model reads its
line families and its step (research_no_loss_live.py: `family`, `apply`, for C6S2 and A2); the fitting is offline.

`no-loss-calibration-v1` (evaluation/research_no_loss_model/domestic_rule.md, fixed before any figure): a bet's
no-loss probability under a research model, p = P(net settlement >= 0), is recalibrated per line family as
p' = sigmoid(a_f + b_f * logit p). The family is part of the bet's identity, never its price:

- ah_plus: Asian handicap lines above 0;
- ah_zero_minus: Asian handicap 0 and minus lines (AH -0.5 included);
- win: home win and away win;
- dc: double chance 1X and X2.

Fits are unpenalised logistic maximum likelihood, walk-forward: at each fold origin only events of fixtures that
kicked off before the origin and before the fit end count, and a family with fewer than MIN_EVENTS such events is the
identity (a = 0, b = 1). From the first origin on or after the fit end every family uses the fit on all events before
the fit end. Only the no-loss probability changes; the settlement distribution behind it does not.

`no-loss-calibration-level-v1` (Phase 12 step B7, evaluation/research_no_loss_model/level_rule.md, fixed before any
figure): the same step with the slope fixed at 1, p' = sigmoid(a_f + logit p), one intercept per family
(`level_only=True`); the same families, walk-forward, minimum and freeze.
"""
from __future__ import annotations

from typing import Dict, Iterable, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.optimize import minimize

VERSION = 'no-loss-calibration-v1'
LEVEL_VERSION = 'no-loss-calibration-level-v1'
FAMILIES = ('ah_plus', 'ah_zero_minus', 'win', 'dc')
MIN_EVENTS = 500
EPS = 1e-6
IDENTITY = (0.0, 1.0)


def family(market: str, line: Optional[float] = None) -> str:
    """The bet's line family, from its label (and AH line)."""
    label = str(market or '')
    if label in ('Home win', 'Away win'):
        return 'win'
    if label in ('Double Chance 1X', 'Double Chance X2'):
        return 'dc'
    if label.startswith('Asian Handicap '):
        value = float(line) if line is not None else float(label.rsplit(' ', 1)[-1])
        return 'ah_plus' if value > 0 else 'ah_zero_minus'
    raise ValueError(f'no no-loss calibration family for {label!r}')


def logit(p) -> np.ndarray:
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


def apply(p, params: Tuple[float, float]) -> np.ndarray:
    a, b = params
    return 1 / (1 + np.exp(-(a + b * logit(p))))


def fit(p, y) -> Tuple[float, float]:
    """Unpenalised logistic MLE of y on logit p (intercept, slope); deterministic BFGS from the identity."""
    x, y = logit(p), np.asarray(y, float)

    def loss(beta):
        eta = beta[0] + beta[1] * x
        return float(np.mean(np.logaddexp(0, eta) - y * eta))

    def grad(beta):
        r = 1 / (1 + np.exp(-(beta[0] + beta[1] * x))) - y
        return np.array([r.mean(), (r * x).mean()])

    result = minimize(loss, np.array(IDENTITY), jac=grad, method='BFGS', options={'gtol': 1e-10, 'maxiter': 1000})
    if not np.all(np.isfinite(result.x)):
        raise ValueError('no-loss calibration fit diverged')
    return float(result.x[0]), float(result.x[1])


def fit_level(p, y) -> Tuple[float, float]:
    """Unpenalised logistic MLE of the intercept alone, logit p an offset (slope fixed at 1); from a = 0."""
    return fit_intercept(p, y, 1.0), 1.0


def fit_intercept(p, y, b: float) -> float:
    """Unpenalised logistic MLE of the intercept with the slope fixed at `b` (offset b * logit p); from a = 0."""
    x, y = float(b) * logit(p), np.asarray(y, float)

    def loss(beta):
        eta = beta[0] + x
        return float(np.mean(np.logaddexp(0, eta) - y * eta))

    def grad(beta):
        return np.array([(1 / (1 + np.exp(-(beta[0] + x))) - y).mean()])

    result = minimize(loss, np.zeros(1), jac=grad, method='BFGS', options={'gtol': 1e-10, 'maxiter': 1000})
    if not np.all(np.isfinite(result.x)):
        raise ValueError('no-loss level fit diverged')
    return float(result.x[0])


def fit_families(events: pd.DataFrame, min_events: int = MIN_EVENTS, level_only: bool = False) -> Dict[str, dict]:
    """(a, b) per family from `events` (columns family, p, y); the identity below `min_events`. With `level_only`
    the slope is fixed at 1 and only a is fitted."""
    method = fit_level if level_only else fit
    out = {}
    for name in FAMILIES:
        part = events.loc[events.family.eq(name)]
        params = method(part.p, part.y) if len(part) >= min_events else IDENTITY
        out[name] = {'a': params[0], 'b': params[1], 'events': int(len(part)), 'identity': len(part) < min_events}
    return out


def walk_forward(events: pd.DataFrame, origins: Sequence[pd.Timestamp], fit_end: pd.Timestamp,
                 min_events: int = MIN_EVENTS, level_only: bool = False) -> Tuple[np.ndarray, list]:
    """Calibrated p for every event, and the fits per window.

    `events`: columns kickoff (Timestamp), family, p (the base model's no-loss probability) and y (1 when the bet
    did not lose). `origins`: the fold boundaries in order; an event is calibrated by the fit at the last origin at or
    before its kickoff. From the first origin on or after `fit_end`, the fit on every event before `fit_end`.
    `level_only`: the slope fixed at 1 (no-loss-calibration-level-v1)."""
    events = events.reset_index(drop=True)
    kickoff = pd.DatetimeIndex(events.kickoff)
    origins = sorted(pd.Timestamp(o) for o in origins)
    out = np.full(len(events), np.nan)
    fits, frozen = [], None
    for origin, stop in zip(origins, [*origins[1:], pd.Timestamp.max]):
        inside = np.flatnonzero((kickoff >= origin) & (kickoff < stop))
        if not len(inside):
            continue
        if origin >= fit_end:
            if frozen is None:
                frozen = fit_families(events.loc[kickoff < fit_end], min_events, level_only)
            params = frozen
        else:
            params = fit_families(events.loc[kickoff < origin], min_events, level_only)
        fits.append({'origin': origin.isoformat(), 'frozen': origin >= fit_end, 'families': params})
        for name in FAMILIES:
            rows = inside[events.family.to_numpy()[inside] == name]
            out[rows] = apply(events.p.to_numpy()[rows], (params[name]['a'], params[name]['b']))
    if np.isnan(out).any():
        raise ValueError('an event before the first origin cannot be calibrated')
    return out, fits


def log_loss(p, y) -> np.ndarray:
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    y = np.asarray(y, float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def families_of(markets: Iterable[str], lines: Iterable[Optional[float]]) -> list:
    return [family(m, l) for m, l in zip(markets, lines)]


# ---------------------------------------------------------------------------
# C6S (Phase 12 step B8, evaluation/research_no_loss_model/c6s_rule.md, fixed before any figure)
# ---------------------------------------------------------------------------

SHRUNK_VERSION = 'no-loss-calibration-shrunk-v1'
# C6S2 (Paul, 8 Dec 2026, a deliberate post-hoc fix after B8.2): the same step with the win family level-only, its own
# intercept and slope 1, no borrowed 1X/X2 slope (`win_level=True`).
SHRUNK_WIN_LEVEL_VERSION = 'no-loss-calibration-shrunk-win-level-v1'
SLOPE_BOUNDS = (0.85, 1.25)
GRID = tuple(round(0.05 * i, 2) for i in range(21))  # w and k: 0, 0.05, ..., 1
GROUPS = ('blend', 'c6_fallback')


def fitted_slopes(events: pd.DataFrame, min_events: int = MIN_EVENTS,
                  win_level: bool = False) -> Dict[str, Optional[float]]:
    """B1's fitted slope per family for one group (None where the family is the identity); the win family takes the
    dc slope (too small for its own), or none with `win_level` (C6S2: wins level-only, slope 1)."""
    out = {}
    for name in FAMILIES:
        part = events.loc[events.family.eq(name)]
        out[name] = fit(part.p, part.y)[1] if len(part) >= min_events else None
    out['win'] = None if win_level else out['dc']
    return out


def shrunk_slope(b_hat: Optional[float], k: float) -> float:
    """b = 1 + k (b_hat - 1), bounded to SLOPE_BOUNDS; 1 when there is no fitted slope."""
    if b_hat is None:
        return 1.0
    return float(np.clip(1 + k * (b_hat - 1), *SLOPE_BOUNDS))


def shrunk_families(events: pd.DataFrame, k: float, slopes: Optional[dict] = None,
                    min_events: int = MIN_EVENTS) -> Dict[str, dict]:
    """(a, b) per family for one group under shrinkage k: b shrunk and bounded, a refitted with b as an offset; the
    identity below `min_events` of the family's own events."""
    slopes = fitted_slopes(events, min_events) if slopes is None else slopes
    out = {}
    for name in FAMILIES:
        part = events.loc[events.family.eq(name)]
        if len(part) < min_events:
            out[name] = {'a': 0.0, 'b': 1.0, 'b_hat': slopes.get(name), 'events': int(len(part)), 'identity': True}
            continue
        b = shrunk_slope(slopes[name], k)
        out[name] = {'a': fit_intercept(part.p, part.y, b), 'b': b, 'b_hat': slopes[name], 'events': int(len(part)),
                     'identity': False}
    return out


def choose_w(p_by_w: Dict[float, np.ndarray], y: np.ndarray, mask: np.ndarray, min_events: int = MIN_EVENTS) -> float:
    """The w with the lowest mean raw no-loss log loss over the masked (fresh, earlier) events; ties to the smaller
    w; 0 below `min_events`."""
    if mask.sum() < min_events:
        return 0.0
    best, best_loss = 0.0, None
    for w in GRID:
        loss = float(log_loss(p_by_w[w][mask], y[mask]).mean())
        if best_loss is None or loss < best_loss:
            best, best_loss = w, loss
    return best


def _group_fits(frame: pd.DataFrame, train: np.ndarray, fresh: np.ndarray, min_events: int,
                win_level: bool = False) -> Dict[str, dict]:
    """Per group, the fitted slopes and the (a, b) per family for every k on the grid."""
    out = {}
    for group, rows in (('blend', fresh), ('c6_fallback', ~fresh)):
        part = frame.loc[train & rows]
        slopes = fitted_slopes(part, min_events, win_level)
        out[group] = {k: shrunk_families(part, k, slopes, min_events) for k in GRID}
    return out


def apply_c6s(p, families, fresh, params: Dict[str, Dict[str, dict]]) -> np.ndarray:
    """Calibrated p under one group-and-family parameter set ({group: {family: {'a', 'b'}}})."""
    p, families, fresh = np.asarray(p, float), np.asarray(families), np.asarray(fresh, bool)
    out = np.full(len(p), np.nan)
    for group, rows in (('blend', fresh), ('c6_fallback', ~fresh)):
        for name in FAMILIES:
            sel = rows & (families == name)
            if sel.any():
                out[sel] = apply(p[sel], (params[group][name]['a'], params[group][name]['b']))
    return out


def c6s_walk_forward(events: pd.DataFrame, p_by_w: Dict[float, np.ndarray], origins: Sequence[pd.Timestamp],
                     fit_end: pd.Timestamp, min_events: int = MIN_EVENTS,
                     win_level: bool = False) -> Tuple[np.ndarray, list, dict]:
    """C6S's calibrated no-loss p for every event, the choices per window and the freeze at `fit_end`.

    `events`: columns kickoff, family, y and fresh (both sides fresh: the blend; else the C6 fallback). `p_by_w`: for
    every w on GRID the base no-loss p of every event (a fallback event carries C6's p in every column). At each
    origin t, with cut = min(t, fit_end): w by choose_w on the fresh events before the cut; per group and family the
    fitted slope and, for every k, (a, b) on the group's events before the cut, computed at that w; k the value with the
    lowest mean log loss of the earlier windows' own walk-forward predictions (events before the cut), ties to the
    smaller k (so 0 before any fit). The freeze (w, k and the fits at `fit_end`) is returned whether or not a window
    reaches it, with k chosen over every window's predictions of events before `fit_end`."""
    events = events.reset_index(drop=True)
    kickoff = pd.DatetimeIndex(events.kickoff)
    y = events.y.to_numpy(float)
    fresh = events.fresh.to_numpy(bool)
    fit_end = pd.Timestamp(fit_end)
    origins = sorted(pd.Timestamp(o) for o in origins)
    if len(events) and (not origins or kickoff.min() < origins[0]):
        raise ValueError('an event before the first origin cannot be calibrated')
    window_of = np.full(len(events), -1)
    losses = np.full((len(GRID), len(events)), np.nan)
    out = np.full(len(events), np.nan)
    w_cache, fit_cache, records = {}, {}, []

    def state(cut):
        if cut not in w_cache:
            w_cache[cut] = choose_w(p_by_w, y, fresh & np.asarray(kickoff < cut), min_events)
        w = w_cache[cut]
        if cut not in fit_cache:
            frame = events.assign(p=p_by_w[w])
            fit_cache[cut] = _group_fits(frame, np.asarray(kickoff < cut), fresh, min_events, win_level)
        return w, fit_cache[cut]

    def choose_k(mask):
        if not mask.any():
            return 0.0
        totals = np.nanmean(losses[:, mask], axis=1)
        return GRID[int(np.argmin(totals))]  # argmin takes the first minimum: the smaller k

    for j, (origin, stop) in enumerate(zip(origins, [*origins[1:], pd.Timestamp.max])):
        inside = np.flatnonzero((kickoff >= origin) & (kickoff < stop))
        if not len(inside):
            continue
        cut = min(origin, fit_end)
        w, fits = state(cut)
        k = choose_k((window_of >= 0) & np.asarray(kickoff < cut))
        base = p_by_w[w][inside]
        fam, fr = events.family.to_numpy()[inside], fresh[inside]
        for i, kk in enumerate(GRID):
            pred = apply_c6s(base, fam, fr, fits_at(fits, kk))
            losses[i, inside] = log_loss(pred, y[inside])
            if kk == k:
                out[inside] = pred
        window_of[inside] = j
        records.append({'origin': origin.isoformat(), 'frozen': origin >= fit_end, 'w': w, 'k': k,
                        'groups': fits_at(fits, k)})
    if np.isnan(out).any():
        raise ValueError('an event before the first origin cannot be calibrated')
    w, fits = state(fit_end)
    k = choose_k((window_of >= 0) & np.asarray(kickoff < fit_end))
    frozen = {'fit_end': fit_end.isoformat(), 'w': w, 'k': k, 'groups': fits_at(fits, k)}
    return out, records, frozen


def fits_at(fits: Dict[str, dict], k: float) -> Dict[str, dict]:
    return {group: fits[group][k] for group in GROUPS}
