"""C6S2 against C6 on the same live runs: the release's rollback rule (docs/plan.md Phase 12 step B8, 8 Dec 2026).

Reporting only: nothing here changes a list, and nothing switches automatically. Since the release the research
shortlist ranks the domestic leagues by C6S2's no-loss probability (research_no_loss_live; research_config.json
`no_loss` `domestic`). Each saved run that recorded C6S2 (its summary carries `research_no_loss_model`) is compared
with C6 on the same run:

- the live list is the stored one; C6's list is the run rebuilt from its own frozen inputs with every C6S2 block
  ignored (research_no_loss_live.c6_only(); research_rule_review.replay under the run's own value rule). Both are
  graded as the weekly review grades the value list (pre-kickoff runs, the newest generation's pick per fixture and
  market group, verified results);
- the eligible bets are the run's recorded decision rows (raw/shortlist_history, the file its manifest records):
  every research-eligible offer with both C6S2's no-loss probability and C6's (research_no_loss_probability_c6),
  the newest pre-kickoff run's row per fixture and bet, settled on verified results.

Rule (Paul, 8 Dec 2026): after at least MIN_PICKS graded research-shortlist picks over at least MIN_WEEKS kickoff
weeks, with week-resampled 95% intervals, ROLLBACK TRIGGERED at the top of the price-edge report when either
(a) the research shortlist's actual no-loss rate, C6S2 minus C6, or (b) the no-loss log loss on graded eligible bets,
C6 minus C6S2 (so that below zero means C6S2 is worse in both), has its interval entirely below zero. Rolling back is
setting research_config.json no_loss.domestic to "C6" (Paul decides). Each line family's level (mean forecast minus
observed no-loss rate on the graded eligible bets) for C6S2 and C6 is reported every week, report only.

C6S2 everywhere (9 Dec 2026; research_config.json `research_view`): for every saved run whose summary records the
research view (`research_view`), the master's research labels and gaps under C6S2 against C6 replayed on the same
picks (the master file's own C6S2 columns beside its c6_* columns, both from master_reconciliation.classify), and the
value list's advisory stakes (staking.stake_recommendations with the run's staking settings) on research_p_* against
the same stakes on c6_research_p_*. Report only: no rule, nothing switches; no pick or rank depends on either.

Runs made under A2 (the domestic research model since 15 Dec 2026) are left out of both parts: this rule judges C6S2,
and research_a2_review.py compares A2 with C6S2 on its own runs. While A2 is live no new run can count, so the status
says stopped, with the date, the reason and the last figures (research_rule_review.ended); the rule is unchanged, and
setting research_config.json research_model.domestic back to "C6S2" resumes it.
"""
from __future__ import annotations

import io
import json
import math
from collections import Counter
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

import research_rule_review as rrr

VERSION = 'research-no-loss-review-v1'
MIN_PICKS = 150  # graded research-shortlist picks (the live C6S2 list)
MIN_WEEKS = 3
ROLLBACK_TRIGGERED = 'ROLLBACK TRIGGERED'
EPS = 1e-6
FAMILIES = ('ah_plus', 'ah_zero_minus', 'win', 'dc')
SUMMARY_KEY = 'research_no_loss_model'
VIEW_SUMMARY_KEY = 'research_view'
GAP_CHECKS = ('agree', 'research_too_optimistic', 'research_more_pessimistic', 'no_research_check',
              'one_view_missing', 'no_view')
KINDS = ('win', 'half_win', 'push', 'half_loss', 'loss')
STAKE_SETTINGS = ('bankroll', 'multiplier', 'max_fraction', 'max_total_exposure')


def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(number) else number


def eligible_rows(decisions: pd.DataFrame) -> list[dict]:
    """Research-eligible offers carrying both no-loss probabilities, one bet identity each (value_market_group set to
    the bet, so frozen_rows keeps one row per bet; the real group is kept in research_value_market_group)."""
    if decisions.empty or 'research_no_loss_probability_c6' not in decisions:
        return []
    frame = decisions.loc[decisions.get('research_eligibility_status', pd.Series(dtype=object)).eq('ELIGIBLE')]
    out = []
    for row in rrr._clean(frame.to_dict('records')):
        if _number(row.get('research_no_loss_probability')) is None \
                or _number(row.get('research_no_loss_probability_c6')) is None:
            continue
        line = _number(row.get('handicap_line'))
        bet = '|'.join([str(row.get('market')), str(row.get('handicap_side') or ''),
                        '' if line is None else f'{line:+.2f}'])
        out.append({**row, 'research_value_market_group': row.get('value_market_group'), 'value_market_group': bet})
    return out


def _graded_bets(runs, archive, observations, records, clock) -> pd.DataFrame:
    import performance_tracking as pt
    import price_edge_tracking as pet
    import research_no_loss_calibration as nlc
    rows = pt.frozen_rows(runs, 'predictions', latest=True)
    frame = pet.grade(pet.bind_event_ids(rows, archive), observations, records, clock)
    if frame.empty:
        return frame
    frame = frame[pd.to_numeric(frame.unit_profit, errors='coerce').notna()].copy()
    frame['unit_profit'] = pd.to_numeric(frame.unit_profit)
    frame['no_loss'] = (frame.unit_profit >= -rrr.TOLERANCE).astype(int)
    frame['week'] = frame.kickoff_utc.map(pet._kickoff_week)
    frame['p_c6s2'] = pd.to_numeric(frame.research_no_loss_probability, errors='coerce')
    frame['p_c6'] = pd.to_numeric(frame.research_no_loss_probability_c6, errors='coerce')
    frame = frame[frame.p_c6s2.notna() & frame.p_c6.notna()].copy()
    families = []
    for market, line in zip(frame.market, frame.get('handicap_line', pd.Series(index=frame.index, dtype=float))):
        try:
            families.append(nlc.family(str(market), _number(line)))
        except (ValueError, TypeError):
            families.append(None)
    frame['family'] = families
    return frame


def _log_loss(p, y):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    y = np.asarray(y, float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def _log_loss_gain(frame: pd.DataFrame) -> float:
    """Mean log loss of C6 minus C6S2 (positive: C6S2 more accurate)."""
    if not len(frame):
        return float('nan')
    return float(np.mean(_log_loss(frame.p_c6, frame.no_loss) - _log_loss(frame.p_c6s2, frame.no_loss)))


def levels(bets: pd.DataFrame) -> dict:
    """Per line family: graded eligible bets, observed no-loss rate and each model's level (forecast minus observed),
    in points. Report only."""
    out = {}
    for family in FAMILIES:
        part = bets.loc[bets.family.eq(family)] if len(bets) else bets
        if not len(part):
            out[family] = {'bets': 0}
            continue
        observed = float(part.no_loss.mean())
        out[family] = {'bets': int(len(part)), 'observed_no_loss': observed,
                       'level_c6s2_points': 100 * (float(part.p_c6s2.mean()) - observed),
                       'level_c6_points': 100 * (float(part.p_c6.mean()) - observed)}
    return out


def _truthy(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().eq('true')


def master_view(master: pd.DataFrame) -> Optional[dict]:
    """One run's master picks: research labels and gaps under C6S2 (the file's own columns) and under C6 replayed on
    the same picks (its c6_* columns). None when the file was not priced through the research view."""
    import master_reconciliation as mr
    if master is None or 'new_master_decision' not in master or not all(c in master for c in mr.VIEW_COLUMNS):
        return None
    picks = master.loc[master.new_master_decision.eq('SHORTLISTED')].copy()
    # Rows outside the view (UCL/UEL, CE3n; forecasts without a block) carry no c6_* values: C6 replayed is the
    # row's own classification there.
    outside = picks.research_model.isna()
    for live, c6 in (('gap_points', 'c6_gap_points'), ('gap_check', 'c6_gap_check'), ('both_agree', 'c6_both_agree'),
                     ('inspection_flag', 'c6_inspection_flag')):
        picks[c6] = picks[c6].astype(object).where(~outside, picks[live].astype(object))

    def side(gap, check, agree, flag):
        points = pd.to_numeric(picks[gap], errors='coerce').dropna()
        return {'gap_check': {c: int(picks[check].astype(str).eq(c).sum()) for c in GAP_CHECKS},
                'both_agree': int(_truthy(picks[agree]).sum()), 'inspection_flag': int(_truthy(picks[flag]).sum()),
                'gap_points_sum': float(points.sum()), 'gap_points_n': int(len(points))}
    return {'picks': int(len(picks)), 'priced_by_c6s2': int(picks.research_model.astype(str).eq('C6S2').sum()),
            'gap_check_changed': int((picks.gap_check.astype(str) != picks.c6_gap_check.astype(str)).sum()),
            'c6s2': side('gap_points', 'gap_check', 'both_agree', 'inspection_flag'),
            'c6': side('c6_gap_points', 'c6_gap_check', 'c6_both_agree', 'c6_inspection_flag')}


def stakes_view(shortlist: pd.DataFrame, settings: Optional[dict]) -> Optional[dict]:
    """One run's value-list advisory stakes on research_p_* (C6S2 where priced by it) against the same stakes with
    c6_research_p_* in their place. None when the list was not priced through the research view."""
    import staking
    if shortlist is None or not len(shortlist):
        return None
    value = shortlist.loc[shortlist.shortlist_source.eq('value')] if 'shortlist_source' in shortlist else shortlist
    columns = ['c6_research_p_' + k for k in KINDS]
    if 'research_model' not in value or not all(c in value for c in columns):
        return None
    kwargs = {k: float(settings[k]) for k in STAKE_SETTINGS
              if isinstance(settings, dict) and settings.get(k) is not None}
    c6_frame = value.copy()
    priced = value[columns].notna().all(axis=1)
    for kind in KINDS:
        c6_frame.loc[priced, 'research_p_' + kind] = value.loc[priced, 'c6_research_p_' + kind]
    live = pd.to_numeric(staking.stake_recommendations(value, **kwargs)['stake_units'], errors='coerce').fillna(0.)
    c6 = pd.to_numeric(staking.stake_recommendations(c6_frame, **kwargs)['stake_units'], errors='coerce').fillna(0.)
    live, c6 = live.to_numpy(float), c6.to_numpy(float)
    return {'picks': int(len(value)), 'staked_c6s2': int((live > 0).sum()), 'staked_c6': int((c6 > 0).sum()),
            'units_c6s2': float(live.sum()), 'units_c6': float(c6.sum()),
            'picks_with_different_stake': int((np.abs(live - c6) > 1e-9).sum()),
            'abs_difference_units': float(np.abs(live - c6).sum())}


def _add(total: dict, part: Optional[dict]) -> dict:
    if part is None:
        return total
    for key, value in part.items():
        if isinstance(value, dict):
            total[key] = _add(total.get(key, {}), value)
        else:
            total[key] = total.get(key, 0) + value
    return total


def view_figures(runs: list) -> dict:
    """The research view section over runs [(master frame, shortlist frame, staking settings)]."""
    master, stakes = {}, {}
    for frame, shortlist, settings in runs:
        master = _add(master, master_view(frame))
        stakes = _add(stakes, stakes_view(shortlist, settings))
    for name in ('c6s2', 'c6'):
        part = master.get(name)
        if part:
            part['mean_gap_points'] = part['gap_points_sum'] / part['gap_points_n'] if part['gap_points_n'] else None
    return {'runs': len(runs), 'master': master or None, 'stakes': stakes or None}


def _snapshot_csv(path: Path) -> Optional[pd.DataFrame]:
    if not path.exists():
        return None
    try:
        return pd.read_csv(path, low_memory=False)
    except (pd.errors.EmptyDataError, ValueError):
        return None


def review(root, archive, observations, records, clock) -> dict:
    """The comparison over every saved run that recorded C6S2."""
    import decision_history
    import research_no_loss_live as nll
    root = Path(root)
    history = root / 'raw' / decision_history.FOLDER
    live_runs, c6_runs, bet_runs, view_runs, notes, models_run = [], [], [], [], Counter(), []
    for meta, _, shortlist in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        folder = root / 'performance' / 'snapshots' / meta['git_commit_sha'][:16]
        path = folder / 'selection_summary.json'
        if not path.exists():
            continue
        try:
            summary = json.loads(path.read_text(encoding='utf-8'))
        except ValueError:
            continue
        model = (summary.get(SUMMARY_KEY) or {}).get('version')
        if model and summary.get('generated_at_utc'):
            models_run.append((summary['generated_at_utc'], model != nll.A2_VERSION))
        if model == nll.A2_VERSION:  # research_a2_review's runs
            notes['A2 runs left out'] += 1
            continue
        if summary.get(VIEW_SUMMARY_KEY):  # C6S2 everywhere: the run's master and value list as stored
            view_runs.append((_snapshot_csv(folder / 'master_shortlist.csv'), _snapshot_csv(folder / 'shortlist.csv'),
                              summary.get('staking_settings')))
        if not summary.get(SUMMARY_KEY):
            continue
        try:
            with nll.c6_only():
                rebuilt = rrr.replay(folder, summary, summary.get('value_rule'))
        except Exception as exc:  # counted, never hidden: a run that cannot be replayed is left out of both lists
            notes[f'not replayed ({type(exc).__name__})'] += 1
            continue
        notes['runs'] += 1
        live_runs.append((meta, [], shortlist))
        c6_runs.append((meta, [], rrr._clean(rebuilt.to_dict('records'))))
        recorded = decision_history.recorded_for_run(history, folder / 'run_manifest.json',
                                                     summary.get('generated_at_utc'))
        if recorded is None:
            notes['decision rows not recorded'] += 1
            continue
        decisions = pd.read_csv(io.BytesIO(decision_history.read_bytes(recorded)), low_memory=False)
        bet_runs.append((meta, eligible_rows(decisions), []))
    live = rrr._graded(live_runs, archive, observations, records, clock) if live_runs else pd.DataFrame()
    c6 = rrr._graded(c6_runs, archive, observations, records, clock) if c6_runs else pd.DataFrame()
    bets = _graded_bets(bet_runs, archive, observations, records, clock) if bet_runs else pd.DataFrame()
    since = rrr.ended(models_run)
    stopped = since and {'since_utc': since, 'reason': 'A2 replaced C6S2 as the domestic research model, so no new run '
                                                       'counts'}
    out = {'version': VERSION, 'model': nll.VERSION, 'runs': dict(notes), **decide(live, c6, bets, stopped)}
    if view_runs:
        out[VIEW_SUMMARY_KEY] = view_figures(view_runs)
    return out


def decide(live: pd.DataFrame, c6: pd.DataFrame, bets: pd.DataFrame, stopped: Optional[dict] = None) -> dict:
    """Figures, eligibility and the rollback decision from the two graded lists (columns fixture_key, week, no_loss,
    strict_win, unit_profit, offered_decimal_odds) and the graded eligible bets (week, no_loss, p_c6s2, p_c6,
    family); `stopped` ({since_utc, reason}) once no new run can count."""
    out = {'live': rrr._figures(live), 'c6_replayed': rrr._figures(c6),
           'eligible_bets': {'bets': int(len(bets)), 'weeks': int(bets.week.nunique()) if len(bets) else 0},
           'rule': (f'After at least {MIN_PICKS} graded research-shortlist picks over at least {MIN_WEEKS} kickoff weeks, '
                    'a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed '
                    'on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a '
                    'week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is '
                    'setting '
                    'research_config.json no_loss.domestic to "C6".'),
           'levels': levels(bets) if len(bets) else {f: {'bets': 0} for f in FAMILIES}}
    picks, weeks = out['live']['picks'], out['live']['weeks']
    out['eligible'] = bool(picks >= MIN_PICKS and weeks >= MIN_WEEKS)
    reasons = []
    if len(live) and len(c6):
        lists = {'live': live, 'c6': c6}
        out['shortlist_no_loss_rate_c6s2_minus_c6'] = rrr._bootstrap(
            lists, lambda s: rrr._rate('no_loss')(s['live']) - rrr._rate('no_loss')(s['c6']))
        out['shortlist_return_per_bet_c6s2_minus_c6'] = rrr._bootstrap(
            lists, lambda s: rrr._rate('unit_profit')(s['live']) - rrr._rate('unit_profit')(s['c6']))
        high = out['shortlist_no_loss_rate_c6s2_minus_c6']['high']
        if high is not None and high < 0:
            reasons.append('(a) the research shortlist no-loss rate is clearly below C6 replayed on the same runs')
    if len(bets):
        out['log_loss_gain_c6_minus_c6s2'] = rrr._bootstrap({'bets': bets}, lambda s: _log_loss_gain(s['bets']))
        high = out['log_loss_gain_c6_minus_c6s2']['high']
        if high is not None and high < 0:
            reasons.append('(b) the no-loss log loss on graded eligible bets is clearly worse than C6')
    out['triggered'] = bool(out['eligible'] and reasons)
    progress = f'{picks} of {MIN_PICKS} graded picks, {weeks} of {MIN_WEEKS} weeks'
    out['stopped'] = stopped or None
    out['status'] = (ROLLBACK_TRIGGERED if out['triggered'] else rrr.stopped_status(stopped, progress) if stopped
                     else 'keep C6S2' if out['eligible'] else f'collecting ({progress})')
    out['message'] = (f"C6S2 over {picks} graded research-shortlist picks: {'; '.join(reasons)}. Review setting "
                      'research_config.json no_loss.domestic to "C6".') if out['triggered'] else None
    return out


def _gain(i):
    if not i or i.get('estimate') is None:
        return 'n/a'
    body = f"{i['estimate']:+.4f}"
    return body if i.get('low') is None else f"{body} ({i['low']:+.4f} to {i['high']:+.4f})"


def _level(x):
    return 'n/a' if x is None else f'{x:+.1f}'


def markdown(result) -> list[str]:
    if not result:
        return []
    until = result.get('stopped') and rrr.day(result['stopped']['since_utc'])
    lines = ['## Research no-loss model: C6S2 against C6 replayed on the same runs', '',
             f"C6S2 ({result['model']}), {f'live from Phase 12 step B8 until {until}' if until else 'live since Phase 12 step B8'}; C6 rebuilt from each run's frozen inputs with the "
             f"C6S2 blocks ignored. {result['rule']}", '',
             f"Status: **{result['status']}**. Runs: {result['runs'] or 'none yet'}.", '',
             '| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |',
             '|---|---|---|---|---|---|---|---|']
    for label, key in ((f"C6S2 (live{f' until {until}' if until else ''})", 'live'), ('C6 (replayed)', 'c6_replayed')):
        f = result[key]
        lines.append(f"| {label} | {f['picks']} | {f['fixtures']} | {f['weeks']} | {rrr._pct(f.get('no_loss_rate'))} | "
                     f"{rrr._pct(f.get('strict_win_rate'))} | {rrr._pct(f.get('return_per_bet'))} | "
                     f"{'n/a' if f.get('average_odds') is None else format(f['average_odds'], '.3f')} |")
    lines += ['', f"(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): "
              f"{rrr._points(result.get('shortlist_no_loss_rate_c6s2_minus_c6'))}; return per bet "
              f"{rrr._points(result.get('shortlist_return_per_bet_c6s2_minus_c6'))}.",
              f"(b) No-loss log loss, C6 minus C6S2, on {result['eligible_bets']['bets']} graded eligible bets "
              f"(week-resampled 95%): {_gain(result.get('log_loss_gain_c6_minus_c6s2'))}.", '',
              'Level by line family (forecast minus observed no-loss rate, points; report only):', '',
              '| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |', '|---|---|---|---|---|']
    for family in FAMILIES:
        f = result['levels'].get(family, {'bets': 0})
        lines.append(f"| {family} | {f['bets']} | {rrr._pct(f.get('observed_no_loss'))} | "
                     f"{_level(f.get('level_c6s2_points'))} | {_level(f.get('level_c6_points'))} |")
    return lines + [''] + view_markdown(result.get(VIEW_SUMMARY_KEY))


def view_markdown(view) -> list[str]:
    """The research view's section (C6S2 everywhere): master labels and gaps, advisory stakes; report only."""
    if not view:
        return []
    lines = ['### Research view: C6S2 everywhere against C6 replayed (report only)', '',
             f"Runs recorded under the research view: {view['runs']}. No master pick or rank reads the research view; "
             'the master columns compare its labels and gaps on the same picks, the stakes the value list\'s '
             'advisory stakes on the same picks.', '']
    master = view.get('master')
    if master:
        lines += [f"Master picks: {master['picks']} ({master['priced_by_c6s2']} priced by C6S2; gap check changed on "
                  f"{master['gap_check_changed']}).", '',
                  '| research view | agree | research too optimistic | research more pessimistic | no research check | '
                  'both agree | inspection flag | mean gap (points) |', '|---|---|---|---|---|---|---|---|']
        for label, key in (('C6S2 (live)', 'c6s2'), ('C6 (replayed)', 'c6')):
            part = master[key]
            checks = part['gap_check']
            mean = part.get('mean_gap_points')
            lines.append(f"| {label} | {checks.get('agree', 0)} | {checks.get('research_too_optimistic', 0)} | "
                         f"{checks.get('research_more_pessimistic', 0)} | {checks.get('no_research_check', 0)} | "
                         f"{part['both_agree']} | {part['inspection_flag']} | "
                         f"{'n/a' if mean is None else format(mean, '+.1f')} |")
        lines.append('')
    stakes = view.get('stakes')
    if stakes:
        lines += [f"Value-list advisory stakes on {stakes['picks']} picks: C6S2 {stakes['units_c6s2']:.2f} units "
                  f"({stakes['staked_c6s2']} staked), C6 replayed {stakes['units_c6']:.2f} units "
                  f"({stakes['staked_c6']} staked); {stakes['picks_with_different_stake']} picks staked differently, "
                  f"{stakes['abs_difference_units']:.2f} units of absolute difference.", '']
    return lines
