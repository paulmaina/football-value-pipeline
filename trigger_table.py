"""Every rollback trigger, review and alarm in one table (Paul, 22 Dec 2026; report only).

One row per rule that can fire: what it watches, its status, its progress, whether it can still finish, when it should,
and what Paul would change if it fired. Nothing here decides or switches anything: each row reads the counts and flags
its own module has already written (price_edge_v27/summary.json, research_v5_monitoring.json, pipeline_health.json,
the model activity log) and the thresholds from that module's own constants or config.

Shown on the front page (performance/README.md) and in the newest weekly file, both before their first section
(add_to_reports), and on the workbook's Reviews sheet (performance_report_layout.reviews_sheet).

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

ONCE, REPEAT, ALARM = 'once', 'repeat', 'alarm'
FIRING, DUE, QUIET, COLLECTING, OFF = 'FIRING', 'DUE', 'not firing', 'collecting', 'off'
NOT_RECORDED = 'not recorded in this review'
NOTHING = 'nothing to switch'
COLUMNS = ('Trigger', 'What it watches', 'Status', 'Progress', 'Can it still finish?', 'Expected', 'If it fires, you would')
HEADING = '## Every trigger and review'
QUIET_DAYS = 14  # nothing counted after this many days: the table says it does not look like finishing
FAR_DAYS = 365

Count = Tuple[str, int, int]  # what is counted, how many so far, how many are needed


@dataclass
class State:
    """What the trigger's own module recorded in this review."""
    counts: List[Count] = field(default_factory=list)
    firing: bool = False
    stopped: Optional[str] = None   # when it stopped counting (UTC)
    why: str = ''                   # why it stopped or is off, in plain words
    off: bool = False
    done: str = ''                  # a finished one-time review's outcome
    looked_at: Optional[int] = None  # picks it could have counted, when it counts only some of them
    message: str = ''               # an alarm's own line
    note: str = ''                  # figures shown after the counts
    since: Optional[str] = None     # counting since (UTC date), when the count itself can restart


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

def _research(entry: str, matches: str, weeks: str, what: str, once: bool = False) -> Callable[[Sources], Optional[State]]:
    def read(src: Sources) -> Optional[State]:
        import research_monitoring as rm
        found = src.research.get(entry)
        if not found:
            return None
        judged = found.get('review') or {}
        return State([(what, _n(found.get('matches')), getattr(rm, matches)),
                      ('weeks', _n(found.get('weeks')), getattr(rm, weeks))],
                     bool(judged.get('roll_back') if once else found.get('triggered')),
                     done=f"judged on {_day(judged['judged_at_utc'])}: kept"
                     if judged and not judged.get('roll_back') else '')
    return read


def _competition(src: Sources) -> Optional[State]:
    found = src.research.get('ce3n')
    if not found:
        return None
    parts = found.get('by_competition') or {}
    warned = [code for code, part in sorted(parts.items()) if part.get('warning')]
    if found.get('eligible') and not warned:
        return State(off=True, why='the two competitions are judged together from here')
    return State(firing=bool(warned), message='; '.join(f"{code}: {_n(part.get('matches'))} matches"
                                                        for code, part in sorted(parts.items())) or 'no matches yet')


def _replayed(key: str, unit: str, counted: str, minimum: str, flag: str,
              why: str) -> Callable[[Sources], Optional[State]]:
    def read(src: Sources) -> Optional[State]:
        import importlib
        module, found = importlib.import_module(key), src.edge.get(key)
        if not found:
            return None
        live = found.get('live') or {}
        return State([(unit, _n(live.get(counted)), getattr(module, minimum)),
                      ('weeks', _n(live.get('weeks')), module.MIN_WEEKS)], bool(found.get(flag)),
                     stopped=(found.get('stopped') or {}).get('since_utc'), why=why)
    return read


def _calibration(src: Sources) -> Optional[State]:
    found = src.edge.get('calibration_review')
    return found and State([('graded bets', _n(found.get('a2_graded_offers')), _n(found.get('review_offers')))],
                           bool(found.get('a2_review_due')))


def _stop(src: Sources) -> Optional[State]:
    import price_edge_tracking as pet
    if 'stop_review' not in src.edge:
        return None
    return State([('graded picks with a closing price', _n((src.edge.get('clv') or {}).get('n')),
                   pet.STOP_REVIEW_MIN_PICKS)], bool(src.edge['stop_review']))


def _lost_picks(key: str) -> Callable[[Sources], Optional[State]]:
    def read(src: Sources) -> Optional[State]:
        import lost_pick_alarms
        found = ((src.edge.get(lost_pick_alarms.KEY) or {}).get('alarms') or {}).get(key)
        if not found:
            return None
        if found['on']:
            return State(firing=True, message=lost_pick_alarms.fired_line(found['on']))
        return State([('graded picks', found['graded_picks'], found['next_check'])],
                     note=f"{found['lost']} lost and {found['predicted_lost']:.1f} predicted; fires at about "
                          f"{found['fires_at']}", since=found['count_from_utc'][:10])
    return read


def _totals(src: Sources) -> Optional[State]:
    found = src.edge.get('totals_line_fallback_review')
    main = ((found or {}).get('pooled') or {}).get('main line') or {}
    return found and State([('graded picks', _n(main.get('n')), _n(found.get('review_after_graded_picks')))],
                           bool(found.get('switch_off')))


def _correction(src: Sources) -> Optional[State]:
    import price_edge_tracking as pet
    found = src.edge.get('correction_monitoring')
    return found and State([('graded matches', _n((found.get('fixtures') or {}).get('graded')),
                             pet.CORRECTION_REVIEW_MIN_FIXTURES)], bool(found.get('correction_review')))


def _groups(groups: Mapping, names: Sequence[Tuple[str, str]], need: Any) -> List[Count]:
    return [(label, _n((groups.get(key) or {}).get('graded')), _n(need)) for key, label in names]


def _lucky_tier(src: Sources) -> Optional[State]:
    import lucky_picks
    found = src.edge.get('lucky_tier_review')
    return found and State(_groups(found.get('groups') or {}, ((lucky_picks.BOTH_AGREE, 'picks both ratings back'),
                                                               (lucky_picks.CAGEY_BACKED, 'picks one rating backs')),
                                   found.get('graded_picks_per_tier')), bool(found.get('due')))


def _lucky_plus(src: Sources) -> Optional[State]:
    found = (src.edge.get('lucky_tier_review') or {}).get('plus_lines')
    return found and State(_groups(found.get('master_line_groups') or {}, (('plus', 'master plus lines'),
                                                                           ('other', 'master other lines')),
                                   found.get('graded_master_picks_per_group')), bool(found.get('due')))


def _championship(src: Sources) -> Optional[State]:
    found = src.edge.get('championship_review')
    return found and State([('graded master picks', _n(found.get('master_graded')),
                             _n(found.get('review_after_master_picks')))], bool(found.get('due')))


def _heads_up(src: Sources) -> Optional[State]:
    found = src.edge.get('master_heads_up_review')
    return found and State([('graded master picks', _n(found.get('graded_ah_picks')),
                             _n((found.get('bar') or {}).get('review_graded_ah_picks')))], bool(found.get('review_due')))


def _two_masters(src: Sources) -> Optional[State]:
    if not src.edge:
        return None
    if src.edge.get('live_master_list') == 'previous':
        return State(off=True, why='only one master list runs')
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


# --- the triggers --------------------------------------------------------------------------------------------------

EDGE, RM = 'price_edge_tracking', 'research_monitoring'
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
    Trigger('Value list closing prices', 'whether the value list\'s prices end up below Pinnacle\'s closing price once '
            'Pinnacle\'s margin is taken out', REPEAT, 'look at the value list before relying on it; ' + NOTHING, NOTHING,
            (f'{EDGE}: STOP REVIEW', f'{EDGE}.review stop_review'), _stop),
    Trigger('Goal-margin correction, one review', 'whether the live goal-margin correction (domestic leagues) prices '
            'Asian handicaps worse than the one before it', ONCE, 'go back to the correction before it',
            'cagey_correction_config.json cagey_correction_live.domestic "D"',
            (f'{RM}: ROLLBACK TRIGGERED', f'{RM}._trigger triggered', f'{RM}.cagey_review roll_back',
             f'{RM}.cagey_rollback_check triggered'),
            _research('cagey', 'CAGEY_MIN_MATCHES', 'CAGEY_MIN_WEEKS', 'domestic matches', once=True), '2026-11-17'),
    Trigger('Goal-margin correction, against none', 'whether the correction predicts wins by two or more goals worse '
            'than no correction', REPEAT, 'turn the correction off', 'cagey_correction_config.json '
            'cagey_correction_enabled false', (f'{EDGE}: CORRECTION REVIEW', f'{EDGE}.monitoring_summary correction_review'),
            _correction, '2026-11-03'),
    Trigger('Goals line stand-in', 'whether picks priced without Pinnacle\'s 2.5 goals line avoid a loss less often than '
            'predicted', REPEAT, 'turn the stand-in off, so matches without a 2.5 line go unpriced',
            'cagey_correction_config.json totals_line_fallback false',
            (f'{EDGE}: TOTALS FALLBACK REVIEW', f'{EDGE}: SWITCH OFF RECOMMENDED',
             f'{EDGE}.totals_line_review switch_off', f'{EDGE}.totals_line_review review_after_graded_picks',
             'model_activity: SWITCH OFF RECOMMENDED', 'model_activity.totals_fallback_check switch_off'), _totals, '2026-11-30'),
    Trigger('Domestic research model', 'whether the domestic research models since 14 Nov 2026, taken together, price '
            'Asian handicaps worse than the older one', REPEAT, 'go back to the older research model',
            'research_config.json live.domestic "v4"',
            (f'{RM}: ROLLBACK TRIGGERED', f'{RM}.rollback_check triggered'),
            _research('rollback', 'MIN_MATCHES', 'MIN_WEEKS', 'domestic matches'), '2026-11-14'),
    Trigger('Domestic research no-loss ratings', 'whether today\'s research no-loss ratings match the results; it only '
            'says "look", with no rule for what follows', ONCE, 'go back to the research model before it',
            'research_config.json research_model.domestic "C6S2"',
            ('calibration_review: A2 CALIBRATION REVIEW DUE', 'calibration_review.review a2_review_due'), _calibration,
            '2026-12-15'),
    Trigger('The research model before today\'s', 'whether that model made the value list lose more often, or rated no-loss '
            'less accurately, than the one before it', ONCE, 'go back to the older research no-loss',
            'research_config.json no_loss.domestic "C6"',
            ('research_no_loss_review: ROLLBACK TRIGGERED', 'research_no_loss_review.decide triggered'),
            _replayed('research_no_loss_review', 'graded value picks', 'picks', 'MIN_PICKS', 'triggered',
                      'a newer research model replaced it'), '2026-12-09'),
    Trigger('Value list rule', 'whether ranking the value list by no-loss makes it lose more often than ranking by profit',
            ONCE, 'go back to the profit rule',
            'cagey_correction_config.json value_rule "local-research-profit-120-200-dc12-v3"',
            ('research_rule_review: SWITCH BACK RECOMMENDED', 'research_rule_review.decide switch_back'),
            _replayed('research_rule_review', 'graded matches', 'fixtures', 'MIN_MATCHES', 'switch_back',
                      'the value list moved to a newer rule'), '2026-12-08'),
    Trigger('European research model', 'whether the Champions League and Europa League research model prices Asian '
            'handicaps worse than the one before it', REPEAT, 'go back to the older European model',
            'research_config.json live.european "v4"',
            (f'{RM}: ROLLBACK TRIGGERED', f'{RM}.ce3n_rollback_check triggered'),
            _research('ce3n', 'CE3N_MIN_MATCHES', 'CE3N_MIN_WEEKS', 'European matches'), '2026-11-14'),
    Trigger('European research model, one competition', 'an early sign that the European model is worse in the Champions '
            'League or the Europa League alone', ALARM, 'look at the row above; ' + NOTHING, NOTHING,
            (f'{RM}: CE3n COMPETITION WARNING', 'model_activity: CE3n COMPETITION WARNING',
             'performance_report_technical: CE3n COMPETITION WARNING'), _competition),
    Trigger('Lucky_Picks plus lines first', 'whether plus lines really lose less often than other lines, on the master\'s '
            'picks', ONCE, 'your choice: nothing says Lucky_Picks should change', 'lucky_picks_config.json tiers.line_order',
            ('lucky_review: LUCKY PLUS-LINE REVIEW DUE', 'lucky_review.plus_review due'), _lucky_plus, '2026-12-16'),
    Trigger('Lucky_Picks groups', 'whether picks both ratings back lose less often than picks one rating backs', ONCE,
            'your choice: nothing says Lucky_Picks should change', 'lucky_picks_config.json tiers',
            ('lucky_review: LUCKY TIER REVIEW DUE', 'lucky_review.review due'), _lucky_tier, '2026-12-15'),
    Trigger('Championship', 'whether the Championship\'s picks avoid a loss as often as the other leagues\'', ONCE,
            'take the Championship out of the lists', 'championship_config.json shortlists "excluded"',
            ('championship_review: CHAMPIONSHIP REVIEW DUE', 'championship_review.review due',
             'championship_review.review review_after_master_picks', 'championship_review.settings review_after_master_picks'),
            _championship, '2026-12-14'),
    Trigger('Heads-up facts', 'whether a Heads-up warning goes with more losses than the rating predicts', ONCE,
            'nothing yet: a fact that passes may only be proposed as a rule', NOTHING,
            ('master_heads_up: HEADS-UP REVIEW DUE', 'master_heads_up.review review_due',
             'master_heads_up: PROVEN WARNING SIGN'), _heads_up, '2026-11-30'),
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


def _finish(trigger: Trigger, state: State, now: Optional[datetime]) -> Tuple[str, str]:
    """(can it still finish?, when)"""
    if state.off:
        return f'off: {state.why}', '—'
    if state.stopped:
        return f'no: {state.why}, so nothing new counts', '—'
    if state.done:
        return 'finished', state.done
    if trigger.kind == ALARM:
        when = expected(state.counts, state.since, now) if state.counts else None
        return 'an alarm: it has no end', (f'next check about {_day(when)}' if when else
                                           'next check: too early to say' if state.counts else '—')
    open_ = [c for c in state.counts if c[1] < c[2]]
    if not open_:
        return (('ready now', 'now') if trigger.kind == ONCE else
                ('no end: checked again at every report', '—'))
    if state.looked_at and all(n == 0 for _, n, _ in open_):
        return f'not so far: none of the {state.looked_at} graded picks it looked at counted', 'no date'
    start = _utc(f'{trigger.since}T00:00:00+00:00') if trigger.since else None
    if any(n == 0 for _, n, _ in open_) and start and now and (now - start).days >= QUIET_DAYS:
        return f'not so far: nothing has counted in {(now - start).days} days', 'no date'
    when = expected(state.counts, trigger.since, now)
    if when is None:
        return 'yes', 'too early to say'
    return 'yes', 'over a year away' if (when - now).days > FAR_DAYS else f'about {_day(when)}'


def _progress(state: State) -> str:
    text = ', '.join(f'{n} of {need} {label}' if n < need else f'{n} {label} ({need} needed)'
                     for label, n, need in state.counts)
    text = '; '.join(part for part in (text, state.note) if part)
    return ('last figures: ' + text if state.stopped and text else text) or state.message or '—'


def _status(trigger: Trigger, state: State) -> str:
    if state.firing:
        return DUE if trigger.kind == ONCE and any(k.endswith((' due', 'review_due')) for k in trigger.code) else FIRING
    if state.stopped:
        return f'stopped on {_day(state.stopped)}'
    if state.off:
        return OFF
    if trigger.kind == ALARM or state.done or not any(n < need for _, n, need in state.counts):
        return QUIET
    return COLLECTING


def rows(root: Path) -> List[dict]:
    """One dict per trigger in TRIGGERS order: COLUMNS, `setting` and `firing`. A trigger whose figures are missing
    keeps its row and says so, so the table is always complete."""
    src = Sources(root)
    out = []
    for trigger in TRIGGERS:
        state = trigger.read(src)
        if not state:
            values = (NOT_RECORDED, '—', 'unknown', '—')
        else:
            values = (_status(trigger, state), _progress(state), *_finish(trigger, state, src.reviewed))
        out.append({**dict(zip(COLUMNS, (trigger.name, trigger.watches, *values, trigger.switch))),
                    'setting': trigger.setting, 'firing': bool(state and state.firing)})
    return out


def summary_line(table: Sequence[Mapping]) -> str:
    firing = [r['Trigger'] for r in table if r['firing']]
    return ('Firing or due now: ' + ', '.join(firing) if firing else 'Nothing is firing or due now') + '.'


def lines(root: Path) -> List[str]:
    """The table for the front page and the newest weekly file, with the exact setting beside each plain switch."""
    table = rows(root)
    clean = lambda value: str(value).replace('|', '/').replace('\n', ' ')
    out = [HEADING, '', f'**{summary_line(table)}** Nothing switches by itself: you decide. Expected dates assume the '
           'pace so far, breaks not counted.', '',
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
    """The review's last step: the table on the front page and in the newest weekly file, which opens with the lost-pick
    alarms (lost_pick_alarms.py)."""
    import lost_pick_alarms
    folder = Path(root) / 'performance'
    section = lines(root)
    newest = sorted((folder / 'weekly').glob('*.md'))[-1:]
    for path in [folder / 'README.md', *newest]:
        if path.exists():
            insert(path, section)
    alarms = lost_pick_alarms.lines(Sources(root).edge.get(lost_pick_alarms.KEY))
    for path in newest if alarms else ():
        insert(path, alarms)
