"""The readable master shortlist since live "previous" (Paul, 28 Nov 2026): one set of columns, in one order, for
readable/master_shortlist_readable.csv, the report's master table and the workbook's "Master shortlist" tab.

Display only: it reads the ranked picks (SHORTLISTED rows) of the raw master_shortlist.csv and never selects, ranks
or recomputes anything. Grading, tracking and closing-line value read the raw file, which keeps every column.

"Research disagreement" is one short line for every pick whose research and cagey no-loss differ by 4+ points (the
`gap_check` label, since 21 Dec 2026); for picks the research view strongly disputes (the `inspection_flag` label) it
folds in the eight inspection columns' driver, and the full detail stays in the report's "For inspection" section.

"Heads-up" (since 30 Nov 2026; master_heads_up.py) is the raw `heads_up` cell: the verdict (RED FLAG, GREEN, MIXED or
No flags), each pre-kickoff fact for (+) or against (-) the pick, then neutral context. Blank for runs recorded before
it; its detailed fact columns stay in the raw file and the graded picks only.
"""
from __future__ import annotations

from typing import Any, Callable, List, Mapping, Optional

import pandas as pd

COLUMNS = ['Rank', 'Tier (safe / fill / risky fill)', 'Kickoff (UTC)', 'League', 'Home', 'Away', 'Market to bet',
           'Price', 'Chance of profit', 'Cagey no-loss', 'Pinnacle no-loss', 'Research no-loss', 'Heads-up',
           'Research gap (points)', 'Market price (fair / below fair)', 'Labels', 'On value shortlist',
           'On cagey tier', 'Offered quote (UTC)', 'Research disagreement']
# (readable column, raw column, kind): kinds are 'int', 'text', 'time', 'odds', 'pct', 'points', 'yes'; the last
# column is built by research_disagreement().
FIELDS = [('Rank', 'new_master_rank', 'int'), ('Tier (safe / fill / risky fill)', 'new_master_tier', 'text'),
          ('Kickoff (UTC)', 'kickoff_utc', 'time'), ('League', 'league', 'text'), ('Home', 'home_team', 'text'),
          ('Away', 'away_team', 'text'), ('Market to bet', 'market_to_bet', 'text'),
          ('Price', 'offered_decimal_odds', 'odds'), ('Chance of profit', 'ranking_profit_probability', 'pct'),
          ('Cagey no-loss', 'cagey_no_loss_probability', 'pct'),
          ('Pinnacle no-loss', 'pinnacle_no_loss_probability', 'pct'),
          ('Research no-loss', 'research_no_loss_probability', 'pct'),
          ('Heads-up', 'heads_up', 'text'),
          ('Research gap (points)', 'gap_points', 'points'),
          ('Market price (fair / below fair)', 'market_price', 'text'), ('Labels', 'new_master_labels', 'text'),
          ('On value shortlist', 'in_value_shortlist', 'yes'), ('On cagey tier', 'in_cagey_tier', 'yes'),
          ('Offered quote (UTC)', 'offered_last_update_utc', 'time'),
          ('Research disagreement', None, 'text')]
assert [name for name, _, _ in FIELDS] == COLUMNS


def _missing(value: Any) -> bool:
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _number(value: Any) -> Optional[float]:
    if _missing(value) or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _flagged(value: Any) -> bool:
    return value is True or str(value).strip().lower() in ('true', '1', 'yes')


def ranked(raw: Optional[pd.DataFrame]) -> pd.DataFrame:
    """The raw file's ranked picks (SHORTLISTED), best first."""
    if raw is None or 'new_master_decision' not in raw.columns:
        return pd.DataFrame(columns=list(raw.columns) if raw is not None else [])
    picks = raw.loc[raw.new_master_decision.astype(str).eq('SHORTLISTED')].copy()
    picks['_rank'] = pd.to_numeric(picks.new_master_rank, errors='coerce')
    return picks.sort_values('_rank', kind='stable').drop(columns='_rank')


# The master's gap labels (master_reconciliation_config.json "gap"): research 4+ points below or above the cagey tier.
DISAGREE = {'research_more_pessimistic': 'research is less sure this bet avoids a loss',
            'research_too_optimistic': 'research is more sure this bet avoids a loss'}


def research_disagreement(row: Mapping) -> str:
    """One short line for a pick whose research view disagrees with the cagey tier by 4+ points (the master's
    gap_check label; Paul, 21 Dec 2026: the column was blank on nearly every pick while it waited for the strong
    `inspection_flag`, research 8+ points below and cagey no-loss 85%+, which the 1.20 to 1.50 prices rarely allow);
    blank where the two agree or a view is missing.

    The no-loss chances and gap, then for a flagged pick what drives the dispute (the first clause of
    inspection_driver: the team and the expected goals of each view), or why the detail is unavailable."""
    flagged = _flagged(row.get('inspection_flag'))
    label = DISAGREE.get(str(row.get('gap_check') or ''))
    if not flagged and label is None:
        return ''
    research, cagey = _number(row.get('research_no_loss_probability')), _number(row.get('cagey_no_loss_probability'))
    gap = _number(row.get('gap_points'))
    parts = []
    if research is not None and cagey is not None:
        parts.append(f"research {research:.0%} vs cagey {cagey:.0%} no-loss"
                     + (f" ({gap:+.1f} points)" if gap is not None else ''))
    if not flagged:
        return '; '.join([*parts, label])
    driver = '' if _missing(row.get('inspection_driver')) else str(row.get('inspection_driver')).split(';')[0].strip()
    summary = '' if _missing(row.get('inspection_summary')) else str(row.get('inspection_summary')).strip()
    if driver:
        parts.append(driver)
    elif summary.startswith('details unavailable'):
        parts.append(summary)
    return '; '.join(parts) or 'research strongly disagrees (details not recorded)'


def values(row: Mapping, render: Callable[[str, Any], Any]) -> List[Any]:
    """One pick's cells in COLUMNS order; `render(kind, raw value)` formats each cell for its destination."""
    out = []
    for _, column, kind in FIELDS:
        out.append(render(kind, research_disagreement(row) if column is None else row.get(column)))
    return out


def csv_cell(kind: str, value: Any) -> Any:
    """The readable CSV's text: percentages 'xx.x%', prices to 2 decimals, gaps signed, yes/no, blank when absent."""
    if kind == 'yes':
        return 'yes' if _flagged(value) else 'no'
    if kind == 'int':
        number = _number(value)
        return '' if number is None else int(number)
    if kind in ('pct', 'odds', 'points'):
        number = _number(value)
        if number is None:
            return ''
        return f"{100 * number:.1f}%" if kind == 'pct' else f"{number:.2f}" if kind == 'odds' else f"{number:+.1f}"
    return '' if _missing(value) else str(value)


def frame(raw: Optional[pd.DataFrame]) -> pd.DataFrame:
    """The readable master: the ranked picks in COLUMNS (text cells, as the CSV holds them)."""
    rows = [values(r, csv_cell) for r in ranked(raw).to_dict('records')]
    return pd.DataFrame(rows, columns=COLUMNS)
