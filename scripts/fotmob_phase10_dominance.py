"""Phase 10 follow-up: F-dominance as a separate candidate after step 4's figures were read (docs/plan.md, Phase 10;
specification and choice rule in evaluation/fotmob_phase10/dominance/choice_rule.md, committed before any figure).

C6F2-dominance, and C6F2-xg+dominance only when C6F2-dominance is eligible, against C6 on the same harness rows, folds,
grid and periods as step 4 (scripts/fotmob_phase10_candidates.py, whose functions it reuses), with the Bonferroni count
at 8. C6F2-xg is scored again on development as a reproducibility check (its figures must equal step 4's); its
eligibility and outcome are step 4's. Step 4's results are never changed or added to.

    python scripts/fotmob_phase10_dominance.py --period development   # development.json, with the choice
    python scripts/fotmob_phase10_dominance.py --period validation    # once, only when the rule asks for it
    python scripts/fotmob_phase10_dominance.py --report               # report.md

Offline: no request to any site; the harness rows come from step 4's cache when it is current.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import fotmob_features as ff  # noqa: E402
import fotmob_phase10_candidates as pc  # noqa: E402
import research_fotmob_v2 as rf  # noqa: E402
import research_xg as rx  # noqa: E402

OUT = REPO / 'evaluation' / 'fotmob_phase10' / 'dominance'
STEP4 = REPO / 'evaluation' / 'fotmob_phase10' / 'candidates'
CHOICE_RULE = OUT / 'choice_rule.md'
TESTS = 8  # step 4's rule with F-dominance as a seventh family: seven families and the combined candidate
ALPHA = 0.05 / TESTS
XG = rf.candidate_name('xg')
DOMINANCE = rf.candidate_name('dominance')
COMBINED = 'C6F2-xg+dominance'
FAMILIES_READ = ('xg', 'dominance')  # the builder families the follow-up reads
SPECS = {XG: (('xg',), rf.PRIOR_SD), DOMINANCE: (('dominance',), rf.PRIOR_SD),
         COMBINED: (('xg', 'dominance'), rf.PRIOR_SD_COMBINED)}


def step4():
    """Step 4's development figures and choice (read only, never written)."""
    dev = json.loads((STEP4 / 'development.json').read_text(encoding='utf-8'))
    rule = json.loads((STEP4 / 'choice_rule.json').read_text(encoding='utf-8'))
    return dev, rule


def follow_up_row(result):
    a = result['groups']['AH all']['C6_minus_candidate']
    b = result['ah_all_interval_bonferroni']
    row = {'a_development_ah_all_positive_and_clear_bonferroni_8': bool(a and a['mean_gain'] > 0 and b and b[0] > 0),
           'c_development_calibration_v3_against_c6': bool(result['calibration']['candidate_v3_against_C6']['passes']),
           'development_ah_all_gain': a['mean_gain'] if a else None,
           'coefficients': result['coefficients']}
    row['eligible'] = row['a_development_ah_all_positive_and_clear_bonferroni_8'] and \
        row['c_development_calibration_v3_against_c6']
    return row


def choice(results):
    """The follow-up choice (choice_rule.md): C6F2-xg with step 4's eligibility and gain, the follow-up candidates
    with (a) at 1 - 0.05/8 and (c-dev); the largest development gain among the eligible, fewer coefficients on a tie."""
    dev4, rule4 = step4()
    xg4 = dev4['candidates'][XG]
    xg_gain4 = xg4['groups']['AH all']['C6_minus_candidate']['mean_gain']
    rescored = results[XG]['groups']['AH all']['C6_minus_candidate']['mean_gain']
    rows = {XG: {'eligible': bool(rule4['development'][XG]['eligible']), 'development_ah_all_gain': xg_gain4,
                 'coefficients': xg4['coefficients'], 'source': 'step 4 (eligibility at 1 - 0.05/7, as read)',
                 'rescored_development_ah_all_gain': rescored,
                 'reproduces_step_4': abs(rescored - xg_gain4) < 1e-12,
                 'bonferroni_8_interval_information_only': results[XG]['ah_all_interval_bonferroni']}}
    for name in (DOMINANCE, COMBINED):
        if name in results:
            rows[name] = follow_up_row(results[name])
    order = lambda n: (rows[n]['development_ah_all_gain'] if rows[n]['development_ah_all_gain'] is not None else -1,
                       -rows[n]['coefficients'])
    eligible = [n for n in rows if rows[n]['eligible']]
    chosen = max(eligible, key=order) if eligible else None
    follow_up_eligible = [n for n in eligible if n != XG]
    if chosen and chosen != XG:
        validation, role = chosen, 'deciding'
    elif not follow_up_eligible:
        validation, role = DOMINANCE, 'information only: no follow-up candidate passed on development'
    else:
        validation, role = None, f'not computed: {XG} keeps the largest development gain'
    return {'candidates': rows, 'chosen': chosen, 'validation_candidate': validation, 'validation_role': role}


def choice_rule(dev, val):
    c = dev['choice']
    out = {'development': c['candidates'], 'chosen_on_development': c['chosen'],
           'validation_candidate': c['validation_candidate'], 'validation_role': c['validation_role']}
    if c['chosen'] == XG or not c['chosen']:
        out.update(validation=None if val is None else _validation(val, c['validation_candidate']),
                   put_forward=None,
                   next=f'{XG} remains the step 4 candidate; STOP for Paul (declaration decision unchanged)')
        return out
    v = _validation(val, c['chosen'])
    put = all(v.values())
    out.update(validation=v, put_forward=c['chosen'] if put else None,
               next=(f'{c["chosen"]} is put forward in place of {XG}; STOP: Paul decides whether to declare it and on '
                     'which holdout (forward holdout 2 by default)') if put else
               f'{c["chosen"]} failed validation; {XG} remains the step 4 candidate; STOP for Paul')
    return out


def _validation(val, name):
    v = val['candidates'][name]
    b = v['groups']['AH all']['C6_minus_candidate']
    return {'b_validation_ah_all_not_negative': bool(b and b['mean_gain'] >= 0),
            'c_validation_calibration_v3_against_c6': bool(v['calibration']['candidate_v3_against_C6']['passes'])}


def run(period, workers=None):
    cfg, end = pc.run_config()
    records, calib, research = pc.harness_rows(cfg, workers)
    research, low, windows = eh.c6_walk_forward(research, cfg, end)
    base = pc.locked_european(eh.fotmob_feature_builder(cfg, REPO / '.football_cache', end, False), cfg)
    v2 = ff.FotmobFeaturesV2(base)
    recorder = pc.Recorder(v2)
    values = rf.research_values(research, recorder, base.store, families=FAMILIES_READ)
    r6, k6, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, pc.KEEP)
    phases = {r['fixture_key']: pc.phase_of(r['date']) for r in research}
    events = pc.fixture_events(calib, eh.calibration_rules(cfg)['cagey-events-v1'])
    margins = {'C6': pc.c6_margins(research, low, windows)}
    fit_end = pd.Timestamp(cfg[rf.FIT_END])
    out = {'period': period, 'dates': pc.SPLITS[period], 'version': rf.VERSION, 'builder': v2.config['version'],
           'run_end_exclusive': cfg['end_exclusive'], 'bonferroni_tests': TESTS, 'shrink': rf.SHRINK,
           'min_side_matches': rf.MIN_SIDE_MATCHES, 'min_matches': rf.MIN_MATCHES, 'prior_sd': rf.PRIOR_SD,
           'prior_sd_combined': rf.PRIOR_SD_COMBINED, 'fit_end': cfg[rf.FIT_END], 'candidates': {}}
    all_fits = {}

    def score(name):
        families, prior = SPECS[name]
        s = rf.spec(families)
        features = rf.candidate_features(values, s)
        adjusted, fits = rf.walk_forward(research, features, s, eh.fold_windows(cfg, end), fit_end, prior)
        rc, kc, mc, cc = pc.candidate_rows(research, low, windows, adjusted, features, name)
        margins[name] = mc
        scores = eh.fixture_scores([*records, *r6, *rc])
        scores['phase'] = scores.fixture_key.map(phases)
        calib_all = [{**r, 'phase': phases.get(r['fixture_key'], 'outside')} for r in [*calib, *k6, *kc]]
        result = pc.summary(period, scores, calib_all, research, features, fits, cfg, name, s, events, margins,
                            alpha=ALPHA)
        result['scored_coverage'] = dict(cc)
        result['prior_sd'] = prior
        out['candidates'][name] = result
        all_fits[name] = fits

    if period == 'development':
        score(XG)
        score(DOMINANCE)
        if follow_up_row(out['candidates'][DOMINANCE])['eligible']:
            score(COMBINED)
        out['choice'] = choice(out['candidates'])
    else:
        dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
        name = dev['choice']['validation_candidate']
        if not name:
            raise SystemExit('The rule computes no validation for the follow-up')
        score(name)
    fh = pd.Timestamp(cfg['forward_holdout']['start']).date()
    store = base.store
    out['leakage_checks'] = {
        'feature_matches_not_finished_before_cutoff': recorder.late,
        'research_rows_on_or_after_run_end': sum(pd.Timestamp(r['date']) >= pc.RUN_END for r in research),
        'stored_matches_on_or_after_run_end': sum(m.kickoff >= rx.cutoff(end) for m in store.matches),
        'stored_holdout_matches_read': sum(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout'
                                           for m in store.matches),
        'stored_matches_from_forward_holdouts': sum(m.kickoff.date() >= fh for m in store.matches),
        'stored_european_holdout_matches_read': sum(pc.in_european_holdout(m, cfg) for m in store.matches),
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
    dev = out if period == 'development' else json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
    val = out if period == 'validation' else None
    if period == 'validation' or dev['choice']['validation_candidate'] is None:
        rule = choice_rule(dev, val)
        (OUT / 'choice_rule.json').write_text(json.dumps(rule, indent=1) + '\n', encoding='utf-8', newline='\n')
        print(json.dumps(rule, indent=1))
    else:
        print(json.dumps(out['choice'], indent=1))


# ---------------------------------------------------------------------------
# report.md
# ---------------------------------------------------------------------------

def report():
    dev = json.loads((OUT / 'development.json').read_text(encoding='utf-8'))
    val_path = OUT / 'validation.json'
    val = json.loads(val_path.read_text(encoding='utf-8')) if val_path.exists() else None
    rule = json.loads((OUT / 'choice_rule.json').read_text(encoding='utf-8'))
    yes = lambda x: 'pass' if x else 'fail'
    rows = rule['development']
    lines = ['# Phase 10 follow-up: F-dominance (C6 plus dominance against result and expected points)', '',
             'Generated by `scripts/fotmob_phase10_dominance.py --report`. Specification and choice rule: '
             '`choice_rule.md`, committed before any figure. A separate follow-up after step 4\'s figures were read: '
             'step 4\'s results (`../candidates/report.md`) are unchanged and nothing here is added to them. Offline; '
             'no holdout, forward holdout or retrospective match was forecast, fitted or read (run end 16 Jan 2026). '
             'Log-loss differences are baseline minus candidate: positive means the candidate is better.', '',
             f"**Outcome: {rule['next']}.** Chosen on development: {rule['chosen_on_development'] or 'none'}. "
             f"Validation: {rule['validation_candidate'] or 'not computed'} ({rule['validation_role']}).", '',
             '## Development (1 Aug 2023 to 30 Jun 2025)', '',
             '| Candidate | Coefficients | C6 minus candidate, AH all (95%) | Bonferroni interval (8) | '
             'Slopes home / away | (a) | (c-dev) v3 | Eligible |', '| --- | ---: | --- | --- | --- | --- | --- | --- |']
    for name, r in dev['candidates'].items():
        c = rows[name]
        b = r['ah_all_interval_bonferroni']
        a_cell = (yes(c['a_development_ah_all_positive_and_clear_bonferroni_8']) if name != XG
                  else 'step 4: pass')
        c_cell = yes(c['c_development_calibration_v3_against_c6']) if name != XG else 'step 4: pass'
        lines.append(f"| {name} | {r['coefficients']} | {pc._gain(r['groups']['AH all']['C6_minus_candidate'])} | "
                     f"{f'{b[0]:+.5f} to {b[1]:+.5f}' if b else 'n/a'} | {pc._slopes(r['calibration']['candidate_v2'])} | "
                     f"{a_cell} | {c_cell} | {'yes' if c['eligible'] else 'no'} |")
    xg = rows[XG]
    first = next(iter(dev['candidates'].values()))
    lines += ['', f"C6's development slopes on the same fixtures: {pc._slopes(first['calibration']['C6_v2'])}. "
              f"{XG} rescored on the schema 4 export: AH-all gain {xg['rescored_development_ah_all_gain']:+.5f} "
              f"against step 4's {xg['development_ah_all_gain']:+.5f} "
              f"({'reproduced' if xg['reproduces_step_4'] else 'NOT REPRODUCED'}); its eligibility is step 4's, and its "
              'interval at 1 - 0.05/8 is information only. '
              + (f'{COMBINED} built (C6F2-dominance eligible).' if COMBINED in dev['candidates'] else
                 f'{COMBINED} not built (C6F2-dominance not eligible).'),
              '', '### Other groups on development (C6 minus candidate)', '',
              '| Candidate | AH draw-sensitive | 1X2 | Over 1.5 | M minus candidate, AH all |', '| --- | --- | --- | --- | --- |']
    for name, r in dev['candidates'].items():
        g = r['groups']
        lines.append(f"| {name} | {pc._gain(g['AH draw-sensitive']['C6_minus_candidate'])} | "
                     f"{pc._gain(g['1X2']['C6_minus_candidate'])} | {pc._gain(g['Over 1.5']['C6_minus_candidate'])} | "
                     f"{pc._gain(g['AH all']['M_minus_candidate'])} |")
    lines += ['', '### No-loss results on development (candidate against C6 on the same events)', '',
              'Each cell: events, mean forecast v observed rate (C6\'s mean forecast), logistic slope (C6\'s), failing '
              'bands under v3\'s logic. No-loss: cagey-events-v1 (b); double chance: 1X and X2 priced in (1.15, 2.00]; '
              'narrow: P(|margin| <= 1).', '', '| Candidate | No-loss | Double chance | Narrow |', '| --- | --- | --- | --- |']
    for name, r in dev['candidates'].items():
        lines.append(pc._events_row(name, r['no_loss']['all']))
    for name in [n for n in (DOMINANCE, COMBINED) if n in dev['candidates']]:
        d = dev['candidates'][name]
        lines += ['', f'## By league, development ({name})', '',
                  '| League | AH all | M minus candidate, AH all | No-loss | Narrow |', '| --- | --- | --- | --- | --- |']
        for league in rx.LEAGUES:
            nl = d['no_loss']['leagues'][league]['families']

            def cell(f):
                e = nl.get(f) or {}
                return (f"{e['events']}: {e['mean_forecast']:.3f} v {e['observed_rate']:.3f}, slope {e['slope']:.2f} "
                        f"(C6 {e['baseline_slope']:.2f})" if e.get('events') else 'n/a')
            lines.append(f"| {league} | {pc._gain(d['leagues'][league]['AH all'])} | "
                         f"{pc._gain(d['leagues'][league]['M_minus_candidate_ah_all'])} | {cell('no_loss')} | "
                         f"{cell('narrow')} |")
        last = d['fits']['last'] or {}
        lines += ['', f'Last development-period fit ({name}): '
                  + ', '.join(f"{k} {last[k]:+.4f} (se {last['se_' + k]:.4f})" for k in last
                              if k.startswith(('alpha_', 'gamma_', 'delta_')) and 'se_' + k in last)
                  + f" on {last.get('matches')} matches ({last.get('status')})."]
    if val is not None:
        shown = rule['validation_candidate']
        v_dev, v_val = dev['candidates'][shown], val['candidates'][shown]
        lines += ['', f'## {shown}: validation (1 Jul 2025 to 15 Jan 2026, once; {rule["validation_role"]})', '',
                  '| Metric | Development | Validation |', '| --- | --- | --- |']
        for group in eh.GROUPS:
            lines.append(f"| C6 minus {shown}, {group} | {pc._gain(v_dev['groups'][group]['C6_minus_candidate'])} | "
                         f"{pc._gain(v_val['groups'][group]['C6_minus_candidate'])} |")
        lines += ['', '| Period | Candidate slopes | C6 slopes | v3 against C6 |', '| --- | --- | --- | --- |']
        for label, p in (('Development', v_dev), ('Validation', v_val)):
            c = p['calibration']
            lines.append(f"| {label} | {pc._slopes(c['candidate_v2'])} | {pc._slopes(c['C6_v2'])} | "
                         f"{yes(c['candidate_v3_against_C6']['passes'])} |")
        v = rule['validation']
        lines += ['', f"Validation: (b) AH all not negative {yes(v['b_validation_ah_all_not_negative'])}; (c-val) "
                  f"calibration v3 against C6 {yes(v['c_validation_calibration_v3_against_c6'])}.", '',
                  '| Period | No-loss | Double chance | Narrow |', '| --- | --- | --- | --- |',
                  pc._events_row('Development', v_dev['no_loss']['all']),
                  pc._events_row('Validation', v_val['no_loss']['all']), '',
                  f'### By league, validation ({shown})', '', '| League | AH all | No-loss |', '| --- | --- | --- |']
        for league in rx.LEAGUES:
            e = v_val['no_loss']['leagues'][league]['families'].get('no_loss') or {}
            lines.append(f"| {league} | {pc._gain(v_val['leagues'][league]['AH all'])} | "
                         + (f"{e['events']}: {e['mean_forecast']:.3f} v {e['observed_rate']:.3f}" if e.get('events')
                            else 'n/a') + ' |')
    d = dev['candidates'][DOMINANCE]
    lines += ['', f'## Coverage ({DOMINANCE}, development): matches with features for both teams', '',
              '| League | Season | Matches | With features | Fit rows (n >= 3) |', '| --- | --- | ---: | ---: | ---: |']
    for key, c in d['coverage'].items():
        league, season, period = key.split(' ')
        if period == 'development':
            lines.append(f"| {league} | {season} | {c['matches']} | {c['features']} | {c['fit_rows']} |")
    lines += ['', '## Leakage checks (all must be 0)', '']
    lines += [f'- {k}: development {dev["leakage_checks"][k]}'
              + (f', validation {val["leakage_checks"][k]}' if val else '') for k in dev['leakage_checks']]
    (OUT / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--period', choices=('development', 'validation'))
    p.add_argument('--report', action='store_true')
    p.add_argument('--workers', type=int)
    args = p.parse_args(argv)
    if args.report:
        report()
        return 0
    if not args.period:
        p.error('--period or --report')
    if not pc.committed(CHOICE_RULE):
        p.error('the choice rule (evaluation/fotmob_phase10/dominance/choice_rule.md) is committed before any figure')
    if args.period == 'validation' and not (OUT / 'development.json').exists():
        p.error('development is written first')
    if (OUT / f'{args.period}.json').exists():
        p.error(f'{args.period} is computed once; {args.period}.json already exists')
    run(args.period, args.workers)
    return 0


if __name__ == '__main__':
    sys.exit(main())
