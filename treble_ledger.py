"""The Lucky trebles Paul really placed (docs/plan.md, Decisions, "Recording a real treble"): private, like bet_ledger.py.

  python bet_ledger.py lucky --stake 100 --odds 1.90        (--bet 2 or --bet 3: the other trebles)

record() fetches main, takes the treble from the newest forecast run's Lucky set, shows it and saves it once confirmed.
It needs only Python's standard library. The saved legs are a copy: nothing later reads the set again for them, so a set
that changes or ends never changes a saved bet.

review() settles the saved trebles with the Lucky multibet's rules (lucky_multibet.bets), at leg prices scaled to the odds
typed: a lost leg loses the treble at once, whatever the others do. A leg that was postponed is found the way the weekly
report finds one (lucky_sets.frozen). Pinnacle refunds a leg whose match starts more than 12 hours late, whatever its
result, or was abandoned (pick_matches); those rules are used only for a treble placed there (one saved before the
bookmaker was recorded, 24 Dec 2026, counts as Pinnacle's).

Both files are in the git-ignored .football_bets/ folder. Nothing here is published, logged or read by a pick.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import subprocess
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence
from uuid import uuid4

from bet_ledger import DIRECTORY
import excel_book as xb
import performance_report_data as data
from pick_matches import BOOKMAKER

FILE = DIRECTORY / 'placed_trebles.json'
GRADED = DIRECTORY / 'graded_trebles.json'
REPO = Path(__file__).resolve().parent
RAW = 'football_output_v2/raw'  # on main, whatever --root says
FETCH_SECONDS = 300
LEG_FIELDS = ('kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'handicap_side', 'handicap_line',
              'offered_decimal_odds', 'lucky_flag')
MATCH_AND_BET = ('league', 'home_team', 'away_team', 'market')


class Stop(Exception):
    """Why nothing was saved, for the reader."""


# --- the current set, from main ------------------------------------------------------------------------------------

def git(*args: str, seconds: int = 60) -> bytes:
    done = subprocess.run(['git', '-C', str(REPO), *args], stdin=subprocess.DEVNULL, capture_output=True,
                          timeout=seconds, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})
    if done.returncode:
        raise OSError((done.stderr.decode('utf-8', 'replace').strip().splitlines() or ['git failed'])[-1])
    return done.stdout


def current_set() -> dict:
    """The Lucky set record of main's newest forecast run (lucky_sets.advance), with main's commit. Main is fetched
    first and read from git, never from the files in this folder."""
    try:
        git('fetch', '--quiet', '--no-tags', 'origin', '+refs/heads/main:refs/remotes/origin/main', seconds=FETCH_SECONDS)
        commit = git('rev-parse', 'refs/remotes/origin/main').decode().strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Stop(f"Can't reach main on GitHub ({exc}). Check your connection and try again.") from exc
    try:
        run = json.loads(git('show', f'{commit}:{RAW}/current_run.json'))['run_id']
        summary = json.loads(git('show', f'{commit}:{RAW}/prediction_runs/{run}/conservative_bet_summary.json'))
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError) as exc:
        raise Stop(f"Can't read the newest forecast run on main ({exc}).") from exc
    return {**(summary.get('lucky_picks') or {}), 'commit': commit}


def treble(found: Mapping, bet: int) -> List[dict]:
    """The legs of one bet of the set, first kickoff first."""
    rows = [r for r in found.get('picks') or [] if r.get('lucky_bet') is not None]
    legs = [r for r in rows if int(r['lucky_bet']) == bet]
    if not legs:
        held = sorted({int(r['lucky_bet']) for r in rows})
        raise Stop('The newest forecast run on main has no Lucky trebles.' if not held else
                   f"The current Lucky set has no bet {bet}. It holds bet {' and '.join(map(str, held))}.")
    if len(legs) != int(legs[0]['lucky_bet_legs']):
        raise Stop(f'Bet {bet} of the current Lucky set is incomplete on main.')
    return sorted(({k: r.get(k) for k in LEG_FIELDS} for r in legs), key=lambda r: xb.parse_utc(r['kickoff_utc']))


def kickoff(leg: Mapping, flags: Mapping) -> datetime:
    """When the leg kicks off: a short move the set recorded counts (lucky_sets.MOVED)."""
    name = '|'.join(str(leg[k]) for k in MATCH_AND_BET)
    moved = next((f['kickoff_utc'] for k, f in flags.items()
                  if k.split('|', 1)[-1] == name and f.get('kind') == 'moved'), None)
    return xb.parse_utc(moved or leg['kickoff_utc'])


# --- the saved trebles ---------------------------------------------------------------------------------------------

def amount(value: Any, above: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= above:
        raise ValueError(f'{name} must be a number above {above:g}')
    return value


def currency(value: Any) -> str:
    code = str(value).strip().upper()
    if len(code) != 3 or not code.isalpha():
        raise ValueError('the currency must be three letters, such as KES')
    return code


def check(bet: Mapping) -> None:
    """ValueError, KeyError or TypeError unless the treble has everything the settling and the workbook need."""
    amount(bet['stake'], 0, 'the stake')
    amount(bet['odds'], 1, 'the odds')
    currency(bet['currency'])
    if not bet['legs']:
        raise ValueError('no legs')
    for leg in bet['legs']:
        amount(leg['offered_decimal_odds'], 1, 'a listed price')
        if leg['handicap_side'] not in ('home', 'away') or not all(leg[k] for k in MATCH_AND_BET):
            raise ValueError('a leg is incomplete')
        float(leg['handicap_line'])
    for stamp in (bet['set_start_utc'], bet['set_locks_utc'], bet['run_generated_utc'],
                  *(leg['kickoff_utc'] for leg in bet['legs'])):
        if xb.parse_utc(stamp) is None:
            raise ValueError('a time is missing')


def read(root: Path) -> List[dict]:
    """The saved trebles; ValueError for a file that isn't as record() wrote it."""
    path = Path(root) / FILE
    if not path.exists():
        return []
    try:
        bets = json.loads(path.read_text(encoding='utf-8'))
        for bet in bets:
            check(bet)
            if xb.parse_utc(bet['recorded_at_utc']) is None or not isinstance(bet['bet'], int):
                raise ValueError('a treble is incomplete')
        if len({bet['bet_id'] for bet in bets}) != len(bets):
            raise ValueError('two trebles have the same bet_id')
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f'{type(exc).__name__}: {exc}') from exc
    return bets


def write(path: Path, content: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    try:
        temporary.write_text(json.dumps(content, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def listed_odds(bet: Mapping) -> float:
    return math.prod(leg['offered_decimal_odds'] for leg in bet['legs'])


def describe(bet: Mapping, found: Mapping) -> List[str]:
    """What record() is about to save."""
    legs, flags = bet['legs'], found.get('flags') or {}
    lines = [f"{data.bet_name(len(legs))} {bet['bet']} of the current Lucky set (forecast run of "
             f"{xb.eat_text(bet['run_generated_utc'])})"]
    for i, leg in enumerate(legs, start=1):
        pick = data.bet_text(leg['home_team'], leg['away_team'], leg['handicap_side'], float(leg['handicap_line']))
        lines += [f"  {i}. {pick} @ {leg['offered_decimal_odds']:.2f}",
                  f"     {leg['home_team']} v {leg['away_team']}, {leg['league']}",
                  f"     Kickoff {xb.eat_text(kickoff(leg, flags))}"]
        if leg['lucky_flag']:
            lines.append(f"     Note: {leg['lucky_flag']}")
    lines += [f"Stake: {bet['stake']:,.2f} {bet['currency']} at {bet['bookmaker']}",
              f"Your odds: {bet['odds']:.2f} (listed: {listed_odds(bet):.2f})"]
    if found.get('status') == 'open':
        lines.append(f"This set can still change until {xb.eat_text(bet['set_locks_utc'])}. Your record won't.")
    return lines


def already(bet: Mapping, saved: Sequence[Mapping]) -> List[str]:
    """A warning for each saved bet on the same legs, or on this place in the same set with other legs."""
    names = lambda b: {tuple(leg[k] for k in MATCH_AND_BET) for leg in b['legs']}
    out = []
    for old in saved:
        same = names(old) == names(bet)
        if same or (old['set_start_utc'], old['bet']) == (bet['set_start_utc'], bet['bet']):
            out.append(f"WARNING: you already recorded this {data.bet_name(len(bet['legs'])).lower()} on "
                       f"{xb.eat_text(old['recorded_at_utc'])} ({old['stake']:,.2f} {old['currency']} at "
                       f"{old['odds']:.2f})" + ('.' if same else ', with other legs: the set has changed since.'))
    return out


def record(root: Path, stake: Any, odds: Any, bet: int = 1, money: str = 'KES',
           ask: Callable[[str], str] = input, show: Callable[[str], None] = print,
           now: Callable[[], datetime] = lambda: datetime.now(timezone.utc), bookmaker: str = BOOKMAKER) -> Path:
    """Show one treble of the current set and save it when confirmed; Stop says why nothing was saved."""
    bookmaker = str(bookmaker or '').strip()
    if not bookmaker:
        raise Stop('Check what you typed: the bookmaker is empty.')
    try:
        stake, odds, money = amount(stake, 0, 'the stake'), amount(odds, 1, 'the odds'), currency(money)
    except ValueError as exc:
        raise Stop(f'Check what you typed: {exc}.') from exc
    try:
        saved = read(root)
    except ValueError as exc:
        raise Stop(f"Your saved trebles can't be read ({exc}). Correct {Path(root) / FILE} first.") from exc
    show('Reading the current Lucky set from main...')
    found = current_set()
    legs, flags = treble(found, bet), found.get('flags') or {}
    first = min(legs, key=lambda leg: kickoff(leg, flags))

    def not_started() -> datetime:
        at = now()
        if at >= kickoff(first, flags):
            raise Stop(f"Too late: the first leg ({first['home_team']} v {first['away_team']}) kicked off "
                       f'{xb.eat_text(kickoff(first, flags))}.')
        return at

    new = {'bet': bet, 'stake': stake, 'currency': money, 'odds': odds, 'bookmaker': bookmaker,
           'set_start_utc': found['set']['start_utc'], 'set_locks_utc': found['set']['locks_utc'], 'run_generated_utc': found['generated_at_utc'],
           'main_commit': found['commit'], 'legs': legs}
    try:
        check(new)
    except (ValueError, KeyError, TypeError) as exc:
        raise Stop(f"The current Lucky set on main can't be used ({exc}).") from exc
    not_started()
    show('\n'.join(['', *describe(new, found), *already(new, saved), '']))
    try:
        answer = ask('Save this bet? Type yes to save: ')
    except (EOFError, KeyboardInterrupt):
        answer = ''
    if answer.strip().lower() not in ('y', 'yes'):
        raise Stop('You did not confirm.')
    at = not_started()  # the question may have waited past the kickoff
    path = Path(root) / FILE
    write(path, [*read(root), {'bet_id': uuid4().hex, 'recorded_at_utc': at.isoformat(), **new}])
    return path


# --- settling ------------------------------------------------------------------------------------------------------

def scaled_prices(bet: Mapping) -> List[float]:
    """The legs' listed prices scaled to multiply to the odds typed: each raised to the same power, so a short price
    moves less than a longer one and no leg's price can fall to 1 or below."""
    power = math.log(bet['odds']) / math.log(listed_odds(bet))
    return [leg['offered_decimal_odds'] ** power for leg in bet['legs']]


def settle(bet: Mapping, records: List[dict], clock: datetime, void: Sequence[bool],
           stopped: Sequence[Mapping] = ()) -> dict:
    """The bet graded as the weekly report grades a Lucky bet (lucky_multibet.bets), per 1 staked. `stopped`: the abandoned
    matches (abandoned_matches.load)."""
    import lucky_multibet
    from pick_matches import PickMatches
    from price_edge_tracking import grade
    rows = [{**leg, 'offered_decimal_odds': price, 'lucky_void': gone, 'lucky_set_start_utc': bet['set_start_utc'],
             'lucky_bet': bet['bet'], 'lucky_bet_legs': len(bet['legs']), 'bookmaker': bet.get('bookmaker') or BOOKMAKER}
            for leg, price, gone in zip(bet['legs'], scaled_prices(bet), void)]
    rows = grade(rows, [], records, clock, PickMatches(records, clock, stopped), placed=True).to_dict('records')
    entry = lucky_multibet.bets(rows, clock)[0]
    return {'bet_id': bet['bet_id'], 'odds': bet['odds'], 'state': entry['state'], 'return': entry['return'],
            'legs': [lucky_multibet._status(r, clock) for r in rows]}


def later_runs(root: Path, since: datetime) -> List[tuple]:
    """(metadata, forecast rows, run summary) of the archived runs made after `since`."""
    from performance_tracking import load_json, load_snapshot, utc
    out = []
    for path in sorted((Path(root) / 'performance' / 'snapshots').glob('*/metadata.json')):
        made = utc(load_json(path, {}).get('generated_at_utc'))
        if made is None or made <= since or path.parent.name.startswith('.capture-'):
            continue
        snapshot = load_snapshot(path.parent)
        if snapshot is not None:
            out.append((snapshot[0], snapshot[1], load_json(path.with_name('selection_summary.json'), {})))
    return out


def postponed(bet: Mapping, runs: Sequence[tuple]) -> List[bool]:
    """Which legs the later runs show as postponed, by the weekly report's own rule: the set's flags since its lock, or
    the match listed again much later (lucky_sets.frozen, given this bet's legs as the set's picks)."""
    import lucky_sets
    start, mine = bet['set_start_utc'], {}
    of_this_set = []
    for meta, _, summary in runs:
        found = summary.get('lucky_picks') or {}
        locked = found.get('status') == lucky_sets.LOCKED and (found.get('set') or {}).get('start_utc') == start
        if locked or (found.get('previous') or {}).get('start_utc') == start and 'flags' in found['previous']:
            of_this_set.append((meta, found))
    own = {'status': lucky_sets.OPEN, 'generated_at_utc': bet['run_generated_utc'], 'picks': bet['legs'],
           'set': {'start_utc': start, 'locks_utc': bet['set_locks_utc']}}
    listings = [(meta['generated_at_utc'], rows) for meta, rows, _ in runs]
    legs = next(rows for meta, rows in lucky_sets.frozen([(mine, own), *of_this_set], listings) if meta is mine)
    return [bool(r['lucky_void']) for r in legs]


def review(root: Path, records: List[dict], clock: datetime) -> None:
    """Settle the saved trebles into the private folder, for the private workbook. The archived runs are read only when a
    leg still has no result a day after its kickoff."""
    import abandoned_matches
    import lucky_multibet
    path = Path(root) / GRADED
    try:
        bets = read(root)
    except ValueError:  # the private workbook says so
        path.unlink(missing_ok=True)
        return
    if not bets:
        return
    stopped = abandoned_matches.load(root)
    graded = {bet['bet_id']: settle(bet, records, clock, [False] * len(bet['legs']), stopped) for bet in bets}
    late = [bet for bet in bets if any(status is None and clock >= xb.parse_utc(leg['kickoff_utc'])
                                       + lucky_multibet.VOID_AFTER
                                       for leg, status in zip(bet['legs'], graded[bet['bet_id']]['legs']))]
    if late:
        runs = later_runs(root, min(xb.parse_utc(bet['run_generated_utc']) for bet in late))
        graded.update({bet['bet_id']: settle(bet, records, clock, postponed(bet, runs), stopped) for bet in late})
    write(path, list(graded.values()))


def shown(root: Path) -> Optional[dict]:
    """The saved trebles for the private workbook, first kickoff first, each with its settlement; None without any,
    {'problem': why} for a file that can't be read."""
    if not (Path(root) / FILE).exists():
        return None
    try:
        bets = read(root)
    except ValueError as exc:
        return {'problem': str(exc)}
    try:
        graded: Dict[tuple, dict] = {(g['bet_id'], g['odds']): g
                                     for g in json.loads((Path(root) / GRADED).read_text(encoding='utf-8'))}
    except (OSError, ValueError, KeyError, TypeError):
        graded = {}
    out = []
    for bet in sorted(bets, key=lambda b: (min(leg['kickoff_utc'] for leg in b['legs']), b['recorded_at_utc'])):
        found = graded.get((bet['bet_id'], bet['odds'])) or {}
        unit = xb.number(found.get('return'))
        statuses = found.get('legs') or [None] * len(bet['legs'])
        out.append({**bet, 'listed_odds': listed_odds(bet), 'state': found.get('state'),
                    'returned': None if unit is None else bet['stake'] * (1 + unit),
                    'profit': None if unit is None else bet['stake'] * unit,
                    'picks': [{**leg, 'result_status': s} for leg, s in zip(bet['legs'], statuses)]})
    return {'bets': out, 'currencies': sorted({b['currency'] for b in bets})}
