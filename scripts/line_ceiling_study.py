"""Line-ceiling study (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 4). Evaluation only: nothing live reads it.

In lopsided matches where the underdog plus-line the models prefer is at or past the end of Pinnacle's ladder or below
the 1.20 odds floor, does the favourite at AH -1, -1.25 or -1.5 win more often than Pinnacle's margin-free price
implies? The method was fixed and committed before any result was read: evaluation/line_ceiling/method.md. This
script implements it as written.

    python scripts/line_ceiling_study.py --output evaluation/line_ceiling \
        [--cache-fixtures <pickle of the locked master backtest frame>]

(a) live: every forecast run's recorded decision rows since 1 Nov 2026 (Pinnacle's AH ladder, cagey and research
probabilities per line), the newest snapshot at least 20 minutes before kickoff per fixture, verified results.
(b) proxy: football-data closing main AH line -1.5 or bigger, 2019/20 onwards, locked holdout rows left out, with the
locked master backtest's research (C6) and cagey (D) probabilities where its line and side are the same bet.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import pickle
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import asian_handicap as ah  # noqa: E402

SAMPLES, SEED = 2000, 136
MIN_BETS, MIN_WEEKS = 30, 4
SAFE_NO_LOSS, FLOOR, CEILING = 0.75, 1.20, 2.00
LIVE_START = '2026-11-01T00:00:00+00:00'
LIVE_LINES = (-1.0, -1.25, -1.5)
LOPSIDED = -0.75
EUROPEAN = ('UCL', 'UEL', 'Champions League', 'Europa League', 'UEFA Champions League', 'UEFA Europa League')
FD_LEAGUES = ('E0', 'SP1', 'D1', 'I1', 'F1', 'N1', 'P1', 'T1')
HOLDOUT_LEAGUES, HOLDOUT = ('N1', 'P1', 'T1'), (pd.Timestamp('2026-01-16'), pd.Timestamp('2026-10-10'))
FORWARD_START = pd.Timestamp('2026-10-11')
PINNACLE_END = pd.Timestamp('2026-01-15')
FIRST_SEASON = 1920


# ---------------------------------------------------------------- measures

def settle(margin: float, point: float):
    """Winning and losing half-stakes (0, 1 or 2 each) of a bet at `point` for a side winning by `margin`."""
    won, lost = ah.settlement(margin, point)
    return int(round(won * 2)), int(round(lost * 2))


def fair_share(own: float, other: float) -> float:
    """1/fair odds of `own` from its two-way pair, the margin removed proportionally."""
    a, b = 1 / own, 1 / other
    return a / (a + b)


def week_of(kickoff) -> str:
    stamp = pd.Timestamp(kickoff)
    stamp = stamp.tz_convert('UTC') if stamp.tzinfo else stamp
    iso = stamp.isocalendar()
    return f'{iso[0]}-W{iso[1]:02d}'


def _interval(values: np.ndarray):
    values = values[np.isfinite(values)]
    if not len(values):
        return None
    return [float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))]


def resampled(frame: pd.DataFrame, statistic: Callable[[pd.DataFrame], float]):
    """Point value and 95% interval of `statistic`, whole kickoff weeks resampled (method.md, Intervals)."""
    if frame.empty:
        return {'value': None, 'interval_95': None}
    value = statistic(frame)
    groups = [g for _, g in frame.groupby('week', sort=True)]
    rng = np.random.default_rng(SEED)
    draws = np.empty(SAMPLES)
    for i in range(SAMPLES):
        pick = rng.integers(0, len(groups), size=len(groups))
        draws[i] = statistic(pd.concat([groups[j] for j in pick], ignore_index=True))
    return {'value': None if value is None or not math.isfinite(value) else float(value),
            'interval_95': _interval(draws)}


def _hit(f):
    stakes = (f.won_half + f.lost_half).sum()
    return f.won_half.sum() / stakes if stakes else float('nan')


def _implied(f):
    stakes = f.won_half + f.lost_half
    return (f.implied * stakes).sum() / stakes.sum() if stakes.sum() else float('nan')


def _gap(f):
    return _hit(f) - _implied(f)


def reading(stat: dict, n: int, weeks: int, better='favourite better than the price',
            worse='favourite worse than the price') -> str:
    if n < MIN_BETS or weeks < MIN_WEEKS:
        return 'too few'
    ci = stat.get('interval_95')
    if not ci:
        return 'not measurable'
    if ci[0] > 0:
        return better
    if ci[1] < 0:
        return worse
    return 'no measurable difference'


def model_block(frame: pd.DataFrame, name: str) -> Optional[dict]:
    profit, no_loss = f'{name}_profit', f'{name}_no_loss'
    if profit not in frame:
        return None
    rows = frame.loc[frame[profit].notna() & frame[no_loss].notna()]
    if rows.empty:
        return {'bets': 0}
    out = {'bets': int(len(rows)), 'weeks': int(rows.week.nunique())}
    for label, predicted, observed in (('profit', profit, 'observed_profit'), ('no_loss', no_loss, 'observed_no_loss')):
        stat = resampled(rows, lambda f, p=predicted, o=observed: f[o].mean() - f[p].mean())
        out[label] = {'predicted': float(rows[predicted].mean()), 'observed': float(rows[observed].mean()),
                      'observed_minus_predicted': stat,
                      'reading': reading(stat, len(rows), out['weeks'], 'model too low', 'model too high')}
    return out


def cell(frame: pd.DataFrame, models=('cagey', 'research')) -> dict:
    if frame.empty:
        return {'bets': 0}
    weeks = int(frame.week.nunique())
    gap = resampled(frame, _gap)
    ret = resampled(frame, lambda f: f.return_quoted.mean())
    out = {'bets': int(len(frame)), 'fixtures': int(frame.fixture.nunique()), 'weeks': weeks,
           'hit_rate': float(_hit(frame)), 'implied_rate': float(_implied(frame)), 'hit_minus_implied': gap,
           'hit_reading': reading(gap, len(frame), weeks),
           'return_quoted': ret, 'return_reading': reading(ret, len(frame), weeks, 'positive', 'negative'),
           'return_fair': float(frame.return_fair.mean()), 'mean_odds': float(frame.odds.mean()),
           'outcomes': {k: int(v) for k, v in frame.status.value_counts().sort_index().items()}}
    for name in models:
        block = model_block(frame, name)
        if block is not None:
            out[name] = block
    return out


def bet_row(fixture: str, kickoff, side: str, point: float, odds: float, other: float, home_goals: int,
            away_goals: int, **extra) -> dict:
    margin = (home_goals - away_goals) * (1 if side == 'home' else -1)
    won, lost = settle(margin, point)
    status, ret = ah.profit(home_goals, away_goals, side, point, odds)
    implied = fair_share(odds, other)
    _, ret_fair = ah.profit(home_goals, away_goals, side, point, 1 / implied)
    return {'fixture': fixture, 'kickoff_utc': str(kickoff), 'week': week_of(kickoff), 'side': side, 'line': point,
            'odds': odds, 'other_odds': other, 'implied': implied, 'won_half': won, 'lost_half': lost,
            'status': status, 'return_quoted': ret, 'return_fair': ret_fair, 'observed_profit': float(ret > 0),
            'observed_no_loss': float(ret >= 0), 'home_goals': home_goals, 'away_goals': away_goals, **extra}


# ---------------------------------------------------------------- (a) live snapshots

def _stamp(path: Path) -> Optional[datetime]:
    match = re.search(r'(\d{8}T\d{6})(\d*)Z', path.name)
    if not match:
        return None
    return datetime.strptime(match.group(1), '%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc)


def _num(value) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return float('nan')
    return number


def _pair_odds(ladder: Dict, side: str, point: float):
    other = 'away' if side == 'home' else 'home'
    own, opp = ladder.get((side, point)), ladder.get((other, -point))
    if own is None or opp is None:
        return None
    return own, opp


def snapshot_view(rows: pd.DataFrame) -> Optional[dict]:
    """One fixture's Pinnacle ladder at one run: favourite, main line, lopsided, ceiling condition and bets."""
    ladder, info = {}, {}
    for row in rows.to_dict('records'):
        parsed = ah.parse_label(row.get('market'))
        odds = _num(row.get('offered_decimal_odds'))
        if not parsed or not math.isfinite(odds) or odds <= 1:
            continue
        side, point = parsed
        ladder[(side, float(point))] = row
    pairs = []
    for (side, point), row in ladder.items():
        if side != 'home':
            continue
        other = ladder.get(('away', -point))
        if other is None:
            continue
        pairs.append((abs(_num(row['offered_decimal_odds']) - _num(other['offered_decimal_odds'])), point))
    if not pairs:
        return None
    main = min(pairs)[1]
    if main == 0:
        info['favourite'] = None
        return info
    favourite, fav_main = ('home', main) if main < 0 else ('away', -main)
    underdog = 'away' if favourite == 'home' else 'home'
    info.update(favourite=favourite, main_line=fav_main, lopsided=fav_main <= LOPSIDED)
    plus = [row for (side, point), row in ladder.items() if side == underdog and point > 0]
    views = [_num(r.get('cagey_no_loss_probability')) for r in plus]
    info['underdog_plus_lines'] = len(plus)
    info['cagey_view'] = any(math.isfinite(v) for v in views)
    info['safe_open'] = any(math.isfinite(v) and v >= SAFE_NO_LOSS and FLOOR < _num(r['offered_decimal_odds']) <= CEILING
                            for r, v in zip(plus, views))
    info['ceiling'] = info['cagey_view'] and not info['safe_open']
    bets = {}
    for point in LIVE_LINES:
        own = ladder.get((favourite, point))
        opp = ladder.get((underdog, -point))
        if own is None or opp is None:
            continue
        bets[point] = (own, opp)
    info['bets'] = bets
    return info


def load_live(start: str = LIVE_START, clock: Optional[datetime] = None):
    import price_edge_tracking as pet
    folder = ROOT / 'football_output_v2' / 'raw' / 'shortlist_history'
    begin = pd.Timestamp(start).to_pydatetime()
    clock = clock or datetime.now(timezone.utc)
    latest: Dict[tuple, tuple] = {}
    counts = {'runs': 0}
    for path in sorted(folder.glob('conservative_decisions_*.csv*')):
        generated = _stamp(path)
        if generated is None or generated < begin:
            continue
        counts['runs'] += 1
        frame = pd.read_csv(path, low_memory=False)
        if 'market' not in frame or 'bookmaker' not in frame:
            continue
        frame = frame.loc[frame.market.astype(str).str.startswith('Asian Handicap')
                          & frame.bookmaker.astype(str).str.lower().eq('pinnacle')]
        for key, rows in frame.groupby(['league', 'home_team', 'away_team', 'kickoff_utc'], sort=False):
            kick = pd.Timestamp(key[3])
            kick = kick.tz_localize('UTC') if kick.tzinfo is None else kick.tz_convert('UTC')
            if generated > kick.to_pydatetime() - timedelta(minutes=pet.MIN_LEAD_MINUTES):
                continue
            view = snapshot_view(rows)
            if not view or not view.get('bets'):
                continue
            if key not in latest or latest[key][0] < generated:
                latest[key] = (generated, view)
    records = list(json.loads((ROOT / 'football_output_v2' / 'performance' / 'verified_results.json')
                              .read_text(encoding='utf-8')).values())
    bets, fixtures = [], []
    for (league, home, away, kickoff), (generated, view) in sorted(latest.items(), key=lambda kv: str(kv[0])):
        entry = {'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff,
                 'snapshot_generated_utc': generated.isoformat(), 'favourite': view.get('favourite'),
                 'main_line': view.get('main_line'), 'lopsided': view.get('lopsided'),
                 'cagey_view': view.get('cagey_view'), 'safe_open': view.get('safe_open'),
                 'ceiling': view.get('ceiling'), 'lines_quoted': sorted(view.get('bets', {}))}
        final = pet.verified_final({'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff},
                                   records, clock)
        entry['result'] = None if not final else f"{final['home_goals']}-{final['away_goals']}"
        fixtures.append(entry)
        if not final or not view.get('favourite') or not view.get('lopsided') or not view.get('cagey_view'):
            continue
        scope = 'european' if league in EUROPEAN else 'domestic'
        for point, (own, opp) in view['bets'].items():
            extra = {'league': league, 'scope': scope, 'set': 'ceiling' if view['ceiling'] else 'safe line open',
                     'main_line': view['main_line'], 'snapshot_generated_utc': generated.isoformat()}
            for name in ('cagey', 'research'):
                win, half, push = (_num(own.get(f'{name}_p_{k}')) for k in ('win', 'half_win', 'push'))
                extra[f'{name}_profit'] = win + half if math.isfinite(win) and math.isfinite(half) else float('nan')
                extra[f'{name}_no_loss'] = (extra[f'{name}_profit'] + push
                                            if math.isfinite(extra[f'{name}_profit']) and math.isfinite(push)
                                            else float('nan'))
            bets.append(bet_row(f'{league}|{home}|{away}|{kickoff}', kickoff, view['favourite'], point,
                                _num(own['offered_decimal_odds']), _num(opp['offered_decimal_odds']),
                                int(final['home_goals']), int(final['away_goals']), **extra))
    fx = pd.DataFrame(fixtures)
    counts.update(fixtures_with_a_favourite_line_quoted=int(len(fx)))
    if len(fx):
        counts.update(no_verified_result=int(fx.result.isna().sum()),
                      not_lopsided=int((fx.favourite.notna() & ~fx.lopsided.fillna(False).astype(bool)).sum()),
                      lopsided_without_cagey_view=int((fx.lopsided.fillna(False).astype(bool)
                                                       & ~fx.cagey_view.fillna(False).astype(bool)).sum()))
    return pd.DataFrame(bets), fx, counts


def live_figures(bets: pd.DataFrame) -> dict:
    out = {}
    for name in ('ceiling', 'safe line open'):
        rows = bets.loc[bets.set.eq(name)] if len(bets) else bets
        entry = {'pooled': cell(rows)}
        for point in LIVE_LINES:
            entry[f'{point:+.2f}'] = cell(rows.loc[rows.line.eq(point)] if len(rows) else rows)
        for scope in ('domestic', 'european'):
            entry[scope] = cell(rows.loc[rows.scope.eq(scope)] if len(rows) else rows)
        out[name] = entry
    return out


# ---------------------------------------------------------------- (b) football-data proxy

def _season(path: Path) -> int:
    return int(path.name[:4])


def load_football_data() -> tuple:
    files = [p for folder in (ROOT / '.football_cache', ROOT / '.football_cache' / 'domestic_backfill')
             for p in folder.glob('[0-9][0-9][0-9][0-9]_*.csv')
             if p.stem.split('_', 1)[1] in FD_LEAGUES and _season(p) >= FIRST_SEASON]
    frames = []
    for path in sorted(files):
        frame = pd.read_csv(path, low_memory=False, encoding='latin-1')
        frame = frame.assign(source_file=path.relative_to(ROOT).as_posix())
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True).copy()
    data['date'] = pd.to_datetime(data.Date, dayfirst=True, errors='coerce')
    counts = {'rows_read': int(len(data))}
    data = data.drop_duplicates(subset=['Div', 'date', 'HomeTeam', 'AwayTeam'])
    counts['after_duplicates'] = int(len(data))
    locked = (data.Div.isin(HOLDOUT_LEAGUES) & data.date.between(*HOLDOUT)) | (data.date >= FORWARD_START)
    counts['locked_rows_left_out'] = int(locked.sum())
    data = data.loc[~locked & data.date.notna()]
    line = pd.to_numeric(data.get('AHCh'), errors='coerce')
    big = line.le(-1.5) | line.ge(1.5)
    counts['closing_line_missing'] = int(line.isna().sum())
    data = data.loc[big].assign(AHCh=line[big])
    counts['main_line_1_5_or_bigger'] = int(len(data))
    bets, no_price = [], 0
    for row in data.to_dict('records'):
        side = 'home' if row['AHCh'] < 0 else 'away'
        point = row['AHCh'] if side == 'home' else -row['AHCh']
        pin = _num(row.get('PCAHH')), _num(row.get('PCAHA'))
        b365 = _num(row.get('B365CAHH')), _num(row.get('B365CAHA'))
        if all(math.isfinite(v) and v > 1 for v in pin):
            source, prices = 'Pinnacle closing', pin
        elif row['date'] > PINNACLE_END and all(math.isfinite(v) and v > 1 for v in b365):
            source, prices = 'Bet365 closing (margin removed)', b365
        else:
            no_price += 1
            continue
        own, other = (prices[0], prices[1]) if side == 'home' else (prices[1], prices[0])
        hg, ag = _num(row.get('FTHG')), _num(row.get('FTAG'))
        if not (math.isfinite(hg) and math.isfinite(ag)):
            no_price += 1
            continue
        kickoff = row['date']
        bets.append(bet_row(f"{row['Div']}|{row['HomeTeam']}|{row['AwayTeam']}|{kickoff.date()}", kickoff, side,
                            float(point), own, other, int(hg), int(ag), league=row['Div'], source=source,
                            home_team=row['HomeTeam'], away_team=row['AwayTeam'], date=str(kickoff.date()),
                            pre_closing_line=_num(row.get('AHh'))))
    counts['without_prices_or_score'] = no_price
    return pd.DataFrame(bets), counts


def attach_models(bets: pd.DataFrame, frame: pd.DataFrame) -> pd.DataFrame:
    """The locked master backtest's research (C6) and cagey (D) chance of profit and no loss for the same bet: that
    match's favourite offer at the same line and side (its line is the pre-closing AHh)."""
    if frame is None or bets.empty:
        return bets
    if (frame.phase == 'holdout').any():
        raise ValueError('holdout rows reached the line-ceiling study')
    offers = frame.loc[frame.market.astype(str).str.startswith('Asian Handicap')].copy()
    parsed = offers.market.map(ah.parse_label)
    offers['side'] = parsed.map(lambda p: p[0] if p else None)
    offers['line'] = parsed.map(lambda p: float(p[1]) if p else float('nan'))
    offers['date'] = pd.to_datetime(offers.kickoff_utc, errors='coerce', utc=True).dt.date.astype(str)
    offers = offers.drop_duplicates(subset=['date', 'home_team', 'away_team', 'side', 'line'])
    cols = {'research_profit_probability': 'research_profit', 'research_no_loss_probability': 'research_no_loss',
            'cagey_profit_probability': 'cagey_profit', 'cagey_no_loss_probability': 'cagey_no_loss'}
    keep = offers[['date', 'home_team', 'away_team', 'side', 'line', 'phase', *cols]].rename(columns=cols)
    merged = bets.merge(keep, on=['date', 'home_team', 'away_team', 'side', 'line'], how='left')
    merged = merged.rename(columns={'phase': 'harness_phase'})
    return merged


def proxy_figures(bets: pd.DataFrame) -> dict:
    out = {'pooled': cell(bets)}
    for label, mask in (('-1.50', bets.line.eq(-1.5)), ('-1.75', bets.line.eq(-1.75)), ('-2.00', bets.line.eq(-2.0)),
                        ('-2.25', bets.line.eq(-2.25)), ('-2.50 or bigger', bets.line.le(-2.5))):
        out[label] = cell(bets.loc[mask])
    for source in sorted(bets.source.unique()):
        out[source] = cell(bets.loc[bets.source.eq(source)])
    return out


# ---------------------------------------------------------------- report

def _pct(value) -> str:
    return '—' if value is None or (isinstance(value, float) and not math.isfinite(value)) else f'{value * 100:.1f}%'


def _ci(stat) -> str:
    if not stat or stat.get('value') is None:
        return '—'
    ci = stat.get('interval_95') or [float('nan')] * 2
    return f"{stat['value'] * 100:+.1f} ({ci[0] * 100:+.1f} to {ci[1] * 100:+.1f})"


def table(cells: Dict[str, dict]) -> List[str]:
    lines = ['| Cell | Bets | Weeks | Hit rate | Margin-free implied | Hit minus implied, points (95%) | Reading '
             '| Return per bet at quoted price (95%) | Return at margin-free price | Average odds |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name, c in cells.items():
        if not c.get('bets'):
            lines.append(f'| {name} | 0 | | | | | | | | |')
            continue
        lines.append(f"| {name} | {c['bets']} | {c['weeks']} | {_pct(c['hit_rate'])} | {_pct(c['implied_rate'])} "
                     f"| {_ci(c['hit_minus_implied'])} | {c['hit_reading']} | {_ci(c['return_quoted'])} "
                     f"| {c['return_fair'] * 100:+.1f}% | {c['mean_odds']:.2f} |")
    return lines


def model_table(cells: Dict[str, dict]) -> List[str]:
    lines = ['| Cell | Model | Bets | Profit: predicted / observed | Observed minus predicted (95%) | Reading '
             '| No loss: predicted / observed | Observed minus predicted (95%) | Reading |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name, c in cells.items():
        for model in ('cagey', 'research'):
            m = c.get(model)
            if not m or not m.get('bets'):
                continue
            p, n = m['profit'], m['no_loss']
            lines.append(f"| {name} | {model} | {m['bets']} | {_pct(p['predicted'])} / {_pct(p['observed'])} "
                         f"| {_ci(p['observed_minus_predicted'])} | {p['reading']} | {_pct(n['predicted'])} / "
                         f"{_pct(n['observed'])} | {_ci(n['observed_minus_predicted'])} | {n['reading']} |")
    return lines


def report(result: dict) -> str:
    lines = ['# Line-ceiling study (Phase 11 step 4)', '',
             'Evaluation only; nothing live reads it and no rule changes from it. Method fixed and committed before any '
             'result was read: [method.md](method.md). Hit rate: winning half-stakes over winning plus losing '
             'half-stakes (pushes left out), the share a price breaks even at (1/odds); margin-free implied: 1/fair '
             'odds from the bet\'s own pair, margin removed proportionally. Intervals: whole kickoff weeks resampled, '
             f"95%, {SAMPLES} samples, seed {SEED}. Cells under {MIN_BETS} bets or {MIN_WEEKS} weeks read \"too few\". "
             f"Generated by `scripts/line_ceiling_study.py` at {result.get('source_commit', '')[:12]}.", '']
    live = result.get('live')
    if live:
        lines += ['## (a) Live snapshots since 1 Nov 2026 (Pinnacle\'s ladder)', '',
                  f"{live['counts']['runs']} runs read. Newest snapshot at least 20 minutes before kickoff per "
                  'fixture. Study set ("ceiling"): favourite main line −0.75 or bigger and no underdog plus-line with '
                  'cagey no-loss at least 0.75 priced above 1.20 and at most 2.00. Comparison set ("safe line open"): '
                  'lopsided fixtures where such a line was open.', '',
                  'Filters: ' + ', '.join(f'{k.replace("_", " ")} {v}' for k, v in live['counts'].items()) + '.', '']
        for name in ('ceiling', 'safe line open'):
            lines += [f'### {name.capitalize()}', ''] + table(live['figures'][name]) + [''] + \
                model_table(live['figures'][name]) + ['']
    proxy = result.get('proxy')
    if proxy:
        lines += ['## (b) football-data proxy: closing main AH line −1.5 or bigger', '',
                  'Favourite settled at the closing main line (`AHCh`), Pinnacle closing prices, Bet365 closing with '
                  'the margin removed where Pinnacle is missing after 15 Jan 2026 (bets are placed at Pinnacle only, '
                  'so that source is a proxy). Locked holdout rows left out. Model views from the locked master '
                  'backtest (research C6, cagey D) where its pre-closing line and side are the same bet.', '',
                  'Filters: ' + ', '.join(f'{k.replace("_", " ")} {v}' for k, v in proxy['counts'].items()) + '.', '']
        lines += table(proxy['figures']) + [''] + model_table(proxy['figures']) + ['']
    lines += ['## Changes after results', '', result.get('changes_after_results', 'None.'), '',
              '**STOP: report only; no rule changes from this step (Paul).**', '']
    return '\n'.join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cache-fixtures', type=Path,
                        help='pickle of (frame, evaluated) from the locked master backtest (scripts/master_ratio_backtest.py)')
    parser.add_argument('--config', type=Path, default=ROOT / 'evaluation_harness_config.json')
    parser.add_argument('--workers', type=int)
    args = parser.parse_args(argv)
    import evaluation_harness as eh
    result = {'method': 'evaluation/line_ceiling/method.md', 'source_commit': eh.git_commit(),
              'bootstrap': {'samples': SAMPLES, 'seed': SEED, 'unit': 'whole kickoff weeks'}}
    args.output.mkdir(parents=True, exist_ok=True)
    bets, fixtures, counts = load_live()
    result['live'] = {'counts': counts, 'figures': live_figures(bets)}
    bets.to_csv(args.output / 'live_bets.csv', index=False, lineterminator='\n')
    fixtures.to_csv(args.output / 'live_fixtures.csv', index=False, lineterminator='\n')
    if args.cache_fixtures and args.cache_fixtures.exists():
        frame, _ = pickle.loads(args.cache_fixtures.read_bytes())
    else:
        from concurrent.futures import ProcessPoolExecutor
        cfg = json.loads(args.config.read_text(encoding='utf-8'))
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            parts = list(pool.map(eh.master_league, cfg['leagues'], [str(ROOT / '.football_cache')] * len(cfg['leagues']),
                                  [cfg] * len(cfg['leagues'])))
        fixtures_h = [f for rows, _ in parts for f in rows]
        eh.master_attach_c6(fixtures_h, [r for _, research in parts for r in research], cfg)
        frame, _ = eh.master_frame(fixtures_h, 'C6', 'fill_current')
    proxy, proxy_counts = load_football_data()
    proxy = attach_models(proxy, frame)
    proxy_counts['with_a_model_view'] = int(proxy.cagey_profit.notna().sum()) if 'cagey_profit' in proxy else 0
    result['proxy'] = {'counts': proxy_counts, 'figures': proxy_figures(proxy)}
    proxy.to_csv(args.output / 'proxy_bets.csv', index=False, lineterminator='\n')
    (args.output / 'results.json').write_text(json.dumps(result, indent=1, sort_keys=True, default=str) + '\n',
                                              encoding='utf-8', newline='\n')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
    print(json.dumps({k: v.get('counts') for k, v in result.items() if isinstance(v, dict) and 'counts' in v}, indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
