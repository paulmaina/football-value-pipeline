"""The master market ratio (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 1): a candidate, not live.

10 Asian handicap and 5 home win / away win / 1X / X2 picks, filled across groups only with safe or fill picks, behind
master_shortlist_config.json `market_ratio` ("off" live: every output byte-identical)."""
from __future__ import annotations

import contextlib
import json
import random
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import pandas as pd

import master_reconciliation as mr
import master_shortlist as ms

TOL = 1e-9
RULE = ms.load_config()['market_ratio_rule']


def offer(match, group, no_loss, profit=None, odds=1.6, line=0.5, market=None, **extra):
    """A classified, nominated, executable offer as select() and select_ratio() read it."""
    profit = no_loss if profit is None else profit
    safe = no_loss is not None and no_loss + TOL >= 0.75
    market = market or (f'Asian Handicap Home {line:+.2f}' if group == 'ah' else 'Home win')
    return {'_match': match, 'new_master_group': 'included' if safe else 'left_out',
            'ranking_no_loss_probability': no_loss, 'ranking_profit_probability': profit,
            'offered_decimal_odds': odds, 'market': market, 'handicap_side': 'home',
            'handicap_line': line if group == 'ah' else None, 'kickoff_utc': '2026-12-08', 'league': 'L',
            'home_team': match, 'away_team': 'x', 'left_out_reason': None if safe else 'in between (not safe)',
            'new_master_labels': None, 'risky_fill': False, 'new_master_nominated': True,
            'new_master_executable': True, **extra}


def ratio(rows):
    return mr.select_ratio(rows, RULE)


def picks(rows):
    chosen = [r for r in rows if r['new_master_decision'] == 'SHORTLISTED']
    return sorted(chosen, key=lambda r: r['new_master_rank'])


def by_slot(rows):
    out = {g: 0 for g in mr.RATIO_GROUPS}
    for r in picks(rows):
        out[r['market_ratio_slot']] += 1
    return out


def summary(rows):
    return mr.ratio_summary(pd.DataFrame(rows), RULE, match_key=lambda r: r['_match'])


class RuleTest(unittest.TestCase):
    def test_the_committed_switch_is_on_and_the_rule_is_written(self):
        # Released by Paul on 7 Dec 2026 (ratio_release); rolling back is market_ratio "off".
        config = ms.load_config()
        self.assertEqual(config['market_ratio'], 'on')
        self.assertEqual(ms.market_ratio(), RULE)
        self.assertEqual(RULE['version'], mr.RATIO_VERSION)
        self.assertEqual(RULE['slots'], {'asian_handicap': 10, 'other': 5})
        self.assertEqual(RULE['cross_fill_tiers'], ['safe', 'fill'])
        self.assertIn('Paul, 7 Dec 2026', RULE['decided'])
        self.assertEqual(sum(RULE['slots'].values()), mr.load_config()['target_fixtures'])

    def test_switch_values(self):
        for value, expected in (('on', RULE), ('off', None)):
            with switched_ratio(value):
                self.assertEqual(ms.market_ratio(), expected)
        with switched_ratio('maybe'), self.assertRaises(ValueError):
            ms.market_ratio()

    def test_groups(self):
        for market in ('Asian Handicap Home +0.00', 'Asian Handicap Away -0.50', 'Asian Handicap Home +0.50',
                       'Asian Handicap Away +2.25'):
            self.assertEqual(mr.ratio_group({'market': market}), 'asian_handicap')
        for market in mr.RATIO_OTHER_MARKETS:
            self.assertEqual(mr.ratio_group({'market': market}), 'other')
        for market in ('Over 1.5', 'Double Chance 12', 'Draw', None):
            self.assertIsNone(mr.ratio_group({'market': market}))

    def test_risky_fill_can_never_fill_across_groups(self):
        with self.assertRaises(ValueError):
            mr.select_ratio([], {**RULE, 'cross_fill_tiers': ['safe', 'fill', 'risky fill']})


class SplitTest(unittest.TestCase):
    def test_split_10_5(self):
        rows = ([offer(f'a{i:02}', 'ah', 0.95 - i / 100) for i in range(12)]
                + [offer(f'o{i:02}', 'other', 0.94 - i / 100) for i in range(8)])
        ratio(rows)
        self.assertEqual(by_slot(rows), {'asian_handicap': 10, 'other': 5})
        self.assertEqual([r['new_master_rank'] for r in picks(rows)], list(range(1, 16)))
        self.assertFalse(any(r['market_ratio_cross_fill'] for r in picks(rows)))
        left = [r for r in rows if r['new_master_decision'] != 'SHORTLISTED']
        self.assertEqual({r['_match'] for r in left}, {'a10', 'a11', 'o05', 'o06', 'o07'})
        self.assertTrue(all(r['new_master_decision'] == 'BEYOND_TARGET' and 'group full' in r['new_master_reason']
                            for r in left))
        info = summary(rows)
        self.assertTrue(info['all_slots_filled'])
        self.assertEqual(info['filled_across_groups'], 0)
        self.assertEqual(info['groups']['asian_handicap']['empty'], 0)

    def test_picks_are_ranked_in_todays_order(self):
        rows = ([offer(f'a{i:02}', 'ah', 0.95 - i / 50) for i in range(12)]
                + [offer(f'o{i:02}', 'other', 0.96 - i / 50) for i in range(8)])
        ratio(rows)
        chances = [r['ranking_no_loss_probability'] for r in picks(rows)]
        self.assertEqual(chances, sorted(chances, reverse=True))

    def test_when_no_group_binds_it_is_todays_master(self):
        rows = ([offer(f'a{i}', 'ah', 0.9 - i / 100) for i in range(8)]
                + [offer(f'o{i}', 'other', 0.85 - i / 100) for i in range(4)]
                + [offer(f'f{i}', 'ah', 0.6, 0.55 - i / 100) for i in range(2)]
                + [offer('r0', 'other', 0.45)])
        today = [dict(r) for r in rows]
        mr.select(today, 15)
        ratio(rows)
        key = lambda f: [(r['_match'], r['market'], r['new_master_rank'], r['new_master_tier']) for r in picks(f)]
        self.assertEqual(key(rows), key(today))
        self.assertEqual(len(picks(rows)), 15)

    def test_deterministic_whatever_the_row_order(self):
        base = ([offer(f'a{i:02}', 'ah', 0.95 - i / 100) for i in range(13)]
                + [offer(f'o{i:02}', 'other', 0.92 - i / 100) for i in range(3)]
                + [offer(f'b{i:02}', 'ah', 0.88, odds=1.5 + i / 10) for i in range(3)])  # equal chances: odds decide
        expected = None
        for seed in range(6):
            rows = [dict(r) for r in base]
            random.Random(seed).shuffle(rows)
            ratio(rows)
            got = [(r['_match'], r['new_master_rank'], r['market_ratio_slot']) for r in picks(rows)]
            expected = expected or got
            self.assertEqual(got, expected)


class ShortGroupTest(unittest.TestCase):
    def test_asian_handicap_group_short(self):
        rows = ([offer(f'a{i}', 'ah', 0.9 - i / 100) for i in range(6)]
                + [offer(f'o{i:02}', 'other', 0.86 - i / 100) for i in range(12)])
        ratio(rows)
        chosen = picks(rows)
        self.assertEqual(len(chosen), 15)
        self.assertEqual(by_slot(rows), {'asian_handicap': 10, 'other': 5})
        cross = [r for r in chosen if r['market_ratio_cross_fill']]
        self.assertEqual(len(cross), 4)
        self.assertTrue(all(r['market_ratio_group'] == 'other' and r['market_ratio_slot'] == 'asian_handicap'
                            for r in cross))
        # The other group's best five took its own slots; the next four filled the handicap slots.
        own = [r['_match'] for r in chosen if r['market_ratio_slot'] == 'other']
        self.assertEqual(own, ['o00', 'o01', 'o02', 'o03', 'o04'])
        self.assertEqual(sorted(r['_match'] for r in cross), ['o05', 'o06', 'o07', 'o08'])
        self.assertEqual(summary(rows)['groups']['asian_handicap']['filled_across_groups'], 4)

    def test_other_group_short(self):
        rows = ([offer(f'a{i:02}', 'ah', 0.95 - i / 100) for i in range(14)]
                + [offer(f'o{i}', 'other', 0.8 - i / 100) for i in range(2)])
        ratio(rows)
        self.assertEqual(by_slot(rows), {'asian_handicap': 10, 'other': 5})
        cross = [r for r in picks(rows) if r['market_ratio_cross_fill']]
        self.assertEqual(sorted(r['_match'] for r in cross), ['a10', 'a11', 'a12'])
        info = summary(rows)
        self.assertEqual(info['groups']['other']['filled_by_own_group'], 2)
        self.assertEqual(info['groups']['other']['filled_across_groups'], 3)
        self.assertEqual(info['filled_across_groups'], 3)

    def test_fill_tier_may_cross_risky_fill_may_not(self):
        rows = ([offer(f'a{i:02}', 'ah', 0.9 - i / 100) for i in range(10)]
                + [offer('o0', 'other', 0.8)]
                + [offer('a10', 'ah', 0.6, 0.55)]                       # fill tier: may cross
                + [offer(f'a{i}', 'ah', 0.45, 0.4 - i / 100) for i in range(11, 14)])  # risky fill: may not
        ratio(rows)
        cross = [r for r in picks(rows) if r['market_ratio_cross_fill']]
        self.assertEqual([(r['_match'], r['new_master_tier']) for r in cross], [('a10', 'fill')])
        self.assertEqual(by_slot(rows), {'asian_handicap': 10, 'other': 2})
        risky = [r for r in rows if r['_match'] in ('a11', 'a12', 'a13')]
        self.assertTrue(all(r['new_master_decision'] == 'BEYOND_TARGET' for r in risky))
        self.assertTrue(all('risky fill: not good enough to fill' in r['new_master_reason'] for r in risky))
        info = summary(rows)
        self.assertEqual(info['groups']['other']['empty'], 3)
        self.assertEqual(info['groups']['other']['empty_reason'], mr.RATIO_EMPTY_REASONS[0])
        self.assertFalse(info['all_slots_filled'])

    def test_risky_fill_still_takes_its_own_groups_slot(self):
        rows = ([offer(f'a{i}', 'ah', 0.9 - i / 100) for i in range(3)]
                + [offer(f'r{i}', 'ah', 0.45, 0.4 - i / 100) for i in range(2)]
                + [offer(f'o{i}', 'other', 0.8 - i / 100) for i in range(5)])
        ratio(rows)
        risky = [r for r in picks(rows) if r['new_master_tier'] == 'risky fill']
        self.assertEqual(sorted(r['_match'] for r in risky), ['r0', 'r1'])
        self.assertTrue(all(r['risky_fill'] and r['market_ratio_slot'] == 'asian_handicap' for r in risky))
        self.assertTrue(all('risky fill' in r['new_master_labels'] for r in risky))

    def test_both_groups_short(self):
        rows = ([offer(f'a{i}', 'ah', 0.9 - i / 100) for i in range(3)]
                + [offer(f'o{i}', 'other', 0.8 - i / 100) for i in range(2)])
        ratio(rows)
        self.assertEqual(by_slot(rows), {'asian_handicap': 3, 'other': 2})
        info = summary(rows)
        self.assertEqual(info['picks'], 5)
        self.assertEqual((info['groups']['asian_handicap']['empty'], info['groups']['other']['empty']), (7, 3))
        self.assertEqual(info['groups']['asian_handicap']['empty_reason'], mr.RATIO_EMPTY_REASONS[1])
        self.assertEqual(info['groups']['other']['empty_reason'], mr.RATIO_EMPTY_REASONS[1])
        self.assertEqual(info['filled_across_groups'], 0)


class BothGroupsOneMatchTest(unittest.TestCase):
    def test_best_offer_in_a_full_group_uses_the_other_group(self):
        rows = ([offer(f'a{i:02}', 'ah', 0.97 - i / 100) for i in range(10)]
                + [offer('m', 'ah', 0.86, line=1.0), offer('m', 'other', 0.84, market='Double Chance 1X')]
                + [offer(f'o{i}', 'other', 0.8 - i / 100) for i in range(6)])
        ratio(rows)
        m = [r for r in rows if r['_match'] == 'm']
        handicap, double = (next(r for r in m if r['market_ratio_group'] == g) for g in mr.RATIO_GROUPS)
        self.assertEqual(handicap['new_master_decision'], 'NOT_SELECTED')
        self.assertEqual(handicap['new_master_reason'], 'another offer chosen for this match')
        self.assertEqual(double['new_master_decision'], 'SHORTLISTED')
        self.assertEqual(double['market_ratio_slot'], 'other')
        self.assertFalse(double['market_ratio_cross_fill'])
        self.assertEqual(sum(r['_match'] == 'm' for r in picks(rows)), 1)  # never two picks per match
        self.assertEqual(by_slot(rows), {'asian_handicap': 10, 'other': 5})

    def test_best_offer_taken_when_its_group_has_room(self):
        rows = [offer('m', 'ah', 0.86, line=1.0), offer('m', 'other', 0.84)]
        ratio(rows)
        self.assertEqual([r['market'] for r in picks(rows)], ['Asian Handicap Home +1.00'])
        self.assertEqual(rows[1]['new_master_reason'], 'another offer chosen for this match')

    def test_the_other_group_offer_competes_at_its_own_place(self):
        # m's other-group offer is only fill tier: the five safe other-group picks rank ahead and take the slots.
        rows = ([offer(f'a{i:02}', 'ah', 0.97 - i / 100) for i in range(10)]
                + [offer('m', 'ah', 0.86), offer('m', 'other', 0.6, 0.58)]
                + [offer(f'o{i}', 'other', 0.8 - i / 100) for i in range(5)])
        ratio(rows)
        self.assertNotIn('m', [r['_match'] for r in picks(rows)])
        m_other = next(r for r in rows if r['_match'] == 'm' and r['market_ratio_group'] == 'other')
        self.assertEqual((m_other['new_master_step'], m_other['new_master_decision']), (2, 'BEYOND_TARGET'))


class IneligibleMarketTest(unittest.TestCase):
    def test_other_markets_are_not_eligible_and_counted(self):
        rows = [offer('a0', 'ah', 0.9), offer('o0', 'other', 0.8), offer('x', 'other', 0.99, market='Over 1.5'),
                offer('y', 'other', 0.7, market='Over 1.5', new_master_executable=False)]
        ratio(rows)
        self.assertEqual({r['_match'] for r in picks(rows)}, {'a0', 'o0'})
        x = rows[2]
        self.assertEqual((x['new_master_decision'], x['new_master_reason']), ('NOT_SELECTED', mr.RATIO_INELIGIBLE))
        self.assertEqual(rows[3]['new_master_decision'], 'NOT_EXECUTABLE')
        info = summary(rows)['ineligible_market_offers']
        self.assertEqual(info, {'nominated': 2, 'executable_under_todays_rule': 1, 'by_market': {'Over 1.5': 2}})

    def test_never_picks_an_unnominated_or_unexecutable_offer(self):
        rows = [offer('a0', 'ah', 0.95, new_master_nominated=False), offer('a1', 'ah', 0.94, new_master_executable=False),
                offer('a2', 'ah', 0.8)]
        ratio(rows)
        self.assertEqual([r['_match'] for r in picks(rows)], ['a2'])
        self.assertEqual(rows[0]['new_master_reason'], 'not nominated by either list')


@contextlib.contextmanager
def switched_ratio(value, live='previous', drop=False):
    """The committed master config with live set and market_ratio set to `value` (or removed: the config before the
    ratio existed)."""
    config = json.loads(ms.CONFIG.read_text(encoding='utf-8'))
    config['live'] = live
    if drop:
        config.pop('market_ratio')
        config.pop('market_ratio_rule')
    else:
        config['market_ratio'] = value
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'master_shortlist_config.json'
        path.write_text(json.dumps(config), encoding='utf-8')
        with mock.patch.object(ms, 'CONFIG', path):
            yield


class LivePathTest(unittest.TestCase):
    """On a real frozen forecast: the switch "off" writes exactly the files of a config without the ratio; "on" records
    its version, columns and summary and replays from what the run recorded."""

    @classmethod
    def setUpClass(cls):
        from test_master_reconciliation import production_run
        cls.predictions, cls.decisions, cls.summary = production_run()

    def refresh(self, **switch):
        with tempfile.TemporaryDirectory() as tmp, switched_ratio(**switch), warnings.catch_warnings():
            warnings.simplefilter('ignore')
            run = json.loads(json.dumps(self.summary))
            ms.refresh(self.decisions, tmp, run, self.predictions)
            files = {p.name: p.read_bytes() for p in sorted(Path(tmp).iterdir())}
        return files, run

    def test_switch_off_is_byte_identical(self):
        before, run_before = self.refresh(value=None, drop=True)
        after, run_after = self.refresh(value='off')
        self.assertEqual(before, after)
        self.assertEqual(json.dumps(run_before, sort_keys=True, default=str),
                         json.dumps(run_after, sort_keys=True, default=str))
        self.assertNotIn('market_ratio', run_after['master_shortlist'])
        self.assertNotIn('market_ratio_group', after[ms.FILE].split(b'\n', 1)[0].decode())

    def test_switch_on_records_the_ratio_and_replays(self):
        files, run = self.refresh(value='on')
        info = run['master_shortlist']
        self.assertEqual(info['version'], ms.VERSION_RATIO_LIVE)
        self.assertEqual(info['rule'], mr.VERSION)
        self.assertTrue(ms.is_previous_live(info))
        self.assertEqual(info['market_ratio']['version'], mr.RATIO_VERSION)
        self.assertEqual(ms.recorded_ratio(info), {k: RULE[k] for k in ('version', 'slots', 'cross_fill_tiers')})
        import io
        written = pd.read_csv(io.BytesIO(files[ms.FILE]), low_memory=False)
        at = list(written.columns).index('new_master_version') + 1
        self.assertEqual(list(written.columns[at:at + len(mr.RATIO_COLUMNS)]), mr.RATIO_COLUMNS)
        chosen = written.loc[written.new_master_decision.eq('SHORTLISTED')]
        self.assertTrue(chosen.market_ratio_slot.isin(mr.RATIO_GROUPS).all())
        self.assertTrue(chosen.new_master_version.eq(ms.VERSION_RATIO_LIVE).all())
        # The replay check's path: the run's recorded rule gives the same file.
        replayed, replayed_info = ms.previous_live(self.decisions, run.get('generated_at_utc'), self.predictions,
                                                   run.get('cagey_model_version'), ms.cagey_settings(run), None,
                                                   ms.recorded_ratio(info))
        self.assertTrue(ms.matches_new(written, replayed))
        self.assertEqual(json.loads(json.dumps(replayed_info, default=str)), info)
        # Without the recorded rule (a run that ran with the switch off) the replay is the plain previous master.
        plain, plain_info = ms.previous_live(self.decisions, run.get('generated_at_utc'), self.predictions,
                                             run.get('cagey_model_version'), ms.cagey_settings(run))
        self.assertNotIn('market_ratio', plain_info)
        self.assertEqual(plain_info['version'], ms.VERSION_PREVIOUS_LIVE)


if __name__ == '__main__':
    unittest.main()
