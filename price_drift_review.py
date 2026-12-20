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

Two levels (the PR #353 review, 20 Dec 2026): offer by offer, every skipped line, for auditing the skip; and match by
match, the comparison to judge it by, one observation per fixture in both groups (one_per_match): a skipped match is a
fixture with a skipped offer and no master pick (a match the master still bet on another line is not skipped), counted
once by its skipped offer with the highest no-loss the master ranks by; the master's side is its picks of runs made under
the skip, one per fixture.

The research-gap skip (Paul, 20 Dec 2026; docs/plan.md Decisions, "Research-gap skip and a half-point price-drift skip")
is reviewed the same way and apart (the PR #355 review: each reason on its own): its withdrawn offers (reason
RESEARCH_GAP_REASON) are graded into GAP_GRADED_FILE and shown in their own section (GAP_KEY), beside the master's picks
of runs made under that skip (rows recording RESEARCH_GAP_COLUMN). An offer the drift skip withdrew keeps the drift
reason, so no offer is counted under both.
"""
from __future__ import annotations

from typing import Any, Callable, Iterable, List, Mapping, Optional, Sequence, Tuple

import pandas as pd

import master_reconciliation as mr
from championship_review import figures

KEY = 'price_drift_review'
GRADED_FILE = 'master_drift_skipped_picks.csv'
GAP_KEY = 'research_gap_review'
GAP_GRADED_FILE = 'master_research_gap_skipped_picks.csv'
PREDICTED = ('ranking_no_loss_probability', 'master_no_loss_probability')


def _offer(row: Mapping) -> tuple:
    from performance_tracking import fixture_key
    return fixture_key(row), str(row.get('market') or row.get('market_to_bet') or '')


def frozen_rows(rows: Iterable[Mapping], reason: str = mr.PRICE_DRIFT_REASON) -> List[dict]:
    """The skipped picks from every archived pre-kickoff master row (oldest capture first, as
    price_edge_tracking._new_master_rows gives them): per match and line, the newest run's offer withdrawn by the skip
    (`reason`: the price-drift skip's, or mr.RESEARCH_GAP_REASON for the research-gap skip), unless the master picked
    (SHORTLISTED) that bet on that match in any run."""
    from performance_tracking import utc
    rows = list(rows)
    taken = {_offer(r) for r in rows if r.get('new_master_decision') == 'SHORTLISTED'}
    frozen: dict = {}
    for row in rows:
        if row.get('new_master_reason') != reason:
            continue
        key = _offer(row)
        if key in taken:
            continue
        if key not in frozen or utc(row['snapshot_generated_utc']) > utc(frozen[key]['snapshot_generated_utc']):
            frozen[key] = dict(row)
    return list(frozen.values())


def one_per_match(rows: Sequence[Mapping], key: Callable[[Mapping], Any],
                  chance: Callable[[Mapping], Optional[float]], taken: Iterable[Any] = ()) -> List[Mapping]:
    """One row per fixture (`key`), fixtures in `taken` left out: the row with the highest `chance` (a missing one
    last), then the newest run, then the market, so the choice never depends on row order."""
    taken, best = set(taken), {}
    order = lambda r: (chance(r) is not None, chance(r) or 0.0, str(r.get('snapshot_generated_utc') or ''),
                       str(r.get('market') or r.get('market_to_bet') or ''))
    for row in rows:
        k = key(row)
        if k in taken:
            continue
        if k not in best or order(row) > order(best[k]):
            best[k] = row
    return list(best.values())


def _chance(row: Mapping) -> Optional[float]:
    for column in PREDICTED:
        try:
            value = float(row.get(column))
        except (TypeError, ValueError):
            continue
        if value == value:
            return value
    return None


def _fixture(row: Mapping) -> str:
    from performance_tracking import fixture_key
    return fixture_key(row)


def matches(skipped: pd.DataFrame, master: pd.DataFrame,
            column: str = mr.PRICE_DRIFT_COLUMN) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """The match-level groups: skipped matches (one row per fixture with a skipped offer and no master pick) and the
    master's picks of runs made under the skip (one row per fixture; `column`: the column those runs record)."""
    def frame(rows: List[Mapping], like: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame(rows, columns=like.columns) if rows else like.iloc[0:0]
    kept = under_skip(master, column)
    records = lambda f: f.astype(object).where(f.notna(), None).to_dict('records') if len(f) else []
    picked = {_fixture(r) for r in records(master)}
    return (frame(one_per_match(records(skipped), _fixture, _chance, picked), skipped),
            frame(one_per_match(records(kept), _fixture, _chance), kept))


def under_skip(master: pd.DataFrame, column: str = mr.PRICE_DRIFT_COLUMN) -> pd.DataFrame:
    """The master's graded picks from runs made under the skip (their rows record its limit in `column`)."""
    if not len(master) or column not in master:
        return master.iloc[0:0]
    return master.loc[pd.to_numeric(master[column], errors='coerce').notna()]


def review(skipped: pd.DataFrame, master: pd.DataFrame, column: str = mr.PRICE_DRIFT_COLUMN) -> dict:
    """Skipped picks beside the master's picks of the same period, offer by offer (skipped, master_picks) and match by
    match (skipped_matches, master_matches: one observation per fixture in both): picks, graded, waiting, the no-loss
    hit rate against the no-loss the master ranked by, and the flat-stake return per bet at the recorded Pinnacle
    price. `column`: the column runs made under the skip record (RESEARCH_GAP_COLUMN for the research-gap skip)."""
    kept = under_skip(master, column)
    moves = pd.to_numeric(skipped.get(mr.PRICE_MOVE_COLUMN, pd.Series(dtype=float)), errors='coerce').dropna()
    skipped_matches, master_matches = matches(skipped, master, column)
    out = {}
    for name, frame in (('skipped', skipped), ('master_picks', kept), ('skipped_matches', skipped_matches),
                        ('master_matches', master_matches)):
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


def _table(info: Mapping) -> List[str]:
    return ['| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |',
            '|---|---|---|---|---|---|---|',
            *([_row('match level: skipped matches', info['skipped_matches']),
               _row('match level: master picks', info['master_matches'])] if 'skipped_matches' in info else []),
            _row('offer level: skipped offers', info['skipped']), _row('offer level: master picks', info['master_picks']),
            '']


def gap_lines(summary: Mapping) -> List[str]:
    """The research-gap skip's section of the weekly report (since 20 Dec 2026), apart from the price drift's."""
    info = summary.get(GAP_KEY)
    if not info or not (info['skipped']['picks'] or info['master_picks']['picks']):
        return []
    return ['## Master picks skipped for the research gap (since 20 Dec 2026; report only)', '',
            'Offers the master withdrew because the research view rated the line at least '
            'master_shortlist_config.json research_gap.min_points_above_cagey points safer than the cagey tier while '
            "the cagey tier rated it safer than Pinnacle's margin-free price (Lucky_Picks draws from the master only, "
            'so they are out of it too), one per match and line from the newest run that withdrew it, beside the '
            "master's picks of runs made under this skip. Offers the price-drift skip withdrew are in that section, "
            'never here. Judge the skip by the match-level rows (one observation per fixture in both groups); the '
            'offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by '
            '(gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. '
            'Nothing switches automatically.', '', *_table(info)]


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info or not (info['skipped']['picks'] or info['master_picks']['picks']):
        return []
    return ['## Master picks skipped for price drift (since 19 Dec 2026; report only)', '',
            "Offers the master withdrew because Pinnacle's margin-free chance moved half a point or more (a point or more on "
            "19-20 Dec 2026) against the bet "
            "since its earliest recorded price (master_shortlist_config.json price_drift; Lucky_Picks draws from the "
            'master only, so they are out of it too), one per match and line from the newest run that withdrew it, '
            "beside the master's picks of runs made under the skip. Judge the skip by the match-level rows: one "
            'observation per fixture in both groups (a skipped match has no master pick and counts once, by its '
            'skipped offer with the highest predicted no-loss). The offer-level rows count every skipped line, for '
            'auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the '
            'recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.', '',
            *_table(info)]
