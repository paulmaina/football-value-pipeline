"""Phase 10 step 6 (scripts/fotmob_phase10_heads_up_reliability.py): the roles' selection and the reliability rule."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))

import master_reconciliation as mr  # noqa: E402

import fotmob_phase10_heads_up_reliability as rel  # noqa: E402

FLOOR = float(mr.load_config()['fill']['step_2_min_no_loss'])


def row(i, no_loss, profit=0.5, group='included', fact=None, nominated=True):
    return {'fixture_key': f'm{i:02d}', 'nominated': nominated, 'new_master_group': group,
            'ranking_no_loss_probability': no_loss, 'ranking_profit_probability': profit, 'new_master_labels': None,
            'offered_decimal_odds': 1.5, 'kickoff_utc': '2025-01-04', 'league': 'EPL', 'home_team': f'H{i}',
            'away_team': f'A{i}', 'market': 'Home win', 'handicap_side': 'home', 'handicap_line': -0.5,
            'fact_xi_value': fact}


def picked(temp):
    return [t['_match'] for t in sorted((t for t in temp if t['new_master_decision'] == 'SHORTLISTED'),
                                        key=lambda t: t['new_master_rank'])]


class RoleSelectionTest(unittest.TestCase):
    def week(self, facts=None):
        facts = facts or {}
        rows = [row(i, 0.90 - i / 100, fact=facts.get(i)) for i in range(18)]  # 18 safe matches, best first
        rows += [row(30 + i, 0.60, profit=0.6 - i / 100, group='left_out', fact=facts.get(30 + i)) for i in range(3)]
        return rows

    def test_today_is_master_reconciliation_select(self):
        rows = self.week()
        temp = rel.week_rows(rows)
        mr.select(temp, rel.TARGET, fill_min_no_loss=FLOOR)
        self.assertEqual(picked(rel.select_role(rows, None, None, FLOOR)), picked(temp))
        self.assertEqual(picked(temp), [f'm{i:02d}' for i in range(15)])

    def test_no_facts_leave_every_role_as_today(self):
        rows = self.week()
        today = picked(rel.select_role(rows, None, None, FLOOR))
        for role in rel.ROLES:
            self.assertEqual(picked(rel.select_role(rows, 'xi_value', role, FLOOR)), today, role)

    def test_drop_red_refills_from_the_next_offer(self):
        out = picked(rel.select_role(self.week({0: 'against'}), 'xi_value', 'drop red', FLOOR))
        self.assertNotIn('m00', out)
        self.assertEqual(out, [f'm{i:02d}' for i in range(1, 16)])

    def test_green_before_red_within_a_tier(self):
        out = picked(rel.select_role(self.week({17: 'for', 1: 'against'}), 'xi_value', 'green before red', FLOOR))
        self.assertEqual(out[0], 'm17')  # the green safe pick leads the safe tier
        self.assertNotIn('m01', out[:14])  # the red one goes to the tier's end
        self.assertEqual(len(out), rel.TARGET)

    def test_no_red_in_the_top_tier(self):
        rows = [row(i, 0.90 - i / 100, fact='against' if i == 0 else None) for i in range(5)]
        temp = rel.select_role(rows, 'xi_value', 'no red in the top tier', FLOOR)
        tiers = {t['_match']: t['new_master_tier'] for t in temp if t['new_master_decision'] == 'SHORTLISTED'}
        self.assertEqual(tiers['m00'], 'fill')
        self.assertEqual({tiers[f'm{i:02d}'] for i in range(1, 5)}, {'safe'})


def entry(dev_value, dev_interval, val_value, picks=50):
    return {'development': {'picks': picks, 'difference': {'value': dev_value, 'interval_95': dev_interval}},
            'validation': {'picks': 20, 'difference': {'value': val_value, 'interval_95': None}}}


class ReliableRuleTest(unittest.TestCase):
    def test_against_needs_the_interval_below_zero_and_validation_sign(self):
        self.assertTrue(rel.reliable(entry(-0.05, [-0.09, -0.01], -0.02), 'against'))
        self.assertFalse(rel.reliable(entry(-0.05, [-0.09, 0.01], -0.02), 'against'))
        self.assertFalse(rel.reliable(entry(-0.05, [-0.09, -0.01], 0.01), 'against'))
        self.assertFalse(rel.reliable(entry(-0.05, [-0.09, -0.01], -0.02, picks=39), 'against'))

    def test_for_is_the_mirror(self):
        self.assertTrue(rel.reliable(entry(0.05, [0.01, 0.09], 0.02), 'for'))
        self.assertFalse(rel.reliable(entry(0.05, [0.01, 0.09], 0.02), 'against'))
        self.assertFalse(rel.reliable(entry(0.05, [-0.01, 0.09], 0.02), 'for'))


if __name__ == '__main__':
    unittest.main()
