"""Picks the price-drift skip left out (Paul, 19 Dec 2026; docs/plan.md Decisions, "Safety changes"), report only: a
section of the weekly price-edge report and the performance workbook's skipped picks.

The master withdraws a nomination from either list before selection when its Pinnacle margin-free chance moved against
the bet by at least master_shortlist_config.json price_drift.max_points_against (master_reconciliation.price_drift);
Lucky_Picks draws from the master only since lucky-picks-v9, so the same picks are kept out of it. Every archived run
made under the skip lists those offers in its master file, with new_master_reason PRICE_DRIFT_REASON.

A skipped pick (frozen_rows) is one such offer per match and line: the offer of the newest pre-kickoff run that withdrew
it, unless the master picked that same bet on that match in any run (it is then in the master's graded file already).
They are graded exactly as the master's picks (price_edge_tracking.grade, the same results and prices), so a match
without a verified result stays ungraded and is counted as waiting. Nothing reads any of this to decide; rolling the
skip back is price_drift.max_points_against null.
"""
from __future__ import annotations

from typing import Iterable, List, Mapping

import pandas as pd

import master_reconciliation as mr
from championship_review import figures

KEY = 'price_drift_review'
GRADED_FILE = 'master_drift_skipped_picks.csv'
PREDICTED = ('ranking_no_loss_probability', 'master_no_loss_probability')


def _offer(row: Mapping) -> tuple:
    from performance_tracking import fixture_key
    return fixture_key(row), str(row.get('market') or row.get('market_to_bet') or '')


def frozen_rows(rows: Iterable[Mapping]) -> List[dict]:
    """The skipped picks from every archived pre-kickoff master row (oldest capture first, as
    price_edge_tracking._new_master_rows gives them): per match and line, the newest run's offer withdrawn by the skip,
    unless the master picked (SHORTLISTED) that bet on that match in any run."""
    from performance_tracking import utc
    rows = list(rows)
    taken = {_offer(r) for r in rows if r.get('new_master_decision') == 'SHORTLISTED'}
    frozen: dict = {}
    for row in rows:
        if row.get('new_master_reason') != mr.PRICE_DRIFT_REASON:
            continue
        key = _offer(row)
        if key in taken:
            continue
        if key not in frozen or utc(row['snapshot_generated_utc']) > utc(frozen[key]['snapshot_generated_utc']):
            frozen[key] = dict(row)
    return list(frozen.values())


def under_skip(master: pd.DataFrame) -> pd.DataFrame:
    """The master's graded picks from runs made under the skip (their rows record its limit)."""
    if not len(master) or mr.PRICE_DRIFT_COLUMN not in master:
        return master.iloc[0:0]
    return master.loc[pd.to_numeric(master[mr.PRICE_DRIFT_COLUMN], errors='coerce').notna()]


def review(skipped: pd.DataFrame, master: pd.DataFrame) -> dict:
    """Skipped picks beside the master's picks of the same period: picks, graded, waiting, the no-loss hit rate against
    the no-loss the master ranked by, and the flat-stake return per bet at the recorded Pinnacle price."""
    kept = under_skip(master)
    moves = pd.to_numeric(skipped.get(mr.PRICE_MOVE_COLUMN, pd.Series(dtype=float)), errors='coerce').dropna()
    out = {}
    for name, frame in (('skipped', skipped), ('master_picks', kept)):
        found = figures(frame, PREDICTED)
        out[name] = {'picks': int(len(frame)), **found, 'waiting': int(len(frame)) - found['graded']}
    out['skipped']['mean_move_points'] = float(moves.mean()) if len(moves) else None
    return {**out, 'automatic_production_change': False}


def _rate(v) -> str:
    return '—' if v is None else f'{100 * v:.1f}%'


def _row(label: str, m: Mapping) -> str:
    gap = '—' if m['gap_points'] is None else f"{m['gap_points']:+.1f}"
    ret = '—' if m['return_per_bet'] is None else f"{m['return_per_bet']:+.3f}"
    return (f"| {label} | {m['picks']} | {m['graded']} | {m['waiting']} | {_rate(m['no_loss_rate'])} | "
            f"{_rate(m['predicted_no_loss'])} ({gap}) | {ret} |")


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info or not (info['skipped']['picks'] or info['master_picks']['picks']):
        return []
    return ['## Master picks skipped for price drift (since 19 Dec 2026; report only)', '',
            "Offers the master withdrew because Pinnacle's margin-free chance moved a point or more against the bet "
            "since its earliest recorded price (master_shortlist_config.json price_drift; Lucky_Picks draws from the "
            'master only, so they are out of it too), one per match and line from the newest run that withdrew it, '
            "beside the master's picks of runs made under the skip. Predicted is the no-loss the master ranked by "
            '(gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. '
            'Nothing switches automatically.', '',
            '| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |',
            '|---|---|---|---|---|---|---|',
            _row('skipped for price drift', info['skipped']), _row('master picks', info['master_picks']), '']
