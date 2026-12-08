"""Phase 12 step A3, main evidence: the value shortlist under v3 and under the no-loss rule on every saved live run.

Report only; nothing live reads it. Every saved run (football_output_v2/performance/snapshots) made by the v28 policy
under a local-research value rule is rebuilt from its frozen inputs (predictions.csv, which holds every forecast,
quote and the frozen research, and the settings its summary recorded) twice: once with the value rule set to
local-research-profit-120-200-dc12-v3 and once with local-research-no-loss-120-200-v1. Both therefore see the same
fixtures, clock, evidence and Pinnacle quotes (the full ladder each run saved). The picks are then frozen and graded
exactly as the weekly review grades the value list: pre-kickoff runs only, the newest generation's pick per fixture
and market group (performance_tracking.frozen_rows), settled on verified results (price_edge_tracking.grade).

Judged on actual outcomes only: a higher predicted no-loss chance is not evidence of a better pick.

    python scripts/research_no_loss_compare.py --output evaluation/research_no_loss
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import narrow_margin  # noqa: E402
import performance_tracking as pt  # noqa: E402
import price_edge_cagey_shortlist as v28  # noqa: E402
import price_edge_tracking as pet  # noqa: E402
import profit_shortlist as ps  # noqa: E402

RULES = {'v3': ps.RULE_V3, 'no_loss': ps.RULE_NO_LOSS}
REPLAYED_RULES = (ps.RULE_V2, ps.RULE_V3)  # runs recorded under these are rebuilt under both rules
SEED = 20261207
DRAWS = 2000
BAND_MIN = 30
TOLERANCE = 1e-9


def clean(records):
    return [{k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in r.items()} for r in records]


def offer_key(row):
    return (pt.fixture_key(row), str(row.get('market')))


def replay(folder: Path, summary: dict, rule: str):
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], 'value_rule': rule}
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    return predictions, v28.build_shortlist(predictions, pt.utc(summary['generated_at_utc']), None,
                                            summary.get('quote_execution_policy'), settings=settings, model=model)


def master_sources(decisions, summary, predictions):
    """Counts of today's master picks (previous master rule) by nominating list, on one run's replayed decisions."""
    import master_shortlist
    import shortlist_window
    with shortlist_window.scope(summary['shortlist_lookahead_hours']):
        frame, _ = master_shortlist.previous_live(decisions, summary['generated_at_utc'], predictions,
                                                  summary.get('cagey_model_version'),
                                                  master_shortlist.cagey_settings(summary), None, None)
    picks = frame[frame.new_master_decision.eq('SHORTLISTED')]
    value = picks.in_value_shortlist.astype(bool)
    cagey = picks.in_cagey_tier.astype(bool)
    return {'research only': int((value & ~cagey).sum()), 'cagey only': int((~value & cagey).sum()),
            'both': int((value & cagey).sum()), 'picks': int(len(picks))}


def near_equal(stored: pd.DataFrame, selected: pd.DataFrame, rtol: float = 1e-6) -> str:
    """'same picks' when the rows, their order and every column agree, numbers to a relative 1e-6 or an absolute 1e-9 (the stored file
    was written on another platform: cagey fair odds differ in the tenth decimal); else 'differs'."""
    if len(stored) != len(selected) or not set(selected.columns) <= set(stored.columns):
        return 'differs'
    for column in selected.columns:
        a = pd.to_numeric(stored[column], errors='coerce')
        b = pd.to_numeric(selected[column].replace('', None), errors='coerce')
        if a.notna().any() or b.notna().any():
            if not (a.isna().equals(b.isna()) and np.allclose(a.fillna(0), b.fillna(0), rtol=rtol, atol=1e-9)):
                return 'differs'
        else:
            left = stored[column].fillna('').astype(str).replace('nan', '')
            right = selected[column].fillna('').astype(str).replace('nan', '')
            if not left.reset_index(drop=True).equals(right.reset_index(drop=True)):
                return 'differs'
    return 'same picks'


def rebuild_one(root: str, sha: str):
    """One saved run rebuilt under both rules (a worker: everything it returns is plain data)."""
    from shortlist_replay import READ_IDS_AS_TEXT, clean as clean_frame, equivalent
    folder = Path(root) / 'performance' / 'snapshots' / sha[:16]
    summary_path = folder / 'selection_summary.json'
    if not summary_path.exists():
        return {'note': 'no selection summary'}
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    if summary.get('selection_policy_version') != v28.POLICY or summary.get('value_rule') not in REPLAYED_RULES:
        return {'note': f"not rebuilt: {summary.get('selection_policy_version')} / {summary.get('value_rule')}"}
    out = {'note': f"rebuilt: recorded {summary['value_rule']}", 'built': {}, 'sources': {}, 'identity': None}
    tier_rows = None
    for name, rule in RULES.items():
        predictions, (selected, decisions, _) = replay(folder, summary, rule)
        out['built'][name] = clean(selected.to_dict('records'))
        if tier_rows is None:
            tier_rows = v28.cagey_tier_list(decisions, summary.get('cagey_tier_labels_version'))
            out['cagey'] = sorted({offer_key(r) for r in clean(tier_rows.to_dict('records'))})
        if name == 'v3' and summary['value_rule'] == ps.RULE_V3:
            stored = pd.read_csv(folder / 'shortlist.csv', low_memory=False, dtype=READ_IDS_AS_TEXT)
            exact = bool(set(selected.columns) <= set(stored.columns) and equivalent(
                clean_frame(stored[list(selected.columns)]), clean_frame(selected.replace('', None))))
            out['identity'] = 'exact' if exact else near_equal(stored, selected)
        try:
            counts = master_sources(decisions, summary, predictions)
            out['sources'][name] = {**counts, 'runs': 1}
        except Exception as exc:  # older runs the previous master cannot rebuild are counted, not hidden
            out['sources'][name] = {f'master not rebuilt ({type(exc).__name__})': 1}
    return out


def rebuild(root: Path, workers=None):
    from concurrent.futures import ProcessPoolExecutor
    archive = pt.snapshots(root)
    built = {name: [] for name in RULES}
    cagey_offers, notes = {}, Counter()
    sources = {name: Counter() for name in RULES}
    identity = {'checked': 0, 'equal': 0, 'same_picks': [], 'differs': []}
    shas = [meta['git_commit_sha'] for meta, _, _ in archive]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(rebuild_one, [str(root)] * len(shas), shas))
    for (meta, _, _), r in zip(archive, results):
        notes[r['note']] += 1
        if 'built' not in r:
            continue
        for name in RULES:
            built[name].append((meta, [], r['built'][name]))
            sources[name].update(r['sources'][name])
        cagey_offers[meta['git_commit_sha']] = {tuple(k) for k in r['cagey']}
        if r['identity'] is not None:
            identity['checked'] += 1
            if r['identity'] == 'exact':
                identity['equal'] += 1
            elif r['identity'] == 'same picks':
                identity['same_picks'].append(meta['git_commit_sha'][:16])
            else:
                identity['differs'].append(meta['git_commit_sha'][:16])
    return archive, built, cagey_offers, notes, sources, identity


def graded_picks(root: Path, archive, built, cagey_offers, clock):
    from closing_odds import load_observations
    observations, _ = load_observations(root, clock)
    records = list(json.loads((root / 'performance' / 'verified_results.json').read_text(encoding='utf-8')).values())
    out = {}
    for name, runs in built.items():
        rows = pt.frozen_rows(runs, 'shortlist', latest=True)
        frame = pet.grade(pet.bind_event_ids(rows, archive), observations, records, clock)
        if frame.empty:
            out[name] = frame
            continue
        frame = frame[pd.to_numeric(frame.unit_profit, errors='coerce').notna()].copy()
        frame['list'] = name
        frame['unit_profit'] = pd.to_numeric(frame.unit_profit)
        frame['no_loss'] = (frame.unit_profit >= -TOLERANCE).astype(int)
        frame['strict_win'] = (frame.unit_profit > TOLERANCE).astype(int)
        frame['loss'] = (frame.unit_profit < -TOLERANCE).astype(int)
        frame['predicted_no_loss'] = pd.to_numeric(frame.p_no_loss, errors='coerce')
        frame['week'] = frame.kickoff_utc.map(pet._kickoff_week)
        frame['odds'] = pd.to_numeric(frame.offered_decimal_odds)
        frame['odds_band'] = frame.odds.map(lambda o: '1.20-1.40' if o <= 1.4 else '1.40-1.60' if o <= 1.6
                                            else '1.60-1.80' if o <= 1.8 else '1.80-2.00')
        frame['in_cagey_tier_same_run'] = [offer_key(r) in cagey_offers.get(r['snapshot_commit'], set())
                                           for r in frame.to_dict('records')]
        out[name] = frame.sort_values(['kickoff_utc', 'fixture_key', 'value_market_group']).reset_index(drop=True)
    return out


def drawdown(profits) -> float:
    path = np.cumsum(list(profits))
    if not len(path):
        return 0.0
    peak = np.maximum.accumulate(np.concatenate([[0.0], path]))[1:]
    return float((peak - path).max())


def week_bootstrap(frames: dict, statistic, draws=DRAWS, seed=SEED):
    """Point estimate and 95% interval of statistic(per-list frames), whole kickoff weeks resampled (the same
    weeks for every list)."""
    weeks = sorted(set().union(*[set(f.week) for f in frames.values()]))
    point = statistic(frames)
    if len(weeks) < 2:
        return {'estimate': point, 'low': None, 'high': None, 'weeks': len(weeks)}
    by_week = {name: {w: g for w, g in f.groupby('week')} for name, f in frames.items()}
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(draws):
        chosen = rng.choice(weeks, size=len(weeks), replace=True)
        sample = {name: pd.concat([by_week[name][w] for w in chosen if w in by_week[name]] or [f.iloc[:0]])
                  for name, f in frames.items()}
        try:
            value = statistic(sample)
        except ZeroDivisionError:
            continue
        if value is not None and not math.isnan(value):
            values.append(value)
    low, high = np.percentile(values, [2.5, 97.5]) if values else (None, None)
    return {'estimate': point, 'low': float(low) if low is not None else None,
            'high': float(high) if high is not None else None, 'weeks': len(weeks)}


def rate(column):
    return lambda f: float(f[column].mean()) if len(f) else float('nan')


def calibration(frame: pd.DataFrame) -> dict:
    """No-loss calibration by tenth of predicted probability: bands with 30+ picks fail when more than 5 points off
    AND Bonferroni-clear (the cagey-events-v1 band test), plus the no-loss Brier score."""
    from scipy.stats import norm
    data = frame.dropna(subset=['predicted_no_loss'])
    bands = []
    if len(data):
        data = data.assign(band=np.minimum((data.predicted_no_loss * 10).astype(int), 9))
        checked = [g for _, g in data.groupby('band') if len(g) >= BAND_MIN]
        bar = norm.ppf(1 - 0.05 / 2 / max(len(checked), 1))
        for band, g in data.groupby('band'):
            p, y = float(g.predicted_no_loss.mean()), float(g.no_loss.mean())
            z = abs(y - p) / math.sqrt(p * (1 - p) / len(g)) if 0 < p < 1 else None
            fail = bool(len(g) >= BAND_MIN and abs(y - p) > .05 and z is not None and z > bar)
            bands.append({'band': f'{band/10:.1f}-{(band+1)/10:.1f}', 'n': int(len(g)), 'forecast': p, 'observed': y,
                          'z': z, 'bar': float(bar) if len(g) >= BAND_MIN else None, 'fails': fail})
    brier = float(((data.predicted_no_loss - data.no_loss) ** 2).mean()) if len(data) else None
    return {'bands': bands, 'brier': brier, 'forecast_mean': float(data.predicted_no_loss.mean()) if len(data) else None,
            'observed_mean': float(data.no_loss.mean()) if len(data) else None, 'n': int(len(data))}


def figures(frame: pd.DataFrame) -> dict:
    if frame.empty:
        return {'picks': 0}
    return {'picks': int(len(frame)), 'fixtures': int(frame.fixture_key.nunique()), 'weeks': int(frame.week.nunique()),
            'no_loss_rate': float(frame.no_loss.mean()), 'strict_win_rate': float(frame.strict_win.mean()),
            'loss_rate': float(frame.loss.mean()), 'return_per_bet': float(frame.unit_profit.mean()),
            'average_odds': float(frame.odds.mean()), 'max_drawdown_units': drawdown(frame.unit_profit),
            'predicted_no_loss_mean': float(frame.predicted_no_loss.mean()),
            'clv_mean': float(pd.to_numeric(frame.clv, errors='coerce').mean())
            if pd.to_numeric(frame.clv, errors='coerce').notna().any() else None,
            'also_nominated_by_cagey_tier': float(frame.in_cagey_tier_same_run.mean())}


def split(frame: pd.DataFrame, column: str) -> dict:
    return {str(k): figures(g) for k, g in frame.groupby(column, sort=True)}


def compare(graded: dict) -> dict:
    v3, nl = graded['v3'], graded['no_loss']
    lists = {'v3': v3, 'no_loss': nl}
    out = {'lists': {name: figures(f) for name, f in lists.items()}}
    for name, f in lists.items():
        out['lists'][name]['intervals'] = {
            'no_loss_rate': week_bootstrap({name: f}, lambda s, n=name: rate('no_loss')(s[n])),
            'return_per_bet': week_bootstrap({name: f}, lambda s, n=name: rate('unit_profit')(s[n]))}
        out['lists'][name]['calibration'] = calibration(f)
        out['lists'][name]['by_league'] = split(f, 'league')
        out['lists'][name]['by_market_group'] = split(f, 'value_market_group')
        out['lists'][name]['by_odds_band'] = split(f, 'odds_band')
    out['difference_no_loss_minus_v3'] = {
        'no_loss_rate': week_bootstrap(lists, lambda s: rate('no_loss')(s['no_loss']) - rate('no_loss')(s['v3'])),
        'strict_win_rate': week_bootstrap(lists, lambda s: rate('strict_win')(s['no_loss']) - rate('strict_win')(s['v3'])),
        'return_per_bet': week_bootstrap(lists, lambda s: rate('unit_profit')(s['no_loss']) - rate('unit_profit')(s['v3'])),
    }
    key = lambda f: set(zip(f.fixture_key, f.value_market_group, f.market))
    out['same_pick_share'] = len(key(v3) & key(nl)) / max(len(key(v3) | key(nl)), 1)
    return out


def pct(x, d=1):
    return 'n/a' if x is None or (isinstance(x, float) and math.isnan(x)) else f'{100 * x:.{d}f}%'


def interval(i, d=1, signed=False):
    if i is None or i.get('estimate') is None:
        return 'n/a'
    sign = '+' if signed else ''
    body = f"{100 * i['estimate']:{sign}.{d}f}"
    if i.get('low') is None:
        return body + ' (interval n/a)'
    return f"{body} ({100 * i['low']:{sign}.{d}f} to {100 * i['high']:{sign}.{d}f})"


def report(results: dict) -> str:
    lists, diff = results['comparison']['lists'], results['comparison']['difference_no_loss_minus_v3']
    lines = ['# Phase 12 step A3: research shortlist v3 against the no-loss rule', '',
             'Report only; nothing live changes. Written by `scripts/research_no_loss_compare.py`.', '',
             '## Main evidence: every saved live run, rebuilt from its frozen inputs', '',
             f"Runs: {results['runs']}. Rebuilt under both rules from the same predictions, clock, evidence and "
             "Pinnacle quotes (the full ladder each run saved), then frozen and graded as the weekly review grades the "
             "value list (pre-kickoff runs, the newest generation's pick per fixture and market group, verified "
             f"results). Results verified up to the clock {results['clock']}.", '',
             f"v3 rebuilt from the runs recorded under v3 against the stored list, {results['identity']['checked']} runs: "
             f"byte-identical {results['identity']['equal']}; same picks, every column agreeing with numbers to a "
             f"relative 1e-6 or an absolute 1e-9 (cagey fair odds differ in about the tenth decimal: the stored files were written on "
             f"another platform) {len(results['identity']['same_picks'])}; different "
             f"{len(results['identity']['differs'])}" + (f" ({', '.join(results['identity']['differs'])})"
                                                        if results['identity']['differs'] else '') + '.', '',
             '| | v3 | no-loss rule |', '| --- | --- | --- |']
    rows = [('Graded picks', 'picks', lambda v: str(v)), ('Fixtures', 'fixtures', str), ('Kickoff weeks', 'weeks', str),
            ('No-loss rate (pushes count)', 'no_loss_rate', pct), ('Strict win rate', 'strict_win_rate', pct),
            ('Loss rate', 'loss_rate', pct), ('Return per bet (Pinnacle price)', 'return_per_bet', pct),
            ('Average odds', 'average_odds', lambda v: f'{v:.3f}'),
            ('Maximum drawdown (units, flat stake)', 'max_drawdown_units', lambda v: f'{v:.2f}'),
            ('Mean predicted no-loss (research)', 'predicted_no_loss_mean', pct),
            ('Mean closing-line value', 'clv_mean', lambda v: pct(v, 2)),
            ('Also nominated by the cagey tier (same offer, same run)', 'also_nominated_by_cagey_tier', pct)]
    for label, key, fmt in rows:
        lines.append(f"| {label} | {fmt(lists['v3'].get(key)) if lists['v3'].get(key) is not None else 'n/a'} | "
                     f"{fmt(lists['no_loss'].get(key)) if lists['no_loss'].get(key) is not None else 'n/a'} |")
    lines += ['', 'Week-resampled 95% intervals (points):', '',
              f"- No-loss rate: v3 {interval(lists['v3']['intervals']['no_loss_rate'])}; no-loss rule "
              f"{interval(lists['no_loss']['intervals']['no_loss_rate'])}; difference "
              f"{interval(diff['no_loss_rate'], signed=True)}.",
              f"- Strict win rate difference: {interval(diff['strict_win_rate'], signed=True)}.",
              f"- Return per bet: v3 {interval(lists['v3']['intervals']['return_per_bet'])}; no-loss rule "
              f"{interval(lists['no_loss']['intervals']['return_per_bet'])}; difference "
              f"{interval(diff['return_per_bet'], signed=True)}.",
              f"- Same pick under both rules (fixture, group and market): {pct(results['comparison']['same_pick_share'])} "
              "of the picks either list made.", '']
    for name, title in (('v3', 'v3'), ('no_loss', 'No-loss rule')):
        cal = lists[name]['calibration']
        lines += [f'### No-loss calibration, {title}', '',
                  f"Forecast {pct(cal['forecast_mean'])} against observed {pct(cal['observed_mean'])} over {cal['n']} "
                  f"picks; no-loss Brier {cal['brier']:.4f}." if cal['brier'] is not None else 'No graded picks.', '',
                  '| Band | Picks | Forecast | Observed | Fails |', '| --- | --- | --- | --- | --- |']
        lines += [f"| {b['band']} | {b['n']} | {pct(b['forecast'])} | {pct(b['observed'])} | "
                  f"{'yes' if b['fails'] else 'no' if b['n'] >= BAND_MIN else 'under 30'} |" for b in cal['bands']]
        lines.append('')
    for column, title in (('by_market_group', 'market group'), ('by_odds_band', 'odds band'), ('by_league', 'league')):
        lines += [f'### By {title}', '', '| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | '
                  'no-loss return |', '| --- | --- | --- | --- | --- | --- | --- |']
        keys = sorted(set(lists['v3'][column]) | set(lists['no_loss'][column]))
        for k in keys:
            a, b = lists['v3'][column].get(k, {'picks': 0}), lists['no_loss'][column].get(k, {'picks': 0})
            lines.append(f"| {k} | {a['picks']} | {pct(a.get('no_loss_rate'))} | {pct(a.get('return_per_bet'))} | "
                         f"{b['picks']} | {pct(b.get('no_loss_rate'))} | {pct(b.get('return_per_bet'))} |")
        lines.append('')
    lines += ['### Master sources (today\'s master rule on each run\'s rebuilt decisions)', '',
              '| | research only | cagey only | both | master picks | runs |', '| --- | --- | --- | --- | --- | --- |']
    for name, title in (('v3', 'v3'), ('no_loss', 'No-loss rule')):
        s = results['master_sources'][name]
        lines.append(f"| {title} | {s.get('research only', 0)} | {s.get('cagey only', 0)} | {s.get('both', 0)} | "
                     f"{s.get('picks', 0)} | {s.get('runs', 0)} |")
    extra = {k: v for name in results['master_sources'] for k, v in results['master_sources'][name].items()
             if k.startswith('master not rebuilt')}
    if extra:
        lines += ['', f'Runs the previous master could not rebuild: {extra}.']
    lines += ['', 'Runs by recorded rule: ' + '; '.join(f'{k}: {v}' for k, v in sorted(results['notes'].items())) + '.']
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--root', type=Path, default=REPO / 'football_output_v2')
    parser.add_argument('--output', type=Path, default=REPO / 'evaluation' / 'research_no_loss')
    parser.add_argument('--clock', default=None, help='results cutoff (UTC); default now')
    parser.add_argument('--workers', type=int, default=None)
    args = parser.parse_args(argv)
    clock = pd.Timestamp(args.clock or pd.Timestamp.now(tz='UTC')).tz_convert('UTC')
    archive, built, cagey_offers, notes, sources, identity = rebuild(args.root, args.workers)
    graded = graded_picks(args.root, archive, built, cagey_offers, clock)
    results = {'clock': clock.isoformat(), 'runs': len(built['v3']),
               'notes': dict(notes), 'identity': identity, 'master_sources': {k: dict(v) for k, v in sources.items()},
               'comparison': compare(graded)}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(results, indent=2, default=float) + '\n', encoding='utf-8',
                                              newline='\n')
    (args.output / 'report.md').write_text(report(results), encoding='utf-8', newline='\n')
    columns = ['list', 'snapshot_commit', 'snapshot_generated_utc', 'kickoff_utc', 'league', 'home_team', 'away_team',
               'value_market_group', 'market', 'offered_decimal_odds', 'predicted_no_loss', 'research_p_win',
               'research_p_half_win', 'research_p_push', 'research_p_half_loss', 'research_p_loss', 'final_score',
               'result_status', 'unit_profit', 'no_loss', 'strict_win', 'clv', 'in_cagey_tier_same_run', 'week']
    pd.concat([graded['v3'], graded['no_loss']]).reindex(columns=columns).to_csv(
        args.output / 'live_graded_picks.csv', index=False, lineterminator='\n')
    print((args.output / 'report.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
