"""Backtest of the master market ratio against today's master (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 2).

Report only: nothing live changes. Both lists run on the same inputs:

1. Offline: the master backtest the 28 Nov 2026 comparison used (master_strong_check: evaluation_harness.master_league,
   locked, development, validation and retrospective; research view C6, cagey view D, the live variant fill_current),
   every gameweek selected on its own matches. Today's master is the harness's new_master_* selection
   (master-new-fill-rule-v4); the ratio master is master_reconciliation.select_ratio on the same classified rows. The
   files hold Home win, Away win and the main Asian handicap line (both sides) only: no double chance, no alternate
   lines.
2. Live: every archived run generated from --live-start (default 14 Nov 2026, the release of master-new-fill-rule-v4;
   the split at 28 Nov 2026, live "previous", is reported too), replayed from its own recorded decision rows through
   the live path (master_shortlist.previous_live, with the run's cagey settings and totals-line switch) with the ratio
   off and on. Each list's picks are graded as the weekly review grades the master: archived pre-kickoff runs only
   (the run's capture and generation clocks before kickoff minus the lead), the newest pre-kickoff generation's pick
   per fixture, Pinnacle prices, verified results (performance/verified_results.json).

Per list and period: picks, no-loss rate, win rate, flat-stake return per bet at the offered (Pinnacle) price, average
odds, how often all 15 slots fill and the slots left empty, slots filled across groups, market mix, and results by
group (the Asian handicap 10 and the other 5). Ratio minus today's master: flat-stake return and no-loss rate per bet,
whole kickoff weeks resampled (the same weeks for both), 2,000 samples, seed 136, 95% interval.

    python scripts/master_ratio_backtest.py --output evaluation/master_market_ratio [--cache-fixtures FILE] [--workers N]
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import warnings
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_shortlist as ms  # noqa: E402

RESEARCH, FINAL = 'C6', 'fill_current'  # as master_strong_check (the 28 Nov 2026 comparison)
TARGET = 15
RATIO_FIELDS = ('rank', 'tier', 'step', 'decision', 'reason')
LISTS = ('today', 'ratio')
LIST_NAMES = {'today': "today's master (master-new-fill-rule-v4)", 'ratio': 'ratio master (master-market-ratio-v1)'}


RULE_FILE = ROOT / 'evaluation' / 'master_market_ratio' / 'rule.json'


def rule() -> dict:
    """The ratio rule as it was live (7-14 Dec 2026), frozen beside this study when the ratio was retired."""
    return {k: v for k, v in json.loads(RULE_FILE.read_text(encoding='utf-8')).items() if k != 'note'}


def market_kind(market: str) -> str:
    """Market mix label: Home win, Away win, 1X, X2, or 'AH <line>' from the backed side's point of view."""
    from asian_handicap import parse_label
    if market in ('Double Chance 1X', 'Double Chance X2'):
        return market.replace('Double Chance ', '')
    if market in ('Home win', 'Away win'):
        return market
    parsed = parse_label(market)
    return f'AH {parsed[1]:+.2f}' if parsed else str(market)


# ---------------------------------------------------------------------------
# Offline
# ---------------------------------------------------------------------------

def build_offline(cache, cfg, workers=None, leagues=None):
    from concurrent.futures import ProcessPoolExecutor
    leagues = list(leagues or cfg['leagues'])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(eh.master_league, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for rows, _ in parts for f in rows]
    eh.master_attach_c6(fixtures, [r for _, research in parts for r in research], cfg)
    frame, _ = eh.master_frame(fixtures, RESEARCH, FINAL)
    return frame, eh.master_evaluated(fixtures)


def offline_select(frame: pd.DataFrame, ratio_rule: Mapping) -> pd.DataFrame:
    """The ratio master per gameweek on the backtest's classified rows (today's master already in new_master_*), and
    today's master re-selected on copies as a check that the inputs are the harness's own."""
    floor = float(mr.load_config()['fill']['step_2_min_no_loss'])
    rows = frame.astype(object).where(frame.notna(), None).to_dict('records')
    weeks: Dict[tuple, List[dict]] = {}
    for r in rows:
        weeks.setdefault((r['phase'], r['week']), []).append(r)
    mismatched = 0
    for part in weeks.values():
        base = [{**r, '_match': r['fixture_key'], 'new_master_nominated': r['nominated'], 'new_master_executable': True,
                 'new_master_labels': r.get('new_master_labels'), 'risky_fill': False} for r in part]
        today = [dict(b) for b in base]
        mr.select(today, TARGET, fill_min_no_loss=floor)
        ratio = [dict(b) for b in base]
        mr.select_ratio(ratio, ratio_rule, fill_min_no_loss=floor)
        for r, t, q in zip(part, today, ratio):
            mismatched += (t['new_master_decision'] == 'SHORTLISTED') != (r['new_master_decision'] == 'SHORTLISTED')
            r.update({f'ratio_{k}': q[f'new_master_{k}'] for k in RATIO_FIELDS})
            r.update(market_ratio_group=q['market_ratio_group'], market_ratio_slot=q['market_ratio_slot'],
                     market_ratio_cross_fill=q['market_ratio_cross_fill'])
    if mismatched:
        raise ValueError(f'today\'s master re-selected on copies differs from the harness on {mismatched} rows')
    out = pd.DataFrame(rows)
    out['market_kind'] = out.market.map(market_kind)
    out['won'] = (out['return'] > 1e-12).astype(float)
    return out


def offline_lists(table: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    return {'today': table.loc[table.new_master_decision.eq('SHORTLISTED')],
            'ratio': table.loc[table.ratio_decision.eq('SHORTLISTED')]}


# ---------------------------------------------------------------------------
# Live
# ---------------------------------------------------------------------------

def live_picks(start: str, ratio_rule: Mapping):
    """Every archived run from `start` replayed with the ratio off and on: (picks per list, per-run fill records)."""
    from previous_master_replay import recorded_decisions, runs
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    from price_edge_tracking import MIN_LEAD_MINUTES
    from performance_tracking import utc
    snapshots = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
    picks = {name: [] for name in LISTS}
    runs_out = []
    for generated, directory, summary in runs(start, snapshots):
        meta_path = directory / 'metadata.json'
        entry = {'snapshot': directory.name, 'generated_at_utc': generated}
        path = recorded_decisions(summary)
        if path is None or not meta_path.exists() or summary.get('validation_required'):
            entry['status'] = 'skipped: no recorded decision rows, no metadata or validation required'
            runs_out.append(entry)
            continue
        meta = json.loads(meta_path.read_text(encoding='utf-8'))
        decisions = pd.read_csv(path, low_memory=False)
        predictions = pd.read_csv(directory / 'predictions.csv', low_memory=False)
        clock = summary.get('generated_at_utc')
        captured, made = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
        entry['status'] = 'ok'
        with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
            warnings.simplefilter('ignore')
            for name, setting in (('today', None), ('ratio', ratio_rule)):
                frame, info = ms.previous_live(decisions, clock, predictions, summary.get('cagey_model_version'),
                                               ms.cagey_settings(summary), None, setting)
                chosen = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
                entry[name] = {'picks': int(len(chosen)), 'all_slots_filled': int(len(chosen)) == TARGET}
                if setting is not None:
                    entry[name]['market_ratio'] = info['market_ratio']
                for row in chosen.astype(object).where(chosen.notna(), None).to_dict('records'):
                    kick = utc(row.get('kickoff_utc'))
                    if kick is None or max(captured, made) > kick - pd.Timedelta(minutes=MIN_LEAD_MINUTES):
                        continue
                    picks[name].append({**row, 'snapshot_commit': meta['git_commit_sha'],
                                        'snapshot_captured_utc': meta['captured_at_utc'],
                                        'snapshot_generated_utc': meta['generated_at_utc'],
                                        'market_ratio_group': mr.ratio_group(row)})
        runs_out.append(entry)
        print(generated, directory.name, entry['today']['picks'], entry['ratio']['picks'], flush=True)
    return picks, runs_out


def grade_live(picks: Dict[str, List[dict]], clock) -> Dict[str, pd.DataFrame]:
    import price_edge_tracking as pet
    from closing_odds import load_observations
    root = ROOT / 'football_output_v2'
    records = list(json.loads((root / 'performance' / 'verified_results.json').read_text(encoding='utf-8')).values())
    observations, _ = load_observations(root, clock)
    out = {}
    for name, rows in picks.items():
        frozen = pet.latest_per_fixture(sorted(rows, key=lambda r: str(r.get('snapshot_captured_utc') or '')))
        graded = pet.grade(frozen, observations, records, clock)
        graded = graded.loc[graded.unit_profit.notna()].copy()
        graded['return'] = pd.to_numeric(graded.unit_profit)
        graded['observed_no_loss'] = graded.result_status.isin(['WON', 'HALF_WON', 'REFUNDED']).astype(float)
        graded['won'] = graded.result_status.isin(['WON', 'HALF_WON']).astype(float)
        graded['week'] = graded.kickoff_utc.map(pet._kickoff_week)
        graded['fixture_key'] = [__import__('performance_tracking').fixture_key(r) for r in graded.to_dict('records')]
        graded['market_kind'] = graded.market.map(market_kind)
        graded['offered_decimal_odds'] = pd.to_numeric(graded.offered_decimal_odds)
        out[name] = graded
    return out


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def list_stats(rows: pd.DataFrame) -> dict:
    if rows.empty:
        return {'picks': 0}
    return {'picks': int(len(rows)), 'fixtures': int(rows.fixture_key.nunique()), 'weeks': int(rows.week.nunique()),
            'no_loss_rate': float(rows.observed_no_loss.mean()), 'win_rate': float(rows.won.mean()),
            'mean_odds': float(rows.offered_decimal_odds.mean()), 'flat_stake_return': eh._week_ratio(rows),
            'market_mix': {k: int(v) for k, v in rows.market_kind.value_counts().sort_index().items()}}


def by_group(rows: pd.DataFrame) -> dict:
    return {g: list_stats(rows.loc[rows.market_ratio_group.eq(g)]) for g in mr.RATIO_GROUPS}


def difference(ratio: pd.DataFrame, today: pd.DataFrame) -> dict:
    if ratio.empty or today.empty:
        return {}
    out = {'flat_stake_return': eh._difference(ratio, today, 'return'),
           'no_loss_rate': eh._difference(ratio, today, 'observed_no_loss'),
           'win_rate': eh._difference(ratio, today, 'won')}
    out['reading'] = eh._reading(out['flat_stake_return'], 'ratio better', 'ratio worse')
    out['no_loss_reading'] = eh._reading(out['no_loss_rate'], 'ratio higher', 'ratio lower')
    return out


def offline_figures(table: pd.DataFrame, evaluated: pd.DataFrame, ratio_rule: Mapping) -> dict:
    lists = offline_lists(table)
    out = {}
    for period in eh.MASTER_PERIODS:
        weeks = sorted(evaluated.loc[evaluated.phase.eq(period)].week.unique())
        part = {k: v.loc[v.phase.eq(period)] for k, v in lists.items()}
        entry = {'weeks': len(weeks)}
        for name, rows in part.items():
            per_week = rows.groupby('week').size().reindex(weeks, fill_value=0)
            stats = list_stats(rows)
            stats.update(weeks_all_15_filled=int((per_week >= TARGET).sum()),
                         empty_slots=int((TARGET - per_week).clip(lower=0).sum()),
                         empty_slots_per_week=float((TARGET - per_week).clip(lower=0).mean()) if weeks else None,
                         by_group=by_group(rows))
            if name == 'ratio':
                stats['filled_across_groups'] = int(rows.market_ratio_cross_fill.eq(True).sum())
                stats['by_slot'] = {g: {'own_group': list_stats(rows.loc[rows.market_ratio_slot.eq(g)
                                                                         & ~rows.market_ratio_cross_fill.eq(True)]),
                                        'across_groups': list_stats(rows.loc[rows.market_ratio_slot.eq(g)
                                                                             & rows.market_ratio_cross_fill.eq(True)])}
                                    for g in mr.RATIO_GROUPS}
                stats['empty_slots_by_group'] = empty_by_group(table.loc[table.phase.eq(period)], weeks, ratio_rule)
            entry[name] = stats
        entry['ratio_minus_today'] = difference(part['ratio'], part['today'])
        entry['same_pick'] = int(len(set(zip(part['ratio'].fixture_key, part['ratio'].market))
                                     & set(zip(part['today'].fixture_key, part['today'].market))))
        out[period] = entry
    return out


def empty_by_group(period_rows: pd.DataFrame, weeks, ratio_rule: Mapping) -> dict:
    """Empty ratio slots per group over the period's weeks, by reason (master_reconciliation.ratio_summary per week;
    a week with no nominated offer leaves every slot empty for 'no unused match ...')."""
    totals = {g: {'empty': 0, 'by_reason': {reason: 0 for reason in mr.RATIO_EMPTY_REASONS}} for g in mr.RATIO_GROUPS}
    slots = mr.ratio_slots(ratio_rule)
    grouped = dict(tuple(period_rows.groupby('week'))) if len(period_rows) else {}
    for week in weeks:
        rows = grouped.get(week)
        if rows is None:
            for g in mr.RATIO_GROUPS:
                totals[g]['empty'] += slots[g]
                totals[g]['by_reason'][mr.RATIO_EMPTY_REASONS[1]] += slots[g]
            continue
        frame = pd.DataFrame({'fixture_key': rows.fixture_key, 'market': rows.market,
                              'new_master_decision': rows.ratio_decision, 'new_master_step': rows.ratio_step,
                              **{c: rows[c] for c in mr.RATIO_COLUMNS}})
        info = mr.ratio_summary(frame, ratio_rule, match_key=lambda r: r['fixture_key'])
        for g, v in info['groups'].items():
            if v['empty'] > 0:
                totals[g]['empty'] += v['empty']
                totals[g]['by_reason'][v['empty_reason']] += v['empty']
    return totals


def live_figures(graded: Dict[str, pd.DataFrame], runs_out: List[dict], split: str) -> dict:
    out = {}
    ok = [r for r in runs_out if r['status'] == 'ok']
    for label, keep in (('all_runs', lambda g: True), (f'since_{split}', lambda g: str(g) >= split)):
        runs_part = [r for r in ok if keep(r['generated_at_utc'][:10])]
        part = {k: v.loc[v.snapshot_generated_utc.astype(str).str[:10].map(keep)] for k, v in graded.items()}
        entry = {'runs': len(runs_part)}
        for name, rows in part.items():
            stats = list_stats(rows)
            stats.update(runs_all_15_filled=sum(r[name]['all_slots_filled'] for r in runs_part),
                         empty_slots=sum(TARGET - r[name]['picks'] for r in runs_part),
                         empty_slots_per_run=(sum(TARGET - r[name]['picks'] for r in runs_part) / len(runs_part)
                                              if runs_part else None),
                         by_group=by_group(rows))
            if name == 'ratio':
                infos = [r['ratio']['market_ratio'] for r in runs_part]
                stats['filled_across_groups_per_run_total'] = sum(i['filled_across_groups'] for i in infos)
                stats['graded_picks_filled_across_groups'] = int(rows.market_ratio_cross_fill.eq(True).sum())
                stats['empty_slots_by_group'] = {
                    g: {'empty': sum(i['groups'][g]['empty'] for i in infos),
                        'by_reason': {reason: sum(i['groups'][g]['empty'] for i in infos
                                                  if i['groups'][g]['empty_reason'] == reason)
                                      for reason in mr.RATIO_EMPTY_REASONS}} for g in mr.RATIO_GROUPS}
                stats['ineligible_market_offers'] = sum(i['ineligible_market_offers']['nominated'] for i in infos)
            entry[name] = stats
        entry['ratio_minus_today'] = difference(part['ratio'], part['today'])
        out[label] = entry
    return out


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _pct(v):
    return '—' if v is None else f'{100 * v:.1f}%'


def _ci(m, scale=100, unit='%'):
    if not m or m.get('value') is None:
        return '—'
    text = f"{scale * m['value']:+.1f}{unit}"
    if m.get('interval_95'):
        lo, hi = m['interval_95']
        text += f' ({scale * lo:+.1f} to {scale * hi:+.1f})'
    return text


def table_lines(entry: dict, unit: str) -> List[str]:
    lines = ['| | Picks | No-loss rate | Win rate | Return per bet (95%) | Average odds | All 15 filled | Empty slots '
             '| Filled across groups |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name in LISTS:
        s = entry[name]
        filled = s.get('weeks_all_15_filled', s.get('runs_all_15_filled'))
        across = s.get('filled_across_groups', s.get('filled_across_groups_per_run_total', '—')) if name == 'ratio' else '—'
        lines.append(f"| {LIST_NAMES[name]} | {s['picks']} | {_pct(s.get('no_loss_rate'))} | {_pct(s.get('win_rate'))} "
                     f"| {_ci(s.get('flat_stake_return'))} | {s.get('mean_odds', 0):.3f} | {filled} of "
                     f"{entry.get('weeks', entry.get('runs'))} {unit} | {s['empty_slots']} | {across} |")
    d = entry['ratio_minus_today']
    lines += ['', f"Ratio minus today's master, per bet: return {_ci(d.get('flat_stake_return'))} "
                  f"(**{d.get('reading', 'not measurable')}**); no-loss rate {_ci(d.get('no_loss_rate'))} "
                  f"(**{d.get('no_loss_reading', 'not measurable')}**); win rate {_ci(d.get('win_rate'))}; "
                  f"{(d.get('flat_stake_return') or {}).get('weeks', 0)} kickoff weeks resampled."]
    return lines


def group_lines(entry: dict) -> List[str]:
    lines = ['| List | Group | Picks | No-loss rate | Win rate | Return per bet (95%) | Average odds |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    for name in LISTS:
        for g in mr.RATIO_GROUPS:
            s = entry[name]['by_group'][g]
            lines.append(f"| {LIST_NAMES[name]} | {mr.RATIO_GROUP_NAMES[g]} | {s['picks']} | {_pct(s.get('no_loss_rate'))} "
                         f"| {_pct(s.get('win_rate'))} | {_ci(s.get('flat_stake_return'))} | "
                         f"{s.get('mean_odds', 0) if s['picks'] else 0:.3f} |")
    return lines


def mix_line(entry: dict) -> List[str]:
    return [f"- {LIST_NAMES[name]}: " + ', '.join(f'{k} {v}' for k, v in entry[name].get('market_mix', {}).items())
            for name in LISTS]


def report(result: dict) -> str:
    lines = ['# Master market ratio: backtest against today\'s master (Phase 11 step 2)', '',
             'Report only; nothing live changes. Rule `master-market-ratio-v1` (10 Asian handicap, 5 home win / away '
             'win / 1X / X2; cross-group fills only with safe or fill picks) against `master-new-fill-rule-v4` on the '
             'same inputs. Return per bet is flat stake at the offered price (Pinnacle; in the offline Bet365 period a '
             'synthetic Pinnacle-like price), whole kickoff weeks resampled, 95%. '
             f"Generated by `scripts/master_ratio_backtest.py` at {result['source_commit'][:12]}.", '']
    off = result.get('offline')
    if off:
        lines += ['## Offline: the master backtest periods of the 28 Nov 2026 comparison', '',
                  'Locked master backtest (`evaluation_harness.master_league`): research C6, cagey D, 15 picks per '
                  'gameweek. The files quote Home win, Away win and the main Asian handicap line only (no 1X/X2, no '
                  'alternate lines), so the other group can hold only home and away wins.', '']
        for period, entry in off.items():
            lines += [f'### {period.capitalize()} ({entry["weeks"]} weeks)', '', *table_lines(entry, 'weeks'), '',
                      'By group:', '', *group_lines(entry), '', 'Market mix:', '', *mix_line(entry), '']
            empty = entry['ratio']['empty_slots_by_group']
            lines += ['Ratio empty slots: ' + '; '.join(
                f"{mr.RATIO_GROUP_NAMES[g]} {v['empty']} (" + ', '.join(f'{n} {r}' for r, n in v['by_reason'].items() if n)
                + ')' for g, v in empty.items()) + f". Same pick (fixture and market) in both lists: {entry['same_pick']}.", '']
    live = result.get('live')
    if live:
        lines += ['## Live: every run since the release, replayed from recorded decision rows', '',
                  f"{result['live_runs_ok']} runs replayed ({result['live_start']} onwards); graded picks as the weekly "
                  'review grades the master (newest pre-kickoff generation per fixture, verified results). '
                  'All-15 and empty slots count runs; picks and returns count graded fixtures. The live graded picks span only '
                  'two or three kickoff weeks, too few for a week-resampled interval to mean much: read the live '
                  'figures as a check that the rule behaves, not as evidence.', '']
        for label, entry in live.items():
            lines += [f"### {label.replace('_', ' ').capitalize()} ({entry['runs']} runs)", '', *table_lines(entry, 'runs'),
                      '', 'By group:', '', *group_lines(entry), '', 'Market mix:', '', *mix_line(entry), '']
            empty = entry['ratio']['empty_slots_by_group']
            lines += ['Ratio empty slots over the runs: ' + '; '.join(
                f"{mr.RATIO_GROUP_NAMES[g]} {v['empty']} (" + ', '.join(f'{n} {r}' for r, n in v['by_reason'].items() if n)
                + ')' for g, v in empty.items()) + f". Nominated offers in neither group: "
                f"{entry['ratio']['ineligible_market_offers']}.", '']
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--config', type=Path, default=ROOT / 'evaluation_harness_config.json')
    parser.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int)
    parser.add_argument('--cache-fixtures', type=Path, help='pickle of the offline frame (built once, reused)')
    parser.add_argument('--live-start', default='2026-11-14')
    parser.add_argument('--live-split', default='2026-11-28')
    parser.add_argument('--skip-offline', action='store_true')
    parser.add_argument('--skip-live', action='store_true')
    args = parser.parse_args(argv)
    ratio_rule = rule()
    result = {'rule': ratio_rule['version'], 'today': mr.VERSION, 'source_commit': eh.git_commit(),
              'bootstrap': {'samples': 2000, 'seed': 136, 'unit': 'whole kickoff weeks'}}
    args.output.mkdir(parents=True, exist_ok=True)
    if not args.skip_offline:
        cfg = json.loads(args.config.read_text(encoding='utf-8'))
        if args.cache_fixtures and args.cache_fixtures.exists():
            frame, evaluated = pickle.loads(args.cache_fixtures.read_bytes())
        else:
            frame, evaluated = build_offline(args.cache, cfg, args.workers)
            if args.cache_fixtures:
                args.cache_fixtures.write_bytes(pickle.dumps((frame, evaluated)))
        if (frame.phase == 'holdout').any():
            raise ValueError('holdout rows reached the ratio backtest')
        table = offline_select(frame, ratio_rule)
        result['offline'] = offline_figures(table, evaluated, ratio_rule)
        keep = ['phase', 'week', 'league', 'fixture_key', 'home_team', 'away_team', 'kickoff_utc', 'market',
                'offered_decimal_odds', 'return', 'observed_no_loss', 'nominated', 'ranking_no_loss_probability',
                'ranking_profit_probability', 'new_master_rank', 'new_master_tier', 'new_master_decision',
                'ratio_rank', 'ratio_tier', 'ratio_decision', 'ratio_reason', 'market_ratio_group',
                'market_ratio_slot', 'market_ratio_cross_fill']
        chosen = table.new_master_decision.eq('SHORTLISTED') | table.ratio_decision.eq('SHORTLISTED')
        table.loc[chosen, keep].to_csv(args.output / 'offline_picks.csv', index=False, lineterminator='\n')
    if not args.skip_live:
        picks, runs_out = live_picks(args.live_start, ratio_rule)
        clock = pd.Timestamp.now(tz='UTC').to_pydatetime()
        graded = grade_live(picks, clock)
        result.update(live_start=args.live_start, live_split=args.live_split,
                      live_runs_ok=sum(r['status'] == 'ok' for r in runs_out), graded_at_utc=clock.isoformat(),
                      live=live_figures(graded, runs_out, args.live_split), live_runs=runs_out)
        cols = ['snapshot_generated_utc', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market',
                'offered_decimal_odds', 'new_master_rank', 'new_master_tier', 'market_ratio_group', 'market_ratio_slot',
                'market_ratio_cross_fill', 'final_score', 'result_status', 'unit_profit', 'clv']
        pd.concat([g.reindex(columns=cols).assign(list=name) for name, g in graded.items()]).to_csv(
            args.output / 'live_graded_picks.csv', index=False, lineterminator='\n')
    (args.output / 'results.json').write_text(json.dumps(result, indent=2, default=str) + '\n', encoding='utf-8',
                                              newline='\n')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
    print(json.dumps({k: {p: v.get('ratio_minus_today') for p, v in result.get(k, {}).items()}
                      for k in ('offline', 'live')}, indent=1, default=str))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
