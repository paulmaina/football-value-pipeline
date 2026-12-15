"""Master fill policy (b), the research-fill floor (Paul, 15 Dec 2026; a direct release): the two checks of its PR.

1. Replay (--replay): every archived run whose master is the previous master live alone (master_shortlist
   .is_previous_live: v18, v19 and v20, 28 Nov - 14 Dec 2026, all made before the floor) is replayed with today's code
   and config (the floor live at 0.75) from the run's own recorded decision rows (decision_history.recorded_for_run),
   frozen predictions and recorded settings (Heads-up inputs, market ratio, Asian handicap only, research-fill floor:
   none recorded), exactly as workflow_checks replays a run. The master file is written as the forecast runner writes
   it (pandas to_csv, "\\n"). With --code-before (a checkout of the code before the release) every run is also
   replayed on the same machine with that code, in a child process, and the two replays (master file and summary)
   are compared byte for byte: the release's evidence. Each replay is also compared with the archived file, byte for
   byte and within the workflow check's tolerances: the archive was written on the forecast runner, and a replay on
   another machine can differ in the last digit of some floats whichever code runs it. A run without its recorded
   decision rows is listed, not replayed.
2. Before/after (--before-after): the 83 archived v28 runs of PR #328 (3 Nov - 14 Dec 2026), each rebuilt from its
   own forecasts at its own clock under today's list rules (scripts/research_fill_policy.replay_one's decisions), then
   the live master (master_shortlist.previous_live, Asian handicap only) without the floor and with it: picks per run,
   runs short of 15 and research-filled slots. No result is read. The totals are checked against PR #328's policies
   (a) and (b) (evaluation/research_fill_policy/policies.json), which wrapped the selection instead of using this code.

Report only; writes report.md and results.json to --output.

    python scripts/research_fill_release_check.py --replay --code-before <checkout of 737fece12> --before-after \
        --output evaluation/research_fill_release
"""
from __future__ import annotations

import argparse
import io
import json
import math
import platform
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
# The code a replay runs: this checkout, or (RESEARCH_FILL_CODE_ROOT, set by --code-before for its child process) a
# checkout of the code before the release. The archived data is always this checkout's.
CODE = Path(os.environ.get('RESEARCH_FILL_CODE_ROOT') or ROOT).resolve()
for path in (ROOT / 'scripts', CODE):
    if str(path) in sys.path:
        sys.path.remove(str(path))
    sys.path.insert(0, str(path))

OUTPUT = ROOT / 'football_output_v2'
SNAPSHOTS = OUTPUT / 'performance' / 'snapshots'
HISTORY = OUTPUT / 'raw' / 'shortlist_history'
STUDY = ROOT / 'evaluation' / 'research_fill_policy' / 'policies.json'
FLOOR = 0.75


def csv_bytes(frame: pd.DataFrame) -> bytes:
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False, lineterminator='\n')
    return buffer.getvalue().encode('utf-8')


def same_json(a, b, tol: float = 1e-9) -> bool:
    """Equal summaries up to floating-point noise (numbers within an absolute `tol`)."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same_json(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same_json(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        try:
            return math.isclose(float(a), float(b), rel_tol=0, abs_tol=tol)
        except (TypeError, ValueError):
            return False
    return a == b


def replay_run(folder: Path, summary: dict):
    """(archived master bytes, replayed frame, replayed summary) for one archived run, or None without its decision
    rows. The run's recorded settings only; the live config is read for nothing but what a replay reads."""
    import decision_history
    import master_heads_up
    import master_shortlist as ms
    info = summary['master_shortlist']
    path = decision_history.recorded_for_run(HISTORY, folder / 'run_manifest.json', summary['generated_at_utc'])
    if path is None:
        return None
    decisions = pd.read_csv(path, low_memory=False)
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    # The code before the release has no research-fill argument; it replays exactly as it always did.
    floor = {'research_fill': ms.recorded_research_fill(info)} if hasattr(ms, 'recorded_research_fill') else {}
    with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
        warnings.simplefilter('ignore')
        frame, built = ms.previous_live(decisions, summary['generated_at_utc'], predictions,
                                        summary.get('cagey_model_version'), ms.cagey_settings(summary),
                                        master_heads_up.recorded(summary), ms.recorded_ratio(info),
                                        ah_only=ms.recorded_ah_only(info), **floor)
    return (folder / 'master_shortlist.csv').read_bytes(), frame, json.loads(json.dumps(built, default=str))


def summary_bytes(built: dict) -> bytes:
    return (json.dumps(built, indent=1, sort_keys=True) + '\n').encode('utf-8')


def dump(folder: Path) -> None:
    """Writes each archived run's replayed master and summary (bytes) to `folder` with the code at CODE."""
    import master_shortlist as ms
    folder.mkdir(parents=True, exist_ok=True)
    for path in sorted(SNAPSHOTS.glob('*/selection_summary.json')):
        summary = json.loads(path.read_text(encoding='utf-8'))
        if not ms.is_previous_live(summary.get('master_shortlist')):
            continue
        result = replay_run(path.parent, summary)
        if result is not None:
            (folder / f'{path.parent.name}.csv').write_bytes(csv_bytes(result[1]))
            (folder / f'{path.parent.name}.json').write_bytes(summary_bytes(result[2]))


def code_before(code: Path) -> tuple[Path, str]:
    """Replays every run with the code before the release (a checkout at `code`) on this machine, in a child process
    so no module of this checkout is loaded there; (folder of its replays, its commit)."""
    folder = Path(tempfile.mkdtemp(prefix='research_fill_before_'))
    subprocess.run([sys.executable, str(Path(__file__).resolve()), '--dump', str(folder)], check=True,
                   stdin=subprocess.DEVNULL, env={**os.environ, 'RESEARCH_FILL_CODE_ROOT': str(code)})
    commit = subprocess.run(['git', '-C', str(code), 'rev-parse', '--short=9', 'HEAD'], capture_output=True,
                            text=True, check=True).stdout.strip()
    return folder, commit


def replay(before: Path | None = None) -> list:
    import master_reconciliation as mr
    import master_shortlist as ms
    rows = []
    for path in sorted(SNAPSHOTS.glob('*/selection_summary.json')):
        summary = json.loads(path.read_text(encoding='utf-8'))
        info = summary.get('master_shortlist')
        if not ms.is_previous_live(info) or not (path.parent / 'master_shortlist.csv').exists():
            continue
        row = {'snapshot': path.parent.name, 'generated_at_utc': summary['generated_at_utc'],
               'version': info['version'], 'recorded_floor': ms.recorded_research_fill(info)}
        result = replay_run(path.parent, summary)
        if result is None:
            row['replayed'] = False
        else:
            stored, frame, built = result
            row.update(replayed=True, byte_identical=stored == csv_bytes(frame),
                       same_values=ms.matches_new(pd.read_csv(io.BytesIO(stored), low_memory=False), frame),
                       summary_identical=built == info, summary_same_values=same_json(built, info),
                       floor_applied=mr.RESEARCH_FILL_COLUMN in frame.columns or 'research_fill' in built)
            if before is not None:
                name = path.parent.name
                row['before_code_identical'] = (
                    (before / f'{name}.csv').exists()
                    and (before / f'{name}.csv').read_bytes() == csv_bytes(frame)
                    and (before / f'{name}.json').read_bytes() == summary_bytes(built))
        rows.append(row)
    return sorted(rows, key=lambda r: r['generated_at_utc'])


def _before_after_one(args):
    import master_reconciliation as mr
    import master_shortlist as ms
    import narrow_margin
    import price_edge_cagey_shortlist as v28
    import shortlist_window
    from performance_tracking import utc
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    sha, rules = args
    folder = SNAPSHOTS / sha[:16]
    path = folder / 'selection_summary.json'
    if not path.exists():
        return {'note': 'no selection summary'}
    summary = json.loads(path.read_text(encoding='utf-8'))
    if summary.get('selection_policy_version') != v28.POLICY:
        return {'note': 'not a v28 run'}
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], **rules, 'excluded_leagues': []}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    out = {'note': 'rebuilt', 'generated_at_utc': summary['generated_at_utc']}
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        _, decisions, _ = v28.build_shortlist(predictions, utc(summary['generated_at_utc']), None,
                                              summary.get('quote_execution_policy'), settings=settings, model=model)
        for name, floor in (('before', None), ('after', FLOOR)):
            with shortlist_window.scope(summary['shortlist_lookahead_hours']), \
                    totals_fallback_scope(recorded_totals_fallback(summary)):
                frame, info = ms.previous_live(decisions, summary['generated_at_utc'], predictions,
                                               summary.get('cagey_model_version'), ms.cagey_settings(summary), None,
                                               None, ah_only=True, research_fill=floor)
            chosen = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
            records = chosen.astype(object).where(chosen.notna(), None).to_dict('records')
            out[name] = {'picks': len(chosen), 'research_fills': int(sum(mr.research_only(r) for r in records)),
                         'refused_offers': int(frame.new_master_reason.eq(mr.RESEARCH_FILL_REASON).sum()),
                         'leagues': sorted({str(r.get('league')) for r in records}),
                         'keys': sorted(f"{r.get('kickoff_utc')}|{r.get('home_team')}|{r.get('away_team')}|"
                                        f"{r.get('market')}" for r in records)}
    return out


def before_after(workers=None) -> dict:
    import performance_tracking as pt
    from research_fill_policy import today_settings
    rules = today_settings()
    shas = [meta['git_commit_sha'] for meta, _, _ in pt.snapshots(OUTPUT)]  # as PR #328's replay
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_before_after_one, [(sha, rules) for sha in shas]))
    runs = [r for r in results if r.get('note') == 'rebuilt']
    notes = {}
    for r in results:
        notes[r['note']] = notes.get(r['note'], 0) + 1
    side = {}
    for name in ('before', 'after'):
        picks = [r[name]['picks'] for r in runs]
        fills = [r[name]['research_fills'] for r in runs]
        side[name] = {'picks': sum(picks), 'picks_per_run': sum(picks) / len(runs) if runs else None,
                      'short_runs': sum(p < 15 for p in picks), 'research_fills': sum(fills),
                      'research_fills_per_run': sum(fills) / len(runs) if runs else None,
                      'refused_offers': sum(r[name]['refused_offers'] for r in runs)}
    out = {'runs': len(runs), 'notes': notes, 'rules': rules, 'floor': FLOOR,
           'first_run': min((r['generated_at_utc'] for r in runs), default=None),
           'last_run': max((r['generated_at_utc'] for r in runs), default=None), **side,
           'runs_changed': sum(r['before']['keys'] != r['after']['keys'] for r in runs)}
    if STUDY.exists():
        study = json.loads(STUDY.read_text(encoding='utf-8'))['per_run']
        out['study'] = {k: {'picks': study[p]['picks'], 'research_fills': study[p]['research_fills'],
                            'short_runs': study[p]['short_runs']} for k, p in (('before', 'a'), ('after', 'b'))}
        out['matches_study'] = all(out['study'][k][m] == side[k][m] for k in ('before', 'after')
                                   for m in ('picks', 'research_fills', 'short_runs'))
    return out


def report(result: dict) -> str:
    lines = ['# Master fill policy (b): replay and before/after', '',
             'Report only. Written by `scripts/research_fill_release_check.py` with the research-fill floor live '
             f"(`master_shortlist_config.json` `research_fill.min_market_no_loss` {FLOOR}). Run on "
             f"{result.get('platform', 'an unrecorded platform')}.", '']
    if 'replay' in result:
        rows = result['replay']
        done = [r for r in rows if r['replayed']]
        before = result.get('code_before')
        lines += ['## Earlier runs replay under their own rule', '',
                  'Every archived run of the previous master live alone (versions v18, v19 and v20), replayed with '
                  "today's code and config (the floor live) from its own recorded decision rows and settings. None "
                  'recorded a floor, so none is applied.', '']
        if before:
            lines += [f"**Before vs after the release**: the same runs replayed on the same machine with the code "
                      f"before this release (commit {before}, no floor anywhere) and with this release's code, master "
                      'file (as the forecast runner writes it) and summary compared byte for byte: '
                      f"{sum(r.get('before_code_identical', False) for r in done)} of {len(done)} byte-identical.", '']
        lines += ['**Against the archive**: the replayed master compared with the archived file, byte for byte and '
                  "within the workflow check's tolerances (**values**). The archived files were written on the "
                  'forecast runner; a replay on another machine, Linux CI included, can differ in the last digit of '
                  'some floats (the same noise with the code before the release), so the archive is matched on '
                  'values. Summary likewise.', '',
                  f"{len(done)} of {len(rows)} runs replayed ({len(rows) - len(done)} without recorded decision "
                  f"rows); floor applied in {sum(r['floor_applied'] for r in done)}; master byte-identical with the "
                  f"archive in {sum(r['byte_identical'] for r in done)}, same values in "
                  f"{sum(r['same_values'] for r in done)}; summary identical in "
                  f"{sum(r['summary_identical'] for r in done)}, same values in "
                  f"{sum(r['summary_same_values'] for r in done)}.", '',
                  '| run (UTC) | snapshot | version | before vs after (bytes) | master vs archive | summary vs archive |',
                  '|---|---|---|---|---|---|']
        cell = lambda same, values: 'byte-identical' if same else 'same values' if values else 'DIFFERS'
        for r in rows:
            if not r['replayed']:
                lines.append(f"| {r['generated_at_utc'][:16].replace('T', ' ')} | {r['snapshot']} | {r['version']} | "
                             'no recorded decision rows | | |')
                continue
            code = ('byte-identical' if r['before_code_identical'] else 'DIFFERS') \
                if 'before_code_identical' in r else 'not run'
            lines.append(f"| {r['generated_at_utc'][:16].replace('T', ' ')} | {r['snapshot']} | {r['version']} | "
                         f"{code} | {cell(r['byte_identical'], r['same_values'])} | "
                         f"{cell(r['summary_identical'], r['summary_same_values'])} |")
        lines.append('')
    if 'before_after' in result:
        b = result['before_after']
        lines += ['## Before and after on the archived runs', '',
                  f"{b['runs']} archived v28 runs ({b['first_run'][:10]} to {b['last_run'][:10]}), each rebuilt from "
                  "its own forecasts at its own clock under today's list rules, then the live Asian-handicap-only "
                  f"master without and with the floor {b['floor']} (this release's code). No result is read.", '',
                  '| | picks | picks per run | runs short of 15 | research-filled slots | per run | research offers '
                  'refused |', '|---|---|---|---|---|---|---|']
        for name, label in (('before', 'before (no floor)'), ('after', f"after (floor {b['floor']})")):
            s = b[name]
            lines.append(f"| {label} | {s['picks']:,} | {s['picks_per_run']:.2f} | {s['short_runs']} | "
                         f"{s['research_fills']} | {s['research_fills_per_run']:.2f} | {s['refused_offers']:,} |")
        lines += ['', f"Runs whose picks change: {b['runs_changed']} of {b['runs']}."]
        if 'study' in b:
            lines += ['', 'PR #328 (`evaluation/research_fill_policy/`), which applied the same rule by wrapping the '
                      'selection: policy (a) '
                      f"{b['study']['before']['picks']} picks, {b['study']['before']['research_fills']} research fills; "
                      f"policy (b) {b['study']['after']['picks']} picks, {b['study']['after']['research_fills']} "
                      'research fills: ' + ('the same as this release\'s code.' if b['matches_study']
                                            else '**not the same as this release\'s code.**')]
        lines.append('')
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--replay', action='store_true')
    parser.add_argument('--before-after', action='store_true')
    parser.add_argument('--code-before', type=Path, default=None,
                        help='a checkout of the code before the release: --replay also replays with it, same machine')
    parser.add_argument('--dump', type=Path, default=None, help=argparse.SUPPRESS)
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=None)
    args = parser.parse_args(argv)
    if args.dump is not None:
        dump(args.dump)
        return 0
    if args.output is None:
        parser.error('--output is required')
    result = {'platform': f'{platform.system()} (Python {platform.python_version()})'}
    if args.replay:
        before = None
        if args.code_before is not None:
            before, result['code_before'] = code_before(args.code_before)
        result['replay'] = replay(before)
    if args.before_after:
        result['before_after'] = before_after(args.workers)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(result, indent=1, sort_keys=True, default=str) + '\n',
                                              encoding='utf-8', newline='\n')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
    print(report(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
