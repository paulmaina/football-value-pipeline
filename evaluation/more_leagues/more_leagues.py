"""Would more leagues give fuller lists without losing more bets? (Paul, 23 Dec 2026). Report only: nothing live reads it.

Rule fixed before any new league's file was downloaded: rule.md beside this file. Today's rules come unchanged from
scripts/pipeline_tightening.py (PR #374); this file only adds the nine new leagues, on the cagey tier alone.

    python -I more_leagues.py pack  --files CSV_FOLDER                    # matches.csv.gz, sources.json
    python -I more_leagues.py build --tables TABLES.pkl --cache CACHE.pkl  # market grids and offers (two minutes)
    python -I more_leagues.py run   --cache CACHE.pkl                      # results.json, picks.csv.gz, lucky.csv.gz
    python -I more_leagues.py margins    --cache CACHE.pkl                 # live_margins.json, after the fact
    python -I more_leagues.py one-by-one --cache CACHE.pkl                 # one_by_one.json, after `run` and `margins`
    python -I more_leagues.py needs                                        # live_needs.json: snapshots and names
    python -I more_leagues.py check                                        # headline figures again, from the saved files

CSV_FOLDER holds football-data.co.uk's <season>_<division>.csv, seasons 2019/20 to 2024/25 only. TABLES.pkl is
`scripts/pipeline_tightening.py build` and `facts` (locked: no holdout match is in it). matches.csv.gz keeps every price
and score used, so `build` needs no download. No API request, no declaration, no ledger.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import io
import json
import pickle
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
sys.path[:0] = [str(REPO), str(REPO / 'scripts')]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import pipeline_tightening as pt  # noqa: E402

NEW = {'League One': 'E2', 'League Two': 'E3', 'Scottish Premiership': 'SC0', '2. Bundesliga': 'D2', 'Serie B': 'I2',
       'Segunda': 'SP2', 'Ligue 2': 'F2', 'Belgium': 'B1', 'Greece': 'G1'}
TODAY = pt.DIVISIONS
SEASONS = ('1920', '2021', '2122', '2223', '2324', '2425')
START, END = pd.Timestamp('2022-08-01'), pd.Timestamp('2025-07-01')  # the three complete seasons; END is exclusive
ALL_TODAY_FROM = '2023-03-03'  # the saved build holds all nine of today's leagues from here
CLOSE = ('PSCH', 'PSCD', 'PSCA', 'PC>2.5', 'PC<2.5', 'AHCh', 'PCAHH', 'PCAHA')
EARLY = ('PSH', 'PSD', 'PSA', 'P>2.5', 'P<2.5', 'AHh', 'PAHH', 'PAHA')
WORKERS = 9


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def write_gz(path: Path, frame: pd.DataFrame, digits: str = '%.6f') -> None:
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False, float_format=digits, lineterminator='\n')
    with open(path, 'wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as f:
        f.write(buffer.getvalue().encode('utf-8'))


def write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=1, default=pt._plain) + '\n', encoding='utf-8', newline='\n')


def main_overround(frame: pd.DataFrame) -> float:
    """Median closing margin on the main handicap line (percent) of matches with usable closing prices."""
    from market_implied_calibration import drop_reason
    ok = [drop_reason(r) is None for _, r in frame.iterrows()]
    f = frame.loc[ok]
    return float((100 * (1 / f.PCAHH.astype(float) + 1 / f.PCAHA.astype(float) - 1)).median())


def pack(files: Path) -> dict:
    """Every price and score this study uses: the new leagues' matches, and today's leagues' margins per season."""
    from ah_close_backtest import load_division
    frames, sources = [], {}
    for league, division in NEW.items():
        for season in SEASONS:
            sources[f'{season}_{division}.csv'] = hashlib.sha256((files / f'{season}_{division}.csv').read_bytes()).hexdigest()
        h = load_division(files, division, SEASONS)
        if h.Date.max() >= END:
            raise ValueError(f'{league}: a match from 1 July 2025 on reached the study')
        frames.append(h.assign(league=league).reindex(columns=['league', 'Season', 'Date', 'Time', 'HomeTeam', 'AwayTeam',
                                                               'FTHG', 'FTAG', *CLOSE, *EARLY]))
    matches = pd.concat(frames, ignore_index=True)
    matches['Date'] = matches.Date.dt.strftime('%Y-%m-%d')
    for c in (*CLOSE, *EARLY):
        matches[c] = pd.to_numeric(matches[c], errors='coerce')
    write_gz(OUT / 'matches.csv.gz', matches, '%g')
    margins = {}
    for season in SEASONS:
        parts = []
        for division in TODAY.values():
            for folder in (REPO / '.football_cache', REPO / '.football_cache' / 'domestic_backfill', files):
                if (folder / f'{season}_{division}.csv').exists():
                    parts.append(load_division(folder, division, [season]))
                    break
            else:
                raise FileNotFoundError(f'{season}_{division}.csv')
        margins[season] = main_overround(pd.concat(parts, ignore_index=True))
    result = {'files': sources, 'matches': len(matches), 'first': matches.Date.min(), 'last': matches.Date.max(),
              'today_median_main_margin': margins}
    write_json(OUT / 'sources.json', result)
    return {k: v for k, v in result.items() if k != 'files'}


def _grids(rows: list) -> list:
    """Per match: usable closing prices, the margin-free grid, the corrected one, and the earlier margin-free grid."""
    warnings.filterwarnings('ignore')
    import cagey_drift_check as cdc
    import evaluation_harness as eh
    import market_implied as mi
    import narrow_margin as nm
    from research_calibration_fix import on_support
    models = {n: nm.load(v) for n, (v, _) in cdc.CORRECTIONS.items()}
    out = []
    for r in rows:
        prices, why = cdc.close_prices(pd.Series(r), 'window_1')
        if prices is None:
            out.append({'left_out': why})
            continue
        try:
            plain = eh.market_matrix(prices, cdc.CORRECTIONS['D'][1])
            try:
                cagey, source = eh.cagey_matrix(eh.market_matrix(prices, cdc.CORRECTIONS['D_pow2'][1]), prices, models['D_pow2'],
                                                cdc.CORRECTIONS['D_pow2'][1]), 'D_pow2'
            except ValueError:
                cagey, source = eh.cagey_matrix(plain, prices, models['D'], cdc.CORRECTIONS['D'][1]), 'D'
        except ValueError:
            out.append({'left_out': 'fit_failed'})
            continue
        got = {'prices': prices, 'source': source, 'M': on_support(*mi.margin_distribution(plain)),
               'cagey': on_support(*mi.margin_distribution(cagey)), 'early': None}
        if r.get('early'):
            shown = {**r, **{c: r.get(e) for c, e in zip(CLOSE, EARLY)}}  # the same filter on the earlier prices
            early, _ = cdc.close_prices(pd.Series(shown), 'window_1')
            try:
                got['early'] = None if early is None else \
                    on_support(*mi.margin_distribution(eh.market_matrix(early, cdc.CORRECTIONS['D'][1])))
            except ValueError:
                pass
        out.append(got)
    return out


def fit_all(frame: pd.DataFrame, workers: int) -> list:
    rows = frame.to_dict('records')
    chunks = [rows[i:i + 100] for i in range(0, len(rows), 100)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return [x for part in pool.map(_grids, chunks) for x in part]


@contextlib.contextmanager
def extra_margin(points: float):
    """Pinnacle's live margins by distance from the main line, raised by `points` (percent)."""
    import master_ratio_ladder_backtest as mrbl
    before = mrbl.LIVE_MARGINS
    mrbl.LIVE_MARGINS = {d: v + points / 100 for d, v in before.items()}
    try:
        yield
    finally:
        mrbl.LIVE_MARGINS = before


def fixture_table(frame: pd.DataFrame) -> pd.DataFrame:
    date = pd.to_datetime(frame.Date)
    iso = date.dt.isocalendar()
    return pd.DataFrame({
        'fixture_key': ['|'.join(x) for x in zip(frame.league, date.dt.strftime('%Y-%m-%d'), frame.HomeTeam, frame.AwayTeam)],
        'league': frame.league.to_numpy(), 'season': frame.Season.astype(str).to_numpy(), 'date': date.to_numpy(),
        'day': date.dt.strftime('%Y-%m-%d').to_numpy(), 'week': [f'{y}-W{w:02d}' for y, w in zip(iso.year, iso.week)],
        'time': frame.Time.fillna('').astype(str).to_numpy(), 'home_team': frame.HomeTeam.to_numpy(),
        'away_team': frame.AwayTeam.to_numpy(), 'margin': (frame.FTHG.astype(int) - frame.FTAG.astype(int)).to_numpy(),
        'fresh': False, 'home_for': '', 'away_for': ''})


RESEARCH = ['r_raw', 'r_pp', 'r_er', 'r_nl']


def market_offers(fixtures: pd.DataFrame, fits: list, extra: float) -> pd.DataFrame:
    """The audit's offer table on the market views alone: research columns empty."""
    m, cagey = (np.vstack([f[k] for f in fits]) for k in ('M', 'cagey'))
    with extra_margin(extra):
        o = pt.offer_table(fixtures, [f['prices'] for f in fits], cagey, m, m)
    o[RESEARCH] = np.nan
    o['move'] = np.nan
    known = np.array([f['early'] is not None for f in fits])
    if known.any():
        early = np.vstack([f['early'] if f['early'] is not None else f['M'] for f in fits])
        share = pt.figures(pt.ladder_mass(early), 1.)['share']
        s, l = np.where(o.side > 0, 0, 1), np.round((o.line + 3) * 4).astype(int)
        o['move'] = np.where(known[o.fi], 100 * (o.m_share - share[o.fi, s, l]), np.nan)
    return o.loc[o.mkt.eq('AH')]


def joined(parts: list) -> dict:
    """Several (fixtures, offers) as one table with one numbering."""
    fixtures, offers, at = [], [], 0
    for f, o in parts:
        fixtures.append(f)
        offers.append(o.assign(fi=o.fi + at))
        at += len(f)
    return {'fixtures': pd.concat(fixtures, ignore_index=True), 'offers': pd.concat(offers, ignore_index=True)}


def build(tables: Path, workers: int) -> dict:
    from ah_close_backtest import load_division
    margins = json.loads((OUT / 'sources.json').read_text(encoding='utf-8'))['today_median_main_margin']
    new = pd.read_csv(OUT / 'matches.csv.gz', dtype={'Season': str}, low_memory=False)
    if pd.to_datetime(new.Date).max() >= END:
        raise ValueError('a match from 1 July 2025 on reached the study')

    # today's leagues: the saved build, and the matches of the three seasons it lacks
    saved = pickle.load(open(tables, 'rb'))['C']
    fx, off = saved['fixtures'], saved['offers']
    keep = (fx.date >= START) & (fx.date < END)
    number = pd.Series(np.cumsum(keep) - 1, index=fx.index)
    off = off.loc[off.mkt.eq('AH') & off.fi.isin(fx.index[keep])]
    off = off.assign(fi=off.fi.map(number))
    fx = fx.loc[keep].reset_index(drop=True)
    fx['season'] = [f'{(d.year if d.month >= 7 else d.year - 1) % 100:02d}{(d.year + 1 if d.month >= 7 else d.year) % 100:02d}'
                    for d in fx.date]
    have = set(zip(fx.league, fx.season, fx.home_team, fx.away_team))
    lacking = []
    for league, division in TODAY.items():
        h = load_division(REPO / '.football_cache', division, ['2223', '2324', '2425']).assign(league=league)
        h = h.loc[(h.Date >= START) & (h.Date < END)]
        lacking.append(h.loc[[k not in have for k in zip(h.league, h.Season, h.HomeTeam, h.AwayTeam)]])
    lacking = pd.concat(lacking, ignore_index=True)

    everything = pd.concat([new.assign(early=True), lacking.assign(early=False, Date=lacking.Date.dt.strftime('%Y-%m-%d'))],
                           ignore_index=True).reindex(columns=[*new.columns, 'early'])
    fits = fit_all(everything, workers)
    everything['ok'] = ['prices' in f for f in fits]
    everything['why'] = [f.get('left_out', '') for f in fits]
    coverage, extras, parts, plain_parts, warm = {}, {}, [], [], []
    for (league, season), g in everything.loc[everything.early].groupby(['league', 'Season'], sort=False):
        ok = g.loc[g.ok]
        row = {'matches': len(g), 'usable': len(ok), 'why': g.loc[~g.ok, 'why'].value_counts().to_dict(),
               'with_earlier_prices': sum(fits[i]['early'] is not None for i in ok.index),
               'on_older_correction': sum(fits[i]['source'] == 'D' for i in ok.index)}
        coverage.setdefault(league, {})[season] = row
        if len(ok) < len(g) / 2:
            row['left_out_whole'] = True
            continue
        own = float((100 * (1 / ok.PCAHH + 1 / ok.PCAHA - 1)).median())
        row['main_margin'], row['extra_margin'] = own, own - margins[season]
        fixtures, here = fixture_table(ok), [fits[i] for i in ok.index]
        parts.append((fixtures, market_offers(fixtures, here, own - margins[season])))
        plain_parts.append((fixtures, market_offers(fixtures, here, 0.)))
    ok = everything.loc[~everything.early & everything.ok]
    fixtures = fixture_table(ok)
    warm = (fixtures, market_offers(fixtures, [fits[i] for i in ok.index], 0.))
    keep_columns = fixtures.columns
    today = (fx.reindex(columns=keep_columns), off.drop(columns=[c for c in off if c not in parts[0][1]]))
    today[0][['home_for', 'away_for']] = today[0][['home_for', 'away_for']].fillna('')
    return {'today': joined([today, warm]), 'new': joined(parts), 'new_no_extra': joined(plain_parts), 'coverage': coverage,
            'today_coverage': {'saved': len(fx), 'added': len(ok), 'added_left_out': int((~everything.early & ~everything.ok).sum()),
                               'added_by_league': ok.league.value_counts().to_dict()}}


# ---------------------------------------------------------------------------
# Lists
# ---------------------------------------------------------------------------

TODAYS_RULES = {**pt.FULL, 'drift': None, 'fill': False}
RULES = {'old rules': dict(pt.FULL), 'no drift skip': {**pt.FULL, 'drift': None}, 'no fill': {**pt.FULL, 'fill': False},
         'new rules': TODAYS_RULES}
NO_LIMIT = 10 ** 6
SAMPLES, SEED = pt.SAMPLES, pt.SEED
DRAWS = 100
_FRAMES = None


def nominations(offers: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Both lists where the match has a research rating, else the cagey tier alone, with each nomination's skips."""
    rated = offers.r_nl.notna()
    parts = [pt.flags(pt.nominate(o, c), c) for o, c in ((offers.loc[rated], cfg), (offers.loc[~rated], {**cfg, 'lists': 'cagey'}))
             if len(o)]
    return pd.concat(parts).sort_index()


def listed(table: dict) -> dict:
    """A table ready for the audit's select(): fixtures with the columns it copies."""
    fx = table['fixtures'].assign(phase='development')
    fx['n_day'] = fx.groupby('day').fixture_key.transform('size')
    return {'fixtures': fx, 'offers': table['offers']}


def _start(path):
    global _FRAMES
    _FRAMES = pickle.load(open(path, 'rb'))


def _arm(job) -> tuple:
    """(name, picks): one master, from the saved nominations of `frame`, for some leagues, days and rules."""
    name, frame, leagues, since, cfg = job
    rows, fx = _FRAMES[frame]
    use = fx.league.isin(leagues) & (fx.date >= since)
    return name, pt.select(rows.loc[use.to_numpy()[rows.fi]], fx, cfg)


def arms(path: Path, jobs: list, workers: int) -> dict:
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs)), initializer=_start, initargs=(path,)) as pool:
        return dict(pool.map(_arm, jobs))


def _lucky_day(job):
    """One day's draws under one Lucky rule: (day, array of seed, pick, bet)."""
    import lucky_picks as lp
    day, frame, rule = job
    config = lp.tiered_config(lp.load_config(), rule)
    inside, _ = lp.candidates(frame, config)
    slots, legs, out = int(config['tiers']['picks']), int(config['tiers'][lp.SAFETY]['bet_legs']), []
    for s in range(DRAWS):
        seed = hashlib.sha256(f'more-leagues|{day}|{s}'.encode()).hexdigest()
        out += [(s, r['pick'], r['lucky_bet']) for r in lp.bets(lp._tier_stage(inside, slots, seed, config), seed, legs)]
    return day, np.array(out, dtype=np.int64).reshape(-1, 3)


def lucky_frames(rows: pd.DataFrame, fixtures: pd.DataFrame, picks: pd.DataFrame) -> dict:
    """{day: that day's nominations as the live master file holds them} (pipeline_tightening.lucky_records)."""
    rows = rows.loc[rows.fi.isin(set(picks.fi))]
    fx = fixtures.loc[rows.fi]
    f = pd.DataFrame({
        'pick': rows.index, 'kickoff_utc': [f'{d}T12:00:00Z' for d in fx.day], 'day': fx.day.to_numpy(), 'league': fx.league.to_numpy(),
        'home_team': fx.home_team.to_numpy(), 'away_team': fx.away_team.to_numpy(),
        'market': [pt.market(m, s, x) for m, s, x in zip(rows.mkt, rows.side, rows.line)], 'bookmaker': 'Pinnacle',
        'offered_decimal_odds': rows.price.to_numpy(), 'in_value_shortlist': rows.in_value.to_numpy(), 'in_cagey_tier': rows.in_cagey.to_numpy(),
        'cagey_no_loss_probability': rows.c_nl.to_numpy(), 'research_no_loss_probability': rows.r_nl.to_numpy(),
        'ranking_no_loss_probability': rows.rating.to_numpy(), 'both_agree': rows.both_agree.to_numpy(), 'gap_points': rows.gap.to_numpy(),
        'heads_up_for': np.where(rows.side > 0, fx.home_for, fx.away_for), 'new_master_price_move_points': rows.move.to_numpy()})
    f['new_master_rank'] = f.pick.map(picks['rank'])
    f['new_master_decision'] = np.where(f.new_master_rank.notna(), 'SHORTLISTED', 'NOT_SHORTLISTED')
    return dict(list(f.groupby('day', sort=True)))


def lucky_days(jobs: list, workers: int) -> pd.DataFrame:
    """Per arm and day, averaged over the draws: picks and full trebles, lost, predicted lost and returned.
    `jobs`: (arm, rows, fixtures, picks, offers, rule)."""
    flat = [(name, (day, frame, rule)) for name, rows, fx, picks, _, rule in jobs for day, frame in lucky_frames(rows, fx, picks).items()]
    drawn = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for (name, _), (day, a) in zip(flat, pool.map(_lucky_day, [j for _, j in flat], chunksize=25)):
            drawn.setdefault(name, []).append(pd.DataFrame(a, columns=['seed', 'pick', 'bet']).assign(day=day))
    out = []
    for name, _, fx, _, offers, _ in jobs:
        d, week = pd.concat(drawn[name], ignore_index=True), fx.drop_duplicates('day').set_index('day').week
        o, bets = offers.loc[d.pick], pt.bet_table(d, offers)
        days = d.assign(lost=o.lost.to_numpy(), ret=o.ret.to_numpy(), chance=1 - o.c_nl.to_numpy()).groupby('day').agg(
            picks=('pick', 'size'), picks_lost=('lost', 'sum'), picks_predicted=('chance', 'sum'), picks_ret=('ret', 'sum'))
        full = bets.loc[bets.legs.eq(3)].groupby('day').agg(trebles=('lost', 'size'), trebles_lost=('lost', 'sum'),
                                                            trebles_predicted=('chance', 'sum'), trebles_ret=('ret', 'sum'))
        days = days.join(full).fillna(0.) / DRAWS
        out.append(days.reset_index().assign(arm=name, week=lambda t: t.day.map(week)))
    return pd.concat(out, ignore_index=True)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def interval(value: float, samples: np.ndarray) -> dict:
    s = samples[np.isfinite(samples)]
    q = lambda x: float(np.quantile(s, x))
    return {'value': float(value), 'low': q(.025), 'high': q(.975), 'low90': q(.05), 'high90': q(.95), 'low975': q(.0125), 'high975': q(.9875),
            'se': float(s.std(ddof=1))}


def ratio(weeks: pt.Weeks, frame: pd.DataFrame, top: str, bottom: str) -> tuple:
    a, b = weeks.sums(frame.week, frame[top]), weeks.sums(frame.week, frame[bottom])
    with np.errstate(divide='ignore', invalid='ignore'):
        return 100 * a.sum() / b.sum(), 100 * (weeks.counts @ a) / (weeks.counts @ b)


def day_sums(picks: pd.DataFrame, arm: str) -> pd.DataFrame:
    return picks.assign(predicted=1 - picks.c_nl).groupby(['week', 'day'], as_index=False).agg(
        picks=('lost', 'size'), lost=('lost', 'sum'), predicted=('predicted', 'sum'), ret=('ret', 'sum')).assign(arm=arm)


def level(days: pd.DataFrame, weeks: pt.Weeks, seasons: float, fixed: set) -> dict:
    """One master: lost, predicted, return, and how full its days are."""
    size = days.set_index('day').picks
    d = days.assign(gap=days.lost - days.predicted)
    return {'picks': int(size.sum()), 'days_with_picks': int(len(size)), 'lost': interval(*ratio(weeks, days, 'lost', 'picks')),
            'predicted_lost': 100 * float(days.predicted.sum() / size.sum()), 'gap': interval(*ratio(weeks, d, 'gap', 'picks')),
            'return': interval(*ratio(weeks, days, 'ret', 'picks')), 'picks_per_day': float(size.mean()),
            'nine_a_season': float((size >= 9).sum() / seasons), 'fifteen_a_season': float((size >= 15).sum() / seasons),
            'share_nine': 100 * float((size.reindex(sorted(fixed), fill_value=0) >= 9).mean())}


def change(a: pd.DataFrame, b: pd.DataFrame, weeks: pt.Weeks, top: str = 'lost', bottom: str = 'picks') -> dict:
    """a minus b per 100, the same resampled weeks on both sides."""
    (va, sa), (vb, sb) = ratio(weeks, a, top, bottom), ratio(weeks, b, top, bottom)
    return interval(va - vb, sa - sb)


def nine_days(days: pd.DataFrame) -> set:
    return set(days.loc[days.picks >= 9, 'day'])


def swapped(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Picks only the first or only the second master makes: how many, lost and predicted lost per 100."""
    key = lambda f: list(zip(f.day, f.league, f.home_team, f.away_team, f.side, f.line))
    ka, kb, out = set(key(a)), set(key(b)), {}
    for name, f, other in (('let_in', a, kb), ('pushed_out', b, ka)):
        g = f.loc[[k not in other for k in key(f)]]
        out[name] = {'picks': len(g), 'lost': 100 * float(g.lost.mean()) if len(g) else None,
                     'predicted_lost': 100 * float(1 - g.c_nl.mean()) if len(g) else None}
    return out


def league_verdict(row: dict, passes: dict) -> str:
    if all(passes.values()):
        return 'WORTH ADDING'
    if not passes['L1'] and row['own']['gap']['low'] > 0:
        return 'RATINGS FAIL'
    return 'NOT SHOWN' if passes['L2'] else 'NOT WORTH IT'


def run(cache: Path, workers: int) -> dict:
    data = pickle.load(open(cache, 'rb'))
    both = listed(joined([(data[k]['fixtures'], data[k]['offers']) for k in ('today', 'new')]))
    plain = listed(joined([(data[k]['fixtures'], data[k]['offers']) for k in ('today', 'new_no_extra')]))
    market_only = {**both, 'offers': both['offers'].assign(**{c: np.nan for c in RESEARCH})}
    frames = {'main': (nominations(both['offers'], TODAYS_RULES), both['fixtures']),
              'plain': (nominations(plain['offers'], TODAYS_RULES), plain['fixtures']),
              'market only': (nominations(market_only['offers'], TODAYS_RULES), both['fixtures'])}
    new_only = both['fixtures'].league.isin(NEW).to_numpy()[both['offers'].fi]
    for name, cfg in RULES.items():
        frames[name] = (nominations(both['offers'].loc[new_only], cfg), both['fixtures'])
    saved = cache.with_name('nominations.pkl')
    pickle.dump(frames, open(saved, 'wb'), protocol=5)
    today, new, first = list(TODAY), list(NEW), pd.Timestamp('2019-07-01')
    unlimited = {**TODAYS_RULES, 'target': NO_LIMIT}
    jobs = [('today', 'main', today, START, TODAYS_RULES), ('all nine', 'main', today + new, START, TODAYS_RULES)]
    jobs += [(f'today + {l}', 'main', [*today, l], START, TODAYS_RULES) for l in new]
    jobs += [(f'own | {l}', 'main', [l], first, unlimited) for l in new]
    jobs += [(f'own, no extra margin | {l}', 'plain', [l], first, unlimited) for l in new]
    jobs += [(f"own | {l}", 'main', [l], START, unlimited) for l in today]
    jobs += [('market only: today', 'market only', today, START, TODAYS_RULES), ('market only: all nine', 'market only', today + new, START, TODAYS_RULES),
             ('no extra margin: all nine', 'plain', today + new, START, TODAYS_RULES)]
    jobs += [(f'rules | {k}', k, new, first, cfg) for k, cfg in RULES.items()]
    picks = arms(saved, jobs, workers)

    fx = both['fixtures']
    span = pt.Weeks(fx.loc[fx.date >= START, 'week'])
    fixed = set(picks['today'].day)
    sums = {k: day_sums(v, k) for k, v in picks.items()}
    base = sums['today']
    out = {'rule': 'evaluation/more_leagues/rule.md', 'coverage': data['coverage'], 'today_coverage': data['today_coverage'],
           'premise': premise(sums['today']), 'leagues': {}, 'masters': {}, 'repeats': {}, 'december': {}, 'lucky': {}}
    gain = lambda name, other: (len(nine_days(sums[name])) - len(nine_days(sums[other]))) / 3
    for l in new:
        own = picks[f'own | {l}']
        seasons = sum(not v.get('left_out_whole') for v in data['coverage'][l].values())
        weeks = pt.Weeks(fx.loc[fx.league.eq(l), 'week'])
        row = {'own': own_level(sums[f'own | {l}'], weeks, seasons), 'matches': int(fx.league.eq(l).sum()), 'seasons': seasons,
               'last_three_seasons': own_level(sums[f'own | {l}'].loc[lambda d: d.day >= '2022-07-01'], weeks, 3),
               'no_extra_margin': own_level(sums[f'own, no extra margin | {l}'], weeks, seasons),
               'by_season': by_season(own), 'every_line': every_line(both, l, weeks), 'odds': float(own.price.mean()),
               'alone': {**level(sums[f'today + {l}'], span, 3, fixed), 'change': change(sums[f'today + {l}'], base, span),
                         'return_change': change(sums[f'today + {l}'], base, span, 'ret'), 'more_nine_days': gain(f'today + {l}', 'today')}}
        out['leagues'][l] = row
    out['todays_leagues'] = {l: {**own_level(sums[f'own | {l}'], pt.Weeks(fx.loc[fx.league.eq(l) & (fx.date >= START), 'week']), 3),
                                 'matches': int((fx.league.eq(l) & (fx.date >= START)).sum())} for l in today}

    first_pass = {l: {'L1': r['own']['gap']['high90'] < 3, 'L3': r['alone']['change']['high'] < 1, 'L4': r['own']['picks'] >= 300}
                  for l, r in out['leagues'].items()}
    able = [l for l in new if all(first_pass[l].values())]
    more = [('able', 'main', [*today, *able], START, TODAYS_RULES)]
    more += [(f'able without {l}', 'main', [*today, *[x for x in able if x != l]], START, TODAYS_RULES) for l in able]
    got = arms(saved, more, workers)
    picks.update(got)
    sums.update({k: day_sums(v, k) for k, v in got.items()})
    for l, row in out['leagues'].items():
        row['last_added'] = gain('able', f'able without {l}') if l in able else None
        row['passes'] = {**first_pass[l], 'L2': max(row['alone']['more_nine_days'], row['last_added'] or 0) >= 5}
        row['verdict'] = league_verdict(row, row['passes'])
    chosen = [l for l in new if out['leagues'][l]['verdict'] == 'WORTH ADDING']
    if chosen:
        name = 'today + chosen'
        extra = [(name, 'main', [*today, *chosen], START, TODAYS_RULES), (f'market only: {name}', 'market only', [*today, *chosen], START, TODAYS_RULES),
                 (f'no extra margin: {name}', 'plain', [*today, *chosen], START, TODAYS_RULES)]
        got = arms(saved, extra, workers)
        picks.update(got)
        sums.update({k: day_sums(v, k) for k, v in got.items()})
    out['chosen'], out['able'] = chosen, able

    compare = ['all nine'] + (['today + chosen'] if chosen else [])
    out['masters']['today'] = level(base, span, 3, fixed)
    for name in compare:
        out['masters'][name] = {**level(sums[name], span, 3, fixed), 'change': change(sums[name], base, span), 'return_change': change(sums[name], base, span, 'ret'),
                                'swapped': swapped(picks[name], picks['today']), 'weekdays': weekdays(sums[name], base),
                                'from_new_leagues': 100 * float(picks[name].league.isin(new).mean()), 'by_source': by_source(picks[name], span)}
        late = lambda d: d.loc[d.day >= ALL_TODAY_FROM]
        kept = {d for d in fixed if d >= ALL_TODAY_FROM}
        part = pt.Weeks(late(sums[name]).week.tolist() + late(base).week.tolist())
        repeats = {'only days from 3 March 2023': (late(sums[name]), late(base), part, (END - pd.Timestamp(ALL_TODAY_FROM)).days / 365.25, kept),
                   'every league on the cagey tier alone': (sums[f'market only: {name}'], sums['market only: today'], span, 3, set(sums['market only: today'].day)),
                   'no extra margin for new leagues': (sums[f'no extra margin: {name}'], base, span, 3, fixed)}
        out['repeats'][name] = {k: {'before': level(b, w, n, f), 'after': level(a, w, n, f), 'change': change(a, b, w)} for k, (a, b, w, n, f) in repeats.items()}
    out['masters']['weekdays_today'] = weekday_table(base)

    # Lucky trebles, and the December test
    main_rows, offers = frames['main'][0], both['offers']
    lucky_jobs = [(k, main_rows.loc[(fx.league.isin([*today, *(new if k == 'all nine' else chosen if 'chosen' in k else [])]) & (fx.date >= START)).to_numpy()[main_rows.fi]],
                   fx, picks[k], offers, 'lucky-picks-v13') for k in ['today', *compare]]
    lucky_jobs += [(f'rules | {k}', frames[k][0], fx, picks[f'rules | {k}'], offers, rule) for k, rule in (('old rules', 'lucky-picks-v10'), ('new rules', 'lucky-picks-v13'))]
    lucky = lucky_days(lucky_jobs, workers)
    all_new = pt.Weeks(fx.loc[fx.league.isin(new), 'week'])
    get = lambda k: lucky.loc[lucky.arm.eq(k)]
    for k in ['today', *compare]:
        out['lucky'][k] = lucky_level(get(k), span, 3)
        if k != 'today':
            out['lucky'][k].update(change=change(get(k), get('today'), span, 'trebles_lost', 'trebles'), pick_change=change(get(k), get('today'), span, 'picks_lost', 'picks'),
                                   return_change=change(get(k), get('today'), span, 'trebles_ret', 'trebles'))
    if chosen:
        m, t = out['masters']['today + chosen'], out['lucky']['today + chosen']
        out['set_passes'] = {'S1': m['change']['high'] < 1, 'S2': t['change']['value'] <= 2 and t['change']['high'] < 5,
                             'S3': m['share_nine'] - out['masters']['today']['share_nine'] >= 10}
    seasons = len(SEASONS)
    old_days = set(picks['rules | old rules'].day)
    for k in RULES:
        out['december'][k] = level(sums[f'rules | {k}'], all_new, seasons, old_days)
    for k in ('new rules', 'no drift skip', 'no fill'):
        a, b = sums[f'rules | {k}'], sums['rules | old rules']
        out['december'][k].update(change=change(a, b, all_new), return_change=change(a, b, all_new, 'ret'),
                                  swapped=swapped(picks[f'rules | {k}'], picks['rules | old rules']))
    c = out['december']['new rules']['change']
    out['december']['verdict'] = 'CONFIRMED' if c['high'] < 0 else 'CONTRADICTED' if c['low'] > 0 else 'NOT SHOWN'
    out['december']['singles'] = {k: 'CONFIRMED' if out['december'][k]['change']['high975'] < 0 else 'CONTRADICTED' if out['december'][k]['change']['low975'] > 0
                                  else 'NOT SHOWN' for k in ('no drift skip', 'no fill')}
    out['december']['tiers'] = {t: {'picks': len(g), 'lost': 100 * float(g.lost.mean()), 'predicted_lost': 100 * float(1 - g.c_nl.mean())}
                                for t, g in picks['rules | old rules'].groupby('tier')}
    out['december']['by_move'] = by_move(frames['no drift skip'][0])
    out['december']['lucky'] = {k: lucky_level(get(f'rules | {k}'), all_new, seasons) for k in ('old rules', 'new rules')}
    out['december']['lucky']['change'] = change(get('rules | new rules'), get('rules | old rules'), all_new, 'trebles_lost', 'trebles')

    write_json(OUT / 'results.json', out)
    kept = ['today', *compare, *[f'own | {l}' for l in new], *[f'rules | {k}' for k in RULES]]
    columns = ['arm', 'week', 'day', 'league', 'home_team', 'away_team', 'side', 'line', 'price', 'rank', 'tier', 'in_value', 'c_nl', 'lost', 'ret']
    write_gz(OUT / 'picks.csv.gz', pd.concat([picks[k].assign(arm=k)[columns] for k in kept], ignore_index=True), '%.5f')
    write_gz(OUT / 'days.csv.gz', pd.concat(sums.values(), ignore_index=True)[['arm', 'week', 'day', 'picks', 'lost', 'predicted', 'ret']], '%.5f')
    write_gz(OUT / 'lucky.csv.gz', lucky[['arm', 'week', 'day', *[c for c in lucky if c not in ('arm', 'week', 'day')]]], '%.5f')
    return out


def own_level(days: pd.DataFrame, weeks: pt.Weeks, seasons: int) -> dict:
    """A league's own picks: every match it could give, before the master's limit of 15."""
    d = days.assign(gap=days.lost - days.predicted)
    return {'picks': int(d.picks.sum()), 'picks_a_season': float(d.picks.sum() / seasons), 'days': int(len(d)), 'picks_per_day': float(d.picks.mean()),
            'lost': interval(*ratio(weeks, d, 'lost', 'picks')), 'predicted_lost': 100 * float(d.predicted.sum() / d.picks.sum()),
            'gap': interval(*ratio(weeks, d, 'gap', 'picks')), 'return': interval(*ratio(weeks, d, 'ret', 'picks'))}


def by_season(picks: pd.DataFrame) -> dict:
    d = pd.to_datetime(picks.day)
    season = np.where(d.dt.month >= 7, d.dt.year, d.dt.year - 1)  # 2019/20 ended in July and August 2020
    season = np.where((d >= '2020-07-01') & (d < '2020-08-10'), 2019, season)
    return {f'{s}/{(s + 1) % 100:02d}': {'picks': len(g), 'gap': 100 * float((g.lost - (1 - g.c_nl)).mean())} for s, g in picks.groupby(season)}


def every_line(table: dict, league: str, weeks: pt.Weeks) -> dict:
    """Description: lost minus predicted on every line today's rules may take, nominated or not."""
    fx, o = table['fixtures'], table['offers']
    o = o.loc[fx.league.eq(league).to_numpy()[o.fi]]
    o = o.loc[pt.today_lines(o)]
    f = pd.DataFrame({'week': fx.week.to_numpy()[o.fi], 'gap': o.lost - (1 - o.c_nl), 'one': 1})
    return {'lines': len(o), 'gap': interval(*ratio(weeks, f, 'gap', 'one'))}


WEEKDAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')


def weekday_table(days: pd.DataFrame) -> dict:
    d = days.assign(weekday=pd.to_datetime(days.day).dt.dayofweek)
    return {WEEKDAYS[k]: {'days': len(g), 'nine': int((g.picks >= 9).sum()), 'picks_per_day': float(g.picks.mean())} for k, g in d.groupby('weekday')}


def weekdays(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    gained = pd.Series(sorted(nine_days(a) - nine_days(b)), dtype=str)
    return pd.to_datetime(gained).dt.day_name().value_counts().to_dict()


def by_source(picks: pd.DataFrame, weeks: pt.Weeks) -> dict:
    out = {}
    for name, g in (('new leagues', picks.loc[picks.league.isin(NEW)]), ("today's leagues", picks.loc[~picks.league.isin(NEW)])):
        d = day_sums(g, name).assign(gap=lambda t: t.lost - t.predicted)
        out[name] = {'picks': len(g), 'lost': interval(*ratio(weeks, d, 'lost', 'picks')), 'predicted_lost': 100 * float(1 - g.c_nl.mean()),
                     'return': interval(*ratio(weeks, d, 'ret', 'picks'))}
    return out


def by_move(rows: pd.DataFrame) -> dict:
    """Nominated offers by how far the price had moved since the earlier quote: lost and predicted lost per 100."""
    out = {}
    for name, lo, hi in (('2+ against', -99, -2), ('0.5 to 2 against', -2, -.5), ('less than 0.5 either way', -.5, .5), ('0.5+ towards', .5, 99)):
        g = rows.loc[(rows.move > lo) & (rows.move <= hi)]
        out[name] = {'offers': len(g), 'lost': 100 * float(g.lost.mean()), 'predicted_lost': 100 * float(1 - g.c_nl.mean())}
    return out


def lucky_level(d: pd.DataFrame, weeks: pt.Weeks, seasons: float) -> dict:
    total = d.sum(numeric_only=True)
    return {'days': int(len(d)), 'trebles_a_season': float(total.trebles / seasons), 'three_trebles_a_season': float((d.trebles >= 3 - 1e-9).sum() / seasons),
            'trebles_lost': interval(*ratio(weeks, d, 'trebles_lost', 'trebles')), 'trebles_predicted': 100 * float(total.trebles_predicted / total.trebles),
            'trebles_return': interval(*ratio(weeks, d, 'trebles_ret', 'trebles')), 'picks_lost': interval(*ratio(weeks, d, 'picks_lost', 'picks')),
            'picks_predicted': 100 * float(total.picks_predicted / total.picks)}


def premise(today: pd.DataFrame) -> dict:
    """The 61% figure, as the audit made it and on complete seasons."""
    f = pd.read_csv(REPO / 'evaluation' / 'pipeline_tightening' / 'picks_together.csv.gz')
    f = f.loc[f.chain.eq('both')]
    under = lambda n: {'days': int(len(n)), 'under_nine': 100 * float((n < 9).mean())}
    size = today.set_index('day').picks
    return {'audit, August 2022 to 15 January 2026': under(f.groupby('day').size()),
            'audit, only from 3 March 2023': under(f.loc[f.day >= ALL_TODAY_FROM].groupby('day').size()),
            'audit, before 3 March 2023': under(f.loc[f.day < ALL_TODAY_FROM].groupby('day').size()),
            'complete seasons, August 2022 to June 2025': under(size)}


# ---------------------------------------------------------------------------
# Headline figures again, from the saved files only
# ---------------------------------------------------------------------------

def _again(a, b, top, bottom, seed=7) -> tuple:
    parts = [f.groupby('week')[[top, bottom]].sum() for f in (a, b) if f is not None]
    names = sorted(set().union(*(p.index for p in parts)))
    x = [p.reindex(names, fill_value=0.).to_numpy() for p in parts]
    draws = np.random.default_rng(seed).integers(0, len(names), (4000, len(names)))
    point = [100 * v[:, 0].sum() / v[:, 1].sum() for v in x]
    again = [100 * v[draws, 0].sum(1) / v[draws, 1].sum(1) for v in x]
    return (point[0], again[0]) if b is None else (point[0] - point[1], again[0] - again[1])


def check() -> list:
    r = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    days, lucky, picks = (pd.read_csv(OUT / f'{n}.csv.gz') for n in ('days', 'lucky', 'picks'))
    get, luck, rows = lambda k: days.loc[days.arm.eq(k)], lambda k: lucky.loc[lucky.arm.eq(k)], []

    def one(name, saved, a, b=None, top='lost', bottom='picks'):
        point, s = _again(a, b, top, bottom)
        low, high = np.quantile(s, [.025, .975])
        width = max(saved['high'] - saved['low'], .05)
        ok = abs(point - saved['value']) < .01 and abs(low - saved['low']) < width / 6 and abs(high - saved['high']) < width / 6
        rows.append((name, [saved['value'], saved['low'], saved['high']], [point, low, high], bool(ok)))

    def equal(name, saved, found):
        rows.append((name, [saved], [found], bool(abs(saved - found) < .01)))

    for arm in picks.arm.unique():  # the day file against the pick file
        p, d = picks.loc[picks.arm.eq(arm)], get(arm)
        equal(f'{arm}: picks', int(d.picks.sum()), len(p))
        equal(f'{arm}: lost picks', int(d.lost.sum()), int((p.ret < -1e-4).sum()))
        equal(f'{arm}: one pick per match', len(p), len(p.drop_duplicates(['day', 'league', 'home_team', 'away_team'])))
    fixed = set(get('today').day)
    for l, row in r['leagues'].items():
        d = get(f'own | {l}')
        one(f'{l}: lost minus predicted', row['own']['gap'], d.assign(gap=d.lost - d.predicted), top='gap')
        one(f'{l}: return', row['own']['return'], d, top='ret')
        one(f'{l}: master, change', row['alone']['change'], get(f'today + {l}'), get('today'))
        equal(f'{l}: more days with nine', row['alone']['more_nine_days'], ((get(f'today + {l}').picks >= 9).sum() - (get('today').picks >= 9).sum()) / 3)
    for k, m in r['masters'].items():
        if k == 'weekdays_today':
            continue
        one(f'master {k}: lost', m['lost'], get(k))
        equal(f'master {k}: share of days with nine', m['share_nine'], 100 * get(k).loc[lambda d: d.day.isin(fixed) & (d.picks >= 9)].shape[0] / len(fixed))
        one(f'lucky {k}: trebles lost', r['lucky'][k]['trebles_lost'], luck(k), top='trebles_lost', bottom='trebles')
        if k != 'today':
            one(f'master {k}: change', m['change'], get(k), get('today'))
            one(f'lucky {k}: change', r['lucky'][k]['change'], luck(k), luck('today'), 'trebles_lost', 'trebles')
    for k in ('new rules', 'no drift skip', 'no fill'):
        one(f'December, {k}: change', r['december'][k]['change'], get(f'rules | {k}'), get('rules | old rules'))
    return rows


# ---------------------------------------------------------------------------
# What going live would need: price snapshots and names (kickoff times of 2024/25, no result read)
# ---------------------------------------------------------------------------

def live_needs() -> dict:
    """Hourly price snapshots a week each league would add (line_history.day_windows), clubs to name, matches a week."""
    from zoneinfo import ZoneInfo
    import line_history
    uk, config = ZoneInfo('Europe/London'), json.loads((REPO / 'line_history_config.json').read_text(encoding='utf-8'))
    read = lambda path: pd.read_csv(path, encoding='latin-1', usecols=lambda c: c.strip('\ufeffï»¿') in ('Date', 'Time', 'HomeTeam'))

    def kickoffs(f: pd.DataFrame, **how) -> list:
        when = pd.to_datetime(f.Date.astype(str) + ' ' + f.Time.astype(str), **how)
        return [t.to_pydatetime().replace(tzinfo=uk) for t in when]

    today = [k for d in TODAY.values() for k in kickoffs(read(REPO / '.football_cache' / f'2425_{d}.csv'), dayfirst=True)]
    cup = json.loads((REPO / '.football_cache' / 'fdorg_history_UCL_2024.json').read_text(encoding='utf-8'))['matches']
    today += [pd.Timestamp(m['utcDate']).to_pydatetime() for m in cup]
    f = pd.read_csv(OUT / 'matches.csv.gz', dtype={'Season': str}, low_memory=False)
    last = f.loc[f.Season.eq('2425')]
    times = {l: kickoffs(last.loc[last.league.eq(l)]) for l in NEW}
    slots = lambda k: {s for w in line_history.day_windows(k, config) for s in w['slots']}
    base = slots(today)
    weeks = 44  # August to early June

    def added(k: list) -> dict:
        more = slots(today + k)
        days = pd.Series([s.date() for s in more - base], dtype=object).value_counts()
        return {'more_snapshots_a_season': len(more) - len(base), 'more_snapshots_a_week': (len(more) - len(base)) / weeks,
                'most_on_one_day': int(days.max()) if len(days) else 0}

    out = {l: {**added(times[l]), 'clubs_2024_25': int(last.loc[last.league.eq(l), 'HomeTeam'].nunique()),
               'clubs_six_seasons': int(f.loc[f.league.eq(l), 'HomeTeam'].nunique()), 'matches_a_week': len(times[l]) / weeks} for l in NEW}
    out['all nine'] = added([k for v in times.values() for k in v])
    results = json.loads((OUT / 'results.json').read_text(encoding='utf-8')) if (OUT / 'results.json').exists() else {}
    if results.get('chosen'):
        out['chosen'] = added([k for l in results['chosen'] for k in times[l]])
    out['today'] = {'snapshots_a_season': len(base)}
    write_json(OUT / 'live_needs.json', out)
    return out


# ---------------------------------------------------------------------------
# Description only, added after the results were seen: the same lists at the margins Pinnacle quotes now (board.json)
# ---------------------------------------------------------------------------

LIVE_MAIN = 2.50  # today's leagues' live main-line margin (master_ratio_ladder_backtest.LIVE_MARGINS)


def at_margin(prices: dict, percent: float) -> dict:
    """The same main handicap line, its two prices scaled to a margin of `percent`."""
    line, home, away, *rest = prices['ah']
    scale = (1 / home + 1 / away) / (1 + percent / 100)
    return {**prices, 'ah': (line, home * scale, away * scale, *rest)}


def live_margins(cache: Path, workers: int) -> dict:
    board = json.loads((OUT / 'board.json').read_text(encoding='utf-8'))['leagues']
    results = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    data, chosen = pickle.load(open(cache, 'rb')), results['chosen']
    frame = pd.read_csv(OUT / 'matches.csv.gz', dtype={'Season': str}, low_memory=False).assign(early=False)
    fits = fit_all(frame, workers)
    parts = []
    for l in NEW:
        at = [i for i in frame.index[frame.league.eq(l)] if 'prices' in fits[i]]
        now = board[l]['main_margin']
        fixtures = fixture_table(frame.loc[at])
        parts.append((fixtures, market_offers(fixtures, [{**fits[i], 'prices': at_margin(fits[i]['prices'], now)} for i in at], now - LIVE_MAIN)))
    both = listed(joined([(data['today']['fixtures'], data['today']['offers']), *parts]))
    fx, offers = both['fixtures'], both['offers']
    rows, saved = nominations(offers, TODAYS_RULES), cache.with_name('live_margins.pkl')
    pickle.dump({'now': (rows, fx)}, open(saved, 'wb'), protocol=5)
    unlimited, together = {**TODAYS_RULES, 'target': NO_LIMIT}, [*TODAY, *chosen]
    jobs = [('today', 'now', list(TODAY), START, TODAYS_RULES), ('today + chosen', 'now', together, START, TODAYS_RULES)]
    jobs += [(l, 'now', [l], pd.Timestamp('2019-07-01'), unlimited) for l in NEW]
    picks = arms(saved, jobs, workers)
    sums, span = {k: day_sums(v, k) for k, v in picks.items()}, pt.Weeks(fx.loc[fx.date >= START, 'week'])
    a, b, fixed = sums['today + chosen'], sums['today'], set(picks['today'].day)
    if int(b.picks.sum()) != results['masters']['today']['picks'] or int(b.lost.sum()) != int(round(results['masters']['today']['lost']['value'] * b.picks.sum() / 100)):
        raise ValueError("today's master differs from results.json")
    late = (fx.date >= START).to_numpy()
    lucky = lucky_days([(k, rows.loc[(late & fx.league.isin(use).to_numpy())[rows.fi]], fx, picks[k], offers, 'lucky-picks-v13')
                        for k, use in (('today', list(TODAY)), ('today + chosen', together))], workers)
    get = lambda k: lucky.loc[lucky.arm.eq(k)]
    out = {'what': 'Description only, added after the results were seen: the new leagues at the margins in board.json. Decides nothing.',
           'leagues': {l: {'main_margin': board[l]['main_margin'], **own_level(sums[l], pt.Weeks(fx.loc[fx.league.eq(l), 'week']), len(SEASONS))} for l in NEW},
           'master': {'today': level(b, span, 3, fixed), 'today + chosen': level(a, span, 3, fixed), 'change': change(a, b, span),
                      'return_change': change(a, b, span, 'ret'), 'by_source': by_source(picks['today + chosen'], span)},
           'lucky': {**{k: lucky_level(get(k), span, 3) for k in ('today', 'today + chosen')},
                     'change': change(get('today + chosen'), get('today'), span, 'trebles_lost', 'trebles'),
                     'return_change': change(get('today + chosen'), get('today'), span, 'trebles_ret', 'trebles')}}
    write_json(OUT / 'live_margins.json', out)
    return out


def one_by_one(cache: Path, workers: int) -> dict:
    """Description only, added after the results were seen: the chosen leagues added one at a time, in the order of the
    nine-pick days each brings as the last one added. Neither losses nor return set the order."""
    results = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
    order = sorted(results['chosen'], key=lambda l: -results['leagues'][l]['last_added'])
    saved = cache.with_name('nominations.pkl')  # written by `run`
    fx = pickle.load(open(saved, 'rb'))['main'][1]
    sets = {f'{n}': order[:n] for n in range(len(order) + 1)}
    picks = arms(saved, [(k, 'main', [*TODAY, *v], START, TODAYS_RULES) for k, v in sets.items()], workers)
    sums, span, fixed = {k: day_sums(v, k) for k, v in picks.items()}, pt.Weeks(fx.loc[fx.date >= START, 'week']), set(picks['0'].day)
    out = {'what': one_by_one.__doc__.split(':')[0], 'steps': [
        {'leagues': n, 'added': sets[f'{n}'][-1] if n else None, **{k: v for k, v in level(sums[f'{n}'], span, 3, fixed).items() if k in ('picks', 'lost', 'return', 'share_nine', 'nine_a_season')},
         'change': change(sums[f'{n}'], sums['0'], span), 'return_change': change(sums[f'{n}'], sums['0'], span, 'ret')} for n in range(len(order) + 1)]}
    for n, name in ((0, 'today'), (len(order), 'today + chosen')):
        if out['steps'][n]['picks'] != results['masters'][name]['picks']:
            raise ValueError(f'{name} differs from results.json')
    pair, out['two_leagues'] = ['Segunda', 'Serie B'], {'leagues': ['Segunda', 'Serie B']}  # picked after the results, for the report
    for name, file, frame in (('closing margins', saved, 'main'), ('margins now', cache.with_name('live_margins.pkl'), 'now')):
        got = {k: day_sums(v, k) for k, v in arms(file, [('today', frame, list(TODAY), START, TODAYS_RULES), ('with', frame, [*TODAY, *pair], START, TODAYS_RULES)], 2).items()}
        out['two_leagues'][name] = {**level(got['with'], span, 3, fixed), 'change': change(got['with'], got['today'], span),
                                    'return_change': change(got['with'], got['today'], span, 'ret')}
    write_json(OUT / 'one_by_one.json', out)
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('stage', choices=('pack', 'build', 'run', 'margins', 'one-by-one', 'needs', 'check'))
    parser.add_argument('--files', type=Path)
    parser.add_argument('--tables', type=Path)
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--workers', type=int, default=WORKERS)
    args = parser.parse_args(argv)
    if args.stage == 'pack':
        print(json.dumps(pack(args.files), indent=1, default=pt._plain))
    if args.stage == 'build':
        data = build(args.tables, args.workers)
        pickle.dump(data, open(args.cache, 'wb'), protocol=5)
        print(json.dumps({'coverage': data['coverage'], 'today': data['today_coverage']}, default=pt._plain))
    if args.stage == 'run':
        got = run(args.cache, args.workers)
        print(json.dumps({'verdicts': {l: (r['verdict'], r['passes']) for l, r in got['leagues'].items()}, 'set': got.get('set_passes'),
                          'december': got['december']['verdict'], 'singles': got['december']['singles']}, indent=1, default=pt._plain))
    if args.stage == 'margins':
        live_margins(args.cache, args.workers)
    if args.stage == 'one-by-one':
        one_by_one(args.cache, args.workers)
    if args.stage == 'needs':
        print(json.dumps(live_needs(), indent=1))
    if args.stage == 'check':
        rows = check()
        for name, saved, again, ok in rows:
            if not ok:
                print('BAD', name, saved, again)
        print(f'{sum(r[3] for r in rows)} of {len(rows)} figures agree')
        return 0 if all(r[3] for r in rows) else 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
