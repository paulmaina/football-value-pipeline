"""Abandoned and awarded matches (abandoned_matches.py, pick_matches.py): Pinnacle's Soccer Rule 2 in every list, the Lucky
trebles and the bets Paul placed. Every club, price, result, fixture list and bet is invented, but for the names of real
abandoned matches."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import abandoned_matches as am
import bet_ledger
import front_page
import lucky_multibet as lm
from offline_test_case import OfflineQuotePolicyTestCase
import performance_tracking as pt
import pick_matches as pm
import price_edge_tracking as pet
from test_pick_matches import CLOCK, FRIDAY_RUN, LISTS, SATURDAY, ReviewCase, lucky_record, pick, result
import treble_ledger as tl

UTC = timezone.utc
SINCE = datetime(2026, 10, 10, tzinfo=UTC)
LEGS = [pick(price=1.40), pick(home='Eastham', away='Westbury', price=1.30), pick(home='Playa', away='Sierra', price=1.25)]
OTHERS = [result(SATURDAY, home='Eastham', away='Westbury', number=2), result(SATURDAY, home='Playa', away='Sierra', number=3)]


def listed(status='Ab', kickoff=SATURDAY, home='Northtown', away='Southport', finished=False, awarded=False, number=7):
    """A match of FotMob's stored fixture list."""
    return {'fixture_id': str(number), 'kickoff_utc': kickoff.strftime('%Y-%m-%dT%H:%M:%SZ'), 'status': status,
            'finished': finished, 'awarded': awarded, 'cancelled': not finished, 'postponed': status == 'Ab',
            'home_team': home, 'away_team': away, 'round': '20'}


def book(*fixtures, league='EPL', read_at=CLOCK):
    return {(league, 2026): {'fixtures': list(fixtures), 'list_fetched_at_utc': read_at.isoformat()}}


def entry(minute=60, score='0-1', **extra):
    return {'league': 'Premier League', 'home_team': 'Northtown', 'away_team': 'Southport', 'kickoff_utc': SATURDAY.isoformat(),
            'ended_minute': minute, 'score': score, 'source': 'https://example.test/report', **extra}


def by_hand(*entries):
    """by_hand() on these entries."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'hand.json'
        path.write_text(json.dumps({'matches': list(entries)}), encoding='utf-8')
        return am.by_hand(path)


def why(schedule, records=()):
    return [(e['why'], e['home_team'], e['kickoff_utc']) for e in am.from_fotmob(schedule, list(records), SINCE)]


class FoundTest(unittest.TestCase):
    """Which matches the stored fixture lists name."""

    def test_abandoned_once_twelve_hours_have_passed(self):
        for hours, found in ((3, []), (11.9, []), (12, [(am.ABANDONED, 'Northtown', SATURDAY.isoformat())])):
            self.assertEqual(why(book(listed(), read_at=SATURDAY + timedelta(hours=hours))), found)

    def test_completed_postponed_or_older_matches_are_not_named(self):
        self.assertEqual(why(book(listed('FT', finished=True), listed('PP', home='Eastham', away='Westbury'), listed(
            None, home='Playa', away='Sierra'), listed(kickoff=SINCE - timedelta(days=1), home='Old', away='Older'))), [])

    def test_finished_on_another_day(self):
        """Stopped on Saturday, finished on Sunday: our result keeps Saturday's kickoff and the list has Sunday's."""
        sunday = listed('FT', SATURDAY + timedelta(hours=22), finished=True)
        self.assertEqual(why(book(sunday), [result(SATURDAY)]), [(am.FINISHED_LATER, 'Northtown', SATURDAY.isoformat())])
        # The same match with the same day in both, or a second meeting of the clubs, is nothing.
        self.assertEqual(why(book(sunday), [result(SATURDAY + timedelta(hours=22))]), [])
        self.assertEqual(why(book(listed('FT', finished=True), listed('FT', datetime(2027, 5, 12, 19, tzinfo=UTC), finished=True)),
                             [result(SATURDAY)]), [])

    def test_awarded(self):
        """An awarded win counts as no result, unless we hold the score from the pitch."""
        awarded = book(listed('AW', finished=True, awarded=True))
        named = [(am.AWARDED, 'Northtown', SATURDAY.isoformat())]
        self.assertEqual(why(awarded), named)
        self.assertEqual(why(awarded, [result(SATURDAY)]), [])  # football-data.org: an awarded score is never FINISHED
        europe = book(listed('AW', finished=True, awarded=True), league='UEL')
        for days, found in ((1, []), (6, named)):
            ours = {**result(SATURDAY, (3, 0), code='EL'), 'source': 'Cornerflick + Fixture Download',
                    'first_verified_at_utc': (SATURDAY + timedelta(days=days)).isoformat()}
            self.assertEqual(why(europe, [ours]), found)

    def test_real_names(self):
        """The five abandoned matches in the stored lists of past seasons, under other sources' spellings."""
        for league, name, home, away, row in (
                ('EPL', 'Premier League', 'AFC Bournemouth', 'Luton Town', ('Bournemouth', 'Luton')),
                ('Ligue1', 'Ligue 1', 'Montpellier', 'Clermont Foot', ('Montpellier HSC', 'Clermont Foot 63')),
                ('Championship', 'Championship', 'Blackburn Rovers', 'Ipswich Town', ('Blackburn', 'Ipswich')),
                ('Championship', 'Championship', 'Charlton Athletic', 'Portsmouth', ('Charlton', 'Portsmouth FC')),
                ('SerieA', 'Serie A', 'Roma', 'Lens', ('AS Roma', 'RC Lens'))):
            found = am.from_fotmob(book(listed(home=home, away=away), listed(None, home='Playa', away='Sierra'), league=league),
                                   [], SINCE)
            given = {'league': name, 'home_team': row[0], 'away_team': row[1], 'kickoff_utc': SATURDAY.isoformat()}
            self.assertEqual(am.of(given, found)['home_team'], home)
            for other in ({'kickoff_utc': (SATURDAY + timedelta(hours=13)).isoformat()}, {'league': 'La Liga'},
                          {'home_team': 'Playa', 'away_team': 'Sierra'}):
                self.assertIsNone(am.of({**given, **other}, found))

    def test_the_league_that_does_not_mark_awards_gets_none(self):
        """Cornerflick and Fixture Download give an awarded Europa League score like any other."""
        records = [{**result(SATURDAY, (3, 0), code='EL')}, {**result(SATURDAY, home='Eastham', away='Westbury', code='EL')}]
        with patch('ungraded_review.fotmob_schedule',
                   return_value=book(listed('AW', finished=True, awarded=True), league='UEL')):
            self.assertEqual(am.without_awarded(records, 'root', 'UEL'), records[1:])
            self.assertEqual(am.without_awarded(records, 'root', 'EPL'), records)

    def test_an_awarded_match_is_no_result_at_football_data_org(self):
        from test_performance_tracking import final
        self.assertIsNotNone(pt.verified_record('PL', final()))
        self.assertIsNone(pt.verified_record('PL', {**final(), 'status': 'AWARDED'}))


class SavedTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'out'

    def save(self, schedule, hand=(), since=SINCE):
        with patch('ungraded_review.fotmob_schedule', return_value=schedule), \
                patch.object(am, 'by_hand', return_value=by_hand(*hand)):
            found = am.review(self.root, [], since)
        self.assertEqual(am.load(self.root), found)
        return [(e['why'], e['source']) for e in found]

    def test_a_match_once_found_stays_found(self):
        self.assertEqual(am.load(self.root), [])
        self.assertEqual(self.save(book()), [])
        self.assertEqual(self.save(book(listed())), [(am.ABANDONED, 'FotMob match 7')])
        # The league lets the score at the 57th minute stand and FotMob calls the match finished: still a refund.
        self.assertEqual(self.save(book(listed('FT', finished=True))), [(am.ABANDONED, 'FotMob match 7')])

    def test_the_entry_kept_by_hand_goes_first_and_can_be_taken_back(self):
        self.save(book(listed()))
        self.assertEqual(self.save(book(listed()), [entry(88)]), [(am.STANDS, 'https://example.test/report')])
        self.assertEqual(self.save(book(listed()), [entry(60)]), [(am.ABANDONED, 'https://example.test/report')])
        self.assertEqual(self.save(book(listed())), [(am.ABANDONED, 'FotMob match 7')])
        self.assertEqual(self.save(book()), [(am.ABANDONED, 'FotMob match 7')])

    def test_the_file_in_the_repository_is_right(self):
        am.by_hand()

    def test_nothing_that_decides_reads_it(self):
        readers = {path.name for path in Path(am.__file__).parent.glob('*.py') if 'abandoned_matches' in
                   path.read_text(encoding='utf-8')} - {'abandoned_matches.py'}
        self.assertEqual(readers, {'bet_ledger.py', 'performance_tracking.py', 'pick_matches.py', 'price_edge_tracking.py',
                                   'research_a2_review.py', 'treble_ledger.py', 'workflow_checks.py'})

    def test_a_wrong_entry_is_named(self):
        for wrong in ({'ended_minute': '88'}, {'ended_minute': 0}, {'score': '2:1'}, {'league': 'No league'}, {'kickoff_utc': ''},
                      {'source': 'I saw it'}, {'home_team': ''}, {'extra': 1}):
            with self.subTest(wrong=wrong), self.assertRaisesRegex(ValueError, 'abandoned_matches.json, match 2'):
                by_hand(entry(), {**entry(), **wrong})
        without = entry()
        del without['score']
        with self.assertRaisesRegex(ValueError, 'match 1'):
            by_hand(without)


class ListsTest(ReviewCase):
    """The weekly price-edge review of picks on an abandoned match."""

    def graded(self, stopped, records=(), picks=None):
        with patch.object(am, 'load', return_value=stopped):
            return self.review([(FRIDAY_RUN, picks or [pick()])], list(records))

    def test_refunded_in_every_list(self):
        """Even when a source gives a score later on."""
        stopped = am.from_fotmob(book(listed()), [], SINCE)
        for records in ([], [result(SATURDAY, (0, 3))], [result(SATURDAY + timedelta(days=40), (0, 3))]):
            self.assertEqual(self.graded(stopped, records), {name: [] for name in LISTS})
            self.assertEqual([self.alarm(key) for key in ('master', 'lucky', 'cagey')], [(0, 0)] * 3)
            self.assertEqual(self.summary['ungraded_review']['count'], 0)
            found, = self.summary[pm.KEY]['matches']
            self.assertEqual((found['why'], found['abandoned'], found['played_utc']), (pm.ABANDONED, am.ABANDONED, None))
            self.assertEqual(sorted(found['lists']), ['Lucky_Picks', 'cagey tier', 'master', 'research list'])
        report = (self.root / pet.OUTPUT_DIR / 'report.md').read_text(encoding='utf-8')
        self.assertIn('refunded: abandoned, not completed within 12 hours |', report)
        self.assertIn('add it to abandoned_matches.json with the minute and the score', report)

    def test_the_85th_minute_decides(self):
        """The score when the match was ended stands, not an awarded or a replayed one."""
        later = [result(SATURDAY, (3, 0))]
        for minute, status in ((84, None), (85, 'LOST'), (91, 'LOST')):
            lists = self.graded(by_hand(entry(minute)), later)
            for name, rows in lists.items():
                self.assertEqual([(r['result_status'], r['final_score']) for r in rows],
                                 [(status, '0-1')] if status else [], (minute, name))
            self.assertEqual(self.alarm('master'), (1, 1) if status else (0, 0))

    def test_another_match_is_graded_as_before(self):
        stopped = am.from_fotmob(book(listed(home='Eastham', away='Westbury')), [], SINCE)
        lists = self.graded(stopped, [result(SATURDAY, (0, 1))])
        self.assertEqual({name: [r['result_status'] for r in rows] for name, rows in lists.items()},
                         {name: ['LOST'] for name in LISTS})
        self.assertEqual(self.summary[pm.KEY]['matches'], [])

    def test_a_treble_leg_counts_as_refunded(self):
        stopped = am.from_fotmob(book(listed()), [], SINCE)
        lists = self.graded(stopped, [result(SATURDAY, (0, 3)), *OTHERS], LEGS)
        bet, = self.summary[lm.KEY]['bets']
        self.assertEqual((bet['state'], bet['no_loss']), (lm.SETTLED, True))
        self.assertAlmostEqual(bet['return'], 1.30 * 1.25 - 1)
        self.assertEqual({p['home_team']: p['result_status'] for p in bet['picks']},
                         {'Northtown': 'REFUNDED', 'Eastham': 'WON', 'Playa': 'WON'})
        self.assertEqual(sorted(r['home_team'] for r in lists['lucky_picks_picks.csv']), ['Eastham', 'Playa'])

    def test_a_lost_leg_loses_the_treble_at_once(self):
        """One leg lost, one won, and one has no result yet. The set, compared with single bets, still waits."""
        lost = [result(SATURDAY, (0, 2), home='Eastham', away='Westbury', number=2), OTHERS[1]]
        self.graded([], lost, LEGS)
        info = self.summary[lm.KEY]
        bet, = info['bets']
        self.assertEqual((bet['state'], bet['return'], bet['no_loss'], bet['graded_legs']), (lm.SETTLED, -1.0, False, 2))
        self.assertEqual((info['bet_totals']['settled'], info['bet_totals']['waiting'], info['bet_totals']['units']), (1, 0, -1.0))
        self.assertEqual([s['state'] for s in info['sets']], [lm.WAITING])
        self.assertEqual(front_page.treble_totals(info['bets'])['lost'], 1)

    def test_a_treble_without_a_lost_leg_waits(self):
        for records in ([], OTHERS):
            self.graded([], records, LEGS)
            self.assertEqual(self.summary[lm.KEY]['bets'][0]['state'], lm.WAITING)
        half = [{**leg, 'lucky_set_start_utc': FRIDAY_RUN.isoformat(), 'lucky_bet': 1, 'lucky_bet_legs': 3, 'result_status': status,
                 'unit_profit': profit} for leg, status, profit in zip(LEGS, ('HALF_LOST', 'WON', None), (-0.5, 0.3, None))]
        self.assertEqual(lm.bets(half, CLOCK)[0]['state'], lm.WAITING)  # half a leg lost loses half


class ForecastReportTest(OfflineQuotePolicyTestCase):
    """performance_tracking.review from the stored fixture list to the grades, and the check that recounts them."""

    def reviewed(self, hand=(), status='Ab', league='Premier League', key='EPL'):
        from test_performance_tracking import KICK, T0, final, fixture, pick as value_pick
        from workflow_checks import report_check
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root, raw = Path(folder.name) / 'football_output_v2', Path(folder.name) / 'football_output_v2/raw'
        raw.mkdir(parents=True)
        given = {**fixture(), 'league': league}
        pd.DataFrame([given]).to_csv(raw / 'all_leagues_predictions.csv', index=False)
        pd.DataFrame([{**value_pick(), 'league': league}]).to_csv(raw / 'conservative_bet_shortlist.csv', index=False)
        pt.write_json(raw / 'conservative_bet_summary.json', {'generated_at_utc': T0.isoformat(), 'n_fixtures': 1,
                      'n_shortlisted': 1, 'n_strict_qualified': 1, 'n_provisional_watchlist': 0})
        pt.capture('a' * 40, root=root, captured_at=T0)
        season = KICK.year if KICK.month >= 7 else KICK.year - 1
        pt.write_json(Path(folder.name) / f'fotmob_collector/data/checkpoints/league_{key}_{season}-{season + 1}.json', {
            'league_key': key, 'season': f'{season}/{season + 1}', 'list_fetched_at_utc': (KICK + timedelta(days=2)).isoformat(),
            'fixture_list': [listed(status, KICK, given['home_team'], given['away_team'])]})
        record = pt.verified_record('PL', final())
        pt.write_json(root / 'performance/verified_results.json', {'PL:90002': record})
        hand = [{**entry(), **given, 'kickoff_utc': KICK.isoformat(), **h} for h in hand]
        with patch('performance_tracking.collect_results', return_value=([record], {})), \
                patch.object(am, 'by_hand', return_value=by_hand(*({k: h[k] for k in am.FIELDS} for h in hand))):
            pt.review(root=root, clock=KICK + timedelta(days=3))
        report_check(root)
        self.root = root
        return ([(r['status'], r['final_score']) for r in pt.read_csv(root / 'performance/shortlist_grades.csv')],
                [r['status'] for r in pt.read_csv(root / 'performance/shortlist_run_history.csv')],
                pt.load_json(root / 'performance/metrics.json', {}))

    def test_refunded(self):
        latest, history, metrics = self.reviewed()
        self.assertEqual((latest, history), ([], [pm.ABANDONED]))
        self.assertEqual((metrics['shortlist']['total'], metrics['shortlist_run_history']['total'],
                          metrics['unique_shortlisted_fixtures']), (0, 0, 0))

    def test_the_result_stands(self):
        (latest,), history, metrics = self.reviewed([{'ended_minute': 88, 'score': '0-4'}])
        self.assertEqual((latest[1], history), ('0-4', [latest[0]]))
        self.assertIn(latest[0], ('WON', 'LOST'))
        self.assertEqual(metrics['shortlist']['graded'], 1)
        # The check refuses a grade of the replayed match, and one it cannot trace to the saved file.
        from workflow_checks import report_check
        (self.root / 'performance/abandoned_matches.json').write_text('[]', encoding='utf-8')
        with self.assertRaises(ValueError):
            report_check(self.root)

    def test_a_turkish_result_stands_without_a_downloaded_file(self):
        (latest,), history, _ = self.reviewed([{'ended_minute': 88, 'score': '0-4'}], league='Super Lig', key='SuperLig')
        self.assertEqual((latest[1], history), ('0-4', [latest[0]]))

    def test_a_match_that_was_completed_is_graded(self):
        latest, history, _ = self.reviewed(status='FT')
        self.assertEqual((len(latest), history), (1, [latest[0][0]]))
        self.assertEqual(am.load(self.root), [])


class PlacedBetTest(OfflineQuotePolicyTestCase):
    """Invented bets in a temporary folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'out'
        pt.write_json(self.root / am.FILE, am.from_fotmob(book(listed()), [], SINCE))

    def single(self, bookmaker):
        bet = {'bet_id': 'invented', 'placed_at_utc': FRIDAY_RUN.isoformat(), **{k: pick()[k] for k in (
            'league', 'home_team', 'away_team', 'kickoff_utc', 'market', 'handicap_side', 'handicap_line',
            'offered_decimal_odds')}, 'bookmaker': bookmaker, 'stake': 50, 'currency': 'KES'}
        bet_ledger.write(self.root / bet_ledger.INPUT, bet_ledger.validate([bet]))
        bet_ledger.review_private(self.root, [], [result(SATURDAY, (0, 3))], CLOCK)
        row, = pt.read_csv(self.root / bet_ledger.DIRECTORY / 'graded_bets.csv')
        return row['result_status'], round(float(row['cash_profit']), 6)

    def treble(self, bookmaker, records):
        (self.root / tl.FILE).unlink(missing_ok=True)
        with patch.object(tl, 'current_set', return_value={**lucky_record(FRIDAY_RUN, LEGS), 'commit': 'c' * 40}):
            tl.record(self.root, 100.0, 1.40 * 1.30 * 1.25, ask=lambda _: 'yes', show=lambda _: None, now=lambda: FRIDAY_RUN,
                      bookmaker=bookmaker)
        tl.review(self.root, records, CLOCK)
        bet, = tl.shown(self.root)['bets']
        return bet['returned']

    def test_the_refund_is_pinnacles_only(self):
        self.assertEqual(self.single('Pinnacle'), ('REFUNDED', 0))
        self.assertEqual(self.single('Another Bookmaker'), ('LOST', -50))

    def test_a_result_that_stands(self):
        pt.write_json(self.root / am.FILE, by_hand(entry(85, '1-0')))
        self.assertEqual(self.single('Pinnacle'), ('WON', 20))

    def test_a_placed_treble(self):
        self.assertAlmostEqual(self.treble('Pinnacle', OTHERS), 100 * 1.30 * 1.25)
        self.assertIsNone(self.treble('Another Bookmaker', OTHERS))  # its own rules: it waits for a result
        lost = [result(SATURDAY, (0, 2), home='Eastham', away='Westbury', number=2)]  # and Playa has no result yet
        for bookmaker in ('Pinnacle', 'Another Bookmaker'):
            self.assertEqual(self.treble(bookmaker, lost), 0)


if __name__ == '__main__':
    unittest.main()
