"""Lucky_Picks, one set per betting round (Paul, 17 Dec 2026; lucky-picks-v7): the checks of the release PR. Report
only, no result is read (a set ends 2 h 15 min after its last kickoff here, never at a recorded result).

1. Replay: every archived run that wrote raw/lucky_picks.csv, drawn again from its own written master under its recorded
   rule with the code before the change (--code-before, a git ref) and the new code, compared byte for byte on this
   machine (scripts/lucky_tiers_check.py `replay`); the rebuilt runs of step 2 too, under lucky-picks-v4, v5 and v6.
2. Every archived v28 run rebuilt from its own forecasts under today's list rules (scripts/lucky_tiers_check.py
   `rebuilt_master`), drawn under v6 (each run by itself) and v7 (the sets carried from run to run). Between two runs
   of one set before its lock: how many picks changed under each rule, and v7's recorded reasons. Per EAT kickoff day:
   how many picks v6's grading counts (the newest run's pick per match) and v7's (each set's frozen picks).

    python scripts/lucky_sets_check.py --code-before 9e4100abc --output evaluation/lucky_tiers
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / 'scripts', ROOT):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import lucky_tiers_check as tiers_check  # noqa: E402
import research_fill_policy as study  # noqa: E402

SAME = 'byte_identical_to_the_code_before'
NEEDED = ['league', 'home_team', 'away_team', 'kickoff_utc', 'market', 'bookmaker', 'offered_decimal_odds']


def rebuild(sha: str, rules: dict, ref: str) -> dict:
    """One run's master under today's rules, its v6 draw, and whether the earlier rules draw the same bytes."""
    import lucky_picks
    run = tiers_check.rebuilt_master(sha, rules)
    if run['note'] != 'rebuilt':
        return {'note': run['note']}
    frame, generated = run['frame'], run['summary']['generated_at_utc']
    before, earlier = tiers_check.before_module(ref), lucky_picks.tiered_versions(lucky_picks.load_config())[:3]
    draws = {rule: lucky_picks.draw(frame, generated, rule=rule) for rule in earlier}
    return {'note': 'rebuilt', 'sha': sha, 'generated_at_utc': generated, 'frame': frame,
            'decisions': run['decisions'].loc[:, NEEDED],
            'predictions': run['predictions'].loc[:, NEEDED[:4]],
            SAME: {rule: tiers_check.csv_bytes(before.draw(frame, generated, rule=rule))
                   == tiers_check.csv_bytes(drawn) for rule, drawn in draws.items()},
            'v6': [{k: r[k] for k in NEEDED} for r in draws[earlier[-1]].to_dict('records')]}


def moved(old: list, new: list) -> int:
    """Places whose pick changed: replaced, filled or left empty."""
    import lucky_picks
    a, b = ({lucky_picks._identity(r) for r in rows} for rows in (old, new))
    return max(len(a - b), len(b - a))


def chain(runs: list, archive: dict) -> dict:
    """v7 over the runs in order, beside each run's own v6 draw."""
    import lucky_picks
    import lucky_sets
    from performance_tracking import MIN_LEAD_MINUTES, fixture_key
    from price_edge_tracking import latest_per_fixture
    config, previous, pairs, records = lucky_picks.load_config(), None, [], []
    for i, run in enumerate(runs):
        record = lucky_sets.advance(run['frame'], run['generated_at_utc'], config, previous, run['decisions'],
                                    run['predictions'])
        wrong = lucky_sets.check(record, run['frame'], config)
        if wrong:
            raise AssertionError((run['generated_at_utc'], wrong))
        if record['changed_since_utc'] is not None:
            pairs.append({'from_utc': previous['generated_at_utc'], 'to_utc': record['generated_at_utc'],
                          'v6_changed': moved(runs[i - 1]['v6'], run['v6']), 'v7_changed': len(record['changes']),
                          'v6_picks': len(run['v6']), 'v7_picks': len(record['picks']),
                          'changes': [{k: c[k] for k in ('out', 'in', 'reason', 'text')} for c in record['changes']]})
        records.append(record)
        previous = record
    lead = pd.Timedelta(minutes=MIN_LEAD_MINUTES)

    def counted(meta: dict, rows: list) -> list:
        made = max(pd.Timestamp(meta['captured_at_utc']), pd.Timestamp(meta['generated_at_utc']))
        return [{**r, 'snapshot_generated_utc': meta['generated_at_utc']} for r in rows
                if made <= pd.Timestamp(r['kickoff_utc']) - lead]
    metas = [archive[r['sha']] for r in runs]
    old = latest_per_fixture([r for meta, run in zip(metas, runs) for r in counted(meta, run['v6'])])
    frozen = [(meta, counted(meta, rows)) for meta, rows in lucky_sets.frozen(zip(metas, records))]
    new = [r for _, rows in frozen for r in rows]
    day = lambda r: lucky_sets.eat_date(r['kickoff_utc'])
    per_day = {name: Counter(day(r) for r in rows) for name, rows in (('v6', old), ('v7', new))}
    return {'pairs': pairs, 'status': dict(Counter(r['status'] for r in records)),
            'sets': [{'first_run_utc': rows[0]['lucky_set_start_utc'], 'frozen_run_utc': meta['generated_at_utc'],
                      'picks': len(rows)} for meta, rows in frozen if rows],
            'one_pick_per_match_in_v7': len({fixture_key(r) for r in new}) == len(new),
            'graded_per_day': [{'day': d, 'v6': per_day['v6'][d], 'v7': per_day['v7'][d]}
                               for d in sorted(set(per_day['v6']) | set(per_day['v7']))]}


def report(results: dict) -> str:
    replayed, runs, found = results['replay'], results['runs'], results['chain']
    pairs, days = found['pairs'], found['graded_per_day']
    reasons = Counter(c['reason'] for p in pairs for c in p['changes'])
    total = lambda rows, key: sum(r[key] for r in rows)
    quiet = lambda key: sum(p[key] == 0 for p in pairs)
    most = lambda key: max((d[key] for d in days), default=0)
    out = ['# Lucky_Picks: one set per betting round (lucky-picks-v7)', '',
           "Paul's direct change of 17 Dec 2026. Built by `scripts/lucky_sets_check.py`; figures in `sets.json`. No "
           'result is read.', '', '## Replay', '',
           f'- {sum(r[SAME] for r in replayed)} of {len(replayed)} runs that wrote Lucky_Picks draw byte for byte the '
           'same with the code before this change and the new code, each under its own rule.',
           *[f'- `{rule}` on the {len(runs)} rebuilt runs: {sum(r[SAME][rule] for r in runs)} draw byte for byte the '
             'same with both.' for rule in runs[0][SAME]], '',
           '## Picks that changed between runs, before a set\'s first kickoff', '',
           f"{len(runs)} archived runs, rebuilt under today's list rules, give {len(found['sets'])} sets and "
           f'{len(pairs)} reruns of a set that was still open.', '', '| | v6 | v7 |', '|---|---|---|',
           f"| picks that changed | {total(pairs, 'v6_changed')} | {total(pairs, 'v7_changed')} |",
           f"| picks shown on those reruns | {total(pairs, 'v6_picks')} | {total(pairs, 'v7_picks')} |",
           f"| reruns with no change | {quiet('v6_changed')} | {quiet('v7_changed')} |", '',
           '| v7 reason | picks |', '|---|---|', *[f'| {r} | {n} |' for r, n in reasons.most_common()], '',
           '## Picks graded', '', f"| | v6 | v7 |", '|---|---|---|',
           f"| picks graded | {total(days, 'v6')} | {total(days, 'v7')} |",
           f"| mean per day with a pick | {total(days, 'v6') / len(days):.1f} | {total(days, 'v7') / len(days):.1f} |",
           f"| most on one day | {most('v6')} | {most('v7')} |", '',
           'A day is the EAT date of the kickoff, so a v7 set that runs past midnight counts on two days, and one day '
           'can hold parts of two sets.', '', '| day (EAT) | v6 | v7 |', '|---|---|---|',
           *[f"| {d['day']} | {d['v6']} | {d['v7']} |" for d in days], '', '## Every rerun of an open set', '',
           '| from (UTC) | to (UTC) | v6 changed | v7 changed | why (v7) |', '|---|---|---|---|---|',
           *[f"| {p['from_utc'][:16]} | {p['to_utc'][:16]} | {p['v6_changed']} | {p['v7_changed']} | "
             f"{'; '.join(c['text'] for c in p['changes']) or 'no change'} |" for p in pairs]]
    return '\n'.join(out) + '\n'


def main(argv=None) -> None:
    import performance_tracking as pt
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--code-before', required=True, help='git ref of the code before the change')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    archive = {meta['git_commit_sha']: meta for meta, _, _ in pt.snapshots(tiers_check.OUTPUT)}
    rules = study.today_settings()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        raw = list(pool.map(rebuild, archive, [rules] * len(archive), [args.code_before] * len(archive)))
    runs = sorted((r for r in raw if r['note'] == 'rebuilt'), key=lambda r: r['generated_at_utc'])
    results = {'code_before': args.code_before, 'replay': tiers_check.replay(args.code_before),
               'runs': [{k: r[k] for k in ('generated_at_utc', SAME)} for r in runs], 'chain': chain(runs, archive)}
    (args.output / 'sets.json').write_text(json.dumps(results, indent=1, default=str) + '\n', encoding='utf-8',
                                           newline='\n')
    (args.output / 'sets.md').write_text(report(results), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
