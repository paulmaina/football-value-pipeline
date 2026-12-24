"""The "Lucky multibet" (Paul, 17 Dec 2026; docs/plan.md Decisions, "Lucky_Picks: one set per betting round"), report
only: each lucky-picks-v7 set's frozen picks taken as one multibet, beside the same picks as singles.

A leg multiplies the stake as the bookmaker would settle it at the recorded Pinnacle price o: won o, half won
(1 + o) / 2, refunded 1, half lost 0.5, lost 0. So a lost leg loses the multibet and a half-lost one halves it. A set
is settled when every leg is graded. A leg whose match kicked off more than 12 hours after its listed time counts as
refunded whatever the result, and so does one whose match was abandoned (Pinnacle's rules: pick_matches), or one flagged as
postponed that still has no verified result a day after its kickoff. A set with a pick archived too late to prove it was made before kickoff is
never settled here, and neither is a set another set replaced before its lock (lucky_sets.frozen; only ever the runs
before the 20 Dec 2026 fix): neither was the set as it stood at its lock. Each set is graded on its own legs, so two sets that
took the same match each settle it (price_edge_tracking.frozen_lucky). Nothing reads any of it to decide. Standard
library only.

Lucky trebles (Paul, 19 Dec 2026; docs/plan.md Decisions, "Safety changes"; lucky-picks-v9): Paul bets each set as
three trebles dealt at random from its picks (lucky_bet), so each bet is settled the same way, one unit each, beside the
set's multibet above (bets()). A lost leg loses a treble at once, also while another leg waits (Paul, 24 Dec 2026); a set
waits for all its legs, as it is compared with the same picks as singles.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import math
from typing import Any, Dict, List, Mapping, Optional, Sequence

from pick_matches import REFUND_COLUMNS

KEY = 'lucky_multibet'
SHARES = {'WON': (0.0, 1.0), 'HALF_WON': (0.5, 0.5), 'REFUNDED': (1.0, 0.0), 'HALF_LOST': (0.5, 0.0),
          'LOST': (0.0, 0.0)}  # status -> (share of the stake returned, share paid at the price)
NO_LOSS = ('WON', 'HALF_WON', 'REFUNDED')
VOID_AFTER = timedelta(hours=24)
SETTLED, WAITING, TOO_LATE = 'settled', 'waiting for results', 'a pick was archived too late to count'
REPLACED = 'replaced by a newer set before its lock'
NEVER = (TOO_LATE, REPLACED)  # never settled
TABLE_SETS = 20  # the weekly report lists this many sets, newest first; the totals count them all
# What each bet keeps of its legs, so the performance workbook can show which picks make up each treble.
BET_PICK_FIELDS = ('kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'offered_decimal_odds',
                   'result_status')


def _number(value: Any) -> Optional[float]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _plain(value: Any) -> Any:
    """A value fit for the summary's JSON: a missing number from a pandas frame (NaN, or an infinity) as None. A
    frame with graded and waiting picks reads a waiting pick's empty text column as NaN, which the reports check
    rejects (workflow_checks.read_json)."""
    return None if isinstance(value, float) and not math.isfinite(value) else value


def _utc(value: Any) -> Optional[datetime]:
    try:
        stamp = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except ValueError:
        return None
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def multiplier(status: str, price: float) -> float:
    """What one unit on the leg comes back as."""
    returned, paid = SHARES[status]
    return returned + paid * price


def _status(row: Mapping, clock: datetime) -> Optional[str]:
    """The leg's settled status; None while it is open. A match that kicked off more than 12 hours late is refunded
    whatever its result, and so are an abandoned one (pick_matches) and a postponed one without a result."""
    if any(isinstance(row.get(column), str) for column in REFUND_COLUMNS):
        return 'REFUNDED'
    status, kickoff = str(row.get('result_status') or ''), _utc(row.get('kickoff_utc'))
    if status in SHARES and _number(row.get('unit_profit')) is not None:
        return status
    if str(row.get('lucky_void')) == 'True' and kickoff is not None and clock >= kickoff + VOID_AFTER:
        return 'REFUNDED'
    return None


def _state(legs: Sequence[Mapping], wanted: int, prices: Sequence, statuses: Sequence, lost_at_once: bool = False) -> str:
    if any(str(r.get('lucky_set_replaced')) == 'True' for r in legs):
        return REPLACED
    if len(legs) < wanted or None in prices:
        return TOO_LATE
    return WAITING if None in statuses and not (lost_at_once and 'LOST' in statuses) else SETTLED


def sets(rows: Sequence[Mapping], clock: datetime) -> List[dict]:
    """One entry per Lucky set from the graded Lucky picks (rows without a set, drawn before v7, are left out), oldest
    first."""
    grouped: Dict[str, List[Mapping]] = {}
    for row in rows:
        start = row.get('lucky_set_start_utc')
        if isinstance(start, str) and start:
            grouped.setdefault(start, []).append(row)
    out = []
    for start, legs in sorted(grouped.items(), key=lambda item: _utc(item[0])):
        prices, statuses = [_number(r.get('offered_decimal_odds')) for r in legs], [_status(r, clock) for r in legs]
        wanted = int(_number(legs[0].get('lucky_set_picks')) or len(legs))
        state = _state(legs, wanted, prices, statuses)
        entry = {'set_start_utc': start, 'run_generated_utc': _plain(legs[0].get('snapshot_generated_utc')),
                 'first_kickoff_utc': min(str(r.get('kickoff_utc')) for r in legs), 'legs': wanted, 'state': state,
                 'graded_legs': sum(s is not None for s in statuses), 'no_loss': None, 'combined_odds': None,
                 'multibet_return': None, 'singles_return': None}
        if state == SETTLED:
            entry.update(
                legs_without_loss=sum(s in NO_LOSS for s in statuses), refunded=statuses.count('REFUNDED'),
                no_loss=all(s in NO_LOSS for s in statuses),
                combined_odds=math.prod(1.0 if s == 'REFUNDED' else p for s, p in zip(statuses, prices)),
                multibet_return=math.prod(multiplier(s, p) for s, p in zip(statuses, prices)) - 1.0,
                singles_return=sum(_number(r.get('unit_profit')) or 0.0 for r in legs))
        out.append(entry)
    return out


def _unsettled(entries: Sequence[Mapping]) -> dict:
    return {'waiting': sum(e['state'] == WAITING for e in entries),
            'never_settled': sum(e['state'] in NEVER for e in entries)}


def totals(entries: Sequence[Mapping]) -> dict:
    """Running totals over the settled sets: the multibet stakes 1 unit per set, the singles 1 unit per pick."""
    settled = [e for e in entries if e['state'] == SETTLED]
    picks = sum(e['legs'] for e in settled)
    multibet, singles = sum(e['multibet_return'] for e in settled), sum(e['singles_return'] for e in settled)
    return {'sets': len(entries), 'settled': len(settled), 'no_loss_sets': sum(bool(e['no_loss']) for e in settled),
            **_unsettled(entries),
            'multibet_units': multibet, 'singles_picks': picks, 'singles_units': singles,
            'multibet_per_unit': multibet / len(settled) if settled else None,
            'singles_per_unit': singles / picks if picks else None}


def bets(rows: Sequence[Mapping], clock: datetime) -> List[dict]:
    """One entry per Lucky bet (lucky-picks-v9's trebles, a short set's last bet a double or a single): the legs of a
    set that share lucky_bet, oldest set first, with the set's run, its first kickoff and its legs (BET_PICK_FIELDS)
    for the performance workbook. Rows without a bet (drawn before v9) are left out."""
    grouped: Dict[tuple, List[Mapping]] = {}
    for row in rows:
        start, bet = row.get('lucky_set_start_utc'), _number(row.get('lucky_bet'))
        if isinstance(start, str) and start and bet is not None:
            grouped.setdefault((start, int(bet)), []).append(row)
    out = []
    for (start, bet), legs in sorted(grouped.items(), key=lambda item: (_utc(item[0][0]), item[0][1])):
        prices, statuses = [_number(r.get('offered_decimal_odds')) for r in legs], [_status(r, clock) for r in legs]
        wanted = int(_number(legs[0].get('lucky_bet_legs')) or len(legs))
        state = _state(legs, wanted, prices, statuses, lost_at_once=True)
        entry = {'set_start_utc': start, 'bet': bet, 'legs': wanted, 'state': state,
                 'run_generated_utc': _plain(legs[0].get('snapshot_generated_utc')),
                 'first_kickoff_utc': min(str(r.get('kickoff_utc')) for r in legs),
                 'graded_legs': sum(s is not None for s in statuses), 'no_loss': None, 'combined_odds': None,
                 'return': None, 'picks': [{**{k: _plain(r.get(k)) for k in BET_PICK_FIELDS},
                                            **({'result_status': s} if s == 'REFUNDED' else {})}
                                           for r, s in zip(legs, statuses)]}
        if state == SETTLED:
            entry.update(no_loss=all(s in NO_LOSS for s in statuses),
                         combined_odds=math.prod(1.0 if s == 'REFUNDED' else p for s, p in zip(statuses, prices)),
                         **{'return': -1.0 if 'LOST' in statuses else
                            math.prod(multiplier(s, p) for s, p in zip(statuses, prices)) - 1.0})
        out.append(entry)
    return out


def bet_totals(entries: Sequence[Mapping]) -> dict:
    """Running totals over the settled bets, 1 unit per bet."""
    settled = [e for e in entries if e['state'] == SETTLED]
    units = sum(e['return'] for e in settled)
    return {'bets': len(entries), 'settled': len(settled), 'no_loss_bets': sum(bool(e['no_loss']) for e in settled),
            **_unsettled(entries),
            'units': units, 'per_unit': units / len(settled) if settled else None}


def review(rows: Sequence[Mapping], clock: datetime) -> dict:
    """The weekly summary's section: every set, with the running totals after it, and the totals; since
    lucky-picks-v9 also every bet (bets()), with its running total."""
    entries, multibet, singles = sets(rows, clock), 0.0, 0.0
    for entry in entries:
        multibet += entry['multibet_return'] or 0.0
        singles += entry['singles_return'] or 0.0
        entry.update(multibet_running=multibet, singles_running=singles)
    out = {'sets': entries, 'totals': totals(entries), 'automatic_production_change': False}
    placed, running = bets(rows, clock), 0.0
    for entry in placed:
        running += entry['return'] or 0.0
        entry['running'] = running
    if placed:  # only once a set was drawn under lucky-picks-v9, so earlier weeks' summaries are unchanged
        out.update(bets=placed, bet_totals=bet_totals(placed))
    return out


def _never(count: int, what: str) -> str:
    return (f" {count} {what}{'' if count == 1 else 's'} will never settle (replaced by a newer set before the lock, "
            'or a pick archived too late).' if count else '')


def _waiting(t: Mapping, total: str) -> int:
    """Totals written before the 20 Dec 2026 fix have no waiting count: everything not settled waited."""
    return t['waiting'] if 'waiting' in t else t[total] - t['settled']


def headline(info: Mapping) -> str:
    """One line: sets without a lost leg, the multibet's units and the same picks' as singles."""
    t = info['totals']
    waiting, never = _waiting(t, 'sets'), _never(t.get('never_settled', 0), 'set')
    if not t['settled']:
        return f"Lucky multibet: no set settled yet ({waiting} waiting).{never}"
    return (f"Lucky multibet: {t['no_loss_sets']} of {t['settled']} settled set{'' if t['settled'] == 1 else 's'} "
            f"without a losing leg; {t['multibet_units']:+.2f} units at 1 unit per multibet "
            f"({t['multibet_per_unit']:+.1%} per unit staked). The same {t['singles_picks']} picks as singles: "
            f"{t['singles_units']:+.2f} units ({t['singles_per_unit']:+.1%} per unit staked)."
            + (f' {waiting} more not settled.' if waiting else '') + never)


def bet_headline(info: Mapping) -> str:
    """One line: bets without a lost leg and their units."""
    t = info['bet_totals']
    waiting, never = _waiting(t, 'bets'), _never(t.get('never_settled', 0), 'bet')
    if not t['settled']:
        return f"Lucky trebles: no bet settled yet ({waiting} waiting).{never}"
    return (f"Lucky trebles: {t['no_loss_bets']} of {t['settled']} settled bet{'' if t['settled'] == 1 else 's'} "
            f"without a losing leg; {t['units']:+.2f} units at 1 unit per bet ({t['per_unit']:+.1%} per unit staked)."
            + (f' {waiting} more not settled.' if waiting else '') + never)


def bet_lines(info: Mapping) -> List[str]:
    """The Lucky trebles table (lucky-picks-v9), newest set first."""
    if not info.get('bets'):
        return []
    out = ['### Lucky trebles (lucky-picks-v9, since 19 Dec 2026; report only)', '',
           "Each set's picks dealt at random into trebles (a short set's last bet a double or a single), 1 unit per bet "
           'at the recorded Pinnacle prices, settled like the multibet above.', '', f'**{bet_headline(info)}**', '',
           '| set (first run, UTC) | bet | legs | no losing leg | combined odds | return | running |',
           '|---|---|---|---|---|---|---|']
    for e in reversed(info['bets'][-3 * TABLE_SETS:]):
        start = str(e['set_start_utc'])[:16].replace('T', ' ')
        if e['state'] != SETTLED:
            out.append(f"| {start} | {e['bet']} | {e['legs']} | {e['state']} ({e['graded_legs']} graded) | — | — | "
                       f"{e['running']:+.2f} |")
            continue
        out.append(f"| {start} | {e['bet']} | {e['legs']} | {'yes' if e['no_loss'] else 'no'} | "
                   f"{e['combined_odds']:.2f} | {e['return']:+.2f} | {e['running']:+.2f} |")
    return out + ['']


def lines(summary: Mapping) -> List[str]:
    """The weekly price-edge report's section."""
    info = summary.get(KEY)
    if not info or not info['sets']:
        return []
    out = ['### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)', '',
           "Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. "
           'Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the '
           'multibet, a lost leg loses it.', '', f'**{headline(info)}**', '',
           '| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | '
           'multibet running | singles running |', '|---|---|---|---|---|---|---|---|']
    for e in reversed(info['sets'][-TABLE_SETS:]):
        start = str(e['set_start_utc'])[:16].replace('T', ' ')
        if e['state'] != SETTLED:
            out.append(f"| {start} | {e['legs']} | {e['state']} ({e['graded_legs']} graded) | — | — | — | "
                       f"{e['multibet_running']:+.2f} | {e['singles_running']:+.2f} |")
            continue
        out.append(f"| {start} | {e['legs']} | {'yes' if e['no_loss'] else 'no'} | {e['combined_odds']:.2f} | "
                   f"{e['multibet_return']:+.2f} | {e['singles_return']:+.2f} | {e['multibet_running']:+.2f} | "
                   f"{e['singles_running']:+.2f} |")
    return out + ['', *bet_lines(info)]
