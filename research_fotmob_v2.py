"""Phase 10 research candidates: C6 plus one FotMob feature family at a time, then a combined candidate (offline only;
docs/plan.md, Phase 10 step 4; specification and choice rule in evaluation/fotmob_phase10/candidates/choice_rule.md, committed
before any figure).

Each candidate adjusts the goal rates C6 starts from (C's rates) and prices them on C6's own fitted grid, exactly as
C6F-xG does (research_xg.py):

    log home' = log home + alpha . S_home + gamma . S_away + delta_home . M
    log away' = log away + alpha . S_away + gamma . S_home + delta_away . M

S are a side's features and M the match's (the context family), from fotmob_features.FotmobFeaturesV2 at the start of
the match day (00:00 UTC), so only matches finished before that day count. A level feature enters as
w * (value - centre) / scale with w = n / (n + SHRINK) for windowed values (n matches behind the value) and w = 1 for
values that are not averages (rest, squad totals, context); centre and scale are the mean and standard deviation over
the fit's own rows. A residual feature (already shrunk towards zero by the builder, or zero by construction) enters
as its value.

Stale: a match gets the candidate's features only when both sides' windows are fresh and every feature of the
candidate is present (for windowed values, n >= 1) on both sides; otherwise its rates are C's and its grid C6's, so the
candidate equals C6 exactly for that match. A fit row needs n >= MIN_SIDE_MATCHES on every windowed feature.

Fit: penalised Poisson maximum likelihood with C's log rates as offsets (normal prior, mean 0, sd PRIOR_SD; the
combined candidate's PRIOR_SD_COMBINED is fixed here, before any figure), on research rows played before each fold
origin AND before cfg[FIT_END] (1 Jul 2025): development only. Neutral below MIN_MATCHES fit rows.

Follow-up (F-dominance, after step 4's figures were read; evaluation/fotmob_phase10/dominance/choice_rule.md, committed
before any of its figures): FOLLOW_UP_FAMILIES adds C6F2-dominance under the same rules, and the combined candidate
C6F2-xg+dominance when dominance is eligible. Step 4's FAMILIES, and so its six candidates, Bonferroni count and
results, are unchanged.

Reads FotMob statistics of matches finished before the cutoff (through the builder), the training history's
fixtures (dates and teams), the stored match's referee name, and C's goal rates and final scores before the fit's
cut. Never odds, market fits or the published grid. Not used by the live pipeline.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

import league_registry
import research_xg as rx

VERSION = 'research-fotmob-v2-phase10-v1'
CANDIDATE = 'C6F2'
LEAGUES = rx.LEAGUES  # the eight leagues of every offline Phase 9/10 study; never changes
# Every domestic registry league: the leagues live C6S2 (research_no_loss_live) prices with these features. The
# Championship (14 Dec 2026) joins live through this list only, so no offline study's rows change.
LIVE_LEAGUES = league_registry.keys(league_registry.FOOTBALL_DATA_UK)
SHRINK = rx.SHRINK  # 4, C6X's and C6F-xG's value
MIN_SIDE_MATCHES = rx.MIN_SIDE_MATCHES  # 3
MIN_MATCHES = rx.MIN_MATCHES  # 600
PRIOR_SD = rx.PRIOR_SD  # 0.20, every family candidate
PRIOR_SD_COMBINED = 0.10  # the combined candidate: more coefficients, a tighter prior (fixed before any figure)
FIT_END = rx.FIT_END
REST_CAP_DAYS = 14.0  # days since the last match are capped (a summer break says nothing more than two weeks)

# (feature, family, source, kind): source is a path into the builder output; kind 'level' (centred, scaled, shrunk
# towards the centre), 'residual' (taken as it is). 'windowed' marks values averaged over the window (n matches).
SIDE_FEATURES = {
    'xg': [('npxg_for', 'xg', 'npxg_for', 'level', True),
           ('npxg_against', 'xg', 'npxg_against', 'level', True),
           ('finishing', 'xg', 'finishing', 'residual', True),
           ('goalkeeping', 'xg', 'goalkeeping', 'residual', True)],
    'shots': [(f'{name}_{d}', 'shots', f'{name}_{d}', 'level', True)
              for name in ('inside_box_share', 'xg_per_shot', 'set_piece_xg_share', 'header_share',
                           'fast_break_share') for d in ('for', 'against')],
    'team': [(name, 'team', name, 'level', True)
             for name in ('possession', 'pass_accuracy_pct', 'passes_final_third', 'duels_won_share', 'tackles',
                          'interceptions', 'clearances', 'xg_diff_first_half', 'xg_diff_second_half', 'late_swing')],
    'squad': [('log_xi_value', 'squad', 'log_xi_value', 'level', False),
              ('log_xi_value_vs_usual', 'squad', 'log_xi_value_vs_usual', 'residual', False),
              ('xi_average_age', 'squad', 'xi_average_age', 'level', False),
              ('xi_minutes_last_7_days', 'squad', 'xi_minutes_last_7_days', 'level', False),
              ('xi_minutes_last_14_days', 'squad', 'xi_minutes_last_14_days', 'level', False),
              ('regulars_missing', 'squad', 'regulars_missing', 'level', False)],
    'rest': [('days_since_last_match', 'rest', 'days_since_last_match', 'level', False),
             ('matches_last_7_days', 'rest', 'matches_last_7_days', 'level', False),
             ('matches_last_14_days', 'rest', 'matches_last_14_days', 'level', False),
             ('travel_100km', 'rest', 'travel_100km', 'level', False),
             ('european_away_trip', 'rest', 'european_away_trip', 'residual', False)],
    # Follow-up family (F-dominance): (a) performance rating minus result rating (level, over the window); (b)
    # expected points from the shot map minus points won, already shrunk towards zero by the builder (residual).
    'dominance': [('dominance', 'dominance', 'dominance', 'level', True),
                  ('xpts_minus_points', 'dominance', 'xpts_minus_points', 'residual', True)],
}
MATCH_FEATURES = {
    'context': [('referee_home_win_vs_competition', 'level'), ('referee_goals_vs_competition', 'level'),
                ('referee_cards_vs_competition', 'level'), ('referee_penalties_vs_competition', 'level'),
                ('artificial_surface', 'residual'), ('home_attendance_share', 'level')],
}
FAMILIES = ('xg', 'shots', 'team', 'squad', 'rest', 'context')  # step 4's six candidates, unchanged
FOLLOW_UP_FAMILIES = ('dominance',)  # tested after step 4's figures were read, never added to them
ALL_FAMILIES = FAMILIES + FOLLOW_UP_FAMILIES  # the order features take in a candidate
COMBINED = 'combined'


def candidate_name(family: str) -> str:
    return f'{CANDIDATE}-{family}'


def spec(families) -> dict:
    """The candidate's features: side (name, kind, windowed) and match (name, kind) lists, in a fixed order."""
    unknown = set(families) - set(ALL_FAMILIES)
    if unknown:
        raise ValueError(f'Unknown families {", ".join(sorted(unknown))}')
    side = [(name, kind, windowed) for f in ALL_FAMILIES if f in families for name, _, _, kind, windowed in
            SIDE_FEATURES.get(f, [])]
    match = [(name, kind) for f in ALL_FAMILIES if f in families for name, kind in MATCH_FEATURES.get(f, [])]
    return {'families': tuple(f for f in ALL_FAMILIES if f in families), 'side': side, 'match': match}


def parameters(s: dict) -> tuple:
    names = [n for n, _, _ in s['side']]
    return (tuple(f'alpha_{n}' for n in names) + tuple(f'gamma_{n}' for n in names)
            + tuple(f'delta_home_{n}' for n, _ in s['match']) + tuple(f'delta_away_{n}' for n, _ in s['match']))


# ---------------------------------------------------------------------------
# Values from the builder
# ---------------------------------------------------------------------------

def _vn(entry) -> tuple[float | None, int]:
    if not isinstance(entry, dict):
        return None, 0
    value = entry.get('value')
    return (float(value) if value is not None else None), int(entry.get('n') or 0)


def side_values(team: dict) -> dict | None:
    """{feature: (value, n)} of every side feature from one FotmobFeaturesV2.team result; None when stale."""
    if team.get('stale'):
        return None
    out: dict[str, tuple[float | None, int]] = {}
    xg = team.get('xg') or {}
    for name in ('npxg_for', 'npxg_against', 'finishing', 'goalkeeping'):
        out[name] = _vn(xg.get(name))
    shots = team.get('shots') or {}
    for name, _, source, _, _ in SIDE_FEATURES['shots']:
        out[name] = _vn(shots.get(source))
    t = team.get('team') or {}
    for name, _, source, _, _ in SIDE_FEATURES['team']:
        out[name] = _vn(t.get(source))
    squad = team.get('squad') or {}
    value, n = _vn(squad.get('xi_value'))
    out['log_xi_value'] = (math.log(value) if value and value > 0 else None, n)
    ratio, n = _vn(squad.get('xi_value_vs_usual'))
    out['log_xi_value_vs_usual'] = (math.log(ratio) if ratio and ratio > 0 else None, n)
    out['xi_average_age'] = _vn(squad.get('xi_average_age'))
    out['xi_minutes_last_7_days'] = _vn(squad.get('xi_minutes_last_7_days'))
    out['xi_minutes_last_14_days'] = _vn(squad.get('xi_minutes_last_14_days'))
    missing = squad.get('regulars_missing_latest_squad') or {}
    out['regulars_missing'] = (float(missing['value']) if missing.get('value') is not None else None,
                               int(missing.get('n') or 0))
    rest = team.get('rest') or {}
    days = rest.get('days_since_last_match')
    out['days_since_last_match'] = (min(float(days), REST_CAP_DAYS) if days is not None else None,
                                    int(days is not None))
    for name in ('matches_last_7_days', 'matches_last_14_days'):
        out[name] = (float(rest[name]), 1) if rest.get(name) is not None else (None, 0)
    km = rest.get('travel_km')
    out['travel_100km'] = (float(km) / 100 if km is not None else None, int(km is not None))
    trip = rest.get('european_away_within_days')
    out['european_away_trip'] = (float(bool(trip)), 1) if trip is not None else (None, 0)
    dominance = team.get('dominance') or {}
    for name in ('dominance', 'xpts_minus_points'):
        out[name] = _vn(dominance.get(name))
    return out


def match_values(match: dict) -> dict:
    """{feature: (value, n)} of every match feature from FotmobFeaturesV2.match's 'match' block."""
    context = (match or {}).get('context') or {}
    referee = context.get('referee') or {}
    out: dict[str, tuple[float | None, int]] = {}
    for name, source in (('referee_home_win_vs_competition', 'home_win_share'),
                         ('referee_goals_vs_competition', 'goals_per_match'),
                         ('referee_cards_vs_competition', 'cards_per_match'),
                         ('referee_penalties_vs_competition', 'penalties_per_match')):
        entry = referee.get(source) or {}
        value, prior = entry.get('value'), entry.get('competition_rate')
        out[name] = ((float(value) - float(prior), 1) if value is not None and prior is not None else (None, 0))
    surface = context.get('artificial_surface')
    out['artificial_surface'] = (float(surface), 1) if surface is not None else (None, 0)
    out['home_attendance_share'] = _vn(context.get('home_attendance_share'))
    return out


def row_values(v2, league: str, home: str, away: str, day, referee: str | None, families=None) -> dict | None:
    """Every feature of one research row (both sides and the match), or None when either side is stale or the
    league is not a domestic registry league (LIVE_LEAGUES; offline studies pass only the eight of LEAGUES). ``families``
    limits the builder's families (None: all switched on); a family left out gives missing values, never zeros."""
    if league not in LIVE_LEAGUES:
        return None
    kw = {} if families is None else {'families': families}
    out = v2.match(home, away, league, rx.cutoff(day), referee=referee, **kw)
    h, a = side_values(out['home']), side_values(out['away'])
    if h is None or a is None:
        return None
    return {'home': h, 'away': a, 'match': match_values(out['match'])}


def candidate_features(values, s: dict) -> list:
    """Per row: (home {name: (value, n)}, away {...}, match {...}) for the candidate's features when every one is
    present on both sides (n >= 1 for windowed values), else None (the candidate is C6 for that match)."""
    out = []
    for v in values:
        if v is None:
            out.append(None)
            continue
        ok = all(v[side][name][0] is not None and (not windowed or v[side][name][1] >= 1)
                 for side in ('home', 'away') for name, _, windowed in s['side'])
        ok = ok and all(v['match'][name][0] is not None for name, _ in s['match'])
        out.append(({n: v['home'][n] for n, _, _ in s['side']}, {n: v['away'][n] for n, _, _ in s['side']},
                    {n: v['match'][n] for n, _ in s['match']}) if ok else None)
    return out


def eligible(feature, s: dict) -> bool:
    """A fit row: features present, and n >= MIN_SIDE_MATCHES on every windowed feature on both sides."""
    return feature is not None and all(feature[i][name][1] >= MIN_SIDE_MATCHES
                                       for i in (0, 1) for name, _, windowed in s['side'] if windowed)


# ---------------------------------------------------------------------------
# Transformation and fit
# ---------------------------------------------------------------------------

def scaling(features, rows, s: dict) -> dict:
    """{level feature: (centre, scale)} from `rows` (eligible fit rows; side features pooled over both sides)."""
    out = {}
    for name, kind, _ in s['side']:
        if kind == 'level':
            values = [features[i][side][name][0] for i in rows for side in (0, 1)]
            out[name] = _centre_scale(values)
    for name, kind in s['match']:
        if kind == 'level':
            out[name] = _centre_scale([features[i][2][name][0] for i in rows])
    return out


def _centre_scale(values) -> tuple[float, float]:
    centre = float(np.mean(values)) if values else 0.
    scale = float(np.std(values)) if values else 0.
    return centre, scale if scale > 0 else 1.


def _transform(entry, kind, windowed, scales, name) -> float:
    value, n = entry
    if kind == 'residual':
        return float(value)
    w = n / (n + SHRINK) if windowed else 1.
    centre, scale = scales.get(name, (0., 1.))
    return w * (float(value) - centre) / scale


def vectors(feature, s: dict, scales: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(S_home, S_away, M) transformed."""
    sides = [np.array([_transform(feature[i][n], k, w, scales, n) for n, k, w in s['side']], float) for i in (0, 1)]
    match = np.array([_transform(feature[2][n], k, False, scales, n) for n, k in s['match']], float)
    return sides[0], sides[1], match


def design(rows_vectors) -> np.ndarray:
    """Stacked Poisson design: home rows [S_home, S_away, M, 0], away rows [S_away, S_home, 0, M]."""
    home = [np.concatenate([sh, sa, m, np.zeros_like(m)]) for sh, sa, m in rows_vectors]
    away = [np.concatenate([sa, sh, np.zeros_like(m), m]) for sh, sa, m in rows_vectors]
    return np.vstack(home + away)


def _objective(beta, x, offset, y, prior_sd):
    eta = offset + x @ beta
    return float(y @ eta - np.exp(eta).sum() - (beta @ beta) / (2 * prior_sd ** 2))


def fit(rates, home_goals, away_goals, rows_vectors, s: dict, prior_sd: float) -> dict:
    """Coefficients by penalised Poisson maximum likelihood with C's log rates as offsets (Newton with step halving
    from zero; the objective is concave). Neutral below MIN_MATCHES rows or when the optimiser fails."""
    names = parameters(s)
    rates = np.asarray(rates, float).reshape(-1, 2)
    out = {**{p: 0. for p in names}, 'matches': int(len(rates))}
    if len(rates) < MIN_MATCHES:
        return {**out, 'status': 'warm_up'}
    x = design(rows_vectors)
    if not (np.isfinite(rates).all() and (rates > 0).all() and np.isfinite(x).all()):
        raise ValueError('Fit rows must carry positive goal rates and finite features')
    offset = np.concatenate([np.log(rates[:, 0]), np.log(rates[:, 1])])
    y = np.concatenate([np.asarray(home_goals, float), np.asarray(away_goals, float)])
    beta = np.zeros(len(names))
    value = start = _objective(beta, x, offset, y, prior_sd)
    penalty = np.eye(len(beta)) / prior_sd ** 2
    for _ in range(rx.MAX_ITERATIONS):
        mean = np.exp(offset + x @ beta)
        try:
            step = np.linalg.solve((x * mean[:, None]).T @ x + penalty, x.T @ (y - mean) - beta / prior_sd ** 2)
        except np.linalg.LinAlgError:
            return {**out, 'status': 'optimiser_failed'}
        for _ in range(30):
            trial = _objective(beta + step, x, offset, y, prior_sd)
            if np.isfinite(trial) and trial >= value - 1e-12 * abs(value):
                break
            step = step / 2
        else:
            return {**out, 'status': 'optimiser_failed'}
        beta, value = beta + step, trial
        if np.abs(step).max() < rx.TOLERANCE:
            mean = np.exp(offset + x @ beta)
            se = np.sqrt(np.diag(np.linalg.inv((x * mean[:, None]).T @ x + penalty)))
            return {**dict(zip(names, (float(v) for v in beta))), **{f'se_{p}': float(e) for p, e in zip(names, se)},
                    'matches': int(len(rates)), 'status': 'fitted',
                    'objective_gain_per_match': float((value - start) / len(rates))}
    return {**out, 'status': 'optimiser_failed'}


def adjusted_rates(rates, params, vecs, s: dict) -> list[float]:
    """The candidate's goal rates for one match; neutral parameters return C's rates exactly."""
    home, away = float(rates[0]), float(rates[1])
    if not (np.isfinite(home) and np.isfinite(away) and home > 0 and away > 0):
        raise ValueError('positive goal rates required')
    names = parameters(s)
    beta = np.array([params[p] for p in names], float)
    if not beta.any():
        return [home, away]
    x = design([vecs])
    return [float(np.exp(np.log(home) + x[0] @ beta)), float(np.exp(np.log(away) + x[1] @ beta))]


def walk_forward(research, features, s: dict, windows, fit_end, prior_sd: float):
    """Adjusted rates for every research row and one fit per window holding rows (as research_xg.walk_forward):
    each window's scaling and coefficients read only eligible rows played before min(origin, fit_end)."""
    dates = pd.DatetimeIndex([r['date'] for r in research])
    if len(dates) and not dates.is_monotonic_increasing:
        raise ValueError('Research rows must be sorted by date')
    rates = np.array([r['goal_rates'] for r in research], float).reshape(-1, 2)
    goals = np.array([(r['home_goals'], r['away_goals']) for r in research], float).reshape(-1, 2)
    usable = np.array([eligible(f, s) for f in features], bool)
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
            scales = scaling(features, past, s)
            params = fit(rates[past], goals[past, 0], goals[past, 1],
                         [vectors(features[i], s, scales) for i in past], s, prior_sd)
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
                adjusted[i] = adjusted_rates(rates[i], params, vectors(features[i], s, scales), s)
    return adjusted, fits


def stored_referee(store, league: str, home: str, away: str, day, tolerance_days: int = 1) -> str | None:
    """The referee the store names for a research row's match (the backtest's referee), found by pipeline names and
    a kickoff date within the tolerance; None when the match is not stored."""
    d = pd.Timestamp(day).date()
    options = [m for m in store.league_matches(home, league)
               if m.away_team == away and abs((m.kickoff.date() - d).days) <= tolerance_days and m.detail]
    if not options:
        return None
    best = min(options, key=lambda m: (abs((m.kickoff.date() - d).days), m.match_id))
    return best.detail['venue'].get('referee_name')


def research_values(research, v2, store, families=None) -> list[Any]:
    """row_values for every research row (fixture keys 'league|date|home|away'), in their order."""
    out = []
    for r in research:
        league, day, home, away = r['fixture_key'].split('|')
        referee = stored_referee(store, league, home, away, day) if league in LEAGUES else None
        out.append(row_values(v2, league, home, away, day, referee, families))
    return out
