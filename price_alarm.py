"""The price alarm: are the prices the lists take ending up below Pinnacle's closing prices? (Paul, 22 Dec 2026; report
only.) Rule 4 of evaluation/trigger_review/report.md, whose sizes and lines are used as written there and are not to be
tuned on live results. It replaced a check of the closing price after Pinnacle's margin, which is below zero whenever
prices do not move.

  measure   the price taken divided by Pinnacle's closing price for the same line, minus 1 (`raw_clv` of the CLV
            scoreboard's own per-pick rows): both prices hold the margin, so it cancels
  lists     the value list and the cagey list. The cagey list covers the master, and Lucky_Picks is drawn from the master
  checks    at SIZES graded picks with a closing price in kickoff order, on exactly that many, and never before MIN_WEEKS
            weeks with picks (then on the first picks that reach them). A check is judged in the first report that has its
            picks and is saved: a later result never judges it again. The count starts again each 1 August
  fires     when the mean is MEAN or lower and more than ERRORS standard errors below zero, whole kickoff weeks as the unit

An alarm is on from the check that fired until the next check says otherwise, or 1 August. No setting fixes it: check how
old the quotes are and how long before kickoff the bets are placed. Nothing here changes a pick, a price or a list.

Saved between reports in performance/price_alarm.json. Most of these matches are in locked holdouts, so that file and the
reports hold totals only: never a match, a league or a line. Shown in the weekly price-edge report and as two rows of
the trigger table.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from typing import Iterable, List, Mapping, Optional, Sequence, Tuple

from excel_book import parse_utc
from lost_pick_alarms import PACE
from one_time_reviews import first_enough, standard_error

KEY = 'price_alarm'
STATE = Path('performance') / 'price_alarm.json'
HEADING = '## Prices taken against Pinnacle\'s closing prices'
BANNER = 'PRICE ALARM'
SIZES = (300, 600, 1200)
MIN_WEEKS = 3
MEAN = -.005
ERRORS = 2.85
START = datetime(2026, 11, 3, tzinfo=timezone.utc)  # the first graded picks: this season's pace counts from here
SEASON_MONTH = 8  # 1 August
WHAT_TO_DO = 'check how old the quotes are and how long before kickoff you bet'


@dataclass(frozen=True)
class Watched:
    key: str
    name: str
    scoreboard: str  # the list's name in the CLV scoreboard's rows


LISTS = (Watched('value', 'Value list', 'research list'), Watched('cagey', 'Cagey list', 'cagey tier'))


def season_start(clock: datetime) -> datetime:
    return datetime(clock.year - (clock.month < SEASON_MONTH), SEASON_MONTH, 1, tzinfo=timezone.utc)


def priced(items: Iterable[Mapping], name: str, since: datetime) -> List[Mapping]:
    """The list's graded picks with a raw closing price that kicked off since `since`, in kickoff order."""
    found = [i for i in items if i['list'] == name and i['raw_clv'] is not None and i['week']
             and (kickoff := parse_utc(i['kickoff_utc'])) is not None and kickoff >= since]
    return sorted(found, key=lambda i: (str(parse_utc(i['kickoff_utc'])), i['fixture_key'], str(i['market'])))


def check(picks: Sequence[Mapping]) -> dict:
    values, weeks = [i['raw_clv'] for i in picks], [i['week'] for i in picks]
    mean, error = math.fsum(values) / len(values), standard_error(values, weeks)
    return {'picks': len(picks), 'weeks': len(set(weeks)), 'mean': round(mean, 6),
            'standard_error': None if error is None else round(error, 6),
            'fired': bool(error is not None and mean <= MEAN and mean < -ERRORS * error)}


def update(watched: Watched, saved: Mapping, items: Iterable[Mapping], clock: datetime) -> Tuple[dict, dict]:
    """(this review's figures, what to save) of one list: every check that has its picks and was not judged before this
    season is judged and added."""
    checks, since = list(saved.get('checks') or []), season_start(clock)
    picks = priced(items, watched.scoreboard, since)
    judged = [c for c in checks if c['count_from_utc'] == since.isoformat()]
    for size in SIZES[len(judged):]:
        cut = first_enough([i['week'] for i in picks], size, MIN_WEEKS)
        if cut is None:
            break
        found = {'count_from_utc': since.isoformat(), 'judged_at_utc': clock.isoformat(), 'at': size, **check(picks[:cut])}
        checks.append(found)
        judged.append(found)
    return {'name': watched.name, 'count_from_utc': since.isoformat(), 'picks': len(picks),
            'recent_picks': len(priced(items, watched.scoreboard, clock - PACE)),
            'weeks': len({i['week'] for i in picks}),
            'mean': round(math.fsum(i['raw_clv'] for i in picks) / len(picks), 6) if picks else None,
            'next_check': SIZES[len(judged)] if len(judged) < len(SIZES) else None,
            'last_check': judged[-1] if judged else None}, {'checks': checks}


def review(root: Path, items: Iterable[Mapping], clock: datetime) -> Tuple[dict, dict]:
    """(the section's figures, the file to save). `items`: the CLV scoreboard's per-pick rows (clv_scoreboard.items_for)."""
    path, items = Path(root) / STATE, list(items)
    saved = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}   # an unreadable file stops here
    figures, state = {}, {}
    for watched in LISTS:
        figures[watched.key], state[watched.key] = update(watched, saved.get(watched.key) or {}, items, clock)
    return {'reviewed_at_utc': clock.isoformat(), 'lists': figures}, state


# --- what the reports say ------------------------------------------------------------------------------------------

def is_on(found: Mapping) -> bool:
    return bool(found['last_check'] and found['last_check']['fired'])


def _pct(value: float) -> str:
    return f'{round(100 * value, 2) + 0.0:+.2f}%'  # never "-0.00%"


def check_text(last: Mapping) -> str:
    error = last['standard_error']
    return (f"{_pct(last['mean'])} over {last['picks']} picks and {last['weeks']} weeks"
            + ('' if not error else f", {last['mean'] / error:+.2f} standard errors from zero"))


def fired_line(found: Mapping) -> str:
    return (f"the prices taken were {check_text(found['last_check'])}. It fires at {_pct(MEAN)} or lower and more than "
            f'{ERRORS} standard errors below zero')


def alert(info: Optional[Mapping]) -> List[str]:
    out = []
    for watched in LISTS:
        found = ((info or {}).get('lists') or {}).get(watched.key)
        if found and is_on(found):
            out += [f"> **{BANNER}: {watched.name}**: {fired_line(found)}. What to do: {WHAT_TO_DO}. No setting fixes "
                    'this.', '']
    return out


def lines(info: Optional[Mapping]) -> List[str]:
    """The weekly price-edge report's section; nothing for a review from before it."""
    if not info:
        return []
    if info.get('unavailable'):
        return [HEADING, '', f"> **The price alarm could not be worked out in this review**: {info['unavailable']}.", '']
    out = [HEADING, '', "The price taken divided by Pinnacle's closing price for the same line, minus 1, so Pinnacle's margin "
           f'cancels. Checked at {SIZES[0]}, {SIZES[1]} and {SIZES[2]:,} graded picks with a closing price, never before '
           f'{MIN_WEEKS} weeks, and the count starts again on 1 August. The alarm fires at {_pct(MEAN)} or lower when that '
           f'is also more than {ERRORS} standard errors below zero. Totals only.', '',
           '| List | Picks with a closing price | Weeks | Mean so far | Next check | Last check |', '|---|---:|---:|---:|---|---|']
    for watched in LISTS:
        found = info['lists'].get(watched.key)
        if not found:
            continue
        last = found['last_check']
        shown = ('none yet' if not last else f"{'**ALARM ON**' if last['fired'] else 'quiet'} at {last['at']}: "
                                             f'{check_text(last)}')
        out.append(f"| {watched.name} | {found['picks']} | {found['weeks']} | "
                   f"{'—' if found['mean'] is None else _pct(found['mean'])} | "
                   f"{'from 1 August' if found['next_check'] is None else 'at ' + format(found['next_check'], ',') + ' picks'}"
                   f' | {shown} |')
    return out + ['']
