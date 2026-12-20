"""Phase 12 step A4: the no-loss rule released, its rollback switch and the weekly comparison against v3."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import model_activity as ma  # noqa: E402
import price_edge_tracking as pet  # noqa: E402
import profit_shortlist as ps  # noqa: E402
import research_rule_review as rr  # noqa: E402


def graded(fixtures, weeks, no_loss_share, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(fixtures):
        ok = rng.uniform() < no_loss_share
        rows.append({'fixture_key': f'f{i}', 'week': f'2026-W{50 + i % weeks:02d}', 'no_loss': int(ok),
                     'strict_win': int(ok), 'unit_profit': 0.4 if ok else -1.0, 'offered_decimal_odds': 1.4})
    return pd.DataFrame(rows)


class DecisionTest(unittest.TestCase):
    def test_collecting_below_the_minimum(self):
        out = rr.decide(graded(100, 4, .5), graded(100, 4, .9), ps.RULE_V3)
        self.assertFalse(out['eligible'])
        self.assertFalse(out['switch_back'])
        self.assertTrue(out['status'].startswith('collecting (100 of 150'))

    def test_collecting_with_too_few_weeks(self):
        out = rr.decide(graded(200, 2, .5), graded(200, 2, .9), ps.RULE_V3)
        self.assertFalse(out['eligible'])

    def test_switch_back_recommended_only_when_clearly_worse(self):
        out = rr.decide(graded(300, 6, .55, seed=2), graded(300, 6, .85, seed=3), ps.RULE_V3)
        self.assertTrue(out['eligible'])
        self.assertTrue(out['switch_back'])
        self.assertEqual(out['status'], rr.SWITCH_BACK)
        self.assertIn(ps.RULE_V3, out['message'])

    def test_keep_when_not_clearly_worse(self):
        same = graded(300, 6, .7, seed=4)
        out = rr.decide(same, same.copy(), ps.RULE_V3)
        self.assertTrue(out['eligible'])
        self.assertFalse(out['switch_back'])
        self.assertEqual(out['status'], 'keep the no-loss rule')
        self.assertEqual(out['difference_live_minus_v3']['no_loss_rate']['estimate'], 0.0)

    def test_no_live_runs_yet(self):
        out = rr.decide(pd.DataFrame(), pd.DataFrame(), ps.RULE_V3)
        self.assertEqual(out['live']['picks'], 0)
        self.assertFalse(out['switch_back'])
        self.assertNotIn('difference_live_minus_v3', out)


class ReportTest(unittest.TestCase):
    def test_section_and_banner(self):
        result = {'version': rr.VERSION, 'live_rule': ps.RULE_NO_LOSS, 'baseline_rule': ps.RULE_V3, 'runs': {'runs': 3},
                  **rr.decide(graded(300, 6, .55, seed=2), graded(300, 6, .85, seed=3), ps.RULE_V3)}
        lines = rr.markdown(result)
        self.assertIn('## Research shortlist: no-loss rule against v3 replayed on the same runs', lines)
        self.assertTrue(any(rr.SWITCH_BACK in line for line in lines))
        from unittest.mock import patch
        clock = pd.Timestamp('2026-12-08', tz='UTC')
        with tempfile.TemporaryDirectory() as tmp, patch('closing_odds.load_observations', return_value=([], [])):
            summary = pet.review(Path(tmp), [], [], clock)  # the weekly review runs the comparison (no runs yet)
        self.assertTrue(summary['research_rule_review']['status'].startswith('collecting'))
        self.assertIn('## Research shortlist: no-loss rule against v3', pet.report(summary))
        summary['research_rule_review'] = result
        body = pet.report(summary)
        self.assertIn(f'> **{rr.SWITCH_BACK}** (research shortlist)', body.splitlines()[2])
        self.assertIn('## Research shortlist: no-loss rule against v3', body)
        self.assertEqual(rr.markdown(None), [])


class ReviewTest(unittest.TestCase):
    def test_runs_under_another_rule_are_not_replayed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / 'performance' / 'snapshots' / ('a' * 16)
            folder.mkdir(parents=True)
            (folder / 'selection_summary.json').write_text(json.dumps({'value_rule': ps.RULE_V3}), encoding='utf-8')
            out = rr.review(root, [({'git_commit_sha': 'a' * 40}, [], [])], [], [], pd.Timestamp('2026-12-08', tz='UTC'))
        self.assertEqual(out['runs'], {})
        self.assertEqual(out['live']['picks'], 0)
        self.assertTrue(out['status'].startswith('collecting'))


class ReleaseTest(unittest.TestCase):
    def test_the_live_rule_and_its_rollback(self):
        config = json.loads((REPO / 'cagey_correction_config.json').read_text(encoding='utf-8'))
        # The no-loss rule with the 1.50 cap since 20 Dec 2026; the review keeps comparing the runs of the uncapped
        # rule (local-research-no-loss-120-200-v1, the cap's rollback) with v3.
        self.assertEqual(config['value_rule'], ps.RULE_NO_LOSS_150)
        self.assertIn(ps.RULE_V3, config['value_rule_switch'])
        self.assertIn(ps.RULE_NO_LOSS, config['value_rule_switch'])
        self.assertEqual(rr.rules(), (ps.RULE_NO_LOSS, ps.RULE_V3))

    def test_release_logged_once_and_switch_recorded(self):
        summary = {'value_rule': ps.RULE_NO_LOSS}
        line = ma.value_rule_release_event([], summary, '2026-12-08T12:00:00Z')
        self.assertEqual(line['key'], f'release:value_rule {ps.RULE_NO_LOSS}')
        self.assertIn(ps.RULE_V3, line['details'])
        self.assertIsNone(ma.value_rule_release_event([line], summary))
        self.assertIsNone(ma.value_rule_release_event([], {'value_rule': ps.RULE_V3}))
        state = ma.switch_state(REPO / 'master_shortlist_config.json', REPO / 'research_config.json',
                                REPO / 'cagey_correction_config.json')
        self.assertEqual(state['research_value_rule'], ps.RULE_NO_LOSS_150)  # the 1.50 cap (20 Dec 2026)

    def test_the_odds_cap_release_is_logged_once(self):
        summary = {'value_rule': ps.RULE_NO_LOSS_150}
        line = ma.value_rule_release_event([], summary, '2026-12-20T12:00:00Z')
        self.assertEqual(line['key'], f'release:value_rule {ps.RULE_NO_LOSS_150}')
        self.assertIn(ps.RULE_NO_LOSS, line['details'])
        self.assertIsNone(ma.value_rule_release_event([line], summary))


if __name__ == '__main__':
    unittest.main()
