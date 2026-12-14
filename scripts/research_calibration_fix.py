"""Research model (C6S2) calibration fix: evaluation only (Paul, 14 Dec 2026). Nothing live reads it.

C6S2's Asian handicap (AH) no-loss probabilities are overconfident in every league (calibration slope 0.7-0.8 in the
AH reliability study, evaluation/ah_reliability/) and in the Championship (0.707 in its release gate,
evaluation/championship_gate/). This study diagnoses the cause on development, then scores at most four candidates,
each fitted on development, against the current C6S2 on validation and the retrospective period, the eight leagues
and the Championship separately. The research model stays independent of bookmaker odds: no candidate reads a price,
and no calibration target is a market probability; prices only decide which AH offers are events (the lists' odds
window), as in the AH reliability study.

Stages (rule fixed before any candidate figure: evaluation/research_calibration_fix/rule.md):

    python scripts/research_calibration_fix.py --stage build --cache BUILD.pkl [--workers N]  # inputs, no outcome
    python scripts/research_calibration_fix.py --stage baseline --cache BUILD.pkl   # step 0: Championship re-measure
    python scripts/research_calibration_fix.py --stage diagnose --cache BUILD.pkl   # step 1: development only
    python scripts/research_calibration_fix.py --stage score --cache BUILD.pkl      # steps 2-3: candidates

The holdouts (the locked 16 Jan - 10 Oct 2026 holdout, forward holdout 2 from 2 Dec 2026, the cagey refit holdout
from 10 Dec 2026) are never built: the run ends on 2 Dec 2026 and a locked run skips the holdout before reading it.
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
from typing import Callable, Dict, List, Mapping, Optional, Sequence

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402

OUT = REPO / 'evaluation' / 'research_calibration_fix'
RULE = 'evaluation/research_calibration_fix/rule.md'
RUN_END = '2026-12-02'  # forward holdout 2's first day: nothing from it is built, trained on or read
CHAMPIONSHIP = 'Championship'
EIGHT = 'eight'
GROUPS = (EIGHT, CHAMPIONSHIP)
BANDS = ('minus_big', 'minus', 'zero', 'plus', 'plus_big')  # the AH reliability study's line bands
BAND_LINES = {'minus_big': '<= -1.5', 'minus': '-1.25 to -0.25', 'zero': '0', 'plus': '+0.25 to +1.25',
              'plus_big': '>= +1.5'}
LOW, HIGH = 1.20, 2.00
SAMPLES, SEED = 2000, 136
SLOPE_LOW, SLOPE_HIGH = 0.90, 1.10
BAND_MIN_MATCHES, BAND_GAP = 30, 0.05
TOL = 1e-12
FIT_END = pd.Timestamp('2025-07-01')  # development ends: every candidate parameter is fitted before it


# ---------------------------------------------------------------------------
# Build: fixtures of the eight leagues and the Championship, with every input a candidate needs (no outcome read)
# ---------------------------------------------------------------------------

def run_config() -> dict:
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    if pd.Timestamp(RUN_END) > pd.Timestamp(cfg['forward_holdout_2']['start']):
        raise ValueError('the study never reaches forward holdout 2')
    return {**cfg, 'end_exclusive': RUN_END}


def build_league(league: str, cache: str, cfg: dict):
    """One league of a locked run (holdout skipped before it is read): master rows (D_pow2 beside D, M) and C's
    research rows."""
    rows: list = []
    out = eh.evaluate_league(league, cache, cfg, False, keep={'C', 'D', 'M', 'D_pow2'}, master_rows=rows,
                             cagey=('D_pow2',))
    research = list(out[6]) if out else []
    if any(r['phase'] == 'holdout' for r in rows) or any(r['identity']['phase'] == 'holdout' for r in research):
        raise ValueError('locked holdout rows reached the build')
    return league, rows, research


def window_of(date, windows) -> Optional[dict]:
    date = pd.Timestamp(date)
    for w in windows:
        if w['origin'] <= date < w['stop']:
            return w
    return None


def harness_fit_for(date, windows, fits) -> dict:
    """The Championship's C6 parameters: the harness's frozen eight-league window fit with the latest origin on or
    before the fold origin (the gate's and live v5's rule; the pooled windows are only read for it)."""
    import championship_release_gate as gate
    return gate.c6_fit_for(window_of(date, windows)['origin'], fits)


def build(workers=None) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    import fotmob_features as ff
    import fotmob_phase10_candidates as fpc
    import research_fotmob_v2 as rf
    import research_no_loss_live as nll
    import research_no_loss_model as nlm
    cfg = run_config()
    end = pd.Timestamp(cfg['end_exclusive'])
    cache = REPO / '.football_cache'
    leagues = list(cfg['leagues']) + [CHAMPIONSHIP]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(build_league, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for _, rows, _ in parts for f in rows]
    research8 = [r for lg, _, rs in parts if lg != CHAMPIONSHIP for r in rs]
    research_ch = [r for lg, _, rs in parts if lg == CHAMPIONSHIP for r in rs]
    if any(f['phase'] not in eh.MASTER_PERIODS for f in fixtures):
        raise ValueError('a fixture outside development, validation and retrospective reached the build')
    freeze = nll.parameters()  # sha256-checked: the released file
    fit, w = freeze['C6F2xg_fit'], float(freeze[nll.LIVE]['w'])
    # C6's pooled windows: the eight leagues only (c6_walk_forward), exactly as Phase 13 and the harness fit them.
    research8, low8, windows = eh.c6_walk_forward(research8, cfg, end)
    harness = eh.c6_harness_fits()
    research_ch = sorted(research_ch, key=lambda r: r['date'])
    params = {}
    for i, r in enumerate(research8):
        params[r['identity']['fixture_key']] = (low8[i], window_of(r['date'], windows)['slope'], 'walk_forward')
    for r in research_ch:
        h = harness_fit_for(r['date'], windows, harness)
        params[r['identity']['fixture_key']] = ({'rho': float(h['rho']), 'delta': float(h['delta'])},
                                                {'slope': float(h['slope'])}, 'harness_fit')
    research = research8 + research_ch
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, cache, end, False), cfg)
    recorder = fpc.Recorder(ff.FotmobFeaturesV2(base))
    values = rf.research_values(research, recorder, base.store)
    s = rf.spec(['xg'])
    features = rf.candidate_features(values, s)
    by_key = {f['fixture_key']: f for f in fixtures}
    inputs, checks = {}, Counter()
    for i, r in enumerate(research):
        key = r['identity']['fixture_key']
        if key not in by_key or not r.get('scored') or key not in params:
            continue
        low, slope, source = params[key]
        if low is None or slope is None:
            checks['no_c6_window_fit'] += 1
            continue
        fresh = features[i] is not None
        row = {'rates': [float(x) for x in r['goal_rates']], 'low': low, 'slope': slope, 'fresh': fresh,
               'xg_rates': (nlm.frozen_xg_rates(r['goal_rates'], features[i], fit, s) if fresh
                            else [float(x) for x in r['goal_rates']]), 'c6_source': source}
        try:
            c6 = nlm.margins_of(nlm.blended_matrix({**row, 'fresh': False}, w))
        except ValueError:
            checks['c6_grid_invalid'] += 1
            continue
        row['c6_margins'] = c6
        inputs[key] = row
        checks['blend' if fresh else 'c6_fallback'] += 1
        scope = 'championship' if r['identity']['league'] == CHAMPIONSHIP else 'eight'
        checks[f"{scope}_{'blend' if fresh else 'fallback'}"] += 1
    # The eight leagues' C6 grids reproduce the harness's own walk-forward C6 (master_attach_c6).
    eight = [f for f in fixtures if f['league'] != CHAMPIONSHIP]
    eh.master_attach_c6(eight, [r for r in research8], cfg)
    for f in eight:
        own = inputs.get(f['fixture_key'], {}).get('c6_margins')
        if own is None or f.get('C6') is None:
            continue
        same = own[0] == list(f['C6'][0]) and np.allclose(own[1], f['C6'][1], atol=1e-9, rtol=0)
        checks['c6_grid_reproduced' if same else 'c6_grid_differs'] += 1
    store = base.store
    leakage = {
        'holdout_fixtures_built': sum(f['phase'] == 'holdout' for f in fixtures),
        'fixtures_on_or_after_2026_12_02': sum(pd.Timestamp(f['date']) >= end for f in fixtures),
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= end for r in research),
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'stored_domestic_holdout_matches': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                               for m in store.matches),
        'stored_european_holdout_matches': sum(fpc.in_european_holdout(m, cfg) for m in store.matches),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= pd.Timestamp(end, tz='UTC') for m in store.matches),
        'frozen_parameters_not_released_file': int(hashlib.sha256(nll.PARAMETERS.read_bytes()).hexdigest()
                                                   != nll.PARAMETERS_SHA256),
    }
    return {'fixtures': fixtures, 'inputs': inputs, 'checks': dict(checks), 'leakage': leakage,
            'windows': [{'origin': str(w['origin'].date()), 'stop': str(w['stop'].date())} for w in windows],
            'source_commit': eh.git_commit(), 'run_end': RUN_END}


# ---------------------------------------------------------------------------
# Margin distributions on one support, and the AH events
# ---------------------------------------------------------------------------

K = 15
SUPPORT = np.arange(-K, K + 1)


def on_support(margins, probs) -> np.ndarray:
    """A goal-margin distribution on -K..K (tails folded into the ends)."""
    out = np.zeros(len(SUPPORT))
    idx = np.clip(np.asarray(margins, int), -K, K) + K
    np.add.at(out, idx, np.asarray(probs, float))
    return out / out.sum()


def matrix_margins(matrix) -> np.ndarray:
    import market_implied as mi
    ms, ps = mi.margin_distribution(np.asarray(matrix, float))
    return on_support(ms, ps)


def c6_grid(rates, low, slope) -> np.ndarray:
    """C6's score grid on these goal rates under one window's (rho, delta) and 1X2 slope (research v5's grid)."""
    import research_backtest as rb
    import research_low_score_sharpen as c6
    return np.asarray(rb.matrix_value(c6.grid([float(x) for x in rates], low, slope)), float)


def c6s2_rates(inp: Mapping, w: float) -> list:
    """C6S2's goal rates: (1 - w) C6 + w C6F2xg per side where both sides are fresh, C6's otherwise."""
    if inp['fresh']:
        return [(1 - w) * a + w * b for a, b in zip(inp['rates'], inp['xg_rates'])]
    return list(inp['rates'])


def survival(dist: np.ndarray) -> np.ndarray:
    """S[i] = P(margin >= SUPPORT[i]) for each row of `dist` (n, 2K+1)."""
    return np.cumsum(dist[:, ::-1], axis=1)[:, ::-1]


def no_loss(dist: np.ndarray, fixture_index: np.ndarray, side_sign: np.ndarray, threshold: np.ndarray) -> np.ndarray:
    """P(side margin >= threshold) per event: home P(m >= t), away P(m <= -t). threshold = -floor(line)."""
    surv = survival(dist)
    cdf = np.cumsum(dist, axis=1)
    home = surv[fixture_index, np.clip(threshold + K, 0, 2 * K)]
    away = cdf[fixture_index, np.clip(-threshold + K, 0, 2 * K)]
    out = np.where(side_sign > 0, home, away)
    out = np.where((side_sign > 0) & (threshold > K), 0.0, out)
    out = np.where((side_sign > 0) & (threshold < -K), 1.0, out)
    return np.clip(out, 1e-12, 1 - 1e-12)


def band(line: float) -> str:
    line = float(line)
    if abs(line) < 1e-9:
        return 'zero'
    if line <= -1.5 + 1e-9:
        return 'minus_big'
    if line < 0:
        return 'minus'
    return 'plus_big' if line >= 1.5 - 1e-9 else 'plus'


def ladder_rule() -> dict:
    """Phase 13's ladder (method (a): live-like main line +/- 1 goal in quarters at live Pinnacle margins), as the AH
    reliability study used it."""
    import master_ratio_ladder_backtest as mrbl
    import master_reliability as mrel
    return mrbl.events_rule(mrel.run_config())


def fixture_frame(data: Mapping) -> pd.DataFrame:
    """One row per fixture with a research input: identity, period, outcome and the C6S2 group."""
    rows = []
    for f in data['fixtures']:
        inp = data['inputs'].get(f['fixture_key'])
        if inp is None:
            continue
        rows.append({'fixture_key': f['fixture_key'], 'league': f['league'],
                     'group': CHAMPIONSHIP if f['league'] == CHAMPIONSHIP else EIGHT, 'phase': f['phase'],
                     'week': str(f['week']), 'date': pd.Timestamp(f['date']), 'margin': int(f['margin']),
                     'total_goals': int(f['total_goals']), 'fresh': bool(inp['fresh']),
                     'market_book': f.get('market_book')})
    frame = pd.DataFrame(rows).sort_values(['date', 'fixture_key']).reset_index(drop=True)
    return frame


def event_frame(data: Mapping, fixtures: pd.DataFrame) -> pd.DataFrame:
    """Every AH offer of the ladder, both sides, with its price kind and outcome; `in_window` marks the events (odds in
    (1.20, 2.00], the lists' window). Prices decide only which offers are events, never a probability."""
    import master_ratio_ladder_backtest as mrbl
    from ah_close_backtest import settle
    rule = ladder_rule()
    by_key = {f['fixture_key']: f for f in data['fixtures']}
    rows = []
    for i, key in enumerate(fixtures.fixture_key):
        f = by_key[key]
        for o in mrbl.ladder_offers(f, rule):
            if not o['market'].startswith('Asian Handicap '):
                continue
            side, line, price = o['side'], float(o['line']), float(o['price'])
            sign = 1 if side == 'home' else -1
            won, lost = settle(sign * f['margin'], line)
            ret = float(won * (price - 1) - lost)
            rows.append({'fixture': i, 'side_sign': sign, 'line': line, 'threshold': -int(math.floor(line + 1e-9)),
                         'band': band(line), 'family': 'ah_plus' if line > 0 else 'ah_zero_minus', 'price': price,
                         'price_kind': 'quoted main line' if o['price_kind'] == mrbl.REAL else 'priced from M',
                         'in_window': bool(LOW < price <= HIGH), 'y': int(ret >= -TOL), 'won': int(ret > TOL),
                         'return': ret})
    events = pd.DataFrame(rows)
    for col in ('fixture_key', 'league', 'group', 'phase', 'week', 'date', 'fresh'):
        events[col] = fixtures[col].to_numpy()[events.fixture.to_numpy()]
    check = (events.side_sign * fixtures.margin.to_numpy()[events.fixture] >= events.threshold).astype(int)
    if not (check == events.y).all():
        raise ValueError('no-loss threshold disagrees with settlement')
    return events


def _grid_chunk(args):
    keys, inputs, w, transform = args
    out = []
    for key in keys:
        inp = inputs[key]
        out.append(transform(inp, w) if transform is not None else matrix_margins(
            c6_grid(c6s2_rates(inp, w), inp['low'], inp['slope'])))
    return out


def research_distributions(data: Mapping, fixtures: pd.DataFrame, transform=None, workers=None) -> np.ndarray:
    """(n fixtures, 2K+1) margin distributions of C6S2's grid (blend where fresh, C6 otherwise), or of
    `transform(input, w)` (a candidate's distribution, picklable top-level function)."""
    from concurrent.futures import ProcessPoolExecutor
    import research_no_loss_live as nll
    w = float(nll.parameters()[nll.LIVE]['w'])
    keys = list(fixtures.fixture_key)
    chunks = [keys[i::48] for i in range(48)]
    inputs = data['inputs']
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_grid_chunk, [(c, {k: inputs[k] for k in c}, w, transform) for c in chunks]))
    by_key = {k: d for c, part in zip(chunks, parts) for k, d in zip(c, part)}
    return np.vstack([by_key[k] for k in keys])


def fixture_distributions(data: Mapping, fixtures: pd.DataFrame, name: str) -> np.ndarray:
    """The market grid M (benchmark only) or the cagey tier (D_pow2, D where its fit fails) per fixture."""
    by_key = {f['fixture_key']: f for f in data['fixtures']}
    rows = []
    for key in fixtures.fixture_key:
        f = by_key[key]
        d = f.get('D_pow2') or f['D'] if name == 'cagey' else f[name]
        rows.append(on_support(*d))
    return np.vstack(rows)


def calibrated_c6s2(p: np.ndarray, events: pd.DataFrame) -> np.ndarray:
    """C6S2's frozen calibration (c6s2-v1) per line family and group (blend / c6_fallback)."""
    import research_no_loss_live as nll
    groups = nll.parameters()[nll.LIVE]['groups']
    return nlc.apply_c6s(p, events.family.to_numpy(), events.fresh.to_numpy(), groups)


# ---------------------------------------------------------------------------
# Measures (the AH reliability study's, plus the gate's band rule)
# ---------------------------------------------------------------------------

def logistic(p, y):
    """(intercept, slope) of logit P(y) = a + b logit p; None when y is constant."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    if len(p) < 2 or len(np.unique(y)) < 2:
        return None, None
    return nlc.fit(p, y)


def tenth_bands(p, y, keys) -> list:
    """Tenths of probability; a band with at least 30 distinct matches fails when observed is more than 5 points
    from the mean forecast (the gate's rule; z reported, not used)."""
    p, y, keys = np.asarray(p, float), np.asarray(y, float), np.asarray(keys)
    index = np.minimum(9, (p * 10).astype(int))
    out = []
    for b in np.unique(index):
        m = index == b
        mean, obs, n = float(p[m].mean()), float(y[m].mean()), int(m.sum())
        matches = int(len(set(keys[m])))
        se = math.sqrt(mean * (1 - mean) / n) if 0 < mean < 1 else None
        out.append({'band_lower': round(b / 10, 1), 'events': n, 'matches': matches, 'mean_forecast': mean,
                    'observed': obs, 'z': abs(obs - mean) / se if se else None,
                    'fails': bool(matches >= BAND_MIN_MATCHES and abs(obs - mean) > BAND_GAP)})
    return out


def metrics(part: pd.DataFrame, column: str) -> dict:
    p, y = part[column].to_numpy(float), part.y.to_numpy(float)
    a, b = logistic(p, y)
    bands_ = tenth_bands(p, y, part.fixture_key.to_numpy())
    return {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()), 'mean_forecast': float(p.mean()),
            'observed': float(y.mean()), 'level_gap': float(p.mean() - y.mean()),
            'brier': float(((p - y) ** 2).mean()), 'log_loss': float(nlc.log_loss(p, y).mean()),
            'intercept': a, 'slope': b, 'failing_tenths': [x for x in bands_ if x['fails']]}


def per_band(part: pd.DataFrame, columns: Sequence[str]) -> dict:
    out = {'all': {c: metrics(part, c) for c in columns}}
    for b in BANDS:
        g = part.loc[part.band.eq(b)]
        if len(g):
            out[b] = {c: metrics(g, c) for c in columns}
    return out


def boot_weeks(weeks, values, alpha: float = 0.05) -> Optional[dict]:
    table = pd.DataFrame({'week': np.asarray(weeks), 'v': np.asarray(values, float)}).groupby('week').v.agg(
        ['sum', 'count'])
    if len(table) < 2:
        return None
    draws = np.random.default_rng(SEED).integers(0, len(table), size=(SAMPLES, len(table)))
    means = table['sum'].to_numpy()[draws].sum(1) / table['count'].to_numpy()[draws].sum(1)
    return {'low': float(np.quantile(means, alpha / 2)), 'high': float(np.quantile(means, 1 - alpha / 2))}


# ---------------------------------------------------------------------------
# Levers: one-parameter changes to C6S2's grid (diagnosis), each a picklable distribution function
# ---------------------------------------------------------------------------

HERMITE = np.polynomial.hermite_e.hermegauss(9)  # nodes and weights for a standard normal


def lever_rates(rates, kind: str, value: float) -> list:
    """S: supremacy scaled by `value` with the expected total kept (lambda_h - lambda_a times value)."""
    if kind != 'S' or value == 1.0:
        return list(rates)
    total, diff = rates[0] + rates[1], rates[0] - rates[1]
    h = max(total / 2 + value * diff / 2, 0.02)
    a = max(total / 2 - value * diff / 2, 0.02)
    return [h, a]


def lever_distribution(inp: Mapping, w: float, kind: str, value: float) -> np.ndarray:
    """C6S2's margin distribution under one lever: S supremacy scale, V supremacy noise (the two goal rates moved
    by exp(+/- value z), z standard normal, mean kept: a mixture of C6 grids), R extra draw mass (exp(value) on the
    diagonal on top of C6's delta), none (value neutral) C6S2 itself."""
    rates = c6s2_rates(inp, w)
    if kind == 'V' and value > 0:
        nodes, weights = HERMITE
        weights = weights / weights.sum()
        mix = np.zeros(len(SUPPORT))
        own = None
        for z, wt in zip(nodes, weights):
            up, down = math.exp(value * z - value ** 2 / 2), math.exp(-value * z - value ** 2 / 2)
            try:
                node = matrix_margins(c6_grid([rates[0] * up, rates[1] * down], inp['low'], inp['slope']))
            except ValueError:  # extreme rates leave the low-score correction's range: that node is C6S2's own grid
                own = own if own is not None else matrix_margins(c6_grid(rates, inp['low'], inp['slope']))
                node = own
            mix += wt * node
        return mix / mix.sum()
    low = inp['low']
    if kind == 'R' and value:
        low = {**low, 'delta': float(low.get('delta') or 0.0) + value}
    try:
        return matrix_margins(c6_grid(lever_rates(rates, kind, value), low, inp['slope']))
    except ValueError:  # outside the low-score correction's range: C6S2's own grid (counted by lever_fallbacks)
        return matrix_margins(c6_grid(rates, inp['low'], inp['slope']))


class Lever:
    """Picklable transform(input, w) for one lever value."""

    def __init__(self, kind: str, value: float):
        self.kind, self.value = kind, float(value)

    def __call__(self, inp, w):
        return lever_distribution(inp, w, self.kind, self.value)


def _summary_chunk(args):
    keys, inputs, w = args
    out = []
    for key in keys:
        inp = inputs[key]
        m = c6_grid(c6s2_rates(inp, w), inp['low'], inp['slope'])
        h, a = np.indices(m.shape)
        out.append({'p_total_le_1': float(m[(h + a) <= 1].sum()), 'p_nil_nil': float(m[0, 0]),
                    'expected_total': float((m * (h + a)).sum())})
    return out


def grid_summaries(data: Mapping, fixtures: pd.DataFrame, workers=None) -> pd.DataFrame:
    from concurrent.futures import ProcessPoolExecutor
    import research_no_loss_live as nll
    w = float(nll.parameters()[nll.LIVE]['w'])
    keys = list(fixtures.fixture_key)
    chunks = [keys[i::48] for i in range(48)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_summary_chunk, [(c, {k: data['inputs'][k] for k in c}, w) for c in chunks]))
    by_key = {k: d for c, part in zip(chunks, parts) for k, d in zip(c, part)}
    return pd.DataFrame([by_key[k] for k in keys])


# ---------------------------------------------------------------------------
# Shared preparation
# ---------------------------------------------------------------------------

def prepare(data: Mapping, workers=None) -> tuple:
    """(fixtures, events, distributions): fixtures with the research, market and cagey distributions; events with
    C6S2's raw and calibrated no-loss, M's (benchmark) and the cagey tier's."""
    fixtures = fixture_frame(data)
    events = event_frame(data, fixtures)
    dists = {'research': research_distributions(data, fixtures, workers=workers),
             'M': fixture_distributions(data, fixtures, 'M'),
             'cagey': fixture_distributions(data, fixtures, 'cagey')}
    args = (events.fixture.to_numpy(), events.side_sign.to_numpy(), events.threshold.to_numpy())
    events['p_raw'] = no_loss(dists['research'], *args)
    events['p_c6s2'] = calibrated_c6s2(events.p_raw.to_numpy(), events)
    events['p_M'] = no_loss(dists['M'], *args)
    events['p_cagey'] = no_loss(dists['cagey'], *args)
    return fixtures, events, dists


def event_probabilities(dist: np.ndarray, events: pd.DataFrame) -> np.ndarray:
    return no_loss(dist, events.fixture.to_numpy(), events.side_sign.to_numpy(), events.threshold.to_numpy())


def groups_of(frame: pd.DataFrame):
    """(label, rows): the eight leagues pooled, the Championship, and each league."""
    yield EIGHT, frame.loc[frame.group.eq(EIGHT)]
    yield CHAMPIONSHIP, frame.loc[frame.group.eq(CHAMPIONSHIP)]
    for league in sorted(set(frame.league) - {CHAMPIONSHIP}):
        yield league, frame.loc[frame.league.eq(league)]


# ---------------------------------------------------------------------------
# Step 1: diagnosis (development only)
# ---------------------------------------------------------------------------

LEVERS = {'S': (0.80, 0.85, 0.90, 0.95, 1.00, 1.05), 'V': (0.0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4),
          'R': (-0.1, 0.0, 0.1, 0.2, 0.3)}
LEVER_LABELS = {'S': 'supremacy scale k (expected total kept)', 'V': 'supremacy noise sigma (rates moved by '
                'exp(+/- sigma z), a mixture of C6 grids)', 'R': 'extra draw mass (exp(value) on the diagonal)',
                'C': 'calibration refit (free slope per line family and group) on raw C6S2'}


def ols(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    X = np.column_stack([np.ones(len(x)), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = float(resid @ resid / max(len(x) - 2, 1))
    cov = s2 * np.linalg.inv(X.T @ X)
    return {'intercept': float(beta[0]), 'slope': float(beta[1]), 'slope_se': float(math.sqrt(cov[1, 1])),
            'residual_variance': float(resid @ resid / len(x))}


def fixture_diagnostics(fx: pd.DataFrame, dists: Mapping, summaries: pd.DataFrame) -> dict:
    """Mean, spread, draws and low scores of C6S2's grid (and M's, benchmark only) against the results."""
    idx = fx.index.to_numpy()
    out = {'fixtures': int(len(fx))}
    margin = fx.margin.to_numpy(float)
    for name in ('research', 'M'):
        d = dists[name][idx]
        mu = d @ SUPPORT
        var = d @ SUPPORT ** 2 - mu ** 2
        fit = ols(mu, margin)
        out[name] = {'mean_predicted_margin': float(mu.mean()), 'sd_predicted_margin': float(mu.std()),
                     'margin_on_mean_slope': fit['slope'], 'margin_on_mean_slope_se': fit['slope_se'],
                     'mean_predicted_variance': float(var.mean()),
                     'variance_ratio': float(((margin - mu) ** 2).mean() / var.mean()),
                     'variance_ratio_after_mean_fit': float(fit['residual_variance'] / var.mean()),
                     'p_draw': float(d[:, K].mean()), 'p_within_one': float(d[:, K - 1:K + 2].sum(1).mean())}
    s = summaries.loc[idx]
    out['research'].update(p_total_le_1=float(s.p_total_le_1.mean()), p_nil_nil=float(s.p_nil_nil.mean()),
                           expected_total=float(s.expected_total.mean()))
    out['observed'] = {'mean_margin': float(margin.mean()), 'sd_margin': float(margin.std()),
                       'draw': float((margin == 0).mean()), 'within_one': float((np.abs(margin) <= 1).mean()),
                       'total_le_1': float((fx.total_goals <= 1).mean()), 'nil_nil': float((fx.total_goals == 0).mean()),
                       'mean_total': float(fx.total_goals.mean())}
    return out


def lever_scores(ev: pd.DataFrame, p: np.ndarray) -> dict:
    y = ev.y.to_numpy(float)
    a, b = logistic(p, y)
    return {'log_loss': float(nlc.log_loss(p, y).mean()), 'slope': b, 'intercept': a,
            'level_gap': float(p.mean() - y.mean())}


def diagnose(data: Mapping, args) -> int:
    fixtures, events, dists = prepare(data, args.workers)
    summaries = grid_summaries(data, fixtures, args.workers)
    dev_fx = fixtures.loc[fixtures.phase.eq('development')]
    ev = events.loc[events.phase.eq('development') & events.in_window]
    result = {'rule': 'development only; no candidate is scored here', 'source_commit': eh.git_commit(),
              'build_commit': data['source_commit'], 'checks': data['checks'],
              'event_counts': {'development_in_window': int(len(ev)),
                         'priced_from_m_share': float(ev.price_kind.eq('priced from M').mean())}}
    result['fixtures'] = {label: fixture_diagnostics(part, dists, summaries) for label, part in groups_of(dev_fx)}
    result['fixtures_by_group'] = {f'{label} {"blend" if fresh else "fallback"}': fixture_diagnostics(
        part.loc[part.fresh.eq(fresh)], dists, summaries) for label, part in list(groups_of(dev_fx))[:2]
        for fresh in (True, False) if part.fresh.eq(fresh).sum() > 50}
    result['events'] = {label: per_band(part, ('p_raw', 'p_c6s2', 'p_M')) for label, part in groups_of(ev)}
    result['events_by_group'] = {f'{label} {"blend" if fresh else "fallback"}': per_band(
        part.loc[part.fresh.eq(fresh)], ('p_raw', 'p_c6s2', 'p_M')) for label, part in list(groups_of(ev))[:2]
        for fresh in (True, False) if part.fresh.eq(fresh).sum() > 300}
    # Levers: development fixtures only; each value's raw no-loss scored on development events in the window.
    dev_keys = dev_fx.reset_index(drop=True)
    sub = ev.copy()
    position = {k: i for i, k in enumerate(dev_keys.fixture_key)}
    sub['fixture'] = sub.fixture_key.map(position).astype(int)
    levers = {}
    for kind, values in LEVERS.items():
        levers[kind] = {}
        for value in values:
            dist = research_distributions(data, dev_keys, Lever(kind, value), args.workers)
            p = event_probabilities(dist, sub)
            levers[kind][f'{value:g}'] = {label: lever_scores(part, p[sub.index.get_indexer(part.index)])
                                          for label, part in list(groups_of(sub))[:2]}
    # C: the calibration layer refitted with a free slope per family and group, in sample on development.
    levers['C'] = {}
    for label, part in list(groups_of(sub))[:2]:
        p = np.empty(len(part))
        fits = {}
        for (fam, fresh), g in part.groupby(['family', 'fresh']):
            a, b = logistic(g.p_raw, g.y)
            fits[f'{fam} {"blend" if fresh else "fallback"}'] = {'a': a, 'b': b, 'events': int(len(g))}
            p[part.index.get_indexer(g.index)] = nlc.apply(g.p_raw, (a, b))
        levers['C'][label] = {**lever_scores(part, p), 'fits': fits}
    result['levers'] = levers
    result['frozen_calibration'] = frozen_calibration()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'diagnosis.json').write_text(json.dumps(result, indent=1, sort_keys=True, default=float) + '\n',
                                                encoding='utf-8', newline='\n')
    (args.output / 'diagnosis.md').write_text(diagnosis_report(result), encoding='utf-8', newline='\n')
    return 0


def _p(x, d=1, signed=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return '-'
    return f"{100 * x:+.{d}f}" if signed else f"{100 * x:.{d}f}%"


def _n(x, d=3, signed=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return '-'
    return f"{x:+.{d}f}" if signed else f"{x:.{d}f}"


def diagnosis_report(result: Mapping) -> str:
    fx, ev, lev = result['fixtures'], result['events'], result['levers']
    L = ['# Research calibration fix: diagnosis (development only)', '',
         f"Generated by `scripts/research_calibration_fix.py --stage diagnose` at {result['source_commit'][:12]} "
         f"(build at {result['build_commit'][:12]}). Development: 1 Aug 2022 - 30 Jun 2025, the eight leagues and the "
         "Championship. Nothing here is a candidate score; no validation, retrospective or holdout row is read. "
         f"Events: every AH ladder offer in (1.20, 2.00], {result['event_counts']['development_in_window']:,} on development; "
         f"**{100 * result['event_counts']['priced_from_m_share']:.0f}% are lines priced from M** (main-line-only odds: "
         "which lines are events depends on that price; probabilities and outcomes never do).", '',
         '## 1. The goal margin: mean and spread', '',
         'C6S2\'s grid (blend where both sides are fresh, C6 otherwise) against the results; M (margin-free market grid) '
         'beside it as a benchmark only. "Margin on mean" is the OLS slope of the actual goal margin on the predicted '
         'mean margin: below 1 the predicted supremacy is too wide, above 1 too narrow. "Variance ratio" is the mean '
         'squared error of the margin over the mean predicted variance: above 1 the distribution is too narrow '
         '(overconfident) for its own errors; "after mean fit" uses the residual of that regression instead.', '',
         '| Scope | Fixtures | Margin on mean (C6S2) | (M) | Variance ratio (C6S2) | (M) | After mean fit (C6S2) | '
         'Predicted SD of mean (C6S2) | (M) |',
         '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for label, d in fx.items():
        r, m = d['research'], d['M']
        L.append(f"| {label} | {d['fixtures']:,} | {r['margin_on_mean_slope']:.3f} ({r['margin_on_mean_slope_se']:.3f}) "
                 f"| {m['margin_on_mean_slope']:.3f} | {r['variance_ratio']:.3f} | {m['variance_ratio']:.3f} | "
                 f"{r['variance_ratio_after_mean_fit']:.3f} | {r['sd_predicted_margin']:.3f} | {m['sd_predicted_margin']:.3f} |")
    L += ['', 'By C6S2 group (blend: both sides fresh; fallback: C6 alone):', '',
          '| Scope | Fixtures | Margin on mean | Variance ratio | After mean fit |', '|---|---:|---:|---:|---:|']
    for label, d in result['fixtures_by_group'].items():
        r = d['research']
        L.append(f"| {label} | {d['fixtures']:,} | {r['margin_on_mean_slope']:.3f} ({r['margin_on_mean_slope_se']:.3f}) | "
                 f"{r['variance_ratio']:.3f} | {r['variance_ratio_after_mean_fit']:.3f} |")
    L += ['', '## 2. Draws and low scores', '',
          '| Scope | P(draw) C6S2 / M / observed | P(abs margin <= 1) C6S2 / M / observed | P(total <= 1) C6S2 / observed | '
          'P(0-0) C6S2 / observed | Mean total C6S2 / observed |', '|---|---|---|---|---|---|']
    for label, d in fx.items():
        r, m, o = d['research'], d['M'], d['observed']
        L.append(f"| {label} | {_p(r['p_draw'])} / {_p(m['p_draw'])} / {_p(o['draw'])} | {_p(r['p_within_one'])} / "
                 f"{_p(m['p_within_one'])} / {_p(o['within_one'])} | {_p(r['p_total_le_1'])} / {_p(o['total_le_1'])} | "
                 f"{_p(r['p_nil_nil'])} / {_p(o['nil_nil'])} | {r['expected_total']:.2f} / {o['mean_total']:.2f} |")
    L += ['', '## 3. AH no-loss per line band: before and after C6S2\'s calibration step', '',
          'Raw: C6S2\'s grid; calibrated: the frozen c6s2-v1 step (per line family and group, slopes bounded to '
          '[0.85, 1.25]); M benchmark. Slope / level gap (mean forecast minus observed) / failing tenths (30+ '
          'matches, more than 5 points off).', '',
          '| Scope | Band | Events (fixtures) | Raw | Calibrated | M |', '|---|---|---:|---|---|---|']
    for label in [EIGHT, CHAMPIONSHIP] + sorted(k for k in ev if k not in (EIGHT, CHAMPIONSHIP)):
        for b, cols in ev[label].items():
            if label not in (EIGHT, CHAMPIONSHIP) and b != 'all':
                continue
            cell = lambda c: (f"{_n(cols[c]['slope'], 2)} / {_p(cols[c]['level_gap'], 1, True)} pts / "
                              f"{len(cols[c]['failing_tenths'])}")
            L.append(f"| {label} | {b} | {cols['p_raw']['events']:,} ({cols['p_raw']['fixtures']:,}) | {cell('p_raw')} | "
                     f"{cell('p_c6s2')} | {cell('p_M')} |")
    L += ['', 'By C6S2 group, all bands:', '', '| Scope | Events | Raw | Calibrated | M |', '|---|---:|---|---|---|']
    for label, d in result['events_by_group'].items():
        cols = d['all']
        cell = lambda c: f"{_n(cols[c]['slope'], 2)} / {_p(cols[c]['level_gap'], 1, True)} pts"
        L.append(f"| {label} | {cols['p_raw']['events']:,} | {cell('p_raw')} | {cell('p_c6s2')} | {cell('p_M')} |")
    fc = result['frozen_calibration']
    L += ['', 'The frozen calibration step (c6s2-v1): fitted slope b_hat and the slope used (bound 0.85):', '',
          '| Group | Family | Events | b_hat | b used | a |', '|---|---|---:|---:|---:|---:|']
    for g, fams in fc.items():
        for f, v in fams.items():
            L.append(f"| {g} | {f} | {v['events']:,} | {_n(v['b_hat'])} | {_n(v['b'])} | {_n(v['a'])} |")
    L += ['', '## 4. One lever at a time (development, raw no-loss, in sample)', '',
          'Each lever changes C6S2\'s grid by one number; no calibration step after it. Log loss per event, slope and '
          'level gap of the raw no-loss on development events. C refits the calibration step with a free slope.', '',
          '| Lever | Value | Eight: log loss | slope | level | Championship: log loss | slope | level |',
          '|---|---|---:|---:|---:|---:|---:|---:|']
    for kind in ('S', 'V', 'R'):
        for value, d in lev[kind].items():
            e, c = d[EIGHT], d[CHAMPIONSHIP]
            L.append(f"| {kind} {LEVER_LABELS[kind].split(' (')[0]} | {value} | {e['log_loss']:.5f} | "
                     f"{_n(e['slope'], 3)} | {_p(e['level_gap'], 1, True)} | {c['log_loss']:.5f} | {_n(c['slope'], 3)} | "
                     f"{_p(c['level_gap'], 1, True)} |")
    e, c = lev['C'][EIGHT], lev['C'][CHAMPIONSHIP]
    L.append(f"| C calibration refit | free | {e['log_loss']:.5f} | {_n(e['slope'], 3)} | {_p(e['level_gap'], 1, True)} | "
             f"{c['log_loss']:.5f} | {_n(c['slope'], 3)} | {_p(c['level_gap'], 1, True)} |")
    for scope in (EIGHT, CHAMPIONSHIP):
        fits = lev['C'][scope]['fits']
        L.append('')
        L.append(f"C's fitted slopes, {scope}: " + '; '.join(f"{k} {_n(v['b'], 2)} ({v['events']:,})"
                                                         for k, v in fits.items()))
    return '\n'.join(L) + '\n'


def frozen_calibration() -> dict:
    import research_no_loss_live as nll
    groups = nll.parameters()[nll.LIVE]['groups']
    return {g: {f: {k: v[k] for k in ('a', 'b', 'b_hat', 'events')} for f, v in fams.items()}
            for g, fams in groups.items()}


# ---------------------------------------------------------------------------
# Step 0: the Championship gate's matches re-scored with real C6S2
# ---------------------------------------------------------------------------

GATE = REPO / 'evaluation' / 'championship_gate'


def championship_gate_inputs(workers=None) -> tuple:
    """C6S2's inputs for every Championship match the gate scored (to its own end, 10 Dec 2026): C's rates, the
    frozen eight-league C6 window fit (the gate's rule) and C6F2xg's rates where both sides are fresh. The feature
    store drops every locked match (a locked run's builder: the eight leagues from 2 Dec 2026 are forward holdout 2)."""
    import championship_release_gate as gate
    import fotmob_features as ff
    import fotmob_phase10_candidates as fpc
    import research_fotmob_v2 as rf
    import research_no_loss_live as nll
    import research_no_loss_model as nlm
    cache = REPO / '.football_cache'
    cfg = gate.harness_config(cache)
    end = pd.Timestamp(cfg['end_exclusive'])
    if end > pd.Timestamp('2026-12-10'):
        raise ValueError('the gate re-score never reaches the cagey refit holdout (from 10 Dec 2026)')
    out = eh.evaluate_league(CHAMPIONSHIP, str(cache), cfg, False, keep={'C'})
    research = sorted((r for r in out[6] if r.get('scored')), key=lambda r: r['date'])
    windows = eh.fold_windows(cfg, end)
    fits = eh.c6_harness_fits()
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, cache, end, False), cfg)
    recorder = fpc.Recorder(ff.FotmobFeaturesV2(base))
    s = rf.spec(['xg'])
    features = rf.candidate_features(rf.research_values(research, recorder, base.store), s)
    freeze = nll.parameters()
    inputs = {}
    for r, feature in zip(research, features):
        h = gate.c6_fit_for(gate.fold_origin(pd.Timestamp(r['date']), windows), fits)
        fresh = feature is not None
        inputs[r['fixture_key']] = {
            'rates': [float(x) for x in r['goal_rates']], 'fresh': fresh,
            'low': {'rho': float(h['rho']), 'delta': float(h['delta'])}, 'slope': {'slope': float(h['slope'])},
            'xg_rates': (nlm.frozen_xg_rates(r['goal_rates'], feature, freeze['C6F2xg_fit'], s) if fresh
                         else [float(x) for x in r['goal_rates']])}
    leakage = {'feature_matches_not_finished_before_cutoff': recorder.late,
               'stored_domestic_holdout_matches': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                                      for m in base.store.matches),
               'stored_matches_on_or_after_end': sum(m.kickoff >= pd.Timestamp(end, tz='UTC')
                                                     for m in base.store.matches)}
    return inputs, leakage, str(end.date())


def baseline_report(result: Mapping) -> str:
    g = result['gate_rule']
    L = ['# Championship research baseline with real C6S2 (step 0)', '',
         'The Championship release gate (`championship-ah-no-loss-v1`, PR #320) scored the research tier as C6S2 ran '
         'without FotMob history (`c6_fallback`). With the FotMob backfill stored (PR #323), C6S2 blends wherever both '
         'sides have fresh features. This re-scores the gate\'s own events (`evaluation/championship_gate/events.csv.gz`: '
         f"{result['matches']:,} matches to {result['gate_end_exclusive']} exclusive, {result['events']:,} events, the "
         'gate\'s lines, prices and outcomes) with real C6S2; nothing else changes. Report only: the gate\'s recorded '
         'result stands and is not re-recorded.', '',
         f"C6S2 blends on {result['blend_matches']:,} of {result['matches']:,} matches (by period: "
         + ', '.join(f"{p} {result['blend_matches_by_phase'].get(p, 0):,} of {n:,}" for p, n in
                     result['matches_by_phase'].items())
         + '; 2022/23 has no FotMob history, so it stays on the fallback). Check: C6 rebuilt here equals the gate\'s '
         f"C6 to {result['c6_reproduced_max_abs_difference']:.1e}; leakage counters all zero.", '',
         '## The gate\'s rule (slope 0.90-1.10 over every event; per floor family no tenth band of 30+ matches more '
         'than 5 points off)', '',
         '| Research model | Mean forecast | Observed | Slope | Failing bands | Passes |', '|---|---:|---:|---:|---:|---|']
    for label, key in (('C6S2 as gated (c6_fallback)', 'fallback'), ('C6S2, real (blend where fresh)', 'c6s2'),
                       ('Cagey (D_pow2), context', 'cagey'), ('Market M, reference', 'market')):
        t = g[key]
        L.append(f"| {label} | {_p(t['mean_forecast'])} | {_p(t['observed_rate'])} | {t['slope']:.3f} | "
                 f"{len(t['failing_bands'])} | {'yes' if t['passes'] else 'no'} |")
    L += ['', 'Real C6S2\'s failing bands: ' + '; '.join(
        f"{b['line_band']:+d} {b['band_lower']:.1f}-{b['band_lower'] + 0.1:.1f}: {b['matches']} matches, "
        f"{_p(b['mean_forecast'])} vs {_p(b['observed_rate'])}" for b in g['c6s2']['failing_bands']) + '.', '',
          '## PR #321\'s AH metrics per line band (every gate event)', '',
          '| Band | Model | Events (fixtures) | Mean forecast | Observed | Brier | Log loss | Slope | Intercept | '
          'Failing tenths |', '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    names = {'p_fallback': 'C6S2 as gated (fallback)', 'p_c6s2': 'C6S2 real', 'p_cagey': 'cagey (D_pow2)',
             'p_market': 'M benchmark'}
    for b, cols in result['line_bands'].items():
        for c, m in cols.items():
            L.append(f"| {b} | {names[c]} | {m['events']:,} ({m['fixtures']:,}) | {_p(m['mean_forecast'])} | "
                     f"{_p(m['observed'])} | {m['brier']:.4f} | {m['log_loss']:.4f} | {_n(m['slope'], 2)} | "
                     f"{_n(m['intercept'], 2)} | {len(m['failing_tenths'])} |")
    L += ['', '## By period', '', '| Period | Model | Fixtures | Log loss | Slope | Level gap |', '|---|---|---:|---:|---:|---:|']
    for p, cols in result['by_phase'].items():
        for c, m in cols.items():
            L.append(f"| {p} | {c} | {m['fixtures']:,} | {m['log_loss']:.4f} | {_n(m['slope'], 3)} | "
                     f"{_p(m['level_gap'], 1, True)} pts |")
    L += ['', 'Blend matches only: ' + '; '.join(
        f"{c} slope {m['slope']:.3f}, log loss {m['log_loss']:.4f}" for c, m in result['blend_only'].items())
        + f" ({result['blend_only']['c6s2']['fixtures']:,} matches).", '',
          '**Price dependence.** The gate prices the quoted main line at the period bookmaker\'s real quote and every '
          'other line from M at an average margin, so which lines are events rests mostly on model-priced lines; '
          'probabilities and outcomes do not depend on a price.']
    return '\n'.join(L) + '\n'


def baseline(data: Mapping, args) -> int:
    """Step 0: the gate's own events (evaluation/championship_gate/events.csv.gz), research re-priced with real C6S2
    (blend where both sides are fresh, c6_fallback otherwise), beside the gate's c6_fallback figures."""
    import championship_release_gate as gate
    import research_no_loss_live as nll
    cfg = gate.load_config()['gate']
    inputs, leakage, end = championship_gate_inputs(args.workers)
    if any(leakage.values()):
        raise ValueError(f'leakage: {leakage}')
    events = pd.read_csv(GATE / 'events.csv.gz')
    w = float(nll.parameters()[nll.LIVE]['w'])
    keys = sorted(set(events.fixture_key))
    missing = [k for k in keys if k not in inputs]
    if missing:
        raise ValueError(f'{len(missing)} gate matches without C6S2 inputs')
    fixtures = pd.DataFrame({'fixture_key': keys})
    blend = research_distributions({'inputs': inputs}, fixtures, workers=args.workers)
    c6 = research_distributions({'inputs': {k: {**v, 'fresh': False} for k, v in inputs.items()}}, fixtures,
                                workers=args.workers)
    position = {k: i for i, k in enumerate(keys)}
    idx = events.fixture_key.map(position).to_numpy()
    sign = np.where(events.side.eq('home'), 1, -1)
    threshold = -np.floor(events.line.to_numpy() + 1e-9).astype(int)
    events['fresh'] = events.fixture_key.map({k: v['fresh'] for k, v in inputs.items()}).astype(bool)
    events['family'] = np.where(events.line > 0, 'ah_plus', 'ah_zero_minus')
    events['p_c6_rebuilt'] = no_loss(c6, idx, sign, threshold)
    events['p_raw'] = no_loss(blend, idx, sign, threshold)
    events['p_c6s2'] = calibrated_c6s2(events.p_raw.to_numpy(), events)
    events['band'] = events.line.map(band)
    reproduced = float(np.abs(events.p_c6_rebuilt - events.p_research_c6).max())
    result = {'gate_end_exclusive': end, 'leakage': leakage, 'w': w,
              'c6_reproduced_max_abs_difference': reproduced,
              'matches': int(len(keys)), 'events': int(len(events)),
              'blend_matches': int(sum(inputs[k]['fresh'] for k in keys)),
              'blend_matches_by_phase': {p: int(g.loc[g.fresh].fixture_key.nunique()) for p, g in events.groupby('phase')},
              'matches_by_phase': {p: int(g.fixture_key.nunique()) for p, g in events.groupby('phase')},
              'gate_rule': {'fallback': gate.check(events, 'p_research', cfg), 'c6s2': gate.check(events, 'p_c6s2', cfg),
                            'cagey': gate.check(events, 'p_cagey', cfg), 'market': gate.check(events, 'p_market', cfg)},
              'line_bands': per_band(events.rename(columns={'p_research': 'p_fallback'}),
                                     ('p_fallback', 'p_c6s2', 'p_cagey', 'p_market')),
              'by_phase': {p: {'fallback': metrics(g, 'p_research'), 'c6s2': metrics(g, 'p_c6s2'),
                               'market': metrics(g, 'p_market')} for p, g in events.groupby('phase')},
              'blend_only': {'fallback': metrics(events.loc[events.fresh], 'p_research'),
                             'c6s2': metrics(events.loc[events.fresh], 'p_c6s2'),
                             'market': metrics(events.loc[events.fresh], 'p_market')}}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'championship_baseline.json').write_text(
        json.dumps(result, indent=1, sort_keys=True, default=float) + '\n', encoding='utf-8', newline='\n')
    (args.output / 'championship_baseline.md').write_text(baseline_report(result), encoding='utf-8', newline='\n')
    g = result['gate_rule']
    print(f"c6 reproduced {reproduced:.2e}; slope fallback {g['fallback']['slope']:.3f} "
          f"({len(g['fallback']['failing_bands'])} bands), C6S2 {g['c6s2']['slope']:.3f} "
          f"({len(g['c6s2']['failing_bands'])} bands); blend matches {result['blend_matches']} of {len(keys)}")
    return 0


# ---------------------------------------------------------------------------
# Step 3: the verdict (rule.md, "Scoring")
# ---------------------------------------------------------------------------

SCORED_PERIODS = ('validation', 'retrospective')


def gain(part: pd.DataFrame, candidate: str, base: str, alpha: float) -> dict:
    """Baseline minus candidate no-loss log loss per event (positive: the candidate is better), whole kickoff weeks
    resampled."""
    y = part.y.to_numpy(float)
    per = nlc.log_loss(part[base], y) - nlc.log_loss(part[candidate], y)
    brier = (part[base] - y) ** 2 - (part[candidate] - y) ** 2
    return {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()), 'weeks': int(part.week.nunique()),
            'log_loss_gain': float(np.mean(per)), 'interval': boot_weeks(part.week, per, alpha),
            'interval_95': boot_weeks(part.week, per), 'brier_gain': float(np.mean(brier)),
            'brier_interval_95': boot_weeks(part.week, brier)}


def calibration_verdict(part: pd.DataFrame, candidate: str, base: str) -> dict:
    """rule.md: the slope over every event and in every line band with at least 30 fixtures is in 0.90-1.10 or closer
    to 1 than the baseline's on the same events; no tenth band (per line band) holding at least 30 distinct matches is
    more than 5 points from its observed rate."""
    cells, ok = {}, True
    for name in ('all',) + BANDS:
        g = part if name == 'all' else part.loc[part.band.eq(name)]
        if g.empty:
            continue
        c, z = metrics(g, candidate), metrics(g, base)
        judged = name == 'all' or c['fixtures'] >= BAND_MIN_MATCHES
        slope_ok = c['slope'] is not None and (SLOPE_LOW <= c['slope'] <= SLOPE_HIGH or (
            z['slope'] is not None and abs(c['slope'] - 1) < abs(z['slope'] - 1)))
        tenths_ok = not c['failing_tenths'] or name == 'all'
        passes = bool(slope_ok and tenths_ok)
        ok &= passes or not judged
        cells[name] = {'judged': judged, 'slope': c['slope'], 'base_slope': z['slope'], 'slope_ok': bool(slope_ok),
                       'level_gap': c['level_gap'], 'base_level_gap': z['level_gap'],
                       'failing_tenths': c['failing_tenths'], 'base_failing_tenths': len(z['failing_tenths']),
                       'passes': passes}
    return {'cells': cells, 'passes': bool(ok)}


def verdict(events: pd.DataFrame, candidate: str, base: str, alpha: float) -> dict:
    """Per group (eight leagues, Championship): validation and retrospective pooled (gain interval at `alpha` clear
    of zero, calibration) and each period's point estimate above zero. Qualifies only when both groups pass."""
    out, ok = {}, True
    for group in GROUPS:
        g = events.loc[events.group.eq(group) & events.phase.isin(SCORED_PERIODS) & events.in_window]
        pooled = gain(g, candidate, base, alpha)
        periods = {p: gain(g.loc[g.phase.eq(p)], candidate, base, alpha) for p in SCORED_PERIODS}
        cal = calibration_verdict(g, candidate, base)
        interval_clear = pooled['interval'] is not None and pooled['interval']['low'] > 0
        each_positive = all(v['log_loss_gain'] > 0 for v in periods.values())
        passes = bool(interval_clear and each_positive and cal['passes'])
        ok &= passes
        out[group] = {'pooled': pooled, 'periods': periods, 'calibration': cal,
                      'calibration_by_period': {p: calibration_verdict(g.loc[g.phase.eq(p)], candidate, base)
                                                for p in SCORED_PERIODS},
                      'interval_clear': bool(interval_clear), 'each_period_positive': bool(each_positive),
                      'passes': passes}
    return {'groups': out, 'qualifies': bool(ok)}


# ---------------------------------------------------------------------------
# Steps 2-3: the candidates (rule.md), fitted on development only, and their scores
# ---------------------------------------------------------------------------

CANDIDATES = ('A1', 'A2', 'A3')
ALPHA = 0.05 / len(CANDIDATES)
PRIOR_SD = 0.20  # A3's normal prior on every league offset
CANDIDATE_LABELS = {'A1': 'A1 AH calibration refit', 'A2': 'A2 league supremacy scale, then A1\'s refit',
                    'A3': 'A3 partially pooled calibration by league'}
GROUP_NAMES = {True: 'blend', False: 'c6_fallback'}


def fit_steps(dev: pd.DataFrame, column: str) -> dict:
    """A1's step: (a, b) per AH family and C6S2 group, unbounded unpenalised logistic ML on development events."""
    out = {}
    for (fam, fresh), g in dev.groupby(['family', 'fresh']):
        a, b = nlc.fit(g[column], g.y)
        out[f'{GROUP_NAMES[bool(fresh)]}|{fam}'] = {'a': a, 'b': b, 'events': int(len(g))}
    return out


def step_keys(events: pd.DataFrame) -> np.ndarray:
    return (events.fresh.map(GROUP_NAMES) + '|' + events.family).to_numpy()


def apply_steps(events: pd.DataFrame, column: str, steps: Mapping, offsets: Optional[Mapping] = None) -> np.ndarray:
    keys = step_keys(events)
    a = np.array([steps[k]['a'] for k in keys])
    b = np.array([steps[k]['b'] for k in keys])
    if offsets is not None:
        a = a + events.league.map(lambda x: offsets[x]['da']).to_numpy(float)
        b = b + events.league.map(lambda x: offsets[x]['db']).to_numpy(float)
    return 1 / (1 + np.exp(-(a + b * nlc.logit(events[column].to_numpy(float)))))


def fit_pooled_by_league(dev: pd.DataFrame, column: str, start: Mapping) -> tuple:
    """A3: the four (a, b) and a (da, db) per league, penalised ML (normal prior PRIOR_SD on every offset)."""
    from scipy.optimize import minimize
    keys = sorted(start)
    leagues = sorted(set(dev.league))
    ki = pd.Series(step_keys(dev)).map({k: i for i, k in enumerate(keys)}).to_numpy()
    li = dev.league.map({k: i for i, k in enumerate(leagues)}).to_numpy()
    x, y = nlc.logit(dev[column].to_numpy(float)), dev.y.to_numpy(float)
    nk, nl, n = len(keys), len(leagues), len(dev)

    def unpack(theta):
        return theta[:nk], theta[nk:2 * nk], theta[2 * nk:2 * nk + nl], theta[2 * nk + nl:]

    def loss(theta):
        a, b, da, db = unpack(theta)
        eta = a[ki] + da[li] + (b[ki] + db[li]) * x
        r = 1 / (1 + np.exp(-eta)) - y
        value = np.sum(np.logaddexp(0, eta) - y * eta) + (da @ da + db @ db) / (2 * PRIOR_SD ** 2)
        grad = np.concatenate([np.bincount(ki, r, nk), np.bincount(ki, r * x, nk),
                               np.bincount(li, r, nl) + da / PRIOR_SD ** 2,
                               np.bincount(li, r * x, nl) + db / PRIOR_SD ** 2])
        return value / n, grad / n

    theta0 = np.concatenate([[start[k]['a'] for k in keys], [start[k]['b'] for k in keys], np.zeros(2 * nl)])
    result = minimize(loss, theta0, jac=True, method='L-BFGS-B', options={'maxiter': 5000, 'gtol': 1e-10})
    a, b, da, db = unpack(result.x)
    steps = {k: {'a': float(a[i]), 'b': float(b[i]), 'events': start[k]['events']} for i, k in enumerate(keys)}
    offsets = {lg: {'da': float(da[i]), 'db': float(db[i])} for i, lg in enumerate(leagues)}
    return steps, offsets


def league_scales(fixtures: pd.DataFrame, dist: np.ndarray) -> dict:
    """A2's k_L: OLS slope of the actual margin on C6S2's predicted mean margin over each league's development
    fixtures, shrunk to the pooled nine-league slope by empirical Bayes. Results only."""
    dev = fixtures.loc[fixtures.phase.eq('development')]
    mu = dist[dev.index.to_numpy()] @ SUPPORT
    pooled = ols(mu, dev.margin.to_numpy(float))['slope']
    raw = {}
    for league, part in dev.groupby('league'):
        fit = ols(mu[dev.index.get_indexer(part.index)], part.margin.to_numpy(float))
        raw[league] = (fit['slope'], fit['slope_se'])
    slopes = np.array([v[0] for v in raw.values()])
    tau2 = max(0.0, float(np.var(slopes, ddof=1) - np.mean([v[1] ** 2 for v in raw.values()])))
    out = {}
    for league, (s, se) in raw.items():
        weight = tau2 / (tau2 + se ** 2) if tau2 > 0 else 0.0
        out[league] = {'raw': s, 'se': se, 'weight': weight, 'k': pooled + weight * (s - pooled)}
    return {'pooled': pooled, 'tau2': tau2, 'leagues': out}


class Scaled:
    """Picklable transform: the supremacy scale k carried by each input (A2)."""

    def __call__(self, inp, w):
        return lever_distribution(inp, w, 'S', inp['k'])


def fit_candidates(data: Mapping, fixtures: pd.DataFrame, events: pd.DataFrame, dists: Mapping, workers=None) -> dict:
    """Fits every candidate on development (in-window events, development results) and adds p_<candidate> to
    `events` for every period. Returns the frozen parameters."""
    dev = events.loc[events.phase.eq('development') & events.in_window]
    a1 = fit_steps(dev, 'p_raw')
    events['p_A1'] = apply_steps(events, 'p_raw', a1)
    scales = league_scales(fixtures, dists['research'])
    league_of = dict(zip(fixtures.fixture_key, fixtures.league))
    scaled_inputs = {k: {**v, 'k': scales['leagues'][league_of[k]]['k']} for k, v in data['inputs'].items()
                     if k in league_of}
    dists['A2'] = research_distributions({'inputs': scaled_inputs}, fixtures, Scaled(), workers)
    events['p_A2_raw'] = event_probabilities(dists['A2'], events)
    a2 = fit_steps(events.loc[dev.index], 'p_A2_raw')
    events['p_A2'] = apply_steps(events, 'p_A2_raw', a2)
    a3, offsets = fit_pooled_by_league(dev, 'p_raw', a1)
    events['p_A3'] = apply_steps(events, 'p_raw', a3, offsets)
    return {'A1': {'steps': a1}, 'A2': {'scales': scales, 'steps': a2},
            'A3': {'steps': a3, 'offsets': offsets, 'prior_sd': PRIOR_SD},
            'fit': 'development events in (1.20, 2.00] and development results only (1 Aug 2022 - 30 Jun 2025)'}


def league_table(events: pd.DataFrame, columns: Sequence[str]) -> dict:
    out = {}
    part = events.loc[events.phase.isin(SCORED_PERIODS) & events.in_window]
    for league, g in part.groupby('league'):
        out[league] = {}
        for c in columns:
            m = metrics(g, c)
            out[league][c] = {**{k: v for k, v in m.items() if k != 'failing_tenths'},
                              'failing_tenths': len(m['failing_tenths'])}
            if c != 'p_c6s2':
                out[league][c]['gain'] = gain(g, c, 'p_c6s2', 0.05)
    return out


def score(data: Mapping, args) -> int:
    fixtures, events, dists = prepare(data, args.workers)
    params = fit_candidates(data, fixtures, events, dists, args.workers)
    columns = ['p_c6s2'] + [f'p_{c}' for c in CANDIDATES]
    result = {'rule': RULE, 'source_commit': eh.git_commit(), 'build_commit': data['source_commit'],
              'alpha': ALPHA, 'parameters': params, 'verdicts': {}, 'development': {}, 'tables': {}}
    dev = events.loc[events.phase.eq('development') & events.in_window]
    for c in CANDIDATES:
        result['verdicts'][c] = verdict(events, f'p_{c}', 'p_c6s2', ALPHA)
        result['development'][c] = {g: gain(dev.loc[dev.group.eq(g)], f'p_{c}', 'p_c6s2', ALPHA) for g in GROUPS}
    for group in GROUPS:
        g = events.loc[events.group.eq(group) & events.in_window]
        result['tables'][group] = {p: per_band(g.loc[g.phase.eq(p)], columns + ['p_M'])
                                   for p in ('development',) + SCORED_PERIODS}
        q = g.loc[g.phase.isin(SCORED_PERIODS)]
        result['tables'][group]['validation_and_retrospective'] = per_band(q, columns + ['p_M'])
        result['tables'][group]['quoted_main_line_only'] = per_band(q.loc[q.price_kind.eq('quoted main line')],
                                                                    columns + ['p_M'])
    result['leagues'] = league_table(events, columns)
    qualified = [c for c in CANDIDATES if result['verdicts'][c]['qualifies']]
    best = max(CANDIDATES, key=lambda c: result['verdicts'][c]['groups'][EIGHT]['pooled']['log_loss_gain'])
    result['qualified'] = qualified
    result['best_for_picks'] = best
    result['priced_from_m_share'] = {p: float(events.loc[events.phase.eq(p) & events.in_window].price_kind.eq(
        'priced from M').mean()) for p in ('development',) + SCORED_PERIODS}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(result, indent=1, sort_keys=True, default=float) + '\n',
                                              encoding='utf-8', newline='\n')
    (args.output / 'frozen_parameters.json').write_text(
        json.dumps(params, indent=1, sort_keys=True, default=float) + '\n', encoding='utf-8', newline='\n')
    with open(args.output / 'events.pkl', 'wb') as handle:  # scratch for the report
        pickle.dump(events, handle)
    for c in CANDIDATES:
        v = result['verdicts'][c]['groups']
        print(c, {g: (round(v[g]['pooled']['log_loss_gain'], 5), v[g]['pooled']['interval'],
                      v[g]['calibration']['passes'], v[g]['passes']) for g in GROUPS})
    print('qualified', qualified, 'best', best)
    return 0


# ---------------------------------------------------------------------------
# Step 5: effect on picks (archived runs from 16 Nov 2026, today's rules; report only)
# ---------------------------------------------------------------------------

PICKS_FROM = '2026-11-16'
GRADED_BEFORE = '2026-12-02'  # forward holdout 2 starts here and is never read
RESEARCH_GATE = 0.70  # the dormant strong master's research_gate, applied as a counterfactual only
ARMS = ('C6S2', 'candidate')


def live_rows(predictions: pd.DataFrame, clock: pd.Timestamp, freeze: Mapping) -> dict:
    """Per domestic v5 forecast row: C6's rates and frozen fit, C6F2xg's rates where both sides are fresh (FotMob
    collected before the run's clock, the run day's training histories; research_no_loss_c6s_shortlist.live_inputs)."""
    import fotmob_features as ff
    import research_fotmob_v2 as rf
    import research_no_loss_c6s_shortlist as rnc
    from team_research import decode
    index = json.loads((REPO / 'fotmob_collector' / 'data' / 'index.json').read_text(encoding='utf-8'))['fixtures']
    collected = {v['fixture_id']: pd.Timestamp(v.get('collected_at_utc')) for v in index.values()
                 if v.get('collected_at_utc')}
    full = rnc._export()
    store = ff.FotmobStore([m for m in full.matches if m.match_id in collected and collected[m.match_id] < clock],
                           full.summary)
    keys = ff._league_keys_by_name()
    rows = []
    for p in predictions.to_dict('records'):
        key = keys.get(str(p.get('league') or '').casefold())
        evidence = decode(p.get('team_research_json'))
        if key not in rf.LIVE_LEAGUES or not evidence.get('c6_fit') or not evidence.get('goal_rates'):
            continue
        rows.append((p, key, evidence))
    histories = {key: ff.training_history(key, clock) for key in sorted({k for _, k, _ in rows})}
    v2 = ff.FotmobFeaturesV2(ff.FotmobFeatures(store, histories))
    s = rf.spec(['xg'])
    fit = freeze['C6F2xg_fit']
    scales = {k: tuple(v) for k, v in fit['scales'].items()}
    out = {}
    for p, key, evidence in rows:
        home = p.get('model_home_team') or p['home_team']
        away = p.get('model_away_team') or p['away_team']
        feature = rf.candidate_features([rf.row_values(v2, key, home, away, str(pd.Timestamp(p['kickoff_utc']).date()),
                                                       None)], s)[0]
        rates = [float(x) for x in evidence['goal_rates']]
        xg = ([float(x) for x in rf.adjusted_rates(rates, fit, rf.vectors(feature, s, scales), s)]
              if feature is not None else rates)
        out[(str(p['league']), str(p['home_team']), str(p['away_team']), str(p['kickoff_utc']))] = {
            'league_key': key, 'rates': rates, 'xg_rates': xg, 'fresh': feature is not None,
            'c6_fit': evidence['c6_fit']}
    return out


def arm_margins(info: Mapping, arm: str, params: Mapping, candidate: str, w: float) -> dict:
    """The arm's settlement distribution (margin -> probability, team_research's format) on the forecast's C6 fit."""
    import research_low_score_sharpen as c6
    from asian_handicap import margins as margin_json
    rates = c6s2_rates(info, w)
    if arm == 'candidate' and candidate == 'A2':
        rates = lever_rates(rates, 'S', params['A2']['scales']['leagues'][info['league_key']]['k'])
    return json.loads(margin_json(c6.live_grid(rates, info['c6_fit'])))


def arm_no_loss(p: float, family: str, info: Mapping, arm: str, params: Mapping, candidate: str) -> float:
    import research_no_loss_live as nll
    group = GROUP_NAMES[bool(info['fresh'])]
    if arm == 'C6S2':
        return nll.calibrated(p, family, group)
    spec = params[candidate]
    step = spec['steps'][f'{group}|{family}']
    a, b = step['a'], step['b']
    if candidate == 'A3':
        off = spec['offsets'].get(info['league_key'], {'da': 0.0, 'db': 0.0})
        a, b = a + off['da'], b + off['db']
    return float(nlc.apply([p], (a, b))[0])


def replay_arm(folder: Path, summary: dict, arm: str, rows: dict, params: Mapping, candidate: str, w: float):
    """The run's value list rebuilt with the arm's research no-loss, positive-return probability and expected return
    on AH offers, read as live C6S2 reads its block (profit_shortlist.no_loss_fields: the arm's grid for these columns
    only, C6's settlement everywhere else). Recorded blocks are ignored (research_no_loss_live.c6_only), so runs from
    before and after 8 Dec 2026 replay alike and the two arms differ only in the AH no-loss columns."""
    import profit_shortlist as ps
    import research_no_loss_compare as cmp
    import research_no_loss_live as nll
    original_fields = ps.no_loss_fields
    cache = {}

    def ident(row):
        return (str(row.get('league')), str(row.get('home_team')), str(row.get('away_team')),
                str(row.get('kickoff_utc')))

    def no_loss_fields(item, row, evidence, now, rule, probs, price, cost):
        original_fields(item, row, evidence, now, rule, probs, price, cost)
        key = ident(row)
        info = rows.get(key)
        if info is None or probs is None or price is None or not str(item.get('market') or '').startswith(
                'Asian Handicap '):
            return
        if key not in cache:
            cache[key] = arm_margins(info, arm, params, candidate, w)
        view = nll.offer_probabilities(cache[key], item)
        if view is None:
            return
        kinds = ('win', 'half_win', 'push', 'half_loss', 'loss')
        mass = np.array([view['p_' + k] for k in kinds])
        returns = np.array([price - 1, (price - 1) / 2, 0, -.5, -1]) - cost
        line = item.get('handicap_line')
        line = None if line is None or (isinstance(line, float) and np.isnan(line)) else float(line)
        q = arm_no_loss(float(mass[returns >= -1e-12].sum()), nlc.family(item['market'], line), info, arm, params,
                        candidate)
        expected = float(mass @ returns)
        item.update(research_no_loss_probability=q, rank_probability=q, predicted_probability=q,
                    research_positive_return_probability=float(mass[returns > 1e-12].sum()),
                    research_expected_return=expected, research_expected_value=1 + expected)

    ps.no_loss_fields = no_loss_fields
    try:
        with nll.c6_only():
            return cmp.replay(folder, summary, ps.RULE_NO_LOSS)
    finally:
        ps.no_loss_fields = original_fields


def picks_one(root: str, sha: str, params: Mapping, candidate: str) -> dict:
    """One archived run: both arms' value lists (AH picks) and AH-only masters, with each master pick's nominating
    lists and the arm's research no-loss on it. No outcome is read here."""
    import master_shortlist
    import price_edge_cagey_shortlist as v28
    import profit_shortlist as ps
    import research_no_loss_compare as cmp
    import research_no_loss_live as nll
    import shortlist_window
    folder = Path(root) / 'performance' / 'snapshots' / sha[:16]
    path = folder / 'selection_summary.json'
    if not path.exists():
        return {'note': 'no selection summary'}
    summary = json.loads(path.read_text(encoding='utf-8'))
    if summary.get('selection_policy_version') != v28.POLICY or summary.get('value_rule') not in (
            *cmp.REPLAYED_RULES, ps.RULE_NO_LOSS):
        return {'note': 'not a v28 local-research run'}
    clock = pd.Timestamp(summary['generated_at_utc'])
    if clock < pd.Timestamp(PICKS_FROM, tz='UTC'):
        return {'note': 'before 16 Nov 2026'}
    freeze = nll.parameters()
    w = float(freeze[nll.LIVE]['w'])
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    rows = live_rows(predictions, clock, freeze)
    out = {'note': 'rebuilt', 'generated_at_utc': summary['generated_at_utc'], 'sha': sha, 'lists': {}, 'master': {},
           'built': {}, 'fresh': int(sum(v['fresh'] for v in rows.values())), 'rows': len(rows)}
    for arm in ARMS:
        preds, (selected, decisions, _) = replay_arm(folder, summary, arm, rows, params, candidate, w)
        ah = selected[selected.market.astype(str).str.startswith('Asian Handicap ')]
        out['lists'][arm] = sorted({cmp.offer_key(r) for r in cmp.clean(ah.to_dict('records'))})
        out['built'][arm] = cmp.clean(ah.to_dict('records'))
        no_loss = {cmp.offer_key(r): r.get('research_no_loss_probability')
                   for r in cmp.clean(decisions.to_dict('records'))}
        try:
            with shortlist_window.scope(summary['shortlist_lookahead_hours']), nll.c6_only():
                frame, _ = master_shortlist.previous_live(
                    decisions, summary['generated_at_utc'], preds, summary.get('cagey_model_version'),
                    master_shortlist.cagey_settings(summary), None, None, ah_only=True)
            chosen = frame[frame.new_master_decision.eq('SHORTLISTED')]
            out['master'][arm] = [{'key': cmp.offer_key(r), 'value': bool(r.get('in_value_shortlist')),
                                   'cagey': bool(r.get('in_cagey_tier')), 'research_no_loss': no_loss.get(
                                       cmp.offer_key(r))} for r in cmp.clean(chosen.to_dict('records'))]
        except Exception as exc:  # counted, never hidden
            out['master'][arm] = {'error': f'{type(exc).__name__}: {exc}'}
    return out


def picks(data: Mapping, args) -> int:
    from concurrent.futures import ProcessPoolExecutor
    import performance_tracking as pt
    import research_no_loss_compare as cmp
    result = json.loads((args.output / 'results.json').read_text(encoding='utf-8'))
    params = json.loads((args.output / 'frozen_parameters.json').read_text(encoding='utf-8'))
    candidate = result['best_for_picks']
    root = REPO / 'football_output_v2'
    archive = pt.snapshots(root)
    shas = [meta['git_commit_sha'] for meta, _, _ in archive]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(picks_one, [str(root)] * len(shas), shas, [params] * len(shas),
                                [candidate] * len(shas)))
    runs = [(meta, r) for (meta, _, _), r in zip(archive, results) if r.get('note') == 'rebuilt']
    notes = Counter(r.get('note') for r in results)
    counts = Counter()
    for _, r in runs:
        a, b = set(map(tuple, r['lists']['candidate'])), set(map(tuple, r['lists']['C6S2']))
        counts['value_picks_C6S2'] += len(b)
        counts['value_picks_candidate'] += len(a)
        counts['value_picks_added'] += len(a - b)
        counts['value_picks_removed'] += len(b - a)
        ma, mb = r['master'].get('candidate'), r['master'].get('C6S2')
        if not isinstance(ma, list) or not isinstance(mb, list):
            counts['master_not_rebuilt'] += 1
            continue
        sa, sb = {tuple(x['key']) for x in ma}, {tuple(x['key']) for x in mb}
        counts['master_runs'] += 1
        counts['master_picks_C6S2'] += len(sb)
        counts['master_picks_candidate'] += len(sa)
        counts['master_added'] += len(sa - sb)
        counts['master_removed'] += len(sb - sa)
        counts['master_runs_changed'] += bool(sa ^ sb)
        fill_a = {tuple(x['key']) for x in ma if x['value'] and not x['cagey']}
        fill_b = {tuple(x['key']) for x in mb if x['value'] and not x['cagey']}
        counts['research_filled_C6S2'] += len(fill_b)
        counts['research_filled_candidate'] += len(fill_a)
        counts['research_filled_gained'] += len(fill_a - fill_b)
        counts['research_filled_lost'] += len(fill_b - fill_a)
        for arm, m in (('C6S2', mb), ('candidate', ma)):
            for x in m:
                p = x['research_no_loss']
                counts[f'gate_{arm}_with_view'] += p is not None
                counts[f'gate_{arm}_pass'] += p is not None and p + 1e-9 >= RESEARCH_GATE
    built = {arm: [(meta, [], r['built'][arm]) for meta, r in runs] for arm in ARMS}
    clock = pd.Timestamp.now(tz='UTC')
    graded = cmp.graded_picks(root, archive, built, {}, clock)
    cut = pd.Timestamp(GRADED_BEFORE, tz='UTC')
    graded_out = {}
    for arm, frame in graded.items():
        if len(frame):
            frame = frame[pd.to_datetime(frame.kickoff_utc, utc=True) < cut].copy()
        graded_out[arm] = cmp.figures(frame) if len(frame) else {'picks': 0}
    out = {'candidate': candidate, 'runs': len(runs), 'notes': dict(notes), 'counts': dict(counts),
           'first_run': min((r['generated_at_utc'] for _, r in runs), default=None),
           'last_run': max((r['generated_at_utc'] for _, r in runs), default=None),
           'graded_kickoff_before': GRADED_BEFORE, 'graded_at_utc': clock.isoformat(), 'graded': graded_out,
           'prices': 'each run\'s recorded Pinnacle quotes; no figure here rests on a line priced from M'}
    (args.output / 'picks.json').write_text(json.dumps(out, indent=1, sort_keys=True, default=float) + '\n',
                                            encoding='utf-8', newline='\n')
    print(json.dumps({k: out[k] for k in ('candidate', 'runs', 'counts', 'graded')}, default=float, indent=1))
    return 0



# ---------------------------------------------------------------------------
# Report (results.md from results.json and picks.json)
# ---------------------------------------------------------------------------

GROUP_LABELS = {EIGHT: 'Eight leagues', CHAMPIONSHIP: 'Championship'}
COLUMN_LABELS = {'p_c6s2': 'C6S2 (baseline)', 'p_A1': 'A1', 'p_A2': 'A2', 'p_A3': 'A3', 'p_M': 'M (benchmark)'}


def _ordered(table: Mapping) -> list:
    return [(c, table[c]) for c in COLUMN_LABELS if c in table]


def _ll(gain_block: Mapping, key: str = 'interval') -> str:
    i = gain_block.get(key)
    if not i:
        return _n(gain_block['log_loss_gain'], 5, True)
    return f"{gain_block['log_loss_gain']:+.5f} ({i['low']:+.5f} to {i['high']:+.5f})"


def _tenths(cell: Mapping) -> str:
    if not cell['failing_tenths']:
        return 'none'
    return '; '.join(f"{t['band_lower']:.1f}-{t['band_lower'] + .1:.1f}: {_p(t['mean_forecast'])} vs "
                     f"{_p(t['observed'])} ({t['matches']} matches)" for t in cell['failing_tenths'])


def results_report(result: Mapping, picks_result: Optional[Mapping]) -> str:
    v = result['verdicts']
    cands = list(CANDIDATES)
    best = result['best_for_picks']
    lines = ['# Research model (C6S2) calibration fix: results', '',
             'Report only: nothing live reads this study and no production file changed. Written by '
             '`scripts/research_calibration_fix.py --stage report` from `results.json` (step 3, `--stage score`) and '
             '`picks.json` (step 5, `--stage picks`). Rule: `rule.md` (committed and pushed before any candidate '
             'was scored). Frozen candidate parameters: `frozen_parameters.json`.', '',
             '## Verdict', '']
    qualified = result['qualified']
    if qualified:
        lines += [f"Qualified: {', '.join(qualified)}.", '']
    else:
        vr = {g: result['tables'][g]['validation_and_retrospective']['all'] for g in GROUPS}
        q = {g: result['tables'][g]['quoted_main_line_only']['all'] for g in GROUPS}
        lines += [f"**No candidate qualifies.** {', '.join(cands)} all lower the no-loss log loss on validation and "
                  'the retrospective period (A1 and A2 with Bonferroni intervals clear of zero in both groups; A3 not in '
                  'the eight leagues), but none passes calibration in either group, so no holdout is opened and no '
                  'declaration is written (rule.md, "Holdout"). C6S2 stays as it is.', '',
                  f"- Eight leagues: the overall slope rises from {_n(vr[EIGHT]['p_c6s2']['slope'])} to "
                  f"{_n(vr[EIGHT][f'p_{best}']['slope'])} ({best}) and the 0.8-0.9 overconfidence goes, but AH 0 and "
                  'the big minus lines keep slopes near 0.4 and low tenths (0.3-0.7) stay 5-20 points below what '
                  'happens: one step per AH family cannot fit bands that disagree with each other.',
                  f"- Championship: the slope rises only from {_n(vr[CHAMPIONSHIP]['p_c6s2']['slope'])} to "
                  f"{_n(vr[CHAMPIONSHIP][f'p_{best}']['slope'])} ({best}); its 0.8-0.9 tenth is still about 9 points "
                  'overstated, and its retrospective slopes are far below validation\'s for C6S2 and every candidate, '
                  'while M stays near 1.',
                  f"- On the quoted main line alone (the line whose price is real), C6S2's slope is "
                  f"{_n(q[EIGHT]['p_c6s2']['slope'])} (eight leagues) and {_n(q[CHAMPIONSHIP]['p_c6s2']['slope'])} "
                  f"(Championship), and the best candidate reaches only {_n(q[EIGHT][f'p_{best}']['slope'])} and "
                  f"{_n(q[CHAMPIONSHIP][f'p_{best}']['slope'])}; M is {_n(q[EIGHT]['p_M']['slope'])} and "
                  f"{_n(q[CHAMPIONSHIP]['p_M']['slope'])}. Where the market makes a line close to even, the research "
                  'model\'s departures from even are mostly wrong. A calibration that may not read prices cannot see '
                  'that selection, and the research list picks exactly where research and price disagree, so the '
                  'shortfall between predicted and delivered no-loss on picks is not something these candidates '
                  'remove (an interpretation, not a tested rule).', '']
    lines += ['| Candidate | Group | Gain, val + retro (alpha 0.05/3 interval) | Validation | Retrospective | '
              'Interval clear | Each period > 0 | Calibration | Passes |', '|' + '---|' * 9]
    for c in cands:
        for g in GROUPS:
            x = v[c]['groups'][g]
            lines.append(f"| {c} | {GROUP_LABELS[g]} | {_ll(x['pooled'])} | "
                         f"{_n(x['periods']['validation']['log_loss_gain'], 5, True)} | "
                         f"{_n(x['periods']['retrospective']['log_loss_gain'], 5, True)} | "
                         f"{'yes' if x['interval_clear'] else 'no'} | {'yes' if x['each_period_positive'] else 'no'} | "
                         f"{'pass' if x['calibration']['passes'] else 'fail'} | {'yes' if x['passes'] else 'no'} |")
    lines += ['', 'Gain is C6S2 minus candidate no-loss log loss per event (positive: the candidate is better), '
              'week-resampled, 2,000 samples, seed 136.', '',
              f"The candidate with the largest pooled eight-league gain is **{best}**; it is the one replayed on the "
              'archived runs in step 5 (rule.md), whether or not it qualifies.', '']

    lines += ['## Why calibration fails', '',
              'Per line band, validation and retrospective pooled: the logistic slope (candidate against C6S2 on the '
              'same events; a slope passes inside 0.90-1.10 or when closer to 1 than C6S2\'s) and the tenths of '
              'probability with 30+ distinct matches that are more than 5 points off (forecast vs observed). Bands '
              'with fewer than 30 fixtures are shown but not judged.', '']
    for g in GROUPS:
        lines += [f'### {GROUP_LABELS[g]}', '', '| Band | Judged | C6S2 slope | ' + ' | '.join(
            f'{c} slope' for c in cands) + ' | C6S2 failing tenths | ' + f'{best} failing tenths |',
                  '|' + '---|' * (4 + len(cands) + 1)]
        for band in ('all',) + BANDS:
            cell = {c: v[c]['groups'][g]['calibration']['cells'].get(band) for c in cands}
            if cell[cands[0]] is None:
                continue
            base_cell = result['tables'][g]['validation_and_retrospective'][band]['p_c6s2']
            lines.append(f"| {band} | {'yes' if cell[cands[0]]['judged'] else 'no'} | "
                         f"{_n(cell[cands[0]]['base_slope'])} | "
                         + ' | '.join(f"{_n(cell[c]['slope'])}{'' if cell[c]['slope_ok'] else ' (fails)'}"
                                      for c in cands)
                         + f" | {_tenths(base_cell)} | {_tenths(cell[best])} |")
        lines.append('')
    lines += ['The tenth rule is judged within line bands; over every event (row "all") only the slope is judged.', '']

    lines += ['## Figures by period', '',
              'Every in-window event (odds in (1.20, 2.00]), all line bands. M is the margin-free market benchmark '
              '(never a target or input).', '']
    for g in GROUPS:
        lines += [f'### {GROUP_LABELS[g]}', '', '| Period | Model | Events | Fixtures | Log loss | Brier | Slope | '
                  'Intercept | Forecast | Observed | Failing tenths |', '|' + '---|' * 11]
        for period in ('development', 'validation', 'retrospective', 'validation_and_retrospective'):
            for col, m in _ordered(result['tables'][g][period]['all']):
                lines.append(f"| {period.replace('_', ' ')} | {COLUMN_LABELS[col]} | {m['events']:,} | "
                             f"{m['fixtures']:,} | {_n(m['log_loss'], 5)} | {_n(m['brier'], 5)} | {_n(m['slope'])} | "
                             f"{_n(m['intercept'], 3, True)} | {_p(m['mean_forecast'])} | {_p(m['observed'])} | "
                             f"{len(m['failing_tenths'])} |")
        lines.append('')

    lines += ['## Line bands, validation and retrospective pooled', '']
    for g in GROUPS:
        lines += [f'### {GROUP_LABELS[g]}', '', '| Band | Model | Events | Fixtures | Log loss | Slope | Forecast | '
                  'Observed |', '|' + '---|' * 8]
        for band in BANDS:
            for col, m in _ordered(result['tables'][g]['validation_and_retrospective'].get(band, {})):
                lines.append(f"| {band} | {COLUMN_LABELS[col]} | {m['events']:,} | {m['fixtures']:,} | "
                             f"{_n(m['log_loss'], 5)} | {_n(m['slope'])} | {_p(m['mean_forecast'])} | "
                             f"{_p(m['observed'])} |")
        lines.append('')

    lines += ['## Leagues, validation and retrospective pooled', '',
              'Per-league gains use a plain 95% week-resampled interval (no Bonferroni); nothing is judged per '
              'league. Eredivisie, Primeira Liga and Süper Lig enter only from 11 Oct 2026 (their 16 Jan - 10 Oct 2026 '
              'holdout is never built).', '',
              '| League | Events | C6S2 slope | ' + ' | '.join(f'{c} slope' for c in cands) + ' | '
              + ' | '.join(f'{c} gain (95%)' for c in cands) + ' |', '|' + '---|' * (3 + 2 * len(cands))]
    for league in sorted(result['leagues']):
        x = result['leagues'][league]
        lines.append(f"| {league} | {x['p_c6s2']['events']:,} | {_n(x['p_c6s2']['slope'])} | "
                     + ' | '.join(_n(x[f'p_{c}']['slope']) for c in cands) + ' | '
                     + ' | '.join(_ll(x[f'p_{c}']['gain'], 'interval_95') for c in cands) + ' |')
    lines.append('')

    lines += ['## Quoted main lines only (price-dependence check)', '',
              'Which offers are events depends on prices, and '
              + ', '.join(f"{_p(share)} of {p} events" for p, share in result['priced_from_m_share'].items())
              + ' are AH lines priced from M at live Pinnacle margins, not quoted (PR #321 method (a)). **Every figure '
              'above rests mostly on model-priced lines for its event selection** (the outcome and the model '
              'probability never depend on a price). Below, the same comparison on the quoted main line only, '
              'validation and retrospective pooled, all bands:', '',
              '| Group | Model | Events | Fixtures | Log loss | Slope | Forecast | Observed | Failing tenths |',
              '|' + '---|' * 9]
    for g in GROUPS:
        for col, m in _ordered(result['tables'][g]['quoted_main_line_only']['all']):
            lines.append(f"| {GROUP_LABELS[g]} | {COLUMN_LABELS[col]} | {m['events']:,} | {m['fixtures']:,} | "
                         f"{_n(m['log_loss'], 5)} | {_n(m['slope'])} | {_p(m['mean_forecast'])} | "
                         f"{_p(m['observed'])} | {len(m['failing_tenths'])} |")
    lines.append('')

    params = result['parameters']
    lines += ['## Frozen parameters (development only)', '',
              'A1 and A2 steps: logit p\' = a + b logit p on C6S2\'s raw AH no-loss, per C6S2 group and AH family. '
              'C6S2\'s frozen step bounds b at 0.85 or above; the free fits land well below it.', '',
              '| Step | A1 a | A1 b | A2 a | A2 b | A3 a | A3 b | Events |', '|' + '---|' * 8]
    for key, a1 in params['A1']['steps'].items():
        a2, a3 = params['A2']['steps'][key], params['A3']['steps'][key]
        lines.append(f"| {key} | {_n(a1['a'])} | {_n(a1['b'])} | {_n(a2['a'])} | {_n(a2['b'])} | {_n(a3['a'])} | "
                     f"{_n(a3['b'])} | {a1['events']:,} |")
    sc = params['A2']['scales']
    lines += ['', f"A2's supremacy scale: pooled slope {_n(sc['pooled'])}; between-league variance beyond sampling "
              f"noise tau^2 = {_n(sc['tau2'], 4)}, so empirical Bayes shrinks every league fully to the pooled value "
              'and A2 is one supremacy scale for all nine leagues. Raw league slopes (standard error): '
              + ', '.join(f"{k} {_n(x['raw'])} ({_n(x['se'])})" for k, x in sorted(sc['leagues'].items())) + '.', '',
              'A3 league offsets (prior sd ' + _n(params['A3']['prior_sd'], 2) + '): '
              + ', '.join(f"{k} {_n(x['da'], 3, True)} / {_n(x['db'], 3, True)}"
                          for k, x in sorted(params['A3']['offsets'].items())) + ' (intercept / slope).', '']

    lines += ['## Holdout (step 4)', '',
              'Not opened: nothing qualified. No declaration was written; the locked holdout (Eredivisie, Primeira '
              'Liga, Süper Lig, 16 Jan - 10 Oct 2026), forward holdout 2 (from 2 Dec 2026) and the cagey refit holdout '
              '(from 10 Dec 2026) stay unread and their ledgers unchanged. A Championship holdout would have been '
              'prospective: the PR #320 gate scored every completed Championship match from 1 Aug 2022 to 9 Dec 2026 '
              '(2,362), so none is outside it. UCL and UEL were not scored (rule.md: only if a candidate qualifies '
              'domestically).', '']

    lines += picks_section(picks_result)
    return '\n'.join(lines) + '\n'


def picks_section(r: Optional[Mapping]) -> list:
    lines = ['## Effect on picks (step 5, report only)', '']
    if not r:
        return lines + ['Not run.', '']
    c = r['counts']
    cand = r['candidate']
    lines += [f"{cand} replayed beside C6S2 on {r['runs']} archived runs ({r['first_run'][:16].replace('T', ' ')} to "
              f"{r['last_run'][:16].replace('T', ' ')} UTC: every run since 16 Nov 2026), "
              'each from its frozen forecasts at its own clock (FotMob as collected before it), under today\'s rules: '
              'value rule `local-research-no-loss-120-200-v1` on Asian handicap lines and the AH-only master '
              '(`master_shortlist.previous_live(..., ah_only=True)`). Recorded C6S2 blocks are ignored in both arms '
              '(`research_no_loss_live.c6_only`), so the arms differ only in the research list\'s AH no-loss columns. '
              'The value list picks one offer per fixture and market group, so its Asian handicap picks are those '
              'of an AH-only list.', '',
              '| Count (all runs) | C6S2 | ' + cand + ' |', '|---|---|---|',
              f"| Research list AH picks | {c.get('value_picks_C6S2', 0):,} | {c.get('value_picks_candidate', 0):,} |",
              f"| Master picks | {c.get('master_picks_C6S2', 0):,} | {c.get('master_picks_candidate', 0):,} |",
              f"| Research-filled master slots (value list only, not the cagey tier) | "
              f"{c.get('research_filled_C6S2', 0):,} | {c.get('research_filled_candidate', 0):,} |",
              f"| Master picks passing research no-loss >= 70% (counterfactual) | "
              f"{c.get('gate_C6S2_pass', 0):,} of {c.get('gate_C6S2_with_view', 0):,} | "
              f"{c.get('gate_candidate_pass', 0):,} of {c.get('gate_candidate_with_view', 0):,} |", '',
              f"Research list: {c.get('value_picks_added', 0):,} picks added and {c.get('value_picks_removed', 0):,} "
              f"removed under {cand} (the same total: the arm changes which offer is picked, "
              f"not how many). Master: {c.get('master_added', 0):,} picks added and "
              f"{c.get('master_removed', 0):,} removed, in {c.get('master_runs_changed', 0)} of "
              f"{c.get('master_runs', 0)} runs; research-filled slots gained {c.get('research_filled_gained', 0):,}, "
              f"lost {c.get('research_filled_lost', 0):,}."
              + (f" Masters not rebuilt: {c['master_not_rebuilt']}." if c.get('master_not_rebuilt') else ''), '',
              '**The live AH-only master has no research no-loss >= 70% check.** Its inclusion and fill read the market '
              'view only; research reaches it only through the value list\'s nominations. The 70% row applies the '
              'dormant strong master\'s `research_gate` to each arm\'s master picks as a counterfactual.', '',
              f"### Predicted against delivered no-loss (research list picks, kickoff before {r['graded_kickoff_before']})",
              '', 'Graded on verified results as the weekly review grades the value list (graded '
              + r['graded_at_utc'][:10] + '); forward holdout 2 (from 2 Dec 2026) is not read. Prices are the run\'s '
              'recorded Pinnacle quotes, so these figures do not rest on lines priced from M.', '',
              '| Arm | Picks | Fixtures | Weeks | Predicted no-loss | Delivered no-loss | Return per bet | Average odds |',
              '|' + '---|' * 8]
    for arm, f in r['graded'].items():
        arm = cand if arm == 'candidate' else arm
        if not f.get('picks'):
            lines.append(f"| {arm} | 0 | | | | | | |")
            continue
        lines.append(f"| {arm} | {f['picks']} | {f['fixtures']} | {f['weeks']} | {_p(f['predicted_no_loss_mean'])} | "
                     f"{_p(f['no_loss_rate'])} | {_n(f['return_per_bet'], 3, True)} | {_n(f['average_odds'], 2)} |")
    lines += ['', 'Small samples: a few weeks of graded picks; no interval is claimed and nothing is judged on them.',
              '']
    return lines


def report(data: Mapping, args) -> int:
    result = json.loads((args.output / 'results.json').read_text(encoding='utf-8'))
    path = args.output / 'picks.json'
    picks_result = json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    (args.output / 'results.md').write_text(results_report(result, picks_result), encoding='utf-8', newline='\n')
    return 0


STAGES = {'baseline': baseline, 'diagnose': diagnose, 'score': score, 'picks': picks, 'report': report}


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--stage', choices=('build', 'baseline', 'diagnose', 'score', 'picks', 'report'), required=True)
    parser.add_argument('--cache', type=Path, required=True, help='pickle of the build stage')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args(argv)
    if args.stage == 'build':
        data = build(args.workers)
        if any(data['leakage'].values()):
            raise ValueError(f"the build failed a leakage check: {data['leakage']}")
        args.cache.parent.mkdir(parents=True, exist_ok=True)
        with open(args.cache, 'wb') as handle:
            pickle.dump(data, handle)
        print(json.dumps({'fixtures': len(data['fixtures']), 'checks': data['checks'], 'leakage': data['leakage']},
                         indent=1))
        return 0
    if args.stage == 'baseline':  # its own Championship build, to the gate's end
        return baseline({}, args)
    if args.stage in ('picks', 'report'):  # read the score stage's outputs, not the build
        return STAGES[args.stage]({}, args)
    with open(args.cache, 'rb') as handle:
        data = pickle.load(handle)
    return STAGES[args.stage](data, args)


if __name__ == '__main__':
    raise SystemExit(main())
