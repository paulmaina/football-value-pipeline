"""Switch-off identity check for the master market ratio (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 1).

For every archived run generated from --start (default 2026-11-28, live "previous") take the run's own recorded
decision rows (raw/shortlist_history, as scripts/previous_master_replay.py --decisions recorded), call
master_shortlist.refresh under the code in --code-root (default: this checkout) into a scratch folder, and record the
sha256 of every file written and of the run summary's master section. Run it once with main's code and once with this
branch's code on the same machine, then --compare the two outputs: with market_ratio "off" every byte must match. It
also checks each written master_shortlist.csv against the run's stored one with the replay check's comparison
(master_shortlist.matches_new: platform-independent tolerances, as the runs were made on Linux).

Integration check, not evidence: no result is read.

    python scripts/master_ratio_identity_check.py --code-root <main checkout> --output main.json
    python scripts/master_ratio_identity_check.py --output branch.json
    python scripts/master_ratio_identity_check.py --compare main.json branch.json --output evaluation/master_market_ratio/switch_off_identity.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(code_root: Path, start: str) -> dict:
    sys.path.insert(0, str(code_root))
    sys.path.insert(1, str(code_root / 'scripts'))  # its replay helpers put code_root first, never this checkout
    import pandas as pd
    import master_shortlist
    from previous_master_replay import recorded_decisions, runs
    snapshots = code_root / 'football_output_v2' / 'performance' / 'snapshots'
    out = {'code_root': str(code_root), 'master_shortlist_module': master_shortlist.__file__, 'start': start,
           'market_ratio_switch': master_shortlist.load_config().get('market_ratio', 'absent'), 'runs': []}
    for generated, directory, summary in runs(start, snapshots):
        entry = {'snapshot': directory.name, 'generated_at_utc': generated,
                 'recorded_master_version': (summary.get('master_shortlist') or {}).get('version')}
        path = recorded_decisions(summary)
        if path is None or not (directory / 'master_shortlist.csv').exists():
            entry['status'] = 'skipped: no recorded decision rows or no stored master'
            out['runs'].append(entry)
            continue
        decisions = pd.read_csv(path, low_memory=False)
        predictions = pd.read_csv(directory / 'predictions.csv', low_memory=False)
        run = json.loads(json.dumps(summary))
        with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings():
            warnings.simplefilter('ignore')
            master_shortlist.refresh(decisions, tmp, run, predictions)
            files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(tmp).iterdir())}
            written = pd.read_csv(Path(tmp) / master_shortlist.FILE, low_memory=False)
        stored = pd.read_csv(directory / 'master_shortlist.csv', low_memory=False)
        entry.update(status='ok', files=files,
                     master_summary_sha256=hashlib.sha256(json.dumps(run.get('master_shortlist'), sort_keys=True,
                                                                     default=str).encode()).hexdigest(),
                     picks=int(written.new_master_decision.eq('SHORTLISTED').sum()),
                     matches_stored_master=bool(master_shortlist.matches_new(written, stored)))
        out['runs'].append(entry)
        print(generated, directory.name, entry['picks'], entry['matches_stored_master'], flush=True)
    return out


def compare(main: dict, branch: dict) -> dict:
    a = {r['snapshot']: r for r in main['runs'] if r['status'] == 'ok'}
    b = {r['snapshot']: r for r in branch['runs'] if r['status'] == 'ok'}
    rows, previous = [], 'master-new-fill-rule-v4-live-v18'
    for name in sorted(set(a) | set(b), key=lambda n: (a.get(n) or b.get(n))['generated_at_utc']):
        x, y = a.get(name), b.get(name)
        rows.append({'snapshot': name, 'generated_at_utc': (x or y)['generated_at_utc'],
                     'recorded_master_version': (y or x).get('recorded_master_version'),
                     'picks': (y or x).get('picks'),
                     'files_byte_identical': bool(x and y and x['files'] == y['files']),
                     'master_summary_identical': bool(x and y and x['master_summary_sha256'] == y['master_summary_sha256']),
                     'files': sorted((y or x)['files']),
                     'matches_stored_master_main': (x or {}).get('matches_stored_master'),
                     'matches_stored_master_branch': (y or {}).get('matches_stored_master')})
    return {'check': 'market_ratio "off": master_shortlist.refresh on every stored run since the start, main vs branch, '
                     'same machine, recorded decision rows',
            'main_switch': main['market_ratio_switch'], 'branch_switch': branch['market_ratio_switch'],
            'start': branch['start'],
            'totals': {'runs': len(rows), 'byte_identical': sum(r['files_byte_identical'] and r['master_summary_identical']
                                                                for r in rows),
                       'picks': sum(r['picks'] or 0 for r in rows),
                       # Only runs made under live "previous" stored this master as master_shortlist.csv (the three
                       # 28 Nov runs before the switch stored the strong master).
                       'runs_stored_under_previous': sum(r['recorded_master_version'] == previous for r in rows),
                       'match_stored_master_branch': sum(bool(r['matches_stored_master_branch']) for r in rows
                                                         if r['recorded_master_version'] == previous)},
            'runs': rows}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--code-root', type=Path, default=ROOT)
    parser.add_argument('--start', default='2026-11-28')
    parser.add_argument('--compare', nargs=2, type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.compare:
        result = compare(*(json.loads(p.read_text(encoding='utf-8')) for p in args.compare))
        print(json.dumps(result['totals']))
    else:
        result = check(args.code_root.resolve(), args.start)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, default=str) + '\n', encoding='utf-8', newline='\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
