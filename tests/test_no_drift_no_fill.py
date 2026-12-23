"""No price-drift skip and no fill below 0.75 (Paul, 22 Dec 2026; docs/plan.md Decisions, "No price-drift skip, no fill
below 0.75"): the master no longer skips a nomination whose price moved against the bet and fills no place below 0.75
market no-loss; Lucky_Picks (lucky-picks-v13) draws exactly as lucky-picks-v10 without its price-drift check. Each has its
own off switch, archived runs replay under the rules they recorded, a locked set keeps its picks, and every pick's price
move stays recorded and is graded in the weekly report.

Fixtures and pinned archived runs only: no test reads the latest live run."""
from __future__ import annotations

import copy
import io
import json
import re
import sys
import tempfile
import unittest
import warnings
from pathlib import Path

import pandas as pd

import lucky_picks as lp
import lucky_sets as ls
import master_heads_up as hu
import master_reconciliation as mr
import master_shortlist as ms
import model_activity as ma
import pinned_runs
import price_drift_review as pdr
from slow import slow
from test_safety_changes import CLOCK, SEED, inputs, lucky_offer, offer

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))

V10, V13 = 'lucky-picks-v10', 'lucky-picks-v13'
MOVES = (mr.PRICE_MOVE_COLUMN, 'heads_up_price_move_points')
VERSION = ms.VERSION_AH_LIVE
# Archived runs by the rules they recorded: (snapshot id, price-drift limit, Lucky rule).
RUNS = (('9fbbf5c5180ee5d9', None, 'lucky-picks-v8'), ('b06b576ddc20e224', 1.0, 'lucky-picks-v9'),
        ('f78e301b97328f24', 0.5, 'lucky-picks-v12'), ('aba37527434544d2', 0.5, 'lucky-picks-v10'))


def master_of(count=15, seed=0):
    """A master of `count` ranked picks with every kind of pick Lucky's draw tells apart: both sides and line groups, all
    three tiers, both-agree picks, picks below the safe score, Heads-up facts, prices in and out of the window, and
    prices that moved every way (or have no recorded move)."""
    rows = []
    for i in range(count):
        n = i * 7 + seed * 13
        rows.append({**lucky_offer(i, 0.72 + (n % 17) / 100, rank=i + 1, side=('Home', 'Away')[n % 2],
                                   line=(1.0, -0.25, 0.25, 0.0)[n % 4], move=(None, -2.4, -1.0, -0.6, 0.8)[n % 5],
                                   both_agree=n % 3 == 0),
                     'offered_decimal_odds': (1.25, 1.4, 1.5, 1.55)[n % 11 % 4],
                     'in_cagey_tier': n % 5 != 1, 'in_value_shortlist': n % 5 == 1,
                     'research_no_loss_probability': (0.6, 0.8)[n % 7 % 2],
                     'heads_up_for': (None, 'xi_value', 'referee', 'xi_value; referee', 'travel')[n % 19 % 5],
                     'new_master_version': VERSION})
    return pd.DataFrame(rows)


def without_moves(master):
    """The same master with no recorded price move: v10's price-drift check has nothing to read."""
    return master.assign(**{c: None for c in MOVES if c in master.columns})


def drawn(master, rule, seed=SEED, version=VERSION, clock=CLOCK):
    return lp.draw(master, clock, lp.load_config(), version=version, rule=rule, run_seed=seed)


class OnlyTheDriftCheckTest(unittest.TestCase):
    """Paul, 22 Dec 2026: "Lucky's draw stays exactly as in lucky-picks-v10 ... The drift check must be the only
    difference."""

    NOT_THE_DRAW = ['lucky_version', 'lucky_price_move_points', *MOVES]  # the rule's name and the moves shown

    def same_draw(self, got, want, message=None):
        columns = [c for c in want.columns if c not in self.NOT_THE_DRAW]
        self.assertEqual([c for c in got.columns if c not in self.NOT_THE_DRAW], columns, message)
        pd.testing.assert_frame_equal(got[columns].reset_index(drop=True), want[columns].reset_index(drop=True),
                                      check_dtype=False)

    def test_the_two_rules_have_the_same_settings_but_for_the_limit(self):
        config = lp.load_config()
        v10, v13 = (copy.deepcopy(lp.tiered_config(config, rule)) for rule in (V10, V13))
        self.assertEqual((v10['tiers'][lp.SAFETY].pop(lp.DRIFT), v13['tiers'][lp.SAFETY].pop(lp.DRIFT)), (1.0, None))
        for rule, name in ((v10, V10), (v13, V13)):
            self.assertEqual(rule['tiers'].pop('version'), name)
            rule['tiers'].pop('status')  # the text shown beside the list
        self.assertEqual(v10, v13)
        for part in (lp.CONFIRMED, lp.TIERED):  # nothing of lucky-picks-v11 or v12
            self.assertNotIn(part, v13['tiers'])

    def test_a_draw_is_v10s_draw_with_the_check_blinded(self):
        dropped = 0
        for seed in range(40):
            master = master_of(seed=seed)
            run_seed = f'{seed:064x}'
            now, was = drawn(master, V13, run_seed), drawn(without_moves(master), V10, run_seed)
            self.assertGreater(len(now), 0)
            self.same_draw(now, was, f'seed {seed}')
            dropped += lp.drift_skipped(master, lp.tiered_config(lp.load_config(), V10)['tiers'])
        self.assertGreater(dropped, 40)  # the check would have left picks out of these masters

    def test_where_no_pick_drifted_a_point_the_draw_is_v10s_exactly(self):
        for seed in range(20):
            master = master_of(seed=seed)
            master[mr.PRICE_MOVE_COLUMN] = pd.to_numeric(master[mr.PRICE_MOVE_COLUMN]).clip(lower=-0.99)
            now, was = drawn(master, V13), drawn(master, V10)
            pd.testing.assert_frame_equal(now.drop(columns='lucky_version'), was.drop(columns='lucky_version'))
            self.assertEqual((set(now.lucky_version), set(was.lucky_version)), ({V13}, {V10}))

    def test_a_drifted_pick_is_drawn_and_keeps_its_move(self):
        rows = [{**lucky_offer(i, 0.9, rank=i + 1, move=-3.0 if i == 0 else 0.0), 'offered_decimal_odds': 1.4}
                for i in range(5)]
        now, was = drawn(pd.DataFrame(rows), V13), drawn(pd.DataFrame(rows), V10)
        self.assertEqual((len(now), len(was)), (5, 4))
        self.assertAlmostEqual(float(now.set_index('home_team').lucky_price_move_points['Home 0']), -3.0)
        config = lp.load_config()
        self.assertNotIn('skipped_price_drift', lp.tier_summary(now, pd.DataFrame(rows), lp.tiered_config(config, V13)))
        self.assertEqual(lp.tier_summary(was, pd.DataFrame(rows), lp.tiered_config(config, V10))['skipped_price_drift'],
                         1)

    def test_the_same_on_archived_runs(self):
        for name, _, _ in RUNS:
            folder = pinned_runs.snapshot(name, ms.FILE)
            master = pd.read_csv(folder / ms.FILE, low_memory=False)
            for seed in (SEED, 'a' * 64, '7' * 64):
                now = drawn(master, V13, seed)
                self.assertGreater(len(now), 0, name)
                self.same_draw(now, drawn(without_moves(master), V10, seed), name)

    def test_live_with_its_own_switch(self):
        config = lp.load_config()
        self.assertEqual(config['live'], V13)
        self.assertEqual(lp.tiered_versions(config)[-1], V13)
        self.assertEqual(ls.set_version(config), V13)
        self.assertTrue(lp.in_sets(V13, config))
        self.assertEqual(lp.live_rule(CLOCK, {**config, 'live': V10}, VERSION), V10)  # the rollback
        for version in (V10, None, ''):  # its version is its own
            bad = copy.deepcopy(config)
            bad['tiers']['no_drift_check']['version'] = version
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'lucky_picks_config.json'
                path.write_text(json.dumps(bad), encoding='utf-8')
                with self.assertRaises(ValueError):
                    lp.load_config(path)


class LockedSetTest(unittest.TestCase):
    """A locked Lucky set keeps its picks and its rule through the switch; an open one is drawn again."""
    RUN1, RUN2, LATE, NEXT = ('2026-12-19T06:00:00+00:00', '2026-12-19T09:30:00+00:00', '2026-12-19T12:30:00+00:00',
                              '2026-12-19T23:16:00+00:00')

    def setUp(self):
        self.live = lp.load_config()
        self.before = {**self.live, 'live': V10}
        rows = [{**lucky_offer(i, 0.80 + i / 100, rank=i + 1, move=-1.5 if i in (1, 4) else 0.2),
                 'offered_decimal_odds': 1.4, 'new_master_version': VERSION,
                 'kickoff_utc': f'2026-12-19T{12 + i:02d}:00:00+00:00'} for i in range(8)]
        self.master = pd.DataFrame(rows)
        self.listed = self.master[['league', 'home_team', 'away_team', 'kickoff_utc']]

    def advance(self, clock, config, previous=None):
        return ls.advance(self.master, clock, config, previous, self.master, self.listed)

    @staticmethod
    def bets(record):
        return [(r['home_team'], r['market'], r['lucky_bet'], r['lucky_draw_order']) for r in record['picks']]

    def test_a_locked_set_keeps_its_picks_and_its_rule(self):
        first = self.advance(self.RUN1, self.before)
        self.assertEqual((first['version'], first['status'], len(first['picks'])), (V10, 'open', 6))
        locked = self.advance(self.LATE, self.live, first)  # the first run after the switch is inside the lock
        self.assertEqual((locked['version'], locked['status']), (V10, 'locked'))
        self.assertEqual(self.bets(locked), self.bets(first))
        self.assertEqual({r['lucky_version'] for r in locked['picks']}, {V10})
        self.assertEqual(ls.check(locked, self.master, self.live), [])
        again = self.advance('2026-12-19T15:00:00+00:00', self.live, locked)
        self.assertEqual((again['version'], self.bets(again)), (V10, self.bets(first)))

    def test_an_open_set_is_drawn_again_under_the_new_rule_with_its_own_seed(self):
        first = self.advance(self.RUN1, self.before)
        now = self.advance(self.RUN2, self.live, first)
        self.assertEqual((now['version'], now['status'], len(now['picks'])), (V13, 'open', 8))
        self.assertEqual((now['set']['start_utc'], now['set']['seed']), (first['set']['start_utc'], first['set']['seed']))
        self.assertLessEqual({'Home 1', 'Home 4'}, {r['home_team'] for r in now['picks']})
        self.assertEqual(ls.check(now, self.master, self.live), [])

    def test_a_set_starting_after_the_switch_is_v13(self):
        self.assertEqual(self.advance(self.RUN1, self.live)['version'], V13)


def viewed(match, chance, line=1.0):
    """A nominated offer in the group its market no-loss puts it in: at least 0.75 is step 1's own bar."""
    return offer(match, chance, line=line, group='included' if chance is not None and chance >= 0.75 else 'left_out')


class FillFloorTest(unittest.TestCase):
    ROWS = [viewed('a', 0.90), viewed('b', 0.75), viewed('c', 0.7499), viewed('d', 0.60), viewed('e', 0.45),
            viewed('f', None), viewed('b', 0.70, line=0.75)]

    @staticmethod
    def selected(rows, **k):
        return mr.select([dict(r) for r in rows], 15, **k)

    def test_no_place_is_filled_below_it_and_a_short_list_stays_short(self):
        out = self.selected(self.ROWS, fill_floor=0.75)
        picks = {r['_match']: r['new_master_tier'] for r in out if r['new_master_decision'] == 'SHORTLISTED'}
        self.assertEqual(picks, {'a': 'safe', 'b': 'safe'})
        before = {r['_match'] for r in self.selected(self.ROWS) if r['new_master_decision'] == 'SHORTLISTED'}
        self.assertEqual(before, {'a', 'b', 'c', 'd', 'e'})

    def test_at_step_ones_own_bar_it_is_the_selection_without_any_fill(self):
        decided = lambda rows: [(r['_match'], r['market'], r['new_master_rank'], r['new_master_decision'],
                                 r['new_master_tier']) for r in rows]
        self.assertEqual(decided(self.selected(self.ROWS, fill_floor=0.75)), decided(self.selected(self.ROWS, fill=False)))

    def test_a_full_list_is_the_same_with_and_without_it(self):
        rows = [viewed(f'm{i}', 0.76 + i / 100) for i in range(18)] + [viewed('low', 0.6)]
        now, was = self.selected(rows, fill_floor=0.75), self.selected(rows)
        ranks = lambda out: {r['_match']: r['new_master_rank'] for r in out if r['new_master_decision'] == 'SHORTLISTED'}
        self.assertEqual(ranks(now), ranks(was))
        self.assertEqual(len(ranks(now)), 15)

    def test_none_is_exactly_the_old_selection(self):
        self.assertEqual(self.selected(self.ROWS, fill_floor=None), self.selected(self.ROWS))

    def test_the_summary_section_counts_the_matches_kept_off(self):
        frame = pd.DataFrame(self.selected(self.ROWS, fill_floor=0.75))
        info = mr.fill_floor_summary(frame, 0.75)
        self.assertEqual((info['version'], info['min_market_no_loss']), (mr.FILL_FLOOR_VERSION, 0.75))
        self.assertEqual(mr.matches_below_the_floor(frame), 3)  # c, d and e; f has no market view, b has a pick
        self.assertIn(3, info.values())
        self.assertEqual(mr.matches_below_the_floor(frame.iloc[:0]), 0)

    def test_the_live_switch_and_its_checks(self):
        self.assertEqual(ms.fill_floor(), 0.75)
        block = ms.load_config()['fill_floor']
        self.assertIn('Paul, 22 Dec 2026', block['decided'])
        self.assertIn('null', block['note'])
        self.assertIsNone(ms.fill_floor({'fill_floor': {'min_market_no_loss': None}}))
        self.assertIsNone(ms.fill_floor({}))
        for bad in ({}, {'min_market_no_loss': 0}, {'min_market_no_loss': 75}, {'min_market_no_loss': '0.75'},
                    {'min_market_no_loss': True}):
            with self.assertRaises(ValueError):
                ms.fill_floor({'fill_floor': bad})
        with self.assertRaises(ValueError):
            ms.fill_floor({'fill_floor': 0.75})

    def test_runs_record_it_and_earlier_runs_none(self):
        self.assertEqual(ms.recorded_fill_floor({'fill_floor': {'min_market_no_loss': 0.75}}), 0.75)
        self.assertIsNone(ms.recorded_fill_floor({'version': VERSION}))
        self.assertIsNone(ms.recorded_fill_floor(None))
        self.assertEqual(ms.live_fill_floor(), 0.75)
        with ms.fill_floor_scope(None):
            self.assertIsNone(ms.live_fill_floor())
        self.assertEqual(ms.live_fill_floor(), 0.75)
        self.assertEqual(ms.live_columns(research_fill=True, home_preference=True, research_gap=True, fill_floor=True)[-2:],
                         [mr.RESEARCH_GAP_COLUMN, mr.FILL_FLOOR_COLUMN])

    def test_the_two_switches_are_independent(self):
        config = ms.load_config()
        drift_back = {**config, 'price_drift': {**config['price_drift'], 'max_points_against': 0.5}}
        fill_back = {**config, 'fill_floor': {**config['fill_floor'], 'min_market_no_loss': None}}
        self.assertEqual((ms.price_drift_limit(drift_back), ms.fill_floor(drift_back)), (0.5, 0.75))
        self.assertEqual((ms.price_drift_limit(fill_back), ms.fill_floor(fill_back)), (None, None))
        self.assertEqual(lp.load_config()['live'], V13)  # Lucky's switch is in its own config


@slow
class ArchivedRunsTest(unittest.TestCase):
    """Archived runs replay under the rules they recorded, whatever is live, and the same run under today's rules still
    records every pick's price move."""

    @staticmethod
    def replay(folder, summary, **changed):
        import decision_history
        from price_edge_shortlist import recorded_totals_fallback, totals_fallback_scope
        from research_fill_release_check import HISTORY
        info = summary['master_shortlist']
        path = decision_history.recorded_for_run(HISTORY, folder / 'run_manifest.json', summary['generated_at_utc'])
        if path is None:
            pinned_runs.missing(f'{folder.name}: its recorded decision rows are not in this checkout')
        rules = {'ah_only': ms.recorded_ah_only(info), 'research_fill': ms.recorded_research_fill(info),
                 'home': ms.recorded_home_preference(info), 'price_drift': ms.recorded_price_drift(info),
                 'research_gap': ms.recorded_research_gap(info), 'odds_window': ms.recorded_odds_window(info),
                 'fill_floor': ms.recorded_fill_floor(info), **changed}
        with warnings.catch_warnings(), totals_fallback_scope(recorded_totals_fallback(summary)):
            warnings.simplefilter('ignore')
            frame, built = ms.previous_live(
                pd.read_csv(path, low_memory=False), summary['generated_at_utc'],
                pd.read_csv(folder / 'predictions.csv', low_memory=False), summary.get('cagey_model_version'),
                ms.cagey_settings(summary), hu.recorded(summary), ms.recorded_ratio(info), **rules)
        return frame, json.loads(json.dumps(built, default=str))

    def test_they_replay_unchanged(self):
        from research_fill_release_check import same_json
        config = lp.load_config()
        for name, limit, lucky_rule in RUNS:
            with self.subTest(run=name):
                folder = pinned_runs.snapshot(name, ms.FILE, 'run_manifest.json')
                summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
                info = summary['master_shortlist']
                self.assertEqual((ms.recorded_price_drift(info), ms.recorded_fill_floor(info)), (limit, None))
                stored = pd.read_csv(folder / ms.FILE, low_memory=False)
                frame, built = self.replay(folder, summary)
                self.assertTrue(ms.matches_new(stored, frame))
                self.assertTrue(same_json(built, info))
                self.assertNotIn(mr.FILL_FLOOR_COLUMN, frame.columns)
                record = summary[lp.SUMMARY_KEY]  # its Lucky set, drawn again under the rule it recorded
                self.assertEqual(record['version'], lucky_rule)
                self.assertEqual(ls.check(record, stored, config), [])

    def test_under_todays_rules_every_picks_move_is_still_recorded(self):
        name = 'f78e301b97328f24'
        folder = pinned_runs.snapshot(name, ms.FILE, 'run_manifest.json')
        summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
        frame, built = self.replay(folder, summary, price_drift=ms.price_drift_limit(), fill_floor=ms.fill_floor())
        picks = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
        self.assertGreater(len(picks), 0)
        self.assertTrue(picks.ranking_no_loss_probability.astype(float).ge(0.75).all())
        self.assertEqual(set(picks.new_master_tier), {'safe'})
        moves = [hu.price_move(r, hu.recorded(summary)) for r in picks.to_dict('records')]
        for got, want in zip(picks.heads_up_price_move_points, moves):
            self.assertAlmostEqual(float(got), want, places=6)
        self.assertTrue(any(mr.drifted(m, 0.5) for m in moves))  # picks the skip kept off the list
        self.assertFalse(set(mr.PRICE_DRIFT_COLUMNS) & set(frame.columns))
        self.assertEqual(list(frame.columns)[-1], mr.FILL_FLOOR_COLUMN)
        written = pd.read_csv(io.StringIO(frame.to_csv(index=False)), low_memory=False)
        self.assertTrue(ms.matches_new(written, frame))  # the raw check's comparison of a run made today
        self.assertFalse(ms.matches_new(written.assign(**{mr.FILL_FLOOR_COLUMN: 0.7}), frame))
        self.assertNotIn('price_drift', built)
        self.assertEqual(built['fill_floor']['min_market_no_loss'], 0.75)
        lucky = drawn(frame, V13)
        self.assertTrue(lucky.lucky_price_move_points.notna().all())

    def test_the_committed_before_and_after(self):
        result = json.loads((REPO / 'evaluation' / 'no_drift_no_fill' / 'results.json').read_text(encoding='utf-8'))
        self.assertEqual(len(result['runs']), 10)
        self.assertEqual(result['runs_that_do_not_replay_as_they_ran'], [])
        self.assertEqual(result['rules']['after'], {'drift': None, 'fill_floor': 0.75, 'lucky': V13})
        for run in result['runs']:
            low = run['after']['master']['lowest_market_no_loss']
            self.assertTrue(low is None or low >= 0.75, run['generated_at_utc'])


class DriftedPicksReviewTest(unittest.TestCase):
    """The weekly report grades the picks that drifted 0.5+ points against beside the rest."""
    AFTER, BEFORE = '2026-12-23T09:00:00+00:00', '2026-12-21T09:00:00+00:00'

    @staticmethod
    def pick(i, status, move, generated=AFTER, limit=None, **extra):
        return {'snapshot_generated_utc': generated, 'league': 'Ligue 1', 'home_team': f'Home {i}',
                'away_team': f'Away {i}', 'kickoff_utc': f'2026-12-{24 + i % 4}T19:00:00+00:00',
                'market': 'Asian Handicap Home +0.50', 'result_status': status,
                'unit_profit': {'WON': 0.4, 'REFUNDED': 0.0, 'LOST': -1.0}.get(status),
                'ranking_no_loss_probability': 0.8, 'heads_up_price_move_points': move, mr.PRICE_DRIFT_COLUMN: limit,
                **extra}

    def setUp(self):
        self.master = pd.DataFrame([
            self.pick(1, 'WON', -0.5), self.pick(2, 'LOST', -1.7), self.pick(3, 'PENDING_KICKOFF_OR_FINAL_SCORE', -0.9),
            self.pick(4, 'WON', -0.49), self.pick(5, 'REFUNDED', 1.2), self.pick(6, 'WON', None),
            self.pick(7, 'LOST', -3.0, generated=self.BEFORE),  # before the switch
            self.pick(8, 'LOST', 0.1, limit=0.5)])  # a run of 22 Dec still made under the skip
        self.lucky = self.master.assign(lucky_score=0.78)

    def test_groups(self):
        info = pdr.watch(self.master, self.lucky)
        self.assertEqual(info['min_points_against'], 0.5)
        for which in ('master', 'Lucky_Picks'):
            groups = info['lists'][which]['groups']
            self.assertEqual({g: (m['picks'], m['graded'], m['waiting'], m['lost']) for g, m in groups.items()},
                             {pdr.DRIFTED: (3, 2, 1, 1), pdr.REST: (2, 2, 0, 0), pdr.UNKNOWN: (1, 1, 0, 0)})
        self.assertFalse(info['automatic_production_change'])
        self.assertAlmostEqual(info['lists']['Lucky_Picks']['groups'][pdr.REST]['predicted_no_loss'], 0.78)

    def test_the_weekly_section(self):
        import price_edge_tracking as pet
        info = pdr.watch(self.master, self.lucky)
        text = '\n'.join(pdr.watch_lines({pdr.WATCH_KEY: info}))
        self.assertIn('## Picks whose price drifted 0.5+ points against the bet, beside the rest', text)
        self.assertIn('| master | drifted against | 3 | 2 | 1 | 1 | 50.0% | 80.0% (-30.0) |', text)
        self.assertNotRegex(text, r'\d to [-+]?\d')  # one kickoff week: no interval (from six, Paul, 23 Dec 2026)
        self.assertIn('| Lucky_Picks | the rest | 2 | 2 | 0 | 0 | 100.0% | 78.0% (+22.0) |', text)
        self.assertEqual(pdr.watch_lines({}), [])
        self.assertEqual(pdr.watch_lines({pdr.WATCH_KEY: pdr.watch(self.master.iloc[6:], self.lucky.iloc[6:])}), [])
        frozen = Path(__file__).with_name('fixtures') / 'price_edge_summary_2026-12-13.json'
        summary = json.loads(frozen.read_text(encoding='utf-8'))
        self.assertNotIn('price drifted 0.5+', pet.report(summary))  # earlier summaries render as before
        self.assertIn(text.splitlines()[0], pet.report({**summary, pdr.WATCH_KEY: info}))

    def test_empty_lists_and_the_config(self):
        info = pdr.watch(pd.DataFrame(), pd.DataFrame())
        self.assertEqual(info['lists']['master']['groups'][pdr.DRIFTED]['picks'], 0)
        for bad in ({}, {'from_utc': '2026-12-22T00:00:00Z'}, {'from_utc': '2026-12-22T00:00:00Z', 'min_points_against': 0}):
            with self.assertRaises(ValueError):
                pdr.watch_settings({'price_drift': {'review': bad}})

    def test_the_workbook_line(self):
        import performance_report_data as data
        group = pdr.watch_settings()
        picks = [{'drift_group': pdr.watch_group(r, group), 'status': r['result_status'], 'p_no_loss': 0.8,
                  'profit': None if pd.isna(r['unit_profit']) else r['unit_profit']}
                 for r in self.master.to_dict('records')]
        text = data.drift_line({'master': picks, 'lucky': []})
        self.assertIn('Master, moved 0.5+ points against: 3 picks, 2 graded: 1 won, 0 refunded, 1 lost', text)
        self.assertIn('Master, the rest: 2 picks, 2 graded: 1 won, 1 refunded, 0 lost', text)
        self.assertTrue(text.endswith('Lucky_Picks: no pick since then yet.'), text)


class ActivityTest(unittest.TestCase):
    def test_a_rollback_is_a_switch_change_and_the_release_line_comes_once(self):
        config = json.loads(ms.CONFIG.read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'master.json'

            def state(**changed):
                path.write_text(json.dumps({**config, **changed}), encoding='utf-8')
                return ma.switch_state(path, REPO / 'research_config.json')
            live = state()
            self.assertFalse({'master_no_fill_below', 'master_price_drift_skip'} & set(live))  # as released
            back = state(price_drift={**config['price_drift'], 'max_points_against': 0.5})
            self.assertEqual(ma.switch_event(live, back)['data']['changed'], {'master_price_drift_skip': [None, 0.5]})
            back = state(fill_floor={**config['fill_floor'], 'min_market_no_loss': None})
            self.assertEqual(ma.switch_event(live, back)['data']['changed'], {'master_no_fill_below': [None, 'off']})
            self.assertIn('master fill floor off', ma.switch_settings_text(back))
            self.assertEqual(ma.switch_event(back, live)['data']['changed'], {'master_no_fill_below': ['off', None]})
        summary = {'master_shortlist': {'fill_floor': mr.fill_floor_summary(pd.DataFrame(), 0.75)},
                   'lucky_picks': {'version': V13}}
        line = ma.fewer_losses_release_event([], summary, '2026-12-23T05:45:00Z')
        self.assertEqual(line['data'], {**line['data'], 'min_market_no_loss': 0.75, 'price_drift_skip': None,
                                        'lucky_rule': V13})
        self.assertIsNone(ma.fewer_losses_release_event([line], summary, '2026-12-24T05:45:00Z'))
        self.assertIsNone(ma.fewer_losses_release_event([], {'master_shortlist': {}}, '2026-12-23T05:45:00Z'))


class DocsTest(unittest.TestCase):
    def test_the_plan_records_the_decision(self):
        text = (REPO / 'docs' / 'plan.md').read_text(encoding='utf-8')
        self.assertRegex(text, r'\|[^|\n]*No price-drift skip, no fill below 0\.75')
        for name in ('master_shortlist_config.json', 'lucky_picks_config.json'):
            self.assertTrue(re.search('No price-drift skip, no fill below 0.75', (REPO / name).read_text(encoding='utf-8')))


if __name__ == '__main__':
    unittest.main()
