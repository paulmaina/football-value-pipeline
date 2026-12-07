"""Master market ratio against today's master on a full Asian handicap ladder (Paul, 7 Dec 2026; docs/plan.md
Phase 11 step 2b). Report only: nothing live changes.

Step 2 (scripts/master_ratio_backtest.py) ran on the files' own offers: home and away win and the main AH line only,
so neither list could pick plus lines and neither resembled the live master. Here every historical match of the
locked master backtest (evaluation_harness.master_league: development, validation and retrospective; the holdout is
refused) gets the offers the live feed has, priced as rule cagey-events-v1 (b) priced its lines:

- real quotes: home win, away win and the main AH line (both sides) at the period bookmaker's own price (Pinnacle to
  15 Jan 2026, Bet365 after);
- priced from M: every other line of the rule's 25 (-3.00 to +3.00 in quarters), both sides, at M's fair odds
  (1 / effective probability from M's goal-margin distribution) divided by 1 + that bookmaker's average AH margin
  (evaluation_harness_config.json, cagey-events-v1 synthetic_ah_margin: Pinnacle 2.70%, Bet365 4.15%); Double Chance
  1X and X2 (and 12, which only the value list can nominate) the same way, from M's P(margin >= 0), P(margin <= 0)
  and P(margin != 0).

Every master rule is unchanged: the value list (research C6, best chance of profit per market group, grouped by label
as profit_shortlist does) and the cagey tier (cagey D, best no-loss per market group, grouped by line as the live tier
does: AH -0.5 with the wins, AH +0.5 with double chance; its 1.15x price guard) nominate within odds (1.20, 2.00]; the
master draws only on their nominations, double chance 1X and X2 only, the tiers, one pick per match, 15 per gameweek
(master_reconciliation.select / select_ratio through evaluation_harness.master_select_week).

Returns are at these prices: real quotes for the wins and the main line, priced from M (not quoted) for everything
else; every figure is flagged with the share of picks priced from M.

    python scripts/master_ratio_ladder_backtest.py --fixtures FIXTURES.pkl --output DIR --stage odds   # before results
    python scripts/master_ratio_ladder_backtest.py --fixtures FIXTURES.pkl --output DIR --stage full

`--stage odds` writes each list's average odds and line mix only (no outcome is read or written), the check Paul asked
for before any result: today's master should average close to live (about 1.25-1.30).
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path
from typing import Dict, List, Mapping

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_ratio_backtest as mrb  # noqa: E402

RESEARCH, FINAL = mrb.RESEARCH, mrb.FINAL
LOW, HIGH = 1.20, 2.00  # the lists' odds window since 24 Nov 2026 (local-research-profit-120-200, -120-200-v6)
GUARD = 1.15  # the cagey tier's price guard (cagey_market_basis.annotate)
WIN, DC, AH = 'match_winner', 'double_chance', 'asian_handicap'
BANDS = ((1.20, 1.30), (1.30, 1.40), (1.40, 1.60), (1.60, 2.00))
REAL, FROM_M = 'real quote', 'priced from M'


def events_rule(cfg: Mapping) -> dict:
    return cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']


# ---------------------------------------------------------------------------
# Offers
# ---------------------------------------------------------------------------

def _p(distribution, keep) -> float:
    margins, probs = (np.asarray(x, float) for x in distribution)
    return float(probs[keep(margins)].sum())


SENSITIVITY = {'width': None, 'margins': None}  # odds-only sensitivity (--live-ladder); never the recorded method


def _margin_at(base: float, distance: float) -> float:
    table = SENSITIVITY['margins']
    if not table:
        return base
    return float(table[min(table, key=lambda d: abs(float(d) - distance))])


def ladder_offers(fixture: Mapping, rule: Mapping) -> List[dict]:
    """Every offer of one match: the real quotes, every other ladder line and double chance priced from M."""
    import market_implied as mi
    from ah_close_backtest import effective_probability, outcome_probabilities
    margin = float(rule['synthetic_ah_margin'][fixture['market_book']]['margin'])
    h, d, a = mi.devig_three_way(*fixture['hda'])
    line, ph, pa = fixture['ah']
    binary = {('home', -.5): h, ('away', -.5): a, ('home', .5): h + d, ('away', .5): d + a}
    m_margins, m_probs = (np.asarray(x, float) for x in fixture['M'])
    offers = [{'market': 'Home win', 'side': 'home', 'line': -.5, 'price': float(fixture['hda'][0]), 'binary': h,
               'price_kind': REAL},
              {'market': 'Away win', 'side': 'away', 'line': -.5, 'price': float(fixture['hda'][2]), 'binary': a,
               'price_kind': REAL}]
    quoted = {('home', round(line * 4)): ph, ('away', round(-line * 4)): pa}
    for side in ('home', 'away'):
        side_margins = m_margins if side == 'home' else -m_margins
        for point in rule['lines']:
            point = float(point)
            main_here = line if side == 'home' else -line
            if SENSITIVITY['width'] is not None and abs(point - main_here) > SENSITIVITY['width'] + 1e-9:
                continue
            price, kind = quoted.get((side, round(point * 4))), REAL
            if price is None:
                margin_line = _margin_at(margin, abs(point - main_here))
                fair = outcome_probabilities(side_margins, m_probs, point)
                q = effective_probability(fair)
                if fair['p_win'] + fair['p_half_win'] + fair['p_loss'] + fair['p_half_loss'] <= 0 or q <= 0:
                    continue
                price, kind = 1 / (q * (1 + margin_line)), FROM_M
            offers.append({'market': f'Asian Handicap {side.title()} {point:+.2f}', 'side': side, 'line': point,
                           'price': float(price), 'binary': binary.get((side, point)), 'price_kind': kind})
    for market, side, keep, p_binary in (('Double Chance 1X', 'home', lambda m: m >= 0, h + d),
                                         ('Double Chance X2', 'away', lambda m: m <= 0, d + a),
                                         ('Double Chance 12', None, lambda m: m != 0, h + a)):
        p = _p(fixture['M'], keep)
        if p > 0:
            offers.append({'market': market, 'side': side, 'line': .5 if side else None, 'price': 1 / (p * (1 + margin)),
                           'binary': p_binary, 'price_kind': FROM_M})
    return offers


def value_group(offer: Mapping) -> str:
    """profit_shortlist / price_edge_cagey_shortlist.market_group for the local research rules: by label."""
    market = offer['market']
    return AH if market.startswith('Asian Handicap ') else DC if market.startswith('Double Chance ') else WIN


def cagey_group(offer: Mapping) -> str:
    """price_edge_cagey_shortlist.market_group for the cagey tier: AH -0.5 with the wins, +0.5 with double chance."""
    if offer['market'] == 'Double Chance 12':
        return DC
    return WIN if offer['line'] == -.5 else DC if offer['line'] == .5 else AH


def _dc12_mass(grid) -> np.ndarray:
    p = _p(grid, lambda m: m != 0)
    return np.array([p, 0., 0., 0., 1 - p])


def ladder_fixture(fixture: Mapping, rcfg: Mapping, rule: Mapping, research: str = RESEARCH) -> List[dict]:
    """evaluation_harness.master_fixture on the ladder offers: the value list and the cagey tier nominate per market
    group within (1.20, 2.00]; every nominated, executable offer (not Double Chance 12) is classified by today's
    master rule (fill_current)."""
    import cagey_sharpen as cs
    import master_rule_v1
    from ah_close_backtest import settle
    previous = master_rule_v1.config(rcfg)
    offers = []
    for o in ladder_offers(fixture, rule):
        if not LOW < o['price'] <= HIGH:
            continue
        grid = fixture.get(research)
        if o['market'] == 'Double Chance 12':
            research_mass = _dc12_mass(grid) if grid is not None else None
            cagey, reference = _dc12_mass(fixture['D']), np.array([o['binary'], 0., 0., 0., 1 - o['binary']])
            won, lost = float(fixture['margin'] != 0), float(fixture['margin'] == 0)
        else:
            research_mass = eh._mass(grid, o['side'], o['line']) if grid is not None else None
            cagey = eh._mass(fixture['D'], o['side'], o['line'])
            reference = (np.array([o['binary'], 0., 0., 0., 1 - o['binary']]) if o['binary'] is not None
                         else eh._mass(fixture['M'], o['side'], o['line']))
            won, lost = settle(fixture['margin'] if o['side'] == 'home' else -fixture['margin'], o['line'])
        r = mr.scored(research_mass, o['price'], 0.) if research_mass is not None else None
        c, m = (mr.scored(x, o['price'], 0.) for x in (cagey, reference))
        offers.append({**o, 'research': research_mass, 'cagey': cagey, 'reference': reference, 'r': r, 'c': c, 'm': m,
                       'kind': cs.offer_line_type(o['market'], o['line']) if o['line'] is not None else None,
                       'return': float(won * (o['price'] - 1) - lost)})
    value, cagey_list = {}, {}
    for o in offers:
        if o['r'] is not None:
            key = (-o['r']['profit'], -o['r']['expected_return'], -o['price'])
            group = value_group(o)
            if group not in value or key < value[group][0]:
                value[group] = (key, o)
        if o['market'] == 'Double Chance 12':
            continue  # value list only (profit_shortlist.dc12_candidates)
        guard = 1 / o['binary'] if o['binary'] is not None else o['c']['fair_odds']
        if o['price'] > GUARD * guard:
            continue
        key = (-o['c']['no_loss'], -o['c']['expected_return'], -o['price'])
        group = cagey_group(o)
        if group not in cagey_list or key < cagey_list[group][0]:
            cagey_list[group] = (key, o)
    pooled = {id(o) for _, o in [*value.values(), *cagey_list.values()]}
    rows = []
    for o in offers:
        if id(o) not in pooled or o['market'] == 'Double Chance 12':  # the master executes 1X and X2 only
            continue
        row = {k: fixture[k] for k in ('phase', 'week', 'league', 'fixture_key', 'market_book', 'home_team',
                                        'away_team')}
        row.update(kickoff_utc=fixture['date'], market=o['market'], handicap_side=o['side'], handicap_line=o['line'],
                   offered_decimal_odds=o['price'], price_kind=o['price_kind'], group_market=cagey_group(o),
                   **{'return': o['return']}, observed_no_loss=float(o['return'] >= -1e-12),
                   observed_profit=float(o['return'] > 1e-12), nominated=True,
                   in_value_shortlist=any(v is o for _, v in value.values()),
                   in_cagey_tier=any(v is o for _, v in cagey_list.values()),
                   research_profit_probability=o['r']['profit'] if o['r'] else None,
                   cagey_profit_probability=o['c']['profit'], market_profit_probability=o['m']['profit'],
                   market_expected_return=o['m']['expected_return'], market_no_loss_probability=o['m']['no_loss'],
                   market_fair_odds=o['m']['fair_odds'], live_eligible=o['price'] <= GUARD * o['m']['fair_odds'])
        arguments = (o['research'], o['cagey'], o['price'], 0., o['m']['no_loss'], o['m']['fair_odds'])
        common = dict(european=False, config=rcfg, pinnacle_profit=mr.profit_chance(o['reference']),
                      cagey_sharpened=None, line_kind=o['kind'])
        current = mr.classify(*arguments, use_sharpened=False, **common)
        row.update(current)
        row['_variants'] = {name: current for name, _ in eh.MASTER_VARIANTS}
        old = master_rule_v1.classify(*arguments, european=False, config=previous)
        row.update({f'{eh.MASTER_PREVIOUS}_group': old['new_master_group'],
                    f'{eh.MASTER_PREVIOUS}_gap_check': old['gap_check']})
        rows.append(row)
    return rows


def ladder_frame(fixtures: List[Mapping], rule: Mapping) -> pd.DataFrame:
    rcfg = mr.load_config()
    if any(f['phase'] not in eh.MASTER_PERIODS for f in fixtures):
        raise ValueError('The ladder backtest reached a period outside development, validation, retrospective')
    weeks: Dict[tuple, List[dict]] = {}
    for f in fixtures:
        weeks.setdefault((f['phase'], f['week']), []).extend(ladder_fixture(f, rcfg, rule))
    return pd.DataFrame([r for key in sorted(weeks) for r in eh.master_select_week(weeks[key], rcfg, FINAL)])


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def line_mix(rows: pd.DataFrame) -> dict:
    return {k: int(v) for k, v in rows.market.map(mrb.market_kind).value_counts().sort_index().items()}


def odds_stage(table: pd.DataFrame) -> dict:
    """Average odds and line mix per list and period, nothing else (no outcome)."""
    out = {}
    lists = mrb.offline_lists(table)
    for period in ('all', *eh.MASTER_PERIODS):
        entry = {}
        for name, rows in lists.items():
            part = rows if period == 'all' else rows.loc[rows.phase.eq(period)]
            entry[name] = {'picks': int(len(part)), 'mean_odds': float(part.offered_decimal_odds.mean()),
                           'median_odds': float(part.offered_decimal_odds.median()),
                           'priced_from_m': float(part.price_kind.eq(FROM_M).mean()),
                           'by_odds_band': {f'{lo:.2f}-{hi:.2f}': int(part.offered_decimal_odds.gt(lo)
                                                                      .__and__(part.offered_decimal_odds.le(hi)).sum())
                                            for lo, hi in BANDS},
                           'line_mix': line_mix(part)}
        out[period] = entry
    return out


def band_stats(rows: pd.DataFrame) -> dict:
    return {f'{lo:.2f}-{hi:.2f}': mrb.list_stats(rows.loc[rows.offered_decimal_odds.gt(lo)
                                                          & rows.offered_decimal_odds.le(hi)]) for lo, hi in BANDS}


def full_figures(table: pd.DataFrame, evaluated: pd.DataFrame, ratio_rule: Mapping) -> dict:
    figures = mrb.offline_figures(table, evaluated, ratio_rule)
    lists = mrb.offline_lists(table)
    for period, entry in figures.items():
        for name, rows in lists.items():
            part = rows.loc[rows.phase.eq(period)]
            entry[name]['priced_from_m'] = float(part.price_kind.eq(FROM_M).mean()) if len(part) else None
            entry[name]['by_odds_band'] = band_stats(part)
            entry[name]['by_price_kind'] = {k: mrb.list_stats(part.loc[part.price_kind.eq(k)]) for k in (REAL, FROM_M)}
    return figures


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def odds_report(stage: dict, source_commit: str) -> str:
    lines = ['# Master market ratio on a full AH ladder: odds and line mix before any result (Phase 11 step 2b)', '',
             'Paul asked for each list\'s average odds and line mix before any result is read; today\'s master should '
             'be close to live (about 1.25-1.30 average). No outcome is read or written at this stage. Real quotes: '
             'home and away win and the main AH line; everything else priced from M plus the period bookmaker\'s AH '
             f'margin (cagey-events-v1 (b)). Generated by `scripts/master_ratio_ladder_backtest.py --stage odds` at '
             f'{source_commit[:12]}.', '',
             '| Period | List | Picks | Average odds | Median odds | Priced from M | 1.20-1.30 | 1.30-1.40 | 1.40-1.60 '
             '| 1.60-2.00 |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for period, entry in stage.items():
        for name in mrb.LISTS:
            s = entry[name]
            bands = ' | '.join(str(v) for v in s['by_odds_band'].values())
            lines.append(f"| {period} | {mrb.LIST_NAMES[name]} | {s['picks']} | {s['mean_odds']:.3f} | "
                         f"{s['median_odds']:.3f} | {100 * s['priced_from_m']:.0f}% | {bands} |")
    lines += ['', '## Line mix', '']
    for period, entry in stage.items():
        for name in mrb.LISTS:
            lines.append(f"- {period}, {mrb.LIST_NAMES[name]}: " +
                         ', '.join(f'{k} {v}' for k, v in entry[name]['line_mix'].items()))
    return '\n'.join(lines) + '\n'


def band_lines(entry: dict) -> List[str]:
    lines = ['| List | Odds band | Picks | No-loss rate | Win rate | Return per bet (95%) | Average odds |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    for name in mrb.LISTS:
        for band, s in entry[name]['by_odds_band'].items():
            lines.append(f"| {mrb.LIST_NAMES[name]} | {band} | {s['picks']} | {mrb._pct(s.get('no_loss_rate'))} | "
                         f"{mrb._pct(s.get('win_rate'))} | {mrb._ci(s.get('flat_stake_return'))} | "
                         f"{s.get('mean_odds', 0) if s['picks'] else 0:.3f} |")
    return lines


def kind_lines(entry: dict) -> List[str]:
    lines = ['| List | Price | Picks | No-loss rate | Win rate | Return per bet (95%) | Average odds |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    for name in mrb.LISTS:
        for kind, s in entry[name]['by_price_kind'].items():
            lines.append(f"| {mrb.LIST_NAMES[name]} | {kind} | {s['picks']} | {mrb._pct(s.get('no_loss_rate'))} | "
                         f"{mrb._pct(s.get('win_rate'))} | {mrb._ci(s.get('flat_stake_return'))} | "
                         f"{s.get('mean_odds', 0) if s['picks'] else 0:.3f} |")
    return lines


def full_report(result: dict) -> str:
    lines = ['# Master market ratio on a full AH ladder: backtest against today\'s master (Phase 11 step 2b)', '',
             'Report only; nothing live changes. Rule `master-market-ratio-v1` against `master-new-fill-rule-v4` on the '
             'same offers: the historical periods with a full AH ladder, real quotes for home and away win and the '
             'main AH line, every other line and 1X/X2 priced from M plus the period bookmaker\'s average AH margin '
             '(cagey-events-v1 (b): Pinnacle 2.70%, Bet365 4.15%). **Returns are at those prices: for picks priced '
             'from M they are not quoted prices**; each table gives the share priced from M, and the returns are '
             'split by price kind. Every master rule unchanged (odds 1.20-2.00, 1X/X2 only, tiers, one pick per '
             'match, 15 a gameweek). Whole kickoff weeks resampled, 2,000 samples, seed 136, 95%. '
             f"Odds and line mix were reported before any result ([odds_check.md](odds_check.md)). Generated by "
             f"`scripts/master_ratio_ladder_backtest.py --stage full` at {result['source_commit'][:12]}.", '']
    for period, entry in result['offline'].items():
        share = ', '.join(f"{mrb.LIST_NAMES[n]} {100 * (entry[n]['priced_from_m'] or 0):.0f}%" for n in mrb.LISTS)
        lines += [f'## {period.capitalize()} ({entry["weeks"]} weeks)', '', f'Picks priced from M: {share}.', '',
                  *mrb.table_lines(entry, 'weeks'), '', 'By group:', '', *mrb.group_lines(entry), '',
                  'By odds band:', '', *band_lines(entry), '', 'By price kind:', '', *kind_lines(entry), '',
                  'Line mix:', '', *mrb.mix_line(entry), '']
        empty = entry['ratio']['empty_slots_by_group']
        lines += ['Ratio empty slots: ' + '; '.join(
            f"{mr.RATIO_GROUP_NAMES[g]} {v['empty']} (" + ', '.join(f'{n} {r}' for r, n in v['by_reason'].items() if n)
            + ')' for g, v in empty.items()) + f". Same pick (fixture and market) in both lists: {entry['same_pick']}.", '']
    live = result.get('live')
    if live:
        weeks = result.get('live_weeks', {})
        lines += ['## Live: every run since the release, replayed from recorded decision rows', '',
                  f"{result['live_runs_ok']} runs replayed ({result['live_start']} onwards, graded {result['graded_at_utc'][:16]} "
                  f"UTC); graded picks as the weekly review grades the master. Kickoff weeks covered: "
                  + ', '.join(f'{k} {v}' for k, v in weeks.items()) + '. Too few weeks for the intervals to mean much.',
                  '']
        for label, entry in live.items():
            lines += [f"### {label.replace('_', ' ').capitalize()} ({entry['runs']} runs)", '',
                      *mrb.table_lines(entry, 'runs'), '', 'By group:', '', *mrb.group_lines(entry), '',
                      'Market mix:', '', *mrb.mix_line(entry), '']
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--fixtures', type=Path, required=True,
                        help='pickle of the locked master backtest fixtures (master_league + master_attach_c6)')
    parser.add_argument('--config', type=Path, default=ROOT / 'evaluation_harness_config.json')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stage', choices=('odds', 'full'), required=True)
    parser.add_argument('--live-start', default='2026-11-14')
    parser.add_argument('--live-split', default='2026-11-28')
    parser.add_argument('--live-ladder', type=Path,
                        help='odds stage only: JSON {"width": 1.0, "margins": {"0.25": m, ...}} for a sensitivity check')
    args = parser.parse_args(argv)
    if args.live_ladder:
        if args.stage != 'odds':
            raise ValueError('--live-ladder is an odds-only sensitivity check')
        SENSITIVITY.update(json.loads(args.live_ladder.read_text(encoding='utf-8')))
    cfg = json.loads(args.config.read_text(encoding='utf-8'))
    rule, ratio_rule = events_rule(cfg), mrb.rule()
    fixtures = pickle.loads(args.fixtures.read_bytes())
    if any(f['phase'] == 'holdout' for f in fixtures):
        raise ValueError('holdout rows reached the ladder backtest')
    frame = ladder_frame(fixtures, rule)
    table = mrb.offline_select(frame, ratio_rule)
    args.output.mkdir(parents=True, exist_ok=True)
    commit = eh.git_commit()
    if args.stage == 'odds':
        stage = odds_stage(table)
        (args.output / 'odds_check.json').write_text(json.dumps({'source_commit': commit, 'lists': stage}, indent=2)
                                                     + '\n', encoding='utf-8', newline='\n')
        (args.output / 'odds_check.md').write_text(odds_report(stage, commit), encoding='utf-8', newline='\n')
        print(json.dumps({p: {n: round(e[n]['mean_odds'], 3) for n in mrb.LISTS} for p, e in stage.items()}))
        return 0
    result = {'rule': ratio_rule['version'], 'today': mr.VERSION, 'source_commit': commit,
              'pricing': {'real': 'home win, away win, main AH line at the period bookmaker\'s quote',
                          'from_m': 'every other line and 1X/X2: M fair odds / (1 + synthetic_ah_margin)',
                          'margins': {k: v['margin'] for k, v in rule['synthetic_ah_margin'].items()
                                      if isinstance(v, dict)}},
              'bootstrap': {'samples': 2000, 'seed': 136, 'unit': 'whole kickoff weeks'},
              'offline': full_figures(table, eh.master_evaluated(fixtures), ratio_rule)}
    keep = ['phase', 'week', 'league', 'fixture_key', 'home_team', 'away_team', 'kickoff_utc', 'market',
            'offered_decimal_odds', 'price_kind', 'return', 'observed_no_loss', 'in_value_shortlist', 'in_cagey_tier',
            'ranking_no_loss_probability', 'ranking_profit_probability', 'new_master_rank', 'new_master_tier',
            'new_master_decision', 'ratio_rank', 'ratio_tier', 'ratio_decision', 'ratio_reason', 'market_ratio_group',
            'market_ratio_slot', 'market_ratio_cross_fill']
    chosen = table.new_master_decision.eq('SHORTLISTED') | table.ratio_decision.eq('SHORTLISTED')
    table.loc[chosen, keep].to_csv(args.output / 'offline_picks.csv', index=False, lineterminator='\n')
    picks, runs_out = mrb.live_picks(args.live_start, ratio_rule)
    clock = pd.Timestamp.now(tz='UTC').to_pydatetime()
    graded = mrb.grade_live(picks, clock)
    result.update(live_start=args.live_start, live_split=args.live_split,
                  live_runs_ok=sum(r['status'] == 'ok' for r in runs_out), graded_at_utc=clock.isoformat(),
                  live=mrb.live_figures(graded, runs_out, args.live_split), live_runs=runs_out,
                  live_weeks={name: sorted(g.week.astype(str).unique().tolist()) for name, g in graded.items()})
    result['live_weeks'] = {name: len(weeks) for name, weeks in result['live_weeks'].items()}
    cols = ['snapshot_generated_utc', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market',
            'offered_decimal_odds', 'new_master_rank', 'new_master_tier', 'market_ratio_group', 'market_ratio_slot',
            'market_ratio_cross_fill', 'final_score', 'result_status', 'unit_profit', 'clv']
    pd.concat([g.reindex(columns=cols).assign(list=name) for name, g in graded.items()]).to_csv(
        args.output / 'live_graded_picks.csv', index=False, lineterminator='\n')
    (args.output / 'results.json').write_text(json.dumps(result, indent=2, default=str) + '\n', encoding='utf-8',
                                              newline='\n')
    (args.output / 'report.md').write_text(full_report(result), encoding='utf-8', newline='\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
