"""Live check of research v6 (CE3n) on Champions League and Europa League fixtures (PR #178 review, 15 Nov 2026; the
Europa League since 23 Dec 2026: a missing team or model there showed no warning).

This check runs automatically on every forecast run that holds fixtures of the competition
(football_value_pipeline_v2_standalone writes it to the run summary as `ce3n_ucl_live_check` and `ce3n_uel_live_check`;
a check that fails is a warning on the run page, failure_warning, never a failed run) and in the weekly report
(research_monitoring.european_live_check, from the published snapshots): the runs until one has passed it, and the
newest one.

For every UCL or UEL forecast of the run, from its frozen row and research only (no result, no odds):

  competition    the forecast is research v6 and its frozen CE3n fit names the row's competition;
  mapping        each side has a European training name; where research_history_json froze one (the reviewed
                 resolver), the fit uses that name; the domestic identity is the fit file's reviewed identity for
                 that name (or none, recorded); a side with an identity has a domestic strength in the window;
  fit window     the frozen window is the harness's fold for the research day (expected origin), not stale;
  CE shadow      v4 recomputed from the frozen inputs gives the shadow probabilities and the CE goal rates, within
                 TOLERANCE (another computer gives the same rates to about the 16th digit only);
  frozen replay  v6 recomputed from the frozen inputs and fit reproduces the frozen probabilities, and so does the
                 live replay's candidate C (research_backtest.archived_candidates);
  unvalidated    every offer of the competition in the live master carries "unvalidated view" (when the master file is given).

A run passes, for one competition, when it holds at least one v6 forecast of it, every fixture has one, and every check
passes on every one of them.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pandas as pd

VERSION = 'ce3n-live-check-v2'  # v1 (to 23 Dec 2026): the Champions League only, goal rates compared to the last digit
COMPETITIONS = {'UCL': 'UEFA Champions League', 'UEL': 'UEFA Europa League'}
SUMMARY_KEYS = {'UCL': 'ce3n_ucl_live_check', 'UEL': 'ce3n_uel_live_check'}  # in the forecast run's summary
TOLERANCE = 1e-12
CHECKS = ('competition', 'mapping', 'fit_window', 'ce_shadow', 'frozen_replay', 'unvalidated_view')


def _gap(a, b) -> float:
    if not a or not b or set(a) != set(b):
        return float('inf')
    return max(abs(float(a[k]) - float(b[k])) for k in a)


def _same_rates(a, b) -> bool:
    """Two (home, away) goal-rate pairs, equal within TOLERANCE."""
    return bool(a) and bool(b) and len(a) == len(b) and all(abs(float(x) - float(y)) <= TOLERANCE for x, y in zip(a, b))


def fixtures_key(competition) -> str:
    """Where a competition's result holds its number of fixtures: ucl_fixtures or uel_fixtures."""
    return f'{competition.lower()}_fixtures'


def check_forecast(row, competition='UCL') -> dict:
    """The checks for one forecast row of the competition (a dict as saved in predictions.csv)."""
    import research_backtest as rb
    import research_ce3n as ce3n
    import team_research as tr
    from asian_handicap import margins
    research = tr.decode(row.get('team_research_json'))
    out = {'home_team': row.get('home_team'), 'away_team': row.get('away_team'),
           'kickoff_utc': str(row.get('kickoff_utc')), 'version': research.get('version'), 'problems': []}
    problems = out['problems']
    fit = research.get('ce3n_fit') or {}
    ok = {}
    ok['competition'] = research.get('version') in tr.CE3N_VERSIONS and fit.get('competition') == competition
    if not ok['competition']:
        problems.append(f"competition: version {research.get('version')}, fit competition {fit.get('competition')}")
    frozen_names = (tr.decode(row.get('research_history_json')).get('teams') or {})
    mapping = True
    try:
        identities = ce3n.load_fits()['identities']
    except (OSError, ValueError) as exc:
        identities, mapping = {}, False
        problems.append(f'mapping: fit file unavailable ({type(exc).__name__})')
    sides = {}
    for side in ('home', 'away'):
        entry = fit.get(side) or {}
        name = entry.get('european_name')
        ident = identities.get(name) if name else None
        sides[side] = {'european_name': name, 'league': entry.get('league'), 'domestic_team': entry.get('domestic_team'),
                       'strength': entry.get('strength') is not None}
        if not name:
            mapping = False
            problems.append(f'mapping: {side} side has no European training name')
            continue
        if frozen_names.get(side) and frozen_names[side] != name:
            mapping = False
            problems.append(f"mapping: {side} fit name {name!r} differs from the frozen training name {frozen_names[side]!r}")
        if (list(ident) if ident else [None, None]) != [entry.get('league'), entry.get('domestic_team')]:
            mapping = False
            problems.append(f'mapping: {side} identity {entry.get("league")}/{entry.get("domestic_team")} is not the '
                            f'reviewed identity {ident}')
        if ident and fit.get('strengths_available') and entry.get('strength') is None:
            mapping = False
            problems.append(f'mapping: {side} club {ident[1]} has no domestic strength in the window')
    ok['mapping'] = mapping
    out['sides'] = sides
    out['domestic_used'] = bool((research.get('ce3n') or {}).get('domestic_used'))
    ok['fit_window'] = bool(fit) and fit.get('origin') == fit.get('expected_origin') and not fit.get('stale')
    if not ok['fit_window']:
        problems.append(f"fit window: origin {fit.get('origin')}, expected {fit.get('expected_origin')}, stale {fit.get('stale')}")
    out['fit_origin'] = fit.get('origin')
    cutoff = tr.utc(research.get('observed_at_utc'))
    evidence = copy.deepcopy(research.get('evidence', {}))
    for key in ('quality_review', 'rest_and_travel'):
        evidence.pop(key, None)
    try:
        v4 = tr.prepare(row, cutoff, copy.deepcopy(evidence), version=tr.V4_VERSION)
        shadow = research.get('shadow_v4') or {}
        ok['ce_shadow'] = (_gap(v4.get('margin_distribution'), shadow.get('margin_distribution')) <= TOLERANCE
                           and _same_rates(v4.get('goal_rates'), (research.get('ce3n') or {}).get('ce_goal_rates'))
                           and _same_rates(v4.get('goal_rates'), shadow.get('goal_rates')))
        again = tr.prepare(row, cutoff, copy.deepcopy(evidence), version=research.get('version'), ce3n_fit=fit or None)
        replay_gap = _gap(again.get('margin_distribution'), research.get('margin_distribution'))
        matrices, gaps = rb.archived_candidates({**row}, cutoff + pd.Timedelta(seconds=1))
        candidate_gap = (_gap(json.loads(margins(matrices['C'])), research.get('margin_distribution'))
                         if 'C' in matrices else float('inf'))
        ok['frozen_replay'] = replay_gap <= TOLERANCE and candidate_gap <= TOLERANCE
        out.update(replay_max_abs_diff=replay_gap, candidate_max_abs_diff=candidate_gap)
    except (ValueError, TypeError, KeyError) as exc:
        ok.setdefault('ce_shadow', False)
        ok['frozen_replay'] = False
        problems.append(f'replay failed: {type(exc).__name__}: {exc}')
    if not ok['ce_shadow']:
        problems.append('CE shadow: v4 on the frozen inputs differs from the frozen shadow')
    if not ok['frozen_replay']:
        problems.append('frozen replay: v6 does not reproduce the frozen probabilities')
    out['checks'] = ok
    return out


def check_run(predictions, master=None, competition='UCL') -> dict:
    """The check for one run and competition: `predictions` (records or a DataFrame, as saved), `master` (the live
    master file's rows, or None when it isn't available)."""
    import team_research as tr
    if isinstance(predictions, pd.DataFrame):
        predictions = predictions.astype(object).where(predictions.notna(), None).to_dict('records')
    league = COMPETITIONS[competition]
    fixtures = [r for r in predictions if str(r.get('league')) == league]
    live = tr.configured_live()['european']
    result = {'version': VERSION, fixtures_key(competition): len(fixtures)}
    if not fixtures:
        return {**result, 'status': f'no {competition} fixtures'}
    with_research = [r for r in fixtures if tr.decode(r.get('team_research_json')).get('margin_distribution')]
    forecasts = [check_forecast(r, competition) for r in with_research]
    unvalidated = None
    if master is not None:
        frame = master if isinstance(master, pd.DataFrame) else pd.DataFrame(master)
        if len(frame) and 'league' in frame:
            rows = frame.loc[frame['league'].astype(str).eq(league)]
            if 'unvalidated_view' in rows:
                flags = rows['unvalidated_view'].astype(str).str.lower().eq('true')
                unvalidated = {'offers': int(len(rows)), 'not_flagged': int((~flags).sum())}
    checks = {name: all(f['checks'].get(name) for f in forecasts) for name in CHECKS[:-1]}
    checks['unvalidated_view'] = None if unvalidated is None else unvalidated['not_flagged'] == 0
    passed = bool(forecasts) and len(forecasts) == len(fixtures) and all(checks[n] for n in CHECKS[:-1]) \
        and checks['unvalidated_view'] is not False
    status = 'passed' if passed else (f'not applicable: {competition} live research is v4' if live != tr.CE3N_VERSION
                                      else 'failed')
    without = len(fixtures) - len(forecasts)
    return {**result, 'status': status, f'{competition.lower()}_forecasts_with_research': len(forecasts), 'checks': checks,
            'unvalidated_view': unvalidated, 'domestic_used': sum(f['domestic_used'] for f in forecasts),
            'problems': sorted({p for f in forecasts for p in f['problems']}) +
                        ([f'{without} {competition} forecasts without research'] if without else []) +
                        ([] if checks['unvalidated_view'] is not False else
                         [f"{unvalidated['not_flagged']} {competition} master offers not flagged unvalidated view"]),
            'forecasts': forecasts}


def run_checks(predictions, out_dir) -> dict:
    """The run's checks for its summary, {summary key: result}, for each competition that has fixtures. They read the live
    master file of this run (master_shortlist.csv) if written."""
    path = Path(out_dir) / 'master_shortlist.csv'
    master = None
    if path.exists():
        try:
            master = pd.read_csv(path, low_memory=False)
        except pd.errors.EmptyDataError:
            master = pd.DataFrame()
    out = {}
    for competition, key in SUMMARY_KEYS.items():
        try:
            result = check_run(predictions, master, competition)
        except Exception as exc:  # one competition's check never hides the other's
            result = {'status': 'error', 'error': f'{type(exc).__name__}: {exc}'}
        if result['status'] == 'passed':
            result.pop('forecasts', None)
        if result['status'] == 'error' or result.get(fixtures_key(competition)):
            out[key] = result
    return out


def failure_warning(summary) -> str | None:
    """One line for the run page when a competition's check failed or could not run; None when nothing is wrong."""
    parts = []
    for competition, key in SUMMARY_KEYS.items():
        result = summary.get(key) if isinstance(summary, dict) else None
        if not isinstance(result, dict) or result.get('status') not in ('failed', 'error'):
            continue
        if result['status'] == 'error':
            parts.append(f"{COMPETITIONS[competition]}: the check could not run ({result.get('error')})")
            continue
        problems = [str(p) for p in result.get('problems') or []]
        more = f'; and {len(problems) - 5} more' if len(problems) > 5 else ''
        parts.append(f"{COMPETITIONS[competition]}, {result.get(fixtures_key(competition))} fixtures: "
                     f"{'; '.join(problems[:5]) or 'no reason recorded'}{more}")
    return None if not parts else ('EUROPEAN LIVE CHECK FAILED: ' + '. '.join(parts) + '. The forecasts are published. '
                                   'Check the team names and the CE3n fit before betting these matches.')
