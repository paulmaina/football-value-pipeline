"""C6S2 live (Paul, 8 Dec 2026; docs/plan.md Phase 12 step B8): the frozen block at forecast time, the research
shortlist's no-loss columns read through it, the run summary, the switch, the activity log and the weekly
C6S2-vs-C6 rollback rule."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from offline_test_case import OfflineQuotePolicyTestCase
from test_price_edge_shortlist import NOW
from test_research_no_loss_rule import DISTRIBUTION, KINDS, evidence_row, item
import profit_shortlist as ps
import research_no_loss_live as nll
import research_no_loss_review as review

REPO = Path(__file__).resolve().parents[1]
FIT = {'candidate_version': 'research-low-score-then-sharpen-walk-forward-v1', 'delta': 0.05338904060945406,
       'end_exclusive': '2026-12-14', 'expected_origin': '2026-11-30', 'fits_version': 'research-c6-live-fits-v1',
       'low_score_status': 'fitted', 'origin': '2026-11-30', 'rho': -0.014873623667532965,
       'slope': 1.1386771872930632, 'slope_status': 'fitted', 'stale': False}
RATES = [1.0586766278330175, 1.0761576340151913]
ROW = {'league': 'La Liga', 'home_team': 'Rayo Vallecano', 'away_team': 'Athletic Club',
       'kickoff_utc': '2026-12-09T19:00:00+00:00'}


def c6_context():
    import research_low_score_sharpen as c6
    from asian_handicap import margins
    from team_research import VERSION
    return {'version': VERSION, 'goal_rates': list(RATES), 'c6_fit': dict(FIT),
            'margin_distribution': json.loads(margins(c6.live_grid(RATES, FIT)))}


class FakeFeatures:
    """A Features stand-in: the real research_fotmob_v2 maths, a fixed feature for every fixture."""

    def __init__(self, value=0.15, fresh=True):
        import research_fotmob_v2 as rf
        self.rf, self.spec = rf, rf.spec(['xg'])
        names = [n for n, _, _ in self.spec['side']]
        self.value = None if not fresh else (
            {n: (value, 8) for n in names}, {n: (-value, 8) for n in names}, {n: (0., 1) for n, _ in self.spec['match']})
        self.calls = []

    def league_key(self, league):
        return 'la-liga' if league == 'La Liga' else None

    def feature(self, key, home, away, day):
        self.calls.append((key, home, away, day))
        return self.value


def config(tmp, value):
    path = Path(tmp) / 'research_config.json'
    path.write_text(json.dumps({'no_loss': {'domestic': value}}), encoding='utf-8')
    return path


class SwitchTest(unittest.TestCase):
    def test_committed_switch_is_c6s2_and_tests_hold_it_at_c6(self):
        self.assertEqual(nll.configured(REPO / 'research_config.json'), nll.LIVE)
        self.assertEqual(nll.configured(), nll.ROLLBACK)  # tests/__init__.py: a missing file reads as C6

    def test_values_and_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(nll.configured(config(tmp, 'C6')), 'C6')
            self.assertEqual(nll.configured(config(tmp, 'C6S2')), 'C6S2')
            with self.assertRaises(ValueError):
                nll.configured(config(tmp, 'C6S'))
            empty = Path(tmp) / 'empty.json'
            empty.write_text('{}', encoding='utf-8')
            self.assertEqual(nll.configured(empty), 'C6')

    def test_parameters_are_the_declared_frozen_file(self):
        params = nll.parameters()
        self.assertEqual(params['version'], nll.VERSION)
        self.assertEqual(params['calibration_version'], nll.CALIBRATION_VERSION)
        self.assertEqual(params['C6S2']['w'], 0.8)
        self.assertEqual(set(params['C6S2']['groups']), {nll.BLEND, nll.FALLBACK})


class BlockTest(unittest.TestCase):
    def test_blend_prices_the_blended_rates_on_the_forecasts_own_c6_grid(self):
        import research_low_score_sharpen as c6
        from asian_handicap import margins
        features = FakeFeatures()
        context = c6_context()
        block = nll.block(ROW, context, features)
        self.assertEqual(block['group'], nll.BLEND)
        self.assertEqual(features.calls, [('la-liga', 'Rayo Vallecano', 'Athletic Club', '2026-12-09')])
        fit = nll.parameters()['C6F2xg_fit']
        scales = {k: tuple(v) for k, v in fit['scales'].items()}
        xg = features.rf.adjusted_rates(RATES, fit, features.rf.vectors(features.value, features.spec, scales),
                                        features.spec)
        blended = [(1 - 0.8) * a + 0.8 * b for a, b in zip(RATES, xg)]
        np.testing.assert_allclose(block['xg_goal_rates'], xg, rtol=0, atol=0)
        np.testing.assert_allclose(block['blended_goal_rates'], blended, rtol=0, atol=0)
        self.assertEqual(block['margin_distribution'], json.loads(margins(c6.live_grid(blended, FIT))))
        self.assertNotEqual(block['margin_distribution'], context['margin_distribution'])
        self.assertAlmostEqual(sum(block['margin_distribution'].values()), 1., places=9)
        self.assertEqual(block['parameters_sha256'], nll.PARAMETERS_SHA256)
        json.dumps(block, allow_nan=False)  # frozen in team_research_json

    def test_model_team_names_are_used_when_present(self):
        features = FakeFeatures()
        nll.block({**ROW, 'model_home_team': 'Rayo', 'model_away_team': 'Athletic'}, c6_context(), features)
        self.assertEqual(features.calls[0][1:3], ('Rayo', 'Athletic'))

    def test_stale_features_fall_back_to_c6_flagged(self):
        block = nll.block(ROW, c6_context(), FakeFeatures(fresh=False))
        self.assertEqual(block['group'], nll.FALLBACK)
        self.assertNotIn('margin_distribution', block)
        self.assertIn('no fresh FotMob features', block['reason'])

    def test_a_failing_source_never_stops_the_forecast(self):
        block = nll.block(ROW, c6_context(), None, 'OSError: no export')
        self.assertEqual(block['group'], nll.UNAVAILABLE)

        class Broken(FakeFeatures):
            def feature(self, *args):
                raise KeyError('boom')
        self.assertEqual(nll.block(ROW, c6_context(), Broken())['group'], nll.FALLBACK)

    def test_recorder_only_under_c6s2_and_only_domestic_v5(self):
        recorder = nll.Recorder()
        with patch.object(nll, 'Features', lambda clock: FakeFeatures()):
            self.assertIsNone(recorder(ROW, c6_context(), NOW))  # tests hold the switch at C6
            with tempfile.TemporaryDirectory() as tmp, patch.object(nll, 'CONFIG', config(tmp, 'C6S2')):
                self.assertEqual(recorder(ROW, c6_context(), NOW)['group'], nll.BLEND)
                ucl = {**ROW, 'league': 'UEFA Champions League'}
                self.assertIsNone(recorder(ucl, c6_context(), NOW))
                v4 = {k: v for k, v in c6_context().items() if k != 'c6_fit'}
                self.assertIsNone(recorder(ROW, v4, NOW))

    def test_recorder_survives_a_features_failure(self):
        def broken(clock):
            raise OSError('no export')
        with tempfile.TemporaryDirectory() as tmp, patch.object(nll, 'CONFIG', config(tmp, 'C6S2')), \
                patch.object(nll, 'Features', broken):
            recorder = nll.Recorder()
            self.assertEqual(recorder(ROW, c6_context(), NOW)['group'], nll.UNAVAILABLE)
            self.assertEqual(recorder(ROW, c6_context(), NOW)['group'], nll.UNAVAILABLE)


BLENDED = {'-2': .05, '-1': .15, '0': .3, '1': .3, '2': .2}


def with_block(group, distribution=BLENDED, **extra):
    row = evidence_row(**extra)
    evidence = json.loads(row['team_research_json'])
    block = {'version': nll.VERSION, 'group': group}
    if group == nll.BLEND:
        block['margin_distribution'] = dict(distribution)
    evidence[nll.BLOCK] = block
    row['team_research_json'] = json.dumps(evidence)
    return row


def no_loss_of(distribution, market, side, line, price=1.5):
    probs = ps.probabilities({}, item(market, side, line, price), {'margin_distribution': distribution})
    mass = np.array([probs['p_' + k] for k in KINDS])
    returns = np.array([price - 1, (price - 1) / 2, 0, -.5, -1])
    return float(mass[returns >= -1e-12].sum()), float(mass @ returns), float(mass[returns > 1e-12].sum())


class ShortlistColumnsTest(OfflineQuotePolicyTestCase):
    def annotate(self, row, market='Asian Handicap Home +0.25', side='home', line=.25, price=1.5):
        return ps.annotate(row, item(market, side, line, price), NOW, 0., rule=ps.RULE_NO_LOSS)

    def test_no_block_no_new_columns_and_c6_exactly(self):
        out = self.annotate(evidence_row())
        for column in nll.NO_LOSS_MODEL_COLUMNS:
            self.assertNotIn(column, out)
        self.assertAlmostEqual(out['research_no_loss_probability'],
                               no_loss_of(DISTRIBUTION, 'Asian Handicap Home +0.25', 'home', .25)[0])

    def test_blend_ranks_by_calibrated_c6s2_and_keeps_research_p_c6(self):
        before = self.annotate(evidence_row())
        out = self.annotate(with_block(nll.BLEND))
        raw, expected, positive = no_loss_of(BLENDED, 'Asian Handicap Home +0.25', 'home', .25)
        self.assertAlmostEqual(out['research_no_loss_probability'], nll.calibrated(raw, 'ah_plus', nll.BLEND), 12)
        self.assertAlmostEqual(out['research_expected_return'], expected, 12)
        self.assertAlmostEqual(out['research_positive_return_probability'], positive, 12)
        self.assertEqual(out['rank_probability'], out['research_no_loss_probability'])
        self.assertEqual(out['predicted_probability'], out['research_no_loss_probability'])
        self.assertEqual(out['research_no_loss_model'], nll.VERSION)
        self.assertEqual(out['research_no_loss_group'], nll.BLEND)
        self.assertAlmostEqual(out['research_no_loss_probability_c6'], before['research_no_loss_probability'], 12)
        for k in KINDS:  # the master's research view and the settlement columns stay C6's
            self.assertEqual(out['research_p_' + k], before['research_p_' + k])
        self.assertEqual(out['profit_probability'], before['profit_probability'])

    def test_fallback_calibrates_c6_with_the_fallback_group(self):
        before = self.annotate(evidence_row(), 'Double Chance 1X', 'home', .5)
        out = self.annotate(with_block(nll.FALLBACK), 'Double Chance 1X', 'home', .5)
        self.assertAlmostEqual(out['research_no_loss_probability'],
                               nll.calibrated(before['research_no_loss_probability'], 'dc', nll.FALLBACK), 12)
        self.assertEqual(out['research_expected_return'], before['research_expected_return'])
        self.assertEqual(out['research_no_loss_group'], nll.FALLBACK)
        self.assertEqual(out['research_no_loss_model'], nll.VERSION)

    def test_win_fallback_is_identity(self):
        before = self.annotate(evidence_row(), 'Home win', 'home', -.5)
        out = self.annotate(with_block(nll.FALLBACK), 'Home win', 'home', -.5)
        self.assertAlmostEqual(out['research_no_loss_probability'], before['research_no_loss_probability'], 12)

    def test_unavailable_is_c6_exactly_flagged(self):
        before = self.annotate(evidence_row())
        out = self.annotate(with_block(nll.UNAVAILABLE))
        self.assertEqual(out['research_no_loss_probability'], before['research_no_loss_probability'])
        self.assertEqual(out['research_no_loss_model'], nll.ROLLBACK)
        self.assertEqual(out['research_no_loss_group'], nll.UNAVAILABLE)

    def test_c6_only_ignores_every_block(self):
        before = self.annotate(evidence_row())
        with nll.c6_only():
            out = self.annotate(with_block(nll.BLEND))
        self.assertNotIn('research_no_loss_model', out)
        self.assertEqual(out['research_no_loss_probability'], before['research_no_loss_probability'])
        self.assertEqual(self.annotate(with_block(nll.BLEND))['research_no_loss_model'], nll.VERSION)

    def test_markets_outside_the_rule_stay_c6(self):
        out = ps.annotate(with_block(nll.BLEND), item('Double Chance 12', None, None), NOW, 0., rule=ps.RULE_NO_LOSS)
        self.assertEqual(out['research_no_loss_model'], nll.ROLLBACK)

    def test_summary_counts_fixtures_per_group(self):
        import price_edge_cagey_shortlist as v28
        frame = pd.DataFrame([
            {**ROW, 'research_no_loss_group': nll.BLEND, 'research_no_loss_model': nll.VERSION},
            {**ROW, 'research_no_loss_group': nll.BLEND, 'research_no_loss_model': nll.ROLLBACK},
            {**ROW, 'home_team': 'Getafe', 'research_no_loss_group': nll.FALLBACK, 'research_no_loss_model': nll.VERSION},
            {**ROW, 'league': 'UEFA Champions League', 'research_no_loss_group': None, 'research_no_loss_model': None}])
        out = v28.no_loss_model_summary(frame)
        self.assertEqual(out['fixtures_by_group'], {nll.BLEND: 1, nll.FALLBACK: 1})
        self.assertEqual(out['offers_priced_by_c6s2'], 2)
        self.assertEqual(out['version'], nll.VERSION)


class EnrichTest(OfflineQuotePolicyTestCase):
    def test_enrich_freezes_the_block_and_research_stays_c6(self):
        import copy
        import team_research as tr
        from test_research_v5 import frozen
        row, evidence, cutoff, _ = frozen()
        inputs = {k: v for k, v in row.items() if not k.startswith('research_') and k != 'team_research_json'}

        def run():
            with tempfile.TemporaryDirectory() as tmp,                     patch.object(tr, 'collect_fixture', side_effect=lambda r, c: copy.deepcopy(evidence)):
                return tr.enrich(pd.DataFrame([inputs]), tmp, fetch=False,
                                 clock=lambda: cutoff.to_pydatetime()).iloc[0]
        plain = run()
        with tempfile.TemporaryDirectory() as cfg, patch.object(nll, 'CONFIG', config(cfg, 'C6S2')),                 patch.object(nll, 'Features', lambda clock: FakeFeatures()),                 patch.object(nll, 'is_domestic_v5', lambda row, context: True):
            out = run()
        frozen_context = json.loads(out['team_research_json'])
        self.assertEqual(frozen_context[nll.BLOCK]['group'], nll.BLEND)
        self.assertNotIn(nll.BLOCK, json.loads(plain['team_research_json']))
        for column in [c for c in out.index if c.startswith('research_p_')]:
            self.assertEqual(out[column], plain[column])
        rest = {k: v for k, v in frozen_context.items() if k != nll.BLOCK}
        self.assertEqual(rest, json.loads(plain['team_research_json']))


def graded(weeks, rate, picks_per_week=60):
    rows = []
    for w in range(weeks):
        for i in range(picks_per_week):
            win = (i / picks_per_week) < rate
            rows.append({'fixture_key': f'w{w}-{i}', 'week': f'2026-W{50 + w}', 'no_loss': int(win),
                         'strict_win': int(win), 'unit_profit': .5 if win else -1., 'offered_decimal_odds': 1.5})
    return pd.DataFrame(rows)


def bets(weeks, p_c6s2, p_c6, rate=.6, n=60, family='ah_plus'):
    rows = []
    for w in range(weeks):
        for i in range(n):
            rows.append({'week': f'2026-W{50 + w}', 'no_loss': int(i / n < rate), 'p_c6s2': p_c6s2, 'p_c6': p_c6,
                         'family': family})
    return pd.DataFrame(rows)


class ReviewDecisionTest(unittest.TestCase):
    def test_collecting_below_150_picks_or_3_weeks(self):
        out = review.decide(graded(2, .3), graded(2, .9), bets(2, .1, .6))
        self.assertFalse(out['eligible'])
        self.assertFalse(out['triggered'])
        self.assertTrue(out['status'].startswith('collecting (120 of 150'))

    def test_a_shortlist_no_loss_rate_clearly_worse_triggers(self):
        out = review.decide(graded(4, .4), graded(4, .8), bets(4, .6, .6))
        self.assertTrue(out['eligible'])
        self.assertTrue(out['triggered'])
        self.assertEqual(out['status'], review.ROLLBACK_TRIGGERED)
        self.assertIn('(a)', out['message'])
        self.assertLess(out['shortlist_no_loss_rate_c6s2_minus_c6']['high'], 0)

    def test_b_log_loss_clearly_worse_triggers(self):
        out = review.decide(graded(4, .6), graded(4, .6), bets(4, .2, .6))
        self.assertTrue(out['triggered'])
        self.assertIn('(b)', out['message'])
        self.assertNotIn('(a)', out['message'])
        self.assertLess(out['log_loss_gain_c6_minus_c6s2']['high'], 0)

    def test_better_or_level_keeps_c6s2(self):
        out = review.decide(graded(4, .6), graded(4, .6), bets(4, .6, .4))
        self.assertTrue(out['eligible'])
        self.assertFalse(out['triggered'])
        self.assertEqual(out['status'], 'keep C6S2')
        self.assertGreater(out['log_loss_gain_c6_minus_c6s2']['estimate'], 0)

    def test_levels_per_family_every_week(self):
        out = review.decide(graded(1, .6), graded(1, .6), bets(1, .7, .5, rate=.6))
        level = out['levels']['ah_plus']
        self.assertEqual(level['bets'], 60)
        self.assertAlmostEqual(level['level_c6s2_points'], 10.)
        self.assertAlmostEqual(level['level_c6_points'], -10.)
        self.assertEqual(out['levels']['win'], {'bets': 0})
        text = '\n'.join(review.markdown({'model': nll.VERSION, 'runs': {}, **out}))
        self.assertIn('| ah_plus | 60 | 60.0% | +10.0 | -10.0 |', text)

    def test_weekly_review_runs_it_and_the_banner_leads_the_report(self):
        import lost_pick_alarms
        import price_edge_tracking as pet
        clock = pd.Timestamp('2026-12-08', tz='UTC')
        with tempfile.TemporaryDirectory() as tmp, patch('closing_odds.load_observations', return_value=([], [])):
            summary = pet.review(Path(tmp), [], [], clock)
        self.assertTrue(summary['research_no_loss_review']['status'].startswith('collecting'))
        self.assertIn('## Research no-loss model: C6S2 against C6 replayed on the same runs', pet.report(summary))
        summary['research_no_loss_review'] = {'model': nll.VERSION, 'runs': {'runs': 9},
                                              **review.decide(graded(4, .4), graded(4, .8), bets(4, .6, .6))}
        body = pet.report(summary).splitlines()
        first = body[body.index('## Other alerts') + 2]  # right after the lost-pick alarms, which open the report
        self.assertEqual([line for line in body if line.startswith('## ')][:2], [lost_pick_alarms.HEADING, '## Other alerts'])
        self.assertEqual(first.split(' (')[0], f'> **{review.ROLLBACK_TRIGGERED}**')
        self.assertIn('research no-loss model C6S2', first)
        self.assertEqual(review.markdown(None), [])

    def test_eligible_rows_one_identity_per_bet(self):
        frame = pd.DataFrame([
            {**ROW, 'market': 'Asian Handicap Home +0.25', 'handicap_side': 'home', 'handicap_line': .25,
             'value_market_group': 'asian_handicap', 'research_eligibility_status': 'ELIGIBLE',
             'research_no_loss_probability': .7, 'research_no_loss_probability_c6': .68},
            {**ROW, 'market': 'Asian Handicap Home +0.50', 'handicap_side': 'home', 'handicap_line': .5,
             'value_market_group': 'asian_handicap', 'research_eligibility_status': 'ELIGIBLE',
             'research_no_loss_probability': .75, 'research_no_loss_probability_c6': .72},
            {**ROW, 'market': 'Home win', 'handicap_side': 'home', 'handicap_line': -.5,
             'value_market_group': 'match_winner', 'research_eligibility_status': 'NOT_ELIGIBLE',
             'research_no_loss_probability': .4, 'research_no_loss_probability_c6': .41}])
        rows = review.eligible_rows(frame)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len({r['value_market_group'] for r in rows}), 2)
        self.assertEqual(rows[0]['research_value_market_group'], 'asian_handicap')
        self.assertEqual(review.eligible_rows(frame.drop(columns=['research_no_loss_probability_c6'])), [])


class ReviewRunTest(unittest.TestCase):
    """review() end to end on one saved C6S2 run: the stored list, C6 replayed with the blocks ignored, and the
    run's recorded eligible decision rows (settlement stubbed: every home-side bet wins, away-side bets lose)."""

    def test_one_run_through_the_review(self):
        import decision_history
        import price_edge_tracking as pet
        sha = 'b' * 40
        kickoff = '2026-12-12T15:00:00+00:00'
        base = {**ROW, 'kickoff_utc': kickoff, 'bookmaker': 'Pinnacle', 'offered_decimal_odds': 1.8}
        pick = {**base, 'market': 'Asian Handicap Home +0.25', 'handicap_side': 'home', 'handicap_line': .25,
                'value_market_group': 'asian_handicap', 'decision': 'SHORTLISTED'}
        c6_pick = {**base, 'market': 'Asian Handicap Away -0.25', 'handicap_side': 'away', 'handicap_line': -.25,
                   'value_market_group': 'asian_handicap', 'decision': 'SHORTLISTED'}
        decisions = pd.DataFrame([
            {**pick, 'research_eligibility_status': 'ELIGIBLE', 'research_no_loss_probability': .7,
             'research_no_loss_probability_c6': .6, 'research_no_loss_model': nll.VERSION},
            {**c6_pick, 'decision': 'NOT_SELECTED', 'research_eligibility_status': 'ELIGIBLE',
             'research_no_loss_probability': .3, 'research_no_loss_probability_c6': .5,
             'research_no_loss_model': nll.VERSION}])
        meta = {'git_commit_sha': sha, 'captured_at_utc': '2026-12-10T08:00:00+00:00',
                'generated_at_utc': '2026-12-10T07:55:00+00:00'}
        seen = []

        def replay(folder, summary, rule):
            seen.append((nll.active_block({nll.BLOCK: {'group': 'blend'}}), rule))
            return pd.DataFrame([c6_pick])

        def grade(rows, observations, records, clock):
            return pd.DataFrame([{**r, 'unit_profit': .8 if r['handicap_side'] == 'home' else -1.} for r in rows])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / 'performance' / 'snapshots' / sha[:16]
            folder.mkdir(parents=True)
            (folder / 'selection_summary.json').write_text(json.dumps({
                'generated_at_utc': meta['generated_at_utc'], 'value_rule': ps.RULE_NO_LOSS,
                'research_no_loss_model': {'version': nll.VERSION}}), encoding='utf-8')
            path = decision_history.write(decisions, root / 'raw' / decision_history.FOLDER, '20261210T075600000000Z')
            (folder / 'run_manifest.json').write_text(json.dumps({'sha256': {
                f'{decision_history.FOLDER}/{path.name}': 'x'}}), encoding='utf-8')
            other = ({'git_commit_sha': 'c' * 40, **{k: meta[k] for k in ('captured_at_utc', 'generated_at_utc')}},
                     [], [pick])  # a run without C6S2: never compared
            with patch('research_rule_review.replay', replay), patch.object(pet, 'grade', grade):
                out = review.review(root, [(meta, [], [pick]), other], [], [], pd.Timestamp('2026-12-13', tz='UTC'))
        self.assertEqual(seen, [(None, ps.RULE_NO_LOSS)])  # C6 replayed with every block ignored
        self.assertEqual(out['runs'], {'runs': 1})
        self.assertEqual(out['live']['picks'], 1)
        self.assertEqual(out['live']['no_loss_rate'], 1.)
        self.assertEqual(out['c6_replayed']['no_loss_rate'], 0.)
        self.assertEqual(out['eligible_bets']['bets'], 2)
        self.assertEqual(out['levels']['ah_plus']['bets'], 1)
        self.assertAlmostEqual(out['levels']['ah_plus']['level_c6s2_points'], -30.)
        self.assertAlmostEqual(out['levels']['ah_zero_minus']['level_c6_points'], 50.)
        self.assertGreater(out['log_loss_gain_c6_minus_c6s2']['estimate'], 0)
        self.assertTrue(out['status'].startswith('collecting'))


class ActivityTest(unittest.TestCase):
    def test_switch_state_and_release_logged_once(self):
        import model_activity as ma
        state = ma.switch_state(REPO / 'master_shortlist_config.json', REPO / 'research_config.json')
        self.assertEqual(state['research_no_loss_domestic'], 'C6S2')
        summary = {'research_no_loss_model': {'version': nll.VERSION, 'fixtures_by_group': {'blend': 5}}}
        first = ma.no_loss_model_release_event([], summary, NOW)
        self.assertEqual(first['key'], f'release:no_loss_model {nll.VERSION}')
        self.assertIsNone(ma.no_loss_model_release_event([first], summary, NOW))
        self.assertIsNone(ma.no_loss_model_release_event([], {}, NOW))

    def test_the_release_pr_logged_the_switch_and_the_release(self):
        import model_activity as ma
        log = ma.read(REPO / ma.LOG)
        release = ma.last(log, f'release:no_loss_model {nll.VERSION}')
        self.assertEqual(release['source'], ma.SOURCE_RELEASE)
        state = ma.switch_state(REPO / 'master_shortlist_config.json', REPO / 'research_config.json',
                                REPO / 'cagey_correction_config.json')
        self.assertIsNone(ma.switch_event(ma.last(log, 'switches')['data']['state_after'], state))
        summary = {'research_no_loss_model': {'version': nll.VERSION}}
        self.assertIsNone(ma.no_loss_model_release_event(log, summary, NOW))  # the first live run logs no second line


if __name__ == '__main__':
    unittest.main()
