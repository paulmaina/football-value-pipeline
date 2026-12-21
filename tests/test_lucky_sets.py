"""Lucky sets (Paul, 17 Dec 2026; lucky-picks-v7): one set per betting round with one seed, changed before its first
kickoff only by a real change, locked until its last match has finished, flagged but never replaced, graded once as it
stood before the lock, and the Lucky multibet. Fixtures only."""
from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

import lucky_multibet as lm
import lucky_picks as lp
import lucky_sets as ls
import master_shortlist as ms

VERSION = ms.VERSION_AH_LIVE
V6, V7, V8, V9 = 'lucky-picks-v6', 'lucky-picks-v7', 'lucky-picks-v8', 'lucky-picks-v9'
RUN1, RUN2 = '2026-12-19T06:00:00+00:00', '2026-12-19T09:30:00+00:00'  # first kickoff 12:00, last 20:00
NEXT = '2026-12-19T22:16:00+00:00'  # one minute after 20:00 + 2 h 15 min


def offer(i, cagey=0.80, kickoff=None, **extra):
    """A cagey-tier offer both views agree on (Tier 1 plus unless the line says otherwise)."""
    return {'new_master_rank': i + 1, 'new_master_decision': 'SHORTLISTED', 'new_master_tier': 'safe',
            'kickoff_utc': kickoff or f'2026-12-19T{12 + i % 9:02d}:00:00+00:00', 'league': 'Premier League',
            'home_team': f'Home {i}', 'away_team': f'Away {i}', 'market': 'Asian Handicap Home +0.25',
            'market_to_bet': 'Home +0.25', 'bookmaker': 'Pinnacle', 'offered_decimal_odds': 1.5,
            'in_cagey_tier': True, 'in_value_shortlist': False, 'cagey_no_loss_probability': cagey,
            'ranking_no_loss_probability': cagey, 'research_no_loss_probability': cagey, 'heads_up_for': None,
            'new_master_version': VERSION, **extra}


def offers(n=12, **changed):
    """n offers on n matches; `changed` by number: m3={'offered_decimal_odds': 1.6}."""
    return [{**offer(i), **changed.get(f'm{i}', {})} for i in range(n)]


def number(row):
    return row['home_team'].replace('Home ', 'm')


def no_loss(value):
    return {f'{view}_no_loss_probability': value for view in ('cagey', 'ranking', 'research')}


def listed(rows, drop=(), **moved):
    """The run's forecasts for the rows' matches, some left out or at another time."""
    return pd.DataFrame([{'league': r['league'], 'home_team': r['home_team'], 'away_team': r['away_team'],
                          'kickoff_utc': moved.get(number(r), r['kickoff_utc'])}
                         for r in rows if r['home_team'] not in drop])


def advance(rows, clock=RUN1, previous=None, decisions=None, predictions=None):
    frame = pd.DataFrame(rows)
    return ls.advance(frame, clock, None, previous, frame if decisions is None else pd.DataFrame(decisions),
                      listed(rows) if predictions is None else predictions)


def names(record):
    return [(r['home_team'], r['market']) for r in record['picks']]


class RuleTest(unittest.TestCase):
    def test_the_look_ahead_is_still_24_hours(self):
        import shortlist_window
        self.assertEqual(shortlist_window.DEFAULT_HOURS, 24)

    def test_every_other_rule_is_v6(self):
        frame, config, seed = pd.DataFrame(offers(14, m3={'heads_up_for': 'xi_value'})), lp.load_config(), 'a' * 64
        with mock.patch.object(lp, 'seed', return_value=seed):
            before = lp.draw(frame, RUN1, config, version=VERSION, rule=V6)
        now = lp.draw(frame, RUN1, config, version=VERSION, rule=V7, run_seed=seed)
        same = [c for c in before.columns if c != 'lucky_version']
        pd.testing.assert_frame_equal(before[same], now[same])

    def test_the_seed_is_the_first_runs(self):
        base = ls.seed('2026-12-19T06:00:00Z', VERSION)
        self.assertEqual(base, ls.seed('2026-12-19T09:00:00+03:00', VERSION))
        self.assertNotEqual(base, ls.seed(RUN2, VERSION))
        self.assertNotEqual(base, ls.seed(RUN1, 'other'))
        self.assertEqual(ls.eat_date('2026-12-19T21:30:00Z'), '2026-12-20')
        first = advance(offers())
        again = advance(offers(), RUN2, first)
        self.assertEqual(first['set'], again['set'])
        self.assertEqual(again['set']['start_utc'], RUN1)
        self.assertEqual({r['lucky_seed'] for r in again['picks']}, {first['set']['seed']})


class OpenTest(unittest.TestCase):
    def test_the_same_inputs_give_the_same_picks_whatever_the_run(self):
        first = record = advance(offers())
        self.assertEqual((first['status'], len(first['picks'])), ('open', 9))  # lucky-picks-v9: nine, three trebles
        for clock in ('2026-12-19T07:00:00Z', '2026-12-19T08:15:00Z', RUN2):
            record = advance(list(reversed(offers())), clock, record)
            self.assertEqual(names(record), names(first))
            self.assertEqual(record['changes'], [])
            # every pick says why it is in the set (Paul, 21 Dec 2026: the column was blank)
            self.assertEqual({r['lucky_change'] for r in record['picks']},
                             {"In since the set's first draw (19 Dec 06:00 UTC)"})

    def rerun(self, rows, decisions=None, predictions=None):
        """A second run; `rows` and the rest take the first pick's number. (record, reasons, texts)."""
        first = advance(offers())
        m = number(first['picks'][0])
        call = lambda f: f(m) if f else None
        after = advance(rows(m), RUN2, first, call(decisions), call(predictions))
        self.assertEqual(after['changed_since_utc'], RUN1)
        self.assertEqual(sorted(r['lucky_change'] for r in after['picks']
                                if not r['lucky_change'].startswith('In since')),
                         sorted(f"{c['text']} (19 Dec 09:30 UTC)" for c in after['changes'] if c['in']))
        return after, [c['reason'] for c in after['changes']], ' '.join(c['text'] for c in after['changes'])

    @staticmethod
    def without(m):
        return [r for r in offers() if number(r) != m]

    def test_a_safer_line_in_the_match(self):
        safer = {'market': 'Asian Handicap Home +0.50', 'market_to_bet': 'Home +0.50', **no_loss(0.82)}
        _, reasons, text = self.rerun(lambda m: offers(**{m: safer}), decisions=lambda m: offers())
        self.assertIn('safer line', reasons)
        self.assertIn('Home +0.50 (no-loss 82.0%)', text)

    def test_a_price_outside_the_window(self):
        _, reasons, text = self.rerun(self.without, lambda m: offers(**{m: {'offered_decimal_odds': 1.18}}),
                                      lambda m: listed(offers()))
        self.assertIn('price outside the window', reasons)
        self.assertIn('(now 1.18)', text)

    def test_a_line_no_longer_offered(self):
        _, reasons, _ = self.rerun(self.without, self.without, lambda m: listed(offers()))
        self.assertIn('line no longer offered', reasons)

    def test_a_match_postponed_before_the_lock_is_replaced(self):
        after, reasons, text = self.rerun(
            self.without, predictions=lambda m: listed(offers(), **{m: '2027-01-20T19:00:00+00:00'}))
        self.assertIn('match moved or postponed', reasons)
        self.assertIn('moved to 20 Jan 19:00 UTC', text)
        self.assertEqual(len(after['picks']), 9)

    def test_a_price_move_that_changes_the_ranking(self):
        first = advance(offers(14))
        out = {number(r) for r in first['picks'][:4]}
        after = advance(offers(14, **{m: no_loss(0.71) for m in out}), RUN2, first)  # none in the best ten any more
        self.assertEqual({c['reason'] for c in after['changes']}, {'price move'})
        self.assertFalse(out & {number(r) for r in after['picks']})

    def test_a_heads_up_weight_change(self):
        first, reasons = advance(offers()), set()
        for m in {number(r) for r in offers()} - {number(r) for r in first['picks']}:
            after = advance(offers(**{m: {'heads_up_for': 'xi_value; referee'}}), RUN2, first)
            reasons |= {c['reason'] for c in after['changes']}
        self.assertEqual(reasons, {'Heads-up weight change'})

    def test_a_new_match_entering_the_window(self):
        new = offer(20, cagey=0.9, kickoff='2026-12-20T07:30:00+00:00')
        after = advance([*offers(4), new], RUN2, advance(offers(4)))
        self.assertEqual([c['reason'] for c in after['changes']], ['new match in the window'])
        self.assertIn('Fills an empty place', after['changes'][0]['text'])

    def test_another_spelling_of_the_teams_changes_nothing(self):
        first = advance(offers())
        after = advance([{**r, 'home_team': r['home_team'] + ' FC'} for r in offers()], RUN2, first)
        self.assertEqual([r['home_team'] for r in after['picks']], [r['home_team'] + ' FC' for r in first['picks']])
        self.assertEqual(after['changes'], [])

    def test_a_run_without_odds_in_between_keeps_the_sets_seed(self):
        first, none = advance(offers()), pd.DataFrame(offers()).iloc[:0]
        empty = ls.advance(none, '2026-12-19T07:00:00Z', None, first, none, listed(offers()[:1]))
        self.assertEqual((empty['status'], empty['picks']), ('empty', []))
        again = advance(offers(), RUN2, empty)
        self.assertEqual((again['set']['seed'], names(again)), (first['set']['seed'], names(first)))
        late = advance([offer(i, kickoff='2026-12-19T21:00:00+00:00') for i in range(8)], '2026-12-19T19:50:00Z', empty)
        self.assertEqual(late['set']['start_utc'], '2026-12-19T19:50:00+00:00')  # past its lock: a new set

    def test_a_run_with_nothing_starts_no_set(self):
        nothing = ls.advance(pd.DataFrame(offers()).iloc[:0], RUN1)
        self.assertEqual((nothing['status'], nothing['set']), ('empty', None))
        self.assertEqual(advance(offers(), RUN2, nothing)['set']['start_utc'], RUN2)


class LockedTest(unittest.TestCase):
    def setUp(self):
        self.first = advance(offers(9))  # nine matches, kickoffs 12:00 to 20:00
        self.kickoffs = sorted(r['kickoff_utc'] for r in self.first['picks'])
        self.locks, self.ends = (ls.clock(self.first['set'][k]) for k in ('locks_utc', 'ends_utc'))
        self.other = [offer(i, cagey=0.95, kickoff='2026-12-20T15:00:00+00:00') for i in range(30, 42)]

    def test_the_times(self):
        self.assertEqual(self.locks, pd.Timestamp(self.kickoffs[0]) - pd.Timedelta(minutes=20))
        self.assertEqual(self.ends, pd.Timestamp(self.kickoffs[-1]) + pd.Timedelta(minutes=135))

    def test_every_run_shows_it_unchanged_until_the_last_match_has_finished(self):
        record, minute = self.first, pd.Timedelta(minutes=1)
        self.assertEqual(advance(self.other, self.locks - minute, record)['status'], 'open')
        drawn = lambda r: {k: v for k, v in r.items() if k not in ls.COLUMNS}
        for clock in (self.locks, ls.clock(self.kickoffs[0]), ls.clock(self.kickoffs[-1]), self.ends - minute):
            record = advance(self.other, clock, record, predictions=listed(offers(9)))
            self.assertEqual((record['status'], record['drawn_utc']), ('locked', self.first['drawn_utc']))
            self.assertEqual([drawn(r) for r in record['picks']], [drawn(r) for r in self.first['picks']])

    def test_the_next_run_draws_a_new_set_with_a_new_seed(self):
        locked = advance(self.other, self.locks, self.first, predictions=listed(offers(9)))
        new = advance(self.other, self.ends, locked)
        self.assertEqual((new['status'], new['set']['start_utc']), ('open', self.ends.isoformat()))
        self.assertNotEqual(new['set']['seed'], self.first['set']['seed'])
        self.assertFalse(set(names(new)) & set(names(self.first)))
        self.assertIsNone(new['changed_since_utc'])
        self.assertEqual(ls.check(new, pd.DataFrame(self.other)), [])

    def test_a_recorded_result_ends_it_earlier(self):
        rows, config, minute = self.first['picks'], lp.load_config(), pd.Timedelta(minutes=1)
        stamp = ls.clock(self.kickoffs[-1]) + pd.Timedelta(minutes=112)
        result = [{'first_verified_at_utc': stamp.isoformat()}]
        state = lambda row, known: (known[0], 'VERIFIED_FINISHED') if known else (None, 'PENDING')
        with mock.patch('performance_tracking.fixture_match', side_effect=state):
            self.assertEqual(ls.finished_at(rows, stamp + minute, config, {}, result), stamp)
            self.assertIsNone(ls.finished_at(rows, stamp + minute, config))
            self.assertIsNone(ls.finished_at(rows, stamp - minute, config, {}, result))
            # A run after the 135 minutes records the earlier result; without one, the 135 minutes.
            self.assertEqual(ls.finished_at(rows, self.ends + minute, config, {}, result), stamp)
            self.assertEqual(ls.finished_at(rows, self.ends + minute, config), self.ends)
            late = [{'first_verified_at_utc': (self.ends + minute).isoformat()}]
            self.assertEqual(ls.finished_at(rows, self.ends + 2 * minute, config, {}, late), self.ends)

    def test_a_postponed_pick_is_flagged_not_replaced(self):
        pick = next(r for r in self.first['picks'] if r['kickoff_utc'] != self.kickoffs[0])
        clock = self.locks + pd.Timedelta(minutes=5)
        for predictions, text in (
                (listed(offers(9), drop=(pick['home_team'],)), 'NO LONGER IN THE FIXTURE LIST'),
                (listed(offers(9), **{number(pick): '2027-01-12T19:00:00+00:00'}), 'POSTPONED: now listed for 12 Jan')):
            locked = advance(self.other, clock, self.first, predictions=predictions)
            self.assertEqual(names(locked), names(self.first))
            flags = {r['home_team']: r['lucky_flag'] for r in locked['picks'] if r['lucky_flag']}
            self.assertEqual(list(flags), [pick['home_team']])
            self.assertIn(text, flags[pick['home_team']])
            kept = advance(self.other, clock + pd.Timedelta(minutes=5), locked, predictions=pd.DataFrame())
            self.assertEqual(kept['flags'], locked['flags'])  # a run that says nothing keeps the flag
        back = advance(self.other, clock + pd.Timedelta(minutes=9), locked, predictions=listed(offers(9)))
        self.assertEqual(back['flags'], {})

    def test_a_short_delay_moves_the_end_of_the_set(self):
        last = max(self.first['picks'], key=lambda r: r['kickoff_utc'])
        hour = pd.Timedelta(hours=1)
        later = listed(offers(9), **{number(last): (ls.clock(last['kickoff_utc']) + hour).isoformat()})
        locked = advance(self.other, self.locks, self.first, predictions=later)
        self.assertEqual(ls.clock(locked['set']['ends_utc']), self.ends + hour)
        self.assertEqual(advance(self.other, self.ends, locked, predictions=pd.DataFrame())['status'], 'locked')

    def test_another_spelling_is_not_a_postponement(self):
        rows = [{**r, 'home_team': f"Real {r['home_team']}", 'away_team': f"{r['away_team']} FC"} for r in offers(9)]
        self.assertEqual(advance(self.other, self.locks, self.first, predictions=listed(rows))['flags'], {})

    def test_a_run_without_any_offer_flags_nothing(self):
        record = ls.advance(None, self.locks, None, self.first, pd.DataFrame(), listed(offers(1)))
        self.assertEqual((record['status'], record['flags']), ('locked', {}))


class RunTest(unittest.TestCase):
    """What a run writes, and the reports check on it."""

    def write(self, folder, rows, clock, previous=None):
        run, frame = {'generated_at_utc': clock}, pd.DataFrame(rows)
        with mock.patch.object(ls, 'live_context', return_value={'previous': previous, 'results': []}):
            ms.lucky(frame, folder, run, frame, listed(rows))
        frame.to_csv(Path(folder) / ms.FILE, index=False)
        return json.loads(json.dumps(run))

    def check(self, folder, run):
        import workflow_checks
        workflow_checks.lucky_check(folder, pd.read_csv(Path(folder) / ms.FILE, low_memory=False), run)

    def test_the_reports_check_accepts_the_set_and_refuses_another(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = self.write(tmp, offers(), RUN1)
            self.check(tmp, first)
            second = self.write(tmp, offers(m2=no_loss(0.9)), RUN2, first['lucky_picks'])
            self.check(tmp, second)
            for key, value, text in (('seed', 'f' * 64, 'seed'), ('start_utc', RUN2, 'before it finished')):
                wrong = copy.deepcopy(second)
                wrong['lucky_picks']['set'][key] = value
                with self.assertRaisesRegex(ValueError, text):
                    self.check(tmp, wrong)
            locks = second['lucky_picks']['set']['locks_utc']
            locked = self.write(tmp, offers(), locks, second['lucky_picks'])
            self.assertEqual(locked['lucky_picks']['status'], 'locked')
            self.check(tmp, locked)
            locked['lucky_picks']['status'] = 'open'
            with self.assertRaisesRegex(ValueError, 'wrong time'):
                self.check(tmp, locked)

    def test_the_previous_run_comes_from_the_staged_generation(self):
        import prediction_runs as runs
        self.assertEqual(ls.live_context(), {})
        with tempfile.TemporaryDirectory() as tmp:
            raw, before = Path(tmp) / 'raw', Path(tmp) / 'before'
            before.mkdir()
            raw.mkdir()
            (before / 'conservative_bet_summary.json').write_text(json.dumps({'lucky_picks': {'version': V7}}),
                                                                  encoding='utf-8')
            token = runs._PREVIOUS.set((before, Path(tmp)))
            try:
                self.assertEqual(ls.live_context(), {'previous': {'version': V7}, 'results': []})
            finally:
                runs._PREVIOUS.reset(token)
            with runs.stage_run(raw):
                self.assertIsNotNone(runs.previous_run())
            self.assertIsNone(runs.previous_run())

    def test_rolling_back_draws_v6_every_run(self):
        previous, config = advance(offers()), {**lp.load_config(), 'live': V6}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(lp, 'load_config', return_value=config):
            run = self.write(tmp, offers(), RUN2, previous)
            self.assertEqual(run['lucky_picks'], {'version': V6})
            lucky = pd.read_csv(Path(tmp) / lp.FILE)
            self.check(tmp, run)
        self.assertEqual(set(lucky.lucky_seed), {lp.seed(RUN2, VERSION)})
        self.assertNotIn('lucky_set_status', lucky)

    def tab(self, record, keep_default_na=True):
        import excel_book as xb
        import predictions_workbook as pw
        from test_league_predictions_workbook import table
        with tempfile.TemporaryDirectory() as tmp:
            path, book = Path(tmp) / 'book.xlsx', xb.Book()
            ls.frame(record, None).to_csv(Path(tmp) / lp.FILE, index=False)
            lucky = pd.read_csv(Path(tmp) / lp.FILE, keep_default_na=keep_default_na)
            pw.lucky_tab(book, mock.Mock(lucky=lucky), 'r')
            book.save(path)
            read = xb.read_workbook(path)
        return (*table(read, 'Lucky_Picks'), ' '.join(str(v) for v in read['cells']['Lucky_Picks'].values()))

    def test_the_workbook_tab_says_what_changed_and_when_it_locks(self):
        first = advance(offers())
        for keep in (True, False):  # a blank cell read as NaN or as ''
            headers, _, text = self.tab(first, keep)
            self.assertIn('Lucky_Picks (OPEN):', text)
            self.assertIn('Why in this set', headers)
        rest = [r for r in offers() if r['home_team'] != first['picks'][0]['home_team']]
        second = advance(rest, RUN2, first, predictions=listed(offers()))
        headers, rows, _ = self.tab(second)
        changed = {r['Home']: r['Why in this set'] for r in rows}  # v9 lists the picks bet by bet
        self.assertEqual(changed, {r['home_team']: r['lucky_change'] for r in second['picks']})
        self.assertTrue(any(c.startswith('In since') for c in changed.values()))
        changed = list(changed.values())
        self.assertTrue(any(c.startswith('Replaces') for c in changed))
        gone = second['picks'][1]['home_team']
        locked = advance(offers(), second['set']['locks_utc'], second, predictions=listed(offers(), drop=(gone,)))
        headers, rows, text = self.tab(locked)
        self.assertIn('Lucky_Picks (LOCKED):', text)
        self.assertIn('Not replaced', next(r['Flag'] for r in rows if r['Home'] == gone))
        # the lock keeps each pick's reason from before it
        self.assertEqual({r['Home']: r['Why in this set'] for r in rows},
                         {r['home_team']: r['lucky_change'] for r in second['picks']})


class GradingTest(unittest.TestCase):
    def test_each_sets_last_picks_before_the_lock(self):
        import price_edge_tracking as pet
        first = advance(offers())
        gone = first['picks'][0]['home_team']
        second = advance([r for r in offers() if r['home_team'] != gone], RUN2, first)
        voided = second['picks'][1]['home_team']
        locked = advance(offers(), second['set']['locks_utc'], second, predictions=listed(offers(), drop=(voided,)))
        archive = []
        with tempfile.TemporaryDirectory() as tmp:
            for sha, record in (('a', first), ('b', second), ('c', locked), ('d', {'version': V6})):
                folder = Path(tmp) / 'performance' / 'snapshots' / (sha * 16)
                folder.mkdir(parents=True)
                pd.DataFrame(offers()).to_csv(folder / ms.FILE, index=False)
                (folder / 'selection_summary.json').write_text(json.dumps({'lucky_picks': record}), encoding='utf-8')
                made = record.get('generated_at_utc', '2026-12-19T05:00:00+00:00')
                archive.append(({'git_commit_sha': sha * 40, 'captured_at_utc': made, 'generated_at_utc': made,
                                 'sha256': {ms.FILE: 'x'}}, [], []))
            rows = pet.frozen_lucky_picks(Path(tmp), archive[:3])
            mixed = pet.frozen_lucky_picks(Path(tmp), archive)
        self.assertEqual(sorted(r['home_team'] for r in rows), sorted(r['home_team'] for r in second['picks']))
        self.assertNotIn(gone, [r['home_team'] for r in rows])  # dropped before the lock: not a Lucky pick
        self.assertEqual({r['snapshot_generated_utc'] for r in rows}, {RUN2})
        self.assertEqual([r['home_team'] for r in rows if r['lucky_void']], [voided])
        frozen = {r['home_team'] for r in rows}
        live = lp.load_config()['live']
        self.assertEqual({r['lucky_version'] for r in mixed if r['home_team'] in frozen}, {live})  # the live set rule


class PostponedGradingTest(unittest.TestCase):
    """A postponement counts in the grading however few runs followed the lock."""

    def setUp(self):
        self.first = advance(offers(9))
        self.gone = sorted(self.first['picks'], key=lambda r: r['kickoff_utc'])[2]
        self.later = [offer(i, kickoff='2026-12-20T15:00:00+00:00') for i in range(30, 42)]
        self.after = ls.clock(self.first['set']['ends_utc']) + pd.Timedelta(hours=1)
        self.moved = listed(offers(9), **{number(self.gone): '2026-12-21T19:00:00+00:00'})

    def void(self, records, listings=()):
        found = ls.frozen([({}, r) for r in records], listings)
        rows = next(rows for _, rows in found if rows[0]['lucky_set_start_utc'] == RUN1)
        return [r['home_team'] for r in rows if r['lucky_void']]

    def test_the_first_run_after_the_set_carries_its_flags(self):
        new = advance(self.later, self.after, self.first, predictions=self.moved)
        self.assertEqual((new['status'], new['flags']), ('open', {}))
        self.assertNotEqual(new['set']['start_utc'], RUN1)
        self.assertEqual(len(new['previous']['flags']), 1)
        self.assertEqual(self.void([self.first, new]), [self.gone['home_team']])
        nothing = ls.advance(None, self.after, None, self.first, pd.DataFrame(offers(1)), self.moved)
        self.assertIsNone(nothing['set'])  # no new set: the flags are still read
        self.assertEqual(self.void([self.first, nothing]), [self.gone['home_team']])

    def test_a_flag_seen_while_locked_outlives_the_set(self):
        locked = advance(self.later, self.first['set']['locks_utc'], self.first, predictions=self.moved)
        new = advance(self.later, self.after, locked)  # this run no longer lists the match
        self.assertEqual(new['previous']['flags'], locked['flags'])
        self.assertEqual(self.void([self.first, new]), [self.gone['home_team']])

    def test_a_match_listed_again_weeks_later_is_recovered_from_the_archive(self):
        new = advance(self.later, self.after, self.first)
        self.assertEqual(self.void([self.first, new]), [])
        again = [{**self.gone, 'home_team': self.gone['home_team'] + ' FC', 'kickoff_utc': '2027-01-20T19:00:00+00:00'}]
        self.assertEqual(self.void([self.first, new], [('2027-01-19T06:00:00Z', again)]), [self.gone['home_team']])
        self.assertEqual(self.void([self.first, new], [('2026-12-18T06:00:00Z', again)]), [])  # before the draw
        self.assertEqual(self.void([self.first, new], [(RUN2, offers(9))]), [])  # at its own time

    def test_the_leg_is_refunded_after_24_hours_through_the_weekly_grading(self):
        import price_edge_tracking as pet
        new = advance(self.later, self.after, self.first, predictions=self.moved)
        archive = []
        with tempfile.TemporaryDirectory() as tmp:
            for sha, record in (('a', self.first), ('b', new)):
                folder = Path(tmp) / 'performance' / 'snapshots' / (sha * 16)
                folder.mkdir(parents=True)
                pd.DataFrame(offers()).to_csv(folder / ms.FILE, index=False)
                (folder / 'selection_summary.json').write_text(json.dumps({'lucky_picks': record}), encoding='utf-8')
                made = record['generated_at_utc']
                archive.append(({'git_commit_sha': sha * 40, 'captured_at_utc': made, 'generated_at_utc': made,
                                 'sha256': {ms.FILE: 'x'}}, [], []))
            rows = pet.frozen_lucky_picks(Path(tmp), archive)
        rows = [{**r, **({} if r['home_team'] == self.gone['home_team'] else
                         {'result_status': 'WON', 'unit_profit': 0.5})} for r in rows if r['lucky_set_start_utc'] == RUN1]
        kickoff = ls.clock(self.gone['kickoff_utc']).to_pydatetime()
        early, due = (lm.sets(rows, kickoff + timedelta(hours=h))[0] for h in (23, 24))
        self.assertEqual((early['state'], due['state'], due['refunded']), (lm.WAITING, lm.SETTLED, 1))
        self.assertAlmostEqual(due['multibet_return'], 1.5 ** 8 - 1)  # nine legs under lucky-picks-v9, one refunded
        played = [{**r, 'result_status': 'LOST', 'unit_profit': -1.0} if r['lucky_void'] else r for r in rows]
        self.assertFalse(lm.sets(played, CLOCK)[0]['no_loss'])  # a verified result always wins


def leg(i, status, profit, odds=2.0, start=RUN1, **extra):
    return {'lucky_set_start_utc': start, 'lucky_set_picks': 3, 'kickoff_utc': f'2026-12-19T{12 + i}:00:00+00:00',
            'offered_decimal_odds': odds, 'result_status': status, 'unit_profit': profit,
            'snapshot_generated_utc': start, **extra}


CLOCK = datetime(2026, 12, 22, tzinfo=timezone.utc)


class MultibetTest(unittest.TestCase):
    def one(self, *legs):
        info = lm.review(legs, CLOCK)
        return info['sets'][0], info['totals']

    def test_won_half_won_and_refunded_legs(self):
        found, totals = self.one(leg(0, 'WON', 0.5, 1.5), leg(1, 'HALF_WON', 0.4, 1.8), leg(2, 'REFUNDED', 0.0, 1.9))
        self.assertTrue(found['no_loss'])
        self.assertAlmostEqual(found['combined_odds'], 1.5 * 1.8)  # the refunded leg at 1.00
        self.assertAlmostEqual(found['multibet_return'], 1.5 * 1.4 - 1)
        self.assertAlmostEqual(found['singles_return'], 0.9)
        self.assertEqual((totals['settled'], totals['no_loss_sets'], totals['singles_picks']), (1, 1, 3))

    def test_a_half_lost_leg_halves_it_and_a_lost_one_loses_it(self):
        half, _ = self.one(leg(0, 'WON', 1.0), leg(1, 'WON', 1.0), leg(2, 'HALF_LOST', -0.5))
        self.assertFalse(half['no_loss'])
        self.assertAlmostEqual(half['multibet_return'], 2 * 2 * 0.5 - 1)
        lost, _ = self.one(leg(0, 'WON', 1.0), leg(1, 'WON', 1.0), leg(2, 'LOST', -1.0))
        self.assertEqual((lost['no_loss'], lost['multibet_return'], lost['singles_return']), (False, -1.0, 1.0))

    def test_every_leg_refunded_returns_the_stake(self):
        found, _ = self.one(*[leg(i, 'REFUNDED', 0.0) for i in range(3)])
        self.assertEqual((found['combined_odds'], found['multibet_return'], found['no_loss']), (1.0, 0.0, True))

    def test_a_postponed_leg_is_refunded_and_an_ungraded_one_waits(self):
        won = [leg(0, 'WON', 1.0), leg(1, 'WON', 1.0)]
        void, _ = self.one(*won, leg(2, None, None, lucky_void=True))
        self.assertEqual((void['state'], void['refunded'], void['multibet_return']), (lm.SETTLED, 1, 3.0))
        waiting, totals = self.one(*won, leg(2, None, None, lucky_void=False))
        self.assertEqual((waiting['state'], waiting['multibet_return'], totals['settled']), (lm.WAITING, None, 0))
        self.assertEqual(self.one(*won)[0]['state'], lm.TOO_LATE)

    def test_running_totals_and_the_report(self):
        rows = [*[leg(i, 'WON', 1.0) for i in range(3)],
                *[leg(i, s, p, start=NEXT) for i, (s, p) in enumerate([('WON', 1.0), ('LOST', -1.0), ('WON', 1.0)])],
                leg(0, 'WON', 1.0, start=None)]  # drawn before v7: in no set
        info = lm.review(rows, CLOCK)
        self.assertEqual([(e['multibet_running'], e['singles_running']) for e in info['sets']], [(7.0, 3.0), (6.0, 4.0)])
        text = '\n'.join(lm.lines({lm.KEY: info}))
        self.assertIn('1 of 2 settled sets without a losing leg; +6.00 units', text)
        self.assertIn('The same 6 picks as singles: +4.00 units', text)
        self.assertEqual(lm.lines({}), [])

    def test_the_performance_workbook_counts_the_sets_since_its_start(self):
        import performance_report_data as data
        rows = [*[leg(i, 'LOST', -1.0) for i in range(3)], *[leg(i, 'WON', 1.0, start=NEXT) for i in range(3)]]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'performance' / data.TRACKING / 'summary.json'
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({lm.KEY: lm.review(rows, CLOCK)}), encoding='utf-8')
            found = data.multibet(Path(tmp), datetime(2026, 12, 19, 12, tzinfo=timezone.utc))
            self.assertIn('no set yet', data.multibet(Path(tmp), None)['line'])
        self.assertEqual([e['multibet_running'] for e in found['sets']], [7.0])
        self.assertIn('1 of 1 settled set without a losing leg', found['line'])


if __name__ == '__main__':
    unittest.main()


class RuleChangeTest(unittest.TestCase):
    """20 Dec 2026 fix: a new Lucky rule, or a run in between under a rule without sets, never starts a second set in
    the same betting round (each rule change from lucky-picks-v8 to v12 had done so, and those sets never settled)."""

    def setUp(self):
        self.live = lp.load_config()
        self.older = {**self.live, 'live': V9}
        self.first = ls.advance(pd.DataFrame(offers()), RUN1, self.older, None, pd.DataFrame(offers()),
                                listed(offers()))

    def test_an_open_set_is_drawn_again_under_the_new_rule_with_its_own_seed(self):
        self.assertEqual(self.first['version'], V9)
        now = advance(offers(), RUN2, self.first)
        self.assertEqual(now['version'], self.live['live'])
        self.assertEqual((now['status'], now['set']['start_utc'], now['set']['seed']),
                         ('open', RUN1, self.first['set']['seed']))
        self.assertEqual(now['previous']['start_utc'], RUN1)
        self.assertEqual(ls.check(now, pd.DataFrame(offers()), self.live), [])

    def test_a_locked_set_keeps_its_picks_and_its_rule_until_it_ends(self):
        locks, ends = (self.first['set'][k] for k in ('locks_utc', 'ends_utc'))
        locked = advance(offers(), locks, self.first)
        self.assertEqual((locked['status'], locked['version'], locked['set']['start_utc']), ('locked', V9, RUN1))
        self.assertEqual(names(locked), names(self.first))
        self.assertEqual(ls.check(locked, pd.DataFrame(offers()), self.live), [])
        later = [offer(i, kickoff='2026-12-20T15:00:00+00:00') for i in range(30, 42)]
        new = advance(later, ends, locked)
        self.assertEqual((new['version'], new['set']['start_utc']), (self.live['live'], ls.clock(ends).isoformat()))

    def test_a_run_under_a_rule_without_sets_carries_the_set_on(self):
        between = {'version': V6, **ls.carry(self.first)}
        self.assertEqual(ls.carry(between), {ls.CARRIED: self.first})  # carried on again, never nested
        self.assertEqual(ls.carry({'version': V6}), {})
        now = advance(offers(), RUN2, between)
        self.assertEqual((now['set']['start_utc'], now['set']['seed']), (RUN1, self.first['set']['seed']))

    def test_the_run_writes_what_it_carries(self):
        with tempfile.TemporaryDirectory() as tmp:
            frame, run = pd.DataFrame(offers()), {'generated_at_utc': RUN2}
            with mock.patch.object(ls, 'live_context', return_value={'previous': self.first, 'results': []}), \
                    mock.patch.object(lp, 'live_rule', return_value=V6):
                ms.lucky(frame, tmp, run, frame, listed(offers()))
        self.assertEqual(run['lucky_picks'], {'version': V6, ls.CARRIED: self.first})


class SetGradingTest(unittest.TestCase):
    """Each set settles on its own legs; a set replaced before its lock is marked and never settled."""

    def archive(self, tmp, records):
        out = []
        for sha, record in zip('abcdefgh', records):
            folder = Path(tmp) / 'performance' / 'snapshots' / (sha * 16)
            folder.mkdir(parents=True)
            pd.DataFrame(offers()).to_csv(folder / ms.FILE, index=False)
            (folder / 'selection_summary.json').write_text(json.dumps({'lucky_picks': record}), encoding='utf-8')
            made = record['generated_at_utc']
            out.append(({'git_commit_sha': sha * 40, 'captured_at_utc': made, 'generated_at_utc': made,
                         'sha256': {ms.FILE: 'x'}}, [], []))
        return out

    def graded(self, rows):
        return [{**r, 'result_status': 'WON', 'unit_profit': float(r['offered_decimal_odds']) - 1} for r in rows]

    def test_a_set_replaced_before_its_lock_is_marked_and_left_out_of_the_picks(self):
        import price_edge_tracking as pet
        first = advance(offers())
        second = advance(offers(m2=no_loss(0.9)), RUN2)  # a new set before the first one's lock (the old bug)
        with tempfile.TemporaryDirectory() as tmp:
            picks, set_rows = pet.frozen_lucky(Path(tmp), self.archive(tmp, [first, second]))
        replaced = {r['lucky_set_start_utc']: r[ls.REPLACED] for r in set_rows}
        self.assertEqual(replaced, {RUN1: True, RUN2: False})
        self.assertEqual({r['lucky_set_start_utc'] for r in picks}, {RUN2})
        found = {e['set_start_utc']: e['state'] for e in lm.review(self.graded(set_rows), CLOCK)['sets']}
        self.assertEqual(found, {RUN1: lm.REPLACED, RUN2: lm.SETTLED})

    def test_two_sets_that_took_the_same_match_each_settle_it(self):
        import price_edge_tracking as pet
        first = advance(offers(9))  # kickoffs 12:00 to 20:00
        locked = advance(offers(9), first['set']['locks_utc'], first, predictions=listed(offers(9)))
        later = [r for r in offers(9) if r['kickoff_utc'] >= '2026-12-19T15'] + [
            offer(i, kickoff='2026-12-19T21:00:00+00:00') for i in range(30, 33)]
        second = advance(later, '2026-12-19T13:00:00+00:00')  # started while the first was running (the old bug)
        shared = set(names(first)) & set(names(second))
        self.assertTrue(shared)
        with tempfile.TemporaryDirectory() as tmp:
            picks, set_rows = pet.frozen_lucky(Path(tmp), self.archive(tmp, [first, locked, second]))
        count = lambda rows, start: sum(r['lucky_set_start_utc'] == start for r in rows)
        self.assertEqual((count(set_rows, RUN1), count(set_rows, second['set']['start_utc'])),
                         (len(first['picks']), len(second['picks'])))
        self.assertEqual(len(picks), len({(r['home_team'], r['kickoff_utc']) for r in picks}))  # each pick once
        self.assertLess(count(picks, RUN1), len(first['picks']))  # the picks still keep the newest generation's
        info = lm.review(self.graded(set_rows), CLOCK)
        self.assertEqual([e['state'] for e in info['sets']], [lm.SETTLED, lm.SETTLED])

    def test_the_headline_says_what_waits_and_what_never_settles(self):
        rows = [*[leg(i, 'WON', 1.0) for i in range(3)], *[leg(i, None, None, start=NEXT) for i in range(3)],
                *[leg(i, 'WON', 1.0, start='2026-12-20T08:00:00+00:00', lucky_set_replaced=True) for i in range(3)]]
        info = lm.review(rows, CLOCK)
        self.assertEqual((info['totals']['waiting'], info['totals']['never_settled']), (1, 1))
        text = '\n'.join(lm.lines({lm.KEY: info}))
        self.assertIn('1 more not settled. 1 set will never settle (replaced by a newer set before the lock', text)
        self.assertIn(lm.REPLACED, text)
        old = {**info, 'totals': {k: v for k, v in info['totals'].items() if k not in ('waiting', 'never_settled')}}
        self.assertIn('2 more not settled.', lm.headline(old))  # totals written before the fix
