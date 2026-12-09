"""Cagey correction drift check (scripts/cagey_drift_check.py, plan Phase 3f): which matches it may read, the verdict
rule fixed in evaluation/cagey_drift/rule.md, its metrics and the cagey refit forward holdout's empty ledger."""
import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import evaluation_harness as eh
import market_implied as mi
import narrow_margin as nm
from scripts import cagey_drift_check as dc

CFG = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
REPO = Path(__file__).resolve().parents[1]


def check(below, gain_mean, high=None):
    """A block shaped like dc.block() with only the two verdict inputs filled."""
    high = (-.01 if below else .01) if high is None else high
    return {'tail_rates': {'pooled': {'2plus': {'actual_minus_corrected': {'n': 100, 'mean': high - .02,
                                                                           'low95': high - .04, 'high95': high}}}},
            'log_loss': {'2plus': {'gain': {'n': 100, 'mean': gain_mean, 'low95': gain_mean - 1,
                                            'high95': gain_mean + 1}}}}


class WindowsTest(unittest.TestCase):
    def test_historical_windows_and_the_locked_holdout(self):
        self.assertEqual(dc.historical_window('2025-07-01', 'EPL', CFG), 'window_1')
        self.assertEqual(dc.historical_window('2026-01-15', 'Eredivisie', CFG), 'window_1')
        self.assertEqual(dc.historical_window('2026-01-16', 'EPL', CFG), 'window_2')
        self.assertEqual(dc.historical_window('2026-10-10', 'SerieA', CFG), 'window_2')
        for league in ('Eredivisie', 'PrimeiraLiga', 'SuperLig'):  # the locked holdout is never read
            self.assertIsNone(dc.historical_window('2026-03-01', league, CFG))
        self.assertIsNone(dc.historical_window('2025-06-30', 'EPL', CFG))  # inside the fit window
        self.assertIsNone(dc.historical_window('2026-10-11', 'EPL', CFG))

    def test_window_3_never_reaches_forward_holdout_2_or_the_cagey_refit_holdout(self):
        self.assertTrue(dc.live_window('2026-11-03T17:45:00Z', 'domestic'))
        self.assertTrue(dc.live_window('2026-12-01T20:00:00+00:00', 'domestic'))
        self.assertFalse(dc.live_window('2026-12-02T00:00:00Z', 'domestic'))  # forward holdout 2
        self.assertFalse(dc.live_window('2026-12-10T19:00:00Z', 'domestic'))  # cagey refit forward holdout
        self.assertFalse(dc.live_window('2026-11-02T23:59:00Z', 'domestic'))
        self.assertTrue(dc.live_window('2026-12-09T20:00:00Z', 'european'))
        self.assertFalse(dc.live_window('2026-12-10T00:00:00Z', 'european'))
        self.assertEqual(dc.CAGEY_REFIT_HOLDOUT_START, pd.Timestamp('2026-12-10T00:00:00Z'))
        self.assertEqual(dc.FORWARD_HOLDOUT_2_START, pd.Timestamp(CFG['forward_holdout_2']['start_utc']))

    def test_a_locked_fixture_stops_the_check(self):
        fixture = {'window': 'window_3', 'scope': 'domestic', 'kickoff': '2026-12-05T15:00:00+00:00',
                   'fixture_key': 'x'}
        with self.assertRaises(AssertionError):
            dc.assert_never_read([fixture])
        with self.assertRaises(AssertionError):
            dc.assert_never_read([{**fixture, 'window': 'window_2', 'kickoff': '2026-10-20T00:00:00'}])
        dc.assert_never_read([{**fixture, 'kickoff': '2026-12-01T20:00:00+00:00'}])


class VerdictTest(unittest.TestCase):
    def test_a_window_qualifies_only_with_both_conditions(self):
        self.assertTrue(dc.qualifies(check(True, 0.0))['qualifies'])  # a gain of exactly zero is not positive
        self.assertTrue(dc.qualifies(check(True, -.001))['qualifies'])
        self.assertFalse(dc.qualifies(check(True, .001))['qualifies'])
        self.assertFalse(dc.qualifies(check(False, -.001))['qualifies'])
        self.assertFalse(dc.qualifies(check(True, -.001, high=0.0))['qualifies'])  # interval touching zero

    def test_drift_needs_window_1_and_one_other(self):
        yes, no = {'qualifies': True}, {'qualifies': False}
        self.assertEqual(dc.verdict({'window_1': yes, 'window_2': yes, 'window_3': no}), 'DRIFT')
        self.assertEqual(dc.verdict({'window_1': yes, 'window_2': no, 'window_3': yes}), 'DRIFT')
        self.assertEqual(dc.verdict({'window_1': yes, 'window_2': no, 'window_3': no}), 'NO CLEAR DRIFT')
        self.assertEqual(dc.verdict({'window_1': no, 'window_2': yes, 'window_3': yes}), 'NO CLEAR DRIFT')


class MetricsTest(unittest.TestCase):
    def frame(self, n=400, seed=3):
        rng = np.random.default_rng(seed)
        c2 = rng.uniform(.2, .6, n)
        y2 = (rng.uniform(size=n) < c2).astype(int)
        return pd.DataFrame({'week': [f'2025-W{i % 20:02d}' for i in range(n)],
                             'quintile': [nm.QUINTILE_LABELS[i % 5] for i in range(n)],
                             'c2': c2, 'u2': np.clip(c2 + .15, 0, 1), 'y2': y2, 'c3': c2 / 2, 'u3': c2 / 2 + .01,
                             'y3': (y2 & (rng.uniform(size=n) < .45)).astype(int)})

    def test_pooled_level_is_actual_minus_corrected(self):
        frame = self.frame()
        pooled = dc.tail_rates(frame)['pooled']['2plus']
        self.assertAlmostEqual(pooled['actual_minus_corrected']['mean'], frame.y2.mean() - frame.c2.mean(), 12)
        self.assertAlmostEqual(pooled['actual']['mean'], frame.y2.mean(), 12)
        self.assertEqual(sum(dc.tail_rates(frame)[q]['n'] for q in nm.QUINTILE_LABELS), len(frame))

    def test_gain_is_uncorrected_minus_corrected(self):
        frame = self.frame()
        gain = dc.log_loss_gains(frame)['2plus']
        self.assertAlmostEqual(gain['gain']['mean'], gain['uncorrected'] - gain['corrected'], 12)
        self.assertGreater(gain['gain']['mean'], 0)  # uncorrected is biased upwards here, so correcting helps

    def test_slope_interval_refits_on_resampled_weeks(self):
        frame = self.frame(n=2000)
        s = dc.slope_interval(frame.c2, frame.y2, frame.week)
        self.assertAlmostEqual(s['slope'], eh.calibration_slope(frame.c2, frame.y2), 12)
        self.assertLess(s['low95'], s['slope'])
        self.assertGreater(s['high95'], s['slope'])


class OffersTest(unittest.TestCase):
    def test_ladder_prices_the_window_and_names_win_and_double_chance(self):
        prices = {'hda': (1.8, 3.8, 4.6), 'ou': (1.95, 1.95), 'ah': (-0.75, 2.02, 1.88)}
        grid = eh.market_matrix(prices)
        margins, probs = mi.margin_distribution(grid)
        offers = dc.ladder_offers(prices['ah'], margins, probs, 0.0277)
        self.assertTrue(offers)
        self.assertTrue(all(1.20 < o['price'] <= 2.00 for o in offers))
        self.assertTrue(all(o['family'] in dc.FAMILIES for o in offers))
        markets = {o['market'] for o in offers}
        self.assertFalse(any(m.endswith('+0.50') or m.endswith('-0.50') for m in markets))
        self.assertIn('Double Chance 1X', markets)
        quoted = [o for o in offers if o['side'] == 'away' and o['line'] == 0.75]
        self.assertEqual([o['price'] for o in quoted], [1.88])

    def test_no_loss_counts_a_push(self):
        margins, probs = np.array([-1, 0, 1]), np.array([.2, .3, .5])
        self.assertAlmostEqual(dc.no_loss(margins, probs, 'home', 0.0), .8)
        self.assertAlmostEqual(dc.no_loss(margins, probs, 'away', 0.0), .5)
        self.assertAlmostEqual(dc.no_loss(margins, probs, 'home', -0.5), .5)


class SettingsTest(unittest.TestCase):
    CONFIG = json.loads((REPO / 'cagey_correction_config.json').read_text(encoding='utf-8'))

    def test_a_run_before_the_release_gets_d_pow2_for_its_view_only(self):
        summary = {'cagey_model_version': nm.PRODUCTION_VERSION, 'generated_at_utc': '2026-11-05T10:00:00Z'}
        settings = dc.run_settings(summary, self.CONFIG)
        self.assertEqual(settings['cagey_correction_live'], {'domestic': 'D_pow2', 'european': 'D'})
        self.assertEqual(settings['cagey_model_version'], nm.PRODUCTION_VERSION)
        self.assertNotIn('cagey_correction_live', summary)

    def test_a_run_after_the_release_keeps_its_own_settings(self):
        summary = {'cagey_model_version': nm.PRODUCTION_VERSION, 'cagey_correction_live': {'domestic': 'D',
                                                                                          'european': 'D'}}
        self.assertEqual(dc.run_settings(summary, self.CONFIG)['cagey_correction_live'],
                         {'domestic': 'D', 'european': 'D'})


class ReservationTest(unittest.TestCase):
    def test_the_cagey_refit_forward_holdout_ledger_starts_empty_and_is_its_own(self):
        ledger = REPO / 'evaluation' / 'cagey_refit_forward_holdout_ledger.json'
        self.assertEqual(json.loads(ledger.read_text(encoding='utf-8')), [])
        others = {eh.LEDGER, eh.forward_ledger(CFG), eh.forward_ledger(CFG, CFG['forward_holdout_2']['name'])}
        self.assertNotIn(ledger, others)
        self.assertEqual(eh.FORWARD_HOLDOUTS, ('forward_holdout', 'forward_holdout_2'))

    def test_the_rule_names_the_reservation_and_the_verdict(self):
        rule = (REPO / dc.RULE).read_text(encoding='utf-8')
        for text in ('cagey_refit_forward_holdout_ledger.json', '10 Dec 2026', 'DRIFT', 'NO CLEAR DRIFT', VERSION):
            self.assertIn(text, rule)


VERSION = dc.VERSION

if __name__ == '__main__':
    unittest.main()
