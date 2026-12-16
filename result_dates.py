"""Postponed matches that football-data.co.uk dates by their original day, verified by the stored FotMob kickoff.

football-data.co.uk can publish a postponed match under the day it was first scheduled (Rayo Vallecano v Athletic
Club, dated 10 Oct 2026, played 9 Dec 2026). ``played_dates`` moves such a row to FotMob's kickoff day (UTC) when
all of these hold in the compact export (``.football_cache/fotmob/<league>/<yyyy-yyyy>.jsonl``):

- the same league, season, home and away team (pipeline names; an unresolved FotMob name never matches);
- the same final score;
- FotMob has no match of that pairing within ``SAME_MATCH_DAYS`` of the row's own date, and exactly one with its
  score (play-offs repeat a pairing);
- the results file holds the pairing once that season.

Everything else is left alone. A one-day difference is held: the only one known is a match abandoned after 82
minutes and finished the next day (NAC Breda v Heerenveen, 10 and 11 May 2026), where FotMob gives the restart.

Two readers: ``historical_benchmark.load_history`` (the evaluation harness, the offline studies and the live
C6/CE3n fit builders; every domestic league) and ``bbs_integration.combined_training_history`` (live training
history; only the leagues BBS does not cover, as BBS verifies the others). Reads identities, kickoffs and final
goals only: no price, no forecast. ``python result_dates.py`` lists what moves and what is held.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path

import pandas as pd

import league_registry

SAME_MATCH_DAYS = 1


def season_code(day) -> str:
    """The football-data.co.uk season of a match day: '2627' for 1 Jul 2026 - 30 Jun 2027."""
    year = day.year if day.month >= 7 else day.year - 1
    return f'{year % 100:02d}{(year + 1) % 100:02d}'


def kickoffs(cache, league) -> dict:
    """(season code, home, away) -> [(kickoff, home goals, away goals, FotMob match id)] from the export."""
    out = defaultdict(list)
    for path in sorted((Path(cache) / 'fotmob' / league).glob('*.jsonl')):
        code = path.stem[2:4] + path.stem[7:9]
        for text in path.read_text(encoding='utf-8').splitlines():
            if not text.strip():
                continue
            m = json.loads(text)
            goals = [m['post_match'][f'{side}_goals'] for side in ('home', 'away')]
            if m['home_team'] and m['away_team'] and None not in goals:
                out[(code, m['home_team'], m['away_team'])].append(
                    (pd.Timestamp(m['kickoff_utc']).tz_convert('UTC').tz_localize(None), *goals, m['match_id']))
    return out


def differences(frame, league, cache, before=None) -> list[dict]:
    """Every row whose date FotMob contradicts: ``row`` (index label), teams, both dates and ``held`` (None when
    the row moves, else why not). ``before`` (a UTC clock) hides matches kicking off at or after it."""
    if league not in league_registry.divisions() or frame.empty:
        return []
    stored = kickoffs(cache, league)
    if not stored:
        return []
    days = pd.to_datetime(frame['Date']).dt.normalize()
    keys = list(zip(days.map(season_code), frame['HomeTeam'], frame['AwayTeam']))
    repeats = Counter(keys)
    limit = None
    if before is not None:
        limit = pd.Timestamp(before)
        limit = limit.tz_convert('UTC').tz_localize(None) if limit.tzinfo else limit
    out = []
    for label, day, key, home, away in zip(frame.index, days, keys, frame['FTHG'], frame['FTAG']):
        matches = [m for m in stored.get(key, ()) if limit is None or m[0] < limit]
        gaps = [abs((m[0].normalize() - day).days) for m in matches]
        if not matches or 0 in gaps:
            continue
        same = [m for m in matches if (m[1], m[2]) == (home, away)]
        held = ('within a day' if min(gaps) <= SAME_MATCH_DAYS else
                'score differs' if not same else
                'more than one match fits' if len(same) > 1 or repeats[key] > 1 else None)
        match = (same or matches)[0]
        out.append({'row': label, 'league': league, 'season': key[0], 'home': key[1], 'away': key[2],
                    'date': day.date().isoformat(), 'fotmob_date': match[0].date().isoformat(),
                    'fotmob_match_id': match[3], 'held': held})
    return out


def played_dates(frame, league, cache, before=None):
    """``frame`` with each postponed match on the day it was played and its published day in ``primary_date``; the
    frame itself when nothing moves. Scores, prices and the number of rows never change."""
    moves = [d for d in differences(frame, league, cache, before) if d['held'] is None]
    if not moves:
        return frame
    frame = frame.copy()
    for move in moves:
        frame.loc[move['row'], 'primary_date'] = move['date']
        frame.loc[move['row'], 'Date'] = pd.Timestamp(move['fotmob_date'])
    return frame.sort_values('Date', kind='stable').reset_index(drop=True)


def main(cache=Path(__file__).with_name('.football_cache')) -> None:
    import historical_benchmark as hb
    total, found = 0, []
    for league, division in hb.CODES.items():
        for path in sorted((Path(cache) / 'fotmob' / league).glob('*.jsonl')):
            code = path.stem[2:4] + path.stem[7:9]
            if not (Path(cache) / f'{code}_{division}.csv').exists():
                continue
            frame, _, _ = hb.load_history(Path(cache), league, {'seasons': [code], 'test_end_exclusive': '2100-01-01'},
                                          published_dates=True)
            rows = differences(frame, league, cache)
            total += len(frame)
            found += rows
            print(f'{league} {code}: {len(frame)} rows, {sum(r["held"] is None for r in rows)} moved, '
                  f'{sum(r["held"] is not None for r in rows)} held')
    print(f'Total: {total} rows')
    for r in found:
        print(f"{r['league']} {r['season']} {r['home']} v {r['away']}: {r['date']} -> {r['fotmob_date']} "
              f"(FotMob {r['fotmob_match_id']}): {'held, ' + r['held'] if r['held'] else 'moved'}")


if __name__ == '__main__':
    main()
