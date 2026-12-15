"""The forecast run's push against a moving main (15 Dec 2026): a lost race is rebased and pushed again within the time
limit, never regenerated unless main changed something the forecast rests on, and the run summary names the workflow it
raced with. Scratch repositories only."""
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

import forecast_push as fp
from offline_test_case import OfflineQuotePolicyTestCase
from publish_performance import git
from tests.test_publish_scheduled_forecasts import repo

ROOT = Path(__file__).resolve().parents[1]
USAGE, ACTIVITY = fp.APPEND_ONLY
RAW = 'football_output_v2/raw/forecast.csv'
REPORT = 'football_output_v2/performance/metrics.json'
META = 'football_output_v2/performance/snapshots/aaaa/metadata.json'
CLOSING = 'Publish pre-kickoff closing quote evidence [skip ci]'


class ForecastPushTest(OfflineQuotePolicyTestCase):
    def setUp(self):
        super().setUp()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)
        self.source, _ = repo(self.tmp)
        self.commit(self.source, 'seed files', {
            USAGE: '{"run": 1}\n', ACTIVITY: '{"id": "a"}\n', RAW: 'old', REPORT: '{"n": 1}',
            'football_output_v2/raw/prediction_runs/old/run.csv': 'old run', 'keep.txt': 'keep'})
        git(self.source, 'push', 'origin', 'main')
        self.base = git(self.source, 'rev-parse', 'HEAD').stdout.strip()
        self.work = self.tmp / 'work'
        git(self.source, 'worktree', 'add', '--detach', str(self.work), self.base)
        self.summary = self.tmp / 'summary.md'
        environment = patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(self.summary)})
        environment.start()
        self.addCleanup(environment.stop)
        self.clock, self.waits = 0.0, []

    def commit(self, work, message, files, delete=()):
        for name, content in files.items():
            path = Path(work) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode())
        git(work, 'add', '-f', '--', *files) if files else None
        for name in delete:
            git(work, 'rm', '-q', '--', name)
        git(work, '-c', 'user.name=someone', '-c', 'user.email=s@example.invalid', 'commit', '-m', message)
        return git(work, 'rev-parse', 'HEAD').stdout.strip()

    def forecast(self):
        """The run's two commits: the forecast, then its capture and review."""
        sha = self.commit(self.work, 'Generate automated pre-match forecasts', {RAW: 'new'})
        self.commit(self.work, 'Capture and grade automated forecasts', {
            META: json.dumps({'archive_id': 'a' * 40, 'git_commit_sha': sha}), REPORT: '{"n": 2}',
            USAGE: '{"run": 1}\n{"run": "forecast"}\n', ACTIVITY: '{"id": "a"}\n{"id": "b"}\n'},
            delete=['football_output_v2/raw/prediction_runs/old/run.csv'])
        return sha

    def concurrent(self, files, message=CLOSING):
        self.commit(self.source, message, files)
        git(self.source, 'push', 'origin', 'main')

    def land(self, **kwargs):
        def sleep(seconds):
            self.waits.append(seconds)
            self.clock += seconds
        return fp.land(self.work, self.base, sleep=sleep, monotonic=lambda: self.clock, **kwargs)

    def main(self, path):
        git(self.source, 'fetch', 'origin', 'main')
        result = git(self.source, 'show', f'FETCH_HEAD:{path}', check=False)
        return result.stdout if result.returncode == 0 else None

    def test_no_race_pushes_the_commits_as_they_are(self):
        self.forecast()
        head = git(self.work, 'rev-parse', 'HEAD').stdout.strip()
        self.assertEqual(self.land(), head)
        self.assertFalse(self.summary.exists())
        self.assertEqual(self.waits, [])

    def test_a_lost_race_is_rebased_and_keeps_both_sides(self):
        old = self.forecast()
        self.concurrent({'football_output_v2/closing_odds/observations/q.json': 'quote',
                         USAGE: '{"run": 1}\n{"run": "closing"}\n', REPORT: '{"n": "closing"}'})
        self.concurrent({ACTIVITY: '{"id": "a"}\n{"id": "b"}\n{"id": "c"}\n'},
                        'Refresh live C6 research fits to the 2026-12-14 window [skip ci]')
        self.concurrent({'keep.txt': 'edited'}, 'Merge pull request #1')
        onto = git(self.source, 'rev-parse', 'HEAD').stdout.strip()
        head = self.land()
        self.assertEqual(self.main('football_output_v2/closing_odds/observations/q.json'), 'quote')
        self.assertEqual((self.main(RAW), self.main('keep.txt'), self.main(REPORT)), ('new', 'edited', '{"n": 2}'))
        # The logs hold main's lines, then the run's new ones, each once.
        self.assertEqual(self.main(USAGE), '{"run": 1}\n{"run": "closing"}\n{"run": "forecast"}\n')
        self.assertEqual(self.main(ACTIVITY), '{"id": "a"}\n{"id": "b"}\n{"id": "c"}\n')
        self.assertIsNone(self.main('football_output_v2/raw/prediction_runs/old/run.csv'))
        # A linear history on main: the two commits, then main's tip; messages and the bot's name kept.
        log = git(self.source, 'log', '--format=%H|%an|%s', '-3', 'FETCH_HEAD').stdout.splitlines()
        self.assertEqual([line.split('|', 1)[1] for line in log[:2]],
                         ['github-actions[bot]|Capture and grade automated forecasts',
                          'github-actions[bot]|Generate automated pre-match forecasts'])
        self.assertEqual((log[0].split('|')[0], log[2].split('|')[0]), (head, onto))
        # The archived snapshot names the forecast commit that is on main, not the one the rebase replaced.
        named = json.loads(self.main(META))['git_commit_sha']
        self.assertEqual(named, log[1].split('|')[0])
        self.assertNotEqual(named, old)
        summary = self.summary.read_text(encoding='utf-8')
        self.assertIn('Landed (2 pushes', summary)
        self.assertIn('- `closing-odds.yml`: ', summary)
        self.assertIn('- `research-c6-fits.yml`: ', summary)
        self.assertIn('- not a workflow (someone): ', summary)
        self.assertIn(f'{REPORT}.', summary)

    def test_main_changing_the_forecasts_inputs_or_snapshots_is_not_rebased(self):
        self.commit(self.work, 'Generate automated pre-match forecasts', {RAW: 'new', '.football_cache/2627_E0.csv': 'ours'})
        before = git(self.work, 'rev-parse', 'HEAD').stdout
        self.concurrent({'.football_cache/2627_E0.csv': 'theirs'}, 'Refresh validated domestic training data [skip ci]')
        with self.assertRaisesRegex(fp.Overlap, '2627_E0.csv'):
            self.land()
        self.assertEqual(self.main(RAW), 'old')
        self.assertEqual(git(self.work, 'rev-parse', 'HEAD').stdout, before)
        summary = self.summary.read_text(encoding='utf-8')
        self.assertIn('generated again', summary)
        self.assertIn('`refresh-training-data.yml`', summary)

    def test_an_identical_change_on_both_sides_is_no_overlap(self):
        self.commit(self.work, 'Generate automated pre-match forecasts', {RAW: 'new', '.football_cache/2627_E0.csv': 'same'})
        self.concurrent({'.football_cache/2627_E0.csv': 'same'})
        self.land()
        self.assertEqual(self.main(RAW), 'new')

    def test_a_shallow_checkout_rebases_past_a_merge_of_an_older_branch(self):
        """As on a runner (fetch-depth 1), with main advanced by a merge whose branch left main before the checkout."""
        git(self.source, 'branch', 'older', f'{self.base}^')
        shallow = self.tmp / 'shallow'
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--branch', 'main', (self.tmp / 'remote.git').as_uri(),
                        str(shallow)], check=True, capture_output=True)
        self.work = shallow
        self.forecast()
        git(self.source, 'checkout', '-q', 'older')
        self.commit(self.source, 'on the branch', {'branch.txt': 'b'})
        git(self.source, 'checkout', '-q', 'main')
        git(self.source, 'merge', '--no-ff', '-m', 'Merge pull request #2', 'older')
        git(self.source, 'push', 'origin', 'main')
        self.land()
        self.assertEqual((self.main(RAW), self.main('branch.txt')), ('new', 'b'))
        summary = self.summary.read_text(encoding='utf-8')
        self.assertIn('Merge pull request #2', summary)
        self.assertNotIn('on the branch', summary)

    def refused(self, races=()):
        """Every push refused; main also advances before each retry named in `races`."""
        real, pushes = fp._git, []
        def fake(work, *args, **kwargs):
            if args[0] == 'push':
                pushes.append(args)
                if len(pushes) in races:
                    self.concurrent({f'race{len(pushes)}.txt': 'x'})
                return subprocess.CompletedProcess(args, 1, b'', b'remote: try later')
            return real(work, *args, **kwargs)
        return patch.object(fp, '_git', fake), pushes

    def test_it_backs_off_and_stops_at_ten_minutes(self):
        self.forecast()
        refused, pushes = self.refused(races=(1, 3))
        with refused, patch.object(fp.random, 'uniform', return_value=1.0):
            with self.assertRaisesRegex(fp.PushTimeout, 'within 10 minutes: remote: try later'):
                self.land()
        self.assertEqual(self.waits[:8], [1, 2, 5, 10, 20, 40, 60, 60])
        self.assertEqual(self.clock, 600)
        self.assertEqual(len(pushes), len(self.waits) + 1)  # one last push at the limit
        summary = self.summary.read_text(encoding='utf-8')
        self.assertIn('Did not land within 10 minutes', summary)
        self.assertEqual(summary.count(CLOSING), 2)
        self.assertEqual(self.main(RAW), 'old')

    def test_a_log_that_is_not_an_append_is_refused(self):
        with self.assertRaises(fp.Overlap):
            fp.appended('log', b'one\n', b'two\n', b'one\n')
        self.assertEqual(fp.appended('log', b'1\n', b'1\n2\n', b'1\n3'), b'1\n3\n2\n')

    def test_every_named_commit_subject_is_one_a_workflow_writes(self):
        """The subjects in WORKFLOW_COMMITS exist in the publishers, and every bot commit in them is named."""
        paths = [p for folder in (ROOT, ROOT / 'scripts') for p in folder.glob('*.py') if p.name != 'forecast_push.py']
        source = '\n'.join(p.read_text(encoding='utf-8') for p in paths)
        for start, name in fp.WORKFLOW_COMMITS:
            with self.subTest(subject=start):
                self.assertIn(start.split(' (forecast')[0], source)
                self.assertTrue((ROOT / '.github/workflows' / name.split(',')[0]).exists())
        for subject in re.findall(r"""'((?:Refresh|Collect|Log|Publish|Reserve|Update|Record)[^'\n]*)\[skip ci\]'""", source):
            if not subject.startswith('Record model activity (forecasts unchanged)'):  # the forecast run's own
                self.assertIsNotNone(fp.workflow_of(subject), subject)
        self.assertEqual(fp.workflow_of('Collect FotMob research data (weekly top-up) [skip ci]'), 'collect-fotmob.yml')
        self.assertIsNone(fp.workflow_of('Merge pull request #340'))
