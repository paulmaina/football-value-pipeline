"""Pipeline tightening audit (Paul, 22 Dec 2026). Evaluation only: nothing live reads it.

Rule fixed before any figure: evaluation/pipeline_tightening/rule.md. Rebuilds today's chain (both lists, the master,
Lucky picks) on development and validation for the nine domestic leagues, at closing quotes (chain C) and at pre-match
quotes (chain P), and asks where it could lose fewer bets.

    python scripts/pipeline_tightening.py build --calfix BUILD.pkl --cache TABLES.pkl
    python scripts/pipeline_tightening.py a|b|c|d|e --cache TABLES.pkl [--workers N]
    python scripts/pipeline_tightening.py check

BUILD.pkl is scripts/research_calibration_fix.py --stage build (PR #325; the holdouts are never built; its
retrospective rows are dropped on reading). Stages write results_<part>.json and the pick files the headline figures
are recomputed from (`check`) to evaluation/pipeline_tightening/. No API request, no declaration, no ledger.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import timezone
from functools import lru_cache, partial
from pathlib import Path
from statistics import NormalDist
from typing import Mapping, Optional, Sequence

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

OUT = REPO / 'evaluation' / 'pipeline_tightening'
RULE = 'evaluation/pipeline_tightening/rule.md'
PHASES = ('development', 'validation')
VALIDATION_END = pd.Timestamp('2026-01-16')
LIVE_DOMESTIC_END = pd.Timestamp('2026-12-02', tz='UTC')  # exclusive: forward holdout 2 starts
LEAGUES = ('EPL', 'LaLiga', 'Bundesliga', 'SerieA', 'Ligue1', 'Eredivisie', 'PrimeiraLiga', 'SuperLig',
           'Championship')
DIVISIONS = {'EPL': 'E0', 'LaLiga': 'SP1', 'Bundesliga': 'D1', 'SerieA': 'I1', 'Ligue1': 'F1', 'Eredivisie': 'N1',
             'PrimeiraLiga': 'P1', 'SuperLig': 'T1', 'Championship': 'E1'}
SAMPLES, SEED = 2000, 136
TESTS = {'a': 7, 'b': 10, 'c': 3, 'd': 19, 'e': 12}
Z80 = NormalDist().inv_cdf(.80)
TOL = 1e-9
K = 15
SUPPORT = np.arange(-K, K + 1)
LINES = np.arange(-12, 13) / 4
NORMAL_DAY = 15  # matches with usable quotes
WORKERS = 8


def z_for(part: str) -> float:
    """The two-sided 5% normal quantile, Bonferroni for the part's number of tests."""
    return NormalDist().inv_cdf(1 - .05 / (2 * TESTS[part]))


# ---------------------------------------------------------------------------
# Settlement on the whole ladder at once
# ---------------------------------------------------------------------------

def outcome_masks() -> dict:
    """{kind: (lines, margins) 0/1} for the side getting the line, the side's own margin on SUPPORT."""
    from ah_close_backtest import settle
    won, lost = zip(*(settle(SUPPORT, float(line)) for line in LINES))
    won, lost = np.array(won), np.array(lost)
    return {'win': won == 1, 'half_win': won == .5, 'push': (won == 0) & (lost == 0), 'half_loss': lost == .5,
            'loss': lost == 1}


MASKS = None


def ladder_mass(dist: np.ndarray) -> dict:
    """{kind: (fixtures, sides (home, away), lines)} from goal-margin distributions (fixtures, SUPPORT)."""
    global MASKS
    MASKS = MASKS or outcome_masks()
    both = np.stack([dist, dist[:, ::-1]], axis=1)
    return {k: both @ m.T.astype(float) for k, m in MASKS.items()}


def figures(mass: Mapping, price: np.ndarray) -> dict:
    """No-loss and profit chance, expected return, fair odds and margin-free win share (cost 0)."""
    won, lost = mass['win'] + mass['half_win'] / 2, mass['loss'] + mass['half_loss'] / 2
    with np.errstate(divide='ignore', invalid='ignore'):
        return {'nl': mass['win'] + mass['half_win'] + mass['push'], 'pp': mass['win'] + mass['half_win'],
                'er': won * (price - 1) - lost, 'fair': 1 + lost / won, 'share': won / (won + lost)}


# ---------------------------------------------------------------------------
# Build: grids at both quote times, one row per offer
# ---------------------------------------------------------------------------

def _close_chunk(args):
    """Closing Pinnacle quotes and grids for one division's fixtures, matched on teams, date and pre-match 1X2."""
    league, wanted, cache = args
    warnings.filterwarnings('ignore')
    import cagey_drift_check as cdc
    import evaluation_harness as eh
    import market_implied as mi
    import narrow_margin as nm
    from ah_close_backtest import load_division
    from price_edge_backtest import available_seasons
    from research_calibration_fix import on_support
    models = {n: nm.load(v) for n, (v, _) in cdc.CORRECTIONS.items()}
    history = load_division(Path(cache), DIVISIONS[league], available_seasons(Path(cache), DIVISIONS[league]))
    history = history.loc[pd.to_datetime(history.Date) >= '2021-07-01']
    seasons = history[['Season', 'Date', 'HomeTeam', 'AwayTeam']].copy()
    rows = {}
    for r in history.to_dict('records'):
        rows.setdefault((str(r['HomeTeam']), str(r['AwayTeam'])), []).append(r)
    out = {}
    for f in wanted:
        found = None
        for r in rows.get((f['home_team'], f['away_team']), []):
            same = all(abs(float(r.get(c) or np.nan) - q) < 1e-6 for c, q in zip(('PSH', 'PSD', 'PSA'), f['hda']))
            if same and int(r['FTHG']) - int(r['FTAG']) == f['margin'] and \
                    abs((pd.Timestamp(r['Date']) - pd.Timestamp(f['date'])).days) <= 200:
                found = r
        if found is None:
            continue
        got = {'time': str(found.get('Time') or ''), 'csv_date': str(pd.Timestamp(found['Date']).date()),
               'season': found.get('Season')}
        prices, _ = cdc.close_prices(pd.Series(found), 'window_1')
        if prices is not None:
            try:
                grid = {n: eh.market_matrix(prices, m) for n, (_, m) in cdc.CORRECTIONS.items() if n == 'D'}
                d = eh.cagey_matrix(grid['D'], prices, models['D'], cdc.CORRECTIONS['D'][1])
                try:
                    power = eh.market_matrix(prices, cdc.CORRECTIONS['D_pow2'][1])
                    cagey, source = eh.cagey_matrix(power, prices, models['D_pow2'], cdc.CORRECTIONS['D_pow2'][1]), 'D_pow2'
                except ValueError:
                    cagey, source = d, 'D'
                got.update(prices=prices, cagey_source=source, M=on_support(*mi.margin_distribution(grid['D'])),
                           cagey=on_support(*mi.margin_distribution(cagey)))
            except ValueError as e:
                got['error'] = str(e)
        out[f['fixture_key']] = got
    return out, seasons.assign(league=league)


def season_context(fixtures: pd.DataFrame, history: pd.DataFrame) -> pd.DataFrame:
    """Per fixture: league matches each side had played this season, and whether it was in the league last season."""
    h = history.copy()
    h['Date'] = pd.to_datetime(h.Date)
    h['s'] = np.where(h.Date.dt.month >= 7, h.Date.dt.year, h.Date.dt.year - 1)
    long = pd.concat([h[['league', 's', 'Date', c]].rename(columns={c: 'team'}) for c in ('HomeTeam', 'AwayTeam')])
    dates = {k: np.sort(g.Date.to_numpy()) for k, g in long.groupby(['league', 's', 'team'])}
    members = set(dates)
    out = []
    for r in fixtures.itertuples():
        d = pd.Timestamp(r.date)
        s = d.year if d.month >= 7 else d.year - 1
        row = {}
        for side, team in (('home', r.home_team), ('away', r.away_team)):
            played = dates.get((r.league, s, team), np.array([], 'datetime64[ns]'))
            row[f'{side}_played'] = int(np.searchsorted(played, np.datetime64(d)))
            row[f'{side}_promoted'] = (r.league, s - 1, team) not in members
        out.append(row)
    return pd.concat([fixtures.reset_index(drop=True), pd.DataFrame(out)], axis=1)


def offer_table(fixtures: pd.DataFrame, quotes: Sequence[Mapping], cagey: np.ndarray, m: np.ndarray,
                a2: np.ndarray) -> pd.DataFrame:
    """Every offer within one goal of the main line, both sides, with each view's figures; also the four 1X2 and
    double-chance bets (mkt WIN, DC) that only the "Asian handicap only" test reads."""
    import market_implied as mi
    import master_ratio_ladder_backtest as mrbl
    import research_no_loss_live as nll
    n, two = len(fixtures), np.array([1, -1])
    masses = {k: ladder_mass(d) for k, d in (('c', cagey), ('m', m), ('r', a2))}
    share = figures(masses['m'], np.ones((n, 2, len(LINES))))['share']
    main = np.array([q['ah'][0] for q in quotes], float)
    dist = np.abs(LINES[None, None, :] - (main[:, None] * two[None, :])[:, :, None])
    quoted = dist < 1e-9
    real = np.array([[q['ah'][1], q['ah'][2]] for q in quotes], float)
    margin = np.zeros_like(dist)
    for d, v in mrbl.LIVE_MARGINS.items():
        margin[np.abs(dist - d) < 1e-9] = v
    price = np.where(quoted, real[:, :, None], 1 / (share * (1 + margin)))
    hda = np.array([mi.devig_three_way(*q['hda']) for q in quotes], float)
    binary = np.full_like(price, np.nan)
    half, plus = int(np.where(LINES == -.5)[0][0]), int(np.where(LINES == .5)[0][0])
    binary[:, 0, half], binary[:, 1, half] = hda[:, 0], hda[:, 2]
    binary[:, 0, plus], binary[:, 1, plus] = hda[:, 0] + hda[:, 1], hda[:, 1] + hda[:, 2]

    def rows(fi, si, li, prices, market, kind):
        view = {k: figures({x: v[fi, si, li] for x, v in mass.items()}, prices) for k, mass in masses.items()}
        b = binary[fi, si, li]
        frame = pd.DataFrame({'fi': fi, 'side': two[si], 'line': LINES[li], 'mkt': market, 'price': prices,
                              'real': kind, 'c_nl': view['c']['nl'], 'c_pp': view['c']['pp'], 'c_er': view['c']['er'],
                              'c_fair': view['c']['fair'], 'c_share': view['c']['share'],
                              'm_nl': np.where(np.isnan(b), view['m']['nl'], b), 'm_share': view['m']['share'],
                              'r_raw': view['r']['nl'], 'r_pp': view['r']['pp'], 'r_er': view['r']['er']})
        frame['guard_ok'] = prices <= mrbl.GUARD * np.where(np.isnan(b), view['c']['fair'], 1 / b) + 1e-12
        return frame

    fi, si, li = np.where((dist <= 1 + 1e-9) & (share > 0))
    parts = [rows(fi, si, li, price[fi, si, li], 'AH', quoted[fi, si, li])]
    everyone = np.arange(n)
    parts += [rows(everyone, np.full(n, s), np.full(n, half), np.array([q['hda'][c] for q in quotes], float), 'WIN',
                   np.ones(n, bool)) for s, c in ((0, 0), (1, 2))]
    for s in (0, 1):
        near = np.abs(.5 - main * two[s])
        dc_margin = np.array([mrbl.LIVE_MARGINS[min(mrbl.LIVE_MARGINS, key=lambda d: abs(d - x))] for x in near])
        parts.append(rows(everyone, np.full(n, s), np.full(n, plus),
                          1 / (masses['m']['win'][:, s, plus] * (1 + dc_margin)), 'DC', np.zeros(n, bool)))
    out = pd.concat(parts, ignore_index=True)
    fresh = fixtures.fresh.to_numpy(bool)[out.fi]
    family = np.select([out.mkt.eq('WIN'), out.mkt.eq('DC'), out.line > 0], ['win', 'dc', 'ah_plus'], 'ah_zero_minus')
    a2_steps, c6s2 = nll.a2_parameters()['steps'], nll.parameters()[nll.LIVE]['groups']
    a, b = np.zeros(len(out)), np.ones(len(out))
    for group, sel in (('blend', fresh), ('c6_fallback', ~fresh)):
        for fam in ('win', 'dc', 'ah_plus', 'ah_zero_minus'):
            step = a2_steps.get(f'{group}|{fam}') or c6s2[group][fam]
            at = sel & (family == fam)
            a[at], b[at] = step['a'], step['b']
    out['r_nl'] = 1 / (1 + np.exp(-(a + b * logit(out.r_raw))))
    won, lost = settle_rows(out.side * fixtures.margin.to_numpy()[out.fi], out.line)
    out['ret'] = won * (out.price - 1) - lost
    out['lost'] = (out.ret < -TOL).astype(int)
    out['profit'] = (out.ret > TOL).astype(int)
    out['half'] = np.where((won == .5) | (lost == .5), 1, 0)
    return out


def settle_rows(margin, line):
    from ah_close_backtest import split_line
    low, high = np.array([split_line(float(x)) for x in LINES]).T
    i = np.round((np.asarray(line, float) + 3) * 4).astype(int)
    m = np.asarray(margin, float)
    return (((m + low[i]) > 0).astype(float) + ((m + high[i]) > 0)) / 2, \
        (((m + low[i]) < 0).astype(float) + ((m + high[i]) < 0)) / 2


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    return np.log(p / (1 - p))


def build(calfix: Path, workers: int) -> dict:
    import a2_beyond_market as abm
    import research_calibration_fix as rcf
    data = abm.locked(pickle.load(open(calfix, 'rb')))
    fixtures = rcf.fixture_frame(data)
    by_key = {f['fixture_key']: f for f in data['fixtures']}
    fixtures['home_team'] = [by_key[k]['home_team'] for k in fixtures.fixture_key]
    fixtures['away_team'] = [by_key[k]['away_team'] for k in fixtures.fixture_key]
    a2 = abm.a2_distributions(data, fixtures, workers)
    jobs = []
    for league in LEAGUES:
        want = [{k: by_key[key][k] for k in ('fixture_key', 'home_team', 'away_team', 'date', 'margin', 'hda')}
                for key in fixtures.loc[fixtures.league.eq(league), 'fixture_key']]
        jobs.append((league, want, str(REPO / '.football_cache')))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_close_chunk, jobs))
    close = {k: v for p, _ in parts for k, v in p.items()}
    fixtures = season_context(fixtures, pd.concat([s for _, s in parts]))
    fixtures['time'] = [close.get(k, {}).get('time', '') for k in fixtures.fixture_key]
    fixtures['has_close'] = ['cagey' in close.get(k, {}) for k in fixtures.fixture_key]
    fixtures['day'] = fixtures.date.dt.strftime('%Y-%m-%d')
    pre_quotes = [{k: by_key[key][k] for k in ('ah', 'hda', 'ou')} for key in fixtures.fixture_key]
    keep = fixtures.has_close.to_numpy()
    fx_c = fixtures.loc[keep].reset_index(drop=True)
    q_c = [close[k]['prices'] for k in fx_c.fixture_key]
    m_c = np.vstack([close[k]['M'] for k in fx_c.fixture_key])
    c_c = np.vstack([close[k]['cagey'] for k in fx_c.fixture_key])
    m_p = rcf.fixture_distributions(data, fixtures, 'M')
    c_p = rcf.fixture_distributions(data, fixtures, 'cagey')
    out = {'coverage': {'fixtures': len(fixtures), 'matched_to_csv': len(close), 'with_closing_grid': int(keep.sum()),
                        'closing_D_fallback': int(sum(close[k]['cagey_source'] == 'D' for k in fx_c.fixture_key)),
                        'by_phase': {p: [int((fixtures.phase == p).sum()), int((fx_c.phase == p).sum())]
                                     for p in PHASES}},
           'source_commit': data['source_commit'], 'P': {'fixtures': fixtures, 'quotes': pre_quotes},
           'C': {'fixtures': fx_c, 'quotes': q_c}}
    out['P']['offers'] = offer_table(fixtures, pre_quotes, c_p, m_p, a2)
    out['C']['offers'] = offer_table(fx_c, q_c, c_c, m_c, a2[keep])
    # the same line at the pre-match quote: the move (chain C) and the closing rating (chain P)
    idx = np.where(keep)[0]
    pos = {'home': 0, 'away': 1}
    share = {'pre_m': figures(ladder_mass(m_p), 1.)['share'], 'pre_c': figures(ladder_mass(c_p), 1.)['nl'],
             'close_m': figures(ladder_mass(m_c), 1.)['share'], 'close_c': figures(ladder_mass(c_c), 1.)['nl']}
    oc = out['C']['offers']
    s, l = np.where(oc.side > 0, pos['home'], pos['away']), np.round((oc.line + 3) * 4).astype(int)
    oc['move'] = 100 * (oc.m_share - share['pre_m'][idx[oc.fi], s, l])
    oc['pre_nl'] = share['pre_c'][idx[oc.fi], s, l]
    op = out['P']['offers']
    back = np.full(len(fixtures), -1)
    back[idx] = np.arange(len(idx))
    s, l = np.where(op.side > 0, pos['home'], pos['away']), np.round((op.line + 3) * 4).astype(int)
    at = back[op.fi]
    op['close_nl'] = np.where(at >= 0, share['close_c'][at, s, l], np.nan)
    op['close_share'] = np.where(at >= 0, share['close_m'][at, s, l], np.nan)
    for name in ('C', 'P'):
        annotate_quotes(out[name])
    link_quotes(out)
    return out


def link_quotes(tables: dict) -> None:
    """The pre-match main line and its margin-free home share beside chain C's closing one."""
    p = tables['P']['fixtures'].set_index('fixture_key')
    c = tables['C']['fixtures']
    ph, pa = (p[x].reindex(c.fixture_key).to_numpy() for x in ('ah_home_price', 'ah_away_price'))
    c['pre_ah_line'] = p.ah_line.reindex(c.fixture_key).to_numpy()
    c['pre_home_share'] = (1 / ph) / (1 / ph + 1 / pa)


def annotate_quotes(table: dict) -> None:
    """Main-line overround and how far the grid misses the quoted pair's own margin-free share (points)."""
    fx, o = table['fixtures'], table['offers']
    ph, pa = (np.array([q['ah'][i] for q in table['quotes']], float) for i in (1, 2))
    fx['ah_line'] = [float(q['ah'][0]) for q in table['quotes']]
    fx['ah_home_price'], fx['ah_away_price'] = ph, pa
    fx['overround'] = 100 * (1 / ph + 1 / pa - 1)
    main = o.loc[o.mkt.eq('AH') & o.real.astype(bool) & (o.side > 0)].set_index('fi').m_share
    fx['residual'] = 100 * (main.reindex(range(len(fx))).to_numpy() - (1 / ph) / (1 / ph + 1 / pa))
    h = np.array([q['hda'] for q in table['quotes']], float)
    fx['home_favourite'] = h[:, 0] < h[:, 2]
    fx['n_day'] = fx.groupby('day').fixture_key.transform('size')


# ---------------------------------------------------------------------------
# Today's chain
# ---------------------------------------------------------------------------

FULL = {'low': 1.20, 'high': 1.50, 'minus_split': False, 'ah_only': True, 'fill_floor': .75, 'home': .02,
        'drift': .5, 'gap': 4., 'target': 15, 'one_per_match': True, 'fill': True, 'safe': .75, 'rank': 'c_nl',
        'lists': 'both', 'skip': None}
WITHOUT = {'AH only': {'ah_only': False}, 'Odds floor 1.20': {'low': 1.15}, 'Odds cap 1.50': {'high': 2.00},
           'No minus quarter/half lines': {'minus_split': True}, 'Research-fill floor 0.75': {'fill_floor': None},
           'Home preference 0.02': {'home': None}, 'Price-drift skip 0.5': {'drift': None},
           'Research-gap skip 4': {'gap': None}, '15 matches at most': {'target': 10 ** 6},
           'One pick per match': {'one_per_match': False}}
FAIR_MARGIN = 0.026955172735899154
LABEL = {1: 'Home', -1: 'Away'}


def nominate(offers: pd.DataFrame, cfg: Mapping) -> pd.DataFrame:
    """The offers either list nominates (in_value, in_cagey), with the lists' own window, exclusions and rankings."""
    o = offers
    keep = (o.price > cfg['low']) & (o.price <= cfg['high'])
    keep &= o.mkt.eq('AH') if cfg['ah_only'] else True
    if not cfg['minus_split']:
        keep &= ~(o.mkt.eq('AH') & (o.line < 0) & (np.abs(o.line % 1) > 1e-9))
    if cfg['skip'] is not None:
        keep &= ~o.fi.isin(cfg['skip'])
    o = o.loc[keep]
    value_group = o.mkt.to_numpy()
    cagey_group = np.select([(o.line == -.5), (o.line == .5)], ['WIN', 'DC'], 'AH')
    v = o.assign(g=value_group, k1=-o.r_nl.round(12), k2=-o.r_er, k3=-o.r_pp, k4=-o.price, name=o.side * 100 + o.line)
    v = v.sort_values(['fi', 'g', 'k1', 'k2', 'k3', 'k4', 'mkt', 'name'], kind='stable').drop_duplicates(['fi', 'g'])
    c = o.loc[o.guard_ok]
    c = c.assign(g=cagey_group[o.guard_ok.to_numpy()], k1=-c.c_nl.round(12), k2=-c.c_er, k3=-c.price)
    c = c.sort_values(['fi', 'g', 'k1', 'k2', 'k3', 'mkt', 'side', 'line'], kind='stable').drop_duplicates(['fi', 'g'])
    in_value = o.index.isin(v.index) & (cfg['lists'] != 'cagey')
    in_cagey = o.index.isin(c.index) & (cfg['lists'] != 'research')
    return o.assign(in_value=in_value, in_cagey=in_cagey).loc[in_value | in_cagey]


def flags(rows: pd.DataFrame, cfg: Mapping) -> pd.DataFrame:
    """Each nomination's gap and the skips it meets, in the live order: fill floor, drift, gap."""
    gap = 100 * (rows.r_nl - rows.c_nl)
    r = rows.assign(gap=gap, rating=np.minimum(rows.c_nl, rows.m_nl) if cfg['rank'] == 'lower' else rows.c_nl)
    fill = (r.in_value & ~r.in_cagey & (r.c_nl + TOL < cfg['fill_floor'])) if cfg['fill_floor'] is not None else False
    drift = (r.move <= -cfg['drift'] + TOL) if cfg['drift'] is not None and 'move' in r else False
    far = ((gap + TOL >= cfg['gap']) & (r.c_nl > r.m_nl + TOL)) if cfg['gap'] is not None else False
    fair = r.price * (1 + FAIR_MARGIN) + TOL >= r.c_fair
    both = (gap + TOL < 4) & (gap - TOL > -4) & (r.r_er > 0) & ((r.c_nl + TOL >= .75) | fair)
    return r.assign(f_fill=fill, f_drift=drift, f_gap=far, both_agree=both)


def select(rows: pd.DataFrame, fixtures: pd.DataFrame, cfg: Mapping) -> pd.DataFrame:
    """The master's picks per kickoff day, by master_reconciliation.select on the nominations left."""
    import master_reconciliation as mr
    left = rows.loc[~(rows.f_fill | rows.f_drift | rows.f_gap)]
    fx = fixtures.loc[left.fi, ['league', 'home_team', 'away_team', 'day', 'phase']]
    records = pd.DataFrame({
        'row': left.index, '_match': left.fi.to_numpy(), 'day': fx.day.to_numpy(),
        'new_master_group': np.where(left.rating + TOL >= cfg['safe'], 'included', 'left_out'),
        'ranking_no_loss_probability': left.rating.to_numpy(), 'ranking_profit_probability': left.c_pp.to_numpy(),
        'offered_decimal_odds': left.price.to_numpy(), 'kickoff_utc': fx.day.to_numpy(),
        'league': fx.league.to_numpy(), 'home_team': fx.home_team.to_numpy(), 'away_team': fx.away_team.to_numpy(),
        'market': [market(m, s, x) for m, s, x in zip(left.mkt, left.side, left.line)],
        'handicap_side': np.where(left.side > 0, 'home', 'away'), 'handicap_line': left.line.to_numpy()})
    if not cfg['one_per_match']:
        records['_match'] = left.index
    out = []
    for _, part in records.groupby('day', sort=True):
        day = part.to_dict('records')
        mr.select(day, cfg['target'], fill=cfg['fill'], fill_min_no_loss=.5, home_margin=cfg['home'])
        out += [(r['row'], r['new_master_rank'], r['new_master_tier']) for r in day
                if r.get('new_master_decision') == 'SHORTLISTED']
    if not out:
        return left.iloc[:0].assign(rank=[], tier=[])
    index, rank, tier = zip(*out)
    picks = left.loc[list(index)].assign(rank=rank, tier=tier)
    for c in ('league', 'phase', 'day', 'week', 'home_team', 'away_team', 'time', 'n_day', 'fixture_key'):
        picks[c] = fixtures[c].to_numpy()[picks.fi]
    return picks


def market(mkt: str, side: int, line: float) -> str:
    if mkt == 'AH':
        return f'Asian Handicap {LABEL[side]} {line:+.2f}'
    return {('WIN', 1): 'Home win', ('WIN', -1): 'Away win', ('DC', 1): 'Double Chance 1X',
            ('DC', -1): 'Double Chance X2'}[(mkt, side)]


def chain(table: Mapping, **changes) -> pd.DataFrame:
    cfg = {**FULL, **changes}
    return select(flags(nominate(table['offers'], cfg), cfg), table['fixtures'], cfg)


_TABLES = None


def _start(path):
    global _TABLES
    _TABLES = pickle.load(open(path, 'rb'))


def _run(job):
    name, which, changes = job
    return name, chain(_TABLES[which], **changes)


def run_variants(cache: Path, jobs: Sequence[tuple], workers: int) -> dict:
    """{name: picks} for (name, chain letter, changes) jobs."""
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs)), initializer=_start, initargs=(cache,)) as pool:
        return dict(pool.map(_run, jobs))


# ---------------------------------------------------------------------------
# Whole kickoff weeks resampled
# ---------------------------------------------------------------------------

class Weeks:
    """The same resampled weeks for every figure of one period."""

    def __init__(self, weeks: Sequence[str]):
        self.names = sorted(set(weeks))
        self.code = {w: i for i, w in enumerate(self.names)}
        draws = np.random.default_rng(SEED).integers(0, len(self.names), size=(SAMPLES, len(self.names)))
        self.counts = np.stack([np.bincount(d, minlength=len(self.names)) for d in draws]).astype(float)

    def sums(self, weeks, values) -> np.ndarray:
        return np.bincount([self.code[w] for w in weeks], np.asarray(values, float), len(self.names))

    def mean(self, weeks, values, weight=None) -> tuple:
        """(value, bootstrap samples) of a ratio of sums over rows."""
        weight = np.ones(len(values)) if weight is None else np.asarray(weight, float)
        top, bottom = self.sums(weeks, np.asarray(values, float) * weight), self.sums(weeks, weight)
        with np.errstate(divide='ignore', invalid='ignore'):
            return top.sum() / bottom.sum(), (self.counts @ top) / (self.counts @ bottom)


def interval(value: float, samples: np.ndarray, part: str, scale: float = 1.) -> dict:
    s = samples[np.isfinite(samples)] * scale
    se = float(np.std(s, ddof=1)) if len(s) > 1 else float('nan')
    z = z_for(part)
    v = float(value * scale)
    return {'value': v, 'low': float(np.quantile(s, .025)), 'high': float(np.quantile(s, .975)), 'se': se,
            'low_corrected': v - z * se, 'high_corrected': v + z * se, 'detectable': (z + Z80) * se}


def loss_stats(picks: pd.DataFrame, weeks: Weeks, days: pd.DataFrame, part: str) -> dict:
    """Lost per 100, predicted no-loss, return and volume of one period's picks. `days`: day -> matches that day."""
    if picks.empty:
        return {'picks': 0}
    per_day = picks.groupby('day').size().reindex(days.index, fill_value=0)
    normal = per_day[days.n_day >= NORMAL_DAY]
    return {'picks': int(len(picks)), 'lost': interval(*weeks.mean(picks.week, picks.lost), part, 100),
            'predicted_lost': 100 * (1 - float(picks.c_nl.mean())),
            'return': interval(*weeks.mean(picks.week, picks.ret), part, 100),
            'picks_per_day': float(per_day.mean()), 'picks_per_normal_day': float(normal.mean()),
            'median_normal_day': float(normal.median()), 'days_with_nine': 100 * float((per_day >= 9).mean()),
            'normal_days_with_nine': 100 * float((normal >= 9).mean()), 'mean_odds': float(picks.price.mean())}


def paired(a: pd.DataFrame, b: pd.DataFrame, weeks: Weeks, part: str, column: str = 'lost') -> dict:
    """a minus b in lost bets (or return) per 100, the same weeks for both."""
    va, sa = weeks.mean(a.week, a[column])
    vb, sb = weeks.mean(b.week, b[column])
    return interval(va - vb, sa - sb, part, 100)


def day_frame(fixtures: pd.DataFrame, phase: str) -> pd.DataFrame:
    return fixtures.loc[fixtures.phase.eq(phase)].groupby('day').agg(n_day=('n_day', 'first'), week=('week', 'first'))


def phase_weeks(fixtures: pd.DataFrame) -> dict:
    return {p: Weeks(fixtures.loc[fixtures.phase.eq(p), 'week']) for p in PHASES}


def changed(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Picks only one of two chains makes."""
    key = lambda f: set(zip(f.fixture_key, f.mkt, f.side, f.line))
    ka, kb = key(a), key(b)
    out = {}
    for name, frame, keys in (('only_first', a, ka - kb), ('only_second', b, kb - ka)):
        part = frame.loc[[k in keys for k in zip(frame.fixture_key, frame.mkt, frame.side, frame.line)]]
        out[name] = {'picks': int(len(part)), 'lost': 100 * float(part.lost.mean()) if len(part) else None,
                     'predicted_lost': 100 * (1 - float(part.c_nl.mean())) if len(part) else None,
                     'return': 100 * float(part.ret.mean()) if len(part) else None}
    return out


def direction(dev: Mapping, val: Mapping) -> str:
    """helps / hurts / no measurable effect for "chain minus alternative" in lost bets."""
    if dev['high_corrected'] < 0 and val['value'] < 0:
        return 'helps'
    if dev['low_corrected'] > 0 and val['value'] > 0:
        return 'hurts'
    return 'no measurable effect'


def write(name: str, payload) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=1, sort_keys=False, default=_plain) + '\n'
    (OUT / name).write_text(text, encoding='utf-8', newline='\n')


def _plain(x):
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x))


PICK_COLUMNS = ['chain', 'phase', 'week', 'day', 'time', 'n_day', 'league', 'home_team', 'away_team', 'mkt', 'side',
                'line', 'price', 'tier', 'rank', 'in_value', 'in_cagey', 'c_nl', 'm_nl', 'r_nl', 'c_pp', 'gap',
                'both_agree', 'move', 'ret', 'lost']


def write_picks(name: str, frames: Mapping[str, pd.DataFrame], columns: Sequence[str] = PICK_COLUMNS) -> None:
    import gzip
    import io
    whole = pd.concat([f.assign(chain=k) for k, f in frames.items()], ignore_index=True)
    whole = whole.reindex(columns=list(columns))
    buffer = io.StringIO()
    whole.to_csv(buffer, index=False, float_format='%.6f', lineterminator='\n')
    with open(OUT / name, 'wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as f:
        f.write(buffer.getvalue().encode('utf-8'))


# ---------------------------------------------------------------------------
# Live captures: each match's last archived run before kickoff with usable quotes, its Pinnacle ladder and the grids
# ---------------------------------------------------------------------------

DATA_ROOT = REPO / 'football_output_v2'
EUROPE = ('UEFA Champions League', 'UEFA Europa League')
EUROPE_START = pd.Timestamp('2026-11-03', tz='UTC')
CHAMPIONSHIP = 'Championship'  # in no holdout: the forward holdouts name the other eight domestic leagues


def capture_allowed(league: str, kickoff, championship: bool = False) -> bool:
    """Domestic kickoffs before 2 Dec 2026 (quotes only, never a result) and UCL/UEL kickoffs from 3 Nov 2026.
    `championship`: Championship kickoffs from 2 Dec too (the January ladder check). That league alone, by its exact name:
    every other domestic league, one added later included, stays closed from that date whatever the option says."""
    import price_edge_cagey_shortlist as v28
    if pd.isna(kickoff):
        return False
    if v28.correction_scope(league) == 'domestic':
        return kickoff < LIVE_DOMESTIC_END or (championship and league == CHAMPIONSHIP)
    return kickoff >= EUROPE_START


def _keys_of(path, championship: bool = False, window: Optional[tuple] = None):
    import performance_tracking as pt
    snap = pt.load_snapshot(Path(path))
    if snap is None:
        return []
    meta, rows, _ = snap
    made = pd.Timestamp(meta['generated_at_utc'])
    out = []
    for r in rows:
        kick = pd.to_datetime(r.get('kickoff_utc'), utc=True, errors='coerce')
        if window is not None and not (r.get('league') in window[0] and window[1] <= kick < window[2]):
            continue
        if capture_allowed(str(r.get('league')), kick, championship) and made < kick:
            out.append((pt.fixture_key(r), str(made), str(path), str(kick)))
    return out


def _views(row, summary, config) -> dict:
    """{name: (margins, corrected, uncorrected)} for D_pow2 and D at the run's clock, whatever the competition."""
    import cagey_drift_check as cdc
    import narrow_margin as nm
    import price_edge_cagey_shortlist as v28
    import price_edge_shortlist as v27
    pin = v27.pinnacle_quotes(row)
    clock = pd.Timestamp(summary['generated_at_utc'])
    settings = cdc.run_settings(summary, config)
    strict = v28.timing_rule(settings) == v28.TIMING_RULE_CUTOFF
    models = v28.correction_models(settings, nm.load(settings['cagey_model_version']))
    out = {}
    with v27.totals_fallback_scope(v27.recorded_totals_fallback(summary)):
        fit, info = v27.market_fit(pin, clock, strict)
        for name in ('D_pow2', 'D'):
            _, model, method, grid_fit, grid_info, fallback = v28.cagey_basis(name, models, pin, fit, info, clock, strict)
            context = None if fallback else v28.corrected_context(pin, grid_fit, grid_info, model, method)
            if context is not None:
                out[name] = (np.asarray(context['margins'], int), np.asarray(context['probs'], float),
                             np.asarray(context['uncorrected_probs'], float))
    return out


@lru_cache(maxsize=1)
def _summaries() -> dict:
    """Every archived run's selection summary, read once per worker."""
    import research_monitoring as rm
    return rm.run_summaries(DATA_ROOT)


def _capture(args):
    path, keys = args
    warnings.filterwarnings('ignore')
    import evaluation_harness as eh
    import performance_tracking as pt
    import price_edge_cagey_shortlist as v28
    from research_calibration_fix import on_support
    meta, rows, value = pt.load_snapshot(Path(path))
    summary = _summaries().get(meta['generated_at_utc'])
    config = json.loads((REPO / 'cagey_correction_config.json').read_text(encoding='utf-8'))
    tier = Path(path) / 'cagey_tier_shortlist.csv'
    lists = {}
    for name, frame in (('value', pd.DataFrame(value)),
                        ('cagey', pd.read_csv(tier, low_memory=False) if tier.exists() else pd.DataFrame())):
        for r in frame.to_dict('records'):
            lists.setdefault(pt.fixture_key(r), {}).setdefault(str(r.get('market')), set()).add(name)
    out = []
    for r in rows:
        key = pt.fixture_key(r)
        if key not in keys:
            continue
        kick = pd.to_datetime(r.get('kickoff_utc'), utc=True)
        try:
            views = _views(r, summary, config) if summary else {}
        except (ValueError, TypeError, KeyError):
            views = {}
        if not views:
            continue
        offers = [(o['side'], float(o['line']), float(o['price']), o['market'], sorted(lists.get(key, {}).get(o['market'], ())))
                  for o in eh.scoped_offers(r, kick, pd.Timestamp(meta['generated_at_utc'])) if o['group'] == 'Asian handicap']
        out.append({'fixture_key': key, 'league': r['league'], 'scope': v28.correction_scope(r['league']),
                    'home_team': r['home_team'], 'away_team': r['away_team'], 'kickoff': str(kick),
                    'generated': meta['generated_at_utc'], 'snapshot': Path(path).name,
                    'views': {n: (on_support(m, c), on_support(m, u)) for n, (m, c, u) in views.items()}, 'offers': offers})
    return out


def captures(cache: Path, workers: int, championship: bool = False, window: Optional[tuple] = None) -> dict:
    """`championship`: capture_allowed. `window`: (league names, first kickoff, last kickoff exclusive) to keep only those
    matches of the allowed ones."""
    folders = [str(p.parent) for p in (DATA_ROOT / 'performance' / 'snapshots').glob('*/metadata.json')
               if not p.parent.name.startswith('.')]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        runs = {}
        for part in pool.map(partial(_keys_of, championship=championship, window=window), folders, chunksize=4):
            for key, made, path, _ in part:
                runs.setdefault(key, []).append((pd.Timestamp(made), path))
        waiting = {k: [p for _, p in sorted(v, reverse=True)] for k, v in runs.items()}
        found, last_run = {}, 0
        for turn in range(max((len(v) for v in waiting.values()), default=0)):  # the last run first, then earlier ones
            jobs = {}
            for key, paths in waiting.items():
                if key not in found and len(paths) > turn:
                    jobs.setdefault(paths[turn], set()).add(key)
            if not jobs:
                break
            for part in pool.map(_capture, sorted(jobs.items(), key=lambda j: -len(j[1]))):
                found.update({f['fixture_key']: f for f in part})
            last_run = last_run or len(found)
    found = sorted(found.values(), key=lambda f: (f['kickoff'], f['fixture_key']))
    result = {'fixtures': found, 'matches': len(runs), 'from_last_run': last_run}
    pickle.dump(result, open(cache, 'wb'), protocol=5)
    return {'matches': len(runs), 'with_grid': len(found), 'from_last_run': last_run,
            'domestic': sum(f['scope'] == 'domestic' for f in found),
            'european': sum(f['scope'] != 'domestic' for f in found)}


# ---------------------------------------------------------------------------
# Part A: how the market no-loss is made
# ---------------------------------------------------------------------------

LIVE_GAP, LIVE_PICKS = 4.3, 268  # published weekly report, 21 Dec 2026: master, predicted 78.9%, hit rate 83.2%


def today_lines(o: pd.DataFrame, high: float = 1.50) -> pd.Series:
    """The offers today's lists may take."""
    return o.mkt.eq('AH') & (o.price > 1.20) & (o.price <= high) & ~((o.line < 0) & (np.abs(o.line % 1) > 1e-9))


def auc(p, y) -> float:
    p, y = np.asarray(p, float), np.asarray(y, bool)
    n1 = int(y.sum())
    if n1 in (0, len(y)):
        return float('nan')
    ranks = pd.Series(p).rank().to_numpy()
    return float((ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1)))


def perfect_auc(p, sims: int = SAMPLES, size: Optional[int] = None) -> dict:
    """AUC of ratings that are exactly right: outcomes drawn from the ratings themselves."""
    rng, p = np.random.default_rng(SEED), np.asarray(p, float)
    out = np.empty(sims)
    ranks = pd.Series(p).rank().to_numpy()
    for i in range(sims):
        if size is None:
            q, r = p, ranks
        else:
            q = p[rng.integers(0, len(p), size)]
            r = pd.Series(q).rank().to_numpy()
        y = rng.random(len(q)) < q
        n1 = y.sum()
        out[i] = (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(q) - n1))
    return {'mean': float(out.mean()), 'low': float(np.quantile(out, .025)), 'high': float(np.quantile(out, .975))}


def ladder_compare(cap: Mapping) -> pd.DataFrame:
    """A1: per quoted handicap pair, Pinnacle's own margin-free share and the grid's (points), both sides."""
    import market_implied as mi
    masses, rows = {}, []
    for i, f in enumerate(cap['fixtures']):
        name = 'D_pow2' if f['scope'] == 'domestic' and 'D_pow2' in f['views'] else 'D' if 'D' in f['views'] else None
        if name is None:
            continue
        method = mi.DEVIG_POWER if name == 'D_pow2' else mi.DEVIG_PROPORTIONAL
        corrected, raw = f['views'][name]
        settled = ladder_mass(np.asarray(corrected)[None])
        plain = figures(ladder_mass(np.asarray(f['views']['D'][1])[None]), 1.)['share'] if 'D' in f['views'] else None
        mass = {k: figures(ladder_mass(np.asarray(v)[None]), 1.) for k, v in (('corrected', corrected), ('raw', raw))}
        prices = {(s, l): (p, m, who) for s, l, p, m, who in f['offers']}
        pairs = [(l, p, prices[('away', -l)][0]) for (s, l), (p, _, _) in prices.items()
                 if s == 'home' and ('away', -l) in prices]
        if not pairs:
            continue
        main_line = min(pairs, key=lambda x: abs(x[1] - x[2]))[0]
        for l, ph, pa in pairs:
            if not -3 <= l <= 3 or not 1 <= 1 / ph + 1 / pa <= 1.12:
                continue
            own_home = mi.devig_two_way(ph, pa, method=method)[0]
            plain_home = mi.devig_two_way(ph, pa, method=mi.DEVIG_PROPORTIONAL)[0]
            for si, side, line, price, own in ((0, 'home', l, ph, own_home), (1, 'away', -l, pa, 1 - own_home)):
                j = int(round((line + 3) * 4))
                who = prices[(side, line)][2]
                rows.append({'match': i, 'league': f['league'], 'scope': f['scope'], 'grid': name, 'side': side,
                             'line': line, 'price': price, 'distance': abs(l - main_line), 'own': own,
                             'raw': 100 * (mass['raw']['share'][0, si, j] - own),
                             'corrected': 100 * (mass['corrected']['share'][0, si, j] - own),
                             'corrected_proportional': 100 * (mass['corrected']['share'][0, si, j]
                                                              - (plain_home if si == 0 else 1 - plain_home)),
                             'plain': np.nan if plain is None else
                             100 * (plain[0, si, j] - (plain_home if si == 0 else 1 - plain_home)),
                             'nl': mass['corrected']['nl'][0, si, j], 'refund': settled['push'][0, si, j],
                             'nominated': bool(who), 'by': '+'.join(who)})
    return pd.DataFrame(rows)


def match_mean(frame: pd.DataFrame, column: str) -> dict:
    """Mean with a match-clustered 95% interval, mean absolute and 95th percentile of the absolute difference."""
    if frame.empty:
        return {'lines': 0, 'matches': 0}
    code, names = pd.factorize(frame.match)
    top, n = np.bincount(code, frame[column]), np.bincount(code)
    draws = np.random.default_rng(SEED).integers(0, len(names), size=(SAMPLES, len(names)))
    means = top[draws].sum(1) / n[draws].sum(1)
    size = frame[column].abs()
    return {'lines': int(len(frame)), 'matches': int(len(names)), 'mean': float(frame[column].mean()),
            'low': float(np.quantile(means, .025)), 'high': float(np.quantile(means, .975)),
            'mean_absolute': float(size.mean()), 'p95_absolute': float(size.quantile(.95))}


def can_take(t: pd.DataFrame) -> pd.Series:
    """The ladder lines today's lists may take: odds above 1.20 and at most 1.50, no minus quarter or half line."""
    return (t.price > 1.20) & (t.price <= 1.50) & ~((t.line < 0) & (np.abs(t.line % 1) > 1e-9))


def safe_bar(e: pd.DataFrame) -> dict:
    """How many lines would cross the 0.75 bar on the line's own price. A share point moves no-loss by 1 - refund."""
    own = e.nl - e.corrected / 100 * (1 - e.refund)
    return {'lines': int(((e.nl >= .75) != (own >= .75)).sum()), 'of': int(len(e)),
            'mean_no_loss_shift': 100 * float((own - e.nl).mean())}


def part_a1(cap: Mapping) -> dict:
    t = ladder_compare(cap)
    today = can_take(t)
    both = lambda f: {k: match_mean(f, k) for k in ('raw', 'corrected')}
    dom = t.scope.eq('domestic')
    out = {'nominated': both(t.loc[dom & t.nominated]), 'nominated_today_window': both(t.loc[dom & t.nominated & today]),
           'eligible_today': both(t.loc[dom & today]), 'all_lines': both(t.loc[dom]),
           'european_nominated': both(t.loc[~dom & t.nominated]), 'european_eligible_today': both(t.loc[~dom & today]),
           'by_line_side': {}, 'by_line': {}, 'by_distance': {}, 'by_league': {}, 'by_odds': {}}
    e = t.loc[dom & today]
    kinds = np.select([e.line > 0, e.line == 0], ['plus lines', 'level (0)'], 'whole minus lines')
    for k, g in e.groupby(kinds):
        out['by_line_side'][k] = both(g)
    for k, g in e.groupby('line'):
        if g.match.nunique() >= 10:
            out['by_line'][f'{k:+.2f}'] = both(g)
    for k, g in t.loc[dom].groupby('distance'):
        if k <= 1.5:
            out['by_distance'][f'{k:.2f}'] = both(g)
    for k, g in e.groupby('league'):
        out['by_league'][k] = both(g)
    for lo, hi in ((1.2, 1.3), (1.3, 1.4), (1.4, 1.5), (1.5, 1.75), (1.75, 2.1), (2.1, 3.), (3., 6.)):
        out['by_odds'][f'{lo:.2f}-{hi:.2f}'] = both(t.loc[dom & (t.price > lo) & (t.price <= hi)])
    out['crossing_the_safe_bar'] = safe_bar(e)
    # The same comparison when both sides remove the margin proportionally
    out['margin_removal'] = {k: {'proportional grid, own price proportional': match_mean(f.dropna(subset=['plain']), 'plain'),
                                 'corrected rating, own price proportional': match_mean(f, 'corrected_proportional'),
                                 'corrected rating, own price power': match_mean(f, 'corrected')}
                             for k, f in (('eligible today', e), ('nominated, today', e.loc[e.nominated]))}
    return out


def ties(cap: Mapping) -> dict:
    """How often two lines of one match share the same no-loss chance, so float noise can decide which is nominated."""
    n = shared = 0
    for f in cap['fixtures']:
        name = 'D_pow2' if 'D_pow2' in f['views'] and f['scope'] == 'domestic' else 'D'
        if name not in f['views']:
            continue
        nl = figures(ladder_mass(np.asarray(f['views'][name][0])[None]), 1.)['nl'][0]
        found = [nl[0 if s == 'home' else 1, int(round((l + 3) * 4))] for s, l, p, _, _ in f['offers']
                 if 1.2 < p <= 1.5 and -3 <= l <= 3 and not (l < 0 and abs(l % 1) > 1e-9)]
        if found:
            n += 1
            top = max(found)
            shared += sum(abs(x - top) < 1e-9 for x in found) > 1
    return {'matches': n, 'matches_with_a_tied_best_line': shared}


def tied_nominations() -> dict:
    """Archived domestic runs with kickoffs before 2 Dec 2026, no result read: where several lines of a match share the
    cagey tier's best no-loss chance, did the tier take the one its own tie-break (expected return) prefers?"""
    files = sorted((DATA_ROOT / 'raw' / 'shortlist_history').glob('conservative_decisions_202611*.csv.gz'))
    columns = ['league', 'fixture_id', 'kickoff_utc', 'market', 'cagey_tier_decision', 'cagey_market_group',
               'cagey_no_loss_probability', 'cagey_expected_return', 'evaluated_at_utc']
    tied = best = groups = 0
    lost_return = []
    for path in files:
        f = pd.read_csv(path, low_memory=False)
        if not set(columns) <= set(f.columns):
            continue
        f = f.loc[f.cagey_tier_decision.isin(['SHORTLISTED', 'NOT_SELECTED']) & ~f.league.isin(EUROPE)
                  & (pd.to_datetime(f.kickoff_utc, utc=True) < LIVE_DOMESTIC_END), columns]
        for _, g in f.groupby(['fixture_id', 'cagey_market_group']):
            top = g.loc[g.cagey_no_loss_probability >= g.cagey_no_loss_probability.max() - 1e-9]
            chosen = top.loc[top.cagey_tier_decision.eq('SHORTLISTED')]
            if chosen.empty:
                continue
            groups += 1
            if len(top) > 1:
                tied += 1
                short = float(top.cagey_expected_return.max() - chosen.cagey_expected_return.iloc[0])
                best += short < 1e-9
                lost_return.append(100 * short)
    return {'nominations': groups, 'tied': tied, 'tied_and_best_return_taken': best,
            'mean_expected_return_given_up': float(np.mean(lost_return)) if lost_return else None}


def gap_stats(f: pd.DataFrame, weeks: Weeks, part: str = 'a') -> dict:
    """Actual minus predicted no-loss, points."""
    return {'offers': int(len(f)), 'matches': int(f.fi.nunique()), 'predicted': 100 * float(f.c_nl.mean()),
            'actual': 100 * float(1 - f.lost.mean()),
            'gap': interval(*weeks.mean(f.week, (1 - f.lost) - f.c_nl), part, 100)}


def contrast(f: pd.DataFrame, first: pd.Series, weeks: Weeks, part: str = 'a') -> dict:
    v = (1 - f.lost) - f.c_nl
    a, sa = weeks.mean(f.week[first], v[first])
    b, sb = weeks.mean(f.week[~first], v[~first])
    return interval(a - b, sa - sb, part, 100)


def with_weeks(table: Mapping) -> pd.DataFrame:
    o, fx = table['offers'], table['fixtures']
    out = o.copy()
    if 'pre_home_share' in fx:  # chain C: the quoted pair's own margin-free share at both quote times
        now = (1 / fx.ah_home_price) / (1 / fx.ah_home_price + 1 / fx.ah_away_price)
        change = 100 * (now - fx.pre_home_share).to_numpy()[out.fi]
        out['same_main_line'] = (fx.pre_ah_line == fx.ah_line).to_numpy()[out.fi]
        out['real_move'] = np.where(out.real.astype(bool), change * out.side, np.nan)
    for c in ('week', 'phase', 'league', 'day', 'home_favourite', 'fixture_key'):
        out[c] = fx[c].to_numpy()[out.fi]
    return out


def part_a2(table: Mapping) -> dict:
    o = with_weeks(table)
    o = o.loc[o.mkt.eq('AH')]
    sides = {'favourite': lambda f: pd.Series(np.where(f.side > 0, f.home_favourite, ~f.home_favourite), f.index).astype(bool),
             'home': lambda f: f.side > 0, 'plus line': lambda f: f.line > 0}
    sets = {'today (1.20-1.50)': o.loc[today_lines(o)], 'to 2.00': o.loc[today_lines(o, 2.)],
            'quoted main line': o.loc[o.real.astype(bool)]}
    weeks, out = phase_weeks(table['fixtures']), {}
    for name, frame in sets.items():
        out[name] = {}
        for p in PHASES:
            f = frame.loc[frame.phase.eq(p)]
            entry = {'all': gap_stats(f, weeks[p])}
            for label, rule in sides.items():
                first = rule(f)
                entry[label] = {'yes': gap_stats(f[first], weeks[p]), 'no': gap_stats(f[~first], weeks[p]),
                                'difference': contrast(f, first, weeks[p])}
            out[name][p] = entry
    return out


def rolling_gaps(picks: pd.DataFrame, size: int = LIVE_PICKS) -> dict:
    v = 100 * ((1 - picks.lost) - picks.c_nl).to_numpy(float)
    total = np.concatenate([[0], np.cumsum(v)])
    gaps = (total[size:] - total[:-size]) / size
    return {'windows': int(len(gaps)), 'independent_windows': len(v) // size, 'mean': float(gaps.mean()),
            'low': float(np.quantile(gaps, .025)), 'high': float(np.quantile(gaps, .975)), 'max': float(gaps.max()),
            'share_at_least_live': float((gaps >= LIVE_GAP).mean()), 'share_either_sign': float((np.abs(gaps) >= LIVE_GAP).mean())}


def part_a3(chains: Mapping[str, pd.DataFrame], fixtures: pd.DataFrame) -> dict:
    out = {}
    for name, picks in chains.items():
        s = picks.copy()
        year = pd.to_datetime(s.day)
        s['season'] = np.where(year.dt.month >= 7, year.dt.year, year.dt.year - 1)
        whole = Weeks(fixtures.week)
        out[name] = {'by_phase': {p: gap_stats(g, whole) for p, g in s.groupby('phase')},
                     'by_season': {f'{k}/{(k + 1) % 100:02d}': gap_stats(g, whole) for k, g in s.groupby('season')},
                     'by_league': {f'{k} | {p}': gap_stats(g, whole) for (k, p), g in s.groupby(['league', 'phase'])},
                     'rolling': rolling_gaps(s.sort_values(['day', 'rank']))}
        z = LIVE_GAP / 100 / math.sqrt(.789 * .211 / LIVE_PICKS)
        out[name]['chance_if_calibrated'] = 1 - NormalDist().cdf(z)
    return out


def live_picks(name: str, domestic_before: bool = True) -> pd.DataFrame:
    """Graded Asian handicap picks of a committed pick file: domestic kickoffs before 2 Dec 2026, all UCL/UEL."""
    f = pd.read_csv(DATA_ROOT / 'performance' / 'price_edge_v27' / (f'{name}_picks.csv' if name else 'picks.csv'), low_memory=False)
    kick = pd.to_datetime(f.kickoff_utc, utc=True)
    europe = f.league.isin(EUROPE)
    f = f.loc[(~europe & (kick < LIVE_DOMESTIC_END)) | (europe & (kick >= EUROPE_START))].copy()
    f = f.loc[f.market.astype(str).str.startswith('Asian Handicap ')]
    f['profit_units'] = pd.to_numeric(f.unit_profit, errors='coerce')
    f = f.loc[f.profit_units.notna()]
    f['lost'] = (f.profit_units < -TOL).astype(int)
    f['ret'] = f.profit_units
    f['kick'] = pd.to_datetime(f.kickoff_utc, utc=True)
    f['week'] = [f'{d.isocalendar().year}-W{d.isocalendar().week:02d}' for d in f.kick]
    f['european'] = f.league.isin(EUROPE)
    return f


def part_a4(chains: Mapping[str, pd.DataFrame], table: Mapping) -> dict:
    out = {}
    for name, picks in chains.items():
        out[name] = {}
        for p, g in picks.groupby('phase'):
            out[name][p] = {'picks': int(len(g)), 'auc': auc(g.c_nl, 1 - g.lost), 'perfect': perfect_auc(g.c_nl),
                            'perfect_at_live_size': perfect_auc(g.c_nl, size=LIVE_PICKS),
                            'rating_sd': 100 * float(g.c_nl.std()),
                            'middle_90': [100 * float(g.c_nl.quantile(q)) for q in (.05, .95)]}
    o = with_weeks(table)
    o = o.loc[o.mkt.eq('AH') & (o.price > 1.20) & (o.price <= 2.)]
    out['every offer, 1.20-2.00'] = {p: {'picks': int(len(g)), 'auc': auc(g.c_nl, 1 - g.lost), 'perfect': perfect_auc(g.c_nl, 100),
                                         'rating_sd': 100 * float(g.c_nl.std())} for p, g in o.groupby('phase')}
    live = live_picks('master_shortlist')
    live = live.loc[~live.european]
    rating = pd.to_numeric(live.ranking_no_loss_probability if 'ranking_no_loss_probability' in live else live.cagey_no_loss_probability, errors='coerce')
    ok = rating.notna()
    out['live before 2 Dec, domestic'] = {'picks': int(ok.sum()), 'auc': auc(rating[ok], 1 - live.lost[ok]),
                                          'perfect': perfect_auc(rating[ok]), 'rating_sd': 100 * float(rating[ok].std())}
    return out


def log_loss(p, y) -> np.ndarray:
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    return -np.where(np.asarray(y, bool), np.log(p), np.log(1 - p))


def part_a5(tables: Mapping, early: pd.DataFrame, late: pd.DataFrame) -> dict:
    o, out = with_weeks(tables['P']), {}
    weeks = phase_weeks(tables['P']['fixtures'])
    sets = {'every eligible line': o.loc[today_lines(o) & o.close_nl.notna()], 'early master picks': early.loc[early.close_nl.notna()]}
    for name, frame in sets.items():
        out[name] = {}
        for p, f in frame.groupby('phase'):
            d = log_loss(f.c_nl, 1 - f.lost) - log_loss(f.close_nl, 1 - f.lost)
            moved = 100 * (f.close_nl - f.c_nl)
            fell = f.close_nl < .75
            out[name][p] = {'offers': int(len(f)), 'log_loss_early': float(log_loss(f.c_nl, 1 - f.lost).mean()),
                            'log_loss_close': float(log_loss(f.close_nl, 1 - f.lost).mean()),
                            'cost': interval(*weeks[p].mean(f.week, d), 'a'), 'rating_change_mean': float(moved.mean()),
                            'rating_change_sd': float(moved.std()), 'fell_below_safe_bar': 100 * float(fell.mean()),
                            'lost_if_fell': 100 * float(f.lost[fell].mean()) if fell.any() else None,
                            'lost_if_not': 100 * float(f.lost[~fell].mean()),
                            'price_against_close': 100 * float((f.price * f.close_share - 1).mean()),
                            'auc_early': auc(f.c_nl, 1 - f.lost), 'auc_close': auc(f.close_nl, 1 - f.lost)}
    out['chain'] = {}
    for p in PHASES:
        a, b = early.loc[early.phase.eq(p)], late.loc[late.phase.eq(p)]
        out['chain'][p] = {'early': loss_stats(a, weeks[p], day_frame(tables['P']['fixtures'], p), 'a'),
                           'late': loss_stats(b, weeks[p], day_frame(tables['C']['fixtures'], p), 'a'),
                           'difference': paired(a, b, weeks[p], 'a')}
    return out


def trace(cap: Mapping) -> dict:
    """One archived domestic match, recomputed step by step and compared with the run's stored master row."""
    import cagey_drift_check as cdc
    import market_implied as mi
    import narrow_margin as nm
    import performance_tracking as pt
    import price_edge_shortlist as v27
    for f in reversed([x for x in cap['fixtures'] if x['scope'] == 'domestic' and 'D_pow2' in x['views']]):
        folder = DATA_ROOT / 'performance' / 'snapshots' / f['snapshot']
        master = pd.read_csv(folder / 'master_shortlist.csv', low_memory=False)
        if 'new_master_decision' not in master:
            continue
        rows = [r for r in master.to_dict('records') if pt.fixture_key(r) == f['fixture_key']
                and r['new_master_decision'] == 'SHORTLISTED' and str(r['market']).startswith('Asian Handicap ')
                and r.get('new_master_tier') == 'safe' and 1.2 < float(r['offered_decimal_odds']) <= 1.5]
        if not rows:
            continue
        pick = rows[0]
        _, forecasts, _ = pt.load_snapshot(folder)
        row = next(r for r in forecasts if pt.fixture_key(r) == f['fixture_key'])
        pin = v27.pinnacle_quotes(row)
        hda = pin['h2h'][:3]
        corrected, raw = f['views']['D_pow2']
        side, line = str(pick['handicap_side']), float(pick['handicap_line'])
        si, j = 0 if side == 'home' else 1, int(round((line + 3) * 4))
        mass = {k: v[0, si, j] for k, v in ladder_mass(np.asarray(corrected)[None]).items()}
        rawmass = {k: v[0, si, j] for k, v in ladder_mass(np.asarray(raw)[None]).items()}
        tail = lambda d, k: float(np.asarray(d)[np.abs(SUPPORT) >= k].sum())
        nl = float(mass['win'] + mass['half_win'] + mass['push'])
        return {'match': f"{f['home_team']} v {f['away_team']}", 'league': f['league'], 'kickoff': f['kickoff'],
                'run': f['generated'], 'snapshot': f['snapshot'],
                'quotes': {k: [x for x in v if not isinstance(x, str)] if v is not None else None for k, v in pin.items()
                           if k in ('h2h', 'ou25', 'ah', 'totals')},
                'margin_free_1x2_power': [float(x) for x in mi.devig_three_way(*hda, method='power')],
                'overround_1x2': 100 * (sum(1 / x for x in hda) - 1),
                'grid_2plus_3plus': [tail(raw, 2), tail(raw, 3)], 'corrected_2plus_3plus': [tail(corrected, 2), tail(corrected, 3)],
                'grid_home_draw_away': [float(np.asarray(raw)[SUPPORT > 0].sum()), float(np.asarray(raw)[SUPPORT == 0].sum()), float(np.asarray(raw)[SUPPORT < 0].sum())],
                'corrected_home_draw_away': [float(np.asarray(corrected)[SUPPORT > 0].sum()), float(np.asarray(corrected)[SUPPORT == 0].sum()), float(np.asarray(corrected)[SUPPORT < 0].sum())],
                'bet': pick['market'], 'odds': float(pick['offered_decimal_odds']),
                'settlement_corrected': {k: float(v) for k, v in mass.items()}, 'no_loss_grid': float(rawmass['win'] + rawmass['half_win'] + rawmass['push']),
                'no_loss_recomputed': nl, 'no_loss_stored': float(pick['ranking_no_loss_probability']),
                'difference': nl - float(pick['ranking_no_loss_probability']), 'rank': int(pick['new_master_rank'])}
    raise ValueError('no archived match to trace')


def stage_a(cache: Path, captures_path: Path, workers: int) -> dict:
    tables = pickle.load(open(cache, 'rb'))
    cap = pickle.load(open(captures_path, 'rb'))
    runs = run_variants(cache, [('today', 'C', {}), ('to 2.00, no skips', 'C', {'high': 2., 'minus_split': True, 'home': None, 'drift': None, 'gap': None}),
                                ('early', 'P', {'drift': None}), ('late', 'C', {'drift': None})], workers)
    chains = {k: runs[k] for k in ('today', 'to 2.00, no skips')}
    out = {'rule': RULE, 'coverage': tables['coverage'], 'captures': {k: v for k, v in cap.items() if k != 'fixtures'},
           'trace': trace(cap), 'a1': part_a1(cap), 'ties': {**ties(cap), 'archived_nominations': tied_nominations()}, 'a2': part_a2(tables['C']),
           'a3': part_a3(chains, tables['C']['fixtures']), 'a4': part_a4(chains, tables['C']),
           'a5': part_a5(tables, runs['early'], runs['late'])}
    write('results_a.json', out)
    write_picks('picks_a5.csv.gz', {'early': runs['early'], 'late': runs['late']},
                ['chain', 'phase', 'week', 'day', 'league', 'home_team', 'away_team', 'side', 'line', 'price', 'c_nl', 'close_nl', 'lost', 'ret'])
    return out


# ---------------------------------------------------------------------------
# Part D: the filters
# ---------------------------------------------------------------------------

REMOVE_MARGIN = .5  # lost bets per 100
MIN_CHANGED = 30
SWEEPS = {'Odds floor': ('low', (1.10, 1.15, 1.20, 1.25, 1.30)),
          'Odds cap': ('high', (1.40, 1.45, 1.50, 1.55, 1.60, 1.70, 1.80, 2.00)),
          'Research-fill floor': ('fill_floor', (None, .70, .725, .75, .775, .80)),
          'Home preference': ('home', (None, .01, .02, .03, .04, .05, 1.)),
          'Price-drift skip': ('drift', (None, 2., 1.5, 1., .75, .5, .25)),
          'Research-gap skip': ('gap', (None, 8., 6., 5., 4., 3., 2.)),
          'Matches at most': ('target', (9, 12, 15, 18, 20, 10 ** 6)),
          'Safe bar': ('safe', (.70, .725, .75, .775, .80))}
FLOORS = (.75, .78, .80, .82)


def new_criteria(table: Mapping) -> dict:
    """D6's four criteria as changes to the chain; the overround limit is development's 90th percentile."""
    fx = table['fixtures']
    limit = float(fx.loc[fx.phase.eq('development'), 'overround'].quantile(.9))
    return {'N1 lower of two ratings': {'rank': 'lower'},
            'N2 quotes that disagree': {'skip': frozenset(fx.index[fx.residual.abs() >= 1.])},
            'N3 thin start of season': {'skip': frozenset(fx.index[(fx.home_played < 5) | (fx.away_played < 5)])},
            'N4 unsure market': {'skip': frozenset(fx.index[fx.overround > limit])}}, limit


def summary_of(picks: pd.DataFrame, fixtures: pd.DataFrame, weeks: Mapping, part: str) -> dict:
    return {p: loss_stats(picks.loc[picks.phase.eq(p)], weeks[p], day_frame(fixtures, p), part) for p in PHASES}


def compare(first: pd.DataFrame, second: pd.DataFrame, weeks: Mapping, part: str) -> dict:
    """first minus second: lost and return per 100, per period."""
    cut = lambda f, p: f.loc[f.phase.eq(p)]
    return {p: {'lost': paired(cut(first, p), cut(second, p), weeks[p], part),
                'return': paired(cut(first, p), cut(second, p), weeks[p], part, 'ret'),
                **changed(cut(first, p), cut(second, p))} for p in PHASES}


def rule_verdict(c: Mapping) -> str:
    dev = c['development']
    if min(dev['only_first']['picks'] + dev['only_second']['picks'], 10 ** 9) < MIN_CHANGED:
        return "can't be tested on history"
    return direction(dev['lost'], c['validation']['lost'])


def removable(c: Mapping, full: Mapping, without: Mapping) -> bool:
    """The REMOVE test: the chain without the rule loses at most half a bet per 100 more (upper 95% end) on
    development, no worse than that on validation, and does not cut picks."""
    worse = -c['development']['lost']['low']  # without minus full, upper end
    return bool(worse <= REMOVE_MARGIN and -c['validation']['lost']['value'] <= REMOVE_MARGIN
                and without['development']['picks_per_day'] >= full['development']['picks_per_day'] - 1e-9)


def tighten(c: Mapping, candidate: Mapping, full: Mapping) -> dict:
    checks = {'development clear of zero after the correction': c['development']['lost']['high_corrected'] < 0,
              'same direction on validation': c['validation']['lost']['value'] < 0,
              'median of nine picks on normal days': all(candidate[p].get('median_normal_day', 0) >= 9 for p in PHASES),
              'days with nine picks kept': all(candidate[p].get('normal_days_with_nine', 0) >= full[p]['normal_days_with_nine'] - 10
                                               for p in PHASES)}
    return {**{k: bool(v) for k, v in checks.items()}, 'TIGHTEN': bool(all(checks.values()))}


def logistic_weeks(x: np.ndarray, y, week, weeks: Weeks, part: str) -> list:
    """Logistic fit with whole weeks resampled (one Newton step from the full fit per resample)."""
    import a2_beyond_market as abm
    y = np.asarray(y, float)
    beta = abm.fit(x, y)
    q = 1 / (1 + np.exp(-(x @ beta)))
    code = np.array([weeks.code[w] for w in week])
    n, k = len(weeks.names), x.shape[1]
    score = np.stack([np.bincount(code, x[:, j] * (y - q), n) for j in range(k)], 1)
    info = np.stack([np.bincount(code, x[:, i] * x[:, j] * q * (1 - q), n) for i in range(k) for j in range(k)], 1)
    g, h = weeks.counts @ score, (weeks.counts @ info).reshape(-1, k, k)
    boot = beta + np.linalg.solve(h, g[:, :, None])[:, :, 0]
    return [interval(beta[j], boot[:, j], part) for j in range(k)]


def part_d3(table: Mapping, weeks: Mapping) -> dict:
    fx = table['fixtures']
    cfg = {**FULL, 'drift': None}
    nominated = flags(nominate(table['offers'], cfg), cfg)
    for c in ('week', 'phase'):
        nominated[c] = fx[c].to_numpy()[nominated.fi]
    o = with_weeks(table)
    eligible = o.loc[today_lines(o)]
    main = o.loc[o.mkt.eq('AH') & o.real.astype(bool) & o.same_main_line]
    sets = {'nominated, cagey rating': (nominated, 'c_nl', 'move'), 'nominated, Pinnacle rating': (nominated, 'm_nl', 'move'),
            'every eligible line': (eligible, 'c_nl', 'move'),
            'quoted main line unchanged, real quotes both times': (main, 'c_nl', 'real_move')}
    out = {}
    for name, (f, rating, move) in sets.items():
        out[name] = {}
        for p in PHASES:
            g = f.loc[f.phase.eq(p) & f[move].notna()]
            x = np.column_stack([np.ones(len(g)), logit(g[rating]), g[move]])
            fit = logistic_weeks(x, 1 - g.lost, g.week, weeks[p], 'd')
            bands = {}
            for label, lo, hi in (('2+ against', -99, -2), ('1 to 2 against', -2, -1), ('0.5 to 1 against', -1, -.5),
                                  ('up to 0.5 against', -.5, 0), ('up to 0.5 towards', 0, .5), ('0.5 to 1 towards', .5, 1),
                                  ('1+ towards', 1, 99)):
                b = g.loc[(g[move] > lo) & (g[move] <= hi)]
                if len(b):
                    v, s = weeks[p].mean(b.week, b.lost - (1 - b[rating]))
                    bands[label] = {'offers': int(len(b)), 'lost': 100 * float(b.lost.mean()),
                                    'predicted_lost': 100 * float(1 - b[rating].mean()), 'difference': interval(v, s, 'd', 100)}
            out[name][p] = {'offers': int(len(g)), 'rating_weight': fit[1], 'move_weight': fit[2], 'bands': bands,
                            'share_half_point_against': 100 * float((g[move] <= -.5 + TOL).mean()),
                            'move_sd': float(g[move].std())}
    return out


def part_d4(table: Mapping, full: pd.DataFrame, d1: Mapping) -> dict:
    """Which nominations each rule withdraws, from the pool with every rule off, and in the full chain."""
    open_cfg = {**FULL, 'low': 1.15, 'high': 2., 'minus_split': True, 'fill_floor': None, 'home': None, 'drift': None, 'gap': None}
    r = flags(nominate(table['offers'], open_cfg), {**FULL})
    split = (r.line < 0) & (np.abs(r.line % 1) > 1e-9)
    hit = {'Odds floor 1.20': r.price <= 1.20, 'Odds cap 1.50': r.price > 1.50, 'No minus quarter/half lines': split,
           'Research-fill floor 0.75': r.f_fill, 'Price-drift skip 0.5': r.f_drift, 'Research-gap skip 4': r.f_gap,
           'Safe bar 0.75 (step 1)': r.c_nl + TOL < .75}
    hit = {k: v.to_numpy(bool) for k, v in hit.items()}
    overlap = {a: {b: 100 * float((x & y).sum() / max(x.sum(), 1)) for b, y in hit.items() if b != a} for a, x in hit.items()}
    alone = {a: 100 * float((x & ~np.any([y for b, y in hit.items() if b != a], axis=0)).sum() / max(x.sum(), 1)) for a, x in hit.items()}
    lost = {a: {'withdrawn': int(x.sum()), 'lost': 100 * float(r.lost[x].mean()) if x.any() else None,
                'predicted_lost': 100 * float(1 - r.c_nl[x].mean()) if x.any() else None} for a, x in hit.items()}
    cfg = dict(FULL)
    today = flags(nominate(table['offers'], cfg), cfg)
    fires = {}
    for name, col in (('Research-fill floor 0.75', 'f_fill'), ('Price-drift skip 0.5', 'f_drift'), ('Research-gap skip 4', 'f_gap')):
        others = [c for c in ('f_fill', 'f_drift', 'f_gap') if c != col]
        fires[name] = {'nominations': int(len(today)), 'withdrawn': int(today[col].sum()),
                       'withdrawn_by_it_alone': int((today[col] & ~today[others].any(axis=1)).sum()),
                       'withdrawn_that_were_safe': int((today[col] & (today.c_nl >= .75)).sum())}
    per_day = full.groupby('day').size()
    fires['15 matches at most'] = {'days': int(len(per_day)), 'days_at_the_limit': int((per_day >= 15).sum())}
    return {'pool': int(len(r)), 'withdrawn': lost, 'overlap': overlap, 'only_this_rule': alone, 'in_the_full_chain': fires}


def part_d7(table: Mapping, full: pd.DataFrame) -> dict:
    o = with_weeks(table)
    fx = table['fixtures']
    normal = set(fx.loc[fx.n_day >= NORMAL_DAY, 'day'])
    o = o.loc[o.mkt.eq('AH') & o.day.isin(normal)]
    weeks, out = phase_weeks(fx), {}
    pools = {'odds above 1.20': o.loc[o.price > 1.20], "today's lines, 1.20-1.50": o.loc[today_lines(o)]}
    for p in PHASES:
        entry = {}
        for name, pool in pools.items():
            best = pool.loc[pool.phase.eq(p)].sort_values(['day', 'c_nl', 'price'], ascending=[True, False, False]).drop_duplicates('fi')
            for n in (9, 15):
                top = best.groupby('day').head(n)
                entry[f'{name}: best {n} a day'] = {'picks': int(len(top)), 'predicted_lost': 100 * float(1 - top.c_nl.mean()),
                                                     'lost': interval(*weeks[p].mean(top.week, top.lost), 'd', 100),
                                                     'mean_odds': float(top.price.mean())}
        m = full.loc[full.phase.eq(p) & full.day.isin(normal)]
        for name, f in (('master', m), ('master, first nine', m.loc[m['rank'] <= 9])):
            entry[name] = {'picks': int(len(f)), 'predicted_lost': 100 * float(1 - f.c_nl.mean()),
                           'lost': interval(*weeks[p].mean(f.week, f.lost), 'd', 100), 'mean_odds': float(f.price.mean())}
        out[p] = entry
    live = .0382
    share = 1 / (1.20 * (1 + live))
    refund = o.loc[(o.line > 0) & (np.abs(o.line % 1) < 1e-9) & (o.price > 1.20) & (o.price <= 1.25)]
    r = float((refund.c_nl - refund.c_pp).mean())
    out['arithmetic'] = {'odds': 1.20, 'margin': live, 'margin_free_share': share, 'lost_without_refund': 100 * (1 - share),
                         'typical_refund_chance': 100 * r, 'lost_with_refund': 100 * (1 - share) * (1 - r)}
    return out


def band_table(table: Mapping, weeks: Mapping) -> dict:
    """D2's second half: nominated safe offers (all skips off, odds 1.10-2.00) by band of each rule's own figure."""
    cfg = {**FULL, 'low': 1.10, 'high': 2., 'fill_floor': None, 'drift': None, 'gap': None}
    r = flags(nominate(table['offers'], cfg), cfg)
    r['week'], r['phase'] = (table['fixtures'][c].to_numpy()[r.fi] for c in ('week', 'phase'))
    r = r.loc[r.c_nl >= .70]
    cuts = {'odds': ('price', (1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.45, 1.50, 1.60, 2.00)),
            'price move (points)': ('move', (-9, -2, -1, -.75, -.5, -.25, 0, .5, 1, 9)),
            'research gap (points)': ('gap', (-40, -8, -4, -2, 0, 2, 4, 6, 8, 40)),
            'market no-loss': ('c_nl', (.70, .725, .75, .775, .80, .825, .85, .90))}
    out = {}
    for name, (col, edges) in cuts.items():
        out[name] = {}
        for lo, hi in zip(edges, edges[1:]):
            row = {}
            for p in PHASES:
                g = r.loc[r.phase.eq(p) & (r[col] > lo) & (r[col] <= hi)]
                if len(g) >= 20:
                    v, s = weeks[p].mean(g.week, g.lost - (1 - g.c_nl))
                    row[p] = {'offers': int(len(g)), 'lost': 100 * float(g.lost.mean()),
                              'predicted_lost': 100 * float(1 - g.c_nl.mean()), 'difference': interval(v, s, 'd', 100)}
            out[name][f'{lo:g} to {hi:g}'] = row
    return out


def stage_d(cache: Path, workers: int) -> dict:
    tables = pickle.load(open(cache, 'rb'))
    c, fx = tables['C'], tables['C']['fixtures']
    weeks = phase_weeks(fx)
    criteria, limit = new_criteria(c)
    jobs = [('full', 'C', {})] + [(f'without|{k}', 'C', v) for k, v in WITHOUT.items()]
    jobs += [(f'floor|{x}', 'C', {'fill': False, 'safe': x}) for x in FLOORS]
    jobs += [(f'new|{k}', 'C', v) for k, v in criteria.items()]
    jobs += [(f'sweep|{k}|{v}', 'C', {field: v}) for k, (field, values) in SWEEPS.items() for v in values if v != FULL[field]]
    jobs += [('pre|full', 'P', {'drift': None})] + [(f'pre|{k}', 'P', {'drift': None, **v}) for k, v in WITHOUT.items() if k != 'Price-drift skip 0.5']
    runs = run_variants(cache, jobs, workers)
    full = runs['full']
    stats = {k: summary_of(v, fx if not k.startswith('pre') else tables['P']['fixtures'], weeks if not k.startswith('pre')
                           else phase_weeks(tables['P']['fixtures']), 'd') for k, v in runs.items()}
    out = {'rule': RULE, 'full': stats['full'], 'd1': {}, 'd1_prematch': {}, 'd2': {}, 'd5': {}, 'd6': {'overround_limit': limit}}
    for k in WITHOUT:
        other = runs[f'without|{k}']
        found = compare(full, other, weeks, 'd')
        out['d1'][k] = {'without': stats[f'without|{k}'], 'full_minus_without': found, 'verdict': rule_verdict(found),
                        'removable': removable(found, stats['full'], stats[f'without|{k}'])}
        if f'pre|{k}' in runs:
            found = compare(runs['pre|full'], runs[f'pre|{k}'], phase_weeks(tables['P']['fixtures']), 'd')
            out['d1_prematch'][k] = {'without': stats[f'pre|{k}'], 'full_minus_without': found, 'verdict': rule_verdict(found)}
    out['prematch_full'] = stats['pre|full']
    for k, (field, values) in SWEEPS.items():
        out['d2'][k] = {str(v): stats['full'] if v == FULL[field] else stats[f'sweep|{k}|{v}'] for v in values}
    out['d2_bands'] = band_table(c, weeks)
    out['d3'] = part_d3(c, weeks)
    out['d4'] = part_d4(c, full, out['d1'])
    drop = [k for k, v in out['d1'].items() if v['removable']]
    if drop:
        together = {a: b for k in drop for a, b in WITHOUT[k].items()}
        joint = chain(c, **together)
        found = compare(full, joint, weeks, 'd')
        out['d4']['joint_drop'] = {'rules': drop, 'stats': summary_of(joint, fx, weeks, 'd'), 'full_minus_joint': found}
    by_tier = {}
    for t, g in full.groupby('tier'):
        by_tier[t] = summary_of(g, fx, weeks, 'd')
    out['d5'] = {'by_step': by_tier, 'floors': {}}
    out['d5']['safe_minus_fill'] = {p: paired(full.loc[full.phase.eq(p) & full.tier.eq('safe')], full.loc[full.phase.eq(p) & full.tier.ne('safe')], weeks[p], 'd') for p in PHASES}
    for x in FLOORS:
        found = compare(runs[f'floor|{x}'], full, weeks, 'd')
        out['d5']['floors'][str(x)] = {'stats': stats[f'floor|{x}'], 'minus_full': found, 'test': tighten(found, stats[f'floor|{x}'], stats['full'])}
    for k in criteria:
        found = compare(runs[f'new|{k}'], full, weeks, 'd')
        out['d6'][k] = {'stats': stats[f'new|{k}'], 'minus_full': found, 'test': tighten(found, stats[f'new|{k}'], stats['full'])}
    out['d7'] = part_d7(c, full)
    write('results_d.json', out)
    write_picks('picks_chain.csv.gz', {'full': full, **{f'without {k}': runs[f'without|{k}'] for k in WITHOUT},
                                       **{f'floor {x}': runs[f'floor|{x}'] for x in FLOORS}, **{k: runs[f'new|{k}'] for k in criteria}},
                ['chain', 'phase', 'week', 'day', 'league', 'home_team', 'away_team', 'mkt', 'side', 'line', 'price', 'tier', 'rank',
                 'c_nl', 'lost', 'ret'])
    write_picks('picks_master.csv.gz', {'full': full})
    return out


# ---------------------------------------------------------------------------
# FotMob facts for the past seasons (Parts E and B)
# ---------------------------------------------------------------------------

FOTMOB_FROM = pd.Timestamp('2023-08-01')
FACT_COLUMNS = ['fact_status', 'squad_log_ratio', 'home_rest', 'away_rest', 'home_last14', 'away_last14',
                'home_xi_vs_usual', 'away_xi_vs_usual', 'home_for', 'away_for']


def _facts_chunk(rows):
    """master_heads_up's FotMob entry and facts for each fixture at noon UTC on its match day, holdout matches never in
    the store (fotmob_phase10_heads_up_reliability.feature_builder)."""
    warnings.filterwarnings('ignore')
    import evaluation_harness as eh
    import fotmob_phase10_heads_up_reliability as fr
    import master_heads_up as hu
    import research_fotmob_v2 as rf
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    v2 = fr.feature_builder(cfg, REPO / '.football_cache')
    rule = json.loads((REPO / 'master_heads_up_config.json').read_text(encoding='utf-8'))['fotmob_facts']
    value = lambda x, *keys: _dig(x, keys)
    out = []
    for fi, league, home, away, date in rows:
        noon = (pd.Timestamp(date) + pd.Timedelta(hours=12)).to_pydatetime().replace(tzinfo=timezone.utc)
        referee = rf.stored_referee(v2.store, league, home, away, pd.Timestamp(date).date())
        got = v2.match(home, away, league, noon, referee=referee, families=hu.FOTMOB_FAMILIES)
        entry = hu.fotmob_entry(league, {'home': home, 'away': away}, got, None, referee,
                                None if referee else 'no referee stored', None)
        facts = {s: ';'.join(f for f, direction, _ in hu.fotmob_facts(entry, s, rule, {'home': home, 'away': away})['items']
                             if direction == 'for') if entry.get('status') in (hu.COMPUTED, hu.STALE) else ''
                 for s in ('home', 'away')}
        fresh = {s: not value(got, s, 'stale') for s in ('home', 'away')}
        side = lambda s, *keys: value(got, s, *keys) if fresh[s] else None
        out.append((fi, entry.get('status') if all(fresh.values()) else 'stale', value(entry, 'match', 'squad_log_value_ratio'),
                    side('home', 'rest', 'days_since_last_match'), side('away', 'rest', 'days_since_last_match'),
                    side('home', 'rest', 'matches_last_14_days'), side('away', 'rest', 'matches_last_14_days'),
                    value(entry, 'home', 'xi_value_vs_usual') if fresh['home'] else None,
                    value(entry, 'away', 'xi_value_vs_usual') if fresh['away'] else None, facts['home'], facts['away']))
    return out


def _dig(x, keys):
    for k in keys:
        if not isinstance(x, Mapping):
            return None
        x = x.get(k)
    return x


def add_facts(tables: dict, workers: int) -> dict:
    """Adds FACT_COLUMNS to both chains' fixtures (matches from 1 Aug 2023; none before)."""
    fx = tables['C']['fixtures']
    rows = [(i, r.league, r.home_team, r.away_team, r.date) for i, r in fx.iterrows() if r.date >= FOTMOB_FROM]
    rows.sort(key=lambda r: (r[1], r[4]))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        got = [x for part in pool.map(_facts_chunk, [rows[i::workers] for i in range(workers)]) for x in part]
    frame = pd.DataFrame(got, columns=['fi', *FACT_COLUMNS]).set_index('fi')
    frame.insert(0, 'fixture_key', fx.fixture_key.loc[frame.index])
    by_key = frame.set_index('fixture_key')
    for which in ('C', 'P'):
        f = tables[which]['fixtures']
        for c in FACT_COLUMNS:
            f[c] = f.fixture_key.map(by_key[c])
    return {'fixtures': len(frame), 'status': frame.fact_status.value_counts().to_dict(),
            'home_for': frame.home_for.str.get_dummies(';').sum().to_dict(), 'away_for': frame.away_for.str.get_dummies(';').sum().to_dict()}


# ---------------------------------------------------------------------------
# Part E: Lucky picks
# ---------------------------------------------------------------------------

DRAWS, VARIANT_DRAWS = 200, 100
LUCKY = 'lucky-picks-v10'


def lucky_records(table: Mapping, **changes) -> dict:
    """{day: the master rows of that day as the live master file holds them (every nomination, the picks ranked)}."""
    cfg = {**FULL, **changes}
    rows = flags(nominate(table['offers'], cfg), cfg)
    picks = select(rows, table['fixtures'], cfg)
    fx = table['fixtures'].loc[rows.fi]
    home = rows.side.to_numpy() > 0
    facts = np.where(home, fx.home_for.fillna('').to_numpy(), fx.away_for.fillna('').to_numpy()) if 'home_for' in fx else ''
    f = pd.DataFrame({
        'pick': rows.index, 'kickoff_utc': [f'{d}T12:00:00Z' for d in fx.day.astype(str)], 'day': fx.day.to_numpy(),
        'league': fx.league.to_numpy(), 'home_team': fx.home_team.to_numpy(), 'away_team': fx.away_team.to_numpy(),
        'market': [market(m, s, x) for m, s, x in zip(rows.mkt, rows.side, rows.line)], 'bookmaker': 'Pinnacle',
        'offered_decimal_odds': rows.price.to_numpy(), 'in_value_shortlist': rows.in_value.to_numpy(),
        'in_cagey_tier': rows.in_cagey.to_numpy(), 'cagey_no_loss_probability': rows.c_nl.to_numpy(),
        'research_no_loss_probability': rows.r_nl.to_numpy(), 'ranking_no_loss_probability': rows.rating.to_numpy(),
        'both_agree': rows.both_agree.to_numpy(), 'gap_points': rows.gap.to_numpy(), 'heads_up_for': facts,
        'new_master_price_move_points': rows.move.to_numpy() if 'move' in rows else np.nan})
    f['new_master_rank'] = f.pick.map(picks['rank'])
    f['new_master_decision'] = np.where(f.new_master_rank.notna(), 'SHORTLISTED', 'NOT_SHORTLISTED')
    return {day: g for day, g in f.groupby('day', sort=True) if g.new_master_rank.notna().any()}


def lucky_config(changes: Mapping) -> dict:
    """lucky-picks-v10's own config with a variant's changes."""
    import lucky_picks as lp
    config = lp.tiered_config(lp.load_config(), LUCKY)
    rule = dict(config['tiers'])
    config = {**config, 'tiers': rule}
    if 'home' in changes:
        rule[lp.HOME] = changes['home']
    if 'drift' in changes:
        rule[lp.SAFETY] = {**rule[lp.SAFETY], 'max_price_move_against': changes['drift']}
    if 'facts' in changes:
        config['weights'] = {**config['weights'], 'facts_for': []}
    if 'picks' in changes:
        rule['picks'] = changes['picks']
    if 'pool' in changes:
        rule['extra_pool_picks'] = changes['pool']
    if changes.get('one_pool'):
        rule[lp.HOME] = None
    return config


def _lucky_day(job):
    """(day, draws) for one variant: draws is an array (seed, pick, bet), and the offers drawn from."""
    import hashlib
    import lucky_picks as lp
    day, frame, changes, seeds = job
    config = lucky_config(changes)
    if changes.get('agree') is False:
        frame = frame.assign(both_agree=False)
    inside, _ = lp.candidates(frame, config)
    if changes.get('plus') is False:  # the line groups of a tier drawn as one
        inside = [{**r, 'lucky_draw_group': r['lucky_draw_group'].replace(' other', ' plus')} for r in inside]
    if changes.get('one_pool'):  # no draw groups: every safe pick in one pool, best rating first
        inside = [{**r, 'lucky_draw_group': r['lucky_draw_group'] if r['lucky_draw_group'] == lp.FILL else lp.RESEARCH_BACKED}
                  for r in inside]
    slots, legs = int(config['tiers']['picks']), int(config['tiers'][lp.SAFETY]['bet_legs'])
    out = []
    for s in range(seeds):
        run_seed = hashlib.sha256(f'pipeline-tightening|{day}|{s}'.encode()).hexdigest()
        chosen = lp.bets(lp._tier_stage(inside, slots, run_seed, config), run_seed, legs)
        out += [(s, r['pick'], r['lucky_bet']) for r in chosen]
    skipped = int(frame.new_master_rank.notna().sum()) - len(inside)
    return day, np.array(out, dtype=np.int64).reshape(-1, 3), skipped


def lucky_draws(jobs: Sequence[tuple], workers: int) -> dict:
    """{variant: frame of (day, seed, pick, bet)} for (variant, records, changes, seeds) jobs, and offers skipped."""
    flat = [(name, (day, frame, changes, seeds)) for name, records, changes, seeds in jobs for day, frame in records.items()]
    out, skipped = {}, {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for (name, job), (day, a, n) in zip(flat, pool.map(_lucky_day, [j for _, j in flat], chunksize=40)):
            out.setdefault(name, []).append(pd.DataFrame(a, columns=['seed', 'pick', 'bet']).assign(day=day))
            skipped[name] = skipped.get(name, 0) + n
    return {k: pd.concat(v, ignore_index=True) for k, v in out.items()}, skipped


def leg_outcomes(o: pd.DataFrame) -> tuple:
    """(chances, returns) of each offer's five results (won, half won, refunded, half lost, lost) as the market view
    sees them: solved from its no-loss, chance of profit and expected return (minus quarter lines are never picked)."""
    nl, pp, er, price = (o[c].to_numpy(float) for c in ('c_nl', 'c_pp', 'c_er', 'price'))
    line = o.line.to_numpy(float)
    quarter = np.abs((line * 2) % 1) > 1e-9
    half_win = quarter & (np.abs(line % 1 - .25) < 1e-9)
    half_loss = quarter & ~half_win
    p = np.zeros((len(o), 5))
    p[:, 0], p[:, 2], p[:, 4] = pp, nl - pp, 1 - nl
    h = np.clip((nl * (price - 1) - (1 - nl) - er) * 2 / (price - 1), 0, nl)  # er = (w + h/2)(o-1) - lost
    p[half_win, 1], p[half_win, 0], p[half_win, 2] = h[half_win], (nl - h)[half_win], 0
    q = np.clip(2 * (er - nl * (price - 1) + (1 - nl)), 0, 1 - nl)  # er = nl(o-1) - half lost/2 - lost
    p[half_loss, 3], p[half_loss, 4], p[half_loss, 0], p[half_loss, 2] = q[half_loss], (1 - nl - q)[half_loss], nl[half_loss], 0
    returns = np.stack([price, (1 + price) / 2, np.ones(len(o)), np.full(len(o), .5), np.zeros(len(o))], 1)
    return p, returns


def bet_table(draws: pd.DataFrame, offers: pd.DataFrame) -> pd.DataFrame:
    """One row per (day, seed, bet): legs, what one unit returned, lost, and the chance of losing the market view gives."""
    used = np.unique(draws.pick)
    o = offers.loc[used]
    chance, back = leg_outcomes(o)
    at = np.searchsorted(used, draws.pick.to_numpy())
    result = 1 + o.ret.to_numpy(float)  # a leg's own return on one unit
    d = draws.assign(mult=result[at], at=at).sort_values(['day', 'seed', 'bet'], kind='stable')
    key = d.groupby(['day', 'seed', 'bet'], sort=False)
    out = key.agg(legs=('at', 'size'), back=('mult', 'prod')).reset_index()
    pos = key.cumcount().to_numpy()
    group = key.ngroup().to_numpy()
    legs = np.full((len(out), int(pos.max()) + 1), -1)
    legs[group, pos] = d['at'].to_numpy()
    legs, which = np.unique(np.sort(legs, axis=1), axis=0, return_inverse=True)  # each distinct bet priced once
    p, m = np.ones((len(legs), 1)), np.ones((len(legs), 1))
    for j in range(legs.shape[1]):
        has = legs[:, j] >= 0
        pj, mj = np.tile([1., 0, 0, 0, 0], (len(legs), 1)), np.ones((len(legs), 5))
        pj[has], mj[has] = chance[legs[has, j]], back[legs[has, j]]
        p = (p[:, :, None] * pj[:, None, :]).reshape(len(legs), -1)
        m = (m[:, :, None] * mj[:, None, :]).reshape(len(legs), -1)
    which = which.reshape(-1)
    out['chance'] = (p * (m < 1 - 1e-6)).sum(1)[which]
    out['expected'] = ((p * m).sum(1) - 1)[which]
    out['lost'] = (out.back < 1 - 1e-6).astype(int)
    out['ret'] = out.back - 1
    return out


def per_day(frame: pd.DataFrame, week: Mapping, columns: Sequence[str]) -> pd.DataFrame:
    """Sums over a day's draws divided by its number of draws, so every day counts by its bets, not its draws."""
    seeds = frame.groupby('day').seed.nunique()
    out = frame.groupby('day').agg(n=('seed', 'size'), **{c: (c, 'sum') for c in columns}).div(seeds, axis=0)
    out['week'] = [week[d] for d in out.index]
    return out


def ratio(days: pd.DataFrame, column: str, weeks: Weeks) -> tuple:
    top, bottom = weeks.sums(days.week, days[column]), weeks.sums(days.week, days.n)
    return top.sum() / bottom.sum(), (weeks.counts @ top) / (weeks.counts @ bottom)


def day_diff(a: pd.DataFrame, b: pd.DataFrame, column: str, weeks: Weeks) -> dict:
    (va, sa), (vb, sb) = ratio(a, column, weeks), ratio(b, column, weeks)
    return interval(va - vb, sa - sb, 'e', 100)


def losing_run(bets_: pd.DataFrame) -> dict:
    """The longest run of lost bets in a row, bets in day and bet order, over the draws."""
    runs = []
    b = bets_.sort_values(['seed', 'day', 'bet'], kind='stable')
    for lost in np.split(b.lost.to_numpy(), np.flatnonzero(np.diff(b.seed.to_numpy())) + 1):
        kept = np.flatnonzero(np.concatenate([[0], lost, [0]]) == 0)
        runs.append(int(np.diff(kept).max()) - 1)
    return {'median': float(np.median(runs)), 'worst': int(max(runs))}


def regroup(draws: pd.DataFrame, offers: pd.DataFrame, legs: int, how: str) -> pd.DataFrame:
    """The same picks dealt differently: 'safest together' by the market no-loss, or 'random' in the drawn order."""
    d = draws.assign(rating=offers.c_nl.loc[draws.pick].to_numpy())
    if how == 'safest together':
        d = d.sort_values(['day', 'seed', 'rating', 'pick'], ascending=[True, True, False, True], kind='stable')
    else:  # the live order inside bets is random already: a new random order from the same draw
        order = np.random.default_rng(SEED).random(len(d))
        d = d.assign(u=order).sort_values(['day', 'seed', 'u'], kind='stable')
    d['bet'] = d.groupby(['day', 'seed']).cumcount() // legs + 1
    return d[['seed', 'pick', 'bet', 'day']]


def lucky_figures(draws: pd.DataFrame, offers: pd.DataFrame, days: pd.DataFrame, weeks: Mapping,
                  only: Optional[Sequence] = None) -> dict:
    """Per period: picks and bets, lost, predicted and return, with the day tables the comparisons use."""
    draws = draws if only is None else draws.loc[draws.day.isin(only)]
    week = days.week.to_dict()
    o = offers.loc[draws.pick]
    picks = per_day(draws.assign(lost=o.lost.to_numpy(), ret=o.ret.to_numpy(), chance=1 - o.c_nl.to_numpy()), week,
                    ['lost', 'ret', 'chance'])
    bets_ = bet_table(draws, offers)
    by_day = per_day(bets_, week, ['lost', 'ret', 'chance', 'expected'])
    whole = per_day(bets_.loc[bets_.legs.eq(bets_.legs.max())], week, ['lost', 'ret', 'chance', 'expected'])
    out = {'tables': {'picks': picks, 'bets': by_day, 'whole': whole}}
    for p in PHASES:
        inside = days.index[days.phase.eq(p)]
        cut = lambda t: t.loc[t.index.isin(inside)]
        a, b, c = cut(picks), cut(by_day), cut(whole)
        if a.empty:
            out[p] = {'days': 0}
            continue
        part = bets_.loc[bets_.day.isin(inside)]
        out[p] = {'days': int(len(a)), 'picks_per_day': float(a.n.mean()), 'bets_per_day': float(b.n.mean()),
                  'mean_odds': float(o.price.to_numpy()[draws.day.isin(inside).to_numpy()].mean()),
                  'pick_lost': interval(*ratio(a, 'lost', weeks[p]), 'e', 100),
                  'pick_predicted': 100 * float(a.chance.sum() / a.n.sum()),
                  'pick_return': interval(*ratio(a, 'ret', weeks[p]), 'e', 100),
                  'bet_legs': int(bets_.legs.max()), 'bet_lost': interval(*ratio(b, 'lost', weeks[p]), 'e', 100),
                  'bet_predicted': 100 * float(b.chance.sum() / b.n.sum()),
                  'bet_return': interval(*ratio(b, 'ret', weeks[p]), 'e', 100),
                  'full_bet_lost': interval(*ratio(c, 'lost', weeks[p]), 'e', 100) if len(c) else None,
                  'full_bet_predicted': 100 * float(c.chance.sum() / c.n.sum()) if len(c) else None,
                  'full_bet_return': interval(*ratio(c, 'ret', weeks[p]), 'e', 100) if len(c) else None,
                  'lost_bets_per_day': float(b.lost.sum() / len(b)), 'losing_run': losing_run(part)}
    return out


def lucky_compare(a: dict, b: dict, days: pd.DataFrame, weeks: Mapping, which: Sequence[str] = ('picks', 'bets')) -> dict:
    out = {}
    for p in PHASES:
        inside = days.index[days.phase.eq(p)]
        out[p] = {}
        for t in which:
            x, y = (f['tables'][t].loc[f['tables'][t].index.isin(inside)] for f in (a, b))
            if len(x) and len(y):
                out[p][t] = {'lost': day_diff(x, y, 'lost', weeks[p]), 'return': day_diff(x, y, 'ret', weeks[p])}
    return out


def part_e5(picks: pd.DataFrame, weeks: Mapping) -> dict:
    """Do same-day master picks lose together? Mean product of two picks' (lost - predicted), the prediction shifted to
    the period's own level, for pairs that share a league, a kickoff time or a line type, against the other pairs."""
    out = {}
    for p in PHASES:
        f = picks.loc[picks.phase.eq(p)].copy()
        f['r'] = f.lost - (1 - f.c_nl)
        f['r'] -= f.r.mean()
        f['kind'] = np.where(f.line > 0, 'plus', 'other')
        rows = []
        for (week, day), g in f.groupby(['week', 'day']):
            if len(g) < 2:
                continue
            i, j = np.triu_indices(len(g), 1)
            r = g.r.to_numpy()
            same = {c: g[c].to_numpy()[i] == g[c].to_numpy()[j] for c in ('league', 'time', 'kind')}
            rows.append(pd.DataFrame({'week': week, 'x': r[i] * r[j], 'var': 1., **same}))
        pairs = pd.concat(rows, ignore_index=True)
        spread = float((f.r ** 2).mean())
        out[p] = {'pairs': int(len(pairs)), 'variance': spread}
        value, samples = weeks[p].mean(pairs.week, pairs.x)
        out[p]['all pairs'] = {'correlation': interval(value / spread, samples / spread, 'e')}
        for c, name in (('league', 'same league'), ('time', 'same kickoff time'), ('kind', 'same line type')):
            a, b = pairs.loc[pairs[c]], pairs.loc[~pairs[c]]
            (va, sa), (vb, sb) = weeks[p].mean(a.week, a.x), weeks[p].mean(b.week, b.x)
            out[p][name] = {'pairs': int(len(a)), 'correlation': interval(va / spread, sa / spread, 'e'),
                            'minus_other_pairs': interval((va - vb) / spread, (sa - sb) / spread, 'e')}
    return out


def stage_e(cache: Path, workers: int) -> dict:
    tables = pickle.load(open(cache, 'rb'))
    c, fx = tables['C'], tables['C']['fixtures']
    weeks = phase_weeks(fx)
    days = fx.groupby('day').agg(phase=('phase', 'first'), week=('week', 'first'), n_day=('n_day', 'first'))
    offers = c['offers']
    live = lucky_records(c)
    other = {'no drift skip': lucky_records(c, drift=None), 'no fill': lucky_records(c, fill=False),
             'neither': lucky_records(c, drift=None, fill=False)}
    jobs = [('v10', live, {}, DRAWS), ('without both-agree first', live, {'agree': False}, VARIANT_DRAWS),
            ('without plus lines first', live, {'plus': False}, VARIANT_DRAWS),
            ('without home preference', live, {'home': None}, VARIANT_DRAWS),
            ('without fact weights', live, {'facts': None}, VARIANT_DRAWS),
            ('without drift check', live, {'drift': 1e9}, VARIANT_DRAWS), ('six picks', live, {'picks': 6}, VARIANT_DRAWS),
            *[(f'pool {n}', live, {'pool': n}, VARIANT_DRAWS) for n in (0, 1, 2)],
            *[(f'one pool {n}', live, {'pool': n, 'one_pool': True}, VARIANT_DRAWS) for n in (0, 2, 4)]]
    for name, records in other.items():
        jobs += [(f'master {name}', records, {}, VARIANT_DRAWS)]
    jobs += [('master no drift skip, no drift check', other['no drift skip'], {'drift': 1e9}, VARIANT_DRAWS),
             ('master neither, no drift check', other['neither'], {'drift': 1e9}, VARIANT_DRAWS),
             ('master no drift skip, no drift check, best nine', other['no drift skip'],
              {'drift': 1e9, 'one_pool': True, 'pool': 0}, VARIANT_DRAWS),
             ('master neither, no drift check, best nine', other['neither'],
              {'drift': 1e9, 'one_pool': True, 'pool': 0}, VARIANT_DRAWS)]
    saved = Path(cache).with_name('lucky_draws.pkl')  # the draws alone take most of a minute
    draws, skipped = {}, {}
    if saved.exists() and saved.stat().st_mtime > Path(cache).stat().st_mtime:
        draws, skipped = pickle.load(open(saved, 'rb'))
    missing = [j for j in jobs if j[0] not in draws]
    if missing:
        more, more_skipped = lucky_draws(missing, workers)
        draws, skipped = {**draws, **more}, {**skipped, **more_skipped}
        pickle.dump((draws, skipped), open(saved, 'wb'), protocol=5)
    v10 = draws['v10']
    first = v10.loc[v10.seed < VARIANT_DRAWS]
    size = pd.Series({d: int(g.new_master_rank.notna().sum()) for d, g in live.items()})
    choose, nine = set(size.index[size > 9]), set(size.index[size >= 9])
    facts_from = {d for d in choose if pd.Timestamp(d) >= FOTMOB_FROM}

    # the nine highest ratings
    ranked = pd.concat([g.loc[g.new_master_rank.notna()] for g in live.values()])
    ranked = ranked.assign(pp=offers.c_pp.loc[ranked.pick].to_numpy(), k=ranked.cagey_no_loss_probability.round(12))
    ranked = ranked.sort_values(['day', 'k', 'pp', 'pick'], ascending=[True, False, False, True], kind='stable')
    top = ranked.groupby('day').head(9)[['day', 'pick']]
    top = pd.concat([top.assign(seed=s, bet=0) for s in range(VARIANT_DRAWS)], ignore_index=True)
    sets = {'v10': v10, 'top nine, random groups': regroup(top, offers, 3, 'random'),
            'top nine, safest together': regroup(top.loc[top.seed.eq(0)], offers, 3, 'safest together')}

    out = {'rule': RULE, 'lucky_rule': LUCKY, 'draws': DRAWS, 'days_with_picks': len(live), 'days_over_nine': len(choose),
           'days_with_nine': len(nine), 'e1': {}, 'e2': {}, 'e3': {}, 'e4': {}, 'e5': {}, 'after_part_d': {}}
    figure = lambda d, only=None: lucky_figures(d, offers, days, weeks, only)
    shown = lambda f: {k: v for k, v in f.items() if k != 'tables'}
    out['e1'] = {'all days': shown(figure(v10)), 'days with nine picks': shown(figure(v10, nine))}

    base = figure(first, choose)
    out['e2']['v10'] = shown(base)
    for name in ('both-agree first', 'plus lines first', 'home preference', 'fact weights', 'drift check'):
        only = facts_from if name == 'fact weights' else choose
        here = figure(first, only) if name == 'fact weights' else base
        alternative = figure(draws[f'without {name}'], only)
        d = lucky_compare(here, alternative, days, weeks)
        out['e2'][name] = {'without': shown(alternative), 'v10_minus_without': d,
                           'verdict': direction(d['development']['picks']['lost'], d['validation']['picks']['lost'])}
    out['e2']['drift check']['picks_it_skips_after_the_master_skip'] = skipped['v10'] - skipped['without drift check']

    out['e2']['draw_groups'] = _group_shares(live, first.loc[first.day.isin(choose)], offers, days)

    tops = {k: figure(v, choose) for k, v in sets.items() if k != 'v10'}
    out['e3']['test'] = lucky_compare(base, tops['top nine, random groups'], days, weeks)
    out['e3']['ways'] = {'v10 (extra pool 4)': shown(base), **{k: shown(v) for k, v in tops.items()}}
    for n in (0, 1, 2):
        f = figure(draws[f'pool {n}'], choose)
        out['e3']['ways'][f'extra pool {n}'] = {**shown(f), 'v10_minus_this': lucky_compare(base, f, days, weeks)}
    out['e3']['overlap'] = _overlap(first, top, choose)
    out['e3']['one_pool'] = {}  # description, added after the first figures: nine drawn from the best 9, 11 or 13 ratings
    for n in (0, 2, 4):
        f = figure(draws[f'one pool {n}'], choose)
        out['e3']['one_pool'][str(n)] = {**shown(f), 'v10_minus_this': lucky_compare(base, f, days, weeks)}

    full = figure(first, nine)
    six = figure(draws['six picks'], nine)
    doubles = figure(regroup(first, offers, 2, 'random'), nine)
    singles = figure(regroup(first, offers, 1, 'random'), nine)
    together = figure(regroup(first, offers, 3, 'safest together'), nine)
    out['e4'] = {'nine picks, trebles': shown(full), 'six picks, trebles': shown(six), 'nine picks, doubles': shown(doubles),
                 'nine picks, singles': shown(singles), 'nine picks, safest together': shown(together),
                 'six_minus_nine': lucky_compare(six, full, days, weeks), 'doubles_minus_trebles': lucky_compare(doubles, full, days, weeks, ('whole',)),
                 'safest_together_minus_random': lucky_compare(together, full, days, weeks)}
    by_bet = bet_table(regroup(first, offers, 3, 'safest together').loc[lambda d: d.day.isin(nine)], offers)
    out['e4']['safest_together_by_bet'] = {p: {str(b): {'lost': 100 * float(g.lost.mean()), 'predicted': 100 * float(g.chance.mean()),
                                                        'return': 100 * float(g.ret.mean())}
                                               for b, g in by_bet.loc[by_bet.day.isin(days.index[days.phase.eq(p)])].groupby('bet')} for p in PHASES}
    picks = pd.read_csv(OUT / 'picks_master.csv.gz')
    out['e5'] = part_e5(picks, weeks)

    alldays = figure(first)
    out['after_part_d']['v10 on the live chain'] = shown(alldays)
    for name in [j[0] for j in jobs if j[0].startswith('master ')]:
        f = figure(draws[name])
        out['after_part_d'][name] = {**shown(f), 'minus_live_chain': lucky_compare(f, alldays, days, weeks)}
    write('results_e.json', out)
    _write_lucky({'v10': first, **{k: draws[k] for k in ('master no drift skip', 'master no fill', 'master neither')},
                  'top nine, random groups': sets['top nine, random groups'], 'six picks': draws['six picks']}, offers, days, choose, nine)
    return out


def _group_shares(live: Mapping, draws: pd.DataFrame, offers: pd.DataFrame, days: pd.DataFrame) -> dict:
    """Each draw group's share of drawn picks and how often it lost, against its rating."""
    import lucky_picks as lp
    config = lucky_config({})
    group = {}
    for day in draws.day.unique():
        for r in lp.candidates(live[day], config)[0]:
            group[r['pick']] = r['lucky_draw_group']
    g = draws.assign(group=draws.pick.map(group), lost=offers.lost.loc[draws.pick].to_numpy(),
                     chance=1 - offers.c_nl.loc[draws.pick].to_numpy(), phase=draws.day.map(days.phase))
    everything = pd.DataFrame({'pick': list(group), 'group': list(group.values())})
    everything['lost'] = offers.lost.loc[everything.pick].to_numpy()
    everything['chance'] = 1 - offers.c_nl.loc[everything.pick].to_numpy()
    everything['phase'] = days.phase.loc[[d for d in _pick_days(live, everything.pick)]].to_numpy()
    out = {}
    for p in PHASES:
        a, b = g.loc[g.phase.eq(p)], everything.loc[everything.phase.eq(p)]
        out[p] = {k: {'share_drawn': 100 * float(a.group.eq(k).mean()), 'master_picks': int(b.group.eq(k).sum()),
                      'lost': 100 * float(b.loc[b.group.eq(k), 'lost'].mean()) if b.group.eq(k).any() else None,
                      'predicted': 100 * float(b.loc[b.group.eq(k), 'chance'].mean()) if b.group.eq(k).any() else None}
                  for k in config['tiers']['draw_order'] if b.group.eq(k).any()}
    return out


def _pick_days(live: Mapping, picks: Sequence) -> list:
    where = {p: day for day, g in live.items() for p in g.pick}
    return [where[p] for p in picks]


def _overlap(draws: pd.DataFrame, top: pd.DataFrame, only: set) -> float:
    """Share of v10's picks that are among the nine highest ratings."""
    best = {d: set(g.pick) for d, g in top.loc[top.seed.eq(0) & top.day.isin(only)].groupby('day')}
    d = draws.loc[draws.day.isin(only)]
    return 100 * float(np.mean([p in best[x] for p, x in zip(d.pick, d.day)]))


def _write_lucky(sets: Mapping[str, pd.DataFrame], offers: pd.DataFrame, days: pd.DataFrame, choose: set, nine: set) -> None:
    """Per day sums over the first 100 draws (picks and bets, lost and expected), enough to recompute the figures."""
    frames = {}
    week = days.week.to_dict()
    for name, d in sets.items():
        o = offers.loc[d.pick]
        a = per_day(d.assign(lost=o.lost.to_numpy(), chance=1 - o.c_nl.to_numpy(), ret=o.ret.to_numpy()), week, ['lost', 'chance', 'ret'])
        b = per_day(bet_table(d, offers), week, ['lost', 'chance', 'ret'])
        f = a.rename(columns=lambda c: c if c == 'week' else f'picks_{c}').join(b.drop(columns='week').rename(columns=lambda c: f'bets_{c}'))
        f.insert(0, 'day', f.index)
        f['phase'] = days.phase.loc[f.index].to_numpy()
        f['over_nine'], f['nine'] = f.day.isin(choose), f.day.isin(nine)
        frames[name] = f
    write_picks('lucky_days.csv.gz', frames, ['chain', 'phase', 'week', 'day', 'over_nine', 'nine', *[f'{k}_{c}' for k in ('picks', 'bets')
                                                                                                    for c in ('n', 'lost', 'chance', 'ret')]])


# ---------------------------------------------------------------------------
# Part C: UCL and UEL
# ---------------------------------------------------------------------------

EUROPE_VIEWS = {'D': ('D', 0), 'D_pow2': ('D_pow2', 0), 'no correction': ('D', 1)}
STEP_FAMILIES = ('ah_plus', 'ah_zero_minus')
SHRINK_MATCHES = 300


def european_events(cap: Mapping) -> pd.DataFrame:
    """Every captured UCL/UEL match with a verified score: each Asian handicap offer at odds (1.20, 2.00] with its
    no-loss under the three corrections, and what happened. European matches only."""
    grades = pd.read_csv(DATA_ROOT / 'performance' / 'prediction_grades.csv', low_memory=False)
    grades = grades.loc[grades.league.isin(EUROPE) & grades.status.eq('GRADED')]
    score = dict(zip(grades.fixture_key, grades.final_score))
    rows = []
    for f in cap['fixtures']:
        if f['league'] not in EUROPE or pd.Timestamp(f['kickoff']) < EUROPE_START or f['fixture_key'] not in score:
            continue
        if not all(v in f['views'] for v, _ in EUROPE_VIEWS.values()):
            continue
        home, away = (int(x) for x in str(score[f['fixture_key']]).split('-'))
        nl = {n: figures(ladder_mass(np.asarray(f['views'][v][i])[None]), 1.)['nl'][0] for n, (v, i) in EUROPE_VIEWS.items()}
        kick = pd.Timestamp(f['kickoff'])
        week = f'{kick.isocalendar().year}-W{kick.isocalendar().week:02d}'
        for side, line, price, name, who in f['offers']:
            if not (1.20 < price <= 2.00) or not -3 <= line <= 3:
                continue
            s, j = (0 if side == 'home' else 1), int(round((line + 3) * 4))
            won, lost = settle_one((home - away) * (1 if side == 'home' else -1), line)
            rows.append({'fixture_key': f['fixture_key'], 'league': f['league'], 'week': week, 'side': side, 'line': line,
                         'price': price, 'nominated': bool(who), 'lost': int(won * (price - 1) - lost < -TOL),
                         **{f'p_{n}': float(v[s, j]) for n, v in nl.items()}})
    return pd.DataFrame(rows)


def settle_one(margin: int, line: float) -> tuple:
    from ah_close_backtest import settle
    won, lost = settle(margin, line)
    return float(won), float(lost)


def part_c1(cap: Mapping) -> dict:
    f = european_events(cap)
    f['matchweek'], f['week'] = f.week, f.fixture_key  # three matchweeks: too few to resample, so matches are resampled
    weeks = Weeks(f.week)
    y = 1 - f.lost.to_numpy()
    out = {'matches': int(f.fixture_key.nunique()), 'offers': int(len(f)), 'weeks': int(f.matchweek.nunique()), 'resampled': 'matches',
           'by_competition': f.groupby('league').fixture_key.nunique().to_dict(), 'needed': SHRINK_MATCHES, 'views': {}}
    loss = {n: log_loss(f[f'p_{n}'], y) for n in EUROPE_VIEWS}
    today = f.price.le(1.50) & ((f.line >= 0) | (np.abs(f.line % 1) < 1e-9))
    for n in EUROPE_VIEWS:
        p = f[f'p_{n}']
        out['views'][n] = {'log_loss': float(loss[n].mean()), 'predicted': 100 * float(p.mean()), 'actual': 100 * float(y.mean()),
                           'gap': interval(*weeks.mean(f.week, y - p), 'c', 100),
                           'gap_lines_bet_today': interval(*weeks.mean(f.week[today], (y - p)[today]), 'c', 100),
                           'average_shift_from_D': 100 * float((p - f.p_D).mean()),
                           'average_absolute_shift_from_D': 100 * float((p - f.p_D).abs().mean())}
    out['lines_bet_today'] = {'matches': int(f.fixture_key[today].nunique()), 'offers': int(today.sum())}
    out['tests'] = {f'{n} minus D': interval(*weeks.mean(f.week, loss[n] - loss['D']), 'c') for n in ('D_pow2', 'no correction')}
    f.drop(columns='week').round(6).to_csv(OUT / 'european_live_offers.csv', index=False, lineterminator='\n')
    return out


def step_walk_forward(f: pd.DataFrame, origins: Sequence) -> tuple:
    """The per-family step (no-loss-calibration-shrunk-v1) on CE3n's no-loss: fitted per window on development matches
    before it, frozen from 1 Jul 2024; k = n / (n + 300) with n the matches behind the fit."""
    import research_no_loss_calibration as nlc
    import research_no_loss_europe as rne
    kickoff = pd.DatetimeIndex(f.kickoff)
    out, fits = f.p.to_numpy(float).copy(), []
    origins = sorted(pd.Timestamp(o) for o in origins)
    for origin, stop in zip(origins, [*origins[1:], pd.Timestamp.max]):
        inside = np.asarray((kickoff >= origin) & (kickoff < stop))
        if not inside.any():
            continue
        past = np.asarray(kickoff < min(origin, rne.FIT_END)) & f.phase.eq('development').to_numpy()
        train = f.loc[past, ['family', 'p', 'y']]
        n = int(f.loc[past, 'fixture_key'].nunique())
        k = n / (n + SHRINK_MATCHES)
        fit = {}
        for name in STEP_FAMILIES:
            part = train.loc[train.family.eq(name)]
            if len(part) < nlc.MIN_EVENTS:
                fit[name] = {'a': 0., 'b': 1., 'identity': True}
                continue
            b_hat = nlc.fit(part.p, part.y)[1]
            b = nlc.shrunk_slope(b_hat, k)
            fit[name] = {'a': nlc.fit_intercept(part.p, part.y, b), 'b': b, 'b_hat': b_hat, 'identity': False}
            here = inside & f.family.eq(name).to_numpy()
            out[here] = nlc.apply(f.p.to_numpy()[here], (fit[name]['a'], b))
        fits.append({'origin': origin.date().isoformat(), 'matches': n, 'k': k, **fit})
    return out, fits


def part_c2(europe_cache: Path, workers: int) -> dict:
    import evaluation_harness as eh
    import research_no_loss_calibration as nlc
    import research_no_loss_europe as rne
    rne.CACHE = Path(europe_cache)  # the locked build is cached outside the repository
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    rows, _, meta = rne.cached_forecasts(cfg, workers)
    f = pd.DataFrame([e for key in sorted(rows) for e in rne.fixture_events(key, rows[key], {})])
    f = f.loc[f.family.isin(STEP_FAMILIES) & (f.kickoff < rne.STOP)].rename(columns={'p_CE3n': 'p'})
    f = f.sort_values(['kickoff', 'fixture_key', 'market'], kind='stable').reset_index(drop=True)
    if not f.phase.isin(PHASES).all() or f.kickoff.max() >= rne.STOP:
        raise ValueError('a locked European match reached the study')
    origins = [start for start, _ in eh.fold_windows(cfg['european'], pd.Timestamp(cfg['european']['end_exclusive']))]
    f['q'], fits = step_walk_forward(f, origins)
    out = {'fits_first': fits[0], 'fit_frozen': fits[-1], 'periods': {}}
    for p in PHASES:
        g = f.loc[f.phase.eq(p)]
        weeks = Weeks(g.week)
        gain = log_loss(g.p, g.y) - log_loss(g.q, g.y)
        out['periods'][p] = {'matches': int(g.fixture_key.nunique()), 'offers': int(len(g)), 'weeks': int(g.week.nunique()),
                             'gain': interval(*weeks.mean(g.week, gain), 'c'), 'families': {}}
        for name in STEP_FAMILIES:
            h = g.loc[g.family.eq(name)]
            before, after = nlc.fit(h.p, h.y), nlc.fit(h.q, h.y)
            out['periods'][p]['families'][name] = {
                'offers': int(len(h)), 'slope_before': before[1], 'slope_after': after[1],
                'gap_before': interval(*weeks.mean(h.week, h.y - h.p), 'c', 100), 'gap_after': interval(*weeks.mean(h.week, h.y - h.q), 'c', 100),
                'gain': interval(*weeks.mean(h.week, log_loss(h.p, h.y) - log_loss(h.q, h.y)), 'c')}
    dev, val = (out['periods'][p] for p in PHASES)
    nearer = lambda d: all(abs(v['slope_after'] - 1) < abs(v['slope_before'] - 1) for v in d['families'].values())
    out['checks'] = {'gain clear on development after the correction': dev['gain']['low_corrected'] > 0,
                     'gain positive on validation': val['gain']['value'] > 0,
                     'both slopes nearer 1 on development': nearer(dev), 'both slopes nearer 1 on validation': nearer(val)}
    out['passes'] = all(out['checks'].values())
    g = f[['fixture_key', 'phase', 'week', 'market', 'family', 'y', 'p', 'q']].assign(lost=1 - f.y)
    write_picks('european_step.csv.gz', {'CE3n': g}, ['phase', 'week', 'fixture_key', 'market', 'family', 'y', 'p', 'q'])
    return out


def part_c4() -> dict:
    out = {}
    for name, rating in (('master_shortlist', 'ranking_no_loss_probability'), ('cagey_tier', 'cagey_no_loss_probability'),
                         ('', 'cagey_no_loss_probability')):
        f = live_picks(name)
        f = f.assign(p=pd.to_numeric(f[rating], errors='coerce'))
        f = f.loc[f.p.notna()]
        for where, g in (('European', f.loc[f.european]), ('domestic before 2 Dec', f.loc[~f.european])):
            if g.empty:
                continue
            matchweeks = int(g.week.nunique())
            g = g.assign(week=g.league + '|' + g.home_team + '|' + g.away_team + '|' + g.kickoff_utc.astype(str))  # matches resampled
            weeks = Weeks(g.week)
            entry = {'picks': int(len(g)), 'matches': int(g.week.nunique()), 'weeks': matchweeks, 'predicted_lost': 100 * float(1 - g.p.mean()),
                     'lost': interval(*weeks.mean(g.week, g.lost), 'c', 100),
                     'gap': interval(*weeks.mean(g.week, (1 - g.lost) - g.p), 'c', 100),
                     'at_or_above_075': {'picks': int((g.p >= .75).sum()), 'lost': 100 * float(g.lost[g.p >= .75].mean())},
                     'below_075': {'picks': int((g.p < .75).sum()), 'lost': 100 * float(g.lost[g.p < .75].mean()) if (g.p < .75).any() else None}}
            out.setdefault(name or 'research list', {})[where] = entry
    return out


def stage_c(captures_path: Path, europe_cache: Path, workers: int) -> dict:
    out = {'rule': RULE, 'c1': part_c1(pickle.load(open(captures_path, 'rb'))), 'c2': part_c2(europe_cache, workers), 'c4': part_c4()}
    write('results_c.json', out)
    return out


# ---------------------------------------------------------------------------
# Part B: the domestic research model
# ---------------------------------------------------------------------------

NEW_COACH_MATCHES = 5


def _coach_chunk(paths):
    import gzip
    out = []
    for path in paths:
        try:
            d = json.loads(gzip.decompress(Path(path).read_bytes()))
        except (OSError, ValueError):
            continue
        kick, league = _dig(d, ('kickoff_and_status', 'kickoff_utc')), _dig(d, ('league_season', 'league_key'))
        if not kick or not _dig(d, ('kickoff_and_status', 'finished')):
            continue
        for s in ('home', 'away'):
            out.append((league, _dig(d, ('league_season', 'season')), _dig(d, ('teams', s, 'name')), kick,
                        _dig(d, ('teams', s, 'coach'))))
    return out


def coach_table(workers: int) -> pd.DataFrame:
    """(league, team, kickoff, season, coach) of every stored finished domestic match before 16 Jan 2026."""
    folder = REPO / 'fotmob_collector' / 'data' / 'normalized' / 'fotmob'
    paths = sorted(str(p) for l in LEAGUES for p in (folder / l).glob('*/*.json.gz'))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = [r for part in pool.map(_coach_chunk, [paths[i::workers * 4] for i in range(workers * 4)]) for r in part]
    f = pd.DataFrame(rows, columns=['league', 'season', 'fotmob_name', 'kickoff', 'coach'])
    f['kickoff'] = pd.to_datetime(f.kickoff, utc=True)
    f = f.loc[f.kickoff < VALIDATION_END.tz_localize('UTC')]  # nothing of a locked period is kept
    names = json.loads((REPO / 'fotmob_collector' / 'fotmob_team_aliases.json').read_text(encoding='utf-8'))['leagues']
    names = {(l, v['fotmob_name']): v['pipeline_name'] for l, teams in names.items() for v in teams.values()}
    f['team'] = [names.get(k) for k in zip(f.league, f.fotmob_name)]
    return f.loc[f.team.notna() & f.coach.notna()].sort_values('kickoff').reset_index(drop=True)


def new_coach(fixtures: pd.DataFrame, coaches: pd.DataFrame) -> pd.Series:
    """True when a side's latest stored match was one of the first five under a coach who took over during the season,
    from earlier matches only; None without a stored match this season for both sides."""
    by_team = {k: g for k, g in coaches.groupby(['league', 'team'])}
    out = []
    for r in fixtures.itertuples():
        day, flags_ = pd.Timestamp(r.date, tz='UTC'), []
        for team in (r.home_team, r.away_team):
            g = by_team.get((r.league, team))
            g = g.loc[g.kickoff < day] if g is not None else None
            if g is None or g.empty:
                break
            g = g.loc[g.season.eq(g.season.iloc[-1])]
            if day - g.kickoff.iloc[-1] > pd.Timedelta(days=60):
                break
            now = g.coach.iloc[-1]
            earlier = g.coach.ne(now)
            flags_.append(bool(earlier.any() and len(g) - 1 - np.flatnonzero(earlier.to_numpy())[-1] <= NEW_COACH_MATCHES))
        out.append(any(flags_) if len(flags_) == 2 else None)
    return pd.Series(out, index=fixtures.index, dtype=object)


def research_offers(table: Mapping) -> pd.DataFrame:
    """Handicap offers at odds (1.20, 2.00] with their fixture's facts and the extra log loss of A2 over the cagey tier."""
    fx = table['fixtures']
    o = table['offers']
    o = o.loc[o.mkt.eq('AH') & (o.price > 1.20) & (o.price <= 2.)].copy()
    for c in ('phase', 'week', 'league', 'date', 'fresh', 'home_promoted', 'away_promoted', 'home_played', 'away_played', 'new_coach',
              *FACT_COLUMNS):
        o[c] = fx[c].to_numpy()[o.fi]
    y = 1 - o.lost
    o['extra'] = 1000 * (log_loss(o.r_nl, y) - log_loss(o.c_nl, y))  # thousandths; above zero: A2 worse
    o['season'] = [f'{d.year if d.month >= 7 else d.year - 1}' for d in o.date]
    o['y'] = y
    return o


def split(o: pd.DataFrame, group: pd.Series, weeks: Weeks, strata: Optional[pd.Series] = None) -> dict:
    """Extra log loss in the group minus outside it; within strata (league and season) when given."""
    g = group.astype(bool)
    out = {'offers': int(g.sum()), 'matches': int(o.fi[g].nunique()), 'rest_matches': int(o.fi[~g].nunique())}
    if not g.any() or g.all():
        return out
    if strata is None:
        (a, sa), (b, sb) = weeks.mean(o.week[g], o.extra[g]), weeks.mean(o.week[~g], o.extra[~g])
        return {**out, 'in_group': interval(a, sa, 'b'), 'rest': interval(b, sb, 'b'), 'difference': interval(a - b, sa - sb, 'b')}
    top, bottom, tops, bottoms = 0., 0., 0., 0.
    for _, part in o.groupby(strata):
        h = g.loc[part.index]
        if not h.any() or h.all():
            continue
        n1, n0 = weeks.sums(part.week[h], np.ones(h.sum())), weeks.sums(part.week[~h], np.ones((~h).sum()))
        s1, s0 = weeks.sums(part.week[h], part.extra[h]), weeks.sums(part.week[~h], part.extra[~h])
        for full, c in ((True, np.ones(len(n1))[None]), (False, weeks.counts)):
            m1, m0, t1, t0 = c @ n1, c @ n0, c @ s1, c @ s0
            with np.errstate(divide='ignore', invalid='ignore'):
                w = np.where((m1 > 0) & (m0 > 0), m1 * m0 / (m1 + m0), 0.)
                d = np.where(w > 0, t1 / m1 - t0 / m0, 0.)
            if full:
                top, bottom = top + w * d, bottom + w
            else:
                tops, bottoms = tops + w * d, bottoms + w
    return {**out, 'difference': interval(float(top[0] / bottom[0]), tops / bottoms, 'b')}


def model_level(o: pd.DataFrame, weeks: Weeks) -> dict:
    """A2's extra log loss, level gap and slope beside the cagey tier's, on one group of offers."""
    import a2_beyond_market as abm
    out = {'offers': int(len(o)), 'matches': int(o.fi.nunique()), 'extra': interval(*weeks.mean(o.week, o.extra), 'b')}
    for name, c in (('research', 'r_nl'), ('market', 'c_nl')):
        out[f'{name}_gap'] = interval(*weeks.mean(o.week, o.y - o[c]), 'b', 100)
        out[f'{name}_slope'] = float(abm.fit(np.column_stack([np.ones(len(o)), logit(o[c])]), o.y.to_numpy(float))[1])
    return out


def part_b3(o: pd.DataFrame, weeks: Mapping) -> dict:
    side = o.side.to_numpy(float)
    own = lambda c: np.where(side > 0, o[f'home_{c}'], o[f'away_{c}']).astype(float)
    other = lambda c: np.where(side > 0, o[f'away_{c}'], o[f'home_{c}']).astype(float)
    tired = lambda f: (f('rest') <= 3) & (f('last14') >= 3)
    rested = lambda f: f('rest') > 3
    known = ~np.isnan(own('rest')) & ~np.isnan(other('rest'))
    fatigue = np.where(known, 1. * (tired(other) & rested(own)) - 1. * (tired(own) & rested(other)), np.nan)
    ideas = {'squad value gap': o.squad_log_ratio.to_numpy(float) * side, 'extreme fatigue': fatigue,
             'weakened expected line-up': own('xi_vs_usual') - other('xi_vs_usual')}
    out = {}
    for name, z in ideas.items():
        out[name] = {}
        for p in PHASES:
            use = o.phase.eq(p).to_numpy() & np.isfinite(z)
            f, v = o.loc[use], z[use]
            x = np.column_stack([np.ones(len(f)), logit(f.c_nl), v])
            fits = logistic_weeks(x, f.y, f.week, weeks[p], 'b')
            sd = float(np.std(v))
            entry = {'offers': int(len(f)), 'matches': int(f.fi.nunique()), 'spread': sd, 'c': fits[2],
                     'c_per_spread': {k: w * sd for k, w in fits[2].items()}}
            entry['no_loss_points_per_spread'] = 100 * float(np.mean(f.c_nl * (1 - f.c_nl))) * fits[2]['value'] * sd
            entry['no_loss_points_detectable'] = 100 * float(np.mean(f.c_nl * (1 - f.c_nl))) * fits[2]['detectable'] * sd
            if name == 'extreme fatigue':
                flagged = v != 0
                entry['matches_flagged'] = int(f.fi[flagged].nunique())
                entry['no_loss_points_per_spread'] = 100 * float(np.mean(f.c_nl * (1 - f.c_nl))) * fits[2]['value']
                entry['no_loss_points_detectable'] = 100 * float(np.mean(f.c_nl * (1 - f.c_nl))) * fits[2]['detectable']
            out[name][p] = entry
        dev, val = out[name]['development']['c'], out[name]['validation']['c']
        out[name]['adds_information'] = bool(dev['low_corrected'] > 0 and val['value'] > 0)
    return out


def stage_b(cache: Path, workers: int) -> dict:
    tables = pickle.load(open(cache, 'rb'))
    c, fx = tables['C'], tables['C']['fixtures']
    weeks = phase_weeks(fx)
    coaches = coach_table(workers)
    fx['new_coach'] = new_coach(fx, coaches)
    o = research_offers(c)
    out = {'rule': RULE, 'unit': 'extra log loss of the research model over the market rating, thousandths per offer; above zero is worse'}
    season = pd.Series([f'{d.year if d.month >= 7 else d.year - 1}' for d in fx.date], index=fx.index)
    share = fx.assign(season=season, fallback=~fx.fresh.astype(bool)).pivot_table(index='league', columns='season', values='fallback', aggfunc='mean')
    out['b1'] = {'fallback_share': {l: {s: None if np.isnan(v) else 100 * float(v) for s, v in row.items()} for l, row in share.iterrows()},
                 'fallback_share_all': {s: 100 * float(g.mean()) for s, g in (~fx.fresh.astype(bool)).groupby(season)},
                 'test': {}, 'levels': {}}
    strata = o.league + o.season
    for p in PHASES:
        f = o.loc[o.phase.eq(p)]
        out['b1']['test'][p] = split(f, ~f.fresh.astype(bool), weeks[p], strata.loc[f.index])
        g = f.loc[f.date >= FOTMOB_FROM]
        out['b1']['levels'][p] = {'fallback': model_level(g.loc[~g.fresh.astype(bool)], weeks[p]), 'fresh': model_level(g.loc[g.fresh.astype(bool)], weeks[p])}
    groups = {'promoted teams': lambda f: f.home_promoted.astype(bool) | f.away_promoted.astype(bool),
              'first five matches': lambda f: (f.home_played < 5) | (f.away_played < 5),
              'three or fewer days of rest': lambda f: (f.home_rest <= 3) | (f.away_rest <= 3),
              'plus lines': lambda f: f.line > 0, 'Championship': lambda f: f.league.eq('Championship')}
    out['b2'] = {'overall': {p: model_level(o.loc[o.phase.eq(p)], weeks[p]) for p in PHASES}, 'tests': {}, 'by_league': {}, 'by_line': {}}
    for name, pick in groups.items():
        out['b2']['tests'][name] = {}
        for p in PHASES:
            f = o.loc[o.phase.eq(p)]
            if name.startswith('three'):
                f = f.loc[f.home_rest.notna() & f.away_rest.notna()]
            out['b2']['tests'][name][p] = split(f, pick(f), weeks[p])
    out['b2']['new manager (description)'] = {'stored_matches_with_coach': int(len(coaches) // 2)}
    for p in PHASES:
        f = o.loc[o.phase.eq(p) & o.new_coach.notna()]
        out['b2']['new manager (description)'][p] = split(f, f.new_coach.astype(bool), weeks[p])
    bands = {'+2.00 and more': (2, 9), '+1.00 to +1.75': (1, 1.75), '+0.25 to +0.75': (.25, .75), '0': (0, 0), 'minus lines': (-9, -.25)}
    for p in PHASES:
        f = o.loc[o.phase.eq(p)]
        out['b2']['by_league'][p] = {l: model_level(g, weeks[p]) for l, g in f.groupby('league')}
        out['b2']['by_line'][p] = {b: model_level(f.loc[f.line.between(*x)], weeks[p]) for b, x in bands.items() if f.line.between(*x).any()}
    out['b3'] = part_b3(o.loc[o.date >= FOTMOB_FROM], weeks)
    runs = run_variants(cache, [('full', 'C', {}), ('cagey only', 'C', {'lists': 'cagey'}), ('research only', 'C', {'lists': 'research'})], 3)
    out['b5'] = {'stats': {k: summary_of(v, fx, weeks, 'b') for k, v in runs.items()},
                 'cagey_only_minus_full': compare(runs['cagey only'], runs['full'], weeks, 'b'),
                 'research_only_minus_full': compare(runs['research only'], runs['full'], weeks, 'b')}
    out['b5']['test'] = tighten(out['b5']['cagey_only_minus_full'], out['b5']['stats']['cagey only'], out['b5']['stats']['full'])
    write('results_b.json', out)
    write_picks('picks_lists.csv.gz', {k: runs[k] for k in ('cagey only', 'research only')},
                ['chain', 'phase', 'week', 'day', 'league', 'home_team', 'away_team', 'mkt', 'side', 'line', 'price', 'tier', 'rank', 'c_nl', 'lost', 'ret'])
    return out


# ---------------------------------------------------------------------------
# Every headline figure again, from the saved files only
# ---------------------------------------------------------------------------

def _again(a: pd.DataFrame, b: Optional[pd.DataFrame], column: str, n: Optional[str] = None, seed: int = 7) -> tuple:
    """Value and 95% interval of a's ratio (minus b's) from per-week sums, whole weeks resampled with other draws than
    the study's. `n`: the column holding the number of bets (None: one per row)."""
    parts = [f.assign(_n=1. if n is None else f[n]).groupby('week')[[column, '_n']].sum() for f in (a, b) if f is not None]
    names = sorted(set().union(*(p.index for p in parts)))
    arrays = [p.reindex(names, fill_value=0.).to_numpy() for p in parts]
    draws = np.random.default_rng(seed).integers(0, len(names), (4000, len(names)))
    value = [100 * x[:, 0].sum() / x[:, 1].sum() for x in arrays]
    again = [100 * x[draws, 0].sum(1) / x[draws, 1].sum(1) for x in arrays]
    point, sample = (value[0], again[0]) if b is None else (value[0] - value[1], again[0] - again[1])
    return point, *np.nanquantile(sample, [.025, .975])


def check() -> list:
    """[(figure, saved, again, ok)]: values must agree to 0.01 and interval ends to a sixth of the interval's width."""
    read = lambda name: json.loads((OUT / name).read_text(encoding='utf-8'))
    rows = []

    def compare_one(name, saved, found):
        width = max(saved['high'] - saved['low'], .05)
        ok = abs(saved['value'] - found[0]) < .01 and abs(saved['low'] - found[1]) < width / 6 and abs(saved['high'] - found[2]) < width / 6
        rows.append((name, [saved['value'], saved['low'], saved['high']], [float(x) for x in found], bool(ok)))

    d, chain_ = read('results_d.json'), pd.read_csv(OUT / 'picks_chain.csv.gz')
    parts = {k: g for k, g in chain_.groupby(['chain', 'phase'])}
    for p in PHASES:
        full = parts[('full', p)]
        compare_one(f'D {p}: lost per 100, full chain', d['full'][p]['lost'], _again(full, None, 'lost'))
        compare_one(f'D {p}: return, full chain', d['full'][p]['return'], _again(full, None, 'ret'))
        for k in WITHOUT:
            compare_one(f'D1 {p}: {k}, full minus without', d['d1'][k]['full_minus_without'][p]['lost'], _again(full, parts[(f'without {k}', p)], 'lost'))
        for x in FLOORS:
            compare_one(f'D5 {p}: no fill at {x} minus full', d['d5']['floors'][str(x)]['minus_full'][p]['lost'], _again(parts[(f'floor {x}', p)], full, 'lost'))
        for k in d['d6']:
            if k != 'overround_limit':
                compare_one(f'D6 {p}: {k} minus full', d['d6'][k]['minus_full'][p]['lost'], _again(parts[(k, p)], full, 'lost'))
    b, lists = read('results_b.json'), pd.read_csv(OUT / 'picks_lists.csv.gz')
    for p in PHASES:
        cut = lists.loc[lists.chain.eq('cagey only') & lists.phase.eq(p)]
        compare_one(f'B5 {p}: cagey tier only minus full', b['b5']['cagey_only_minus_full'][p]['lost'], _again(cut, parts[('full', p)], 'lost'))
    e, days = read('results_e.json'), pd.read_csv(OUT / 'lucky_days.csv.gz')
    for p in PHASES:
        f = days.loc[days.phase.eq(p)]
        get = lambda k, only=None: f.loc[f.chain.eq(k) & (True if only is None else f[only])]
        lucky, best = get('v10', 'over_nine'), get('top nine, random groups', 'over_nine')
        nine, six = get('v10', 'nine'), get('six picks', 'nine')
        compare_one(f'E2 {p}: picks lost', e['e2']['v10'][p]['pick_lost'], _again(lucky, None, 'picks_lost', 'picks_n'))
        compare_one(f'E2 {p}: trebles lost', e['e2']['v10'][p]['bet_lost'], _again(lucky, None, 'bets_lost', 'bets_n'))
        for t in ('picks', 'bets'):
            compare_one(f'E3 {p}: v10 minus nine best, {t}', e['e3']['test'][p][t]['lost'], _again(lucky, best, f'{t}_lost', f'{t}_n'))
        compare_one(f'E4 {p}: six minus nine, bets', e['e4']['six_minus_nine'][p]['bets']['lost'], _again(six, nine, 'bets_lost', 'bets_n'))
        for k in ('no drift skip', 'no fill', 'neither'):
            compare_one(f'E {p}: Lucky picks, {k} minus live', e['after_part_d'][f'master {k}']['minus_live_chain'][p]['picks']['lost'],
                        _again(get(f'master {k}'), get('v10'), 'picks_lost', 'picks_n'))
    c, live, step = read('results_c.json'), pd.read_csv(OUT / 'european_live_offers.csv'), pd.read_csv(OUT / 'european_step.csv.gz')
    y = 1 - live.lost
    for n in ('D_pow2', 'no correction'):
        f = live.assign(x=log_loss(live[f'p_{n}'], y) - log_loss(live.p_D, y), week=live.fixture_key)
        compare_one(f'C1: {n} minus D, log loss x 100', {k: 100 * v for k, v in c['c1']['tests'][f'{n} minus D'].items()}, _again(f, None, 'x'))
    for p in PHASES:
        f = step.loc[step.phase.eq(p)]
        f = f.assign(x=log_loss(f.p, f.y) - log_loss(f.q, f.y))
        compare_one(f'C2 {p}: gain, log loss x 100', {k: 100 * v for k, v in c['c2']['periods'][p]['gain'].items()}, _again(f, None, 'x'))
    a, master = read('results_a.json'), pd.read_csv(OUT / 'picks_master.csv.gz')
    for p in PHASES:
        f = master.loc[master.phase.eq(p)]
        f = f.assign(x=(1 - f.lost) - f.c_nl)
        compare_one(f'A3 {p}: actual minus predicted no-loss', a['a3']['today']['by_phase'][p]['gap'], _again(f, None, 'x'))
    return rows


def stage_together(cache: Path, workers: int) -> dict:
    """Description, added after Part D was read: the two changes that passed, together, at both quote times. It decides
    nothing; it only stops the report from adding up two effects that overlap."""
    tables = pickle.load(open(cache, 'rb'))
    changes = {'no drift skip': {'drift': None}, 'no fill': {'fill': False}, 'both': {'drift': None, 'fill': False}}
    jobs = [('C|live', 'C', {}), ('P|live', 'P', {'drift': None}), ('P|no fill', 'P', {'drift': None, 'fill': False}),
            *[(f'C|{k}', 'C', v) for k, v in changes.items()]]
    runs = run_variants(cache, jobs, workers)
    out = {'rule': RULE, 'status': 'description, added after Part D was read'}
    for which in ('C', 'P'):
        fx = tables[which]['fixtures']
        weeks = phase_weeks(fx)
        for name, picks in runs.items():
            if name.startswith(which):
                out[name] = {'stats': summary_of(picks, fx, weeks, 'd'), 'minus_live': compare(picks, runs[f'{which}|live'], weeks, 'd')}
    write('results_together.json', out)
    write_picks('picks_together.csv.gz', {'both': runs['C|both'], 'pre-match no fill': runs['P|no fill'], 'pre-match live': runs['P|live']},
                ['chain', 'phase', 'week', 'day', 'league', 'home_team', 'away_team', 'mkt', 'side', 'line', 'price', 'tier', 'rank', 'c_nl', 'lost', 'ret'])
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('stage', choices=('build', 'facts', 'captures', 'a', 'b', 'c', 'd', 'e', 'together', 'check'))
    parser.add_argument('--calfix', type=Path)
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--captures', type=Path)
    parser.add_argument('--championship', action='store_true',
                        help='captures: Championship matches from 2 Dec 2026 too; the other eight domestic leagues stay closed')
    parser.add_argument('--europe-cache', type=Path, help='folder for the locked European forecast build')
    parser.add_argument('--workers', type=int, default=WORKERS)
    args = parser.parse_args(argv)
    if args.stage == 'build':
        tables = build(args.calfix, args.workers)
        pickle.dump(tables, open(args.cache, 'wb'), protocol=5)
        print(json.dumps(tables['coverage'], indent=1))
        return 0
    if args.stage == 'facts':
        tables = pickle.load(open(args.cache, 'rb'))
        print(json.dumps(add_facts(tables, args.workers), indent=1, default=_plain))
        pickle.dump(tables, open(args.cache, 'wb'), protocol=5)
        return 0
    if args.stage == 'captures':
        print(json.dumps(captures(args.captures, args.workers, args.championship), indent=1))
        return 0
    if args.stage == 'a':
        stage_a(args.cache, args.captures, args.workers)
    if args.stage == 'd':
        stage_d(args.cache, args.workers)
    if args.stage == 'e':
        stage_e(args.cache, args.workers)
    if args.stage == 'c':
        stage_c(args.captures, args.europe_cache, args.workers)
    if args.stage == 'b':
        stage_b(args.cache, args.workers)
    if args.stage == 'together':
        stage_together(args.cache, args.workers)
    if args.stage == 'check':
        rows = check()
        for name, saved, again, ok in rows:
            print('ok  ' if ok else 'BAD ', name, [round(x, 2) for x in saved], [round(x, 2) for x in again])
        print(f'{sum(r[3] for r in rows)} of {len(rows)} figures agree')
        return 0 if all(r[3] for r in rows) else 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
