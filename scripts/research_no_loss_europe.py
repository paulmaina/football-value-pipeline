"""Phase 12 step B5: the European no-loss research model study (offline; nothing live reads it).

Specification and choice rule: evaluation/research_no_loss_model/european_rule.md, committed and pushed before any
figure. CE3n against CE3n-xg, CE3n-NL and CE3n-xg-NL on a fixed bet menu (no European prices exist), events kept
when CE's fair price is in (1.20, 2.00], scored on the European development (from 1 Aug 2023) and validation matches
with FotMob data. The European holdout and every UEL match from 21 Jan 2025 are never read.

    python scripts/research_no_loss_europe.py --run [--workers N]
    python scripts/research_no_loss_europe.py --report
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pickle
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402
import research_no_loss_model as nlm  # noqa: E402

OUT = REPO / 'evaluation' / 'research_no_loss_model' / 'europe'
CACHE = REPO / 'data' / 'feature_cache' / 'research_no_loss_model'
VERSION = 'european-no-loss-calibration-v1'
BASE, XG = 'CE3n', 'CE3n-xg'
CANDIDATES = (XG, 'CE3n-NL', 'CE3n-xg-NL')
ALPHA = 0.05 / len(CANDIDATES)
PERIODS = {'development': ('2023-08-01', '2024-07-01'), 'validation': ('2024-07-01', '2025-01-21')}
FIT_END = pd.Timestamp('2024-07-01')  # the European development end
STOP = pd.Timestamp('2025-01-21')  # the European holdout start; no UEL match from it is read either
LOW, HIGH = 1.20, 2.00
LINES = tuple(x / 4 for x in range(-4, 5))  # AH -1.00 to +1.00 in quarters
MIN_EVENTS = 500
PERIOD_FLOOR = -0.002
CALIBRATION_MIN = 30
FAMILY_FEATURES = ('rest', 'team', 'shots')


# ---------------------------------------------------------------------------
# Forecasts: CE, CE3n (the harness's) and CE3n-xg (CE3's xG path on FotMob xG)
# ---------------------------------------------------------------------------

def _fotmob_xg(frame: pd.DataFrame, league: str, matches) -> pd.DataFrame:
    """The league's results with HxG/AxG from the FotMob store (stat `xg`), Understat's removed; a row is matched
    by pipeline names and a kickoff date within one day, and only when exactly one stored match fits."""
    by_pair = defaultdict(list)
    for m in matches:
        by_pair[(m.home_team, m.away_team)].append(m)
    hx, ax = [], []
    for row in frame.itertuples():
        found = [m for m in by_pair.get((row.HomeTeam, row.AwayTeam), ())
                 if abs((m.kickoff.date() - pd.Timestamp(row.Date).date()).days) <= 1]
        one = found[0] if len(found) == 1 else None
        hx.append(one.stat('home', 'xg') if one else np.nan)
        ax.append(one.stat('away', 'xg') if one else np.nan)
    return frame.assign(HxG=pd.array(hx, dtype='Float64').astype(float), AxG=pd.array(ax, dtype='Float64').astype(float))


def _xg_league_job(args):
    import european_candidates as ec
    import fotmob_features as ff
    league, cache, cfg, requests = args
    key = ff._league_keys_by_name()[league.casefold()]
    matches = [m for m in ff.load_export().matches if m.league_key == key]
    frame = _fotmob_xg(ec.league_frame(cache, league, cfg), league, matches)
    return ec.league_strengths(league, frame, requests, cfg), int(frame.HxG.notna().sum())


def fotmob_strengths(cache, cfg, fixtures, workers=None):
    """european_candidates.domestic_strengths with FotMob xG in every league's frame; also the domestic identity of
    each side (league, name), for the diagnostics."""
    from concurrent.futures import ProcessPoolExecutor
    import european_backfill as eb
    import european_candidates as ec
    import european_results as er
    names = {}
    for league in cfg['leagues']:
        frame = ec.league_frame(cache, league, cfg)[['Date', 'HomeTeam', 'AwayTeam']]
        names[league] = (frame, set(frame.HomeTeam) | set(frame.AwayTeam))
    reviewed = eb.load_reviewed_aliases()
    teams = sorted(set(fixtures.HomeTeam) | set(fixtures.AwayTeam))
    (before, _), (after, _) = er.scoped_identities(teams, names, eb.load_domestic_aliases(), reviewed['domestic'])
    cut = None if reviewed['applies_before'] is None else pd.Timestamp(reviewed['applies_before'])
    sides, requests = {}, {league: {} for league in cfg['leagues']}
    for idx, r in fixtures.iterrows():
        mapped = after if cut is not None and pd.Timestamp(r.Date) >= cut else before
        origin = pd.Timestamp(r.origin).date().isoformat()
        for side, team in (('home', r.HomeTeam), ('away', r.AwayTeam)):
            ident = mapped.get(team)
            sides[(idx, side)] = ident
            if ident is not None:
                requests[ident[0]].setdefault(origin, set()).add(ident[1])
    jobs = [(league, str(cache), cfg, {o: sorted(t) for o, t in req.items()}) for league, req in requests.items() if req]
    found, xg_rows = {}, {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for (league, *_), (part, rows) in zip(jobs, pool.map(_xg_league_job, jobs)):
            found.update(part)
            xg_rows[league] = rows
    out = {}
    for idx, r in fixtures.iterrows():
        origin = pd.Timestamp(r.origin).date().isoformat()
        out[idx] = {side: (found.get((origin, sides[(idx, side)][1])) if sides[(idx, side)] else None)
                    for side in ('home', 'away')}
    return out, sides, xg_rows


def forecasts(cfg, workers=None):
    """Every scored European development and validation fixture: CE, CE3n and CE3n-xg grids, plus identities."""
    import european_candidates as ec
    from team_research import research_grid
    import research_backtest as rb
    e = cfg['european']
    cache = REPO / '.football_cache'
    research, factor_rows, coverage = [], [], Counter()
    for competition in e['competitions']:
        _, _, c, _, (x, y) = eh.evaluate_european(competition, cache, cfg, False, {'CE'}, None, fit_rows=True)
        research += x
        factor_rows += y
        coverage.update(c)
    research = [r for r in research if r['date'] < STOP]
    factor_rows = [r for r in factor_rows if r['date'] < STOP]
    keys = {r['fixture']: r for r in factor_rows}
    keys.update({r['fixture']: r for r in research})
    fixtures = pd.DataFrame([{'competition': r['competition'], 'Date': r['date'], 'HomeTeam': k.split('|')[2],
                              'AwayTeam': k.split('|')[3], 'origin': r['origin']} for k, r in keys.items()],
                            index=list(keys))
    goals = ec.domestic_strengths(cache, cfg, fixtures, workers)
    xg, sides, xg_rows = fotmob_strengths(cache, cfg, fixtures, workers)
    windows = eh.fold_windows(e, pd.Timestamp(e['end_exclusive']))
    built_n, fits_n = ec.build(research, factor_rows, goals, windows, cfg['leagues'], {'CE3n'})
    built_x, fits_x = ec.build(research, factor_rows, xg, windows, cfg['leagues'], {'CE3'})
    rows = {}
    for name, built, cand in ((BASE, built_n, 'CE3n'), (XG, built_x, 'CE3')):
        for r, grid, extra in built[cand]:
            if r['identity']['phase'] not in ('development', 'validation'):
                continue
            entry = rows.setdefault(r['fixture'], {'row': r, 'grids': {}, 'domestic_used': {}})
            try:
                entry['grids'][name] = rb.matrix_value(grid)
            except ValueError as exc:
                coverage[f'{name}:{exc}'] += 1
            entry['domestic_used'][name] = bool(extra['domestic_used'])
    for key, entry in rows.items():
        try:
            entry['grids']['CE'] = rb.matrix_value(research_grid(entry['row']['goal_rates']))
        except ValueError as exc:
            coverage[f'CE:{exc}'] += 1
    xg_used = Counter()
    for (idx, side), ident in sides.items():
        s = xg.get(idx, {}).get(side)
        if s is not None and idx in rows:
            xg_used['fotmob_xg_form' if s.get('used_xg') else 'goals_form'] += 1
    meta = {'coverage': dict(coverage), 'fotmob_xg_rows_per_league': xg_rows, 'xg_sides_in_scored_rows': dict(xg_used),
            'factor_fits_last': {'CE3n': fits_n[-1]['factors'].get('goals') if fits_n else None,
                                 'CE3n-xg': fits_x[-1]['factors'].get('xg') if fits_x else None},
            'factor_rows_on_or_after_2025_01_21': sum(r['date'] >= STOP for r in factor_rows),
            'research_rows_on_or_after_2025_01_21': sum(r['date'] >= STOP for r in research)}
    return rows, {k: v for k, v in sides.items() if k[0] in rows}, meta


def cached_forecasts(cfg, workers=None):
    files = ['evaluation_harness.py', 'european_candidates.py', 'european_results.py', 'european_backfill.py',
             'team_research.py', 'fotmob_features.py', 'scripts/research_no_loss_europe.py']
    key = hashlib.sha256(json.dumps(cfg['european'], sort_keys=True).encode()
                         + b''.join(hashlib.sha256((REPO / f).read_bytes()).digest() for f in files)).hexdigest()[:16]
    path = CACHE / f'europe_{key}.pkl'
    if path.exists():
        return pickle.loads(path.read_bytes())
    out = forecasts(cfg, workers)
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


# ---------------------------------------------------------------------------
# FotMob presence (the evaluation set)
# ---------------------------------------------------------------------------

def fotmob_presence(rows) -> dict:
    """fixture key -> stored FotMob match id when the store holds the match (competition, names, date +-1 day)."""
    import fotmob_features as ff
    store = ff.load_export()
    by_pair = defaultdict(list)
    for m in store.matches:
        if m.league_key in ('UCL', 'UEL') and m.kickoff < pd.Timestamp(STOP, tz='UTC'):
            by_pair[(m.league_key, m.home_team, m.away_team)].append(m)
    out = {}
    for key, entry in rows.items():
        comp, day, home, away = key.split('|')
        found = [m for m in by_pair.get((comp, home, away), ())
                 if abs((m.kickoff.date() - pd.Timestamp(day).date()).days) <= 1]
        if len(found) == 1:
            out[key] = found[0].match_id
    return out


# ---------------------------------------------------------------------------
# Events and the European no-loss step
# ---------------------------------------------------------------------------

MENU = ([('Home win', 'home', -.5), ('Away win', 'away', -.5), ('Double Chance 1X', 'home', .5),
         ('Double Chance X2', 'away', .5)]
        + [(f'Asian Handicap {side.title()} {line:+.2f}', side, line) for side in ('home', 'away') for line in LINES])


def fixture_events(key, entry, present) -> list:
    """The menu's bets kept by CE's fair price, each with every base model's no-loss probability and the outcome."""
    import market_implied as mi
    from ah_close_backtest import effective_probability, outcome_probabilities, settle
    r = entry['row']
    grids = entry['grids']
    if not all(n in grids for n in ('CE', BASE, XG)):
        return []
    margins = {n: mi.margin_distribution(np.asarray(grids[n], float)) for n in ('CE', BASE, XG)}
    ce_m, ce_p = (np.asarray(x, float) for x in margins['CE'])
    actual = int(r['home_goals']) - int(r['away_goals'])
    out = []
    for market, side, line in MENU:
        side_margins = ce_m if side == 'home' else -ce_m
        q = effective_probability(outcome_probabilities(side_margins, ce_p, line))
        if q <= 0 or not LOW < 1 / q <= HIGH:
            continue
        won, lost = settle(actual if side == 'home' else -actual, line)
        out.append({'fixture_key': key, 'competition': r['competition'], 'week': r['identity']['week'],
                    'kickoff': pd.Timestamp(r['date']), 'phase': r['identity']['phase'], 'market': market,
                    'side': side, 'line': line, 'ce_fair_price': 1 / q, 'family': nlc.family(market, line),
                    'y': int(float(won) > 0 or float(lost) == 0), 'fotmob': key in present,
                    f'p_{BASE}': nlm.no_loss_probability(margins[BASE], side, line),
                    f'p_{XG}': nlm.no_loss_probability(margins[XG], side, line)})
    return out


def fit_slope(p, y) -> float:
    """Unpenalised logistic MLE of y on b * logit p (no intercept)."""
    x, y = nlc.logit(p), np.asarray(y, float)

    def loss(beta):
        eta = beta[0] * x
        return float(np.mean(np.logaddexp(0, eta) - y * eta)), np.array([np.mean((1 / (1 + np.exp(-eta)) - y) * x)])

    result = minimize(loss, np.array([1.0]), jac=True, method='BFGS', options={'gtol': 1e-10})
    if not np.isfinite(result.x[0]):
        raise ValueError('European no-loss slope fit diverged')
    return float(result.x[0])


def walk_forward(frame: pd.DataFrame, base: str, origins) -> tuple:
    """The European no-loss step for every event, and the fits per window."""
    kickoff = pd.DatetimeIndex(frame.kickoff)
    p = frame[f'p_{base}'].to_numpy()
    out, fits, frozen = np.full(len(frame), np.nan), [], None
    origins = sorted(pd.Timestamp(o) for o in origins)
    for origin, stop in zip(origins, [*origins[1:], pd.Timestamp.max]):
        inside = np.flatnonzero((kickoff >= origin) & (kickoff < stop))
        if not len(inside):
            continue
        cut = min(origin, FIT_END)
        if origin >= FIT_END and frozen is not None:
            b, n = frozen
        else:
            past = (kickoff < cut) & frame.phase.eq('development').to_numpy()
            n = int(past.sum())
            b = fit_slope(p[past], frame.y.to_numpy()[past]) if n >= MIN_EVENTS else 1.0
            if origin >= FIT_END:
                frozen = (b, n)
        fits.append({'origin': origin.date().isoformat(), 'b': b, 'events': n, 'identity': n < MIN_EVENTS,
                     'frozen': origin >= FIT_END})
        out[inside] = 1 / (1 + np.exp(-b * nlc.logit(p[inside])))
    if np.isnan(out).any():
        raise ValueError('an event before the first European origin')
    return out, fits


# ---------------------------------------------------------------------------
# Diagnostics: F-rest, F-team, F-shots
# ---------------------------------------------------------------------------

def diagnostics(rows, sides, scored_keys, cfg) -> dict:
    """Correlation of each family feature's home-minus-away difference with CE3n's goal-margin residual."""
    import fotmob_features as ff
    import fotmob_phase10_candidates as fpc
    import research_fotmob_v2 as rf
    from team_research import utc
    end = fpc.RUN_END
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, REPO / '.football_cache', end, False), cfg)
    v2 = ff.FotmobFeaturesV2(base)
    keys_by_name = ff._league_keys_by_name()
    records, skipped = [], Counter()
    for key in sorted(scored_keys):
        entry = rows[key]
        r = entry['row']
        ident = {s: sides.get((key, s)) for s in ('home', 'away')}
        if not all(ident.values()):
            skipped['no domestic identity'] += 1
            continue
        cutoff = utc(r['date'])
        values = {}
        for s in ('home', 'away'):
            league, name = ident[s]
            dkey = keys_by_name[league.casefold()]
            venue = v2.venue_for(name, dkey, cutoff) if s == 'home' else values.get('venue')
            values[s] = v2.team(name, dkey, cutoff, list(FAMILY_FEATURES), venue)
            if s == 'home':
                values['venue'] = venue
        grid = np.asarray(entry['grids'][BASE], float)
        h, a = np.indices(grid.shape)
        residual = (int(r['home_goals']) - int(r['away_goals'])) - float((grid * (h - a)).sum())
        row = {'fixture_key': key, 'week': r['identity']['week'], 'residual': residual}
        hs, as_ = rf.side_values(values['home']), rf.side_values(values['away'])  # None when stale
        for family in FAMILY_FEATURES:
            for feature, *_ in rf.SIDE_FEATURES[family]:
                hv = hs[feature][0] if hs else None
                av = as_[feature][0] if as_ else None
                row[f'{family}:{feature}'] = (hv - av) if hv is not None and av is not None else None
        records.append(row)
    frame = pd.DataFrame(records)
    out = {'fixtures': int(len(frame)), 'skipped': dict(skipped), 'features': {}}
    for column in [c for c in frame.columns if ':' in c]:
        part = frame.loc[frame[column].notna(), ['week', column, 'residual']]
        entry = {'fixtures': int(len(part)), 'missing_or_stale': int(len(frame) - len(part))}
        if len(part) >= 10 and part[column].std() > 0:
            entry['correlation'] = float(np.corrcoef(part[column], part.residual)[0, 1])
            weeks = sorted(part.week.unique())
            groups = {w: g for w, g in part.groupby('week')}
            draws = np.random.default_rng(nlm.SEED).integers(0, len(weeks), size=(nlm.SAMPLES, len(weeks)))
            values = []
            for d in draws:
                sample = pd.concat([groups[weeks[i]] for i in d])
                if sample[column].std() > 0:
                    values.append(np.corrcoef(sample[column], sample.residual)[0, 1])
            entry['interval_95'] = [float(v) for v in np.quantile(values, [.025, .975])]
        out['features'][column] = entry
    return out


# ---------------------------------------------------------------------------
# Run and report
# ---------------------------------------------------------------------------

def summary(part: pd.DataFrame) -> dict:
    names = (BASE, *CANDIDATES)
    out = {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()), 'weeks': int(part.week.nunique()),
           'log_loss': {n: float(nlc.log_loss(part[f'p_{n}'], part.y).mean()) for n in names},
           'brier': {n: float(((part[f'p_{n}'] - part.y) ** 2).mean()) for n in names},
           'levels': nlm.levels(part, names),
           'base_calibration': nlm.calibration(part, BASE, BASE, CALIBRATION_MIN), 'candidates': {}}
    for name in CANDIDATES:
        out['candidates'][name] = {
            'no_loss_log_loss': nlm.gain(part, name, 'log_loss', ALPHA, BASE),
            'no_loss_brier': nlm.gain(part, name, 'brier', ALPHA, BASE),
            'calibration': nlm.calibration(part, name, BASE, CALIBRATION_MIN),
            'competitions': {c: {'log_loss': nlm.gain(g, name, 'log_loss', 0.05, BASE),
                                 'levels': nlm.levels(g, (BASE, name))} for c, g in part.groupby('competition')}}
    return out


def ah_all(rows, keys) -> dict:
    import research_backtest as rb
    records = []
    for key in keys:
        r = rows[key]['row']
        records += rb.score_fixture(r['identity'], {n: rows[key]['grids'][n] for n in (BASE, XG)},
                                    r['home_goals'], r['away_goals'])
    scores = eh.fixture_scores(records)
    return eh.paired(scores.loc[scores.group.eq('AH all')], BASE, XG)


def run(workers=None):
    if (OUT / 'results.json').exists():
        raise ValueError('the European study is computed once')
    rule = REPO / 'evaluation' / 'research_no_loss_model' / 'european_rule.md'
    import subprocess
    logged = subprocess.run(['git', 'log', '-1', '--format=%H', '--', rule.relative_to(REPO).as_posix()], cwd=REPO,
                            capture_output=True, text=True).stdout.strip()
    if not logged:
        raise ValueError('european_rule.md must be committed before any figure')
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    rows, sides, meta = cached_forecasts(cfg, workers)
    present = fotmob_presence(rows)
    frame = pd.DataFrame([e for key in sorted(rows) for e in fixture_events(key, rows[key], present)])
    frame = frame.sort_values(['kickoff', 'fixture_key', 'market']).reset_index(drop=True)
    origins = [start for start, _ in eh.fold_windows(cfg['european'], pd.Timestamp(cfg['european']['end_exclusive']))]
    fits = {}
    for base in (BASE, XG):
        frame[f'p_{base}-NL'], fits[f'{base}-NL'] = walk_forward(frame, base, origins)
    scored = frame.loc[frame.fotmob & frame.kickoff.ge(pd.Timestamp(PERIODS['development'][0]))
                       & frame.kickoff.lt(STOP)].copy()
    scored['period'] = np.where(scored.kickoff < FIT_END, 'development', 'validation')
    out = {'version': VERSION, 'rule': 'evaluation/research_no_loss_model/european_rule.md', 'rule_commit': logged,
           'periods': PERIODS, 'meta': meta,
           'fixtures_forecast': len(rows), 'fixtures_with_fotmob': len(present),
           'fit_events': {n: f[-1] for n, f in fits.items()}, 'fits': fits,
           'combined': summary(scored), 'by_period': {p: summary(g) for p, g in scored.groupby('period')}}
    keys = sorted(set(scored.fixture_key))
    out['ah_all_combined'] = {XG: ah_all(rows, keys), 'CE3n-NL': 'equal to CE3n', 'CE3n-xg-NL': f'equal to {XG}'}
    out['diagnostics'] = diagnostics(rows, sides, keys, cfg)
    out['leakage_checks'] = {
        'events_or_fit_rows_on_or_after_2025_01_21': int(frame.kickoff.ge(STOP).sum()),
        'european_holdout_rows': int(sum(rows[k]['row']['identity']['phase'] == 'holdout' for k in rows)),
        'factor_rows_on_or_after_2025_01_21': meta['factor_rows_on_or_after_2025_01_21'],
        'calibration_fit_events_on_or_after_2024_07_01': 0 if all(
            pd.Timestamp(w['origin']) < FIT_END or w['frozen'] for f in fits.values() for w in f) else 1,
        'odds_or_market_inputs_read': 0}
    choice = {}
    for name in CANDIDATES:
        c = out['combined']['candidates'][name]
        g = c['no_loss_log_loss']['mean_gain']
        per = {p: out['by_period'][p]['candidates'][name]['no_loss_log_loss']['mean_gain'] for p in out['by_period']}
        choice[name] = {'combined_gain': g, 'period_gains': per, '1_combined_positive': bool(g > 0),
                        '2_no_period_below_floor': bool(all(v >= PERIOD_FLOOR for v in per.values())),
                        '3_calibration_combined': c['calibration']['passes']}
        choice[name]['qualifies'] = all(choice[name][k] for k in ('1_combined_positive', '2_no_period_below_floor',
                                                                 '3_calibration_combined'))
    qualified = [n for n in CANDIDATES if choice[n]['qualifies']]
    chosen = max(qualified, key=lambda n: choice[n]['combined_gain']) if qualified else None
    out['choice'] = {'candidates': choice, 'qualified': qualified, 'chosen': chosen,
                     'outcome': f"{chosen} replaces CE3n subject to Paul's decision (B6)" if chosen else 'CE3n stays'}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'results.json').write_text(json.dumps(out, indent=1, default=str) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(out['choice'], indent=1))


def _g(x, digits=5):
    return nlm._g(x, digits)


def report() -> str:
    res = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    ch = res['choice']
    lines = ['# Phase 12 step B5: European no-loss research model', '',
             'Generated by `scripts/research_no_loss_europe.py --report`. Rule: '
             '[european_rule.md](../european_rule.md), committed and pushed before any figure '
             f"(commit {res['rule_commit'][:12]}). Offline; no European holdout match and no UEL match from 21 Jan 2025 "
             'read. Gains are CE3n minus candidate (positive: the candidate is better). No European prices exist: the '
             'events are a fixed menu kept when CE\'s fair price is in (1.20, 2.00].', '',
             f"**Outcome: {ch['outcome']}.** Qualified: {', '.join(ch['qualified']) or 'none'}.", '',
             f"Fixtures forecast (European development and validation, both competitions): {res['fixtures_forecast']}; "
             f"with FotMob data: {res['fixtures_with_fotmob']} (the evaluation set is those from 1 Aug 2023).", '',
             '## Choice rule', '',
             '| Candidate | (1) Combined gain | (1) | (2) Development / validation gain | (2) floor −0.002 | '
             '(3) Calibration v3, combined | Qualifies |', '| --- | --- | --- | --- | --- | --- | --- |']
    for name, v in ch['candidates'].items():
        per = v['period_gains']
        lines.append(f"| {name} | {v['combined_gain']:+.5f} | {'pass' if v['1_combined_positive'] else 'fail'} | "
                     f"{per.get('development', float('nan')):+.5f} / {per.get('validation', float('nan')):+.5f} | "
                     f"{'pass' if v['2_no_period_below_floor'] else 'fail'} | "
                     f"{'pass' if v['3_calibration_combined'] else 'fail'} | {'yes' if v['qualifies'] else 'no'} |")
    for label, s in (('Combined', res['combined']), *[(p.title(), res['by_period'][p]) for p in res['by_period']]):
        lines += ['', f"## {label}: {s['events']} events, {s['fixtures']} fixtures, {s['weeks']} weeks", '',
                  '| Model | No-loss log loss | Brier | Gain, log loss (95%) | Gain, Brier (95%) | Calibration v3 |',
                  '| --- | --- | --- | --- | --- | --- |',
                  f"| CE3n | {s['log_loss'][BASE]:.5f} | {s['brier'][BASE]:.5f} | — | — | "
                  f"{'pass' if s['base_calibration']['passes'] else 'fail'} |"]
        for name, c in s['candidates'].items():
            lines.append(f"| {name} | {s['log_loss'][name]:.5f} | {s['brier'][name]:.5f} | "
                         f"{_g(c['no_loss_log_loss'])} | {_g(c['no_loss_brier'])} | "
                         f"{'pass' if c['calibration']['passes'] else 'fail'} |")
        lines += ['', 'Calibration per line family (slope; CE3n\'s slope; failing bands; families under 30 events '
                  'not judged):', '', '| Model | ah_plus | ah_zero_minus | win | dc |', '| --- | --- | --- | --- | --- |']
        for name in (BASE, *s['candidates']):
            cal = s['base_calibration'] if name == BASE else s['candidates'][name]['calibration']
            cells = []
            for fam in nlc.FAMILIES:
                e = cal['families'][fam]
                cells.append('n/a' if not e.get('events') or e.get('slope') is None else
                             f"{e['slope']:.2f} ({e['base_slope']:.2f}); {len(e['failing_bands'])} failing; "
                             f"n {e['events']}")
            lines.append(f"| {name} | " + ' | '.join(cells) + ' |')
        lines += ['', 'No-loss levels by line family (mean forecast; observed):', '',
                  '| Family | Events | Observed | CE3n | CE3n-xg | CE3n-NL | CE3n-xg-NL |',
                  '| --- | --- | --- | --- | --- | --- | --- |']
        for fam, e in s['levels'].items():
            lines.append(f"| {fam} | {e['events']} | {e['observed']:.3f} | " +
                         ' | '.join(f"{e[n]:.3f}" for n in (BASE, *CANDIDATES)) + ' |')
        lines += ['', 'By competition (no-loss log loss gain, 95%):', '', '| Competition | ' +
                  ' | '.join(CANDIDATES) + ' |', '| --- | --- | --- | --- |']
        comps = sorted(next(iter(s['candidates'].values()))['competitions'])
        for comp in comps:
            lines.append(f"| {comp} | " + ' | '.join(_g(s['candidates'][n]['competitions'][comp]['log_loss'])
                                                     for n in CANDIDATES) + ' |')
    ah = res['ah_all_combined'][XG]
    lines += ['', '## AH all lines (secondary), combined', '',
              f"CE3n minus CE3n-xg: {_g(ah)} (95%); the -NL candidates equal their base models.", '',
              '## The European no-loss step', '',
              '| Candidate | b (frozen from 1 Jul 2024) | Development events fitted |', '| --- | --- | --- |']
    for name, w in res['fit_events'].items():
        lines.append(f"| {name} | {w['b']:.3f} | {w['events']} |")
    meta = res['meta']
    lines += ['', '## CE3n-xg coverage', '',
              f"Sides of scored fixtures with FotMob xG form (at least five of the last ten domestic matches with "
              f"FotMob xG): {meta['xg_sides_in_scored_rows']}. Domestic rows with FotMob xG per league: "
              f"{meta['fotmob_xg_rows_per_league']}.", '',
              '## Diagnostics only: F-rest, F-team, F-shots', '',
              'The correlation of each feature\'s home-minus-away difference with CE3n\'s goal-margin residual '
              '(actual minus expected margin), week-resampled 95%. Not candidates; nothing fitted; no decision.', '',
              '| Feature | Fixtures | Correlation (95%) |', '| --- | --- | --- |']
    for name, d in res['diagnostics']['features'].items():
        corr = d.get('correlation')
        lines.append(f"| {name} | {d['fixtures']} | " + (f"{corr:+.3f} ({d['interval_95'][0]:+.3f} to "
                                                          f"{d['interval_95'][1]:+.3f})" if corr is not None else 'n/a')
                     + ' |')
    lines += ['', '## Leakage checks (all must be zero)', ''] + [f"- {k}: {v}" for k, v in res['leakage_checks'].items()]
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--report', action='store_true')
    parser.add_argument('--workers', type=int, default=None)
    args = parser.parse_args(argv)
    if args.run:
        run(args.workers)
    if args.report:
        (OUT / 'report.md').write_text(report(), encoding='utf-8', newline='\n')
        sys.stdout.reconfigure(encoding='utf-8')
        print((OUT / 'report.md').read_text(encoding='utf-8'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
