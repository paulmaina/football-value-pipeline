"""The graded evidence behind the research-gap skip and the half-point price-drift skip (Paul, 20 Dec 2026): report
only, so the figures in docs/plan.md can be rerun (the PR #355 review).

Every archived run from 20 Nov 2026 with a master file is selected again from it under the master's rules just before
the change (Asian handicap lines only, the 0.75 research-fill floor, the 0.02 home preference, the 1-point price-drift
skip where the run froze Heads-up inputs, from 30 Nov; nothing else), and every nominated Asian handicap offer is
graded from verified results (price_edge_tracking.verified_final and settle, the weekly review's own). Master picks:
one per match, from the last run before kickoff. Nominated offers: one per match and line, from the last run before
kickoff. Development = kickoff before 5 Dec 2026, test = 5 Dec on; the price move is recorded only from 30 Nov, so the
drift rows are split at 11 Dec instead. Lost = LOST or HALF_LOST. Nothing reads this to decide.

    python scripts/research_gap_evidence.py --output evaluation/research_gap
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import master_heads_up  # noqa: E402
import master_reconciliation as mr  # noqa: E402

SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
FROM, SPLIT, DRIFT_SPLIT = '2026-11-20', '2026-12-05', '2026-12-11'
PREVIOUS = {'research_fill': 0.75, 'home': 0.02, 'price_drift': 1.0}


def runs(results, clock):
    """(generated, rows) per archived run from FROM: every nominated, executable Asian handicap offer, re-selected and
    graded (res: the result status, None without a verified result)."""
    from performance_tracking import fixture_key
    from price_edge_tracking import settle, verified_final
    config, cache, out = mr.load_config(), {}, []
    for folder in SNAPSHOTS.iterdir():
        meta_path, master_path = folder / 'metadata.json', folder / 'master_shortlist.csv'
        if not (meta_path.exists() and master_path.exists()):
            continue
        generated = json.loads(meta_path.read_text(encoding='utf-8'))['generated_at_utc']
        if generated < FROM:
            continue
        try:
            frame = pd.read_csv(master_path, low_memory=False)
        except pd.errors.EmptyDataError:
            continue
        if frame.empty or 'new_master_group' not in frame:
            continue
        summary_path = folder / 'selection_summary.json'
        summary = json.loads(summary_path.read_text(encoding='utf-8')) if summary_path.exists() else {}
        inputs = master_heads_up.recorded(summary)
        rows = frame.astype(object).where(frame.notna(), None).to_dict('records')
        for row in rows:
            row['_match'] = fixture_key(row)
            row['new_master_executable'] = row.get('new_master_decision') != 'NOT_EXECUTABLE'
            row['new_master_nominated'] = row.get('new_master_reason') not in (mr.RESEARCH_FILL_REASON,
                                                                              mr.PRICE_DRIFT_REASON)
        mr.asian_handicap_only(rows)
        mr.research_fill(rows, PREVIOUS['research_fill'])
        if inputs is not None:
            mr.price_drift(rows, PREVIOUS['price_drift'], inputs)
        mr.select(rows, int(config['target_fixtures']), fill_min_no_loss=float(config['fill']['step_2_min_no_loss']),
                  home_margin=PREVIOUS['home'])
        kept = []
        for row in rows:
            if not mr.asian_handicap(row) or row.get('new_master_executable') is False:
                continue
            row['_move'] = row.get(mr.PRICE_MOVE_COLUMN) if inputs is not None else None
            final = verified_final(row, results, clock, cache)
            row['res'] = settle(row, final, row.get('handicap_side'), float(row.get('handicap_line')),
                                row.get('offered_decimal_odds'))['result_status'] if final else None
            kept.append(row)
        out.append((generated, kept))
    return sorted(out, key=lambda item: item[0])


def latest(all_runs, picks_only: bool) -> list:
    """The last graded row before kickoff: per match (master picks) or per match and line (nominated offers)."""
    best = {}
    for generated, rows in all_runs:
        for row in rows:
            if row['res'] is None or generated >= str(row['kickoff_utc']):
                continue
            if picks_only and row.get('new_master_decision') != 'SHORTLISTED':
                continue
            best[row['_match'] if picks_only else (row['_match'], row['market'])] = row
    return list(best.values())


def lost(row) -> bool:
    return row['res'] in ('LOST', 'HALF_LOST')


def count(rows) -> str:
    return f"{sum(map(lost, rows))} of {len(rows)}" + (f" ({sum(map(lost, rows)) / len(rows):.0%})" if rows else '')


def main(output: Path) -> None:
    results = list(json.loads((ROOT / 'football_output_v2/performance/verified_results.json')
                              .read_text(encoding='utf-8')).values())
    clock = datetime.now(timezone.utc)
    all_runs = runs(results, clock)
    master, offers = latest(all_runs, True), latest(all_runs, False)
    gap = lambda r: mr.research_gap_flagged(r, 4.0)
    halves = (('before 5 Dec', lambda r: str(r['kickoff_utc']) < SPLIT),
              ('from 5 Dec', lambda r: str(r['kickoff_utc']) >= SPLIT))
    move = lambda r: mr._number(r.get('_move'))
    band = lambda r: move(r) is not None and -1 - mr.TOLERANCE < move(r) <= -0.5 + mr.TOLERANCE
    steady = lambda r: move(r) is not None and move(r) > -0.5 + mr.TOLERANCE
    drift_halves = (('30 Nov to 10 Dec', lambda r: str(r['kickoff_utc']) < DRIFT_SPLIT),
                    ('from 11 Dec', lambda r: str(r['kickoff_utc']) >= DRIFT_SPLIT))
    table = {'runs': len(all_runs), 'master_picks': len(master), 'master_lost': sum(map(lost, master)),
             'nominated_offers': len(offers)}
    lines = ['# Graded evidence: research-gap skip and half-point price-drift skip', '',
             f"{len(all_runs)} archived runs from {FROM}, re-selected under the master's rules just before the change "
             f"(Asian handicap lines only, research-fill floor 0.75, home preference 0.02, 1-point price-drift skip "
             f"where the run froze Heads-up inputs). {len(master)} graded master picks (one per match, last run before "
             f"kickoff), {sum(map(lost, master))} lost; {len(offers)} graded nominated offers (one per match and line).",
             '', '| group | period | flagged lost | others lost |', '|---|---|---|---|']
    for name, rows in (('master picks: research 4+ above cagey and cagey above Pinnacle', master),
                       ('nominated offers: the same', offers)):
        for period, keep in halves:
            part = [r for r in rows if keep(r)]
            flagged = [r for r in part if gap(r)]
            others = [r for r in part if not gap(r)]
            lines.append(f'| {name} | {period} | {count(flagged)} | {count(others)} |')
            table[f'{name} | {period}'] = {'flagged': [sum(map(lost, flagged)), len(flagged)],
                                           'others': [sum(map(lost, others)), len(others)]}
    for period, keep in drift_halves:
        part = [r for r in offers if keep(r)]
        flagged, others = [r for r in part if band(r)], [r for r in part if steady(r)]
        lines.append(f'| nominated offers: drifted 0.5 to 1 point against (others: drifted less) | {period} | '
                     f'{count(flagged)} | {count(others)} |')
        table[f'drift 0.5-1 | {period}'] = {'flagged': [sum(map(lost, flagged)), len(flagged)],
                                            'others': [sum(map(lost, others)), len(others)]}
    lines += ['', 'Small samples over a few weeks of one season: a reason to monitor the skips (the weekly report '
                  'grades each skip on its own), not proof that they help.', '']
    output.mkdir(parents=True, exist_ok=True)
    (output / 'evidence.json').write_text(json.dumps(table, indent=2) + '\n', encoding='utf-8', newline='\n')
    (output / 'evidence.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'research_gap')
    main(parser.parse_args().output)
