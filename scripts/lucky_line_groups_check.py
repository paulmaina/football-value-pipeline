"""Lucky_Picks plus lines first (Paul, 16 Dec 2026; lucky-picks-v6): the checks of the release PR. Report only, no
result is read.

1. Replay: every archived run that wrote raw/lucky_picks.csv, drawn again from its own written master under its recorded
   rule with the code before the change (--code-before, a git ref) and the new code, compared byte for byte on this
   machine (scripts/lucky_tiers_check.py `replay`).
2. Every archived v28 run rebuilt from its own forecasts under today's list rules (scripts/lucky_tiers_check.py
   `rebuilt_master`), then drawn under lucky-picks-v4 and v5 with the code before the change and the new code (must be
   the same bytes) and under lucky-picks-v6. Per run: plus lines (+0.25 and above for the backed team) in the master, in
   Lucky_Picks under v5 and under v6, the v6 picks from each draw group, and the plus lines that could be drawn.

    python scripts/lucky_line_groups_check.py --code-before 3bc27a9e3 --output evaluation/lucky_tiers
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / 'scripts', ROOT):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import lucky_tiers_check as tiers_check  # noqa: E402
import research_fill_policy as study  # noqa: E402

WANTED = 6
SAME = 'byte_identical_to_the_code_before'


def compare(sha: str, rules: dict, ref: str) -> dict:
    import lucky_picks
    run = tiers_check.rebuilt_master(sha, rules)
    if run['note'] != 'rebuilt':
        return {'note': run['note']}
    frame, generated = run['frame'], run['summary']['generated_at_utc']
    config, before = lucky_picks.load_config(), tiers_check.before_module(ref)
    v4, v5, v6 = lucky_picks.tiered_versions(config)
    draws = {rule: lucky_picks.draw(frame, generated, config, rule=rule) for rule in (v4, v5, v6)}
    records = {rule: f.astype(object).where(f.notna(), None).to_dict('records') for rule, f in draws.items()}
    identity = lambda r: (str(r['kickoff_utc']), r['home_team'], r['away_team'], r['market'])
    plus = lambda rows: sum(lucky_picks.line_group(r) == lucky_picks.PLUS for r in rows)
    tiers = lucky_picks.tier_summary(draws[v6], frame, lucky_picks.tiered_config(config, v6))
    lines, groups = tiers['line_groups'], tiers['draw_groups']
    master = lucky_picks.master_picks(frame)
    old = {identity(r) for r in records[v5]}
    score = lambda rows: sum(r['lucky_score'] for r in rows)
    return {'note': 'rebuilt', 'generated_at_utc': generated,
            SAME: {rule: tiers_check.csv_bytes(before.draw(frame, generated, rule=rule))
                   == tiers_check.csv_bytes(draws[rule]) for rule in (v4, v5)},
            'master_picks': len(master), 'master_plus': plus(master),
            'plus_available': lines['master'][lucky_picks.PLUS] + lines['outside_the_master'][lucky_picks.PLUS],
            'v5_picks': len(records[v5]), 'v5_plus': plus(records[v5]), 'v5_score_sum': score(records[v5]),
            'v6_picks': len(records[v6]), 'v6_plus': plus(records[v6]), 'v6_score_sum': score(records[v6]),
            'v6_outside_the_master': tiers['drawn_outside_the_master'],
            'v6_draw_groups': groups['drawn'], 'master_draw_groups': groups['master'],
            'picks_changed': sum(identity(r) not in old for r in records[v6]),
            'two_picks_from_one_match': len({identity(r)[:3] for r in records[v6]}) != len(records[v6])}


def report(results: dict) -> str:
    replayed, runs = results['replay'], results['runs']
    n = len(runs)
    total = lambda key: sum(r[key] for r in runs)
    count = lambda test: sum(bool(test(r)) for r in runs)
    share = lambda a, b: f'{a} ({100 * a / b:.0f}%)' if b else str(a)
    mean = lambda v: f"{100 * total(f'{v}_score_sum') / total(f'{v}_picks'):.1f}%"
    names = list(runs[0]['v6_draw_groups'])
    out = ['# Lucky_Picks: plus lines first, then research agreement (lucky-picks-v6)', '',
           "Paul's direct change of 16 Dec 2026. A plus line is +0.25 or above for the backed team; AH 0 and minus lines "
           'are "other". Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". Built by '
           '`scripts/lucky_line_groups_check.py`; figures in `line_groups.json`. No result is read.', '',
           '## Replay', '',
           f'- {sum(r[SAME] for r in replayed)} of {len(replayed)} runs that wrote Lucky_Picks draw byte for byte the '
           'same with the code before this change and the new code, each under its own rule.',
           *[f'- `{rule}` on the {n} rebuilt runs: {count(lambda r, rule=rule: r[SAME][rule])} draw byte for byte the '
             'same with both.' for rule in runs[0][SAME]], '',
           f'## The {n} archived runs, v5 against v6', '', '| | master | Lucky_Picks v5 | Lucky_Picks v6 |',
           '|---|---|---|---|',
           f"| picks | {total('master_picks')} | {total('v5_picks')} | {total('v6_picks')} |",
           f"| plus lines | {share(total('master_plus'), total('master_picks'))} | "
           f"{share(total('v5_plus'), total('v5_picks'))} | {share(total('v6_plus'), total('v6_picks'))} |",
           f"| runs with six plus lines | | {count(lambda r: r['v5_plus'] == WANTED)} | "
           f"{count(lambda r: r['v6_plus'] == WANTED)} |",
           f"| runs with fewer than six picks | | {count(lambda r: r['v5_picks'] < WANTED)} | "
           f"{count(lambda r: r['v6_picks'] < WANTED)} |",
           f"| mean score (market no-loss) | | {mean('v5')} | {mean('v6')} |", '',
           f"- Fewer than six plus lines available (master and qualifying top-up): "
           f"{count(lambda r: r['plus_available'] < WANTED)} of {n} runs.",
           f"- Picks in v6 that v5 did not draw: {total('picks_changed')}, in "
           f"{count(lambda r: r['picks_changed'])} runs. From outside the master: {total('v6_outside_the_master')}. "
           f"Runs with two picks from one match: {total('two_picks_from_one_match')}.", '',
           '| draw group | master picks | Lucky picks v6 | runs that used it |', '|---|---|---|---|',
           *[f"| {g} | {sum(r['master_draw_groups'][g] for r in runs)} | {sum(r['v6_draw_groups'][g] for r in runs)} | "
             f"{count(lambda r, g=g: r['v6_draw_groups'][g])} |" for g in names], '',
           'Per run (draw groups in order: ' + ', '.join(names) + '):', '',
           '| run (UTC) | master picks | master plus lines | plus lines available | v5 plus lines / picks | '
           'v6 plus lines / picks | v6 by draw group |', '|---|---|---|---|---|---|---|']
    out += [f"| {r['generated_at_utc'][:16]} | {r['master_picks']} | {r['master_plus']} | {r['plus_available']} | "
            f"{r['v5_plus']} / {r['v5_picks']} | {r['v6_plus']} / {r['v6_picks']} | "
            f"{' / '.join(str(r['v6_draw_groups'][g]) for g in names)} |" for r in runs]
    return '\n'.join(out).rstrip() + '\n'


def main(argv=None) -> None:
    import performance_tracking as pt
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--code-before', required=True, help='git ref of the code before the change')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    shas = [meta['git_commit_sha'] for meta, _, _ in pt.snapshots(tiers_check.OUTPUT)]
    rules = study.today_settings()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        raw = list(pool.map(compare, shas, [rules] * len(shas), [args.code_before] * len(shas)))
    results = {'code_before': args.code_before, 'replay': tiers_check.replay(args.code_before),
               'runs': sorted((r for r in raw if r['note'] == 'rebuilt'), key=lambda r: r['generated_at_utc'])}
    (args.output / 'line_groups.json').write_text(json.dumps(results, indent=1, default=str) + '\n',
                                                  encoding='utf-8', newline='\n')
    (args.output / 'line_groups.md').write_text(report(results), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
