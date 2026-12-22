"""The research shortlist's no-loss rule against v3, replayed on the same runs (docs/plan.md Phase 12 step A4).

Reporting only: nothing here changes a list, and nothing switches automatically. Since the release the live value
rule is `local-research-no-loss-120-200-v1` (`cagey_correction_config.json` `value_rule`). Every saved run recorded
under it is rebuilt with the value rule set to v3 (`local-research-profit-120-200-dc12-v3`). The rebuild uses the
run's own frozen predictions, clock, settings and Pinnacle quotes (`price_edge_cagey_shortlist.build_shortlist`, as
`scripts/research_no_loss_compare.py` replays). The live list is the stored one.

Both lists are then frozen and graded as the weekly review grades the value list: pre-kickoff runs, the newest
generation's pick per fixture and market group, settled on verified results.

Rule: after at least MIN_MATCHES graded fixtures across at least MIN_WEEKS kickoff weeks, the weekly report says
SWITCH BACK RECOMMENDED when the live rule's no-loss rate minus v3's has a week-resampled 95% interval entirely below
zero. Switching back is Paul's decision: set `cagey_correction_config.json` `value_rule` to v3. Runs record their
rule, so every run replays under the rule it ran.

Once the runs move to another value rule no new run can count: the status then says stopped, with the date, the reason
and the last figures (ended()); the rule and its thresholds are unchanged, and a return to the rule resumes it.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

VERSION = 'research-rule-review-v1'
MIN_MATCHES = 150  # graded fixtures of the live list
MIN_WEEKS = 3
SWITCH_BACK = 'SWITCH BACK RECOMMENDED'
SEED, DRAWS = 20261208, 2000
TOLERANCE = 1e-9


def rules():
    import profit_shortlist as ps
    return ps.RULE_NO_LOSS, ps.RULE_V3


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


def _graded(runs, archive, observations, records, clock) -> pd.DataFrame:
    import performance_tracking as pt
    import price_edge_tracking as pet
    rows = pt.frozen_rows(runs, 'shortlist', latest=True)
    frame = pet.grade(pet.bind_event_ids(rows, archive), observations, records, clock)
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
    if len(weeks) < 2:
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


def ended(runs) -> Optional[str]:
    """When the runs a review counts stopped, from [(generated_at_utc, counts)]: the first run that does not count
    after the last one that does; None while the newest run counts, or before any has."""
    from performance_tracking import utc
    times = [(utc(stamp), counts) for stamp, counts in runs]
    last = max((stamp for stamp, counts in times if counts), default=None)
    later = [stamp for stamp, counts in times if last is not None and not counts and stamp > last]
    return min(later).isoformat() if later else None


def day(stamp) -> str:
    return f'{pd.Timestamp(stamp):%d %b %Y}'.lstrip('0')


def stopped_status(stopped, progress) -> str:
    return f"stopped on {day(stopped['since_utc'])} ({stopped['reason']}); last figures: {progress}"


def review(root, archive, observations, records, clock) -> dict:
    """The comparison over every saved run recorded under the live no-loss rule."""
    live_rule, baseline = rules()
    root = Path(root)
    live_runs, v3_runs, notes, rules_run = [], [], Counter(), []
    for meta, _, shortlist in archive:
        folder = root / 'performance' / 'snapshots' / meta['git_commit_sha'][:16]
        path = folder / 'selection_summary.json'
        if not path.exists():
            continue
        summary = json.loads(path.read_text(encoding='utf-8'))
        if summary.get('value_rule') and summary.get('generated_at_utc'):
            rules_run.append((summary['generated_at_utc'], summary['value_rule']))
        if summary.get('value_rule') != live_rule:
            continue
        try:
            rebuilt = replay(folder, summary, baseline)
        except Exception as exc:  # counted, never hidden: a run that cannot be replayed is left out of both lists
            notes[f'not replayed ({type(exc).__name__})'] += 1
            continue
        notes['runs'] += 1
        live_runs.append((meta, [], shortlist))
        v3_runs.append((meta, [], _clean(rebuilt.to_dict('records'))))
    live = _graded(live_runs, archive, observations, records, clock) if live_runs else pd.DataFrame()
    v3 = _graded(v3_runs, archive, observations, records, clock) if v3_runs else pd.DataFrame()
    since = ended([(stamp, rule == live_rule) for stamp, rule in rules_run])
    stopped = since and {'since_utc': since, 'reason': 'the value list moved to the rule '
                         + max(rules_run)[1] + ', so no new run counts'}
    return {'version': VERSION, 'live_rule': live_rule, 'baseline_rule': baseline, 'runs': dict(notes),
            **decide(live, v3, baseline, stopped)}


def decide(live: pd.DataFrame, v3: pd.DataFrame, baseline: str, stopped: Optional[dict] = None) -> dict:
    """Figures, eligibility and the recommendation from the two graded lists (columns fixture_key, week, no_loss,
    strict_win, unit_profit, offered_decimal_odds); `stopped` ({since_utc, reason}) once no new run can count."""
    out = {'live': _figures(live), 'v3_replayed': _figures(v3),
           'rule': (f'After at least {MIN_MATCHES} graded fixtures across at least {MIN_WEEKS} kickoff weeks, '
                    f"{SWITCH_BACK} when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) "
                    'has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching '
                    f'back is setting cagey_correction_config.json value_rule to {baseline}.')}
    matches, weeks = out['live']['fixtures'], out['live']['weeks']
    out['eligible'] = bool(matches >= MIN_MATCHES and weeks >= MIN_WEEKS)
    out['switch_back'] = False
    if len(live) and len(v3):
        lists = {'live': live, 'v3': v3}
        out['difference_live_minus_v3'] = {
            'no_loss_rate': _bootstrap(lists, lambda s: _rate('no_loss')(s['live']) - _rate('no_loss')(s['v3'])),
            'strict_win_rate': _bootstrap(lists, lambda s: _rate('strict_win')(s['live']) - _rate('strict_win')(s['v3'])),
            'return_per_bet': _bootstrap(lists, lambda s: _rate('unit_profit')(s['live']) - _rate('unit_profit')(s['v3']))}
        high = out['difference_live_minus_v3']['no_loss_rate']['high']
        out['switch_back'] = bool(out['eligible'] and high is not None and high < 0)
    progress = f'{matches} of {MIN_MATCHES} graded fixtures, {weeks} of {MIN_WEEKS} weeks'
    out['stopped'] = stopped or None
    out['status'] = (SWITCH_BACK if out['switch_back'] else stopped_status(stopped, progress) if stopped
                     else 'keep the no-loss rule' if out['eligible'] else f'collecting ({progress})')
    out['message'] = (f"the no-loss rule's no-loss rate is below v3's replayed on the same runs over {matches} graded "
                      f'fixtures; review switching value_rule back to {baseline}.') if out['switch_back'] else None
    return out


def _pct(x):
    return 'n/a' if x is None or (isinstance(x, float) and math.isnan(x)) else f'{100 * x:.1f}%'


def _points(i):
    if not i or i.get('estimate') is None:
        return 'n/a'
    body = f"{100 * i['estimate']:+.1f}"
    return body if i.get('low') is None else f"{body} ({100 * i['low']:+.1f} to {100 * i['high']:+.1f})"


def markdown(result) -> list[str]:
    if not result:
        return []
    until = result.get('stopped') and day(result['stopped']['since_utc'])
    lines = ['## Research shortlist: no-loss rule against v3 replayed on the same runs', '',
             (f"Rule {result['live_rule']}, live from Phase 12 step A4 until {until}" if until else
              f"Live rule {result['live_rule']} since Phase 12 step A4")
             + f"; v3 ({result['baseline_rule']}) rebuilt from each run's frozen inputs. {result['rule']}", '',
             f"Status: **{result['status']}**. Runs: {result['runs'] or 'none yet'}.", '',
             '| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |',
             '|---|---|---|---|---|---|---|---|']
    for label, key in ((f"no-loss rule (live{f' until {until}' if until else ''})", 'live'),
                       ('v3 (replayed)', 'v3_replayed')):
        f = result[key]
        lines.append(f"| {label} | {f['picks']} | {f['fixtures']} | {f['weeks']} | {_pct(f.get('no_loss_rate'))} | "
                     f"{_pct(f.get('strict_win_rate'))} | {_pct(f.get('return_per_bet'))} | "
                     f"{'n/a' if f.get('average_odds') is None else format(f['average_odds'], '.3f')} |")
    diff = result.get('difference_live_minus_v3')
    if diff:
        lines += ['', 'Live minus v3, points (week-resampled 95%): no-loss rate '
                  f"{_points(diff['no_loss_rate'])}; strict win rate {_points(diff['strict_win_rate'])}; return per "
                  f"bet {_points(diff['return_per_bet'])}."]
    return lines + ['']
