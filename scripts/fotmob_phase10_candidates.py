"""Phase 10 step 4: C6 plus one FotMob feature family at a time (research_fotmob_v2), then the combined candidate,
against C6: development first, where one candidate is chosen by the rule, then that candidate on validation once, then
the report (docs/plan.md, Phase 10 step 4; choice rule in evaluation/fotmob_phase10/candidates/choice_rule.md, committed
before any figure).

The research rows come from the harness's own folds (evaluation_harness.evaluate_league, keep C, D and M), with the
run end set in memory to RUN_END (16 Jan 2026, the first holdout day): no match on or after it is forecast, fitted or
read. C6 is the harness's own candidate (low_score_sharpen_candidate) on those rows; each candidate's rates are
research_fotmob_v2.walk_forward on C's rates and its grid C6's own (c6_walk_forward), with features from
fotmob_features.FotmobFeaturesV2 over evaluation_harness.fotmob_feature_builder's store (the committed export; matches
kicking off before the run end; holdout periods dropped).

    python scripts/fotmob_phase10_candidates.py --period development   # every candidate; development.json
    python scripts/fotmob_phase10_candidates.py --period validation    # once, the chosen one; validation.json
    python scripts/fotmob_phase10_candidates.py --report               # report.md from the JSON files

Harness rows are cached in data/feature_cache/fotmob_phase10/ (git-ignored), keyed by the run config and the sha256 of
the files they depend on. Offline: no request to any site.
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
import fotmob_features as ff  # noqa: E402
import research_backtest as rb  # noqa: E402
import research_fotmob_v2 as rf  # noqa: E402
import research_xg as rx  # noqa: E402

OUT = REPO / 'evaluation' / 'fotmob_phase10' / 'candidates'
CACHE = REPO / 'data' / 'feature_cache' / 'fotmob_phase10'
CHOICE_RULE = OUT / 'choice_rule.md'
KEEP = frozenset({'C', 'C6', 'D', 'M'})
V3 = 'slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3'
RUN_END = pd.Timestamp('2026-01-16')
SPLITS = {'development': ('2023-08-01', '2025-07-01'),
          'validation': ('2025-07-01', '2026-01-16')}
TESTS = len(rf.FAMILIES) + 1  # (a): Bonferroni over the six families and the combined candidate
CANDIDATE_ALPHA = 0.05 / TESTS
EVENT_FAMILIES = ('no_loss', 'double_chance', 'narrow')
EUROPEAN_DEVELOPMENT = ('2023-08-01', '2024-07-01')  # the FotMob store's first season to the European development end
EUROPEAN_VALIDATION = ('2024-07-01', '2025-01-21')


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
        raise ValueError('Phase 10 study runs end at the first holdout day')
    return {**cfg, 'end_exclusive': RUN_END.date().isoformat()}, RUN_END


def harness_rows(cfg, workers=None):
    """(records, calib, research) for C, D and M (and C6's inputs) on every match before the run end."""
    files = ['evaluation_harness.py', 'research_backtest.py', 'historical_benchmark.py', 'team_research.py',
             'research_low_score.py', 'research_low_score_sharpen.py', 'research_sharpen.py', 'narrow_margin.py',
             'football_value_pipeline_v2_standalone.py', 'market_implied.py']
    key = hashlib.sha256(json.dumps([cfg, sorted(KEEP)], sort_keys=True).encode()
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
        raise ValueError('A row on or after the run end reached the study')
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps((records, calib, research)))
    return records, calib, research


class Recorder:
    """Wraps the v2 builder; counts any feature match that had not finished before its cutoff (must stay 0)."""

    def __init__(self, v2):
        self.v2, self.late, self.calls = v2, 0, 0
        self.kickoffs = {m.match_id: m.kickoff for m in v2.store.matches}
        self.duration = v2.duration

    def match(self, home, away, league, cutoff, **kw):
        out = self.v2.match(home, away, league, cutoff, **kw)
        self.calls += 1
        moment = ff.utc(cutoff)
        for side in ('home', 'away'):
            team = out[side]
            used = list((team.get('xg') or {}).get('match_ids') or [])
            squad = team.get('squad') or {}
            used += list((squad.get('expected_xi') or {}).get('match_ids') or [])
            self.late += sum(self.kickoffs[i] + self.duration >= moment for i in used)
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


# ---------------------------------------------------------------------------
# Candidate rows
# ---------------------------------------------------------------------------

def candidate_rows(research, low, windows, adjusted, features, name):
    """(records, calib, margins) for one candidate: C6's grid of each window on the candidate's rates."""
    import market_implied as mi
    import research_low_score_sharpen as c6
    records, calib, margins, coverage = [], [], {}, Counter()
    for window in windows:
        for i in window['scored']:
            r = research[i]
            league = r['identity']['league']
            coverage[f"{league}:{'fotmob_features' if features[i] is not None else 'stale_equals_C6'}"] += 1
            try:
                matrix = rb.matrix_value(c6.grid(adjusted[i], low[i], window['slope']))
            except ValueError as exc:
                coverage[f'{league}:{exc}'] += 1
                continue
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {name: matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            outcome = 0 if hg > ag else 1 if hg == ag else 2
            calib.append({'phase': r['identity']['phase'], 'league': league,
                          'fixture_key': r['identity']['fixture_key'], 'candidate': name,
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': outcome})
            ms, ps = mi.margin_distribution(np.asarray(matrix, float))
            margins[r['identity']['fixture_key']] = ([int(m) for m in ms], [float(p) for p in ps])
    return records, calib, margins, coverage


def c6_margins(research, low, windows):
    """C6's margin distribution per scored fixture (the same grid low_score_sharpen_candidate scores)."""
    rates = [r['goal_rates'] for r in research]
    return candidate_rows(research, low, windows, rates, [None] * len(research), 'C6')[2]


# ---------------------------------------------------------------------------
# No-loss events (cagey-events-v1 (b), double chance, narrow)
# ---------------------------------------------------------------------------

def fixture_events(calib, rule):
    """Per fixture: the events, from D (side and lines) and M (synthetic prices) exactly as cagey-events-v1 builds
    them, plus double chance 1X and X2 when M's price with Pinnacle's average margin is in the odds window."""
    by_fixture = {}
    for r in calib:
        if 'cagey' in r and r['candidate'] in ('D', 'M'):
            by_fixture.setdefault(r['fixture_key'], {})[r['candidate']] = (r['cagey'], r['league'])
    low, high = rule['odds_window']['min_exclusive'], rule['odds_window']['max_inclusive']
    out = {}
    for key, f in by_fixture.items():
        if 'D' not in f or 'M' not in f or not np.isfinite(f['D'][0]['margin']):
            continue
        selector, basis = f['D'][0], f['M'][0]
        events = eh.cagey_fixture_events(selector, basis, rule)
        margins = np.asarray(basis['margins'], int)
        probs = np.asarray(basis['margin_probs'], float)
        book_margin = rule['synthetic_ah_margin'][selector['book']]['margin']
        for side, sign in (('home', 1), ('away', -1)):
            fair = float(probs[sign * margins >= 0].sum())
            if fair <= 0:
                continue
            price = 1 / (fair * (1 + book_margin))
            if low < price <= high:
                events.append({'family': 'double_chance', 'side': side, 'k': 0,
                               'y': int(sign * selector['margin'] >= 0)})
        out[key] = {'league': f['D'][1], 'week': selector['week'], 'events': events}
    return out


def event_probability(event, margins):
    ms, ps = np.asarray(margins[0], int), np.asarray(margins[1], float)
    if event['family'] == 'narrow':
        return float(ps[np.abs(ms) <= 1].sum())
    side = ms if event['side'] == 'home' else -ms
    return float(ps[side >= -event['k']].sum())


def events_frame(events, period, margins_by_candidate):
    rows = []
    for key, f in events.items():
        if phase_of(key.split('|')[1]) != period:
            continue
        if not all(key in m for m in margins_by_candidate.values()):
            continue
        for e in f['events']:
            rows.append({'fixture_key': key, 'league': f['league'], 'week': f['week'], 'family': e['family'],
                         'side': e['side'], 'k': e['k'], 'y': e['y'],
                         **{f'p_{c}': event_probability(e, m[key]) for c, m in margins_by_candidate.items()}})
    return pd.DataFrame(rows)


def events_summary(frame, rule, candidate):
    """Per family: slopes (candidate and C6), failing bands (v3's logic), mean forecast and observed rate."""
    rule = {**rule, 'families': list(EVENT_FAMILIES)}
    if frame.empty:
        return {'families': {f: {'events': 0} for f in EVENT_FAMILIES}}
    check = eh.cagey_events_check(frame, rule, candidate, 'C6')
    out = {}
    for family, entry in check['families'].items():
        if not entry.get('events'):
            out[family] = {'events': 0}
            continue
        out[family] = {k: entry[k] for k in ('events', 'fixtures', 'weeks', 'mean_forecast', 'baseline_mean_forecast',
                                             'observed_rate', 'slope', 'baseline_slope', 'slope_passes',
                                             'bands_checked', 'bands_pass')}
        out[family]['failing_bands'] = [{k: b[k] for k in ('band_lower', 'n', 'mean_forecast', 'observed_rate', 'z')}
                                        for b in entry['failing_bands']]
    return {'families': out, 'passes': check['passes']}


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------

def coverage_table(research, features, s):
    table = Counter()
    for r, f in zip(research, features):
        period = phase_of(r['date'])
        if period == 'outside':
            continue
        key = f"{r['fixture_key'].split('|')[0]} {season_of(r['date'])} {period}"
        table[key, 'matches'] += 1
        table[key, 'features'] += f is not None
        table[key, 'fit_rows'] += rf.eligible(f, s)
    return {k: {'matches': table[k, 'matches'], 'features': table[k, 'features'], 'fit_rows': table[k, 'fit_rows']}
            for k in sorted({k for k, _ in table})}


def summary(period, scores, calib, research, features, fits, cfg, name, s, events, margins, alpha=None):
    p = scores.loc[scores.phase == period]
    out = {'period': period, 'dates': SPLITS[period], 'candidate': name, 'families': list(s['families']),
           'coefficients': len(rf.parameters(s)), 'groups': {}}
    for group in eh.GROUPS:
        g = p.loc[p.group == group]
        out['groups'][group] = {'C6_minus_candidate': eh.paired(g, 'C6', name),
                                'M_minus_candidate': eh.paired(g, 'M', name),
                                'M_minus_C6': eh.paired(g, 'M', 'C6')}
    ah = p.loc[p.group == 'AH all']
    out['ah_all_interval_bonferroni'] = bonferroni_interval(ah, 'C6', name, alpha or CANDIDATE_ALPHA)
    rules = eh.calibration_rules(cfg)
    rows = {c: [r for r in calib if r['phase'] == period and r['candidate'] == c] for c in ('C6', name)}
    out['calibration'] = {'candidate_v3_against_C6': eh.calibration_check(rows[name], rules[V3], rows['C6']),
                          'C6_v2': eh.calibration_check(rows['C6'], rules[cfg['calibration_tolerance']['name']]),
                          'candidate_v2': eh.calibration_check(rows[name], rules[cfg['calibration_tolerance']['name']])}
    rule = rules['cagey-events-v1']
    frame = events_frame(events, period, {'C6': margins['C6'], name: margins[name]})
    out['no_loss'] = {'all': events_summary(frame, rule, name), 'leagues': {}}
    out['leagues'] = {}
    for league in rx.LEAGUES:
        out['leagues'][league] = {group: eh.paired(p.loc[(p.group == group) & (p.league == league)], 'C6', name)
                                  for group in eh.GROUPS}
        out['leagues'][league]['M_minus_candidate_ah_all'] = eh.paired(ah.loc[ah.league == league], 'M', name)
        part = frame.loc[frame.league == league] if not frame.empty else frame
        out['no_loss']['leagues'][league] = events_summary(part, rule, name)
    keep = [i for i, r in enumerate(research) if phase_of(r['date']) == period]
    out['features'] = {'research_rows': len(keep), 'with_features': sum(features[i] is not None for i in keep)}
    period_fits = [x for x in fits if phase_of(x['origin']) == period]
    fitted = [x for x in period_fits if x['status'] == 'fitted']
    out['fits'] = {'windows': len(period_fits), 'fitted': len(fitted),
                   'last': period_fits[-1] if period_fits else None}
    out['coverage'] = coverage_table(research, features, s)
    return out


def development_choice(results):
    rows = {}
    for name, dev in results.items():
        a = dev['groups']['AH all']['C6_minus_candidate']
        b = dev['ah_all_interval_bonferroni']
        rows[name] = {'a_development_ah_all_positive_and_clear_bonferroni_7': bool(a and a['mean_gain'] > 0 and b
                                                                                    and b[0] > 0),
                      'c_development_calibration_v3_against_c6':
                          bool(dev['calibration']['candidate_v3_against_C6']['passes']),
                      'development_ah_all_gain': a['mean_gain'] if a else None,
                      'coefficients': dev['coefficients']}
        rows[name]['eligible'] = (rows[name]['a_development_ah_all_positive_and_clear_bonferroni_7']
                                  and rows[name]['c_development_calibration_v3_against_c6'])
    order = lambda n: (rows[n]['development_ah_all_gain'] if rows[n]['development_ah_all_gain'] is not None else -1,
                       -rows[n]['coefficients'])
    eligible = [n for n in rows if rows[n]['eligible']]
    chosen = max(eligible, key=order) if eligible else None
    best = max(rows, key=order)
    return {'candidates': rows, 'chosen': chosen, 'validation_candidate': chosen or best,
            'validation_role': 'deciding' if chosen else 'information only: no candidate passed on development'}


def choice_rule(dev, val):
    choice = dev['choice']
    v = val['candidates'][choice['validation_candidate']]
    b = v['groups']['AH all']['C6_minus_candidate']
    validation = {'b_validation_ah_all_not_negative': bool(b and b['mean_gain'] >= 0),
                  'c_validation_calibration_v3_against_c6': bool(v['calibration']['candidate_v3_against_C6']['passes'])}
    put = bool(choice['chosen'] and all(validation.values()))
    return {'development': choice['candidates'], 'chosen_on_development': choice['chosen'],
            'validation_candidate': choice['validation_candidate'], 'validation_role': choice['validation_role'],
            'validation': validation, 'put_forward': put,
            'next': ("STOP: Paul decides whether to declare it and on which holdout (forward holdout 2 by default)"
                     if put else 'nothing is declared')}


def in_european_holdout(match, cfg) -> bool:
    """A stored match of the locked European holdout (UCL, 21 Jan 2025 to 12 Oct 2026)."""
    e = cfg['european']
    return (match.league_key in e['holdout_competitions']
            and pd.Timestamp(e['holdout_start']).date() <= match.kickoff.date()
            < pd.Timestamp(e['holdout_end_exclusive']).date())


def locked_european(base, cfg):
    """The builder without any stored match of the European holdout: the squad and rest families read every
    competition's lineups and kickoffs, and a locked study reads nothing of a holdout."""
    store = rx.feature_store(base.store, lambda m: not in_european_holdout(m, cfg))
    return ff.FotmobFeatures(store, base._histories, base.config, [], base.aliases)


def european_coverage(store, cfg):
    """UCL/UEL matches stored in the European development and validation periods and how many have fresh FotMob
    windows for both teams (information only: no European candidate is fitted; choice_rule.md). The histories are
    the European results as of the validation end."""
    histories = {league: ff.training_history(league, EUROPEAN_VALIDATION[1], REPO / '.football_cache')
                 for league in ('UCL', 'UEL')}
    base = ff.FotmobFeatures(store, histories, ff.load_config(), [])
    out = {}
    for league in ('UCL', 'UEL'):
        for label, (start, stop) in (('development', EUROPEAN_DEVELOPMENT), ('validation', EUROPEAN_VALIDATION)):
            ms = [m for m in store.matches if m.league_key == league
                  and pd.Timestamp(start, tz='UTC') <= m.kickoff < pd.Timestamp(stop, tz='UTC')]
            fresh = sum(not base.staleness(m.home_team, league, rx.cutoff(m.kickoff.date()))['stale']
                        and not base.staleness(m.away_team, league, rx.cutoff(m.kickoff.date()))['stale']
                        for m in ms)
            out[f'{league} {label}'] = {'stored': len(ms), 'both_fresh': fresh}
    return out


def committed(path):
    rel = path.relative_to(REPO).as_posix()
    logged = subprocess.run(['git', 'log', '-1', '--format=%H', '--', rel], cwd=REPO, capture_output=True, text=True)
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', rel], cwd=REPO, capture_output=True, text=True)
    return bool(logged.stdout.strip()) and not dirty.stdout.strip()


def run(period, workers=None):
    cfg, end = run_config()
    records, calib, research = harness_rows(cfg, workers)
    research, low, windows = eh.c6_walk_forward(research, cfg, end)
    base = locked_european(eh.fotmob_feature_builder(cfg, REPO / '.football_cache', end, False), cfg)
    v2 = ff.FotmobFeaturesV2(base)
    recorder = Recorder(v2)
    values = rf.research_values(research, recorder, base.store)
    r6, k6, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, KEEP)
    phases = {r['fixture_key']: phase_of(r['date']) for r in research}
    events = fixture_events(calib, eh.calibration_rules(cfg)['cagey-events-v1'])
    margins = {'C6': c6_margins(research, low, windows)}
    fit_end = pd.Timestamp(cfg[rf.FIT_END])
    if period == 'development':
        specs = {rf.candidate_name(f): (rf.spec([f]), rf.PRIOR_SD) for f in rf.FAMILIES}
    else:
        dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
        name = dev['choice']['validation_candidate']
        families = dev['candidates'][name]['families']
        specs = {name: (rf.spec(families), rf.PRIOR_SD_COMBINED if name == rf.candidate_name(rf.COMBINED)
                        else rf.PRIOR_SD)}
    out = {'period': period, 'dates': SPLITS[period], 'version': rf.VERSION, 'builder': v2.config['version'],
           'run_end_exclusive': cfg['end_exclusive'], 'shrink': rf.SHRINK, 'min_side_matches': rf.MIN_SIDE_MATCHES,
           'min_matches': rf.MIN_MATCHES, 'prior_sd': rf.PRIOR_SD, 'prior_sd_combined': rf.PRIOR_SD_COMBINED,
           'fit_end': cfg[rf.FIT_END], 'candidates': {}}
    all_fits = {}

    def score(name, s, prior):
        features = rf.candidate_features(values, s)
        adjusted, fits = rf.walk_forward(research, features, s, eh.fold_windows(cfg, end), fit_end, prior)
        rc, kc, mc, cc = candidate_rows(research, low, windows, adjusted, features, name)
        margins[name] = mc
        scores = eh.fixture_scores([*records, *r6, *rc])
        scores['phase'] = scores.fixture_key.map(phases)
        calib_all = [{**r, 'phase': phases.get(r['fixture_key'], 'outside')} for r in [*calib, *k6, *kc]]
        result = summary(period, scores, calib_all, research, features, fits, cfg, name, s, events, margins)
        result['scored_coverage'] = dict(cc)
        result['prior_sd'] = prior
        out['candidates'][name] = result
        all_fits[name] = fits

    for name, (s, prior) in specs.items():
        score(name, s, prior)
    if period == 'development':
        first = development_choice(out['candidates'])
        qualified = [f for f in rf.FAMILIES if first['candidates'][rf.candidate_name(f)]['eligible']]
        out['combined_families'] = qualified
        if len(qualified) >= 2:
            score(rf.candidate_name(rf.COMBINED), rf.spec(qualified), rf.PRIOR_SD_COMBINED)
        out['choice'] = development_choice(out['candidates'])
    fh = pd.Timestamp(cfg['forward_holdout']['start']).date()
    store = base.store
    out['european_coverage'] = european_coverage(store, cfg)
    out['leakage_checks'] = {
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= RUN_END for r in research),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= rx.cutoff(end) for m in store.matches),
        'stored_holdout_matches_read': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                           for m in store.matches),
        'stored_matches_from_forward_holdouts': sum(m.kickoff.date() >= fh for m in store.matches),
        'stored_european_holdout_matches_read': sum(in_european_holdout(m, cfg) for m in store.matches),
        'fits_reading_rows_on_or_after_fit_end': sum(x['fit_rows_last_date'] is not None
                                                     and x['fit_rows_last_date'] >= cfg[rf.FIT_END]
                                                     for fits in all_fits.values() for x in fits),
        'odds_or_market_inputs_read_by_candidate': 0}
    out['feature_calls'] = recorder.calls
    out['fotmob_store'] = {'matches_used': len(store.matches),
                           'export_files_sha256': hashlib.sha256(json.dumps(
                               {k: v for k, v in eh.setup_fingerprint(cfg, REPO / '.football_cache')['parts'].items()
                                if k.startswith('data/fotmob/')}, sort_keys=True).encode()).hexdigest()}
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


def _events_row(label, s):
    cells = []
    for family in EVENT_FAMILIES:
        e = s['families'].get(family) or {}
        if not e.get('events'):
            cells.append('n/a')
            continue
        fail = len(e['failing_bands'])
        cells.append(f"{e['events']}: {e['mean_forecast']:.3f} v {e['observed_rate']:.3f} (C6 "
                     f"{e['baseline_mean_forecast']:.3f}); slope {e['slope']:.2f} (C6 {e['baseline_slope']:.2f})"
                     f"{f'; {fail} failing band(s)' if fail else ''}")
    return f'| {label} | ' + ' | '.join(cells) + ' |'


def report():
    dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
    val = json.loads((OUT / 'validation.json').read_text(encoding='utf-8'))
    rule = json.loads((OUT / 'choice_rule.json').read_text(encoding='utf-8'))
    chosen, shown = rule['chosen_on_development'], rule['validation_candidate']
    yes = lambda x: 'pass' if x else 'fail'
    verdict = (f'passes: {chosen} is put forward; STOP for Paul\'s decision on a declaration' if rule['put_forward']
               else 'fails: nothing is declared')
    lines = ['# Phase 10 step 4: C6 plus FotMob feature families', '',
             'Generated by `scripts/fotmob_phase10_candidates.py --report` from `development.json`, `validation.json` '
             'and `choice_rule.json`. Specification and choice rule: `choice_rule.md`, committed before any figure. '
             'Offline; no holdout, forward holdout or retrospective match was forecast, fitted or read (run end 16 Jan '
             '2026). Log-loss differences are baseline minus candidate: positive means the candidate is better.', '',
             f'**Choice rule: {verdict}.** Chosen on development: {chosen or "none"}. Validation computed once for '
             f"{shown} ({rule['validation_role']}).", '',
             '## Development: every candidate (1 Aug 2023 to 30 Jun 2025)', '',
             '| Candidate | Coefficients | C6 minus candidate, AH all (95%) | Bonferroni interval (7) | Slopes home / away | '
             '(a) | (c-dev) v3 | Eligible |', '| --- | ---: | --- | --- | --- | --- | --- | --- |']
    for name, r in dev['candidates'].items():
        c = rule['development'][name]
        b = r['ah_all_interval_bonferroni']
        lines.append(f"| {name} | {r['coefficients']} | {_gain(r['groups']['AH all']['C6_minus_candidate'])} | "
                     f"{f'{b[0]:+.5f} to {b[1]:+.5f}' if b else 'n/a'} | {_slopes(r['calibration']['candidate_v2'])} | "
                     f"{yes(c['a_development_ah_all_positive_and_clear_bonferroni_7'])} | "
                     f"{yes(c['c_development_calibration_v3_against_c6'])} | {'yes' if c['eligible'] else 'no'} |")
    first = next(iter(dev['candidates'].values()))
    lines += ['', f"C6's development slopes on the same fixtures: {_slopes(first['calibration']['C6_v2'])}. "
              + (f"Combined candidate: built from {', '.join(dev['combined_families'])}." if len(dev.get('combined_families') or []) >= 2
               else 'Combined candidate: not built (eligible families: '
               + (', '.join(dev.get('combined_families') or []) or 'none') + '; it needs at least two).'),
              '', '### Other groups on development (C6 minus candidate)', '',
              '| Candidate | AH draw-sensitive | 1X2 | Over 1.5 | M minus candidate, AH all |', '| --- | --- | --- | --- | --- |']
    for name, r in dev['candidates'].items():
        g = r['groups']
        lines.append(f"| {name} | {_gain(g['AH draw-sensitive']['C6_minus_candidate'])} | "
                     f"{_gain(g['1X2']['C6_minus_candidate'])} | {_gain(g['Over 1.5']['C6_minus_candidate'])} | "
                     f"{_gain(g['AH all']['M_minus_candidate'])} |")
    lines += ['', '### No-loss results on development (candidate against C6 on the same events)', '',
              'Each cell: events, mean forecast v observed rate (C6\'s mean forecast), logistic slope (C6\'s), failing '
              'bands under v3\'s logic. No-loss: cagey-events-v1 (b), the cagey tier\'s side, AH lines priced in '
              '(1.15, 2.00]; double chance: 1X and X2 priced in the same window; narrow: P(|margin| <= 1).', '',
              '| Candidate | No-loss | Double chance | Narrow |', '| --- | --- | --- | --- |']
    for name, r in dev['candidates'].items():
        lines.append(_events_row(name, r['no_loss']['all']))
    v_dev, v_val = dev['candidates'][shown], val['candidates'][shown]
    lines += ['', f'## {shown}: development and validation', '', '| Metric | Development | Validation |',
              '| --- | --- | --- |']
    for group in eh.GROUPS:
        lines.append(f"| C6 minus {shown}, {group} | {_gain(v_dev['groups'][group]['C6_minus_candidate'])} | "
                     f"{_gain(v_val['groups'][group]['C6_minus_candidate'])} |")
    for group in ('AH all', '1X2'):
        lines.append(f"| M minus {shown}, {group} | {_gain(v_dev['groups'][group]['M_minus_candidate'])} | "
                     f"{_gain(v_val['groups'][group]['M_minus_candidate'])} |")
    lines += ['', '| Period | Candidate slopes | C6 slopes | v3 against C6 | bands |', '| --- | --- | --- | --- | --- |']
    for label, p in (('Development', v_dev), ('Validation', v_val)):
        c = p['calibration']
        lines.append(f"| {label} | {_slopes(c['candidate_v2'])} | {_slopes(c['C6_v2'])} | "
                     f"{yes(c['candidate_v3_against_C6']['passes'])} | {yes(c['candidate_v3_against_C6']['bands_pass'])} |")
    lines += ['', f"Validation: (b) AH all not negative {yes(rule['validation']['b_validation_ah_all_not_negative'])}; "
              f"(c-val) calibration v3 against C6 {yes(rule['validation']['c_validation_calibration_v3_against_c6'])}.",
              '', f'### No-loss results, {shown}', '', '| Period | No-loss | Double chance | Narrow |',
              '| --- | --- | --- | --- |', _events_row('Development', v_dev['no_loss']['all']),
              _events_row('Validation', v_val['no_loss']['all']), '',
              f'## By league ({shown})', '',
              '| League | AH all, development | AH all, validation | M minus candidate AH all, validation | '
              'No-loss, validation | Narrow, validation |', '| --- | --- | --- | --- | --- | --- |']
    for league in rx.LEAGUES:
        nl = v_val['no_loss']['leagues'][league]['families']

        def cell(f):
            e = nl.get(f) or {}
            return (f"{e['events']}: {e['mean_forecast']:.3f} v {e['observed_rate']:.3f}, slope {e['slope']:.2f} "
                    f"(C6 {e['baseline_slope']:.2f})" if e.get('events') else 'n/a')
        lines.append(f"| {league} | {_gain(v_dev['leagues'][league]['AH all'])} | "
                     f"{_gain(v_val['leagues'][league]['AH all'])} | "
                     f"{_gain(v_val['leagues'][league]['M_minus_candidate_ah_all'])} | {cell('no_loss')} | "
                     f"{cell('narrow')} |")
    lines += ['', f'## Coverage ({shown}): scored matches with features for both teams', '',
              '| League | Season | Period | Matches | With features | Fit rows (n >= 3) |',
              '| --- | --- | --- | ---: | ---: | ---: |']
    for source in (v_dev, v_val):
        for key, c in source['coverage'].items():
            league, season, period = key.split(' ')
            if period == source['period']:
                lines.append(f"| {league} | {season} | {period} | {c['matches']} | {c['features']} | {c['fit_rows']} |")
    last = v_val['fits']['last'] or {}
    lines += ['', '## Fitted coefficients (development fit, used from 1 Jul 2025)', '',
              ', '.join(f"{k} {last[k]:+.4f} (se {last['se_' + k]:.4f})" for k in last
                        if k.startswith(('alpha_', 'gamma_', 'delta_')) and 'se_' + k in last)
              + f" on {last.get('matches')} matches ({last.get('status')}).", '',
              '## UCL and UEL', '',
              'No European candidate is fitted (choice_rule.md): FotMob starts in 2023/24 and the European development '
              'period ends on 30 Jun 2024. Stored matches and those with fresh windows for both teams:', '',
              '| Competition and period | Stored | Both fresh |', '| --- | ---: | ---: |']
    for key, c in dev['european_coverage'].items():
        lines.append(f"| {key} | {c['stored']} | {c['both_fresh']} |")
    lines += ['', '## Leakage checks (all must be 0)', '']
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
        if not (OUT / 'choice_rule.json').exists():
            rule = choice_rule(*(json.loads((OUT / f'{n}.json').read_text(encoding='utf-8'))
                                 for n in ('development', 'validation')))
            (OUT / 'choice_rule.json').write_text(json.dumps(rule, indent=1) + '\n', encoding='utf-8', newline='\n')
        report()
        return 0
    if not args.period:
        p.error('--period or --report')
    if not committed(CHOICE_RULE):
        p.error('the choice rule (evaluation/fotmob_phase10/candidates/choice_rule.md) is committed before any figure')
    if args.period == 'validation' and not (OUT / 'development.json').exists():
        p.error('development is written first')
    if (OUT / f'{args.period}.json').exists():
        p.error(f'{args.period} is computed once; {args.period}.json already exists')
    run(args.period, args.workers)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
