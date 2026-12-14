"""The Championship's release gate (championship_config.json `gate`, rule championship-ah-no-loss-v1).

Scores every Championship match from 1 Aug 2022, walk-forward as evaluation_harness.evaluate_league forecasts any
domestic league, on AH no-loss reliability per line band, for the research tier (C6S2 as the Championship runs it
without FotMob history: C6 on the frozen eight-league window fit, then C6S2's c6_fallback calibration) and the cagey
tier (D_pow2), with the market grid M beside them. Nothing is fitted on the Championship: the pooled corrections
(C6's windows, C6S2's calibration, D_pow2) are read frozen, so the eight leagues' fits and forecasts are untouched.

    python scripts/championship_release_gate.py --output evaluation/championship_gate          # score, write files
    python scripts/championship_release_gate.py --output evaluation/championship_gate --record # and record once

--record writes the result and the shortlist switch into championship_config.json; it refuses when a result is
already recorded (the gate is scored once).
"""
from __future__ import annotations

import argparse
import gzip
import io
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import evaluation_harness as eh  # noqa: E402
import historical_benchmark as hb  # noqa: E402

LEAGUE = 'Championship'
CONFIG = ROOT / 'championship_config.json'
TIERS = ('research', 'cagey')
COLUMNS = ['phase', 'fixture_key', 'week', 'book', 'side', 'line', 'line_band', 'price', 'y',
           'p_research', 'p_research_c6', 'p_cagey', 'p_market']


def load_config(path: Path = CONFIG) -> dict:
    return json.loads(Path(path).read_text(encoding='utf-8'))


def last_result_date(cache: Path, cfg: dict) -> pd.Timestamp:
    data, _, _ = hb.load_history(Path(cache), LEAGUE, {**cfg, 'test_end_exclusive': '2100-01-01'})
    return pd.Timestamp(data.Date.max())


def harness_config(cache: Path) -> dict:
    """The harness config with the run's end moved to the day after the Championship's last result. In memory only:
    the harness's own league list (the eight leagues of every pooled fit) is not read here and never changes."""
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    end = last_result_date(cache, cfg) + pd.Timedelta(days=1)
    return {**cfg, 'end_exclusive': end.date().isoformat()}


def fold_origin(date, windows) -> pd.Timestamp:
    for origin, stop in windows:
        if origin <= date < stop:
            return origin
    raise ValueError(f'{date} is outside every fold window')


def c6_fit_for(origin: pd.Timestamp, fits: dict) -> dict:
    """The harness's frozen C6 window fit with the latest origin on or before the fold origin (live v5's rule)."""
    usable = [o for o in fits if pd.Timestamp(o) <= origin]
    if not usable:
        raise ValueError(f'no C6 window fit on or before {origin.date()}')
    return fits[max(usable, key=pd.Timestamp)]


def margin_inputs(matrix) -> dict:
    import market_implied as mi
    margins, probs = mi.margin_distribution(np.asarray(matrix, float))
    return {'margins': [int(m) for m in margins], 'margin_probs': [float(p) for p in probs]}


def no_loss(inputs: dict, side: str, line: float) -> float:
    margins, probs = np.asarray(inputs['margins'], int), np.asarray(inputs['margin_probs'], float)
    side_margins = margins if side == 'home' else -margins
    return float(probs[side_margins >= -eh.no_loss_family(line)].sum())


def research_calibrated(p: float, line: float, params: dict) -> float:
    import research_no_loss_calibration as nlc
    family = nlc.family(f'Asian Handicap {line:+.2f}', line)
    group = params['C6S2']['groups']['c6_fallback'][family]
    return float(nlc.apply([min(max(p, 1e-12), 1 - 1e-12)], (group['a'], group['b']))[0])


def bet_rule(gate: dict, harness_cfg: dict) -> dict:
    cagey = harness_cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']
    return {'lines': gate['lines'], 'odds_window': gate['odds_window'],
            'synthetic_ah_margin': cagey['synthetic_ah_margin']}


def score(cache: Path, gate: dict, workers_note: bool = False):
    """(events frame, run metadata)."""
    cfg = harness_config(cache)
    records, folds, coverage, _, sources, calib, research = eh.evaluate_league(
        LEAGUE, str(cache), cfg, False, keep={'C', 'M', 'D', 'D_pow2'}, cagey=('D_pow2',))
    fits = eh.c6_harness_fits()
    params = json.loads((ROOT / 'evaluation' / 'research_no_loss_model' / 'c6s2_frozen_parameters.json')
                        .read_text(encoding='utf-8'))
    windows = eh.fold_windows(cfg, pd.Timestamp(cfg['end_exclusive']))
    rule = bet_rule(gate, cfg)
    market = {(r['phase'], r['fixture_key']): r['cagey'] for r in calib if r['candidate'] == 'M' and 'cagey' in r}
    cagey = {(r['phase'], r['fixture_key']): r['cagey'] for r in calib if r['candidate'] == 'D_pow2' and 'cagey' in r}
    rows, counts = [], Counter()
    for r in research:
        if not r.get('scored'):
            continue
        key = (r['identity']['phase'], r['fixture_key'])
        m = market.get(key)
        if m is None or not np.isfinite(m['margin']):
            counts['no_market_quote'] += 1
            continue
        if key not in cagey:
            counts['no_cagey_grid'] += 1
            continue
        fit = c6_fit_for(fold_origin(pd.Timestamp(r['date']), windows), fits)
        c6 = margin_inputs(eh.c6_matrix(r['goal_rates'], fit))
        bettable = eh.cagey_bettable(m, m, rule)
        counts['matches'] += 1
        if not bettable:
            counts['matches_without_bettable_line'] += 1
        for side, lines in sorted(bettable.items()):
            sign = 1 if side == 'home' else -1
            for line, price, _ in lines:
                p_c6 = no_loss(c6, side, line)
                rows.append({'phase': key[0], 'fixture_key': key[1], 'week': m['week'], 'book': m['book'],
                             'side': side, 'line': float(line), 'line_band': eh.no_loss_family(line),
                             'price': float(price), 'y': int(sign * m['margin'] >= -eh.no_loss_family(line)),
                             'p_research': research_calibrated(p_c6, line, params), 'p_research_c6': p_c6,
                             'p_cagey': no_loss(cagey[key], side, line), 'p_market': no_loss(m, side, line)})
    events = pd.DataFrame(rows, columns=COLUMNS)
    meta = {'end_exclusive': cfg['end_exclusive'], 'folds': len(folds), 'sources': sources,
            'coverage': {k: v for k, v in sorted(coverage.items())}, 'counts': dict(sorted(counts.items()))}
    return events, meta


def bands(p, y, keys, gate: dict) -> list:
    """Tenths of probability with at least band_min_matches distinct matches."""
    p, y, keys = np.asarray(p, float), np.asarray(y, float), np.asarray(keys)
    nbins = int(round(1 / gate['band_width']))
    index = np.minimum(nbins - 1, (p * nbins).astype(int))
    out = []
    for b in np.unique(index):
        m = index == b
        matches = int(len(set(keys[m])))
        mean, observed = float(p[m].mean()), float(y[m].mean())
        se = math.sqrt(mean * (1 - mean) / int(m.sum())) if 0 < mean < 1 else float('nan')
        out.append({'band_lower': round(b / nbins, 2), 'events': int(m.sum()), 'matches': matches,
                    'mean_forecast': mean, 'observed_rate': observed, 'observed_minus_forecast': observed - mean,
                    'z': abs(observed - mean) / se if se and se > 0 else None,
                    'checked': matches >= gate['band_min_matches'],
                    'fails': bool(matches >= gate['band_min_matches']
                                  and abs(observed - mean) > gate['band_max_deviation'])})
    return out


def check(events: pd.DataFrame, column: str, gate: dict) -> dict:
    if events.empty:
        return {'events': 0, 'passes': False, 'reason': 'no events'}
    p, y = events[column].to_numpy(float), events.y.to_numpy(float)
    slope = eh.calibration_slope(p, y)
    per_band, failing = {}, []
    for k, part in events.groupby('line_band'):
        found = bands(part[column], part.y, part.fixture_key, gate)
        bad = [b for b in found if b['fails']]
        failing.extend({'line_band': int(k), **b} for b in bad)
        per_band[f'{int(k):+d}'] = {
            'events': int(len(part)), 'matches': int(part.fixture_key.nunique()),
            'mean_forecast': float(part[column].mean()), 'observed_rate': float(part.y.mean()),
            'slope': eh.calibration_slope(part[column].to_numpy(float), part.y.to_numpy(float)),
            'bands': found, 'failing_bands': len(bad)}
    slope_ok = bool(np.isfinite(slope) and gate['slope_min'] <= slope <= gate['slope_max'])
    return {'events': int(len(events)), 'matches': int(events.fixture_key.nunique()),
            'mean_forecast': float(p.mean()), 'observed_rate': float(y.mean()), 'slope': slope,
            'slope_in_range': slope_ok, 'line_bands': per_band, 'failing_bands': failing,
            'bands_pass': not failing, 'passes': bool(slope_ok and not failing)}


def verdict(events: pd.DataFrame, gate: dict) -> dict:
    tiers = {'research': check(events, 'p_research', gate), 'cagey': check(events, 'p_cagey', gate)}
    context = {'research_c6_uncalibrated': check(events, 'p_research_c6', gate),
               'market_reference': check(events, 'p_market', gate)}
    passes = all(tiers[t]['passes'] for t in TIERS)
    by = {f'{k}': int(v) for k, v in events.groupby(['phase']).fixture_key.nunique().items()} if len(events) else {}
    return {'rule': gate['name'], 'tiers': tiers, 'context': context, 'passes': passes,
            'shortlists': 'included' if passes else 'excluded', 'matches_by_phase': by,
            'events_by_book': {k: int(v) for k, v in events.groupby('book').size().items()} if len(events) else {}}


def gzip_csv(frame: pd.DataFrame) -> bytes:
    text = frame.to_csv(index=False, lineterminator='\n', float_format='%.10g').encode('utf-8')
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode='wb', mtime=0, filename='') as handle:
        handle.write(text)
    return buffer.getvalue()


def pct(value) -> str:
    return '-' if value is None or (isinstance(value, float) and not np.isfinite(value)) else f'{100 * value:.1f}%'


def num(value, digits=3) -> str:
    return '-' if value is None or (isinstance(value, float) and not np.isfinite(value)) else f'{value:.{digits}f}'


def report(result: dict, meta: dict, gate: dict) -> str:
    lines = ['# Championship release gate', '',
             f"Rule `{gate['name']}` (championship_config.json, decided {gate['decided']} before any Championship "
             f"forecast was scored). Matches: every E1 match from 1 Aug 2022 to {meta['end_exclusive']} (exclusive), "
             f"walk-forward ({meta['folds']} folds). Written by `scripts/championship_release_gate.py`.", '',
             f"**Result: {'PASS' if result['passes'] else 'FAIL'}. Shortlists: {result['shortlists']}.**", '',
             '| Tier | Events | Matches | Mean forecast | Observed | Slope | Slope 0.90-1.10 | Failing bands | Passes |',
             '| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |']
    named = [('Research (C6S2, c6_fallback)', result['tiers']['research']), ('Cagey (D_pow2)', result['tiers']['cagey']),
             ('Research, C6 uncalibrated (context)', result['context']['research_c6_uncalibrated']),
             ('Market M (reference)', result['context']['market_reference'])]
    for label, t in named:
        lines.append(f"| {label} | {t['events']:,} | {t['matches']:,} | {pct(t['mean_forecast'])} | "
                     f"{pct(t['observed_rate'])} | {num(t['slope'])} | {'yes' if t['slope_in_range'] else 'no'} | "
                     f"{len(t['failing_bands'])} | {'yes' if t['passes'] else 'no'} |")
    lines += ['', f"Matches by period: {', '.join(f'{k} {v:,}' for k, v in result['matches_by_phase'].items())}. "
              f"Events by bookmaker: {', '.join(f'{k} {v:,}' for k, v in result['events_by_book'].items())}.", '']
    for label, t in named:
        lines += [f'## {label}: per line band', '',
                  '| Line band | Events | Matches | Mean forecast | Observed | Slope (not gated) | Failing bands |',
                  '| --- | ---: | ---: | ---: | ---: | ---: | --- |']
        for k, b in t['line_bands'].items():
            bad = [x for x in b['bands'] if x['fails']]
            text = '; '.join(f"{x['band_lower']:.1f}-{x['band_lower'] + 0.1:.1f}: {x['matches']} matches, "
                             f"{pct(x['mean_forecast'])} vs {pct(x['observed_rate'])} (z {num(x['z'], 2)})" for x in bad)
            lines.append(f"| {k} | {b['events']:,} | {b['matches']:,} | {pct(b['mean_forecast'])} | "
                         f"{pct(b['observed_rate'])} | {num(b['slope'])} | {text or 'none'} |")
        lines.append('')
    lines += ['## Coverage', '', *[f'- {k}: {v:,}' for k, v in meta['counts'].items()], '',
              'Line band k holds the lines k to k + 0.75, which share the no-loss event "side margin >= -k". Events of '
              'one match are nested; each counts once in its probability band, and a band is checked only when it '
              'holds at least 30 distinct matches. The z column is context: the rule gates on the 5-point gap alone.']
    return '\n'.join(lines) + '\n'


def write(output: Path, events: pd.DataFrame, result: dict, meta: dict, gate: dict) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / 'events.csv.gz').write_bytes(gzip_csv(events))
    body = {'rule': gate['name'], 'result': result, 'run': meta}
    (output / 'results.json').write_text(json.dumps(body, indent=2, sort_keys=True, default=float) + '\n',
                                         encoding='utf-8', newline='\n')
    (output / 'report.md').write_text(report(result, meta, gate), encoding='utf-8', newline='\n')


def record(result: dict, path: Path = CONFIG) -> dict:
    config = load_config(path)
    if config.get('result') is not None:
        raise SystemExit('The Championship gate is already recorded; it is scored once.')
    config['result'] = {'passes': result['passes'], 'shortlists': result['shortlists'],
                        'research_passes': result['tiers']['research']['passes'],
                        'cagey_passes': result['tiers']['cagey']['passes'],
                        'report': 'evaluation/championship_gate/report.md'}
    config['shortlists'] = result['shortlists']
    Path(path).write_text(json.dumps(config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    return config


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--record', action='store_true', help='Record the result in championship_config.json (once)')
    args = parser.parse_args(argv)
    gate = load_config()['gate']
    if args.record and load_config().get('result') is not None:
        raise SystemExit('The Championship gate is already recorded; it is scored once.')
    events, meta = score(args.cache, gate)
    result = verdict(events, gate)
    write(args.output, events, result, meta, gate)
    if args.record:
        record(result)
    print(f"{gate['name']}: {'PASS' if result['passes'] else 'FAIL'} (research "
          f"{'pass' if result['tiers']['research']['passes'] else 'fail'}, cagey "
          f"{'pass' if result['tiers']['cagey']['passes'] else 'fail'}); shortlists {result['shortlists']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
