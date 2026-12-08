"""Phase 12 step B5: the European no-loss step and the European study's events (offline; nothing live reads them)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import research_no_loss_calibration as nlc  # noqa: E402


class EuropeanStepTest(unittest.TestCase):
    """european-no-loss-calibration-v1: one pooled slope, walk-forward on European development only."""

    def frame(self, n=3000, b=0.7, seed=5):
        rng = np.random.default_rng(seed)
        p = rng.uniform(0.3, 0.9, n)
        true = 1 / (1 + np.exp(-b * nlc.logit(p)))
        kickoff = pd.date_range('2023-08-01', periods=n, freq='3h')  # to Sep 2024: crosses 1 Jul 2024
        phase = np.where(kickoff < pd.Timestamp('2024-07-01'), 'development', 'validation')
        return pd.DataFrame({'kickoff': kickoff, 'phase': phase, 'p_CE3n': p,
                             'y': (rng.uniform(size=n) < true).astype(int)})

    def test_slope_recovered(self):
        import research_no_loss_europe as nle
        frame = self.frame(40000, 0.7)
        self.assertAlmostEqual(nle.fit_slope(frame.p_CE3n, frame.y), 0.7, delta=0.05)

    def test_walk_forward_uses_development_before_each_origin_and_freezes(self):
        import research_no_loss_europe as nle
        frame = self.frame()
        origins = list(pd.date_range('2023-08-01', '2024-10-01', freq='14D'))
        out, fits = nle.walk_forward(frame, 'CE3n', origins)
        for w in fits:
            cut = min(pd.Timestamp(w['origin']), nle.FIT_END)
            if not w['frozen']:
                self.assertEqual(w['events'], int((frame.kickoff < cut).sum()))
        frozen = [(w['b'], w['events']) for w in fits if w['frozen']]
        self.assertTrue(frozen and len(set(frozen)) == 1)
        self.assertTrue(fits[0]['identity'])
        flipped = frame.copy()
        later = flipped.kickoff >= nle.FIT_END
        flipped.loc[later, 'y'] = 1 - flipped.loc[later, 'y']
        again, _ = nle.walk_forward(flipped, 'CE3n', origins)
        self.assertTrue(np.array_equal(out, again))

    def test_events_read_no_price(self):
        import inspect
        import research_no_loss_europe as nle
        for function in (nle.fixture_events, nle.walk_forward, nle.forecasts, nle.fotmob_strengths):
            source = inspect.getsource(function)
            for word in ('odds', 'PSH', 'B365', 'Avg', 'market_book', 'quote'):
                self.assertNotIn(word, source, (function.__name__, word))

    def test_menu_and_families(self):
        import research_no_loss_europe as nle
        markets = [m for m, _, _ in nle.MENU]
        self.assertEqual(len(markets), 4 + 2 * 9)
        self.assertNotIn('Double Chance 12', markets)
        self.assertFalse(any('Over' in m for m in markets))
        self.assertEqual({nlc.family(m, line) for m, _, line in nle.MENU}, set(nlc.FAMILIES))

    def test_fotmob_xg_replaces_understat(self):
        import research_no_loss_europe as nle
        from types import SimpleNamespace
        kick = pd.Timestamp('2024-03-02 20:00', tz='UTC')
        match = SimpleNamespace(home_team='A', away_team='B', kickoff=kick,
                                stat=lambda side, name: {'home': 1.7, 'away': 0.4}[side])
        frame = pd.DataFrame({'Date': pd.to_datetime(['2024-03-02', '2024-03-09']), 'HomeTeam': ['A', 'B'],
                              'AwayTeam': ['B', 'A'], 'HxG': [9.0, 9.0], 'AxG': [9.0, 9.0]})
        out = nle._fotmob_xg(frame, 'Premier League', [match])
        self.assertEqual(out.HxG.iloc[0], 1.7)
        self.assertEqual(out.AxG.iloc[0], 0.4)
        self.assertTrue(np.isnan(out.HxG.iloc[1]))


if __name__ == '__main__':
    unittest.main()
