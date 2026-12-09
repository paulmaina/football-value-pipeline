"""Phase 13: master reliability study (Paul, 9 Dec 2026; docs/plan.md Phase 13). Evaluation only: nothing live reads it.

Rule fixed before any outcome: evaluation/master_reliability/rule.md (committed and pushed first).

Part A/B: master rule candidates against today's master B0 (master-new-fill-rule-v4 + market ratio v1) on Phase 11
step 2b's ladder, method (a) (scripts/master_ratio_ladder_backtest.py: real home/away win and main AH quotes, the
live-like ladder main line +/-1 goal and 1X/X2 priced from M at live Pinnacle margins; 15 picks per kickoff day),
with the live views: cagey D_pow2 (D where its power fit fails) and the value list ranked by live C6S2's calibrated
no-loss (C6 with the fallback calibration without fresh FotMob features). A1 / A2 change the fill tier's ranking and
floor, B2 / B3 let each list nominate its top 2 / 3 distinct lines per match and market group.

Part R: whether C6S2 complements the cagey tier on matches its frozen parameters never saw (fit 16 Jan - 30 Jun 2026,
test 1 Jul - 10 Oct 2026, real blends only): R0, a stacked logistic information test, gates R1-R3.

    python scripts/master_reliability.py --stage build --cache CACHE.pkl [--workers N]   # fixtures + C6S2, no outcome
    python scripts/master_reliability.py --stage full --cache CACHE.pkl                  # every figure, report
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pickle
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional, Sequence

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_ratio_backtest as mrb  # noqa: E402
import master_ratio_ladder_backtest as mrbl  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402

OUT = REPO / 'evaluation' / 'master_reliability'
RUN_END = '2026-12-02'  # forward holdout 2's first day: nothing from it is built, trained on or read
FORWARD_2 = pd.Timestamp('2026-12-02')
C6S2_FIT_END = pd.Timestamp('2026-01-16')  # the frozen parameters read matches before this day only
R_FIT = (pd.Timestamp('2026-01-16'), pd.Timestamp('2026-07-01'))
R_TEST = (pd.Timestamp('2026-07-01'), pd.Timestamp('2026-10-11'))
FORWARD_1 = (pd.Timestamp('2026-10-11'), pd.Timestamp('2026-12-02'))
R_LEAGUES = ('EPL', 'LaLiga', 'Bundesliga', 'SerieA', 'Ligue1')  # outside the locked holdout
CAGEY = 'D_pow2'
LOW, HIGH = mrbl.LOW, mrbl.HIGH
GUARD = mrbl.GUARD
TARGET = mrb.TARGET
SAMPLES, SEED = 2000, 136
TOL = 1e-12
FAMILY_LABELS = {'ah_plus': 'AH plus', 'ah_zero_minus': 'AH 0 and minus', 'win': 'home/away win', 'dc': '1X/X2'}
TIERS = ('safe', 'fill', 'risky fill')


# ---------------------------------------------------------------------------
# Build: the backtest fixtures with D_pow2, C6 and live C6S2 (no outcome is computed here)
# ---------------------------------------------------------------------------

def run_config() -> dict:
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    if pd.Timestamp(RUN_END) > pd.Timestamp(cfg['forward_holdout_2']['start']):
        raise ValueError('the study never reaches forward holdout 2')
    return {**cfg, 'end_exclusive': RUN_END}


def build_league(league: str, cache: str, cfg: dict):
    """One league of a locked run (holdout skipped before it is read): master rows with D_pow2 beside D, C's
    research rows (for C6's walk-forward fits and C6S2's blend)."""
    rows: list = []
    out = eh.evaluate_league(league, cache, cfg, False, keep={'C', 'D', 'M', CAGEY}, master_rows=rows,
                             cagey=(CAGEY,))
    research = list(out[6]) if out else []
    if any(r['phase'] == 'holdout' for r in rows) or any(r['identity']['phase'] == 'holdout' for r in research):
        raise ValueError('locked holdout rows reached the build')
    return rows, research


def build(workers=None) -> dict:
    """Fixtures (development, validation, retrospective to the run end), C6 attached, and live C6S2 per fixture:
    blended margins at the frozen w (C6F2xg's rates from the frozen development coefficients) where both teams are
    fresh, else None (C6). Leakage counters beside them."""
    from concurrent.futures import ProcessPoolExecutor
    import fotmob_features as ff
    import fotmob_phase10_candidates as fpc
    import research_fotmob_v2 as rf
    import research_no_loss_live as nll
    import research_no_loss_model as nlm
    cfg = run_config()
    end = pd.Timestamp(cfg['end_exclusive'])
    cache = REPO / '.football_cache'
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(build_league, list(cfg['leagues']), [str(cache)] * len(cfg['leagues']),
                              [cfg] * len(cfg['leagues'])))
    fixtures = [f for rows, _ in parts for f in rows]
    research = [r for _, rs in parts for r in rs]
    if any(f['phase'] not in eh.MASTER_PERIODS for f in fixtures):
        raise ValueError('a fixture outside development, validation and retrospective reached the build')
    eh.master_attach_c6(fixtures, research, cfg)
    freeze = nll.parameters()  # sha256-checked: the released file
    fit, w = freeze['C6F2xg_fit'], float(freeze[nll.LIVE]['w'])
    research, low, windows = eh.c6_walk_forward(research, cfg, end)
    base = fpc.locked_european(eh.fotmob_feature_builder(cfg, cache, end, False), cfg)
    recorder = fpc.Recorder(ff.FotmobFeaturesV2(base))
    values = rf.research_values(research, recorder, base.store)
    s = rf.spec(['xg'])
    features = rf.candidate_features(values, s)
    c6s2, checks = {}, Counter()
    by_key = {f['fixture_key']: f for f in fixtures}
    for window in windows:
        for i in window['scored']:
            r = research[i]
            key = r['identity']['fixture_key']
            if key not in by_key:
                continue
            fresh = features[i] is not None
            row = {'rates': [float(x) for x in r['goal_rates']], 'low': low[i], 'slope': window['slope'],
                   'fresh': fresh,
                   'xg_rates': (nlm.frozen_xg_rates(r['goal_rates'], features[i], fit, s) if fresh
                                else [float(x) for x in r['goal_rates']])}
            own = nlm.margins_of(nlm.blended_matrix({**row, 'fresh': False}, w))
            attached = by_key[key].get('C6')
            same = attached is not None and own[0] == list(attached[0]) and np.allclose(own[1], attached[1],
                                                                                         atol=1e-9, rtol=0)
            checks['c6_grid_reproduced' if same else 'c6_grid_differs'] += 1
            c6s2[key] = {'fresh': fresh, 'margins': nlm.margins_of(nlm.blended_matrix(row, w)) if fresh else None}
            checks['blend' if fresh else 'c6_fallback'] += 1
    store = base.store
    leakage = {
        'holdout_fixtures_built': sum(f['phase'] == 'holdout' for f in fixtures),
        'fixtures_on_or_after_2026_12_02': sum(pd.Timestamp(f['date']) >= FORWARD_2 for f in fixtures),
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= end for r in research),
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'stored_domestic_holdout_matches': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                               for m in store.matches),
        'stored_european_holdout_matches': sum(fpc.in_european_holdout(m, cfg) for m in store.matches),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= pd.Timestamp(end, tz='UTC') for m in store.matches),
        'frozen_parameters_not_released_file': int(hashlib.sha256(nll.PARAMETERS.read_bytes()).hexdigest()
                                                   != nll.PARAMETERS_SHA256),
    }
    return {'fixtures': fixtures, 'c6s2': c6s2, 'checks': dict(checks), 'leakage': leakage,
            'source_commit': eh.git_commit(), 'run_end': RUN_END}


# ---------------------------------------------------------------------------
# Offers, views and nominations (top-k distinct lines per list, match and market group)
# ---------------------------------------------------------------------------

def line_key(offer: Mapping) -> tuple:
    """Offers that settle identically share a line: (side, line). Home win = AH home -0.5, 1X = AH home +0.5, X2 = AH
    away +0.5, Away win = AH away -0.5."""
    return (offer['side'], round(float(offer['line']) * 4))


def top_distinct(ranked: Sequence[tuple], k: int) -> List[tuple]:
    """The first k entries of `ranked` ((key, offer), best first) with distinct lines."""
    out, seen = [], set()
    for key, offer in ranked:
        line = line_key(offer)
        if line in seen:
            continue
        seen.add(line)
        out.append((key, offer))
        if len(out) == k:
            break
    return out


def no_loss_of(mass) -> float:
    return float(mass[0] + mass[1] + mass[2])


def fixture_rows(fixture: Mapping, view: Mapping, rcfg: Mapping, rule: Mapping, groups: Mapping,
                 k: int = 3) -> List[dict]:
    """Every offer either list nominates within its top k distinct lines per market group, classified by today's
    master rule (mr.classify) with the live views, and each list's nomination place (None: not nominated).

    `view`: {'fresh': bool, 'margins': C6S2's blended margins or None}. The cagey view is D_pow2, D where its power
    fit failed. The value list ranks by C6S2's calibrated no-loss (blend group with fresh features, else C6's
    distribution with the fallback group), then expected return, positive-return chance and odds (rule
    local-research-no-loss-120-200-v1); Double Chance 12 is never nominated by either list."""
    import cagey_sharpen as cs
    from ah_close_backtest import settle
    cagey_margins = fixture.get(CAGEY) or fixture['D']
    fresh = bool(view.get('fresh')) and view.get('margins') is not None
    research_margins = view['margins'] if fresh else fixture.get('C6')
    group = 'blend' if fresh else 'c6_fallback'
    offers = []
    for o in mrbl.ladder_offers(fixture, rule):
        if not LOW < o['price'] <= HIGH or o['market'] == 'Double Chance 12':
            continue
        family = nlc.family(o['market'], o['line'])
        research = eh._mass(research_margins, o['side'], o['line']) if research_margins is not None else None
        cagey = eh._mass(cagey_margins, o['side'], o['line'])
        reference = (np.array([o['binary'], 0., 0., 0., 1 - o['binary']]) if o['binary'] is not None
                     else eh._mass(fixture['M'], o['side'], o['line']))
        won, lost = settle(fixture['margin'] if o['side'] == 'home' else -fixture['margin'], o['line'])
        r = mr.scored(research, o['price'], 0.) if research is not None else None
        c, m = mr.scored(cagey, o['price'], 0.), mr.scored(reference, o['price'], 0.)
        calibrated = (float(nlc.apply_c6s(np.array([min(max(no_loss_of(research), 1e-12), 1 - 1e-12)]),
                                          np.array([family]), np.array([fresh]), groups)[0])
                      if research is not None else None)
        offers.append({**o, 'family': family, 'research': research, 'cagey': cagey, 'reference': reference,
                       'r': r, 'c': c, 'm': m, 'research_no_loss_view': calibrated,
                       'kind': cs.offer_line_type(o['market'], o['line']),
                       'return': float(won * (o['price'] - 1) - lost)})
    value, cagey_list = {}, {}
    for o in offers:
        if o['r'] is not None:
            value.setdefault(mrbl.value_group(o), []).append(
                ((-o['research_no_loss_view'], -o['r']['expected_return'], -o['r']['profit'], -o['price']), o))
        guard = 1 / o['binary'] if o['binary'] is not None else o['c']['fair_odds']
        if o['price'] > GUARD * guard:
            continue
        cagey_list.setdefault(mrbl.cagey_group(o), []).append(
            ((-o['c']['no_loss'], -o['c']['expected_return'], -o['price']), o))
    places: Dict[int, dict] = {}
    for name, lists in (('value', value), ('cagey', cagey_list)):
        for entries in lists.values():
            for place, (_, o) in enumerate(top_distinct(sorted(entries, key=lambda e: e[0]), k), start=1):
                places.setdefault(id(o), {})[name] = place
    rows = []
    for o in offers:
        if id(o) not in places:
            continue
        p = places[id(o)]
        row = {key: fixture[key] for key in ('phase', 'week', 'league', 'fixture_key', 'market_book', 'home_team',
                                             'away_team')}
        row.update(day=str(pd.Timestamp(fixture['date']).date()), kickoff_utc=fixture['date'], market=o['market'],
                   handicap_side=o['side'], handicap_line=o['line'], offered_decimal_odds=o['price'],
                   price_kind=o['price_kind'], family=o['family'], **{'return': o['return']},
                   observed_no_loss=float(o['return'] >= -TOL), won=float(o['return'] > TOL),
                   value_place=p.get('value'), cagey_place=p.get('cagey'), research_group=group,
                   cagey_source=CAGEY if fixture.get(CAGEY) else 'D',
                   c6s2_no_loss=o['research_no_loss_view'] if fresh else None,
                   value_no_loss=o['research_no_loss_view'])
        arguments = (o['research'], o['cagey'], o['price'], 0., o['m']['no_loss'], o['m']['fair_odds'])
        row.update(mr.classify(*arguments, european=False, config=rcfg, pinnacle_profit=mr.profit_chance(o['reference']),
                               cagey_sharpened=None, use_sharpened=False, line_kind=o['kind'],
                               research_no_loss=o['research_no_loss_view'] if fresh else None))
        rows.append(row)
    return rows


def _rows_chunk(args):
    fixtures, views, rule, groups = args
    rcfg = mr.load_config()
    return [r for f in fixtures for r in fixture_rows(f, views.get(f['fixture_key'], {}), rcfg, rule, groups)]


def all_rows(data: Mapping, workers=None) -> pd.DataFrame:
    """Every nominated offer (top 3 places per list) of every fixture, classified."""
    from concurrent.futures import ProcessPoolExecutor
    import research_no_loss_live as nll
    cfg = run_config()
    rule = mrbl.events_rule(cfg)
    groups = nll.parameters()[nll.LIVE]['groups']
    fixtures = sorted(data['fixtures'], key=lambda f: (f['date'], f['fixture_key']))
    chunks = [fixtures[i::64] for i in range(64)]
    views = data['c6s2']
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_rows_chunk, [(c, {f['fixture_key']: views.get(f['fixture_key'], {}) for f in c},
                                             rule, groups) for c in chunks]))
    frame = pd.DataFrame([r for part in parts for r in part])
    return frame.sort_values(['kickoff_utc', 'fixture_key', 'market']).reset_index(drop=True)


def pool_rows(frame: pd.DataFrame, k: int) -> pd.DataFrame:
    """The offers nominated within the top k places of either list."""
    keep = frame.value_place.fillna(99).le(k) | frame.cagey_place.fillna(99).le(k)
    return frame.loc[keep]


# ---------------------------------------------------------------------------
# Selection: one parametrised copy of master_reconciliation.select_ratio
# ---------------------------------------------------------------------------

def _num(v) -> Optional[float]:
    return mr._number(v)


def band(p: Optional[float]) -> float:
    """2.5-point band from 0, best first (R2's tie-break)."""
    return -math.floor(100 * p / 2.5 + 1e-9) if p is not None else math.inf


def select_ratio(rows: List[dict], rule: Mapping, *, safe_key: Callable = mr._tie_key, fill_key: Callable = mr._fill_key,
                 risky_key: Callable = mr._fill_key, fill_floor: float = 0.5,
                 fill_ok: Optional[Callable] = None) -> List[dict]:
    """master_reconciliation.select_ratio with the step keys, the fill floor and an extra step 2 condition as
    parameters (every other line as today). Defaults reproduce today's selection exactly. Writes sel_rank, sel_tier,
    sel_step, sel_decision, sel_slot, sel_cross on each row."""
    slots = mr.ratio_slots(rule)
    cross_tiers = set(rule['cross_fill_tiers'])
    names = {1: 'safe', 2: 'fill', 3: 'risky fill'}
    for row in rows:
        row.update(sel_rank=None, sel_tier=None, sel_step=None, sel_decision=None, sel_slot=None, sel_cross=None,
                   _group=mr.ratio_group(row))
    candidates = []
    for g in mr.RATIO_GROUPS:
        mine = [r for r in rows if r['_group'] == g]
        first = mr._best_per_match(mine, '_match', safe_key, lambda r: r['new_master_group'] in mr.RANKED)
        taken = set(first)
        has_view = lambda r: (r['_match'] not in taken and _num(r.get('ranking_no_loss_probability')) is not None
                              and _num(r.get('ranking_profit_probability')) is not None)
        second = mr._best_per_match(mine, '_match', fill_key, lambda r: has_view(r) and _num(
            r.get('ranking_no_loss_probability')) + mr.TOLERANCE >= fill_floor and (fill_ok is None or fill_ok(r)))
        taken |= set(second)
        third = mr._best_per_match(mine, '_match', risky_key, has_view)
        for number, best, key in ((1, first, safe_key), (2, second, fill_key), (3, third, risky_key)):
            for row in best.values():
                row['sel_step'] = number
                candidates.append((number, key(row), row))
    candidates.sort(key=lambda c: (c[0], c[1]))
    filled, used, picked = dict.fromkeys(mr.RATIO_GROUPS, 0), set(), {}
    for number, _, row in candidates:
        g = row['_group']
        if row['_match'] not in used and filled[g] < slots[g]:
            filled[g] += 1
            used.add(row['_match'])
            picked[id(row)] = (g, False)
    for g in mr.RATIO_GROUPS:
        for number, _, row in candidates:
            if filled[g] >= slots[g]:
                break
            if row['_group'] != g and row['_match'] not in used and names[number] in cross_tiers:
                filled[g] += 1
                used.add(row['_match'])
                picked[id(row)] = (g, True)
    position = 0
    for number, _, row in candidates:
        if id(row) in picked:
            position += 1
            slot, cross = picked[id(row)]
            row.update(sel_rank=position, sel_tier=names[number], sel_decision='SHORTLISTED', sel_slot=slot,
                       sel_cross=cross)
    for row in rows:
        row.pop('_group', None)
    return rows


def records(part: pd.DataFrame) -> List[dict]:
    rows = part.astype(object).where(part.notna(), None).to_dict('records')
    for r in rows:
        r.update(_match=r['fixture_key'], new_master_nominated=True, new_master_executable=True)
    return rows


def identity_check(frame: pd.DataFrame, rule: Mapping) -> dict:
    """The parametrised copy with B0's parameters against master_reconciliation.select_ratio, pool by pool."""
    mismatched = pools = 0
    floor = float(mr.load_config()['fill']['step_2_min_no_loss'])
    for _, part in pool_rows(frame, 1).groupby(['phase', 'day'], sort=True):
        mine, theirs = records(part), records(part)
        select_ratio(mine, rule, fill_floor=floor)
        mr.select_ratio(theirs, rule, fill_min_no_loss=floor)
        pools += 1
        mismatched += sum((a['sel_decision'] == 'SHORTLISTED') != (b['new_master_decision'] == 'SHORTLISTED')
                          or (a['sel_rank'] or 0) != (b['new_master_rank'] or 0) for a, b in zip(mine, theirs))
    if mismatched:
        raise ValueError(f'the parametrised selection differs from master_reconciliation.select_ratio on {mismatched} '
                         'rows')
    return {'pools': pools, 'rows_differing': mismatched}


def _no_loss_key(row):
    """A1's fill key: market (cagey) no-loss, then today's ties (higher odds, kickoff, ...)."""
    return mr._tie_key(row)


AB = {  # name: (nomination places, selection parameters)
    'B0': (1, {}),
    'A1': (1, {'fill_key': _no_loss_key}),
    'A2': (1, {'fill_key': _no_loss_key, 'fill_floor': 0.60}),
    'B2': (2, {}),
    'B3': (3, {}),
    'A1B2': (2, {'fill_key': _no_loss_key}),
    'A1B3': (3, {'fill_key': _no_loss_key}),
}
AB_ORDER = ('A1', 'A2', 'B2', 'B3', 'A1B2', 'A1B3')


def picks_of(frame: pd.DataFrame, k: int, params: Mapping, rule: Mapping, transform: Optional[Callable] = None,
             pools=('phase', 'day')) -> pd.DataFrame:
    """The candidate's picks per pool (phase and kickoff day)."""
    out = []
    for _, part in pool_rows(frame, k).groupby(list(pools), sort=True):
        rows = records(part)
        if transform is not None:
            rows = [transform(r) for r in rows]
        select_ratio(rows, rule, **params)
        out += [r for r in rows if r['sel_decision'] == 'SHORTLISTED']
    picks = pd.DataFrame(out)
    if len(picks):
        picks['source'] = np.where(picks.value_place.fillna(99).le(k) & picks.cagey_place.fillna(99).le(k), 'both',
                                   np.where(picks.value_place.fillna(99).le(k), 'value only', 'cagey only'))
    return picks


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def _weekly(picks: pd.DataFrame, weeks: Sequence[str]) -> np.ndarray:
    """Per week: picks, no-loss, return, wins (rows aligned with `weeks`)."""
    if not len(picks):
        return np.zeros((len(weeks), 4))
    g = picks.groupby('week').agg(n=('return', 'size'), nl=('observed_no_loss', 'sum'), ret=('return', 'sum'),
                                  won=('won', 'sum'))
    return g.reindex(list(weeks), fill_value=0)[['n', 'nl', 'ret', 'won']].to_numpy(float)


def _draws(weeks: int) -> np.ndarray:
    rng = np.random.default_rng(SEED)
    return rng.integers(0, weeks, size=(SAMPLES, weeks))


def _interval(values: np.ndarray) -> Optional[dict]:
    values = values[np.isfinite(values)]
    if not len(values):
        return None
    return {'low': float(np.percentile(values, 2.5)), 'high': float(np.percentile(values, 97.5))}


def rates(picks: pd.DataFrame, weeks: Sequence[str]) -> dict:
    """No-loss rate, return per bet and win rate with week-resampled intervals."""
    w = _weekly(picks, weeks)
    if not len(weeks) or w[:, 0].sum() == 0:
        return {'picks': 0}
    idx = _draws(len(weeks))
    s = w[idx].sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        boot = {'no_loss_rate': s[:, 1] / s[:, 0], 'return_per_bet': s[:, 2] / s[:, 0], 'win_rate': s[:, 3] / s[:, 0]}
    total = w.sum(axis=0)
    point = {'no_loss_rate': total[1] / total[0], 'return_per_bet': total[2] / total[0], 'win_rate': total[3] / total[0]}
    return {'picks': int(total[0]), **{k: {'value': float(v), **(_interval(boot[k]) or {})} for k, v in point.items()}}


def paired(a: pd.DataFrame, b: pd.DataFrame, weeks: Sequence[str]) -> dict:
    """a minus b on the same resampled weeks: no-loss rate, return per bet, win rate (points of a rate)."""
    wa, wb = _weekly(a, weeks), _weekly(b, weeks)
    if not len(weeks) or wa[:, 0].sum() == 0 or wb[:, 0].sum() == 0:
        return {}
    idx = _draws(len(weeks))
    sa, sb = wa[idx].sum(axis=1), wb[idx].sum(axis=1)
    ta, tb = wa.sum(axis=0), wb.sum(axis=0)
    out = {}
    for name, col in (('no_loss_rate', 1), ('return_per_bet', 2), ('win_rate', 3)):
        with np.errstate(invalid='ignore', divide='ignore'):
            boot = sa[:, col] / sa[:, 0] - sb[:, col] / sb[:, 0]
        out[name] = {'value': float(ta[col] / ta[0] - tb[col] / tb[0]), **(_interval(boot) or {})}
    return out


def gaps(picks: pd.DataFrame, by: Optional[str], predicted: str = 'ranking_no_loss_probability') -> dict:
    """Observed minus predicted no-loss (points of a rate), overall or by a column."""
    def one(p):
        p = p[p[predicted].notna()]
        if not len(p):
            return {'picks': 0}
        obs, pred = float(p.observed_no_loss.mean()), float(p[predicted].astype(float).mean())
        return {'picks': int(len(p)), 'observed': obs, 'predicted': pred, 'observed_minus_predicted': obs - pred}
    if not len(picks):
        return {}
    if by is None:
        return one(picks)
    return {str(k): one(g) for k, g in picks.groupby(by)}


def candidate_figures(picks: pd.DataFrame, base: pd.DataFrame, weeks: Sequence[str], days: Sequence[str],
                      predicted: str = 'ranking_no_loss_probability', k: int = 1) -> dict:
    per_day = picks.groupby('day').size().reindex(list(days), fill_value=0) if len(picks) else \
        pd.Series(0, index=list(days))
    out = {'picks': int(len(picks)), 'days': len(days), 'weeks': len(weeks), **rates(picks, weeks),
           'mean_odds': float(picks.offered_decimal_odds.mean()) if len(picks) else None,
           'days_all_15': int((per_day >= TARGET).sum()),
           'share_days_all_15': float((per_day >= TARGET).mean()) if len(days) else None,
           'priced_from_m': float(picks.price_kind.eq(mrbl.FROM_M).mean()) if len(picks) else None,
           'observed_minus_predicted': {'overall': gaps(picks, None, predicted), 'by_tier': gaps(picks, 'sel_tier', predicted),
                                        'by_family': gaps(picks, 'family', predicted)},
           'contribution': {s: gaps(picks[picks.source.eq(s)], None, predicted) for s in ('value only', 'cagey only', 'both')}
           if len(picks) else {},
           'tiers': {t: int(picks.sel_tier.eq(t).sum()) for t in TIERS} if len(picks) else {},
           'by_family_picks': {f: int(picks.family.eq(f).sum()) for f in nlc.FAMILIES} if len(picks) else {},
           'cagey_fallback_to_D': float(picks.cagey_source.eq('D').mean()) if len(picks) else None}
    if base is not None:
        kb = set(zip(base.day, base.fixture_key, base.market)) if len(base) else set()
        ka = set(zip(picks.day, picks.fixture_key, picks.market)) if len(picks) else set()
        out['minus_B0'] = paired(picks, base, weeks)
        out['picks_changed'] = {'added': len(ka - kb), 'removed': len(kb - ka)}
    if k > 1 and len(picks):
        extra = picks[~(picks.value_place.fillna(99).le(1) | picks.cagey_place.fillna(99).le(1))]
        place = lambda r: ', '.join(f'{n} place {int(p)}' for n, p in (('value', r.value_place), ('cagey', r.cagey_place))
                                    if p is not None and not (isinstance(p, float) and np.isnan(p)) and p <= k)
        out['extra_picks'] = {'picks': int(len(extra)),
                              'by_place': dict(Counter(place(r) for r in extra.itertuples())) if len(extra) else {},
                              **({'observed_minus_predicted': gaps(extra, None, predicted)} if len(extra) else {})}
    return out


def ab_verdict(dev: Mapping, val: Mapping, b0_dev: Mapping, b0_val: Mapping) -> dict:
    d, v = dev.get('minus_B0', {}), val.get('minus_B0', {})
    checks = {
        '1_development_no_loss_gain_interval_above_zero': bool(d.get('no_loss_rate', {}).get('low', -1) > 0),
        '2_validation_no_loss_gain_above_zero': bool(v.get('no_loss_rate', {}).get('value', -1) > 0),
        '3_return_difference_not_below_minus_0.5_points': bool(d.get('return_per_bet', {}).get('value', -1) >= -0.005
                                                               and v.get('return_per_bet', {}).get('value', -1) >= -0.005),
        '4_mean_odds_at_least_1.25': bool((dev.get('mean_odds') or 0) >= 1.25 and (val.get('mean_odds') or 0) >= 1.25),
        '5_all_15_share_within_5_points_of_B0': bool(
            (dev.get('share_days_all_15') or 0) >= (b0_dev.get('share_days_all_15') or 0) - 0.05
            and (val.get('share_days_all_15') or 0) >= (b0_val.get('share_days_all_15') or 0) - 0.05)}
    return {'checks': checks, 'qualifies': all(checks.values())}


def choose(verdicts: Mapping, gains: Mapping, order: Sequence[str]) -> Optional[str]:
    """The largest gain among qualifiers; gains equal to 0.1 point tie and go to the earlier name in `order`."""
    qualified = [n for n in order if verdicts[n]['qualifies']]
    if not qualified:
        return None
    best = max(round(100 * gains[n], 1) for n in qualified)
    return next(n for n in qualified if round(100 * gains[n], 1) == best)


def period_parts(frame: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    return {p: frame[frame.phase.eq(p)] for p in eh.MASTER_PERIODS}


def part_ab(frame: pd.DataFrame, fixtures: List[Mapping], rule: Mapping) -> dict:
    days = {p: sorted({str(pd.Timestamp(f['date']).date()) for f in fixtures if f['phase'] == p})
            for p in eh.MASTER_PERIODS}
    weeks = {p: sorted({str(f['week']) for f in fixtures if f['phase'] == p}) for p in eh.MASTER_PERIODS}
    picks = {name: picks_of(frame, k, params, rule) for name, (k, params) in AB.items()}
    out = {'periods': {}}
    for period in eh.MASTER_PERIODS:
        base = picks['B0'][picks['B0'].phase.eq(period)]
        entry = {'days': len(days[period]), 'weeks': len(weeks[period])}
        for name, (k, _) in AB.items():
            mine = picks[name][picks[name].phase.eq(period)]
            entry[name] = candidate_figures(mine, None if name == 'B0' else base, weeks[period], days[period], k=k)
        out['periods'][period] = entry
    dev, val = out['periods']['development'], out['periods']['validation']
    verdicts = {n: ab_verdict(dev[n], val[n], dev['B0'], val['B0']) for n in AB_ORDER}
    gains = {n: dev[n]['minus_B0'].get('no_loss_rate', {}).get('value', float('-inf')) for n in AB_ORDER}
    out['verdicts'] = verdicts
    out['chosen'] = choose(verdicts, gains, AB_ORDER)
    out['_picks'] = picks
    return out


# ---------------------------------------------------------------------------
# Part R
# ---------------------------------------------------------------------------

def _logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def design(events: pd.DataFrame, research: str = 'shared') -> np.ndarray:
    """Columns: a_f (4), b_f * logit(cagey) (4), then c * logit(C6S2) shared (1) or per family (4); none for 'none'."""
    fam = np.stack([events.family.eq(f).to_numpy(float) for f in nlc.FAMILIES], axis=1)
    lc, lr = _logit(events.p_cagey)[:, None], _logit(events.p_c6s2)[:, None]
    cols = [fam, fam * lc]
    if research == 'shared':
        cols.append(lr)
    elif research == 'family':
        cols.append(fam * lr)
    return np.hstack(cols)


def logistic(X: np.ndarray, y: np.ndarray, start: Optional[np.ndarray] = None, iterations: int = 50) -> np.ndarray:
    """Maximum likelihood by Newton's method (a tiny ridge keeps an empty family's columns at zero)."""
    beta = np.zeros(X.shape[1]) if start is None else start.copy()
    for _ in range(iterations):
        eta = np.clip(X @ beta, -30, 30)
        p = 1 / (1 + np.exp(-eta))
        grad = X.T @ (y - p) - 1e-8 * beta
        hess = (X * (p * (1 - p))[:, None]).T @ X + 1e-8 * np.eye(X.shape[1])
        step = np.linalg.solve(hess, grad)
        beta = beta + step
        if np.max(np.abs(step)) < 1e-10:
            break
    return beta


def predict(X: np.ndarray, beta: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(X @ beta, -30, 30)))


def log_loss(p, y) -> np.ndarray:
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def week_boot_fit(events: pd.DataFrame, research: str) -> np.ndarray:
    """Fit-window coefficients refitted on whole resampled weeks (2,000 samples)."""
    weeks = sorted(events.week.unique())
    index = {w: np.flatnonzero(events.week.to_numpy() == w) for w in weeks}
    X, y = design(events, research), events.y.to_numpy(float)
    beta0 = logistic(X, y)
    out = []
    for draw in _draws(len(weeks)):
        rows = np.concatenate([index[weeks[i]] for i in draw])
        out.append(logistic(X[rows], y[rows], beta0, iterations=25))
    return np.array(out)


def week_gain(test: pd.DataFrame, a: np.ndarray, b: np.ndarray) -> dict:
    """Mean log loss per event, a minus b (positive: b better), whole test weeks resampled."""
    y = test.y.to_numpy(float)
    diff = log_loss(a, y) - log_loss(b, y)
    weeks = sorted(test.week.unique())
    sums = pd.DataFrame({'w': test.week.to_numpy(), 'd': diff}).groupby('w').d.agg(['sum', 'size']).reindex(weeks)
    s, n = sums['sum'].to_numpy(), sums['size'].to_numpy(float)
    idx = _draws(len(weeks))
    boot = s[idx].sum(axis=1) / n[idx].sum(axis=1)
    return {'value': float(diff.mean()), **(_interval(boot) or {}), 'events': int(len(test)), 'weeks': len(weeks)}


def r_events(rows: pd.DataFrame) -> pd.DataFrame:
    """R's events: B0's nominated offers on fixtures with a real C6S2 blend, with both views' no-loss and the outcome."""
    e = pool_rows(rows, 1)
    e = e[e.research_group.eq('blend') & e.c6s2_no_loss.notna() & e.cagey_no_loss_probability.notna()].copy()
    e['p_cagey'] = e.cagey_no_loss_probability.astype(float)
    e['p_c6s2'] = e.c6s2_no_loss.astype(float)
    e['y'] = e.observed_no_loss.astype(float)
    e['kickoff'] = pd.to_datetime(e.kickoff_utc)
    return e


def in_window(frame: pd.DataFrame, window, leagues=R_LEAGUES) -> pd.DataFrame:
    k = pd.to_datetime(frame.kickoff_utc)
    mask = (k >= window[0]) & (k < window[1])
    if leagues is not None:
        mask &= frame.league.isin(leagues)
    return frame[mask]


def disagreement(frame: pd.DataFrame, gap: float = 0.05) -> dict:
    """Groups by C6S2 minus cagey no-loss: C6S2 higher by 5+, cagey higher by 5+, within 5; observed rate and each
    view's mean."""
    if not len(frame):
        return {}
    d = frame.p_c6s2.astype(float) - frame.p_cagey.astype(float)
    out = {}
    for name, mask in (('C6S2 higher by 5+', d >= gap), ('cagey higher by 5+', d <= -gap),
                       ('within 5', d.abs() < gap)):
        g = frame[mask]
        out[name] = ({'events': int(len(g)), 'share': float(len(g) / len(frame)), 'observed': float(g.y.mean()),
                      'cagey': float(g.p_cagey.mean()), 'c6s2': float(g.p_c6s2.mean())} if len(g) else {'events': 0})
    return out


def r0(fit: pd.DataFrame, test: pd.DataFrame) -> dict:
    yf = fit.y.to_numpy(float)
    beta = {m: logistic(design(fit, m), yf) for m in ('shared', 'family', 'none')}
    boot = week_boot_fit(fit, 'shared')
    c_boot = boot[:, -1]
    fam_boot = week_boot_fit(fit, 'family')
    c = float(beta['shared'][-1])
    p = {'cagey': test.p_cagey.to_numpy(float), 'stacked': predict(design(test, 'shared'), beta['shared']),
         'recalibrated': predict(design(test, 'none'), beta['none'])}
    gain = week_gain(test, p['cagey'], p['stacked'])
    passes = bool((_interval(c_boot) or {}).get('low', -1) > 0 and gain['value'] > 0)
    return {
        'fit_events': int(len(fit)), 'fit_fixtures': int(fit.fixture_key.nunique()), 'fit_weeks': int(fit.week.nunique()),
        'test_events': int(len(test)), 'test_fixtures': int(test.fixture_key.nunique()),
        'test_weeks': int(test.week.nunique()),
        'c': {'value': c, **(_interval(c_boot) or {})},
        'coefficients': {f: {'a': float(beta['shared'][i]), 'b': float(beta['shared'][4 + i])}
                         for i, f in enumerate(nlc.FAMILIES)},
        'c_by_family': {f: {'value': float(beta['family'][8 + i]), **(_interval(fam_boot[:, 8 + i]) or {}),
                            'fit_events': int(fit.family.eq(f).sum())} for i, f in enumerate(nlc.FAMILIES)},
        'recalibration_c0': {f: {'a': float(beta['none'][i]), 'b': float(beta['none'][4 + i])}
                             for i, f in enumerate(nlc.FAMILIES)},
        'test_log_loss': {k: float(log_loss(v, test.y.to_numpy(float)).mean()) for k, v in p.items()},
        'test_gain_stacked_over_cagey': gain,
        'test_gain_recalibrated_over_cagey': week_gain(test, p['cagey'], p['recalibrated']),
        'test_gain_stacked_over_recalibrated': week_gain(test, p['recalibrated'], p['stacked']),
        'test_levels_by_family': {f: {'events': int(g.y.size), 'observed': float(g.y.mean()),
                                      'cagey': float(g.p_cagey.mean()), 'c6s2': float(g.p_c6s2.mean()),
                                      'stacked': float(p['stacked'][test.family.to_numpy() == f].mean())}
                                  for f, g in test.groupby('family')},
        'passes': passes, '_beta': beta['shared'].tolist(),
    }


def stacked_transform(beta: Sequence[float]) -> Callable:
    """R1: the stacked no-loss replaces the market no-loss: tier thresholds on it (safe 0.75), every tier ranked by
    it (steps 2 and 3 through fill_key / risky_key = the no-loss key)."""
    beta = np.asarray(beta, float)
    floor = float(mr.load_config()['inclusion']['min_cagey_no_loss'])

    def transform(r):
        if r.get('c6s2_no_loss') is None or r.get('cagey_no_loss_probability') is None:
            return r
        e = pd.DataFrame({'family': [r['family']], 'p_cagey': [r['cagey_no_loss_probability']],
                          'p_c6s2': [r['c6s2_no_loss']]})
        p = float(predict(design(e, 'shared'), beta)[0])
        return {**r, 'ranking_no_loss_probability': p, 'stacked_no_loss': p,
                'new_master_group': 'included' if p + mr.TOLERANCE >= floor else 'left_out'}
    return transform


def r2_keys():
    def safe(row):
        return (band(_num(row.get('ranking_no_loss_probability'))), -(_num(row.get('c6s2_no_loss')) or 0.),
                *mr._tie_key(row))

    def fill(row):
        return (band(_num(row.get('ranking_profit_probability'))), -(_num(row.get('c6s2_no_loss')) or 0.),
                *mr._fill_key(row))
    return {'safe_key': safe, 'fill_key': fill, 'risky_key': fill}


def r_candidates(beta) -> dict:
    floor = float(mr.load_config()['fill']['step_2_min_no_loss'])
    return {'B0': ({}, None),
            'R1': ({'fill_key': mr._tie_key, 'risky_key': mr._tie_key}, stacked_transform(beta)),
            'R2': (r2_keys(), None),
            'R3': ({'fill_ok': lambda r: (_num(r.get('c6s2_no_loss')) or 0.) + mr.TOLERANCE >= floor}, None)}


def r_verdict(entry: Mapping, base: Mapping) -> dict:
    d = entry.get('minus_B0', {})
    checks = {'no_loss_gain_interval_above_zero': bool(d.get('no_loss_rate', {}).get('low', -1) > 0),
              'return_difference_not_below_minus_0.5_points': bool(d.get('return_per_bet', {}).get('value', -1) >= -0.005),
              'mean_odds_at_least_1.25': bool((entry.get('mean_odds') or 0) >= 1.25),
              'all_15_share_within_5_points_of_B0': bool((entry.get('share_days_all_15') or 0)
                                                         >= (base.get('share_days_all_15') or 0) - 0.05)}
    return {'checks': checks, 'qualifies': all(checks.values())}


def r_masters(rows: pd.DataFrame, window, leagues, beta, rule) -> dict:
    """R1-R3 against B0 on one window's blend fixtures (pools: the window's kickoff days)."""
    part = in_window(rows, window, leagues)
    part = part[part.research_group.eq('blend')]
    days = sorted(part.day.unique())
    weeks = sorted(part.week.unique())
    picks = {}
    for name, (params, transform) in r_candidates(beta).items():
        picks[name] = picks_of(part, 1, params, rule, transform)
        if len(picks[name]):
            picks[name] = picks[name].assign(p_cagey=picks[name].cagey_no_loss_probability.astype(float),
                                             p_c6s2=picks[name].c6s2_no_loss.astype(float),
                                             y=picks[name].observed_no_loss.astype(float))
    out = {'days': len(days), 'weeks': len(weeks)}
    for name, p in picks.items():
        out[name] = candidate_figures(p, None if name == 'B0' else picks['B0'], weeks, days)
        out[name]['observed_minus_predicted_c6s2'] = gaps(p, None, 'c6s2_no_loss')
        out[name]['disagreement'] = disagreement(p)
    for name in ('R1', 'R2', 'R3'):
        out[name]['verdict'] = r_verdict(out[name], out['B0'])
    return out


def part_r(rows: pd.DataFrame, rule: Mapping) -> dict:
    events = r_events(rows)
    fit, test = in_window(events, R_FIT), in_window(events, R_TEST)
    forward = in_window(events, FORWARD_1, None)
    leakage = {'events_before_c6s2_fit_end': int((pd.to_datetime(pd.concat([fit, test]).kickoff_utc)
                                                  < C6S2_FIT_END).sum()),
               'fit_rows_on_or_after_test_start': int((pd.to_datetime(fit.kickoff_utc) >= R_TEST[0]).sum()),
               'fit_and_test_rows_shared': len(set(fit.index) & set(test.index))}
    gate = r0(fit, test)
    out = {'leakage': leakage, 'r0': {k: v for k, v in gate.items() if not k.startswith('_')},
           'disagreement_test_events': disagreement(test), 'disagreement_fit_events': disagreement(fit),
           'fixtures_in_window': {
               'fit': {'all': int(in_window(rows, R_FIT).fixture_key.nunique()),
                       'blend': int(fit.fixture_key.nunique())},
               'test': {'all': int(in_window(rows, R_TEST).fixture_key.nunique()),
                        'blend': int(test.fixture_key.nunique())}}}
    beta = np.asarray(gate['_beta'])
    p_forward = predict(design(forward, 'shared'), beta) if len(forward) else np.array([])
    recal = logistic(design(fit, 'none'), fit.y.to_numpy(float))
    out['forward_holdout_1'] = {
        'note': 'diagnostic only (already read for C6S2 in B8.4); R0 frozen on the fit window; eight leagues',
        'events': int(len(forward)), 'fixtures': int(forward.fixture_key.nunique()) if len(forward) else 0,
        **({'gain_stacked_over_cagey': week_gain(forward, forward.p_cagey.to_numpy(float), p_forward),
            'gain_stacked_over_recalibrated': week_gain(forward, predict(design(forward, 'none'), recal), p_forward),
            'disagreement': disagreement(forward)} if len(forward) else {})}
    if gate['passes']:
        out['test_masters'] = r_masters(rows, R_TEST, R_LEAGUES, beta, rule)
        names = ('R2', 'R3', 'R1')
        verdicts = {n: out['test_masters'][n]['verdict'] for n in names}
        gains = {n: out['test_masters'][n]['minus_B0'].get('no_loss_rate', {}).get('value', float('-inf'))
                 for n in names}
        out['chosen'] = choose(verdicts, gains, names)
        out['forward_holdout_1']['masters'] = r_masters(rows, FORWARD_1, None, beta, rule)
    else:
        out['chosen'] = None
        out['test_masters'] = 'not run: R0 failed (rule.md)'
    return out


# ---------------------------------------------------------------------------
# Secondary: graded live master picks (kickoffs before forward holdout 2)
# ---------------------------------------------------------------------------

LIVE_PICKS = REPO / 'football_output_v2' / 'performance' / 'price_edge_v27' / 'master_shortlist_picks.csv'


def live_calibration(path: Path = LIVE_PICKS) -> dict:
    frame = pd.read_csv(path, low_memory=False)
    frame = frame[pd.to_datetime(frame.kickoff_utc, utc=True) < pd.Timestamp(FORWARD_2, tz='UTC')]
    frame = frame[frame.result_status.isin(['WON', 'LOST', 'REFUNDED', 'HALF_WON', 'HALF_LOST'])].copy()
    frame['observed_no_loss'] = (frame.unit_profit.astype(float) >= -TOL).astype(float)
    frame['family'] = [nlc.family(m, None if pd.isna(l) else float(l)) if not str(m).startswith('Over') else 'other'
                       for m, l in zip(frame.market, frame.handicap_line)]
    frame['band'] = [f'{math.floor(10 * p) / 10:.1f}-{math.floor(10 * p) / 10 + 0.1:.1f}'
                     for p in frame.ranking_no_loss_probability.astype(float)]
    out = {'picks': int(len(frame)), 'kickoff_first': str(frame.kickoff_utc.min()),
           'kickoff_last': str(frame.kickoff_utc.max()),
           'overall': gaps(frame, None), 'by_tier': gaps(frame, 'new_master_tier'), 'by_family': gaps(frame, 'family'),
           'by_band': gaps(frame, 'band')}
    flags = []
    for section in ('by_tier', 'by_family', 'by_band'):
        for name, g in out[section].items():
            if g.get('picks', 0) >= 30 and abs(g['observed_minus_predicted']) > 0.05:
                flags.append(f"{section.replace('by_', '')} {name}: {g['picks']} picks, observed "
                             f"{100 * g['observed']:.1f}% against {100 * g['predicted']:.1f}% predicted")
    out['flags'] = flags
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--stage', choices=('build', 'full'), required=True)
    parser.add_argument('--cache', type=Path, required=True, help='pickle of the build stage')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args(argv)
    if args.stage == 'build':
        data = build(args.workers)
        args.cache.write_bytes(pickle.dumps(data))
        print(json.dumps({'fixtures': len(data['fixtures']), 'checks': data['checks'], 'leakage': data['leakage']}))
        return 0
    data = pickle.loads(args.cache.read_bytes())
    if any(f['phase'] == 'holdout' for f in data['fixtures']) or any(data['leakage'].values()):
        raise ValueError(f"the build failed a leakage check: {data['leakage']}")
    rows_path = args.cache.with_name(args.cache.stem + '_rows.pkl')
    if rows_path.exists():
        rows = pd.read_pickle(rows_path)
    else:
        rows = all_rows(data, args.workers)
        rows.to_pickle(rows_path)
    result = full(data, rows)
    write_outputs(result, args.output)
    print(json.dumps({'A/B chosen': result['part_ab']['chosen'], 'R0 passes': result['part_r']['r0']['passes'],
                      'R chosen': result['part_r']['chosen']}))
    return 0


def full(data: Mapping, rows: pd.DataFrame) -> dict:
    cfg = run_config()
    rule = mrb.rule()
    identity = identity_check(rows, rule)
    ab = part_ab(rows, data['fixtures'], rule)
    r = part_r(rows, rule)
    fixtures = data['fixtures']
    result = {
        'rule': 'evaluation/master_reliability/rule.md', 'source_commit': eh.git_commit(),
        'build_commit': data['source_commit'], 'run_end': data['run_end'],
        'master': {'rule': mr.VERSION, 'ratio': rule['version'], 'target': TARGET},
        'views': {'cagey': f'{CAGEY}, D where its power fit fails', 'value_list': 'local-research-no-loss-120-200-v1 '
                  'ranked by live C6S2 calibrated no-loss (blend group; C6 with the fallback group without fresh '
                  'features)', 'c6s2_parameters_sha256': hashlib.sha256(
                      (REPO / 'evaluation' / 'research_no_loss_model' / 'c6s2_frozen_parameters.json').read_bytes()
                  ).hexdigest()},
        'pricing': 'method (a): real home/away win and main AH quotes; AH main +/-1 goal and 1X/X2 from M at live '
                   'Pinnacle margins ' + json.dumps({f'{d:.2f}': m for d, m in mrbl.LIVE_MARGINS.items()}),
        'bootstrap': {'samples': SAMPLES, 'seed': SEED, 'unit': 'whole kickoff weeks (harness gameweeks)'},
        'fixtures': {p: sum(f['phase'] == p for f in fixtures) for p in eh.MASTER_PERIODS},
        'cagey_fixtures_falling_back_to_D': sum(not f.get(CAGEY) for f in fixtures),
        'c6s2_build_checks': data['checks'],
        'leakage': {**data['leakage'], **r['leakage']},
        'selection_identity_check': identity,
        'part_ab': {k: v for k, v in ab.items() if not k.startswith('_')},
        'part_r': r,
        'live_calibration': live_calibration(),
        'live_rebuild': live_rebuild_note(ab, r),
    }
    result['_picks'] = ab['_picks']
    return result


SELECTION_ONLY = ('A1', 'A2', 'R2', 'R3')


def live_rebuild_note(ab: Mapping, r: Mapping) -> dict:
    """Archived live runs since 28 Nov 2026 are rebuilt only for qualifying selection-only candidates (rule.md)."""
    qualifying = [n for n in AB_ORDER if ab['verdicts'][n]['qualifies']]
    if isinstance(r.get('test_masters'), dict):
        qualifying += [n for n in ('R1', 'R2', 'R3') if r['test_masters'][n]['verdict']['qualifies']]
    selection = [n for n in qualifying if n in SELECTION_ONLY]
    return {'qualifying': qualifying, 'selection_only_qualifying': selection,
            'rebuilt': None if not selection else 'see live_rebuild in this file',
            'note': 'no qualifying candidate: nothing rebuilt' if not qualifying else
                    ('qualifying candidates need the lists rebuilt (B2/B3) or a stacked model (R1): not rebuilt'
                     if not selection else '')}


PICK_COLUMNS = ['candidate', 'phase', 'week', 'day', 'league', 'fixture_key', 'market', 'offered_decimal_odds',
                'price_kind', 'family', 'sel_rank', 'sel_tier', 'sel_slot', 'sel_cross', 'source', 'value_place',
                'cagey_place', 'cagey_source', 'research_group', 'ranking_no_loss_probability',
                'ranking_profit_probability', 'c6s2_no_loss', 'return', 'observed_no_loss']


def write_outputs(result: dict, out: Path) -> None:
    import gzip
    import io
    out.mkdir(parents=True, exist_ok=True)
    picks = result.pop('_picks')
    frame = pd.concat([p.assign(candidate=name).reindex(columns=PICK_COLUMNS) for name, p in picks.items()])
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False, lineterminator='\n', float_format='%.6g')
    with open(out / 'picks.csv.gz', 'wb') as handle:
        with gzip.GzipFile(filename='', mode='wb', fileobj=handle, mtime=0) as gz:
            gz.write(buffer.getvalue().encode('utf-8'))
    (out / 'results.json').write_text(json.dumps(result, indent=1, default=str) + '\n', encoding='utf-8', newline='\n')
    (out / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _pct(x, signed=False, d=1):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return '—'
    return f"{100 * x:+.{d}f}" if signed else f"{100 * x:.{d}f}"


def _ci(e, signed=True, d=1):
    if not e or e.get('value') is None:
        return '—'
    if e.get('low') is None:
        return _pct(e['value'], signed, d)
    return f"{_pct(e['value'], signed, d)} ({_pct(e['low'], signed, d)} to {_pct(e['high'], signed, d)})"


def _rate(e):
    return _pct((e or {}).get('value'))


def ab_table(entry: Mapping) -> List[str]:
    lines = ['| Candidate | Picks | No-loss rate | Minus B0, no-loss (95%) | Return per bet | Minus B0, return (95%) '
             '| Mean odds | Days all 15 | Obs. minus pred. | Picks changed (+/−) |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name in AB:
        s = entry[name]
        d = s.get('minus_B0', {})
        changed = s.get('picks_changed')
        lines.append(f"| {name} | {s['picks']} | {_rate(s.get('no_loss_rate'))}% | {_ci(d.get('no_loss_rate'))} | "
                     f"{_pct((s.get('return_per_bet') or {}).get('value'), True)}% | {_ci(d.get('return_per_bet'))} | "
                     f"{s['mean_odds'] or 0:.3f} | {s['days_all_15']} of {s['days']} ({_pct(s['share_days_all_15'])}%) | "
                     f"{_pct(s['observed_minus_predicted']['overall'].get('observed_minus_predicted'), True)} | "
                     + (f"+{changed['added']} / −{changed['removed']}" if changed else '—') + ' |')
    return lines


def gap_lines(entry: Mapping, names: Sequence[str], section: str, keys: Sequence[str], label: Callable) -> List[str]:
    lines = ['| Candidate | ' + ' | '.join(label(k) for k in keys) + ' |', '| --- |' + ' --- |' * len(keys)]
    for name in names:
        g = entry[name]['observed_minus_predicted'][section] if section != 'contribution' else entry[name]['contribution']
        cells = []
        for k in keys:
            v = g.get(k) or {}
            cells.append(f"{v['picks']}: {_pct(v['observed'])} vs {_pct(v['predicted'])} "
                         f"({_pct(v['observed_minus_predicted'], True)})" if v.get('picks') else '—')
        lines.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    return lines


def report(result: Mapping) -> str:
    ab, r = result['part_ab'], result['part_r']
    L = ['# Phase 13: master reliability study', '',
         'Evaluation only; nothing live changes. Rule fixed and pushed before any outcome: [rule.md](rule.md). '
         f"Generated by `scripts/master_reliability.py --stage full` at {result['source_commit'][:12]} "
         f"(build at {result['build_commit'][:12]}).", '',
         f"Setup: today's master `{result['master']['rule']}` with `{result['master']['ratio']}` (10 AH / 5 win-DC), "
         '15 picks per kickoff day, one pick per match, odds (1.20, 2.00], Pinnacle only. Offers: Phase 11 step 2b\'s '
         'method (a) (real home/away win and main AH quotes; the ladder main line +/-1 goal and 1X/X2 priced from M at '
         'live Pinnacle margins; **returns on picks priced from M are not quoted prices**). Views as live: cagey '
         f"D_pow2 ({result['cagey_fixtures_falling_back_to_D']} fixtures fall back to D where its power fit fails), "
         'value list ranked by live C6S2\'s calibrated no-loss (C6 with the fallback calibration without fresh FotMob '
         f"features). Whole kickoff weeks resampled, {SAMPLES} samples, seed {SEED}, 95%. Forward holdout 2 never "
         'read; the run ends 1 Dec 2026.', '',
         'Fixtures: ' + ', '.join(f'{p} {n}' for p, n in result['fixtures'].items()) + '. C6S2 per fixture: '
         + ', '.join(f'{k} {v}' for k, v in result['c6s2_build_checks'].items()) + '. Selection copy against '
         f"`master_reconciliation.select_ratio` with B0's parameters: {result['selection_identity_check']['pools']} "
         f"pools, {result['selection_identity_check']['rows_differing']} rows differing.", '']
    # Part A/B
    chosen = ab['chosen']
    L += ['## Part A/B: master rule candidates against B0', '',
          f"**Result: {('**' + chosen + '** qualifies and is chosen') if chosen else 'no candidate qualifies'}.** "
          'Qualifying needs (1) development no-loss gain interval above zero, (2) validation gain above zero, (3) '
          'return difference not below −0.5 points in both, (4) mean odds ≥ 1.25 in both, (5) all-15 days no more '
          'than 5 points below B0\'s in both.', '',
          '| Candidate | ' + ' | '.join(f'({i})' for i in range(1, 6)) + ' | Qualifies |',
          '| --- |' + ' --- |' * 6]
    for name in AB_ORDER:
        v = ab['verdicts'][name]
        L.append(f'| {name} | ' + ' | '.join('yes' if x else 'no' for x in v['checks'].values())
                 + f" | **{'yes' if v['qualifies'] else 'no'}** |")
    for period, entry in ab['periods'].items():
        L += ['', f"### {period.capitalize()} ({entry['days']} kickoff days, {entry['weeks']} weeks)"
              + (' — diagnostic only' if period == 'retrospective' else ''), '', *ab_table(entry), '',
              'Priced from M: ' + ', '.join(f"{n} {_pct(entry[n]['priced_from_m'], d=0)}%" for n in AB) + '.', '',
              'Observed minus predicted no-loss by tier (picks: observed vs predicted, points):', '',
              *gap_lines(entry, list(AB), 'by_tier', TIERS, str), '',
              'By line family:', '',
              *gap_lines(entry, list(AB), 'by_family', nlc.FAMILIES, FAMILY_LABELS.get), '',
              'Contribution (nominated by):', '',
              *gap_lines(entry, list(AB), 'contribution', ('value only', 'cagey only', 'both'), str), '']
        extra = [f"{n}: {entry[n]['extra_picks']['picks']} picks beyond top-1 nominations ("
                 + ', '.join(f'{k} {v}' for k, v in sorted(entry[n]['extra_picks']['by_place'].items())) + ')'
                 + (f"; observed minus predicted {_pct(entry[n]['extra_picks']['observed_minus_predicted']['observed_minus_predicted'], True)}"
                    if entry[n]['extra_picks'].get('observed_minus_predicted') else '')
                 for n in ('B2', 'B3', 'A1B2', 'A1B3') if entry[n].get('extra_picks')]
        if extra:
            L += ['Where the extra picks come from: ' + '; '.join(extra) + '.']
    # Part R
    g = r['r0']
    L += ['', '## Part R: does C6S2 complement the cagey tier?', '',
          f"Window: fit 16 Jan – 30 Jun 2026, test 1 Jul – 10 Oct 2026, EPL, LaLiga, Bundesliga, SerieA, Ligue1, Bet365 "
          f"quotes, fixtures with a real C6S2 blend only: fit {r['fixtures_in_window']['fit']['blend']} of "
          f"{r['fixtures_in_window']['fit']['all']} fixtures ({g['fit_events']} events, {g['fit_weeks']} weeks), test "
          f"{r['fixtures_in_window']['test']['blend']} of {r['fixtures_in_window']['test']['all']} ({g['test_events']} "
          f"events, {g['test_weeks']} weeks). Events: B0's nominated offers (both lists).", '',
          f"**R0: {'passes' if g['passes'] else 'fails'}.** Shared research coefficient c = {g['c']['value']:+.3f} "
          f"(95% {g['c'].get('low', float('nan')):+.3f} to {g['c'].get('high', float('nan')):+.3f}); test-window "
          'no-loss log loss gain of the stacked model over the cagey tier alone '
          f"{_g(g['test_gain_stacked_over_cagey'])}.", '',
          f"- Cagey-alone recalibration (c = 0) over the cagey tier: {_g(g['test_gain_recalibrated_over_cagey'])}.",
          f"- Stacked over that recalibration (the research view's own part): {_g(g['test_gain_stacked_over_recalibrated'])}.",
          '- Test log loss per event: ' + ', '.join(f'{k} {v:.5f}' for k, v in g['test_log_loss'].items()) + '.', '',
          '| Family | Fit events | c by family (95%) | a, b (shared c) | a, b (c = 0) |', '| --- | --- | --- | --- | --- |']
    for f in nlc.FAMILIES:
        cf, co, rc = g['c_by_family'][f], g['coefficients'][f], g['recalibration_c0'][f]
        L.append(f"| {FAMILY_LABELS[f]} | {cf['fit_events']} | {cf['value']:+.3f} ({cf.get('low', float('nan')):+.3f} to "
                 f"{cf.get('high', float('nan')):+.3f}) | {co['a']:+.3f}, {co['b']:.3f} | {rc['a']:+.3f}, {rc['b']:.3f} |")
    L += ['', 'Test-window levels by family (observed against each view\'s mean):', '',
          '| Family | Events | Observed | Cagey | C6S2 | Stacked |', '| --- | --- | --- | --- | --- | --- |']
    for f, e in g['test_levels_by_family'].items():
        L.append(f"| {FAMILY_LABELS.get(f, f)} | {e['events']} | {_pct(e['observed'])} | {_pct(e['cagey'])} | "
                 f"{_pct(e['c6s2'])} | {_pct(e['stacked'])} |")
    L += ['', 'Disagreement (C6S2 minus cagey no-loss) on the test events: who was right:', '', *dis_lines(
        r['disagreement_test_events']), '']
    fh = r['forward_holdout_1']
    if fh.get('events'):
        L += [f"Forward holdout 1 (diagnostic only, already read for C6S2; eight leagues, {fh['fixtures']} blend "
              f"fixtures, {fh['events']} events): stacked over cagey {_g(fh['gain_stacked_over_cagey'])}; stacked over "
              f"the c = 0 recalibration {_g(fh['gain_stacked_over_recalibrated'])}.", '', *dis_lines(fh['disagreement']),
              '']
    if isinstance(r.get('test_masters'), dict):
        tm = r['test_masters']
        L += [f"R1–R3 on the test window ({tm['days']} kickoff days, {tm['weeks']} weeks); chosen: "
              f"**{r['chosen'] or 'none'}**.", '', *r_table(tm), '']
        fm = fh.get('masters')
        if fm:
            L += ['Forward holdout 1 (diagnostic):', '', *r_table(fm), '']
    else:
        L += ['R1–R3: not run (R0 failed, rule.md); research stays labels only.', '']
    # Secondary
    lc = result['live_calibration']
    L += ['## Secondary checks', '',
          f"Graded live master picks, kickoffs before 2 Dec 2026 ({lc['picks']} picks, {lc['kickoff_first'][:10]} to "
          f"{lc['kickoff_last'][:10]}): observed {_pct(lc['overall'].get('observed'))}% against "
          f"{_pct(lc['overall'].get('predicted'))}% predicted (ranking no-loss).", '',
          '| Group | Picks | Observed | Predicted | Obs. minus pred. |', '| --- | --- | --- | --- | --- |']
    for section in ('by_tier', 'by_family', 'by_band'):
        for name, e in lc[section].items():
            if e.get('picks'):
                L.append(f"| {section[3:]} {FAMILY_LABELS.get(name, name)} | {e['picks']} | {_pct(e['observed'])} | "
                         f"{_pct(e['predicted'])} | {_pct(e['observed_minus_predicted'], True)} |")
    L += ['', 'Flagged (30+ picks, more than 5 points off): ' + ('; '.join(lc['flags']) if lc['flags'] else 'none') + '.',
          '', f"Archived live runs: {result['live_rebuild']['note'] or result['live_rebuild']}.", '',
          '## Leakage checks (all must be zero)', '']
    L += [f'- {k}: {v}' for k, v in result['leakage'].items()]
    return '\n'.join(L) + '\n'


def _g(e) -> str:
    if not e or e.get('value') is None:
        return '—'
    return (f"{e['value']:+.5f} (95% {e.get('low', float('nan')):+.5f} to {e.get('high', float('nan')):+.5f}; "
            f"{e['events']} events, {e['weeks']} weeks)")


def dis_lines(d: Mapping) -> List[str]:
    lines = ['| Group | Events | Share | Observed | Cagey mean | C6S2 mean |', '| --- | --- | --- | --- | --- | --- |']
    for name, e in (d or {}).items():
        if e.get('events'):
            lines.append(f"| {name} | {e['events']} | {_pct(e['share'])}% | {_pct(e['observed'])} | {_pct(e['cagey'])} | "
                         f"{_pct(e['c6s2'])} |")
    return lines


def r_table(tm: Mapping) -> List[str]:
    lines = ['| Candidate | Picks | No-loss rate | Minus B0, no-loss (95%) | Return per bet | Minus B0, return (95%) | '
             'Mean odds | Days all 15 | Qualifies |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name in ('B0', 'R1', 'R2', 'R3'):
        s = tm[name]
        d = s.get('minus_B0', {})
        q = s.get('verdict', {}).get('qualifies')
        lines.append(f"| {name} | {s['picks']} | {_rate(s.get('no_loss_rate'))}% | {_ci(d.get('no_loss_rate'))} | "
                     f"{_pct((s.get('return_per_bet') or {}).get('value'), True)}% | {_ci(d.get('return_per_bet'))} | "
                     f"{s['mean_odds'] or 0:.3f} | {s['days_all_15']} of {s['days']} | "
                     f"{'—' if q is None else ('yes' if q else 'no')} |")
    return lines


if __name__ == '__main__':
    raise SystemExit(main())
