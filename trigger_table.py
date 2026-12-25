"""Every rollback trigger, review and alarm in one table (Paul, 22 Dec 2026; report only).

One row per rule that can fire: what it watches, its status, its progress, whether it can still finish, when it should,
and what Paul would change if it fired. Nothing here decides or switches anything: each row reads the counts and flags
its own module has already written (price_edge_v27/summary.json, research_v5_monitoring.json, pipeline_health.json,
the model activity log) and the thresholds from that module's own constants or config.

Shown in the full report (performance/full_report.md) and in the newest weekly file, both before their first section
(add_to_reports), and on the workbook's Reviews sheet (performance_report_layout.reviews_sheet). The front page
(front_page.py) takes what is firing from it, and the schedule (schedule.py) its dates.

A new trigger must be registered in TRIGGERS: tests/test_trigger_table.py scans the code for every banner phrase
(REVIEW, TRIGGERED, RECOMMENDED, WARNING, ... in capitals) and every fired-flag key (triggered, due, switch_back, ...)
and fails on one that no row names in `code`. `code` also has to name only things that exist, so a retired trigger
leaves the table with its code.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import Any, Callable, List, Mapping, Optional, Sequence, Tuple

from scripts import january_ladder_check as jlc  # standard library only at its top

ONCE, REPEAT, ALARM = 'once', 'repeat', 'alarm'
FIRING, DUE, QUIET, COLLECTING, OFF = 'FIRING', 'DUE', 'not firing', 'collecting', 'off'
NOT_RECORDED = 'not recorded in this review'
NOTHING = 'nothing to switch'
COLUMNS = ('Trigger', 'What it watches', 'Status', 'Progress', 'Can it still finish?', 'Expected', 'If it fires, you would')
HEADING = '## Every trigger and review'
QUIET_DAYS = 14  # nothing counted after this many days: the table says it does not look like finishing
FAR_DAYS = 365
YOUNG_DAYS = 14  # an alarm that has counted for less uses its list's pace over the four weeks before (alarm_date)
PACE_NOTE = ("Expected dates assume the pace so far, breaks not counted. An alarm that has counted for under two weeks uses "
             "its list's pace over the last four weeks.")

Count = Tuple[str, int, int]  # what is counted, how many so far, how many are needed


@dataclass
class State:
    """What the trigger's own module recorded in this review."""
    counts: List[Count] = field(default_factory=list)
    firing: bool = False
    due: bool = False               # firing means "judged, for Paul to read", not that anything went wrong
    why: str = ''                   # why it is off, in plain words
    off: bool = False
    hidden: bool = False            # nothing to watch now, so the table leaves the row out
    done: str = ''                  # a finished one-time review's outcome
    message: str = ''               # an alarm's own line
    note: str = ''                  # figures shown after the counts
    since: Optional[str] = None     # counting since (UTC date), when the count itself can restart
    recent: int = 0                 # an alarm's list: picks it would have counted in the last four weeks
    on: Optional[datetime] = None   # the day it is judged, when that is a date and not a pace
    waits: str = ''                 # what it is judged with, when it has no date of its own


@dataclass(frozen=True)
class Trigger:
    name: str
    watches: str
    kind: str                       # once: judged at its size; repeat: checked again at every report after it; alarm
    switch: str                     # what Paul would change, in plain words
    setting: str                    # the exact file and value (weekly report only)
    code: Tuple[str, ...]           # where the code raises it: "module.function key" or "module: PHRASE"
    read: Callable[['Sources'], Optional[State]]
    since: Optional[str] = None     # counting since (UTC date), for the pace
    command: str = ''               # what Paul runs himself on the day, when no report judges it


class Sources:
    """The review's own files under one output root, read once."""

    def __init__(self, root: Path):
        folder = Path(root) / 'performance'
        self.root = Path(root)
        self.edge = _load(folder / 'price_edge_v27' / 'summary.json')
        self.research = _load(folder / 'research_v5_monitoring.json')
        self.health = _load(folder / 'pipeline_health.json')
        self.reviewed = _utc(self.edge.get('reviewed_at_utc') or self.health.get('reviewed_at_utc'))


def _load(path: Path) -> dict:
    try:
        found = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def _utc(value: Any) -> Optional[datetime]:
    from excel_book import parse_utc
    return parse_utc(value)


def _day(stamp: Any) -> str:
    when = stamp if isinstance(stamp, datetime) else _utc(stamp)
    return 'an unrecorded date' if when is None else f'{when:%d %b %Y}'.lstrip('0')


def _n(value: Any) -> int:
    return int(value or 0)


# --- one reader per trigger ----------------------------------------------------------------------------------------

def _correction_review(src: Sources) -> Optional[State]:
    import research_monitoring as rm
    found = src.research.get('cagey')
    if not found:
        return None
    judged = found.get('review') or {}
    return State([('domestic matches', _n(found.get('matches')), rm.CAGEY_MIN_MATCHES),
                  ('weeks', _n(found.get('weeks')), rm.CAGEY_MIN_WEEKS)], bool(judged.get('roll_back')),
                 done=f"judged on {_day(judged['judged_at_utc'])}: kept"
                 if judged and not judged.get('roll_back') else '')


def _once(key: str) -> Callable[[Sources], Optional[State]]:
    """A review judged once (one_time_reviews.py): progress only until then, afterwards its saved verdict."""
    def read(src: Sources) -> Optional[State]:
        import one_time_reviews as otr
        info = src.edge.get(otr.KEY) or {}
        found, item = (info.get('reviews') or {}).get(key), otr.BY_KEY[key]
        if not found:
            return None
        verdict = found.get('verdict')
        if verdict:
            due = otr.lucky_due(item, found, info['reviewed_at_utc'])
            return State(firing=otr.firing(item, found) or due, due=due, note=otr.verdict_text(item, verdict),
                         done=f"judged on {_day(verdict['judged_at_utc'])}")
        if not found['live']:
            return State(off=True, why='its setting is already switched')
        if found.get('missing'):
            return None
        if item.measure == otr.LINES:
            counts = [(f'on {g} lines', found['groups'][g]['counted'], item.need) for g in otr.LINE_GROUPS]
        else:
            counts = [(item.unit, found['counted'], item.need)]
            counts += [('weeks', found['weeks'], item.weeks)] if item.weeks > 1 else []
        return State(counts, note=otr.note(item, found), on=otr.EUROPE_FROM if key == 'european' else None,
                     waits="with the live correction's own review" if found.get('waits') else '')
    return read


def _prices(key: str) -> Callable[[Sources], Optional[State]]:
    def read(src: Sources) -> Optional[State]:
        import price_alarm
        found = ((src.edge.get(price_alarm.KEY) or {}).get('lists') or {}).get(key)
        if not found:
            return None
        if price_alarm.is_on(found):
            return State(firing=True, message=price_alarm.fired_line(found))
        last, need = found['last_check'], found['next_check']
        note = f"quiet at {last['at']}: {price_alarm.check_text(last)}" if last else 'no check yet'
        if need is None:
            return State(message=f"{found['picks']} picks with a closing price; {note}; it counts again from 1 August")
        return State([('picks with a closing price', found['picks'], need)], note=note, recent=_n(found.get('recent_picks')),
                     since=max(found['count_from_utc'][:10], f'{price_alarm.START:%Y-%m-%d}'))
    return read


def _lost_picks(key: str) -> Callable[[Sources], Optional[State]]:
    def read(src: Sources) -> Optional[State]:
        import lost_pick_alarms
        found = ((src.edge.get(lost_pick_alarms.KEY) or {}).get('alarms') or {}).get(key)
        if not found:
            return None
        if found['on']:
            return State(firing=True, message=lost_pick_alarms.fired_line(found['on']))
        last = found.get('last_check')
        quiet = f"; quiet at {last['at']}: {last['lost']} lost, {last['predicted_lost']:.1f} predicted" if last else ''
        return State([('graded picks', found['graded_picks'], found['next_check'])],
                     note=f"{found['lost']} lost and {found['predicted_lost']:.1f} predicted; fires at about "
                          f"{found['fires_at']}{quiet}", since=found['count_from_utc'][:10],
                     recent=_n(found.get('recent_picks')))
    return read


def _heads_up(src: Sources) -> Optional[State]:
    found = src.edge.get('master_heads_up_review')
    return found and State([('graded master picks', _n(found.get('graded_ah_picks')),
                             _n((found.get('bar') or {}).get('review_graded_ah_picks')))], bool(found.get('review_due')),
                           due=bool(found.get('review_due')))


def _two_masters(src: Sources) -> Optional[State]:
    if not src.edge:
        return None
    if src.edge.get('live_master_list') == 'previous':
        return State(hidden=True)
    old = src.edge.get('master_rollback') or {}
    strong = src.edge.get('strong_master') or {}
    back = strong.get('rollback') or {}
    return State(firing=bool(old.get('triggered') or back.get('triggered')),
                 message=str(old.get('message') or back.get('message') or 'no comparison yet'))


def _health(key: str, fires: Callable[[Mapping], Any], source: str = 'health') -> Callable[[Sources], Optional[State]]:
    def read(src: Sources) -> Optional[State]:
        found = getattr(src, source).get(key)
        return State(firing=bool(fires(found)), message=str(found.get('message') or '')) if found else None
    return read


def _ungraded(src: Sources) -> Optional[State]:
    found = src.edge.get('ungraded_review')
    if not found:
        return None
    missing, listed = _n(found.get('missing', found.get('count'))), _n(found.get('count'))
    return State(firing=missing > 0, message=f"{missing} match(es) without a result {found.get('hours')} hours after "
                                             f'kickoff; {listed - missing} more are postponed or moved.')


def _stale(src: Sources) -> Optional[State]:
    import model_activity as ma
    from performance_report_technical import activity_log
    events = activity_log(src.root)
    if not events:
        return None
    started = [fit for fit in ma.FITS if (ma.last(events, f'stale:{fit}') or {}).get('outcome') == ma.STALE_STARTED]
    return State(firing=bool(started), message=(f'{len(started)} of {len(ma.FITS)} research models run on an old fit.'
                                                if started else 'Every research model runs on its current fit.'))


def _european_check(src: Sources) -> Optional[State]:
    """research_live_check on the newest run with matches of each European competition. It fires while that run still has
    a match to come; after that there is nothing left to fix."""
    from research_live_check import COMPETITIONS
    if not src.research:
        return None
    checks = {code: src.research.get(f'{code.lower()}_live_check') for code in COMPETITIONS}
    if checks['UEL'] is None:  # a review written before 23 Dec 2026
        return State(hidden=True)
    failed = []
    for code, check in checks.items():
        latest = (check or {}).get('latest') or {}
        last = _utc(latest.get('last_kickoff_utc'))
        if latest.get('status') == 'failed' and (src.reviewed is None or last is None or last > src.reviewed):
            failed.append(f"{COMPETITIONS[code]}: {'; '.join((latest.get('problems') or ['no reason recorded'])[:3])}")
    return State(firing=bool(failed), message='. '.join(failed) + '.' if failed else
                 'No coming match of the newest Champions League and Europa League runs lacks a team or a model.')


def _ladder_check(src: Sources) -> Optional[State]:
    """The January check, which Paul runs himself: due from its day once the review has counted enough matches. A review
    without the count still says when it is due, so the check is never forgotten."""
    done = jlc.finished(src.root)
    if done:
        return State(done=f'run on {_day(done)}', note=f'see {jlc.FOLDER.as_posix()}/report.md')
    found = src.edge.get(jlc.KEY)
    counts = [('matches', _n(found.get('matches')), jlc.NEED)] if found else []
    due = src.reviewed is not None and src.reviewed >= jlc.RUN_FROM and all(n >= need for _, n, need in counts)
    return State(counts, firing=due, due=due, on=jlc.RUN_FROM, note='' if found else 'matches not counted in this review')


# --- the triggers --------------------------------------------------------------------------------------------------

EDGE, RM = 'price_edge_tracking', 'research_monitoring'


def _judged_once(key: str, since: str) -> 'Trigger':
    """The row of one of one_time_reviews.REVIEWS."""
    import one_time_reviews as otr
    item = otr.BY_KEY[key]
    raised = 'one_time_reviews: ' + (otr.LUCKY_BANNER if item.measure == otr.LINES else otr.BANNER)
    return Trigger(item.name, item.question, ONCE, item.switch, item.setting, (raised,), _once(key), since)


PRICES = (ALARM, 'check how old the quotes are and how long before kickoff you bet; ' + NOTHING, NOTHING,
          ('price_alarm: PRICE ALARM', 'price_alarm: ALARM ON'))
LOST = ('stop betting or halve your stakes, then follow the steps at the top of the weekly report',
        'cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml',
        ('lost_pick_alarms: LOST PICKS ALARM', 'lost_pick_alarms: ALARM ON'))
TRIGGERS: Tuple[Trigger, ...] = (
    Trigger('Lost picks, master', 'whether the master loses more picks than its ratings predict, at every 100 graded '
            'picks', ALARM, *LOST, _lost_picks('master')),
    Trigger('Lost picks, Lucky_Picks', 'whether Lucky_Picks loses more picks than its ratings predict, at every 50 graded '
            'picks', ALARM, *LOST, _lost_picks('lucky')),
    Trigger('Lost picks, cagey list', 'whether the cagey list loses more picks than its ratings predict: its last 500, at '
            'every 250 graded picks', ALARM, *LOST, _lost_picks('cagey')),
    Trigger('Prices taken, value list', "whether the value list's prices end up below Pinnacle's closing prices, at 300, 600 "
            'and 1,200 graded picks', *PRICES, _prices('value')),
    Trigger('Prices taken, cagey list', "whether the cagey list's prices end up below Pinnacle's closing prices, at 300, 600 "
            'and 1,200 graded picks', *PRICES, _prices('cagey')),
    Trigger('Goal-margin correction, one review', 'whether the live goal-margin correction (domestic leagues) prices '
            'Asian handicaps worse than the one before it', ONCE, 'go back to the correction before it',
            'cagey_correction_config.json cagey_correction_live.domestic "D"',
            (f'{RM}: ROLLBACK TRIGGERED', f'{RM}._trigger triggered', f'{RM}.cagey_review roll_back',
             f'{RM}.cagey_rollback_check triggered'),
            _correction_review, '2026-11-17'),
    _judged_once('correction_none', '2026-11-03'),
    _judged_once('stand_in', '2026-11-30'),
    _judged_once('research', '2026-12-15'),
    _judged_once('european', '2026-11-14'),
    _judged_once('lucky_lines', '2026-12-16'),
    _judged_once('championship', '2026-12-14'),
    Trigger('Heads-up facts', 'whether a Heads-up warning goes with more losses than the rating predicts', ONCE,
            'nothing yet: a fact that passes may only be proposed as a rule', NOTHING,
            ('master_heads_up: HEADS-UP REVIEW DUE', 'master_heads_up.review review_due',
             'master_heads_up: PROVEN WARNING SIGN'), _heads_up, '2026-11-30'),
    Trigger('Handicap ladder, January check', "whether our rating still agrees with Pinnacle's own handicap prices: Championship, "
            'Champions League and Europa League matches from 18 December, prices only', ONCE,
            f'run {jlc.COMMAND} once; whatever it shows, nothing changes', NOTHING, (), _ladder_check, '2026-12-18',
            jlc.COMMAND),
    Trigger('Two master lists side by side', 'whether a new master list returns less than the one it replaced', REPEAT,
            'go back to the other master list', 'master_shortlist_config.json live',
            (f'{EDGE}: ROLLBACK TRIGGERED', f'{EDGE}.master_rollback triggered', f'{EDGE}.strong_rollback triggered',
             f'{EDGE}: READY FOR REVIEW', f'{EDGE}.research_gate_review review_after_graded_picks',
             f'{EDGE}.weak_link_review review_after_flagged_picks', f'{EDGE}: COMPARISON BASELINE MISSING',
             'master_shortlist: COMPARISON BASELINE MISSING', 'master_shortlist: NEW MASTER FAILED',
             'master_shortlist: STRONG MASTER FAILED'), _two_masters),
    Trigger('Closing prices collected', 'graded master and cagey picks of the last 7 days that have a Pinnacle closing '
            'price', ALARM, 'check the closing-price collector', 'closing-odds.yml',
            ('closing_odds: CLOSING COVERAGE LOW',), _health('closing_coverage', lambda f: f.get('low'), 'edge')),
    Trigger('Line history collected', 'hourly Pinnacle price snapshots of the last 7 days that were recorded', ALARM,
            'check the line-history collector', 'line-history.yml',
            ('line_history: LINE HISTORY COVERAGE LOW', 'pipeline_health: LINE HISTORY COVERAGE LOW'),
            _health('line_history_coverage', lambda f: f.get('low'))),
    Trigger('Backup odds credits', 'credits left at the backup odds provider, and whether it was needed', ALARM,
            'check the two free price feeds, then the credits', 'odds_provider_config.json',
            ('pipeline_health: BACKUP ODDS CREDITS LOW', 'pipeline_health: BACKUP ODDS FEED USED',
             'pipeline_health.odds_backup alert'), _health('odds_backup', lambda f: f.get('status') != 'OK')),
    Trigger('Matches without a forecast', 'matches on Pinnacle\'s board that kicked off without a forecast', ALARM,
            'add the missing team name or check the forecast runs', 'odds_provider_team_aliases.json',
            ('pipeline_health: MATCH WITHOUT A FORECAST',
             'football_value_pipeline_v2_standalone: MATCH WITHOUT A FORECAST',
             'pipeline_health.missed_matches alert'), _health('missed_matches', lambda f: f.get('missed'))),
    Trigger('Days without a forecast run', 'days without a forecast run when matches the lists could have used kicked off', ALARM,
            'check why the scheduled forecast run did not come, and start it by hand', 'scheduled-forecasts.yml',
            ('pipeline_health: DAY WITHOUT A FORECAST RUN', 'pipeline_health.days_without_run alert'),
            _health('days_without_run', lambda f: f.get('days'))),
    Trigger('Picks without a result', 'listed picks still ungraded 48 hours after kickoff', ALARM,
            'find the result\'s source', 'performance/result_sources/',
            ('ungraded_review: PICKS UNGRADED 48 HOURS AFTER KICKOFF',), _ungraded),
    Trigger('Published file sizes', 'published files close to GitHub\'s size limit', ALARM,
            'make the file smaller', 'performance/pipeline_health.json published_files',
            ('pipeline_health: PUBLISHED FILE NEAR THE SIZE LIMIT', 'pipeline_health.published_files alert'),
            _health('published_files', lambda f: f.get('alert'))),
    Trigger('Old model fits', 'forecasts made with a research fit that should have been refreshed', ALARM,
            'run the refit again', 'research-c6-fits.yml',
            ('model_activity: STALE FIT WARNING STARTED', 'model_activity: STALE FIT WARNING ENDED',
             'performance_report_technical: STALE FIT WARNING STARTED'), _stale),
    Trigger('European matches checked', 'Champions League and Europa League forecasts with a missing team or model', ALARM,
            'add the missing team name, or run the refit again, before betting those matches',
            'odds_provider_team_aliases.json, research-c6-fits.yml',
            ('research_live_check: EUROPEAN LIVE CHECK FAILED',), _european_check),
)


# --- the table -----------------------------------------------------------------------------------------------------

def expected(counts: Sequence[Count], since: Optional[str], now: Optional[datetime]) -> Optional[datetime]:
    """When the last count reaches its target at the pace since `since`; None when a count has not started."""
    start = _utc(f'{since}T00:00:00+00:00') if since else None
    if start is None or now is None or now <= start:
        return None
    elapsed, latest = (now - start) / timedelta(days=1), 0.0
    for label, n, need in counts:
        if n >= need:
            continue
        if label != 'weeks' and n == 0:
            return None
        latest = max(latest, 7.0 * (need - n) if label == 'weeks' else (need - n) * elapsed / n)
    return now + timedelta(days=latest)


def alarm_date(state: State, now: Optional[datetime]) -> Optional[datetime]:
    """An alarm's next check at its own pace once it has counted for YOUNG_DAYS. Until then a day or two of picks would
    set the date, so it is its list's pace over the last four weeks; None when the list had no pick in them."""
    from lost_pick_alarms import PACE
    began = _utc(f'{state.since}T00:00:00+00:00') if state.since else None
    if began is None or now is None or now - began >= timedelta(days=YOUNG_DAYS):
        return expected(state.counts, state.since, now)
    (_, n, need), = state.counts
    return now + PACE * ((need - n) / state.recent) if state.recent else None


def _finish(trigger: Trigger, state: State, now: Optional[datetime]) -> Tuple[str, str, Optional[datetime]]:
    """(can it still finish?, when in words, the date itself when it has one within a year)"""
    if state.off:
        return f'off: {state.why}', '—', None
    if state.done:
        return 'finished', state.done, None
    if trigger.kind == ALARM:
        when = alarm_date(state, now) if state.counts else None
        return 'an alarm: it has no end', (f'next check about {_day(when)}' if when else
                                           'next check: too early to say' if state.counts else '—'), when
    if state.waits or (state.on and (now is None or now < state.on)):
        return 'yes', state.waits or f'about {_day(state.on)}', None if state.waits else state.on
    open_ = [c for c in state.counts if c[1] < c[2]]
    if not open_:
        return (('ready now', 'now', now) if trigger.kind == ONCE else
                ('no end: checked again at every report', '—', None))
    start = _utc(f'{trigger.since}T00:00:00+00:00') if trigger.since else None
    if any(n == 0 for _, n, _ in open_) and start and now and (now - start).days >= QUIET_DAYS:
        return f'not so far: nothing has counted in {(now - start).days} days', 'no date', None
    when = expected(state.counts, trigger.since, now)
    if when is None:
        return 'yes', 'too early to say', None
    return ('yes', 'over a year away', None) if (when - now).days > FAR_DAYS else ('yes', f'about {_day(when)}', when)


def _counted(state: State) -> str:
    return ', '.join(f'{n} of {need} {label}' if n < need else f'{n} {label} ({need} needed)'
                     for label, n, need in state.counts)


def _progress(state: State) -> str:
    return '; '.join(part for part in (_counted(state), state.note) if part) or state.message or '—'


def _status(trigger: Trigger, state: State) -> str:
    if state.firing:
        return DUE if state.due else FIRING
    if state.off:
        return OFF
    return COLLECTING if trigger.kind == ONCE and not state.done else QUIET


def rows(root: Path) -> List[dict]:
    """One dict per trigger in TRIGGERS order: COLUMNS, `setting`, `firing`, and for the front page and the schedule `kind`,
    `command` (what Paul runs himself), `counted` (the counts alone), `date` (when it is next checked or judged, None without
    one) and `due_from` (the day a check he runs himself came due, None until then). Expected days are Nairobi's. A trigger
    whose figures are missing keeps its row and says so, so the table is always complete; one with nothing to watch now is
    left out."""
    from excel_book import to_eat
    src = Sources(root)
    now = to_eat(src.reviewed)  # so the dates counted from it are Nairobi days, the same in every report
    out = []
    for trigger in TRIGGERS:
        state = trigger.read(src)
        if state and state.hidden:
            continue
        date = None
        if not state:
            values = (NOT_RECORDED, '—', 'unknown', '—')
        else:
            finish, when, date = _finish(trigger, state, now)
            values = (_status(trigger, state), _progress(state), finish, when)
        out.append({**dict(zip(COLUMNS, (trigger.name, trigger.watches, *values, trigger.switch))),
                    'setting': trigger.setting, 'firing': bool(state and state.firing), 'kind': trigger.kind,
                    'command': trigger.command, 'due_from': state.on if state and state.due and trigger.command else None,
                    'counted': _counted(state) if state else '', 'date': None if state and state.firing else date})
    return out


def what_to_do(row: Mapping) -> str:
    """What Paul does about a row that is firing, the same on the front page and on the schedule: the plain step with the exact
    setting, which a lost-pick alarm leaves to its own steps in the weekly file."""
    exact = row['setting'] not in (NOTHING, LOST[1])
    return row['If it fires, you would'] + (f" ({row['setting']})" if exact else '')


def summary_line(table: Sequence[Mapping]) -> str:
    firing = [r['Trigger'] for r in table if r['firing']]
    return ('Firing or due now: ' + ', '.join(firing) if firing else 'Nothing is firing or due now') + '.'


def lines(root: Path, summary: bool = True) -> List[str]:
    """The table for the full report and the newest weekly file, with the exact setting beside each plain switch. The
    weekly file says what is firing above it (front_page.py), so there the table goes without its `summary` line."""
    table = rows(root)
    clean = lambda value: str(value).replace('|', '/').replace('\n', ' ')
    out = [HEADING, '', (f'**{summary_line(table)}** ' if summary else '')
           + f'Nothing switches by itself: you decide. {PACE_NOTE}', '',
           '| ' + ' | '.join((*COLUMNS, 'Setting')) + ' |', '|' + '---|' * (len(COLUMNS) + 1)]
    for r in table:
        shown = [f"**{r[c]}**" if c == 'Status' and r['firing'] else clean(r[c]) for c in COLUMNS]
        out.append('| ' + ' | '.join((*shown, clean(r['setting']))) + ' |')
    return out + ['']


def insert(path: Path, section: Sequence[str]) -> None:
    """Put the section, which opens with its own heading, before the report's first `##` heading, replacing one an
    earlier step left."""
    text = path.read_text(encoding='utf-8').split('\n')
    if section[0] in text:
        start = text.index(section[0])
        end = next((i for i in range(start + 1, len(text)) if text[i].startswith('## ')), len(text))
        text = text[:start] + text[end:]
    at = next((i for i, line in enumerate(text) if line.startswith('## ')), len(text))
    path.write_text('\n'.join([*text[:at], *section, *text[at:]]), encoding='utf-8')


def add_to_reports(root: Path) -> None:
    """The review's last step: the table in the full report and in the newest weekly file, which opens with the front
    page's four blocks, and the front page itself (front_page.py)."""
    import front_page
    folder = Path(root) / 'performance'
    newest = sorted((folder / 'weekly').glob('*.md'))[-1:]
    for path, sections in [(folder / front_page.REPORT, [lines(root)]),
                           *((week, [lines(root, summary=False), front_page.weekly_lines(root)]) for week in newest)]:
        for section in sections if path.exists() else ():
            insert(path, section)
    front_page.write(root)
