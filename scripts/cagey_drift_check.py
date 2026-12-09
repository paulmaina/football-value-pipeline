"""Cagey correction drift check (docs/plan.md, Phase 3f): evaluation only.

Question: is the live cagey correction (D_pow2 for domestic leagues, D for UCL/UEL; both fitted on matches to 1 Jun
2025) mis-calibrated on matches after its fit window? Report only: no refit, no candidate, no holdout read; nothing
live reads this. The rule (windows, metrics, verdict) was fixed and pushed before this script computed anything:
evaluation/cagey_drift/rule.md.

Windows: (1) domestic, 1 Jul 2025 - 15 Jan 2026, Pinnacle closing prices; (2) domestic, 16 Jan - 10 Oct 2026,
Bet365 closing prices with the margin removed (the five big leagues: the other three are the locked holdout), the
softer check; (3) the live correction monitoring from 3 Nov 2026: domestic kickoffs to 1 Dec 2026 (forward holdout 2
starts on 2 Dec and is never read), UCL/UEL to 9 Dec 2026 as a separate diagnostic. Never read: the locked holdout,
forward holdout 2, the cagey refit forward holdout (domestic from 10 Dec 2026) and the European holdout.

Verdict (rule.md): DRIFT when window 1 and at least one of windows 2 and 3 qualify, a window qualifying when D_pow2's
pooled actual P(|margin| >= 2) minus corrected has its 95% gameweek-resampled interval entirely below zero and the
paired 2+ log-loss gain (uncorrected minus corrected) is at most zero. Otherwise NO CLEAR DRIFT.

    python scripts/cagey_drift_check.py --output evaluation/cagey_drift
"""
from __future__ import annotations

import argparse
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

import evaluation_harness as eh  # noqa: E402
import historical_benchmark as hb  # noqa: E402
import market_implied as mi  # noqa: E402
import narrow_margin as nm  # noqa: E402
from ah_close_backtest import block_bootstrap, effective_probability, outcome_probabilities, settle  # noqa: E402
from research_no_loss_calibration import family as line_family  # noqa: E402

VERSION = 'cagey-drift-check-v1'
RULE = 'evaluation/cagey_drift/rule.md'
FIT_UNTIL = pd.Timestamp('2025-07-01')  # both models: everything before this date
W1 = (pd.Timestamp('2025-07-01'), pd.Timestamp('2026-01-15'))
W2 = (pd.Timestamp('2026-01-16'), pd.Timestamp('2026-10-10'))
W3_START = pd.Timestamp('2026-11-03T00:00:00Z')
FORWARD_HOLDOUT_2_START = pd.Timestamp('2026-12-02T00:00:00Z')  # domestic; never read
CAGEY_REFIT_HOLDOUT_START = pd.Timestamp('2026-12-10T00:00:00Z')  # domestic, live Pinnacle; never read
W3_DOMESTIC_END = FORWARD_HOLDOUT_2_START  # exclusive: kickoffs to 1 Dec 2026
W3_EUROPEAN_END = pd.Timestamp('2026-12-10T00:00:00Z')  # exclusive: kickoffs to 9 Dec 2026
WINDOWS = ('window_1', 'window_2', 'window_3')
WINDOW_LABELS = {'window_1': 'Window 1: Pinnacle close, 1 Jul 2025 - 15 Jan 2026',
                 'window_2': 'Window 2: Bet365 close, margin removed, 16 Jan - 10 Oct 2026 (softer check)',
                 'window_3': 'Window 3: live correction monitoring, 3 Nov - 1 Dec 2026'}
CORRECTIONS = {'D_pow2': (nm.ONE_X_TWO_VERSION, mi.DEVIG_POWER), 'D': (nm.PRODUCTION_VERSION, mi.DEVIG_PROPORTIONAL)}
SETTLEMENT_LINES = (1.0, 1.25, 1.5, 1.75, 2.0)
ODDS_WINDOW = (1.20, 2.00)  # (exclusive, inclusive), the live cagey tier's window
LADDER = tuple(i / 4 for i in range(-12, 13))
FAMILIES = ('win', 'dc', 'ah_plus', 'ah_zero_minus')
PINNACLE_CLOSE = {'hda': ('PSCH', 'PSCD', 'PSCA'), 'ou': ('PC>2.5', 'PC<2.5'), 'ah': ('AHCh', 'PCAHH', 'PCAHA')}
BET365_CLOSE = {'PSCH': 'B365CH', 'PSCD': 'B365CD', 'PSCA': 'B365CA', 'PC>2.5': 'B365C>2.5', 'PC<2.5': 'B365C<2.5',
                'PCAHH': 'B365CAHH', 'PCAHA': 'B365CAHA'}  # as the Phase 3d refit study maps its training rows
BOOT = 2000
FEW_WEEKS = 10  # report note only: fewer gameweeks than this make the resampled intervals unreliable
MARKETS = {('home', -.5): 'Home win', ('away', -.5): 'Away win', ('home', .5): 'Double Chance 1X',
           ('away', .5): 'Double Chance X2'}
OFFER_SIDE_LINE = {label: key for key, label in MARKETS.items()}


# ---------------------------------------------------------------------------
# Which matches may be read
# ---------------------------------------------------------------------------

def historical_window(date, league, cfg):
    """'window_1', 'window_2' or None for a football-data.co.uk row (dates only). None for the locked holdout and
    anything outside both windows, so such a row is never priced or graded."""
    date = pd.Timestamp(date)
    if eh.phase(date, league, cfg) == 'holdout' or date >= pd.Timestamp(cfg['forward_holdout']['start']):
        return None
    if W1[0] <= date <= W1[1]:
        return 'window_1'
    if W2[0] <= date <= W2[1]:
        return 'window_2'
    return None


def live_window(kickoff, scope) -> bool:
    """A live monitoring fixture is in window 3: domestic kickoffs 3 Nov - 1 Dec 2026 (forward holdout 2 from 2 Dec
    and the cagey refit holdout from 10 Dec are never read), UCL/UEL kickoffs 3 Nov - 9 Dec 2026."""
    kickoff = pd.Timestamp(kickoff)
    kickoff = kickoff.tz_localize('UTC') if kickoff.tzinfo is None else kickoff.tz_convert('UTC')
    end = W3_DOMESTIC_END if scope == 'domestic' else W3_EUROPEAN_END
    return W3_START <= kickoff < end


def assert_never_read(fixtures) -> None:
    for f in fixtures:
        kickoff = pd.Timestamp(f['kickoff'])
        if f['window'] == 'window_3':
            if not live_window(kickoff, f['scope']):
                raise AssertionError(f"A locked live fixture reached the drift check: {f['fixture_key']}")
        elif f['scope'] != 'domestic' or not (W1[0] <= kickoff <= W2[1]):
            raise AssertionError(f"A historical fixture outside windows 1-2 reached the drift check: {f['fixture_key']}")


# ---------------------------------------------------------------------------
# One fixture's views
# ---------------------------------------------------------------------------

def view(margins, corrected, uncorrected, boundaries) -> dict:
    margins = np.asarray(margins, int)
    corrected, uncorrected = np.asarray(corrected, float), np.asarray(uncorrected, float)
    c2 = nm.margin_tail(margins, corrected, 2)
    return {'margins': margins, 'corrected': corrected, 'uncorrected': uncorrected, 'c2': c2,
            'c3': nm.margin_tail(margins, corrected, 3), 'u2': nm.margin_tail(margins, uncorrected, 2),
            'u3': nm.margin_tail(margins, uncorrected, 3), 'quintile': nm.quintile_label(c2, boundaries)}


def no_loss(margins, probs, side, line) -> float:
    o = outcome_probabilities(margins if side == 'home' else -margins, probs, line)
    return o['p_win'] + o['p_half_win'] + o['p_push']


def offer(side, line, price) -> dict:
    line = 0.0 if line == 0 else float(line)
    market = MARKETS.get((side, line)) or f'Asian Handicap {side.title()} {line:+.2f}'
    return {'side': side, 'line': line, 'price': float(price), 'market': market,
            'family': line_family(market, line)}


def in_window(price) -> bool:
    return ODDS_WINDOW[0] < price <= ODDS_WINDOW[1]


def ladder_offers(main_quote, basis_margins, basis_probs, book_margin) -> list:
    """Windows 1-2 (rule cagey-events-v1's ladder): every quarter line -3..+3 both sides, -0.5 and +0.5 priced as the
    win and double-chance bets; the main AH line at its quote, the rest at the proportional grid's fair price divided
    by 1 + Pinnacle's average main-line AH margin. Only offers inside the odds window are kept."""
    margins, probs = np.asarray(basis_margins, int), np.asarray(basis_probs, float)
    line0, home0, away0 = main_quote
    quoted = {('home', round(line0 * 4)): home0, ('away', round(-line0 * 4)): away0}
    out = []
    for side in ('home', 'away'):
        side_margins = margins if side == 'home' else -margins
        for line in LADDER:
            price = quoted.get((side, round(line * 4)))
            if price is None:
                fair = outcome_probabilities(side_margins, probs, line)
                q = effective_probability(fair)
                if fair['p_win'] + fair['p_half_win'] + fair['p_loss'] + fair['p_half_loss'] <= 0 or q <= 0:
                    continue
                price = 1 / (q * (1 + book_margin))
            if in_window(price):
                out.append(offer(side, line, price))
    return out


def pinnacle_like(ah, book, margin) -> tuple:
    """The main AH quote as at Pinnacle; in window 2 Bet365 with the margin removed plus Pinnacle's average margin."""
    line, home, away = (float(v) for v in ah)
    if book == 'pinnacle':
        return line, home, away
    q = (1 / home) / (1 / home + 1 / away)
    return line, 1 / (q * (1 + margin)), 1 / ((1 - q) * (1 + margin))


# ---------------------------------------------------------------------------
# Windows 1 and 2: football-data.co.uk closing prices
# ---------------------------------------------------------------------------

def close_prices(row, window):
    """(prices, book) from the window's closing columns, or (None, reason). Window 2 maps Bet365's closing columns
    onto Pinnacle's, as the Phase 3d refit study does; both use the correction's training filter (drop_reason)."""
    from market_implied_calibration import drop_reason
    book = 'pinnacle' if window == 'window_1' else 'bet365'
    if book == 'bet365':
        if any(c not in row.index for c in BET365_CLOSE.values()):
            return None, 'no_close_prices'
        row = row.copy()
        for target, source in BET365_CLOSE.items():
            row[target] = row[source]
    if drop_reason(row) is not None:
        return None, 'no_close_prices'
    try:
        prices = {k: tuple(float(row[c]) for c in cols) for k, cols in PINNACLE_CLOSE.items()}
    except (TypeError, ValueError):
        return None, 'no_close_prices'
    return prices, book


def historical_fixture(row, league, window, models, quintiles, book_margin):
    prices, book = close_prices(row, window)
    if prices is None:
        return None, book
    try:
        grids = {name: eh.market_matrix(prices, method) for name, (_, method) in CORRECTIONS.items()}
        corrected = {name: eh.cagey_matrix(grids[name], prices, models[name], CORRECTIONS[name][1])
                     for name in CORRECTIONS}
    except (ValueError, TypeError, KeyError):
        return None, 'fit_failed'
    views = {}
    for name in CORRECTIONS:
        margins, raw = mi.margin_distribution(grids[name])
        margins_c, final = mi.margin_distribution(corrected[name])
        assert np.array_equal(margins, margins_c)
        views[name] = view(margins, final, raw, quintiles[name])
    basis_margins, basis_probs = mi.margin_distribution(grids['D'])  # the proportional grid prices the ladder
    date = pd.Timestamp(row['Date'])
    home, away = int(row['FTHG']), int(row['FTAG'])
    return {'window': window, 'scope': 'domestic', 'league': league, 'kickoff': date.isoformat(),
            'fixture_key': '|'.join((league, date.date().isoformat(), str(row['HomeTeam']), str(row['AwayTeam']))),
            'week': week_of(date), 'home_goals': home, 'away_goals': away, 'book': book, 'views': views,
            'offers': ladder_offers(pinnacle_like(prices['ah'], book, book_margin), basis_margins, basis_probs,
                                    book_margin)}, 'scored'


def division_fixtures(division, league, cache_dir, cfg):
    from ah_close_backtest import load_division
    from price_edge_backtest import available_seasons
    warnings.filterwarnings('ignore')
    models = {name: nm.load(version) for name, (version, _) in CORRECTIONS.items()}
    quintiles = {name: nm.load_quintiles(models[name])['boundaries'] for name in CORRECTIONS}
    book_margin = eh.calibration_rules(cfg)['cagey-events-v1']['synthetic_ah_margin']['pinnacle']['margin']
    history = load_division(Path(cache_dir), division, available_seasons(Path(cache_dir), division))
    coverage, out = Counter(), []
    for _, row in history.iterrows():
        window = historical_window(row['Date'], league, cfg)
        if window is None:
            continue
        fixture, status = historical_fixture(row, league, window, models, quintiles, book_margin)
        coverage[f'{window}:{status}'] += 1
        if fixture is not None:
            out.append(fixture)
    return out, coverage


def historical_fixtures(cache_dir, cfg, workers):
    leagues = {code: league for league, code in hb.CODES.items() if league in cfg['leagues']}
    args = [(code, leagues[code], str(cache_dir), cfg) for code in sorted(leagues)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(division_fixtures, *zip(*args)))
    fixtures = sorted((f for p in parts for f in p[0]), key=lambda f: (f['kickoff'], f['fixture_key']))
    return fixtures, sum((p[1] for p in parts), Counter())


def week_of(date) -> str:
    iso = pd.Timestamp(date).isocalendar()
    return f'{iso.year}-W{iso.week:02d}'


# ---------------------------------------------------------------------------
# Window 3: the live correction monitoring, rebuilt from each capture's frozen quotes
# ---------------------------------------------------------------------------

def run_settings(summary, config) -> dict:
    """The run's own settings; a run before 17 Nov 2026 recorded no D_pow2 settings, so today's are added (same model
    file) for the D_pow2 view only. The run's model, timing rule and totals-line switch are never replaced."""
    settings = dict(summary)
    if settings.get('cagey_correction_live') is None:
        settings['cagey_correction_live'] = dict(config['cagey_correction_live'])
        settings['cagey_corrections'] = json.loads(json.dumps(config['cagey_corrections']))
    return settings


def live_views(row, summary, config, scope, quintiles) -> dict:
    """{correction: view} rebuilt from the run's frozen Pinnacle quotes at its clock, as its cagey tier built them
    (research_monitoring.cagey_contexts). D_pow2 is left out where its power fit fails (the run priced the fixture
    with D), and for UCL/UEL, which only D prices."""
    import price_edge_cagey_shortlist as v28
    import price_edge_shortlist as v27
    pin = v27.pinnacle_quotes(row)
    clock = pd.Timestamp(summary['generated_at_utc'])
    settings = run_settings(summary, config)
    strict = v28.timing_rule(settings) == v28.TIMING_RULE_CUTOFF
    corrections = v28.correction_models(settings, nm.load(settings['cagey_model_version']))
    names = ('D_pow2', 'D') if scope == 'domestic' else ('D',)
    out = {}
    with v27.totals_fallback_scope(v27.recorded_totals_fallback(summary)):
        fit, info = v27.market_fit(pin, clock, strict)
        for name in names:
            used, model, method, grid_fit, grid_info, fallback = v28.cagey_basis(name, corrections, pin, fit, info,
                                                                                 clock, strict)
            if fallback:
                continue
            context = v28.corrected_context(pin, grid_fit, grid_info, model, method)
            if context is None:
                continue
            out[name] = view(context['margins'], context['probs'], context['uncorrected_probs'], quintiles[name])
            out[name]['score'] = float(context['score'])
    return out


def live_offers(row, kickoff, generated, coverage) -> list:
    out = []
    for o in eh.scoped_offers(row, kickoff, generated, coverage):
        side_line = (o['side'], float(o['line'])) if o['group'] == 'Asian handicap' else OFFER_SIDE_LINE[o['market']]
        if in_window(float(o['price'])):
            out.append(offer(*side_line, o['price']))
    return out


def live_fixtures(root, clock):
    """Window 3 fixtures and their coverage. Monitoring records outside window 3 are dropped before any result is
    looked up, so no locked match is ever graded."""
    import performance_tracking as pt
    import price_edge_cagey_shortlist as v28
    import price_edge_tracking as pet
    import research_monitoring as rm
    config = json.loads((ROOT / 'cagey_correction_config.json').read_text(encoding='utf-8'))
    quintiles = {name: nm.load_quintiles(nm.load(version))['boundaries'] for name, (version, _) in CORRECTIONS.items()}
    coverage = Counter()
    archive = pt.snapshots(root)
    records = []
    for record in pet.first_monitoring_records(root, archive):
        scope = v28.correction_scope(record.get('league'))
        if pd.isna(pd.Timestamp(record.get('kickoff_utc'))) or not live_window(record['kickoff_utc'], scope):
            coverage['outside_window_3_not_read'] += 1
            continue
        records.append(record)
    verified = json.loads((root / 'performance' / 'verified_results.json').read_text(encoding='utf-8'))
    results = eh.usable_results(list(verified.values()), root, coverage, clock)
    graded = pet.grade_monitoring(records, results, clock.to_pydatetime())
    by_commit = {meta['git_commit_sha']: (meta, rows) for meta, rows, _ in archive}
    summaries = rm.run_summaries(root)
    out = []
    for item in graded.to_dict('records'):
        scope = v28.correction_scope(item['league'])
        if item['state'] != 'GRADED':
            coverage[f'{scope}:{item["state"].lower()}'] += 1
            continue
        meta, rows = by_commit[item['snapshot_commit']]
        frozen = [r for r in rows if pt.fixture_key(r) == item['fixture_key']]
        summary = summaries.get(meta['generated_at_utc'])
        if len(frozen) != 1 or summary is None:
            coverage[f'{scope}:no_frozen_forecast'] += 1
            continue
        row = frozen[0]
        try:
            views = live_views(row, summary, config, scope, quintiles)
        except (ValueError, TypeError, KeyError) as exc:
            coverage[f'{scope}:not_rebuilt:{str(exc)[:60]}'] += 1
            continue
        used = next((n for n, (v, _) in CORRECTIONS.items() if v == item['model_version']), None)
        if used not in views or abs(views[used]['score'] - float(item['corrected_p2'])) > 1e-9:
            coverage[f'{scope}:rebuild_differs_from_record'] += 1
            continue
        if scope == 'domestic' and 'D_pow2' not in views:
            coverage['domestic:d_pow2_power_fit_failed'] += 1
        home, away = (int(v) for v in str(item['final_score']).split('-'))
        kickoff = pd.Timestamp(item['kickoff_utc'])
        generated = pd.Timestamp(summary['generated_at_utc'])
        out.append({'window': 'window_3', 'scope': scope, 'league': item['league'], 'kickoff': kickoff.isoformat(),
                    'fixture_key': item['fixture_key'], 'week': item['gameweek'], 'home_goals': home,
                    'away_goals': away, 'book': 'pinnacle live', 'used': used, 'views': views,
                    'snapshot_generated_utc': meta['generated_at_utc'],
                    'offers': live_offers(row, kickoff, generated, coverage)})
        coverage[f'{scope}:scored'] += 1
    return sorted(out, key=lambda f: (f['kickoff'], f['fixture_key'])), coverage


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def interval(values, weeks) -> dict:
    values = np.asarray(values, float)
    if values.size == 0:
        return {'n': 0, 'mean': None, 'low95': None, 'high95': None}
    mean, low, high = block_bootstrap(values, np.asarray(weeks), n_boot=BOOT)
    return {'n': int(values.size), 'mean': mean, 'low95': low, 'high95': high}


def slope_interval(p, y, weeks) -> dict:
    """Calibration slope with a 95% interval, every resample refitting the slope on whole resampled gameweeks."""
    p, y, weeks = np.asarray(p, float), np.asarray(y, float), np.asarray(weeks)
    if p.size == 0:
        return {'n': 0, 'slope': None, 'low95': None, 'high95': None}
    codes, index = np.unique(weeks, return_inverse=True)
    members = [np.flatnonzero(index == i) for i in range(len(codes))]
    draws = np.random.default_rng(0).integers(0, len(codes), size=(BOOT, len(codes)))
    fits = np.array([eh.calibration_slope(p[np.concatenate([members[i] for i in d])],
                                          y[np.concatenate([members[i] for i in d])]) for d in draws])
    fits = fits[np.isfinite(fits)]
    return {'n': int(p.size), 'slope': float(eh.calibration_slope(p, y)),
            'low95': float(np.quantile(fits, .025)) if fits.size else None,
            'high95': float(np.quantile(fits, .975)) if fits.size else None}


def log_loss(p, y) -> np.ndarray:
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    return -np.where(np.asarray(y, bool), np.log(p), np.log(1 - p))


def tail_frame(fixtures, name) -> pd.DataFrame:
    rows = []
    for f in fixtures:
        v = f['views'].get(name)
        if v is None:
            continue
        margin = abs(f['home_goals'] - f['away_goals'])
        rows.append({'week': f['week'], 'quintile': v['quintile'], 'c2': v['c2'], 'c3': v['c3'], 'u2': v['u2'],
                     'u3': v['u3'], 'y2': int(margin >= 2), 'y3': int(margin >= 3)})
    return pd.DataFrame(rows, columns=['week', 'quintile', 'c2', 'c3', 'u2', 'u3', 'y2', 'y3'])


def tail_rates(frame) -> dict:
    """Metric 1: actual, corrected and uncorrected 2+ and 3+ rates by fixed training quintile and pooled."""
    out = {}
    for label in (*nm.QUINTILE_LABELS, 'pooled'):
        part = frame if label == 'pooled' else frame[frame.quintile == label]
        entry = {'n': int(len(part))}
        for goals in (2, 3):
            y, c, u = part[f'y{goals}'], part[f'c{goals}'], part[f'u{goals}']
            entry[f'{goals}plus'] = {
                'actual': interval(y, part.week), 'corrected': float(c.mean()) if len(part) else None,
                'uncorrected': float(u.mean()) if len(part) else None,
                'actual_minus_corrected': interval(y - c, part.week),
                'actual_minus_uncorrected': interval(y - u, part.week)}
        out[label] = entry
    return out


def log_loss_gains(frame) -> dict:
    """Metric 2: uncorrected minus corrected log loss per fixture (positive: the correction helps)."""
    out = {}
    for goals in (2, 3):
        y = frame[f'y{goals}'].to_numpy()
        corrected, uncorrected = log_loss(frame[f'c{goals}'], y), log_loss(frame[f'u{goals}'], y)
        out[f'{goals}plus'] = {'corrected': float(corrected.mean()) if len(y) else None,
                               'uncorrected': float(uncorrected.mean()) if len(y) else None,
                               'gain': interval(uncorrected - corrected, frame.week)}
    return out


def calibration(frame) -> dict:
    """Metric 3: slope and level of the corrected 2+ probability (the uncorrected slope as context)."""
    return {'slope_corrected': slope_interval(frame.c2, frame.y2, frame.week),
            'slope_uncorrected': slope_interval(frame.u2, frame.y2, frame.week),
            'level_points': interval(100 * (frame.y2 - frame.c2), frame.week)}


def settlement(fixtures, name) -> dict:
    """Metric 4: every AH +1..+2 line, both sides, settled at its own fair price under each grid."""
    from asian_handicap import profit
    rows = []
    for f in fixtures:
        v = f['views'].get(name)
        if v is None:
            continue
        for side in ('home', 'away'):
            for line in SETTLEMENT_LINES:
                row = {'week': f['week'], 'line': line}
                for basis in ('corrected', 'uncorrected'):
                    odds = nm.price_distribution(v['margins'], v[basis], side, line)['fair_odds']
                    row[basis] = (profit(f['home_goals'], f['away_goals'], side, line, odds)[1]
                                  if odds is not None and np.isfinite(odds) and odds > 1 else np.nan)
                rows.append(row)
    frame = pd.DataFrame(rows, columns=['week', 'line', 'corrected', 'uncorrected'])
    out = {}
    for basis in ('corrected', 'uncorrected'):
        keep = frame[basis].notna()
        out[basis] = {'pooled': interval(frame.loc[keep, basis], frame.loc[keep, 'week']),
                      'by_line': {f'+{line:g}': interval(frame.loc[keep & (frame.line == line), basis],
                                                         frame.loc[keep & (frame.line == line), 'week'])
                                  for line in SETTLEMENT_LINES}}
    return out


def offer_frame(fixtures, name) -> pd.DataFrame:
    rows = []
    for f in fixtures:
        v = f['views'].get(name)
        if v is None:
            continue
        margin = f['home_goals'] - f['away_goals']
        for o in f['offers']:
            won, lost = settle((1 if o['side'] == 'home' else -1) * margin, o['line'])
            rows.append({'week': f['week'], 'fixture_key': f['fixture_key'], 'family': o['family'],
                         'price': o['price'], 'y': int(float(lost) == 0),
                         'p_corrected': no_loss(v['margins'], v['corrected'], o['side'], o['line']),
                         'p_uncorrected': no_loss(v['margins'], v['uncorrected'], o['side'], o['line'])})
    return pd.DataFrame(rows, columns=['week', 'fixture_key', 'family', 'price', 'y', 'p_corrected', 'p_uncorrected'])


def offer_calibration(frame) -> dict:
    """Metric 5: no-loss calibration on cagey-tier-style offers by line family (and all families)."""
    out = {}
    for fam in (*FAMILIES, 'all'):
        part = frame if fam == 'all' else frame[frame.family == fam]
        entry = {'offers': int(len(part)), 'fixtures': int(part.fixture_key.nunique()),
                 'observed': float(part.y.mean()) if len(part) else None}
        for basis in ('corrected', 'uncorrected'):
            p = part[f'p_{basis}']
            entry[basis] = {'forecast': float(p.mean()) if len(part) else None,
                            'level_points': interval(100 * (part.y - p), part.week),
                            'slope': slope_interval(p, part.y, part.week)}
        out[fam] = entry
    return out


def block(fixtures, name) -> dict:
    frame = tail_frame(fixtures, name)
    return {'fixtures': int(len(frame)), 'weeks': int(frame.week.nunique()),
            'first_kickoff': min((f['kickoff'] for f in fixtures if name in f['views']), default=None),
            'last_kickoff': max((f['kickoff'] for f in fixtures if name in f['views']), default=None),
            'by_league': dict(sorted(Counter(f['league'] for f in fixtures if name in f['views']).items())),
            'tail_rates': tail_rates(frame), 'log_loss': log_loss_gains(frame), 'calibration': calibration(frame),
            'settlement': settlement(fixtures, name), 'offers': offer_calibration(offer_frame(fixtures, name))}


# ---------------------------------------------------------------------------
# Verdict
# ---------------------------------------------------------------------------

def qualifies(entry) -> dict:
    """Rule.md: (i) pooled actual minus corrected P(2+) entirely below zero and (ii) paired 2+ gain at most zero."""
    diff = entry['tail_rates']['pooled']['2plus']['actual_minus_corrected']
    gain = entry['log_loss']['2plus']['gain']
    below = diff['n'] > 0 and diff['high95'] is not None and diff['high95'] < 0
    not_positive = gain['n'] > 0 and gain['mean'] is not None and gain['mean'] <= 0
    return {'actual_below_corrected_clear': bool(below), 'gain_not_positive': bool(not_positive),
            'qualifies': bool(below and not_positive)}


def verdict(checks) -> str:
    """DRIFT when window 1 qualifies and at least one of windows 2 and 3 qualifies."""
    if checks['window_1']['qualifies'] and (checks['window_2']['qualifies'] or checks['window_3']['qualifies']):
        return 'DRIFT'
    return 'NO CLEAR DRIFT'


def build_results(fixtures, coverage, metadata) -> dict:
    assert_never_read(fixtures)
    domestic = {w: [f for f in fixtures if f['window'] == w and f['scope'] == 'domestic'] for w in WINDOWS}
    european = [f for f in fixtures if f['window'] == 'window_3' and f['scope'] == 'european']
    results = {'version': VERSION, 'rule': RULE, **metadata, 'coverage': dict(sorted(coverage.items())),
               'corrections': {name: {'model_version': v, 'devig_method': m} for name, (v, m) in CORRECTIONS.items()},
               'windows': {}, 'european_window_3': {'D': block(european, 'D')}}
    for w in WINDOWS:
        results['windows'][w] = {name: block(domestic[w], name) for name in CORRECTIONS}
        if w == 'window_3':
            results['windows'][w]['priced_live_by'] = dict(Counter(f['used'] for f in domestic[w]))
    checks = {w: qualifies(results['windows'][w]['D_pow2']) for w in WINDOWS}
    results['verdict'] = {'checks': checks, 'verdict': verdict(checks)}
    return results


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _ci(entry, scale=1.0, digits=1, unit='') -> str:
    if not entry or not entry.get('n') or entry.get('mean') is None:
        return 'n/a'
    return (f"{entry['mean'] * scale:+.{digits}f}{unit} ({entry['low95'] * scale:+.{digits}f} to "
            f"{entry['high95'] * scale:+.{digits}f})")


def _rate(entry) -> str:
    if not entry or not entry.get('n'):
        return 'n/a'
    return f"{entry['mean'] * 100:.1f}% ({entry['low95'] * 100:.1f} to {entry['high95'] * 100:.1f})"


def _pct(value) -> str:
    return 'n/a' if value is None else f'{value * 100:.1f}%'


def _slope(entry) -> str:
    if not entry or not entry.get('n') or entry.get('slope') is None or not np.isfinite(entry['slope']):
        return 'n/a'
    if entry.get('low95') is None:
        return f"{entry['slope']:.3f}"
    return f"{entry['slope']:.3f} ({entry['low95']:.3f} to {entry['high95']:.3f})"


def _table(headers, rows) -> list:
    return ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers),
            *['| ' + ' | '.join(str(c) for c in row) + ' |' for row in rows]]


def block_lines(entry, title) -> list:
    lines = [title, '', f"{entry['fixtures']:,} fixtures over {entry['weeks']} gameweeks"
             + (f", kickoffs {entry['first_kickoff'][:10]} to {entry['last_kickoff'][:10]}" if entry['fixtures'] else '')
             + '. ' + ', '.join(f'{k} {v}' for k, v in entry['by_league'].items()) + '.', '']
    if not entry['fixtures']:
        return lines + ['No fixtures.', '']
    if entry['weeks'] < FEW_WEEKS:
        lines += [f"Only {entry['weeks']} gameweeks: intervals that resample so few whole gameweeks understate the "
                  'uncertainty (some collapse to a point), so read them as descriptive.', '']
    rows = []
    for label, q in entry['tail_rates'].items():
        rows.append([label, q['n'], *[x for g in (2, 3) for x in (
            _rate(q[f'{g}plus']['actual']), _pct(q[f'{g}plus']['corrected']), _pct(q[f'{g}plus']['uncorrected']),
            _ci(q[f'{g}plus']['actual_minus_corrected'], 100))]])
    lines += _table(['Quintile', 'n', '2+ actual', '2+ corrected', '2+ uncorrected', '2+ actual - corrected (pts)',
                     '3+ actual', '3+ corrected', '3+ uncorrected', '3+ actual - corrected (pts)'], rows)
    ll, cal = entry['log_loss'], entry['calibration']
    lines += [''] + _table(['Margin', 'Corrected log loss', 'Uncorrected log loss',
                            'Gain x1000 (uncorrected - corrected; + = correction helps)'],
                           [[f'{g}+', f"{ll[f'{g}plus']['corrected']:.5f}", f"{ll[f'{g}plus']['uncorrected']:.5f}",
                             _ci(ll[f'{g}plus']['gain'], 1000, 2)] for g in (2, 3)])
    lines +=['', f"Corrected 2+ calibration: slope {_slope(cal['slope_corrected'])} (uncorrected "
              f"{_slope(cal['slope_uncorrected'])}); level (actual - corrected) {_ci(cal['level_points'], 1, 1)} pts.",
              '']
    s = entry['settlement']
    lines += _table(['AH line (both sides)', 'Return at corrected fair price', 'Return at uncorrected fair price'],
                    [['pooled', _ci(s['corrected']['pooled'], 100, 1, '%'), _ci(s['uncorrected']['pooled'], 100, 1, '%')],
                     *[[k, _ci(s['corrected']['by_line'][k], 100, 1, '%'), _ci(s['uncorrected']['by_line'][k], 100, 1, '%')]
                       for k in s['corrected']['by_line']]])
    lines += ['']
    rows = []
    for fam, o in entry['offers'].items():
        if not o['offers']:
            rows.append([fam, 0, 0, 'n/a', 'n/a', 'n/a', 'n/a', 'n/a', 'n/a'])
            continue
        rows.append([fam, f"{o['offers']:,}", f"{o['fixtures']:,}", _pct(o['observed']), _pct(o['corrected']['forecast']),
                     _ci(o['corrected']['level_points']), _slope(o['corrected']['slope']),
                     _pct(o['uncorrected']['forecast']), _ci(o['uncorrected']['level_points'])])
    lines += _table(['No-loss family', 'Offers', 'Fixtures', 'Observed', 'Corrected forecast',
                     'Level, corrected (pts)', 'Slope, corrected', 'Uncorrected forecast', 'Level, uncorrected (pts)'],
                    rows)
    return lines + ['']


def write_report(results, path: Path) -> None:
    v = results['verdict']
    lines = ['# Cagey correction drift check', '',
             f"`{VERSION}`, commit `{results['commit']}`; plan Phase 3f. Evaluation only: no refit, no candidate, no "
             'holdout read; nothing live changes. Rule fixed and pushed before anything was computed: '
             f"[rule.md](rule.md) (commit `{results['rule_commit']}`). Rebuild: "
             '`python scripts/cagey_drift_check.py --output evaluation/cagey_drift`.', '',
             f"## Verdict: {v['verdict']}", '']
    for w in WINDOWS:
        c, e = v['checks'][w], results['windows'][w]['D_pow2']
        lines.append(f"- {WINDOW_LABELS[w]}: D_pow2 actual - corrected P(2+) "
                     f"{_ci(e['tail_rates']['pooled']['2plus']['actual_minus_corrected'], 100)} pts "
                     f"({'entirely below zero' if c['actual_below_corrected_clear'] else 'not entirely below zero'}); "
                     f"2+ log-loss gain x1000 {_ci(e['log_loss']['2plus']['gain'], 1000, 2)} "
                     f"({'not positive' if c['gain_not_positive'] else 'positive'}): "
                     f"**{'qualifies' if c['qualifies'] else 'does not qualify'}** ({e['fixtures']:,} fixtures).")
    lines += ['', 'Rule: DRIFT when window 1 and at least one of windows 2 and 3 qualify; a window qualifies when '
              "D_pow2's pooled actual P(|margin| >= 2) is below the corrected figure with the 95% interval of the "
              'difference entirely below zero and the paired 2+ log-loss gain (uncorrected minus corrected) is at most '
              'zero. Every other figure below is context.', '',
              ('STOP: Paul decides whether to plan a refit. A refit is built without reading the cagey refit forward '
               'holdout (domestic matches from 10 Dec 2026, live Pinnacle) and declared before it is scored.'
               if v['verdict'] == 'DRIFT' else
               'Nothing follows from this check: the correction stays as it is and no refit is planned on its account.'),
              '', '## What was read', '',
              '- Corrections: D_pow2 `' + results['corrections']['D_pow2']['model_version'] + '` (power grid; live for '
              'domestic leagues since 17 Nov 2026; the verdict) and D `' + results['corrections']['D']['model_version']
              + '` (proportional grid; UCL/UEL, and domestic before 17 Nov 2026; context). Both were fitted on matches '
              'to 1 Jun 2025. Uncorrected is the grid each corrects, fitted to the same 1X2, O/U 2.5 and main AH quotes.',
              '- Windows 1 and 2: football-data.co.uk closing prices (window 1 Pinnacle; window 2 Bet365 with the '
              'margin removed, five big leagues: the other three are the locked holdout). Window 3: each live '
              "monitoring fixture's first eligible pre-kickoff capture, rebuilt from its frozen Pinnacle quotes; "
              'rebuilt figures match the recorded monitoring figures for the correction the run used (1e-9).',
              '- Never read: the locked holdout (Eredivisie, Primeira Liga, Süper Lig, 16 Jan - 10 Oct 2026), forward '
              'holdout 2 (domestic from 2 Dec 2026), the cagey refit forward holdout (domestic from 10 Dec 2026) and '
              'the European holdout. That is why window 3 ends on 1 Dec 2026 for domestic matches.',
              f"- Window 3 domestic fixtures by the correction that priced them live: "
              + ', '.join(f'{k} {n}' for k, n in sorted(results['windows']['window_3']['priced_live_by'].items()))
              + f". Results: stored verified results only, as of {results['clock'][:16]} UTC.", '',
              'Coverage (fixtures):', '']
    lines += _table(['Count', 'Fixtures'], [[k, f'{n:,}'] for k, n in results['coverage'].items()])
    lines += ['', 'Intervals: 95%, 2,000 resamples of whole gameweeks (seed 0). Quintiles: the fixed training '
              'boundaries of the corrected 2+ score stored with each model. Settlement is at the fair price, no '
              'margin: a calibration diagnostic, not a bookmaker return. Offers: home and away win, double chance '
              '1X/X2 and Asian handicap priced in (1.20, 2.00]; windows 1-2 rule cagey-events-v1\'s ladder (main line '
              'at its quote, other lines synthetic), window 3 the real frozen Pinnacle offers.', '']
    for w in WINDOWS:
        lines += [f'## {WINDOW_LABELS[w]}', '']
        lines += block_lines(results['windows'][w]['D_pow2'], '### D_pow2 (live domestic correction)')
        lines += block_lines(results['windows'][w]['D'], '### D (context)')
    lines += ['## UCL/UEL diagnostic (window 3, D)', '',
              'Live correction monitoring, UCL and UEL kickoffs 3 Nov - 9 Dec 2026, priced by D. Not part of the '
              'verdict.', '']
    lines += block_lines(results['european_window_3']['D'], '### D')
    path.write_text('\n'.join(lines), encoding='utf-8', newline='\n')


def _json(value):
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    raise TypeError(type(value))


def rule_commit() -> str:
    import subprocess
    out = subprocess.run(['git', 'log', '-1', '--format=%H', '--', RULE], cwd=ROOT, capture_output=True, text=True)
    return out.stdout.strip()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache-dir', default=str(ROOT / '.football_cache'))
    parser.add_argument('--root', default=str(ROOT / 'football_output_v2'))
    parser.add_argument('--output', default=str(ROOT / 'evaluation' / 'cagey_drift'))
    parser.add_argument('--clock', default=None, help='UTC time results are read as of (default now)')
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args(argv)
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    clock = pd.Timestamp(args.clock) if args.clock else pd.Timestamp.now(tz='UTC').floor('s')
    clock = clock.tz_localize('UTC') if clock.tzinfo is None else clock.tz_convert('UTC')
    historical, coverage = historical_fixtures(args.cache_dir, cfg, args.workers)
    live, live_coverage = live_fixtures(Path(args.root), clock)
    metadata = {'commit': eh.git_commit(), 'rule_commit': rule_commit(), 'clock': clock.isoformat()}
    results = build_results(historical + live, coverage + live_coverage, metadata)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(results, indent=2, default=_json) + '\n', encoding='utf-8',
                                      newline='\n')
    write_report(results, out / 'report.md')
    print(results['verdict']['verdict'])
    for w, c in results['verdict']['checks'].items():
        print(w, c)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
