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
FLAG = re.compile(r'(triggered|due|\w*review_due|switch_back|switch_off|roll_back|alert|stop_review|'
                  r'correction_review|review_after_\w+)')
# Found by the scan and no trigger of their own, with the reason.
NOT_A_TRIGGER = {
    'price_edge_tracking: NOT TRIGGERED': 'the status of a rule that did not fire',
    'model_activity: NOT TRIGGERED': 'the status of a rule that did not fire',
    'performance_report_technical: NOT TRIGGERED': 'the status of a rule that did not fire',
    'model_activity: ROLLBACK TRIGGERED': 'logs the triggers of research_monitoring and price_edge_tracking',
    'performance_report_technical: ROLLBACK TRIGGERED': 'shows them on the Technical sheet',
    'performance_report_technical: BASELINE MISSING': 'colours the master comparison\'s incidents',
    'performance_report_technical: NEW MASTER FAILED': 'shows the master comparison\'s incidents',
    'performance_report_technical: COMPETITION WARNING': 'colours the competition warning',
    'model_activity.rollback_checks triggered': 'copies the flags of the triggers it logs',
    'model_activity.serving_at_start switch_off': 'says the odds provider switch is off, not that a rule fired',
    'performance_report_data.reviews due': 'shows four of the reviews on the Dashboard',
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
EDGE = {
    'reviewed_at_utc': CLOCK, 'live_master_list': 'previous',
    'stop_review': True, 'clv': {'n': 495},
    'lost_pick_alarms': {'alarms': {
        'master': {'on': None, 'graded_picks': 40, 'next_check': 100, 'lost': 9, 'predicted_lost': 7.31, 'fires_at': 29,
                   'count_from_utc': '2026-12-02T00:00:00+00:00'},
        'cagey': {'on': {'picks': 500, 'lost': 151, 'predicted_lost': 115.4, 'fires_at': 146}}}},
    'totals_line_fallback_review': {'review_after_graded_picks': 50, 'pooled': {'main line': {'n': 27}}, 'switch_off': False},
    'research_rule_review': {'live': {'fixtures': 170, 'weeks': 2}, 'switch_back': False,
                             'stopped': {'since_utc': '2026-12-20T11:00:00+00:00', 'reason': 'the rule ...-v2'}},
    'research_no_loss_review': {'live': {'picks': 147, 'weeks': 2}, 'triggered': False},
    'championship_review': {'master_graded': 50, 'review_after_master_picks': 50, 'due': True}}
RESEARCH = {'rollback': {'matches': 370, 'weeks': 6, 'eligible': True, 'triggered': False},
            'cagey': {'matches': 315, 'weeks': 6, 'eligible': False, 'triggered': False, 'review': None}}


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
        self.assertEqual(len(table), len(tt.TRIGGERS))
        self.assertEqual(self.shown(table, 'Value list closing prices'),
                         ('FIRING', '495 graded picks with a closing price (100 needed)',
                          'no end: checked again at every report', '—'))
        self.assertEqual(self.shown(table, 'Goal-margin correction, one review'),
                         ('collecting', '315 of 600 domestic matches, 6 of 12 weeks', 'yes', 'about 2 Feb 2027'))
        self.assertEqual(self.shown(table, 'Domestic research model'),
                         ('not firing', '370 domestic matches (150 needed), 6 weeks (3 needed)',
                          'no end: checked again at every report', '—'))
        self.assertEqual(self.shown(table, 'Value list rule'),
                         ('stopped on 20 Dec 2026', 'last figures: 170 graded matches (150 needed), 2 of 3 weeks',
                          'no: the value list moved to a newer rule, so nothing new counts', '—'))
        self.assertEqual(self.shown(table, 'Lost picks, master'),
                         ('not firing', '40 of 100 graded picks; 9 lost and 7.3 predicted; fires at about 29',
                          'an alarm: it has no end', 'next check about 22 Jan 2027'))
        self.assertEqual(self.shown(table, 'Lost picks, Lucky_Picks'), (tt.NOT_RECORDED, '—', 'unknown', '—'))
        status, progress, finish, when = self.shown(table, 'Lost picks, cagey list')
        self.assertEqual((status, finish, when), ('FIRING', 'an alarm: it has no end', '—'))
        self.assertTrue(progress.startswith('151 of 500 picks lost, where the ratings predicted 115.4.'), progress)
        self.assertEqual(self.shown(table, 'Championship'),
                         ('DUE', '50 graded master picks (50 needed)', 'ready now', 'now'))
        self.assertEqual(self.shown(table, 'Two master lists side by side'), ('off', '—', 'off: only one master list runs', '—'))
        self.assertEqual(self.shown(table, 'Backup odds credits'), (tt.NOT_RECORDED, '—', 'unknown', '—'))
        self.assertIn('**Firing or due now: Lost picks, cagey list, Value list closing prices, Championship.**',
                      self.lines[2])

    def test_the_one_review_fires_only_by_its_verdict(self):
        for roll_back, status, finish in ((True, 'FIRING', None), (False, 'not firing', ('finished', 'judged on 2 Feb 2027: kept'))):
            judged = {'judged_at_utc': '2027-02-02T12:00:00+00:00', 'roll_back': roll_back}
            table = self.table(research={'cagey': {'matches': 610, 'weeks': 12, 'triggered': True, 'review': judged}})
            row = self.shown(table, 'Goal-margin correction, one review')
            self.assertEqual(row[0], status)
            if finish:
                self.assertEqual(row[2:], finish)

    def test_thresholds_come_from_the_code(self):
        from unittest.mock import patch
        import research_monitoring as rm
        with patch.object(rm, 'CAGEY_MIN_MATCHES', 700):
            self.assertIn('315 of 700', self.table()['Goal-margin correction, one review']['Progress'])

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
    def test_the_table_leads_the_front_page_and_the_newest_week_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'performance'
            (folder / 'weekly').mkdir(parents=True)
            for name in ('README.md', 'weekly/2026-W51.md', 'weekly/2026-W52.md'):
                (folder / name).write_text('> **BANNER**\n\n# Title\n\nintro\n\n## First\n\ntext\n', encoding='utf-8')
            tt.add_to_reports(Path(tmp))
            tt.add_to_reports(Path(tmp))  # a second run replaces it
            old, new, front = ((folder / n).read_text(encoding='utf-8')
                               for n in ('weekly/2026-W51.md', 'weekly/2026-W52.md', 'README.md'))
        self.assertNotIn(tt.HEADING, old)
        for text in (new, front):
            self.assertEqual(text.count(tt.HEADING), 1)
            self.assertLess(text.index('intro'), text.index(tt.HEADING))
            self.assertLess(text.index(tt.HEADING), text.index('## First'))
            self.assertTrue(text.endswith('## First\n\ntext\n'))


if __name__ == '__main__':
    unittest.main()
