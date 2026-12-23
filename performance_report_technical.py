"""The Technical sheet of football_performance_report.xlsx: calibration, closing-line value, model monitoring, data
health and model activity on one sheet behind the reader's sheets (display only; performance_report_layout.py).

Every figure is read from files the review has already written:

  performance/clv_scoreboard/summary.json, clv_report/        closing-line value
  performance/price_edge_v27/summary.json                     rollback rule and release incidents of a compared master
  performance/research_v5_monitoring.json                     CE3n vs CE figures, UCL and UEL live checks, home favourites
  performance/pipeline_health.json, workflow_health.json      data health and the last validation's warnings
  odds_api_usage/usage_log.jsonl                              Odds API credits and the last forecast run
  model_activity/activity_log.jsonl                           releases, refits, stale fits, switch changes, rollback
                                                              checks and master fallbacks (model_activity.py)

Release status. Each release's status is read from its live switch (performance_report_data.RELEASES) when the workbook is
built, so no section can show an outdated one; a compared master's adds its rollback check's state. After a rollback the
date is the first archived forecast run made without the release, when one exists. The research models' own reviews are
judged once (one_time_reviews.py) and are rows of the Reviews sheet; here CE3n's figures (the "ce3n" entry of
research_v5_monitoring.json) have no status.

Layout: column A names the item, column B holds every text (wide, wrapped), the rest hold figures, so the sections
share their column widths.
"""
from __future__ import annotations

from datetime import datetime
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import excel_book as xb
from week_intervals import MIN_INTERVAL_WEEKS
from performance_report_data import (LISTS, NAMES, PERIODS, RELEASES, closing_totals, config_path, live_list, load,
                                     load_json, read_rows, switch)

MONITORING = 'research_v5_monitoring.json'
NOT_AVAILABLE = 'monitoring data not available yet'
BANDS = ((0.0, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.75), (0.75, 0.8), (0.8, 0.85), (0.85, 0.9), (0.9, 1.000001))
NO_GRADED = 'no graded picks'
SMALL = 30  # below this many graded picks or fixtures a figure is a small sample
WIDE, TEXT, FIGURE = 46, 92, 17  # widths of column A, column B and the figure columns
SPAN = 10
MASTER_NAMES = {'previous': 'the previous master (rule master-new-fill-rule-v4), Asian handicap lines only',
                'new': 'New master', 'strong': 'Strong master', 'old': 'Old master'}


# --- release status ----------------------------------------------------------------------------------------------

def archived_runs(root: Path, name: str) -> List[Tuple[datetime, Path]]:
    """(generation time, folder) of every archived run holding `name`, oldest first."""
    base = Path(root) / 'performance' / 'snapshots'
    out = []
    for path in sorted(base.glob(f'*/{name}')) if base.exists() else []:
        if path.parent.name.startswith('.capture-'):
            continue
        meta = 'selection_summary.json' if name == 'selection_summary.json' else 'metadata.json'
        stamp = xb.parse_utc(load_json(path.parent / meta).get('generated_at_utc'))
        if stamp is not None:
            out.append((stamp, path.parent))
    return sorted(out)


def research_versions(folder: Path, european: bool) -> set:
    """The research versions of a run's forecasts in one scope (UCL/UEL or domestic)."""
    from team_research import EUROPEAN_COMPETITIONS, decode
    versions = set()
    for row in read_rows(folder / 'predictions.csv'):
        if (str(row.get('league')) in EUROPEAN_COMPETITIONS) == european:
            version = decode(row.get('team_research_json')).get('version')
            if version:
                versions.add(version)
    return versions


def rollback_date(root: Path, key: str) -> Optional[datetime]:
    """When a release was rolled back: the first archived run after the release's last run that was made without it,
    or None when no run has been made since (or the release never ran)."""
    after = None
    if key == 'master':
        from master_shortlist import VERSION_NEW_LIVE
        for stamp, folder in reversed(archived_runs(root, 'selection_summary.json')):
            version = (load_json(folder / 'selection_summary.json').get('master_shortlist') or {}).get('version')
            if version == VERSION_NEW_LIVE:
                return after
            after = stamp if version else after
        return None
    from team_research import CE3N_VERSIONS, C6_VERSIONS
    released = set(CE3N_VERSIONS if RELEASES[key]['european'] else C6_VERSIONS)
    for stamp, folder in reversed(archived_runs(root, 'predictions.csv')):
        versions = research_versions(folder, RELEASES[key]['european'])
        if versions & released:
            return after
        after = stamp if versions else after
    return None


def ce3n_figures(root: Path) -> Tuple[Optional[dict], str]:
    """(CE3n's monitoring figures, '') or (None, why there are none)."""
    if not (Path(root) / 'performance' / MONITORING).exists():
        return None, f'the review has not written performance/{MONITORING} yet'
    figures = load(root, MONITORING).get('ce3n')
    if not isinstance(figures, dict) or not figures:
        return None, f'performance/{MONITORING} has no "ce3n" entry yet'
    return figures, ''


def release_status(root: Path, key: str, state: Optional[str] = None, missing: str = '') -> str:
    """The release's status from its live switch: rolled back (with the date when known), or live; a compared master with
    its rollback check's `state`, or with why that is not available yet (`missing`)."""
    spec = RELEASES[key]
    value, problem = switch(key)
    if value is None:
        return f'Release status unknown: {problem}'
    if value == spec['rolled']:
        date = rollback_date(root, key)
        return spec['back'] + (f' on {xb.eat_text(date)} (first forecast run after the switch)' if date else
                               ' (date not known: no archived forecast run since the switch)')
    if key == 'master' and value == spec.get('previous'):
        return (f"{spec['previous_live']} - no comparison or rollback check runs (Paul, 28 Nov 2026)")
    if key == 'master' and value == spec.get('strong'):
        return (f"{spec['strong_live']} - its rollback check (strong vs today's master) is in the weekly report "
                f"(performance/price_edge_v27/report.md)")
    if key == 'master':
        return f"{spec['live']} - {state}" if state else f"{spec['live']} - {NOT_AVAILABLE} ({missing})"
    return spec['live']


def master_status(root: Path, rollback: dict) -> str:
    return release_status(root, 'master', master_rollback_status(rollback) if rollback else None,
                          'the review has not recorded the rollback check yet')


def health_data(root: Path, health: Optional[dict]) -> dict:
    return health if health is not None else load(root, 'pipeline_health.json')


def usage(root: Path) -> Tuple[List[dict], dict]:
    """The Odds API usage log under this output root (odds_api_usage/usage_log.jsonl) and the latest key balances."""
    from odds_api_usage import LOG, latest_balances, read_log
    records = read_log(root, LOG.relative_to(LOG.parts[0]))
    return records, latest_balances(records)


def activity_log(root: Path) -> List[dict]:
    """The model activity log under this output root (model_activity/activity_log.jsonl), oldest first."""
    from model_activity import RELATIVE, read
    try:
        return read(Path(root) / RELATIVE)
    except Exception:  # noqa: BLE001  (display only)
        return []


def latest_activity(events: Sequence[dict], key: str) -> Optional[dict]:
    from model_activity import last
    return last(events, key)


# --- formatting helpers ------------------------------------------------------------------------------------------

def value_or(value: Any, reason: str, shown: str = '') -> Any:
    """The value, as text in the format `shown` when given; the reason when there is none."""
    if value is None:
        return reason
    return format(value, shown) if shown else value


def interval_text(interval: Any, kind: str = 'pct', matches: Any = None) -> str:
    """'low to high'. Without one: 'none under 6 weeks' when `matches` are graded, else 'not computed yet'."""
    if not interval or len(interval) != 2 or any(xb.number(v) is None for v in interval):
        return f'none under {MIN_INTERVAL_WEEKS} weeks' if xb.number(matches) else 'not computed yet'
    a, b = (float(v) for v in interval)
    if kind == 'pct':
        return f'{a:+.1%} to {b:+.1%}'
    return f'{a:+.5f} to {b:+.5f}'


def status_rules(sheet: xb.Sheet, ref: str) -> None:
    for text in ('ROLLBACK TRIGGERED', 'FAILED', 'MISSING', 'Release status unknown'):
        sheet.highlight(ref, 'bad', 'contains_case', text)
    sheet.highlight(ref, 'warn', 'begins', 'Rolled back')
    sheet.highlight(ref, 'good', 'contains', 'not triggered')
    for text in ('Waiting', NOT_AVAILABLE):
        sheet.highlight(ref, 'warn', 'contains', text)


def money_rules(sheet: xb.Sheet, table: xb.Table, headers: Iterable[str]) -> None:
    for header in headers:
        sheet.highlight(table.column_range(header), 'good_font', 'gain')
        sheet.highlight(table.column_range(header), 'bad_font', 'loss')


def fit(sheet: xb.Sheet, table: xb.Table) -> None:
    """Row heights for the wide text column (B), line breaks counted."""
    for row in range(table.top + 1, table.bottom + 1):
        value = sheet.get(row, 2)
        lines = sum(max(1, math.ceil(len(part) / (TEXT - 8))) for part in str(value or '').split('\n'))
        if lines > 1:
            sheet.heights[row] = 14 * lines + 4


def block(sheet: xb.Sheet, row: int, title: str, headers: Sequence[str], rows: Sequence[Sequence[Any]],
          kinds: Sequence[str], empty: str = 'none recorded', filters: bool = False) -> xb.Table:
    """A section heading and its table, on the sheet's shared columns: an item, its text, then figures."""
    sheet.section(row, title, SPAN)
    widths = {h: WIDE if i == 0 else TEXT if i == 1 else FIGURE for i, h in enumerate(headers)}
    table = sheet.table(row + 1, headers, rows, kinds, widths=widths, bold_first=True, empty=empty,
                        reasons='right_text', filters=filters)
    fit(sheet, table)
    return table


def facts(sheet: xb.Sheet, row: int, title: str, rows: Sequence[Sequence[Any]], empty: str = 'none recorded') -> xb.Table:
    return block(sheet, row, title, ['Item', 'What it shows'], rows, ['text', 'wrap'], empty)


def cell(table: xb.Table, row: int = 1) -> str:
    """One cell of a table's text column."""
    return f'{xb.address(table.top + row, 2)}:{xb.address(table.top + row, 2)}'


def status_line(status: str, detail: str) -> str:
    return f'{status}\n{detail}' if detail else status


# --- model monitoring --------------------------------------------------------------------------------------------

def master_rollback_status(rollback: dict) -> str:
    """The release's rollback status as the review recorded it (price_edge_tracking.master_rollback)."""
    if not rollback:
        return 'not recorded (no review yet)'
    status = str(rollback.get('status') or '')
    if rollback.get('triggered'):
        return 'ROLLBACK TRIGGERED'
    if status == 'WAITING':
        from model_activity import master_progress
        return f'Waiting: {master_progress(rollback)}'
    if status == 'NOT TRIGGERED':
        return 'not triggered'
    return status or 'not recorded'


def switch_text(key: str) -> str:
    spec = RELEASES[key]
    value, problem = switch(key)
    return problem if value is None else f"{config_path(key).name} {'.'.join(spec['path'])} = \"{value}\""


def data_health(ctx) -> Tuple[List[List[Any]], List[List[str]]]:
    rows: List[List[Any]] = []
    freshness = ctx.health.get('forecast_freshness') or {}
    age = xb.number(freshness.get('age_hours'))
    rows.append(['Last forecast generated', xb.eat_text(freshness.get('generated_at_utc')),
                 (f'{age:.0f} hours before the review; ' if age is not None else '')
                 + f"{freshness.get('upcoming_fixture_count', 'unknown')} upcoming fixtures; status "
                 + str(freshness.get('status') or 'not recorded').replace('_', ' ').lower()])
    try:
        records, balances = usage(ctx.root)
    except Exception:  # noqa: BLE001  (display only)
        records, balances = [], {}
    forecasts = [r for r in records if (xb.number(r.get('forecast_rows')) or 0) > 0]
    rows.append(['Last run that produced forecasts', xb.eat_text(forecasts[-1].get('recorded_at_utc'))
                 if forecasts else 'none in the usage log',
                 f"{forecasts[-1].get('workflow', 'workflow not recorded')}: {int(forecasts[-1]['forecast_rows'])} "
                 'forecast rows' if forecasts else 'odds_api_usage/usage_log.jsonl'])
    if records:
        last = records[-1]
        rows.append(['Last forecast workflow run', xb.eat_text(last.get('recorded_at_utc')),
                     f"{last.get('outcome') or 'outcome not recorded'}: {last.get('message') or 'no message'}"])
    else:
        rows.append(['Last forecast workflow run', 'none in the usage log', 'odds_api_usage/usage_log.jsonl'])
    if balances:
        total = sum(int(v['remaining']) for v in balances.values())
        detail = '; '.join(f"{slot}: {v['remaining']} left ({xb.eat_text(v.get('observed_at_utc'))})"
                           for slot, v in sorted(balances.items()))
        exhausted = bool(records and records[-1].get('all_keys_exhausted'))
        rows.append(['Odds API credits left', f'{total}' + (' (all keys exhausted)' if exhausted else ''), detail])
    else:
        rows.append(['Odds API credits left', 'not recorded', 'No usage log entry with key balances yet.'])
    workflow = load(ctx.root, 'workflow_health.json')
    rows.append(['Last report validation', str(workflow.get('status') or 'not recorded'),
                 f"workflow_checks.py reports, {xb.eat_text(workflow.get('reviewed_at_utc'))}"])
    errors = ctx.metrics.get('provider_errors') or {}
    rows.append(['Result provider', 'errors recorded' if errors else 'no errors',
                 '; '.join(f'{k}: {v}' for k, v in sorted(errors.items())) or 'football-data.org results verified'])
    warnings = [['Last report validation', str(w)] for w in workflow.get('warnings') or []]
    if live_list(ctx.root) != 'previous':
        warnings += [['Master release', str(m)]
                     for m in (ctx.tracking.get('master_release_incidents') or {}).get('messages') or []]
    return rows, warnings


# --- calibration and closing-line value ----------------------------------------------------------------------------

def band_reading(n: int, gap: Optional[float]) -> str:
    return ('no graded picks' if not n else f'small sample (under {SMALL})' if n < SMALL else
            'within 5 points' if abs(gap) <= 5 else
            'actual lower than predicted' if gap < 0 else 'actual higher than predicted')


def calibration(sheet: xb.Sheet, ctx, row: int) -> int:
    rows = []
    for lo, hi in BANDS:
        readings, figures = [], []
        for which in LISTS:
            part = [p for p in ctx.by_list[which] if p['profit'] is not None and p['p_no_loss'] is not None
                    and lo <= p['p_no_loss'] < hi]
            n = len(part)
            predicted = sum(p['p_no_loss'] for p in part) / n if n else None
            actual = sum(p['profit'] >= -1e-12 for p in part) / n if n else None
            gap = (actual - predicted) * 100 if n else None
            readings.append(f'{NAMES[which]}: {band_reading(n, gap)}')
            figures += [n, value_or(predicted, NO_GRADED), value_or(actual, NO_GRADED), value_or(gap, NO_GRADED)]
        rows.append([f'{lo:.0%}–{min(hi, 1):.0%}', '; '.join(readings), *figures])
    table = block(sheet, row, 'Calibration: predicted against actual no-loss rate, by predicted band',
                  ['Predicted no-loss band', 'Reading', *(f'{NAMES[w]}: {part}' for w in LISTS for part in
                                                         ('graded', 'predicted', 'actual', 'gap (points)'))],
                  rows, ['text', 'wrap'] + ['int', 'pct', 'pct', 'points'] * 2)
    sheet.highlight(table.column_range('Reading'), 'bad', 'contains', 'actual lower than predicted')
    sheet.note(table.bottom + 1, 'Predicted: the chance the list ranked or scored the pick by, frozen before kickoff. '
                                 'Actual: won, half won or refunded. Picks since tracking started.', SPAN)
    return table.bottom + 3


def clv_reading(n, t):
    """Descriptive reading gated on independent fixture count."""
    if not n or n < 30:
        return 'Small sample'
    if t is not None and t >= 2:
        return 'Positive (t >= 2)'
    if t is not None and t <= -2:
        return 'Negative (t <= -2)'
    return 'Not distinguishable from zero'


def closing_value(sheet: xb.Sheet, ctx, row: int) -> int:
    rows = []
    for which in LISTS:
        for period, label in PERIODS.items():
            total = closing_totals(ctx.root, which, period)
            rows.append([f'{NAMES[which]}, {label}', 'no closing price yet' if not total['n'] else
                         f'small sample (under {SMALL})' if total['n'] < SMALL else 'descriptive only', total['n'],
                         value_or(total['raw'], 'none yet'), value_or(total['margin_free'], 'none yet')])
    table = block(sheet, row, "Closing-line value: the picks' price against Pinnacle's closing price",
                  ['List and period', 'Reading', 'Picks with a close', 'Raw CLV', 'Margin-free CLV'], rows,
                  ['text', 'wrap', 'int', 'signed_pct', 'signed_pct'])
    money_rules(sheet, table, ['Raw CLV', 'Margin-free CLV'])
    sheet.note(table.bottom + 1, "Raw: price taken / Pinnacle's closing price - 1. Margin-free: price taken x the "
                                 'closing probability with the margin removed - 1, so the margin counts against the '
                                 'pick. From performance/clv_scoreboard/summary.json; picks inside a locked test '
                                 'period are counted in these totals only.', SPAN)
    row = table.bottom + 3
    heading = 'Every priced Asian handicap candidate, by entry bookmaker (shortlisted or not, all runs)'
    if load(ctx.root, 'clv_report/summary.json').get('status') != 'OK':
        sheet.section(row, heading, SPAN)
        sheet.note(row + 1, 'No candidate CLV report yet: the daily review writes it (clv_report.py).', SPAN, 'warn')
        return row + 3
    rows = []
    records = [r for r in read_rows(ctx.root / 'performance' / 'clv_report' / 'by_market_bookmaker.csv')
               if r.get('market_family') == 'Asian handicap']
    for r in sorted(records, key=lambda r: -(xb.number(r.get('pinnacle_fair_n')) or 0)):
        fixtures, t = int(xb.number(r.get('fixtures')) or 0), xb.number(r.get('pinnacle_fair_t_stat'))
        rows.append([str(r.get('entry_bookmaker') or 'not recorded'), clv_reading(fixtures, t),
                     int(xb.number(r.get('pinnacle_fair_n')) or 0), fixtures,
                     value_or(xb.number(r.get('pinnacle_fair_mean')), 'no quotes'),
                     value_or(xb.number(r.get('pinnacle_fair_positive_share')), 'no quotes'),
                     value_or(t, 'not computed')])
    table = block(sheet, row, heading,
                  ['Entry bookmaker', 'Reading', 'Candidates', 'Fixtures', 'Margin-free CLV', 'Positive share', 't'],
                  rows, ['text', 'wrap', 'int', 'int', 'signed_pct', 'pct', 'odds'], 'no Asian handicap candidates yet')
    ref = table.column_range('Reading')
    sheet.highlight(ref, 'good', 'begins', 'Positive')
    sheet.highlight(ref, 'bad', 'begins', 'Negative')
    money_rules(sheet, table, ['Margin-free CLV'])
    return table.bottom + 2


def coverage_text(figures: dict) -> str:
    return '; '.join(f'{k}: {v}' for k, v in sorted((figures.get('coverage') or {}).items())) or 'no graded matches yet'


def slopes_text(calibration: Optional[dict]) -> str:
    calibration = calibration or {}
    parts = []
    for name, slopes in sorted((calibration.get('slopes') or {}).items()):
        shown = [f"{side} {float(slopes[side]):.2f}" for side in ('home', 'away') if xb.number(slopes.get(side)) is not None]
        parts.append(f"{name}: {', '.join(shown) if shown else 'not computed yet'}")
    graded = calibration.get('graded_matches', 0)
    return (f"{'; '.join(parts) or 'not computed yet'} ({graded} graded matches; reported, not a trigger)")


def competition_text(part: dict) -> str:
    diff = part.get('ce3n_minus_ce_log_loss')
    return (f"{part.get('matches', 0)} graded matches over {part.get('weeks', 0)} weeks; CE3n − CE "
            f"{'not computed yet' if xb.number(diff) is None else f'{float(diff):+.5f}'}; 95% interval "
            f"{interval_text(part.get('interval_95'), 'log', part.get('matches'))}; calibration {slopes_text(part.get('calibration'))}")


def live_check_text(check: Optional[dict], competition: str = 'UCL') -> str:
    if not check:
        return 'not recorded'
    passed = check.get('passed_on') or {}
    if check.get('status') == 'passed' and passed:
        return (f"passed on the run of {xb.eat_text(passed.get('generated_at_utc'))} "
                f"({passed.get(competition.lower() + '_fixtures')} {competition} fixtures)")
    return str(check.get('status') or 'not recorded')


def monitoring(book: xb.Book, sheet: xb.Sheet, ctx, row: int) -> int:
    """The live master (and, while two masters are compared, their rollback rule), then the research models."""
    live = live_list(ctx.root)
    if live == 'previous':  # one master list since 28 Nov 2026: no comparison or rollback rule
        table = facts(sheet, row, 'Master shortlist', [
            ['Status', release_status(ctx.root, 'master')], ['Release switch', switch_text('master')],
            ['Live list', MASTER_NAMES[live]]])
        book.define('master_rollback_status', sheet, table.top + 1, 2)
        row = table.bottom + 2
    else:
        row = _master_rollback_section(book, sheet, ctx, live, row)
    return _research_sections(book, sheet, ctx, row)


def _master_rollback_section(book: xb.Book, sheet: xb.Sheet, ctx, live: str, row: int) -> int:
    rollback = ctx.tracking.get('master_rollback') or {}
    incidents = ctx.tracking.get('master_release_incidents') or {}
    nm, om = rollback.get('new_master') or {}, rollback.get('old_master') or {}
    recorded = rollback.get('live_master_list') or ctx.tracking.get('live_master_list')
    failed, missing = ((incidents.get(k) or {}).get('runs', 0) for k in ('new_master_failed', 'baseline_missing'))
    table = facts(sheet, row, 'New master vs old master: rollback rule', [
        ['Status', master_status(ctx.root, rollback)],
        ['Release switch', switch_text('master')],
        ['Live list', MASTER_NAMES[live] + ('' if recorded in (None, live) else
                                            f' (the last review ran with the {recorded} master live; the next review '
                                            're-runs the rollback check)')],
        ['New master graded matches / weeks', f"{nm.get('graded_matches', 0)} / {nm.get('weeks', 0)}"],
        ['Old master graded matches / weeks', f"{om.get('graded_matches', 0)} / {om.get('weeks', 0)}"],
        ['Minimum on each list', f"{rollback.get('min_graded_matches', 150)} matches over "
                                 f"{rollback.get('min_weeks', 3)} weeks"],
        ['New − old return per bet', value_or(xb.number(rollback.get('difference')), 'not computed yet', '+.1%')],
        ['95% interval (weeks resampled)', interval_text(rollback.get('interval_95'))],
        ['Release incidents', 'none' if not (failed or missing) else
         f'NEW MASTER FAILED in {failed} runs; BASELINE MISSING in {missing} runs'],
        ['Rule', rollback.get('rule') or 'not recorded (no review yet)']])
    status_rules(sheet, cell(table))
    book.define('master_rollback_status', sheet, table.top + 1, 2)
    return table.bottom + 2


def _research_sections(book: xb.Book, sheet: xb.Sheet, ctx, row: int) -> int:
    judged = 'judged once, on the Reviews sheet; nothing here is a trigger'
    table = facts(sheet, row, 'Research v5 (domestic leagues)', [
        ['Status', release_status(ctx.root, 'v5')], ['Release switch', switch_text('v5')],
        ['What v5 holds', 'every domestic research model since 14 Nov 2026 (C6, C6S2 from 9 Dec, A2 from 15 Dec)'],
        ['Its review', "today's model, A2: " + judged]])
    status_rules(sheet, cell(table))
    book.define('research_v5_status', sheet, table.top + 1, 2)

    ce3n, why = ce3n_figures(ctx.root)
    rows = [['Status', release_status(ctx.root, 'v6')], ['Release switch', switch_text('v6')], ['Its review', judged]]
    if ce3n is None:
        rows.append(['Why no figures', why])
    else:
        means = ce3n.get('log_loss') or {}
        rows += [['Graded matches / weeks (UCL and UEL pooled)', f"{ce3n.get('matches', 0)} / {ce3n.get('weeks', 0)}"],
                 ['CE3n − CE research log loss (AH all lines)',
                  value_or(xb.number(ce3n.get('ce3n_minus_ce_log_loss')), 'not computed yet', '+.5f')],
                 ['95% interval (weeks resampled)', interval_text(ce3n.get('interval_95'), 'log', ce3n.get('matches'))],
                 ['Mean log loss', ', '.join(f'{k} {float(v):.5f}' for k, v in sorted(means.items())
                                             if xb.number(v) is not None) or 'not computed yet'],
                 ['Calibration slopes (1 = calibrated)', slopes_text(ce3n.get('calibration'))]]
        for code, part in sorted((ce3n.get('by_competition') or {}).items()):
            rows.append([code, competition_text(part)])
        rows.append(['Coverage', coverage_text(ce3n)])
    table = facts(sheet, table.bottom + 2, 'CE3n vs CE (research v6, UCL/UEL): figures', rows)
    status_rules(sheet, cell(table))
    book.define('ce3n_status', sheet, table.top + 1, 2)
    row = ce3n_competitions(book, sheet, ctx, table.bottom + 2)

    favourites = ctx.research.get('home_favourites') or {}
    share = lambda v: value_or(xb.number(v), NO_GRADED)
    rows = [[name, f"{part.get('picks', 0)} value picks in {part.get('fixtures', 0)} matches", part.get('graded', 0),
             share(part.get('v5_predicted_home_win')), share(part.get('v4_predicted_home_win')),
             share(part.get('actual_home_win'))]
            for name, part in [*sorted((favourites.get('by_league') or {}).items()),
                               ('All three', favourites.get('all') or {})]]
    table = block(sheet, row, 'Home favourites in Eredivisie, Primeira Liga and Süper Lig (value picks under C6, C6S2 or A2, named v5)',
                  ['League', 'Sample', 'Graded', 'v5 predicted', 'v4 predicted', 'Actual home wins'], rows,
                  ['text', 'wrap', 'int', 'pct', 'pct', 'pct'])
    sheet.note(table.bottom + 1, "C6 was too confident on these leagues' home sides in the holdout (home slope 0.79). "
                                 'Latest pre-kickoff value-shortlist pick per match.', SPAN)
    return table.bottom + 3


NOT_ASSESSED = 'not assessed yet'


def not_assessed(reason: str) -> str:
    return f'{NOT_ASSESSED} ({reason})'


def competition_rows(ce3n: Optional[dict]) -> List[List[Any]]:
    """One row per competition (UCL, UEL) from research_monitoring's ce3n.by_competition (PR #178)."""
    rows = []
    parts = (ce3n or {}).get('by_competition') or {}
    for code in ('UCL', 'UEL'):
        part = parts.get(code)
        if part is None:
            rows.append([code] + ['not recorded'] * 8)
            continue
        slopes = (part.get('calibration') or {}).get('slopes') or {}

        def slope(name, side):
            return value_or(xb.number((slopes.get(name) or {}).get(side)), 'not computed')
        interval, matches = part.get('interval_95'), int(part.get('matches') or 0)
        rows.append([code, interval_text(interval, 'log', matches) if interval or matches else 'not computed', int(part.get('matches') or 0),
                     int(part.get('weeks') or 0), value_or(xb.number(part.get('ce3n_minus_ce_log_loss')), 'not computed'),
                     slope('CE3n', 'home'), slope('CE3n', 'away'), slope('CE', 'home'), slope('CE', 'away')])
    return rows


def live_check_state(check: Optional[dict], competition: str = 'UCL') -> str:
    """A competition's live check: passed / FAILED (on the newest run too), or not assessed yet with the reason."""
    if not check:
        return not_assessed(f'the review has not written the {competition} live check to performance/{MONITORING} yet')
    status, latest = str(check.get('status') or ''), check.get('latest') or {}
    if status == 'passed' and latest.get('status') == 'failed':
        return (f"FAILED on the newest run ({xb.eat_text(latest.get('generated_at_utc'))}): "
                + '; '.join(str(p) for p in (latest.get('problems') or [])[:3]))
    if status == 'passed':
        return live_check_text(check, competition)
    if status.startswith('pending') or not check.get('runs'):
        return not_assessed(f'no forecast run with a {competition} fixture under research v6 yet')
    if status == 'failed':
        return 'FAILED: ' + '; '.join(str(p) for r in check['runs'][-1:] for p in (r.get('problems') or [])[:3])
    return status or not_assessed('no status recorded')


def live_check_rows(check: Optional[dict], competition: str = 'UCL') -> List[List[str]]:
    rows = [['Status', live_check_state(check, competition)]]
    if not check:
        return rows
    runs = check.get('runs') or []
    rows += [['Runs checked', f'{len(runs)} (every run with a {competition} forecast under research v6, oldest first, '
                              'until one passes), then the newest run'
              if runs else f'none yet (no {competition} forecast under research v6)'],
             ['Check version', str(check.get('version') or 'not recorded')]]
    latest = check.get('latest')
    for run in runs[-5:] + ([latest] if latest and latest not in runs else []):
        problems = '; '.join(str(p) for p in (run.get('problems') or [])[:5])
        rows.append([f"Run of {xb.eat_text(run.get('generated_at_utc'))}",
                     f"{run.get('status')}: {run.get(competition.lower() + '_fixtures')} {competition} fixtures"
                     + (f' ({problems})' if problems else '')])
    return rows


def ce3n_competitions(book: xb.Book, sheet: xb.Sheet, ctx, row: int) -> int:
    """CE3n by competition and the UCL and UEL live checks (PR #178; UEL since 23 Dec 2026); returns the next free row."""
    ce3n, why = ce3n_figures(ctx.root)
    table = block(sheet, row, 'CE3n vs CE by competition (research v6): UCL and UEL',
                  ['Competition', '95% interval of the difference', 'Graded matches', 'Weeks', 'CE3n − CE log loss',
                   'CE3n home slope', 'CE3n away slope', 'CE home slope', 'CE away slope'], competition_rows(ce3n),
                  ['text', 'wrap', 'int', 'int', 'signed_decimal', 'decimal', 'decimal', 'decimal', 'decimal'])
    sheet.note(table.bottom + 1, 'Log loss difference positive = CE3n worse. Figures only, no status: one competition '
                                 'alone is too few matches to judge. Slopes: 1 is calibrated, below 1 too sharp.'
               if ce3n is not None else f'No CE3n figures: {why}.', SPAN)
    row = table.bottom + 3
    for competition in ('UCL', 'UEL'):
        name = f'{competition} live check'
        rows = [[name if k == 'Status' else f'{name}: {k}', v]
                for k, v in live_check_rows(ctx.research.get(f'{competition.lower()}_live_check'), competition)]
        table = facts(sheet, row, name, rows)
        assessed_rules(sheet, table.column_range('What it shows'))
        book.define(f'{competition.lower()}_live_check_status', sheet, table.top + 1, 2)
        row = table.bottom + 2
    return row


# --- model activity ----------------------------------------------------------------------------------------------

def assessed_rules(sheet: xb.Sheet, ref: str) -> None:
    """Red: reviews and rollback checks that fired, the competition warnings logged before 22 Dec 2026, failures; amber:
    stale fits, skipped refits and anything not assessed yet; green: releases, published refits, passed checks and checks
    that found nothing."""
    for text in ('ROLLBACK TRIGGERED', 'COMPETITION WARNING', 'FIRED', 'FAILED', 'MISSING'):
        sheet.highlight(ref, 'bad', 'contains_case', text)
    sheet.highlight(ref, 'warn', 'contains_case', 'STALE FIT WARNING STARTED')
    sheet.highlight(ref, 'warn', 'begins', 'ACTIVE')
    sheet.highlight(ref, 'warn', 'begins', 'SKIPPED')
    sheet.highlight(ref, 'warn', 'contains', NOT_ASSESSED)
    sheet.highlight(ref, 'good', 'begins', 'RELEASED')
    sheet.highlight(ref, 'good', 'begins', 'PUBLISHED')
    sheet.highlight(ref, 'good', 'begins', 'passed')
    sheet.highlight(ref, 'good', 'begins', 'none')


def activity_rows(events: Sequence[dict]) -> List[List[Any]]:
    """The log newest first (same instant: later in the file first): Outcome or status, Details, Date (EAT), Event,
    Model or list."""
    ordered = sorted(enumerate(events), key=lambda item: (item[1].get('recorded_at_utc') or '', item[0]), reverse=True)
    rows = []
    for _, e in ordered:
        when = xb.parse_utc(e.get('recorded_at_utc'))
        details = str(e.get('details') or '')
        if e.get('backfilled'):
            details = 'Backfilled from git history. ' + details
        rows.append([str(e.get('outcome') or ''), details, xb.excel_time(when) if when else 'not recorded',
                     str(e.get('event') or ''), str(e.get('model') or '')])
    return rows


def activity_section(book: xb.Book, sheet: xb.Sheet, ctx, row: int) -> int:
    table = block(sheet, row, 'Model activity, newest first: releases, refits, stale fits, rollback checks, switch '
                              'changes and master fallbacks',
                  ['Outcome or status', 'Details', 'Date (EAT)', 'Event', 'Model or list'], activity_rows(ctx.activity),
                  ['wrap', 'wrap', 'datetime_year', 'wrap', 'wrap'],
                  'No model activity recorded yet (model_activity/activity_log.jsonl is empty or missing).', filters=True)
    sheet.set_width(table.columns['Date (EAT)'], 22)
    for r in range(table.top + 1, table.bottom + 1):  # the narrow text columns may need more lines than the details
        lines = max(math.ceil(len(str(sheet.get(r, c) or '')) / (w - 3)) for c, w in ((1, WIDE), (4, FIGURE), (5, FIGURE)))
        sheet.heights[r] = max(sheet.heights.get(r, 15), 14 * lines + 4)
    assessed_rules(sheet, table.column_range('Outcome or status'))
    book.define('latest_activity', sheet, table.top + 1, 1)
    return table.bottom + 2


def latest_run_fits(root: Path) -> Tuple[Optional[datetime], Dict[str, Optional[dict]]]:
    """(when, per fit the stale state) from the latest archived forecast run (model_activity.stale_state)."""
    import model_activity as ma
    runs = archived_runs(root, 'predictions.csv')
    if not runs:
        return None, {'C6': None, 'CE3n': None}
    stamp, folder = runs[-1]
    return stamp, ma.stale_state(read_rows(folder / 'predictions.csv'))


def stale_summary(ctx) -> Tuple[str, str]:
    """(status, detail): ACTIVE, "none" only when the latest forecast run checked both fits, else not assessed."""
    import model_activity as ma
    stamp, fits = latest_run_fits(ctx.root)
    states, details = {}, []
    for fit in ('C6', 'CE3n'):
        state, logged = fits.get(fit), latest_activity(ctx.activity, f'stale:{fit}')
        if state is None:
            if logged and logged.get('outcome') == ma.STALE_STARTED:
                states[fit] = 'active'
                details.append(f"{fit}: stale since {xb.eat_text(logged.get('recorded_at_utc'))} (activity log)")
                continue
            states[fit] = 'not assessed'
            details.append(f'{fit}: {NOT_ASSESSED} (' + ('no archived forecast run yet' if stamp is None else
                           f'the latest forecast run, {xb.eat_text(stamp)}, has no forecast using the {fit} fit') + ')')
        elif state['stale']:
            states[fit] = 'active'
            details.append(f"{fit}: {state['stale_forecasts']} of {state['forecasts']} forecasts of the run of "
                           f"{xb.eat_text(stamp)} used the window from {state['origin']}; the window for that day opened "
                           f"{state['expected_origin']}")
        else:
            states[fit] = 'none'
            details.append(f"{fit}: none ({state['forecasts']} forecasts of the run of {xb.eat_text(stamp)} used the "
                           f"current window from {state['origin']})")
    active = [f for f, s in states.items() if s == 'active']
    if active:
        status = 'ACTIVE: ' + ', '.join(active)
    elif all(s == 'none' for s in states.values()):
        status = 'none'
    elif all(s == 'not assessed' for s in states.values()):
        status = NOT_ASSESSED
    else:
        status = ' · '.join(f"{f} {'none' if s == 'none' else NOT_ASSESSED}" for f, s in states.items())
    return status, '; '.join(details)


def assessed_status(status: str) -> str:
    """A release status, with "monitoring data not available yet" shown as not assessed yet (same reason)."""
    if NOT_AVAILABLE in status:
        return NOT_ASSESSED + status.split(NOT_AVAILABLE, 1)[1]
    if status.startswith('Release status unknown'):
        return not_assessed(status)
    return status


def activity_summary(ctx) -> List[List[str]]:
    """The model-activity summary rows. "none" only where a completed check found nothing; "not assessed yet",
    with the reason, where nothing has checked it."""
    import model_activity as ma
    events = ctx.activity
    rows = []
    for fit, label in (('C6', 'Last C6 refit (research v5 live fit)'),
                       ('CE3n', 'Last CE3n refit (research v6 live fit)')):
        item = latest_activity(events, f'refit:{fit}')
        rows.append([label, str(item.get('outcome')) if item else
                     not_assessed(f'no {fit} refit in the activity log'),
                     f"{xb.eat_text(item.get('recorded_at_utc'))}: {item.get('details')}" if item else
                     'The refit workflow logs fit days only (published, skipped or failed); none is logged yet.'])
    rows.append(['Stale-fit warning', *stale_summary(ctx)])
    if live_list(ctx.root) != 'previous':
        item = latest_activity(events, 'rollback:master')
        rows.append(['New master rollback status',
                     assessed_status(master_status(ctx.root, ctx.tracking.get('master_rollback') or {})),
                     f"Last rollback check logged {xb.eat_text(item.get('recorded_at_utc'))}: {item.get('outcome')}."
                     if item else 'No rollback check logged yet.'])
    for label, key in (('Research v5 (domestic leagues)', 'v5'), ('Research v6 (CE3n, UCL and UEL)', 'v6')):
        rows.append([label, assessed_status(release_status(ctx.root, key)),
                     'Its one review is on the Reviews sheet; nothing is judged before then.'])
    for competition in ('UCL', 'UEL'):
        rows.append([f'{competition} live check (research v6)',
                     live_check_state(ctx.research.get(f'{competition.lower()}_live_check'), competition),
                     f'Runs with {competition} fixtures are checked until one passes, and the newest one.'])
    import price_edge_cagey_shortlist as v28
    state = ma.switch_state(config_path('master'), config_path('v6'), v28.CONFIG)
    rows.append(['Switch settings', ma.switch_settings_text(state),
                 'master_shortlist_config.json live; research_config.json live.domestic and live.european; '
                 'cagey_correction_config.json cagey_correction_live (read when the workbook is built).'])
    change = latest_activity(events, 'switches')
    rows.append(['Last switch change', xb.eat_text(change.get('recorded_at_utc')) if change else
                 not_assessed('no switch state in the activity log'),
                 f"{change.get('outcome')}: {change.get('details')}" if change else
                 'Run python model_activity.py backfill to record the releases\' switch changes.'])
    return rows


# --- the sheet ---------------------------------------------------------------------------------------------------

def health(sheet: xb.Sheet, ctx, row: int) -> int:
    rows, warnings = data_health(ctx)
    table = facts(sheet, row, 'Data health', [[item, status_line(str(value), detail)] for item, value, detail in rows])
    ref = table.column_range('What it shows')
    sheet.highlight(ref, 'bad', 'contains', 'keys exhausted')
    sheet.highlight(ref, 'warn', 'contains', 'older than')
    sheet.highlight(ref, 'warn', 'contains_case', 'WARNINGS')
    table = facts(sheet, table.bottom + 2, 'Warnings', warnings)
    training = []
    for league, info in sorted((ctx.health.get('training') or {}).items()):
        state = (info.get('current_source_health') or info.get('forecast_training_health') or {}).get('status')
        matches = xb.number(info.get('training_matches'))
        training.append([league, str(state).replace('_', ' ').lower() if state else 'not recorded',
                         value_or(info.get('training_end'), 'not recorded'),
                         value_or(info.get('days_since_latest_result'), 'not recorded'),
                         'not recorded' if matches is None else int(matches)])
    table = block(sheet, table.bottom + 2, 'Training data freshness',
                  ['League', 'Source status', 'Latest result', 'Days since result', 'Training matches'], training,
                  ['text', 'wrap', 'text', 'int', 'int'], 'no health report yet')
    sheet.highlight(table.column_range('Source status'), 'warn', 'contains', 'stale')
    sheet.highlight(table.column_range('Source status'), 'bad', 'contains', 'unavailable')
    return table.bottom + 2


def technical_sheet(book: xb.Book, ctx) -> xb.Sheet:
    sheet = book.sheet('Technical', xb.MUTED)
    sheet.title('Technical: calibration, closing prices, model monitoring, data health and model activity',
                f'Updated {ctx.updated}. For checking the machinery, not for reading results. Times are {xb.EAT_LABEL}. '
                'Nothing here switches anything automatically.', span=SPAN)
    row = calibration(sheet, ctx, 4)
    row = closing_value(sheet, ctx, row)
    row = monitoring(book, sheet, ctx, row)
    row = health(sheet, ctx, row)
    table = facts(sheet, row, 'Model activity summary',
                  [[item, status_line(status, detail)] for item, status, detail in activity_summary(ctx)])
    assessed_rules(sheet, table.column_range('What it shows'))
    items = {sheet.get(r, 1): r for r in range(table.top + 1, table.bottom + 1)}
    for name, label in (('last_c6_refit', 'Last C6 refit (research v5 live fit)'),
                        ('last_ce3n_refit', 'Last CE3n refit (research v6 live fit)'),
                        ('stale_fit_warning', 'Stale-fit warning'),
                        ('ucl_live_check', 'UCL live check (research v6)'),
                        ('uel_live_check', 'UEL live check (research v6)'), ('switch_settings', 'Switch settings'),
                        ('last_switch_change', 'Last switch change')):
        book.define(name, sheet, items[label], 2)
    row = activity_section(book, sheet, ctx, table.bottom + 2)
    sheet.link(row, 1, '← Dashboard', 'Dashboard')
    sheet.freeze = (2, 1)
    return sheet
