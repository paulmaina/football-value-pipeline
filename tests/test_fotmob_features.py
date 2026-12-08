"""FotMob feature builder (docs/plan.md, Phase 9 step 6): cutoff, staleness, isolation, determinism, parity.

Hand-made exports in a temporary folder, plus one check on the committed store as it is. Nothing here writes to
.football_cache/fotmob or fotmob_collector/.
"""
from __future__ import annotations

import ast
import json
import random
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import fotmob_features as ff

REPO = Path(__file__).resolve().parents[1]
CFG = ff.load_config()


def stats(hg, ag, hxg, axg, **extra):
    post = {'home_goals': hg, 'away_goals': ag, 'home_xg': hxg, 'away_xg': axg, 'home_xgot': hxg * .8,
            'away_xgot': axg * .8, 'home_shots': 12, 'away_shots': 9, 'home_shots_on_target': 5,
            'away_shots_on_target': 3, 'home_big_chances': 2, 'away_big_chances': 1, 'home_big_chances_missed': 1,
            'away_big_chances_missed': 0, 'home_possession': 55, 'away_possession': 45, 'home_corners': 6,
            'away_corners': 3, 'home_fouls': 10, 'away_fouls': 12, 'home_yellow_cards': 1, 'away_yellow_cards': 2,
            'home_red_cards': 0, 'away_red_cards': 0,
            # schema 2
            'home_npxg': hxg, 'away_npxg': axg, 'home_xg_open_play': hxg * .9, 'away_xg_open_play': axg * .9,
            'home_xg_set_play': hxg * .1, 'away_xg_set_play': axg * .1, 'home_touches_opp_box': 25,
            'away_touches_opp_box': 18, 'home_penalty_goals': 0, 'away_penalty_goals': 0}
    post.update(extra)
    return post


def line(match_id, league, season, kickoff, home, away, home_id, away_id, post):
    """An export line with every key the collector's schema 2 wrote, in its order (fotmob-features-2)."""
    return {'schema_version': 'fotmob-features-2', 'match_id': str(match_id), 'league_key': league,
            'fotmob_league_id': '57', 'season': season, 'kickoff_utc': kickoff, 'round': '1',
            'home_fotmob_team_id': home_id, 'away_fotmob_team_id': away_id, 'home_fotmob_name': home,
            'away_fotmob_name': away, 'home_team': home, 'away_team': away, 'post_match': post,
            'source_collected_at_utc': '2026-12-01T12:00:00Z'}


IDS = {'Ajax': '1', 'PSV': '2', 'Twente': '3', 'Utrecht': '4', 'Ajax UCL': '1', 'Inter': '9'}
LEAGUE = [  # (id, kickoff, home, away, hg, ag, hxg, axg)
    (101, '2026-08-09T14:30:00Z', 'Ajax', 'PSV', 2, 1, 1.8, 0.9),
    (102, '2026-08-16T12:15:00Z', 'Twente', 'Ajax', 0, 0, 0.7, 1.1),
    (103, '2026-08-23T18:00:00Z', 'Ajax', 'Utrecht', 3, 2, 2.4, 1.6),
    (104, '2026-08-30T14:30:00Z', 'PSV', 'Twente', 1, 1, 1.5, 1.2),
    (105, '2026-09-13T14:30:00Z', 'Utrecht', 'Ajax', 1, 4, 0.8, 2.9),
]


def league_lines(rows=LEAGUE, names=None):
    names = names or {}
    return [line(i, 'Eredivisie', '2026/2027', k, names.get(h, h), names.get(a, a), IDS[h], IDS[a],
                 stats(hg, ag, hx, ax)) for i, k, h, a, hg, ag, hx, ax in rows]


def history_of(rows=LEAGUE):
    return [{'Date': k[:10], 'HomeTeam': h, 'AwayTeam': a} for _, k, h, a, *_ in rows]


def write(folder, lines, league='Eredivisie', season='2026-2027'):
    path = Path(folder) / league / f'{season}.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(x, separators=(',', ':')) + '\n' for x in lines), encoding='utf-8')
    return path


def write_prematch(folder, entries, month='2026-09'):
    path = Path(folder) / 'prematch' / f'{month}.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(x) + '\n' for x in entries), encoding='utf-8')


def capture(match_id, kickoff, captured, home_id='1', away_id='2', **extra):
    entry = {'schema_version': 'fotmob-prematch-2', 'match_id': str(match_id), 'league_key': 'Eredivisie',
             'season': '2026/2027', 'kickoff_utc': kickoff, 'home_fotmob_team_id': home_id,
             'away_fotmob_team_id': away_id, 'captured_at_utc': captured, 'minutes_before_kickoff': 60.0,
             'injured': [{'player_id': '7', 'name': 'A Player', 'team_side': 'home', 'reason': 'Knee injury',
                          'expected_return': 'Late December'},
                         {'player_id': '8', 'name': 'B Player', 'team_side': 'away', 'reason': 'Hamstring',
                          'expected_return': 'Doubtful'}],
             'suspended': [], 'doubtful': [], 'lineup': 'predicted',
             'lineups': {'home': {'formation': '4-3-3', 'starters': []}, 'away': {'formation': None, 'starters': []}}}
    entry.update(extra)
    return entry


def builder(folder, history=None, **cfg):
    return ff.FotmobFeatures.from_export(Path(folder), {'Eredivisie': history if history is not None else history_of()},
                                         {**CFG, **cfg})


CUTOFF = '2026-09-20T14:30:00Z'


class ConfigTest(unittest.TestCase):
    def test_committed_config_is_complete_and_unfitted(self):
        self.assertEqual(CFG['xg_shrinkage_matches'], 0)
        self.assertEqual(set(ff.CONFIG_KEYS) - set(CFG), set())

    def test_a_missing_or_bad_setting_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'c.json'
            for bad in ({k: v for k, v in CFG.items() if k != 'window'}, {**CFG, 'window': 0},
                        {**CFG, 'xg_shrinkage_matches': -1}, {**CFG, 'congestion_days': []}):
                path.write_text(json.dumps(bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    ff.load_config(path)


class FeaturesTest(unittest.TestCase):
    def test_rolling_means_for_and_against_with_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            out = builder(tmp).as_of('Ajax', 'Eredivisie', CUTOFF, window=4)
        self.assertFalse(out['stale'])
        f = out['features']
        self.assertEqual(f['matches_used'], 4)
        self.assertEqual(f['match_ids'], ['101', '102', '103', '105'])
        self.assertEqual(f['xg_for'], {'mean': round((1.8 + 1.1 + 2.4 + 2.9) / 4, 6), 'n': 4})
        self.assertEqual(f['xg_against'], {'mean': round((0.9 + 0.7 + 1.6 + 0.8) / 4, 6), 'n': 4})
        self.assertEqual(f['goals_for'], {'mean': (2 + 0 + 3 + 4) / 4, 'n': 4})
        self.assertEqual(f['shots_for']['mean'], (12 + 9 + 12 + 9) / 4)
        self.assertEqual(f['latest_match_utc'], '2026-09-13T14:30:00Z')
        self.assertEqual(f['xg_for_shrunk']['mean'], f['xg_for']['mean'])  # no shrinkage in this PR
        self.assertEqual(out['absences'], {'status': ff.NOT_CAPTURED})

    def test_window_keeps_the_last_n_and_counts_missing_values_apart(self):
        rows = league_lines()
        rows[-1]['post_match']['away_xgot'] = None  # Ajax's xGOT missing in its latest match
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, rows)
            f = builder(tmp).as_of('Ajax', 'Eredivisie', CUTOFF, window=2)['features']
        self.assertEqual(f['match_ids'], ['103', '105'])
        self.assertEqual(f['xgot_for'], {'mean': round(2.4 * .8, 6), 'n': 1})
        self.assertEqual(f['xg_for']['n'], 2)

    def test_shrinkage_towards_goals_form(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            f = builder(tmp, xg_shrinkage_matches=2).as_of('Ajax', 'Eredivisie', CUTOFF, window=2)['features']
        xg, goals = (2.4 + 2.9) / 2, (3 + 4) / 2
        self.assertAlmostEqual(f['xg_for_shrunk']['mean'], (2 * xg + 2 * goals) / 4, places=6)
        self.assertEqual(f['xg_for_shrunk']['shrinkage_matches'], 2)

    def test_congestion_across_competitions_by_fotmob_team_id(self):
        ucl = [line(901, 'UCL', '2026/2027', '2026-09-16T19:00:00Z', 'AFC Ajax', 'Inter', '1', '9', stats(1, 2, 1.0, 1.4)),
               line(902, 'UCL', '2026/2027', '2026-09-20T12:00:00Z', 'AFC Ajax', 'Inter', '1', '9', stats(1, 1, 1., 1.))]
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            write(tmp, ucl, 'UCL')
            f = builder(tmp).as_of('Ajax', 'Eredivisie', CUTOFF)['features']
        congestion = f['congestion']
        # 902 kicked off 2.5 hours before the cutoff: not finished by the rule, so never counted.
        self.assertEqual(congestion['last_match_utc'], '2026-09-16T19:00:00Z')
        self.assertEqual(congestion['last_match_league_key'], 'UCL')
        self.assertEqual(congestion['days_since_last_match'], round((3 * 24 + 19.5) / 24, 3))
        self.assertEqual(congestion['matches_last_7_days'], 2)  # 13 Sep league, 16 Sep UCL
        self.assertEqual(congestion['matches_last_14_days'], 2)
        self.assertEqual(congestion['competitions'], ['Eredivisie', 'UCL'])
        self.assertEqual(f['match_ids'][-1], '105')  # rolling means stay league only


class CutoffTest(unittest.TestCase):
    def test_matches_at_or_after_the_cutoff_never_change_anything(self):
        later = LEAGUE + [(106, '2026-09-20T14:30:00Z', 'Ajax', 'Twente', 5, 0, 4.0, 0.1),
                          (107, '2026-09-27T14:30:00Z', 'PSV', 'Ajax', 0, 6, 0.2, 5.0)]
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            write(a, league_lines())
            write(b, league_lines(later))
            before = builder(a).as_of('Ajax', 'Eredivisie', CUTOFF)
            after = builder(b, history_of(later)).as_of('Ajax', 'Eredivisie', CUTOFF)
        self.assertEqual(before, after)

    def test_a_match_finishing_at_or_after_the_cutoff_is_never_used(self):
        rows = LEAGUE + [(106, '2026-09-19T22:30:00Z', 'Ajax', 'Twente', 5, 0, 4.0, 0.1)]
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines(rows))
            b = builder(tmp, history_of(rows))
            # Kicked off 22:30, so by the 180-minute rule finished 01:30: a 01:00 cutoff can't use it.
            early = b.as_of('Ajax', 'Eredivisie', '2026-09-20T01:30:00Z')
            late = b.as_of('Ajax', 'Eredivisie', '2026-09-20T01:30:01Z')
        self.assertTrue(early['stale'])
        self.assertIsNone(early['features'])
        self.assertEqual(early['missing'], [{'date': '2026-09-19', 'home_team': 'Ajax', 'away_team': 'Twente'}])
        self.assertFalse(late['stale'])
        self.assertEqual(late['features']['match_ids'][-1], '106')

    def test_history_on_the_cutoff_day_is_not_part_of_the_window(self):
        # In the harness the fixture's own result sits in the history; its day is the cutoff's day.
        rows = LEAGUE + [(106, CUTOFF, 'Ajax', 'Twente', 5, 0, 4.0, 0.1)]
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines(rows))
            out = builder(tmp, history_of(rows)).as_of('Ajax', 'Eredivisie', CUTOFF)
        self.assertFalse(out['stale'])
        self.assertNotIn('106', out['features']['match_ids'])

    def test_only_captures_made_before_the_cutoff_count_newest_first(self):
        kickoff = CUTOFF
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            write_prematch(tmp, [
                capture(106, kickoff, '2026-09-20T12:00:00Z'),
                capture(106, kickoff, '2026-09-20T13:30:00Z', injured=[]),
                capture(106, kickoff, kickoff, suspended=[{'player_id': '5', 'name': 'Late', 'team_side': 'home'}]),
                capture(105, '2026-09-13T14:30:00Z', '2026-09-13T13:00:00Z', home_id='4', away_id='1'),
            ])
            b = builder(tmp)
            out = b.absences('Ajax', 'Eredivisie', CUTOFF)
            first = b.absences('Ajax', 'Eredivisie', '2026-09-20T12:30:00Z')
            none = b.absences('Ajax', 'Eredivisie', '2026-09-20T11:00:00Z')
            other = b.absences('Ajax', 'Eredivisie', CUTOFF, match_id='999')
        self.assertEqual(out['status'], ff.CAPTURED)
        self.assertEqual(out['captured_at_utc'], '2026-09-20T13:30:00Z')  # the one at the cutoff is never used
        self.assertEqual((out['injured'], out['suspended'], out['captures_before_cutoff']), ([], [], 2))
        self.assertEqual(first['injured'], [{'player_id': '7', 'name': 'A Player', 'reason': 'Knee injury',
                                             'expected_return': 'Late December'}])  # home side only
        self.assertEqual(first['side'], 'home')
        # 105's capture is about a match already played by the cutoff: never offered as this fixture's news.
        self.assertEqual(none, {'status': ff.NOT_CAPTURED})
        self.assertEqual(other, {'status': ff.NOT_CAPTURED})


class AliasAbsencesTest(unittest.TestCase):
    """Step 8: team IDs from fotmob_team_aliases.json, and a capture narrowed to the fixture's side and kickoff."""

    def aliases(self, tmp):
        path = Path(tmp) / 'aliases.json'
        path.write_text(json.dumps({'schema_version': 1, 'leagues': {'Eredivisie': {
            '1': {'fotmob_name': 'Ajax Amsterdam', 'pipeline_name': 'Ajax', 'source': 'exact'},
            '9': {'fotmob_name': 'NAC Breda', 'pipeline_name': 'NAC Breda', 'source': 'reviewed'}}}}),
            encoding='utf-8')
        return ff.load_aliases(path)

    def test_alias_file_maps_pipeline_names_to_team_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            aliases = self.aliases(tmp)
        self.assertEqual(aliases[('Eredivisie', 'Ajax')], frozenset({'1'}))
        self.assertNotIn(('Eredivisie', 'Ajax Amsterdam'), aliases)  # FotMob names are never pipeline names
        committed = ff.load_aliases()
        self.assertTrue(committed)
        self.assertTrue(all(isinstance(i, str) for ids in committed.values() for i in ids))

    def test_a_team_with_no_stored_match_is_found_through_the_alias_file(self):
        kickoff = CUTOFF
        with tempfile.TemporaryDirectory() as tmp:
            write_prematch(tmp, [capture(201, kickoff, '2026-09-20T12:00:00Z', home_id='9', away_id='1')])
            b = ff.FotmobFeatures(ff.FotmobStore([], {}), None, CFG, ff.load_prematch(Path(tmp)), self.aliases(tmp))
            nac = b.absences('NAC Breda', 'Eredivisie', CUTOFF)
            unknown = b.absences('Utrecht', 'Eredivisie', CUTOFF)
            wrong_side = b.absences('Ajax', 'Eredivisie', CUTOFF, side='home')
            right_side = b.absences('Ajax', 'Eredivisie', CUTOFF, side='away')
        self.assertEqual((nac['status'], nac['side'], nac['match_id']), (ff.CAPTURED, 'home', '201'))
        self.assertEqual(unknown, {'status': ff.NOT_CAPTURED})
        self.assertEqual(wrong_side, {'status': ff.NOT_CAPTURED})
        self.assertEqual(right_side['injured'][0]['name'], 'B Player')

    def test_kickoff_narrows_to_the_fixture_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_prematch(tmp, [capture(301, '2026-09-20T14:30:00Z', '2026-09-20T09:00:00Z'),
                                 capture(302, '2026-09-23T18:00:00Z', '2026-09-20T10:00:00Z')])  # a later match
            b = ff.FotmobFeatures(ff.FotmobStore([], {}), None, CFG, ff.load_prematch(Path(tmp)), self.aliases(tmp))
            loose = b.absences('Ajax', 'Eredivisie', '2026-09-20T11:00:00Z')
            narrow = b.absences('Ajax', 'Eredivisie', '2026-09-20T11:00:00Z', kickoff_utc='2026-09-20T14:30:00Z',
                                kickoff_tolerance_hours=6)
        self.assertEqual(loose['match_id'], '302')  # newest capture of any match not yet kicked off
        self.assertEqual(narrow['match_id'], '301')


class StalenessTest(unittest.TestCase):
    def test_a_missing_match_makes_the_window_stale_and_listed(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, [x for x in league_lines() if x['match_id'] != '102'])
            out = builder(tmp).as_of('Ajax', 'Eredivisie', CUTOFF)
            psv = builder(tmp).as_of('PSV', 'Eredivisie', CUTOFF)
        self.assertTrue(out['stale'])
        self.assertEqual(out['stale_reason'], ff.STALE_MISSING)
        self.assertEqual(out['missing'], [{'date': '2026-08-16', 'home_team': 'Twente', 'away_team': 'Ajax'}])
        self.assertIsNone(out['features'])
        self.assertFalse(psv['stale'])  # PSV's window doesn't contain 102

    def test_short_history_is_fresh_with_the_count_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            out = builder(tmp).as_of('PSV', 'Eredivisie', CUTOFF, window=8)
        self.assertFalse(out['stale'])
        self.assertEqual((out['history_matches'], out['features']['matches_used']), (2, 2))

    def test_no_history_or_no_matches_is_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            b = ff.FotmobFeatures.from_export(Path(tmp), {}, CFG)
            self.assertEqual(b.as_of('Ajax', 'Eredivisie', CUTOFF)['stale_reason'], ff.STALE_NO_HISTORY)
            out = builder(tmp).as_of('Feyenoord', 'Eredivisie', CUTOFF)
        self.assertEqual((out['stale'], out['stale_reason'], out['features']), (True, ff.STALE_NO_MATCHES, None))

    def test_unresolved_pipeline_names_are_skipped_counted_and_make_the_window_stale(self):
        rows = league_lines()
        rows[1]['home_team'] = None  # Twente unresolved
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, rows)
            store = ff.load_export(Path(tmp))
            out = builder(tmp).as_of('Ajax', 'Eredivisie', CUTOFF)
        self.assertEqual(store.summary['skipped'], {'unresolved_pipeline_name': 1})
        self.assertEqual(store.summary['unresolved_team_sides'], {'Eredivisie': 1})
        self.assertEqual(store.summary['matches_by_league_season'], {'Eredivisie 2026/2027': 5})
        self.assertEqual(store.summary['matches_read'], 4)
        self.assertTrue(out['stale'])

    def test_kickoff_date_may_differ_by_the_tolerance_only(self):
        history = history_of()
        history[4] = {**history[4], 'Date': '2026-09-14'}  # local date a day after the UTC kickoff date
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            self.assertFalse(builder(tmp, history).as_of('Ajax', 'Eredivisie', CUTOFF)['stale'])
            history[4] = {**history[4], 'Date': '2026-09-15'}
            self.assertTrue(builder(tmp, history).as_of('Ajax', 'Eredivisie', CUTOFF)['stale'])


class IsolationTest(unittest.TestCase):
    def test_odds_like_keys_are_refused_anywhere(self):
        for where, key in (('top', 'home_odds'), ('top', 'win_probability'), ('post', 'away_predicted_xg'),
                           ('post', 'home_momentum'), ('top', 'betting_tips')):
            rows = league_lines()
            (rows[0] if where == 'top' else rows[0]['post_match'])[key] = 1.9
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, rows)
                with self.assertRaisesRegex(ValueError, 'odds-like key'):
                    ff.load_export(Path(tmp))

    def test_odds_like_keys_in_prematch_captures_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, league_lines())
            write_prematch(tmp, [capture(106, CUTOFF, '2026-09-20T12:00:00Z', odds={'home': 1.5})])
            with self.assertRaisesRegex(ValueError, 'odds-like key'):
                ff.load_prematch(Path(tmp))

    def test_fields_outside_the_allowlist_never_reach_the_features(self):
        rows = league_lines()
        moved = league_lines()
        for x in moved:
            x['post_match'].update(home_possession=99, away_corners=40, home_fouls=1, home_red_cards=3)
            x.update(home_fotmob_name='Other', round='99', source_collected_at_utc='2030-01-01T00:00:00Z',
                     referee='Someone')
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            write(a, rows)
            write(b, moved)
            self.assertEqual(builder(a).as_of('Ajax', 'Eredivisie', CUTOFF),
                             builder(b).as_of('Ajax', 'Eredivisie', CUTOFF))

    def test_schema_errors_are_refused(self):
        for change in (lambda x: x.update(schema_version='fotmob-features-0'), lambda x: x.pop('kickoff_utc'),
                       lambda x: x['post_match'].pop('home_xg'), lambda x: x['post_match'].update(home_xg='1.2'),
                       lambda x: x.update(league_key='EPL')):
            rows = league_lines()
            change(rows[0])
            with tempfile.TemporaryDirectory() as tmp:
                write(tmp, rows)
                with self.assertRaises(ValueError):
                    ff.load_export(Path(tmp))

    def test_reader_and_writer_share_the_guard_and_fields(self):
        sys.path.insert(0, str(REPO / 'fotmob_collector'))
        try:
            from football_research import features, timing
        finally:
            sys.path.remove(str(REPO / 'fotmob_collector'))
        self.assertEqual(ff.FORBIDDEN_KEY.pattern, features.FORBIDDEN_KEY.pattern)
        self.assertEqual(ff.SCHEMA_VERSION, features.SCHEMA_VERSION)
        self.assertLessEqual(set(ff.IDENTITY_FIELDS), set(features.ALLOWED_KEYS))
        self.assertLessEqual(set(ff.POST_MATCH_FIELDS), set(features.POST_MATCH_KEYS))
        self.assertEqual(ff.POST_MATCH, features.POST_MATCH)
        self.assertIn(timing.PREMATCH_SCHEMA_VERSION, ff.PREMATCH_SCHEMAS)
        self.assertEqual(ff.PREMATCH, timing.PREMATCH_DIR)
        for key in (*ff.IDENTITY_FIELDS, *ff.POST_MATCH_FIELDS, *ff.PREMATCH_FIELDS):
            self.assertIsNone(ff.FORBIDDEN_KEY.search(key), key)


class Schema3Test(unittest.TestCase):
    """Export schema 3 (plan Phase 10 step 1) appends blocks; the fields read here are the same as in schema 2."""

    @staticmethod
    def as_schema_3(row):
        out = dict(row, schema_version='fotmob-features-3')
        out.pop('source_collected_at_utc')
        out['post_match'] = dict(row['post_match'], home_shots_inside_box=9, away_shots_inside_box=4, attendance=1)
        out['lineups'] = {'lineup_type': 'standard', 'home': {'team_id': row['home_fotmob_team_id'],
                          'formation': '4-3-3', 'average_starter_age': 26.0, 'total_starter_market_value': 1,
                          'players': [['7', True, 11, 24, 1000, 90, None, None]]},
                          'away': {'team_id': row['away_fotmob_team_id'], 'formation': None,
                                   'average_starter_age': None, 'total_starter_market_value': None, 'players': []}}
        out['venue'] = {'referee_name': 'R', 'referee_id': None, 'stadium_name': 'S', 'stadium_city': None,
                        'stadium_country': None, 'stadium_lat': 52.0, 'stadium_long': 4.9, 'stadium_capacity': 1,
                        'stadium_surface': 'grass'}
        out['weather'] = None
        out['source_collected_at_utc'] = row['source_collected_at_utc']
        return out

    def test_schema_3_reads_exactly_as_schema_2(self):
        rows = league_lines()
        with tempfile.TemporaryDirectory() as two, tempfile.TemporaryDirectory() as three:
            write(two, rows)
            write(three, [self.as_schema_3(r) for r in rows])
            outs = [json.dumps(builder(folder).as_of('Ajax', 'Eredivisie', CUTOFF), sort_keys=True)
                    for folder in (two, three)]
        self.assertEqual(outs[0], outs[1])

    def test_an_odds_key_inside_a_schema_3_block_is_refused(self):
        bad = self.as_schema_3(league_lines()[0])
        bad['lineups']['home']['odds'] = 1.5
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, [bad])
            with self.assertRaises(ValueError):
                ff.load_export(Path(tmp))

    def test_an_unknown_schema_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, [dict(league_lines()[0], schema_version='fotmob-features-9')])
            with self.assertRaises(ValueError):
                ff.load_export(Path(tmp))


class DeterminismTest(unittest.TestCase):
    def test_same_export_and_cutoff_same_output_whatever_the_line_order(self):
        rows = league_lines()
        shuffled = rows[:]
        random.Random(7).shuffle(shuffled)
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            write(a, rows)
            write(b, shuffled)
            outs = [json.dumps(builder(folder).as_of(team, 'Eredivisie', CUTOFF), sort_keys=True)
                    for folder in (a, a, b) for team in ('Ajax', 'PSV')]
        self.assertEqual(outs[0:2], outs[2:4])
        self.assertEqual(outs[0:2], outs[4:6])


class ParityTest(unittest.TestCase):
    """Harness view (the whole export and history, cut at each cutoff) = live view (only what existed then)."""

    def check(self, lines, history, teams, cutoffs, league='Eredivisie'):
        with tempfile.TemporaryDirectory() as tmp:
            full = Path(tmp) / 'full'
            for (lg, season), group in _groups(lines).items():
                write(full, group, lg, season)
            harness = ff.FotmobFeatures.from_export(full, {league: history}, CFG)
            for cutoff in cutoffs:
                stamp = ff.utc(cutoff)
                live_dir = Path(tmp) / stamp.strftime('%Y%m%d%H%M')
                known = [x for x in lines if ff.utc(x['kickoff_utc']) < stamp]
                for (lg, season), group in _groups(known).items():
                    write(live_dir, group, lg, season)
                live_history = [r for r in history if str(r['Date'])[:10] < stamp.date().isoformat()]
                live = ff.FotmobFeatures.from_export(live_dir, {league: live_history}, CFG)
                for team in teams:
                    self.assertEqual(harness.as_of(team, league, cutoff), live.as_of(team, league, cutoff),
                                     (team, cutoff))

    def test_hand_made(self):
        self.check(league_lines(), history_of(), ('Ajax', 'PSV', 'Twente', 'Utrecht'),
                   ('2026-08-20T12:00:00Z', '2026-08-30T15:00:00Z', CUTOFF))

    def test_committed_eredivisie_store(self):
        # The committed store as it is: its own matches as the history, so every window is complete.
        lines = [json.loads(t) for p in sorted((REPO / '.football_cache' / 'fotmob' / 'Eredivisie').glob('*.jsonl'))
                 for t in p.read_text(encoding='utf-8').splitlines() if t.strip()]
        lines = [x for x in lines if x['home_team'] and x['away_team']]
        if len(lines) < 50:
            self.skipTest('Eredivisie not in the committed store')
        history = [{'Date': x['kickoff_utc'][:10], 'HomeTeam': x['home_team'], 'AwayTeam': x['away_team']}
                   for x in lines]
        kickoffs = sorted(x['kickoff_utc'] for x in lines)
        cutoffs = [kickoffs[len(kickoffs) // 3], kickoffs[2 * len(kickoffs) // 3]]
        teams = sorted({x['home_team'] for x in lines if x['kickoff_utc'] < cutoffs[0]})[:6]
        self.check(lines, history, teams, cutoffs)
        b = ff.FotmobFeatures(ff.load_export(), {'Eredivisie': history}, CFG)
        out = b.as_of(teams[0], 'Eredivisie', cutoffs[1])
        self.assertFalse(out['stale'])
        self.assertEqual(out['features']['matches_used'], CFG['window'])


def _groups(lines):
    groups = {}
    for x in lines:
        groups.setdefault((x['league_key'], x['season'].replace('/', '-')), []).append(x)
    return groups


class CoverageReportTest(unittest.TestCase):
    def test_store_section_counts_fresh_and_stale_teams(self):
        clock = datetime(2026, 9, 21, 9, tzinfo=timezone.utc)
        predictions = [
            {'league': 'Eredivisie', 'model_home_team': 'Ajax', 'model_away_team': 'PSV', 'home_team': 'AFC Ajax',
             'away_team': 'PSV Eindhoven', 'kickoff_utc': CUTOFF},
            {'league': 'Eredivisie', 'model_home_team': 'Ajax', 'model_away_team': 'PSV', 'kickoff_utc': CUTOFF},
            {'league': 'Eredivisie', 'model_home_team': 'Twente', 'model_away_team': 'Feyenoord',
             'kickoff_utc': '2026-09-22T18:00:00Z'},
            {'league': 'UEFA Champions League', 'model_home_team': 'Inter', 'model_away_team': 'AFC Ajax',
             'kickoff_utc': '2026-09-23T19:00:00Z'},
            {'league': 'Eredivisie', 'model_home_team': 'Ajax', 'model_away_team': 'PSV',
             'kickoff_utc': '2026-08-01T12:00:00Z'},  # outside the week
        ]
        rows = [x for x in league_lines() if x['match_id'] != '104']  # Twente's window incomplete
        rows[0]['away_team'] = None
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, rows)

            def loader(key, now):
                if key == 'UCL':
                    raise FileNotFoundError('no UCL cache')
                return history_of([r for r in LEAGUE if r[0] != 101])

            summary = ff.store_coverage(predictions, clock, Path(tmp), loader)
        self.assertEqual(summary['fixtures'], 3)
        self.assertEqual(summary['teams_by_league']['Eredivisie'], {'teams': 4, 'fresh': 1, 'stale': 3})  # Ajax fresh; PSV, Twente (104), Feyenoord stale
        self.assertEqual(summary['teams_by_league']['UCL'], {'no history': 2, 'teams': 2})
        self.assertIn('UCL', summary['history_failures'])
        self.assertEqual(summary['store']['unresolved_team_sides'], {'Eredivisie': 1})
        text = '\n'.join(ff.report_lines(summary))
        self.assertIn('## FotMob store (report only)', text)
        self.assertIn('| Eredivisie | 2026/2027 | 4 |', text)
        self.assertIn('| Eredivisie | 4 | 1 | 3 | 0 |', text)
        self.assertIn('Unresolved team sides: Eredivisie 1 (1 matches skipped).', text)
        self.assertIn('Training history for UCL unavailable', text)
        self.assertIn('unavailable', '\n'.join(ff.report_lines(None)))


class TrainingHistoryTest(unittest.TestCase):
    """The real ``training_history``: the pipeline's season loader, then the BBS and API-Football steps."""

    def test_bbs_combined_rows_go_through_combined_training_history(self):
        # combined_training_history reads Season on every baseline row once BBS has combined rows for the league:
        # a baseline without it raised KeyError for EPL, LaLiga, Bundesliga, SerieA and Ligue1 (3 Dec 2026 fix).
        import warnings
        from bbs_data import Store, normal_match
        from bbs_integration import build_dataset, write_dataset
        from tests.test_bbs_data import NOW, base, match
        added = match('m2', '2026-10-12', 1)
        added['home'], added['away'] = {'id': 'a1', 'name': 'Arsenal'}, {'id': 'a2', 'name': 'Chelsea FC'}
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / '.football_cache'
            store = Store(cache / 'bbs' / 'state')
            try:
                for row in (match(), added):
                    value = normal_match(row, 'EPL', NOW.isoformat(), {})
                    value['requested_season'] = 2026
                    store.put('match', 'EPL', row['id'], NOW.isoformat(), value)
                data = build_dataset(store, base(), NOW.isoformat(), {'EPL': {'a2': 'Chelsea'}})
            finally:
                store.close()
            data['report']['collection'] = {'status': 'complete'}
            write_dataset(data, cache / 'bbs' / 'combined')
            (cache / '2627_E0.csv').write_text('Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\n'
                                               'E0,04/10/2026,Chelsea,Man United,0,0\n'
                                               'E0,10/10/2026,Man United,Arsenal,2,1\n', encoding='utf-8')
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', RuntimeWarning)  # the five earlier seasons aren't in this cache
                history = ff.training_history('EPL', NOW + timedelta(hours=1), cache)
        rows = history[['HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'Season', 'bbs_match_id']].to_dict('records')
        self.assertEqual([(r['HomeTeam'], r['AwayTeam'], r['FTHG'], r['FTAG'], r['Season']) for r in rows],
                         [('Chelsea', 'Man United', 0, 0, '2627'), ('Man United', 'Arsenal', 2, 1, '2627'),
                          ('Arsenal', 'Chelsea', 1, 1, '2627')])
        self.assertEqual([r['bbs_match_id'] for r in rows[1:]], ['m1', 'm2'])  # matched, then added by BBS
        self.assertEqual(ff.history_rows(history)[-1], (datetime(2026, 10, 12).date(), 'Arsenal', 'Chelsea'))

    def test_matches_the_pipeline_history_path_for_every_domestic_league(self):
        # Parity on the committed cache at a fixed clock: the frame the live forecast run trains on
        # (FootballValuePipelineV2._history_for_league with the CLI's default domestic season count).
        import argparse
        import league_registry
        import pandas as pd
        from football_value_pipeline_v2_standalone import LEAGUES, FootballValuePipelineV2, history_windows
        cache = REPO / '.football_cache'
        clock = ff.utc('2026-12-03T06:00:00Z')
        seasons = history_windows(argparse.Namespace(seasons_back=None, domestic_seasons_back=None))
        pipeline = FootballValuePipelineV2(cache_dir=cache, live_odds=False,
                                           domestic_seasons_back=seasons['domestic_seasons_back'])
        columns = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'Season']

        def frame(history):
            out = history[columns].copy()
            out['Date'] = pd.to_datetime(out['Date']).dt.normalize()
            out[['FTHG', 'FTAG']] = out[['FTHG', 'FTAG']].astype(int)
            out['Season'] = out['Season'].astype(str)
            return out.sort_values(columns[:3]).reset_index(drop=True)

        domestic = [x.key for x in league_registry.REGISTRY if x.refresh_method == league_registry.FOOTBALL_DATA_UK]
        self.assertEqual(len(domestic), 8)
        for key in domestic:
            with self.subTest(league=key):
                ours = frame(ff.training_history(key, clock, cache))
                theirs = frame(pipeline._history_for_league(LEAGUES[key], clock))
                self.assertGreater(len(ours), 1000)
                pd.testing.assert_frame_equal(ours, theirs)


class NothingLiveReadsItTest(unittest.TestCase):
    # The weekly review (report only), offline research: research candidate C6F-xG (research_xg.py) and the harness
    # that scores it (Phase 9 step 7), the master Heads-up's absences (display only, step 8), and C6S2 (Phase 12 B8.5,
    # 8 Dec 2026: the research shortlist's domestic no-loss probabilities, frozen in each forecast at enrich time).
    # Inside functions only.
    READERS = ('performance_tracking.py', 'research_xg.py', 'evaluation_harness.py', 'master_heads_up.py',
               'research_no_loss_live.py')

    def test_only_the_weekly_review_offline_research_and_the_heads_up_import_it_inside_a_function(self):
        for path in REPO.glob('*.py'):
            if path.name == 'fotmob_features.py':
                continue
            tree = ast.parse(path.read_text(encoding='utf-8'))
            module_level = {a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names}
            module_level |= {n.module for n in tree.body if isinstance(n, ast.ImportFrom) and n.module}
            anywhere = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            anywhere |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
            self.assertNotIn('fotmob_features', module_level, path.name)
            if path.name not in self.READERS:
                self.assertNotIn('fotmob_features', anywhere, path.name)

    def test_importing_it_loads_no_pipeline_research_or_shortlist_module(self):
        code = ('import sys, fotmob_features; '
                "print(sorted(m for m in ('football_value_pipeline_v2_standalone', 'team_research', "
                "'profit_shortlist', 'master_shortlist', 'pandas') if m in sys.modules))")
        out = subprocess.run([sys.executable, '-c', code], cwd=REPO, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, check=True)
        self.assertEqual(out.stdout.strip(), '[]')


if __name__ == '__main__':
    unittest.main()
