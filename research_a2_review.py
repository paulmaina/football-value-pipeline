"""A2 against C6S2 on the same live runs (Paul, 15 Dec 2026; docs/plan.md, Decisions, "A2 is the domestic research
model"): a report-only section of the weekly price-edge report.

Each saved run whose summary records A2 (`research_no_loss_model` version a2-v1) is compared with C6S2 on that run:

- the A2 research list is the stored one; the C6S2 list is the run rebuilt from its own frozen inputs and value rule
  with every A2 block read as the C6S2 block inside it (research_no_loss_live.c6s2_only(); research_rule_review.replay);
- both are graded as the weekly review grades the value list (pre-kickoff runs, the newest generation's pick per
  fixture and market group, verified results): predicted no-loss (each model's own on its own picks) against delivered,
  and the flat-stake return per bet;
- closing-line value of the same graded picks as the CLV scoreboard measures it (clv_scoreboard.pick_rows: the closing
  collector, then the line history; raw, price against price, and against the margin-free close), aggregates only;
- on the picks of the A2 list, C6S2's no-loss for the same bets (A2_COLUMNS), so both predictions face the same results.

Differences carry week-resampled 95% intervals. There is no rule here and nothing switches: rolling back is setting
research_config.json research_model.domestic to "C6S2" (Paul decides).
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import timedelta
from pathlib import Path

import pandas as pd

import research_rule_review as rrr

VERSION = 'research-a2-review-v1'
KEY = 'research_a2_review'
SUMMARY_KEY = 'research_no_loss_model'
PREDICTED = 'research_no_loss_probability'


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
            'gap': rrr._bootstrap({'list': part}, lambda s: _gap(column)(s['list']))}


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
    """The section's figures from the two graded lists (research_rule_review._graded) and their CLV rows."""
    import clv_scoreboard as cs
    from research_no_loss_live import A2_COLUMNS
    out = {}
    for name, frame in (('A2', a2), ('C6S2', c6s2)):
        own = [i for i in items if i['list'] == name]
        weeks = [i['week'] for i in own]
        out[name] = {**rrr._figures(frame), 'level': level(frame),
                     'raw_clv': cs.mean_block([i['raw_clv'] for i in own], weeks),
                     'clv': cs.mean_block([i['clv'] for i in own], weeks)}
    out['c6s2_on_a2_picks'] = level(a2, A2_COLUMNS[0])
    if len(a2) and len(c6s2):
        lists = {'a2': a2, 'c6s2': c6s2}
        out['a2_minus_c6s2'] = {
            name: rrr._bootstrap(lists, lambda s, c=column: rrr._rate(c)(s['a2']) - rrr._rate(c)(s['c6s2']))
            for name, column in (('no_loss_rate', 'no_loss'), ('return_per_bet', 'unit_profit'))}
    identity = lambda f: {tuple(str(r.get(c)) for c in ('fixture_key', 'market', 'handicap_side', 'handicap_line'))
                          for r in f.to_dict('records')} if len(f) else set()
    ours, theirs = identity(a2), identity(c6s2)
    out['picks_in_both'], out['only_a2'], out['only_c6s2'] = len(ours & theirs), len(ours - theirs), len(theirs - ours)
    return out


def review(root, archive, observations, records, clock) -> dict:
    """The comparison over every saved run that recorded A2. Never fails the weekly review: an error is reported in the
    section."""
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
                    rebuilt = rrr.replay(folder, summary, summary.get('value_rule'))
            except Exception as exc:  # noqa: BLE001 - counted; the run is left out of both lists
                notes[f'not replayed ({type(exc).__name__})'] += 1
                continue
            notes['runs'] += 1
            a2_runs.append((meta, [], shortlist))
            c6s2_runs.append((meta, [], rrr._clean(rebuilt.to_dict('records'))))
        a2 = rrr._graded(a2_runs, archive, observations, records, clock) if a2_runs else pd.DataFrame()
        c6s2 = rrr._graded(c6s2_runs, archive, observations, records, clock) if c6s2_runs else pd.DataFrame()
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
            f"{rrr._pct(predicted.get('predicted_no_loss'))} | {rrr._pct(predicted.get('delivered_no_loss'))} | "
            f"{rrr._points(predicted.get('gap'))} | {_clv(figures['raw_clv'])} | {_clv(figures['clv'])} | "
            f"{rrr._pct(figures.get('return_per_bet'))} |")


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
              'resampling weeks. Nothing switches automatically; rolling back is research_config.json '
              'research_model.domestic "C6S2".', '', f"Runs: {result['runs'] or 'none yet'}.", '',
              '| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | '
              'margin-free CLV | return per bet |', '|---|---|---|---|---|---|---|---|---|']
    for name, label in (('A2', 'A2 (live)'), ('C6S2', 'C6S2 (replayed)')):
        lines.append(_row(label, result[name]))
    lines += ['', f"Graded picks on both lists: {result['picks_in_both']}; only A2's: {result['only_a2']}; only C6S2's: "
                  f"{result['only_c6s2']}."]
    same = result.get('c6s2_on_a2_picks') or {}
    if same.get('picks'):
        lines.append(f"C6S2's no-loss on the A2 list's picks: {rrr._pct(same['predicted_no_loss'])} predicted, gap "
                     f"{rrr._points(same['gap'])} points.")
    diff = result.get('a2_minus_c6s2')
    if diff:
        lines.append(f"A2 minus C6S2, points: no-loss rate {rrr._points(diff['no_loss_rate'])}; return per bet "
                     f"{rrr._points(diff['return_per_bet'])}.")
    return lines + ['']
