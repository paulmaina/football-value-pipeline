"""What should research be allowed to fill in the master? (Paul, 14 Dec 2026; evaluation only, nothing live changes.)

The live AH-only master (master-new-fill-rule-v4) takes its picks from both lists' nominations and ranks them by the
market view only (master_reconciliation.select). A master pick nominated by the value (research) shortlist and not by
the cagey tier is a "research fill" here, whatever step placed it. PR #325 found the research model mostly wrong where
it disagrees with Pinnacle's quoted main line, and its graded picks predicted 72.9% no-loss and delivered 66.9%.

1. Recorded (--stage recorded): the graded live-master picks (the weekly review's master_shortlist_picks.csv, rule v4
   in every era) with kickoff before 2 Dec 2026, split by source (cagey tier: nominated by the cagey tier, alone or
   with the value list; research fill: value list only): no-loss hit rate, flat-stake return at the recorded Pinnacle
   price, predicted no-loss (research and cagey) against delivered, with week-resampled 95% intervals; the same for
   Asian handicap picks only.
2. Policies (--stage replay): every archived v28 run rebuilt under today's rules (value rule, cagey tier rule, quote
   timing rule and excluded markets from today's settings, the AH-only master; each run's own forecasts, research and
   cagey correction) with five fill policies: (a) research fills as now; (b) 0.75, (c) 0.80, (d) 0.85: a value-only
   nomination stays a master candidate only when the market no-loss for that same line, as the master reads it
   (ranking_no_loss_probability: the cagey tier's, or Pinnacle's margin-free where the cagey correction has no view),
   is at least the threshold; (e) no research fills. Picks per run and research-filled slots over
   every run; graded results for kickoffs before 2 Dec 2026 (forward holdout 2 and the cagey refit holdout unread).
3. Power: the smallest difference in no-loss hit rate detectable with 80% power at alpha 0.05 (two-sided), from the
   week-resampled standard error of each difference, and how many graded research fills a 5- and a 10-point difference
   would need. One threshold for every league; no league-specific rule.

    python scripts/research_fill_policy.py --stage recorded --output evaluation/research_fill_policy
    python scripts/research_fill_policy.py --stage replay --output evaluation/research_fill_policy --workers 8
    python scripts/research_fill_policy.py --stage report --output evaluation/research_fill_policy
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import warnings
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, Mapping, Optional

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

ROOT = REPO / 'football_output_v2'
GRADED_FILE = ROOT / 'performance' / 'price_edge_v27' / 'master_shortlist_picks.csv'
CUTOFF = '2026-12-02'  # forward holdout 2 starts here; nothing from it is read
NO_LOSS_STATUSES = ('WON', 'HALF_WON', 'REFUNDED')
DRAWS, SEED = 2000, 20261214
Z_ALPHA, Z_POWER = 1.959963984540054, 0.8416212335729143  # two-sided 0.05; 80% power
POLICIES = {'a': None, 'b': 0.75, 'c': 0.80, 'd': 0.85, 'e': 'none'}
POLICY_LABELS = {'a': '(a) research fills as now', 'b': '(b) cagey no-loss >= 0.75', 'c': '(c) cagey no-loss >= 0.80',
                 'd': '(d) cagey no-loss >= 0.85', 'e': '(e) no research fills'}
TODAY_RULES = ('value_rule', 'cagey_tier_rule', 'quote_timing_rule', 'excluded_markets')
CAGEY, RESEARCH = 'cagey tier', 'research fill'


# ---------------------------------------------------------------------------
# Shared measures
# ---------------------------------------------------------------------------

def truthy(v) -> bool:
    return str(v).strip().lower() in ('true', '1', 'yes')


def source(row: Mapping) -> Optional[str]:
    """cagey tier: nominated by the cagey tier (alone or with the value list); research fill: by the value list only."""
    if truthy(row.get('in_cagey_tier')):
        return CAGEY
    if truthy(row.get('in_value_shortlist')):
        return RESEARCH
    return None


def kickoff_week(value) -> str:
    t = pd.Timestamp(value)
    t = t.tz_convert('UTC') if t.tzinfo else t.tz_localize('UTC')
    return (t - pd.Timedelta(days=t.weekday())).strftime('%Y-%m-%d')


def prepared(frame: pd.DataFrame) -> pd.DataFrame:
    """Graded (settled) picks with kickoff before the cutoff: no_loss, profit, week, source, AH flag."""
    if not len(frame):
        return frame.assign(no_loss=[], profit=[], week=[], source=[], ah=[])
    profit = pd.to_numeric(frame['unit_profit'], errors='coerce')
    kick = pd.to_datetime(frame['kickoff_utc'], utc=True, errors='coerce')
    keep = profit.notna() & frame['result_status'].notna() & (kick < pd.Timestamp(CUTOFF, tz='UTC'))
    out = frame.loc[keep].copy()
    out['profit'] = profit.loc[keep]
    out['no_loss'] = out['result_status'].isin(NO_LOSS_STATUSES).astype(int)
    out['week'] = out['kickoff_utc'].map(kickoff_week)
    out['source'] = [source(r) for r in out.to_dict('records')]
    out['ah'] = out['market'].astype(str).str.startswith('Asian Handicap ')
    return out.reset_index(drop=True)


def week_draws(parts: Mapping[str, tuple], draws: int = DRAWS, seed: int = SEED):
    """Means of each part's column on the full sample and on `draws` week resamples (the same resampled weeks for every
    part): parts maps name -> (frame, column). Resampling whole kickoff weeks = multinomial week counts; a mean is
    then sum(count * week sum) / sum(count * week n)."""
    frames = {k: f.loc[f[c].notna()] if len(f) else f for k, (f, c) in parts.items()}
    weeks = sorted(set().union(*[set(f['week']) for f in frames.values() if len(f)]))
    index = {w: i for i, w in enumerate(weeks)}
    sums, counts, point = {}, {}, {}
    for k, (f0, c) in parts.items():
        f = frames[k]
        s_ = np.zeros(len(weeks))
        n_ = np.zeros(len(weeks))
        if len(f):
            g = f.groupby('week')[c].agg(['sum', 'count'])
            for w, row in g.iterrows():
                s_[index[w]], n_[index[w]] = row['sum'], row['count']
        sums[k], counts[k] = s_, n_
        point[k] = float(s_.sum() / n_.sum()) if n_.sum() else None
    if len(weeks) < 2:
        return point, None, len(weeks)
    rng = np.random.default_rng(seed)
    w = rng.multinomial(len(weeks), np.full(len(weeks), 1 / len(weeks)), size=draws).astype(float)
    sampled = {}
    for k in parts:
        n = w @ counts[k]
        with np.errstate(invalid='ignore', divide='ignore'):
            sampled[k] = np.where(n > 0, (w @ sums[k]) / np.where(n > 0, n, 1), np.nan)
    return point, sampled, len(weeks)


def _summary(point, values, weeks) -> dict:
    if point is None:
        return {'estimate': None, 'low': None, 'high': None, 'se': None, 'weeks': weeks}
    if values is None:
        return {'estimate': point, 'low': None, 'high': None, 'se': None, 'weeks': weeks}
    values = values[np.isfinite(values)]
    if len(values) < 2:
        return {'estimate': point, 'low': None, 'high': None, 'se': None, 'weeks': weeks}
    low, high = np.percentile(values, [2.5, 97.5])
    return {'estimate': point, 'low': float(low), 'high': float(high), 'se': float(np.std(values, ddof=1)),
            'weeks': weeks}


def mean_interval(frame: pd.DataFrame, column: str) -> dict:
    point, sampled, weeks = week_draws({'x': (frame, column)})
    return _summary(point['x'], None if sampled is None else sampled['x'], weeks)


def figures(frame: pd.DataFrame) -> dict:
    """Hit rate, return and predicted no-loss (research and cagey views) with 95% week-resampled intervals."""
    if not len(frame):
        return {'picks': 0}
    f = frame.assign(p_research=pd.to_numeric(frame.get('research_no_loss_probability'), errors='coerce'),
                     p_cagey=pd.to_numeric(frame.get('cagey_no_loss_probability'), errors='coerce'))
    out = {'picks': int(len(f)), 'fixtures': int(f['fixture_key'].nunique()) if 'fixture_key' in f else None,
           'weeks': int(f['week'].nunique()), 'average_odds': float(pd.to_numeric(f['offered_decimal_odds']).mean())}
    for name, column in (('no_loss_rate', 'no_loss'), ('return_per_bet', 'profit'),
                         ('predicted_research', 'p_research'), ('predicted_cagey', 'p_cagey')):
        out[name] = mean_interval(f, column)
    for name, column in (('gap_research_points', 'p_research'), ('gap_cagey_points', 'p_cagey')):
        sub = f.loc[f[column].notna()].copy()
        sub['gap'] = 100 * (sub['no_loss'] - sub[column])
        out[name] = mean_interval(sub, 'gap')
    return out


def difference(a: pd.DataFrame, b: pd.DataFrame, column: str = 'no_loss') -> dict:
    """mean(a) - mean(b), weeks resampled jointly; with the 80%-power minimum detectable difference."""
    point, sampled, weeks = week_draws({'a': (a, column), 'b': (b, column)})
    if point['a'] is None or point['b'] is None:
        out = _summary(None, None, weeks)
    else:
        out = _summary(point['a'] - point['b'], None if sampled is None else sampled['a'] - sampled['b'], weeks)
    week_mde = (Z_ALPHA + Z_POWER) * out['se'] if out.get('se') else None
    na, nb = int(a[column].notna().sum()) if len(a) else 0, int(b[column].notna().sum()) if len(b) else 0
    binomial = None
    if column == 'no_loss' and na and nb:
        pooled = (a[column].sum() + b[column].sum()) / (na + nb)
        binomial = (Z_ALPHA + Z_POWER) * math.sqrt(pooled * (1 - pooled) * (1 / na + 1 / nb))
    if na and nb and point['a'] is not None and point['b'] is not None:  # picks independent (no week clustering)
        va, vb = a[column].var(ddof=1) if na > 1 else 0.0, b[column].var(ddof=1) if nb > 1 else 0.0
        half = Z_ALPHA * math.sqrt(va / na + vb / nb)
        out['pick_level_interval'] = {'low': out['estimate'] - half, 'high': out['estimate'] + half}
    out.update(mde_80_weeks=week_mde, mde_80_binomial=binomial, n_a=na, n_b=nb,
               design_effect=max(1.0, (week_mde / binomial) ** 2) if week_mde and binomial else None)
    # The larger of the two: with few kickoff weeks the week resampling understates the spread.
    out['mde_80'] = max(x for x in (week_mde, binomial) if x is not None) if (week_mde or binomial) else None
    return out


def paired(policy: pd.DataFrame, base: pd.DataFrame, column: str = 'no_loss') -> dict:
    """Policy minus (a) on the master's graded picks: the two lists share most picks, so only the week-resampled
    interval (the same weeks for both) is given; the power question is answered on the picks that differ (changed)."""
    point, sampled, weeks = week_draws({'a': (policy, column), 'b': (base, column)})
    if point['a'] is None or point['b'] is None:
        return _summary(None, None, weeks)
    return _summary(point['a'] - point['b'], None if sampled is None else sampled['a'] - sampled['b'], weeks)


def pick_key(row: Mapping) -> tuple:
    return (str(row.get('fixture_key')), str(row.get('market')))


def changed(policy: pd.DataFrame, base: pd.DataFrame) -> dict:
    """The graded picks that differ between a policy and (a): the research fills it drops and the picks that take
    their slots. A policy's master hit rate moves only through these, so their comparison (added minus dropped hit
    rate, picks independent) and its 80%-power minimum detectable difference are the policy's power."""
    keys_p = {pick_key(r) for r in policy.to_dict('records')}
    keys_b = {pick_key(r) for r in base.to_dict('records')}
    dropped = base.loc[[pick_key(r) not in keys_p for r in base.to_dict('records')]] if len(base) else base
    added = policy.loc[[pick_key(r) not in keys_b for r in policy.to_dict('records')]] if len(policy) else policy
    out = {'dropped': int(len(dropped)), 'added': int(len(added)),
           'dropped_no_loss_rate': float(dropped.no_loss.mean()) if len(dropped) else None,
           'added_no_loss_rate': float(added.no_loss.mean()) if len(added) else None,
           'dropped_research_fills': int(dropped.source.eq(RESEARCH).sum()) if len(dropped) else 0}
    out['added_minus_dropped'] = difference(added, dropped) if len(added) and len(dropped) else None
    return out


def needed(diff: Mapping, target: float) -> Optional[int]:
    """Graded research fills needed to detect a hit-rate difference of `target` with 80% power (two-sided 0.05), the
    other group growing in the same proportion: the binomial count, times the week design effect when it is above 1."""
    na, nb, mde = diff.get('n_a'), diff.get('n_b'), diff.get('mde_80')
    if not na or not nb or not mde:
        return None
    return int(math.ceil(na * (mde / target) ** 2))


# ---------------------------------------------------------------------------
# 1. Recorded graded master picks
# ---------------------------------------------------------------------------

def recorded(args) -> dict:
    raw = GRADED_FILE.read_bytes()
    frame = pd.read_csv(GRADED_FILE, low_memory=False)
    graded = prepared(frame)
    out = {'file': str(GRADED_FILE.relative_to(REPO)).replace('\\', '/'),
           'file_sha256': hashlib.sha256(raw).hexdigest(), 'kickoff_before': CUTOFF,
           'versions': dict(Counter(graded.get('new_master_version', pd.Series(dtype=str)).astype(str))),
           'leagues': dict(Counter(graded['league'])), 'parts': {}}
    for part, sub in (('all markets', graded), ('Asian handicap only', graded.loc[graded.ah])):
        cagey, research = sub.loc[sub.source.eq(CAGEY)], sub.loc[sub.source.eq(RESEARCH)]
        diff = difference(research, cagey)
        out['parts'][part] = {
            'all': figures(sub), CAGEY: figures(cagey), RESEARCH: figures(research),
            'research_minus_cagey_no_loss': diff,
            'research_minus_cagey_return': difference(research, cagey, 'profit'),
            'research_fills_needed': {f'{t}': needed(diff, t / 100) for t in (5, 10)},
            'by_tier': {str(t): {s: int(n) for s, n in g.source.value_counts().items()}
                        for t, g in sub.groupby(sub.get('new_master_tier', pd.Series('n/a', index=sub.index))
                                                .fillna('n/a'))}}
    return out


# ---------------------------------------------------------------------------
# 2. Policies on every archived run under today's rules
# ---------------------------------------------------------------------------

def market_no_loss(row: Mapping) -> Optional[float]:
    """The line's market no-loss as the master reads it (ranking_no_loss_probability: the cagey tier's, or Pinnacle's
    margin-free where the cagey correction has no view on the line), falling back to the cagey column."""
    for column in ('ranking_no_loss_probability', 'cagey_no_loss_probability'):
        value = pd.to_numeric(pd.Series([row.get(column)]), errors='coerce').iloc[0]
        if pd.notna(value):
            return float(value)
    return None


def policy_gate(threshold) -> Callable[[Mapping], bool]:
    """Whether a value-only nomination stays a master candidate under the policy."""
    if threshold is None:
        return lambda row: True
    if threshold == 'none':
        return lambda row: False

    def gate(row):
        return bool(market_no_loss(row) is not None and market_no_loss(row) + 1e-12 >= threshold)
    return gate


def with_policy(threshold):
    """master_reconciliation.select wrapped: value-only nominations failing the policy are not nominated (rule v4:
    every step draws on nominations only), before the unchanged selection runs."""
    import contextlib
    import master_reconciliation as mr

    @contextlib.contextmanager
    def scope():
        original = mr.select
        gate = policy_gate(threshold)

        def select(rows, *args, **kwargs):
            for row in rows:
                if row.get('in_value_shortlist') and not row.get('in_cagey_tier') and not gate(row):
                    row['new_master_nominated'] = False
            return original(rows, *args, **kwargs)
        mr.select = select
        try:
            yield
        finally:
            mr.select = original
    return scope()


def today_settings() -> dict:
    import price_edge_cagey_shortlist as v28
    current = v28.load_settings()
    return {k: current[k] for k in TODAY_RULES}


def replay_one(root: str, sha: str, rules: Mapping) -> dict:
    """One archived run: decisions rebuilt under today's rules, then the AH-only master under each policy (picks
    only; no outcome read)."""
    import master_shortlist as ms
    import narrow_margin
    import price_edge_cagey_shortlist as v28
    import shortlist_window
    from performance_tracking import utc
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    folder = Path(root) / 'performance' / 'snapshots' / sha[:16]
    path = folder / 'selection_summary.json'
    if not path.exists():
        return {'note': 'no selection summary'}
    summary = json.loads(path.read_text(encoding='utf-8'))
    if summary.get('selection_policy_version') != v28.POLICY:
        return {'note': 'not a v28 run'}
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], **rules, 'excluded_leagues': []}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        _, decisions, _ = v28.build_shortlist(predictions, utc(summary['generated_at_utc']), None,
                                              summary.get('quote_execution_policy'), settings=settings, model=model)
        out = {'note': 'rebuilt', 'generated_at_utc': summary['generated_at_utc'], 'policies': {}}
        for name, threshold in POLICIES.items():
            with with_policy(threshold), shortlist_window.scope(summary['shortlist_lookahead_hours']), \
                    totals_fallback_scope(recorded_totals_fallback(summary)):
                frame, _ = ms.previous_live(decisions, summary['generated_at_utc'], predictions,
                                            summary.get('cagey_model_version'), ms.cagey_settings(summary), None,
                                            None, ah_only=True)
            chosen = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
            records = chosen.astype(object).where(chosen.notna(), None).to_dict('records')
            out['policies'][name] = records
    return out


def grade_policies(results, archive, clock) -> Dict[str, pd.DataFrame]:
    """Each policy's picks frozen as the weekly review freezes master picks (pre-kickoff, latest generation per
    fixture) and graded on verified results."""
    import price_edge_tracking as pet
    from closing_odds import load_observations
    from performance_tracking import MIN_LEAD_MINUTES, fixture_key, utc
    observations, _ = load_observations(ROOT, clock)
    records = list(json.loads((ROOT / 'performance' / 'verified_results.json').read_text(encoding='utf-8')).values())
    metas = {meta['git_commit_sha']: meta for meta, _, _ in archive}
    out = {}
    for name in POLICIES:
        rows = []
        for sha, r in results:
            meta = metas[sha]
            captured, generated = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
            for row in r['policies'][name]:
                kickoff = utc(row.get('kickoff_utc'))
                if kickoff is None or max(captured, generated) > kickoff - pd.Timedelta(minutes=MIN_LEAD_MINUTES):
                    continue
                rows.append({**row, 'snapshot_commit': sha, 'snapshot_captured_utc': meta['captured_at_utc'],
                             'snapshot_generated_utc': meta['generated_at_utc'], 'fixture_key': fixture_key(row)})
        rows = pet.latest_per_fixture(sorted(rows, key=lambda x: str(x['snapshot_captured_utc'])))
        out[name] = pet.grade(pet.bind_event_ids(rows, archive), observations, records, clock)
    return out


def replay(args) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    import performance_tracking as pt
    archive = pt.snapshots(ROOT)
    shas = [meta['git_commit_sha'] for meta, _, _ in archive]
    rules = today_settings()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        raw = list(pool.map(replay_one, [str(ROOT)] * len(shas), shas, [rules] * len(shas)))
    results = [(sha, r) for sha, r in zip(shas, raw) if r.get('note') == 'rebuilt']
    notes = Counter(r.get('note') for r in raw)
    per_run = {}
    for name in POLICIES:
        picks = [len(r['policies'][name]) for _, r in results]
        fills = [sum(source(x) == RESEARCH for x in r['policies'][name]) for _, r in results]
        differing = [len({_key(x) for x in r['policies'][name]} ^ {_key(x) for x in r['policies']['a']})
                   for _, r in results]
        per_run[name] = {'runs': len(results), 'picks': int(sum(picks)), 'picks_per_run': float(np.mean(picks)),
                         'short_runs': int(sum(p < 15 for p in picks)), 'research_fills': int(sum(fills)),
                         'research_fills_per_run': float(np.mean(fills)),
                         'runs_differing_from_a': int(sum(c > 0 for c in differing))}
    clock = pd.Timestamp.now(tz='UTC')
    graded = {name: prepared(frame) for name, frame in grade_policies(results, archive, clock).items()}
    policies = {}
    for name, g in graded.items():
        policies[name] = {'all': figures(g), CAGEY: figures(g.loc[g.source.eq(CAGEY)]),
                          RESEARCH: figures(g.loc[g.source.eq(RESEARCH)]),
                          'minus_a_no_loss': paired(g, graded['a']) if name != 'a' else None,
                          'minus_a_return': paired(g, graded['a'], 'profit') if name != 'a' else None,
                          'changed': changed(g, graded['a']) if name != 'a' else None}
    a = graded['a']
    fills = a.loc[a.source.eq(RESEARCH)]
    fill_vs_cagey = difference(fills, a.loc[a.source.eq(CAGEY)])
    return {'rules': rules, 'notes': dict(notes), 'runs': len(results),
            'first_run': min((r['generated_at_utc'] for _, r in results), default=None),
            'last_run': max((r['generated_at_utc'] for _, r in results), default=None),
            'graded_at_utc': clock.isoformat(), 'kickoff_before': CUTOFF, 'per_run': per_run, 'policies': policies,
            'graded_research_fills_a': int(len(fills)),
            'research_fill_minus_cagey_a': fill_vs_cagey,
            'research_fills_needed': {f'{t}': needed(fill_vs_cagey, t / 100) for t in (5, 10)},
            'championship_graded_picks': int(a['league'].eq('Championship').sum()) if len(a) else 0}


def _key(row: Mapping) -> tuple:
    return (str(row.get('kickoff_utc')), str(row.get('home_team')), str(row.get('away_team')), str(row.get('market')))


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _pct(i, signed=False, scale=100.0, d=1) -> str:
    if not i or i.get('estimate') is None:
        return '—'
    sign = '+' if signed else ''
    body = f"{scale * i['estimate']:{sign}.{d}f}"
    if i.get('low') is None:
        return body
    return f"{body} ({scale * i['low']:{sign}.{d}f} to {scale * i['high']:{sign}.{d}f})"


def _diff(d: Mapping) -> str:
    """A difference with its week-resampled interval and, beside it, the pick-level interval."""
    text = _pct(d, signed=True)
    i = d.get('pick_level_interval')
    return text + (f"; pick-level {100 * i['low']:+.1f} to {100 * i['high']:+.1f}" if i else '')


def _mde(d: Mapping) -> str:
    """The minimum detectable difference (80% power), with its two estimates."""
    if not d.get('mde_80'):
        return '—'
    parts = [f"{100 * d[k]:.1f} {label}" for k, label in (('mde_80_weeks', 'week-resampled'),
                                                            ('mde_80_binomial', 'pick-level binomial'))
             if d.get(k)]
    return f"{100 * d['mde_80']:.1f} points (the larger of {' and '.join(parts)})"


def _pts(i) -> str:
    return _pct(i, signed=True, scale=1.0)


def figure_rows(label: str, f: Mapping) -> str:
    if not f.get('picks'):
        return f'| {label} | 0 | | | | | |'
    return (f"| {label} | {f['picks']} | {_pct(f['no_loss_rate'])} | {_pct(f['predicted_research'])} / "
            f"{_pct(f['predicted_cagey'])} | {_pts(f['gap_research_points'])} / {_pts(f['gap_cagey_points'])} | "
            f"{_pct(f['return_per_bet'], signed=True)} | {f['average_odds']:.2f} |")


def weeks_text(rec: Optional[Mapping], rep: Optional[Mapping]) -> str:
    parts = []
    if rec:
        parts.append(f"section 1: {rec['parts']['all markets']['all'].get('weeks', 0)}")
    if rep:
        parts.append(f"section 2: {rep['policies']['a']['all'].get('weeks', 0)}")
    return ', '.join(parts) or 'none'


HEADER = ['| | Graded picks | No-loss hit rate % | Predicted % (research / cagey) | Delivered minus predicted, points '
          '(research / cagey) | Return per bet % | Average odds |', '|---|---|---|---|---|---|---|']


def report(rec: Optional[Mapping], rep: Optional[Mapping]) -> str:
    lines = ['# What should research be allowed to fill in the master?', '',
             'Evaluation only (Paul, 14 Dec 2026): nothing live changes and the choice of fill policy is Paul\'s. Written '
             'by `scripts/research_fill_policy.py`. A research fill is a master pick nominated by the value (research) '
             'list and not by the cagey tier; the master ranks every pick by the market (cagey) view only. Every '
             f"graded figure is for kickoffs before {int(CUTOFF[8:10])} Dec 2026, so forward holdout 2 and the cagey refit "
             'holdout stay unread. Intervals: 95%, whole kickoff weeks resampled (2,000 draws); for differences a '
             'pick-level interval (picks independent) is given beside it. **Graded picks before 2 Dec 2026 fall in '
             f"few kickoff weeks** ({weeks_text(rec, rep)}), so the week-resampled intervals rest on few blocks and "
             'are unreliable (too narrow or lopsided); read the pick-level intervals and the power figures. '
             'Returns are flat stake at the recorded Pinnacle price.', '']
    if rec:
        lines += ['## 1. Graded live-master picks by source', '',
                  f"`{rec['file']}` (the weekly review's graded master picks, rule v4 in every era; sha256 "
                  f"{rec['file_sha256'][:12]}), kickoff before {rec['kickoff_before']}. Before 14 Dec 2026 the master "
                  'also picked home win, away win, 1X and X2; the second table is Asian handicap picks only.', '']
        for part in ('all markets', 'Asian handicap only'):
            info = rec['parts'][part]
            d = info['research_minus_cagey_no_loss']
            lines += [f'### {part}', '', *HEADER, figure_rows('all', info['all']),
                      figure_rows('cagey tier', info[CAGEY]), figure_rows('research fill', info[RESEARCH]), '',
                      f"Research fill minus cagey tier, no-loss hit rate: {_diff(d)} points; return per "
                      f"bet {_diff(info['research_minus_cagey_return'])}. Smallest difference in hit "
                      f"rate detectable with 80% power: {_mde(d)}. Graded research "
                      f"fills needed for 80% power: {info['research_fills_needed']['5'] or '—'} for a 5-point "
                      f"difference, {info['research_fills_needed']['10'] or '—'} for 10 points.", '',
                      'Picks by master step and source: ' + '; '.join(
                          f"{tier}: " + ', '.join(f'{s} {n}' for s, n in sorted(v.items()))
                          for tier, v in sorted(info['by_tier'].items())) + '.', '']
    if rep:
        lines += ['## 2. Five fill policies on every archived run under today\'s rules', '',
                  f"{rep['runs']} archived v28 runs ({rep['first_run'][:10]} to {rep['last_run'][:10]}), each rebuilt "
                  "from its own forecasts at its own clock under today's value rule, cagey tier rule, quote timing "
                  'rule and Asian-handicap-only markets (' + ', '.join(f'`{v}`' if isinstance(v, str) else 'AH only'
                                                                        for v in rep['rules'].values()) + '), '
                  'then the AH-only master under each policy. Research and the cagey correction are as each run '
                  'made them (C6 before 8 Dec 2026, C6S2 after). Policies (b)-(d) keep a value-only nomination as a '
                  'master candidate only when the market no-loss on that same line, as the master ranks it (the cagey '
                  "tier's, or Pinnacle's margin-free where the cagey correction has no view on the line), is at least "
                  'the threshold; one threshold for every league.', '',
                  '### Picks (every run, no results needed)', '',
                  '| Policy | Picks | Picks per run | Runs short of 15 | Research-filled slots | Per run | '
                  'Runs differing from (a) |', '|---|---|---|---|---|---|---|']
        for name, p in rep['per_run'].items():
            lines.append(f"| {POLICY_LABELS[name]} | {p['picks']:,} | {p['picks_per_run']:.2f} | {p['short_runs']} | "
                         f"{p['research_fills']:,} | {p['research_fills_per_run']:.2f} | {p['runs_differing_from_a']} |")
        lines += ['', f"### Graded (kickoff before {rep['kickoff_before']}; graded {rep['graded_at_utc'][:10]})", '',
                  *HEADER]
        for name, p in rep['policies'].items():
            lines.append(figure_rows(POLICY_LABELS[name], p['all']))
            lines.append(figure_rows(f'{POLICY_LABELS[name]}: research fills', p[RESEARCH]))
        lines += ['', 'A policy moves the master only through the graded picks it changes: the research fills it drops '
                  'and the picks that take their slots (a slot no other nomination can fill stays empty, so a short '
                  "list gets shorter). The policies' power is the comparison of those picks.", '',
                  '| Policy minus (a) | Master hit rate, points | Master return per bet, points | Graded picks dropped '
                  '(research fills) / added | Hit rate dropped / added | Added minus dropped, points (pick-level) | '
                  'Smallest detectable (80% power) |', '|---|---|---|---|---|---|---|']
        for name, p in rep['policies'].items():
            if name == 'a':
                continue
            c = p['changed']
            d = c['added_minus_dropped'] or {}
            rate = lambda v: '—' if v is None else f'{100 * v:.1f}%'
            i = d.get('pick_level_interval')
            lines.append(f"| {POLICY_LABELS[name]} | {_pct(p['minus_a_no_loss'], signed=True)} | "
                         f"{_pct(p['minus_a_return'], signed=True)} | {c['dropped']} ({c['dropped_research_fills']}) / "
                         f"{c['added']} | {rate(c['dropped_no_loss_rate'])} / {rate(c['added_no_loss_rate'])} | "
                         + (f"{100 * d['estimate']:+.1f} ({100 * i['low']:+.1f} to {100 * i['high']:+.1f})"
                            if i else '—') + ' | '
                         + (f"{100 * d['mde_80_binomial']:.1f} points" if d.get('mde_80_binomial') else '—') + ' |')
        f = rep['research_fill_minus_cagey_a']
        lines += ['', f"Under (a), {rep['graded_research_fills_a']} graded research fills; research fill minus cagey "
                  f"tier hit rate {_diff(f)} points, smallest detectable with 80% power "
                  f"{_mde(f)}. Graded research fills needed for 80% power: "
                  f"{rep['research_fills_needed']['5'] or '—'} for 5 points, {rep['research_fills_needed']['10'] or '—'} "
                  'for 10 points.', '']
    lines += ['## 3. Can the sample separate the policies?', '', '{verdict}', '',
              '## 4. The Championship', '',
              'Every policy is one threshold for all leagues. The Championship has no graded history: it joined the '
              'lists on 14 Dec 2026 (Part 1), and every graded figure here is for kickoffs before 2 Dec 2026, so '
              + (f"{rep['championship_graded_picks']} " if rep else '0 ') + 'of the graded picks are Championship '
              'picks. Its research calibration on quoted main lines is weaker than the eight leagues\' (PR #325: '
              'slope 0.21 against 0.39); whether its research fills do worse than its cagey picks cannot be judged '
              'until it has graded picks. A policy here would apply to it unchanged.', '']
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--stage', choices=('recorded', 'replay', 'report'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=None)
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    write = lambda name, data: (args.output / name).write_text(
        json.dumps(data, indent=1, sort_keys=True, default=float) + '\n', encoding='utf-8', newline='\n')
    if args.stage == 'recorded':
        write('recorded.json', recorded(args))
    elif args.stage == 'replay':
        write('policies.json', replay(args))
    read = lambda name: (json.loads((args.output / name).read_text(encoding='utf-8'))
                         if (args.output / name).exists() else None)
    verdict_path = args.output / 'verdict.md'
    text = report(read('recorded.json'), read('policies.json'))
    text = text.replace('{verdict}', verdict_path.read_text(encoding='utf-8').strip() if verdict_path.exists()
                        else '(written once the figures are in)')
    (args.output / 'report.md').write_text(text, encoding='utf-8', newline='\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
