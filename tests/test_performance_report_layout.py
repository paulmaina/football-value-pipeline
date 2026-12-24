"""football_performance_report.xlsx: sheets, the tracking start, both lists' figures, losses, weeks, breakdowns, reviews,
the private My Bets copy, the Technical sheet's release statuses from the live switches, and the reports check, on the
synthetic output root of tests/excel_fixtures.py."""
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock
import warnings
from zipfile import ZipFile

from offline_test_case import OfflineQuotePolicyTestCase
import excel_book as xb
import excel_fixtures as fx
from excel_fixtures import LATER, START, archive_research_run, post_release_root, snapshot
import performance_report_data as data
import performance_report_layout as layout
import performance_report_technical as technical
import schedule

try:
    import openpyxl
except ImportError:  # pragma: no cover - CI installs the dev requirements
    openpyxl = None

SHEETS = ['Dashboard', 'Schedule', 'Picks & Results', 'Losses', 'Weekly', 'Breakdowns', 'My Bets', 'Reviews', 'Technical',
          'Guide']
PICKS = ['Kickoff (EAT)', 'Match', 'League', 'On list', 'Bet', 'Line group', 'Lucky draw group', 'Master tier', 'Price',
         'Predicted no-loss', 'Score', 'Result', 'Return (units)', 'Raw CLV']
SLOPES = lambda n, home=None: {'graded_matches': n, 'domestic_used': 0, 'note': 'reported, not a trigger',
                                'slopes': {'CE3n': {'home': home, 'away': None}, 'CE': {'home': None, 'away': None}}}
# research_monitoring.ce3n_check's shape
CE3N = {'matches': 40, 'weeks': 2, 'ce3n_minus_ce_log_loss': 0.0012, 'standard_error': 0.001,
        'interval_95': [-0.001, 0.003], 'log_loss': {'CE': 0.6901, 'CE3n': 0.6913}, 'calibration': SLOPES(40, 0.93),
        'by_competition': {
            'UCL': {'matches': 24, 'weeks': 2, 'ce3n_minus_ce_log_loss': 0.0031, 'interval_95': [0.0004, 0.0060],
                    'standard_error': 0.0015, 'calibration': SLOPES(24, 0.88)},
            'UEL': {'matches': 16, 'weeks': 2, 'ce3n_minus_ce_log_loss': -0.0016, 'interval_95': [-0.004, 0.001],
                    'standard_error': 0.0013, 'calibration': SLOPES(16)}},
        'coverage': {'matches_scored': 40}, 'rule': 'Figures only until the season ends ...'}
# What the review writes before the first graded European match
CE3N_EMPTY = {**CE3N, 'matches': 0, 'weeks': 0, 'ce3n_minus_ce_log_loss': None, 'interval_95': None, 'log_loss': {},
              'standard_error': None, 'calibration': SLOPES(0), 'coverage': {},
              'by_competition': {c: {'matches': 0, 'weeks': 0, 'ce3n_minus_ce_log_loss': None, 'interval_95': None,
                                     'standard_error': None, 'calibration': SLOPES(0)} for c in ('UCL', 'UEL')}}
CE3N_SECTION = 'CE3n vs CE (research v6, UCL/UEL): figures'
V5_SECTION = 'Research v5 (domestic leagues)'


def table(book, sheet, header_row=4):
    cells = book['cells'][sheet]
    headers, c = [], 1
    while xb.address(header_row, c) in cells:
        headers.append(cells[xb.address(header_row, c)])
        c += 1
    rows, r = [], header_row + 1
    while cells.get(xb.address(r, 1)) not in (None, ''):
        rows.append({h: cells.get(xb.address(r, i)) for i, h in enumerate(headers, start=1)})
        r += 1
    return headers, rows


def row_of(book, sheet, text):
    """The first row whose first cell starts with `text`."""
    return min(int(a[1:]) for a, v in book['cells'][sheet].items() if re.fullmatch(r'A\d+', a) and str(v).startswith(text))


def table_under(book, sheet, title, count=None):
    """The table under a section heading; `count` rows when a note follows it directly."""
    headers, rows = table(book, sheet, row_of(book, sheet, title) + 1)
    return headers, rows[:count]


def sections(book, sheet='Technical'):
    """{section title: {first column: second column}} for the two-column tables of a sheet."""
    cells, out, current = book['cells'][sheet], {}, None
    last = max(int(''.join(ch for ch in a if ch.isdigit())) for a in cells)
    for r in range(1, last + 1):
        a, b = cells.get(f'A{r}'), cells.get(f'B{r}')
        if a is not None and b is None and not cells.get(f'C{r}'):
            current = a
            out.setdefault(current, {})
        elif current is not None and a is not None:
            out[current][a] = b
    return out


def panel_row(book):
    """The Dashboard row that names the two lists side by side, under the front page's four blocks."""
    cells = book['cells']['Dashboard']
    return next(r for r in range(1, 80) if (cells.get(f'A{r}'), cells.get(f'F{r}')) == ('Master', 'Lucky_Picks'))


def cards(book, left, below):
    """{caption: figure} of one list's eight cards; left 'A' (master) or 'F' (Lucky_Picks), 3 rows below the list names
    (since the start) or 9 (the last 7 days)."""
    cells, first, top = book['cells']['Dashboard'], ord(left), panel_row(book) + below
    return {cells[f'{chr(first + i % 4)}{top + 2 * (i // 4)}']: cells[f'{chr(first + i % 4)}{top + 1 + 2 * (i // 4)}']
            for i in range(8)}


def sheet_xml(path, book, sheet):
    with ZipFile(path) as z:
        return z.read(f"xl/worksheets/sheet{book['sheets'].index(sheet) + 1}.xml").decode('utf-8')


def parts(path, folder):
    with ZipFile(path) as z:
        return [z.read(n).decode('utf-8') for n in z.namelist() if n.startswith(folder)]


class ReportCase(OfflineQuotePolicyTestCase):
    ce3n = None
    released = True
    switches = {'master': 'previous', 'domestic': 'v5', 'european': 'v6'}
    few, judge = 30, 150
    dates = ()  # schedule.json's entries, never the repository's own

    def arrange(self):
        """Extra archived runs or files before the workbook is written."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = post_release_root(Path(self.tmp.name) / 'out', ce3n=self.ce3n, released=self.released)
        configs = Path(self.tmp.name) / 'configs'
        configs.mkdir()
        master, research = configs / 'master_shortlist_config.json', configs / 'research_config.json'
        if self.switches is not None:
            master.write_text(json.dumps({'live': self.switches['master']}), encoding='utf-8')
            research.write_text(json.dumps({'live': {k: self.switches[k] for k in ('domestic', 'european')}}),
                                encoding='utf-8')
        config = fx.workbook_config(configs / 'performance_workbook_config.json', judge=self.judge, few=self.few)
        fixed = configs / 'schedule.json'
        fixed.write_text(json.dumps({'entries': list(self.dates)}), encoding='utf-8')
        for module, name, path in ((data, 'MASTER_CONFIG', master), (data, 'RESEARCH_CONFIG', research), (data, 'CONFIG', config),
                                   (schedule, 'FILE', fixed)):
            patcher = mock.patch.object(module, name, path)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.arrange()
        self.metrics = json.loads((self.root / 'performance' / 'metrics.json').read_text(encoding='utf-8'))
        self.path = layout.write(self.root, self.root / 'readable' / layout.REPORT_NAME, self.metrics)
        self.book = xb.read_workbook(self.path)

    def named(self, name):
        return xb.named_value(self.book, name)

    def text(self, sheet):
        return ' | '.join(str(v) for v in self.book['cells'][sheet].values())


class LayoutTests(ReportCase):
    def test_sheets_in_order(self):
        self.assertEqual(self.book['sheets'], SHEETS)
        self.assertEqual(tuple(SHEETS), layout.SHEETS)

    def test_fresh_start_hides_earlier_picks_and_other_markets(self):
        self.assertEqual(data.tracking_start(self.root), xb.parse_utc(START))
        self.assertEqual(self.named('tracking_start'), 'Tracking started on Mon 16 Nov 2026 12:00 EAT. Earlier picks '
                                                       'are not shown here.')
        for sheet in SHEETS:
            for gone in ('Old FC', 'Lazio', 'Double Chance', 'X2'):
                self.assertNotIn(gone, self.text(sheet), sheet)
        for sheet in SHEETS[2:6]:
            self.assertIn('Tracking started on Mon 16 Nov 2026', self.book['cells'][sheet]['A2'], sheet)

    def test_dashboard_cards_side_by_side(self):
        master, lucky = cards(self.book, 'A', 3), cards(self.book, 'F', 3)
        cells, verdict = self.book['cells']['Dashboard'], panel_row(self.book) + 1
        self.assertEqual((master['Graded picks'], lucky['Graded picks']), (5, 3))
        self.assertEqual(master['Won / refunded / lost'], '2 / 1 / 2')
        self.assertEqual(lucky['Won / refunded / lost'], '2 / 0 / 1')
        self.assertAlmostEqual(master['No-loss rate'], 3 / 5)
        self.assertAlmostEqual(master['Predicted no-loss'], (.84 + .81 + .66 + .58 + .79) / 5)
        self.assertAlmostEqual(master['Units won or lost'], -1.17)
        self.assertAlmostEqual(master['Return per bet'], -1.17 / 5)
        self.assertAlmostEqual(lucky['Units won or lost'], -0.4)
        self.assertAlmostEqual(master['Raw CLV (4 picks)'], 0.012)
        self.assertAlmostEqual(lucky['Raw CLV (2 picks)'], 0.005)
        self.assertEqual((master['In a row now'], lucky['In a row now']), ('1 win', '1 win'))
        self.assertEqual(cells[f'A{verdict}'], 'Too early to judge (5 graded; needs about 150). 1 waiting for a result')
        self.assertEqual(cells[f'F{verdict}'], 'Too early to judge (3 graded; needs about 150)')
        self.assertEqual([self.named(f'{w}_graded') for w in data.LISTS], [5, 3])
        self.assertEqual([self.named(f'{w}_losses') for w in data.LISTS], [2, 1])

    def test_the_dashboard_opens_with_the_front_pages_four_blocks(self):
        import front_page
        at = [row_of(self.book, 'Dashboard', heading) for heading in front_page.HEADINGS]
        self.assertEqual(at, sorted(at))
        self.assertEqual((at[0], at[-1] < panel_row(self.book)), (5, True))
        # A review from before the alarms and the trebles says so and never shows an empty box.
        self.assertEqual(self.named('lost_picks'), 'No figures in this review.')
        self.assertEqual(self.named('firing'), 'Nothing.')
        self.assertIn('Not worked out in this review, so nothing is watching: Lost picks, master, ', self.text('Dashboard'))

    @unittest.skipIf(openpyxl is None, 'openpyxl is not installed')
    def test_the_figures_of_the_lost_and_treble_tables_are_centred(self):
        import front_page as fp
        import lost_pick_alarms as alarms
        from test_front_page import alarm
        summary_path = self.root / 'performance' / data.TRACKING / 'summary.json'
        summary = json.loads(summary_path.read_text(encoding='utf-8'))
        firing = {'picks': 100, 'lost': 30, 'predicted_lost': 18.0, 'fires_at': 28, 'value': 3.1}
        summary[alarms.KEY] = {'reviewed_at_utc': fx.CLOCK, 'alarms': {
            'master': alarm('Master', 100, 30, 200, on=firing), 'lucky': alarm('Lucky_Picks', 41, 6, 50)}}
        summary_path.write_text(json.dumps(summary), encoding='utf-8')
        layout.write(self.root, self.path, self.metrics)
        sheet = openpyxl.load_workbook(self.path)['Dashboard']
        cells = xb.read_workbook(self.path)
        for heading, columns, left in ((fp.LOST, fp.LOST_COLUMNS, {'List', 'Next check'}), (fp.TREBLES, fp.TREBLE_COLUMNS, set())):
            top = row_of(cells, 'Dashboard', heading) + 1
            names = {c.column: c.value for c in sheet[top] if c.value}
            self.assertEqual(list(names.values()), list(columns))
            rows = range(top + 1, top + 1 + (2 if heading == fp.LOST else 1))
            for row in rows:
                for column, caption in names.items():
                    cell = sheet.cell(row, column)
                    self.assertIsNotNone(cell.value, (row, caption))
                    self.assertEqual(cell.alignment.horizontal, 'left' if caption in left else 'center', (row, caption))

    def test_dashboard_last_7_days(self):
        master, lucky = cards(self.book, 'A', 9), cards(self.book, 'F', 9)
        self.assertEqual((master['Graded picks'], lucky['Graded picks']), (1, 1))
        self.assertAlmostEqual(master['Units won or lost'], 0.13)
        self.assertAlmostEqual(lucky['Units won or lost'], 0.40)
        self.assertAlmostEqual(master['Raw CLV (1 pick)'], -0.004)
        self.assertEqual(lucky['Raw CLV'], xb.MISSING)  # no closing price in the period

    def test_reviews_box(self):
        cells = self.book['cells']['Dashboard']
        top = row_of(self.book, 'Dashboard', 'Reviews:')
        rows = {cells.get(f'A{r}'): (cells.get(f'C{r}'), cells.get(f'F{r}')) for r in range(top + 1, top + 7)}
        self.assertEqual(rows['LUCKY PLUS-LINE'], ('80 of 400 master plus lines\n41 of 400 master other lines',
                                                   '10% there'))
        self.assertNotIn('LUCKY TIER', rows)  # figures in the weekly report only since 22 Dec 2026
        self.assertEqual(rows['HEADS-UP'], ('125 of 685 master picks', '18% there'))
        self.assertEqual(rows['CHAMPIONSHIP'], ('51 of 200 master picks\n2 of 12 weeks', '16% there'))

    def test_a_review_is_due_only_after_it_was_judged(self):
        import one_time_reviews as once
        path = self.root / 'performance' / 'price_edge_v27' / 'summary.json'
        summary = json.loads(path.read_text(encoding='utf-8'))
        found = summary['one_time_reviews']['reviews']
        found['championship'].update(counted=230, weeks=13)
        path.write_text(json.dumps(summary), encoding='utf-8')
        states = lambda: {r['flag']: (r['due'], r['judged']) for r in data.reviews(self.root)}
        self.assertEqual(states()['CHAMPIONSHIP'], (False, False))  # past its size, not judged by a review yet
        verdict = {'judged_at_utc': fx.CLOCK, 'counted': 200, 'weeks': 12, 'mean': .07, 'interval_95': [.01, .13],
                   'lost': 60, 'predicted_lost': 46.0, 'fired': True}
        found['championship']['verdict'] = verdict
        found['lucky_lines']['verdict'] = {**verdict, 'fired': False}
        path.write_text(json.dumps(summary), encoding='utf-8')
        self.assertEqual(states(), {'CHAMPIONSHIP': (True, True), 'LUCKY PLUS-LINE': (True, True),
                                    'HEADS-UP': (False, False)})
        found['championship']['live'] = False  # Paul switched it off
        summary['one_time_reviews']['reviewed_at_utc'] = '2027-06-01T00:00:00+00:00'  # past the four weeks
        path.write_text(json.dumps(summary), encoding='utf-8')
        self.assertEqual(states(), {'CHAMPIONSHIP': (False, True), 'LUCKY PLUS-LINE': (False, True),
                                    'HEADS-UP': (False, False)})
        self.assertEqual(once.DUE_DAYS, 28)

    def test_picks_newest_first_one_row_per_bet(self):
        headers, rows = table(self.book, 'Picks & Results')
        del rows[-2:]  # the notes under the table
        self.assertEqual(headers, PICKS)
        self.assertEqual([r['Match'] for r in rows],
                         ['Utrecht v NEC', 'Sevilla v Betis', 'Rennes v Lille', 'Freiburg v Union Berlin',
                          'Genoa v AC Milan', 'Genoa v AC Milan', 'Villarreal v Getafe', 'Arsenal v Chelsea'])
        kickoffs = [r['Kickoff (EAT)'] for r in rows]
        self.assertEqual(kickoffs, sorted(kickoffs, reverse=True))
        arsenal = rows[-1]
        self.assertEqual([arsenal[h] for h in ('On list', 'Bet', 'Line group', 'Lucky draw group', 'Master tier', 'Score',
                                               'Result')],
                         ['Master + Lucky_Picks', 'Arsenal AH 0', 'other', 'Tier 1 other', 'safe', '2-1', 'Won'])
        self.assertAlmostEqual(arsenal['Raw CLV'], 0.02)
        self.assertAlmostEqual(arsenal['Kickoff (EAT)'], xb.excel_time(fx.ARSENAL[0]))
        utrecht, sevilla = rows[0], rows[1]
        self.assertEqual([utrecht[h] for h in ('Score', 'Result', 'Return (units)', 'Raw CLV', 'Lucky draw group')],
                         ['no result yet', 'Not graded yet', 'not graded yet', 'not graded yet', 'not in Lucky_Picks'])
        self.assertEqual((sevilla['Bet'], sevilla['Master tier'], sevilla['Raw CLV']),
                         ('Sevilla +0.50', 'not in the master', 'no closing price'))
        genoa = [r for r in rows if r['Match'] == 'Genoa v AC Milan']  # the same bet at two prices: a row each
        self.assertEqual({(r['On list'], r['Price']) for r in genoa}, {('Master', 1.30), ('Lucky_Picks', 1.32)})
        self.assertEqual({r['Raw CLV'] for r in genoa}, {'in totals only'})  # its match is not in the per-pick file

    def test_a_lucky_pick_keeps_the_master_tier_of_the_run_it_was_drawn_from(self):
        """Gap 10 of the trigger review: "not in the master" for a pick drawn from the master misled."""
        import csv
        path = self.root / 'performance' / data.TRACKING / 'lucky_picks_picks.csv'
        with path.open(encoding='utf-8', newline='') as handle:
            rows = list(csv.DictReader(handle))
        for row in rows:
            row['new_master_rank'], row['new_master_tier'] = ('', '') if row['home_team'] == 'Sevilla' else ('4', 'safe fill')
        with path.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        layout.write(self.root, self.path, self.metrics)
        book = xb.read_workbook(self.path)
        _, shown = table(book, 'Picks & Results')
        tiers = {(r['Match'], r['On list']): r['Master tier'] for r in shown[:-2]}
        self.assertEqual(tiers['Genoa v AC Milan', 'Lucky_Picks'], 'safe fill, earlier run')  # the master bet another price later
        self.assertNotIn('earlier run', tiers['Genoa v AC Milan', 'Master'])
        self.assertEqual(tiers['Arsenal v Chelsea', 'Master + Lucky_Picks'], 'safe')  # the master's own, from its own row
        self.assertEqual(tiers['Sevilla v Betis', 'Lucky_Picks'], 'not in the master')  # no master rank in its run
        self.assertIn('"earlier run": this Lucky pick was in the master of the run it was drawn from.', str(shown[-1]))

    def test_losses_with_reasons_and_summary(self):
        headers, rows = table(self.book, 'Losses', 5)
        self.assertEqual(headers, ['Reason', 'Master: plus lines', 'Master: other lines', 'Master: all',
                                   'Lucky_Picks: plus lines', 'Lucky_Picks: other lines', 'Lucky_Picks: all'])
        counts = {r['Reason']: [r[h] for h in headers[1:]] for r in rows}
        self.assertEqual(counts['blowout (opponent won by 2+)'], [1, 0, 1, 1, 0, 1])
        self.assertEqual(counts['draw on a minus line'], [0, 1, 1, 0, 0, 0])
        self.assertEqual(counts['All losses'], [1, 1, 2, 1, 0, 1])
        self.assertNotIn('score not recorded', counts)
        _, rows = table_under(self.book, 'Losses', 'The picks, newest first')
        shown = [(r['Match'], r['Result'], r['Goal margin'], r['Why it lost'], r['On list']) for r in rows]
        self.assertEqual(sorted(shown[:2]), [
            ('Genoa v AC Milan', 'Lost', -2, 'blowout (opponent won by 2+)', 'Lucky_Picks'),
            ('Genoa v AC Milan', 'Lost', -2, 'blowout (opponent won by 2+)', 'Master')])
        self.assertEqual(shown[2:], [('Villarreal v Getafe', 'Half lost', 0, 'draw on a minus line', 'Master')])

    def test_weekly_rows_and_charts(self):
        _, rows = table(self.book, 'Weekly')
        self.assertEqual([r['Week'] for r in rows], ['2026-W47', '2026-W48'])
        first, last = rows
        self.assertEqual(first['Master: won / refunded / lost'], '1 / 1 / 2')
        self.assertAlmostEqual(first['Master: units'], -1.30)
        self.assertAlmostEqual(first['Lucky_Picks: units'], -0.80)
        self.assertAlmostEqual(last['Master: running total'], -1.17)
        self.assertAlmostEqual(last['Lucky_Picks: running total'], -0.40)
        self.assertAlmostEqual(last['Lucky_Picks: return per bet'], 0.40)
        self.assertEqual(len(parts(self.path, 'xl/charts/chart')), 2)

    def test_breakdowns_under_30_are_greyed_and_not_judged(self):
        titles = ['By line group', 'By exact line', 'By price', 'By league', 'By Lucky draw group', 'By master tier',
                  'By Heads-up']
        found = [v for a, v in self.book['cells']['Breakdowns'].items() if a.startswith('A') and v in titles]
        self.assertEqual(found, titles)
        plus, other = table_under(self.book, 'Breakdowns', 'By line group')[1]
        self.assertEqual((plus['Line group'], other['Line group']), ('plus', 'other'))
        self.assertEqual((plus['Master: graded'], other['Master: graded']), (3, 2))
        self.assertAlmostEqual(plus['Master: lost'], 1 / 3)
        self.assertAlmostEqual(plus['Master: predicted lost'], 1 - (.66 + .58 + .79) / 3)
        self.assertAlmostEqual(plus['Master: return per bet'], (-1 + 0 + .13) / 3)
        for title in titles:
            headers, rows = table_under(self.book, 'Breakdowns', title)
            for row in rows:
                for header in headers:
                    if header.endswith('range'):
                        self.assertEqual(row[header], layout.TOO_FEW, (title, row))
        xml = sheet_xml(self.path, self.book, 'Breakdowns')
        self.assertIn('AND(ISNUMBER($B6),$B6&lt;30)', xml)  # the rule that greys a row's master half
        self.assertIn('AND(ISNUMBER($H6),$H6&lt;30)', xml)  # and its Lucky_Picks half

    def test_breakdown_groups(self):
        groups = lambda title: [next(iter(r.values())) for r in table_under(self.book, 'Breakdowns', title)[1]]
        self.assertEqual(groups('By exact line'), ['-0.25', '0', '+0.50', '+1.00', '+1.25'])
        self.assertEqual(groups('By price'), ['1.20 to 1.35', '1.35 to 1.50', '1.50 to 1.75', '1.75 to 2.00'])
        self.assertEqual(groups('By Lucky draw group'), list(layout.DRAW_GROUPS))
        self.assertEqual(groups('By master tier'), ['safe', 'fill', 'risky fill'])
        _, rows = table_under(self.book, 'Breakdowns', 'By Heads-up')
        self.assertEqual({r['Heads-up']: r['Master: graded'] for r in rows},
                         {'in favour': 1, 'against': 1, 'mixed': 1, 'nothing either way': 1, 'not recorded': 1})

    def test_no_internal_names_on_the_front_sheets_or_guide(self):
        internal = re.compile(r'\bv\d+(\.\d+)?\b|\bC6|\bCE3n|\bA2\b|D_pow2|-live-|_config', re.I)
        for sheet in SHEETS:
            if sheet != 'Technical':
                self.assertIsNone(internal.search(self.text(sheet)), sheet)

    def test_the_reviews_sheet_lists_every_trigger(self):
        import trigger_table as tt
        headers, rows = table(self.book, 'Reviews')
        self.assertEqual(headers, list(tt.COLUMNS))
        # this fixture's research review predates the European check's own figures (23 Dec 2026), so that row is left out
        self.assertEqual([r['Trigger'] for r in rows], [t.name for t in tt.TRIGGERS if t.name != 'European matches checked'])
        self.assertTrue(self.named('triggers_firing').startswith(('Firing or due now:', 'Nothing is firing')))

    def test_guide_explains_the_words_used(self):
        words = {r['Word'] for r in table(self.book, 'Guide')[1]}
        self.assertLessEqual({'No-loss', 'Plus line', 'AH 0', 'Refund', 'CLV', 'Draw group', 'Too few to judge'}, words)

    def test_no_silent_blank_in_any_table(self):
        tables = parts(self.path, 'xl/tables/')
        self.assertGreater(len(tables), 15)
        clean = lambda s: re.sub('[^A-Za-z0-9_]', '_', s).strip('_')
        for xml in tables:
            ref = re.search(r'ref="([A-Z]+)(\d+):([A-Z]+)(\d+)"', xml)
            name = re.search(r'name="([^"]+)"', xml).group(1)
            sheet = next(s for s in self.book['sheets'] if f'T_{clean(s)}' in name)
            cells = self.book['cells'][sheet]
            columns = [xb.column_letter(i) for i in range(1, 30)]
            for r in range(int(ref.group(2)), int(ref.group(4)) + 1):
                for c in columns[columns.index(ref.group(1)):columns.index(ref.group(3)) + 1]:
                    self.assertNotIn(cells.get(f'{c}{r}'), (None, ''), f'{sheet}!{c}{r}')

    def test_only_the_lists_to_search_have_filters(self):
        filtered = sorted(re.search(r' name="([^"]+)"', t).group(1) for t in parts(self.path, 'xl/tables/')
                          if '<autoFilter' in t)
        self.assertEqual([name.split('_')[1] for name in filtered], ['Losses', 'Picks', 'Technical'])

    def test_technical_sheet_holds_calibration_closing_prices_and_data_health(self):
        _, rows = table_under(self.book, 'Technical', 'Calibration:', len(technical.BANDS))
        band = next(r for r in rows if r['Predicted no-loss band'] == '80%–85%')
        self.assertEqual((band['Master: graded'], band['Lucky_Picks: graded']), (2, 1))
        self.assertAlmostEqual(band['Master: actual'], 0.5)
        self.assertIn('small sample (under 30)', band['Reading'])
        _, rows = table_under(self.book, 'Technical', 'Closing-line value:', 4)
        self.assertAlmostEqual(rows[0]['Raw CLV'], 0.012)
        self.assertAlmostEqual(rows[0]['Margin-free CLV'], -0.008)
        self.assertIn('No candidate CLV report yet', self.text('Technical'))
        health = sections(self.book)['Data health']
        self.assertTrue(health['Odds API credits left'].startswith('17712\n'))
        self.assertTrue(health['Last run that produced forecasts'].startswith('Mon 16 Nov 2026 12:00 EAT'))
        self.assertTrue(health['Last forecast generated'].startswith('Sat 21 Nov 2026 12:00 EAT'))
        self.assertTrue(health['Last report validation'].startswith('VERIFIED_WITH_WARNINGS'))
        self.assertEqual(sections(self.book)['Warnings'].get('Last report validation'), 'UEL: example warning')


class EnoughPicksTests(ReportCase):
    few, judge = 2, 5

    def test_ranges_and_a_verdict_once_there_are_enough_picks(self):
        _, rows = table_under(self.book, 'Breakdowns', 'By line group')
        low, high = data.share_range(1, 3)
        self.assertEqual(rows[0]['Master: lost range'], f'{low:.1%} to {high:.1%}')
        self.assertRegex(rows[0]['Master: return range'], r'^-\d+\.\d% to \+\d+\.\d%$')
        self.assertEqual(rows[1]['Lucky_Picks: lost range'], layout.TOO_FEW)  # one graded pick
        cells, verdict = self.book['cells']['Dashboard'], panel_row(self.book) + 1
        self.assertTrue(cells[f'A{verdict}'].startswith('No clear profit or loss yet: -23.4% per bet over 5 graded picks; '
                                                        'likely between '), cells[f'A{verdict}'])
        self.assertTrue(cells[f'F{verdict}'].startswith('Too early to judge (3 graded; needs about 5)'))


class EmptyLossesTests(ReportCase):
    def arrange(self):
        fx.write_picks(self.root, 'master', [p for p in fx.MASTER_PICKS if p[7] == 'WON'])
        fx.write_picks(self.root, 'lucky', [p for p in fx.LUCKY_PICKS if p[7] == 'WON'])

    def test_no_loss_yet(self):
        _, rows = table(self.book, 'Losses', 5)
        self.assertEqual([r['Master: all'] for r in rows], [0] * len(rows))
        self.assertEqual(rows[-1]['Reason'], 'All losses')
        _, rows = table_under(self.book, 'Losses', 'The picks, newest first')
        self.assertEqual(rows[0]['Match'], 'No losses yet since Mon 16 Nov 2026 12:00 EAT')
        self.assertEqual((self.named('master_losses'), self.named('lucky_losses')), (0, 0))
        import workflow_checks
        workflow_checks.report_workbook_check(self.root, self.path)


class NotStartedTests(ReportCase):
    released = False

    def test_before_the_first_run_nothing_is_shown_and_the_reason_is_given(self):
        self.assertIsNone(data.tracking_start(self.root))
        self.assertEqual(self.named('tracking_start'),
                         'Tracking has not started yet. It begins with the first forecast run made after Sun 15 Nov 2026 '
                         '03:00 EAT. Earlier picks are not shown here.')
        for left in 'AF':
            figures = cards(self.book, left, 3)
            self.assertEqual((figures['Graded picks'], figures['Won / refunded / lost'], figures['In a row now']),
                             (0, '0 / 0 / 0', 'none yet'))
            for caption in ('No-loss rate', 'Predicted no-loss', 'Units won or lost', 'Return per bet', 'Raw CLV'):
                self.assertEqual(figures[caption], xb.MISSING)
        self.assertEqual(self.book['cells']['Dashboard'][f'A{panel_row(self.book) + 1}'],
                         'Nothing to judge yet (no graded picks; needs about 150)')
        self.assertEqual(table(self.book, 'Picks & Results')[1][0]['Kickoff (EAT)'],
                         'No picks yet: tracking has not started')
        self.assertEqual(table(self.book, 'Weekly')[1][0]['Week'], 'No graded weeks yet: tracking has not started')
        self.assertIn('No losses yet: tracking has not started', self.text('Losses'))
        self.assertIn('The charts appear with the first graded week.', self.text('Weekly'))
        self.assertEqual(parts(self.path, 'xl/charts/chart'), [])
        self.assertNotIn('Arsenal v Chelsea', self.text('Picks & Results'))
        import workflow_checks
        workflow_checks.report_workbook_check(self.root, self.path)


def placed(bet_id, fixture, odds, stake, **changes):
    kickoff, league, home, away, market = fixture
    return {'bet_id': bet_id, 'placed_at_utc': '2026-11-17T12:00:00+00:00', 'kickoff_utc': kickoff, 'league': league,
            'home_team': home, 'away_team': away, 'market': market, 'bookmaker': 'Pinnacle', 'currency': 'KES',
            'offered_decimal_odds': odds, 'stake': stake, 'per_stake_cost': 0, **changes}


class MyBetsTests(ReportCase):
    def ledger(self, rows):
        import bet_ledger
        bet_ledger.write(self.root / bet_ledger.INPUT, bet_ledger.validate(rows))

    def grades(self, rows):
        columns = ['bet_id', 'market', 'stake', 'offered_decimal_odds', 'final_score', 'result_status', 'cash_profit']
        fx._write_csv(self.root / '.football_bets' / 'graded_bets.csv', columns, rows)

    def private(self):
        path = layout.write_private(self.root, self.metrics)
        self.assertEqual(path, self.root / '.football_bets' / layout.REPORT_NAME)
        return xb.read_workbook(path)

    def test_without_a_ledger_the_sheet_explains_how_to_record_bets(self):
        self.assertIn('python bet_ledger.py lucky --stake 100 --odds 1.90', self.text('My Bets'))
        self.assertIn('python bet_ledger.py init', self.text('My Bets'))
        self.assertFalse((self.root / '.football_bets').exists())

    def test_the_private_copy_holds_the_bets_and_the_published_one_never(self):
        other = (*fx.SEVILLA[:4], 'Asian Handicap Home +0.25')
        lone = ('2026-11-19T19:00:00+00:00', 'La Liga', 'Elche', 'Girona', 'Home win')
        self.ledger([placed('b1', fx.ARSENAL, 1.2, 500), placed('b2', fx.GENOA, 1.3, 1000),
                     placed('b3', other, 1.3, 200), placed('b4', lone, 2.5, 10, currency='USD')])
        self.grades([['b1', fx.ARSENAL[4], 500, 1.2, '2-1', 'WON', 100],
                     ['b2', fx.GENOA[4], 1000, 1.3, '2-0', 'LOST', -1000]])
        path = layout.write(self.root, self.path, self.metrics)  # the review writes both
        self.assertEqual(xb.read_workbook(path)['cells'], self.book['cells'])
        book = xb.read_workbook(data.private_copy(self.root, layout.REPORT_NAME))
        _, totals = table_under(book, 'My Bets', 'Single bets: totals')
        self.assertEqual([list(r.values()) for r in totals], [
            ['KES', 3, 2, 1500, -900, -0.6], ['USD', 1, 0, 0, 'none settled', 'none settled']])
        _, rows = table_under(book, 'My Bets', 'Single bets, newest first')
        self.assertEqual([r['Match'] for r in rows],
                         ['Sevilla v Betis', 'Elche v Girona', 'Genoa v AC Milan', 'Arsenal v Chelsea'])
        self.assertEqual([r['Running balance'] for r in rows], [-900, 0, -900, 100])
        self.assertEqual([r['Recommended by'] for r in rows],
                         ['Lucky_Picks (another bet)', 'not on either list', 'Master + Lucky_Picks',
                          'Master + Lucky_Picks'])
        self.assertEqual((rows[0]['Bet'], rows[0]['Recommended bet'], rows[0]['Recommended price']),
                         ('Sevilla +0.25', 'Sevilla +0.50', 1.40))
        self.assertEqual((rows[2]['Result'], rows[2]['Profit or loss'], rows[2]['Return']), ('Lost', -1000, -1))
        self.assertEqual((rows[0]['Result'], rows[0]['Profit or loss']), ('Not graded yet', 'not settled'))

    def test_the_check_refuses_a_published_workbook_with_bets(self):
        import workflow_checks
        self.ledger([placed('b1', fx.ARSENAL, 1.2, 500)])
        path = layout.write_private(self.root, self.metrics)
        with self.assertRaisesRegex(ValueError, 'must not hold placed bets'):
            workflow_checks.report_workbook_check(self.root, path)

    def test_an_empty_or_invalid_ledger_says_so(self):
        self.ledger([])
        self.assertIn('no bets recorded yet', ' '.join(map(str, self.private()['cells']['My Bets'].values())))
        self.ledger([placed('b1', fx.ARSENAL, 1.2, 500)])
        file = self.root / '.football_bets' / 'placed_bets.csv'
        file.write_text(file.read_text(encoding='utf-8').replace('500', '-5'), encoding='utf-8')
        self.assertIn("Your bet list can't be read", self.private()['cells']['My Bets']['A4'])

    def test_a_bet_before_the_start_says_so(self):
        self.ledger([placed('b1', fx.OLD_FC, 1.25, 100, placed_at_utc='2026-11-08T13:00:00+00:00')])
        _, rows = table_under(self.private(), 'My Bets', 'Single bets, newest first')
        self.assertEqual(rows[0]['Recommended by'], 'placed before tracking started')

    def test_a_private_copy_open_in_excel_never_stops_the_review(self):
        self.ledger([placed('b1', fx.ARSENAL, 1.2, 500)])
        with mock.patch.object(layout, 'write_private', side_effect=PermissionError('close it in Excel')), \
                self.assertWarnsRegex(UserWarning, 'close it in Excel'):
            self.assertEqual(layout.write(self.root, self.path, self.metrics), self.path)

    def test_the_command_grades_the_ledger_and_writes_only_the_private_copy(self):
        import performance_excel
        self.assertIsNone(performance_excel.write_my_bets(self.root))
        with mock.patch('sys.stderr'), self.assertRaises(SystemExit):
            performance_excel.main(['--root', str(self.root), '--my-bets'])
        before = self.path.read_bytes()
        self.ledger([placed('b1', fx.ARSENAL, 1.2, 500)])
        with mock.patch('builtins.print') as shown, \
                mock.patch('performance_tracking.now_utc', return_value=xb.parse_utc(fx.CLOCK)):
            self.assertEqual(performance_excel.main(['--root', str(self.root), '--my-bets']), 0)
        self.assertEqual(shown.call_args.args[0], data.private_copy(self.root, layout.REPORT_NAME))
        self.assertTrue((self.root / '.football_bets' / 'graded_bets.csv').exists())
        self.assertEqual(self.path.read_bytes(), before)


class FigureTests(unittest.TestCase):
    """performance_report_data's small calculations."""

    def test_loss_reasons(self):
        why = lambda score, side: data.loss_reason(data.goal_margin({'score': score, 'side': side}))
        self.assertEqual(why('0-2', 'home'), 'blowout (opponent won by 2+)')
        self.assertEqual(why('1-0', 'away'), 'narrow defeat (lost by 1)')
        self.assertEqual(why('1-1', 'home'), 'draw on a minus line')
        self.assertEqual(why('2-1', 'home'), 'won by too little for the minus line')
        self.assertEqual(why(None, 'home'), 'score not recorded')

    def test_current_run_passes_over_refunds(self):
        rows = lambda *states: [{'status': s, 'profit': None if s == 'PENDING' else 0.0} for s in states]
        self.assertEqual(data.current_run(rows('LOST', 'WON', 'REFUNDED', 'HALF_WON', 'PENDING')), '2 wins')
        self.assertEqual(data.current_run(rows('WON', 'LOST')), '1 loss')
        self.assertEqual(data.current_run(rows('HALF_LOST', 'LOST')), '2 losses')
        self.assertEqual(data.current_run(rows('REFUNDED')), 'none yet')

    def test_verdicts(self):
        def st(profits):
            return data.stats([{'profit': p, 'status': 'WON' if p > 0 else 'LOST', 'p_no_loss': .8} for p in profits])
        self.assertEqual(data.verdict(st([.3] * 34), 150), ('Too early to judge (34 graded; needs about 150)', 'info'))
        self.assertTrue(data.verdict(st([.3] * 9 + [-1]), 10)[0].startswith('No clear profit or loss yet: +17.0% per bet'))
        good, look = data.verdict(st([.3] * 190 + [-1] * 10), 150)
        self.assertTrue(good.startswith('Making money so far: +23.5% per bet over 200 graded picks'))
        self.assertEqual(look, 'good')
        self.assertEqual(data.verdict(st([.3, -1] * 100), 150)[1], 'bad')

    def test_ranges(self):
        low, high = data.share_range(2, 10)  # Wilson
        self.assertAlmostEqual(low, 0.0566822, 5)
        self.assertAlmostEqual(high, 0.5098375, 5)
        self.assertIsNone(data.share_range(0, 0))
        self.assertIsNone(data.mean_range([1.0]))
        self.assertEqual(data.mean_range([.5, .5]), (.5, .5))

    def test_odds_bands_cover_their_edges(self):
        self.assertEqual([layout.odds_band(p) for p in (1.2, 1.349, 1.35, 1.5, 1.75, 2.0, 2.01, None)],
                         ['1.20 to 1.35', '1.20 to 1.35', '1.35 to 1.50', '1.50 to 1.75', '1.75 to 2.00', '1.75 to 2.00',
                          'other prices', 'other prices'])

    def test_line_groups_are_lucky_picks_own(self):
        import lucky_picks
        self.assertEqual((data.PLUS, data.OTHER), (lucky_picks.PLUS, lucky_picks.OTHER))
        groups = [lucky_picks.draw_group(tier, line) for tier in lucky_picks.TIERS for line in (data.PLUS, data.OTHER)]
        self.assertEqual(sorted(groups), sorted(layout.DRAW_GROUPS))

    def test_settings_are_checked_and_the_repository_file_is_valid(self):
        self.assertEqual((data.settings()['judge'], data.settings()['few']), (150, 30))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            self.assertIsNone(data.settings(fx.workbook_config(path, since=None))['from'])
            for bad in ({'since': '2026-12-16T21:00:00'}, {'few': 0}, {'judge': True}):
                with self.assertRaises(ValueError):
                    data.settings(fx.workbook_config(path, **bad))


class ClosingTagTests(ReportCase):
    def test_only_the_picks_shown_join_the_workbooks_totals(self):
        import pandas as pd
        tracking = self.root / 'performance' / 'price_edge_v27'
        master = pd.read_csv(tracking / 'master_shortlist_picks.csv')
        master['clv_group'] = pd.Series([('its own group',)] + [None] * (len(master) - 1), dtype=object)
        lucky = pd.read_csv(tracking / 'lucky_picks_picks.csv').assign(clv_group=None)
        tagged_lucky, tagged = data.tag_closing_groups(self.root, xb.parse_utc(fx.CLOCK), lucky, master)
        self.assertEqual(tagged.clv_group[0], ('its own group',))  # before the start
        start, week = 'workbook master: since start', 'workbook master: last 7 days'
        self.assertEqual(tagged.clv_group[1], (start,))
        self.assertIsNone(tagged.clv_group[4])  # the double-chance pick
        self.assertEqual([tagged.clv_group[i] for i in (6, 7)], [(start, week)] * 2)
        self.assertEqual(tagged_lucky.clv_group[3], ('workbook lucky: since start', 'workbook lucky: last 7 days'))
        self.assertIsNone(master.clv_group[1])  # the review's own frame is unchanged
        with mock.patch.object(data, 'tracking_start', return_value=None):
            self.assertIs(data.tag_closing_groups(self.root, None, lucky, master)[1], master)


MASTER_SECTION = 'New master vs old master: rollback rule'


class OneMasterTests(ReportCase):
    def test_one_master_and_the_research_statuses(self):
        monitoring = sections(self.book)
        self.assertNotIn(MASTER_SECTION, monitoring)
        self.assertTrue(self.named('master_rollback_status').startswith(
            'Live (previous master on Asian handicap lines only, the only master list; no shadow)'))
        self.assertEqual(monitoring['Master shortlist']['Release switch'], 'master_shortlist_config.json live = "previous"')
        research = monitoring[V5_SECTION]
        self.assertEqual(research['Status'], 'Live (research v5: C6, C6S2 and A2 together)')
        self.assertEqual(research['Release switch'], 'research_config.json live.domestic = "v5"')
        self.assertIn('judged once, on the Reviews sheet', research['Its review'])
        self.assertEqual(self.named('research_v5_status'), research['Status'])

    def test_v6_live_without_its_monitoring_entry_says_why_there_are_no_figures(self):
        ce3n = sections(self.book)[CE3N_SECTION]
        self.assertEqual(ce3n['Status'], 'Live (research v6)')
        self.assertEqual(ce3n['Why no figures'], 'performance/research_v5_monitoring.json has no "ce3n" entry yet')
        self.assertEqual(ce3n['Release switch'], 'research_config.json live.european = "v6"')
        self.assertEqual(self.named('ce3n_status'), 'Live (research v6)')


class TwoMastersTests(ReportCase):
    """The dormant comparison, should `live` go back to "new"."""
    switches = {'master': 'new', 'domestic': 'v5', 'european': 'v6'}

    def test_the_rollback_rule_is_shown(self):
        master = sections(self.book)[MASTER_SECTION]
        self.assertEqual(master['Status'], 'Live (new master) - Waiting: new master 6 of 150 graded matches · 2 of 3 '
                                           'weeks; old master 64 of 150 graded matches · weeks met (3)')
        self.assertEqual(master['Live list'], technical.MASTER_NAMES['new'])
        self.assertEqual(master['Old master graded matches / weeks'], '64 / 3')
        self.assertEqual(self.named('master_rollback_status'), master['Status'])


class CE3nNoGradedMatchesTests(ReportCase):
    ce3n = CE3N_EMPTY

    def test_v6_live_with_no_graded_european_match_yet(self):
        ce3n = sections(self.book)[CE3N_SECTION]
        self.assertEqual(ce3n['Status'], 'Live (research v6)')
        self.assertEqual(ce3n['Graded matches / weeks (UCL and UEL pooled)'], '0 / 0')
        self.assertEqual(ce3n['CE3n − CE research log loss (AH all lines)'], 'not computed yet')
        self.assertEqual(ce3n['UCL'], '0 graded matches over 0 weeks; CE3n − CE not computed yet; 95% interval '
                                      'not computed yet; calibration CE: not computed yet; CE3n: not computed yet '
                                      '(0 graded matches; reported, not a trigger)')
        self.assertTrue(self.named('ucl_live_check_status').startswith('not assessed yet'))


class CE3nTests(ReportCase):
    ce3n = CE3N

    def test_ce3n_section_fills_in_from_its_figures(self):
        ce3n = sections(self.book)[CE3N_SECTION]
        self.assertEqual(ce3n['Status'], 'Live (research v6)')  # figures only: judged once, after the season
        self.assertIn('judged once, on the Reviews sheet', ce3n['Its review'])
        self.assertEqual(ce3n['Graded matches / weeks (UCL and UEL pooled)'], '40 / 2')
        self.assertEqual(ce3n['CE3n − CE research log loss (AH all lines)'], '+0.00120')
        self.assertEqual(ce3n['95% interval (weeks resampled)'], '-0.00100 to +0.00300')
        self.assertEqual(ce3n['Mean log loss'], 'CE 0.69010, CE3n 0.69130')
        self.assertTrue(ce3n['Calibration slopes (1 = calibrated)'].startswith('CE: not computed yet; CE3n: home 0.93'))
        self.assertTrue(ce3n['UCL'].startswith('24 graded matches over 2 weeks; CE3n − CE +0.00310'))
        self.assertFalse([v for v in self.book['cells']['Technical'].values() if 'COMPETITION WARNING' in str(v)])
        self.assertTrue(ce3n['UEL'].startswith('16 graded matches over 2 weeks; CE3n − CE -0.00160'))


class MonitoringFileMissingTests(ReportCase):
    def arrange(self):
        (self.root / 'performance' / 'research_v5_monitoring.json').unlink()

    def test_the_statuses_come_from_the_switches_and_the_figures_say_why(self):
        self.assertEqual(self.named('ce3n_status'), 'Live (research v6)')
        self.assertEqual(self.named('research_v5_status'), 'Live (research v5: C6, C6S2 and A2 together)')
        self.assertEqual(sections(self.book)[CE3N_SECTION]['Why no figures'],
                         'the review has not written performance/research_v5_monitoring.json yet')


V6_RUN, V4_RUN = '2026-11-18T09:00:00+00:00', '2026-11-25T09:00:00+00:00'


class V6RolledBackTests(ReportCase):
    ce3n = CE3N
    switches = {'master': 'previous', 'domestic': 'v5', 'european': 'v4'}

    def arrange(self):
        archive_research_run(self.root, 'r1', V6_RUN, european='team-form-research-v6', domestic='team-form-research-v5')
        archive_research_run(self.root, 'r2', V4_RUN, european='team-form-research-v4', domestic='team-form-research-v5')

    def test_rolled_back_to_ce_on_the_first_run_after_the_switch(self):
        status = 'Rolled back to CE (research v4) on Wed 25 Nov 2026 12:00 EAT (first forecast run after the switch)'
        self.assertEqual(self.named('ce3n_status'), status)
        ce3n = sections(self.book)[CE3N_SECTION]
        self.assertEqual(ce3n['Release switch'], 'research_config.json live.european = "v4"')
        self.assertEqual(ce3n['Graded matches / weeks (UCL and UEL pooled)'], '40 / 2')  # figures still shown
        self.assertTrue(self.named('research_v5_status').startswith('Live (research v5: C6, C6S2 and A2 together)'))


class V6RolledBackNoRunSinceTests(ReportCase):
    switches = {'master': 'previous', 'domestic': 'v5', 'european': 'v4'}

    def arrange(self):
        archive_research_run(self.root, 'r1', V6_RUN, european='team-form-research-v6', domestic='team-form-research-v5')

    def test_date_not_known_without_a_run_since(self):
        self.assertEqual(self.named('ce3n_status'), 'Rolled back to CE (research v4) (date not known: no archived '
                                                    'forecast run since the switch)')


class V5RolledBackTests(ReportCase):
    switches = {'master': 'previous', 'domestic': 'v4', 'european': 'v6'}

    def arrange(self):
        archive_research_run(self.root, 'r1', V6_RUN, european='team-form-research-v6', domestic='team-form-research-v5')
        # a run with no domestic forecast doesn't count as the switch
        archive_research_run(self.root, 'r2', LATER, european='team-form-research-v6', domestic=None)
        archive_research_run(self.root, 'r3', V4_RUN, european='team-form-research-v6', domestic='team-form-research-v4')

    def test_rolled_back_to_v4_on_the_first_domestic_run_after_the_switch(self):
        self.assertEqual(self.named('research_v5_status'), 'Rolled back to research v4 on Wed 25 Nov 2026 12:00 EAT '
                                                           '(first forecast run after the switch)')
        self.assertEqual(self.named('ce3n_status'), 'Live (research v6)')


class MasterRolledBackTests(ReportCase):
    switches = {'master': 'old', 'domestic': 'v5', 'european': 'v6'}

    def arrange(self):
        snapshot(self.root, 'dddddddddddddddd', V4_RUN, 'master-profit-15-pinnacle-markets-v9')

    def test_rolled_back_to_the_old_master_and_relabelled(self):
        master = sections(self.book)[MASTER_SECTION]
        self.assertEqual(master['Status'], 'Rolled back to the old master on Wed 25 Nov 2026 12:00 EAT (first forecast '
                                           'run after the switch)')
        self.assertTrue(master['Live list'].startswith(technical.MASTER_NAMES['old'] + ' (the last review ran with the '
                                                       'new master live'), master['Live list'])
        self.assertEqual(data.graded_file(self.root, 'master').name, 'master_shortlist_old_picks.csv')
        self.assertEqual(self.named('master_graded'), 1)  # its own graded picks
        self.assertEqual(self.named('master_rollback_status'), master['Status'])


class SwitchUnreadableTests(ReportCase):
    switches = None

    def test_unreadable_switches_say_so(self):
        self.assertEqual(self.named('ce3n_status'), 'Release status unknown: research_config.json live.european could '
                                                    'not be read (FileNotFoundError)')
        self.assertTrue(self.named('master_rollback_status').startswith('Release status unknown: '
                                                                        'master_shortlist_config.json live'))
        self.assertEqual(data.live_list(self.root), 'new')  # the review's record


class InvalidSwitchTests(ReportCase):
    switches = {'master': 'previous', 'domestic': 'v5', 'european': 'v7'}

    def test_an_unknown_value_is_named(self):
        self.assertEqual(self.named('ce3n_status'), 'Release status unknown: research_config.json live.european is '
                                                    '\'v7\', expected "v6" or "v4"')


class RealConfigTests(unittest.TestCase):
    def test_the_repository_switches_are_read(self):
        """The workbook reads the same switches as the pipeline (master_shortlist.configured_live,
        team_research.configured_live)."""
        import master_shortlist
        import team_research
        self.assertEqual(data.switch('master')[0], master_shortlist.configured_live())
        live = team_research.configured_live()
        expect = {team_research.VERSION: 'v5', team_research.CE3N_VERSION: 'v6', team_research.V4_VERSION: 'v4'}
        self.assertEqual(data.switch('v5')[0], expect[live['domestic']])
        self.assertEqual(data.switch('v6')[0], expect[live['european']])


class ReportsCheckTests(ReportCase):
    def test_reports_check_recounts_the_figures_and_rejects_a_stale_workbook(self):
        import workflow_checks
        workflow_checks.report_workbook_check(self.root, self.path)
        extra = (LATER, 'safe', 'for', ('2026-11-25T19:30:00+00:00', 'Eredivisie', 'Ajax', 'Twente',
                                        'Asian Handicap Home +0.50'), 1.3, .8, '1-0', 'WON', .3)
        fx.write_picks(self.root, 'master', [*fx.MASTER_PICKS, extra])
        with self.assertRaisesRegex(ValueError, 'Master picks differ'):
            workflow_checks.report_workbook_check(self.root, self.path)
        fx.write_picks(self.root, 'master', fx.MASTER_PICKS)
        # a result corrected after the workbook was written
        fx.write_picks(self.root, 'lucky', [(*p[:6], '2-2', 'REFUNDED', 0.0) if p[3] == fx.ARSENAL else p
                                            for p in fx.LUCKY_PICKS])
        with self.assertRaisesRegex(ValueError, 'Lucky_Picks results differ'):
            workflow_checks.report_workbook_check(self.root, self.path)

    def test_reports_check_requires_the_tracking_start_shown(self):
        import workflow_checks
        fx.workbook_config(data.CONFIG, since='2026-11-20T00:00:00Z')
        with self.assertRaisesRegex(ValueError, 'tracking start differs'):
            workflow_checks.report_workbook_check(self.root, self.path)

    def test_reports_check_requires_the_layout(self):
        import workflow_checks
        book = xb.Book()
        book.sheet('Dashboard')
        book.save(self.path)
        with self.assertRaisesRegex(ValueError, 'sheets differ'):
            workflow_checks.report_workbook_check(self.root, self.path)


class TreblesAndSkippedTests(ReportCase):
    """Lucky_Picks as trebles (lucky-picks-v9) with an earlier set still shown as one multibet, and the picks the
    price-drift skip left out beside the master's picks of the same runs."""
    SET = '2026-11-21T09:00:00+00:00'  # a v9 set, first run LATER
    EARLIER = '2026-11-16T09:00:00+00:00'  # a set drawn before the trebles, first run START
    SKIPPED_COLUMNS = [*fx.MASTER_COLUMNS, 'new_master_reason', 'new_master_price_move_points',
                       'new_master_price_drift_limit']

    @staticmethod
    def leg(fixture, price, status, profit, start, generated, bet=None, legs=None, picks=3):
        kickoff, league, home, away, market = fixture
        return {'lucky_set_start_utc': start, 'lucky_set_picks': picks, 'snapshot_generated_utc': generated,
                'kickoff_utc': kickoff, 'league': league, 'home_team': home, 'away_team': away, 'market': market,
                'offered_decimal_odds': price, 'result_status': status, 'unit_profit': profit,
                **({'lucky_bet': bet, 'lucky_bet_legs': legs} if bet is not None else {})}

    def arrange(self):
        import lucky_multibet as lm
        game = lambda day, home, away, line: (f'2026-11-{day}T19:00:00+00:00', 'La Liga', home, away,
                                              f'Asian Handicap Home {line}')
        rows = [self.leg(game(17, 'Alaves', 'Osasuna', '+0.50'), 1.5, 'WON', 0.5, self.EARLIER, START),
                self.leg(game(17, 'Celta Vigo', 'Getafe', '+1.00'), 1.4, 'LOST', -1.0, self.EARLIER, START),
                self.leg(game(17, 'Girona', 'Mallorca', '+0.25'), 1.6, 'WON', 0.6, self.EARLIER, START),
                # the v9 set: a treble that won, and a double still waiting for one result
                *[self.leg(game(23, h, a, '+0.50'), 1.5, 'WON', 0.5, self.SET, LATER, 1, 3, 5)
                  for h, a in (('Sevilla', 'Betis'), ('Valencia', 'Elche'), ('Espanyol', 'Leganes'))],
                self.leg(game(24, 'Cadiz', 'Granada', '-0.25'), 1.8, 'HALF_LOST', -0.5, self.SET, LATER, 2, 2, 5),
                self.leg(game(25, 'Eibar', 'Huesca', '+0.00'), 1.7, '', '', self.SET, LATER, 2, 2, 5)]
        tracking = self.root / 'performance' / data.TRACKING
        summary = json.loads((tracking / 'summary.json').read_text(encoding='utf-8'))
        summary[lm.KEY] = lm.review(rows, xb.parse_utc(fx.CLOCK))
        (tracking / 'summary.json').write_text(json.dumps(summary), encoding='utf-8')
        reason = 'price drifted against the bet since its earliest recorded price (price-drift skip)'
        skipped = [  # (rank, tier, heads-up, fixture, odds, no-loss, generated, score, status, profit, move)
            ['', '', '', '2026-11-22T19:00:00+00:00', 'Ligue 1', 'Nice', 'Lens', 'Asian Handicap Home +0.50', 'Pinnacle',
             1.35, 0.78, LATER, '0-2', 'LOST', -1.0, '', reason, -1.4, 1.0],
            ['', '', '', '2026-11-23T19:00:00+00:00', 'Ligue 1', 'Brest', 'Lorient', 'Asian Handicap Away +1.00',
             'Pinnacle', 1.30, 0.80, LATER, '1-1', 'WON', 0.30, '', reason, -2.0, 1.0],
            ['', '', '', '2026-11-27T19:00:00+00:00', 'Ligue 1', 'Metz', 'Nantes', 'Asian Handicap Home +0.25',
             'Pinnacle', 1.40, 0.77, LATER, '', 'PENDING_KICKOFF_OR_FINAL_SCORE', '', '', reason, -1.1, 1.0],
            # a second line on Nice v Lens with a lower predicted no-loss: an offer, not another match
            ['', '', '', '2026-11-22T19:00:00+00:00', 'Ligue 1', 'Nice', 'Lens', 'Asian Handicap Home +1.00', 'Pinnacle',
             1.20, 0.70, LATER, '0-2', 'LOST', -1.0, '', reason, -1.2, 1.0],
            # a line on a match the master bet on another line: an offer, never a skipped match
            ['', '', '', '2026-11-24T19:00:00+00:00', 'Ligue 1', 'Rennes', 'Lille', 'Asian Handicap Home -0.25',
             'Pinnacle', 1.30, 0.60, LATER, '2-1', 'WON', 0.30, '', reason, -1.3, 1.0],
            ['', '', '', '2026-11-12T19:00:00+00:00', 'Ligue 1', 'Old', 'Before', 'Asian Handicap Home +0.50',
             'Pinnacle', 1.40, 0.77, fx.PRE_RELEASE, '1-0', 'WON', 0.40, '', reason, -1.1, 1.0]]  # before the start
        fx._write_csv(tracking / 'master_drift_skipped_picks.csv', self.SKIPPED_COLUMNS, skipped)
        # the master's picks of the later run were made under the skip
        master = [[*row, '', '', 1.0 if row[11] == LATER else '']
                  for row in fx.graded_rows(fx.MASTER_PICKS, 2, __import__('master_shortlist').VERSION_NEW_LIVE)]
        fx._write_csv(tracking / 'master_shortlist_picks.csv', [*fx.MASTER_COLUMNS, *self.SKIPPED_COLUMNS[-3:]],
                      master)

    def test_the_dashboard_shows_the_trebles_and_the_earlier_set(self):
        cells, at = self.book['cells']['Dashboard'], row_of(self.book, 'Dashboard', 'Lucky trebles') + 2
        self.assertEqual([cells[f'{c}{at}'] for c in 'ABCDFG'], [1, 1, 0, '+2.38', '0', '40 to 41'])
        line = self.named('lucky_trebles')
        self.assertIn('1 waiting for results.', line)
        self.assertEqual(self.text('Dashboard').count('Bet by bet: the Weekly sheet.'), 1)  # said once, at the top
        self.assertIn('Sets drawn before the trebles, each as one multibet: 0 of 1 settled set without a losing leg',
                      line)
        self.assertNotIn('All of a Lucky set as one multibet', self.text('Dashboard'))

    def test_the_weekly_sheet_lists_each_bet_with_its_picks(self):
        headers, rows = table_under(self.book, 'Weekly', 'Lucky_Picks trebles, bet by bet')
        self.assertEqual(headers, ['First kickoff (EAT)', 'Bet', 'Picks', 'No losing leg', 'Combined odds',
                                   'Return (units)', 'Running total'])
        double, treble = rows
        self.assertEqual((double['Bet'], double['No losing leg'], double['Return (units)']),
                         ('Double 2', 'waiting for results', 'not settled'))
        self.assertEqual((treble['Bet'], treble['No losing leg']), ('Treble 1', 'Yes'))
        self.assertAlmostEqual(treble['Combined odds'], 1.5 ** 3)
        self.assertAlmostEqual(treble['Running total'], 1.5 ** 3 - 1)
        self.assertEqual(treble['Picks'].split('\n')[0], 'Sevilla +0.50 @ 1.50 (Sevilla v Betis): Won')
        self.assertIn('Eibar AH 0 @ 1.70 (Eibar v Huesca): Not graded yet', double['Picks'])
        _, earlier = table_under(self.book, 'Weekly', 'Lucky sets before the trebles')
        self.assertEqual([(r['Picks'], r['No losing leg']) for r in earlier], [(3, 'No')])
        self.assertAlmostEqual(earlier[0]['Multibet (units)'], -1.0)

    def test_the_skipped_picks_and_how_they_did(self):
        line = self.named('skipped_picks')
        # match by match: one pick per match on both sides; Rennes v Lille was bet by the master, Nice v Lens counts once
        self.assertEqual(line, 'Match by match (one pick per match; a match the master still bet on another line is '
                               'not counted): 3 skipped matches, 2 graded: 1 won, 0 refunded, 1 lost (no-loss rate '
                               '50.0%), -0.70 units at 1 unit each (-35.0% per bet). 1 waiting for a result. The '
                               "master's own picks over the same runs: no-loss rate 100.0%, +13.0% per bet over 1 "
                               'graded match. Offer by offer: 5 skipped offers, 4 graded: 2 won, 0 refunded, 2 lost '
                               '(no-loss rate 50.0%), -1.40 units at 1 unit each (-35.0% per bet). 1 waiting for a '
                               'result.')
        self.assertNotIn('Offer by offer', self.text('Dashboard'))  # on the Weekly sheet only since 22 Dec 2026
        self.assertTrue(self.named('drifted_picks').endswith(
            'The picks skipped for it on 19-22 Dec 2026: the Weekly sheet.'))
        _, rows = table(self.book, 'Weekly', row_of(self.book, 'Weekly', 'Picks skipped because the price moved') + 2)
        self.assertEqual([(r['Match'], r['Bet']) for r in rows],
                         [('Metz v Nantes', 'Metz +0.25'), ('Rennes v Lille', 'Rennes -0.25'),
                          ('Brest v Lorient', 'Lorient +1.00'), ('Nice v Lens', 'Nice +0.50'),
                          ('Nice v Lens', 'Nice +1.00')])
        self.assertEqual([r['Result'] for r in rows], ['Not graded yet', 'Won', 'Won', 'Lost', 'Lost'])
        self.assertEqual([r['Price move (points)'] for r in rows], [-1.1, -1.3, -2.0, -1.4, -1.2])
        self.assertEqual([r['Counted match by match'] for r in rows],
                         ['yes', 'no: the master bet this match', 'yes', 'yes', 'no: another line counts for this match'])
        self.assertEqual(rows[0]['Return if bet (units)'], 'not graded yet')
        self.assertNotIn('Old v Before', self.text('Weekly'))

    def test_the_guide_explains_the_new_words(self):
        words = {row['Word'] for row in table(self.book, 'Guide')[1]}
        self.assertLessEqual({'Lucky trebles', 'Lucky multibet', 'Skipped (price moved)', 'Price move (points)',
                              'Match by match, offer by offer', 'Moved against'}, words)


class BeforeAnyTrebleTests(ReportCase):
    def test_nothing_yet_is_said_plainly(self):
        self.assertEqual(self.named('lucky_trebles'),
                         "No bet has settled yet. 1 unit per bet at the listed prices; a short set's last bet is a double or a "
                         'single. Bet by bet: the Weekly sheet.')
        self.assertEqual(self.named('drifted_picks'),
                         'Since 22 Dec 2026 a price move against a pick no longer keeps it off a list. Master: '
                         'no pick since then yet. Lucky_Picks: no pick since then yet.')
        self.assertNotIn('Picks skipped because the price moved', self.text('Weekly'))
        _, rows = table_under(self.book, 'Weekly', 'Lucky_Picks trebles, bet by bet')
        self.assertEqual(rows[0]['First kickoff (EAT)'], 'No Lucky trebles yet since Mon 16 Nov 2026 12:00 EAT')
        self.assertNotIn('Lucky sets before the trebles', self.text('Weekly'))

@unittest.skipIf(openpyxl is None, 'openpyxl is not installed')
class OpenpyxlTests(ReportCase):
    def test_reloads_cleanly_with_frozen_panes_and_formats(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            book = openpyxl.load_workbook(self.path)
        self.assertEqual([str(w.message) for w in caught], [])
        picks = book['Picks & Results']
        self.assertEqual(picks.freeze_panes, 'C5')
        column = {h: xb.column_letter(i) for i, h in enumerate(PICKS, start=1)}
        self.assertEqual(picks[column['Price'] + '8'].number_format, '0.00')
        self.assertEqual(picks[column['Predicted no-loss'] + '8'].number_format, '0.0%')
        self.assertEqual(picks[column['Return (units)'] + '8'].number_format, '+0.00;-0.00;0.00')
        self.assertTrue(picks.conditional_formatting)
        self.assertTrue(all(book[s].freeze_panes for s in book.sheetnames if s != 'My Bets'))


if __name__ == '__main__':
    unittest.main()
