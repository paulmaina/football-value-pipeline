"""Championship included (Paul, 14 Dec 2026; a direct release): the two checks run before merging.

1. Replay (--replay): every archived run generated from 14 Dec 2026 is rebuilt with today's code and config from its
   own recorded settings (price_edge_cagey_shortlist.REPLAY_SETTINGS, as workflow_checks replays a run) and its frozen
   predictions: the value shortlist, the cagey tier and the master (master_shortlist.refresh into a scratch folder),
   written as the forecast run writes it. Twice: under the released config ("included") and under the config before
   the release ("excluded"); the two must be byte-identical, so the release changes no byte of an earlier run's
   replay (a run that recorded `excluded_leagues` replays without its Championship rows whatever the config says).
   Each rebuild is also compared with the archived file: equal up to floating-point noise (numbers to 1e-7), since the
   fits are not bit-stable across machines (BLAS, the optimiser).
2. Dry run (--dry-run): the latest stored inputs (football_output_v2/raw: the run's predictions and summary) rebuilt
   at the run's clock under today's settings (price_edge_cagey_shortlist.load_settings, so the Championship is
   included), no request and nothing written outside the output folder: how many Championship fixtures are forecast
   and how many reach the cagey tier, the value shortlist, the master and Lucky_Picks, beside the same run replayed
   under its own recorded settings.

Report only; it writes `report.md` and `results.json` to --output.

    python scripts/championship_inclusion_check.py --replay --dry-run --output evaluation/championship_inclusion
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import sys
import tempfile
import warnings
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

OUTPUT = REPO / 'football_output_v2'
SNAPSHOTS = OUTPUT / 'performance' / 'snapshots'
SINCE = '2026-12-14T00:00:00+00:00'
LEAGUE = 'Championship'
RECORDED, TODAY = 'recorded settings', "today's settings"
FILES = {'value shortlist': 'shortlist.csv', 'cagey tier': 'cagey_tier_shortlist.csv',
         'master': 'master_shortlist.csv'}


def recorded_settings(summary: dict) -> dict:
    import price_edge_cagey_shortlist as v28
    return {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
            'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
            'shortlist_lookahead_hours': summary['shortlist_lookahead_hours']}


def build(predictions: pd.DataFrame, summary: dict, settings: dict, settings_are_recorded: bool = True):
    """(value shortlist, decisions, cagey tier, master frame, lucky picks, build summary) at the run's clock."""
    import master_shortlist as ms
    import narrow_margin
    import price_edge_cagey_shortlist as v28
    from performance_tracking import utc
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        shortlist, decisions, built = v28.build_shortlist(
            predictions, utc(summary['generated_at_utc']), None, summary.get('quote_execution_policy'),
            settings=settings, model=model)
        tier = v28.cagey_tier_list(decisions, summary.get('cagey_tier_labels_version'))
        run = copy.deepcopy(summary)
        # The master's research-fill floor (15 Dec 2026): a replay under recorded settings uses the floor the run
        # recorded (none before it); today's settings the live one.
        floor = (ms.recorded_research_fill(summary.get('master_shortlist')) if settings_are_recorded
                 else ms.research_fill_floor())
        # The home preference (19 Dec 2026), the same way: the run's recorded one (none before it), else the live one.
        home = (ms.recorded_home_preference(summary.get('master_shortlist')) if settings_are_recorded
                else ms.home_preference())
        # The price-drift skip (19 Dec 2026), the same way.
        drift = (ms.recorded_price_drift(summary.get('master_shortlist')) if settings_are_recorded
                 else ms.price_drift_limit())
        # The research-gap skip (20 Dec 2026), the same way.
        gap = (ms.recorded_research_gap(summary.get('master_shortlist')) if settings_are_recorded
               else ms.research_gap_points())
        # The master's odds window (20 Dec 2026), the same way.
        window = (ms.recorded_odds_window(summary.get('master_shortlist')) if settings_are_recorded
                  else ms.odds_window())
        # The fill floor (22 Dec 2026), the same way.
        fill = (ms.recorded_fill_floor(summary.get('master_shortlist')) if settings_are_recorded else ms.fill_floor())
        with tempfile.TemporaryDirectory() as tmp, ms.research_fill_scope(floor), ms.home_preference_scope(home), \
                ms.price_drift_scope(drift), ms.research_gap_scope(gap), ms.odds_window_scope(window), \
                ms.fill_floor_scope(fill):
            frame = ms.refresh(decisions, tmp, run, predictions)
            master = (Path(tmp) / ms.FILE).read_bytes() if (Path(tmp) / ms.FILE).exists() else None
            lucky_path = Path(tmp) / 'lucky_picks.csv'
            lucky = pd.read_csv(lucky_path) if lucky_path.exists() else pd.DataFrame()
    return shortlist, decisions, tier, frame, master, lucky, built


def csv_bytes(frame: pd.DataFrame) -> bytes:
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False, lineterminator='\n')
    return buffer.getvalue().encode('utf-8')


def same_values(stored: bytes, built: bytes, tol: float = 1e-7) -> bool:
    """The same file up to floating-point noise and line endings: equal columns, rows and text cells, numbers equal to
    an absolute 1e-7 (gap columns are in points, so 1e-9 in probability). The archived files were written on Linux runners; a Windows replay differs in the last digits of
    some floats (BLAS, the fits' optimiser) and writes CRLF, so byte identity is asserted on Linux only (tests)."""
    import numpy as np
    a = pd.read_csv(io.BytesIO(stored), low_memory=False, dtype=str, keep_default_na=False)
    b = pd.read_csv(io.BytesIO(built), low_memory=False, dtype=str, keep_default_na=False)
    if list(a.columns) != list(b.columns) or a.shape != b.shape:
        return False
    for column in a.columns:
        x, y = a[column], b[column]
        if x.equals(y):
            continue
        nx, ny = pd.to_numeric(x, errors='coerce'), pd.to_numeric(y, errors='coerce')
        text = nx.isna() | ny.isna()
        if not x[text].equals(y[text]) or not np.allclose(nx[~text], ny[~text], rtol=0, atol=tol):
            return False
    return True


@contextlib.contextmanager
def switch_as(choice: str):
    """championship_config.json as it is, except `shortlists` = choice (\"excluded\": the config before the release)."""
    import league_shortlists as ls
    data = json.loads(ls.CONFIG.read_text(encoding='utf-8'))
    data['shortlists'] = choice
    previous = ls.CONFIG
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / previous.name
        path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
        ls.CONFIG = path
        try:
            yield
        finally:
            ls.CONFIG = previous


def rebuilt_files(folder: Path, summary: dict, choice: str) -> dict:
    """The run's value shortlist, cagey tier and master rebuilt under its recorded settings, config switch = choice."""
    predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
    with switch_as(choice):
        shortlist, _, tier, _, master, _, built = build(predictions, summary, recorded_settings(summary))
    return {'value shortlist': csv_bytes(shortlist), 'cagey tier': csv_bytes(tier), 'master': master,
            'excluded_leagues': built.get('excluded_leagues')}


def runs_since(since: str = SINCE):
    out = []
    for path in SNAPSHOTS.glob('*/selection_summary.json'):
        summary = json.loads(path.read_text(encoding='utf-8'))
        if pd.Timestamp(summary.get('generated_at_utc', '1970-01-01T00:00:00Z')) >= pd.Timestamp(since):
            out.append((summary['generated_at_utc'], path.parent, summary))
    return [(folder, summary) for _, folder, summary in sorted(out, key=lambda x: x[0])]


def replay(since: str = SINCE) -> list:
    rows = []
    for folder, summary in runs_since(since):
        predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
        built = rebuilt_files(folder, summary, 'included')
        before = rebuilt_files(folder, summary, 'excluded')
        row = {'snapshot': folder.name, 'generated_at_utc': summary['generated_at_utc'],
               'excluded_leagues': summary.get('excluded_leagues'),
               'championship_forecasts': int(predictions['league'].eq(LEAGUE).sum()) if 'league' in predictions else 0,
               'files': {}}
        for name, file in FILES.items():
            path = folder / file
            stored = path.read_bytes() if path.exists() else None
            same = stored is not None and built[name] is not None
            row['files'][name] = {'stored': stored is not None,
                                  'release_byte_identical': built[name] == before[name],
                                  'archive_byte_identical': same and stored == built[name],
                                  'archive_same_values': same and same_values(stored, built[name])}
        rows.append(row)
    return rows


def counts(predictions, shortlist, decisions, tier, frame, lucky) -> dict:
    is_c = lambda f: f['league'].eq(LEAGUE) if len(f) and 'league' in f else pd.Series(dtype=bool)
    fixtures = lambda f: int(f.loc[is_c(f), ['home_team', 'away_team', 'kickoff_utc']].drop_duplicates().shape[0]) \
        if len(f) and is_c(f).any() else 0
    chosen = frame.loc[frame.new_master_decision.eq('SHORTLISTED')] if frame is not None and len(frame) \
        and 'new_master_decision' in frame else pd.DataFrame()
    research = chosen.loc[chosen.in_value_shortlist.astype(str).eq('True') & ~chosen.in_cagey_tier.astype(str).eq(
        'True')] if len(chosen) else chosen
    return {'forecast_fixtures': fixtures(predictions),
            'priced_offers': int(is_c(decisions).sum()) if len(decisions) else 0,
            'cagey_tier_fixtures': fixtures(tier), 'value_shortlist_fixtures': fixtures(shortlist),
            'master_picks': int(is_c(chosen).sum()) if len(chosen) else 0,
            'master_research_fills': int(is_c(research).sum()) if len(research) else 0,
            'lucky_picks': int(is_c(lucky).sum()) if len(lucky) else 0,
            'all_leagues': {'forecast_fixtures': int(predictions[['home_team', 'away_team', 'kickoff_utc']]
                                                     .drop_duplicates().shape[0]) if len(predictions) else 0,
                            'master_picks': int(len(chosen)), 'lucky_picks': int(len(lucky))}}


def same_but_identity(a: pd.DataFrame, b: pd.DataFrame, league: str) -> bool:
    """Equal tables once b's Championship rows are named back to `league`, leaving out what names the fixture
    (fixture_key holds the league) and the master's Heads-up (frozen in the run summary under the fixture's key, so a
    relabelled fixture finds none: display only)."""
    if a is None or b is None or list(a.columns) != list(b.columns) or a.shape != b.shape:
        return False
    b = b.copy()
    if 'league' in b:
        b['league'] = b['league'].replace(LEAGUE, league)
    keep = [c for c in a.columns if c != 'fixture_key' and not c.startswith('heads_up')]
    return a[keep].reset_index(drop=True).astype(str).equals(b[keep].reset_index(drop=True).astype(str))


def relabelled_inputs(summary: dict, league: str) -> dict:
    """The run summary with its frozen Heads-up inputs keyed under "Championship" for `league`'s fixtures, so the
    relabelled run reads the same price moves (the price-drift skip, 19 Dec 2026) as the original."""
    out = copy.deepcopy(summary)
    inputs = out.get('master_heads_up')
    if isinstance(inputs, dict):
        prefix = f'{league}|'
        for part in ('offers', 'fixtures'):
            if isinstance(inputs.get(part), dict):
                inputs[part] = {(f'{LEAGUE}|{k[len(prefix):]}' if k.startswith(prefix) else k): v
                                for k, v in inputs[part].items()}
    return out


def same_rules(predictions: pd.DataFrame, summary: dict, today: dict) -> dict:
    """Stand-in for a Championship fixture while none is forecast: the league of the run's best-ranked domestic master
    pick is relabelled "Championship" and the run rebuilt. Under today's settings its decision rows, value shortlist,
    cagey tier and master must equal the original (same rules, no Championship-specific rule); under the settings before
    the release (excluded) its rows must leave every list. Lucky_Picks is counted only (its weights read the Heads-up)."""
    import league_registry
    base = build(predictions, summary, today, False)
    chosen = base[3].loc[base[3].new_master_decision.eq('SHORTLISTED')] if base[3] is not None and len(base[3]) \
        else pd.DataFrame()
    domestic = set(league_registry.shortlist_names(domestic_only=True)) - {LEAGUE}
    pool = chosen.loc[chosen.league.isin(domestic)] if len(chosen) else chosen
    if 'new_master_rank' in pool and len(pool):
        pool = pool.sort_values('new_master_rank')
    if not len(pool):
        return {'league': None}
    league = str(pool.league.iloc[0])
    moved = predictions.copy()
    mask = moved['league'].eq(league)
    moved.loc[mask, 'league'] = LEAGUE
    relabelled = relabelled_inputs(summary, league)
    after = build(moved, relabelled, today, False)
    before = build(moved, relabelled, {**today, 'excluded_leagues': [LEAGUE]}, False)
    rows = lambda f: int(f['league'].eq(LEAGUE).sum()) if f is not None and len(f) and 'league' in f else 0
    out = {'league': league, 'relabelled_forecasts': int(mask.sum()), 'lists': {}}
    for i, name in ((1, 'decision rows'), (0, 'value shortlist'), (2, 'cagey tier'), (3, 'master (every candidate)')):
        out['lists'][name] = {'same_as_under_its_own_league': same_but_identity(base[i], after[i], league),
                              'championship_rows_today': rows(after[i]),
                              'championship_rows_before_release': rows(before[i])}
    picked = lambda r: rows(r[3].loc[r[3].new_master_decision.eq('SHORTLISTED')]) if r[3] is not None and len(r[3]) \
        else 0
    out['master_picks'] = {'today': picked(after), 'before_release': picked(before)}
    out['lucky_picks'] = {'today': rows(after[5]), 'before_release': rows(before[5])}
    out['before_release_summary'] = {'excluded_leagues': before[6].get('excluded_leagues'),
                                     'excluded_league_fixtures': before[6].get('excluded_league_fixtures')}
    return out


def dry_run(raw: Path = OUTPUT / 'raw') -> dict:
    import price_edge_cagey_shortlist as v28
    summary = json.loads((raw / 'conservative_bet_summary.json').read_text(encoding='utf-8'))
    predictions = pd.read_csv(raw / 'all_leagues_predictions.csv', low_memory=False)
    today = {**v28.load_settings(), 'shortlist_lookahead_hours': summary['shortlist_lookahead_hours']}
    out = {'generated_at_utc': summary['generated_at_utc'], 'recorded_excluded_leagues': summary.get('excluded_leagues'),
           'today_excluded_leagues': today.get('excluded_leagues')}
    kickoffs = pd.to_datetime(predictions['kickoff_utc'], utc=True, errors='coerce').dropna() if len(predictions) \
        else pd.Series(dtype='datetime64[ns, UTC]')
    out['forecast_kickoffs'] = ([kickoffs.min().isoformat(), kickoffs.max().isoformat()] if len(kickoffs) else None)
    for name, settings in ((RECORDED, recorded_settings(summary)), (TODAY, today)):
        shortlist, decisions, tier, frame, _, lucky, built = build(predictions, summary, settings, name == RECORDED)
        out[name] = {**counts(predictions, shortlist, decisions, tier, frame, lucky),
                     'summary_records_excluded_leagues': 'excluded_leagues' in built,
                     'excluded_league_fixtures': built.get('excluded_league_fixtures')}
    out['same_rules'] = same_rules(predictions, summary, today)
    return out


def report(result: dict) -> str:
    lines = ['# Championship included: replay and dry run', '',
             'Report only. Written by `scripts/championship_inclusion_check.py` with the release applied '
             '(`championship_config.json` `shortlists` "included").', '']
    if 'replay' in result:
        lines += ['## Replay of the archived runs since 14 Dec 2026', '',
                  "Each run rebuilt from its own recorded settings and frozen predictions with today's code, written "
                  'as the forecast run writes it, twice: under the released config ("included") and under the config '
                  'before the release ("excluded"). **Release** compares the two byte for byte: identical means the '
                  'release changes nothing in that run. **Archive** compares the rebuild with the archived file: the '
                  'fits are not bit-stable across machines (BLAS, the optimiser; a CI Linux runner and the forecast '
                  'runner differ near the 9th digit), so it reports "same values" when every text cell is equal and '
                  'every number is within 1e-7. '
                  f"Replayed on {result.get('platform', 'an unrecorded platform')}; "
                  '`tests/test_championship_inclusion.py` asserts both on the pinned runs on every CI platform.',
                  '', '| run (UTC) | snapshot | recorded excluded_leagues | Championship forecasts | value shortlist | '
                  'cagey tier | master |', '|---|---|---|---|---|---|---|']
        for r in result['replay']:
            cell = lambda f: ((('release: byte-identical' if f['release_byte_identical'] else 'release: DIFFERS')
                               + '; archive: ' + ('byte-identical' if f['archive_byte_identical'] else
                                                  'same values' if f['archive_same_values'] else 'DIFFERS'))
                              if f['stored'] else 'not stored')
            lines.append(f"| {r['generated_at_utc'][:16].replace('T', ' ')} | {r['snapshot']} | "
                         f"{', '.join(r['excluded_leagues'] or []) or 'none'} | {r['championship_forecasts']} | "
                         + ' | '.join(cell(r['files'][n]) for n in FILES) + ' |')
        lines.append('')
    if 'dry_run' in result:
        d = result['dry_run']
        lines += ['## Dry run on the latest stored inputs', '',
                  f"Run of {d['generated_at_utc'][:16].replace('T', ' ')} UTC (`football_output_v2/raw`), rebuilt at "
                  "its own clock without any request, under the settings it recorded and under today's settings "
                  f"(excluded leagues: recorded {d['recorded_excluded_leagues'] or 'none'}, today "
                  f"{d['today_excluded_leagues'] or 'none'}).", '',
                  "| Championship | recorded settings | today's settings |", '|---|---|---|']
        keys = (('forecast fixtures', 'forecast_fixtures'), ('priced offers (decision rows)', 'priced_offers'),
                ('fixtures on the cagey tier', 'cagey_tier_fixtures'),
                ('fixtures on the value shortlist', 'value_shortlist_fixtures'), ('master picks', 'master_picks'),
                ('of which research fills', 'master_research_fills'), ('Lucky_Picks', 'lucky_picks'))
        for label, key in keys:
            lines.append(f"| {label} | {d[RECORDED][key]} | {d[TODAY][key]} |")
        for label, key in (('all leagues: master picks', 'master_picks'), ('all leagues: Lucky_Picks', 'lucky_picks')):
            lines.append(f"| {label} | {d[RECORDED]['all_leagues'][key]} | "
                         f"{d[TODAY]['all_leagues'][key]} |")
        lines.append(f"| run summary records excluded_leagues | {d[RECORDED]['summary_records_excluded_leagues']} | "
                     f"{d[TODAY]['summary_records_excluded_leagues']} |")
        lines.append('')
        window = d.get('forecast_kickoffs')
        if not d[TODAY]['forecast_fixtures']:
            lines += ['This run forecast no Championship fixture: its forecasts kick off '
                      + (f"from {window[0][:16].replace('T', ' ')} to {window[1][:16].replace('T', ' ')} UTC"
                         if window else 'nowhere (no forecast)')
                      + ', and no Championship match falls in that window, so these counts show only that the '
                      'release leaves the other leagues\' lists unchanged.', '']
        r = d.get('same_rules') or {}
        if r.get('league'):
            lines += ['### Same rules: a fixture relabelled as the Championship', '',
                      f"Stand-in while no Championship match is forecast: the {r['relabelled_forecasts']} "
                      f"{r['league']} forecast(s) of this run (the league of its best-ranked domestic master pick) "
                      'relabelled "Championship" and the run rebuilt. **Same** compares with the original run, leaving '
                      'out `fixture_key` (it holds the league) and the master\'s Heads-up columns (frozen in the run '
                      'summary under the original key, so a relabelled fixture finds none; display only).', '',
                      '| | same as under its own league | Championship rows, today | Championship rows, before the '
                      'release |', '|---|---|---|---|']
            for name, v in r['lists'].items():
                lines.append(f"| {name} | {'yes' if v['same_as_under_its_own_league'] else 'NO'} | "
                             f"{v['championship_rows_today']} | {v['championship_rows_before_release']} |")
            lines += [f"| master picks | | {r['master_picks']['today']} | {r['master_picks']['before_release']} |",
                      f"| Lucky_Picks (weights read the Heads-up, so counted only) | | {r['lucky_picks']['today']} | "
                      f"{r['lucky_picks']['before_release']} |", '',
                      'Before the release the run summary records `excluded_leagues` '
                      f"{r['before_release_summary']['excluded_leagues']} with "
                      f"{r['before_release_summary']['excluded_league_fixtures']} fixture(s) kept out.", '']
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--replay', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--since', default=SINCE)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    import platform
    result = {'platform': f'{platform.system()} (Python {platform.python_version()})'}
    if args.replay:
        result['replay'] = replay(args.since)
    if args.dry_run:
        result['dry_run'] = dry_run()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(result, indent=1, sort_keys=True) + '\n', encoding='utf-8',
                                              newline='\n')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8', newline='\n')
    print(report(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
