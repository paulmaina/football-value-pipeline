"""Price-pattern screens (Paul, 30 Nov 2026; docs/plan.md, Phase 4e): tags on offers, never filters.

A screen reads the fixture's Pinnacle prices only (home and away win odds, Double Chance 1X odds) and the offer's
terms (market, side, line). It never reads or changes a probability, so nothing here reaches the research model or
the cagey tier. master_cagey_first tags every candidate with them so the replay can report each screen's results.
"""
from __future__ import annotations

import math
from typing import Dict, List, Mapping, Optional

SCREENS = ('ah_1_5', 'balanced', 'home_mid_favourite', 'away_favourite', 'home_strong_favourite',
           'home_or_draw_short')


def _number(value) -> Optional[float]:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) else None


def _within(value, low, high) -> bool:
    return value is not None and low - 1e-9 <= value <= high + 1e-9


def terms(offer: Mapping) -> tuple:
    """(side, line) of an offer: Home win is home -0.5, Away win away -0.5, 1X home +0.5, X2 away +0.5."""
    market = str(offer.get('market') or '')
    fixed = {'Home win': ('home', -.5), 'Away win': ('away', -.5),
             'Double Chance 1X': ('home', .5), 'Double Chance X2': ('away', .5)}
    if market in fixed:
        return fixed[market]
    return offer.get('handicap_side'), _number(offer.get('handicap_line'))


def fixture_prices(rows) -> Dict[str, Optional[float]]:
    """The fixture's Pinnacle Home win, Away win and Double Chance 1X odds from its offer rows, executable or not
    (the first Pinnacle row of each market). Missing prices are None."""
    out: Dict[str, Optional[float]] = {'home': None, 'away': None, 'home_draw': None}
    names = {'Home win': 'home', 'Away win': 'away', 'Double Chance 1X': 'home_draw'}
    for row in rows:
        key = names.get(row.get('market'))
        if key and row.get('bookmaker', 'Pinnacle') == 'Pinnacle':
            price = _number(row.get('offered_decimal_odds'))
            if price is not None and price > 1 and out[key] is None:
                out[key] = price
    return out


def screen_tags(offer: Mapping, prices: Mapping, config: Mapping) -> List[str]:
    """The screens (config 'screens') that tag this offer, in SCREENS order."""
    side, line = terms(offer)
    home, away, home_draw = (_number(prices.get(k)) for k in ('home', 'away', 'home_draw'))
    market = str(offer.get('market') or '')
    tags = []
    s = config['ah_1_5']
    if market.startswith('Asian Handicap ') and line is not None and any(abs(line - v) < 1e-9 for v in s['lines']):
        tags.append('ah_1_5')
    s = config['balanced']
    if _within(home, s['min_odds'], s['max_odds']) and _within(away, s['min_odds'], s['max_odds']):
        tags.append('balanced')
    s = config['home_mid_favourite']
    if _within(home, s['min_home_odds'], s['max_home_odds']) and side == 'home' and line is not None \
            and line + 1e-9 >= s['min_line']:
        tags.append('home_mid_favourite')
    s = config['away_favourite']
    if _within(away, s['min_away_odds'], s['max_away_odds']) and side == 'away' and line is not None \
            and line + 1e-9 >= s['min_line']:
        tags.append('away_favourite')
    s = config['home_strong_favourite']
    if _within(home, s['min_home_odds'], s['max_home_odds']) and side == 'home' and line is not None \
            and abs(line + .5) < 1e-9:
        tags.append('home_strong_favourite')
    s = config['home_or_draw_short']
    if _within(home_draw, s['min_odds'], s['max_odds']) and side == 'home' and line is not None \
            and abs(line - .5) < 1e-9:
        tags.append('home_or_draw_short')
    return tags
