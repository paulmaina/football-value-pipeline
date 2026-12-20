"""Lucky_Picks (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 3): six picks drawn at random from the run's master only,
4 Asian handicap and 2 home win / away win / 1X / X2, seeded from the run; display only. The live rule since 15 Dec
2026, lucky-picks-v4 to v6, is in tests/test_lucky_tiers.py, and the Lucky sets of v7 in tests/test_lucky_sets.py."""
from __future__ import annotations

import json
import tempfile
import unittest
import warnings
from unittest import mock
from pathlib import Path

import pandas as pd

import lucky_picks as lp
import lucky_sets

CLOCK = '2026-12-06T14:42:42.784977+00:00'
VERSION = 'master-new-fill-rule-v4-live-v18'


def master(n_ah, n_other, extra=0, version=VERSION):
    """A master file: n_ah Asian handicap picks, n_other home/away win or double chance picks, `extra` unranked rows."""
    rows = []
    markets = ['Home win', 'Away win', 'Double Chance 1X', 'Double Chance X2']
    for i in range(n_ah + n_other):
        ah = i < n_ah
        rows.append({'new_master_rank': i + 1, 'new_master_decision': 'SHORTLISTED', 'new_master_tier': 'safe',
                     'kickoff_utc': f'2026-12-{8 + i % 3:02d}T15:00:00+00:00', 'league': 'Premier League',
                     'home_team': f'Home {i}', 'away_team': f'Away {i}',
                     'market': f'Asian Handicap Home {0.25 * (i % 5):+.2f}' if ah else markets[i % 4],
                     'offered_decimal_odds': 1.5 + i / 100, 'new_master_version': version})
    for j in range(extra):
        rows.append({'new_master_rank': None, 'new_master_decision': 'NOT_SELECTED', 'kickoff_utc': CLOCK,
                     'league': 'L', 'home_team': f'x{j}', 'away_team': 'y', 'market': 'Home win',
                     'offered_decimal_odds': 1.4, 'new_master_version': version})
    return pd.DataFrame(rows)


def drawn(frame):
    return [(r['home_team'], r['lucky_group'], r['lucky_place'], bool(r['lucky_filled_from_other_group']))
            for r in frame.to_dict('records')]


class SeedTest(unittest.TestCase):
    def test_same_run_same_draw_whatever_the_clock_format(self):
        m = master(10, 5)
        a = lp.draw(m, CLOCK)
        b = lp.draw(m.sample(frac=1, random_state=3), '2026-12-06T14:42:42.784977Z')  # snapshot metadata form
        self.assertEqual(drawn(a), drawn(b))
        self.assertEqual(lp.seed(CLOCK, VERSION), lp.seed('2026-12-06T14:42:42.784977Z', VERSION))

    def test_a_different_run_draws_again(self):
        m = master(10, 5)
        draws = {tuple(drawn(lp.draw(m, f'2026-12-{d:02d}T10:00:00+00:00'))) for d in range(1, 11)}
        self.assertGreater(len(draws), 5)
        self.assertNotEqual(lp.seed(CLOCK, VERSION), lp.seed(CLOCK, 'master-market-ratio-v1-live-v19'))

    def test_the_draw_is_recorded(self):
        out = lp.draw(master(10, 5), CLOCK)
        self.assertEqual(list(out.lucky_draw_order), [1, 2, 3, 4, 5, 6])
        self.assertTrue(out.lucky_seed.eq(lp.seed(CLOCK, VERSION)).all())
        self.assertTrue(out.lucky_version.eq(lp.VERSION).all())
        keys = list(out.lucky_draw_key)
        self.assertEqual(keys[:4], sorted(keys[:4], reverse=True))  # each group's places by key
        self.assertEqual(keys[4:], sorted(keys[4:], reverse=True))

    def test_equal_weights_draw_every_pick_about_equally_often(self):
        m = master(8, 0)
        counts = {f'Home {i}': 0 for i in range(8)}
        for d in range(400):
            for team in lp.draw(m, pd.Timestamp('2026-01-01', tz='UTC') + pd.Timedelta(hours=d)).home_team:
                counts[team] += 1
        expected = 400 * 6 / 8
        self.assertTrue(all(abs(c - expected) < 0.2 * expected for c in counts.values()), counts)


class SplitTest(unittest.TestCase):
    def test_four_and_two(self):
        out = lp.draw(master(10, 5, extra=4), CLOCK)
        self.assertEqual(list(out.lucky_group), ['asian_handicap'] * 4 + ['other'] * 2)
        self.assertFalse(out.lucky_filled_from_other_group.any())

    def test_asian_handicap_short(self):
        out = lp.draw(master(2, 6), CLOCK)
        self.assertEqual(len(out), 6)
        self.assertEqual(list(out.lucky_group), ['asian_handicap'] * 2 + ['other'] * 4)
        self.assertEqual(list(out.lucky_place), ['asian_handicap'] * 2 + ['other'] * 2 + ['asian_handicap'] * 2)
        self.assertEqual(list(out.lucky_filled_from_other_group), [False] * 4 + [True] * 2)

    def test_other_group_short(self):
        out = lp.draw(master(9, 1), CLOCK)
        self.assertEqual(list(out.lucky_group), ['asian_handicap'] * 4 + ['other'] + ['asian_handicap'])
        self.assertEqual(list(out.lucky_filled_from_other_group), [False] * 5 + [True])

    def test_both_short_and_fewer_than_six_picks(self):
        m = master(2, 1)
        out = lp.draw(m, CLOCK)
        self.assertEqual(sorted(out.home_team), sorted(m.home_team))  # all of them
        self.assertEqual(lp.draw(master(0, 0), CLOCK).shape[0], 0)
        self.assertEqual(lp.draw(None, CLOCK).shape[0], 0)

    def test_picks_always_come_from_the_master(self):
        m = master(10, 5, extra=6)
        ranked = m.loc[m.new_master_decision.eq('SHORTLISTED')]
        for d in range(30):
            out = lp.draw(m, f'2026-11-{1 + d % 28:02d}T0{d % 10}:00:00Z')
            self.assertTrue(set(out.home_team) <= set(ranked.home_team))
            self.assertEqual(out.home_team.nunique(), len(out))
            self.assertTrue(out.new_master_decision.eq('SHORTLISTED').all())
            # Every master column is carried unchanged.
            for r in out.to_dict('records'):
                source = ranked.loc[ranked.home_team.eq(r['home_team'])].iloc[0].to_dict()
                self.assertEqual({k: r[k] for k in source}, source)


class WeightTest(unittest.TestCase):
    """Paul, 8 Dec 2026 (Phase 10 step 6 decision): xi_value and referee, in their 'favours the pick' direction, weigh
    a pick 2 if either favours it and 3 if both, from runs generated at weights.from_utc; earlier runs stay equal."""
    AFTER = '2026-12-10T05:45:00Z'

    def test_config_approves_xi_value_and_referee(self):
        config = lp.load_config()
        self.assertEqual(config['weights']['facts_for'], ['xi_value', 'referee'])
        self.assertEqual(config['weights']['per_fact'], 1)
        self.assertEqual(config['weights']['version'], 'lucky-picks-v2')
        self.assertEqual(config['weights']['from_utc'], '2026-12-09T00:00:00Z')
        self.assertIn('Paul, 8 Dec 2026', config['weights']['decided'])
        self.assertEqual(config['picks'], {'asian_handicap': 4, 'other': 2})
        self.assertIn('Paul, 7 Dec 2026', config['decided'])

    def test_weight_is_one_plus_each_approved_fact_for_the_pick(self):
        config = lp.load_config()
        cases = {'travel; xi_value': 2, 'xi_value; referee': 3, 'referee': 2, 'research; referee; xi_value': 3,
                 'squad_gap; xg_form': 1, None: 1, float('nan'): 1, '': 1}
        for value, expected in cases.items():
            self.assertEqual(lp.weight({'heads_up_for': value}, config), expected, value)
        # A fact against the pick never counts, nor does the Heads-up text alone.
        self.assertEqual(lp.weight({'heads_up_against': 'xi_value; referee',
                                    'heads_up': 'RED FLAG · − X XI weakened (0.70 of usual value)'}, config), 1)

    def test_runs_before_from_utc_replay_with_equal_weights(self):
        config = lp.load_config()
        equal = {**config, 'weights': {}}
        m = master(10, 5).assign(heads_up_for=['xi_value; referee', 'referee'] * 7 + ['xi_value'])
        for clock in (CLOCK, '2026-12-08T05:45:00Z', '2026-12-08T23:59:59.999Z'):
            out = lp.draw(m, clock, config)
            self.assertEqual(drawn(out), drawn(lp.draw(m, clock, equal)))
            self.assertTrue(out.lucky_version.eq('lucky-picks-v1').all())
            self.assertEqual(lp.summary(out, m, clock, config)['weights'], 'equal')
        self.assertTrue(lp.weighted('2026-12-09T00:00:00+00:00', config))
        self.assertFalse(lp.weighted(None, config))

    def test_a_weighted_run_keeps_the_seed_and_records_v2(self):
        config = lp.load_config()
        m = master(10, 5).assign(heads_up_for=['xi_value'] + [None] * 14)
        out = lp.draw(m, self.AFTER, config)
        self.assertTrue(out.lucky_version.eq('lucky-picks-v2').all())
        self.assertTrue(out.lucky_seed.eq(lp.seed(self.AFTER, VERSION)).all())
        self.assertEqual(list(out.lucky_group), ['asian_handicap'] * 4 + ['other'] * 2)
        info = lp.summary(out, m, self.AFTER, config)
        self.assertEqual(info['version'], 'lucky-picks-v2')
        self.assertEqual(info['weights'], {'facts_for': ['xi_value', 'referee'], 'per_fact': 1})
        weights = {p['home_team']: (p['weight'], p['facts_for']) for p in info['picks']}
        self.assertTrue(all(w == ((2.0, ['xi_value']) if team == 'Home 0' else (1.0, []))
                            for team, w in weights.items()))
        # Without any approved fact for a pick, the weighted draw is the equal draw of the same run.
        plain = master(10, 5)
        self.assertEqual(drawn(lp.draw(plain, self.AFTER, config)), drawn(lp.draw(plain, self.AFTER, {**config, 'weights': {}})))

    def test_favoured_picks_are_drawn_more_often(self):
        config = lp.load_config()
        m = master(8, 0).assign(heads_up_for=['xi_value; referee', 'referee'] + ['travel'] * 6)
        counts = {f'Home {i}': 0 for i in range(8)}
        runs = 600
        for d in range(runs):
            for team in lp.draw(m, pd.Timestamp(self.AFTER) + pd.Timedelta(hours=d), config).home_team:
                counts[team] += 1
        plain = [counts[f'Home {i}'] for i in range(2, 8)]
        self.assertGreater(counts['Home 0'], counts['Home 1'])
        self.assertGreater(counts['Home 1'], max(plain))
        self.assertGreater(counts['Home 0'], 0.9 * runs)

    def test_only_heads_up_facts_with_a_version_and_positive_weight(self):
        config = lp.load_config()
        with tempfile.TemporaryDirectory() as tmp:
            for weights, message in ((dict(config['weights'], facts_for=['xi_value', 'not_a_fact']), 'Unknown'),
                                     (dict(config['weights'], per_fact=0), 'positive'),
                                     (dict(config['weights'], version='lucky-picks-v1'), 'own version')):
                path = Path(tmp) / 'c.json'
                path.write_text(json.dumps({**config, 'weights': weights}), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, message):
                    lp.load_config(path)


class WriteTest(unittest.TestCase):
    def test_files_and_summary(self):
        m = master(10, 5)
        with tempfile.TemporaryDirectory() as tmp:
            lucky = lp.write(m, tmp, CLOCK)
            written = pd.read_csv(Path(tmp) / lp.FILE)
            info = json.loads((Path(tmp) / lp.SUMMARY_FILE).read_text(encoding='utf-8'))
            self.assertEqual(list(written.columns), [*m.columns, *lp.DRAW_COLUMNS])
            self.assertEqual(list(written.home_team), list(lucky.home_team))
            self.assertEqual(info['seed'], lp.seed(CLOCK, VERSION))
            self.assertEqual([p['draw_order'] for p in info['picks']], [1, 2, 3, 4, 5, 6])
            self.assertEqual(info['weights'], 'equal')
            self.assertEqual(info['master_picks_by_group'], {'asian_handicap': 10, 'other': 5})
            lp.remove(tmp)
            self.assertEqual(list(Path(tmp).iterdir()), [])



class RefreshTest(unittest.TestCase):
    """The run writes Lucky_Picks beside the master; every other file is exactly what it was without them."""

    @classmethod
    def setUpClass(cls):
        from test_master_reconciliation import production_run
        cls.predictions, cls.decisions, cls.summary = production_run()

    def refresh(self, seeded=(), policy=True, **patches):
        import master_shortlist as ms
        from master_switch import switched
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp, switched('previous'), warnings.catch_warnings():
            warnings.simplefilter('ignore')
            for name in seeded:
                (Path(tmp) / name).write_text('seeded', encoding='utf-8')
            run = json.loads(json.dumps(self.summary))
            if not policy:
                run['selection_policy_version'] = 'another-policy'
            with mock.patch.multiple(lp, **patches) if patches else mock.patch.object(lp, 'VERSION', lp.VERSION):
                ms.refresh(self.decisions, tmp, run, self.predictions)
            return {p.name: p.read_bytes() for p in sorted(Path(tmp).iterdir())}, run

    def test_lucky_files_beside_the_master_and_nothing_else_changes(self):
        import io
        import master_shortlist as ms
        files, run = self.refresh()
        self.assertIn(lp.FILE, files)
        self.assertIn(lp.SUMMARY_FILE, files)
        without, run_without = self.refresh(write=lambda *a, **k: None)
        self.assertEqual({k: v for k, v in files.items() if k not in (lp.FILE, lp.SUMMARY_FILE)}, without)
        self.assertEqual(run, run_without)
        record = run[lp.SUMMARY_KEY]  # the rule the run drew under, with its Lucky set
        # the live set rule since 20 Dec 2026: lucky-picks-v11 (research-confirmed picks first, after the odds cap)
        self.assertEqual((record['version'], record['status']), ('lucky-picks-v11', 'open'))
        master = pd.read_csv(io.BytesIO(files[ms.FILE]), low_memory=False)
        lucky = pd.read_csv(io.BytesIO(files[lp.FILE]), low_memory=False)
        ranked = master.loc[master.new_master_decision.eq('SHORTLISTED')]
        self.assertEqual(len(lucky), min(6, len(ranked)))
        self.assertTrue(set(zip(lucky.home_team, lucky.market)) <= set(zip(ranked.home_team, ranked.market)))
        info = json.loads(files[lp.SUMMARY_FILE])
        self.assertEqual(info['seed'], lucky_sets.seed(run['generated_at_utc'], ms.VERSION_AH_LIVE))  # the live master
        # The reports check: drawn again from the written master, the same picks.
        import workflow_checks
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in files.items():
                (Path(tmp) / name).write_bytes(data)
            workflow_checks.lucky_check(Path(tmp), master, run)
            tampered = lucky.copy()
            tampered.loc[0, 'lucky_draw_order'] = 99
            tampered.to_csv(Path(tmp) / lp.FILE, index=False)
            with self.assertRaisesRegex(ValueError, 'Lucky_Picks differ'):
                workflow_checks.lucky_check(Path(tmp), master, run)
            (Path(tmp) / lp.FILE).unlink()
            with self.assertRaisesRegex(ValueError, 'Missing Lucky_Picks'):
                workflow_checks.lucky_check(Path(tmp), master, {'generated_at_utc': '2026-12-09T06:00:00Z'})
            workflow_checks.lucky_check(Path(tmp), master, run)  # a run before the release: none expected

    def test_without_a_master_seeded_copies_are_removed(self):
        files, _ = self.refresh(seeded=(lp.FILE, lp.SUMMARY_FILE), policy=False)
        self.assertNotIn(lp.FILE, files)
        self.assertNotIn(lp.SUMMARY_FILE, files)

    def test_a_failure_only_warns_and_never_touches_the_master(self):
        def boom(*args, **kwargs):
            raise RuntimeError('boom')
        files, run = self.refresh(seeded=(lp.FILE,), write=boom)
        plain, plain_run = self.refresh(write=lambda *a, **k: None)
        self.assertNotIn(lp.FILE, files)
        self.assertEqual(files, plain)
        # The run summary records a rule only for a draw that was written; nothing else in it differs.
        self.assertNotIn(lp.SUMMARY_KEY, run)
        self.assertEqual(run, {k: v for k, v in plain_run.items() if k != lp.SUMMARY_KEY})


class WorkbookTest(unittest.TestCase):
    """The Lucky_Picks tab sits right after the master tab, with the master tab's columns plus draw order."""

    def setUp(self):
        import master_shortlist as ms
        from master_switch import switched
        from test_league_predictions_workbook import league_rows, master_files
        context = switched('previous')
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.raw = self.root / 'raw'
        self.raw.mkdir()
        pd.DataFrame(league_rows('Premier League', 2)).to_csv(self.raw / 'EPL_predictions.csv', index=False)
        master_files(self.raw)
        frame = pd.read_csv(self.raw / ms.FILE)
        frame['new_master_version'] = ms.VERSION_PREVIOUS_LIVE
        frame['market'] = frame['market_to_bet']  # the fixture names the bet only in market_to_bet
        frame.to_csv(self.raw / ms.FILE, index=False)
        (self.raw / ms.OLD_FILE).unlink()
        (self.raw / 'conservative_bet_summary.json').write_text(json.dumps({
            'generated_at_utc': '2026-12-08T09:00:00+00:00',
            'master_shortlist': {'version': ms.VERSION_PREVIOUS_LIVE, 'rule': 'master-new-fill-rule-v4'}}))
        self.frame = frame

    def book(self):
        import excel_book as xb
        from format_football_output import write_predictions_workbook
        return xb.read_workbook(write_predictions_workbook(
            [('EPL', pd.DataFrame({'League': ['Premier League'], 'Home team': ['A'], 'Away team': ['B']}))],
            self.root / 'book.xlsx', None, self.raw))

    def test_no_tab_for_a_run_without_lucky_picks(self):
        self.assertEqual(self.book()['sheets'], ['Master shortlist', 'Value shortlist', 'Cagey tier', 'EPL'])

    def test_tab_after_the_master_with_draw_order_then_the_master_columns(self):
        import master_readable
        from test_league_predictions_workbook import table
        lucky = lp.write(self.frame, self.raw, '2026-12-08T09:00:00+00:00')
        book = self.book()
        self.assertEqual(book['sheets'], ['Master shortlist', 'Lucky_Picks', 'Value shortlist', 'Cagey tier', 'EPL'])
        headers, rows = table(book, 'Lucky_Picks')
        self.assertEqual(headers, ['Draw order', *master_readable.COLUMNS])
        self.assertEqual([r['Draw order'] for r in rows], list(range(1, len(lucky) + 1)))
        _, master_rows = table(book, 'Master shortlist')
        by_rank = {r['Rank']: r for r in master_rows}
        for row in rows:  # the same cells as the pick's row on the master tab
            self.assertEqual({k: v for k, v in row.items() if k != 'Draw order'}, by_rank[row['Rank']])

    def test_an_empty_draw_says_why(self):
        lp.write(self.frame.iloc[0:0], self.raw, '2026-12-08T09:00:00+00:00')
        book = self.book()
        self.assertIn('Lucky_Picks', book['sheets'])
        cells = book['cells']['Lucky_Picks']
        self.assertTrue(any('No qualifying pick on any list in this run' in str(v) for v in cells.values()))


class GradingTest(unittest.TestCase):
    """The weekly review draws each archived run's Lucky_Picks again from its archived master and grades them."""

    def setUp(self):
        # Pinned release date, so the test does not depend on the date set at release in lucky_picks_config.json.
        config = {**lp.load_config(), 'graded_from_utc': '2026-12-08T00:00:00Z'}
        patcher = mock.patch.object(lp, 'load_config', return_value=config)
        patcher.start()
        self.addCleanup(patcher.stop)

    def archive(self, root, generated, captured, kickoff, n=8):
        import hashlib
        sha = hashlib.sha1(generated.encode()).hexdigest() + 'abcd'
        folder = Path(root) / 'performance' / 'snapshots' / sha[:16]
        folder.mkdir(parents=True)
        m = master(n - 3, 3).assign(kickoff_utc=kickoff)
        m.to_csv(folder / 'master_shortlist.csv', index=False)
        meta = {'git_commit_sha': sha, 'captured_at_utc': captured, 'generated_at_utc': generated,
                'sha256': {'master_shortlist.csv': 'x' * 64}}
        return (meta, [], []), m

    def test_frozen_lucky_picks_are_the_runs_draw_pre_kickoff_and_since_release(self):
        import price_edge_tracking as pet
        with tempfile.TemporaryDirectory() as tmp:
            early, _ = self.archive(tmp, '2026-12-01T06:00:00Z', '2026-12-01T06:10:00Z', '2026-12-02T15:00:00Z')
            run, m = self.archive(tmp, '2026-12-08T06:00:00Z', '2026-12-08T06:10:00Z', '2026-12-09T15:00:00Z')
            late, _ = self.archive(tmp, '2026-12-09T14:50:00Z', '2026-12-09T14:55:00Z', '2026-12-09T15:00:00Z')
            rows = pet.frozen_lucky_picks(Path(tmp), [early, run, late])
        expected = lp.draw(m, '2026-12-08T06:00:00+00:00')
        self.assertEqual(sorted(r['home_team'] for r in rows), sorted(expected.home_team))
        self.assertTrue(all(r['snapshot_generated_utc'] == '2026-12-08T06:00:00Z' for r in rows))

    def test_summary_and_report(self):
        import price_edge_tracking as pet
        lucky = pd.DataFrame({'unit_profit': [0.5, -1.0, 0.0, None], 'clv': [0.01, -0.02, 0.0, None],
                              'result_status': ['WON', 'LOST', 'REFUNDED', None],
                              'lucky_group': ['asian_handicap'] * 3 + ['other'],
                              'snapshot_generated_utc': ['2026-12-08T06:00:00Z'] * 4})
        master_rows = lucky.drop(columns='lucky_group').assign(snapshot_generated_utc=[
            '2026-12-01T06:00:00Z', '2026-12-08T06:00:00Z', '2026-12-08T06:00:00Z', '2026-12-08T06:00:00Z'])
        info = pet.lucky_summary(lucky, master_rows)
        self.assertEqual(info['lucky_picks']['settled'], 3)
        self.assertAlmostEqual(info['lucky_picks']['no_loss_rate'], 2 / 3)
        self.assertAlmostEqual(info['lucky_picks']['win_rate'], 1 / 3)
        self.assertAlmostEqual(info['lucky_picks']['profit']['mean'], -0.5 / 3)
        self.assertEqual(info['master_same_runs']['settled'], 2)  # the 1 Dec run predates Lucky_Picks
        self.assertEqual(info['by_group']['other']['settled'], 0)
        lines = '\n'.join(pet.lucky_report({'lucky_picks': info}))
        self.assertIn('## Lucky_Picks (display only)', lines)
        self.assertIn('| Lucky_Picks | 3 | 66.7% | 33.3% |', lines)
        self.assertEqual(pet.lucky_report({}), [])
        empty = pet.lucky_summary(pd.DataFrame(), pd.DataFrame())
        self.assertEqual(empty['lucky_picks']['settled'], 0)
        self.assertIsNone(empty['lucky_picks']['no_loss_rate'])

if __name__ == '__main__':
    unittest.main()
