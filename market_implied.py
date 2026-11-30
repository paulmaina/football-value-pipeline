"""Market-implied fair score distribution fitted to Pinnacle's margin-free prices.

Per fixture, fit home and away goal rates and a Dixon-Coles rho so the score
matrix jointly reproduces Pinnacle's margin-free 1X2, O/U 2.5 and (fit B) the
main Asian handicap line. Any AH line, whole, half or quarter, is then priced
exactly from the matrix. The production Dixon-Coles model is not involved.

Where the 2.5 pair is unavailable, a caller may give another totals line L
instead (targets 'over_line' and 'totals_line'; price_edge_shortlist.market_fit
does so only behind its totals-line fallback switch). P(over L) is then the
fair two-way share on the total-goals distribution, settled exactly as
win_share settles an AH line on the margin distribution: whole lines refund on
a push, quarter lines split the stake, and refunds are excluded. The 2.5 path
is unchanged.

The fit fails closed: it is unusable when any input is missing or stale, or
when any residual exceeds MAX_RESIDUAL. Unusable fits never price anything.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import poisson

from ah_close_backtest import devig_proportional, devig_shin, effective_probability, outcome_probabilities, settle

VERSION = 'market-implied-dc-v1'
MAX_GOALS = 20
MAX_RESIDUAL = 0.03  # 3pp on any input.
LAMBDA_BOUNDS = (0.05, 6.0)
RHO_BOUNDS = (-0.3, 0.3)
INPUTS_A = ('home', 'draw', 'away', 'over_2_5')
INPUTS_B = (*INPUTS_A, 'ah_main')
# The same fits on another totals line (fallback when no 2.5 pair is available; see totals_inputs).
INPUTS_A_LINE = ('home', 'draw', 'away', 'over_line')
INPUTS_B_LINE = (*INPUTS_A_LINE, 'ah_main')
# Margin removal. 'proportional' is what every live grid uses; 'power' and 'shin' exist for offline
# candidates only (docs/plan.md, Phase 3b) and are reached only when a caller names them.
DEVIG_PROPORTIONAL, DEVIG_POWER, DEVIG_SHIN = 'proportional', 'power', 'shin'
DEVIG_METHODS = (DEVIG_PROPORTIONAL, DEVIG_POWER, DEVIG_SHIN)


def check_devig_method(method: str) -> str:
    if method not in DEVIG_METHODS:
        raise ValueError(f'Unknown margin-removal method {method!r}; expected one of {DEVIG_METHODS}')
    return method


def devig_power(odds: Sequence[float]) -> Tuple[float, ...]:
    """Power method for any number of outcomes: fair_i = q_i ** k with sum(q_i ** k) = 1, q_i = 1 / odds_i.

    The same bisection as `devig(odds, 'power')` in football_value_pipeline_v2_standalone.py (the harness's
    QPOW quote reference), so the two agree exactly; a test pins that."""
    q = np.array([1.0 / float(o) for o in odds], dtype=float)
    lo, hi = 0.01, 10.0
    if not (float(np.power(q, lo).sum()) >= 1.0 >= float(np.power(q, hi).sum())):
        return tuple(float(x) for x in q / q.sum())
    for _ in range(80):
        k = (lo + hi) / 2.0
        if float(np.power(q, k).sum()) > 1.0:
            lo = k
        else:
            hi = k
    fair = np.power(q, (lo + hi) / 2.0)
    fair /= fair.sum()
    return tuple(float(x) for x in fair)


def devig_shin_n(odds: Sequence[float]) -> Tuple[float, ...]:
    """Shin (1993) for any number of outcomes: fair_i = (sqrt(z^2 + 4 (1 - z) q_i^2 / B) - z) / (2 (1 - z)),
    B = sum(q), with the insider share z solved so the fair probabilities sum to 1. Proportional when the
    book has no margin. With two outcomes it is ah_close_backtest.devig_shin, step for step."""
    q = np.array([1 / float(o) for o in odds])
    book = q.sum()
    if book <= 1:
        return tuple(float(x) for x in q / book)

    def fair(z):
        return (np.sqrt(z * z + 4 * (1 - z) * q * q / book) - z) / (2 * (1 - z))

    low, high = 0.0, 0.5
    for _ in range(100):
        mid = (low + high) / 2
        if fair(mid).sum() > 1:
            low = mid
        else:
            high = mid
    p = fair((low + high) / 2)
    p = p / p.sum()
    return tuple(float(x) for x in p)


def devig_three_way(home: float, draw: float, away: float,
                    method: str = DEVIG_PROPORTIONAL) -> Tuple[float, float, float]:
    """Margin removal for a 1X2 triple: proportional (the default, and every live grid), power or Shin."""
    if method == DEVIG_PROPORTIONAL:
        q = np.array([1 / home, 1 / draw, 1 / away])
        fair = q / q.sum()
        return float(fair[0]), float(fair[1]), float(fair[2])
    check_devig_method(method)
    fair = devig_power((home, draw, away)) if method == DEVIG_POWER else devig_shin_n((home, draw, away))
    return fair[0], fair[1], fair[2]


def devig_two_way(first: float, second: float, method: str = DEVIG_PROPORTIONAL) -> Tuple[float, float]:
    """Margin removal for a two-way pair (totals, an AH line): proportional by default, power or Shin."""
    if method == DEVIG_PROPORTIONAL:
        return devig_proportional(first, second)
    check_devig_method(method)
    if method == DEVIG_SHIN:
        return devig_shin(first, second)
    fair = devig_power((first, second))
    return fair[0], fair[1]


def dixon_coles_matrix(lam_home: float, lam_away: float, rho: float, max_goals: int = MAX_GOALS) -> np.ndarray:
    """Normalised Dixon-Coles score grid; raises when a low-score factor is not positive."""
    goals = np.arange(max_goals + 1)
    matrix = np.outer(poisson.pmf(goals, lam_home), poisson.pmf(goals, lam_away))
    taus = ((0, 0, 1 - lam_home * lam_away * rho), (0, 1, 1 + lam_home * rho),
            (1, 0, 1 + lam_away * rho), (1, 1, 1 - rho))
    for h, a, tau in taus:
        if not tau > 0:
            raise ValueError('Invalid Dixon-Coles low-score correction')
        matrix[h, a] *= tau
    return matrix / matrix.sum()


@lru_cache(maxsize=None)
def _margin_index(size: int) -> np.ndarray:
    goals = np.arange(size)
    return (goals[:, None] - goals[None, :]).ravel() + (size - 1)


def margin_distribution(matrix: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Home goal margins and their probabilities."""
    size = matrix.shape[0]
    probs = np.bincount(_margin_index(size), weights=matrix.ravel(), minlength=2 * size - 1)
    return np.arange(-(size - 1), size), probs


def side_margins(margins: np.ndarray, side: str) -> np.ndarray:
    if side not in ('home', 'away'):
        raise ValueError('Unknown side')
    return margins if side == 'home' else -margins


def win_share(margins: np.ndarray, probs: np.ndarray, side: str, line: float) -> float:
    """Fair two-way probability of `side` at `line`: wins / (wins + losses), refunds excluded."""
    won, lost = settle(side_margins(margins, side), line)
    w, lo = float((probs * won).sum()), float((probs * lost).sum())
    return w / (w + lo) if w + lo > 0 else 0.5


@lru_cache(maxsize=None)
def _total_index(size: int) -> np.ndarray:
    goals = np.arange(size)
    return (goals[:, None] + goals[None, :]).ravel()


def total_distribution(matrix: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Total goals and their probabilities."""
    size = matrix.shape[0]
    probs = np.bincount(_total_index(size), weights=matrix.ravel(), minlength=2 * size - 1)
    return np.arange(2 * size - 1), probs


def over_share(totals: np.ndarray, probs: np.ndarray, line: float) -> float:
    """Fair two-way probability of over `line`: wins / (wins + losses), refunds excluded.

    Over L settles like the side getting -L on a margin equal to the total, so whole lines push and quarter lines
    split exactly as win_share does for an AH line. On a half line it is P(total > L)."""
    won, lost = settle(totals, -float(line))
    w, lo = float((probs * won).sum()), float((probs * lost).sum())
    return w / (w + lo) if w + lo > 0 else 0.5


def model_inputs(matrix: np.ndarray, ah_line: Optional[float], totals_line: Optional[float] = None) -> Dict[str, float]:
    """The fitted markets of a grid. `totals_line` None: O/U 2.5 as 'over_2_5' (the standard fit); otherwise the
    fair over share at that line as 'over_line' (the fallback fit)."""
    margins, probs = margin_distribution(matrix)
    goals = np.arange(matrix.shape[0])
    total = goals[:, None] + goals[None, :]
    out = {'home': float(probs[margins > 0].sum()), 'draw': float(probs[margins == 0].sum()),
           'away': float(probs[margins < 0].sum())}
    if totals_line is None:
        out['over_2_5'] = float(matrix[total > 2.5].sum())
    else:
        out['over_line'] = over_share(*total_distribution(matrix), totals_line)
    if ah_line is not None:
        out['ah_main'] = win_share(margins, probs, 'home', ah_line)
    return out


def targets_from_prices(h2h: Optional[Tuple[float, float, float]] = None,
                        ou25: Optional[Tuple[float, float]] = None,
                        ah_main: Optional[Tuple[float, float, float]] = None,
                        method: str = DEVIG_PROPORTIONAL,
                        totals: Optional[Tuple[float, float, float]] = None) -> Dict[str, float]:
    """Margin-free targets: h2h (home, draw, away odds), ou25 (over, under), ah_main (home line, home, away odds).

    `totals` (line, over, under) is another totals line, for the fallback fit only: it gives 'over_line' and
    'totals_line' and is refused beside `ou25` (the 2.5 pair always wins). `method` removes the margin from every
    market the same way; the default is proportional."""
    check_devig_method(method)
    if ou25 is not None and totals is not None:
        raise ValueError('Give the O/U 2.5 pair or another totals line, not both')
    targets: Dict[str, float] = {}
    if totals is not None:
        line, over, under = totals
        targets['totals_line'] = float(line)
        targets['over_line'] = devig_two_way(over, under, method=method)[0]
    if h2h is not None:
        targets['home'], targets['draw'], targets['away'] = devig_three_way(*h2h, method=method)
    if ou25 is not None:
        targets['over_2_5'] = devig_two_way(*ou25, method=method)[0]
    if ah_main is not None:
        line, home, away = ah_main
        targets['ah_line'] = float(line)
        targets['ah_main'] = devig_two_way(home, away, method=method)[0]
    return targets


@dataclass
class Fit:
    kind: str
    usable: bool
    reasons: List[str]
    lam_home: Optional[float] = None
    lam_away: Optional[float] = None
    rho: Optional[float] = None
    residuals: Dict[str, float] = field(default_factory=dict)
    matrix: Optional[np.ndarray] = field(default=None, repr=False)

    @property
    def max_residual(self) -> Optional[float]:
        return max((abs(v) for v in self.residuals.values()), default=None)

    def record(self) -> Dict[str, object]:
        """Flat, JSON-safe summary for logs and CSVs."""
        return {'fit': self.kind, 'fit_usable': self.usable, 'fit_reasons': '; '.join(self.reasons),
                'fit_lambda_home': self.lam_home, 'fit_lambda_away': self.lam_away, 'fit_rho': self.rho,
                'fit_max_residual': self.max_residual,
                **{f'fit_residual_{k}': v for k, v in self.residuals.items()}}


def _start(targets: Dict[str, float]) -> np.ndarray:
    """Total goals from P(over 2.5) (or the fallback line's over share) under Poisson, split by the 1X2 favourite."""
    line = totals_inputs(targets)
    over = min(max(targets['over_2_5'] if line is None else targets['over_line'], 0.05), 0.95)
    total = 2.6
    goals = np.arange(2 * MAX_GOALS + 1)
    for _ in range(50):
        p = 1 - poisson.cdf(2, total) if line is None else over_share(goals, poisson.pmf(goals, total), line)
        total *= 1 + 0.5 * (over - p)
    share = 0.5 + 0.5 * (targets['home'] - targets['away'])
    share = min(max(share, 0.15), 0.85)
    return np.array([math.log(total * share), math.log(total * (1 - share)), -0.05])


def totals_inputs(targets: Dict[str, float]) -> Optional[float]:
    """The fallback totals line the targets carry, or None for the standard O/U 2.5 fit (also when neither is given,
    so a missing input still reads "missing input: over_2_5")."""
    if targets.get('over_2_5') is not None or targets.get('totals_line') is None:
        return None
    return float(targets['totals_line'])


def fit(targets: Dict[str, float], *, include_ah: bool, stale: Iterable[str] = ()) -> Fit:
    """Fit A (1X2 + O/U 2.5) or B (plus the main AH line). Fails closed.

    With the fallback targets ('over_line' at 'totals_line', no 'over_2_5') the totals input is that line's over
    share; the residual tolerance and fail-closed rules are the same."""
    kind = 'B' if include_ah else 'A'
    totals_line = totals_inputs(targets)
    if totals_line is None:
        inputs = INPUTS_B if include_ah else INPUTS_A
    else:
        inputs = INPUTS_B_LINE if include_ah else INPUTS_A_LINE
    missing = [k for k in inputs if targets.get(k) is None or not math.isfinite(float(targets[k]))]
    if include_ah and targets.get('ah_line') is None:
        missing.append('ah_line')
    reasons = [f'missing input: {k}' for k in missing] + [f'stale input: {k}' for k in stale]
    if missing:
        return Fit(kind, False, reasons)
    line = float(targets['ah_line']) if include_ah else None

    def residuals(x):
        try:
            matrix = dixon_coles_matrix(math.exp(x[0]), math.exp(x[1]), x[2])
        except ValueError:
            return np.full(len(inputs), 1.0)
        model = model_inputs(matrix, line, totals_line)
        return np.array([model[k] - targets[k] for k in inputs])

    low = [math.log(LAMBDA_BOUNDS[0])] * 2 + [RHO_BOUNDS[0]]
    high = [math.log(LAMBDA_BOUNDS[1])] * 2 + [RHO_BOUNDS[1]]
    start = np.clip(_start(targets), low, high)
    solution = least_squares(residuals, start, bounds=(low, high), xtol=1e-10, ftol=1e-12, gtol=1e-12)
    lam_home, lam_away, rho = math.exp(solution.x[0]), math.exp(solution.x[1]), float(solution.x[2])
    try:
        matrix = dixon_coles_matrix(lam_home, lam_away, rho)
    except ValueError:
        return Fit(kind, False, reasons + ['solver ended outside the valid Dixon-Coles region'])
    model = model_inputs(matrix, line, totals_line)
    errors = {k: model[k] - targets[k] for k in inputs}
    worst = max(abs(v) for v in errors.values())
    if worst > MAX_RESIDUAL:
        reasons.append(f'residual {worst:.4f} above {MAX_RESIDUAL:.2f}')
    return Fit(kind, not reasons, reasons, lam_home, lam_away, rho, errors, matrix)


def margin_at_least(result: Fit, goals: int) -> float:
    """Probability that either side wins by `goals` or more."""
    if result.matrix is None:
        raise ValueError('Market-implied fit has no matrix')
    margins, probs = margin_distribution(result.matrix)
    return float(probs[np.abs(margins) >= goals].sum())


def cagey_score(fit_b: Fit, fit_a: Optional[Fit] = None) -> Tuple[Optional[float], Optional[str]]:
    """P(2+ goal margin, either side) from fit B, else fit A; lower = cagier. Tracking only."""
    for result in (fit_b, fit_a):
        if result is not None and result.usable:
            return margin_at_least(result, 2), result.kind
    return None, None


def price(result: Fit, side: str, line: float) -> Dict[str, float]:
    """Fair win-share, fair odds and settlement probabilities for `side` getting `line`."""
    if not result.usable or result.matrix is None:
        raise ValueError('Market-implied fit is unusable')
    margins, probs = margin_distribution(result.matrix)
    outcomes = outcome_probabilities(side_margins(margins, side), probs, line)
    q = effective_probability(outcomes)
    return {'win_share': q, 'fair_odds': 1 / q if q > 0 else math.inf,
            'p_no_loss': outcomes['p_win'] + outcomes['p_half_win'] + outcomes['p_push'], **outcomes}
