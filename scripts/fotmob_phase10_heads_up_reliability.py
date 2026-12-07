"""Phase 10 step 6: the Heads-up FotMob facts' reliability test, then roles in selection (offline; report only).

The test and the roles are fixed in evaluation/fotmob_phase10/reliability/choice_rule.md, committed and pushed before
any figure was computed. Nothing live changes; a fact gets a say only if Paul approves a role (STOP).

Picks: the locked offline master backtest (evaluation_harness.master_league, master_attach_c6, master_frame with
research C6 and cagey D, today's master master-new-fill-rule-v4, 15 picks a gameweek); the value shortlist, the cagey
tier and the master. Facts: master_heads_up.fotmob_facts on FotmobFeaturesV2 at the start of each match day, the
store without any holdout match (harness phases and the European holdout), the stored match's referee.

    python scripts/fotmob_phase10_heads_up_reliability.py --output evaluation/fotmob_phase10/reliability \
        [--cache-fixtures FILE] [--workers N]
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
from pathlib import Path
from typing import Dict, List, Mapping

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import evaluation_harness as eh  # noqa: E402
import fotmob_features as ff  # noqa: E402
import master_heads_up as hu  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import research_xg as rx  # noqa: E402

RESEARCH, FINAL = 'C6', 'fill_current'
TARGET = 15
FOTMOB_START = pd.Timestamp('2023-08-01', tz='UTC')
DECIDING = ('development', 'validation')
PERIODS = ('development', 'validation', 'retrospective')  # retrospective: information only
LISTS = {'value shortlist': ('in_value_shortlist', 'research_no_loss_probability'),
         'cagey tier': ('in_cagey_tier', 'cagey_no_loss_probability'),
         'master': (None, 'cagey_no_loss_probability')}
FACTS = hu.FOTMOB_FACTS
DIRECTIONS = ('against', 'for')
MIN_PICKS = 40
SAMPLES, SEED = 2000, 4251
ROLES = ('drop red', 'green before red', 'no red in the top tier')
KEYS = ('offered_decimal_odds', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'handicap_side',
        'handicap_line')


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------

def build_offline(cache: Path, cfg: dict, workers=None):
    from concurrent.futures import ProcessPoolExecutor
    leagues = list(cfg['leagues'])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(eh.master_league, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for rows, _ in parts for f in rows]
    eh.master_attach_c6(fixtures, [r for _, research in parts for r in research], cfg)
    frame, _ = eh.master_frame(fixtures, RESEARCH, FINAL)
    return frame, eh.master_evaluated(fixtures)


def feature_builder(cfg: dict, cache: Path):
    """FotmobFeaturesV2 over the export without any holdout match: the harness's locked store (matches of a holdout
    phase dropped, run end) and the European holdout's matches removed."""
    end = pd.Timestamp(cfg['end_exclusive'])
    base = eh.fotmob_feature_builder(cfg, cache, end, False)
    e = cfg['european']
    start, stop = pd.Timestamp(e['holdout_start']).date(), pd.Timestamp(e['holdout_end_exclusive']).date()
    store = rx.feature_store(base.store, lambda m: not (m.league_key in e['holdout_competitions']
                                                        and start <= m.kickoff.date() < stop))
    return ff.FotmobFeaturesV2(ff.FotmobFeatures(store, base._histories, base.config, [], base.aliases))


def fixture_entry(v2, league: str, home: str, away: str, day) -> dict:
    """The frozen FotMob entry master_heads_up.record would make for this fixture, at the start of its match day,
    with the referee the store names for the match (master_heads_up.fotmob_entry)."""
    import research_fotmob_v2 as rf
    referee = rf.stored_referee(v2.store, league, home, away, day)
    got = v2.match(home, away, league, rx.cutoff(day), referee=referee, families=hu.FOTMOB_FAMILIES)
    return hu.fotmob_entry(league, {'home': home, 'away': away}, got, None, referee,
                           None if referee else 'no referee stored', None)


def facts_frame(frame: pd.DataFrame, v2, rule: Mapping) -> pd.DataFrame:
    """Per offer row: each fact's direction relative to the backed side ('against', 'for' or None)."""
    entries: Dict[str, dict] = {}
    out = {f'fact_{f}': [] for f in FACTS}
    out['fotmob_status'] = []
    for r in frame.to_dict('records'):
        key = r['fixture_key']
        if key not in entries:
            kickoff = pd.Timestamp(r['kickoff_utc'])
            kickoff = kickoff.tz_localize('UTC') if kickoff.tzinfo is None else kickoff
            entries[key] = (fixture_entry(v2, r['league'], r['home_team'], r['away_team'], kickoff.date())
                            if kickoff >= FOTMOB_START and r['league'] in rx.LEAGUES else {'status': 'before FotMob'})
        entry = entries[key]
        found = hu.fotmob_facts(entry, hu.backed_side(r), rule, {'home': r['home_team'], 'away': r['away_team']}) \
            if entry.get('status') in (hu.COMPUTED, hu.STALE) else {'items': []}
        directions = {}
        for fact, direction, _ in found['items']:
            directions[fact] = direction
        for f in FACTS:
            out[f'fact_{f}'].append(directions.get(f))
        out['fotmob_status'].append(entry.get('status'))
    return frame.assign(**out)


# ---------------------------------------------------------------------------
# Reliability
# ---------------------------------------------------------------------------

def list_rows(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    column, probability = LISTS[name]
    picked = frame.new_master_decision.eq('SHORTLISTED') if column is None else frame[column].astype(bool)
    rows = frame.loc[picked].copy()
    rows['_predicted'] = pd.to_numeric(rows[probability], errors='coerce')
    rows = rows.loc[rows._predicted.notna()]
    rows['_diff'] = rows.observed_no_loss - rows._predicted
    return rows


def group_figures(rows: pd.DataFrame) -> dict:
    if rows.empty:
        return {'picks': 0, 'weeks': 0, 'observed_no_loss': None, 'predicted_no_loss': None, 'difference': None}
    diff = eh._resampled({'a': rows}, lambda m: m['a'], '_diff', SAMPLES, SEED)
    return {'picks': int(len(rows)), 'weeks': int(rows.week.nunique()),
            'observed_no_loss': float(rows.observed_no_loss.mean()), 'predicted_no_loss': float(rows._predicted.mean()),
            'difference': diff}


def reliability(frame: pd.DataFrame) -> dict:
    out = {}
    for name in LISTS:
        rows = list_rows(frame, name)
        for fact in FACTS:
            for direction in DIRECTIONS:
                entry = {}
                for period in PERIODS:
                    part = rows.loc[rows.phase.eq(period)]
                    entry[period] = group_figures(part.loc[part[f'fact_{fact}'].eq(direction)])
                entry['reliable'] = reliable(entry, direction)
                out[f'{name} | {fact} | {direction}'] = entry
    return out


def reliable(entry: Mapping, direction: str) -> bool:
    dev, val = entry['development'], entry['validation']
    d, v = dev.get('difference') or {}, val.get('difference') or {}
    if dev['picks'] < MIN_PICKS or d.get('interval_95') is None or v.get('value') is None:
        return False
    low, high = d['interval_95']
    if direction == 'against':
        return d['value'] < 0 and high < 0 and v['value'] < 0
    return d['value'] > 0 and low > 0 and v['value'] > 0


# ---------------------------------------------------------------------------
# Roles
# ---------------------------------------------------------------------------

def week_rows(rows: List[dict]) -> List[dict]:
    """Copies of one gameweek's classified rows (the final variant's fields, as master_frame leaves them) in the form
    master_reconciliation.select reads, as scripts/master_ratio_backtest.py re-selects them."""
    return [{**row, '_match': row['fixture_key'], 'new_master_nominated': row['nominated'],
             'new_master_executable': True, 'risky_fill': False, '_fact': None} for row in rows]


def select_role(rows: List[dict], fact: str, role: str, floor: float) -> List[dict]:
    """Today's master on one gameweek's rows under a role for one fact; returns the temp rows, selection in
    new_master_*. 'today' (role None) is master_reconciliation.select unchanged."""
    temp = week_rows(rows)
    for t, row in zip(temp, rows):
        t['_fact'] = row.get(f'fact_{fact}') if fact else None
    if role == 'drop red':
        for t in temp:
            if t['_fact'] == 'against':
                t['new_master_nominated'] = False
    elif role == 'no red in the top tier':
        for t in temp:
            if t['_fact'] == 'against' and t.get('new_master_group') in mr.RANKED:
                t['new_master_group'] = 'left_out'
    mr.select(temp, TARGET, fill_min_no_loss=floor)
    if role == 'green before red':
        reorder(temp)
    return temp


def reorder(temp: List[dict]) -> None:
    """Green before red within each tier: every step's candidates (select marks them all with their step) in the
    fact's order (for, neither, against), today's order kept within each, then the first 15 across the steps."""
    order = {'for': 0, None: 1, 'against': 2}
    keys = {1: mr._tie_key, 2: mr._fill_key, 3: mr._fill_key}
    names = {1: 'safe', 2: 'fill', 3: 'risky fill'}
    candidates = [t for t in temp if t.get('new_master_step') is not None]
    candidates.sort(key=lambda t: (t['new_master_step'], order[t['_fact']], keys[t['new_master_step']](t)))
    for t in candidates:
        t.update(new_master_rank=None, new_master_tier=None, new_master_decision='BEYOND_TARGET')
    for position, t in enumerate(candidates[:TARGET], 1):
        t.update(new_master_rank=position, new_master_tier=names[t['new_master_step']],
                 new_master_decision='SHORTLISTED')


def role_picks(frame: pd.DataFrame, fact, role) -> pd.DataFrame:
    floor = float(mr.load_config()['fill']['step_2_min_no_loss'])
    records = frame.astype(object).where(frame.notna(), None).to_dict('records')
    weeks: Dict[tuple, List[dict]] = {}
    for r in records:
        weeks.setdefault((r['phase'], r['week']), []).append(r)
    chosen = []
    for key in sorted(weeks):
        rows = weeks[key]
        for r, t in zip(rows, select_role(rows, fact, role, floor)):
            if t['new_master_decision'] == 'SHORTLISTED':
                chosen.append({**{k: r[k] for k in ('phase', 'week', 'fixture_key', 'market', 'offered_decimal_odds',
                                                     'return', 'observed_no_loss')}, 'tier': t['new_master_tier']})
    return pd.DataFrame(chosen, columns=['phase', 'week', 'fixture_key', 'market', 'offered_decimal_odds', 'return',
                                         'observed_no_loss', 'tier'])


def role_figures(picks: pd.DataFrame, today: pd.DataFrame, evaluated: pd.DataFrame) -> dict:
    out = {}
    for period in DECIDING + ('retrospective',):
        a, b = picks.loc[picks.phase.eq(period)], today.loc[today.phase.eq(period)]
        weeks = evaluated.loc[evaluated.phase.eq(period), 'week'].nunique()
        full = int((a.groupby('week').size() >= TARGET).sum())
        mine = {(w, k, m): tier for w, k, m, tier in a[['week', 'fixture_key', 'market', 'tier']].itertuples(index=False)}
        base = {(w, k, m): tier for w, k, m, tier in b[['week', 'fixture_key', 'market', 'tier']].itertuples(index=False)}
        out[period] = {'picks_changed': len(set(mine) - set(base)),
                       'tiers_changed': sum(mine[k] != base[k] for k in set(mine) & set(base)),
                       'picks': int(len(a)), 'no_loss_rate': float(a.observed_no_loss.mean()) if len(a) else None,
                       'return_per_bet': float(a['return'].mean()) if len(a) else None,
                       'weeks': int(weeks), 'weeks_all_15': full,
                       'minus_today': {'no_loss': eh._difference(a, b, 'observed_no_loss'),
                                       'return': eh._difference(a, b, 'return')}}
    return out


def today_figures(today: pd.DataFrame, evaluated: pd.DataFrame) -> dict:
    out = {}
    for period in DECIDING + ('retrospective',):
        a = today.loc[today.phase.eq(period)]
        out[period] = {'picks': int(len(a)), 'no_loss_rate': float(a.observed_no_loss.mean()) if len(a) else None,
                       'return_per_bet': float(a['return'].mean()) if len(a) else None,
                       'weeks': int(evaluated.loc[evaluated.phase.eq(period), 'week'].nunique()),
                       'weeks_all_15': int((a.groupby('week').size() >= TARGET).sum())}
    return out


# ---------------------------------------------------------------------------
# Leakage recorder
# ---------------------------------------------------------------------------

def watch(v2) -> dict:
    """Counts every match the builder reads for a cutoff that had not finished before it (must stay 0)."""
    seen = {'checked': 0, 'late': 0}
    duration = v2.duration
    played, staleness = v2._played, v2.base.staleness

    def _played(team, league_key, cutoff):
        out = played(team, league_key, cutoff)
        seen['checked'] += len(out)
        seen['late'] += sum(m.kickoff + duration >= cutoff for m in out)
        return out

    def _staleness(team, league_key, cutoff_utc, window=None):
        out = staleness(team, league_key, cutoff_utc, window)
        cutoff = ff.utc(cutoff_utc)
        matched = out.get('matched') or []
        seen['checked'] += len(matched)
        seen['late'] += sum(m.kickoff + duration >= cutoff for m in matched)
        return out
    v2._played, v2.base.staleness = _played, _staleness
    return seen


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _pts(value) -> str:
    return 'n/a' if value is None else f'{100 * value:+.1f}'


def _ci(entry) -> str:
    if not entry or entry.get('interval_95') is None:
        return 'n/a'
    low, high = entry['interval_95']
    return f"{_pts(entry['value'])} ({_pts(low)} to {_pts(high)})"


def _rate(value) -> str:
    return 'n/a' if value is None else f'{100 * value:.1f}%'


def report(result: dict) -> str:
    lines = ['# Phase 10 step 6: Heads-up reliability test and roles', '',
             'Offline, report only. The test and the roles were fixed in `choice_rule.md`, committed and pushed before any '
             'figure. Nothing live changes. **STOP: Paul decides whether any fact gets a say.**', '',
             f"Source commit `{result['source_commit']}`. Picks from the locked offline master backtest (research C6, "
             "cagey D, today's master `master-new-fill-rule-v4`, 15 picks a gameweek, main lines only: home win, away "
             "win and the main AH line). Facts at the start of each match day, store without holdout matches.", '',
             '## Leakage checks', '']
    for k, v in result['leakage'].items():
        lines.append(f'- {k}: {v}')
    lines += ['', '## Coverage', '',
              'Picks per list and period, and how many carry FotMob facts (both sides mapped; a stale side still gives '
              'the fresh side\'s facts).', '',
              '| list | period | picks | with facts computed | with any fact |', '|---|---|---|---|---|']
    for row in result['coverage']:
        lines.append(f"| {row['list']} | {row['period']} | {row['picks']} | {row['computed']} | {row['any_fact']} |")
    lines += ['', '## Reliability', '',
              'Observed no-loss rate minus the pick\'s own predicted no-loss probability (points), on the picks the fact '
              'points against or for; 95% interval from whole kickoff weeks resampled. Reliable: development at least '
              f'{MIN_PICKS} picks with the interval entirely on the fact\'s side of zero, and validation\'s point estimate '
              'on the same side.', '']
    for name in LISTS:
        lines += [f'### {name}', '',
                  '| fact | direction | dev picks | dev observed / predicted | dev difference (95%) | val picks | '
                  'val difference (95%) | retro picks | retro difference | reliable |',
                  '|---|---|---|---|---|---|---|---|---|---|']
        for fact in FACTS:
            for direction in DIRECTIONS:
                e = result['reliability'][f'{name} | {fact} | {direction}']
                d, v, r = e['development'], e['validation'], e['retrospective']
                lines.append(
                    f"| {fact} | {direction} | {d['picks']} | {_rate(d['observed_no_loss'])} / "
                    f"{_rate(d['predicted_no_loss'])} | {_ci(d['difference'])} | {v['picks']} | {_ci(v['difference'])} | "
                    f"{r['picks']} | {_ci(r['difference'])} | {'**yes**' if e['reliable'] else 'no'} |")
        lines.append('')
    passed = result['reliable']
    lines += ['## Outcome', '',
              (f"Reliable (fact, direction, list): {', '.join(passed)}." if passed else
               'No fact is reliable on any list under the rule, so no role was tested.'),
              f"{result['tests']} tests, each one-sided at 2.5%: about {result['tests'] * 0.025:.0f} false pass on "
              "development is expected by chance before validation's sign check. The tests are not independent: the "
              'value shortlist and the cagey tier each nominate exactly one offer per match and market group, so they '
              f"always have the same number of picks, and here they share {result['list_overlap']:.0%} of them.", '']
    if result.get('roles'):
        today = result['today']
        lines += ['## Roles on the 15-pick master backtest', '',
                  '| fact | role | period | picks | picks changed / tiers changed | no-loss | return per bet | weeks all 15 '
                  '| no-loss minus today (95%) | return minus today (95%) |', '|---|---|---|---|---|---|---|---|---|---|']
        for period in DECIDING + ('retrospective',):
            t = today[period]
            lines.append(f"| today's master | | {period} | {t['picks']} | | {_rate(t['no_loss_rate'])} | "
                         f"{_pts(t['return_per_bet'])}% | {t['weeks_all_15']} of {t['weeks']} | | |")
        for key, figures in result['roles'].items():
            fact, role = key.split(' | ')
            for period, f in figures.items():
                lines.append(f"| {fact} | {role} | {period} | {f['picks']} | {f['picks_changed']} / "
                             f"{f['tiers_changed']} | {_rate(f['no_loss_rate'])} | "
                             f"{_pts(f['return_per_bet'])}% | {f['weeks_all_15']} of {f['weeks']} | "
                             f"{_ci(f['minus_today']['no_loss'])} | {_ci(f['minus_today']['return'])} |")
        lines.append('')
    lines += ['Not tested (choice rule): weather, absences, price movement, rest and congestion (no historical '
              'pre-kickoff source), stakes and the research gap (not FotMob facts; the weekly review keeps its own bar).',
              '']
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def coverage(frame: pd.DataFrame) -> List[dict]:
    out = []
    for name in LISTS:
        rows = list_rows(frame, name)
        for period in PERIODS:
            part = rows.loc[rows.phase.eq(period)]
            facts = part[[f'fact_{f}' for f in FACTS]].notna().any(axis=1)
            out.append({'list': name, 'period': period, 'picks': int(len(part)),
                        'computed': int(part.fotmob_status.isin([hu.COMPUTED, hu.STALE]).sum()),
                        'any_fact': int(facts.sum())})
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--config', type=Path, default=ROOT / 'evaluation_harness_config.json')
    parser.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int)
    parser.add_argument('--cache-fixtures', type=Path, help='pickle of the offline frame (built once, reused)')
    args = parser.parse_args(argv)
    cfg = json.loads(args.config.read_text(encoding='utf-8'))
    if args.cache_fixtures and args.cache_fixtures.exists():
        frame, evaluated = pickle.loads(args.cache_fixtures.read_bytes())
    else:
        frame, evaluated = build_offline(args.cache, cfg, args.workers)
        if args.cache_fixtures:
            args.cache_fixtures.parent.mkdir(parents=True, exist_ok=True)
            args.cache_fixtures.write_bytes(pickle.dumps((frame, evaluated)))
    v2 = feature_builder(cfg, args.cache)
    seen = watch(v2)
    e = cfg['european']
    leakage = {
        'holdout rows in the backtest': int((frame.phase == 'holdout').sum()),
        'European holdout matches in the store': int(sum(
            m.league_key in e['holdout_competitions']
            and pd.Timestamp(e['holdout_start']).date() <= m.kickoff.date() < pd.Timestamp(e['holdout_end_exclusive']).date()
            for m in v2.store.matches)),
        'store matches of a holdout phase': int(sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                                     for m in v2.store.matches if m.league_key in rx.LEAGUES)),
    }
    if any(leakage.values()):
        raise ValueError(f'leakage: {leakage}')
    rule = hu.load_config()['fotmob_facts']
    frame = facts_frame(frame, v2, rule)
    leakage['matches read that had not finished before the cutoff'] = seen['late']
    leakage['matches read in total'] = seen['checked']
    if seen['late']:
        raise ValueError(f'leakage: {leakage}')
    today = role_picks(frame, None, None)
    harness = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
    if sorted(map(tuple, today[['phase', 'week', 'fixture_key']].values.tolist())) != \
            sorted(map(tuple, harness[['phase', 'week', 'fixture_key']].values.tolist())):
        raise ValueError("today's master re-selected differs from the harness's")
    results = reliability(frame)
    passed = [k for k, v in results.items() if v['reliable']]
    result = {'script': 'scripts/fotmob_phase10_heads_up_reliability.py', 'source_commit': eh.git_commit(),
              'choice_rule': 'evaluation/fotmob_phase10/reliability/choice_rule.md', 'leakage': leakage,
              'bootstrap': {'samples': SAMPLES, 'seed': SEED, 'unit': 'whole kickoff weeks'},
              'min_picks': MIN_PICKS, 'tests': len(results), 'coverage': coverage(frame), 'reliability': results,
              'reliable': passed, 'today': today_figures(today, evaluated),
              'list_overlap': float((frame.in_value_shortlist & frame.in_cagey_tier).sum()
                                    / max(int(frame.in_value_shortlist.sum()), 1))}
    facts = sorted({k.split(' | ')[1] for k in passed}, key=FACTS.index)
    result['roles'] = {f'{fact} | {role}': role_figures(role_picks(frame, fact, role), today, evaluated)
                       for fact in facts for role in ROLES}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(result, indent=2, default=str) + '\n', encoding='utf-8',
                                              newline='\n')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
    print(json.dumps({'reliable': passed, 'leakage': leakage}, indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
