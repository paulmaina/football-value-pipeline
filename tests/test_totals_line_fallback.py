"""Totals-line fallback for the cagey tier's market fit (docs/plan.md, Phase 3c): built behind a switch, off by default.

The fit normally needs Pinnacle's O/U 2.5 pair. With cagey_correction_config.json `totals_line_fallback` on, a
fixture whose 2.5 pair is missing, stale or stamped after the clock is fitted on Pinnacle's fresh main totals line
instead. These tests pin the settlement maths on every line type, the quote capture, the selection order (2.5 always
wins), the byte-identical probabilities of every fixture that fits without the fallback, and the reporting columns.
"""

from offline_test_case import OfflineQuotePolicyTestCase
import pinned_runs
from slow import slow
import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import market_implied as mi
import narrow_margin as nm
import price_edge_cagey_shortlist as v28
import price_edge_shortlist as v27
from test_price_edge_shortlist import FRESH, NOW, POLICY, ah_pair, quote, row

GRID = (1.9, 1.1, -0.04)  # a known score grid the Pinnacle prices are drawn from
MAIN_AH = -0.75
LINES = (2.0, 3.0, 2.25, 2.75, 3.25, 3.5)  # whole, quarter and half lines other than 2.5
STALE = (NOW - pd.Timedelta(hours=30)).isoformat()  # quote_freshness: 24 hours at most
FUTURE = (NOW + pd.Timedelta(minutes=2)).isoformat()
SNAPSHOT = Path(__file__).resolve().parents[1] / 'football_output_v2' / 'performance' / 'snapshots' / 'e4ba4c240bb7905a'


def grid():
    return mi.dixon_coles_matrix(*GRID)


def priced(p, margin=1.03):
    return round(1 / (p * margin), 4)


def fixture(home='Line FC', main_line=3.0, with_2_5=False, main_stamp=FRESH, ou_stamp=FRESH):
    """A forecast row priced from GRID: Pinnacle 1X2, main AH and main totals at `main_line`; with_2_5 adds the
    alternate 2.5 pair (as the per-event alternate_totals capture stores it)."""
    m = grid()
    inputs = mi.model_inputs(m, MAIN_AH)
    over = mi.over_share(*mi.total_distribution(m), main_line)
    quotes = [quote('h2h', {k: priced(inputs[k]) for k in ('home', 'draw', 'away')}),
              quote('totals', {'over': priced(over), 'under': priced(1 - over)}, key='totals', point=main_line,
                    stamp=main_stamp)]
    if with_2_5:
        quotes.append(quote('totals', {'over': priced(inputs['over_2_5']), 'under': priced(1 - inputs['over_2_5'])},
                            key='alternate_totals', point=2.5, stamp=ou_stamp))
    data = row(home=home, quotes=quotes)
    data['asian_handicap_offers'] = json.dumps(ah_pair(MAIN_AH, priced(inputs['ah_main']),
                                                       priced(1 - inputs['ah_main']), key='spreads'))
    return data


def fit_of(data, enabled, cutoff=False):
    with v27.totals_fallback_scope(enabled):
        return v27.market_fit(v27.pinnacle_quotes(data), NOW, cutoff)


def same_fit(test, a, b):
    test.assertEqual((a.kind, a.usable, a.reasons, a.lam_home, a.lam_away, a.rho, a.residuals),
                     (b.kind, b.usable, b.reasons, b.lam_home, b.lam_away, b.rho, b.residuals))
    test.assertEqual(a.matrix.tobytes(), b.matrix.tobytes())


class OverShareTests(unittest.TestCase):
    """P(over L) on the total-goals distribution, settled as win_share settles an AH line."""

    def setUp(self):
        self.totals, self.probs = mi.total_distribution(grid())
        self.mass = dict(zip(self.totals.tolist(), self.probs.tolist()))

    def p(self, condition):
        return sum(p for t, p in self.mass.items() if condition(t))

    def share(self, line):
        return mi.over_share(self.totals, self.probs, line)

    def test_total_distribution_is_the_grid(self):
        m = grid()
        self.assertAlmostEqual(float(self.probs.sum()), 1.0, places=12)
        self.assertAlmostEqual(self.p(lambda t: t >= 3), mi.model_inputs(m, None)['over_2_5'], places=12)

    def test_half_lines_are_plain_over_probabilities(self):
        for line in (1.5, 2.5, 3.5, 4.5):
            self.assertAlmostEqual(self.share(line), self.p(lambda t: t > line), places=12)
        self.assertAlmostEqual(self.share(2.5), mi.model_inputs(grid(), None)['over_2_5'], places=12)

    def test_whole_lines_refund_the_push(self):
        for line in (2.0, 3.0):
            over, under = self.p(lambda t: t > line), self.p(lambda t: t < line)
            self.assertAlmostEqual(self.share(line), over / (over + under), places=12)

    def test_quarter_lines_split_the_stake(self):
        cases = {2.25: (self.p(lambda t: t >= 3), self.p(lambda t: t <= 1) + self.p(lambda t: t == 2) / 2),
                 2.75: (self.p(lambda t: t >= 4) + self.p(lambda t: t == 3) / 2, self.p(lambda t: t <= 2)),
                 3.25: (self.p(lambda t: t >= 4), self.p(lambda t: t <= 2) + self.p(lambda t: t == 3) / 2)}
        for line, (won, lost) in cases.items():
            self.assertAlmostEqual(self.share(line), won / (won + lost), places=12)

    def test_the_settlement_matches_win_share_on_a_margin_equal_to_the_total(self):
        for line in LINES:
            self.assertAlmostEqual(self.share(line), mi.win_share(self.totals, self.probs, 'home', -line), places=12)


class FitTests(unittest.TestCase):
    def exact_targets(self, line):
        """Margin-free targets drawn exactly from GRID, with the totals input at `line`."""
        inputs = mi.model_inputs(grid(), MAIN_AH, line)
        return {'home': inputs['home'], 'draw': inputs['draw'], 'away': inputs['away'], 'over_line': inputs['over_line'],
                'totals_line': line, 'ah_main': inputs['ah_main'], 'ah_line': MAIN_AH}

    def test_fit_b_recovers_the_grid_from_any_line(self):
        truth = mi.model_inputs(grid(), None)['over_2_5']
        for line in LINES:
            with self.subTest(line=line):
                result = mi.fit(self.exact_targets(line), include_ah=True)
                self.assertTrue(result.usable, result.reasons)
                self.assertEqual(set(result.residuals), set(mi.INPUTS_B_LINE))
                self.assertLess(result.max_residual, 1e-6)
                np.testing.assert_allclose((result.lam_home, result.lam_away, result.rho), GRID, atol=1e-3)
                self.assertAlmostEqual(mi.model_inputs(result.matrix, None)['over_2_5'], truth, places=4)
                fit_a = mi.fit(self.exact_targets(line), include_ah=False)
                self.assertTrue(fit_a.usable, fit_a.reasons)
                self.assertEqual(set(fit_a.residuals), set(mi.INPUTS_A_LINE))

    def test_the_tolerance_and_fail_closed_rules_are_unchanged(self):
        targets = self.exact_targets(4.5)
        targets.update(home=0.3, draw=0.4, away=0.3, over_line=0.9)  # a very drawish match with 5+ goals: impossible
        result = mi.fit(targets, include_ah=True)
        self.assertFalse(result.usable)
        self.assertTrue(any(r.startswith('residual ') and r.endswith(f'above {mi.MAX_RESIDUAL:.2f}')
                            for r in result.reasons), result.reasons)
        missing = {k: v for k, v in self.exact_targets(3.0).items() if k not in ('over_line', 'totals_line')}
        self.assertEqual(mi.fit(missing, include_ah=True).reasons, ['missing input: over_2_5'])
        nan = {**self.exact_targets(3.0), 'over_line': float('nan')}
        self.assertEqual(mi.fit(nan, include_ah=True).reasons, ['missing input: over_line'])

    def test_targets_take_the_2_5_pair_or_another_line_never_both(self):
        with self.assertRaises(ValueError):
            mi.targets_from_prices((2.0, 3.5, 3.8), (1.9, 1.95), (0.0, 1.9, 1.95), totals=(3.0, 1.9, 1.95))
        standard = mi.targets_from_prices((2.0, 3.5, 3.8), (1.9, 1.95), (0.0, 1.9, 1.95))
        self.assertEqual(set(standard), {'home', 'draw', 'away', 'over_2_5', 'ah_line', 'ah_main'})
        line = mi.targets_from_prices((2.0, 3.5, 3.8), None, (0.0, 1.9, 1.95), totals=(3.25, 1.9, 1.95))
        self.assertEqual((line['totals_line'], line['over_line']), (3.25, mi.devig_two_way(1.9, 1.95)[0]))
        self.assertNotIn('over_2_5', line)


class CaptureTests(OfflineQuotePolicyTestCase):
    def payload(self, stamp=FRESH):
        def pair(point, over, under):
            return [{'name': 'Over', 'point': point, 'price': over}, {'name': 'Under', 'point': point, 'price': under}]
        return {'home_team': 'Home FC', 'away_team': 'Away FC', 'bookmakers': [
            {'key': 'pinnacle', 'title': 'Pinnacle', 'markets': [
                {'key': 'totals', 'last_update': stamp, 'outcomes': pair(3.75, 1.87, 2.04)},
                {'key': 'alternate_totals', 'last_update': stamp,
                 'outcomes': pair(2.75, 1.40, 3.00) + pair(3.25, 1.60, 2.40)}]},
            {'key': 'onexbet', 'title': '1xBet', 'markets': [
                {'key': 'totals', 'last_update': stamp, 'outcomes': pair(3.5, 1.95, 1.85)}]}]}

    def test_pinnacle_main_line_is_captured_whatever_its_point(self):
        quotes = v27.capture_quotes(self.payload(), NOW, ('totals', 'alternate_totals'))
        self.assertEqual([(q['bookmaker'], q['market_key'], q['point'], q['prices']) for q in quotes],
                         [('Pinnacle', 'totals', 3.75, {'over': 1.87, 'under': 2.04})])
        pin = v27.pinnacle_quotes({'price_edge_quotes': json.dumps(quotes)})
        self.assertIsNone(pin['ou25'])
        self.assertEqual(pin['totals_main'], (3.75, 1.87, 2.04, FRESH))

    def test_the_main_line_keeps_the_freshness_rule(self):
        self.assertEqual(v27.capture_quotes(self.payload(STALE), NOW, ('totals', 'alternate_totals')), [])

    def test_a_2_5_main_line_is_both_the_2_5_pair_and_the_main_line(self):
        data = row()
        pin = v27.pinnacle_quotes(data)
        self.assertEqual(pin['totals_main'][0], 2.5)
        self.assertEqual(pin['totals_main'][1:], pin['ou25'])

    def test_rows_captured_before_the_main_line_have_none(self):
        data = row(quotes=[q for q in json.loads(row()['price_edge_quotes']) if q['market'] == 'h2h'])
        self.assertIsNone(v27.pinnacle_quotes(data)['totals_main'])

    def test_a_merged_run_keeps_the_newest_main_line(self):
        older = quote('totals', {'over': 1.9, 'under': 1.95}, key='totals', point=3.5,
                      stamp=(NOW - pd.Timedelta(minutes=4)).isoformat())
        newer = quote('totals', {'over': 1.87, 'under': 2.04}, key='totals', point=3.75)
        self.assertEqual(v27.pinnacle_quotes(row(quotes=[older, newer]))['totals_main'][0], 3.75)


class SelectionTests(OfflineQuotePolicyTestCase):
    def test_outside_a_run_scope_the_fit_needs_the_2_5_pair(self):
        # The scope defaults to off: a caller that sets no switch (offline tools, runs recorded before it) never
        # falls back. The live config switches it on for live runs (Paul, 30 Nov 2026).
        self.assertFalse(v27.totals_fallback_enabled())
        fit, info = v27.market_fit(v27.pinnacle_quotes(fixture()), NOW)
        self.assertFalse(fit.usable)
        self.assertEqual(fit.reasons, ['missing input: over_2_5'])
        self.assertIsNone(info['totals_line'])
        self.assertTrue(v28.load_settings()[v27.TOTALS_FALLBACK_SETTING])

    def test_switched_on_the_main_line_fits_whole_quarter_and_half_lines(self):
        for line in LINES:
            with self.subTest(line=line):
                fit, info = fit_of(fixture(main_line=line), True)
                self.assertTrue(fit.usable, fit.reasons)
                self.assertEqual(info['totals_line'], line)
                self.assertEqual(list(info['input_stamps']), ['h2h', 'totals', 'ah_main'])
                self.assertTrue(info['fit_a'].usable)
                self.assertLess(fit.max_residual, 0.01)  # 3% margin, rounded odds
                truth = mi.price(mi.Fit('B', True, [], matrix=grid()), 'away', 1.5)['p_no_loss']
                self.assertAlmostEqual(mi.price(fit, 'away', 1.5)['p_no_loss'], truth, delta=0.01)

    def test_a_usable_2_5_pair_always_wins(self):
        for line in LINES:
            data = fixture(main_line=line, with_2_5=True)
            on, on_info = fit_of(data, True)
            off, off_info = fit_of(data, False)
            same_fit(self, on, off)
            same_fit(self, on_info['fit_a'], off_info['fit_a'])
            self.assertEqual((on_info['totals_line'], on_info['input_stamps'], on_info['overrounds']),
                             (2.5, off_info['input_stamps'], off_info['overrounds']))

    def test_a_stale_or_future_2_5_pair_gives_way_to_a_fresh_main_line(self):
        _, info = fit_of(fixture(with_2_5=True, ou_stamp=STALE), True)
        self.assertEqual(info['totals_line'], 3.0)
        fit, info = fit_of(fixture(with_2_5=True, ou_stamp=FUTURE), True, cutoff=True)
        self.assertEqual(info['totals_line'], 3.0)
        self.assertTrue(fit.usable, fit.reasons)

    def test_no_fallback_onto_a_stale_or_future_main_line(self):
        fit, info = fit_of(fixture(main_stamp=STALE), True)
        self.assertEqual((fit.reasons, info['totals_line']), (['missing input: over_2_5'], None))
        fit, info = fit_of(fixture(main_stamp=FUTURE), True, cutoff=True)
        self.assertEqual((fit.reasons, info['totals_line']), (['missing input: over_2_5'], None))
        # A stale 2.5 pair beside a stale main line keeps today's reasons.
        on, _ = fit_of(fixture(with_2_5=True, ou_stamp=STALE, main_stamp=STALE), True)
        off, _ = fit_of(fixture(with_2_5=True, ou_stamp=STALE, main_stamp=STALE), False)
        self.assertEqual(on.reasons, off.reasons)
        self.assertIn('stale input: ou25', on.reasons)

    def test_the_switch_must_be_a_boolean(self):
        with self.assertRaises(ValueError):
            with v27.totals_fallback_scope('yes'):
                pass
        self.assertFalse(v27.recorded_totals_fallback({}))
        self.assertTrue(v27.recorded_totals_fallback({'totals_line_fallback': True}))
        with self.assertRaises(ValueError):
            v27.recorded_totals_fallback({'totals_line_fallback': 1})


def live_settings(enabled):
    return {**v28.load_settings(), v27.TOTALS_FALLBACK_SETTING: enabled}


def build(rows, enabled):
    # A monitor list too, so the correction-monitoring record is built for the fallback fixture as well.
    return v28.build_shortlist(pd.DataFrame(rows), NOW, execution_policy=POLICY, settings=live_settings(enabled),
                               monitor=[])


def by_fixture(decisions):
    return {home: part.reset_index(drop=True) for home, part in decisions.groupby('home_team', sort=True)}


class RunTests(OfflineQuotePolicyTestCase):
    """The live cagey build with the switch off and on."""

    ROWS = staticmethod(lambda: [
        row(home='Main 2.5 FC'),  # Pinnacle's main line is 2.5
        fixture(home='Alternate 2.5 FC', main_line=3.25, with_2_5=True),  # 2.5 from alternate_totals, main 3.25
        fixture(home='Quarter FC', main_line=2.75, with_2_5=True),
        fixture(home='No 2.5 FC', main_line=3.75),  # the 29 Nov case: main 3.75, no 2.5 on the ladder
        fixture(home='Stale main FC', main_line=3.5, main_stamp=STALE),  # nothing to fall back on
    ])

    def test_every_fixture_that_fits_today_is_byte_identical_with_the_switch_on(self):
        off_list, off, off_summary = build(self.ROWS(), False)
        on_list, on, on_summary = build(self.ROWS(), True)
        off_rows, on_rows = by_fixture(off), by_fixture(on)
        fitting = sorted(h for h, part in off_rows.items() if part.fit_usable.astype(bool).all())
        self.assertEqual(fitting, ['Alternate 2.5 FC', 'Main 2.5 FC', 'Quarter FC'])
        for home in fitting:
            with self.subTest(home=home):
                self.assertEqual(on_rows[home].to_csv(index=False), off_rows[home].to_csv(index=False))
                self.assertTrue(on_rows[home].fit_totals_line.eq(2.5).all())
        for frame in (off_list, on_list):
            self.assertIn(v27.TOTALS_LINE_COLUMN, frame.columns)
        self.assertEqual(off_list.loc[off_list.home_team.isin(fitting)].to_csv(index=False),
                         on_list.loc[on_list.home_team.isin(fitting)].to_csv(index=False))
        tier_off, tier_on = v28.cagey_tier_list(off), v28.cagey_tier_list(on)
        self.assertEqual(tier_off.loc[tier_off.home_team.isin(fitting)].to_csv(index=False),
                         tier_on.loc[tier_on.home_team.isin(fitting)].to_csv(index=False))
        # The 29 Nov case: no cagey view today, a fit on the main line with the switch on.
        self.assertTrue(off_rows['No 2.5 FC'].fit_reasons.str.contains('missing input: over_2_5').all())
        self.assertTrue(off_rows['No 2.5 FC'].fit_totals_line.isna().all())
        self.assertTrue(on_rows['No 2.5 FC'].fit_usable.astype(bool).all())
        self.assertTrue(on_rows['No 2.5 FC'].fit_totals_line.eq(3.75).all())
        self.assertTrue(on_rows['No 2.5 FC'].cagey_corrected_score.notna().all()
                        if 'cagey_corrected_score' in on else on_rows['No 2.5 FC'].cagey_score.notna().all())
        self.assertEqual(on_rows['Stale main FC'].to_csv(index=False), off_rows['Stale main FC'].to_csv(index=False))
        # Summaries record the switch and count the fixtures by the line that fed their fit.
        self.assertIs(off_summary[v27.TOTALS_FALLBACK_SETTING], False)
        self.assertIs(on_summary[v27.TOTALS_FALLBACK_SETTING], True)
        self.assertEqual(off_summary[v28.TOTALS_FALLBACK_COUNTS],
                         {'fitted_on_2_5': 3, 'fitted_on_main_line': 0, 'no_totals_line': 2})
        self.assertEqual(on_summary[v28.TOTALS_FALLBACK_COUNTS],
                         {'fitted_on_2_5': 3, 'fitted_on_main_line': 1, 'no_totals_line': 1})

    def test_the_correction_reads_the_fitted_grid_for_its_2_5_input(self):
        model = nm.production_model()
        data = fixture(main_line=3.75)
        with v27.totals_fallback_scope(True):
            pin = v27.pinnacle_quotes(data)
            fit, info = v27.market_fit(pin, NOW)
        self.assertIsNotNone(v28.corrected_context(pin, fit, info, model))
        off_fit, off_info = v27.market_fit(pin, NOW)  # switch off: no fit, no corrected distribution
        self.assertIsNone(v28.corrected_context(pin, off_fit, off_info, model))

    def test_replays_follow_the_recorded_switch(self):
        _, _, summary = build(self.ROWS(), True)
        settings = {k: summary.get(k) for k in v28.REPLAY_SETTINGS}
        self.assertIs(settings[v27.TOTALS_FALLBACK_SETTING], True)
        _, replay, _ = v28.build_shortlist(pd.DataFrame(self.ROWS()), NOW, execution_policy=POLICY,
                                           settings={**settings, 'shortlist_lookahead_hours': 24})
        self.assertTrue(by_fixture(replay)['No 2.5 FC'].fit_totals_line.eq(3.75).all())
        # A run that records no switch (every run before it existed) replays with it off and without the column.
        old = {k: v for k, v in settings.items() if k != v27.TOTALS_FALLBACK_SETTING}
        _, replay, old_summary = v28.build_shortlist(pd.DataFrame(self.ROWS()), NOW, execution_policy=POLICY,
                                                     settings={**old, 'shortlist_lookahead_hours': 24})
        self.assertNotIn(v27.TOTALS_LINE_COLUMN, replay.columns)
        self.assertNotIn(v27.TOTALS_FALLBACK_SETTING, old_summary)
        self.assertFalse(by_fixture(replay)['No 2.5 FC'].fit_usable.astype(bool).any())

    def test_the_master_row_carries_the_line(self):
        import master_reconciliation as mr
        import master_shortlist as ms
        _, decisions, _ = build(self.ROWS(), True)
        frame = mr.reconcile(decisions, None, mr.load_config(), pd.DataFrame(self.ROWS()), NOW.isoformat())
        self.assertEqual(list(frame.columns), mr.columns_for(True))
        self.assertEqual(mr.columns_for(True).index(v27.TOTALS_LINE_COLUMN),
                         mr.COLUMNS.index(mr.IDENTITY_COLUMNS[-1]) + 1)
        live, _ = ms.previous_live(decisions, NOW.isoformat(), pd.DataFrame(self.ROWS()))
        self.assertEqual(list(live.columns), ms.live_columns(True))
        self.assertTrue(ms.matches_new(live, live))
        # Decision rows without the column (every run before the switch): the master's columns are exactly as before.
        old = mr.reconcile(decisions.drop(columns=v27.TOTALS_LINE_COLUMN), None, mr.load_config(),
                           pd.DataFrame(self.ROWS()), NOW.isoformat())
        self.assertEqual(list(old.columns), mr.COLUMNS)
        self.assertNotIn(v27.TOTALS_LINE_COLUMN, mr.COLUMNS)
        lines = dict(zip(decisions.home_team, decisions.fit_totals_line))
        for item in frame.to_dict('records'):
            self.assertEqual(pd.isna(item['fit_totals_line']), pd.isna(lines[item['home_team']]))
            if not pd.isna(item['fit_totals_line']):
                self.assertEqual(item['fit_totals_line'], lines[item['home_team']])

    def test_the_readable_cagey_view_follows_the_run_switch(self):
        import readable_views as rv
        for enabled, expect_grid in ((False, False), (True, True)):
            summary = {**{k: v for k, v in live_settings(enabled).items() if k in v28.REPLAY_SETTINGS},
                       'cagey_model_version': nm.PRODUCTION_VERSION}
            view = rv.cagey_view(fixture(main_line=3.75), NOW, rv.CageySettings(summary))
            self.assertEqual('matrix' in view, expect_grid, view.get('reason'))


@slow
class ArchivedRunTests(OfflineQuotePolicyTestCase):
    def test_an_archived_run_gives_the_same_decisions_with_the_switch_on(self):
        """The 29 Nov 2026 14:34 run (22 forecasts, two without a 2.5 pair), rebuilt with its recorded settings:
        switching the fallback on changes nothing, because that run captured no main line other than 2.5."""
        pinned_runs.snapshot(SNAPSHOT.name)  # pinned: skipped locally if absent, a failure on CI
        summary = json.loads((SNAPSHOT / 'selection_summary.json').read_text(encoding='utf-8'))
        predictions = pd.read_csv(SNAPSHOT / 'predictions.csv', low_memory=False)
        base = {**{k: summary.get(k) for k in v28.REPLAY_SETTINGS},
                'price_edge_execution_version': summary.get('price_edge_execution_version', 1),
                'shortlist_lookahead_hours': summary['shortlist_lookahead_hours']}
        model = nm.load(summary['cagey_model_version'])
        frames = {}
        for enabled in (False, True):
            _, decisions, _ = v28.build_shortlist(predictions, pd.Timestamp(summary['generated_at_utc']), None,
                                                  summary.get('quote_execution_policy'),
                                                  settings={**base, v27.TOTALS_FALLBACK_SETTING: enabled},
                                                  model=model, monitor=[])
            frames[enabled] = decisions
        self.assertEqual(frames[True].to_csv(index=False), frames[False].to_csv(index=False))
        decisions = frames[False]
        in_window = ~decisions.rejection_reasons.fillna('').str.contains('kickoff outside')
        missing = decisions.loc[in_window & decisions.fit_reasons.fillna('').str.contains('missing input: over_2_5')]
        self.assertEqual(sorted(missing.home_team.unique()), ['Deportivo La Coruna', 'TSG Hoffenheim'])


def impossible_main_line(home='Impossible FC'):
    """A fixture whose main totals line no Dixon-Coles grid can match beside its 1X2: 4.5 goals priced as near
    certain in a match whose 1X2 says it is very likely to be level."""
    data = fixture(home=home, main_line=4.5)
    quotes = json.loads(data['price_edge_quotes'])
    for q in quotes:
        if q['market'] == 'h2h':
            q['prices'] = {'home': 3.6, 'draw': 2.35, 'away': 3.6}
        elif q['market_key'] == 'totals':
            q['prices'] = {'over': 1.06, 'under': 9.5}
    data['price_edge_quotes'] = json.dumps(quotes)
    data['asian_handicap_offers'] = json.dumps(ah_pair(0.0, 1.95, 1.95, key='spreads'))
    return data


class ResidualFailureTests(OfflineQuotePolicyTestCase):
    """A fallback fit that hits the 3pp residual limit fails closed and gets a line in the run summary."""

    def test_the_summary_names_the_fixture_and_the_main_line_it_tried(self):
        _, decisions, summary = build([*RunTests.ROWS(), impossible_main_line()], True)
        rows = by_fixture(decisions)['Impossible FC']
        self.assertFalse(rows.fit_usable.astype(bool).any())
        self.assertTrue(rows.fit_totals_line.eq(4.5).all())
        failures = summary[v28.TOTALS_FALLBACK_FAILURES]
        self.assertEqual([(f['home_team'], f['main_line']) for f in failures], [('Impossible FC', 4.5)])
        self.assertGreater(failures[0]['max_residual'], mi.MAX_RESIDUAL)
        self.assertIn('main totals line 4.5', failures[0]['message'])
        self.assertIn('failed closed', failures[0]['message'])
        # No failure, no key.
        _, _, clean = build(RunTests.ROWS(), True)
        self.assertNotIn(v28.TOTALS_FALLBACK_FAILURES, clean)

    def test_the_run_outcome_carries_one_note_per_failure(self):
        import tempfile
        from football_value_pipeline_v2_standalone import run_outcome
        _, _, summary = build([impossible_main_line()], True)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'conservative_bet_summary.json').write_text(json.dumps(summary, default=str), encoding='utf-8')
            outcome = run_outcome(Path(tmp), 2)
        self.assertEqual(outcome['notes'], [summary[v28.TOTALS_FALLBACK_FAILURES][0]['message']])


def graded(n, line, hit_share, predicted, weeks=4, start='2026-12-07T15:00:00Z', profit=0.1, clv=0.01):
    """`n` graded picks fitted on `line`, no-loss on the first hit_share of them, over `weeks` kickoff weeks."""
    hits = round(n * hit_share)
    kickoff = pd.Timestamp(start)
    return pd.DataFrame({
        'league': 'Bundesliga', 'home_team': [f'Home {line} {i}' for i in range(n)], 'away_team': 'Away',
        'kickoff_utc': [(kickoff + pd.Timedelta(weeks=i % weeks)).isoformat() for i in range(n)],
        'market_to_bet': 'Asian Handicap Away +1.5', 'bookmaker': 'Pinnacle', 'fit_totals_line': line,
        'result_status': ['WON'] * hits + ['LOST'] * (n - hits), 'cagey_no_loss_probability': predicted,
        'unit_profit': [profit] * hits + [-1.0] * (n - hits), 'clv': clv})


class WeeklyReviewTests(unittest.TestCase):
    def review(self, tier, master=None):
        import price_edge_tracking as pet
        return pet.totals_line_review({'cagey tier': tier, 'master': master if master is not None else pd.DataFrame()})

    def test_fallback_picks_are_reported_apart_from_the_rest(self):
        import price_edge_tracking as pet
        tier = pd.concat([graded(12, 3.75, 0.75, 0.80, weeks=2), graded(30, 2.5, 0.8, 0.8),
                          graded(5, None, 0.6, 0.7).assign(fit_totals_line=None)], ignore_index=True)
        review = self.review(tier)
        main, rest = review['pooled']['main line'], review['pooled']['rest']
        self.assertEqual((main['n'], rest['n']), (12, 35))
        self.assertAlmostEqual(main['no_loss_hit_rate'], 9 / 12)
        self.assertAlmostEqual(main['cagey_no_loss_predicted'], 0.80)
        self.assertEqual(review['status'], 'WAITING')
        # Too few picks and weeks for intervals: point estimates only.
        self.assertFalse(main['intervals'])
        self.assertIsNone(main['roi']['low95'])
        self.assertTrue(rest['intervals'])
        self.assertIsNotNone(rest['clv']['low95'])
        text = '\n'.join(pet.totals_line_lines(review))
        self.assertIn('Totals-line fallback', text)
        self.assertIn('pooled: main line (fallback) | 12 |', text)
        self.assertIn('cagey tier: rest | 35 |', text)

    def test_the_master_and_the_cagey_tier_are_pooled_without_counting_a_pick_twice(self):
        picks = graded(30, 3.25, 0.8, 0.8)
        review = self.review(picks, pd.concat([picks.iloc[:10], graded(25, 3.0, 0.8, 0.8)], ignore_index=True))
        self.assertEqual(review['pooled']['main line']['n'], 55)
        self.assertEqual(review['by_list']['master']['main line']['n'], 35)
        self.assertEqual(review['status'], 'REVIEWED: KEEP')
        self.assertFalse(review['switch_off'])

    def test_a_hit_rate_clearly_below_the_prediction_recommends_switching_it_off(self):
        import model_activity as ma
        review = self.review(graded(60, 3.75, 0.5, 0.85, weeks=6))
        self.assertEqual(review['status'], 'SWITCH OFF RECOMMENDED')
        self.assertTrue(review['switch_off'])
        self.assertLess(review['pooled']['main line']['hit_minus_predicted']['high95'], 0)
        self.assertIn('totals_line_fallback to false', review['message'])
        # Below the review size it only waits, however poor the hit rate.
        self.assertEqual(self.review(graded(40, 3.75, 0.5, 0.85, weeks=6))['status'], 'WAITING')
        summary = {'totals_line_fallback_review': review}
        check = ma.totals_fallback_check(summary)
        self.assertEqual((check['status'], check['data']['switch_off']), ('SWITCH OFF RECOMMENDED', True))
        events = ma.review_events([], None, summary, when='2027-01-11T08:00:00Z')
        self.assertEqual([e['key'] for e in events], ['review:totals_line_fallback'])

    def test_the_activity_line_waits_until_there_are_fallback_picks(self):
        import model_activity as ma
        check = ma.totals_fallback_check({'totals_line_fallback_review': self.review(graded(3, 3.75, 1.0, 0.8))})
        self.assertEqual(check['status'], 'waiting (3 of 50 graded fallback picks)')
        self.assertIsNone(ma.totals_fallback_check({}))


class SwitchStateTests(unittest.TestCase):
    def test_the_live_switch_is_on_and_in_the_activity_switch_state(self):
        import model_activity as ma
        root = Path(__file__).resolve().parents[1]
        state = ma.switch_state(root / 'master_shortlist_config.json', root / 'research_config.json',
                                root / 'cagey_correction_config.json')
        self.assertIs(state['cagey_totals_line_fallback'], True)
        self.assertIn('totals-line fallback on', ma.switch_settings_text(state))  # the market ratio follows it (7 Dec 2026)
        # The release PR logged the switch, so a forecast run finds nothing changed.
        log = ma.read(root / ma.LOG)
        self.assertIsNone(ma.switch_event(ma.last(log, 'switches')['data']['state_after'], state))
        self.assertIsNotNone(ma.last(log, 'release:cagey totals-line fallback'))


if __name__ == '__main__':
    unittest.main()
