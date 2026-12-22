#!/usr/bin/env python3
"""No price-drift skip and no fill below 0.75 (docs/plan.md Decisions, "No price-drift skip, no fill below 0.75"):
the last archived runs before and after, report only.

The last RUNS archived runs with a non-empty Asian-handicap-only master are selected again from their own master files
(every offer either list nominated, with the figures the master ranked by): first as each ran, under the rules it
recorded, which must give its own picks and ranks (the check of the method); then under BEFORE (the live rules just
before this change) and AFTER (the rules it released). Everything else is the same both ways: the research-gap skip,
the home preference and the 1.20-1.50 odds window, whose cap is applied as in scripts/odds_cap_check.py to the runs
older than it. Each offer's price move comes from the run's own frozen inputs (master_heads_up.price_move), so nothing is
read that the run did not have. Lucky_Picks is drawn from each master with the run's own seed, under the rule of that
side; the Heads-up facts its weights read are assessed again on the picks of that side.

Shown per run: picks, average odds and predicted lost bets, the sum of 1 minus the market no-loss the master ranks by.
Predicted only: no match result is read. The graded evidence is evaluation/pipeline_tightening.

    python scripts/no_drift_no_fill_check.py    # writes evaluation/no_drift_no_fill/{results.json,report.md}
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]

import lucky_picks  # noqa: E402
import master_heads_up  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_shortlist as ms  # noqa: E402
import odds_cap_check  # noqa: E402

RUNS = 10
GAP, HOME = 4.0, 0.02  # the same on both sides
BEFORE = {'drift': 0.5, 'fill_floor': None, 'lucky': 'lucky-picks-v10'}
AFTER = {'drift': None, 'fill_floor': 0.75, 'lucky': 'lucky-picks-v13'}
SIDES = {'before': BEFORE, 'after': AFTER}


def selected(rows: list, margin, drift, gap, fill_floor, inputs) -> list:
    """The rows selected by the live master's own steps (master_reconciliation.reconcile) under these rules."""
    config = mr.load_config()
    copies = [dict(r) for r in rows]
    if drift is not None:
        mr.price_drift(copies, drift, inputs)
    if gap is not None:
        mr.research_gap(copies, gap)
    mr.select(copies, int(config['target_fixtures']), fill_min_no_loss=float(config['fill']['step_2_min_no_loss']),
              home_margin=margin, fill_floor=fill_floor)
    return copies


def as_frame(rows: list, columns, inputs) -> pd.DataFrame:
    """The master frame of the selected rows, in rank order, with each pick's Heads-up assessed again."""
    frame = pd.DataFrame(rows).reindex(columns=list(dict.fromkeys([*columns, mr.PRICE_MOVE_COLUMN])))
    ranks = pd.to_numeric(frame.new_master_rank, errors='coerce')
    return master_heads_up.annotate(frame.loc[ranks.sort_values(kind='stable').index].reset_index(drop=True), inputs)


def figures(picks: pd.DataFrame) -> dict:
    no_loss = picks.ranking_no_loss_probability.astype(float)
    odds = picks.offered_decimal_odds.astype(float)
    return {'picks': int(len(picks)), 'odds_sum': round(float(odds.sum()), 4),
            'average_odds': round(float(odds.mean()), 4) if len(picks) else None,
            'predicted_lost_bets': round(float((1 - no_loss).sum()), 4),
            'lowest_market_no_loss': round(float(no_loss.min()), 4) if len(picks) else None,
            'drifted_half_a_point_or_more': int(sum(
                m is not None and mr.drifted(m, 0.5) for m in picks['_move'])) if len(picks) else 0}


def one_run(folder: Path, meta: dict, summary: dict, frame: pd.DataFrame, config: dict) -> dict:
    inputs, info = master_heads_up.recorded(summary), summary.get('master_shortlist')
    rows = odds_cap_check.rows_of(frame)
    recorded = {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
                if r.get('new_master_decision') == 'SHORTLISTED'}
    ran = selected(rows, ms.recorded_home_preference(info), ms.recorded_price_drift(info), ms.recorded_research_gap(info),
                   ms.recorded_fill_floor(info), inputs)
    generated, version = meta['generated_at_utc'], lucky_picks.master_version(frame)
    in_window, _, _ = odds_cap_check.capped(rows, odds_cap_check.ladder(folder, summary), replace=True)
    entry = {'generated_at_utc': generated, 'replays_as_it_ran': odds_cap_check.picks(ran) == recorded,
             'picks_as_it_ran': len(recorded), 'nominated_matches': len({r['_match'] for r in in_window
                                                                         if r['new_master_executable']})}
    chosen = {}
    for side, rule in SIDES.items():
        rows_after = selected(in_window, HOME, rule['drift'], GAP, rule['fill_floor'], inputs)
        chosen[side] = odds_cap_check.picks(rows_after)
        master = as_frame(rows_after, frame.columns, inputs)
        master['_move'] = [master_heads_up.price_move(r, inputs) for r in master.to_dict('records')]
        lucky = lucky_picks.draw(master, generated, config, version=version, rule=rule['lucky'],
                                 run_seed=lucky_picks.seed(generated, version))
        legs = int(lucky_picks.tiered_config(config, rule['lucky'])['tiers'][lucky_picks.SAFETY]['bet_legs'])
        entry[side] = {
            'master': figures(master.loc[master.new_master_decision.eq('SHORTLISTED')]),
            'lucky': {**figures(lucky), 'full_trebles': int(sum(
                lucky.groupby('lucky_bet').size() == legs))
                if len(lucky) else 0}}
    before, after = chosen['before'], chosen['after']
    entry.update(matches_out=len(set(before) - set(after)), matches_in=len(set(after) - set(before)),
                 offer_switches=sum(before[m][1] != after[m][1] for m in set(before) & set(after)))
    return entry


def total(entries: list, side: str, which: str) -> dict:
    parts = [e[side][which] for e in entries]
    n = sum(p['picks'] for p in parts)
    lost = sum(p['predicted_lost_bets'] for p in parts)
    return {'picks': n, 'average_odds': round(sum(p['odds_sum'] for p in parts) / n, 4) if n else None,
            'predicted_lost_bets': round(lost, 4), 'predicted_lost_per_100': round(100 * lost / n, 2) if n else None,
            'drifted_half_a_point_or_more': sum(p['drifted_half_a_point_or_more'] for p in parts)}


def table(entries: list, totals: dict, which: str) -> list:
    odds = lambda v: '—' if v is None else f'{v:.2f}'
    each = lambda p: '—' if not p['picks'] else f"{100 * p['predicted_lost_bets'] / p['picks']:.1f}"
    lines = ['| run (UTC) | picks | average odds | predicted lost bets | predicted lost per 100 |', '|---|---|---|---|---|']
    for e in entries:
        b, a = e['before'][which], e['after'][which]
        lines.append(f"| {e['generated_at_utc'][:16].replace('T', ' ')} | {b['picks']} → {a['picks']} | "
                     f"{odds(b['average_odds'])} → {odds(a['average_odds'])} | {b['predicted_lost_bets']:.2f} → "
                     f"{a['predicted_lost_bets']:.2f} | {each(b)} → {each(a)} |")
    b, a = totals['before'][which], totals['after'][which]
    lines.append(f"| **all {len(entries)}** | **{b['picks']} → {a['picks']}** | **{odds(b['average_odds'])} → "
                 f"{odds(a['average_odds'])}** | **{b['predicted_lost_bets']:.2f} → {a['predicted_lost_bets']:.2f}** | "
                 f"**{b['predicted_lost_per_100']:.1f} → {a['predicted_lost_per_100']:.1f}** |")
    return lines


def main(output: Path, count: int = RUNS) -> None:
    config = lucky_picks.load_config()
    found = [r for r in odds_cap_check.runs() if len(r[3])][-count:]
    entries = [one_run(*run, config) for run in found]
    off = [e['generated_at_utc'] for e in entries if not e['replays_as_it_ran']]
    totals = {side: {which: total(entries, side, which) for which in ('master', 'lucky')} for side in SIDES}
    changes = {k: sum(e[k] for e in entries) for k in ('matches_out', 'matches_in', 'offer_switches')}
    trebles = {side: sum(e[side]['lucky']['full_trebles'] for e in entries) for side in SIDES}
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps({
        'rules': {**SIDES, 'both': {'research_gap_points': GAP, 'home_preference': HOME,
                                    'odds_window': list(odds_cap_check.CAP)}},
        'runs_that_do_not_replay_as_they_ran': off, 'totals': totals, 'master_changes': changes,
        'lucky_full_trebles': trebles, 'runs': entries}, indent=2) + '\n', encoding='utf-8', newline='\n')
    drifted = totals['after']['master']['drifted_half_a_point_or_more']
    lines = ['# No price-drift skip, no fill below 0.75: the last archived runs before and after', '',
             f"The last {len(entries)} archived runs with a master, {entries[0]['generated_at_utc'][:16]} to "
             f"{entries[-1]['generated_at_utc'][:16]} UTC, selected again from their own master files. Before: the live "
             "rules just before the change (price-drift skip at 0.5 point, places filled below 0.75, "
             f"{BEFORE['lucky']}). After: no drift skip, no fill below 0.75, {AFTER['lucky']}. The research-gap skip, home "
             "preference and 1.20–1.50 odds window are the same on both sides. As they ran, every run's own picks and "
             "ranks come back " + ('exactly.' if not off else f"except in {len(off)} runs: {', '.join(off)}."), '',
             'Predicted lost bets add up 1 minus the market no-loss of each pick. No match result is read here. Several '
             'runs a day list the same matches, so the totals count some matches more than once.', '',
             '## Master shortlist', '', *table(entries, totals, 'master'), '',
             f"Matches out / in / switched to another offer: {changes['matches_out']} / {changes['matches_in']} / "
             f"{changes['offer_switches']}. Of the {totals['after']['master']['picks']} picks after, {drifted} had moved "
             'half a point or more against the bet; the skip kept such offers off the list.', '',
             '## Lucky_Picks', '', *table(entries, totals, 'lucky'), '',
             f"Full trebles: {trebles['before']} → {trebles['after']} of {3 * len(entries)}. Drawn per run with the "
             "run's own seed, without the set lock, so the counts are per run, not per set.", '']
    (output / 'report.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'no_drift_no_fill')
    parser.add_argument('--runs', type=int, default=RUNS)
    args = parser.parse_args()
    main(args.output, args.runs)
