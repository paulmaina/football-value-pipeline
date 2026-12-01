"""The manual FotMob workflow: input validation, publishing, and the workflow's own guarantees."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

import fotmob_run_args
import league_registry
from fotmob_run_args import MAX_FIXTURES, MAX_LIMIT, build as _build, cool_down, coverage, main as args_main
from publish_fotmob_data import DATA, publish, git

REPO = Path(__file__).resolve().parents[1]
SAFE = ['--data-dir', 'data', '--delay', '1.0', '--jitter', '1.0', '--max-requests', '150',
        '--lookahead-file', '../football_output_v2/raw/all_leagues_predictions.csv', '--lookahead-hours', '24']
NO_INDEX = REPO/'tests'/'no-such-fotmob-index.json'


def build(env, index=NO_INDEX, now=None):
    return _build(env, index=index, now=now)


class RunArgsTests(unittest.TestCase):
    def test_collect_fixture_accepts_ids_and_urls_dedupes_and_adds_safe_defaults(self):
        argv = build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FORCE': 'true',
                      'FOTMOB_FIXTURES': '4506398, https://www.fotmob.com/matches/arsenal-vs-chelsea/2tcn8e#4506398 4506398'})
        self.assertEqual(argv, ['collect-fixture', '--fixture', '4506398',
                                'https://www.fotmob.com/matches/arsenal-vs-chelsea/2tcn8e#4506398',
                                '--force', *SAFE])
        argv = build({'FOTMOB_COMMAND': 'collect-fixture',
                      'FOTMOB_FIXTURES': 'https://www.fotmob.com/match/4193490 https://www.fotmob.com/en-GB/match/4216402'})
        self.assertEqual(argv[2:4], ['https://www.fotmob.com/match/4193490', 'https://www.fotmob.com/en-GB/match/4216402'])

    def test_rejects_anything_that_is_not_a_fotmob_match(self):
        for bad in ('4506398; rm -rf /', 'https://www.fotmob.com/api/matchDetails?matchId=1',
                    'https://example.com/matches/a/1', '$(whoami)', '12',
                    # a team pair, not a match: the server would serve the pair's latest or next meeting
                    'https://www.fotmob.com/matches/arsenal-vs-chelsea/2tcn8e'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'Not a FotMob match'):
                build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': bad})

    def test_caps_fixtures_and_numbers(self):
        self.assertEqual((MAX_FIXTURES, MAX_LIMIT), (100, 50))
        hundred = ' '.join(str(1000000 + i) for i in range(MAX_FIXTURES))
        self.assertEqual(len(build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': hundred})), 2 + 100 + len(SAFE))
        many = ' '.join(str(1000000 + i) for i in range(MAX_FIXTURES + 1))
        with self.assertRaisesRegex(ValueError, 'at most 100'):
            build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': many})
        with self.assertRaisesRegex(ValueError, 'between'):
            build({'FOTMOB_COMMAND': 'collect-sitemap', 'FOTMOB_LIMIT': '51', 'FOTMOB_SITEMAP_INDEX': '1'})
        with self.assertRaisesRegex(ValueError, 'whole number'):
            build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '5 --all'})
        with self.assertRaisesRegex(ValueError, 'at least one'):
            build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': '  '})
        with self.assertRaisesRegex(ValueError, 'Unknown command'):
            build({'FOTMOB_COMMAND': 'ingest-raw'})

    def test_other_commands(self):
        self.assertEqual(build({'FOTMOB_COMMAND': 'collect-sitemap', 'FOTMOB_LIMIT': '5', 'FOTMOB_SITEMAP_INDEX': '2',
                                'FOTMOB_FORCE': 'false'}),
                         ['collect-sitemap', '--limit', '5', '--sitemap-index', '2', *SAFE])
        self.assertEqual(build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '10', 'FOTMOB_FORCE': 'true'}),
                         ['update-fixtures', '--max-fixtures', '10', *SAFE])
        self.assertEqual(build({'FOTMOB_COMMAND': 'report'}), ['report', '--profile', 'current', *SAFE])
        self.assertEqual(build({'FOTMOB_COMMAND': 'report', 'FOTMOB_PROFILE': 'backfill'}),
                         ['report', '--profile', 'backfill', *SAFE])

    def test_collect_league_takes_one_registry_league_and_one_season(self):
        env = {'FOTMOB_COMMAND': 'collect-league', 'FOTMOB_LEAGUES': ' EPL ', 'FOTMOB_SEASONS': '2024/2025',
               'FOTMOB_LIMIT': '140', 'FOTMOB_FINISHED_ONLY': 'true', 'FOTMOB_FORCE': 'false'}
        self.assertEqual(build(env), ['collect-league', '--league', 'EPL', '--season', '2024/2025', '--limit', '140',
                                      '--profile', 'backfill', '--finished-only', *SAFE])
        self.assertEqual(build({**env, 'FOTMOB_FINISHED_ONLY': 'false', 'FOTMOB_FORCE': 'true',
                                'FOTMOB_PROFILE': 'current', 'FOTMOB_LIMIT': '1'}),
                         ['collect-league', '--league', 'EPL', '--season', '2024/2025', '--limit', '1',
                          '--profile', 'current', '--force', *SAFE])
        self.assertEqual(fotmob_run_args.MAX_LEAGUE_LIMIT, 140)
        for change, message in ((dict(FOTMOB_LEAGUES='MLS'), 'League must be one of'),
                                (dict(FOTMOB_LEAGUES='all'), 'League must be one of'),
                                (dict(FOTMOB_LEAGUES='EPL,UCL'), 'exactly one league'),
                                (dict(FOTMOB_LEAGUES=''), 'League must be one of'),
                                (dict(FOTMOB_SEASONS='2024/2025,2025/2026'), 'exactly one league and one season'),
                                (dict(FOTMOB_SEASONS='2024-2025'), 'Season must look like'),
                                (dict(FOTMOB_SEASONS='2024/2026'), 'Season must look like'),
                                (dict(FOTMOB_SEASONS='2014/2015'), 'Season must look like'),
                                (dict(FOTMOB_SEASONS='2099/2100'), 'Season must look like'),
                                (dict(FOTMOB_SEASONS='$(id)'), 'Season must look like'),
                                (dict(FOTMOB_LIMIT='141'), 'between 1 and 140'),
                                (dict(FOTMOB_PROFILE='lenient'), 'Coverage profile')):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                build({**env, **change})

    def test_probe_leagues_seasons_per_season_and_budget(self):
        env = {'FOTMOB_COMMAND': 'probe', 'FOTMOB_LEAGUES': 'EPL, LaLiga,EPL', 'FOTMOB_LIMIT': '5',
               'FOTMOB_SEASONS': '2023/2024,2024/2025,2025/2026,2026/2027', 'FOTMOB_FORCE': 'true',
               'FOTMOB_FINISHED_ONLY': 'true'}
        self.assertEqual(build(env), ['probe', '--leagues', 'EPL,LaLiga', '--seasons',
                                      '2023/2024,2024/2025,2025/2026,2026/2027', '--per-season', '5', *SAFE])
        self.assertEqual(fotmob_run_args.probe_requests(2, 4, 5), 57)
        # Every league at once is over the 150-request budget, so the probe is split by league.
        with self.assertRaisesRegex(ValueError, 'split it by league'):
            build({**env, 'FOTMOB_LEAGUES': 'all'})
        argv = build({**env, 'FOTMOB_LEAGUES': 'all', 'FOTMOB_SEASONS': '2024/2025', 'FOTMOB_LIMIT': '5'})
        self.assertEqual(argv[2], ','.join(league_registry.fotmob_leagues()))
        for change, message in ((dict(FOTMOB_LIMIT='6'), 'between 1 and 5'), (dict(FOTMOB_LIMIT='0'), 'between 1 and 5'),
                                (dict(FOTMOB_LEAGUES='EPL;rm'), 'League must be one of'),
                                (dict(FOTMOB_SEASONS='2016/2017 2017/2018 2018/2019 2019/2020 2020/2021 2021/2022 '
                                                    '2022/2023'), 'at most 6')):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                build({**env, **change})

    def test_league_keys_are_the_registry_leagues_with_a_fotmob_page(self):
        self.assertEqual(fotmob_run_args.league_keys('all', allow_all=True), list(league_registry.fotmob_leagues()))
        self.assertEqual(len(league_registry.fotmob_leagues()), 10)

    def test_coverage_profile_defaults_by_command_and_probe_never_fails_on_coverage(self):
        expected = {'collect-fixture': ('current', True), 'collect-sitemap': ('current', True),
                    'update-fixtures': ('current', True), 'report': ('current', True),
                    'collect-league': ('backfill', True), 'probe': ('backfill', False)}
        self.assertEqual(set(expected), set(fotmob_run_args.COMMANDS))
        for command, (profile, check) in expected.items():
            for chosen in ('', 'auto'):
                with self.subTest(command=command, chosen=chosen):
                    self.assertEqual(coverage({'FOTMOB_COMMAND': command, 'FOTMOB_PROFILE': chosen}),
                                     {'profile': profile, 'check': check})
        self.assertEqual(coverage({'FOTMOB_COMMAND': 'collect-league', 'FOTMOB_PROFILE': 'current'})['profile'], 'current')
        self.assertEqual(fotmob_run_args.profiles(), ['current', 'backfill'])
        with self.assertRaisesRegex(ValueError, 'Coverage profile'):
            coverage({'FOTMOB_COMMAND': 'report', 'FOTMOB_PROFILE': 'backfill; id'})
        with patch('builtins.print') as printed:
            self.assertEqual(args_main(['--coverage'], env={'FOTMOB_COMMAND': 'probe'}), 0)
        self.assertEqual(json.loads(printed.call_args.args[0]), {'profile': 'backfill', 'check': False})

    def test_the_look_ahead_file_is_the_forecasts_all_league_predictions(self):
        path = (REPO/'fotmob_collector'/fotmob_run_args.LOOKAHEAD_FILE).resolve()
        self.assertEqual(path, REPO/'football_output_v2'/'raw'/'all_leagues_predictions.csv')
        header = path.read_text(encoding='utf-8').splitlines()[0].split(',')
        self.assertTrue({'kickoff_utc', 'home_team', 'away_team'} <= set(header))
        import shortlist_window
        self.assertEqual(float(fotmob_run_args.LOOKAHEAD_HOURS), shortlist_window.DEFAULT_HOURS)

    def test_cool_down_after_the_last_published_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            index = Path(tmp)/'index.json'
            now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
            index.write_text(json.dumps({'updated_at_utc': '2026-12-01T11:55:00Z'}))
            with self.assertRaisesRegex(ValueError, 'try again in 6 minute'):
                build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '5'}, index=index, now=now)
            self.assertEqual(build({'FOTMOB_COMMAND': 'report'}, index=index, now=now)[0], 'report')
            cool_down(index, now + timedelta(minutes=6))
            index.write_text('not json')
            cool_down(index, now)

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

    def test_raw_payloads_are_git_ignored_unless_include_raw_is_given(self):
        ignore = (REPO/DATA.parent/'.gitignore').read_text(encoding='utf-8')
        self.assertIn('data/raw/', ignore.splitlines())
        (self.repo/DATA.parent).mkdir(parents=True)
        (self.repo/DATA.parent/'.gitignore').write_text(ignore)
        git(self.repo, 'add', '.'); git(self.repo, 'commit', '-m', 'collector gitignore'); git(self.repo, 'push', 'origin', 'main')
        self.collect()
        self.assertTrue(publish(self.repo))
        self.assertTrue(self.pulled('normalized/fotmob/6580843.json').exists())
        self.assertFalse((self.peer/DATA/'raw').exists())
        shutil.rmtree(self.data)  # the next run starts from a fresh checkout of the latest main
        git(self.repo, 'pull', '--ff-only', 'origin', 'main')
        self.collect('6580850')
        self.assertTrue(publish(self.repo, include_raw=True))
        self.assertTrue(self.pulled('raw/fotmob/6580850.json').exists())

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

    def test_publishes_the_compact_export_and_aliases_and_mirrors_moved_records(self):
        """FotMob step 4: a record compressed into its league-season folder, or a pruned compact file, leaves
        nothing behind on main; the compact export, prematch captures and alias file are published."""
        features = self.repo/'.football_cache/fotmob'
        aliases = self.repo/'fotmob_collector/fotmob_team_aliases.json'
        self.collect()
        (features/'EPL').mkdir(parents=True); (features/'prematch').mkdir()
        (features/'EPL/2019-2020.jsonl').write_text('{}\n'); (features/'EPL/2024-2025.jsonl').write_text('{"a":1}\n')
        (features/'prematch/2026-12.jsonl').write_text('{"match_id":"1"}\n')
        aliases.write_text('{"leagues": {}}\n')
        self.assertTrue(publish(self.repo))
        self.assertTrue(self.pulled('normalized/fotmob/6580843.json').exists())
        for path in ('.football_cache/fotmob/EPL/2019-2020.jsonl', '.football_cache/fotmob/prematch/2026-12.jsonl',
                     'fotmob_collector/fotmob_team_aliases.json'):
            self.assertTrue((self.peer/path).exists(), path)
        # The next run starts from a fresh checkout of main, compresses the record and prunes a compact file.
        shutil.rmtree(self.data); shutil.rmtree(features); aliases.unlink()
        git(self.repo, 'pull', '--ff-only', 'origin', 'main')
        (self.data/'normalized/fotmob/6580843.json').unlink()
        moved = self.data/'normalized/fotmob/EPL/2024-2025/6580843.json.gz'
        moved.parent.mkdir(parents=True); moved.write_bytes(b'\x1f\x8b compressed')
        (features/'EPL/2019-2020.jsonl').unlink()
        self.assertTrue(publish(self.repo))
        self.assertFalse(self.pulled('normalized/fotmob/6580843.json').exists())
        self.assertTrue((self.peer/DATA/'normalized/fotmob/EPL/2024-2025/6580843.json.gz').exists())
        self.assertFalse((self.peer/'.football_cache/fotmob/EPL/2019-2020.jsonl').exists())
        self.assertTrue((self.peer/'.football_cache/fotmob/prematch/2026-12.jsonl').exists())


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
        self.assertEqual((job['env']['RESEARCH_MIN_DELAY_SECONDS'], job['env']['RESEARCH_REQUEST_JITTER_SECONDS']),
                         ('1.0', '1.0'))
        self.assertEqual(job['if'], "github.ref == 'refs/heads/main'")
        self.assertEqual(self.flow['concurrency']['cancel-in-progress'], 'false')
        self.assertEqual(self.flow['permissions']['contents'], 'write')

    def test_league_and_probe_inputs_reach_the_validator_and_the_coverage_profile_reaches_the_report(self):
        inputs = self.flow['on']['workflow_dispatch']['inputs']
        self.assertLessEqual(len(inputs), 10)  # workflow_dispatch's input limit
        self.assertEqual(inputs['command']['options'],
                         ['collect-fixture', 'collect-sitemap', 'update-fixtures', 'collect-league', 'probe', 'report'])
        self.assertEqual(inputs['coverage_profile']['options'], ['auto', 'current', 'backfill'])
        self.assertEqual(inputs['seasons']['default'], '2023/2024,2024/2025,2025/2026,2026/2027')
        env = self.flow['jobs']['collect']['env']
        for name, source in (('FOTMOB_LEAGUES', 'leagues'), ('FOTMOB_SEASONS', 'seasons'),
                             ('FOTMOB_FINISHED_ONLY', 'finished_only'), ('FOTMOB_PROFILE', 'coverage_profile')):
            self.assertEqual(env[name], '${{ inputs.%s }}' % source)
        steps = {step.get('name'): step for step in self.flow['jobs']['collect']['steps']}
        self.assertIn('--coverage', steps['Validate inputs']['run'])
        report = steps['Refresh the coverage report and check its requirements']
        self.assertEqual(report['env'], {'COVERAGE_PROFILE': '${{ steps.args.outputs.profile }}',
                                         'COVERAGE_CHECK': '${{ steps.args.outputs.check }}'})
        self.assertIn('--profile "$COVERAGE_PROFILE"', report['run'])
        probe = steps['Summarize the probe']
        self.assertIn('probe_report.md', probe['run'])
        self.assertIn("env.FOTMOB_COMMAND == 'probe'", probe['if'])


    def test_unmet_coverage_requirements_fail_the_run_after_publishing(self):
        steps = {step.get('name'): step for step in self.flow['jobs']['collect']['steps']}
        names = list(steps)
        report = steps['Refresh the coverage report and check its requirements']
        self.assertIn('--check', report['run'])
        self.assertIn('all_leagues_predictions.csv', report['run'])
        failing = steps['Fail the run if the coverage requirements are not met']
        self.assertEqual(failing['if'], "steps.coverage.outputs.result == '3'")
        self.assertLess(names.index('Publish collected data to main'), names.index(failing['name']))


    def test_aliases_and_the_compact_export_are_written_after_collecting_and_before_publishing(self):
        steps = {step.get('name'): step for step in self.flow['jobs']['collect']['steps']}
        names = list(steps)
        step = steps['Seed team aliases and write the compact export (no request)']
        self.assertEqual(step['working-directory'], 'fotmob_collector')
        self.assertEqual(step['if'], steps['Publish collected data to main']['if'])
        self.assertIn('seed-team-aliases --data-dir data', step['run'])
        self.assertIn('export-features --data-dir data', step['run'])
        self.assertLess(names.index('Run the FotMob collector'), names.index(step['name']))
        self.assertLess(names.index(step['name']), names.index('Publish collected data to main'))


class CheckoutDepthTests(unittest.TestCase):
    """Full history only where a step reads it (FotMob step 4: repository growth must not slow every run)."""
    FULL_HISTORY = {
        'forward-performance.yml': 'workflow_checks.py capture diffs before..after',
        'historical-benchmark.yml': 'git show <pinned sha>',
        'repo-hygiene.yml': 'git log --since',
        'fetch-understat-history.yml': 'push --force-with-lease needs remote-tracking branches',
    }

    def test_every_checkout_is_shallow_unless_a_step_needs_history(self):
        seen = set()
        for path in sorted((REPO/'.github/workflows').glob('*.yml')):
            flow = yaml.load(path.read_text(encoding='utf-8'), Loader=yaml.BaseLoader)
            for job in flow.get('jobs', {}).values():
                for step in job.get('steps', []):
                    if not str(step.get('uses', '')).startswith('actions/checkout@'):
                        continue
                    depth = (step.get('with') or {}).get('fetch-depth', '1')
                    expected = '0' if path.name in self.FULL_HISTORY else '1'
                    self.assertEqual(depth, expected, path.name)
                    seen.add(path.name)
        self.assertLessEqual(set(self.FULL_HISTORY), seen)


class CommittedStoreTests(unittest.TestCase):
    """The committed FotMob store (FotMob step 4): compressed records, and an export the store regenerates."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(REPO/'fotmob_collector'))
        from football_research import features, storage, team_aliases
        cls.features, cls.storage, cls.aliases = features, storage, team_aliases

    def tracked(self, *paths):
        return subprocess.run(['git', '-C', str(REPO), 'ls-files', '--', *paths], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, check=True).stdout.split()

    def test_records_are_compressed_one_file_per_match_in_league_season_folders(self):
        files = self.tracked('fotmob_collector/data/normalized')
        self.assertTrue(files)
        pattern = r'^fotmob_collector/data/normalized/fotmob/[A-Za-z0-9]+/\d{4}-\d{4}/\d+\.json\.gz$'
        for name in files:
            self.assertRegex(name, pattern)
        ids = [Path(n).name for n in files]
        self.assertEqual(len(ids), len(set(ids)))

    def test_the_committed_export_regenerates_byte_for_byte_from_the_store(self):
        root = REPO/'fotmob_collector/data/normalized/fotmob'
        records = [self.storage.read_json_file(p) for p in sorted(root.rglob('*.json.gz'))]
        committed = REPO/'.football_cache/fotmob'
        with tempfile.TemporaryDirectory() as tmp:
            summary = self.features.export_features(records, Path(tmp), self.aliases.load_aliases())
            self.assertEqual(summary['lines'], len(records))
            names = sorted(p.relative_to(tmp).as_posix() for p in Path(tmp).rglob('*.jsonl'))
            self.assertEqual(names, sorted(p.relative_to(committed).as_posix() for p in committed.glob('*/*.jsonl')
                                           if p.parent.name != 'prematch'))
            for name in names:
                self.assertEqual((Path(tmp)/name).read_bytes(), (committed/name).read_bytes(), name)

    def test_the_collector_uses_the_pipelines_own_canonical_team_key(self):
        import football_value_pipeline_v2_standalone as pipeline
        names = set()
        for teams in self.aliases.read_alias_file()['leagues'].values():
            for entry in teams.values():
                names |= {entry['fotmob_name'], entry['pipeline_name']}
        names |= {'Bodø/Glimt', 'Manchester United', 'Borussia Mönchengladbach', 'Paris Saint-Germain', 'Başakşehir'}
        self.assertGreater(len(names), 50)
        for name in sorted(names):
            self.assertEqual(self.aliases.canonical_team_key(name), pipeline.canonical_team_key(name), name)


class RenameTests(unittest.TestCase):
    def test_no_file_refers_to_the_old_collector_folder(self):
        """The collector folder was renamed to fotmob_collector on 1 Dec 2026 (the old name had a space and a typo)."""
        old = 'fobmob' + ' collector'
        self.assertEqual(DATA, Path('fotmob_collector/data'))
        self.assertEqual(fotmob_run_args.INDEX, REPO/'fotmob_collector'/'data'/'index.json')
        self.assertFalse((REPO/old).exists())
        found = subprocess.run(['git', '-C', str(REPO), 'grep', '-l', '-I', '-i', '--fixed-strings', old],
                               capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertEqual(found.returncode, 1, f'still refer to {old!r}: {found.stdout}{found.stderr}')
        tracked = subprocess.run(['git', '-C', str(REPO), 'ls-files', '--', old], capture_output=True, text=True,
                                 stdin=subprocess.DEVNULL, check=True).stdout
        self.assertEqual(tracked, '')


class CollectorSuiteTests(unittest.TestCase):
    def test_the_collectors_own_tests_pass(self):
        """Runs `fotmob_collector/tests` (its own `tests` package) in a child process so CI covers it."""
        collector = REPO/'fotmob_collector'
        env = {k: v for k, v in os.environ.items() if not k.startswith('RESEARCH_') and not k.startswith('FOTMOB_')}
        result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'],
                                cwd=collector, env=env, capture_output=True, text=True, timeout=300)
        self.assertEqual(result.returncode, 0, result.stderr[-4000:])


if __name__ == '__main__':
    unittest.main()
