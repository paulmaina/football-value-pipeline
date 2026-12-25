"""The schedule (schedule.py, schedule.json; Paul, 25 Dec 2026; report only): one list of what he has to do and what to look
out for, from the fixed dates and the trigger table, on the workbook's second tab and under "Due next". Every date here is
invented, except in TheFile, which checks the repository's own schedule.json without holding it to any date in it."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import excel_book as xb
import front_page as fp
import performance_report_layout as layout
import schedule
import trigger_table as tt
from scripts import january_ladder_check as jlc
from test_performance_report_layout import ReportCase, openpyxl, row_of, sheet_xml, table

REPO = Path(__file__).resolve().parents[1]
DO, LOOK = schedule.KINDS
NOW, OVERDUE, TODAY, WEEK, COMING = schedule.STATUSES
LADDER = 'Handicap ladder, January check'
FIRED = {'at': 100, 'picks': 100, 'lost': 33, 'predicted_lost': 18.2, 'fires_at': 29, 'value': 3.61, 'line': 2.4,
         'judged_at_utc': '2026-11-26T07:30:00+00:00', 'count_from_utc': '2026-11-01T00:00:00+00:00', 'step_two': {}}
MISSED = {'missed_matches': {'missed': [{}], 'message': '1 of 9 matches had no forecast.'}}
STOP = 'Stop betting or halve your stakes, then follow the steps at the top of the weekly report.'
ALIASES = 'Add the missing team name or check the forecast runs (odds_provider_team_aliases.json).'


def entry(day: str, kind: str = LOOK, what: str = 'Something', do: str = 'Read it.', **more) -> dict:
    return {'date': day, 'kind': kind, 'what': what, 'do': do, **more}


def alarm(counted: int, need: int, recent: int = 140) -> dict:
    return {'name': 'Master', 'on': None, 'graded_picks': counted, 'counted': counted, 'next_check': need,
            'next_check_picks': need, 'lost': 7, 'predicted_lost': 6.5, 'fires_at': 29, 'value': .2, 'line': 2.4,
            'last_check': None, 'count_from_utc': '2026-12-22T00:00:00+00:00', 'recent_picks': recent, 'why': 'the alarms began',
            'without_a_rating': 0, 'nothing_to_clear': False}


class ScheduleCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'football_output_v2'
        (self.root / 'performance' / 'price_edge_v27').mkdir(parents=True)
        self.file = Path(folder.name) / 'schedule.json'
        patcher = mock.patch.object(schedule, 'FILE', self.file)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.results = Path(folder.name) / jlc.FOLDER / 'results.json'

    def rows(self, now: str, *entries: dict, ladder: bool = False, health: dict = {}, **edge) -> list:
        """The list as of a review at `now` (UTC); the ladder check's row only with `ladder`, as it is always dated."""
        (self.root / 'performance' / 'pipeline_health.json').write_text(json.dumps({'reviewed_at_utc': now, **health}),
                                                                        encoding='utf-8')
        self.file.write_text(json.dumps({'entries': entries}), encoding='utf-8')
        (self.root / 'performance' / 'price_edge_v27' / 'summary.json').write_text(json.dumps(
            {'reviewed_at_utc': now, 'live_master_list': 'previous', **edge}), encoding='utf-8')
        return [r for r in schedule.figures(self.root)['rows'] if ladder or not r['What'].startswith(LADDER)]

    def shown(self, now: str, *entries: dict, **edge) -> list:
        return [(r['What'], r['Status']) for r in self.rows(now, *entries, **edge)]


class FixedDates(ScheduleCase):
    def test_soonest_first_with_the_day_and_time_in_words(self):
        rows = self.rows('2026-12-25T07:30:00+00:00', entry('2027-05-26', what='c', also=['2027-05-29', '2027-06-05']),
                         entry('2026-12-26', what='a', time='07:00'), entry('2027-03-21', what='b', to='2027-04-02'),
                         entry('2026-12-28', what='a2', to='2027-01-01'), entry('2027-09-01', DO, 'd'))
        self.assertEqual([(r['What'], r['When (Nairobi time)'], r['Status']) for r in rows], [
            ('a', '26 Dec 2026, 07:00', WEEK), ('a2', '28 Dec 2026 to 1 Jan 2027', WEEK), ('b', '21 Mar to 2 Apr 2027', COMING),
            ('c', '26 May, 29 May and 5 Jun 2027', COMING), ('d', '1 Sep 2027', COMING)])
        self.assertEqual((rows[0]['Kind'], rows[0]['What you do']), (LOOK, 'Read it.'))

    def test_the_day_is_nairobis(self):
        """20:59 UTC is still the day before in Nairobi; 21:00 is midnight there."""
        due = entry('2027-02-06', DO)
        for now, status in (('2027-01-29T20:59:00+00:00', COMING), ('2027-01-29T21:00:00+00:00', WEEK),
                            ('2027-02-05T20:59:00+00:00', WEEK), ('2027-02-05T21:00:00+00:00', TODAY),
                            ('2027-02-06T20:59:00+00:00', TODAY), ('2027-02-06T21:00:00+00:00', OVERDUE)):
            self.assertEqual(self.shown(now, due), [('Something', status)], now)

    def test_a_thing_to_do_stays_until_it_is_marked_done(self):
        due = entry('2027-02-06', DO)
        self.assertEqual(self.shown('2027-08-01T07:30:00+00:00', due), [('Something', OVERDUE)])
        self.assertEqual(self.shown('2027-02-01T07:30:00+00:00', {**due, 'done': '2027-01-31'}), [])

    def test_a_look_out_for_row_leaves_a_week_after_its_last_date_and_is_never_overdue(self):
        for more, last in (({}, '2027-03-21'), ({'to': '2027-04-02'}, '2027-04-02'), ({'also': ['2027-03-25']}, '2027-03-25')):
            end = datetime.fromisoformat(last + 'T07:30:00+00:00')
            seen = lambda days: self.shown((end + timedelta(days=days)).isoformat(), entry('2027-03-21', **more))
            self.assertEqual([seen(0), seen(1), seen(6), seen(7)],
                             [[('Something', TODAY)], [('Something', WEEK)], [('Something', WEEK)], []], more)

    def test_a_period_is_on_every_day_and_separate_days_are_not(self):
        between = '2027-05-27T07:30:00+00:00'
        self.assertEqual(self.shown(between, entry('2027-05-26', to='2027-06-05')), [('Something', TODAY)])
        self.assertEqual(self.shown(between, entry('2027-05-26', also=['2027-05-29', '2027-06-05'])), [('Something', WEEK)])
        self.assertEqual(self.shown('2027-05-27T07:30:00+00:00', entry('2027-05-26', also=['2027-06-05'])), [('Something', COMING)])

    def test_a_mistake_is_named_and_the_other_dates_stay(self):
        good = entry('2027-02-06', DO)
        for wrong, message in (
                ({**good, 'date': '6 Feb'}, "'6 Feb' is not a day like 2027-02-06"), ({**good, 'date': '2027-02-30'}, 'day'),
                ({**good, 'kind': 'Todo'}, 'kind must be Do or Look out for'), ({**good, 'what': ' '}, 'what is empty'),
                ({**good, 'when': 'soon'}, 'needs date, do, kind, what'), ({'date': '2027-02-06'}, 'needs date, do, kind, what'),
                ({**good, 'to': '2027-02-01'}, 'its days are not in order'), ({**good, 'time': '7am'}, "'7am' is not a time like 07:00"),
                ({**good, 'to': '2027-02-08', 'time': '07:00'}, 'more than one of'), ({**good, 'done': True}, 'True is not a day'),
                ({**good, 'also': '2027-02-08'}, 'also must be a list of days'), ('text', 'needs date, do, kind, what')):
            self.rows('2027-01-20T07:30:00+00:00', good, wrong)
            found = schedule.figures(self.root)
            self.assertIn("schedule.json can't be read, so its dates are missing: entry 2: ", found['problem'])
            self.assertIn(message, found['problem'])
            self.assertEqual([r['What'].split(' (')[0] for r in found['rows']], [LADDER])  # the trigger table's own dates
        for text in ('', '[]', '{"entries": 3}'):
            self.file.write_text(text, encoding='utf-8')
            self.assertTrue(schedule.figures(self.root)['problem'], text)
        self.file.unlink()
        self.assertTrue(schedule.figures(self.root)['problem'])

    def test_a_stake_a_balance_or_a_score_is_refused(self):
        """The file and the workbook are public, and most matches are in locked test periods."""
        for text in ('Stake 500 on the treble', 'Check the Pinnacle balance', 'Withdraw KES 20000', 'Move $50', 'Rovers won 2-1',
                     'See football_output_v2/.football_bets/'):
            for key in ('what', 'do'):
                self.rows('2027-01-20T07:30:00+00:00', {**entry('2027-02-06', DO), key: text})
                self.assertIn('this file is public', schedule.figures(self.root)['problem'], text)


class TriggerDates(ScheduleCase):
    NOW = '2026-12-25T07:30:00+00:00'

    def test_an_alarms_next_check_is_read_again_at_each_review(self):
        row, = self.rows(self.NOW, lost_pick_alarms={'alarms': {'master': alarm(30, 100)}})  # 70 picks at 5 a day: 14 days
        self.assertEqual([row[c] for c in schedule.COLUMNS], [
            'about 8 Jan 2027', LOOK, 'Lost picks, master: next check (30 of 100 graded picks)',
            'Nothing: the reports judge it. If it fires: stop betting or halve your stakes, then follow the steps at the top of '
            'the weekly report.', COMING])
        row, = self.rows(self.NOW, lost_pick_alarms={'alarms': {'master': alarm(80, 100)}})
        self.assertEqual((row['When (Nairobi time)'], row['Status']), ('about 29 Dec 2026', WEEK))

    def on_the_front_page(self) -> dict:
        """{name: what to do} of the front page's "Anything firing", from the page's own text."""
        block = '\n'.join(fp.lines(self.root)).split(f'## {fp.FIRING}\n', 1)[1].split('\n## ', 1)[0]
        return {line[4:].split(': ')[0]: line.split('**What to do:** ')[1] for line in block.split('\n') if line.startswith('- **')}

    def test_a_lost_pick_alarm_that_fires_is_the_first_thing_to_do_until_it_stops(self):
        """Paul, 25 Dec 2026: its dated row left when it fired, and the line still said "Nothing to do this week"."""
        alarms = lambda on: {'lost_pick_alarms': {'alarms': {'master': {**alarm(30, 200), 'on': on}}}}
        late = entry('2026-12-20', DO, 'Late')
        rows = self.rows(self.NOW, late, **alarms(FIRED))
        self.assertEqual([[r[c] for c in schedule.COLUMNS] for r in rows], [
            [NOW, DO, 'Lost picks, master', STOP, NOW], ['20 Dec 2026', DO, 'Late', 'Read it.', OVERDUE]])
        self.assertEqual(schedule.headline(rows), '2 things to do this week (1 now, 1 overdue)')
        self.assertEqual(schedule.headline(rows[:1]), '1 thing to do this week (1 now)')
        self.assertIn(STOP[1:], self.on_the_front_page()['Lost picks, master'])
        self.assertEqual([r['next'] for r in rows], [False, True])  # "Due next" leaves out what "Anything firing" shows
        due = '\n'.join(fp.lines(self.root)).split(f'## {fp.DUE}\n', 1)[1]
        self.assertNotIn('Lost picks, master', due)
        self.assertIn('| Late |', due)
        cleared = self.rows(self.NOW, **alarms(None))
        self.assertEqual([(r['Kind'], r['Status']) for r in cleared], [(LOOK, COMING)])
        self.assertEqual(schedule.headline(cleared), 'Nothing to do this week')

    def test_a_health_alarm_that_fires_is_there_too_without_ever_having_a_date(self):
        row, = self.rows(self.NOW, health=MISSED)
        self.assertEqual([row[c] for c in schedule.COLUMNS], [NOW, DO, 'Matches without a forecast', ALIASES, NOW])
        self.assertEqual(self.on_the_front_page(), {'Matches without a forecast': ALIASES[0].lower() + ALIASES[1:]})
        self.assertEqual(self.rows(self.NOW, health={'missed_matches': {'missed': [], 'message': 'none'}}), [])

    def test_everything_under_anything_firing_in_its_order(self):
        heads_up = {'graded_ah_picks': 700, 'bar': {'review_graded_ah_picks': 685}, 'review_due': True}  # due, not an alarm
        rows = self.rows(self.NOW, entry('2026-12-01', DO, 'Late'), health=MISSED, master_heads_up_review=heads_up,
                         lost_pick_alarms={'alarms': {'master': {**alarm(4, 200), 'on': FIRED}, 'lucky': {**alarm(4, 100), 'on': FIRED}}})
        firing = list(self.on_the_front_page())
        self.assertEqual(firing, ['Lost picks, master', 'Lost picks, Lucky_Picks', 'Heads-up facts', 'Matches without a forecast'])
        self.assertEqual([r['What'] for r in rows], [*firing, 'Late'])
        self.assertEqual({r['Status'] for r in rows[:4]}, {NOW})

    def test_an_estimate_is_the_same_nairobi_day_in_every_report(self):
        """70 picks at 5 a day from 21:30 UTC: 00:30 the next day in Nairobi."""
        row, = self.rows('2026-12-25T21:30:00+00:00', lost_pick_alarms={'alarms': {'master': alarm(30, 100)}})
        self.assertEqual(row['When (Nairobi time)'], 'about 9 Jan 2027')
        expected = {r['Trigger']: r['Expected'] for r in tt.rows(self.root)}
        self.assertEqual(expected['Lost picks, master'], 'next check about 9 Jan 2027')

    def test_a_review_judged_once_is_not_yours_to_do(self):
        found = {'counted': 100, 'weeks': 2, 'mean': .02, 'lost': 14, 'predicted_lost': 12.4, 'live': True, 'verdict': None}
        row, = self.rows(self.NOW, one_time_reviews={'reviewed_at_utc': self.NOW, 'reviews': {'championship': found}})
        self.assertEqual((row['Kind'], row['What']), (LOOK, 'Championship: judged once (100 of 200 graded master picks, 2 of 12 weeks)'))
        self.assertTrue(row['What you do'].endswith('If it fires: take the Championship out of the lists.'), row)

    def test_the_ladder_check_is_yours_from_its_day_until_its_results_are_committed(self):
        def row(now, matches=130):
            return next((r for r in self.rows(now, ladder=True, **{jlc.KEY: {'matches': matches}})), None)
        found = row(self.NOW, 12)
        self.assertEqual((found['When (Nairobi time)'], found['Kind'], found['What'], found['Status']),
                         ('from 29 Jan 2027', DO, f'{LADDER} (12 of 100 matches)', COMING))
        self.assertIn(jlc.COMMAND, found['What you do'])
        for now, status in (('2027-01-22T07:30:00+00:00', WEEK), ('2027-01-29T07:30:00+00:00', TODAY),
                            ('2027-01-30T07:30:00+00:00', OVERDUE), ('2027-04-30T07:30:00+00:00', OVERDUE)):
            found = row(now)
            self.assertEqual((found['When (Nairobi time)'], found['Status']), ('from 29 Jan 2027', status))
        found = row('2027-01-29T07:30:00+00:00', 84)  # too few matches yet: the day they are expected
        self.assertEqual((found['When (Nairobi time)'], found['Status']), ('from 6 Feb 2027', COMING))
        # On its day it is under "Anything firing" as well: still this one row, with an alarm above it.
        rows = self.rows('2027-01-29T07:30:00+00:00', ladder=True, health=MISSED, **{jlc.KEY: {'matches': 130}})
        self.assertEqual([(r['What'].split(' (')[0], r['When (Nairobi time)'], r['Status'], r['next']) for r in rows],
                         [('Matches without a forecast', NOW, NOW, False), (LADDER, 'from 29 Jan 2027', TODAY, False)])
        self.assertEqual(list(self.on_the_front_page()), [LADDER, 'Matches without a forecast'])
        self.assertEqual(schedule.headline(rows), '2 things to do this week (1 now)')
        self.results.parent.mkdir(parents=True)
        self.results.write_text(json.dumps({'run_at_utc': '2027-01-29T09:30:00+00:00'}), encoding='utf-8')
        self.assertIsNone(row('2027-01-30T07:30:00+00:00'))

    def test_no_result_reaches_a_row(self):
        """The trigger table's Progress names lost picks; the schedule takes the counts alone."""
        text = json.dumps([r['What'] + r['What you do'] for r in self.rows(
            self.NOW, lost_pick_alarms={'alarms': {'master': alarm(30, 100)}})])
        self.assertNotIn('7 lost', text)
        self.assertNotIn('6.5', text)


class TheLineAboveTheTable(unittest.TestCase):
    def test_how_many_things_to_do(self):
        row = lambda kind, status: {'Kind': kind, 'Status': status}
        for rows, line in (([], 'Nothing to do this week'), ([row(DO, COMING), row(LOOK, TODAY)], 'Nothing to do this week'),
                           ([row(DO, WEEK)], '1 thing to do this week'), ([row(DO, TODAY), row(DO, WEEK)], '2 things to do this week'),
                           ([row(DO, NOW), row(DO, NOW), row(DO, TODAY)], '3 things to do this week (2 now)'),
                           ([row(DO, OVERDUE), row(DO, WEEK), row(DO, COMING)], '2 things to do this week (1 overdue)')):
            self.assertEqual(schedule.headline(rows), line)


class TheFile(unittest.TestCase):
    def test_the_repositorys_own_file_is_valid(self):
        self.assertEqual(schedule.FILE, REPO / 'schedule.json')
        entries = schedule.load()
        self.assertTrue(entries)
        self.assertEqual(len({(e['what'], e['days'][0]) for e in entries}), len(entries))

    def test_it_keeps_no_date_the_trigger_table_already_has(self):
        text = schedule.FILE.read_text(encoding='utf-8')
        self.assertNotIn(jlc.COMMAND, text)
        whats = {e['what'] for e in schedule.load()}
        self.assertEqual({t.name for t in tt.TRIGGERS if any(w.startswith(t.name + ':') or w == t.name for w in whats)}, set())


class TheTab(ReportCase):
    """On the fixture of the workbook tests, reviewed on 26 November 2026."""
    dates = (entry('2026-11-20', DO, 'Late'), entry('2026-11-26', LOOK, 'Now', time='07:00'), entry('2026-11-30', DO, 'Soon'),
             entry('2027-09-01', DO, 'Far'), entry('2026-11-10', LOOK, 'Gone'))

    def sheet(self):
        headers, rows = table(self.book, 'Schedule', layout.SCHEDULE_TOP)
        self.assertEqual(headers, list(schedule.COLUMNS))
        return rows

    def test_second_after_the_dashboard_with_the_whole_list(self):
        self.assertEqual(self.book['sheets'][:2], ['Dashboard', 'Schedule'])
        rows = self.sheet()
        self.assertEqual([[r[c] for c in schedule.COLUMNS] for r in rows],
                         [[r[c] for c in schedule.COLUMNS] for r in schedule.figures(self.root)['rows']])
        own = {r['What']: r['Status'] for r in rows}
        self.assertEqual([own.get(w) for w in ('Late', 'Now', 'Soon', 'Far', 'Gone')], [OVERDUE, TODAY, WEEK, COMING, None])
        self.assertTrue(any(w.startswith(LADDER) for w in own))

    def test_the_line_above_and_the_routine_below(self):
        self.assertEqual(self.named('schedule_to_do'), '2 things to do this week (1 overdue)')
        self.assertLess(row_of(self.book, 'Schedule', '2 things'), layout.SCHEDULE_TOP)
        at = row_of(self.book, 'Schedule', 'Routine')
        self.assertGreater(at, layout.SCHEDULE_TOP + len(self.sheet()))
        cells = self.book['cells']['Schedule']
        self.assertEqual([(cells[f'A{at + i}'], cells[f'B{at + i}']) for i in (1, 2, 3)], list(schedule.ROUTINE))

    def test_now_and_overdue_are_red_and_today_and_this_week_are_amber(self):
        for sheet in ('Schedule', 'Dashboard'):
            xml, styles = sheet_xml(self.path, self.book, sheet), self.styles()
            for status, colour in ((NOW, xb.BAD_FILL), (OVERDUE, xb.BAD_FILL), (TODAY, xb.WARN_FILL), (WEEK, xb.WARN_FILL)):
                rule = xml.split(f'=&quot;{status}&quot;')[0].rsplit('dxfId="', 1)[1]
                self.assertIn(colour, styles[int(rule.split('"')[0])], (sheet, status))

    def styles(self):
        from zipfile import ZipFile
        with ZipFile(self.path) as z:
            return z.read('xl/styles.xml').decode('utf-8').split('<dxfs')[1].split('<dxf>')[1:]

    @unittest.skipIf(openpyxl is None, 'openpyxl is not installed')
    def test_dates_are_centred_and_texts_wrap(self):
        sheet = openpyxl.load_workbook(self.path)['Schedule']
        for row in range(layout.SCHEDULE_TOP + 1, layout.SCHEDULE_TOP + 1 + len(self.sheet())):
            for col, side in enumerate(('center', 'left', 'left', 'left', 'center'), start=1):
                self.assertEqual((sheet.cell(row, col).alignment.horizontal, sheet.cell(row, col).alignment.wrap_text), (side, True))

    @unittest.skipIf(openpyxl is None, 'openpyxl is not installed')
    def test_do_is_bold_and_look_out_for_is_not(self):
        sheet = openpyxl.load_workbook(self.path)['Schedule']
        column = schedule.COLUMNS.index('Kind') + 1
        cells = [sheet.cell(layout.SCHEDULE_TOP + i, column) for i in range(1, 1 + len(self.sheet()))]
        self.assertEqual({(c.value, bool(c.font.bold)) for c in cells}, {(DO, True), (LOOK, False)})
        for cell in cells:  # and keeps its row's band
            self.assertEqual(cell.fill.fgColor.rgb, sheet.cell(cell.row, column + 1).fill.fgColor.rgb)

    def test_the_dashboard_shows_the_same_first_rows(self):
        cells = self.book['cells']['Dashboard']
        top = row_of(self.book, 'Dashboard', 'Due next') + 1
        shown = [[cells.get(f'{c}{top + i}') for c in 'ABCFI'] for i in range(4)]
        self.assertEqual(shown, [list(schedule.COLUMNS), *([r[c] for c in schedule.COLUMNS] for r in self.sheet()[:3])])

    def test_the_guide_explains_it(self):
        words = {r['Word']: r['What it means'] for r in table(self.book, 'Guide')[1]}
        self.assertIn('An alarm stays until it stops firing; a date, until you have it marked done', words[f'{DO} / {LOOK}'])
        for status in schedule.STATUSES:
            self.assertIn(f'{status}: ', words['Schedule status'])
        self.assertIn('Due next', words['Schedule'])

    def test_the_check_refuses_a_schedule_that_differs(self):
        from workflow_checks import report_workbook_check, schedule_check
        report_workbook_check(self.root, self.path)
        for change, message in ((lambda: self.dates[:1], 'differs from schedule.json'),
                                (lambda: (*self.dates, entry('2026-12-24', DO, 'New')), 'differs from schedule.json')):
            schedule.FILE.write_text(json.dumps({'entries': list(change())}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, message):
                report_workbook_check(self.root, self.path)
        schedule.FILE.write_text(json.dumps({'entries': list(self.dates)}), encoding='utf-8')
        cells = self.book['cells']['Schedule']
        for where, text, message in ((f'A{layout.SCHEDULE_TOP - 1}', 'Nothing to do this week', 'things to do differ'),
                                     ('B60', 'Rovers 2-1', 'text that is not its own')):
            before = cells.get(where)
            cells[where] = text
            with self.assertRaisesRegex(ValueError, message):
                schedule_check(self.root, self.book)
            cells[where] = before
        schedule_check(self.root, self.book)

    def test_placed_bets_change_nothing(self):
        before = xb.read_workbook(self.path)['cells']['Schedule']
        folder = self.root / '.football_bets'
        folder.mkdir()
        (folder / 'placed_trebles.json').write_text('[{"stake": 987654, "odds": 1.9}]', encoding='utf-8')
        path = layout.build(self.root, self.metrics).save(self.path)
        self.assertEqual(xb.read_workbook(path)['cells']['Schedule'], before)


class AnAlarmOnTheTab(ReportCase):
    """An invented lost-pick alarm and an invented health alarm, both firing."""
    dates = (entry('2026-11-20', DO, 'Late'),)

    def arrange(self):
        performance = self.root / 'performance'
        for path, change in ((performance / 'price_edge_v27' / 'summary.json',
                              {'lost_pick_alarms': {'alarms': {'master': {**alarm(4, 200), 'on': FIRED}}}}),
                             (performance / 'pipeline_health.json', MISSED)):
            path.write_text(json.dumps({**json.loads(path.read_text(encoding='utf-8')), **change}), encoding='utf-8')

    def test_both_lead_the_tab_and_are_counted(self):
        rows = table(self.book, 'Schedule', layout.SCHEDULE_TOP)[1]
        self.assertEqual([[r[c] for c in schedule.COLUMNS] for r in rows[:3]], [
            [NOW, DO, 'Lost picks, master', STOP, NOW], [NOW, DO, 'Matches without a forecast', ALIASES, NOW],
            ['20 Nov 2026', DO, 'Late', 'Read it.', OVERDUE]])
        self.assertEqual(self.named('schedule_to_do'), '3 things to do this week (2 now, 1 overdue)')
        shown = self.text('Schedule')
        self.assertNotIn('33', shown)  # an alarm's figures stay on the front page

    def test_the_check_accepts_it_and_refuses_a_tab_without_them(self):
        from workflow_checks import report_workbook_check
        report_workbook_check(self.root, self.path)
        dated = schedule._from_trigger
        with mock.patch.object(schedule, '_from_trigger', lambda row, today: None if row['firing'] else dated(row, today)):
            path = layout.build(self.root, self.metrics).save(self.path)  # as it was before 25 Dec 2026
            with self.assertRaisesRegex(ValueError, 'what is firing is not at its top'):
                report_workbook_check(self.root, path)


class NothingToDo(ReportCase):
    def test_it_says_so(self):
        self.assertEqual(self.named('schedule_to_do'), 'Nothing to do this week')
        from workflow_checks import report_workbook_check
        report_workbook_check(self.root, self.path)


class CannotBeRead(ReportCase):
    dates = ('not an entry',)

    def test_the_tab_says_so_and_keeps_the_trigger_tables_dates(self):
        self.assertIn("schedule.json can't be read, so its dates are missing: entry 1", self.text('Schedule'))
        self.assertIn(LADDER, self.text('Schedule'))
        from workflow_checks import report_workbook_check
        report_workbook_check(self.root, self.path)


if __name__ == '__main__':
    unittest.main()
