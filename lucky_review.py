"""Lucky_Picks by tier, line group and draw group in the weekly price-edge report (Paul, 15 and 16 Dec 2026;
docs/plan.md Decisions, "Lucky_Picks: research agreement tiers" and "Lucky_Picks: plus lines first"), report only.

The graded Lucky picks of runs drawn under lucky-picks-v4, v5 or v6 (the rows that carry lucky_tier; earlier runs never
do; the tiers are the same under all three, so their picks are graded together), per tier ("both agree",
"cagey-backed", "research fill"), beside the master's other picks since the first such run: graded picks, the no-loss
hit rate (won, half won or refunded) against the predicted no-loss (the pick's score; the master's: the no-loss it
ranked by), the flat-stake return per bet at the recorded Pinnacle price, and raw and margin-free closing-line value
from the CLV scoreboard (clv_scoreboard `groups`).

Once "both agree" and "cagey-backed" each have `graded_picks_per_tier` graded picks (lucky_picks_config.json
tiers.review, 150), the report says LUCKY TIER REVIEW DUE at the top, with "both agree" minus "cagey-backed" in no-loss rate and in
return and their 95% intervals (whole kickoff weeks resampled).

The picks drawn under lucky-picks-v6 (the rows that carry lucky_line_group) are also graded, with the same figures, by
line group ("plus": the backed team's line is +0.25 or above; "other": AH 0 and minus lines) and by draw group
("Tier 1 plus" and so on). Once `graded_plus_picks` plus-line picks are graded (tiers.line_order.review, 150), the
report says LUCKY PLUS-LINE REVIEW DUE at the top, with plus minus other in no-loss rate and in return and their
intervals. Nothing reads any of it to decide and nothing switches automatically.
"""
from __future__ import annotations

from typing import List, Mapping, Optional, Tuple

import pandas as pd

import lucky_picks
from championship_review import NO_LOSS_STATUSES, _rate, figures

KEY = 'lucky_tier_review'
REVIEW_DUE, PLUS_REVIEW_DUE = 'LUCKY TIER REVIEW DUE', 'LUCKY PLUS-LINE REVIEW DUE'
GROUP = 'clv_group'  # the tags the CLV scoreboard groups by: a tuple per row, None without any
OTHERS = "master's other picks"
FIRST, SECOND = lucky_picks.BOTH_AGREE, lucky_picks.CAGEY_BACKED


def _tag(name: str) -> str:
    return f'Lucky: {name}'


def _line_tag(line_group: str) -> str:
    return _tag(f'{line_group} lines')


def tagged(lucky: pd.DataFrame, master: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Copies of the graded Lucky_Picks and master picks with GROUP: a tiered Lucky pick's tier and, since
    lucky-picks-v6, its line group and draw group; a master pick from a run since the first tiered one that is no
    tiered Lucky pick's match, OTHERS; every other row None. The graded frames, and so their files, are unchanged."""
    from performance_tracking import fixture_key, utc
    lucky, master = lucky.copy(), master.copy()
    marks = (('lucky_tier', _tag), ('lucky_line_group', _line_tag), ('lucky_draw_group', _tag))
    tags = [tuple(tag(row[column]) for column, tag in marks if isinstance(row.get(column), str) and row[column])
            for row in lucky.to_dict('records')]
    lucky[GROUP] = pd.Series([t or None for t in tags], index=lucky.index, dtype=object)
    picks = lucky.loc[lucky[GROUP].notna()].to_dict('records')
    starts = [utc(r.get('snapshot_generated_utc')) for r in picks]
    start = min((s for s in starts if s is not None), default=None)
    drawn = {fixture_key(r) for r in picks}

    def other(row: Mapping) -> bool:
        generated = utc(row.get('snapshot_generated_utc'))
        return start is not None and generated is not None and generated >= start and fixture_key(row) not in drawn
    master[GROUP] = pd.Series([(OTHERS,) if other(r) else None for r in master.to_dict('records')],
                              index=master.index, dtype=object)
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


def difference(first: pd.DataFrame, second: pd.DataFrame, column: str,
               names: Tuple[str, str] = (FIRST, SECOND)) -> dict:
    """names[0] minus names[1] in a graded column's mean, with its 95% interval (clv_scoreboard.week_difference)."""
    from clv_scoreboard import week_difference
    both = pd.concat([first.assign(group=names[0]), second.assign(group=names[1])])
    return week_difference(list(both[column]), list(both['week']), list(both['group']), names[1], names[0])


def review(lucky: pd.DataFrame, master: pd.DataFrame, scoreboard: Optional[Mapping] = None,
           config: Optional[Mapping] = None) -> dict:
    """The section's figures from the tagged frames (tagged()) and the week's CLV scoreboard."""
    config = config or lucky_picks.load_config()
    need = int(config['tiers']['review']['graded_picks_per_tier'])
    closes = (scoreboard or {}).get('groups') or {}
    part = lambda frame, name: frame.loc[[name in (tags or ()) for tags in frame[GROUP]]] if len(frame) else frame

    def graded_by(names, tag) -> Tuple[dict, dict]:
        rows = {name: part(lucky, tag(name)) for name in names}
        return rows, {name: {'picks': int(len(found)), **figures(found, ('lucky_score',)),
                             'closing': closes.get(tag(name))} for name, found in rows.items()}
    rows, groups = graded_by(lucky_picks.TIERS, _tag)
    others = part(master, OTHERS)
    groups[OTHERS] = {'picks': int(len(others)), **figures(others, ('ranking_no_loss_probability',)),
                      'closing': closes.get(OTHERS)}
    due = all(groups[name]['graded'] >= need for name in (FIRST, SECOND))
    first, second = _graded(rows[FIRST]), _graded(rows[SECOND])
    differences = {c: difference(first, second, c) for c in ('no_loss', 'profit')} if due else None
    out = {'version': ', '.join(lucky_picks.tiered_versions(config)), 'graded_picks_per_tier': need, 'groups': groups,
           'due': due, 'differences': differences, 'message': _message(groups, need, differences),
           'automatic_production_change': False}
    if config['tiers'].get('line_order'):
        out['plus_lines'] = plus_review(graded_by, config['tiers']['line_order'])
    return out


def plus_review(graded_by, order: Mapping) -> dict:
    """The lucky-picks-v6 picks by line group and draw group, and plus minus other once enough plus picks are graded."""
    need = int(order['review']['graded_plus_picks'])
    names = lucky_picks.LINE_GROUPS
    rows, line_groups = graded_by(names, _line_tag)
    due = line_groups[lucky_picks.PLUS]['graded'] >= need
    plus, other = (_graded(rows[name]) for name in names)
    differences = {c: difference(plus, other, c, names) for c in ('no_loss', 'profit')} if due else None
    plus_n, other_n = (line_groups[name]['graded'] for name in names)
    message = f'{plus_n} graded plus-line and {other_n} graded other-line picks'
    if not due:
        message += f' (review at {need} plus-line picks).'
    elif differences['no_loss']['difference'] is None:
        message += '. No other-line pick is graded, so there is nothing to compare. Nothing switches automatically.'
    else:
        message += f'. Plus minus other: {_differences_text(differences)} Nothing switches automatically.'
    return {'version': order['version'], 'graded_plus_picks': need, 'line_groups': line_groups,
            'draw_groups': graded_by(order[lucky_picks.ORDER], _tag)[1], 'due': due, 'differences': differences,
            'message': message, 'automatic_production_change': False}


def _differences_text(differences: Mapping) -> str:
    def text(d: Mapping, unit: str) -> str:
        interval = ('no interval under three kickoff weeks' if d['low'] is None else
                    f"95% interval {100 * d['low']:+.1f} to {100 * d['high']:+.1f}")
        return f"{100 * d['difference']:+.1f}{unit} ({interval})"
    return (f"no-loss rate {text(differences['no_loss'], ' points')}, return per bet "
            f"{text(differences['profit'], '% of stake')}.")


def _message(groups: Mapping, need: int, differences: Optional[Mapping]) -> str:
    counts = f"{groups[FIRST]['graded']} graded \"{FIRST}\" and {groups[SECOND]['graded']} graded \"{SECOND}\" picks"
    if not differences:
        return f'{counts} (review at {need} each).'
    return f'{counts}. "{FIRST}" minus "{SECOND}": {_differences_text(differences)} Nothing switches automatically.'


def _clv(closing: Optional[Mapping], key: str) -> str:
    block = (closing or {}).get(key) or {}
    if block.get('mean') is None:
        return '—'
    interval = '' if block['low'] is None else f" ({100 * block['low']:+.1f} to {100 * block['high']:+.1f})"
    return f"{100 * block['mean']:+.1f}%{interval}, n={block['n']}"


def _table(first: str, groups: Mapping) -> List[str]:
    out = [f'| {first} | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | '
           'raw CLV | margin-free CLV |', '|---|---|---|---|---|---|---|---|']
    for name, m in groups.items():
        gap = '' if m['gap_points'] is None else f" ({m['gap_points']:+.1f})"
        ret = '—' if m['return_per_bet'] is None else f"{100 * m['return_per_bet']:+.1f}%"
        out.append(f"| {name} | {m['picks']} | {m['graded']} | {_rate(m['no_loss_rate'])} | "
                   f"{_rate(m['predicted_no_loss'])}{gap} | {ret} | {_clv(m['closing'], 'raw_clv')} | "
                   f"{_clv(m['closing'], 'clv')} |")
    return out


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
           + (f'**{REVIEW_DUE}**: ' if info['due'] else '') + info['message'], '', *_table('picks', info['groups'])]
    plus = info.get('plus_lines')
    if plus:
        out += ['',
                f"### Lucky_Picks by line group and draw group ({plus['version']}, since 16 Dec 2026; report only)", '',
                'Picks drawn under this rule only, with the same figures as the tier table. "plus": the backed team\'s '
                'Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order '
                'they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". '
                + (f'**{PLUS_REVIEW_DUE}**: ' if plus['due'] else '') + plus['message'], '',
                *_table('line group', plus['line_groups']), '', *_table('draw group', plus['draw_groups'])]
    return out + ['']


def alert(summary: Mapping) -> List[str]:
    info = summary.get(KEY) or {}
    plus = info.get('plus_lines') or {}
    return [line for name, part in ((REVIEW_DUE, info), (PLUS_REVIEW_DUE, plus)) if part.get('due')
            for line in (f"> **{name}**: {part['message']}", '')]
