"""Replay proof for live "previous" (Paul, 28 Nov 2026): the previous master back live as the only master list.

For every archived run generated from --start (default 2026-11-23, the strong release) whose snapshot holds today's
master in shadow (master_shortlist_new.csv), take the run's decision rows (--decisions recorded, the default: the rows
the pipeline wrote right after its lists and master, raw/shortlist_history; --decisions rebuild: rebuilt from its
frozen predictions with the switches, model and quote policy the run recorded, as workflow_checks.py replays a run),
call master_shortlist.refresh under the current config (live "previous") into a scratch folder, and compare:

- the written master_shortlist.csv with the stored master_shortlist_new.csv, pick by pick (SHORTLISTED rows): fixture,
  kickoff, market, side, line, price, rank, tier, labels and every label flag, plus the full nominated-offer set
  (decision of every row);
- no shadow file written (master_shortlist_new.csv, master_shortlist_strong.csv, master_shortlist_old.csv and their
  summaries or audits) and no shadow key in the run summary.

Integration check, not evidence: no result is read.

    python scripts/previous_master_replay.py --output evaluation/previous_master_release   (Linux, as the runs)
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import traceback
import warnings
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import decision_history  # noqa: E402  (plain and .csv.gz decision files)

SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
PICK_FIELDS = ('kickoff_utc', 'league', 'home_team', 'away_team', 'fixture_id', 'market', 'market_to_bet',
               'handicap_side', 'handicap_line', 'offered_decimal_odds', 'new_master_rank', 'new_master_tier',
               'new_master_labels', 'both_agree', 'research_too_optimistic', 'inspection_flag', 'one_view_missing',
               'no_research_check', 'unvalidated_view', 'risky_fill')
ROW_FIELDS = ('kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'handicap_side', 'handicap_line',
              'offered_decimal_odds', 'new_master_decision')
SHADOW_FILES = ('master_shortlist_new.csv', 'master_shortlist_new_summary.json', 'master_shortlist_strong.csv',
                'master_shortlist_strong_summary.json', 'master_shortlist_old.csv', 'master_shortlist_old_audit.csv',
                'master_shortlist_audit.csv')


def _norm(value):
    if value is None or (isinstance(value, float) and value != value):
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip()
    if text.lower() in ('true', 'false'):
        return text.lower() == 'true'
    try:
        return round(float(text), 6)
    except ValueError:
        return text or None


def _rows(frame: pd.DataFrame, fields, picks_only: bool):
    if picks_only:
        frame = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
    frame = frame.reindex(columns=list(fields)).astype(object)
    return [tuple(_norm(v) for v in r) for r in frame.itertuples(index=False)]


def _same_list(frame: pd.DataFrame, path: Path) -> bool:
    fields = ('home_team', 'away_team', 'market', 'offered_decimal_odds')
    try:
        stored = pd.read_csv(path, low_memory=False)
    except (OSError, pd.errors.EmptyDataError):
        stored = pd.DataFrame(columns=list(fields))
    return sorted(_rows(frame, fields, False), key=str) == sorted(_rows(stored, fields, False), key=str)


def runs(start: str, snapshots: Path = SNAPSHOTS, only=None):
    out = []
    for directory in sorted(Path(snapshots).iterdir()):
        if only and directory.name not in only:
            continue
        try:
            summary = json.loads((directory / 'selection_summary.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        generated = str(summary.get('generated_at_utc') or '')
        if generated[:10] >= start:
            out.append((generated, directory, summary))
    return sorted(out, key=lambda item: item[0])


HISTORY = ROOT / 'football_output_v2' / 'raw' / 'shortlist_history'


def recorded_decisions(summary: dict, history: Path = HISTORY):
    """The run's own decision rows, as the pipeline wrote them right after its lists and master
    (raw/shortlist_history/conservative_decisions_<stamp>.csv or .csv.gz: the first file stamped after the run's
    generation clock and within 30 minutes of it), or None."""
    from performance_tracking import utc
    generated = utc(summary.get('generated_at_utc'))
    best = None
    for path in decision_history.files(history):
        stamp = pd.to_datetime(decision_history.stamp(path), format='%Y%m%dT%H%M%S%fZ', utc=True)
        if generated <= stamp <= generated + pd.Timedelta(minutes=30):
            best = path
            break
    return best


def replay_run(directory: Path, summary: dict, mode: str = 'rebuild') -> dict:
    import master_shortlist
    import narrow_margin
    import price_edge_cagey_shortlist as v28
    from performance_tracking import utc
    entry = {'snapshot': directory.name, 'generated_at_utc': summary.get('generated_at_utc'),
             'recorded_master_version': (summary.get('master_shortlist') or {}).get('version')}
    stored_path = directory / 'master_shortlist_new.csv'
    if not stored_path.exists():
        entry.update(status='no stored previous master (master_shortlist_new.csv)')
        return entry
    if summary.get('validation_required'):
        entry.update(status='skipped: run needs reliability evidence not kept in its snapshot')
        return entry
    predictions = pd.read_csv(directory / 'predictions.csv', low_memory=False)
    if mode == 'recorded':
        # The run's own decision rows: nothing upstream of the master is recomputed.
        path = recorded_decisions(summary)
        if path is None:
            entry.update(status='failed', error='no recorded decision rows for this run')
            return entry
        entry['decisions_file'] = decision_history.logical_name(path)  # the run's file by its stamp, plain or .gz
        recorded = pd.read_csv(path, low_memory=False)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        value_list, decisions, _ = (None, recorded, None) if mode == 'recorded' else v28.build_shortlist(
            predictions, utc(summary['generated_at_utc']), None, summary.get('quote_execution_policy'),
            settings={**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                      'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                      'shortlist_lookahead_hours': summary['shortlist_lookahead_hours']},
            model=narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None,
            monitor=[])
        run_summary = json.loads(json.dumps(summary))
        # Upstream of the master: do the replayed value shortlist and cagey tier (its only nominations) equal the
        # lists this run stored? Where they do not, the run's decision rows did not replay, whatever the master does.
        tier = v28.cagey_tier_list(decisions, summary.get('cagey_tier_labels_version'))
        entry['upstream'] = {'value_shortlist_matches': None if value_list is None else
                             _same_list(value_list, directory / 'shortlist.csv'),
                             'cagey_tier_matches': _same_list(tier, directory / 'cagey_tier_shortlist.csv')}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for name in SHADOW_FILES:  # seeded leftovers must be removed by the refresh
                (out / name).write_text('seeded', encoding='utf-8')
            master_shortlist.refresh(decisions, out, run_summary, predictions)
            written = pd.read_csv(out / master_shortlist.FILE, low_memory=False)
            leftovers = [name for name in SHADOW_FILES if (out / name).exists()]
            # The same decision rows through today's shadow writer (master_reconciliation.write_shadow, unchanged):
            # what main writes as master_shortlist_new.csv for these inputs.
            shadow_dir = out / 'shadow'
            shadow_dir.mkdir()
            import master_reconciliation as mr
            mr.write_shadow(decisions, shadow_dir, None, summary.get('generated_at_utc'), predictions)
            shadow = pd.read_csv(shadow_dir / mr.load_config()['file'], low_memory=False)
    same = [c for c in shadow.columns if c != 'new_master_version']
    written_named = written.rename(columns={v: k for k, v in master_shortlist.LIVE_RENAMES.items()})
    key = lambda f: sorted(_rows(f, same, False), key=str)
    entry['same_decisions'] = {
        'picks_identical': _rows(written, PICK_FIELDS, True) == _rows(shadow, PICK_FIELDS, True),
        'every_row_every_column_identical': key(written_named) == key(shadow),
        'columns_compared': len(same)}
    stored = pd.read_csv(stored_path, low_memory=False)
    picks_written, picks_stored = _rows(written, PICK_FIELDS, True), _rows(stored, PICK_FIELDS, True)
    rows_written, rows_stored = sorted(_rows(written, ROW_FIELDS, False), key=str), sorted(_rows(stored, ROW_FIELDS, False), key=str)
    info = run_summary.get('master_shortlist') or {}
    differences = []
    if picks_written != picks_stored:
        differences.append({'picks': {'written': [list(p) for p in picks_written],
                                      'stored': [list(p) for p in picks_stored]}})
    if rows_written != rows_stored:
        differences.append('nominated offers or decisions differ')
    if leftovers:
        differences.append({'shadow_files_left': leftovers})
    shadow_keys = [k for k in (master_shortlist.OLD_SUMMARY_KEY, master_shortlist.RELEASE_STATUS_KEY) if k in run_summary]
    if shadow_keys:
        differences.append({'shadow_summary_keys': shadow_keys})
    if info.get('version') != master_shortlist.VERSION_PREVIOUS_LIVE:
        differences.append({'summary_version': info.get('version')})
    if set(written.get('new_master_version', pd.Series(dtype=str)).dropna()) - {master_shortlist.VERSION_PREVIOUS_LIVE}:
        differences.append('row version')
    if not (entry['same_decisions']['picks_identical'] and entry['same_decisions']['every_row_every_column_identical']):
        differences.append('live path differs from the shadow rule on the same decisions')
    entry['stored_matches'] = not [d for d in differences if not isinstance(d, str) or d.startswith('nominated')]
    entry.update(status='ok' if not differences else 'DIFFERENT', picks=len(picks_written),
                 nominated_offers=len(rows_written), differences=differences)
    return entry


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--start', default='2026-11-23')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--snapshots', type=Path, default=SNAPSHOTS,
                        help='snapshot folder (default: this checkout); lets a checkout of a run forecast commit, '
                             'with this branch master files laid over it, replay on that run data')
    parser.add_argument('--only', nargs='*', help='snapshot names to replay (default: all from --start)')
    parser.add_argument('--decisions', choices=('recorded', 'rebuild'), default='recorded',
                        help="recorded (default): each run's own decision rows (raw/shortlist_history), so nothing "
                             'upstream of the master is recomputed; rebuild: rebuild them from the frozen forecasts')
    args = parser.parse_args(argv)
    report = {'start': args.start, 'code_root': str(ROOT), 'decisions': args.decisions, 'runs': []}
    for _, directory, summary in runs(args.start, args.snapshots, args.only):
        try:
            entry = replay_run(directory, summary, args.decisions)
        except Exception as exc:  # recorded, the replay continues
            entry = {'snapshot': directory.name, 'generated_at_utc': summary.get('generated_at_utc'),
                     'status': 'failed', 'error': f'{type(exc).__name__}: {exc}', 'traceback': traceback.format_exc(limit=4)}
        report['runs'].append(entry)
        print(entry['generated_at_utc'], entry['snapshot'], entry.get('recorded_master_version'), entry['status'],
              entry.get('picks', ''), entry.get('same_decisions'), entry.get('upstream'), flush=True)
    checked = [r for r in report['runs'] if r['status'] in ('ok', 'DIFFERENT', 'failed')]
    report['totals'] = {'runs_checked': len(checked), 'identical': sum(r['status'] == 'ok' for r in checked),
                        'different': sum(r['status'] == 'DIFFERENT' for r in checked),
                        'failed': sum(r['status'] == 'failed' for r in checked),
                        'picks_compared': sum(r.get('picks', 0) for r in checked)}
    print(json.dumps(report['totals']))
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'replay_check.json').write_text(json.dumps(report, indent=2, default=str) + '\n', encoding='utf-8')
    return 0 if checked and report['totals']['identical'] == len(checked) else 1


if __name__ == '__main__':
    raise SystemExit(main())
