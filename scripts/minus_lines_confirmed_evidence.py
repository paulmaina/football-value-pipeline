"""The graded evidence behind two direct changes of 20 Dec 2026 (Paul; docs/plan.md Decisions, "Minus quarter and half
lines left out" and "Lucky_Picks: research-confirmed picks first"): report only, so the figures can be rerun.

It reads the weekly review's graded files as committed (football_output_v2/performance/price_edge_v27): the master's
picks (master_shortlist_picks.csv), the cagey tier's (cagey_tier_picks.csv) and the value list's (picks.csv). Asian
handicap picks at odds up to 1.50 only, every graded kickoff in each file (the master's from 20 Nov 2026, the two
lists' from early Nov). Early = kickoff before 2 Dec 2026, late = from 2 Dec. Lost = a negative unit profit (LOST or HALF_LOST). Nothing reads this to decide.

    python scripts/minus_lines_confirmed_evidence.py --output evaluation/minus_lines_confirmed
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Callable, Dict, List, Mapping

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GRADED = ROOT / 'football_output_v2' / 'performance' / 'price_edge_v27'
FILES = {'master': 'master_shortlist_picks.csv', 'cagey tier': 'cagey_tier_picks.csv', 'value list': 'picks.csv'}
SPLIT, MAX_ODDS = '2026-12-02', 1.5
BAND = (0.0, 4.0)  # lucky-picks-v11: research more than 0 and less than 4 points above the cagey tier


def graded(name: str) -> pd.DataFrame:
    frame = pd.read_csv(GRADED / FILES[name], low_memory=False)
    frame = frame.loc[frame.result_status.notna() & frame.market.astype(str).str.startswith('Asian Handicap ')].copy()
    frame['odds'] = pd.to_numeric(frame.offered_decimal_odds, errors='coerce')
    frame['profit'] = pd.to_numeric(frame.unit_profit, errors='coerce')
    frame['line'] = pd.to_numeric(frame.market.astype(str).str.split().str[-1], errors='coerce')
    frame = frame.loc[frame.odds.le(MAX_ODDS) & frame.profit.notna()]
    frame['period'] = frame.kickoff_utc.astype(str).lt(SPLIT).map({True: 'early', False: 'late'})
    return frame


def minus_split(frame: pd.DataFrame) -> pd.Series:
    """Backed-side Asian handicap lines below zero that are not whole numbers (-0.25, -0.5, -0.75, -1.25 ...)."""
    return frame.line.lt(0) & frame.line.mod(1).ne(0)


def confirmed(frame: pd.DataFrame) -> pd.Series:
    """The master's gap_points (research no-loss minus the cagey tier's, in points) inside BAND; the cagey tier's own
    file has no gap_points, so it is worked out from its research distribution (win + half win + push)."""
    if 'gap_points' in frame:
        gap = pd.to_numeric(frame.gap_points, errors='coerce')
    else:
        research = sum(pd.to_numeric(frame[c], errors='coerce')
                       for c in ('research_p_win', 'research_p_half_win', 'research_p_push'))
        gap = 100 * (research - pd.to_numeric(frame.cagey_no_loss_probability, errors='coerce'))
    return gap.gt(BAND[0]) & gap.lt(BAND[1])


def both_agree(frame: pd.DataFrame) -> pd.Series:
    """The master's both_agree (lucky-picks-v12's "Research-backed" group)."""
    return frame.both_agree.astype(str).str.lower().eq('true')


def figures(rows: pd.DataFrame) -> Dict[str, object]:
    n = len(rows)
    lost = int(rows.profit.lt(0).sum())
    return {'picks': n, 'lost': lost, 'lost_share': round(lost / n, 3) if n else None,
            'return_per_bet': round(float(rows.profit.mean()), 3) if n else None}


def split(frame: pd.DataFrame, mask: pd.Series, labels=('in', 'out')) -> Dict[str, Dict[str, object]]:
    out = {}
    for period in ('early', 'late', 'all'):
        rows = frame if period == 'all' else frame.loc[frame.period.eq(period)]
        inside = mask.loc[rows.index]
        out[period] = {labels[0]: figures(rows.loc[inside]), labels[1]: figures(rows.loc[~inside])}
    return out


def evidence() -> Dict[str, object]:
    lists = {name: graded(name) for name in FILES}
    return {
        'source': str(GRADED.relative_to(ROOT)), 'split_at': SPLIT, 'max_odds': MAX_ODDS,
        'minus_split_lines': {name: split(frame, minus_split(frame), ('minus split', 'other'))
                              for name, frame in lists.items()},
        'research_confirmed': {name: split(frame, confirmed(frame), ('confirmed', 'other'))
                               for name, frame in lists.items() if name != 'value list'},
        # lucky-picks-v12 (20 Dec 2026): both agree first, then the rest of the band
        'both_agree_then_band': tiered(lists['master']),
    }


def tiered(frame: pd.DataFrame) -> Dict[str, Dict[str, object]]:
    """The master's picks in lucky-picks-v12's groups, by period: both agree, the rest of the band, neither."""
    agree, band = both_agree(frame), confirmed(frame)
    out = {}
    for period in ('early', 'late', 'all'):
        rows = frame if period == 'all' else frame.loc[frame.period.eq(period)]
        a, b = agree.loc[rows.index], band.loc[rows.index]
        out[period] = {'both agree': figures(rows.loc[a]), 'other research-confirmed': figures(rows.loc[b & ~a]),
                       'neither': figures(rows.loc[~a & ~b])}
    return out


def line(label: str, cell: Mapping[str, object]) -> str:
    share = '' if cell['lost_share'] is None else f" ({cell['lost_share']:.0%})"
    ret = '' if cell['return_per_bet'] is None else f", return per bet {cell['return_per_bet']:+.1%}"
    return f"- {label}: {cell['lost']} of {cell['picks']} lost{share}{ret}"


def markdown(result: Mapping[str, object]) -> str:
    out = ['# Minus split lines and research-confirmed picks: graded evidence', '',
           f"Asian handicap picks at odds up to {result['max_odds']:.2f}, every graded kickoff, "
           f"graded in `{result['source']}`. Early = kickoff before {result['split_at']}. Report only.", '']
    for title, key in (('Minus quarter and half lines (-0.25, -0.5, -0.75 ...)', 'minus_split_lines'),
                       ('Research 0 to 4 points above the cagey tier', 'research_confirmed'),
                       ('Both agree, then the rest of the band (master)', 'both_agree_then_band')):
        out += [f'## {title}', '']
        sections = result[key] if key != 'both_agree_then_band' else {'master': result[key]}
        for name, periods in sections.items():
            out.append(f'### {name}')
            for period, cells in periods.items():
                out += [line(f'{period}, {label}', cell) for label, cell in cells.items()]
            out.append('')
    return '\n'.join(out)


def main(argv: List[str] = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'minus_lines_confirmed')
    args = parser.parse_args(argv)
    result = evidence()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    (args.output / 'evidence.md').write_text(markdown(result) + '\n', encoding='utf-8', newline='\n')
    print(markdown(result))


if __name__ == '__main__':
    main()
