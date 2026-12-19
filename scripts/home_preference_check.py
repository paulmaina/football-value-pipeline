"""The home preference (Paul, 19 Dec 2026; a direct change): the check of its PR, report only.

Every archived run since the Asian-handicap-only master (14 Dec 2026; its selection summary records
master_shortlist.VERSION_AH_LIVE) is selected again from its archived master file, which lists every offer either list
nominated with the group, market no-loss and chance of profit the master ranked by. The classification (classify) is
unchanged by the preference, so only the selection is replayed: master_reconciliation.select on those rows, first
without the preference (which must give the run's own picks and ranks: the check of the method), then with it
(master_shortlist_config.json home_preference, 0.02). Executable and nominated are read from the run's decisions
(NOT_EXECUTABLE; research fill refused). Per run: picks that changed (a match in or out of the 15, or the other side of
a match), and how many picks back the home team before and after. Lucky_Picks: each run's master, as selected without
and with the preference, is drawn under lucky-picks-v7 and lucky-picks-v8 with the run's own seed (lucky_picks.seed;
each run on its own, without the set lock), and the picks that differ are counted. No result is read.

    python scripts/home_preference_check.py --output evaluation/home_preference
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import lucky_picks  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_shortlist as ms  # noqa: E402

SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
V7, V8 = 'lucky-picks-v7', 'lucky-picks-v8'


def runs():
    """(metadata, master frame) of every archived run with an Asian-handicap-only master, oldest first."""
    found = []
    for folder in SNAPSHOTS.iterdir():
        meta_path, master_path = folder / 'metadata.json', folder / ms.FILE
        if not meta_path.exists() or not master_path.exists():
            continue
        summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8')) \
            if (folder / 'selection_summary.json').exists() else {}
        if not ms.recorded_ah_only(summary.get('master_shortlist')):
            continue
        meta = json.loads(meta_path.read_text(encoding='utf-8'))
        try:
            frame = pd.read_csv(master_path, low_memory=False)
        except pd.errors.EmptyDataError:
            continue
        found.append((meta, frame))
    return sorted(found, key=lambda item: item[0]['generated_at_utc'])


def rows_of(frame: pd.DataFrame) -> list:
    from performance_tracking import fixture_key
    rows = frame.astype(object).where(frame.notna(), None).to_dict('records')
    for row in rows:
        row['_match'] = fixture_key(row)
        row['new_master_executable'] = row.get('new_master_decision') != 'NOT_EXECUTABLE'
        row['new_master_nominated'] = row.get('new_master_reason') != mr.RESEARCH_FILL_REASON
    return rows


def selected(rows: list, margin) -> list:
    config = mr.load_config()
    copies = [dict(r) for r in rows]
    mr.select(copies, int(config['target_fixtures']), fill_min_no_loss=float(config['fill']['step_2_min_no_loss']),
              home_margin=margin)
    return copies


def picks(rows: list) -> dict:
    """match -> (rank, offer) of the shortlisted rows."""
    return {r['_match']: (r['new_master_rank'], mr._offer_key(r), mr.home_side(r)) for r in rows
            if r.get('new_master_decision') == 'SHORTLISTED'}


def as_frame(rows: list, columns) -> pd.DataFrame:
    return pd.DataFrame(rows).reindex(columns=list(columns))


def lucky(frame: pd.DataFrame, generated, rule: str, config) -> set:
    drawn = lucky_picks.draw(frame, generated, config, rule=rule)
    return {(lucky_picks._match(r), r['market']) for r in drawn.to_dict('records')}


def main(output: Path) -> None:
    margin = ms.home_preference()
    config = lucky_picks.load_config()
    per_run, mismatches = [], []
    changed_offers, home_before, home_after, total = set(), 0, 0, 0
    lucky_changed = {'v8_on_preferred_master': 0, 'v7_on_preferred_master': 0}
    lucky_runs = 0
    for meta, frame in runs():
        rows = rows_of(frame)
        recorded = {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
                    if r.get('new_master_decision') == 'SHORTLISTED'}
        before, after = picks(selected(rows, None)), picks(selected(rows, margin))
        if {m: p[:2] for m, p in before.items()} != recorded:
            mismatches.append(meta['generated_at_utc'])
        entered = set(after) - set(before)
        switched = {m for m in set(after) & set(before) if after[m][1] != before[m][1]}
        moved = sum(1 for m in set(after) & set(before) if after[m][0] != before[m][0])
        for m in entered | switched:
            changed_offers.add((m, after[m][1]))
        hb, ha = sum(p[2] for p in before.values()), sum(p[2] for p in after.values())
        home_before, home_after, total = home_before + hb, home_after + ha, total + len(after)
        entry = {'generated_at_utc': meta['generated_at_utc'], 'picks': len(after), 'matches_in': len(entered),
                 'matches_out': len(set(before) - set(after)), 'side_switches': len(switched),
                 'rank_changes': moved, 'home_picks_before': hb, 'home_picks_after': ha}
        if mr.HOME_PREFERENCE_COLUMN not in frame:
            plain = as_frame(selected(rows, None), frame.columns)
            pref = as_frame(selected(rows, margin), frame.columns)
            generated = meta['generated_at_utc']
            base = lucky(plain, generated, V7, config)
            entry['lucky_v7_v8_changed'] = len(base - lucky(pref, generated, V8, config))
            entry['lucky_master_only_changed'] = len(base - lucky(pref, generated, V7, config))
            lucky_changed['v8_on_preferred_master'] += entry['lucky_v7_v8_changed']
            lucky_changed['v7_on_preferred_master'] += entry['lucky_master_only_changed']
            lucky_runs += 1
        per_run.append(entry)
    runs_changed = sum(1 for e in per_run if e['matches_in'] or e['side_switches'])
    totals = {'runs': len(per_run), 'runs_where_a_pick_changed': runs_changed,
              'picks': total, 'picks_changed': sum(e['matches_in'] + e['side_switches'] for e in per_run),
              'matches_in': sum(e['matches_in'] for e in per_run),
              'side_switches': sum(e['side_switches'] for e in per_run),
              'distinct_offers_added': len(changed_offers),
              'home_picks_before': home_before, 'home_picks_after': home_after,
              'baseline_mismatches': mismatches, 'lucky_runs': lucky_runs,
              'lucky_picks_changed': lucky_changed, 'margin': margin,
              'first_run': per_run[0]['generated_at_utc'] if per_run else None,
              'last_run': per_run[-1]['generated_at_utc'] if per_run else None}
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps({'totals': totals, 'runs': per_run}, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
    lines = ['# Home preference: picks it would have changed', '',
             f"{totals['runs']} archived runs with the Asian-handicap-only master, {str(totals['first_run'])[:16]} to "
             f"{str(totals['last_run'])[:16]} UTC, selected again from their own master files without and with the "
             f"preference (margin {margin}). Without it every run's own picks and ranks come back "
             + ('exactly.' if not mismatches else f"except in {len(mismatches)} runs: {', '.join(mismatches)}."), '',
             '| | count |', '|---|---|',
             f"| runs where a pick changed | {runs_changed} of {totals['runs']} |",
             f"| picks changed (of {total}) | {totals['picks_changed']} |",
             f"| a home match entered the list in place of an away one | {totals['matches_in']} |",
             f"| a match switched to its home-side offer | {totals['side_switches']} |",
             f"| distinct offers added across runs | {totals['distinct_offers_added']} |",
             f"| home picks, without and with | {home_before} and {home_after} |",
             f"| Lucky picks changed, v7 to v8 on the preferred master ({lucky_runs} runs) | "
             f"{lucky_changed['v8_on_preferred_master']} |",
             f"| of which from the master's preference alone (v7 on the preferred master) | "
             f"{lucky_changed['v7_on_preferred_master']} |", '',
             'Lucky is drawn per run with the run\'s own seed, without the set lock, so its counts are per run, not '
             'per set. Per-run figures are in results.json.', '']
    (output / 'report.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'home_preference')
    main(parser.parse_args().output)
