"""The research-gap skip and the half-point price-drift skip (Paul, 20 Dec 2026; a direct change): the check of their
PR, report only.

Every archived run with the Asian-handicap-only master (14 Dec 2026 on) whose run summary froze Heads-up inputs is
selected again from its archived master file (every offer either list nominated, with the group, market no-loss, chance
of profit, gap and both no-loss figures the master ranked and labelled by): first as it ran (its own home preference
and price-drift skip, if it recorded them), which must give the run's own picks and ranks (the check of the method),
then under the settings just before this change (price-drift skip 1 point, no research-gap skip, today's home
preference) and under the settings it released (price_drift 0.5 point, research_gap 4 points).
Each nominated offer's price move comes from the run's own frozen inputs (master_heads_up.price_move), so nothing is
read that the run did not have. Per run: offers withdrawn by each skip, picks that changed, and the master's size.
Lucky_Picks: each run's master, selected each way, is drawn under lucky-picks-v9 with the run's own seed
(lucky_picks.seed; each run on its own, without the set lock). No result is read.

    python scripts/research_gap_check.py --output evaluation/research_gap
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
V9 = 'lucky-picks-v9'
PREVIOUS_DRIFT = 1.0  # the price-drift skip of 19-20 Dec 2026
DRIFT, GAP = 0.5, 4.0  # the two skips this PR released (the live switches have moved on since: drift off, 22 Dec 2026)
WITHDRAWN = (mr.RESEARCH_FILL_REASON, mr.PRICE_DRIFT_REASON, mr.RESEARCH_GAP_REASON)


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
        # a research fill the floor refused stays withdrawn; a drift or gap withdrawal is decided again below
        row['new_master_nominated'] = row.get('new_master_reason') != mr.RESEARCH_FILL_REASON
    return rows


def selected(rows: list, margin, drift, gap, inputs) -> list:
    config = mr.load_config()
    copies = [dict(r) for r in rows]
    if drift is not None:
        mr.price_drift(copies, drift, inputs)
    if gap is not None:
        mr.research_gap(copies, gap)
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
    drift_now, gap_now, home_now = DRIFT, GAP, ms.home_preference()
    config = lucky_picks.load_config()
    per_run, mismatches = [], []
    for meta, summary, frame in runs():
        inputs = master_heads_up.recorded(summary)
        info = summary.get('master_shortlist')
        rows = rows_of(frame)
        recorded = {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
                    if r.get('new_master_decision') == 'SHORTLISTED'}
        ran = selected(rows, ms.recorded_home_preference(info), ms.recorded_price_drift(info),
                       ms.recorded_research_gap(info), inputs)
        previous = selected(rows, home_now, PREVIOUS_DRIFT, None, inputs)
        today = selected(rows, home_now, drift_now, gap_now, inputs)
        before, after = picks(previous), picks(today)
        generated = meta['generated_at_utc']
        if picks(ran) != recorded:
            mismatches.append(generated)
        reason = lambda rs, text: sum(r.get('new_master_reason') == text for r in rs)
        version = lucky_picks.master_version(frame)
        seed = lucky_picks.seed(generated, version)
        draw = lambda rs: lucky_picks.draw(as_frame(rs, frame.columns), generated, config, version=version, rule=V9,
                                           run_seed=seed).to_dict('records')
        lucky_before, lucky_after = draw(previous), draw(today)
        full = lambda drawn: sorted({(int(r['lucky_bet']), int(r['lucky_bet_legs'])) for r in drawn}) == \
            [(1, 3), (2, 3), (3, 3)]
        per_run.append({
            'generated_at_utc': generated,
            'nominated_offers': sum(r.get('new_master_executable') is not False for r in rows),
            'withdrawn_for_drift_before': reason(previous, mr.PRICE_DRIFT_REASON),
            'withdrawn_for_drift_today': reason(today, mr.PRICE_DRIFT_REASON),
            'withdrawn_for_research_gap_today': reason(today, mr.RESEARCH_GAP_REASON),
            'master_picks_before': len(before), 'master_picks_today': len(after),
            'master_matches_out': len(set(before) - set(after)), 'master_matches_in': len(set(after) - set(before)),
            'master_offer_switches': sum(1 for m in set(after) & set(before) if after[m][1] != before[m][1]),
            'lucky_v9_picks_before': len(lucky_before), 'lucky_v9_picks_today': len(lucky_after),
            'three_full_trebles_before': full(lucky_before), 'three_full_trebles_today': full(lucky_after)})
    total = lambda key: sum(e[key] for e in per_run)
    keys = ('nominated_offers', 'withdrawn_for_drift_before', 'withdrawn_for_drift_today',
            'withdrawn_for_research_gap_today', 'master_picks_before', 'master_picks_today', 'master_matches_out',
            'master_matches_in', 'master_offer_switches', 'lucky_v9_picks_before', 'lucky_v9_picks_today',
            'three_full_trebles_before', 'three_full_trebles_today')
    totals = {'runs': len(per_run), 'max_points_against': drift_now, 'min_points_above_cagey': gap_now,
              'baseline_mismatches': mismatches, **{key: total(key) for key in keys},
              'first_run': per_run[0]['generated_at_utc'] if per_run else None,
              'last_run': per_run[-1]['generated_at_utc'] if per_run else None}
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps({'totals': totals, 'runs': per_run}, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
    t = totals
    lines = ['# Research-gap skip and half-point price-drift skip: what they would have changed', '',
             f"{t['runs']} archived runs with the Asian-handicap-only master and frozen Heads-up inputs, "
             f"{str(t['first_run'])[:16]} to {str(t['last_run'])[:16]} UTC, selected again from their own master files "
             f"as they ran (the check of the method), just before this change (price-drift skip "
             f"{PREVIOUS_DRIFT:g} point, no research-gap skip) and under today's settings (price-drift skip "
             f"{drift_now:g} point, research-gap skip {gap_now:g} points). As they ran, every run's own picks and "
             "ranks come back "
             + ('exactly.' if not mismatches else f"except in {len(mismatches)} runs: {', '.join(mismatches)}."), '',
             '| | before | today |', '|---|---|---|',
             f"| nominated offers withdrawn for price drift | {t['withdrawn_for_drift_before']} | "
             f"{t['withdrawn_for_drift_today']} |",
             f"| nominated offers withdrawn for the research gap | 0 | {t['withdrawn_for_research_gap_today']} |",
             f"| master picks | {t['master_picks_before']} | {t['master_picks_today']} |",
             f"| Lucky v9 picks (per run, no set lock) | {t['lucky_v9_picks_before']} | {t['lucky_v9_picks_today']} |",
             f"| runs with three full trebles | {t['three_full_trebles_before']} | {t['three_full_trebles_today']} |",
             '', f"Master matches out / in / switched to another offer: {t['master_matches_out']} / "
             f"{t['master_matches_in']} / {t['master_offer_switches']} (of {t['nominated_offers']} nominated offers).",
             '', "Lucky is drawn per run with the run's own seed, without the set lock, so its counts are per run, not "
                 'per set. Per-run figures are in results.json. No result is read here; the graded evidence is in '
                 'docs/plan.md, Decisions.', '']
    (output / 'report.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'research_gap')
    main(parser.parse_args().output)
