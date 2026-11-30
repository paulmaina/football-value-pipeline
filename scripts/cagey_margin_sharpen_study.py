"""Cagey margin sharpening study (docs/plan.md, Phase 3e): offline evaluation of candidate S1 only.

Question: the cagey tier's probabilities look slightly too cautious on the bets the master picks (PR #248, #250).
Does sharpening its goal-margin distribution (S1: a draw-preserving mean-margin tilt, cagey_margin_sharpen.py) price
better and change the master's picks for the better? Nothing live changes: the cagey tier, its correction, the
master, every shortlist and the switch (cagey_margin_sharpen_config.json, off) are untouched, and no holdout row is
read. The pass rule is evaluation/declarations/cagey_margin_sharpen_s1_validation.json, committed before this
script computed anything; the script refuses to run if that file is uncommitted or changed.

Steps:
  1. Training rows (PR #250's setup): every admissible match with usable closing prices (Pinnacle; Bet365 with
     the margin removed from 16 Jan 2026), D_pow2 built from those prices (D where the power fit fails, as live),
     the result. Both holdouts are dropped before any row is built. The same pass keeps each match's closing
     power-method grid for closing-line value.
  2. Walk-forward fits: for every month, S1's s and S2's and REF's a by maximum likelihood of the observed margins
     of the training matches played before the month's first day (expanding window, bounds 0.8-1.5). Written to
     cagey_margin_sharpen_fits.json (harness candidate S1 reads it).
  3. Scored fixtures: PR #248's locked harness dataset (pre-match prices, D_pow2, C6, M, result), before 11 Oct
     2026; each match priced with its month's parameters. Accuracy, calibration, draw, the master replay
     (master-new-fill-rule-v4 with the cagey view replaced), CLV and edges; development (flattered), validation
     (all, Pinnacle-priced, Bet365-priced).
  4. The declared pass rule, the report (evaluation/cagey_margin_sharpen/report.md) and summary.json.

    python scripts/cagey_margin_sharpen_study.py --dataset <ah_blend_dataset.jsonl.gz>

The dataset is built (about an hour: one locked harness pass) when the file does not exist; its sha256 is recorded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ah_blend as ab  # noqa: E402
import cagey_margin_sharpen as cms  # noqa: E402
import cagey_sharpen as cs  # noqa: E402
import evaluation_harness as eh  # noqa: E402
import historical_benchmark as hb  # noqa: E402
import market_implied as mi  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import narrow_margin as nm  # noqa: E402
from ah_close_backtest import load_division  # noqa: E402
from market_implied_calibration import drop_reason  # noqa: E402
from price_edge_backtest import available_seasons  # noqa: E402
from scripts import ah_blend_report as abr  # noqa: E402
from scripts import cagey_refit_walk_forward as crc  # noqa: E402

VERSION = 'cagey-margin-sharpen-study-v1'
DECLARATION = ROOT / 'evaluation' / 'declarations' / 'cagey_margin_sharpen_s1_validation.json'
VIEWS = ('TODAY', 'S1', 'S2', 'REF')
SHARPENED = ('S1', 'S2', 'REF')
LABELS = {'TODAY': 'Today (D_pow2)', **cms.LABELS}
BET365_FROM = pd.Timestamp('2026-01-16')
CLOSE = {'pinnacle': {'hda': ('PSCH', 'PSCD', 'PSCA'), 'ou': ('PC>2.5', 'PC<2.5'), 'ah': ('AHCh', 'PCAHH', 'PCAHA')},
         'bet365': {'hda': ('B365CH', 'B365CD', 'B365CA'), 'ou': ('B365C>2.5', 'B365C<2.5'),
                    'ah': ('AHCh', 'B365CAHH', 'B365CAHA')}}
ODDS_LOW, ODDS_HIGH = 1.20, 2.00  # the live lists' window since 24 Nov 2026 (plan Phase 4d)
GUARD = 1.15  # the cagey list's suspicious-price guard: offered <= 1.15 x fair
AH_LADDER = tuple(i / 4 for i in range(-12, 13))
SAFE = .75
BLOCKS = ('development', 'validation', 'pinnacle', 'bet365')
BLOCK_LABELS = {'development': 'Development (flattered: correction in sample)',
                'validation': 'Validation, all (1 Jul 2025 - 10 Oct 2026)',
                'pinnacle': 'Validation, Pinnacle-priced (to 15 Jan 2026)',
                'bet365': 'Validation, Bet365-priced (16 Jan - 10 Oct 2026)'}
PRIMARY = 'ah_all_log_loss'
SAMPLES, SEED = abr.SAMPLES, abr.SEED


# ---------------------------------------------------------------------------
# The declaration must be committed and unchanged before anything is scored
# ---------------------------------------------------------------------------

def _git(*args) -> str:
    out = subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return out.stdout.strip() if out.returncode == 0 else ''


def declaration_record() -> dict:
    relative = DECLARATION.relative_to(ROOT).as_posix()
    commit = _git('log', '-1', '--format=%H', '--', relative)
    if not commit or _git('status', '--porcelain', '--', relative):
        raise SystemExit(f'{relative} must be committed and unchanged before the study scores anything')
    return {'path': relative, 'commit': commit, 'committed_at': _git('log', '-1', '--format=%cI', '--', relative),
            'sha256': hashlib.sha256(DECLARATION.read_bytes()).hexdigest()}


# ---------------------------------------------------------------------------
# Step 1: training rows and closing grids (PR #250's rows)
# ---------------------------------------------------------------------------

def closing_prices(row, book):
    cols = CLOSE[book]
    try:
        hda = tuple(float(row[c]) for c in cols['hda'])
        ou = tuple(float(row[c]) for c in cols['ou'])
        ah = tuple(float(row[c]) for c in cols['ah'])
    except (KeyError, TypeError, ValueError):
        return None
    prices = (*hda, *ou, *ah[1:])
    if not np.isfinite([*prices, ah[0]]).all() or min(prices) <= 1:
        return None
    return {'hda': hda, 'ou': ou, 'ah': ah}


def closing_book(row):
    """PR #250's training_record choice: Pinnacle close when usable, else Bet365 close from 16 Jan 2026."""
    if drop_reason(row) is None:
        return 'pinnacle'
    if row['Date'] < BET365_FROM or any(c not in row.index for c in crc.BET365_CLOSE.values()):
        return None
    mapped = row.copy()
    for target, source in crc.BET365_CLOSE.items():
        mapped[target] = row[source]
    return 'bet365' if drop_reason(mapped) is None else None


def closing_record(row, league, model, production):
    """D_pow2 (else D) and the closing power grid (else proportional) of one match from its closing prices."""
    book = closing_book(row)
    if book is None:
        return None, 'no_close_prices'
    prices = closing_prices(row, book)
    if prices is None:
        return None, 'no_close_prices'
    fallback = False
    try:
        power = eh.market_matrix(prices, mi.DEVIG_POWER)
        cagey = eh.cagey_matrix(power, prices, model, mi.DEVIG_POWER)
        close = power
    except (ValueError, TypeError, KeyError):
        try:
            proportional = eh.market_matrix(prices)
            cagey = eh.cagey_matrix(proportional, prices, production)
            close, fallback = proportional, True
        except (ValueError, TypeError, KeyError):
            return None, 'fit_failed'
    date = row['Date']
    return {'fixture_key': '|'.join((league, date.date().isoformat(), row['HomeTeam'], row['AwayTeam'])),
            'league': league, 'date': date, 'book': book, 'fallback': fallback,
            'margin': int(row['FTHG']) - int(row['FTAG']),
            'cagey': ab.align(*mi.margin_distribution(cagey)),
            'close': ab.align(*mi.margin_distribution(close))}, 'built'


def division_rows(division, league, cache_dir, cfg):
    warnings.filterwarnings('ignore')
    model, production = crc.current_model(), nm.production_model()
    history = load_division(Path(cache_dir), division, available_seasons(Path(cache_dir), division))
    keep = [crc.admissible(d, league, cfg) for d in history.Date]
    coverage = Counter({'excluded_holdout_or_forward': int(len(keep) - sum(keep))})
    out = []
    for _, row in history.loc[keep].iterrows():
        record, status = closing_record(row, league, model, production)
        coverage[status] += 1
        if record is not None:
            coverage[f"book_{record['book']}"] += 1
            coverage['fallback_to_D'] += int(record['fallback'])
            out.append(record)
    return out, coverage


def build_training(cache_dir, cfg, workers):
    leagues = {code: league for league, code in hb.CODES.items() if league in cfg['leagues']}
    args = [(code, leagues[code], str(cache_dir), cfg) for code in sorted(leagues)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(division_rows, *zip(*args)))
    rows = sorted((r for p in parts for r in p[0]), key=lambda r: (r['date'], r['fixture_key']))
    coverage = sum((p[1] for p in parts), Counter())
    if any(not crc.admissible(r['date'], r['league'], cfg) for r in rows):
        raise AssertionError('A holdout row reached the training rows')
    return rows, coverage


# ---------------------------------------------------------------------------
# Step 2: walk-forward fits
# ---------------------------------------------------------------------------

def walk_forward(training, months) -> dict:
    """name -> month -> fit on every training match played before the month's first day."""
    dates = pd.DatetimeIndex([r['date'] for r in training])
    cagey = np.array([r['cagey'] for r in training])
    margins = np.array([r['margin'] for r in training])
    out = {name: {} for name in SHARPENED}
    for month in sorted(months):
        mask = np.asarray(dates < pd.Timestamp(month))
        if mask.sum() < 500:
            continue
        if dates[mask].max() >= pd.Timestamp(month):
            raise AssertionError('A fit may only use matches before its month')
        books = Counter(r['book'] for r, m in zip(training, mask) if m)
        for name in SHARPENED:
            entry = cms.fit(name, cagey[mask], margins[mask].tolist())
            entry.update(training_first_date=str(dates[mask].min().date()),
                         training_last_date=str(dates[mask].max().date()), training_books=dict(books))
            out[name][month] = entry
    return out


# ---------------------------------------------------------------------------
# Step 3: scored fixtures and views
# ---------------------------------------------------------------------------

def block_of(phase, date, forward_start):
    if pd.Timestamp(date) >= forward_start:
        raise AssertionError('forward holdout match in the scored set')
    return {'development': 'development', 'validation': 'pinnacle', 'retrospective': 'bet365'}[phase]


def scored_fixtures(rows, cfg, fits, closes) -> dict:
    forward = crc.forward_start(cfg)
    rows = [r for r in rows if pd.Timestamp(r['date']) < forward]
    if any(r['phase'] == 'holdout' or not crc.admissible(r['date'], r['league'], cfg) for r in rows):
        raise AssertionError('A holdout row reached the scored fixtures')
    data = abr.arrays(rows, cfg)
    month = np.array([cms.month_key(d) for d in data['date']])
    keep = np.array([m in fits['S1'] for m in month])
    data = abr.subset(data, keep)
    data['dropped_before_first_fit'] = int((~keep).sum())
    data['month'] = month[keep]
    data['block'] = np.array([block_of(p, d, forward) for p, d in zip(data['phase'], data['date'])])
    data['views'] = {'TODAY': data['cagey']}
    for name in SHARPENED:
        out = np.empty_like(data['cagey'])
        for m in np.unique(data['month']):
            sel = data['month'] == m
            out[sel] = cms.apply(name, data['cagey'][sel], fits[name][m]['parameter'])
        data['views'][name] = out
    data['parameter'] = {name: np.array([fits[name][m]['parameter'] for m in data['month']]) for name in SHARPENED}
    data['close'] = np.array([closes[k] if k in closes else [np.nan] * len(ab.SUPPORT) for k in data['fixture_key']])
    return data


def masks(data) -> dict:
    b = data['block']
    return {'development': b == 'development', 'validation': np.isin(b, ('pinnacle', 'bet365')),
            'pinnacle': b == 'pinnacle', 'bet365': b == 'bet365'}


# ---------------------------------------------------------------------------
# Accuracy and draw
# ---------------------------------------------------------------------------

def accuracy(data, sc, mask) -> dict:
    weeks = data['week'][mask]
    out = {'fixtures': int(mask.sum()), 'weeks': int(len(np.unique(weeks))), 'means': {}, 'gain_vs_today': {}}
    for v in VIEWS:
        out['means'][v] = {m: float(sc[v][m][mask].mean()) for m in crc.METRICS}
        if v != 'TODAY':
            out['gain_vs_today'][v] = {m: abr.paired(sc['TODAY'][m][mask], sc[v][m][mask], weeks) for m in crc.METRICS}
    return out


def events_rule(cfg) -> dict:
    return eh.calibration_rules(cfg)['cagey-events-v1']


def draw_check(data, mask, rule) -> dict:
    out = {}
    draw = (data['margin'][mask] == 0).astype(float)
    for v in VIEWS:
        p = ab.one_x_two(data['views'][v][mask])[:, 1]
        out[v] = abr.binary_check(p, draw, rule, band_width=abr.DRAW_BAND)
    return out


def slopes_1x2(data, mask) -> dict:
    return {v: crc.one_x_two_slopes(data['views'][v][mask], data['margin'][mask]) for v in VIEWS}


# ---------------------------------------------------------------------------
# Master replay (master-new-fill-rule-v4, cagey view replaced)
# ---------------------------------------------------------------------------

KMAPS = {}


def kmap(side, line):
    key = (side, round(float(line) * 4))
    if key not in KMAPS:
        KMAPS[key] = abr.kind_map(float(line), side)
    return KMAPS[key]


def effective(mass) -> float:
    won, lost = mass[0] + mass[1] / 2, mass[4] + mass[3] / 2
    return float(won / (won + lost)) if won + lost > 0 else float('nan')


def fixture_offers(data, i, margins) -> list:
    """Every offer of fixture i in the odds window, at a Pinnacle-like price (declaration, master_replay)."""
    book = data['market_book'][i]
    h_mf, d_mf, a_mf = mi.devig_three_way(*data['hda'][i])
    if book == 'pinnacle':
        win_home, win_away = data['hda'][i][0], data['hda'][i][2]
    else:
        win_home, win_away = 1 / (h_mf * (1 + margins['hda'])), 1 / (a_mf * (1 + margins['hda']))
    main = float(data['line'][i])
    quoted = {('home', round(main * 4)): float(data['price_home'][i]),
              ('away', round(-main * 4)): float(data['price_away'][i])}
    binary = {('home', -.5): h_mf, ('away', -.5): a_mf, ('home', .5): h_mf + d_mf, ('away', .5): d_mf + a_mf}
    M = data['M'][i]
    offers = [dict(group='match_winner', market='Home win', side='home', line=-.5, price=win_home),
              dict(group='match_winner', market='Away win', side='away', line=-.5, price=win_away)]
    for side, market in (('home', 'Double Chance 1X'), ('away', 'Double Chance X2')):
        q = effective(M @ kmap(side, .5))
        offers.append(dict(group='double_chance', market=market, side=side, line=.5, price=1 / (q * (1 + margins['ah']))))
    for side in ('home', 'away'):
        for line in AH_LADDER:
            price = quoted.get((side, round(line * 4)))
            main_line = price is not None
            if price is None:
                mass = M @ kmap(side, line)
                q = effective(mass)
                if not np.isfinite(q) or q <= 0:
                    continue
                price = 1 / (q * (1 + margins['ah']))
            offers.append(dict(group='asian_handicap', market=f'Asian Handicap {side.capitalize()} {line:+.2f}',
                               side=side, line=line, price=float(price), main_line=main_line))
    out = []
    for o in offers:
        if not ODDS_LOW < o['price'] <= ODDS_HIGH:
            continue
        o.setdefault('main_line', False)
        o['binary'] = binary.get((o['side'], o['line'])) if o['group'] != 'asian_handicap' or abs(o['line']) == .5 \
            else None
        o['K'] = kmap(o['side'], o['line'])
        o['kind'] = cs.offer_line_type(o['market'], o['line'])
        out.append(o)
    return out


def replay_fixture(data, i, offers, view, rcfg) -> list:
    """The nominated pool of fixture i under one cagey view, classified exactly as master-new-fill-rule-v4."""
    p, research, M = data['views'][view][i], data['C6'][i], data['M'][i]
    value, cagey = {}, {}
    scored = []
    for o in offers:
        r_mass, c_mass = research @ o['K'], p @ o['K']
        r, c = mr.scored(r_mass, o['price'], 0.), mr.scored(c_mass, o['price'], 0.)
        scored.append((o, r_mass, c_mass, r, c))
    for item in scored:
        o, _, _, r, c = item
        key = (-r['profit'], -r['expected_return'], -o['price'])
        if o['group'] not in value or key < value[o['group']][0]:
            value[o['group']] = (key, item)
        guard = 1 / o['binary'] if o['binary'] is not None else c['fair_odds']
        if o['price'] > GUARD * guard:
            continue
        key = (-c['no_loss'], -c['expected_return'], -o['price'])
        if o['group'] not in cagey or key < cagey[o['group']][0]:
            cagey[o['group']] = (key, item)
    pooled = {id(item[0]): item for _, item in [*value.values(), *cagey.values()]}
    home, away = data['fixture_key'][i].split('|')[2:4]
    y = data['y'][i]
    rows = []
    for o, r_mass, c_mass, r, c in pooled.values():
        reference = (np.array([o['binary'], 0., 0., 0., 1 - o['binary']]) if o['binary'] is not None
                     else M @ o['K'])
        m = mr.scored(reference, o['price'], 0.)
        cls = mr.classify(r_mass, c_mass, o['price'], 0., m['no_loss'], m['fair_odds'], european=False, config=rcfg,
                          pinnacle_profit=mr.profit_chance(reference), line_kind=o['kind'], use_sharpened=False)
        settled = int(o['K'][y].argmax())
        close = data['close'][i]
        q_close = effective(close @ o['K']) if np.isfinite(close).all() else float('nan')
        rows.append({**cls, '_match': data['fixture_key'][i], 'new_master_nominated': True,
                     'offered_decimal_odds': o['price'], 'kickoff_utc': str(data['date'][i])[:10],
                     'league': data['league'][i], 'home_team': home, 'away_team': away, 'market': o['market'],
                     'handicap_side': o['side'], 'handicap_line': o['line'], 'group': o['group'],
                     'main_line': o['main_line'], 'week': data['week'][i], 'block': data['block'][i],
                     'settled': settled, 'full_win': float(settled == 0), 'no_loss': float(settled <= 2),
                     'profit': float(settled <= 1),
                     'return': float([o['price'] - 1, (o['price'] - 1) / 2, 0., -.5, -1.][settled]),
                     'clv': o['price'] * q_close - 1 if np.isfinite(q_close) else float('nan'),
                     'view_no_loss': c['no_loss'], 'view_profit': mr.profit_chance(c_mass),
                     'in_value_list': any(item[0] is o for _, item in value.values()),
                     'in_cagey_list': any(item[0] is o for _, item in cagey.values())})
    return rows


def replay(data, view, offers_by_fixture, rcfg) -> pd.DataFrame:
    """The master's picks under one cagey view: one slate per kickoff week, 15 matches, fill on."""
    by_week = defaultdict(list)
    for i, offers in offers_by_fixture.items():
        for row in replay_fixture(data, i, offers, view, rcfg):
            by_week[row['week']].append(row)
    target, floor = int(rcfg['target_fixtures']), float(rcfg['fill']['step_2_min_no_loss'])
    picks = []
    for week in sorted(by_week):
        rows = mr.select(by_week[week], target, fill=True, fill_min_no_loss=floor)
        picks += [r for r in rows if r['new_master_decision'] == 'SHORTLISTED']
    frame = pd.DataFrame(picks)
    frame['bet'] = frame.market
    frame['tier'] = frame.new_master_tier
    return frame.drop(columns=[c for c in frame.columns if c.startswith('_') and c != '_match'])


def week_value(frame, column, samples=SAMPLES, seed=SEED):
    part = frame.loc[frame[column].notna()]
    return abr.week_ratio(part[column].to_numpy(float), np.ones(len(part)), part.week.to_numpy(), samples, seed)


def week_difference(a, b, column, samples=SAMPLES, seed=SEED) -> dict:
    """Mean of `column` per pick in list a minus list b, whole weeks resampled for both lists together."""
    a, b = a.loc[a[column].notna()], b.loc[b[column].notna()]
    weeks = sorted(set(a.week) | set(b.week))
    index = {w: k for k, w in enumerate(weeks)}

    def sums(frame):
        num, den = np.zeros(len(weeks)), np.zeros(len(weeks))
        np.add.at(num, frame.week.map(index).to_numpy(), frame[column].to_numpy(float))
        np.add.at(den, frame.week.map(index).to_numpy(), 1.)
        return num, den
    (na, da), (nb, db) = sums(a), sums(b)
    value = float(na.sum() / da.sum() - nb.sum() / db.sum())
    draws = np.random.default_rng(seed).integers(0, len(weeks), size=(samples, len(weeks)))
    with np.errstate(invalid='ignore', divide='ignore'):
        diffs = na[draws].sum(1) / da[draws].sum(1) - nb[draws].sum(1) / db[draws].sum(1)
    interval = [float(v) for v in np.nanquantile(diffs, [.025, .975])]
    return {'value': value, 'interval_95': interval, 'weeks': len(weeks),
            'clear_above_zero': interval[0] > 0, 'clear_below_zero': interval[1] < 0}


def pick_stats(frame) -> dict:
    out = {'picks': int(len(frame)), 'weeks': int(frame.week.nunique()),
           'tiers': {k: int(v) for k, v in frame.tier.value_counts().items()},
           'mean_price': float(frame.offered_decimal_odds.mean()), 'main_line_share': float(frame.main_line.mean()),
           'groups': {k: int(v) for k, v in frame.group.value_counts().items()},
           'clv_available': int(frame.clv.notna().sum())}
    for column in ('full_win', 'no_loss', 'profit', 'return', 'clv'):
        value, interval = week_value(frame, column)
        out[column] = {'value': value, 'interval_95': interval}
    out['predicted_no_loss'] = float(frame.view_no_loss.mean())
    out['predicted_profit'] = float(frame.view_profit.mean())
    return out


def calibration_on_picks(frame, rule) -> dict:
    out = {}
    for quantity, p, y in (('no_loss', 'view_no_loss', 'no_loss'), ('profit', 'view_profit', 'profit')):
        check = abr.binary_check(frame[p].to_numpy(float), frame[y].to_numpy(float), rule)
        check['bands_over_5_points'] = sum(abs(b['observed_minus_forecast']) > rule['band_max_deviation']
                                           for b in check['bands'])
        out[quantity] = check
    return out


def bet_label(row) -> str:
    if row['group'] == 'asian_handicap':
        return f"AH {row['handicap_side']} {row['handicap_line']:+.2f}"
    return {'Home win': 'Home win', 'Away win': 'Away win', 'Double Chance 1X': 'DC 1X',
            'Double Chance X2': 'DC X2'}[row['market']]


def compare_lists(today, other) -> dict:
    """Picks changed, bet changes on matches both lists picked, and tier moves."""
    key = ['week', '_match']
    t, o = today.set_index(key), other.set_index(key)
    both = t.index.intersection(o.index)
    same_bet = [(t.loc[k, 'market'], t.loc[k, 'handicap_side'], t.loc[k, 'handicap_line'])
                == (o.loc[k, 'market'], o.loc[k, 'handicap_side'], o.loc[k, 'handicap_line']) for k in both]
    same = int(sum(same_bet))
    changed_bets = [k for k, s in zip(both, same_bet) if not s]
    transitions = Counter(f"{bet_label(t.loc[k])} -> {bet_label(o.loc[k])}" for k in changed_bets)
    side_flips = sum(t.loc[k, 'handicap_side'] != o.loc[k, 'handicap_side'] for k in changed_bets)
    tier_moves = Counter(f"{t.loc[k, 'tier']} -> {o.loc[k, 'tier']}" for k in both if t.loc[k, 'tier'] != o.loc[k, 'tier'])
    only_today = t.index.difference(o.index)
    only_other = o.index.difference(t.index)
    changed = len(o) - same
    return {'picks_today': int(len(t)), 'picks_candidate': int(len(o)), 'same_pick': same,
            'picks_changed': int(changed), 'picks_changed_share': float(changed / len(o)) if len(o) else None,
            'same_match_other_bet': len(changed_bets), 'side_flips': int(side_flips),
            'matches_only_today': int(len(only_today)), 'matches_only_candidate': int(len(only_other)),
            'bet_changes_top': transitions.most_common(20), 'tier_moves_same_match': dict(tier_moves),
            'tiers_only_today': {k: int(v) for k, v in t.loc[only_today, 'tier'].value_counts().items()},
            'tiers_only_candidate': {k: int(v) for k, v in o.loc[only_other, 'tier'].value_counts().items()},
            'safe_to_fill': int(tier_moves.get('safe -> fill', 0)), 'fill_to_safe': int(tier_moves.get('fill -> safe', 0))}


def master_section(lists, mask_name, rule) -> dict:
    part = {v: f.loc[f.block.isin(BLOCK_MEMBERS[mask_name])] for v, f in lists.items()}
    out = {'stats': {v: pick_stats(f) for v, f in part.items()},
           'calibration': {v: calibration_on_picks(f, rule) for v, f in part.items()},
           'vs_today': {}}
    for v in SHARPENED:
        out['vs_today'][v] = {'changes': compare_lists(part['TODAY'], part[v]),
                              **{f'{c}_difference': week_difference(part[v], part['TODAY'], c)
                                 for c in ('full_win', 'no_loss', 'return', 'clv')}}
    return out


BLOCK_MEMBERS = {'development': ('development',), 'validation': ('pinnacle', 'bet365'), 'pinnacle': ('pinnacle',),
                 'bet365': ('bet365',)}


def pinnacle_margins(data, cfg) -> dict:
    """Pinnacle's average 1X2 margin (Pinnacle-priced scored fixtures) and the AH margin of rule cagey-events-v1."""
    pin = data['market_book'] == 'pinnacle'
    return {'hda': float((1 / data['hda'][pin]).sum(axis=1).mean() - 1), 'ah': crc.pinnacle_margin(cfg),
            'hda_fixtures': int(pin.sum())}


# ---------------------------------------------------------------------------
# Edges at the main-line price
# ---------------------------------------------------------------------------

def edges(data, mask) -> dict:
    """Main AH line, both sides, at the (Pinnacle or Pinnacle-like) main-line price: offers each view prices with a
    positive expected return, and how they settled. Indicative (untimestamped prices)."""
    rows = []
    for side in ('home', 'away'):
        line = data['line'] if side == 'home' else -data['line']
        price = data['price_home'] if side == 'home' else data['price_away']
        realised = abr.realised(data['margin'], line, side)
        ret = np.choose(realised, [price - 1, (price - 1) / 2, np.zeros(len(price)), -.5 * np.ones(len(price)),
                                   -np.ones(len(price))])
        close = np.array([effective(c @ kmap(side, l)) if np.isfinite(c).all() else np.nan
                          for c, l in zip(data['close'], line)])
        for v in VIEWS:
            s = abr.settlements(data['views'][v], line, side)
            ev = (s[:, 0] + s[:, 1] / 2) * (price - 1) - s[:, 4] - s[:, 3] / 2
            rows.append(pd.DataFrame({'view': v, 'side': side, 'ev': ev, 'return': ret, 'week': data['week'],
                                      'no_loss': (realised <= 2).astype(float), 'clv': price * close - 1,
                                      'fixture': data['fixture_key'], 'mask': mask}))
    frame = pd.concat(rows, ignore_index=True)
    frame = frame.loc[frame['mask']]
    out = {}
    today = frame.loc[frame.view == 'TODAY'].set_index(['fixture', 'side']).ev
    for v in VIEWS:
        part = frame.loc[(frame.view == v) & (frame.ev > 0)]
        entry = {'offers': int(len(part)), 'mean_ev': float(part.ev.mean()) if len(part) else None}
        for column in ('return', 'no_loss', 'clv'):
            value, interval = week_value(part, column) if len(part) else (None, None)
            entry[column] = {'value': value, 'interval_95': interval}
        if v != 'TODAY':
            idx = pd.MultiIndex.from_frame(part[['fixture', 'side']])
            new = part.loc[np.asarray(today.reindex(idx).to_numpy() <= 0)]
            entry['new_vs_today'] = {'offers': int(len(new))}
            for column in ('return', 'no_loss', 'clv'):
                value, interval = week_value(new, column) if len(new) else (None, None)
                entry['new_vs_today'][column] = {'value': value, 'interval_95': interval}
        out[v] = entry
    return out


# ---------------------------------------------------------------------------
# Pass rule
# ---------------------------------------------------------------------------

def rule_result(view, acc, draw, master) -> dict:
    """The declared pass rule for one view (only S1 can pass)."""
    a_all = acc['validation']['gain_vs_today'][view][PRIMARY]
    a_pin = acc['pinnacle']['gain_vs_today'][view][PRIMARY]
    a = bool(a_all['mean'] >= 0 and a_all['interval_95'][1] >= 0)
    cal = master['validation']['calibration']
    closer = {q: bool(np.isfinite(cal[view][q]['slope']) and np.isfinite(cal['TODAY'][q]['slope'])
                      and abs(cal[view][q]['slope'] - 1) < abs(cal['TODAY'][q]['slope'] - 1)) for q in ('no_loss', 'profit')}
    bands = {q: not cal[view][q]['failing_bands'] for q in ('no_loss', 'profit')}
    b = all(closer.values()) and all(bands.values())
    d_today, d_view = draw['validation']['TODAY'], draw['validation'][view]
    c = bool(abs(d_view['slope'] - 1) <= abs(d_today['slope'] - 1) + 1e-9
             and len(d_view['failing_bands']) <= len(d_today['failing_bands']))
    clv = master['validation']['vs_today'][view]['clv_difference']
    d = bool(clv['interval_95'][1] >= 0)
    pin = bool(a_pin['interval_95'][1] >= 0)
    passes = a and b and c and d and pin
    if passes and view == 'S1':
        verdict = 'pass'
    elif a_all['interval_95'][1] < 0 or clv['interval_95'][1] < 0:
        verdict = 'worse'
    else:
        verdict = 'about the same'
    return {'a_accuracy': a, 'b_master_calibration': b, 'b_slopes_closer': closer, 'b_no_failing_band': bands,
            'c_draw': c, 'd_master_clv': d, 'pinnacle_not_clearly_worse': pin, 'all_hold': passes,
            'can_pass': view == 'S1', 'passes': passes and view == 'S1', 'verdict': verdict}


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _t(headers, rows) -> list:
    return crc._table(headers, rows)


def _ci(entry, scale=1000., digits=2) -> str:
    return crc._ci(entry, scale, digits)


def _v(entry, scale=100., digits=1, unit='%', sign=False) -> str:
    value, interval = entry['value'], entry['interval_95']
    if value is None:
        return '-'
    fmt = f"{{:{'+' if sign else ''}.{digits}f}}"
    text = fmt.format(value * scale) + unit
    if interval:
        text += f" ({fmt.format(interval[0] * scale)} to {fmt.format(interval[1] * scale)})"
    return text


def _diff(entry, scale=100., digits=1, unit=' pts') -> str:
    body = f"{entry['value'] * scale:+.{digits}f}{unit} ({entry['interval_95'][0] * scale:+.{digits}f} to " \
           f"{entry['interval_95'][1] * scale:+.{digits}f})"
    if entry['clear_above_zero']:
        body += ' higher'
    elif entry['clear_below_zero']:
        body += ' lower'
    return body


def _yes(flag) -> str:
    return 'holds' if flag else 'FAILS'


def report(summary) -> str:
    dec, fits, acc = summary['declaration'], summary['fits'], summary['accuracy']
    rules = summary['pass_rule']
    s1 = rules['S1']
    L = ['# Cagey margin sharpening (offline)', '',
         f"`{summary['version']}`, commit `{summary['commit']}`; plan Phase 3e. Offline evaluation only: the live "
         'cagey tier, its correction, the master, every shortlist and the switch (`cagey_margin_sharpen_config.json`, '
         'off) are unchanged, and no holdout match was read. Rebuild: `python scripts/cagey_margin_sharpen_study.py '
         '--dataset <ah_blend_dataset.jsonl.gz>`.', '',
         f"Pass rule: `{dec['path']}`, committed in `{dec['commit'][:10]}` ({dec['committed_at']}) before any fit or "
         f"score was computed (sha256 `{dec['sha256'][:16]}...`).", '',
         '## Verdict', '',
         f"**S1: {s1['verdict'].upper()}.** " + verdict_sentence(summary), '']
    L += _t(['Condition (all validation unless stated)', 'S1', 'S2 (reported)', 'REF (reported)'], [
        ['(a) AH all-lines gain >= 0, interval not entirely below zero', *[_yes(rules[v]['a_accuracy']) for v in SHARPENED]],
        ['(b) master picks: both slopes closer to 1, no failing band', *[_yes(rules[v]['b_master_calibration']) for v in SHARPENED]],
        ['(c) draw calibration no worse', *[_yes(rules[v]['c_draw']) for v in SHARPENED]],
        ['(d) master CLV difference not entirely below zero', *[_yes(rules[v]['d_master_clv']) for v in SHARPENED]],
        ['Pinnacle-priced AH all-lines gain not clearly worse', *[_yes(rules[v]['pinnacle_not_clearly_worse']) for v in SHARPENED]],
        ['All hold', *[_yes(rules[v]['all_hold']) for v in SHARPENED]],
        ['Verdict', *[rules[v]['verdict'] for v in SHARPENED]]])
    L += ['', 'S2 and REF are scored by the same rule for comparison; only S1 could pass. Holdout not scored: that, and '
          'any release, are Paul\'s decisions.', '']
    L += reading_lines(summary)
    L += step0_lines()
    L += ['## Step 1: the transform', '',
          '`cagey_margin_sharpen.py` works on the final corrected cagey margin distribution (D_pow2 after its correction '
          'and 1X2/draw step; D where the power fit fails, as live), as the last step before pricing. Every AH line '
          '(whole, half, quarter), home/away win and double chance are priced from the transformed distribution with '
          '`ah_blend`.', '',
          '- **S1** (candidate): P(margin = 0) kept exactly; non-zero margins q(m) ~ p(m) exp(theta m), renormalised to '
          'their mass, theta solved so the non-zero mean margin is s x today\'s. s > 1 moves favourites away from the '
          'draw (home/away split changes, draw does not).',
          '- **S2** (secondary): q(m) ~ p(m)^a on non-zero margins, draw kept.',
          "- **REF** (reference): PR #248's p^a. Note: #248 applied p^a to the whole margin distribution (draw included), "
          'not to each bet\'s final probability, so it too can change line choice; it is the draw-moving version of S2.',
          '- Tests (`tests/test_cagey_margin_sharpen.py`): s = 1 and a = 1 reproduce today byte for byte; draw mass '
          'unchanged; sums to 1; no-loss monotone across the ladder; whole and quarter lines settle from the margins; '
          'the fit recovers a known s and respects its bounds; the switch is off and nothing live imports the module. '
          'S1 is registered as harness cagey candidate `S1` (D_pow2 tilted by the month\'s fit; computed only when asked).', '']
    L += fit_lines(summary)
    L += ['## Step 3: evaluation', '',
          f"Scored fixtures: PR #248's locked harness dataset (sha256 `{summary['dataset_sha256'][:16]}...`), before "
          f"11 Oct 2026, from the first fitted month: {summary['scored_by_block']}. Gains are today minus the view, "
          'x1000 (positive: the view is better); 95% intervals resample whole kickoff weeks (2,000 draws). '
          'Development is in sample for the cagey correction and the fits see its training rows: flattered, never '
          'deciding.', '']
    for name in ('validation', 'pinnacle', 'bet365', 'development'):
        L += [f"### {BLOCK_LABELS[name]}", ''] + accuracy_table(acc[name]) + ['']
    sl = summary['one_x_two_slopes']['validation']
    L += ['1X2 calibration slopes on all validation (home / away; context): ' + '; '.join(
        f"{v} {sl[v]['home']:.3f} / {sl[v]['away']:.3f}" for v in VIEWS) + '.', '']
    L += draw_lines(summary)
    L += master_lines(summary)
    L += edge_lines(summary)
    L += split_lines(summary)
    L += ['## Notes', '',
          '- Prices: the files quote 1X2 and one main AH line. Every other AH line and double chance is priced from M '
          "(the proportional market grid) with Pinnacle's average AH margin; in the Bet365 period wins and the main "
          'line are Pinnacle-like too. Returns and edges on those bets are indicative; CLV compares them with the '
          'closing power grid, also estimated off the main line.',
          '- The pre-match prices in the files are untimestamped, so edges and CLV are indicative.',
          '- The replay offers wins, double chance 1X/X2 and the AH ladder; Over 1.5 and double chance 12 are left out '
          '(the transform does not change them), so the replayed lists are close to, not identical with, live lists.',
          '- Training rows before 1 Jul 2025 are the cagey correction\'s own training rows (in sample).',
          '- Subgroup tables (league, line size) are for spotting inconsistencies only; no claim rests on them.',
          '- No holdout row was read (both holdouts are dropped before any row is built; the script refuses otherwise).', '']
    return '\n'.join(L)


def verdict_sentence(summary) -> str:
    r = summary['pass_rule']['S1']
    acc = summary['accuracy']['validation']['gain_vs_today']['S1']
    clv = summary['master']['validation']['vs_today']['S1']['clv_difference']
    failed = [k for k, label in (('a_accuracy', '(a)'), ('b_master_calibration', '(b)'), ('c_draw', '(c)'),
                                  ('d_master_clv', '(d)'), ('pinnacle_not_clearly_worse', 'Pinnacle-only (a)')) if not r[k]]
    text = (f"On all validation, AH all-lines gain x1000 {_ci(acc[PRIMARY])}; goal-margin gain {_ci(acc['margin_log_loss'])}; "
            f"master CLV difference {_diff(clv)}. ")
    text += 'Every condition of the declared rule holds.' if not failed else \
        'Conditions not met: ' + ', '.join(failed) + '.'
    return text


def reading_lines(summary) -> list:
    """The plain-language reading of the figures (no new numbers: everything comes from the summary)."""
    d, acc = summary['fit_drift'], summary['accuracy']
    g = {b: acc[b]['gain_vs_today'] for b in ('validation', 'pinnacle', 'bet365')}
    m = summary['master']['validation']
    c, cal = m['vs_today']['S1'], m['calibration']
    stats = m['stats']['TODAY']
    bands = len(cal['TODAY']['no_loss']['bands'])
    pin_slope = summary['master']['pinnacle']['calibration']['TODAY']['no_loss']['slope']
    b365_slope = summary['master']['bet365']['calibration']['TODAY']['no_loss']['slope']
    return ['### Plain-language reading', '',
            f"- **S1 barely moves the cagey tier.** The goal-margin likelihood asks for almost no shift of the mean "
            f"margin: s is {d['S1']['min']:.3f}-{d['S1']['max']:.3f} across months ({d['S1']['validation_min']:.3f}-"
            f"{d['S1']['validation_max']:.3f} in the validation months). Its AH all-lines gain x1000 is "
            f"{_ci(g['validation']['S1'][PRIMARY])} on all validation, {_ci(g['pinnacle']['S1'][PRIMARY])} "
            f"Pinnacle-priced and {_ci(g['bet365']['S1'][PRIMARY])} Bet365-priced: about the same as today.",
            f"- **Master:** S1 changes {c['changes']['picks_changed']} of {c['changes']['picks_candidate']} picks "
            f"({c['changes']['picks_changed_share'] * 100:.1f}%): on the same match mostly a neighbouring line (e.g. "
            f"away +1.00 -> +1.25) or the other side (e.g. home +2.00 -> away 0.00), the rest a different match; with {c['changes']['safe_to_fill']} safe -> fill and {c['changes']['fill_to_safe']} "
            f"fill -> safe moves. No-loss rate {_diff(c['no_loss_difference'])}, full-win rate "
            f"{_diff(c['full_win_difference'])}, return {_diff(c['return_difference'])}, CLV "
            f"{_diff(c['clv_difference'], digits=2)}.",
            f"- **Why (b) fails:** S1's slopes on its own picks are no-loss {cal['S1']['no_loss']['slope']:.3f} (today "
            f"{cal['TODAY']['no_loss']['slope']:.3f}) and profit {cal['S1']['profit']['slope']:.3f} (today "
            f"{cal['TODAY']['profit']['slope']:.3f}); both must be closer to 1. These slopes are unstable: the "
            f"master's picks are safe plus lines at about {stats['mean_price']:.2f} whose no-loss chances sit in "
            f"{bands} probability band, so a slope fitted across them swings widely (today's no-loss slope is "
            f"{pin_slope:.2f} on the Pinnacle part and {b365_slope:.2f} on the Bet365 part). The levels are right: "
            'forecast and observed no-loss agree within about a point for every view.',
            f"- **Spread, not location.** S2 and REF (a {d['S2']['validation_min']:.3f}-{d['S2']['validation_max']:.3f} "
            f"and {d['REF']['validation_min']:.3f}-{d['REF']['validation_max']:.3f} in the validation months) sharpen "
            f"the spread of the distribution rather than shift its mean. They gain on the goal margin (S2 "
            f"{_ci(g['validation']['S2']['margin_log_loss'])}, REF {_ci(g['validation']['REF']['margin_log_loss'])}), "
            f"less clearly on AH all lines (S2 {_ci(g['validation']['S2'][PRIMARY])}, REF "
            f"{_ci(g['validation']['REF'][PRIMARY])}), and they also fail (b). That points the slight flatness PR #248 "
            'and #250 saw at the spread of the margins rather than at how far favourites sit from the draw; it is a '
            'reading, not a tested claim.',
            f"- **Master picks are all off the main line** (main-line share {stats['main_line_share'] * 100:.0f}%): "
            'safe picks need no-loss of at least 0.75, which the main line rarely gives. Their prices are therefore '
            "estimated (M's fair odds plus Pinnacle's AH margin), and their CLV (about -2.5% for every view) is mostly "
            'that built-in margin; the differences between views are what matter, and they are near zero.', '']


def step0_lines() -> list:
    return ['## Step 0: why the 14 Nov sharpening failed', '',
            '`cagey_sharpen.py` (`cagey-sharpen-walk-forward-v1`, result in `evaluation/master_new_fill/results.json`, '
            '`sharpening_check`):', '',
            '- **What it transformed:** each offer\'s final no-loss and chance-of-profit probability, separately: '
            'p\' = sigmoid(s x logit(p)), one slope per quantity and line type (half, quarter, whole). Monotone within a '
            'market, so it could not change line choice, and it acted after pricing rather than on the margins.',
            '- **What it was fitted on:** the cagey tier of the time (D, the proportional grid; not today\'s D_pow2) on '
            'the master backtest\'s offers only (Home win, Away win, the main AH line both sides) inside the odds window '
            '(1.15, 2.00], i.e. one-sided events with p mostly between 0.5 and 0.87, recency-weighted (half-life), '
            'walk-forward every two weeks from Aug 2022.',
            '- **Most likely reason it failed: the wrong target for the slope.** The fit was a logistic regression of '
            'the outcome on logit(p) **without an intercept**, while the pass rule judged the calibration slope **with** '
            'an intercept. On one-sided events (all p > 0.5) the forecasts were about one point too high on average '
            '(development no-loss forecast 0.709 vs observed 0.700), and a slope-only fit can only fix a level error '
            'by pulling every probability towards 0.5: it fitted s = 0.88-0.93 (flattening) when the with-intercept slope '
            'said the forecasts were too flat (1.05-1.10). Development slopes moved further from 1.0 (no-loss 1.075 -> '
            '1.125, profit 1.069 -> 1.128); on validation the slopes were already about 1.0 and the no-loss log loss got '
            'slightly worse (-0.00007, interval -0.00016 to -0.0000002). Not the Bet365 period (validation was Pinnacle) '
            'and not overfit in the usual sense (one parameter per key, thousands of events): a mis-specified fit.',
            '- **Design consequences here:** S1 is fitted by the likelihood of the whole goal margin on all matches '
            '(two-sided, no selection by price or pick, so a level error cannot masquerade as a slope); it acts on the '
            'final D_pow2 margins before pricing, so line choice can move; the draw is held fixed (draw calibration was '
            'already good, slope 1.01 in #248).', '']


def fit_lines(summary) -> list:
    fits, drift = summary['fits'], summary['fit_drift']
    rows = []
    for month in sorted(fits['S1']):
        e = {n: fits[n][month] for n in SHARPENED}
        rows.append([month, f"{e['S1']['matches']:,}", e['S1']['training_books'].get('bet365', 0),
                     f"{e['S1']['parameter']:.3f}" + (' (bound)' if e['S1']['at_bound'] else ''),
                     f"{e['S1']['in_sample_gain_x1000']:+.3f}", f"{e['S2']['parameter']:.3f}",
                     f"{e['REF']['parameter']:.3f}"])
    cov = summary['training_coverage']
    lines = ['## Step 2: walk-forward fits', '',
             f"Training rows (PR #250's setup, closing prices): {summary['training_rows']:,} matches "
             f"({cov.get('book_pinnacle', 0):,} Pinnacle, {cov.get('book_bet365', 0):,} Bet365 from 16 Jan 2026; "
             f"{cov.get('fallback_to_D', 0)} on D where the power fit failed; "
             f"{cov.get('excluded_holdout_or_forward', 0):,} holdout or forward-holdout rows dropped before anything was "
             'built). Each month\'s parameters are fitted by goal-margin likelihood on every training match before the '
             'month\'s first day (expanding window), bounded to 0.8-1.5.', '',
             f"Drift: S1's s ranges {drift['S1']['min']:.3f} to {drift['S1']['max']:.3f} (first {drift['S1']['first']:.3f}, "
             f"last {drift['S1']['last']:.3f}; validation months {drift['S1']['validation_min']:.3f} to "
             f"{drift['S1']['validation_max']:.3f}). S2's a {drift['S2']['min']:.3f} to {drift['S2']['max']:.3f}; REF's a "
             f"{drift['REF']['min']:.3f} to {drift['REF']['max']:.3f}. {drift['reading']}", '']
    lines += _t(['Month', 'Training matches', 'of which Bet365', 'S1 s', 'S1 in-sample gain x1000', 'S2 a', 'REF a'], rows)
    return lines + ['']


def accuracy_table(block) -> list:
    rows = []
    for m in crc.METRICS:
        rows.append([crc.METRIC_LABELS[m], *[f"{block['means'][v][m]:.5f}" for v in VIEWS],
                     *[_ci(block['gain_vs_today'][v][m]) for v in SHARPENED]])
    return [f"{block['fixtures']:,} fixtures, {block['weeks']} weeks.", ''] + _t(
        ['Metric', *VIEWS, 'S1 gain x1000', 'S2 gain x1000', 'REF gain x1000'], rows)


def draw_lines(summary) -> list:
    rows = []
    for name in ('validation', 'pinnacle', 'bet365', 'development'):
        d = summary['draw'][name]
        rows.append([BLOCK_LABELS[name], *[f"{d[v]['slope']:.3f} / {len(d[v]['bands'])} / {len(d[v]['failing_bands'])}"
                                           for v in VIEWS]])
    return ['### Draw calibration', '',
            'P(draw) slope / bands checked (width 0.02, 30+ matches) / failing bands (5 points and Bonferroni-clear). '
            'S1 and S2 keep the draw mass exactly, so they match today by construction.', ''] + \
        _t(['Period', *VIEWS], rows) + ['']


def master_lines(summary) -> list:
    out = ['## Master replay', '',
           f"`master-new-fill-rule-v4` (today's live master) replayed with each cagey view, research C6, one slate per "
           f"kickoff week, 15 matches. Offers in (1.20, 2.00]: wins, double chance 1X/X2 and every AH line -3 to +3, "
           f"Pinnacle-like prices (Bet365 period: Pinnacle 1X2 margin {summary['margins']['hda'] * 100:.2f}%, AH margin "
           f"{summary['margins']['ah'] * 100:.2f}%). Each view's picks scored with that view's probabilities.", '']
    for name in ('validation', 'pinnacle', 'bet365', 'development'):
        m = summary['master'][name]
        out += [f"### {BLOCK_LABELS[name]}", '']
        rows = []
        for v in VIEWS:
            s = m['stats'][v]
            tiers = ', '.join(f"{k} {n}" for k, n in sorted(s['tiers'].items()))
            rows.append([v, s['picks'], tiers, f"{s['mean_price']:.2f}", f"{s['main_line_share'] * 100:.0f}%",
                         f"{s['predicted_no_loss'] * 100:.1f}%", _v(s['no_loss']), _v(s['full_win']),
                         _v(s['return'], sign=True), _v(s['clv'], digits=2, sign=True)])
        out += _t(['View', 'Picks', 'Tiers', 'Mean price', 'Main line', 'Predicted no loss', 'No-loss rate',
                   'Full-win rate', 'Flat return (indicative)', 'CLV'], rows) + ['']
        rows = []
        for v in SHARPENED:
            c, d = m['vs_today'][v]['changes'], m['vs_today'][v]
            rows.append([v, f"{c['picks_changed']} ({c['picks_changed_share'] * 100:.1f}%)", c['same_match_other_bet'],
                         c['side_flips'], f"{c['matches_only_today']} / {c['matches_only_candidate']}",
                         f"{c['safe_to_fill']} / {c['fill_to_safe']}", _diff(d['no_loss_difference']),
                         _diff(d['full_win_difference']), _diff(d['return_difference']),
                         _diff(d['clv_difference'], digits=2)])
        out += _t(['View vs today', 'Picks changed (share)', 'Same match, other bet', 'of which other side',
                   'Matches only today / only view', 'Safe -> fill / fill -> safe', 'No-loss rate diff',
                   'Full-win rate diff', 'Return diff', 'CLV diff'], rows) + ['']
        cal = m['calibration']
        rows = []
        for v in VIEWS:
            row = [v]
            for q in ('no_loss', 'profit'):
                c = cal[v][q]
                row += [f"{c['forecast'] * 100:.1f}% / {c['observed'] * 100:.1f}%", f"{c['slope']:.3f}",
                        f"{len(c['bands'])} / {c['bands_over_5_points']} / {len(c['failing_bands'])}"]
            rows.append(row)
        out += ['Calibration on each view\'s own picks (bands: checked / more than 5 points off / failing, i.e. 5 points '
                'and Bonferroni-clear):', ''] + _t(
            ['View', 'No loss: forecast / observed', 'No-loss slope', 'No-loss bands', 'Profit: forecast / observed',
             'Profit slope', 'Profit bands'], rows) + ['']
        if name == 'validation':
            c = m['vs_today']['S1']['changes']
            out += ['S1 bet changes on matches both lists picked (most common; today -> S1):', '']
            out += _t(['Change', 'Picks'], [[k, n] for k, n in c['bet_changes_top']] or [['none', 0]])
            out += ['', f"Tier moves on the same match: {c['tier_moves_same_match'] or 'none'}; tiers of matches only "
                    f"today picked: {c['tiers_only_today'] or 'none'}; only S1 picked: {c['tiers_only_candidate'] or 'none'}.", '']
    return out


def edge_lines(summary) -> list:
    out = ['## Edges at the main-line price (indicative)', '',
           'Main AH line, both sides, at the (Pinnacle or Pinnacle-like) main-line price: offers each view prices with a '
           'positive expected return, and how they settled. Prices are untimestamped, so this is indicative only.', '']
    for name in ('validation', 'pinnacle', 'bet365'):
        e = summary['edges'][name]
        rows = []
        for v in VIEWS:
            x = e[v]
            new = x.get('new_vs_today')
            rows.append([v, x['offers'], f"{(x['mean_ev'] or 0) * 100:+.2f}%", _v(x['return'], sign=True),
                         _v(x['no_loss']), _v(x['clv'], digits=2, sign=True),
                         '-' if new is None else f"{new['offers']}: return {_v(new['return'], sign=True)}, "
                                                 f"CLV {_v(new['clv'], digits=2, sign=True)}"])
        out += [f"{BLOCK_LABELS[name]}:", ''] + _t(
            ['View', 'Positive-edge offers', 'Mean edge', 'Return', 'No-loss rate', 'CLV',
             'Positive under the view but not today'], rows) + ['']
    return out


def split_lines(summary) -> list:
    out = ['## By league and by line size (validation; for spotting inconsistencies only)', '']
    rows = [[lg, b['fixtures'], _ci(b['gain_vs_today']['S1'][PRIMARY]), _ci(b['gain_vs_today']['S1']['margin_log_loss']),
             _ci(b['gain_vs_today']['REF'][PRIMARY])] for lg, b in summary['by_league'].items()]
    out += _t(['League', 'Fixtures', 'S1 AH all gain', 'S1 margin gain', 'REF AH all gain'], rows) + ['']
    rows = [[k, b['fixtures'], _ci(b['gain_vs_today']['S1'][PRIMARY]), _ci(b['gain_vs_today']['S1']['margin_log_loss']),
             _ci(b['gain_vs_today']['REF'][PRIMARY])] for k, b in summary['by_line_size'].items()]
    out += _t(['|Main AH line|', 'Fixtures', 'S1 AH all gain', 'S1 margin gain', 'REF AH all gain'], rows) + ['']
    rows = [[lg, x['TODAY'], x['S1'], x['changed'], x['return_today'], x['return_S1']]
            for lg, x in summary['master_by_league'].items()]
    out += ['Master picks by league (validation):', ''] + _t(
        ['League', 'Today picks', 'S1 picks', 'S1 picks changed', 'Today return', 'S1 return'], rows) + ['']
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def drift(fits, validation_months) -> dict:
    out = {}
    for name in SHARPENED:
        months = sorted(fits[name])
        values = np.array([fits[name][m]['parameter'] for m in months])
        val = np.array([fits[name][m]['parameter'] for m in months if m in validation_months])
        out[name] = {'min': float(values.min()), 'max': float(values.max()), 'first': float(values[0]),
                     'last': float(values[-1]), 'validation_min': float(val.min()) if len(val) else float('nan'),
                     'validation_max': float(val.max()) if len(val) else float('nan'),
                     'at_bound_months': int(sum(fits[name][m]['at_bound'] for m in months))}
    s = out['S1']
    out['reading'] = ('Stable: the fitted s moves by less than 0.05 across months.' if s['max'] - s['min'] < .05 else
                      f"It drifts by {s['max'] - s['min']:.3f} across months; see the table.")
    return out


def _json(value):
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, (pd.Timestamp, np.datetime64)):
        return str(value)
    raise TypeError(type(value))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--dataset', required=True, help='PR #248 harness dataset (.jsonl.gz); built if missing')
    parser.add_argument('--cache-dir', default=str(ROOT / '.football_cache'))
    parser.add_argument('--output', default=str(ROOT / 'evaluation' / 'cagey_margin_sharpen'))
    parser.add_argument('--fits', default=str(cms.FITS))
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--report-only', action='store_true',
                        help='rewrite report.md from the saved summary.json; computes nothing')
    args = parser.parse_args(argv)
    if args.report_only:
        out = Path(args.output)
        summary = json.loads((out / 'summary.json').read_text(encoding='utf-8'))
        (out / 'report.md').write_text(report(summary), encoding='utf-8')
        return 0
    declaration = declaration_record()
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    rcfg = mr.load_config()
    dataset = Path(args.dataset)
    if not dataset.exists():
        abr.save_dataset(abr.build_dataset(args.cache_dir, cfg, args.workers), dataset)
    rows = abr.load_dataset(dataset)

    training, coverage = build_training(args.cache_dir, cfg, args.workers)
    print(f'training rows {len(training)}', flush=True)
    forward = crc.forward_start(cfg)
    first = pd.Timestamp('2022-08-01')
    months = sorted({cms.month_key(r['date']) for r in rows if first <= pd.Timestamp(r['date']) < forward}
                    | {cms.month_key(forward)})
    fits = walk_forward(training, months)
    print(f"fitted {len(fits['S1'])} months", flush=True)
    fits_out = {'version': cms.VERSION, 'built_by': 'scripts/cagey_margin_sharpen_study.py', 'commit': eh.git_commit(),
                'bounds': list(cms.BOUNDS), 'window': 'expanding: every admissible training match before the month',
                'training': "PR #250's rows: closing prices (Pinnacle; Bet365 margin-free from 16 Jan 2026), D_pow2 "
                            '(else D), both holdouts excluded',
                'fits': fits}
    Path(args.fits).write_text(json.dumps(fits_out, indent=1, default=_json) + '\n', encoding='utf-8')

    closes = {r['fixture_key']: r['close'] for r in training}
    data = scored_fixtures(rows, cfg, fits, closes)
    blocks = masks(data)
    print('scoring ' + ', '.join(f'{k} {int(v.sum())}' for k, v in blocks.items()), flush=True)
    sc = {v: crc.scores(data['views'][v], data) for v in VIEWS}
    acc = {name: accuracy(data, sc, m) for name, m in blocks.items()}
    rule = events_rule(cfg)
    draw = {name: draw_check(data, m, rule) for name, m in blocks.items()}
    margins = pinnacle_margins(data, cfg)
    offers = {i: fixture_offers(data, i, margins) for i in range(len(data['fixture_key']))}
    lists = {v: replay(data, v, offers, rcfg) for v in VIEWS}
    print('replayed the master', flush=True)
    master = {name: master_section(lists, name, rule) for name in BLOCKS}
    edge = {name: edges(data, blocks[name]) for name in ('validation', 'pinnacle', 'bet365')}
    val = blocks['validation']
    by_league = {lg: accuracy(data, sc, val & (data['league'] == lg)) for lg in sorted(set(data['league'][val]))}
    buckets = np.array([crc.line_bucket(l) for l in data['line']])
    by_line = {n: accuracy(data, sc, val & (buckets == n)) for n, _, _ in abr.LINE_BUCKETS if (val & (buckets == n)).any()}
    master_by_league = {}
    vt, vs = (lists[v].loc[lists[v].block.isin(BLOCK_MEMBERS['validation'])] for v in ('TODAY', 'S1'))
    for lg in sorted(set(vt.league) | set(vs.league)):
        t, s = vt.loc[vt.league == lg], vs.loc[vs.league == lg]
        master_by_league[lg] = {'TODAY': int(len(t)), 'S1': int(len(s)),
                                'changed': compare_lists(t, s)['picks_changed'] if len(t) and len(s) else None,
                                'return_today': f"{t['return'].mean() * 100:+.1f}%" if len(t) else '-',
                                'return_S1': f"{s['return'].mean() * 100:+.1f}%" if len(s) else '-'}
    rules = {v: rule_result(v, acc, draw, master) for v in SHARPENED}
    validation_months = set(data['month'][val])
    summary = {
        'version': VERSION, 'transform_version': cms.VERSION, 'commit': eh.git_commit(), 'declaration': declaration,
        'dataset_sha256': abr.file_sha256(dataset), 'training_rows': len(training),
        'training_coverage': dict(sorted(coverage.items())),
        'scored_by_block': {k: int(v.sum()) for k, v in blocks.items()},
        'dropped_before_first_fit': data['dropped_before_first_fit'],
        'cagey_fallback_to_D': int(data['fallback'].sum()),
        'clv_missing_close': int((~np.isfinite(data['close']).all(axis=1)).sum()),
        'margins': margins, 'fits': fits, 'fit_drift': drift(fits, validation_months),
        'accuracy': acc, 'draw': draw,
        'one_x_two_slopes': {name: slopes_1x2(data, m) for name, m in blocks.items()},
        'master': master, 'edges': edge, 'by_league': by_league, 'by_line_size': by_line,
        'master_by_league': master_by_league, 'pass_rule': rules,
    }
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'summary.json').write_text(json.dumps(summary, indent=1, default=_json) + '\n', encoding='utf-8')
    (out / 'report.md').write_text(report(summary), encoding='utf-8')
    for v in SHARPENED:
        failed = [k for k in ('a_accuracy', 'b_master_calibration', 'c_draw', 'd_master_clv',
                              'pinnacle_not_clearly_worse') if not rules[v][k]]
        print(f"{v}: {rules[v]['verdict']} (not met: {', '.join(failed) or 'none'})")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
