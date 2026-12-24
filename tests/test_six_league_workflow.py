"""One offline six-league run through the live trials, capture and verified review."""
from offline_test_case import OfflineQuotePolicyTestCase
import copy
from datetime import timedelta
from functools import partial
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from football_value_pipeline_v2_standalone import LEAGUES,main
from conservative_bet_filter import build_conservative_shortlist
from format_football_output import main as format_main
from performance_tracking import capture,review,verified_record,write_json
from test_conservative_bet_filter import fixture,NOW
from test_price_edge_shortlist import ah_pair
from test_graded_candidates import sample_report
from forecast_fixtures import history,tuning,ToyModel
from workflow_checks import raw_check,report_check
import finals
import league_registry
import league_shortlists


class SixLeagueWorkflowTests(OfflineQuotePolicyTestCase):
    def test_all_leagues_both_experiments_readable_outputs_and_forward_grading(self):
        import team_research
        fixed = partial(team_research.enrich, clock=lambda: NOW)
        self.addCleanup(patch.stopall)
        patch('team_research.enrich', side_effect=fixed).start()
        keys=list(LEAGUES);frames={};records=[]
        for i,key in enumerate(keys):
            cfg=LEAGUES[key];row=fixture(i,kickoff=NOW+timedelta(days=1))
            row.update(lambda_home=1.8, lambda_away=.5, p_under_3_5=.99, raw_p_under_3_5=.98, league=cfg.name,odds_event_id='event'+str(i),fixture_id='event'+str(i),
                       home_training_matches=12, away_training_matches=12, market_best_over_1_5_last_update_utc=NOW.isoformat())
            row.update(best_home_bookmaker='Pinnacle',best_away_bookmaker='Pinnacle',best_over_1_5_bookmaker='Pinnacle')
            # Current researched shortlist allows below-fair prices; actual offers stay within the new upper bound.
            stamp=(NOW-timedelta(minutes=1)).isoformat()
            row['price_edge_quotes']=json.dumps([
                {'bookmaker':'Pinnacle','market':'h2h','market_key':'h2h','point':None,'last_update_utc':stamp,
                 'prices':{'home':1.9,'draw':3.5,'away':4.4}}])
            # A Pinnacle Asian handicap pair: since 14 Dec 2026 the lists and the master take Asian handicap lines only.
            row['asian_handicap_offers']=json.dumps(ah_pair(0.5,1.30,3.6,stamp=stamp,key='spreads'))
            frames[key]=pd.DataFrame([row])
            match={'id':i+1,'status':'FINISHED','utcDate':row['kickoff_utc'],
                'homeTeam':{'name':row['home_team']},'awayTeam':{'name':row['away_team']},
                'score':{'duration':'REGULAR','fullTime':{'home':2,'away':1}}}
            record = verified_record(cfg.football_data_org_code,match)
            if key == 'UEL':
                # Europa's collector emits corroborated feed results and opaque
                # hashed IDs, rather than football-data.org integer IDs.
                record.update(source='Cornerflick + Fixture Download', match_id='e'+str(i).zfill(19))
            records.append(record)
        def run_league(self,key,*args,**kwargs):
            return frames[key],{'training_end':'2026-10-08','training_matches':1000},{}
        reliability=sample_report()
        for market in reliability['markets'].values():
            for group in market['high_confidence'].values():group['status']='PASSED'
        def keys_from_test_file(*args,**kwargs):os.environ['THE_ODDS_API_KEY']='offline-fake-key'
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'football_output_v2';raw=root/'raw'
            with patch.dict(os.environ,{},clear=True),patch('requests.sessions.Session.request',side_effect=AssertionError('Live network disabled')),patch('api_key_config.load_api_keys',side_effect=keys_from_test_file),patch(
                'football_value_pipeline_v2_standalone.FootballValuePipelineV2.run_league',new=run_league),patch(
                'football_value_pipeline_v2_standalone.FootballValuePipelineV2.backtest_league',return_value=(pd.DataFrame(),pd.DataFrame(),{},pd.DataFrame())),patch(
                'goal_market_validation.evaluate_market_history',side_effect=lambda historical, league: {**copy.deepcopy(reliability), 'league': league}),patch(
                'conservative_bet_filter.build_conservative_shortlist',side_effect=partial(build_conservative_shortlist,as_of=NOW)),patch(
                'football_value_pipeline_v2_standalone.FootballValuePipelineV2._history_for_league',return_value=history()),patch(
                'dc_decay_validation.tune_half_life',side_effect=lambda *args,**kwargs:tuning()),patch(
                'football_value_pipeline_v2_standalone.DixonColesModel',ToyModel),patch(
                'europa_training.load',return_value=history(),
                side_effect=ValueError('coverage incomplete') if getattr(self, '_uel_unavailable', False) else None):
                requested_keys = list(keys)
                if getattr(self, '_uel_unavailable', False):
                    keys.remove('UEL')
                finals_now = getattr(self, '_finals', ())
                for key in finals_now:  # FotMob's stored list calls this match the final (invented)
                    path = Path(tmp)/'fotmob_collector/data/checkpoints'/f'league_{key}_2026-2027.json'
                    path.parent.mkdir(parents=True, exist_ok=True)
                    row = frames[key].iloc[0]
                    path.write_text(json.dumps({'fixture_list': [{'kickoff_utc': row.kickoff_utc, 'round': 'final',
                        'home_team': row.away_team, 'away_team': row.home_team}]}))
                outcome_path = Path(tmp)/'outcome.json'
                with patch('finals.ROOT', Path(tmp)):
                    self.assertEqual(main(['--no-research-free-sources', '--leagues',*requested_keys,'--out-dir',str(raw),'--tune-half-life',
                                           '--run-outcome-out',str(outcome_path)]),0)
                self.assertEqual(raw_check(root)['forecasts'],len(keys))
                picks = pd.read_csv(raw/'conservative_bet_shortlist.csv')
                self.assertNotIn('Under 3.5', picks.market.tolist())
                self.assertNotIn('Both Teams to Score - Yes', picks.market.tolist())
                self.assertTrue(pd.read_csv(raw/'all_leagues_predictions.csv').p_under_3_5.eq(.99).all())
                summary = json.loads((raw/'conservative_bet_summary.json').read_text())
                self.assertEqual(summary['selection_policy_version'], '48h-ah-price-edge-cagey-v28')
                self.assertTrue(summary['cagey_correction_enabled'] and summary['cagey_tier_enabled'])
                # Asian handicap only since 14 Dec 2026: both lists nominate Asian handicap lines only.
                self.assertTrue(summary['eligible_markets'])
                self.assertTrue(all(m.startswith('Asian Handicap ') for m in summary['eligible_markets']))
                for excluded in ('Home win', 'Away win', 'Double Chance 1X', 'Double Chance X2', 'Draw',
                                 'Double Chance 12', 'Over 1.5'):
                    self.assertNotIn(excluded,summary['eligible_markets'])
                # Phase 12 A4 (8 Dec 2026), with the odds capped at 1.50 since 20 Dec 2026
                self.assertEqual(summary.get('value_rule'), 'local-research-no-loss-120-150-v2')
                # The pipeline writes the master shortlist beside the other lists and records it in the summary.
                # Since 28 Nov 2026 (live "previous") the live master_shortlist.csv is the previous master (rule
                # master-new-fill-rule-v4; every nominated offer, its picks SHORTLISTED, one per match, at most 15),
                # the only master list: no shadow file of any kind. Since 14 Dec 2026 on Asian handicap lines only
                # (version master-asian-handicap-only-v1-live-v20; the market ratio of 7-14 Dec 2026 is retired).
                live = pd.read_csv(raw/'master_shortlist.csv')
                import master_shortlist
                self.assertEqual(summary['master_shortlist']['version'], master_shortlist.VERSION_AH_LIVE)
                self.assertEqual(summary['master_shortlist']['rule'], 'master-new-fill-rule-v4')
                self.assertNotIn('market_ratio', summary['master_shortlist'])
                self.assertIn('asian_handicap_only', summary['master_shortlist'])
                self.assertTrue(live.new_master_version.eq(master_shortlist.VERSION_AH_LIVE).all())
                picks_live = live.loc[live.new_master_decision.eq('SHORTLISTED')]
                self.assertTrue(picks_live.market.str.startswith('Asian Handicap ').all())
                self.assertEqual(len(picks_live), summary['master_shortlist']['ranked_fixtures'])
                self.assertEqual(len(picks_live[['league','home_team','away_team','kickoff_utc']].drop_duplicates()),
                                 len(picks_live))
                self.assertEqual(json.loads((raw/'master_shortlist_summary.json').read_text()),
                                 summary['master_shortlist'])
                # A negative edge and missing optional research do not block nominations.
                # Leagues their release gate keeps out of the lists (league_shortlists.py) give no master pick.
                listed = [k for k in keys if league_registry.get(k).name not in league_shortlists.configured()
                          and k not in finals_now]
                # A final stays out of every list, its forecast does not, and the run page says why (finals.py).
                names = {league_registry.get(k).name for k in finals_now}
                self.assertEqual({f['league'] for f in summary.get('finals_left_out') or []}, names)
                self.assertEqual(summary['n_fixtures'], len(keys))
                note = json.loads(outcome_path.read_text()).get('finals_note')
                self.assertEqual(bool(note), bool(names))
                forecasts = pd.read_csv(raw/'all_leagues_predictions.csv')
                self.assertTrue(names <= set(forecasts.league))
                for name in ('conservative_bet_shortlist', 'conservative_bet_rejections', 'cagey_tier_shortlist',
                             'master_shortlist', 'lucky_picks', 'price_edge_tagged_candidates', 'asian_handicap_best_per_match'):
                    if (raw/f'{name}.csv').exists():
                        rows = pd.read_csv(raw/f'{name}.csv')
                        self.assertFalse(names & set(rows.get('league', [])), name)
                for key in finals_now:
                    row = frames[key].iloc[0]
                    self.assertIn(f'{row.home_team} v {row.away_team} ({finals.FINALS[key]}, kickoff ', note)
                # Since 15 Dec 2026 research may fill a slot only where the market no-loss on that line is at least
                # the floor (master_shortlist_config.json research_fill): a match whose research nominations are all
                # below it gets no pick, so every listed league gives a pick or such an empty slot.
                import master_reconciliation as mr
                key = ['league', 'home_team', 'away_team', 'kickoff_utc']
                refused = live.loc[live.new_master_reason.eq(mr.RESEARCH_FILL_REASON)]
                emptied = (refused[key].drop_duplicates().merge(picks_live[key].drop_duplicates(), how='left',
                                                                indicator=True).query('_merge == "left_only"'))
                self.assertEqual(len(picks_live) + len(emptied), min(15, len(listed)))
                self.assertEqual(summary['master_shortlist']['research_fill']['refused_offers'], len(refused))
                self.assertTrue(live[mr.RESEARCH_FILL_COLUMN].eq(0.75).all())
                self.assertFalse(set(picks_live.league) & set(league_shortlists.configured()))
                for shadow in ('master_shortlist_new.csv', 'master_shortlist_strong.csv'):
                    self.assertFalse((raw/shadow).exists())
                self.assertFalse((raw/'master_shortlist_old.csv').exists())
                self.assertNotIn('master_shortlist_old', summary)
                self.assertNotIn('Over 1.5', summary['eligible_markets'])
                self.assertEqual(set(picks.market),{'Asian Handicap Home +0.50'})
                self.assertEqual(set(picks.bookmaker),{'Pinnacle'})
                self.assertIn('Asian Handicap Home +0.00', summary['eligible_markets'])
                self.assertEqual(format_main(['--root-dir',str(root)]),0)
                for key in finals_now:
                    text = (root/f'readable/{key}_report.md').read_text(encoding='utf-8')
                    self.assertIn('Left out of every list: ', text)
                    self.assertIn(frames[key].iloc[0].home_team, text)
                readable = pd.read_csv(root/'readable/conservative_bet_shortlist_readable.csv')
                self.assertNotIn('Under 3.5', readable.to_string(index=False))
                self.assertTrue(capture('f'*40,root=root,captured_at=NOW+timedelta(minutes=1)))
                write_json(root/'performance/verified_results.json',{str(r['match_id']):r for r in records})
                with patch('performance_tracking.collect_results',return_value=(records,{})):
                    review(root=root,clock=NOW+timedelta(days=2))
                data=report_check(root)
                # v27 tracking: tagged candidates captured; picks graded (no closing quotes offline).
                tracking=json.loads((root/'performance/price_edge_v27/summary.json').read_text())
                snapshot=next((root/'performance/snapshots').glob('*/price_edge_tagged_candidates.csv'))
                tagged_rows=pd.read_csv(snapshot)
            self.assertEqual(data['status'],'VERIFIED_WITH_WARNINGS')
            self.assertIn('UCL training/source health: DOWNLOAD_NOT_VERIFIED',data['warnings'])
            # v27 has no cap: every toy fixture with a qualifying price gets one pick (excluded leagues: none).
            self.assertEqual(len(picks),len(listed))
            self.assertEqual(picks.selection_tier.unique().tolist(),['STRICT'])
            self.assertEqual(tracking['frozen_picks'],len(listed))
            self.assertIsNone(tracking['price_alarm']['lists']['value']['last_check'])
            self.assertTrue(tagged_rows.high_draw.all())  # Pinnacle draw 27.6%
            self.assertGreater(tracking['tagged_candidates']['frozen'],0)
            # Leagues without a verified-results source (Super Lig) stay ungraded.
            settled = [k for k in listed if LEAGUES[k].football_data_org_code]
            self.assertEqual(data['shortlist']['graded'],len(settled))
            self.assertEqual(len(data['training_end_dates']),len(keys))
            # Retired experiments (archive/) are no longer generated, captured or reviewed.
            # The benchmark-forward and totals-anchor trials joined them in PR E.
            for name in ('goal_blend_experiment','market_led_experiment','recency_experiment','filter_sensitivity_experiment',
                         'shortlist_weight_experiment','shortlist_policy_experiment','model_reliability_experiment',
                         'benchmark_forward_experiment','totals_anchor_experiment'):
                self.assertNotIn(name,data['experiments'])
                self.assertEqual([p for p in root.rglob(name+'.json')],[])
                self.assertFalse((root/'performance'/name).exists())
            self.assertEqual(data['pipeline_health']['experiment_capture_counts'],{})
            self.assertTrue((root/'readable/football_performance_report.xlsx').exists())




    def test_finals_stay_out_of_every_list_and_keep_their_forecasts(self):
        self._finals = ('UCL', 'UEL', 'Championship')
        self.test_all_leagues_both_experiments_readable_outputs_and_forward_grading()

    def test_unverified_europa_does_not_block_other_leagues_or_experiments(self):
        self._uel_unavailable = True
        self.test_all_leagues_both_experiments_readable_outputs_and_forward_grading()
