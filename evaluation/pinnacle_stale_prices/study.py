"""football-data.co.uk's Pinnacle prices have been out of date since 23 July 2025: how much, and which studies on
validation still hold? (Paul, 23 Dec 2026.) Report only: nothing live reads it.

Rule fixed before any result was read: rule.md in this folder. Development and validation only: every match from
16 January 2026 on is dropped on loading, so no locked match is read. No API request, no declaration, no ledger.

    python evaluation/pinnacle_stale_prices/study.py size                    # gaps: prices only
    python evaluation/pinnacle_stale_prices/study.py build --cache FOLDER    # market grids at both bookmakers (5 min)
    python evaluation/pinnacle_stale_prices/study.py audit --cache FOLDER    # the pipeline tightening audit again
    python evaluation/pinnacle_stale_prices/study.py dpow2 --cache FOLDER    # D_pow2, the drift check, own prices
    python evaluation/pinnacle_stale_prices/study.py a2 --cache FOLDER       # A2's guard, and A2 beside the market
    python evaluation/pinnacle_stale_prices/study.py refits --cache FOLDER   # the monthly refits
    python evaluation/pinnacle_stale_prices/study.py tightness               # mismatch tightness
    python evaluation/pinnacle_stale_prices/study.py alarm                   # the price alarm's line
    python evaluation/pinnacle_stale_prices/study.py verdicts                # rule.md, section 6, on the saved figures
    python evaluation/pinnacle_stale_prices/study.py check                   # the main figures again, from the saved rows

FOLDER holds calfix_build.pkl (scripts/research_calibration_fix.py --stage build) and tables.pkl
(scripts/pipeline_tightening.py build, then facts), both made without any holdout.
"""
from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import pickle
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_name, '1')  # one thread per worker process

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for folder in (REPO / 'scripts', REPO):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

CACHE = REPO / '.football_cache'
STALE = pd.Timestamp('2025-07-23')  # the date on football-data.co.uk's page
START, SPLIT, END = pd.Timestamp('2022-08-01'), pd.Timestamp('2025-07-01'), pd.Timestamp('2026-01-16')
SEASONS = ('2223', '2324', '2425', '2526')
LEAGUES = ('EPL', 'LaLiga', 'Bundesliga', 'SerieA', 'Ligue1', 'Eredivisie', 'PrimeiraLiga', 'SuperLig', 'Championship')
EIGHT = LEAGUES[:8]
LIMIT = 2.0  # points
RANDOM = 100
SEED = 136
WORKERS = 10
MARKETS = {'1X2': 'hda', 'Over/under 2.5': 'ou', 'Handicap': 'ah'}
TIMES = ('early', 'closing')
COLUMNS = {
    ('pinnacle', 'early'): {'hda': ('PSH', 'PSD', 'PSA'), 'ou': ('P>2.5', 'P<2.5'), 'ah': ('AHh', 'PAHH', 'PAHA')},
    ('pinnacle', 'closing'): {'hda': ('PSCH', 'PSCD', 'PSCA'), 'ou': ('PC>2.5', 'PC<2.5'), 'ah': ('AHCh', 'PCAHH', 'PCAHA')},
    ('bet365', 'early'): {'hda': ('B365H', 'B365D', 'B365A'), 'ou': ('B365>2.5', 'B365<2.5'), 'ah': ('AHh', 'B365AHH', 'B365AHA')},
    ('bet365', 'closing'): {'hda': ('B365CH', 'B365CD', 'B365CA'), 'ou': ('B365C>2.5', 'B365C<2.5'), 'ah': ('AHCh', 'B365CAHH', 'B365CAHA')},
    ('betfair', 'early'): {'hda': ('BFEH', 'BFED', 'BFEA'), 'ou': ('BFE>2.5', 'BFE<2.5'), 'ah': ('AHh', 'BFEAHH', 'BFEAHA')},
    ('betfair', 'closing'): {'hda': ('BFECH', 'BFECD', 'BFECA'), 'ou': ('BFEC>2.5', 'BFEC<2.5'), 'ah': ('AHCh', 'BFECAHH', 'BFECAHA')}}
SOURCES = tuple((b, t) for b in ('pinnacle', 'bet365') for t in TIMES)


# --- files -----------------------------------------------------------------------------------------------------------

def plain(x):
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    raise TypeError(type(x))


def write(name: str, payload) -> None:
    (HERE / name).write_text(json.dumps(payload, indent=1, default=plain) + '\n', encoding='utf-8', newline='\n')


def read(name: str):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def write_rows(name: str, frame: pd.DataFrame) -> None:
    text = io.StringIO()
    frame.to_csv(text, index=False, lineterminator='\n', float_format='%.7g')
    with open(HERE / name, 'wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as out:
        out.write(text.getvalue().encode('utf-8'))


# --- prices ----------------------------------------------------------------------------------------------------------

def load(league: str) -> pd.DataFrame:
    """One league's finished matches of 2022/23 on, before 16 January 2026, on the day they were played."""
    import historical_benchmark as hb
    data, _, _ = hb.load_history(CACHE, league, {'seasons': list(SEASONS), 'test_end_exclusive': str(END.date())})
    assert data.Date.max() < END, 'a match from 16 January 2026 on was loaded'
    return data.assign(league=league, fixture_key=[f'{league}|{d.date()}|{h}|{a}' for d, h, a in
                                                   zip(data.Date, data.HomeTeam, data.AwayTeam)])


def odds(frame: pd.DataFrame, columns) -> np.ndarray:
    x = frame.reindex(columns=list(columns)).apply(pd.to_numeric, errors='coerce').to_numpy(float, copy=True)
    x[~(np.isfinite(x) & (x > 1)).all(1)] = np.nan
    return x


def shares(frame: pd.DataFrame, book: str, when: str, market: str) -> np.ndarray:
    """Margin-free prices (proportional), NaN where one is missing."""
    columns = COLUMNS[book, when][market]
    x = 1 / odds(frame, columns[1:] if market == 'ah' else columns)
    return x / x.sum(1, keepdims=True)


def gap(frame, a, b, when, market) -> np.ndarray:
    return 100 * np.abs(shares(frame, a, when, market) - shares(frame, b, when, market)).max(1)


def flags(frame: pd.DataFrame) -> pd.DataFrame:
    """Every gap, and rule.md's marks: judged (all prices there), doubtful, doubtful_narrow."""
    out = frame[['fixture_key', 'league', 'Date']].rename(columns={'Date': 'date'}).reset_index(drop=True)
    wide, narrow, judged = (np.full(len(out), v) for v in (False, False, True))
    for when in TIMES:
        for name, market in MARKETS.items():
            p = gap(frame, 'pinnacle', 'bet365', when, market)
            q = gap(frame, 'pinnacle', 'betfair', when, market)
            out[f'{when}_{market}'], out[f'{when}_{market}_betfair'] = p, q
            judged &= np.isfinite(p)
            wide |= np.nan_to_num(p) > LIMIT
            narrow |= (np.nan_to_num(p) > LIMIT) & (np.nan_to_num(q) > LIMIT)
    return out.assign(judged=judged, doubtful=wide & judged, doubtful_narrow=narrow & judged)


def everything() -> pd.DataFrame:
    return pd.concat([load(league) for league in LEAGUES], ignore_index=True)


def share_over(values, limit=LIMIT) -> dict:
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    return {'matches': int(len(v)), 'over_2': 100 * float((v > limit).mean()) if len(v) else None,
            'over_5': 100 * float((v > 5).mean()) if len(v) else None, 'mean_gap': float(v.mean()) if len(v) else None}


def stage_size() -> None:
    """Rule.md, section 3: gaps by market, quote time, month and league. No result is read."""
    raw = everything()
    f = flags(raw)
    after = (f.date >= STALE).to_numpy()
    f['period'] = np.where(after, 'after', 'before')
    f['month'] = f.date.dt.strftime('%Y-%m')
    out = {'rule': 'evaluation/pinnacle_stale_prices/rule.md', 'limit_points': LIMIT, 'matches': f.period.value_counts().to_dict(),
           'first_match_after': str(f.date[after].min().date()), 'overall': {}, 'against_betfair': {}, 'bet365_against_betfair': {},
           'by_month': {}, 'by_league': {}, 'follows_bet365': {}, 'doubtful': {}}
    late = f.date >= pd.Timestamp('2024-07-01')  # Betfair Exchange prices start in 2024/25
    for when in TIMES:
        for name, market in MARKETS.items():
            key, col = f'{when} {name}', f'{when}_{market}'
            out['overall'][key] = {p: share_over(f.loc[f.period.eq(p), col]) for p in ('before', 'after')}
            out['against_betfair'][key] = {p: share_over(f.loc[f.period.eq(p) & late, f'{col}_betfair']) for p in ('before', 'after')}
            other = gap(raw, 'bet365', 'betfair', when, market)
            out['bet365_against_betfair'][key] = {p: share_over(other[(f.period.eq(p) & late).to_numpy()]) for p in ('before', 'after')}
            out['by_month'][key] = {m: share_over(g[col]) for m, g in f.loc[f.date >= pd.Timestamp('2024-08-01')].groupby('month')}
            out['by_league'][key] = {lg: {p: share_over(f.loc[f.league.eq(lg) & f.period.eq(p), col]) for p in ('before', 'after')}
                                     for lg in LEAGUES}
    line = pd.to_numeric(raw.AHh, errors='coerce').eq(pd.to_numeric(raw.AHCh, errors='coerce')).to_numpy()
    for name, market in MARKETS.items():  # how far Pinnacle's move from early to closing follows Bet365's
        move = {b: (shares(raw, b, 'closing', market) - shares(raw, b, 'early', market))[:, 0] for b in ('pinnacle', 'bet365')}
        ok = np.isfinite(move['pinnacle']) & np.isfinite(move['bet365']) & (line if market == 'ah' else True)
        out['follows_bet365'][name] = {
            p: {'matches': int(s.sum()), 'slope': float(np.polyfit(move['bet365'][s], move['pinnacle'][s], 1)[0]),
                'correlation': float(np.corrcoef(move['bet365'][s], move['pinnacle'][s])[0, 1])}
            for p, s in (('before', ok & ~after), ('after', ok & after))}
    j = f.loc[f.judged]
    for mark in ('doubtful', 'doubtful_narrow'):
        g = j.loc[j.period.eq('after')]
        out['doubtful'][mark] = {
            'judged': {p: int((j.period == p).sum()) for p in ('before', 'after')},
            'not_judged_after': int((~f.judged & after).sum()),
            'percent': {p: 100 * float(j.loc[j.period.eq(p), mark].mean()) for p in ('before', 'after')},
            'percent_2024_25': 100 * float(j.loc[(j.date >= pd.Timestamp('2024-07-01')) & (j.date < SPLIT), mark].mean()),
            'after': int(g[mark].sum()), 'by_month': (100 * g.groupby('month')[mark].mean()).to_dict(),
            'by_league': (100 * g.groupby('league')[mark].mean()).to_dict()}
    write('results_size.json', out)
    keep = f.loc[after, ['fixture_key', 'league', 'date', *[f'{t}_{m}' for t in TIMES for m in MARKETS.values()],
                         *[f'{t}_{m}_betfair' for t in TIMES for m in MARKETS.values()], 'judged', 'doubtful', 'doubtful_narrow']]
    write_rows('gaps.csv.gz', keep.sort_values(['date', 'fixture_key']))


def groups() -> dict:
    """{which matches: fixture keys} from gaps.csv.gz, one fixed set for every study."""
    g = pd.read_csv(HERE / 'gaps.csv.gz', parse_dates=['date'])
    j = g.loc[g.judged]
    return {'judged': set(j.fixture_key), 'doubtful out': set(j.fixture_key[~j.doubtful]),
            'narrow out': set(j.fixture_key[~j.doubtful_narrow]),
            'november on': set(j.fixture_key[j.date >= pd.Timestamp('2025-11-01')])}


# --- build: market grids at both bookmakers --------------------------------------------------------------------------

GRIDS = {'M': 'proportional', 'P': 'power'}
CORRECTED = {'D': 'M', 'D_pow2': 'P'}


def quote(row, book, when):
    """The harness's validity checks on one bookmaker's prices at one quote time."""
    import evaluation_harness as eh
    keep = eh.BOOKS
    eh.BOOKS = {book: COLUMNS[book, when]}
    try:
        return eh.book_prices(row, book)
    finally:
        eh.BOOKS = keep


def grids(prices, models) -> dict:
    """Goal-margin distributions: M and P (no correction), D and D_pow2; None where a fit fails."""
    import evaluation_harness as eh
    import market_implied as mi
    from research_calibration_fix import on_support
    out, raw = {}, {}
    for name, method in GRIDS.items():
        try:
            raw[name] = eh.market_matrix(prices, method)
            out[name] = on_support(*mi.margin_distribution(raw[name]))
        except (ValueError, TypeError, KeyError):
            out[name] = None
    for name, base in CORRECTED.items():
        try:
            out[name] = on_support(*mi.margin_distribution(eh.cagey_matrix(raw[base], prices, models[name], GRIDS[base])))
        except (ValueError, TypeError, KeyError):
            out[name] = None
    return out


def _build_chunk(rows) -> dict:
    warnings.filterwarnings('ignore')
    import cagey_drift_check as cdc
    import narrow_margin as nm
    models = {n: nm.load(v) for n, (v, _) in cdc.CORRECTIONS.items()}
    out = {}
    for row in rows:
        validation = row['Date'] >= SPLIT
        entry = {'league': row['league'], 'date': row['Date'], 'home': row['HomeTeam'], 'away': row['AwayTeam'],
                 'margin': int(row['FTHG']) - int(row['FTAG']), 'prices': {}, 'grids': {}}
        for source in SOURCES if validation else SOURCES[2:]:  # development: Bet365 only, Pinnacle's is saved
            prices = quote(row, *source)
            if prices is not None:
                entry['prices'][source], entry['grids'][source] = prices, grids(prices, models)
        out[row['fixture_key']] = entry
    return out


def stage_build(cache: Path, workers: int) -> None:
    import a2_beyond_market as abm
    import research_calibration_fix as rcf
    data = everything()
    data = data.loc[data.Date >= START].sort_values(['Date', 'fixture_key'])
    used = sorted({c for v in COLUMNS.values() for x in v.values() for c in x if c in data})
    rows = data[['fixture_key', 'league', 'Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', *used]].to_dict('records')
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_build_chunk, [rows[i::6 * workers] for i in range(6 * workers)]))
    pickle.dump({k: v for p in parts for k, v in p.items()}, open(cache / 'grids.pkl', 'wb'), protocol=5)
    locked = abm.locked(pickle.load(open(cache / 'calfix_build.pkl', 'rb')))
    fixtures = rcf.fixture_frame(locked)
    a2 = abm.a2_distributions(locked, fixtures, workers)
    pickle.dump({k: a2[i] for i, k in enumerate(fixtures.fixture_key)}, open(cache / 'a2.pkl', 'wb'), protocol=5)
    print(f'{len(rows)} matches, {len(a2)} with an A2 forecast')


# --- the pipeline tightening audit -----------------------------------------------------------------------------------

def cut(table: dict, keep: set) -> dict:
    """A chain's table on some of its matches; match days are counted again."""
    fx = table['fixtures']
    mask = fx.fixture_key.isin(keep).to_numpy()
    new = np.full(len(fx), -1)
    new[mask] = np.arange(mask.sum())
    offers = table['offers']
    offers = offers.loc[mask[offers.fi.to_numpy()]].copy()
    offers['fi'] = new[offers.fi.to_numpy()]
    fixtures = fx.loc[mask].reset_index(drop=True)
    fixtures['n_day'] = fixtures.groupby('day').fixture_key.transform('size')
    return {'fixtures': fixtures, 'offers': offers, 'quotes': [q for q, m in zip(table['quotes'], mask) if m]}


def pinnacle_margins(tables: dict) -> dict:
    """Pinnacle's average margin on 1X2 (development, by quote time) and on the main handicap line (the harness's)."""
    import pipeline_tightening as pt
    out = {'ah': pt.FAIR_MARGIN}
    for when, which in (('closing', 'C'), ('early', 'P')):
        dev = tables[which]['fixtures'].phase.eq('development').to_numpy()
        out[when] = float(np.mean([sum(1 / x for x in q['hda']) - 1 for q, d in zip(tables[which]['quotes'], dev) if d]))
    return out


def like_pinnacle(prices: dict, margin: float, margin_ah: float) -> dict:
    """Bet365's margin-free 1X2 and main line at Pinnacle's own average margin."""
    import cagey_drift_check as cdc
    p = 1 / np.array(prices['hda'])
    p /= p.sum()
    return {'hda': tuple(1 / (p * (1 + margin))), 'ou': prices['ou'], 'ah': cdc.pinnacle_like(prices['ah'], 'bet365', margin_ah)}


def swapped(tables: dict, built: dict, a2: dict, keep: set, margins: dict) -> dict:
    """Both chains on Bet365's prices: the audit's own build (pipeline_tightening.build) with the bookmaker changed."""
    import pipeline_tightening as pt
    early, closing = ('bet365', 'early'), ('bet365', 'closing')
    cagey = lambda g: g['D_pow2'] if g['D_pow2'] is not None else g['D']
    usable = {k for k in keep if k in built and all(s in built[k]['grids'] and built[k]['grids'][s]['M'] is not None and
                                                    cagey(built[k]['grids'][s]) is not None for s in (early, closing))}
    out, dist = {}, {}
    for which, source in (('C', closing), ('P', early)):
        fx = tables[which]['fixtures']
        fx = fx.loc[fx.fixture_key.isin(usable)].reset_index(drop=True)
        g = [built[k]['grids'][source] for k in fx.fixture_key]
        quotes = [like_pinnacle(built[k]['prices'][source], margins[source[1]], margins['ah']) for k in fx.fixture_key]
        m, c = np.vstack([x['M'] for x in g]), np.vstack([cagey(x) for x in g])
        out[which] = {'fixtures': fx, 'quotes': quotes, 'offers': pt.offer_table(fx, quotes, c, m, np.vstack([a2[k] for k in fx.fixture_key]))}
        dist[which] = {'keys': {k: i for i, k in enumerate(fx.fixture_key)},
                       'share': pt.figures(pt.ladder_mass(m), 1.)['share'], 'nl': pt.figures(pt.ladder_mass(c), 1.)['nl']}
    for which, other in (('C', 'P'), ('P', 'C')):
        o, fx = out[which]['offers'], out[which]['fixtures']
        at = np.array([dist[other]['keys'].get(k, -1) for k in fx.fixture_key])[o.fi]
        s, line = np.where(o.side > 0, 0, 1), np.round((o.line + 3) * 4).astype(int)
        there = lambda name: np.where(at >= 0, dist[other][name][at, s, line], np.nan)
        if which == 'C':
            o['move'], o['pre_nl'] = 100 * (o.m_share - there('share')), there('nl')
        else:
            o['close_nl'], o['close_share'] = there('nl'), there('share')
        pt.annotate_quotes(out[which])
    pt.link_quotes(out)
    return out


CHANGES = {'no drift skip': {'drift': None}, 'no fill': {'fill': False}, 'both': {'drift': None, 'fill': False}}
CLEAR_RULES = ('Odds floor 1.20', '15 matches at most')
LUCKY = {'live': ({}, {}), 'no drift skip': ({'drift': None}, {}), 'no fill': ({'fill': False}, {}),
         'neither': ({'drift': None, 'fill': False}, {}), 'neither, no drift check': ({'drift': None, 'fill': False}, {'drift': 1e9})}


def differences(table: dict, phase: str) -> tuple:
    """The two rules of 22 December, alone and together: (chain runs, {change: change minus live})."""
    import pipeline_tightening as pt
    pt.PHASES = (phase,)
    weeks = pt.phase_weeks(table['fixtures'])
    runs = {'live': pt.chain(table), **{k: pt.chain(table, **v) for k, v in CHANGES.items()}}
    return runs, {k: pt.compare(runs[k], runs['live'], weeks, 'd')[phase] for k in CHANGES}


def audit_arm(job) -> tuple:
    """Everything the audit measured on validation, for one set of prices and matches."""
    name, tables, phase = job
    warnings.filterwarnings('ignore')
    import pipeline_tightening as pt
    import trigger_review as tr
    c, p = tables['C'], tables['P']
    runs, changes = differences(c, phase)
    weeks, weeks_p = pt.phase_weeks(c['fixtures']), pt.phase_weeks(p['fixtures'])
    out = {'matches': len(c['fixtures']), 'days': int(c['fixtures'].day.nunique()), 'phase': phase, 'changes': changes,
           'stats': {k: pt.summary_of(v, c['fixtures'], weeks, 'd')[phase] for k, v in runs.items()}, 'rules': {}}
    for rule, change in pt.WITHOUT.items():
        out['rules'][rule] = pt.compare(runs['live'], pt.chain(c, **change), weeks, 'd')[phase]
    d3 = pt.part_d3(c, weeks)
    out['move_weight'] = {k: v[phase]['move_weight'] for k, v in d3.items()}
    out['half_point_against'] = d3['every eligible line'][phase]['share_half_point_against']
    out['rating_level'] = {k: pt.gap_stats(runs[k].loc[runs[k].phase.eq(phase)], weeks[phase]) for k in ('live', 'both')}
    out['spread'] = {}
    for k in ('live', 'both'):
        chance = 1 - runs[k].c_nl
        out['spread'][k] = tr.variance_factor(runs[k].lost - chance, chance * (1 - chance), runs[k].week)
    early, late = pt.chain(p, drift=None), runs['no drift skip']
    out['early_price'] = {k: {x: v[phase][x] for x in ('offers', 'log_loss_early', 'log_loss_close', 'cost', 'auc_early', 'auc_close')}
                          for k, v in pt.part_a5(tables, early, late).items() if k != 'chain'}
    nofill = pt.chain(p, drift=None, fill=False)
    out['early_prices_no_fill'] = pt.compare(nofill, early, weeks_p, 'd')[phase]
    picks = pd.concat([v.assign(prices=name, chain=k) for k, v in runs.items()])
    return name, out, picks[['prices', 'chain', 'fixture_key', 'week', 'day', 'side', 'line', 'price', 'c_nl', 'lost', 'ret', 'tier']]


def _lucky_chunk(job) -> list:
    import pipeline_tightening as pt
    warnings.filterwarnings('ignore')
    out = []
    for arm, name, day, frame, draw in job:
        _, a, _ = pt._lucky_day((day, frame, draw, pt.VARIANT_DRAWS))
        out.append((arm, name, pd.DataFrame(a, columns=['seed', 'pick', 'bet']).assign(day=day)))
    return out


def lucky(arms: dict, pool, workers: int) -> dict:
    """The Lucky draw (100 draws a day) on the validation master with and without the two rules, per arm."""
    import pipeline_tightening as pt
    pt.PHASES = ('validation',)
    jobs = [(arm, name, day, frame, draw) for arm, tables in arms.items() for name, (master, draw) in LUCKY.items()
            for day, frame in pt.lucky_records(tables['C'], **master).items()]
    draws = {}
    for part in pool.map(_lucky_chunk, [jobs[i::4 * workers] for i in range(4 * workers)]):
        for arm, name, rows in part:
            draws.setdefault((arm, name), []).append(rows)
    keep, out = ('days', 'pick_lost', 'pick_predicted', 'bet_lost', 'bet_predicted'), {}
    for arm, tables in arms.items():
        fx = tables['C']['fixtures']
        days, weeks = fx.groupby('day').agg(phase=('phase', 'first'), week=('week', 'first'), n_day=('n_day', 'first')), pt.phase_weeks(fx)
        found = {n: pt.lucky_figures(pd.concat(draws[arm, n]).sort_values('day', kind='stable', ignore_index=True), tables['C']['offers'], days, weeks)
                 for n in LUCKY}
        out[arm] = {k: {**{x: v['validation'][x] for x in keep}, **({} if k == 'live' else {'minus_live': {
            t: d['lost'] for t, d in pt.lucky_compare(v, found['live'], days, weeks)['validation'].items()}})} for k, v in found.items()}
    return out


def _random_chunk(job) -> list:
    """The three changes, and the audit's two other clear rules, on the same matches less as many as the doubtful ones,
    taken out at random."""
    table, keys, size, seeds = job
    warnings.filterwarnings('ignore')
    import pipeline_tightening as pt
    out = []
    for seed in seeds:
        keep = set(np.random.default_rng([SEED, seed]).choice(keys, size, replace=False))
        small = cut(table, keep)
        runs, d = differences(small, 'validation')
        weeks = pt.phase_weeks(small['fixtures'])
        d.update({r: pt.compare(runs['live'], pt.chain(small, **pt.WITHOUT[r]), weeks, 'd')['validation'] for r in CLEAR_RULES})
        out.append({k: v['lost']['value'] for k, v in d.items()})
    return out


def by_phase(tables: dict, phase: str) -> dict:
    return {k: cut(tables[k], set(tables[k]['fixtures'].fixture_key[tables[k]['fixtures'].phase.eq(phase)])) for k in ('C', 'P')}


def stage_audit(cache: Path, workers: int) -> None:
    tables = pickle.load(open(cache / 'tables.pkl', 'rb'))
    built, a2 = (pickle.load(open(cache / n, 'rb')) for n in ('grids.pkl', 'a2.pkl'))
    margins, which = pinnacle_margins(tables), groups()
    val, dev = by_phase(tables, 'validation'), by_phase(tables, 'development')
    closed = set(val['C']['fixtures'].fixture_key)
    sub = lambda keep: {k: cut(v, keep) for k, v in val.items()}
    same = closed & which['judged']
    jobs = [('published', val, 'validation'), ('bet365', swapped(val, built, a2, same, margins), 'validation'),
            ('doubtful out', sub(which['doubtful out']), 'validation'), ('narrow out', sub(which['narrow out']), 'validation'),
            ('november on', sub(which['november on']), 'validation'),
            ('development, published', dev, 'development'),
            ('development, bet365', swapped(dev, built, a2, set(dev['C']['fixtures'].fixture_key), margins), 'development')]
    keys = sorted(same)
    left = len(closed & which['doubtful out'])
    c = cut(val['C'], same)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        arms = [pool.submit(audit_arm, j) for j in jobs]
        chunks = [pool.submit(_random_chunk, (c, keys, left, range(i, RANDOM, 2 * workers))) for i in range(2 * workers)]
        found = [a.result() for a in arms]
        random = pd.DataFrame([r for x in chunks for r in x.result()])
        drawn = lucky({n: t for n, t, _ in jobs[:3]}, pool, workers)
    for n, o, _ in found:
        o.update({'lucky': drawn[n]} if n in drawn else {})
    out = {'pinnacle_margins': margins, 'judged': len(same), 'arms': {n: o for n, o, _ in found},
           'random_out': {'matches_left': left, 'draws': len(random), **{k: {'mean': float(random[k].mean()), 'low': float(random[k].quantile(.025)),
                                                                             'high': float(random[k].quantile(.975))} for k in random}}}
    write('results_audit.json', out)
    rows = pd.concat([p for n, _, p in found if not n.startswith('development')])
    write_rows('picks.csv.gz', rows.sort_values(['prices', 'chain', 'day', 'fixture_key', 'side', 'line']))
    reproduced(out)


def reproduced(out: dict) -> None:
    """The published arm must be the audit's own figures."""
    saved = lambda n: json.loads((REPO / 'evaluation' / 'pipeline_tightening' / n).read_text(encoding='utf-8'))
    d, t, e = saved('results_d.json'), saved('results_together.json'), saved('results_e.json')
    worst = 0.
    for arm, phase in (('published', 'validation'), ('development, published', 'development')):
        a = out['arms'][arm]
        pairs = [(a['rules'][k][x], d['d1'][k]['full_minus_without'][phase][x]) for k in d['d1'] for x in ('lost', 'return')]
        pairs += [(a['changes'][k]['lost'], t[f'C|{k}']['minus_live'][phase]['lost']) for k in CHANGES]
        pairs += [(a['move_weight'][k], d['d3'][k][phase]['move_weight']) for k in d['d3']]
        pairs += [(a['early_prices_no_fill']['lost'], t['P|no fill']['minus_live'][phase]['lost'])]
        pairs += [(a['lucky'][k]['bet_lost'], e['after_part_d'][f'master {k}'][phase]['bet_lost']) for k in LUCKY if k != 'live' and 'lucky' in a]
        worst = max([worst, *(abs(x[z] - y[z]) for x, y in pairs for z in ('value', 'low', 'high'))])
    out['reproduces_the_audit_to'] = worst
    write('results_audit.json', out)
    print(f'largest difference from the audit: {worst:.2e}')
    if worst > 1e-6:
        raise SystemExit("the audit's figures are not reproduced")


# --- the other studies -----------------------------------------------------------------------------------------------

def week_mean(values, weeks, weight=None) -> dict:
    """Mean with its 95% interval, whole weeks resampled (evaluation_harness.paired's draws)."""
    v, w = np.asarray(values, float), np.asarray(weeks)
    n = np.ones(len(v)) if weight is None else np.asarray(weight, float)
    ok = np.isfinite(v) & np.isfinite(n)
    names, code = np.unique(w[ok], return_inverse=True)
    top, size = np.bincount(code, (v * n)[ok], len(names)), np.bincount(code, n[ok], len(names))
    draws = np.random.default_rng(SEED).integers(0, len(names), size=(2000, len(names)))
    means = top[draws].sum(1) / size[draws].sum(1)
    return {'n': int(ok.sum()), 'value': float(top.sum() / size.sum()), 'low': float(np.quantile(means, .025)),
            'high': float(np.quantile(means, .975))}


def own_prices(raw: pd.DataFrame, f: pd.DataFrame) -> dict:
    """Log loss of each bookmaker's own margin-free prices against the results. Below zero: the first is better."""
    from ah_close_backtest import settle
    margin = (raw.FTHG - raw.FTAG).to_numpy(int)
    iso = raw.Date.dt.isocalendar()
    weeks = (iso.year.astype(str) + '-W' + iso.week.astype(str).str.zfill(2)).to_numpy()
    after, doubt = (f.date >= STALE).to_numpy(), f.doubtful.to_numpy()
    out = {}
    for name, market in MARKETS.items():
        loss = {}
        for book in ('pinnacle', 'bet365'):
            for when in TIMES:
                p = shares(raw, book, when, market)
                if market == 'hda':
                    v = -np.log(p[np.arange(len(p)), np.where(margin > 0, 0, np.where(margin == 0, 1, 2))])
                elif market == 'ou':
                    v = -np.log(p[np.arange(len(p)), np.where(raw.FTHG + raw.FTAG > 2.5, 0, 1)])
                else:  # refunds count for nothing, half results for half
                    line = pd.to_numeric(raw[COLUMNS[book, when]['ah'][0]], errors='coerce').to_numpy()
                    won, lost = np.array([settle(m, x) if np.isfinite(x) else (np.nan, np.nan) for m, x in zip(margin, line)], float).T
                    v = -(won * np.log(p[:, 0]) + lost * np.log(p[:, 1]))
                loss[book, when] = v
        pairs = {'Pinnacle closing minus Bet365 closing': (('pinnacle', 'closing'), ('bet365', 'closing')),
                 'Pinnacle early minus Bet365 early': (('pinnacle', 'early'), ('bet365', 'early')),
                 'Pinnacle closing minus early': (('pinnacle', 'closing'), ('pinnacle', 'early')),
                 'Bet365 closing minus early': (('bet365', 'closing'), ('bet365', 'early'))}
        out[name] = {}
        for label, (a, b) in pairs.items():
            if market == 'ah' and 'minus early' in label:
                continue  # another line, so another bet
            d = 1000 * (loss[a] - loss[b])
            out[name][label] = {p: week_mean(d[s], weeks[s]) for p, s in (
                ('before', ~after), ('after', after), ('after, doubtful matches', after & doubt), ('after, the rest', after & ~doubt))}
    return out


def ah_losses(dist: np.ndarray, margin: np.ndarray) -> np.ndarray:
    """Mean five-way log loss over the harness's handicap lines (-2 to +2), per match."""
    import pipeline_tightening as pt
    import research_backtest as rb
    mass = pt.ladder_mass(dist)
    at = [int(round((x + 3) * 4)) for x in rb.AH_LINES]
    hit = np.clip(margin, -pt.K, pt.K) + pt.K
    p = sum(mass[k][:, 0][:, at] * pt.MASKS[k][at][:, hit].T for k in mass)
    return -np.log(np.maximum(p, 1e-15)).mean(1)


def _dpow2_chunk(job) -> list:
    """cagey_dpow2_trigger_check's figures per match for one source of prices (both corrections must fit)."""
    import cagey_drift_check as cdc
    import cagey_dpow2_trigger_check as tc
    import pipeline_tightening as pt
    rows, out = job, []
    for key, source, e in rows:
        g = e['grids'][source]
        iso = e['date'].isocalendar()
        loss = {n: float(ah_losses(g[n][None], np.array([e['margin']]))[0]) for n in (*GRIDS, *CORRECTED)}
        row = {'fixture_key': key, 'source': ' '.join(source), 'week': f'{iso.year}-W{iso.week:02d}', **loss}
        prices = e['prices'][source]
        prices = {**prices, 'ah': cdc.pinnacle_like(prices['ah'], source[0], pt.FAIR_MARGIN)}
        for n in CORRECTED:
            bet = tc.safest_bet((pt.SUPPORT, g[n]), (pt.SUPPORT, g['M']), prices, e['margin'])
            row[f'{n}_return'] = None if bet is None else bet[4]
        out.append(row)
    return out


def dpow2(frame: pd.DataFrame) -> dict:
    """D_pow2 against D and against no correction: log loss x 1000 on all handicap lines, and lost bets per 100."""
    out = {'matches': len(frame), 'minus D': week_mean(1000 * (frame.D_pow2 - frame.D), frame.week),
           'minus no correction': week_mean(1000 * (frame.D_pow2 - frame.P), frame.week)}
    names, code = np.unique(frame.week, return_inverse=True)
    draws = np.random.default_rng(SEED).integers(0, len(names), size=(2000, len(names)))
    rate = {}
    for n in CORRECTED:
        r = frame[f'{n}_return'].to_numpy(float)
        lost, bets = np.bincount(code, r < -1e-9, len(names)), np.bincount(code, np.isfinite(r), len(names))
        rate[n] = (100 * lost.sum() / bets.sum(), 100 * lost[draws].sum(1) / bets[draws].sum(1))
        out[f'lost_{n}'] = {'bets': int(bets.sum()), 'value': float(rate[n][0])}
    d = rate['D_pow2'][1] - rate['D'][1]
    out['lost_difference'] = {'value': float(rate['D_pow2'][0] - rate['D'][0]), 'low': float(np.quantile(d, .025)), 'high': float(np.quantile(d, .975))}
    return out


def drift(rows, source) -> dict:
    """The drift check's window 1 test (cagey_drift_check.qualifies) on D_pow2."""
    import cagey_drift_check as cdc
    import pipeline_tightening as pt
    tail = lambda d, k: float(d[np.abs(pt.SUPPORT) >= k].sum())
    frame = pd.DataFrame([{'week': cdc.week_of(e['date']), 'quintile': 'all', 'y2': int(abs(e['margin']) >= 2), 'y3': int(abs(e['margin']) >= 3),
                           **{f'{x}{k}': tail(e['grids'][source][n], k) for x, n in (('c', 'D_pow2'), ('u', 'P')) for k in (2, 3)}}
                          for _, e in rows])
    entry = {'tail_rates': cdc.tail_rates(frame), 'log_loss': cdc.log_loss_gains(frame)}
    return {'matches': len(frame), 'actual_minus_corrected': entry['tail_rates']['pooled']['2plus']['actual_minus_corrected'],
            'gain': entry['log_loss']['2plus']['gain'], **cdc.qualifies(entry)}


def replaced(locked: dict, built: dict, keep: set, source) -> dict:
    """PR #325's build on some validation matches, its market grids and main line from another bookmaker's prices."""
    import cagey_drift_check as cdc
    import pipeline_tightening as pt
    support, out = [int(x) for x in pt.SUPPORT], []
    for f in locked['fixtures']:
        if f['fixture_key'] not in keep:
            continue
        if source is not None:
            e = built[f['fixture_key']]
            g = e['grids'][source]
            p = like_pinnacle(e['prices'][source], sum(1 / x for x in f['hda']) - 1, pt.FAIR_MARGIN)
            f = {**f, 'hda': p['hda'], 'ou': p['ou'], 'ah': p['ah'], 'M': (support, list(g['M'])), 'D': (support, list(g['D'])),
                 'D_pow2': None if g['D_pow2'] is None else (support, list(g['D_pow2']))}
        out.append(f)
    return {**locked, 'fixtures': out, 'inputs': {f['fixture_key']: locked['inputs'][f['fixture_key']] for f in out if f['fixture_key'] in locked['inputs']}}


def _a2_part(job) -> tuple:
    """A2's release guard, or A2 beside one market view, on validation, for one set of prices and matches."""
    name, part, data = job
    warnings.filterwarnings('ignore')
    if part == 'guard':
        import evaluation_harness as eh
        import research_a2_guard as guard
        result = guard.guard(data, json.loads(eh.CONFIG.read_text(encoding='utf-8')))
        out = {'passes': result['passes']}
        for scope in guard.SCOPES:
            found = result['scopes'][scope]['A2']
            out[scope] = {**{k: found[k] for k in ('matches', 'events', 'slope', 'picks_delivered_minus_predicted', 'picks_interval_95')},
                          'clear_bands': len(found['clear_bands'])}
        return name, part, out
    import a2_beyond_market as abm
    events = data.loc[data.in_window]
    weights, slope = abm.weights(events, abm.VIEWS[part]), abm.calibration(events, events[abm.VIEWS[part]])
    return name, part, {**{k: weights[k] for k in ('events', 'matches', 'a2', 'market')},
                        'own_slope': {k: slope[k] for k in ('slope', 'slope_low', 'slope_high', 'level_gap', 'log_loss')}}


def _events(job) -> tuple:
    import a2_beyond_market as abm
    warnings.filterwarnings('ignore')
    return job[0], abm.prepare(job[1], 1)[1]


def _training_chunk(rows) -> list:
    """The correction's own training rows (narrow_margin.match_record on closing prices, power method)."""
    warnings.filterwarnings('ignore')
    import cagey_refit_walk_forward as rw
    import narrow_margin as nm
    from market_implied_calibration import drop_reason
    out = []
    for row, book in rows:
        r = pd.Series(row)
        if book == 'bet365':
            for target, source in rw.BET365_CLOSE.items():
                r[target] = r[source]
        if drop_reason(r) is None:
            record = nm.match_record(r, 'power')
            if record is not None:
                out.append({**record, 'book': book})
    return out


def training_rows(workers: int) -> pd.DataFrame:
    """Every training row before 16 January 2026: Pinnacle's, and Bet365's beside them from 23 July 2025."""
    import historical_benchmark as hb
    from ah_close_backtest import load_division
    from price_edge_backtest import available_seasons
    jobs = []
    for league in EIGHT:
        h = load_division(CACHE, hb.CODES[league], available_seasons(CACHE, hb.CODES[league]))
        h = h.loc[h.Date < END]
        for row in h.to_dict('records'):
            jobs.append((row, 'pinnacle'))
            if row['Date'] >= STALE:
                jobs.append((row, 'bet365'))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_training_chunk, [jobs[i::8 * workers] for i in range(8 * workers)]))
    frame = pd.DataFrame([r for p in parts for r in p])
    frame['Date'], frame['devig_method'] = frame['date'], 'power'
    return frame.sort_values(['date', 'league', 'home_team', 'book'], kind='stable').reset_index(drop=True)


def _refit(job):
    import cagey_refit_walk_forward as rw
    (arm, scheme, month), rows = job
    return (arm, scheme, month), rw.fit_model(rw.window_rows(rows, month, scheme), month, f'check-{arm}-{scheme}-{month.date()}')


def _refit_scores(job) -> list:
    """AH all log loss of today's correction and both refits, per match, on one source of prices."""
    import cagey_refit_walk_forward as rw
    import evaluation_harness as eh
    import market_implied as mi
    from research_calibration_fix import on_support
    warnings.filterwarnings('ignore')
    rows, models, current, source = job
    out = []
    for key, e in rows:
        prices = e['prices'][source]
        grid = eh.market_matrix(prices, 'power')
        loss = {}
        for name, model in (('CUR', current), *((s, models[s, rw.month_start(e['date'])]) for s in rw.SCHEMES)):
            d = on_support(*mi.margin_distribution(eh.cagey_matrix(grid, prices, model, 'power')))
            loss[name] = float(ah_losses(d[None], np.array([e['margin']]))[0])
        iso = e['date'].isocalendar()
        out.append({'fixture_key': key, 'week': f'{iso.year}-W{iso.week:02d}', **loss})
    return out


def refits(cache: Path, built: dict, which: dict, workers: int) -> dict:
    """The monthly refits against today's correction: x1000, above zero = the refit is better."""
    import cagey_refit_walk_forward as rw
    saved = cache / 'training.pkl'
    if not saved.exists():
        pickle.dump(training_rows(workers), open(saved, 'wb'), protocol=5)
    frame = pickle.load(open(saved, 'rb'))
    import historical_benchmark as hb
    names = {code: league for league, code in hb.CODES.items()}
    keys = [f'{names[r.league]}|{r.date.date()}|{r.home_team}|{r.away_team}' for r in frame.itertuples()]
    pin, late = frame.book.eq('pinnacle'), frame.date.ge(STALE)
    training = {'published': frame.loc[pin], 'bet365': frame.loc[pin & ~late | ~pin],
                'doubtful out': frame.loc[pin & (~late | pd.Series(keys, frame.index).isin(which['doubtful out']))]}
    months = sorted({rw.month_start(e['date']) for e in built.values() if e['date'] >= SPLIT})
    jobs = [((a, s, m), t) for a, t in training.items() for m in months for s in rw.SCHEMES]
    current = rw.current_model()
    test = [(k, e) for k, e in built.items() if e['date'] >= SPLIT and e['league'] in EIGHT]
    arms = {'published': (('pinnacle', 'early'), None), 'bet365': (('bet365', 'closing'), which['judged']),
            'doubtful out': (('pinnacle', 'early'), which['doubtful out'])}
    out = {'training_rows': {a: {'all': len(t), 'from_23_july_2025': int(t.date.ge(STALE).sum())} for a, t in training.items()}}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        models = dict(pool.map(_refit, jobs))
        first = models['published', 'R1', months[0]]
        out['first_refit_is_todays_model_to'] = rw.model_gap(first, current)
        for arm, (source, keep) in arms.items():
            rows = [(k, e) for k, e in test if (keep is None or k in keep) and e['grids'].get(source, {}).get('P') is not None]
            mine = {(s, m): models[arm, s, m] for s in rw.SCHEMES for m in months}
            f = pd.DataFrame([r for p in pool.map(_refit_scores, [(rows[i::workers], mine, current, source) for i in range(workers)]) for r in p])
            out[arm] = {'matches': len(f), **{s: week_mean(1000 * (f.CUR - f[s]), f.week) for s in rw.SCHEMES}}
    return out


def tightness(which: dict) -> dict:
    """mismatch_tightness.study without the cagey overlap; development always on Pinnacle."""
    import cagey_drift_check as cdc
    import mismatch_tightness as mt
    import pipeline_tightening as pt
    base, pre = mt.matches('closing'), mt.matches('pre_closing')
    pre = pre.loc[pre.valid]
    out = {}
    keep = mt.QUOTES['closing']
    mt.QUOTES['closing'] = {k: COLUMNS['bet365', 'closing'][k] for k in ('ah', 'hda')}
    original = mt.quote

    def at_pinnacles_margin(row, cols):
        q = original(row, cols)
        if q is not None:
            _, q['ph'], q['pa'] = cdc.pinnacle_like((q['line'], q['ph'], q['pa']), 'bet365', pt.FAIR_MARGIN)
        return q
    mt.quote = at_pinnacles_margin
    try:
        other = mt.matches('closing')
    finally:
        mt.QUOTES['closing'], mt.quote = keep, original
    dev = base.phase.eq('development')
    arms = {'published': base, 'bet365': pd.concat([base.loc[dev], other.loc[~other.phase.eq('development') & other.fixture_key.isin(which['judged'])]]),
            'doubtful out': base.loc[dev | base.fixture_key.isin(which['doubtful out'])]}
    for arm, f in arms.items():
        s = mt.study(f.loc[f.valid], pre, None)
        clear = [r['validation']['window'] for r in s['roi'] if r['judged'] and r['validation']['window'].get('bets', 0) >= mt.MIN_VAL_BETS]
        out[arm] = {'groups_judged': s['groups_judged'], 'qualify_on_development': s['qualify_development'], 'proposal': s['proposal'],
                    'validation_groups': len(clear), 'validation_groups_clear_above_zero': sum(bool(c['interval'] and c['interval']['low'] > 0) for c in clear)}
    return out


def stage_dpow2(cache: Path, workers: int) -> None:
    built, which = pickle.load(open(cache / 'grids.pkl', 'rb')), groups()
    raw = everything()
    out = {'own_prices': own_prices(raw, flags(raw))}
    print('own prices')

    # D_pow2
    want = [(k, s, e) for k, e in built.items() if e['league'] in EIGHT for s in (SOURCES if e['date'] >= SPLIT else SOURCES[2:])
            if s in e['grids'] and all(v is not None for v in e['grids'][s].values())]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = [r for p in pool.map(_dpow2_chunk, [want[i::4 * workers] for i in range(4 * workers)]) for r in p]
    f = pd.DataFrame(rows).sort_values(['source', 'fixture_key'], ignore_index=True)
    f['validation'] = [built[k]['date'] >= SPLIT for k in f.fixture_key]
    at = lambda source, keep=None: f.loc[f.source.eq(source) & f.validation & (True if keep is None else f.fixture_key.isin(keep))]
    published = pd.read_csv(REPO / 'evaluation' / 'cagey_dpow2_trigger' / 'matches.csv.gz')
    dev = published.loc[published.phase.eq('development')]
    mine = at('pinnacle early').set_index('fixture_key')
    theirs = published.loc[published.phase.eq('validation')].set_index('fixture_key')
    assert set(mine.index) == set(theirs.index), 'other matches than the published study'
    out['dpow2'] = {
        'largest_difference_from_the_published_matches': float(max(np.abs(mine[n] - theirs[f'{n}_ah_all'].reindex(mine.index)).max() for n in CORRECTED)),
        'published': dpow2(at('pinnacle early')), 'bet365': dpow2(at('bet365 closing', which['judged'])),
        'bet365 early': dpow2(at('bet365 early', which['judged'])), 'doubtful out': dpow2(at('pinnacle early', which['doubtful out'])),
        'narrow out': dpow2(at('pinnacle early', which['narrow out'])), 'november on': dpow2(at('pinnacle early', which['november on'])),
        'pinnacle closing': dpow2(at('pinnacle closing', which['judged'])),
        'development, published': {'minus D': week_mean(1000 * (dev.D_pow2_ah_all - dev.D_ah_all), dev.week)},
        'development, bet365': dpow2(f.loc[f.source.eq('bet365 closing') & ~f.validation])}
    keys, base = sorted(set(mine.index) & which['judged']), mine.D_pow2 - mine.D
    size = len(set(keys) & which['doubtful out'])
    draws = [1000 * base[np.random.default_rng([SEED, s]).choice(keys, size, replace=False)].mean() for s in range(RANDOM)]
    out['dpow2']['random out'] = {'mean': float(np.mean(draws)), 'low': float(np.quantile(draws, .025)), 'high': float(np.quantile(draws, .975))}
    write_rows('dpow2_matches.csv.gz', f.loc[f.validation].drop(columns='validation'))
    early = {b: at(f'{b} early', which['judged']).set_index('fixture_key') for b in ('pinnacle', 'bet365')}
    both = early['pinnacle'].index.intersection(early['bet365'].index)
    out['bet365_pinnacle_gap'] = {n: week_mean(1000 * (early['bet365'].M - early['pinnacle'].M)[k], early['pinnacle'].week[k])
                                  for n, k in (('validation', both), ('doubtful out', both.intersection(list(which['doubtful out']))))}
    print('D_pow2')

    # the drift check, window 1
    val = [(k, e) for k, e in built.items() if e['date'] >= SPLIT and e['league'] in EIGHT]
    fits = lambda s, keep=None: [(k, e) for k, e in val if s in e['grids'] and all(e['grids'][s][n] is not None for n in ('D_pow2', 'P'))
                                 and (keep is None or k in keep)]
    close = ('pinnacle', 'closing')
    out['drift'] = {'published': drift(fits(close), close), 'bet365': drift(fits(('bet365', 'closing'), which['judged']), ('bet365', 'closing')),
                    'doubtful out': drift(fits(close, which['doubtful out']), close), 'narrow out': drift(fits(close, which['narrow out']), close),
                    'november on': drift(fits(close, which['november on']), close)}
    # Pinnacle's average main-line margin, which prices the lists' own lines (evaluation_harness_config.json)
    f = flags(raw)
    over = 100 * ((1 / odds(raw, COLUMNS['pinnacle', 'early']['ah'][1:])).sum(1) - 1)
    use = (raw.league.isin(EIGHT) & (raw.Date >= START)).to_numpy()
    after, clean = (raw.Date >= SPLIT).to_numpy(), f.fixture_key.isin(which['doubtful out']).to_numpy()
    out['pinnacle_line_margin'] = {k: float(np.nanmean(over[use & s])) for k, s in (
        ('development', ~after), ('validation', after), ('both', after | ~after), ('validation, doubtful out', after & clean))}
    write('results_dpow2.json', out)


def stage_a2(cache: Path, workers: int) -> None:
    import a2_beyond_market as abm
    built, which = pickle.load(open(cache / 'grids.pkl', 'rb')), groups()
    locked = abm.locked(pickle.load(open(cache / 'calfix_build.pkl', 'rb')))
    locked['fixtures'] = [x for x in locked['fixtures'] if x['phase'] == 'validation']
    every = {x['fixture_key'] for x in locked['fixtures']}
    have = lambda s: {k for k in every & which['judged'] if s in built[k]['grids'] and built[k]['grids'][s]['M'] is not None and built[k]['grids'][s]['D'] is not None}
    arms = {'published': replaced(locked, built, every, None),
            'bet365': replaced(locked, built, have(('bet365', 'closing')), ('bet365', 'closing')),
            'bet365 early': replaced(locked, built, have(('bet365', 'early')), ('bet365', 'early')),
            'doubtful out': replaced(locked, built, every & which['doubtful out'], None),
            'narrow out': replaced(locked, built, every & which['narrow out'], None)}
    out = {name: {} for name in arms}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        guards = [pool.submit(_a2_part, (n, 'guard', d)) for n, d in arms.items()]
        events = dict(pool.map(_events, arms.items()))
        views = [pool.submit(_a2_part, (n, v, e)) for n, e in events.items() for v in abm.VIEWS]
        for job in (*guards, *views):
            name, part, found = job.result()
            out[name][part] = found
    write('results_a2.json', out)


def stage_refits(cache: Path, workers: int) -> None:
    write('results_refits.json', refits(cache, pickle.load(open(cache / 'grids.pkl', 'rb')), groups(), workers))


def stage_tightness() -> None:
    write('results_tightness.json', tightness(groups()))


def stage_alarm() -> None:
    """Added after the reruns: the price alarm's line (trigger_review.stop_review, live at 2.85) without validation."""
    import trigger_review as tr
    picks, out = tr.load('picks'), {}
    for name, part in (('both periods, as published', picks), ('development only', picks.loc[picks.phase.eq('development')])):
        out[name] = {k: {x: v[x] for x in ('boundary', 'false_alarm_percent', 'raw_clv')} for k, v in tr.stop_review(part).items()}
    write('results_alarm.json', out)


# --- verdicts --------------------------------------------------------------------------------------------------------

def effect(published: dict, bet365: dict, clean: dict, development: dict | None = None) -> str:
    """rule.md, section 6, for a finding that says something makes a difference."""
    v = [x['value'] for x in (published, bet365, clean)]
    clear = lambda x: x is not None and (x['low'] > 0 or x['high'] < 0)
    holds = [np.sign(x) == np.sign(v[0]) for x in v[1:]]
    if all(holds):
        return 'stands' if min(abs(v[1]), abs(v[2])) >= abs(v[0]) / 2 and (clear(bet365) or not clear(published)) else 'weaker'
    return 'weaker' if any(holds) and clear(development) else 'needs redoing'


def same(published, bet365, clean) -> str:
    """rule.md, section 6, for "no difference", "passes" and "no drift"."""
    return {2: 'stands', 1: 'weaker', 0: 'needs redoing'}[(bet365 == published) + (clean == published)]


def stage_verdicts() -> None:
    import pipeline_tightening as pt
    a = read('results_audit.json')['arms']
    o = {**read('results_dpow2.json'), **{k: read(f'results_{k}.json') for k in ('a2', 'refits', 'tightness')}}
    arms = ('published', 'bet365', 'doubtful out')
    get = lambda f: [f(a[x]) for x in arms] + [f(a['development, published'])]
    out = {'no price-drift skip': effect(*get(lambda x: x['changes']['no drift skip']['lost'])),
           'no fill below 0.75': effect(*get(lambda x: x['changes']['no fill']['lost'])),
           'both together': effect(*get(lambda x: x['changes']['both']['lost']))}
    dev = a['development, published']['rules']
    for rule in pt.WITHOUT:
        if rule == 'Price-drift skip 0.5':
            continue
        answers = [pt.direction(dev[rule]['lost'], a[x]['rules'][rule]['lost']) for x in arms]
        out[f'audit: {rule}'] = {'answers': answers, 'verdict': same(*answers) if answers[0] == 'no measurable effect' else effect(
            *get(lambda x: x['rules'][rule]['lost']))}
    moves = [('helps' if x['move_weight']['nominated, cagey rating']['low'] > 0 else 'hurts' if x['move_weight']['nominated, cagey rating']['high'] < 0
              else 'nothing clear') for x in (a[y] for y in arms)]
    out['audit: price move beside the rating'] = {'answers': moves, 'verdict': same(*moves)}
    level = [bool(x['low'] <= 0 <= x['high']) for x in (a[y]['rating_level']['both']['gap'] for y in arms)]
    out['audit: the rating is right on average'] = {'answers': level, 'verdict': same(*level)}
    early = [bool(a[y]['early_price']['every eligible line']['cost']['low'] > 0) for y in arms]
    out['audit: early prices cost nothing clear on validation'] = {'answers': early, 'verdict': same(*early)}
    before = json.loads((REPO / 'evaluation' / 'pipeline_tightening' / 'results_e.json').read_text(encoding='utf-8'))
    before = before['after_part_d']['master neither, no drift check']['minus_live_chain']['development']
    lucky_ = [[a[y]['lucky']['neither, no drift check']['minus_live'][t] for y in arms] + [before[t]['lost']] for t in ('picks', 'bets')]
    out['audit: Lucky picks after both changes'], out['audit: Lucky trebles after both changes'] = (effect(*x) for x in lucky_)
    d = o['dpow2']
    out['D_pow2 better than D'] = effect(d['published']['minus D'], d['bet365']['minus D'], d['doubtful out']['minus D'], d['development, published']['minus D'])
    worse = [bool(d[x]['lost_difference']['low'] > 0) for x in arms]
    out['D_pow2 loses no more safest-line bets'] = {'answers': worse, 'verdict': same(*worse)}
    answer = lambda key, f: {'answers': [f(o[key][x]) for x in arms], 'verdict': same(*[f(o[key][x]) for x in arms])}
    out['drift check, window 1'] = answer('drift', lambda x: x['qualifies'])
    out['A2 guard'] = answer('a2', lambda x: x['guard']['passes'])
    out['A2 adds nothing beside the cagey rating'] = answer('a2', lambda x: x['cagey']['a2']['low'] > 0)
    verdict = lambda x: 'better' if x['low'] > 0 else 'worse' if x['high'] < 0 else 'about the same'
    for s in ('R1', 'R2'):
        out[f'refit {s}'] = answer('refits', lambda x: verdict(x[s]))
    out['mismatch tightness'] = answer('tightness', lambda x: x['proposal'] is None)
    write('verdicts.json', out)
    print(json.dumps(out, indent=1))


# --- check -----------------------------------------------------------------------------------------------------------

def check() -> int:
    """The main figures again from the saved rows, with other week draws than the study's."""
    audit, others, bad, n = read('results_audit.json')['arms'], read('results_dpow2.json'), 0, 0
    picks, rng = pd.read_csv(HERE / 'picks.csv.gz'), np.random.default_rng(7)

    def one(name, saved, a, b, scale=100.):
        nonlocal bad, n
        weeks = sorted(set(a.week) | set(b.week))
        sums = [x.groupby('week').x.agg(['sum', 'size']).reindex(weeks, fill_value=0.).to_numpy() for x in (a, b)]
        d = rng.integers(0, len(weeks), (4000, len(weeks)))
        value = scale * (sums[0][:, 0].sum() / sums[0][:, 1].sum() - sums[1][:, 0].sum() / sums[1][:, 1].sum())
        s = scale * (sums[0][d, 0].sum(1) / sums[0][d, 1].sum(1) - sums[1][d, 0].sum(1) / sums[1][d, 1].sum(1))
        low, high, width = *np.quantile(s, [.025, .975]), saved['high'] - saved['low']
        ok = abs(value - saved['value']) < .01 and abs(low - saved['low']) < width / 6 and abs(high - saved['high']) < width / 6
        bad, n = bad + (not ok), n + 1
        print('ok ' if ok else 'BAD', name, [round(saved[k], 2) for k in ('value', 'low', 'high')], [round(float(x), 2) for x in (value, low, high)])

    for arm, g in picks.groupby('prices'):
        for k in CHANGES:
            one(f'{arm}: {k}', audit[arm]['changes'][k]['lost'], *(g.loc[g.chain.eq(c)].assign(x=lambda y: y.lost) for c in (k, 'live')))
    f, which = pd.read_csv(HERE / 'dpow2_matches.csv.gz'), groups()
    for arm, source, keep in (('published', 'pinnacle early', None), ('bet365', 'bet365 closing', 'judged'), ('doubtful out', 'pinnacle early', 'doubtful out')):
        g = f.loc[f.source.eq(source) & (True if keep is None else f.fixture_key.isin(which[keep]))]
        one(f'{arm}: D_pow2 minus D', others['dpow2'][arm]['minus D'], g.assign(x=g.D_pow2), g.assign(x=g.D), 1000.)
    size = read('results_size.json')
    for (when, market), col in {(t, m): f'{t}_{c}' for t in TIMES for m, c in MARKETS.items()}.items():
        got = pd.read_csv(HERE / 'gaps.csv.gz')[col].dropna()
        ok = abs(100 * (got > LIMIT).mean() - size['overall'][f'{when} {market}']['after']['over_2']) < .01
        bad, n = bad + (not ok), n + 1
        print('ok ' if ok else 'BAD', f'{when} {market}: over 2 points after 23 July', round(100 * (got > LIMIT).mean(), 1))
    print(f'{n - bad} of {n} figures agree')
    return int(bad > 0)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('stage', choices=('size', 'build', 'audit', 'dpow2', 'a2', 'refits', 'tightness', 'alarm', 'verdicts', 'check'))
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--workers', type=int, default=WORKERS)
    args = parser.parse_args(argv)
    if args.stage in ('build', 'audit', 'dpow2', 'a2', 'refits') and args.cache is None:
        parser.error(f'{args.stage} needs --cache')
    if args.stage == 'size':
        stage_size()
    elif args.stage in ('tightness', 'alarm'):
        {'tightness': stage_tightness, 'alarm': stage_alarm}[args.stage]()
    elif args.stage == 'verdicts':
        stage_verdicts()
    elif args.stage == 'check':
        return check()
    else:
        {'build': stage_build, 'audit': stage_audit, 'dpow2': stage_dpow2, 'a2': stage_a2, 'refits': stage_refits}[args.stage](args.cache, args.workers)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
