"""Publish the FotMob collector's data from a manual workflow run onto main.

Copies what the collector wrote under ``fotmob_collector/data`` into a fresh worktree of the remote branch and
pushes it, retrying when main moved on meanwhile (other workflows commit often). Raw page payloads are left
out unless ``--include-raw`` is given; the workflow uploads them as a run artifact instead. ``data/raw/`` is
git-ignored (fotmob_collector/.gitignore), so ``--include-raw`` adds it with ``git add --force``. If another FotMob
run published since this run's checkout (the index on main changed), it stops rather than overwrite it.
"""
import argparse
from pathlib import Path
import shutil
import tempfile

from publish_performance import git

DATA = Path('fotmob_collector/data')
INDEX = DATA/'index.json'
# Sub-folders the collector writes besides raw/ (normalised records, reports, checkpoints, exports).
FOLDERS = ('normalized', 'reports', 'checkpoints', 'exports')
MESSAGE = 'Collect FotMob research data (manual run) [skip ci]'


def index_at(repo, ref):
    result = git(repo, 'show', f'{ref}:{INDEX.as_posix()}', check=False)
    return result.stdout if result.returncode == 0 else None


def copy_tree(source, target):
    if not source.exists():
        return
    for file in sorted(source.rglob('*')):
        if file.is_symlink():
            raise ValueError(f'Symlink in FotMob data: {file}')
        if file.is_file():
            dest = target/file.relative_to(source)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, dest)


def publish(repo, remote='origin', branch='main', include_raw=False, attempts=3):
    """Push the collected data; returns True when a commit was pushed, False when nothing changed."""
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
                    copy_tree(source/folder, target/folder)
                target.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source/'index.json', target/'index.json')
                git(work, 'add', '--', str(DATA))
                if include_raw and (target/'raw').exists():
                    git(work, 'add', '--force', '--', str(DATA/'raw'))
                if git(work, 'diff', '--cached', '--quiet', check=False).returncode == 0:
                    return False
                git(work, '-c', 'user.name=github-actions[bot]', '-c',
                    'user.email=41898282+github-actions[bot]@users.noreply.github.com', 'commit', '-m', MESSAGE)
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
    args = parser.parse_args(argv)
    pushed = publish(args.repo, include_raw=args.include_raw)
    print('Published FotMob data.' if pushed else 'No new FotMob data to publish.')


if __name__ == '__main__':
    main()
