"""Lucky_Picks by tier, line group and draw group in the weekly price-edge report (Paul, 15 and 16 Dec 2026;
docs/plan.md Decisions, "Lucky_Picks: research agreement tiers" and "Lucky_Picks: plus lines first"), report only.

The graded Lucky picks of runs drawn under lucky-picks-v4 to v8 (the rows that carry lucky_tier; earlier runs never do;
the tiers are the same under all five, so their picks are graded together; since v7 each Lucky set's frozen picks),
per tier ("both agree",
"cagey-backed", "research fill"), beside the master's other picks since the first such run: graded picks, the no-loss
hit rate (won, half won or refunded) against the predicted no-loss (the pick's score; the master's: the no-loss it
ranked by), the flat-stake return per bet at the recorded Pinnacle price, and raw and margin-free closing-line value
from the CLV scoreboard (clv_scoreboard `groups`).

Once "both agree" and "cagey-backed" each have `graded_picks_per_tier` graded picks (lucky_picks_config.json
tiers.review, 150), the report says LUCKY TIER REVIEW DUE at the top, with "both agree" minus "cagey-backed" in
no-loss rate and in return and their 95% intervals (whole kickoff weeks resampled).

The picks drawn under lucky-picks-v6 or v7 (the rows that carry lucky_line_group) are also graded, with the same
figures, by line group ("plus": the backed team's line is +0.25 or above; "other": AH 0 and minus lines) and by
draw group ("Tier 1 plus" and so on). Beside them stand the master's graded Asian handicap picks by line group, with 95%
intervals, in two tables: picks of runs generated since the change (tiers.line_order.review.change_utc), and all of them,
labelled "includes the picks the rule was chosen on" (earlier masters' home win, away win, 1X and X2 picks are in neither group).
The master is not chosen by line group, so its new picks decide when the review is due: once they number
`graded_master_picks_per_group` (150) graded in each group, the report says LUCKY PLUS-LINE REVIEW DUE at the top, with
their plus minus other in no-loss rate and in return and the intervals. The all-history table never triggers it.
Nothing reads any of it to decide and nothing switches automatically.

lucky-picks-v11 (Paul, 20 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: research-confirmed picks first"): the picks
drawn under it are also graded in two groups of their own, "research-confirmed" (its "Research-backed" draw group:
research 0 to 4 points above the cagey tier) and its other draw groups, with lost bets and return per bet, so the band
can be judged apart from v9 and v10's "Research-backed" (the master's both_agree), which the draw-group table mixes in.
lucky-picks-v12 (Paul, 20 Dec 2026; "Lucky_Picks: both agree, then research-confirmed") gets its own table the same
way: its "Research-backed" group (the master's both_agree), its "Research-confirmed" group (the rest of the band) and
its other draw groups.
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
ALL_HISTORY = 'includes the picks the rule was chosen on'
FIRST, SECOND = lucky_picks.BOTH_AGREE, lucky_picks.CAGEY_BACKED
CONFIRMED_GROUPS = ('Lucky v11: research-confirmed', 'Lucky v11: other draw groups')  # lucky-picks-v11's own table
TIERED_GROUPS = ('Lucky v12: both agree', 'Lucky v12: other research-confirmed',
                 'Lucky v12: other draw groups')  # lucky-picks-v12's own table


def _tag(name: str) -> str:
    return f'Lucky: {name}'


def _line_tag(line_group: str) -> str:
    return _tag(f'{line_group} lines')


def _master_tag(line_group: str) -> str:
    return f'master: {line_group} lines'


def _new_tag(line_group: str) -> str:
    return f'master since the change: {line_group} lines'


def _change_utc(config: Mapping):
    """When the plus-line rule took over: only master picks of runs generated from then on count towards its review."""
    from performance_tracking import utc
    return utc(((config['tiers'].get('line_order') or {}).get('review') or {}).get('change_utc'))


def _confirmed_version(config: Mapping) -> Optional[str]:
    """The rule whose "Research-backed" group is the research-confirmed band (lucky-picks-v11), if the config has it."""
    return (config['tiers'].get('research_confirmed') or {}).get('version')


def _tiered_version(config: Mapping) -> Optional[str]:
    """The rule that draws both_agree first, then the rest of the band (lucky-picks-v12), if the config has it."""
    return (config['tiers'].get('research_tiered') or {}).get('version')


def tiered_tag(row: Mapping, version: Optional[str]) -> Optional[str]:
    """A Lucky pick drawn under `version` (lucky-picks-v12): its TIERED_GROUPS name by the group it was drawn in;
    None for any other pick."""
    if version is None or row.get('lucky_version') != version or not isinstance(row.get('lucky_draw_group'), str):
        return None
    return {lucky_picks.RESEARCH_BACKED: TIERED_GROUPS[0],
            lucky_picks.RESEARCH_CONFIRMED: TIERED_GROUPS[1]}.get(row['lucky_draw_group'], TIERED_GROUPS[2])


def confirmed_tag(row: Mapping, version: Optional[str]) -> Optional[str]:
    """A Lucky pick drawn under `version` (lucky-picks-v11): CONFIRMED_GROUPS[0] when it was drawn as
    "Research-backed", else CONFIRMED_GROUPS[1]; None for any other pick."""
    if version is None or row.get('lucky_version') != version or not isinstance(row.get('lucky_draw_group'), str):
        return None
    return CONFIRMED_GROUPS[0] if row['lucky_draw_group'] == lucky_picks.RESEARCH_BACKED else CONFIRMED_GROUPS[1]


def tagged(lucky: pd.DataFrame, master: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Copies of the graded Lucky_Picks and master picks with GROUP: a tiered Lucky pick's tier and, since lucky-
    picks-v6, its line group and draw group; an Asian handicap master pick's line group, once more when its run was
    generated since the plus-line change, and OTHERS for a master pick from a run since the first tiered one that is no
    tiered Lucky pick's match; every other row None. The graded frames, and so their files, are unchanged."""
    from performance_tracking import fixture_key, utc
    lucky, master = lucky.copy(), master.copy()
    marks = (('lucky_tier', _tag), ('lucky_line_group', _line_tag), ('lucky_draw_group', _tag))
    config = lucky_picks.load_config()
    version, tiered_ = _confirmed_version(config), _tiered_version(config)
    tags = [tuple(tag(row[column]) for column, tag in marks if isinstance(row.get(column), str) and row[column])
            + tuple(t for t in (confirmed_tag(row, version), tiered_tag(row, tiered_)) if t)
            for row in lucky.to_dict('records')]
    lucky[GROUP] = pd.Series([t or None for t in tags], index=lucky.index, dtype=object)
    picks = lucky.loc[lucky[GROUP].notna()].to_dict('records')
    starts = [utc(r.get('snapshot_generated_utc')) for r in picks]
    start = min((s for s in starts if s is not None), default=None)
    drawn = {fixture_key(r) for r in picks}

    def other(row: Mapping) -> bool:
        generated = utc(row.get('snapshot_generated_utc'))
        return start is not None and generated is not None and generated >= start and fixture_key(row) not in drawn

    change = _change_utc(lucky_picks.load_config())

    def master_tags(row: Mapping) -> Optional[tuple]:
        line, generated = lucky_picks.line_group(row), utc(row.get('snapshot_generated_utc'))
        new = line and change is not None and generated is not None and generated >= change
        return (((_master_tag(line),) if line else ()) + ((_new_tag(line),) if new else ())
                + ((OTHERS,) if other(row) else ())) or None
    master[GROUP] = pd.Series([master_tags(r) for r in master.to_dict('records')], index=master.index, dtype=object)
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
        order = config['tiers']['line_order']
        split = lambda tag: {name: (part(master, tag(name)), closes.get(tag(name))) for name in lucky_picks.LINE_GROUPS}
        out['plus_lines'] = {'version': order['version'],
                             'line_groups': graded_by(lucky_picks.LINE_GROUPS, _line_tag)[1],
                             # lucky-picks-v9's draw order adds "Research-backed" and "Fill" to v6's groups
                             'draw_groups': graded_by((config['tiers'].get('safety') or order)[lucky_picks.ORDER],
                                                      _tag)[1],
                             **plus_review(split(_new_tag), split(_master_tag), order)}
    def with_lost(names) -> dict:
        found = {name: part(lucky, name) for name in names}
        return {name: {'picks': int(len(rows_)), 'lost': int((_graded(rows_)['no_loss'] == 0).sum()),
                       **figures(rows_, ('lucky_score',)), 'closing': closes.get(name)} for name, rows_ in found.items()}
    version = _confirmed_version(config)
    if version:  # lucky-picks-v11 (20 Dec 2026): the research-confirmed group apart, with lost bets
        out['research_confirmed'] = {'version': version, 'groups': with_lost(CONFIRMED_GROUPS)}
    tiered_ = _tiered_version(config)
    if tiered_:  # lucky-picks-v12 (20 Dec 2026): both agree, the rest of the band and the other groups apart
        out['research_tiered'] = {'version': tiered_, 'groups': with_lost(TIERED_GROUPS)}
    return out


def _master_groups(rows: Mapping) -> dict:
    """Per line group of `rows` (name -> (picks, closing figures)): the master's figures with 95% intervals."""
    from clv_scoreboard import mean_block
    out = {}
    for name, (found, closing) in rows.items():
        graded = _graded(found)
        out[name] = {'picks': int(len(found)), **figures(found, ('ranking_no_loss_probability',)),
                     'no_loss': mean_block(list(graded['no_loss']), list(graded['week'])),
                     'return': mean_block(list(graded['profit']), list(graded['week'])), 'closing': closing}
    return out


def plus_review(new: Mapping, every: Mapping, order: Mapping) -> dict:
    """The master's picks by line group, those of runs since the change (`new`) and all of them (`every`), and plus
    minus other over the new picks once each group has enough of them graded. `every` never triggers the review."""
    from performance_tracking import utc
    need, change = int(order['review']['graded_master_picks_per_group']), utc(order['review']['change_utc'])
    groups, names = _master_groups(new), lucky_picks.LINE_GROUPS
    plus, other = (groups[name]['graded'] for name in names)
    due = plus >= need and other >= need
    differences = ({c: difference(*(_graded(new[name][0]) for name in names), c, names) for c in ('no_loss', 'profit')}
                   if due else None)
    message = (f'The master has {plus} graded plus-line and {other} graded other-line picks from runs since '
               f'{change:%d %b %Y}')
    message += (f'. Plus minus other: {_differences_text(differences)} Nothing switches automatically.' if due else
                f' (review at {need} in each group).')
    return {'graded_master_picks_per_group': need, 'change_utc': change.isoformat(), 'master_line_groups': groups,
            'master_line_groups_all': _master_groups(every), 'due': due, 'differences': differences,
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


def _spread(block: Mapping) -> str:
    return '' if block['low'] is None else f" ({100 * block['low']:+.1f} to {100 * block['high']:+.1f})"


def _clv(closing: Optional[Mapping], key: str) -> str:
    block = (closing or {}).get(key) or {}
    if block.get('mean') is None:
        return '—'
    return f"{100 * block['mean']:+.1f}%{_spread(block)}, n={block['n']}"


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


def _master_table(label: str, groups: Mapping) -> List[str]:
    out = [f'| {label} | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | '
           'return per bet (95% interval) | raw CLV (95% interval) |', '|---|---|---|---|---|---|---|']
    for name, m in groups.items():
        rate, ret = m['no_loss'], m['return']
        spread = '' if rate['low'] is None else f" ({100 * rate['low']:.1f} to {100 * rate['high']:.1f})"
        gap = '' if m['gap_points'] is None else f" ({m['gap_points']:+.1f})"
        mean = '—' if ret['mean'] is None else f"{100 * ret['mean']:+.1f}%{_spread(ret)}"
        out.append(f"| {name} | {m['picks']} | {m['graded']} | {_rate(rate['mean'])}{spread} | "
                   f"{_rate(m['predicted_no_loss'])}{gap} | {mean} | {_clv(m['closing'], 'raw_clv')} |")
    return out


def _lost_table(groups: Mapping) -> List[str]:
    out = ['| group | drawn | graded | lost | no-loss hit rate | predicted no-loss | return per bet |',
           '|---|---|---|---|---|---|---|']
    for name, m in groups.items():
        ret = '—' if m['return_per_bet'] is None else f"{100 * m['return_per_bet']:+.1f}%"
        out.append(f"| {name} | {m['picks']} | {m['graded']} | {m['lost']} | {_rate(m['no_loss_rate'])} | "
                   f"{_rate(m['predicted_no_loss'])} | {ret} |")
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
                'The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), '
                'with the same figures as the tier table. The '
                "master's Asian handicap picks are not chosen by line group, so those from runs since the change decide "
                f'when the review is due; the second master table {ALL_HISTORY} and never triggers it (intervals: whole '
                'kickoff weeks resampled). "plus": the backed team\'s '
                'Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order '
                'they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". '
                + (f'**{PLUS_REVIEW_DUE}**: ' if plus['due'] else '') + plus['message'], '',
                *_table('Lucky line group', plus['line_groups']), '',
                *_master_table(f"master's picks since {plus['change_utc'][:10]}", plus['master_line_groups']), '',
                *_master_table(f"master's picks, all history ({ALL_HISTORY})", plus['master_line_groups_all']),
                '', *_table('Lucky draw group', plus['draw_groups'])]
    confirmed = info.get('research_confirmed')
    if confirmed:
        out += ['', f"### Lucky_Picks research-confirmed group ({confirmed['version']}, since 20 Dec 2026; report only)",
                '', 'Picks drawn under this rule only. "research-confirmed": its "Research-backed" draw group, where '
                "the research no-loss is more than 0 and less than 4 points above the cagey tier's on the same line; "
                'the other row is every other draw group of the same rule. Lost: lost or half lost. The draw-group '
                "table above mixes this group with the earlier rules' \"Research-backed\" (research and the cagey tier "
                'agree); this one does not. The band rests mostly on picks from before A2 became the research model '
                '(15 Dec 2026), so this is where to see whether it holds.', '', *_lost_table(confirmed['groups'])]
    tiered = info.get('research_tiered')
    if tiered:
        out += ['', f"### Lucky_Picks both agree, then research-confirmed ({tiered['version']}, since 20 Dec 2026; "
                'report only)', '', 'Picks drawn under this rule only. "both agree": its "Research-backed" draw group '
                "(the master's both_agree), drawn first; \"other research-confirmed\": the rest of the band (research "
                "more than 0 and less than 4 points above the cagey tier's), drawn second; the last row is every other "
                'draw group of the same rule. Lost: lost or half lost.', '', *_lost_table(tiered['groups'])]
    return out + ['']


def alert(summary: Mapping) -> List[str]:
    info = summary.get(KEY) or {}
    plus = info.get('plus_lines') or {}
    return [line for name, part in ((REVIEW_DUE, info), (PLUS_REVIEW_DUE, plus)) if part.get('due')
            for line in (f"> **{name}**: {part['message']}", '')]
