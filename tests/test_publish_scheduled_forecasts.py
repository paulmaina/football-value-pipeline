from offline_test_case import OfflineQuotePolicyTestCase
from pathlib import Path
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from publish_performance import git
from publish_scheduled_forecasts import publish,main


def repo(directory):
    source=Path(directory)/'source';remote=Path(directory)/'remote.git';source.mkdir()
    subprocess.run(['git','init','--bare',str(remote)],check=True,capture_output=True)
    git(source,'init','-b','main');git(source,'config','user.name','test');git(source,'config','user.email','test@example.invalid')
    (source/'keep.txt').write_text('preserve');git(source,'add','.');git(source,'commit','-m','seed');git(source,'remote','add','origin',str(remote));git(source,'push','-u','origin','main')
    return source,remote


class ScheduledPublisherTests(OfflineQuotePolicyTestCase):
    def race(self,concurrent):
        """One publish whose first push loses a race to `concurrent` (path, text): the remote's files and the generations."""
        with tempfile.TemporaryDirectory() as tmp:
            source,remote=repo(tmp);calls=[];attempt=[0]
            def runner(cmd,cwd,check):
                work=Path(cwd);calls.append(cmd)
                if cmd[1]=='football_value_pipeline_v2_standalone.py':
                    for flag in ('--recency-experiment', '--reliability-experiment',
                                 '--goal-blend-experiment', '--market-led-experiment'):
                        self.assertNotIn(flag, cmd)
                    # The legacy companion's only readers (benchmark/totals trials) are archived.
                    self.assertIn('--no-legacy-comparison', cmd)
                    raw=work/'football_output_v2/raw';raw.mkdir(parents=True,exist_ok=True);(raw/'forecast.csv').write_text(str(len(calls)))
                    cache=work/'.football_cache';cache.mkdir(exist_ok=True)
                    (cache/'2627_E0.csv').write_text('validated training revision '+str(len(calls)))
                    (cache/'oddsapi_events_EPL.json').write_text('temporary odds response')
                if cmd[1]=='performance_tracking.py' and cmd[2]=='capture':
                    self.assertEqual(cmd[-1],git(work,'rev-parse','HEAD').stdout.strip())
                    p=work/'football_output_v2/performance';p.mkdir(parents=True,exist_ok=True);(p/'snapshot.json').write_text(cmd[-1])
                if cmd[1]=='performance_tracking.py' and cmd[2]=='review':
                    p=work/'football_output_v2/readable';p.mkdir(parents=True,exist_ok=True);(p/'football_performance_report.xlsx').write_bytes(b'workbook')
                    if attempt[0]==0:
                        attempt[0]+=1;path=source/concurrent[0];path.parent.mkdir(exist_ok=True);path.write_text(concurrent[1]);git(source,'add',concurrent[0]);git(source,'commit','-m','concurrent');git(source,'push','origin','main')
                if cmd[1:3]==['workflow_checks.py','reports']:
                    self.assertEqual(cmd[3:],['--output','football_output_v2/performance/workflow_health.json'])
                    output=work/cmd[-1]
                    output.write_text(json.dumps({'status':'VERIFIED',
                        'forecast_commit':git(work,'rev-parse','HEAD').stdout.strip()}))
            with patch('forecast_push.time.sleep'):publish(source,runner=runner)
            git(source,'fetch','origin','main')
            self.assertEqual(git(source,'log','--format=%s','FETCH_HEAD').stdout.splitlines()[2],'concurrent')
            self.assertIn('validated training revision',git(source,'show','FETCH_HEAD:.football_cache/2627_E0.csv').stdout)
            self.assertNotEqual(git(source,'show','FETCH_HEAD:.football_cache/oddsapi_events_EPL.json',check=False).returncode,0)
            health=json.loads(git(source,'show','FETCH_HEAD:football_output_v2/performance/workflow_health.json').stdout)
            self.assertEqual(health['status'],'VERIFIED')
            self.assertTrue(any(c[1]=='workflow_checks.py' and c[2]=='reports' for c in calls))
            self.assertEqual(git(source,'show','FETCH_HEAD:keep.txt').stdout,concurrent[1] if concurrent[0]=='keep.txt' else 'preserve')
            with patch('publish_scheduled_forecasts.publish') as p: self.assertEqual(main(['--repo',str(source)]),0);p.assert_called_once()
            return sum(c[1]=='football_value_pipeline_v2_standalone.py' for c in calls)

    def test_a_lost_race_is_rebased_without_generating_again(self):
        self.assertEqual(self.race(('keep.txt','concurrent update')),1)

    def test_forecasts_are_generated_again_when_main_changed_their_training_data(self):
        self.assertEqual(self.race(('.football_cache/2627_E0.csv','a newer revision')),2)

    def test_pruned_runs_leave_main_in_the_capture_commit(self):
        import shutil
        old='a'*64;kept='b'*64
        with tempfile.TemporaryDirectory() as tmp:
            source,_=repo(tmp)
            for run in (old,kept):
                bundle=source/'football_output_v2/raw/prediction_runs'/run;bundle.mkdir(parents=True)
                (bundle/'run_manifest.json').write_text(run)
            git(source,'add','.');git(source,'commit','-m','runs');git(source,'push','origin','main')
            order=[]
            def runner(cmd,cwd,check):
                work=Path(cwd);order.append(cmd[1:3])
                if cmd[1]=='football_value_pipeline_v2_standalone.py':
                    (work/'football_output_v2/raw/forecast.csv').write_text('new forecast')
                if cmd[1]=='performance_tracking.py' and cmd[2]=='capture':
                    p=work/'football_output_v2/performance';p.mkdir(parents=True,exist_ok=True);(p/'snapshot.json').write_text('captured')
                if cmd[1]=='performance_tracking.py' and cmd[2]=='review':
                    p=work/'football_output_v2/readable';p.mkdir(parents=True,exist_ok=True);(p/'report.xlsx').write_bytes(b'workbook')
            def prune(root):
                order.append('prune');self.assertTrue((root/'performance/snapshot.json').exists())
                shutil.rmtree(root/'raw/prediction_runs'/old);return [old]
            with patch('publish_scheduled_forecasts.prune_captured_runs',side_effect=prune):
                publish(source,runner=runner)
            self.assertEqual(order.index('prune'),order.index(['performance_tracking.py','capture'])+1)
            git(source,'fetch','origin','main')
            files=git(source,'ls-tree','-r','--name-only','FETCH_HEAD').stdout.split()
            self.assertNotIn(f'football_output_v2/raw/prediction_runs/{old}/run_manifest.json',files)
            self.assertIn(f'football_output_v2/raw/prediction_runs/{kept}/run_manifest.json',files)
            # The deletion and the snapshot it relies on land in one commit.
            changed=git(source,'show','--name-status','--format=','FETCH_HEAD').stdout
            self.assertIn(f'D\tfootball_output_v2/raw/prediction_runs/{old}/run_manifest.json',changed)
            self.assertIn('A\tfootball_output_v2/performance/snapshot.json',changed)

    def test_report_validation_failure_never_publishes_forecast_or_health(self):
        with tempfile.TemporaryDirectory() as tmp:
            source,_=repo(tmp);old=git(source,'rev-parse','HEAD').stdout.strip()
            def runner(cmd,cwd,check):
                work=Path(cwd)
                if cmd[1]=='football_value_pipeline_v2_standalone.py':
                    raw=work/'football_output_v2/raw';raw.mkdir(parents=True)
                    (raw/'forecast.csv').write_text('new forecast')
                if cmd[1]=='performance_tracking.py' and cmd[2]=='review':
                    (work/'football_output_v2/performance').mkdir(parents=True)
                if cmd[1:3]==['workflow_checks.py','reports']:
                    (work/cmd[-1]).write_text('{"status":"incomplete"}')
                    raise subprocess.CalledProcessError(1,cmd)
            with self.assertRaises(subprocess.CalledProcessError):
                publish(source,runner=runner)
            git(source,'fetch','origin','main')
            self.assertEqual(git(source,'rev-parse','FETCH_HEAD').stdout.strip(),old)
            self.assertNotEqual(git(source,'show','FETCH_HEAD:football_output_v2/performance/workflow_health.json',check=False).returncode,0)

    def test_failure_and_empty_run_never_publish_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            source,_=repo(tmp);old=git(source,'rev-parse','HEAD').stdout
            with self.assertRaises(RuntimeError):publish(source,attempts=0)
            def fail(*args,**kwargs):raise subprocess.CalledProcessError(1,['pipeline'])
            with self.assertRaises(subprocess.CalledProcessError):publish(source,runner=fail)
            self.assertEqual(git(source,'rev-parse','HEAD').stdout,old)
            def empty(cmd,cwd,check):
                if cmd[1]=='football_value_pipeline_v2_standalone.py':(Path(cwd)/'football_output_v2/raw').mkdir(parents=True)
            publish(source,runner=empty)
            self.assertEqual(git(source,'rev-parse','HEAD').stdout,old)


class ActivityOnlyTests(OfflineQuotePolicyTestCase):
    def test_an_activity_event_with_unchanged_forecasts_and_training_reaches_main(self):
        import model_activity
        with tempfile.TemporaryDirectory() as tmp:
            source,_=repo(tmp)
            raw=source/'football_output_v2/raw';raw.mkdir(parents=True);(raw/'forecast.csv').write_text('same')
            (source/'master_shortlist_config.json').write_text(json.dumps({'version':'v9','live':'new'}))
            (source/'research_config.json').write_text(json.dumps({'version':'s1','live':{'domestic':'v5','european':'v6'}}))
            # The last logged state still says domestic v4: this run must log the switch change.
            model_activity.append(source/model_activity.LOG,[model_activity.switch_event({}, {
                'master_live':'new','research_domestic':'v4','research_european':'v6','master_config_version':'v9',
                'research_config_version':'s1'},when='2026-11-15T12:00:00Z',source='backfill')])
            git(source,'add','.');git(source,'commit','-m','state');git(source,'push','origin','main')
            before=(source/model_activity.LOG).read_bytes();calls=[]
            def runner(cmd,cwd,check):
                calls.append(cmd[1:3])
                if cmd[1]=='football_value_pipeline_v2_standalone.py':
                    (Path(cwd)/'football_output_v2/raw/forecast.csv').write_text('same')  # unchanged forecasts
            publish(source,runner=runner)
            git(source,'fetch','origin','main')
            self.assertEqual(git(source,'log','-1','--format=%s','FETCH_HEAD').stdout.strip(),
                             'Record model activity (forecasts unchanged) [skip ci]')
            self.assertEqual(git(source,'show','--name-only','--format=','FETCH_HEAD').stdout.split(),
                             [model_activity.LOG.as_posix()])
            published=subprocess.run(['git','-C',str(source),'show',f'FETCH_HEAD:{model_activity.LOG.as_posix()}'],check=True,capture_output=True).stdout
            self.assertTrue(published.startswith(before))
            item=json.loads(published.decode().splitlines()[-1])
            self.assertEqual(item['outcome'],'SWITCH CHANGED: domestic v4 → v5')
            self.assertNotIn(['performance_tracking.py','capture'],calls)  # nothing to capture


class DocumentedCommandTests(OfflineQuotePolicyTestCase):
    def test_every_documented_prediction_command_parses(self):
        """Documented commands must not use retired flags; ARCHIVED docs are exempt."""
        import shlex
        from football_value_pipeline_v2_standalone import build_parser
        repo = Path(__file__).resolve().parents[1]
        sources = [repo/'README.md', *sorted((repo/'docs').glob('*.md'))]
        commands = []
        for path in sources:
            text = path.read_text(encoding='utf-8-sig')
            if '**ARCHIVED' in text[:600]:
                continue
            for number, line in enumerate(text.splitlines(), 1):
                for prefix in ('py football_value_pipeline_v2_standalone.py',
                               'python football_value_pipeline_v2_standalone.py'):
                    if line.strip().startswith(prefix+' ') or line.strip() == prefix:
                        commands.append((f'{path.name}:{number}', shlex.split(line.strip()[len(prefix):])))
        self.assertTrue(any(where.startswith('README.md:') for where, _ in commands))
        for where, arguments in commands:
            with self.subTest(where=where):
                try:
                    build_parser().parse_args(arguments)
                except SystemExit:
                    self.fail(f'{where}: documented command is rejected by the parser')
