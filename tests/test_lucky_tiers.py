"""Lucky_Picks research agreement tiers (Paul, 15 Dec 2026; lucky-picks-v4, and v5 with its top-up floor) and plus
lines first (16 Dec 2026; lucky-picks-v6): tiers, line groups, scores, the draw, the top-up from outside the master, the
recorded rule and its replay, the workbook tab and the weekly review by tier, line group and draw group.
Fixtures only."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import pandas as pd

import lucky_picks as lp
import lucky_review as lr
import master_shortlist as ms

CLOCK = '2026-12-16T06:00:00+00:00'
VERSION = ms.VERSION_AH_LIVE
V4, V5, V6, V7, V8 = 'lucky-picks-v4', 'lucky-picks-v5', 'lucky-picks-v6', 'lucky-picks-v7', 'lucky-picks-v8'
V9 = 'lucky-picks-v9'
V10, V11, V12, V13 = 'lucky-picks-v10', 'lucky-picks-v11', 'lucky-picks-v12', 'lucky-picks-v13'
DRAW_ORDER = ['Tier 1 plus', 'Tier 2 plus', 'Tier 1 other', 'Tier 2 other', 'Tier 3 plus', 'Tier 3 other']


def offer(i, rank=None, cagey=0.80, research=0.80, in_cagey=True, in_value=False, side='Home', line=0.25, odds=1.5,
          **extra):
    """One master-file row: a ranked pick with `rank`, otherwise a nomination the master did not pick."""
    return {'new_master_rank': rank, 'new_master_decision': 'SHORTLISTED' if rank else 'LEFT_OUT',
            'new_master_tier': 'safe' if rank else None, 'kickoff_utc': f'2026-12-{17 + i % 3:02d}T15:00:00+00:00',
            'league': 'Premier League', 'home_team': f'Home {i}', 'away_team': f'Away {i}',
            'market': f'Asian Handicap {side} {line:+.2f}', 'market_to_bet': f'{side} {line:+.2f}',
            'bookmaker': 'Pinnacle', 'offered_decimal_odds': odds, 'in_cagey_tier': in_cagey,
            'in_value_shortlist': in_value, 'cagey_no_loss_probability': cagey,
            'ranking_no_loss_probability': cagey, 'research_no_loss_probability': research, 'heads_up_for': None,
            'new_master_version': VERSION, **extra}


def both(i, rank=None, cagey=0.80, **k):
    return offer(i, rank, cagey, cagey, **k)


def backed(i, rank=None, cagey=0.80, **k):  # cagey-tier pick, research below 0.70
    return offer(i, rank, cagey, 0.60, **k)


def fill(i, rank=None, cagey=0.78, **k):  # nominated by the research list only
    return offer(i, rank, cagey, 0.80, in_cagey=False, in_value=True, **k)


def draw(rows, clock=CLOCK, config=None, rule=V4):
    return lp.draw(pd.DataFrame(rows), clock, config, version=VERSION, rule=rule)


def tiers(frame):
    return list(frame.lucky_tier)


def only_tier(row, *others):
    """The tier `row` gets in a master file that also holds `others`."""
    inside, _ = lp.candidates(pd.DataFrame([row, *others]), lp.load_config())
    return next(r['lucky_tier'] for r in inside if r['home_team'] == row['home_team'])


class TierTest(unittest.TestCase):
    def test_both_agree_needs_the_floor_and_at_most_eight_points_below(self):
        self.assertEqual(only_tier(offer(1, 1, cagey=0.78, research=0.70)), lp.BOTH_AGREE)
        self.assertEqual(only_tier(offer(1, 1, cagey=0.75, research=0.6999)), lp.CAGEY_BACKED)
        self.assertEqual(only_tier(offer(1, 1, cagey=0.90, research=0.82)), lp.BOTH_AGREE)  # exactly 8 points
        self.assertEqual(only_tier(offer(1, 1, cagey=0.90, research=0.8199)), lp.CAGEY_BACKED)
        self.assertEqual(only_tier(offer(1, 1, cagey=0.75, research=0.95)), lp.BOTH_AGREE)  # above is no bar

    def test_a_missing_research_figure_is_cagey_backed(self):
        for missing in (None, float('nan')):
            self.assertEqual(only_tier(offer(1, 1, research=missing)), lp.CAGEY_BACKED)

    def test_the_research_list_must_back_the_same_team(self):
        pick = both(1, 1, side='Home')
        against = fill(1, side='Away', line=1.0)
        same = fill(1, side='Home', line=-0.25)
        elsewhere = fill(2, side='Away')
        self.assertEqual(only_tier(pick, against), lp.CAGEY_BACKED)
        self.assertEqual(only_tier(pick, same), lp.BOTH_AGREE)
        self.assertEqual(only_tier(pick, elsewhere), lp.BOTH_AGREE)
        self.assertEqual(only_tier({**pick, 'in_value_shortlist': True}), lp.BOTH_AGREE)  # on both lists

    def test_a_research_fill_is_never_higher(self):
        self.assertEqual(only_tier(fill(1, 1, cagey=0.80)), lp.RESEARCH_FILL)

    def test_the_championship_and_uefa_rows_follow_the_same_rule(self):
        for league in ('Championship', 'UEFA Champions League'):
            self.assertEqual(only_tier({**both(1, 1), 'league': league}), lp.BOTH_AGREE)
            self.assertEqual(only_tier({**backed(1, 1), 'league': league}), lp.CAGEY_BACKED)

    def test_flags_read_back_from_csv_count(self):
        self.assertEqual(only_tier({**both(1, 1), 'in_cagey_tier': 'True', 'in_value_shortlist': 'False'}),
                         lp.BOTH_AGREE)


class ScoreTest(unittest.TestCase):
    def test_cagey_first_then_the_market_figure_never_research(self):
        self.assertEqual(lp.score(offer(1, 1, cagey=0.81, research=0.95)), 0.81)
        stand_in = {**fill(1, 1), 'cagey_no_loss_probability': None, 'ranking_no_loss_probability': 0.77}
        self.assertEqual(lp.score(stand_in), 0.77)
        self.assertIsNone(lp.score({**stand_in, 'ranking_no_loss_probability': None}))

    def test_research_moves_the_tier_not_the_score(self):
        scores = {r: draw([offer(i, i, cagey=0.80, research=r) for i in range(1, 7)]) for r in (0.80, 0.60)}
        self.assertEqual(list(scores[0.80].lucky_score), list(scores[0.60].lucky_score))
        self.assertNotEqual(tiers(scores[0.80]), tiers(scores[0.60]))


class DrawTest(unittest.TestCase):
    def test_six_from_the_ten_best_of_both_agree(self):
        rows = [both(i, i, cagey=0.95 - i / 100) for i in range(1, 13)] + [backed(i, i, 0.99) for i in (13, 14)]
        seen = set()
        for day in range(1, 29):
            out = draw(rows, f'2026-12-{day:02d}T06:00:00Z')
            self.assertEqual(tiers(out), [lp.BOTH_AGREE] * 6)
            self.assertEqual(list(out.lucky_draw_order), [1, 2, 3, 4, 5, 6])
            seen |= set(out.home_team)
        self.assertEqual(seen, {f'Home {i}' for i in range(1, 11)})  # every one of the best ten, never the 11th or 12th

    def test_short_first_tier_is_taken_whole_then_the_best_of_the_next(self):
        rows = [both(i, i) for i in (1, 2, 3)] + [backed(i, i, cagey=0.95 - i / 100) for i in range(4, 15)]
        seen = set()
        for day in range(1, 29):
            out = draw(rows, f'2026-12-{day:02d}T06:00:00Z')
            self.assertEqual(tiers(out), [lp.BOTH_AGREE] * 3 + [lp.CAGEY_BACKED] * 3)
            self.assertEqual(set(out.home_team[:3]), {'Home 1', 'Home 2', 'Home 3'})
            seen |= set(out.home_team[3:])
        self.assertEqual(seen, {f'Home {i}' for i in range(4, 11)})  # 3 slots + 4: the best seven

    def test_research_fills_come_last(self):
        out = draw([both(1, 1), backed(2, 2), backed(3, 3), *[fill(i, i) for i in range(4, 9)]])
        self.assertEqual(tiers(out), [lp.BOTH_AGREE, *[lp.CAGEY_BACKED] * 2, *[lp.RESEARCH_FILL] * 3])

    def test_a_short_master_is_topped_up_from_the_lists(self):
        rows = [both(1, 1), backed(2, 2),
                both(3), backed(4), fill(5, cagey=0.60), fill(6, cagey=0.55)]  # nominated, not in the master
        out = draw(rows)
        self.assertEqual(len(out), 6)
        self.assertEqual(list(out.lucky_from), [lp.MASTER] * 2 + [lp.OUTSIDE] * 4)
        self.assertEqual(tiers(out), [lp.BOTH_AGREE, lp.CAGEY_BACKED, lp.BOTH_AGREE, lp.CAGEY_BACKED,
                                      lp.RESEARCH_FILL, lp.RESEARCH_FILL])

    def test_a_full_master_is_never_topped_up(self):
        out = draw([*[fill(i, i) for i in range(1, 7)], *[both(i, cagey=0.95) for i in range(7, 12)]])
        self.assertEqual(set(out.lucky_from), {lp.MASTER})

    def test_only_qualifying_offers_top_up(self):
        base = [both(1, 1)]
        refused = [both(2, odds=1.20), both(3, odds=2.01), both(4, bookmaker='1xBet'),
                   {**both(5), 'market': 'Home win'},
                   {**both(6), 'cagey_no_loss_probability': None, 'ranking_no_loss_probability': None},
                   {**both(7), 'in_cagey_tier': False}]
        self.assertEqual(list(draw(base + refused).home_team), ['Home 1'])
        out = draw(base + refused + [both(8, odds=1.21), both(9, odds=2.00)])
        self.assertEqual(sorted(out.home_team), ['Home 1', 'Home 8', 'Home 9'])

    def test_one_pick_per_match(self):
        rows = [both(1, 1), fill(1, side='Home', line=0.5),  # the master's match: never drawn again
                fill(2, cagey=0.95), backed(2, cagey=0.70, side='Home', line=0.0)]  # one match outside, two offers
        out = draw(rows)
        self.assertEqual(list(out.home_team), ['Home 1', 'Home 2'])
        self.assertEqual(tiers(out), [lp.BOTH_AGREE, lp.CAGEY_BACKED])  # the better tier stands for the match

    def test_fewer_than_six_only_when_fewer_qualify(self):
        rows = [both(1, 1), backed(2, 2), fill(3)]
        frame = pd.DataFrame(rows)
        out = draw(rows)
        info = lp.summary(out, frame, CLOCK, lp.load_config(), V4)
        self.assertEqual(len(out), 3)
        self.assertTrue(info['tiers']['short'])
        self.assertIn('only 3 qualifying picks', info['tiers']['short_reason'])
        full = draw([both(i, i) for i in range(1, 7)])
        self.assertEqual(len(full), 6)
        self.assertEqual(len(draw([fill(i) for i in range(1, 9)])), 6)  # no master pick at all
        self.assertEqual(len(draw([])), 0)

    def test_same_run_same_draw_whatever_the_row_order(self):
        frame = pd.DataFrame([both(i, i, cagey=0.9 - i / 100) for i in range(1, 12)])
        a = lp.draw(frame, CLOCK, rule=V4)
        b = lp.draw(frame.sample(frac=1, random_state=4), '2026-12-16T06:00:00Z', rule=V4)
        self.assertEqual(list(a.home_team), list(b.home_team))
        self.assertTrue(a.lucky_seed.eq(lp.seed(CLOCK, VERSION)).all())  # the seed scheme is unchanged
        draws = {tuple(lp.draw(frame, f'2026-12-{d:02d}T06:00:00Z', rule=V4).home_team) for d in range(1, 11)}
        self.assertGreater(len(draws), 5)


class OutsideFloorTest(unittest.TestCase):
    """lucky-picks-v5: a research-list pick from outside the master needs the master's research-fill floor."""

    def test_a_research_list_pick_below_the_floor_is_not_drawn(self):
        rows = [both(1, 1), fill(2, cagey=0.7499), fill(3, cagey=0.75), fill(4, cagey=0.80)]
        self.assertEqual(sorted(draw(rows, rule=V5).home_team), ['Home 1', 'Home 3', 'Home 4'])
        self.assertEqual(len(draw(rows)), 4)  # lucky-picks-v4 as it was

    def test_cagey_tier_picks_are_unaffected(self):
        rows = [both(1, 1), backed(2, cagey=0.66), both(3, cagey=0.72),
                backed(4, cagey=0.70, in_value=True)]  # on both lists: a cagey-tier pick
        self.assertEqual(len(draw(rows, rule=V5)), 4)

    def test_the_masters_own_picks_are_unaffected(self):
        self.assertEqual(list(draw([fill(1, 1, cagey=0.66)], rule=V5).home_team), ['Home 1'])

    def test_the_figure_is_the_one_the_masters_floor_reads(self):
        low = {**fill(2, cagey=0.80), 'ranking_no_loss_probability': 0.70}
        pinnacle = {**fill(3), 'cagey_no_loss_probability': None, 'ranking_no_loss_probability': 0.76}
        missing = {**fill(4), 'cagey_no_loss_probability': None, 'ranking_no_loss_probability': None}
        self.assertEqual(sorted(draw([both(1, 1), low, pinnacle, missing], rule=V5).home_team), ['Home 1', 'Home 3'])
        live = ms.live_research_fill()
        if live is not None:  # null only when the master's floor is rolled back
            self.assertEqual(lp.load_config()['tiers']['outside_floor']['min_market_no_loss'], live)

    def test_another_offer_in_the_match_can_still_stand(self):
        rows = [both(1, 1), fill(2, cagey=0.70, line=0.25), fill(2, cagey=0.78, line=0.5)]
        self.assertEqual(list(draw(rows, rule=V5).market), ['Asian Handicap Home +0.25', 'Asian Handicap Home +0.50'])

    def test_a_run_may_fall_below_six_and_says_so(self):
        rows = [both(1, 1), backed(2, 2), both(3), backed(4), fill(5, cagey=0.60), fill(6, cagey=0.55)]
        frame, config = pd.DataFrame(rows), lp.load_config()
        out = draw(rows, rule=V5)
        info = lp.summary(out, frame, CLOCK, config, V5)
        self.assertEqual((len(out), info['version'], info['tiers'][lp.FLOOR]), (4, V5, 0.75))
        self.assertIn('only 4 qualifying picks', info['tiers']['short_reason'])
        before = lp.summary(draw(rows), frame, CLOCK, config, V4)
        self.assertEqual((before['version'], before['drawn']), (V4, 6))
        self.assertNotIn(lp.FLOOR, before['tiers'])

    def test_nothing_else_changes_where_no_pick_is_refused(self):
        rows = [both(1, 1), backed(2, 2), *[fill(i, cagey=0.75 + i / 100) for i in range(3, 14)]]
        old, new = draw(rows), draw(rows, rule=V5)
        pd.testing.assert_frame_equal(old.drop(columns='lucky_version'), new.drop(columns='lucky_version'))


class LineGroupTest(unittest.TestCase):
    """lucky-picks-v6: each tier split by line group, plus lines first."""

    def groups(self, rows, clock=CLOCK):
        return list(draw(rows, clock, rule=V6).lucky_draw_group)

    def six_groups(self, each=2):
        """`each` master picks in every draw group, the later groups with the higher scores."""
        kinds = [(both, 0.25), (backed, 0.5), (both, 0.0), (backed, -0.25), (fill, 1.0), (fill, -0.5)]
        return [make(10 * g + i, 10 * g + i + 1, cagey=0.76 + 0.03 * g + i / 1000, line=line)
                for g, (make, line) in enumerate(kinds) for i in range(each)]

    def test_plus_is_a_quarter_goal_or_more_for_the_backed_team(self):
        for side in ('Home', 'Away'):
            for line, expected in ((0.25, lp.PLUS), (0.5, lp.PLUS), (1.75, lp.PLUS), (0.0, lp.OTHER),
                                   (-0.25, lp.OTHER), (-1.5, lp.OTHER)):
                self.assertEqual(lp.line_group(offer(1, side=side, line=line)), expected, (side, line))
        self.assertIsNone(lp.line_group({'market': 'Home win'}))

    def test_each_pick_carries_its_groups(self):
        out = draw([both(1, 1, side='Away', line=0.75), backed(2, 2, line=0.0)], rule=V6)
        self.assertEqual(list(out.columns)[-2:], lp.LINE_COLUMNS)
        self.assertEqual(list(zip(out.lucky_tier, out.lucky_line_group, out.lucky_draw_group)),
                         [(lp.BOTH_AGREE, 'plus', 'Tier 1 plus'), (lp.CAGEY_BACKED, 'other', 'Tier 2 other')])
        self.assertFalse(set(lp.LINE_COLUMNS) & set(draw([both(1, 1)], rule=V5).columns))  # v5 as it was

    def test_the_six_groups_in_order_whatever_the_score(self):
        self.assertEqual(lp.load_config()['tiers']['line_order'][lp.ORDER], DRAW_ORDER)
        self.assertEqual(self.groups(self.six_groups(1)), DRAW_ORDER)
        self.assertEqual(self.groups(self.six_groups(2)), [g for g in DRAW_ORDER[:3] for _ in range(2)])

    def test_six_from_the_ten_best_of_the_first_group_with_picks(self):
        rows = ([backed(i, i, cagey=0.90 - i / 100) for i in range(1, 13)]  # Tier 2 plus: no Tier 1 plus pick
                + [both(i, i, cagey=0.95, line=0.0) for i in range(13, 17)])
        seen = set()
        for day in range(1, 29):
            out = draw(rows, f'2026-12-{day:02d}T06:00:00Z', rule=V6)
            self.assertEqual(set(out.lucky_draw_group), {'Tier 2 plus'})
            seen |= set(out.home_team)
        self.assertEqual(seen, {f'Home {i}' for i in range(1, 11)})

    def test_always_six_across_groups_and_a_later_pool_is_slots_plus_four(self):
        rows = ([both(1, 1), both(2, 2), backed(3, 3)]
                + [both(i, i, cagey=0.95 - i / 100, line=0.0) for i in range(4, 15)]
                + [fill(i, i, cagey=0.97) for i in (15, 16)])
        seen = set()
        for day in range(1, 29):
            out = draw(rows, f'2026-12-{day:02d}T06:00:00Z', rule=V6)
            self.assertEqual(list(out.lucky_draw_group), ['Tier 1 plus'] * 2 + ['Tier 2 plus'] + ['Tier 1 other'] * 3)
            self.assertEqual(list(out.lucky_draw_order), [1, 2, 3, 4, 5, 6])
            seen |= set(out.home_team[3:])
        self.assertEqual(seen, {f'Home {i}' for i in range(4, 11)})  # 3 slots + 4: the best seven

    def test_the_top_up_follows_the_same_order_after_the_master(self):
        rows = [fill(1, 1, line=-0.5), both(2, 2, line=0.0),
                fill(3, cagey=0.80, line=0.5), both(4, line=-0.25), backed(5), fill(6, cagey=0.74, line=0.5)]
        out = draw(rows, rule=V6)  # Home 6 is below the research-fill floor
        self.assertEqual(list(out.home_team), ['Home 2', 'Home 1', 'Home 5', 'Home 4', 'Home 3'])
        self.assertEqual(list(out.lucky_from), [lp.MASTER] * 2 + [lp.OUTSIDE] * 3)

    def test_a_match_outside_the_master_keeps_its_offer_in_the_earliest_group(self):
        rows = [both(1, 1), both(2, cagey=0.90, line=0.0), backed(2, cagey=0.72, line=0.5)]
        self.assertEqual(list(draw(rows, rule=V6).market)[1:], ['Asian Handicap Home +0.50'])
        self.assertEqual(list(draw(rows, rule=V5).market)[1:], ['Asian Handicap Home +0.00'])

    def test_the_draw_is_seeded_from_the_run(self):
        rows = [both(i, i, cagey=0.9 - i / 100) for i in range(1, 12)]
        frame = pd.DataFrame(rows)
        a = lp.draw(frame, CLOCK, rule=V6)
        b = lp.draw(frame.sample(frac=1, random_state=4), '2026-12-16T06:00:00Z', rule=V6)
        self.assertEqual(list(a.home_team), list(b.home_team))
        self.assertTrue(a.lucky_seed.eq(lp.seed(CLOCK, VERSION)).all())
        self.assertGreater(len({tuple(draw(rows, f'2026-12-{d:02d}T06:00:00Z', rule=V6).home_team)
                                for d in range(1, 11)}), 5)

    def test_one_line_group_draws_as_lucky_picks_v5(self):
        rows = [*[both(i, i) for i in range(1, 4)], *[backed(i, i, 0.75 + i / 100) for i in range(4, 15)]]
        old, new = draw(rows, rule=V5), draw(rows, rule=V6)
        pd.testing.assert_frame_equal(old.drop(columns='lucky_version'),
                                      new.drop(columns=['lucky_version', *lp.LINE_COLUMNS]))

    def test_the_summary_counts_the_groups(self):
        rows, config = [*self.six_groups(1), both(70, line=0.5)], lp.load_config()
        info = lp.summary(draw(rows, rule=V6), pd.DataFrame(rows), CLOCK, config, V6)
        self.assertEqual((info['version'], info['drawn'], info['tiers'][lp.FLOOR]), (V6, 6, 0.75))
        self.assertIn('plus lines first', info['status'])
        self.assertEqual(info['tiers']['draw_groups']['drawn'], dict.fromkeys(DRAW_ORDER, 1))
        self.assertEqual(info['tiers']['line_groups'], {'master': {'plus': 3, 'other': 3},
                                                       'outside_the_master': {'plus': 1, 'other': 0},
                                                       'drawn': {'plus': 3, 'other': 3}})
        self.assertEqual((info['picks'][0]['line_group'], info['picks'][0]['draw_group']), ('plus', 'Tier 1 plus'))
        before = lp.summary(draw(rows, rule=V5), pd.DataFrame(rows), CLOCK, config, V5)
        self.assertNotIn('draw_groups', before['tiers'])
        self.assertNotIn('line_group', before['picks'][0])


class WeightTest(unittest.TestCase):
    def weights(self, rows):
        config = lp.load_config()
        return lp.capped_weights([{**r, 'lucky_score': lp.score(r)} for r in rows], config)

    def test_score_times_the_heads_up_weight(self):
        rows = [both(1, cagey=0.80), both(2, cagey=0.75, heads_up_for='referee'),
                both(3, cagey=0.75, heads_up_for='travel')]
        self.assertEqual(self.weights(rows), [0.80, 1.50, 0.75])

    def test_never_more_than_three_times_another(self):
        rows = [both(1, cagey=0.60), both(2, cagey=0.95, heads_up_for='xi_value; referee')]
        self.assertEqual(self.weights(rows), [0.60, 1.80])  # 2.85 capped
        out = draw([both(i, i, cagey=0.95 - 0.03 * i, heads_up_for='xi_value; referee' if i % 2 else None)
                    for i in range(1, 11)])
        self.assertLessEqual(out.lucky_weight.max(), 3 * out.lucky_weight.min() + 1e-9)

    def test_heavier_picks_are_drawn_more_often(self):
        rows = [both(i, i, heads_up_for='xi_value; referee' if i == 1 else None) for i in range(1, 11)]
        counts = {r['home_team']: 0 for r in rows}
        for hour in range(300):
            for team in draw(rows, pd.Timestamp(CLOCK) + pd.Timedelta(hours=hour)).home_team:
                counts[team] += 1
        self.assertGreater(counts['Home 1'], max(v for k, v in counts.items() if k != 'Home 1'))
        self.assertGreater(min(counts.values()), 0)


class RuleTest(unittest.TestCase):
    """The run records its rule; runs without one replay under the earlier rules."""

    def test_live_rule_and_rollback(self):
        config = lp.load_config()
        self.assertEqual(config['live'], V13)  # v10 without its price-drift check (Paul, 22 Dec 2026)
        self.assertEqual(lp.live_rule(CLOCK, config, VERSION), V13)
        self.assertEqual(lp.live_rule(CLOCK, config, None), V13)  # a master with no rows records no version
        for earlier in (V12, V11, V10, V7, V6, V5, V4, 'lucky-picks-v3'):
            self.assertEqual(lp.live_rule(CLOCK, {**config, 'live': earlier}, VERSION), earlier)
        self.assertEqual(lp.live_rule(CLOCK, config, ms.VERSION_PREVIOUS_LIVE), 'lucky-picks-v2')

    def test_a_run_that_recorded_none_replays_as_before(self):
        frame = pd.DataFrame([both(i, i) for i in range(1, 9)])
        plain = lp.draw(frame, '2026-12-14T16:00:13Z')
        self.assertEqual(set(plain.lucky_version), {'lucky-picks-v3'})
        self.assertEqual(list(plain.columns), [*frame.columns, *lp.DRAW_COLUMNS])  # no tier column
        self.assertIsNone(lp.recorded({}))
        self.assertIsNone(lp.recorded({'lucky_picks': None}))
        with self.assertRaisesRegex(ValueError, 'does not match'):
            lp.draw(frame, CLOCK, rule='lucky-picks-v99')

    def test_config_is_checked(self):
        config = lp.load_config()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'c.json'
            for change, message in (({'live': 'other'}, 'Unknown live'),
                                    ({'tiers': {**config['tiers'], 'version': 'lucky-picks-v3'}}, 'own version'),
                                    ({'tiers': {**config['tiers'], 'max_weight_ratio': 0.5}}, 'weight cap'),
                                    ({'tiers': {**config['tiers'], 'outside_floor': {
                                        'version': V4, 'min_market_no_loss': 0.75}}}, 'own version'),
                                    ({'tiers': {**config['tiers'], 'outside_floor': {
                                        'version': V5, 'min_market_no_loss': 75}}}, 'probability'),
                                    ({'tiers': {**config['tiers'], 'line_order': {
                                        **config['tiers']['line_order'], 'version': V5}}}, 'own version'),
                                    ({'tiers': {**config['tiers'], 'line_order': {
                                        **config['tiers']['line_order'], lp.ORDER: DRAW_ORDER[:5]}}}, 'draw order')):
                path.write_text(json.dumps({**copy.deepcopy(config), **change}), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, message):
                    lp.load_config(path)

    def test_the_run_summary_records_it_and_the_reports_check_replays_it(self):
        import workflow_checks
        frame = pd.DataFrame([both(1, 1, cagey=0.812345678912345), backed(2, 2), fill(3), both(4)])
        run = {'generated_at_utc': CLOCK}
        with tempfile.TemporaryDirectory() as tmp:
            ms.lucky(frame, tmp, run)
            self.assertEqual(run['lucky_picks']['version'], V13)  # the live rule since 22 Dec 2026
            frame.to_csv(Path(tmp) / ms.FILE, index=False)
            written = pd.read_csv(Path(tmp) / ms.FILE, low_memory=False)
            workflow_checks.lucky_check(tmp, written, run)
            with self.assertRaisesRegex(ValueError, 'Lucky_Picks differ'):  # another rule than the one it drew by
                workflow_checks.lucky_check(tmp, written, {'generated_at_utc': CLOCK})
            right = (Path(tmp) / lp.FILE).read_bytes()
            for column, wrong in (('lucky_tier', lp.RESEARCH_FILL), ('lucky_draw_group', 'Tier 3 other')):
                (Path(tmp) / lp.FILE).write_bytes(right)
                lucky = pd.read_csv(Path(tmp) / lp.FILE)
                lucky.loc[0, column] = wrong
                lucky.to_csv(Path(tmp) / lp.FILE, index=False)
                with self.assertRaisesRegex(ValueError, 'Lucky_Picks differ'):
                    workflow_checks.lucky_check(tmp, written, run)

    def test_a_run_drawn_under_v5_or_v6_still_passes_the_reports_check(self):
        for rule in (V5, V6):
            with self.subTest(rule=rule):
                self.drawn_under(rule)

    def drawn_under(self, rule):
        import workflow_checks
        frame = pd.DataFrame([both(i, i, line=0.25 * (i % 3)) for i in range(1, 10)])
        run = {'generated_at_utc': CLOCK}
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(lp, 'load_config', return_value={**lp.load_config(), 'live': rule}):
            ms.lucky(frame, tmp, run)
            self.assertEqual(run['lucky_picks'], {'version': rule})
            frame.to_csv(Path(tmp) / ms.FILE, index=False)
            written = pd.read_csv(Path(tmp) / ms.FILE, low_memory=False)
            with mock.patch.object(lp, 'load_config', return_value=lp.load_config.return_value | {'live': V7}):
                workflow_checks.lucky_check(tmp, written, run)

    def test_a_failed_draw_records_nothing(self):
        run = {'generated_at_utc': CLOCK, 'lucky_picks': {'version': V4}}
        with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings(), \
                mock.patch.object(lp, 'write', side_effect=RuntimeError('boom')):
            warnings.simplefilter('ignore')
            ms.lucky(pd.DataFrame([both(1, 1)]), tmp, run)
        self.assertEqual(run, {'generated_at_utc': CLOCK})

    def test_the_weekly_review_draws_under_the_recorded_rule(self):
        import price_edge_tracking as pet
        frame = pd.DataFrame([both(1, 1), backed(2, 2), fill(3, cagey=0.70), both(4)])
        metas = []
        with tempfile.TemporaryDirectory() as tmp:
            for sha, summary in (('a' * 40, {'lucky_picks': {'version': V4}}), ('b' * 40, {}),
                                 ('c' * 40, {'lucky_picks': {'version': V5}})):
                folder = Path(tmp) / 'performance' / 'snapshots' / sha[:16]
                folder.mkdir(parents=True)
                frame.to_csv(folder / ms.FILE, index=False)
                (folder / 'selection_summary.json').write_text(json.dumps(summary), encoding='utf-8')
                metas.append(({'git_commit_sha': sha, 'captured_at_utc': '2026-12-16T06:10:00Z',
                               'generated_at_utc': '2026-12-16T06:00:00Z', 'sha256': {ms.FILE: 'x'}}, [], []))
            tiered = pet.frozen_lucky_picks(Path(tmp), metas[:1])
            plain = pet.frozen_lucky_picks(Path(tmp), metas[1:2])
            floored = pet.frozen_lucky_picks(Path(tmp), metas[2:])
        self.assertEqual(sorted(r['home_team'] for r in tiered), ['Home 1', 'Home 2', 'Home 3', 'Home 4'])
        self.assertEqual({r['lucky_version'] for r in tiered}, {V4})
        self.assertEqual(sorted(r['home_team'] for r in floored), ['Home 1', 'Home 2', 'Home 4'])  # fill at 70%
        self.assertEqual({r['lucky_version'] for r in floored}, {V5})
        self.assertEqual(sorted(r['home_team'] for r in plain), ['Home 1', 'Home 2'])
        self.assertNotIn('lucky_tier', plain[0])


class WorkbookTest(unittest.TestCase):
    def tab(self, rows):
        import excel_book as xb
        import predictions_workbook as pw
        from test_league_predictions_workbook import table
        with tempfile.TemporaryDirectory() as tmp:
            lp.write(pd.DataFrame(rows), tmp, CLOCK)
            files = mock.Mock(lucky=pd.read_csv(Path(tmp) / lp.FILE))
            book = xb.Book()
            pw.lucky_tab(book, files, 'r')
            path = Path(tmp) / 'book.xlsx'
            book.save(path)
            read = xb.read_workbook(path)
        return table(read, 'Lucky_Picks'), [str(v) for v in read['cells']['Lucky_Picks'].values()]

    def test_tier_and_score_beside_the_existing_columns(self):
        import master_readable
        with mock.patch.object(lp, 'load_config', return_value={**lp.load_config(), 'live': V8}):  # the top-up's tab
            (headers, rows), cells = self.tab([both(1, 1, cagey=0.81), backed(2, 2), fill(3, cagey=0.76),
                                               fill(4, cagey=0.66)])  # the last below the top-up floor
        self.assertEqual(headers, ['Draw order', 'Lucky tier', 'Line group', 'Draw group', 'Score (market no-loss)',
                                   'Flag', 'Why in this set', *master_readable.COLUMNS])
        self.assertEqual([(r['Line group'], r['Draw group']) for r in rows],
                         [('plus', f'Tier {n} plus') for n in (1, 2, 3)])
        self.assertTrue(any('plus lines first' in c for c in cells))
        self.assertEqual([r['Lucky tier'] for r in rows], list(lp.TIERS))
        self.assertAlmostEqual(float(rows[0]['Score (market no-loss)']), 0.81)
        self.assertAlmostEqual(float(rows[0]['Cagey no-loss']), 0.81)
        self.assertAlmostEqual(float(rows[0]['Research no-loss']), 0.81)
        self.assertEqual(rows[2]['Rank'], lp.OUTSIDE)
        self.assertTrue(any('only 3 qualifying picks' in c for c in cells))
        self.assertTrue(any('a research-list pick only with a market no-loss of at least 75%' in c for c in cells))

    def test_v9_shows_the_trebles_and_the_masters_picks_only(self):
        (headers, rows), cells = self.tab([both(1, 1, cagey=0.81), backed(2, 2), fill(3, cagey=0.76)])
        # lucky-picks-v9 (19 Dec 2026): only the columns that placing and following the bets need, bet by bet
        self.assertEqual(headers, ['Bet', 'Kickoff (UTC)', 'League', 'Home', 'Away', 'Market to bet', 'Price',
                                   'Score (market no-loss)', 'Draw group', 'Heads-up', 'Flag',
                                   'Why in this set'])
        self.assertFalse(set(headers) & {'Rank', 'Labels', 'Research no-loss', 'Lucky tier', 'Draw order'})
        self.assertEqual(sorted(r['Home'] for r in rows), ['Home 1', 'Home 2'])  # no top-up from outside the master
        self.assertEqual([r['Bet'] for r in rows], ['Double 1'] * 2)
        self.assertEqual({r['Draw group'] for r in rows}, {'Tier 1 plus', 'Tier 2 plus'})
        self.assertAlmostEqual(float(rows[[r['Home'] for r in rows].index('Home 1')]['Score (market no-loss)']), 0.81)
        self.assertTrue(any('up to 9 picks in 3 random trebles' in c for c in cells))
        # lucky-picks-v13, the live rule since 22 Dec 2026, draws as v10: no research-confirmed group, no drift text
        self.assertFalse(any('drifted' in c for c in cells))
        self.assertTrue(any('Draw groups in order: Research-backed, Tier 1 plus' in c for c in cells))
        self.assertFalse(any('Research-confirmed' in c for c in cells))
        self.assertTrue(any("only the master's picks, never topped up" in c for c in cells))
        self.assertTrue(any('Only 2 of 9: no other master pick qualified' in c for c in cells))

    def test_v9_freezes_through_the_away_column(self):
        import excel_book as xb
        import openpyxl
        import predictions_workbook as pw
        with tempfile.TemporaryDirectory() as tmp:
            lp.write(pd.DataFrame([both(1, 1, cagey=0.81), backed(2, 2)]), tmp, CLOCK)
            book = xb.Book()
            pw.lucky_tab(book, mock.Mock(lucky=pd.read_csv(Path(tmp) / lp.FILE)), 'r')
            path = Path(tmp) / 'book.xlsx'
            book.save(path)
            sheet = openpyxl.load_workbook(path)['Lucky_Picks']
        # Paul, 20 Dec 2026: the header row and Bet, Kickoff, League, Home and Away stay in view (was through Home)
        self.assertEqual([sheet.cell(4, c).value for c in range(1, 6)],
                         ['Bet', 'Kickoff (UTC)', 'League', 'Home', 'Away'])
        self.assertEqual(sheet.freeze_panes, 'F5')

    def test_a_run_drawn_under_v5_keeps_its_tab(self):
        with mock.patch.object(lp, 'load_config', return_value={**lp.load_config(), 'live': V5}):
            (headers, _), cells = self.tab([both(1, 1), backed(2, 2)])
        self.assertEqual(headers[:3], ['Draw order', 'Lucky tier', 'Score (market no-loss)'])
        self.assertNotIn('Draw group', headers)
        self.assertFalse(any('plus line' in c for c in cells))

    def test_a_full_set_says_nothing_of_a_shortage(self):
        (_, rows), cells = self.tab([both(i, i) for i in range(1, 11)])
        self.assertEqual(len(rows), 9)  # lucky-picks-v9: nine picks, three trebles
        self.assertFalse(any('qualifying pick' in c for c in cells))


class ReviewTest(unittest.TestCase):
    def graded(self, n, tier, start=0, losses=0):
        statuses = ['LOST'] * losses + ['WON'] * (n - losses)
        return [{**offer(start + i, 1), 'kickoff_utc': str(pd.Timestamp('2026-12-19T15:00:00Z')
                                                           + pd.Timedelta(weeks=i % 5)),
                 'lucky_tier': tier, 'lucky_score': 0.8, 'result_status': s,
                 'unit_profit': -1.0 if s == 'LOST' else 0.5, 'snapshot_generated_utc': '2026-12-16T06:00:00Z'}
                for i, s in enumerate(statuses)]

    def review(self, first, second, master=(), scoreboard=None):
        lucky = pd.DataFrame(self.graded(first, lp.BOTH_AGREE, losses=first // 10)
                             + self.graded(second, lp.CAGEY_BACKED, 1000, losses=second // 5))
        return lr.review(*lr.tagged(lucky, pd.DataFrame(list(master))), scoreboard)

    def test_not_due_until_both_tiers_have_150(self):
        info = self.review(200, 149)
        self.assertFalse(info['due'])
        self.assertIsNone(info['differences'])
        self.assertEqual(lr.alert({lr.KEY: info}), [])

    def test_due_with_the_difference_and_intervals(self):
        info = self.review(150, 150)
        self.assertTrue(info['due'])
        no_loss, profit = info['differences']['no_loss'], info['differences']['profit']
        self.assertAlmostEqual(no_loss['difference'], 0.10)  # both agree minus cagey-backed: 90% against 80%
        self.assertAlmostEqual(profit['difference'], 0.15)
        self.assertLessEqual(no_loss['low'], no_loss['difference'])
        self.assertGreaterEqual(no_loss['high'], no_loss['difference'])
        text = lr.alert({lr.KEY: info})[0]
        self.assertIn(lr.REVIEW_DUE, text)
        self.assertIn('+10.0 points', text)
        self.assertIn('Nothing switches automatically', text)
        self.assertFalse(info['automatic_production_change'])

    def by_line(self, plus, other, scoreboard=None, master=()):
        """Graded v6 picks: `plus` in Tier 1 plus (one in ten lost), `other` in Tier 1 other (one in five lost)."""
        mark = lambda rows, line: [{**r, 'lucky_line_group': line, 'lucky_draw_group': f'Tier 1 {line}'} for r in rows]
        rows = (mark(self.graded(plus, lp.BOTH_AGREE, losses=plus // 10), 'plus')
                + mark(self.graded(other, lp.BOTH_AGREE, 1000, losses=other // 5), 'other')
                + self.graded(3, lp.CAGEY_BACKED, 2000))  # drawn under v4 or v5: in the tier table only
        info = lr.review(*lr.tagged(pd.DataFrame(rows), pd.DataFrame(list(master))), scoreboard)
        return info, info['plus_lines']

    def master(self, plus, other, before=0):
        """Graded master picks on +0.25 (one in ten lost) and AH 0 / -0.25 (one in five lost), the first `before` of
        each from a run before the change, and five home wins, which are in neither group."""
        rows = []
        for n, start, lines_, losses in ((plus, 3000, (0.25,), plus // 10), (other, 4000, (0.0, -0.25), other // 5)):
            for i, r in enumerate(self.graded(n, None, start, losses)):
                rows.append({**r, 'market': f'Asian Handicap Home {lines_[i % len(lines_)]:+.2f}',
                             'snapshot_generated_utc': f"2026-12-{'14' if i < before else '17'}T06:00:00Z"})
        return rows + [{**r, 'market': 'Home win'} for r in self.graded(5, None, 5000)]

    def test_the_plus_line_review_waits_for_150_master_picks_in_each_group(self):
        for plus, other in ((149, 200), (200, 149), (0, 0)):
            info, found = self.by_line(200, 200, master=self.master(plus, other))  # Lucky picks never trigger it
            self.assertFalse(found['due'])
            self.assertIsNone(found['differences'])
            self.assertEqual(lr.alert({lr.KEY: info}), [])
            self.assertIn('review at 150 in each group', found['message'])

    def test_a_due_review_compares_the_masters_groups(self):
        info, plus = self.by_line(0, 0, master=self.master(190, 190, before=40))
        self.assertTrue(plus['due'])
        self.assertFalse(info['due'])  # the tier review is a separate one
        no_loss, profit = plus['differences']['no_loss'], plus['differences']['profit']
        # The new picks only: the 40 oldest of each group hold its losses (19 and 38), so none is left to lose.
        self.assertAlmostEqual(no_loss['difference'], 0.0)
        self.assertAlmostEqual(profit['difference'], 0.0)
        self.assertEqual((no_loss['n_first'], no_loss['n_second']), (150, 150))
        every = plus['master_line_groups_all']
        self.assertAlmostEqual(every['plus']['no_loss_rate'], 0.9)
        self.assertAlmostEqual(every['other']['no_loss_rate'], 0.8)
        text = lr.alert({lr.KEY: info})
        self.assertEqual(len(text), 2)
        self.assertIn('LUCKY PLUS-LINE REVIEW DUE', text[0])
        self.assertIn('150 graded plus-line and 150 graded other-line picks from runs since 16 Dec 2026', text[0])
        self.assertIn('Plus minus other: no-loss rate +0.0 points (95% interval', text[0])
        self.assertIn('Nothing switches automatically', text[0])
        self.assertFalse(plus['automatic_production_change'])

    def test_the_difference_is_plus_minus_other(self):
        _, plus = self.by_line(0, 0, master=self.master(150, 150))
        no_loss, profit = plus['differences']['no_loss'], plus['differences']['profit']
        self.assertAlmostEqual(no_loss['difference'], 0.10)  # 90% against 80%
        self.assertAlmostEqual(profit['difference'], 0.15)
        self.assertTrue(no_loss['low'] <= no_loss['difference'] <= no_loss['high'])

    def test_picks_from_before_the_change_never_trigger_it(self):
        for plus, other in ((300, 300), (150, 300), (300, 150)):  # 149 or fewer new picks in one group at least
            info, found = self.by_line(0, 0, master=self.master(plus, other, before=151))
            self.assertFalse(found['due'])
            self.assertEqual(lr.alert({lr.KEY: info}), [])
            self.assertEqual({k: v['graded'] for k, v in found['master_line_groups'].items()},
                             {'plus': max(0, plus - 151), 'other': max(0, other - 151)})
            self.assertEqual({k: v['graded'] for k, v in found['master_line_groups_all'].items()},
                             {'plus': plus, 'other': other})

    def test_a_run_generated_at_the_change_counts(self):
        rows = [{**r, 'snapshot_generated_utc': when} for r, when in
                zip(self.master(2, 0)[:2], ('2026-12-15T23:59:59Z', '2026-12-16T00:00:00Z'))]
        _, plus = self.by_line(0, 0, master=rows)
        self.assertEqual(plus['master_line_groups']['plus']['graded'], 1)
        self.assertEqual(plus['master_line_groups_all']['plus']['graded'], 2)

    def test_the_masters_picks_by_line_group_with_intervals(self):
        block = {'n': 9, 'mean': 0.012, 'low': -0.01, 'high': 0.03}
        info, plus = self.by_line(10, 5, {'groups': {'master since the change: plus lines': {'raw_clv': block}}},
                                  self.master(20, 10))
        groups = plus['master_line_groups']
        self.assertEqual({k: v['graded'] for k, v in groups.items()}, {'plus': 20, 'other': 10})  # no home win
        self.assertEqual({k: v['picks'] for k, v in plus['line_groups'].items()}, {'plus': 10, 'other': 5})
        rate = groups['plus']['no_loss']
        self.assertTrue(rate['low'] <= rate['mean'] <= rate['high'])
        self.assertAlmostEqual(rate['mean'], 0.9)
        text = '\n'.join(lr.lines({lr.KEY: info}))
        self.assertRegex(text, r'\| plus \| 20 \| 20 \| 90\.0% \([\d.]+ to [\d.]+\) \| 80\.0% \(\+10\.0\) \| \+35\.0% '
                               r'\([-+][\d.]+ to [-+][\d.]+\) \| \+1\.2% \(-1\.0 to \+3\.0\), n=9 \|')
        heads = ['| Lucky line group |', "| master's picks since 2026-12-16 |",
                 "| master's picks, all history (includes the picks the rule was chosen on) |", '| Lucky draw group |']
        places = [text.index(h) for h in heads]
        self.assertEqual(places, sorted(places))

    def test_a_master_pick_can_carry_both_tags(self):
        lucky = pd.DataFrame(self.graded(1, lp.BOTH_AGREE))
        _, master = lr.tagged(lucky, pd.DataFrame(self.master(1, 1)))
        self.assertEqual(master[lr.GROUP].iloc[0], 
                         ('master: plus lines', 'master since the change: plus lines', lr.OTHERS))
        self.assertEqual(master[lr.GROUP].iloc[1], 
                         ('master: other lines', 'master since the change: other lines', lr.OTHERS))
        self.assertEqual(master[lr.GROUP].iloc[2], (lr.OTHERS,))  # a home win

    def test_line_and_draw_groups_beside_the_tier_table(self):
        block = {'n': 3, 'mean': 0.012, 'low': None, 'high': None}
        closes = {'raw_clv': block, 'clv': {**block, 'mean': -0.02}}
        info, plus = self.by_line(10, 5, {'groups': {'Lucky: plus lines': closes, 'Lucky: Tier 1 plus': closes}})
        self.assertEqual(info['groups'][lp.BOTH_AGREE]['picks'], 15)
        self.assertEqual({k: v['picks'] for k, v in plus['line_groups'].items()}, {'plus': 10, 'other': 5})
        self.assertEqual(list(plus['draw_groups']), [lp.RESEARCH_BACKED, *DRAW_ORDER, lp.FILL])  # lucky-picks-v9's
        text = '\n'.join(lr.lines({lr.KEY: info}))
        figures = '| 10 | 10 | 90.0% | 80.0% (+10.0) | +35.0% | +1.2%, n=3 | -2.0%, n=3 |'
        self.assertIn(f'| plus {figures}', text)
        self.assertIn(f'| Tier 1 plus {figures}', text)
        self.assertIn('| Tier 3 other | 0 | 0 |', text)

    def test_the_scoreboard_takes_several_groups_per_pick(self):
        import clv_scoreboard as sb
        blank = {'week': None, 'clv': None, 'raw_clv': None, 'line_history_move': None, 'fixture_key': 'x',
                 'close_ah_overround': None, 'probability_change_points': None, 'locked_holdouts': []}
        groups = sb.group_figures([{**blank, 'clv_group': ('a', 'b')}, {**blank, 'clv_group': 'b'},
                                   {**blank, 'clv_group': None}])
        self.assertEqual({k: v['graded_picks'] for k, v in groups.items()}, {'a': 1, 'b': 2})

    def test_the_masters_other_picks_and_the_closing_figures(self):
        def own(i, when):
            return {**offer(i, 1), 'kickoff_utc': '2026-12-19T15:00:00Z', 'result_status': 'WON', 'unit_profit': 0.5,
                    'snapshot_generated_utc': when}
        master = [own(0, '2026-12-16T06:00:00Z'), own(500, '2026-12-16T06:00:00Z'), own(501, '2026-12-14T06:00:00Z')]
        block = {'n': 3, 'mean': 0.012, 'low': None, 'high': None}
        info = self.review(5, 0, master, {'groups': {'Lucky: both agree': {'raw_clv': block, 'clv': block}}})
        self.assertEqual(info['groups'][lr.OTHERS]['picks'], 1)  # not the Lucky match, not the earlier run
        lines = '\n'.join(lr.lines({lr.KEY: info}))
        self.assertIn('| both agree | 5 | 5 | 100.0% | 80.0% (+20.0) | +50.0% | +1.2%, n=3 | +1.2%, n=3 |', lines)
        self.assertEqual(lr.lines({}), [])

    def test_earlier_rules_and_empty_weeks(self):
        plain = pd.DataFrame(self.graded(3, None)).drop(columns=['lucky_tier', 'lucky_score'])
        for lucky in (plain, pd.DataFrame()):
            info = lr.review(*lr.tagged(lucky, pd.DataFrame()))
            self.assertEqual(info['groups'][lp.BOTH_AGREE]['picks'], 0)
            self.assertFalse(info['due'])
            self.assertTrue(lr.lines({lr.KEY: info}))

    def test_tagging_leaves_the_graded_frames_alone(self):
        lucky, master = pd.DataFrame(self.graded(2, lp.BOTH_AGREE)), pd.DataFrame(self.graded(2, None, 50))
        before = list(lucky.columns), list(master.columns)
        lr.tagged(lucky, master)
        self.assertEqual((list(lucky.columns), list(master.columns)), before)


if __name__ == '__main__':
    unittest.main()
