"""A2 as the domestic research model (Paul, 15 Dec 2026; docs/plan.md, Decisions): the switch and its rollback, the
block derived from the C6S2 block of the same forecast, every reader (forecast and offer columns, the master's p_r,
readable views, monitoring), the C6S2 replay of an A2 run, the run summary, the activity log and the weekly section.
Fixtures only: no archived run, no result."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from offline_test_case import OfflineQuotePolicyTestCase
from test_price_edge_shortlist import NOW
from test_research_no_loss_live import FIT, RATES, ROW, FakeFeatures, c6_context
from test_research_no_loss_rule import KINDS, evidence_row, item
import profit_shortlist as ps
import research_a2_review as review
import research_no_loss_live as nll
import team_research as tr

REPO = Path(__file__).resolve().parents[1]
STEP = json.loads(nll.A2_PARAMETERS.read_text(encoding='utf-8'))['A2']['steps']
AH = ('Asian Handicap Home +0.25', 'home', .25)


def config(tmp, model, no_loss='C6S2', view='C6S2'):
    body = {'no_loss': {'domestic': no_loss}, 'research_view': view}
    if model is not None:
        body['research_model'] = {'domestic': model}
    path = Path(tmp) / 'research_config.json'
    path.write_text(json.dumps(body), encoding='utf-8')
    return path


def blocks(fresh=True, view=True):
    """The C6S2 block of one forecast and A2's for the same forecast."""
    context = c6_context()
    c6s2 = nll.block(ROW, context, FakeFeatures(fresh=fresh), view=view)
    return context, c6s2, nll.a2_block(c6s2, context, 'LaLiga')


def offer_row(block):
    row = evidence_row()
    evidence = json.loads(row['team_research_json'])
    evidence[nll.BLOCK] = block
    return {**row, 'team_research_json': json.dumps(evidence)}


def annotate(block, bet=AH, price=1.5):
    return ps.annotate(offer_row(block), item(*bet, price), NOW, 0., rule=ps.RULE_NO_LOSS)


def logistic(p, step):
    z = np.log(p / (1 - p))
    return 1 / (1 + np.exp(-(step['a'] + step['b'] * z)))


class SwitchTest(unittest.TestCase):
    def test_committed_switch_is_a2_and_tests_hold_it_off(self):
        self.assertEqual(nll.model_configured(REPO / 'research_config.json'), nll.A2)
        self.assertEqual(nll.configured(REPO / 'research_config.json'), nll.LIVE)  # both must stay on for A2
        self.assertEqual(nll.view_configured(REPO / 'research_config.json'), nll.VIEW_LIVE)
        self.assertEqual(nll.model_configured(), nll.C6S2)

    def test_values_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(nll.model_configured(config(tmp, 'A2')), 'A2')
            self.assertEqual(nll.model_configured(config(tmp, 'C6S2')), 'C6S2')
            self.assertEqual(nll.model_configured(config(tmp, None)), 'C6S2')
            with self.assertRaises(ValueError):
                nll.model_configured(config(tmp, 'C6'))

    def test_parameters_are_the_released_file_with_one_scale_for_all_nine_leagues(self):
        import research_fotmob_v2 as rf
        params = nll.a2_parameters()
        scales = {params['scales']['leagues'][league]['k'] for league in rf.LIVE_LEAGUES}
        self.assertEqual(len(rf.LIVE_LEAGUES), 9)
        self.assertIn('Championship', rf.LIVE_LEAGUES)
        self.assertEqual(len(scales), 1)
        self.assertAlmostEqual(scales.pop(), 0.8957872408182073, 12)
        self.assertEqual(set(params['steps']), {f'{g}|{f}' for g in (nll.BLEND, nll.FALLBACK) for f in nll.A2_FAMILIES})

    def test_a_changed_parameter_file_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'p.json'
            path.write_bytes(nll.A2_PARAMETERS.read_bytes() + b' ')
            nll.a2_parameters.cache_clear()
            self.addCleanup(nll.a2_parameters.cache_clear)
            with patch.object(nll, 'A2_PARAMETERS', path), self.assertRaises(ValueError):
                nll.a2_parameters()
            with patch.object(nll, 'A2_PARAMETERS', path):  # a forecast goes on, flagged, read as C6
                _, _, block = blocks()
        self.assertEqual(block['group'], nll.UNAVAILABLE)
        self.assertIn('A2 unavailable', block['reason'])
        self.assertEqual(nll.view_model(block), nll.MODEL_FALLBACK)


class BlockTest(unittest.TestCase):
    def test_blend_scales_the_supremacy_and_keeps_the_total(self):
        import research_low_score_sharpen as c6
        from asian_handicap import margins
        context, c6s2, a2 = blocks()
        before, after = c6s2['blended_goal_rates'], a2['scaled_goal_rates']
        self.assertAlmostEqual(sum(after), sum(before), 12)
        self.assertAlmostEqual(after[0] - after[1], a2['k'] * (before[0] - before[1]), 12)
        grid = c6.live_grid(after, FIT)
        self.assertEqual(a2['margin_distribution'], json.loads(margins(grid)))
        self.assertEqual(a2['p_over_1_5'], tr.grid_outputs(grid)['p_over_1_5'])
        self.assertEqual((a2['version'], a2['group'], a2[nll.VIEW_KEY]), (nll.A2_VERSION, nll.BLEND, nll.A2))
        self.assertEqual(a2[nll.C6S2_KEY], c6s2)  # whole, as C6S2 would have frozen it
        self.assertEqual(nll.view_model(a2), nll.MODEL_A2)
        json.dumps(a2, allow_nan=False)

    def test_fallback_scales_c6_and_is_flagged(self):
        context, c6s2, a2 = blocks(fresh=False)
        self.assertEqual(a2['group'], nll.FALLBACK)
        self.assertIn('no fresh FotMob features', a2['reason'])
        self.assertAlmostEqual(sum(a2['scaled_goal_rates']), sum(RATES), 12)
        self.assertNotEqual(a2['margin_distribution'], context['margin_distribution'])
        self.assertEqual(nll.view_model(a2), nll.MODEL_A2_FALLBACK)

    def test_unavailable_stays_c6_flagged(self):
        context = c6_context()
        c6s2 = nll.block(ROW, context, None, 'OSError: no export', view=True)
        a2 = nll.a2_block(c6s2, context, 'LaLiga')
        self.assertEqual((a2['group'], a2['reason']), (nll.UNAVAILABLE, c6s2['reason']))
        self.assertEqual(nll.view_model(a2), nll.MODEL_FALLBACK)
        self.assertIsNone(nll.view_context({**context, nll.BLOCK: a2}))

    def test_a_scaled_grid_outside_the_corrections_range_uses_c6s2s_own_grid(self):
        import research_low_score_sharpen as c6
        context = c6_context()
        c6s2 = nll.block(ROW, context, FakeFeatures(), view=True)
        real, calls = c6.live_grid, []

        def grid(rates, fit):
            calls.append(list(rates))
            if len(calls) == 1:
                raise ValueError('rho')
            return real(rates, fit)
        with patch.object(c6, 'live_grid', grid):
            a2 = nll.a2_block(c6s2, context, 'LaLiga')
        self.assertEqual(a2['scaled_goal_rates'], c6s2['blended_goal_rates'])
        self.assertEqual(a2['margin_distribution'], c6s2['margin_distribution'])
        self.assertIn('scale_reason', a2)

    def test_recorder_freezes_a2_and_rolling_back_gives_the_c6s2_block_byte_for_byte(self):
        found = {}
        with tempfile.TemporaryDirectory() as tmp, patch.object(nll, 'Features', lambda clock: FakeFeatures()):
            for model in ('A2', 'C6S2', None):
                with patch.object(nll, 'CONFIG', config(tmp, model)):
                    found[model] = nll.Recorder()(ROW, c6_context(), NOW)
                    self.assertIsNone(nll.Recorder()({**ROW, 'league': 'UEFA Champions League'}, c6_context(), NOW))
            with patch.object(nll, 'CONFIG', config(tmp, 'A2', no_loss='C6')):
                self.assertIsNone(nll.Recorder()(ROW, c6_context(), NOW))  # the C6S2 family off: no A2 either
            with patch.object(nll, 'CONFIG', config(tmp, 'A2', view='C6')):
                self.assertNotIn(nll.VIEW_KEY, nll.Recorder()(ROW, c6_context(), NOW))
        dumps = lambda b: json.dumps(b, sort_keys=True)
        self.assertEqual(found['A2']['version'], nll.A2_VERSION)
        self.assertEqual(dumps(found['C6S2']), dumps(nll.block(ROW, c6_context(), FakeFeatures(), view=True)))
        self.assertEqual(dumps(found[None]), dumps(found['C6S2']))
        self.assertEqual(dumps(found['A2'][nll.C6S2_KEY]), dumps(found['C6S2']))


class EnrichTest(OfflineQuotePolicyTestCase):
    def enrich(self, model):
        from test_research_v5 import frozen
        row, evidence, cutoff, _ = frozen()
        inputs = {k: v for k, v in row.items() if not k.startswith('research_') and k != 'team_research_json'}
        inputs['league'] = 'La Liga'
        with tempfile.TemporaryDirectory() as tmp, patch.object(nll, 'CONFIG', config(tmp, model)), \
                patch.object(nll, 'Features', lambda clock: FakeFeatures()), \
                patch.object(nll, 'is_domestic_v5', lambda row, context: True), \
                patch.object(tr, 'collect_fixture', side_effect=lambda r, c: copy.deepcopy(evidence)):
            return tr.enrich(pd.DataFrame([inputs]), tmp, fetch=False, clock=lambda: cutoff.to_pydatetime()).iloc[0]

    def test_forecast_columns_read_a2_and_the_rest_is_c6s2s_run(self):
        a2, c6s2, absent = self.enrich('A2'), self.enrich('C6S2'), self.enrich(None)
        self.assertEqual(c6s2.to_json(), absent.to_json())  # rolled back: the forecast before the release
        context, before = json.loads(a2['team_research_json']), json.loads(c6s2['team_research_json'])
        block = context.pop(nll.BLOCK)
        self.assertEqual(block[nll.C6S2_KEY], before.pop(nll.BLOCK))
        self.assertEqual(context, before)
        self.assertEqual(a2['research_model'], nll.MODEL_A2)
        for column, value in tr.outcome_columns(block, 'research_p_').items():
            self.assertAlmostEqual(a2[column], value, 12)
            self.assertEqual(a2['c6_' + column], c6s2['c6_' + column])
        self.assertNotAlmostEqual(a2['research_p_home'], c6s2['research_p_home'], 6)


class OfferTest(OfflineQuotePolicyTestCase):
    def test_both_groups_read_a2s_grid_through_a2s_step(self):
        for fresh, group, model in ((True, nll.BLEND, 'A2'), (False, nll.FALLBACK, 'A2 fallback')):
            _, c6s2, a2 = blocks(fresh=fresh)
            for bet, family in ((AH, 'ah_plus'), (('Asian Handicap Away -0.25', 'away', -.25), 'ah_zero_minus')):
                out, before = annotate(a2, bet), annotate(c6s2, bet)
                probs = ps.probabilities({}, item(*bet), {'margin_distribution': a2['margin_distribution']})
                raw = probs['p_win'] + probs['p_half_win'] + probs['p_push']
                self.assertAlmostEqual(out['research_no_loss_probability'],
                                       logistic(raw, STEP[f'{group}|{family}']), 9)
                self.assertAlmostEqual(nll.view_no_loss(out), out['research_no_loss_probability'], 9)
                self.assertEqual(out['research_model'], model)
                self.assertEqual(out['research_no_loss_model'], nll.A2_VERSION)
                self.assertEqual(out['research_no_loss_group'], group)
                for k in KINDS:
                    self.assertAlmostEqual(out['research_p_' + k], probs['p_' + k], 12)
                    self.assertEqual(out['c6_research_p_' + k], before['c6_research_p_' + k])
                self.assertEqual(out['research_no_loss_probability_c6s2'], before['research_no_loss_probability'])
                self.assertEqual(out['research_no_loss_probability_c6'], before['research_no_loss_probability_c6'])
                self.assertNotIn('research_no_loss_probability_c6s2', before)

    def test_c6s2_only_reads_an_a2_forecast_exactly_as_c6s2(self):
        for fresh in (True, False):
            _, c6s2, a2 = blocks(fresh=fresh)
            expected = annotate(c6s2)
            with nll.c6s2_only():
                got = annotate(a2)
            drop = lambda r: {k: v for k, v in r.items() if k not in ('team_research_json', 'research_snapshot_id')}
            self.assertEqual(json.dumps(drop(got), default=str), json.dumps(drop(expected), default=str))
        with nll.c6_only():
            self.assertNotIn('research_no_loss_model', annotate(a2))

    def test_unavailable_is_c6_with_the_a2_column_empty(self):
        context = c6_context()
        a2 = nll.a2_block(nll.block(ROW, context, None, 'OSError', view=True), context, 'LaLiga')
        out = annotate(a2)
        self.assertEqual((out['research_model'], out['research_no_loss_model']), (nll.MODEL_FALLBACK, nll.ROLLBACK))
        self.assertIsNone(out['research_no_loss_probability_c6s2'])
        self.assertEqual(out['research_no_loss_probability'], out['research_no_loss_probability_c6'])

    def test_master_row_reads_a2_and_keeps_c6_beside_it(self):
        import master_reconciliation as mr
        from test_research_view_c6s2 import master_record
        _, _, a2 = blocks()
        view, c6 = annotate(a2), ps.annotate(evidence_row(), item(*AH), NOW, 0., rule=ps.RULE_NO_LOSS)
        c6_row = {'research_p_' + k: view['c6_research_p_' + k] for k in KINDS}
        out = mr.offer_row(master_record(view, c6_row), mr.load_config(), None, {}, {})
        self.assertAlmostEqual(out['research_no_loss_probability'], view['research_no_loss_probability'], 9)
        self.assertEqual(out['research_model'], nll.MODEL_A2)
        self.assertEqual(c6['research_p_win'], view['c6_research_p_win'])

    def test_run_summary_records_the_model(self):
        import price_edge_cagey_shortlist as v28
        frame = pd.DataFrame([
            {**ROW, 'research_no_loss_group': nll.BLEND, 'research_no_loss_model': nll.A2_VERSION,
             'research_model': 'A2', 'research_no_loss_probability_c6s2': .7},
            {**ROW, 'home_team': 'Getafe', 'research_no_loss_group': nll.FALLBACK, 'research_model': 'A2 fallback',
             'research_no_loss_model': nll.A2_VERSION, 'research_no_loss_probability_c6s2': .6}])
        self.assertEqual(v28.no_loss_model_summary(frame),
                         {'version': 'a2-v1', 'calibration_version': nll.A2_CALIBRATION_VERSION,
                          'parameters_sha256': nll.A2_PARAMETERS_SHA256,
                          'fixtures_by_group': {nll.BLEND: 1, nll.FALLBACK: 1}, 'offers_priced_by_a2': 2})
        self.assertEqual(v28.research_view_summary(frame)['view'], 'A2')


class ReadableTest(unittest.TestCase):
    def test_readable_views_inspection_and_monitoring_show_a2(self):
        import master_inspection
        import master_reconciliation as mr
        import readable_views as rv
        import research_monitoring as rm
        import research_low_score_sharpen as c6
        for fresh, group, model in ((True, nll.BLEND, 'A2'), (False, nll.FALLBACK, 'A2 fallback')):
            context, _, a2 = blocks(fresh=fresh)
            context['p_over_1_5'] = tr.grid_outputs(c6.live_grid(RATES, FIT))['p_over_1_5']
            context['shadow_v4'] = {'margin_distribution': json.loads(__import__('asian_handicap').margins(
                tr.research_grid(RATES)))}
            context[nll.BLOCK] = a2
            row = {**ROW, 'team_research_json': json.dumps(context), 'research_version': context['version'],
                   **tr.outcome_columns(context, 'research_p_'), **tr.view_columns(context)}
            view = rv.research_view(row)
            self.assertEqual(view['model'], model)
            self.assertEqual(view['margin_distribution'], a2['margin_distribution'])
            raw = mr.no_loss(rv.settle(view, row, 'home', .25))
            with patch.object(rv, 'quoted_ah_lines', lambda r: [('home', .25, 1.9, 1.95)]):
                shown = rv.view_ah_no_loss(row, view, {'reason': 'no cagey grid'})
            self.assertAlmostEqual(shown[0]['research'], logistic(raw, STEP[f'{group}|ah_plus']), 9)
            np.testing.assert_allclose(rm.version_grids(context)[0], nll.view_grid(context))
            self.assertTrue(rm.scored_model(context).startswith('A2'))  # counted under its own name, not as C6
            self.assertEqual(nll.view_rates(context), a2['scaled_goal_rates'])
            inspected = master_inspection.research_view(row)
            self.assertEqual(inspected['model'], model)
            self.assertEqual(list(inspected['expected_goals'].values()), a2['scaled_goal_rates'])


class ActivityTest(unittest.TestCase):
    def test_release_and_switch_lines(self):
        import model_activity as ma
        summary = {'research_no_loss_model': {'version': nll.A2_VERSION, 'fixtures_by_group': {'blend': 3}}}
        line = ma.no_loss_model_release_event([], summary)
        self.assertEqual(line['key'], 'release:no_loss_model a2-v1')
        self.assertEqual(line['data']['versions'], {'before': 'c6s2-v1', 'after': 'a2-v1'})
        self.assertIsNone(ma.no_loss_model_release_event([line], summary))
        state = ma.switch_state(REPO / 'master_shortlist_config.json', REPO / 'research_config.json')
        self.assertEqual(state['research_model_domestic'], 'A2')
        before = {k: v for k, v in state.items() if k != 'research_model_domestic'}
        self.assertIn('domestic research model "A2"', ma.switch_event(before, state)['details'])

    def test_the_committed_log_holds_the_release(self):
        import model_activity as ma
        path = REPO / 'football_output_v2' / 'model_activity' / 'activity_log.jsonl'
        keys = [json.loads(line)['key'] for line in path.read_text(encoding='utf-8').splitlines() if line]
        self.assertEqual(keys.count('release:no_loss_model a2-v1'), 1)


def graded(rows):
    return pd.DataFrame([{'fixture_key': f'f{i}', 'market': 'Asian Handicap Home +0.25', 'handicap_side': 'home',
                          'handicap_line': .25, 'week': week, 'research_no_loss_probability': p,
                          'research_no_loss_probability_c6s2': q, 'unit_profit': profit,
                          'no_loss': int(profit >= 0), 'strict_win': int(profit > 0), 'offered_decimal_odds': 1.5,
                          'snapshot_captured_utc': '2026-12-16T10:00:00+00:00'}
                         for i, week, p, q, profit in rows])


class ReviewTest(unittest.TestCase):
    def test_levels_clv_and_difference(self):
        a2 = graded([(1, 'w1', .7, .8, .5), (2, 'w1', .8, .9, -1.), (3, 'w2', .6, .7, 0.), (4, 'w3', .9, .9, .5)])
        c6s2 = graded([(1, 'w1', .8, None, .5), (2, 'w1', .9, None, -1.), (5, 'w2', .7, None, -1.)])
        items = [{'list': n, 'week': w, 'clv': c, 'raw_clv': None if c is None else c + .02} for n, w, c in
                 (('A2', 'w1', -.02), ('A2', 'w2', .01), ('A2', 'w3', None), ('C6S2', 'w1', -.03))]
        out = review.compare(a2, c6s2, items)
        self.assertEqual(out['A2']['picks'], 4)
        self.assertAlmostEqual(out['A2']['level']['predicted_no_loss'], .75)
        self.assertAlmostEqual(out['A2']['level']['delivered_no_loss'], .75)
        self.assertAlmostEqual(out['c6s2_on_a2_picks']['gap']['estimate'], .75 - .825)
        self.assertAlmostEqual(out['A2']['clv']['mean'], -.005)
        self.assertAlmostEqual(out['A2']['raw_clv']['mean'], .015)
        self.assertAlmostEqual(out['a2_minus_c6s2']['no_loss_rate']['estimate'], .75 - 1 / 3)
        self.assertEqual((out['picks_in_both'], out['only_a2'], out['only_c6s2']), (2, 2, 1))
        text = '\n'.join(review.markdown({'version': review.VERSION, 'runs': {'runs': 2}, **out}))
        self.assertIn('| A2 (live) | 4 | 3 | 75.0% | 75.0% |', text)
        self.assertIn('report only', text)

    def archive(self, tmp, version):
        folder = Path(tmp) / 'performance' / 'snapshots' / 'abc'
        folder.mkdir(parents=True)
        (folder / 'selection_summary.json').write_text(json.dumps(
            {'value_rule': ps.RULE_NO_LOSS, 'research_no_loss_model': {'version': version}}), encoding='utf-8')
        return [({'git_commit_sha': 'abc', 'generated_at_utc': '2026-12-16T09:00:00+00:00',
                  'captured_at_utc': '2026-12-16T10:00:00+00:00'}, [], [])]

    def test_only_a2_runs_are_replayed_and_under_c6s2(self):
        import research_rule_review as rrr
        clock, seen = datetime(2026, 12, 20, tzinfo=timezone.utc), []

        def replay(folder, summary, rule):
            seen.append((nll._C6S2_ONLY, rule))
            return pd.DataFrame()
        for version, count in (('c6s2-v1', 0), (nll.A2_VERSION, 1)):
            with tempfile.TemporaryDirectory() as tmp, patch.object(rrr, 'replay', replay):
                out = review.review(tmp, self.archive(tmp, version), [], [], clock)
                self.assertNotIn('unavailable', out)
                self.assertEqual(out['runs'].get('runs', 0), count)
                self.assertTrue(review.markdown(out))
        self.assertEqual(seen, [(True, ps.RULE_NO_LOSS)])
        self.assertFalse(nll._C6S2_ONLY)

    def test_c6s2s_own_review_leaves_a2_runs_out(self):
        import research_no_loss_review as old
        with tempfile.TemporaryDirectory() as tmp:
            out = old.review(tmp, self.archive(tmp, nll.A2_VERSION), [], [],
                             datetime(2026, 12, 20, tzinfo=timezone.utc))
        self.assertEqual(out['runs'], {'A2 runs left out': 1})

    def test_c6s2s_own_review_says_stopped_once_a2_runs_follow(self):
        import research_no_loss_review as old
        import research_rule_review as rrr
        for versions, since in (((nll.VERSION, nll.A2_VERSION, nll.A2_VERSION), '2026-12-15'),
                                ((nll.VERSION, nll.A2_VERSION, nll.VERSION), None), ((nll.VERSION,), None)):
            with tempfile.TemporaryDirectory() as tmp, patch.object(rrr, 'replay', lambda *a: pd.DataFrame()):
                archive = []
                for i, version in enumerate(versions):
                    folder = Path(tmp) / 'performance' / 'snapshots' / f'run{i}'
                    folder.mkdir(parents=True)
                    stamp = f'2026-12-{14 + i}T09:00:00+00:00'
                    (folder / 'selection_summary.json').write_text(json.dumps(
                        {'value_rule': ps.RULE_NO_LOSS, 'generated_at_utc': stamp,
                         'research_no_loss_model': {'version': version}}), encoding='utf-8')
                    archive.append(({'git_commit_sha': f'run{i}', 'generated_at_utc': stamp, 'captured_at_utc': stamp}, [], []))
                out = old.review(tmp, archive, [], [], datetime(2026, 12, 20, tzinfo=timezone.utc))
            if since:
                self.assertTrue(out['stopped']['since_utc'].startswith(since))
                self.assertEqual(out['status'], 'stopped on 15 Dec 2026 (A2 replaced C6S2 as the domestic research model, so '
                                                'no new run counts); last figures: 0 of 150 graded picks, 0 of 3 weeks')
                self.assertIn('| C6S2 (live until 15 Dec 2026) |', '\n'.join(old.markdown(out)))
            else:
                self.assertIsNone(out['stopped'])
                self.assertTrue(out['status'].startswith('collecting'))


if __name__ == '__main__':
    unittest.main()
