"""Publish the FotMob collector's data from a workflow run onto main.

Run by the FotMob workflow (the weekly top-up or a manual run) and by the forecast run's look-ahead refresh
(``fotmob_refresh.py``); the commit message names which (``--run-kind``). One FotMob writer runs at a time: every
workflow job that collects shares the ``fotmob-collection`` concurrency group.

Copies what the collector wrote into a fresh worktree of the remote branch and pushes it, retrying when main moved
on meanwhile (other workflows commit often). Published: the gzip-compressed normalised records, reports, checkpoints
and exports under ``fotmob_collector/data``, its index, the team alias file
(``fotmob_collector/fotmob_team_aliases.json``) and the compact export with the pre-kickoff captures
(``.football_cache/fotmob``; FotMob integration step 4). The normalised records and the compact export are
mirrored: a file this run no longer has (a record moved to its league-season folder, a plain ``.json`` compressed,
a compact file pruned) is removed from main too. Raw page payloads are left out unless ``--include-raw`` is given;
the workflow uploads them as a run artifact instead. ``data/raw/`` is git-ignored (fotmob_collector/.gitignore), so
``--include-raw`` adds it with ``git add --force``. If another FotMob run published since this run's checkout (the
index on main changed), it stops rather than overwrite it.

The team alias file is merged, never copied (1 Dec 2026): main's file is the start, and every entry of the run's file
that main lacks is added, so an alias added on main while a run was in progress survives. For the
same league key and FotMob team ID, a "reviewed" entry beats an "exact" one; two reviewed entries naming different
pipeline teams stop the publication and are listed; otherwise main's entry stays. When the merged names differ from
those the run's export used, the compact export is rebuilt from the store in the publish worktree
(``export-features --from-store``), so the committed export always matches the committed alias file.
"""
import argparse
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from publish_performance import git

DATA = Path('fotmob_collector/data')
INDEX = DATA/'index.json'
# Sub-folders the collector writes besides raw/ (normalised records, reports, checkpoints, exports).
FOLDERS = ('normalized', 'reports', 'checkpoints', 'exports')
# Mirrored onto main (files missing here are removed there): every record has exactly one file.
MIRRORED = ('normalized',)
# The compact per-match export and the pre-kickoff captures (mirrored), and the team alias file.
FEATURES = Path('.football_cache/fotmob')
ALIASES = Path('fotmob_collector/fotmob_team_aliases.json')
# The commit message names the kind of run that published (FotMob automated, 3 Dec 2026).
RUN_KINDS = {'manual': 'manual run', 'top-up': 'weekly top-up', 'refresh': 'forecast look-ahead refresh'}
MESSAGE = 'Collect FotMob research data ({}) [skip ci]'
COLLECTOR = Path(__file__).resolve().parent/'fotmob_collector'
REVIEWED = 'reviewed'


def index_at(repo, ref):
    result = git(repo, 'show', f'{ref}:{INDEX.as_posix()}', check=False)
    return result.stdout if result.returncode == 0 else None


def copy_tree(source, target, mirror=False):
    """Copy every file of ``source`` into ``target``; with ``mirror``, also remove target files source lacks."""
    if not source.exists():
        return
    wanted = set()
    for file in sorted(source.rglob('*')):
        if file.is_symlink():
            raise ValueError(f'Symlink in FotMob data: {file}')
        if file.is_file() and not file.name.endswith('.tmp'):  # a write a stopped run left half done
            relative = file.relative_to(source)
            wanted.add(relative)
            dest = target/relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, dest)
    if mirror and target.exists():
        for file in sorted(target.rglob('*')):
            if file.is_file() and file.relative_to(target) not in wanted:
                file.unlink()


def _team_aliases():
    """The collector's alias module (its reader and writer, so the file's format never changes here)."""
    if str(COLLECTOR) not in sys.path:
        sys.path.insert(0, str(COLLECTOR))
    from football_research import team_aliases
    return team_aliases


def _read_aliases(path):
    """The alias file's data, or None when there is none."""
    return _team_aliases().read_alias_file(path) if path.is_file() else None


def alias_names(data):
    """League key -> {FotMob team ID -> pipeline name}: what the compact export resolves names with."""
    return {league: {str(tid): entry['pipeline_name'] for tid, entry in teams.items() if entry.get('pipeline_name')}
            for league, teams in ((data or {}).get('leagues') or {}).items()}


def merge_aliases(main, run):
    """Main's alias data plus every entry of the run's that main lacks; returns the merged data (main untouched).

    Same league key and FotMob team ID with different pipeline names: a reviewed entry beats an exact one, main's
    entry stays otherwise, and two reviewed entries raise RuntimeError listing every such team.
    """
    if main is None or run is None:
        return copy.deepcopy(main if run is None else run)
    merged = copy.deepcopy(main)
    leagues = merged.setdefault('leagues', {})
    conflicts = []
    for league, teams in sorted((run.get('leagues') or {}).items()):
        for tid, entry in sorted(teams.items()):
            existing = leagues.setdefault(league, {})
            ours = existing.get(tid)
            if ours is None:
                existing[tid] = copy.deepcopy(entry)
            elif ours.get('pipeline_name') != entry.get('pipeline_name'):
                reviewed = (ours.get('source') == REVIEWED, entry.get('source') == REVIEWED)
                if all(reviewed):
                    conflicts.append(f'{league} team {tid}: main {ours.get("pipeline_name")!r}, '
                                     f'this run {entry.get("pipeline_name")!r}')
                elif reviewed[1]:
                    existing[tid] = copy.deepcopy(entry)
    if conflicts:
        raise RuntimeError('Two different reviewed FotMob team aliases for the same team; resolve them in '
                           f'{ALIASES.as_posix()} on main and publish again:\n  ' + '\n  '.join(conflicts))
    return merged


def rebuild_export(work):
    """Rebuild the compact export in the publish worktree from its store and alias file (no request)."""
    result = subprocess.run(
        [sys.executable, '-m', 'football_research.fotmob_research', 'export-features', '--from-store',
         '--data-dir', str(work/DATA), '--features-dir', str(work/FEATURES), '--aliases', str(work/ALIASES)],
        cwd=COLLECTOR, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if result.returncode != 0:
        raise RuntimeError(f'Rebuilding the FotMob export for the merged aliases failed: '
                           f'{(result.stderr or result.stdout).strip()}')


def publish_aliases(repo, work):
    """Merge the run's alias file into main's in the worktree; rebuild the export when the names changed."""
    main, run = _read_aliases(work/ALIASES), _read_aliases(repo/ALIASES)
    merged = merge_aliases(main, run)
    if merged is None:
        return
    if merged != main:
        _team_aliases().write_alias_file(merged, work/ALIASES)
    if alias_names(merged) != alias_names(run):
        rebuild_export(work)


def publish(repo, remote='origin', branch='main', include_raw=False, attempts=3, run_kind='manual'):
    """Push the collected data; returns True when a commit was pushed, False when nothing changed."""
    if run_kind not in RUN_KINDS:
        raise RuntimeError(f'Unknown FotMob run kind {run_kind!r}; expected one of {", ".join(RUN_KINDS)}')
    repo = Path(repo).resolve(); source = repo/DATA
    if not (source/'index.json').is_file():
        raise RuntimeError(f'No collector index at {INDEX.as_posix()}; nothing to publish')
    expected = index_at(repo, 'HEAD')
    folders = (*FOLDERS, 'raw') if include_raw else FOLDERS
    with tempfile.TemporaryDirectory(prefix='fotmob-publish-') as temporary:
        for attempt in range(attempts):
            git(repo, 'fetch', remote, branch)
            base = git(repo, 'rev-parse', 'FETCH_HEAD').stdout.strip()
            if index_at(repo, base) != expected:
                raise RuntimeError('Another FotMob run published since this checkout; rerun on the latest main')
            work = Path(temporary)/str(attempt)
            git(repo, 'worktree', 'add', '--detach', str(work), base)
            try:
                target = work/DATA
                for folder in folders:
                    copy_tree(source/folder, target/folder, mirror=folder in MIRRORED)
                target.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source/'index.json', target/'index.json')
                copy_tree(repo/FEATURES, work/FEATURES, mirror=True)
                publish_aliases(repo, work)
                paths = [str(DATA)] + [str(p) for p in (FEATURES, ALIASES) if (work/p).exists()]
                git(work, 'add', '-A', '--', *paths)
                if include_raw and (target/'raw').exists():
                    git(work, 'add', '--force', '--', str(DATA/'raw'))
                if git(work, 'diff', '--cached', '--quiet', check=False).returncode == 0:
                    return False
                git(work, '-c', 'user.name=github-actions[bot]', '-c',
                    'user.email=41898282+github-actions[bot]@users.noreply.github.com', 'commit', '-m',
                    MESSAGE.format(RUN_KINDS[run_kind]))
                if git(work, 'push', remote, f'HEAD:refs/heads/{branch}', check=False).returncode == 0:
                    return True
                git(repo, 'fetch', remote, branch)
                if git(repo, 'rev-parse', 'FETCH_HEAD').stdout.strip() == base:
                    raise RuntimeError('FotMob publication failed')
            finally:
                git(repo, 'worktree', 'remove', '--force', str(work))
    raise RuntimeError('Main kept advancing; FotMob publication stopped')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--include-raw', action='store_true', help='Also commit raw page payloads (default: no).')
    parser.add_argument('--run-kind', choices=sorted(RUN_KINDS), default='manual',
                        help='Which run publishes, named in the commit message (default: manual).')
    args = parser.parse_args(argv)
    try:
        pushed = publish(args.repo, include_raw=args.include_raw, run_kind=args.run_kind)
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as error:
        print(f'git {" ".join(error.cmd[3:4])} failed: {(error.stderr or "").strip()}', file=sys.stderr)
        return 2
    print('Published FotMob data.' if pushed else 'No new FotMob data to publish.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
