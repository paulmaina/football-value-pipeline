"""Candidate C6F-xG: C6 plus rolling pre-kickoff FotMob team features (offline only; docs/plan.md, Phase 9 step 7).

C6X's model (Phase 2i) with FotMob as its only source, in three variants fixed in evaluation/c6f_xg/choice_rule.md
before any figure was computed. Each adjusts the goal rates C6 starts from (C's rates) by both sides' recent
features, then prices them on C6's own fitted grid (the window's (rho, delta) and slope, exactly as C6 fits them):

    log home' = log home + alpha . F_home + gamma . F_away
    log away' = log away + alpha . F_away + gamma . F_home

Per side, from ``fotmob_features.FotmobFeatures.as_of`` at the match day's start (00:00 UTC): the side's last N league
matches in the training history (fotmob_features_config.json, N = 8), every one a stored FotMob match finished
before the cutoff. For each feature, n is the number of those matches carrying all its inputs and w = n / (n + SHRINK)
(SHRINK = 4, C6X's value, fixed):

  residual features (C6X's structure: the mean shrunk towards 0, i.e. the xG form towards the goals form)
    npxg_for         w * mean(npxG for - non-penalty goals for)        (F1, F2, F3)
    npxg_against     w * mean(npxG against - non-penalty goals against) (F1, F2, F3)
    finishing_for    w * mean(xGOT for - xG for)        finishing regression (F2); xGOT and xG on the same shots,
                     penalties included in both (npxG would count every penalty as finishing skill)
    keeping_against  w * mean(goals against - xGOT against)  keeping regression (F2)
  level features (F3), centred and scaled on the fit's own rows (development only) and shrunk towards that centre
    w * (mean - centre) / scale  for open-play xG, set-piece xG, big chances and touches in the opposition box,
    each for and against

Non-penalty goals are goals minus regulation-time penalty goals (the export's shot-map count).

Stale (Phase 9 step 7): features exist only when BOTH sides are fresh (as_of not stale) and every feature of the
variant has n >= 1 on both sides. Otherwise the match gets no adjustment: its rates are C's and its grid is C6's, so
the candidate equals C6 exactly for that match, identically in development, validation, holdout and live. Such rows
are left out of the fits.

Fit: per variant, the coefficients (and F3's centres and scales) by penalised Poisson maximum likelihood (normal
prior, mean 0, sd PRIOR_SD) with C's log rates as offsets, on the research rows played before each fold origin AND
before cfg[FIT_END] (1 Jul 2025, the end of development) where both sides are fresh with n >= MIN_SIDE_MATCHES on every
feature, the eight leagues pooled, equal weights. From the first window after development every parameter is the
development fit (as C9's slope). Neutral below MIN_MATCHES such rows: every coefficient 0 gives C6 exactly.

Reads FotMob post-match statistics of matches finished before the cutoff, the training history's fixtures (dates and
teams) and C's goal rates and final scores before the fit's cut. Never odds, market fits or the published grid (the
export refuses odds-like keys). Not used by the live pipeline. Harness candidates (evaluation_harness.FEATURE_CANDIDATES),
computed only when asked or declared.
"""
from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

VERSION = 'research-xg-fotmob-c6f-v1'
CANDIDATE = 'C6F-xG'
LEAGUES = ('EPL', 'LaLiga', 'Bundesliga', 'SerieA', 'Ligue1', 'Eredivisie', 'PrimeiraLiga', 'SuperLig')
RESIDUAL = ('npxg_for', 'npxg_against', 'finishing_for', 'keeping_against')
LEVEL_STATISTICS = ('xg_open_play', 'xg_set_play', 'big_chances', 'touches_opp_box')
LEVEL = tuple(f'{s}_{d}' for s in LEVEL_STATISTICS for d in ('for', 'against'))
VARIANTS = {
    'F1': ('npxg_for', 'npxg_against'),
    'F2': ('npxg_for', 'npxg_against', 'finishing_for', 'keeping_against'),
    'F3': ('npxg_for', 'npxg_against', *LEVEL),
}
SHRINK = 4.
MIN_SIDE_MATCHES = 3
MIN_MATCHES = 600
PRIOR_SD = 0.20
FIT_END = 'development_end'  # every parameter reads only matches played before cfg[FIT_END]
MAX_ITERATIONS = 100
TOLERANCE = 1e-10


def candidate_name(variant: str) -> str:
    return f'{CANDIDATE}-{variant}'


def parameters(variant: str) -> tuple:
    names = VARIANTS[variant]
    return tuple(f'alpha_{f}' for f in names) + tuple(f'gamma_{f}' for f in names)


def neutral(variant: str) -> dict:
    return {p: 0. for p in parameters(variant)}


# ---------------------------------------------------------------------------
# Features (FotMob, through fotmob_features)
# ---------------------------------------------------------------------------

def cutoff(day) -> datetime:
    """The feature cutoff for a match on `day`: the start of that day, UTC. Only matches finished before it count."""
    d = pd.Timestamp(day)
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc)


def _difference(a, b):
    return None if a is None or b is None else a - b


def match_values(own: dict, other: dict) -> dict:
    """One used match's value of every feature for the side whose statistics are `own` (None when an input is missing)."""
    def npg(side):
        return _difference(side.get('goals'), side.get('penalty_goals'))
    out = {'npxg_for': _difference(own.get('npxg'), npg(own)),
           'npxg_against': _difference(other.get('npxg'), npg(other)),
           'finishing_for': _difference(own.get('xgot'), own.get('xg')),
           'keeping_against': _difference(other.get('goals'), other.get('xgot'))}
    for name in LEVEL_STATISTICS:
        out[f'{name}_for'], out[f'{name}_against'] = own.get(name), other.get(name)
    return out


def side_values(result) -> dict | None:
    """{feature: (mean, n)} for every feature from one FotmobFeatures.as_of result (mean None when n is 0), or None
    when the window is stale."""
    if result.get('stale') or result.get('features') is None:
        return None
    rows = [match_values(m['for'], m['against']) for m in result['features']['per_match']]
    out = {}
    for name in (*RESIDUAL, *LEVEL):
        present = [r[name] for r in rows if r[name] is not None]
        out[name] = (float(np.mean(present)) if present else None, len(present))
    return out


def match_values_both(builder, league, home, away, day):
    """(home side_values, away side_values) when both windows are fresh, else None."""
    if league not in LEAGUES:
        return None
    moment = cutoff(day)
    h = side_values(builder.as_of(home, league, moment))
    if h is None:
        return None
    a = side_values(builder.as_of(away, league, moment))
    return None if a is None else (h, a)


def research_values(research, builder):
    """match_values_both for every research row (fixture keys 'league|date|home|away'), in their order."""
    out = []
    for r in research:
        league, day, home, away = r['fixture_key'].split('|')
        out.append(match_values_both(builder, league, home, away, day))
    return out


def variant_features(values, variant):
    """Per row: ({feature: (mean, n)} home, away) restricted to the variant's features when every one has n >= 1 on
    both sides, else None (the candidate is C6 for that match)."""
    names = VARIANTS[variant]
    out = []
    for v in values:
        if v is None or any(side[name][1] < 1 for side in v for name in names):
            out.append(None)
        else:
            out.append(tuple({name: side[name] for name in names} for side in v))
    return out


def feature_store(store, keep):
    """A FotmobStore holding only the stored matches `keep(match)` accepts (summary carried, with the count)."""
    from fotmob_features import FotmobStore
    matches = [m for m in store.matches if keep(m)]
    return FotmobStore(matches, {**store.summary, 'matches_read': len(matches)})


def builder_for(store, histories, config=None):
    """A FotmobFeatures over `store` with the builder's own settings (its own shrinkage is not used here)."""
    from fotmob_features import FotmobFeatures, load_config
    return FotmobFeatures(store, histories, {**(config or load_config()), 'xg_shrinkage_matches': 0}, [])


# ---------------------------------------------------------------------------
# Transformation and fit
# ---------------------------------------------------------------------------

def scaling(features, rows, variant) -> dict:
    """{level feature: (centre, scale)} from the raw means of `rows` (indices of eligible fit rows, both sides
    pooled); a residual feature has none. Scale 1 where the spread is zero or there are no rows."""
    out = {}
    for name in VARIANTS[variant]:
        if name not in LEVEL:
            continue
        values = [side[name][0] for i in rows for side in features[i]]
        centre = float(np.mean(values)) if values else 0.
        scale = float(np.std(values)) if values else 0.
        out[name] = (centre, scale if scale > 0 else 1.)
    return out


def side_vector(side, variant, scales) -> np.ndarray:
    """One side's transformed feature vector: residuals w * mean, levels w * (mean - centre) / scale."""
    out = []
    for name in VARIANTS[variant]:
        mean, n = side[name]
        w = n / (n + SHRINK)
        if name in LEVEL:
            centre, scale = scales[name]
            out.append(w * (mean - centre) / scale)
        else:
            out.append(w * mean)
    return np.array(out, float)


def _design(f_home, f_away):
    """Stacked Poisson design, one row per side per match: home rows (F_home, F_away), away rows (F_away, F_home)."""
    return np.vstack([np.hstack([f_home, f_away]), np.hstack([f_away, f_home])])


def _objective(beta, x, offset, y):
    eta = offset + x @ beta
    return float(y @ eta - np.exp(eta).sum() - (beta @ beta) / (2 * PRIOR_SD ** 2))


def fit(rates, home_goals, away_goals, f_home, f_away, variant):
    """(alpha, gamma) by penalised Poisson maximum likelihood with C's log rates as offsets on the rows given (the
    eligible ones). The objective is concave, so Newton's method with step halving from the neutral point finds its
    maximum. Neutral below MIN_MATCHES rows or when the optimiser fails, so a bad fit never moves a price."""
    names = parameters(variant)
    k = len(VARIANTS[variant])
    rates = np.asarray(rates, float).reshape(-1, 2)
    f_home, f_away = np.asarray(f_home, float).reshape(-1, k), np.asarray(f_away, float).reshape(-1, k)
    home_goals, away_goals = np.asarray(home_goals, float), np.asarray(away_goals, float)
    out = {**neutral(variant), 'matches': int(len(rates))}
    if len(rates) < MIN_MATCHES:
        return {**out, 'status': 'warm_up'}
    if not np.isfinite(rates).all() or (rates <= 0).any() or not (np.isfinite(f_home).all() and np.isfinite(f_away).all()):
        raise ValueError('Fit rows must carry positive goal rates and finite features')
    x = _design(f_home, f_away)
    offset = np.concatenate([np.log(rates[:, 0]), np.log(rates[:, 1])])
    y = np.concatenate([home_goals, away_goals])
    beta = np.zeros(len(names))
    value = start = _objective(beta, x, offset, y)
    penalty = np.eye(len(beta)) / PRIOR_SD ** 2
    for _ in range(MAX_ITERATIONS):
        mean = np.exp(offset + x @ beta)
        try:
            step = np.linalg.solve((x * mean[:, None]).T @ x + penalty, x.T @ (y - mean) - beta / PRIOR_SD ** 2)
        except np.linalg.LinAlgError:
            return {**out, 'status': 'optimiser_failed'}
        for _ in range(30):
            trial = _objective(beta + step, x, offset, y)
            if np.isfinite(trial) and trial >= value - 1e-12 * abs(value):
                break
            step = step / 2
        else:
            return {**out, 'status': 'optimiser_failed'}
        beta, value = beta + step, trial
        if np.abs(step).max() < TOLERANCE:
            mean = np.exp(offset + x @ beta)
            information = (x * mean[:, None]).T @ x + penalty
            se = np.sqrt(np.diag(np.linalg.inv(information)))
            return {**dict(zip(names, (float(v) for v in beta))), **{f'se_{p}': float(s) for p, s in zip(names, se)},
                    'matches': int(len(rates)), 'status': 'fitted',
                    'objective_gain_per_match': float((value - start) / len(rates))}
    return {**out, 'status': 'optimiser_failed'}


def adjusted_rates(rates, params, f_home, f_away, variant):
    """The candidate's goal rates for one match. Neutral parameters, or zero features, return C's rates exactly."""
    home, away = float(rates[0]), float(rates[1])
    if not (np.isfinite(home) and np.isfinite(away) and home > 0 and away > 0):
        raise ValueError('positive goal rates required')
    names = VARIANTS[variant]
    alpha = np.array([params[f'alpha_{f}'] for f in names], float)
    gamma = np.array([params[f'gamma_{f}'] for f in names], float)
    fh, fa = np.asarray(f_home, float), np.asarray(f_away, float)
    if not (alpha.any() or gamma.any()) or not (fh.any() or fa.any()):
        return [home, away]
    return [float(np.exp(np.log(home) + alpha @ fh + gamma @ fa)), float(np.exp(np.log(away) + alpha @ fa + gamma @ fh))]


def eligible(feature) -> bool:
    """A fit row: both sides fresh with n >= MIN_SIDE_MATCHES on every feature of the variant."""
    return feature is not None and all(n >= MIN_SIDE_MATCHES for side in feature for _, n in side.values())


def walk_forward(research, features, variant, windows, fit_end):
    """The variant's adjusted rates for every research row, and one fit per window holding rows.

    `research`: rows sorted by date with 'date', 'goal_rates' (C's), 'home_goals', 'away_goals'; `features`: one
    variant_features value per row (None: no adjustment); `windows`: (origin, stop) pairs; `fit_end`: no row played on
    or after it reaches a fit. Each window's parameters (scaling and coefficients) read only rows played before
    min(origin, fit_end), and every row inside the window gets its adjusted rates under them. A row without
    features keeps C's rates exactly."""
    dates = pd.DatetimeIndex([r['date'] for r in research])
    if len(dates) and not dates.is_monotonic_increasing:
        raise ValueError('Research rows must be sorted by date')
    rates = np.array([r['goal_rates'] for r in research], float).reshape(-1, 2)
    goals = np.array([(r['home_goals'], r['away_goals']) for r in research], float).reshape(-1, 2)
    usable = np.array([eligible(f) for f in features], bool)
    fit_end = pd.Timestamp(fit_end)
    adjusted = rates.copy()
    fits, cache = [], {}
    for origin, stop in windows:
        inside = np.flatnonzero((dates >= origin) & (dates < stop))
        if not len(inside):
            continue
        cut = min(pd.Timestamp(origin), fit_end)
        if cut not in cache:
            past = np.flatnonzero(np.asarray(dates < cut) & usable)
            scales = scaling(features, past, variant)
            fh = [side_vector(features[i][0], variant, scales) for i in past]
            fa = [side_vector(features[i][1], variant, scales) for i in past]
            params = fit(rates[past], goals[past, 0], goals[past, 1], fh, fa, variant)
            last = dates[np.asarray(dates < cut)]
            cache[cut] = {**params, 'scales': {k: list(v) for k, v in scales.items()},
                          'fit_rows_before': cut.date().isoformat(),
                          'fit_rows_last_date': last.max().date().isoformat() if len(last) else None}
        params = cache[cut]
        scales = {k: tuple(v) for k, v in params['scales'].items()}
        fits.append({'origin': pd.Timestamp(origin).date().isoformat(),
                     'end_exclusive': pd.Timestamp(stop).date().isoformat(), **params})
        for i in inside:
            if features[i] is not None:
                adjusted[i] = adjusted_rates(rates[i], params, side_vector(features[i][0], variant, scales),
                                             side_vector(features[i][1], variant, scales), variant)
    return adjusted, fits
