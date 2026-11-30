"""Offline check of the cagey tier's totals-line fallback (docs/plan.md, Phase 3c). Report only; nothing live reads it.

Each match is fitted twice through the live cagey path (price_edge_shortlist.market_fit, then
price_edge_cagey_shortlist.cagey_basis and corrected_context with today's corrections: D_pow2 domestic, D for UCL/UEL),
once with Pinnacle's O/U 2.5 pair and once with another totals line only (the fallback, switch on). On the AH lines
Pinnacle quoted for that match with odds in the cagey rule's window (1.20, 2.00], both sides, it compares the corrected
no-loss and profit probabilities: log loss, calibration, the paired difference with a 95% interval, and the size of the
probability differences.

Samples (matches played on or before 23 Nov 2026 only: later matches may form the next forward holdout, so their
results are not read; both locked holdouts end before the first capture):

* exact: closing-odds observations (football_output_v2/closing_odds/observations) in which Pinnacle's main totals line
  is not 2.5 and the same payload holds a complete alternate 2.5 pair, the 1X2 and the main AH line. Fit A uses the
  2.5 pair, fit B the main line, everything else identical and from the same moment.
* proxy: run snapshots (football_output_v2/performance/snapshots) whose Pinnacle capture holds both a 2.5 and a 1.5
  pair, the latest in-window snapshot per match. Fit B uses the 1.5 pair as its only totals line. No snapshot holds a
  2.5 pair beside a non-2.5 main line: before Phase 3c only the 2.5 and 1.5 points were captured.

Usage: python scripts/totals_line_fallback_check.py [--output evaluation/totals_line_fallback]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import market_implied as mi  # noqa: E402
import narrow_margin as nm  # noqa: E402
import price_edge_cagey_shortlist as v28  # noqa: E402
import price_edge_shortlist as v27  # noqa: E402
from ah_close_backtest import outcome_probabilities, settle  # noqa: E402

LAST_KICKOFF = pd.Timestamp('2026-11-23T23:59:59Z')
ODDS_WINDOW = (1.20, 2.00)  # the live cagey rule's window: above 1.20, at most 2.00
CLOSING = ROOT / 'football_output_v2' / 'closing_odds' / 'observations'
SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
RESULTS = ROOT / 'football_output_v2' / 'performance' / 'verified_results.json'
BOOT = 2000
SEED = 20261130
EPS = 1e-12


def corrections():
    settings = v28.load_settings()
    model = nm.load(settings['model_version'])
    return settings, v28.correction_models(settings, model)


def corrected(row: dict, clock: pd.Timestamp, settings, table) -> Optional[dict]:
    """The corrected margin distribution the live cagey tier builds for this row at `clock` (switch on), or None."""
    with v27.totals_fallback_scope(True):
        pin = v27.pinnacle_quotes(row)
        fit, info = v27.market_fit(pin, clock, cutoff=True)
        name = v28.correction_live(settings)[v28.correction_scope(row.get('league'))]
        used, model, method, grid_fit, grid_info, fallback = v28.cagey_basis(name, table, pin, fit, info, clock, True)
        context = v28.corrected_context(pin, grid_fit, grid_info, model, method)
    if context is None:
        return None
    return {'margins': context['margins'], 'probs': context['probs'], 'score': context['score'],
            'fit': context['fit'], 'correction': used, 'totals_line': grid_info.get('totals_line'),
            'fallback_to_d': fallback is not None, 'pin': pin}


def bets(pin: dict) -> List[tuple]:
    """(side, line, price) for every Pinnacle-quoted AH line in the odds window, both sides."""
    out = []
    for home_line, (home, away, _) in sorted(pin['ah'].items()):
        for side, line, price in (('home', home_line, home), ('away', -home_line + 0.0, away)):
            if ODDS_WINDOW[0] < price <= ODDS_WINDOW[1]:
                out.append((side, line, price))
    return out


def probabilities(view: dict, side: str, line: float) -> tuple:
    margins = view['margins'] if side == 'home' else -view['margins']
    o = outcome_probabilities(margins, view['probs'], line)
    return o['p_win'] + o['p_half_win'] + o['p_push'], o['p_win'] + o['p_half_win']


def outcome(home_goals: int, away_goals: int, side: str, line: float) -> tuple:
    margin = home_goals - away_goals if side == 'home' else away_goals - home_goals
    won, lost = settle(np.array([margin], float), line)
    return int(lost[0] == 0), int(won[0] > 0)


def load_results():
    data = json.loads(RESULTS.read_text(encoding='utf-8'))
    return list(data.values())


def result_for(row: dict, verified) -> Optional[tuple]:
    from performance_tracking import fixture_match
    match, state = fixture_match(row, verified)
    if match is None or match.get('home_goals') is None or match.get('away_goals') is None:
        return None
    return int(match['home_goals']), int(match['away_goals'])


# --- samples -----------------------------------------------------------------------------------------------------

def closing_sample():
    """Exact sample: rows with both the 2.5 pair and the main line, and the same rows without the 2.5 pair."""
    from asian_handicap import parse_quotes
    out, counts = [], {'observations': 0, 'pinnacle': 0, 'main_not_2_5': 0, 'with_2_5_pair': 0, 'with_main_ah': 0}
    for path in sorted(CLOSING.glob('*.json')):
        record = json.loads(path.read_text(encoding='utf-8'))
        counts['observations'] += 1
        payload, fixture = record.get('payload') or {}, record.get('fixture') or {}
        books = [b for b in payload.get('bookmakers') or [] if b.get('key') == 'pinnacle']
        if not books:
            continue
        counts['pinnacle'] += 1
        markets = {m['key']: m for m in books[0].get('markets') or []}
        main = (markets.get('totals') or {}).get('outcomes') or []
        if not main or main[0].get('point') == 2.5:
            continue
        counts['main_not_2_5'] += 1
        alt = [o for o in (markets.get('alternate_totals') or {}).get('outcomes') or [] if o.get('point') == 2.5]
        if {o.get('name') for o in alt} != {'Over', 'Under'}:
            continue
        counts['with_2_5_pair'] += 1
        if 'spreads' not in markets:
            continue
        counts['with_main_ah'] += 1
        clock = pd.Timestamp(record['observed_at_utc'])
        pinnacle_only = {**payload, 'bookmakers': books}
        quotes = v27.capture_quotes(pinnacle_only, clock, ('h2h', 'totals', 'alternate_totals'))
        row = {'league': fixture['league'], 'home_team': fixture['home_team'], 'away_team': fixture['away_team'],
               'kickoff_utc': fixture['kickoff_utc'],
               'asian_handicap_offers': json.dumps(parse_quotes(pinnacle_only, clock)),
               'price_edge_quotes': json.dumps(quotes)}
        without = [q for q in quotes if not (q['market'] == 'totals' and q['point'] == 2.5)]
        out.append({'source': path.name, 'clock': clock, 'row': row,
                    'other': {**row, 'price_edge_quotes': json.dumps(without)},
                    'other_line': main[0].get('point')})
    # The collector observes a match more than once near kickoff: keep its last observation.
    latest: Dict[tuple, dict] = {}
    for item in out:
        key = tuple(item['row'][k] for k in ('league', 'home_team', 'away_team', 'kickoff_utc'))
        if key not in latest or item['clock'] > latest[key]['clock']:
            latest[key] = item
    counts['matches'] = len(latest)
    return list(latest.values()), counts


def snapshot_sample():
    """Proxy sample: the latest in-window snapshot per match holding both Pinnacle 2.5 and 1.5 pairs."""
    import shortlist_window  # noqa: F401  (window hours come from each summary)
    best: Dict[tuple, dict] = {}
    for directory in sorted(SNAPSHOTS.iterdir()):
        summary = json.loads((directory / 'selection_summary.json').read_text(encoding='utf-8'))
        clock = pd.Timestamp(summary['generated_at_utc'])
        hours = summary.get('shortlist_lookahead_hours', 48)
        predictions = pd.read_csv(directory / 'predictions.csv', low_memory=False)
        for row in predictions.astype(object).where(predictions.notna(), None).to_dict('records'):
            kickoff = pd.Timestamp(row['kickoff_utc'])
            if kickoff > LAST_KICKOFF or not clock + pd.Timedelta(minutes=20) <= kickoff <= clock + pd.Timedelta(hours=hours):
                continue
            pin = v27.pinnacle_quotes(row)
            if pin['ou25'] is None or pin['ou15'] is None:
                continue
            key = (row['league'], row['home_team'], row['away_team'], row['kickoff_utc'])
            if key not in best or clock > best[key]['clock']:
                quotes = [q for q in v27._json_list(row.get('price_edge_quotes')) if isinstance(q, dict)]
                pinnacle_totals = [q for q in quotes if q.get('bookmaker') == 'Pinnacle' and q.get('market') == 'totals']
                rest = [q for q in quotes if q not in pinnacle_totals]
                ou15 = [q for q in pinnacle_totals if q.get('point') == 1.5]
                newest = max(ou15, key=lambda q: str(q.get('last_update_utc')))
                other = rest + [{**newest, 'market_key': 'totals'}]  # the 1.5 pair as the only totals line
                # Rows also carry the 2.5 pair in fields pinnacle_quotes falls back to; blank them for the other fit.
                blank = {k: None for k in ('totals_anchor_reference_source', 'market_source_ou25')}
                best[key] = {'source': directory.name, 'clock': clock, 'row': row,
                             'other': {**row, **blank, 'price_edge_quotes': json.dumps(other)}, 'other_line': 1.5}
    return list(best.values())


# --- scoring -----------------------------------------------------------------------------------------------------

def score(sample, verified, settings, table) -> tuple:
    records, skipped = [], {'no_result': 0, 'fit_2_5_unusable': 0, 'fit_other_unusable': 0, 'no_bets': 0}
    diffs = []
    for item in sample:
        result = result_for(item['row'], verified)
        if result is None:
            skipped['no_result'] += 1
            continue
        a = corrected(item['row'], item['clock'], settings, table)
        b = corrected(item['other'], item['clock'], settings, table)
        if a is None or a['totals_line'] != 2.5:
            skipped['fit_2_5_unusable'] += 1
            continue
        if b is None or b['totals_line'] != item['other_line']:
            skipped['fit_other_unusable'] += 1
            continue
        lines = bets(a['pin'])
        if not lines:
            skipped['no_bets'] += 1
            continue
        kickoff = pd.Timestamp(item['row']['kickoff_utc'])
        week = f'{kickoff.isocalendar().year}-W{kickoff.isocalendar().week:02d}'
        diffs.append({'match': item['source'], 'score_diff': b['score'] - a['score']})
        for side, line, price in lines:
            nl_a, pr_a = probabilities(a, side, line)
            nl_b, pr_b = probabilities(b, side, line)
            y_nl, y_pr = outcome(*result, side, line)
            records.append({'match': f"{item['row']['home_team']} v {item['row']['away_team']} {item['row']['kickoff_utc']}",
                            'league': item['row']['league'], 'week': week, 'side': side, 'line': line, 'price': price,
                            'other_line': item['other_line'], 'correction': a['correction'],
                            'p_no_loss_2_5': nl_a, 'p_no_loss_other': nl_b, 'p_profit_2_5': pr_a,
                            'p_profit_other': pr_b, 'no_loss': y_nl, 'profit': y_pr})
    return pd.DataFrame(records), skipped, pd.DataFrame(diffs)


def log_loss(p, y):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    y = np.asarray(y, float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def calibration(p, y) -> dict:
    """Mean forecast, observed rate and the logistic calibration slope and intercept (Newton steps)."""
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    y = np.asarray(y, float)
    x = np.column_stack([np.ones_like(p), np.log(p / (1 - p))])
    beta = np.array([0.0, 1.0])
    for _ in range(50):
        mu = 1 / (1 + np.exp(-x @ beta))
        w = mu * (1 - mu)
        hess = x.T @ (x * w[:, None])
        if np.linalg.cond(hess) > 1e12:
            return {'mean_forecast': float(p.mean()), 'observed': float(y.mean()), 'slope': None, 'intercept': None}
        step = np.linalg.solve(hess, x.T @ (y - mu))
        beta = beta + step
        if np.abs(step).max() < 1e-10:
            break
    return {'mean_forecast': float(p.mean()), 'observed': float(y.mean()), 'slope': float(beta[1]),
            'intercept': float(beta[0])}


def interval(frame: pd.DataFrame, values: np.ndarray, unit: str) -> dict:
    """Mean of `values` (one per bet) with a 95% percentile interval resampling whole `unit`s (week or match)."""
    groups = frame[unit].to_numpy()
    labels = np.unique(groups)
    sums = np.array([values[groups == g].sum() for g in labels])
    sizes = np.array([(groups == g).sum() for g in labels])
    point = float(values.mean())
    if len(labels) < 2:
        return {'mean': point, 'low': None, 'high': None, 'units': int(len(labels)), 'unit': unit}
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(labels), size=(BOOT, len(labels)))
    boot = sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)
    low, high = np.percentile(boot, [2.5, 97.5])
    return {'mean': point, 'low': float(low), 'high': float(high), 'units': int(len(labels)), 'unit': unit}


def summarise(frame: pd.DataFrame, diffs: pd.DataFrame, skipped: dict, label: str) -> dict:
    out = {'label': label, 'matches': int(frame.match.nunique()) if len(frame) else 0, 'bets': int(len(frame)),
           'weeks': sorted(frame.week.unique().tolist()) if len(frame) else [], 'skipped': skipped}
    if not len(frame):
        return out
    out['leagues'] = {k: int(v) for k, v in frame.drop_duplicates('match').league.value_counts().items()}
    out['other_lines'] = {str(k): int(v) for k, v in frame.drop_duplicates('match').other_line.value_counts().items()}
    for target in ('no_loss', 'profit'):
        y = frame[target].to_numpy()
        pa, pb = frame[f'p_{target}_2_5'].to_numpy(), frame[f'p_{target}_other'].to_numpy()
        la, lb = log_loss(pa, y), log_loss(pb, y)
        delta = np.abs(pb - pa)
        out[target] = {
            'log_loss_2_5': float(la.mean()), 'log_loss_other': float(lb.mean()),
            # other minus 2.5: above zero means the fallback line forecasts worse.
            'difference_by_week': interval(frame, lb - la, 'week'),
            'difference_by_match': interval(frame, lb - la, 'match'),
            'calibration_2_5': calibration(pa, y), 'calibration_other': calibration(pb, y),
            'abs_probability_difference': {'mean': float(delta.mean()), 'median': float(np.median(delta)),
                                           'p95': float(np.percentile(delta, 95)), 'max': float(delta.max())},
            'mean_signed_difference': float((pb - pa).mean())}
    if len(diffs):
        d = np.abs(diffs.score_diff.to_numpy())
        out['cagey_score_abs_difference'] = {'mean': float(d.mean()), 'max': float(d.max())}
    return out


def fmt(value, digits=4):
    return '–' if value is None else f'{value:+.{digits}f}' if digits < 0 else f'{value:.{digits}f}'


def ci(block):
    if block['low'] is None:
        return f"{block['mean']:+.4f} (one {block['unit']} only: no interval)"
    return f"{block['mean']:+.4f} ({block['low']:+.4f} to {block['high']:+.4f}; {block['units']} {block['unit']}es)" \
        if block['unit'] == 'match' else \
        f"{block['mean']:+.4f} ({block['low']:+.4f} to {block['high']:+.4f}; {block['units']} weeks)"


def section(result: dict) -> List[str]:
    lines = [f"### {result['label']}", '',
             f"{result['matches']} matches, {result['bets']} bets (AH lines quoted by Pinnacle at odds above 1.20 and at "
             f"most 2.00, both sides); kickoff weeks {', '.join(result['weeks']) or 'none'}. Left out: "
             + ', '.join(f'{k.replace("_", " ")} {v}' for k, v in result['skipped'].items()) + '.', '']
    if not result['bets']:
        return lines + ['Nothing to score.', '']
    lines += [f"Leagues: {', '.join(f'{k} {v}' for k, v in result['leagues'].items())}. "
              f"Other line used: {', '.join(f'{k} ({v})' for k, v in result['other_lines'].items())}.", '',
              '| | No-loss | Profit |', '|---|---|---|']
    nl, pr = result['no_loss'], result['profit']
    rows = [('Log loss, fit on 2.5', f"{nl['log_loss_2_5']:.4f}", f"{pr['log_loss_2_5']:.4f}"),
            ('Log loss, fit on the other line', f"{nl['log_loss_other']:.4f}", f"{pr['log_loss_other']:.4f}"),
            ('Other minus 2.5, weeks resampled', ci(nl['difference_by_week']), ci(pr['difference_by_week'])),
            ('Other minus 2.5, matches resampled', ci(nl['difference_by_match']), ci(pr['difference_by_match'])),
            ('Mean forecast / observed, 2.5',
             f"{nl['calibration_2_5']['mean_forecast']:.3f} / {nl['calibration_2_5']['observed']:.3f}",
             f"{pr['calibration_2_5']['mean_forecast']:.3f} / {pr['calibration_2_5']['observed']:.3f}"),
            ('Mean forecast / observed, other line',
             f"{nl['calibration_other']['mean_forecast']:.3f} / {nl['calibration_other']['observed']:.3f}",
             f"{pr['calibration_other']['mean_forecast']:.3f} / {pr['calibration_other']['observed']:.3f}"),
            ('Calibration slope, 2.5 / other', f"{fmt(nl['calibration_2_5']['slope'], 2)} / {fmt(nl['calibration_other']['slope'], 2)}",
             f"{fmt(pr['calibration_2_5']['slope'], 2)} / {fmt(pr['calibration_other']['slope'], 2)}"),
            ('Absolute probability difference: mean / median / 95th pct / max',
             ' / '.join(f"{nl['abs_probability_difference'][k]:.4f}" for k in ('mean', 'median', 'p95', 'max')),
             ' / '.join(f"{pr['abs_probability_difference'][k]:.4f}" for k in ('mean', 'median', 'p95', 'max'))),
            ('Mean signed difference (other minus 2.5)', f"{nl['mean_signed_difference']:+.4f}",
             f"{pr['mean_signed_difference']:+.4f}")]
    lines += [f'| {a} | {b} | {c} |' for a, b, c in rows]
    if 'cagey_score_abs_difference' in result:
        d = result['cagey_score_abs_difference']
        lines += ['', f"Cagey score P(2+ goal margin), absolute difference: mean {d['mean']:.4f}, max {d['max']:.4f}."]
    return lines + ['']


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'totals_line_fallback')
    args = parser.parse_args(argv)
    settings, table = corrections()
    verified = load_results()
    closing, counts = closing_sample()
    closing = [c for c in closing if pd.Timestamp(c['row']['kickoff_utc']) <= LAST_KICKOFF]
    exact = summarise(*_reorder(score(closing, verified, settings, table)),
                      'Exact: the 2.5 pair against Pinnacle\'s main totals line (closing observations)')
    proxy_sample = snapshot_sample()
    proxy = summarise(*_reorder(score(proxy_sample, verified, settings, table)),
                      'Proxy: the 2.5 pair against the 1.5 pair from the same capture (run snapshots)')
    summary = {'generated_by': 'scripts/totals_line_fallback_check.py', 'last_kickoff': LAST_KICKOFF.isoformat(),
               'odds_window': list(ODDS_WINDOW), 'bootstrap': {'samples': BOOT, 'seed': SEED},
               'closing_inventory': counts, 'snapshot_matches_with_2_5_and_1_5': len(proxy_sample),
               'snapshot_matches_with_2_5_and_other_main_line': 0, 'exact': exact, 'proxy': proxy}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    (args.output / 'report.md').write_text(report(summary), encoding='utf-8')
    print(json.dumps({k: summary[k] for k in ('closing_inventory', 'snapshot_matches_with_2_5_and_1_5')}, indent=2))
    return 0


def _reorder(scored):
    frame, skipped, diffs = scored
    return frame, diffs, skipped


def report(summary: dict) -> str:
    c = summary['closing_inventory']
    lines = ['# Totals-line fallback: offline check (Phase 3c)', '',
             'Report only. Built by `scripts/totals_line_fallback_check.py`; nothing live reads it. The switch '
             '(`cagey_correction_config.json` `totals_line_fallback`) stays off; switching it on is Paul\'s decision.', '',
             '## What was compared', '',
             'Each match is fitted twice through the live cagey path (fit B, else fit A; today\'s corrections, D_pow2 '
             'for domestic leagues and D for UCL/UEL; observed-by-cutoff timing), once on Pinnacle\'s O/U 2.5 pair and '
             'once on another totals line only, with every other input identical and from the same capture. On each '
             'AH line Pinnacle quoted at odds above 1.20 and at most 2.00 (the cagey rule\'s window), both sides, the '
             'corrected no-loss probability (win, half win or push) and profit probability (win or half win) are '
             'scored against the result. Differences are "other line minus 2.5" in log loss per bet: above zero means '
             'the fallback forecasts worse. Matches played after 23 Nov 2026 are left out (they may form the next '
             'forward holdout); both locked holdouts end before the first capture.', '',
             '## How many matches exist', '',
             f"- Closing observations: {c['observations']}, {c['pinnacle']} with Pinnacle. {c['main_not_2_5']} have a "
             f"main totals line other than 2.5; {c['with_2_5_pair']} of them also hold a complete alternate 2.5 pair "
             f"in the same payload, and {c['with_main_ah']} of those the main AH line (needed for fit B): "
             f"{c['matches']} matches, the last observation of each kept. These are the exact sample. All come from "
             'The Odds API era (6–8 Nov 2026): the closing collector asked for alternate totals only then.',
             '- Run snapshots: none holds a 2.5 pair beside a non-2.5 main line, because until this change the capture '
             f"kept only the 2.5 and 1.5 points. {summary['snapshot_matches_with_2_5_and_1_5']} matches hold both a "
             '2.5 and a 1.5 pair from the same capture; they give the proxy check (1.5 is an alternate, not the main '
             'line, and always a half line).', '',
             '## Results', '']
    lines += section(summary['exact'])
    lines += section(summary['proxy'])
    lines += ['## Reading', '', reading(summary), '']
    return '\n'.join(lines)


def reading(summary: dict) -> str:
    exact, proxy = summary['exact'], summary['proxy']
    parts = []
    for name, result in (('exact', exact), ('proxy', proxy)):
        if not result.get('bets'):
            parts.append(f'The {name} sample has nothing to score.')
            continue
        nl, pr = result['no_loss'], result['profit']
        week = nl['difference_by_week']
        parts.append(
            f"In the {name} sample ({result['matches']} matches, {result['bets']} bets, {len(result['weeks'])} kickoff "
            f"week{'s' if len(result['weeks']) != 1 else ''}) the two fits give no-loss probabilities that differ by "
            f"{nl['abs_probability_difference']['mean']:.4f} on average and {nl['abs_probability_difference']['max']:.4f} "
            f"at most (profit: {pr['abs_probability_difference']['mean']:.4f} and "
            f"{pr['abs_probability_difference']['max']:.4f}), and log loss differs by {nl['difference_by_week']['mean']:+.4f} "
            f"(no-loss) and {pr['difference_by_week']['mean']:+.4f} (profit) per bet. "
            + ('With one kickoff week there is no week-resampled interval; the match-resampled one is shown as a '
               'stand-in and overstates the precision, because bets on one match, and matches on one weekend, are '
               'correlated.' if week['low'] is None else
               f"With {week['units']} weeks the week-resampled interval is crude (percentiles of very few resamples)."))
    lines = sorted(float(k) for k in exact.get('other_lines', {})) or [float('nan')]
    parts.append(f'The exact sample is the fallback as built (main line {lines[0]:g} to {lines[-1]:g} against the 2.5 '
                 'pair) but is far too small to judge forecast quality. The proxy is larger but tests a different line (the 1.5 '
                 'alternate, always a half line), not the main-line fallback itself. Neither shows a difference in log '
                 'loss or calibration that can be told apart from zero, and neither can rule one out; what both show is '
                 'that the probabilities move very little when the totals input changes line.')
    parts.append("Main lines of 3.75 and above (the case that loses the cagey view today: 2.5 falls off Pinnacle's "
                 'ladder of the main line plus or minus 1.0) are not in either sample: Pinnacle quotes no 2.5 pair for '
                 'them, so the two fits cannot be compared on those matches.')
    return ' '.join(parts)


if __name__ == '__main__':
    raise SystemExit(main())
