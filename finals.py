"""Finals stay out of every list (Paul, 24 Dec 2026; docs/plan.md Decisions, "Finals stay out of the lists").

The Champions League final, the Europa League final and the Championship play-off final are played on neutral ground,
while the models give the club listed first a home advantage (about ten points of win chance in the season rehearsal). They
are too few to test another probability, so they are forecast and shown like every match and no list may take one: not the
value list, not the cagey tier, not the master and so not Lucky_Picks. No other match leaves a list.

A match is a final when
  a stored source says so: FotMob's fixture list (round "final"), football-data.org (stage FINAL, Champions League) or
      Fixture Download (round "Final", Europa League) has it as the final, within 36 hours, with one of its two clubs;
  or no stored source has the match at all and it is played from 20 May to 30 June: these three competitions play nothing
      else then. A match a source lists under another round is never a final.

The forecast run finds them (found), price_edge_cagey_shortlist.build_shortlist removes them before any list is built, as it
does an excluded league's matches (league_shortlists.py), and the run summary records them (SETTING), so a replay removes
the same ones. A summary without them means none were left out. Nothing here makes a request.
"""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any, Iterable, List, Mapping, Optional, Tuple

import pandas as pd

ROOT = Path(__file__).resolve().parent
SETTING = 'finals_left_out'
FINALS = {'UCL': 'Champions League final', 'UEL': 'Europa League final', 'Championship': 'Championship play-off final'}
SAME_MATCH = timedelta(hours=36)  # a source may still have the day only, or another kickoff time
FROM_DAY, TO_DAY = (5, 20), (6, 30)
BY_DATE = 'no stored source lists the match, and nothing but the final is played from 20 May to 30 June'
FIELDS = ('league', 'home_team', 'away_team', 'kickoff_utc', 'final', 'known_from')
WHY = 'A final is on neutral ground, and the forecast gives the club listed first a home advantage'


def _time(value: Any) -> Optional[datetime]:
    from performance_tracking import utc
    return utc(str(value or ''))


def _same_club(one: Any, other: Any) -> bool:
    """The same name, or one name is part of the other: Inter, Inter Milan."""
    from football_value_pipeline_v2_standalone import canonical_team_key
    a, b = (set(canonical_team_key(str(name or '')).split()) for name in (one, other))
    return bool(a and b) and (a <= b or b <= a)


def _rows(path: Path, name: str) -> List[dict]:
    """The matches of a stored file; none when it is missing or broken, so it never stops a forecast run."""
    try:
        rows = json.loads(path.read_text(encoding='utf-8'))[name]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    return [row for row in rows if isinstance(row, dict)] if isinstance(rows, list) else []


def stored_matches(key: str, year: int, root: Path) -> Iterable[Tuple[Any, Any, Any, bool, str]]:
    """(kickoff, home, away, whether it is the final, the source) of every match the stored sources list for one season."""
    lists = root / 'fotmob_collector' / 'data' / 'checkpoints' / f'league_{key}_{year}-{year + 1}.json'
    for m in _rows(lists, 'fixture_list'):
        yield (m.get('kickoff_utc'), m.get('home_team'), m.get('away_team'), str(m.get('round')).strip().lower() == 'final',
               "FotMob's fixture list")
    if key == 'UCL':
        for m in _rows(root / '.football_cache' / f'fdorg_history_UCL_{year}.json', 'matches'):
            yield (m.get('utcDate'), (m.get('homeTeam') or {}).get('name'), (m.get('awayTeam') or {}).get('name'),
                   m.get('stage') == 'FINAL', 'football-data.org')
    if key == 'UEL':
        try:
            text = (root / '.football_cache/europa/sources' / f'fixture-{year}.csv').read_text(encoding='utf-8-sig')
        except (OSError, ValueError):
            return
        for m in csv.DictReader(text.splitlines()):
            try:
                when = datetime.strptime(m.get('Date') or '', '%d/%m/%Y %H:%M').replace(tzinfo=timezone.utc).isoformat()
            except ValueError:
                when = None  # no date yet
            yield when, m.get('Home Team'), m.get('Away Team'), (m.get('Round Number') or '').strip() == 'Final', 'Fixture Download'


def known_from(match: Mapping, root: Optional[Path] = None) -> Optional[str]:
    """Where it is known from that `match` is one of the three finals; None for every other match."""
    import league_registry
    key = next((k for k in FINALS if match.get('league') in (k, league_registry.get(k).name)), None)
    kickoff = _time(match.get('kickoff_utc')) if key else None
    if kickoff is None:
        return None
    year = kickoff.year if kickoff.month >= 7 else kickoff.year - 1
    listed = False
    for when, home, away, final, source in stored_matches(key, year, Path(root or ROOT)):
        when = _time(when)
        if when is None or abs(when - kickoff) > SAME_MATCH:
            continue
        # On neutral ground the sources may list the two clubs in either order.
        if any(_same_club(ours, theirs) for ours in (match.get('home_team'), match.get('away_team')) for theirs in (home, away)):
            if final:
                return source
            listed = True
    return BY_DATE if not listed and FROM_DAY <= (kickoff.month, kickoff.day) <= TO_DAY else None


def found(predictions: pd.DataFrame, root: Optional[Path] = None) -> List[dict]:
    """The finals among a run's forecasts, as the run summary records them."""
    if not len(predictions) or 'league' not in predictions:
        return []
    import league_registry
    names = {name: text for key, text in FINALS.items() for name in (key, league_registry.get(key).name)}
    out = []
    for row in predictions.loc[predictions['league'].isin(names)].to_dict('records'):
        source = known_from(row, root)
        if source:
            out.append(dict(zip(FIELDS, (*(str(row.get(k)) for k in FIELDS[:4]), names[row['league']], source))))
    return out


def recorded(settings: Mapping) -> List[dict]:
    """The finals a run left out; missing means none (every run before 24 Dec 2026, and every run without a final)."""
    finals = settings.get(SETTING)
    if finals is None:
        return []
    if not isinstance(finals, list) or any(not isinstance(f, dict) or set(f) != set(FIELDS) for f in finals):
        raise ValueError(f'{SETTING} must be a list of matches with {", ".join(FIELDS)}')
    return finals


def apply(predictions: pd.DataFrame, settings: Mapping) -> pd.DataFrame:
    """The forecasts the lists may read: every match but the run's finals."""
    from performance_tracking import fixture_key
    out = {fixture_key(f) for f in recorded(settings)}
    if not out or not len(predictions):
        return predictions
    return predictions.loc[[fixture_key(row) not in out for row in predictions.to_dict('records')]].reset_index(drop=True)


def record(result, settings: Mapping, every: pd.DataFrame):
    """(shortlist, decisions, summary) with the finals left out in the summary, whose `n_fixtures` still counts every
    forecast, as the forecast CSV does (workflow_checks). Unchanged without a final."""
    if not recorded(settings):
        return result
    shortlist, decisions, summary = result
    return shortlist, decisions, {**summary, 'n_fixtures': int(len(every)), SETTING: recorded(settings)}


def note(summary: Mapping) -> Optional[str]:
    """One line for the run page: the finals no list takes, and why; None without one."""
    finals = recorded(summary)
    if not finals:
        return None
    named = '; '.join(f"{f['home_team']} v {f['away_team']} ({f['final']}, kickoff {f['kickoff_utc']})" for f in finals)
    it, its = ('it', 'Its forecast is') if len(finals) == 1 else ('them', 'Their forecasts are')
    return (f'LEFT OUT OF EVERY LIST: {named}. {WHY}, so no list takes {it}. {its} shown as usual, with that home advantage; '
            'nothing to do.')
