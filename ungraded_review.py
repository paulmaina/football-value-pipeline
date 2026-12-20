"""Picks still ungraded 48 hours after kickoff, in the weekly price-edge report (Paul, 20 Dec 2026; docs/plan.md
Decisions, "Süper Lig results from FotMob when the CSV is late"), report only.

A pick that kicked off more than HOURS hours ago and has no verified result is missing from every graded figure:
a postponed or moved match, a results source that is late, or a team name no source matched. This section lists
those matches (one row per match, with the lists that hold a pick on it) and says PICKS UNGRADED 48 HOURS AFTER
KICKOFF at the top of the report while any exist, so they are looked at instead of silently left out. A match within
WINDOW_WARNING_DAYS of leaving the result lookback (performance_tracking.MAX_RESULTS_LOOKBACK_DAYS) is marked: after
that it is never graded. Nothing reads any of this to decide.
"""
from __future__ import annotations

from datetime import timedelta
from typing import Dict, List, Mapping

import pandas as pd

KEY = 'ungraded_review'
ALERT = 'PICKS UNGRADED 48 HOURS AFTER KICKOFF'
HOURS = 48
WINDOW_WARNING_DAYS = 7
GRADED_STATUSES = ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')


def review(lists: Mapping[str, pd.DataFrame], clock, lookback_days: int = 60) -> dict:
    """Matches with a pick on any of `lists` that kicked off more than HOURS hours before `clock` without a result."""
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
    return {'matches': rows, 'count': len(rows), 'picks': int(sum(r['picks'] for r in rows)),
            'hours': HOURS, 'lookback_days': lookback_days, 'automatic_production_change': False}


def alert(summary: Mapping) -> List[str]:
    info = summary.get(KEY) or {}
    if not info.get('count'):
        return []
    leaving = sum(1 for r in info['matches'] if r['leaving_window'])
    return [f"> **{ALERT}**: {info['count']} match(es), {info['picks']} pick(s) on the lists, kicked off more than "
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
    out += ['| kickoff (UTC) | league | match | lists | days left in result window |', '|---|---|---|---|---|']
    for r in info['matches']:
        flag = ' (leaving soon)' if r['leaving_window'] else ''
        out.append(f"| {r['kickoff_utc'][:16].replace('T', ' ')} | {r['league']} | {r['home_team']} v {r['away_team']} | "
                   f"{', '.join(r['lists'])} | {r['days_left_in_window']:.0f}{flag} |")
    return out + ['']
