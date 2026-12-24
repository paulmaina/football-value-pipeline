"""The one table of every trigger, review and alarm (trigger_table.py; Paul, 22 Dec 2026).

The table must be complete: the code is scanned for every banner phrase and every fired-flag key, and one that no row
names fails here, so a new trigger cannot be left out of the table (nor a retired one left in it)."""
from __future__ import annotations

import ast
import json
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import trigger_table as tt

REPO = Path(__file__).resolve().parents[1]
WORDS = ('REVIEW', 'TRIGGERED', 'RECOMMENDED', 'WARNING', 'LOW', 'MISSING', 'FAILED', 'USED', 'LIMIT', 'WITHOUT', 'UNGRADED',
         'DUE', 'ALARM', 'ALERT')
PHRASE = re.compile(r'(?:[A-Z0-9][A-Zn0-9/\-]* )+[A-Z0-9][A-Z0-9\-]+')  # two or more words in capitals (CE3n too)
FLAG = re.compile(r'(triggered|due|\w*review_due|switch_back|switch_off|roll_back|alert|review_after_\w+)')
# Found by the scan and no trigger of their own, with the reason.
NOT_A_TRIGGER = {
    'price_edge_tracking: NOT TRIGGERED': 'the status of a rule that did not fire',
    'model_activity: NOT TRIGGERED': 'the status of a rule that did not fire',
    'performance_report_technical: NOT TRIGGERED': 'the status of a rule that did not fire',
    'model_activity: ROLLBACK TRIGGERED': 'logs the triggers of research_monitoring and price_edge_tracking',
    'performance_report_technical: ROLLBACK TRIGGERED': 'shows them on the Technical sheet',
    'performance_report_technical: BASELINE MISSING': 'colours the master comparison\'s incidents',
    'performance_report_technical: NEW MASTER FAILED': 'shows the master comparison\'s incidents',
    'performance_report_technical: COMPETITION WARNING': 'colours the lines logged before the warning was removed (22 Dec 2026)',
    'model_activity.rollback_checks triggered': 'copies the flags of the triggers it logs',
    'model_activity.serving_at_start switch_off': 'says the odds provider switch is off, not that a rule fired',
    'performance_report_data.reviews due': 'shows three of the reviews on the Dashboard',
    'football_value_pipeline_v2_standalone: KEY MISSING': 'ends the forecast run that says it red; no review reads it',
}


def markers(path: Path) -> set:
    """"module: PHRASE" for every banner phrase in a string that is not a docstring, and "module.function key" for
    every dict key, keyword or item assignment that records a fired flag."""
    tree, found = ast.parse(path.read_text(encoding='utf-8')), set()

    def visit(node, name):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = node.name if name == '' else name
        body = getattr(node, 'body', None)
        doc = (body[0] if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and body
               and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) else None)
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            for phrase in PHRASE.findall(node.value):
                if any(re.search(rf'\b{w}\b', phrase) for w in WORDS):
                    found.add(f'{path.stem}: {phrase}')
        keys = [k.value for k in node.keys if isinstance(k, ast.Constant)] if isinstance(node, ast.Dict) else \
            [k.arg for k in node.keywords if k.arg] if isinstance(node, ast.Call) else \
            [t.slice.value for t in node.targets if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant)] \
            if isinstance(node, ast.Assign) else []
        for key in keys:
            if isinstance(key, str) and FLAG.fullmatch(key):
                found.add(f'{path.stem}.{name} {key}')
        for child in ast.iter_child_nodes(node):
            if child is not doc:
                visit(child, name)
    visit(tree, '')
    return found


def scanned() -> set:
    return set().union(*(markers(p) for p in sorted(REPO.glob('*.py')) if p.name != 'trigger_table.py'))


class EveryTriggerIsListed(unittest.TestCase):
    def test_no_trigger_in_the_code_is_missing_from_the_table(self):
        listed = {code for trigger in tt.TRIGGERS for code in trigger.code}
        found = scanned()
        self.assertEqual(sorted(found - listed - set(NOT_A_TRIGGER)), [],
                         'a trigger the table does not show: add its row to trigger_table.TRIGGERS')
        self.assertEqual(sorted(listed - found), [], 'the table names a trigger the code no longer has')
        self.assertEqual(sorted(set(NOT_A_TRIGGER) - found), [])

    def test_a_new_trigger_would_be_noticed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'new_rule.py'
            path.write_text('def decide(n):\n    """NOT A REVIEW: a docstring is ignored"""\n'
                            '    out = {"triggered": n > 5}\n    out["switch_off"] = n > 9\n'
                            '    return dict(message=f"> **SWITCH IT OFF REVIEW**: {n}", due=True, low=1, **out)\n', encoding='utf-8')
            self.assertEqual(markers(path), {'new_rule.decide triggered', 'new_rule.decide switch_off', 'new_rule.decide due',
                                             'new_rule: SWITCH IT OFF REVIEW'})

    def test_names_are_plain_and_unique(self):
        self.assertEqual(len({t.name for t in tt.TRIGGERS}), len(tt.TRIGGERS))
        internal = re.compile(r'\bv\d+|\bC6|\bCE3n|\bA2\b|D_pow2|_config', re.I)
        for t in tt.TRIGGERS:
            self.assertIsNone(internal.search(' '.join((t.name, t.watches, t.switch))), t.name)


CLOCK = '2026-12-22T12:00:00+00:00'


def once(counted, weeks, live=True, **extra):
    """One one-time review's figures, as one_time_reviews.review writes them."""
    return {'counted': counted, 'weeks': weeks, 'mean': .021, 'lost': 14, 'predicted_lost': 12.4, 'live': live,
            'verdict': None, **extra}


def verdict(fired, **extra):
    return {'judged_at_utc': CLOCK, 'counted': 600, 'weeks': 12, 'mean': .05, 'interval_95': [.01, .09], 'lost': 150,
            'predicted_lost': 120.0, 'fired': fired, **extra}


def reviews(**found):
    lines_ = {'groups': {g: once(n, 2) for g, n in (('plus', 80), ('other', 41))}, 'live': True, 'verdict': None}
    return {'one_time_reviews': {'reviewed_at_utc': CLOCK, 'reviews': {
        'research': once(78, 2), 'european': {**once(56, 5), 'mean': -.001}, 'correction_none': once(315, 7, waits=True),
        'stand_in': once(66, 4), 'championship': once(51, 2), 'lucky_lines': lines_, **found}}}


CHECK = {'at': 300, 'picks': 300, 'weeks': 5, 'mean': .002, 'standard_error': .0011, 'fired': False}
PRICES = {'price_alarm': {'reviewed_at_utc': CLOCK, 'lists': {
    'value': {'name': 'Value list', 'count_from_utc': '2026-08-01T00:00:00+00:00', 'picks': 495, 'weeks': 8,
              'mean': .002, 'next_check': 600, 'last_check': CHECK},
    'cagey': {'name': 'Cagey list', 'count_from_utc': '2026-08-01T00:00:00+00:00', 'picks': 640, 'weeks': 8,
              'mean': -.011, 'next_check': 1200, 'last_check': {**CHECK, 'at': 600, 'picks': 600, 'mean': -.012,
                                                               'fired': True}}}}}
EDGE = {
    'reviewed_at_utc': CLOCK, 'live_master_list': 'previous', **reviews(), **PRICES,
    'lost_pick_alarms': {'alarms': {
        'master': {'on': None, 'graded_picks': 40, 'next_check': 100, 'lost': 9, 'predicted_lost': 7.31, 'fires_at': 29,
                   'count_from_utc': '2026-12-02T00:00:00+00:00'},
        'cagey': {'on': {'picks': 500, 'lost': 151, 'predicted_lost': 115.4, 'fires_at': 146}}}}}
CHECKED = {code: {'status': 'passed', 'latest': {'status': 'passed', 'problems': [],
                                                 'last_kickoff_utc': '2027-01-21T20:00:00+00:00'}}
           for code in ('ucl_live_check', 'uel_live_check')}
RESEARCH = {'cagey': {'matches': 315, 'weeks': 6, 'eligible': False, 'triggered': False, 'review': None}, **CHECKED}


class TableTest(unittest.TestCase):
    def table(self, edge=EDGE, research=RESEARCH, health=None):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'performance'
            (folder / 'price_edge_v27').mkdir(parents=True)
            for path, data in (('price_edge_v27/summary.json', edge), ('research_v5_monitoring.json', research),
                               ('pipeline_health.json', health or {})):
                (folder / path).write_text(json.dumps(data), encoding='utf-8')
            self.lines = tt.lines(Path(tmp))
            return {r['Trigger']: r for r in tt.rows(Path(tmp))}

    def shown(self, table, name):
        row = table[name]
        return tuple(row[c] for c in ('Status', 'Progress', 'Can it still finish?', 'Expected'))

    def test_every_kind_of_status(self):
        table = self.table()
        self.assertEqual(len(table), len(tt.TRIGGERS) - 1)
        self.assertNotIn('Two master lists side by side', table)  # only one master list runs
        self.assertEqual(self.shown(table, 'Prices taken, value list'),
                         ('not firing', '495 of 600 picks with a closing price; quiet at 300: +0.20% over 300 picks and 5 '
                                        'weeks, +1.82 standard errors from zero', 'an alarm: it has no end',
                          'next check about 2 Jan 2027'))
        status, progress, finish, when = self.shown(table, 'Prices taken, cagey list')
        self.assertEqual((status, finish, when), ('FIRING', 'an alarm: it has no end', '—'))
        self.assertTrue(progress.startswith('the prices taken were -1.20% over 600 picks'), progress)
        self.assertEqual(self.shown(table, 'Goal-margin correction, one review'),
                         ('collecting', '315 of 600 domestic matches, 6 of 12 weeks', 'yes', 'about 2 Feb 2027'))
        self.assertEqual(self.shown(table, 'Goal-margin correction, against none'),
                         ('collecting', '315 of 600 graded matches, 7 of 12 weeks; log loss +0.0210 against no correction, '
                                        'where below zero is better', 'yes', "with the live correction's own review"))
        self.assertEqual(self.shown(table, 'Domestic research model'),
                         ('collecting', '78 of 600 graded value picks, 2 of 12 weeks; 14 lost, 12.4 predicted', 'yes',
                          'about 2 Mar 2027'))
        self.assertEqual(self.shown(table, 'European research model'),
                         ('collecting', '56 of 189 graded matches; log loss -0.0010 against the older model, where below '
                                        'zero is better', 'yes', 'about 8 Jun 2027'))
        self.assertEqual(self.shown(table, 'Lucky_Picks plus lines first')[:3],
                         ('collecting', '80 of 400 on plus lines, 41 of 400 on other lines; plus lines: 14 lost, 12.4 '
                                        'predicted; other lines: 14 lost, 12.4 predicted', 'yes'))
        self.assertEqual(self.shown(table, 'Championship')[:2],
                         ('collecting', '51 of 200 graded master picks, 2 of 12 weeks; 14 lost, 12.4 predicted'))
        self.assertEqual(self.shown(table, 'Lost picks, master'),
                         ('not firing', '40 of 100 graded picks; 9 lost and 7.3 predicted; fires at about 29',
                          'an alarm: it has no end', 'next check about 22 Jan 2027'))
        self.assertEqual(self.shown(table, 'Lost picks, Lucky_Picks'), (tt.NOT_RECORDED, '—', 'unknown', '—'))
        status, progress, finish, when = self.shown(table, 'Lost picks, cagey list')
        self.assertEqual((status, finish, when), ('FIRING', 'an alarm: it has no end', '—'))
        self.assertTrue(progress.startswith('151 of 500 picks lost, where the ratings predicted 115.4.'), progress)
        self.assertEqual(self.shown(table, 'Backup odds credits'), (tt.NOT_RECORDED, '—', 'unknown', '—'))
        self.assertIn('**Firing or due now: Lost picks, cagey list, Prices taken, cagey list.**', self.lines[2])

    def test_a_one_time_review_fires_only_by_its_saved_verdict(self):
        name = 'Domestic research model'
        # Past its size, whatever the figures say: progress only until a report has judged it.
        table = self.table(edge={**EDGE, **reviews(research=once(700, 13))})
        self.assertEqual(table[name]['Status'], 'collecting')
        for fired, live, status in ((True, True, 'FIRING'), (True, False, 'not firing'), (False, True, 'not firing')):
            table = self.table(edge={**EDGE, **reviews(research=once(700, 13, live=live, verdict=verdict(fired)))})
            self.assertEqual(self.shown(table, name), (
                status, '150 of 600 picks lost, 120.0 predicted: +5.0 per 100 (95% interval +1.0 to +9.0)', 'finished',
                'judged on 22 Dec 2026'))
        table = self.table(edge={**EDGE, **reviews(stand_in=once(66, 4, live=False))})
        self.assertEqual(self.shown(table, 'Goals line stand-in'), ('off', '—', 'off: its setting is already switched', '—'))

    def test_the_plus_line_review_is_due_for_four_weeks_after_it_was_judged(self):
        judged = {'judged_at_utc': CLOCK, 'groups': {g: {'counted': 400, 'lost': n} for g, n in (('plus', 60), ('other', 80))},
                  'counted': 800, 'weeks': 20, 'mean': -.05, 'interval_95': [-.1, .0], 'fired': False}
        for reviewed, status in ((CLOCK, 'DUE'), ('2027-01-18T12:00:00+00:00', 'DUE'), ('2027-01-19T12:00:00+00:00', 'not firing')):
            edge = {**EDGE, **reviews(lucky_lines={'groups': {}, 'live': True, 'verdict': judged})}
            edge['one_time_reviews']['reviewed_at_utc'] = reviewed
            row = self.shown(self.table(edge=edge), 'Lucky_Picks plus lines first')
            self.assertEqual((row[0], *row[2:]), (status, 'finished', 'judged on 22 Dec 2026'))
            self.assertIn('plus lines lost 15.0 per 100 and other lines 20.0', row[1])

    def test_an_older_review_without_these_figures_keeps_every_row(self):
        table = self.table(edge={'reviewed_at_utc': CLOCK}, research={})
        dated = table.pop('Handicap ladder, January check')  # keeps its day without a count, so it is never forgotten
        self.assertEqual((dated['Status'], dated['Expected']), ('collecting', 'about 29 Jan 2027'))
        self.assertEqual({r['Status'] for r in table.values()}, {tt.NOT_RECORDED, 'not firing'})

    def test_a_european_match_without_a_team_or_model_fires_until_it_has_kicked_off(self):
        """Gap 6 of the trigger review (23 Dec 2026): the Europa League too, and faults after the first pass."""
        name = 'European matches checked'

        def shown(**changed):
            failed = {'status': 'passed', 'latest': {'status': 'failed', 'problems': ['1 UEL forecasts without research'],
                                                     'last_kickoff_utc': '2027-01-21T20:00:00+00:00', **changed}}
            return self.table(research={**RESEARCH, 'uel_live_check': failed})[name]
        self.assertEqual(self.table()[name]['Status'], 'not firing')
        self.assertEqual(shown()['Status'], 'FIRING')
        self.assertIn('UEFA Europa League: 1 UEL forecasts without research.', shown()['Progress'])
        self.assertEqual(shown(last_kickoff_utc='2026-12-21T20:00:00+00:00')['Status'], 'not firing')  # nothing left to fix
        self.assertNotIn(name, self.table(research={'cagey': RESEARCH['cagey']}))  # a review from before the check

    def test_the_one_review_fires_only_by_its_verdict(self):
        for roll_back, status, finish in ((True, 'FIRING', None), (False, 'not firing', ('finished', 'judged on 2 Feb 2027: kept'))):
            judged = {'judged_at_utc': '2027-02-02T12:00:00+00:00', 'roll_back': roll_back}
            table = self.table(research={'cagey': {'matches': 610, 'weeks': 12, 'triggered': True, 'review': judged}})
            row = self.shown(table, 'Goal-margin correction, one review')
            self.assertEqual(row[0], status)
            if finish:
                self.assertEqual(row[2:], finish)

    def test_the_january_ladder_check_is_due_from_its_day_and_with_enough_matches(self):
        """Paul, 24 Dec 2026: he runs it himself, so its row shows the command and stays due until its results are saved."""
        name, command = 'Handicap ladder, January check', 'python scripts/january_ladder_check.py'

        def shown(reviewed, matches=None):
            found = {} if matches is None else {'january_ladder_check': {'matches': matches}}
            row = self.table(edge={**EDGE, 'reviewed_at_utc': reviewed, **found})[name]
            return row, self.shown({name: row}, name)
        row, values = shown(CLOCK, 12)
        self.assertEqual(values, ('collecting', '12 of 100 matches', 'yes', 'about 29 Jan 2027'))
        self.assertEqual((row['command'], row['date'].date().isoformat(), row['firing']), (command, '2027-01-29', False))
        self.assertIn(f'run {command} once', row['If it fires, you would'])
        self.assertEqual(shown('2027-01-28T23:59:00+00:00', 130)[1][0], 'collecting')
        for matches, progress in ((130, '130 matches (100 needed)'), (None, 'matches not counted in this review')):
            row, values = shown('2027-01-29T06:00:00+00:00', matches)
            self.assertEqual((values[:2], row['firing']), (('DUE', progress), True))
        row, values = shown('2027-01-29T00:00:00+00:00', 84)   # 84 in 42 days: 16 more take 8
        self.assertEqual((values, row['firing']), (('collecting', '84 of 100 matches', 'yes', 'about 6 Feb 2027'), False))

    def test_the_january_ladder_check_is_finished_once_its_results_are_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, saved = Path(tmp) / 'football_output_v2', Path(tmp) / 'evaluation' / 'january_ladder_check' / 'results.json'
            (root / 'performance' / 'price_edge_v27').mkdir(parents=True)
            (root / 'performance' / 'price_edge_v27' / 'summary.json').write_text(json.dumps(
                {'reviewed_at_utc': '2027-02-01T06:00:00+00:00', 'january_ladder_check': {'matches': 130}}), encoding='utf-8')
            row = lambda: {r['Trigger']: r for r in tt.rows(root)}['Handicap ladder, January check']
            self.assertEqual(row()['Status'], 'DUE')
            saved.parent.mkdir(parents=True)
            saved.write_text(json.dumps({'run_at_utc': '2027-01-29T09:30:00+00:00'}), encoding='utf-8')
            self.assertEqual(self.shown({'x': row()}, 'x'), ('not firing', 'see evaluation/january_ladder_check/report.md',
                                                             'finished', 'run on 29 Jan 2027'))
            self.assertIsNone(row()['date'])

    def test_thresholds_come_from_the_code(self):
        from unittest.mock import patch
        import research_monitoring as rm
        with patch.object(rm, 'CAGEY_MIN_MATCHES', 700):
            self.assertIn('315 of 700', self.table()['Goal-margin correction, one review']['Progress'])

    def test_a_young_alarm_uses_its_lists_pace_over_the_last_four_weeks(self):
        """Paul, 23 Dec 2026: the master's first check read 23 February from one day and 2 picks."""
        def date(name, since, recent, counted=2, need=100):
            alarm = {'on': None, 'graded_picks': counted, 'next_check': need, 'lost': 0, 'predicted_lost': .4, 'fires_at': 29,
                     'count_from_utc': f'{since}T00:00:00+00:00', **({} if recent is None else {'recent_picks': recent})}
            price = {'name': 'Value list', 'count_from_utc': f'{since}T00:00:00+00:00', 'picks': counted, 'weeks': 1,
                     'mean': 0.0, 'next_check': need, 'last_check': None, 'recent_picks': recent}
            table = self.table(edge={'reviewed_at_utc': CLOCK, 'lost_pick_alarms': {'alarms': {'master': alarm}},
                                     'price_alarm': {'lists': {'value': price}}})
            return table[name]['Expected']
        for name in ('Lost picks, master', 'Prices taken, value list'):
            # 98 picks to go at 280 in 28 days: 9.8 days from 22 Dec 12:00
            self.assertEqual(date(name, '2026-12-21', 280), 'next check about 1 Jan 2027')
            self.assertEqual(date(name, '2026-12-21', 0), 'next check: too early to say')
            self.assertEqual(date(name, '2026-12-21', None), 'next check: too early to say')  # an older review's figures
            # Two weeks in, its own pace: 60 picks in 14.5 days, whatever the four weeks held.
            self.assertEqual(date(name, '2026-12-08' if 'master' in name else '2026-12-08', 280, 60), 'next check about 1 Jan 2027')
            self.assertEqual(date(name, '2026-12-08', 1000, 60), 'next check about 1 Jan 2027')
            self.assertEqual(date(name, '2026-12-09', 1000, 60), 'next check about 23 Dec 2026')

    def test_the_front_pages_dates(self):
        table = self.table()
        dates = {name: r['date'] and r['date'].date().isoformat() for name, r in table.items()}
        self.assertEqual(dates['Prices taken, value list'], '2027-01-02')
        self.assertEqual(dates['European research model'], '2027-06-08')
        self.assertIsNone(dates['Goal-margin correction, against none'])  # judged with another review
        self.assertIsNone(dates['Lost picks, cagey list'])                # firing: in the block above
        self.assertEqual((table['Lost picks, master']['counted'], table['Championship']['counted']),
                         ('40 of 100 graded picks', '51 of 200 graded master picks, 2 of 12 weeks'))

    def test_expected_date_waits_for_the_slowest_count(self):
        now = datetime(2026, 12, 21, tzinfo=timezone.utc)
        day = lambda *counts: tt.expected(counts, '2026-12-11', now)
        self.assertEqual(day(('a', 50, 100), ('b', 10, 20)).date().isoformat(), '2026-12-31')
        self.assertEqual(day(('a', 50, 100), ('weeks', 1, 4)).date().isoformat(), '2027-01-11')
        self.assertIsNone(day(('a', 0, 100)))

    def test_an_alarm_fires(self):
        table = self.table(health={'missed_matches': {'missed': [{}], 'message': '1 of 9'},
                                   'published_files': {'alert': False, 'message': 'largest 16 MB'}})
        self.assertEqual(self.shown(table, 'Matches without a forecast')[:2], ('FIRING', '1 of 9'))
        self.assertEqual(self.shown(table, 'Published file sizes')[:2], ('not firing', 'largest 16 MB'))


class ReportsTest(unittest.TestCase):
    def test_the_table_leads_the_full_report_and_follows_the_blocks_in_the_newest_week_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'performance'
            (folder / 'weekly').mkdir(parents=True)
            for name in ('full_report.md', 'weekly/2026-W51.md', 'weekly/2026-W52.md'):
                (folder / name).write_text('> **BANNER**\n\n# Title\n\nintro\n\n## First\n\ntext\n', encoding='utf-8')
            tt.add_to_reports(Path(tmp))
            tt.add_to_reports(Path(tmp))  # a second run replaces it
            old, new, full, front = ((folder / n).read_text(encoding='utf-8') for n in
                                     ('weekly/2026-W51.md', 'weekly/2026-W52.md', 'full_report.md', 'README.md'))
        self.assertNotIn(tt.HEADING, old)
        self.assertNotIn(tt.HEADING, front)
        self.assertLess(new.index('## Master and Lucky_Picks'), new.index(tt.HEADING))
        self.assertIn('**Nothing is firing or due now.** Nothing switches by itself', full)
        self.assertNotIn('Nothing is firing or due now', new)  # the block above the table says it
        for text in (new, full):
            self.assertEqual(text.count(tt.HEADING), 1)
            self.assertLess(text.index('intro'), text.index(tt.HEADING))
            self.assertLess(text.index(tt.HEADING), text.index('## First'))
            self.assertTrue(text.endswith('## First\n\ntext\n'))


if __name__ == '__main__':
    unittest.main()
