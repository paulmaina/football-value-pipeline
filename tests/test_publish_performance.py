from offline_test_case import OfflineQuotePolicyTestCase
import inspect
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from publish_performance import SNAPSHOTS, git, merge_snapshots, publish

REPO = Path(__file__).resolve().parents[1]


class ActivityOnlyReviewTests(OfflineQuotePolicyTestCase):
    def test_a_review_that_only_adds_activity_lines_still_publishes_them(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            remote, event = base / 'remote.git', base / 'event'
            subprocess.run(['git', 'init', '--bare', str(remote)], check=True, capture_output=True)
            subprocess.run(['git', 'clone', str(remote), str(event)], check=True, capture_output=True)
            git(event, 'checkout', '-b', 'main')
            for key, value in [('user.name', 'Test'), ('user.email', 'test@example.com')]:
                git(event, 'config', key, value)
            (event / 'baseline.txt').write_text('unchanged')
            git(event, 'add', '.'); git(event, 'commit', '-m', 'baseline'); git(event, 'push', 'origin', 'main')
            reviewer = base / 'review.py'
            reviewer.write_text("from pathlib import Path\n"
                                "p = Path('football_output_v2/model_activity/activity_log.jsonl')\n"
                                "p.parent.mkdir(parents=True, exist_ok=True)\n"
                                "p.open('a').write('{}\\n')\n")
            publish(event, review_command=[sys.executable, str(reviewer)])
            git(event, 'fetch', 'origin', 'main')
            self.assertEqual(git(event, 'log', '-1', '--format=%s', 'FETCH_HEAD').stdout.strip(),
                             'Record model activity (performance reports unchanged) [skip ci]')
            self.assertEqual(git(event, 'show', 'FETCH_HEAD:football_output_v2/model_activity/activity_log.jsonl').stdout,
                             '{}\n')


class PublisherTests(OfflineQuotePolicyTestCase):
    def test_conflicting_snapshot_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a', Path(d) / 'b'
            a.mkdir(); b.mkdir()
            (a / 'metadata.json').write_text('original')
            (b / 'metadata.json').write_text('changed')
            with self.assertRaisesRegex(ValueError, 'Immutable snapshot conflict'):
                merge_snapshots(a, b)
            self.assertEqual((b / 'metadata.json').read_text(), 'changed')

    def test_stale_checkout_and_push_race_preserve_remote_and_snapshots(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            remote, event, other = [base / x for x in ('remote.git', 'event', 'other')]
            subprocess.run(['git', 'init', '--bare', str(remote)], check=True, capture_output=True)
            subprocess.run(['git', 'clone', str(remote), str(event)], check=True, capture_output=True)
            git(event, 'checkout', '-b', 'main')
            for key, value in [('user.name', 'Test'), ('user.email', 'test@example.com')]:
                git(event, 'config', key, value)
            (event / 'baseline.txt').write_text('unchanged model')
            old = event / SNAPSHOTS / 'old'
            old.mkdir(parents=True); (old / 'metadata.json').write_text('original')
            git(event, 'add', '.'); git(event, 'commit', '-m', 'baseline')
            git(event, 'push', 'origin', 'main')
            subprocess.run(['git', 'clone', '-b', 'main', str(remote), str(other)], check=True, capture_output=True)
            for key, value in [('user.name', 'Test'), ('user.email', 'test@example.com')]:
                git(other, 'config', key, value)
            # Another process publishes newer reports and a new snapshot first.
            newest = other / SNAPSHOTS / 'remote'
            newest.mkdir(); (newest / 'metadata.json').write_text('remote original')
            (other / 'newer.txt').write_text('preserve me')
            git(other, 'add', '.'); git(other, 'commit', '-m', 'new remote work')
            git(other, 'push', 'origin', 'main')
            captured = event / SNAPSHOTS / 'captured'
            captured.mkdir(); (captured / 'metadata.json').write_text('capture timestamp')
            marker = base / 'race-done'
            reviewer = base / 'review.py'
            reviewer.write_text('''from pathlib import Path
import subprocess
import sys
other, marker = Path(sys.argv[1]), Path(sys.argv[2])
root = Path('football_output_v2/performance')
root.mkdir(parents=True, exist_ok=True)
(root / 'metrics.json').write_text('new reports; race=' + str(Path('race.txt').exists()))
if not marker.exists():
    (other / 'race.txt').write_text('concurrent user change')
    for args in [('add', '.'), ('commit', '-m', 'race'), ('push', 'origin', 'main')]:
        subprocess.run(['git', '-C', str(other), *args], check=True, capture_output=True)
    marker.write_text('done')
''')
            publish(event, review_command=[sys.executable, str(reviewer), str(other), str(marker)])
            git(other, 'pull', '--ff-only')
            self.assertEqual((other / 'baseline.txt').read_text(), 'unchanged model')
            self.assertEqual((other / 'newer.txt').read_text(), 'preserve me')
            self.assertEqual((other / 'race.txt').read_text(), 'concurrent user change')
            self.assertEqual((other / SNAPSHOTS / 'old/metadata.json').read_text(), 'original')
            self.assertEqual((other / SNAPSHOTS / 'captured/metadata.json').read_text(), 'capture timestamp')
            self.assertEqual((other / SNAPSHOTS / 'remote/metadata.json').read_text(), 'remote original')
            # The lost race is rebased, not reviewed again (20 Dec 2026): the reports are the ones the review made
            # from the head it read, landed on top of the concurrent change.
            self.assertEqual((other / 'football_output_v2/performance/metrics.json').read_text(), 'new reports; race=False')
            self.assertEqual(git(other, 'log', '-1', '--format=%s').stdout.strip(),
                             'Update forward-only gameweek performance reports [skip ci]')
            # The original checkout, including pending captures, is untouched.
            self.assertFalse((event / 'newer.txt').exists())
            self.assertTrue(captured.exists())


def _remote_with_clones(base):
    """A bare main with two clones: `event` (the workflow checkout) and `other` (another workflow)."""
    remote, event, other = [base / x for x in ('remote.git', 'event', 'other')]
    subprocess.run(['git', 'init', '--bare', str(remote)], check=True, capture_output=True)
    subprocess.run(['git', 'clone', str(remote), str(event)], check=True, capture_output=True)
    git(event, 'checkout', '-b', 'main')
    for key, value in [('user.name', 'Test'), ('user.email', 'test@example.com')]:
        git(event, 'config', key, value)
    closing = event / 'football_output_v2/performance/closing_odds'
    closing.mkdir(parents=True)
    (closing / 'summary.json').write_text('baseline closing')
    (event / 'football_output_v2/closing_odds').mkdir(parents=True)
    (event / 'football_output_v2/closing_odds/observations.json').write_text('baseline observations')
    git(event, 'add', '.'); git(event, 'commit', '-m', 'baseline'); git(event, 'push', 'origin', 'main')
    subprocess.run(['git', 'clone', '-b', 'main', str(remote), str(other)], check=True, capture_output=True)
    for key, value in [('user.name', 'Test'), ('user.email', 'test@example.com')]:
        git(other, 'config', key, value)
    return event, other


# A review that, while it runs, lets another workflow commit to main every time (as the closing collector did every
# 15 minutes on 20 Dec 2026), then writes its reports. It counts its runs in `runs`.
RACING_REVIEWER = '''from pathlib import Path
import subprocess
import sys
other, runs, race = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
count = int(runs.read_text()) + 1 if runs.exists() else 1
runs.write_text(str(count))
root = Path('football_output_v2/performance')
(root / 'metrics.json').write_text(f'review {count}')
(root / 'closing_odds/summary.json').write_text(f'review {count} closing')
subprocess.run(['git', '-C', str(other), 'pull', '--ff-only'], check=True, capture_output=True)
if race == 'collector':
    (other / 'football_output_v2/closing_odds/observations.json').write_text(f'observations {count}')
    (other / 'football_output_v2/performance/closing_odds/summary.json').write_text(f'collector {count}')
    subject = 'Publish pre-kickoff closing quote evidence [skip ci]'
else:
    # Main archives the same snapshot the review carries, with other bytes: the review cannot be rebased over it.
    snapshot = other / 'football_output_v2/performance/snapshots/captured'
    snapshot.mkdir(parents=True, exist_ok=True)
    (snapshot / 'metadata.json').write_text(f'main {count}')
    subject = 'Archive a snapshot'
for args in [('add', '.'), ('commit', '-m', subject), ('push', 'origin', 'main')]:
    subprocess.run(['git', '-C', str(other), *args], check=True, capture_output=True)
'''


class PushRaceTests(OfflineQuotePolicyTestCase):
    def test_a_review_that_loses_every_race_lands_after_one_review(self):
        # 20 Dec 2026: each review took about 16 minutes and the closing collector committed every 15, so all three
        # reviews lost the race and the run failed ("Main kept advancing"). The lost race is now rebased and pushed.
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            event, other = _remote_with_clones(base)
            reviewer, runs = base / 'review.py', base / 'runs'
            reviewer.write_text(RACING_REVIEWER)
            publish(event, review_command=[sys.executable, str(reviewer), str(other), str(runs), 'collector'])
            self.assertEqual(runs.read_text(), '1')
            git(other, 'pull', '--ff-only')
            self.assertEqual(git(other, 'log', '-2', '--format=%s').stdout.split('\n')[:2],
                             ['Update forward-only gameweek performance reports [skip ci]',
                              'Publish pre-kickoff closing quote evidence [skip ci]'])
            # Main's newer evidence stays; a report both rewrote keeps the review's whole file, as a forecast run does.
            self.assertEqual((other / 'football_output_v2/closing_odds/observations.json').read_text(), 'observations 1')
            self.assertEqual((other / 'football_output_v2/performance/metrics.json').read_text(), 'review 1')
            self.assertEqual((other / 'football_output_v2/performance/closing_odds/summary.json').read_text(),
                             'review 1 closing')

    def test_a_snapshot_main_also_archived_is_reviewed_again_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            event, other = _remote_with_clones(base)
            captured = event / SNAPSHOTS / 'captured'
            captured.mkdir(parents=True); (captured / 'metadata.json').write_text('capture timestamp')
            reviewer, runs = base / 'review.py', base / 'runs'
            reviewer.write_text(RACING_REVIEWER)
            before = git(event, 'ls-remote', 'origin', 'refs/heads/main').stdout.split()[0]
            with self.assertRaisesRegex(ValueError, 'Immutable snapshot conflict'):
                publish(event, review_command=[sys.executable, str(reviewer), str(other), str(runs), 'snapshot'])
            self.assertEqual(runs.read_text(), '1')
            git(other, 'pull', '--ff-only')
            # Nothing of the review landed; main's own archive is untouched.
            self.assertNotEqual(git(other, 'rev-parse', 'HEAD').stdout.strip(), before)
            self.assertEqual(git(other, 'log', '-1', '--format=%s').stdout.strip(), 'Archive a snapshot')
            self.assertEqual((other / SNAPSHOTS / 'captured/metadata.json').read_text(), 'main 1')


class ReviewTimeLimitTests(OfflineQuotePolicyTestCase):
    def test_the_job_has_time_for_every_review_the_publisher_may_run(self):
        # 14-15 Dec 2026: the slowest review with its validation took 18 minutes; three runs whose push lost a race
        # were cancelled at 25 minutes in their second review.
        flow = yaml.load((REPO / '.github/workflows/forward-performance.yml').read_text(encoding='utf-8'),
                         Loader=yaml.BaseLoader)
        reviews = inspect.signature(publish).parameters['attempts'].default
        self.assertGreater(int(flow['jobs']['evaluate']['timeout-minutes']), 1.25 * 18 * reviews)


class PublisherValidationTests(OfflineQuotePolicyTestCase):
    def test_failed_validation_blocks_push_and_retains_attempt_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);remote=base/'remote.git';repo=base/'event'
            subprocess.run(['git','init','--bare',str(remote)],check=True,capture_output=True)
            subprocess.run(['git','clone',str(remote),str(repo)],check=True,capture_output=True)
            git(repo,'checkout','-b','main')
            git(repo,'config','user.name','CI Test');git(repo,'config','user.email','ci@example.com')
            (repo/'baseline.txt').write_text('keep')
            git(repo,'add','.');git(repo,'commit','-m','baseline');git(repo,'push','origin','main')
            initial=git(repo,'rev-parse','HEAD').stdout.strip()
            reviewer=base/'review.py'
            reviewer.write_text("from pathlib import Path\np=Path('football_output_v2/performance');p.mkdir(parents=True)\n(p/'metrics.json').write_text('{}')\n")
            diagnostics=repo/'workflow_artifacts';diagnostics.mkdir();(diagnostics/'preflight.json').write_text('keep preflight')
            with self.assertRaises(subprocess.CalledProcessError):
                publish(repo,review_command=[sys.executable,str(reviewer)],
                    validation_command=[sys.executable,'-c','raise SystemExit(3)'],artifact_dir=Path('workflow_artifacts'))
            self.assertEqual(git(repo,'ls-remote','origin','refs/heads/main').stdout.split()[0],initial)
            self.assertEqual((diagnostics/'performance/metrics.json').read_text(),'{}')
            self.assertEqual((diagnostics/'preflight.json').read_text(),'keep preflight')
            self.assertFalse((repo/'football_output_v2/performance/metrics.json').exists())

    def test_artifact_destination_cannot_overwrite_checkout_or_escape_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            for destination in (Path('.'),Path('../workflow_artifacts'),Path('football_output_v2')):
                with self.assertRaisesRegex(ValueError,'Artifact destination'):
                    publish(Path(tmp),artifact_dir=destination)


if __name__ == '__main__':
    unittest.main()
