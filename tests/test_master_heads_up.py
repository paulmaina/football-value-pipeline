"""Heads-up on the master's picks (Paul, 30 Nov 2026; docs/plan.md Phase 4e): display and reporting only."""
from __future__ import annotations

import contextlib
import copy
import json
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

import master_heads_up as hu
import pinned_runs
from slow import slow

HEADS_UP_RUN = '4e930c48e895b7d0'

CONFIG = hu.load_config()
M = hu.MINUS
KICK = '2026-12-05T15:00:00+00:00'  # a Saturday


def team(rest=None, nearby=(), table=None, status='available', last=None):
    return {'rest_days': rest, 'last_match_utc': last, 'nearby': list(nearby), 'table': table,
            'table_reason': None if table else 'no results this season', 'rest_reason': None if rest is not None else 'x',
            'upcoming_source': {'status': status, 'reason': None if status == 'available' else 'offline'}}


def near(competition, days, when, kickoff='2026-12-03T20:00Z'):
    return {'kind': 'european', 'competition': competition, 'slug': 'uefa.champions', 'kickoff_utc': kickoff,
            'days': days, 'when': when}


def standing(position, points=30, ntp=False, fighting=(), title=1, europe=0, drop=10, in_europe=True):
    return {'position': position, 'points': points, 'played': 13, 'teams': 20, 'remaining': 25,
            'points_from_title': title, 'points_from_europe': europe, 'points_above_drop': drop,
            'lead': 2 if position == 1 else None, 'in_europe': in_europe, 'in_drop_zone': False,
            'fighting': list(fighting), 'nothing_to_play_for': ntp}


def inputs(home=None, away=None, offer=None, league='Premier League'):
    row = pick()
    from performance_tracking import fixture_key
    return {'version': hu.VERSION, 'config': copy.deepcopy(CONFIG),
            'fixtures': {fixture_key(row): {'league': league, 'home': home or team(), 'away': away or team()}},
            'offers': {hu.offer_key(row): offer or {'selection_fair': None, 'earliest_fair': None,
                                                    'reason': 'no earlier quote'}}}


def pick(**overrides):
    row = {'league': 'Premier League', 'home_team': 'Arsenal', 'away_team': 'Brentford', 'kickoff_utc': KICK,
           'market': 'Home win', 'handicap_side': None, 'handicap_line': None, 'gap_points': 0.0,
           'new_master_decision': 'SHORTLISTED'}
    row.update(overrides)
    return row


class DaysAndCompetitionsTest(unittest.TestCase):
    def test_rest_days_are_elapsed_whole_days_across_midnight_utc(self):
        self.assertEqual(hu.whole_days('2026-12-01T23:30:00Z', '2026-12-05T00:30:00Z'), 3)  # 4 calendar dates apart
        self.assertEqual(hu.whole_days('2026-12-02T00:30:00Z', '2026-12-04T23:30:00Z'), 2)  # 2 dates, 2.96 days
        self.assertEqual(hu.whole_days('2026-12-05T15:00:00Z', '2026-12-02T20:00:00Z'), 2)  # order does not matter
        self.assertEqual(hu.whole_days('2026-12-04T22:00:00-02:00', '2026-12-06T00:00:00Z'), 1)  # offsets to UTC
        self.assertIsNone(hu.whole_days(None, KICK))

    def test_european_and_cup_detection(self):
        self.assertEqual(hu.competition('uefa.champions', CONFIG), ('european', 'UCL'))
        self.assertEqual(hu.competition('uefa.europa.conf', CONFIG), ('european', 'UECL'))
        self.assertEqual(hu.competition('eng.league_cup', CONFIG), ('cup', 'League Cup'))
        self.assertEqual(hu.competition('ger.dfb_pokal', CONFIG), ('cup', 'DFB-Pokal'))
        self.assertEqual(hu.competition('sco.cis', CONFIG), ('cup', 'sco.cis'))  # unknown cup: its slug
        for not_counted in ('eng.1', 'tur.1', 'eng.2', 'club.friendly', 'friendly.emirates_cup', None, '', 'nan'):
            self.assertIsNone(hu.competition(not_counted, CONFIG), not_counted)

    def test_schedule_facts_from_past_and_upcoming_matches(self):
        past = [{'kickoff_utc': '2026-11-29T16:30Z', 'competition': 'eng.1'},
                {'kickoff_utc': '2026-12-02T23:45Z', 'competition': 'uefa.champions'},
                {'kickoff_utc': '2026-11-20T19:00Z', 'competition': 'club.friendly'}]
        upcoming = [{'kickoff_utc': '2026-12-05T15:00Z', 'competition': 'eng.1'},  # the fixture itself
                    {'kickoff_utc': '2026-12-08T20:00Z', 'competition': 'eng.league_cup'},  # 3 days 5 hours after
                    {'kickoff_utc': '2026-12-09T15:00Z', 'competition': 'uefa.champions'}]  # 4 days after
        facts = hu.schedule_facts(KICK, past, upcoming, CONFIG)
        self.assertEqual(facts['rest_days'], 2)  # Wed 23:45 to Sat 15:00
        self.assertEqual(facts['last_match_utc'], '2026-12-02T23:45Z')
        self.assertEqual([(m['competition'], m['days'], m['when']) for m in facts['nearby']],
                         [('UCL', 2, 'before'), ('League Cup', 3, 'after')])

    def test_a_match_before_kickoff_not_yet_played_counts_for_rest(self):
        facts = hu.schedule_facts(KICK, [{'kickoff_utc': '2026-11-29T16:30Z', 'competition': 'eng.1'}],
                                  [{'kickoff_utc': '2026-12-03T19:45Z', 'competition': 'eng.league_cup'}], CONFIG)
        self.assertEqual(facts['rest_days'], 1)
        self.assertEqual(facts['nearby'][0]['competition'], 'League Cup')

    def test_no_competitive_match_leaves_rest_blank(self):
        facts = hu.schedule_facts(KICK, [{'kickoff_utc': '2026-12-01T16:30Z', 'competition': 'club.friendly'}], [],
                                  CONFIG)
        self.assertIsNone(facts['rest_days'])
        self.assertEqual(facts['nearby'], [])


def history(*matches):
    return pd.DataFrame(matches, columns=['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG'])


def table_of(points, played=10):
    rows = [{'position': i + 1, 'team': t, 'played': played, 'points': p, 'goal_difference': 0, 'goals_for': 0}
            for i, (t, p) in enumerate(points)]
    return pd.DataFrame(rows)


PLACES = {'european_places': 2, 'relegation_places': 2}
STAKES = {'last_rounds': 6, 'fighting_within_points': 3}


class TableTest(unittest.TestCase):
    def test_points_and_tie_breaks(self):
        frame = history(('2026-08-10', 'A', 'B', 2, 0), ('2026-08-11', 'C', 'D', 1, 1),
                        ('2026-08-17', 'B', 'C', 3, 0), ('2026-08-18', 'D', 'A', 0, 0),
                        ('2026-05-01', 'D', 'C', 9, 0),  # last season
                        ('2026-12-06', 'D', 'B', 5, 0))  # after the clock
        table = hu.league_table(frame, '2026-12-01T00:00:00Z')
        self.assertEqual(table.team.tolist(), ['A', 'B', 'D', 'C'])  # A 4 (+2); B 3 (+1); D 2 (0, 1 goal) and C 1
        self.assertEqual(table.points.tolist(), [4, 3, 2, 1])
        self.assertEqual(table.played.tolist(), [2, 2, 2, 2])
        self.assertEqual(table.position.tolist(), [1, 2, 3, 4])
        level = hu.league_table(history(('2026-08-10', 'Zeta', 'Alpha', 1, 1)), '2026-12-01T00:00:00Z')
        self.assertEqual(level.team.tolist(), ['Alpha', 'Zeta'])  # level on everything: by name

    def test_gaps_and_text(self):
        table = table_of([('A', 30), ('B', 28), ('C', 20), ('D', 15), ('E', 14), ('F', 10), ('G', 2), ('H', 1)])
        facts, reason = hu.table_facts(table, 'D', PLACES, STAKES)
        self.assertIsNone(reason)
        self.assertEqual((facts['position'], facts['points_from_title'], facts['points_from_europe'],
                          facts['points_above_drop']), (4, 15, 13, 13))
        self.assertEqual(hu.table_text(facts), '4th (13 pts off Europe)')  # Europe 13 ties drop 13: Europe first
        top, _ = hu.table_facts(table, 'A', PLACES, STAKES)
        self.assertEqual(hu.table_text(top), '1st (2 pts clear)')
        second, _ = hu.table_facts(table, 'B', PLACES, STAKES)
        self.assertEqual(hu.table_text(second), '2nd (2 pts off top)')
        low, _ = hu.table_facts(table, 'G', PLACES, STAKES)
        self.assertEqual(hu.table_text(low), '7th (in the drop zone, 8 pts from safety)')
        self.assertEqual(hu.table_facts(table, 'Nobody', PLACES, STAKES), (None, 'Nobody not in the season table'))

    def test_fighting_within_three_points_inclusive(self):
        table = table_of([('A', 30), ('B', 25), ('C', 22), ('D', 18), ('E', 10), ('F', 9), ('G', 8), ('H', 7)])
        facts = lambda name: hu.table_facts(table, name, PLACES, STAKES)[0]['fighting']
        self.assertEqual(facts('C'), ['Europe'])  # 3 behind 2nd: within
        self.assertEqual(facts('B'), ['Europe'])  # 5 off top (no), 3 clear of 3rd (yes)
        self.assertEqual(facts('D'), [])  # 7 off Europe, 8 above drop
        self.assertEqual(facts('F'), ['relegation'])  # 2 above the drop zone
        self.assertEqual(facts('G'), ['relegation'])  # in the zone, 1 from safety
        self.assertEqual(facts('A'), [])  # 5 clear

    def test_fighting_only_in_the_second_half_of_the_season(self):
        points = [('A', 30), ('B', 25), ('C', 22), ('D', 18), ('E', 10), ('F', 9), ('G', 8), ('H', 7)]
        half = {**STAKES, 'fighting_after_season_fraction': 0.5}  # 8 teams: 14 rounds, fighting from round 8
        first, _ = hu.table_facts(table_of(points, played=6), 'C', PLACES, half)  # round 7 of 14: first half
        self.assertEqual(first['fighting'], [])
        self.assertFalse(first['fighting_applies'])
        second, _ = hu.table_facts(table_of(points, played=7), 'C', PLACES, half)  # round 8 of 14
        self.assertEqual(second['fighting'], ['Europe'])
        self.assertEqual(CONFIG['stakes']['fighting_after_season_fraction'], 0.5)
        out = hu.assess(pick(), inputs(team(table=standing(9)), team(table={**standing(17), 'fighting_applies': False})))
        self.assertEqual(out['heads_up_away_fighting'], 'first half')
        self.assertEqual(out['heads_up_direction'], 'none')

    def test_nothing_to_play_for_only_in_the_last_rounds_with_ties_still_possible(self):
        decided = [('A', 30), ('B', 28), ('C', 20), ('D', 15), ('E', 14), ('F', 10), ('G', 2), ('H', 1)]
        facts, _ = hu.table_facts(table_of(decided), 'D', PLACES, STAKES)  # 4 left: best 27 < 28; 2 can pass, safe
        self.assertTrue(facts['nothing_to_play_for'])
        early, _ = hu.table_facts(table_of(decided), 'D', PLACES, {**STAKES, 'last_rounds': 3})
        self.assertFalse(early['nothing_to_play_for'])
        tied = [('A', 30), ('B', 27), *decided[2:]]  # B level with D's best: Europe still possible
        facts, _ = hu.table_facts(table_of(tied), 'D', PLACES, STAKES)
        self.assertFalse(facts['nothing_to_play_for'])
        danger = [*decided[:6], ('G', 3), ('H', 1)]  # G's best 15 = D's points: could still pass, so not safe
        facts, _ = hu.table_facts(table_of(danger), 'D', PLACES, STAKES)
        self.assertFalse(facts['nothing_to_play_for'])
        champion, _ = hu.table_facts(table_of([('A', 41), *decided[1:]]), 'A', PLACES, STAKES)
        self.assertTrue(champion['nothing_to_play_for'])  # B's best 40: title and Europe decided, cannot go down
        level, _ = hu.table_facts(table_of([('A', 40), *decided[1:]]), 'A', PLACES, STAKES)
        self.assertFalse(level['nothing_to_play_for'])  # B could still draw level: a tie counts as possible


def forecast(h2h=None, ah=()):
    quotes = [{'bookmaker': 'Pinnacle', 'market': 'h2h', 'prices': h2h}] if h2h else []
    return {'price_edge_quotes': json.dumps(quotes), 'asian_handicap_offers': json.dumps(list(ah))}


class PriceTest(unittest.TestCase):
    def test_fair_share_reads_the_ah_pair_first_then_the_1x2(self):
        import weak_links
        f = forecast({'home': 2.0, 'draw': 3.6, 'away': 4.2},
                     [{'bookmaker': 'Pinnacle', 'side': 'home', 'line': -0.5, 'price': 1.95, 'opposite_price': 1.93}])
        pair = weak_links._power([1.95, 1.93])
        self.assertAlmostEqual(hu.fair_share(f, 'Home win', None, None), pair[0])
        self.assertAlmostEqual(hu.fair_share(f, 'Asian Handicap Away +0.5', 'away', 0.5), pair[1])
        home, draw, away = weak_links._power([2.0, 3.6, 4.2])
        self.assertAlmostEqual(hu.fair_share(f, 'Double Chance X2', None, None), pair[1])
        no_pair = forecast({'home': 2.0, 'draw': 3.6, 'away': 4.2})
        self.assertAlmostEqual(hu.fair_share(no_pair, 'Double Chance X2', None, None), 1 - home)
        self.assertAlmostEqual(hu.fair_share(no_pair, 'Away win', None, None), away)
        self.assertIsNone(hu.fair_share(no_pair, 'Asian Handicap Home -1.0', 'home', -1.0))
        self.assertIsNone(hu.fair_share(None, 'Home win', None, None))

    def test_movement_sign_and_threshold(self):
        cases = [(0.55, 0.52, 'for', f'+ price moved towards the pick since open (+3.0 pts)'),
                 (0.52, 0.551, 'against', f'{M} price moved against since open ({M}3.1 pts)'),
                 (0.53, 0.515, None, None)]
        for now, then, direction, text in cases:
            out = hu.assess(pick(), inputs(offer={'selection_fair': now, 'earliest_fair': then,
                                                  'earliest_generated_utc': '2026-12-04T09:00Z'}))
            self.assertAlmostEqual(out['heads_up_price_move_points'], 100 * (now - then))
            if direction is None:
                self.assertEqual(out['heads_up_direction'], 'none')
            else:
                self.assertIn('price', out[f'heads_up_{direction}'])
                self.assertIn(text, out['heads_up'])


class BackedSideTest(unittest.TestCase):
    def test_wins_double_chance_and_both_handicap_sides(self):
        self.assertEqual(hu.backed_side({'market': 'Home win'}), 'home')
        self.assertEqual(hu.backed_side({'market': 'Away win'}), 'away')
        self.assertEqual(hu.backed_side({'market': 'Double Chance 1X'}), 'home')
        self.assertEqual(hu.backed_side({'market': 'Double Chance X2'}), 'away')
        self.assertEqual(hu.backed_side({'market': 'Asian Handicap Home -0.75', 'handicap_side': 'home'}), 'home')
        self.assertEqual(hu.backed_side({'market': 'Asian Handicap Away +0.25', 'handicap_side': 'away'}), 'away')
        self.assertIsNone(hu.backed_side({'market': 'Over 1.5'}))

    def test_the_same_fact_points_the_other_way_for_the_other_side(self):
        home = team(rest=2, nearby=[near('UCL', 2, 'before')])
        away = team(rest=6)
        backed_home = hu.assess(pick(), inputs(home, away))
        backed_away = hu.assess(pick(market='Asian Handicap Away +0.25', handicap_side='away', handicap_line=0.25),
                                inputs(home, away))
        self.assertEqual(backed_home['heads_up_against'], 'congestion; rest')
        self.assertIsNone(backed_home['heads_up_for'])
        self.assertEqual(backed_away['heads_up_for'], 'congestion; rest')
        self.assertIsNone(backed_away['heads_up_against'])
        self.assertEqual(backed_away['heads_up_backed_side'], 'away')
        self.assertTrue(backed_away['heads_up'].startswith('GREEN · + Arsenal UCL Thu (2 days before) · + Arsenal '
                                                          'short rest (2d vs 6d) · rest 6d vs 2d'))


class VerdictAndTextTest(unittest.TestCase):
    def test_red_flag_text_in_order(self):
        home = team(rest=3, nearby=[near('UCL', 2, 'before', '2026-12-02T20:00Z')],
                    table=standing(2, title=1, europe=-10, drop=20))
        away = team(rest=6, table=standing(15, drop=4, title=21, europe=10, in_europe=False))
        offer = {'selection_fair': 0.50, 'earliest_fair': 0.531, 'earliest_generated_utc': '2026-12-04T09:00Z'}
        out = hu.assess(pick(), inputs(home, away, offer))
        self.assertEqual(out['heads_up'], f'RED FLAG · {M} Arsenal UCL Wed (2 days before) · {M} Arsenal short rest '
                                          f'(3d vs 6d) · {M} price moved against since open ({M}3.1 pts) · '
                                          'rest 3d vs 6d · table 2nd (1 pt off top) vs 15th (4 pts above drop) · '
                                          'absences: no source')
        self.assertEqual(out['heads_up_direction'], 'against')
        self.assertEqual(out['heads_up_against'], 'congestion; rest; price')
        self.assertEqual(out['heads_up_absences'], 'no source')

    def test_green_mixed_and_no_flags(self):
        green = hu.assess(pick(gap_points=9.4), inputs())
        self.assertTrue(green['heads_up'].startswith('GREEN · + research 9 pts higher'))
        self.assertEqual(green['heads_up_direction'], 'for')
        mixed = hu.assess(pick(gap_points=-9.0), inputs(away=team(nearby=[near('UEL', 1, 'after')])))
        self.assertTrue(mixed['heads_up'].startswith(f'MIXED · {M} research 9 pts lower · + Brentford UEL Thu '
                                                     '(1 day after)'))
        self.assertEqual(mixed['heads_up_direction'], 'mixed')
        none = hu.assess(pick(gap_points=-7.9), inputs())
        self.assertTrue(none['heads_up'].startswith('No flags · '))
        self.assertEqual(none['heads_up_direction'], 'none')
        self.assertIn('price movement: no earlier quote', none['heads_up'])
        self.assertTrue(none['heads_up'].endswith('absences: no source'))
        self.assertEqual(hu.verdict(none['heads_up']), 'No flags')
        self.assertIsNone(hu.verdict(None))

    def test_facts_shared_by_both_teams_count_neither_way(self):
        both = hu.assess(pick(), inputs(team(nearby=[near('UCL', 2, 'before')]), team(nearby=[near('UEL', 2, 'before')])))
        self.assertEqual(both['heads_up_direction'], 'none')
        ntp = hu.assess(pick(), inputs(team(table=standing(9, ntp=True)), team(table=standing(10, ntp=True))))
        self.assertEqual(ntp['heads_up_direction'], 'none')
        fight = hu.assess(pick(), inputs(team(table=standing(4, fighting=['Europe'])),
                                         team(table=standing(5, fighting=['Europe']))))
        self.assertEqual(fight['heads_up_direction'], 'none')

    def test_stakes_rules(self):
        flat = hu.assess(pick(), inputs(team(table=standing(9, ntp=True)), team(table=standing(10))))
        self.assertIn(f'{M} Arsenal nothing to play for', flat['heads_up'])
        chase = hu.assess(pick(), inputs(team(table=standing(9)), team(table=standing(17, fighting=['relegation']))))
        self.assertIn(f'{M} Brentford fighting for relegation (within 3 pts), Arsenal not', chase['heads_up'])
        motivated = hu.assess(pick(), inputs(team(table=standing(3, fighting=['title'])),
                                             team(table=standing(10, ntp=True))))
        self.assertIn('+ Brentford nothing to play for, Arsenal fighting for title', motivated['heads_up'])
        self.assertEqual(motivated['heads_up_for'], 'stakes')
        self.assertEqual(motivated['heads_up_home_fighting'], 'title')
        self.assertEqual(motivated['heads_up_away_nothing_to_play_for'], 'yes')

    def test_unavailable_fields_say_why(self):
        out = hu.assess(pick(gap_points=None), inputs(team(status=hu.NOT_FETCHED), team()))
        for text in ('fixtures: not fetched (Arsenal: offline)',
                     'table: Arsenal (no results this season), Brentford (no results this season)',
                     'research gap: one view missing', 'absences: no source'):
            self.assertIn(text, out['heads_up'])
        both = hu.assess(pick(), inputs(team(), team()))
        self.assertIn('rest: Arsenal (x), Brentford (x)', both['heads_up'])
        european = hu.assess(pick(league='Champions League'), inputs(league='Champions League'))
        self.assertNotIn('table', european['heads_up'])  # domestic leagues only

    def test_annotate_fills_ranked_picks_only(self):
        frame = pd.DataFrame([pick(), pick(new_master_decision='LEFT_OUT')])
        out = hu.annotate(frame, inputs())
        self.assertEqual(list(out.columns), [*frame.columns, *hu.COLUMNS])
        self.assertTrue(out.heads_up.iloc[0].startswith('No flags'))
        self.assertTrue(out.loc[1, hu.COLUMNS].isna().all())
        self.assertIs(hu.annotate(frame, None), frame)
        self.assertEqual(hu.summary(out)['by_verdict'], {'RED FLAG': 0, 'GREEN': 0, 'MIXED': 0, 'No flags': 1})


class ReadableColumnTest(unittest.TestCase):
    BEFORE = ['Rank', 'Tier (safe / fill / risky fill)', 'Kickoff (UTC)', 'League', 'Home', 'Away', 'Market to bet',
              'Price', 'Chance of profit', 'Cagey no-loss', 'Pinnacle no-loss', 'Research no-loss',
              'Research gap (points)', 'Market price (fair / below fair)', 'Labels', 'On value shortlist',
              'On cagey tier', 'Offered quote (UTC)', 'Research disagreement']

    def test_exactly_one_new_column_directly_before_the_research_gap(self):
        import master_readable
        columns = master_readable.COLUMNS
        self.assertEqual([c for c in columns if c not in self.BEFORE], ['Heads-up'])
        self.assertEqual([c for c in columns if c != 'Heads-up'], self.BEFORE)
        self.assertEqual(columns.index('Heads-up') + 1, columns.index('Research gap (points)'))

    def test_readable_cell_is_the_raw_text_and_blank_for_older_runs(self):
        import master_readable
        raw = pd.DataFrame([{'new_master_decision': 'SHORTLISTED', 'new_master_rank': 1, 'heads_up': 'GREEN · + x'},
                            {'new_master_decision': 'SHORTLISTED', 'new_master_rank': 2}])
        self.assertEqual(master_readable.frame(raw)['Heads-up'].tolist(), ['GREEN · + x', ''])
        for detail in hu.COLUMNS[1:]:
            self.assertNotIn(detail, master_readable.COLUMNS)

    def test_workbook_fills_the_cell_by_verdict(self):
        import predictions_workbook as pw
        self.assertEqual(pw.HEADS_UP_FILLS, (('bad', 'RED FLAG'), ('good', 'GREEN'), ('warn', 'MIXED')))
        self.assertEqual(set(word for _, word in pw.HEADS_UP_FILLS), set(hu.VERDICTS) - {'No flags'})


# ---------------------------------------------------------------------------
# record(): frozen inputs, replay and byte-identical picks
# ---------------------------------------------------------------------------

class StubClient:
    def __init__(self, now, events):
        self.now, self.events, self.urls = pd.Timestamp(now), events, []

    def clock(self):
        return self.now

    def get(self, url):
        self.urls.append(url)
        return {'url': url, 'observed_at_utc': self.now.isoformat(), 'status': 'available',
                'data': {'events': self.events}}


def evidence_json(home_id='359', away_id='337'):
    recent = {side: [{'date': '2026-12-02T20:00:00+00:00', 'competition': 'uefa.champions' if side == 'home' else 'eng.1',
                      'source': f'https://site.api.espn.com/apis/site/v2/sports/soccer/all/teams/{ident}/schedule'}]
              for side, ident in (('home', home_id), ('away', away_id))}
    return json.dumps({'evidence': {'recent': recent}})


class RecordTest(unittest.TestCase):
    def setUp(self):
        from performance_tracking import fixture_key
        self.decision = {'league': 'Premier League', 'home_team': 'Arsenal', 'away_team': 'Brentford',
                         'kickoff_utc': KICK, 'market': 'Home win', 'handicap_side': None, 'handicap_line': None,
                         'decision': 'SHORTLISTED', 'cagey_tier_decision': None}
        quotes = forecast({'home': 1.8, 'draw': 3.8, 'away': 4.6})
        self.forecast = {'league': 'Premier League', 'home_team': 'Arsenal', 'away_team': 'Brentford',
                         'kickoff_utc': KICK, 'model_home_team': 'Arsenal', 'model_away_team': 'Brentford',
                         'team_research_json': evidence_json(), **quotes}
        self.key = fixture_key(self.decision)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        snap = Path(self.tmp.name) / 'abc'
        snap.mkdir()
        (snap / 'metadata.json').write_text(json.dumps({'generated_at_utc': '2026-12-04T09:00:00Z',
                                                        'captured_at_utc': '2026-12-04T09:05:00Z'}))
        old = {**self.forecast, **forecast({'home': 1.95, 'draw': 3.7, 'away': 4.1})}
        pd.DataFrame([old]).to_csv(snap / 'predictions.csv', index=False)
        self.histories = {'Premier League': history(('2026-08-10', 'Arsenal', 'Brentford', 2, 0),
                                                    ('2026-08-17', 'Brentford', 'Chelsea', 1, 1),
                                                    ('2026-08-24', 'Chelsea', 'Arsenal', 0, 1))}

    def record(self, events, online_clock='2026-12-05T10:00:00Z'):
        summary = {'generated_at_utc': '2026-12-05T10:00:00+00:00'}
        client = StubClient(online_clock, events)
        self.config = copy.deepcopy(CONFIG)  # a three-team league: one European place, one relegation place
        self.config['stakes']['leagues']['Premier League'] = {'european_places': 1, 'relegation_places': 1}
        inputs = hu.record(pd.DataFrame([self.decision]), pd.DataFrame([self.forecast]), summary, self.histories,
                           client=client, snapshots=Path(self.tmp.name), config=self.config)
        return summary, inputs, client

    def test_inputs_are_frozen_in_the_summary_with_the_config(self):
        events = [{'date': '2026-12-08T19:45Z', 'league': {'slug': 'eng.league_cup'}},
                  {'date': '2026-12-05T15:00Z', 'league': {'slug': 'eng.1'}}]
        summary, inputs, client = self.record(events)
        self.assertIs(hu.recorded(summary), summary[hu.SUMMARY_KEY])
        self.assertEqual(inputs['config'], self.config)  # replays read the config the run used
        json.dumps(inputs, allow_nan=False)
        self.assertEqual(client.urls, [CONFIG['congestion']['upcoming_source'].format(team_id=i) for i in ('359', '337')])
        home = inputs['fixtures'][self.key]['home']
        self.assertEqual(home['rest_days'], 2)
        self.assertEqual([(m['competition'], m['days'], m['when']) for m in home['nearby']],
                         [('UCL', 2, 'before'), ('League Cup', 3, 'after')])
        self.assertEqual(home['table']['position'], 1)
        offer = inputs['offers'][hu.offer_key(self.decision)]
        self.assertGreater(offer['selection_fair'], offer['earliest_fair'])  # shortened from 1.95 to 1.80
        self.assertEqual(offer['earliest_generated_utc'], '2026-12-04T09:00Z')
        out = hu.assess(pick(), inputs)
        self.assertIn('+ price moved towards the pick since open (+', out['heads_up'])
        self.assertEqual(out['heads_up_home_nearby'], 'UCL 2026-12-02T20:00Z (2d before); League Cup '
                                                      '2026-12-08T19:45Z (3d after)')

    def test_no_fetch_after_kickoff_and_no_earlier_quote(self):
        summary, inputs, client = self.record([], online_clock='2026-12-05T16:00:00Z')
        self.assertEqual(client.urls, [])
        self.assertEqual(inputs['fixtures'][self.key]['home']['upcoming_source']['reason'], 'kickoff passed')
        summary = {'generated_at_utc': '2026-12-05T10:00:00+00:00'}
        hu.record(pd.DataFrame([self.decision]), pd.DataFrame([self.forecast]), summary, {},
                  client=None, snapshots=Path(self.tmp.name) / 'none')
        offer = summary[hu.SUMMARY_KEY]['offers'][hu.offer_key(self.decision)]
        self.assertEqual(offer['reason'], 'no earlier quote')
        home = summary[hu.SUMMARY_KEY]['fixtures'][self.key]['home']
        self.assertEqual(home['table_reason'], 'training history not available to the heads-up')

    def test_older_summaries_record_nothing(self):
        self.assertIsNone(hu.recorded({}))
        self.assertIsNone(hu.recorded(None))
        self.assertIsNone(hu.recorded({hu.SUMMARY_KEY: {'version': 'other'}}))


class FailingSession:
    def __init__(self, error=None, payload=None):
        self.error, self.payload, self.calls = error, payload, []

    def get(self, url, timeout=None, headers=None):
        self.calls.append((url, timeout))
        if self.error is not None:
            raise self.error
        payload = self.payload

        class Response:
            def raise_for_status(self):
                pass

            def json(self):
                return payload
        return Response()


class FailSoftFetchTest(unittest.TestCase):
    """The ESPN fixture list fails soft: short timeout, no retries, skip after repeated failures, never raises."""

    def test_timeout_and_errors_fail_soft_without_retries(self):
        import requests
        session = FailingSession(requests.Timeout('slow'))
        fetcher = hu.FixtureFetcher(CONFIG, session=session)
        outcomes = [fetcher.get(f'https://x/{i}')['status'] for i in range(5)]
        self.assertEqual(outcomes, [hu.FAILED] * 3 + [hu.SKIPPED] * 2)  # stops after 3 failures in a row
        self.assertEqual(len(session.calls), 3)  # one request per team, no retry
        timeout = CONFIG['congestion']['fetch']['timeout_seconds']
        self.assertEqual(session.calls[0][1], (timeout, timeout))
        self.assertLessEqual(timeout, 5)
        self.assertEqual(CONFIG['congestion']['fetch']['retries'], 0)
        self.assertEqual(hu.FixtureFetcher(CONFIG, online=False).get('https://x')['status'], hu.NOT_FETCHED)

    def test_a_success_resets_the_failure_count(self):
        fetcher = hu.FixtureFetcher(CONFIG, session=FailingSession(payload={'events': []}))
        fetcher.consecutive = 2
        self.assertEqual(fetcher.get('https://x')['status'], hu.FETCHED)
        self.assertEqual(fetcher.consecutive, 0)

    def test_empty_answer_and_raising_client_are_failures(self):
        empty = hu.FixtureFetcher(CONFIG, session=FailingSession(payload={'events': []}))
        self.assertEqual(hu.fetch_upcoming(empty, 'https://x'), ([], {'url': 'https://x', 'observed_at_utc': mock.ANY,
                                                                      'status': hu.FAILED, 'reason': 'empty answer'}))
        broken = mock.Mock()
        broken.get.side_effect = RuntimeError('boom')
        matches, source = hu.fetch_upcoming(broken, 'https://x')
        self.assertEqual((matches, source['status'], source['reason']), ([], hu.FAILED, 'RuntimeError'))
        bad_json = hu.FixtureFetcher(CONFIG, session=FailingSession(payload=['not', 'an', 'object']))
        self.assertEqual(hu.fetch_upcoming(bad_json, 'https://x')[1]['status'], hu.FAILED)

    def test_failed_fetch_blanks_the_affected_facts(self):
        failed = team(rest=2, nearby=[near('UCL', 2, 'before')], status=hu.FAILED)
        out = hu.assess(pick(), inputs(failed, team(rest=6)))
        self.assertIn('fixtures: fetch failed', out['heads_up'])
        self.assertNotIn('UCL', out['heads_up'])
        self.assertNotIn('rest', out['heads_up'].replace('fixtures', ''))
        for side in hu.SIDES:
            for field in ('rest_days', 'last_match_utc', 'nearby'):
                self.assertIsNone(out[f'heads_up_{side}_{field}'])
        self.assertIsNone(out['heads_up_against'])
        skipped = hu.assess(pick(), inputs(team(), team(status=hu.SKIPPED)))
        self.assertIn('fixtures: fetch failed', skipped['heads_up'])

    def test_failing_fetch_keeps_the_picks_and_counts_failures(self):
        import requests
        import master_shortlist as ms
        from master_switch import switched
        from test_master_reconciliation import production_run
        predictions, decisions, summary = production_run()
        session = FailingSession(requests.ConnectionError('down'))
        fetcher = hu.FixtureFetcher(CONFIG, session=session, clock=lambda: pd.Timestamp('2026-11-01T00:00:00Z'))
        with switched('previous'), tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as empty, \
                mock.patch.object(hu, 'team_id', return_value='359'), warnings.catch_warnings():
            warnings.simplefilter('ignore')
            plain, failing = Path(tmp) / 'plain', Path(tmp) / 'failing'
            plain.mkdir()
            failing.mkdir()
            ms.refresh(decisions, plain, dict(summary), predictions)
            recorded = dict(summary)
            hu.record(decisions, predictions, recorded, {}, client=fetcher, snapshots=Path(empty))
            ms.refresh(decisions, failing, recorded, predictions)  # the run completes
            counts = recorded[hu.SUMMARY_KEY]['fixture_fetch']
            self.assertGreaterEqual(counts['failed'], 1)
            self.assertEqual(counts['fetched'], 0)
            self.assertEqual(counts['requests'], len(session.calls))
            self.assertLessEqual(len(session.calls), CONFIG['congestion']['fetch']['stop_after_consecutive_failures'])
            before, after = pd.read_csv(plain / ms.FILE), pd.read_csv(failing / ms.FILE)
            self.assertEqual(after[before.columns].to_csv(index=False), before.to_csv(index=False))  # byte for byte
            picks = after.new_master_decision.eq('SHORTLISTED')
            self.assertTrue(picks.any())
            self.assertTrue(after.loc[picks, 'heads_up'].str.contains('fixtures: fetch failed', regex=False).all())


class ByteIdenticalPicksTest(unittest.TestCase):
    """The master's picks are the same with and without the heads-up: only its columns are added."""

    def setUp(self):
        from master_switch import switched
        context = switched('previous')
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def test_previous_live_with_and_without_heads_up(self):
        import master_shortlist as ms
        from test_master_reconciliation import production_run
        predictions, decisions, summary = production_run()
        clock = summary.get('generated_at_utc')
        plain, plain_info = ms.previous_live(decisions, clock, predictions, summary.get('cagey_model_version'),
                                             ms.cagey_settings(summary))
        recorded = dict(summary)
        with tempfile.TemporaryDirectory() as empty:
            hu.record(decisions, predictions, recorded, {}, client=None, snapshots=Path(empty),
                      prematch_dir=Path(empty))
        annotated, info = ms.previous_live(decisions, clock, predictions, summary.get('cagey_model_version'),
                                           ms.cagey_settings(summary), hu.recorded(recorded))
        self.assertTrue(hu.absences_recorded(hu.recorded(recorded)))
        self.assertEqual(list(annotated.columns), [*plain.columns, *hu.COLUMNS, *hu.ABSENCE_COLUMNS,
                                                        *hu.FOTMOB_COLUMNS])
        self.assertEqual(annotated[plain.columns].to_csv(index=False), plain.to_csv(index=False))  # byte for byte
        self.assertEqual({k: v for k, v in info.items() if k != 'heads_up'}, plain_info)
        picks = annotated.new_master_decision.eq('SHORTLISTED')
        self.assertTrue(picks.any())
        self.assertTrue(annotated.loc[picks, 'heads_up'].notna().all())
        self.assertTrue(annotated.loc[~picks, 'heads_up'].isna().all())
        self.assertEqual(info['heads_up']['picks'], int(picks.sum()))
        self.assertTrue(ms.matches_new(ms._as_csv(annotated), annotated))
        self.assertFalse(ms.matches_new(ms._as_csv(plain), annotated))
        self.assertFalse(ms.matches_new(ms._as_csv(annotated.drop(columns=hu.ABSENCE_COLUMNS)), annotated))
        self.assertFalse(ms.matches_new(ms._as_csv(annotated.drop(columns=hu.FOTMOB_COLUMNS)), annotated))
        # A run recorded before the FotMob facts (3 to 7 Dec 2026) gets COLUMNS and ABSENCE_COLUMNS only, and every
        # heads-up cell exactly as the facts' absence leaves it.
        absences_only = copy.deepcopy(hu.recorded(recorded))
        absences_only.pop('fotmob')
        for entry in absences_only['fixtures'].values():
            entry.pop('fotmob', None)
        middle, _ = ms.previous_live(decisions, clock, predictions, summary.get('cagey_model_version'),
                                     ms.cagey_settings(summary), absences_only)
        self.assertEqual(list(middle.columns), [*plain.columns, *hu.COLUMNS, *hu.ABSENCE_COLUMNS])
        self.assertFalse(middle.heads_up.fillna('').str.contains('FotMob facts').any())
        # A run recorded before absences (no 'absences' in its inputs) gets COLUMNS only, picks unchanged.
        older = copy.deepcopy(absences_only)
        older.pop('absences')
        before, before_info = ms.previous_live(decisions, clock, predictions, summary.get('cagey_model_version'),
                                               ms.cagey_settings(summary), older)
        self.assertEqual(list(before.columns), [*plain.columns, *hu.COLUMNS])
        self.assertEqual(before[plain.columns].to_csv(index=False), plain.to_csv(index=False))
        self.assertNotIn('absences', before_info['heads_up'])
        self.assertTrue(before.loc[picks, 'heads_up'].str.endswith('absences: no source').all())

    def test_refresh_writes_heads_up_only_for_runs_that_recorded_it(self):
        import master_shortlist as ms
        from test_master_reconciliation import production_run
        predictions, decisions, summary = production_run()
        with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings():
            warnings.simplefilter('ignore')
            old, new = Path(tmp) / 'old', Path(tmp) / 'new'
            old.mkdir()
            new.mkdir()
            ms.refresh(decisions, old, dict(summary), predictions)
            recorded = dict(summary)
            with tempfile.TemporaryDirectory() as empty:
                hu.record(decisions, predictions, recorded, {}, client=None, snapshots=Path(empty),
                          prematch_dir=Path(empty))
            ms.refresh(decisions, new, recorded, predictions)
            before = pd.read_csv(old / ms.FILE)
            after = pd.read_csv(new / ms.FILE)
            self.assertNotIn('heads_up', before.columns)
            self.assertEqual(after[before.columns].to_csv(index=False), before.to_csv(index=False))


class RawCheckTest(unittest.TestCase):
    """workflow_checks replays the heads-up from the run summary's frozen inputs."""

    def setUp(self):
        from master_switch import switched
        context = switched('previous')
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def test_raw_check_replays_the_heads_up(self):
        import master_shortlist
        import price_edge_cagey_shortlist as v28
        from test_master_shortlist import run as run_v28, PipelineTests
        from workflow_checks import raw_check
        case = PipelineTests('test_raw_check_binds_the_master_shortlist_to_the_replay')
        case.setUp()
        self.addCleanup(case.tearDown)
        monitoring = []
        selected, decisions, summary = run_v28(*case.predictions.to_dict('records'), monitor=monitoring)
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as empty:
            raw = Path(tmp) / 'raw'
            raw.mkdir()
            case.predictions.to_csv(raw / 'all_leagues_predictions.csv', index=False)
            selected.to_csv(raw / 'conservative_bet_shortlist.csv', index=False)
            v28.cagey_tier_list(decisions).to_csv(raw / v28.TIER_FILE, index=False)
            v28.record_monitoring(summary, monitoring, raw)
            hu.record(decisions, case.predictions, summary, {}, client=None, snapshots=Path(empty),
                      prematch_dir=Path(empty))
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                master_shortlist.refresh(decisions, raw, summary, case.predictions)
            (raw / 'conservative_bet_summary.json').write_text(json.dumps(summary, default=str), encoding='utf-8')
            settings = {'cagey_correction_enabled': False, 'cagey_tier_enabled': False, 'model_version': None}

            def check():
                with mock.patch.object(v28, 'load_settings', return_value=settings):
                    raw_check(Path(tmp), raw_dir=raw)
            frame = pd.read_csv(raw / master_shortlist.FILE)
            wanted = hu.columns(hu.recorded(summary))
            self.assertEqual(wanted, [*hu.COLUMNS, *hu.ABSENCE_COLUMNS, *hu.FOTMOB_COLUMNS])
            # The Heads-up columns end the file, before the research-fill floor's (15 Dec 2026), the home
            # preference's two (19 Dec 2026), the research-gap skip's one (20 Dec 2026) and the fill floor's one
            # (22 Dec 2026, when the price-drift skip's two went).
            import master_reconciliation as mr
            after = [mr.RESEARCH_FILL_COLUMN, *mr.HOME_PREFERENCE_COLUMNS, mr.RESEARCH_GAP_COLUMN,
                     mr.FILL_FLOOR_COLUMN]
            self.assertEqual(list(frame.columns[-len(after):]), after)
            self.assertEqual(list(frame.columns[-len(wanted) - len(after):-len(after)]), wanted)
            check()
            stored = (raw / master_shortlist.FILE).read_bytes()
            for tampered in (frame.assign(heads_up='RED FLAG · tampered'), frame.drop(columns=hu.COLUMNS),
                             frame.drop(columns=hu.ABSENCE_COLUMNS), frame.drop(columns=hu.FOTMOB_COLUMNS),
                             frame.assign(heads_up_absences_direction='against'),
                             frame.assign(heads_up_fotmob_status='computed')):
                tampered.to_csv(raw / master_shortlist.FILE, index=False)
                with self.assertRaisesRegex(Exception, 'Current master shortlist differs from deterministic replay'):
                    check()
            (raw / master_shortlist.FILE).write_bytes(stored)
            check()


# ---------------------------------------------------------------------------
# Absences from FotMob pre-kickoff captures (Phase 9 step 8, 3 Dec 2026)
# ---------------------------------------------------------------------------

RUN_CLOCK = '2026-12-05T10:00:00+00:00'


def player(name, side, reason='injury', back='Unknown', pid=None):
    return {'player_id': pid or name, 'name': name, 'team_side': side, 'reason': reason, 'expected_return': back}


def prematch(captured, kickoff=KICK, injured=(), suspended=(), doubtful=(), lineup='predicted', match_id='4813001',
             home_id='9825', away_id='9937'):
    return {'schema_version': 'fotmob-prematch-2', 'match_id': match_id, 'league_key': 'EPL', 'season': '2026/2027',
            'kickoff_utc': kickoff, 'home_fotmob_team_id': home_id, 'away_fotmob_team_id': away_id,
            'captured_at_utc': captured, 'minutes_before_kickoff': 60.0, 'injured': list(injured),
            'suspended': list(suspended), 'doubtful': list(doubtful), 'lineup': lineup,
            'lineups': {'home': {'formation': None, 'starters': []}, 'away': {'formation': None, 'starters': []}}}


FOUR_OUT = dict(injured=[player('Saka', 'home', 'Hamstring injury', 'Late December'), player('Odegaard', 'home'),
                         player('Rice', 'home', 'Knee injury'), player('Mbeumo', 'away', 'Ankle injury')],
                suspended=[player('Gabriel', 'home', 'Red card')], doubtful=[player('White', 'home', 'Knock', 'Doubtful')])


def absences_entry(home_out=0, away_out=0, captured='2026-12-05T06:10:00Z', lineup='predicted', status='captured'):
    side = lambda s, n: {'status': status, 'team': s, 'match_id': '1', 'captured_at_utc': captured, 'side': s,
                         'injured': [{'name': f'{s}{i}', 'reason': 'injury', 'expected_return': None} for i in range(n)],
                         'suspended': [], 'doubtful': [], 'lineup': lineup}
    return {'league_key': 'EPL', 'status': status, 'home': side('home', home_out), 'away': side('away', away_out)}


def inputs_with_absences(entry, **kw):
    out = inputs(**kw)
    out['clock'] = RUN_CLOCK
    out['absences'] = {'version': hu.ABSENCES_VERSION, 'source': 'test', 'status': 'read'}
    next(iter(out['fixtures'].values()))['absences'] = entry
    return out


class AbsencesRecordTest(unittest.TestCase):
    """record(): captures on disk at record time, taken before the run's clock, mapped through the alias file."""

    def setUp(self):
        from performance_tracking import fixture_key
        self.decision = {'league': 'Premier League', 'home_team': 'Arsenal', 'away_team': 'Brentford',
                         'kickoff_utc': KICK, 'market': 'Home win', 'handicap_side': None, 'handicap_line': None,
                         'decision': 'SHORTLISTED', 'cagey_tier_decision': None}
        self.forecast = {'league': 'Premier League', 'home_team': 'Arsenal', 'away_team': 'Brentford',
                         'kickoff_utc': KICK, 'model_home_team': 'Arsenal', 'model_away_team': 'Brentford',
                         **forecast({'home': 1.8, 'draw': 3.8, 'away': 4.6})}
        self.key = fixture_key(self.decision)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.aliases = self.dir / 'aliases.json'
        self.aliases.write_text(json.dumps({'schema_version': 1, 'leagues': {'EPL': {
            '9825': {'fotmob_name': 'Arsenal', 'pipeline_name': 'Arsenal', 'source': 'exact'},
            '9937': {'fotmob_name': 'Brentford', 'pipeline_name': 'Brentford', 'source': 'exact'}}}}), encoding='utf-8')

    def write(self, *entries, month='2026-12'):
        folder = self.dir / 'fotmob' / 'prematch'
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / f'{month}.jsonl').open('a', encoding='utf-8') as handle:
            for entry in entries:
                handle.write(json.dumps(entry) + '\n')

    def record(self, decision=None, forecast_=None):
        summary = {'generated_at_utc': RUN_CLOCK}
        with tempfile.TemporaryDirectory() as empty:
            inputs = hu.record(pd.DataFrame([decision or self.decision]), pd.DataFrame([forecast_ or self.forecast]),
                               summary, {}, client=None, snapshots=Path(empty), prematch_dir=self.dir / 'fotmob',
                               aliases_path=self.aliases)
        return summary, inputs

    def test_only_captures_before_the_run_clock_are_frozen(self):
        self.write(prematch('2026-12-05T06:10:00Z', **FOUR_OUT),
                   prematch('2026-12-05T10:30:00Z', injured=[player('Late', 'home')], lineup='confirmed'))
        summary, inputs = self.record()
        self.assertTrue(hu.absences_recorded(hu.recorded(summary)))
        json.dumps(inputs, allow_nan=False)
        self.assertEqual((inputs['absences']['captures_on_disk'], inputs['absences']['captures_before_clock']), (2, 1))
        frozen = inputs['fixtures'][self.key]['absences']
        self.assertEqual(frozen['status'], hu.CAPTURED)
        home = frozen['home']
        self.assertEqual((home['captured_at_utc'], home['lineup'], home['fotmob_team_ids']),
                         ('2026-12-05T06:10:00Z', 'predicted', ['9825']))
        self.assertEqual([p['name'] for p in home['injured']], ['Saka', 'Odegaard', 'Rice'])
        self.assertEqual(home['injured'][0], {'player_id': 'Saka', 'name': 'Saka', 'reason': 'Hamstring injury',
                                              'expected_return': 'Late December'})
        self.assertEqual([p['name'] for p in home['suspended']], ['Gabriel'])
        self.assertEqual([p['name'] for p in frozen['away']['injured']], ['Mbeumo'])
        out = hu.assess(pick(), inputs)
        phrase = ('absences: home 4 out incl. Saka, Odegaard, 1 doubtful; away 1 out (Mbeumo) '
                  '(FotMob 06:10, predicted lineup)')
        self.assertIn(f'{M} {phrase}', out['heads_up'])
        self.assertTrue(out['heads_up'].startswith('RED FLAG · '))
        self.assertNotIn('Late', out['heads_up'])
        self.assertEqual(out['heads_up_against'], 'absences')
        self.assertEqual(out['heads_up_absences'], phrase[len('absences: '):])
        self.assertEqual((out['heads_up_absences_direction'], out['heads_up_home_out'], out['heads_up_away_out']),
                         ('against', 4, 1))
        self.assertEqual(out['heads_up_home_out_players'],
                         'Saka (Hamstring injury, return: Late December); Odegaard (injury); Rice (Knee injury); '
                         'Gabriel (Red card)')
        self.assertEqual(out['heads_up_home_doubtful'], 'White (Knock, return: Doubtful)')
        self.assertEqual((out['heads_up_absences_captured_utc'], out['heads_up_absences_match_id']),
                         ('2026-12-05T06:10Z', '4813001'))

    def test_a_capture_after_the_clock_alone_is_not_captured(self):
        self.write(prematch('2026-12-05T10:00:00Z', **FOUR_OUT))  # at the clock: not before it
        _, inputs = self.record()
        self.assertEqual(inputs['fixtures'][self.key]['absences']['status'], hu.NOT_CAPTURED)
        out = hu.assess(pick(), inputs)
        self.assertIn('absences: not captured', out['heads_up'].split(hu.SEP))
        self.assertEqual((out['heads_up_absences'], out['heads_up_absences_direction']),
                         ('not captured', 'not captured'))
        self.assertIsNone(out['heads_up_home_out'])

    def test_no_captures_on_disk_is_not_captured(self):
        _, inputs = self.record()
        self.assertEqual((inputs['absences']['status'], inputs['absences']['captures_on_disk']), ('read', 0))
        self.assertIn('absences: not captured', hu.assess(pick(), inputs)['heads_up'].split(hu.SEP))

    def test_a_capture_of_another_match_is_never_read(self):
        self.write(prematch('2026-12-05T06:10:00Z', kickoff='2026-12-09T19:45:00Z', **FOUR_OUT))  # a later match
        _, inputs = self.record()
        self.assertEqual(inputs['fixtures'][self.key]['absences']['status'], hu.NOT_CAPTURED)

    def test_names_map_through_the_alias_file_only(self):
        self.write(prematch('2026-12-05T06:10:00Z', **FOUR_OUT))
        # The odds feed's names differ; the forecast's model names are the pipeline names the alias file maps.
        decision = {**self.decision, 'home_team': 'Arsenal FC', 'away_team': 'Brentford FC'}
        forecast_ = {**self.forecast, 'home_team': 'Arsenal FC', 'away_team': 'Brentford FC'}
        from performance_tracking import fixture_key
        _, inputs = self.record(decision, forecast_)
        self.assertEqual(inputs['fixtures'][fixture_key(decision)]['absences']['status'], hu.CAPTURED)
        # A team the alias file lacks (FotMob's own name is never matched) is "not mapped", with the name.
        unknown = {**self.forecast, 'model_away_team': 'Brentford Bees', 'away_team': 'Brentford Bees'}
        _, inputs = self.record({**self.decision, 'away_team': 'Brentford Bees'}, unknown)
        key = fixture_key({**self.decision, 'away_team': 'Brentford Bees'})
        frozen = inputs['fixtures'][key]['absences']
        self.assertEqual((frozen['status'], frozen['away']['reason']), (hu.NOT_MAPPED,
                                                                        'not in fotmob_team_aliases.json'))
        out = hu.assess(pick(away_team='Brentford Bees'), inputs)
        self.assertIn('absences: not mapped (Brentford Bees)', out['heads_up'])
        league = {**self.decision, 'league': 'Scottish Premiership'}
        _, inputs = self.record(league, {**self.forecast, 'league': 'Scottish Premiership'})
        self.assertEqual(inputs['fixtures'][fixture_key(league)]['absences']['status'], hu.NOT_MAPPED)

    def test_an_unreadable_source_is_unavailable_never_a_failure(self):
        self.write({'schema_version': 'fotmob-prematch-9'})
        summary, inputs = self.record()
        self.assertEqual(inputs['absences']['status'], hu.ABSENCES_UNAVAILABLE)
        self.assertIn('ValueError', inputs['absences']['reason'])
        out = hu.assess(pick(), inputs)
        self.assertIn('absences: unavailable (ValueError)', out['heads_up'].split(hu.SEP))


class AbsencesVerdictTest(unittest.TestCase):
    """The config's count rule: display only, against / for the backed side."""

    def test_committed_rule(self):
        rule = CONFIG['absences']
        self.assertEqual((rule['counted'], rule['importance'], rule['min_out'], rule['min_margin']),
                         (['injured', 'suspended'], None, 4, 2))

    def test_against_for_and_neither(self):
        against = hu.assess(pick(), inputs_with_absences(absences_entry(home_out=4, away_out=2)))
        self.assertEqual((hu.verdict(against['heads_up']), against['heads_up_absences_direction']),
                         ('RED FLAG', 'against'))
        backed_away = hu.assess(pick(market='Away win'), inputs_with_absences(absences_entry(home_out=4, away_out=2)))
        self.assertEqual((hu.verdict(backed_away['heads_up']), backed_away['heads_up_for']), ('GREEN', 'absences'))
        self.assertIn('+ absences: home 4 out incl. home0, home1; away 2 out (away0, away1)', backed_away['heads_up'])
        close = hu.assess(pick(), inputs_with_absences(absences_entry(home_out=4, away_out=3)))  # margin 1 < 2
        few = hu.assess(pick(), inputs_with_absences(absences_entry(home_out=3, away_out=0)))  # 3 < 4
        for out in (close, few):
            self.assertEqual((hu.verdict(out['heads_up']), out['heads_up_absences_direction']), ('No flags', 'none'))
            self.assertIn(' · absences: home ', out['heads_up'])  # neutral context, not a fact
        no_side = hu.assess(pick(market='Over 2.5'), inputs_with_absences(absences_entry(home_out=6)))
        self.assertEqual(no_side['heads_up_absences_direction'], 'none')  # no backed side: neither way

    def test_against_with_a_fact_for_the_pick_is_amber(self):
        out = hu.assess(pick(gap_points=10.0), inputs_with_absences(absences_entry(home_out=5)))
        self.assertEqual(hu.verdict(out['heads_up']), 'MIXED')
        self.assertEqual((out['heads_up_against'], out['heads_up_for']), ('absences', 'research'))

    def test_cell_text(self):
        out = hu.assess(pick(), inputs_with_absences(absences_entry(captured='2026-12-04T22:05:00Z', lineup=None)))
        self.assertIn(' · absences: home none; away none (FotMob Fri 22:05) · ', out['heads_up'])  # context
        self.assertIsNone(out['heads_up_absences_lineup'])
        confirmed = hu.assess(pick(), inputs_with_absences(absences_entry(away_out=2, lineup='confirmed')))
        self.assertIn('absences: home none; away 2 out (away0, away1) (FotMob 06:10, confirmed lineup)',
                      confirmed['heads_up'])
        self.assertEqual(confirmed['heads_up_away_out_players'], 'away0 (injury); away1 (injury)')

    def test_annotate_and_summary_count_absences(self):
        frame = pd.DataFrame([pick(), pick(new_master_decision='LEFT_OUT')])
        out = hu.annotate(frame, inputs_with_absences(absences_entry(home_out=4)))
        self.assertEqual(list(out.columns), [*frame.columns, *hu.COLUMNS, *hu.ABSENCE_COLUMNS])
        self.assertTrue(out.loc[1, hu.ABSENCE_COLUMNS].isna().all())
        self.assertEqual(hu.summary(out)['absences']['by_direction']['against'], 1)


class AbsencesOldRunsTest(unittest.TestCase):
    """Runs recorded before absences replay byte for byte."""

    def test_old_inputs_keep_columns_and_text(self):
        old = inputs()
        old['config']['absences'] = {'source': None, 'reason': 'no source'}  # the config every earlier run froze
        self.assertFalse(hu.absences_recorded(old))
        self.assertEqual(hu.columns(old), hu.COLUMNS)
        out = hu.assess(pick(), old)
        self.assertTrue(out['heads_up'].endswith('absences: no source'))
        self.assertEqual(out['heads_up_absences'], 'no source')
        self.assertFalse(set(hu.ABSENCE_COLUMNS) & set(out))

    @slow
    def test_committed_heads_up_runs_replay_unchanged(self):
        import master_shortlist as ms
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        import previous_master_replay as pmr
        from master_switch import switched
        # Pinned (tests/pinned_runs.py): the last committed run that recorded the heads-up before absences (6 Dec 2026
        # 14:42 UTC); it used to be "the latest such run".
        directory = pinned_runs.snapshot(HEADS_UP_RUN, ms.FILE)
        summary = json.loads((directory / 'selection_summary.json').read_text(encoding='utf-8'))
        self.assertIsNotNone(hu.recorded(summary))
        self.assertFalse(hu.absences_recorded(hu.recorded(summary)))
        if pmr.recorded_decisions(summary) is None:
            pinned_runs.missing(f'the recorded decision rows of pinned run {HEADS_UP_RUN} are not in this checkout')
        decisions = pd.read_csv(pmr.recorded_decisions(summary), low_memory=False)
        predictions = pd.read_csv(directory / 'predictions.csv', low_memory=False)
        with switched('previous'), warnings.catch_warnings():
            warnings.simplefilter('ignore')
            frame, info = ms.previous_live(decisions, summary.get('generated_at_utc'), predictions,
                                           summary.get('cagey_model_version'), ms.cagey_settings(summary),
                                           hu.recorded(summary))
        stored = pd.read_csv(directory / ms.FILE, low_memory=False)
        self.assertEqual(list(stored.columns[-len(hu.COLUMNS):]), hu.COLUMNS)
        self.assertTrue(ms.matches_new(stored, frame))
        self.assertEqual(json.loads(json.dumps(info['heads_up'])), summary['master_shortlist']['heads_up'])


# ---------------------------------------------------------------------------
# Weekly report: heads-up vs losses
# ---------------------------------------------------------------------------

def graded(n_weeks=30, per_week=12, seed=1, flag_every=3, extra_loss=0.0):
    rng = np.random.default_rng(seed)
    rows = []
    start = pd.Timestamp('2027-01-04T15:00:00Z')
    for w in range(n_weeks):
        for k in range(per_week):
            flagged = (w * per_week + k) % flag_every == 0
            p = 0.75
            lose = rng.random() < (1 - p) + (extra_loss if flagged else 0)
            rows.append({'kickoff_utc': (start + pd.Timedelta(days=7 * w, hours=k)).isoformat(),
                         'heads_up_version': hu.VERSION, 'cagey_no_loss_probability': p if k % 5 else None,
                         'pinnacle_no_loss_probability': p,
                         'result_status': 'LOST' if lose else 'WON', 'market': 'Asian Handicap Home +0.25',
                         'heads_up': ('RED FLAG · ' if flagged else 'No flags · ') + 'x',
                         'heads_up_against': 'rest' if flagged else None, 'heads_up_for': None,
                         'heads_up_price_selection_fair': 0.5,
                         'pinnacle_close_win_share': 0.47 if flagged else 0.51})
    return pd.DataFrame(rows)


class ReportTest(unittest.TestCase):
    def test_groups_count_losses_against_expected(self):
        frame = graded(n_weeks=2, per_week=6)
        frame = pd.concat([frame, frame.head(2).assign(heads_up_version='older', result_status='LOST')])  # not counted
        out = hu.review(frame)
        self.assertEqual(out['graded_picks'], 12)
        self.assertEqual(out['status'], 'collecting')
        red = next(f for f in out['verdicts'] if f['group'] == 'RED FLAG')
        flagged = frame.iloc[:12].loc[lambda f: f.heads_up.str.startswith('RED')]
        self.assertEqual(red['picks'], len(flagged))
        self.assertEqual(red['losses'], float(flagged.result_status.eq('LOST').sum()))
        self.assertAlmostEqual(red['expected'], 0.25 * len(flagged))  # cagey, Pinnacle stand-in where missing
        self.assertAlmostEqual(red['difference'], red['losses'] - red['expected'])
        self.assertEqual(red['status'], 'collecting')
        rest = out['tables']['against: rest']
        self.assertEqual([f['picks'] for f in rest], [len(flagged), 12 - len(flagged)])
        close = out['tables']['grading fact: selection-to-close movement']
        self.assertEqual(close[0]['picks'], len(flagged))  # 3 points against after selection
        self.assertEqual(out['picks_with_close'], 12)
        lines = hu.report_lines(out)
        self.assertEqual(lines[0], '## Heads-up vs losses')
        self.assertIn('Status: **collecting** (12 of 685 graded Asian handicap picks).', '\n'.join(lines))
        self.assertNotIn('REVIEW DUE', '\n'.join(lines))
        self.assertIn('Many facts are tested at once', '\n'.join(lines))

    def test_interval_resamples_whole_weeks(self):
        values = pd.Series([1.0, -1.0, 2.0, 0.0])
        weeks = pd.Series(['a', 'a', 'b', 'b'])
        low, high = hu.week_interval(values, weeks, 4000, 1)
        self.assertGreaterEqual(low, 0.0)  # week totals are 0 and 2: every resample sums to 0, 2 or 4
        self.assertLessEqual(high, 4.0)
        self.assertEqual((low, high), (0.0, 4.0))
        self.assertEqual(hu.week_interval(pd.Series(dtype=float), pd.Series(dtype=str), 10, 1), (None, None))

    def test_the_table_shows_an_interval_from_six_weeks_and_the_bar_is_unchanged(self):
        config = hu.load_config()
        config['report']['review_graded_ah_picks'] = 60
        five, six = (hu.review(graded(n_weeks=n, per_week=20, extra_loss=0.5), config) for n in (5, 6))
        cell = lambda found: next(line for line in hu.report_lines(found) if line.startswith('| RED FLAG |')).split(' | ')[5]  # noqa: E731
        red = next(f for f in five['verdicts'] if f['group'] == 'RED FLAG')
        self.assertEqual((red['weeks'], cell(five)), (5, 'n/a'))
        self.assertIsNotNone(red['low95'])  # the declared bar still reads it
        self.assertRegex(cell(six), r'^[-+][\d.]+ to [-+][\d.]+$')

    def test_the_bar_needs_numbers_interval_and_both_halves(self):
        config = hu.load_config()
        config['report']['review_graded_ah_picks'] = 300
        proven = hu.review(graded(extra_loss=0.4), config)
        red = next(f for f in proven['verdicts'] if f['group'] == 'RED FLAG')
        self.assertGreater(red['picks'], 40)
        self.assertGreater(red['low95'], 0)
        self.assertEqual(red['status'], 'PROVEN WARNING SIGN')
        self.assertEqual(proven['status'], 'HEADS-UP REVIEW DUE')
        self.assertIn('verdict: RED FLAG', proven['proven'])
        self.assertEqual(proven['tables']['against: rest'][0]['status'], 'PROVEN WARNING SIGN')
        self.assertEqual(proven['tables']['against: rest'][1]['status'], 'context')
        calm = hu.review(graded(extra_loss=0.0, seed=3), config)
        self.assertNotEqual(next(f for f in calm['verdicts'] if f['group'] == 'RED FLAG')['status'],
                            'PROVEN WARNING SIGN')
        few = hu.review(graded(extra_loss=0.4, n_weeks=20), config)  # 240 graded: below this test's 300
        self.assertEqual(few['status'], 'collecting')
        one_half = graded(extra_loss=0.0, seed=5)
        late = one_half.index >= len(one_half) // 2
        flagged = one_half.heads_up.str.startswith('RED')
        one_half.loc[late & flagged, 'result_status'] = 'LOST'  # all the excess in the second half
        one_half.loc[~late & flagged, 'result_status'] = 'WON'
        split = hu.review(one_half, config)
        red = next(f for f in split['verdicts'] if f['group'] == 'RED FLAG')
        self.assertLess(red['first_half'], 0)
        self.assertEqual(red['status'], 'not proven')

    def test_absences_by_verdict(self):
        frame = graded(n_weeks=2, per_week=6)
        directions = ['against', 'against', 'for', 'none', 'not captured', None] * 2
        frame['heads_up_absences_direction'] = directions
        frame.loc[1, 'heads_up'] = 'MIXED · x'
        frame.loc[2, 'heads_up'] = 'GREEN · x'
        out = hu.review(frame)
        groups = {f['group']: f for f in out['tables']['absences: by verdict']}
        self.assertEqual(list(groups), ['absences against the pick, RED FLAG (red)',
                                        'absences against the pick, MIXED (amber)', 'absences for the pick, GREEN',
                                        'absences for the pick, MIXED (amber)', 'absences captured, neither way',
                                        'absences not captured, not mapped or unavailable',
                                        'runs before absences were recorded (3 Dec 2026)'])
        words = frame.heads_up.map(hu.verdict)
        red = frame.heads_up_absences_direction.eq('against') & words.eq('RED FLAG')
        self.assertEqual(groups['absences against the pick, RED FLAG (red)']['picks'], int(red.sum()))
        self.assertEqual(groups['absences against the pick, MIXED (amber)']['picks'], 1)
        self.assertEqual(groups['absences for the pick, GREEN']['picks'], 1)
        self.assertEqual(groups['absences captured, neither way']['picks'], 2)
        self.assertEqual(groups['runs before absences were recorded (3 Dec 2026)']['picks'], 2)
        self.assertTrue(all(f['status'] == 'collecting' for f in groups.values()))  # 12 of 685 graded picks
        self.assertTrue(groups['absences against the pick, RED FLAG (red)']['warning_test'])
        self.assertIn('Absences: by verdict:', hu.report_lines(out))
        older = hu.review(graded(n_weeks=2, per_week=6))  # picks before absences: one group holds them all
        self.assertEqual(older['tables']['absences: by verdict'][-1]['picks'], 12)

    def test_running_effects_and_the_review_line(self):
        frame = graded(n_weeks=58, extra_loss=0.2)  # 696 picks
        frame['cagey_no_loss_probability'] = np.resize([.7, .75, .8, .74], len(frame))
        frame.loc[frame.index[:12], 'market'] = 'Home win'  # graded, but not an Asian handicap pick: 684 count
        frame['heads_up_price_move_points'] = 0.
        frame['gap_points'] = 0.
        out = hu.review(frame)
        self.assertEqual((out['graded_picks'], out['graded_ah_picks'], out['status']), (696, 684, 'collecting'))
        self.assertNotIn('REVIEW DUE', '\n'.join(hu.report_lines(out)))
        frame.loc[frame.index[0], 'market'] = 'Asian Handicap Away +0.00'
        out = hu.review(frame)
        text = '\n'.join(hu.report_lines(out))
        self.assertEqual((out['status'], out['review_due']), ('HEADS-UP REVIEW DUE', True))
        self.assertIn('**HEADS-UP REVIEW DUE**: 685 graded Asian handicap picks, target 685.', text)
        effects = {e['component']: e for e in out['effects']}
        self.assertEqual(list(effects), ['verdict', 'price movement', 'rest / congestion', 'table stakes', 'absences',
                                         'research gap'])
        for name in ('verdict', 'rest / congestion'):  # a flag against that loses more points the right way
            self.assertGreater(effects[name]['low95'], 0)
            self.assertLess(effects[name]['low95'], effects[name]['points'])
            self.assertGreater(effects[name]['high95'], effects[name]['points'])
        self.assertIsNone(effects['price movement']['points'])  # no flag: no figure
        self.assertIn('| Price movement | 685 / 685 | 685 | 0 / 0 | too few flags | n/a | 1090 |', text)
        self.assertEqual(effects['absences']['graded'], 0)  # no run recorded absences

    def test_the_research_gap_restarts_at_the_a2_release(self):
        frame = graded(n_weeks=1, per_week=5).assign(
            gap_points=-9., heads_up_against='research',
            snapshot_generated_utc=['2026-12-14T16:00:13.411142+00:00', '2026-12-15T06:00:00Z', '2026-12-15T16:00:00.5Z',
                                    '2026-12-16T16:00:00Z', '2026-12-16T16:00:00Z'],
            research_model=['C6S2', 'C6S2', 'A2', None, 'C6S2'])  # earlier, before the merge, A2, UCL, rolled back
        out = hu.review(frame)
        effects = {e['component']: e for e in out['effects']}
        self.assertEqual((effects['research gap']['graded'], effects['research gap']['against']), (2, 2))
        self.assertEqual(effects['verdict']['graded'], 5)
        self.assertEqual([f['picks'] for f in out['tables']['against: research']], [2, 0])
        self.assertIn('| Research gap (since 15 Dec 2026, A2) | 2 / 685 |', '\n'.join(hu.report_lines(out)))

    def test_an_older_summary_prints_nothing(self):
        self.assertEqual(hu.report_lines({'graded_picks': 12, 'status': 'collecting'}), [])

    def test_empty_review(self):
        out = hu.review(pd.DataFrame())
        self.assertEqual((out['graded_picks'], out['status']), (0, 'collecting'))
        self.assertTrue(hu.report_lines(out))


if __name__ == '__main__':
    unittest.main()
