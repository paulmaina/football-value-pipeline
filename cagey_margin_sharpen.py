"""Sharpening the cagey tier's goal-margin distribution (docs/plan.md, Phase 3e): offline candidate only.

Nothing live reads this module. The switch in cagey_margin_sharpen_config.json is off, no live module imports it,
and the cagey tier, its correction, the master and every shortlist are unchanged. It is registered as harness cagey
candidate S1 (evaluation_harness.CAGEY_CANDIDATES), computed only when asked for, so a plain harness run is
byte-identical.

Every transform works on the final corrected cagey margin distribution: today's domestic cagey tier (D_pow2) after
the cagey correction and its 1X2 (draw) step, as the last step before pricing. Margins are home goals minus away
goals; every Asian handicap line, the 1X2 and double chance are then priced from the one transformed distribution
(ah_blend.ah_outcomes, one_x_two, double_chance), so line choice, tiers and edges can change, not just the level of
one market's probabilities.

  S1  draw-preserving mean-margin tilt (the candidate). P(margin = 0) is kept exactly. On the non-zero margins,
      q(m) proportional to p(m) * exp(theta * m), renormalised to the original non-zero mass, with theta chosen so
      that the expected margin over the non-zero part is s times its current value. One parameter s: s > 1 moves
      favourites further from the draw, s = 1 is today exactly.
  S2  draw-preserving tempering (secondary, reported only): q(m) proportional to p(m) ** a on the non-zero margins,
      draw mass kept.
  REF PR #248's sharpening (reference only, not a candidate): p(m) ** a over the whole margin distribution, draw
      included, renormalised (ah_blend.log_pool(p, p, a, 0)).

Each parameter is fitted by maximum likelihood of the observed goal margins on training matches only (all matches,
never picked bets: the picks depend on the parameter), bounded to BOUNDS. Parameter 1 returns a copy of the input,
so today's probabilities are reproduced byte for byte.
"""
from __future__ import annotations

import functools
import json
import math
from pathlib import Path
from typing import Dict, Mapping, Optional, Sequence

import numpy as np
from scipy.optimize import minimize_scalar

import ah_blend as ab

VERSION = 'cagey-margin-sharpen-v1'
CONFIG = Path(__file__).with_name('cagey_margin_sharpen_config.json')
FITS = Path(__file__).with_name('cagey_margin_sharpen_fits.json')
TRANSFORMS = ('S1', 'S2', 'REF')
LABELS = {'S1': 'S1 draw-preserving mean-margin tilt (candidate)',
          'S2': 'S2 draw-preserving tempering (secondary)',
          'REF': "REF PR #248's p^a on the whole margin distribution (reference)"}
BOUNDS = (0.8, 1.5)
THETA_LIMIT = 50.


def load_config(path: Optional[Path] = None) -> Dict[str, object]:
    return json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))


def enabled(config: Optional[Mapping] = None) -> bool:
    """The switch. Off: nothing applies the transform (and nothing live calls this module either way)."""
    config = load_config() if config is None else config
    return bool(config.get('enabled', False))


# ---------------------------------------------------------------------------
# Transforms
# ---------------------------------------------------------------------------

def _support(p: np.ndarray, margins) -> np.ndarray:
    margins = ab.SUPPORT if margins is None else np.asarray(margins)
    if margins.shape[-1] != p.shape[-1]:
        raise ValueError('margins and probabilities differ in length')
    if np.abs(margins - np.round(margins)).max() > 1e-9:
        raise ValueError('margins must be whole goals')
    return np.round(margins).astype(float)


def _check(p: np.ndarray) -> None:
    if not np.isfinite(p).all() or (p < -1e-15).any():
        raise ValueError('invalid margin distribution')


def mean_margin_nonzero(p, margins=None) -> np.ndarray:
    """Expected margin over the non-zero margins (conditional on no draw)."""
    p = np.asarray(p, dtype=float)
    m = _support(p, margins)
    nz = m != 0
    mass = p[..., nz].sum(axis=-1)
    total = (p[..., nz] * m[nz]).sum(axis=-1)
    return np.divide(total, mass, out=np.zeros_like(total, dtype=float), where=mass > 0)


def _solve_theta(weights: np.ndarray, m: np.ndarray, target: np.ndarray, iterations: int = 200) -> np.ndarray:
    """Per row, theta with sum(w * m * e^(theta m)) / sum(w * e^(theta m)) = target: Newton steps kept inside a
    shrinking bracket (the tilted mean increases with theta, its derivative is the tilted variance)."""
    n = weights.shape[0]
    theta, lo, hi = np.zeros(n), np.full(n, -THETA_LIMIT), np.full(n, THETA_LIMIT)
    for _ in range(iterations):
        z = theta[:, None] * m[None, :]
        z = z - z.max(axis=1, keepdims=True)
        w = weights * np.exp(z)
        w = w / w.sum(axis=1, keepdims=True)
        mean = (w * m).sum(axis=1)
        var = (w * m * m).sum(axis=1) - mean ** 2
        gap = mean - target
        if np.abs(gap).max() < 1e-13:
            break
        lo = np.where(gap < 0, theta, lo)
        hi = np.where(gap > 0, theta, hi)
        step = np.divide(gap, var, out=np.zeros_like(gap), where=var > 1e-300)
        trial = theta - step
        inside = (trial > lo) & (trial < hi) & (var > 1e-300)
        theta = np.where(inside, trial, (lo + hi) / 2)
    return theta


def tilt(p, s: float, margins=None) -> np.ndarray:
    """S1 on one margin distribution (1-D) or a stack of them (rows). P(margin = 0) is kept exactly; the non-zero
    margins are exponentially tilted, renormalised to their original mass, so that their mean is s times today's."""
    p = np.asarray(p, dtype=float)
    if float(s) == 1.:
        return p.copy()
    if not math.isfinite(float(s)) or float(s) <= 0:
        raise ValueError('s must be a positive number')
    _check(p)
    m = _support(p, margins)
    rows = np.atleast_2d(p)
    nz = m != 0
    out = rows.copy()
    mass = rows[:, nz].sum(axis=1)
    mean = mean_margin_nonzero(rows, m)
    weights = rows[:, nz]
    active = (mass > 0) & (mean != 0)
    if active.any():
        lowest, highest = m[nz].min(), m[nz].max()
        target = float(s) * mean[active]
        if ((target <= lowest) | (target >= highest)).any():
            raise ValueError('s puts the mean margin outside the support')
        theta = _solve_theta(weights[active] / mass[active, None], m[nz], target)
        z = theta[:, None] * m[nz][None, :]
        z = z - z.max(axis=1, keepdims=True)
        w = weights[active] * np.exp(z)
        out[np.ix_(active, nz)] = w / w.sum(axis=1, keepdims=True) * mass[active, None]
    return out.reshape(p.shape)


def temper_nonzero(p, a: float, margins=None) -> np.ndarray:
    """S2: q(m) proportional to p(m) ** a on the non-zero margins, renormalised to their mass; the draw kept."""
    p = np.asarray(p, dtype=float)
    if float(a) == 1.:
        return p.copy()
    if not math.isfinite(float(a)) or float(a) <= 0:
        raise ValueError('a must be a positive number')
    _check(p)
    m = _support(p, margins)
    rows = np.atleast_2d(p)
    nz = m != 0
    out = rows.copy()
    mass = rows[:, nz].sum(axis=1)
    part = rows[:, nz]
    logs = np.where(part > 0, np.log(np.where(part > 0, part, 1.)), -np.inf)
    z = a * logs
    z = z - np.max(np.where(np.isfinite(z), z, -np.inf), axis=1, keepdims=True)
    w = np.where(part > 0, np.exp(z), 0.)
    total = w.sum(axis=1, keepdims=True)
    scaled = np.divide(w, total, out=np.zeros_like(w), where=total > 0) * mass[:, None]
    out[:, nz] = scaled
    return out.reshape(p.shape)


def temper_all(p, a: float) -> np.ndarray:
    """REF: PR #248's p ** a over the whole margin distribution, renormalised (ah_blend.log_pool(p, p, a, 0))."""
    p = np.asarray(p, dtype=float)
    if float(a) == 1.:
        return p.copy()
    _check(p)
    return ab.log_pool(p, p, float(a), 0.)


def apply(name: str, p, parameter: float, margins=None) -> np.ndarray:
    if name == 'S1':
        return tilt(p, parameter, margins)
    if name == 'S2':
        return temper_nonzero(p, parameter, margins)
    if name == 'REF':
        if margins is not None:
            raise ValueError('REF works on ah_blend.SUPPORT only')
        return temper_all(p, parameter)
    raise ValueError(f'Unknown transform {name!r}')


def tilt_grid(matrix, s: float) -> np.ndarray:
    """S1 on a score grid (home goals by away goals): every cell of margin m is scaled by q(m) / p(m), so each
    margin keeps its shape across scores and the grid prices exactly the tilted margin distribution."""
    grid = np.asarray(matrix, dtype=float)
    if float(s) == 1.:
        return grid.copy()
    h, a = np.indices(grid.shape)
    diff = h - a
    margins = np.arange(diff.min(), diff.max() + 1)
    p = np.array([grid[diff == m].sum() for m in margins])
    q = tilt(p / p.sum(), s, margins) * p.sum()
    ratio = np.divide(q, p, out=np.zeros_like(q), where=p > 0)
    return grid * ratio[diff - margins[0]]


# ---------------------------------------------------------------------------
# Fitting
# ---------------------------------------------------------------------------

def log_loss(name: str, p: np.ndarray, margins: Sequence[int], parameter: float,
             weights: Optional[np.ndarray] = None) -> float:
    """Mean negative log-likelihood of the realised margins (ah_blend.SUPPORT rows) under the transform."""
    y = np.array([ab.margin_index(m) for m in margins])
    q = apply(name, p, parameter)
    values = -np.log(np.clip(q[np.arange(len(y)), y], ab.FLOOR, None))
    w = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    return float((w * values).sum() / w.sum())


def fit(name: str, p, margins: Sequence[int], bounds=BOUNDS, weights: Optional[np.ndarray] = None) -> Dict[str, object]:
    """The parameter by maximum likelihood of the realised margins on (training) matches, inside `bounds`."""
    p = np.atleast_2d(np.asarray(p, dtype=float))
    margins = list(margins)
    if len(p) != len(margins) or not len(margins):
        raise ValueError('one realised margin per distribution, at least one match')
    low, high = (float(b) for b in bounds)
    result = minimize_scalar(lambda x: log_loss(name, p, margins, x, weights), bounds=(low, high), method='bounded',
                             options={'xatol': 1e-6})
    value = float(result.x)
    today = log_loss(name, p, margins, 1., weights)
    return {'parameter': value, 'converged': bool(result.success), 'matches': len(margins),
            'at_bound': bool(min(value - low, high - value) < 1e-4),
            'log_loss_today': today, 'log_loss_fitted': float(result.fun),
            'in_sample_gain_x1000': (today - float(result.fun)) * 1000}


# ---------------------------------------------------------------------------
# Walk-forward fits (written by scripts/cagey_margin_sharpen_study.py)
# ---------------------------------------------------------------------------

def month_key(date) -> str:
    """The first day of `date`'s month, ISO: a month's fit uses only matches played before that day."""
    import pandas as pd
    date = pd.Timestamp(date)
    return f'{date.year:04d}-{date.month:02d}-01'


@functools.lru_cache(maxsize=4)
def _fits(path: str) -> Dict[str, object]:
    return json.loads(Path(path).read_text(encoding='utf-8'))


def parameter_for(name: str, date, path: Optional[Path] = None) -> Optional[float]:
    """The walk-forward parameter for a match on `date` (its month's fit), or None when no fit covers that month."""
    path = Path(path or FITS)
    if not path.exists():
        return None
    entry = (_fits(str(path)).get('fits', {}).get(name) or {}).get(month_key(date))
    return None if entry is None else float(entry['parameter'])
