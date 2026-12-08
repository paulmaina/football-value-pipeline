"""No-loss calibration step for the research model (docs/plan.md Phase 12 Part B; offline, nothing live reads it).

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
    x, y = logit(p), np.asarray(y, float)

    def loss(beta):
        eta = beta[0] + x
        return float(np.mean(np.logaddexp(0, eta) - y * eta))

    def grad(beta):
        return np.array([(1 / (1 + np.exp(-(beta[0] + x))) - y).mean()])

    result = minimize(loss, np.zeros(1), jac=grad, method='BFGS', options={'gtol': 1e-10, 'maxiter': 1000})
    if not np.all(np.isfinite(result.x)):
        raise ValueError('no-loss level fit diverged')
    return float(result.x[0]), 1.0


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
