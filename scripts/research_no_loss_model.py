"""Phase 12 steps B2: the domestic no-loss research model study (offline; nothing live reads it).

Specification and choice rule: evaluation/research_no_loss_model/domestic_rule.md, committed before any figure.
Candidates C6, C6-NL, C6F2xg and C6F2xg-NL on every bet the research list can make (step A3's support ladder, odds
(1.20, 2.00]), scored by no-loss log loss and Brier per event, with calibration per line family against C6.

The research rows, C6's walk-forward fits, the FotMob v2 features and C6F2-xg's walk-forward fits are Phase 10 step
4's, unchanged (scripts/fotmob_phase10_candidates.py: run end 16 Jan 2026, holdouts never read). The bets and their
prices come from the locked master backtest's fixtures (scripts/research_no_loss_support.py --stage build), joined
by fixture key; prices only decide which bets are events.

    python scripts/research_no_loss_model.py --fixtures FIXTURES.pkl --period development
    python scripts/research_no_loss_model.py --fixtures FIXTURES.pkl --period validation   # once, after development
    python scripts/research_no_loss_model.py --report

Step B7 (evaluation/research_no_loss_model/level_rule.md): the level-only variants C6-NL0 and C6F2xg-NL0 on the same
events and base models, with `--level` (level_development.json, then level_validation.json once, level_report.md).
Step B8.4 (evaluation/declarations/c6_nl0_c6s2_forward_holdout.json): `--holdout` scores C6-NL0 and C6S2 on the
first forward holdout once (forward_holdout/, evaluation/forward_holdout_ledger.json).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import fotmob_features as ff  # noqa: E402
import fotmob_phase10_candidates as fpc  # noqa: E402
import research_fotmob_v2 as rf  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402
import research_no_loss_support as sup  # noqa: E402

OUT = REPO / 'evaluation' / 'research_no_loss_model'
CACHE = REPO / 'data' / 'feature_cache' / 'research_no_loss_model'
SPLITS = fpc.SPLITS  # development 1 Aug 2023 - 30 Jun 2025, validation 1 Jul 2025 - 15 Jan 2026
FIT_END = pd.Timestamp('2025-07-01')
XG = 'C6F2xg'
CANDIDATES = ('C6-NL', XG, f'{XG}-NL')
ALPHA = 0.05 / len(CANDIDATES)
SAMPLES, SEED = 2000, 136
BAND_MIN, BAND_GAP = 30, 0.05
SLOPE_LOW, SLOPE_HIGH = 0.90, 1.10


# ---------------------------------------------------------------------------
# Base models (Phase 10 step 4's machinery, unchanged)
# ---------------------------------------------------------------------------

def base_models(workers=None):
    """C6 and C6F2xg margin distributions per fixture, AH-all fixture scores, feature coverage and leakage checks."""
    cfg, end = fpc.run_config()
    records, calib, research = fpc.harness_rows(cfg, workers)
    research, low, windows = eh.c6_walk_forward(research, cfg, end)
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, REPO / '.football_cache', end, False), cfg)
    v2 = ff.FotmobFeaturesV2(base)
    recorder = fpc.Recorder(v2)
    values = rf.research_values(research, recorder, base.store)
    s = rf.spec(['xg'])
    features = rf.candidate_features(values, s)
    adjusted, fits = rf.walk_forward(research, features, s, eh.fold_windows(cfg, end), pd.Timestamp(cfg[rf.FIT_END]),
                                     rf.PRIOR_SD)
    r6, _, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, fpc.KEEP)
    rc, _, xg_margins, coverage = fpc.candidate_rows(research, low, windows, adjusted, features, XG)
    c6_margins = fpc.c6_margins(research, low, windows)
    scores = eh.fixture_scores([*records, *r6, *rc])
    ah = scores.loc[scores.group.eq('AH all') & scores.candidate.isin(['C6', XG])]
    fresh = {r['identity']['fixture_key']: features[i] is not None for i, r in enumerate(research)}
    fh = pd.Timestamp(cfg['forward_holdout']['start']).date()
    store = base.store
    leakage = {
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= fpc.RUN_END for r in research),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= pd.Timestamp(fpc.RUN_END, tz='UTC') for m in store.matches),
        'stored_holdout_matches_read': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                           for m in store.matches),
        'stored_matches_from_forward_holdouts': sum(m.kickoff.date() >= fh for m in store.matches),
        'stored_european_holdout_matches_read': sum(fpc.in_european_holdout(m, cfg) for m in store.matches),
        'xg_fits_reading_rows_on_or_after_fit_end': sum(x['fit_rows_last_date'] is not None
                                                        and x['fit_rows_last_date'] >= cfg[rf.FIT_END] for x in fits),
    }
    last_fit = fits[-1] if fits else None
    return {'C6': c6_margins, XG: xg_margins}, ah, fresh, dict(coverage), leakage, last_fit, cfg, end


def _cache_bytes(path: Path) -> bytes:
    """A file's bytes for the cache key; a JSON config without its free-text `note`, which no computation reads."""
    if path.suffix == '.json':
        data = json.loads(path.read_text(encoding='utf-8'))
        return json.dumps({k: v for k, v in data.items() if k != 'note'}, sort_keys=True).encode('utf-8')
    return path.read_bytes()


def cached_base(workers=None):
    files = ['evaluation_harness.py', 'research_fotmob_v2.py', 'fotmob_features.py', 'research_low_score_sharpen.py',
             'scripts/fotmob_phase10_candidates.py', 'fotmob_features_v2_config.json']
    key = hashlib.sha256(b''.join(hashlib.sha256(_cache_bytes(REPO / f)).digest() for f in files)).hexdigest()[:16]
    path = CACHE / f'base_{key}.pkl'
    if path.exists():
        return pickle.loads(path.read_bytes())
    out = base_models(workers)
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


def c6s_inputs(workers=None):
    """C6S's blend inputs per scored fixture, from base_models' machinery unchanged (same rows, fits and features):
    C's goal rates (C6 prices them), C6F2xg's adjusted rates, C6's (rho, delta) and slope of the fixture's window, the
    goals, the identity and B1's freshness. Also C6F2xg's development-frozen fit (the live replay's coefficients)."""
    cfg, end = fpc.run_config()
    _, _, research = fpc.harness_rows(cfg, workers)
    research, low, windows = eh.c6_walk_forward(research, cfg, end)
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, REPO / '.football_cache', end, False), cfg)
    recorder = fpc.Recorder(ff.FotmobFeaturesV2(base))
    values = rf.research_values(research, recorder, base.store)
    s = rf.spec(['xg'])
    features = rf.candidate_features(values, s)
    adjusted, fits = rf.walk_forward(research, features, s, eh.fold_windows(cfg, end), pd.Timestamp(cfg[rf.FIT_END]),
                                     rf.PRIOR_SD)
    rows = {}
    for window in windows:
        for i in window['scored']:
            r = research[i]
            rows[r['identity']['fixture_key']] = {
                'identity': r['identity'], 'rates': [float(x) for x in r['goal_rates']],
                'xg_rates': [float(x) for x in adjusted[i]], 'low': low[i], 'slope': window['slope'],
                'goals': (int(r['home_goals']), int(r['away_goals'])), 'fresh': features[i] is not None}
    return {'rows': rows, 'xg_fit': fits[-1] if fits else None, 'late_feature_matches': recorder.late}


def cached_c6s_inputs(workers=None):
    files = ['evaluation_harness.py', 'research_fotmob_v2.py', 'fotmob_features.py', 'research_low_score_sharpen.py',
             'scripts/fotmob_phase10_candidates.py', 'fotmob_features_v2_config.json']
    key = hashlib.sha256(b''.join(hashlib.sha256(_cache_bytes(REPO / f)).digest() for f in files)).hexdigest()[:16]
    path = CACHE / f'c6s_inputs_{key}.pkl'
    if path.exists():
        return pickle.loads(path.read_bytes())
    out = c6s_inputs(workers)
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(out))
    return out


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------

def no_loss_probability(margins, side, line) -> float:
    mass = eh._mass(margins, side, line)
    return float(mass[0] + mass[1] + mass[2])


def events(fixtures, margins, fresh, lines) -> pd.DataFrame:
    """Every bet priced in (1.20, 2.00] on each fixture both base models forecast, with each model's no-loss chance."""
    from ah_close_backtest import settle
    rows = []
    for f in fixtures:
        key = f['fixture_key']
        if f['phase'] == 'holdout' or fpc.phase_of(f['date']) not in SPLITS:
            continue
        if key not in margins['C6'] or key not in margins[XG]:
            continue
        for o in sup.ladder_offers(f, lines):
            if not sup.LOW < o['price'] <= sup.HIGH:
                continue
            won, lost = settle(f['margin'] if o['side'] == 'home' else -f['margin'], o['line'])
            rows.append({'fixture_key': key, 'league': f['league'], 'week': str(f['week']),
                         'kickoff': pd.Timestamp(f['date']), 'phase': fpc.phase_of(f['date']),
                         'market': o['market'], 'side': o['side'], 'line': o['line'], 'price': o['price'],
                         'price_kind': o['kind'], 'family': nlc.family(o['market'], o['line']),
                         'y': int(won * (o['price'] - 1) - lost >= -1e-12), 'fresh_features': bool(fresh.get(key)),
                         'p_C6': no_loss_probability(margins['C6'][key], o['side'], o['line']),
                         f'p_{XG}': no_loss_probability(margins[XG][key], o['side'], o['line'])})
    return pd.DataFrame(rows).sort_values(['kickoff', 'fixture_key', 'market']).reset_index(drop=True)


def calibrate(frame: pd.DataFrame, cfg, end):
    """The -NL candidates: no-loss-calibration-v1 walk-forward on each base model's development events."""
    origins = [start for start, _ in eh.fold_windows(cfg, end)]
    fits = {}
    for base in ('C6', XG):
        part = frame[['kickoff', 'family', f'p_{base}', 'y']].rename(columns={f'p_{base}': 'p'})
        frame[f'p_{base}-NL'], fits[f'{base}-NL'] = nlc.walk_forward(part, origins, FIT_END)
    # domestic_rule.md, fallback: a fixture without fresh features is forecast by C6 exactly, and by C6-NL's step for
    # the -NL candidate (C6F2xg-NL's fits still read every C6F2xg event, stale ones included).
    frame[f'p_{XG}-NL'] = np.where(frame.fresh_features, frame[f'p_{XG}-NL'], frame['p_C6-NL'])
    return frame, fits


# ---------------------------------------------------------------------------
# Measures
# ---------------------------------------------------------------------------

def gain(frame: pd.DataFrame, candidate: str, metric: str, alpha: float = 0.05, base: str = 'C6'):
    """Base minus candidate (positive = candidate better), mean per event, whole weeks resampled."""
    ref = frame[f'p_{base}']
    if metric == 'log_loss':
        per = nlc.log_loss(ref, frame.y) - nlc.log_loss(frame[f'p_{candidate}'], frame.y)
    else:
        per = (ref - frame.y) ** 2 - (frame[f'p_{candidate}'] - frame.y) ** 2
    table = pd.DataFrame({'week': frame.week, 'g': per}).groupby('week').g.agg(['sum', 'count'])
    out = {'events': int(len(frame)), 'weeks': int(len(table)), 'mean_gain': float(per.mean()) if len(per) else None}
    if len(table) >= 2:
        draws = np.random.default_rng(SEED).integers(0, len(table), size=(SAMPLES, len(table)))
        means = table['sum'].to_numpy()[draws].sum(1) / table['count'].to_numpy()[draws].sum(1)
        out['interval_95'] = [float(v) for v in np.quantile(means, [.025, .975])]
        out['interval_bonferroni'] = [float(v) for v in np.quantile(means, [alpha / 2, 1 - alpha / 2])]
    return out


def slope(p, y):
    if len(p) < 2 or len(set(y)) < 2:
        return None
    return nlc.fit(p, y)[1]


def bands(p, y):
    from scipy.stats import norm
    frame = pd.DataFrame({'p': np.asarray(p, float), 'y': np.asarray(y, float)})
    frame['band'] = np.minimum((frame.p * 10).astype(int), 9)
    checked = [g for _, g in frame.groupby('band') if len(g) >= BAND_MIN]
    bar = float(norm.ppf(1 - 0.05 / 2 / max(len(checked), 1)))
    out = []
    for band, g in frame.groupby('band'):
        f, o = float(g.p.mean()), float(g.y.mean())
        z = abs(o - f) / math.sqrt(f * (1 - f) / len(g)) if 0 < f < 1 else None
        out.append({'band_lower': band / 10, 'n': int(len(g)), 'mean_forecast': f, 'observed_rate': o, 'z': z,
                    'bar': bar, 'fails': bool(len(g) >= BAND_MIN and abs(o - f) > BAND_GAP and z is not None
                                              and z > bar)})
    return out


def calibration(frame: pd.DataFrame, candidate: str, base: str = 'C6', min_events: int = 0) -> dict:
    """measure 2: per family, slope in 0.90-1.10 or closer to 1 than C6's on the same events; no failing band."""
    families, passes = {}, True
    for name in nlc.FAMILIES:
        part = frame.loc[frame.family.eq(name)]
        if part.empty:
            families[name] = {'events': 0}
            continue
        b, b6 = slope(part[f'p_{candidate}'], part.y), slope(part[f'p_{base}'], part.y)
        inside = b is not None and SLOPE_LOW <= b <= SLOPE_HIGH
        closer = candidate != base and b is not None and b6 is not None and abs(b - 1) < abs(b6 - 1)
        cand_bands = bands(part[f'p_{candidate}'], part.y)
        failing = [x for x in cand_bands if x['fails']]
        judged = len(part) >= min_events
        ok = bool((inside or closer) and not failing)
        passes &= ok or not judged
        families[name] = {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()),
                          'mean_forecast': float(part[f'p_{candidate}'].mean()), 'base_mean_forecast': float(part[f'p_{base}'].mean()),
                          'observed_rate': float(part.y.mean()), 'slope': b, 'base_slope': b6, 'judged': bool(judged),
                          'slope_passes': bool(inside or closer), 'bands': cand_bands,
                          'failing_bands': failing, 'passes': ok}
    return {'families': families, 'passes': bool(passes)}


def levels(frame: pd.DataFrame, names) -> dict:
    return {fam: {'events': int(len(g)), 'observed': float(g.y.mean()),
                  **{n: float(g[f'p_{n}'].mean()) for n in names}} for fam, g in frame.groupby('family')}


def period_summary(frame: pd.DataFrame, period: str, ah: pd.DataFrame) -> dict:
    part = frame.loc[frame.phase.eq(period)]
    names = ('C6', *CANDIDATES)
    out = {'period': period, 'dates': SPLITS[period], 'events': int(len(part)),
           'fixtures': int(part.fixture_key.nunique()), 'weeks': int(part.week.nunique()),
           'priced_from_m': float(part.price_kind.eq(sup.FROM_M).mean()),
           'fresh_feature_share': float(part.drop_duplicates('fixture_key').fresh_features.mean()),
           'log_loss': {n: float(nlc.log_loss(part[f'p_{n}'], part.y).mean()) for n in names},
           'brier': {n: float(((part[f'p_{n}'] - part.y) ** 2).mean()) for n in names},
           'levels': levels(part, names), 'C6_calibration': calibration(part, 'C6'), 'candidates': {}}
    ah = ah.assign(phase=ah.fixture_key.map(lambda k: fpc.phase_of(k.split('|')[1])))
    ah_part = ah.loc[ah.phase.eq(period) & ah.fixture_key.isin(set(part.fixture_key))]
    ah_xg = eh.paired(ah_part, 'C6', XG)
    for name in CANDIDATES:
        out['candidates'][name] = {
            'no_loss_log_loss': gain(part, name, 'log_loss', ALPHA), 'no_loss_brier': gain(part, name, 'brier', ALPHA),
            'calibration': calibration(part, name),
            'ah_all': ah_xg if name.startswith(XG) else {'note': 'identical to C6 (the step does not touch the grid)',
                                                         'mean_gain': 0.0},
            'leagues': {lg: {'log_loss': gain(g, name, 'log_loss'), 'brier': gain(g, name, 'brier'),
                             'levels': levels(g, ('C6', name))}
                        for lg, g in part.groupby('league')}}
    return out


def verdicts(dev: dict, val: dict | None) -> dict:
    out = {}
    for name in CANDIDATES:
        d = dev['candidates'][name]
        low = (d['no_loss_log_loss'].get('interval_bonferroni') or [None])[0]
        one = bool(d['no_loss_log_loss']['mean_gain'] > 0 and low is not None and low > 0)
        three_dev = d['calibration']['passes']
        entry = {'development_gain': d['no_loss_log_loss']['mean_gain'], 'bonferroni_low': low,
                 '1_development_clear': one, '3_calibration_development': three_dev}
        if val is not None:
            v = val['candidates'][name]
            entry.update({'validation_gain': v['no_loss_log_loss']['mean_gain'],
                          '2_validation_not_negative': bool(v['no_loss_log_loss']['mean_gain'] >= 0),
                          '3_calibration_validation': v['calibration']['passes']})
            entry['qualifies'] = bool(one and three_dev and entry['2_validation_not_negative']
                                      and entry['3_calibration_validation'])
        out[name] = entry
    if val is None:
        return {'candidates': out}
    qualified = [n for n in CANDIDATES if out[n]['qualifies']]
    chosen = max(qualified, key=lambda n: out[n]['development_gain']) if qualified else None
    return {'candidates': out, 'qualified': qualified, 'chosen': chosen,
            'outcome': f'{chosen} replaces C6 subject to Paul\'s decision (B3)' if chosen else 'C6 stays'}


# ---------------------------------------------------------------------------
# Live parity: staleness at the forecast run
# ---------------------------------------------------------------------------

def live_staleness(root: Path = REPO / 'football_output_v2', start='2026-11-14') -> dict:
    """For every saved live run since `start`: both sides of each domestic fixture checked by the builder's
    staleness rule, with the store restricted to records collected before the run's clock."""
    import performance_tracking as pt
    index = json.loads((REPO / 'fotmob_collector' / 'data' / 'index.json').read_text(encoding='utf-8'))['fixtures']
    collected = {v['fixture_id']: pd.Timestamp(v.get('collected_at_utc')) for v in index.values()
                 if v.get('collected_at_utc')}
    full = ff.load_export()
    keys = ff._league_keys_by_name()
    histories = {}
    runs, totals, reasons, ages = [], Counter(), Counter(), []
    for meta, predictions, _ in pt.snapshots(root):
        clock = pd.Timestamp(meta['generated_at_utc'])
        if clock < pd.Timestamp(start, tz='UTC'):
            continue
        store = ff.FotmobStore([m for m in full.matches if m.match_id in collected
                                and collected[m.match_id] < clock], full.summary)
        domestic = [p for p in predictions if keys.get(str(p.get('league') or '').casefold()) in rf.LEAGUES]
        seen, fresh = set(), 0
        for p in domestic:
            key = keys[str(p['league']).casefold()]
            # the forecast's own model names (the pipeline names the history and the alias file use), as the live
            # Heads-up reads them; the display names only when a run has none
            home = p.get('model_home_team') or p['home_team']
            away = p.get('model_away_team') or p['away_team']
            fixture = (key, home, away, p['kickoff_utc'])
            if fixture in seen:
                continue
            seen.add(fixture)
            day = (key, clock.date())  # the history as the run's day saw it
            if day not in histories:
                histories[day] = ff.training_history(key, clock)
            features = ff.FotmobFeatures(store, {key: histories[day]})
            both = True
            for team in (home, away):
                check = features.staleness(team, key, clock.to_pydatetime())
                if check['stale']:
                    both = False
                    reasons[check['stale_reason']] += 1
                    for miss in check['missing']:
                        ages.append((clock.date() - pd.Timestamp(miss['date']).date()).days)
            fresh += both
        runs.append({'generated_at_utc': meta['generated_at_utc'], 'fixtures': len(seen), 'both_fresh': fresh})
        totals['fixtures'] += len(seen)
        totals['both_fresh'] += fresh
    ages = pd.Series(ages, dtype=float)
    return {'runs': len(runs), 'fixtures': totals['fixtures'], 'both_fresh': totals['both_fresh'],
            'both_fresh_share': totals['both_fresh'] / totals['fixtures'] if totals['fixtures'] else None,
            'stale_reasons': dict(reasons),
            'missing_match_age_days': {'n': int(len(ages)), 'median': float(ages.median()) if len(ages) else None,
                                       'within_7_days': int((ages <= 7).sum()), 'older': int((ages > 7).sum())},
            'per_run': runs}


# ---------------------------------------------------------------------------
# Run and report
# ---------------------------------------------------------------------------

def run(period: str, fixtures_path: Path, workers=None):
    if period == 'validation' and not (OUT / 'development.json').exists():
        raise ValueError('development first: validation is computed once, after the development verdicts')
    if period == 'validation' and (OUT / 'validation.json').exists():
        raise ValueError('validation was already computed once')
    margins, ah, fresh, coverage, leakage, last_fit, cfg, end = cached_base(workers)
    fixtures = pickle.loads(fixtures_path.read_bytes())
    if any(f['phase'] == 'holdout' for f in fixtures):
        raise ValueError('holdout rows reached the study')
    lines = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']['lines']
    frame = events(fixtures, margins, fresh, lines)
    frame, fits = calibrate(frame, cfg, end)
    leakage['calibration_fit_events_on_or_after_fit_end'] = sum(
        1 for name in fits for w in fits[name] if not w['frozen'] and pd.Timestamp(w['origin']) > FIT_END)
    summary = period_summary(frame, period, ah)
    summary.update(version=nlc.VERSION, coverage=coverage, leakage_checks=leakage, xg_last_fit=last_fit,
                   calibration_fits={n: [w for w in f if fpc.phase_of(w['origin'][:10]) == period
                                         or (period == 'validation' and w['frozen'])][-1:] for n, f in fits.items()})
    OUT.mkdir(parents=True, exist_ok=True)
    if period == 'development':
        summary['verdicts'] = verdicts(summary, None)
    else:
        dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
        try:
            summary['live_parity'] = live_staleness()
        except Exception as exc:  # recorded, never hidden; the measurement can be rerun on its own (--live-parity)
            summary['live_parity'] = {'error': f'{type(exc).__name__}: {exc}'}
        choice = verdicts(dev, summary)
        (OUT / 'choice.json').write_text(json.dumps(choice, indent=1, default=str) + '\n', encoding='utf-8',
                                         newline='\n')
    (OUT / f'{period}.json').write_text(json.dumps(summary, indent=1, default=str) + '\n', encoding='utf-8',
                                        newline='\n')
    print(json.dumps(summary.get('verdicts') or json.loads((OUT / 'choice.json').read_text()), indent=1))


def _g(x, digits=5):
    if not x or x.get('mean_gain') is None:
        return 'n/a'
    body = f"{x['mean_gain']:+.{digits}f}"
    if x.get('interval_95'):
        body += f" ({x['interval_95'][0]:+.{digits}f} to {x['interval_95'][1]:+.{digits}f})"
    return body


def report() -> str:
    dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
    val = json.loads((OUT / 'validation.json').read_text(encoding='utf-8'))
    choice = json.loads((OUT / 'choice.json').read_text(encoding='utf-8'))
    lines = ['# Phase 12 step B2: domestic no-loss research model', '',
             'Generated by `scripts/research_no_loss_model.py --report`. Rule: [domestic_rule.md](domestic_rule.md), '
             'committed before any figure. Offline; no holdout, forward-holdout or European-holdout match read (run '
             'end 16 Jan 2026). Gains are C6 minus candidate (positive: the candidate is better).', '',
             f"**Outcome: {choice['outcome']}.** Qualified: {', '.join(choice['qualified']) or 'none'}.", '',
             '## Reading the result', '',
             '- Every candidate is better than C6 on no-loss log loss and Brier in both periods. The development '
             'gains are clear of zero at 98.33%; the validation 95% intervals include zero. All fail calibration (3), '
             'so the rule keeps C6.',
             '- C6 itself fails the calibration measure on these events: its family slopes are 0.40 to 0.61 in '
             'development (0.64 to 1.04 on validation). The events are the bets whose Pinnacle price is in (1.20, 2.00], so they are chosen by the '
             'market, and the spread of the model around a market-chosen set is wider than the outcomes support. That '
             'reading is an interpretation; the figures are below.',
             '- The calibration step fixes the level (the C6-NL forecast is within 1.5 points of the observed rate in every family in '
             'both periods) but not the slope rule. In development it is judged over windows that include its '
             'warm-up (identity until 500 events, then early fits on few events). On validation the frozen fit '
             'overshoots: slopes 1.13 to 2.61, with the win family, the smallest, furthest off.',
             '- The win family fails for every candidate in development. On validation its 672 events are too few '
             'for a stable slope.', '',
             '## Choice rule', '',
             '| Candidate | (1) Development gain, no-loss log loss | Bonferroni low (98.33%) | (1) | (2) Validation gain | '
             '(2) | (3) Calibration dev / val | Qualifies |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for name, v in choice['candidates'].items():
        lines.append(f"| {name} | {v['development_gain']:+.5f} | {v['bonferroni_low']:+.5f} | "
                     f"{'pass' if v['1_development_clear'] else 'fail'} | {v['validation_gain']:+.5f} | "
                     f"{'pass' if v['2_validation_not_negative'] else 'fail'} | "
                     f"{'pass' if v['3_calibration_development'] else 'fail'} / "
                     f"{'pass' if v['3_calibration_validation'] else 'fail'} | {'yes' if v['qualifies'] else 'no'} |")
    for period, s in (('Development', dev), ('Validation', val)):
        lines += ['', f"## {period} ({s['dates'][0]} to {s['dates'][1]}): {s['events']} events, {s['fixtures']} "
                      f"fixtures, {s['weeks']} weeks", '',
                  f"Priced from M: {100 * s['priced_from_m']:.0f}% of events. Fixtures with fresh FotMob features on "
                  f"both sides (C6F2xg differs from C6 only there): {100 * s['fresh_feature_share']:.0f}%.", '',
                  '| Candidate | No-loss log loss | Brier | Gain, log loss (95%) | Gain, Brier (95%) | AH all gain (95%) | '
                  'Calibration |', '| --- | --- | --- | --- | --- | --- | --- |',
                  f"| C6 | {s['log_loss']['C6']:.5f} | {s['brier']['C6']:.5f} | — | — | — | "
                  f"{'pass' if s['C6_calibration']['passes'] else 'fail'} |"]
        for name, c in s['candidates'].items():
            lines.append(f"| {name} | {s['log_loss'][name]:.5f} | {s['brier'][name]:.5f} | "
                         f"{_g(c['no_loss_log_loss'])} | {_g(c['no_loss_brier'])} | "
                         f"{_g(c['ah_all']) if 'interval_95' in (c['ah_all'] or {}) else 'same as base'} | "
                         f"{'pass' if c['calibration']['passes'] else 'fail'} |")
        lines += ['', 'Calibration per line family (slope; C6\'s slope; failing bands):', '',
                  '| Candidate | ah_plus | ah_zero_minus | win | dc |', '| --- | --- | --- | --- | --- |']
        for name in ('C6', *s['candidates']):
            cal = s['C6_calibration'] if name == 'C6' else s['candidates'][name]['calibration']
            cells = []
            for fam in nlc.FAMILIES:
                e = cal['families'][fam]
                cells.append('n/a' if not e.get('events') else
                             f"{e['slope']:.2f} ({e['base_slope']:.2f}); {len(e['failing_bands'])} failing")
            lines.append(f"| {name} | " + ' | '.join(cells) + ' |')
        lines += ['', 'No-loss levels by line family (mean forecast; observed):', '',
                  '| Family | Events | Observed | C6 | C6-NL | C6F2xg | C6F2xg-NL |', '| --- | --- | --- | --- | --- | --- | --- |']
        for fam, e in s['levels'].items():
            lines.append(f"| {fam} | {e['events']} | {e['observed']:.3f} | {e['C6']:.3f} | {e['C6-NL']:.3f} | "
                         f"{e[XG]:.3f} | {e[XG + '-NL']:.3f} |")
        lines += ['', 'By league (no-loss log loss gain, 95%):', '', '| League | C6-NL | C6F2xg | C6F2xg-NL |',
                  '| --- | --- | --- | --- |']
        for lg in sorted(s['candidates']['C6-NL']['leagues']):
            lines.append(f"| {lg} | " + ' | '.join(_g(s['candidates'][n]['leagues'][lg]['log_loss'])
                                                   for n in CANDIDATES) + ' |')
    lp = val.get('live_parity') or {}
    recent = [r for r in lp.get('per_run', []) if r['generated_at_utc'] >= '2026-12-03']
    rf_, rt_ = sum(r['both_fresh'] for r in recent), sum(r['fixtures'] for r in recent)
    lines += ['', '## Live parity: staleness at the forecast run', '',
              f"{lp.get('runs')} saved live runs since 14 Nov 2026, {lp.get('fixtures')} domestic fixtures; both sides "
              f"fresh with the store as collected by each run's clock: {lp.get('both_fresh')} "
              f"({100 * (lp.get('both_fresh_share') or 0):.0f}%). Stale reasons (per side): {lp.get('stale_reasons')}. "
              f"Missing matches by age at the run: {lp.get('missing_match_age_days')}. Matches missing within 7 days "
              "are the gaps the forecast run's look-ahead refresh (every match kicked off 7 days to 150 minutes "
              "before the run) now closes; older ones the weekly top-up. A stale fixture is forecast by C6 and "
              "flagged.", '',
              f"The store was built by the one-time backfill of 1-3 Dec 2026, so runs before it had nothing to read. "
              f"From the run of 3 Dec 2026 on ({len(recent)} runs, {rt_} fixtures), both sides were fresh for {rf_} "
              f"({100 * rf_ / rt_ if rt_ else 0:.0f}%): that is the coverage today's collection gives.",
              '', '## Leakage checks (all must be zero)', '']
    lines += [f"- {k}: {v}" for k, v in {**dev['leakage_checks']}.items()]
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------
# Step B7: level-only calibration (evaluation/research_no_loss_model/level_rule.md, fixed before any figure)
# ---------------------------------------------------------------------------

LEVEL_CANDIDATES = ('C6-NL0', f'{XG}-NL0')
LEVEL_ALPHA = 0.05 / len(LEVEL_CANDIDATES)
LEVEL_GAP = 0.02
SLOPE_TOLERANCE = 1e-9


def calibrate_level(frame: pd.DataFrame, cfg, end):
    """The -NL0 variants: no-loss-calibration-level-v1 walk-forward on each base model's development events."""
    origins = [start for start, _ in eh.fold_windows(cfg, end)]
    fits = {}
    for base in ('C6', XG):
        part = frame[['kickoff', 'family', f'p_{base}', 'y']].rename(columns={f'p_{base}': 'p'})
        frame[f'p_{base}-NL0'], fits[f'{base}-NL0'] = nlc.walk_forward(part, origins, FIT_END, level_only=True)
    # level_rule.md: a fixture without fresh features takes C6-NL0's probability (the fits read every C6F2xg event)
    frame[f'p_{XG}-NL0'] = np.where(frame.fresh_features, frame[f'p_{XG}-NL0'], frame['p_C6-NL0'])
    return frame, fits


def level_check(frame: pd.DataFrame, candidate: str, base: str = 'C6') -> dict:
    """The level-and-slope check: per family the level within 2 points of observed, and the slope no further from 1
    than the base model's on the same events (ties pass, 1e-9 allowed)."""
    families, passes = {}, True
    for name in nlc.FAMILIES:
        part = frame.loc[frame.family.eq(name)]
        if part.empty:
            families[name] = {'events': 0, 'passes': False}
            passes = False
            continue
        forecast, observed = float(part[f'p_{candidate}'].mean()), float(part.y.mean())
        b, b6 = slope(part[f'p_{candidate}'], part.y), slope(part[f'p_{base}'], part.y)
        level_ok = abs(forecast - observed) <= LEVEL_GAP
        slope_ok = b is not None and b6 is not None and abs(b - 1) <= abs(b6 - 1) + SLOPE_TOLERANCE
        ok = bool(level_ok and slope_ok)
        passes &= ok
        families[name] = {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()),
                          'mean_forecast': forecast, 'observed_rate': observed, 'level_gap': forecast - observed,
                          'level_passes': bool(level_ok), 'slope': b, 'base_slope': b6, 'slope_passes': bool(slope_ok),
                          'passes': ok}
    return {'families': families, 'passes': bool(passes)}


def level_period_summary(frame: pd.DataFrame, period: str, ah: pd.DataFrame) -> dict:
    part = frame.loc[frame.phase.eq(period)]
    names = ('C6', *LEVEL_CANDIDATES)
    out = {'period': period, 'dates': SPLITS[period], 'events': int(len(part)),
           'fixtures': int(part.fixture_key.nunique()), 'weeks': int(part.week.nunique()),
           'priced_from_m': float(part.price_kind.eq(sup.FROM_M).mean()),
           'fresh_feature_share': float(part.drop_duplicates('fixture_key').fresh_features.mean()),
           'log_loss': {n: float(nlc.log_loss(part[f'p_{n}'], part.y).mean()) for n in names},
           'brier': {n: float(((part[f'p_{n}'] - part.y) ** 2).mean()) for n in names},
           'levels': levels(part, names), 'C6_check': level_check(part, 'C6'), 'candidates': {}}
    ah = ah.assign(phase=ah.fixture_key.map(lambda k: fpc.phase_of(k.split('|')[1])))
    ah_part = ah.loc[ah.phase.eq(period) & ah.fixture_key.isin(set(part.fixture_key))]
    ah_xg = eh.paired(ah_part, 'C6', XG)
    for name in LEVEL_CANDIDATES:
        out['candidates'][name] = {
            'no_loss_log_loss': gain(part, name, 'log_loss', LEVEL_ALPHA),
            'no_loss_brier': gain(part, name, 'brier', LEVEL_ALPHA),
            'check': level_check(part, name),
            'ah_all': ah_xg if name.startswith(XG) else {'note': 'identical to C6 (the step does not touch the grid)',
                                                         'mean_gain': 0.0},
            'leagues': {lg: {'log_loss': gain(g, name, 'log_loss'), 'brier': gain(g, name, 'brier'),
                             'levels': levels(g, ('C6', name))}
                        for lg, g in part.groupby('league')}}
    return out


def level_verdicts(dev: dict, val: dict | None) -> dict:
    out = {}
    for name in LEVEL_CANDIDATES:
        d = dev['candidates'][name]
        low = (d['no_loss_log_loss'].get('interval_bonferroni') or [None])[0]
        one = bool(d['no_loss_log_loss']['mean_gain'] > 0 and low is not None and low > 0)
        entry = {'development_gain': d['no_loss_log_loss']['mean_gain'], 'bonferroni_low': low,
                 '1_development_clear': one, '3_check_development': d['check']['passes']}
        if val is not None:
            v = val['candidates'][name]
            entry.update({'validation_gain': v['no_loss_log_loss']['mean_gain'],
                          '2_validation_not_negative': bool(v['no_loss_log_loss']['mean_gain'] >= 0),
                          '3_check_validation': v['check']['passes']})
            entry['qualifies'] = bool(one and entry['3_check_development'] and entry['2_validation_not_negative']
                                      and entry['3_check_validation'])
        out[name] = entry
    if val is None:
        return {'candidates': out}
    qualified = [n for n in LEVEL_CANDIDATES if out[n]['qualifies']]
    chosen = max(qualified, key=lambda n: out[n]['development_gain']) if qualified else None
    return {'candidates': out, 'qualified': qualified, 'chosen': chosen,
            'outcome': (f'{chosen} qualifies: a first forward holdout declaration, then STOP for Paul' if chosen
                        else 'none qualifies: C6 stays; report and STOP')}


def run_level(period: str, fixtures_path: Path, workers=None):
    dev_path, val_path = OUT / 'level_development.json', OUT / 'level_validation.json'
    if period == 'validation' and not dev_path.exists():
        raise ValueError('development first: validation is computed once, after the development verdicts')
    if period == 'validation' and val_path.exists():
        raise ValueError('validation was already computed once')
    margins, ah, fresh, coverage, leakage, last_fit, cfg, end = cached_base(workers)
    fixtures = pickle.loads(fixtures_path.read_bytes())
    if any(f['phase'] == 'holdout' for f in fixtures):
        raise ValueError('holdout rows reached the study')
    lines = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']['lines']
    frame = events(fixtures, margins, fresh, lines)
    frame, fits = calibrate_level(frame, cfg, end)
    leakage = {**leakage, 'level_fit_events_on_or_after_fit_end': sum(
        1 for name in fits for w in fits[name] if not w['frozen'] and pd.Timestamp(w['origin']) > FIT_END)}
    summary = level_period_summary(frame, period, ah)
    summary.update(version=nlc.LEVEL_VERSION, leakage_checks=leakage,
                   level_fits={n: [w for w in f if fpc.phase_of(w['origin'][:10]) == period
                                   or (period == 'validation' and w['frozen'])][-1:] for n, f in fits.items()})
    OUT.mkdir(parents=True, exist_ok=True)
    if period == 'development':
        summary['verdicts'] = level_verdicts(summary, None)
    else:
        dev = json.loads(dev_path.read_text(encoding='utf-8'))
        choice = level_verdicts(dev, summary)
        (OUT / 'level_choice.json').write_text(json.dumps(choice, indent=1, default=str) + '\n', encoding='utf-8',
                                               newline='\n')
    (dev_path if period == 'development' else val_path).write_text(
        json.dumps(summary, indent=1, default=str) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(summary.get('verdicts') or json.loads((OUT / 'level_choice.json').read_text()), indent=1))


def level_report() -> str:
    dev = json.loads((OUT / 'level_development.json').read_text(encoding='utf-8'))
    val = json.loads((OUT / 'level_validation.json').read_text(encoding='utf-8'))
    choice = json.loads((OUT / 'level_choice.json').read_text(encoding='utf-8'))
    lines = ['# Phase 12 step B7: level-only no-loss calibration (domestic)', '',
             'Generated by `scripts/research_no_loss_model.py --level --report`. Rule: [level_rule.md](level_rule.md), '
             'committed before any figure. The step was designed after B2\'s results, so neither period here is fresh '
             'evidence for it. Offline; no holdout, forward-holdout or European-holdout match read (run end 16 Jan '
             '2026). Events, prices and base models are B2\'s. Gains are C6 minus variant (positive: the variant is '
             'better).', '',
             f"**Outcome: {choice['outcome']}.** Qualified: {', '.join(choice['qualified']) or 'none'}.", '',
             '## Reading the result', '',
             '- C6-NL0 corrects the levels. Every family is within 1.3 points of observed in both periods; C6 is up '
             'to 4.9 points low on AH 0 and minus lines and on wins.',
             '- C6-NL0 is better than C6 on no-loss log loss in both periods, with 95% intervals clear of zero, but '
             'the 97.5% interval of its development gain reaches -0.00012, so it fails (1).',
             '- C6-NL0 also fails (3) on development: its walk-forward intercepts change between windows, which makes '
             'its pooled slopes 0.004 to 0.04 flatter than those of C6. On validation, with one frozen intercept per '
             'family, its slopes equal those of C6 and it passes.',
             '- C6F2xg-NL0 passes on development. On validation its slopes are flatter than those of C6 in three families '
             '(AH plus 0.62 against 0.64, AH 0 and minus 0.81 against 0.82, 1X/X2 0.64 against 0.66), so it fails '
             '(3). Its validation 95% intervals include zero.',
             '- Under the rule nothing qualifies, so no forward holdout declaration is written and C6 stays.', '',
             '## Choice rule', '',
             '| Variant | (1) Development gain, no-loss log loss | Bonferroni low (97.5%) | (1) | (2) Validation gain | '
             '(2) | (3) Level and slope dev / val | Qualifies |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for name, v in choice['candidates'].items():
        lines.append(f"| {name} | {v['development_gain']:+.5f} | {v['bonferroni_low']:+.5f} | "
                     f"{'pass' if v['1_development_clear'] else 'fail'} | {v['validation_gain']:+.5f} | "
                     f"{'pass' if v['2_validation_not_negative'] else 'fail'} | "
                     f"{'pass' if v['3_check_development'] else 'fail'} / "
                     f"{'pass' if v['3_check_validation'] else 'fail'} | {'yes' if v['qualifies'] else 'no'} |")
    for period, s in (('Development', dev), ('Validation', val)):
        lines += ['', f"## {period} ({s['dates'][0]} to {s['dates'][1]}): {s['events']} events, {s['fixtures']} "
                      f"fixtures, {s['weeks']} weeks", '',
                  '| Model | No-loss log loss | Brier | Gain, log loss (95%) | Gain, Brier (95%) | AH all gain (95%) | '
                  'Level and slope |', '| --- | --- | --- | --- | --- | --- | --- |',
                  f"| C6 | {s['log_loss']['C6']:.5f} | {s['brier']['C6']:.5f} | — | — | — | "
                  f"{'pass' if s['C6_check']['passes'] else 'fail'} (levels) |"]
        for name, c in s['candidates'].items():
            lines.append(f"| {name} | {s['log_loss'][name]:.5f} | {s['brier'][name]:.5f} | "
                         f"{_g(c['no_loss_log_loss'])} | {_g(c['no_loss_brier'])} | "
                         f"{_g(c['ah_all']) if 'interval_95' in (c['ah_all'] or {}) else 'same as C6'} | "
                         f"{'pass' if c['check']['passes'] else 'fail'} |")
        lines += ['', 'Per line family: level (forecast minus observed, points) and slope (C6\'s slope):', '',
                  '| Model | ah_plus | ah_zero_minus | win | dc |', '| --- | --- | --- | --- | --- |']
        for name in ('C6', *s['candidates']):
            check = s['C6_check'] if name == 'C6' else s['candidates'][name]['check']
            cells = []
            for fam in nlc.FAMILIES:
                e = check['families'][fam]
                cells.append('n/a' if not e.get('events') else
                             f"{100 * e['level_gap']:+.1f}; {e['slope']:.2f} ({e['base_slope']:.2f})"
                             f"{'' if e['passes'] or name == 'C6' else ' fail'}")
            lines.append(f"| {name} | " + ' | '.join(cells) + ' |')
        lines += ['', 'No-loss levels by line family (mean forecast; observed):', '',
                  '| Family | Events | Observed | C6 | C6-NL0 | C6F2xg-NL0 |', '| --- | --- | --- | --- | --- | --- |']
        for fam, e in s['levels'].items():
            lines.append(f"| {fam} | {e['events']} | {e['observed']:.3f} | {e['C6']:.3f} | {e['C6-NL0']:.3f} | "
                         f"{e[XG + '-NL0']:.3f} |")
        lines += ['', 'By league (no-loss log loss gain, 95%):', '', '| League | C6-NL0 | C6F2xg-NL0 |',
                  '| --- | --- | --- |']
        for lg in sorted(s['candidates']['C6-NL0']['leagues']):
            lines.append(f"| {lg} | " + ' | '.join(_g(s['candidates'][n]['leagues'][lg]['log_loss'])
                                                   for n in LEVEL_CANDIDATES) + ' |')
        fit = (s.get('level_fits') or {})
        lines += ['', 'Level fits (intercepts per family, the last window of the period):', '']
        for name, windows in fit.items():
            for w in windows:
                lines.append(f"- {name}, origin {w['origin'][:10]}{' (frozen)' if w['frozen'] else ''}: " + ', '.join(
                    f"{fam} a={v['a']:+.3f} ({v['events']} events{', identity' if v['identity'] else ''})"
                    for fam, v in w['families'].items()))
    lines += ['', '## Leakage checks (all must be zero)', '']
    lines += [f"- {k}: {v}" for k, v in val['leakage_checks'].items()]
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------
# Step B8: C6S, one combined model (evaluation/research_no_loss_model/c6s_rule.md, fixed before any figure)
# ---------------------------------------------------------------------------

C6S = 'C6S'
C6S_MODELS = ('C6-NL0', C6S)
C6S_GAP = 0.02
C6S_SLOPE_MARGIN = 0.05
C6S_VERSION = 'c6s-v1'
C6S2 = 'C6S2'
# C6S2 (Paul, 8 Dec 2026; a deliberate post-hoc fix after B8.2): C6S unchanged except the win family, level-only (its
# own intercept, slope 1, no borrowed 1X/X2 slope). Its development and validation figures are for the record only.
VARIANTS = {C6S: {'win_level': False, 'prefix': 'c6s', 'version': C6S_VERSION,
                  'calibration': nlc.SHRUNK_VERSION},
            C6S2: {'win_level': True, 'prefix': 'c6s2', 'version': 'c6s2-v1',
                   'calibration': nlc.SHRUNK_WIN_LEVEL_VERSION}}


def blended_matrix(row: dict, w: float):
    """C6S's score grid for one fixture: per side (1 - w) C6's rate + w C6F2xg's on C6's grid of the window, where
    both sides are fresh; C6's grid exactly otherwise."""
    import research_backtest as rb
    import research_low_score_sharpen as c6
    rates = ([(1 - w) * a + w * b for a, b in zip(row['rates'], row['xg_rates'])] if row['fresh']
             else row['rates'])
    return rb.matrix_value(c6.grid(rates, row['low'], row['slope']))


def margins_of(matrix):
    import market_implied as mi
    ms, ps = mi.margin_distribution(np.asarray(matrix, float))
    return [int(m) for m in ms], [float(p) for p in ps]


def blend_probabilities(frame: pd.DataFrame, rows: dict) -> dict:
    """For every w on the grid, each event's blended no-loss p (C6's p for a fallback fixture)."""
    out = {}
    fresh_keys = sorted(k for k in set(frame.fixture_key) if rows[k]['fresh'])
    fresh_rows = frame.fixture_key.isin(fresh_keys).to_numpy()
    for w in nlc.GRID:
        margins = {k: margins_of(blended_matrix(rows[k], w)) for k in fresh_keys}
        p = frame['p_C6'].to_numpy(float).copy()
        sub = frame.loc[fresh_rows]
        p[fresh_rows] = [no_loss_probability(margins[k], s, l) for k, s, l in zip(sub.fixture_key, sub.side, sub.line)]
        out[w] = p
    return out


def window_w(dates, records) -> list:
    """Each date's w: the record of the last window origin at or before it."""
    origins = pd.DatetimeIndex([pd.Timestamp(r['origin']) for r in records])
    out = []
    for d in pd.DatetimeIndex(dates):
        i = origins.searchsorted(d, side='right') - 1
        out.append(records[i]['w'] if i >= 0 else 0.0)
    return out


def calibrate_c6s(frame: pd.DataFrame, rows: dict, cfg, end, model: str = C6S):
    """C6-NL0 (B7's, unchanged) and C6S (c6s-v1) or C6S2 walk-forward on development, frozen from 1 Jul 2025."""
    frame, level_fits = calibrate_level(frame, cfg, end)
    origins = [start for start, _ in eh.fold_windows(cfg, end)]
    p_by_w = blend_probabilities(frame, rows)
    part = frame[['kickoff', 'family', 'y']].assign(fresh=frame.fresh_features.to_numpy(bool))
    frame[f'p_{model}'], records, frozen = nlc.c6s_walk_forward(part, p_by_w, origins, FIT_END,
                                                               win_level=VARIANTS[model]['win_level'])
    frame['c6s_w'] = window_w(frame.kickoff, records)
    return frame, {'C6-NL0': level_fits['C6-NL0'], model: records}, frozen, p_by_w


def c6s_ah(rows: dict, records: list, ah: pd.DataFrame, model: str = C6S) -> pd.DataFrame:
    """AH all lines fixture scores for C6S (the blended grid at each fixture's window w) beside C6's."""
    import research_backtest as rb
    keys = sorted(rows)
    ws = window_w([rows[k]['identity']['date'] for k in keys], records)
    recs = []
    for k, w in zip(keys, ws):
        r = rows[k]
        recs.extend(rb.score_fixture(r['identity'], {model: blended_matrix(r, w)}, *r['goals']))
    scores = eh.fixture_scores(recs)
    return pd.concat([ah.loc[ah.candidate.eq('C6')], scores.loc[scores.group.eq('AH all')]], ignore_index=True)


def c6s_check(frame: pd.DataFrame, candidate: str, base: str = 'C6') -> dict:
    """B8's level-and-slope check: per family the level within 2 points of observed and the slope at most 0.05
    further from 1 than the base model's on the same events."""
    families, passes = {}, True
    for name in nlc.FAMILIES:
        part = frame.loc[frame.family.eq(name)]
        if part.empty:
            families[name] = {'events': 0, 'passes': False}
            passes = False
            continue
        forecast, observed = float(part[f'p_{candidate}'].mean()), float(part.y.mean())
        b, b6 = slope(part[f'p_{candidate}'], part.y), slope(part[f'p_{base}'], part.y)
        level_ok = abs(forecast - observed) <= C6S_GAP
        slope_ok = b is not None and b6 is not None and abs(b - 1) <= abs(b6 - 1) + C6S_SLOPE_MARGIN
        ok = bool(level_ok and slope_ok)
        passes &= ok
        families[name] = {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()),
                          'mean_forecast': forecast, 'observed_rate': observed, 'level_gap': forecast - observed,
                          'level_passes': bool(level_ok), 'slope': b, 'base_slope': b6, 'slope_passes': bool(slope_ok),
                          'passes': ok}
    return {'families': families, 'passes': bool(passes)}


def c6s_period_summary(frame: pd.DataFrame, period: str, ah: pd.DataFrame, records: list, model: str = C6S) -> dict:
    part = frame.loc[frame.phase.eq(period)]
    models = ('C6-NL0', model)
    names = ('C6', *models)
    fixtures = part.drop_duplicates('fixture_key')
    out = {'period': period, 'dates': SPLITS[period], 'events': int(len(part)),
           'fixtures': int(part.fixture_key.nunique()), 'weeks': int(part.week.nunique()),
           'priced_from_m': float(part.price_kind.eq(sup.FROM_M).mean()),
           'blend': {'fixtures': int(fixtures.fresh_features.sum()), 'fixture_share': float(fixtures.fresh_features.mean()),
                     'events': int(part.fresh_features.sum()), 'event_share': float(part.fresh_features.mean()),
                     'c6_fallback_fixtures': int((~fixtures.fresh_features).sum())},
           'log_loss': {n: float(nlc.log_loss(part[f'p_{n}'], part.y).mean()) for n in names},
           'brier': {n: float(((part[f'p_{n}'] - part.y) ** 2).mean()) for n in names},
           'levels': levels(part, names), 'C6_check': c6s_check(part, 'C6'),
           'levels_by_group': {g: levels(part.loc[part.fresh_features.eq(g == 'blend')], names)
                               for g in nlc.GROUPS},
           'windows': [{'origin': r['origin'], 'frozen': r['frozen'], 'w': r['w'], 'k': r['k']} for r in records
                       if fpc.phase_of(r['origin'][:10]) == period or (period == 'validation' and r['frozen'])],
           'candidates': {}}
    ah = ah.assign(phase=ah.fixture_key.map(lambda k: fpc.phase_of(k.split('|')[1])))
    ah_part = ah.loc[ah.phase.eq(period) & ah.fixture_key.isin(set(part.fixture_key))]
    for name in models:
        out['candidates'][name] = {
            'no_loss_log_loss': gain(part, name, 'log_loss'), 'no_loss_brier': gain(part, name, 'brier'),
            'check': c6s_check(part, name),
            'ah_all': eh.paired(ah_part, 'C6', model) if name == model else
            {'note': 'identical to C6 (the step does not touch the grid)', 'mean_gain': 0.0},
            'leagues': {lg: {'log_loss': gain(g, name, 'log_loss'), 'brier': gain(g, name, 'brier'),
                             'levels': levels(g, ('C6', name))}
                        for lg, g in part.groupby('league')}}
    return out


def c6s_verdicts(dev: dict, val: dict | None, model: str = C6S) -> dict:
    out = {}
    models = ('C6-NL0', model)
    for name in models:
        d = dev['candidates'][name]['no_loss_log_loss']
        low = (d.get('interval_95') or [None])[0]
        entry = {'development_gain': d['mean_gain'], 'development_low_95': low,
                 '1_development_clear': bool(d['mean_gain'] > 0 and low is not None and low > 0),
                 '3_check_development': dev['candidates'][name]['check']['passes']}
        if val is not None:
            v = val['candidates'][name]
            entry.update({'validation_gain': v['no_loss_log_loss']['mean_gain'],
                          '2_validation_not_negative': bool(v['no_loss_log_loss']['mean_gain'] >= 0),
                          '3_check_validation': v['check']['passes']})
            entry['eligible'] = bool(entry['1_development_clear'] and entry['3_check_development']
                                     and entry['2_validation_not_negative'] and entry['3_check_validation'])
        out[name] = entry
    if val is None:
        return {'candidates': out}
    eligible = [n for n in models if out[n]['eligible']]
    if model == C6S2:
        return {'candidates': out, 'eligible_under_c6s_rule': eligible,
                'outcome': 'for the record only (C6S2 is a post-hoc fix; not evidence): C6-NL0 and C6S2 are declared '
                           'together on the first forward holdout by Paul\'s decision, which decides'}
    return {'candidates': out, 'eligible': eligible,
            'outcome': (f"declare {' and '.join(eligible)} on the first forward holdout (one declaration), then STOP "
                        'for Paul before scoring' if eligible else 'neither model is eligible: report and STOP')}


def c6s_freeze(frame: pd.DataFrame, p_by_w: dict, cfg, end, xg_fit, model: str = C6S) -> dict:
    """The development-plus-validation freeze (events before 16 Jan 2026) for the declaration and the live replay."""
    origins = [start for start, _ in eh.fold_windows(cfg, end)]
    part = frame[['kickoff', 'family', 'y']].assign(fresh=frame.fresh_features.to_numpy(bool))
    _, _, frozen = nlc.c6s_walk_forward(part, p_by_w, origins, fpc.RUN_END, win_level=VARIANTS[model]['win_level'])
    c6 = frame[['family', 'p_C6', 'y']].rename(columns={'p_C6': 'p'})
    nl0 = nlc.fit_families(c6.loc[frame.kickoff < fpc.RUN_END], level_only=True)
    return {'version': VARIANTS[model]['version'], 'calibration_version': VARIANTS[model]['calibration'],
            'fit_end_exclusive': '2026-01-16', 'events': int(len(frame)), model: frozen, 'C6-NL0': {'version': nlc.LEVEL_VERSION, 'families': nl0},
            'C6F2xg_fit': {'note': 'development fit (rows before 1 Jul 2025), frozen as in B1 and B7',
                           **{k: v for k, v in (xg_fit or {}).items()}}}


def run_c6s(period: str, fixtures_path: Path, workers=None, model: str = C6S):
    prefix = VARIANTS[model]['prefix']
    dev_path, val_path = OUT / f'{prefix}_development.json', OUT / f'{prefix}_validation.json'
    if period == 'validation' and not dev_path.exists():
        raise ValueError('development first: validation is computed once, after the development verdicts')
    if period == 'validation' and val_path.exists():
        raise ValueError('validation was already computed once')
    margins, ah, fresh, coverage, leakage, last_fit, cfg, end = cached_base(workers)
    inputs = cached_c6s_inputs(workers)
    fixtures = pickle.loads(fixtures_path.read_bytes())
    if any(f['phase'] == 'holdout' for f in fixtures):
        raise ValueError('holdout rows reached the study')
    lines = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']['lines']
    frame = events(fixtures, margins, fresh, lines)
    frame, fits, frozen, p_by_w = calibrate_c6s(frame, inputs['rows'], cfg, end, model)
    leakage = {**leakage, 'level_fit_events_on_or_after_fit_end': sum(
        1 for w in fits['C6-NL0'] if not w['frozen'] and pd.Timestamp(w['origin']) > FIT_END),
        'c6s_fits_on_or_after_fit_end': sum(1 for w in fits[model] if not w['frozen']
                                            and pd.Timestamp(w['origin']) > FIT_END),
        'c6s_input_feature_matches_not_finished_before_cutoff': inputs['late_feature_matches'],
        'events_outside_development_and_validation': int((~frame.phase.isin(list(SPLITS))).sum())}
    summary = c6s_period_summary(frame, period, c6s_ah(inputs['rows'], fits[model], ah, model), fits[model], model)
    summary.update(version=VARIANTS[model]['version'], calibration_version=VARIANTS[model]['calibration'],
                   leakage_checks=leakage,
                   development_freeze=frozen if period == 'validation' else None,
                   level_fits={'C6-NL0': [w for w in fits['C6-NL0'] if fpc.phase_of(w['origin'][:10]) == period
                                          or (period == 'validation' and w['frozen'])][-1:]},
                   c6s_last_window=[w for w in fits[model] if fpc.phase_of(w['origin'][:10]) == period
                                    or (period == 'validation' and w['frozen'])][-1:])
    OUT.mkdir(parents=True, exist_ok=True)
    if period == 'development':
        summary['verdicts'] = c6s_verdicts(summary, None, model)
    else:
        dev = json.loads(dev_path.read_text(encoding='utf-8'))
        choice = c6s_verdicts(dev, summary, model)
        (OUT / f'{prefix}_choice.json').write_text(json.dumps(choice, indent=1, default=str) + '\n', encoding='utf-8',
                                             newline='\n')
        freeze = c6s_freeze(frame, p_by_w, cfg, end, inputs['xg_fit'], model)
        (OUT / f'{prefix}_frozen_parameters.json').write_text(json.dumps(freeze, indent=1, default=str) + '\n',
                                                        encoding='utf-8', newline='\n')
    (dev_path if period == 'development' else val_path).write_text(
        json.dumps(summary, indent=1, default=str) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(summary.get('verdicts') or json.loads((OUT / f'{prefix}_choice.json').read_text()), indent=1))


def _pp(x, signed=True):
    return 'n/a' if x is None else (f'{100 * x:+.1f}' if signed else f'{100 * x:.1f}')


def _ci(e, signed=True):
    if not e or e.get('estimate') is None:
        return 'n/a'
    body = _pp(e['estimate'], signed)
    if e.get('low') is not None:
        body += f" ({_pp(e['low'], signed)} to {_pp(e['high'], signed)})"
    return body


def c6s_practical_lines(model: str = C6S) -> list:
    lines = []
    prefix = VARIANTS[model]['prefix']
    hist_path, live_path = OUT / f'{prefix}_shortlist_historical.json', OUT / f'{prefix}_shortlist_live.json'
    if hist_path.exists():
        h = json.loads(hist_path.read_text(encoding='utf-8'))
        lines += ['', '## Practical comparison 1: historical support setup (step A3; labelled as priced from M)', '',
                  f"{h['fixtures']} development and validation matches; step 2b's live-like ladder (real quotes for the "
                  'wins and the main AH line, priced from M otherwise); the no-loss rule with each model\'s probabilities; '
                  '15 picks per kickoff day. Differences are the model minus C6, whole weeks resampled (95%). Points and '
                  'percent per bet.', '']
        for period, label in (('all', 'Both periods'), ('development', 'Development'), ('validation', 'Validation')):
            e = h['capped_15_per_day'][period]
            lines += [f'**{label}**', '', '| List | Picks | No-loss rate | Strict win rate | Return per bet | Average odds | '
                      'AH plus / AH 0 and minus / wins / 1X-X2 | Priced from M | Also cagey tier |',
                      '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
            for m in ('C6', 'C6-NL0', model):
                f = e[m]
                mixes = ' / '.join(f"{100 * (v['share'] or 0):.0f}%" for v in f['market_mix'].values())
                lines.append(f"| {m} | {f['picks']} | {_ci(f['no_loss_rate_interval'], False)} | "
                             f"{_ci(f['strict_win_interval'], False)} | {_ci(f['return_interval'])} | "
                             f"{f['average_odds']:.3f} | {mixes} | {100 * f['priced_from_m']:.0f}% | "
                             f"{100 * f['also_nominated_by_cagey_tier']:.0f}% |")
            for m in ('C6-NL0', model):
                d = e[f'{m}_minus_C6']
                lines.append(f"| {m} minus C6 | same picks {d['picks']['same_picks']}, changed {d['picks']['only_model']} | "
                             f"{_ci(d['no_loss_rate'])} | {_ci(d['strict_win_rate'])} | {_ci(d['return_per_bet'])} | | | | |")
            lines.append('')
        lines += ['Master picks that would change (Phase 11 step 2b\'s ladder master, market ratio on, each model\'s value '
                  'nominations, cagey tier unchanged):', '', '| Period | C6 master picks | Pools | C6-NL0 added / removed '
                  f'(pools changed) | {model} added / removed (pools changed) |', '| --- | --- | --- | --- | --- |']
        for period, e in h['master'].items():
            lines.append(f"| {period} | {e['C6_picks']} | {e['pools']} | " + ' | '.join(
                f"{e[m]['added']} / {e[m]['removed']} ({e[m]['pools_changed']})" for m in ('C6-NL0', model)) + ' |')
    if live_path.exists():
        lv = json.loads(live_path.read_text(encoding='utf-8'))
        lines += ['', '## Practical comparison 2: saved live runs (Pinnacle\'s full ladder; picks only)', '',
                  f"{lv['runs']} saved runs from {str(lv['first_run'])[:16]} to {str(lv['last_run'])[:16]} UTC, rebuilt from "
                  'their frozen inputs under the no-loss rule; UCL/UEL offers keep research v6 for every list. Domestic '
                  f"forecast rows: {lv['inputs']}. Parameters: the development-plus-validation freeze. **Outcomes not "
                  'read**: every fixture lies inside a locked forward holdout; they come only after the holdout score '
                  '(B8.4), for fixtures before 2 Dec 2026.', '',
                  '| List | Picks (all runs) | Distinct offers | Average odds | AH plus / AH 0 and minus / wins / 1X-X2 | '
                  'Also cagey tier | Value picks added / removed against C6 (runs changed) | Master picks added / removed '
                  '(runs changed, of rebuilt) |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
        for m in ('C6', 'C6-NL0', model):
            f = lv['lists'][m]
            mixes = ' / '.join(f"{100 * (v['share'] or 0):.0f}%" for v in (f['market_mix'] or {}).values())
            a = f.get('against_C6') or {}
            lines.append(f"| {m} | {f['picks_all_runs']} | {f['distinct_offers']} | {f['average_odds']:.3f} | {mixes} | "
                         f"{100 * f['in_cagey_tier']:.0f}% | " +
                         ('—' if m == 'C6' else f"{a.get('added', 0)} / {a.get('removed', 0)} ({a.get('runs_changed', 0)})")
                         + ' | ' + ('—' if m == 'C6' else
                                    f"{a.get('master_added', 0)} / {a.get('master_removed', 0)} "
                                    f"({a.get('master_runs_changed', 0)} of {a.get('master_runs_rebuilt', 0)})") + ' |')
        ident = lv['c6_identity_on_no_loss_runs']
        lines += ['', (f"C6's rebuild against the stored value list on runs recorded under the no-loss rule: "
                       f"{ident['same']} of {ident['checked']} the same picks." if ident['checked'] else
                       'No saved run was recorded under the no-loss rule yet (released 8 Dec 2026), so C6\'s list is '
                       'the no-loss rule replayed on runs recorded under v2 or v3, as in step A3.'),
                  'Every domestic forecast row\'s C6 grid was rebuilt from its frozen goal rates and C6 fit within 1e-9 '
                  'of the frozen one. Most runs came before the FotMob store was built (3 Dec 2026), so most rows '
                  'fall back to C6\'s grid with the fallback calibration.']
    return lines


C6S_READING = [
    '## Reading the result', '',
    '- C6-NL0 is eligible: B7\'s figures under this rule. Levels within 1.3 points of observed in both periods, '
    'no-loss log loss better than C6 in both periods with 95% intervals clear of zero (development +0.00101, '
    'validation +0.00164), and slopes at most 0.042 flatter than C6\'s.',
    '- C6S is better than C6 and C6-NL0 on no-loss log loss and Brier in both periods (development +0.0055, '
    'validation +0.0040, 95% intervals clear of zero), its levels are within 1.2 points, its slopes are closer to 1 '
    'than C6\'s in every family on development, and its AH all lines gain is +0.0032 on development. It fails one '
    'cell: on validation its win-family slope is 1.174 against C6\'s 1.036, 0.138 further from 1, more than the '
    '0.05 allowed. The win family has 672 validation events and borrows the 1X/X2 slope at its 0.85 bound, which flattens the win '
    'forecasts more than they need. Under the rule C6S is not declared; nothing is tuned after the figure.',
    '- w settled at 0.85 to 0.90 (frozen 0.90; 0.80 on development plus validation) and k at 1, so every fitted '
    'slope sits at the 0.85 bound: the data wanted more flattening than the bound allows.',
    '- Practical comparison, historical (15 picks a day, mostly priced from M): C6-NL0 moves picks from AH plus '
    'lines to AH 0 and minus lines (48% to 39% plus, 19% to 28% zero and minus) with no measurable change in the '
    'no-loss rate (+0.1 points) and a lower strict win rate (-0.9). C6S shifts less (44% / 22% over both periods; on validation 54% / 10%, more plus lines than C6) and '
    'raises the strict win rate (+1.8 points, +0.8 to +2.8) and the return per bet (+0.9%, +0.1 to +1.6) over both '
    'periods. The master would change by 1 pick (C6-NL0) or 23 (C6S) out of 4,258.',
    '- Practical comparison, live runs (picks only): C6-NL0 and C6S both move picks from AH plus '
    'to AH 0 and minus lines (C6 45% / 17%, C6-NL0 39% / 24%, C6S 40% / 23%), change 71 and 88 value picks in about '
    '20 of 46 runs, and would change 5 and 3 of 454 master picks. Their outcomes stay unread until after the holdout '
    'score.',
]


C6S2_READING = [  # written after the figures were computed (record only)
    '## Reading the result (for the record)', '',
    '- C6S2 differs from C6S only in the win family, so its other families, w (frozen 0.90; 0.80 on development plus '
    'validation) and k (1) are those of C6S, and its AH all lines figures are the same (development +0.0032, '
    'validation +0.0025).',
    '- The validation slope of the win family is 1.001 against 1.036 for C6 (C6S: 1.174), and its level is within '
    '1.2 points of observed. No-loss log loss: development +0.0054 (+0.0034 to +0.0074), validation +0.0040 (+0.0002 '
    'to +0.0077), against +0.0055 and +0.0040 for C6S.',
    '- These periods were read before the fix was made, so they show only that it does what it was made to do. The '
    'first forward holdout decides, with C6-NL0 in the same declaration.',
]


def c6s_report(model: str = C6S) -> str:
    prefix = VARIANTS[model]['prefix']
    models = ('C6-NL0', model)
    dev = json.loads((OUT / f'{prefix}_development.json').read_text(encoding='utf-8'))
    val = json.loads((OUT / f'{prefix}_validation.json').read_text(encoding='utf-8'))
    choice = json.loads((OUT / f'{prefix}_choice.json').read_text(encoding='utf-8'))
    freeze = json.loads((OUT / f'{prefix}_frozen_parameters.json').read_text(encoding='utf-8'))
    eligible = choice.get('eligible', choice.get('eligible_under_c6s_rule')) or []
    head = (['# Phase 12 step B8: C6S, one combined domestic research model, against C6', '',
             'Generated by `scripts/research_no_loss_model.py --c6s --report`. Rule: [c6s_rule.md](c6s_rule.md), '
             'committed and pushed before any figure. C6S was designed after B2\'s and B7\'s results, so neither period '
             'here is fresh evidence for it, and C6-NL0\'s figures are B7\'s. Offline; no holdout, forward-holdout or '
             'European-holdout match read (run end 16 Jan 2026). Events, prices and base models are B2\'s. Gains are C6 '
             'minus model (positive: the model is better).', '',
             f"**Outcome: {choice['outcome']}.** Eligible: {', '.join(eligible) or 'none'}.", '',
             *C6S_READING, ''] if model == C6S else
            ['# Phase 12 step B8: C6S2 (C6S with level-only wins), for the record', '',
             'Generated by `scripts/research_no_loss_model.py --c6s2 --report`. C6S2 is C6S (c6s_rule.md) unchanged '
             'except the win family: level-only, its own intercept with the slope fixed at 1, no borrowed 1X/X2 slope '
             '(Paul, 8 Dec 2026; docs/plan.md Phase 12 step B8). **A deliberate post-hoc fix**, made after C6S\'s '
             'validation win slope was read (c6s_report.md), so neither period here is evidence for it: the first '
             'forward holdout decides (evaluation/declarations/c6_nl0_c6s2_forward_holdout.json). Same events, base '
             'models, procedures and tables as C6S; C6-NL0\'s figures are B7\'s. Offline; no holdout, '
             'forward-holdout or European-holdout match read. Gains are C6 minus model.', '',
             f"**{choice['outcome']}.** C6S\'s eligibility conditions, for the record: "
             f"{', '.join(eligible) or 'none'} would meet them.", '', *C6S2_READING, ''])
    lines = [*head,
             '## Eligibility for the first forward holdout', '',
             '| Model | (1) Development gain, no-loss log loss | 95% low | (1) | (2) Validation gain | (2) | '
             '(3) Level and slope dev / val | Eligible |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for name, v in choice['candidates'].items():
        lines.append(f"| {name} | {v['development_gain']:+.5f} | {v['development_low_95']:+.5f} | "
                     f"{'pass' if v['1_development_clear'] else 'fail'} | {v['validation_gain']:+.5f} | "
                     f"{'pass' if v['2_validation_not_negative'] else 'fail'} | "
                     f"{'pass' if v['3_check_development'] else 'fail'} / "
                     f"{'pass' if v['3_check_validation'] else 'fail'} | {'yes' if v['eligible'] else 'no'} |")
    for period, s in (('Development', dev), ('Validation', val)):
        b = s['blend']
        lines += ['', f"## {period} ({s['dates'][0]} to {s['dates'][1]}): {s['events']} events, {s['fixtures']} "
                      f"fixtures, {s['weeks']} weeks", '',
                  f"{model} on the blend: {b['fixtures']} fixtures ({100 * b['fixture_share']:.0f}%), {b['events']} events; "
                  f"C6 fallback: {b['c6_fallback_fixtures']} fixtures. Priced from M: {100 * s['priced_from_m']:.0f}% of "
                  'events.', '',
                  '| Model | No-loss log loss | Brier | Gain, log loss (95%) | Gain, Brier (95%) | AH all gain (95%) | '
                  'Level and slope |', '| --- | --- | --- | --- | --- | --- | --- |',
                  f"| C6 | {s['log_loss']['C6']:.5f} | {s['brier']['C6']:.5f} | — | — | — | "
                  f"{'pass' if s['C6_check']['passes'] else 'fail'} (levels) |"]
        for name, c in s['candidates'].items():
            lines.append(f"| {name} | {s['log_loss'][name]:.5f} | {s['brier'][name]:.5f} | "
                         f"{_g(c['no_loss_log_loss'])} | {_g(c['no_loss_brier'])} | "
                         f"{_g(c['ah_all']) if 'interval_95' in (c['ah_all'] or {}) else 'same as C6'} | "
                         f"{'pass' if c['check']['passes'] else 'fail'} |")
        lines += ['', 'Per line family: level (forecast minus observed, points) and slope (C6\'s slope); a cell that '
                      'fails the check is marked:', '',
                  '| Model | ah_plus | ah_zero_minus | win | dc |', '| --- | --- | --- | --- | --- |']
        for name in ('C6', *s['candidates']):
            check = s['C6_check'] if name == 'C6' else s['candidates'][name]['check']
            cells = []
            for fam in nlc.FAMILIES:
                e = check['families'][fam]
                fail = [] if name == 'C6' else [k for k, ok in (('level', e['level_passes']),
                                                               ('slope', e['slope_passes'])) if not ok]
                cells.append(f"{100 * e['level_gap']:+.1f}; {e['slope']:.3f} ({e['base_slope']:.3f})"
                             + (f" **fails {' and '.join(fail)}**" if fail else ''))
            lines.append(f"| {name} | " + ' | '.join(cells) + ' |')
        lines += ['', 'No-loss levels by line family (mean forecast; observed):', '',
                  f'| Family | Events | Observed | C6 | C6-NL0 | {model} |', '| --- | --- | --- | --- | --- | --- |']
        for fam, e in s['levels'].items():
            lines.append(f"| {fam} | {e['events']} | {e['observed']:.3f} | {e['C6']:.3f} | {e['C6-NL0']:.3f} | "
                         f"{e[model]:.3f} |")
        lines += ['', 'By league (no-loss log loss gain, 95%):', '', f'| League | C6-NL0 | {model} |',
                  '| --- | --- | --- |']
        for lg in sorted(s['candidates']['C6-NL0']['leagues']):
            lines.append(f"| {lg} | " + ' | '.join(_g(s['candidates'][n]['leagues'][lg]['log_loss'])
                                                   for n in models) + ' |')
        ws = s['windows']
        lines += ['', f'{model}\'s w and k per window: ' + ', '.join(
            f"{w['origin'][:10]}{' (frozen)' if w['frozen'] else ''} w={w['w']:.2f} k={w['k']:.2f}" for w in ws[-6:])
            + (f" (last 6 of {len(ws)} windows; all in {prefix}_{period.lower()}.json)" if len(ws) > 6 else '') + '.']
    c = freeze[model]
    lines += ['', f'## Development-plus-validation freeze ({prefix}_frozen_parameters.json; for the declaration and the '
                  'live replay)', '', f"{model}: w = {c['w']:.2f}, k = {c['k']:.2f}.", '',
              '| Group | ah_plus a; b | ah_zero_minus a; b | win a; b | dc a; b |', '| --- | --- | --- | --- | --- |']
    for group, fams in c['groups'].items():
        lines.append(f"| {group} | " + ' | '.join(
            f"{fams[f]['a']:+.3f}; {fams[f]['b']:.3f}{' (identity)' if fams[f]['identity'] else ''}"
            for f in nlc.FAMILIES) + ' |')
    lines += ['', 'C6-NL0 intercepts: ' + ', '.join(f"{f} {v['a']:+.3f}" for f, v in freeze['C6-NL0']['families'].items())
              + '.']
    lines += c6s_practical_lines(model)
    lines += ['', '## Leakage checks (all must be zero)', '']
    lines += [f"- {k}: {v}" for k, v in val['leakage_checks'].items()]
    lines.append('- live_run_outcomes_read: 0 (the live comparison opens no result or grade file)')
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------
# Step B8.4: the first forward holdout, scored once (evaluation/declarations/c6_nl0_c6s2_forward_holdout.json)
# ---------------------------------------------------------------------------

HOLDOUT_DECLARATION = REPO / 'evaluation' / 'declarations' / 'c6_nl0_c6s2_forward_holdout.json'
HOLDOUT_PERIOD = 'eight-leagues-from-2026-10-11-v1'
HOLDOUT_MODELS = ('C6-NL0', C6S2)
HOLDOUT_ALPHA = 0.05 / len(HOLDOUT_MODELS)  # Bonferroni over the two models declared
HOLDOUT_FROZEN = OUT / 'c6s2_frozen_parameters.json'
HOLDOUT_FROZEN_SHA256 = 'e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45'
HOLDOUT_KEEP = frozenset({'C', 'C6', 'D', 'M'})  # C6 makes the forward run keep every earlier match for the fits
HOLDOUT_OUT = OUT / 'forward_holdout'
HOLDOUT_MINIMUM = {'fixtures': 300, 'weeks': 6}


def holdout_freeze() -> dict:
    """The declaration's frozen parameters: the file it names, refused if its bytes changed."""
    raw = HOLDOUT_FROZEN.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HOLDOUT_FROZEN_SHA256:
        raise ValueError('c6s2_frozen_parameters.json differs from the file the declaration froze')
    return json.loads(raw)


def forward_config():
    """The forward run's config (in memory): the first forward holdout is the run's holdout phase."""
    raw = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    cfg = eh.forward_run_config(raw, REPO / '.football_cache', HOLDOUT_PERIOD)
    return cfg, pd.Timestamp(cfg['end_exclusive'])


def forward_league(league: str, cache: str, cfg: dict):
    """One league of the forward run, holdout phase included: evaluate_league's records and research rows, and every
    priced holdout match's fixture exactly as evaluate_league builds a master row (eh.master_inputs on the same
    matrices, identity and period-bookmaker quote; evaluation_harness.master_league). evaluate_league refuses master
    rows in a holdout run, so the matrices are taken from its own candidates() call, unchanged."""
    captured = []
    original = eh.candidates

    def recording(row, *args, **kwargs):
        out = original(row, *args, **kwargs)
        captured.append((row, out[0], out[2]))
        return out
    eh.candidates = recording
    try:
        result = eh.evaluate_league(league, cache, cfg, True, set(HOLDOUT_KEEP))
    finally:
        eh.candidates = original
    fixtures = []
    for row, matrices, extra in captured:
        date = row.Date
        kept = {k: v for k, v in matrices.items() if k in HOLDOUT_KEEP}
        quote = eh.book_prices(row, extra['market_book']) if extra.get('market_book') else None
        if eh.phase(date, league, cfg) != 'holdout' or quote is None or not {'C', 'D', 'M'} <= set(kept):
            continue
        identity = {'league': league, 'date': date.date().isoformat(),
                    'week': f'{date.isocalendar().year}-W{date.isocalendar().week:02d}',
                    'fixture_key': '|'.join((league, date.date().isoformat(), row.HomeTeam, row.AwayTeam)),
                    'phase': 'holdout', 'market_book': extra.get('market_book', '')}
        fixtures.append(eh.master_inputs(identity, kept, quote, row))
    return fixtures, result[0], result[6]


def frozen_xg_rates(rates, feature, fit, s):
    """C6F2xg's rates for one fixture under the frozen development fit (as the live replay applies it)."""
    scales = {k: tuple(v) for k, v in fit['scales'].items()}
    return [float(x) for x in rf.adjusted_rates(np.asarray(rates, float), fit, rf.vectors(feature, s, scales), s)]


def forward_inputs(workers=None) -> dict:
    """Everything the score needs from the forward run: holdout fixtures, C6's and C6F2xg's margins, C6S2's blend
    inputs per holdout fixture (frozen xG coefficients), C6's AH records, coverage and the leakage checks."""
    from concurrent.futures import ProcessPoolExecutor
    cfg, end = forward_config()
    cache = REPO / '.football_cache'
    freeze = holdout_freeze()
    fixtures, records, research = [], [], []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(forward_league, league, str(cache), cfg) for league in cfg['leagues']]
        for future in futures:
            f, r, x = future.result()
            fixtures += f; records += r; research += x
    research, low, windows = eh.c6_walk_forward(research, cfg, end)
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, cache, end, True), cfg)
    recorder = fpc.Recorder(ff.FotmobFeaturesV2(base))
    values = rf.research_values(research, recorder, base.store)
    s = rf.spec(['xg'])
    features = rf.candidate_features(values, s)
    adjusted, fits = rf.walk_forward(research, features, s, eh.fold_windows(cfg, end), pd.Timestamp(cfg[rf.FIT_END]),
                                     rf.PRIOR_SD)
    fit = freeze['C6F2xg_fit']
    xg_rates = [frozen_xg_rates(r['goal_rates'], features[i], fit, s) if features[i] is not None
                else [float(v) for v in r['goal_rates']] for i, r in enumerate(research)]
    r6, _, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, fpc.KEEP)
    _, _, xg_margins, coverage = fpc.candidate_rows(research, low, windows, xg_rates, features, XG)
    c6_margins = fpc.c6_margins(research, low, windows)
    rows = {}
    for window in windows:
        for i in window['scored']:
            r = research[i]
            if r['identity']['phase'] != 'holdout':
                continue
            rows[r['identity']['fixture_key']] = {
                'identity': r['identity'], 'rates': [float(x) for x in r['goal_rates']], 'xg_rates': xg_rates[i],
                'low': low[i], 'slope': window['slope'], 'goals': (int(r['home_goals']), int(r['away_goals'])),
                'fresh': features[i] is not None}
    keys = ('alpha_npxg_for', 'alpha_npxg_against', 'alpha_finishing', 'alpha_goalkeeping', 'gamma_npxg_for',
            'gamma_npxg_against', 'gamma_finishing', 'gamma_goalkeeping')
    start = pd.Timestamp(cfg[eh.FORWARD_RUN]['start'])
    holdout_fits = [x for x in fits if pd.Timestamp(x['origin']) >= start]
    stop = pd.Timestamp(cfg['forward_holdout_2']['start']) if 'forward_holdout_2' in cfg else end
    store = base.store
    leakage = {
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'fixtures_on_or_after_forward_holdout_2': sum(pd.Timestamp(f['date']) >= stop for f in fixtures),
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= end for r in research),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= pd.Timestamp(end, tz='UTC') for m in store.matches),
        'stored_european_holdout_matches_read': sum(fpc.in_european_holdout(m, cfg) for m in store.matches),
        'xg_fits_reading_rows_on_or_after_fit_end': sum(x['fit_rows_last_date'] is not None
                                                        and x['fit_rows_last_date'] >= cfg[rf.FIT_END] for x in fits),
        'holdout_xg_folds_not_equal_to_frozen_fit': sum(any(abs(float(x[k]) - float(fit[k])) > 1e-9 for k in keys)
                                                        for x in holdout_fits),
    }
    return {'cfg': cfg, 'end': end, 'fixtures': fixtures, 'margins': {'C6': c6_margins, XG: xg_margins},
            'rows': rows, 'records': [*records, *r6], 'coverage': dict(coverage), 'leakage': leakage,
            'holdout_xg_folds': len(holdout_fits), 'freeze': freeze}


def holdout_events(fixtures, margins, fresh, lines) -> pd.DataFrame:
    """events() on the holdout fixtures: every bet priced in (1.20, 2.00] on each holdout fixture C6 and C6F2xg
    forecast, each base model's no-loss chance and the outcome."""
    from ah_close_backtest import settle
    rows = []
    for f in fixtures:
        key = f['fixture_key']
        if f['phase'] != 'holdout' or key not in margins['C6'] or key not in margins[XG]:
            continue
        for o in sup.ladder_offers(f, lines):
            if not sup.LOW < o['price'] <= sup.HIGH:
                continue
            won, lost = settle(f['margin'] if o['side'] == 'home' else -f['margin'], o['line'])
            rows.append({'fixture_key': key, 'league': f['league'], 'week': str(f['week']),
                         'kickoff': pd.Timestamp(f['date']), 'phase': 'holdout',
                         'market': o['market'], 'side': o['side'], 'line': o['line'], 'price': o['price'],
                         'price_kind': o['kind'], 'family': nlc.family(o['market'], o['line']),
                         'y': int(won * (o['price'] - 1) - lost >= -1e-12), 'fresh_features': bool(fresh.get(key)),
                         'p_C6': no_loss_probability(margins['C6'][key], o['side'], o['line'])})
    if not rows:
        raise ValueError('no holdout event')
    return pd.DataFrame(rows).sort_values(['kickoff', 'fixture_key', 'market']).reset_index(drop=True)


def holdout_probabilities(frame: pd.DataFrame, rows: dict, freeze: dict, c6_margins: dict) -> tuple:
    """C6-NL0's and C6S2's frozen no-loss probabilities on the holdout events, and C6S2's margins per fixture (C6's
    for a fallback fixture)."""
    nl0 = freeze['C6-NL0']['families']
    frame['p_C6-NL0'] = [float(nlc.apply([p], (nl0[f]['a'], 1.0))[0]) for p, f in zip(frame.p_C6, frame.family)]
    w = float(freeze[C6S2]['w'])
    margins = {k: margins_of(blended_matrix(rows[k], w)) if rows[k]['fresh'] else c6_margins[k]
               for k in sorted(set(frame.fixture_key))}
    raw = np.array([no_loss_probability(margins[k], s, l) if rows[k]['fresh'] else p
                    for k, s, l, p in zip(frame.fixture_key, frame.side, frame.line, frame.p_C6)], float)
    frame[f'p_{C6S2}_raw'] = raw
    frame[f'p_{C6S2}'] = nlc.apply_c6s(raw, frame.family.to_numpy(), frame.fresh_features.to_numpy(bool),
                                       freeze[C6S2]['groups'])
    return frame, margins


def comparison_c6s2(frame: pd.DataFrame, rows: dict, c6_margins: dict) -> tuple:
    """The live comparison baseline C6S2 (evaluation_harness.COMPARISON_BASELINES; C6S2 everywhere, 9 Dec 2026) on
    any scored events frame (columns fixture_key, side, line, family, fresh_features, p_C6; development or validation
    rows: never a holdout a candidate has not declared): adds p_C6S2_raw and p_C6S2 from the frozen live parameters
    (research_no_loss_live.parameters(), the file the release names), exactly as holdout_probabilities priced it, and
    returns (frame, C6S2's margins per fixture). Future research candidates report against it beside C6."""
    import research_no_loss_live as nll
    if frame.get('phase', pd.Series(dtype=object)).astype(str).eq('holdout').any():
        raise ValueError('comparison_c6s2 scores development and validation rows only')
    return holdout_probabilities(frame, rows, nll.parameters(), c6_margins)


def comparison_c6s2_ah(inputs: dict, records: list = ()) -> pd.DataFrame:
    """AH all lines fixture scores of the live comparison baseline C6S2 (its blended grid at the frozen live w) on the
    rows of `inputs` (c6s_inputs' shape, development and validation), beside any harness score `records` given (C6's,
    a candidate's) on the same fixtures."""
    import research_backtest as rb
    import research_no_loss_live as nll
    if any(r['identity'].get('phase') == 'holdout' for r in inputs['rows'].values()):
        raise ValueError('comparison_c6s2_ah scores development and validation rows only')
    w = float(nll.parameters()[nll.LIVE]['w'])
    recs = []
    for _, r in sorted(inputs['rows'].items()):
        recs.extend(rb.score_fixture(r['identity'], {C6S2: blended_matrix(r, w)}, *r['goals']))
    scores = eh.fixture_scores([*records, *recs])
    return scores.loc[scores.group.eq('AH all') & scores.fixture_key.isin(set(inputs['rows']))]


def holdout_ah(inputs: dict, w: float) -> pd.DataFrame:
    """AH all lines fixture scores on the holdout: C6 (the harness's) and C6S2's blended grid at the frozen w."""
    import research_backtest as rb
    recs = []
    for k, r in sorted(inputs['rows'].items()):
        recs.extend(rb.score_fixture(r['identity'], {C6S2: blended_matrix(r, w)}, *r['goals']))
    scores = eh.fixture_scores([*inputs['records'], *recs])
    return scores.loc[scores.group.eq('AH all') & scores.candidate.isin(['C6', C6S2])
                      & scores.fixture_key.isin(set(inputs['rows']))]


def holdout_verdict(frame: pd.DataFrame, model: str) -> dict:
    """The declaration's three conditions for one model (the sample minimum is judged once for both)."""
    log = gain(frame, model, 'log_loss', HOLDOUT_ALPHA)
    check = c6s_check(frame, model)
    one = log['mean_gain'] is not None and log['mean_gain'] >= 0
    two = all(f.get('level_passes', False) for f in check['families'].values())
    three = all(f.get('slope_passes', False) for f in check['families'].values())
    return {'no_loss_log_loss': log, 'brier': gain(frame, model, 'brier', HOLDOUT_ALPHA),
            'families': check['families'], '1_no_loss_log_loss': bool(one), '2_levels': bool(two),
            '3_slopes': bool(three), 'passes': bool(one and two and three)}


def holdout_outcome(sample_met: bool, passes: dict) -> dict:
    """The declaration's outcomes, read in order."""
    nl0, s2 = passes['C6-NL0'], passes[C6S2]
    if not sample_met or not (nl0 or s2):
        return {'name': 'neither_passes', 'decision': 'C6 stays. Nothing live changes; the report is saved.'}
    if nl0 and s2:
        return {'name': 'both_pass', 'decision': 'C6S2 is preferred.'}
    if nl0:
        return {'name': 'only_c6_nl0_passes', 'decision': 'C6-NL0.'}
    return {'name': 'only_c6s2_passes', 'decision': 'C6S2.'}


def holdout_count() -> dict:
    """scripts/forward_holdout_count.py on the first forward holdout: dates, teams and Bet365 prices only."""
    sys.path.insert(0, str(REPO / 'scripts'))
    import forward_holdout_count as fhc
    raw = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    return fhc.count(raw, REPO / '.football_cache')


def holdout_setup(cfg) -> dict:
    """The frozen setup: the harness's fingerprint (code, config, data) plus this scorer's files."""
    setup = eh.setup_fingerprint(cfg, REPO / '.football_cache')
    extra = ['scripts/research_no_loss_model.py', 'scripts/research_no_loss_support.py',
             'scripts/research_no_loss_c6s_shortlist.py', 'scripts/fotmob_phase10_candidates.py',
             'research_no_loss_calibration.py', 'research_fotmob_v2.py', 'fotmob_features.py',
             'fotmob_features_v2_config.json', 'evaluation/research_no_loss_model/c6s2_frozen_parameters.json']
    parts = {**setup['parts'], **{name: eh.file_sha256(REPO / name) for name in extra}}
    return {'sha256': hashlib.sha256(json.dumps({'parts': parts, 'config': {k: v for k, v in cfg.items()}},
                                                sort_keys=True, default=str).encode()).hexdigest(), 'parts': parts}


def run_holdout(workers=None) -> dict:
    """Score the declaration once: refused if either model is already in the forward ledger or the count is short."""
    import subprocess
    from datetime import datetime, timezone
    declaration_bytes = HOLDOUT_DECLARATION.read_bytes()
    declaration = json.loads(declaration_bytes)
    if declaration['candidates'] != list(HOLDOUT_MODELS) or declaration['holdout_period'] != HOLDOUT_PERIOD:
        raise ValueError('the declaration does not name C6-NL0 and C6S2 on the first forward holdout')
    raw_cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    ledger_path = eh.forward_ledger(raw_cfg, HOLDOUT_PERIOD)
    ledger = json.loads(ledger_path.read_text(encoding='utf-8')) if ledger_path.exists() else []
    if any(e['candidate'] in HOLDOUT_MODELS for e in ledger):
        raise ValueError('C6-NL0 or C6S2 has already been scored on the first forward holdout')
    freeze = holdout_freeze()
    count = holdout_count()
    HOLDOUT_OUT.mkdir(parents=True, exist_ok=True)
    (HOLDOUT_OUT / 'count.json').write_text(json.dumps(count, indent=1, default=str) + '\n', encoding='utf-8',
                                            newline='\n')
    if count['priced_fixtures'] < HOLDOUT_MINIMUM['fixtures'] or count['weeks'] < HOLDOUT_MINIMUM['weeks']:
        print(json.dumps(count, indent=1, default=str))
        raise SystemExit('the count is short of 300 fixtures over 6 weeks: nothing scored')
    inputs = forward_inputs(workers)
    if any(inputs['leakage'][k] for k in inputs['leakage'] if k != 'holdout_xg_folds_not_equal_to_frozen_fit'):
        raise ValueError(f"leakage check failed: {inputs['leakage']}")
    cfg = inputs['cfg']
    lines = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']['lines']
    fresh = {k: r['fresh'] for k, r in inputs['rows'].items()}
    frame = holdout_events(inputs['fixtures'], inputs['margins'], fresh, lines)
    frame, c6s2_margins = holdout_probabilities(frame, inputs['rows'], freeze, inputs['margins']['C6'])
    fixtures = frame.drop_duplicates('fixture_key')
    weeks = int(frame.week.nunique())
    sample_met = len(fixtures) >= HOLDOUT_MINIMUM['fixtures'] and weeks >= HOLDOUT_MINIMUM['weeks']
    models = {m: holdout_verdict(frame, m) for m in HOLDOUT_MODELS}
    outcome = holdout_outcome(sample_met, {m: v['passes'] and sample_met for m, v in models.items()})
    ah = holdout_ah(inputs, float(freeze[C6S2]['w']))
    ah = ah.loc[ah.fixture_key.isin(set(frame.fixture_key))]
    ah_gain = {'paired_95': eh.paired(ah, 'C6', C6S2),
               'bonferroni': fpc.bonferroni_interval(ah, 'C6', C6S2, HOLDOUT_ALPHA)} if len(ah) else None
    by_league = {league: {m: gain(g, m, 'log_loss', HOLDOUT_ALPHA) for m in HOLDOUT_MODELS}
                 for league, g in frame.groupby('league')}
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip()
    setup = holdout_setup(cfg)
    declaration_sha = hashlib.sha256(declaration_bytes).hexdigest()
    result = {
        'declaration': str(HOLDOUT_DECLARATION.relative_to(REPO)).replace('\\', '/'),
        'declaration_sha256': declaration_sha, 'setup_sha256': setup['sha256'], 'source_commit': commit,
        'holdout_period': HOLDOUT_PERIOD, 'run_end_exclusive': inputs['end'].date().isoformat(),
        'count': count, 'events': int(len(frame)), 'fixtures': int(len(fixtures)), 'weeks': weeks,
        'sample_minimum_met': bool(sample_met),
        'events_by_family': {k: int(v) for k, v in frame.family.value_counts().sort_index().items()},
        'c6s2_groups': {'blend_fixtures': int(fixtures.fresh_features.sum()),
                        'c6_fallback_fixtures': int((~fixtures.fresh_features).sum()),
                        'blend_events': int(frame.fresh_features.sum())},
        'priced_from_m_share': float(frame.price_kind.eq(sup.FROM_M).mean()) if len(frame) else None,
        'models': models, 'c6_families': c6s_check(frame, 'C6')['families'],
        'outcome': outcome, 'ah_all': {'C6S2_minus': ah_gain, 'C6-NL0': 'C6-NL0 prices on C6 grid: same as C6'},
        'by_league': by_league, 'leakage': inputs['leakage'], 'holdout_xg_folds': inputs['holdout_xg_folds'],
        'coverage': inputs['coverage'], 'scored_at_utc': datetime.now(timezone.utc).isoformat()}
    (HOLDOUT_OUT / 'holdout.json').write_text(json.dumps(result, indent=1, default=str) + '\n', encoding='utf-8',
                                              newline='\n')
    with open(HOLDOUT_OUT / 'events.pkl', 'wb') as handle:  # the practical comparison reads the scored events
        pickle.dump({'frame': frame, 'fixtures': inputs['fixtures'], 'margins': inputs['margins'],
                     'c6s2_margins': c6s2_margins, 'lines': lines}, handle)
    for model in HOLDOUT_MODELS:
        ledger.append({'candidate': model, 'baseline': 'C6', 'declaration_sha256': declaration_sha,
                       'setup_sha256': setup['sha256'], 'source_commit': commit, 'holdout_fixtures': int(len(fixtures)),
                       'passes_holdout_gate': bool(models[model]['passes'] and sample_met),
                       'holdout_period': HOLDOUT_PERIOD, 'scored_at_utc': result['scored_at_utc']})
    ledger_path.write_text(json.dumps(ledger, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: result[k] for k in ('fixtures', 'events', 'weeks', 'sample_minimum_met', 'outcome')},
                     indent=1, default=str))
    for m in HOLDOUT_MODELS:
        v = models[m]
        print(m, v['no_loss_log_loss'].get('mean_gain'), v['1_no_loss_log_loss'], v['2_levels'], v['3_slopes'])
    return result


HOLDOUT_READING = (  # written after the score was read (record only)
    'Both models pass condition 1 (C6S2 clear of zero even at 97.5%) and condition 3, and both fail condition 2: on '
    'these matches C6 itself is 3.5 points high on AH plus lines and 9.2 low on wins (on development it was 0.3 low '
    'and 4.8 low), so intercepts fixed on development plus validation move AH 0 and minus lines and wins most of the '
    'way but leave AH plus lines and 1X/X2 about 3.7 points high and wins about 5 points low. The win family has 272 '
    'events, so its level carries a standard error of about 3 points.')


def holdout_report() -> str:
    """forward_holdout/report.md from holdout.json (the score) and practical.json (reported only)."""
    h = json.loads((HOLDOUT_OUT / 'holdout.json').read_text(encoding='utf-8'))
    practical_path = HOLDOUT_OUT / 'practical.json'
    p = json.loads(practical_path.read_text(encoding='utf-8')) if practical_path.exists() else None
    c = h['count']
    lines = ['# Phase 12 step B8.4: C6-NL0 and C6S2 on the first forward holdout, scored once', '',
             f"Declaration `{h['declaration']}` (sha256 {h['declaration_sha256'][:16]}), committed and pushed before any "
             f"holdout row was read; scored once on {h['scored_at_utc'][:16]} UTC from commit {h['source_commit'][:9]} "
             f"(setup {h['setup_sha256'][:16]}); recorded in evaluation/forward_holdout_ledger.json. Period "
             f"{c['start']} to {c['last_match_date']} (Bet365), run end {h['run_end_exclusive']}; forward holdout 2 and "
             'the European holdout not read. Gains are C6 minus model (positive = model better); intervals at 97.5% '
             '(Bonferroni over the two models), whole weeks resampled.', '',
             f"**Outcome: {h['outcome']['name'].replace('_', ' ')}. {h['outcome']['decision']}**", '',
             HOLDOUT_READING, '',
             f"Sample: {h['fixtures']} fixtures, {h['events']} events, {h['weeks']} weeks (count before scoring: "
             f"{c['priced_fixtures']} priced fixtures, {c['weeks']} weeks; minimum 300 and 6: "
             f"{'met' if h['sample_minimum_met'] else 'not met'}). Events by family: "
             + ', '.join(f'{k} {v}' for k, v in h['events_by_family'].items())
             + f". C6S2 on the blend: {h['c6s2_groups']['blend_fixtures']} fixtures, C6 fallback "
             f"{h['c6s2_groups']['c6_fallback_fixtures']}. Priced from M: {100 * h['priced_from_m_share']:.0f}% of events.",
             '', '## The three conditions', '',
             '| Model | (1) No-loss log loss gain (97.5%) | (1) | (2) Levels within 2 points | (3) Slopes | Passes |',
             '| --- | --- | --- | --- | --- | --- |']
    for m, v in h['models'].items():
        log = v['no_loss_log_loss']
        lo, hi = log['interval_bonferroni']
        yes = {True: 'pass', False: 'fail'}
        lines.append(f"| {m} | {log['mean_gain']:+.5f} ({lo:+.5f} to {hi:+.5f}) | {yes[v['1_no_loss_log_loss']]} | "
                     f"{yes[v['2_levels']]} | {yes[v['3_slopes']]} | {'yes' if v['passes'] else 'no'} |")
    lines += ['', 'Per line family: level (mean forecast minus observed, points) and slope (C6\'s slope on the same '
              'events); a failing cell is marked:', '', '| Model | ' + ' | '.join(nlc.FAMILIES) + ' |',
              '| --- |' + ' --- |' * len(nlc.FAMILIES)]
    c6 = h['c6_families']
    lines.append('| C6 | ' + ' | '.join(f"{100 * c6[f]['level_gap']:+.1f}; {c6[f]['slope']:.3f}" for f in nlc.FAMILIES)
                 + ' |')
    for m, v in h['models'].items():
        cells = []
        for f in nlc.FAMILIES:
            x = v['families'][f]
            cells.append(f"{100 * x['level_gap']:+.1f}{'' if x['level_passes'] else ' (fails)'}; {x['slope']:.3f}"
                         f"{'' if x['slope_passes'] else ' (fails)'} ({x['base_slope']:.3f})")
        lines.append(f'| {m} | ' + ' | '.join(cells) + ' |')
    lines += ['', 'Observed no-loss rates: ' + ', '.join(f"{f} {c6[f]['observed_rate']:.3f} ({c6[f]['events']} events)"
                                                        for f in nlc.FAMILIES) + '.', '', '## Reported only', '']
    for m, v in h['models'].items():
        b = v['brier']
        lines.append(f"- {m} no-loss Brier gain: {b['mean_gain']:+.5f} ({b['interval_bonferroni'][0]:+.5f} to "
                     f"{b['interval_bonferroni'][1]:+.5f}).")
    ah = (h['ah_all'] or {}).get('C6S2_minus') or {}
    if ah:
        pr = ah['paired_95']
        lines.append(f"- AH all lines, C6 minus C6S2: {pr['mean_gain']:+.5f} (95% {pr['interval_95'][0]:+.5f} to "
                     f"{pr['interval_95'][1]:+.5f}; 97.5% {ah['bonferroni'][0]:+.5f} to {ah['bonferroni'][1]:+.5f}), "
                     f"{pr['fixtures']} fixtures. C6-NL0 prices on C6's grid, so its AH all lines are C6's.")
    lines += ['', '| League | C6-NL0 gain (97.5%) | C6S2 gain (97.5%) |', '| --- | --- | --- |']
    for league, v in h['by_league'].items():
        lines.append(f'| {league} | ' + ' | '.join(
            f"{v[m]['mean_gain']:+.5f}" + (f" ({v[m]['interval_bonferroni'][0]:+.5f} to {v[m]['interval_bonferroni'][1]:+.5f})"
                                           if 'interval_bonferroni' in v[m] else '') for m in HOLDOUT_MODELS) + ' |')
    if p is not None:
        e = p['support']['capped_15_per_day']['all']
        lines += ['', '## Practical comparison (reported only)', '',
                  f"(a) Step A3's support setup on the {p['support']['fixtures']} holdout fixtures (Bet365 real quotes, "
                  'the rest priced from M), the no-loss rule with each model\'s probabilities, 15 picks per kickoff day; '
                  'differences against C6, whole weeks resampled (95%). Points and percent per bet.', '',
                  '| List | Picks | No-loss rate | Strict win rate | Return per bet | Average odds | AH plus / AH 0 and minus / '
                  'wins / 1X-X2 | Also cagey tier |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
        for m in ('C6', 'C6-NL0', C6S2):
            f = e[m]
            mixes = ' / '.join(f"{100 * (v['share'] or 0):.0f}%" for v in f['market_mix'].values())
            lines.append(f"| {m} | {f['picks']} | {_ci(f['no_loss_rate_interval'], False)} | "
                         f"{_ci(f['strict_win_interval'], False)} | {_ci(f['return_interval'])} | {f['average_odds']:.3f} | "
                         f"{mixes} | {100 * f['also_nominated_by_cagey_tier']:.0f}% |")
        for m in ('C6-NL0', C6S2):
            d = e[f'{m}_minus_C6']
            lines.append(f"| {m} minus C6 | changed {d['picks']['only_model']} | {_ci(d['no_loss_rate'])} | "
                         f"{_ci(d['strict_win_rate'])} | {_ci(d['return_per_bet'])} | | | |")
        lg = p['live_graded']
        lines += ['', f"(b) The saved live runs ({lg['runs']}) rebuilt under each model (B8.2), graded on verified results "
                  f"for fixtures kicking off before {lg['kickoff_before']} only (graded {lg['graded_at_utc'][:16]} UTC):", '',
                  '| List | Picks | No-loss rate | Strict win rate | Return per bet | Average odds |',
                  '| --- | --- | --- | --- | --- | --- |']
        for m, f in lg['lists'].items():
            if not f.get('picks'):
                lines.append(f'| {m} | 0 | | | | |')
                continue
            lines.append(f"| {m} | {f['picks']} | {100 * f['no_loss_rate']:.1f} | {100 * f['strict_win_rate']:.1f} | "
                         f"{100 * f['return_per_bet']:+.1f} | {f['average_odds']:.3f} |")
        lines += ['', f"{lg['lists']['C6'].get('weeks', 0)} kickoff weeks only, and most of these runs predate the FotMob "
                  'store, so C6S2 mostly falls back to the grid of C6 there; too few weeks for a reliable interval.', '']
        for m, d in lg['against_C6'].items():
            parts = []
            for k, label in (('no_loss_rate', 'no-loss'), ('strict_win_rate', 'strict win'), ('return_per_bet', 'return')):
                x = d[k]
                rng = (f" ({100 * x['low']:+.1f} to {100 * x['high']:+.1f})" if x['low'] is not None else '')
                parts.append(f"{label} {100 * x['estimate']:+.1f}{rng}")
            lines.append(f'- {m} minus C6: ' + '; '.join(parts) + '.')
    lines += ['', '## Leakage checks (all zero)', '']
    lines += [f'- {k}: {v}' for k, v in h['leakage'].items()]
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--fixtures', type=Path)
    parser.add_argument('--period', choices=('development', 'validation'))
    parser.add_argument('--report', action='store_true')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--level', action='store_true', help='step B7: the level-only variants (level_rule.md)')
    parser.add_argument('--c6s', action='store_true', help='step B8: C6S and C6-NL0 against C6 (c6s_rule.md)')
    parser.add_argument('--c6s2', action='store_true', help='step B8: C6S2 (level-only wins) for the record')
    parser.add_argument('--live-parity', action='store_true', help='(re)measure live staleness into validation.json')
    parser.add_argument('--holdout', action='store_true',
                        help='step B8.4: score the declaration once (c6_nl0_c6s2_forward_holdout.json)')
    args = parser.parse_args(argv)
    if args.holdout and args.report:
        text = holdout_report()
        (HOLDOUT_OUT / 'report.md').write_text(text, encoding='utf-8', newline=chr(10))
        sys.stdout.reconfigure(encoding='utf-8')
        print(text)
        return 0
    if args.holdout:
        run_holdout(args.workers)
        return 0
    if args.live_parity:
        path = OUT / 'validation.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data['live_parity'] = live_staleness()
        path.write_text(json.dumps(data, indent=1, default=str) + chr(10), encoding='utf-8', newline=chr(10))
        print(json.dumps({k: v for k, v in data['live_parity'].items() if k != 'per_run'}, indent=1))
        return 0
    if args.report:
        name, text = (('c6s2_report.md', c6s_report(C6S2)) if args.c6s2 else ('c6s_report.md', c6s_report()) if args.c6s else ('level_report.md', level_report()) if args.level
                      else ('report.md', report()))
        (OUT / name).write_text(text, encoding='utf-8', newline='\n')
        sys.stdout.reconfigure(encoding='utf-8')
        print((OUT / name).read_text(encoding='utf-8'))
        return 0
    if args.c6s2:
        run_c6s(args.period, args.fixtures, args.workers, C6S2)
        return 0
    (run_c6s if args.c6s else run_level if args.level else run)(args.period, args.fixtures, args.workers)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
