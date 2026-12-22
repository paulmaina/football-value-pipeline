"""The odds cap at 1.50 (Paul, 20 Dec 2026; a direct change, no shadow test): the check of its PR, report only.

Evidence: every settled Asian handicap pick of the weekly review's graded files (football_output_v2/performance/
price_edge_v27: the value list's picks.csv, cagey_tier_picks.csv, master_shortlist_picks.csv) split at 1.50, with
won, refunded and lost counts and the flat-stake return at the recorded Pinnacle price.

Replay: every archived run with the Asian-handicap-only master (14 Dec 2026 on) whose run summary froze Heads-up inputs
is selected again from its archived master file (every offer either list nominated), first as it ran (the check of the
method), then under today's settings without the cap and with it. The lists choose one line per match from Pinnacle's
ladder, so under the cap a nomination above 1.50 is either withdrawn or, when Pinnacle quoted the same team a line of
the same no-loss event (for example +0.50 beside +0.25: both lose only when the team loses) at odds above 1.20 and at
most 1.50 in that run's own forecast, replaced by it: the lists rank by no-loss first, which is the same for the whole
event, so they would have taken it. Two figures are therefore given:
  withdrawn only     no replacement at all (the most the cap can take away);
  with replacements  a capped nomination replaced by the highest-priced same-event line in the window, with the same
                     no-loss and chance figures as the line it replaces (an estimate: rebuilding the lists exactly
                     needs the market fits of the full pipeline).
Lucky_Picks: each run's master, selected each way, is drawn with the run's own seed (lucky_picks.seed; each run on its
own, without the set lock), under lucky-picks-v9 before the cap and the live rule with it. No result is read.

With the research-gap skip and the half-point price-drift skip of PR #355 (master_shortlist_config.json research_gap
and price_drift, if this checkout has them), "today's settings" include them; run it on that branch with the cap
applied here to see both together.

    python scripts/odds_cap_check.py --output evaluation/odds_cap
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Mapping

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import asian_handicap  # noqa: E402
import lucky_picks  # noqa: E402
import master_heads_up  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_shortlist as ms  # noqa: E402

SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
GRADED = ROOT / 'football_output_v2' / 'performance' / 'price_edge_v27'
LISTS = (('value list', 'picks.csv'), ('cagey tier', 'cagey_tier_picks.csv'),
         ('master', 'master_shortlist_picks.csv'))
V9 = 'lucky-picks-v9'
CAP = (1.20, 1.50)
CAP_REASON = 'offered odds above the 1.50 cap (replay)'
PAYOUT = {'WON': lambda o: o - 1, 'HALF_WON': lambda o: (o - 1) / 2, 'REFUNDED': lambda o: 0.0,
          'HALF_LOST': lambda o: -0.5, 'LOST': lambda o: -1.0}
NINE = 9
# As live at this PR: the price-drift skip (off since 22 Dec 2026) and the Lucky rule with the cap.
DRIFT, LIVE = 0.5, 'lucky-picks-v10'


def evidence() -> dict:
    out = {}
    for name, file in LISTS:
        frame = pd.read_csv(GRADED / file, low_memory=False)
        frame = frame.loc[frame.market.astype(str).str.startswith('Asian Handicap ') & frame.result_status.isin(
            list(PAYOUT))]
        prices = frame.offered_decimal_odds.astype(float)
        out[name] = {}
        for label, part in (('above 1.50', frame.loc[prices > CAP[1]]), ('1.50 or below', frame.loc[prices <= CAP[1]])):
            status = part.result_status
            ret = [PAYOUT[s](float(o)) for s, o in zip(status, part.offered_decimal_odds)]
            out[name][label] = {
                'picks': int(len(part)), 'won': int(status.eq('WON').sum()), 'half_won': int(status.eq('HALF_WON').sum()),
                'refunded': int(status.eq('REFUNDED').sum()), 'half_lost': int(status.eq('HALF_LOST').sum()),
                'lost': int(status.eq('LOST').sum()),
                'lost_share': round(float(status.eq('LOST').mean()), 4) if len(part) else None,
                'average_odds': round(float(part.offered_decimal_odds.mean()), 3) if len(part) else None,
                'units_won': round(float(sum(ret)), 2),
                'return_per_bet': round(float(sum(ret) / len(ret)), 4) if ret else None}
    return out


def runs():
    """(folder, metadata, run summary, master frame) of every archived Asian-handicap-only run with Heads-up inputs."""
    found = []
    for folder in SNAPSHOTS.iterdir():
        meta_path, master_path, summary_path = (folder / 'metadata.json', folder / ms.FILE,
                                                folder / 'selection_summary.json')
        if not (meta_path.exists() and master_path.exists() and summary_path.exists()):
            continue
        summary = json.loads(summary_path.read_text(encoding='utf-8'))
        if not ms.recorded_ah_only(summary.get('master_shortlist')) or master_heads_up.recorded(summary) is None:
            continue
        try:
            frame = pd.read_csv(master_path, low_memory=False)
        except pd.errors.EmptyDataError:
            continue
        found.append((folder, json.loads(meta_path.read_text(encoding='utf-8')), summary, frame))
    return sorted(found, key=lambda item: item[1]['generated_at_utc'])


def withdrawn_reasons() -> tuple:
    return tuple(getattr(mr, name) for name in ('PRICE_DRIFT_REASON', 'RESEARCH_GAP_REASON') if hasattr(mr, name))


def rows_of(frame: pd.DataFrame) -> list:
    from performance_tracking import fixture_key
    rows = frame.astype(object).where(frame.notna(), None).to_dict('records')
    for row in rows:
        row['_match'] = fixture_key(row)
        row['new_master_executable'] = row.get('new_master_decision') != 'NOT_EXECUTABLE'
        # a research fill the floor refused stays withdrawn; a drift or gap withdrawal is decided again below
        row['new_master_nominated'] = row.get('new_master_reason') != mr.RESEARCH_FILL_REASON
    return rows


def event(side_line: float) -> tuple:
    """The no-loss event of a line: the goal margins (for the backed team) at which it loses nothing."""
    return tuple(asian_handicap.settlement(d, side_line)[1] == 0 for d in range(-12, 13))


def ladder(folder: Path, summary: Mapping) -> dict:
    """fixture_id -> Pinnacle's Asian handicap quotes in the run's own forecast: [(side, line, price)]."""
    from price_edge_shortlist import offered_candidates
    from quote_policy import load_policy
    policy = summary.get('quote_execution_policy') or load_policy()
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    out = {}
    for row in predictions.astype(object).where(predictions.notna(), None).to_dict('records'):
        items = [i for i in offered_candidates(row, policy) if i['bookmaker'] == 'Pinnacle'
                 and i['source_market'] in ('spreads', 'alternate_spreads')]
        out[str(row.get('fixture_id'))] = [(i['side'], float(i['line']), float(i['price'])) for i in items]
    return out


def capped(rows: list, quotes, replace: bool) -> tuple:
    """The rows under the cap: (rows, withdrawn, replaced). A nominated, executable offer above 1.50 is replaced by the
    same team's highest-priced line of the same no-loss event in (1.20, 1.50] (replace) or withdrawn."""
    out, withdrawn, replaced = [], 0, 0
    for row in rows:
        row = dict(row)
        price = row.get('offered_decimal_odds')
        if row['new_master_executable'] and price is not None and float(price) > CAP[1]:
            side, line = row.get('handicap_side'), row.get('handicap_line')
            same = sorted((p, l) for s, l, p in quotes.get(str(row.get('fixture_id')), [])
                          if s == side and CAP[0] < p <= CAP[1] and event(l) == event(float(line))) if (
                replace and side in ('home', 'away') and line is not None) else []
            if same:
                p, l = same[-1]
                row.update(offered_decimal_odds=p, handicap_line=l,
                           market=asian_handicap.label(side, l),
                           _replaced=True)
                replaced += 1
            else:
                row.update(new_master_executable=False, new_master_decision='NOT_EXECUTABLE',
                           new_master_reason=CAP_REASON)
                withdrawn += 1
        out.append(row)
    return out, withdrawn, replaced


def selected(rows: list, margin, drift, gap, inputs) -> list:
    config = mr.load_config()
    copies = [dict(r) for r in rows]
    if drift is not None:
        mr.price_drift(copies, drift, inputs)
    if gap is not None:
        mr.research_gap(copies, gap)
    mr.select(copies, int(config['target_fixtures']), fill_min_no_loss=float(config['fill']['step_2_min_no_loss']),
              home_margin=margin)
    return copies


def picks(rows: list) -> dict:
    return {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
            if r.get('new_master_decision') == 'SHORTLISTED'}


def as_frame(rows: list, columns) -> pd.DataFrame:
    return pd.DataFrame(rows).reindex(columns=list(dict.fromkeys([*columns, mr.PRICE_MOVE_COLUMN])))


def main(output: Path) -> None:
    gap_points = getattr(ms, 'research_gap_points', lambda: None)
    recorded_gap = getattr(ms, 'recorded_research_gap', lambda info: None)
    drift_now, gap_now, home_now = DRIFT, gap_points(), ms.home_preference()
    config = lucky_picks.load_config()
    live = LIVE
    per_run, mismatches = [], []
    for folder, meta, summary, frame in runs():
        inputs = master_heads_up.recorded(summary)
        info = summary.get('master_shortlist')
        rows = rows_of(frame)
        recorded = {r['_match']: (r['new_master_rank'], mr._offer_key(r)) for r in rows
                    if r.get('new_master_decision') == 'SHORTLISTED'}
        ran = selected(rows, ms.recorded_home_preference(info), ms.recorded_price_drift(info), recorded_gap(info),
                       inputs)
        generated = meta['generated_at_utc']
        if picks(ran) != recorded:
            mismatches.append(generated)
        quotes = ladder(folder, summary)
        dropped, withdrawn, _ = capped(rows, quotes, replace=False)
        swapped, withdrawn_swap, replaced = capped(rows, quotes, replace=True)
        before = selected(rows, home_now, drift_now, gap_now, inputs)
        only = selected(dropped, home_now, drift_now, gap_now, inputs)
        swap = selected(swapped, home_now, drift_now, gap_now, inputs)
        version = lucky_picks.master_version(frame)
        seed = lucky_picks.seed(generated, version)
        draw = lambda rs, rule: lucky_picks.draw(as_frame(rs, frame.columns), generated, config, version=version,
                                                 rule=rule, run_seed=seed).to_dict('records')
        lucky = {'before': draw(before, V9), 'withdrawn_only': draw(only, live), 'with_replacements': draw(swap, live)}
        master = {'before': picks(before), 'withdrawn_only': picks(only), 'with_replacements': picks(swap)}
        above = sum(r['new_master_executable'] and r.get('offered_decimal_odds') is not None
                    and float(r['offered_decimal_odds']) > CAP[1] for r in rows)
        per_run.append({
            'generated_at_utc': generated, 'nominated_offers': sum(r['new_master_executable'] for r in rows),
            'nominated_above_1_50': int(above), 'withdrawn_without_replacement': withdrawn_swap,
            'replaced_by_a_same_event_line': replaced,
            'master_picks_above_1_50_before': sum(1 for r in before if r.get('new_master_decision') == 'SHORTLISTED'
                                                  and float(r['offered_decimal_odds']) > CAP[1]),
            **{f'master_picks_{k}': len(v) for k, v in master.items()},
            **{f'lucky_picks_{k}': len(v) for k, v in lucky.items()}})
    keys = [k for k in per_run[0] if k != 'generated_at_utc'] if per_run else []
    totals = {'runs': len(per_run), 'cap': list(CAP), 'max_points_against': drift_now,
              'min_points_above_cagey': gap_now, 'baseline_mismatches': mismatches,
              **{k: sum(e[k] for e in per_run) for k in keys},
              **{f'runs_master_short_of_nine_{k}': sum(e[f'master_picks_{k}'] < NINE for e in per_run)
                 for k in ('before', 'withdrawn_only', 'with_replacements')},
              **{f'runs_lucky_short_of_nine_{k}': sum(e[f'lucky_picks_{k}'] < NINE for e in per_run)
                 for k in ('before', 'withdrawn_only', 'with_replacements')},
              'first_run': per_run[0]['generated_at_utc'] if per_run else None,
              'last_run': per_run[-1]['generated_at_utc'] if per_run else None}
    graded = evidence()
    output.mkdir(parents=True, exist_ok=True)
    (output / 'results.json').write_text(json.dumps({'evidence': graded, 'totals': totals, 'runs': per_run},
                                                    indent=2) + '\n', encoding='utf-8', newline='\n')
    t = totals
    settings = f'price-drift skip {drift_now:g} point' + (f', research-gap skip {gap_now:g} points' if gap_now else '')
    lines = ['# Odds capped at 1.50: evidence and replay', '', '## Settled Asian handicap picks', '',
             '| list | odds | picks | won | half won | refunded | half lost | lost | lost share | avg odds | units | '
             'per bet |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for name, parts in graded.items():
        for label, g in parts.items():
            share = '' if g['lost_share'] is None else f"{g['lost_share']:.0%}"
            per_bet = '' if g['return_per_bet'] is None else f"{g['return_per_bet']:+.1%}"
            lines.append(f"| {name} | {label} | {g['picks']} | {g['won']} | {g['half_won']} | {g['refunded']} | "
                         f"{g['half_lost']} | {g['lost']} | {share} | {g['average_odds'] or ''} | "
                         f"{g['units_won']:+.1f} | {per_bet} |")
    lines += ['', 'Units at the recorded Pinnacle price, 1 unit a bet, no stake cost.', '', '## Replay', '',
              f"{t['runs']} archived runs with the Asian-handicap-only master and frozen Heads-up inputs, "
              f"{str(t['first_run'])[:16]} to {str(t['last_run'])[:16]} UTC, selected again from their own master "
              f"files with today's settings ({settings}, home preference) without the cap and with it. As they ran, "
              "every run's own picks and ranks come back "
              + ('exactly.' if not mismatches else f"except in {len(mismatches)} runs: {', '.join(mismatches)}."), '',
              f"Nominated offers above 1.50: {t['nominated_above_1_50']} of {t['nominated_offers']}; under the cap "
              f"{t['replaced_by_a_same_event_line']} have a same-event line at 1.20 to 1.50 in their run and "
              f"{t['withdrawn_without_replacement']} have none. Master picks above 1.50 without the cap: "
              f"{t['master_picks_above_1_50_before']}.", '',
              '| | without the cap | cap, withdrawn only | cap, with replacements |', '|---|---|---|---|',
              f"| master picks | {t['master_picks_before']} | {t['master_picks_withdrawn_only']} | "
              f"{t['master_picks_with_replacements']} |",
              f"| runs whose master has fewer than nine picks | {t['runs_master_short_of_nine_before']} | "
              f"{t['runs_master_short_of_nine_withdrawn_only']} | {t['runs_master_short_of_nine_with_replacements']} |",
              f"| Lucky picks (per run, no set lock) | {t['lucky_picks_before']} | {t['lucky_picks_withdrawn_only']} | "
              f"{t['lucky_picks_with_replacements']} |",
              f"| runs whose Lucky set has fewer than nine picks | {t['runs_lucky_short_of_nine_before']} | "
              f"{t['runs_lucky_short_of_nine_withdrawn_only']} | {t['runs_lucky_short_of_nine_with_replacements']} |",
              '', f"Lucky is drawn under {V9} without the cap and {live} with it, per run with the run's own seed and "
              'without the set lock, so its counts are per run, not per set. Per-run figures are in results.json.', '']
    (output / 'report.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'odds_cap')
    main(parser.parse_args().output)
