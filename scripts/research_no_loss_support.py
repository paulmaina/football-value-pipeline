"""Phase 12 step A3, support (clearly labelled): v3 against the no-loss rule on the historical periods.

Report only; nothing live reads it. The live runs (scripts/research_no_loss_compare.py) are the main evidence; this
adds the historical periods on Phase 11 step 2b's setup (scripts/master_ratio_ladder_backtest.py, method (a), Paul,
7 Dec 2026), as Paul asked for this step:

- the locked master backtest's matches (evaluation_harness.master_league + master_attach_c6: development, validation
  and retrospective; the holdout is refused), research C6 (the live domestic research model) for the probabilities;
- real quotes: home win, away win and the main AH line (both sides) at the period bookmaker's own price (Pinnacle to
  15 Jan 2026, Bet365 after: M there is Bet365 with its margin removed);
- priced from M (not quoted): every other AH line within one goal of the main line (quarters, both sides) at M's fair
  odds divided by 1 + live Pinnacle's margin at that distance from the main line (step 2b's LIVE_MARGINS, measured on
  live decision rows), and 1X / X2 from M's P(margin >= 0) / P(margin <= 0) with the margin of the matching +0.5
  line. "Never build Pinnacle prices from another bookmaker" governs live selection only; here it is a backtest;
- the value list's eligibility and grouping (odds in (1.20, 2.00], one pick per match and market group by label:
  Asian handicap, match winner, double chance; Over 1.5 and Double Chance 12 not offered, as the live config excludes
  them), each rule choosing within a group by its own ranking (v3: positive-return probability, expected return,
  odds; no-loss: no-loss probability, expected return, positive-return probability, odds);
- 15 picks per kickoff day (a live run's window), each rule ranking the day's nominations by its own ranking; the
  uncapped lists (every match's group picks) are reported as well.

Returns are at those prices: real quotes for the wins and the main line, priced from M otherwise, and every figure
says which share is priced from M. Whole kickoff weeks (the harness's gameweeks) are resampled for the intervals.

    python scripts/research_no_loss_support.py --fixtures FIXTURES.pkl --stage build [--workers N]
    python scripts/research_no_loss_support.py --fixtures FIXTURES.pkl --output evaluation/research_no_loss
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
from pathlib import Path
from typing import List, Mapping

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402

LOW, HIGH = 1.20, 2.00
GUARD = 1.15  # the cagey tier's price guard (cagey_market_basis.annotate), for the overlap only
PER_DAY = 15
RESEARCH = 'C6'
# Phase 11 step 2b (scripts/master_ratio_ladder_backtest.py, method (a)): live Pinnacle AH margin by distance from
# the main line, measured on the decision rows of live runs since 14 Nov 2026; main line +/- 1 goal.
LIVE_MARGINS = {0.25: 0.0312, 0.50: 0.0344, 0.75: 0.0382, 1.00: 0.0378}
LIVE_WIDTH = 1.0
REAL, FROM_M = 'real quote', 'priced from M'
WIN, DC, AH = 'match_winner', 'double_chance', 'asian_handicap'
SEED, DRAWS = 20261207, 2000
BANDS = ((1.20, 1.40), (1.40, 1.60), (1.60, 1.80), (1.80, 2.00))
TOL = 1e-12


def build(cache: Path, cfg: Mapping, workers=None) -> list:
    """The locked master backtest's fixtures (scripts/master_ratio_backtest.build_offline's first half)."""
    from concurrent.futures import ProcessPoolExecutor
    leagues = list(cfg['leagues'])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(eh.master_league, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for rows, _ in parts for f in rows]
    eh.master_attach_c6(fixtures, [r for _, research in parts for r in research], cfg)
    if any(f['phase'] not in eh.MASTER_PERIODS for f in fixtures):
        raise ValueError('a fixture outside development, validation and retrospective reached the backtest')
    return fixtures


def _margin_at(distance: float) -> float:
    return LIVE_MARGINS[min(LIVE_MARGINS, key=lambda d: abs(d - distance))]


def ladder_offers(fixture: Mapping, lines) -> List[dict]:
    """Step 2b's offers for one match (method (a)), without Double Chance 12."""
    import market_implied as mi
    from ah_close_backtest import effective_probability, outcome_probabilities
    h, d, a = mi.devig_three_way(*fixture['hda'])
    line, ph, pa = fixture['ah']
    m_margins, m_probs = (np.asarray(x, float) for x in fixture['M'])
    offers = [{'market': 'Home win', 'side': 'home', 'line': -.5, 'price': float(fixture['hda'][0]), 'kind': REAL,
               'binary': h},
              {'market': 'Away win', 'side': 'away', 'line': -.5, 'price': float(fixture['hda'][2]), 'kind': REAL,
               'binary': a}]
    quoted = {('home', round(line * 4)): ph, ('away', round(-line * 4)): pa}
    binary = {('home', -.5): h, ('away', -.5): a, ('home', .5): h + d, ('away', .5): d + a}
    for side in ('home', 'away'):
        side_margins = m_margins if side == 'home' else -m_margins
        main_here = line if side == 'home' else -line
        for point in lines:
            point = float(point)
            if abs(point - main_here) > LIVE_WIDTH + 1e-9:
                continue
            price, kind = quoted.get((side, round(point * 4))), REAL
            if price is None:
                fair = outcome_probabilities(side_margins, m_probs, point)
                q = effective_probability(fair)
                if fair['p_win'] + fair['p_half_win'] + fair['p_loss'] + fair['p_half_loss'] <= 0 or q <= 0:
                    continue
                price, kind = 1 / (q * (1 + _margin_at(abs(point - main_here)))), FROM_M
            offers.append({'market': f'Asian Handicap {side.title()} {point:+.2f}', 'side': side, 'line': point,
                           'price': float(price), 'kind': kind, 'binary': binary.get((side, point))})
    for market, side, keep, dc_line in (('Double Chance 1X', 'home', lambda m: m >= 0, .5 - line),
                                        ('Double Chance X2', 'away', lambda m: m <= 0, .5 + line)):
        p = float(m_probs[keep(m_margins)].sum())
        if p > 0:
            offers.append({'market': market, 'side': side, 'line': .5,
                           'price': 1 / (p * (1 + _margin_at(abs(dc_line)))), 'kind': FROM_M,
                           'binary': h + d if side == 'home' else d + a})
    return offers


def value_group(market: str) -> str:
    return AH if market.startswith('Asian Handicap ') else DC if market.startswith('Double Chance ') else WIN


def cagey_group(offer: Mapping) -> str:
    return WIN if offer['line'] == -.5 else DC if offer['line'] == .5 else AH


RANKINGS = {  # within a group and across a day; smaller sorts first
    'v3': lambda o: (-o['profit'], -o['expected_return'], -o['price']),
    'no_loss': lambda o: (-o['no_loss'], -o['expected_return'], -o['profit'], -o['price']),
}


def nominations(fixtures: list, lines) -> pd.DataFrame:
    from ah_close_backtest import settle
    rows = []
    for f in fixtures:
        grid = f.get(RESEARCH)
        if grid is None:
            continue
        offers = []
        for o in ladder_offers(f, lines):
            if not LOW < o['price'] <= HIGH:
                continue
            research = eh._mass(grid, o['side'], o['line'])
            cagey = eh._mass(f['D'], o['side'], o['line'])
            r, c = mr.scored(research, o['price'], 0.), mr.scored(cagey, o['price'], 0.)
            won, lost = settle(f['margin'] if o['side'] == 'home' else -f['margin'], o['line'])
            offers.append({**o, **r, 'cagey_no_loss': c['no_loss'], 'cagey_expected_return': c['expected_return'],
                           'cagey_fair_odds': c['fair_odds'], 'return': float(won * (o['price'] - 1) - lost)})
        cagey_pick = {}
        for o in offers:
            guard = 1 / o['binary'] if o['binary'] is not None else o['cagey_fair_odds']
            if o['price'] > GUARD * guard:
                continue
            key, group = (-o['cagey_no_loss'], -o['cagey_expected_return'], -o['price']), cagey_group(o)
            if group not in cagey_pick or key < cagey_pick[group][0]:
                cagey_pick[group] = (key, o['market'])
        cagey_markets = {m for _, m in cagey_pick.values()}
        for name, ranking in RANKINGS.items():
            best = {}
            for o in offers:
                group = value_group(o['market'])
                if group not in best or ranking(o) < ranking(best[group]):
                    best[group] = o
            for group, o in best.items():
                rows.append({'list': name, 'phase': f['phase'], 'week': str(f['week']), 'day': str(pd.Timestamp(f['date']).date()),
                             'kickoff_utc': f['date'], 'league': f['league'], 'fixture_key': f['fixture_key'],
                             'market_book': f['market_book'], 'group': group, 'market': o['market'],
                             'odds': o['price'], 'price_kind': o['kind'], 'predicted_no_loss': o['no_loss'],
                             'predicted_profit': o['profit'], 'expected_return': o['expected_return'],
                             'return': o['return'], 'in_cagey_tier': o['market'] in cagey_markets})
    frame = pd.DataFrame(rows)
    frame['no_loss'] = (frame['return'] >= -TOL).astype(int)
    frame['strict_win'] = (frame['return'] > TOL).astype(int)
    frame['loss'] = (frame['return'] < -TOL).astype(int)
    return frame


def capped(frame: pd.DataFrame) -> pd.DataFrame:
    """15 per kickoff day, each list ranked by its own ranking (kickoff, then fixture and market for a total order)."""
    out = []
    for name, part in frame.groupby('list'):
        keys = {'v3': ['predicted_profit', 'expected_return', 'odds'],
                'no_loss': ['predicted_no_loss', 'expected_return', 'predicted_profit', 'odds']}[name]
        ordered = part.sort_values([*keys, 'kickoff_utc', 'fixture_key', 'market'],
                                   ascending=[False] * len(keys) + [True, True, True], kind='stable')
        out.append(ordered.groupby(['phase', 'day'], sort=False).head(PER_DAY))
    return pd.concat(out).reset_index(drop=True)


def drawdown(values) -> float:
    path = np.cumsum(list(values))
    if not len(path):
        return 0.0
    return float((np.maximum.accumulate(np.concatenate([[0.0], path]))[1:] - path).max())


def boot(parts: dict, statistic):
    weeks = sorted(set().union(*[set(p.week) for p in parts.values()]))
    point = statistic(parts)
    if len(weeks) < 2:
        return {'estimate': point, 'low': None, 'high': None, 'weeks': len(weeks)}
    groups = {n: {w: g for w, g in p.groupby('week')} for n, p in parts.items()}
    rng, values = np.random.default_rng(SEED), []
    for _ in range(DRAWS):
        chosen = rng.choice(weeks, size=len(weeks), replace=True)
        sample = {n: pd.concat([groups[n][w] for w in chosen if w in groups[n]] or [p.iloc[:0]]) for n, p in parts.items()}
        v = statistic(sample)
        if v is not None and not math.isnan(v):
            values.append(v)
    low, high = np.percentile(values, [2.5, 97.5])
    return {'estimate': point, 'low': float(low), 'high': float(high), 'weeks': len(weeks)}


def mean(column):
    return lambda p: float(p[column].mean()) if len(p) else float('nan')


def calibration(p: pd.DataFrame) -> dict:
    from scipy.stats import norm
    p = p.assign(band=np.minimum((p.predicted_no_loss * 10).astype(int), 9))
    checked = [g for _, g in p.groupby('band') if len(g) >= 30]
    bar = norm.ppf(1 - .05 / 2 / max(len(checked), 1))
    bands = []
    for band, g in p.groupby('band'):
        f, y = float(g.predicted_no_loss.mean()), float(g.no_loss.mean())
        z = abs(y - f) / math.sqrt(f * (1 - f) / len(g)) if 0 < f < 1 else None
        bands.append({'band': f'{band / 10:.1f}-{(band + 1) / 10:.1f}', 'n': int(len(g)), 'forecast': f, 'observed': y,
                      'fails': bool(len(g) >= 30 and abs(y - f) > .05 and z is not None and z > bar)})
    return {'bands': bands, 'brier': float(((p.predicted_no_loss - p.no_loss) ** 2).mean()),
            'forecast_mean': float(p.predicted_no_loss.mean()), 'observed_mean': float(p.no_loss.mean())}


def figures(p: pd.DataFrame) -> dict:
    if p.empty:
        return {'picks': 0}
    p = p.sort_values(['kickoff_utc', 'fixture_key', 'market'])
    return {'picks': int(len(p)), 'fixtures': int(p.fixture_key.nunique()), 'weeks': int(p.week.nunique()),
            'no_loss_rate': float(p.no_loss.mean()), 'strict_win_rate': float(p.strict_win.mean()),
            'loss_rate': float(p.loss.mean()), 'return_per_bet': float(p['return'].mean()),
            'average_odds': float(p.odds.mean()), 'max_drawdown_units': drawdown(p['return']),
            'priced_from_m': float(p.price_kind.eq(FROM_M).mean()),
            'also_nominated_by_cagey_tier': float(p.in_cagey_tier.mean())}


def band_of(o):
    return next(f'{lo:.2f}-{hi:.2f}' for lo, hi in BANDS if lo < o <= hi)


def evaluate(frame: pd.DataFrame) -> dict:
    out = {}
    frame = frame.assign(odds_band=frame.odds.map(band_of))
    for period in ('all', *eh.MASTER_PERIODS):
        part = frame if period == 'all' else frame[frame.phase.eq(period)]
        lists = {n: part[part.list.eq(n)] for n in RANKINGS}
        entry = {}
        for n, p in lists.items():
            entry[n] = {**figures(p), 'calibration': calibration(p) if len(p) else None,
                        'no_loss_rate_interval': boot({n: p}, lambda s, n=n: mean('no_loss')(s[n])),
                        'return_interval': boot({n: p}, lambda s, n=n: mean('return')(s[n])),
                        'by_group': {k: figures(g) for k, g in p.groupby('group')},
                        'by_odds_band': {k: figures(g) for k, g in p.groupby('odds_band')},
                        'by_league': {k: figures(g) for k, g in p.groupby('league')},
                        'by_price_kind': {k: figures(g) for k, g in p.groupby('price_kind')}}
        entry['difference_no_loss_minus_v3'] = {
            'no_loss_rate': boot(lists, lambda s: mean('no_loss')(s['no_loss']) - mean('no_loss')(s['v3'])),
            'strict_win_rate': boot(lists, lambda s: mean('strict_win')(s['no_loss']) - mean('strict_win')(s['v3'])),
            'return_per_bet': boot(lists, lambda s: mean('return')(s['no_loss']) - mean('return')(s['v3']))}
        out[period] = entry
    return out


def pct(x, d=1, signed=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return 'n/a'
    return f"{100 * x:{'+' if signed else ''}.{d}f}%"


def ci(i, signed=False):
    if i is None or i.get('estimate') is None:
        return 'n/a'
    s = '+' if signed else ''
    if i.get('low') is None:
        return f"{100 * i['estimate']:{s}.1f}"
    return f"{100 * i['estimate']:{s}.1f} ({100 * i['low']:{s}.1f} to {100 * i['high']:{s}.1f})"


def report(results: dict) -> str:
    lines = ['# Phase 12 step A3, support: historical periods on Phase 11 step 2b\'s ladder', '',
             '**Support only, not the main evidence.** Prices are real quotes for home win, away win and the main AH '
             'line and **priced from M (not quoted)** for every other line and 1X/X2 (main line +/-1 goal, live '
             'Pinnacle margins by distance; Bet365 without its margin where Pinnacle is missing after 15 Jan 2026). '
             'Research C6 probabilities; odds (1.20, 2.00]; one pick per match and market group; Over 1.5 and '
             'Double Chance 12 not offered. Whole kickoff weeks resampled (2,000 samples), 95%. Written by '
             f"`scripts/research_no_loss_support.py` at {results['source_commit'][:12]}.", '']
    for variant, title in (('capped', f'{PER_DAY} picks per kickoff day (step 2b\'s setup)'),
                           ('uncapped', 'Every match\'s group picks (no daily cap; context)')):
        lines += [f'## {title}', '']
        for period, entry in results[variant].items():
            a, b, d = entry['v3'], entry['no_loss'], entry['difference_no_loss_minus_v3']
            lines += [f'### {period.capitalize()}', '',
                      '| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | '
                      'Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |',
                      '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
            for name, s in (('v3', a), ('No-loss rule', b)):
                cal = s.get('calibration') or {}
                lines.append(
                    f"| {name} | {s['picks']} | {s.get('weeks', 0)} | {ci(s['no_loss_rate_interval'])} | "
                    f"{pct(s.get('strict_win_rate'))} | {pct(s.get('loss_rate'))} | {ci(s['return_interval'])} | "
                    f"{s.get('average_odds', float('nan')):.3f} | {s.get('max_drawdown_units', 0):.1f} | "
                    f"{pct(s.get('priced_from_m'), 0)} | {pct(s.get('also_nominated_by_cagey_tier'), 0)} | "
                    f"{cal.get('brier', float('nan')):.4f} | {pct(cal.get('forecast_mean'))} / {pct(cal.get('observed_mean'))} |")
            lines += ['', f"No-loss minus v3: no-loss rate {ci(d['no_loss_rate'], True)} points; strict win "
                          f"{ci(d['strict_win_rate'], True)}; return per bet {ci(d['return_per_bet'], True)}.", '']
            if period == 'all':
                for key, label in (('by_group', 'market group'), ('by_odds_band', 'odds band'),
                                   ('by_price_kind', 'price kind'), ('by_league', 'league')):
                    lines += [f'By {label}:', '', '| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | '
                              'no-loss return |', '| --- | --- | --- | --- | --- | --- | --- |']
                    for k in sorted(set(a[key]) | set(b[key])):
                        x, y = a[key].get(k, {'picks': 0}), b[key].get(k, {'picks': 0})
                        lines.append(f"| {k} | {x['picks']} | {pct(x.get('no_loss_rate'))} | "
                                     f"{pct(x.get('return_per_bet'))} | {y['picks']} | {pct(y.get('no_loss_rate'))} | "
                                     f"{pct(y.get('return_per_bet'))} |")
                    lines.append('')
                for name, s in (('v3', a), ('No-loss rule', b)):
                    lines += [f'No-loss calibration, {name}:', '', '| Band | Picks | Forecast | Observed | Fails |',
                              '| --- | --- | --- | --- | --- |']
                    lines += [f"| {x['band']} | {x['n']} | {pct(x['forecast'])} | {pct(x['observed'])} | "
                              f"{'yes' if x['fails'] else 'no' if x['n'] >= 30 else 'under 30'} |"
                              for x in s['calibration']['bands']]
                    lines.append('')
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--fixtures', type=Path, required=True)
    parser.add_argument('--config', type=Path, default=REPO / 'evaluation_harness_config.json')
    parser.add_argument('--cache', type=Path, default=REPO / '.football_cache')
    parser.add_argument('--stage', choices=('build', 'full'), default='full')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=REPO / 'evaluation' / 'research_no_loss')
    args = parser.parse_args(argv)
    cfg = json.loads(args.config.read_text(encoding='utf-8'))
    if args.stage == 'build' or not args.fixtures.exists():
        fixtures = build(args.cache, cfg, args.workers)
        args.fixtures.write_bytes(pickle.dumps(fixtures))
        if args.stage == 'build':
            print(f'{len(fixtures)} fixtures cached in {args.fixtures}')
            return 0
    fixtures = pickle.loads(args.fixtures.read_bytes())
    if any(f['phase'] == 'holdout' for f in fixtures):
        raise ValueError('holdout rows reached the support backtest')
    lines = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']['lines']
    frame = nominations(fixtures, lines)
    results = {'source_commit': eh.git_commit(), 'per_day': PER_DAY, 'live_margins': LIVE_MARGINS,
               'research': RESEARCH, 'capped': evaluate(capped(frame)), 'uncapped': evaluate(frame)}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'support_results.json').write_text(json.dumps(results, indent=2, default=float) + '\n',
                                                      encoding='utf-8', newline='\n')
    (args.output / 'support_report.md').write_text(report(results), encoding='utf-8', newline='\n')
    capped(frame).to_csv(args.output / 'support_picks_capped.csv', index=False, lineterminator='\n')
    print((args.output / 'support_report.md').read_text(encoding='utf-8'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
