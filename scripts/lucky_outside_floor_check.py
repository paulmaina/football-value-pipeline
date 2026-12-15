"""Lucky_Picks top-up floor (Paul, 15 Dec 2026; lucky-picks-v5): the checks of the release PR. Report only, no result
is read.

1. Replay: every archived run that wrote raw/lucky_picks.csv, drawn again from its own written master under its recorded
   rule with the code before the change (--code-before, a git ref) and the new code, compared byte for byte on this
   machine (scripts/lucky_tiers_check.py `replay`).
2. Every archived v28 run rebuilt from its own forecasts under today's list rules (scripts/lucky_tiers_check.py
   `rebuilt_master`), then drawn three times: lucky-picks-v4 with the code before the change, lucky-picks-v4 with the new
   code (must be the same bytes) and lucky-picks-v5. Reported: the picks v5 drops, any pick it draws instead, and the
   runs that fall below six.

    python scripts/lucky_outside_floor_check.py --code-before 2f0e115be --output evaluation/lucky_tiers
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


def compare(sha: str, rules: dict, ref: str) -> dict:
    import lucky_picks
    import master_reconciliation as mr
    run = tiers_check.rebuilt_master(sha, rules)
    if run['note'] != 'rebuilt':
        return {'note': run['note']}
    frame, generated = run['frame'], run['summary']['generated_at_utc']
    config = lucky_picks.load_config()
    v4, v5 = config['tiers']['version'], config['tiers']['outside_floor']['version']
    before = tiers_check.before_module(ref).draw(frame, generated, rule=v4)
    old, new = (lucky_picks.draw(frame, generated, config, rule=rule) for rule in (v4, v5))
    records = lambda f: f.astype(object).where(f.notna(), None).to_dict('records')
    identity = lambda r: (str(r['kickoff_utc']), r['home_team'], r['away_team'], r['market'])
    told = lambda r: {'kickoff_utc': str(r['kickoff_utc']), 'league': r['league'],
                      'match': f"{r['home_team']} v {r['away_team']}", 'market': r['market'],
                      'tier': r['lucky_tier'], 'from': r['lucky_from'], 'market_no_loss': mr.market_no_loss(r)}
    olds, news = records(old), records(new)
    kept, had = {identity(r) for r in news}, {identity(r) for r in olds}
    return {'note': 'rebuilt', 'generated_at_utc': generated,
            'v4_byte_identical_to_the_code_before': tiers_check.csv_bytes(before) == tiers_check.csv_bytes(old),
            'v4_picks': len(olds), 'v5_picks': len(news),
            'v4_outside': sum(r['lucky_from'] == lucky_picks.OUTSIDE for r in olds),
            'v5_outside': sum(r['lucky_from'] == lucky_picks.OUTSIDE for r in news),
            'dropped': [told(r) for r in olds if identity(r) not in kept],
            'added': [told(r) for r in news if identity(r) not in had]}


def report(results: dict) -> str:
    replayed, runs = results['replay'], results['runs']
    key = 'byte_identical_to_the_code_before'
    same = sum(r[key] for r in replayed)
    total = lambda f: sum(f(r) for r in runs)
    dropped, added = total(lambda r: len(r['dropped'])), total(lambda r: len(r['added']))
    short = [r for r in runs if r['v4_picks'] >= WANTED > r['v5_picks']]
    changed = [r for r in runs if r['dropped'] or r['added']]
    shorter = [r for r in changed if r['v5_picks'] < r['v4_picks']]
    out = ["# Lucky_Picks: the top-up meets the master's research-fill floor (lucky-picks-v5)", '',
           "Paul's direct change of 15 Dec 2026: a pick from outside the master that only the research list nominated "
           f"needs a market no-loss of at least {results['floor']:.0%} on that line. Built by "
           '`scripts/lucky_outside_floor_check.py`; figures in `outside_floor.json`. No result is read.', '',
           '## Replay', '',
           f'- {same} of {len(replayed)} runs that wrote Lucky_Picks draw byte for byte the same with the code before '
           'this change and the new code, each under its own rule.',
           f"- `lucky-picks-v4` on the {len(runs)} rebuilt runs: {total(lambda r: r['v4_' + key])} draw byte for byte "
           'the same with both.', '',
           f"## The {len(runs)} archived runs, v4 against v5", '', '| | v4 | v5 |', '|---|---|---|',
           f"| Lucky picks | {total(lambda r: r['v4_picks'])} | {total(lambda r: r['v5_picks'])} |",
           f"| from outside the master | {total(lambda r: r['v4_outside'])} | {total(lambda r: r['v5_outside'])} |",
           f"| runs with picks from outside the master | {total(lambda r: r['v4_outside'] > 0)} | "
           f"{total(lambda r: r['v5_outside'] > 0)} |",
           f"| runs with fewer than six | {total(lambda r: r['v4_picks'] < WANTED)} | "
           f"{total(lambda r: r['v5_picks'] < WANTED)} |", '',
           f'- Picks dropped: {dropped}; drawn instead: {added}; runs changed: {len(changed)}.',
           f'- Runs that fall from six to fewer: {len(short)}. Runs left with fewer picks than under v4: '
           f'{len(shorter)}.', '']
    if changed:
        out += ['| run (UTC) | picks v4 → v5 | dropped (market no-loss) | drawn instead |', '|---|---|---|---|']
        show = lambda rows: '; '.join(
            f"{r['match']}, {r['market']} "
            f"({'none' if r['market_no_loss'] is None else format(100 * r['market_no_loss'], '.1f') + '%'})"
            for r in rows) or '—'
        out += [f"| {r['generated_at_utc'][:16]} | {r['v4_picks']} → {r['v5_picks']} | {show(r['dropped'])} | "
                f"{show(r['added'])} |" for r in changed]
    return '\n'.join(out).rstrip() + '\n'


def main(argv=None) -> None:
    import lucky_picks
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
    results = {'code_before': args.code_before,
               'floor': lucky_picks.load_config()['tiers']['outside_floor']['min_market_no_loss'],
               'replay': tiers_check.replay(args.code_before),
               'runs': sorted((r for r in raw if r['note'] == 'rebuilt'), key=lambda r: r['generated_at_utc'])}
    (args.output / 'outside_floor.json').write_text(json.dumps(results, indent=1, default=str) + '\n',
                                                    encoding='utf-8', newline='\n')
    (args.output / 'outside_floor.md').write_text(report(results), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
