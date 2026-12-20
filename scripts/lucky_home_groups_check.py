"""Lucky_Picks: home picks move up (Paul, 20 Dec 2026; lucky-picks-v11, a direct change): the check of its PR, report
only.

Every archived run with the Asian-handicap-only master (14 Dec 2026 on) is drawn from its own archived master file, as
the master ran, under lucky-picks-v10 (home picks reordered inside a draw group only) and lucky-picks-v11 (a home pick
within 2 points of an earlier group's weakest away pick is drawn in that group), with the run's own seed
(lucky_picks.seed) and without the set lock, so the counts are per run, not per set. For each: the master's home and
away picks, each rule's home and away picks, the picks that differ and whether the set is short of nine. No result is
read and the master is not selected again.

    python scripts/lucky_home_groups_check.py --output evaluation/lucky_home_groups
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
import master_shortlist as ms  # noqa: E402

SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
BEFORE, AFTER = 'lucky-picks-v10', 'lucky-picks-v11'
NINE = 9


def runs():
    """(metadata, master frame) of every archived run with the Asian-handicap-only master, oldest first."""
    found = []
    for folder in SNAPSHOTS.iterdir():
        meta_path, master_path, summary_path = (folder / 'metadata.json', folder / ms.FILE,
                                                folder / 'selection_summary.json')
        if not (meta_path.exists() and master_path.exists() and summary_path.exists()):
            continue
        summary = json.loads(summary_path.read_text(encoding='utf-8'))
        if not ms.recorded_ah_only(summary.get('master_shortlist')):
            continue
        try:
            frame = pd.read_csv(master_path, low_memory=False)
        except pd.errors.EmptyDataError:
            continue
        found.append((json.loads(meta_path.read_text(encoding='utf-8')), frame))
    return sorted(found, key=lambda item: item[0]['generated_at_utc'])


def sides(rows) -> dict:
    found = [lucky_picks.backed_side(r) for r in rows]
    return {'home': found.count('home'), 'away': found.count('away')}


def main(output: Path) -> None:
    config = lucky_picks.load_config()
    per_run = []
    for meta, frame in runs():
        generated = meta['generated_at_utc']
        version = lucky_picks.master_version(frame)
        seed = lucky_picks.seed(generated, version)
        drawn = {rule: lucky_picks.draw(frame, generated, config, version=version, rule=rule,
                                        run_seed=seed).to_dict('records') for rule in (BEFORE, AFTER)}
        master = [r for r in frame.astype(object).where(frame.notna(), None).to_dict('records')
                  if r.get('new_master_decision') == 'SHORTLISTED']
        names = {rule: {lucky_picks._identity(r) for r in rows} for rule, rows in drawn.items()}
        moved = [r for r in drawn[AFTER] if lucky_picks.backed_side(r) == 'home'
                 and r['lucky_draw_group'] != lucky_picks.safety_group(r, lucky_picks.tiered_config(
                     config, AFTER)['tiers']) if r.get('lucky_score') is not None]
        per_run.append({
            'generated_at_utc': generated, 'master_picks': len(master), 'master_home': sides(master)['home'],
            'master_away': sides(master)['away'],
            **{f'{key}_{part}': value for key, rule in (('v10', BEFORE), ('v11', AFTER))
               for part, value in (('picks', len(drawn[rule])), *sides(drawn[rule]).items())},
            'v11_home_moved_up': len(moved),
            'picks_changed': len(names[AFTER] - names[BEFORE])})
    keys = [k for k in per_run[0] if k != 'generated_at_utc'] if per_run else []
    totals = {'runs': len(per_run), 'first_run': per_run[0]['generated_at_utc'] if per_run else None,
              'last_run': per_run[-1]['generated_at_utc'] if per_run else None,
              **{k: sum(e[k] for e in per_run) for k in keys},
              'runs_changed': sum(e['picks_changed'] > 0 for e in per_run),
              **{f'runs_short_of_nine_{k}': sum(e[f'{k}_picks'] < NINE for e in per_run) for k in ('v10', 'v11')},
              **{f'runs_without_a_home_pick_{k}': sum(e[f'{k}_picks'] > 0 and e[f'{k}_home'] == 0 for e in per_run)
                 for k in ('v10', 'v11')}}
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps({'totals': totals, 'runs': per_run}, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
    t = totals
    lines = ['# Lucky_Picks: home picks move up (lucky-picks-v11): replay', '',
             f"{t['runs']} archived runs with the Asian-handicap-only master, {str(t['first_run'])[:16]} to "
             f"{str(t['last_run'])[:16]} UTC, each drawn from its own master file as the master ran, under {BEFORE} "
             f"and {AFTER}, with the run's own seed and without the set lock (counts per run, not per set). No result "
             'is read.', '',
             '| | master | v10 | v11 |', '|---|---|---|---|',
             f"| picks | {t['master_picks']} | {t['v10_picks']} | {t['v11_picks']} |",
             f"| home picks | {t['master_home']} | {t['v10_home']} | {t['v11_home']} |",
             f"| away picks | {t['master_away']} | {t['v10_away']} | {t['v11_away']} |",
             f"| runs short of nine picks | | {t['runs_short_of_nine_v10']} | {t['runs_short_of_nine_v11']} |",
             f"| runs with picks but no home pick | | {t['runs_without_a_home_pick_v10']} | "
             f"{t['runs_without_a_home_pick_v11']} |", '',
             f"Under {AFTER}, {t['v11_home_moved_up']} drawn home picks were drawn in an earlier group than their own; "
             f"{t['picks_changed']} picks differ from {BEFORE} across {t['runs_changed']} runs. The rule never adds or "
             'removes a pick from the pool, so the number of picks and the runs short of nine stay the same.', '',
             '| run (UTC) | master home / away | v10 home / away | v11 home / away | changed |', '|---|---|---|---|---|']
    for e in per_run:
        lines.append(f"| {e['generated_at_utc'][:16]} | {e['master_home']} / {e['master_away']} | "
                     f"{e['v10_home']} / {e['v10_away']} | {e['v11_home']} / {e['v11_away']} | {e['picks_changed']} |")
    (output / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'lucky_home_groups')
    main(parser.parse_args().output)
