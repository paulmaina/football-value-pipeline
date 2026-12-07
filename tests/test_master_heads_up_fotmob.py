"""Heads-up FotMob facts (docs/plan.md Phase 10 step 5): display only, frozen at record time, thresholds fixed from
feature distributions before step 6 reads any outcome."""
from __future__ import annotations

import copy
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

import master_heads_up as hu
from test_master_heads_up import RUN_CLOCK, absences_entry, inputs_with_absences, pick

REPO = Path(__file__).resolve().parents[1]
RULE = hu.load_config()['fotmob_facts']
TEAMS = {'home': 'Arsenal', 'away': 'Brentford'}
M = hu.MINUS


def side(team, **values):
    out = {'team': team, 'stale': False, 'stale_reason': None, 'missing_matches': 0, 'xi_value': 2.0e8,
           'xi_value_vs_usual': 1.0, 'travel_km': 20.0, 'european_away': False, 'european_trip_days': 4,
           'xpts_minus_points': 0.0, 'late_swing': 0.0, 'dominance': 0.0}
    out.update(values)
    return out


def entry(home=None, away=None, **match):
    m = {'squad_log_value_ratio': 0.0, 'match_id': None, 'referee': None, 'referee_reason': 'none',
         'referee_home_win_share': None, 'referee_competition_rate': None, 'referee_matches': 0, 'weather': None}
    m.update(match)
    h, a = home or side('Arsenal'), away or side('Brentford')
    return {'league_key': 'EPL', 'status': hu.STALE if h['stale'] or a['stale'] else hu.COMPUTED, 'home': h,
            'away': a, 'match': m}


def facts(e, backed='home'):
    return hu.fotmob_facts(e, backed, RULE, TEAMS)


def directions(found):
    return [(fact, direction) for fact, direction, _ in found['items']]


class ThresholdsTest(unittest.TestCase):
    def test_config_carries_the_committed_thresholds(self):
        committed = json.loads((REPO / 'evaluation' / 'fotmob_phase10' / 'heads_up' / 'thresholds.json')
                               .read_text(encoding='utf-8'))
        self.assertFalse(committed['reads_outcomes'])
        for fact, values in committed['thresholds'].items():
            self.assertEqual({k: RULE[fact][k] for k in values}, values, fact)

    def test_every_fact_has_a_rule_and_a_place_in_the_cell(self):
        for fact in hu.FOTMOB_FACTS:
            self.assertIn(fact, RULE['rules'])
        self.assertEqual(hu.ORDER[:len(hu.FACTS)], hu.FACTS)  # the original facts keep their order


class FactDirectionTest(unittest.TestCase):
    def test_nothing_unusual_gives_nothing(self):
        found = facts(entry())
        self.assertEqual((found['items'], found['context'], found['unavailable']), ([], [], []))
        self.assertEqual(found['columns']['heads_up_fotmob_status'], hu.COMPUTED)

    def test_weakened_xi(self):
        e = entry(home=side('Arsenal', xi_value_vs_usual=0.80))
        self.assertEqual(directions(facts(e, 'home')), [('xi_value', 'against')])
        self.assertEqual(directions(facts(e, 'away')), [('xi_value', 'for')])
        self.assertEqual(facts(e)['items'][0][2], 'Arsenal XI weakened (0.80 of usual value)')
        both = entry(home=side('Arsenal', xi_value_vs_usual=0.80), away=side('Brentford', xi_value_vs_usual=0.85))
        self.assertEqual(facts(both)['items'], [])

    def test_squad_gap(self):
        e = entry(squad_log_value_ratio=2.5)
        self.assertEqual(facts(e, 'home')['items'], [('squad_gap', 'for', "Arsenal XI worth 12.2x Brentford's")])
        self.assertEqual(facts(e, 'away')['items'], [('squad_gap', 'against', "Arsenal XI worth 12.2x Brentford's")])
        self.assertEqual(facts(entry(squad_log_value_ratio=1.0))['items'], [])

    def test_travel_and_european_trips(self):
        trip = entry(home=side('Arsenal', european_away=True))
        self.assertEqual(facts(trip, 'home')['items'],
                         [('travel', 'against', 'Arsenal UCL/UEL away trip within 4 days')])
        far = entry(away=side('Brentford', travel_km=1500.0))
        self.assertEqual(facts(far, 'home')['items'], [('travel', 'for', 'Brentford 1,500 km since last match')])
        both = entry(home=side('Arsenal', travel_km=1500.0), away=side('Brentford', european_away=True))
        self.assertEqual(facts(both)['items'], [])

    def test_xg_form_dominance_and_second_half_labels(self):
        e = entry(home=side('Arsenal', xpts_minus_points=0.5, dominance=0.2, late_swing=-1.0))
        found = facts(e, 'home')
        self.assertEqual(found['items'], [
            ('xg_form', 'for', 'Arsenal results below xG (+0.50)'),
            ('second_half', 'against', f'Arsenal fades after the break ({M}1.00)'),
            ('dominance', 'for', 'Arsenal out-playing results (+0.20)')])
        self.assertEqual(directions(facts(e, 'away')), [('xg_form', 'against'), ('second_half', 'for'),
                                                        ('dominance', 'against')])
        flattered = entry(away=side('Brentford', dominance=-0.2))
        self.assertEqual(facts(flattered, 'home')['items'],
                         [('dominance', 'for', f'Brentford results flatter performance ({M}0.20)')])

    def test_both_sides_pointing_opposite_ways_is_context(self):
        e = entry(home=side('Arsenal', dominance=0.2), away=side('Brentford', dominance=0.25))
        found = facts(e)
        self.assertEqual(found['items'], [])
        self.assertEqual(found['context'], ['dominance: Arsenal out-playing results (+0.20), '
                                            'Brentford out-playing results (+0.25)'])
        same = entry(home=side('Arsenal', dominance=0.2), away=side('Brentford', dominance=-0.2))
        self.assertEqual(directions(facts(same)), [('dominance', 'for')])

    def test_referee_only_when_named_before_the_clock(self):
        e = entry(referee='A. Taylor', referee_home_win_share=0.55, referee_competition_rate=0.44)
        self.assertEqual(facts(e, 'home')['items'], [('referee', 'for', 'referee A. Taylor home wins +11 pts vs league')])
        self.assertEqual(directions(facts(e, 'away')), [('referee', 'against')])
        unnamed = entry(referee=None, referee_home_win_share=0.55, referee_competition_rate=0.44)
        self.assertEqual(facts(unnamed)['items'], [])

    def test_extreme_weather_is_context_without_a_direction(self):
        weather = {'temperature': -3, 'precipitation': 0.0, 'snow': 0, 'wind_speed': 10, 'description': 'Windy',
                   'last_updated_utc': '2026-12-05T06:00:00Z', 'api_used': 'forecast'}
        found = facts(entry(weather=weather))
        self.assertEqual((found['items'], found['context']), ([], ['weather: -3°C, wind 10']))
        mild = dict(weather, temperature=12, wind_speed=3)
        self.assertEqual(facts(entry(weather=mild))['context'], [])
        self.assertIn('description Windy', facts(entry(weather=mild))['columns']['heads_up_weather'])

    def test_a_stale_side_gives_no_side_fact(self):
        e = entry(home=side('Arsenal', stale=True, stale_reason='missing matches', xi_value_vs_usual=None),
                  away=side('Brentford', xi_value_vs_usual=0.5, dominance=0.3))
        found = facts(e)
        self.assertEqual(found['unavailable'], ['FotMob facts: stale (Arsenal: missing matches)'])
        self.assertEqual(directions(found), [('dominance', 'against')])  # the fresh side's own fact
        self.assertIsNone(found['columns']['heads_up_home_dominance'])

    def test_unmapped_unavailable_and_missing(self):
        unmapped = {'league_key': 'EPL', 'status': hu.NOT_MAPPED, 'reason': 'not in fotmob_team_aliases.json',
                    'home': {'status': hu.NOT_MAPPED, 'team': 'Arsenal'}}
        self.assertEqual(facts(unmapped)['unavailable'], ['FotMob facts: not mapped (Arsenal)'])
        broken = {'status': hu.ABSENCES_UNAVAILABLE, 'reason': 'ValueError: bad line'}
        self.assertEqual(facts(broken)['unavailable'], ['FotMob facts: unavailable (ValueError)'])
        self.assertEqual(facts({})['unavailable'], ['FotMob facts: not recorded'])
        self.assertEqual(facts({})['columns']['heads_up_fotmob_status'], hu.NOT_RECORDED)


def recorded_inputs(e):
    out = inputs_with_absences(absences_entry())
    out['config'] = hu.load_config()
    out['fotmob'] = {'version': hu.FOTMOB_VERSION, 'source': 'test', 'status': 'read'}
    next(iter(out['fixtures'].values()))['fotmob'] = e
    return out


class AssessTest(unittest.TestCase):
    def test_facts_turn_the_cell_and_fill_their_columns(self):
        e = entry(home=side('Arsenal', xi_value_vs_usual=0.80), away=side('Brentford', dominance=-0.2))
        out = hu.assess(pick(), recorded_inputs(e))
        self.assertTrue(out['heads_up'].startswith('MIXED · '))
        self.assertIn(f'{M} Arsenal XI weakened (0.80 of usual value)', out['heads_up'])
        self.assertIn('+ Brentford results flatter performance', out['heads_up'])
        self.assertEqual((out['heads_up_against'], out['heads_up_for']), ('xi_value', 'dominance'))
        self.assertEqual(out['heads_up_home_xi_value_vs_usual'], 0.80)
        self.assertEqual(list(out)[-len(hu.FOTMOB_COLUMNS):], hu.FOTMOB_COLUMNS)

    def test_replay_from_json_reproduces_every_cell(self):
        inputs = recorded_inputs(entry(home=side('Arsenal', late_swing=1.0)))
        again = json.loads(json.dumps(inputs, allow_nan=False))
        self.assertEqual(hu.assess(pick(), inputs), hu.assess(pick(), again))

    def test_original_facts_come_first_in_the_cell(self):
        e = entry(home=side('Arsenal', xi_value_vs_usual=0.80))
        out = hu.assess(pick(gap_points=-12.0), recorded_inputs(e))
        parts = out['heads_up'].split(hu.SEP)
        self.assertLess(parts.index(f'{M} research 12 pts lower'),
                        parts.index(f'{M} Arsenal XI weakened (0.80 of usual value)'))

    def test_summary_counts_the_fotmob_facts(self):
        e = entry(home=side('Arsenal', xi_value_vs_usual=0.80))
        frame = hu.annotate(pd.DataFrame([pick()]), recorded_inputs(e))
        summary = hu.summary(frame)
        self.assertEqual(summary['fotmob']['against']['xi_value'], 1)
        self.assertEqual(summary['fotmob']['by_status'][hu.COMPUTED], 1)
        self.assertEqual(set(summary['against']), set(hu.FACTS))  # the original block is unchanged


class FakeV2:
    """FotmobFeaturesV2 stand-in: records the cutoff and referee it was asked for."""
    calls = []

    def __init__(self, base, config=None):
        self.base, self.config = base, {'version': 'fake'}

    def match(self, home, away, league_key, cutoff, *, referee=None, families=None):
        FakeV2.calls.append((home, away, league_key, cutoff, referee, tuple(families)))
        team = lambda name: {'stale': False, 'squad': {'xi_value_vs_usual': {'value': 0.8, 'n': 11}},  # noqa: E731
                             'rest': {'travel_km': 50.0, 'european_away_within_days': False},
                             'dominance': {'dominance': {'value': 0.01, 'n': 8}}, 'team': {}}
        return {'home': team(home), 'away': team(away),
                'match': {'squad_log_value_ratio': {'value': 0.1, 'n': 1},
                          'context': {'referee': {'home_win_share': {'value': 0.5, 'competition_rate': 0.45,
                                                                     'n': 12}}}}}


class RecordFotmobTest(unittest.TestCase):
    def setUp(self):
        from performance_tracking import fixture_key
        self.row = {'league': 'Premier League', 'home_team': 'Arsenal', 'away_team': 'Brentford',
                    'kickoff_utc': '2026-12-05T15:00:00+00:00'}
        self.key = fixture_key(self.row)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.aliases = self.dir / 'aliases.json'
        self.aliases.write_text(json.dumps({'schema_version': 1, 'leagues': {'EPL': {
            '9825': {'fotmob_name': 'Arsenal', 'pipeline_name': 'Arsenal', 'source': 'exact'},
            '9937': {'fotmob_name': 'Brentford', 'pipeline_name': 'Brentford', 'source': 'exact'}}}}), encoding='utf-8')
        self.clock = pd.Timestamp(RUN_CLOCK)
        FakeV2.calls = []

    def stored(self, captured, before_kickoff=True, referee='A. Taylor'):
        folder = self.dir / 'records' / 'EPL' / '2026-2027'
        folder.mkdir(parents=True, exist_ok=True)
        record = {'field_timing': {'captured_at_utc': captured, 'captured_before_kickoff': before_kickoff},
                  'additional_match_data': {'info_box': {'Referee': {'text': referee}},
                                            'weather': {'temperature': 4, 'windSpeed': 3, 'precipitation': 0}}}
        (folder / '4813001.json.gz').write_bytes(gzip.compress(json.dumps(record).encode('utf-8')))

    def record(self, absences=None):
        with mock.patch('fotmob_features.FotmobFeaturesV2', FakeV2):
            return hu.record_fotmob({self.key: self.row}, {}, self.clock, hu.load_config(), {}, absences or {},
                                    self.dir / 'fotmob', self.dir / 'records', self.aliases)

    def test_features_at_the_run_clock(self):
        meta, out = self.record()
        self.assertEqual((meta['version'], meta['status']), (hu.FOTMOB_VERSION, 'read'))
        home, away, league, cutoff, referee, families = FakeV2.calls[0]
        self.assertEqual((home, away, league, referee), ('Arsenal', 'Brentford', 'EPL', None))
        self.assertEqual(pd.Timestamp(cutoff), self.clock)
        self.assertEqual(families, hu.FOTMOB_FAMILIES)
        e = out[self.key]
        self.assertEqual((e['status'], e['home']['xi_value_vs_usual'], e['match']['squad_log_value_ratio']),
                         (hu.COMPUTED, 0.8, 0.1))
        self.assertEqual(e['match']['referee_reason'], 'no pre-kickoff capture of the fixture before the run')
        json.dumps(out, allow_nan=False)

    def test_referee_and_weather_from_a_record_captured_before_the_clock(self):
        self.stored('2026-12-05T06:00:00Z')
        _, out = self.record({self.key: absences_entry() | {'home': absences_entry()['home'] | {'match_id': '4813001'}}})
        self.assertEqual(FakeV2.calls[0][4], 'A. Taylor')
        self.assertEqual(out[self.key]['match']['referee'], 'A. Taylor')
        self.assertEqual(out[self.key]['match']['weather']['temperature'], 4)

    def test_a_record_captured_after_the_clock_or_kickoff_is_not_read(self):
        captured = {self.key: absences_entry() | {'home': absences_entry()['home'] | {'match_id': '4813001'}}}
        for when, before in (('2026-12-05T11:00:00Z', True), ('2026-12-05T06:00:00Z', False)):
            self.stored(when, before)
            FakeV2.calls = []
            _, out = self.record(captured)
            self.assertIsNone(FakeV2.calls[0][4])
            self.assertIsNone(out[self.key]['match']['weather'])
            self.assertEqual(out[self.key]['match']['referee_reason'],
                             'stored record not captured before kickoff and the run')

    def test_unmapped_teams_and_leagues(self):
        self.row['away_team'] = 'Nowhere FC'
        _, out = self.record()
        self.assertEqual(out[self.key]['status'], hu.NOT_MAPPED)
        self.assertEqual(out[self.key]['away'], {'status': hu.NOT_MAPPED, 'team': 'Nowhere FC'})
        self.assertEqual(FakeV2.calls, [])

    def test_a_broken_export_is_unavailable_never_a_failure(self):
        folder = self.dir / 'fotmob' / 'EPL'
        folder.mkdir(parents=True)
        (folder / '2026-2027.jsonl').write_text('{"schema_version": "fotmob-features-99"}\n', encoding='utf-8')
        meta, out = hu.record_fotmob({self.key: self.row}, {}, self.clock, hu.load_config(), {}, {},
                                     self.dir / 'fotmob', self.dir / 'records', self.aliases)
        self.assertEqual(meta['status'], hu.ABSENCES_UNAVAILABLE)
        self.assertEqual(out[self.key]['status'], hu.ABSENCES_UNAVAILABLE)

    def test_a_domestic_league_without_the_runs_history_is_stale_not_loaded(self):
        with mock.patch('fotmob_features.training_history', side_effect=AssertionError('loaded')):
            meta, out = hu.record_fotmob({self.key: self.row}, {}, self.clock, hu.load_config(), {}, {},
                                         self.dir / 'fotmob', self.dir / 'records', self.aliases)
        self.assertEqual(out[self.key]['status'], hu.STALE)
        self.assertEqual(out[self.key]['home']['stale_reason'], 'no training history')
        self.assertEqual(meta['history_failures'], {})


class ConfigCopyTest(unittest.TestCase):
    def test_runs_recorded_with_an_older_config_skip_the_facts(self):
        config = copy.deepcopy(hu.load_config())
        config.pop('fotmob_facts')
        summary = {'generated_at_utc': RUN_CLOCK}
        with tempfile.TemporaryDirectory() as empty:
            inputs = hu.record(pd.DataFrame([dict(pick(), decision='SHORTLISTED', cagey_tier_decision=None)]),
                               pd.DataFrame(), summary, {}, client=None, snapshots=Path(empty),
                               prematch_dir=Path(empty), config=config)
        self.assertFalse(hu.fotmob_recorded(inputs))
        self.assertEqual(hu.columns(inputs), [*hu.COLUMNS, *hu.ABSENCE_COLUMNS])


if __name__ == '__main__':
    unittest.main()
