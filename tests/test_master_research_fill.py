"""Master fill policy (b), the research-fill floor (Paul, 15 Dec 2026; docs/plan.md Decisions, "Master fill policy
(b)"): research may fill a master slot only when the market no-loss on that same line is at least 0.75; otherwise the
slot stays empty. Runs record the floor and replay under it; earlier runs replay as they were.

Fixtures, temporary folders and pinned archived runs only: no test reads the latest live run."""
from __future__ import annotations

import io
import json
import sys
import unittest
import warnings
from pathlib import Path

import pandas as pd

import master_reconciliation as mr
import master_shortlist as ms
import model_activity as ma
import research_fill_review as rfr
import pinned_runs
from slow import slow

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
# Runs made before the floor, pinned by id: the only run of the Asian-handicap-only master (v20, 14 Dec 2026 16:00),
# one of the market ratio (v19) and one of the previous master alone (v18).
PRE_RELEASE_RUNS = ('1cae94bc4999b384', 'a4f83a638b2d3f77', '9e73eccb01e322cd')


def row(match, ranking, value=True, cagey=False, profit=0.6, cagey_column=None):
    return {'_match': match, 'new_master_group': 'included' if ranking is not None and ranking >= 0.75 else 'fill',
            'ranking_no_loss_probability': ranking, 'ranking_profit_probability': profit,
            'cagey_no_loss_probability': cagey_column, 'offered_decimal_odds': 1.8, 'in_value_shortlist': value,
            'in_cagey_tier': cagey, 'kickoff_utc': '2026-12-19T15:00:00Z', 'market': 'Asian Handicap Home -0.50'}


class ConfigTest(unittest.TestCase):
    def test_the_floor_is_live_at_075_and_rolls_back_to_null(self):
        self.assertEqual(ms.research_fill_floor(), 0.75)
        block = ms.load_config()['research_fill']
        self.assertIn('Paul, 15 Dec 2026', block['decided'])
        self.assertIn('null', block['note'])  # the rollback, recorded in the config note
        self.assertIsNone(ms.research_fill_floor({'research_fill': {'min_market_no_loss': None}}))
        self.assertIsNone(ms.research_fill_floor({}))  # configs before the floor
        for bad in ({'research_fill': {}}, {'research_fill': {'min_market_no_loss': 1.5}},
                    {'research_fill': {'min_market_no_loss': '0.75'}}, {'research_fill': {'min_market_no_loss': True}},
                    {'research_fill': 0.75}):
            with self.assertRaises(ValueError):
                ms.research_fill_floor(bad)

    def test_runs_record_the_floor_and_earlier_runs_none(self):
        self.assertEqual(ms.recorded_research_fill({'research_fill': {'min_market_no_loss': 0.75}}), 0.75)
        self.assertIsNone(ms.recorded_research_fill({'version': ms.VERSION_AH_LIVE}))
        self.assertIsNone(ms.recorded_research_fill(None))


class GateTest(unittest.TestCase):
    def picked(self, floor, rows):
        if floor is not None:
            mr.research_fill(rows, floor)
        mr.select(rows, 15)
        return sorted(r['_match'] for r in rows if r.get('new_master_decision') == 'SHORTLISTED')

    def test_only_research_only_nominations_below_the_floor_are_withdrawn(self):
        rows = lambda: [row('m1', 0.82), row('m2', 0.75), row('m3', 0.7499), row('m4', 0.60, cagey=True),
                        row('m5', 0.60, value=False, cagey=True), row('m6', None), row('m7', None, cagey_column=0.8)]
        self.assertEqual(self.picked(None, rows()), ['m1', 'm2', 'm3', 'm4', 'm5'])  # no ranking figure: no pick
        withdrawn = rows()
        self.assertEqual(mr.research_fill(withdrawn, 0.75), 2)  # m3 below, m6 without any market figure
        # m7 keeps its nomination (the cagey column is read where the ranking figure is missing).
        self.assertEqual([r['_match'] for r in withdrawn if r.get('new_master_nominated') is False], ['m3', 'm6'])
        # m4 is nominated by the cagey tier too, so it is never a research fill.
        self.assertEqual(self.picked(0.75, rows()), ['m1', 'm2', 'm4', 'm5'])

    def test_the_slot_stays_empty_with_its_own_reason(self):
        rows = [row('m1', 0.70), row('m1', 0.72, profit=0.5)]
        self.assertEqual(self.picked(0.75, rows), [])
        self.assertEqual({r['new_master_decision'] for r in rows}, {'NOT_SELECTED'})
        self.assertEqual({r['new_master_reason'] for r in rows}, {mr.RESEARCH_FILL_REASON})

    def test_the_same_rule_as_pr_328_policy_b(self):
        import research_fill_policy as rfp
        rows = lambda: [row('m1', 0.82), row('m2', 0.77), row('m3', 0.70), row('m4', 0.60, cagey=True), row('m5', None)]
        live = self.picked(0.75, rows())
        study = rows()
        with rfp.with_policy(0.75):
            mr.select(study, 15)
        self.assertEqual(live, sorted(r['_match'] for r in study if r.get('new_master_decision') == 'SHORTLISTED'))

    def test_research_only_reads_booleans_and_their_csv_text(self):
        self.assertTrue(mr.research_only({'in_value_shortlist': True, 'in_cagey_tier': False}))
        self.assertTrue(mr.research_only({'in_value_shortlist': 'True', 'in_cagey_tier': 'False'}))
        self.assertFalse(mr.research_only({'in_value_shortlist': True, 'in_cagey_tier': 'True'}))
        self.assertFalse(mr.research_only({'in_value_shortlist': None, 'in_cagey_tier': None}))


class LiveMasterTest(unittest.TestCase):
    """On a real frozen forecast (Brighton v Brentford, 8 Nov 2026), the decision rows as nominated then."""

    @classmethod
    def setUpClass(cls):
        from test_master_reconciliation import production_run
        cls.predictions, cls.decisions, cls.summary = production_run()

    def live(self, decisions=None, **kwargs):
        run = json.loads(json.dumps(self.summary))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            frame, info = ms.previous_live(self.decisions if decisions is None else decisions,
                                           run.get('generated_at_utc'), self.predictions,
                                           run.get('cagey_model_version'), ms.cagey_settings(run), None,
                                           ah_only=True, **kwargs)
        return frame, json.loads(json.dumps(info, default=str))

    def as_research_only(self):
        """The fixture's decision rows with every nomination the research list's alone (no cagey tier)."""
        decisions = self.decisions.copy()
        nominated = decisions.cagey_tier_decision.eq('SHORTLISTED') | decisions.decision.eq('SHORTLISTED')
        decisions.loc[nominated, 'decision'] = 'SHORTLISTED'
        decisions.loc[nominated, 'cagey_tier_decision'] = 'NOT_SELECTED'
        return decisions

    def test_no_floor_is_exactly_the_master_without_it(self):
        frame, info = self.live()
        off, off_info = self.live(research_fill=None)
        self.assertEqual(frame.to_csv(index=False), off.to_csv(index=False))
        self.assertEqual(info, off_info)
        self.assertNotIn(mr.RESEARCH_FILL_COLUMN, frame.columns)
        self.assertNotIn('research_fill', info)

    def test_the_floor_withdraws_research_fills_below_it_records_and_replays(self):
        decisions = self.as_research_only()
        before, _ = self.live(decisions, research_fill=0.75)
        self.assertEqual(before.new_master_decision.eq('SHORTLISTED').sum(), 1)  # a research fill at 0.764
        frame, info = self.live(decisions, research_fill=0.80)  # above it: refused, and nothing else qualifies
        self.assertEqual(frame.columns[-1], mr.RESEARCH_FILL_COLUMN)
        self.assertTrue(frame[mr.RESEARCH_FILL_COLUMN].eq(0.80).all())
        self.assertEqual(list(frame.columns), list(before.columns))
        self.assertEqual(info['version'], ms.VERSION_AH_LIVE)  # the master's version is unchanged
        section = info['research_fill']
        self.assertEqual((section['version'], section['min_market_no_loss']), (mr.RESEARCH_FILL_VERSION, 0.80))
        refused = frame.new_master_reason.eq(mr.RESEARCH_FILL_REASON)
        self.assertGreater(section['refused_offers'], 0)
        self.assertEqual(section['refused_offers'], int(refused.sum()))
        self.assertTrue(frame.loc[refused, 'new_master_decision'].eq('NOT_SELECTED').all())
        self.assertEqual((section['research_fills'], int(frame.new_master_decision.eq('SHORTLISTED').sum())), (0, 0))
        replayed, replayed_info = self.live(decisions, research_fill=ms.recorded_research_fill(info))
        self.assertTrue(ms.matches_new(frame, replayed))
        self.assertEqual(replayed_info, info)

    def test_a_floor_nothing_falls_below_changes_no_pick(self):
        before, _ = self.live()
        frame, info = self.live(research_fill=1e-9)
        self.assertEqual(info['research_fill']['refused_offers'], 0)
        self.assertEqual(before.to_csv(index=False), frame.drop(columns=[mr.RESEARCH_FILL_COLUMN]).to_csv(index=False))


class WeeklyReviewTest(unittest.TestCase):
    def graded(self):
        base = {'new_master_decision': 'SHORTLISTED', 'unit_profit': 0.4}
        return pd.DataFrame([
            {**base, 'in_value_shortlist': True, 'in_cagey_tier': False, 'ranking_no_loss_probability': 0.80,
             'research_no_loss_probability': 0.70, 'result_status': 'WON', mr.RESEARCH_FILL_COLUMN: 0.75},
            {**base, 'in_value_shortlist': 'True', 'in_cagey_tier': 'False', 'ranking_no_loss_probability': 0.76,
             'research_no_loss_probability': 0.72, 'result_status': 'LOST', 'unit_profit': -1.0,
             mr.RESEARCH_FILL_COLUMN: 0.75},
            {**base, 'in_value_shortlist': False, 'in_cagey_tier': True, 'ranking_no_loss_probability': 0.85,
             'result_status': 'HALF_WON', mr.RESEARCH_FILL_COLUMN: 0.75},
            {**base, 'in_value_shortlist': True, 'in_cagey_tier': False, 'ranking_no_loss_probability': 0.60,
             'research_no_loss_probability': 0.65, 'result_status': 'WON', mr.RESEARCH_FILL_COLUMN: None},
            {**base, 'in_value_shortlist': True, 'in_cagey_tier': False, 'ranking_no_loss_probability': 0.78,
             'research_no_loss_probability': 0.7, 'result_status': None, 'unit_profit': None,
             mr.RESEARCH_FILL_COLUMN: 0.75}])

    def test_counts_and_grades_only_picks_made_under_the_floor(self):
        info = rfr.review(self.graded())
        self.assertEqual((info['picks'], info['floors']), (4, [0.75]))  # the pre-floor pick is left out
        fills, cagey = info['research_fills'], info['cagey_picks']
        self.assertEqual((fills['picks'], fills['graded'], cagey['picks'], cagey['graded']), (3, 2, 1, 1))
        self.assertAlmostEqual(fills['no_loss_rate'], 0.5)
        self.assertAlmostEqual(fills['predicted_no_loss'], 0.78)
        self.assertAlmostEqual(fills['research']['predicted_no_loss'], 0.71)
        self.assertAlmostEqual(fills['return_per_bet'], -0.3)
        self.assertAlmostEqual(cagey['no_loss_rate'], 1.0)

    def test_no_pick_under_the_floor_and_the_weekly_report(self):
        import price_edge_tracking as pet
        empty = rfr.review(self.graded().iloc[3:4])
        self.assertEqual((empty['picks'], empty['research_fills']['graded']), (0, 0))
        self.assertEqual(rfr.review(pd.DataFrame())['picks'], 0)
        frozen = pinned_runs.fixture(REPO / 'tests' / 'fixtures' / 'price_edge_summary_2026-12-13.json')
        summary = json.loads(frozen.read_text(encoding='utf-8'))
        self.assertNotIn('Master research fills under the floor', pet.report(summary))  # earlier summaries
        text = pet.report({**summary, rfr.KEY: rfr.review(self.graded())})
        self.assertIn('## Master research fills under the floor (since 15 Dec 2026; report only)', text)
        self.assertIn('| research fills | 3 | 2 | 50.0% |', text)


class ActivityTest(unittest.TestCase):
    def test_the_switch_and_its_release_are_logged_once(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            config = json.loads(ms.CONFIG.read_text(encoding='utf-8'))
            path = Path(tmp) / 'master.json'
            path.write_text(json.dumps(config), encoding='utf-8')
            state = ma.switch_state(path, REPO / 'research_config.json')
            self.assertEqual(state['master_fill_floor'], 0.75)
            config['research_fill']['min_market_no_loss'] = None
            path.write_text(json.dumps(config), encoding='utf-8')
            self.assertIsNone(ma.switch_state(path, REPO / 'research_config.json')['master_fill_floor'])
            del config['research_fill']
            path.write_text(json.dumps(config), encoding='utf-8')
            self.assertNotIn('master_fill_floor', ma.switch_state(path, REPO / 'research_config.json'))
        summary = {'master_shortlist': {'research_fill': {'version': mr.RESEARCH_FILL_VERSION,
                                                           'min_market_no_loss': 0.75}}}
        line = ma.research_fill_release_event([], summary, '2026-12-15T05:45:00Z')
        self.assertEqual(line['key'], 'release:master research fill')
        self.assertEqual(line['data']['min_market_no_loss'], 0.75)
        self.assertIsNone(ma.research_fill_release_event([line], summary, '2026-12-16T05:45:00Z'))
        self.assertIsNone(ma.research_fill_release_event([], {'master_shortlist': {}}, '2026-12-15T05:45:00Z'))


@slow
class PreReleaseReplayTest(unittest.TestCase):
    """Runs made before the floor replay under their own rule with today's code and config: no floor applied, the
    replay byte for byte the same whether or not a live floor is in force, and the archived master and summary matched
    within the workflow check's tolerances. The archive was written on the forecast runner; a replay elsewhere, Linux
    CI included, can differ in the last digit of some floats with the code before the release too, so bytes against
    the archive are not asserted. The before-vs-after byte comparison (the code before the release against this code
    on one machine) is run by scripts/research_fill_release_check.py --code-before; its committed result is checked
    below."""

    def test_pinned_pre_release_runs_replay_exactly(self):
        import research_fill_release_check as check
        for name in PRE_RELEASE_RUNS:
            folder = pinned_runs.snapshot(name, 'master_shortlist.csv', 'run_manifest.json')
            summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
            self.assertIsNone(ms.recorded_research_fill(summary['master_shortlist']), name)
            with ms.research_fill_scope(None):
                result = check.replay_run(folder, summary)
            if result is None:
                pinned_runs.missing(f'{name}: its recorded decision rows are not in this checkout')
            stored, frame, built = result
            with ms.research_fill_scope(0.75):
                _, live_frame, live_built = check.replay_run(folder, summary)
            self.assertEqual(check.csv_bytes(frame), check.csv_bytes(live_frame), f'{name} master')
            self.assertEqual(check.summary_bytes(built), check.summary_bytes(live_built), f'{name} summary')
            self.assertNotIn(mr.RESEARCH_FILL_COLUMN, frame.columns, name)
            self.assertNotIn('research_fill', built, name)
            self.assertTrue(ms.matches_new(pd.read_csv(io.BytesIO(stored), low_memory=False), frame), name)
            self.assertTrue(check.same_json(built, summary['master_shortlist']), name)


class ReleaseCheckRecordTest(unittest.TestCase):
    """The committed release check: every pre-release run replayed byte for byte the same with the code before the
    release and with this code, and matched the archive on values, with no floor applied."""

    def test_committed_replay_record(self):
        path = Path(__file__).resolve().parents[1] / 'evaluation' / 'research_fill_release' / 'results.json'
        result = json.loads(path.read_text(encoding='utf-8'))
        self.assertTrue(result['code_before'])
        rows = [r for r in result['replay'] if r['replayed']]
        self.assertEqual(len(rows), len(result['replay']))
        self.assertGreaterEqual(len(rows), 30)
        for row in rows:
            self.assertTrue(row['before_code_identical'], row['snapshot'])
            self.assertTrue(row['same_values'] and row['summary_same_values'], row['snapshot'])
            self.assertFalse(row['floor_applied'], row['snapshot'])
            self.assertIsNone(row['recorded_floor'], row['snapshot'])


if __name__ == '__main__':
    unittest.main()
