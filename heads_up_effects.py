"""Running effect of each Heads-up component beyond the cagey probability (reporting only).

The estimator of the Heads-up predictive study (Paul, 15 Dec 2026; evaluation/heads_up_predictive/rule.md), shared by
that study (scripts/heads_up_predictive.py) and the weekly report's "Heads-up vs losses" section
(master_heads_up.review): Firth logistic regression of no-loss on the cagey logit plus the signed flag (+1 for, 0
neither, -1 against), with a 95% profile-likelihood interval, in points of no-loss. Nothing that picks, ranks, labels or
grades reads it.

In the weekly report (`running`) only graded Asian handicap picks count, against `review_graded_ah_picks`
(master_heads_up_config.json `report`, 685: the picks an 8-point effect of the red / green verdict needs at 80% power).
The research gap counts only picks made from `research_gap_from_utc` (the A2 release) by the released model, as the gap
before it was another model's; UCL/UEL picks (CE3n, no research_model recorded) restart on the same date.
"""
from __future__ import annotations

import math
from typing import Dict, List, Mapping, Optional

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
from scipy.stats import norm

COMPONENTS = {'price movement': ('price',), 'rest / congestion': ('rest', 'congestion'), 'table stakes': ('stakes',),
              'absences': ('absences',), 'research gap': ('research',)}
MIN_FLAGGED = 10  # flagged picks below which no effect is shown


def verdict_word(text) -> str:
    """The verdict a heads-up cell starts with (master_heads_up.assess)."""
    return str(text or '').split(' · ', 1)[0].strip()


def directions(flags: pd.DataFrame, picks: pd.DataFrame) -> pd.DataFrame:
    """Per pick and component: 1 for, 0 neither (or both), -1 against, NaN where the input is missing."""
    split = lambda c: flags[c].fillna('').astype(str).str.split('; ')
    against, for_ = split('heads_up_against'), split('heads_up_for')
    has = lambda lists, facts: lists.map(lambda xs: any(f in xs for f in facts))
    missing = flags.heads_up_unavailable.fillna('').astype(str)
    out = pd.DataFrame(index=flags.index)
    for name, facts in COMPONENTS.items():
        out[name] = has(for_, facts).astype(float) - has(against, facts).astype(float)
    out['rest'], out['congestion'] = (has(for_, (f,)).astype(float) - has(against, (f,)).astype(float)
                                      for f in ('rest', 'congestion'))
    schedule = missing.str.contains('fixtures:', regex=False)
    tables = flags.heads_up_home_position.isna() | flags.heads_up_away_position.isna()
    direction = flags.get('heads_up_absences_direction', pd.Series(index=flags.index, dtype=object))
    for name, mask in {'rest / congestion': schedule, 'rest': schedule, 'congestion': schedule, 'table stakes': tables,
                       'price movement': pd.to_numeric(flags.heads_up_price_move_points, errors='coerce').isna(),
                       'research gap': pd.to_numeric(picks.gap_points, errors='coerce').isna(),
                       'absences': ~direction.isin(['against', 'for', 'none'])}.items():
        out.loc[mask, name] = np.nan
    out['verdict'] = flags.heads_up.map(verdict_word).map(
        {'GREEN': 1., 'RED FLAG': -1., 'MIXED': 0., 'No flags': 0.})
    return out


# ---------------------------------------------------------------------------
# Firth logistic regression
# ---------------------------------------------------------------------------

def _penalised(beta, X, y, offset):
    p = expit(X @ beta + offset)
    info = (X * (p * (1 - p))[:, None]).T @ X
    sign, logdet = np.linalg.slogdet(info)
    eta = X @ beta + offset
    return float(y @ eta - np.logaddexp(0, eta).sum() + .5 * logdet), p, info


def firth(X, y, offset=None, fixed=None):
    """Firth-penalised fit. `fixed` (column, value) holds one coefficient there, the penalty still the full model's, so
    the profile likelihood is the penalised one. Returns (beta, penalised log likelihood, information)."""
    offset = np.zeros(len(y)) if offset is None else offset
    beta = np.zeros(X.shape[1])
    free = np.ones(X.shape[1], bool)
    if fixed is not None:
        beta[fixed[0]], free[fixed[0]] = fixed[1], False
    value, p, info = _penalised(beta, X, y, offset)
    for _ in range(200):
        w = p * (1 - p)
        inverse = np.linalg.inv(info)
        hat = w * np.einsum('ij,jk,ik->i', X, inverse, X)
        score = X.T @ (y - p + hat * (.5 - p))
        step = np.zeros_like(beta)
        step[free] = np.linalg.solve(info[np.ix_(free, free)], score[free])
        step *= min(1, 3 / max(1e-12, np.abs(step).max()))
        for _ in range(30):
            new = _penalised(beta + step, X, y, offset)
            if new[0] >= value - 1e-12:
                break
            step /= 2
        beta, (value, p, info) = beta + step, new
        if np.abs(step).max() < 1e-9:
            break
    return beta, value, info


def interval(X, y, j, offset=None, level=.95):
    """Profile penalised-likelihood interval for coefficient j, and its likelihood-ratio p-value against zero."""
    beta, best, _ = firth(X, y, offset)
    cut = norm.ppf(.5 + level / 2) ** 2
    drop = lambda b: 2 * (best - firth(X, y, offset, (j, b))[1])
    ends = []
    for sign in (-1, 1):
        far = beta[j] + sign
        while drop(far) < cut and abs(far - beta[j]) < 40:
            far += sign
        ends.append(float(brentq(lambda b: drop(b) - cut, *sorted((beta[j], far)), xtol=1e-5)) if drop(far) >= cut
                    else sign * math.inf)
    return beta, ends[0], ends[1], float(2 * norm.sf(math.sqrt(max(0, drop(0.)))))


def points(beta, j, value, p) -> float:
    """A coefficient's effect in points of no-loss at the sample's own baseline probabilities."""
    return float(100 * (expit(logit(p) + value) - p).mean()) if math.isfinite(value) else 100 * math.copysign(1, value)


def effect(y, p, flag, tests=1, offset_only=False) -> dict:
    """no-loss ~ 1 + cagey logit + flag (or the logit as offset). Effect per unit of flag, log-odds and points."""
    y, p, flag = (np.asarray(v, float) for v in (y, p, flag))
    z = logit(p)
    X = np.column_stack([np.ones(len(y)), flag] if offset_only else [np.ones(len(y)), flag, z - z.mean()])
    offset = z if offset_only else None
    beta, low, high, pvalue = interval(X, y, 1, offset)
    out = {'picks': len(y), 'log_odds': float(beta[1]), 'low95': low, 'high95': high, 'p_value': pvalue,
           'points': points(beta, 1, beta[1], p), 'points_low95': points(beta, 1, low, p),
           'points_high95': points(beta, 1, high, p)}
    if not offset_only:
        out['cagey_logit_slope'] = float(beta[2])
    if tests > 1:
        _, low, high, _ = interval(X, y, 1, offset, 1 - .05 / tests)
        out.update(low_bonferroni=low, high_bonferroni=high, points_low_bonferroni=points(beta, 1, low, p),
                   points_high_bonferroni=points(beta, 1, high, p))
    return out


# ---------------------------------------------------------------------------
# Weekly report
# ---------------------------------------------------------------------------

VERDICT = 'verdict'
LABELS = {VERDICT: 'Overall red / green'}


def asian_handicap(frame: pd.DataFrame) -> pd.Series:
    market = frame['market'] if 'market' in frame else pd.Series('', index=frame.index)
    return market.fillna('').astype(str).str.startswith('Asian Handicap')


def research_gap_counts(frame: pd.DataFrame, rule: Mapping) -> pd.Series:
    """Picks whose research gap is the released model's: made from the restart date on, and not by a replaced model
    (runs earlier that day, or after a rollback)."""
    column = lambda name: frame[name] if name in frame else pd.Series(None, index=frame.index, dtype=object)
    made = pd.to_datetime(column('snapshot_generated_utc'), utc=True, errors='coerce', format='ISO8601')
    since = made >= pd.Timestamp(rule['research_gap_from_utc'])
    return since & ~column('research_model').isin(rule['research_gap_replaced_models'])


def running(frame: pd.DataFrame, rule: Mapping) -> List[Dict[str, object]]:
    """Per component, the verdict first: graded AH picks counted, those whose input is known, flags each way, and the
    effect of one flag step in points with its 95% interval (None with fewer than MIN_FLAGGED flagged picks). `frame`
    is master_heads_up.losses_frame's: `_lost` and `_expected` against the cagey probability."""
    target = int(rule['review_graded_ah_picks'])
    out = []
    ah = frame.loc[asian_handicap(frame)] if len(frame) else frame
    if len(ah):
        needed = ['heads_up_against', 'heads_up_for', 'heads_up_unavailable', 'heads_up_home_position',
                  'heads_up_away_position', 'heads_up_price_move_points', 'gap_points']
        ah = ah.reindex(columns=list(dict.fromkeys([*ah.columns, *needed])))
        flags = directions(ah, ah)
        counts = {'research gap': research_gap_counts(ah, rule),
                  'absences': ah['heads_up_absences_version'].notna() if 'heads_up_absences_version' in ah
                  else pd.Series(False, index=ah.index)}
    for name in (VERDICT, *COMPONENTS):
        entry = {'component': name, 'graded': 0, 'target': target, 'with_input': 0, 'against': 0, 'for': 0,
                 'points': None, 'low95': None, 'high95': None}
        if len(ah):
            part = ah.loc[counts[name]] if name in counts else ah
            flag = flags.loc[part.index, name].dropna()
            part_known = part.loc[flag.index]
            entry.update(graded=int(len(part)), with_input=int(len(flag)), against=int(flag.eq(-1).sum()),
                         **{'for': int(flag.eq(1).sum())})
            if entry['against'] + entry['for'] >= MIN_FLAGGED:
                fit = _fit(1 - part_known['_lost'], 1 - part_known['_expected'], flag)
                if fit is not None:
                    entry.update(points=fit['points'], low95=fit['points_low95'], high95=fit['points_high95'])
        out.append(entry)
    return out


def _fit(no_loss, p, flag) -> Optional[dict]:
    """The study's effect; None where the figures can't support a fit (every pick flagged alike, say)."""
    if flag.nunique() < 2:
        return None
    try:
        found = effect(no_loss, np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6), flag)
    except (np.linalg.LinAlgError, ValueError, FloatingPointError):
        return None
    return found if all(math.isfinite(found[k]) for k in ('points', 'points_low95', 'points_high95')) else None
