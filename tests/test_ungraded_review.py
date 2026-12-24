"""Picks still ungraded 48 hours after kickoff in the weekly price-edge report (Paul, 20 Dec 2026), report only.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import ungraded_review as ur

REPO = Path(__file__).resolve().parents[1]
CLOCK = pd.Timestamp('2026-12-20T19:00:00Z')


def pick(home, kickoff, status=None, league='Super Lig', market='Asian Handicap Home +0.50', away='Away'):
    return {'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff, 'market': market,
            'result_status': status}


def fixture(fid, home, away, kickoff, *, finished=False, postponed=False, rnd='11'):
    return {'fixture_id': fid, 'kickoff_utc': kickoff, 'status': 'FT' if finished else 'PP' if postponed else None,
            'finished': finished, 'cancelled': postponed, 'postponed': postponed, 'awarded': False,
            'home_team': home, 'away_team': away, 'round': rnd}


# The three matches of 20 Dec 2026 as FotMob's stored fixture lists gave them, written as fixtures.
SCHEDULE = {
    ('PrimeiraLiga', 2026): {'list_fetched_at_utc': '2026-12-20T12:48:41Z', 'fixtures': [
        fixture('5887676', 'Nacional', 'Académico Viseu', '2026-11-08T15:30:00Z', finished=True),
        fixture('5887674', 'Estoril', 'Marítimo', '2027-01-04T20:15:00Z'),
        fixture('5887827', 'Marítimo', 'Estoril', '2027-04-04T16:00:00Z', rnd='28'),
        fixture('5887829', 'Académico Viseu', 'Nacional', '2027-04-04T16:00:00Z', rnd='28')]},
    ('Eredivisie', 2026): {'list_fetched_at_utc': '2026-12-20T12:48:37Z', 'fixtures': [
        fixture('5781825', 'ADO Den Haag', 'Excelsior', '2026-12-06T15:45:00Z', postponed=True, rnd='15'),
        fixture('5781986', 'Excelsior', 'ADO Den Haag', '2027-05-16T12:30:00Z', rnd='33'),
        fixture('5781990', 'AZ', 'Ajax', '2027-05-16T12:30:00Z', rnd='33')]},
}


def postponed_lists(nacional_graded_on_tier=True):
    nacional = dict(league='Primeira Liga', away='Académico de Viseu')
    estoril = dict(league='Primeira Liga', away='CS Maritimo')
    haag = dict(league='Eredivisie', away='Excelsior')
    tier = [pick('Nacional', '2026-11-07T15:30:00+00:00', **nacional),
            pick('Estoril', '2026-11-08T15:30:00+00:00', **estoril),
            pick('ADO Den Haag', '2026-12-06T15:45:00+00:00', **haag),
            pick('Late', '2026-12-17T15:00:00+00:00')]
    if nacional_graded_on_tier:
        tier.append(pick('Nacional', '2026-11-08T15:30:00+00:00', 'REFUNDED', **nacional))
    research = [pick('Nacional', '2026-11-07T15:30:00+00:00', **nacional),
                pick('Nacional', '2026-11-08T15:30:00+00:00', 'LOST', **nacional),
                pick('Estoril', '2026-11-08T15:30:00+00:00', **estoril)]
    master = [pick('ADO Den Haag', '2026-12-06T15:45:00+00:00', **haag)]
    return {'master': pd.DataFrame(master), 'cagey tier': pd.DataFrame(tier), 'research list': pd.DataFrame(research)}


class UngradedReviewTest(unittest.TestCase):
    def test_lists_matches_past_48_hours_without_a_result_once(self):
        master = pd.DataFrame([pick('A', '2026-12-18T17:00:00+00:00'), pick('B', '2026-12-18T17:00:00+00:00', 'WON'),
                               pick('C', '2026-12-19T20:00:00+00:00')])
        tier = pd.DataFrame([pick('A', '2026-12-18T17:00:00+00:00', market='Asian Handicap Home +1.00'),
                             pick('D', '2026-10-25T15:00:00+00:00', league='Primeira Liga')])
        info = ur.review({'master': master, 'cagey tier': tier, 'research list': pd.DataFrame()}, CLOCK)
        self.assertEqual(info['count'], 2)
        self.assertEqual(info['picks'], 3)
        first, second = info['matches']
        self.assertEqual((first['home_team'], first['leaving_window']), ('D', True))
        self.assertEqual((second['home_team'], second['lists'], second['picks']), ('A', ['master', 'cagey tier'], 2))
        alert = ur.alert({ur.KEY: info})
        self.assertIn(ur.ALERT, alert[0])
        self.assertIn('never be graded', alert[0])
        text = '\n'.join(ur.lines({ur.KEY: info}))
        self.assertIn('A v Away', text)
        self.assertIn('(leaving soon)', text)
        json.dumps(info)

    def test_nothing_ungraded(self):
        info = ur.review({'master': pd.DataFrame([pick('A', '2026-12-18T17:00:00Z', 'LOST')])},
                         CLOCK.tz_localize(None))
        self.assertEqual((info['count'], ur.alert({ur.KEY: info})), (0, []))
        self.assertIn('None.', ur.lines({ur.KEY: info}))
        self.assertEqual(ur.lines({}), [])

    def test_postponed_and_moved_matches_are_named_and_leave_the_alert(self):
        info = ur.review(postponed_lists(), CLOCK, 60, SCHEDULE)
        why = {r['home_team']: r for r in info['matches']}
        self.assertEqual({k: r['reason'] for k, r in why.items()},
                         {'Nacional': ur.GRADED_ELSEWHERE, 'Estoril': ur.RESCHEDULED, 'ADO Den Haag': ur.POSTPONED,
                          'Late': ur.MISSING})
        self.assertEqual(why['Estoril']['fotmob_fixture_id'], '5887674')  # the reviewed name, home and away kept
        self.assertEqual(why['ADO Den Haag']['fotmob_fixture_id'], '5781825')
        self.assertEqual((info['count'], info['picks'], info['missing'], info['missing_picks']), (4, 7, 1, 1))
        alert = ur.alert({ur.KEY: info})
        self.assertTrue(alert[0].startswith(f'> **{ur.ALERT}**: 1 match(es), 1 pick(s)'))
        self.assertNotIn('never be graded', alert[0])  # the matches leaving the window are explained ones
        text = '\n'.join(ur.lines({ur.KEY: info}))
        self.assertIn('played 2026-11-08 15:30 UTC; the pick under that kickoff is graded', text)
        self.assertIn('postponed, now 2027-01-04 20:15 UTC (FotMob); not played yet', text)
        self.assertIn('postponed (FotMob), no new date', text)
        self.assertIn('| no result yet |', text)
        json.dumps(info)

    def test_an_awarded_match_is_named_and_leaves_the_alert(self):
        given = {**fixture('1', 'Home', 'Away', '2026-12-13T16:00:00Z', finished=True), 'status': 'AW', 'awarded': True}
        lists = {'master': pd.DataFrame([pick('Home', '2026-12-13T16:00:00+00:00')])}
        schedule = {('SuperLig', 2026): {'fixtures': [given], 'list_fetched_at_utc': None}}
        info = ur.review(lists, CLOCK, 60, schedule)
        self.assertEqual((info['count'], info['missing'], info['matches'][0]['reason']), (1, 0, ur.AWARDED))
        self.assertEqual(ur.alert({ur.KEY: info}), [])
        self.assertIn('never graded, Pinnacle refunds the bet', '\n'.join(ur.lines({ur.KEY: info})))
        self.assertEqual(ur.review(lists, CLOCK, 60, {('SuperLig', 2026): {
            'fixtures': [{**given, 'awarded': False}]}})['missing'], 1)  # finished without a result here: still an alert

    def test_a_moved_match_stays_missing_unless_every_list_graded_it(self):
        info = ur.review(postponed_lists(nacional_graded_on_tier=False), CLOCK, 60, SCHEDULE)
        nacional = next(r for r in info['matches'] if r['home_team'] == 'Nacional')
        self.assertEqual(nacional['reason'], ur.MISSING)

    def test_fails_closed_without_one_exact_fixture(self):
        ambiguous = {key: {**book, 'fixtures': book['fixtures'] + book['fixtures'][:1]}
                     for key, book in SCHEDULE.items()}
        info = ur.review(postponed_lists(), CLOCK, 60, ambiguous)
        self.assertEqual(next(r for r in info['matches'] if r['home_team'] == 'Nacional')['reason'], ur.MISSING)
        unreviewed = dict(postponed_lists())
        unreviewed['research list'] = pd.DataFrame([pick('Estoril', '2026-11-08T15:30:00+00:00',
                                                         league='Primeira Liga', away='Maritimo Funchal')])
        info = ur.review({'research list': unreviewed['research list']}, CLOCK, 60, SCHEDULE)
        self.assertEqual(info['matches'][0]['reason'], ur.MISSING)
        swapped = ur.review({'master': pd.DataFrame([pick('Excelsior', '2026-12-06T15:45:00+00:00',
                                                          league='Eredivisie', away='ADO Den Haag')])},
                            CLOCK, 60, SCHEDULE)
        self.assertEqual(swapped['matches'][0]['reason'], ur.MISSING)  # the reverse fixture: its round is in May
        alone = {('PrimeiraLiga', 2026): {'fixtures': [f for f in SCHEDULE[('PrimeiraLiga', 2026)]['fixtures']
                                                        if f['fixture_id'] != '5887676']}}
        estoril = next(r for r in ur.review(postponed_lists(), CLOCK, 60, alone)['matches']
                       if r['home_team'] == 'Estoril')
        self.assertEqual(estoril['reason'], ur.MISSING)  # no other fixture of round 11 near 8 Nov: not shown moved
        self.assertEqual(ur.review(postponed_lists(), CLOCK, 60, None)['missing'], 4)  # no schedule: all missing

    def test_reads_the_stored_fixture_lists(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / ur.FOTMOB_CHECKPOINTS
            folder.mkdir(parents=True)
            (folder / 'league_Eredivisie_2026-2027.json').write_text(json.dumps({
                'league_key': 'Eredivisie', 'season': '2026/2027', 'list_fetched_at_utc': '2026-12-20T12:48:37Z',
                'fixture_list': SCHEDULE[('Eredivisie', 2026)]['fixtures']}), encoding='utf-8')
            (folder / 'league_Broken_2026-2027.json').write_text('{', encoding='utf-8')
            schedule = ur.fotmob_schedule(Path(tmp) / 'football_output_v2')
        self.assertEqual(list(schedule), [('Eredivisie', 2026)])
        self.assertEqual(schedule[('Eredivisie', 2026)]['fixtures'][0]['fixture_id'], '5781825')
        self.assertEqual(ur.fotmob_schedule(Path(tmp) / 'nowhere' / 'football_output_v2'), {})

    def test_nothing_that_decides_imports_it(self):
        importers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'ungraded_review' in names:
                    importers.add(path.name)
        self.assertEqual(importers, {'price_edge_tracking.py', 'abandoned_matches.py'})  # grading only, both


if __name__ == '__main__':
    unittest.main()
