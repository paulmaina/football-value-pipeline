"""Blended goal-margin model: the cagey tier (market view) and the research model in one logarithmic opinion pool.

Offline evaluation only (docs/plan.md, Phase 7). Nothing live reads this module: the live master, the cagey tier
and the value shortlist are unchanged, and the research model is never fed odds by it. The blend reads the
research model's finished margin distribution as one input beside the cagey tier's; the research model itself and
its inputs are untouched, so the odds-perturbation test is unaffected.

Everything works on the home goal margin (home goals minus away goals) on a fixed support, so every Asian
handicap line (whole, half and quarter, with refunds) and the 1X2 and double chance come from one distribution
and are priced consistently.

    p_blend(m) proportional to p_cagey(m) ** w1 * p_research(m) ** w2

w1 and w2 are fitted by maximum likelihood on the realised margins (log loss of the margin). The log-likelihood is
concave in (w1, w2) (an exponential family in the two log-probability features), so Newton's method converges.
An optional draw term multiplies the margin-0 probability by exp(delta) before renormalising.
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, Mapping, Optional, Sequence, Tuple

import numpy as np

from ah_close_backtest import effective_probability, expected_return, outcome_probabilities, settle

VERSION = 'ah-blend-log-pool-v1'
MAX_MARGIN = 10
SUPPORT = np.arange(-MAX_MARGIN, MAX_MARGIN + 1)
ZERO = MAX_MARGIN  # index of margin 0 on SUPPORT
FLOOR = 1e-12  # probability floor before logs: a margin a view rules out is never exactly impossible
KINDS = ('p_win', 'p_half_win', 'p_push', 'p_half_loss', 'p_loss')
SETTLEMENT_INDEX = {(1., 0.): 0, (.5, 0.): 1, (0., 0.): 2, (0., .5): 3, (0., 1.): 4}


# ---------------------------------------------------------------------------
# Margin distributions
# ---------------------------------------------------------------------------

def align(margins: Sequence[float], probs: Sequence[float]) -> np.ndarray:
    """A margin distribution on SUPPORT: margins beyond +/-MAX_MARGIN are added to the end cells, then the
    distribution is renormalised. Refuses negative, non-finite or empty mass and non-integer margins."""
    margins = np.asarray(margins, dtype=float)
    probs = np.asarray(probs, dtype=float)
    if margins.shape != probs.shape or not margins.size:
        raise ValueError('margins and probabilities must be non-empty and the same length')
    if not np.isfinite(probs).all() or (probs < -1e-12).any() or np.abs(margins - np.round(margins)).max() > 1e-9:
        raise ValueError('invalid margin distribution')
    out = np.zeros(len(SUPPORT))
    np.add.at(out, np.clip(np.round(margins).astype(int), -MAX_MARGIN, MAX_MARGIN) + MAX_MARGIN, np.clip(probs, 0, None))
    total = out.sum()
    if total <= 0:
        raise ValueError('margin distribution has no mass')
    return out / total


def margin_index(margin: int) -> int:
    """The SUPPORT index of a realised margin (beyond +/-MAX_MARGIN in the end cell, as align lumps it)."""
    return int(np.clip(int(margin), -MAX_MARGIN, MAX_MARGIN)) + MAX_MARGIN


def _logs(p: np.ndarray) -> np.ndarray:
    return np.log(np.clip(np.asarray(p, dtype=float), FLOOR, None))


def log_pool(cagey: np.ndarray, research: np.ndarray, w1: float, w2: float, delta: float = 0.) -> np.ndarray:
    """The blended margin distribution(s): p_cagey^w1 * p_research^w2 (times exp(delta) at margin 0), renormalised.
    Works on one distribution (1-D) or a stack of them (rows)."""
    z = w1 * _logs(cagey) + w2 * _logs(research)
    if delta:
        z = z.copy()
        z[..., ZERO] += delta
    z -= z.max(axis=-1, keepdims=True)
    p = np.exp(z)
    return p / p.sum(axis=-1, keepdims=True)


def with_draw(p: np.ndarray, delta: float) -> np.ndarray:
    """A margin distribution with its margin-0 probability multiplied by exp(delta), renormalised."""
    p = np.array(p, dtype=float, copy=True)
    p[..., ZERO] *= math.exp(delta)
    return p / p.sum(axis=-1, keepdims=True)


# ---------------------------------------------------------------------------
# Fitting
# ---------------------------------------------------------------------------

def _newton(features: np.ndarray, y: np.ndarray, weights: np.ndarray, start: np.ndarray,
            max_iter: int = 100, tol: float = 1e-10) -> Tuple[np.ndarray, bool]:
    """Maximum likelihood for p(m) proportional to exp(features[:, m, :] @ theta): rows are matches, features are
    (matches, SUPPORT, k). Concave log-likelihood; Newton steps with step halving."""
    theta = np.array(start, dtype=float)
    rows = np.arange(len(y))

    def loglik(t):
        z = features @ t
        z = z - z.max(axis=1, keepdims=True)
        return float((weights * (z[rows, y] - np.log(np.exp(z).sum(axis=1)))).sum())

    current = loglik(theta)
    for _ in range(max_iter):
        z = features @ theta
        z -= z.max(axis=1, keepdims=True)
        p = np.exp(z)
        p /= p.sum(axis=1, keepdims=True)
        mean = np.einsum('nm,nmk->nk', p, features)
        grad = (weights[:, None] * (features[rows, y] - mean)).sum(axis=0)
        second = np.einsum('nm,nmk,nmj->nkj', p, features, features) - np.einsum('nk,nj->nkj', mean, mean)
        hessian = -(weights[:, None, None] * second).sum(axis=0)
        try:
            step = -np.linalg.solve(hessian, grad)
        except np.linalg.LinAlgError:
            return theta, False
        scale = 1.
        while scale > 1e-6:
            trial = theta + scale * step
            value = loglik(trial)
            if value >= current - 1e-12:
                break
            scale /= 2
        else:
            return theta, False
        theta, previous, current = trial, current, value
        if np.abs(scale * step).max() < tol or abs(current - previous) < tol * max(1., abs(current)):
            return theta, True
    return theta, False


def pool_features(cagey: np.ndarray, research: np.ndarray, draw: bool = False) -> np.ndarray:
    """(matches, SUPPORT, k) features of the pool: log p_cagey, log p_research and, with `draw`, a margin-0
    indicator."""
    parts = [_logs(cagey), _logs(research)]
    if draw:
        indicator = np.zeros_like(parts[0])
        indicator[:, ZERO] = 1.
        parts.append(indicator)
    return np.stack(parts, axis=-1)


def fit_pool(cagey: np.ndarray, research: np.ndarray, margins: Sequence[int],
             weights: Optional[np.ndarray] = None, draw: bool = False) -> Dict[str, object]:
    """(w1, w2[, delta]) by maximum likelihood of the realised margins. `weights` are per-match counts (a week
    bootstrap passes how often each match's week was drawn)."""
    cagey, research = np.atleast_2d(cagey), np.atleast_2d(research)
    y = np.array([margin_index(m) for m in margins])
    weights = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    features = pool_features(cagey, research, draw)
    start = np.array([1., 0.] + ([0.] if draw else []))
    theta, converged = _newton(features, y, weights, start)
    out = {'w1': float(theta[0]), 'w2': float(theta[1]), 'converged': bool(converged), 'matches': int(len(y))}
    if draw:
        out['delta'] = float(theta[2])
    return out


def fit_power(p: np.ndarray, margins: Sequence[int], weights: Optional[np.ndarray] = None) -> Dict[str, object]:
    """One view sharpened (a > 1) or flattened (a < 1) on its own: p^a renormalised, a by maximum likelihood. The
    pool with the research weight held at zero, which separates what sharpening the cagey tier gives from what the
    research view adds."""
    p = np.atleast_2d(p)
    y = np.array([margin_index(m) for m in margins])
    weights = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    theta, converged = _newton(_logs(p)[..., None], y, weights, np.array([1.]))
    return {'a': float(theta[0]), 'converged': bool(converged), 'matches': int(len(y))}


def fit_draw_delta(p: np.ndarray, margins: Sequence[int], weights: Optional[np.ndarray] = None) -> Dict[str, object]:
    """One extra parameter on a fixed margin distribution: the margin-0 probability times exp(delta), fitted by
    maximum likelihood (the blend's weights stay as they were fitted)."""
    p = np.atleast_2d(p)
    y = np.array([margin_index(m) for m in margins])
    weights = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    delta = _fit_delta(p, y, weights)
    return {'delta': delta, 'converged': bool(np.isfinite(delta)), 'matches': int(len(y))}


def _fit_delta(p: np.ndarray, y: np.ndarray, weights: np.ndarray, max_iter: int = 100) -> float:
    """Newton on delta alone. With the rest of the distribution fixed, the likelihood of delta is that of the binary
    event margin = 0 with P = p0 e^delta / (1 - p0 + p0 e^delta)."""
    draw = (y == ZERO).astype(float)
    p0 = np.clip(p[:, ZERO], FLOOR, 1 - FLOOR)
    delta = 0.
    for _ in range(max_iter):
        q = p0 * math.exp(delta) / (1 - p0 + p0 * math.exp(delta))
        grad = float((weights * (draw - q)).sum())
        hess = -float((weights * q * (1 - q)).sum())
        if hess >= 0:
            return float('nan')
        step = -grad / hess
        delta += step
        if abs(step) < 1e-12:
            break
    return float(delta)


def week_weights(weeks: Sequence[str], samples: int, seed: int) -> Iterable[np.ndarray]:
    """Per-match weights of a whole-week bootstrap: each sample draws len(weeks) weeks with replacement, and a
    match's weight is how often its week was drawn."""
    weeks = np.asarray(weeks)
    labels, index = np.unique(weeks, return_inverse=True)
    rng = np.random.default_rng(seed)
    for _ in range(samples):
        counts = np.bincount(rng.integers(0, len(labels), len(labels)), minlength=len(labels))
        yield counts[index].astype(float)


def fit_logistic(x: np.ndarray, y: np.ndarray, weights: Optional[np.ndarray] = None,
                 max_iter: int = 100) -> Tuple[np.ndarray, bool]:
    """Weighted logistic regression by Newton's method; x includes its intercept column."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    weights = np.ones(len(y)) if weights is None else np.asarray(weights, dtype=float)
    beta = np.zeros(x.shape[1])
    for _ in range(max_iter):
        q = 1 / (1 + np.exp(-np.clip(x @ beta, -35, 35)))
        hessian = (x * (weights * q * (1 - q))[:, None]).T @ x
        try:
            step = np.linalg.solve(hessian, x.T @ (weights * (y - q)))
        except np.linalg.LinAlgError:
            return beta, False
        beta += step
        if np.abs(step).max() < 1e-10:
            return beta, True
    return beta, False


def logit(p) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=float), 1e-9, 1 - 1e-9)
    return np.log(p / (1 - p))


# ---------------------------------------------------------------------------
# Pricing
# ---------------------------------------------------------------------------

def side_probs(p: np.ndarray, side: str) -> Tuple[np.ndarray, np.ndarray]:
    """(margins from `side`'s point of view, probabilities)."""
    if side not in ('home', 'away'):
        raise ValueError('side must be home or away')
    return (SUPPORT if side == 'home' else -SUPPORT), np.asarray(p, dtype=float)


def ah_outcomes(p: np.ndarray, side: str, line: float) -> Dict[str, float]:
    """Win, half-win, refund, half-loss and loss probabilities of `side` at handicap `line` (any quarter line)."""
    if abs(line * 4 - round(line * 4)) > 1e-9:
        raise ValueError('AH lines are quarter goals')
    margins, probs = side_probs(p, side)
    return outcome_probabilities(margins, probs, float(line))


def fair_odds(outcomes: Mapping[str, float]) -> float:
    """Decimal odds with zero expected return: 1 / q, q = (win + half-win/2) / (win + half-win/2 + loss + half-loss/2)."""
    q = effective_probability(dict(outcomes))
    return 1 / q if q > 0 else math.inf


def edge(outcomes: Mapping[str, float], odds: float) -> float:
    """Expected profit per unit staked at decimal `odds` (half-wins and half-losses settle half the stake)."""
    return float(expected_return(dict(outcomes), float(odds)))


def price_lines(p: np.ndarray, quotes: Mapping[float, Tuple[Optional[float], Optional[float]]]) -> list:
    """Every quoted AH line priced from one margin distribution. `quotes` maps the home line to the (home, away)
    decimal prices (None where a side is not quoted; the away side gets -line). One row per side: settlement
    probabilities, fair odds and, where quoted, the edge against the quoted price."""
    rows = []
    for line, prices in sorted(quotes.items()):
        for side, side_line, price in (('home', float(line), prices[0]), ('away', -float(line), prices[1])):
            out = ah_outcomes(p, side, side_line)
            row = {'side': side, 'line': side_line, **out, 'fair_odds': fair_odds(out)}
            if price is not None:
                row['price'] = float(price)
                row['edge'] = edge(out, price)
            rows.append(row)
    return rows


def realised_settlement(margin: int, side: str, line: float) -> int:
    """Index into KINDS of the realised AH settlement."""
    won, lost = settle(margin if side == 'home' else -margin, float(line))
    return SETTLEMENT_INDEX[(float(won), float(lost))]


def realised_return(margin: int, side: str, line: float, odds: float) -> float:
    won, lost = settle(margin if side == 'home' else -margin, float(line))
    return float(won * (odds - 1) - lost)


def cover_probability(p: np.ndarray, side: str, line: float) -> float:
    """P(side's non-refunded stake wins), refunds excluded: (win + half-win) / (1 - refund). Half-wins count as
    wins and half-losses as losses (each settles the half of the stake that is not refunded)."""
    out = ah_outcomes(p, side, line)
    settled = 1 - out['p_push']
    return (out['p_win'] + out['p_half_win']) / settled if settled > 0 else float('nan')


def one_x_two(p: np.ndarray) -> np.ndarray:
    """(home, draw, away) from margin distribution(s): margin > 0, = 0, < 0."""
    p = np.asarray(p, dtype=float)
    return np.stack([p[..., SUPPORT > 0].sum(axis=-1), p[..., ZERO], p[..., SUPPORT < 0].sum(axis=-1)], axis=-1)


def double_chance(p: np.ndarray) -> np.ndarray:
    """(1X, X2, 12) from margin distribution(s)."""
    h, d, a = np.moveaxis(one_x_two(p), -1, 0)
    return np.stack([h + d, d + a, h + a], axis=-1)
