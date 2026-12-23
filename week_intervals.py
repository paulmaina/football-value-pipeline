"""The 95% intervals of the weekly reports: whole kickoff weeks are resampled, and none is shown under
MIN_INTERVAL_WEEKS weeks.

A week's picks share their matches, their prices and the state of the models, so a week is the unit, not a pick or a
match. Few weeks resampled give an interval that is far too narrow: on data with no effect at all, a check on three weeks
fired in 10 to 24% of cases (evaluation/trigger_review/report.md, gap 9; Paul, 23 Dec 2026). Every report table that
resamples weeks reads the limit from here. Rules that fire or judge keep their own declared weeks (price_alarm,
one_time_reviews, research_monitoring's review of D_pow2, master_heads_up's bar).
"""
from __future__ import annotations

from typing import Optional, Sequence, Tuple

import numpy as np
import pandas as pd

MIN_INTERVAL_WEEKS = 6
BOOTSTRAP_DRAWS = 2000
SEED = 20261215


def week_interval(values: Sequence[Optional[float]], weeks: Sequence[Optional[str]], draws: int = BOOTSTRAP_DRAWS,
                  seed: int = SEED) -> Tuple[Optional[float], Optional[float]]:
    """95% interval of a mean over picks, resampling whole kickoff weeks (each week's picks together); None with fewer
    than MIN_INTERVAL_WEEKS weeks."""
    data = pd.DataFrame({'value': pd.to_numeric(pd.Series(list(values), dtype=object), errors='coerce'),
                         'week': list(weeks)}).dropna()
    if data.empty:
        return None, None
    per_week = data.groupby('week', sort=True)['value'].agg(['sum', 'count'])
    if len(per_week) < MIN_INTERVAL_WEEKS:
        return None, None
    sums, counts = per_week['sum'].to_numpy(), per_week['count'].to_numpy()
    rng = np.random.default_rng(seed)
    index = rng.integers(0, len(per_week), size=(int(draws), len(per_week)))
    means = sums[index].sum(axis=1) / counts[index].sum(axis=1)
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def week_difference(values: Sequence[Optional[float]], weeks: Sequence[Optional[str]], groups: Sequence[Optional[str]],
                    first: str, second: str, draws: int = BOOTSTRAP_DRAWS, seed: int = SEED) -> dict:
    """mean(second) - mean(first) over picks in the two groups, with a 95% interval resampling whole kickoff weeks of
    both groups together (draws where either group is empty are dropped); no interval under MIN_INTERVAL_WEEKS weeks."""
    data = pd.DataFrame({'value': pd.to_numeric(pd.Series(list(values), dtype=object), errors='coerce'),
                         'week': list(weeks), 'group': list(groups)}).dropna()
    data = data[data['group'].isin([first, second])]
    n = {g: int((data['group'] == g).sum()) for g in (first, second)}
    out = {'first': first, 'second': second, 'n_first': n[first], 'n_second': n[second], 'difference': None,
           'low': None, 'high': None}
    if not n[first] or not n[second]:
        return out
    means = data.groupby('group')['value'].mean()
    out['difference'] = float(means[second] - means[first])
    table = data.pivot_table(index='week', columns='group', values='value', aggfunc=['sum', 'count'], fill_value=0)
    if len(table) < MIN_INTERVAL_WEEKS:
        return out
    s1, s2 = table[('sum', first)].to_numpy(), table[('sum', second)].to_numpy()
    c1, c2 = table[('count', first)].to_numpy(), table[('count', second)].to_numpy()
    index = np.random.default_rng(seed).integers(0, len(table), size=(int(draws), len(table)))
    n1, n2 = c1[index].sum(axis=1), c2[index].sum(axis=1)
    ok = (n1 > 0) & (n2 > 0)
    if not ok.any():
        return out
    diffs = s2[index].sum(axis=1)[ok] / n2[ok] - s1[index].sum(axis=1)[ok] / n1[ok]
    out.update(low=float(np.quantile(diffs, 0.025)), high=float(np.quantile(diffs, 0.975)))
    return out
