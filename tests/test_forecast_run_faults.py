"""A forecast run says out loud when no match has a price, when the older research model rated a match and when a key is
missing (Paul, 24 Dec 2026; docs/plan.md Decisions, "The forecast run warns"): a line at the top of the run summary, and a
red run after everything is published, so GitHub emails it. Every club, price and key is invented."""
from __future__ import annotations

from contextlib import redirect_stdout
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
import odds_api_usage
import odds_provider
import publish_scheduled_forecasts as publisher
import research_no_loss_live as live

REPO = Path(__file__).resolve().parents[1]
KIT_KEYS = {'PINNAPI_API_KEY': 'invented', 'PINNODDS_API_KEY': 'invented'}


def row(home='Northtown', league='Premier League', odds='The Odds API', model='A2', reason=None):
    block = {'version': live.A2_VERSION, live.VIEW_KEY: live.A2, 'group': live.FALLBACK if reason else live.BLEND,
             **({'reason': reason} if reason else {})}
    return {'league': league, 'home_team': home, 'away_team': 'Southport', 'kickoff_utc': '2027-01-16T15:00:00+00:00',
            'odds_source': odds, 'research_model': model, 'team_research_json': json.dumps({live.BLOCK: block})}


class OutcomeTests(unittest.TestCase):
    def outcome(self, rows, keys=KIT_KEYS, failures=None):
        router = odds_provider.OddsProviderRouter(odds_provider.load_config(REPO / 'odds_provider_config.json'))
        for name, found in (failures or {}).items():
            router.state[name].failures.update(found)
        client = mock.Mock(usage=None)
        client.router = router
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, keys, clear=False):
            pd.DataFrame(rows).to_csv(Path(tmp) / 'all_leagues_predictions.csv', index=False)
            (Path(tmp) / 'conservative_bet_summary.json').write_text('{}')
            return pipeline.run_outcome(Path(tmp), 3, client)

    def faults(self, *args, **kwargs):
        got = self.outcome(*args, **kwargs)
        return {key: got[key] for key, _ in publisher.RUN_FAULTS if key in got}

    def test_a_normal_run_says_nothing(self):
        self.assertEqual(self.faults([row(), row('Eastham', odds=None), row('Playa', 'UEFA Champions League', model=None)]), {})
        self.assertEqual(self.faults([row(model='C6S2')]), {})  # the rollback model is not the older one

    def test_no_price_on_any_match(self):
        got = self.faults([row(odds=None), row('Eastham', odds=None)], failures={
            'pinnapi': {'error': 3}, 'pinnodds': {'rate_limited': 1}, 'the-odds-api': {'empty': 9}})
        self.assertEqual(list(got), ['no_price_warning'])
        self.assertIn('NO PRICES: none of the 2 forecast matches has a price, so no list can have a pick.', got['no_price_warning'])
        self.assertIn('(pinnapi: error 3; pinnodds: rate_limited 1; the-odds-api: empty 9)', got['no_price_warning'])

    def test_no_match_at_all_is_not_a_run_without_prices(self):
        got = self.outcome([])
        self.assertEqual((got['status'], 'no_price_warning' in got), (odds_api_usage.NO_FIXTURES, False))

    def test_the_older_research_model(self):
        reason = 'no fresh FotMob features for both teams'
        got = self.faults([row(), row('Eastham', 'La Liga', model=live.MODEL_A2_FALLBACK, reason=reason),
                           row('Playa', 'UEFA Champions League', model=None)])
        self.assertEqual(list(got), ['older_model_warning'])
        self.assertIn('OLDER RESEARCH MODEL: 1 of 2 league matches', got['older_model_warning'])
        self.assertIn(f'Eastham v Southport (La Liga, kickoff 2027-01-16T15:00:00+00:00; {reason})', got['older_model_warning'])

    def test_many_matches_are_counted_not_all_named(self):
        got = self.faults([row(f'Club {n}', model=live.MODEL_FALLBACK, reason='x') for n in range(12)])['older_model_warning']
        self.assertIn('12 of 12 league matches', got)
        self.assertIn('Club 4 v', got)
        self.assertNotIn('Club 5 v', got)
        self.assertIn('; and 7 more.', got)

    def test_an_odds_feed_without_its_key(self):
        got = self.faults([row()], keys={**KIT_KEYS, 'PINNODDS_API_KEY': ' '})
        self.assertEqual(list(got), ['missing_key_warning'])
        self.assertIn("KEY MISSING: PINNODDS_API_KEY not set in the repository's Actions secrets", got['missing_key_warning'])


class PublisherTests(unittest.TestCase):
    OUTCOME = {'status': odds_api_usage.FORECASTS_PRODUCED, 'message': '2 forecasts produced', 'no_price_warning': 'NO PRICES: x.',
               'older_model_warning': 'OLDER RESEARCH MODEL: y.'}

    def test_the_run_summary_opens_with_them(self):
        written, out = [], io.StringIO()
        with mock.patch.object(odds_api_usage, 'write_step_summary', written.append), redirect_stdout(out):
            publisher.report(self.OUTCOME, publisher.usage_record(self.OUTCOME, 0))
        self.assertTrue(written[0].startswith('## ⚠️ NO PRICES: x.\n\n## ⚠️ OLDER RESEARCH MODEL: y.\n\n2 forecasts'))
        self.assertIn('::warning title=No prices::NO PRICES: x.', out.getvalue())

    def test_the_workflow_is_told_after_publishing(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'out'
            for result, expected in ((self.OUTCOME, True), ({}, False), (None, False)):
                output.unlink(missing_ok=True)
                self.assertEqual(publisher.run_fault_alert(result, output), expected)
                lines = output.read_text(encoding='utf-8').splitlines()
                self.assertEqual(lines, ['run_fault=true', 'run_fault_warning=NO PRICES: x. OLDER RESEARCH MODEL: y.']
                                 if expected else ['run_fault=false'])


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        flow = yaml.load((REPO / '.github/workflows/scheduled-forecasts.yml').read_text(encoding='utf-8'),
                         Loader=yaml.BaseLoader)
        self.steps = flow['jobs']['collect']['steps']
        self.names = [step.get('name') for step in self.steps]

    def test_it_fails_only_after_publishing_and_starting_the_line_history(self):
        started = self.names.index('Start the line history when a window is near')
        for name, condition in (
                ('Fail the run when a key is missing', "steps.credentials.outputs.ready != 'true'"),
                ('Fail the run when it has no prices, an older research model or a missing key',
                 "steps.publish.outputs.run_fault == 'true'")):
            at = self.names.index(name)
            self.assertGreater(at, started)
            self.assertEqual(self.steps[at]['if'], condition)
            self.assertIn('exit 1', self.steps[at]['run'])

    def test_the_first_step_names_the_missing_keys(self):
        script = next(s['run'] for s in self.steps if s.get('id') == 'credentials').split("<<'PY'\n")[1].rsplit('PY', 1)[0]
        for keys, expected in (
                ({'THE_ODDS_API_KEY_FALLBACK_1': 'invented', 'FOOTBALL_DATA_API_KEY': 'invented'}, ['ready=true', 'missing=']),
                ({'THE_ODDS_API_KEY': 'invented'}, ['ready=false', 'missing=FOOTBALL_DATA_API_KEY']),
                ({}, ['ready=false', 'missing=THE_ODDS_API_KEY and FOOTBALL_DATA_API_KEY'])):
            with self.subTest(keys=list(keys)), tempfile.TemporaryDirectory() as tmp:
                output, summary = Path(tmp) / 'out', Path(tmp) / 'summary'
                blank = {name: '' for name in (*odds_api_usage.SLOTS, 'FOOTBALL_DATA_API_KEY')}
                with mock.patch.dict(os.environ, {**blank, **keys, 'GITHUB_OUTPUT': str(output),
                                                  'GITHUB_STEP_SUMMARY': str(summary)}):
                    exec(compile(script, '<credentials>', 'exec'), {})
                self.assertEqual(output.read_text().splitlines(), expected)
                self.assertEqual('SETUP REQUIRED' in summary.read_text(), expected[0] == 'ready=false')
                self.assertNotIn('invented', output.read_text() + summary.read_text())


if __name__ == '__main__':
    unittest.main()
