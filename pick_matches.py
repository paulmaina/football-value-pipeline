"""Which played match a listed pick is settled on, and whether the pick counts (Paul, 24 Dec 2026; docs/plan.md Decisions,
"Moved matches: Pinnacle's 12-hour rule"). Grading only: no pick, rating or list reads it.

Pinnacle refunds a bet when its match has not started 12 hours after its scheduled time, and never uses an awarded result
(General Rules 3 and 9, https://www.pinnacle.com/en/future/betting-rules). So for the master, cagey, value and Lucky lists:

  moved      the match kicked off more than REFUND_AFTER later than the kickoff the pick was priced for: refunded, whether
             or not it was picked again. The pick leaves every count, the lost-pick alarms and the reviews (left_out); as
             a leg of a Lucky treble it counts as refunded (lucky_multibet)
  abandoned  the match was abandoned and not completed within 12 hours of its kickoff, or has an awarded score only
             (Soccer Rule 2; abandoned_matches.py finds them): refunded in the same way. Ended by the referee after at
             least 85 minutes, it is graded on the score at that moment
  late       the pick was made after its match had really kicked off: never graded
  otherwise  the pick is graded on the match, and a match counts once: the newest run's pick that is neither, under
             whichever kickoff or club spelling it was listed (latest)

A match brought forward keeps the pick: the rules say nothing about it. The forecast report scores forecasts, not bets,
and keeps its own checks (performance_tracking.lead_checked, mark_duplicate_results).

The bets Paul placed (bet_ledger.py, treble_ledger.py) use these rules only at Pinnacle and are never late here: the
bookmaker took them. Another bookmaker's bet is graded on the played match, as before.

Standard library only at the top (lucky_multibet reads MOVED_COLUMN on a computer without the pipeline's packages).
"""
from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

REFUND_AFTER = timedelta(hours=12)
SETTLED_AFTER = timedelta(hours=2)  # no result is read sooner after the listed kickoff
MOVED = 'REFUNDED_MATCH_MOVED'      # the states, beside performance_tracking's
ABANDONED = 'REFUNDED_MATCH_ABANDONED'
REFUNDS = (MOVED, ABANDONED)
PENDING = 'PENDING_KICKOFF_OR_FINAL_SCORE'
MOVED_COLUMN = 'refunded_match_played_utc'  # on a graded row, only when its match moved: when it was played
ABANDONED_COLUMN = 'refunded_match_abandoned'  # the same for an abandoned match: which case (abandoned_matches)
REFUND_COLUMNS = (MOVED_COLUMN, ABANDONED_COLUMN)
KEY = 'moved_or_late_picks'
BOOKMAKER = 'Pinnacle'
WHY_ABANDONED = {'abandoned': 'refunded: abandoned, not completed within 12 hours',
                 'awarded': 'refunded: the score was awarded, not played',
                 'finished_later': 'refunded: abandoned and finished on another day'}  # abandoned_matches' cases


def at_pinnacle(bet: Mapping) -> bool:
    return str(bet.get('bookmaker') or '').strip().lower() == BOOKMAKER.lower()


def market_group(row: Mapping) -> str:
    """The value list's market group when its run picked one bet per group (performance_tracking.pick_key), else ''."""
    from performance_tracking import pick_key
    return pick_key({'fixture_key': 'x', 'value_market_group': row.get('value_market_group')})[1:]


class PickMatches:
    """The verified results a report grades against, looked up once per listed match. `stopped`: the abandoned matches the
    review saved (abandoned_matches.load)."""

    def __init__(self, records: Iterable[dict], clock: datetime, stopped: Sequence[Mapping] = ()):
        self.records, self.clock, self.stopped = list(records), clock, list(stopped)
        self._found: Dict[tuple, tuple] = {}
        self.left_out: Dict[str, List[dict]] = {}   # list -> its moved and late picks (latest)

    # --- one listed match ----------------------------------------------------------------------------------------

    def find(self, row: Mapping) -> Tuple[Optional[dict], str, Optional[datetime]]:
        """(verified match, state, its kickoff) from the teams and the time alone."""
        from performance_tracking import utc
        kickoff = utc(row.get('kickoff_utc'))
        key = (row.get('league'), row.get('home_team'), row.get('away_team'), kickoff)
        if key not in self._found:
            self._found[key] = self._look_up(row, kickoff)
        return self._found[key]

    def _look_up(self, row: Mapping, kickoff: Optional[datetime]) -> Tuple[Optional[dict], str, Optional[datetime]]:
        from performance_tracking import fixture_match, utc
        entry = self.abandoned(row)
        if entry is not None:
            import abandoned_matches
            record = abandoned_matches.record(entry)
            return (None, ABANDONED, None) if record is None else (record, 'VERIFIED_FINISHED', utc(record['kickoff_utc']))
        match, state = fixture_match(row, self.records)
        if match is not None:
            played = utc(match.get('kickoff_utc'))   # None: a Turkish result has its date only, the listed one
            return match, MOVED if played is not None and played > kickoff + REFUND_AFTER else state, played
        if kickoff is not None:
            for played, record in self._later(row, kickoff):
                if fixture_match({**row, 'kickoff_utc': played.isoformat()}, [record])[0] is not None:
                    return record, MOVED, played
        return match, state, None

    def abandoned(self, row: Mapping) -> Optional[Mapping]:
        """The saved entry of a listed match that was abandoned or awarded; None for any other."""
        if not self.stopped:
            return None
        import abandoned_matches
        return abandoned_matches.of(row, self.stopped)

    def _later(self, row: Mapping, kickoff: datetime) -> List[Tuple[datetime, dict]]:
        """The league's results of the same season that kicked off more than REFUND_AFTER later, earliest first. Read only
        for a match with no result of its own, so two clubs who meet twice are never confused."""
        from performance_tracking import LEAGUE_CODES, utc
        code = LEAGUE_CODES.get(row.get('league'))
        ends = datetime(kickoff.year + (kickoff.month >= 7), 7, 1, tzinfo=timezone.utc)
        out = []
        for record in self.records:
            if code is None or record.get('league_code') != code:
                continue
            played = utc(record.get('kickoff_utc'))
            if played is None and record.get('match_date'):   # a date only: midday on it
                played = datetime.combine(datetime.fromisoformat(record['match_date']), time(12), timezone.utc)
            if played is not None and kickoff + REFUND_AFTER < played < ends:
                out.append((played, record))
        return sorted(out, key=lambda item: item[0])

    # --- one pick --------------------------------------------------------------------------------------------------

    def settle(self, row: Mapping, placed: bool = False) -> Tuple[Optional[dict], str]:
        """(the match to grade the pick on, state): None with a refund (REFUNDS), PENDING, or performance_tracking's reason.
        `placed`: a bet Paul placed (above)."""
        from performance_tracking import fixture_match, lead_checked, utc
        kickoff = utc(row.get('kickoff_utc'))
        if kickoff is not None and kickoff > self.clock - SETTLED_AFTER:
            return None, PENDING
        if placed and not at_pinnacle(row):
            return fixture_match(row, self.records)
        match, state, _ = self.find(row)
        if state in REFUNDS:
            return None, state
        return (match, state) if placed else lead_checked(row, match, state)

    def problem(self, row: Mapping) -> Optional[str]:
        """MOVED or ABANDONED, or performance_tracking.LATE_FORECAST for a late pick; None for a pick that counts."""
        from performance_tracking import LATE_FORECAST, lead_checked
        match, state, _ = self.find(row)
        state = state if state in REFUNDS else lead_checked(row, match, state)[1]
        return state if state in (*REFUNDS, LATE_FORECAST) else None

    # --- a list's picks --------------------------------------------------------------------------------------------

    def counted(self, rows: Iterable[dict], name: Optional[str] = None) -> List[dict]:
        """The picks that are neither refunded nor late; the others are kept under `name` for the report."""
        kept, out = [], []
        for row in rows:
            reason = self.problem(row)
            if reason is None:
                kept.append(row)
            else:
                out.append({**row, 'left_out': reason})
        if name is not None:
            self.left_out[name] = out
        return kept

    def namer(self, rows: Sequence[dict]) -> Callable[[Mapping], Any]:
        """row -> what names its match: the verified match's id when any row of its listing has one (two listings of one
        match then share it), else the listing itself (performance_tracking.fixture_key)."""
        from performance_tracking import fixture_key
        known = {}
        for row in rows:
            match, _, _ = self.find(row)
            if match is not None and match.get('match_id') is not None:
                known.setdefault(fixture_key(row), (match.get('league_code'), str(match['match_id'])))
        return lambda row: known.get(fixture_key(row)) or fixture_key(row)


def of_lists(rows: Sequence[dict], matches: Optional[PickMatches], name: Optional[str] = None
             ) -> Tuple[List[dict], Callable[[Mapping], Any]]:
    """(the rows that count, what names each one's match); without `matches` (an offline study) every row under its
    listing."""
    from performance_tracking import fixture_key
    if matches is None:
        return list(rows), fixture_key
    rows = matches.counted(rows, name)
    return rows, matches.namer(rows)


def latest(rows: Sequence[dict], matches: Optional[PickMatches] = None, name: Optional[str] = None,
           group: Callable[[Mapping], Any] = lambda row: None) -> List[dict]:
    """The newest run's pick per match (and `group`); within one run the first capture. `rows` come oldest capture first,
    so uploading an old run again never moves the pick."""
    from performance_tracking import utc
    rows, match = of_lists(rows, matches, name)
    chosen: Dict[tuple, dict] = {}
    for row in rows:
        key = (match(row), group(row))
        if key not in chosen or utc(row['snapshot_generated_utc']) > utc(chosen[key]['snapshot_generated_utc']):
            chosen[key] = row
    return list(chosen.values())


# --- the weekly price-edge report's section --------------------------------------------------------------------------

def review(matches: PickMatches) -> dict:
    """The refunded and late picks of every list, one row per listed match: no score and no result."""
    found: Dict[tuple, dict] = {}
    for name, rows in matches.left_out.items():
        for row in rows:
            played = matches.find(row)[2]
            key = (row['left_out'], str(row.get('league')), str(row.get('home_team')), str(row.get('away_team')),
                   str(row.get('kickoff_utc')))
            entry = found.setdefault(key, {**dict(zip(('why', 'league', 'home_team', 'away_team', 'kickoff_utc'), key)),
                                           'played_utc': played.isoformat() if played else None, 'lists': [],
                                           **({'abandoned': matches.abandoned(row)['why']} if key[0] == ABANDONED else {})})
            if name not in entry['lists']:
                entry['lists'].append(name)
    return {'matches': sorted(found.values(), key=lambda m: (m['kickoff_utc'], m['home_team'], m['why']))}


def lines(summary: Mapping) -> List[str]:
    """Nothing while no pick was refunded or late."""
    rows = (summary.get(KEY) or {}).get('matches')
    if not rows:
        return []
    short = lambda stamp: 'not known' if not stamp else str(stamp)[:16].replace('T', ' ')
    out = ['## Refunded and late picks (not counted)', '',
           'Pinnacle refunds a bet when its match starts more than 12 hours after the listed time, so these picks are in no '
           'count, alarm or review. A pick made after its match had started is never graded.', '',
           *(['An abandoned match is refunded too, unless it was completed within 12 hours of its kickoff. If the referee ended '
              'one below after at least 85 minutes, its result stands: add it to abandoned_matches.json with the minute and the '
              'score, and the next report grades it.', ''] if any(m['why'] == ABANDONED for m in rows) else []),
           '| listed kickoff (UTC) | played (UTC) | league | match | lists | why |', '|---|---|---|---|---|---|']
    for m in rows:
        why = (WHY_ABANDONED[m['abandoned']] if m['why'] == ABANDONED else 'refunded: moved by more than 12 hours'
               if m['why'] == MOVED else 'never graded: picked after the real kickoff')
        out.append(f"| {short(m['kickoff_utc'])} | {short(m['played_utc'])} | {m['league']} | {m['home_team']} v "
                   f"{m['away_team']} | {', '.join(m['lists'])} | {why} |")
    return out + ['']
