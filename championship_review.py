"""The Championship's line in the weekly price-edge report (report only; Paul, 14 Dec 2026).

The Championship joined the cagey tier, the research (value) shortlist, the master and Lucky_Picks on 14 Dec 2026 as a
direct release after failing its own gate (championship_config.json `release`; docs/plan.md, Decisions, "Championship
included (14 Dec 2026)"). Each week this module puts its graded picks beside the other leagues' combined figures for
the three lists: graded picks, the no-loss hit rate (won, half won or refunded) against the mean predicted no-loss
the list chose them by, and the flat-stake return per bet at the recorded Pinnacle price. Figures only: whether the
league stays is judged once, by one_time_reviews.py ("championship"), on the master's picks. Nothing reads it to decide
and nothing switches automatically.
"""
from __future__ import annotations

from typing import List, Mapping

import pandas as pd

LEAGUE = 'Championship'
NO_LOSS_STATUSES = ('WON', 'HALF_WON', 'REFUNDED')
# The probability each list chose its picks by: the research list its research no-loss (C6S2 where recorded; the
# list's own no-loss column otherwise), the cagey tier its own no-loss (cagey row labels), the master the no-loss it
# ranked by.
PREDICTED = {'cagey tier': ('p_no_loss',), 'research list': ('research_no_loss_probability', 'p_no_loss'),
             'master': ('ranking_no_loss_probability',)}


def predicted(frame: pd.DataFrame, columns) -> pd.Series:
    out = pd.Series(float('nan'), index=frame.index)
    for column in columns:
        if column in frame:
            out = out.fillna(pd.to_numeric(frame[column], errors='coerce'))
    return out


def figures(frame: pd.DataFrame, columns) -> dict:
    """Graded (settled) picks: the no-loss hit rate, mean predicted no-loss, their gap in points and the flat-stake
    return per bet (unit_profit: one unit at the recorded Pinnacle price)."""
    if not len(frame):
        return {'graded': 0, 'no_loss_rate': None, 'predicted_no_loss': None, 'gap_points': None,
                'return_per_bet': None}
    profit = pd.to_numeric(frame.get('unit_profit', pd.Series(index=frame.index, dtype=float)), errors='coerce')
    settled = frame.loc[profit.notna() & frame.get('result_status', pd.Series(index=frame.index)).notna()]
    if not len(settled):
        return {'graded': 0, 'no_loss_rate': None, 'predicted_no_loss': None, 'gap_points': None,
                'return_per_bet': None}
    hit = float(settled.result_status.isin(NO_LOSS_STATUSES).mean())
    p = predicted(settled, columns).dropna()
    mean_p = float(p.mean()) if len(p) else None
    return {'graded': int(len(settled)), 'no_loss_rate': hit, 'predicted_no_loss': mean_p,
            'gap_points': 100 * (hit - mean_p) if mean_p is not None else None,
            'return_per_bet': float(profit.loc[settled.index].mean())}


def review(lists: Mapping[str, pd.DataFrame]) -> dict:
    """Per list (cagey tier, research list, master): the Championship and every other league combined."""
    out = {'league': LEAGUE, 'lists': {}}
    for name, frame in lists.items():
        own = frame.loc[frame['league'].eq(LEAGUE)] if len(frame) and 'league' in frame else frame.iloc[0:0]
        rest = frame.loc[~frame['league'].eq(LEAGUE)] if len(frame) and 'league' in frame else frame
        out['lists'][name] = {'championship': figures(own, PREDICTED[name]),
                              'other_leagues': figures(rest, PREDICTED[name])}
    return out


def _rate(v) -> str:
    return '—' if v is None else f'{100 * v:.1f}%'


def lines(summary: Mapping) -> List[str]:
    info = summary.get('championship_review')
    if not info:
        return []
    out = [f"## {info['league']} (included since 14 Dec 2026; report only)", '',
           f"The {info['league']} joined the lists on the same terms as every domestic league after failing its own "
           'gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each '
           'list chose its picks by, return is flat stake at the recorded Pinnacle price. Whether the league stays is '
           'judged once, in "One-time reviews" above.', '',
           '| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |',
           '|---|---|---|---|---|---|---|']
    for name, part in info['lists'].items():
        for label, key in ((info['league'], 'championship'), ('other leagues', 'other_leagues')):
            m = part[key]
            gap = '—' if m['gap_points'] is None else f"{m['gap_points']:+.1f}"
            ret = '—' if m['return_per_bet'] is None else f"{m['return_per_bet']:+.3f}"
            out.append(f"| {name} | {label} | {m['graded']} | {_rate(m['no_loss_rate'])} | "
                       f"{_rate(m['predicted_no_loss'])} | {gap} | {ret} |")
    return out + ['']
