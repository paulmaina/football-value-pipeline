"""Research fills under the master's research-fill floor (Paul, 15 Dec 2026; docs/plan.md Decisions, "Master fill
policy (b)"), report only: a section of the weekly price-edge report.

The master's graded picks (price_edge_tracking: master_shortlist_picks.csv) made under the floor, i.e. the rows that
carry master_reconciliation.RESEARCH_FILL_COLUMN (runs from the release; earlier runs never do), split by source:
research fills (nominated by the research list and not by the cagey tier) and cagey picks. For each: picks, graded
picks, the no-loss hit rate against the no-loss the master ranked them by (the market no-loss: the cagey tier's, or
Pinnacle's margin-free), for research fills also against the research list's own no-loss, and the flat-stake return
per bet at the recorded Pinnacle price. Nothing reads it to decide; rolling the floor back is
master_shortlist_config.json research_fill.min_market_no_loss null.
"""
from __future__ import annotations

from typing import List, Mapping

import pandas as pd

import master_reconciliation as mr
from championship_review import figures

KEY = 'research_fill_review'
MARKET = ('ranking_no_loss_probability',)
RESEARCH = ('research_no_loss_probability',)


def under_floor(master: pd.DataFrame) -> pd.DataFrame:
    """The master picks made under the research-fill floor (their rows record it)."""
    if not len(master) or mr.RESEARCH_FILL_COLUMN not in master:
        return master.iloc[0:0]
    return master.loc[pd.to_numeric(master[mr.RESEARCH_FILL_COLUMN], errors='coerce').notna()]


def review(master: pd.DataFrame) -> dict:
    picks = under_floor(master)
    records = picks.astype(object).where(picks.notna(), None).to_dict('records')
    research = pd.Series([mr.research_only(r) for r in records], index=picks.index, dtype=bool)
    floors = sorted({float(v) for v in pd.to_numeric(picks.get(mr.RESEARCH_FILL_COLUMN, pd.Series(dtype=float)),
                                                      errors='coerce').dropna()})
    fills, cagey = picks.loc[research], picks.loc[~research]
    return {'floors': floors, 'picks': int(len(picks)),
            'research_fills': {'picks': int(len(fills)), **figures(fills, MARKET),
                               'research': figures(fills, RESEARCH)},
            'cagey_picks': {'picks': int(len(cagey)), **figures(cagey, MARKET)}}


def _rate(v) -> str:
    return '—' if v is None else f'{100 * v:.1f}%'


def _row(label: str, m: Mapping, research: Mapping = None) -> str:
    gap = lambda x: '—' if x is None else f'{x:+.1f}'
    ret = '—' if m['return_per_bet'] is None else f"{m['return_per_bet']:+.3f}"
    own = '' if research is None else (f"{_rate(research['predicted_no_loss'])} ({gap(research['gap_points'])})")
    return (f"| {label} | {m['picks']} | {m['graded']} | {_rate(m['no_loss_rate'])} | "
            f"{_rate(m['predicted_no_loss'])} ({gap(m['gap_points'])}) | {own or '—'} | {ret} |")


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info:
        return []
    floors = ', '.join(f'{f:.2f}' for f in info['floors']) or '0.75'
    return ['## Master research fills under the floor (since 15 Dec 2026; report only)', '',
            f"Research may fill a master slot only when the market no-loss on that line is at least {floors} "
            '(master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, '
            'research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey '
            "tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); "
            'return is flat stake at the recorded Pinnacle price. Nothing switches automatically.', '',
            '| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | '
            'return per bet |', '|---|---|---|---|---|---|---|',
            _row('research fills', info['research_fills'], info['research_fills']['research']),
            _row('cagey picks', info['cagey_picks']), '']
