"""Asian-handicap-only master: before and after on the archived runs of the last four weeks (report only).

Paul, 14 Dec 2026 (docs/plan.md Decisions, "Asian-handicap-only pipeline", item 7): per archived forecast run, how many
of the live master's picks were Asian handicap lines and how many were other markets (home win, away win, 1X, X2), how
many Asian handicap picks the Asian-handicap-only master gives on the same frozen inputs, and whether the run would
have fewer than 15.

"Now" is replayed from each run's own frozen inputs: its recorded decision rows (raw/shortlist_history, the file its
manifest names), its frozen predictions, cagey settings and totals-line switch, at its own clock, through
master_shortlist.previous_live(..., ah_only=True). Both lists choose one offer per fixture and market group, so
removing their home win, away win, 1X and X2 nominations leaves every Asian handicap nomination as it was; the master's
own refusal of those markets is exactly that removal. As a check of the replay itself, the runs whose live master was
the previous master (with or without the market ratio) are also replayed under their own recorded rule and compared
with the archived picks. Runs under the earlier new and strong masters (to 28 Nov 2026) are counted from their archived file only.

    python scripts/ah_only_before_after.py --output evaluation/ah_only_master
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import warnings
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import decision_history  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import master_shortlist as ms  # noqa: E402
from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope  # noqa: E402

OUTPUT = ROOT / 'football_output_v2'
SNAPSHOTS = OUTPUT / 'performance' / 'snapshots'
START, END = '2026-11-16T00:00:00+00:00', '2026-12-14T00:00:00+00:00'  # the four weeks before the change
TARGET = 15


def archived_picks(folder: Path) -> pd.DataFrame:
    master = pd.read_csv(folder / 'master_shortlist.csv', low_memory=False)
    column = 'strong_decision' if 'strong_decision' in master.columns else 'new_master_decision'
    if column not in master.columns:
        return master.iloc[0:0]
    return master.loc[master[column].eq('SHORTLISTED')]


def kinds(picks: pd.DataFrame) -> dict:
    ah = sum(mr.asian_handicap(r) for r in picks.to_dict('records'))
    return {'asian_handicap': int(ah), 'other': int(len(picks) - ah)}


def key(frame: pd.DataFrame) -> list:
    return sorted(zip(frame.league.astype(str), frame.home_team.astype(str), frame.away_team.astype(str),
                      frame.market.astype(str), pd.to_numeric(frame.offered_decimal_odds).round(4)))


def run_rows(start: str = START, end: str = END) -> list:
    out = []
    folders = []
    for path in SNAPSHOTS.glob('*/selection_summary.json'):
        summary = json.loads(path.read_text(encoding='utf-8'))
        stamp = pd.Timestamp(summary.get('generated_at_utc'))
        if pd.Timestamp(start) <= stamp < pd.Timestamp(end):
            folders.append((stamp, path.parent, summary))
    history = OUTPUT / 'raw' / decision_history.FOLDER
    for stamp, folder, summary in sorted(folders, key=lambda f: f[0]):
        info = summary.get('master_shortlist') or {}
        before = archived_picks(folder)
        row = {'snapshot': folder.name, 'generated_at_utc': stamp.isoformat(), 'live_master': info.get('version'),
               'before_picks': int(len(before)), 'before_asian_handicap': kinds(before)['asian_handicap'],
               'before_other': kinds(before)['other'], 'after_asian_handicap_picks': None, 'after_below_15': None,
               'after_same_ah_fixtures_as_before': None, 'replay_check': 'not replayed', 'note': ''}
        path = decision_history.recorded_for_run(history, folder / 'run_manifest.json', summary.get('generated_at_utc'))
        if path is None or not (folder / 'predictions.csv').exists():
            row['note'] = 'recorded decision rows or predictions missing: not replayed'
            out.append(row)
            continue
        decisions = pd.read_csv(io.BytesIO(decision_history.read_bytes(path)), low_memory=False)
        predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
        args = (decisions, summary.get('generated_at_utc'), predictions, summary.get('cagey_model_version'),
                ms.cagey_settings(summary), None)
        with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
            warnings.simplefilter('ignore')
            after, after_info = ms.previous_live(*args, ah_only=True)
            if ms.is_previous_live(info):  # the replay check: the run's own rule on the same inputs
                own, _ = ms.previous_live(*args, ms.recorded_ratio(info))
                own_picks = own.loc[own.new_master_decision.eq('SHORTLISTED')]
                row['replay_check'] = 'reproduces the archived picks' if key(own_picks) == key(before) else \
                    'differs from the archived picks'
            else:
                row['replay_check'] = 'earlier master rule (new or strong): archived file only'
        picks = after.loc[after.new_master_decision.eq('SHORTLISTED')]
        assert all(mr.asian_handicap(r) for r in picks.to_dict('records'))
        row.update(after_asian_handicap_picks=int(len(picks)), after_below_15=bool(len(picks) < TARGET),
                   after_refused_offers=after_info['asian_handicap_only']['refused_offers'],
                   after_same_ah_fixtures_as_before=int(len(
                       {tuple(k[:3]) for k in key(picks)}
                       & {tuple(k[:3]) for k in key(before.loc[[mr.asian_handicap(r)
                                                                for r in before.to_dict('records')]])})),
                   after_nominated_fixtures=after_info['nominated_fixtures'])
        out.append(row)
    return out


def markdown(rows: list) -> str:
    replayed = [r for r in rows if r['after_asian_handicap_picks'] is not None]
    short = [r for r in replayed if r['after_below_15']]
    before_ah = sum(r['before_asian_handicap'] for r in rows)
    before_other = sum(r['before_other'] for r in rows)
    lines = ['# Asian-handicap-only master: before and after (last four weeks of archived runs)', '',
             'Report only. Generated by `scripts/ah_only_before_after.py`. "Before" is each run\'s archived live master; '
             '"after" is the Asian-handicap-only master replayed from the run\'s own frozen inputs (recorded decision '
             'rows, predictions, cagey settings, totals-line switch, clock). The replay check replays the runs whose '
             'live master was the previous master (with or without the market ratio) under their own recorded rule.',
             '', f'- Runs: {len(rows)} ({START[:10]} to {END[:10]}); replayed {len(replayed)}.',
             f'- Before: {before_ah} Asian handicap picks and {before_other} other picks '
             f'({before_other / max(1, before_ah + before_other):.0%} other).',
             f"- After: {sum(r['after_asian_handicap_picks'] for r in replayed)} Asian handicap picks; "
             f'{len(short)} of {len(replayed)} runs below 15.',
             f"- Replay check: {sum(r['replay_check'] == 'reproduces the archived picks' for r in rows)} reproduce, "
             f"{sum(r['replay_check'] == 'differs from the archived picks' for r in rows)} differ, "
             f"{sum(r['replay_check'].startswith('earlier') for r in rows)} earlier-rule runs (new or strong master, archived file only).", '',
             '| Run (UTC) | Live master | Before: AH / other | After: AH picks | Below 15 | Same AH fixtures | '
             'Replay check |', '|---|---|---|---|---|---|---|']
    for r in rows:
        after = '—' if r['after_asian_handicap_picks'] is None else r['after_asian_handicap_picks']
        below = '—' if r['after_below_15'] is None else ('yes' if r['after_below_15'] else 'no')
        same = '—' if r['after_same_ah_fixtures_as_before'] is None else r['after_same_ah_fixtures_as_before']
        lines.append(f"| {r['generated_at_utc'][:16].replace('T', ' ')} | {r['live_master']} | "
                     f"{r['before_asian_handicap']} / {r['before_other']} | {after} | {below} | {same} | "
                     f"{r['replay_check']}{'; ' + r['note'] if r['note'] else ''} |")
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'ah_only_master')
    args = parser.parse_args(argv)
    rows = run_rows()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'before_after.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8',
                                                   newline='\n')
    (args.output / 'before_after.md').write_text(markdown(rows), encoding='utf-8', newline='\n')
    print(markdown(rows))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
