"""FotMob feature builder v2 (docs/plan.md, Phase 10 step 3): cutoff, missing values, staleness, family switches,
squad, rest, context, European form, determinism and independence from odds.

Hand-made schema 3 exports in a temporary folder. Nothing here writes to .football_cache/fotmob or fotmob_collector/.
"""
from __future__ import annotations

import json
import random
import tempfile
import unittest
from pathlib import Path

import fotmob_features as ff
from tests.test_fotmob_features import CFG, line, stats, write

V2 = ff.load_v2_config()
IDS = {'Ajax': '1', 'PSV': '2', 'Twente': '3', 'Utrecht': '4', 'Inter': '9'}
STADIUMS = {'1': (52.3143, 4.9419, 55500), '2': (51.4417, 5.4675, 35000), '3': (52.2366, 6.8375, 30205),
            '4': (52.0786, 5.1458, 23750), '9': (45.4781, 9.1240, 75817)}
LEAGUE = [  # (id, kickoff, home, away, hg, ag, hxg, axg)
    (101, '2026-08-09T14:30:00Z', 'Ajax', 'PSV', 2, 1, 1.8, 0.9),
    (102, '2026-08-16T12:15:00Z', 'Twente', 'Ajax', 0, 0, 0.7, 1.1),
    (103, '2026-08-23T18:00:00Z', 'Ajax', 'Utrecht', 3, 2, 2.4, 1.6),
    (104, '2026-08-30T14:30:00Z', 'PSV', 'Twente', 1, 1, 1.5, 1.2),
    (105, '2026-09-13T14:30:00Z', 'Utrecht', 'Ajax', 1, 4, 0.8, 2.9),
]
CUTOFF = '2026-09-20T14:30:00Z'


def player(team_id, n, starter=True, value=None, age=None, minutes=None, sub_in=None, sub_out=None):
    pid = f'{team_id}{n:02d}'
    return [pid, starter, 1, age if age is not None else 20 + n,
            value if value is not None else 1_000_000 * n * int(team_id),
            minutes if minutes is not None else (90 if starter else None), sub_in, sub_out]


def lineup(team_id, rows=None):
    rows = rows if rows is not None else ([player(team_id, n) for n in range(1, 12)]
                                          + [player(team_id, n, starter=False) for n in (12, 13)])
    return {'team_id': team_id, 'formation': '4-3-3', 'average_starter_age': 26.0,
            'total_starter_market_value': 1, 'players': rows}


def extras(hg, ag, hxg, axg):
    return {'home_goals_first_half': hg // 2, 'away_goals_first_half': ag // 2,
            'home_goals_second_half': hg - hg // 2, 'away_goals_second_half': ag - ag // 2,
            'home_xg_first_half': round(hxg * .4, 2), 'away_xg_first_half': round(axg * .4, 2),
            'home_xg_second_half': round(hxg * .6, 2), 'away_xg_second_half': round(axg * .6, 2),
            'home_shotmap_shots': 12, 'away_shotmap_shots': 9, 'home_shotmap_xg': hxg, 'away_shotmap_xg': axg,
            'home_shotmap_box_flagged': 12, 'away_shotmap_box_flagged': 9, 'home_shotmap_inside_box': 8,
            'away_shotmap_inside_box': 5, 'home_shotmap_headers': 2, 'away_shotmap_headers': 1,
            'home_shotmap_fast_breaks': 1, 'away_shotmap_fast_breaks': 0, 'home_shotmap_penalties': 0,
            'away_shotmap_penalties': 1, 'home_duels_won': 50, 'away_duels_won': 40, 'home_tackles': 15,
            'away_tackles': 18, 'home_interceptions': 8, 'away_interceptions': 9, 'home_clearances': 20,
            'away_clearances': 25, 'home_pass_accuracy_pct': 85, 'away_pass_accuracy_pct': 78,
            'home_passes_final_third': 60, 'away_passes_final_third': 40, 'attendance': 30000}


def match_line(match_id, league, kickoff, home, away, hg, ag, hxg, axg, *, referee='Ref A', home_rows=None,
               away_rows=None, post=None, season='2026/2027'):
    hid, aid = IDS[home], IDS[away]
    row = line(match_id, league, season, kickoff, home, away, hid, aid,
               {**stats(hg, ag, hxg, axg), **extras(hg, ag, hxg, axg), **(post or {})})
    collected = row.pop('source_collected_at_utc')
    lat, lon, capacity = STADIUMS[hid]
    row['schema_version'] = 'fotmob-features-3'
    row['lineups'] = {'lineup_type': 'standard', 'home': lineup(hid, home_rows), 'away': lineup(aid, away_rows)}
    row['venue'] = {'referee_name': referee, 'referee_id': None, 'stadium_name': f'Stadium {hid}',
                    'stadium_city': None, 'stadium_country': None, 'stadium_lat': lat, 'stadium_long': lon,
                    'stadium_capacity': capacity, 'stadium_surface': 'artificial turf' if hid == '3' else 'grass'}
    row['weather'] = None
    row['source_collected_at_utc'] = collected
    return row


def league_lines(rows=LEAGUE, **kw):
    return [match_line(i, 'Eredivisie', k, h, a, hg, ag, hx, ax, **kw) for i, k, h, a, hg, ag, hx, ax in rows]


def history_of(rows=LEAGUE):
    return [{'Date': k[:10], 'HomeTeam': h, 'AwayTeam': a} for _, k, h, a, *_ in rows]


def features(folder, histories=None, config=None):
    base = ff.FotmobFeatures(ff.load_export(Path(folder)), histories or {'Eredivisie': history_of()}, CFG)
    return ff.FotmobFeaturesV2(base, config or V2)


def dump(value):
    return json.dumps(value, sort_keys=True)


class V2ConfigTest(unittest.TestCase):
    def test_committed_config_is_complete_and_unfitted(self):
        self.assertEqual(set(V2['families']), set(ff.FAMILIES))
        self.assertEqual(V2['squad']['lineup_variant'], 'expected')

    def test_a_missing_or_bad_setting_is_refused(self):
        bad = [{k: v for k, v in V2.items() if k != 'squad'},
               dict(V2, families={**V2['families'], 'odds': True}),
               dict(V2, squad={**V2['squad'], 'lineup_variant': 'any'}),
               dict(V2, squad={**V2['squad'], 'lineup_max_age_days': 0}),
               dict(V2, shrinkage_matches=-1)]
        with tempfile.TemporaryDirectory() as tmp:
            for cfg in bad:
                path = Path(tmp) / 'cfg.json'
                path.write_text(json.dumps(cfg), encoding='utf-8')
                with self.assertRaises(ValueError):
                    ff.load_v2_config(path)


class V2CutoffTest(unittest.TestCase):
    def test_later_matches_and_the_matchs_own_values_never_change_anything(self):
        own_rows = [player('1', n, value=999_000_000, age=40) for n in range(1, 12)]
        later = [match_line(106, 'Eredivisie', CUTOFF, 'Ajax', 'PSV', 9, 0, 6.0, 0.1, home_rows=own_rows,
                            post={'attendance': 1}),
                 match_line(107, 'Eredivisie', '2026-09-27T14:30:00Z', 'PSV', 'Ajax', 0, 7, 0.2, 5.0,
                            referee='Ref B')]
        outs = []
        for lines in (league_lines(), league_lines() + later):
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, lines)
                outs.append(dump(features(tmp).match('Ajax', 'PSV', 'Eredivisie', CUTOFF, referee='Ref A')))
        self.assertEqual(outs[0], outs[1])

    def test_player_value_comes_from_the_latest_match_finished_before_the_cutoff(self):
        lines = league_lines()
        for row, value in zip(lines, (10, 20, 30, 40, 50)):
            side = 'home' if row['home_team'] == 'Ajax' else 'away' if row['away_team'] == 'Ajax' else None
            if side:
                row['lineups'][side]['players'][0][4] = value
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            v2 = features(tmp)
            self.assertEqual(v2.player_value('101', CUTOFF)[0], 50)
            # Thirty minutes after the last kickoff that match has not finished: the one before it counts.
            self.assertEqual(v2.player_value('101', '2026-09-13T15:00:00Z')[0], 30)
            value, age = v2.player_value('101', '2027-09-13T14:30:00Z')
            self.assertAlmostEqual(age, 21 + 365 / 365.25, places=6)

    def test_the_rolling_aggregates_use_matches_finished_before_the_cutoff_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            out = features(tmp).team('Ajax', 'Eredivisie', '2026-09-13T15:00:00Z')
        self.assertEqual(out['xg']['match_ids'], ['101', '102', '103'])


class V2MissingValuesTest(unittest.TestCase):
    def test_a_missing_statistic_is_counted_never_zero(self):
        lines = league_lines()
        lines[2]['post_match']['home_xg'] = None
        lines[2]['post_match']['home_tackles'] = None
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            out = features(tmp).team('Ajax', 'Eredivisie', CUTOFF)
        self.assertEqual(out['xg']['xg_for']['n'], 3)
        self.assertAlmostEqual(out['xg']['xg_for']['value'], (1.8 + 1.1 + 2.9) / 3, places=6)
        self.assertEqual(out['xg']['finishing']['n'], 3)
        self.assertEqual(out['team']['tackles']['n'], 3)

    def test_missing_market_values_leave_the_xi_value_missing(self):
        lines = league_lines()
        for row in lines:
            for side in ('home', 'away'):
                for p in row['lineups'][side]['players']:
                    p[4] = None
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            out = features(tmp).match('Ajax', 'PSV', 'Eredivisie', CUTOFF)
        squad = out['home']['squad']
        self.assertEqual(squad['xi_value'], {'value': None, 'n': 0})
        self.assertIsNone(squad['xi_value_vs_usual']['value'])
        self.assertEqual(out['match']['squad_log_value_ratio'], {'value': None, 'n': 0})
        self.assertEqual(squad['xi_average_age']['n'], 11)

    def test_a_schema_2_line_has_no_detail_and_gives_no_squad(self):
        rows = league_lines()
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, [line(r['match_id'], 'Eredivisie', r['season'], r['kickoff_utc'], r['home_team'],
                             r['away_team'], r['home_fotmob_team_id'], r['away_fotmob_team_id'],
                             stats(1, 1, 1.0, 1.0)) for r in rows])
            out = features(tmp).team('Ajax', 'Eredivisie', CUTOFF)
        self.assertEqual(out['squad']['xi_value'], {'value': None, 'n': 0})
        self.assertEqual(out['shots']['xg_per_shot_for'], {'value': None, 'n': 0})
        self.assertIsNone(out['rest']['travel_km'])


class V2StalenessAndFamiliesTest(unittest.TestCase):
    def test_a_stale_window_gives_no_family(self):
        history = history_of() + [{'Date': '2026-09-06', 'HomeTeam': 'Ajax', 'AwayTeam': 'Twente'}]
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            out = features(tmp, {'Eredivisie': history}).team('Ajax', 'Eredivisie', CUTOFF)
        self.assertTrue(out['stale'])
        self.assertEqual(out['missing'], [{'date': '2026-09-06', 'home_team': 'Ajax', 'away_team': 'Twente'}])
        self.assertTrue(all(out[name] is None for name in ff.FAMILIES if name != 'context'))

    def test_each_family_switches_on_its_own(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            v2 = features(tmp)
            only = v2.match('Ajax', 'PSV', 'Eredivisie', CUTOFF, families=['rest'])
            off = features(tmp, config=dict(V2, families={**V2['families'], 'rest': False}))
            switched = off.team('Ajax', 'Eredivisie', CUTOFF, families=['rest', 'xg'])
            with self.assertRaises(ValueError):
                v2.team('Ajax', 'Eredivisie', CUTOFF, families=['odds'])
        self.assertIsNotNone(only['home']['rest'])
        self.assertTrue(all(only['home'][n] is None for n in ('xg', 'shots', 'team', 'squad')))
        self.assertEqual(only['match'], {})
        self.assertIsNone(switched['rest'])
        self.assertIsNotNone(switched['xg'])


class V2SquadTest(unittest.TestCase):
    def test_expected_xi_from_most_starts_skipping_players_who_left(self):
        lines = league_lines()
        # Player 112 starts Ajax's last three matches instead of 111.
        for row in lines[2:]:
            side = 'home' if row['home_team'] == 'Ajax' else 'away' if row['away_team'] == 'Ajax' else None
            if side:
                players = row['lineups'][side]['players']
                players[10][1], players[11][1] = False, True
        # Player 101 leaves: his latest match is for Utrecht, against Ajax on 13 Sep.
        lines[4]['lineups']['away']['players'] = [p for p in lines[4]['lineups']['away']['players']
                                                  if p[0] != '101']
        lines[4]['lineups']['home']['players'][0][0] = '101'
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            xi = features(tmp).expected_xi('Ajax', 'Eredivisie', CUTOFF)['players']
        self.assertIn('112', xi)
        self.assertNotIn('101', xi)
        self.assertEqual(xi, [f'1{n:02d}' for n in range(2, 11)] + ['112', '111'])

    def test_regular_starters_missing_from_the_latest_squad_are_listed(self):
        lines = league_lines()
        lines[4]['lineups']['away']['players'] = [p for p in lines[4]['lineups']['away']['players']
                                                  if p[0] != '103']
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            out = features(tmp).squad('Ajax', 'Eredivisie', CUTOFF)
        self.assertEqual(out['regulars_missing_latest_squad']['players'], ['103'])
        self.assertEqual(out['regulars_missing_latest_squad']['value'], 1)

    def test_values_minutes_and_the_value_ratio(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            out = features(tmp).match('Ajax', 'PSV', 'Eredivisie', CUTOFF)
        ajax, psv = out['home']['squad'], out['away']['squad']
        self.assertEqual(ajax['xi_value']['value'], 1_000_000 * sum(range(1, 12)))
        self.assertAlmostEqual(ajax['xi_value_vs_usual']['value'], 1.0, places=6)
        self.assertAlmostEqual(out['match']['squad_log_value_ratio']['value'],
                               round(__import__('math').log(ajax['xi_value']['value'] / psv['xi_value']['value']),
                                     ff.ROUND), places=5)
        self.assertEqual(ajax['xi_minutes_last_7_days'], {'value': 990.0, 'n': 11})
        self.assertEqual(ajax['xi_minutes_last_14_days'], {'value': 990.0, 'n': 11})

    def test_lineups_older_than_the_limit_are_not_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            out = features(tmp).squad('Ajax', 'Eredivisie', '2027-03-01T12:00:00Z')
        self.assertEqual(out['expected_xi']['players'], [])
        self.assertEqual(out['xi_value'], {'value': None, 'n': 0})


class V2RestTest(unittest.TestCase):
    def test_rest_travel_and_a_european_away_trip(self):
        ucl = match_line(201, 'UCL', '2026-09-17T19:00:00Z', 'Inter', 'Ajax', 1, 1, 1.2, 1.0,
                         season='2026/2027')
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            write(tmp, [ucl], league='UCL')
            v2 = features(tmp)
            out = v2.match('Ajax', 'PSV', 'Eredivisie', CUTOFF)
            psv = out['away']['rest']
        ajax = out['home']['rest']
        self.assertTrue(ajax['european_away_within_days'])
        self.assertEqual(ajax['last_match_league_key'], 'UCL')
        self.assertEqual(ajax['days_since_last_match'], round(2.8125, 3))
        self.assertEqual(ajax['matches_last_7_days'], 2)  # 13 Sep is exactly 7 days back: counted, as in v1
        self.assertEqual(ajax['matches_last_14_days'], 2)
        self.assertAlmostEqual(ajax['travel_km'], round(ff.great_circle_km(STADIUMS['9'][:2], STADIUMS['1'][:2]), 1))
        self.assertFalse(psv['european_away_within_days'])


class V2ContextTest(unittest.TestCase):
    def test_referee_rates_shrunk_towards_the_competition_from_earlier_matches_only(self):
        lines = league_lines()
        lines[0]['venue']['referee_name'] = 'Ref B'
        lines[3]['venue']['referee_name'] = ' ref  b '
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            v2 = features(tmp)
            out = v2.match('Ajax', 'PSV', 'Eredivisie', CUTOFF, referee='Ref B')['match']['context']
            unknown = v2.match('Ajax', 'PSV', 'Eredivisie', CUTOFF)['match']['context']
            early = v2.match('Ajax', 'PSV', 'Eredivisie', '2026-08-30T15:00:00Z', referee='Ref B')
        goals = out['referee']['goals_per_match']
        k = V2['context']['referee_shrinkage_matches']
        prior = (3 + 0 + 5 + 2 + 5) / 5
        self.assertEqual((goals['n'], goals['competition_n']), (2, 5))
        self.assertAlmostEqual(goals['value'], (3 + 2 + k * prior) / (2 + k), places=6)
        self.assertIsNone(unknown['referee']['goals_per_match']['value'])
        self.assertEqual(early['match']['context']['referee']['goals_per_match']['n'], 1)
        self.assertEqual(out['stadium_capacity'], STADIUMS['1'][2])
        self.assertFalse(out['artificial_surface'])
        self.assertAlmostEqual(out['home_attendance_share']['value'], 30000 / STADIUMS['1'][2], places=6)
        self.assertEqual(out['home_attendance_share']['n'], 2)


class V2EuropeTest(unittest.TestCase):
    def test_a_european_fixture_carries_the_domestic_xg_form(self):
        ucl = [match_line(201, 'UCL', '2026-09-17T19:00:00Z', 'Inter', 'Ajax', 1, 1, 1.2, 1.0)]
        histories = {'Eredivisie': history_of(),
                     'UCL': [{'Date': '2026-09-17', 'HomeTeam': 'Inter', 'AwayTeam': 'Ajax'}]}
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            write(tmp, ucl, league='UCL')
            out = features(tmp, histories).team('Ajax', 'UCL', '2026-10-01T19:00:00Z')
        self.assertEqual(out['europe']['domestic_league_key'], 'Eredivisie')
        self.assertFalse(out['europe']['stale'])
        self.assertEqual(out['europe']['xg']['matches_used'], 4)
        self.assertEqual(out['xg']['match_ids'], ['201'])


def dominance_lines(schema='fotmob-features-4'):
    """league_lines with accurate passes (home 400, away 300) and expected points (home 1.5, away 1.2)."""
    lines = league_lines(post={'home_passes_accurate': 400, 'away_passes_accurate': 300,
                               'home_shotmap_xpts': 1.5, 'away_shotmap_xpts': 1.2})
    for row in lines:
        row['schema_version'] = schema
    return lines


class V2DominanceTest(unittest.TestCase):
    """F-dominance (Phase 10 follow-up): Ajax's four matches before CUTOFF are 101 (home, 2-1), 102 (away, 0-0),
    103 (home, 3-2) and 105 (away, 4-1)."""

    def test_performance_minus_results_and_expected_points_minus_points(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, dominance_lines())
            out = features(tmp).team('Ajax', 'Eredivisie', CUTOFF)['dominance']
        xg_share = (1.8 + 1.1 + 2.4 + 2.9) / (2.7 + 1.8 + 4.0 + 3.7)
        # Shots on target, box touches, big chances, corners and accurate passes alternate home/away: 0.5 each.
        performance = (xg_share + 5 * 0.5) / 6 - 0.5
        result = (9 / 13 + 10 / 12) / 2 - 0.5
        self.assertEqual(out['matches_used'], 4)
        self.assertAlmostEqual(out['performance_shares']['xg']['value'], xg_share, places=6)
        self.assertAlmostEqual(out['performance_rating']['value'], performance, places=6)
        self.assertAlmostEqual(out['result_rating']['value'], result, places=6)
        self.assertAlmostEqual(out['dominance']['value'], performance - result, places=5)
        self.assertLess(out['dominance']['value'], 0)  # flattered by its results
        self.assertEqual(out['dominance']['n'], 4)
        self.assertAlmostEqual(out['xpts']['value'], 1.35, places=6)
        self.assertAlmostEqual(out['points']['value'], 2.5, places=6)
        # (1.5 - 3) + (1.2 - 1) + (1.5 - 3) + (1.2 - 3) = -4.6, shrunk over 4 matches plus k = 4.
        self.assertAlmostEqual(out['xpts_minus_points']['value'], -4.6 / 8, places=6)

    def test_a_missing_value_is_counted_and_a_missing_statistic_leaves_the_rating_missing(self):
        lines = dominance_lines()
        lines[2]['post_match']['home_passes_accurate'] = None
        lines[0]['post_match']['home_shotmap_xpts'] = None
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, lines)
            out = features(tmp).team('Ajax', 'Eredivisie', CUTOFF)['dominance']
        self.assertEqual(out['performance_shares']['passes_accurate']['n'], 3)
        self.assertEqual(out['dominance']['n'], 3)
        self.assertEqual(out['xpts']['n'], 3)
        self.assertEqual(out['xpts_minus_points']['n'], 3)
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())  # schema 3 without accurate passes or expected points
            out = features(tmp).team('Ajax', 'Eredivisie', CUTOFF)['dominance']
        self.assertEqual(out['performance_rating'], {'value': None, 'n': 0})
        self.assertEqual(out['dominance'], {'value': None, 'n': 0})
        self.assertIsNotNone(out['result_rating']['value'])
        self.assertEqual(out['xpts_minus_points']['n'], 0)

    def test_later_matches_change_nothing_and_schema_3_and_4_read_alike(self):
        later = match_line(106, 'Eredivisie', CUTOFF, 'Ajax', 'PSV', 0, 5, 0.1, 4.0,
                           post={'home_passes_accurate': 1, 'away_passes_accurate': 900,
                                 'home_shotmap_xpts': 0.0, 'away_shotmap_xpts': 3.0})
        later['schema_version'] = 'fotmob-features-4'
        outs = []
        for lines in (dominance_lines(), dominance_lines() + [later], dominance_lines('fotmob-features-3')):
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, lines)
                outs.append(dump(features(tmp).team('Ajax', 'Eredivisie', CUTOFF)['dominance']))
        self.assertEqual(outs[0], outs[1])
        self.assertEqual(outs[0], outs[2])


class V2DeterminismAndIndependenceTest(unittest.TestCase):
    def test_same_export_and_cutoff_same_output_whatever_the_line_order(self):
        lines = league_lines()
        outs = []
        for seed in (1, 2, 3):
            shuffled = lines[:]
            random.Random(seed).shuffle(shuffled)
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, shuffled)
                outs.append(dump(features(tmp).match('Ajax', 'PSV', 'Eredivisie', CUTOFF, referee='Ref A')))
        self.assertEqual(len(set(outs)), 1)

    def test_changing_every_odds_field_changes_nothing(self):
        """The histories carry football-data.co.uk's odds columns; the features never read them."""
        odds_columns = ('B365H', 'B365D', 'B365A', 'PSH', 'PSD', 'PSA', 'AvgH', 'AvgA', 'B365>2.5', 'AHh')
        outs = []
        for seed in (1, 2):
            rng = random.Random(seed)
            history = [dict(row, **{c: round(rng.uniform(1.01, 20), 2) for c in odds_columns})
                       for row in history_of()]
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, league_lines())
                outs.append(dump(features(tmp, {'Eredivisie': history}).match(
                    'Ajax', 'PSV', 'Eredivisie', CUTOFF, referee='Ref A')))
        self.assertEqual(outs[0], outs[1])

    def test_an_odds_key_anywhere_in_the_export_is_refused(self):
        for where in ('post_match', 'venue'):
            bad = league_lines()
            bad[0][where]['home_odds'] = 1.9
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, bad)
                with self.assertRaises(ValueError):
                    ff.load_export(Path(tmp))


if __name__ == '__main__':
    unittest.main()
