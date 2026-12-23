"""Make the throwaway copy the season rehearsal runs in: a small repository with its own local "origin".

    python evaluation/season_rehearsal/sandbox.py --base <folder>          # once: a bare, pruned "origin"
    sandbox.clone(base, folder)                                            # one working copy per scenario

The copy holds the committed files of this checkout, without the bulk a rehearsal does not read (old forecast
archives, the FotMob record store, the studies' largest result tables). Only committed files are copied, so nothing private
(.env, .football_bets/) can reach it. Every workflow command then runs in the copy and pushes to the copy's own
origin on the same disk: nothing can reach GitHub.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess

REPO = Path(__file__).resolve().parents[2]
KEEP_SNAPSHOTS = 3
# Given to the copy's own git processes only; the computer's git settings are never touched.
SETTINGS = {'core.longpaths': 'true', 'core.autocrlf': 'false', 'gc.auto': '0', 'user.name': 'rehearsal',
            'user.email': 'rehearsal@example.invalid'}
BOT = ('-c', 'user.name=rehearsal', '-c', 'user.email=rehearsal@example.invalid')
DROP = ('fotmob_collector/data/checkpoints/', 'fotmob_collector/data/reports/', 'fotmob_collector/data/normalized/',
        'football_output_v2/raw/shortlist_history/', '.football_cache/api_football/state/',
        '.football_cache/bbs/state/')
KEEP = ('fotmob_collector/data/normalized/fotmob/UEL/2026-2027/',)
# Studies' result tables. Smaller files there are kept: the live programs read their fitted numbers from evaluation/ and
# their club names from docs/audits/ (without them every match is priced by the older research model).
STUDIES, STUDY_BYTES = ('evaluation/', 'docs/'), 800_000


def settings_env():
    out = {'GIT_CONFIG_COUNT': str(len(SETTINGS)), 'GIT_TERMINAL_PROMPT': '0'}
    for i, (key, value) in enumerate(SETTINGS.items()):
        out.update({f'GIT_CONFIG_KEY_{i}': key, f'GIT_CONFIG_VALUE_{i}': value})
    return out


def git(repo, *args, **kwargs):
    done = subprocess.run(['git', '-C', str(repo), *args], text=True, capture_output=True, encoding='utf-8',
                          stdin=subprocess.DEVNULL, env={**os.environ, **settings_env()}, **kwargs)
    if done.returncode:
        raise RuntimeError(f'git {args[0]}: {done.stderr.strip()[-600:]}')
    return done.stdout


def snapshots_to_keep(repo, count=KEEP_SNAPSHOTS):
    root = Path(repo) / 'football_output_v2/performance/snapshots'
    runs = sorted((json.loads(p.read_text(encoding='utf-8'))['generated_at_utc'], p.parent.name)
                  for p in root.glob('*/selection_summary.json'))
    return {name for _, name in runs[-count:]}


def wanted(path, size, snapshots):
    if any(path.startswith(k) for k in KEEP):
        return True
    if any(path.startswith(d) for d in DROP) or (path.startswith(STUDIES) and size > STUDY_BYTES):
        return False
    parts = path.split('/')
    if path.startswith('football_output_v2/performance/snapshots/'):
        return parts[3] in snapshots
    return True


def build(base, repo=REPO, snapshots=None):
    """A bare repository at `base` whose main is this checkout's HEAD, pruned, as one commit."""
    base = Path(base)
    if base.exists():
        raise SystemExit(f'{base} exists already')
    kept = snapshots or snapshots_to_keep(repo)
    entries = []
    for entry in git(repo, 'ls-tree', '-r', '-l', '-z', 'HEAD').split('\0'):
        if entry:
            mode, kind, sha, size, path = *entry.split('\t', 1)[0].split(), entry.split('\t', 1)[1]
            if wanted(path, int(size), kept):
                entries.append(f'{mode} {kind} {sha}\t{path}')
    subprocess.run(['git', 'init', '--bare', '-q', '-b', 'main', str(base)], check=True)
    index = base / 'rehearsal.index'
    objects = Path(git(repo, 'rev-parse', '--path-format=absolute', '--git-path', 'objects').strip())
    env = {**os.environ, 'GIT_INDEX_FILE': str(index), 'GIT_ALTERNATE_OBJECT_DIRECTORIES': str(objects)}
    subprocess.run(['git', '-C', str(base), 'update-index', '-z', '--index-info'], check=True, env=env,
                   input='\0'.join(entries).encode('utf-8') + b'\0')
    tree = subprocess.run(['git', '-C', str(base), 'write-tree'], check=True, env=env, capture_output=True,
                          text=True).stdout.strip()
    commit = subprocess.run(['git', '-C', str(base), *BOT, 'commit-tree', tree, '-m', 'Rehearsal copy'], check=True,
                            env=env, capture_output=True, text=True).stdout.strip()
    subprocess.run(['git', '-C', str(base), 'update-ref', 'refs/heads/main', commit], check=True, env=env)
    # Copy the borrowed objects in, so the copy never reads the real repository again.
    subprocess.run(['git', '-C', str(base), 'repack', '-a', '-d', '-q'], check=True, env=env)
    index.unlink(missing_ok=True)
    subprocess.run(['git', '-C', str(base), 'fsck', '--connectivity-only'], check=True, capture_output=True)
    return {'files': len(entries), 'snapshots': sorted(kept), 'commit': commit}


def clone(base, folder):
    """One scenario's own origin and checkout, both on local disk."""
    folder = Path(folder)
    folder.mkdir(parents=True)
    origin, work = folder / 'o.git', folder / 'w'
    git(folder, 'clone', '-q', '--bare', str(base), str(origin))
    git(folder, 'clone', '-q', str(origin), str(work))
    remote = git(work, 'remote', 'get-url', 'origin').strip()
    if 'github' in remote.lower() or not Path(remote).exists():
        raise SystemExit(f'the copy must only know a local origin, not {remote}')
    return work


def remove(folder):
    """Delete one scenario folder this module made (git marks its object files read-only on Windows)."""
    def writable(function, path, _):
        os.chmod(path, stat.S_IWRITE)
        function(path)
    shutil.rmtree(folder, onexc=writable)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    print(json.dumps(build(parser.parse_args().base), indent=1))
