"""The safety changes (Paul, 19 Dec 2026; docs/plan.md Decisions, "Safety changes"), for fewer lost bets: the master and
Lucky_Picks skip picks whose Pinnacle price drifted against them by a point or more since its earliest recorded price
(the line history's opening price, frozen with the Heads-up for every nominated offer); Lucky_Picks (lucky-picks-v9)
draws up to nine picks, research-backed ones first and those below the safe score last, still at random inside each
group, and deals them at random into three trebles. Runs record both and replay under them; earlier runs replay as they
were.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import unittest

import pandas as pd

import lucky_multibet as lm
import lucky_picks as lp
import master_heads_up as hu
import master_reconciliation as mr
import master_shortlist as ms

V8, V9 = 'lucky-picks-v8', 'lucky-picks-v9'
CLOCK = '2026-12-19T06:00:00+00:00'
SEED = 'b' * 64


def offer(match, chance, side='Home', line=1.0, group='included', **extra):
    """One master row for select(): a nominated, executable offer in `match`."""
    return {'_match': match, 'new_master_group': group, 'ranking_no_loss_probability': chance,
            'ranking_profit_probability': 0.6, 'offered_decimal_odds': 1.5, 'kickoff_utc': '2026-12-20T15:00:00Z',
            'league': 'Premier League', 'home_team': f'Home {match}', 'away_team': f'Away {match}',
            'market': f'Asian Handicap {side} {line:+.2f}', 'handicap_side': side.lower(), 'handicap_line': line,
            **extra}


def inputs(moves):
    """Frozen Heads-up inputs with each offer's earliest and selection price: (row, move in points or None)."""
    offers = {}
    for row, move in moves:
        offers[hu.offer_key(row)] = ({'selection_fair': 0.5, 'earliest_fair': None} if move is None else
                                     {'selection_fair': 0.5, 'earliest_fair': 0.5 - move / 100})
    return {'version': hu.VERSION, 'offers': offers}


class PriceMoveTest(unittest.TestCase):
    def test_the_heads_up_figure_for_any_nominated_offer(self):
        row = offer('m', 0.8)
        self.assertAlmostEqual(hu.price_move(row, inputs([(row, -1.5)])), -1.5)
        self.assertAlmostEqual(hu.price_move(row, inputs([(row, 2.0)])), 2.0)
        self.assertIsNone(hu.price_move(row, inputs([(row, None)])))
        self.assertIsNone(hu.price_move(row, None))
        self.assertIsNone(hu.price_move(offer('other', 0.8), inputs([(row, -3)])))


class MasterDriftTest(unittest.TestCase):
    def picked(self, rows, moves, limit=1.0):
        rows = [dict(r) for r in rows]
        if limit is not None:
            mr.price_drift(rows, limit, inputs(moves))
        mr.select(rows, 15)
        return rows

    def test_a_drifting_nomination_is_withdrawn_and_another_offer_or_match_takes_its_place(self):
        drift, steady, other = offer('m', 0.86, line=1.0), offer('m', 0.84, line=0.75), offer('n', 0.80)
        rows = self.picked([drift, steady, other], [(drift, -1.2), (steady, 0.3), (other, None)])
        by = {(r['_match'], r['market']): r for r in rows}
        self.assertEqual(by[('m', drift['market'])]['new_master_decision'], 'NOT_SELECTED')
        self.assertEqual(by[('m', drift['market'])]['new_master_reason'], mr.PRICE_DRIFT_REASON)
        self.assertEqual(by[('m', steady['market'])]['new_master_decision'], 'SHORTLISTED')
        self.assertEqual(by[('n', other['market'])]['new_master_decision'], 'SHORTLISTED')  # no move recorded: kept
        self.assertAlmostEqual(by[('m', drift['market'])][mr.PRICE_MOVE_COLUMN], -1.2)
        self.assertIsNone(by[('n', other['market'])][mr.PRICE_MOVE_COLUMN])

    def test_exactly_one_point_counts_and_less_or_towards_the_pick_does_not(self):
        rows = [offer('a', 0.8), offer('b', 0.8), offer('c', 0.8)]
        out = self.picked(rows, [(rows[0], -1.0), (rows[1], -0.99), (rows[2], 5.0)])
        self.assertEqual([r['new_master_decision'] for r in out], ['NOT_SELECTED', 'SHORTLISTED', 'SHORTLISTED'])

    def test_both_lists_and_every_step(self):
        cagey, research = offer('a', 0.8, in_cagey_tier=True), offer('b', 0.7, group='left_out', in_value_shortlist=True)
        out = self.picked([cagey, research], [(cagey, -2), (research, -2)])
        self.assertEqual({r['new_master_decision'] for r in out}, {'NOT_SELECTED'})

    def test_no_limit_is_exactly_the_old_selection(self):
        rows = [offer(f'm{i}', 0.76 + i / 100) for i in range(20)]
        plain = self.picked(rows, [], limit=None)
        none = [dict(r) for r in rows]
        mr.select(none, 15)
        self.assertEqual(plain, none)

    def test_the_summary_section(self):
        frame = pd.DataFrame([{**offer('a', 0.8), 'new_master_decision': 'NOT_SELECTED',
                               'new_master_reason': mr.PRICE_DRIFT_REASON, mr.PRICE_MOVE_COLUMN: -2.0},
                              {**offer('b', 0.8), 'new_master_decision': 'SHORTLISTED', 'new_master_reason': '',
                               mr.PRICE_MOVE_COLUMN: None}])
        info = mr.price_drift_summary(frame, 1.0)
        self.assertEqual((info['version'], info['max_points_against'], info['refused_offers'],
                          info['offers_with_a_price_move'], info['offers_without_a_price_move']),
                         (mr.PRICE_DRIFT_VERSION, 1.0, 1, 1, 1))


class MasterConfigTest(unittest.TestCase):
    def test_off_since_22_dec_and_its_switch(self):
        # 1 point on 19-20 Dec 2026, half a point until 22 Dec 2026, then off (tests/test_no_drift_no_fill.py)
        self.assertIsNone(ms.price_drift_limit())
        self.assertEqual(ms.price_drift_limit({'price_drift': {'max_points_against': 0.5}}), 0.5)
        block = ms.load_config()['price_drift']
        self.assertIn('Paul, 19 Dec 2026', block['decided'])
        self.assertIn('Paul, 20 Dec 2026', block['decided'])
        self.assertIn('null', block['note'])
        self.assertIsNone(ms.price_drift_limit({'price_drift': {'max_points_against': None}}))
        self.assertIsNone(ms.price_drift_limit({}))
        for bad in ({'price_drift': {}}, {'price_drift': {'max_points_against': 0}},
                    {'price_drift': {'max_points_against': '1'}}, {'price_drift': {'max_points_against': True}},
                    {'price_drift': 1.0}):
            with self.assertRaises(ValueError):
                ms.price_drift_limit(bad)

    def test_runs_record_it_replay_under_it_and_earlier_runs_none(self):
        self.assertEqual(ms.recorded_price_drift({'price_drift': {'max_points_against': 1.0}}), 1.0)
        self.assertIsNone(ms.recorded_price_drift({'version': ms.VERSION_AH_LIVE}))
        self.assertIsNone(ms.live_price_drift())
        for recorded in (0.5, 1.0):  # a run of 19-22 Dec 2026 replays under the limit it recorded
            with ms.price_drift_scope(recorded):
                self.assertEqual(ms.live_price_drift(), recorded)
        self.assertIsNone(ms.live_price_drift())

    def test_its_columns_come_after_everything_only_for_runs_made_under_it(self):
        self.assertEqual(ms.live_columns(research_fill=True, home_preference=True, price_drift=True)[-5:],
                         [mr.RESEARCH_FILL_COLUMN, *mr.HOME_PREFERENCE_COLUMNS, *mr.PRICE_DRIFT_COLUMNS])
        self.assertFalse(set(mr.PRICE_DRIFT_COLUMNS) & set(ms.live_columns(research_fill=True, home_preference=True)))


def lucky_offer(i, score=0.80, rank=None, side='Home', line=1.0, move=None, both_agree=False, **extra):
    return {'new_master_rank': rank, 'new_master_decision': 'SHORTLISTED' if rank else 'LEFT_OUT',
            'new_master_tier': 'safe' if rank else None, 'kickoff_utc': f'2026-12-{20 + i % 3:02d}T{10 + i % 9:02d}:00:00+00:00',
            'league': 'Premier League', 'home_team': f'Home {i}', 'away_team': f'Away {i}',
            'market': f'Asian Handicap {side} {line:+.2f}', 'market_to_bet': f'{side} {line:+.2f}',
            'bookmaker': 'Pinnacle', 'offered_decimal_odds': 1.5, 'in_cagey_tier': True, 'in_value_shortlist': False,
            'cagey_no_loss_probability': score, 'ranking_no_loss_probability': score,
            'research_no_loss_probability': score, 'heads_up_for': None, 'new_master_version': ms.VERSION_AH_LIVE,
            'both_agree': both_agree, mr.PRICE_MOVE_COLUMN: move, **extra}


class LuckyRuleTest(unittest.TestCase):
    def setUp(self):
        self.config = lp.load_config()
        self.v9 = lp.tiered_config(self.config, V9)

    def draw(self, rows, rule=V9):
        return lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=rule, run_seed=SEED).to_dict('records')

    def test_v9_follows_v8_and_draws_in_sets(self):
        # live 19-20 Dec 2026; lucky-picks-v10 (the odds cap) is v9 with a lower odds window, v11 v10 with
        # research-confirmed picks first
        self.assertEqual(lp.tiered_versions(self.config)[-6:-4], [V8, V9])
        self.assertTrue(lp.in_sets(V9, self.config))
        v9, v8 = self.v9['tiers'], lp.tiered_config(self.config, V8)['tiers']
        self.assertEqual((v9['picks'], v8['picks']), (9, 6))
        self.assertNotIn(lp.SAFETY, v8)
        self.assertEqual(v9[lp.SAFETY], {'bet_legs': 3, 'max_price_move_against': 1.0, 'min_safe_score': 0.75,
                                         'master_only': True})
        self.assertEqual(v9[lp.HOME], 0.02)  # v8's home preference is kept
        self.assertEqual(v9[lp.ORDER][0], lp.RESEARCH_BACKED)
        self.assertEqual(v9[lp.ORDER][-1], lp.FILL)

    def test_nine_picks_dealt_into_three_trebles(self):
        out = self.draw([lucky_offer(i, rank=i + 1) for i in range(12)])
        self.assertEqual(len(out), 9)
        self.assertEqual(sorted(r['lucky_bet'] for r in out), [1, 1, 1, 2, 2, 2, 3, 3, 3])
        self.assertEqual({r['lucky_bet_legs'] for r in out}, {3})
        self.assertEqual(out, self.draw([lucky_offer(i, rank=i + 1) for i in reversed(range(12))]))  # same seed: same

    def test_a_short_set_ends_with_a_double_or_a_single(self):
        legs = lambda n: sorted({(r['lucky_bet'], r['lucky_bet_legs']) for r in self.draw(
            [lucky_offer(i, rank=i + 1) for i in range(n)])})
        self.assertEqual(legs(8), [(1, 3), (2, 3), (3, 2)])
        self.assertEqual(legs(7), [(1, 3), (2, 3), (3, 1)])
        self.assertEqual(legs(3), [(1, 3)])

    def test_the_trebles_are_random_not_the_draw_order(self):
        orders = set()
        for seed in ('a' * 64, 'c' * 64, 'd' * 64, 'e' * 64):
            out = lp.draw(pd.DataFrame([lucky_offer(i, rank=i + 1) for i in range(9)]), CLOCK, self.config, rule=V9,
                          run_seed=seed).to_dict('records')
            orders.add(tuple(r['lucky_bet'] for r in sorted(out, key=lambda r: r['home_team'])))
        self.assertGreater(len(orders), 1)

    def test_a_drifting_pick_is_never_drawn(self):
        rows = [lucky_offer(0, 0.90, rank=1, move=-1.0), lucky_offer(1, 0.85, rank=2, move=-0.5),
                lucky_offer(2, 0.84, move=-3.0), lucky_offer(3, 0.83, move=None),
                lucky_offer(4, 0.82, rank=3, heads_up_price_move_points=-2.0, **{mr.PRICE_MOVE_COLUMN: None})]
        self.assertEqual({r['home_team'] for r in self.draw(rows)}, {'Home 1'})
        self.assertEqual(lp.drift_skipped(pd.DataFrame(rows), self.v9['tiers']), 2)  # the master's picks only
        self.assertEqual({r['home_team'] for r in self.draw(rows, V8)}, {f'Home {i}' for i in range(5)})  # v8: all

    def test_only_the_masters_picks_never_a_top_up(self):
        # Paul, 19 Dec 2026: every Lucky pick comes from the master shortlist, never straight from the cagey tier or
        # the research list, so a master with three qualifying picks gives three.
        rows = [*(lucky_offer(i, 0.85, rank=i + 1) for i in range(3)),
                *(lucky_offer(i, 0.95, in_value_shortlist=True) for i in range(10, 20))]
        frame = pd.DataFrame(rows)
        self.assertEqual(lp.candidates(frame, self.v9)[1], [])
        out = self.draw(rows)
        self.assertEqual(sorted(r['home_team'] for r in out), ['Home 0', 'Home 1', 'Home 2'])
        self.assertEqual({r['lucky_from'] for r in out}, {lp.MASTER})
        self.assertEqual(len(self.draw(rows, V8)), 6)  # v8 topped up from outside the master

    def test_research_backed_first_then_safe_groups_then_fill(self):
        rows = [*(lucky_offer(i, 0.95, rank=i + 1) for i in range(9)),  # nine safe picks would fill the set
                lucky_offer(20, 0.76, rank=10, both_agree=True), lucky_offer(21, 0.70, rank=11)]
        out = self.draw(rows)
        self.assertEqual(out[0]['home_team'], 'Home 20')
        self.assertEqual(out[0]['lucky_draw_group'], lp.RESEARCH_BACKED)
        self.assertNotIn('Home 21', {r['home_team'] for r in out})  # the fill pick waits behind every safe pick
        short = self.draw([lucky_offer(21, 0.70, rank=1), lucky_offer(1, 0.95, rank=2)])
        self.assertEqual([(r['home_team'], r['lucky_draw_group']) for r in short],
                         [('Home 1', 'Tier 1 plus'), ('Home 21', lp.FILL)])

    def test_the_safe_score_comes_before_research_agreement(self):
        # PR #352 review: a research-backed pick below 0.75 must not go ahead of a safe pick that research does not
        # back; it goes to "Fill" whatever research says.
        low, safe, backed = (lucky_offer(1, 0.70, rank=1, both_agree=True), lucky_offer(2, 0.85, rank=2),
                             lucky_offer(3, 0.80, rank=3, both_agree=True))
        rule = self.v9['tiers']
        groups = {r['home_team']: r['lucky_draw_group']
                  for r in lp.candidates(pd.DataFrame([low, safe, backed]), self.v9)[0]}
        self.assertEqual(groups, {'Home 1': lp.FILL, 'Home 2': 'Tier 1 plus', 'Home 3': lp.RESEARCH_BACKED})
        out = [r['home_team'] for r in self.draw([low, safe, backed])]
        self.assertEqual(out, ['Home 3', 'Home 2', 'Home 1'])  # 0.80 and 0.85 are considered before 0.70
        self.assertEqual(lp.safety_group({**low, 'lucky_score': 0.75, 'lucky_tier': lp.BOTH_AGREE,
                                          'lucky_line_group': lp.PLUS}, rule), lp.RESEARCH_BACKED)  # exactly 0.75 counts

    def test_the_draw_inside_a_group_stays_random(self):
        rows = [lucky_offer(i, 0.90 - i / 1000, rank=i + 1) for i in range(14)]  # one group, more than nine
        drawn = lambda seed: {r['home_team'] for r in lp.draw(pd.DataFrame(rows), CLOCK, self.config, rule=V9,
                                                             run_seed=seed).to_dict('records')}
        self.assertGreater(len({frozenset(drawn(s * 64)) for s in 'acdef'}), 1)

    def test_the_summary_records_the_move_and_the_bet(self):
        rows = [lucky_offer(i, rank=i + 1, move=0.5) for i in range(4)] + [lucky_offer(9, rank=5, move=-4)]
        frame = pd.DataFrame(rows)
        drawn = lp.draw(frame, CLOCK, self.config, rule=V9, run_seed=SEED)
        info = lp.summary(drawn, frame, CLOCK, self.config, V9)
        self.assertEqual(info['picks_wanted'], {'asian_handicap': 9})
        self.assertEqual(info['tiers']['skipped_price_drift'], 1)
        self.assertEqual(info['tiers']['bets'], [{'bet': 1, 'legs': 3}, {'bet': 2, 'legs': 1}])
        self.assertEqual({p['price_move_points'] for p in info['picks']}, {0.5})
        self.assertEqual(sorted(p['bet'] for p in info['picks']), [1, 1, 1, 2])

    def test_v9_needs_its_own_version_and_sound_settings(self):
        for change in ({'version': V8}, {'picks': 0}, {'bet_legs': 0}, {'max_price_move_against': 0},
                       {'min_safe_score': 1.2}, {'draw_order': ['Tier 1 plus']}, {'master_only': 'yes'}):
            bad = copy.deepcopy(self.config)
            bad['tiers']['safety'].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(bad)

    @staticmethod
    def check(config):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            path.write_text(json.dumps(config), encoding='utf-8')
            lp.load_config(path)


def leg(start, bet, legs, status, odds=1.5):
    profit = {'WON': odds - 1, 'LOST': -1.0, 'REFUNDED': 0.0, 'HALF_WON': (odds - 1) / 2, 'HALF_LOST': -0.5}[status]
    return {'lucky_set_start_utc': start, 'lucky_bet': bet, 'lucky_bet_legs': legs, 'result_status': status,
            'unit_profit': profit, 'offered_decimal_odds': odds, 'kickoff_utc': '2026-12-20T15:00:00+00:00'}


class TrebleReportTest(unittest.TestCase):
    CLOCK = datetime(2026, 12, 22, tzinfo=timezone.utc)

    def test_each_treble_settles_on_its_own(self):
        start = '2026-12-19T06:00:00+00:00'
        rows = [*(leg(start, 1, 3, 'WON') for _ in range(3)), leg(start, 2, 3, 'WON'), leg(start, 2, 3, 'LOST'),
                leg(start, 2, 3, 'WON'), leg(start, 3, 2, 'WON'), leg(start, 3, 2, 'REFUNDED')]
        bets = lm.bets(rows, self.CLOCK)
        self.assertEqual([(b['bet'], b['legs'], b['state']) for b in bets],
                         [(1, 3, lm.SETTLED), (2, 3, lm.SETTLED), (3, 2, lm.SETTLED)])
        self.assertAlmostEqual(bets[0]['return'], 1.5 ** 3 - 1)
        self.assertEqual((bets[1]['return'], bets[1]['no_loss']), (-1.0, False))
        self.assertAlmostEqual(bets[2]['combined_odds'], 1.5)
        info = lm.review(rows, self.CLOCK)
        self.assertEqual((info['bet_totals']['bets'], info['bet_totals']['no_loss_bets']), (3, 2))
        self.assertAlmostEqual(info['bets'][-1]['running'], (1.5 ** 3 - 1) - 1 + 0.5)
        text = '\n'.join(lm.lines({lm.KEY: info}))
        self.assertIn('### Lucky trebles', text)
        self.assertIn('Lucky trebles: 2 of 3 settled bets without a losing leg', text)

    def test_a_bet_waits_for_every_leg_and_earlier_sets_have_no_bets(self):
        start = '2026-12-19T06:00:00+00:00'
        rows = [leg(start, 1, 3, 'WON'), leg(start, 1, 3, 'WON'), {**leg(start, 1, 3, 'WON'), 'result_status': None}]
        self.assertEqual(lm.bets(rows, self.CLOCK)[0]['state'], lm.WAITING)
        plain = [{k: v for k, v in r.items() if not k.startswith('lucky_bet')} for r in rows]
        self.assertNotIn('bets', lm.review(plain, self.CLOCK))


    def test_each_bet_keeps_its_run_first_kickoff_and_legs_for_the_workbook(self):
        start = '2026-12-19T06:00:00+00:00'
        rows = [{**leg(start, 1, 2, 'WON'), 'snapshot_generated_utc': start, 'home_team': 'A', 'away_team': 'B',
                 'market': 'Asian Handicap Home +0.50', 'kickoff_utc': '2026-12-20T17:00:00+00:00'},
                {**leg(start, 1, 2, 'LOST'), 'snapshot_generated_utc': start, 'home_team': 'C', 'away_team': 'D',
                 'market': 'Asian Handicap Away +1.00'}]
        bet = lm.bets(rows, self.CLOCK)[0]
        self.assertEqual((bet['run_generated_utc'], bet['first_kickoff_utc']), (start, '2026-12-20T15:00:00+00:00'))
        self.assertEqual([(p['home_team'], p['market'], p['result_status']) for p in bet['picks']],
                         [('A', 'Asian Handicap Home +0.50', 'WON'), ('C', 'Asian Handicap Away +1.00', 'LOST')])
        self.assertEqual(set(bet['picks'][0]), set(lm.BET_PICK_FIELDS))

    def test_a_waiting_bet_from_a_pandas_frame_writes_valid_json(self):
        # 20 Dec 2026: the first v9 set's waiting legs, graded beside settled picks, came out of the frame with NaN in
        # result_status; the summary then held NaN and the reports check stopped the forecast run.
        import json
        import pandas as pd
        settled = {**leg('2026-12-17T06:00:00+00:00', 1, 1, 'WON'), 'home_team': 'A', 'away_team': 'B'}
        start = '2026-12-20T07:30:00+00:00'
        waiting = [{**leg(start, 1, 3, 'WON'), 'result_status': None, 'unit_profit': None,
                    'snapshot_generated_utc': start, 'home_team': f'H{i}', 'away_team': f'A{i}',
                    'market': 'Asian Handicap Home +0.50'} for i in range(3)]
        rows = pd.DataFrame([settled, *waiting]).to_dict('records')
        self.assertTrue(any(isinstance(r['result_status'], float) for r in rows))  # NaN, as in the live run
        info = lm.review(rows, self.CLOCK)
        json.dumps(info, allow_nan=False)
        bet = info['bets'][-1]
        self.assertEqual(bet['state'], lm.WAITING)
        self.assertEqual([p['result_status'] for p in bet['picks']], [None] * 3)
        self.assertEqual(bet['picks'][0]['home_team'], 'H0')


def master_row(generated, match, market, decision='NOT_SELECTED', reason=mr.PRICE_DRIFT_REASON, **extra):
    """One archived master row (every nominated offer is listed) of the run generated at `generated`."""
    return {'snapshot_generated_utc': generated, 'league': 'Ligue 1', 'home_team': f'Home {match}',
            'away_team': f'Away {match}', 'kickoff_utc': '2026-12-21T19:00:00+00:00', 'market': market,
            'new_master_decision': decision, 'new_master_reason': reason, **extra}


class DriftSkipReviewTest(unittest.TestCase):
    """The picks the price-drift skip left out, graded beside the master's picks (report only)."""
    EARLY, LATE = '2026-12-19T09:00:00+00:00', '2026-12-20T09:00:00+00:00'
    PLUS = 'Asian Handicap Home +0.50'

    def test_one_skipped_pick_per_match_and_line_from_the_newest_run_and_never_a_bet_the_master_took(self):
        import price_drift_review as pdr
        rows = [master_row(self.EARLY, 1, self.PLUS, offered_decimal_odds=1.40),
                master_row(self.LATE, 1, self.PLUS, offered_decimal_odds=1.36),  # newer: this one counts
                master_row(self.EARLY, 1, 'Asian Handicap Away +1.00'),  # another line on the match: its own
                master_row(self.EARLY, 2, self.PLUS),  # skipped first, then picked: the master's pick already
                master_row(self.LATE, 2, self.PLUS, decision='SHORTLISTED', reason='step 1'),
                master_row(self.LATE, 3, self.PLUS, reason='not nominated by either list'),  # another reason
                master_row(self.LATE, 4, self.PLUS, decision='SHORTLISTED', reason='step 1')]
        frozen = pdr.frozen_rows(rows)
        self.assertEqual(sorted((r['home_team'], r['market']) for r in frozen),
                         [('Home 1', 'Asian Handicap Away +1.00'), ('Home 1', self.PLUS)])
        newest = next(r for r in frozen if r['market'] == self.PLUS)
        self.assertEqual((newest['snapshot_generated_utc'], newest['offered_decimal_odds']), (self.LATE, 1.36))

    @staticmethod
    def graded(match, status, profit, chance, market=None, **extra):
        return {'league': 'Ligue 1', 'home_team': f'Home {match}', 'away_team': f'Away {match}',
                'kickoff_utc': '2026-12-21T19:00:00+00:00', 'market': market or 'Asian Handicap Home +0.50',
                'result_status': status, 'unit_profit': profit, 'ranking_no_loss_probability': chance, **extra}

    def test_offer_and_match_level_figures_and_the_weekly_report(self):
        import price_drift_review as pdr
        import price_edge_tracking as pet
        g = self.graded
        skipped = pd.DataFrame([
            g(1, 'LOST', -1.0, 0.80, **{mr.PRICE_MOVE_COLUMN: -1.5}),
            # a second line on match 1, lower no-loss: another offer, the same match
            g(1, 'LOST', -1.0, 0.70, 'Asian Handicap Home +1.00', **{mr.PRICE_MOVE_COLUMN: -1.2}),
            g(2, 'WON', 0.4, 0.78, **{mr.PRICE_MOVE_COLUMN: -2.5}),
            g(3, 'PENDING_KICKOFF_OR_FINAL_SCORE', None, 0.77, **{mr.PRICE_MOVE_COLUMN: -1.0}),
            # the master bet match 4 on another line: an offer, never a skipped match
            g(4, 'WON', 0.3, 0.60, 'Asian Handicap Away +0.25', **{mr.PRICE_MOVE_COLUMN: -1.1})])
        master = pd.DataFrame([
            g(4, 'WON', 0.3, 0.85, **{mr.PRICE_DRIFT_COLUMN: 1.0}),
            g(5, 'LOST', -1.0, 0.85, **{mr.PRICE_DRIFT_COLUMN: None})])  # a run before the skip: left out
        info = pdr.review(skipped, master)
        offers, matches = info['skipped'], info['skipped_matches']
        self.assertEqual((offers['picks'], offers['graded'], offers['waiting']), (5, 4, 1))
        self.assertAlmostEqual(offers['no_loss_rate'], 0.5)
        self.assertEqual((matches['picks'], matches['graded'], matches['waiting']), (3, 2, 1))
        self.assertAlmostEqual(matches['no_loss_rate'], 0.5)
        self.assertAlmostEqual(matches['predicted_no_loss'], 0.79)  # match 1 by its 0.80 offer
        self.assertAlmostEqual(matches['return_per_bet'], -0.3)
        self.assertAlmostEqual(offers['mean_move_points'], -7.3 / 5)
        self.assertEqual((info['master_picks']['picks'], info['master_matches']['picks']), (1, 1))
        self.assertEqual(info['master_matches']['no_loss_rate'], 1.0)
        self.assertFalse(info['automatic_production_change'])
        text = pet.report({**self.summary(), pdr.KEY: info})
        self.assertIn('## Master picks skipped for price drift (runs of 19-22 Dec 2026; report only)', text)
        self.assertIn('Judge the skip by the match-level rows', text)
        self.assertIn('| match level: skipped matches | 3 | 2 | 1 | 50.0% |', text)
        self.assertIn('| offer level: skipped offers | 5 | 4 | 1 | 50.0% |', text)
        self.assertLess(text.index('match level: skipped matches'), text.index('offer level: skipped offers'))
        none = pdr.review(pd.DataFrame(), pd.DataFrame())
        self.assertEqual((none['skipped']['picks'], none['skipped_matches']['waiting']), (0, 0))
        self.assertNotIn('skipped offers', pet.report({**self.summary(), pdr.KEY: none}))
        self.assertEqual(pdr.lines({}), [])

    def test_one_per_match_keeps_the_highest_no_loss_whatever_the_order(self):
        import price_drift_review as pdr
        rows = [{'f': 1, 'p': 0.70, 'market': 'a'}, {'f': 1, 'p': None, 'market': 'b'}, {'f': 1, 'p': 0.80, 'market': 'c'},
                {'f': 2, 'p': 0.90, 'market': 'd'}, {'f': 3, 'p': 0.75, 'market': 'e'}]
        for order in (rows, rows[::-1]):
            kept = pdr.one_per_match(order, lambda r: r['f'], lambda r: r['p'], taken={2})
            self.assertEqual(sorted(r['market'] for r in kept), ['c', 'e'])

    @staticmethod
    def summary():
        import json
        from pathlib import Path
        import pinned_runs
        frozen = pinned_runs.fixture(Path(__file__).resolve().parents[1] / 'tests' / 'fixtures' /
                                     'price_edge_summary_2026-12-13.json')
        return json.loads(frozen.read_text(encoding='utf-8'))

    def test_the_weekly_review_writes_the_skipped_picks_file(self):
        import tempfile
        from pathlib import Path
        import price_drift_review as pdr
        import price_edge_tracking as pet
        with tempfile.TemporaryDirectory() as tmp:
            summary = pet.review(Path(tmp), [], [], pd.Timestamp('2026-12-21T12:00:00Z'))
            self.assertTrue((Path(tmp) / pet.OUTPUT_DIR / pdr.GRADED_FILE).exists())
        self.assertEqual(summary[pdr.KEY]['skipped']['picks'], 0)

if __name__ == '__main__':
    unittest.main()
