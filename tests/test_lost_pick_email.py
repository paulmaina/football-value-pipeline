"""One email for each lost-pick alarm (lost_pick_email.py; Paul, 22 Dec 2026), through both real publishers and real git
pushes: a bare main and one checkout per workflow, as on GitHub. The alarms themselves are tests/test_lost_pick_alarms.py."""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import yaml

import forecast_push
import lost_pick_alarms as lpa
import lost_pick_email as lpe
import publish_performance
import publish_scheduled_forecasts
from offline_test_case import OfflineQuotePolicyTestCase
from publish_performance import git

REPO = Path(__file__).resolve().parents[1]
T0 = lpa.START + timedelta(days=1)
MESSAGE = 'LOST PICKS ALARM: Master: 40 of 100 picks lost'


def review(work: Path, clock: datetime, count: int, lost: int, generated: datetime, clear) -> None:
    """A review in a publisher's checkout: the real alarms on `count` graded master picks of runs since `generated`, the
    first `lost` of them lost, with the checks saved on main carried over."""
    root = Path(work) / 'football_output_v2'
    rows = [{'home_team': f'H{i}', 'away_team': f'A{i}', 'league': 'EPL', 'market': 'Asian Handicap Home -0.5',
             'kickoff_utc': (generated + timedelta(hours=1, minutes=i)).isoformat(), 'unit_profit': -1.0 if i < lost else .45,
             'snapshot_generated_utc': generated.isoformat(), 'ranking_no_loss_probability': .8} for i in range(count)]
    _, state = lpa.review(root, {'master': rows, 'lucky': [], 'cagey': []}, [], clock, clear)
    for path, text in ((lpa.STATE, json.dumps(state, indent=2, sort_keys=True) + '\n'),
                       ('performance/README.md', clock.isoformat()),
                       ('performance/full_report.md', clock.isoformat()),
                       ('readable/football_performance_report.xlsx', clock.isoformat())):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding='utf-8', newline='\n')


class GitHub(OfflineQuotePolicyTestCase):
    """A main branch and the two workflows that review it."""

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.base, self.runs = Path(folder.name), 0
        remote = self.base / 'remote.git'
        subprocess.run(['git', 'init', '--bare', '-b', 'main', str(remote)], check=True, capture_output=True)
        for name in ('forecast', 'forward'):
            subprocess.run(['git', 'clone', str(remote), str(self.base / name)], check=True, capture_output=True)
            for key, value in (('user.name', 'Test'), ('user.email', 'test@example.invalid'), ('core.autocrlf', 'false')):
                git(self.base / name, 'config', key, value)
            if name == 'forecast':
                git(self.base / name, 'checkout', '-B', 'main')
                (self.base / name / 'keep.txt').write_text('seed')
                git(self.base / name, 'add', '.')
                git(self.base / name, 'commit', '-m', 'seed')
                git(self.base / name, 'push', 'origin', 'main')
        sleeping = mock.patch('time.sleep')
        self.sleep = sleeping.start()
        self.addCleanup(sleeping.stop)

    def publish(self, workflow: str, clock: datetime, count=100, lost=40, generated=T0, clear=None) -> dict:
        """One whole run of `workflow` up to its email step, with a run id of its own; returns the run for `email`."""
        self.runs += 1
        run = {'workflow': workflow, 'GITHUB_RUN_ID': str(self.runs), 'GITHUB_RUN_ATTEMPT': '1',
               'GITHUB_OUTPUT': str(self.base / f'output-{self.runs}'),
               'GITHUB_STEP_SUMMARY': str(self.base / f'summary-{self.runs}')}
        def steps(command, cwd=None, **more):
            """The publishers' commands: the review runs here, git for real, and every other step does nothing."""
            if command[0] == 'git':
                return run_command(command, cwd=cwd, **more)
            if command[1] == 'football_value_pipeline_v2_standalone.py':
                raw = Path(cwd) / 'football_output_v2/raw'
                raw.mkdir(parents=True, exist_ok=True)
                (raw / 'forecast.csv').write_text(clock.isoformat())
            elif command[1:3] == ['performance_tracking.py', 'review']:
                review(cwd, clock, count, lost, generated, clear)

        run_command = subprocess.run
        with mock.patch.dict(os.environ, {k: v for k, v in run.items() if k != 'workflow'}), redirect_stdout(io.StringIO()):
            if workflow == 'forward':
                with mock.patch.object(publish_performance.subprocess, 'run', steps):
                    publish_performance.publish(self.base / workflow)
            else:
                publish_scheduled_forecasts.publish(self.base / workflow, runner=steps)
        written = dict(line.split('=', 1) for line in Path(run['GITHUB_OUTPUT']).read_text(encoding='utf-8').splitlines())
        run['review_commit'] = written['review_commit']
        return run

    def email(self, run: dict, **more):
        """The run's last step as the workflow calls it: (exit code, the errors it prints)."""
        out = io.StringIO()
        with mock.patch.dict(os.environ, {k: v for k, v in {**run, **more}.items() if k.startswith('GITHUB')}), \
                redirect_stdout(out):
            code = lpe.main(['--repo', str(self.base / run['workflow']), '--review-commit', run['review_commit']])
        return code, [line for line in out.getvalue().splitlines() if line.startswith('::error')]

    def overlap(self, outer: dict, inner: dict) -> tuple:
        """Both workflows at once: `inner` reviews and lands after `outer` has reviewed and before it pushes, so `outer`
        loses the push race, is rebased and lands last."""
        land, ran = forecast_push.land, []

        def late(*args, **kwargs):
            if not ran:
                ran.append(None)
                ran[0] = self.publish(**inner)
            return land(*args, **kwargs)
        with mock.patch.object(forecast_push, 'land', late):
            last = self.publish(**outer)
        return last, ran[0]

    def on_main(self, path: str):
        git(self.base / 'forward', 'fetch', 'origin', 'main')
        found = git(self.base / 'forward', 'show', f'FETCH_HEAD:{path}', check=False)
        return json.loads(found.stdout) if found.returncode == 0 else None

    def assertEmails(self, answer, text=MESSAGE):
        code, errors = answer
        self.assertEqual((code, len(errors)), (1, 1), errors)
        self.assertIn(text, errors[0])

    def assertQuiet(self, *runs):
        for run in runs:
            self.assertEqual(self.email(run), (0, []))


class OneEmailPerAlarm(GitHub):
    def test_it_fires_in_the_forecast_run(self):
        run = self.publish('forecast', T0 + timedelta(days=30))
        self.assertEmails(self.email(run))
        self.assertIn(MESSAGE, Path(run['GITHUB_STEP_SUMMARY']).read_text(encoding='utf-8'))
        sent = self.on_main(lpe.SENT)
        self.assertEqual([(e['alarm'], e['at'], e['run']) for e in sent], [('master', 100, '1-1')])
        for day, workflow in ((30.1, 'forward'), (60, 'forecast')):  # it stays on
            later = self.publish(workflow, T0 + timedelta(days=day), count=130)
            self.assertTrue(lpe.alarms_on(self.on_main(lpe.STATE)))
            self.assertQuiet(later)
        self.assertEqual(self.on_main(lpe.SENT), sent)  # no review rewrites the record

    def test_it_fires_in_the_forward_review(self):
        self.assertEmails(self.email(self.publish('forward', T0 + timedelta(days=30))))
        for day, workflow in ((30.1, 'forecast'), (60, 'forward')):
            self.assertQuiet(self.publish(workflow, T0 + timedelta(days=day), count=130))
        self.assertEqual(len(self.on_main(lpe.SENT)), 1)

    def test_an_alarm_whose_email_step_never_ran_is_emailed_by_the_next_review(self):
        self.publish('forecast', T0 + timedelta(days=30))  # cancelled before its last step
        self.assertEmails(self.email(self.publish('forward', T0 + timedelta(days=30.1))))
        self.assertQuiet(self.publish('forecast', T0 + timedelta(days=31)))

    def close_together(self, outer: str, inner: str, first: int):
        """Both judge the same check, each at its own time, and `outer` rebases over `inner`: one email, whichever run's
        email step comes `first` (0: the outer run's)."""
        when = T0 + timedelta(days=30)
        runs = self.overlap({'workflow': outer, 'clock': when}, {'workflow': inner, 'clock': when + timedelta(minutes=9)})
        self.assertNotEqual(*(r['review_commit'] for r in runs))
        self.assertEmails(self.email(runs[first]))
        self.assertQuiet(runs[1 - first])
        self.assertEqual(len(self.on_main(lpe.SENT)), 1)

    def test_both_fire_it_and_the_forecast_run_lands_last_and_asks_first(self):
        self.close_together('forecast', 'forward', 0)

    def test_both_fire_it_and_the_forecast_run_lands_last_and_asks_last(self):
        self.close_together('forecast', 'forward', 1)

    def test_both_fire_it_and_the_forward_review_lands_last_and_asks_first(self):
        self.close_together('forward', 'forecast', 0)

    def test_both_fire_it_and_the_forward_review_lands_last_and_asks_last(self):
        self.close_together('forward', 'forecast', 1)

    def replaced(self, fires: str, late: str):
        """`late` read fewer results and lands last, so its quiet file replaces the fired check on main before the email
        step of `fires` reads it."""
        when = T0 + timedelta(days=30)
        quiet, fired = self.overlap({'workflow': late, 'clock': when, 'count': 99},
                                    {'workflow': fires, 'clock': when + timedelta(minutes=9)})
        self.assertEqual(lpe.alarms_on(self.on_main(lpe.STATE)), {})
        self.assertQuiet(quiet)
        self.assertEmails(self.email(fired))
        # The next review judges the check again and it fires again: the same alarm, already emailed.
        again = self.publish('forward', when + timedelta(days=1))
        self.assertTrue(lpe.alarms_on(self.on_main(lpe.STATE)))
        self.assertQuiet(again)

    def test_the_forward_review_replaces_the_forecast_run_s_fired_check(self):
        self.replaced('forecast', 'forward')

    def test_the_forecast_run_replaces_the_forward_review_s_fired_check(self):
        self.replaced('forward', 'forecast')

    def test_both_email_steps_at_the_same_moment(self):
        """The other run records the alarm after this one read main and before it pushes: this push is refused."""
        when = T0 + timedelta(days=30)
        ours, theirs = self.overlap({'workflow': 'forecast', 'clock': when}, {'workflow': 'forward', 'clock': when})
        real, answers = forecast_push._git, []

        def raced(work, *args, **kwargs):
            if args[0] == 'push' and not answers:
                answers.append(None)
                answers[0] = self.email(theirs)
            return real(work, *args, **kwargs)
        with mock.patch.object(forecast_push, '_git', raced):
            self.assertEqual(self.email(ours), (0, []))
        self.assertEmails(answers[0])
        self.assertEqual([e['run'] for e in self.on_main(lpe.SENT)], ['2-1'])

    def test_cleared_and_fires_again_is_a_new_email(self):
        when = T0 + timedelta(days=30)
        self.assertEmails(self.email(self.publish('forecast', when)))
        cleared = when + timedelta(days=2)
        self.assertQuiet(self.publish('forward', cleared, clear='master'))
        self.assertEqual(lpe.alarms_on(self.on_main(lpe.STATE)), {})
        new = {'generated': cleared + timedelta(hours=5)}
        self.assertQuiet(self.publish('forecast', cleared + timedelta(days=9), count=99, lost=45, **new))
        again = self.publish('forecast', cleared + timedelta(days=10), count=100, lost=45, **new)
        self.assertEmails(self.email(again), '45 of 100 picks lost')
        self.assertQuiet(self.publish('forward', cleared + timedelta(days=10.1), count=100, lost=45, **new))
        self.assertEqual([e['count_from_utc'] for e in self.on_main(lpe.SENT)], [lpa.START.isoformat(), cleared.isoformat()])


class Pushes(GitHub):
    def pushes(self, *answers):
        """The email step's own pushes meet a fault: 'landed' pushes and reports one, 'refused' does not push."""
        real, left, seen = forecast_push._git, list(answers), []

        def faulty(work, *args, **kwargs):
            if args[0] == 'push':
                fault = left.pop(0) if left else None
                seen.append(fault)
                if fault != 'refused':
                    done = real(work, *args, **kwargs)
                if fault:
                    return subprocess.CompletedProcess(args, 1, b'', b'connection reset')
                return done
            return real(work, *args, **kwargs)
        self.seen = seen
        return mock.patch.object(forecast_push, '_git', faulty)

    def test_a_refused_push_is_tried_again(self):
        run = self.publish('forecast', T0 + timedelta(days=30))
        with self.pushes('refused', 'refused'):
            self.assertEmails(self.email(run))
        self.assertEqual(self.seen, ['refused', 'refused', None])
        self.assertQuiet(self.publish('forward', T0 + timedelta(days=30.1)))

    def test_a_push_that_landed_although_git_reported_a_fault(self):
        run = self.publish('forecast', T0 + timedelta(days=30))
        with self.pushes('landed'):
            self.assertEmails(self.email(run))
        self.assertEqual(self.seen, ['landed'])  # its own entry is on main, so nothing is pushed again
        self.assertEqual(len(self.on_main(lpe.SENT)), 1)
        self.assertEqual(self.email(run, GITHUB_RUN_ATTEMPT='2'), (0, []))  # the run started again by hand
        self.assertQuiet(self.publish('forward', T0 + timedelta(days=30.1)))

    def test_main_out_of_reach_still_ends_the_run_red(self):
        run = self.publish('forecast', T0 + timedelta(days=30))
        with self.pushes(*['refused'] * 99), mock.patch.object(forecast_push, 'LIMIT_SECONDS', 1e-9):
            code, errors = self.email(run)
        self.assertEqual((code, len(errors)), (1, 1))
        self.assertIn(MESSAGE, errors[0])
        self.assertIn('a later review may email again', errors[0])
        self.assertIsNone(self.on_main(lpe.SENT))
        self.assertEmails(self.email(self.publish('forward', T0 + timedelta(days=30.1))))  # never lost

    def test_the_record_is_added_to_main_and_changes_nothing_else(self):
        run = self.publish('forecast', T0 + timedelta(days=30))
        self.email(run)
        git(self.base / 'forward', 'fetch', 'origin', 'main')
        self.assertEqual(git(self.base / 'forward', 'show', '--name-only', '--format=%an|%s', 'FETCH_HEAD').stdout.split('\n'),
                         [f'github-actions[bot]|{lpe.MESSAGE}', '', lpe.SENT, ''])
        self.assertEqual(git(self.base / 'forecast', 'status', '--porcelain').stdout, '')
        text = json.dumps(self.on_main(lpe.SENT))
        for secret in ('H1', 'A1', 'EPL', 'Handicap'):  # totals only: not even those
            self.assertNotIn(secret, text)


class TheStep(unittest.TestCase):
    def test_two_alarms_in_one_review_are_both_named(self):
        on = {'lost': 40, 'picks': 100, 'predicted_lost': 20.0, 'fires_at': 31}
        found = lpe.messages({('cagey', 'x', 500): on, ('master', 'x', 100): on})
        self.assertEqual([m.split(':')[1].strip() for m in found], ['Master', 'Cagey list'])

    def test_it_only_runs_on_github(self):
        """Run by hand it would mark an alarm as emailed without an email."""
        with mock.patch.dict(os.environ), mock.patch.object(lpe, 'claim') as claim, redirect_stderr(io.StringIO()):
            os.environ.pop('GITHUB_RUN_ID', None)
            with self.assertRaises(SystemExit):
                lpe.main([])
        claim.assert_not_called()

    def test_both_workflows_that_review_end_with_it(self):
        for file, job in (('forward-performance.yml', 'evaluate'), ('scheduled-forecasts.yml', 'collect')):
            with self.subTest(file):
                text = (REPO / '.github/workflows' / file).read_text(encoding='utf-8')
                steps = yaml.load(text, Loader=yaml.BaseLoader)['jobs'][job]['steps']
                at = next(i for i, s in enumerate(steps) if 'lost_pick_email.py' in s.get('run', ''))
                publish = next(i for i, s in enumerate(steps) if s.get('id') == 'publish')
                self.assertRegex(steps[publish]['run'], r'python publish_(performance|scheduled_forecasts)\.py')
                self.assertLess(publish, at)
                # Another alert's red step comes first and must not skip it; without a published review it has no work.
                self.assertEqual(steps[at]['if'], "${{ !cancelled() && steps.publish.outcome == 'success' }}")
                self.assertEqual(steps[at]['env'], {'REVIEW_COMMIT': '${{ steps.publish.outputs.review_commit }}'})
                self.assertEqual(steps[at]['run'], 'python lost_pick_email.py --review-commit "$REVIEW_COMMIT"')
                self.assertFalse([s for s in steps[at + 1:] if 'exit 1' in s.get('run', '')])
        reviewing = {p.name for p in (REPO / '.github/workflows').glob('*.yml')
                     for text in [p.read_text(encoding='utf-8')]
                     if 'run: python publish_performance.py' in text or 'run: python publish_scheduled_forecasts.py' in text}
        self.assertEqual(reviewing, {'forward-performance.yml', 'scheduled-forecasts.yml'})


if __name__ == '__main__':
    unittest.main()
