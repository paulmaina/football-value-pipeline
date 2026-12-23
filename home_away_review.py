"""Home against away picks in the weekly price-edge report (Paul, 19 Dec 2026; docs/plan.md Decisions, "Home
preference"), report only.

Paul wants home-side Asian handicap picks preferred over away-side ones when they are within 2 points of no-loss
(master_shortlist_config.json home_preference, lucky-picks-v8). Venue is already priced in the market no-loss the lists
rank by, and in the graded picks of 3 Nov to 18 Dec 2026 away plus lines did no worse than home ones, so this section
shows whether the preference helps: the graded Asian handicap picks of the master and of Lucky_Picks by the side they
back, home or away, overall and on plus lines (the backed team's line +0.25 or above), with the graded picks, the
no-loss hit rate (won, half won or refunded) and its 95% interval, the predicted no-loss (the master's: the no-loss it
ranked by; Lucky's: the pick's score, else that of its master row before the scores of lucky-picks-v4), and the flat-stake return per bet at the recorded Pinnacle price and its 95%
interval, then home minus away in no-loss rate and return with their intervals (whole kickoff weeks resampled).

The master's picks are shown twice: those of runs made under the home preference (rows that record
new_master_home_preference) and all of them. Lucky's picks are shown once, every graded Asian handicap pick, with the
picks drawn under lucky-picks-v8 counted beside them. Nothing reads any of it to decide and nothing switches
automatically.
"""
from __future__ import annotations

from typing import List, Mapping, Optional

import pandas as pd

import lucky_picks
import lucky_review
from championship_review import _rate, figures
from week_intervals import MIN_INTERVAL_WEEKS

KEY = 'home_away_review'
SIDES = ('home', 'away')
PLUS = lucky_picks.PLUS


def _sides(frame: pd.DataFrame) -> pd.DataFrame:
    """`frame`'s Asian handicap rows with `_side` (home or away) and `_line` (plus or other); other rows dropped."""
    if not len(frame) or 'market' not in frame:
        return pd.DataFrame(columns=[*frame.columns, '_side', '_line'])
    rows = frame.to_dict('records')
    out = frame.assign(_side=[lucky_picks.backed_side(r) for r in rows], _line=[lucky_picks.line_group(r) for r in rows])
    return out.loc[out['_side'].isin(SIDES)]


def _block(frame: pd.DataFrame, predicted: tuple) -> dict:
    from clv_scoreboard import mean_block
    graded = lucky_review._graded(frame)
    return {'picks': int(len(frame)), **figures(frame, predicted),
            'no_loss': mean_block(list(graded['no_loss']), list(graded['week'])),
            'return': mean_block(list(graded['profit']), list(graded['week']))}


def compare(frame: pd.DataFrame, predicted: tuple) -> dict:
    """Home and away, overall and on plus lines, and home minus away (no-loss rate and return) over all of them."""
    rows = _sides(frame)
    parts = {side: rows.loc[rows['_side'].eq(side)] for side in SIDES}
    groups = {side: _block(parts[side], predicted) for side in SIDES}
    groups.update({f'{side} plus lines': _block(parts[side].loc[parts[side]['_line'].eq(PLUS)], predicted)
                   for side in SIDES})
    home, away = (lucky_review._graded(parts[side]) for side in SIDES)
    differences = {c: lucky_review.difference(home, away, c, SIDES) for c in ('no_loss', 'profit')}
    return {'groups': groups, 'home_minus_away': differences}


def review(lucky: pd.DataFrame, master: pd.DataFrame, config: Optional[Mapping] = None) -> dict:
    """The section's figures from the graded Lucky_Picks and master picks (price_edge_tracking)."""
    import master_reconciliation as mr
    config = config or lucky_picks.load_config()
    since = (master.loc[pd.notna(master[mr.HOME_PREFERENCE_COLUMN])]
             if len(master) and mr.HOME_PREFERENCE_COLUMN in master else master.iloc[0:0])
    v8 = ((config['tiers'].get('home_preference') or {}).get('version')
          if config.get('tiers') else None)
    under = (lucky.loc[lucky['lucky_version'].eq(v8)] if v8 and len(lucky) and 'lucky_version' in lucky
             else lucky.iloc[0:0])
    ranked, scored = ('ranking_no_loss_probability',), ('lucky_score', 'ranking_no_loss_probability')
    return {'master_since_preference': compare(since, ranked),
            'master_all': compare(master, ranked),
            'lucky_all': compare(lucky, scored),
            'lucky_v8_picks': int(len(_sides(under))), 'lucky_v8_version': v8,
            'automatic_production_change': False}


def _interval(block: Mapping, signed: bool = False) -> str:
    if block['low'] is None:
        return ''
    form = '{:+.1f}' if signed else '{:.1f}'
    return f" ({form.format(100 * block['low'])} to {form.format(100 * block['high'])})"


def _table(label: str, info: Mapping) -> List[str]:
    out = [f'| {label} | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | '
           'return per bet (95% interval) |', '|---|---|---|---|---|---|']
    for name, m in info['groups'].items():
        rate, ret = m['no_loss'], m['return']
        gap = '' if m['gap_points'] is None else f" ({m['gap_points']:+.1f})"
        mean = '—' if ret['mean'] is None else f"{100 * ret['mean']:+.1f}%{_interval(ret, True)}"
        out.append(f"| {name} | {m['picks']} | {m['graded']} | {_rate(rate['mean'])}{_interval(rate)} | "
                   f"{_rate(m['predicted_no_loss'])}{gap} | {mean} |")
    d = info['home_minus_away']
    if d['no_loss']['difference'] is not None:
        out += ['', f"Home minus away: {lucky_review._differences_text(d)}"]
    return out


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info:
        return []
    v8 = (f" {info['lucky_v8_picks']} of Lucky's picks were drawn under {info['lucky_v8_version']}."
          if info.get('lucky_v8_version') else '')
    return ['### Home against away picks (since 19 Dec 2026; report only)', '',
            'Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the '
            "backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; "
            'return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks, from '
            f'{MIN_INTERVAL_WEEKS} weeks. The first '
            'master table holds only runs made under the home preference, the second every graded master pick.' + v8,
            '', *_table("master's picks under the home preference", info['master_since_preference']), '',
            *_table("master's picks, all history", info['master_all']), '',
            *_table("Lucky's picks, all history", info['lucky_all']), '']
