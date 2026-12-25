"""What Paul has to do and what to look out for, in date order (Paul, 25 Dec 2026; report only).

One list, shown on the workbook's Schedule tab (performance_report_layout.schedule_sheet) and, its next three rows, under
"Due next" on the front page (front_page.py). The dates come from two places, so none is kept twice:

  schedule.json        the fixed dates. "Add to my schedule" and "mark done" are edits to it.
  trigger_table.rows   the next checks, the reviews and the January ladder check, worked out again at each review.

What "Anything firing" shows on the front page is at the top, as a "Do" row for now, with the same step, until it stops. The
ladder check keeps its one row, dated, on its day too. A "Do" row stays until schedule.json has its `done` day; the ladder
check's, until its results are committed. A "Look out for" row leaves a week after its (last) date. Every day and time is
Nairobi's, and a row's status is as of the review.

The workbook is public and most matches are in locked test periods: a trigger's row holds its counts only, `load` refuses a
fixed date that names a stake, a balance or a score, and nothing here reads a placed bet. Nothing decides anything.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
import re
from typing import Any, List, Mapping, Optional, Sequence

import trigger_table as tt
from excel_book import EAT, to_eat

FILE = Path(__file__).resolve().with_name('schedule.json')
KINDS = DO, LOOK = 'Do', 'Look out for'
STATUSES = NOW, OVERDUE, TODAY, THIS_WEEK, COMING = 'Now', 'Overdue', 'Today', 'This week', 'Coming'
COLUMNS = WHEN, KIND, WHAT, STEP, STATUS = 'When (Nairobi time)', 'Kind', 'What', 'What you do', 'Status'
WEEK = 7  # days: "This week" is the next seven, and a "Look out for" row leaves this long after its date
NOTHING = 'Nothing to do this week'
FIRST = datetime(1, 1, 2, tzinfo=EAT)  # what is firing comes before every date
ROUTINE = (
    ('Match day', 'Start a forecast run shortly before the first kickoff and check it is green. Record each bet before its '
                  'first kickoff (steps on My Bets).'),
    ('Next morning', 'Read "Anything firing" on the front page.'),
    ('Monday', "Read last week's report."))
NEEDED, OPTIONAL = {'date', 'kind', 'what', 'do'}, {'time', 'to', 'also', 'done'}
# What a public file may not say: a placed bet's money, or a score (so a day is written in words: 18 February).
REFUSED = re.compile(r'football_bets|\b(?:stakes?|staked|balance|bankroll|kes|ksh|usd|eur|gbp)\b|[$€£]|'
                     r'\b\d{1,2} ?[-–] ?\d{1,2}\b', re.I)


# --- the fixed dates ---------------------------------------------------------------------------------------------------

def _day(value: Any) -> date:
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d\d-\d\d', value):
        raise ValueError(f'{value!r} is not a day like 2027-02-06')
    return date.fromisoformat(value)


def _entry(found: Any) -> dict:
    """One fixed date, checked: its days in order, whether they are a period, its time, texts and whether it is done."""
    if not isinstance(found, dict) or not NEEDED <= set(found) <= NEEDED | OPTIONAL:
        raise ValueError(f'needs {", ".join(sorted(NEEDED))} and may have {", ".join(sorted(OPTIONAL))}')
    if found['kind'] not in KINDS:
        raise ValueError(f'kind must be {DO} or {LOOK}')
    for key in ('what', 'do'):
        if not isinstance(found[key], str) or not found[key].strip():
            raise ValueError(f'{key} is empty')
        if REFUSED.search(found[key]):
            raise ValueError(f'{key} names a stake, a balance or a score, and this file is public')
    if ('to' in found) + ('also' in found) + ('time' in found) > 1:
        raise ValueError('has more than one of time, to and also')
    also = found.get('also', [])
    if not isinstance(also, list):
        raise ValueError('also must be a list of days')
    days = [_day(d) for d in (found['date'], *([found['to']] if 'to' in found else also))]
    if days != sorted(set(days)):
        raise ValueError('its days are not in order')
    if 'time' in found and not re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d', str(found['time'])):
        raise ValueError(f"{found['time']!r} is not a time like 07:00")
    if 'done' in found:
        _day(found['done'])
    return {'days': days, 'period': 'to' in found, 'time': found.get('time'), 'kind': found['kind'], 'what': found['what'],
            'step': found['do'], 'done': 'done' in found}


def load(path: Optional[Path] = None) -> List[dict]:
    """The entries of schedule.json; ValueError naming the first one that is wrong."""
    entries = json.loads((path or FILE).read_text(encoding='utf-8'))
    entries = entries.get('entries') if isinstance(entries, dict) else None
    if not isinstance(entries, list):
        raise ValueError('it has no list of entries')
    out = []
    for number, found in enumerate(entries, start=1):
        try:
            out.append(_entry(found))
        except ValueError as exc:
            raise ValueError(f'entry {number}: {exc}') from None
    return out


# --- in words ----------------------------------------------------------------------------------------------------------

def day_text(when: date, year: bool = True) -> str:
    return f'{when.day} {when:%b %Y}' if year else f'{when.day} {when:%b}'


def when_text(days: Sequence[date], period: bool, at: Optional[str]) -> str:
    """'26 Dec 2026, 07:00', '21 Mar to 2 Apr 2027' or '26 May, 29 May and 5 Jun 2027'."""
    *early, last = days
    if not early:
        return day_text(last) + (f', {at}' if at else '')
    early_text = ', '.join(day_text(d, d.year != last.year) for d in early)
    return f"{early_text} {'to' if period else 'and'} {day_text(last)}"


def status(kind: str, days: Sequence[date], period: bool, today: Optional[date]) -> str:
    """As of `today`; a "Look out for" whose date has passed is never overdue: it is this week's until it leaves."""
    if today is None:  # no review yet
        return COMING
    if today > days[-1]:
        return OVERDUE if kind == DO else THIS_WEEK
    if today in days or (period and days[0] < today):
        return TODAY
    return THIS_WEEK if min(d for d in days if d > today) - today <= timedelta(days=WEEK) else COMING


def headline(rows: Sequence[Mapping]) -> str:
    """The line above the table: how many things to do this week, those for now and the overdue ones among them."""
    due = [r[STATUS] for r in rows if r[KIND] == DO and r[STATUS] != COMING]
    urgent = ', '.join(f'{due.count(s)} {s.lower()}' for s in (NOW, OVERDUE) if s in due)
    return (f"{len(due)} thing{'' if len(due) == 1 else 's'} to do this week" + (f' ({urgent})' if urgent else '')
            if due else NOTHING)


# --- the list ----------------------------------------------------------------------------------------------------------

def _row(when: str, kind: str, what: str, step: str, start: datetime, days: Sequence[date], period: bool,
         today: Optional[date], above: bool = False) -> dict:
    return {WHEN: when, KIND: kind, WHAT: what, STEP: step, STATUS: status(kind, days, period, today), 'start': start,
            'last': days[-1], 'next': not above and (kind == DO or today is None or days[-1] >= today)}


def _fixed(found: Mapping, today: Optional[date]) -> dict:
    start = datetime.combine(found['days'][0], time.fromisoformat(found['time'] or '00:00'), EAT)
    return _row(when_text(found['days'], found['period'], found['time']), found['kind'], found['what'], found['step'], start,
                found['days'], found['period'], today)


def _capital(text: str) -> str:
    return text[0].upper() + text[1:]


def _from_trigger(row: Mapping, today: Optional[date]) -> Optional[dict]:
    """The row of a trigger that is firing or has a date. One with a command is Paul's to run, from its day until its results
    are committed, always in its one dated row; the reports judge the others by themselves."""
    own, switch = bool(row['command']), row['If it fires, you would']
    if row['firing'] and not own:  # its name alone: the figures are on the front page
        return {WHEN: NOW, KIND: DO, WHAT: row['Trigger'], STEP: f'{_capital(tt.what_to_do(row))}.', STATUS: NOW,
                'start': FIRST, 'last': None, 'next': False}
    when = to_eat(row['due_from'] or row['date'])
    if when is None:
        return None
    what = row['Trigger'] + ('' if own else ': next check' if row['kind'] == tt.ALARM else ': judged once')
    step = (f'{_capital(switch)}. Then ask Claude Code to commit the results: this row stays until they are.'
            if own else f"Nothing: the reports judge it. If it fires: {switch.replace(': ', ', ')}.")
    return _row(f"{'from' if own else 'about'} {day_text(when)}", DO if own else LOOK,
                what + (f" ({row['counted']})" if row['counted'] else ''), step, when, [when.date()], False, today,
                above=row['firing'])


def figures(root: Path, table: Optional[Sequence[Mapping]] = None) -> dict:
    """{'rows', 'problem'}: COLUMNS for each open row, what is firing and then soonest first, with `next`: whether "Due next" may show it (not a date
    that has passed with nothing to do, nor what "Anything firing" already shows). `table`: trigger_table.rows, when already
    read. A schedule.json that can't be read is `problem`, and the dates of the trigger table are still shown."""
    src = tt.Sources(root)
    reviewed = [t for t in (to_eat(f.get('reviewed_at_utc')) for f in (src.edge, src.health)) if t]
    today = max(reviewed).date() if reviewed else None
    try:
        fixed, problem = load(), ''
    except (OSError, ValueError) as exc:
        fixed, problem = [], f"schedule.json can't be read, so its dates are missing: {exc}"
    rows = [_fixed(e, today) for e in fixed if not e['done']]
    rows += filter(None, (_from_trigger(r, today) for r in (tt.rows(root) if table is None else table)))
    stays = lambda r: r[KIND] == DO or today is None or today - r['last'] < timedelta(days=WEEK)
    return {'rows': sorted(filter(stays, rows), key=lambda r: r['start']), 'problem': problem}
