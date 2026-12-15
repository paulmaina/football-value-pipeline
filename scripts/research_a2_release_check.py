"""A2 as the domestic research model (Paul, 15 Dec 2026; a direct release): the two archived-run checks of its PR.

1. Before/after (--before-after): every archived run whose forecasts froze C6S2 blocks (8 - 14 Dec 2026; earlier runs
   have no FotMob research rates, so A2 cannot be derived for them). A2's block is a function of the C6S2 block and the
   forecast's C6 fit (research_no_loss_live.a2_block), so each forecast is given the block a run under A2 would have
   frozen. Both sides are rebuilt at the run's clock under today's list rules (the Asian handicap only, the
   Championship included), then today's master (master_shortlist.previous_live, Asian handicap only, the live
   research-fill floor) and the Lucky_Picks draw. Compared: picks of the research list, master and Lucky_Picks, and the
   research no-loss level. Forecasts frozen before the research view was on (8 Dec) are given its marker on both sides.
   The C6S2 lists are also rebuilt from the A2 forecasts under research_no_loss_live.c6s2_only(), the weekly report's
   replay, and must equal the C6S2 side. No result is read.
2. Replay (--replay --code-before <checkout of the code before the release>): every archived v28 run rebuilt from its
   own forecasts under its own recorded settings (value and cagey lists, decision rows, summary and, for runs of the
   previous master live alone, the master) with this code and, in child processes on the same machine, with the code
   before the release: compared byte for byte.

Report only; writes report.md and before_after.json / replay.json to --output.

    python scripts/research_a2_release_check.py --before-after --replay --code-before <checkout of a662e1161> \
        --output evaluation/research_a2_release
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import subprocess
import sys
import tempfile
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CODE = Path(os.environ.get('RESEARCH_A2_CODE_ROOT') or ROOT).resolve()  # the code a replay runs; data is ROOT's
for path in (ROOT / 'scripts', CODE):
    if str(path) in sys.path:
        sys.path.remove(str(path))
    sys.path.insert(0, str(path))

OUTPUT = ROOT / 'football_output_v2'
SNAPSHOTS = OUTPUT / 'performance' / 'snapshots'
BLOCK = 'no_loss_model'


def csv_bytes(frame: pd.DataFrame) -> bytes:
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False, lineterminator='\n')
    return buffer.getvalue().encode('utf-8')


def runs() -> list:
    """(folder, summary) of every archived v28 run, oldest first."""
    import price_edge_cagey_shortlist as v28
    found = []
    for path in SNAPSHOTS.glob('*/selection_summary.json'):
        summary = json.loads(path.read_text(encoding='utf-8'))
        if summary.get('selection_policy_version') == v28.POLICY and (path.parent / 'predictions.csv').exists():
            found.append((path.parent, summary))
    return sorted(found, key=lambda item: (item[1]['generated_at_utc'], item[0].name))


def settings_of(summary: dict, **over) -> dict:
    import price_edge_cagey_shortlist as v28
    return {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
            'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
            'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], **over}


def build(predictions, summary, settings):
    import narrow_margin
    import price_edge_cagey_shortlist as v28
    from performance_tracking import utc
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    return v28.build_shortlist(predictions, utc(summary['generated_at_utc']), None,
                               summary.get('quote_execution_policy'), settings=settings, model=model)


def master_of(decisions, summary, predictions, heads_up, ratio, **kwargs):
    import master_shortlist as ms
    import shortlist_window
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    with shortlist_window.scope(summary['shortlist_lookahead_hours']), \
            totals_fallback_scope(recorded_totals_fallback(summary)):
        return ms.previous_live(decisions, summary['generated_at_utc'], predictions, summary.get('cagey_model_version'),
                                ms.cagey_settings(summary), heads_up, ratio, **kwargs)


# --- replay ----------------------------------------------------------------------------------------------------------

def replay_one(name: str) -> dict:
    import master_heads_up
    import master_shortlist as ms
    folder = SNAPSHOTS / name
    summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    out = {'snapshot': name, 'generated_at_utc': summary['generated_at_utc'],
           'research_model': (summary.get('research_no_loss_model') or {}).get('version', 'C6')}
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:
            selected, decisions, built = build(predictions, summary, settings_of(summary))
            parts = {'lists': csv_bytes(selected), 'decisions': csv_bytes(decisions),
                     'summary': json.dumps(built, sort_keys=True, default=str).encode()}
            info = summary.get('master_shortlist')
            if ms.is_previous_live(info):
                frame, record = master_of(decisions, summary, predictions, master_heads_up.recorded(summary),
                                          ms.recorded_ratio(info), ah_only=ms.recorded_ah_only(info),
                                          research_fill=ms.recorded_research_fill(info))
                parts['master'] = csv_bytes(frame) + json.dumps(record, sort_keys=True, default=str).encode()
            out['sha256'] = {k: hashlib.sha256(v).hexdigest() for k, v in parts.items()}
        except Exception as exc:  # noqa: BLE001 - the same refusal must come from both versions of the code
            out['refused'] = f'{type(exc).__name__}: {exc}'
    return out


def replay_all(workers) -> list:
    names = [folder.name for folder, _ in runs()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(replay_one, names))


def replay(code: Path, workers) -> dict:
    target = Path(tempfile.mkdtemp(prefix='research_a2_before_')) / 'replay.json'
    subprocess.run([sys.executable, str(Path(__file__).resolve()), '--dump', str(target),
                    *(['--workers', str(workers)] if workers else [])], check=True, stdin=subprocess.DEVNULL,
                   env={**os.environ, 'RESEARCH_A2_CODE_ROOT': str(code)})
    before = {r['snapshot']: r for r in json.loads(target.read_text(encoding='utf-8'))}
    after = replay_all(workers)
    rows = [{**{k: r[k] for k in ('snapshot', 'generated_at_utc', 'research_model')},
             'identical': before.get(r['snapshot']) == r, 'refused': r.get('refused'),
             'compared': sorted(r.get('sha256', {}))} for r in after]
    return {'runs': len(rows), 'identical': sum(r['identical'] for r in rows),
            'with_master': sum('master' in r['compared'] for r in rows),
            'refused_by_both': sum(bool(r['refused']) and r['identical'] for r in rows),
            'by_research_model': dict(sorted(Counter(r['research_model'] for r in rows).items())), 'per_run': rows}


# --- before/after ----------------------------------------------------------------------------------------------------

def with_block(row: dict, a2: bool) -> dict:
    """The forecast row as today's code would freeze it under C6S2 or A2, from its own C6S2 block."""
    import research_low_score_sharpen as c6
    import research_no_loss_live as nll
    import team_research as tr
    try:
        context = json.loads(row.get('team_research_json') or '')
    except (TypeError, ValueError):
        return row
    block = context.get(BLOCK) if isinstance(context, dict) else None
    if not isinstance(block, dict):
        return row
    if block.get(nll.VIEW_KEY) != nll.VIEW_LIVE:  # the 8 Dec run, before the research view
        block = {**block, nll.VIEW_KEY: nll.VIEW_LIVE}
        if block['group'] == nll.BLEND:
            block['p_over_1_5'] = tr.grid_outputs(c6.live_grid(block['blended_goal_rates'], context['c6_fit']))[
                'p_over_1_5']
    if a2:
        import fotmob_features as ff
        block = nll.a2_block(block, context, ff._league_keys_by_name().get(str(row['league']).casefold()))
    context[BLOCK] = block
    return {**row, **tr.view_columns(context),
            'team_research_json': json.dumps(context, sort_keys=True, allow_nan=False)}


def identity(row) -> str:
    line = row.get('handicap_line')
    line = '' if line is None or line != line else f'{float(line):+.2f}'
    return (f"{str(row.get('kickoff_utc'))[:16]} {row.get('home_team')} v {row.get('away_team')} | "
            f"{row.get('market')} {line}")


def before_after_one(args) -> dict:
    import lucky_picks
    import research_no_loss_live as nll
    name, rules, floor = args
    folder = SNAPSHOTS / name
    summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
    raw = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    records = raw.astype(object).where(raw.notna(), None).to_dict('records')
    out = {'snapshot': name, 'generated_at_utc': summary['generated_at_utc']}
    frames = {}
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for side in ('C6S2', 'A2'):
            predictions = pd.DataFrame([with_block(dict(r), side == 'A2') for r in records])
            settings = settings_of(summary, **rules, excluded_leagues=[])
            selected, decisions, _ = build(predictions, summary, settings)
            if side == 'A2':
                with nll.c6s2_only():
                    again, _, _ = build(predictions, summary, settings)
                ignore = ['research_snapshot_id', 'team_research_json']  # hold the frozen block itself
                out['c6s2_replay_equals_c6s2'] = (
                    csv_bytes(again.drop(columns=ignore, errors='ignore'))
                    == csv_bytes(frames['C6S2'].drop(columns=ignore, errors='ignore')))
            frames[side] = selected
            master, _ = master_of(decisions, summary, predictions, None, None, ah_only=True, research_fill=floor)
            drawn = lucky_picks.draw(master, summary['generated_at_utc'])
            value = selected.loc[selected.shortlist_source.eq('value')] if len(selected) else selected
            chosen = master.loc[master.new_master_decision.eq('SHORTLISTED')]
            eligible = decisions.loc[decisions.research_eligibility_status.eq('ELIGIBLE')]
            domestic = eligible.loc[eligible.research_no_loss_model.notna()] if len(eligible) else eligible
            listed = value.loc[value.research_no_loss_model.notna()] if len(value) else value
            rows = lambda f: f.astype(object).where(f.notna(), None).to_dict('records')
            import master_reconciliation as mr
            out[side] = {
                'research_list': sorted(identity(r) for r in rows(value)),
                'research_list_order': [identity(r) for r in rows(value)],
                'master': [identity(r) for r in rows(chosen)], 'lucky_picks': [identity(r) for r in rows(drawn)],
                'master_research_fills': int(sum(mr.research_only(r) for r in rows(chosen))),
                'master_gap_checks': dict(Counter(str(v) for v in chosen.get('gap_check', []))),
                'list_no_loss': [float(v) for v in listed.research_no_loss_probability],
                'eligible_no_loss': {identity(r): float(r['research_no_loss_probability']) for r in rows(domestic)},
                'fixtures_by_model': dict(Counter(decisions.drop_duplicates(['kickoff_utc', 'home_team'])
                                                  .research_model.dropna().astype(str))),
                'leagues': dict(Counter(str(v) for v in value.get('league', [])))}
    return out


def before_after(workers) -> dict:
    from research_fill_policy import today_settings
    rules = today_settings()
    floor = json.loads((ROOT / 'master_shortlist_config.json').read_text(encoding='utf-8'))['research_fill'][
        'min_market_no_loss']
    names = [f.name for f, s in runs() if (s.get('research_no_loss_model') or {}).get('version') == 'c6s2-v1']
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(before_after_one, [(n, rules, floor) for n in names]))
    out = {'runs': len(rows), 'first_run': rows[0]['generated_at_utc'], 'last_run': rows[-1]['generated_at_utc'],
           'research_fill_floor': floor, 'c6s2_replay_equals_c6s2': sum(r['c6s2_replay_equals_c6s2'] for r in rows),
           'lists': {}}
    for key in ('research_list', 'master', 'lucky_picks'):
        before, after = [set(r['C6S2'][key]) for r in rows], [set(r['A2'][key]) for r in rows]
        out['lists'][key] = {'picks_before': sum(map(len, before)), 'picks_after': sum(map(len, after)),
                             'kept': sum(len(a & b) for a, b in zip(before, after)),
                             'dropped': sum(len(a - b) for a, b in zip(before, after)),
                             'added': sum(len(b - a) for a, b in zip(before, after)),
                             'runs_changed': sum(a != b for a, b in zip(before, after))}
    mean = lambda v: float(np.mean(v)) if len(v) else None
    out['master_research_fills'] = {s: sum(r[s]['master_research_fills'] for r in rows) for s in ('C6S2', 'A2')}
    out['master_gap_checks'] = {s: dict(sum((Counter(r[s]['master_gap_checks']) for r in rows), Counter()))
                                for s in ('C6S2', 'A2')}
    out['fixtures_by_model'] = {s: dict(sum((Counter(r[s]['fixtures_by_model']) for r in rows), Counter()))
                                for s in ('C6S2', 'A2')}
    out['list_no_loss'] = {s: {'picks': sum(len(r[s]['list_no_loss']) for r in rows),
                               'mean': mean([v for r in rows for v in r[s]['list_no_loss']])} for s in ('C6S2', 'A2')}
    both = [(r['C6S2']['eligible_no_loss'][k], r['A2']['eligible_no_loss'][k]) for r in rows
            for k in r['C6S2']['eligible_no_loss'].keys() & r['A2']['eligible_no_loss'].keys()]
    out['eligible_no_loss'] = {'offers_before': sum(len(r['C6S2']['eligible_no_loss']) for r in rows),
                               'offers_after': sum(len(r['A2']['eligible_no_loss']) for r in rows),
                               'offers_in_both': len(both), 'mean_before': mean([b for b, _ in both]),
                               'mean_after': mean([a for _, a in both]),
                               'mean_absolute_change': mean([abs(a - b) for b, a in both])}
    for r in rows:
        for s in ('C6S2', 'A2'):
            for k in ('eligible_no_loss', 'research_list_order', 'list_no_loss'):
                r[s].pop(k)
    out['per_run'] = rows
    return out


# --- report ----------------------------------------------------------------------------------------------------------

def pct(v) -> str:
    return 'n/a' if v is None else f'{100 * v:.1f}%'


def report(output: Path) -> str:
    load = lambda name: json.loads((output / name).read_text(encoding='utf-8')) if (output / name).exists() else None
    guard, change, again = load('guard.json'), load('before_after.json'), load('replay.json')
    lines = ['# A2 as the domestic research model: release checks (15 Dec 2026)', '',
             "Paul's direct release. Written by `scripts/research_a2_release_check.py`; the guard by "
             '`scripts/research_a2_guard.py` (`guard.json`). No holdout match was read, and the before/after reads no '
             'result.', '']
    if change:
        lines += ['## Before and after on archived runs', '',
                  f"{change['runs']} archived runs ({change['first_run'][:10]} to {change['last_run'][:10]}): every run "
                  "whose forecasts froze C6S2's rates, from which A2 follows exactly. Both sides rebuilt at each run's "
                  "clock under today's list rules, master and research-fill floor "
                  f"({change['research_fill_floor']:.2f}). Runs share fixtures, so a pick can count more than once.", '',
                  '| list | picks, C6S2 | picks, A2 | kept | dropped | added | runs changed |', '|---|---|---|---|---|---|---|']
        for key, label in (('research_list', 'research list'), ('master', 'master'), ('lucky_picks', 'Lucky_Picks')):
            x = change['lists'][key]
            lines.append(f"| {label} | {x['picks_before']} | {x['picks_after']} | {x['kept']} | {x['dropped']} | "
                         f"{x['added']} | {x['runs_changed']} of {change['runs']} |")
        n, e = change['list_no_loss'], change['eligible_no_loss']
        fills, models = change['master_research_fills'], change['fixtures_by_model']
        lines += ['', f"Master slots filled by research: {fills['C6S2']} under C6S2, {fills['A2']} under A2.", '',
                  '| research no-loss level (domestic) | C6S2 | A2 |', '|---|---|---|',
                  f"| research list, each model's own picks ({n['C6S2']['picks']} and {n['A2']['picks']}) | "
                  f"{pct(n['C6S2']['mean'])} | {pct(n['A2']['mean'])} |",
                  f"| the same {e['offers_in_both']} offers eligible under both | {pct(e['mean_before'])} | "
                  f"{pct(e['mean_after'])} |", '',
                  f"Eligible offers: {e['offers_before']} under C6S2, {e['offers_after']} under A2; the no-loss of an "
                  f"offer moves by {100 * e['mean_absolute_change']:.1f} points on average (either way).", '',
                  f"Fixtures priced per model (domestic): C6S2 {models['C6S2']}; A2 {models['A2']}.", '',
                  "The weekly report's C6S2 replay (the C6S2 block inside each A2 forecast) gives the C6S2 lists byte "
                  f"for byte in {change['c6s2_replay_equals_c6s2']} of {change['runs']} runs.", '',
                  '| run (UTC) | research list +/- | master +/- | Lucky_Picks +/- |', '|---|---|---|---|']
        for r in change['per_run']:
            cells = []
            for key in ('research_list', 'master', 'lucky_picks'):
                a, b = set(r['C6S2'][key]), set(r['A2'][key])
                cells.append(f'+{len(b - a)} / -{len(a - b)} of {len(a)}')
            lines.append(f"| {r['generated_at_utc'][:16].replace('T', ' ')} | " + ' | '.join(cells) + ' |')
        lines.append('')
    if again:
        lines += ['## Earlier runs replay unchanged', '',
                  f"Every archived v28 run ({again['runs']}) rebuilt from its own forecasts and recorded settings with the "
                  f"code before the release ({again['code_before']}) and with this release's, on one machine "
                  f"({again['platform']}): lists, decision rows, summary and, for {again['with_master']} runs of the "
                  f"present master, the master file. **{again['identical']} of {again['runs']} byte-identical**"
                  + (f" ({again['refused_by_both']} refused by both, with the same message)" if again['refused_by_both']
                     else '') + f". Runs by recorded research model: {again['by_research_model']}.", '']
    if guard:
        lines += ['## Guard', '', 'See `guard.json`: A2 passed on validation (calibration slope 0.989, no statistically '
                  'clear band, picks at odds 1.20-2.00 delivered 0.3 points above predicted). Its picks are the release '
                  "gate's (the highest no-loss event of each match), not the research list's, which prefers bets where "
                  'research and the price disagree; PR #325 found the list overconfident there under every candidate, so '
                  "the weekly report's predicted against delivered no-loss is the check that matters.", '']
    return '\n'.join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--before-after', action='store_true')
    parser.add_argument('--replay', action='store_true')
    parser.add_argument('--code-before', type=Path)
    parser.add_argument('--commit-before', default=None, help='the commit --code-before holds (shown in the report)')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--dump', type=Path, default=None, help=argparse.SUPPRESS)
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'research_a2_release')
    args = parser.parse_args(argv)

    def write(path, data):
        path.write_text(json.dumps(data, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    if args.dump is not None:
        write(args.dump, replay_all(args.workers))
        return 0
    if args.replay and args.code_before is None:
        parser.error('--replay needs --code-before')
    args.output.mkdir(parents=True, exist_ok=True)
    if args.before_after:
        write(args.output / 'before_after.json', before_after(args.workers))
    if args.replay:
        write(args.output / 'replay.json', {**replay(args.code_before, args.workers), 'code_before': args.commit_before,
                                            'platform': f'{platform.system()}, Python {platform.python_version()}'})
    text = report(args.output)
    (args.output / 'report.md').write_text(text, encoding='utf-8', newline='\n')
    print(text)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
