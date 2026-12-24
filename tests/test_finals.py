"""Finals stay out of every list and no other match does (finals.py). The whole run is in test_six_league_workflow.py; here:
which matches are finals, in invented lists and in every stored season, and what a replay leaves out."""
import csv
from datetime import datetime, timedelta, timezone
import functools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import finals
import league_registry

UTC = timezone.utc
NAMES = {key: league_registry.get(key).name for key in finals.FINALS}


def match(league='UCL', kickoff='2027-06-05T16:00:00+00:00', home='Northtown', away='Southport'):
    return {'league': NAMES.get(league, league), 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff}


class WhichMatchTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def fotmob(self, *fixtures, key='UCL'):
        path = self.root / f'fotmob_collector/data/checkpoints/league_{key}_2026-2027.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'fixture_list': [
            {'kickoff_utc': kickoff, 'home_team': home, 'away_team': away, 'round': stage} for kickoff, home, away, stage in fixtures]}))

    def known(self, *args, **kwargs):
        return finals.known_from(match(*args, **kwargs), self.root)

    def test_a_source_names_it_whatever_the_date_and_the_order_of_the_clubs(self):
        self.fotmob(('2027-05-12T19:00:00Z', 'Southport FC', 'Northtown', 'final'))
        self.assertEqual(self.known(kickoff='2027-05-12T19:00:00+00:00'), "FotMob's fixture list")
        self.assertEqual(self.known(kickoff='2027-05-13T18:00:00+00:00'), "FotMob's fixture list")
        self.assertIsNone(self.known(kickoff='2027-05-15T19:00:00+00:00'))                          # another match of theirs
        self.assertIsNone(self.known(kickoff='2027-05-12T19:00:00+00:00', home='Eastham', away='Westbury'))
        self.assertIsNone(self.known('UEL', kickoff='2027-05-12T19:00:00+00:00'))

    def test_a_match_listed_under_another_round_stays(self):
        self.fotmob(('2027-05-25T19:00:00Z', 'Northtown', 'Southport', '1/2'))
        self.assertIsNone(self.known(kickoff='2027-05-25T19:00:00+00:00'))
        self.assertEqual(self.known(kickoff='2027-05-25T19:00:00+00:00', home='Eastham', away='Westbury'), finals.BY_DATE)

    def test_the_other_two_sources(self):
        cache = self.root / '.football_cache'
        (cache / 'europa/sources').mkdir(parents=True)
        (cache / 'fdorg_history_UCL_2026.json').write_text(json.dumps({'matches': [
            {'utcDate': '2027-05-12T19:00:00Z', 'stage': 'FINAL', 'homeTeam': {'name': 'Northtown'}, 'awayTeam': {'name': 'Southport'}},
            {'utcDate': '2027-05-04T19:00:00Z', 'stage': 'SEMI_FINALS', 'homeTeam': {'name': None}, 'awayTeam': None}]}))
        self.assertEqual(self.known(kickoff='2027-05-12T19:00:00+00:00'), 'football-data.org')
        (cache / 'europa/sources/fixture-2026.csv').write_text(
            'Match Number,Round Number,Date,Location,Home Team,Away Team,Result\n188,SF Game 2,,x,Northtown,Eastham,\n'
            '189,Final,12/05/2027 19:00,x,Northtown,Southport,\n')
        self.assertEqual(self.known('UEL', kickoff='2027-05-12T19:00:00+00:00'), 'Fixture Download')

    def test_without_a_source_the_date_decides(self):
        for broken in (None, '', '{}', '[]', '{"fixture_list": 3}', '{"fixture_list": [null, {}]}'):
            if broken is not None:
                self.fotmob()
                (self.root / 'fotmob_collector/data/checkpoints/league_UCL_2026-2027.json').write_text(broken)
            for key, day in (('UCL', '2027-06-05'), ('UEL', '2027-05-26'), ('Championship', '2027-05-29')):
                self.assertEqual(self.known(key, kickoff=f'{day}T16:00:00+00:00'), finals.BY_DATE)
            for day in ('2027-05-19', '2027-05-05', '2027-07-06', '2026-10-20'):
                self.assertIsNone(self.known(kickoff=f'{day}T19:00:00+00:00'))
        for league in ('Premier League', 'La Liga', 'Eredivisie', None):
            self.assertIsNone(self.known(league, kickoff='2027-05-29T14:00:00+00:00'))
        self.assertIsNone(self.known(kickoff=None))

    def test_every_stored_season(self):
        """In every season stored since 2017/18 the finals are found and nothing else is, by the sources and by the date alone.
        The date misses the two finals of August 2020 and the Europa League's of 18 May 2022, never takes another match."""
        real, root = finals.stored_matches, finals.ROOT
        stored = functools.lru_cache(None)(lambda *args: [m for m in real(*args) if m[1] and m[2]])

        def rows(path):
            for m in csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()):
                when = datetime.strptime(m['Date'], '%d/%m/%Y %H:%M').replace(tzinfo=UTC).isoformat()
                yield when, m['Home Team'], m['Away Team'], m['Round Number'].strip().lower() == 'final', path.name
        seasons = [(key, stored(key, year, root)) for key in finals.FINALS for year in range(2022, 2026)]
        older = [('UCL' if '-cl-' in path.name else 'UEL', list(rows(path)))
                 for path in sorted((root / '.football_cache/europa/backfill').glob('fixture-*.csv'))]
        missed, checked, named = [], 0, 0
        with patch.object(finals, 'stored_matches', stored):
            for key, listed in seasons + older:
                for kickoff, home, away, final, source in listed:
                    row, checked = match(key, kickoff, home, away), checked + 1
                    alone = finals.known_from(row, self.root) is not None
                    self.assertFalse(alone and not final, (key, row))
                    if final and not alone:
                        missed.append((key, str(kickoff)[:10]))
                    if (key, listed) in seasons and str(kickoff)[5:7] in ('04', '05', '06'):
                        self.assertEqual(finals.known_from(row, root) is not None, final, (key, row))
                        named += final
        self.assertEqual(sorted(missed), [('UCL', '2020-08-23'), ('UEL', '2020-08-21'), ('UEL', '2022-05-18')])
        self.assertGreater(checked, 5000)
        self.assertGreaterEqual(named, 16)


class ListsTest(unittest.TestCase):
    ROWS = pd.DataFrame([match(), match('Premier League', '2027-05-23T15:00:00+00:00', 'Eastham', 'Westbury')])

    def test_the_live_run_finds_them_and_a_replay_leaves_out_the_recorded_ones(self):
        import price_edge_cagey_shortlist as v28
        seen = []

        def capture(predictions, *args):
            seen.append(predictions.home_team.tolist())
            return None, None, {'n_fixtures': len(predictions)}
        clock = pd.Timestamp('2027-05-23T08:00:00Z')
        with patch.object(v28, '_build_shortlist', capture), patch.object(finals, 'ROOT', Path('nothing stored here')):
            _, _, live = v28.build_shortlist(self.ROWS, clock)
            self.assertEqual((seen.pop(), live['n_fixtures']), (['Eastham'], 2))
            self.assertEqual(live[finals.SETTING], [{**match(), 'final': 'Champions League final', 'known_from': finals.BY_DATE}])
            self.assertNotIn('excluded_league_fixtures', live)
            replay = {**v28.DEFAULT_SETTINGS, **{k: live.get(k) for k in v28.REPLAY_SETTINGS if k in live}}
            _, _, again = v28.build_shortlist(self.ROWS, clock, settings=json.loads(json.dumps(replay)))
            self.assertEqual((seen.pop(), again), (['Eastham'], live))
            # A run that recorded none (every run before 24 Dec 2026) replays with every match.
            _, _, before = v28.build_shortlist(self.ROWS, clock, settings=dict(v28.DEFAULT_SETTINGS))
            self.assertEqual((seen.pop(), before), (['Northtown', 'Eastham'], {'n_fixtures': 2}))

    def test_a_run_without_a_final_is_unchanged(self):
        rows = self.ROWS.iloc[1:]
        self.assertEqual(finals.found(rows), [])
        self.assertIs(finals.apply(rows, {finals.SETTING: []}), rows)
        result = (None, None, {'n_fixtures': 1})
        self.assertIs(finals.record(result, {}, rows), result)
        self.assertEqual((finals.found(pd.DataFrame()), finals.note({}), finals.note({finals.SETTING: []})), ([], None, None))
        with self.assertRaises(ValueError):
            finals.recorded({finals.SETTING: 'Northtown v Southport'})

    def test_the_run_page_says_why(self):
        from football_value_pipeline_v2_standalone import run_outcome
        import publish_scheduled_forecasts as publish
        with tempfile.TemporaryDirectory() as folder:
            staging, page = Path(folder), Path(folder) / 'page.md'
            self.ROWS.assign(odds_source='Pinnacle').to_csv(staging / 'all_leagues_predictions.csv', index=False)
            (staging / 'conservative_bet_summary.json').write_text(json.dumps(
                {finals.SETTING: finals.found(self.ROWS, root=staging)}))
            outcome = run_outcome(staging, 3)
            with patch.dict('os.environ', {'GITHUB_STEP_SUMMARY': str(page)}), patch('builtins.print') as said:
                publish.report(outcome, {'odds_api': None})
            text = page.read_text(encoding='utf-8')
        self.assertIn('LEFT OUT OF EVERY LIST: Northtown v Southport (Champions League final, kickoff 2027-06-05T16:00:00+00:00). '
                      'A final is on neutral ground, and the forecast gives the club listed first a home advantage, so no list '
                      'takes it.', text)
        self.assertFalse([call for call in said.call_args_list if '::warning' in str(call)])  # a line, not a warning


class DayWithoutARunTest(unittest.TestCase):
    def test_a_day_with_only_a_final_is_no_missed_day(self):
        """The lists could not have used it."""
        import pipeline_health as ph
        clock = datetime(2027, 6, 6, 7, tzinfo=UTC)
        for league, status in (('UEFA Champions League', 'OK'), ('Premier League', ph.NO_RUN)):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / 'football_output_v2'
                (root / 'performance').mkdir(parents=True)
                with (root / 'performance/prediction_grades.csv').open('w', encoding='utf-8', newline='') as handle:
                    csv.writer(handle).writerows([['fixture_key', 'kickoff_utc', 'home_team', 'away_team'],
                                                  [f'{league}|northtown|southport|2027-06-05', '2027-06-05T16:00:00+00:00',
                                                   'Northtown', 'Southport']])
                runs = [clock - timedelta(days=2)]
                with patch.object(ph, 'forecast_run_times', return_value=runs), \
                        patch.object(ph, 'recorded_board', return_value=[]):
                    self.assertEqual(ph.days_without_run(root, clock)['status'], status, league)


if __name__ == '__main__':
    unittest.main()
