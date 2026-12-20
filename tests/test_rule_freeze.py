"""The rule freeze and rule scorecard section of the weekly price-edge report (Paul, 20 Dec 2026; docs/plan.md
Decisions, "Rule freeze and rule scorecard"), report only: RULE REVIEW DUE at 150 graded frozen-version Lucky picks or
on the review date, RULES CHANGED DURING THE FREEZE when a setting differs from rule_freeze.json, and each live rule's
two groups since it went live.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import master_reconciliation as mr
import rule_freeze as rf

REPO = Path(__file__).resolve().parents[1]
CLOCK = pd.Timestamp('2026-12-27T12:00:00Z')


def config(**extra):
    base = {'frozen_from_utc': '2026-12-20T19:30:00Z', 'lucky_version': 'lucky-picks-v12',
            'review_graded_lucky_picks': 3, 'review_by': '2027-01-17', 'frozen_settings': {}}
    return {**base, **extra}


def lucky(n, status, group='Tier 1 plus', version='lucky-picks-v12', captured='2026-12-21T08:00:00Z',
          clv=None, profit=None):
    return {'fixture_id': n, 'home_team': f'H{n}', 'away_team': f'A{n}', 'kickoff_utc': '2026-12-21T15:00:00Z',
            'lucky_version': version, 'lucky_draw_group': group, 'snapshot_captured_utc': captured,
            'result_status': status, 'clv': clv, 'unit_profit': profit}


def write_configs(directory: Path, lucky_live='lucky-picks-v12', drift=0.5):
    (directory / 'master_shortlist_config.json').write_text(json.dumps({
        'live': 'previous', 'odds_window': {'min_odds_exclusive': 1.2, 'max_odds_inclusive': 1.5},
        'research_fill': {'min_market_no_loss': 0.75}, 'home_preference': {'max_no_loss_behind': 0.02},
        'price_drift': {'max_points_against': drift}, 'research_gap': {'min_points_above_cagey': 4.0}}))
    (directory / 'cagey_correction_config.json').write_text(json.dumps({
        'value_rule': 'v', 'cagey_tier_rule': 'c', 'excluded_markets': ['b', 'a']}))
    (directory / 'lucky_picks_config.json').write_text(json.dumps({'live': lucky_live}))


class GroupTest(unittest.TestCase):
    def test_counts_lost_and_half_lost_and_skips_ungraded(self):
        frame = pd.DataFrame([{'result_status': 'WON', 'unit_profit': 0.4, 'clv': -0.02},
                              {'result_status': 'LOST', 'unit_profit': -1.0, 'clv': 0.01},
                              {'result_status': 'HALF_LOST', 'unit_profit': -0.5, 'clv': None},
                              {'result_status': None, 'unit_profit': None, 'clv': -0.03}])
        got = rf.group(frame)
        self.assertEqual((got['picks'], got['graded'], got['lost']), (4, 3, 2))
        self.assertAlmostEqual(got['lost_share'], 2 / 3)
        self.assertAlmostEqual(got['return_per_bet'], (0.4 - 1.0 - 0.5) / 3)
        self.assertAlmostEqual(got['clv'], (-0.02 + 0.01 - 0.03) / 3)
        self.assertEqual(got['clv_picks'], 3)
        self.assertAlmostEqual(got['beat_close'], 1 / 3)

    def test_empty_group(self):
        got = rf.group(pd.DataFrame())
        self.assertEqual((got['picks'], got['graded'], got['lost_share'], got['clv']), (0, 0, None, None))


class FreezeTest(unittest.TestCase):
    def review(self, rows, clock=CLOCK, **settings):
        with tempfile.TemporaryDirectory() as tmp:
            write_configs(Path(tmp), **settings)
            frozen = rf.current_settings(Path(tmp))
            write_configs(Path(tmp), **settings)
            return rf.review(pd.DataFrame(rows), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), clock,
                             repo=Path(tmp), config=config(frozen_settings=frozen))

    def test_counts_only_frozen_version_since_the_freeze(self):
        rows = [lucky(1, 'WON'), lucky(2, 'LOST'), lucky(3, None),
                lucky(4, 'WON', version='lucky-picks-v11'), lucky(5, 'WON', captured='2026-12-20T08:00:00Z')]
        info = self.review(rows)
        self.assertEqual(info['graded_lucky_picks'], 2)
        self.assertFalse(info['due'])
        self.assertEqual(rf.alert({rf.KEY: info}), [])

    def test_due_at_the_pick_count(self):
        info = self.review([lucky(n, 'WON') for n in range(3)])
        self.assertTrue(info['due'])
        self.assertIn(rf.REVIEW_DUE, rf.alert({rf.KEY: info})[0])

    def test_due_on_the_review_date(self):
        info = self.review([lucky(1, 'WON')], clock=pd.Timestamp('2027-01-17T06:00:00Z'))
        self.assertTrue(info['due'])

    def test_lists_settings_changed_since_the_freeze(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_configs(Path(tmp))
            frozen = rf.current_settings(Path(tmp))
            write_configs(Path(tmp), lucky_live='lucky-picks-v13', drift=1.0)
            info = rf.review(pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), CLOCK,
                             repo=Path(tmp), config=config(frozen_settings=frozen))
        self.assertEqual(info['changed_settings'], ['lucky_live', 'price_drift_max_points_against'])
        self.assertIn(rf.CHANGED, rf.alert({rf.KEY: info})[0])

    def test_excluded_markets_order_does_not_count_as_a_change(self):
        self.assertEqual(rf.changes({'excluded_markets': ['a', 'b']},
                                    {'excluded_markets': sorted(['b', 'a'])}), [])


class FrozenFileTest(unittest.TestCase):
    def test_freeze_file_names_the_frozen_versions_and_every_setting(self):
        frozen = rf.load()
        self.assertEqual(frozen['lucky_version'], frozen['frozen_settings']['lucky_live'])
        self.assertEqual(set(frozen['frozen_settings']), set(rf.current_settings(REPO)))
        self.assertEqual(frozen['review_graded_lucky_picks'], 150)


class ScorecardTest(unittest.TestCase):
    def master(self, n, status, clv, profit, preferred=None, drift=0.5, gap=4.0):
        return {'fixture_id': n, 'home_team': f'H{n}', 'away_team': f'A{n}', 'kickoff_utc': '2026-12-21T15:00:00Z',
                'market': 'Asian Handicap Home +0.50', 'result_status': status, 'clv': clv, 'unit_profit': profit,
                'ranking_no_loss_probability': 0.8, mr.PRICE_DRIFT_COLUMN: drift, mr.RESEARCH_GAP_COLUMN: gap,
                mr.HOME_PREFERENCE_COLUMN: 0.02 if preferred is not None else None,
                mr.HOME_PREFERRED_COLUMN: preferred}

    def test_groups_per_rule(self):
        master = pd.DataFrame([self.master(1, 'WON', -0.01, 0.4, preferred=True),
                               self.master(2, 'LOST', -0.03, -1.0, preferred=False),
                               self.master(3, 'WON', -0.02, 0.3, drift=None, gap=None)])
        skipped = pd.DataFrame([{**self.master(9, 'WON', 0.02, 0.5), mr.PRICE_MOVE_COLUMN: -1.0}])
        rows = rf.scorecard(pd.DataFrame([lucky(1, 'WON', group='Research-backed', clv=0.01, profit=0.3)]),
                            master, skipped, skipped.iloc[0:0], 'lucky-picks-v12')
        by = {(r['rule'], r['group']): r for r in rows}
        self.assertEqual(by[('price-drift skip', 'master picks (kept)')]['picks'], 2)
        self.assertEqual(by[('price-drift skip', 'matches it skipped')]['picks'], 1)
        self.assertEqual(by[('research-gap skip', 'matches it skipped')]['picks'], 0)
        self.assertEqual(by[('home preference', 'home picks it put first')]['picks'], 1)
        self.assertEqual(by[('home preference', 'other master picks')]['lost'], 1)
        self.assertEqual(by[('Lucky draw groups (lucky-picks-v12)', 'Research-backed')]['graded'], 1)

    def test_report_lines_name_the_unscored_rules(self):
        info = {'message': 'm.', 'changed_settings': [], 'not_scored': list(rf.NOT_SCORED),
                'scorecard': [{'rule': 'r', 'since': '2026-12-19', 'group': 'g', **rf.group(pd.DataFrame())}]}
        text = '\n'.join(rf.lines({rf.KEY: info}))
        self.assertIn('Rule freeze and rule scorecard', text)
        self.assertIn('odds cap (1.50)', text)


class ReportOnlyTest(unittest.TestCase):
    def test_review_is_json_ready(self):
        info = rf.review(pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), CLOCK)
        json.dumps(info)
        self.assertFalse(info['automatic_production_change'])

    def test_nothing_that_decides_imports_it(self):
        """Report only: the weekly review is its only importer."""
        importers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'rule_freeze' in names:
                    importers.add(path.name)
        self.assertEqual(importers, {'price_edge_tracking.py'})


if __name__ == '__main__':
    unittest.main()
