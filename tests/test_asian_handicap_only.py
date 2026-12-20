"""Asian-handicap-only pipeline (Paul, 14 Dec 2026; docs/plan.md Decisions, "Asian-handicap-only pipeline").

Both lists nominate Asian handicap lines only (cagey_correction_config.json excluded_markets), the master's picks are
all Asian handicap lines (it refuses any other market itself and never fills from one), Lucky_Picks draws six of the
master's Asian handicap picks (lucky-picks-v3), and the market ratio is retired. Earlier runs replay as they were.
Fixtures and temporary folders only: no test reads the latest live run."""
from __future__ import annotations

import json
import tempfile
import unittest
import warnings
from pathlib import Path

import pandas as pd

import decision_history
import lucky_picks
import master_reconciliation as mr
import master_shortlist as ms
import model_activity as ma
import price_edge_cagey_shortlist as v28
import price_edge_tracking as pet
from master_switch import switched
from offline_test_case import OfflineQuotePolicyTestCase

NON_AH = ['Home win', 'Away win', 'Double Chance 1X', 'Double Chance X2']
REPO = Path(__file__).resolve().parents[1]


class ConfigTest(unittest.TestCase):
    def test_both_lists_exclude_every_market_but_asian_handicap(self):
        excluded = v28.load_settings()['excluded_markets']
        # Minus quarter and half lines too since 20 Dec 2026 (tests/test_minus_split_lines.py)
        minus = [f'Asian Handicap {side} {line:+.2f}' for side in ('Home', 'Away')
                 for line in (-0.25, -0.5, -0.75, -1.25, -1.5, -1.75, -2.25, -2.5, -2.75, -3.25, -3.5, -3.75)]
        self.assertEqual(excluded, sorted(['Double Chance 12', 'Draw No Bet Away', 'Draw No Bet Home', 'Over 1.5',
                                           *NON_AH, *minus]))
        self.assertEqual(v28.excluded_groups(excluded), [v28.GROUP_WIN, v28.GROUP_DC, v28.GROUP_OVER_1_5])
        # Runs before it excluded fewer markets and keep exactly their groups.
        self.assertEqual(v28.excluded_groups(['Double Chance 12', 'Draw No Bet Away', 'Draw No Bet Home',
                                              'Over 1.5']), [v28.GROUP_OVER_1_5])

    def test_the_ratio_is_retired_and_the_master_is_asian_handicap_only(self):
        config = ms.load_config()
        for key in ('market_ratio', 'market_ratio_rule', 'ratio_release'):
            self.assertNotIn(key, config)
        self.assertEqual(config['live'], 'previous')
        self.assertIn('Paul, 14 Dec 2026', config['asian_handicap_only_release']['decided'])
        for name in ('frozen_ratio_baseline_picks', 'ratio_rollback', 'ratio_report', 'RATIO_BASELINE_GRADED_FILE'):
            self.assertFalse(hasattr(pet, name), name)
        self.assertFalse((REPO / 'football_output_v2' / 'performance' / 'price_edge_v27'
                          / 'master_shortlist_ratio_baseline_picks.csv').exists())

    def test_its_picks_continue_the_masters_graded_history(self):
        versions = pet.new_master_versions()
        for version in (ms.VERSION_PREVIOUS_LIVE, ms.VERSION_RATIO_LIVE, ms.VERSION_AH_LIVE):
            self.assertIn(version, versions)
        self.assertTrue(ms.is_previous_live({'version': ms.VERSION_AH_LIVE}))
        self.assertTrue(ms.recorded_ah_only({'version': ms.VERSION_AH_LIVE}))
        self.assertFalse(ms.recorded_ah_only({'version': ms.VERSION_RATIO_LIVE}))
        self.assertFalse(ms.recorded_ah_only(None))

    def test_the_performance_workbook_names_it(self):
        from performance_report_technical import release_status
        with tempfile.TemporaryDirectory() as tmp, switched('previous'):
            self.assertTrue(release_status(Path(tmp), 'master').startswith(
                'Live (previous master on Asian handicap lines only, the only master list; no shadow)'))


class ListsTest(OfflineQuotePolicyTestCase):
    """Both lists on one frozen fixture with and without the Asian-handicap-only exclusions."""

    def test_both_lists_nominate_asian_handicap_lines_only(self):
        from test_cagey_tier_v3 import SETTINGS, run, sample
        settings = {**SETTINGS, 'cagey_tier_rule': v28.TIER_RULE_MARKET_BASIS}
        row = sample()
        before, old_decisions, old_summary = run(row, settings={**settings, 'excluded_markets': ['Over 1.5']})
        # The live exclusions without the minus quarter and half lines of 20 Dec 2026, which change Asian handicap
        # nominations on purpose (tests/test_minus_split_lines.py).
        after, decisions, summary = run(row, settings={**settings, 'excluded_markets': [
            m for m in v28.load_settings()['excluded_markets'] if not m.startswith('Asian Handicap ')]})
        nominated = lambda d: d.loc[d.decision.eq('SHORTLISTED') | d.cagey_tier_decision.eq('SHORTLISTED')]
        self.assertTrue(nominated(old_decisions).market.isin(NON_AH).any())  # the fixture has non-AH nominations
        self.assertTrue(nominated(decisions).market.str.startswith('Asian Handicap ').all())
        self.assertFalse(after.market.isin(NON_AH).any())
        self.assertFalse(v28.cagey_tier_list(decisions).market.isin(NON_AH).any())
        excluded = decisions.loc[decisions.market.isin(NON_AH)]
        self.assertGreater(len(excluded), 0)  # still evaluated and kept, rejected before selection
        self.assertTrue(excluded.rejection_reasons.str.contains('market excluded').all())
        # The Asian handicap nominations and every probability are unchanged (one pick per fixture and group).
        key = ['market', 'offered_decimal_odds', 'decision', 'cagey_tier_decision']
        ah = lambda d: d.loc[d.market.str.startswith('Asian Handicap '), key].reset_index(drop=True)
        pd.testing.assert_frame_equal(ah(old_decisions), ah(decisions))
        pd.testing.assert_series_equal(old_decisions.corrected_p_profit, decisions.corrected_p_profit)
        for group in (v28.GROUP_WIN, v28.GROUP_DC, v28.GROUP_OVER_1_5):
            self.assertNotIn(group, summary['value_market_groups'])
            self.assertNotIn(group, summary['value_market_group_counts'])
        self.assertIn(v28.GROUP_WIN, old_summary['value_market_groups'])
        for market in NON_AH:
            self.assertNotIn(market, summary['eligible_markets'])


def offer(match, no_loss, market=None, line=-0.5, odds=1.6):
    safe = no_loss + 1e-9 >= 0.75
    return {'_match': match, 'new_master_group': 'included' if safe else 'left_out',
            'ranking_no_loss_probability': no_loss, 'ranking_profit_probability': no_loss,
            'offered_decimal_odds': odds, 'market': market or f'Asian Handicap Home {line:+.2f}',
            'handicap_side': 'home', 'handicap_line': line, 'kickoff_utc': '2026-12-15', 'league': 'L',
            'home_team': match, 'away_team': 'x', 'left_out_reason': None if safe else 'in between (not safe)',
            'new_master_labels': None, 'risky_fill': False, 'new_master_executable': True}


class MasterGuardTest(unittest.TestCase):
    def test_asian_handicap_lines(self):
        for market in ('Asian Handicap Home +0.00', 'Asian Handicap Away -0.50', 'Asian Handicap Home +0.50',
                       'Asian Handicap Away +2.25'):
            self.assertTrue(mr.asian_handicap({'market': market}), market)
        for market in (*NON_AH, 'Over 1.5', 'Double Chance 12', 'Draw No Bet Home', None):
            self.assertFalse(mr.asian_handicap({'market': market}), market)

    def test_a_short_list_stays_short_and_is_never_filled_from_another_market(self):
        rows = [offer(f'a{i}', 0.8 - i / 100) for i in range(9)]
        rows += [offer(f'w{i}', 0.99, market=NON_AH[i % 4]) for i in range(10)]
        rows.append(offer('a0', 0.995, market='Home win'))  # a better non-AH offer of a match with an AH offer
        self.assertEqual(mr.asian_handicap_only(rows), 11)
        mr.select(rows, 15)
        chosen = sorted((r for r in rows if r['new_master_decision'] == 'SHORTLISTED'),
                        key=lambda r: r['new_master_rank'])
        self.assertEqual([r['_match'] for r in chosen], [f'a{i}' for i in range(9)])
        self.assertTrue(all(mr.asian_handicap(r) for r in chosen))
        refused = [r for r in rows if not mr.asian_handicap(r)]
        self.assertTrue(all((r['new_master_decision'], r['new_master_reason']) == ('NOT_EXECUTABLE', mr.AH_ONLY_REASON)
                            for r in refused))
        frame = pd.DataFrame(rows)
        self.assertEqual(mr.ah_only_summary(frame)['refused_offers'], 11)

    def test_an_offer_already_blocked_keeps_its_reason(self):
        rows = [{**offer('w', 0.9, market='Home win'), 'new_master_executable': False,
                 'new_master_reason': 'bookmaker other than Pinnacle'}]
        mr.asian_handicap_only(rows)
        self.assertEqual(rows[0]['new_master_reason'], 'bookmaker other than Pinnacle')


class LiveMasterTest(unittest.TestCase):
    """On a real frozen forecast (Brighton v Brentford, 8 Nov 2026) with every market nominated as it was then."""

    @classmethod
    def setUpClass(cls):
        from test_master_reconciliation import production_run  # the lists as before 14 Dec 2026: Home win nominated
        cls.predictions, cls.decisions, cls.summary = production_run()

    def live(self, **kwargs):
        run = json.loads(json.dumps(self.summary))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            return ms.previous_live(self.decisions, run.get('generated_at_utc'), self.predictions,
                                    run.get('cagey_model_version'), ms.cagey_settings(run), None, **kwargs)

    def test_the_master_refuses_other_markets_and_replays(self):
        frame, info = self.live(ah_only=True)
        info = json.loads(json.dumps(info, default=str))
        self.assertEqual(info['version'], ms.VERSION_AH_LIVE)
        self.assertEqual(info['rule'], mr.VERSION)
        self.assertEqual(info['asian_handicap_only']['version'], mr.AH_ONLY_VERSION)
        chosen = frame.loc[frame.new_master_decision.eq('SHORTLISTED')]
        self.assertTrue(chosen.new_master_version.eq(ms.VERSION_AH_LIVE).all())
        self.assertTrue(all(mr.asian_handicap(r) for r in chosen.to_dict('records')))
        other = frame.loc[frame.market.isin(NON_AH)]
        self.assertTrue(other.new_master_decision.eq('NOT_EXECUTABLE').all())
        self.assertEqual(info['asian_handicap_only']['refused_offers'],
                         int(other.new_master_reason.eq(mr.AH_ONLY_REASON).sum()))
        replayed, replayed_info = self.live(ah_only=ms.recorded_ah_only(info))
        self.assertTrue(ms.matches_new(frame, replayed))
        self.assertEqual(json.loads(json.dumps(replayed_info, default=str)), info)
        self.assertEqual(list(frame.columns), list(self.live()[0].columns))  # no new column

    def test_the_live_release_writes_the_asian_handicap_only_master(self):
        with tempfile.TemporaryDirectory() as tmp, switched('previous'), warnings.catch_warnings():
            warnings.simplefilter('ignore')
            run = json.loads(json.dumps(self.summary))
            ms.refresh(self.decisions, tmp, run, self.predictions)
            self.assertEqual(run['master_shortlist']['version'], ms.VERSION_AH_LIVE)
            written = pd.read_csv(Path(tmp) / ms.FILE, low_memory=False)
        chosen = written.loc[written.new_master_decision.eq('SHORTLISTED')]
        self.assertTrue(chosen.market.str.startswith('Asian Handicap ').all())


class DecisionFileTest(unittest.TestCase):
    def test_the_manifest_names_the_file_else_the_stamp_window(self):
        frame = pd.DataFrame({'a': [1]})
        with tempfile.TemporaryDirectory() as tmp:
            history = Path(tmp) / 'shortlist_history'
            early = decision_history.write(frame, history, '20261207T100500000000Z')
            late = decision_history.write(frame, history, '20261207T101000000000Z')
            manifest = Path(tmp) / 'run_manifest.json'
            manifest.write_text(json.dumps({'sha256': {
                'shortlist_history/conservative_decisions_20261207T101000000000Z.csv': 'plain hash'}}))
            self.assertEqual(decision_history.recorded_for_run(history, manifest, '2026-12-07T10:00:00Z'), late)
            self.assertEqual(decision_history.recorded_for_run(history, None, '2026-12-07T10:00:00Z'), early)
            self.assertIsNone(decision_history.recorded_for_run(history, None, '2026-12-07T09:00:00Z'))
            self.assertIsNone(decision_history.recorded_for_run(history))


def master_rows(version, markets):
    return pd.DataFrame([{'kickoff_utc': f'2026-12-15T{12 + i % 8:02d}:00:00Z', 'league': 'EPL', 'home_team': f'H{i}',
                          'away_team': f'A{i}', 'market': market, 'market_to_bet': market,
                          'new_master_decision': 'SHORTLISTED', 'new_master_rank': i + 1,
                          'new_master_version': version,
                          'heads_up_for': 'xi_value' if i % 5 == 0 else None} for i, market in enumerate(markets)])


class LuckyTest(unittest.TestCase):
    def test_six_asian_handicap_picks_from_the_asian_handicap_only_master(self):
        config = lucky_picks.load_config()
        self.assertEqual(config['asian_handicap_only']['master_version'], ms.VERSION_AH_LIVE)
        master = master_rows(ms.VERSION_AH_LIVE, [f'Asian Handicap Home {i % 3:+.2f}' for i in range(15)])
        drawn = lucky_picks.draw(master, '2026-12-15T08:00:00Z', config)
        self.assertEqual(len(drawn), 6)
        self.assertTrue(drawn.lucky_version.eq('lucky-picks-v3').all())
        self.assertTrue(drawn.market.str.startswith('Asian Handicap ').all())
        self.assertEqual(list(drawn.lucky_draw_order), list(range(1, 7)))
        self.assertFalse(drawn.lucky_filled_from_other_group.any())
        self.assertTrue((drawn.lucky_draw_key.diff().dropna() <= 0).all())  # highest key first
        # Same seed and weights as before: the run's seed, the approved facts weigh a pick.
        self.assertEqual(drawn.lucky_seed.iloc[0], lucky_picks.seed('2026-12-15T08:00:00Z', ms.VERSION_AH_LIVE))
        info = lucky_picks.summary(drawn, master, '2026-12-15T08:00:00Z', config)
        self.assertEqual((info['version'], info['picks_wanted'], info['drawn']),
                         ('lucky-picks-v3', {'asian_handicap': 6}, 6))
        self.assertNotEqual(info['weights'], 'equal')
        # The same run always draws the same six.
        again = lucky_picks.draw(master, '2026-12-15T08:00:00Z', config)
        pd.testing.assert_frame_equal(drawn, again)

    def test_never_a_pick_of_another_market_and_fewer_when_the_master_is_short(self):
        master = master_rows(ms.VERSION_AH_LIVE, ['Asian Handicap Away +0.50', 'Home win', 'Asian Handicap Home +0.00',
                                                  'Double Chance 1X'])
        drawn = lucky_picks.draw(master, '2026-12-15T08:00:00Z', lucky_picks.load_config())
        self.assertEqual(sorted(drawn.market), ['Asian Handicap Away +0.50', 'Asian Handicap Home +0.00'])

    def test_ratio_masters_still_draw_four_and_two(self):
        markets = [f'Asian Handicap Home +{i % 3}.00' if i < 10 else 'Home win' for i in range(15)]
        drawn = lucky_picks.draw(master_rows(ms.VERSION_RATIO_LIVE, markets), '2026-12-12T08:00:00Z',
                                 lucky_picks.load_config())
        groups = [mr.ratio_group(r) for r in drawn.to_dict('records')]
        self.assertEqual((groups.count('asian_handicap'), groups.count('other')), (4, 2))
        self.assertTrue(drawn.lucky_version.eq('lucky-picks-v2').all())


class ActivityTest(unittest.TestCase):
    def test_the_release_is_logged_once_and_the_ratio_switch_is_gone(self):
        state = ma.switch_state(ms.CONFIG, REPO / 'research_config.json', REPO / 'cagey_correction_config.json')
        self.assertNotIn('master_market_ratio', state)
        self.assertNotIn('market ratio', ma.switch_settings_text(state))
        summary = {'master_shortlist': {'version': ms.VERSION_AH_LIVE}}
        line = ma.ah_only_release_event([], summary, '2026-12-15T06:00:00Z')
        self.assertEqual(line['key'], 'release:asian handicap only')
        self.assertEqual(line['data']['versions'], {'before': ms.VERSION_RATIO_LIVE, 'after': ms.VERSION_AH_LIVE})
        self.assertIsNone(ma.ah_only_release_event([line], summary))
        self.assertIsNone(ma.ah_only_release_event([], {'master_shortlist': {'version': ms.VERSION_RATIO_LIVE}}))
        self.assertEqual(ma.AH_ONLY_MASTER_VERSION, ms.VERSION_AH_LIVE)


if __name__ == '__main__':
    unittest.main()
