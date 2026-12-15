"""Lucky_Picks by tier in the weekly price-edge report (Paul, 15 Dec 2026; docs/plan.md Decisions, "Lucky_Picks:
research agreement tiers"), report only.

The graded Lucky picks of runs drawn under lucky-picks-v4 or v5 (the rows that carry lucky_tier; earlier runs never do;
the tiers are the same under both, so their picks are graded together), per tier ("both agree", "cagey-backed", "research fill"), beside the master's other picks since the first such run: graded
picks, the no-loss hit rate (won, half won or refunded) against the predicted no-loss (the pick's score; the master's:
the no-loss it ranked by), the flat-stake return per bet at the recorded Pinnacle price, and raw and margin-free
closing-line value from the CLV scoreboard (clv_scoreboard `groups`).

Once "both agree" and "cagey-backed" each have `graded_picks_per_tier` graded picks (lucky_picks_config.json
tiers.review, 150), the report says LUCKY TIER REVIEW DUE at the top, with "both agree" minus "cagey-backed" in no-loss rate and in
return and their 95% intervals (whole kickoff weeks resampled). Nothing reads it to decide and nothing switches
automatically.
"""
from __future__ import annotations

from typing import List, Mapping, Optional, Tuple

import pandas as pd

import lucky_picks
from championship_review import NO_LOSS_STATUSES, _rate, figures

KEY = 'lucky_tier_review'
REVIEW_DUE = 'LUCKY TIER REVIEW DUE'
GROUP = 'clv_group'  # the tag the CLV scoreboard groups by
OTHERS = "master's other picks"
FIRST, SECOND = lucky_picks.BOTH_AGREE, lucky_picks.CAGEY_BACKED


def _tag(tier: str) -> str:
    return f'Lucky: {tier}'


def tagged(lucky: pd.DataFrame, master: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Copies of the graded Lucky_Picks and master picks with GROUP: a tiered Lucky pick's tier; a master pick from a
    run since the first tiered one that is no tiered Lucky pick's match, OTHERS; every other row None. The graded
    frames, and so their files, are unchanged."""
    from performance_tracking import fixture_key, utc
    lucky, master = lucky.copy(), master.copy()
    tiers = lucky['lucky_tier'] if 'lucky_tier' in lucky else pd.Series(None, index=lucky.index, dtype=object)
    lucky[GROUP] = [_tag(t) if isinstance(t, str) and t else None for t in tiers]
    picks = lucky.loc[lucky[GROUP].notna()].to_dict('records')
    starts = [utc(r.get('snapshot_generated_utc')) for r in picks]
    start = min((s for s in starts if s is not None), default=None)
    drawn = {fixture_key(r) for r in picks}

    def other(row: Mapping) -> bool:
        generated = utc(row.get('snapshot_generated_utc'))
        return start is not None and generated is not None and generated >= start and fixture_key(row) not in drawn
    master[GROUP] = [OTHERS if other(r) else None for r in master.to_dict('records')]
    return lucky, master


def _graded(frame: pd.DataFrame) -> pd.DataFrame:
    """The settled rows (as championship_review.figures counts them) with no_loss and profit."""
    if not len(frame) or 'unit_profit' not in frame or 'result_status' not in frame:
        return pd.DataFrame(columns=['no_loss', 'profit', 'week'])
    from clv_scoreboard import _utc, week_of
    profit = pd.to_numeric(frame['unit_profit'], errors='coerce')
    settled = frame.loc[profit.notna() & frame['result_status'].notna()]
    return pd.DataFrame({'no_loss': settled['result_status'].isin(NO_LOSS_STATUSES).astype(float),
                         'profit': profit.loc[settled.index],
                         'week': [week_of(_utc(k)) for k in settled['kickoff_utc']]}, index=settled.index)


def difference(first: pd.DataFrame, second: pd.DataFrame, column: str) -> dict:
    """FIRST minus SECOND in a graded column's mean, with its 95% interval (clv_scoreboard.week_difference)."""
    from clv_scoreboard import week_difference
    both = pd.concat([first.assign(group=FIRST), second.assign(group=SECOND)])
    return week_difference(list(both[column]), list(both['week']), list(both['group']), SECOND, FIRST)


def review(lucky: pd.DataFrame, master: pd.DataFrame, scoreboard: Optional[Mapping] = None,
           config: Optional[Mapping] = None) -> dict:
    """The section's figures from the tagged frames (tagged()) and the week's CLV scoreboard."""
    config = config or lucky_picks.load_config()
    need = int(config['tiers']['review']['graded_picks_per_tier'])
    closes = (scoreboard or {}).get('groups') or {}
    part = lambda frame, name: frame.loc[frame[GROUP].eq(name)] if len(frame) else frame
    groups, rows = {}, {}
    for name in lucky_picks.TIERS:
        rows[name] = part(lucky, _tag(name))
        groups[name] = {'picks': int(len(rows[name])), **figures(rows[name], ('lucky_score',)),
                        'closing': closes.get(_tag(name))}
    others = part(master, OTHERS)
    groups[OTHERS] = {'picks': int(len(others)), **figures(others, ('ranking_no_loss_probability',)),
                      'closing': closes.get(OTHERS)}
    due = all(groups[name]['graded'] >= need for name in (FIRST, SECOND))
    first, second = _graded(rows[FIRST]), _graded(rows[SECOND])
    differences = {c: difference(first, second, c) for c in ('no_loss', 'profit')} if due else None
    floor = (config['tiers'].get('outside_floor') or {}).get('version')
    return {'version': ' and '.join(v for v in (config['tiers']['version'], floor) if v), 'graded_picks_per_tier': need, 'groups': groups, 'due': due,
            'differences': differences, 'message': _message(groups, need, differences),
            'automatic_production_change': False}


def _message(groups: Mapping, need: int, differences: Optional[Mapping]) -> str:
    counts = f"{groups[FIRST]['graded']} graded \"{FIRST}\" and {groups[SECOND]['graded']} graded \"{SECOND}\" picks"
    if not differences:
        return f'{counts} (review at {need} each).'

    def text(d: Mapping, unit: str) -> str:
        interval = ('no interval under three kickoff weeks' if d['low'] is None else
                    f"95% interval {100 * d['low']:+.1f} to {100 * d['high']:+.1f}")
        return f"{100 * d['difference']:+.1f}{unit} ({interval})"
    return (f"{counts}. \"{FIRST}\" minus \"{SECOND}\": no-loss rate {text(differences['no_loss'], ' points')}, return "
            f"per bet {text(differences['profit'], '% of stake')}. Nothing switches automatically.")


def _clv(closing: Optional[Mapping], key: str) -> str:
    block = (closing or {}).get(key) or {}
    if block.get('mean') is None:
        return '—'
    interval = '' if block['low'] is None else f" ({100 * block['low']:+.1f} to {100 * block['high']:+.1f})"
    return f"{100 * block['mean']:+.1f}%{interval}, n={block['n']}"


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info:
        return []
    out = [f"### Lucky_Picks by tier ({info['version']}, since 15 Dec 2026; report only)", '',
           'A test of whether picks both views back do better. "both agree": from the cagey tier, with the research '
           'model close to it on the same line and the research list not on the other team; "cagey-backed": the other '
           'cagey-tier picks; "research fill": the rest. Predicted is the market no-loss each pick was scored by; '
           'return is flat stake at the recorded Pinnacle price; closing-line value is the CLV scoreboard\'s (raw: '
           'against the raw Pinnacle close; margin-free: against the close with its margin removed). '
           + (f'**{REVIEW_DUE}**: ' if info['due'] else '') + info['message'], '',
           '| picks | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | '
           'margin-free CLV |', '|---|---|---|---|---|---|---|---|']
    for name, m in info['groups'].items():
        gap = '' if m['gap_points'] is None else f" ({m['gap_points']:+.1f})"
        ret = '—' if m['return_per_bet'] is None else f"{100 * m['return_per_bet']:+.1f}%"
        out.append(f"| {name} | {m['picks']} | {m['graded']} | {_rate(m['no_loss_rate'])} | "
                   f"{_rate(m['predicted_no_loss'])}{gap} | {ret} | {_clv(m['closing'], 'raw_clv')} | "
                   f"{_clv(m['closing'], 'clv')} |")
    return out + ['']


def alert(summary: Mapping) -> List[str]:
    info = summary.get(KEY) or {}
    return [f"> **{REVIEW_DUE}**: {info['message']}", ''] if info.get('due') else []
