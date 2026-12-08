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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--fixtures', type=Path)
    parser.add_argument('--period', choices=('development', 'validation'))
    parser.add_argument('--report', action='store_true')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--level', action='store_true', help='step B7: the level-only variants (level_rule.md)')
    parser.add_argument('--live-parity', action='store_true', help='(re)measure live staleness into validation.json')
    args = parser.parse_args(argv)
    if args.live_parity:
        path = OUT / 'validation.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data['live_parity'] = live_staleness()
        path.write_text(json.dumps(data, indent=1, default=str) + chr(10), encoding='utf-8', newline=chr(10))
        print(json.dumps({k: v for k, v in data['live_parity'].items() if k != 'per_run'}, indent=1))
        return 0
    if args.report:
        name, text = ('level_report.md', level_report()) if args.level else ('report.md', report())
        (OUT / name).write_text(text, encoding='utf-8', newline='\n')
        sys.stdout.reconfigure(encoding='utf-8')
        print((OUT / name).read_text(encoding='utf-8'))
        return 0
    (run_level if args.level else run)(args.period, args.fixtures, args.workers)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
