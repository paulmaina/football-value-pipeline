"""C6S2 everywhere (Paul, 9 Dec 2026; docs/plan.md, Decisions): the research view switch, the marker frozen at forecast
time, every reader of research probabilities read through it (forecast and offer research_p_*, the master's p_r, gap
and labels, readable views, research monitoring), C6's values kept in c6_* columns, the fallback flag, the run
summary, the activity log, the weekly report section, the harness refusing C6S2 as a declared model, and the two
archived-run checks: with the switch off the stored masters replay byte for byte, and with it on no master pick or
rank (and no value or cagey pick) changes on the most varied of the 10 archived runs before the release (pinned)."""
from __future__ import annotations

import copy
import io
import json
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from offline_test_case import OfflineQuotePolicyTestCase
from slow import slow
import pinned_runs
from test_price_edge_shortlist import NOW
from test_research_no_loss_live import BLENDED, FIT, RATES, ROW, FakeFeatures, c6_context, with_block
from test_research_no_loss_rule import DISTRIBUTION, KINDS, evidence_row, item
import master_reconciliation as mr
import profit_shortlist as ps
import research_no_loss_live as nll
import team_research as tr

REPO = Path(__file__).resolve().parents[1]
OUTPUT = REPO / 'football_output_v2'


def config(tmp, view, no_loss='C6S2'):
    path = Path(tmp) / 'research_config.json'
    body = {'no_loss': {'domestic': no_loss}}
    if view is not None:
        body['research_view'] = view
    path.write_text(json.dumps(body), encoding='utf-8')
    return path


def with_view(group, distribution=BLENDED, over=0.7, **extra):
    """An offer's forecast row with a C6S2 block frozen under the research view."""
    row = with_block(group, distribution, **extra)
    evidence = json.loads(row['team_research_json'])
    evidence[nll.BLOCK][nll.VIEW_KEY] = nll.VIEW_LIVE
    if group == nll.BLEND:
        evidence[nll.BLOCK]['p_over_1_5'] = over
    row['team_research_json'] = json.dumps(evidence)
    return row


class SwitchTest(unittest.TestCase):
    def test_committed_switch_is_c6s2_and_tests_hold_it_at_c6(self):
        self.assertEqual(nll.view_configured(REPO / 'research_config.json'), nll.VIEW_LIVE)
        self.assertEqual(nll.view_configured(), nll.VIEW_ROLLBACK)  # tests/__init__.py: a missing file reads as C6

    def test_values_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(nll.view_configured(config(tmp, 'C6')), 'C6')
            self.assertEqual(nll.view_configured(config(tmp, 'C6S2')), 'C6S2')
            self.assertEqual(nll.view_configured(config(tmp, None)), 'C6')
            with self.assertRaises(ValueError):
                nll.view_configured(config(tmp, 'C6S'))


class BlockMarkerTest(unittest.TestCase):
    def test_view_marks_the_block_and_freezes_the_blended_over_1_5(self):
        import research_low_score_sharpen as c6
        plain = nll.block(ROW, c6_context(), FakeFeatures())
        marked = nll.block(ROW, c6_context(), FakeFeatures(), view=True)
        self.assertNotIn(nll.VIEW_KEY, plain)
        self.assertEqual(marked[nll.VIEW_KEY], nll.VIEW_LIVE)
        self.assertEqual({k: v for k, v in marked.items() if k not in (nll.VIEW_KEY, 'p_over_1_5')}, plain)
        grid = c6.live_grid(marked['blended_goal_rates'], FIT)
        self.assertEqual(marked['p_over_1_5'], tr.grid_outputs(grid)['p_over_1_5'])
        self.assertEqual(nll.view_model(marked), nll.MODEL_C6S2)

    def test_fallback_and_unavailable_blocks_are_marked_and_read_as_c6(self):
        fallback = nll.block(ROW, c6_context(), FakeFeatures(fresh=False), view=True)
        unavailable = nll.block(ROW, c6_context(), None, 'OSError: no export', view=True)
        for found in (fallback, unavailable):
            self.assertEqual(found[nll.VIEW_KEY], nll.VIEW_LIVE)
            self.assertNotIn('p_over_1_5', found)
            self.assertEqual(nll.view_model(found), nll.MODEL_FALLBACK)
            self.assertIsNone(nll.view_context({**c6_context(), nll.BLOCK: found}))

    def test_recorder_marks_only_under_the_view(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(nll, 'Features', lambda clock: FakeFeatures()):
            with patch.object(nll, 'CONFIG', config(tmp, 'C6')):
                self.assertNotIn(nll.VIEW_KEY, nll.Recorder()(ROW, c6_context(), NOW))
            with patch.object(nll, 'CONFIG', config(tmp, 'C6S2')):
                self.assertEqual(nll.Recorder()(ROW, c6_context(), NOW)[nll.VIEW_KEY], nll.VIEW_LIVE)
            with patch.object(nll, 'CONFIG', config(tmp, 'C6S2', no_loss='C6')):
                self.assertIsNone(nll.Recorder()(ROW, c6_context(), NOW))  # no block, no view

    def test_c6_only_ignores_the_view(self):
        context = {**c6_context(), nll.BLOCK: nll.block(ROW, c6_context(), FakeFeatures(), view=True)}
        self.assertIsNotNone(nll.view_block(context))
        with nll.c6_only():
            self.assertIsNone(nll.view_block(context))
            self.assertEqual(tr.view_columns(context), {})


class EnrichTest(OfflineQuotePolicyTestCase):
    def run_enrich(self, view, fresh=True):
        from test_research_v5 import frozen
        row, evidence, cutoff, _ = frozen()
        inputs = {k: v for k, v in row.items() if not k.startswith('research_') and k != 'team_research_json'}
        with tempfile.TemporaryDirectory() as tmp, patch.object(nll, 'CONFIG', config(tmp, view)), \
                patch.object(nll, 'Features', lambda clock: FakeFeatures(fresh=fresh)), \
                patch.object(nll, 'is_domestic_v5', lambda row, context: True), \
                patch.object(tr, 'collect_fixture', side_effect=lambda r, c: copy.deepcopy(evidence)):
            return tr.enrich(pd.DataFrame([inputs]), tmp, fetch=False, clock=lambda: cutoff.to_pydatetime()).iloc[0]

    def test_switch_off_is_byte_identical_to_the_release_before(self):
        off, missing = self.run_enrich('C6'), self.run_enrich(None)
        self.assertEqual(list(off.index), list(missing.index))
        self.assertEqual(off['team_research_json'], missing['team_research_json'])
        for column in nll.FORECAST_VIEW_COLUMNS:
            self.assertNotIn(column, off.index)

    def test_view_reads_the_forecast_through_c6s2_and_keeps_c6_beside_it(self):
        off, on = self.run_enrich('C6'), self.run_enrich('C6S2')
        context = json.loads(on['team_research_json'])
        found = context[nll.BLOCK]
        self.assertEqual(on['research_model'], nll.MODEL_C6S2)
        expected = tr.outcome_columns({'margin_distribution': found['margin_distribution'],
                                       'p_over_1_5': found['p_over_1_5']}, 'research_p_')
        for column, value in expected.items():
            self.assertAlmostEqual(on[column], value, 12)
            self.assertEqual(on['c6_' + column], off[column])
        self.assertNotAlmostEqual(on['research_p_home'], off['research_p_home'], 6)
        off_context = json.loads(off['team_research_json'])
        self.assertEqual({k: v for k, v in context.items() if k != nll.BLOCK},
                         {k: v for k, v in off_context.items() if k != nll.BLOCK})
        self.assertEqual({k: v for k, v in found.items() if k not in (nll.VIEW_KEY, 'p_over_1_5')},
                         off_context[nll.BLOCK])

    def test_fallback_is_c6_exactly_flagged(self):
        off, on = self.run_enrich('C6'), self.run_enrich('C6S2', fresh=False)
        self.assertEqual(on['research_model'], nll.MODEL_FALLBACK)
        for column in ('research_p_home', 'research_p_draw', 'research_p_away', 'research_p_over_1_5'):
            self.assertEqual(on[column], off[column])
            self.assertEqual(on['c6_' + column], off[column])


class OfferTest(OfflineQuotePolicyTestCase):
    def annotate(self, row, market='Asian Handicap Home +0.25', side='home', line=.25, price=1.5, rule=ps.RULE_NO_LOSS):
        return ps.annotate(row, item(market, side, line, price), NOW, 0., rule=rule)

    def test_no_marker_no_view_columns(self):
        for row in (evidence_row(), with_block(nll.BLEND)):
            out = self.annotate(row)
            for column in nll.OFFER_VIEW_COLUMNS:
                self.assertNotIn(column, out)

    def test_view_prices_research_p_on_c6s2_and_keeps_the_no_loss_columns(self):
        before = self.annotate(with_block(nll.BLEND))  # the block without the view: today's no-loss columns
        c6 = self.annotate(evidence_row())
        out = self.annotate(with_view(nll.BLEND))
        probs = ps.probabilities({}, item('Asian Handicap Home +0.25', 'home', .25), {'margin_distribution': BLENDED})
        self.assertEqual(out['research_model'], nll.MODEL_C6S2)
        for k in KINDS:
            self.assertAlmostEqual(out['research_p_' + k], probs['p_' + k], 12)
            self.assertEqual(out['c6_research_p_' + k], c6['research_p_' + k])
        for column in (*ps.NO_LOSS_COLUMNS, *nll.NO_LOSS_MODEL_COLUMNS, 'rank_probability'):
            if column not in ('research_snapshot_id',):  # the frozen JSON carries the marker
                self.assertEqual(out[column], before[column], column)
        self.assertNotEqual(out['profit_probability'], before['profit_probability'])
        self.assertEqual(out['decision'], before['decision'])

    def test_over_1_5_reads_the_frozen_blended_over(self):
        out = self.annotate(with_view(nll.BLEND, over=0.73), 'Over 1.5', None, None, rule=ps.RULE_V3)
        self.assertAlmostEqual(out['research_p_win'], 0.73, 12)
        self.assertEqual(out['research_model'], nll.MODEL_C6S2)

    def test_fallback_and_unavailable_are_c6_flagged(self):
        c6 = self.annotate(evidence_row())
        for group in (nll.FALLBACK, nll.UNAVAILABLE):
            out = self.annotate(with_view(group))
            self.assertEqual(out['research_model'], nll.MODEL_FALLBACK)
            for k in KINDS:
                self.assertEqual(out['research_p_' + k], c6['research_p_' + k])
                self.assertEqual(out['c6_research_p_' + k], c6['research_p_' + k])

    def test_view_no_loss_is_calibrated_per_family(self):
        out = self.annotate(with_view(nll.BLEND))
        raw = out['research_p_win'] + out['research_p_half_win'] + out['research_p_push']
        self.assertAlmostEqual(nll.view_no_loss(out), nll.calibrated(raw, 'ah_plus', nll.BLEND), 12)
        self.assertIsNone(nll.view_no_loss(self.annotate(with_view(nll.FALLBACK))))
        self.assertIsNone(nll.view_no_loss(self.annotate(evidence_row())))

    def test_summary_counts_models(self):
        import price_edge_cagey_shortlist as v28
        frame = pd.DataFrame([{**ROW, 'research_model': nll.MODEL_C6S2},
                              {**ROW, 'research_model': nll.MODEL_C6S2},
                              {**ROW, 'home_team': 'Getafe', 'research_model': nll.MODEL_FALLBACK},
                              {**ROW, 'league': 'UEFA Champions League', 'research_model': None}])
        out = v28.research_view_summary(frame)
        self.assertEqual(out, {'view': 'C6S2', 'fixtures_by_model': {'C6 fallback': 1, 'C6S2': 1},
                               'offers_by_model': {'C6 fallback': 1, 'C6S2': 2}})


def master_record(view_row, c6_row, cagey=(.5, 0, .3, 0, .2), price=1.5):
    record = {'kickoff_utc': NOW.isoformat(), 'league': 'La Liga', 'home_team': 'A', 'away_team': 'B',
              'market': 'Asian Handicap Home +0.25', 'handicap_side': 'home', 'handicap_line': .25,
              'bookmaker': 'Pinnacle', 'offered_decimal_odds': price, 'per_stake_cost': 0.,
              'cagey_input_timing_status': 'SYNCHRONIZED', **{'cagey_p_' + k: v for k, v in zip(KINDS, cagey)}}
    record.update({'research_p_' + k: view_row['research_p_' + k] for k in KINDS})
    if 'research_model' in view_row:
        record.update(research_model=view_row['research_model'],
                      **{'c6_research_p_' + k: c6_row['research_p_' + k] for k in KINDS})
    return record


class MasterTest(OfflineQuotePolicyTestCase):
    def rows(self):
        c6 = ps.annotate(evidence_row(), item('Asian Handicap Home +0.25', 'home', .25), NOW, 0., rule=ps.RULE_NO_LOSS)
        view = ps.annotate(with_view(nll.BLEND), item('Asian Handicap Home +0.25', 'home', .25), NOW, 0.,
                           rule=ps.RULE_NO_LOSS)
        return c6, view

    def test_p_r_gap_and_labels_read_c6s2_with_c6_beside_them(self):
        config = mr.load_config()
        c6, view = self.rows()
        plain = mr.offer_row(master_record(c6, c6), config, None, {}, {})
        out = mr.offer_row(master_record(view, c6), config, None, {}, {})
        expected = nll.view_no_loss(view)
        self.assertAlmostEqual(out['research_no_loss_probability'], expected, 12)
        self.assertAlmostEqual(out['gap_points'], 100 * (expected - out['cagey_no_loss_probability']), 9)
        self.assertEqual(out['research_model'], nll.MODEL_C6S2)
        self.assertEqual(out['c6_research_no_loss_probability'], plain['research_no_loss_probability'])
        self.assertEqual(out['c6_gap_points'], plain['gap_points'])
        self.assertEqual(out['c6_gap_check'], plain['gap_check'])
        self.assertEqual(out['c6_inspection_flag'], plain['inspection_flag'])
        self.assertEqual(out['c6_both_agree'], plain['both_agree'])
        for column in ('new_master_group', 'ranking_no_loss_probability', 'ranking_profit_probability',
                       'market_safety', 'market_price', 'new_master_executable', 'left_out_reason'):
            self.assertEqual(out[column], plain[column], column)
        for column in mr.VIEW_COLUMNS:
            self.assertNotIn(column, plain)

    def test_columns_only_for_view_runs(self):
        self.assertEqual(mr.columns_for(False), mr.COLUMNS)
        self.assertEqual(mr.columns_for(True, True, True)[-len(mr.VIEW_COLUMNS):], mr.VIEW_COLUMNS)
        self.assertFalse(mr.has_view_columns(pd.DataFrame(columns=['research_p_win'])))
        self.assertTrue(mr.has_view_columns(pd.DataFrame(columns=['research_model'])))
        import master_readable
        shown = {column for _, column, _ in master_readable.FIELDS}
        self.assertFalse(shown & set(mr.VIEW_COLUMNS))  # raw files only


class ReadableTest(unittest.TestCase):
    def forecast(self, fresh=True):
        import research_low_score_sharpen as c6
        context = c6_context()
        context['p_over_1_5'] = tr.grid_outputs(c6.live_grid(RATES, FIT))['p_over_1_5']
        context[nll.BLOCK] = nll.block(ROW, context, FakeFeatures(fresh=fresh), view=True)
        row = {**ROW, 'team_research_json': json.dumps(context), 'research_version': context['version']}
        row.update(tr.outcome_columns(context, 'research_p_'))
        row.update(tr.view_columns(context))
        return row, context

    def test_readable_research_is_c6s2_with_calibrated_ah_no_loss(self):
        import readable_views as rv
        row, context = self.forecast()
        view = rv.research_view(row)
        self.assertEqual(view['model'], nll.MODEL_C6S2)
        self.assertEqual(view['margin_distribution'], context[nll.BLOCK]['margin_distribution'])
        np.testing.assert_allclose(view['matrix'], nll.view_grid(context))
        self.assertEqual(view['p_1x2'], [row['research_p_' + k] for k in ('home', 'draw', 'away')])
        raw = mr.no_loss(rv.settle(view, row, 'home', .25))
        with patch.object(rv, 'quoted_ah_lines', lambda r: [('home', .25, 1.9, 1.95)]):
            lines = rv.view_ah_no_loss(row, view, {'reason': 'no cagey grid'})
            plain = rv.view_ah_no_loss(row, {**view, 'model': None}, {'reason': 'no cagey grid'})
        self.assertAlmostEqual(lines[0]['research'], nll.calibrated(raw, 'ah_plus', nll.BLEND), 12)
        self.assertAlmostEqual(plain[0]['research'], raw, 12)

    def test_readable_fallback_is_c6_flagged(self):
        import readable_views as rv
        row, context = self.forecast(fresh=False)
        view = rv.research_view(row)
        self.assertEqual(view['model'], nll.MODEL_FALLBACK)
        self.assertEqual(view['margin_distribution'], context['margin_distribution'])

    def test_without_the_view_nothing_changes(self):
        import readable_views as rv
        context = c6_context()
        row = {**ROW, 'team_research_json': json.dumps(context), 'research_version': context['version'],
               **tr.outcome_columns(context, 'research_p_')}
        self.assertNotIn('model', rv.research_view(row))


class MonitoringTest(unittest.TestCase):
    def test_v5_grid_is_c6s2_for_view_forecasts(self):
        import research_low_score_sharpen as c6
        import research_monitoring as rm
        context = c6_context()
        context['shadow_v4'] = {'margin_distribution': json.loads(__import__('asian_handicap').margins(
            tr.research_grid(RATES)))}
        v5, _ = rm.version_grids(context)
        np.testing.assert_allclose(v5, c6.live_grid(RATES, FIT))
        context[nll.BLOCK] = nll.block(ROW, context, FakeFeatures(), view=True)
        v5, _ = rm.version_grids(context)
        np.testing.assert_allclose(v5, nll.view_grid(context))


class ReviewTest(unittest.TestCase):
    def test_master_and_stake_sections(self):
        import research_no_loss_review as review
        master = pd.DataFrame([
            {'new_master_decision': 'SHORTLISTED', 'research_model': 'C6S2', 'gap_check': 'agree', 'gap_points': 1.,
             'both_agree': True, 'inspection_flag': False, 'c6_research_no_loss_probability': .7, 'c6_gap_points': -9.,
             'c6_gap_check': 'research_more_pessimistic', 'c6_both_agree': False, 'c6_inspection_flag': True},
            {'new_master_decision': 'SHORTLISTED', 'research_model': 'C6 fallback', 'gap_check': 'agree',
             'gap_points': 2., 'both_agree': 'True', 'inspection_flag': 'False', 'c6_research_no_loss_probability': .7,
             'c6_gap_points': 2., 'c6_gap_check': 'agree', 'c6_both_agree': 'True', 'c6_inspection_flag': 'False'},
            {'new_master_decision': 'LEFT_OUT', 'research_model': 'C6S2', 'gap_check': 'agree', 'gap_points': 0.,
             'both_agree': True, 'inspection_flag': True, 'c6_research_no_loss_probability': .7, 'c6_gap_points': 0.,
             'c6_gap_check': 'agree', 'c6_both_agree': True, 'c6_inspection_flag': True},
            {'new_master_decision': 'SHORTLISTED', 'research_model': None, 'gap_check': 'research_too_optimistic',
             'gap_points': 12., 'both_agree': False, 'inspection_flag': False, 'c6_research_no_loss_probability': None,
             'c6_gap_points': None, 'c6_gap_check': None, 'c6_both_agree': None, 'c6_inspection_flag': None}])
        out = review.master_view(master)
        self.assertEqual(out['picks'], 3)  # the UCL row counts as itself in both
        self.assertEqual(out['priced_by_c6s2'], 1)
        self.assertEqual(out['gap_check_changed'], 1)
        self.assertEqual(out['c6s2']['gap_check']['agree'], 2)
        self.assertEqual(out['c6']['gap_check']['research_more_pessimistic'], 1)
        self.assertEqual((out['c6s2']['inspection_flag'], out['c6']['inspection_flag']), (0, 1))
        self.assertEqual((out['c6s2']['both_agree'], out['c6']['both_agree']), (2, 1))
        self.assertIsNone(review.master_view(master.drop(columns=['c6_gap_points'])))
        figures = review.view_figures([(master, None, None), (master, None, None)])
        self.assertEqual(figures['master']['picks'], 6)
        self.assertAlmostEqual(figures['master']['c6']['mean_gap_points'], (-9 + 2 + 12) / 3)
        text = '\n'.join(review.view_markdown(figures))
        self.assertIn('C6S2 everywhere against C6 replayed', text)
        self.assertIn('| C6 (replayed) | 2 | 2 | 2 | 0 | 2 | 2 | +1.7 |', text)

    def test_stakes_on_c6s2_against_c6(self):
        import research_no_loss_review as review
        base = {'value_probability_basis': 'team_form_poisson_v1', 'selection_tier': 'STRICT',
                'offered_decimal_odds': 1.9, 'per_stake_cost': 0., 'shortlist_source': 'value',
                'selection_policy_version': 'x', 'research_model': 'C6S2'}
        rows = [{**base, **{'research_p_' + k: v for k, v in zip(KINDS, (.6, 0, 0, 0, .4))},
                 **{'c6_research_p_' + k: v for k, v in zip(KINDS, (.55, 0, 0, 0, .45))}},
                {**base, **{'research_p_' + k: v for k, v in zip(KINDS, (.5, 0, 0, 0, .5))},
                 **{'c6_research_p_' + k: v for k, v in zip(KINDS, (.5, 0, 0, 0, .5))}}]
        out = review.stakes_view(pd.DataFrame(rows), {'bankroll': 100., 'multiplier': .25, 'max_fraction': .025,
                                                      'max_total_exposure': .1})
        self.assertEqual(out['picks'], 2)
        self.assertEqual(out['picks_with_different_stake'], 1)
        self.assertGreater(out['units_c6s2'], out['units_c6'])
        self.assertIsNone(review.stakes_view(pd.DataFrame(rows).drop(columns=['c6_research_p_win']), None))


class ActivityTest(unittest.TestCase):
    def test_switch_state_and_release_logged_once(self):
        import model_activity as ma
        with tempfile.TemporaryDirectory() as tmp:
            path = config(tmp, 'C6S2')
            state = ma.switch_state(Path(tmp) / 'missing.json', path)
            self.assertEqual(state['research_view'], 'C6S2')
            self.assertIn('research view "C6S2"', ma.switch_settings_text(state))
        summary = {'research_view': {'view': 'C6S2', 'fixtures_by_model': {'C6S2': 3}}}
        line = ma.research_view_release_event([], summary)
        self.assertEqual(line['key'], 'release:research_view C6S2')
        self.assertIsNone(ma.research_view_release_event([line], summary))
        self.assertIsNone(ma.research_view_release_event([], {}))

    def test_the_release_pr_logged_the_switch_and_the_release(self):
        import model_activity as ma
        log = ma.read(REPO / ma.LOG)
        release = ma.last(log, 'release:research_view C6S2')
        self.assertIsNotNone(release)
        self.assertEqual(release['source'], ma.SOURCE_RELEASE)
        state = ma.switch_state(REPO / 'master_shortlist_config.json', REPO / 'research_config.json',
                                REPO / 'cagey_correction_config.json')
        self.assertIsNone(ma.switch_event(ma.last(log, 'switches')['data']['state_after'], state))


class HarnessTest(unittest.TestCase):
    def test_c6s2_is_a_comparison_baseline_never_declared_in_a_v1_declaration(self):
        import evaluation_harness as eh
        self.assertIn('C6S2', eh.COMPARISON_BASELINES)
        self.assertNotIn('C6S2', eh.CANDIDATES)
        for candidate, baseline in (('C6S2', 'C6'), ('C8', 'C6S2')):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'd.json'
                path.write_text(json.dumps({k: 'x' for k in eh.DECLARATION_FIELDS}
                                           | {'candidate': candidate, 'baseline': baseline}), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'comparison baseline'):
                    eh.validate_declaration(path, None, None)


# ---------------------------------------------------------------------------
# Archived runs
# ---------------------------------------------------------------------------

VIEW_RELEASE_KEY = 'release:research_view C6S2'


def view_release_utc() -> pd.Timestamp:
    """When C6S2 everywhere was released: its Release line in the model activity log."""
    for line in (OUTPUT / 'model_activity' / 'activity_log.jsonl').read_text(encoding='utf-8').splitlines():
        record = json.loads(line) if line.strip() else {}
        if record.get('event') == 'Release' and record.get('key') == VIEW_RELEASE_KEY:
            return pd.Timestamp(record['recorded_at_utc'])
    raise AssertionError(f'no {VIEW_RELEASE_KEY!r} line in the model activity log')


def recorded_view(summary: dict):
    """The research view a run's summary records ('C6S2'), or None for a run made without it."""
    view = summary.get('research_view')
    return view.get('view') if isinstance(view, dict) else view


def _runs():
    runs = []
    for folder in (OUTPUT / 'performance' / 'snapshots').iterdir():
        summary = folder / 'selection_summary.json'
        if summary.exists() and (folder / 'predictions.csv').exists():
            data = json.loads(summary.read_text(encoding='utf-8'))
            runs.append((data['generated_at_utc'], folder, data))
    return sorted(runs, key=lambda r: r[0])


# The runs these tests replay, pinned by snapshot id (tests/pinned_runs.py), never "the last n" or "every" run.
# ARCHIVED_RUNS: the last 10 runs generated before the C6S2-everywhere release, 4-8 Dec 2026 (ViewRunsTest checks the
# pins are exactly those). The switch-off replay reads all 10: each replays its stored master from its recorded decision
# rows, which is cheap.
ARCHIVED_RUNS = ('fdfc2e17ef38103f', '7a723fd7166c311b', '3e54872cbb5fee65', 'b983dc41bc1d4758', '19200cd050050eda',
                 '4e930c48e895b7d0', '739f798e138ed73e', '74f1f40ec5bdaee1', 'fa5ce6910437721e', 'c3e4b1370dd55ea9')
# The pick-invariance replay rebuilds every list twice per run, so it reads the most varied of the 10 (14 Dec 2026;
# cut from 10 runs: each dropped run's case is covered by a kept one, docs/plan.md, Decisions, "CI speed"):
#   fdfc2e17ef38103f  Fri 4 Dec: domestic slate only, master picks in both market groups (4 AH, 2 win/double chance)
#   19200cd050050eda  Sun 6 Dec: domestic and UCL mixed, a full 15-pick AH master, the view moves research and gaps
#   c3e4b1370dd55ea9  Tue 8 Dec: midweek UCL and UEL with domestic fixtures, market-ratio master, the live no-loss rule,
#                     native C6S2 blocks, and the only master rows outside the view (UCL/UEL, CE3n)
#   fa5ce6910437721e  Tue 8 Dec: as above, but no decision row is read through the view (no view columns written)
PICK_INVARIANCE_RUNS = ('fdfc2e17ef38103f', '19200cd050050eda', 'c3e4b1370dd55ea9', 'fa5ce6910437721e')
# Runs made under the view, replayed under their frozen markers (was every view run, 16 by 13 Dec and 3 more a day):
#   f0cd67614c025a14  Wed 9 Dec 08:49: the first view run, midweek UCL and UEL with domestic fixtures
#   3ba1ef271b1a61ae  Thu 10 Dec 13:49: UEL and eight domestic leagues, one C6 fallback block
#   de9b00cde11abb38  Sun 13 Dec 12:25: domestic weekend, eight leagues
VIEW_RUNS = ('f0cd67614c025a14', '3ba1ef271b1a61ae', 'de9b00cde11abb38')


def pinned(names):
    """(folder, summary) of each pinned run, in generation order."""
    runs = [(folder, json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8')))
            for folder in pinned_runs.snapshots(*names)]
    return sorted(runs, key=lambda r: r[1]['generated_at_utc'])


def archived_runs(names=ARCHIVED_RUNS):
    return pinned(names)


def view_runs():
    return pinned(VIEW_RUNS)


def same_table(stored: pd.DataFrame, replayed: pd.DataFrame) -> list:
    """Columns that differ: same rows, order and columns; text exactly, numbers to 1e-9 (the stored files were written
    on Linux CI; another platform's floating point differs in the last bits)."""
    if list(stored.columns) != list(replayed.columns) or len(stored) != len(replayed):
        return ['shape or columns']
    out = []
    for column in stored.columns:
        a = pd.to_numeric(stored[column], errors='coerce')
        b = pd.to_numeric(replayed[column].replace('', None), errors='coerce')
        if a.notna().any() or b.notna().any():
            a, b = a.astype(float).to_numpy(), b.astype(float).to_numpy()
            if not (np.array_equal(np.isnan(a), np.isnan(b))
                    and np.allclose(np.nan_to_num(a), np.nan_to_num(b), rtol=1e-9, atol=1e-9)):
                out.append(column)
        elif not stored[column].fillna('').astype(str).reset_index(drop=True).equals(
                replayed[column].fillna('').astype(str).replace('nan', '').reset_index(drop=True)):
            out.append(column)
    return out


def arms(predictions: pd.DataFrame):
    """(without the view, with the view): the same C6S2 blocks in both (each forecast's own where it has one, else a
    synthetic blend on perturbed rates, every fourth a C6 fallback), the view marker and columns only in the second."""
    import research_low_score_sharpen as c6
    from asian_handicap import margins
    plain, viewed = [], []
    for i, row in enumerate(predictions.astype(object).where(predictions.notna(), None).to_dict('records')):
        context = tr.decode(row.get('team_research_json'))
        if context.get('version') not in tr.C6_VERSIONS or not context.get('c6_fit') \
                or len(context.get('goal_rates') or []) != 2 or not context.get('margin_distribution'):
            plain.append(row)
            viewed.append(row)
            continue
        if nll.BLOCK not in context:
            if i % 4 == 3:
                context[nll.BLOCK] = {'version': nll.VERSION, 'group': nll.FALLBACK, 'reason': 'synthetic'}
            else:
                rates = [float(context['goal_rates'][0]) * 1.15, float(context['goal_rates'][1]) * 0.9]
                context[nll.BLOCK] = {'version': nll.VERSION, 'group': nll.BLEND, 'blended_goal_rates': rates,
                                      'margin_distribution': json.loads(margins(c6.live_grid(rates,
                                                                                             context['c6_fit'])))}
        plain.append({**row, 'team_research_json': json.dumps(context, sort_keys=True)})
        marked = copy.deepcopy(context)
        nll.mark_view(marked[nll.BLOCK], marked)
        viewed.append({**row, 'team_research_json': json.dumps(marked, sort_keys=True), **tr.view_columns(marked)})
    return pd.DataFrame(plain), pd.DataFrame(viewed)


def build(folder, summary, predictions):
    import master_shortlist as ms
    import narrow_margin
    import performance_tracking as pt
    import price_edge_cagey_shortlist as v28
    from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
    settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'], 'value_rule': ps.RULE_NO_LOSS}
    model = narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version') else None
    with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
        warnings.simplefilter('ignore')
        selected, decisions, run = v28.build_shortlist(predictions, pt.utc(summary['generated_at_utc']), None,
                                                       summary.get('quote_execution_policy'), settings=settings,
                                                       model=model)
        master, _ = ms.previous_live(decisions, summary.get('generated_at_utc'), predictions,
                                     summary.get('cagey_model_version'), ms.cagey_settings(summary), None,
                                     ms.recorded_ratio(summary.get('master_shortlist')))
    return selected, decisions, master, run


PICK = ['new_master_rank', 'new_master_tier', 'new_master_decision', 'kickoff_utc', 'league', 'home_team', 'away_team',
        'market', 'handicap_side', 'handicap_line', 'bookmaker', 'offered_decimal_odds', 'new_master_group',
        'ranking_no_loss_probability']


@slow
class ArchivedRunsTest(OfflineQuotePolicyTestCase):
    def test_switch_off_replays_the_stored_masters_byte_for_byte(self):
        import decision_history
        import master_heads_up
        import master_shortlist as ms
        from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
        checked = 0
        for folder, summary in archived_runs():
            path = decision_history.recorded_for_run(OUTPUT / 'raw' / decision_history.FOLDER,
                                                     folder / 'run_manifest.json', summary.get('generated_at_utc'))
            if path is None:
                continue
            decisions = pd.read_csv(io.BytesIO(decision_history.read_bytes(path)), low_memory=False)
            predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
            with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
                warnings.simplefilter('ignore')
                frame, _ = ms.previous_live(decisions, summary.get('generated_at_utc'), predictions,
                                            summary.get('cagey_model_version'), ms.cagey_settings(summary),
                                            master_heads_up.recorded(summary),
                                            ms.recorded_ratio(summary.get('master_shortlist')))
            stored = pd.read_csv(folder / 'master_shortlist.csv', low_memory=False)
            self.assertTrue(ms.matches_new(stored, frame), folder.name)
            self.assertFalse(set(mr.VIEW_COLUMNS) & set(frame.columns))
            checked += 1
        self.assertGreaterEqual(checked, 5)

    def test_no_master_pick_or_rank_changes_across_the_pinned_runs(self):
        runs = archived_runs(PICK_INVARIANCE_RUNS)
        self.assertEqual(len(runs), len(PICK_INVARIANCE_RUNS))
        research_moved = gap_moved = 0
        for folder, summary in runs:
            plain, viewed = arms(pd.read_csv(folder / 'predictions.csv', low_memory=False))
            sel_a, dec_a, master_a, run_a = build(folder, summary, plain)
            sel_b, dec_b, master_b, run_b = build(folder, summary, viewed)
            name = folder.name
            picks_a = master_a.loc[master_a.new_master_decision.eq('SHORTLISTED'), PICK].reset_index(drop=True)
            picks_b = master_b.loc[master_b.new_master_decision.eq('SHORTLISTED'), PICK].reset_index(drop=True)
            pd.testing.assert_frame_equal(picks_a, picks_b, obj=f'{name} master picks')
            pd.testing.assert_series_equal(master_a.new_master_decision, master_b.new_master_decision, obj=name)
            identity = ['kickoff_utc', 'home_team', 'market', 'offered_decimal_odds', 'research_no_loss_probability']
            pd.testing.assert_frame_equal(sel_a[identity].reset_index(drop=True), sel_b[identity].reset_index(drop=True),
                                          obj=f'{name} value list')
            pd.testing.assert_series_equal(dec_a.cagey_tier_decision, dec_b.cagey_tier_decision, obj=name)
            pd.testing.assert_series_equal(dec_a.decision, dec_b.decision, obj=name)
            self.assertFalse(set(nll.OFFER_VIEW_COLUMNS) & set(dec_a.columns))
            self.assertFalse(set(mr.VIEW_COLUMNS) & set(master_a.columns))
            self.assertNotIn('research_view', run_a)
            self.assertEqual('research_view' in run_b, 'research_model' in dec_b, name)
            if 'research_model' in dec_b:
                moved = ~np.isclose(pd.to_numeric(dec_a.research_p_win, errors='coerce'),
                                    pd.to_numeric(dec_b.research_p_win, errors='coerce'), equal_nan=True)
                research_moved += int(moved.sum())
            self.assertEqual(set(mr.VIEW_COLUMNS) <= set(master_b.columns), 'research_model' in dec_b, name)
            if len(master_b) and 'research_model' in dec_b:
                gap_moved += int((~np.isclose(pd.to_numeric(master_a.gap_points, errors='coerce'),
                                              pd.to_numeric(master_b.gap_points, errors='coerce'),
                                              equal_nan=True)).sum())
                viewed_rows = master_b.research_model.notna()  # UCL/UEL rows (CE3n) carry no view
                pd.testing.assert_series_equal(pd.to_numeric(master_a.gap_points[viewed_rows]).rename('g'),
                                               pd.to_numeric(master_b.c6_gap_points[viewed_rows]).rename('g'),
                                               check_dtype=False, obj=f'{name} C6 gap kept beside')
                pd.testing.assert_series_equal(pd.to_numeric(master_a.gap_points[~viewed_rows]).rename('g'),
                                               pd.to_numeric(master_b.gap_points[~viewed_rows]).rename('g'),
                                               check_dtype=False, obj=f'{name} rows outside the view')
                self.assertTrue(master_b.c6_gap_points[~viewed_rows].isna().all())
        self.assertGreater(research_moved, 0)  # the view did take effect
        self.assertGreater(gap_moved, 0)


@slow
class ViewRunsTest(OfflineQuotePolicyTestCase):
    """Runs made under C6S2 everywhere replay under their recorded view: the frozen markers decide, whatever the switch
    says (tests hold it at C6)."""

    def test_archived_runs_stop_before_the_release(self):
        runs = archived_runs()
        self.assertEqual(len(runs), 10)
        release = view_release_utc()
        self.assertTrue(all('research_view' not in s and pd.Timestamp(s['generated_at_utc']) < release
                            for _, s in runs))
        # The pins are exactly the last 10 runs generated before the release (no later run can change that).
        before = [folder.name for stamp, folder, data in _runs()
                  if 'research_view' not in data and pd.Timestamp(stamp) < release]
        self.assertEqual([folder.name for folder, _ in runs], before[-10:])
        self.assertTrue(set(PICK_INVARIANCE_RUNS) <= set(ARCHIVED_RUNS))

    def test_view_runs_are_runs_made_under_the_view(self):
        self.assertEqual([recorded_view(s) for _, s in view_runs()], [nll.VIEW_LIVE] * len(VIEW_RUNS))

    def test_view_runs_replay_their_stored_master_and_value_list(self):
        import decision_history
        import master_heads_up
        import master_shortlist as ms
        import narrow_margin
        import performance_tracking as pt
        import price_edge_cagey_shortlist as v28
        from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
        runs = view_runs()
        self.assertEqual(nll.view_configured(), nll.VIEW_ROLLBACK)  # replays follow the frozen markers
        for folder, summary in runs:
            name = folder.name
            path = decision_history.recorded_for_run(OUTPUT / 'raw' / decision_history.FOLDER,
                                                     folder / 'run_manifest.json', summary.get('generated_at_utc'))
            self.assertIsNotNone(path, name)
            decisions = pd.read_csv(io.BytesIO(decision_history.read_bytes(path)), low_memory=False)
            predictions = pd.read_csv(folder / 'predictions.csv', low_memory=False)
            with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
                warnings.simplefilter('ignore')
                frame, _ = ms.previous_live(decisions, summary.get('generated_at_utc'), predictions,
                                            summary.get('cagey_model_version'), ms.cagey_settings(summary),
                                            master_heads_up.recorded(summary),
                                            ms.recorded_ratio(summary.get('master_shortlist')))
                settings = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                            'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                            'shortlist_lookahead_hours': summary['shortlist_lookahead_hours'],
                            'value_rule': summary['value_rule']}
                model = (narrow_margin.load(summary['cagey_model_version']) if summary.get('cagey_model_version')
                         else None)
                selected, rebuilt, run = v28.build_shortlist(predictions, pt.utc(summary['generated_at_utc']), None,
                                                             summary.get('quote_execution_policy'), settings=settings,
                                                             model=model)
            stored = pd.read_csv(folder / 'master_shortlist.csv', low_memory=False)
            self.assertTrue(ms.matches_new(stored, frame), name)
            self.assertTrue(set(mr.VIEW_COLUMNS) <= set(frame.columns), name)
            self.assertTrue(set(mr.VIEW_COLUMNS) <= set(stored.columns), name)
            value = pd.read_csv(folder / 'shortlist.csv', low_memory=False)
            self.assertEqual(same_table(value, selected), [], name)
            self.assertTrue(set(nll.OFFER_VIEW_COLUMNS) <= set(rebuilt.columns), name)
            self.assertTrue(set(nll.OFFER_VIEW_COLUMNS) <= set(decisions.columns), name)
            self.assertEqual(run.get('research_view'), summary['research_view'], name)


if __name__ == '__main__':
    unittest.main()
