"""The FotMob workflows: input validation, publishing, the weekly top-up and the forecast run's look-ahead refresh.

FotMob automated (Paul, 3 Dec 2026): collect-fotmob.yml runs the weekly top-up on a schedule and the kept commands by
hand; scheduled-forecasts.yml refreshes the 48-hour look-ahead in its own fail-soft job. Budgets, time limits and live
progress in the log (Paul, 8 Dec 2026): 300 requests and 30 minutes of collecting for the refresh, a 35-minute
forecast wait, a top-up default budget of 300 (hard cap 600).
"""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from unittest.mock import patch

import yaml

import fotmob_refresh
import fotmob_run_args
import league_registry
from fotmob_run_args import MAX_FIXTURES, MAX_LIMIT, build as _build, cool_down, coverage, main as args_main
import publish_fotmob_data
from slow import slow
from publish_fotmob_data import DATA, publish, git

REPO = Path(__file__).resolve().parents[1]
SAFE = ['--data-dir', 'data', '--delay', '1.0', '--jitter', '1.0', '--max-requests', '150',
        '--lookahead-file', '../football_output_v2/raw/all_leagues_predictions.csv', '--lookahead-hours', '48']
# The top-up sets its own budget from fotmob_automation_config.json: no --max-requests.
SAFE_TOP_UP = [arg for arg in SAFE if arg not in ('--max-requests', '150')]
NO_INDEX = REPO/'tests'/'no-such-fotmob-index.json'


def build(env, index=NO_INDEX, now=None, sleep=None):
    return _build(env, index=index, now=now, **({} if sleep is None else {'sleep': sleep}))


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
            build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '51'})
        with self.assertRaisesRegex(ValueError, 'whole number'):
            build({'FOTMOB_COMMAND': 'update-fixtures', 'FOTMOB_LIMIT': '5 --all'})
        with self.assertRaisesRegex(ValueError, 'at least one'):
            build({'FOTMOB_COMMAND': 'collect-fixture', 'FOTMOB_FIXTURES': '  '})
        with self.assertRaisesRegex(ValueError, 'Unknown command'):
            build({'FOTMOB_COMMAND': 'ingest-raw'})

    def test_other_commands(self):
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

    def test_top_up_takes_every_competition_or_some_and_sets_its_own_budget(self):
        self.assertEqual(build({'FOTMOB_COMMAND': 'top-up'}), ['top-up', *SAFE_TOP_UP])  # the schedule: no inputs
        self.assertEqual(build({'FOTMOB_COMMAND': 'top-up', 'FOTMOB_LEAGUES': 'all', 'FOTMOB_FORCE': 'true'}),
                         ['top-up', *SAFE_TOP_UP])  # all is every competition; --force does not apply
        self.assertEqual(build({'FOTMOB_COMMAND': 'top-up', 'FOTMOB_LEAGUES': 'UCL, EPL,UCL'}),
                         ['top-up', '--leagues', 'UCL,EPL', *SAFE_TOP_UP])
        self.assertNotIn('--max-requests', build({'FOTMOB_COMMAND': 'top-up'}))
        with self.assertRaisesRegex(ValueError, 'League must be one of'):
            build({'FOTMOB_COMMAND': 'top-up', 'FOTMOB_LEAGUES': 'MLS'})

    def test_the_scheduled_top_up_waits_out_the_cool_down_a_manual_run_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            index = Path(tmp)/'index.json'
            now = datetime(2026, 12, 8, 2, 15, tzinfo=timezone.utc)
            index.write_text(json.dumps({'updated_at_utc': '2026-12-08T02:10:00Z'}))
            slept = []
            with patch('sys.stderr'):
                argv = build({'FOTMOB_COMMAND': 'top-up', 'FOTMOB_WAIT_COOL_DOWN': 'true'}, index=index, now=now,
                             sleep=slept.append)
            self.assertEqual(argv[0], 'top-up')
            self.assertEqual(slept, [301.0])  # 5 minutes left, plus a second
            with self.assertRaisesRegex(ValueError, 'try again in 6 minute'):
                build({'FOTMOB_COMMAND': 'top-up', 'FOTMOB_WAIT_COOL_DOWN': 'false'}, index=index, now=now,
                      sleep=slept.append)
            self.assertEqual(len(slept), 1)

    def test_league_keys_are_the_registry_leagues_with_a_fotmob_page(self):
        self.assertEqual(fotmob_run_args.league_keys('all', allow_all=True), list(league_registry.fotmob_leagues()))
        self.assertEqual(len(league_registry.fotmob_leagues()), 11)

    def test_coverage_profile_defaults_by_command(self):
        expected = {'collect-fixture': ('current', True), 'top-up': ('backfill', True),
                    'update-fixtures': ('current', True), 'report': ('current', True),
                    'collect-league': ('backfill', True), 'collect-upcoming': ('current', True)}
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
            self.assertEqual(args_main(['--coverage'], env={'FOTMOB_COMMAND': 'top-up'}), 0)
        self.assertEqual(json.loads(printed.call_args.args[0]), {'profile': 'backfill', 'check': True})

    def test_the_look_ahead_file_is_the_forecasts_all_league_predictions(self):
        path = (REPO/'fotmob_collector'/fotmob_run_args.LOOKAHEAD_FILE).resolve()
        self.assertEqual(path, REPO/'football_output_v2'/'raw'/'all_leagues_predictions.csv')
        header = path.read_text(encoding='utf-8').splitlines()[0].split(',')
        self.assertTrue({'kickoff_utc', 'home_team', 'away_team'} <= set(header))
        # 48 hours (FotMob automated, 3 Dec 2026): the forecast run's refresh window, not the shortlist's 24.
        config = json.loads((REPO/'fotmob_automation_config.json').read_text(encoding='utf-8'))
        self.assertEqual(float(fotmob_run_args.LOOKAHEAD_HOURS), float(config['lookahead_refresh']['hours']))
        self.assertEqual(float(fotmob_run_args.LOOKAHEAD_HOURS), 48.0)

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

    def test_collect_upcoming_takes_1_to_48_hours_within_the_normal_budget(self):
        self.assertEqual(build({'FOTMOB_COMMAND': 'collect-upcoming', 'FOTMOB_LIMIT': '24'}),
                         ['collect-upcoming', '--hours', '24', *SAFE])
        self.assertEqual(build({'FOTMOB_COMMAND': 'collect-upcoming', 'FOTMOB_LIMIT': '48', 'FOTMOB_FORCE': 'true'}),
                         ['collect-upcoming', '--hours', '48', *SAFE])
        for bad, message in (('0', 'between 1 and 48'), ('49', 'between 1 and 48'), ('12.5', 'whole number'),
                             ('24; id', 'whole number')):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, message):
                build({'FOTMOB_COMMAND': 'collect-upcoming', 'FOTMOB_LIMIT': bad})

    def test_retired_commands_are_refused_and_say_why(self):
        self.assertEqual(fotmob_run_args.RETIRED, ('probe', 'collect-sitemap', 'collect-date', 'migrate-store', 'backfill'))
        for command in fotmob_run_args.RETIRED:
            with self.subTest(command=command):
                self.assertNotIn(command, fotmob_run_args.COMMANDS)
                with self.assertRaisesRegex(ValueError, 'retired on 3 Dec 2026'):
                    build({'FOTMOB_COMMAND': command, 'FOTMOB_SEASONS': '2024/2025'})
                with self.assertRaisesRegex(ValueError, 'retired on 3 Dec 2026'):
                    coverage({'FOTMOB_COMMAND': command})
        # The collector's own command line has no such subcommand any more.
        for command in fotmob_run_args.RETIRED:
            result = subprocess.run([sys.executable, '-m', 'football_research.fotmob_research', command, '--help'],
                                    cwd=REPO/'fotmob_collector', capture_output=True, text=True,
                                    stdin=subprocess.DEVNULL)
            self.assertEqual(result.returncode, 2, command)
            self.assertIn('invalid choice', result.stderr)
        for gone in ('backfill.py', 'probe.py'):
            self.assertFalse((REPO/'fotmob_collector'/'football_research'/gone).exists(), gone)
        for gone in ('probe_report.md', 'probe_report.json', 'backfill_progress.md', 'backfill_progress.json'):
            self.assertFalse((REPO/DATA/'reports'/gone).exists(), gone)
        self.assertFalse((REPO/DATA/'backfill.lock').exists())

    def test_main_prints_json_or_fails_with_code_2(self):
        with patch('builtins.print') as printed:
            self.assertEqual(args_main(env={'FOTMOB_COMMAND': 'report'}), 0)
        self.assertEqual(json.loads(printed.call_args.args[0])[0], 'report')
        with patch('builtins.print'):
            self.assertEqual(args_main(env={'FOTMOB_COMMAND': 'nope'}), 2)


class GitRemoteCase(unittest.TestCase):
    """A bare remote, this run's checkout (repo) and someone else's clone of main (peer)."""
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


class PublishTests(GitRemoteCase):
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

    def test_gzip_raw_pages_and_half_written_files_are_git_ignored_in_the_repository(self):
        for path in ('fotmob_collector/data/raw/fotmob/4506398.json.gz', 'fotmob_collector/data/raw/fotmob/1.json',
                     'fotmob_collector/data/index.json.tmp', 'fotmob_collector/data/checkpoints/x.json.tmp'):
            result = subprocess.run(['git', '-C', str(REPO), 'check-ignore', '-q', '--no-index', path],
                                    capture_output=True, stdin=subprocess.DEVNULL)
            self.assertEqual(result.returncode, 0, path)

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

    def test_half_written_files_are_never_published(self):
        self.collect()
        (self.data/'checkpoints').mkdir(parents=True, exist_ok=True)
        (self.data/'checkpoints/league_EPL_2024-2025.json').write_text('{}')
        (self.data/'checkpoints/league_EPL_2024-2025.json.tmp').write_text('{"half')
        self.assertTrue(publish(self.repo))
        self.assertTrue(self.pulled('checkpoints/league_EPL_2024-2025.json').exists())
        self.assertFalse((self.peer/DATA/'checkpoints/league_EPL_2024-2025.json.tmp').exists())

    def test_the_commit_message_names_the_run_kind(self):
        self.collect()
        self.assertTrue(publish(self.repo, run_kind='refresh'))
        message = git(self.remote, 'log', '-1', '--format=%s', 'main').stdout.strip()
        self.assertEqual(message, 'Collect FotMob research data (forecast look-ahead refresh) [skip ci]')
        self.assertEqual(publish_fotmob_data.RUN_KINDS, {'manual': 'manual run', 'top-up': 'weekly top-up',
                                                          'refresh': 'forecast look-ahead refresh'})
        with self.assertRaisesRegex(RuntimeError, 'Unknown FotMob run kind'):
            publish(self.repo, run_kind='backfill')
        for retired in ('--backfill-lock-id', '--check-backfill-start', '--release-backfill-lock'):
            with self.subTest(retired=retired), patch('sys.stderr'), self.assertRaises(SystemExit):
                publish_fotmob_data.main(['--repo', str(self.repo), retired])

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


def _collector_modules():
    if str(REPO/'fotmob_collector') not in sys.path:
        sys.path.insert(0, str(REPO/'fotmob_collector'))
    from football_research import features, storage, team_aliases
    return features, storage, team_aliases


def alias(name, source='exact', fotmob_name=None):
    return {'fotmob_name': fotmob_name or name, 'pipeline_name': name, 'source': source}


class AliasMergeTests(GitRemoteCase):
    """Publishing merges the run's team alias file into main's instead of copying it over (1 Dec 2026)."""
    ALIASES = Path('fotmob_collector/fotmob_team_aliases.json')
    FEATURES = Path('.football_cache/fotmob')

    def setUp(self):
        super().setUp()
        self.features, self.storage, self.team_aliases = _collector_modules()
        for where in (self.repo, self.peer):  # compare the bytes git stores, whatever the machine's setting
            git(where, 'config', 'core.autocrlf', 'false')

    def write_aliases(self, where, leagues):
        (where/self.ALIASES).parent.mkdir(parents=True, exist_ok=True)
        self.team_aliases.write_alias_file({'schema_version': 1, 'rule': 'test', 'leagues': leagues},
                                           where/self.ALIASES)

    def main_aliases(self):
        git(self.peer, 'pull', '--ff-only')
        return self.team_aliases.read_alias_file(self.peer/self.ALIASES)['leagues']

    def on_main(self, message, leagues=None, index=None):
        """A commit on main by someone else (the peer): an alias added by review, or the starting state."""
        if leagues is not None:
            self.write_aliases(self.peer, leagues)
        if index is not None:
            (self.peer/DATA).mkdir(parents=True, exist_ok=True)
            (self.peer/DATA/'index.json').write_text(index)
        git(self.peer, 'add', '.'); git(self.peer, 'commit', '-m', message); git(self.peer, 'push', 'origin', 'main')

    def store_match(self, fixture, home, away):
        """A finished EPL match in the run's normalised store."""
        self.storage.write_json_gz(self.data/f'normalized/fotmob/EPL/2024-2025/{fixture}.json.gz', {
            'provider': 'fotmob', 'fixture_id': fixture, 'collection_status': 'complete',
            'league_season': {'league_id': '47', 'league_key': 'EPL', 'season': '2024/2025'},
            'kickoff_and_status': {'kickoff_utc': '2024-09-01T15:00:00Z', 'finished': True, 'cancelled': False},
            'teams': {'home': {'team_id': home[0], 'name': home[1], 'score': 2},
                      'away': {'team_id': away[0], 'name': away[1], 'score': 0}},
            'freshness': {'fetched_at_utc': '2026-12-01T10:00:00Z'}})

    def export_run(self):
        """The run's own export, built with the run's alias file (as the workflow and the backfill do)."""
        root = self.data/'normalized/fotmob'
        records = [self.storage.read_json_file(p) for p in sorted(root.rglob('*.json.gz'))]
        self.features.export_features(records, self.repo/self.FEATURES,
                                      self.team_aliases.load_aliases(self.repo/self.ALIASES), prune=True)
        return records

    def start(self):
        """Main and this checkout agree: one exact alias, an index; then this run collects a match."""
        self.on_main('FotMob data so far', {'EPL': {'9825': alias('Arsenal')}}, index='{}')
        git(self.repo, 'pull', '--ff-only', 'origin', 'main')
        self.collect()

    def test_an_alias_added_on_main_survives_a_publish_from_an_older_checkout(self):
        self.start()
        self.on_main('Review an alias', {'EPL': {'9825': alias('Arsenal'), '8455': alias('Chelsea', 'reviewed')}})
        # This checkout predates the review and its seeding found another exact match.
        self.write_aliases(self.repo, {'EPL': {'9825': alias('Arsenal'), '8650': alias('Liverpool')},
                                       'UCL': {'9825': alias('Arsenal')}})
        self.assertTrue(publish(self.repo))
        self.assertEqual(self.main_aliases(), {
            'EPL': {'9825': alias('Arsenal'), '8455': alias('Chelsea', 'reviewed'), '8650': alias('Liverpool')},
            'UCL': {'9825': alias('Arsenal')}})
        # Written by the collector's own writer: the format is unchanged.
        text = (self.peer/self.ALIASES).read_text(encoding='utf-8')
        self.team_aliases.write_alias_file(self.team_aliases.read_alias_file(self.peer/self.ALIASES),
                                           self.peer/self.ALIASES)
        self.assertEqual((self.peer/self.ALIASES).read_text(encoding='utf-8'), text)

    def test_a_reviewed_entry_beats_an_exact_one_either_way(self):
        self.start()
        self.on_main('Review aliases', {'EPL': {'9825': alias('Arsenal FC', 'reviewed'), '8455': alias('Chelsea')}})
        self.write_aliases(self.repo, {'EPL': {'9825': alias('Arsenal'), '8455': alias('Chelsea FC', 'reviewed')}})
        self.assertTrue(publish(self.repo))
        self.assertEqual(self.main_aliases(), {'EPL': {'9825': alias('Arsenal FC', 'reviewed'),
                                                        '8455': alias('Chelsea FC', 'reviewed')}})

    def test_two_different_reviewed_entries_stop_the_publication(self):
        self.start()
        self.on_main('Review aliases', {'EPL': {'9825': alias('Arsenal FC', 'reviewed'), '8455': alias('Chelsea')}})
        before = git(self.peer, 'rev-parse', 'HEAD').stdout
        self.write_aliases(self.repo, {'EPL': {'9825': alias('Arsenal', 'reviewed'), '8455': alias('Chelsea')}})
        with self.assertRaisesRegex(RuntimeError, r"(?s)Two different reviewed.*EPL team 9825: main 'Arsenal FC', "
                                                  r"this run 'Arsenal'"):
            publish(self.repo)
        git(self.repo, 'fetch', 'origin', 'main')
        self.assertEqual(git(self.repo, 'rev-parse', 'FETCH_HEAD').stdout, before)
        with patch('sys.stderr'):
            self.assertEqual(publish_fotmob_data.main(['--repo', str(self.repo)]), 2)

    def test_the_export_is_rebuilt_when_the_merge_adds_names(self):
        self.start()
        self.store_match('1001', ('9825', 'Arsenal'), ('10260', 'Manchester United'))
        self.on_main('Review an alias', {'EPL': {'9825': alias('Arsenal'), '10260': alias('Man United', 'reviewed')}})
        self.write_aliases(self.repo, {'EPL': {'9825': alias('Arsenal')}})
        records = self.export_run()
        line = json.loads((self.repo/self.FEATURES/'EPL/2024-2025.jsonl').read_text(encoding='utf-8'))
        self.assertIsNone(line['away_team'])  # the run's export lacked the reviewed name
        self.assertTrue(publish(self.repo))
        git(self.peer, 'pull', '--ff-only')
        committed = self.peer/self.FEATURES/'EPL/2024-2025.jsonl'
        self.assertEqual(json.loads(committed.read_text(encoding='utf-8'))['away_team'], 'Man United')
        # The committed export is exactly what the committed alias file and store rebuild.
        with tempfile.TemporaryDirectory() as tmp:
            self.features.export_features(records, Path(tmp), self.team_aliases.load_aliases(self.peer/self.ALIASES))
            self.assertEqual((Path(tmp)/'EPL/2024-2025.jsonl').read_bytes(), committed.read_bytes())

    def test_nothing_changes_when_the_files_agree(self):
        self.start()
        self.store_match('1001', ('9825', 'Arsenal'), ('10260', 'Manchester United'))
        self.export_run()
        exported = (self.repo/self.FEATURES/'EPL/2024-2025.jsonl').read_bytes()
        aliases = (self.repo/self.ALIASES).read_bytes()
        with patch('publish_fotmob_data.rebuild_export', side_effect=AssertionError('no rebuild')), \
                patch.object(self.team_aliases, 'write_alias_file', side_effect=AssertionError('no rewrite')):
            self.assertTrue(publish(self.repo))
        git(self.peer, 'pull', '--ff-only')
        self.assertEqual((self.peer/self.ALIASES).read_bytes(), aliases)
        self.assertEqual((self.peer/self.FEATURES/'EPL/2024-2025.jsonl').read_bytes(), exported)
        self.assertNotIn(str(self.ALIASES.as_posix()),
                         git(self.peer, 'show', '--name-only', '--format=', 'HEAD').stdout)

    def test_merge_rules(self):
        merge = publish_fotmob_data.merge_aliases
        main = {'leagues': {'EPL': {'1': alias('A')}}}
        self.assertIsNone(merge(None, None))
        self.assertEqual(merge(main, None), main)
        self.assertEqual(merge(None, main), main)
        # Two exact entries disagree: main's stays. An empty league in the run adds nothing.
        self.assertEqual(merge(main, {'leagues': {'EPL': {'1': alias('B')}, 'UCL': {}}}), main)
        # Entries that agree on the name keep main's entry as it is.
        self.assertEqual(merge({'leagues': {'EPL': {'1': alias('A', 'reviewed', 'A1')}}},
                               {'leagues': {'EPL': {'1': alias('A', 'reviewed', 'A2')}}}),
                         {'leagues': {'EPL': {'1': alias('A', 'reviewed', 'A1')}}})
        with self.assertRaisesRegex(RuntimeError, r"EPL team 1: main 'A', this run 'B'\n  UCL team 2"):
            merge({'leagues': {'EPL': {'1': alias('A', 'reviewed')}, 'UCL': {'2': alias('C', 'reviewed')}}},
                  {'leagues': {'EPL': {'1': alias('B', 'reviewed')}, 'UCL': {'2': alias('D', 'reviewed')}}})


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.text = (REPO/'.github/workflows/collect-fotmob.yml').read_text(encoding='utf-8')
        self.flow = yaml.load(self.text, Loader=yaml.BaseLoader)
        self.forecasts = yaml.load((REPO/'.github/workflows/scheduled-forecasts.yml').read_text(encoding='utf-8'),
                                   Loader=yaml.BaseLoader)

    def test_weekly_top_up_on_tuesdays_after_the_matches_and_before_the_forecast(self):
        self.assertEqual(set(self.flow['on']), {'schedule', 'workflow_dispatch'})
        self.assertEqual(self.flow['on']['schedule'], [{'cron': '15 2 * * 2'}])
        self.assertEqual(self.forecasts['on']['schedule'], [{'cron': '45 5 * * *'}])  # 3.5 hours later
        env = self.flow['jobs']['collect']['env']
        self.assertEqual(env['FOTMOB_COMMAND'], "${{ inputs.command || 'top-up' }}")
        self.assertEqual(env['FOTMOB_WAIT_COOL_DOWN'], "${{ github.event_name == 'schedule' }}")
        # A top-up at the hard cap fits (up to 10 minutes of cool-down, 600 requests at about 3 s each in recent runs,
        # about 5 minutes of seeding, export, coverage report and publication) and a 02:15 run ends before 05:45.
        timeout = int(self.flow['jobs']['collect']['timeout-minutes'])
        config = json.loads((REPO/'fotmob_automation_config.json').read_text(encoding='utf-8'))
        self.assertGreater(timeout, fotmob_run_args.COOL_DOWN_MINUTES + config['top_up']['hard_cap'] * 3 / 60 + 5)
        self.assertLessEqual(timeout, 60)

    def test_one_fotmob_writer_at_a_time_in_a_shared_concurrency_group(self):
        top_up = self.flow['jobs']['collect']['concurrency']
        refresh = self.forecasts['jobs']['fotmob']['concurrency']
        self.assertEqual(top_up, {'group': 'fotmob-collection', 'cancel-in-progress': 'false'})
        self.assertEqual(refresh, top_up)
        self.assertNotIn('concurrency', self.flow)  # job level, so the group is the same name in both workflows
        # The forecast job itself is not in the group: it never queues behind a FotMob run.
        self.assertNotIn('concurrency', self.forecasts['jobs']['collect'])

    def test_inputs_reach_the_shell_only_through_the_environment_and_safeguards_stay_on(self):
        for job in (self.flow['jobs']['collect'], self.forecasts['jobs']['fotmob']):
            for step in job['steps']:
                self.assertNotIn('${{ inputs.', step.get('run', ''), step.get('name'))
            self.assertEqual(job['env']['RESEARCH_RESPECT_ROBOTS'], '1')
            self.assertEqual(job['env']['RESEARCH_ALLOW_UNOFFICIAL_API'], '0')
            self.assertEqual((job['env']['RESEARCH_MIN_DELAY_SECONDS'], job['env']['RESEARCH_REQUEST_JITTER_SECONDS']),
                             ('1.0', '1.0'))
            self.assertEqual(job['env']['PYTHONUNBUFFERED'], '1')  # progress lines reach the log as they are written
            self.assertEqual(job['if'], "github.ref == 'refs/heads/main'")
        # Paul, 8 Dec 2026: the refresh and the top-up start from 300 requests (fotmob_automation_config.json); manual
        # commands other than the top-up keep 150 (fotmob_run_args passes --max-requests 150 to them).
        config = json.loads((REPO/'fotmob_automation_config.json').read_text(encoding='utf-8'))
        self.assertEqual(self.forecasts['jobs']['fotmob']['env']['RESEARCH_MAX_REQUESTS'],
                         str(config['lookahead_refresh']['budget']))
        self.assertEqual(self.flow['jobs']['collect']['env']['RESEARCH_MAX_REQUESTS'],
                         "${{ (inputs.command || 'top-up') == 'top-up' && '%d' || '150' }}"
                         % config['top_up']['default_budget'])
        self.assertEqual((config['lookahead_refresh']['budget'], config['top_up']['default_budget'],
                          config['top_up']['hard_cap']), (300, 300, 600))
        self.assertEqual(self.flow['permissions']['contents'], 'write')

    def test_the_kept_commands_reach_the_validator_and_the_coverage_profile_reaches_the_report(self):
        inputs = self.flow['on']['workflow_dispatch']['inputs']
        self.assertLessEqual(len(inputs), 10)  # workflow_dispatch's input limit
        self.assertEqual(inputs['command']['options'],
                         ['top-up', 'collect-fixture', 'update-fixtures', 'collect-league', 'collect-upcoming', 'report'])
        self.assertEqual(inputs['command']['options'], list(fotmob_run_args.COMMANDS))
        self.assertNotIn('sitemap_index', inputs)
        self.assertIn('collect-upcoming: hours ahead (1-48)', inputs['limit']['description'])
        self.assertEqual(inputs['coverage_profile']['options'], ['auto', 'current', 'backfill'])
        for retired in ('probe_report', 'sitemap', 'collect-date', 'migrate-store', 'backfill.lock', 'backfill_progress'):
            self.assertNotIn(retired, self.text)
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
        self.assertIn('--lookahead-hours 48', report['run'])
        summary = steps['Summarize the top-up (budget and any override)']
        self.assertIn('top_up_report.md', summary['run'])
        publish_step = steps['Publish collected data to main']
        self.assertIn('--run-kind "$kind"', publish_step['run'])
        self.assertIn("kind=top-up", publish_step['run'])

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


class ForecastRefreshWorkflowTests(unittest.TestCase):
    """scheduled-forecasts.yml: the FotMob job is fail soft and the forecast never waits longer than its cap."""
    def setUp(self):
        self.flow = yaml.load((REPO/'.github/workflows/scheduled-forecasts.yml').read_text(encoding='utf-8'),
                              Loader=yaml.BaseLoader)
        self.settings = fotmob_refresh.load_settings()

    def test_the_fotmob_job_is_fail_soft_and_bounded(self):
        job = self.flow['jobs']['fotmob']
        self.assertEqual(job['name'], fotmob_refresh.JOB_NAME)
        step = next(s for s in job['steps'] if s.get('name') == 'Refresh the FotMob look-ahead (fail soft)')
        self.assertEqual(step['run'], 'python fotmob_refresh.py refresh')
        self.assertEqual(step['continue-on-error'], 'true')
        self.assertEqual((float(self.settings['wall_clock_minutes']), float(self.settings['forecast_wait_minutes'])),
                         (30, 35))  # Paul, 8 Dec 2026
        # The step outlasts 30 minutes of collecting, the collector's grace for a request in flight, then the alias
        # seeding, export and publication; and a publication that starts just before the deadline (the run's start
        # plus forecast_wait_minutes less one) has time to push. The job outlasts the step (checkout, setup, artifact).
        collecting = float(self.settings['wall_clock_minutes']) + fotmob_refresh.COLLECTOR_GRACE_SECONDS / 60
        step_minutes, job_minutes = float(step['timeout-minutes']), float(job['timeout-minutes'])
        self.assertGreater(step_minutes, collecting + fotmob_refresh.POST_COLLECTION_MINUTES)
        self.assertGreaterEqual(step_minutes,
                                float(self.settings['forecast_wait_minutes']) - 1 + fotmob_refresh.PUBLISH_MINUTES)
        self.assertGreater(job_minutes, step_minutes)
        self.assertEqual(job['env']['PYTHONUNBUFFERED'], '1')

    def test_the_forecast_job_does_not_need_the_fotmob_job_and_waits_at_most_its_cap(self):
        job = self.flow['jobs']['collect']
        self.assertNotIn('needs', job)
        names = [s.get('name') for s in job['steps']]
        wait_step = job['steps'][names.index('Wait for the FotMob look-ahead refresh (at most 35 minutes)')]
        self.assertEqual(wait_step['run'], 'python fotmob_refresh.py wait')
        self.assertEqual(wait_step['continue-on-error'], 'true')
        self.assertEqual(wait_step['env'], {'PYTHONUNBUFFERED': '1'})
        self.assertEqual(float(self.settings['forecast_wait_minutes']), 35)
        # The wait ends itself (and prints its final line) before the step's timeout, and never much later than 35.
        self.assertGreater(float(wait_step['timeout-minutes']), float(self.settings['forecast_wait_minutes']))
        self.assertLessEqual(float(wait_step['timeout-minutes']), float(self.settings['forecast_wait_minutes']) + 1)
        # The wait comes before the forecast fetches main, so a refresh that finished in time is on main.
        self.assertLess(names.index(wait_step['name']), names.index('Generate, capture, grade and publish on latest main'))
        self.assertEqual(self.flow['permissions'], {'contents': 'write', 'actions': 'read'})


class RefreshDriverTests(unittest.TestCase):
    """fotmob_refresh.py: one summary line, never an exception, nothing outside the FotMob paths touched."""

    def setUp(self):
        self.settings = fotmob_refresh.load_settings()
        self.temp = tempfile.TemporaryDirectory(); self.repo = Path(self.temp.name)
        (self.repo/'fotmob_collector'/'data').mkdir(parents=True)
        (self.repo/'fotmob_collector'/'data'/'index.json').write_text(
            json.dumps({'updated_at_utc': '2026-12-05T01:00:00Z'}))
        # Stand-ins for the forecast outputs: they must stay byte-identical whatever FotMob does.
        raw = self.repo/'football_output_v2'/'raw'
        raw.mkdir(parents=True)
        (raw/'all_leagues_predictions.csv').write_bytes(b'league,kickoff_utc,home_team,away_team\r\nEPL,x,A,B\r\n')
        (raw/'master_shortlist.csv').write_bytes(b'fixture,pick\nA v B,AH -0.5\n')
        self.now = datetime(2026, 12, 5, 5, 50, tzinfo=timezone.utc)
        self.published = []

    def tearDown(self):
        self.temp.cleanup()

    def snapshot(self):
        return {p.relative_to(self.repo).as_posix(): p.read_bytes() for p in sorted(self.repo.rglob('*'))
                if p.is_file() and 'fotmob_collector' not in p.parts}

    def publisher(self, repo, run_kind):
        self.published.append(run_kind)
        return True

    def runner(self, outcomes):
        calls = []

        def run(argv, **kwargs):
            command = argv[3]
            calls.append(command)
            outcome = outcomes.get(command, (0, '{}', ''))
            if isinstance(outcome, BaseException):
                raise outcome
            code, out, err = outcome
            return subprocess.CompletedProcess(argv, code, out, err)
        run.calls = calls
        return run

    def refresh(self, outcomes, **kwargs):
        before = self.snapshot()
        runner = self.runner(outcomes)
        line = fotmob_refresh.refresh(self.repo, self.settings, runner=runner, publisher=self.publisher, now=self.now,
                                      **kwargs)
        self.assertEqual(self.snapshot(), before, 'a FotMob refresh touched a file outside the FotMob paths')
        self.assertIsInstance(line, str)
        return line, runner.calls

    @staticmethod
    def result(status, **extra):
        refresh = {'status': status, 'plan': {'counts': {'fresh': 3}}, **extra}
        return json.dumps({'refresh': refresh, 'aborted_reason': extra.pop('aborted', None), 'errors': []})

    def test_fresh_makes_no_request_and_publishes_nothing(self):
        line, calls = self.refresh({'refresh-lookahead': (0, self.result('fresh'), '')})
        self.assertTrue(line.startswith('FotMob: fresh (3 matches in the next 48 h'), line)
        self.assertEqual((calls, self.published), (['refresh-lookahead'], []))

    def test_refreshed_seeds_exports_and_publishes(self):
        out = self.result('refreshed', upcoming={'prematch_captures': ['1', '2']}, finished_fetched=['9'])
        line, calls = self.refresh({'refresh-lookahead': (0, out, '')})
        self.assertEqual(line, 'FotMob: refreshed (2 pre-kickoff captures, 1 finished matches; published)')
        self.assertEqual(calls, ['refresh-lookahead', 'seed-team-aliases', 'export-features'])
        self.assertEqual(self.published, ['refresh'])

    def test_every_failure_is_one_not_refreshed_line(self):
        cases = {
            'error': ({'refresh-lookahead': (1, '', 'Traceback\nKeyError: x')}, 'collector error (exit 1): KeyError: x'),
            'crash': ({'refresh-lookahead': OSError('no python')}, 'error: OSError: no python'),
            'timeout': ({'refresh-lookahead': subprocess.TimeoutExpired('x', 1)}, 'timeout'),
            'block': ({'refresh-lookahead': (2, json.dumps({'refresh': {'status': 'stopped'}, 'errors': [],
                                                           'aborted_reason': 'Access blocked (HTTP 403)'}), '')},
                      'Access blocked (HTTP 403)'),
            'budget': ({'refresh-lookahead': (0, self.result('partial', deferred=['1', '2']), '')},
                       'request budget: 2 matches left for the next run'),
            'wall clock': ({'refresh-lookahead': (2, json.dumps({'refresh': {'status': 'stopped'}, 'errors': [],
                                                                'aborted_reason': 'Wall-clock cap reached; no further '
                                                                                  'fetch started.'}), '')},
                           'Wall-clock cap reached'),
            'garbage': ({'refresh-lookahead': (0, 'not json', '')}, 'error:'),
            'export': ({'refresh-lookahead': (0, self.result('refreshed'), ''),
                        'export-features': (2, '', 'ERROR: disk full')}, 'export-features failed: ERROR: disk full'),
        }
        for name, (outcomes, reason) in cases.items():
            with self.subTest(name=name):
                line, _ = self.refresh(outcomes)
                self.assertTrue(line.startswith('FotMob: not refreshed ('), line)
                self.assertIn(reason, line)
        # Only the partial and stopped runs that got that far published what they collected.
        self.assertEqual(self.published, ['refresh', 'refresh', 'refresh'])

    def test_a_publish_failure_or_a_late_finish_is_not_refreshed(self):
        def failing(repo, run_kind):
            raise RuntimeError('Another FotMob run published since this checkout')
        line = fotmob_refresh.refresh(self.repo, self.settings, runner=self.runner(
            {'refresh-lookahead': (0, self.result('refreshed'), '')}), publisher=failing, now=self.now)
        self.assertIn('not refreshed (error: RuntimeError: Another FotMob run published', line)
        line, _ = self.refresh({'refresh-lookahead': (0, self.result('refreshed'), '')},
                               deadline=datetime.now(timezone.utc) - timedelta(seconds=1))
        self.assertIn('finished after the forecast stopped waiting; nothing published', line)
        self.assertEqual(self.published, [])

    def test_the_cool_down_is_respected(self):
        (self.repo/'fotmob_collector'/'data'/'index.json').write_text(
            json.dumps({'updated_at_utc': '2026-12-05T05:45:00Z'}))
        line, calls = self.refresh({})
        self.assertIn('not refreshed (cool-down', line)
        self.assertEqual(calls, [])

    def test_main_always_exits_0_and_writes_the_summary(self):
        summary = self.repo/'summary.md'
        with patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': str(summary)}), \
                patch.object(fotmob_refresh, 'refresh', side_effect=RuntimeError('boom')), patch('builtins.print'):
            self.assertEqual(fotmob_refresh.main(['refresh', '--repo', str(REPO)]), 0)
        self.assertIn('FotMob: not refreshed (error: RuntimeError: boom)', summary.read_text(encoding='utf-8'))

    def test_the_collector_is_called_with_the_refresh_settings(self):
        seen = {}

        def run(argv, **kwargs):
            seen['argv'], seen['timeout'] = argv, kwargs['timeout']
            return subprocess.CompletedProcess(argv, 0, self.result('fresh'), '')
        fotmob_refresh.refresh(self.repo, self.settings, runner=run, publisher=self.publisher, now=self.now)
        argv = seen['argv'][3:]
        self.assertEqual(argv[:1], ['refresh-lookahead'])
        for flag, value in (('--max-requests', '300'), ('--wall-clock-minutes', '30'), ('--lookahead-hours', '48'),
                            ('--delay', '1.0'), ('--jitter', '1.0'),
                            ('--lookahead-file', '../football_output_v2/raw/all_leagues_predictions.csv')):
            self.assertEqual(argv[argv.index(flag) + 1], value, flag)
        self.assertEqual(seen['timeout'], 30 * 60 + fotmob_refresh.COLLECTOR_GRACE_SECONDS)


class ForecastWaitTests(unittest.TestCase):
    settings = {'forecast_wait_minutes': 15}

    def wait(self, states):
        clock = [0.0]
        states = iter(states)

        def fetch():
            state = next(states)
            if isinstance(state, BaseException):
                raise state
            return {'jobs': [] if state is None else [{'name': fotmob_refresh.JOB_NAME, 'status': state[0],
                                                       'conclusion': state[1]}]}
        self.status = []
        line = fotmob_refresh.wait(self.settings, fetch=fetch, clock=lambda: clock[0],
                                   sleep=lambda s: clock.__setitem__(0, clock[0] + s), poll=60,
                                   report=self.status.append)
        return line, clock[0]

    def test_goes_ahead_as_soon_as_the_job_finishes(self):
        line, waited = self.wait([('queued', None), ('in_progress', None), ('completed', 'success')])
        self.assertIn('job finished (success) after 120 s', line)
        self.assertEqual(waited, 120)

    def test_never_waits_longer_than_the_cap(self):
        line, waited = self.wait([('queued', None)] * 100)
        self.assertEqual(waited, 15 * 60)
        self.assertTrue(line.startswith('FotMob: not refreshed (wait timed out: job still queued after 15 minutes)'),
                        line)

    def test_a_missing_job_or_an_unreadable_state_does_not_hold_the_forecast(self):
        import urllib.error
        line, waited = self.wait([None])
        self.assertEqual(waited, 0)
        self.assertIn('no "FotMob look-ahead refresh" job', line)
        line, waited = self.wait([urllib.error.HTTPError('u', 403, 'Forbidden', {}, None)])
        self.assertEqual((waited, 'HTTP 403' in line), (0, True))
        line, waited = self.wait([OSError('network')] * 100)
        self.assertEqual(waited, 15 * 60)
        self.assertIn('job state unreadable', line)

    def test_the_publish_deadline_is_the_runs_start_plus_the_wait_less_a_minute(self):
        deadline = fotmob_refresh.publish_deadline(self.settings, fetch=lambda: {'run_started_at': '2026-12-05T05:45:10Z'})
        self.assertEqual(deadline, datetime(2026, 12, 5, 5, 59, 10, tzinfo=timezone.utc))
        started = datetime(2026, 12, 5, 6, 0, tzinfo=timezone.utc)
        fallback = fotmob_refresh.publish_deadline(self.settings, fetch=lambda: {}, started=started)
        self.assertEqual(fallback, started + timedelta(minutes=14))


class WaitStatusTests(unittest.TestCase):
    """The forecast job's wait prints a status line about every 30 seconds and a final line (8 Dec 2026)."""
    settings = {'forecast_wait_minutes': 35}

    def wait(self, states):
        clock = [0.0]
        states = iter(states)
        status = []

        def fetch():
            state = next(states)
            if isinstance(state, BaseException):
                raise state
            return {'jobs': [{'name': fotmob_refresh.JOB_NAME, 'status': state[0], 'conclusion': state[1]}]}
        line = fotmob_refresh.wait(self.settings, fetch=fetch, clock=lambda: clock[0],
                                   sleep=lambda s: clock.__setitem__(0, clock[0] + s), report=status.append)
        return line, clock[0], status

    def test_status_every_30_seconds_then_finished(self):
        line, waited, status = self.wait([('in_progress', None)] * 28 + [('completed', 'success')])
        self.assertEqual(waited, 28 * fotmob_refresh.POLL_SECONDS)  # 7 minutes
        self.assertEqual(len(status), 13)  # 0m30s .. 6m30s
        self.assertEqual(status[0], 'FotMob look-ahead still running: 0m30s of 35m')
        self.assertEqual(status[-1], 'FotMob look-ahead still running: 6m30s of 35m')
        self.assertEqual(line, 'FotMob refresh: job finished (success) after 420 s; the forecast goes ahead')

    def test_timed_out_after_35_minutes_exactly(self):
        line, waited, status = self.wait([('queued', None)] * 1000)
        self.assertEqual(waited, 35 * 60)
        self.assertEqual(status[-1], 'FotMob look-ahead still queued: 34m30s of 35m')
        self.assertEqual(len(status), 69)
        self.assertTrue(line.startswith('FotMob: not refreshed (wait timed out: job still queued after 35 minutes)'),
                        line)

    def test_unreadable_state_is_said_while_waiting_and_at_the_end(self):
        line, waited, status = self.wait([OSError('network')] * 1000)
        self.assertEqual(waited, 35 * 60)
        self.assertEqual(status[0], 'FotMob look-ahead still in an unreadable state, retrying: 0m30s of 35m')
        self.assertIn('wait timed out: job state unreadable: network after 35 minutes', line)

    def test_main_prints_the_status_lines_and_the_final_line(self):
        # wait() binds its clock, sleep and poll interval as defaults, so main's wait runs here on a simulated clock
        # (patching POLL_SECONDS cannot reach the bound default: this test used to sleep 3 x 15 s for real).
        printed, clock = [], [0.0]
        states = iter([('in_progress', None)] * 3 + [('completed', 'success')])
        real_wait = fotmob_refresh.wait
        simulated = lambda settings: real_wait(settings, clock=lambda: clock[0],
                                               sleep=lambda s: clock.__setitem__(0, clock[0] + s))
        with patch.object(fotmob_refresh, 'job_state', lambda fetch=None: next(states)), \
                patch.object(fotmob_refresh, 'wait', simulated), \
                patch('builtins.print', lambda *a, **k: printed.append(' '.join(map(str, a)))), \
                patch.dict(os.environ, {'GITHUB_STEP_SUMMARY': ''}):
            self.assertEqual(fotmob_refresh.main(['wait', '--repo', str(REPO)]), 0)
        self.assertEqual(clock[0], 3 * fotmob_refresh.POLL_SECONDS)
        self.assertEqual(printed[0], 'FotMob look-ahead still running: 0m30s of 35m')
        self.assertTrue(printed[-1].startswith('FotMob refresh: job finished (success) after 45 s'), printed)


class StreamingTests(unittest.TestCase):
    """fotmob_refresh passes the collector's stderr to the log as it arrives; stdout stays the JSON result."""
    CHILD = textwrap.dedent('''
        import sys, time
        for i in range(3):
            print(f"FotMob progress {i}", file=sys.stderr, flush=True)
            time.sleep(0.3)
        time.sleep(1.5)
        print('{"refresh": {"status": "fresh", "plan": {"counts": {"fresh": 2}}}, "aborted_reason": null}')
    ''')

    def test_lines_arrive_in_order_before_the_process_ends_and_the_json_parses(self):
        seen = []
        done = fotmob_refresh.stream_run([sys.executable, '-c', self.CHILD], timeout=60,
                                         echo=lambda line: seen.append((line, time.monotonic())))
        ended = time.monotonic()
        self.assertEqual([line for line, _ in seen], ['FotMob progress 0', 'FotMob progress 1', 'FotMob progress 2'])
        for _, at in seen:
            self.assertLess(at, ended - 1.0)  # shown while the collector was still running
        self.assertEqual(done.returncode, 0)
        self.assertEqual(json.loads(done.stdout)['refresh']['status'], 'fresh')
        self.assertIn('FotMob progress 2', done.stderr)  # kept for the error tail

    def test_a_timeout_kills_the_collector_and_raises_as_run_does(self):
        started = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            fotmob_refresh.stream_run([sys.executable, '-c', 'import time; time.sleep(60)'], timeout=1,
                                      echo=lambda line: None)
        self.assertLess(time.monotonic() - started, 30)

    def test_a_refresh_streams_the_collector_and_logs_its_own_steps(self):
        """End to end with a stand-in collector package: progress lines first, then each step's start and end."""
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            package = repo/'fotmob_collector'/'football_research'
            package.mkdir(parents=True)
            (package/'__init__.py').write_text('')
            (package/'fotmob_research.py').write_text(textwrap.dedent('''
                import json, sys, time
                command = sys.argv[1]
                if command == 'refresh-lookahead':
                    print('FotMob plan: 2 fixtures in the next 48 h', file=sys.stderr, flush=True)
                    for n in (1, 2):
                        time.sleep(0.2)
                        print(f'FotMob 05:46:1{n}Z | capture {n}/2 | EPL | captured, lineup predicted', file=sys.stderr,
                              flush=True)
                    print('FotMob closing: captured 2 | stopped: done', file=sys.stderr, flush=True)
                    print(json.dumps({'refresh': {'status': 'refreshed', 'plan': {},
                                                  'upcoming': {'prematch_captures': ['1', '2']}, 'finished_fetched': []},
                                      'aborted_reason': None, 'errors': []}))
                else:
                    print(f'{command} working', file=sys.stderr, flush=True)
                    print('{}')
            '''))
            data = repo/'fotmob_collector'/'data'
            data.mkdir()
            (data/'index.json').write_text(json.dumps({'updated_at_utc': '2026-12-05T01:00:00Z'}))
            logged, published = [], []
            with patch.object(fotmob_refresh, 'log', logged.append), patch.dict(os.environ, {'GITHUB_ACTIONS': 'true'}):
                line = fotmob_refresh.refresh(repo, fotmob_refresh.load_settings(),
                                              publisher=lambda repo, run_kind: published.append(run_kind) or True,
                                              now=datetime(2026, 12, 5, 5, 50, tzinfo=timezone.utc),
                                              deadline=datetime.now(timezone.utc) + timedelta(minutes=10))
        self.assertEqual(line, 'FotMob: refreshed (2 pre-kickoff captures, 0 finished matches; published)')
        self.assertEqual(published, ['refresh'])
        def index(prefix):
            return next(i for i, entry in enumerate(logged) if entry.startswith(prefix))
        order = [index('FotMob refresh-lookahead: started'), index('FotMob plan: 2 fixtures'),
                 index('FotMob 05:46:11Z | capture 1/2'), index('FotMob 05:46:12Z | capture 2/2'),
                 index('FotMob closing: captured 2'), index('FotMob refresh-lookahead: finished (exit 0) after'),
                 index('FotMob seed-team-aliases: started'), index('::group::FotMob seeding the team aliases'),
                 index('seed-team-aliases working'), index('FotMob seed-team-aliases: finished (exit 0) after'),
                 index('FotMob export-features: started'), index('export-features working'),
                 index('FotMob export-features: finished (exit 0) after'), index('FotMob publish: started'),
                 index('::group::FotMob publishing to main'), index('FotMob publish: finished in')]
        self.assertEqual(order, sorted(order))
        self.assertEqual(sum(e.startswith('::group::') for e in logged), logged.count('::endgroup::'))

    def test_past_the_deadline_the_store_is_not_read_again(self):
        calls = []

        def run(argv, **kwargs):
            calls.append(argv[3])
            return subprocess.CompletedProcess(argv, 0, json.dumps({'refresh': {'status': 'refreshed', 'plan': {}},
                                                                    'errors': []}), '')
        with tempfile.TemporaryDirectory() as temp, patch.object(fotmob_refresh, 'log', lambda line: None):
            data = Path(temp)/'fotmob_collector'/'data'
            data.mkdir(parents=True)
            (data/'index.json').write_text(json.dumps({'updated_at_utc': '2026-12-05T01:00:00Z'}))
            line = fotmob_refresh.refresh(Path(temp), fotmob_refresh.load_settings(), runner=run,
                                          publisher=lambda *a, **k: self.fail('published after the deadline'),
                                          now=datetime(2026, 12, 5, 5, 50, tzinfo=timezone.utc),
                                          deadline=datetime.now(timezone.utc) - timedelta(seconds=1))
        self.assertIn('finished after the forecast stopped waiting; nothing published', line)
        self.assertEqual(calls, ['refresh-lookahead'])  # no seeding or export once nothing can be published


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

    @slow
    def test_the_committed_export_regenerates_byte_for_byte_from_the_store(self):
        root = REPO/'fotmob_collector/data/normalized/fotmob'
        records = [self.storage.read_json_file(p) for p in sorted(root.rglob('*.json.gz'))]
        committed = REPO/'.football_cache/fotmob'
        with tempfile.TemporaryDirectory() as tmp:
            summary = self.features.export_features(records, Path(tmp), self.aliases.load_aliases())
            # Every finished match in our competitions has a line (collect-upcoming also stores unplayed matches).
            self.assertEqual(summary['lines'], sum(1 for r in records if self.features.skip_reason(r) is None))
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
