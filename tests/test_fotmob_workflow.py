"""The manual FotMob workflow: input validation, publishing, and the workflow's own guarantees."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml

from fotmob_run_args import MAX_FIXTURES, build, main as args_main
from publish_fotmob_data import DATA, publish, git

REPO = Path(__file__).resolve().parents[1]


class RunArgsTests(unittest.TestCase):
    def test_collect_fixture_accepts_ids_and_urls_dedupes_and_adds_safe_defaults(self):
        argv = build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FORCE': 'true',
                      'FOTMOB_FIXTURES': '4506398, https://www.fotmob.com/matches/arsenal-vs-chelsea/2tcn8e#4506398 4506398'})
        self.assertEqual(argv, ['collect-fixture', '--fixture', '4506398',
                                'https://www.fotmob.com/matches/arsenal-vs-chelsea/2tcn8e#4506398',
                                '--force', '--data-dir', 'data', '--delay', '2.0'])

    def test_rejects_anything_that_is_not_a_fotmob_match(self):
        for bad in ('4506398; rm -rf /', 'https://www.fotmob.com/api/matchDetails?matchId=1',
                    'https://example.com/matches/a/1', '$(whoami)', '12'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'Not a FotMob match'):
                build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': bad})

    def test_caps_fixtures_and_numbers(self):
        many = ' '.join(str(1000000 + i) for i in range(MAX_FIXTURES + 1))
        with self.assertRaisesRegex(ValueError, 'at most'):
            build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': many})
        with self.assertRaisesRegex(ValueError, 'between'):
            build({'FOTMOB_COMMAND': 'collect-sitemap', 'FOTMOB_LIMIT': '500', 'FOTMOB_SITEMAP_INDEX': '1'})
        with self.assertRaisesRegex(ValueError, 'whole number'):
            build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '5 --all'})
        with self.assertRaisesRegex(ValueError, 'at least one'):
            build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': '  '})
        with self.assertRaisesRegex(ValueError, 'Unknown command'):
            build({'FOTMOB_COMMAND': 'ingest-raw'})

    def test_other_commands(self):
        self.assertEqual(build({'FOTMOB_COMMAND': 'collect-sitemap', 'FOTMOB_LIMIT': '5', 'FOTMOB_SITEMAP_INDEX': '2',
                                'FOTMOB_FORCE': 'false'}),
                         ['collect-sitemap', '--limit', '5', '--sitemap-index', '2', '--data-dir', 'data', '--delay', '2.0'])
        self.assertEqual(build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '10', 'FOTMOB_FORCE': 'true'}),
                         ['update-fixtures', '--max-fixtures', '10', '--data-dir', 'data', '--delay', '2.0'])
        self.assertEqual(build({'FOTMOB_COMMAND': 'report'}), ['report', '--data-dir', 'data', '--delay', '2.0'])

    def test_main_prints_json_or_fails_with_code_2(self):
        with patch('builtins.print') as printed:
            self.assertEqual(args_main(env={'FOTMOB_COMMAND': 'report'}), 0)
        self.assertEqual(json.loads(printed.call_args.args[0])[0], 'report')
        with patch('builtins.print'):
            self.assertEqual(args_main(env={'FOTMOB_COMMAND': 'nope'}), 2)


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name)
        self.remote = self.root/'remote.git'; self.repo = self.root/'repo'; self.peer = self.root/'peer'
        git(self.root, 'init', '--bare', str(self.remote))
        git(self.root, 'init', '-b', 'main', str(self.repo))
        for where in (self.repo,):
            git(where, 'config', 'user.name', 'test'); git(where, 'config', 'user.email', 'test@example.test')
        (self.repo/'baseline.txt').write_text('primary data')
        git(self.repo, 'add', '.'); git(self.repo, 'commit', '-m', 'initial')
        git(self.repo, 'remote', 'add', 'origin', str(self.remote)); git(self.repo, 'push', '-u', 'origin', 'main')
        git(self.root, 'clone', '--branch', 'main', str(self.remote), str(self.peer))
        git(self.peer, 'config', 'user.name', 'test'); git(self.peer, 'config', 'user.email', 'test@example.test')
        self.data = self.repo/DATA

    def tearDown(self):
        self.temp.cleanup()

    def collect(self, fixture='6580843'):
        for folder in ('raw/fotmob', 'normalized/fotmob', 'reports'):
            (self.data/folder).mkdir(parents=True, exist_ok=True)
        (self.data/f'raw/fotmob/{fixture}.json').write_text('{"raw": true}')
        (self.data/f'normalized/fotmob/{fixture}.json').write_text(json.dumps({'fixture_id': fixture}))
        (self.data/'reports/coverage_report.md').write_text('# report')
        index = json.loads((self.data/'index.json').read_text()) if (self.data/'index.json').exists() else {}
        index[fixture] = {'status': 'complete'}
        (self.data/'index.json').write_text(json.dumps(index))

    def pulled(self, path):
        git(self.peer, 'pull', '--ff-only')
        return (self.peer/DATA/path)

    def test_publishes_normalised_data_without_raw_by_default_then_nothing_new(self):
        self.collect()
        self.assertTrue(publish(self.repo))
        self.assertTrue(self.pulled('normalized/fotmob/6580843.json').exists())
        self.assertTrue((self.peer/DATA/'index.json').exists())
        self.assertFalse((self.peer/DATA/'raw').exists())
        message = git(self.peer, 'log', '-1', '--format=%s').stdout
        self.assertIn('[skip ci]', message)

    def test_nothing_new_makes_no_commit(self):
        self.collect()
        git(self.repo, 'add', '.'); git(self.repo, 'commit', '-m', 'data already on main'); git(self.repo, 'push', 'origin', 'main')
        head = git(self.repo, 'rev-parse', 'HEAD').stdout
        self.assertFalse(publish(self.repo))
        git(self.repo, 'fetch', 'origin', 'main')
        self.assertEqual(git(self.repo, 'rev-parse', 'FETCH_HEAD').stdout, head)

    def test_include_raw_commits_raw_payloads(self):
        self.collect()
        publish(self.repo, include_raw=True)
        self.assertTrue(self.pulled('raw/fotmob/6580843.json').exists())

    def test_retries_an_unrelated_push_race_and_keeps_the_other_commit(self):
        self.collect(); raced = []
        def racing(where, *args, **kwargs):
            if args[0] == 'push' and not raced:
                raced.append(True)
                (self.peer/'baseline.txt').write_text('corrected primary data')
                git(self.peer, 'add', '.'); git(self.peer, 'commit', '-m', 'concurrent correction')
                git(self.peer, 'push', 'origin', 'main')
            return git(where, *args, **kwargs)
        with patch('publish_fotmob_data.git', side_effect=racing):
            self.assertTrue(publish(self.repo))
        self.assertTrue(self.pulled('normalized/fotmob/6580843.json').exists())
        self.assertEqual((self.peer/'baseline.txt').read_text(), 'corrected primary data')

    def test_refuses_to_overwrite_another_fotmob_run(self):
        self.collect()
        (self.peer/DATA).mkdir(parents=True)
        (self.peer/DATA/'index.json').write_text('{"other": {}}')
        git(self.peer, 'add', '.'); git(self.peer, 'commit', '-m', 'another FotMob run'); git(self.peer, 'push', 'origin', 'main')
        with self.assertRaisesRegex(RuntimeError, 'Another FotMob run'):
            publish(self.repo)

    def test_needs_an_index(self):
        with self.assertRaisesRegex(RuntimeError, 'No collector index'):
            publish(self.repo)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.text = (REPO/'.github/workflows/collect-fotmob.yml').read_text(encoding='utf-8')
        self.flow = yaml.load(self.text, Loader=yaml.BaseLoader)

    def test_manual_only_and_independent_of_the_forecast_schedule(self):
        self.assertEqual(set(self.flow['on']), {'workflow_dispatch'})
        forecasts = (REPO/'.github/workflows/scheduled-forecasts.yml').read_text(encoding='utf-8')
        self.assertIn('schedule:', forecasts)
        self.assertNotIn('fotmob', forecasts.lower())

    def test_inputs_reach_the_shell_only_through_the_environment_and_safeguards_stay_on(self):
        job = self.flow['jobs']['collect']
        for step in job['steps']:
            self.assertNotIn('${{ inputs.', step.get('run', ''), step.get('name'))
        self.assertEqual(job['env']['RESEARCH_RESPECT_ROBOTS'], '1')
        self.assertEqual(job['env']['RESEARCH_ALLOW_UNOFFICIAL_API'], '0')
        self.assertEqual(job['if'], "github.ref == 'refs/heads/main'")
        self.assertEqual(self.flow['concurrency']['cancel-in-progress'], 'false')
        self.assertEqual(self.flow['permissions']['contents'], 'write')


if __name__ == '__main__':
    unittest.main()
