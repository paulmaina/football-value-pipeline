"""Picks still ungraded 48 hours after kickoff, in the weekly price-edge report (Paul, 20 Dec 2026; docs/plan.md
Decisions, "Süper Lig results from FotMob when the CSV is late"), report only.

A pick that kicked off more than HOURS hours ago and has no verified result is missing from every graded figure:
a postponed or moved match, a results source that is late, or a team name no source matched. This section lists
those matches (one row per match, with the lists that hold a pick on it) and says PICKS UNGRADED 48 HOURS AFTER
KICKOFF at the top of the report while any exist, so they are looked at instead of silently left out. A match within
WINDOW_WARNING_DAYS of leaving the result lookback (performance_tracking.MAX_RESULTS_LOOKBACK_DAYS) is marked: after
that it is never graded. Nothing reads any of this to decide.

Postponed and moved matches (Paul, 20 Dec 2026; docs/plan.md Decisions, "Postponed and moved matches in the ungraded
list"): each listed match is looked up in the FotMob collector's league fixture list
(fotmob_collector/data/checkpoints/league_<key>_<season>.json, the stored list; no request), by its league, season and
both teams (canonical_team_key equality, or a reviewed name in FOTMOB_NAMES; exactly one fixture, else nothing is
said). Four cases are named, and only they leave the alert:
- AWARDED: FotMob gives the match an awarded result (abandoned, or never played): no pick is ever graded on one, as
  Pinnacle refunds the bet (Paul, 24 Dec 2026);
- POSTPONED: FotMob marks the fixture postponed or cancelled, not finished, at the pick's kickoff (no new date);
- RESCHEDULED: not finished, now listed more than MOVED_HOURS after the kickoff the pick was priced for, while another
  fixture of its round kicked off within ROUND_DAYS of that kickoff (so it is the same match moved, not the reverse
  fixture; a match played that much later is a different bet, and performance_tracking.fixture_match never binds it);
- GRADED_ELSEWHERE: finished at another kickoff within MOVED_HOURS, and every list holding the pick also has a graded
  pick on the same match at the played kickoff (an earlier run froze the match under a stale kickoff; the newer pick
  is the one graded).
Everything else stays a missing result and keeps the alert. Grading is unchanged: these picks stay ungraded.
"""
from __future__ import annotations

from datetime import timedelta
import json
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import pandas as pd

KEY = 'ungraded_review'
ALERT = 'PICKS UNGRADED 48 HOURS AFTER KICKOFF'
HOURS = 48
WINDOW_WARNING_DAYS = 7
GRADED_STATUSES = ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')
FOTMOB_CHECKPOINTS = Path('fotmob_collector') / 'data' / 'checkpoints'
ROUND_DAYS = 4  # a rescheduled fixture's round must have been played this close to the pick's kickoff
MOVED_HOURS = 36  # performance_tracking.MATCH_KICKOFF_TOLERANCE_HOURS: further than this a result is never bound
# Odds-feed names whose canonical_team_key differs from FotMob's fixture-list name, per FotMob league key (reviewed).
FOTMOB_NAMES = {'PrimeiraLiga': {'CS Maritimo': 'Marítimo'}}
MISSING, POSTPONED, RESCHEDULED, GRADED_ELSEWHERE = 'missing', 'postponed', 'rescheduled', 'graded_elsewhere'
AWARDED = 'awarded'


def _utc(value) -> Optional[pd.Timestamp]:
    stamp = pd.to_datetime(value, utc=True, errors='coerce')
    return None if pd.isna(stamp) else stamp


def fotmob_schedule(root) -> Dict[tuple, dict]:
    """The FotMob collector's stored league fixture lists, keyed by (league key, season start year)."""
    folder = Path(root).parent / FOTMOB_CHECKPOINTS
    out: Dict[tuple, dict] = {}
    for path in sorted(folder.glob('league_*.json')) if folder.is_dir() else []:
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        key, season = data.get('league_key'), str(data.get('season') or '')
        if not key or not season[:4].isdigit() or not isinstance(data.get('fixture_list'), list):
            continue
        out[(key, int(season[:4]))] = {'fixtures': data['fixture_list'],
                                       'list_fetched_at_utc': data.get('list_fetched_at_utc')}
    return out


def _league_keys() -> Dict[str, str]:
    """League names (key, name, FotMob name; casefolded) to FotMob league keys, as fotmob_features reads them."""
    import league_registry
    return {name.casefold(): league.key for league in league_registry.REGISTRY
            for name in (league.key, league.name, league.fotmob_name) if name}


def _team(name) -> str:
    from football_value_pipeline_v2_standalone import canonical_team_key
    return canonical_team_key(str(name or ''))


def _graded_on(lists: Mapping[str, pd.DataFrame]) -> Dict[str, set]:
    """Per list, (league, home, away, kickoff) of every graded pick."""
    out: Dict[str, set] = {}
    for name, frame in lists.items():
        if frame is None or not len(frame) or 'result_status' not in frame or 'kickoff_utc' not in frame:
            continue
        done = frame.loc[frame['result_status'].isin(GRADED_STATUSES)]
        out[name] = {(str(r.get('league')), _team(r.get('home_team')), _team(r.get('away_team')),
                      _utc(r.get('kickoff_utc'))) for r in done.to_dict('records')}
    return out


def explain(match: Mapping, schedule: Mapping[tuple, dict], graded: Mapping[str, set]) -> dict:
    """Why a listed match has no result, from the stored FotMob fixture list; {'reason': MISSING} when it cannot say."""
    league_key = _league_keys().get(str(match['league']).casefold())
    kick = _utc(match['kickoff_utc'])
    if league_key is None or kick is None:
        return {'reason': MISSING}
    book = schedule.get((league_key, kick.year if kick.month >= 7 else kick.year - 1))
    if not book:
        return {'reason': MISSING}
    names = FOTMOB_NAMES.get(league_key, {})
    home, away = (_team(names.get(match[f'{side}_team'], match[f'{side}_team'])) for side in ('home', 'away'))
    found = [f for f in book['fixtures'] if isinstance(f, dict)
             and _team(f.get('home_team')) == home and _team(f.get('away_team')) == away]
    at = _utc(found[0].get('kickoff_utc')) if len(found) == 1 else None
    if at is None:
        return {'reason': MISSING}
    fixture = found[0]
    evidence = {'fotmob_fixture_id': str(fixture.get('fixture_id')), 'fotmob_kickoff_utc': at.isoformat(),
                'fotmob_list_fetched_at_utc': book.get('list_fetched_at_utc')}
    if fixture.get('awarded') is True and abs(at - kick) <= timedelta(hours=MOVED_HOURS):
        return {'reason': AWARDED, **evidence}
    finished = fixture.get('finished') is True
    if not finished and at == kick and (fixture.get('postponed') is True or fixture.get('cancelled') is True):
        return {'reason': POSTPONED, **evidence}
    if not finished and at - kick > timedelta(hours=MOVED_HOURS) and _round_played_then(fixture, book, kick):
        return {'reason': RESCHEDULED, **evidence}
    played = (str(match['league']), _team(match['home_team']), _team(match['away_team']), at)
    if (finished and at != kick and abs(at - kick) <= timedelta(hours=MOVED_HOURS)
            and all(played in graded.get(name, set()) for name in match['lists'])):
        return {'reason': GRADED_ELSEWHERE, **evidence}
    return {'reason': MISSING}


def _round_played_then(fixture: Mapping, book: Mapping, kick: pd.Timestamp) -> bool:
    """True when another fixture of the same round kicks off within ROUND_DAYS of the pick's kickoff: the fixture was
    moved out of its round, so the later date is the same match (not the reverse fixture or another meeting)."""
    rnd = fixture.get('round')
    if rnd in (None, ''):
        return False
    for other in book['fixtures']:
        if not isinstance(other, dict) or other is fixture or other.get('round') != rnd:
            continue
        when = _utc(other.get('kickoff_utc'))
        if when is not None and abs(when - kick) <= timedelta(days=ROUND_DAYS):
            return True
    return False


def review(lists: Mapping[str, pd.DataFrame], clock, lookback_days: int = 60,
           schedule: Optional[Mapping[tuple, dict]] = None) -> dict:
    """Matches with a pick on any of `lists` that kicked off more than HOURS hours before `clock` without a result.

    `schedule` (fotmob_schedule) names postponed and moved matches; without it every match is a missing result."""
    clock = pd.Timestamp(clock)
    clock = clock.tz_localize('UTC') if clock.tzinfo is None else clock.tz_convert('UTC')
    matches: Dict[tuple, dict] = {}
    for name, frame in lists.items():
        if frame is None or not len(frame) or 'kickoff_utc' not in frame:
            continue
        kickoff = pd.to_datetime(frame['kickoff_utc'], utc=True, errors='coerce')
        status = frame['result_status'] if 'result_status' in frame else pd.Series(None, index=frame.index)
        late = frame.loc[kickoff.le(clock - timedelta(hours=HOURS)) & ~status.isin(GRADED_STATUSES)]
        for row in late.to_dict('records'):
            key = (str(row.get('league')), str(row.get('home_team')), str(row.get('away_team')),
                   str(row.get('kickoff_utc')))
            entry = matches.setdefault(key, {'league': key[0], 'home_team': key[1], 'away_team': key[2],
                                             'kickoff_utc': key[3], 'lists': [], 'picks': 0})
            entry['picks'] += 1
            if name not in entry['lists']:
                entry['lists'].append(name)
    rows = sorted(matches.values(), key=lambda r: r['kickoff_utc'])
    for r in rows:
        kick = pd.Timestamp(r['kickoff_utc'])
        kick = kick.tz_localize('UTC') if kick.tzinfo is None else kick.tz_convert('UTC')
        left = lookback_days - (clock - kick).total_seconds() / 86400
        r['days_left_in_window'] = round(left, 1)
        r['leaving_window'] = bool(left <= WINDOW_WARNING_DAYS)
    graded = _graded_on(lists) if schedule else {}
    for r in rows:
        r.update(explain(r, schedule, graded) if schedule else {'reason': MISSING})
    missing = [r for r in rows if r['reason'] == MISSING]
    return {'matches': rows, 'count': len(rows), 'picks': int(sum(r['picks'] for r in rows)),
            'missing': len(missing), 'missing_picks': int(sum(r['picks'] for r in missing)),
            'hours': HOURS, 'lookback_days': lookback_days, 'automatic_production_change': False}


def alert(summary: Mapping) -> List[str]:
    info = summary.get(KEY) or {}
    missing = info.get('missing', info.get('count'))
    if not missing:
        return []
    leaving = sum(1 for r in info['matches'] if r['leaving_window'] and r.get('reason', MISSING) == MISSING)
    picks = info.get('missing_picks', info.get('picks'))
    return [f"> **{ALERT}**: {missing} match(es), {picks} pick(s) on the lists, kicked off more than "
            f"{info['hours']} hours ago without a verified result"
            + (f"; {leaving} leave(s) the {info['lookback_days']}-day result window within "
               f"{WINDOW_WARNING_DAYS} days and will then never be graded" if leaving else '')
            + '. See "Picks still ungraded" below.', '']


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info:
        return []
    out = [f"## Picks still ungraded {info['hours']} hours after kickoff (since 20 Dec 2026; report only)", '',
           'Matches with a pick on any list that kicked off more than 48 hours ago and have no verified result: '
           'postponed or moved matches, a late results source, or a team name no source matched. They are left out of '
           f"every graded figure until a result arrives; after {info['lookback_days']} days they are never graded.", '']
    if not info['count']:
        return out + ['None.', '']
    if any(r.get('reason', MISSING) != MISSING for r in info['matches']):
        out += ["Postponed, moved and awarded matches are named from the FotMob collector's stored fixture list and are not in "
                'the alert; their picks stay ungraded (a pick is graded only against the match it was priced for).', '']
    out += ['| kickoff (UTC) | league | match | lists | days left in result window | why |',
            '|---|---|---|---|---|---|']
    for r in info['matches']:
        flag = ' (leaving soon)' if r['leaving_window'] else ''
        out.append(f"| {r['kickoff_utc'][:16].replace('T', ' ')} | {r['league']} | {r['home_team']} v "
                   f"{r['away_team']} | {', '.join(r['lists'])} | {r['days_left_in_window']:.0f}{flag} | {_why(r)} |")
    return out + ['']


def _why(r: Mapping) -> str:
    reason = r.get('reason', MISSING)
    at = str(r.get('fotmob_kickoff_utc') or '')[:16].replace('T', ' ')
    if reason == AWARDED:
        return 'awarded result (FotMob), not played to the end: never graded, Pinnacle refunds the bet'
    if reason == POSTPONED:
        return 'postponed (FotMob), no new date'
    if reason == RESCHEDULED:
        return f'postponed, now {at} UTC (FotMob); not played yet'
    if reason == GRADED_ELSEWHERE:
        return f'played {at} UTC; the pick under that kickoff is graded'
    return 'no result yet'
