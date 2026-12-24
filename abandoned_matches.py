"""Matches that were abandoned, and when their result still stands (Paul, 24 Dec 2026; docs/plan.md Decisions, "Abandoned
matches: Pinnacle's Soccer Rule 2"). Grading only: no pick, rating or list reads it.

Pinnacle (https://www.pinnacle.com/en/future/betting-rules, Soccer Rule 2 and General Rule 9): a bet on an abandoned match
is refunded unless the match is completed within 12 hours of its kickoff. If the referee ended it after at least 85
minutes, the result stands. An awarded score is never used.

review() finds these matches without a request and saves them in performance/abandoned_matches.json. Every report grades with
that file (pick_matches.PickMatches), so checking a report again gives the same grades. A match once found stays found: a
source may drop the word "abandoned" when the league confirms or replays the match. They come from:

  the FotMob collector's stored fixture lists   ABANDONED: called abandoned in a list read 12 hours or more after the kickoff.
                                                AWARDED: an awarded win, unless we hold the score from the pitch.
                                                FINISHED_LATER: the lists date the match more than 12 hours after the kickoff
                                                our result carries, so it was stopped and finished on another day.
  abandoned_matches.json (HAND, kept by hand)   it goes first. No source says in which minute a match was ended, so a result
                                                that stands is entered here, and so is an abandoned match no source names.

A HAND entry: league, home_team, away_team, kickoff_utc, ended_minute, score ("2-1", when it was ended) and source (a link).
From minute 85 the score stands; before it the bet is refunded. A match played to the end has ended_minute 90.
"""
from __future__ import annotations

from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

COMPLETED_WITHIN = timedelta(hours=12)
STANDS_FROM_MINUTE = 85
HAND = Path(__file__).with_name('abandoned_matches.json')
FILE = Path('performance') / 'abandoned_matches.json'
SOURCE = 'abandoned_matches.json'  # of a result that stands
ABANDONED, AWARDED, FINISHED_LATER, STANDS = 'abandoned', 'awarded', 'finished_later', 'result_stands'
FOTMOB_ABANDONED = ('ab', 'aban', 'abandoned')
FROM_THE_PITCH = timedelta(hours=48)  # a score first seen this soon after the kickoff is not an awarded one
FIELDS = ('league', 'home_team', 'away_team', 'kickoff_utc', 'ended_minute', 'score', 'source')


def _utc(value: Any) -> Optional[datetime]:
    from performance_tracking import utc
    return utc(value)


def _league(name: Any) -> Optional[str]:
    """The registry key of a league, from its key or its name."""
    from ungraded_review import _league_keys
    return _league_keys().get(str(name or '').casefold())


# --- the same match ----------------------------------------------------------------------------------------------------

def _same_club(league: str, one: Any, other: Any) -> bool:
    from performance_tracking import _overlap
    if league == 'SuperLig':
        from turkey_results import team_key
        if team_key(str(one or '')) == team_key(str(other or '')):
            return True
    return _overlap(str(one or ''), str(other or '')) >= 90


def _part(one: Any, other: Any) -> bool:
    """One name is part of the other: Roma, AS Roma."""
    from football_value_pipeline_v2_standalone import canonical_team_key
    a, b = (set(canonical_team_key(str(name or '')).split()) for name in (one, other))
    return bool(a and b) and (a <= b or b <= a)


def _find(league: str, home: Any, away: Any, kickoff: datetime, fixtures: Iterable[Mapping]) -> Optional[Mapping]:
    """The one of `fixtures` (of this league) that is this match: within 12 hours, with either club on its own side. A club
    plays once in 12 hours, and sources spell the clubs too differently to ask for both (of 911 listed matches, both names
    found 698 and one name 903, never a wrong one)."""
    near = [f for f in fixtures if (at := _utc(f.get('kickoff_utc'))) and abs(at - kickoff) <= COMPLETED_WITHIN]
    for same in (lambda a, b: _same_club(league, a, b), _part):
        found = [f for f in near if same(home, f.get('home_team')) or same(away, f.get('away_team'))]
        if found:
            return found[0] if len(found) == 1 else None
    return None


def of(row: Mapping, entries: Sequence[Mapping]) -> Optional[Mapping]:
    """The entry of a listed match, or None: nearly always."""
    kickoff = _utc(row.get('kickoff_utc')) if entries else None
    league = _league(row.get('league')) if kickoff else None
    if league is None:
        return None
    return _find(league, row.get('home_team'), row.get('away_team'), kickoff, [e for e in entries if e['league'] == league])


def record(entry: Mapping) -> Optional[dict]:
    """The result a match is graded on when it stands, like a verified one; None when the bet is refunded."""
    if entry['why'] != STANDS:
        return None
    from performance_tracking import LEAGUE_CODES
    import league_registry
    name = next(league.name for league in league_registry.REGISTRY if league.key == entry['league'])
    home, away = map(int, entry['score'].split('-'))
    identity = '|'.join((entry['league'], entry['kickoff_utc'], entry['home_team'], entry['away_team']))
    return {'match_id': 'ended-' + hashlib.sha256(identity.encode()).hexdigest()[:20],
            'league_code': LEAGUE_CODES.get(entry['league']) or LEAGUE_CODES.get(name),
            'kickoff_utc': entry['kickoff_utc'], 'home_team': entry['home_team'], 'away_team': entry['away_team'],
            'home_goals': home, 'away_goals': away, 'source': SOURCE, 'source_status': 'FINISHED',
            'source_duration': 'REGULAR', 'ended_minute': entry['ended_minute']}


# --- the entries -------------------------------------------------------------------------------------------------------

def by_hand(path: Optional[Path] = None) -> List[dict]:
    """The entries kept by hand; ValueError names the first one that is wrong."""
    out = []
    for number, given in enumerate(json.loads(Path(path or HAND).read_text(encoding='utf-8'))['matches'], 1):
        league, kickoff = _league(given.get('league')), _utc(given.get('kickoff_utc'))
        minute = given.get('ended_minute')
        if (set(given) != set(FIELDS) or league is None or kickoff is None or not given['home_team'] or not given['away_team']
                or type(minute) is not int or not 1 <= minute <= 130
                or not re.fullmatch(r'\d{1,2}-\d{1,2}', str(given['score'])) or not str(given['source']).startswith('http')):
            raise ValueError(f'{HAND.name}, match {number}: it needs {", ".join(FIELDS)} (abandoned_matches.py says how)')
        out.append({**given, 'league': league, 'kickoff_utc': kickoff.isoformat(),
                    'why': STANDS if minute >= STANDS_FROM_MINUTE else ABANDONED})
    return out


def load(root) -> List[dict]:
    """The matches the last review saved; none before the first."""
    path = Path(root) / FILE
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else []


def _seen_in_time(result: Mapping, kickoff: datetime) -> bool:
    """Whether a stored result is the score from the pitch, for a match a source calls awarded. football-data.org and the
    Turkish file mark an awarded score, so theirs never is one (performance_tracking.verified_record, turkey_results.played);
    the Europa League's sources don't, so one of theirs must have been there within two days."""
    first = _utc(result.get('first_verified_at_utc'))
    return result.get('league_code') != 'EL' or (first is not None and first <= kickoff + FROM_THE_PITCH)


def from_fotmob(schedule: Mapping[tuple, Mapping], records: Sequence[Mapping], since: datetime) -> List[dict]:
    """The abandoned, awarded and later finished matches of the stored fixture lists that kicked off from `since`."""
    from performance_tracking import LEAGUE_CODES
    import league_registry
    codes = {league.key: LEAGUE_CODES.get(league.key) or LEAGUE_CODES.get(league.name) for league in league_registry.REGISTRY}
    out = []
    for (league, year), book in schedule.items():
        season_ends = datetime(year + 1, 7, 15, tzinfo=since.tzinfo)
        if season_ends < since:
            continue
        read_at = _utc(book.get('list_fetched_at_utc'))
        fixtures = [f for f in book['fixtures'] if isinstance(f, dict) and _utc(f.get('kickoff_utc'))]
        results = [r for r in records if r.get('league_code') == codes.get(league)]
        entry = lambda f, why, **extra: {
            'league': league, 'home_team': f['home_team'], 'away_team': f['away_team'],
            'kickoff_utc': _utc(f['kickoff_utc']).isoformat(), 'why': why, 'source': f"FotMob match {f.get('fixture_id')}", **extra}
        for f in fixtures:
            kickoff = _utc(f['kickoff_utc'])
            if kickoff < since:
                continue
            if f.get('awarded') is True:
                dated = [r if r.get('kickoff_utc') else {**r, 'kickoff_utc': kickoff.isoformat()} for r in results
                         if r.get('kickoff_utc') or r.get('match_date') == kickoff.date().isoformat()]
                ours = _find(league, f['home_team'], f['away_team'], kickoff, dated)
                if ours is None or not _seen_in_time(ours, kickoff):
                    out.append(entry(f, AWARDED))
            elif (str(f.get('status') or '').lower() in FOTMOB_ABANDONED and f.get('finished') is not True
                  and read_at is not None and read_at >= kickoff + COMPLETED_WITHIN):
                out.append(entry(f, ABANDONED))
        for r in results:
            kickoff = _utc(r.get('kickoff_utc'))
            if kickoff is None or not since <= kickoff < season_ends:
                continue
            near = [f for f in fixtures if abs(_utc(f['kickoff_utc']) - kickoff) <= COMPLETED_WITHIN]
            if _find(league, r['home_team'], r['away_team'], kickoff, near) is not None:
                continue
            both = lambda f: all(_same_club(league, r[side], f[side]) or _part(r[side], f[side])
                                 for side in ('home_team', 'away_team'))
            later = [f for f in fixtures if f.get('finished') is True and f not in near and _utc(f['kickoff_utc']) > kickoff
                     and both(f)]
            if len(later) == 1:
                out.append({**entry(later[0], FINISHED_LATER, finished_utc=_utc(later[0]['kickoff_utc']).isoformat()),
                            'kickoff_utc': kickoff.isoformat()})
    return out


def review(root, records: Sequence[Mapping], since: Optional[datetime]) -> List[dict]:
    """Every such match from `since`, the first listed kickoff, on: the ones already saved, the stored fixture lists' and the
    ones kept by hand, which replace the others. Saved for every reader of the reports."""
    from performance_tracking import write_json
    from ungraded_review import fotmob_schedule
    hand, found = by_hand(), []
    if since is not None:
        kept = [e for e in load(root) if e['source'].startswith('FotMob')]
        for entry in hand + kept + from_fotmob(fotmob_schedule(root), records, since):
            if of(entry, found) is None:
                found.append(entry)
    found.sort(key=lambda e: (e['kickoff_utc'], e['league'], e['home_team']))
    write_json(Path(root) / FILE, found)
    return found


def without_awarded(results: Sequence[Mapping], root, league: str) -> List[Mapping]:
    """The results without those FotMob's stored list calls awarded: the league's own sources do not say so. A score stored
    before the award stays as it is (performance_tracking.collect_results)."""
    from ungraded_review import fotmob_schedule
    awarded = [f for (key, _), book in fotmob_schedule(root).items() if key == league
               for f in book['fixtures'] if isinstance(f, dict) and f.get('awarded') is True]
    return [r for r in results if not awarded or
            _find(league, r['home_team'], r['away_team'], _utc(r['kickoff_utc']), awarded) is None]
