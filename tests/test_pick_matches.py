"""Moved matches and late picks (pick_matches.py): Pinnacle's 12-hour rule in every list, the lost-pick alarms, the Lucky
trebles and the bets Paul placed. Every club, price, result and bet is invented."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import bet_ledger
import lost_pick_alarms as lpa
import lucky_multibet as lm
import lucky_picks
import lucky_sets as ls
import master_shortlist as ms
from offline_test_case import OfflineQuotePolicyTestCase
import performance_tracking as pt
import pick_matches as pm
import price_edge_tracking as pet
import treble_ledger as tl

UTC = timezone.utc
SATURDAY = datetime(2027, 1, 16, 15, tzinfo=UTC)
FRIDAY_RUN, SATURDAY_RUN = datetime(2027, 1, 15, 16, tzinfo=UTC), datetime(2027, 1, 16, 16, tzinfo=UTC)
CLOCK = datetime(2027, 1, 20, tzinfo=UTC)
LISTS = ('picks.csv', 'cagey_tier_picks.csv', 'master_shortlist_picks.csv', 'lucky_picks_picks.csv')


def pick(kickoff=SATURDAY, home='Northtown', away='Southport', league='Premier League', price=1.40, **extra):
    """One listed bet, Home +0.5, with what the value, cagey, master and Lucky lists each need."""
    return {'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff.isoformat(),
            'market': 'Asian Handicap Home +0.50', 'handicap_side': 'home', 'handicap_line': 0.5,
            'offered_decimal_odds': price, 'fair_odds': 1.30, 'bookmaker': 'Pinnacle', 'per_stake_cost': 0,
            'decision': 'SHORTLISTED', 'shortlist_source': 'value', 'selection_policy_version': pet.CAGEY_POLICY,
            'cagey_no_loss_probability': .77, 'ranking_no_loss_probability': .77, 'lucky_score': .77,
            'new_master_version': ms.VERSION_AH_LIVE, 'new_master_decision': 'SHORTLISTED', 'lucky_group': lucky_picks.GROUPS[0], **extra}


def result(kickoff, goals=(1, 0), home='Northtown', away='Southport', code='PL', number=1):
    return {'match_id': number, 'league_code': code, 'kickoff_utc': kickoff.isoformat(), 'home_team': home,
            'away_team': away, 'home_short_name': home, 'away_short_name': away, 'home_goals': goals[0],
            'away_goals': goals[1], 'source': 'football-data.org/v4', 'source_status': 'FINISHED',
            'source_duration': 'REGULAR'}


def lucky_record(made, legs):
    """A run's Lucky set of these picks, one treble."""
    first = min(leg['kickoff_utc'] for leg in legs)
    locks = datetime.fromisoformat(first) - timedelta(minutes=20)
    rows = [{**leg, 'lucky_set_start_utc': made.isoformat(), 'lucky_bet': 1, 'lucky_bet_legs': len(legs)} for leg in legs]
    return {'version': 'lucky-picks-v13', 'generated_at_utc': made.isoformat(), 'status': ls.OPEN, 'flags': {},
            'set': {'start_utc': made.isoformat(), 'locks_utc': locks.isoformat()}, 'picks': rows}


class ReviewCase(OfflineQuotePolicyTestCase):
    """The weekly price-edge review on an invented archive: every run listed `picks` in all four lists."""

    def review(self, runs, records, clock=CLOCK):
        """`runs`: (when it ran, its picks)."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root, archive = Path(folder.name) / 'out', []
        for i, (made, picks) in enumerate(runs):
            sha = f'{i:x}' * 40
            where = root / 'performance' / 'snapshots' / sha[:16]
            where.mkdir(parents=True)
            rows = [{**p, 'evaluated_at_utc': made.isoformat()} for p in picks]
            for name in (pet.TIER_FILE, ms.FILE):
                pd.DataFrame(rows).to_csv(where / name, index=False)
            (where / 'selection_summary.json').write_text(json.dumps({'lucky_picks': lucky_record(made, picks)}),
                                                          encoding='utf-8')
            meta = {'git_commit_sha': sha, 'captured_at_utc': (made + timedelta(minutes=5)).isoformat(),
                    'generated_at_utc': made.isoformat(), 'selection_policy_version': pet.CAGEY_POLICY,
                    'sha256': {pet.TIER_FILE: 'x', ms.FILE: 'x'}}
            archive.append((meta, [], rows))
        self.archive, self.root = archive, root
        with patch('closing_odds.load_observations', return_value=([], [])):
            self.summary = pet.review(root, archive, records, clock)
        read = lambda name: pd.read_csv(root / pet.OUTPUT_DIR / name).to_dict('records') if (
            (root / pet.OUTPUT_DIR / name).stat().st_size > 2) else []
        return {name: read(name) for name in LISTS}

    def alarm(self, key):
        found = self.summary[lpa.KEY]['alarms'][key]
        return found['graded_picks'], found['lost']


class MovedMatchTest(ReviewCase):
    def test_moved_a_day_and_picked_again_counts_the_second_pick_only(self):
        sunday = SATURDAY + timedelta(days=1)
        lists = self.review([(FRIDAY_RUN, [pick()]), (SATURDAY_RUN, [pick(sunday, price=1.35)])], [result(sunday, (0, 1))])
        for name, rows in lists.items():
            self.assertEqual([(r['kickoff_utc'], r['result_status'], r['offered_decimal_odds']) for r in rows],
                             [(sunday.isoformat(), 'LOST', 1.35)], name)
        self.assertEqual([self.alarm(key) for key in ('master', 'lucky', 'cagey')], [(1, 1)] * 3)
        moved, = self.summary[pm.KEY]['matches']
        self.assertEqual((moved['kickoff_utc'], moved['played_utc'], moved['why']),
                         (SATURDAY.isoformat(), sunday.isoformat(), pm.MOVED))
        self.assertEqual(sorted(moved['lists']), ['Lucky_Picks', 'cagey tier', 'master', 'research list'])
        report = (self.root / pet.OUTPUT_DIR / 'report.md').read_text(encoding='utf-8')
        self.assertIn('| 2027-01-16 15:00 | 2027-01-17 15:00 | Premier League | Northtown v Southport |', report)

    def test_moved_a_day_and_not_picked_again_counts_nowhere(self):
        lists = self.review([(FRIDAY_RUN, [pick()])], [result(SATURDAY + timedelta(days=1), (0, 1))])
        self.assertEqual(lists, {name: [] for name in LISTS})
        self.assertEqual([self.alarm(key) for key in ('master', 'lucky', 'cagey')], [(0, 0)] * 3)
        self.assertEqual(self.summary['new_master_picks'], 0)
        self.assertEqual(self.summary['ungraded_review']['count'], 0)  # refunded, not a missing result
        self.assertEqual(self.summary['recommendation_history']['value']['graded'], 0)

    def test_moved_by_two_hours_keeps_the_bet_and_counts_once(self):
        for hours in (2, -2, 12):
            played = SATURDAY + timedelta(hours=hours)
            again = SATURDAY - timedelta(hours=4)  # the second run lists the new time
            for runs, kickoff in (([(FRIDAY_RUN, [pick()])], SATURDAY),
                                  ([(FRIDAY_RUN, [pick()]), (again, [pick(played)])], played)):
                with self.subTest(hours=hours, runs=len(runs)):
                    lists = self.review(runs, [result(played, (0, 1))])
                    for name, rows in lists.items():
                        self.assertEqual([(r['kickoff_utc'], r['result_status']) for r in rows],
                                         [(kickoff.isoformat(), 'LOST')], name)
                    self.assertEqual(self.alarm('master'), (1, 1))
                    self.assertEqual(self.summary[pm.KEY]['matches'], [])

    def test_a_short_move_past_midnight_still_counts_once(self):
        """Listed for 23:30, then for 01:30: two dates, so two listings of one match."""
        late, played = datetime(2027, 1, 16, 23, 30, tzinfo=UTC), datetime(2027, 1, 17, 1, 30, tzinfo=UTC)
        lists = self.review([(SATURDAY_RUN - timedelta(hours=8), [pick(late)]), (SATURDAY_RUN, [pick(played, price=1.3)])],
                            [result(played, (0, 1))])
        for name, rows in lists.items():
            self.assertEqual([r['offered_decimal_odds'] for r in rows], [1.3], name)
        self.assertEqual(self.alarm('master'), (1, 1))

    def test_postponed_to_march_is_refunded(self):
        lists = self.review([(FRIDAY_RUN, [pick()])], [result(datetime(2027, 3, 9, 20, tzinfo=UTC))],
                            datetime(2027, 3, 11, tzinfo=UTC))
        self.assertEqual(lists, {name: [] for name in LISTS})
        self.assertEqual(self.summary[pm.KEY]['matches'][0]['why'], pm.MOVED)

    def test_clubs_that_meet_twice_are_not_a_moved_match(self):
        """A play-off repeats a league match: the first one's own result decides its pick."""
        played = [result(SATURDAY, (0, 1), number=1), result(datetime(2027, 5, 12, 19, tzinfo=UTC), (3, 0), number=2)]
        lists = self.review([(FRIDAY_RUN, [pick()])], played, datetime(2027, 5, 20, tzinfo=UTC))
        self.assertEqual([r['result_status'] for r in lists['master_shortlist_picks.csv']], ['LOST'])
        self.assertEqual(self.summary[pm.KEY]['matches'], [])


class LatePickTest(ReviewCase):
    def test_a_pick_made_after_the_real_kickoff_is_never_graded(self):
        """Brought forward to 12:00; Saturday's run at 13:00 still listed 15:00."""
        played, late = SATURDAY - timedelta(hours=3), SATURDAY - timedelta(hours=2)
        lists = self.review([(late, [pick()])], [result(played, (0, 1))])
        self.assertEqual(lists, {name: [] for name in LISTS})
        self.assertEqual(self.alarm('master'), (0, 0))
        self.assertEqual(self.summary[pm.KEY]['matches'][0]['why'], pt.LATE_FORECAST)

    def test_the_pick_made_before_it_still_counts(self):
        played, late = SATURDAY - timedelta(hours=3), SATURDAY - timedelta(hours=2)
        lists = self.review([(FRIDAY_RUN, [pick(price=1.25)]), (late, [pick(price=1.60)])], [result(played, (0, 1))])
        lucky = lists.pop('lucky_picks_picks.csv')
        for name, rows in lists.items():
            self.assertEqual([(r['offered_decimal_odds'], r['result_status']) for r in rows], [(1.25, 'LOST')], name)
        self.assertEqual(lucky, [])  # a set counts as it last stood before its lock, and that was the late one

    def test_a_treble_with_a_late_leg_never_settles(self):
        others = [pick(home='Eastham', away='Westbury'), pick(home='Playa', away='Sierra')]
        late = SATURDAY - timedelta(hours=2)
        self.review([(late, [pick(), *others])], [
            result(SATURDAY - timedelta(hours=3)), result(SATURDAY, home='Eastham', away='Westbury', number=2),
            result(SATURDAY, home='Playa', away='Sierra', number=3)])
        self.assertEqual([b['state'] for b in self.summary[lm.KEY]['bets']], [lm.TOO_LATE])


class LuckyLegTest(ReviewCase):
    def test_a_leg_moved_a_day_that_then_loses_is_refunded(self):
        legs = [pick(price=1.40), pick(home='Eastham', away='Westbury', price=1.30),
                pick(home='Playa', away='Sierra', price=1.25)]
        sunday = SATURDAY + timedelta(days=1)
        lists = self.review([(FRIDAY_RUN, legs)], [
            result(sunday, (0, 4)), result(SATURDAY, home='Eastham', away='Westbury', number=2),
            result(SATURDAY, home='Playa', away='Sierra', number=3)])
        bet, = self.summary[lm.KEY]['bets']
        self.assertEqual((bet['state'], bet['no_loss'], bet['graded_legs']), (lm.SETTLED, True, 3))
        self.assertAlmostEqual(bet['return'], 1.30 * 1.25 - 1)
        self.assertAlmostEqual(bet['combined_odds'], 1.30 * 1.25)
        self.assertEqual({p['home_team']: p['result_status'] for p in bet['picks']},
                         {'Northtown': 'REFUNDED', 'Eastham': 'WON', 'Playa': 'WON'})
        self.assertEqual(sorted(r['home_team'] for r in lists['lucky_picks_picks.csv']), ['Eastham', 'Playa'])
        self.assertEqual(self.alarm('lucky'), (2, 0))


class ForecastReportTest(OfflineQuotePolicyTestCase):
    """The value list in the forecast report (performance_tracking.review), and the check that recounts it."""

    def reviewed(self, *moves):
        """A run a day over these kickoffs of one match, then its result at the last one plus `self.gap`."""
        from test_performance_tracking import KICK, T0, final, fixture, pick as listed
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name) / 'football_output_v2'
        for i, days in enumerate(moves):
            raw, made, when = root / 'raw', T0 + timedelta(days=days), (KICK + timedelta(days=days)).isoformat()
            raw.mkdir(parents=True, exist_ok=True)
            pd.DataFrame([{**fixture(), 'kickoff_utc': when}]).to_csv(raw / 'all_leagues_predictions.csv', index=False)
            pd.DataFrame([{**listed(), 'kickoff_utc': when}]).to_csv(raw / 'conservative_bet_shortlist.csv', index=False)
            pt.write_json(raw / 'conservative_bet_summary.json', {'generated_at_utc': made.isoformat(), 'n_fixtures': 1,
                          'n_shortlisted': 1, 'n_strict_qualified': 1, 'n_provisional_watchlist': 0})
            pt.capture(f'{i:x}' * 40, root=root, captured_at=made)
        record = {**pt.verified_record('PL', final()), 'kickoff_utc': (KICK + timedelta(days=1)).isoformat()}
        pt.write_json(root / 'performance/verified_results.json', {'PL:90002': record})
        with patch('performance_tracking.collect_results', return_value=([record], {})):
            pt.review(root=root, clock=KICK + timedelta(days=4))
        from workflow_checks import report_check
        report_check(root)
        read = lambda name: [r['status'] for r in pt.read_csv(root / 'performance' / name)]
        return read('shortlist_grades.csv'), read('shortlist_run_history.csv'), pt.load_json(
            root / 'performance/metrics.json', {})

    def test_moved_a_day_and_picked_again(self):
        latest, history, metrics = self.reviewed(0, 1)
        self.assertEqual((len(latest), latest[0] in pet.NO_LOSS_STATUSES + ('LOST',)), (1, True))
        self.assertEqual(history, [pm.MOVED, latest[0]])
        self.assertEqual((metrics['shortlist']['total'], metrics['shortlist_run_history']['total'],
                          metrics['first_prediction_reference']['total']), (1, 1, 1))

    def test_moved_a_day_and_not_picked_again(self):
        latest, history, metrics = self.reviewed(0)
        self.assertEqual((latest, history), ([], [pm.MOVED]))
        self.assertEqual((metrics['shortlist']['total'], metrics['unique_shortlisted_fixtures']), (0, 0))


class PlacedBetTest(OfflineQuotePolicyTestCase):
    """Invented bets in a temporary folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'out'

    def single(self, bookmaker, played, goals=(0, 4)):
        bet = {'bet_id': 'invented', 'placed_at_utc': FRIDAY_RUN.isoformat(), **{k: pick()[k] for k in (
            'league', 'home_team', 'away_team', 'kickoff_utc', 'market', 'handicap_side', 'handicap_line',
            'offered_decimal_odds')}, 'bookmaker': bookmaker, 'stake': 50, 'currency': 'KES'}
        bet_ledger.write(self.root / bet_ledger.INPUT, bet_ledger.validate([bet]))
        bet_ledger.review_private(self.root, [], [result(played, goals)], datetime(2027, 3, 20, tzinfo=UTC))
        row, = pt.read_csv(self.root / bet_ledger.DIRECTORY / 'graded_bets.csv')
        return row['result_status'], float(row['cash_profit'])

    def test_the_12_hour_rule_is_pinnacles_only(self):
        sunday = SATURDAY + timedelta(days=1)
        self.assertEqual(self.single('Pinnacle', sunday), ('REFUNDED', 0))
        self.assertEqual(self.single(' pinnacle ', sunday), ('REFUNDED', 0))
        self.assertEqual(self.single('Pinnacle', datetime(2027, 3, 9, 20, tzinfo=UTC)), ('REFUNDED', 0))
        self.assertEqual(self.single('Another Bookmaker', sunday), ('LOST', -50))
        for hours in (2, 12, -2):
            self.assertEqual(self.single('Pinnacle', SATURDAY + timedelta(hours=hours)), ('LOST', -50))

    def test_a_placed_treble_follows_its_bookmaker(self):
        legs = [pick(price=1.40), pick(home='Eastham', away='Westbury', price=1.30)]
        found = {**lucky_record(FRIDAY_RUN, legs), 'commit': 'c' * 40}
        records = [result(SATURDAY + timedelta(days=1), (0, 4)),
                   result(SATURDAY, home='Eastham', away='Westbury', number=2)]
        said = []
        for bookmaker, back in (('Pinnacle', 1.30), ('Another Bookmaker', 0.0)):
            (self.root / tl.FILE).unlink(missing_ok=True)
            with patch.object(tl, 'current_set', return_value=found):
                tl.record(self.root, 100.0, 1.40 * 1.30, ask=lambda _: 'yes', show=said.append, now=lambda: FRIDAY_RUN,
                          bookmaker=bookmaker)
            tl.review(self.root, records, CLOCK)
            bet, = tl.shown(self.root)['bets']
            self.assertAlmostEqual(bet['returned'], 100 * back)
            self.assertIn(f'Stake: 100.00 KES at {bookmaker}', '\n'.join(said))
        saved, = tl.read(self.root)
        del saved['bookmaker']  # saved before 24 Dec 2026
        self.assertEqual(tl.settle(saved, records, CLOCK, [False, False])['legs'], ['REFUNDED', 'WON'])


class NoteTest(unittest.TestCase):
    def test_the_section_is_empty_while_no_pick_was_moved(self):
        self.assertEqual(pm.lines({pm.KEY: {'matches': []}}) + pm.lines({}), [])


if __name__ == '__main__':
    unittest.main()
