"""The reviews that are judged once (Paul, 22 Dec 2026; report only): rules 5 to 10 of
evaluation/trigger_review/report.md, whose sizes, measures and lines are used as written there and are not to be tuned
on live results. Nothing here reads or changes a pick, a rating, a price or a list, and nothing switches by itself: a
review that fires names the setting Paul would change.

  research          does the value list lose more picks than today's domestic research model predicts? 600 graded picks
                    and 12 weeks; fires when the 95% interval of lost minus predicted lost is entirely above zero
  european          does the Champions League and Europa League research model price Asian handicaps worse than the one
                    before it? Every graded match of the season, from EUROPE_FROM (after the last final); fires when the
                    mean log-loss difference is more than 2.60 standard errors above zero (2.75 when the count is nearer
                    189 matches than 234)
  correction_none   does the goal-margin correction predict wins by two or more goals worse than no correction? 600
                    graded matches and 12 weeks, in the report that holds the live correction's own one review
                    (research_monitoring, check 4); fires when the interval of its log loss minus the uncorrected one's
                    is entirely above zero
  stand_in          do picks priced with the goals line stand-in avoid a loss less often than predicted? 200 graded
                    picks and 12 weeks; fires as `research`
  championship      do the master's Championship picks lose more than predicted? 200 graded picks and 12 weeks; as above
  lucky_lines       do plus lines lose less often than other lines, on the master's picks since the change? 400 graded
                    picks in each group. No outcome fires: it is due for DUE_DAYS days after it is judged, and Paul reads it

Each is judged in the first weekly report that has both its picks (or matches) and its weeks: on the first picks in
kickoff order that reach both, so on exactly the first N once the weeks are there, never on later ones. The verdict is
saved (performance/one_time_reviews.json) and never worked out again; until then the reports show progress only, with no
"firing" or "due". Intervals and standard errors take whole kickoff weeks as the unit. A review whose setting is already
off, or was switched after it fired, stops counting and says so.

Most of these matches are in locked holdouts, so the saved file, the reports and the workbook hold totals only: never a
match, a league or a line. Shown in the weekly price-edge report (lines, alert) and as rows of the trigger table.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from excel_book import number, parse_utc

KEY = 'one_time_reviews'
STATE = Path('performance') / 'one_time_reviews.json'
HEADING = '## One-time reviews'
BANNER, LUCKY_BANNER = 'ONE-TIME REVIEW FIRED', 'LUCKY PLUS-LINE REVIEW DUE'
ROOT = Path(__file__).resolve().parent  # the live settings
PICKS, LOSS, LINES = 'lost picks', 'log loss', 'two groups'  # what a review measures
EUROPE_FROM = datetime(2027, 6, 8, tzinfo=timezone.utc)  # three days after the Champions League final, 5 June 2027
EUROPE_LINES = ((234, 2.60), (189, 2.75))  # (matches the season holds, standard errors): the nearer count's line
DUE_DAYS = 28


@dataclass(frozen=True)
class Review:
    key: str
    name: str                                   # as the trigger table names it
    question: str
    need: int
    weeks: int
    unit: str
    measure: str
    against: str                                # what a log loss is compared with
    switch: str                                 # what Paul would change, in plain words
    setting: str                                # the exact file and value
    live: Tuple[str, Tuple[str, ...], Any]      # (file, path, value) while what it reviews is live


REVIEWS = (
    Review('research', 'Domestic research model', "whether the value list loses more picks than today's domestic research "
           'model predicts', 600, 12, 'graded value picks', PICKS, '', 'go back to the research model before it',
           'research_config.json research_model.domestic "C6S2"',
           ('research_config.json', ('research_model', 'domestic'), 'A2')),
    Review('european', 'European research model', 'whether the Champions League and Europa League research model prices '
           'Asian handicaps worse than the one before it', 189, 1, 'graded matches', LOSS, 'the older model',
           'go back to the older European model', 'research_config.json live.european "v4"',
           ('research_config.json', ('live', 'european'), 'v6')),
    Review('correction_none', 'Goal-margin correction, against none', 'whether the correction predicts wins by two or more '
           'goals worse than no correction', 600, 12, 'graded matches', LOSS, 'no correction', 'turn the correction off',
           'cagey_correction_config.json cagey_correction_enabled false',
           ('cagey_correction_config.json', ('cagey_correction_enabled',), True)),
    Review('stand_in', 'Goals line stand-in', "whether picks priced without Pinnacle's 2.5 goals line lose more often than "
           'predicted', 200, 12, 'graded picks', PICKS, '', 'turn the stand-in off, so matches without a 2.5 line go '
           'unpriced', 'cagey_correction_config.json totals_line_fallback false',
           ('cagey_correction_config.json', ('totals_line_fallback',), True)),
    Review('championship', 'Championship', "whether the master's Championship picks lose more often than predicted", 200,
           12, 'graded master picks', PICKS, '', 'take the Championship out of the lists',
           'championship_config.json shortlists "excluded"', ('championship_config.json', ('shortlists',), 'included')),
    Review('lucky_lines', 'Lucky_Picks plus lines first', 'whether plus lines really lose less often than other lines, on '
           "the master's picks", 400, 1, 'graded picks', LINES, '', 'your choice: nothing says Lucky_Picks should change',
           'lucky_picks_config.json tiers.line_order',
           ('lucky_picks_config.json', ('live',), None)))
BY_KEY = {r.key: r for r in REVIEWS}
LINE_GROUPS = ('plus', 'other')  # lucky_picks.LINE_GROUPS


# --- the arithmetic ------------------------------------------------------------------------------------------------

def first_enough(weeks: Sequence[str], need: int, need_weeks: int) -> Optional[int]:
    """How many of the first items, in kickoff order, reach both `need` items and `need_weeks` weeks; None if they do
    not. `weeks`: each item's kickoff week."""
    seen = set()
    for i, week in enumerate(weeks, start=1):
        seen.add(week)
        if i >= need and len(seen) >= need_weeks:
            return i
    return None


def interval(values: Sequence[float], weeks: Sequence[str]) -> Tuple[float, float, float]:
    """(mean, low, high): the 95% interval resamples whole kickoff weeks, as every weekly report's."""
    from ah_close_backtest import block_bootstrap
    return block_bootstrap(np.asarray(values, float), np.asarray(weeks))


def standard_error(values: Sequence[float], weeks: Sequence[str]) -> Optional[float]:
    """The mean's standard error with whole weeks as the unit; None under two weeks."""
    names, index = np.unique(np.asarray(weeks), return_inverse=True)
    k = len(names)
    if k < 2:
        return None
    values = np.asarray(values, float)
    total, count = np.bincount(index, weights=values), np.bincount(index)
    left = total - values.mean() * count
    return float(math.sqrt((left ** 2).sum() * k / (k - 1)) / count.sum())


def week_of(kickoff: datetime) -> str:
    year, week, _ = kickoff.isocalendar()
    return f'{year}-W{week:02d}'


# --- what each review counts ---------------------------------------------------------------------------------------

def lost_items(rows: Iterable[Mapping], columns: Sequence[str], once: bool = True) -> List[dict]:
    """Graded picks in kickoff order: `x` lost minus the predicted chance to lose (1 minus the no-loss chance frozen in the
    first filled of `columns`). `once`: the latest forecast's pick alone where a match has several. A postponed or void
    match has no settlement, so it never counts."""
    from performance_tracking import fixture_key
    found, latest = [], {}
    for row in rows:
        profit, kickoff = number(row.get('unit_profit')), parse_utc(row.get('kickoff_utc'))
        no_loss = next((p for p in (number(row.get(c)) for c in columns) if p is not None), None)
        if profit is None or no_loss is None or kickoff is None:
            continue
        match = fixture_key(dict(row))
        item = {'order': (str(kickoff), match, str(row.get('market') or '')), 'week': week_of(kickoff),
                'lost': int(profit < 0), 'p': 1 - no_loss, 'x': int(profit < 0) - (1 - no_loss)}
        captured = str(row.get('snapshot_captured_utc') or row.get('snapshot_generated_utc') or '')
        if not once:
            found.append(item)
        elif match not in latest or captured > latest[match][0]:
            latest[match] = (captured, item)
    return sorted(found or [item for _, item in latest.values()], key=lambda i: i['order'])


def research_items(rows: Iterable[Mapping]) -> List[dict]:
    """The value list's picks that today's domestic research model (A2) ranked."""
    from research_no_loss_live import A2_VERSION
    return lost_items([r for r in rows if r.get('research_no_loss_model') == A2_VERSION],
                      ('research_no_loss_probability',))


def championship_items(rows: Iterable[Mapping]) -> List[dict]:
    from championship_review import LEAGUE
    return lost_items([r for r in rows if r.get('league') == LEAGUE], ('ranking_no_loss_probability',))


def correction_items(rows: Iterable[Mapping]) -> List[dict]:
    """The correction-monitoring matches (price_edge_tracking.grade_monitoring): `x` the corrected minus the uncorrected
    log loss on winning by two or more goals."""
    out = []
    for row in rows:
        gain = number(row.get('log_loss_gain_2plus'))
        if row.get('state') == 'GRADED' and gain is not None:
            out.append({'order': (str(parse_utc(row.get('kickoff_utc'))), str(row.get('fixture_key') or '')),
                        'week': str(row['gameweek']), 'x': -gain})
    return sorted(out, key=lambda i: i['order'])


def line_items(rows: Iterable[Mapping]) -> Dict[str, List[dict]]:
    """The master's Asian handicap picks by line group, of runs since plus lines are drawn first."""
    import lucky_picks
    change = parse_utc(lucky_picks.load_config()['tiers']['line_order']['review']['change_utc'])
    rows = [r for r in rows if (made := parse_utc(r.get('snapshot_generated_utc'))) is not None and made >= change]
    return {group: lost_items([r for r in rows if lucky_picks.line_group(r) == group], ('ranking_no_loss_probability',))
            for group in LINE_GROUPS}


# --- judging -------------------------------------------------------------------------------------------------------

def figures(items: Sequence[Mapping]) -> dict:
    out = {'counted': len(items), 'weeks': len({i['week'] for i in items}),
           'mean': round(math.fsum(i['x'] for i in items) / len(items), 6) if items else None}
    if items and 'lost' in items[0]:
        out.update(lost=sum(i['lost'] for i in items), predicted_lost=round(math.fsum(i['p'] for i in items), 4))
    return out


def judge(review: Review, items: Sequence[Mapping]) -> Optional[dict]:
    """The verdict on the first items that reach the review's size and weeks; None before that."""
    cut = first_enough([i['week'] for i in items], review.need, review.weeks)
    if cut is None:
        return None
    part = items[:cut]
    _, low, high = interval([i['x'] for i in part], [i['week'] for i in part])
    return {**figures(part), 'interval_95': [round(low, 6), round(high, 6)], 'fired': bool(low > 0)}


def judge_european(found: Mapping, clock: datetime) -> Optional[dict]:
    """The verdict on every graded European match (research_monitoring.ce3n_check), after the season's last final."""
    n, mean, error = found['matches'], found['ce3n_minus_ce_log_loss'], found['standard_error']
    if clock < EUROPE_FROM or n < BY_KEY['european'].need or not error:
        return None
    line = min(EUROPE_LINES, key=lambda known: abs(known[0] - n))[1]
    return {'counted': n, 'weeks': found['weeks'], 'mean': round(mean, 6), 'standard_error': round(error, 6), 'line': line,
            'fired': bool(mean > line * error)}


def judge_lines(groups: Mapping[str, Sequence[Mapping]]) -> Optional[dict]:
    """Plus lines minus other lines in lost picks, on the first picks of each group that reach the size."""
    from clv_scoreboard import week_difference
    review = BY_KEY['lucky_lines']
    cuts = {g: first_enough([i['week'] for i in groups[g]], review.need, review.weeks) for g in LINE_GROUPS}
    if None in cuts.values():
        return None
    parts = {g: list(groups[g][:cuts[g]]) for g in LINE_GROUPS}
    every = [(i, g) for g in LINE_GROUPS for i in parts[g]]
    gap = week_difference([i['lost'] for i, _ in every], [i['week'] for i, _ in every], [g for _, g in every],
                          'other', 'plus')
    low, high = gap['low'], gap['high']
    return {'groups': {g: {'counted': len(p), 'lost': sum(i['lost'] for i in p)} for g, p in parts.items()},
            'counted': len(every), 'weeks': len({i['week'] for i, _ in every}), 'mean': round(gap['difference'], 6),
            'interval_95': None if low is None else [round(low, 6), round(high, 6)], 'fired': False}


def is_live(review: Review, folder: Path = ROOT) -> bool:
    """Is what the review watches still switched on? (The plus-line order: always, as no outcome says to change it.)"""
    file, path, wanted = review.live
    if wanted is None:
        return True
    value = json.loads((folder / file).read_text(encoding='utf-8'))
    for part in path:
        value = (value or {}).get(part)
    return value == wanted


def load(root: Path) -> dict:
    path = Path(root) / STATE
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}   # an unreadable file stops the review


def review(root: Path, rows: Mapping[str, Iterable[Mapping]], research: Optional[Mapping], clock: datetime,
           folder: Path = ROOT) -> Tuple[dict, dict]:
    """(the section's figures, the file to save). `rows`: 'research list' and 'master', the lists' graded rows; 'stand-in',
    the graded picks priced with the goals line stand-in; 'monitoring', the correction-monitoring matches. `research`:
    this review's research_monitoring figures (None when it failed: the two reviews that need them wait)."""
    saved, out = load(root), {}
    research = research or {}
    items = {'research': research_items(rows['research list']), 'championship': championship_items(rows['master']),
             'correction_none': correction_items(rows['monitoring']),
             'stand_in': lost_items(rows['stand-in'], ('cagey_no_loss_probability', 'corrected_no_loss_probability'),
                                    once=False)}
    europe, lines_ = research.get('ce3n'), line_items(rows['master'])
    waits = not (research.get('cagey') or {}).get('review')  # the live correction's own review, saved or judged today
    for item in REVIEWS:
        key, live = item.key, is_live(item, folder)
        if item.measure == LINES:
            now = {'groups': {g: figures(found) for g, found in lines_.items()}}
        elif key == 'european':
            now = ({'counted': europe['matches'], 'weeks': europe['weeks'], 'mean': europe['ce3n_minus_ce_log_loss']}
                   if europe else {'missing': True})
        else:
            now = figures(items[key])
        if key not in saved and live:
            verdict = (judge_lines(lines_) if item.measure == LINES else
                       judge_european(europe, clock) if key == 'european' and europe else
                       None if key == 'european' or (key == 'correction_none' and waits) else judge(item, items[key]))
            if verdict is not None:
                saved[key] = {'judged_at_utc': clock.isoformat(), **verdict}
        out[key] = {**now, 'live': live, 'verdict': saved.get(key),
                    **({'waits': True} if key == 'correction_none' and waits else {})}
    return {'reviewed_at_utc': clock.isoformat(), 'reviews': out}, saved


# --- what the reports say ------------------------------------------------------------------------------------------

COLUMNS = ('Review', 'Question', 'Judged once, at', 'So far', 'Result')
MEANING = ('Each is judged once, in the first report that has its picks or matches and its weeks, and the result is saved. '
           'Until then this shows progress only. Nothing switches by itself. Totals only, because these matches are in '
           'locked test periods.')


def _day(stamp: Any) -> str:
    when = stamp if isinstance(stamp, datetime) else parse_utc(stamp)
    return f'{when:%d %b %Y}'.lstrip('0')


def _found(info: Optional[Mapping]) -> List[Tuple[Review, dict]]:
    """(review, figures) in REVIEWS order; the saved summary sorts its keys."""
    found = (info or {}).get('reviews') or {}
    return [(r, found[r.key]) for r in REVIEWS if r.key in found]


def firing(item: Review, found: Mapping) -> bool:
    """The review fired and its setting has not been changed since."""
    verdict = found.get('verdict')
    return bool(verdict and verdict['fired'] and found['live'])


def lucky_due(item: Review, found: Mapping, reviewed: Any) -> bool:
    """The plus-line review was judged within DUE_DAYS of this report."""
    verdict = found.get('verdict')
    return bool(item.measure == LINES and verdict
                and parse_utc(reviewed) - parse_utc(verdict['judged_at_utc']) < timedelta(days=DUE_DAYS))


def size_text(item: Review) -> str:
    if item.key == 'european':
        return f'the first report from {_day(EUROPE_FROM)}, after the last final, with at least {item.need} matches'
    if item.measure == LINES:
        return f'{item.need} {item.unit} in each line group'
    text = f'{item.need} {item.unit} and {item.weeks} weeks'
    return text + (", in the report that holds the live correction's own review" if item.key == 'correction_none' else '')


def note(item: Review, found: Mapping) -> str:
    """The figures so far, after the counts; no status."""
    if item.measure == LINES:
        return '; '.join(f"{g} lines: {f['lost']} lost, {f['predicted_lost']:.1f} predicted"
                         for g in LINE_GROUPS if (f := found['groups'].get(g)) and f['counted'])
    if not found.get('counted') or found.get('mean') is None:
        return ''
    if item.measure == PICKS:
        return f"{found['lost']} lost, {found['predicted_lost']:.1f} predicted"
    return f"log loss {found['mean']:+.4f} against {item.against}, where below zero is better"


def so_far(item: Review, found: Mapping) -> str:
    if found.get('missing'):
        return 'not worked out in this review'
    counts = (' and '.join(f"{found['groups'][g]['counted']} of {item.need} on {g} lines" for g in LINE_GROUPS)
              if item.measure == LINES else
              f"{found['counted']} {item.unit}, {found['weeks']} weeks" if item.key == 'european' else
              f"{found['counted']} of {item.need} {item.unit}, {found['weeks']} of {item.weeks} weeks")
    return '; '.join(part for part in (counts, note(item, found)) if part)


def verdict_text(item: Review, verdict: Mapping) -> str:
    """The saved figures in one line."""
    spread = lambda scale, form: ('' if not verdict.get('interval_95') else ' (95% interval '
                                  + ' to '.join(format(scale * v, form) for v in verdict['interval_95']) + ')')
    if item.measure == LINES:
        rates = {g: 100 * f['lost'] / f['counted'] for g, f in verdict['groups'].items()}
        return (f"plus lines lost {rates['plus']:.1f} per 100 and other lines {rates['other']:.1f}: a difference of "
                f"{100 * verdict['mean']:+.1f}{spread(100, '+.1f')}, on the first {item.need} picks of each")
    if item.measure == PICKS:
        return (f"{verdict['lost']} of {verdict['counted']} picks lost, {verdict['predicted_lost']:.1f} predicted: "
                f"{100 * verdict['mean']:+.1f} per 100{spread(100, '+.1f')}")
    text = f"log loss {verdict['mean']:+.4f} against {item.against}{spread(1, '+.4f')}, over {verdict['counted']} matches"
    if 'line' in verdict:
        text += f": {verdict['mean'] / verdict['standard_error']:+.2f} standard errors, where above {verdict['line']:.2f} fires"
    return text


def result(item: Review, found: Mapping) -> str:
    verdict = found.get('verdict')
    if not verdict:
        return '—' if found['live'] else 'stopped: its setting is already switched'
    outcome = ('for you to read' if item.measure == LINES else 'did not fire, kept' if not verdict['fired'] else
               'FIRED' if found['live'] else 'fired, and the setting has been switched since')
    return f"judged {_day(verdict['judged_at_utc'])}, {outcome}: {verdict_text(item, verdict)}"


def alert(info: Optional[Mapping]) -> List[str]:
    """The banners at the top of the weekly price-edge report."""
    out = []
    for item, found in _found(info):
        if firing(item, found):
            out += [f"> **{BANNER}: {item.name}**: judged on {_day(found['verdict']['judged_at_utc'])}, "
                    f"{verdict_text(item, found['verdict'])}. You would {item.switch}: {item.setting}. Nothing switches by "
                    'itself.', '']
        elif lucky_due(item, found, info['reviewed_at_utc']):
            out += [f"> **{LUCKY_BANNER}**: judged on {_day(found['verdict']['judged_at_utc'])}, "
                    f"{verdict_text(item, found['verdict'])}. Whether plus lines stay first is your decision.", '']
    return out


def lines(info: Optional[Mapping]) -> List[str]:
    """The weekly price-edge report's section; nothing for a review from before it."""
    if not info:
        return []
    if info.get('unavailable'):
        return [HEADING, '', f"> **The one-time reviews could not be worked out in this review**: {info['unavailable']}. "
                'Nothing was judged, and the saved results are unchanged.', '']
    out = [HEADING, '', MEANING, '', '| ' + ' | '.join(COLUMNS) + ' |', '|---|---|---|---|---|']
    out += [f'| {item.name} | {item.question} | {size_text(item)} | {so_far(item, found)} | {result(item, found)} |'
            for item, found in _found(info)]
    return out + ['']
