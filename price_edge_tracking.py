"""Forward tracking for production policy v27 (AH price edge vs Pinnacle).

1. Grades every frozen v27 pick by closing line value against Pinnacle's
   near-kickoff price on the same AH line (the closing-odds workflow already
   collects it): clv = entry odds x Pinnacle fair close win-share - 1, with
   the margin removed by the power method through clv_report.fair_closing_prices,
   the same fair close as the dashboard's headline CLV (one method since 19 Nov 2026).
   Splits: bookmaker, odds band, reference type, favourite/underdog side and
   each narrow-margin tag (balanced, low_total, high_draw, even_odds, any tag, no tag).
2. Records every TAGGED candidate, picked or rejected, with the offered price
   vs fair at capture and the final result, so the narrow-margin hypothesis
   is measured forward even when no pick is made.

A STOP REVIEW flag is raised when at least 100 graded picks have mean CLV
below zero. v26 and older history is untouched. Evidence only: nothing here
changes forecasts, selection or stakes.

v28 adds the cagey tier (its own frozen list, cagey_tier_shortlist.csv) and
the cagey correction. Both tiers are graded by CLV and realised profit, split
by tier, policy, bookmaker, reference type (a, b, c, c-cagey), corrected
cagey-score quintile, each tag and "qualified only because of correction".
  * CAGEY REVIEW: >= 50 graded correction-only value picks with mean CLV < 0;
  * CAGEY TIER REVIEW: >= 50 graded cagey-tier picks whose realised ROI 95%
    interval is entirely below 0.
Each flag recommends switching its feature off; it never switches anything off.

Correction monitoring (v28) grades, per fixture, the first eligible pre-kickoff
record of the correction this run computed (cagey_correction_monitoring.csv):
2+/3+ margin rates by fixed quintile, corrected vs uncorrected log loss with a
paired gain, and returns at both fair prices (a calibration diagnostic, not
bookmaker ROI). CORRECTION REVIEW: >= 200 graded fixtures whose paired 2+
log-loss gain interval is entirely below 0; it recommends review only.
"""
from __future__ import annotations

import math
from datetime import timedelta
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

import research_no_loss_review
import research_rule_review

from closing_odds import COVERAGE_ALARM, close_coverage

from price_edge_shortlist import POLICY, TAGS
from price_edge_cagey_shortlist import (POLICY as CAGEY_POLICY, MONITOR_FILE, MONITOR_LINES, MONITOR_VERSION,
                                        BOOK_COLUMNS, usable_quote)
import narrow_margin as nm
POLICIES = (POLICY, CAGEY_POLICY)  # v27 and v28 value-tier picks are graded together, split by policy.
from price_edge_cagey_shortlist import (TIER_FILE, TIER_RULE_VALUE, TIER_RULE_NARROW, PRICE_VALUE,
                                        PRICE_BELOW_FAIR, OVER_1_5)
CAGEY_REVIEW_MIN_PICKS = 50
CAGEY_TIER_REVIEW_MIN_PICKS = 50
# Totals-line fallback (switched on by Paul, 30 Nov 2026; docs/plan.md Phase 3c): graded picks whose market fit used
# Pinnacle's main totals line (fit_totals_line other than 2.5) are reported apart from the rest. Intervals (whole
# kickoff weeks resampled) once FALLBACK_INTERVAL_MIN_PICKS picks over FALLBACK_INTERVAL_MIN_WEEKS weeks are graded;
# reviewed at FALLBACK_REVIEW_MIN_PICKS. Reporting only: switching it off is Paul's decision.
FALLBACK_REVIEW_MIN_PICKS = 50
FALLBACK_INTERVAL_MIN_PICKS = 20
FALLBACK_INTERVAL_MIN_WEEKS = 3
TOTALS_FALLBACK_REVIEW = 'TOTALS FALLBACK REVIEW'

VERSION = 'price-edge-v27-tracking-v1'
FILE = 'price_edge_tagged_candidates.csv'
OUTPUT_DIR = Path('performance') / 'price_edge_v27'
STOP_REVIEW_MIN_PICKS = 100
MIN_LEAD_MINUTES = 20
COLUMNS = ['list_version', 'generated_at_utc', 'league', 'home_team', 'away_team', 'kickoff_utc', 'fixture_id',
           'market', 'market_to_bet', 'handicap_side', 'handicap_line', 'side_role', 'bookmaker',
           'offered_decimal_odds', 'fair_probability', 'fair_odds', 'reference_type', 'edge', 'decision',
           'rejection_reasons', 'tagged_probe', *TAGS, 'pinnacle_draw_probability', 'pinnacle_over_2_5_probability',
           'cagey_score', 'cagey_fit']
EQUIVALENT = {'Home win': ('home', -0.5), 'Away win': ('away', -0.5),
              'Double Chance 1X': ('home', 0.5), 'Double Chance X2': ('away', 0.5)}
SPLITS = ('bookmaker', 'odds_band', 'reference_type', 'side_role', 'balanced', 'low_total', 'high_draw', 'even_odds', 'tagged',
          'cagey_quintile', 'value_market_group')
TIER_SPLITS = ('tier', 'policy', 'bookmaker', 'reference_type', 'corrected_cagey_quintile', 'balanced', 'low_total',
               'high_draw', 'even_odds', 'qualified_only_by_correction', 'cagey_tier_rule', 'price_flag')
QUINTILES = ('Q1 cagiest', 'Q2', 'Q3', 'Q4', 'Q5 most open')


def cagey_quintiles(scores) -> pd.Series:
    """Quintile of the cagey score within the graded set (Q1 = lowest P(2+ margin)); n/a when unavailable."""
    values = pd.to_numeric(pd.Series(scores), errors='coerce')
    out = pd.Series('n/a', index=values.index, dtype=object)
    known = values.dropna()
    if known.nunique() >= len(QUINTILES):
        out[known.index] = pd.qcut(known.rank(method='first'), len(QUINTILES), labels=QUINTILES).astype(str)
    return out


# ---------------------------------------------------------------------------
# Tagged-candidate sidecar
# ---------------------------------------------------------------------------

def write_list(decisions: pd.DataFrame, raw: Path, generated) -> List[dict]:
    """Every tagged candidate of this run (picked, rejected or probe), bound to its generation instant."""
    from performance_tracking import write_csv
    rows = []
    if len(decisions) and 'any_tag' in decisions:
        tagged = decisions.loc[decisions.any_tag.fillna(False).astype(bool)]
        rows = (tagged.reindex(columns=COLUMNS).assign(list_version=VERSION, generated_at_utc=generated)
                .astype(object).where(lambda f: f.notna(), None).to_dict('records'))
    write_csv(Path(raw) / FILE, rows, COLUMNS)
    return rows


def capture_file(raw: Path, generated) -> Optional[Path]:
    """Archive only a list bound to this exact generation instant."""
    from performance_tracking import read_csv, utc
    path = Path(raw) / FILE
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('list_version') != VERSION or utc(r.get('generated_at_utc')) != utc(generated) for r in rows):
        return None
    return path


def capture_tier_file(raw: Path, generated) -> Optional[Path]:
    """Archive the cagey-tier list only when it belongs to this exact v28 generation."""
    from performance_tracking import read_csv, utc
    path = Path(raw) / TIER_FILE
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('selection_policy_version') != CAGEY_POLICY or utc(r.get('evaluated_at_utc')) != utc(generated)
           for r in rows):
        return None
    return path


def capture_master_file(raw: Path, generated) -> Optional[Path]:
    """Archive the master shortlist only when it belongs to this exact v28 generation."""
    from performance_tracking import read_csv, utc
    from master_shortlist import FILE as MASTER_FILE
    path = Path(raw) / MASTER_FILE
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('selection_policy_version') != CAGEY_POLICY or utc(r.get('evaluated_at_utc')) != utc(generated)
           for r in rows):
        return None
    return path


def capture_old_master_file(raw: Path, generated) -> Optional[Path]:
    """Archive the old master (shadow since the release) only when it belongs to this exact v28 generation."""
    from performance_tracking import read_csv, utc
    from master_shortlist import OLD_FILE
    path = Path(raw) / OLD_FILE
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('selection_policy_version') != CAGEY_POLICY or utc(r.get('evaluated_at_utc')) != utc(generated)
           for r in rows):
        return None
    return path


def capture_new_master_file(raw: Path, generated) -> Optional[Path]:
    """Archive the new master (shadow) only when every row belongs to this exact v28 generation and the rule."""
    from performance_tracking import read_csv, utc
    import master_reconciliation as mr
    path = Path(raw) / mr.load_config()['file']
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('selection_policy_version') != CAGEY_POLICY or utc(r.get('evaluated_at_utc')) != utc(generated)
           or r.get('new_master_version') != mr.VERSION for r in rows):
        return None
    return path


def capture_strong_master_file(raw: Path, generated) -> Optional[Path]:
    """Archive the strong-team master (shadow) only when every row belongs to this exact v28 generation and rule."""
    from performance_tracking import read_csv, utc
    import master_strong as ms
    path = Path(raw) / ms.load_config()['file']
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('selection_policy_version') != CAGEY_POLICY or utc(r.get('evaluated_at_utc')) != utc(generated)
           or r.get('strong_master_version') != ms.VERSION for r in rows):
        return None
    return path


def latest_per_fixture(rows: List[dict]) -> List[dict]:
    """The pick of the newest generation per fixture; within one generation the first capture.

    A late upload of an older forecast never replaces a newer one: generation decides which pick
    counts, capture time (already applied in archived_tier_rows) enforces the pre-kickoff cutoff.
    `rows` come oldest capture first, so a re-upload of the same generation never moves the pick.
    """
    from performance_tracking import fixture_key, utc
    frozen = {}
    for row in rows:
        key = fixture_key(row)
        if key not in frozen or utc(row['snapshot_generated_utc']) > utc(frozen[key]['snapshot_generated_utc']):
            frozen[key] = row
    return list(frozen.values())


def new_master_versions() -> tuple:
    """Versions that count as the new master rule: the rule in shadow (master_shortlist_new.csv), the same rule
    released as the live master (master_shortlist.csv since 14 Nov 2026) and, since 28 Nov 2026, the same rule live
    alone (live "previous"), so its graded history continues; since 7 Dec 2026 also the same rule with the market ratio
    (VERSION_RATIO_LIVE: the live master's history continues, and the ratio's rollback rule compares only its own
    runs). A rule change restarts the comparison."""
    import master_reconciliation as mr
    from master_shortlist import VERSION_NEW_LIVE, VERSION_PREVIOUS_LIVE, VERSION_RATIO_LIVE
    return (mr.VERSION, VERSION_NEW_LIVE, VERSION_PREVIOUS_LIVE, VERSION_RATIO_LIVE)


def _new_master_rows(root: Path, archive) -> List[dict]:
    """Every archived pre-kickoff new-master row under the current rule, from its shadow file (before the release, or
    after a rollback) and from the live master file (since the release), oldest capture first. Shadow rows name their
    overlap columns after the then-live master (in_live_master, ...), which was the old master logic; they are read
    under the live file's names (in_old_master, ...), so both eras line up in one graded file."""
    import master_reconciliation as mr
    from master_shortlist import FILE as MASTER_FILE, LIVE_RENAMES
    versions = new_master_versions()
    rows = archived_tier_rows(root, archive, mr.load_config()['file']) + archived_tier_rows(root, archive, MASTER_FILE)
    rows = [{LIVE_RENAMES.get(k, k): v for k, v in r.items()} for r in rows if r.get('new_master_version') in versions]
    return sorted(rows, key=lambda r: str(r.get('snapshot_captured_utc') or ''))


def frozen_old_master_picks(root: Path, archive) -> List[dict]:
    """Latest-generation pre-kickoff archived pick per fixture of the old master logic: master_shortlist.csv before
    the release (old-master rows only), master_shortlist_old.csv (its shadow) since."""
    from master_shortlist import FILE as MASTER_FILE, OLD_FILE, is_new_schema
    rows = [r for r in archived_tier_rows(root, archive, MASTER_FILE) if not is_new_schema(r)]
    rows += archived_tier_rows(root, archive, OLD_FILE)
    return latest_per_fixture(sorted(rows, key=lambda r: str(r.get('snapshot_captured_utc') or '')))


frozen_master_picks = frozen_old_master_picks  # the pre-release name (the old master was the live master then)


def frozen_new_master_picks(root: Path, archive) -> List[dict]:
    """Latest-generation pre-kickoff archived new-master pick per fixture, graded exactly as the old master's: the
    archived file lists every nominated offer, so only its ranked picks (SHORTLISTED) are picks. Only picks made
    under the current rule (shadow or released) count, so a rule change restarts the comparison."""
    return latest_per_fixture([r for r in _new_master_rows(root, archive)
                               if r.get('new_master_decision') == 'SHORTLISTED'])


def frozen_lucky_picks(root: Path, archive) -> List[dict]:
    """Lucky_Picks (Paul, 7 Dec 2026; display only) of every archived run since they were released
    (lucky_picks_config.json graded_from_utc): drawn again from the run's archived master_shortlist.csv with the run's
    own seed (lucky_picks.draw: the same six the run wrote, which the reports check confirms on every run), then
    graded exactly as the master: pre-kickoff captures only, the newest generation's pick per fixture."""
    import lucky_picks
    from master_shortlist import FILE as MASTER_FILE
    from performance_tracking import utc
    config = lucky_picks.load_config()
    start = utc(config['graded_from_utc'])
    rows = []
    for meta, _, _ in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        path = Path(root) / 'performance' / 'snapshots' / meta['git_commit_sha'][:16] / MASTER_FILE
        if MASTER_FILE not in meta.get('sha256', {}) or not path.exists():
            continue
        captured, generated = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
        if generated is None or generated < start:
            continue
        drawn = lucky_picks.draw(pd.read_csv(path, low_memory=False), meta['generated_at_utc'], config)
        for row in drawn.astype(object).where(drawn.notna(), None).to_dict('records'):
            kick = utc(row.get('kickoff_utc'))
            if kick is None or max(captured, generated) > kick - timedelta(minutes=MIN_LEAD_MINUTES):
                continue
            rows.append({**row, 'snapshot_commit': meta['git_commit_sha'],
                         'snapshot_captured_utc': meta['captured_at_utc'],
                         'snapshot_generated_utc': meta['generated_at_utc']})
    return latest_per_fixture(rows)


NO_LOSS_STATUSES, WIN_STATUSES = ('WON', 'HALF_WON', 'REFUNDED'), ('WON', 'HALF_WON')


def lucky_figures(frame: pd.DataFrame) -> dict:
    """Settled picks' no-loss rate, win rate and flat-stake return per bet at the offered Pinnacle price, and CLV."""
    settled = frame
    if len(frame):
        settled = frame.loc[pd.to_numeric(frame.get('unit_profit', pd.Series(dtype=float)), errors='coerce').notna()]
    status = settled['result_status'] if len(settled) else pd.Series(dtype=str)
    return {'picks': int(len(frame)), 'settled': int(len(settled)),
            'no_loss_rate': float(status.isin(NO_LOSS_STATUSES).mean()) if len(settled) else None,
            'win_rate': float(status.isin(WIN_STATUSES).mean()) if len(settled) else None,
            'profit': summarize(settled['unit_profit'] if len(settled) else []),
            'clv': summarize(frame['clv'] if len(frame) and 'clv' in frame else [])}


def lucky_summary(lucky: pd.DataFrame, master: pd.DataFrame) -> dict:
    """Lucky_Picks beside the master over the same runs (master picks from runs since graded_from_utc)."""
    import lucky_picks
    from performance_tracking import utc
    start = utc(lucky_picks.load_config()['graded_from_utc'])
    same = master.iloc[0:0]
    if len(master) and 'snapshot_generated_utc' in master:
        same = master.loc[[utc(v) is not None and utc(v) >= start for v in master.snapshot_generated_utc]]
    return {'version': lucky_picks.VERSION, 'graded_from_utc': start.isoformat(),
            'lucky_picks': lucky_figures(lucky), 'master_same_runs': lucky_figures(same),
            'by_group': {g: lucky_figures(lucky.loc[lucky.lucky_group.eq(g)] if len(lucky) else lucky)
                         for g in lucky_picks.GROUPS}}


def lucky_report(summary: dict) -> List[str]:
    info = summary.get('lucky_picks')
    if not info:
        return []
    rate = lambda v: '—' if v is None else f'{100 * v:.1f}%'
    lines = ['## Lucky_Picks (display only)', '',
             f"Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; "
             f"{info['version']}), graded as the master, from runs since {info['graded_from_utc'][:10]}. Display "
             'only: the master is unchanged.', '',
             '| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |',
             '|---|---|---|---|---|---|']
    for name, key in (('Lucky_Picks', 'lucky_picks'), ('master, same runs', 'master_same_runs')):
        m = info[key]
        lines.append(f"| {name} | {m['settled']} | {rate(m['no_loss_rate'])} | {rate(m['win_rate'])} | "
                     f"{_fmt(m['profit'])} | {_fmt(m['clv'])} |")
    return lines + ['']


# The market ratio's release (Paul, 7 Dec 2026; master_shortlist_config.json ratio_release): no shadow list runs, so
# the weekly review replays the previous master with the ratio off from each ratio run's frozen inputs.
RATIO_ROLLBACK_MEASURES = (('flat_stake_return_per_bet', 'flat-stake return per bet'),
                           ('no_loss_rate', 'no-loss rate'))


def ratio_master_picks(master: pd.DataFrame) -> pd.DataFrame:
    """The graded live master's picks made under the market ratio (VERSION_RATIO_LIVE)."""
    from master_shortlist import VERSION_RATIO_LIVE
    if not len(master) or 'new_master_version' not in master:
        return master.iloc[0:0]
    return master.loc[master['new_master_version'].eq(VERSION_RATIO_LIVE)]


def frozen_ratio_baseline_picks(root: Path, archive) -> tuple:
    """(picks, runs): today's previous master with the ratio off (master-new-fill-rule-v4), replayed from the same
    frozen inputs as every archived run whose live master was the ratio master: the run's recorded decision rows
    (raw/shortlist_history, the file its manifest records), its frozen predictions, cagey settings and totals-line
    switch, at its own clock (master_shortlist.previous_live with no ratio, as the run would have written it with
    market_ratio "off"). Graded exactly as the master: pre-kickoff captures only, the newest generation's pick per
    fixture. `runs` counts the runs replayed and those without their frozen inputs (not replayed, reported)."""
    import decision_history
    import io
    import json
    import master_shortlist as ms
    import warnings
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    from performance_tracking import utc
    root = Path(root)
    history = root / 'raw' / decision_history.FOLDER
    rows, runs = [], {'ratio_runs': 0, 'replayed': 0, 'missing_inputs': 0, 'missing_snapshots': []}
    for meta, _, _ in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        directory = root / 'performance' / 'snapshots' / meta['git_commit_sha'][:16]
        try:
            summary = json.loads((directory / 'selection_summary.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if (summary.get('master_shortlist') or {}).get('version') != ms.VERSION_RATIO_LIVE:
            continue
        runs['ratio_runs'] += 1
        path = decision_history.recorded_for_run(history, directory / 'run_manifest.json',
                                                 summary.get('generated_at_utc'))
        if path is None or not (directory / 'predictions.csv').exists():
            runs['missing_inputs'] += 1
            runs['missing_snapshots'].append(directory.name)
            continue
        decisions = pd.read_csv(io.BytesIO(decision_history.read_bytes(path)), low_memory=False)
        predictions = pd.read_csv(directory / 'predictions.csv', low_memory=False)
        with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
            warnings.simplefilter('ignore')
            frame, _ = ms.previous_live(decisions, summary.get('generated_at_utc'), predictions,
                                        summary.get('cagey_model_version'), ms.cagey_settings(summary), None, None)
        runs['replayed'] += 1
        captured, generated = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
        chosen = frame.loc[frame['new_master_decision'].eq('SHORTLISTED')]
        for row in chosen.astype(object).where(chosen.notna(), None).to_dict('records'):
            kick = utc(row.get('kickoff_utc'))
            if kick is None or max(captured, generated) > kick - timedelta(minutes=MIN_LEAD_MINUTES):
                continue
            rows.append({**row, 'snapshot_commit': meta['git_commit_sha'],
                         'snapshot_captured_utc': meta['captured_at_utc'],
                         'snapshot_generated_utc': meta['generated_at_utc']})
    return latest_per_fixture(rows), runs


def _week_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Settled picks with their kickoff week, flat-stake return and no-loss outcome."""
    from performance_tracking import utc
    if not len(frame) or 'unit_profit' not in frame:
        return pd.DataFrame(columns=['_week', 'flat_stake_return_per_bet', 'no_loss_rate', 'offered_decimal_odds'])
    profit = pd.to_numeric(frame['unit_profit'], errors='coerce')
    settled = frame.loc[profit.notna()].copy()
    stamps = [utc(k) for k in settled['kickoff_utc']]
    settled['_week'] = [f'{s.isocalendar().year}-W{s.isocalendar().week:02d}' if s else None for s in stamps]
    settled['flat_stake_return_per_bet'] = profit.loc[settled.index].astype(float)
    settled['no_loss_rate'] = settled['result_status'].isin(NO_LOSS_STATUSES).astype(float)
    return settled


def ratio_rollback(ratio: pd.DataFrame, baseline: pd.DataFrame, runs: Optional[dict] = None,
                   switch: Optional[str] = None) -> dict:
    """The market ratio's rollback rule (master_shortlist_config.json ratio_release.rollback): after at least 150
    graded matches over at least 3 calendar weeks on each list, ratio minus previous master (replayed with the ratio
    off), flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks
    for both lists; the live comparison's samples and seed), 95% intervals. Either interval entirely below zero:
    ROLLBACK TRIGGERED. It only reports: nothing switches automatically."""
    import master_reconciliation as mr
    from master_shortlist import load_config, RATIO_ON
    config = load_config()
    rule = config['ratio_release']['rollback']
    sampling = mr.load_config()['live_comparison']
    switch = switch if switch is not None else config.get('market_ratio')
    lists = {'ratio': _week_frame(ratio), 'previous': _week_frame(baseline)}
    context = {name: {'graded_matches': int(len(f)), 'weeks': int(f['_week'].nunique()),
                      **({'flat_stake_return_per_bet': float(f['flat_stake_return_per_bet'].mean()),
                          'no_loss_rate': float(f['no_loss_rate'].mean()),
                          'average_price': float(pd.to_numeric(f['offered_decimal_odds'], errors='coerce').mean())}
                         if len(f) else {})}
               for name, f in lists.items()}
    out = {'rule': rule['rule'], 'min_graded_matches': rule['min_graded_matches'], 'min_weeks': rule['min_weeks'],
           'market_ratio': switch, 'ratio_master': context['ratio'], 'previous_master_replayed': context['previous'],
           'runs': dict(runs or {}), 'measures': {}, 'triggered': False}
    if switch != RATIO_ON:
        out.update(status='RATIO OFF', message='The market ratio is off (master_shortlist_config.json market_ratio '
                                               '"off"); the rollback rule does not apply.')
        return out
    ready = all(c['graded_matches'] >= rule['min_graded_matches'] and c['weeks'] >= rule['min_weeks']
                for c in context.values())
    if not ready:
        out.update(status='WAITING', message=f"Not triggered: waiting for at least {rule['min_graded_matches']} "
                                             f"graded matches over at least {rule['min_weeks']} weeks on each list.")
        return out
    weeks = sorted(set(lists['ratio']['_week']) | set(lists['previous']['_week']))
    draws = np.random.default_rng(sampling['seed']).integers(0, len(weeks),
                                                             size=(sampling['bootstrap_samples'], len(weeks)))
    below = []
    for key, name in RATIO_ROLLBACK_MEASURES:
        tables = {k: f.groupby('_week')[key].agg(['sum', 'count']).reindex(weeks, fill_value=0)
                  for k, f in lists.items()}
        with np.errstate(invalid='ignore', divide='ignore'):
            sample = (tables['ratio']['sum'].to_numpy()[draws].sum(1)
                      / tables['ratio']['count'].to_numpy()[draws].sum(1)
                      - tables['previous']['sum'].to_numpy()[draws].sum(1)
                      / tables['previous']['count'].to_numpy()[draws].sum(1))
        sample = sample[np.isfinite(sample)]
        lo, hi = (float(v) for v in np.quantile(sample, [.025, .975]))
        difference = float(lists['ratio'][key].mean() - lists['previous'][key].mean())
        out['measures'][key] = {'difference': difference, 'interval_95': [lo, hi], 'below_zero': hi < 0}
        if hi < 0:
            below.append(f'{name} {difference:+.2%} (95% interval {lo:+.2%} to {hi:+.2%})')
    out['weeks_resampled'] = len(weeks)
    if below:
        out.update(status=ROLLBACK_TRIGGERED, triggered=True,
                   message=f"{ROLLBACK_TRIGGERED}: ratio master minus previous master (replayed with the ratio off), "
                           f"{'; '.join(below)}, entirely below zero ({context['ratio']['graded_matches']} and "
                           f"{context['previous']['graded_matches']} graded matches, {len(weeks)} weeks resampled). "
                           'Nothing has been switched: Paul decides; rolling back is setting market_ratio to "off" in '
                           'master_shortlist_config.json.')
    else:
        parts = []
        for key, name in RATIO_ROLLBACK_MEASURES:
            m = out['measures'][key]
            parts.append(f"{name} {m['difference']:+.2%} (95% interval {m['interval_95'][0]:+.2%} to "
                         f"{m['interval_95'][1]:+.2%})")
        text = '; '.join(parts)
        out.update(status='NOT TRIGGERED', message=f'Not triggered: ratio minus previous {text}; neither interval '
                                                   'entirely below zero.')
    return out


def ratio_by_group(ratio: pd.DataFrame) -> dict:
    """The ratio master's graded picks by its groups (10 Asian handicap / 5 others), context only."""
    import master_reconciliation as mr
    if not len(ratio):
        return {}
    groups = [mr.ratio_group(row) for row in ratio.to_dict('records')]
    return {g: lucky_figures(ratio.loc[[x == g for x in groups]]) for g in mr.RATIO_GROUPS}


def ratio_report(summary: dict) -> List[str]:
    """The market ratio's section: its rollback rule's status and the two lists side by side."""
    info = summary.get('ratio_rollback')
    if not info:
        return []
    rate = lambda c, k: f'{100 * c[k]:.1f}%' if k in c else 'n/a'
    ret = lambda c: f"{c['flat_stake_return_per_bet']:+.2%}" if 'flat_stake_return_per_bet' in c else 'n/a'
    runs = info.get('runs') or {}
    lines = ['## Market ratio (live since 7 Dec 2026): rollback check', '',
             "The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap "
             "and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow "
             "list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs "
             f"({runs.get('replayed', 0)} of {runs.get('ratio_runs', 0)} runs replayed"
             + (f"; {runs['missing_inputs']} without their recorded decision rows or predictions, not replayed"
                if runs.get('missing_inputs') else '') + ').', '',
             f"Rollback rule (Paul, 7 Dec 2026): {info['rule']}", '',
             f"**Rollback status: {info['status']}.** {info['message']}", '',
             '| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |',
             '|---|---|---|---|---|---|']
    for name, key in (('ratio master (live)', 'ratio_master'),
                      ('previous master (replayed, ratio off)', 'previous_master_replayed')):
        c = info[key]
        lines.append(f"| {name} | {c['graded_matches']} | {c['weeks']} | {ret(c)} | {rate(c, 'no_loss_rate')} | "
                     + (f"{c['average_price']:.2f} |" if 'average_price' in c else 'n/a |'))
    if info.get('measures'):
        lines += ['', '| ratio minus previous | difference | 95% interval |', '|---|---|---|']
        for key, name in RATIO_ROLLBACK_MEASURES:
            m = info['measures'][key]
            lines.append(f"| {name} | {m['difference']:+.2%} | {m['interval_95'][0]:+.2%} to "
                         f"{m['interval_95'][1]:+.2%} |")
    groups = summary.get('ratio_by_group') or {}
    if groups:
        rate2 = lambda v: '—' if v is None else f'{100 * v:.1f}%'
        lines += ['', 'Ratio master by group (context only; the rule never reads it):', '',
                  '| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |',
                  '|---|---|---|---|---|']
        lines += [f"| {g} | {m['settled']} | {rate2(m['no_loss_rate'])} | {rate2(m['win_rate'])} | "
                  f"{_fmt(m['profit'])} |" for g, m in groups.items()]
    return lines + ['']


def frozen_strong_master_picks(root: Path, archive) -> List[dict]:
    """Latest-generation pre-kickoff archived strong-master pick per fixture (master_shortlist_strong.csv, shadow),
    graded exactly as the other master lists; only picks made under the current rule count."""
    import master_strong as ms
    from master_shortlist import FILE as MASTER_FILE
    # Its shadow file (live "new"), and master_shortlist.csv itself since the strong release (live "strong").
    rows = archived_tier_rows(root, archive, ms.load_config()['file']) + archived_tier_rows(root, archive, MASTER_FILE)
    rows = [r for r in rows if r.get('strong_master_version') == ms.VERSION and r.get('strong_decision') == 'SHORTLISTED']
    return latest_per_fixture(sorted(rows, key=lambda r: str(r.get('snapshot_captured_utc') or '')))


def frozen_strong_gate_left_out(root: Path, archive) -> List[dict]:
    """The offers the strong master's research gate (since master-strong-team-v3) left out, and nothing else did:
    latest generation per fixture and offer (market, side, line), pre-kickoff, under the current rule. The
    comparison group of the gate's review (master_strong_config.json research_gate review)."""
    import master_strong as ms
    from master_shortlist import FILE as MASTER_FILE
    from performance_tracking import fixture_key, utc
    rows = archived_tier_rows(root, archive, MASTER_FILE)
    rows = [r for r in rows if r.get('strong_master_version') == ms.VERSION
            and str(r.get('strong_reason') or '').startswith('research gate: ')]
    frozen = {}
    for row in sorted(rows, key=lambda r: str(r.get('snapshot_captured_utc') or '')):
        key = (fixture_key(row), row.get('market'), row.get('handicap_side'), str(row.get('handicap_line')))
        if key not in frozen or utc(row['snapshot_generated_utc']) > utc(frozen[key]['snapshot_generated_utc']):
            frozen[key] = row
    return list(frozen.values())


NO_LOSS_STATUSES = ('WON', 'HALF_WON', 'REFUNDED')


def no_loss_gap(frame: pd.DataFrame) -> dict:
    """Graded rows: observed no-loss rate (won, half won or refunded), the mean market no-loss chance they were
    ranked by (ranking_no_loss_probability) and the difference, in points."""
    empty = {'n': 0, 'observed_no_loss': None, 'market_no_loss': None, 'difference_points': None}
    if not len(frame) or 'result_status' not in frame or 'ranking_no_loss_probability' not in frame:
        return empty
    market = pd.to_numeric(frame['ranking_no_loss_probability'], errors='coerce')
    graded = frame.loc[frame.result_status.notna() & market.notna()]
    if not len(graded):
        return empty
    observed = float(graded.result_status.isin(NO_LOSS_STATUSES).mean())
    expected = float(market.loc[graded.index].mean())
    return {'n': int(len(graded)), 'observed_no_loss': observed, 'market_no_loss': expected,
            'difference_points': 100 * (observed - expected)}


def research_gate_review(strong: pd.DataFrame, left_out: Optional[pd.DataFrame], config: Mapping) -> Optional[dict]:
    """The research gate's review (since master-strong-team-v3; R3 extended to every pick): once
    review_after_graded_picks strong-master picks are graded, graded picks against the offers left out only by the
    gate, each as observed minus market no-loss. Reporting only: Paul keeps or drops the gate."""
    gate = config.get('research_gate')
    if not gate:
        return None
    need = int(gate['review_after_graded_picks'])
    picks, others = no_loss_gap(strong), no_loss_gap(left_out if left_out is not None else pd.DataFrame())
    ready = picks['n'] >= need
    return {'rule': gate['rule'], 'review': gate['review'], 'review_after_graded_picks': need,
            'graded_picks': picks['n'], 'status': 'READY FOR REVIEW' if ready else 'WAITING',
            'picks': picks, 'left_out_by_gate': others,
            'picks_minus_left_out_points': (picks['difference_points'] - others['difference_points']
                                            if ready and others['n'] else None)}


def weak_link_review(strong: pd.DataFrame, config: Mapping) -> Optional[dict]:
    """Weak-link flags (since master-strong-team-v5; flag only): graded results of flagged against unflagged picks
    and for each reason (a-g), as realised profit per bet, CLV and observed minus market no-loss. Once
    review_after_flagged_picks flagged picks are graded, each reason can be kept or dropped (Paul decides)."""
    import weak_links
    rule = config.get('weak_links')
    if not rule:
        return None
    graded = strong.loc[strong.result_status.notna()] if len(strong) and 'result_status' in strong else pd.DataFrame()
    flags = graded['weak_link'].astype(str) if len(graded) and 'weak_link' in graded else pd.Series(dtype=str)
    reasons = (graded['weak_link_reasons'].map(weak_links.reason_letters) if len(graded) and 'weak_link_reasons' in graded
               else pd.Series(dtype=object))

    def group(frame):
        return {'n': int(len(frame)), 'profit': summarize(frame['unit_profit'] if len(frame) else []),
                'clv': summarize(frame['clv'] if len(frame) and 'clv' in frame else []), 'no_loss': no_loss_gap(frame)}
    flagged = graded.loc[flags.eq('yes')] if len(graded) else graded
    need = int(rule['review_after_flagged_picks'])
    return {'review': rule['review'], 'review_after_flagged_picks': need, 'flagged_graded': int(len(flagged)),
            'status': 'READY FOR REVIEW' if len(flagged) >= need else 'WAITING',
            'flagged': group(flagged), 'unflagged': group(graded.loc[flags.eq('no')] if len(graded) else graded),
            'by_reason': {letter: group(graded.loc[reasons.map(lambda r, x=letter: x in r)] if len(graded) else graded)
                          for letter in weak_links.REASONS}}


def _kickoff_week(value) -> str:
    when = pd.to_datetime(value, utc=True, errors='coerce')
    if pd.isna(when):
        return 'unknown'
    iso = when.isocalendar()
    return f'{iso.year}-W{iso.week:02d}'


def fallback_groups(frame: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Graded picks split by the totals line that fed their market fit: 'main line' (fit_totals_line other than 2.5,
    the fallback) and 'rest' (2.5, no fit, or picks frozen before the column existed)."""
    if not len(frame) or 'result_status' not in frame:
        return {'main line': pd.DataFrame(), 'rest': pd.DataFrame()}
    graded = frame.loc[frame.result_status.notna()]
    line = pd.to_numeric(graded.get('fit_totals_line', pd.Series(index=graded.index, dtype=float)), errors='coerce')
    fallback = line.notna() & line.ne(2.5)
    return {'main line': graded.loc[fallback], 'rest': graded.loc[~fallback]}


def fallback_figures(frame: pd.DataFrame) -> Dict[str, object]:
    """Count, no-loss hit rate against the cagey no-loss prediction, flat-stake ROI and CLV of graded picks; 95%
    intervals (whole kickoff weeks resampled) once there are FALLBACK_INTERVAL_MIN_PICKS picks over
    FALLBACK_INTERVAL_MIN_WEEKS weeks."""
    n = int(len(frame))
    out = {'n': n, 'weeks': 0, 'intervals': False, 'no_loss_hit_rate': None, 'cagey_no_loss_predicted': None,
           'hit_minus_predicted': None, 'roi': None, 'clv': None}
    if not n:
        return out
    weeks = frame['kickoff_utc'].map(_kickoff_week) if 'kickoff_utc' in frame else pd.Series('unknown', index=frame.index)
    out['weeks'] = int(weeks.nunique())
    hit = frame.result_status.isin(NO_LOSS_STATUSES).astype(float)
    predicted = pd.to_numeric(frame.get('cagey_no_loss_probability', pd.Series(index=frame.index, dtype=float)),
                              errors='coerce')
    if 'corrected_no_loss_probability' in frame:  # cagey picks frozen before cagey_no_loss_probability existed
        predicted = predicted.fillna(pd.to_numeric(frame['corrected_no_loss_probability'], errors='coerce'))
    known = predicted.notna()
    out['no_loss_hit_rate'] = float(hit.mean())
    out['cagey_no_loss_predicted'] = float(predicted[known].mean()) if known.any() else None
    enough = n >= FALLBACK_INTERVAL_MIN_PICKS and out['weeks'] >= FALLBACK_INTERVAL_MIN_WEEKS
    out['intervals'] = bool(enough)

    def block(values, mask=None):
        values = pd.to_numeric(pd.Series(values, index=frame.index), errors='coerce')
        if mask is not None:
            values = values.where(mask)
        if enough:
            return _interval(values, weeks)
        kept = values.dropna()
        return {'n': int(len(kept)), 'mean': float(kept.mean()) if len(kept) else None, 'low95': None, 'high95': None}
    out['hit_minus_predicted'] = block(hit - predicted, known)
    out['roi'] = block(frame.get('unit_profit', pd.Series(index=frame.index, dtype=float)))
    out['clv'] = block(frame.get('clv', pd.Series(index=frame.index, dtype=float)))
    return out


def totals_line_review(lists: Dict[str, pd.DataFrame]) -> Dict[str, object]:
    """The totals-line fallback's review: per list (cagey tier, master) and pooled over the distinct picks of both,
    the fallback picks against the rest. At FALLBACK_REVIEW_MIN_PICKS pooled fallback picks it is due for review;
    SWITCH OFF RECOMMENDED when their no-loss hit rate is clearly below the cagey prediction (the week-resampled 95%
    interval of hit minus predicted entirely below zero). Reporting only: nothing switches automatically."""
    from performance_tracking import fixture_key
    by_list = {name: {group: fallback_figures(part) for group, part in fallback_groups(frame).items()}
               for name, frame in lists.items()}
    parts = [f for f in lists.values() if len(f)]
    pooled_frame = pd.concat(parts, ignore_index=True, sort=False) if parts else pd.DataFrame()
    if len(pooled_frame):
        keys = pooled_frame.apply(fixture_key, axis=1) + '|' + pooled_frame.get(
            'market_to_bet', pd.Series('', index=pooled_frame.index)).astype(str) + '|' + pooled_frame.get(
            'bookmaker', pd.Series('', index=pooled_frame.index)).astype(str)
        pooled_frame = pooled_frame.loc[~keys.duplicated()]
    pooled = {group: fallback_figures(part) for group, part in fallback_groups(pooled_frame).items()}
    main = pooled['main line']
    gap = main['hit_minus_predicted'] or {}
    due = main['n'] >= FALLBACK_REVIEW_MIN_PICKS
    below = due and main['intervals'] and gap.get('high95') is not None and gap['high95'] < 0
    status = ('SWITCH OFF RECOMMENDED' if below else 'REVIEWED: KEEP' if due else 'WAITING')
    message = None
    if below:
        message = (f"{main['n']} graded fallback picks avoided defeat {main['no_loss_hit_rate']:.1%} of the time against "
                   f"a cagey prediction of {main['cagey_no_loss_predicted']:.1%} (hit minus predicted "
                   f"{100 * gap['mean']:+.1f} points, 95% interval {100 * gap['low95']:+.1f} to "
                   f"{100 * gap['high95']:+.1f}). Recommendation: set cagey_correction_config.json "
                   'totals_line_fallback to false (this report does not change it).')
    return {'review_after_graded_picks': FALLBACK_REVIEW_MIN_PICKS, 'status': status, 'switch_off': bool(below),
            'message': message, 'pooled': pooled, 'by_list': by_list,
            'rule': (f'graded picks whose fit used the main totals line, pooled over the cagey tier and the master; '
                     f'reviewed at {FALLBACK_REVIEW_MIN_PICKS}: switch off recommended when the no-loss hit rate minus '
                     'the cagey no-loss prediction has a week-resampled 95% interval entirely below zero')}


def totals_line_lines(review: Optional[dict]) -> List[str]:
    """The weekly report's totals-line fallback section."""
    if not review:
        return []
    pct = lambda v: 'n/a' if v is None else f'{v:.1%}'

    def shown(block, points=False):
        if not block or block.get('mean') is None:
            return 'n/a'
        scale, unit = (100, ' pts') if points else (100, '%')
        text = f"{scale * block['mean']:+.1f}{unit}"
        if block.get('low95') is not None:
            text += f" ({scale * block['low95']:+.1f} to {scale * block['high95']:+.1f})"
        return text

    row = lambda name, x: (f"| {name} | {x['n']} | {x['weeks']} | {pct(x['no_loss_hit_rate'])} | "
                           f"{pct(x['cagey_no_loss_predicted'])} | {shown(x['hit_minus_predicted'], True)} | "
                           f"{shown(x['roi'])} | {shown(x['clv'])} |")
    main = review['pooled']['main line']
    lines = ['## Totals-line fallback (on since 30 Nov 2026)', '',
             f"Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the "
             f"rest. Status: **{review['status']}** ({main['n']} of {review['review_after_graded_picks']} fallback picks "
             f"graded). Rule: {review['rule']}. Intervals (95%, whole kickoff weeks resampled) once "
             f'{FALLBACK_INTERVAL_MIN_PICKS} picks over {FALLBACK_INTERVAL_MIN_WEEKS} weeks are graded.', '',
             '| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | '
             'flat-stake ROI | mean CLV |', '|---|---|---|---|---|---|---|---|',
             row('pooled: main line (fallback)', main), row('pooled: rest', review['pooled']['rest'])]
    for name, groups in review['by_list'].items():
        lines += [row(f'{name}: main line (fallback)', groups['main line']), row(f'{name}: rest', groups['rest'])]
    return lines + ['']


def weak_link_lines(review: Optional[dict]) -> List[str]:
    """The weekly report's weak-link review table."""
    if not review:
        return []
    pts = lambda v: 'n/a' if v is None else f'{v:+.1f}'
    row = lambda name, x: f"| {name} | {x['n']} | {_fmt(x['profit'])} | {_fmt(x['clv'])} | {pts(x['no_loss']['difference_points'])} |"
    lines = [f"Weak-link flags (flag only, since 24 Nov 2026): {review['flagged_graded']} flagged picks graded; "
             f"{'**ready for review**: ' + review['review'] if review['status'] == 'READY FOR REVIEW' else 'each reason is reviewed once ' + str(review['review_after_flagged_picks']) + ' flagged picks are graded.'}",
             '', '| picks | graded | realised profit per bet (n) | mean CLV (n) | observed minus market no-loss (points) |',
             '|---|---|---|---|---|', row('weak link', review['flagged']), row('not flagged', review['unflagged'])]
    lines += [row(f'reason ({letter})', x) for letter, x in review['by_reason'].items()]
    return lines + ['']


def _grouped(frame: pd.DataFrame, column: str) -> dict:
    if not len(frame) or column not in frame:
        return {}
    return {name: {'clv': summarize(g['clv']), 'profit': summarize(g['unit_profit'])}
            for name, g in frame.groupby(frame[column].fillna('n/a'))}


def strong_master_summary(strong: pd.DataFrame, live: pd.DataFrame, left_out: Optional[pd.DataFrame] = None) -> dict:
    """The strong-team master (shadow) graded beside the live master: CLV and realised profit, by tier, market group
    and labels (context only), and the live comparison decided on 23 Nov 2026 (master_strong_config.json
    live_comparison: strong minus live master flat-stake return, whole kickoff weeks resampled)."""
    import master_strong as ms
    config = ms.load_config()
    comparison = compare_masters(strong, live, {**config['live_comparison'], 'decided': '23 Nov 2026'})
    comparison['verdict'] = str(comparison.get('verdict')).replace('new master', 'strong master')
    comparison['strong_master'] = comparison.pop('new_master')
    comparison.pop('new_master_offers', None)
    flags = strong['unvalidated_view'].astype(str).str.lower().eq('true') if len(strong) and 'unvalidated_view' in strong \
        else pd.Series(False, index=strong.index)
    profits = pd.to_numeric(strong['unit_profit'], errors='coerce') if len(strong) else pd.Series(dtype=float)
    rollback = strong_rollback(comparison)
    return {'version': ms.VERSION, 'live': _live_list() == 'strong', 'rollback': rollback, 'picks': int(len(strong)),
            'clv': summarize(strong['clv'] if len(strong) else []),
            'profit': summarize(strong['unit_profit'] if len(strong) else []),
            'by_tier': _grouped(strong, 'strong_tier'), 'by_market_group': _grouped(strong, 'strong_market_group'),
            'by_labels': _grouped(strong, 'strong_labels'),
            'european_graded_picks': int(profits[flags].notna().sum()) if len(strong) else 0,
            'min_graded_matches': int(config['live_comparison']['min_graded_matches']),
            'comparison': comparison,
            **({'research_gate_review': review} if (review := research_gate_review(strong, left_out, config)) else {}),
            **({'weak_link_review': weak} if (weak := weak_link_review(strong, config)) else {})}


def strong_rollback(comparison: dict) -> dict:
    """The strong release's rollback rule (master_shortlist_config.json strong_release.rollback): once the comparison
    with today's master is computed, ROLLBACK TRIGGERED when its 95% interval is entirely below zero. Reported only
    while the strong master is live; nothing switches automatically."""
    from master_shortlist import load_config
    rule = (load_config().get('strong_release') or {}).get('rollback') or {}
    live = _live_list() == 'strong'
    out = {'rule': rule.get('rule'), 'live': live, 'triggered': False}
    if comparison.get('status') != 'COMPARED':
        out.update(status='WAITING', message=f"waiting for at least {rule.get('min_graded_matches', 150)} graded "
                                             f"matches over at least {rule.get('min_weeks', 3)} weeks on each list")
        return out
    low, high = comparison['interval_95']
    triggered = live and high < 0
    out.update(triggered=triggered, status=ROLLBACK_TRIGGERED if triggered else 'NOT TRIGGERED',
               message=(f"strong minus today's master {comparison['difference']:+.2%} per bet, 95% interval "
                        f"{low:+.2%} to {high:+.2%}" + ('; entirely below zero: Paul decides whether to set '
                                                        'master_shortlist_config.json live to "new"' if triggered
                                                        else '')))
    return out


def new_master_offer_counts(root: Path, archive) -> Dict[str, int]:
    """Context for the comparison: gap checks over every offer of each fixture's newest pre-kickoff generation."""
    from performance_tracking import fixture_key, utc
    import master_reconciliation as mr
    rows = _new_master_rows(root, archive)
    newest = {}
    for row in rows:
        key, stamp = fixture_key(row), utc(row['snapshot_generated_utc'])
        newest[key] = max(newest.get(key, stamp), stamp)
    seen, offers = set(), []
    for row in rows:  # a re-upload of the same generation is counted once
        if utc(row['snapshot_generated_utc']) != newest[fixture_key(row)]:
            continue
        key = (fixture_key(row), row.get('market'), row.get('handicap_side'), row.get('handicap_line'),
               row.get('offered_decimal_odds'))
        if key not in seen and row.get('new_master_decision') != 'NOT_EXECUTABLE':
            seen.add(key)
            offers.append(row)
    flagged = lambda column: sum(1 for r in offers if _flag(r.get(column)))
    return {'fixtures': len(newest), 'offers': len(offers),
            'included': sum(1 for r in offers if r.get('new_master_group') == 'included'),
            **{column: flagged(column) for column, _ in mr.LABELS},
            'no_view': sum(1 for r in offers if r.get('gap_check') == 'no_view')}


def _list_context(frame: pd.DataFrame) -> dict:
    profit = pd.to_numeric(frame['unit_profit'], errors='coerce') if 'unit_profit' in frame else pd.Series(dtype=float)
    graded = frame.loc[profit.notna()] if len(frame) else frame
    if graded.empty:
        return {'graded_matches': 0, 'weeks': 0}
    profit = profit.loc[graded.index]
    return {'graded_matches': int(len(graded)), 'weeks': int(graded['_week'].nunique()),
            'flat_stake_return_per_bet': float(profit.mean()), 'hit_rate': float((profit > 1e-12).mean()),
            'average_price': float(pd.to_numeric(graded['offered_decimal_odds'], errors='coerce').mean())}


def compare_masters(new: pd.DataFrame, live: pd.DataFrame, rule: dict, counts: Optional[dict] = None) -> dict:
    """The live comparison rule decided on 13 Nov 2026 (master_reconciliation_config.json, live_comparison):
    after at least `min_graded_matches` graded matches over at least `min_weeks` kickoff weeks on each list,
    flat-stake return per bet, new minus live, whole kickoff weeks resampled (the same weeks for both), 95%
    interval; the new master is better only if the interval is entirely above zero. Hit rate, average price
    and the offer counts are context only."""
    from performance_tracking import utc

    def weeks(frame):
        frame = frame.copy() if len(frame) else pd.DataFrame(columns=['kickoff_utc', 'unit_profit',
                                                                      'offered_decimal_odds'])
        stamps = [utc(k) for k in frame['kickoff_utc']]
        frame['_week'] = [f'{s.isocalendar().year}-W{s.isocalendar().week:02d}' if s else None for s in stamps]
        return frame
    new, live = weeks(new), weeks(live)
    out = {'rule': rule['rule'], 'decided': rule['decided'], 'new_master': _list_context(new),
           'live_master': _list_context(live), 'new_master_offers': counts or {}}
    ready = all(x['graded_matches'] >= rule['min_graded_matches'] and x['weeks'] >= rule['min_weeks']
                for x in (out['new_master'], out['live_master']))
    if not ready:
        out.update(status='WAITING', difference=None, interval_95=None, verdict='not yet comparable')
        return out
    graded = {name: f.assign(_p=pd.to_numeric(f['unit_profit'], errors='coerce')).dropna(subset=['_p'])
              for name, f in (('new', new), ('live', live))}
    all_weeks = sorted(set(graded['new']._week) | set(graded['live']._week))
    tables = {k: f.groupby('_week')['_p'].agg(['sum', 'count']).reindex(all_weeks, fill_value=0)
              for k, f in graded.items()}
    draws = np.random.default_rng(rule['seed']).integers(0, len(all_weeks),
                                                         size=(rule['bootstrap_samples'], len(all_weeks)))
    with np.errstate(invalid='ignore', divide='ignore'):
        sample = (tables['new']['sum'].to_numpy()[draws].sum(1) / tables['new']['count'].to_numpy()[draws].sum(1)
                  - tables['live']['sum'].to_numpy()[draws].sum(1) / tables['live']['count'].to_numpy()[draws].sum(1))
    sample = sample[np.isfinite(sample)]
    interval = [float(v) for v in np.quantile(sample, [.025, .975])]
    difference = float(graded['new']._p.mean() - graded['live']._p.mean())
    out.update(status='COMPARED', difference=difference, interval_95=interval, weeks_resampled=len(all_weeks),
               verdict='new master better' if interval[0] > 0 else 'new master not shown better')
    return out


def archived_tier_rows(root: Path, archive, name: str = TIER_FILE) -> List[dict]:
    """Every pre-kickoff archived pick of one archived list (the cagey tier by default), oldest capture first."""
    from performance_tracking import read_csv, utc
    rows = []
    for meta, _, _ in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        path = Path(root) / 'performance' / 'snapshots' / meta['git_commit_sha'][:16] / name
        if name not in meta.get('sha256', {}) or not path.exists():
            continue
        captured, generated = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
        for row in read_csv(path):
            kick = utc(row.get('kickoff_utc'))
            if kick is None or max(captured, generated) > kick - timedelta(minutes=MIN_LEAD_MINUTES):
                continue
            rows.append({**row, 'snapshot_commit': meta['git_commit_sha'],
                         'snapshot_captured_utc': meta['captured_at_utc'],
                         'snapshot_generated_utc': meta['generated_at_utc']})
    return rows


def frozen_tier_picks(root: Path, archive) -> List[dict]:
    """Latest-generation pre-kickoff archived cagey-tier pick per fixture."""
    from performance_tracking import fixture_key, utc
    rows = archived_tier_rows(root, archive)
    newest = {}
    for row in rows:
        key = fixture_key(row)
        stamp = utc(row['snapshot_generated_utc'])
        newest[key] = max(newest.get(key, stamp), stamp)
    chosen = {}
    from cagey_tier_v3 import EXPANDED_RULES
    for row in rows:
        fixture = fixture_key(row)
        if utc(row['snapshot_generated_utc']) != newest[fixture]:
            continue
        group = row.get('cagey_market_group') or row.get('value_market_group')
        key = (fixture, group if row.get('cagey_tier_rule') in EXPANDED_RULES else None)
        chosen.setdefault(key, row)  # Same generation: preserve first capture.
    return list(chosen.values())


def bind_event_ids(rows: List[dict], archive) -> List[dict]:
    """Attach the odds event id the pick's own snapshot recorded for that fixture and kickoff.

    Picks carry no event id of their own (except master v2); the archived forecast of the same
    snapshot does. A pick whose snapshot has no matching forecast keeps none.
    """
    from performance_tracking import fixture_key, utc
    events = {}
    for meta, predictions, _ in archive:
        for item in predictions:
            event = str(item.get('odds_event_id') or '').strip()
            if event and event.lower() != 'nan':
                events[(meta['git_commit_sha'], fixture_key(item), utc(item.get('kickoff_utc')))] = event
    out = []
    for row in rows:
        own = str(row.get('odds_event_id') or '').strip()
        if own and own.lower() != 'nan':
            out.append(row)
            continue
        event = events.get((row.get('snapshot_commit'), fixture_key(row), utc(row.get('kickoff_utc'))))
        out.append({**row, 'odds_event_id': event} if event else row)
    return out


def _event_id(value) -> Optional[str]:
    text = str(value or '').strip()
    return text if text and text.lower() != 'nan' else None


# ---------------------------------------------------------------------------
# Correction monitoring (v28): forward calibration evidence, never a decision
# ---------------------------------------------------------------------------

CORRECTION_REVIEW_MIN_FIXTURES = 200
BOOTSTRAP_SAMPLES = 2000


def capture_monitoring_file(raw: Path, generated) -> Optional[Path]:
    """Archive the correction-monitoring records only when bound to this exact generation instant."""
    from performance_tracking import read_csv, utc
    path = Path(raw) / MONITOR_FILE
    if not path.exists():
        return None
    rows = read_csv(path)
    if any(r.get('monitoring_version') != MONITOR_VERSION or utc(r.get('generated_at_utc')) != utc(generated)
           for r in rows):
        return None
    return path


def _exclusion(row: dict, meta: dict) -> Optional[str]:
    """Why an archived record cannot count as forward evidence, or None when it can."""
    from performance_tracking import utc
    captured, generated = utc(meta.get('captured_at_utc')), utc(meta.get('generated_at_utc'))
    kick, stamp = utc(row.get('kickoff_utc')), utc(row.get('generated_at_utc'))
    latest_input = utc(row.get('latest_input_quote_utc'))
    if kick is None or captured is None or generated is None or stamp != generated:
        return 'record not bound to its snapshot generation'
    if row.get('status') != 'USABLE':
        return row.get('exclusion_reason') or 'unusable market-implied fit'
    if max(captured, generated) > kick - timedelta(minutes=MIN_LEAD_MINUTES):
        return f'captured less than {MIN_LEAD_MINUTES} minutes before kickoff'
    if latest_input is None or latest_input > generated or latest_input >= kick:
        return 'input quote not observed before generation'
    return None


def _validated_prices(row: dict) -> dict:
    """Blank any recorded bookmaker price whose own quote was not fresh at generation or not before kickoff."""
    out, blanked = dict(row), 0
    for side in ('home', 'away'):
        for line in MONITOR_LINES:
            for column in BOOK_COLUMNS.values():
                key = f"{side}_plus_{line:g}".replace('.', '_') + '_' + column
                if out.get(key) not in (None, '') and not usable_quote(out.get(key + '_utc'), out.get('generated_at_utc'),
                                                                       out.get('kickoff_utc')):
                    out[key], blanked = None, blanked + 1
    out['prices_blanked'] = blanked
    return out


def first_monitoring_records(root: Path, archive) -> List[dict]:
    """One record per fixture: its first eligible pre-kickoff capture, else its first record with the reason."""
    from performance_tracking import fixture_key, read_csv
    first, fallback = {}, {}
    for meta, _, _ in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        path = Path(root) / 'performance' / 'snapshots' / meta['git_commit_sha'][:16] / MONITOR_FILE
        if MONITOR_FILE not in meta.get('sha256', {}) or not path.exists():
            continue
        for row in read_csv(path):
            key = fixture_key(row)
            reason = _exclusion(row, meta)
            item = {**_validated_prices(row), 'fixture_key': key, 'snapshot_commit': meta['git_commit_sha'],
                    'snapshot_captured_utc': meta['captured_at_utc'], 'exclusion_reason': reason or ''}
            if reason is None:
                first.setdefault(key, item)
            else:
                fallback.setdefault(key, item)
    return [first.get(key) or fallback[key] for key in sorted(set(first) | set(fallback))]


def _number(value) -> Optional[float]:
    value = pd.to_numeric(value, errors='coerce')
    return float(value) if pd.notna(value) else None


def _log_loss(p: float, outcome: bool) -> float:
    p = min(max(p, 1e-12), 1 - 1e-12)
    return -math.log(p if outcome else 1 - p)


def grade_monitoring(rows: List[dict], records: List[dict], clock) -> pd.DataFrame:
    """Per fixture: state (GRADED, PENDING, EXCLUDED), outcomes, log losses and fair-price returns."""
    from asian_handicap import profit
    from performance_tracking import fixture_match, utc
    graded = []
    for row in rows:
        item = {**row, 'state': 'EXCLUDED' if row['exclusion_reason'] else 'PENDING', 'final_score': None}
        kick = utc(row.get('kickoff_utc'))
        if item['state'] == 'PENDING' and kick is not None and kick <= clock - timedelta(hours=2):
            match, state = fixture_match(row, records)
            if state == 'VERIFIED_FINISHED':
                home, away = int(match['home_goals']), int(match['away_goals'])
                margin = abs(home - away)
                item.update(state='GRADED', final_score=f'{home}-{away}', abs_margin=margin,
                            gameweek=f'{kick.isocalendar().year}-W{kick.isocalendar().week:02d}')
                for goals in (2, 3):
                    for basis in ('corrected', 'uncorrected'):
                        item[f'log_loss_{goals}plus_{basis}'] = _log_loss(_number(row[f'{basis}_p{goals}']), margin >= goals)
                    item[f'log_loss_gain_{goals}plus'] = (item[f'log_loss_{goals}plus_uncorrected']
                                                          - item[f'log_loss_{goals}plus_corrected'])
                for side in ('home', 'away'):
                    for line in MONITOR_LINES:
                        key = f'{side}_plus_{line:g}'.replace('.', '_')
                        for basis in ('corrected', 'uncorrected'):
                            odds = _number(row.get(f'{key}_{basis}_fair_odds'))
                            item[f'{key}_return_{basis}'] = (profit(home, away, side, line, odds)[1]
                                                             if odds is not None and odds > 1 else None)
        graded.append(item)
    return pd.DataFrame(graded)


def _interval(values, blocks) -> Dict[str, object]:
    from ah_close_backtest import block_bootstrap
    values = pd.to_numeric(pd.Series(list(values)), errors='coerce')
    blocks = pd.Series(list(blocks))
    keep = values.notna().to_numpy()
    if not keep.any():
        return {'n': 0, 'mean': None, 'low95': None, 'high95': None}
    mean, low, high = block_bootstrap(values[keep].to_numpy(), blocks[keep].to_numpy(), n_boot=BOOTSTRAP_SAMPLES)
    return {'n': int(keep.sum()), 'mean': mean, 'low95': low, 'high95': high}


def monitoring_summary(frame: pd.DataFrame) -> Dict[str, object]:
    states = frame['state'].value_counts().to_dict() if len(frame) else {}
    graded = frame[frame['state'] == 'GRADED'] if len(frame) else frame
    eligible = frame[frame['state'] != 'EXCLUDED'] if len(frame) else frame
    out = {'version': MONITOR_VERSION,
           'monitoring_start_utc': min(eligible['snapshot_captured_utc']) if len(eligible) else None,
           'model_versions': sorted(set(frame['model_version'].dropna())) if len(frame) else [],
           'fixtures': {'eligible': int(len(eligible)), 'pending': int(states.get('PENDING', 0)),
                        'graded': int(states.get('GRADED', 0)), 'excluded': int(states.get('EXCLUDED', 0))},
           'excluded_by_reason': (frame.loc[frame['state'] == 'EXCLUDED', 'exclusion_reason'].value_counts().to_dict()
                                  if len(frame) else {}),
           'by_quintile': {}, 'log_loss': {}, 'fair_price_returns': {}}
    if not len(graded):
        out['correction_review'] = False
        return out
    blocks = graded['gameweek']
    for label in nm.QUINTILE_LABELS:
        part = graded[graded['corrected_cagey_quintile'] == label]
        out['by_quintile'][label] = {
            'n': int(len(part)),
            **{f'{goals}plus_{kind}': (float((part['abs_margin'] >= goals).mean()) if kind == 'actual'
                                       else float(pd.to_numeric(part[f'{kind}_p{goals}']).mean())) if len(part) else None
               for goals in (2, 3) for kind in ('actual', 'corrected', 'uncorrected')},
            # Gameweek-block bootstrap interval for each actual rate.
            **{f'{goals}plus_actual_interval': _interval((part['abs_margin'] >= goals).astype(float), part['gameweek'])
               for goals in (2, 3)}}
    for goals in (2, 3):
        out['log_loss'][f'{goals}plus'] = {
            'corrected': float(graded[f'log_loss_{goals}plus_corrected'].mean()),
            'uncorrected': float(graded[f'log_loss_{goals}plus_uncorrected'].mean()),
            'paired_gain': _interval(graded[f'log_loss_gain_{goals}plus'], blocks)}
    # Every AH line of every fixture, kept in its fixture's gameweek block.
    for basis in ('corrected', 'uncorrected'):
        columns = [c for c in graded.columns if c.endswith(f'_return_{basis}')]
        stacked = graded[[*columns, 'gameweek']].melt(id_vars='gameweek', value_vars=columns)
        out['fair_price_returns'][basis] = _interval(stacked['value'], stacked['gameweek'])
    gain = out['log_loss']['2plus']['paired_gain']
    out['correction_review'] = bool(gain['n'] >= CORRECTION_REVIEW_MIN_FIXTURES and gain['high95'] is not None
                                    and gain['high95'] < 0)
    return out


def _interval_text(m: dict, scale: float = 1.0, unit: str = '') -> str:
    if not m.get('n'):
        return 'n/a (0)'
    return (f"{m['mean'] * scale:+.3f}{unit} [{m['low95'] * scale:+.3f}, {m['high95'] * scale:+.3f}] "
            f"(n={m['n']})")


def monitoring_report(m: dict) -> List[str]:
    f = m['fixtures']
    lines = ['## Correction monitoring', '']
    if m.get('correction_review'):
        gain = m['log_loss']['2plus']['paired_gain']
        lines += [f"> **CORRECTION REVIEW**: {gain['n']} graded forward fixtures with a paired 2+ margin log-loss gain "
                  f"of {_interval_text(gain, 1000)} x 1e-3, interval entirely below 0. Recommendation: review the "
                  'correction (this report does not change selection, the correction or stakes).', '']
    lines += [f"Forward monitoring of {MONITOR_VERSION} started {m['monitoring_start_utc'] or 'not yet'} "
              '(first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first '
              f'pre-kickoff capture at least {MIN_LEAD_MINUTES} minutes before kickoff. Quintiles use the fixed '
              'training-period boundaries stored with the model.', '',
              f"Fixtures: eligible {f['eligible']}, pending {f['pending']}, graded {f['graded']}, "
              f"excluded {f['excluded']}.", '']
    if m['excluded_by_reason']:
        lines += ['| excluded because | fixtures |', '|---|---:|']
        lines += [f'| {k} | {v} |' for k, v in m['excluded_by_reason'].items()]
        lines.append('')
    if not f['graded']:
        return lines + ['No graded fixtures yet.', '']
    lines += ['| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    def rate(q, goals, kind):
        value = q.get(f'{goals}plus_{kind}')
        if value is None:
            return 'n/a'
        band = q.get(f'{goals}plus_actual_interval') if kind == 'actual' else None
        return f'{value:.1%} [{band["low95"]:.1%}, {band["high95"]:.1%}]' if band and band.get('n') else f'{value:.1%}'
    for label, q in m['by_quintile'].items():
        cells = [rate(q, g, k) for g in (2, 3) for k in ('actual', 'corrected', 'uncorrected')]
        lines.append(f"| {label} | {q['n']} | " + ' | '.join(cells) + ' |')
    lines += ['', '| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |', '|---|---:|---:|---|']
    for goals in (2, 3):
        ll = m['log_loss'][f'{goals}plus']
        lines.append(f"| {goals}+ margin | {ll['corrected']:.4f} | {ll['uncorrected']:.4f} | "
                     f"{_interval_text(ll['paired_gain'], 1000)} |")
    r = m['fair_price_returns']
    lines += ['', 'Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line '
              'on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.',
              f"- at the corrected fair price: {_interval_text(r['corrected'], 100, '%')}",
              f"- at the uncorrected fair price: {_interval_text(r['uncorrected'], 100, '%')}", '',
              'Actual rates show their 95% interval in brackets. '
              f'Intervals: gameweek-block bootstrap ({BOOTSTRAP_SAMPLES} resamples); every line of a fixture stays in '
              f'its gameweek block. CORRECTION REVIEW: >= {CORRECTION_REVIEW_MIN_FIXTURES} graded fixtures with the '
              '2+ paired log-loss gain interval entirely below 0; it recommends review only.', '']
    return lines


def tier_frame(value: pd.DataFrame, tier: pd.DataFrame) -> pd.DataFrame:
    """Both tiers in one frame with the v28 tracking splits."""
    parts = [f.assign(tier=name) for name, f in (('value', value), ('cagey', tier)) if len(f)]
    if not parts:
        return pd.DataFrame(columns=[*TIER_SPLITS, 'clv', 'unit_profit'])
    frame = pd.concat(parts, ignore_index=True, sort=False)
    versions = frame.get('selection_policy_version', pd.Series(index=frame.index, dtype=object))
    frame['policy'] = versions.map({POLICY: 'v27', CAGEY_POLICY: 'v28'}).fillna('other')
    frame['corrected_cagey_quintile'] = cagey_quintiles(frame.get('corrected_cagey_score',
                                                                  pd.Series(index=frame.index, dtype=float)))
    flag = frame.get('qualified_only_by_correction', pd.Series(index=frame.index, dtype=object))
    frame['qualified_only_by_correction'] = flag.map(lambda v: 'yes' if _flag(v) else 'no')
    # Cagey-tier rule and price: value-v1 picks carry no price_flag and all passed expected profit >= 0.
    price = frame.get('price_flag', pd.Series(index=frame.index, dtype=object))
    cagey = frame.tier == 'cagey'
    flagged = cagey & price.notna() & price.astype(str).str.strip().ne('')
    recorded_rules = frame.get('cagey_tier_rule', pd.Series(index=frame.index, dtype=object)).copy()
    frame['cagey_tier_rule'] = None
    frame.loc[cagey, 'cagey_tier_rule'] = TIER_RULE_VALUE
    frame.loc[flagged, 'cagey_tier_rule'] = TIER_RULE_NARROW
    from cagey_tier_v3 import EXPANDED_RULES
    frame.loc[cagey & recorded_rules.isin(EXPANDED_RULES), 'cagey_tier_rule'] = recorded_rules[cagey & recorded_rules.isin(EXPANDED_RULES)]
    frame['price_flag'] = None
    frame.loc[cagey, 'price_flag'] = PRICE_VALUE
    frame.loc[flagged, 'price_flag'] = price[flagged]
    return frame


def active_tier_rule() -> str:
    """The cagey-tier rule in force today (cagey_correction_config.json)."""
    from price_edge_cagey_shortlist import load_settings, tier_rule
    return tier_rule(load_settings())


def cagey_flags(frame: pd.DataFrame, active_rule: str = TIER_RULE_VALUE) -> Dict[str, object]:
    """Review flags; each recommends switching its feature off and never does so itself.

    The tier review counts only the ACTIVE rule's own value-priced picks: picks made under another rule never
    trigger it (they stay visible in cagey_tier_roi_by_rule), and below-fair picks are listed knowing the
    model expects a small loss on them.
    """
    if frame.empty:
        value_only, tier = pd.Series(dtype=float), pd.Series(dtype=float)
        by_rule = {}
    else:
        value_only = frame.loc[(frame.tier == 'value') & (frame.qualified_only_by_correction == 'yes'), 'clv']
        cagey = frame.loc[frame.tier == 'cagey']
        rules = cagey['cagey_tier_rule'] if 'cagey_tier_rule' in cagey else pd.Series(TIER_RULE_VALUE, index=cagey.index)
        price = cagey['price_flag'] if 'price_flag' in cagey else pd.Series(PRICE_VALUE, index=cagey.index)
        rules, price = rules.fillna(TIER_RULE_VALUE), price.fillna(PRICE_VALUE)
        tier = cagey.loc[(rules == active_rule) & (price == PRICE_VALUE), 'unit_profit']
        by_rule = {rule: {'all': summarize(cagey.loc[rules == rule, 'unit_profit']),
                          PRICE_VALUE: summarize(cagey.loc[(rules == rule) & (price == PRICE_VALUE), 'unit_profit']),
                          PRICE_BELOW_FAIR: summarize(cagey.loc[(rules == rule) & (price == PRICE_BELOW_FAIR),
                                                                'unit_profit'])}
                   for rule in sorted(set(rules))}
    only, roi = summarize(value_only), summarize(tier)
    cagey_review = only['n'] >= CAGEY_REVIEW_MIN_PICKS and only['mean'] < 0
    tier_review = (roi['n'] >= CAGEY_TIER_REVIEW_MIN_PICKS and roi['standard_error'] is not None
                   and roi['mean'] + 1.96 * roi['standard_error'] < 0)
    return {'correction_only_clv': only, 'cagey_tier_roi': roi, 'cagey_tier_active_rule': active_rule,
            'cagey_tier_roi_by_rule': by_rule,
            'cagey_review': bool(cagey_review), 'cagey_tier_review': bool(tier_review),
            'cagey_review_rule': f'>= {CAGEY_REVIEW_MIN_PICKS} graded correction-only value picks with mean CLV < 0; '
                                 'recommends cagey_correction_enabled = false',
            'cagey_tier_review_rule': f'>= {CAGEY_TIER_REVIEW_MIN_PICKS} graded value-priced cagey-tier picks made '
                                      f'under the active rule ({active_rule}) with realised ROI 95% interval entirely '
                                      'below 0; recommends cagey_tier_enabled = false'}


def frozen_candidates(root: Path, archive) -> List[dict]:
    """Latest pre-kickoff archived entry per fixture, side, line and bookmaker."""
    from performance_tracking import fixture_key, read_csv, utc
    frozen = {}
    for meta, _, _ in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        path = Path(root) / 'performance' / 'snapshots' / meta['git_commit_sha'][:16] / FILE
        if FILE not in meta.get('sha256', {}) or not path.exists():
            continue
        captured, generated = utc(meta['captured_at_utc']), utc(meta['generated_at_utc'])
        for row in read_csv(path):
            kick = utc(row.get('kickoff_utc'))
            if kick is None or max(captured, generated) > kick - timedelta(minutes=MIN_LEAD_MINUTES):
                continue
            key = (fixture_key(row), row.get('handicap_side'), row.get('handicap_line'), row.get('bookmaker') or '',
                   'DC12' if row.get('market') == 'Double Chance 12' else '')
            if key not in frozen or generated > utc(frozen[key]['snapshot_generated_utc']):
                frozen[key] = {**row, 'snapshot_commit': meta['git_commit_sha'],
                               'snapshot_captured_utc': meta['captured_at_utc'],
                               'snapshot_generated_utc': meta['generated_at_utc']}
    return list(frozen.values())


# ---------------------------------------------------------------------------
# Closing line value
# ---------------------------------------------------------------------------

def ah_line(market: str, side=None, line=None):
    """(side, line) a v27 market settles as."""
    from asian_handicap import parse_label
    parsed = parse_label(market)
    if parsed:
        return parsed
    if market in EQUIVALENT:
        return EQUIVALENT[market]
    try:
        return (side, float(line)) if side in ('home', 'away') else None
    except (TypeError, ValueError):
        return None


def close_win_share(quotes: List[dict], side: str, line: float) -> Optional[float]:
    """Pinnacle fair close win-share on (side, line): clv_report.fair_closing_prices (power method).

    The same AH line's complete opposite-side pair first; for +-0.5 lines, the complete 1X2 instead.
    """
    from asian_handicap import label
    from clv_report import fair_closing_prices
    fair = fair_closing_prices(quotes)
    mine = label(side, line)
    if mine in fair:
        return fair[mine]
    if abs(line) == 0.5 and all(k in fair for k in ('home', 'draw', 'away')):
        opponent = 'away' if side == 'home' else 'home'
        return fair[side] if line < 0 else 1 - fair[opponent]
    return None


def close_over_share(quotes: List[dict], point: float = 1.5) -> Optional[float]:
    """Pinnacle fair close probability of over `point` goals: clv_report.fair_closing_prices (power method)."""
    from clv_report import fair_closing_prices
    return fair_closing_prices(quotes).get('over_' + str(point).replace('.', '_'))


def closing_for(row: dict, observations: List[dict], side: Optional[str], line: Optional[float], share=None):
    """Latest near-kickoff observation after capture that prices the pick for Pinnacle.

    `share(quotes)` overrides the AH win-share lookup (used for over 1.5).
    """
    from performance_tracking import fixture_key, utc
    best = None
    event = _event_id(row.get('odds_event_id'))
    for obs in observations:
        if fixture_key(obs['fixture']) != fixture_key(row) or utc(obs['fixture']['kickoff_utc']) != utc(row['kickoff_utc']):
            continue
        # Bound to the archived odds event: a different event with the same teams and kickoff never prices it.
        observed_event = _event_id(obs['fixture'].get('odds_event_id'))
        if event is not None and observed_event is not None and observed_event != event:
            continue
        entered = utc(row.get('placed_at_utc') if row.get('evaluation_view') == 'user_recorded_placed_bets' else row.get('snapshot_captured_utc'))
        if entered is None or utc(obs['observed_at_utc']) < entered:
            continue
        quotes = obs.get('quotes', [])
        q = share(quotes) if share is not None else close_win_share(quotes, side, line)
        if q is not None and (best is None or utc(obs['observed_at_utc']) > best[0]):
            best = (utc(obs['observed_at_utc']), q)
    return best


def odds_band(odds) -> Optional[str]:
    from price_edge_backtest import odds_band as band
    try:
        return band(float(odds))
    except (TypeError, ValueError, StopIteration):
        return None


def _flag(value) -> bool:
    return str(value).strip().lower() in ('true', '1')


def settle(row: dict, final: Optional[dict], side: str, line: float, price) -> Dict[str, object]:
    from asian_handicap import profit
    if not final:
        return {'result_status': None, 'unit_profit': None}
    try:
        from quote_policy import stake_cost
        status, gain = profit(int(final['home_goals']), int(final['away_goals']), side, line, float(price),
                              stake_cost(row.get('per_stake_cost') or 0))
    except (TypeError, ValueError, KeyError):
        return {'result_status': None, 'unit_profit': None}
    return {'result_status': status, 'unit_profit': gain}


def settle_over_1_5(row: dict, final: Optional[dict], price) -> Dict[str, object]:
    """Over 1.5 goals: won on two or more regulation-time goals; no push."""
    if not final or price is None:
        return {'result_status': None, 'unit_profit': None}
    try:
        from quote_policy import stake_cost
        won = int(final['home_goals']) + int(final['away_goals']) >= 2
        cost = stake_cost(row.get('per_stake_cost') or 0)
    except (TypeError, ValueError, KeyError):
        return {'result_status': None, 'unit_profit': None}
    return {'result_status': 'WON' if won else 'LOST', 'unit_profit': (float(price) - 1 if won else -1.0) - float(cost)}


def close_dc12_share(quotes: List[dict]) -> Optional[float]:
    """P(non-draw) from a normalized Pinnacle DC quote or complete 1X2 book."""
    pin = {q.get('selection'): q for q in quotes if q.get('bookmaker') == 'pinnacle'}
    direct = _number(pin.get('home_away', {}).get('fair_probability'))
    if direct is not None and 0 < direct < 1:
        return direct
    if not all(k in pin for k in ('home', 'draw', 'away')):
        return None
    probs = [_number(pin[k].get('fair_probability')) for k in ('home', 'draw', 'away')]
    if all(p is not None and 0 <= p <= 1 for p in probs) and abs(sum(probs)-1) <= 1e-6:
        return probs[0]+probs[2]
    return None


def settle_dc12(row: dict, final: Optional[dict], price) -> Dict[str, object]:
    if not final or price is None:
        return {'result_status': None, 'unit_profit': None}
    try:
        from quote_policy import stake_cost
        won = int(final['home_goals']) != int(final['away_goals'])
        cost = stake_cost(row.get('per_stake_cost') or 0)
        gain = (float(price)-1 if won else -1.)-cost
    except (ValueError, TypeError, KeyError):
        return {'result_status': None, 'unit_profit': None}
    return {'result_status': 'WON' if won else 'LOST', 'unit_profit': gain}


def verified_final(row, records, clock, cache=None):
    from performance_tracking import fixture_match, utc
    kick=utc(row.get('kickoff_utc'))
    if kick is None or kick > clock-timedelta(hours=2):
        return None
    # Raw identity strings are part of the key: caching must not relax alias verification.
    key=(row.get('league'),row.get('home_team'),row.get('away_team'),kick)
    if cache is not None and key in cache:
        return cache[key]
    match,state=fixture_match(row,records)
    result=match if state=='VERIFIED_FINISHED' else None
    if cache is not None: cache[key]=result
    return result


def grade_over_1_5(row: dict, observations: List[dict], records: List[dict], clock, *, share=None, settlement=None, final_cache=None) -> dict:
    """Binary non-AH pick; defaults to Over 1.5 and accepts DC 12 settlement/close adapters."""
    from performance_tracking import fixture_match, utc
    price = pd.to_numeric(row.get('offered_decimal_odds'), errors='coerce')
    fair = pd.to_numeric(row.get('fair_odds'), errors='coerce')
    share = share or close_over_share
    settlement = settlement or settle_over_1_5
    close = closing_for(row, observations, None, None, share=share)
    final = verified_final(row,records,clock,final_cache)
    item = {**row, 'ah_side': None, 'ah_line': None, 'odds_band': odds_band(price),
            'tagged': 'any tag' if any(_flag(row.get(t)) for t in TAGS) else 'no tag',
            **{t: 'yes' if _flag(row.get(t)) else 'no' for t in TAGS},
            'close_observed_at_utc': close[0].isoformat() if close else None,
            'pinnacle_close_win_share': close[1] if close else None,
            'clv': float(price) * close[1] - 1 if close and pd.notna(price) else None,
            'final_score': f"{final['home_goals']}-{final['away_goals']}" if final else None,
            **settlement(row, final, float(price) if pd.notna(price) else None)}
    fair_result = settlement({**row, 'per_stake_cost': 0}, final, float(fair) if pd.notna(fair) and fair > 1 else None)
    item['return_at_capture_fair'] = fair_result['unit_profit']
    return item


def grade(rows: List[dict], observations: List[dict], records: List[dict], clock) -> pd.DataFrame:
    from performance_tracking import fixture_match, utc
    from performance_tracking import fixture_key
    grouped_observations={}
    for obs in observations:
        key=(fixture_key(obs['fixture']),utc(obs['fixture']['kickoff_utc']))
        grouped_observations.setdefault(key,[]).append(obs)
    final_cache={}
    graded = []
    for row in rows:
        own_observations=grouped_observations.get((fixture_key(row),utc(row.get('kickoff_utc'))),[])
        if row.get('market') == 'Double Chance 12':
            graded.append(grade_over_1_5(row, own_observations, records, clock,
                          share=close_dc12_share, settlement=settle_dc12, final_cache=final_cache))
            continue
        if row.get('market') == OVER_1_5:
            graded.append(grade_over_1_5(row, own_observations, records, clock, final_cache=final_cache))
            continue
        target = ah_line(row.get('market'), row.get('handicap_side'), row.get('handicap_line'))
        if target is None:
            continue
        side, line = target
        price = pd.to_numeric(row.get('offered_decimal_odds'), errors='coerce')
        fair = pd.to_numeric(row.get('fair_odds'), errors='coerce')
        close = closing_for(row, own_observations, side, line)
        final = verified_final(row,records,clock,final_cache)
        item = {**row, 'ah_side': side, 'ah_line': line, 'odds_band': odds_band(price),
                'tagged': 'any tag' if any(_flag(row.get(t)) for t in TAGS) else 'no tag',
                **{t: 'yes' if _flag(row.get(t)) else 'no' for t in TAGS},
                'close_observed_at_utc': close[0].isoformat() if close else None,
                'pinnacle_close_win_share': close[1] if close else None,
                'clv': float(price) * close[1] - 1 if close and pd.notna(price) else None,
                'final_score': f"{final['home_goals']}-{final['away_goals']}" if final else None,
                **settle(row, final, side, line, price if pd.notna(price) else None)}
        fair_result = settle({**row, 'per_stake_cost': 0}, final, side, line,
                             fair if pd.notna(fair) and fair > 1 else None)
        item['return_at_capture_fair'] = fair_result['unit_profit']
        graded.append(item)
    frame = pd.DataFrame(graded)
    if len(frame):
        frame['cagey_quintile'] = cagey_quintiles(frame.get('cagey_score', pd.Series(index=frame.index, dtype=float)))
    return frame


def summarize(values) -> Dict[str, object]:
    values = pd.to_numeric(pd.Series(values), errors='coerce').dropna()
    if values.empty:
        return {'n': 0, 'mean': None, 'positive_share': None, 'standard_error': None}
    se = float(values.std(ddof=1) / math.sqrt(len(values))) if len(values) > 1 else None
    return {'n': int(len(values)), 'mean': float(values.mean()), 'positive_share': float((values > 0).mean()),
            'standard_error': se}


def split_table(frame: pd.DataFrame, value: str, columns=SPLITS) -> Dict[str, Dict[str, dict]]:
    out = {}
    for column in columns:
        if frame.empty or column not in frame:
            out[column] = {}
            continue
        out[column] = {str(k): summarize(g[value]) for k, g in frame.groupby(frame[column].fillna('n/a'), sort=True)}
    return out


def list_headlines(root: Path, clock, frames: Dict[str, pd.DataFrame]) -> Dict[str, dict]:
    """Per list: closing-line value first and returns second, per pick and with one row per fixture (a match's
    picks averaged). Reporting only. The CLV is clv_report's (frozen price x Pinnacle fair close - 1, power
    de-vig). This module's own per-pick CLV, which the STOP REVIEW rule and the splits use, takes its fair close
    from the same function (clv_report.fair_closing_prices); the two can still differ in which observation
    prices a pick (here: the latest near-kickoff observation after the pick was captured)."""
    from clv_report import fixture_view, load_closes, pick_clv
    try:
        closes = load_closes(Path(root), clock)
    except Exception:  # unreadable closing quotes: returns only, never a failed review
        closes = None
    out = {}
    for name, frame in frames.items():
        rows = frame.to_dict('records') if len(frame) else []
        view = fixture_view(rows, pick_clv(rows, closes) if closes is not None else [None] * len(rows))
        out[name] = {k: v for k, v in view.items() if k != 'fixtures'}
    return out


def review(root: Path, archive, records: List[dict], clock, active_rule: Optional[str] = None) -> dict:
    """Write performance/price_edge_v27/{summary.json, picks.csv, tagged_candidates.csv, report.md}."""
    from performance_tracking import frozen_rows, write_json
    from closing_odds import load_observations
    root = Path(root)
    observations, rejected = load_observations(root, clock)
    picks = [r for r in frozen_rows(archive, 'shortlist', latest=True) if r.get('selection_policy_version') in POLICIES]
    graded = grade(bind_event_ids(picks, archive), observations, records, clock)
    tagged = grade(bind_event_ids(frozen_candidates(root, archive), archive), observations, records, clock)
    tier = grade(bind_event_ids(frozen_tier_picks(root, archive), archive), observations, records, clock)
    new_master = grade(bind_event_ids(frozen_new_master_picks(root, archive), archive), observations, records, clock)
    lucky = grade(bind_event_ids(frozen_lucky_picks(root, archive), archive), observations, records, clock)
    # The market ratio (live since 7 Dec 2026): the previous master replayed with the ratio off, for its rollback rule.
    ratio_on = _market_ratio_switch() == 'on'
    ratio = ratio_master_picks(new_master)
    if ratio_on:
        baseline_rows, ratio_runs = frozen_ratio_baseline_picks(root, archive)
        ratio_baseline = grade(bind_event_ids(baseline_rows, archive), observations, records, clock)
    import master_heads_up
    if 'heads_up_price_selection_fair' in new_master:  # picks with a heads-up: selection-to-close move (grading only)
        new_master['heads_up_close_move_points'] = master_heads_up.close_movement(new_master)
    # Live "previous" (Paul, 28 Nov 2026): the previous master is the only master list. The old and strong masters
    # are no longer graded or compared; their graded files stay as last written.
    alone = _live_list() == 'previous'
    if not alone:
        master = grade(bind_event_ids(frozen_old_master_picks(root, archive), archive), observations, records, clock)
        strong = grade(bind_event_ids(frozen_strong_master_picks(root, archive), archive), observations, records,
                       clock)
        gate_left_out = grade(bind_event_ids(frozen_strong_gate_left_out(root, archive), archive), observations,
                              records, clock)
    from recommendation_history import rows as history_rows, summarize as history_summary
    history = grade(bind_event_ids(history_rows(root,archive),archive),observations,records,clock)
    from bet_ledger import review_private
    actual_bets = review_private(root,observations,records,clock)
    monitoring = grade_monitoring(first_monitoring_records(root, archive), records, clock)
    both = tier_frame(graded, tier)
    flags = cagey_flags(both, active_rule if active_rule is not None else active_tier_rule())
    clv = graded['clv'] if len(graded) else pd.Series(dtype=float)
    overall = summarize(clv)
    stop = overall['n'] >= STOP_REVIEW_MIN_PICKS and overall['mean'] is not None and overall['mean'] < 0
    summary = {
        'version': VERSION, 'policy': POLICY, 'reviewed_at_utc': clock.isoformat(),
        'recommendation_history': history_summary(history), 'actual_bets': actual_bets,
        'frozen_picks': int(len(graded)), 'clv': overall,
        'headline': list_headlines(root, clock, {
            'value shortlist': graded, 'cagey tier': tier,
            **({'master (live)': new_master} if alone else
               {'strong master (live)': strong, "today's master (shadow)": new_master} if _live_list() == 'strong'
               else {'new master (live)' if _live_list() == 'new' else 'new master (shadow)': new_master,
                     'old master (shadow)' if _live_list() == 'new' else 'old master (live)': master})}),
        'profit': summarize(graded['unit_profit'] if len(graded) else []),
        'stop_review': bool(stop),
        'stop_review_rule': f'>= {STOP_REVIEW_MIN_PICKS} graded picks with mean CLV < 0',
        'clv_by': split_table(graded, 'clv'),
        # Since the release (14 Nov 2026) the new master is live and the old master runs in shadow; both are graded
        # the same way. 'master' is the old master logic (the live master before the release).
        'live_master_list': _live_list(),
        'new_master_picks': int(len(new_master)),
        'new_master': {'clv': summarize(new_master['clv'] if len(new_master) else []),
                       'profit': summarize(new_master['unit_profit'] if len(new_master) else []),
                       'by_labels': {labels: {'clv': summarize(g['clv']), 'profit': summarize(g['unit_profit'])}
                                     for labels, g in (new_master.groupby(new_master['new_master_labels']
                                                                          .fillna('no label'))
                                                       if len(new_master) and 'new_master_labels' in new_master
                                                       else [])},
                       # Context only (the comparison rule never reads it): results by fill-rule tier.
                       'by_tier': {tier: {'clv': summarize(g['clv']), 'profit': summarize(g['unit_profit'])}
                                   for tier, g in (new_master.groupby(new_master['new_master_tier'].fillna('n/a'))
                                                   if len(new_master) and 'new_master_tier' in new_master else [])}},
        **({} if alone else comparison_summary(root, archive, new_master, master, strong, gate_left_out)),
        'cagey_tier_picks': int(len(tier)),
        'cagey_tier': {'clv': summarize(tier['clv'] if len(tier) else []),
                       'profit': summarize(tier['unit_profit'] if len(tier) else [])},
        'both_tiers_clv_by': split_table(both, 'clv', TIER_SPLITS),
        'both_tiers_profit_by': split_table(both, 'unit_profit', TIER_SPLITS),
        **flags,
        'tagged_candidates': {
            'frozen': int(len(tagged)),
            'with_offered_price': int(tagged['offered_decimal_odds'].notna().sum()) if len(tagged) else 0,
            'edge_at_capture_1xbet': summarize(tagged.loc[tagged.bookmaker.eq('1xBet'), 'edge'] if len(tagged) else []),
            'return_at_capture_fair': summarize(tagged['return_at_capture_fair'] if len(tagged) else []),
            'return_at_capture_fair_plus_lines': summarize(
                tagged.loc[tagged.ah_line.astype(float) > 0, 'return_at_capture_fair'] if len(tagged) else []),
            'by_tag': {t: summarize(tagged.loc[tagged[t].eq('yes'), 'return_at_capture_fair'] if len(tagged) else [])
                       for t in TAGS}},
        'correction_monitoring': monitoring_summary(monitoring),
        'totals_line_fallback_review': totals_line_review({'cagey tier': tier, 'master': new_master}),
        # Heads-up vs losses (since 30 Nov 2026; reporting only): each fact against the cagey prediction.
        'master_heads_up_review': master_heads_up.review(new_master),
        # Lucky_Picks (since 7 Dec 2026; display only): graded beside the master over the same runs.
        'lucky_picks': lucky_summary(lucky, new_master),
        # The market ratio's rollback rule (since 7 Dec 2026): ratio master minus the previous master replayed.
        **({'ratio_rollback': ratio_rollback(ratio, ratio_baseline, ratio_runs, 'on'),
            'ratio_by_group': ratio_by_group(ratio)} if ratio_on else {}),
        # Research shortlist no-loss rule against v3 replayed on the same runs (Phase 12 A4; reporting only).
        'research_rule_review': research_rule_review.review(root, archive, observations, records, clock),
        # C6S2 against C6 replayed on the same runs (Phase 12 B8, 8 Dec 2026): the release's rollback rule.
        'research_no_loss_review': research_no_loss_review.review(root, archive, observations, records, clock),
        # Closing coverage (9 Dec 2026; reporting only): graded master and cagey picks of the last 7 days with a
        # Pinnacle close, CLOSING COVERAGE LOW under 80%.
        'closing_coverage': close_coverage({'master': new_master.to_dict('records') if len(new_master) else [],
                                            'cagey tier': tier.to_dict('records') if len(tier) else []}, clock),
        'rejected_observation_files': rejected,
        'note': 'CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, '
                'as clv_report). '
                'Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are '
                'tracked for the narrow-margin hypothesis only; they never change a decision.',
    }
    dest = root / OUTPUT_DIR
    dest.mkdir(parents=True, exist_ok=True)
    write_json(dest / 'summary.json', summary)
    graded.to_csv(dest / 'picks.csv', index=False)
    tagged.to_csv(dest / 'tagged_candidates.csv', index=False)
    tier.to_csv(dest / 'cagey_tier_picks.csv', index=False)
    history.to_csv(dest / 'all_recommendation_generations.csv', index=False)
    # Since the release the live list's graded picks are master_shortlist_picks.csv (the new master, both eras) and
    # the old master logic's are master_shortlist_old_picks.csv (both eras); the shadow-period name is removed.
    new_master.to_csv(dest / GRADED_FILES['new'], index=False)
    lucky.to_csv(dest / LUCKY_GRADED_FILE, index=False)
    if ratio_on:  # the replayed previous master (ratio off): the rollback rule's baseline, kept for audit
        ratio_baseline.to_csv(dest / RATIO_BASELINE_GRADED_FILE, index=False)
    if not alone:  # live "previous": the old and strong masters' graded files stay as last written
        master.to_csv(dest / GRADED_FILES['old'], index=False)
        strong.to_csv(dest / STRONG_GRADED_FILE, index=False)
    (dest / LEGACY_GRADED_NEW_FILE).unlink(missing_ok=True)
    monitoring.to_csv(dest / 'correction_monitoring.csv', index=False)
    (dest / 'report.md').write_text(report(summary), encoding='utf-8')
    return summary


def comparison_summary(root: Path, archive, new_master: pd.DataFrame, master: pd.DataFrame, strong: pd.DataFrame,
                       gate_left_out: pd.DataFrame) -> dict:
    """The live master-vs-shadow sections of the review (every switch but "previous"): the old master's own figures,
    the new-vs-old comparison, release incidents and rollback rule, and the strong master beside today's master."""
    incidents = master_release_incidents(root, archive)
    return {
        'master_picks': int(len(master)),
        'master': {'clv': summarize(master['clv'] if len(master) else []),
                   'profit': summarize(master['unit_profit'] if len(master) else []),
                   'by_price_flag': {flag: {'clv': summarize(g['clv']), 'profit': summarize(g['unit_profit'])}
                                     for flag, g in (master.groupby(master['master_price_flag'].fillna('n/a'))
                                                     if len(master) and 'master_price_flag' in master else [])}},
        'master_comparison': _master_comparison(root, archive, new_master, master),
        'master_release_incidents': incidents,
        'master_rollback': master_rollback(new_master, master,
                                           baseline_missing_runs=incidents['baseline_missing']['runs']),
        'strong_master': strong_master_summary(strong, new_master, gate_left_out)}


def _master_comparison(root: Path, archive, new_master: pd.DataFrame, master: pd.DataFrame) -> dict:
    import master_reconciliation as mr
    return compare_masters(new_master, master, mr.load_config()['live_comparison'],
                           new_master_offer_counts(root, archive))


def master_release_incidents(root: Path, archive) -> dict:
    """Runs with a master release incident, from each archived run summary (selection_summary.json), one per
    generation: the new master failed and the old master was published (NEW MASTER FAILED - OLD MASTER PUBLISHED),
    or the released new master ran without its old-master shadow (comparison baseline missing), whether or not the
    run recorded why."""
    from performance_tracking import load_json, utc
    import master_shortlist as ms
    runs = {ms.NEW_MASTER_FAILED: {}, ms.BASELINE_MISSING: {}}
    for meta, _, _ in sorted(archive, key=lambda item: item[0]['captured_at_utc']):
        info = load_json(Path(root) / 'performance' / 'snapshots' / meta['git_commit_sha'][:16]
                         / 'selection_summary.json', {})
        status = (info.get(ms.RELEASE_STATUS_KEY) or {})
        incident = status.get('status')
        if incident not in runs and (info.get('master_shortlist') or {}).get('version') == ms.VERSION_NEW_LIVE \
                and ms.OLD_SUMMARY_KEY not in info:
            incident = ms.BASELINE_MISSING  # released new master without its shadow, even if unrecorded
        if incident in runs:
            generated = utc(meta['generated_at_utc']).isoformat()
            runs[incident].setdefault(generated, {'generated_at_utc': generated,
                                                  'error': status.get('error') or 'not recorded'})
    out = {}
    for incident, key in ((ms.NEW_MASTER_FAILED, 'new_master_failed'), (ms.BASELINE_MISSING, 'baseline_missing')):
        listed = sorted(runs[incident].values(), key=lambda r: r['generated_at_utc'])
        out[key] = {'status': incident, 'runs': len(listed), 'details': listed}
    failed, missing = out['new_master_failed'], out['baseline_missing']
    out['messages'] = [m for m in (
        f"{ms.NEW_MASTER_FAILED} in {failed['runs']} run{'s' if failed['runs'] != 1 else ''} (latest "
        f"{failed['details'][-1]['generated_at_utc']}: {failed['details'][-1]['error']}): the old master was the live "
        f"list for those runs." if failed['runs'] else None,
        f"Comparison baseline missing in {missing['runs']} run{'s' if missing['runs'] != 1 else ''} (the old master "
        f"shadow failed; latest {missing['details'][-1]['generated_at_utc']}: {missing['details'][-1]['error']}): "
        f"those runs have no old-master picks to compare with." if missing['runs'] else None) if m]
    return out


def _market_ratio_switch() -> str:
    """master_shortlist_config.json market_ratio: "on" (live since 7 Dec 2026) or "off"."""
    from master_shortlist import load_config, RATIO_OFF
    return load_config().get('market_ratio', RATIO_OFF)


def _live_list() -> str:
    """Which master is live: "strong" (the strong-team release, 23 Nov 2026), "new" (the 14 Nov release) or "old"
    (master_shortlist_config.json, live)."""
    from master_shortlist import configured_live
    return configured_live()


ROLLBACK_TRIGGERED = 'ROLLBACK TRIGGERED'
GRADED_FILES = {'new': 'master_shortlist_picks.csv', 'old': 'master_shortlist_old_picks.csv'}
STRONG_GRADED_FILE = 'master_shortlist_strong_picks.csv'  # the strong-team master (shadow, Phase 4c)
LUCKY_GRADED_FILE = 'lucky_picks_picks.csv'  # Lucky_Picks (display only, since 7 Dec 2026)
RATIO_BASELINE_GRADED_FILE = 'master_shortlist_ratio_baseline_picks.csv'  # previous master replayed, ratio off
LEGACY_GRADED_NEW_FILE = 'master_shortlist_new_picks.csv'  # the new master's graded picks while it was in shadow
BASELINE_MISSING_STATUS = 'COMPARISON BASELINE MISSING'


def master_rollback(new: pd.DataFrame, old: pd.DataFrame, live: Optional[str] = None,
                    baseline_missing_runs: int = 0) -> dict:
    """The release's rollback rule (master_shortlist_config.json, release.rollback; docs/plan.md, Phase 5): after at
    least 150 graded matches over at least 3 weeks on each list, new minus old flat-stake return per bet at Pinnacle
    prices, whole kickoff weeks resampled (the live comparison's interval); if the 95% interval is entirely below
    zero, ROLLBACK TRIGGERED. It only reports: nothing switches automatically. Runs whose old master (shadow)
    failed have no comparison baseline: while any exist the status says COMPARISON BASELINE MISSING with their count
    (unless the rule triggered), never an ordinary wait for data."""
    import master_reconciliation as mr
    from master_shortlist import load_config, LIVE_NEW
    rule = load_config()['release']['rollback']
    live = live or _live_list()
    comparison = compare_masters(new, old, {**mr.load_config()['live_comparison'],
                                            'min_graded_matches': rule['min_graded_matches'],
                                            'min_weeks': rule['min_weeks']})
    out = {'rule': rule['rule'], 'live_master_list': live, 'min_graded_matches': rule['min_graded_matches'],
           'min_weeks': rule['min_weeks'], 'new_master': comparison['new_master'],
           'old_master': comparison['live_master'], 'difference': comparison['difference'],
           'interval_95': comparison['interval_95'], 'triggered': False,
           'baseline_missing_runs': int(baseline_missing_runs)}
    if live != LIVE_NEW:
        out.update(status='OLD MASTER LIVE', message='The old master is live (master_shortlist_config.json, live '
                                                     '"old"); the rollback rule does not apply.')
    elif comparison['status'] != 'COMPARED':
        out.update(status='WAITING', message=f"Not triggered: waiting for at least {rule['min_graded_matches']} graded "
                                             f"matches over at least {rule['min_weeks']} weeks on each list.")
    elif comparison['interval_95'][1] < 0:
        lo, hi = comparison['interval_95']
        out.update(status=ROLLBACK_TRIGGERED, triggered=True,
                   message=f"{ROLLBACK_TRIGGERED}: new master minus old master flat-stake return per bet "
                           f"{comparison['difference']:+.2%} (95% interval {lo:+.2%} to {hi:+.2%}, entirely below "
                           f"zero; {comparison['new_master']['graded_matches']} and "
                           f"{comparison['live_master']['graded_matches']} graded matches). Nothing has been switched: "
                           f"Paul decides; rolling back is setting live to \"old\" in master_shortlist_config.json.")
    else:
        lo, hi = comparison['interval_95']
        out.update(status='NOT TRIGGERED', message=f"Not triggered: new minus old {comparison['difference']:+.2%} per "
                                                   f"bet (95% interval {lo:+.2%} to {hi:+.2%}), not entirely below zero.")
    if baseline_missing_runs and live == LIVE_NEW:
        missing = (f"Comparison baseline missing in {baseline_missing_runs} "
                   f"run{'s' if baseline_missing_runs != 1 else ''} (the old master shadow failed)")
        if out['triggered']:
            out['message'] += f' {missing}.'
        else:
            out.update(status=BASELINE_MISSING_STATUS, message=f"{missing}; {out['message'][0].lower()}"
                                                               f"{out['message'][1:]}")
    return out


def new_master_report(summary: dict) -> List[str]:
    """The new master beside the old master (whichever is live), with the comparison and rollback rules' status."""
    if 'master_comparison' not in summary:
        return []
    m, c = summary['new_master'], summary['master_comparison']
    released = summary.get('live_master_list', 'old') == 'new'
    heading = ("## Master shortlist: new master (live since 14 Nov 2026) beside the old master (shadow)" if released
               else "## New master (shadow, fill rule) beside the live master")
    old_name = 'old master' if released else 'live master'
    lines = [heading, '',
             f"Frozen picks: {summary['new_master_picks']}; CLV {_fmt(m['clv'])}; realised profit per bet "
             f"{_fmt(m['profit'])}. {old_name.capitalize()}: {summary.get('master_picks', 0)} frozen picks, realised "
             f"profit per bet {_fmt(summary['master']['profit'])}.", '',
             f"Comparison rule (decided {c['decided']}): {c['rule']}", '']
    if summary.get('master_rollback'):
        r = summary['master_rollback']
        lines += [f"Rollback rule (release, decided by Paul 14 Nov 2026): {r['rule']}", '',
                  f"**Rollback status: {r['status']}.** {r['message']}", '']
    incidents = summary.get('master_release_incidents') or {}
    if incidents:
        lines += [f"Release incidents: new master failed (old master published) in "
                  f"{incidents['new_master_failed']['runs']} runs; comparison baseline missing (old master shadow "
                  f"failed) in {incidents['baseline_missing']['runs']} runs.", '']
    row = lambda name, x: (f"| {name} | {x['graded_matches']} | {x['weeks']} | "
                           + (f"{x['flat_stake_return_per_bet']:+.2%} | {x['hit_rate']:.1%} | {x['average_price']:.2f} |"
                              if x['graded_matches'] else 'n/a | n/a | n/a |'))
    lines += ['| list | graded matches | weeks | flat-stake return per bet | hit rate | average price |',
              '|---|---|---|---|---|---|', row('new master', c['new_master']), row(old_name, c['live_master']), '']
    if c['status'] == 'COMPARED':
        lo, hi = c['interval_95']
        lines.append(f"**New minus {'old' if released else 'live'}:** {c['difference']:+.2%} per bet (95% interval {lo:+.2%} to {hi:+.2%}, "
                     f"{c['weeks_resampled']} weeks resampled): {c['verdict']}.")
    else:
        lines.append(f"**Status:** waiting for at least 150 graded matches over at least 3 weeks on each list "
                     f"({c['verdict']}).")
    o = c.get('new_master_offers') or {}
    if o:
        lines.append(f"Context, new master offers (newest pre-kickoff generation per fixture): {o['offers']} offers "
                     f"on {o['fixtures']} fixtures; included (cagey safe) {o['included']}; labels: both agree "
                     f"{o['both_agree']}, research too optimistic {o['research_too_optimistic']}, research strongly "
                     f"disagrees {o['inspection_flag']}, one view missing {o['one_view_missing']}, no research check "
                     f"{o['no_research_check']}, unvalidated view {o['unvalidated_view']}; no view {o['no_view']}.")
    if m.get('by_tier'):
        lines += ['', 'By tier (context only; the comparison rule never reads it):', '',
                  '| tier | mean CLV (n) | realised profit per bet (n) |', '|---|---|---|']
        lines += [f"| {g} | {_fmt(v['clv'])} | {_fmt(v['profit'])} |" for g, v in m['by_tier'].items()]
    if m.get('by_labels'):
        lines += ['', '| labels | mean CLV (n) | realised profit per bet (n) |', '|---|---|---|']
        lines += [f"| {g} | {_fmt(v['clv'])} | {_fmt(v['profit'])} |" for g, v in m['by_labels'].items()]
    lines.append('')
    return lines


def previous_master_report(summary: dict) -> List[str]:
    """Live "previous" (since 28 Nov 2026): the master's own grading and closing-line value, nothing compared."""
    if summary.get('live_master_list') != 'previous':
        return []
    m = summary.get('new_master') or {}
    lines = ['## Master shortlist: the previous master (the only master list since 28 Nov 2026)', '',
             f"Frozen picks: {summary.get('new_master_picks', 0)}; CLV {_fmt(m.get('clv') or {})}; realised profit per "
             f"bet {_fmt(m.get('profit') or {})}. Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, "
             'then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list '
             'runs, so nothing is compared with it (Paul, 28 Nov 2026).', '']
    for title, key in (('By tier', 'by_tier'), ('By labels', 'by_labels')):
        if m.get(key):
            lines += [f'{title}:', '', '| group | mean CLV (n) | realised profit per bet (n) |', '|---|---|---|']
            lines += [f"| {g} | {_fmt(v['clv'])} | {_fmt(v['profit'])} |" for g, v in m[key].items()]
            lines.append('')
    return lines


def research_gate_lines(review: Optional[dict]) -> List[str]:
    """The research gate's review table, once enough picks are graded."""
    if not review or review['status'] != 'READY FOR REVIEW':
        return []
    pct = lambda v: 'n/a' if v is None else f'{v:.1%}'
    pts = lambda v: 'n/a' if v is None else f'{v:+.1f}'
    row = lambda name, x: (f"| {name} | {x['n']} | {pct(x['observed_no_loss'])} | {pct(x['market_no_loss'])} | "
                           f"{pts(x['difference_points'])} |")
    return ['**Research gate review: ready.** ' + review['review'], '',
            '| group | graded | observed no-loss | market no-loss | observed minus market (points) |',
            '|---|---|---|---|---|', row('picks (research no-loss at least 0.70)', review['picks']),
            row('offers left out only by the gate', review['left_out_by_gate']), '',
            f"Picks minus left-out offers: {pts(review['picks_minus_left_out_points'])} points. Paul keeps or drops "
            'the gate.', '']


def strong_master_report(summary: dict) -> List[str]:
    """The strong-team master (shadow) beside the live master, with its comparison rule's status."""
    m = summary.get('strong_master')
    if not m:
        return []
    c = m['comparison']
    heading = ("## Strong-team master (live since 23 Nov 2026) beside today's master (shadow, the rollback baseline)"
               if m.get('live') else '## Strong-team master (shadow, rule master-strong-team-v1) beside the live master')
    lines = [heading, '',
             f"Frozen picks: {m['picks']}; CLV {_fmt(m['clv'])}; realised profit per bet {_fmt(m['profit'])}. "
             + (f"Graded European picks: {m['european_graded_picks']} (R3 is reviewed at 50)."
                if 'research_gate_review' not in m else
                f"Research gate (research no-loss at least 0.70 on every pick, since 24 Nov 2026): "
                f"{m['research_gate_review']['graded_picks']} graded picks (reviewed at "
                f"{m['research_gate_review']['review_after_graded_picks']})."), '',
             *research_gate_lines(m.get('research_gate_review')),
             *weak_link_lines(m.get('weak_link_review')),
             f"Comparison rule (decided {c['decided']}): {c['rule']}", '']
    row = lambda name, x: (f"| {name} | {x['graded_matches']} | {x['weeks']} | "
                           + (f"{x['flat_stake_return_per_bet']:+.2%} | {x['hit_rate']:.1%} | {x['average_price']:.2f} |"
                              if x['graded_matches'] else 'n/a | n/a | n/a |'))
    lines += ['| list | graded matches | weeks | flat-stake return per bet | hit rate | average price |',
              '|---|---|---|---|---|---|', row('strong master', c['strong_master']),
              row("today's master" if m.get('live') else 'live master', c['live_master']), '']
    if m.get('live') and m.get('rollback'):
        lines += [f"Rollback rule (strong release, decided by Paul 23 Nov 2026): {m['rollback']['rule']}", '',
                  f"**Rollback status: {m['rollback']['status']}.** {m['rollback']['message']}", '']
    if c['status'] == 'COMPARED':
        lo, hi = c['interval_95']
        lines.append(f"**Strong minus live:** {c['difference']:+.2%} per bet (95% interval {lo:+.2%} to {hi:+.2%}, "
                     f"{c['weeks_resampled']} weeks resampled): {c['verdict']}.")
    else:
        lines.append(f"**Status:** waiting for at least {m['min_graded_matches']} graded matches over at least 3 weeks "
                     f"on each list ({c['verdict']}).")
    for title, key in (('By tier', 'by_tier'), ('By market group', 'by_market_group')):
        if m.get(key):
            lines += ['', f'{title} (context only; the comparison rule never reads it):', '',
                      '| group | mean CLV (n) | realised profit per bet (n) |', '|---|---|---|']
            lines += [f"| {g} | {_fmt(v['clv'])} | {_fmt(v['profit'])} |" for g, v in m[key].items()]
    lines.append('')
    return lines


def _fmt(m: dict) -> str:
    if not m.get('n'):
        return 'n/a (0)'
    se = f" ± {1.96 * m['standard_error']:.2%}" if m.get('standard_error') else ''
    return f"{m['mean']:+.2%}{se} (n={m['n']})"


def report(summary: dict) -> str:
    lines = ['# v27/v28 price-edge tracking', '']
    rollback = summary.get('master_rollback') or {}
    if rollback.get('triggered'):  # the release's rollback rule: at the very top, never acted on automatically
        lines += [f"> **{ROLLBACK_TRIGGERED}** (master shortlist): {rollback['message']}", '']
    strong_back = (summary.get('strong_master') or {}).get('rollback') or {}
    ratio_back = summary.get('ratio_rollback') or {}
    if ratio_back.get('triggered'):  # the market ratio's rollback rule (7 Dec 2026), likewise
        lines += [f"> **{ROLLBACK_TRIGGERED}** (master market ratio): {ratio_back['message']}", '']
    if strong_back.get('triggered'):  # the strong release's rollback rule, likewise
        lines += [f"> **{ROLLBACK_TRIGGERED}** (strong-team master): {strong_back['message']}", '']
    no_loss_review = summary.get('research_no_loss_review') or {}
    if no_loss_review.get('triggered'):  # C6S2's rollback rule (8 Dec 2026): at the top, never acted on automatically
        lines += [f"> **{ROLLBACK_TRIGGERED}** (research no-loss model C6S2): {no_loss_review['message']}", '']
    rule_review = summary.get('research_rule_review') or {}
    if rule_review.get('switch_back'):  # the no-loss rule's review: at the top, never acted on automatically
        lines += [f"> **{research_rule_review.SWITCH_BACK}** (research shortlist): {rule_review['message']}", '']
    fallback = summary.get('totals_line_fallback_review') or {}
    if fallback.get('switch_off'):  # the totals-line fallback's review: at the top, never acted on automatically
        lines += [f"> **{TOTALS_FALLBACK_REVIEW}**: {fallback['message']}", '']
    coverage = summary.get('closing_coverage') or {}
    if coverage.get('low'):  # closing coverage (9 Dec 2026): at the top; missing closes stay missing
        lines += [f"> **{COVERAGE_ALARM}**: {coverage['message']} The collector's per-session coverage is in "
                  "`closing_odds/coverage_log.jsonl`.", '']
    for message in (summary.get('master_release_incidents') or {}).get('messages', []):  # release incidents next
        head, _, rest = message.partition(' in ')
        lines += [f"> **{head}** (master shortlist) in {rest}", '']
    if summary.get('headline'):  # closing-line value leads, returns second; per pick and per fixture
        from clv_report import HEADLINE_NOTE, headline_table
        lines += ['## Headline: closing-line value first, returns second', '', *headline_table(summary['headline']), '',
                  HEADLINE_NOTE + " The headline CLV is clv_report's (the Pinnacle close with the margin removed by "
                  "the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with "
                  'the same margin removal, priced from the latest near-kickoff observation after each pick was '
                  'captured, so the two can still differ slightly.', '']
    if coverage:  # every week: the closes the CLV figures stand on
        lines += [f"Closing coverage: {coverage['message']}"
                  + ''.join(f" {name}: {part['with_close']} of {part['graded']}."
                            for name, part in coverage['lists'].items() if part['graded']), '']
    if 'recommendation_history' in summary:
        info=summary['recommendation_history']
        lines += ['## Recommendation history and placed bets', '', info['note'], '',
                  'Latest-view tables below are simulated recommendations, not executed-bet ROI.']
        for source in ('value','cagey'):
            part=info[source]
            lines += [f"{source}: {part['recommendations']} captured recommendations; {part['graded']} graded; "
                      f"{part['distinct_fixtures']} distinct fixtures."]
        lines += ['Actual placed bets: '+summary.get('actual_bets',{}).get('status','NOT_RECORDED'), '']
    if summary.get('cagey_review'):
        lines += [f"> **CAGEY REVIEW**: {summary['correction_only_clv']['n']} graded correction-only value picks with "
                  f"mean CLV {summary['correction_only_clv']['mean']:+.2%}. Recommendation: set "
                  'cagey_correction_enabled to false (this report does not change it).', '']
    if summary.get('cagey_tier_review'):
        roi = summary['cagey_tier_roi']
        lines += [f"> **CAGEY TIER REVIEW**: {roi['n']} graded cagey-tier picks with realised ROI {_fmt(roi)}, interval "
                  'entirely below 0. Recommendation: set cagey_tier_enabled to false (this report does not change it).', '']
    if summary['stop_review']:
        lines += [f"> **STOP REVIEW**: {summary['clv']['n']} graded picks with mean CLV {summary['clv']['mean']:+.2%} "
                  '(below zero). Review the policy before relying on further picks.', '']
    lines += [f"Reviewed {summary['reviewed_at_utc']}. Frozen v27 picks: {summary['frozen_picks']}.", '',
              f"**Mean CLV vs Pinnacle close:** {_fmt(summary['clv'])}. **Flat-stake profit per bet:** {_fmt(summary['profit'])}.",
              f"STOP REVIEW rule: {summary['stop_review_rule']}.", '']
    for column, groups in summary['clv_by'].items():
        lines += [f'## CLV by {column}', '', '| group | mean CLV (n) |', '|---|---|']
        lines += [f'| {k} | {_fmt(v)} |' for k, v in groups.items()] or ['| none | n/a |']
        lines.append('')
    lines += previous_master_report(summary)
    lines += ratio_report(summary)
    lines += lucky_report(summary)
    lines += research_rule_review.markdown(summary.get('research_rule_review'))
    lines += research_no_loss_review.markdown(summary.get('research_no_loss_review'))
    import master_heads_up
    lines += master_heads_up.report_lines(summary.get('master_heads_up_review'))
    released = summary.get('live_master_list', 'old') == 'new'
    if released:  # the live (new) master first, then the old master in shadow
        lines += new_master_report(summary)
    if summary.get('master_picks'):
        m = summary['master']
        lines += [('## Old master (shadow since 14 Nov 2026; master_shortlist_old.csv)'
                   if summary.get('live_master_list', 'old') == 'new' else '## Master shortlist (10 best bets per run)'), '',
                  f"Frozen picks: {summary['master_picks']}; CLV {_fmt(m['clv'])}; realised profit per bet {_fmt(m['profit'])}.",
                  '', '| price flag | mean CLV (n) | realised profit per bet (n) |', '|---|---|---|']
        lines += [f"| {flag} | {_fmt(v['clv'])} | {_fmt(v['profit'])} |" for flag, v in m['by_price_flag'].items()]
        lines.append('')
    if not released:
        lines += new_master_report(summary)
    lines += strong_master_report(summary)
    if 'both_tiers_clv_by' in summary:
        lines += ['## Both tiers (value and cagey)', '',
                  f"Cagey-tier picks frozen: {summary['cagey_tier_picks']}; CLV {_fmt(summary['cagey_tier']['clv'])}; "
                  f"realised profit per bet {_fmt(summary['cagey_tier']['profit'])}. Correction-only value picks: "
                  f"CLV {_fmt(summary['correction_only_clv'])}.",
                  f"Flags: {summary['cagey_review_rule']}; {summary['cagey_tier_review_rule']}.", '']
        by_rule = summary.get('cagey_tier_roi_by_rule') or {}
        if by_rule:
            active = summary.get('cagey_tier_active_rule')
            lines += ['### Cagey-tier realised profit per bet by rule', '',
                      '| rule | all picks | value-priced | below fair |', '|---|---|---|---|']
            lines += [f"| {rule}{' (active)' if rule == active else ''} | {_fmt(r['all'])} | "
                      f"{_fmt(r[PRICE_VALUE])} | {_fmt(r[PRICE_BELOW_FAIR])} |" for rule, r in by_rule.items()]
            lines += ['', 'Only the active rule\'s value-priced picks count toward CAGEY TIER REVIEW.', '']
        for column, groups in summary['both_tiers_clv_by'].items():
            profit = summary['both_tiers_profit_by'].get(column, {})
            lines += [f'### By {column}', '', '| group | mean CLV (n) | realised profit per bet (n) |', '|---|---|---|']
            lines += [f'| {k} | {_fmt(v)} | {_fmt(profit.get(k, {}))} |' for k, v in groups.items()] or ['| none | n/a | n/a |']
            lines.append('')
    lines += totals_line_lines(summary.get('totals_line_fallback_review'))
    t = summary['tagged_candidates']
    lines += ['## Tagged candidates (narrow-margin hypothesis)', '',
              f"Frozen tagged candidates: {t['frozen']} ({t['with_offered_price']} with an offered price).",
              f"1xBet edge vs fair at capture: {_fmt(t['edge_at_capture_1xbet'])}.",
              f"Return at the capture fair price, all tagged lines: {_fmt(t['return_at_capture_fair'])}; "
              f"plus lines only: {_fmt(t['return_at_capture_fair_plus_lines'])}.", '']
    lines += [f"- {k}: {_fmt(v)}" for k, v in t['by_tag'].items()]
    if 'correction_monitoring' in summary:
        lines += [''] + monitoring_report(summary['correction_monitoring'])
    lines += ['', summary['note']]
    return '\n'.join(lines) + '\n'
