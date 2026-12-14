"""scripts/cache_footprint.py: read-only inventory of caches and data stores (cache overlap audit, 3 Dec 2026)."""
import builtins
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import cache_footprint  # noqa: E402


def git(repo, *args):
    env = {**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@example.invalid',
           'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@example.invalid'}
    # No automatic maintenance or gc: newer git detaches it after a commit, and its background writes to .git/objects
    # would race the no-write check below.
    subprocess.run(['git', '-c', 'maintenance.auto=false', '-c', 'gc.auto=0', '-C', str(repo), *args], check=True,
                   capture_output=True, env=env,
                   stdin=subprocess.DEVNULL)


def state(root):
    """Every file and folder below root, .git included: path, size, modification time and content hash."""
    out = {}
    for folder, dirs, files in os.walk(root):
        for name in dirs:
            out[os.path.relpath(os.path.join(folder, name), root)] = 'dir'
        for name in files:
            path = os.path.join(folder, name)
            info = os.stat(path)
            with open(path, 'rb') as handle:
                out[os.path.relpath(path, root)] = (info.st_size, info.st_mtime_ns,
                                                    hashlib.sha256(handle.read()).hexdigest())
    return out


class Forbidden(AssertionError):
    pass


def forbid(*_, **__):
    raise Forbidden('cache_footprint must not write, delete, move or connect')


@contextlib.contextmanager
def read_only():
    """Any write, delete, move or network connection from Python fails the test."""
    real_open = builtins.open

    def guarded_open(file, mode='r', *args, **kwargs):
        if any(flag in mode for flag in 'wax+'):
            forbid()
        return real_open(file, mode, *args, **kwargs)

    with contextlib.ExitStack() as stack:
        stack.enter_context(patch('builtins.open', guarded_open))
        stack.enter_context(patch('io.open', guarded_open))
        for target in ('os.remove', 'os.unlink', 'os.rmdir', 'os.removedirs', 'os.rename', 'os.replace',
                       'os.mkdir', 'os.makedirs', 'shutil.rmtree', 'shutil.move', 'shutil.copy', 'shutil.copyfile',
                       'pathlib.Path.write_text', 'pathlib.Path.write_bytes', 'pathlib.Path.unlink',
                       'pathlib.Path.mkdir', 'pathlib.Path.rename', 'pathlib.Path.replace', 'pathlib.Path.touch',
                       'socket.socket.connect', 'socket.create_connection'):
            stack.enter_context(patch(target, forbid))
        yield


class CacheFootprintTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        repo = self.repo = Path(self.temp.name)
        git(repo, 'init', '-q')
        files = {
            '.football_cache/2526_E0.csv': 1000,
            '.football_cache/oddsapi_odds_EPL_eu.json': 300,
            '.football_cache/api_football/state/observations/match/a.json': 700,
            '.football_cache/api_football/state/responses/b.json': 5000,
            '.football_cache/bbs/state/observations/match/c.json': 10,
            'fotmob_collector/data/normalized/fotmob/EPL/2025/1.json.gz': 9000,
            'fotmob_collector/data/raw/fotmob/1.json.gz': 50000,
            'data/feature_cache/espn_schedules/x.json': 4097,
            'football_output_v2/raw/shortlist_history/conservative_decisions_1.csv': 20000,
            'reader.py': 50,
        }
        for path, size in files.items():
            (repo/path).parent.mkdir(parents=True, exist_ok=True)
            (repo/path).write_bytes(b'x' * size)
        (repo/'.gitignore').write_text('fotmob_collector/data/raw/\ndata/feature_cache/\n')
        git(repo, 'add', '-A'); git(repo, 'commit', '-q', '-m', 'data')
        (repo/'fotmob_collector/data/normalized/fotmob/EPL/2025/1.json.gz').write_bytes(b'y' * 9000)
        git(repo, 'commit', '-q', '-am', 'refetch')

    def run_main(self, *args):
        out = io.StringIO()
        with read_only(), contextlib.redirect_stdout(out):
            self.assertEqual(cache_footprint.main(['--root', str(self.repo), *args]), 0)
        return out.getvalue()

    def test_never_writes_deletes_or_connects(self):
        before = state(self.repo)
        markdown = self.run_main('--git-history')
        data = json.loads(self.run_main('--git-history', '--json'))
        self.assertEqual(state(self.repo), before)  # .git included: no index refresh, no new object, no file
        self.assertIn('| fotmob_collector/data/raw (raw pages) | 1 |', markdown)
        self.assertTrue(data['git_history']['stores'])

    def test_guard_catches_a_write(self):
        with self.assertRaises(Forbidden), read_only():
            (self.repo/'new.txt').write_text('x')
        with self.assertRaises(Forbidden), read_only():
            open(self.repo/'reader.py', 'a').close()
        with self.assertRaises(Forbidden), read_only():
            shutil.rmtree(self.repo/'data')
        with self.assertRaises(Forbidden), read_only():
            socket.create_connection(('example.invalid', 80))

    def test_counts_tracked_and_local_only(self):
        data = json.loads(self.run_main('--json', '--cluster-bytes', '4096'))
        stores = {r['store']: r for r in data['stores']}
        raw = stores['fotmob_collector/data/raw (raw pages)']
        self.assertEqual((raw['files'], raw['bytes'], raw['tracked_files'], raw['local_only_bytes']), (1, 50000, 0, 50000))
        self.assertEqual(raw['disk_bytes'], 13 * 4096)
        espn = stores['data/feature_cache/espn_schedules']
        self.assertEqual((espn['local_only_files'], espn['disk_bytes']), (1, 8192))
        self.assertEqual(stores['.football_cache: football-data.co.uk season CSVs']['tracked_files'], 1)
        requests = stores['.football_cache: request caches (The Odds API payloads, closing quotes, fixtures.csv; '
                          'git-ignored)']
        self.assertEqual(requests['files'], 1)
        matches = stores['.football_cache/api_football: match observations']
        self.assertEqual((matches['files'], matches['bytes'], matches['tracked_files']), (1, 700, 1))
        self.assertEqual(stores[cache_footprint.OTHER]['tracked_files'], 2)  # reader.py and .gitignore
        self.assertEqual(data['checkout']['files'], 11)

    def test_git_history_weight_by_store(self):
        data = json.loads(self.run_main('--json', '--git-history'))
        history = {r['store']: r for r in data['git_history']['stores']}
        normalized = history['fotmob_collector/data/normalized (gzip records)']
        self.assertEqual((normalized['blobs'], normalized['raw_bytes']), (2, 18000))  # both versions of the record
        self.assertNotIn('fotmob_collector/data/raw (raw pages)', history)  # never committed
        self.assertIn('count', data['git_history']['count_objects'])

    def test_paths_no_longer_tracked_are_not_named(self):
        (self.repo/'old name').mkdir(); (self.repo/'old name/f.txt').write_text('x')
        git(self.repo, 'add', '-A'); git(self.repo, 'commit', '-q', '-m', 'old')
        git(self.repo, 'rm', '-q', '-r', 'old name'); git(self.repo, 'commit', '-q', '-m', 'renamed')
        out = self.run_main('--json', '--git-history')
        self.assertNotIn('old name', out)
        stores = {r['store'] for r in json.loads(out)['git_history']['stores']}
        self.assertIn(cache_footprint.GONE, stores)
        self.assertIn('other: reader.py', stores)

    def test_store_patterns(self):
        self.assertEqual(cache_footprint.store_of('.football_cache/2526_E0.csv'),
                         '.football_cache: football-data.co.uk season CSVs')
        self.assertEqual(cache_footprint.store_of('.football_cache/domestic_backfill/1516_E0.csv'),
                         '.football_cache/domestic_backfill (2015/16-2020/21)')
        self.assertEqual(cache_footprint.store_of('scripts/cache_footprint.py'), cache_footprint.OTHER)
        for name in ('.football_cache/fixtures.csv', '.football_cache/closing_v1_abc.json',
                     '.football_cache/oddsapi_events_EPL.json'):
            self.assertTrue(cache_footprint.store_of(name).startswith('.football_cache: request caches'), name)

    def test_largest_folders_skip_pass_through_parents(self):
        rows = cache_footprint.largest_folders([('a/b/c/f1', 10_000), ('a/b/c/f2', 10_000), ('d/f3', 100)], 4096)
        self.assertEqual([r['folder'] for r in rows], ['a/b/c', 'd'])


if __name__ == '__main__':
    unittest.main()
