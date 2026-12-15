"""Does A2 add information beyond the cagey / market view? (Paul, 15 Dec 2026.) Evaluation only: nothing live reads it.

Rule fixed before any figure: evaluation/a2_beyond_market/rule.md. Nine domestic leagues, development and validation
only: the no-loss outcome of every AH event at odds in (1.20, 2.00] on logit(cagey no-loss) + logit(A2 no-loss), and
with Pinnacle's margin-free no-loss in place of the cagey tier's; fitted on development, scored on validation; the same
on the picks today's Asian-handicap-only master would make.

    python scripts/a2_beyond_market.py --cache BUILD.pkl [--workers N]

BUILD.pkl is scripts/research_calibration_fix.py --stage build (PR #325; the holdouts are never built). Its
retrospective rows are dropped on reading. Writes evaluation/a2_beyond_market/results.json and report.md.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
from pathlib import Path
from typing import Mapping, Optional, Sequence
from unittest import mock

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import release_gate as rg  # noqa: E402
import research_calibration_fix as rcf  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402

OUT = REPO / 'evaluation' / 'a2_beyond_market'
RULE = 'evaluation/a2_beyond_market/rule.md'
PHASES = ('development', 'validation')
VALIDATION_END = pd.Timestamp('2026-01-16')
VIEWS = {'cagey': 'p_cagey', 'pinnacle': 'p_M'}
LABELS = {'cagey': 'Cagey tier', 'pinnacle': 'Pinnacle margin-free', 'a2': 'A2',
          'cagey_recalibrated': 'Cagey recalibrated', 'pinnacle_recalibrated': 'Pinnacle recalibrated',
          'cagey_blend': 'Cagey + A2 blend', 'pinnacle_blend': 'Pinnacle + A2 blend'}
SAMPLES, SEED = 2000, 136
POWER = rg.Z95 + rg.Z80
GAP = 0.05
TARGET = 15


# ---------------------------------------------------------------------------
# Inputs: development and validation only
# ---------------------------------------------------------------------------

def locked(data: Mapping) -> dict:
    """The build with only development and validation fixtures (refused if a leakage counter is not zero)."""
    if any(data['leakage'].values()):
        raise ValueError(f"the build failed a leakage check: {data['leakage']}")
    fixtures = [f for f in data['fixtures'] if f['phase'] in PHASES]
    if any(pd.Timestamp(f['date']) >= VALIDATION_END for f in fixtures):
        raise ValueError('a match after validation reached the study')
    keys = {f['fixture_key'] for f in fixtures}
    return {**data, 'fixtures': fixtures, 'inputs': {k: v for k, v in data['inputs'].items() if k in keys}}


def a2_distributions(data: Mapping, fixtures: pd.DataFrame, workers=None) -> np.ndarray:
    """A2's goal-margin distribution per fixture: C6S2's rates, supremacy scaled by the released file's k."""
    import research_no_loss_live as nll
    scales = nll.a2_parameters()['scales']['leagues']
    league = dict(zip(fixtures.fixture_key, fixtures.league))
    inputs = {k: {**data['inputs'][k], 'k': float(scales[league[k]]['k'])} for k in fixtures.fixture_key}
    return rcf.research_distributions({'inputs': inputs}, fixtures, rcf.Scaled(), workers)


def pinnacle(events: pd.DataFrame, data: Mapping) -> np.ndarray:
    """Margin-free no-loss: the quoted pair on a half-goal main line, the market grid on every other line."""
    quotes = {f['fixture_key']: f.get('ah') for f in data['fixtures']}
    out = events.p_grid_M.to_numpy(float).copy()
    for i, (key, kind, line, sign) in enumerate(zip(events.fixture_key, events.price_kind, events.line,
                                                    events.side_sign)):
        if kind != 'quoted main line' or abs(abs(line * 2) % 2 - 1) > 1e-9:
            continue
        _, ph, pa = (float(x) for x in quotes[key])
        home = (1 / ph) / (1 / ph + 1 / pa)
        out[i] = home if sign > 0 else 1 - home
    return out


def prepare(data: Mapping, workers=None) -> tuple:
    import research_no_loss_live as nll
    fixtures = rcf.fixture_frame(data)
    events = rcf.event_frame(data, fixtures)
    a2 = a2_distributions(data, fixtures, workers)
    events['p_A2_raw'] = rcf.event_probabilities(a2, events)
    events['p_A2'] = rcf.apply_steps(events, 'p_A2_raw', nll.a2_parameters()['steps'])
    events['p_cagey'] = rcf.event_probabilities(rcf.fixture_distributions(data, fixtures, 'cagey'), events)
    events['p_grid_M'] = rcf.event_probabilities(rcf.fixture_distributions(data, fixtures, 'M'), events)
    events['p_M'] = pinnacle(events, data)
    events['margin'] = fixtures.margin.to_numpy()[events.fixture.to_numpy()]
    return fixtures, events, a2


# ---------------------------------------------------------------------------
# The blend: weighted logistic fits, whole weeks resampled
# ---------------------------------------------------------------------------

def design(part: pd.DataFrame, columns: Sequence[str], families: bool = False) -> np.ndarray:
    """Intercept and logit of each column; with `families`, an intercept and a slope on the first column per line
    family (plus lines; 0 and minus lines), the remaining columns shared."""
    x = [rg.logit(part[c]) for c in columns]
    if not families:
        return np.column_stack([np.ones(len(part)), *x])
    plus = part.family.eq('ah_plus').to_numpy(float)
    return np.column_stack([plus, 1 - plus, plus * x[0], (1 - plus) * x[0], *x[1:]])


def fit(x: np.ndarray, y: np.ndarray, w: Optional[np.ndarray] = None, start: Optional[np.ndarray] = None) -> np.ndarray:
    """Weighted logistic maximum likelihood, Newton's method."""
    beta = np.zeros(x.shape[1]) if start is None else np.array(start, float)
    w = np.ones(len(y)) if w is None else w
    for _ in range(60):
        q = 1 / (1 + np.exp(-(x @ beta)))
        step = np.linalg.solve((x * (w * q * (1 - q))[:, None]).T @ x, x.T @ (w * (y - q)))
        beta = beta + step
        if np.abs(step).max() < 1e-9:
            return beta
    raise ValueError('logistic fit did not converge')


def predict(x: np.ndarray, beta) -> np.ndarray:
    return 1 / (1 + np.exp(-(x @ np.asarray(beta, float))))


def week_codes(part: pd.DataFrame) -> tuple:
    codes, names = pd.factorize(part.week, sort=True)
    return codes, len(names)


def week_draws(n_weeks: int, samples: int = SAMPLES) -> np.ndarray:
    """(samples, weeks): how often each whole week is drawn."""
    draws = np.random.default_rng(SEED).integers(0, n_weeks, size=(samples, n_weeks))
    return np.stack([np.bincount(d, minlength=n_weeks) for d in draws])


def interval(value: float, samples: np.ndarray) -> dict:
    se = float(np.std(samples, ddof=1))
    low, high = np.quantile(samples, [.025, .975])
    return {'value': float(value), 'low': float(low), 'high': float(high), 'se': se, 'detectable_80': POWER * se,
            'clear_above_zero': bool(low > 0)}


def weights(part: pd.DataFrame, base: str, families: bool = False, samples: int = SAMPLES) -> dict:
    """The blend fitted on `part`: coefficients, A2's weight and the market view's with their week intervals."""
    x, y = design(part, (base, 'p_A2'), families), part.y.to_numpy(float)
    beta = fit(x, y)
    codes, n = week_codes(part)
    boot = np.array([fit(x, y, c[codes].astype(float), beta) for c in week_draws(n, samples)])
    out = {'events': int(len(part)), 'matches': int(part.fixture_key.nunique()), 'weeks': n,
           'coefficients': [float(b) for b in beta], 'a2': interval(beta[-1], boot[:, -1])}
    if not families:
        out['market'] = interval(beta[1], boot[:, 1])
    return out


def gain(part: pd.DataFrame, base, candidate) -> dict:
    """Base minus candidate no-loss log loss per event, whole weeks resampled, with the power."""
    y = part.y.to_numpy(float)
    diff = np.asarray(nlc.log_loss(base, y) - nlc.log_loss(candidate, y), float)
    codes, n = week_codes(part)
    sums, counts = np.bincount(codes, diff, n), np.bincount(codes, minlength=n)
    c = week_draws(n)
    return interval(diff.mean(), (c @ sums) / (c @ counts))


def calibration(part: pd.DataFrame, p) -> dict:
    """Slope (match-clustered interval), level and the release gate's clear bands."""
    match, names = pd.factorize(part.fixture_key)
    one = part.drop_duplicates('fixture_key')
    weeks, n_weeks = week_codes(one)
    margins = one.margin.to_numpy(int)[None]
    p, y = np.asarray(p, float), part.y.to_numpy(float)
    e = rg.EventSet(match, part.side_sign.to_numpy(), part.line.to_numpy(float), part.price.to_numpy(float), p,
                    len(names), weeks, n_weeks)
    if not (e.outcome(margins)[0][0] == y).all():
        raise ValueError('the gate settles an event differently')
    r = e.rules(margins)
    slope, se = float(r['slope'][0]), float(r['slope_se'][0])
    return {'slope': slope, 'slope_low': slope - rg.Z95 * se, 'slope_high': slope + rg.Z95 * se,
            'mean_forecast': float(p.mean()), 'observed': float(y.mean()), 'level_gap': float(p.mean() - y.mean()),
            'log_loss': float(np.mean(nlc.log_loss(p, y))), 'clear_bands': int(r['band_detail']['clear'].sum()),
            'bands_checked': int(r['bands_checked'])}


def study(dev: pd.DataFrame, val: pd.DataFrame, also: Optional[Mapping] = None) -> dict:
    """Steps 1-3 of the rule for each market view. `also`: blends fitted elsewhere ({view: coefficients}) scored on
    the same validation rows (the all-events blend on master picks)."""
    out = {'counts': {n: {'events': int(len(p)), 'matches': int(p.fixture_key.nunique()),
                          'weeks': int(p.week.nunique()), 'observed': float(p.y.mean()),
                          'logit_correlation_cagey_a2': float(np.corrcoef(rg.logit(p.p_cagey), rg.logit(p.p_A2))[0, 1])}
                      for n, p in (('development', dev), ('validation', val))}, 'views': {}}
    out['calibration'] = {'a2': calibration(val, val.p_A2)}
    for view, col in VIEWS.items():
        fitted, own = weights(dev, col), weights(val, col)
        alone = fit(design(dev, (col,)), dev.y.to_numpy(float))
        blend = predict(design(val, (col, 'p_A2')), fitted['coefficients'])
        recal = predict(design(val, (col,)), alone)
        raw = val[col].to_numpy(float)
        out['views'][view] = {
            'development': fitted, 'validation': own, 'recalibration': [float(x) for x in alone],
            'gain_over_raw': gain(val, raw, blend), 'gain_over_recalibrated': gain(val, recal, blend),
            'recalibrated_over_raw': gain(val, raw, recal)}
        out['calibration'].update({view: calibration(val, raw), f'{view}_recalibrated': calibration(val, recal),
                                   f'{view}_blend': calibration(val, blend)})
        if also:
            other = predict(design(val, (col, 'p_A2')), also[view])
            out['views'][view]['all_events_blend_over_raw'] = gain(val, raw, other)
    return out


# ---------------------------------------------------------------------------
# The picks today's master would make
# ---------------------------------------------------------------------------

def a2_groups() -> dict:
    """The released A2 step in the calibration's {group: {family: {a, b}}} format."""
    import research_no_loss_live as nll
    out: dict = {}
    for key, v in nll.a2_parameters()['steps'].items():
        group, family = key.split('|')
        out.setdefault(group, {})[family] = {'a': v['a'], 'b': v['b']}
    return out


def _master_chunk(args):
    import master_reliability as mrel
    fixtures, margins, fresh, rule, groups = args
    original, rcfg = mrel.mrbl.ladder_offers, mr.load_config()
    support = [int(x) for x in rcf.SUPPORT]
    rows = []
    with mock.patch.object(mrel.mrbl, 'ladder_offers',
                           lambda f, r: [o for o in original(f, r) if o['market'].startswith('Asian Handicap ')]):
        for f in fixtures:
            a2 = (support, margins[f['fixture_key']])
            rows += mrel.fixture_rows({**f, 'C6': a2}, {'fresh': fresh[f['fixture_key']], 'margins': a2}, rcfg, rule,
                                      groups, k=1)
    return rows


def select_day(rows: list, floor: float, fill: float) -> list:
    """Today's master on one kickoff day's nominated offers: the research-fill floor, then the fill rule."""
    for r in rows:
        r.update(in_value_shortlist=r['value_place'] is not None, in_cagey_tier=r['cagey_place'] is not None)
    mr.research_fill(rows, floor)
    mr.select(rows, TARGET, fill_min_no_loss=fill)
    return [r for r in rows if r.get('new_master_decision') == 'SHORTLISTED']


def master_picks(data: Mapping, fixtures: pd.DataFrame, a2: np.ndarray, events: pd.DataFrame, workers=None) -> tuple:
    """The events the master picks on each kickoff day, and how many are research fills."""
    from concurrent.futures import ProcessPoolExecutor
    import master_reliability as mrel
    by_key = {f['fixture_key']: f for f in data['fixtures']}
    keys = list(fixtures.fixture_key)
    margins = {k: list(a2[i]) for i, k in enumerate(keys)}
    fresh = dict(zip(keys, (bool(x) for x in fixtures.fresh)))
    rule, groups = rcf.ladder_rule(), a2_groups()
    chunks = [keys[i::48] for i in range(48)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_master_chunk, [([by_key[k] for k in c], {k: margins[k] for k in c},
                                               {k: fresh[k] for k in c}, rule, groups) for c in chunks]))
    frame = pd.DataFrame([r for p in parts for r in p]).sort_values(['kickoff_utc', 'fixture_key', 'market'])
    config = json.loads((REPO / 'master_shortlist_config.json').read_text(encoding='utf-8'))
    floor = float(config['research_fill']['min_market_no_loss'])
    fill = float(mr.load_config()['fill']['step_2_min_no_loss'])
    out = []
    for _, part in frame.groupby(['phase', 'day'], sort=True):
        out += [{'fixture_key': r['fixture_key'], 'side_sign': 1 if r['handicap_side'] == 'home' else -1,
                 'line': float(r['handicap_line']), 'tier': r['new_master_tier'], 'research_fill': mr.research_only(r),
                 'ranking': float(r['ranking_no_loss_probability']), 'list_no_loss': float(r['value_no_loss'])}
                for r in select_day(mrel.records(part), floor, fill)]
    picks = events.merge(pd.DataFrame(out), on=['fixture_key', 'side_sign', 'line'], how='inner')
    if len(picks) != len(out):
        raise ValueError(f'{len(out)} master picks, {len(picks)} matched an event')
    if np.abs(picks.ranking - picks.p_cagey).max() > 1e-6 or np.abs(picks.list_no_loss - picks.p_A2).max() > 1e-6:
        raise ValueError('the master was ranked by other probabilities than the study scores')
    counts = {p: {'picks': int(len(g)), 'days': int(g.date.nunique()), 'research_fills': int(g.research_fill.sum()),
                  'tiers': {str(k): int(v) for k, v in g.tier.value_counts().items()}}
              for p, g in picks.groupby('phase')}
    return picks, counts


# ---------------------------------------------------------------------------
# Reported, never deciding
# ---------------------------------------------------------------------------

def disagreement(part: pd.DataFrame) -> dict:
    d = part.p_A2 - part.p_cagey
    out = {}
    for name, mask in (('a2_higher', d >= GAP), ('a2_lower', d <= -GAP), ('within', d.abs() < GAP)):
        g = part.loc[mask]
        out[name] = {'events': 0} if g.empty else {
            'events': int(len(g)), 'matches': int(g.fixture_key.nunique()), 'cagey': float(g.p_cagey.mean()),
            'a2': float(g.p_A2.mean()), 'observed': float(g.y.mean()), 'observed_interval': rcf.boot_weeks(g.week, g.y)}
    return out


def subsets(events: pd.DataFrame) -> dict:
    cuts = {'Eight leagues': events.group.eq(rcf.EIGHT), 'Championship': events.group.eq(rcf.CHAMPIONSHIP),
            'A2 with fresh xG': events.fresh.astype(bool), 'A2 fallback (no fresh xG)': ~events.fresh.astype(bool),
            'Quoted main line only': events.price_kind.eq('quoted main line')}
    out = {}
    for name, mask in cuts.items():
        parts = {p: events.loc[mask & events.phase.eq(p)] for p in PHASES}
        out[name] = {p: {v: weights(g, c) for v, c in VIEWS.items()} for p, g in parts.items() if g.week.nunique() > 8}
    out['Own level and slope per line family'] = {
        p: {v: weights(events.loc[events.phase.eq(p)], c, families=True) for v, c in VIEWS.items()} for p in PHASES}
    return out


def decision(result: Mapping) -> dict:
    v = result['events']['views']['cagey']
    both = {p: bool(v[p]['a2']['clear_above_zero']) for p in PHASES}
    return {**both, 'a2_adds': all(both.values())}


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _w(x, d=3):
    return f"{x['value']:+.{d}f} ({x['low']:+.{d}f} to {x['high']:+.{d}f})"


def weight_rows(name: str, s: Mapping) -> list:
    out = []
    for view in VIEWS:
        for p in PHASES:
            r = s['views'][view][p]
            out.append(f"| {name} | {LABELS[view]} | {p} | {r['events']:,} ({r['matches']:,}) | {_w(r['market'], 2)} | "
                       f"**{_w(r['a2'], 2)}** | {'yes' if r['a2']['clear_above_zero'] else 'no'} | "
                       f"{r['a2']['detectable_80']:.2f} |")
    return out


def gain_rows(name: str, s: Mapping) -> list:
    out = []
    for view in VIEWS:
        r = s['views'][view]
        lines = [('blend over the view as it stands', 'gain_over_raw'),
                 ('of which recalibration alone', 'recalibrated_over_raw'),
                 ('of which research (blend over the recalibrated view)', 'gain_over_recalibrated'),
                 ('all-events blend over the view as it stands', 'all_events_blend_over_raw')]
        out += [f"| {name} | {LABELS[view]} | {label} | {_w(r[k], 5)} | {r[k]['detectable_80']:.5f} |"
                for label, k in lines if k in r]
    return out


def calibration_rows(name: str, s: Mapping) -> list:
    order = ('cagey', 'pinnacle', 'a2', 'cagey_recalibrated', 'cagey_blend', 'pinnacle_recalibrated', 'pinnacle_blend')
    out = []
    for k in order:
        c = s['calibration'][k]
        out.append(f"| {name} | {LABELS[k]} | {c['log_loss']:.5f} | {c['slope']:.2f} ({c['slope_low']:.2f} to "
                   f"{c['slope_high']:.2f}) | {100 * c['mean_forecast']:.1f}% / {100 * c['observed']:.1f}% "
                   f"({100 * c['level_gap']:+.1f}) | {c['clear_bands']} of {c['bands_checked']} |")
    return out


def report(r: Mapping) -> str:
    e, m = r['events'], r['master_picks']
    c, mc = e['views']['cagey'], m['views']['cagey']
    gaps = [r['disagreement'][p][k] for p in PHASES for k in ('a2_higher', 'a2_lower')]
    to_cagey = max(abs(g['observed'] - g['cagey']) for g in gaps)
    to_a2 = min(abs(g['observed'] - g['a2']) for g in gaps)
    L = ['# Does A2 add information beyond the cagey / market view?', '',
         f"Evaluation only; nothing live reads it. Rule `{RULE}`, committed before any figure. Generated by "
         f"`scripts/a2_beyond_market.py` from PR #325's locked build ({r['build_commit'][:9]}). Nine domestic leagues, "
         'development (1 Aug 2022 - 30 Jun 2025) and validation (1 Jul 2025 - 15 Jan 2026); no holdout match built or '
         'read.', '', '## Result', '',
         ('**A2\'s weight beside the cagey tier is clearly above zero on both periods.**' if r['decision']['a2_adds'] else
          '**Research adds nothing measurable beyond the market.** A2\'s weight beside the cagey tier is not clearly '
          'above zero on both periods, so no blend is proposed and no archived run was rebuilt (rule, "Decision").'), '',
         f"- A2's weight beside the cagey tier: development {_w(c['development']['a2'], 2)}, validation "
         f"{_w(c['validation']['a2'], 2)}. The cagey tier's own weight: {_w(c['development']['market'], 2)} and "
         f"{_w(c['validation']['market'], 2)}.",
         f"- Validation log-loss gain of the blend over the cagey tier: {_w(c['gain_over_raw'], 5)} per event; the part "
         f"that is research: {_w(c['gain_over_recalibrated'], 5)}. Smallest gain detectable at 80% power: "
         f"{c['gain_over_raw']['detectable_80']:.5f}.",
         f"- Where the two differ by 5 points or more, the results land on the cagey tier: the observed no-loss rate is "
         f"within {100 * to_cagey:.1f} points of its forecast and at least {100 * to_a2:.1f} points from A2's, in both "
         'directions and both periods (section 5).',
         f"- On master picks, A2's weight: development {_w(mc['development']['a2'], 2)}, validation "
         f"{_w(mc['validation']['a2'], 2)}. Positive in both but clear in neither: there are too few picks to see a weight "
         f"below {mc['development']['a2']['detectable_80']:.2f}. The research part of the blend's gain on validation picks "
         f"is {_w(mc['gain_over_recalibrated'], 5)}.", '',
         '## 1. A2\'s weight', '',
         'logit P(no loss) = a + b logit(market view) + c logit(A2). 95% intervals resample whole kickoff weeks, weights '
         'refitted each time. "Detectable" is the smallest A2 weight found with 80% power.', '',
         '| Rows | Market view | Fitted on | Rows (matches) | Market weight b | A2 weight c | Clear above zero | '
         'Detectable |', '|---|---|---|---:|---|---|---|---:|',
         *weight_rows('All events', e), *weight_rows('Master picks', m), '',
         '## 2. Log-loss gain on validation', '',
         'No-loss log loss per row, blend fitted on development. Positive: better.', '',
         '| Rows | Market view | Comparison | Gain (95%) | Detectable at 80% |', '|---|---|---|---|---:|',
         *gain_rows('All events', e), *gain_rows('Master picks', m), '',
         '## 3. Calibration on validation', '',
         'Slope 1 is perfect (match-clustered interval). Bands are the release gate\'s: line band by tenth, 30+ matches, '
         'clear when more than 5 points off and Bonferroni-clear.', '',
         '| Rows | Model | Log loss | Slope (95%) | Forecast / observed (points) | Clear bands |',
         '|---|---|---:|---|---|---:|', *calibration_rows('All events', e), *calibration_rows('Master picks', m), '',
         '## 4. The master picks', '',
         '| Period | Picks | Kickoff days | Research fills | Tiers | Correlation of logit(cagey) and logit(A2) |',
         '|---|---:|---:|---:|---|---|']
    for p in PHASES:
        q = r['master_counts'][p]
        L.append(f"| {p} | {q['picks']:,} | {q['days']:,} | {q['research_fills']:,} | "
                 f"{', '.join(f'{k} {v:,}' for k, v in q['tiers'].items())} | "
                 f"{m['counts'][p]['logit_correlation_cagey_a2']:.2f} (all events "
                 f"{e['counts'][p]['logit_correlation_cagey_a2']:.2f}) |")
    L += ['', '## 5. Reported, never deciding', '', '### A2\'s weight in subsets', '',
          '| Subset | Beside | Development | Validation |', '|---|---|---|---|']
    for name, s in r['subsets'].items():
        for view in VIEWS:
            cells = ' | '.join(_w(s[p][view]['a2'], 2) if p in s else '-' for p in PHASES)
            L.append(f'| {name} | {LABELS[view]} | {cells} |')
    L += ['', '### Who was right where A2 and the cagey tier differ by 5 points or more', '',
          '| Period | A2 is | Events (matches) | Cagey forecast | A2 forecast | Observed no-loss (95%) |',
          '|---|---|---:|---:|---:|---|']
    names = {'a2_higher': '5+ points higher', 'a2_lower': '5+ points lower', 'within': 'within 5 points'}
    for p in PHASES:
        for k in names:
            g = r['disagreement'][p][k]
            if g['events']:
                i = g['observed_interval']
                L.append(f"| {p} | {names[k]} | {g['events']:,} ({g['matches']:,}) | {100 * g['cagey']:.1f}% | "
                         f"{100 * g['a2']:.1f}% | {100 * g['observed']:.1f}% ({100 * i['low']:.1f} to "
                         f"{100 * i['high']:.1f}) |")
    L += ['', '## Limits', '',
          f"- {100 * r['priced_from_market_share']:.0f}% of events are lines priced from the market grid (the files quote "
          'one AH line per match). Prices decide only which lines are events and which the master picks, never a '
          'probability or an outcome. "Quoted main line only" above is free of them.',
          '- Development is in sample for A2 (its scale, no-loss step and xG coefficients) and for the cagey correction '
          '(eight leagues). Validation is out of sample for both, but earlier studies have already read it.',
          '- The master is rebuilt per kickoff day; live runs cover 48 hours, so the picks approximate the live list.', '']
    return '\n'.join(L)


def clean_json(x):
    if isinstance(x, dict):
        return {str(k): clean_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean_json(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (float, np.floating)):
        return round(float(x), 7) if math.isfinite(float(x)) else None
    return int(x) if isinstance(x, np.integer) else x


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path, help='the build; without it the report is rewritten from results.json')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args(argv)
    if args.cache is None:
        result = json.loads((args.output / 'results.json').read_text(encoding='utf-8'))
        (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
        return 0
    data = locked(pickle.loads(args.cache.read_bytes()))
    fixtures, events, a2 = prepare(data, args.workers)
    window = events.loc[events.in_window].reset_index(drop=True)
    picks, counts = master_picks(data, fixtures, a2, window, args.workers)
    (dev, val), (dev_picks, val_picks) = ([f.loc[f.phase.eq(p)].reset_index(drop=True) for p in PHASES]
                                          for f in (window, picks))
    result = {'rule': RULE, 'source_commit': eh.git_commit(), 'build_commit': data['source_commit'],
              'leakage': data['leakage'], 'bootstrap': {'samples': SAMPLES, 'seed': SEED, 'unit': 'whole kickoff weeks'},
              'priced_from_market_share': float(window.price_kind.eq('priced from M').mean()),
              'books': {p: f.market_book.value_counts().to_dict() for p, f in fixtures.groupby('phase')},
              'events': study(dev, val), 'master_counts': counts}
    result['master_picks'] = study(dev_picks, val_picks, {v: result['events']['views'][v]['development']['coefficients']
                                                          for v in VIEWS})
    result['subsets'] = subsets(window)
    result['disagreement'] = {p: disagreement(f) for p, f in zip(PHASES, (dev, val))}
    result['decision'] = decision(result)
    result = clean_json(result)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(result, indent=1, sort_keys=True) + '\n', encoding='utf-8',
                                              newline='\n')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
    print(json.dumps(result['decision']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
