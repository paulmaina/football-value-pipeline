"""The sheets of football_performance_report.xlsx, for the reader first (display only; standard library).

Dashboard, Schedule (schedule.py), Picks & Results, Losses, Weekly, Breakdowns, My Bets, Reviews (every trigger,
trigger_table.py), then Technical (performance_report_technical.py) and Guide. The master and Lucky_Picks side by side, Asian handicap picks only, from the tracking start on; what is read and
from where is in performance_report_data.py. Nothing is graded, recomputed for a decision or changed, and the sheets
apart from Technical carry no internal version names (docs/plan.md, Decisions, "Performance workbook: fresh start and
redesign").

Placed bets are private: the repository is public and this workbook is committed, so its My Bets sheet only says how to
record them. When any are recorded, `write` also saves the same workbook with My Bets filled in to the git-ignored
.football_bets/ folder (bet_ledger.py, treble_ledger.py; `python performance_excel.py --my-bets`).
"""
from __future__ import annotations

from datetime import date
import math
from pathlib import Path
from typing import Any, List, Mapping, Optional, Sequence, Tuple
import warnings

import excel_book as xb
import lost_pick_alarms as alarms
import performance_report_data as data
from performance_report_data import LISTS, NAMES, OTHER, PLUS, TRACKING
import schedule as plan

REPORT_NAME = 'football_performance_report.xlsx'
SHEETS = ('Dashboard', 'Schedule', 'Picks & Results', 'Losses', 'Weekly', 'Breakdowns', 'My Bets', 'Reviews', 'Technical',
          'Guide')
TOO_FEW = 'too few to judge'
REASONS = 'right_text'  # a reason standing in a number column lines up with the numbers
ODDS_BANDS = ((1.20, 1.35), (1.35, 1.50), (1.50, 1.75), (1.75, 2.00))
TIERS = ('safe', 'fill', 'risky fill')
HEADS_UP = {'for': 'in favour', 'against': 'against', 'mixed': 'mixed', 'none': 'nothing either way'}
DRAW_GROUPS = ('Tier 1 plus', 'Tier 2 plus', 'Tier 1 other', 'Tier 2 other', 'Tier 3 plus', 'Tier 3 other')
PICKS_TOP = 4  # the Picks & Results header row
SCHEDULE_TOP = 4  # the Schedule header row
PANELS = {'master': 1, 'lucky': 6}  # each list's first Dashboard column; a panel is four cards wide
SPAN = 9


class Context:
    """Everything the sheets show, read once."""

    def __init__(self, root: Path, metrics: Optional[dict] = None, health: Optional[dict] = None):
        self.root = Path(root)
        self.metrics = metrics or {}
        self.health = (health if health is not None else data.load(self.root, 'pipeline_health.json')) or {}
        self.tracking = data.load(self.root, TRACKING / 'summary.json')
        self.research = data.load(self.root, 'research_v5_monitoring.json')
        from performance_report_technical import activity_log
        self.activity = activity_log(self.root)
        self.settings = data.settings()
        self.start = data.tracking_start(self.root)
        self.clock = xb.parse_utc(self.metrics.get('reviewed_at_utc') or self.health.get('reviewed_at_utc')
                                  or self.tracking.get('reviewed_at_utc'))
        self.updated = xb.eat_text(self.clock)
        closes = data.pick_closes(self.root)
        self.by_list = {which: data.picks(self.root, which, self.start, closes) for which in LISTS}
        self.rows = data.merged(self.by_list)
        self.trebles = data.trebles(self.root, self.start)
        self.earlier_sets = data.multibet(self.root, self.start)
        self.skipped = data.skipped(self.root, self.start)

    @property
    def tracking_text(self) -> str:
        if self.start is not None:
            return f'Tracking started on {xb.eat_text(self.start)}. Earlier picks are not shown here.'
        since = self.settings['from']
        return ('Tracking has not started yet. It begins with the first forecast run made after '
                + (xb.eat_text(since) if since is not None else 'a start date is set')
                + '. Earlier picks are not shown here.')

    def empty(self, what: str) -> str:
        return (f'No {what} yet: tracking has not started' if self.start is None else
                f'No {what} yet since {xb.eat_text(self.start)}')

    def subtitle(self, what: str) -> str:
        return f'{what} Updated {self.updated}. {self.tracking_text}'


# --- small helpers -----------------------------------------------------------------------------------------------

def nav(sheet: xb.Sheet, row: int) -> None:
    sheet.link(row, 1, '← Dashboard', 'Dashboard')


IN_A_ROW = 'In a row now'  # the card counting the latest wins or losses
EARLIER_RUN = 'earlier run'  # a Lucky pick whose own run's master held it, and the match's latest master pick differs


def plain(sheet: xb.Sheet, row: int, col: int, value: Any, merge_to: int = 0, bold: bool = False,
          height: float = 0, kind: str = 'wrap') -> None:
    """An ordinary wrapped cell outside a table."""
    style = sheet.book.styles.cell(kind, 0, bold)
    sheet.put(row, col, value, style)
    for c in range(col + 1, merge_to + 1):
        sheet.put(row, c, None, style)
    if merge_to > col:
        sheet.merges.append(f'{xb.address(row, col)}:{xb.address(row, merge_to)}')
    if height:
        sheet.heights[row] = max(sheet.heights.get(row, 0), height)


def colour_numbers(sheet: xb.Sheet, ref: str) -> None:
    sheet.highlight(ref, 'good_font', 'gain')
    sheet.highlight(ref, 'bad_font', 'loss')


def colour_results(sheet: xb.Sheet, ref: str) -> None:
    for text, look in (('Won', 'good'), ('Half won', 'half_good'), ('Refund', 'info'), ('Half lost', 'half_bad'),
                       ('Lost', 'bad')):
        sheet.highlight(ref, look, 'equals', text)
    sheet.highlight(ref, 'muted', 'begins', data.NOT_GRADED)


def or_text(value: Any, reason: str) -> Any:
    return reason if value is None else value


def range_text(interval: Optional[Tuple[float, float]], signed: bool = False) -> str:
    if interval is None:
        return xb.MISSING
    low, high = interval
    return f'{low:+.1%} to {high:+.1%}' if signed else f'{low:.1%} to {high:.1%}'


def on_lists(names: Sequence[str]) -> str:
    return ' + '.join(NAMES[w] for w in LISTS if w in names)


# --- Dashboard ---------------------------------------------------------------------------------------------------

def cards(ctx: Context, which: str, period: str) -> List[Tuple[str, Any, Optional[str]]]:
    """(caption, figure, number format) of a list's eight cards for one period."""
    rows = [p for p in ctx.by_list[which] if period == 'start' or data.in_last_week(p['kickoff'], ctx.clock)]
    st, close = data.stats(rows), data.closing_totals(ctx.root, which, period)
    if ctx.start is None:  # totals of an earlier tracking period are not this one's
        close = {'raw': None, 'n': 0}

    def blank(value: Any) -> Any:
        return or_text(value, xb.MISSING)
    return [('Graded picks', st['graded'], 'int'),
            ('Won / refunded / lost', f"{st['won']} / {st['refunded']} / {st['lost']}", None),
            ('No-loss rate', blank(st['no_loss']), 'pct'),
            ('Predicted no-loss', blank(st['predicted']), 'pct'),
            ('Units won or lost', blank(st['units']), 'units'),
            ('Return per bet', blank(st['per_bet']), 'signed_pct'),
            (f"Raw CLV ({close['n']} pick{'' if close['n'] == 1 else 's'})" if close['n'] else 'Raw CLV',
             blank(close['raw']), 'signed_pct'),
            (IN_A_ROW, data.current_run(rows), None)]


def card_grid(sheet: xb.Sheet, top: int, left: int, items: Sequence[Tuple[str, Any, Optional[str]]]) -> None:
    for i, (caption, value, kind) in enumerate(items):
        row, col = top + 2 * (i // 4), left + i % 4
        sheet.text(row, col, caption, 'card_label', height=20)
        sheet.text(row + 1, col, value, 'card', None if isinstance(value, str) else kind, height=27)
        ref = f'{xb.address(row + 1, col)}:{xb.address(row + 1, col)}'
        if kind in ('units', 'signed_pct'):
            colour_numbers(sheet, ref)
        if caption == IN_A_ROW:
            sheet.highlight(ref, 'good_font', 'contains', ' win')
            sheet.highlight(ref, 'bad_font', 'contains', ' loss')


def review_rows(sheet: xb.Sheet, ctx: Context, row: int) -> int:
    for col, end, text in ((1, 2, 'Review'), (3, 5, 'Graded so far'), (6, 6, 'Status'), (7, 9, 'What it decides')):
        sheet.text(row, col, text, 'header', merge_to=end)
    for item in data.reviews(ctx.root):
        row += 1
        counts = '\n'.join(f'{n} of {need} {label}' for label, n, need in item['counts']) or 'not counted yet'
        share = min((n / need for _, n, need in item['counts']), default=0.0)
        plain(sheet, row, 1, item['flag'], 2, bold=True, height=15 * max(1, len(item['counts'])) + 4)
        plain(sheet, row, 3, counts, 5)
        plain(sheet, row, 6, 'DUE' if item['due'] else 'judged' if item['judged'] else
              f'{math.floor(100 * min(share, 1))}% there', bold=True)
        plain(sheet, row, 7, item['question'], 9)
        sheet.highlight(f'{xb.address(row, 6)}:{xb.address(row, 6)}', 'bad', 'equals', 'DUE')
    return row


def block_table(s: xb.Sheet, row: int, places: Sequence[Tuple[str, int, int]], rows: Sequence[Sequence[Any]],
                figures: Sequence[str] = ()) -> int:
    """A header row and wrapped rows at fixed (caption, first column, last column) places, the columns named in `figures`
    centred; the last row used."""
    for name, col, end in places:
        s.text(row, col, name, 'header', merge_to=end)
    for values in rows:
        row += 1
        for i, (value, (name, col, end)) in enumerate(zip(values, places)):
            plain(s, row, col, value, end if end > col else 0, bold=i == 0, height=22,
                  kind='wrap_center' if name in figures else 'wrap')
    return row


def front_blocks(book: xb.Book, s: xb.Sheet, ctx: Context, row: int) -> int:
    """The front page's four blocks (front_page.py) from `row` on; the next free row."""
    import front_page as fp
    try:
        found = fp.figures(ctx.root)
    except Exception as exc:  # noqa: BLE001 - these boxes, never the whole workbook and the review with it
        s.note(row, f'{fp.UNAVAILABLE.strip("*")}: {type(exc).__name__}: {exc}', SPAN, 'bad')
        for name in ('lost_picks', 'lucky_trebles', 'firing'):
            book.define(name, s, row, 1)
        return row + 2
    if found['older']:
        s.note(row, fp.older_line(found), SPAN, 'warn')
        row += 2
    s.section(row, fp.LOST, SPAN)
    if found['lost']:
        places = tuple(zip(fp.LOST_COLUMNS, (1, 2, 3, 4, 6, 7, 8), (1, 2, 3, 5, 6, 7, 9)))
        last = block_table(s, row + 1, places, [[r[c] for c in fp.LOST_COLUMNS] for r in found['lost']],
                           [c for c in fp.LOST_COLUMNS if c not in ('List', 'Next check')])
        for i, r in enumerate(found['lost'], start=row + 2):
            if r['on']:
                s.text(i, 6, r['Alarm value'], 'bad', 'wrap_center')
        row = last
    row += 1
    s.note(row, ' '.join([fp.lost_note(found), *(alarms.notes(found['info'], tuple(fp.LISTS)) if found['lost'] else [])]),
           SPAN, 'warn' if found['info'].get('unavailable') else 'info')
    book.define('lost_picks', s, row, 1)
    row += 2
    s.section(row, fp.TREBLES, SPAN)
    places = tuple(zip(fp.TREBLE_COLUMNS, (1, 2, 3, 4, 6, 7), (1, 2, 3, 5, 6, 9)))
    row = block_table(s, row + 1, places, [fp.treble_row(found['trebles'])], fp.TREBLE_COLUMNS) + 1
    earlier = (' Sets drawn before the trebles, each as one multibet: '
               + ctx.earlier_sets['line'].removeprefix('Lucky multibet: ') if ctx.earlier_sets['sets'] else '')
    s.note(row, fp.treble_note(found['trebles']) + earlier + ' Bet by bet: the Weekly sheet.', SPAN, 'info')
    book.define('lucky_trebles', s, row, 1)
    row += 2
    s.section(row, fp.FIRING, SPAN)
    book.define('firing', s, row + 1, 1)
    row += 1
    if not found['firing']:
        s.note(row, 'Nothing.', SPAN, 'good')
        row += 1
    for r in found['firing']:
        s.note(row, f"{r['Trigger']}: {r['Status']}. {r['Progress'].rstrip('.')}. What to do: {r['If it fires, you would']}.",
               SPAN, 'bad')
        row += 1
        key = fp.ALARM_ROWS.get(r['Trigger'])
        for i, step in enumerate(alarms.steps(key, found['info']['alarms'][key]['on'], exact=False) if key else (), start=1):
            plain(s, row, 1, f'{i}. {step}', SPAN, height=15 * math.ceil((len(step) + 3) / 150) + 4)
            row += 1
    if found['missing']:
        s.note(row, fp.missing_line(found), SPAN, 'warn')
        row += 1
    row += 1
    s.section(row, fp.DUE, SPAN)
    if found['problem']:
        row += 1
        s.note(row, found['problem'], SPAN, 'bad')
    if found['dates']:
        places = tuple(zip(plan.COLUMNS, (1, 2, 3, 6, 9), (1, 2, 5, 8, 9)))
        last = block_table(s, row + 1, places, [[r[c] for c in plan.COLUMNS] for r in found['dates']], CENTRED)
        for i, r in enumerate(found['dates'], start=row + 2):  # What is 45 characters wide, What you do 63
            s.heights[i] = 14 * max(math.ceil(len(r[plan.WHAT]) / 42), math.ceil(len(r[plan.STEP]) / 58)) + 8
        colour_status(s, f'{xb.address(row + 2, 9)}:{xb.address(last, 9)}')
        row = last
    else:
        row += 1
        s.note(row, fp.NO_DATE, SPAN)
    return row + 2


def dashboard(book: xb.Book, ctx: Context) -> None:
    s = book.sheet('Dashboard', xb.NAVY)
    s.title('How the picks are doing', f'Updated {ctx.updated}. Returns are for a 1-unit stake on every pick at the '
                                       'Pinnacle price. Asian handicap picks only.', span=SPAN)
    s.note(3, ctx.tracking_text, SPAN, 'info' if ctx.start is not None else 'warn')
    book.define('tracking_start', s, 3, 1)
    at = front_blocks(book, s, ctx, 5) - 5  # the rows the front page's blocks take: everything below moves down by them
    for which, left in PANELS.items():
        for col in range(left, left + 4):
            s.set_width(col, 21)
        s.text(at + 5, left, NAMES[which], 'panel', merge_to=left + 3, height=24)
        st = data.stats(ctx.by_list[which])
        line, look = data.verdict(st, ctx.settings['judge'])
        waiting = f". {st['waiting']} waiting for a result" if st['waiting'] else ''
        s.text(at + 6, left, line + waiting, look, merge_to=left + 3, height=34)
        for top, period, heading in ((at + 7, 'start', 'Since tracking started'), (at + 13, 'week', 'Last 7 days')):
            s.text(top, left, heading, 'section', merge_to=left + 3, height=20)
            card_grid(s, top + 1, left, cards(ctx, which, period))
        for name, row, offset in (('graded', 9, 0), ('results', 9, 1), ('units', 11, 0)):
            book.define(f'{which}_{name}', s, at + row, left + offset)
    s.set_width(5, 3)
    s.section(at + 19, 'Picks whose price moved against them', SPAN)
    s.note(at + 20, data.drift_line(ctx.by_list)
           + (' The picks skipped for it on 19-22 Dec 2026: the Weekly sheet.' if ctx.skipped else ''), SPAN, 'info')
    book.define('drifted_picks', s, at + 20, 1)
    s.section(at + 22, 'Reviews: how close each question is to an answer', SPAN)
    row = review_rows(s, ctx, at + 23) + 1
    s.note(row, 'These counts are the weekly review\'s own and can include picks from before tracking started here. '
                'Nothing changes automatically when a review is due. Every trigger, with dates: the Reviews sheet.', SPAN)
    s.section(row + 2, 'Sheets', SPAN)
    for i, name in enumerate(SHEETS[1:]):
        s.link(row + 3 + i // 4, 1 + i % 4, name, name)
    s.freeze = (2, 0)


# --- Schedule ----------------------------------------------------------------------------------------------------

CENTRED = (plan.WHEN, plan.STATUS)


def colour_status(sheet: xb.Sheet, ref: str) -> None:
    for look, texts in (('bad', (plan.NOW, plan.OVERDUE)), ('warn', (plan.TODAY, plan.THIS_WEEK))):
        for text in texts:
            sheet.highlight(ref, look, 'equals', text)


def schedule_sheet(book: xb.Book, ctx: Context) -> None:
    """What to do and what to look out for, in date order, and the routine under it (schedule.py)."""
    s, span = book.sheet('Schedule', xb.NAVY), len(plan.COLUMNS)
    s.title('What to do and what to look out for', f'As of {ctx.updated}. What is firing first, then soonest first. "About" is an estimate, worked out '
                                                   'again at each review. To add a date or mark one done, tell Claude Code.',
            span=span)
    found = plan.figures(ctx.root)
    line = plan.headline(found['rows'])
    s.note(3, line, span, 'good' if line == plan.NOTHING else 'bad' if '(' in line else 'warn')  # some for now, or overdue
    book.define('schedule_to_do', s, 3, 1)
    table = s.table(SCHEDULE_TOP, list(plan.COLUMNS), [[r[c] for c in plan.COLUMNS] for r in found['rows']],
                    ['wrap_center' if c in CENTRED else 'wrap' for c in plan.COLUMNS], bold_first=True, freeze_columns=1,
                    filters=False, empty='No date yet', widths=dict(zip(plan.COLUMNS, (32, 14, 56, 72, 13))))
    colour_status(s, table.column_range(plan.STATUS))
    for i, r in enumerate(found['rows'], start=1):
        if r[plan.KIND] == plan.DO:  # bold, in the table's own bands: the few things to do stand out
            s.put(table.top + i, table.columns[plan.KIND], plan.DO, book.styles.cell('wrap', (i + 1) % 2, True))
    row = table.bottom + 2
    if found['problem']:
        s.note(row, found['problem'], span, 'bad')
        row += 2
    s.section(row, 'Routine', span)
    for when, step in plan.ROUTINE:
        row += 1
        plain(s, row, 1, when, bold=True, height=18, kind='wrap_center')
        plain(s, row, 2, step, span)
    nav(s, row + 2)


# --- Picks & Results ---------------------------------------------------------------------------------------------

def picks_sheet(book: xb.Book, ctx: Context) -> None:
    s = book.sheet('Picks & Results', xb.NAVY)
    s.title('Every pick and its result, newest first',
            ctx.subtitle('Return is for a 1-unit stake. Use the arrows in the header to filter.'), span=10)
    rows = [[xb.excel_time(p['kickoff']) if p['kickoff'] else 'not recorded', p['match'], p['league'],
             on_lists(p['lists']), p['bet'], p['line_group'], p['draw_group'] or 'not in Lucky_Picks',
             p['tier'] or (f"{p['drawn_tier']}, {EARLIER_RUN}" if p['drawn_tier'] else 'not in the master'),
             or_text(p['price'], 'no price'), or_text(p['p_no_loss'], 'not recorded'),
             p['score'] or 'no result yet', data.outcome(p['status']), or_text(p['profit'], 'not graded yet'),
             p['raw_clv']] for p in ctx.rows]
    table = s.table(PICKS_TOP, ['Kickoff (EAT)', 'Match', 'League', 'On list', 'Bet', 'Line group', 'Lucky draw group',
                                'Master tier', 'Price', 'Predicted no-loss', 'Score', 'Result', 'Return (units)',
                                'Raw CLV'], rows,
                    ['datetime', 'text', 'text', 'text', 'text', 'center', 'text', 'text', 'odds', 'pct', 'center',
                     'center', 'units', 'signed_pct'], freeze_columns=2, empty=ctx.empty('picks'), reasons=REASONS,
                    widths={'Kickoff (EAT)': 22 if rows else 46, 'Match': 48, 'League': 24, 'On list': 21, 'Bet': 27, 'Line group': 12,
                            'Lucky draw group': 18, 'Master tier': 20, 'Price': 10, 'Predicted no-loss': 13, 'Score': 14,
                            'Result': 17, 'Return (units)': 15, 'Raw CLV': 16})
    colour_results(s, table.column_range('Result'))
    colour_numbers(s, table.column_range('Return (units)'))
    colour_numbers(s, table.column_range('Raw CLV'))
    s.note(table.bottom + 1, f'"{data.TOTALS_ONLY}": the match is in a locked test period, so its closing price counts '
                             'in the Dashboard totals and is not shown pick by pick.', 10)
    s.note(table.bottom + 2, f'"{EARLIER_RUN}": this Lucky pick was in the master of the run it was drawn from. A later run '
                             'gave the master another bet or price on the match after the Lucky set was locked, so the '
                             "master's own bet, if it still had one, is on another row. It can even be on the other team.", 10)
    nav(s, table.bottom + 4)


# --- Losses ------------------------------------------------------------------------------------------------------

def loss_summary(sheet: xb.Sheet, ctx: Context, row: int) -> xb.Table:
    """Each list's lost picks by reason (rows) and line group (columns), with totals."""
    lost = {which: [(data.loss_reason(data.goal_margin(p)), p['line_group']) for p in ctx.by_list[which]
                    if p['status'] in data.LOST] for which in LISTS}
    unknown = data.REASONS[-1]
    reasons = [r for r in data.REASONS if r != unknown or any(why == unknown for w in LISTS for why, _ in lost[w])]
    rows = [[why or 'All losses', *(sum((why is None or r == why) and group in (None, g) for r, g in lost[which])
                                    for which in LISTS for group in (PLUS, OTHER, None))] for why in [*reasons, None]]
    headers = ['Reason', *(f'{NAMES[w]}: {part}' for w in LISTS for part in ('plus lines', 'other lines', 'all'))]
    sheet.section(row, 'Losses by reason and line group', 7)
    return sheet.table(row + 1, headers, rows, ['text'] + ['int'] * 6, bold_first=True, filters=False,
                       widths={h: 38 if h == 'Reason' else 14 for h in headers})


def losses_sheet(book: xb.Book, ctx: Context) -> None:
    s = book.sheet('Losses', xb.BAD)
    s.title('Every lost and half-lost pick, and why',
            ctx.subtitle("Goal margin is the backed team's goals minus the opponent's."), span=10)
    summary = loss_summary(s, ctx, 4)
    for which, col in (('master', 4), ('lucky', 7)):
        book.define(f'{which}_losses', s, summary.bottom, col)
    s.section(summary.bottom + 2, 'The picks, newest first', 12)
    rows = [[p['match'], p['score'] or 'not recorded', data.outcome(p['status']),
             or_text(data.goal_margin(p), 'not recorded'), p['line_group'], or_text(p['price'], 'no price'),
             or_text(p['p_no_loss'], 'not recorded'), data.loss_reason(data.goal_margin(p)), p['bet'],
             on_lists(p['lists']), p['league'], xb.excel_time(p['kickoff']) if p['kickoff'] else 'not recorded']
            for p in ctx.rows if p['status'] in data.LOST]
    table = s.table(summary.bottom + 3, ['Match', 'Score', 'Result', 'Goal margin', 'Line group', 'Price',
                                         'Predicted no-loss', 'Why it lost', 'Bet', 'On list', 'League',
                                         'Kickoff (EAT)'], rows,
                    ['text', 'center', 'center', 'signed_int', 'center', 'odds', 'pct', 'text', 'text', 'text', 'text',
                     'datetime'], empty=ctx.empty('losses'), bold_first=True, reasons=REASONS,
                    widths={'Match': 48, 'Why it lost': 36, 'Bet': 27, 'On list': 21, 'League': 24, 'Kickoff (EAT)': 18})
    colour_results(s, table.column_range('Result'))
    s.freeze = (2, 1)
    nav(s, table.bottom + 2)


# --- Weekly ------------------------------------------------------------------------------------------------------

def monday(week: str) -> Any:
    """The Excel date of an ISO week's Monday."""
    try:
        year, number = week.split('-W')
        return (date.fromisocalendar(int(year), int(number), 1) - date(1899, 12, 30)).days
    except ValueError:
        return 'not recorded'


def weekly_sheet(book: xb.Book, ctx: Context) -> None:
    s = book.sheet('Weekly', xb.NAVY)
    s.title('Week by week', ctx.subtitle('Weeks run Monday to Sunday. Units are for a 1-unit stake on every pick.'),
            span=10)
    weeks = sorted({p['week'] for which in LISTS for p in ctx.by_list[which] if p['profit'] is not None})
    rows, total = [], {which: 0.0 for which in LISTS}
    for week in weeks:
        line: List[Any] = [week, monday(week)]
        for which in LISTS:
            st = data.stats([p for p in ctx.by_list[which] if p['week'] == week])
            total[which] += st['units'] or 0.0
            line += [st['graded'], f"{st['won']} / {st['refunded']} / {st['lost']}", st['units'] or 0.0,
                     or_text(st['per_bet'], 'no picks'), total[which]]
        rows.append(line)
    parts = ('graded', 'won / refunded / lost', 'units', 'return per bet', 'running total')
    headers = ['Week', 'Week starting', *(f'{NAMES[w]}: {part}' for w in LISTS for part in parts)]
    table = s.table(4, headers, rows, ['text', 'date'] + ['int', 'center', 'units', 'signed_pct', 'units'] * 2,
                    freeze_columns=2, reasons=REASONS, filters=False, empty=ctx.empty('graded weeks'), bold_first=True,
                    widths={'Week': 13 if rows else 48, 'Week starting': 18, **{h: 15 for h in headers[2:]}})
    for header in headers[2:]:
        if header.endswith(('units', 'return per bet', 'running total')):
            colour_numbers(s, table.column_range(header))
    row = table.bottom + 2
    if not rows:
        s.note(row, 'The charts appear with the first graded week.', 10)
        row += 2
    else:
        for kind, title, part, left, right in (('line', 'Running total (units)', 'running total', 0, 6),
                                               ('bar', 'Units won or lost per week', 'units', 6, 12)):
            s.chart(xb.Chart(kind, title, (1, table.top + 1, table.bottom),
                             [(NAMES[w], table.columns[f'{NAMES[w]}: {part}']) for w in LISTS],
                             (left, row, right, row + 18), '0.00'))
        row += 21
    row = trebles_table(s, ctx, row) + 2
    if ctx.earlier_sets['sets']:
        row = multibet_table(s, ctx, row) + 2
    if ctx.skipped:
        book.define('skipped_picks', s, row + 1, 1)
        row = skipped_table(s, ctx, row) + 2
    nav(s, row)


def trebles_table(sheet: xb.Sheet, ctx: Context, row: int) -> int:
    """Each Lucky bet (three trebles per set, a short set's last bet a double or a single), newest first; the last row
    used."""
    from lucky_multibet import SETTLED
    sheet.section(row, 'Lucky_Picks trebles, bet by bet (1 unit each)', 10)
    rows = []
    for e in reversed(ctx.trebles['bets']):
        done, wait = e['state'] == SETTLED, 'not settled'
        first = e.get('first_kickoff_utc')
        rows.append([xb.excel_time(first) if first else 'not recorded', f"{data.bet_name(e['legs'])} {e['bet']}",
                     data.bet_legs(e), ('Yes' if e['no_loss'] else 'No') if done else e['state'],
                     or_text(e['combined_odds'], wait), or_text(e['return'], wait), e['running']])
    table = sheet.table(row + 1, ['First kickoff (EAT)', 'Bet', 'Picks', 'No losing leg', 'Combined odds',
                                  'Return (units)', 'Running total'], rows,
                        ['datetime', 'text', 'wrap', 'center', 'odds', 'units', 'units'], reasons=REASONS,
                        filters=False, empty=ctx.empty('Lucky trebles'),
                        widths={'First kickoff (EAT)': 20, 'Bet': 12, 'Picks': 70, 'No losing leg': 16})
    for header in ('Return (units)', 'Running total'):
        colour_numbers(sheet, table.column_range(header))
    return table.bottom


def skipped_table(sheet: xb.Sheet, ctx: Context, row: int) -> int:
    """Every offer the price-drift skip (19-22 Dec 2026) left out, newest first, with how it did and whether it is the
    one its match is counted by in the match-by-match comparison; the last row used."""
    sheet.section(row, 'Picks skipped because the price moved against them (19-22 Dec 2026, when that rule was on)', 10)
    sheet.note(row + 1, data.skipped_line(ctx.skipped, ctx.by_list['master']), 10)
    counted = {id(p) for p in data.skipped_matches(ctx.skipped, ctx.by_list['master'])[0]}
    picked = {p['fixture'] for p in ctx.by_list['master']}

    def match_count(p: Mapping) -> str:
        return ('yes' if id(p) in counted else 'no: the master bet this match' if p['fixture'] in picked
                else 'no: another line counts for this match')
    rows = [[xb.excel_time(p['kickoff']) if p['kickoff'] else 'not recorded', p['match'], p['league'], p['bet'],
             or_text(p['price'], 'no price'), or_text(p['move'], 'not recorded'), or_text(p['p_no_loss'], 'not recorded'),
             p['score'] or 'no result yet', data.outcome(p['status']), or_text(p['profit'], 'not graded yet'),
             match_count(p)] for p in ctx.skipped]
    table = sheet.table(row + 2, ['Kickoff (EAT)', 'Match', 'League', 'Bet', 'Price', 'Price move (points)',
                                  'Predicted no-loss', 'Score', 'Result', 'Return if bet (units)',
                                  'Counted match by match'], rows,
                        ['datetime', 'text', 'text', 'text', 'odds', 'points', 'pct', 'center', 'center',
                         'units', 'text'], reasons=REASONS, filters=False, empty=ctx.empty('skipped picks'),
                        widths={'Match': 40, 'League': 20, 'Bet': 26, 'Price move (points)': 14,
                                'Counted match by match': 34})
    colour_results(sheet, table.column_range('Result'))
    colour_numbers(sheet, table.column_range('Return if bet (units)'))
    return table.bottom


def multibet_table(sheet: xb.Sheet, ctx: Context, row: int) -> int:
    """Each Lucky set drawn before the trebles as one multibet beside its picks as singles, newest first; the last row
    used."""
    from lucky_multibet import SETTLED
    sheet.section(row, 'Lucky sets before the trebles: each set as one multibet, beside the same picks as singles', 10)
    rows = []
    for e in reversed(ctx.earlier_sets['sets']):
        done, wait = e['state'] == SETTLED, 'not settled'
        rows.append([xb.excel_time(e['first_kickoff_utc']), e['legs'],
                     ('Yes' if e['no_loss'] else 'No') if done else e['state'],
                     or_text(e['combined_odds'], wait), or_text(e['multibet_return'], wait),
                     or_text(e['singles_return'], wait), e['multibet_running'], e['singles_running']])
    table = sheet.table(row + 1, ['First kickoff (EAT)', 'Picks', 'No losing leg', 'Combined odds',
                                  'Multibet (units)', 'Singles (units)', 'Multibet: running total',
                                  'Singles: running total'], rows,
                        ['datetime', 'int', 'center', 'odds', 'units', 'units', 'units', 'units'], reasons=REASONS,
                        filters=False, empty=ctx.empty('Lucky sets'))
    for header in ('Multibet (units)', 'Singles (units)', 'Multibet: running total', 'Singles: running total'):
        colour_numbers(sheet, table.column_range(header))
    return table.bottom


# --- Breakdowns --------------------------------------------------------------------------------------------------

def band_text(band: Tuple[float, float]) -> str:
    return f'{band[0]:.2f} to {band[1]:.2f}'


def odds_band(price: Optional[float]) -> str:
    """The band of a price; a price on an edge (1.35) belongs to the band it starts, 2.00 to the last one."""
    for band in ODDS_BANDS:
        if price is not None and (band[0] <= price < band[1] or band == ODDS_BANDS[-1] and price == band[1]):
            return band_text(band)
    return 'other prices'


def dimensions(ctx: Context) -> List[Tuple[str, str, Any, List[str], Tuple[str, ...]]]:
    """(section, column heading, the group of a pick, the groups in order, the lists it applies to)."""
    every = [p for which in LISTS for p in ctx.by_list[which]]
    lines = {data.line_text(p['line']): p['line'] for p in every}
    values = {'line': lambda p: p['line_group'], 'exact': lambda p: data.line_text(p['line']),
              'price': lambda p: odds_band(p['price']), 'league': lambda p: p['league'],
              'draw': lambda p: p['draw_group'], 'tier': lambda p: p['tier'],
              'heads': lambda p: HEADS_UP.get(p['heads_up'], 'not recorded')}

    def found(key: str, fixed: Sequence[str] = (), rows: Sequence[dict] = every) -> List[str]:
        """The fixed groups, shown even when empty, then any others the picks hold."""
        return [*fixed, *sorted({values[key](p) for p in rows} - set(fixed))]
    return [('By line group', 'Line group', values['line'], [PLUS, OTHER], LISTS),
            ('By exact line', 'Asian handicap line', values['exact'], sorted(lines, key=lambda t: lines[t]), LISTS),
            ('By price', 'Price', values['price'], found('price', [band_text(b) for b in ODDS_BANDS]), LISTS),
            ('By league', 'League', values['league'], found('league'), LISTS),
            ('By Lucky draw group', 'Draw group', values['draw'], found('draw', DRAW_GROUPS, ctx.by_list['lucky']),
             ('lucky',)),
            ('By master tier', 'Master tier', values['tier'], found('tier', TIERS, ctx.by_list['master']),
             ('master',)),
            ('By Heads-up', 'Heads-up', values['heads'], found('heads', list(HEADS_UP.values())), LISTS)]


BREAKDOWN = (('graded', 14, 'int'), ('lost', 14, 'pct'), ('lost range', 18, 'center'), ('predicted lost', 14, 'pct'),
             ('return per bet', 14, 'signed_pct'), ('return range', 20, 'center'))


def breakdown_row(rows: Sequence[dict], few: int) -> List[Any]:
    """One list's BREAKDOWN figures for one group; under `few` graded picks both ranges say it is too few to judge."""
    st = data.stats(rows)
    enough = st['graded'] >= few
    return [st['graded'], st['lost_rate'], range_text(st['lost_range']) if enough else TOO_FEW,
            None if st['predicted'] is None else 1 - st['predicted'], st['per_bet'],
            range_text(st['return_range'], signed=True) if enough else TOO_FEW]


def breakdowns_sheet(book: xb.Book, ctx: Context) -> None:
    s, few = book.sheet('Breakdowns', xb.NAVY), ctx.settings['few']
    s.title('Where the picks win and lose', ctx.subtitle(
        f'Lost counts half losses. Grey: under {few} graded picks, {TOO_FEW}. A range is where the true figure '
        'probably lies (95%).'), span=10)
    row = 4
    for section, heading, group, groups, lists in dimensions(ctx):
        rows = [[name, *(v for which in lists for v in
                         breakdown_row([p for p in ctx.by_list[which] if group(p) == name], few))] for name in groups]
        s.section(row, section, 1 + len(BREAKDOWN) * len(lists))
        headers = [heading, *(f'{NAMES[w]}: {part}' for w in lists for part, _, _ in BREAKDOWN)]
        table = s.table(row + 1, headers, rows, ['text', *([kind for _, _, kind in BREAKDOWN] * len(lists))],
                        bold_first=True, empty=ctx.empty('picks'), reasons=REASONS, filters=False,
                        widths={heading: 42, **{f'{NAMES[w]}: {part}': size for w in lists
                                                for part, size, _ in BREAKDOWN}})
        for i, which in enumerate(lists):
            first, last = 2 + i * len(BREAKDOWN), 1 + (i + 1) * len(BREAKDOWN)
            count = f'${xb.column_letter(first)}{table.top + 1}'
            s.formula_rule(f'{xb.address(table.top + 1, first)}:{xb.address(table.bottom, last)}', 'few',
                           f'AND(ISNUMBER({count}),{count}<{few})')
            colour_numbers(s, table.column_range(f'{NAMES[which]}: return per bet'))
        row = table.bottom + 2
    nav(s, row)
    s.freeze = (2, 1)


# --- My Bets -----------------------------------------------------------------------------------------------------

HOW_TO = (
    ('A Lucky treble', 'Before its first kickoff, in the project folder on your computer, run: python bet_ledger.py '
                       'lucky --stake 100 --odds 1.90 (your stake and your odds; add --bet 2 or --bet 3 for the other '
                       'trebles). It shows the treble and saves it once you say yes.'),
    ('Any other bet', 'Once, to start the list: python bet_ledger.py init. Then save each bet as a small file in '
                      'football_output_v2/.football_bets/ (the fields and an example are in '
                      'docs/recommendation-and-bet-tracking.md) and run: python bet_ledger.py add --file '
                      'football_output_v2/.football_bets/placed-bet.json'),
    ('See how they did', 'Run: python performance_excel.py --my-bets. It grades your bets with the results in your copy '
                         'of the project (git pull brings the newest) and saves your own copy of this workbook, with this sheet filled in, as '
                         'football_output_v2/.football_bets/football_performance_report.xlsx'),
    ('Why a separate copy', 'This workbook is published with the project, where anyone can read it. Your stakes and '
                            'results stay in a folder that is never published.'))


def how_to_record(sheet: xb.Sheet) -> None:
    sheet.title('My Bets: record the bets you place', 'A pick on a list is not a bet. This sheet only ever shows bets '
                                                      'you record yourself, and only in your own copy.', span=2)
    sheet.set_width(1, 30)
    sheet.set_width(2, 100)
    for row, (step, text) in enumerate(HOW_TO, start=4):
        plain(sheet, row, 1, step, bold=True, height=15 * math.ceil(len(text) / 95) + 8)
        plain(sheet, row, 2, text)
    nav(sheet, 4 + len(HOW_TO) + 1)


def bet_totals(bets: Mapping) -> List[List[Any]]:
    """Per currency (never combined): bets, settled, staked, profit and return."""
    rows = []
    for currency in bets['currencies']:
        own = [b for b in bets['bets'] if b['currency'] == currency]
        settled = [b for b in own if b['profit'] is not None]
        staked, profit = sum(b['stake'] for b in settled), sum(b['profit'] for b in settled)
        rows.append([currency, len(own), len(settled), staked, profit if settled else 'none settled',
                     profit / staked if settled else 'none settled'])
    return rows


def recommendation(bet: Mapping) -> List[Any]:
    """The lists, bet and price recommended on the bet's match."""
    found = bet['recommended']
    if not found:
        return ['placed before tracking started' if bet['before_start'] else 'not on either list', xb.MISSING, None]
    return [on_lists([p['list'] for p in found]) + ('' if bet['same_bet'] else ' (another bet)'), found[0]['bet'],
            found[0]['price']]


def treble_totals(trebles: Mapping) -> List[List[Any]]:
    """Per currency (never combined): Lucky trebles, settled, staked, returned and profit."""
    rows = []
    for currency in trebles['currencies']:
        own = [b for b in trebles['bets'] if b['currency'] == currency]
        settled = [b for b in own if b['profit'] is not None]
        money = [sum(b[k] for b in settled) if settled else 'none settled' for k in ('returned', 'profit')]
        rows.append([currency, len(own), len(settled), sum(b['stake'] for b in settled), *money])
    return rows


def treble_result(bet: Mapping) -> str:
    """The whole bet's result: a half-lost leg can cost part of the stake."""
    profit = bet['profit']
    if profit is None:
        return bet['state'] or 'not graded yet'
    return ('Lost' if bet['returned'] == 0 else 'Refund' if math.isclose(bet['returned'], bet['stake']) else
            'Won' if profit > 0 else 'Part lost')


def placed_trebles_section(s: xb.Sheet, trebles: Mapping, row: int) -> int:
    """The Lucky trebles really placed (treble_ledger.py), newest first; the next free row."""
    if 'problem' in trebles:
        s.note(row, f"Your Lucky trebles can't be read: {trebles['problem']}. Correct football_output_v2/.football_bets/"
                    'placed_trebles.json and run the command again.', 10, 'bad')
        return row + 2
    s.section(row, 'Lucky trebles: totals', 6)
    totals = s.table(row + 1, ['Currency', 'Trebles', 'Settled', 'Staked (settled)', 'Returned', 'Profit or loss'],
                     treble_totals(trebles), ['text', 'int', 'int', 'money', 'money', 'signed_money'], bold_first=True,
                     empty='no trebles recorded yet', reasons=REASONS, filters=False)
    row = totals.bottom + 2
    s.section(row, 'Lucky trebles you placed, newest first', 10)
    s.note(row + 1, "Settled like the Lucky trebles in the reports, with the picks' listed prices scaled to multiply to "
                    'your odds: a refunded pick counts at 1.00, a half-won or half-lost one in part.', 10)
    rows = [[xb.excel_time(min(leg['kickoff_utc'] for leg in b['legs'])), f"{data.bet_name(len(b['legs']))} {b['bet']}",
             data.bet_legs(b), b['stake'], b['currency'], b['odds'], b['listed_odds'], treble_result(b),
             or_text(b['returned'], 'not settled'), or_text(b['profit'], 'not settled')]
            for b in reversed(trebles['bets'])]
    table = s.table(row + 2, ['First kickoff (EAT)', 'Bet', 'Picks, at the listed prices', 'Stake', 'Currency', 'Your odds',
                              'Listed odds', 'Result', 'Returned', 'Profit or loss'], rows,
                    ['datetime', 'text', 'wrap', 'money', 'center', 'odds', 'odds', 'center', 'money', 'signed_money'],
                    empty='no trebles recorded yet', reasons=REASONS, filters=False,
                    widths={'First kickoff (EAT)': 22, 'Picks, at the listed prices': 70, 'Result': 20})
    results = table.column_range('Result')
    colour_results(s, results)
    s.highlight(results, 'half_bad', 'equals', 'Part lost')
    for part in (totals, table):
        colour_numbers(s, part.column_range('Profit or loss'))
    return table.bottom + 2


def single_bets_section(s: xb.Sheet, bets: Mapping, row: int) -> int:
    """The single bets (bet_ledger.py), newest first, beside the picks they came from; the next free row."""
    from asian_handicap import parse_label
    if 'problem' in bets:
        s.note(row, f"Your bet list can't be read: {bets['problem']}. Correct football_output_v2/.football_bets/"
                    'placed_bets.csv and run the command again.', 10, 'bad')
        return row + 2
    s.section(row, 'Single bets: totals', 6)
    totals = s.table(row + 1, ['Currency', 'Bets', 'Settled', 'Staked (settled)', 'Profit or loss', 'Return'],
                     bet_totals(bets), ['text', 'int', 'int', 'money', 'signed_money', 'signed_pct'], bold_first=True,
                     empty='no bets recorded yet', reasons=REASONS, filters=False)
    rows = []
    for b in reversed(bets['bets']):
        handicap = parse_label(b['market'])
        rows.append([xb.excel_time(b['kickoff_utc']), f"{b['home_team']} v {b['away_team']}",
                     data.bet_text(b['home_team'], b['away_team'], *handicap) if handicap else b['market'],
                     b['bookmaker'], b['offered_decimal_odds'], b['stake'], b['currency'],
                     b['score'] or 'no result yet', data.outcome(b['status']), or_text(b['profit'], 'not settled'),
                     or_text(b['return'], 'not settled'), b['balance'], *recommendation(b)])
    s.section(totals.bottom + 2, 'Single bets, newest first, beside the pick each came from', 15)
    table = s.table(totals.bottom + 3, ['Kickoff (EAT)', 'Match', 'Bet', 'Bookmaker', 'Price', 'Stake', 'Currency',
                                        'Score', 'Result', 'Profit or loss', 'Return', 'Running balance',
                                        'Recommended by', 'Recommended bet', 'Recommended price'], rows,
                    ['datetime', 'text', 'text', 'text', 'odds', 'money', 'center', 'center', 'center', 'signed_money',
                     'signed_pct', 'signed_money', 'text', 'text', 'odds'], empty='no bets recorded yet', reasons=REASONS,
                    widths={'Kickoff (EAT)': 22, 'Match': 34, 'Bet': 26, 'Bookmaker': 16, 'Price': 15, 'Stake': 12,
                            'Running balance': 14, 'Recommended by': 32, 'Recommended bet': 26,
                            'Recommended price': 15})
    colour_results(s, table.column_range('Result'))
    for part, header in ((totals, 'Profit or loss'), (totals, 'Return'), (table, 'Profit or loss'), (table, 'Return'),
                         (table, 'Running balance')):
        colour_numbers(s, part.column_range(header))
    return table.bottom + 2


def my_bets_sheet(book: xb.Book, ctx: Context, private: bool) -> None:
    import treble_ledger
    s = book.sheet('My Bets', xb.NAVY)
    trebles = treble_ledger.shown(ctx.root) if private else None
    bets = data.placed_bets(ctx.root, ctx.by_list, ctx.start) if private else None
    if trebles is None and bets is None:
        how_to_record(s)
        return
    s.title('My Bets: what you placed, and what came of it', f'Updated {ctx.updated}. Your own record, not checked with '
                                                             'the bookmaker. Currencies are never added together. Private: this copy is never published.',
            span=10)
    row = 4
    if trebles is not None:
        row = placed_trebles_section(s, trebles, row)
    if bets is not None:
        row = single_bets_section(s, bets, row)
    s.freeze = (2, 2)
    nav(s, row)


# --- Guide -------------------------------------------------------------------------------------------------------

def guide_rows(ctx: Context) -> List[Tuple[str, str]]:
    few, judge = ctx.settings['few'], ctx.settings['judge']
    return [
        ('Master', 'The main list: up to 15 Asian handicap picks from each forecast run, at Pinnacle prices.'),
        ('Lucky_Picks', "Up to nine picks drawn from the master's picks of the same run, with some luck in the draw, and "
                        'dealt at random into three trebles.'),
        ('Lucky set', 'The Lucky_Picks of one betting round. The set is fixed 20 minutes before its first kickoff and '
                      'stays the same until its last match has finished. Only those picks are counted.'),
        ('Lucky trebles', "A Lucky set's picks dealt at random into bets of three, each staked 1 unit at the recorded "
                          "prices; when a set is short, its last bet is a double or a single. One lost leg loses the "
                          'bet; a half-won leg pays half its price; a half-lost leg halves it; a refunded leg counts at '
                          '1.00.'),
        ('Lucky multibet', 'How Lucky sets drawn before the trebles are shown: all picks of a set on one 1-unit bet, '
                           'settled the same way, beside the same picks as singles at 1 unit each.'),
        ('Moved against', "Pinnacle's chance for the bet fell by half a point or more between its earliest recorded "
                          'price and the run. Such picks stay on the lists since 22 Dec 2026; the Dashboard shows how '
                          'they do beside the rest.'),
        ('Skipped (price moved)', 'A pick left out of the master, and so of Lucky_Picks, on 19-22 Dec 2026, when a '
                                  'price move against the bet (a point, then half a point) kept it off. "Return if '
                                  'bet" is what 1 unit on it would have made.'),
        ('Match by match, offer by offer', 'Skipped picks are counted two ways. Match by match is the fair comparison: '
                                           'one pick per match on both sides, and a match the master still bet on '
                                           'another line is not counted as skipped. Offer by offer counts every '
                                           'skipped line, so one match can appear more than once.'),
        ('Price move (points)', "How far Pinnacle's chance for the bet moved, in percentage points, from its earliest "
                                'recorded price to the run. Below zero: against the bet.'),
        ('Lost against predicted', 'The first box on the Dashboard. It adds up the chance to lose that each '
                                         'pick had before kickoff and compares it with the picks that lost. An alarm '
                                         'comes on when far more were lost than luck explains, and stays on until it is '
                                         'cleared. "Alarm value" is how far the count is above the prediction, allowing '
                                         'for luck; below zero means fewer lost than predicted.'),
        ('One pick per match', 'Each list counts a match once: for the master, the pick of its last run before kickoff; '
                               'for Lucky_Picks, the pick in its set.'),
        ('Asian handicap line', "Goals added to the backed team's score before the bet is settled. Arsenal -0.50 must "
                                'win; Arsenal +1.00 loses only by two goals or more.'),
        ('Plus line', 'The backed team starts at least a quarter of a goal ahead: +0.25, +0.50, +1.00 and so on.'),
        ('Other line', 'AH 0 and every minus line.'),
        ('AH 0', 'No goals added. The bet wins if the team wins and loses if it loses; a draw returns the stake.'),
        ('Refund', 'The stake comes back: nothing won, nothing lost.'),
        ('Half won, half lost', 'On quarter lines (such as +0.25 or -0.75) half the stake can win or lose while the other '
                                'half is refunded. They count as won and lost; the return shows the half.'),
        ('No-loss', 'The bet won, half won or was refunded: no money lost. The no-loss rate is the share of graded picks '
                    'that did that.'),
        ('Predicted no-loss', 'The chance of no loss given to the pick before kickoff. If picks go as predicted, the '
                              'no-loss rate ends up close to it.'),
        ('Units', 'Profit with 1 unit staked on every pick. +3.20 means 3.2 stakes won.'),
        ('Return per bet', 'Units divided by graded picks. +2.0% means 0.02 won for every 1.00 staked.'),
        ('CLV', "Closing-line value: the price taken against Pinnacle's last price before kickoff. Above zero, the "
                'price was better than the final one. Over many picks it shows skill sooner than results do.'),
        ('In totals only', 'Matches inside a locked test period show no CLV of their own; they count in the totals.'),
        ('Draw group', 'The order Lucky_Picks draws from. Research-backed (since the trebles): both of our views back a '
                       'pick with at least a 75% chance of no loss; drawn first. Research-confirmed (since 20 Dec 2026): '
                       'our research view sits 0 to 4 points above the market view on the pick; drawn second. Tier 1: both of our views like the '
                       'pick. Tier 2: the market view likes it. Tier 3: the research view brought it in. Fill (since '
                       'the trebles): under a 75% chance of no loss; drawn last. "Plus" and "other" are the line '
                       'groups.'),
        ('Master tier', 'Safe: at least a 75% chance of no loss, the only tier since 22 Dec 2026: a short list stays '
                        'short. Fill: added before then to complete the list. Risky fill: added with a lower chance.'),
        ('Heads-up', 'Facts collected before kickoff (rest, injuries, price moves): in favour, against, mixed, or '
                     'nothing either way. They never change a pick.'),
        ('Graded', 'The match is finished and its result is verified.'),
        ('Too early to judge', f'Under about {judge} graded picks, luck can hide the true picture.'),
        ('Too few to judge', f'A group with under {few} graded picks. Its figures are grey: do not act on them.'),
        ('Range (95%)', 'Where the true figure probably lies, given the number of picks. A return range that includes 0% '
                        'means no proven profit or loss.'),
        ('Schedule', 'What is firing now, then everything with a date, soonest first: the dates you fixed, and the next '
                     'checks and reviews of the reports. The front page and the Dashboard show its next three rows under "Due next".'),
        (' / '.join(plan.KINDS), f'{plan.DO}: yours to do. An alarm stays until it stops firing; a date, until you have it '
                                 'marked done; the January ladder check, until its results are saved. '
                                 f'{plan.LOOK}: something that happens by itself. It leaves a '
                                 'week after its date.'),
        ('Schedule status', 'As of the last review. Now: it is under "Anything firing" on the front page. Overdue: a thing to do whose day has passed. Today: its day, or a period '
                            'that is running. This week: within the next seven days, or passed less than a week ago. '
                            'Coming: later.'),
        ('Reviews', 'Questions with an agreed number of picks to wait for. DUE means it is time to look; nothing changes '
                    'by itself.'),
        (IN_A_ROW, 'The latest wins or losses in a row. Refunds are passed over.'),
        ('Times', 'All times are Nairobi time (EAT).')]


def reviews_sheet(book: xb.Book, ctx: Context) -> None:
    """Every rollback trigger, review and alarm (trigger_table.py), in plain names."""
    import trigger_table as tt
    s = book.sheet('Reviews', xb.NAVY)
    s.title('Every trigger and review', f'Updated {ctx.updated}. What is watched, how far it is and what you would change '
                                        'if it fired. Nothing switches by itself: you decide.', span=len(tt.COLUMNS))
    found = tt.rows(ctx.root)
    s.note(3, tt.summary_line(found) + f' {tt.PACE_NOTE} The exact settings: the '
              'same table in the weekly file.', len(tt.COLUMNS), 'info')
    book.define('triggers_firing', s, 3, 1)
    widths = dict(zip(tt.COLUMNS, (34, 52, 23, 42, 38, 21, 46)))
    table = s.table(4, list(tt.COLUMNS), [[r[c] for c in tt.COLUMNS] for r in found], ['wrap'] * len(tt.COLUMNS),
                    widths=widths, bold_first=True, freeze_columns=1, filters=False)
    for i, r in enumerate(found, start=table.top + 1):
        s.heights[i] = 14 * max(math.ceil(len(r[c]) / (widths[c] - 4)) for c in tt.COLUMNS) + 4
    status = table.column_range('Status')
    for text in (tt.FIRING, tt.DUE):
        s.highlight(status, 'bad', 'equals', text)
    s.highlight(table.column_range('Can it still finish?'), 'warn', 'begins', 'not so far')
    nav(s, table.bottom + 2)


def guide_sheet(book: xb.Book, ctx: Context) -> None:
    s = book.sheet('Guide', xb.NAVY)
    s.title('Guide: what the words mean', 'Plain meanings of the words used on the other sheets.', span=2)
    table = s.table(4, ['Word', 'What it means'], guide_rows(ctx), ['text', 'wrap'],
                    widths={'Word': 26, 'What it means': 105}, bold_first=True, freeze_columns=1, filters=False)
    nav(s, table.bottom + 2)


# --- the workbook ------------------------------------------------------------------------------------------------

def build(root: Path, metrics: Optional[dict] = None, health: Optional[dict] = None, private: bool = False) -> xb.Book:
    from performance_report_technical import technical_sheet
    ctx, book = Context(root, metrics, health), xb.Book()
    dashboard(book, ctx)
    schedule_sheet(book, ctx)
    picks_sheet(book, ctx)
    losses_sheet(book, ctx)
    weekly_sheet(book, ctx)
    breakdowns_sheet(book, ctx)
    my_bets_sheet(book, ctx, private)
    reviews_sheet(book, ctx)
    technical_sheet(book, ctx)
    guide_sheet(book, ctx)
    return book


def write_private(root: Path, metrics: Optional[dict] = None, health: Optional[dict] = None) -> Path:
    """The git-ignored copy with the placed bets."""
    return build(root, metrics, health, private=True).save(data.private_copy(root, REPORT_NAME), 'the command')


def write(root: Path, destination: Path, metrics: Optional[dict] = None, health: Optional[dict] = None) -> Path:
    """The published workbook (never a placed bet in it) and, with any placed bet recorded, the private copy."""
    from bet_ledger import recorded
    path = build(root, metrics, health).save(destination, 'the performance review')
    if recorded(root):
        try:
            write_private(root, metrics, health)
        except PermissionError as exc:  # open in Excel: the published workbook is already written
            warnings.warn(str(exc))
    return path
