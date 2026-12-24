from offline_test_case import OfflineQuotePolicyTestCase
import copy
from datetime import timedelta
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
import yaml
from performance_tracking import capture,review,verified_record,write_json
from test_performance_tracking import fixture,pick,final,T0,KICK,SHA
from workflow_checks import raw_check,archive_check,report_check,changed_forecasts,capture_event,coverage_check,smoke,COVERAGE_FLOORS

REPO=Path(__file__).resolve().parents[1]


class WorkflowChecksTests(OfflineQuotePolicyTestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'football_output_v2'
        raw=self.root/'raw';raw.mkdir(parents=True)
        pd.DataFrame([fixture()]).to_csv(raw/'all_leagues_predictions.csv',index=False)
        pd.DataFrame([pick()]).to_csv(raw/'conservative_bet_shortlist.csv',index=False)
        write_json(raw/'conservative_bet_summary.json',{'generated_at_utc':T0.isoformat(),'n_fixtures':1,
            'n_shortlisted':1,'n_strict_qualified':1,'n_provisional_watchlist':0})

    def reviewed(self, errors=None):
        capture(SHA,root=self.root,captured_at=T0)
        record=verified_record('PL',final())
        write_json(self.root/'performance/verified_results.json',{'PL:90002':record})
        with patch('performance_tracking.collect_results',return_value=([record],errors or {})):
            review(root=self.root,clock=KICK+timedelta(days=1))

    def test_valid_raw_and_report_reconcile_with_verified_cache_and_archives(self):
        self.assertEqual(raw_check(self.root)['forecasts'],1)
        self.reviewed();data=report_check(self.root)
        self.assertEqual(data['status'],'VERIFIED')
        self.assertEqual(data['shortlist']['wins'],1)
        self.assertEqual(data['snapshots'],1)
        self.assertIn('legacy/unspecified',data['policy_groups'])

    def test_forecast_captured_after_the_verified_kickoff_is_not_graded(self):
        # The match was played 10 minutes after capture, a day before its scheduled
        # kickoff. The archive's lead check passed against the stale schedule.
        capture(SHA,root=self.root,captured_at=T0)
        record={**verified_record('PL',final()),'kickoff_utc':(T0+timedelta(minutes=10)).isoformat()}
        write_json(self.root/'performance/verified_results.json',{'PL:90002':record})
        with patch('performance_tracking.collect_results',return_value=([record],{})):
            review(root=self.root,clock=KICK+timedelta(days=1))
        from performance_tracking import LATE_FORECAST, read_csv
        grades=self.root/'performance'
        self.assertEqual(read_csv(grades/'prediction_grades.csv')[0]['status'],LATE_FORECAST)
        self.assertEqual(read_csv(grades/'shortlist_grades.csv'),[])  # a late pick is no pick
        self.assertEqual(read_csv(grades/'shortlist_run_history.csv')[0]['status'],LATE_FORECAST)
        result=report_check(self.root)
        self.assertEqual((result['status'],result['shortlist']['graded']),('VERIFIED',0))

    def test_report_check_rejects_a_forecast_falsely_marked_duplicate(self):
        self.reviewed()
        from performance_tracking import DUPLICATE_RESULT, PREDICTION_SCORE_FIELDS, read_csv, write_csv, PREDICTION_COLUMNS
        path=self.root/'performance/prediction_grades.csv'
        rows=read_csv(path)
        rows[0].update({f:'' for f in PREDICTION_SCORE_FIELDS},status=DUPLICATE_RESULT)
        write_csv(path,rows,PREDICTION_COLUMNS)
        metrics_path=self.root/'performance/metrics.json'
        metrics=json.loads(metrics_path.read_text())
        metrics.update(prediction_fixtures_graded=0,prediction_1x2_multiclass_brier=None)
        write_json(metrics_path,metrics)
        with self.assertRaisesRegex(ValueError,'differs from frozen replay'):
            report_check(self.root)

    def test_pending_reports_do_not_claim_zero_success_or_profit(self):
        capture(SHA,root=self.root,captured_at=T0)
        with patch('performance_tracking.collect_results',return_value=([],{})):
            review(root=self.root,clock=T0)
        result=report_check(self.root)
        self.assertEqual(result['shortlist']['pending'],1)
        self.assertIsNone(result['shortlist']['win_rate'])
        self.assertIsNone(result['shortlist']['flat_stake_roi'])

    def europa_reviewed(self, source='Cornerflick + Fixture Download', *, shortlisted=True):
        identity = dict(league='UEFA Europa League', home_team='Roma', away_team='Lyon')
        raw = self.root/'raw'
        pd.DataFrame([{**fixture(), **identity}]).to_csv(raw/'all_leagues_predictions.csv', index=False)
        selected = [{**pick(), **identity}] if shortlisted else []
        pd.DataFrame(selected, columns=pick().keys()).to_csv(raw/'conservative_bet_shortlist.csv', index=False)
        path = raw/'conservative_bet_summary.json'
        summary = json.loads(path.read_text())
        summary.update(n_shortlisted=len(selected), n_strict_qualified=len(selected))
        write_json(path, summary)
        capture(SHA, root=self.root, captured_at=T0)
        record = {**verified_record('EL', final()), **identity,
                  'match_id': 'e12abc34567890abcdef', 'source': source,
                  'home_short_name': '', 'away_short_name': ''}
        write_json(self.root/'performance/verified_results.json', {'EL:'+record['match_id']: record})
        with patch('performance_tracking.collect_results', return_value=([record], {})):
            review(root=self.root, clock=KICK+timedelta(days=1))

    def test_europa_review_reconciles_selection_history_and_full_forecast(self):
        self.europa_reviewed()
        result = report_check(self.root)
        self.assertEqual(result['shortlist']['graded'], 1)
        self.assertEqual(result['status'], 'VERIFIED')

    def test_europa_prediction_without_shortlist_passes_report_validation(self):
        self.europa_reviewed(shortlisted=False)
        metrics = json.loads((self.root/'performance/metrics.json').read_text())
        self.assertEqual(metrics['prediction_fixtures_graded'], 1)
        self.assertEqual(report_check(self.root)['status'], 'VERIFIED')

    def test_legacy_three_source_europa_cache_remains_valid(self):
        self.europa_reviewed('Cornerflick + Fixture Download + UEFA')
        self.assertEqual(report_check(self.root)['status'], 'VERIFIED')

    def test_europa_rejects_unverified_source_unfinished_or_non_regulation_cache(self):
        self.europa_reviewed()
        path = self.root/'performance/verified_results.json'
        original = json.loads(path.read_text())
        for field, value in [('source', 'Cornerflick'), ('source', 'football-data.org/v4'),
                             ('source_status', 'SCHEDULED'), ('source_duration', 'EXTRA_TIME'),
                             ('source_duration', '')]:
            with self.subTest(field=field, value=value):
                data = copy.deepcopy(original)
                next(iter(data.values()))[field] = value
                write_json(path, data)
                with self.assertRaisesRegex(ValueError, 'not verified finished'):
                    report_check(self.root)

    def test_europa_sources_cannot_verify_domestic_results(self):
        self.reviewed()
        path = self.root/'performance/verified_results.json'
        data = json.loads(path.read_text())
        data['PL:90002']['source'] = 'Cornerflick + Fixture Download'
        write_json(path, data)
        with self.assertRaisesRegex(ValueError, 'not verified finished'):
            report_check(self.root)

    def probability_basis_review(self, basis, market='Asian Handicap Home +0.00', *, legacy_first=False, **frozen):
        captured_at=T0
        if legacy_first:
            legacy=dict(pick(market=market),rank_probability=.55,p_no_loss=.85,
                        probability_basis='net_no_loss')
            pd.DataFrame([legacy]).to_csv(self.root/'raw/conservative_bet_shortlist.csv',index=False)
            capture('1'*40,root=self.root,captured_at=T0)
            captured_at=T0+timedelta(minutes=1)
            summary_path=self.root/'raw/conservative_bet_summary.json'
            summary=json.loads(summary_path.read_text())
            summary['generated_at_utc']=captured_at.isoformat()
            write_json(summary_path,summary)
        selected = dict(pick(market=market), rank_probability=.55,
                        predicted_probability=.65, p_profit=.65, p_no_loss=.85)
        if basis is not None:
            selected['probability_basis'] = basis
        selected.update(frozen)
        pd.DataFrame([selected]).to_csv(self.root/'raw/conservative_bet_shortlist.csv',index=False)
        capture(SHA,root=self.root,captured_at=captured_at)
        record=verified_record('PL',final(h=1,a=1))
        write_json(self.root/'performance/verified_results.json',{'PL:90002':record})
        with patch('performance_tracking.collect_results',return_value=([record],{})):
            review(root=self.root,clock=KICK+timedelta(days=1))
        return report_check(self.root)

    def test_win_first_refund_uses_calibrated_profit_probability_and_zero_outcome(self):
        result=self.probability_basis_review('net_profit')
        self.assertAlmostEqual(result['shortlist']['brier'],.55**2)
        performance=self.root/'performance'
        # Changing both report copies must still fail against the immutable
        # probability, rather than only their mutual consistency check.
        for filename in ('shortlist_grades.csv','shortlist_run_history.csv'):
            path=performance/filename
            pd.read_csv(path).assign(predicted_probability=.85).to_csv(path,index=False)
        with self.assertRaisesRegex(ValueError,'Frozen selection probability'):
            report_check(self.root)

    def no_loss_rule_refund(self, rule):
        """Since 8 Dec 2026 the research list ranks by no-loss but its frozen rows still say net_profit."""
        result=self.probability_basis_review('net_profit', research_rule_version=rule, research_no_loss_probability=.55)
        self.assertAlmostEqual(result['shortlist']['brier'],(.55-1)**2)
        metrics=json.loads((self.root/'performance/metrics.json').read_text())
        self.assertEqual(metrics['calibration'][0]['observed_win_rate'],1.)
        grades=pd.read_csv(self.root/'performance/shortlist_grades.csv')
        self.assertEqual(grades.probability_basis.tolist(),['net_no_loss'])
        snapshot=pd.read_csv(next((self.root/'performance/snapshots').glob('*/shortlist.csv')))
        self.assertEqual(snapshot.probability_basis.tolist(),['net_profit'])  # the frozen file is untouched

    def test_first_no_loss_rule_counts_a_refund_as_a_hit(self):
        self.no_loss_rule_refund('local-research-no-loss-120-200-v1')

    def test_current_no_loss_rule_counts_a_refund_as_a_hit(self):
        self.no_loss_rule_refund('local-research-no-loss-120-150-v2')

    def test_report_check_refuses_a_no_loss_pick_graded_as_net_profit(self):
        with patch('performance_tracking.probability_event', lambda row: row.get('probability_basis') or None):
            with self.assertRaisesRegex(ValueError,'not the event the frozen probability predicts'):
                self.probability_basis_review('net_profit', research_no_loss_probability=.55,
                                              research_rule_version='local-research-no-loss-120-150-v2')

    def test_legacy_handicap_refund_preserves_no_loss_probability(self):
        result=self.probability_basis_review('net_no_loss')
        self.assertAlmostEqual(result['shortlist']['brier'],(.85-1)**2)

    def test_unspecified_legacy_handicap_refund_preserves_no_loss_probability(self):
        result=self.probability_basis_review(None)
        self.assertAlmostEqual(result['shortlist']['brier'],(.85-1)**2)

    def test_win_first_ordinary_market_uses_calibrated_not_raw_profit_probability(self):
        result=self.probability_basis_review('net_profit','Double Chance 1X')
        self.assertAlmostEqual(result['shortlist']['brier'],(.55-1)**2)

    def test_mixed_legacy_and_win_first_snapshots_reconcile_without_rewriting_history(self):
        result=self.probability_basis_review('net_profit',legacy_first=True)
        self.assertEqual(result['snapshots'],2)
        history=pd.read_csv(self.root/'performance/shortlist_run_history.csv')
        legacy=history[history.probability_basis=='net_no_loss'].iloc[0]
        current=history[history.probability_basis=='net_profit'].iloc[0]
        self.assertAlmostEqual(legacy.predicted_probability,.85)
        self.assertAlmostEqual(legacy.brier,(.85-1)**2)
        self.assertAlmostEqual(current.predicted_probability,.55)
        self.assertAlmostEqual(current.brier,.55**2)

    def test_failed_optional_capture_is_a_top_level_warning(self):
        self.reviewed()
        path = self.root/'performance/pipeline_health.json'
        health = json.loads(path.read_text())
        health['snapshot_capture_history'][-1]['experiments']['shortlist_policy_experiment'] = 'PRESENT_BUT_REJECTED'
        write_json(path, health)
        result = report_check(self.root)
        self.assertEqual(result['status'], 'VERIFIED_WITH_WARNINGS')
        self.assertTrue(any('shortlist_policy_experiment: latest snapshot PRESENT_BUT_REJECTED' in s for s in result['warnings']))

    def test_live_health_warnings_surface_quota_and_stale_active_forecasts(self):
        self.reviewed()
        path=self.root/'performance/pipeline_health.json'
        health=json.loads(path.read_text())
        health['training']={'EPL':{'odds_provider_health':{'state':'CREDITS_EXHAUSTED'}}}
        health['forecast_freshness']={'status':'OLDER_THAN_24_HOURS','upcoming_fixture_count':2}
        health['quote_audit'].update(past_kickoff_count=1,upcoming_kickoff_count=0)
        write_json(path,health)
        result=report_check(self.root)
        self.assertEqual(result['status'],'VERIFIED_WITH_WARNINGS')
        self.assertTrue(any('credentials confirmed exhausted' in x for x in result['warnings']))
        self.assertTrue(any('OLDER_THAN_24_HOURS' in x for x in result['warnings']))
        self.assertTrue(any('no remaining future kickoffs' in x for x in result['warnings']))

    def test_raw_check_never_imports_archived_sidecars(self):
        from workflow_checks import SIDECARS
        raw = self.root/'raw'
        for name in SIDECARS:
            write_json(raw/name, {})
        warnings = raw_check(self.root)['warnings']
        # Retired experiments' sidecars are no longer imported or captured.
        for name in SIDECARS:
            self.assertFalse(any(name in warning for warning in warnings), name)

    def test_provider_outage_is_visible_while_verified_cache_remains_usable(self):
        self.reviewed({'PL':'temporary provider failure'})
        data=report_check(self.root)
        self.assertEqual(data['status'],'VERIFIED_WITH_WARNINGS')
        self.assertEqual(data['shortlist']['graded'],1)
        self.assertIn('PL',data['provider_errors'])

    def test_raw_rejects_duplicate_unbound_or_invalid_forecasts(self):
        raw=self.root/'raw';path=raw/'all_leagues_predictions.csv'
        data=pd.read_csv(path)
        for frame in (pd.concat([data,data]),data.assign(p_home=float('nan')),data.assign(p_home=.95)):
            frame.to_csv(path,index=False)
            with self.assertRaises(ValueError):raw_check(self.root)
        data.to_csv(path,index=False)
        pd.DataFrame([dict(pick(),home_team='wrong fixture')]).to_csv(raw/'conservative_bet_shortlist.csv',index=False)
        with self.assertRaisesRegex(ValueError,'matching forecast'):raw_check(self.root)

    def test_raw_summary_mismatch_and_stale_sidecar(self):
        raw=self.root/'raw';summary=raw/'conservative_bet_summary.json'
        data=json.loads(summary.read_text());data['n_shortlisted']=9;write_json(summary,data)
        with self.assertRaisesRegex(ValueError,'summary'):raw_check(self.root)
        data['n_shortlisted']=1;write_json(summary,data)
        # Archived trial sidecars (PR E) are no longer checked or captured, so a stale one is ignored.
        write_json(raw/'benchmark_forward_experiment.json',{})
        self.assertEqual(raw_check(self.root)['warnings'],[])

    def test_snapshot_tampering_or_path_traversal_blocks_publication(self):
        capture(SHA,root=self.root,captured_at=T0)
        directory=self.root/'performance/snapshots'/SHA[:16]
        meta=directory/'metadata.json';original=json.loads(meta.read_text())
        invalid=copy.deepcopy(original);invalid['sha256']['../outside']='a'*64;write_json(meta,invalid)
        with self.assertRaisesRegex(ValueError,'Unexpected snapshot path'):archive_check(self.root)
        write_json(meta,original)
        (directory/'predictions.csv').write_text('changed')
        with self.assertRaisesRegex(ValueError,'integrity failure'):archive_check(self.root)

    def test_optional_tampering_is_a_warning_and_baseline_survives(self):
        capture(SHA,root=self.root,captured_at=T0)
        directory=self.root/'performance/snapshots'/SHA[:16]
        meta=json.loads((directory/'metadata.json').read_text())
        meta['sha256']['cagey_tier_shortlist.csv']='a'*64
        write_json(directory/'metadata.json',meta)
        self.assertTrue(archive_check(self.root)['warnings'])

    def test_retired_sidecar_absent_is_silent_but_tampered_copy_warns(self):
        from workflow_checks import RETIRED_SIDECARS
        capture(SHA,root=self.root,captured_at=T0)
        directory=self.root/'performance/snapshots'/SHA[:16]
        meta=json.loads((directory/'metadata.json').read_text())
        name=RETIRED_SIDECARS[0]
        meta['sha256'][name]=hashlib.sha256(b'{}').hexdigest()
        write_json(directory/'metadata.json',meta)
        self.assertEqual(archive_check(self.root)['warnings'],[])
        (directory/name).write_bytes(b'{"changed": true}')
        self.assertEqual(len(archive_check(self.root)['warnings']),1)
        (directory/name).write_bytes(b'{}')
        self.assertEqual(archive_check(self.root)['warnings'],[])

    def test_invalid_manifest_timestamp_and_count_are_rejected(self):
        capture(SHA,root=self.root,captured_at=T0)
        path=self.root/'performance/snapshots'/SHA[:16]/'metadata.json'
        original=json.loads(path.read_text())
        for field,value in [('n_all_forecasts',99),('generated_at_utc',(T0+timedelta(days=1)).isoformat()),('git_commit_sha','not-a-sha')]:
            data={**original,field:value};write_json(path,data)
            with self.assertRaises(ValueError):archive_check(self.root)
        write_json(path,original)

    def test_wrong_report_totals_outcomes_prices_or_provenance_are_rejected(self):
        self.reviewed();performance=self.root/'performance'
        metrics=performance/'metrics.json';original=json.loads(metrics.read_text())
        wrong=copy.deepcopy(original);wrong['shortlist']['wins']=9;write_json(metrics,wrong)
        with self.assertRaisesRegex(ValueError,'Shortlist wins'):report_check(self.root)
        write_json(metrics,original)
        grades=performance/'shortlist_grades.csv';data=pd.read_csv(grades)
        for field,value in [('offered_decimal_odds',9),('final_score','0-5'),('selection_tier','PROVISIONAL'),('snapshot_commit','0'*40),('unit_profit',7)]:
            data.assign(**{field:value}).to_csv(grades,index=False)
            with self.assertRaises(ValueError):report_check(self.root)
        data.to_csv(grades,index=False)
        self.assertEqual(report_check(self.root)['status'],'VERIFIED')

    def test_headline_and_fixture_view_must_reconcile_with_the_graded_selections(self):
        self.reviewed();performance=self.root/'performance'
        metrics=performance/'metrics.json';original=json.loads(metrics.read_text())
        self.assertEqual(original['headline']['per_fixture']['return']['n'],1)
        for scope,measure,field,value,message in [('per_fixture','return','mean',0.9,'Headline per_fixture return'),
                ('per_pick','return','n',5,'Headline per_pick return count'),('per_pick','clv','mean',0.1,'Headline per_pick clv')]:
            wrong=copy.deepcopy(original);wrong['headline'][scope][measure][field]=value;write_json(metrics,wrong)
            with self.assertRaisesRegex(ValueError,message):report_check(self.root)
        wrong=copy.deepcopy(original);wrong['headline']['fixtures_with_picks']=4;write_json(metrics,wrong)
        with self.assertRaisesRegex(ValueError,'Headline pick or fixture count'):report_check(self.root)
        write_json(metrics,original)
        view=performance/'fixture_grades.csv';rows=pd.read_csv(view)
        for field,value,message in [('mean_unit_profit',0.9,'Fixture view return'),('picks',3,'Fixture view pick counts'),
                ('fixture_key','other','Fixture view differs'),('mean_clv',0.2,'Fixture view CLV')]:
            rows.assign(**{field:value}).to_csv(view,index=False)
            with self.assertRaisesRegex(ValueError,message):report_check(self.root)
        rows.to_csv(view,index=False)
        self.assertEqual(report_check(self.root)['status'],'VERIFIED')
        # A report written before the headline existed carries none and still verifies.
        legacy=copy.deepcopy(original);del legacy['headline'];write_json(metrics,legacy);view.unlink()
        self.assertEqual(report_check(self.root)['status'],'VERIFIED')
        # A returns-only headline (closing quotes unreadable at the review) is checked without them.
        partial=copy.deepcopy(original);partial['headline']['clv_available']=False;write_json(metrics,partial)
        rows.to_csv(view,index=False)
        with patch('clv_report.load_closes',side_effect=AssertionError('not read')):
            self.assertEqual(report_check(self.root)['status'],'VERIFIED')

    def test_missing_verified_source_and_broken_workbook_are_rejected(self):
        self.reviewed()
        cache=self.root/'performance/verified_results.json';data=cache.read_text();write_json(cache,{})
        with self.assertRaisesRegex(ValueError,'verified cache'):report_check(self.root)
        cache.write_text(data)
        (self.root/'readable/football_performance_report.xlsx').write_bytes(b'broken workbook')
        with self.assertRaises(Exception):report_check(self.root)

    def test_unfinished_cached_result_cannot_be_graded(self):
        self.reviewed()
        path=self.root/'performance/verified_results.json'
        data=json.loads(path.read_text());data['PL:90002']['source_status']='SCHEDULED';write_json(path,data)
        with self.assertRaisesRegex(ValueError,'not verified finished'):report_check(self.root)

    def test_workbook_cached_metrics_must_match_verified_report(self):
        from zipfile import ZipFile
        self.reviewed()
        path=self.root/'readable/football_performance_report.xlsx'
        from excel_book import read_workbook
        cell=read_workbook(path)['names']['master_graded'].split('!')[1].replace('$','')
        with ZipFile(path) as z:parts={name:z.read(name) for name in z.namelist()}
        text=parts['xl/worksheets/sheet1.xml'].decode()
        import re
        text,count=re.subn(rf'(<c r="{cell}"[^>]*><v>)[^<]+',r'\g<1>99',text)
        self.assertEqual(count,1)
        parts['xl/worksheets/sheet1.xml']=text.encode()
        with ZipFile(path,'w') as z:
            for name,data in parts.items():z.writestr(name,data)
        with self.assertRaisesRegex(ValueError,'Workbook Master graded'):report_check(self.root)

    def test_code_only_push_skips_capture_and_initial_data_push_is_supported(self):
        repo=Path(self.tmp.name)/'repo';repo.mkdir()
        def git(*args):
            return subprocess.run(['git','-C',str(repo),*args],check=True,text=True,capture_output=True,stdin=subprocess.DEVNULL).stdout.strip()
        git('init');git('config','user.name','CI Test');git('config','user.email','ci@example.com')
        (repo/'code.py').write_text('pass\n');git('add','.');git('commit','-m','initial code')
        before=git('rev-parse','HEAD')
        (repo/'code.py').write_text('x=1\n');git('add','.');git('commit','-m','code only');sha=git('rev-parse','HEAD')
        self.assertFalse(changed_forecasts(repo,before,sha))
        self.assertFalse(capture_event(repo,self.root,'push',sha,before))
        raw=repo/'football_output_v2/raw';raw.mkdir(parents=True)
        (raw/'goal_blend_experiment.json').write_text('{}');git('add','.');git('commit','-m','retired sidecar')
        retired=git('rev-parse','HEAD')
        self.assertFalse(changed_forecasts(repo,sha,retired))
        sha=retired
        # The archived trials' sidecars are retired too (PR E).
        (raw/'benchmark_forward_experiment.json').write_text('{}');git('add','.');git('commit','-m','archived sidecar')
        archived=git('rev-parse','HEAD')
        self.assertFalse(changed_forecasts(repo,sha,archived))
        sha=archived
        (raw/'conservative_bet_summary.json').write_text('{}');git('add','.');git('commit','-m','forecast')
        newest=git('rev-parse','HEAD')
        self.assertTrue(changed_forecasts(repo,sha,newest))
        self.assertTrue(changed_forecasts(repo,'0'*40,newest))
        with self.assertRaisesRegex(ValueError,'checkout differs'):changed_forecasts(repo,sha,sha)

    def test_unsupported_capture_event_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'explicit manual'):capture_event(REPO,self.root,'schedule',SHA)

    def test_coverage_missing_module_or_regression_fails(self):
        data={'totals':{'percent_covered':80},'files':{k:{'summary':{'percent_covered':100}} for k in COVERAGE_FLOORS}}
        path=Path(self.tmp.name)/'coverage.json';write_json(path,data)
        self.assertEqual(coverage_check(path)['overall_percent'],80)
        del data['files']['match_scores.py'];write_json(path,data)
        with self.assertRaisesRegex(ValueError,'Missing coverage'):coverage_check(path)
        data['files']['match_scores.py']={'summary':{'percent_covered':10}};write_json(path,data)
        with self.assertRaisesRegex(ValueError,'coverage below'):coverage_check(path)

    def test_smoke_compiles_all_python_and_checks_all_cli_help(self):
        result=smoke(REPO)
        self.assertGreaterEqual(result['python_modules_compiled'],35)
        self.assertEqual(result['cli_help_checked'],len(__import__('workflow_checks').CLI_FILES))

    def test_workflow_matrix_permissions_triggers_and_failure_artifacts(self):
        workflows=REPO/'.github/workflows'
        ci=yaml.load((workflows/'pipeline-self-test.yml').read_text(),Loader=yaml.BaseLoader)
        review_workflow=yaml.load((workflows/'forward-performance.yml').read_text(),Loader=yaml.BaseLoader)
        matrix=ci['jobs']['self-test']['strategy']['matrix']
        self.assertEqual(set(matrix['os']),{'ubuntu-latest','windows-latest'})
        self.assertEqual(matrix['python'],['3.14'])
        self.assertEqual(matrix['part'],['suite','slow'])
        self.assertNotIn('exclude',matrix)
        self.assertEqual(ci['jobs']['self-test']['timeout-minutes'],'90')
        steps={s.get('name'):s for s in ci['jobs']['self-test']['steps']}
        # Each system runs the suite once, split in two parallel jobs (14 Dec 2026): every test but the slow
        # real-data replays, and those replays; together they are the whole suite, each under coverage.
        suite,slow=steps['Run the offline suite except the slow replays'],steps['Run the slow real-data replays']
        self.assertEqual((suite['if'],slow['if']),("matrix.part == 'suite'","matrix.part == 'slow'"))
        self.assertIn('-m "not slow"',suite['run'])
        self.assertIn('-m slow',slow['run'])
        full=[s for s in steps.values() if s.get('run','').rstrip().endswith(' tests')]
        self.assertEqual(full,[suite,slow])  # no other step runs the whole tests folder
        for step in (suite,slow):
            self.assertIn('--cov ',step['run'])
            self.assertIn('--cov-fail-under=0',step['run'])  # each share alone; the floors apply to the combination
        # The conventional pytest entry point is a smoke of a few files, not a second pass over the suite.
        smoke_run=steps['Verify conventional pytest entry point']['run']
        self.assertEqual(len([w for w in smoke_run.split() if w.startswith('tests/')]),3)
        # The floors are enforced once per system, on both jobs' coverage combined.
        coverage=ci['jobs']['coverage']
        self.assertEqual((coverage['needs'],coverage['if']),('self-test','${{ !cancelled() }}'))
        self.assertEqual(set(coverage['strategy']['matrix']['os']),{'ubuntu-latest','windows-latest'})
        combine=next(s['run'] for s in coverage['steps'] if 'coverage combine' in s.get('run',''))
        for part in ('suite.coverage','slow.coverage','workflow_checks.py coverage'):
            self.assertIn(part,combine)
        # Every other workflow sets up the production Python, 3.14.
        for path in sorted(workflows.glob('*.yml')):
            if path.name=='pipeline-self-test.yml':
                continue
            jobs=yaml.load(path.read_text(encoding='utf-8'),Loader=yaml.BaseLoader)['jobs'].values()
            setups=[s for job in jobs for s in job.get('steps',[]) if str(s.get('uses','')).startswith('actions/setup-python@')]
            self.assertTrue(setups,path.name)
            self.assertEqual({s['with']['python-version'] for s in setups},{'3.14'},path.name)
        self.assertEqual(ci['permissions']['contents'],'read')
        self.assertEqual(review_workflow['permissions']['contents'],'write')
        paths=review_workflow['on']['push']['paths']
        self.assertIn('shortlist_replay.py',paths)
        # Retired experiments (archive/) no longer trigger the forward review.
        self.assertNotIn('football_output_v2/raw/goal_blend_experiment.json',paths)
        self.assertNotIn('football_output_v2/raw/benchmark_forward_experiment.json',paths)
        self.assertNotIn('football_output_v2/raw/totals_anchor_experiment.json',paths)
        self.assertEqual(review_workflow['concurrency']['cancel-in-progress'],'false')
        for workflow in (ci,review_workflow):
            steps=next(iter(workflow['jobs'].values()))['steps']
            uploads=[s for s in steps if str(s.get('uses','')).startswith('actions/upload-artifact@')]
            self.assertEqual(uploads[0]['if'],'always()')
        text=(workflows/'forward-performance.yml').read_text()
        self.assertIn('--validate-reports',text)
        self.assertIn('--api-key-source environment',text)

class ShortlistReplayDifferenceTest(unittest.TestCase):
    def test_names_row_counts_and_the_first_differing_cells(self):
        from shortlist_replay import difference
        self.assertEqual(difference([{'a': 1, 'b': 'x'}], [{'a': 1.0, 'b': 'y'}]), "row 0 b: written 'x' | replay 'y'")
        self.assertEqual(difference([{'a': 1}], [{'a': 1}, {'a': 2}]), '1 rows written, 2 in the replay')
        many = difference([{'a': i} for i in range(8)], [{'a': i + 1} for i in range(8)], limit=2)
        self.assertTrue(many.endswith('... 6 more differing cells'))
        self.assertEqual(difference([{'a': 1}], [{'a': 1 + 1e-12}]), 'no differing cell found')

class FixtureIdAsTextTest(unittest.TestCase):
    """24 Nov 2026: all-digit provider fixture IDs read back from CSV as integers, while the replay held them as text,
    so the raw check failed every live run whose shortlist had only numeric IDs."""
    def test_written_numeric_ids_match_a_text_replay(self):
        import io
        import pandas as pd
        from shortlist_replay import READ_IDS_AS_TEXT, clean, equivalent
        replay = pd.DataFrame({'fixture_id': ['1639986885', '1639986826'], 'price': [1.32, 1.37]})
        text = io.StringIO(); replay.to_csv(text, index=False)
        for written in (pd.read_csv(io.StringIO(text.getvalue())),
                        pd.read_csv(io.StringIO(text.getvalue()), dtype=READ_IDS_AS_TEXT)):
            self.assertTrue(equivalent(clean(written), clean(replay)))
        numeric_replay = pd.DataFrame({'fixture_id': [1639986885, None], 'price': [1.32, 1.37]})  # float beside a blank
        self.assertEqual([r['fixture_id'] for r in clean(numeric_replay)], ['1639986885', None])
        hex_ids = pd.DataFrame({'fixture_id': ['50b80f3ebd38bf63663b11ae0afc575b']})
        self.assertEqual(clean(hex_ids), [{'fixture_id': '50b80f3ebd38bf63663b11ae0afc575b'}])
        self.assertFalse(equivalent(clean(pd.DataFrame({'fixture_id': ['1639986885']})),
                                    clean(pd.DataFrame({'fixture_id': ['1639986886']}))))
