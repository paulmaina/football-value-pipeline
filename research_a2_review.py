"""A2 against C6S2 on the same live runs (Paul, 15 Dec 2026; docs/plan.md, Decisions, "A2 is the domestic research
model"): a report-only section of the weekly price-edge report.

Each saved run whose summary records A2 (`research_no_loss_model` version a2-v1) is compared with C6S2 on that run:

- the A2 research list is the stored one; the C6S2 list is the run rebuilt from its own frozen inputs and value rule
  with every A2 block read as the C6S2 block inside it (research_no_loss_live.c6s2_only(); replay);
- both are graded as the weekly review grades the value list (pre-kickoff runs, the newest generation's pick per
  fixture and market group, verified results): predicted no-loss (each model's own on its own picks) against delivered,
  and the flat-stake return per bet;
- closing-line value of the same graded picks as the CLV scoreboard measures it (clv_scoreboard.pick_rows: the closing
  collector, then the line history; raw, price against price, and against the margin-free close), aggregates only;
- on the picks of the A2 list, C6S2's no-loss for the same bets (A2_COLUMNS), so both predictions face the same results.

Differences carry week-resampled 95% intervals. Figures only: whether A2 stays is judged once by one_time_reviews.py
("research"), on the value list's own graded picks. Rolling back is setting research_config.json research_model.domestic
to "C6S2" (Paul decides; nothing switches by itself).
"""
from __future__ import annotations

import json
import math
from collections import Counter
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from week_intervals import MIN_INTERVAL_WEEKS

VERSION = 'research-a2-review-v1'
KEY = 'research_a2_review'
SUMMARY_KEY = 'research_no_loss_model'
PREDICTED = 'research_no_loss_probability'
SEED, DRAWS = 20261208, 2000
TOLERANCE = 1e-9


def replay(folder: Path, summary: dict, rule: str) -> pd.DataFrame:
    """One saved run's value list rebuilt from its frozen inputs with the value rule set to `rule`."""
    import narrow_margin
    import performance_tracking as pt
    import price_edge_cagey_shortlist as v28
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], 'value_rule': rule}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    selected, _, _ = v28.build_shortlist(predictions, pt.utc(summary['generated_at_utc']), None,
                                         summary.get('quote_execution_policy'), settings=settings, model=model)
    return selected


def _clean(records):
    return [{k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in r.items()} for r in records]


def _graded(runs, archive, observations, records, clock, stopped=()) -> pd.DataFrame:
    import performance_tracking as pt
    import price_edge_tracking as pet
    import pick_matches
    matches = pick_matches.PickMatches(records, clock, stopped)
    rows = pick_matches.latest(pt.frozen_rows(runs, 'shortlist', all_runs=True), matches,
                               group=pick_matches.market_group)
    frame = pet.grade(pet.bind_event_ids(rows, archive), observations, records, clock, matches)
    if frame.empty:
        return frame
    frame = frame[pd.to_numeric(frame.unit_profit, errors='coerce').notna()].copy()
    frame['unit_profit'] = pd.to_numeric(frame.unit_profit)
    frame['no_loss'] = (frame.unit_profit >= -TOLERANCE).astype(int)
    frame['strict_win'] = (frame.unit_profit > TOLERANCE).astype(int)
    frame['week'] = frame.kickoff_utc.map(pet._kickoff_week)
    return frame


def _bootstrap(frames: dict, statistic):
    weeks = sorted(set().union(*[set(f.week) for f in frames.values()]))
    point = statistic(frames)
    if len(weeks) < MIN_INTERVAL_WEEKS:
        return {'estimate': point, 'low': None, 'high': None}
    by_week = {n: {w: g for w, g in f.groupby('week')} for n, f in frames.items()}
    rng = np.random.default_rng(SEED)
    values = []
    for _ in range(DRAWS):
        chosen = rng.choice(weeks, size=len(weeks), replace=True)
        sample = {n: pd.concat([by_week[n][w] for w in chosen if w in by_week[n]] or [f.iloc[:0]])
                  for n, f in frames.items()}
        value = statistic(sample)
        if value is not None and not math.isnan(value):
            values.append(value)
    low, high = np.percentile(values, [2.5, 97.5]) if values else (None, None)
    return {'estimate': point, 'low': None if low is None else float(low), 'high': None if high is None else float(high)}


def _rate(column):
    return lambda f: float(f[column].mean()) if len(f) else float('nan')


def _figures(frame: pd.DataFrame) -> dict:
    if frame.empty:
        return {'picks': 0, 'fixtures': 0, 'weeks': 0}
    return {'picks': int(len(frame)), 'fixtures': int(frame.fixture_key.nunique()), 'weeks': int(frame.week.nunique()),
            'no_loss_rate': float(frame.no_loss.mean()), 'strict_win_rate': float(frame.strict_win.mean()),
            'return_per_bet': float(frame.unit_profit.mean()),
            'average_odds': float(pd.to_numeric(frame.offered_decimal_odds, errors='coerce').mean())}


def _pct(x):
    return 'n/a' if x is None or (isinstance(x, float) and math.isnan(x)) else f'{100 * x:.1f}%'


def _points(i):
    if not i or i.get('estimate') is None:
        return 'n/a'
    body = f"{100 * i['estimate']:+.1f}"
    return body if i.get('low') is None else f"{body} ({100 * i['low']:+.1f} to {100 * i['high']:+.1f})"


def _gap(column):
    """Delivered minus predicted no-loss over the picks that carry `column`."""
    def value(frame):
        if not len(frame) or column not in frame:
            return float('nan')
        predicted = pd.to_numeric(frame[column], errors='coerce')
        part = predicted.notna()
        return float(frame.no_loss[part].mean() - predicted[part].mean()) if part.any() else float('nan')
    return value


def level(frame: pd.DataFrame, column: str = PREDICTED) -> dict:
    """Predicted against delivered no-loss on one list's graded picks, the gap (delivered minus predicted) with its
    week-resampled interval."""
    if not len(frame) or column not in frame:
        return {'picks': 0}
    predicted = pd.to_numeric(frame[column], errors='coerce')
    part = frame.loc[predicted.notna()]
    if not len(part):
        return {'picks': 0}
    return {'picks': int(len(part)), 'predicted_no_loss': float(predicted.dropna().mean()),
            'delivered_no_loss': float(part.no_loss.mean()),
            'gap': _bootstrap({'list': part}, lambda s: _gap(column)(s['list']))}


def clv_items(root, archive, observations, lists: dict, clock) -> list:
    """The CLV scoreboard's per-pick rows for these graded lists (nothing written)."""
    import clv_scoreboard as cs
    import line_history
    from performance_tracking import utc
    captured = [utc(t) for f in lists.values() if len(f) for t in f['snapshot_captured_utc']]
    since = min(captured) - timedelta(days=float(line_history.load_config()['rebuild_days'])) if captured else None
    history = cs.LineHistory(Path(root) / 'line_history', None, clock, since)
    return cs.pick_rows(lists, observations, history, cs.RunQuotes(archive), cs.holdout_rules())


def compare(a2: pd.DataFrame, c6s2: pd.DataFrame, items: list) -> dict:
    """The section's figures from the two graded lists (_graded) and their CLV rows."""
    import clv_scoreboard as cs
    from research_no_loss_live import A2_COLUMNS
    out = {}
    for name, frame in (('A2', a2), ('C6S2', c6s2)):
        own = [i for i in items if i['list'] == name]
        weeks = [i['week'] for i in own]
        out[name] = {**_figures(frame), 'level': level(frame),
                     'raw_clv': cs.mean_block([i['raw_clv'] for i in own], weeks),
                     'clv': cs.mean_block([i['clv'] for i in own], weeks)}
    out['c6s2_on_a2_picks'] = level(a2, A2_COLUMNS[0])
    if len(a2) and len(c6s2):
        lists = {'a2': a2, 'c6s2': c6s2}
        out['a2_minus_c6s2'] = {
            name: _bootstrap(lists, lambda s, c=column: _rate(c)(s['a2']) - _rate(c)(s['c6s2']))
            for name, column in (('no_loss_rate', 'no_loss'), ('return_per_bet', 'unit_profit'))}
    identity = lambda f: {tuple(str(r.get(c)) for c in ('fixture_key', 'market', 'handicap_side', 'handicap_line'))
                          for r in f.to_dict('records')} if len(f) else set()
    ours, theirs = identity(a2), identity(c6s2)
    out['picks_in_both'], out['only_a2'], out['only_c6s2'] = len(ours & theirs), len(ours - theirs), len(theirs - ours)
    return out


def review(root, archive, observations, records, clock) -> dict:
    """The comparison over every saved run that recorded A2. Never fails the weekly review: an error is reported in the
    section."""
    import abandoned_matches
    import research_no_loss_live as nll
    root, notes = Path(root), Counter()
    a2_runs, c6s2_runs = [], []
    try:
        for meta, _, shortlist in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
            folder = root / 'performance' / 'snapshots' / meta['git_commit_sha'][:16]
            path = folder / 'selection_summary.json'
            if not path.exists():
                continue
            summary = json.loads(path.read_text(encoding='utf-8'))
            if (summary.get(SUMMARY_KEY) or {}).get('version') != nll.A2_VERSION:
                continue
            try:
                with nll.c6s2_only():
                    rebuilt = replay(folder, summary, summary.get('value_rule'))
            except Exception as exc:  # noqa: BLE001 - counted; the run is left out of both lists
                notes[f'not replayed ({type(exc).__name__})'] += 1
                continue
            notes['runs'] += 1
            a2_runs.append((meta, [], shortlist))
            c6s2_runs.append((meta, [], _clean(rebuilt.to_dict('records'))))
        stopped = abandoned_matches.load(root)
        a2, c6s2 = (_graded(runs, archive, observations, records, clock, stopped) if runs else pd.DataFrame()
                    for runs in (a2_runs, c6s2_runs))
        items = clv_items(root, archive, observations, {'A2': a2, 'C6S2': c6s2}, clock) if len(a2) or len(c6s2) else []
        return {'version': VERSION, 'runs': dict(notes), **compare(a2, c6s2, items)}
    except Exception as exc:  # noqa: BLE001 - a report section, never a failed review
        return {'version': VERSION, 'unavailable': f'{type(exc).__name__}: {exc}'}


def _clv(block) -> str:
    if not block or block.get('mean') is None:
        return 'n/a'
    body = f"{100 * block['mean']:+.2f}%"
    if block.get('low') is not None:
        body += f" ({100 * block['low']:+.2f} to {100 * block['high']:+.2f})"
    return f"{body}, n={block['n']}"


def _row(label, figures) -> str:
    predicted = figures['level']
    return (f"| {label} | {figures.get('picks', 0)} | {figures.get('weeks', 0)} | "
            f"{_pct(predicted.get('predicted_no_loss'))} | {_pct(predicted.get('delivered_no_loss'))} | "
            f"{_points(predicted.get('gap'))} | {_clv(figures['raw_clv'])} | {_clv(figures['clv'])} | "
            f"{_pct(figures.get('return_per_bet'))} |")


def markdown(result) -> list[str]:
    if not result:
        return []
    lines = ['## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)', '']
    if result.get('unavailable'):
        return lines + [f"Unavailable this week: {result['unavailable']}", '']
    lines += ["A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is "
              "the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: "
              'overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against '
              'the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, '
              f'resampling weeks, from {MIN_INTERVAL_WEEKS} weeks. Nothing switches automatically; rolling back is research_config.json '
              'research_model.domestic "C6S2".', '', f"Runs: {result['runs'] or 'none yet'}.", '',
              '| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | '
              'margin-free CLV | return per bet |', '|---|---|---|---|---|---|---|---|---|']
    for name, label in (('A2', 'A2 (live)'), ('C6S2', 'C6S2 (replayed)')):
        lines.append(_row(label, result[name]))
    lines += ['', f"Graded picks on both lists: {result['picks_in_both']}; only A2's: {result['only_a2']}; only C6S2's: "
                  f"{result['only_c6s2']}."]
    same = result.get('c6s2_on_a2_picks') or {}
    if same.get('picks'):
        lines.append(f"C6S2's no-loss on the A2 list's picks: {_pct(same['predicted_no_loss'])} predicted, gap "
                     f"{_points(same['gap'])} points.")
    diff = result.get('a2_minus_c6s2')
    if diff:
        lines.append(f"A2 minus C6S2, points: no-loss rate {_points(diff['no_loss_rate'])}; return per bet "
                     f"{_points(diff['return_per_bet'])}.")
    return lines + ['']
