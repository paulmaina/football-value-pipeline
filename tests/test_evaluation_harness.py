"""Evaluation harness: periods, bookmaker inputs, independence, pairing and the holdout lock."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

import evaluation_harness as eh
import pinned_runs
from slow import slow

REPO = Path(__file__).resolve().parents[1]
# The archived runs LiveReplayTest replays (5 Nov, 8 Nov, 29 Nov and 4 Dec 2026), pinned by snapshot id.
LIVE_REPLAY_RUNS = ('a00d5e530cc2e80e', 'd5829163b3fa9bf3', 'e4ba4c240bb7905a', 'fdfc2e17ef38103f')
CFG = json.loads((REPO / 'evaluation_harness_config.json').read_text(encoding='utf-8'))


def priced(**extra):
    row = {'PSH': 2.1, 'PSD': 3.4, 'PSA': 3.6, 'P>2.5': 1.95, 'P<2.5': 1.95, 'AHh': -0.25, 'PAHH': 1.95, 'PAHA': 1.97,
           'B365H': 2.05, 'B365D': 3.3, 'B365A': 3.5, 'B365>2.5': 1.9, 'B365<2.5': 1.9, 'B365AHH': 1.9, 'B365AHA': 1.95}
    return {**row, **extra}


class PeriodTest(unittest.TestCase):
    def test_periods_and_their_bookmaker(self):
        cases = [('2024-03-01', 'EPL', 'development', 'pinnacle'), ('2025-09-01', 'Eredivisie', 'validation', 'pinnacle'),
                 ('2026-01-15', 'SuperLig', 'validation', 'pinnacle'), ('2026-01-16', 'Eredivisie', 'holdout', 'bet365'),
                 ('2026-10-10', 'PrimeiraLiga', 'holdout', 'bet365'), ('2026-10-11', 'SuperLig', 'retrospective', 'bet365'),
                 ('2026-03-01', 'EPL', 'retrospective', 'bet365'), ('2026-10-20', 'LaLiga', 'retrospective', 'bet365')]
        for date, league, name, book in cases:
            self.assertEqual((eh.phase(date, league, CFG), eh.period_book(date, CFG)), (name, book), (date, league))

    def test_fold_windows_break_at_every_period_boundary(self):
        bounds = {b for w in eh.fold_windows(CFG, pd.Timestamp(CFG['end_exclusive'])) for b in w}
        self.assertTrue({pd.Timestamp(CFG[k]) for k in ('development_end', 'holdout_start', 'holdout_end_exclusive')} <= bounds)


class PricesTest(unittest.TestCase):
    def test_complete_prices_per_book(self):
        self.assertEqual(eh.book_prices(priced(), 'pinnacle')['hda'], (2.1, 3.4, 3.6))
        self.assertEqual(eh.book_prices(priced(), 'bet365')['ah'], (-0.25, 1.9, 1.95))

    def test_missing_or_invalid_prices_are_rejected(self):
        for bad in ({'PSH': np.nan}, {'PSH': 1.0}, {'AHh': -0.3}, {'PSH': 1.2}):
            self.assertIsNone(eh.book_prices(priced(**bad), 'pinnacle'), bad)

    def test_market_and_cagey_grids_are_normalised(self):
        import narrow_margin as nm
        prices = eh.book_prices(priced(), 'pinnacle')
        market = eh.market_matrix(prices)
        cagey = eh.cagey_matrix(market, prices, nm.production_model())
        self.assertAlmostEqual(float(market.sum()), 1, places=8)
        self.assertAlmostEqual(float(cagey.sum()), 1, places=8)
        goals = np.arange(market.shape[0])
        wide = np.abs(goals[:, None] - goals[None, :]) >= 2
        self.assertLess(cagey[wide].sum(), market[wide].sum())

    def test_synthetic_prices_add_the_margin(self):
        prices = eh.synthetic_prices([.5, .3, .2], .034)
        self.assertAlmostEqual(float((1 / prices).sum()), 1.034, places=9)
        with self.assertRaises(ValueError):
            eh.synthetic_prices([.5, 0., .5], .034)


class IndependenceTest(unittest.TestCase):
    """The research model must give identical probabilities whatever the odds say."""

    def test_research_model_ignores_every_odds_field(self):
        import historical_benchmark as hb
        from football_value_pipeline_v2_standalone import DixonColesModel
        data, _, _ = hb.load_history(REPO / '.football_cache', 'EPL',
                                     {**CFG, 'seasons': ['2223', '2324'], 'test_end_exclusive': '2024-07-01'})
        origin = pd.Timestamp('2024-03-01')
        train, row = data[data.Date < origin], data[data.Date >= origin].iloc[0]
        model = DixonColesModel(half_life_days=480., l2=.08, max_goals=10, shot_features=True).fit(train.copy(), as_of=origin)
        base, _, _ = eh.research_matrix(row, train, origin, model)
        odds = [c for c in row.index if any(c.startswith(p) for p in ('PS', 'P>', 'P<', 'PC', 'PAH', 'B365', 'Max', 'Avg', 'BW', 'IW', 'WH', 'VC', 'AH', '1X'))]
        self.assertTrue(odds)
        changed = row.copy()
        changed[odds] = 9.99
        again, _, _ = eh.research_matrix(changed, train, origin, model)
        np.testing.assert_array_equal(base, again)
        # C2 reads only C's goal rates (and earlier scores, for its fit): the same goal rates give the same grid.
        rates = [eh.research_context(r, train, origin, model)[0]['goal_rates'] for r in (row, changed)]
        self.assertEqual(rates[0], rates[1])
        params = {'rho': -.05, 'delta': .08}
        np.testing.assert_array_equal(eh.low_score_matrix(rates[0], params), eh.low_score_matrix(rates[1], params))
        # C5 likewise reads only C's goal rates (its fit: C's earlier forecasts and scores).
        import research_sharpen as rs
        sharp = {'slope': 1.2}
        np.testing.assert_array_equal(rs.sharpened_grid(rates[0], sharp), rs.sharpened_grid(rates[1], sharp))
        self.assertFalse(np.array_equal(rs.sharpened_grid(rates[0], sharp), base))
        # C6 likewise: C2's grid for these goal rates, sharpened (its fits: C's and C2's earlier forecasts).
        import research_low_score_sharpen as c6
        np.testing.assert_array_equal(c6.grid(rates[0], params, sharp), c6.grid(rates[1], params, sharp))
        self.assertFalse(np.array_equal(c6.grid(rates[0], params, sharp), eh.low_score_matrix(rates[0], params)))
        # The diagnostic baselines read no odds either: C0 is C's grid on the goal rates before the form term,
        # DC the fold model's own grid. The quote references are the market's and exist only with valid prices.
        import narrow_margin as nm
        from team_research import research_grid
        first, _, extra = eh.candidates(row, train, origin, model, CFG, nm.production_model())
        second, gaps, changed_extra = eh.candidates(changed, train, origin, model, CFG, nm.production_model())
        for name in eh.RESEARCH_BASELINES:
            np.testing.assert_array_equal(first[name], second[name])
        context, model_grid, _ = eh.research_context(row, train, origin, model)
        np.testing.assert_array_equal(first['C0'], eh.rb.matrix_value(research_grid(context['base_rates'])))
        np.testing.assert_array_equal(first['DC'], eh.rb.matrix_value(model_grid))
        np.testing.assert_array_equal(first['C'], base)
        self.assertFalse(np.array_equal(first['C0'], first['C']))
        self.assertFalse(np.array_equal(first['DC'], first['C0']))
        # C7 and C8 read C0's goal rates and the Elo difference from the training rows: no odds field moves
        # either, so the same calibration gives the same grid (their fits read these and earlier scores only).
        from elo_ratings import fit_history
        import research_rate_calibration as rrc
        elo = fit_history(train)
        inputs = [eh.candidates(r, train, origin, model, CFG, nm.production_model(), elo=elo)[2] for r in (row, changed)]
        self.assertEqual(inputs[0]['research_base_rates'], context['base_rates'])
        self.assertEqual(inputs[0]['elo_z'], rrc.elo_z(elo, row.HomeTeam, row.AwayTeam))
        self.assertTrue(np.isfinite(inputs[0]['elo_z']))
        for key in ('research_base_rates', 'elo_z'):
            self.assertEqual(inputs[0][key], inputs[1][key])
        self.assertIsNone(extra['elo_z'])  # no ratings given: no Elo difference
        fitted = {'a_home': .03, 'a_away': -.02, 'b': .9, 'c': .25}
        grids = [rrc.grid(i['research_base_rates'], fitted, params, i['elo_z']) for i in inputs]
        np.testing.assert_array_equal(*grids)
        self.assertFalse(np.array_equal(grids[0], first['C0']))
        np.testing.assert_array_equal(eh.rb.matrix_value(rrc.grid(context['base_rates'], rrc.NEUTRAL, {'rho': 0., 'delta': 0.})),
                                      first['C0'])
        self.assertEqual(set(extra['quote_references']), set(eh.QUOTE_REFERENCES))
        self.assertNotIn('quote_references', changed_extra)  # 9.99 everywhere is not a valid book
        self.assertNotIn('M', second)
        played = lambda team: int(((train.HomeTeam == team) | (train.AwayTeam == team)).sum())
        self.assertEqual(extra['fixture'], {'home_training_matches': played(row.HomeTeam),
                                            'away_training_matches': played(row.AwayTeam),
                                            'pinnacle_hda': [float(row[k]) for k in ('PSH', 'PSD', 'PSA')]})
        self.assertEqual({k: v for k, v in changed_extra['fixture'].items()},
                         {k: v for k, v in extra['fixture'].items() if k != 'pinnacle_hda'})


class QuoteReferenceTest(unittest.TestCase):
    def test_the_quote_is_de_vigged_proportionally_and_by_the_power_method(self):
        import market_implied as mi
        from football_value_pipeline_v2_standalone import devig
        prices = eh.book_prices(priced(PSH=1.25, PSD=6.5, PSA=13.), 'pinnacle')
        quotes = eh.quote_references(prices)
        self.assertEqual(tuple(quotes), eh.QUOTE_REFERENCES)
        self.assertEqual(quotes['QPROP'], list(mi.devig_three_way(1.25, 6.5, 13.)))
        self.assertEqual(quotes['QPOW'], devig([1.25, 6.5, 13.], 'power'))
        for probs in quotes.values():
            self.assertAlmostEqual(sum(probs), 1., places=9)
        # The power method takes more of the margin out of the long shot than the proportional method.
        self.assertLess(quotes['QPOW'][2], quotes['QPROP'][2])
        self.assertGreater(quotes['QPOW'][0], quotes['QPROP'][0])

    def test_a_quote_is_scored_on_1x2_like_a_grid(self):
        matrix = grid()
        h, a = np.indices(matrix.shape)
        probs = [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())]
        identity = {'fixture_key': 'k', 'league': 'EPL', 'week': 'w', 'phase': 'development'}
        for goals in ((2, 1), (1, 1), (0, 3)):
            mine = eh.score_1x2(identity, {'QPROP': probs}, *goals)
            theirs = [r for r in eh.rb.score_fixture(identity, {'QPROP': matrix}, *goals) if r['market'] == '1X2']
            self.assertEqual(len(mine), 1)
            self.assertEqual(set(mine[0]), set(theirs[0]))
            for key in ('log_loss', 'brier'):
                self.assertAlmostEqual(mine[0][key], theirs[0][key], places=12)
        scores = eh.fixture_scores(eh.score_1x2(identity, {'QPROP': probs, 'QPOW': probs}, 2, 1))
        self.assertEqual(set(scores.group), {'1X2'})


class PairedTest(unittest.TestCase):
    def test_positive_gain_means_the_candidate_is_better(self):
        scores = pd.DataFrame([
            {'fixture_key': f'f{i}', 'week': f'w{i % 4}', 'candidate': c, 'log_loss': v}
            for i in range(40) for c, v in (('C', 1.0), ('M', 0.9 + (i % 3) * .01))])
        result = eh.paired(scores, 'C', 'M')
        self.assertGreater(result['mean_gain'], 0)
        self.assertEqual((result['fixtures'], result['weeks']), (40, 4))
        self.assertTrue(result['clear_of_zero'])

    def test_unpaired_candidates_give_nothing(self):
        scores = pd.DataFrame([{'fixture_key': 'a', 'week': 'w', 'candidate': 'C', 'log_loss': 1.}])
        self.assertIsNone(eh.paired(scores, 'C', 'M'))


class HoldoutLockTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.ledger = self.dir / 'ledger.json'
        self.setup = {'sha256': 'a' * 64}

    def declaration(self, **extra):
        data = {'candidate': 'D', 'baseline': 'M', 'primary_metric': 'AH all',
                'draw_sensitive_lines': [-0.5, 0, 0.5], 'calibration_tolerance': CFG['calibration_tolerance']['name'],
                'declared_by': 'Paul', 'declared_at': '2026-11-10', **extra}
        path = self.dir / 'declaration.json'
        path.write_text(json.dumps(data), encoding='utf-8')
        return path

    def test_a_declaration_is_scored_once_per_candidate_and_a_setup_once_per_candidate(self):
        declared = eh.validate_declaration(self.declaration(), CFG, self.setup, self.ledger)
        eh.record_holdout(declared, self.setup, 'abc', 646, {'passes_holdout_gate': False}, self.ledger)
        # A second run of the candidate is refused, on the same setup or any other.
        for setup in (self.setup, {'sha256': 'b' * 64}):
            with self.assertRaisesRegex(ValueError, "already scored for candidate 'D'"):
                eh.validate_declaration(self.declaration(), CFG, setup, self.ledger)
        # Same frozen setup, another declared candidate: accepted since 17 Nov 2026 (Paul), and that candidate
        # is then locked in turn.
        other = eh.validate_declaration(self.declaration(candidate='C6', baseline='C'), CFG, self.setup, self.ledger)
        eh.record_holdout(other, self.setup, 'abc', 646, {'passes_holdout_gate': False}, self.ledger)
        with self.assertRaisesRegex(ValueError, "already scored for candidate 'C6'"):
            eh.validate_declaration(self.declaration(candidate='C6', baseline='C'), CFG, self.setup, self.ledger)
        # A ledger entry for the same candidate on the same setup is what the setup check itself refuses.
        self.ledger.write_text(json.dumps([{'candidate': 'C8', 'baseline': 'C6', 'setup_sha256': 'c' * 64}]),
                               encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'already scored for candidate'):
            eh.validate_declaration(self.declaration(candidate='C8', baseline='C6'), CFG, {'sha256': 'c' * 64}, self.ledger)
        eh.validate_declaration(self.declaration(candidate='C7', baseline='C6'), CFG, {'sha256': 'c' * 64}, self.ledger)

    def test_the_committed_declarations_can_both_be_scored_from_one_setup_once_each(self):
        """C8 against C6 and D_pow2 against D (Prompt 5). Both were scored once on 17 Nov 2026, from one setup: the
        real ledger refuses each again. On a copy without those two entries, in either order the second is accepted
        on the first one's setup, and neither can be scored twice. Nothing is scored here."""
        real = json.loads(eh.LEDGER.read_text(encoding='utf-8'))
        scored = {e['candidate']: e for e in real if e['candidate'] in ('C8', 'D_pow2')}
        self.assertEqual(set(scored), {'C8', 'D_pow2'})
        self.assertEqual(scored['C8']['setup_sha256'], scored['D_pow2']['setup_sha256'])
        for name in ('c8_holdout.json', 'cagey_dpow2_holdout.json'):
            with self.assertRaisesRegex(ValueError, 'already scored for candidate'):
                eh.validate_declaration(REPO / 'evaluation/declarations' / name, CFG,
                                        {'sha256': scored['C8']['setup_sha256']})
        entries = [e for e in real if e['candidate'] not in scored]
        paths = [REPO / 'evaluation/declarations' / name for name in ('c8_holdout.json', 'cagey_dpow2_holdout.json')
                 if (REPO / 'evaluation/declarations' / name).exists()]
        if len(paths) < 2:
            self.skipTest('both Prompt 5 declarations are needed')
        for order in (paths, paths[::-1]):
            self.ledger.write_text(json.dumps(entries), encoding='utf-8')
            for path in order:
                declared = eh.validate_declaration(path, CFG, self.setup, self.ledger)
                eh.record_holdout(declared, self.setup, 'abc', 640, {'passes_holdout_gate': False}, self.ledger)
            for path in order:
                with self.assertRaisesRegex(ValueError, 'already scored for candidate'):
                    eh.validate_declaration(path, CFG, {'sha256': 'f' * 64}, self.ledger)

    def test_the_declaration_must_match_registered_candidates_and_scoring(self):
        bad = [({'calibration_tolerance': None}, 'missing calibration_tolerance'),
               ({'candidate': 'research-v9'}, 'registered'), ({'candidate': 'M'}, 'registered'),
               ({'primary_metric': 'profit'}, 'Primary metric'), ({'draw_sensitive_lines': [0]}, 'Draw-sensitive'),
               ({'calibration_tolerance': 0.05}, 'must name the configured rule'),
               ({'calibration_tolerance': 'slopes-0.80-1.20'}, 'must name the configured rule')]
        for extra, message in bad:
            with self.assertRaisesRegex(ValueError, message):
                eh.validate_declaration(self.declaration(**extra), CFG, self.setup, self.ledger)

    def test_diagnostic_references_are_yardsticks_not_candidates(self):
        for extra in ({'candidate': 'C0'}, {'candidate': 'DC'}, {'candidate': 'QPROP'}, {'candidate': 'QPOW'},
                      {'baseline': 'QPROP'}, {'baseline': 'QPOW'}):
            with self.assertRaisesRegex(ValueError, 'Diagnostic references cannot be declared'):
                eh.validate_declaration(self.declaration(**extra), CFG, self.setup, self.ledger)
        for baseline in eh.RESEARCH_BASELINES:  # a later candidate may be judged against a research baseline
            declared = eh.validate_declaration(self.declaration(baseline=baseline), CFG, self.setup, self.ledger)
            self.assertEqual(declared['baseline'], baseline)
        self.assertTrue({*eh.RESEARCH_BASELINES, *eh.QUOTE_REFERENCES} <= set(eh.CANDIDATES))

    def test_a_valid_declaration_carries_the_configured_rule(self):
        declared = eh.validate_declaration(self.declaration(), CFG, self.setup, self.ledger)
        self.assertEqual(declared['calibration_rule'], CFG['calibration_tolerance'])

    def test_a_declaration_may_name_v3_and_carries_it(self):
        name = 'slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3'
        declared = eh.validate_declaration(self.declaration(calibration_tolerance=name), CFG, self.setup, self.ledger)
        self.assertEqual(declared['calibration_rule'], CFG['calibration_tolerance_rules']['rules'][name])
        with self.assertRaisesRegex(ValueError, 'must name the configured rule'):
            eh.validate_declaration(self.declaration(calibration_tolerance='description'), CFG, self.setup, self.ledger)

    def test_setup_fingerprint_changes_with_code_data_or_config(self):
        cfg = {**CFG, 'leagues': ['EPL'], 'seasons': ['2526']}
        first = eh.setup_fingerprint(cfg, REPO / '.football_cache')
        self.assertEqual(first, eh.setup_fingerprint(cfg, REPO / '.football_cache'))
        self.assertNotEqual(first['sha256'], eh.setup_fingerprint({**cfg, 'step_days': 7}, REPO / '.football_cache')['sha256'])
        self.assertIn('data/2526_E0.csv', first['parts'])
        self.assertIn('evaluation_harness.py', first['parts'])

    # The match results (football-data columns); everything else in a row is identity or a pre-match price.
    RESULTS = ('FTHG', 'FTAG', 'FTR', 'HTHG', 'HTAG', 'HTR', 'HS', 'AS', 'HST', 'AST', 'HF', 'AF', 'HC', 'AC',
               'HY', 'AY', 'HR', 'AR')

    def test_locked_runs_skip_the_holdout_and_holdout_runs_score_only_it(self):
        # Two fold windows across the holdout start (16 Jan 2026): Eredivisie 10-11 Jan is validation, 17-18 Jan
        # holdout; EPL 7-8 Jan is validation, 17-18 Jan retrospective. Three seasons are enough training.
        cfg = {**CFG, 'test_start': '2026-01-05', 'end_exclusive': '2026-01-19', 'seasons': ['2324', '2425', '2526']}
        cache = str(REPO / '.football_cache')
        load = eh.hb.load_history
        held = {}

        def without_holdout_results(cache_dir, league, load_cfg):
            """The cached history with every real holdout result blanked: no run below can score one."""
            data, sources, extra = load(cache_dir, league, load_cfg)
            locked = data.Date.map(lambda d: eh.phase(d, league, cfg) == 'holdout')
            data = data.copy()
            data.loc[locked, [c for c in self.RESULTS if c in data]] = np.nan
            held[league] = {'|'.join((league, d.date().isoformat(), h, a)) for d, h, a in
                            data.loc[locked & (data.Date >= cfg['test_start']) & (data.Date < cfg['end_exclusive']),
                                     ['Date', 'HomeTeam', 'AwayTeam']].itertuples(index=False)}
            return data, sources, extra

        scored = []

        def identities_only(identity, matrices, home_goals, away_goals):
            """Records which fixtures and candidates a holdout run computes, without scoring them."""
            scored.append((identity['fixture_key'], home_goals, away_goals))
            return [{**identity, 'candidate': c} for c in matrices]

        with mock.patch.object(eh.hb, 'load_history', without_holdout_results):
            locked, _, coverage, _, _, calib, research = eh.evaluate_league('Eredivisie', cache, cfg, False)
            self.assertEqual(len(held['Eredivisie']), 9)
            self.assertTrue(locked)
            self.assertEqual({r['phase'] for r in locked}, {'validation'})
            self.assertEqual({r['phase'] for r in calib}, {'validation'})
            self.assertFalse(held['Eredivisie'] & {r['fixture_key'] for r in locked})
            # C2's walk-forward fit learns only from what the locked run forecast: no holdout match.
            self.assertTrue(research)
            self.assertEqual({r['identity']['phase'] for r in research}, {'validation'})
            self.assertEqual(coverage['Eredivisie:locked_holdout'], len(held['Eredivisie']))
            # Diagnostic references are scored wherever C is: the research baselines on every market, the
            # quote references (Pinnacle period) on 1X2 only. C's calibration row carries the fixture context.
            by_candidate = {}
            for r in locked:
                by_candidate.setdefault(r['candidate'], set()).add(r['market'])
            self.assertEqual(by_candidate['C0'], by_candidate['C'])
            self.assertEqual(by_candidate['DC'], by_candidate['C'])
            self.assertEqual((by_candidate['QPROP'], by_candidate['QPOW']), ({'1X2'}, {'1X2'}))
            fixtures = [r for r in calib if 'fixture' in r]
            self.assertEqual({r['candidate'] for r in fixtures}, {'C'})
            self.assertEqual(len(fixtures), len({r['fixture_key'] for r in locked}))
            self.assertTrue(all(len(r['fixture']['pinnacle_hda']) == 3 for r in fixtures))
            quotes = [r for r in calib if r['candidate'] in eh.QUOTE_REFERENCES]
            self.assertTrue(quotes and all(abs(sum(r['probs']) - 1) < 1e-9 for r in quotes))
            self.assertEqual(coverage['Eredivisie:QPROP:available'], coverage['Eredivisie:M:available'])
            with mock.patch.object(eh.rb, 'score_fixture', identities_only):
                unlocked = eh.evaluate_league('Eredivisie', cache, cfg, True, keep={'D', 'M'})[0]
            holdout = [r for r in unlocked if r['phase'] == 'holdout']
            # Exactly the holdout fixtures are computed, for the declared candidate and baseline only ...
            self.assertEqual({r['fixture_key'] for r in holdout}, held['Eredivisie'])
            self.assertEqual({r['candidate'] for r in holdout}, {'D', 'M'})
            self.assertEqual({r['market_book'] for r in holdout}, {'bet365'})
            self.assertTrue({r['candidate'] for r in unlocked if r['phase'] != 'holdout'} <= {'MP', 'MB'})
            # ... and none of them with a real result: every holdout result reached the scorer blank.
            blank = [(h, a) for key, h, a in scored if key in held['Eredivisie']]
            self.assertEqual(len(blank), len(held['Eredivisie']))
            self.assertTrue(all(np.isnan(h) and np.isnan(a) for h, a in blank))
            # Big-league matches after 16 Jan were already scored elsewhere: retrospective, never holdout.
            retro = eh.evaluate_league('EPL', cache, cfg, False)[0]
            self.assertEqual(held['EPL'], set())
            self.assertIn('retrospective', {r['phase'] for r in retro})
            # No Pinnacle quote in the Bet365 period: the quote references stop, the research baselines go on.
            after = {r['candidate'] for r in retro if r['phase'] == 'retrospective'}
            self.assertFalse(after & set(eh.QUOTE_REFERENCES))
            self.assertTrue(set(eh.RESEARCH_BASELINES) <= after)
            self.assertTrue(set(eh.QUOTE_REFERENCES) <= {r['candidate'] for r in retro if r['phase'] == 'validation'})


class ReviewGuardTest(unittest.TestCase):
    def test_holdout_cannot_pass_below_the_sample_minimum(self):
        records, calib = [], []
        for i in range(30):
            for cand, loss in (('D', .6), ('M', .7)):
                records.append({'fixture_key': f'f{i}', 'league': 'Eredivisie', 'week': f'w{i % 2}',
                                'phase': 'holdout', 'candidate': cand, 'market': 'AH +0.00', 'log_loss': loss})
                calib.append({'phase': 'holdout', 'candidate': cand, 'probs': [.45, .25, .30], 'outcome': i % 3 == 0 and 0 or 2})
        declaration = {'candidate': 'D', 'baseline': 'M', 'primary_metric': 'AH all',
                       'draw_sensitive_lines': [-.5, 0, .5], 'calibration_rule': CFG['calibration_tolerance']}
        verdict = eh.holdout_verdict(records, calib, declaration, {})
        self.assertTrue(verdict['primary']['clear_of_zero'])
        self.assertFalse(verdict['sample_minimum_met'])
        self.assertFalse(verdict['passes_holdout_gate'])
        self.assertEqual(verdict['sample_minimum'], {'fixtures': 300, 'weeks': 6})

    def test_locked_runs_never_train_on_holdout_results(self):
        data = pd.DataFrame({'Date': pd.to_datetime(['2025-12-01', '2026-01-16', '2026-06-01', '2026-10-11'])})
        kept = eh.training_rows(data, 'Eredivisie', CFG, False)
        self.assertEqual(list(kept.Date.dt.date.astype(str)), ['2025-12-01', '2026-10-11'])
        self.assertEqual(len(eh.training_rows(data, 'Eredivisie', CFG, True)), 4)
        self.assertEqual(len(eh.training_rows(data, 'EPL', CFG, False)), 4)

    def test_live_replay_rejects_turkish_results_without_source_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            t1 = {'league_code': 'T1', 'source_status': 'FINISHED', 'match_id': 'x', 'source': 'football-data.co.uk',
                  'source_season_start': 2026, 'source_sha256': 'f' * 64, 'home_goals': 1, 'away_goals': 0}
            from unittest.mock import patch
            with patch('turkey_results.verified', return_value=True):
                coverage = {}
                from collections import Counter
                coverage = Counter()
                kept = eh.usable_results([t1], Path(tmp), coverage)
            self.assertEqual(kept, [])
            self.assertTrue(any(k.startswith('result_rejected') for k in coverage))


class SummaryTest(unittest.TestCase):
    def test_headline_uses_one_common_cohort(self):
        records = []
        for i in range(6):
            for cand in ('C', 'M', 'D', 'A') if i < 4 else ('C',):
                records.append({'fixture_key': f'f{i}', 'league': 'EPL', 'week': 'w', 'phase': 'validation',
                                'candidate': cand, 'market': '1X2', 'log_loss': 1. if cand == 'C' else .9})
        cohort = eh.common_cohort(eh.fixture_scores(records))
        row = next(r for r in cohort if r['group'] == '1X2')
        self.assertEqual(row['fixtures'], 4)
        self.assertAlmostEqual(row['C'], 1.)


KICKOFF = pd.Timestamp('2026-11-08T14:00:00Z')
FORECAST = pd.Timestamp('2026-11-08T12:20:00Z')
IN_WINDOW = '2026-11-08T12:14:35Z'


def ah(side, line, price, opposite, key='alternate_spreads', book='Pinnacle', stamp=IN_WINDOW):
    return {'bookmaker': book, 'side': side, 'line': line, 'price': price, 'opposite_price': opposite,
            'market_key': key, 'last_update_utc': stamp}


def frozen_row(**extra):
    quotes = [
        {'bookmaker': 'Pinnacle', 'market': 'h2h', 'market_key': 'h2h', 'last_update_utc': IN_WINDOW,
         'prices': {'home': 1.88, 'draw': 4.0, 'away': 4.11}},
        {'bookmaker': 'Pinnacle', 'market': 'double_chance', 'market_key': 'double_chance', 'last_update_utc': IN_WINDOW,
         'prices': {'home_draw': 1.27, 'draw_away': 2.03, 'home_away': 1.28}},
        {'bookmaker': 'Pinnacle', 'market': 'totals', 'market_key': 'totals', 'point': 2.5, 'last_update_utc': IN_WINDOW,
         'prices': {'over': 1.63, 'under': 2.39}},
        {'bookmaker': 'Bet365', 'market': 'double_chance', 'last_update_utc': IN_WINDOW,
         'prices': {'home_draw': 1.25, 'draw_away': 2.0}},
    ]
    offers = [ah('home', -0.5, 1.9, 2.0, 'spreads'), ah('away', 0.5, 2.0, 1.9, 'spreads'),
              ah('home', -0.5, 1.85, 2.05),  # alternate copy of the main line: dropped
              ah('home', 0.25, 1.33, 3.58), ah('home', 0.0, 1.45, 2.9, 'draw_no_bet'),
              ah('home', -1.0, 2.6, 1.5, book='1xBet'),
              ah('home', -1.5, 3.2, 1.35, stamp='2026-11-07T12:00:00Z'),  # older than 24h
              ah('home', -0.75, 2.2, 1.7, stamp='2026-11-08T12:30:00Z'),  # after the forecast
              ah('home', 1.0, 1.1, 7.0, stamp=None)]
    return {'price_edge_quotes': json.dumps(quotes), 'asian_handicap_offers': json.dumps(offers),
            'kickoff_utc': KICKOFF.isoformat(), 'league': 'EPL', **extra}


def grid():
    goals = np.arange(8)
    home, away = np.exp(-1.4) * 1.4 ** goals, np.exp(-1.1) * 1.1 ** goals
    matrix = np.outer(home / np.cumprod(np.r_[1, goals[1:]]), away / np.cumprod(np.r_[1, goals[1:]]))
    return matrix / matrix.sum()


class OfferScopeTest(unittest.TestCase):
    def test_only_pr135_pinnacle_markets_inside_24_hours(self):
        from collections import Counter
        coverage = Counter()
        offers = eh.scoped_offers(frozen_row(), KICKOFF, FORECAST, coverage)
        self.assertEqual(sorted(o['market'] for o in offers), [
            'Asian Handicap Away +0.50', 'Asian Handicap Home +0.25', 'Asian Handicap Home -0.50',
            'Away win', 'Double Chance 1X', 'Double Chance X2', 'Home win'])
        main = next(o for o in offers if o['market'] == 'Asian Handicap Home -0.50')
        self.assertEqual((main['source_market'], main['price']), ('spreads', 1.9))
        self.assertEqual(coverage['offer_out_of_scope:pinnacle draw_no_bet'], 1)
        self.assertEqual(coverage['offer_excluded:older than 24h before kickoff'], 1)
        self.assertEqual(coverage['offer_excluded:after forecast'], 1)
        self.assertEqual(coverage['offer_excluded:no timestamp'], 1)

    def test_window_is_measured_from_the_kickoff(self):
        early = frozen_row()
        self.assertEqual(eh.scoped_offers(early, KICKOFF + pd.Timedelta(hours=24), FORECAST), [])
        edge = eh.scoped_offers(early, pd.Timestamp(IN_WINDOW) + pd.Timedelta(hours=24), FORECAST)
        self.assertEqual(len(edge), 7)


class OfferScoreTest(unittest.TestCase):
    def setUp(self):
        self.matrix = grid()
        self.offers = eh.scoped_offers(frozen_row(), KICKOFF, FORECAST)
        self.ident = {'fixture_key': 'PL:1', 'league': 'EPL', 'week': '2026-W45', 'phase': 'live_replay'}

    def test_each_offer_is_scored_for_each_candidate(self):
        records = eh.score_offers(self.ident, {'M': self.matrix, 'C': self.matrix}, self.offers, 2, 1)
        self.assertEqual(len(records), 2 * len(self.offers))
        by = {r['market']: r for r in records if r['candidate'] == 'M'}
        h, a = np.indices(self.matrix.shape)
        p_home = self.matrix[h > a].sum()
        self.assertAlmostEqual(by['Home win']['log_loss'], -np.log(p_home))
        self.assertAlmostEqual(by['Away win']['log_loss'], -np.log(1 - self.matrix[h < a].sum()))
        self.assertAlmostEqual(by['Double Chance 1X']['log_loss'], -np.log(self.matrix[h >= a].sum()))
        self.assertAlmostEqual(by['Double Chance X2']['log_loss'], -np.log(1 - self.matrix[h <= a].sum()))
        # Home -0.50 wins outright at 2-1; the away side of the same pair loses outright.
        self.assertAlmostEqual(by['Asian Handicap Home -0.50']['log_loss'], -np.log(p_home))
        self.assertAlmostEqual(by['Asian Handicap Away +0.50']['log_loss'], -np.log(p_home))
        self.assertTrue(by['Asian Handicap Home -0.50']['draw_sensitive'])
        self.assertFalse(by['Asian Handicap Home +0.25']['draw_sensitive'])

    def test_quarter_line_settles_half(self):
        offer = [o for o in self.offers if o['market'] == 'Asian Handicap Home +0.25']
        record = eh.score_offers(self.ident, {'M': self.matrix}, offer, 1, 1)[0]
        h, a = np.indices(self.matrix.shape)
        self.assertAlmostEqual(record['log_loss'], -np.log(self.matrix[h == a].sum()))  # half win on a draw

    def test_each_match_counts_once_however_many_offers(self):
        records = []
        for i in range(10):
            ident = {**self.ident, 'fixture_key': f'PL:{i}', 'week': f'2026-W{40 + i % 3}'}
            offers = self.offers if i < 5 else self.offers[:2]
            records += eh.score_offers(ident, {'M': self.matrix, 'C': grid() ** 1.01 / (grid() ** 1.01).sum()},
                                       offers, i % 3, 1)
        scores = eh.match_scores(records)
        everything = scores.loc[scores.group == 'All offers']
        self.assertEqual(len(everything), 20)
        self.assertEqual(sorted(everything.offers.unique()), [2, 7])
        result = eh.paired(everything, 'C', 'M')
        self.assertEqual((result['fixtures'], result['weeks']), (10, 3))
        first = everything.query("fixture_key == 'PL:0' and candidate == 'M'").log_loss.item()
        self.assertAlmostEqual(first, np.mean([r['log_loss'] for r in records
                                               if r['fixture_key'] == 'PL:0' and r['candidate'] == 'M']))
        counts = eh.offer_counts(records)
        self.assertEqual((counts['matches'], counts['offers']), (10, 5 * 7 + 5 * 2))
        self.assertEqual(counts['per_market']['Home win'], {'matches': 10, 'offers': 10})
        self.assertEqual(counts['per_group']['Double chance'], {'matches': 5, 'offers': 10})
        calib = eh.offer_calibration(records)
        self.assertEqual(sum(b['n'] for b in calib if b['candidate'] == 'M'),
                         sum(1 for r in records if r['candidate'] == 'M' and 'won' in r))


class LiveReplayTest(unittest.TestCase):
    def replay(self, snapshots, result):
        from unittest.mock import patch
        import performance_tracking as pt
        import research_backtest as rb
        with patch.object(pt, 'snapshots', return_value=snapshots), \
                patch.object(pt, 'load_json', return_value=[result]), \
                patch.object(eh, 'usable_results', side_effect=lambda records, *a, **k: list(records)), \
                patch.object(pt, 'fixture_match', side_effect=lambda row, records: (result, 'GRADED')), \
                patch.object(rb, 'archived_candidates', return_value=({'A': grid()}, {})):
            return eh.live_replay(REPO / 'football_output_v2')

    def test_latest_pre_kickoff_forecast_stands_and_late_ones_are_not_graded(self):
        result = {'league_code': 'PL', 'match_id': 1, 'kickoff_utc': KICKOFF.isoformat(), 'home_goals': 2, 'away_goals': 1}
        meta = lambda when: {'generated_at_utc': when, 'captured_at_utc': when}
        older = frozen_row(price_edge_quotes='[]', asian_handicap_offers='[]')
        late = frozen_row()
        snapshots = [(meta('2026-11-08T09:00:00Z'), [older], []), (meta(FORECAST.isoformat()), [frozen_row()], []),
                     (meta('2026-11-08T13:50:00Z'), [late], [])]
        records, coverage = self.replay(snapshots, result)
        self.assertEqual(coverage['ungraded:FORECAST_NOT_BEFORE_VERIFIED_KICKOFF'], 1)
        self.assertEqual((coverage['verified_matches_graded'], coverage['matches_scored']), (1, 1))
        self.assertEqual(len(records), 7)  # the 12:20 forecast's in-scope offers, scored once each

    def test_window_uses_the_verified_kickoff(self):
        moved = (KICKOFF + pd.Timedelta(hours=30)).isoformat()
        result = {'league_code': 'PL', 'match_id': 1, 'kickoff_utc': moved, 'home_goals': 0, 'away_goals': 0}
        meta = {'generated_at_utc': FORECAST.isoformat(), 'captured_at_utc': FORECAST.isoformat()}
        records, coverage = self.replay([(meta, [frozen_row()], [])], result)
        self.assertEqual(records, [])
        self.assertEqual(coverage['no_in_scope_offer'], 1)

    @slow
    def test_repository_replay_scores_only_scoped_offers_once_per_match(self):
        # Pinned archived runs (tests/pinned_runs.py), not every committed snapshot: the replay grew with every run.
        # 5 Nov, 8 Nov, 29 Nov and 4 Dec 2026: 72 graded matches, every candidate and market group.
        from unittest.mock import patch
        import performance_tracking as pt
        folders = pinned_runs.snapshots(*LIVE_REPLAY_RUNS)
        pinned = sorted((pt.load_snapshot(folder) for folder in folders),
                        key=lambda s: (pt.utc(s[0]['captured_at_utc']), pt.utc(s[0]['generated_at_utc'])))
        with patch.object(pt, 'snapshots', return_value=pinned):
            records, coverage = eh.live_replay(REPO / 'football_output_v2')
        self.assertGreaterEqual(coverage['matches_scored'], 50)
        frame = pd.DataFrame(records)
        self.assertEqual(frame.fixture_key.nunique(), coverage['matches_scored'])
        self.assertLessEqual(coverage['matches_scored'], coverage['verified_matches_graded'])
        self.assertEqual(int(frame.groupby(['fixture_key', 'candidate', 'market']).size().max()), 1)
        self.assertTrue(set(frame.market_group) <= {'Asian handicap', 'Win', 'Double chance'})
        binary = set(frame.loc[frame.market_group != 'Asian handicap', 'market'])
        self.assertTrue(binary <= set(eh.BINARY_MARKETS))
        self.assertTrue(frame.loc[frame.market_group == 'Asian handicap', 'market'].str.match(
            r'^Asian Handicap (Home|Away) [+-]\d\.\d\d$').all())
        self.assertIn('D', set(frame.candidate))
        self.assertEqual(set(frame.market_group), {'Asian handicap', 'Win', 'Double chance'})


if __name__ == '__main__':
    unittest.main()


class CalibrationToleranceTest(unittest.TestCase):
    """The rule decided on 11 Nov 2026 lives in the config; the harness applies exactly that."""
    RULE = CFG['calibration_tolerance']

    def test_the_configured_rule_is_the_one_decided(self):
        self.assertEqual((self.RULE['slope_min'], self.RULE['slope_max']), (.9, 1.1))
        self.assertEqual(self.RULE['slope_outcomes'], ['home', 'away'])
        self.assertEqual((self.RULE['band_width'], self.RULE['band_min_matches'], self.RULE['band_max_deviation']),
                         (.1, 30, .05))
        self.assertEqual(self.RULE['band_alpha'], .05)
        self.assertTrue(self.RULE['name'].endswith('-v2'))
        self.assertEqual(self.RULE['replaces']['name'], 'slopes-0.90-1.10-bands-30-5pp-v1')

    def test_the_band_threshold_is_bonferroni_over_the_bands_checked(self):
        self.assertAlmostEqual(eh.band_z_threshold(.05, 1), 1.95996, places=4)
        self.assertAlmostEqual(eh.band_z_threshold(.05, 20), 3.0233, places=3)

    @staticmethod
    def band_rows(n, forecast, observed, base=20000):
        """Calibrated rows plus `n` forecasts of home `forecast` (in the 0.0-0.1 band) that win `observed` of the time."""
        rows = CalibrationToleranceTest.forecasts(base)
        wins = int(round(n * observed))
        rows.extend({'probs': [forecast, .25, .75 - forecast], 'outcome': 0 if i < wins else 2} for i in range(n))
        return rows

    def test_v2_a_large_gap_on_few_matches_is_noise(self):
        # 113 matches forecast 7.1%, 13.3% observed (C6, development): 6.2 points, z about 2.6 < 3.
        rows = self.band_rows(113, .071, .133)
        check = eh.calibration_check(rows, self.RULE)
        self.assertTrue(check['bands_pass'], check['failing_bands'])
        v1 = eh.calibration_check(rows, {k: v for k, v in self.RULE.items() if k != 'band_alpha'})
        self.assertIsNone(v1['band_z_threshold'])
        band = next(b for b in v1['failing_bands'] if (b['outcome'], b['band_lower']) == ('home', 0.))
        self.assertGreater(band['observed_minus_forecast'], .05)
        self.assertLess(band['z'], check['band_z_threshold'])

    def test_v2_a_large_clear_gap_fails_and_a_small_clear_gap_passes(self):
        big = eh.calibration_check(self.band_rows(600, .071, .171), self.RULE)
        self.assertIn(('home', 0.), [(b['outcome'], b['band_lower']) for b in big['failing_bands']])
        small = eh.calibration_check(self.band_rows(5000, .071, .111), self.RULE)  # 4 points, z far above 3
        self.assertNotIn(('home', 0.), [(b['outcome'], b['band_lower']) for b in small['failing_bands']])

    @staticmethod
    def forecasts(n, flatten=1., seed=5):
        """Outcomes drawn from true 1X2 probabilities; the forecasts shrink the home/away logit by `flatten`."""
        rng, rows = np.random.default_rng(seed), []
        for _ in range(n):
            share, draw = rng.uniform(.15, .85), rng.uniform(.2, .3)
            true = np.array([(1 - draw) * share, draw, (1 - draw) * (1 - share)])
            z = np.log(share / (1 - share)) * flatten
            shown = 1 / (1 + np.exp(-z))
            rows.append({'probs': [(1 - draw) * shown, draw, (1 - draw) * (1 - shown)],
                         'outcome': int(rng.choice(3, p=true))})
        return rows

    def test_calibrated_forecasts_pass_and_flat_ones_fail(self):
        good = eh.calibration_check(self.forecasts(20000), self.RULE)
        self.assertTrue(good['passes'], good)
        self.assertAlmostEqual(good['slopes']['home'], 1., delta=.06)
        flat = eh.calibration_check(self.forecasts(20000, flatten=.75), self.RULE)
        self.assertFalse(flat['slopes_pass'])
        self.assertGreater(flat['slopes']['home'], 1.1)
        self.assertFalse(flat['passes'])

    def test_one_band_off_by_more_than_five_points_fails(self):
        rows = self.forecasts(20000)
        band = [r for r in rows if .5 <= r['probs'][0] < .6]
        self.assertGreater(len(band), 30)
        for r in band[:int(len(band) * .12)]:
            r['outcome'] = 0 if r['outcome'] else r['outcome']  # more home wins in one band only
        check = eh.calibration_check(rows, self.RULE)
        self.assertFalse(check['bands_pass'])
        self.assertIn(('home', .5), [(b['outcome'], b['band_lower']) for b in check['failing_bands']])

    def test_bands_below_the_minimum_are_ignored_and_no_forecasts_fail(self):
        rows = self.forecasts(20000)
        rows.extend({'probs': [.95, .03, .02], 'outcome': 2} for _ in range(29))  # 29 losing forecasts at 0.9+
        check = eh.calibration_check(rows, self.RULE)
        self.assertNotIn(('home', .9), [(b['outcome'], b['band_lower']) for b in check['failing_bands']])
        self.assertFalse(eh.calibration_check([], self.RULE)['passes'])

    V3 = CFG['calibration_tolerance_rules']['rules']['slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3']

    @classmethod
    def keyed(cls, n, flatten=1.):
        return [{**r, 'fixture_key': f'f{i}'} for i, r in enumerate(cls.forecasts(n, flatten))]

    def test_v3_is_configured_beside_v2_with_the_same_bands(self):
        self.assertTrue(self.RULE['name'].endswith('-v2'))  # v2 stays the configured rule (C6's record)
        self.assertEqual(self.V3['decided'], '2026-11-12')
        self.assertTrue(self.V3['slope_relative_to_baseline'])
        for key in ('slope_outcomes', 'slope_min', 'slope_max', 'band_width', 'band_min_matches',
                    'band_max_deviation', 'band_alpha'):
            self.assertEqual(self.V3[key], self.RULE[key], key)
        # The 1X2 rules; cagey-events-v1 (tests/test_cagey_events_rule.py) judges the cagey tier's events.
        self.assertEqual({n for n, r in eh.calibration_rules(CFG).items() if eh.is_1x2_rule(r)},
                         {self.RULE['name'], self.V3['name']})

    def test_v3_a_slope_outside_the_band_passes_when_closer_to_one_than_the_baseline(self):
        candidate, baseline = self.keyed(20000, flatten=.87), self.keyed(20000, flatten=.75)
        v2 = eh.calibration_check(candidate, self.RULE)
        self.assertFalse(v2['slopes_pass'])
        self.assertGreater(v2['slopes']['home'], 1.1)
        v3 = eh.calibration_check(candidate, self.V3, baseline)
        self.assertTrue(v3['passes'], v3['relative_slopes'])
        self.assertEqual(v3['relative_slopes']['fixtures_compared'], 20000)
        self.assertFalse(any(v3['relative_slopes']['in_band'].values()))
        self.assertTrue(all(v3['relative_slopes']['closer_to_one_than_baseline'].values()))
        # The other way round, and against itself (not strictly closer), it fails.
        self.assertFalse(eh.calibration_check(baseline, self.V3, candidate)['slopes_pass'])
        self.assertFalse(eh.calibration_check(candidate, self.V3, candidate)['slopes_pass'])
        # In the band it passes whatever the baseline, as under v2.
        good = self.keyed(20000)
        self.assertTrue(eh.calibration_check(good, self.V3, good)['passes'])
        with self.assertRaisesRegex(ValueError, 'baseline_rows'):
            eh.calibration_check(candidate, self.V3)

    def test_v3_compares_slopes_on_the_fixtures_both_forecast_and_keeps_the_v2_bands(self):
        candidate, baseline = self.keyed(20000, flatten=.87), self.keyed(20000, flatten=.75)
        v3 = eh.calibration_check(candidate, self.V3, baseline[:10000])
        self.assertEqual(v3['relative_slopes']['fixtures_compared'], 10000)
        banded = [{**r, 'fixture_key': f'b{i}'} for i, r in enumerate(self.band_rows(600, .071, .171))]
        failing = eh.calibration_check(banded, self.V3, banded)
        self.assertEqual(failing['failing_bands'], eh.calibration_check(banded, self.RULE)['failing_bands'])
        self.assertFalse(failing['passes'])

    def test_the_v3_verdict_uses_the_declared_baselines_holdout_forecasts(self):
        calib = ([{**r, 'phase': 'holdout', 'candidate': 'CE3n'} for r in self.keyed(20000, flatten=.87)]
                 + [{**r, 'phase': 'holdout', 'candidate': 'CE'} for r in self.keyed(20000, flatten=.75)]
                 + [{**r, 'phase': 'development', 'candidate': 'CE'} for r in self.keyed(20000, flatten=.95)])
        declaration = {'candidate': 'CE3n', 'baseline': 'CE', 'primary_metric': 'AH all',
                       'draw_sensitive_lines': [-.5, 0, .5], 'calibration_rule': self.V3}
        verdict = eh.holdout_verdict([], calib, declaration, {})
        self.assertTrue(verdict['calibration']['passes'])
        self.assertEqual(verdict['calibration']['relative_slopes']['fixtures_compared'], 20000)
        self.assertIsNone(verdict['versus_market'])  # results only: no market reference
        self.assertFalse(verdict['passes_holdout_gate'])  # no scores, so no primary metric

    def test_the_verdict_applies_the_rule(self):
        calib = [{**r, 'phase': 'holdout', 'candidate': 'D'} for r in self.forecasts(20000, flatten=.75)]
        verdict = eh.holdout_verdict([], calib, {'candidate': 'D', 'baseline': 'M', 'primary_metric': 'AH all',
                                                 'draw_sensitive_lines': [-.5, 0, .5],
                                                 'calibration_rule': self.RULE}, {})
        self.assertFalse(verdict['calibration']['passes'])
        self.assertFalse(verdict['passes_holdout_gate'])
