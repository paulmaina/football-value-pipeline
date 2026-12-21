"""Lucky sets: one stable set of Lucky_Picks per betting round (Paul, 17 Dec 2026; docs/plan.md Decisions,
"Lucky_Picks: one set per betting round"; `lucky-picks-v7`). Display only, like lucky_picks.py, which draws them.

A set starts at the first forecast run, with a pick to draw, after every match of the previous set has finished
(kickoff + match_minutes, or its recorded full-time result if earlier). Its seed is sha256 of "lucky-picks-v1|<that
run's EAT date>|<that run's generation clock>|<that run's master version>", so an offer (match, market, line) keeps one
draw key for the whole set, and nothing but a real change can move a pick:

  open     runs before the lock (lock_minutes_before_kickoff ahead of the set's first kickoff, the last moment a run can
           still pick that match) draw again by lucky-picks-v6's rules with the set's seed. Each pick that changed
           since the set's previous run says why (changes()).
  locked   from then until the last match has finished every run shows the same picks, as they were drawn. A pick whose
           match moved by more than postponed_after_hours, or left the fixture list before its kickoff, is flagged and
           never replaced.
  empty    nothing qualified: no set starts, and the next run may start one. An open set that empties keeps its seed
           until its lock, so a run without odds in between never reshuffles it.

The whole state is one record in the run summary (lucky_picks.SUMMARY_KEY): the next run reads it from the run it
follows (prediction_runs.previous_run), the reports check draws the run again from it, and the weekly review grades
each set's last six before the lock from it (frozen()). Nothing else reads it.

A new Lucky rule never starts a set of its own (20 Dec 2026, a fix: each rule change from lucky-picks-v8 to v12 had
started a new set while the last one was still running, so one betting round held up to three sets and the weekly
review could not settle them). An open set is drawn again under the new rule with its own seed; a locked set keeps the
picks and the rule it was drawn under until its last match has finished. A run whose master drew under a rule without
sets carries the set record on (carry()), so the run after it continues the set. Grading counts each set once, as it
stood at its lock: a set that another set replaced before its lock (only ever the runs before this fix) is marked so
and never settled (frozen()).
"""
from __future__ import annotations

from datetime import timedelta, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple
import warnings

import pandas as pd

import lucky_picks as lp

EAT = timezone(timedelta(hours=3), 'EAT')  # Nairobi; no daylight saving
OPEN, LOCKED, EMPTY = 'open', 'locked', 'empty'
COLUMNS = ['lucky_set_start_utc', 'lucky_set_status', 'lucky_set_locks_utc', 'lucky_set_ends_utc',
           'lucky_changed_since_utc', 'lucky_change', 'lucky_flag']  # after lucky_picks.LINE_COLUMNS, since v7
POSTPONED, MOVED = 'postponed', 'moved'
CARRIED = 'carried'  # a record under a rule without sets: the set record it carries on (carry())
REPLACED = 'lucky_set_replaced'  # a graded row's set was replaced by another set before its lock (frozen())
# Why a pick changed (record['changes'][n]['reason']).
REASONS = ('price move', 'safer line', 'price outside the window', 'line no longer offered', 'Heads-up weight change',
           'new match in the window', 'match moved or postponed')
PRICE, SAFER, WINDOW, GONE, HEADS_UP, NEW_MATCH, MATCH_MOVED = REASONS
EARLIEST_RESULT = pd.Timedelta(minutes=90)  # no result recorded sooner after kickoff is this match's


def clock(value) -> pd.Timestamp:
    return pd.Timestamp(lp.canonical_clock(value))


def text(stamp: pd.Timestamp) -> str:
    return stamp.isoformat()


def settings(config: Mapping) -> dict:
    """The set settings (lucky_picks_config.json tiers.lucky_set), the same under lucky-picks-v7, v8 and v9."""
    return config['tiers']['lucky_set']


def set_version(config: Mapping) -> str:
    """The rule new sets are drawn under: the config's `live` when it is a set rule (lucky-picks-v7, v8 with the
    home preference, or v9 with the safety changes, both 19 Dec 2026), else lucky-picks-v7. A run records the rule its
    picks were drawn under; a set drawn under another set rule carries on (usable, advance)."""
    live = config.get('live')
    return live if lp.in_sets(live, config) else settings(config)['version']


def rule_config(config: Mapping) -> dict:
    return lp.tiered_config(config, set_version(config))


def eat_date(value) -> str:
    return clock(value).tz_convert(EAT).strftime('%Y-%m-%d')


def seed(start_utc, master_version: str) -> str:
    """The set's seed: sha256 of lucky-picks-v1, its first run's EAT date and generation clock, and master version."""
    parts = (lp.VERSION, eat_date(start_utc), lp.canonical_clock(start_utc), str(master_version))
    return hashlib.sha256('|'.join(parts).encode('utf-8')).hexdigest()


# --- one match, however a run spells its teams ---------------------------------------------------------------------

@lru_cache(maxsize=1)
def _europa():
    from europa_training import resolver
    return resolver()


@lru_cache(maxsize=4096)
def club(league: str, team: str) -> str:
    """A team's name without its source's spelling: fixture sources name the same club "Valencia" and "Valencia CF"."""
    if 'Europa League' in league:
        return _europa()(team)
    from performance_tracking import canonical_team_key
    return canonical_team_key(team)


def _clubs(row: Mapping) -> Tuple[str, str]:
    return tuple(club(str(row['league']), str(row[k])) for k in ('home_team', 'away_team'))


def same_team(a: Mapping, b: Mapping) -> bool:
    """Either side the same club (one league). At one kickoff that is one match: no club plays two at once."""
    return any(x == y for x, y in zip(_clubs(a), _clubs(b)))


class Matches:
    """The matches a set has seen, each under its first spelling, so a draw key never depends on a later one."""

    def __init__(self, seen: Iterable[Mapping] = ()):
        self.seen = [dict(m) for m in seen]

    def _find(self, row: Mapping) -> Optional[dict]:
        kickoff = lp.canonical_clock(row['kickoff_utc'])
        return next((m for m in self.seen if m['league'] == row['league'] and m['kickoff_utc'] == kickoff
                     and same_team(m, row)), None)

    def add(self, rows: Iterable[Mapping]) -> None:
        for row in rows:
            if self._find(row) is None:
                self.seen.append({'league': row['league'], 'kickoff_utc': lp.canonical_clock(row['kickoff_utc']),
                                  'home_team': row['home_team'], 'away_team': row['away_team']})

    def key(self, row: Mapping) -> str:
        """The offer: match, market and line."""
        return lp._identity({**row, **(self._find(row) or {})})

    def match(self, row: Mapping) -> str:
        return self.key({**row, 'market': None})


# --- when a set is locked and when it ends ------------------------------------------------------------------------

def _flag_key(row: Mapping) -> str:
    """A locked set's rows never change, so their own spelling names them in its flags."""
    return lp._identity(row)


def _name(row: Mapping) -> str:
    return f"{row.get('home_team')} v {row.get('away_team')}"


def _bet(row: Mapping) -> str:
    return str(row.get('market') or '').replace('Asian Handicap ', '')


def _played(row: Mapping, flags: Mapping) -> pd.Timestamp:
    """The pick's kickoff: a short move counts, a postponed match keeps the kickoff it was picked at."""
    flag = flags.get(_flag_key(row)) or {}
    return clock(flag['kickoff_utc'] if flag.get('kind') == MOVED else row['kickoff_utc'])


def locks_at(rows: Sequence[Mapping], config: Mapping) -> pd.Timestamp:
    return min(clock(r['kickoff_utc']) for r in rows) - pd.Timedelta(
        minutes=float(settings(config)['lock_minutes_before_kickoff']))


def ends_at(rows: Sequence[Mapping], config: Mapping, flags: Mapping = {}) -> pd.Timestamp:
    """When the last match has finished, by the clock alone."""
    return max(_played(r, flags) for r in rows) + pd.Timedelta(minutes=float(settings(config)['match_minutes']))


def _result_at(row: Mapping, now: pd.Timestamp, results: Iterable[Mapping], kickoff: pd.Timestamp):
    """When the pick's full-time result was recorded, if it was by `now`."""
    from performance_tracking import fixture_match
    if now < kickoff + EARLIEST_RESULT:
        return None
    known = []
    for r in results:
        stamp = r.get('first_verified_at_utc')
        if stamp and kickoff + EARLIEST_RESULT <= clock(stamp) <= now:
            known.append(r)
    match, state = fixture_match(dict(row), known)
    return clock(match['first_verified_at_utc']) if state == 'VERIFIED_FINISHED' else None


def finished_at(rows: Sequence[Mapping], now: pd.Timestamp, config: Mapping, flags: Mapping = {},
                results: Iterable[Mapping] = ()) -> Optional[pd.Timestamp]:
    """When the set's last match finished, or None while one is still to finish."""
    done, length, results = [], pd.Timedelta(minutes=float(settings(config)['match_minutes'])), list(results)
    for row in rows:
        kickoff = _played(row, flags)
        known = _result_at(row, now, results, kickoff)
        end = kickoff + length if known is None else min(known, kickoff + length)
        if end > now:
            return None
        done.append(end)
    return max(done)


def listing(row: Mapping, predictions: Optional[pd.DataFrame], limit: pd.Timedelta
            ) -> Tuple[bool, Optional[pd.Timestamp]]:
    """(whether this run forecast the pick's league, when it lists the pick's match). Within `limit` of the pick's
    kickoff either team names the match; further away both must (a club's next match is another match)."""
    if predictions is None or not len(predictions) or 'kickoff_utc' not in predictions:
        return False, None
    league = predictions.loc[predictions.league.eq(row['league']) & predictions.kickoff_utc.notna()]
    kickoff, found = clock(row['kickoff_utc']), []
    for other in league[['league', 'home_team', 'away_team', 'kickoff_utc']].to_dict('records'):
        at = clock(other['kickoff_utc'])
        if same_team(row, other) if abs(at - kickoff) <= limit else _clubs(row) == _clubs(other):
            found.append(at)
    return bool(len(league)), min(found, key=lambda at: abs(at - kickoff), default=None)


def flagged(rows: Sequence[Mapping], now: pd.Timestamp, predictions: Optional[pd.DataFrame], config: Mapping,
            before: Mapping = {}) -> Dict[str, dict]:
    """Picks of a locked set whose match moved or left the run's fixture list: pick -> {kind, text, kickoff_utc}.
    `before`: the flags of the set's previous run, kept where this run says nothing (its league was not forecast, or the
    match has kicked off)."""
    out = {k: dict(v) for k, v in before.items()}
    limit = pd.Timedelta(hours=float(settings(config)['postponed_after_hours']))
    for row in rows:
        forecast, at = listing(row, predictions, limit)
        kickoff = clock(row['kickoff_utc'])
        if not forecast or (at is None and kickoff <= now):
            continue
        if at is None:
            flag = {'kind': POSTPONED, 'kickoff_utc': None, 'text': 'NO LONGER IN THE FIXTURE LIST: check whether it is '
                                                                    'postponed. Not replaced'}
        elif at == kickoff:
            out.pop(_flag_key(row), None)
            continue
        elif abs(at - kickoff) > limit:
            flag = {'kind': POSTPONED, 'kickoff_utc': text(at),
                    'text': f'POSTPONED: now listed for {at:%d %b %H:%M} UTC. Not replaced'}
        else:
            flag = {'kind': MOVED, 'kickoff_utc': text(at), 'text': f'Kickoff moved to {at:%d %b %H:%M} UTC'}
        out[_flag_key(row)] = flag
    return out


# --- what changed since the set's previous run, and why ----------------------------------------------------------

def considered(master: Optional[pd.DataFrame], config: Mapping) -> List[dict]:
    """The offers this run could draw from, as far as changes() needs them."""
    inside, outside = lp.candidates(master, rule_config(config))
    return [{**{k: plain(r.get(k)) for k in ('kickoff_utc', 'league', 'home_team', 'away_team', 'market',
                                             'offered_decimal_odds', 'lucky_score', 'lucky_draw_group')},
             'heads_up_weight': lp.weight(r, config), 'from': where}
            for where, rows in ((lp.MASTER, inside), (lp.OUTSIDE, outside)) for r in rows]


def _quote(row: Mapping, decisions: pd.DataFrame) -> Optional[float]:
    """The offer's Pinnacle price in this run's decision rows; None when it is not offered."""
    found = decisions.loc[decisions.league.eq(row['league']) & decisions.market.eq(row['market'])]
    if 'bookmaker' in found:
        found = found.loc[found.bookmaker.eq('Pinnacle')]
    for other in found.to_dict('records'):
        price = lp._number(other.get('offered_decimal_odds'))
        if price is not None and clock(other['kickoff_utc']) == clock(row['kickoff_utc']) and same_team(row, other):
            return price
    return None


def _moved(row: Mapping, predictions: Optional[pd.DataFrame], config: Mapping) -> Optional[str]:
    """What happened to a dropped pick's match, when this run lists it at another time or not at all."""
    limit = pd.Timedelta(hours=float(config['tiers'][lp.SET]['postponed_after_hours']))
    forecast, at = listing(row, predictions, limit)
    if not forecast or at == clock(row['kickoff_utc']):
        return None
    return ('the match is no longer in the fixture list' if at is None else
            f'the match moved to {at:%d %b %H:%M} UTC')


def _percent(value) -> str:
    return 'none' if value is None else f'{100 * float(value):.1f}%'


def _why_out(old: Mapping, now_by_match: Mapping, now: Mapping, decisions, predictions, config: Mapping,
             book: Matches) -> Optional[Tuple[str, str]]:
    """Why a pick of the previous run can no longer be drawn itself; None when it still could be."""
    if book.key(old) in now:
        return None
    moved = _moved(old, predictions, config)
    if moved:
        return MATCH_MOVED, moved
    rule, other = config['tiers'], now_by_match.get(book.match(old))
    price = None if decisions is None else _quote(old, decisions)
    if price is None and decisions is not None:
        return GONE, 'the line is no longer offered at Pinnacle'
    if price is not None and not float(rule['min_odds_exclusive']) < price <= float(rule['max_odds_inclusive']):
        return WINDOW, (f"its price left {rule['min_odds_exclusive']:.2f} to {rule['max_odds_inclusive']:.2f} "
                        f'(now {price:.2f})')
    if other is not None:
        if other['lucky_score'] > (old.get('lucky_score') or 0):
            return SAFER, (f"safer line in the match: {_bet(other)} (no-loss {_percent(other['lucky_score'])}) over "
                           f"{_bet(old)} ({_percent(old.get('lucky_score'))})")
        return PRICE, f'prices moved: the lists now take {_bet(other)} in this match'
    return PRICE, 'prices moved: no list takes the bet any more'


def _why_in(new: Mapping, old: Optional[Mapping], before: Mapping, now: Mapping, since: pd.Timestamp,
            hours: float, book: Matches) -> Tuple[str, str]:
    """Why a pick is drawn now that was not, where the one it replaced (`old`) could still have been."""
    matches = {book.match(r) for r in before.values()}
    if book.match(new) not in matches:
        if clock(new['kickoff_utc']) > since + pd.Timedelta(hours=hours):
            return NEW_MATCH, 'a new match entered the window'
        return PRICE, 'prices moved: the match now has a qualifying bet'
    for row in (new, old):
        was, is_ = before.get(book.key(row)) if row else None, now.get(book.key(row)) if row else None
        if was and is_ and was['heads_up_weight'] != is_['heads_up_weight']:
            return HEADS_UP, (f"Heads-up weight of {_name(row)} changed from {was['heads_up_weight']:g} to "
                              f"{is_['heads_up_weight']:g}")
    if book.key(new) not in before:
        was = next(r for r in before.values() if book.match(r) == book.match(new))
        return PRICE, f'prices moved: the lists now take {_bet(new)} in this match, not {_bet(was)}'
    fields = ('lucky_score', 'lucky_draw_group', 'from')
    still = all(before.get(book.key(r), {}).get(f) == now.get(book.key(r), {}).get(f)
                for r in (new, old) if r for f in fields)
    entered = [r for r in now.values() if book.match(r) not in matches
               and clock(r['kickoff_utc']) > since + pd.Timedelta(hours=hours)]
    if still and entered:
        return NEW_MATCH, f'{_name(entered[0])} entered the window and moved the draw'
    return PRICE, 'prices moved and changed the ranking'


def changes(old: Sequence[Mapping], new: Sequence[Mapping], before: Sequence[Mapping], now: Sequence[Mapping],
            since, config: Mapping, decisions: Optional[pd.DataFrame] = None,
            predictions: Optional[pd.DataFrame] = None, hours: float = 24, book: Optional[Matches] = None
            ) -> List[dict]:
    """Each pick that changed between two runs of one set: {'out', 'in', 'reason', 'text'} ('out' or 'in' None when a
    place was filled or left empty). `old`/`new`: the picks; `before`/`now`: the offers each run could draw from."""
    since, config, book = clock(since), rule_config(config), book or Matches()
    for rows in (before, old, now, new):
        book.add(rows)
    before, now = ({book.key(r): r for r in rows} for rows in (before, now))
    by_match = {book.match(r): r for r in now.values()}
    old_keys, new_keys = {book.key(r) for r in old}, {book.key(r) for r in new}
    gone, added = [r for r in old if book.key(r) not in new_keys], [r for r in new if book.key(r) not in old_keys]
    pairs: List[Tuple[Optional[Mapping], Optional[Mapping]]] = []
    for row in list(gone):  # the same match first, then place by place in draw order
        same = next((a for a in added if a['league'] == row['league'] and _clubs(a) == _clubs(row)
                     or book.match(a) == book.match(row)), None)
        if same is not None:
            pairs.append((row, same))
            gone.remove(row)
            added.remove(same)
    pairs += [(gone[i] if i < len(gone) else None, added[i] if i < len(added) else None)
              for i in range(max(len(gone), len(added)))]
    out = []
    for was, is_ in pairs:
        found = _why_out(was, by_match, now, decisions, predictions, config, book) if was else None
        if found is None:
            found = (_why_in(is_, was, before, now, since, hours, book) if is_ else
                     (PRICE, 'prices moved and changed the ranking'))
        label = lambda r: None if r is None else f'{_name(r)}, {_bet(r)}'
        lead = (f'Replaces {label(was)}: ' if was and is_ else 'Fills an empty place: ' if is_ else
                f'{label(was)} dropped: ')
        out.append({'out': label(was), 'in': label(is_), 'in_key': book.key(is_) if is_ else None, 'reason': found[0],
                    'text': lead + found[1]})
    return out


# --- one run's record ------------------------------------------------------------------------------------------------

def plain(value: Any) -> Any:
    """A cell as JSON holds it: missing is None, numpy numbers are Python's."""
    if isinstance(value, (list, tuple, dict)):
        return value
    if value is None or pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return value.item() if hasattr(value, 'item') else value


def carry(previous: Optional[Mapping]) -> dict:
    """What a run under a rule without sets (its master not on Asian handicap lines only, so it drew under an earlier
    rule) keeps of the Lucky set before it, so the run after it continues that set: {CARRIED: the set record}, the one
    the previous run carried if it carried one; {} when there was none."""
    previous = (previous or {}).get(CARRIED) or previous
    return {CARRIED: dict(previous)} if previous and 'set' in previous else {}


def usable(previous: Optional[Mapping], now: pd.Timestamp, config: Mapping) -> Optional[dict]:
    """The previous run's record (or the one it carried on, carry()) when it belongs to a set that has picks, or emptied
    and is not yet due to lock, under any set rule: a new rule continues the set (advance)."""
    previous = (previous or {}).get(CARRIED) or previous
    if not lp.in_sets((previous or {}).get('version'), config) or not (previous.get('set') or {}).get('locks_utc'):
        return None
    if not previous.get('picks') and now >= clock(previous['set']['locks_utc']):
        return None
    return dict(previous)


def advance(master: Optional[pd.DataFrame], generated_at_utc, config: Optional[Mapping] = None,
            previous: Optional[Mapping] = None, decisions: Optional[pd.DataFrame] = None,
            predictions: Optional[pd.DataFrame] = None, results: Iterable[Mapping] = (), hours: float = 24) -> dict:
    """This run's record: the set's status and picks, from the previous run's record and this run's master. An open
    set is drawn under the live rule, whichever rule its earlier runs drew under; a locked one keeps its picks and
    records the rule they were drawn under."""
    config = config or lp.load_config()
    version, now = set_version(config), clock(generated_at_utc)
    was = usable(previous, now, config)
    if decisions is not None and not len(decisions):
        predictions = None  # a run without a single offer lists its fixtures from a shorter source
    record: dict = {'version': version, 'generated_at_utc': text(now)}
    current, flags = None, {}
    if was is not None:
        current, flags = dict(was['set']), was.get('flags') or {}
        locked = was['status'] == LOCKED or now >= clock(current['locks_utc'])
        if locked:
            flags = flagged(was['picks'], now, predictions, config, flags)
        ended = finished_at(was['picks'], now, config, flags, results) if was['picks'] else None
        record['previous'] = {'generated_at_utc': was['generated_at_utc'], 'status': was['status'],
                              'start_utc': current['start_utc'], 'locks_utc': current['locks_utc'],
                              'finished_utc': text(ended) if ended is not None else None}
        if ended is not None:
            record['previous']['flags'] = flags  # the grading reads them when no run fell inside the lock
            current, flags = None, {}
        elif locked:
            current['ends_utc'] = text(ends_at(was['picks'], config, flags))
            return {**record, 'version': was['version'], 'status': LOCKED, 'set': current,
                    'drawn_utc': was['drawn_utc'], 'flags': flags,
                    'changed_since_utc': None, 'changes': [], 'candidates': [],
                    'matches': was['matches'],
                    'picks': [_row(r, current, LOCKED, None, r.get('lucky_change'), flags) for r in was['picks']]}
    start = current or {'start_utc': text(now), 'seed_date_eat': eat_date(now),
                        'master_version': lp.master_version(master)}
    if current is None and start['master_version'] is not None:
        start['seed'] = seed(now, start['master_version'])
    seen, book = considered(master, config), Matches(was['matches'] if current is not None else ())
    book.add(seen)
    drawn = [] if start.get('seed') is None or master is None else lp.draw(
        master, generated_at_utc, config, version=start['master_version'], rule=version, run_seed=start['seed'],
        identity=book.key)
    rows = [] if not len(drawn) else [{k: plain(v) for k, v in r.items()} for r in drawn.to_dict('records')]
    since, changed = None, []
    if current is not None:
        since = was['generated_at_utc']
        try:
            changed = changes(was['picks'], rows, was.get('candidates') or [], seen, since, config, decisions,
                              predictions, hours, book)
        except Exception as exc:  # the reasons are for reading only: never lose the picks over them
            warnings.warn(f'Lucky_Picks change reasons unavailable ({type(exc).__name__}: {exc})')
    record.update(status=OPEN if rows else EMPTY, drawn_utc=text(now), flags={}, changed_since_utc=since,
                  changes=changed, candidates=seen, matches=book.seen)
    if rows:
        start.update(first_kickoff_utc=text(min(clock(r['kickoff_utc']) for r in rows)),
                     locks_utc=text(locks_at(rows, config)), ends_utc=text(ends_at(rows, config)))
    record['set'] = start if rows or current is not None else None
    record['picks'] = [_row(r, start, OPEN, since, reason, {})
                       for r, reason in zip(rows, why_in_set(rows, changed, was['picks'] if current is not None else (),
                                                             start, now, book))]
    return json.loads(json.dumps(record, default=str))


def why_in_set(rows: Sequence[Mapping], changed: Sequence[Mapping], before: Sequence[Mapping], set_: Mapping,
               now: pd.Timestamp, book: Matches) -> List[str]:
    """Each pick's line in the "Why in this set" column (Paul, 21 Dec 2026: it was blank on a set's first run and
    on every run where nothing moved, and a reason vanished at the next run): this run's change with its time; else
    the reason an earlier run of the set recorded for the pick, carried on; else since when it has been in."""
    book.add(before)
    earlier = {book.key(r): r.get('lucky_change') for r in before}
    now_text = f'{now:%d %b %H:%M} UTC'
    why = {c['in_key']: f"{c['text']} ({now_text})" for c in changed if c['in_key']}
    first = f"In since the set's first draw ({clock(set_['start_utc']):%d %b %H:%M} UTC)"
    return [why.get(book.key(r)) or earlier.get(book.key(r)) or first for r in rows]


def _row(row: Mapping, set_: Mapping, status: str, since: Optional[str], change: Optional[str],
         flags: Mapping) -> dict:
    values = (set_['start_utc'], status, set_['locks_utc'], set_['ends_utc'], since, change,
              (flags.get(_flag_key(row)) or {}).get('text'))
    return {**{k: v for k, v in row.items() if k not in COLUMNS}, **dict(zip(COLUMNS, values))}


def frame(record: Mapping, master: Optional[pd.DataFrame]) -> pd.DataFrame:
    """The record's picks as raw/lucky_picks.csv holds them."""
    rows = record.get('picks') or []
    if rows:
        return pd.DataFrame(rows, columns=list(rows[0]))
    rule = lp.tiered_config(lp.load_config(), record.get('version')) or {}
    extra = lp.SAFETY_COLUMNS if (rule.get('tiers') or {}).get(lp.SAFETY) else []  # lucky-picks-v9
    return pd.DataFrame(columns=[*(list(master.columns) if master is not None else []), *lp.DRAW_COLUMNS,
                                 *lp.TIER_COLUMNS, *lp.LINE_COLUMNS, *extra, *COLUMNS])


def summary(record: Mapping, master: Optional[pd.DataFrame], config: Mapping) -> dict:
    """raw/lucky_picks_summary.json: lucky_picks.summary for the picks shown, with the set they belong to."""
    set_ = record.get('set') or {}
    info = lp.summary(frame(record, master), master, record['generated_at_utc'], config, record['version'])
    if record['status'] == LOCKED:
        info.pop('tiers')  # counts this run's offers, which a locked set is not drawn from
    info.update(seed=set_.get('seed'), seed_source='sha256 of "lucky-picks-v1|<the set\'s first run\'s EAT date>|<its '
                'generation clock, canonical UTC>|<its master version>"')
    info['lucky_set'] = {**{k: v for k, v in record.items()
                            if k not in ('picks', 'candidates', 'matches', 'changes', 'version')},
                         'changes': [{k: v for k, v in c.items() if k != 'in_key'} for c in record['changes']]}
    return info


def check(record: Mapping, master: Optional[pd.DataFrame], config: Optional[Mapping] = None) -> List[str]:
    """What is wrong with a run's record, checked against its written master: the status its times call for, and an
    open set's picks drawn again with the set's seed."""
    config = config or lp.load_config()
    now, set_, before = clock(record['generated_at_utc']), record.get('set'), record.get('previous') or {}
    wrong, finished = [], before.get('finished_utc')
    running = bool(before) and finished is None
    if finished is not None and clock(finished) > now:
        wrong.append('the previous set had not finished')
    if running and (set_ or {}).get('start_utc') != before['start_utc']:
        wrong.append('a set was replaced before it finished')
    lock = running and (before['status'] == LOCKED or now >= clock(before['locks_utc']))
    if (record['status'] == LOCKED) != bool(lock):
        wrong.append('the set is locked, or open, at the wrong time')
    if record['status'] == LOCKED:
        return wrong
    if not running and set_ and clock(set_['start_utc']) != now:
        wrong.append('a new set does not start at its first run')
    version = (set_ or {}).get('master_version') or lp.master_version(master)
    if set_ and set_['seed'] != seed(set_['start_utc'], version):
        wrong.append('the seed is not the set\'s')
    again = [] if version is None else lp.draw(
        master, record['generated_at_utc'], config, version=version, rule=record['version'],
        run_seed=(set_ or {}).get('seed') or seed(now, version),
        identity=Matches(record['matches']).key).to_dict('records')
    picked = lambda rows: [(lp._identity(r), r['lucky_draw_group'], float(r['lucky_score']), r.get('lucky_bet'))
                           for r in rows]  # lucky_bet: lucky-picks-v9's trebles, None before
    if picked(again) != picked(record['picks']):
        wrong.append('the picks are not the set\'s draw on the run master')
    return wrong


# --- where a live run finds the previous set ---------------------------------------------------------------------

def live_context() -> dict:
    """{'previous', 'results'} for the forecast run being staged: the record of the run it follows and the verified
    results on disk. Empty outside a staged run (tests, replays, offline scripts)."""
    import prediction_runs
    found = prediction_runs.previous_run()
    if found is None:
        return {}
    folder, root = found
    from performance_tracking import load_json
    run = load_json(Path(folder) / 'conservative_bet_summary.json', {})
    results = load_json(Path(root) / 'performance' / 'verified_results.json', {})
    return {'previous': (run or {}).get(lp.SUMMARY_KEY),
            'results': list(results.values()) if isinstance(results, dict) else []}


# --- grading -----------------------------------------------------------------------------------------------------------

def relisted(listings: Iterable[Tuple[Any, Iterable[Mapping]]]) -> Dict[tuple, List[Tuple[pd.Timestamp, pd.Timestamp]]]:
    """(league, home, away) -> [(run's clock, kickoff)] over (generation clock, forecast rows) per archived run."""
    out: Dict[tuple, List[Tuple[pd.Timestamp, pd.Timestamp]]] = {}
    for made, rows in listings:
        for row in rows:
            if row.get('kickoff_utc'):
                out.setdefault((row['league'], *_clubs(row)), []).append((clock(made), clock(row['kickoff_utc'])))
    return out


def _postponed_later(row: Mapping, drawn: pd.Timestamp, seen: Mapping, limit: pd.Timedelta) -> bool:
    """Whether the latest run since the draw that lists the pick's match has it more than `limit` later."""
    later = [(made, at) for made, at in seen.get((row['league'], *_clubs(row)), ()) if made > drawn]
    return bool(later) and max(later)[1] - clock(row['kickoff_utc']) > limit


def frozen(runs: Iterable[Tuple[Mapping, Mapping]], listings: Iterable[Tuple[Any, Iterable[Mapping]]] = (),
           config: Optional[Mapping] = None) -> List[Tuple[Mapping, List[dict]]]:
    """Each set's last picks before its lock: [(that run's metadata, the rows)], from (metadata, record) per archived
    run. A pick dropped before the lock is in no set; a set still open gives the picks it has now. Flags come from the
    last run that saw the set locked or finished. `listings`: (generation clock, forecast rows) per archived run; a match
    they list again later is void too, however few runs followed the lock. Void only ever decides a pick that has no
    verified result (lucky_multibet), so two clubs meeting twice does no harm. Every row says how many picks its set
    had (lucky_set_picks) and whether another set replaced it before its lock (REPLACED: another set started between its
    first run and its lock, which one set per betting round rules out; the rows stay so the review can say so)."""
    seen = relisted(listings)
    limit = pd.Timedelta(hours=float(settings(config or lp.load_config())['postponed_after_hours']))
    last: Dict[str, Tuple[Mapping, Mapping]] = {}
    flags: Dict[str, Tuple[pd.Timestamp, Mapping]] = {}
    for meta, record in runs:
        start, now = (record.get('set') or {}).get('start_utc'), clock(record['generated_at_utc'])
        before = record.get('previous') or {}
        for of, found in ((start if record['status'] == LOCKED else None, record.get('flags')),
                          (before.get('start_utc') if 'flags' in before else None, before.get('flags'))):
            if of is not None and (of not in flags or now >= flags[of][0]):
                flags[of] = (now, found or {})
        if start is None or record['status'] == LOCKED:
            continue
        if start not in last or now > clock(last[start][1]['generated_at_utc']):
            last[start] = (meta, record)
    starts, out = [clock(s) for s in last], []
    for start, (meta, record) in sorted(last.items()):
        if record['picks']:
            locks = clock(record['set']['locks_utc'])
            replaced = any(clock(start) < other < locks for other in starts)
            known, drawn = flags.get(start, (None, {}))[1], clock(record['generated_at_utc'])
            out.append((meta, [{**r, 'lucky_flag': (known.get(_flag_key(r)) or {}).get('text'),
                                'lucky_void': (known.get(_flag_key(r)) or {}).get('kind') == POSTPONED
                                or _postponed_later(r, drawn, seen, limit),
                                'lucky_set_picks': len(record['picks']), REPLACED: replaced} for r in record['picks']]))
    return out
