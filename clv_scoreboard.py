"""Closing-line value scoreboard (reporting only; Paul, 15 Dec 2026).

For every graded pick of the master, the cagey tier, the research (value) list and Lucky_Picks, as the weekly
price-edge review grades them from archived runs: the price taken against Pinnacle's closing price for the same line.
Nothing reads it to decide: no forecast, probability, list, rank, label, grade or switch changes, and no module but the
weekly review (price_edge_tracking) and pipeline_health imports it.

The close, per pick (the first that prices the pick's own line, observed after the pick was captured and before
kickoff):

1. the closing collector (closing_odds; near-kickoff Pinnacle quotes, the close the review already grades with);
2. the line history (line_history; hourly Pinnacle snapshots): the line's price in force at the last recorded snapshot
   before kickoff, used only when that snapshot is at most LINE_HISTORY_MAX_MINUTES (90) before kickoff.

The line is the pick's own: an Asian handicap line's two-way pair (a home line h is the away line -h). Archived picks
whose market settles exactly as an AH +-0.5 line (home or away win, 1X, X2) and AH +-0.5 picks without the pair take
Pinnacle's 1X2 close instead, labelled "1X2 (same settlement)"; Over 1.5 and Double Chance 12 (archived runs only) take
their own market's close. A pick no source prices has no close and says why: a missing close is never priced from a
model, an alternate line or another bookmaker.

Per pick:
  clv                        price taken x Pinnacle's margin-free close probability - 1 (power method, as clv_report)
  probability_change_points  100 x (margin-free close probability - margin-free probability at the pick's run), the
                             run's own frozen Pinnacle quote for the line (master_heads_up.fair_share); blank when the
                             run holds no such quote
  line_history_move          from that run quote to the line history's last snapshot before kickoff (after capture,
                             any age): "against" (the margin-free probability fell: the price drifted), "for" or
                             "unchanged"

Per list, and per list and league (the Championship always shown): graded picks, fixtures, kickoff weeks, the share with
a close and its sources, mean CLV and mean probability change with 95% intervals from resampled whole kickoff weeks, and
the share of measurable picks whose price moved against them before kickoff.

Locked holdouts (CLAUDE.md; evaluation_harness_config.json): picks inside one are counted in the aggregate tables only.
They are left out of the per-pick file, and no model or rule decision reads anything here.

Outputs (football_output_v2/performance/clv_scoreboard/, LF): summary.json, report.md and picks.csv (picks outside any
locked holdout). pipeline_health.json carries the summary's `coverage` (share of graded picks with a real close).
"""
from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

VERSION = 'clv-scoreboard-v1'
OUTPUT_DIR = Path('performance') / 'clv_scoreboard'
LINE_HISTORY_MAX_MINUTES = 90
BOOTSTRAP_DRAWS = 2000
MIN_INTERVAL_WEEKS = 3  # fewer kickoff weeks give no interval: two weeks resampled is not an interval
SEED = 20261215
COVERAGE_DAYS = 7
GRADED_STATUSES = ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')
CHAMPIONSHIP = 'Championship'
HARNESS_CONFIG = Path(__file__).with_name('evaluation_harness_config.json')
# The cagey refit forward holdout (docs/plan.md, Decisions, "Cagey refit forward holdout (9 Dec 2026)"): every domestic
# match of the eight leagues kicking off from 10 Dec 2026 (scripts/cagey_drift_check.CAGEY_REFIT_HOLDOUT_START).
CAGEY_REFIT_HOLDOUT_START = datetime(2026, 12, 10, tzinfo=timezone.utc)

COLLECTOR, LINE_HISTORY = 'closing collector', 'line history'
SAME_SETTLEMENT = ', 1X2 (same settlement)'
AGAINST, FOR, UNCHANGED = 'against', 'for', 'unchanged'
PICK_COLUMNS = ('list', 'league', 'home_team', 'away_team', 'kickoff_utc', 'week', 'market', 'side', 'line',
                'price_taken', 'captured_at_utc', 'result_status', 'unit_profit', 'close_source', 'close_at_utc',
                'close_minutes_before_kickoff', 'close_probability', 'clv', 'entry_probability',
                'probability_change_points', 'line_history_last_probability', 'line_history_last_at_utc',
                'line_history_move', 'no_close_reason')


# --- small helpers -------------------------------------------------------------------------------------------------

def _utc(value) -> Optional[datetime]:
    from performance_tracking import utc
    return utc(value)


def _number(value) -> Optional[float]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _present(value) -> bool:
    return value is not None and not (isinstance(value, float) and math.isnan(value)) and value != ''


def week_of(kickoff: Optional[datetime]) -> Optional[str]:
    if kickoff is None:
        return None
    year, week, _ = kickoff.isocalendar()
    return f'{year}-W{week:02d}'


def target(row: Mapping) -> Optional[Tuple[str, Optional[str], Optional[float]]]:
    """(kind, side, line) the pick settles as: ('AH', side, line) for Asian handicaps and the markets that settle as
    AH +-0.5 (price_edge_tracking.ah_line), ('OVER_1_5', None, 1.5) and ('DC12', None, None) for the archived non-AH
    markets the review grades; None otherwise."""
    from price_edge_tracking import OVER_1_5, ah_line
    market = str(row.get('market') or '')
    if market == 'Double Chance 12':
        return 'DC12', None, None
    if market == OVER_1_5:
        return 'OVER_1_5', None, 1.5
    found = ah_line(market, row.get('handicap_side'), row.get('handicap_line'))
    return None if found is None else ('AH', found[0], float(found[1]))


def _half(line: Optional[float]) -> bool:
    return line is not None and abs(abs(line) - 0.5) < 1e-9


def _from_one_x_two(fair: Mapping[str, float], side: str, line: float) -> Optional[float]:
    """The AH +-0.5 share from a margin-free 1X2: -0.5 is the side's win, +0.5 is not the opponent's win."""
    if not all(k in fair and fair[k] is not None for k in ('home', 'draw', 'away')):
        return None
    opponent = 'away' if side == 'home' else 'home'
    return fair[side] if line < 0 else 1 - fair[opponent]


# --- closing collector ---------------------------------------------------------------------------------------------

def collector_share(kind: str, side: Optional[str], line: Optional[float], equivalent: bool):
    """A share function over one observation's quotes (price_edge_tracking.closing_for): the exact line, or with
    `equivalent` the 1X2 for an AH +-0.5 line."""
    from asian_handicap import label
    from clv_report import fair_closing_prices
    from price_edge_tracking import close_dc12_share, close_over_share

    def share(quotes):
        if kind == 'OVER_1_5':
            return close_over_share(quotes)
        if kind == 'DC12':
            return close_dc12_share(quotes)
        fair = fair_closing_prices(quotes)
        if equivalent:
            return _from_one_x_two(fair, side, line)
        return fair.get(label(side, line))
    return share


def collector_close(row: Mapping, observations: Sequence[dict], kind: str, side, line):
    """(observed_at, probability, source) from the closing collector, or None."""
    from price_edge_tracking import closing_for
    tries = [(False, COLLECTOR)]
    if kind == 'AH' and _half(line):
        tries.append((True, COLLECTOR + SAME_SETTLEMENT))
    for equivalent, source in tries:
        found = closing_for(dict(row), list(observations), side, line,
                            share=collector_share(kind, side, line, equivalent))
        if found is not None and found[1] is not None and 0 < found[1] < 1:
            return found[0], float(found[1]), source
    return None


# --- line history --------------------------------------------------------------------------------------------------

class LineHistory:
    """The recorded Pinnacle lines (line_history.py), indexed per fixture, and the times a board was recorded: the
    usage log's RECORDED line-history runs plus every snapshot file's stamp (a run whose board changed nothing writes
    no file)."""

    def __init__(self, root: Optional[Path], records: Optional[Sequence[Mapping]] = None, clock=None, since=None):
        import line_history
        self.rows: Dict[Tuple[str, str, Optional[float]], List[Mapping]] = {}
        self.boards: List[datetime] = []
        if root is None or not Path(root).exists():
            return
        root = Path(root)
        for row in line_history.history(root, since=since, until=clock):
            line = _number(row.get('line')) if row.get('line') not in (None, '') else None
            self.rows.setdefault((row['fixture_key'], row['market'], None if line is None else round(line, 4)),
                                 []).append(row)
        times = {line_history.stamp_of(p) for p in line_history.files(root, since=since, until=clock)}
        if records is None:
            records = line_history.usage_records(root)
        for record in records or []:
            block = record.get('line_history') if isinstance(record, Mapping) else None
            if isinstance(block, Mapping) and block.get('outcome') == 'RECORDED':
                times.add(_utc(block.get('fetched_at_utc')))
        self.boards = sorted(t for t in times if t is not None and (clock is None or t < clock)
                             and (since is None or t >= since))

    def last_board(self, after: datetime, before: datetime) -> Optional[datetime]:
        """The last board recorded at or after `after` and strictly before `before`."""
        found = None
        for when in self.boards:
            if when >= before:
                break
            if when >= after:
                found = when
        return found

    def _in_force(self, key, when: datetime, kickoff: datetime) -> Optional[Mapping]:
        found = None
        for row in self.rows.get(key, []):
            if _utc(row['fetched_at_utc']) > when:
                break
            found = row
        if found is None or _utc(found.get('kickoff_utc')) != kickoff:
            return None
        return found

    def share(self, fixture: str, kind: str, side, line, when: datetime, kickoff: datetime,
              equivalent: bool = False) -> Optional[float]:
        """The pick's margin-free share from the rows in force at `when` (power method, line_history.fair_shares)."""
        from line_history import AH, ONE_X_TWO, OU, fair_shares
        if kind == 'OVER_1_5':
            row = self._in_force((fixture, OU, 1.5), when, kickoff)
            return fair_shares(row).get('over') if row else None
        if kind == 'DC12' or equivalent:
            row = self._in_force((fixture, ONE_X_TWO, None), when, kickoff)
            fair = fair_shares(row) if row else {}
            if kind == 'DC12':
                return None if fair.get('home') is None or fair.get('away') is None else fair['home'] + fair['away']
            return _from_one_x_two(fair, side, line)
        home_line = line if side == 'home' else -line
        row = self._in_force((fixture, AH, round(home_line + 0.0, 4)), when, kickoff)
        return fair_shares(row).get(side) if row else None

    def last(self, fixture: str, kind: str, side, line, captured: datetime, kickoff: datetime):
        """(board time, probability, source) at the last board after capture and before kickoff: the exact line, then
        for an AH +-0.5 line the 1X2. (None, None, None) without a board; (time, None, None) when it lacks the line."""
        when = self.last_board(captured, kickoff)
        if when is None:
            return None, None, None
        tries = [(False, LINE_HISTORY)]
        if kind == 'AH' and _half(line):
            tries.append((True, LINE_HISTORY + SAME_SETTLEMENT))
        for equivalent, source in tries:
            p = self.share(fixture, kind, side, line, when, kickoff, equivalent)
            if p is not None and 0 < p < 1:
                return when, float(p), source
        return when, None, None


# --- the run's own quote -------------------------------------------------------------------------------------------

class RunQuotes:
    """The pick's run's frozen forecast row (the archived snapshot it was captured from), for the margin-free
    probability at the pick's run (master_heads_up.fair_share: the line's pair, the 1X2 for +-0.5)."""

    def __init__(self, archive):
        self.archive = {meta.get('git_commit_sha'): predictions for meta, predictions, _ in (archive or [])}
        self.index: Dict[str, Dict[str, Mapping]] = {}

    def forecast(self, commit, fixture: str) -> Optional[Mapping]:
        from performance_tracking import fixture_key
        if commit not in self.index:
            self.index[commit] = {fixture_key(r): r for r in self.archive.get(commit) or []}
        return self.index[commit].get(fixture)

    def share(self, row: Mapping) -> Optional[float]:
        from master_heads_up import fair_share
        forecast = self.forecast(row.get('snapshot_commit'), row['_fixture'])
        p = fair_share(forecast, row.get('market'), row.get('handicap_side'), row.get('handicap_line'))
        return float(p) if p is not None and 0 < p < 1 else None


# --- locked holdouts -----------------------------------------------------------------------------------------------

def holdout_rules(path: Path = HARNESS_CONFIG) -> List[dict]:
    """The locked holdouts as (name, league names, first and last-exclusive UTC instants), from the harness config."""
    import league_registry
    cfg = json.loads(Path(path).read_text(encoding='utf-8'))
    names = {k: league_registry.get(k).name for k in league_registry.keys()}

    def day(value) -> datetime:
        return datetime.fromisoformat(str(value)[:10]).replace(tzinfo=timezone.utc)
    eight = {names[k] for k in cfg['forward_holdout']['leagues']}
    second = cfg['forward_holdout_2']
    second_start = _utc(second.get('start_utc')) or day(second['start'])
    european = cfg['european']
    return [
        {'name': 'domestic holdout', 'leagues': {names[k] for k in cfg['holdout_leagues']},
         'start': day(cfg['holdout_start']), 'end': day(cfg['holdout_end_exclusive'])},
        {'name': 'European holdout', 'leagues': {names[k] for k in european['holdout_competitions']},
         'start': day(european['holdout_start']), 'end': day(european['holdout_end_exclusive'])},
        {'name': 'forward holdout', 'leagues': eight, 'start': day(cfg['forward_holdout']['start']),
         'end': second_start},
        {'name': 'forward holdout 2', 'leagues': {names[k] for k in second['leagues']}, 'start': second_start,
         'end': None},
        {'name': 'cagey refit forward holdout', 'leagues': eight, 'start': CAGEY_REFIT_HOLDOUT_START, 'end': None},
    ]


def locked_holdouts(league, kickoff: Optional[datetime], rules: Sequence[Mapping]) -> List[str]:
    if kickoff is None:
        return []
    return [r['name'] for r in rules if league in r['leagues'] and kickoff >= r['start']
            and (r['end'] is None or kickoff < r['end'])]


# --- per pick ------------------------------------------------------------------------------------------------------

def pick_rows(lists: Mapping[str, pd.DataFrame], observations: Sequence[dict], history: LineHistory,
              runs: RunQuotes, rules: Sequence[Mapping]) -> List[dict]:
    """One row per graded pick of each list, with its close (or why it has none)."""
    from performance_tracking import fixture_key
    grouped: Dict[Tuple[str, Optional[datetime]], List[dict]] = {}
    for obs in observations or []:
        grouped.setdefault((fixture_key(obs['fixture']), _utc(obs['fixture']['kickoff_utc'])), []).append(obs)
    out = []
    for name, frame in lists.items():
        records = frame.to_dict('records') if frame is not None and len(frame) else []
        for row in records:
            if row.get('result_status') not in GRADED_STATUSES:
                continue
            kickoff, captured = _utc(row.get('kickoff_utc')), _utc(row.get('snapshot_captured_utc'))
            row = {**row, '_fixture': fixture_key(row)}
            found = target(row)
            price = _number(row.get('offered_decimal_odds'))
            item = {'list': name, 'league': row.get('league'), 'home_team': row.get('home_team'),
                    'away_team': row.get('away_team'), 'kickoff_utc': kickoff.isoformat() if kickoff else None,
                    'week': week_of(kickoff), 'fixture_key': row['_fixture'], 'market': row.get('market'),
                    'side': found[1] if found else None, 'line': found[2] if found else None, 'price_taken': price,
                    'captured_at_utc': captured.isoformat() if captured else None,
                    'result_status': row.get('result_status'), 'unit_profit': _number(row.get('unit_profit')),
                    'close_source': None, 'close_at_utc': None, 'close_minutes_before_kickoff': None,
                    'close_probability': None, 'clv': None, 'entry_probability': None,
                    'probability_change_points': None, 'line_history_last_probability': None,
                    'line_history_last_at_utc': None, 'line_history_move': None, 'no_close_reason': None,
                    'locked_holdouts': locked_holdouts(row.get('league'), kickoff, rules)}
            if found is None or kickoff is None or captured is None or price is None or price <= 1:
                item['no_close_reason'] = ('market has no Pinnacle closing line' if found is None else
                                           'no price taken or capture time')
                out.append(item)
                continue
            kind, side, line = found
            entry = runs.share(row) if kind == 'AH' else None
            item['entry_probability'] = entry
            board, last, last_source = history.last(row['_fixture'], kind, side, line, captured, kickoff)
            if last is not None:
                item['line_history_last_probability'] = last
                item['line_history_last_at_utc'] = board.isoformat()
                if entry is not None:
                    item['line_history_move'] = (AGAINST if last < entry - 1e-9 else FOR if last > entry + 1e-9
                                                 else UNCHANGED)
            close = collector_close(row, grouped.get((row['_fixture'], kickoff), []), kind, side, line)
            if close is None and last is not None and \
                    (kickoff - board).total_seconds() / 60 <= LINE_HISTORY_MAX_MINUTES:
                close = (board, last, last_source)
            if close is None:
                item['no_close_reason'] = no_close_reason(board, last, kickoff)
                out.append(item)
                continue
            when, p, source = close
            item.update(close_source=source, close_at_utc=when.isoformat(),
                        close_minutes_before_kickoff=round((kickoff - when).total_seconds() / 60, 1),
                        close_probability=p, clv=price * p - 1,
                        probability_change_points=None if entry is None else 100 * (p - entry))
            out.append(item)
    return out


def no_close_reason(board: Optional[datetime], last: Optional[float], kickoff: datetime) -> str:
    """Why a pick has no close: never priced from a model, another line or another bookmaker."""
    if board is None:
        return 'no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick)'
    if last is None:
        return 'no Pinnacle close for the line (closing collector: none; line history: line not quoted)'
    minutes = (kickoff - board).total_seconds() / 60
    return (f'no Pinnacle close for the line (closing collector: none; line history: last snapshot {minutes:.0f} '
            f'minutes before kickoff, over {LINE_HISTORY_MAX_MINUTES})')


# --- aggregates ----------------------------------------------------------------------------------------------------

def week_interval(values: Sequence[Optional[float]], weeks: Sequence[Optional[str]], draws: int = BOOTSTRAP_DRAWS,
                  seed: int = SEED) -> Tuple[Optional[float], Optional[float]]:
    """95% interval of a mean over picks, resampling whole kickoff weeks (each week's picks together); None with fewer
    than MIN_INTERVAL_WEEKS weeks."""
    data = pd.DataFrame({'value': pd.to_numeric(pd.Series(list(values), dtype=object), errors='coerce'),
                         'week': list(weeks)}).dropna()
    if data.empty:
        return None, None
    per_week = data.groupby('week', sort=True)['value'].agg(['sum', 'count'])
    if len(per_week) < MIN_INTERVAL_WEEKS:
        return None, None
    sums, counts = per_week['sum'].to_numpy(), per_week['count'].to_numpy()
    rng = np.random.default_rng(seed)
    index = rng.integers(0, len(per_week), size=(int(draws), len(per_week)))
    means = sums[index].sum(axis=1) / counts[index].sum(axis=1)
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def mean_block(values: Sequence[Optional[float]], weeks: Sequence[Optional[str]]) -> dict:
    pairs = [(v, w) for v, w in zip(values, weeks) if v is not None and w is not None]
    if not pairs:
        return {'n': 0, 'weeks': 0, 'mean': None, 'low': None, 'high': None}
    low, high = week_interval([v for v, _ in pairs], [w for _, w in pairs])
    return {'n': len(pairs), 'weeks': len({w for _, w in pairs}), 'mean': float(np.mean([v for v, _ in pairs])),
            'low': low, 'high': high}


def figures(items: Sequence[Mapping]) -> dict:
    """One group's figures (a list, or a list and league)."""
    weeks = [i['week'] for i in items]
    closed = [i for i in items if i['clv'] is not None]
    moves = [i for i in items if i['line_history_move'] is not None]
    sources: Dict[str, int] = {}
    for i in closed:
        sources[i['close_source']] = sources.get(i['close_source'], 0) + 1
    return {'graded_picks': len(items), 'fixtures': len({i['fixture_key'] for i in items}),
            'weeks': len({w for w in weeks if w}), 'with_close': len(closed),
            'close_share': len(closed) / len(items) if items else None, 'close_sources': dict(sorted(sources.items())),
            'clv': mean_block([i['clv'] for i in items], weeks),
            'probability_change_points': mean_block([i['probability_change_points'] for i in items], weeks),
            'line_history_measurable': len(moves),
            'moved_against': sum(i['line_history_move'] == AGAINST for i in moves),
            'moved_against_share': mean_block([float(i['line_history_move'] == AGAINST) if i['line_history_move']
                                               else None for i in items], weeks),
            'in_locked_holdout': sum(bool(i['locked_holdouts']) for i in items)}


def coverage(items: Sequence[Mapping], lists: Iterable[str], clock: datetime, days: int = COVERAGE_DAYS) -> dict:
    """CLV coverage (pipeline_health.json): the share of graded picks with a real Pinnacle close, per list and over the
    lists together (a pick on two lists counts on each), for every graded pick and for those kicking off in the `days`
    days to `clock`. Reporting only: no alarm, nothing estimated."""
    def block(rows):
        per = {}
        for name in lists:
            own = [i for i in rows if i['list'] == name]
            closed = sum(i['clv'] is not None for i in own)
            per[name] = {'graded': len(own), 'with_close': closed, 'share': closed / len(own) if own else None}
        total, closed = sum(p['graded'] for p in per.values()), sum(p['with_close'] for p in per.values())
        return {'graded': total, 'with_close': closed, 'share': closed / total if total else None, 'lists': per}
    recent = [i for i in items if (k := _utc(i['kickoff_utc'])) is not None and clock - timedelta(days=days) < k <= clock]
    every, last = block(items), block(recent)
    def text(b, scope):
        return (f"{b['with_close']} of {b['graded']} graded picks {scope} have a real Pinnacle close "
                f"({b['share']:.0%})." if b['graded'] else f'No graded pick {scope}.')
    return {'version': VERSION, 'reviewed_at_utc': clock.isoformat(), 'window_days': days, 'all': every,
            'last_days': last,
            'message': text(every, 'on the four lists') + ' ' + text(last, f'kicking off in the {days} days to '
                                                                           f'{clock.date().isoformat()}')}


def league_order(items: Sequence[Mapping]) -> List[str]:
    """Leagues in the registry's order, those with graded picks plus the Championship always."""
    import league_registry
    names = [league_registry.get(k).name for k in league_registry.keys()]
    seen = {i['league'] for i in items}
    return [n for n in names if n in seen or n == CHAMPIONSHIP] + sorted(str(n) for n in seen - set(names))


def summarize(items: Sequence[Mapping], lists: Sequence[str], clock: datetime) -> dict:
    leagues = league_order(items)
    holdouts: Dict[str, Dict[str, int]] = {}
    reasons: Dict[str, Dict[str, int]] = {}
    for i in items:
        for name in i['locked_holdouts']:
            holdouts.setdefault(i['list'], {}).setdefault(name, 0)
            holdouts[i['list']][name] += 1
        if i['no_close_reason']:
            reasons.setdefault(i['list'], {}).setdefault(i['no_close_reason'], 0)
            reasons[i['list']][i['no_close_reason']] += 1
    return {
        'version': VERSION, 'reviewed_at_utc': clock.isoformat(),
        'definition': ('CLV = price taken x Pinnacle margin-free close probability - 1 (power method). Probability '
                       'change = margin-free close probability minus the margin-free probability of the pick\'s run '
                       'quote for the same line, in points. Moved against = the line history\'s last snapshot before '
                       'kickoff shows a lower margin-free probability than the run quote.'),
        'close_sources': [COLLECTOR, f'{LINE_HISTORY} (last snapshot at most {LINE_HISTORY_MAX_MINUTES} minutes '
                                     'before kickoff)'],
        'line_history_max_minutes': LINE_HISTORY_MAX_MINUTES,
        'interval': f'95%, whole kickoff weeks resampled; none under {MIN_INTERVAL_WEEKS} weeks',
        'bootstrap': {'draws': BOOTSTRAP_DRAWS, 'seed': SEED},
        'lists': {name: figures([i for i in items if i['list'] == name]) for name in lists},
        'leagues': {name: {league: figures([i for i in items if i['list'] == name and i['league'] == league])
                           for league in leagues} for name in lists},
        'coverage': coverage(items, lists, clock),
        'no_close_reasons': reasons,
        'locked_holdouts': {'picks': holdouts,
                            'note': 'Picks inside a locked holdout are counted in these aggregates only (not in '
                                    'picks.csv); no model or rule decision reads this scoreboard.'},
        'automatic_production_change': False,
    }


# --- report --------------------------------------------------------------------------------------------------------

def _pct(value, digits: int = 1) -> str:
    return '—' if value is None else f'{100 * value:+.{digits}f}%'


def _share(value) -> str:
    return '—' if value is None else f'{100 * value:.0f}%'


def _interval(block: Mapping, scale: float = 100.0, unit: str = '%') -> str:
    if block.get('low') is None:
        return '—'
    return f"{scale * block['low']:+.1f}{unit} to {scale * block['high']:+.1f}{unit}"


def _points(block: Mapping) -> str:
    return '—' if block.get('mean') is None else f"{block['mean']:+.2f}"


def _row(label: str, f: Mapping) -> str:
    sources = ', '.join(f'{k} {v}' for k, v in f['close_sources'].items()) or '—'
    shares = f['moved_against_share']
    spread = '—' if shares.get('low') is None else f"{_share(shares['low'])} to {_share(shares['high'])}"
    against = (f"{f['moved_against']} of {f['line_history_measurable']} ({_share(shares['mean'])}; {spread})"
               if f['line_history_measurable'] else '—')
    return (f"| {label} | {f['graded_picks']} | {f['fixtures']} | {f['weeks']} | {f['with_close']} "
            f"({_share(f['close_share'])}) | {sources} | {_pct(f['clv']['mean'])} | {_interval(f['clv'])} | "
            f"{_points(f['probability_change_points'])} ({f['probability_change_points']['n']}) | "
            f"{_interval(f['probability_change_points'], scale=1, unit='')} | {against} |")


HEAD = ('| {first} | Graded picks | Fixtures | Weeks | With a close | Close sources | Mean CLV | 95% interval | '
        'Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |')


def report_lines(summary: Optional[Mapping]) -> List[str]:
    """The weekly price-edge report's section (and the scoreboard's own report.md)."""
    if not summary:
        return []
    lines = ['## Closing-line value scoreboard (report only)', '']
    if summary.get('unavailable'):
        return lines + [f"Unavailable: {summary['unavailable']}.", '']
    lines += [f"Every graded pick of each list against Pinnacle's close on the same line: the closing collector "
              f"first, else the line history's last snapshot before kickoff when it is at most "
              f"{summary['line_history_max_minutes']} minutes before kickoff. A pick without a close says so; none is "
              'priced from a model. ' + summary['definition'] + ' Intervals: ' + summary['interval'] + '. '
              + summary['coverage']['message'], '',
              '### By list', '', HEAD.format(first='List'), '|---' + '|---:' * 10 + '|']
    lines += [_row(name, f) for name, f in summary['lists'].items()]
    lines += ['', '### By league', '', HEAD.format(first='List | League'), '|---|---' + '|---:' * 10 + '|']
    for name, leagues in summary['leagues'].items():
        lines += [_row(f'{name} | {league}', f) for league, f in leagues.items()]
    lines.append('')
    reasons = summary.get('no_close_reasons') or {}
    if reasons:
        lines += ['Picks without a close, by reason:', '']
        lines += [f'- {name}: ' + '; '.join(f'{reason} ({n})' for reason, n in sorted(r.items()))
                  for name, r in reasons.items()]
        lines.append('')
    held = (summary.get('locked_holdouts') or {}).get('picks') or {}
    lines += ['Locked holdouts: ' + ('; '.join(f'{name}: ' + ', '.join(f'{h} {n}' for h, n in sorted(p.items()))
                                               for name, p in held.items()) or 'no graded pick')
              + '. ' + summary['locked_holdouts']['note'], '']
    return lines


# --- outputs -------------------------------------------------------------------------------------------------------

def write(dest: Path, summary: Mapping, items: Sequence[Mapping]) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    (dest / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True,
                                                  allow_nan=False) + '\n', encoding='utf-8', newline='\n')
    (dest / 'report.md').write_text('\n'.join(['# Closing-line value scoreboard', '',
                                               f"Reviewed {summary['reviewed_at_utc']} ({VERSION}).", '',
                                               *report_lines(summary)[2:]]), encoding='utf-8', newline='\n')
    with (dest / 'picks.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(PICK_COLUMNS), extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        for item in items:
            if not item['locked_holdouts']:  # locked holdouts: aggregates only
                writer.writerow({k: ('' if item.get(k) is None else item[k]) for k in PICK_COLUMNS})


def build(root: Path, archive, observations: Sequence[dict], lists: Mapping[str, pd.DataFrame], clock: datetime, *,
          records: Optional[Sequence[Mapping]] = None, output: Optional[Path] = None,
          harness_config: Path = HARNESS_CONFIG) -> dict:
    """The scoreboard over the review's graded lists (`lists`: name -> graded frame, as price_edge_tracking.grade
    writes them), written to `output` (default root/performance/clv_scoreboard). `records`: the usage log (default the
    one beside the line history)."""
    root = Path(root)
    captured = [_utc(t) for frame in lists.values() if frame is not None and len(frame)
                and 'snapshot_captured_utc' in frame for t in frame['snapshot_captured_utc']]
    captured = [t for t in captured if t is not None]
    # The row in force for a pick's line may predate its capture (unchanged rows are not re-recorded), but never by more
    # than the recorder's rebuild_days: a line last recorded earlier is recorded again when next seen.
    import line_history
    since = min(captured) - timedelta(days=float(line_history.load_config()['rebuild_days'])) if captured else None
    history = LineHistory(root / 'line_history', records, clock, since)
    items = pick_rows(lists, observations, history, RunQuotes(archive), holdout_rules(harness_config))
    summary = summarize(items, list(lists), clock)
    write(Path(output) if output is not None else root / OUTPUT_DIR, summary, items)
    return summary
