"""The front page: the two lists Paul bets, on one screen (Paul, 23 Dec 2026; report only).

evaluation/trigger_review/report.md, section C5. Four blocks, in this order:

  1. Lost against predicted   one row each for the master and Lucky_Picks (lost_pick_alarms.py)
  2. Lucky trebles            settled, won, lost, units, and lost per 100 beside past seasons (lucky_multibet.py)
  3. Anything firing          what is firing or due, with what to do (trigger_table.py)
  4. Due next                 the next three dates of the trigger table

`figures` reads what the review has already saved, once, for all three places that show the blocks:

  performance/README.md       the front page (write), with links to everything else
  the newest weekly file      the same blocks at its top, with an alarm's steps in full (weekly_lines)
  the workbook's Dashboard    performance_report_layout.front_blocks

Everything the front page used to hold is in performance/full_report.md (performance_tracking.report). Most of the
matches are in locked holdouts, so these blocks hold totals only: never a match, a league or a line. Placed bets are
private and nothing here reads them. Nothing decides or switches anything. Standard library only.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, List, Mapping, Optional, Sequence

import lost_pick_alarms as alarms
import lucky_multibet
import trigger_table as tt
from excel_book import eat_text

PAGE, REPORT = 'README.md', 'full_report.md'
TITLE = 'Master and Lucky_Picks'
LOST, TREBLES, FIRING, DUE = HEADINGS = ('Lost against predicted', 'Lucky trebles', 'Anything firing', 'Due next')
LISTS = {'master': 'Lost picks, master', 'lucky': 'Lost picks, Lucky_Picks'}  # the alarm -> its row in the trigger table
ALARM_ROWS = {'Lost picks, cagey list': 'cagey', **{name: key for key, name in LISTS.items()}}
# Lucky bets lost per 100 on past seasons under the live rule (lucky-picks-v13 on the master without the price-drift skip
# and the fill below 0.75): 40.7 on August 2022 to June 2025 and 40.1 on July 2025 to 15 January 2026, short bets
# included, as they are here (evaluation/pipeline_tightening/results_e.json, PAST_KEY). A rule change needs new figures.
PAST_LOST = (40, 41)
PAST_KEY = ('after_part_d', 'master neither, no drift check')
LOST_COLUMNS = ('List', 'Graded picks', 'Lost', 'Predicted lost', 'Alarm value', 'Fires above', 'Next check')
TREBLE_COLUMNS = ('Settled', 'Won', 'Lost', 'Units', 'Lost per 100', 'Past seasons, lost per 100')
DUE_COLUMNS = ('When', 'What', 'So far')
SHOWN_DATES = 3
UNAVAILABLE = '**The front page could not be made in this review**'
EVEN = 1e-6  # a bet back at its stake within rounding is neither won nor lost, as in the study behind PAST_LOST


def _day(when: datetime) -> str:
    return f'{when:%d %b %Y}'.lstrip('0')


# --- the four blocks' figures -----------------------------------------------------------------------------------------

def lost_rows(info: Mapping, dates: Mapping[str, Mapping]) -> List[dict]:
    """LOST_COLUMNS for the master and Lucky_Picks, with `on`. An alarm that is on shows the check that fired."""
    out = []
    for key, trigger in LISTS.items():
        found = (info.get('alarms') or {}).get(key)
        if not found:
            continue
        on = found['on']
        shown, when = on or found, (dates.get(trigger) or {}).get('date')
        check = ('none until you clear the alarm' if on else f"at {found['next_check']} picks, "
                 + (f'about {_day(when)}' if when else 'too early to say when'))
        value, line = shown.get('value'), shown.get('line')
        out.append({**dict(zip(LOST_COLUMNS, (
            found['name'], shown['picks'] if on else found['counted'], shown['lost'], f"{shown['predicted_lost']:.1f}",
            '—' if value is None else f'{value:+.2f}', '—' if line is None else f'{line:.2f}', check))), 'on': bool(on)})
    return out


def treble_totals(bets: Sequence[Mapping]) -> dict:
    """The settled Lucky bets at 1 unit each: lost means less than the stake came back, as in PAST_LOST."""
    settled = [b for b in bets if b['state'] == lucky_multibet.SETTLED]
    won, lost = (sum(sign * b['return'] > EVEN for b in settled) for sign in (1, -1))
    return {'settled': len(settled), 'won': won, 'lost': lost, 'even': len(settled) - won - lost,
            'units': sum(b['return'] for b in settled), 'waiting': sum(b['state'] == lucky_multibet.WAITING for b in bets),
            'since': min((str(b['set_start_utc']) for b in settled), default=None)}


def figures(root: Path) -> dict:
    """Everything the blocks show, read once from the review's saved files."""
    src = tt.Sources(root)
    table = tt.rows(root)
    info = src.edge.get(alarms.KEY) or {}
    trebles = treble_totals((src.edge.get(lucky_multibet.KEY) or {}).get('bets') or [])
    dated = sorted((r for r in table if r['date']), key=lambda r: r['date'])  # equal dates keep the table's order
    edge, health = (tt._utc(found.get('reviewed_at_utc')) for found in (src.edge, src.health))
    return {'updated': health or edge, 'info': info, 'lost': lost_rows(info, {r['Trigger']: r for r in table}),
            'trebles': trebles, 'firing': [r for r in table if r['firing']], 'dates': dated[:SHOWN_DATES],
            'missing': [r['Trigger'] for r in table if r['Status'] == tt.NOT_RECORDED],
            'older': edge if edge and health and edge < health else None}  # the lists' review failed: its last figures


# --- in words ---------------------------------------------------------------------------------------------------------

def lost_note(found: Mapping) -> str:
    """Under block 1, or what stands in its place when the alarms have no figures."""
    info = found['info']
    if info.get('unavailable'):
        return ('The lost-pick alarms could not be worked out in this review, so nothing is watching the lost picks until '
                f"this is fixed: {info['unavailable']}")
    if not found['lost']:
        return 'No figures in this review.'
    since = {name: _day(tt._utc(info['alarms'][key]['count_from_utc'])) for key, name in
             (('master', 'the master'), ('lucky', 'Lucky_Picks')) if key in info['alarms']}
    days = sorted(set(since.values()))
    counting = (f'Counting since {days[0]}' if len(days) == 1 else
                'Counting since ' + ' and '.join(f'{day} ({name})' for name, day in since.items()))
    return (f'{counting}. A lost pick ended below zero; a refund is not a loss. The alarm is judged only at its checks: in '
            'between, its value just shows where the count stands.')


def treble_row(t: Mapping) -> tuple:
    settled = t['settled']
    return (settled, t['won'], t['lost'], f"{t['units']:+.2f}" if settled else '—',
            f"{100 * t['lost'] / settled:.0f}" if settled else '—', f'{PAST_LOST[0]} to {PAST_LOST[1]}')


def treble_note(t: Mapping) -> str:
    since = f"Since {_day(tt._utc(t['since']))}, 1 unit" if t['since'] else 'No bet has settled yet. 1 unit'
    text = f'{since} per bet at the listed prices; a short set\'s last bet is a double or a single.'
    if t['even']:
        text += f" {t['even']} came back at the stake: neither won nor lost."
    return text + (f" {t['waiting']} waiting for results." if t['waiting'] else '')


def due_row(row: Mapping) -> tuple:
    """A check Paul runs himself shows its command, and the first day it may be run."""
    what = f"run {row['command']}" if row['command'] else 'next check' if row['kind'] == tt.ALARM else 'judged once'
    return (f"{'from' if row['command'] else 'about'} {_day(row['date'])}", f"{row['Trigger']}: {what}", row['counted'] or '—')


def missing_line(found: Mapping) -> str:
    return ('Not worked out in this review, so nothing is watching: ' + ', '.join(found['missing']) + '.'
            if found['missing'] else '')


def older_line(found: Mapping) -> str:
    return (f"The figures below are from the review of {eat_text(found['older'])}: this review could not work them out."
            if found['older'] else '')


# --- the front page and the weekly file -------------------------------------------------------------------------------

def _clean(value: Any) -> str:
    return str(value).replace('|', '/').replace('\n', ' ')


def _table(columns: Sequence[str], rows: Sequence[Sequence[Any]], left: Sequence[str]) -> List[str]:
    return ['| ' + ' | '.join(columns) + ' |', '|' + ''.join('---|' if c in left else '---:|' for c in columns),
            *('| ' + ' | '.join(_clean(v) for v in row) + ' |' for row in rows)]


def firing_lines(found: Mapping, steps_in: Optional[str]) -> List[str]:
    """One bullet per trigger that is firing or due, with what to do. `steps_in`: the file that holds a lost-pick alarm's
    steps in full; None for that file itself, which shows them here."""
    out = []
    for r in found['firing']:
        where = '' if r['setting'] == tt.NOTHING or r['Trigger'] in ALARM_ROWS else f" ({r['setting']})"
        steps = f' The steps: [this week]({steps_in}).' if steps_in and r['Trigger'] in ALARM_ROWS else ''
        out.append(f"- **{_clean(r['Trigger'])}: {r['Status']}.** {_clean(r['Progress']).rstrip('.')}. "
                   f"**What to do:** {_clean(r['If it fires, you would'])}{where}.{steps}")
    out = out or ['Nothing.']
    if found['missing']:
        out += ['', f'**{missing_line(found)}**']
    if steps_in is None and any(r['Trigger'] in ALARM_ROWS for r in found['firing']):
        out += ['', *alarms.on_lines(found['info'])]
    return [*out, ''] if out[-1] else out


def blocks(found: Mapping, level: str, steps_in: Optional[str]) -> List[str]:
    heading = lambda text: [f'{level} {text}', '']
    lost = _table(LOST_COLUMNS, [[f'**{r[c]}**' if r['on'] and c == 'Alarm value' else r[c] for c in LOST_COLUMNS]
                                 for r in found['lost']], ('List', 'Next check'))
    notes = alarms.notes(found['info'], tuple(LISTS)) if found['lost'] else []
    due = (_table(DUE_COLUMNS, [due_row(r) for r in found['dates']], DUE_COLUMNS) if found['dates'] else
           ['No date yet: too early to say.'])
    return [*([f'**{older_line(found)}**', ''] if found['older'] else []),
            *heading(LOST), *([*lost, ''] if found['lost'] else []), lost_note(found), '', *(f'- {n}' for n in notes),
            *([''] if notes else []),
            *heading(TREBLES), *_table(TREBLE_COLUMNS, [treble_row(found['trebles'])], ()), '',
            treble_note(found['trebles']), '',
            *heading(FIRING), *firing_lines(found, steps_in),
            *heading(DUE), *due, '']


def newest_week(root: Path) -> Optional[str]:
    return max((f'weekly/{p.name}' for p in (Path(root) / 'performance' / 'weekly').glob('*.md')), default=None)


def links(root: Path) -> str:
    week = newest_week(root)
    return ' · '.join([*([f'[this week]({week})'] if week else []), f'[full report]({REPORT})',
                       f'[every trigger]({REPORT}#every-trigger-and-review)',
                       '[workbook](../readable/football_performance_report.xlsx)'])


def lines(root: Path) -> List[str]:
    """performance/README.md."""
    found = figures(root)
    return [f'# {TITLE}', '', f"Updated {eat_text(found['updated'])}. Nothing switches by itself: you decide. More: {links(root)}",
            '', *blocks(found, '##', newest_week(root))]


def weekly_lines(root: Path) -> List[str]:
    """The same four blocks under one heading, for the top of the newest weekly file."""
    return [f'## {TITLE}', '', *blocks(figures(root), '###', None)]


def _save(root: Path, text: Sequence[str]) -> None:
    (Path(root) / 'performance' / PAGE).write_text('\n'.join(text), encoding='utf-8', newline='\n')


def write(root: Path) -> None:
    _save(root, lines(root))


def write_unavailable(root: Path, clock: datetime, error: Exception) -> None:
    """In place of a page that failed, so the last review's never passes for this one's."""
    _save(root, [f'# {TITLE}', '', f'{UNAVAILABLE} ({eat_text(clock)}): {type(error).__name__}: {_clean(error)}. Nothing on '
                 'your lists changed.', '', f'Everything else: {links(root)}', ''])
