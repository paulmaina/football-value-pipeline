"""Lucky_Picks research agreement tiers (Paul, 15 Dec 2026; lucky-picks-v4): the checks of the release PR. Report only.

1. Replay (--replay): every archived run that wrote raw/lucky_picks.csv before the release, read from the run's own
   commit. Its recorded rule (none recorded: lucky-picks-v1, v2 or v3 by its clock and master) draws again from the
   run's written master_shortlist.csv. Cells are read and written as text, so the comparison is of the draw and not of
   how pandas prints a float. Compared byte for byte with the file the run wrote, and with the draw of the code before
   the release (--code-before, a git ref) on this machine. The run's own file can differ from any redraw in how a
   whole number is printed ("10.0" for "10" in some Heads-up columns), so it is also compared cell for cell.
2. Before/after (--before-after): every archived v28 run rebuilt from its own forecasts at its own clock under today's
   list rules and master (Asian handicap only, research-fill floor; scripts/research_fill_release_check.py's rebuild),
   so each run's research figures are the ones it recorded. The new rule (v4) and the old (v3) then draw from that
   master: tiers available and drawn, tiers 2 and 3 needed, picks from outside the master, fewer than six. Runs whose
   research model was A2 are counted apart.
3. Graded: the Lucky picks of both rules from those runs, kickoffs before 2 Dec 2026 only (later rows are dropped
   before any result is read), frozen and graded as the weekly review does (pre-kickoff, the newest run's pick per
   match), with week-resampled 95% intervals.

    python scripts/lucky_tiers_check.py --replay --code-before 387ff5a20 --before-after --output evaluation/lucky_tiers
"""
from __future__ import annotations

import argparse
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / 'scripts', ROOT):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import research_fill_policy as study  # noqa: E402  (week-resampled figures and the freezing rules of PR #328)

OUTPUT = ROOT / 'football_output_v2'
SNAPSHOTS = OUTPUT / 'performance' / 'snapshots'
RAW = 'football_output_v2/raw/'
NEW, OLD = 'new', 'old'


# --- 1. replay ------------------------------------------------------------------------------------------------------

def git_bytes(spec: str) -> Optional[bytes]:
    found = subprocess.run(['git', '-C', str(ROOT), 'show', spec], capture_output=True, stdin=subprocess.DEVNULL)
    return found.stdout if found.returncode == 0 else None


def before_module(ref: str):
    """lucky_picks.py and its config as they were at `ref`, loaded under another name."""
    folder = Path(tempfile.mkdtemp(prefix='lucky_before_'))
    for name in ('lucky_picks.py', 'lucky_picks_config.json'):
        (folder / name).write_bytes(git_bytes(f'{ref}:{name}'))
    spec = importlib.util.spec_from_file_location('lucky_picks_before', folder / 'lucky_picks.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def text_frame(data: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(data), dtype=str, keep_default_na=False)


def csv_bytes(frame: pd.DataFrame) -> bytes:
    return frame.to_csv(index=False, lineterminator='\n').encode('utf-8')


def same_cells(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    """Equal cell for cell, a whole number written "10" equal to the same one written "10.0"."""
    plain = lambda v: v[:-2] if v.endswith('.0') and v[:-2].lstrip('-').isdigit() else v
    return list(a.columns) == list(b.columns) and len(a) == len(b) and all(
        plain(x) == plain(y) for c in a.columns for x, y in zip(a[c], b[c]))


def replay(ref: Optional[str]) -> list:
    import lucky_picks
    before = before_module(ref) if ref else None
    rows, seen = [], set()
    commits = subprocess.run(['git', '-C', str(ROOT), 'log', '--format=%H', '--', RAW + lucky_picks.FILE],
                             capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL).stdout.split()
    for commit in reversed(commits):
        written, master, info = (git_bytes(f'{commit}:{RAW}{name}') for name in (
            lucky_picks.FILE, 'master_shortlist.csv', 'conservative_bet_summary.json'))
        if written is None or master is None or info is None:
            continue
        info = json.loads(info)
        generated = info['generated_at_utc']
        if generated in seen:
            continue
        seen.add(generated)
        written, frame = written.replace(b'\r\n', b'\n'), text_frame(master)
        rule = lucky_picks.recorded(info)
        new = csv_bytes(lucky_picks.draw(frame, generated, rule=rule))
        row = {'commit': commit[:9], 'generated_at_utc': generated, 'recorded_rule': rule,
               'drawn_under': sorted(set(text_frame(written)['lucky_version'])), 'picks': len(text_frame(written)),
               'byte_identical_to_the_run': new == written,
               'same_cells_as_the_run': same_cells(text_frame(new), text_frame(written))}
        if before is not None and (rule is None or hasattr(before, 'recorded')):  # the older code takes no rule
            old = before.draw(frame, generated, **({'rule': rule} if rule else {}))
            row['byte_identical_to_the_code_before'] = new == csv_bytes(old)
        rows.append(row)
    return rows


# --- 2. before and after ----------------------------------------------------------------------------------------------

def rebuilt_master(sha: str, rules: dict) -> dict:
    """One archived run's master under today's rules: {'note', 'summary', 'frame'} (no outcome read)."""
    import master_heads_up
    import master_shortlist as ms
    import narrow_margin
    import price_edge_cagey_shortlist as v28
    import shortlist_window
    from performance_tracking import utc
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    folder = SNAPSHOTS / sha[:16]
    path = folder / 'selection_summary.json'
    if not path.exists():
        return {'note': 'no selection summary'}
    summary = json.loads(path.read_text(encoding='utf-8'))
    if summary.get('selection_policy_version') != v28.POLICY:
        return {'note': 'not a v28 run'}
    generated = summary['generated_at_utc']
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], **rules, 'excluded_leagues': []}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        _, decisions, _ = v28.build_shortlist(predictions, utc(generated), None, summary.get('quote_execution_policy'),
                                              settings=settings, model=model)
        with shortlist_window.scope(summary['shortlist_lookahead_hours']), \
                totals_fallback_scope(recorded_totals_fallback(summary)):
            frame, _ = ms.previous_live(decisions, generated, predictions, summary.get('cagey_model_version'),
                                        ms.cagey_settings(summary), master_heads_up.recorded(summary), None,
                                        ah_only=True, research_fill=ms.live_research_fill())
    return {'note': 'rebuilt', 'summary': summary, 'frame': frame, 'decisions': decisions, 'predictions': predictions}


def rebuild(sha: str, rules: dict) -> dict:
    """One archived run's master under today's rules, then both Lucky rules' draws (no outcome read)."""
    import lucky_picks
    run = rebuilt_master(sha, rules)
    if run['note'] != 'rebuilt':
        return run
    summary, frame = run['summary'], run['frame']
    generated = summary['generated_at_utc']
    config = lucky_picks.load_config()
    tiered, plain = config['tiers']['version'], config['asian_handicap_only']['version']
    new = lucky_picks.draw(frame, generated, config, rule=tiered)
    old = lucky_picks.draw(frame, generated, config, rule=plain)
    records = lambda f: f.astype(object).where(f.notna(), None).to_dict('records')
    from research_no_loss_live import A2_VERSION
    model = summary.get('research_no_loss_model') or {}
    return {'note': 'rebuilt', 'generated_at_utc': generated, 'a2': model.get('version') == A2_VERSION,
            'master_picks': int(frame.new_master_decision.eq('SHORTLISTED').sum()),
            'tiers': lucky_picks.tier_summary(new, frame, config), NEW: records(new), OLD: records(old)}


def counts(runs: list) -> dict:
    import lucky_picks
    total = lambda f: sum(f(r) for r in runs)
    tiers = lucky_picks.TIERS
    return {'runs': len(runs), 'master_picks': total(lambda r: r['master_picks']),
            'master_tiers': {t: total(lambda r, t=t: r['tiers']['master'][t]) for t in tiers},
            'drawn': {t: total(lambda r, t=t: r['tiers']['drawn'][t]) for t in tiers},
            'lucky_picks': total(lambda r: len(r[NEW])), 'old_lucky_picks': total(lambda r: len(r[OLD])),
            'runs_all_from_tier_1': total(lambda r: r['tiers']['drawn'][tiers[0]] == 6),
            'runs_needing_tier_2_or_3': total(lambda r: any(r['tiers']['drawn'][t] > 0 for t in tiers[1:])),
            'runs_needing_tier_3': total(lambda r: r['tiers']['drawn'][tiers[2]] > 0),
            'runs_with_picks_outside_the_master': total(lambda r: r['tiers']['drawn_outside_the_master'] > 0),
            'picks_outside_the_master': total(lambda r: r['tiers']['drawn_outside_the_master']),
            'runs_with_fewer_than_six': total(lambda r: len(r[NEW]) < 6),
            'old_runs_with_fewer_than_six': total(lambda r: len(r[OLD]) < 6),
            'two_picks_from_one_match': total(lambda r: len({(x['kickoff_utc'], x['home_team']) for x in r[NEW]})
                                              != len(r[NEW]))}


def graded(results: list, archive: list) -> dict:
    """Both rules' picks, kickoffs before the cutoff only, frozen and graded as the weekly review does."""
    import price_edge_tracking as pet
    from closing_odds import load_observations
    from performance_tracking import MIN_LEAD_MINUTES, fixture_key, utc
    clock = pd.Timestamp.now(tz='UTC')
    cutoff = pd.Timestamp(study.CUTOFF, tz='UTC')
    observations, _ = load_observations(OUTPUT, clock)
    verified = json.loads((OUTPUT / 'performance' / 'verified_results.json').read_text(encoding='utf-8'))
    metas = {meta['git_commit_sha']: meta for meta, _, _ in archive}
    out = {}
    for name in (NEW, OLD):
        rows = []
        for sha, run in results:
            meta = metas[sha]
            captured, generated = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
            for row in run[name]:
                kickoff = utc(row.get('kickoff_utc'))
                if kickoff is None or kickoff >= cutoff or \
                        max(captured, generated) > kickoff - pd.Timedelta(minutes=MIN_LEAD_MINUTES):
                    continue
                rows.append({**row, 'snapshot_commit': sha, 'snapshot_captured_utc': meta['captured_at_utc'],
                             'snapshot_generated_utc': meta['generated_at_utc'], 'fixture_key': fixture_key(row)})
        rows = pet.latest_per_fixture(sorted(rows, key=lambda x: str(x['snapshot_captured_utc'])))
        out[name] = study.prepared(pet.grade(pet.bind_event_ids(rows, archive), observations, list(verified.values()),
                                             clock))
    return out


def figures(frame: pd.DataFrame) -> dict:
    import lucky_picks
    if not len(frame):
        return {'picks': 0}
    predicted = [lucky_picks.score(r) for r in frame.to_dict('records')]
    return {'picks': int(len(frame)), 'weeks': int(frame.week.nunique()),
            'no_loss_rate': study.mean_interval(frame, 'no_loss'),
            'return_per_bet': study.mean_interval(frame, 'profit'),
            'predicted_no_loss': float(pd.Series(predicted, dtype=float).mean()),
            'average_odds': float(pd.to_numeric(frame.offered_decimal_odds).mean())}


def before_after(workers: Optional[int]) -> dict:
    import lucky_picks
    import performance_tracking as pt
    archive = pt.snapshots(OUTPUT)
    shas, rules = [meta['git_commit_sha'] for meta, _, _ in archive], study.today_settings()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        raw = list(pool.map(rebuild, shas, [rules] * len(shas)))
    results = [(sha, r) for sha, r in zip(shas, raw) if r['note'] == 'rebuilt']
    runs = [r for _, r in results]
    marks = graded(results, archive)
    new, old = marks[NEW], marks[OLD]
    parts = {t: new.loc[new.lucky_tier.eq(t)] for t in lucky_picks.TIERS} if len(new) else {}
    return {'notes': dict(Counter(r['note'] for r in raw)), 'rules': rules,
            'first_run': min(r['generated_at_utc'] for r in runs), 'last_run': max(r['generated_at_utc'] for r in runs),
            'all_runs': counts(runs), 'a2_runs': counts([r for r in runs if r['a2']]),
            'per_run': [{'generated_at_utc': r['generated_at_utc'], 'a2': r['a2'], 'master_picks': r['master_picks'],
                         'old_lucky_picks': len(r[OLD]), 'lucky_picks': len(r[NEW]), **r['tiers']}
                        for r in sorted(runs, key=lambda r: r['generated_at_utc'])],
            'graded': {'kickoff_before': study.CUTOFF, NEW: figures(new), OLD: figures(old),
                       'new_by_tier': {t: figures(f) for t, f in parts.items()},
                       'new_minus_old_no_loss': study.paired(new, old), 'changed': study.changed(new, old),
                       'new_minus_old_return': study.paired(new, old, 'profit'),
                       'tier_1_minus_tier_2_no_loss': study.difference(
                           parts[lucky_picks.BOTH_AGREE], parts[lucky_picks.CAGEY_BACKED]) if parts else None}}


# --- report -----------------------------------------------------------------------------------------------------------

def _graded_row(label: str, f: dict) -> str:
    if not f.get('picks'):
        return f'| {label} | 0 | — | — | — | — |'
    return (f"| {label} | {f['picks']} | {study._pct(f['no_loss_rate'])} | {100 * f['predicted_no_loss']:.1f} | "
            f"{study._pct(f['return_per_bet'], signed=True)} | {f['average_odds']:.2f} |")


def report(results: dict) -> str:
    out = ['# Lucky_Picks: research agreement tiers (lucky-picks-v4)', '',
           "Paul's direct change of 15 Dec 2026. Built by `scripts/lucky_tiers_check.py`; figures in `results.json`.",
           '']
    rows = results.get('replay')
    if rows:
        same = sum(r['byte_identical_to_the_run'] for r in rows)
        compared = [r for r in rows if 'byte_identical_to_the_code_before' in r]
        before = sum(r['byte_identical_to_the_code_before'] for r in compared)
        cells = sum(r['same_cells_as_the_run'] for r in rows)
        out += ['## Replay of earlier runs', '',
                f'Each earlier run replays under its own rule. On one machine, {before} of {len(compared)} runs draw '
                'byte for byte what the code before this change draws. Against the file each run wrote, '
                f'{cells} of {len(rows)} agree in every cell (picks, order, draw keys and every master column), '
                f'{same} of them byte for byte; the others differ only in how a whole number is printed ("10.0" '
                'against "10" in some Heads-up columns), with the old code as with the new.', '',
                '| run (UTC) | rule | picks | same bytes as the old code | same cells as the run wrote | same bytes |',
                '|---|---|---|---|---|---|']
        yes = lambda v: '—' if v is None else 'yes' if v else 'NO'
        out += [f"| {r['generated_at_utc'][:16]} | {', '.join(r['drawn_under'])} | {r['picks']} | "
                f"{yes(r.get('byte_identical_to_the_code_before'))} | {yes(r['same_cells_as_the_run'])} | "
                f"{yes(r['byte_identical_to_the_run'])} |"
                for r in rows] + ['']
    ba = results.get('before_after')
    if ba:
        c, a2, g = ba['all_runs'], ba['a2_runs'], ba['graded']
        n = c['runs']
        share = lambda k: f"{c[k]} of {n}"
        out += ['## Every archived run under the new rule', '',
                f"{n} archived runs ({ba['first_run'][:10]} to {ba['last_run'][:10]}), each rebuilt from its own "
                'forecasts and research figures under today\'s list rules. No result is read here.', '',
                '| | both agree | cagey-backed | research fill | total |', '|---|---|---|---|---|',
                '| master picks | ' + ' | '.join(str(v) for v in c['master_tiers'].values())
                + f" | {c['master_picks']} |",
                '| Lucky picks | ' + ' | '.join(str(v) for v in c['drawn'].values()) + f" | {c['lucky_picks']} |", '',
                f"- All six from \"both agree\": {share('runs_all_from_tier_1')} runs. \"Cagey-backed\" or \"research "
                f"fill\" needed: {share('runs_needing_tier_2_or_3')}; \"research fill\" needed: "
                f"{share('runs_needing_tier_3')}.",
                f"- Picks from outside the master: {c['picks_outside_the_master']}, in "
                f"{share('runs_with_picks_outside_the_master')} runs.",
                f"- Fewer than six possible: {share('runs_with_fewer_than_six')} runs (the old rule: "
                f"{share('old_runs_with_fewer_than_six')}). Runs with two picks from one match: "
                f"{c['two_picks_from_one_match']}.",
                f"- Runs made under A2: {a2['runs']}."
                + ('' if a2['runs'] else ' None exists yet, so there is nothing to report apart.'), '']
        if a2['runs']:
            out += ['| A2 runs | both agree | cagey-backed | research fill |', '|---|---|---|---|',
                    '| master picks | ' + ' | '.join(str(v) for v in a2['master_tiers'].values()) + ' |',
                    '| Lucky picks | ' + ' | '.join(str(v) for v in a2['drawn'].values()) + ' |', '']
        out += ['Per run (master picks in each tier; Lucky picks drawn from each):', '',
                '| run (UTC) | master | both agree | cagey-backed | research fill | drawn 1 / 2 / 3 | '
                'outside the master | Lucky picks (old rule) |', '|---|---|---|---|---|---|---|---|']
        for r in ba['per_run']:
            out.append(f"| {r['generated_at_utc'][:16]}{' (A2)' if r['a2'] else ''} | {r['master_picks']} | "
                       + ' | '.join(str(v) for v in r['master'].values()) + ' | '
                       + ' / '.join(str(v) for v in r['drawn'].values())
                       + f" | {r['drawn_outside_the_master']} | {r['lucky_picks']} ({r['old_lucky_picks']}) |")
        diff, roi, changed = g['new_minus_old_no_loss'], g['new_minus_old_return'], g['changed']
        tiers = g['tier_1_minus_tier_2_no_loss']
        out += ['', f"## Graded picks, kickoffs before {g['kickoff_before']}", '',
                'Later kickoffs are in locked holdouts and were not read. Rates in %, return in % of stake, 95% '
                'intervals from resampled kickoff weeks; predicted is the market no-loss.', '',
                '| | graded picks | no-loss hit rate | predicted | return per bet | average odds |',
                '|---|---|---|---|---|---|', _graded_row('New rule', g[NEW]), _graded_row('Old rule', g[OLD]),
                *[_graded_row(f'New rule: {t}', f) for t, f in g['new_by_tier'].items()], '',
                f"New minus old: no-loss {study._pct(diff, signed=True)} points, return {study._pct(roi, signed=True)} "
                f"points of stake. The two lists differ in {changed['added']} picks added and {changed['dropped']} "
                'dropped.']
        if tiers and tiers.get('estimate') is not None:
            out += ['', f"\"Both agree\" minus \"cagey-backed\": no-loss {study._diff(tiers)} points. Smallest "
                        f"difference this sample could detect: {study._mde(tiers)}."]
        out += ['', results.get('verdict') or '']
    return '\n'.join(out).rstrip() + '\n'


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--replay', action='store_true')
    parser.add_argument('--code-before', default=None, help='git ref of the code before the release')
    parser.add_argument('--before-after', action='store_true')
    parser.add_argument('--verdict', default=None, help='closing sentence of the graded section')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    path = args.output / 'results.json'
    results = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    if args.replay:
        results['replay'] = replay(args.code_before)
    if args.before_after:
        results['before_after'] = before_after(args.workers)
    if args.verdict:
        results['verdict'] = args.verdict
    path.write_text(json.dumps(results, indent=1, default=str) + '\n', encoding='utf-8', newline='\n')
    (args.output / 'report.md').write_text(report(results), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
