"""The three lost-pick alarms: do the master, Lucky_Picks and the cagey list lose more picks than their ratings predict?

Paul, 22 Dec 2026; report only (docs/plan.md Decisions, "Lost-pick alarms"). Rules 1 to 3 of
evaluation/trigger_review/report.md: the lines, factors and check sizes below come from its simulated seasons and are
not to be tuned on live results. Nothing here reads or changes a pick, a rating, a price or a list, and nothing switches
by itself: an alarm says what Paul should do.

  lost         a graded pick whose net settlement is below zero (unit_profit < 0); a refund is not a loss
  predicted    1 minus the no-loss chance the pick was ranked by, frozen before kickoff (RATINGS)
  value        (lost - predicted) / sqrt(factor x sum of p(1 - p)); the alarm fires when it is above `line`
  checks       only at set numbers of graded picks in kickoff order: the master at every 100, Lucky_Picks at every 50,
               the cagey list on its last 500 picks at every 250 from 500 on. A check is judged in the first report that
               has enough graded picks, on exactly that many, and is saved: a later result never judges it again

The count holds the picks of forecast runs since START. It starts again from zero only when

  - the no-loss rating changes: another goal-margin correction, a refit of it, or the goals line stand-in switched on or
    off, read from what each archived run recorded (rating), never from today's settings;
  - 1 August comes;
  - Paul clears an alarm that is on, which restarts that alarm alone.

A change to a list's selection rules does not restart it, because each pick is judged against its own frozen rating; nor
does a new research model, which these alarms do not read. An alarm that fired stays on, and judges nothing more, until
it is cleared: the forward review's "Clear a lost-pick alarm" choice on GitHub (performance_tracking.py review
--clear-lost-pick-alarm master). Clearing an alarm that is not on does nothing.

Saved between reports in performance/lost_pick_alarms.json: the checks judged and the times cleared. Most of these
matches are in locked holdouts, so that file, the reports and the workbook hold totals only: never a match, a league or
a line. Shown at the top of the weekly price-edge report, as three rows of the trigger table and, for the master and
Lucky_Picks, on the front page, in the newest weekly file and on the workbook's Dashboard (front_page.py). Standard
library only.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from excel_book import number, parse_utc

KEY = 'lost_pick_alarms'
STATE = Path('performance') / 'lost_pick_alarms.json'
START = datetime(2026, 12, 22, tzinfo=timezone.utc)
BANNER = 'LOST PICKS ALARM'
HEADING = '## Lost picks against predicted'
CLEAR_CHOICES = ('none', 'master', 'lucky', 'cagey')
SEASON_MONTH = 8  # 1 August
PACE = timedelta(days=28)  # a young alarm's expected date uses its list's pace over this long (trigger_table.alarm_date)


@dataclass(frozen=True)
class Alarm:
    key: str
    name: str
    every: int            # a check at every so many graded picks
    back: Optional[int]   # the last so many picks only, and the first check; None: every pick since the count began
    factor: float         # how much more weekly totals vary than independent picks (evaluation/trigger_review, b1)
    line: float
    p: float              # an average pick's predicted chance to lose, and its p(1 - p), on development: they stand in
    variance: float       # for the picks a coming check does not have yet
    stop: str             # step 1, in plain words

    @property
    def first(self) -> int:
        return self.back or self.every


ALARMS = (
    Alarm('master', 'Master', 100, None, 1.1075682, 2.40, .1837873, .1493342,
          "Stop betting the master's picks, or halve your stakes."),
    Alarm('lucky', 'Lucky_Picks', 50, None, 1.0640875, 2.50, .1846883, .1498534,
          'Stop betting Lucky_Picks, or halve your stakes.'),
    Alarm('cagey', 'Cagey list', 250, 500, 1.1371884, 3.05, .2308890, .1747215,
          "Stop betting, or halve your stakes: nearly all of the master's picks are on the cagey list too."))
BY_KEY = {a.key: a for a in ALARMS}
# The no-loss chance each list's picks were ranked by, as its graded file holds it.
RATINGS = {'master': ('ranking_no_loss_probability',), 'lucky': ('ranking_no_loss_probability',),
           'cagey': ('cagey_no_loss_probability', 'corrected_no_loss_probability')}


# --- the arithmetic ------------------------------------------------------------------------------------------------

def value(alarm: Alarm, lost: float, predicted: float, variance: float) -> float:
    return (lost - predicted) / math.sqrt(alarm.factor * variance) if variance > 0 else 0.0


def fires_at(alarm: Alarm, predicted: float, variance: float) -> int:
    """The smallest number of lost picks whose value is above the line."""
    return math.floor(predicted + alarm.line * math.sqrt(alarm.factor * variance)) + 1


def window(alarm: Alarm, picks: Sequence[dict], size: int) -> Sequence[dict]:
    """The picks a check at `size` judges, or those of them that are graded so far."""
    return picks[size - alarm.back if alarm.back else 0:size]


def totals(picks: Iterable[dict]) -> Tuple[int, int, float, float]:
    """(picks, lost, predicted lost, sum of p(1 - p))."""
    picks = list(picks)
    return (len(picks), sum(x['lost'] for x in picks), math.fsum(x['p'] for x in picks),
            math.fsum(x['p'] * (1 - x['p']) for x in picks))


def check(alarm: Alarm, picks: Sequence[dict], size: int) -> dict:
    """The check at `size` graded picks."""
    n, lost, predicted, variance = totals(window(alarm, picks, size))
    z = value(alarm, lost, predicted, variance)
    return {'at': size, 'picks': n, 'lost': lost, 'predicted_lost': round(predicted, 4),
            'fires_at': fires_at(alarm, predicted, variance), 'value': round(z, 4), 'line': alarm.line,
            'fired': z > alarm.line}


# --- when the count starts -----------------------------------------------------------------------------------------

def rating(summary: Mapping) -> Optional[dict]:
    """What a run's no-loss rating was made with, from its archived selection_summary.json: the live goal-margin
    correction of each scope with its fitted model, and the goals line stand-in. None when the run recorded none."""
    live = summary.get('cagey_correction_live')
    if not live:
        return None
    models = summary.get('cagey_corrections') or {}
    fits = {scope: (name, json.dumps(models.get(name), sort_keys=True)) for scope, name in sorted(live.items())}
    return {'correction': fits if summary.get('cagey_correction_enabled', True) else None,
            'stand_in': bool(summary.get('totals_line_fallback'))}


def rating_changes(runs: Iterable[Tuple[datetime, Mapping]]) -> List[Tuple[datetime, str]]:
    """(when, what) for every run whose rating differs from the run before it. `runs`: (generated, summary)."""
    out, before = [], None
    for generated, summary in sorted(runs, key=lambda run: run[0]):
        now = rating(summary)
        if now is None:
            continue
        if before is not None and now != before:
            what = ('the goal-margin correction changed' if now['correction'] != before['correction'] else
                    f"the goals line stand-in was switched {'on' if now['stand_in'] else 'off'}")
            out.append((generated, what))
        before = now
    return out


def count_start(runs: Iterable[Tuple[datetime, Mapping]], clock: datetime, cleared: Sequence[str] = (),
                start: datetime = START) -> Tuple[datetime, str]:
    """(when one alarm's count began, why): the latest of its start, a rating change, 1 August and its own clearing."""
    season = datetime(clock.year - (clock.month < SEASON_MONTH), SEASON_MONTH, 1, tzinfo=timezone.utc)
    begun = [(start, 'the alarms began'), (season, 'a new season began'),
             *rating_changes((when, s) for when, s in runs if when >= start),
             *((parse_utc(when), 'you cleared this alarm') for when in cleared)]
    return max(begun, key=lambda item: item[0])


def archived_runs(root: Path, archive: Iterable[tuple], start: datetime = START) -> List[Tuple[datetime, dict]]:
    """(generated, selection_summary.json) of every archived run since `start`."""
    out = []
    for meta, *_ in archive:
        generated = parse_utc(meta.get('generated_at_utc'))
        path = Path(root) / 'performance' / 'snapshots' / str(meta['git_commit_sha'])[:16] / 'selection_summary.json'
        if generated is not None and generated >= start and path.exists():
            out.append((generated, json.loads(path.read_text(encoding='utf-8'))))
    return out


# --- the picks -----------------------------------------------------------------------------------------------------

def graded_picks(key: str, rows: Iterable[Mapping], start: datetime) -> Tuple[List[dict], int]:
    """(the counted picks in kickoff order, graded picks left out because no rating was frozen with them). A postponed
    or void match has no settlement, so it never counts. `rows`: the list's graded rows (price_edge_tracking.grade)."""
    from performance_tracking import fixture_key
    picks, unrated = [], 0
    for row in rows:
        generated, profit = parse_utc(row.get('snapshot_generated_utc')), number(row.get('unit_profit'))
        if generated is None or generated < start or profit is None:
            continue
        no_loss = next((p for p in (number(row.get(c)) for c in RATINGS[key]) if p is not None), None)
        if no_loss is None:
            unrated += 1
            continue
        order = (str(parse_utc(row.get('kickoff_utc')) or ''), fixture_key(dict(row)), str(row.get('market') or ''))
        picks.append({'order': order, 'p': 1 - no_loss, 'lost': int(profit < 0), 'row': row})
    return sorted(picks, key=lambda x: x['order']), unrated


def offer_key(row: Mapping) -> tuple:
    from performance_tracking import fixture_key
    return (str(row.get('snapshot_commit') or ''), fixture_key(dict(row)), str(row.get('handicap_side') or ''),
            number(row.get('handicap_line')))


def earlier_ratings(rows: Iterable[Mapping]) -> Dict[tuple, float]:
    """{offer: the no-loss chance the earlier goal-margin correction gave it}, from the archived cagey rows of every run.
    Where that correction is the live one (Champions League and Europa League), it is the pick's own rating."""
    out = {}
    for row in rows:
        p = number(row.get('shadow_corrected_no_loss_probability'))
        if p is None and row.get('cagey_correction') == 'D':
            p = number(row.get('cagey_no_loss_probability'))
        if p is not None:
            out[offer_key(row)] = p
    return out


def step_two(picks: Sequence[dict], earlier: Mapping[tuple, float]) -> dict:
    """The totals step 2 compares, on the picks of the check that fired: today's rating against the earlier
    correction, and the picks priced with the goals line stand-in."""
    known = [(x, earlier[offer_key(x['row'])]) for x in picks if offer_key(x['row']) in earlier]
    stand_in = [x for x in picks if number(x['row'].get('fit_totals_line')) not in (None, 2.5)]
    n, lost, predicted, _ = totals(stand_in)
    return {'compared': len(known), 'compared_lost': sum(x['lost'] for x, _ in known),
            'today_predicted': round(math.fsum(x['p'] for x, _ in known), 4),
            'earlier_predicted': round(math.fsum(1 - p for _, p in known), 4),
            'stand_in_picks': n, 'stand_in_lost': lost, 'stand_in_predicted': round(predicted, 4)}


# --- the review ----------------------------------------------------------------------------------------------------

def alarm_on(saved: Mapping) -> Optional[dict]:
    """The check that fired and has not been cleared."""
    cleared = max((parse_utc(t) for t in saved.get('cleared_utc') or []), default=None)
    fired = [c for c in saved.get('checks') or [] if c['fired']
             and (cleared is None or parse_utc(c['judged_at_utc']) > cleared)]
    return fired[-1] if fired else None


def update(alarm: Alarm, saved: Mapping, rows: Iterable[Mapping], runs: Sequence[Tuple[datetime, Mapping]],
           clock: datetime, clear: bool = False, earlier: Callable[[], Mapping[tuple, float]] = dict,
           start: datetime = START) -> Tuple[dict, dict]:
    """(this review's figures, what to save) of one alarm: clears it when asked and on, then judges every check that has
    its picks and was not judged before in this count."""
    saved = {'checks': list(saved.get('checks') or []), 'cleared_utc': list(saved.get('cleared_utc') or [])}
    asked, rows = clear, list(rows)
    clear = clear and alarm_on(saved) is not None
    if clear:
        saved['cleared_utc'].append(clock.isoformat())
    since, why = count_start(runs, clock, saved['cleared_utc'], start)
    picks, unrated = graded_picks(alarm.key, rows, since)
    judged = [c for c in saved['checks'] if c['count_from_utc'] == since.isoformat()]
    size = judged[-1]['at'] + alarm.every if judged else alarm.first
    while alarm_on(saved) is None and len(picks) >= size:
        found = {'count_from_utc': since.isoformat(), 'judged_at_utc': clock.isoformat(), **check(alarm, picks, size)}
        if found['fired']:
            found['step_two'] = step_two(window(alarm, picks, size), earlier())
        saved['checks'].append(found)
        judged.append(found)
        size += alarm.every
    n, lost, predicted, variance = totals(window(alarm, picks, size))   # progress only: no check is judged on it
    missing = (alarm.back or size) - n      # picks the next check still waits for, at the past average
    return {'name': alarm.name, 'count_from_utc': since.isoformat(), 'why': why, 'graded_picks': len(picks),
            'without_a_rating': unrated, 'counted': n, 'lost': lost, 'predicted_lost': round(predicted, 4),
            'value': round(value(alarm, lost, predicted, variance), 4), 'line': alarm.line,
            'recent_picks': len(graded_picks(alarm.key, rows, clock - PACE)[0]), 'next_check': size, 'next_check_picks': alarm.back or size,
            'fires_at': fires_at(alarm, predicted + missing * alarm.p, variance + missing * alarm.variance),
            'last_check': judged[-1] if judged else None, 'on': alarm_on(saved),
            'nothing_to_clear': asked and not clear}, saved


def review(root: Path, lists: Mapping[str, Iterable[Mapping]], runs: Sequence[Tuple[datetime, Mapping]], clock: datetime,
           clear: Optional[str] = None, earlier: Callable[[], Mapping[tuple, float]] = dict) -> Tuple[dict, dict]:
    """(the section's figures, the file to save) for every alarm. `lists`: alarm key -> the list's graded rows. `clear`:
    the alarm Paul cleared with this review, if any."""
    path = Path(root) / STATE
    saved = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}   # an unreadable file stops here
    figures, state = {}, {}
    for alarm in ALARMS:
        figures[alarm.key], state[alarm.key] = update(alarm, saved.get(alarm.key) or {}, lists[alarm.key], runs, clock,
                                                      clear == alarm.key, earlier)
    return {'reviewed_at_utc': clock.isoformat(), 'alarms': figures}, state


# --- what the reports say ------------------------------------------------------------------------------------------

COLUMNS = ('List', 'Graded picks', 'Lost', 'Predicted lost', 'Fires at', 'Next check', 'Status')
ON = 'ALARM ON'
MEANING = ('A lost pick ended below zero; a refund is not a loss. Predicted lost is what the ratings expected before '
           'kickoff. "Fires at" is for the next check. Totals only, because these matches are in locked test periods.')


def _day(stamp: Any) -> str:
    return f'{parse_utc(stamp):%d %b %Y}'.lstrip('0')


def _figures(info: Optional[Mapping]) -> List[Tuple[str, dict]]:
    """(key, figures) of every alarm in ALARMS order; the saved summary sorts its keys."""
    found = (info or {}).get('alarms') or {}
    return [(alarm.key, found[alarm.key]) for alarm in ALARMS if alarm.key in found]


def shown(info: Optional[Mapping]) -> List[dict]:
    """One row per alarm for the reports and the workbook: COLUMNS, `key` and `on`. An alarm that is on shows the check
    that fired; any other shows the picks its next check has so far (the cagey list's checks count the last 500)."""
    out = []
    for key, found in _figures(info):
        on, last = found['on'], found['last_check']
        if on:
            row = (str(on['picks']), str(on['lost']), f"{on['predicted_lost']:.1f}", f"{on['fires_at']} lost",
                   'none until you clear it', f"{ON} since {_day(on['judged_at_utc'])}")
        else:
            row = (f"{found['counted']} of {found['next_check_picks']}", str(found['lost']),
                   f"{found['predicted_lost']:.1f}", f"about {found['fires_at']} lost",
                   f"at {found['next_check']} picks, {found['next_check'] - found['graded_picks']} to go",
                   f"quiet at {last['at']} picks: {last['lost']} lost, {last['predicted_lost']:.1f} predicted" if last
                   else 'quiet, no check yet')
        out.append({**dict(zip(COLUMNS, (found['name'], *row))), 'key': key, 'on': bool(on)})
    return out


def summary_line(info: Mapping) -> str:
    on = [row['List'] for row in shown(info) if row['on']]
    return 'Alarm on: ' + ', '.join(on) + '. What to do is below.' if on else 'No alarm is on.'


def fired_line(on: Mapping) -> str:
    return (f"{on['lost']} of {on['picks']} picks lost, where the ratings predicted {on['predicted_lost']:.1f}. The alarm "
            f"fires at {on['fires_at']}. With nothing wrong it still fires in about 1 season in 20.")


def steps(key: str, on: Mapping, exact: bool = True) -> List[str]:
    """What Paul does when an alarm is on: the four steps of evaluation/trigger_review/report.md, section 3. Without
    `exact` (the workbook) the settings are in plain words only."""
    two = on.get('step_two') or {}
    same = bool(two.get('compared')) and two['today_predicted'] == two['earlier_predicted']  # it is the live one already
    compare = 'See which rating was closer. '
    if two.get('compared'):
        which = (f"these {two['compared']} picks" if two['compared'] == on['picks'] else
                 f"the {two['compared']} picks that have both ratings")
        compare += (f"On {which}, {two['compared_lost']} lost: "
                    f"today's rating predicted {two['today_predicted']:.1f}, the earlier goal-margin correction "
                    f"{two['earlier_predicted']:.1f}.")
    else:
        compare += 'No pick here has a rating from the earlier goal-margin correction to compare with.'
    compare += (f" Priced with the goals line stand-in: {two['stand_in_picks']}, with {two['stand_in_lost']} lost and "
                f"{two['stand_in_predicted']:.1f} predicted." if two.get('stand_in_picks') else
                ' None was priced with the goals line stand-in.')
    back, off = ((' (cagey_correction_config.json: cagey_correction_live.domestic "D")',
                  ' (cagey_correction_config.json: totals_line_fallback false)') if exact else ('', ''))
    go_back = ('These picks were already rated by the earlier correction, so there is nothing to go back to.' if same else
               f'Only if the earlier correction is closer to the results, go back to it{back}.')
    return [BY_KEY[key].stop, compare,
            f'{go_back} If the stand-in picks explain the losses, turn the stand-in off'
            f"{'' if same else ' instead'}{off}. If neither does, change nothing."
            + ('' if exact else ' The weekly report names the exact settings.'),
            'Clear the alarm: on GitHub open Actions, "Forward performance review", "Run workflow", choose '
            f'"{key}" under "Clear a lost-pick alarm" and run it. Only this alarm starts again, from the next forecast '
            'run. If you changed the rating in step 3, all three counts start again by themselves. If the next report '
            'still shows the alarm, run it once more.']


def notes(info: Mapping, keys: Sequence[str] = tuple(BY_KEY)) -> List[str]:
    """What changed a count of `keys`: restarts, a clearing done or refused, and graded picks that hold no rating."""
    out = []
    for key, found in _figures(info):
        if key not in keys:
            continue
        if parse_utc(found['count_from_utc']) != START and not found['on']:
            out.append(f"{found['name']}: counting again since {_day(found['count_from_utc'])}, when {found['why']}.")
        if found['nothing_to_clear']:
            out.append(f"{found['name']}: you asked to clear this alarm, but it was not on, so its count carries on.")
        if found['without_a_rating']:
            out.append(f"{found['name']}: {found['without_a_rating']} graded picks have no frozen rating and are left out.")
    return out


def on_lines(info: Optional[Mapping]) -> List[str]:
    """Every alarm that is on, with its steps in full."""
    out = []
    for key, found in _figures(info):
        if found['on']:
            out += [f"> **{BANNER}: {found['name']}**: {fired_line(found['on'])}", '>', '> What to do:', '>',
                    *(f'> {i}. {step}' for i, step in enumerate(steps(key, found['on']), start=1)), '']
    return out


def lines(info: Optional[Mapping]) -> List[str]:
    """The section at the top of the weekly price-edge report; nothing for a review from before the alarms."""
    if not info:
        return []
    if info.get('unavailable'):
        return [HEADING, '', f"> **The lost-pick alarms could not be worked out in this review**: {info['unavailable']}. "
                "Nothing is watching the lost picks until this is fixed.", '']
    out = [HEADING, '', f'**{summary_line(info)}** {MEANING}', '', *on_lines(info)]
    out += ['| ' + ' | '.join(COLUMNS) + ' |', '|---|---:|---:|---:|---|---|---|']
    out += ['| ' + ' | '.join(f'**{row[c]}**' if row['on'] and c == 'Status' else row[c] for c in COLUMNS) + ' |'
            for row in shown(info)]
    return out + ['', *(f'- {note}' for note in notes(info)), *([''] if notes(info) else [])]
