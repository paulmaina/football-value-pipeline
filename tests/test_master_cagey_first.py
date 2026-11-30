"""The cagey-first master (master_cagey_first.py, rule master-cagey-first-v1; offline candidate, docs/plan.md Phase 4e).

Every rule as Paul wrote it (30 Nov 2026): the best line per match by cagey no-loss, then cagey profit chance, then
price; matches ranked the same way, 'safe' at 0.75 and 'fill' below; no edge gate; research fill only for matches
with no cagey view, below every cagey pick, at research no-loss >= 0.70; research never adds, removes or reorders a
cagey pick; the 8-point warning flag only; screens are tags, never filters; nothing live reads the module.
"""
from __future__ import annotations

from pathlib import Path
import subprocess
import unittest

import numpy as np

import market_screens
import master_cagey_first as cf

REPO = Path(__file__).resolve().parents[1]
CONFIG = cf.load_config()


def mass(win, half_win=0., push=0., half_loss=0.):
    return np.array([win, half_win, push, half_loss, 1 - win - half_win - push - half_loss])


def offer(match, market, price, cagey=None, research=None, executable=True, side='home', line=None, **extra):
    """One candidate row as select() sees it: assess() on binary or explicit settlement views."""
    row = {'_match': match, 'market': market, 'offered_decimal_odds': price, 'handicap_side': side,
           'handicap_line': line, 'kickoff_utc': '2026-12-01T15:00:00+00:00', 'league': 'EPL',
           'home_team': match, 'away_team': 'Away', f'{cf.PREFIX}_executable': executable, **extra}
    as_mass = lambda v: None if v is None else (mass(v) if np.isscalar(v) else np.asarray(v, float))
    row.update(cf.assess(as_mass(research), as_mass(cagey), price, 0., CONFIG))
    return row


def picks(rows):
    return [(r['_match'], r['market'], r[f'{cf.PREFIX}_tier']) for r in
            sorted((r for r in rows if r[f'{cf.PREFIX}_decision'] == 'SHORTLISTED'), key=lambda r: r[f'{cf.PREFIX}_rank'])]


class AssessTest(unittest.TestCase):
    def test_figures_and_labels(self):
        out = cf.assess(mass(.80), mass(.70), 1.40, 0., CONFIG)
        self.assertAlmostEqual(out['cagey_no_loss_probability'], .70)
        self.assertAlmostEqual(out['cagey_expected_return'], .70 * .40 - .30)
        self.assertAlmostEqual(out['gap_points'], 10.)
        self.assertEqual(out['research_check'], 'disagrees')
        self.assertFalse(out['research_warning'])
        self.assertEqual(cf.assess(mass(.73), mass(.70), 1.4, 0., CONFIG)['research_check'], 'agrees')
        self.assertEqual(cf.assess(mass(.74), mass(.70), 1.4, 0., CONFIG)['research_check'], 'disagrees')

    def test_warning_at_eight_points_below(self):
        self.assertTrue(cf.assess(mass(.72), mass(.80), 1.3, 0., CONFIG)['research_warning'])
        self.assertFalse(cf.assess(mass(.7201), mass(.80), 1.3, 0., CONFIG)['research_warning'])

    def test_quarter_line_no_loss_counts_half_win_and_push(self):
        out = cf.assess(None, mass(.5, .2, .1, .1), 1.8, 0., CONFIG)
        self.assertAlmostEqual(out['cagey_no_loss_probability'], .8)
        self.assertAlmostEqual(out['cagey_profit_probability'], .7)
        self.assertAlmostEqual(out['cagey_expected_return'], .5 * .8 + .2 * .4 - .1 * .5 - .1)

    def test_price_label(self):
        fair = cf.assess(None, mass(.5), 1.96, 0., CONFIG)  # fair odds 2.00, 1.96 x 1.027 >= 2.00
        below = cf.assess(None, mass(.5), 1.90, 0., CONFIG)
        self.assertEqual((fair['cagey_price_label'], below['cagey_price_label']), ('fair', 'below fair'))


class SelectTest(unittest.TestCase):
    def test_best_line_then_ranking(self):
        rows = [offer('A', 'Home win', 1.5, cagey=.66), offer('A', 'Double Chance 1X', 1.22, cagey=.85),
                offer('B', 'Away win', 1.6, cagey=.80), offer('C', 'Home win', 1.9, cagey=.60)]
        cf.select(rows, CONFIG)
        self.assertEqual(picks(rows), [('A', 'Double Chance 1X', 'safe'), ('B', 'Away win', 'safe'),
                                       ('C', 'Home win', 'fill')])
        self.assertEqual(rows[0][f'{cf.PREFIX}_reason'], 'another offer chosen for this match')

    def test_ties_go_to_profit_chance_then_price(self):
        rows = [offer('A', 'Asian Handicap Home +0.25', 1.33, cagey=[.70, .06, 0, .24, 0]),
                offer('A', 'Asian Handicap Home +0.50', 1.27, cagey=.76),
                offer('A', 'Asian Handicap Home +1.00', 1.30, cagey=[.60, 0, .16, 0, .24])]
        cf.select(rows, CONFIG)
        self.assertEqual(picks(rows)[0][1], 'Asian Handicap Home +0.25')  # no-loss .76 all; profit .76, .76, .60
        rows = [offer('A', 'x', 1.30, cagey=.76), offer('A', 'y', 1.35, cagey=.76)]
        cf.select(rows, CONFIG)
        self.assertEqual(picks(rows)[0][1], 'y')

    def test_no_edge_gate_and_below_fair_kept(self):
        rows = [offer('A', 'Home win', 1.21, cagey=.79)]  # expected return about -4%
        cf.select(rows, CONFIG)
        self.assertLess(rows[0]['cagey_expected_return'], 0)
        self.assertEqual(rows[0]['cagey_price_label'], 'below fair')
        self.assertEqual(picks(rows), [('A', 'Home win', 'safe')])

    def test_safe_boundary(self):
        rows = [offer('A', 'm', 1.3, cagey=.75), offer('B', 'm', 1.3, cagey=.7499)]
        cf.select(rows, CONFIG)
        self.assertEqual([t for _, _, t in picks(rows)], ['safe', 'fill'])

    def test_target_and_running_out(self):
        rows = [offer(f'M{i:02d}', 'Home win', 1.5, cagey=.5 + i / 100) for i in range(20)]
        cf.select(rows, CONFIG)
        self.assertEqual(len(picks(rows)), 15)
        self.assertEqual(sum(r[f'{cf.PREFIX}_decision'] == 'BEYOND_TARGET' for r in rows), 5)
        self.assertEqual(picks(rows)[0][0], 'M19')
        few = [offer(f'M{i}', 'Home win', 1.5, cagey=.3) for i in range(4)]
        cf.select(few, CONFIG)
        self.assertEqual(len(picks(few)), 4)  # fills with whatever the cagey tier scores, however low

    def test_not_executable_never_picked(self):
        rows = [offer('A', 'Home win', 1.5, cagey=.9, executable=False), offer('A', 'Away win', 1.5, cagey=.2)]
        cf.select(rows, CONFIG)
        self.assertEqual(picks(rows), [('A', 'Away win', 'fill')])
        self.assertEqual(rows[0][f'{cf.PREFIX}_decision'], 'NOT_EXECUTABLE')

    def test_research_fill_only_without_cagey_view_and_below_cagey(self):
        label = CONFIG['research_fill']['label']
        rows = [offer('A', 'Home win', 1.5, cagey=.40, research=.99),
                offer('B', 'Home win', 1.5, research=.95),  # no cagey view: research fill
                offer('C', 'Home win', 1.5, research=.69),  # below 0.70: left out
                offer('D', 'Home win', 1.5, research=.80),
                offer('E', 'Home win', 1.5, research=.99, executable=False),
                offer('E', 'Away win', 1.5, cagey=.30, executable=False)]  # E has a cagey view: never research fill
        cf.select(rows, CONFIG)
        self.assertEqual(picks(rows), [('A', 'Home win', 'fill'), ('B', 'Home win', label), ('D', 'Home win', label)])
        self.assertEqual(rows[2][f'{cf.PREFIX}_decision'], 'LEFT_OUT')

    def test_research_fill_only_after_every_cagey_match(self):
        rows = [offer(f'M{i:02d}', 'Home win', 1.5, cagey=.3) for i in range(15)] + [offer('R', 'Home win', 1.5,
                                                                                              research=.99)]
        cf.select(rows, CONFIG)
        self.assertNotIn('R', [m for m, _, _ in picks(rows)])
        self.assertEqual(rows[-1][f'{cf.PREFIX}_decision'], 'BEYOND_TARGET')

    def test_research_never_changes_cagey_picks(self):
        rng = np.random.default_rng(7)
        base = [(f'M{i}', m, round(1.21 + rng.random() * .79, 2), float(rng.random()))
                for i in range(25) for m in ('Home win', 'Away win', 'Double Chance 1X')]
        reference = None
        for trial in range(5):
            rows = [offer(match, market, price, cagey=c, research=float(rng.random()) if trial else None)
                    for match, market, price, c in base]
            cf.select(rows, CONFIG)
            found = picks(rows)
            reference = reference or found
            self.assertEqual(found, reference)


class ScreensTest(unittest.TestCase):
    S = CONFIG['screens']

    def tags(self, market, prices, side=None, line=None):
        return market_screens.screen_tags({'market': market, 'handicap_side': side, 'handicap_line': line}, prices,
                                          self.S)

    def test_bands(self):
        self.assertEqual(self.tags('Asian Handicap Away +1.50', {}, 'away', 1.5), ['ah_1_5'])
        self.assertEqual(self.tags('Asian Handicap Home -1.50', {}, 'home', -1.5), ['ah_1_5'])
        self.assertIn('balanced', self.tags('Home win', {'home': 2.0, 'away': 3.5}))
        self.assertNotIn('balanced', self.tags('Home win', {'home': 1.99, 'away': 3.5}))
        self.assertEqual(self.tags('Double Chance 1X', {'home': 2.5}), ['home_mid_favourite'])
        self.assertEqual(self.tags('Asian Handicap Home +1.00', {'home': 1.8}, 'home', 1.0), ['home_mid_favourite'])
        self.assertEqual(self.tags('Home win', {'home': 1.8}), [])
        self.assertEqual(self.tags('Double Chance X2', {'away': 1.5}), ['away_favourite'])
        self.assertEqual(self.tags('Asian Handicap Away +0.25', {'away': 1.5}, 'away', .25), [])
        self.assertEqual(self.tags('Home win', {'home': 1.3}), ['home_strong_favourite'])
        self.assertEqual(self.tags('Home win', {'home': 1.51}), [])
        self.assertEqual(self.tags('Double Chance 1X', {'home_draw': 1.2}), ['home_or_draw_short'])
        self.assertEqual(self.tags('Double Chance 1X', {'home_draw': 1.31}), [])

    def test_screens_never_filter(self):
        rows = [offer('A', 'Home win', 1.5, cagey=.6, screen_tags=''),
                offer('B', 'Home win', 1.5, cagey=.6, screen_tags='balanced')]
        cf.select(rows, CONFIG)
        self.assertEqual(len(picks(rows)), 2)


class OfflineOnlyTest(unittest.TestCase):
    def test_nothing_live_imports_the_candidate(self):
        found = subprocess.run(['git', 'grep', '-l', '-E', r'import (master_cagey_first|market_screens)|'
                                r'from (master_cagey_first|market_screens) import'],
                               cwd=REPO, capture_output=True, text=True).stdout.split()
        allowed = {'master_cagey_first.py', 'tests/test_master_cagey_first.py', 'scripts/master_cagey_first_report.py'}
        self.assertEqual(set(found) - allowed, set())

    def test_config_says_offline(self):
        self.assertTrue(CONFIG['status'].startswith('offline candidate only'))


class FrozenForecastTest(unittest.TestCase):
    """The real frozen forecast (Brighton v Brentford, 8 Nov 2026) through the production rules, then the candidate."""

    @classmethod
    def setUpClass(cls):
        from test_master_reconciliation import production_run
        cls.predictions, cls.decisions, _ = production_run()
        cls.frame = cf.build(cls.decisions, predictions=cls.predictions)

    def test_one_pick_the_safest_executable_line(self):
        picked = self.frame.loc[self.frame[f'{cf.PREFIX}_decision'].eq('SHORTLISTED')]
        self.assertEqual(len(picked), 1)
        executable = self.frame.loc[self.frame[f'{cf.PREFIX}_executable'].astype(bool)
                                    & self.frame.cagey_no_loss_probability.notna()]
        self.assertAlmostEqual(picked.cagey_no_loss_probability.iloc[0], executable.cagey_no_loss_probability.max())

    def test_only_pinnacle_in_window_and_master_markets(self):
        for _, row in self.frame.loc[self.frame[f'{cf.PREFIX}_executable'].astype(bool)].iterrows():
            self.assertEqual(row.bookmaker, 'Pinnacle')
            self.assertTrue(1.2 < row.offered_decimal_odds <= 2.0)
            self.assertNotIn(row.market, ('Double Chance 12', 'Over 1.5'))

    def test_every_candidate_carries_research_and_tags(self):
        self.assertTrue(self.frame.research_no_loss_probability.notna().all())
        self.assertIn('screen_tags', self.frame)

    def test_research_perturbation_leaves_the_list(self):
        changed = self.decisions.copy()
        for k in ('win', 'half_win', 'push', 'half_loss', 'loss'):
            changed['research_p_' + k] = 0.2
        other = cf.build(changed, predictions=self.predictions)
        cols = [f'{cf.PREFIX}_rank', f'{cf.PREFIX}_decision', 'market', 'offered_decimal_odds']
        self.assertTrue(other[cols].equals(self.frame[cols]))


if __name__ == '__main__':
    unittest.main()
