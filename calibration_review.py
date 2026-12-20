"""No-loss calibration in the weekly price-edge report (Paul, 20 Dec 2026; docs/plan.md Decisions, "No-loss
calibration check"), report only.

The pipeline's no-loss ratings drive the master's order, the research-fill floor and Lucky_Picks' score. A check of
1,122 graded Asian handicap offers of 4 Nov to 19 Dec 2026 found them about 5 points below the results on the odds
the lists now take and found that, inside the master, neither rating told the picks that lost from the rest;
recalibrating them on earlier weeks fixed the level but changed no pick and no lost bet, so nothing was changed. This
section keeps that check running, mainly to see whether A2 (the research model since 15 Dec 2026) starts to rank picks.

For each list's graded Asian handicap picks (and for every offer of the three lists, one row per match and line, the
latest evaluated), and for each rating:
  * market: the no-loss the master ranks by (ranking_no_loss_probability), else the cagey tier's, else Pinnacle's
    margin-free one, the figure Lucky_Picks scores by;
  * research: the research no-loss probability (research_no_loss_probability, else research_p_no_loss), overall and by
    the research model that priced it (A2, C6S2, other),
the graded picks, the mean predicted no-loss, the no-loss hit rate (won, half won or refunded) with its 95% Wilson
interval, the gap in points, and the ranking: the chance that a pick which avoided a loss was rated above one that lost
(0.5 is no ranking power), with a 95% interval that resamples whole kickoff weeks (from MIN_WEEKS weeks); then the
hit rate by rating band.
A2 CALIBRATION REVIEW DUE shows once A2's research rating has REVIEW_OFFERS graded offers over the three lists.
Nothing reads any of it to decide and nothing switches automatically.
"""
from __future__ import annotations

import math
from typing import Dict, List, Mapping, Optional

import numpy as np
import pandas as pd

KEY = 'calibration_review'
NO_LOSS_STATUSES = ('WON', 'HALF_WON', 'REFUNDED')
GRADED_STATUSES = ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')
BANDS = (0.0, 0.70, 0.75, 0.80, 0.85, 1.0 + 1e-9)
BAND_LABELS = ('under 0.70', '0.70-0.75', '0.75-0.80', '0.80-0.85', '0.85 and over')
MODELS = ('A2', 'C6S2')
REVIEW_OFFERS = 150
RESAMPLES = 1000
MIN_WEEKS = 4
ALL = 'all three lists (one row per match and line)'


def _number(frame: pd.DataFrame, column: str) -> pd.Series:
    if column not in frame:
        return pd.Series(np.nan, index=frame.index, dtype=float)
    return pd.to_numeric(frame[column], errors='coerce')


def market_rating(frame: pd.DataFrame) -> pd.Series:
    """The market no-loss: the master's ranking figure, else the cagey tier's, else Pinnacle's margin-free one."""
    return (_number(frame, 'ranking_no_loss_probability').fillna(_number(frame, 'cagey_no_loss_probability'))
            .fillna(_number(frame, 'pinnacle_no_loss_probability')))


def research_rating(frame: pd.DataFrame) -> pd.Series:
    return _number(frame, 'research_no_loss_probability').fillna(_number(frame, 'research_p_no_loss'))


def research_model(frame: pd.DataFrame) -> pd.Series:
    model = (frame['research_model'] if 'research_model' in frame
             else pd.Series(None, index=frame.index, dtype=object))
    if 'research_no_loss_model' in frame:
        model = model.fillna(frame['research_no_loss_model'])
    return model.map(lambda m: m if m in MODELS else 'other')


def graded_ah(frame: pd.DataFrame) -> pd.DataFrame:
    """`frame`'s graded Asian handicap rows with _no_loss (1/0), _week (kickoff week's Monday, UTC) and both ratings."""
    columns = ['_no_loss', '_week', '_market', '_research', '_model']
    if not len(frame) or 'market' not in frame or 'result_status' not in frame:
        return pd.DataFrame(columns=columns)
    rows = frame.loc[frame['market'].astype(str).str.startswith('Asian Handicap')
                     & frame['result_status'].isin(GRADED_STATUSES)].copy()
    if not len(rows):
        return pd.DataFrame(columns=columns)
    kickoff = pd.to_datetime(rows['kickoff_utc'], utc=True, errors='coerce')
    week = (kickoff - pd.to_timedelta(kickoff.dt.weekday, unit='D')).dt.strftime('%Y-%m-%d')
    return rows.assign(_no_loss=rows['result_status'].isin(NO_LOSS_STATUSES).astype(float), _week=week,
                       _market=market_rating(rows), _research=research_rating(rows), _model=research_model(rows))


def combined(lists: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """Every list's rows, one per match and line (fixture_id, market): the latest evaluated."""
    parts = [f for f in lists.values() if len(f) and {'fixture_id', 'market'} <= set(f.columns)]
    if not parts:
        return pd.DataFrame()
    both = pd.concat(parts, ignore_index=True, sort=False).copy()
    when = pd.to_datetime(both.get('evaluated_at_utc'), utc=True, errors='coerce')
    both = both.assign(_when=when).sort_values('_when', kind='mergesort', na_position='first')
    return both.drop_duplicates(['fixture_id', 'market'], keep='last').drop(columns='_when')


def wilson(hits: float, n: int, z: float = 1.96):
    if n == 0:
        return None, None
    p = hits / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def ranking(rating, outcome) -> Optional[float]:
    """P(a no-loss pick is rated above a pick that lost), ties counted half; None without both outcomes."""
    rating, outcome = np.asarray(rating, float), np.asarray(outcome, float)
    good, bad = int((outcome == 1).sum()), int((outcome == 0).sum())
    if not good or not bad:
        return None
    ranks = pd.Series(rating).rank().to_numpy()
    return float((ranks[outcome == 1].sum() - good * (good + 1) / 2) / (good * bad))


def ranking_interval(rows: pd.DataFrame, column: str, seed: int = 0):
    """95% interval of ranking() resampling whole kickoff weeks; None with fewer than MIN_WEEKS weeks."""
    weeks = sorted(rows['_week'].dropna().unique())
    if len(weeks) < MIN_WEEKS:
        return None, None
    by_week = {w: rows.loc[rows['_week'].eq(w), [column, '_no_loss']].to_numpy() for w in weeks}
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(RESAMPLES):
        sample = np.concatenate([by_week[w] for w in rng.choice(weeks, len(weeks))])
        value = ranking(sample[:, 0], sample[:, 1])
        if value is not None:
            values.append(value)
    if len(values) < RESAMPLES // 2:
        return None, None
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


def block(rows: pd.DataFrame, column: str) -> dict:
    rated = rows.loc[rows[column].notna()]
    n = int(len(rated))
    if not n:
        return {'graded': 0, 'predicted': None, 'hit_rate': None, 'low': None, 'high': None, 'gap_points': None,
                'ranking': None, 'ranking_low': None, 'ranking_high': None}
    hits = float(rated['_no_loss'].sum())
    low, high = wilson(hits, n)
    predicted, rate = float(rated[column].mean()), hits / n
    r_low, r_high = ranking_interval(rated, column)
    return {'graded': n, 'predicted': predicted, 'hit_rate': rate, 'low': low, 'high': high,
            'gap_points': 100 * (rate - predicted), 'ranking': ranking(rated[column], rated['_no_loss']),
            'ranking_low': r_low, 'ranking_high': r_high}


def bands(rows: pd.DataFrame, column: str) -> Dict[str, dict]:
    rated = rows.loc[rows[column].notna()]
    cut = pd.cut(rated[column], BANDS, labels=BAND_LABELS, right=False)
    out = {}
    for label in BAND_LABELS:
        part = rated.loc[cut.eq(label)]
        hits, n = float(part['_no_loss'].sum()), int(len(part))
        low, high = wilson(hits, n)
        out[label] = {'graded': n, 'predicted': float(part[column].mean()) if n else None,
                      'hit_rate': hits / n if n else None, 'low': low, 'high': high}
    return out


def assess(frame: pd.DataFrame) -> dict:
    rows = graded_ah(frame)
    ratings = {'market': block(rows, '_market'), 'research': block(rows, '_research')}
    for model in (*MODELS, 'other'):
        ratings[f'research, {model}'] = block(rows.loc[rows['_model'].eq(model)] if len(rows) else rows, '_research')
    return {'ratings': ratings, 'bands': {'market': bands(rows, '_market'), 'research': bands(rows, '_research')}}


def review(lists: Mapping[str, pd.DataFrame]) -> dict:
    """The section's figures from the graded lists (price_edge_tracking: master, cagey tier, research list)."""
    every = combined(lists)
    out = {ALL: assess(every), **{name: assess(frame) for name, frame in lists.items()}}
    a2 = out[ALL]['ratings']['research, A2']['graded']
    return {'lists': out, 'a2_graded_offers': a2, 'review_offers': REVIEW_OFFERS,
            'a2_review_due': a2 >= REVIEW_OFFERS, 'automatic_production_change': False}


def _pct(value: Optional[float]) -> str:
    return '—' if value is None else f'{100 * value:.1f}%'


def _rating_table(info: Mapping) -> List[str]:
    out = ['| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | '
           'ranking (95% interval) |', '|---|---|---|---|---|---|']
    for name, b in info['ratings'].items():
        if not b['graded']:
            continue
        interval = '' if b['low'] is None else f" ({100 * b['low']:.1f} to {100 * b['high']:.1f})"
        rank = '—' if b['ranking'] is None else f"{b['ranking']:.2f}"
        if b['ranking_low'] is not None:
            rank += f" ({b['ranking_low']:.2f} to {b['ranking_high']:.2f})"
        out.append(f"| {name} | {b['graded']} | {_pct(b['predicted'])} | {_pct(b['hit_rate'])}{interval} | "
                   f"{b['gap_points']:+.1f} | {rank} |")
    return out


def _band_table(info: Mapping) -> List[str]:
    out = ['| rating band | ' + ' | '.join(BAND_LABELS) + ' |', '|---|' + '---|' * len(BAND_LABELS)]
    for name, groups in info['bands'].items():
        cells = [('—' if g['graded'] == 0 else f"{_pct(g['hit_rate'])} of {g['graded']}") for g in groups.values()]
        out.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    return out


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info:
        return []
    out = ['### No-loss calibration (since 20 Dec 2026; report only)', '']
    if info['a2_review_due']:
        out += [f"> **A2 CALIBRATION REVIEW DUE**: {info['a2_graded_offers']} graded offers carry A2's research "
                'no-loss. Look at its ranking below before relying on it (this report changes nothing).', '']
    out += ['How well the no-loss ratings match the results on graded Asian handicap picks. "market" is the '
            'no-loss the master ranks by and Lucky_Picks scores by; "research" the research no-loss, overall and by '
            'the model that priced it. Hit rate: won, half won or refunded. Gap: hit rate minus predicted (positive '
            'means the rating was too low). Ranking: the chance that a pick which avoided a loss was rated above one '
            'that lost; 0.5 means the rating does not tell them apart; its interval resamples whole kickoff weeks, '
            f"from {MIN_WEEKS} weeks. A2's research rating has {info['a2_graded_offers']} graded offers; a review is "
            f"due at {info['review_offers']}.", '']
    for name, part in info['lists'].items():
        out += [f'**{name}**', '', *_rating_table(part), '', *_band_table(part), '']
    return out
