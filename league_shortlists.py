"""Leagues forecast and reported but kept out of the shortlists by their own release gate.

The Championship (14 Dec 2026) is collected, forecast and reported like every league; whether its forecasts may enter
the cagey tier, the value shortlist and the master (and so Lucky_Picks, which draws from the master only) is
`shortlists` in championship_config.json, set by its release gate (scripts/championship_release_gate.py) and changed
afterwards only by Paul ("included" since 14 Dec 2026, his direct release: the config's `release` block). This module turns that switch into the v28 setting `excluded_leagues` (league display names):
price_edge_cagey_shortlist.load_settings reads it, build_shortlist removes those leagues' forecasts before any list is
built, and the run summary records it, so a replay from the summary reproduces the run. Selection, ranking, market
rules (Asian handicap only since 14 Dec 2026) are untouched: an excluded league's rows never reach them.

A summary without the setting (every run before 14 Dec 2026, and every run with the league included) means no league
is excluded, never today's config.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, Mapping, Optional

import pandas as pd

CONFIG = Path(__file__).with_name('championship_config.json')
SETTING = 'excluded_leagues'
CHOICES = ('included', 'excluded')


def configured(path: Optional[Path] = None) -> List[str]:
    """Display names of the leagues the live config keeps out of the shortlists (empty: none)."""
    import league_registry
    data = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    choice = data.get('shortlists')
    if choice not in CHOICES:
        raise ValueError(f"{Path(path or CONFIG).name}: shortlists must be 'included' or 'excluded', not {choice!r}")
    return [league_registry.get(data['league']).name] if choice == 'excluded' else []


def recorded(settings: Mapping) -> List[str]:
    """The run's excluded leagues; missing means none (runs before the setting existed)."""
    leagues = settings.get(SETTING)
    if leagues is None:
        return []
    if not isinstance(leagues, list) or any(not isinstance(x, str) or not x.strip() for x in leagues):
        raise ValueError('excluded_leagues must be a list of nonempty league names')
    return sorted(set(leagues))


def apply(predictions: pd.DataFrame, settings: Mapping) -> pd.DataFrame:
    """The forecasts the lists may read: every row whose league the run does not exclude."""
    leagues = recorded(settings)
    if not leagues or not len(predictions) or 'league' not in predictions:
        return predictions
    return predictions.loc[~predictions['league'].isin(leagues)].reset_index(drop=True)


def count_fixtures(result, every: pd.DataFrame, kept: pd.DataFrame):
    """(shortlist, decisions, summary) with the summary's `n_fixtures` counting every forecast fixture, as the forecast
    CSV does (workflow_checks), and `excluded_league_fixtures` the ones kept out. Unchanged when nothing was removed."""
    removed = len(every) - len(kept)
    if not removed:
        return result
    shortlist, decisions, summary = result
    summary = {**summary, 'n_fixtures': int(len(every)), 'excluded_league_fixtures': int(removed)}
    return shortlist, decisions, summary
