"""The safety changes (Paul, 19 Dec 2026; a direct change, no shadow test): the check of their PR, report only.

Every archived run with the Asian-handicap-only master (14 Dec 2026 on) whose run summary froze Heads-up inputs is
selected again from its archived master file (every offer either list nominated, with the group, market no-loss and
chance of profit the master ranked by): first as it ran (its own home preference, if it recorded one), which must give
the run's own picks and ranks (the check of the method), then with the price-drift skip
(as released, 1 point): each nominated offer's price move comes from the run's own frozen
inputs (master_heads_up.price_move: the line history's opening price, else the earliest archived snapshot), so nothing
is read that the run did not have. Per run: offers withdrawn, picks that changed, and the master's size.

Lucky_Picks: each run's master as it ran is drawn under lucky-picks-v8, and the master with the skip under
lucky-picks-v9, both with the run's own seed (lucky_picks.seed; each run on its own, without the set lock): picks drawn,
picks v8 drew that had drifted against them, research-backed picks and picks below the safe score, and the bets v9
deals. No result is read.

    python scripts/safety_changes_check.py --output evaluation/safety_changes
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
import master_heads_up  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_shortlist as ms  # noqa: E402

SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
V8, V9 = 'lucky-picks-v8', 'lucky-picks-v9'
LIMIT = 1.0  # the price-drift skip this PR released (0.5 point from 20 Dec 2026, off since 22 Dec 2026)


def runs():
    """(metadata, run summary, master frame) of every archived Asian-handicap-only run with Heads-up inputs."""
    found = []
    for folder in SNAPSHOTS.iterdir():
        meta_path, master_path, summary_path = (folder / 'metadata.json', folder / ms.FILE,
                                                folder / 'selection_summary.json')
        if not (meta_path.exists() and master_path.exists() and summary_path.exists()):
            continue
        summary = json.loads(summary_path.read_text(encoding='utf-8'))
        if not ms.recorded_ah_only(summary.get('master_shortlist')) or master_heads_up.recorded(summary) is None:
            continue
        try:
            frame = pd.read_csv(master_path, low_memory=False)
        except pd.errors.EmptyDataError:
            continue
        found.append((json.loads(meta_path.read_text(encoding='utf-8')), summary, frame))
    return sorted(found, key=lambda item: item[0]['generated_at_utc'])


def rows_of(frame: pd.DataFrame) -> list:
    from performance_tracking import fixture_key
    rows = frame.astype(object).where(frame.notna(), None).to_dict('records')
    for row in rows:
        row['_match'] = fixture_key(row)
        row['new_master_executable'] = row.get('new_master_decision') != 'NOT_EXECUTABLE'
        row['new_master_nominated'] = row.get('new_master_reason') not in (mr.RESEARCH_FILL_REASON,
                                                                          mr.PRICE_DRIFT_REASON)
    return rows


def selected(rows: list, margin, limit, inputs) -> list:
    config = mr.load_config()
    copies = [dict(r) for r in rows]
    if limit is not None:
        mr.price_drift(copies, limit, inputs)
    mr.select(copies, int(config['target_fixtures']), fill_min_no_loss=float(config['fill']['step_2_min_no_loss']),
              home_margin=margin)
    return copies


def picks(rows: list) -> dict:
    """match -> (rank, offer) of the shortlisted rows."""
    return {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
            if r.get('new_master_decision') == 'SHORTLISTED'}


def as_frame(rows: list, columns) -> pd.DataFrame:
    return pd.DataFrame(rows).reindex(columns=list(dict.fromkeys([*columns, mr.PRICE_MOVE_COLUMN])))


def main(output: Path) -> None:
    limit = LIMIT
    config = lucky_picks.load_config()
    safety = lucky_picks.tiered_config(config, V9)['tiers']
    per_run, mismatches = [], []
    for meta, summary, frame in runs():
        inputs = master_heads_up.recorded(summary)
        margin = ms.recorded_home_preference(summary.get('master_shortlist'))
        rows = rows_of(frame)
        recorded = {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
                    if r.get('new_master_decision') == 'SHORTLISTED'}
        plain, skipped = selected(rows, margin, None, inputs), selected(rows, margin, limit, inputs)
        before, after = picks(plain), picks(skipped)
        if before != recorded:
            mismatches.append(meta['generated_at_utc'])
        nominated = [r for r in skipped if r.get('new_master_executable') is not False]
        withdrawn = sum(r.get('new_master_reason') == mr.PRICE_DRIFT_REASON for r in skipped)
        moved = [r[mr.PRICE_MOVE_COLUMN] for r in nominated if r.get(mr.PRICE_MOVE_COLUMN) is not None]
        generated = meta['generated_at_utc']
        version = lucky_picks.master_version(frame)
        seed = lucky_picks.seed(generated, version)
        v8 = lucky_picks.draw(as_frame(plain, frame.columns), generated, config, version=version, rule=V8,
                              run_seed=seed).to_dict('records')
        v9 = lucky_picks.draw(as_frame(skipped, frame.columns), generated, config, version=version, rule=V9,
                              run_seed=seed).to_dict('records')
        drifted_v8 = sum(lucky_picks.drifted({mr.PRICE_MOVE_COLUMN: master_heads_up.price_move(r, inputs)}, safety)
                         for r in v8)
        per_run.append({
            'generated_at_utc': generated, 'nominated_offers': len(nominated),
            'offers_with_a_price_move': len(moved), 'offers_withdrawn': withdrawn,
            'master_picks_before': len(before), 'master_picks_after': len(after),
            'master_matches_out': len(set(before) - set(after)), 'master_matches_in': len(set(after) - set(before)),
            'master_offer_switches': sum(1 for m in set(after) & set(before) if after[m][1] != before[m][1]),
            'lucky_v8_picks': len(v8), 'lucky_v8_picks_that_drifted': drifted_v8, 'lucky_v9_picks': len(v9),
            'lucky_v9_research_backed': sum(r['lucky_draw_group'] == lucky_picks.RESEARCH_BACKED for r in v9),
            'lucky_v9_fill': sum(r['lucky_draw_group'] == lucky_picks.FILL for r in v9),
            'lucky_v9_bets': sorted({(int(r['lucky_bet']), int(r['lucky_bet_legs'])) for r in v9})})
    total = lambda key: sum(e[key] for e in per_run)
    totals = {'runs': len(per_run), 'max_points_against': limit, 'baseline_mismatches': mismatches,
              **{key: total(key) for key in ('nominated_offers', 'offers_with_a_price_move', 'offers_withdrawn',
                                             'master_picks_before', 'master_picks_after', 'master_matches_out',
                                             'master_matches_in', 'master_offer_switches', 'lucky_v8_picks',
                                             'lucky_v8_picks_that_drifted', 'lucky_v9_picks',
                                             'lucky_v9_research_backed', 'lucky_v9_fill')},
              'runs_with_three_full_trebles': sum(e['lucky_v9_bets'] == [(1, 3), (2, 3), (3, 3)] for e in per_run),
              'first_run': per_run[0]['generated_at_utc'] if per_run else None,
              'last_run': per_run[-1]['generated_at_utc'] if per_run else None}
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps({'totals': totals, 'runs': per_run}, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
    t = totals
    lines = ['# Safety changes: what they would have changed', '',
             f"{t['runs']} archived runs with the Asian-handicap-only master and frozen Heads-up inputs, "
             f"{str(t['first_run'])[:16]} to {str(t['last_run'])[:16]} UTC, selected again from their own master "
             f"files as they ran and with the price-drift skip ({limit:g} point). As they ran, every run's own picks and "
             'ranks come back ' + ('exactly.' if not mismatches else
                                   f"except in {len(mismatches)} runs: {', '.join(mismatches)}."), '',
             '| | count |', '|---|---|',
             f"| nominated offers (both lists), with a recorded price move | {t['nominated_offers']}, "
             f"{t['offers_with_a_price_move']} |",
             f"| offers withdrawn for drifting {limit:g}+ point against | {t['offers_withdrawn']} |",
             f"| master picks, as they ran and with the skip | {t['master_picks_before']} and "
             f"{t['master_picks_after']} |",
             f"| master matches out / in / switched to another offer | {t['master_matches_out']} / "
             f"{t['master_matches_in']} / {t['master_offer_switches']} |",
             f"| Lucky v8 picks (per run, no set lock), of which drifted against | {t['lucky_v8_picks']}, "
             f"{t['lucky_v8_picks_that_drifted']} |",
             f"| Lucky v9 picks, research-backed, below the safe score | {t['lucky_v9_picks']}, "
             f"{t['lucky_v9_research_backed']}, {t['lucky_v9_fill']} |",
             f"| runs with three full trebles | {t['runs_with_three_full_trebles']} of {t['runs']} |", '',
             'Lucky is drawn per run with the run\'s own seed, without the set lock, so its counts are per run, not '
             'per set. Per-run figures are in results.json.', '']
    (output / 'report.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'safety_changes')
    main(parser.parse_args().output)
