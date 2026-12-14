"""Single source of truth for every supported league and how its history refreshes.

Every league list in the pipeline, refresh jobs, health reports and checks is
derived from REGISTRY. Adding a league means adding one entry here. Every league
uses PER_MARKET_APPROVAL: each of its markets reaches the shortlist only after
passing its own reliability audit, unchanged thresholds included.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import re
from typing import Dict, Optional, Tuple

FOOTBALL_DATA_UK = 'football-data.co.uk'
FOOTBALL_DATA_ORG = 'football-data.org'
EUROPA_RECONCILED = 'europa-reconciled'

# Shortlist approval. PER_MARKET_APPROVAL: no league-level review; a market
# qualifies only on its own passing reliability audit, so a market with no
# reliability report at all is blocked. LEAGUE_APPROVAL (the league itself was
# reviewed) is retired; only archived policies (v24 and older) still treat the
# leagues in ARCHIVED_LEAGUE_APPROVAL as league-reviewed, so captures replay.
LEAGUE_APPROVAL = 'league'
PER_MARKET_APPROVAL = 'per-market'
ARCHIVED_LEAGUE_APPROVAL = ('EPL', 'LaLiga', 'Bundesliga', 'SerieA', 'Ligue1', 'UCL', 'UEL')

# refresh_method -> script that refreshes it and the workflow that schedules it.
REFRESH_METHODS = {
    FOOTBALL_DATA_UK: {'script': 'refresh_training_data.py', 'workflow': 'refresh-training-data.yml',
                       'needs_secret': None},
    EUROPA_RECONCILED: {'script': 'refresh_training_data.py', 'workflow': 'refresh-training-data.yml',
                        'needs_secret': None},
    FOOTBALL_DATA_ORG: {'script': 'refresh_ucl_training.py', 'workflow': 'refresh-ucl-training.yml',
                        'needs_secret': 'FOOTBALL_DATA_API_KEY'},
}


@dataclass(frozen=True)
class League:
    key: str
    name: str
    country: str
    football_data_div: str          # football-data.co.uk division code; '' when another source supplies history
    odds_api_sport_key: str
    football_data_org_code: str
    history_seasons: int            # seasons of history kept in the repository and used for training
    refresh_method: str             # one of REFRESH_METHODS
    shortlist_approval: str         # PER_MARKET_APPROVAL for every league
    bbs_slug: Optional[str] = None
    bbs_display_names: Tuple[str, ...] = ()
    api_football_id: Optional[int] = None
    # FotMob's public league page /leagues/<fotmob_id>/<tab>/<fotmob_slug> (the research collector in
    # fotmob_collector/ reads it; nothing in forecasts, research or shortlists does). fotmob_name is the page's
    # details.name, fotmob_season_format how its seasons are labelled (FOTMOB_SPLIT_YEAR: "2025/2026").
    fotmob_id: Optional[int] = None
    fotmob_slug: Optional[str] = None
    fotmob_name: Optional[str] = None
    fotmob_season_format: Optional[str] = None

    @property
    def domestic(self) -> bool:
        return self.refresh_method == FOOTBALL_DATA_UK

    def cache_globs(self) -> Tuple[str, ...]:
        """Refreshed training files, relative to .football_cache, committed to the repository."""
        if self.refresh_method == FOOTBALL_DATA_UK:
            return (f'????_{self.football_data_div}.csv',)
        if self.refresh_method == FOOTBALL_DATA_ORG:
            return (f'fdorg_history_{self.key}_????.json', f'fdorg_history_{self.key}_????.meta.json')
        return ('europa/training.json', 'europa/sources/*')


FOTMOB_SPLIT_YEAR = 'YYYY/YYYY'  # FotMob season labels for July-June leagues and the UEFA competitions
FOTMOB_SEASON_FORMATS = (FOTMOB_SPLIT_YEAR,)


def _fotmob(fotmob_id: int, slug: str, name: str) -> dict:
    return {'fotmob_id': fotmob_id, 'fotmob_slug': slug, 'fotmob_name': name, 'fotmob_season_format': FOTMOB_SPLIT_YEAR}


# FotMob keys confirmed on 1 Dec 2026 from each league's public fixtures page through the FotMob collector, one
# polite request per league: the page's details.id, details.name and details.seopath, and its seasons
# (allAvailableSeasons 2015/2016 to 2026/2027, all "YYYY/YYYY"). Recorded in docs/plan.md, Decisions.
REGISTRY: Tuple[League, ...] = (
    League('EPL', 'Premier League', 'England', 'E0', 'soccer_epl', 'PL', 6, FOOTBALL_DATA_UK, PER_MARKET_APPROVAL,
           'epl', ('epl', 'premier league', 'english premier league'), 39,
           **_fotmob(47, 'premier-league', 'Premier League')),
    League('LaLiga', 'La Liga', 'Spain', 'SP1', 'soccer_spain_la_liga', 'PD', 6, FOOTBALL_DATA_UK, PER_MARKET_APPROVAL,
           'laliga', ('laliga', 'la liga'), 140, **_fotmob(87, 'laliga', 'LaLiga')),
    League('Bundesliga', 'Bundesliga', 'Germany', 'D1', 'soccer_germany_bundesliga', 'BL1', 6, FOOTBALL_DATA_UK, PER_MARKET_APPROVAL,
           'bundesliga', ('bundesliga',), 78, **_fotmob(54, 'bundesliga', 'Bundesliga')),
    League('SerieA', 'Serie A', 'Italy', 'I1', 'soccer_italy_serie_a', 'SA', 6, FOOTBALL_DATA_UK, PER_MARKET_APPROVAL,
           'serie_a', ('serie_a', 'serie-a', 'seriea', 'serie a'), 135, **_fotmob(55, 'serie', 'Serie A')),
    League('Ligue1', 'Ligue 1', 'France', 'F1', 'soccer_france_ligue_one', 'FL1', 6, FOOTBALL_DATA_UK, PER_MARKET_APPROVAL,
           'ligue1', ('ligue-1', 'ligue1', 'ligue 1'), 61, **_fotmob(53, 'ligue-1', 'Ligue 1')),
    League('UCL', 'UEFA Champions League', 'Europe', '', 'soccer_uefa_champs_league', 'CL', 4, FOOTBALL_DATA_ORG, PER_MARKET_APPROVAL,
           'cl', ('cl', 'ucl', 'uefa champions league', 'champions league'), 2,
           **_fotmob(42, 'champions-league', 'Champions League')),
    League('UEL', 'UEFA Europa League', 'Europe', '', 'soccer_uefa_europa_league', 'EL', 5, EUROPA_RECONCILED, PER_MARKET_APPROVAL,
           **_fotmob(73, 'europa-league', 'Europa League')),
    # Sport keys verified against The Odds API GET /v4/sports on 2026-10-24
    # (docs/audits/2026-10-24-eredivisie-primeira-validation.md).
    League('Eredivisie', 'Eredivisie', 'Netherlands', 'N1', 'soccer_netherlands_eredivisie', 'DED', 6,
           FOOTBALL_DATA_UK, PER_MARKET_APPROVAL, **_fotmob(57, 'eredivisie', 'Eredivisie')),
    League('PrimeiraLiga', 'Primeira Liga', 'Portugal', 'P1', 'soccer_portugal_primeira_liga', 'PPL', 6,
           FOOTBALL_DATA_UK, PER_MARKET_APPROVAL, **_fotmob(61, 'liga-portugal', 'Liga Portugal')),
    # Sport key verified against The Odds API GET /v4/sports on 2026-10-26
    # (docs/audits/2026-10-26-super-lig-validation.md). football-data.org and BBS
    # do not offer this league, so it has no competition code or BBS slug.
    League('SuperLig', 'Super Lig', 'Turkey', 'T1', 'soccer_turkey_super_league', '', 6,
           FOOTBALL_DATA_UK, PER_MARKET_APPROVAL, **_fotmob(71, 'super-lig', 'S\u00fcper Lig')),
    # Championship (England, second tier), added 14 Dec 2026 (docs/championship-onboarding.md). Checked that day:
    # The Odds API GET /v4/sports lists soccer_efl_champ (active); football-data.org lists ELC on this account's
    # plan; Pinnacle's board names it "England - Championship"; FotMob's public fixtures page /leagues/48/fixtures/
    # championship gives details.id 48, name "Championship", seasons 2015/2016 to 2026/2027. No BBS slug and no
    # API-Football id (neither collector is extended to it). Whether it feeds the shortlists is decided by its own
    # release gate (championship_config.json), not here.
    League('Championship', 'Championship', 'England', 'E1', 'soccer_efl_champ', 'ELC', 6,
           FOOTBALL_DATA_UK, PER_MARKET_APPROVAL, **_fotmob(48, 'championship', 'Championship')),
)

LEAGUES: Dict[str, League] = {league.key: league for league in REGISTRY}


def get(key: str) -> League:
    try:
        return LEAGUES[key]
    except KeyError:
        raise KeyError(f'Unknown league {key!r}. Choose from {list(LEAGUES)}') from None


def keys(refresh_method: Optional[str] = None, *, shortlist_approval: Optional[str] = None) -> Tuple[str, ...]:
    return tuple(l.key for l in REGISTRY if refresh_method in (None, l.refresh_method)
                 and shortlist_approval in (None, l.shortlist_approval))


def divisions() -> Dict[str, str]:
    """League key -> football-data.co.uk division, in registry order."""
    return {l.key: l.football_data_div for l in REGISTRY if l.domestic}


def shortlist_names(*, domestic_only: bool = False, shortlist_approval: Optional[str] = None) -> frozenset:
    """Display names of leagues whose markets may be evaluated for the shortlist."""
    return frozenset(l.name for l in REGISTRY if (l.domestic or not domestic_only)
                     and shortlist_approval in (None, l.shortlist_approval))


def archived_league_approved_names() -> frozenset:
    """Display names that archived policies (v24 and older) treat as league-reviewed."""
    return frozenset(LEAGUES[key].name for key in ARCHIVED_LEAGUE_APPROVAL)


def bbs_slugs() -> Dict[str, str]:
    return {l.key: l.bbs_slug for l in REGISTRY if l.bbs_slug}


def bbs_display_names() -> Dict[str, set]:
    return {l.key: set(l.bbs_display_names) for l in REGISTRY if l.bbs_slug}


def api_football_ids() -> Dict[str, int]:
    return {l.key: l.api_football_id for l in REGISTRY if l.api_football_id is not None}


def fotmob_leagues() -> Dict[str, League]:
    """League key -> entry for the leagues with a confirmed FotMob league page, in registry order."""
    return {l.key: l for l in REGISTRY if l.fotmob_id is not None}


def history_seasons(refresh_method: str) -> int:
    """Longest configured history for one refresh method."""
    return max(l.history_seasons for l in REGISTRY if l.refresh_method == refresh_method)


def validate() -> None:
    names, sport_keys, divisions_seen, fotmob_ids = set(), set(), set(), set()
    for l in REGISTRY:
        if l.shortlist_approval != PER_MARKET_APPROVAL:
            raise ValueError(f'{l.key}: shortlist approval must be {PER_MARKET_APPROVAL!r}, not {l.shortlist_approval!r}')
        if l.refresh_method not in REFRESH_METHODS:
            raise ValueError(f'{l.key}: unknown refresh method {l.refresh_method!r}')
        if not 1 <= l.history_seasons <= 10:
            raise ValueError(f'{l.key}: history_seasons must be between 1 and 10')
        if l.domestic != bool(l.football_data_div):
            raise ValueError(f'{l.key}: football-data.co.uk leagues, and only those, need a division code')
        if l.refresh_method == FOOTBALL_DATA_ORG and not l.football_data_org_code:
            raise ValueError(f'{l.key}: football-data.org refresh needs a competition code')
        if not l.odds_api_sport_key.startswith('soccer_'):
            raise ValueError(f'{l.key}: invalid Odds API sport key')
        fotmob = (l.fotmob_id, l.fotmob_slug, l.fotmob_name, l.fotmob_season_format)
        if any(v is not None for v in fotmob) and not all(v is not None for v in fotmob):
            raise ValueError(f'{l.key}: FotMob id, slug, name and season format go together')
        if l.fotmob_id is not None:
            if not (isinstance(l.fotmob_id, int) and l.fotmob_id > 0):
                raise ValueError(f'{l.key}: FotMob id must be a positive integer')
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', l.fotmob_slug):
                raise ValueError(f'{l.key}: invalid FotMob slug {l.fotmob_slug!r}')
            if l.fotmob_season_format not in FOTMOB_SEASON_FORMATS:
                raise ValueError(f'{l.key}: unknown FotMob season format {l.fotmob_season_format!r}')
        for value, seen, label in ((l.name, names, 'name'), (l.odds_api_sport_key, sport_keys, 'sport key'),
                                   (l.football_data_div, divisions_seen, 'division'),
                                   (l.fotmob_id, fotmob_ids, 'FotMob id')):
            if value and value in seen:
                raise ValueError(f'{l.key}: duplicate {label} {value!r}')
            seen.add(value)
    if len(LEAGUES) != len(REGISTRY):
        raise ValueError('Duplicate league key')
    if not set(ARCHIVED_LEAGUE_APPROVAL) <= set(LEAGUES):
        raise ValueError('Archived league approval names an unknown league')


validate()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Print the registry as JSON')
    args = parser.parse_args(argv)
    rows = [{**l.__dict__, 'cache_globs': list(l.cache_globs())} for l in REGISTRY]
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            print(f"{r['key']:<12} {r['name']:<24} {r['football_data_div'] or '-':<4} {r['odds_api_sport_key']:<32} "
                  f"{r['history_seasons']} seasons  {r['refresh_method']:<20} approval={r['shortlist_approval']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
