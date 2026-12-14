"""Release gate by version (docs/release-gate.md): release-gate-v2 (Paul, 14 Dec 2026, from PR #326) in the harness,
release-gate-v1 kept for every earlier declaration, and v2's decisions reproducing PR #326's tables."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

import evaluation_harness as eh
import release_gate as rg

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(REPO / 'scripts'))
CFG = json.loads((REPO / 'evaluation_harness_config.json').read_text(encoding='utf-8'))
STUDY = REPO / 'evaluation' / 'gate_false_fail'


def priced(home):
    return {'PSH': 2.1, 'PSD': 3.4, 'PSA': 3.6, 'P>2.5': 1.95, 'P<2.5': 1.95, 'AHh': -0.25, 'PAHH': 1.95,
            'PAHA': 1.97, 'B365H': 1 / (home * 1.05), 'B365D': 1 / (.27 * 1.05), 'B365A': 1 / ((.73 - home) * 1.05),
            'B365>2.5': 1.9, 'B365<2.5': 1.9, 'B365AHH': 1.9, 'B365AHA': 1.95}


def flattened(matrix, t=.8):
    out = np.power(np.maximum(matrix, 1e-300), t)
    return out / out.sum()


def synthetic(n_weeks=10, per_week=40, seed=7, phase='holdout', truth_is_candidate=True, t=.8):
    """A holdout of real Bet365-priced grids: M's grid draws each score, C6 forecasts with it (calibrated by
    construction) and C with a flattened copy; calib rows as the harness writes them under a release-gate-v2 run."""
    import research_backtest as rb
    rng = np.random.default_rng(seed)
    cfg = {**CFG, eh.GATE_MARGINS: ['C6', 'C']}
    records, calib = [], []
    i = 0
    while i < n_weeks * per_week:
        prices = eh.book_prices(priced(float(rng.uniform(.36, .50))), 'bet365')
        try:
            m = eh.market_matrix(prices)
        except ValueError:
            continue
        flat = flattened(m, t)
        cell = rng.choice(m.size, p=m.ravel() / m.sum())
        hg, ag = np.unravel_index(cell, m.shape)
        week = f'2026-W{i // per_week + 10:02d}'
        identity = {'league': ('Eredivisie', 'EPL')[i % 2], 'date': '2026-03-01', 'week': week,
                    'fixture_key': f'f{i}', 'phase': phase}
        grids = {'C6': m, 'C': flat} if truth_is_candidate else {'C6': flat, 'C': m}
        records.extend(rb.score_fixture(identity, grids, int(hg), int(ag)))
        base = {'phase': phase, 'league': identity['league'], 'fixture_key': identity['fixture_key'],
                'probs': [.4, .3, .3], 'outcome': 0}
        calib.append({**base, 'candidate': 'M',
                      'cagey': eh.cagey_inputs(m, prices, 'bet365', week, int(hg) - int(ag))})
        for cand, grid in grids.items():
            calib.append({**base, 'candidate': cand, **eh.gate_margins(cfg, cand, grid)})
        i += 1
    return records, calib


class VersionTest(unittest.TestCase):
    def test_every_version_is_configured_and_v2s_state_pr326s_thresholds(self):
        block = rg.gates(CFG)
        self.assertEqual(block['current'], rg.V21)
        self.assertEqual(list(block['versions']), [rg.V1, rg.V2, rg.V21])
        gate21 = rg.gate(rg.V21, CFG)
        self.assertEqual({k: gate21['calibration'][k] for k in rg.V21_SLOPE}, rg.V21_SLOPE)
        self.assertEqual(rg.V21_SLOPE, {'slope_measurable_max_width': 0.5, 'relative_slope_min': 0.8,
                                        'relative_slope_max': 1.25})
        self.assertEqual(gate21['applies_from'], '2026-12-15')
        for key in ('events', 'log_loss', 'claims', 'picks'):
            self.assertEqual(gate21[key], rg.gate(rg.V2, CFG)[key], key)
        changed = json.loads(json.dumps(CFG))
        changed['release_gates']['versions'][rg.V21]['calibration']['relative_slope_max'] = 1.5
        with self.assertRaisesRegex(ValueError, "slope fix differs"):
            rg.gate(rg.V21, changed)
        gate = rg.gate(rg.V2, CFG)
        self.assertEqual({k: gate['calibration'][k] for k in rg.PR326}, rg.PR326)
        self.assertTrue(gate['calibration']['slope_relative_to_baseline'])
        self.assertEqual(gate['log_loss']['metric'], 'AH all')
        self.assertEqual(gate['log_loss']['non_inferiority_margin'], 0.0)
        self.assertEqual(gate['applies_from'], '2026-12-14')
        self.assertEqual(set(gate['claims']), set(rg.CLAIMS))
        changed = json.loads(json.dumps(CFG))
        changed['release_gates']['versions'][rg.V2]['calibration']['band_alpha'] = .1
        with self.assertRaisesRegex(ValueError, 'differ from PR #326'):
            rg.gate(rg.V2, changed)

    def test_the_declared_gate_follows_the_declaration_date(self):
        self.assertEqual(rg.declared_gate({'declared_at': '2026-12-13T23:59:00Z'}, CFG), rg.V1)
        self.assertEqual(rg.declared_gate({}, CFG), rg.V1)
        self.assertEqual(rg.declared_gate({'declared_at': '2026-12-14', 'release_gate': rg.V2}, CFG), rg.V2)
        self.assertEqual(rg.declared_gate({'declared_at': '2026-12-15T08:00:00Z', 'release_gate': rg.V21}, CFG), rg.V21)
        with self.assertRaisesRegex(ValueError, 'judged under release-gate-v2:'):
            rg.declared_gate({'declared_at': '2026-12-14T09:00:00Z'}, CFG)
        with self.assertRaisesRegex(ValueError, 'judged under release-gate-v2:'):
            rg.declared_gate({'declared_at': '2026-12-14', 'release_gate': rg.V21}, CFG)
        with self.assertRaisesRegex(ValueError, 'judged under release-gate-v2.1'):
            rg.declared_gate({'declared_at': '2026-12-15', 'release_gate': rg.V2}, CFG)
        with self.assertRaisesRegex(ValueError, 'judged under release-gate-v2.1'):
            rg.declared_gate({'declared_at': '2026-12-20', 'release_gate': rg.V1}, CFG)
        with self.assertRaisesRegex(ValueError, 'not re-judged'):
            rg.declared_gate({'declared_at': '2026-11-24', 'release_gate': rg.V2}, CFG)
        with self.assertRaisesRegex(ValueError, 'not an ISO date'):
            rg.declared_gate({'declared_at': 'soon'}, CFG)
        with self.assertRaisesRegex(ValueError, 'Unknown release gate'):
            rg.declared_gate({'declared_at': '2026-12-20', 'release_gate': 'release-gate-v9'}, CFG)

    def test_every_committed_declaration_is_a_release_gate_v1_declaration(self):
        for path in sorted((REPO / 'evaluation' / 'declarations').glob('*.json')):
            self.assertEqual(rg.declared_gate(json.loads(path.read_text(encoding='utf-8')), CFG), rg.V1, path.name)


class RuleTest(unittest.TestCase):
    def test_slope_passes_inside_the_band_or_closer_than_the_baseline(self):
        gate = rg.gate(rg.V2, CFG)
        slopes = np.array([0.9, 1.1, 1.15, 0.8, 1.3, np.nan])
        base = np.array([1.5, 1.5, 1.2, 0.7, 1.2, 0.5])
        self.assertEqual(rg.slope_passes(slopes, base, gate).tolist(), [True, True, True, True, False, False])
        fixed = {**gate, 'calibration': {**gate['calibration'], 'slope_relative_to_baseline': False}}
        self.assertEqual(rg.slope_passes(slopes, base, fixed).tolist(), [True, True, False, False, False, False])

    def test_v21_slope_decides_only_where_it_is_measurable(self):
        gate = rg.gate(rg.V21, CFG)
        se = lambda width: width / (2 * rg.Z95)  # noqa: E731  a standard error giving that interval width
        cases = [  # (slope, width, baseline slope, baseline width) -> (passes, assessable)
            ((2.11, 3.98, -0.13, 0.81), (True, False)),  # Pinnacle, Bundesliga development: not assessable
            ((1.00, 0.30, 1.00, 0.30), (True, True)), ((0.85, 0.30, 1.00, 0.30), (False, True)),
            ((1.15, 0.40, 1.30, 0.40), (True, True)),   # closer than a measurable baseline, within 0.80-1.25
            ((1.15, 0.40, 1.30, 0.60), (False, True)),  # the baseline's slope is not measurable
            ((1.30, 0.40, 1.50, 0.40), (False, True)),  # outside 0.80-1.25
            ((0.80, 0.50, 0.70, 0.50), (True, True)),   # widths of exactly 0.5 are measurable
            ((1.00, np.nan, 1.00, 0.30), (True, False)), ((np.nan, 0.30, 1.00, 0.30), (True, False))]
        for (s, w, b, bw), (passes, assessable) in cases:
            with self.subTest(slope=s, width=w, baseline=b, baseline_width=bw):
                out = rg.slope_decision(np.array([s]), np.array([se(w)]), np.array([b]), np.array([se(bw)]), gate)
                self.assertEqual((bool(out['passes'][0]), bool(out['assessable'][0])), (passes, assessable))
        # release-gate-v2 is unchanged: the relative option whatever the widths, every slope assessable
        out = rg.slope_decision(np.array([2.11]), np.array([se(3.98)]), np.array([-0.13]), np.array([se(.81)]),
                                rg.gate(rg.V2, CFG))
        self.assertEqual((bool(out['passes'][0]), bool(out['assessable'][0])), (True, True))
        cand = {'slope': np.array([2.11]), 'slope_se': np.array([se(3.98)]), 'B2': np.array([False]),
                'P-NL': np.array([True])}
        with self.assertRaisesRegex(ValueError, "baseline slope's standard error"):
            rg.v2_passes(cand, np.array([1.]), None, 'inclusion', gate)
        out = rg.v2_passes(cand, np.array([1.]), None, 'inclusion', gate, np.array([se(.3)]))
        self.assertEqual((bool(out['slope'][0]), bool(out['slope_assessable'][0]), bool(out['passes'][0])),
                         (True, False, False))  # not assessable: the bands decide, and fail

    def test_v2_needs_calibration_no_worse_and_picks_never_pick_return(self):
        gate = rg.gate(rg.V2, CFG)
        cand = {'slope': np.array([1.0, 1.0, 1.0, 1.0, 1.4]), 'slope_se': np.full(5, .05),
                'B2': np.array([True, False, True, True, True]),
                'P-NL': np.array([True, True, False, True, True]), 'P-ROI': np.zeros(5, bool)}
        loss = {'L1': np.array([True, True, True, False, True])}
        out = rg.v2_passes(cand, np.ones(5), loss, 'inclusion', gate)
        self.assertEqual(out['passes'].tolist(), [True, False, False, False, False])
        with self.assertRaisesRegex(ValueError, 'claim'):
            rg.v2_passes(cand, np.ones(5), loss, 'profit', gate)

    def test_power_is_the_80_percent_detectable_gain(self):
        rng = np.random.default_rng(1)
        diff = rng.normal(.002, .05, size=(1, 600))
        weeks = np.arange(600) % 20
        loss = rg.log_loss_rules(diff, weeks, 20)
        self.assertAlmostEqual(loss['mde_80'][0], (rg.Z95 + rg.Z80) * loss['se'][0])
        self.assertGreater(loss['se'][0], 0)


class HarnessTest(unittest.TestCase):
    def test_gate_margins_ride_only_on_named_candidates(self):
        grid = np.full((3, 3), 1 / 9)
        self.assertEqual(eh.gate_margins(CFG, 'C6', grid), {})
        named = {**CFG, eh.GATE_MARGINS: ['C6']}
        self.assertEqual(eh.gate_margins(named, 'C', grid), {})
        margins, probs = eh.gate_margins(named, 'C6', grid)['gate_margins']
        self.assertEqual(margins, [-2, -1, 0, 1, 2])
        self.assertAlmostEqual(sum(probs), 1)

    def test_the_events_are_the_studys_events(self):
        """The harness builds release-gate-v2's events exactly as PR #326's study (gate_false_fail.no_loss_events)."""
        import gate_false_fail as gff
        records, calib = synthetic(n_weeks=2, per_week=30)
        inputs = eh.release_gate_inputs(calib, records, CFG, 'C6', 'C', ('holdout',))
        rule = eh.gate_bet_rule(CFG, rg.gate(rg.V21, CFG))
        rows = {r['fixture_key']: r for r in calib if r['candidate'] == 'M'}
        dists = {(r['fixture_key'], r['candidate']): rg.aligned(*r['gate_margins']) for r in calib if 'gate_margins' in r}
        part, kept = [], []
        for key in sorted(rows):
            quote = rows[key]['cagey']
            bettable = eh.cagey_bettable(quote, quote, rule)
            events = [(side, float(ln), float(pr)) for side, lines in sorted(bettable.items()) for ln, pr, _ in lines]
            if events:
                part.append({'events': events}), kept.append(key)
        study = gff.no_loss_events(part, [dists[(k, 'C6')] for k in kept], inputs['events'].weeks,
                                   inputs['events'].n_weeks)
        ours = inputs['events']
        for name in ('match', 'sign', 'line', 'price', 'p'):
            np.testing.assert_array_equal(getattr(ours, name), getattr(study, name), name)
        self.assertGreater(len(ours.p), 0)
        self.assertEqual(len(inputs['ll_diff']), 60)
        self.assertEqual(inputs['books'], ['bet365'])

    def test_a_calibrated_better_candidate_passes_and_a_worse_one_fails(self):
        declaration = {'candidate': 'C6', 'baseline': 'C', 'primary_metric': 'AH all',
                       'draw_sensitive_lines': [-0.5, 0.0, 0.5], 'claim': 'inclusion', 'release_gate': rg.V21}
        records, calib = synthetic()
        verdict = eh.holdout_verdict_v2(records, calib, declaration, CFG)
        gate = verdict['gate']
        self.assertTrue(verdict['sample_minimum_met'])
        self.assertTrue(gate['calibration']['passes'], gate['calibration'])
        self.assertTrue(gate['log_loss']['no_worse'])
        self.assertTrue(gate['picks']['not_overconfident'])
        self.assertTrue(verdict['passes_holdout_gate'])
        self.assertEqual(set(gate['league_warnings']), {'EPL', 'Eredivisie'})
        self.assertGreater(gate['log_loss']['power']['smallest_detectable_gain_80'], 0)
        self.assertEqual(gate['pick_return']['role'], 'reported, never gating')
        self.assertEqual(gate['log_loss']['power']['fixtures'], verdict['primary']['fixtures'])
        # A much flatter model as the candidate against the calibrated one: clearly worse log loss.
        records, calib = synthetic(truth_is_candidate=False, t=.4)
        verdict = eh.holdout_verdict_v2(records, calib, declaration, CFG)
        self.assertFalse(verdict['gate']['log_loss']['no_worse'])
        self.assertFalse(verdict['passes_holdout_gate'])

    def test_a_no_loss_step_calibrates_only_the_forecast_that_carries_it(self):
        """A calib row's `gate_no_loss` (NO_LOSS_CANDIDATES) calibrates that forecast's no-loss probability per AH family
        (research_no_loss_calibration.apply); the other forecast reads its margins as they are."""
        import research_no_loss_calibration as nlc
        records, calib = synthetic(n_weeks=2, per_week=30)
        plain = eh.release_gate_inputs(calib, records, CFG, 'C6', 'C', ('holdout',))
        step = {'ah_plus': [.2, .7], 'ah_zero_minus': [-.1, 1.3]}
        stepped = [{**r, 'gate_no_loss': step} if r['candidate'] == 'C6' and 'gate_margins' in r else r for r in calib]
        ours = eh.release_gate_inputs(stepped, records, CFG, 'C6', 'C', ('holdout',))
        line = plain['events'].line
        family = np.where(line > 0, 'ah_plus', 'ah_zero_minus')
        expected = np.array([nlc.apply(p, step[f]) for p, f in zip(plain['events'].p, family)], float)
        np.testing.assert_allclose(ours['events'].p, expected, rtol=0, atol=1e-15)
        np.testing.assert_array_equal(ours['p_base'], plain['p_base'])
        self.assertTrue((line > 0).any() and (line <= 0).any())

    def test_a_verdict_resting_on_a_slope_not_assessable_says_so(self):
        declaration = {'candidate': 'C6', 'baseline': 'C', 'primary_metric': 'AH all',
                       'draw_sensitive_lines': [-0.5, 0.0, 0.5], 'claim': 'inclusion', 'release_gate': rg.V21}
        records, calib = synthetic(n_weeks=2, per_week=25)
        gate = eh.holdout_verdict_v2(records, calib, declaration, CFG)['gate']
        self.assertGreater(gate['calibration']['slope_interval_width'], .5)
        self.assertEqual(gate['calibration']['slope_status'], 'not assessable')
        self.assertTrue(gate['calibration']['slope_passes'])
        self.assertEqual(gate['calibration']['passes'], gate['calibration']['bands_pass'])
        self.assertEqual(len(gate['notes']), 1)
        self.assertIn('rests on the statistically clear band rule', gate['notes'][0])
        # the same holdout under release-gate-v2: the slope decides, no note
        v2 = eh.holdout_verdict_v2(records, calib, {**declaration, 'release_gate': rg.V2}, CFG)['gate']
        self.assertEqual((v2['release_gate'], v2['notes']), (rg.V2, []))
        self.assertNotEqual(v2['calibration']['slope_status'], 'not assessable')

    def test_no_events_fail(self):
        declaration = {'candidate': 'C6', 'baseline': 'C', 'primary_metric': 'AH all',
                       'draw_sensitive_lines': [-0.5, 0.0, 0.5], 'claim': 'inclusion', 'release_gate': rg.V21}
        records, calib = synthetic(n_weeks=1, per_week=5)
        calib = [r for r in calib if r['candidate'] != 'M']
        verdict = eh.holdout_verdict_v2(records, calib, declaration, CFG)
        self.assertFalse(verdict['passes_holdout_gate'])
        self.assertIn('no priced', verdict['gate']['reason'])

    def test_a_locked_runs_report_covers_development_validation_and_both(self):
        dev_records, dev_calib = synthetic(n_weeks=4, per_week=30, phase='development')
        val_records, val_calib = synthetic(n_weeks=3, per_week=30, seed=8, phase='validation')
        for r in val_records + val_calib:
            r['fixture_key'] = 'v' + r['fixture_key']
        for r in val_records:
            r['week'] = r['week'].replace('2026', '2025')
        for r in val_calib:
            if 'cagey' in r:
                r['cagey'] = {**r['cagey'], 'week': r['cagey']['week'].replace('2026', '2025')}
        report = eh.release_gate_run(dev_calib + val_calib, dev_records + val_records, CFG, 'C6', 'C')
        self.assertEqual(report['release_gate'], rg.V21)
        self.assertEqual(set(report['scopes']), {'development', 'validation', 'development+validation'})
        pooled = report['scopes']['development+validation']
        self.assertEqual(pooled['weeks'], 7)
        self.assertEqual(pooled['log_loss']['power']['fixtures'], 210)
        self.assertEqual(report['improvement_evidence']['gain_clear_of_zero'], pooled['log_loss']['clear_of_zero'])


class DeclarationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.ledger = self.dir / 'ledger.json'
        self.setup = {'sha256': 'c' * 64}

    def declaration(self, **extra):
        data = {'candidate': 'C9', 'baseline': 'C6', 'primary_metric': 'AH all',
                'draw_sensitive_lines': [-0.5, 0, 0.5], 'release_gate': rg.V21, 'claim': 'inclusion',
                'declared_by': 'Paul', 'declared_at': '2026-12-15T10:00:00Z'}
        data.update(extra)
        data = {k: v for k, v in data.items() if v is not ...}
        path = self.dir / 'declaration.json'
        path.write_text(json.dumps(data), encoding='utf-8')
        return path

    def evidence(self, clear=True, candidate='C9', gate=rg.V21):
        path = self.dir / f'release_gate_{clear}_{candidate}.json'  # absolute: read as is (a declaration names a
        path.write_text(json.dumps({'release_gate': gate, 'candidate': candidate, 'baseline': 'C6',  # repo path)
                                    'improvement_evidence': {'gain_clear_of_zero': clear}}), encoding='utf-8')
        return {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}

    def test_a_v2_declaration_validates_without_a_calibration_rule(self):
        declared = eh.validate_declaration(self.declaration(), CFG, self.setup, self.ledger)
        self.assertEqual(declared['release_gate'], rg.V21)
        self.assertEqual(declared['release_gate_definition'], rg.gate(rg.V21, CFG))
        self.assertNotIn('calibration_rule', declared)
        # a declaration made on 14 Dec 2026 names release-gate-v2 and is judged under it
        declared = eh.validate_declaration(self.declaration(release_gate=rg.V2, declared_at='2026-12-14T18:00:00Z'),
                                           CFG, self.setup, self.ledger)
        self.assertEqual(declared['release_gate_definition'], rg.gate(rg.V2, CFG))

    def test_an_improvement_needs_its_development_validation_gain(self):
        evidence = self.evidence()
        declared = eh.validate_declaration(self.declaration(claim='improvement', development_validation_evidence=evidence),
                                           CFG, self.setup, self.ledger)
        self.assertEqual(declared['claim'], 'improvement')
        bad = [({'claim': 'improvement'}, 'names its development'),
               ({'claim': 'improvement', 'development_validation_evidence': self.evidence(clear=False)}, 'clear of zero'),
               ({'claim': 'improvement', 'development_validation_evidence': {**evidence, 'sha256': '0' * 64}}, 'changed'),
               ({'claim': 'improvement', 'development_validation_evidence': self.evidence(candidate='C8')},
                'not a release-gate-v2.1 report'),
               ({'claim': 'improvement', 'development_validation_evidence': self.evidence(gate=rg.V2)},
                'not a release-gate-v2.1 report'),
               ({'development_validation_evidence': evidence}, 'Only an improvement')]
        for extra, message in bad:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                eh.validate_declaration(self.declaration(**extra), CFG, self.setup, self.ledger)

    def test_bad_v2_declarations_are_refused(self):
        bad = [({'claim': 'profit'}, 'claim must be'), ({'claim': ...}, 'missing claim'),
               ({'primary_metric': '1X2'}, "primary metric is 'AH all'"),
               ({'calibration_tolerance': 'cagey-events-v1'}, 'states no calibration_tolerance'),
               ({'deciding_criterion': 'calibration'}, 'states no deciding_criterion'),
               ({'candidate': 'QPROP'}, 'Diagnostic'),
               ({'baseline': 'C9'}, 'two different'), ({'holdout_period': 'nope'}, 'not a configured forward'),
               ({'release_gate': ...}, 'judged under release-gate-v2.1'),
               ({'release_gate': rg.V1}, 'judged under release-gate-v2.1'),
               ({'release_gate': rg.V2}, 'judged under release-gate-v2.1'),
               ({'declared_at': '2026-12-01'}, 'not re-judged')]
        for extra, message in bad:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                eh.validate_declaration(self.declaration(**extra), CFG, self.setup, self.ledger)
        with self.assertRaisesRegex(ValueError, 'domestic candidates only'):
            eh.validate_declaration(self.declaration(candidate='CE3n', baseline='CE'), CFG, self.setup, self.ledger,
                                    eh.EUROPEAN_CANDIDATES)

    def test_c6s2_and_a2_are_declared_only_under_a_v2_family_gate(self):
        """Since 15 Dec 2026 (Paul) the harness computes C6S2 and A2 (NO_LOSS_CANDIDATES): a v2.1 declaration may name
        them; a v1 declaration never does."""
        declared = eh.validate_declaration(self.declaration(candidate='A2', baseline='C6S2'), CFG, self.setup,
                                           self.ledger)
        self.assertEqual((declared['candidate'], declared['baseline']), ('A2', 'C6S2'))
        v1 = {k: 'x' for k in eh.DECLARATION_FIELDS}
        for candidate, baseline, message in (('A2', 'C6S2', 'comparison baseline'), ('A2', 'C6', 'release-gate-v2')):
            path = self.dir / 'v1.json'
            path.write_text(json.dumps({**v1, 'candidate': candidate, 'baseline': baseline,
                                        'declared_at': '2026-12-01T10:00:00Z'}), encoding='utf-8')
            with self.subTest(candidate=candidate, baseline=baseline), self.assertRaisesRegex(ValueError, message):
                eh.validate_declaration(path, CFG, self.setup, self.ledger)

    def test_scored_once_and_recorded_with_its_gate_and_claim(self):
        declared = eh.validate_declaration(self.declaration(), CFG, self.setup, self.ledger)
        eh.record_holdout(declared, self.setup, 'abc', 400, {'passes_holdout_gate': False}, self.ledger)
        entry = json.loads(self.ledger.read_text(encoding='utf-8'))[0]
        self.assertEqual((entry['release_gate'], entry['claim']), (rg.V21, 'inclusion'))
        self.assertNotIn('calibration_tolerance', entry)
        with self.assertRaisesRegex(ValueError, "already scored for candidate 'C9'"):
            eh.validate_declaration(self.declaration(), CFG, self.setup, self.ledger)

    def test_past_declarations_read_exactly_as_before(self):
        c6 = eh.validate_declaration(REPO / 'evaluation/declarations/c6_holdout.json', CFG, self.setup, self.ledger)
        self.assertNotIn('release_gate', c6)
        self.assertEqual(c6['sha256'], '675bbf54924920f28ba6d2c35a70fb5e61821ef649319512f92ca3fb24fd1be0')

    def test_release_gate_runs_are_locked_runs(self):
        with self.assertRaisesRegex(ValueError, 'locked historical runs only'):
            eh.main(['--mode', 'live', '--release-gate', 'C6:C', '--output', str(self.dir / 'out')])
        with self.assertRaisesRegex(ValueError, 'locked historical runs only'):
            eh.main(['--declaration', str(self.declaration()), '--release-gate', 'C6:C',
                     '--output', str(self.dir / 'out')])


def close(test, a, b, path=''):
    """Equal up to floating-point noise across platforms (BLAS); booleans, strings and shapes exactly."""
    if isinstance(a, dict):
        test.assertEqual(sorted(a), sorted(b), path)
        for k in a:
            close(test, a[k], b[k], f'{path}/{k}')
    elif isinstance(a, list):
        test.assertEqual(len(a), len(b), path)
        for i, (x, y) in enumerate(zip(a, b)):
            close(test, x, y, f'{path}[{i}]')
    elif isinstance(a, float) and isinstance(b, (int, float)) and not isinstance(b, bool):
        if np.isnan(a):
            test.assertTrue(np.isnan(b), path)
        else:
            test.assertAlmostEqual(a, b, delta=1e-9 * max(1, abs(a)), msg=path)
    else:
        test.assertEqual(a, b, path)


class PR326Test(unittest.TestCase):
    """release-gate-v2's decisions on PR #326's simulated perfect model and on Pinnacle's margin-free view are the
    study's (evaluation/gate_false_fail): the tables, the stored per-repetition decisions and a recomputation."""

    @classmethod
    def setUpClass(cls):
        import gate_false_fail as gff
        cls.gff = gff
        cls.results = json.loads((STUDY / 'results.json').read_text(encoding='utf-8'))
        cls.adopted = json.loads((STUDY / gff.ADOPTED_FILE).read_text(encoding='utf-8'))
        cls.adopted21 = json.loads((STUDY / gff.ADOPTED_V21_FILE).read_text(encoding='utf-8'))
        cls.bits = {k: v[:cls.results['reps']] for k, v in gff.unpack_bits(STUDY / gff.BITS_FILE).items()}

    def test_the_adopted_file_is_release_gate_v2(self):
        self.assertEqual(self.adopted['release_gate'], rg.V2)
        self.assertEqual(self.adopted['gate'], rg.gate(rg.V2, CFG))
        self.assertEqual((self.adopted['reps'], self.adopted['seed']), (self.results['reps'], self.results['seed']))

    def test_the_stored_decisions_give_the_v21_table(self):
        """release-gate-v2.1's decision on every repetition is slope (True where not assessable) AND bands AND no worse
        AND picks, and gives adopted_release_gate_v2_1.json's shares."""
        self.assertEqual(self.adopted21['release_gate'], rg.V21)
        self.assertEqual(self.adopted21['gate'], rg.gate(rg.V21, CFG))
        def fail(*names):
            return float(1 - np.mean(np.all([self.bits[f'{prefix}|{n}'] for n in names], axis=0)))
        for scope, truths in self.adopted21['simulation'].items():
            for label, entry in truths.items():
                prefix = f'{scope}|{label}'
                with self.subTest(scope=scope, truth=label):
                    expected = {'gate': fail('slope_v21', 'B2', 'L1', 'P-NL'), 'calibration': fail('slope_v21', 'B2'),
                                'slope': fail('slope_v21'), 'bands': fail('B2'), 'log_loss_no_worse': fail('L1'),
                                'picks_not_overconfident': fail('P-NL'), 'improvement_precondition': fail('L0'),
                                'warning_slope_clearly_outside': fail('S1'), 'warning_clear_bands': fail('B2'),
                                'slope_not_assessable': fail('slope_assessable_v21')}
                    close(self, entry['fail'], expected)
                    self.assertAlmostEqual(fail('gate_v21'), entry['fail']['gate'], places=12)

    def test_v21_differs_from_v2_in_exactly_three_figures(self):
        """Accepted by Paul (15 Dec 2026): on PR #326's draws v2.1 changes three figures and nothing else (in 1,000
        seasons). The perfect model (research-shaped) fails 5 more seasons in Bundesliga and 1 more in Eredivisie: a
        slope outside 0.80-1.25 no longer passes by being closer to 1 than the baseline's. The too-flat research model
        passes 3 more seasons in PrimeiraLiga: in 5 seasons its slope interval is wider than 0.5, so the slope, which
        failed it under v2, does not decide, and 3 of those pass the bands, log loss and picks."""
        expected = {('perfect', 'Bundesliga', 'research-shaped (C6)', 'fail'): (0.194, 0.199),
                    ('perfect', 'Eredivisie', 'research-shaped (C6)', 'fail'): (0.178, 0.179),
                    ('too flat (t 0.8)', 'PrimeiraLiga', 'research-shaped (C6)', 'pass'): (0.215, 0.218)}
        found = {}
        for scope, truths in self.adopted21['simulation'].items():
            for label, entry in truths.items():
                old = self.adopted['simulation'][scope][label]
                if entry['fail']['gate'] != old['fail']['gate']:
                    found[('perfect', scope, label, 'fail')] = (old['fail']['gate'], entry['fail']['gate'])
                for temper, shares in entry['bad_models'].items():
                    if shares['gate'] != old['bad_models'][temper]['gate']:
                        found[(temper, scope, label, 'pass')] = (old['bad_models'][temper]['gate'], shares['gate'])
        self.assertEqual(set(found), set(expected))
        for key, (v2, v21) in expected.items():
            with self.subTest(key=key):
                self.assertAlmostEqual(found[key][0], v2, places=12)
                self.assertAlmostEqual(found[key][1], v21, places=12)
        primeira = self.adopted21['simulation']['PrimeiraLiga']['research-shaped (C6)']['bad_models']['too flat (t 0.8)']
        self.assertAlmostEqual(1 - primeira['slope_not_assessable'], 0.005, places=12)  # stored as a pass share
        for scope, truths in self.adopted21['simulation'].items():  # every perfect-model slope is measurable
            for label, entry in truths.items():
                self.assertEqual(entry['fail']['slope_not_assessable'], 0.0, (scope, label))

    def test_the_unmeasurable_pinnacle_slope_is_not_assessable_and_the_bands_decide(self):
        cell = self.adopted21['pinnacle']['Bundesliga']['development']['against C6']
        self.assertAlmostEqual(cell['pinnacle_slope'], 2.11, places=2)
        self.assertGreater(cell['pinnacle_slope_interval_width'], .5)
        self.assertFalse(cell['slope_assessable'])
        self.assertTrue(cell['slope'])
        self.assertEqual(cell['calibration'], cell['bands'])
        for scope, periods in self.adopted21['pinnacle'].items():  # no quoted-line slope is measurable
            for period, e in periods.items():
                for base in ('C6', 'M'):
                    with self.subTest(scope=scope, period=period, baseline=base):
                        self.assertFalse(e[f'against {base}']['slope_assessable'])

    def test_the_stored_decisions_give_both_tables(self):
        """Each repetition's PR #326 rules give results.json's fail shares, and release-gate-v2's decision is exactly
        pooled slope (0.90-1.10 or closer than the baseline) AND Bonferroni bands AND no worse AND picks."""
        def fail(*names):
            return float(1 - np.mean(np.all([self.bits[f'{prefix}|{n}'] for n in names], axis=0)))
        for scope, truths in self.adopted['simulation'].items():
            for label, entry in truths.items():
                prefix = f'{scope}|{label}'
                with self.subTest(scope=scope, truth=label):
                    table = self.results['simulation'][scope][label]['fail']
                    for rule in ('S0', 'S1', 'B2', 'L0', 'L1', 'P-NL'):
                        self.assertAlmostEqual(fail(rule), table[rule], places=12)
                    self.assertAlmostEqual(fail('S1', 'B2', 'L1'), table['G4 (S1+B2+L1)'], places=12)
                    shares = entry['fail']
                    expected = {'gate': fail('slope_v2', 'B2', 'L1', 'P-NL'), 'calibration': fail('slope_v2', 'B2'),
                                'slope': fail('slope_v2'), 'bands': fail('B2'), 'log_loss_no_worse': fail('L1'),
                                'picks_not_overconfident': fail('P-NL'), 'improvement_precondition': fail('L0'),
                                'warning_slope_clearly_outside': fail('S1'), 'warning_clear_bands': fail('B2')}
                    close(self, shares, expected)
                    self.assertAlmostEqual(fail('gate_v2'), shares['gate'], places=12)
                    # a fixed slope 0.90-1.10 is never more lenient than the adopted slope rule
                    self.assertTrue(np.all(self.bits[f'{prefix}|slope_v2'] >= self.bits[f'{prefix}|S0']))

    def test_release_gate_recomputes_the_championship_draws(self):
        """release_gate's code, on the stored Championship events and the first draws, gives the stored decisions."""
        with np.load(STUDY / self.gff.SIMULATION_FIXTURE) as data:
            fixture = {k: data[k] for k in data.files}
        gate = rg.gate(rg.V2, CFG)
        for label in self.gff.TRUTHS:
            with self.subTest(truth=label):
                f = {k.split('|', 1)[1]: v for k, v in fixture.items() if k.startswith(label + '|')}
                n_weeks = int(f['n_weeks'])
                events = rg.EventSet(f['match'], f['sign'], f['line'], f['price'], f['p'], len(f['weeks']),
                                     f['weeks'], n_weeks)
                margins = f['margins'].astype(int)
                counts = rg.week_counts(n_weeks)
                cand = events.rules(margins, counts)
                base = events.subset(None, f['p_baseline']).rules(margins, counts)
                loss = rg.log_loss_rules(f['ll_diff'], f['weeks'], n_weeks, counts)
                decision = rg.v2_passes(cand, base['slope'], loss, 'inclusion', gate)
                stored = {k.split('|')[-1]: v[:len(margins)] for k, v in self.bits.items()
                          if k.startswith(f'Championship|{label}|')}
                decision21 = rg.v2_passes(cand, base['slope'], loss, 'inclusion', rg.gate(rg.V21, CFG), base['slope_se'])
                for name, ours in (('S0', cand['S0']), ('S1', cand['S1']), ('B2', cand['B2']),
                                   ('P-NL', cand['P-NL']), ('L0', loss['L0']), ('L1', loss['L1']),
                                   ('slope_v2', decision['slope']), ('gate_v2', decision['passes']),
                                   ('slope_v21', decision21['slope']), ('gate_v21', decision21['passes']),
                                   ('slope_assessable_v21', decision21['slope_assessable'])):
                    np.testing.assert_array_equal(np.asarray(ours, bool), stored[name], name)

    def test_pinnacle_recomputes_both_tables(self):
        with gzip.open(STUDY / self.gff.PINNACLE_FIXTURE, 'rt', encoding='utf-8') as handle:
            compact = json.load(handle)
        eight = list(CFG['leagues'])
        scopes = {**{lg: [lg] for lg in eight}, 'Championship': ['Championship'], 'Eight leagues pooled': eight}
        for scope, leagues in scopes.items():
            for period in self.gff.PERIODS:
                with self.subTest(scope=scope, period=period):
                    ours = json.loads(json.dumps(self.gff.pinnacle(compact, leagues, period), default=float))
                    close(self, ours, self.results['pinnacle'][scope][period])
                    ours = json.loads(json.dumps(self.gff.pinnacle_adopted(compact, leagues, period), default=float))
                    close(self, ours, self.adopted['pinnacle'][scope][period])
                    ours = json.loads(json.dumps(self.gff.pinnacle_adopted(compact, leagues, period, rg.gate(rg.V21, CFG)),
                                                 default=float))
                    close(self, ours, self.adopted21['pinnacle'][scope][period])
