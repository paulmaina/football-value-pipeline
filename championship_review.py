"""The Championship's line in the weekly price-edge report (report only; Paul, 14 Dec 2026).

The Championship joined the cagey tier, the research (value) shortlist, the master and Lucky_Picks on 14 Dec 2026 as a
direct release after failing its own gate (championship_config.json `release`; docs/plan.md, Decisions, "Championship
included (14 Dec 2026)"). Each week this module puts its graded picks beside the other leagues' combined figures for
the three lists: graded picks, the no-loss hit rate (won, half won or refunded) against the mean predicted no-loss
the list chose them by, and the flat-stake return per bet at the recorded Pinnacle price. Once the Championship has
`review_after_master_picks` graded master picks (championship_config.json `review`), the report says
CHAMPIONSHIP REVIEW DUE at the top. Nothing reads it to decide and nothing switches automatically: whether the league
stays in the lists is Paul's decision.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, Mapping, Optional

import pandas as pd

CONFIG = Path(__file__).with_name('championship_config.json')
LEAGUE = 'Championship'
REVIEW_DUE = 'CHAMPIONSHIP REVIEW DUE'
NO_LOSS_STATUSES = ('WON', 'HALF_WON', 'REFUNDED')
# The probability each list chose its picks by: the research list its research no-loss (C6S2 where recorded; the
# list's own no-loss column otherwise), the cagey tier its own no-loss (cagey row labels), the master the no-loss it
# ranked by.
PREDICTED = {'cagey tier': ('p_no_loss',), 'research list': ('research_no_loss_probability', 'p_no_loss'),
             'master': ('ranking_no_loss_probability',)}


def settings(path: Optional[Path] = None) -> dict:
    data = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    review = data.get('review') or {}
    threshold = review.get('review_after_master_picks')
    if type(threshold) is not int or threshold < 1:
        raise ValueError('championship_config.json review.review_after_master_picks must be a positive integer')
    return {'league': data['league'], 'review_after_master_picks': threshold}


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


def review(lists: Mapping[str, pd.DataFrame], path: Optional[Path] = None) -> dict:
    """Per list (cagey tier, research list, master): the Championship and every other league combined."""
    config = settings(path)
    league = config['league']
    out = {'league': league, 'review_after_master_picks': config['review_after_master_picks'], 'lists': {}}
    for name, frame in lists.items():
        own = frame.loc[frame['league'].eq(league)] if len(frame) and 'league' in frame else frame.iloc[0:0]
        rest = frame.loc[~frame['league'].eq(league)] if len(frame) and 'league' in frame else frame
        out['lists'][name] = {'championship': figures(own, PREDICTED[name]),
                              'other_leagues': figures(rest, PREDICTED[name])}
    master = out['lists'].get('master', {}).get('championship', {}).get('graded', 0)
    out['master_graded'] = master
    out['due'] = bool(master >= config['review_after_master_picks'])
    out['message'] = (f"{master} graded {league} master picks (review at {config['review_after_master_picks']}): "
                      'whether the league stays in the lists is Paul\'s decision; nothing switches automatically.')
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
           'list chose its picks by, return is flat stake at the recorded Pinnacle price. '
           + (f"**{REVIEW_DUE}**: " if info['due'] else '') + info['message'], '',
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


def alert(summary: Mapping) -> List[str]:
    info = summary.get('championship_review') or {}
    return [f"> **{REVIEW_DUE}**: {info['message']}", ''] if info.get('due') else []

