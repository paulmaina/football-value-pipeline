"""Asian handicap reliability study (Paul, 14 Dec 2026; Asian-handicap-only pipeline, Part 2). Evaluation only.

Rule fixed before any figure: evaluation/ah_reliability/rule.md. No-loss reliability per AH line band for the cagey
tier (D_pow2, D where its power fit fails) and the research view (live C6S2's calibrated no-loss), against the period
bookmaker's margin-free AH (M), and three AH-targeted candidates: K1 (cagey per-band calibration), L1 (cagey goal-margin
distribution anchored to the quoted main AH line) and R1 (research per-band calibration).

Inputs: Phase 13's build (scripts/master_reliability.py --stage build; development, validation and retrospective, the
holdouts never built). Stages:

    python scripts/ah_reliability.py --cache BUILD.pkl --stage development   # metrics, candidates' development verdicts
    python scripts/ah_reliability.py --cache BUILD.pkl --stage validation    # once: candidates that passed development

The holdout is opened only by a declaration for candidates passing both (rule.md); without one it is never built.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
from pathlib import Path
from typing import Mapping, Optional
from unittest import mock

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_ratio_backtest as mrb  # noqa: E402
import master_ratio_ladder_backtest as mrbl  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402

OUT = REPO / 'evaluation' / 'ah_reliability'
RULE = 'evaluation/ah_reliability/rule.md'
BANDS = ('minus_big', 'minus', 'zero', 'plus', 'plus_big')
BAND_LINES = {'minus_big': '<= -1.5', 'minus': '-1.25 to -0.25', 'zero': '0', 'plus': '+0.25 to +1.25',
              'plus_big': '>= +1.5'}
LOW, HIGH, GUARD = 1.20, 2.00, 1.15
CAGEY = 'D_pow2'
CANDIDATES = {'K1': 'cagey', 'L1': 'cagey', 'R1': 'research'}
ALPHA = 0.05 / len(CANDIDATES)
MIN_EVENTS = 300
MIN_FIXTURES = 30
LEVEL_GAP = 0.05
SLOPE_LOW, SLOPE_HIGH = 0.90, 1.10
FIT_END = pd.Timestamp('2025-07-01')
SAMPLES, SEED = 2000, 136
MODELS = ('cagey', 'research', 'M', 'K1', 'L1', 'R1')
LABELS = {'cagey': 'cagey tier (D_pow2)', 'research': 'research (C6S2)', 'M': 'benchmark M (margin-free)',
          'K1': 'K1 cagey per-band calibration', 'L1': 'L1 cagey anchored to the main AH line',
          'R1': 'R1 research per-band calibration'}
TOL = 1e-12


def band(line: float) -> str:
    line = float(line)
    if abs(line) < 1e-9:
        return 'zero'
    if line <= -1.5 + 1e-9:
        return 'minus_big'
    if line < 0:
        return 'minus'
    return 'plus_big' if line >= 1.5 - 1e-9 else 'plus'


def no_loss(mass) -> float:
    return float(mass[0] + mass[1] + mass[2])


def fair_home_odds(mass) -> float:
    win, loss = mass[0] + mass[1] / 2, mass[4] + mass[3] / 2
    return float(1 + loss / win) if win > 0 else math.inf


def tilted(distribution, s: float):
    margins, probs = (np.asarray(x, float) for x in distribution)
    w = probs * np.exp(s * (margins - margins.mean()))
    return margins, w / w.sum()


def anchor(distribution, ah) -> Optional[float]:
    """L1's tilt s: the cagey distribution's fair home price on the quoted main line equals the line's margin-free
    price (proportional de-vig of the pair). None without a usable pair or a solution."""
    try:
        line, ph, pa = (float(x) for x in ah)
    except (TypeError, ValueError):
        return None
    if not (ph > 1 and pa > 1 and math.isfinite(line)):
        return None
    target = ph * (1 / ph + 1 / pa)
    f = lambda s: fair_home_odds(eh._mass(tilted(distribution, s), 'home', line)) - target  # decreasing in s
    lo, hi = -4.0, 4.0
    if not (f(lo) > 0 > f(hi)):
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def is_half(line: float) -> bool:
    return abs(abs(line * 2) % 2 - 1) < 1e-9


def fixture_events(fixture: Mapping, view: Mapping, rule: Mapping, groups: Mapping) -> list:
    """Every AH ladder offer of one fixture (any price), each view's no-loss probability, the benchmark and the
    outcome. Prices decide only which offers are events (in_window), the picks and their returns."""
    from ah_close_backtest import settle
    cagey_margins = fixture.get(CAGEY) or fixture['D']
    fresh = bool(view.get('fresh')) and view.get('margins') is not None
    research_margins = view['margins'] if fresh else fixture.get('C6')
    s = anchor(cagey_margins, fixture.get('ah'))
    anchored = tilted(cagey_margins, s) if s is not None else cagey_margins
    line, ph, pa = fixture['ah']
    pair = (1 / ph) / (1 / ph + 1 / pa) if ph and pa and ph > 1 and pa > 1 else None
    rows = []
    for o in mrbl.ladder_offers(fixture, rule):
        if not o['market'].startswith('Asian Handicap '):
            continue
        side, point, price = o['side'], float(o['line']), float(o['price'])
        main = o['price_kind'] == mrbl.REAL
        cagey = eh._mass(cagey_margins, side, point)
        l1 = eh._mass(anchored, side, point)
        if main and pair is not None and is_half(point):
            benchmark, benchmark_kind = (pair if side == 'home' else 1 - pair), 'quoted pair'
        else:
            benchmark, benchmark_kind = no_loss(eh._mass(fixture['M'], side, point)), 'M grid'
        research = eh._mass(research_margins, side, point) if research_margins is not None else None
        family = nlc.family(o['market'], point)
        view_p = (float(nlc.apply_c6s(np.array([min(max(no_loss(research), 1e-12), 1 - 1e-12)]), np.array([family]),
                                      np.array([fresh]), groups)[0]) if research is not None else None)
        won, lost = settle(fixture['margin'] if side == 'home' else -fixture['margin'], point)
        ret = float(won * (price - 1) - lost)
        c, r = mr.scored(cagey, price, 0.), (mr.scored(research, price, 0.) if research is not None else None)
        rows.append({
            'fixture_key': fixture['fixture_key'], 'league': fixture['league'], 'phase': fixture['phase'],
            'week': str(fixture['week']), 'day': str(pd.Timestamp(fixture['date']).date()),
            'kickoff': pd.Timestamp(fixture['date']), 'market_book': fixture.get('market_book'),
            'market': o['market'], 'side': side, 'line': point, 'band': band(point), 'price': price,
            'price_kind': 'quoted main line' if main else 'priced from M', 'in_window': bool(LOW < price <= HIGH),
            'y': int(ret >= -TOL), 'won': int(ret > TOL), 'return': ret,
            'p_cagey': no_loss(cagey), 'p_L1': no_loss(l1), 'l1_anchored': s is not None, 'p_M': benchmark,
            'benchmark_kind': benchmark_kind, 'p_research': view_p, 'research_group': 'blend' if fresh else 'c6_fallback',
            'cagey_source': CAGEY if fixture.get(CAGEY) else 'D', 'cagey_expected_return': c['expected_return'],
            'cagey_fair_odds': c['fair_odds'],
            'research_expected_return': r['expected_return'] if r else None, 'research_profit': r['profit'] if r else None})
    return rows


def ladder_rule() -> dict:
    """Phase 13's ladder (method (a), the live-like main line +/- 1 goal at live Pinnacle margins)."""
    import master_reliability as mrel
    return mrbl.events_rule(mrel.run_config())


def views_of(data: Mapping, fixtures) -> dict:
    return {f['fixture_key']: data['c6s2'].get(f['fixture_key'], {}) for f in fixtures}


def _chunk(args):
    fixtures, views, rule, groups = args
    return [row for f in fixtures for row in fixture_events(f, views.get(f['fixture_key'], {}), rule, groups)]


def events(data: Mapping, workers=None) -> pd.DataFrame:
    from concurrent.futures import ProcessPoolExecutor
    import research_no_loss_live as nll
    groups = nll.parameters()[nll.LIVE]['groups']
    rule = ladder_rule()
    fixtures = sorted(data['fixtures'], key=lambda f: (f['date'], f['fixture_key']))
    chunks = [fixtures[i::48] for i in range(48)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_chunk, [(c, views_of(data, c), rule, groups) for c in chunks]))
    frame = pd.DataFrame([r for part in parts for r in part])
    return frame.sort_values(['kickoff', 'fixture_key', 'market']).reset_index(drop=True)


def calibrate(frame: pd.DataFrame, base: str, name: str) -> tuple:
    """K1 / R1: the per-band logistic step, walk-forward on development window events (frozen from FIT_END)."""
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    origins = [start for start, _ in eh.fold_windows(cfg, pd.Timestamp('2026-12-02'))]
    part = frame.loc[frame.in_window & frame[f'p_{base}'].notna()]
    events_ = pd.DataFrame({'kickoff': part.kickoff.dt.tz_localize(None) if part.kickoff.dt.tz is not None
                            else part.kickoff, 'family': part.band, 'p': part[f'p_{base}'], 'y': part.y})
    with mock.patch.object(nlc, 'FAMILIES', BANDS):
        values, fits = nlc.walk_forward(events_, origins, FIT_END, MIN_EVENTS)
    frame[f'p_{name}'] = np.nan
    frame.loc[part.index, f'p_{name}'] = values
    return frame, fits


# ---------------------------------------------------------------------------
# Measures
# ---------------------------------------------------------------------------

def _boot_weeks(weeks: pd.Series, values: pd.Series, alpha: float = 0.05) -> Optional[dict]:
    table = pd.DataFrame({'week': weeks.to_numpy(), 'v': values.to_numpy()}).groupby('week').v.agg(['sum', 'count'])
    if len(table) < 2:
        return None
    draws = np.random.default_rng(SEED).integers(0, len(table), size=(SAMPLES, len(table)))
    means = table['sum'].to_numpy()[draws].sum(1) / table['count'].to_numpy()[draws].sum(1)
    return {'low': float(np.quantile(means, alpha / 2)), 'high': float(np.quantile(means, 1 - alpha / 2))}


def gain(part: pd.DataFrame, candidate: str, base: str, alpha: float) -> dict:
    per = pd.Series(nlc.log_loss(part[f'p_{base}'], part.y) - nlc.log_loss(part[f'p_{candidate}'], part.y),
                    index=part.index)
    brier = (part[f'p_{base}'] - part.y) ** 2 - (part[f'p_{candidate}'] - part.y) ** 2
    return {'events': int(len(part)), 'weeks': int(part.week.nunique()), 'log_loss_gain': float(per.mean()),
            'interval': _boot_weeks(part.week, per, alpha), 'interval_95': _boot_weeks(part.week, per, 0.05),
            'brier_gain': float(brier.mean()), 'brier_interval_95': _boot_weeks(part.week, brier, 0.05)}


def tenths(p, y) -> list:
    from research_no_loss_model import bands
    return bands(p, y)


def model_metrics(part: pd.DataFrame, model: str) -> dict:
    p, y = part[f'p_{model}'].astype(float), part.y.astype(float)
    out = {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()), 'mean_forecast': float(p.mean()),
           'observed': float(y.mean()), 'level_gap': float(p.mean() - y.mean()),
           'brier': float(((p - y) ** 2).mean()), 'log_loss': float(nlc.log_loss(p, y).mean())}
    if len(part) >= 2 and y.nunique() == 2:
        a, b = nlc.fit(p, y)
        out.update(intercept=a, slope=b)
    else:
        out.update(intercept=None, slope=None)
    failing = [x for x in tenths(p, y) if x['fails']]
    out['failing_tenths'] = failing
    return out


def per_band(part: pd.DataFrame, models) -> dict:
    out = {'all': {m: model_metrics(part, m) for m in models}}
    for b in BANDS:
        g = part.loc[part.band.eq(b)]
        if len(g):
            out[b] = {m: model_metrics(g, m) for m in models}
    return out


def calibration_check(table: Mapping, candidate: str, base: str) -> dict:
    """rule.md (2): in every line band with >= 30 fixtures, slope in 0.90-1.10 or closer to 1 than the baseline's,
    no failing tenth band, level gap within 5 points."""
    bands_, ok = {}, True
    for b in BANDS:
        if b not in table:
            continue
        c, z = table[b][candidate], table[b][base]
        judged = c['fixtures'] >= MIN_FIXTURES
        slope_ok = c['slope'] is not None and (SLOPE_LOW <= c['slope'] <= SLOPE_HIGH or (
            z['slope'] is not None and abs(c['slope'] - 1) < abs(z['slope'] - 1)))
        tenth_ok = not c['failing_tenths']
        level_ok = abs(c['level_gap']) <= LEVEL_GAP
        passes = bool(slope_ok and tenth_ok and level_ok)
        ok &= passes or not judged
        bands_[b] = {'judged': judged, 'slope': c['slope'], 'base_slope': z['slope'], 'slope_ok': bool(slope_ok),
                     'tenths_ok': tenth_ok, 'level_gap': c['level_gap'], 'level_ok': level_ok, 'passes': passes}
    return {'bands': bands_, 'passes': bool(ok)}


def picks(part: pd.DataFrame, view: str, kind: str) -> pd.DataFrame:
    """One pick per fixture in the window: the cagey tier's (guard 1.15 x the cagey fair price) or the research
    list's, ranked by the view's no-loss, then the list's own tie-breaks."""
    p = part.loc[part[f'p_{view}'].notna()]
    if kind == 'cagey':
        p = p.loc[p.price <= GUARD * p.cagey_fair_odds + 1e-12]
        order = [f'p_{view}', 'cagey_expected_return', 'price']
    else:
        p = p.loc[p.research_expected_return.notna()]
        order = [f'p_{view}', 'research_expected_return', 'research_profit', 'price']
    p = p.sort_values(['fixture_key', *order], ascending=[True] + [False] * len(order))
    return p.drop_duplicates('fixture_key')


def pick_figures(chosen: pd.DataFrame, view: str) -> dict:
    if chosen.empty:
        return {'picks': 0}
    out = {'picks': int(len(chosen)), 'no_loss_rate': float(chosen.y.mean()), 'win_rate': float(chosen.won.mean()),
           'mean_predicted_no_loss': float(chosen[f'p_{view}'].mean()), 'return_per_bet': float(chosen['return'].mean()),
           'mean_odds': float(chosen.price.mean()), 'priced_from_m_share': float(chosen.price_kind.eq('priced from M').mean()),
           'no_loss_interval_95': _boot_weeks(chosen.week, chosen.y.astype(float)),
           'return_interval_95': _boot_weeks(chosen.week, chosen['return'])}
    out['by_band'] = {b: {'picks': int(len(g)), 'no_loss_rate': float(g.y.mean()),
                          'mean_predicted_no_loss': float(g[f'p_{view}'].mean()), 'return_per_bet': float(g['return'].mean())}
                      for b, g in chosen.groupby('band')}
    return out


def master_picks(data: Mapping, phase: str, workers=None) -> pd.DataFrame:
    """The Asian-handicap-only master (master-new-fill-rule-v4 on AH offers, 15 per kickoff day) with the baseline
    views, from Phase 13's nomination and classification code with the ladder narrowed to AH labels."""
    import master_reliability as mrel
    from concurrent.futures import ProcessPoolExecutor
    import research_no_loss_live as nll
    groups = nll.parameters()[nll.LIVE]['groups']
    rule = ladder_rule()
    fixtures = sorted((f for f in data['fixtures'] if f['phase'] == phase), key=lambda f: (f['date'], f['fixture_key']))
    chunks = [fixtures[i::48] for i in range(48)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_master_chunk, [(c, views_of(data, c), rule, groups) for c in chunks]))
    frame = pd.DataFrame([r for part in parts for r in part])
    if frame.empty:
        return frame
    frame = frame.sort_values(['kickoff_utc', 'fixture_key', 'market']).reset_index(drop=True)
    floor = float(mr.load_config()['fill']['step_2_min_no_loss'])
    out = []
    for _, part in mrel.pool_rows(frame, 1).groupby(['phase', 'day'], sort=True):
        rows = mrel.records(part)
        mr.select(rows, mrb.TARGET, fill_min_no_loss=floor)
        out += [r for r in rows if r.get('new_master_decision') == 'SHORTLISTED']
    return pd.DataFrame(out)


def _master_chunk(args):
    import master_reliability as mrel
    fixtures, views, rule, groups = args
    original = mrel.mrbl.ladder_offers
    rcfg = mr.load_config()
    with mock.patch.object(mrel.mrbl, 'ladder_offers',
                           lambda f, r: [o for o in original(f, r) if o['market'].startswith('Asian Handicap ')]):
        return [row for f in fixtures for row in mrel.fixture_rows(f, views.get(f['fixture_key'], {}), rcfg, rule,
                                                                   groups, k=1)]


def master_figures(chosen: pd.DataFrame) -> dict:
    if chosen.empty:
        return {'picks': 0}
    chosen = chosen.assign(band=chosen.handicap_line.map(band), y=chosen.observed_no_loss)
    out = {'picks': int(len(chosen)), 'days': int(chosen.day.nunique()), 'no_loss_rate': float(chosen.y.mean()),
           'win_rate': float(chosen.won.mean()), 'return_per_bet': float(chosen['return'].mean()),
           'mean_predicted_no_loss': float(pd.to_numeric(chosen.ranking_no_loss_probability, errors='coerce').mean()),
           'mean_odds': float(chosen.offered_decimal_odds.mean()),
           'priced_from_m_share': float(chosen.price_kind.ne(mrbl.REAL).mean()),
           'no_loss_interval_95': _boot_weeks(chosen.week, chosen.y.astype(float)),
           'return_interval_95': _boot_weeks(chosen.week, chosen['return'].astype(float))}
    out['by_band'] = {b: {'picks': int(len(g)), 'no_loss_rate': float(g.y.mean()),
                          'return_per_bet': float(g['return'].mean())} for b, g in chosen.groupby('band')}
    return out


# ---------------------------------------------------------------------------
# Stages
# ---------------------------------------------------------------------------

def period_result(frame: pd.DataFrame, phase: str, candidates, data: Mapping, workers=None, master: bool = True) -> dict:
    window = frame.loc[frame.phase.eq(phase) & frame.in_window]
    every = frame.loc[frame.phase.eq(phase)]
    both = window.loc[window.p_research.notna()]
    out = {'phase': phase, 'fixtures': int(window.fixture_key.nunique()), 'events': int(len(window)),
           'weeks': int(window.week.nunique()), 'priced_from_m_share': float(window.price_kind.eq('priced from M').mean()),
           'books': window.drop_duplicates('fixture_key').market_book.value_counts().to_dict(),
           'research_blend_share': float(window.drop_duplicates('fixture_key').research_group.eq('blend').mean()),
           'l1_anchored_share': float(window.drop_duplicates('fixture_key').l1_anchored.mean())}
    cagey_models = ['cagey', 'M'] + [c for c in candidates if CANDIDATES[c] == 'cagey']
    research_models = ['research', 'cagey', 'M'] + [c for c in candidates if CANDIDATES[c] == 'research']
    out['cagey_events'] = per_band(window, cagey_models)
    out['cagey_events_quoted_main_line'] = per_band(window.loc[window.price_kind.eq('quoted main line')], cagey_models)
    out['research_events'] = per_band(both, research_models)
    out['every_ladder_line_any_price'] = per_band(every.loc[every.p_research.notna()], ['cagey', 'research', 'M'])
    out['candidates'] = {}
    for c in candidates:
        base = CANDIDATES[c]
        part = window if base == 'cagey' else both
        table = out['cagey_events'] if base == 'cagey' else out['research_events']
        out['candidates'][c] = {'baseline': base, 'gain': gain(part.loc[part[f'p_{c}'].notna()], c, base, ALPHA),
                                'calibration': calibration_check(table, c, base),
                                'picks': pick_figures(picks(part, c, base), c)}
    out['baselines'] = {'cagey': {'calibration': calibration_check(out['cagey_events'], 'cagey', 'M'),
                                  'picks': pick_figures(picks(window, 'cagey', 'cagey'), 'cagey')},
                        'research': {'calibration': calibration_check(out['research_events'], 'research', 'M'),
                                     'picks': pick_figures(picks(both, 'research', 'research'), 'research')}}
    out['baselines']['M'] = {'gain_vs_cagey': gain(window, 'M', 'cagey', 0.05),
                             'gain_vs_research': gain(both, 'M', 'research', 0.05)}
    if master:
        out['ah_only_master'] = master_figures(master_picks(data, phase, workers))
    return out


def dev_verdict(result: Mapping) -> dict:
    out = {}
    for c, r in result['candidates'].items():
        interval = r['gain']['interval']
        gain_ok = interval is not None and interval['low'] > 0
        out[c] = {'gain_ok': bool(gain_ok), 'calibration_ok': r['calibration']['passes'],
                  'passes': bool(gain_ok and r['calibration']['passes'])}
    return out


def val_verdict(result: Mapping) -> dict:
    out = {}
    for c, r in result['candidates'].items():
        gain_ok = r['gain']['log_loss_gain'] > 0
        out[c] = {'gain_ok': bool(gain_ok), 'calibration_ok': r['calibration']['passes'],
                  'passes': bool(gain_ok and r['calibration']['passes'])}
    return out


def load(cache: Path, workers=None) -> tuple:
    data = pickle.loads(cache.read_bytes())
    if any(f['phase'] == 'holdout' for f in data['fixtures']) or any(data['leakage'].values()):
        raise ValueError(f"the build failed a leakage check: {data['leakage']}")
    path = cache.with_name(cache.stem + '_ah_events.pkl')
    if path.exists():
        frame = pd.read_pickle(path)
    else:
        frame = events(data, workers)
        frame.to_pickle(path)
    frame, k1 = calibrate(frame, 'cagey', 'K1')
    frame, r1 = calibrate(frame, 'research', 'R1')
    return data, frame, {'K1': k1, 'R1': r1}


def _clean(x):
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not math.isfinite(float(x)) else round(float(x), 6)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return x.isoformat()
    return x


def write(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(payload), indent=1, sort_keys=False) + '\n', encoding='utf-8', newline='\n')


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _f(x, d=3, pct=False, signed=False):
    if x is None:
        return '-'
    v = 100 * x if pct else x
    return f"{v:+.{d}f}" if signed else f"{v:.{d}f}"


def _ci(i, d=1, pct=True, signed=False):
    if not i:
        return ''
    return f" ({_f(i['low'], d, pct, signed)} to {_f(i['high'], d, pct, signed)})"


def metric_table(table: Mapping, models) -> list:
    lines = ['| Band | Lines | Events (fixtures) | Model | Mean forecast | Observed | Brier | Log loss | Slope | '
             'Intercept | Failing tenths |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for b in ('all', *BANDS):
        if b not in table:
            continue
        for i, m in enumerate(models):
            x = table[b].get(m)
            if x is None:
                continue
            head = (f"| {b} | {BAND_LINES.get(b, 'every AH line')} | {x['events']:,} ({x['fixtures']:,}) "
                    if i == 0 else '| | | ')
            lines.append(f"{head}| {LABELS[m]} | {_f(x['mean_forecast'], 1, True)}% | {_f(x['observed'], 1, True)}% | "
                         f"{_f(x['brier'], 4)} | {_f(x['log_loss'], 4)} | {_f(x['slope'], 2)} | {_f(x['intercept'], 2)} | "
                         f"{len(x['failing_tenths'])} |")
    return lines


def pick_table(rows) -> list:
    lines = ['| Picks | Count | No-loss rate | Predicted no-loss | Win rate | Return per bet | Mean odds | '
             'Priced from M |', '|---|---|---|---|---|---|---|---|']
    for name, x in rows:
        if not x or not x.get('picks'):
            lines.append(f'| {name} | 0 | | | | | | |')
            continue
        lines.append(f"| {name} | {x['picks']:,} | {_f(x['no_loss_rate'], 1, True)}%{_ci(x.get('no_loss_interval_95'))} | "
                     f"{_f(x.get('mean_predicted_no_loss'), 1, True)}% | {_f(x['win_rate'], 1, True)}% | "
                     f"{_f(x['return_per_bet'], 1, True, True)}%{_ci(x.get('return_interval_95'), signed=True)} | "
                     f"{_f(x['mean_odds'], 3)} | {_f(x['priced_from_m_share'], 0, True)}% |")
    return lines


def band_pick_table(rows) -> list:
    lines = ['| Picks | ' + ' | '.join(BANDS) + ' |', '|---|' + '---|' * len(BANDS)]
    for name, x in rows:
        cells = []
        for b in BANDS:
            y = (x or {}).get('by_band', {}).get(b)
            cells.append('-' if not y else f"{y['picks']}: {_f(y['no_loss_rate'], 1, True)}% / "
                                            f"{_f(y['return_per_bet'], 1, True, True)}%")
        lines.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    return lines


def period_section(title: str, r: Mapping) -> list:
    books = ', '.join(f'{k} {v:,}' for k, v in r['books'].items())
    out = [f'## {title}', '',
           f"{r['fixtures']:,} fixtures, {r['events']:,} AH events in (1.20, 2.00], {r['weeks']} weeks; prices: {books}; "
           f"**{_f(r['priced_from_m_share'], 0, True)}% of events are lines priced from M (main-line-only odds)**; "
           f"research blend (fresh FotMob features) on {_f(r['research_blend_share'], 0, True)}% of fixtures, C6 "
           f"fallback otherwise.", '', '### Cagey tier and benchmark, every event', '',
           *metric_table(r['cagey_events'], ['cagey', 'M']), '',
           '### Quoted main line only (no line priced from M)', '',
           *metric_table(r['cagey_events_quoted_main_line'], ['cagey', 'M']), '',
           '### Research (C6S2) beside the cagey tier and the benchmark', '',
           *metric_table(r['research_events'], ['research', 'cagey', 'M']), '',
           '### Picks, graded (one per fixture for each list; the AH-only master 15 per kickoff day)', '',
           'Prices of picks on lines other than the quoted main line are priced from M: their returns rest on '
           'main-line-only odds.', '',
           *pick_table([('Cagey tier pick', r['baselines']['cagey']['picks']),
                        ('Research pick', r['baselines']['research']['picks']),
                        ('AH-only master', r.get('ah_only_master'))]), '',
           'By line band (picks: no-loss rate / return per bet):', '',
           *band_pick_table([('Cagey tier pick', r['baselines']['cagey']['picks']),
                             ('Research pick', r['baselines']['research']['picks']),
                             ('AH-only master', r.get('ah_only_master'))]), '']
    m = r['baselines']['M']
    out += [f"Benchmark M minus model, no-loss log loss per event (positive = M worse, the model better): against the cagey tier "
            f"{_f(-m['gain_vs_cagey']['log_loss_gain'], 5, signed=True)}{_ci(_neg(m['gain_vs_cagey']['interval_95']), 5, False, True)}, "
            f"against research {_f(-m['gain_vs_research']['log_loss_gain'], 5, signed=True)}"
            f"{_ci(_neg(m['gain_vs_research']['interval_95']), 5, False, True)}.", '']
    return out


def _neg(i):
    return {'low': -i['high'], 'high': -i['low']} if i else None


def report(dev: Mapping, val: Mapping) -> str:
    r = dev['result']
    lines = ['# Asian handicap reliability: baselines and AH-targeted candidates', '',
             f"Rule: `{RULE}` (committed before any figure). Generated by `scripts/ah_reliability.py`. Evaluation "
             'only: nothing live reads it. Build: Phase 13\'s (`scripts/master_reliability.py --stage build`, '
             f"commit {dev['build_commit'][:9]}); every leakage check 0; holdouts never built.", '',
             '## Result', '']
    verdict = dev['verdict']
    lines += ['| Candidate | Baseline | No-loss log-loss gain (development) | Interval (Bonferroni, 3) | Brier gain | '
              'Calibration | Development |', '|---|---|---|---|---|---|---|']
    for c, x in r['candidates'].items():
        g = x['gain']
        failing = [b for b, y in x['calibration']['bands'].items() if y['judged'] and not y['passes']]
        lines.append(f"| {LABELS[c]} | {LABELS[x['baseline']]} | {_f(g['log_loss_gain'], 5, signed=True)} | "
                     f"{_ci(g['interval'], 5, False, True).strip(' ()')} | {_f(g['brier_gain'], 5, signed=True)} | "
                     f"{'passes' if x['calibration']['passes'] else 'fails: ' + ', '.join(failing)} | "
                     f"{'passes' if verdict[c]['passes'] else 'fails'} |")
    passed = [c for c, v in verdict.items() if v['passes']]
    lines += ['', ('No candidate passes development, so none is scored on validation or declared, and the holdout '
                   'is not opened (rule.md). The baselines are scored on development, validation and the '
                   'retrospective period below.') if not passed else f'Passed development: {", ".join(passed)}.', '']
    lines += ['Candidate calibration per band (development; slope, baseline slope, level gap):', '',
              '| Candidate | ' + ' | '.join(BANDS) + ' |', '|---|' + '---|' * len(BANDS)]
    for c, x in r['candidates'].items():
        cells = []
        for b in BANDS:
            y = x['calibration']['bands'].get(b)
            cells.append('-' if not y else f"{_f(y['slope'], 2)} / {_f(y['base_slope'], 2)} / "
                                            f"{_f(y['level_gap'], 1, True, True)} pts"
                                            f"{'' if y['tenths_ok'] else ', tenth fails'}{'' if y['passes'] else ' ✗'}")
        lines.append(f'| {c} | ' + ' | '.join(cells) + ' |')
    lines += ['', 'Candidate picks (development; one per fixture, the candidate\'s own ranking):', '',
              *pick_table([(f'{c} pick', x['picks']) for c, x in r['candidates'].items()]), '']
    lines += period_section('Development (1 Aug 2022 - 30 Jun 2025, Pinnacle)', r)
    lines += period_section('Validation (1 Jul 2025 - 15 Jan 2026, Pinnacle)', val['validation'])
    lines += period_section('Retrospective (16 Jan - 1 Dec 2026, Bet365 margin-free; diagnostics only)',
                            val['retrospective_diagnostics'])
    lines += ['## Notes', '',
              '- Main-line-only odds: the historical files quote one AH line per match. Probabilities and outcomes '
              'never depend on a price, but which lines are events (odds in the window), which offer each list picks, '
              'every pick\'s return and the benchmark on lines other than the quoted main line do. The quoted-main-line '
              'tables carry none of that dependence.',
              '- C6S2\'s frozen calibration read matches before 16 Jan 2026, so on validation it is partly in-sample.',
              '- The holdout (Eredivisie, Primeira Liga and Super Lig, 16 Jan - 10 Oct 2026) and both forward holdouts '
              'were not built or read.', '']
    return '\n'.join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path, help='pickle of the build stage (development and validation)')
    parser.add_argument('--stage', choices=('development', 'validation', 'report'), required=True)
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args(argv)
    if args.stage == 'report':
        dev = json.loads((args.output / 'development.json').read_text(encoding='utf-8'))
        val = json.loads((args.output / 'validation.json').read_text(encoding='utf-8'))
        (args.output / 'report.md').write_text(report(dev, val), encoding='utf-8', newline='\n')
        return 0
    data, frame, fits = load(args.cache, args.workers)
    common = {'rule': RULE, 'source_commit': eh.git_commit(), 'build_commit': data['source_commit'],
              'run_end': data['run_end'], 'leakage': data['leakage'], 'c6s2_build_checks': data['checks'],
              'bands': BAND_LINES, 'window': [LOW, HIGH], 'bootstrap': {'samples': SAMPLES, 'seed': SEED,
                                                                        'unit': 'whole kickoff weeks'}}
    if args.stage == 'development':
        result = period_result(frame, 'development', tuple(CANDIDATES), data, args.workers)
        verdict = dev_verdict(result)
        write(args.output / 'development.json', {**common, 'fits': {k: v[-1] for k, v in fits.items()},
                                                 'result': result, 'verdict': verdict})
        print(json.dumps(_clean(verdict)))
        return 0
    dev = json.loads((args.output / 'development.json').read_text(encoding='utf-8'))
    passed = tuple(c for c, v in dev['verdict'].items() if v['passes'])
    val = period_result(frame, 'validation', passed, data, args.workers)
    retro = period_result(frame, 'retrospective', passed, data, args.workers)
    verdict = val_verdict(val)
    write(args.output / 'validation.json', {**common, 'candidates_from_development': list(passed),
                                            'validation': val, 'validation_verdict': verdict,
                                            'retrospective_diagnostics': retro})
    print(json.dumps(_clean({'passed_development': passed, 'validation': verdict})))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
