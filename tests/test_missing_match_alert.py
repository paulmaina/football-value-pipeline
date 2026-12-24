"""A listed match with no forecast is emailed (Paul, 22 Dec 2026; docs/plan.md Decisions, "Missing-match alert").

Every Sporting league match was dropped from 23 Nov to 22 Dec 2026 because the odds board spells the club "Sporting
CP"; only the league's diagnostics file said so. Now a run that drops a match for an unknown team name publishes the
rest and then ends red, before kickoff, and the daily review does the same for a match on Pinnacle's board that kicked
off with no archived forecast, whatever the cause.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

from offline_test_case import OfflineQuotePolicyTestCase
import csv
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import pandas as pd
import yaml

import football_value_pipeline_v2_standalone as pipeline
import line_history
import odds_api_usage
import pipeline_health as ph
import publish_scheduled_forecasts as publisher

REPO = Path(__file__).resolve().parents[1]
CLOCK = datetime(2026, 12, 13, 8, tzinfo=timezone.utc)
DROPPED = {'home_team': 'Sporting CP', 'away_team': 'Estoril', 'kickoff_utc': '2026-12-22T20:45:00+00:00',
           'unresolved': ['home'], 'home_best_score': 72.0, 'away_best_score': 100.0}


class ForecastRunTests(OfflineQuotePolicyTestCase):
    def outcome(self, frame, dropped):
        """The run outcome main() writes when the only league returns `frame` and dropped `dropped`."""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'outcome.json'
            diagnostics = {'training_end': '2026-09-20', 'training_matches': 1000,
                           'excluded_unresolved_team_fixtures': dropped}
            with mock.patch.dict(os.environ), mock.patch.object(
                    pipeline.FootballValuePipelineV2, 'run_league', return_value=(frame, diagnostics, {})):
                code = pipeline.main(['--no-research-free-sources', '--leagues', 'PrimeiraLiga',
                                      '--no-legacy-comparison', '--out-dir', str(Path(tmp)/'raw'),
                                      '--run-outcome-out', str(out)])
            return code, json.loads(out.read_text(encoding='utf-8'))

    def test_a_dropped_match_reaches_the_run_outcome_beside_the_other_forecasts(self):
        from test_conservative_bet_filter import fixture
        code, got = self.outcome(pd.DataFrame([fixture()]), [DROPPED])
        self.assertEqual((code, got['status']), (0, odds_api_usage.FORECASTS_PRODUCED))
        self.assertTrue(got['missing_match_warning'].startswith(
            'MATCH WITHOUT A FORECAST: Sporting CP v Estoril (Primeira Liga, kickoff 2026-12-22T20:45:00+00:00; name '
            'not recognised: Sporting CP).'), got['missing_match_warning'])
        code, got = self.outcome(pd.DataFrame([fixture()]), [])
        self.assertEqual((code, 'missing_match_warning' in got), (0, False))

    def test_it_is_reported_when_it_was_the_only_match(self):
        code, got = self.outcome(pd.DataFrame(), [DROPPED])
        self.assertEqual((code, got['status']), (0, odds_api_usage.NO_FIXTURES))
        self.assertIn('Sporting CP v Estoril', got['missing_match_warning'])

    def test_the_run_summary_opens_with_it_and_the_workflow_is_told_after_publishing(self):
        text = pipeline.missing_matches([{'league': 'Primeira Liga', **DROPPED}])['missing_match_warning']
        outcome = {'status': odds_api_usage.FORECASTS_PRODUCED, 'message': '12 forecasts produced',
                   'missing_match_warning': text}
        written, out = [], io.StringIO()
        with mock.patch.object(odds_api_usage, 'write_step_summary', written.append), redirect_stdout(out):
            publisher.report(outcome, publisher.usage_record(outcome, 0))
        self.assertTrue(written[0].startswith('## ⚠️ MATCH WITHOUT A FORECAST'))
        self.assertIn('::warning title=Match without a forecast::MATCH WITHOUT A FORECAST', out.getvalue())
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'out'
            with mock.patch.dict(os.environ, {'GITHUB_OUTPUT': str(output)}):
                for result in (outcome, {}):
                    with mock.patch.object(publisher, 'publish', return_value=result):
                        self.assertEqual(publisher.main([]), 0)  # the publisher itself still succeeds
            self.assertEqual(output.read_text(encoding='utf-8').splitlines(),
                             ['run_fault=false', 'missing_match=true', f'missing_match_warning={text}', 'stale_fit=false',
                              'run_fault=false', 'missing_match=false', 'stale_fit=false'])

    def test_the_workflow_fails_only_after_publishing_and_starting_the_line_history(self):
        flow = yaml.load((REPO/'.github/workflows/scheduled-forecasts.yml').read_text(encoding='utf-8'),
                         Loader=yaml.BaseLoader)
        steps = flow['jobs']['collect']['steps']
        names = [s.get('name') for s in steps]
        fail = names.index('Fail the run when a listed match got no forecast')
        self.assertGreater(fail, names.index('Generate, capture, grade and publish on latest main'))
        self.assertGreater(fail, names.index('Start the line history when a window is near'))
        self.assertEqual(steps[fail]['if'], "steps.publish.outputs.missing_match == 'true'")
        self.assertIn('exit 1', steps[fail]['run'])


class ReviewTests(unittest.TestCase):
    def missed(self, board, forecast, clock=CLOCK):
        """missed_matches over board matches (home, away, kickoff, hours before kickoff last recorded)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'football_output_v2'
            for n, (home, away, kickoff, event, before) in enumerate(board):
                seen = kickoff - timedelta(hours=before, seconds=n)
                row = {'fixture_key': line_history.fixture_key('Primeira Liga', home, away, line_history.iso(kickoff)),
                       'league_key': 'PrimeiraLiga', 'kickoff_utc': line_history.iso(kickoff),
                       'provider_event_id': event, 'home_team': home, 'away_team': away, 'market': '1X2',
                       'status': line_history.QUOTED, 'home': 2.0, 'draw': 3.4, 'away': 3.9,
                       'fetched_at_utc': line_history.iso(seen)}
                path = line_history.snapshot_path(root/'line_history', seen)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(line_history.gzip_csv([row], line_history.COLUMNS))
            if forecast is not None:
                grades = root/'performance/prediction_grades.csv'
                grades.parent.mkdir(parents=True, exist_ok=True)
                with grades.open('w', encoding='utf-8', newline='') as handle:
                    writer = csv.writer(handle)
                    writer.writerows([['fixture_key'], *[[key] for key in forecast]])
            return ph.missed_matches(root, clock)

    def test_a_board_match_that_kicked_off_without_a_forecast_is_listed_and_emailed(self):
        kick = datetime(2026, 12, 12, 20, 30, tzinfo=timezone.utc)
        porto = ('Porto', 'Braga', kick, '1', 2)
        gil = ('Gil Vicente', 'Sporting CP', kick, '2', 2)
        later = ('Benfica', 'Estoril', CLOCK + timedelta(hours=3), '3', 5)  # not kicked off yet
        # Forecast under the older feed's spelling: the same key, so it counts.
        forecast = [line_history.fixture_key('Primeira Liga', 'FC Porto', 'Braga', line_history.iso(kick))]
        got = self.missed([porto, gil, later], forecast)
        self.assertEqual((got['status'], got['alert'], got['board_matches']), (ph.MISSED, True, 2))
        self.assertIn('1 of 2 matches', got['message'])
        self.assertIn('Gil Vicente v Sporting CP (Primeira Liga, 12 Dec 20:30 UTC)', got['message'])
        self.assertEqual(ph.alerts({'missed_matches': got}), [f"{ph.MISSED}: {got['message']}"])
        both = [*forecast, line_history.fixture_key('Primeira Liga', 'Gil Vicente', 'Sporting Lisbon',
                                                    line_history.iso(kick))]
        got = self.missed([porto, gil, later], both)
        self.assertEqual((got['status'], got['alert'], ph.alerts({'missed_matches': got})), ('OK', False, []))

    def test_an_older_one_stays_listed_without_another_email(self):
        kick = CLOCK - timedelta(hours=49)  # no review that sends email is recorded here (tests/test_review_look_back.py)
        got = self.missed([('Gil Vicente', 'Sporting CP', kick, '2', 2)], ['another match'])
        self.assertEqual((got['status'], got['alert'], len(got['missed'])), (ph.MISSED, False, 1))
        got = self.missed([('Gil Vicente', 'Sporting CP', CLOCK - timedelta(days=8), '2', 2)], ['another match'])
        self.assertEqual((got['status'], got['missed']), ('NOT_COMPUTED', []))

    def test_a_match_moved_to_a_later_day_is_not_missed(self):
        old = CLOCK - timedelta(hours=10)
        got = self.missed([('Estoril', 'Maritimo', old, '7', 30),
                           ('Estoril', 'Maritimo', CLOCK + timedelta(days=9), '7', 240),
                           ('Porto', 'Braga', old, '8', 2)],
                          [line_history.fixture_key('Primeira Liga', 'Porto', 'Braga', line_history.iso(old))])
        self.assertEqual((got['status'], got['board_matches']), ('OK', 1))

    def test_nothing_to_compare_is_never_an_alert(self):
        kick = CLOCK - timedelta(hours=5)
        self.assertFalse(self.missed([], ['a match'])['alert'])
        self.assertFalse(self.missed([('Porto', 'Braga', kick, '1', 2)], None)['alert'])
        self.assertEqual(ph.alerts({}), [])


if __name__ == '__main__':
    unittest.main()
