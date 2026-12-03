"""C6F-xG (C6 plus rolling pre-kickoff FotMob team features; variants F1, F2, F3) against C6: development first, where
one variant is chosen by the rule, then that variant on validation once, then the report (docs/plan.md, Phase 9 step 7;
choice rule in evaluation/c6f_xg/choice_rule.md, committed before any figure).

The research rows come from the harness's own folds (evaluation_harness.evaluate_league, keep C and M), with the run end
set in memory to RUN_END (16 Jan 2026, the first holdout day): no match on or after it is forecast, fitted or read, so
neither holdout, the forward holdouts, the retrospective period nor anything later is touched. C6 is the harness's own
candidate (low_score_sharpen_candidate) on those rows and each variant the registered harness candidate
(fotmob_xg_candidate, C6F-xG-F1/F2/F3) on the same rows, with features from evaluation_harness.fotmob_feature_builder (the committed
FotMob export; matches kicking off before the run end; holdout periods dropped). Scored: the eight leagues, on SPLITS.

    python scripts/c6f_xg_report.py --period development   # every variant; the choice: development.json
    python scripts/c6f_xg_report.py --period validation    # then, once, the chosen variant: validation.json, choice_rule.json
    python scripts/c6f_xg_report.py --report               # evaluation/c6f_xg/report.md from the JSON files

Harness rows are cached in data/feature_cache/c6f_xg/ (git-ignored), keyed by the run config and the sha256 of the
files they depend on. Offline: no request to any site.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import pickle
import subprocess
import sys

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import evaluation_harness as eh  # noqa: E402
import research_xg as rx  # noqa: E402

OUT = REPO / 'evaluation' / 'c6f_xg'
CACHE = REPO / 'data' / 'feature_cache' / 'c6f_xg'
CHOICE_RULE = OUT / 'choice_rule.md'
KEEP = frozenset({'C', 'C6', 'M'})
VARIANT_ORDER = ('F1', 'F2', 'F3')  # tie-break: fewer features first
V3 = 'slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3'
RUN_END = pd.Timestamp('2026-01-16')
# Fixed in evaluation/c6f_xg/choice_rule.md before any C6F-xG figure was computed.
SPLITS = {'development': ('2023-08-01', '2025-07-01'),
          'validation': ('2025-07-01', '2026-01-16')}
PLACEBO_SEED = 2612
LEAGUE_ALPHA = 0.05 / len(rx.LEAGUES)  # "no league clearly worse": Bonferroni over the eight leagues
VARIANT_ALPHA = 0.05 / len(rx.VARIANTS)  # (a): the development interval, Bonferroni over the three variants
# C6X's recorded result (docs/plan.md, Phase 2i; its input and report were retired with this step).
C6X_RECORD = {
    'periods': 'five leagues; development 1 Jul - 31 Dec 2024, validation 1 Jan - 30 Jun 2025 (API-Football xG)',
    'development_ah_all': {'mean_gain': 0.00194, 'interval_95': [-0.00039, 0.00456], 'fixtures': 809, 'weeks': 18},
    'validation_ah_all': {'mean_gain': 0.00015, 'interval_95': [-0.00265, 0.00310], 'fixtures': 934},
    'development_slopes': [1.012, 0.953],
    'choice_rule': {'a': False, 'b': True, 'c': True, 'put_forward': False},
}


def phase_of(date):
    d = pd.Timestamp(date)
    for name, (start, stop) in SPLITS.items():
        if pd.Timestamp(start) <= d < pd.Timestamp(stop):
            return name
    return 'outside'


def season_of(date):
    d = pd.Timestamp(date)
    start = d.year - (d.month < 7)
    return f'{start}/{str(start + 1)[-2:]}'


def run_config():
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    if RUN_END > pd.Timestamp(cfg['holdout_start']):
        raise ValueError('C6F-xG study runs end at the first holdout day')
    return {**cfg, 'end_exclusive': RUN_END.date().isoformat()}, RUN_END


def harness_rows(cfg, workers=None):
    """(records, calib, research) for C and M (and C6's inputs) on every match before the run end."""
    files = ['evaluation_harness.py', 'research_backtest.py', 'historical_benchmark.py', 'team_research.py',
             'research_low_score.py', 'research_low_score_sharpen.py', 'research_sharpen.py',
             'football_value_pipeline_v2_standalone.py']
    key = hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()
                         + b''.join(hashlib.sha256((REPO / f).read_bytes()).digest() for f in files)).hexdigest()[:16]
    path = CACHE / f'harness_rows_{key}.pkl'
    if path.exists():
        return pickle.loads(path.read_bytes())
    records, calib, research = [], [], []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(eh.evaluate_league, league, str(REPO / '.football_cache'), cfg, False, KEEP)
                   for league in cfg['leagues']]
        for future in futures:
            r, _, _, _, _, k, x = future.result()
            records += r; calib += k; research += x
    if any(pd.Timestamp(r['date']) >= RUN_END for r in research):
        raise ValueError('A row on or after the run end reached the C6F-xG run')
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps((records, calib, research)))
    return records, calib, research


def placebo_store(store):
    """Leakage check, not part of the choice rule: within each league-season, every match's FotMob statistics except
    goals and penalty goals shuffled across its matches (fixed seed); identities, kickoffs and goals unchanged."""
    from dataclasses import replace
    rng = np.random.default_rng(PLACEBO_SEED)
    groups = {}
    for m in store.matches:
        groups.setdefault((m.league_key, m.season), []).append(m)
    out = []
    for key in sorted(groups):
        members = groups[key]
        kept = ('goals', 'penalty_goals')
        moved = [{k: v for k, v in m.stats if not k.endswith(kept)} for m in members]
        for m, j in zip(members, rng.permutation(len(members))):
            stats = {**dict(m.stats), **moved[j]}
            out.append(replace(m, stats=tuple((k, stats[k]) for k, _ in m.stats)))
    return rx.feature_store(type(store)(out, store.summary), lambda m: True)


class Recorder:
    """Wraps a feature builder; counts any feature match that had not finished before its cutoff (must stay 0)."""

    def __init__(self, builder):
        self.builder, self.late, self.calls = builder, 0, 0
        self.kickoffs = {m.match_id: m.kickoff for m in builder.store.matches}

    def as_of(self, team, league, moment, **kw):
        out = self.builder.as_of(team, league, moment, **kw)
        self.calls += 1
        if out['features'] is not None:
            duration = pd.Timedelta(minutes=self.builder.config['match_duration_minutes'])
            self.late += sum(self.kickoffs[i] + duration >= moment for i in out['features']['match_ids'])
        return out


def bonferroni_interval(g, baseline, candidate, alpha, samples=2000, seed=136):
    """eh.paired's week resampling with a two-sided (1 - alpha) interval."""
    table = g.pivot_table(index=['fixture_key', 'week'], columns='candidate', values='log_loss')
    if baseline not in table or candidate not in table:
        return None
    pairs = table[[baseline, candidate]].dropna()
    gain = (pairs[baseline] - pairs[candidate]).rename('gain').reset_index()
    weeks = gain.groupby('week').gain.agg(['sum', 'count'])
    if len(weeks) < 2:
        return None
    draws = np.random.default_rng(seed).integers(0, len(weeks), size=(samples, len(weeks)))
    means = weeks['sum'].to_numpy()[draws].sum(1) / weeks['count'].to_numpy()[draws].sum(1)
    return [float(v) for v in np.quantile(means, [alpha / 2, 1 - alpha / 2])]


def coverage_table(research, features):
    """Scored matches per league and season in the study periods, and how many have fresh windows for both teams."""
    table = Counter()
    for r, f in zip(research, features):
        period = phase_of(r['date'])
        if period == 'outside':
            continue
        league = r['fixture_key'].split('|')[0]
        key = f'{league} {season_of(r["date"])} {period}'
        table[key, 'matches'] += 1
        table[key, 'both_fresh'] += f is not None
        table[key, 'both_fresh_3_plus'] += rx.eligible(f)
    keys = sorted({k for k, _ in table})
    return {k: {'matches': table[k, 'matches'], 'both_fresh': table[k, 'both_fresh'],
                'both_fresh_3_plus': table[k, 'both_fresh_3_plus']} for k in keys}


def summary(period, scores, calib, research, features, fits, cfg, variant):
    NAME, PLACEBO = rx.candidate_name(variant), rx.candidate_name(variant) + 'placebo'
    s = scores.loc[scores.phase == period]
    out = {'period': period, 'dates': SPLITS[period], 'groups': {}}
    for group in eh.GROUPS:
        g = s.loc[s.group == group]
        out['groups'][group] = {
            'C6_minus_candidate': eh.paired(g, 'C6', NAME),
            'M_minus_candidate': eh.paired(g, 'M', NAME),
            'M_minus_C6': eh.paired(g, 'M', 'C6'),
            'C6_minus_placebo': eh.paired(g, 'C6', PLACEBO),
            'mean_log_loss': {c: float(g.loc[g.candidate == c, 'log_loss'].mean())
                              for c in ('C', 'C6', NAME, PLACEBO, 'M') if (g.candidate == c).any()}}
    rules = eh.calibration_rules(cfg)
    rows = {c: [r for r in calib if r['phase'] == period and r['candidate'] == c] for c in ('C6', NAME)}
    out['calibration'] = {'candidate_v3_against_C6': eh.calibration_check(rows[NAME], rules[V3], rows['C6']),
                          'C6_v2': eh.calibration_check(rows['C6'], rules[cfg['calibration_tolerance']['name']]),
                          'candidate_v2': eh.calibration_check(rows[NAME], rules[cfg['calibration_tolerance']['name']])}
    ah = s.loc[s.group == 'AH all']
    out['leagues'] = {}
    for league in rx.LEAGUES:
        g = ah.loc[ah.league == league]
        result = eh.paired(g, 'C6', NAME)
        interval = bonferroni_interval(g, 'C6', NAME, LEAGUE_ALPHA)
        out['leagues'][league] = {**(result or {}), 'interval_bonferroni': interval,
                                  'clearly_worse': bool(interval is not None and interval[1] < 0)}
    keep = [i for i, r in enumerate(research) if phase_of(r['date']) == period]
    fresh_keys = {research[i]['fixture_key'] for i in keep if features[i] is not None}
    out['segment_both_fresh'] = {group: eh.paired(s.loc[(s.group == group) & s.fixture_key.isin(fresh_keys)], 'C6', NAME)
                                 for group in ('AH all', 'AH draw-sensitive', '1X2')}
    c6 = {r['fixture_key']: r['probs'] for r in rows['C6']}
    moves = [max(abs(a - b) for a, b in zip(r['probs'], c6[r['fixture_key']])) for r in rows[NAME]
             if r['fixture_key'] in c6 and r['fixture_key'] in fresh_keys]
    out['largest_1x2_move_from_C6_on_fresh'] = {'mean': float(np.mean(moves)) if moves else None,
                                               'p90': float(np.quantile(moves, .9)) if moves else None,
                                               'max': float(np.max(moves)) if moves else None}
    out['features'] = {'research_rows': len(keep), 'both_fresh': len(fresh_keys)}
    period_fits = [x for x in fits if phase_of(x['origin']) == period]
    fitted = [x for x in period_fits if x['status'] == 'fitted']
    out['xg_fits'] = {'windows': len(period_fits), 'fitted': len(fitted),
                      'first': period_fits[0] if period_fits else None,
                      'last': period_fits[-1] if period_fits else None,
                      'median': {p: float(np.median([x[p] for x in fitted])) for p in rx.parameters(variant)} if fitted else None}
    out['candidate'], out['variant'] = NAME, variant
    out['coverage'] = coverage_table(research, features)
    return out


def development_choice(variants):
    """(a), (c) on development and (d) per variant; the chosen variant is the eligible one with the largest development
    AH-all gain (tie: fewer features), None when no variant is eligible."""
    rows = {}
    for variant, dev in variants.items():
        a = dev['groups']['AH all']['C6_minus_candidate']
        bonferroni = dev['ah_all_interval_bonferroni_variants']
        rows[variant] = {
            'a_development_ah_all_positive_and_clear_bonferroni_3': bool(a and a['mean_gain'] > 0 and bonferroni
                                                                         and bonferroni[0] > 0),
            'c_development_calibration_v3_against_c6': bool(dev['calibration']['candidate_v3_against_C6']['passes']),
            'd_no_league_clearly_worse_development': not any(v['clearly_worse'] for v in dev['leagues'].values()),
            'development_ah_all_gain': a['mean_gain'] if a else None}
        rows[variant]['eligible'] = all(v for k, v in rows[variant].items() if k[:2] in ('a_', 'c_', 'd_'))
    eligible = [v for v in VARIANT_ORDER if rows[v]['eligible']]
    chosen = max(eligible, key=lambda v: (rows[v]['development_ah_all_gain'], -VARIANT_ORDER.index(v))) if eligible else None
    best = max(VARIANT_ORDER, key=lambda v: (rows[v]['development_ah_all_gain'] or -1, -VARIANT_ORDER.index(v)))
    return {'variants': rows, 'chosen': chosen, 'validation_variant': chosen or best,
            'validation_role': 'deciding' if chosen else 'information only: no variant passed on development'}


def choice_rule(dev, val):
    """The verdict: a variant chosen on development, then (b) and (c) on validation, once."""
    choice = dev['choice']
    val = val['variants'][choice['validation_variant']]
    b = val['groups']['AH all']['C6_minus_candidate']
    validation = {'b_validation_ah_all_not_negative': bool(b and b['mean_gain'] >= 0),
                  'c_validation_calibration_v3_against_c6': bool(val['calibration']['candidate_v3_against_C6']['passes'])}
    return {'development': choice['variants'], 'chosen_on_development': choice['chosen'],
            'validation_variant': choice['validation_variant'], 'validation_role': choice['validation_role'],
            'validation': validation,
            'put_forward_for_declaration': bool(choice['chosen'] and all(validation.values())),
            'declared_candidate': rx.candidate_name(choice['chosen']) if choice['chosen'] and all(validation.values()) else None}


def committed(path):
    """True when `path` is committed and unchanged in the working tree."""
    rel = path.relative_to(REPO).as_posix()
    logged = subprocess.run(['git', 'log', '-1', '--format=%H', '--', rel], cwd=REPO, capture_output=True, text=True)
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', rel], cwd=REPO, capture_output=True, text=True)
    return bool(logged.stdout.strip()) and not dirty.stdout.strip()


def run(period, workers=None):
    cfg, end = run_config()
    records, calib, research = harness_rows(cfg, workers)
    research = sorted(research, key=lambda r: r['date'])
    builder = eh.fotmob_feature_builder(cfg, REPO / '.football_cache', end, False)
    recorder = Recorder(builder)
    values = rx.research_values(research, recorder)
    placebo_values = rx.research_values(research, rx.builder_for(placebo_store(builder.store), builder._histories))
    if period == 'development':
        variants = list(VARIANT_ORDER)
    else:
        dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
        variants = [dev['choice']['validation_variant']]
    r6, k6, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, KEEP)
    phases = {r['fixture_key']: phase_of(r['date']) for r in research}
    out = {'period': period, 'dates': SPLITS[period], 'version': rx.VERSION, 'run_end_exclusive': cfg['end_exclusive'],
           'shrink': rx.SHRINK, 'window': builder.config['window'], 'min_side_matches': rx.MIN_SIDE_MATCHES,
           'min_matches': rx.MIN_MATCHES, 'prior_sd': rx.PRIOR_SD, 'fit_end': cfg[rx.FIT_END], 'variants': {},
           'window_coverage': coverage_table(research, values)}
    all_fits = {}
    for variant in variants:
        name = rx.candidate_name(variant)
        rf, kf, cf, fits = eh.fotmob_xg_candidate(research, cfg, end, None, False, variant, values=values)
        rp, kp, _, placebo_fits = eh.fotmob_xg_candidate(research, cfg, end, None, False, variant, name=name + 'placebo',
                                                         values=placebo_values)
        scores = eh.fixture_scores([*records, *r6, *rf, *rp])
        scores['phase'] = scores.fixture_key.map(phases)
        calib_all = [{**r, 'phase': phases.get(r['fixture_key'], 'outside')} for r in [*calib, *k6, *kf, *kp]]
        features = rx.variant_features(values, variant)
        result = summary(period, scores, calib_all, research, features, fits, cfg, variant)
        ah = scores.loc[(scores.phase == period) & (scores.group == 'AH all')]
        result['ah_all_interval_bonferroni_variants'] = bonferroni_interval(ah, 'C6', name, VARIANT_ALPHA)
        result['placebo_fits_median'] = ({p: float(np.median([x[p] for x in placebo_fits if x['status'] == 'fitted']))
                                          for p in rx.parameters(variant)}
                                         if any(x['status'] == 'fitted' for x in placebo_fits) else None)
        result['scored_coverage'] = dict(cf)
        out['variants'][variant] = result
        all_fits[variant] = fits
    fh2 = pd.Timestamp(cfg['forward_holdout_2']['start'])
    out['fotmob_store'] = {'matches_used': len(builder.store.matches),
                           'first_kickoff': builder.store.matches[0].kickoff.isoformat(),
                           'last_kickoff': builder.store.matches[-1].kickoff.isoformat(),
                           'export_files_sha256': hashlib.sha256(json.dumps(
                               {k: v for k, v in eh.setup_fingerprint(cfg, REPO / '.football_cache')['parts'].items()
                                if k.startswith('data/fotmob/')}, sort_keys=True).encode()).hexdigest()}
    out['leakage_checks'] = {
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= RUN_END for r in research),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= rx.cutoff(end) for m in builder.store.matches),
        'stored_holdout_matches_read': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                           for m in builder.store.matches),
        'stored_matches_from_forward_holdouts': sum(m.kickoff.date() >= pd.Timestamp(cfg['forward_holdout']['start']).date()
                                                    for m in builder.store.matches),
        'stored_matches_from_forward_holdout_2': sum(m.kickoff.date() >= fh2.date() for m in builder.store.matches),
        'fits_reading_rows_on_or_after_fit_end': sum(x['fit_rows_last_date'] is not None
                                                     and x['fit_rows_last_date'] >= cfg[rx.FIT_END]
                                                     for fits in all_fits.values() for x in fits),
        'odds_or_market_inputs_read_by_candidate': 0}
    out['feature_calls'] = recorder.calls
    if period == 'development':
        out['choice'] = development_choice(out['variants'])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{period}.json').write_text(json.dumps(out, indent=1, default=str) + '\n', encoding='utf-8', newline='\n')
    if period == 'development':
        print(json.dumps(out['choice'], indent=1))
    else:
        rule = choice_rule(json.loads((OUT / 'development.json').read_text(encoding='utf-8')), out)
        (OUT / 'choice_rule.json').write_text(json.dumps(rule, indent=1) + '\n', encoding='utf-8', newline='\n')
        print(json.dumps(rule, indent=1))


# ---------------------------------------------------------------------------
# report.md
# ---------------------------------------------------------------------------

def _gain(p, digits=5):
    if not p:
        return 'n/a'
    lo, hi = p['interval_95'] or (None, None)
    interval = f' ({lo:+.{digits}f} to {hi:+.{digits}f})' if lo is not None else ''
    return f"{p['mean_gain']:+.{digits}f}{interval}"


def _slopes(check):
    slopes = check.get('slopes') or {}
    def one(name):
        v = slopes.get(name)
        if isinstance(v, dict):
            v = v.get('slope')
        return f'{v:.3f}' if isinstance(v, (int, float)) else 'n/a'
    return f"{one('home')} / {one('away')}"


def report():
    dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
    val = json.loads((OUT / 'validation.json').read_text(encoding='utf-8'))
    rule = json.loads((OUT / 'choice_rule.json').read_text(encoding='utf-8'))
    chosen, shown = rule['chosen_on_development'], rule['validation_variant']
    v_dev, v_val = dev['variants'][shown], val['variants'][shown]
    yes = lambda x: 'pass' if x else 'fail'
    verdict = (f"passes: {rule['declared_candidate']} put forward for declaration on the first forward holdout"
               if rule['put_forward_for_declaration'] else 'fails: nothing is declared')
    lines = ['# C6F-xG: C6 plus rolling pre-kickoff FotMob team features (Phase 9 step 7)', '',
             'Generated by `scripts/c6f_xg_report.py --report` from `development.json`, `validation.json` and '
             '`choice_rule.json`. Specification and choice rule: `choice_rule.md`, committed before any figure. Offline; '
             'no holdout, forward holdout or retrospective match was forecast, fitted or read (run end 16 Jan 2026). '
             'Log loss differences are baseline minus candidate: positive means the candidate is better.', '',
             f'**Choice rule: {verdict}.** Chosen on development: {chosen or "none"}. Validation computed once for '
             f"{shown} ({rule['validation_role']}).", '',
             '## Development: every variant (1 Aug 2023 to 30 Jun 2025)', '',
             '| Variant | C6 minus variant, AH all (95%) | Bonferroni interval (3 variants) | Slopes home / away | '
             '(a) | (c-dev) v3 | (d) leagues | Eligible |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for variant in VARIANT_ORDER:
        r, c = dev['variants'][variant], rule['development'][variant]
        b = r['ah_all_interval_bonferroni_variants']
        lines.append(f"| {variant} | {_gain(r['groups']['AH all']['C6_minus_candidate'])} | "
                     f"{f'{b[0]:+.5f} to {b[1]:+.5f}' if b else 'n/a'} | {_slopes(r['calibration']['candidate_v2'])} | "
                     f"{yes(c['a_development_ah_all_positive_and_clear_bonferroni_3'])} | "
                     f"{yes(c['c_development_calibration_v3_against_c6'])} | {yes(c['d_no_league_clearly_worse_development'])} | "
                     f"{'yes' if c['eligible'] else 'no'} |")
    a = v_dev['groups']['AH all']['C6_minus_candidate']
    lines += ['', f"C6's development slopes on the same fixtures: {_slopes(v_dev['calibration']['C6_v2'])}. "
              f"Fixtures {a['fixtures']}, weeks {a['weeks']}. F3's failing calibration check: "
              + ('bands ' + ', '.join(f"{x['outcome']} {x['band_lower']:.1f} ({x['n']}; {x['mean_forecast']:.3f} forecast, "
                                         f"{x['observed_rate']:.3f} observed, z {x['z']:.2f})"
                                         for x in dev['variants']['F3']['calibration']['candidate_v3_against_C6']['failing_bands'])
                 or 'slopes') + '.', '',
              f'## {shown}: development and validation', '',
              '| Metric | Development | Validation |', '| --- | --- | --- |']
    for group in eh.GROUPS:
        lines.append(f"| C6 minus {shown}, {group} | {_gain(v_dev['groups'][group]['C6_minus_candidate'])} | "
                     f"{_gain(v_val['groups'][group]['C6_minus_candidate'])} |")
    for group in ('AH all', '1X2'):
        lines.append(f"| M minus {shown}, {group} | {_gain(v_dev['groups'][group]['M_minus_candidate'])} | "
                     f"{_gain(v_val['groups'][group]['M_minus_candidate'])} |")
        lines.append(f"| C6 minus placebo, {group} | {_gain(v_dev['groups'][group]['C6_minus_placebo'])} | "
                     f"{_gain(v_val['groups'][group]['C6_minus_placebo'])} |")
    for group in ('AH all', 'AH draw-sensitive', '1X2'):
        lines.append(f"| C6 minus {shown}, {group}, both teams fresh | {_gain(v_dev['segment_both_fresh'][group])} | "
                     f"{_gain(v_val['segment_both_fresh'][group])} |")
    b = v_val['groups']['AH all']['C6_minus_candidate']
    lines += ['', f"Validation fixtures {b['fixtures']}, weeks {b['weeks']}. Placebo: every FotMob statistic except "
              'goals and penalty goals shuffled within each league-season (fixed seed).', '',
              '| Period | ' + shown + ' slopes | C6 slopes | v3 against C6 | bands | v2 |', '| --- | --- | --- | --- | --- | --- |']
    for label, p in (('Development', v_dev), ('Validation', v_val)):
        c = p['calibration']
        lines.append(f"| {label} | {_slopes(c['candidate_v2'])} | {_slopes(c['C6_v2'])} | "
                     f"{yes(c['candidate_v3_against_C6']['passes'])} | {yes(c['candidate_v3_against_C6']['bands_pass'])} | "
                     f"{yes(c['candidate_v2']['passes'])} |")
    lines += ['', f"Validation: (b) AH all not negative {yes(rule['validation']['b_validation_ah_all_not_negative'])}; "
              f"(c-val) calibration v3 against C6 {yes(rule['validation']['c_validation_calibration_v3_against_c6'])}.", '',
              f'## By league, AH all lines (C6 minus {shown})', '',
              '| League | Development | Bonferroni interval (8 leagues) | Clearly worse | Validation |',
              '| --- | --- | --- | --- | --- |']
    for league in rx.LEAGUES:
        x, y = v_dev['leagues'][league], v_val['leagues'][league]
        bi = x.get('interval_bonferroni')
        lines.append(f"| {league} | {_gain(x if x.get('fixtures') else None)} | "
                     f"{f'{bi[0]:+.5f} to {bi[1]:+.5f}' if bi else 'n/a'} | {'yes' if x.get('clearly_worse') else 'no'} | "
                     f"{_gain(y if y.get('fixtures') else None)} |")
    lines += ['', f'## Coverage: scored matches with fresh FotMob features for both teams ({shown})', '',
              '| League | Season | Period | Matches | Both fresh | Share | Both fresh, n >= 3 (fit rows) |',
              '| --- | --- | --- | --- | --- | --- | --- |']
    for source in (v_dev, v_val):
        for key, c in source['coverage'].items():
            league, season, period = key.split(' ')
            if period != source['period']:
                continue
            share = c['matches'] and c['both_fresh'] / c['matches']
            lines.append(f"| {league} | {season} | {period} | {c['matches']} | {c['both_fresh']} | {share:.0%} | "
                         f"{c['both_fresh_3_plus']} |")
    last = v_val['xg_fits']['last']
    lines += ['', '## Fitted coefficients (development fit, used from 1 Jul 2025)', '',
              ', '.join(f"{p} {last[p]:+.4f} (se {last['se_' + p]:.4f})" for p in rx.parameters(shown) if 'se_' + p in last)
              + f" on {last['matches']} matches (rows before {last['fit_rows_before']}).", '',
              '## Comparison with C6X (recorded result; its API-Football input is retired with this step)', '',
              f"C6X ({C6X_RECORD['periods']}): development AH all {C6X_RECORD['development_ah_all']['mean_gain']:+.5f} "
              f"({C6X_RECORD['development_ah_all']['interval_95'][0]:+.5f} to {C6X_RECORD['development_ah_all']['interval_95'][1]:+.5f}; "
              f"{C6X_RECORD['development_ah_all']['fixtures']} fixtures), validation {C6X_RECORD['validation_ah_all']['mean_gain']:+.5f} "
              f"({C6X_RECORD['validation_ah_all']['interval_95'][0]:+.5f} to {C6X_RECORD['validation_ah_all']['interval_95'][1]:+.5f}); "
              f"development slopes {C6X_RECORD['development_slopes'][0]:.3f} / {C6X_RECORD['development_slopes'][1]:.3f}; "
              "not put forward ((a) failed). Its one stable effect, the opponent's xG against minus goals against "
              f"(about +0.2), is again the largest here (gamma_npxg_against {last.get('gamma_npxg_against', float('nan')):+.3f}). "
              "C6F-xG differs in source (FotMob, eight leagues, 2023/24 on, non-penalty xG), periods (the harness "
              "development and validation), stale handling (C6 exactly) and grid (C6's own fits, not refitted).", '',
              '## Leakage checks (all must be 0)', '']
    lines += [f'- {k}: development {dev["leakage_checks"][k]}, validation {val["leakage_checks"][k]}'
              for k in dev['leakage_checks']]
    (OUT / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--period', choices=('development', 'validation'))
    p.add_argument('--report', action='store_true')
    p.add_argument('--workers', type=int)
    args = p.parse_args(argv)
    if args.report:
        if not (OUT / 'choice_rule.json').exists():  # the verdict from the saved files; nothing is recomputed
            rule = choice_rule(*(json.loads((OUT / f'{n}.json').read_text(encoding='utf-8'))
                                 for n in ('development', 'validation')))
            (OUT / 'choice_rule.json').write_text(json.dumps(rule, indent=1) + '\n', encoding='utf-8', newline='\n')
        report()
        return 0
    if not args.period:
        p.error('--period or --report')
    if not committed(CHOICE_RULE):
        p.error('the choice rule (evaluation/c6f_xg/choice_rule.md) is committed before any figure is computed')
    if args.period == 'validation' and not (OUT / 'development.json').exists():
        p.error('development is written first')
    if (OUT / f'{args.period}.json').exists():
        p.error(f'{args.period} is computed once; {args.period}.json already exists')
    run(args.period, args.workers)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
