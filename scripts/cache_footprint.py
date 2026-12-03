"""Cache and data-store footprint: file count and size of every cache, tracked or git-ignored (read only).

Report only (cache overlap audit, 3 Dec 2026; evaluation/cache_audit/report.md). It never writes, moves or deletes a
file and makes no network request: it walks the checkout with os.walk/os.stat and asks git read-only questions
(ls-files, count-objects, rev-list | cat-file --batch-check). Output goes to stdout only.

For each store in STORES it prints the files, the bytes (apparent size), an on-disk estimate (each file rounded
up to --cluster-bytes, 4 KiB by default, the NTFS and ext4 default; NTFS keeps files under about 700 bytes inside
the file table, so the estimate is an upper bound for folders of many tiny files) and how many of the files git
tracks (the rest are git-ignored or untracked, so they exist only on this disk). It also lists the largest folders
and, with --git-history, the weight of each store in git history (every blob reachable from any ref, grouped by
the store its first recorded path belongs to; `packed` is the compressed size git stores).

    python scripts/cache_footprint.py                                  # markdown on stdout
    python scripts/cache_footprint.py --git-history --json             # JSON on stdout, with history weight
    python scripts/cache_footprint.py --root "K:/Betting Pipeline/FVP_v2"   # measure another checkout
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from fnmatch import fnmatchcase
import json
import os
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]

# (name, patterns). A pattern ending in '/' takes everything below that folder; any other pattern is a glob on the
# whole path, segment by segment (so '.football_cache/????_*.csv' takes only files directly in .football_cache).
# A file belongs to the first store that matches it, so more specific stores come first.
STORES = (
    ('.football_cache: football-data.co.uk season CSVs', ('.football_cache/????_*.csv',)),
    # Deleted from the repo and git-ignored in the cache clean-up (3 Dec 2026): local runs still write them, so any
    # file here is local-only.
    ('.football_cache: request caches (The Odds API payloads, closing quotes, fixtures.csv; git-ignored)',
     ('.football_cache/oddsapi_*', '.football_cache/closing_v1_*', '.football_cache/fixtures.csv')),
    ('.football_cache: football-data.org UCL/fixtures', ('.football_cache/fdorg_*',)),
    ('.football_cache/api_football: match observations', ('.football_cache/api_football/state/observations/match/',)),
    ('.football_cache/api_football: statistics observations', ('.football_cache/api_football/state/observations/statistics/',)),
    ('.football_cache/api_football: schedule observations', ('.football_cache/api_football/state/observations/schedule/',)),
    ('.football_cache/api_football: raw responses', ('.football_cache/api_football/state/responses/',)),
    ('.football_cache/api_football: other', ('.football_cache/api_football/',)),
    ('.football_cache/bbs: match observations', ('.football_cache/bbs/state/observations/match/',)),
    ('.football_cache/bbs: team observations', ('.football_cache/bbs/state/observations/team/',)),
    ('.football_cache/bbs: quarantine', ('.football_cache/bbs/state/observations/quarantine/',)),
    ('.football_cache/bbs: raw responses', ('.football_cache/bbs/state/responses/',)),
    ('.football_cache/bbs: combined generations', ('.football_cache/bbs/combined/',)),
    ('.football_cache/bbs: other', ('.football_cache/bbs/',)),
    ('.football_cache/europa (UCL/UEL results, backfill)', ('.football_cache/europa/',)),
    ('.football_cache/domestic_backfill (2015/16-2020/21)', ('.football_cache/domestic_backfill/',)),
    ('.football_cache/understat (historical xG)', ('.football_cache/understat/',)),
    ('.football_cache/fotmob (compact export, prematch)', ('.football_cache/fotmob/',)),
    ('.football_cache/match_research (raw research HTTP)', ('.football_cache/match_research/',)),
    ('.football_cache: other', ('.football_cache/',)),
    ('data/feature_cache/espn_schedules', ('data/feature_cache/espn_schedules/',)),
    ('data/feature_cache/api_football_xg', ('data/feature_cache/api_football_xg/',)),
    ('data: other', ('data/',)),
    ('fotmob_collector/data/normalized (gzip records)', ('fotmob_collector/data/normalized/',)),
    ('fotmob_collector/data/raw (raw pages)', ('fotmob_collector/data/raw/',)),
    ('fotmob_collector/data/checkpoints', ('fotmob_collector/data/checkpoints/',)),
    ('fotmob_collector/data/reports', ('fotmob_collector/data/reports/',)),
    ('fotmob_collector/data: index and other', ('fotmob_collector/data/',)),
    ('football_output_v2/performance/snapshots', ('football_output_v2/performance/snapshots/',)),
    ('football_output_v2/performance/price_edge_v27', ('football_output_v2/performance/price_edge_v27/',)),
    ('football_output_v2/performance: other', ('football_output_v2/performance/',)),
    ('football_output_v2/raw/shortlist_history', ('football_output_v2/raw/shortlist_history/',)),
    ('football_output_v2/raw/prediction_runs', ('football_output_v2/raw/prediction_runs/',)),
    ('football_output_v2/raw: current run', ('football_output_v2/raw/',)),
    ('football_output_v2/closing_odds', ('football_output_v2/closing_odds/',)),
    ('football_output_v2/readable', ('football_output_v2/readable/',)),
    ('football_output_v2: other', ('football_output_v2/',)),
    ('evaluation', ('evaluation/',)),
)
OTHER = 'everything else (code, docs, tests, config)'
GONE = 'other: paths no longer tracked (renamed or retired)'
MB = 1024 * 1024


def matches(path: str, pattern: str) -> bool:
    if pattern.endswith('/'):
        return path.startswith(pattern)
    parts, globs = path.split('/'), pattern.split('/')
    return len(parts) == len(globs) and all(fnmatchcase(p, g) for p, g in zip(parts, globs))


def store_of(path: str) -> str:
    for name, patterns in STORES:
        if any(matches(path, p) for p in patterns):
            return name
    return OTHER


def git(root: Path, *args: str) -> str:
    return subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True, check=True,
                          stdin=subprocess.DEVNULL, encoding='utf-8', errors='replace').stdout


def walk(root: Path):
    """(relative posix path, size) of every file below root, .git left out; nothing is opened."""
    out = []
    for folder, dirs, files in os.walk(root, followlinks=False):
        if Path(folder) == root and '.git' in dirs:
            dirs.remove('.git')
        rel = Path(folder).relative_to(root).as_posix()
        for name in files:
            try:
                size = os.lstat(os.path.join(folder, name)).st_size
            except OSError:
                continue
            out.append((name if rel == '.' else f'{rel}/{name}', size))
    return out


def tree_size(path: Path, cluster: int):
    files = apparent = disk = 0
    if path.is_file():
        size = path.stat().st_size
        return 1, size, -(-size // cluster) * cluster
    for folder, _, names in os.walk(path, followlinks=False):
        for name in names:
            try:
                size = os.lstat(os.path.join(folder, name)).st_size
            except OSError:
                continue
            files += 1; apparent += size; disk += -(-size // cluster) * cluster
    return files, apparent, disk


def on_disk(size: int, cluster: int) -> int:
    return -(-size // cluster) * cluster


def largest_folders(files, cluster, top=20, max_depth=4, pass_through=0.9):
    """The `top` largest folders (depth <= max_depth). A folder whose largest subfolder holds at least
    `pass_through` of its bytes is left out, so a chain of single-child parents shows once, at the folder
    where the bytes are."""
    size, count, children = defaultdict(int), defaultdict(int), defaultdict(set)
    for path, s in files:
        parts = path.split('/')[:-1]
        for depth in range(1, len(parts) + 1):
            folder = '/'.join(parts[:depth])
            size[folder] += on_disk(s, cluster); count[folder] += 1
            if depth > 1:
                children['/'.join(parts[:depth - 1])].add(folder)
    rows = []
    for folder, s in size.items():
        if folder.count('/') + 1 > max_depth or not s:
            continue
        biggest = max((size[c] for c in children[folder]), default=0)
        if biggest >= pass_through * s:
            continue
        rows.append({'folder': folder, 'files': count[folder], 'disk_bytes': s})
    return sorted(rows, key=lambda r: -r['disk_bytes'])[:top]


def history(root: Path, current_tops=None):
    """Git object totals and the weight of each store in history (blobs reachable from any ref).

    A blob outside every store is grouped by its top-level folder or file when that still exists among
    `current_tops` (the tracked paths' first segments), otherwise under GONE: names of renamed or retired paths
    are left out of the report."""
    counts = {}
    for line in git(root, 'count-objects', '-v').splitlines():
        key, _, value = line.partition(':')
        counts[key.strip()] = value.strip()
    # Every handle explicit: an inherited stderr handle can be invalid on Windows under a test runner (WinError 6).
    rev = subprocess.Popen(['git', '-C', str(root), 'rev-list', '--objects', '--all'], stdout=subprocess.PIPE,
                           stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    batch = subprocess.run(['git', '-C', str(root), 'cat-file',
                            '--batch-check=%(objecttype) %(objectsize) %(objectsize:disk) %(rest)'],
                           stdin=rev.stdout, capture_output=True, check=True)
    rev.stdout.close()
    if rev.wait():
        raise subprocess.CalledProcessError(rev.returncode, rev.args)
    groups = defaultdict(lambda: {'blobs': 0, 'raw_bytes': 0, 'packed_bytes': 0})
    total = {'blobs': 0, 'raw_bytes': 0, 'packed_bytes': 0}
    for line in batch.stdout.decode('utf-8', 'replace').splitlines():
        parts = line.split(' ', 3)
        if len(parts) < 4 or parts[0] != 'blob':
            continue
        name = store_of(parts[3])
        if name == OTHER:
            top = parts[3].split('/')[0]
            name = 'other: ' + top if current_tops is None or top in current_tops else GONE
        for g in (groups[name], total):
            g['blobs'] += 1; g['raw_bytes'] += int(parts[1]); g['packed_bytes'] += int(parts[2])
    stores = sorted(({'store': k, **v} for k, v in groups.items()), key=lambda r: -r['packed_bytes'])
    return {'count_objects': counts, 'reachable_blobs': total, 'stores': stores}


def inventory(root: Path, cluster: int = 4096, git_history: bool = False, top: int = 20) -> dict:
    root = Path(root).resolve()
    files = walk(root)
    tracked = set(p for p in git(root, 'ls-files', '-z').split('\0') if p)
    rows = {name: {'store': name, 'files': 0, 'bytes': 0, 'disk_bytes': 0, 'tracked_files': 0, 'tracked_bytes': 0}
            for name, _ in (*STORES, (OTHER, ()))}
    for path, size in files:
        row = rows[store_of(path)]
        row['files'] += 1; row['bytes'] += size; row['disk_bytes'] += on_disk(size, cluster)
        if path in tracked:
            row['tracked_files'] += 1; row['tracked_bytes'] += size
    for row in rows.values():
        row['local_only_files'] = row['files'] - row['tracked_files']
        row['local_only_bytes'] = row['bytes'] - row['tracked_bytes']
    git_dir = tree_size(root / '.git', cluster)
    data = {'root': root.as_posix(), 'cluster_bytes': cluster,
            'stores': list(rows.values()),
            'checkout': {'files': len(files), 'bytes': sum(s for _, s in files),
                         'disk_bytes': sum(on_disk(s, cluster) for _, s in files)},
            'git_dir': {'files': git_dir[0], 'bytes': git_dir[1], 'disk_bytes': git_dir[2]},
            'largest_folders': largest_folders(files, cluster, top)}
    if git_history:
        data['git_history'] = history(root, {p.split('/')[0] for p in tracked})
    return data


def mib(n: int) -> str:
    return f'{n / MB:,.1f}'


def markdown(data: dict) -> str:
    lines = [f"# Cache footprint: {data['root']}", '',
             f"Checkout (without .git): {data['checkout']['files']:,} files, {mib(data['checkout']['bytes'])} MiB "
             f"({mib(data['checkout']['disk_bytes'])} MiB on disk). .git: {mib(data['git_dir']['disk_bytes'])} MiB on disk.",
             '', '| Store | Files | MiB | MiB on disk | Tracked files | Local-only files | Local-only MiB |',
             '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for r in data['stores']:
        if r['files']:
            lines.append(f"| {r['store']} | {r['files']:,} | {mib(r['bytes'])} | {mib(r['disk_bytes'])} | "
                         f"{r['tracked_files']:,} | {r['local_only_files']:,} | {mib(r['local_only_bytes'])} |")
    lines += ['', f"## Largest folders (on disk, {data['cluster_bytes']}-byte clusters)", '',
              '| Folder | Files | MiB on disk |', '| --- | ---: | ---: |']
    lines += [f"| {r['folder']} | {r['files']:,} | {mib(r['disk_bytes'])} |" for r in data['largest_folders']]
    if 'git_history' in data:
        h = data['git_history']; c = h['count_objects']
        lines += ['', '## Git history', '',
                  f"count-objects: {c.get('count', '?')} loose objects ({int(c.get('size', 0)) / 1024:,.1f} MiB), "
                  f"{c.get('in-pack', '?')} packed objects in {c.get('packs', '?')} packs "
                  f"({int(c.get('size-pack', 0)) / 1024:,.1f} MiB).",
                  f"Reachable blobs: {h['reachable_blobs']['blobs']:,}, {mib(h['reachable_blobs']['raw_bytes'])} MiB raw, "
                  f"{mib(h['reachable_blobs']['packed_bytes'])} MiB stored.", '',
                  '| Store | Blobs | Raw MiB | Stored MiB |', '| --- | ---: | ---: | ---: |']
        lines += [f"| {r['store']} | {r['blobs']:,} | {mib(r['raw_bytes'])} | {mib(r['packed_bytes'])} |"
                  for r in h['stores'][:40]]
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--root', type=Path, default=REPO, help='checkout to measure (default: this repository)')
    parser.add_argument('--cluster-bytes', type=int, default=4096, help='allocation unit for the on-disk estimate')
    parser.add_argument('--git-history', action='store_true', help='add the weight of each store in git history')
    parser.add_argument('--top', type=int, default=20, help='how many of the largest folders to list')
    parser.add_argument('--json', action='store_true', help='print JSON instead of markdown')
    args = parser.parse_args(argv)
    if args.cluster_bytes < 1 or args.top < 1:
        parser.error('--cluster-bytes and --top must be at least 1')
    data = inventory(args.root, args.cluster_bytes, args.git_history, args.top)
    text = json.dumps(data, indent=1, sort_keys=True) + '\n' if args.json else markdown(data)
    buffer = getattr(sys.stdout, 'buffer', None)
    if buffer is not None:  # UTF-8 with LF line ends on every platform, so a redirected report is the same file
        sys.stdout.flush(); buffer.write(text.encode('utf-8')); buffer.flush()
    else:
        sys.stdout.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
