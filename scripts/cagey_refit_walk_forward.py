"""Walk-forward refit of the cagey correction (docs/plan.md, Phase 3d): offline evaluation only.

Question: would a cagey correction that keeps learning from newer matches price the cagey tier better than today's,
which was fitted on matches to 30 Jun 2025? Nothing live changes: the cagey tier, its correction switch, the master
and every shortlist read nothing from here. No sharpening or other change is combined with the refit.

Views, every one on the period bookmaker's pre-match prices (Pinnacle to 15 Jan 2026, Bet365 with the margin removed
after: the harness convention, evaluation_harness.book_prices / period_book):
  P    Pinnacle alone: the power-method market grid (fit B on power-de-vigged 1X2, O/U 2.5 and the main AH line),
       uncorrected. It is the grid the live domestic cagey tier corrects, so P versus CUR is the correction itself.
  CUR  the current cagey tier for domestic leagues, D_pow2: P corrected by cagey-correction-through-2425-power-1x2-v1
       (fitted on matches to 30 Jun 2025), then its 1X2 set from the power quote (rule power-quote-draw-uplift-v1).
  R1   expanding window: the same functional form (both margin-tail logistic regressions and the 1X2 rule's a and b)
       refitted on every admissible match before the first day of the test month.
  R2   rolling window: the same, fitted only on matches in the two years before the first day of the test month
       (two seasons: for July 2025 exactly 2023/24 and 2024/25).

Refits: at most one per calendar month of test data, on matches dated strictly before the month's first day, so a
test month never uses a correction fitted on itself or anything later. Training rows are the production correction's
own (narrow_margin.match_record: Pinnacle closing 1X2, O/U 2.5 and main AH, the last pre-kickoff prices) on the power
grid; from 16 Jan 2026, where the files hold no Pinnacle prices, Bet365's closing prices with the margin removed
take their place. R1's July 2025 model is checked to reproduce the live model exactly (same rows, same coefficients).

Excluded from every fit and from this report (rows dropped before any price or result is used):
  * the locked release holdout: Eredivisie, Primeira Liga and Super Lig, 16 Jan - 10 Oct 2026;
  * the forward holdout: every match of the eight leagues from 11 Oct 2026 (cfg['forward_holdout']).
Test period: 1 Jul 2025 - 10 Oct 2026, where the current correction is out of sample: validation (Pinnacle, eight
leagues, to 15 Jan 2026) and retrospective (Bet365, the five big leagues, already scored elsewhere; diagnostics).

Verdict rule (fixed before any figure was computed): a refit is CLEARLY BETTER when its log loss on AH settlement
across all lines (the release gate's primary metric) beats CUR on the pooled test period with the whole-week
resampled 95% interval entirely above zero AND it passes calibration (no-loss and profit events, below); WORSE when
that interval is entirely below zero; otherwise ABOUT THE SAME. Per-period, league and line-size splits are context.

Calibration events (rule cagey-events-v1's construction, odds window updated to the live 1.20-2.00): every AH line
-3 to +3 in quarters, both sides, priced at Pinnacle: the main line at Pinnacle's quote (in the Bet365 period a
Pinnacle-like price: Bet365 margin-free plus Pinnacle's average main-line AH margin), every other line at the
proportional market grid M's fair odds divided by 1 + that margin. Bettable: price in (1.20, 2.00]. One side per
fixture, the one whose best bettable line has the higher expected return under CUR. Its lines give one no-loss event
per family ('side margin >= -k') and one profit event per threshold ('side margin >= t'), plus the narrow event
P(|margin| <= 1). Every view is scored on the same events. A slope passes inside 0.90-1.10 or when closer to 1 than
CUR's on the same events (the relative rule); a band (tenths, 30+ events) fails when more than 5 points off and
Bonferroni-clear.

Master picks: per fixture, the bettable line (either side) with the highest cagey no-loss probability under CUR
(ties: higher price, then higher expected return), as the master's cagey ordering does; every view is scored on
those same bets. Each view's own pick (the same rule under that view) is reported beside them with its hit rates.

    python scripts/cagey_refit_walk_forward.py --output evaluation/cagey_refit
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ah_blend as ab  # noqa: E402
import evaluation_harness as eh  # noqa: E402
import historical_benchmark as hb  # noqa: E402
import market_implied as mi  # noqa: E402
import narrow_margin as nm  # noqa: E402
from ah_close_backtest import load_division  # noqa: E402
from market_implied_calibration import drop_reason  # noqa: E402
from price_edge_backtest import available_seasons  # noqa: E402
from scripts import ah_blend_report as abr  # noqa: E402

VERSION = 'cagey-refit-walk-forward-v1'
TEST_START = pd.Timestamp('2025-07-01')  # the current correction's training ends the day before
WINDOW_YEARS = 2  # R2: the two seasons before each test month
VIEWS = ('P', 'CUR', 'R1', 'R2')
LABELS = {'P': 'Pinnacle alone (power grid, margin removed)', 'CUR': 'Current cagey tier (D_pow2)',
          'R1': 'R1 expanding refit', 'R2': 'R2 rolling 2-season refit'}
SCHEMES = ('R1', 'R2')
ODDS_WINDOW = {'min_exclusive': 1.20, 'max_inclusive': 2.00}  # live since 24 Nov 2026 (plan Phase 4d)
EVENT_LINES = tuple(i / 4 for i in range(-12, 13))  # asian_handicap.LINES, as rule cagey-events-v1
DRAW_LINES = (-.5, 0., .5)
FAMILIES = ('narrow', 'no_loss', 'profit')
PICK_FAMILIES = ('pick_no_loss', 'pick_profit')
# Pinnacle's closing prices are the production training rows; the Bet365 closing columns stand in from 16 Jan 2026.
BET365_CLOSE = {'PSCH': 'B365CH', 'PSCD': 'B365CD', 'PSCA': 'B365CA', 'PC>2.5': 'B365C>2.5', 'PC<2.5': 'B365C<2.5',
                'PCAHH': 'B365CAHH', 'PCAHA': 'B365CAHA'}
METRICS = ('margin_log_loss', 'margin_brier', 'main_ah_log_loss', 'main_ah_brier', 'ah_all_log_loss',
           'ah_all_brier', 'ah_draw_log_loss', '1x2_log_loss', '1x2_brier', 'dc_log_loss', 'dc_brier')
METRIC_LABELS = {'margin_log_loss': 'Goal margin, log loss', 'margin_brier': 'Goal margin, Brier',
                 'main_ah_log_loss': 'AH main line, log loss', 'main_ah_brier': 'AH main line, Brier',
                 'ah_all_log_loss': 'AH all lines, log loss', 'ah_all_brier': 'AH all lines, Brier',
                 'ah_draw_log_loss': 'AH draw-sensitive (0, +/-0.5), log loss',
                 '1x2_log_loss': '1X2, log loss', '1x2_brier': '1X2, Brier',
                 'dc_log_loss': 'Double chance, log loss', 'dc_brier': 'Double chance, Brier'}
PRIMARY = 'ah_all_log_loss'


# ---------------------------------------------------------------------------
# Which matches may be used
# ---------------------------------------------------------------------------

def forward_start(cfg) -> pd.Timestamp:
    return pd.Timestamp(cfg['forward_holdout']['start'])


def admissible(date, league, cfg) -> bool:
    """False for the locked holdout and the forward holdout: such a row is never fitted on or scored here."""
    date = pd.Timestamp(date)
    return date < forward_start(cfg) and eh.phase(date, league, cfg) != 'holdout'


def month_start(date) -> pd.Timestamp:
    date = pd.Timestamp(date)
    return pd.Timestamp(date.year, date.month, 1)


def window_rows(frame: pd.DataFrame, cutoff, scheme: str) -> pd.DataFrame:
    """The training rows of one refit: strictly before `cutoff`; R2 also on or after cutoff minus two years."""
    cutoff = pd.Timestamp(cutoff)
    mask = frame.date < cutoff
    if scheme == 'R2':
        mask &= frame.date >= cutoff - pd.DateOffset(years=WINDOW_YEARS)
    elif scheme != 'R1':
        raise ValueError(f'Unknown refit scheme {scheme!r}')
    rows = frame.loc[mask]
    if len(rows) and rows.date.max() >= cutoff:
        raise AssertionError('Training rows cross the refit cutoff')
    return rows


# ---------------------------------------------------------------------------
# Rows
# ---------------------------------------------------------------------------

def training_record(row):
    """One correction training row on the power grid: Pinnacle close (production), else from 16 Jan 2026 Bet365
    close (Pinnacle's prices stop on 15 Jan 2026). None when neither is usable."""
    if drop_reason(row) is None:
        record = nm.match_record(row, mi.DEVIG_POWER)
        return None if record is None else {**record, 'book': 'pinnacle'}
    if row['Date'] < pd.Timestamp('2026-01-16') or any(c not in row.index for c in BET365_CLOSE.values()):
        return None
    mapped = row.copy()
    for target, source in BET365_CLOSE.items():
        mapped[target] = row[source]
    if drop_reason(mapped) is not None:
        return None
    record = nm.match_record(mapped, mi.DEVIG_POWER)
    return None if record is None else {**record, 'book': 'bet365'}


def test_record(row, league, cfg):
    """One test fixture: the period bookmaker's pre-match prices, the power grid P, the proportional grid M (the
    price basis for lines without a quote), the result. None when the prices or a fit are unusable."""
    book = eh.period_book(row['Date'], cfg)
    prices = eh.book_prices(row, book)
    if prices is None:
        return None, 'no_prices'
    try:
        power = eh.market_matrix(prices, mi.DEVIG_POWER)
        proportional = eh.market_matrix(prices)
    except (ValueError, TypeError, KeyError):
        return None, 'fit_failed'
    date = row['Date']
    iso = date.isocalendar()
    return {'fixture_key': '|'.join((league, date.date().isoformat(), row['HomeTeam'], row['AwayTeam'])),
            'league': league, 'date': date, 'week': f'{iso.year}-W{iso.week:02d}', 'month': month_start(date),
            'phase': eh.phase(date, league, cfg), 'book': book, 'prices': prices, 'P_matrix': power,
            'M': ab.align(*mi.margin_distribution(proportional)),
            'margin': int(row['FTHG']) - int(row['FTAG'])}, 'scored'


def division_rows(division, league, cache_dir, cfg):
    warnings.filterwarnings('ignore')
    history = load_division(Path(cache_dir), division, available_seasons(Path(cache_dir), division))
    keep = [admissible(d, league, cfg) for d in history.Date]
    coverage = Counter({'excluded_holdout_or_forward': int(len(keep) - sum(keep))})
    history = history.loc[keep]
    train, test = [], []
    for _, row in history.iterrows():
        record = training_record(row)
        if record is not None:
            train.append(record)
        if row['Date'] >= TEST_START:
            record, status = test_record(row, league, cfg)
            coverage[f'test_{status}'] += 1
            if record is not None:
                test.append(record)
    return train, test, coverage


def build_rows(cache_dir, cfg, workers):
    leagues = {code: league for league, code in hb.CODES.items() if league in cfg['leagues']}
    args = [(code, leagues[code], str(cache_dir), cfg) for code in sorted(leagues)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(division_rows, *zip(*args)))
    frame = pd.DataFrame([r for p in parts for r in p[0]])
    frame['Date'] = frame['date']
    frame['devig_method'] = mi.DEVIG_POWER
    frame = frame.sort_values(['date', 'league', 'home_team'], kind='stable').reset_index(drop=True)
    test = sorted((r for p in parts for r in p[1]), key=lambda r: (r['date'], r['fixture_key']))
    coverage = sum((p[2] for p in parts), Counter())
    return frame, test, coverage


# ---------------------------------------------------------------------------
# Refits
# ---------------------------------------------------------------------------

def fit_model(rows: pd.DataFrame, cutoff, version: str) -> dict:
    """The live functional form on `rows`: both margin-tail regressions (narrow_margin.train on the power grid)
    and the 1X2 rule's a and b (narrow_margin.fit_one_x_two) on exactly the same rows."""
    cutoff = pd.Timestamp(cutoff)
    if rows.empty or rows.date.max() >= cutoff:
        raise AssertionError('A refit may only use matches before its cutoff')
    model = nm.train(rows, version=version, until=cutoff, method=mi.DEVIG_POWER)
    spec = nm.fit_one_x_two(rows.p_home.to_numpy(), rows.p_draw.to_numpy(), rows.p_away.to_numpy(),
                            (rows.margin == 0).to_numpy())
    spec.update(training_matches=int(len(rows)), training_fingerprint=model['training_fingerprint'])
    books = rows['book'].value_counts() if 'book' in rows else pd.Series(dtype=int)
    return {**model, 'one_x_two': spec, 'training_books': {k: int(v) for k, v in books.items()}}


def walk_forward(frame: pd.DataFrame, months) -> dict:
    """(scheme, month) -> the model fitted on the scheme's rows before the month's first day."""
    out = {}
    for month in sorted({month_start(m) for m in months}):
        for scheme in SCHEMES:
            out[(scheme, month)] = fit_model(window_rows(frame, month, scheme), month,
                                             f'{VERSION}-{scheme}-{month.date().isoformat()}')
    return out


def model_gap(a: dict, b: dict) -> float:
    """Largest absolute difference between two models' coefficients and 1X2 parameters."""
    gaps = []
    for goals in ('2', '3'):
        for key in ('intercept', 'coefficients', 'feature_mean', 'feature_std'):
            gaps.append(np.max(np.abs(np.subtract(a['targets'][goals][key], b['targets'][goals][key]))))
    gaps += [abs(a['one_x_two'][k] - b['one_x_two'][k]) for k in ('a', 'b')]
    return float(max(gaps))


def current_model() -> dict:
    live = nm.load(nm.ONE_X_TWO_VERSION)
    if live != nm.load(nm.ONE_X_TWO_VERSION, nm.CANDIDATE_DIR):
        raise ValueError('The live D_pow2 model differs from the harness candidate copy')
    return live


def view_distributions(test, models, current) -> dict:
    """view -> (n, SUPPORT) margin distributions."""
    out = {v: [] for v in VIEWS}
    for r in test:
        out['P'].append(ab.align(*mi.margin_distribution(r['P_matrix'])))
        for view, model in (('CUR', current), ('R1', models[('R1', r['month'])]), ('R2', models[('R2', r['month'])])):
            grid = eh.cagey_matrix(r['P_matrix'], r['prices'], model, mi.DEVIG_POWER)
            out[view].append(ab.align(*mi.margin_distribution(grid)))
    return {v: np.array(p) for v, p in out.items()}


# ---------------------------------------------------------------------------
# Scores
# ---------------------------------------------------------------------------

def arrays(test) -> dict:
    margin = np.array([r['margin'] for r in test])
    return {'margin': margin, 'y': np.array([ab.margin_index(m) for m in margin]),
            'line': np.array([r['prices']['ah'][0] for r in test], dtype=float),
            'week': np.array([r['week'] for r in test]), 'league': np.array([r['league'] for r in test]),
            'phase': np.array([r['phase'] for r in test]), 'fixture_key': np.array([r['fixture_key'] for r in test])}


def scores(p, data) -> dict:
    """Per-fixture scores (the AH blend study's, abr.scores) plus Brier over all AH lines and the draw-sensitive
    lines' log loss."""
    out = {k: v for k, v in abr.scores(p, data).items() if k in METRICS}
    briers, draws = [], []
    for line in abr.AH_LINES:
        k = abr.kind_map(line)
        index = k[data['y']].argmax(axis=1)
        briers.append(abr.brier_rows(p @ k, index))
        if line in DRAW_LINES:
            draws.append(abr.log_loss_rows(p @ k, index))
    out['ah_all_brier'] = np.mean(briers, axis=0)
    out['ah_draw_log_loss'] = np.mean(draws, axis=0)
    return out


def score_block(view_scores, data, mask) -> dict:
    """Mean of every metric per view, and each view minus CUR (positive gain: the view is better)."""
    weeks = data['week'][mask]
    out = {'fixtures': int(mask.sum()), 'weeks': int(len(np.unique(weeks))), 'means': {}, 'vs_current': {}}
    for view in VIEWS:
        out['means'][view] = {m: float(view_scores[view][m][mask].mean()) for m in METRICS}
    for view in VIEWS:
        if view != 'CUR':
            out['vs_current'][view] = {m: abr.paired(view_scores['CUR'][m][mask], view_scores[view][m][mask], weeks)
                                       for m in METRICS}
    return out


def line_bucket(line) -> str:
    size = abs(float(line))
    for name, low, high in abr.LINE_BUCKETS:
        if low <= size <= high:
            return name
    raise ValueError(f'No bucket for line {line}')


def one_x_two_slopes(p, margin) -> dict:
    hda = ab.one_x_two(p)
    return {'home': eh.calibration_slope(hda[:, 0], (margin > 0).astype(float)),
            'away': eh.calibration_slope(hda[:, 2], (margin < 0).astype(float))}


# ---------------------------------------------------------------------------
# Bettable lines, events and picks
# ---------------------------------------------------------------------------

def pinnacle_margin(cfg) -> float:
    return eh.calibration_rules(cfg)['cagey-events-v1']['synthetic_ah_margin']['pinnacle']['margin']


def offer_rule(cfg) -> dict:
    """Rule cagey-events-v1's pricing with the live odds window, every line priced as at Pinnacle."""
    margin = pinnacle_margin(cfg)
    return {'lines': list(EVENT_LINES), 'odds_window': ODDS_WINDOW,
            'synthetic_ah_margin': {'pinnacle': {'margin': margin}}}


def main_quote(record, margin) -> list:
    """(home line, home price, away price) at Pinnacle; in the Bet365 period Pinnacle-like (margin-free plus
    Pinnacle's average main-line AH margin), as the master backtest and the AH blend study price it."""
    line, home, away = record['prices']['ah']
    if record['book'] == 'pinnacle':
        return [float(line), float(home), float(away)]
    q = (1 / home) / (1 / home + 1 / away)
    return [float(line), 1 / (q * (1 + margin)), 1 / ((1 - q) * (1 + margin))]


def threshold(line: float, kind: str) -> int:
    """The smallest side margin m at which the bet does not lose (kind 'no_loss') or makes a profit ('profit')
    at `line`: the event is 'side margin >= m'."""
    for m in range(-15, 16):
        index = ab.realised_settlement(m, 'home', line)
        if (index <= 2 if kind == 'no_loss' else index <= 1):
            return m
    raise ValueError(f'No threshold for line {line}')


def side_mass(p, side, m) -> np.ndarray:
    margins = ab.SUPPORT if side == 'home' else -ab.SUPPORT
    return p[..., margins >= m].sum(axis=-1)


def fixture_offers(record, dists, i, rule, margin) -> list:
    """Every bettable (side, line, price) of fixture i: priced from M and the main quote; the same for every view."""
    selector = {'margins': ab.SUPPORT.tolist(), 'margin_probs': dists['CUR'][i].tolist(),
                'main_ah': main_quote(record, margin), 'book': 'pinnacle'}
    basis = {'margins': ab.SUPPORT.tolist(), 'margin_probs': record['M'].tolist()}
    best = eh.cagey_bettable(selector, basis, rule)
    return [(side, line, price) for side, rows in best.items() for line, price, _ in rows]


def outcomes(p, side, line, price) -> dict:
    out = ab.ah_outcomes(p, side, line)
    return {'no_loss': out['p_win'] + out['p_half_win'] + out['p_push'], 'profit': out['p_win'] + out['p_half_win'],
            'ev': ab.edge(out, price)}


def is_main_line(bet, home_line) -> bool:
    """The bet is on the quoted main line: home at the home line, or away at minus it."""
    line = float(home_line) if bet['side'] == 'home' else -float(home_line)
    return abs(bet['line'] - line) < 1e-9


def pick(p, offers):
    """The master's cagey choice under one view: highest no-loss, then higher price, then higher expected return."""
    if not offers:
        return None
    scored = [(outcomes(p, s, l, pr), s, l, pr) for s, l, pr in offers]
    best = max(scored, key=lambda x: (round(x[0]['no_loss'], 12), x[3], x[0]['ev']))
    return {'side': best[1], 'line': best[2], 'price': best[3]}


def events_and_picks(test, dists, cfg):
    rule, margin = offer_rule(cfg), pinnacle_margin(cfg)
    events, picks = [], []
    for i, record in enumerate(test):
        base = {'fixture_key': record['fixture_key'], 'week': record['week'], 'phase': record['phase'],
                'league': record['league']}
        events.append({**base, 'family': 'narrow', 'side': None, 'k': None,
                       'y': int(abs(record['margin']) <= 1),
                       **{f'p_{v}': float(dists[v][i][np.abs(ab.SUPPORT) <= 1].sum()) for v in VIEWS}})
        offers = fixture_offers(record, dists, i, rule, margin)
        if not offers:
            continue
        cur = dists['CUR'][i]
        evs = {}
        for s, l, pr in offers:
            evs[s] = max(evs.get(s, -np.inf), outcomes(cur, s, l, pr)['ev'])
        side = max(evs, key=lambda s: (evs[s], s == 'home'))
        sign = 1 if side == 'home' else -1
        for family, kind in (('no_loss', 'no_loss'), ('profit', 'profit')):
            for m in sorted({threshold(l, kind) for s, l, _ in offers if s == side}):
                events.append({**base, 'family': family, 'side': side, 'k': m, 'y': int(sign * record['margin'] >= m),
                               **{f'p_{v}': float(side_mass(dists[v][i], side, m)) for v in VIEWS}})
        chosen = {v: pick(dists[v][i], offers) for v in VIEWS}
        for picker, bet in chosen.items():
            settled = ab.realised_settlement(record['margin'], bet['side'], bet['line'])
            row = {**base, 'picker': picker, **bet, 'same_as_current': bet == chosen['CUR'],
                   'won_no_loss': int(settled <= 2), 'won_profit': int(settled <= 1),
                   'return': ab.realised_return(record['margin'], bet['side'], bet['line'], bet['price']),
                   'main_line': is_main_line(bet, record['prices']['ah'][0])}
            for v in VIEWS:
                o = outcomes(dists[v][i], bet['side'], bet['line'], bet['price'])
                row[f'no_loss_{v}'], row[f'profit_{v}'], row[f'ev_{v}'] = o['no_loss'], o['profit'], o['ev']
            picks.append(row)
    return pd.DataFrame(events), pd.DataFrame(picks)


def calibration_rule(cfg, families) -> dict:
    base = eh.calibration_rules(cfg)['cagey-events-v1']
    return {'name': 'cagey-events-v1 construction, odds 1.20-2.00, families ' + ', '.join(families),
            'families': list(families), **{k: base[k] for k in ('slope_min', 'slope_max', 'band_width',
                                                                  'band_min_matches', 'band_max_deviation',
                                                                  'band_alpha')}}


def calibration_block(events, rule) -> dict:
    out = {}
    for view in VIEWS:
        check = eh.cagey_events_check(events, rule, view, 'CUR')
        for entry in check['families'].values():
            if 'bands' in entry:
                entry['bands_over_5_points'] = sum(abs(b['observed_minus_forecast']) > rule['band_max_deviation']
                                                   for b in entry['bands'])
        out[view] = check
    return out


def pick_events(picks) -> pd.DataFrame:
    """One no-loss and one profit event per fixture: the bet CUR picks, every view's probability for it."""
    mine = picks.loc[picks.picker == 'CUR']
    rows = []
    for family, y, prefix in (('pick_no_loss', 'won_no_loss', 'no_loss'), ('pick_profit', 'won_profit', 'profit')):
        part = mine[['fixture_key', 'week', 'phase', 'league', 'side', y]].rename(columns={y: 'y'})
        part = part.assign(family=family, k=0, **{f'p_{v}': mine[f'{prefix}_{v}'] for v in VIEWS})
        rows.append(part)
    return pd.concat(rows, ignore_index=True)


def pick_scores(picks) -> dict:
    """On the bets CUR picks: each view's no-loss and profit log loss and Brier (gain vs CUR), and the hit rates;
    then each view's own picks: hit rates, mean price and flat-stake return at the (Pinnacle-like) price."""
    mine = picks.loc[picks.picker == 'CUR'].reset_index(drop=True)
    weeks = mine.week.to_numpy()
    out = {'fixtures': int(len(mine)), 'weeks': int(mine.week.nunique()),
           'hit_rate_no_loss': float(mine.won_no_loss.mean()), 'hit_rate_profit': float(mine.won_profit.mean()),
           'mean_price': float(mine.price.mean()), 'main_line_share': float(mine.main_line.mean()),
           'return': abr.week_ratio(mine['return'].to_numpy(), np.ones(len(mine)), weeks), 'views': {}}
    for v in VIEWS:
        entry = {}
        for kind, y in (('no_loss', 'won_no_loss'), ('profit', 'won_profit')):
            ll, br = abr.binary_scores(mine[f'{kind}_{v}'].to_numpy(), mine[y].to_numpy(float))
            base_ll, base_br = abr.binary_scores(mine[f'{kind}_CUR'].to_numpy(), mine[y].to_numpy(float))
            entry[kind] = {'mean_forecast': float(mine[f'{kind}_{v}'].mean()), 'log_loss': float(ll.mean()),
                           'brier': float(br.mean()),
                           'log_loss_gain_vs_current': None if v == 'CUR' else abr.paired(base_ll, ll, weeks),
                           'brier_gain_vs_current': None if v == 'CUR' else abr.paired(base_br, br, weeks)}
        out['views'][v] = entry
    own = {}
    for v in VIEWS:
        part = picks.loc[picks.picker == v]
        own[v] = {'bets': int(len(part)), 'same_as_current': int(part.same_as_current.sum()),
                  'hit_rate_no_loss': float(part.won_no_loss.mean()), 'hit_rate_profit': float(part.won_profit.mean()),
                  'predicted_no_loss': float(part[f'no_loss_{v}'].mean()), 'mean_price': float(part.price.mean()),
                  'return': abr.week_ratio(part['return'].to_numpy(), np.ones(len(part)), part.week.to_numpy())}
    out['own_picks'] = own
    return out


# ---------------------------------------------------------------------------
# Verdict and report
# ---------------------------------------------------------------------------

def verdict(primary: dict, calibration_passes: bool) -> str:
    interval = primary.get('interval_95')
    if interval and interval[0] > 0 and calibration_passes:
        return 'clearly better'
    if interval and interval[1] < 0:
        return 'worse'
    return 'about the same'


def describe_model(model) -> dict:
    out = {'version': model['version'], 'training_first_date': model['training_first_date'],
           'training_last_date': model['training_last_date'],
           'training_until_exclusive': model['training_until_exclusive'],
           'training_matches': model['training_matches'], 'training_fingerprint': model['training_fingerprint'],
           'training_books': model.get('training_books', {'pinnacle': model['training_matches']}),
           'a': model['one_x_two']['a'], 'b': model['one_x_two']['b']}
    for goals in ('2', '3'):
        out[f'target_{goals}'] = {'intercept': model['targets'][goals]['intercept'],
                                  'coefficients': model['targets'][goals]['coefficients']}
    return out


def build_summary(test, dists, models, current, events, picks, cfg, coverage, metadata, check) -> dict:
    """`check`: R1's model at the current correction's own cutoff (1 Jul 2025), which must reproduce it."""
    data = arrays(test)
    view_scores = {v: scores(dists[v], data) for v in VIEWS}
    everything = np.ones(len(test), bool)
    blocks = {'all': score_block(view_scores, data, everything)}
    for name in ('validation', 'retrospective'):
        mask = data['phase'] == name
        if mask.any():
            blocks[name] = score_block(view_scores, data, mask)
    by_league = {lg: score_block(view_scores, data, data['league'] == lg) for lg in sorted(set(data['league']))}
    buckets = np.array([line_bucket(l) for l in data['line']])
    by_line = {name: score_block(view_scores, data, buckets == name) for name, _, _ in abr.LINE_BUCKETS
               if (buckets == name).any()}
    rule = calibration_rule(cfg, FAMILIES)
    calibration = {'all': calibration_block(events, rule)}
    for name in ('validation', 'retrospective'):
        part = events.loc[events.phase == name]
        if len(part):
            calibration[name] = calibration_block(part, rule)
    pick_rule = calibration_rule(cfg, PICK_FAMILIES)
    pe = pick_events(picks)
    picks_out = {'all': {**pick_scores(picks), 'calibration': calibration_block(pe, pick_rule)}}
    for name in ('validation', 'retrospective'):
        if (picks.phase == name).any():
            picks_out[name] = {**pick_scores(picks.loc[picks.phase == name]),
                               'calibration': calibration_block(pe.loc[pe.phase == name], pick_rule)}
    picks_by_league = {lg: pick_scores(picks.loc[picks.league == lg]) for lg in sorted(picks.league.unique())}
    slopes = {v: one_x_two_slopes(dists[v], data['margin']) for v in VIEWS}
    verdicts = {}
    for view in SCHEMES:
        cal = calibration['all'][view]['families']
        passes = all(cal[f]['passes'] for f in ('no_loss', 'profit'))
        verdicts[view] = {'primary': blocks['all']['vs_current'][view][PRIMARY], 'calibration_passes': passes,
                          'verdict': verdict(blocks['all']['vs_current'][view][PRIMARY], passes)}
    return {
        'version': VERSION, **metadata, 'coverage': dict(sorted(coverage.items())),
        'test_period': [str(min(r['date'] for r in test).date()), str(max(r['date'] for r in test).date())],
        'test_fixtures': len(test), 'test_by_phase': dict(Counter(data['phase'])),
        'test_by_book': dict(Counter(r['book'] for r in test)),
        'current_model': describe_model(current),
        'r1_july_2025_reproduces_current': {'max_abs_gap': model_gap(check, current),
                                            'training_matches': check['training_matches'],
                                            'same_training_rows': check['training_fingerprint']
                                            == current['training_fingerprint']},
        'refits': {f'{scheme} {month.date().isoformat()}': describe_model(model)
                   for (scheme, month), model in sorted(models.items(), key=lambda kv: (kv[0][1], kv[0][0]))},
        'test_fixtures_by_month': {m.date().isoformat(): int(n) for m, n in
                                   sorted(Counter(r['month'] for r in test).items())},
        'scores': blocks, 'scores_by_league': by_league, 'scores_by_main_line': by_line,
        'one_x_two_slopes': slopes, 'calibration_events': calibration, 'master_picks': picks_out,
        'master_picks_by_league': picks_by_league, 'verdicts': verdicts,
    }


def _ci(entry, scale=1000., digits=2) -> str:
    if entry is None:
        return '-'
    interval = entry.get('interval_95')
    body = f"{entry['mean'] * scale:+.{digits}f}"
    if interval:
        body += f" ({interval[0] * scale:+.{digits}f} to {interval[1] * scale:+.{digits}f})"
    if entry.get('clear_above_zero'):
        body += ' better'
    elif entry.get('clear_below_zero'):
        body += ' worse'
    return body


def _table(headers, rows) -> list:
    return ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers),
            *['| ' + ' | '.join(str(c) for c in row) + ' |' for row in rows]]


def _pct(value) -> str:
    return f'{value * 100:.1f}%'


def _ret(value) -> str:
    mean, interval = value
    return f'{mean * 100:+.1f}%' + (f' ({interval[0] * 100:+.1f}% to {interval[1] * 100:+.1f}%)' if interval else '')


def score_table(block) -> list:
    rows = []
    for m in METRICS:
        rows.append([METRIC_LABELS[m], *[f"{block['means'][v][m]:.5f}" for v in VIEWS],
                     *[_ci(block['vs_current'][v][m]) for v in ('R1', 'R2', 'P')]])
    return _table(['Metric', *VIEWS, 'R1 gain vs CUR (x1000)', 'R2 gain vs CUR (x1000)', 'P gain vs CUR (x1000)'],
                  rows)


def split_table(blocks, label) -> list:
    rows = []
    for name, block in blocks.items():
        rows.append([name, block['fixtures'], f"{block['means']['CUR'][PRIMARY]:.5f}",
                     *[_ci(block['vs_current'][v][PRIMARY]) for v in ('R1', 'R2', 'P')],
                     *[_ci(block['vs_current'][v]['margin_log_loss']) for v in ('R1', 'R2')]])
    return _table([label, 'Fixtures', 'CUR AH all', 'R1 AH all gain', 'R2 AH all gain', 'P AH all gain',
                   'R1 margin gain', 'R2 margin gain'], rows)


def calibration_table(block, families) -> list:
    rows = []
    for family in families:
        for v in VIEWS:
            f = block[v]['families'][family]
            if not f.get('events'):
                continue
            rows.append([family, v, f['events'], f"{f['mean_forecast'] * 100:.1f}%", f"{f['observed_rate'] * 100:.1f}%",
                         f"{f['slope']:.3f}", 'yes' if f['slope_passes'] else 'no',
                         f"{f['bands_checked']} / {f['bands_over_5_points']} / {len(f['failing_bands'])}",
                         'pass' if f['passes'] else 'fail'])
    return _table(['Events', 'View', 'n', 'Forecast', 'Observed', 'Slope', 'Slope passes',
                   'Bands: checked / >5 pts / failing', 'Result'], rows)


def write_report(summary, path: Path) -> None:
    cur = summary['current_model']
    gap = summary['r1_july_2025_reproduces_current']
    verdicts = summary['verdicts']
    lines = ['# Cagey correction: walk-forward refit (offline)', '',
             f"`{summary['version']}`, commit `{summary['commit']}`; plan Phase 3d. Offline evaluation only: the live "
             'cagey tier, its correction switch, the master and every shortlist are unchanged. Rebuild: '
             '`python scripts/cagey_refit_walk_forward.py --output evaluation/cagey_refit`.', '',
             '## Verdict', '']
    for view in SCHEMES:
        v = verdicts[view]
        lines.append(f"- **{LABELS[view]}: {v['verdict'].upper()}** compared with the current cagey tier. AH all lines "
                     f"log-loss gain x1000 {_ci(v['primary'])} on {v['primary']['fixtures']} fixtures "
                     f"({v['primary']['weeks']} weeks); calibration of no-loss and profit events "
                     f"{'passes' if v['calibration_passes'] else 'fails'}.")
    better = [view for view in SCHEMES if verdicts[view]['verdict'] == 'clearly better']
    lines += ['', 'Rule, fixed before any figure was computed: clearly better needs the pooled AH-all-lines gain '
              'interval entirely above zero and calibration passing; worse when the interval is entirely below zero; '
              'otherwise about the same.', '',
              ('Step 4: ' + ', '.join(better) + ' is clearly better and passes calibration, so it is proposed as a cagey '
               "candidate for Paul's decision (registering and declaring it would come first; nothing is switched on)."
               if better else
               'Step 4: neither refit is clearly better than the current cagey tier, so neither is proposed as a cagey '
               'candidate. The current correction stays as it is; nothing is switched on.'), '',
              '## Step 1: the current correction', '',
              'The live domestic cagey tier (D_pow2) starts from the margin-free Pinnacle score grid (fit B: 1X2, '
              'O/U 2.5 and the main AH line, margin removed by the power method). That grid overstates big goal '
              'margins, so the correction re-estimates two probabilities, P(|margin| >= 2) and P(|margin| >= 3), each '
              'with a logistic regression on four standardised inputs: the grid\'s own logit for that tail, P(over '
              '2.5), |P(home) - P(away)| and P(draw). The grid is rescaled by margin class (|m| <= 1, = 2, >= 3), each '
              'class keeping its shape and home/away split, so every AH line, the 1X2 and double chance are priced '
              'from one corrected grid. The 1X2 is then set separately: logit(draw) = logit(power quote draw) + a + '
              "b (f - 0.5), f the favourite's quote probability, home and away sharing the rest in the quote's ratio "
              f"(a {cur['a']:+.4f}, b {cur['b']:+.4f}). Ten fitted parameters per target (intercept and four "
              'coefficients, plus the standardisation) and two for the 1X2.', '',
              f"Fitted on {cur['training_matches']:,} matches of the eight leagues, {cur['training_first_date']} to "
              f"{cur['training_last_date']} (everything before {cur['training_until_exclusive']}), on Pinnacle's "
              'closing prices from football-data.co.uk. Model `' + cur['version'] + '`. It is therefore in sample on '
              '2021/22 to 2024/25 and out of sample from 1 Jul 2025.', '',
              '## Step 2: refits', '',
              '- R1 expanding: every admissible match before the first day of each test month. R2 rolling: only the '
              'two years before it (two seasons). Same functional form as today: both tail regressions and the 1X2 '
              'rule refitted on exactly the same rows. One refit per calendar month, before the month starts.',
              '- Training rows are the production ones (Pinnacle closing prices, the last pre-kickoff prices). From '
              "16 Jan 2026 the files hold no Pinnacle prices, so Bet365's closing prices with the margin removed "
              'stand in.',
              '- The locked holdout (Eredivisie, Primeira Liga, Super Lig, 16 Jan - 10 Oct 2026) and the forward '
              'holdout (all eight leagues from 11 Oct 2026) are dropped before any row is built: never fitted on, '
              f"never scored ({summary['coverage'].get('excluded_holdout_or_forward', 0):,} rows dropped).",
              f"- Check: R1's July 2025 refit reproduces the live model (same training rows: "
              f"{'yes' if gap['same_training_rows'] else 'NO'}; largest parameter gap {gap['max_abs_gap']:.1e}).", '']
    rows = []
    for name, m in summary['refits'].items():
        rows.append([name, f"{m['training_matches']:,}", m.get('training_books', {}).get('bet365', 0),
                     m['training_first_date'], m['training_last_date'],
                     f"{m['target_2']['coefficients'][0]:+.3f}", f"{m['target_3']['coefficients'][0]:+.3f}",
                     f"{m['a']:+.3f}", f"{m['b']:+.3f}"])
    rows.insert(0, ['current', f"{cur['training_matches']:,}", 0, cur['training_first_date'], cur['training_last_date'],
                    f"{cur['target_2']['coefficients'][0]:+.3f}", f"{cur['target_3']['coefficients'][0]:+.3f}",
                    f"{cur['a']:+.3f}", f"{cur['b']:+.3f}"])
    lines += _table(['Refit', 'Matches', 'of which Bet365', 'First', 'Last', 'P2 grid-logit coef', 'P3 grid-logit coef',
                     '1X2 a', '1X2 b'], rows)
    lines += ['', '## Step 3: evaluation', '',
              f"Test fixtures: {summary['test_fixtures']:,}, {summary['test_period'][0]} to {summary['test_period'][1]} "
              f"(validation, Pinnacle: {summary['test_by_phase'].get('validation', 0):,}; retrospective, Bet365 with "
              f"the margin removed, five big leagues: {summary['test_by_phase'].get('retrospective', 0):,}). Inputs: "
              "the period bookmaker's pre-match prices, as the harness scores. Gains are CUR minus the view, x1000, "
              'so positive means the view is better than the current cagey tier; 95% intervals resample whole kickoff '
              'weeks (2,000 draws). "better" / "worse" mark intervals clear of zero.', '',
              '### All test fixtures', '']
    lines += score_table(summary['scores']['all'])
    for name in ('validation', 'retrospective'):
        if name in summary['scores']:
            lines += ['', f'### {name.capitalize()} only', ''] + score_table(summary['scores'][name])
    s = summary['one_x_two_slopes']
    lines += ['', '1X2 calibration slopes (home / away; context): ' + '; '.join(
        f"{v} {s[v]['home']:.3f} / {s[v]['away']:.3f}" for v in VIEWS) + '.', '',
              '### Calibration of no-loss and profit probabilities', '',
              'Events: every bettable AH line (odds 1.20-2.00, Pinnacle-priced) on the side CUR rates best, one no-loss '
              'event per family and one profit event per threshold; narrow = P(|margin| <= 1). Slope passes inside '
              "0.90-1.10 or closer to 1 than CUR's (relative rule). A band fails when more than 5 points off and "
              'Bonferroni-clear.', '']
    lines += calibration_table(summary['calibration_events']['all'], FAMILIES)
    for name in ('validation', 'retrospective'):
        if name in summary['calibration_events']:
            lines += ['', f'{name.capitalize()}:', ''] + calibration_table(summary['calibration_events'][name], FAMILIES)
    mp = summary['master_picks']['all']
    lines += ['', '### Master picks', '',
              f"The bet the master's cagey rule picks per fixture under CUR (highest no-loss line, odds above 1.20 and "
              f"at most 2.00): {mp['fixtures']:,} bets, {mp['weeks']} weeks, mean price {mp['mean_price']:.2f}, main "
              f"line {_pct(mp['main_line_share'])}. Hit rate: no loss {_pct(mp['hit_rate_no_loss'])}, profit "
              f"{_pct(mp['hit_rate_profit'])}; flat-stake return at the (Pinnacle-like) price {_ret(mp['return'])}.", '']
    rows = []
    for v in VIEWS:
        e = mp['views'][v]
        rows.append([v, f"{e['no_loss']['mean_forecast'] * 100:.1f}%", f"{e['no_loss']['log_loss']:.5f}",
                     _ci(e['no_loss']['log_loss_gain_vs_current']), f"{e['profit']['mean_forecast'] * 100:.1f}%",
                     f"{e['profit']['log_loss']:.5f}", _ci(e['profit']['log_loss_gain_vs_current']),
                     _ci(e['no_loss']['brier_gain_vs_current']), _ci(e['profit']['brier_gain_vs_current'])])
    lines += _table(['View', 'No-loss forecast', 'No-loss log loss', 'gain vs CUR', 'Profit forecast',
                     'Profit log loss', 'gain vs CUR', 'No-loss Brier gain', 'Profit Brier gain'], rows)
    lines += ['', 'Calibration on these bets (one no-loss and one profit event per fixture):', '']
    lines += calibration_table(mp['calibration'], PICK_FAMILIES)
    lines += ['', "Each view's own picks (the same rule under that view):", '']
    rows = [[v, o['bets'], o['same_as_current'], _pct(o['predicted_no_loss']), _pct(o['hit_rate_no_loss']),
             _pct(o['hit_rate_profit']), f"{o['mean_price']:.2f}", _ret(o['return'])]
            for v, o in mp['own_picks'].items()]
    lines += _table(['Picker', 'Bets', 'Same bet as CUR', 'Predicted no loss', 'No-loss hit rate', 'Profit hit rate',
                     'Mean price', 'Return'], rows)
    for name in ('validation', 'retrospective'):
        if name in summary['master_picks']:
            p = summary['master_picks'][name]
            lines += ['', f"{name.capitalize()}: {p['fixtures']:,} CUR picks, no loss {_pct(p['hit_rate_no_loss'])}, "
                      f"profit {_pct(p['hit_rate_profit'])}, return {_ret(p['return'])}; no-loss log-loss gain vs CUR "
                      f"x1000: R1 {_ci(p['views']['R1']['no_loss']['log_loss_gain_vs_current'])}, R2 "
                      f"{_ci(p['views']['R2']['no_loss']['log_loss_gain_vs_current'])}."]
    lines += ['', '### By league (AH all lines and goal margin, gain vs CUR x1000)', '']
    lines += split_table(summary['scores_by_league'], 'League')
    rows = [[lg, p['fixtures'], _pct(p['hit_rate_no_loss']), _pct(p['hit_rate_profit']), _ret(p['return']),
             _ci(p['views']['R1']['no_loss']['log_loss_gain_vs_current']),
             _ci(p['views']['R2']['no_loss']['log_loss_gain_vs_current'])]
            for lg, p in summary['master_picks_by_league'].items()]
    lines += ['', 'Master picks by league:', ''] + _table(
        ['League', 'CUR picks', 'No loss', 'Profit', 'Return', 'R1 no-loss gain', 'R2 no-loss gain'], rows)
    lines += ['', '### By main-line size (|main AH line|)', '']
    lines += split_table(summary['scores_by_main_line'], 'Main line')
    lines += ['', '## Notes', '',
              '- Synthetic prices: the files quote only the main AH line, so other lines are priced from M (the '
              "proportional market grid) with Pinnacle's average main-line AH margin, as rule cagey-events-v1 does; in "
              "the Bet365 period the main line is Pinnacle-like too. Returns are indicative only.",
              '- Retrospective fixtures (Bet365, five big leagues) were already scored by the earlier benchmark and '
              'live reports: diagnostics, never release evidence.',
              '- No holdout row was read. Nothing here is declared; a candidate would need registering in the harness '
              'and a declaration before any holdout scoring, and switching it on is Paul\'s decision.', '']
    path.write_text('\n'.join(lines), encoding='utf-8')


def dataset_digest(frame, test) -> str:
    digest = hashlib.sha256(nm.fingerprint(frame).encode())
    for r in test:
        digest.update(f"{r['fixture_key']}|{r['margin']}|{r['prices']}".encode())
    return digest.hexdigest()


def _json(value):
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    raise TypeError(type(value))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache-dir', default=str(ROOT / '.football_cache'))
    parser.add_argument('--output', default=str(ROOT / 'evaluation' / 'cagey_refit'))
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args(argv)
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    frame, test, coverage = build_rows(args.cache_dir, cfg, args.workers)
    if any(not admissible(r['date'], r['league'], cfg) for r in test) or \
            any(not admissible(d, lg, cfg) for d, lg in zip(frame.date, frame.league.map(
                {code: lg for lg, code in hb.CODES.items()}))):
        raise AssertionError('A holdout row reached the refit study')
    models = walk_forward(frame, [r['month'] for r in test])
    current = current_model()
    check = fit_model(window_rows(frame, TEST_START, 'R1'), TEST_START, f'{VERSION}-R1-check')
    dists = view_distributions(test, models, current)
    events, picks = events_and_picks(test, dists, cfg)
    metadata = {'commit': eh.git_commit(), 'dataset_sha256': dataset_digest(frame, test),
                'training_rows_available': int(len(frame)),
                'training_rows_by_book': {k: int(v) for k, v in frame.book.value_counts().items()}}
    summary = build_summary(test, dists, models, current, events, picks, cfg, coverage, metadata, check)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, default=_json) + '\n', encoding='utf-8')
    write_report(summary, out / 'report.md')
    for view, v in summary['verdicts'].items():
        print(f"{view}: {v['verdict']} (AH all gain x1000 {_ci(v['primary'])}; calibration "
              f"{'passes' if v['calibration_passes'] else 'fails'})")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
