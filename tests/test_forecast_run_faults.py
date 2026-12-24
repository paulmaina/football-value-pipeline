"""A forecast run says out loud when no match has a price, when the older research model rated a match and when a key is
missing (Paul, 24 Dec 2026; docs/plan.md Decisions, "The forecast run warns"): a line at the top of the run summary, and a
red run after everything is published, so GitHub emails it. A match the older model rates only because a club is new to its
league is a line in the summary and no fault (Paul, 24 Dec 2026). Every club, price and key is invented, except where a test
names an archived run or the stored FotMob figures."""
from __future__ import annotations

from contextlib import redirect_stdout
import csv
from datetime import date, datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import pandas as pd
import yaml

import football_value_pipeline_v2_standalone as pipeline
import odds_api_usage
import odds_provider
import pinned_runs
import publish_scheduled_forecasts as publisher
import research_no_loss_live as live
from slow import slow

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


def new_club_row(home, clubs, league='Bundesliga', away='Southport', group=live.FALLBACK):
    """A forecast rated by the older model, whose C6S2 block names `clubs` as new to the league."""
    inner = {'group': live.FALLBACK, live.VIEW_KEY: live.VIEW_LIVE, 'reason': 'no fresh FotMob features for both teams',
             **({live.NEW_CLUBS: clubs} if clubs else {})}
    block = {'version': live.A2_VERSION, live.VIEW_KEY: live.A2, 'group': group, live.C6S2_KEY: inner}
    return {**row(home, league), 'away_team': away, 'research_model': live.view_model(block),
            'team_research_json': json.dumps({live.BLOCK: block})}


class NewClubTests(unittest.TestCase):
    """A club new to its league has too few matches with FotMob figures at first: a line, not a red run."""

    SEASON, LAST = date(2026, 8, 15), date(2026, 4, 11)

    def clubs(self, history, stored, home='Newtown', away='Southport', day='2026-09-19'):
        """Features.new_clubs over (day, home, away) results, of which `stored` have FotMob figures."""
        import fotmob_features as ff
        import research_fotmob_v2 as rf
        matches = [ff.Match(str(n), 'EPL', '2026/2027', datetime(d.year, d.month, d.day, 15, tzinfo=timezone.utc), h, a, h, a, ())
                   for n, (d, h, a) in enumerate(stored)]
        rows = [{'Date': d, 'HomeTeam': h, 'AwayTeam': a} for d, h, a in history]
        base = ff.FotmobFeatures(ff.FotmobStore(matches, {}), {'EPL': rows})
        return live.Features.new_clubs(SimpleNamespace(v2=SimpleNamespace(base=base), rf=rf), 'EPL', home, away, day)

    def results(self, start, *pairs):
        return [(start + timedelta(days=7 * n), home, away) for n, (home, away) in enumerate(pairs)]

    def test_only_a_club_that_was_not_in_the_league_last_season_and_only_for_its_older_matches(self):
        last = self.results(self.LAST, ('Southport', 'Eastham'), ('Eastham', 'Southport'))
        now = self.results(self.SEASON, ('Newtown', 'Eastham'), ('Southport', 'Newtown'))
        years_ago = [(date(2023, 5, 13), 'Newtown', 'Eastham')]
        self.assertEqual(self.clubs(last, last), ['Newtown'])                                  # no match in the league yet
        self.assertEqual(self.clubs(years_ago + last + now, last + now), ['Newtown'])          # back after three seasons
        self.assertEqual(self.clubs(years_ago + last + now, last + now, home='Southport', away='Newtown'), ['Newtown'])
        self.assertEqual(self.clubs(last + now, last + now), [])                               # it has its figures
        self.assertEqual(self.clubs(years_ago + last + now, last + now[:1]), [])               # this season's match is missing
        self.assertEqual(self.clubs(years_ago + last + now, now), [])                          # the other club's is missing
        self.assertEqual(self.clubs(years_ago + now, now), [])                                 # last season is not known
        self.assertEqual(self.clubs(last, last, away='Othertown'), ['Newtown', 'Othertown'])   # both are new

    def test_the_block_names_them_and_a_failure_names_nobody(self):
        from test_research_no_loss_live import ROW, FakeFeatures, c6_context
        features = FakeFeatures(fresh=False)
        plain = live.block(ROW, c6_context(), features, view=True)  # it cannot say which clubs are new
        self.assertEqual((plain['group'], live.NEW_CLUBS in plain), (live.FALLBACK, False))
        features.new_clubs = lambda *args: ['Rayo Vallecano']
        named = live.block(ROW, c6_context(), features, view=True)
        self.assertEqual(named, {**plain, live.NEW_CLUBS: ['Rayo Vallecano']})
        a2 = live.a2_block(named, c6_context(), 'LaLiga')
        for block in (named, a2):
            self.assertEqual(live.new_clubs({live.BLOCK: block}), ['Rayo Vallecano'])
        self.assertEqual({k: v for k, v in a2.items() if k != live.C6S2_KEY},  # the rating is the same
                         {k: v for k, v in live.a2_block(plain, c6_context(), 'LaLiga').items() if k != live.C6S2_KEY})

    def test_a_line_and_no_fault(self):
        got = pipeline.run_faults([row(), new_club_row('Newtown', ['Newtown'])], odds_api_usage.FORECASTS_PRODUCED)
        self.assertEqual(got, {'new_club_note': 'New to its league this season: Newtown (Bundesliga). The older research model '
                                                'is used until a new club has enough matches in the league; nothing to do. In '
                                                'this run: Newtown v Southport.'})
        self.assertFalse(publisher.run_fault_alert(got, Path(tempfile.gettempdir()) / 'unused-output'))
        written, out = [], io.StringIO()
        outcome = {'status': odds_api_usage.FORECASTS_PRODUCED, 'message': '2 forecasts produced', **got}
        with mock.patch.object(odds_api_usage, 'write_step_summary', written.append), redirect_stdout(out):
            publisher.report(outcome, publisher.usage_record(outcome, 0))
        self.assertTrue(written[0].startswith('2 forecasts produced\n\nNew to its league this season: Newtown (Bundesliga).'))
        self.assertNotIn('::warning', out.getvalue())

    def test_any_other_match_still_ends_the_run_red(self):
        rows = [new_club_row('Newtown', ['Newtown']), new_club_row('Eastham', ['Newtown', 'Eastham'], away='Newtown'),
                new_club_row('Playa', []), new_club_row('Westbury', ['Westbury'], group=live.UNAVAILABLE)]
        got = pipeline.run_faults(rows, odds_api_usage.FORECASTS_PRODUCED)
        self.assertEqual(set(got), {'new_club_note', 'older_model_warning'})
        self.assertIn('New to their league this season: Newtown (Bundesliga), Eastham (Bundesliga).', got['new_club_note'])
        self.assertIn('In this run: Newtown v Southport; Eastham v Newtown.', got['new_club_note'])
        self.assertIn('2 of 4 league matches', got['older_model_warning'])
        for home in ('Playa', 'Westbury'):  # Westbury: the live model itself could not be used
            self.assertIn(f'{home} v Southport', got['older_model_warning'])

    def test_the_archived_villarreal_match_still_ends_the_run_red(self):
        """Villarreal v Rayo Vallecano, 10 to 12 December 2026: a postponed match of Rayo's was missing, and no club was new."""
        for name in ('0d89880978186fc3', '30f8a06c30d243c3', '3ba1ef271b1a61ae', '6972636724ba768b', '8900eb500c537fd3',
                     'c16f29e67dfd84c5', 'c3fb2df8fa072ff0', 'd38d91313f6b04d9'):
            with (pinned_runs.snapshot(name) / 'predictions.csv').open(encoding='utf-8-sig', newline='') as handle:
                got = pipeline.run_faults(list(csv.DictReader(handle)), odds_api_usage.FORECASTS_PRODUCED)
            self.assertNotIn('new_club_note', got)
            self.assertIn('OLDER RESEARCH MODEL: 1 of ', got['older_model_warning'])
            self.assertIn('Villarreal v Rayo Vallecano', got['older_model_warning'])

    @slow
    def test_the_stored_matches_of_august_to_october_give_a_line_only(self):
        """Every league match of August to October 2026 without fresh FotMob figures (54 on 24 Dec 2026), put through the live
        block and the run's own check. Reads names and dates, never a score. The clock is after Rayo Vallecano v Athletic Club
        was replayed: before that its first date stood in the results, and six matches of the two clubs rightly ended red."""
        import league_registry
        import research_fotmob_v2 as rf
        from test_research_no_loss_live import c6_context
        features, rows = live.Features(pd.Timestamp('2026-12-24T08:00Z')), []
        names = {league.key: league.name for league in league_registry.REGISTRY}
        for key in rf.LIVE_LEAGUES:
            features.feature(key, 'Nobody', 'Nobody', '2026-11-01')  # loads the league's results
            for day, home, away in features.v2.base.history(key):
                if date(2026, 8, 1) <= day <= date(2026, 10, 31) and features.feature(key, home, away, str(day)) is None:
                    match = {'league': names[key], 'home_team': home, 'away_team': away, 'kickoff_utc': f'{day}T15:00:00+00:00'}
                    block = live.a2_block(live.block(match, c6_context(), features, view=True), c6_context(), key)
                    rows.append({**match, 'odds_source': 'invented', 'research_model': live.view_model(block),
                                 'team_research_json': json.dumps({live.BLOCK: block})})
        self.assertGreater(len(rows), 20)
        self.assertEqual({r['research_model'] for r in rows}, {live.MODEL_A2_FALLBACK})
        got = pipeline.run_faults(rows, odds_api_usage.FORECASTS_PRODUCED)
        self.assertEqual(set(got), {'new_club_note'}, got.get('older_model_warning'))
        self.assertEqual(got['new_club_note'].count(' v '), len(rows))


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
