"""The closing-line value scoreboard (15 Dec 2026; reporting only). Fixtures only: temporary folders, hand-built
graded picks, closing observations, line-history snapshots and archived forecast rows; nothing reads the live
football_output_v2/."""
from __future__ import annotations

import ast
import csv
import json
import math
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

import clv_scoreboard as sb
import line_history as lh
from football_value_pipeline_v2_standalone import devig
from performance_tracking import fixture_key

REPO = Path(__file__).resolve().parents[1]
KICK = datetime(2026, 12, 11, 20, 0, tzinfo=timezone.utc)  # a Thursday: UEFA Europa League, outside every holdout
CAPTURED = KICK - timedelta(hours=6)
COMMIT = 'a' * 40


def pick(market='Asian Handicap Away +1.00', price=1.80, kickoff=KICK, league='UEFA Europa League',
         home='Roma', away='Porto', status='WON', **extra):
    row = {'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff.isoformat(),
           'market': market, 'offered_decimal_odds': price, 'snapshot_captured_utc': CAPTURED.isoformat(),
           'snapshot_commit': COMMIT, 'result_status': status, 'unit_profit': 0.8 if status == 'WON' else -1.0,
           # The lists' own probabilities: never a close.
           'ranking_no_loss_probability': 0.9, 'research_no_loss_probability': 0.9, 'fair_odds': 1.1}
    if market.startswith('Asian Handicap'):
        side, line = market.split()[2].lower(), float(market.split()[3])
        row.update(handicap_side=side, handicap_line=line)
    return {**row, **extra}


def observation(row, quotes, minutes_before=3):
    """A closing-collector observation as closing_odds.load_observations returns it (only the fields read here)."""
    fixture = {k: row[k] for k in ('league', 'home_team', 'away_team', 'kickoff_utc')}
    return {'fixture': fixture, 'observed_at_utc': (KICK - timedelta(minutes=minutes_before)).isoformat(),
            'quotes': [{'bookmaker': 'pinnacle', 'selection': s, 'decimal_odds': o, 'fair_probability': f}
                       for s, o, f in quotes]}


def one_x_two(home, draw, away):
    fair = devig([home, draw, away], method='power')
    return [('home', home, fair[0]), ('draw', draw, fair[1]), ('away', away, fair[2])]


def lh_row(row, market, line, fetched, **prices):
    return {'fixture_key': fixture_key(row), 'league_key': 'UEL', 'kickoff_utc': lh.iso(KICK),
            'provider_event_id': '1', 'home_team': row['home_team'], 'away_team': row['away_team'], 'market': market,
            'line': '' if line is None else lh.line_text(line), 'status': lh.QUOTED,
            **{k: prices.get(k, '') for k in lh.PRICES}, 'max_limit': 1000, 'main': True, 'version': '1',
            'fetched_at_utc': lh.iso(fetched), 'provider': 'pinnapi', 'data_status': 'fresh', 'recorder': lh.VERSION}


def write_snapshot(root: Path, rows, fetched):
    path = lh.snapshot_path(root / 'line_history', fetched)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(lh.gzip_csv(rows, lh.COLUMNS))


def board(at):
    return {'workflow': 'line-history', 'line_history': {'outcome': 'RECORDED', 'fetched_at_utc': lh.iso(at)}}


def forecast(row, offers):
    """An archived forecast row holding the run's frozen Pinnacle AH quotes (weak_links.fair_probability)."""
    return {k: row[k] for k in ('league', 'home_team', 'away_team', 'kickoff_utc')} | {
        'asian_handicap_offers': json.dumps([{'bookmaker': 'Pinnacle', 'side': s, 'line': l, 'price': p,
                                              'opposite_price': q} for s, l, p, q in offers])}


class ScoreboardCase(unittest.TestCase):
    clock = KICK + timedelta(days=2)

    def build(self, lists, observations=(), archive=(), records=(), setup=None):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            if setup:
                setup(root)
            frames = {name: pd.DataFrame(rows) for name, rows in lists.items()}
            summary = sb.build(root, list(archive), list(observations), frames, self.clock, records=list(records))
            out = root / sb.OUTPUT_DIR
            with (out / 'picks.csv').open(encoding='utf-8', newline='') as handle:
                picks = list(csv.DictReader(handle))
            files = {name: (out / name).read_bytes() for name in ('summary.json', 'report.md', 'picks.csv')}
        return summary, picks, files


class CloseTests(ScoreboardCase):
    def test_collector_close_on_the_exact_line(self):
        row = pick()  # Away +1.00 is the Home -1.00 pair
        obs = observation(row, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])
        summary, picks, _ = self.build({'master': [row]}, [obs])
        fair = devig([1.70, 2.25], method='power')[0]
        self.assertEqual(picks[0]['close_source'], sb.COLLECTOR)
        self.assertAlmostEqual(float(picks[0]['clv']), 1.80 * fair - 1, places=12)
        self.assertEqual(float(picks[0]['close_minutes_before_kickoff']), 3.0)
        self.assertEqual(summary['lists']['master']['with_close'], 1)

    def test_another_line_or_the_lists_own_probability_never_prices_a_pick(self):
        row = pick()
        obs = observation(row, [('Asian Handicap Away +0.75', 1.90, None), ('Asian Handicap Home -0.75', 2.00, None)])
        summary, picks, _ = self.build({'master': [row]}, [obs])
        self.assertEqual(picks[0]['clv'], '')
        self.assertEqual(picks[0]['close_source'], '')
        self.assertIn('no Pinnacle close for the line', picks[0]['no_close_reason'])
        self.assertEqual(summary['lists']['master']['with_close'], 0)
        self.assertIsNone(summary['lists']['master']['clv']['mean'])

    def test_a_close_observed_before_the_pick_is_not_its_close(self):
        row = pick(snapshot_captured_utc=(KICK - timedelta(minutes=2)).isoformat())
        obs = observation(row, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])
        _, picks, _ = self.build({'master': [row]}, [obs])
        self.assertEqual(picks[0]['clv'], '')

    def test_half_lines_and_wins_take_the_1x2_close_labelled_as_the_same_settlement(self):
        win = pick('Home win', 1.60, home='Lazio')
        plus = pick('Asian Handicap Away +0.50', 1.50, home='Celtic')
        quotes = one_x_two(1.65, 4.0, 5.5)
        _, picks, _ = self.build({'master': [win, plus]}, [observation(win, quotes), observation(plus, quotes)])
        fair = devig([1.65, 4.0, 5.5], method='power')
        by_market = {p['market']: p for p in picks}
        self.assertEqual(by_market['Home win']['close_source'], sb.COLLECTOR + sb.SAME_SETTLEMENT)
        self.assertAlmostEqual(float(by_market['Home win']['clv']), 1.60 * fair[0] - 1, places=12)
        # Away +0.5 is "not a home win".
        self.assertAlmostEqual(float(by_market['Asian Handicap Away +0.50']['clv']), 1.50 * (1 - fair[0]) - 1,
                               places=12)

    def test_line_history_close_within_ninety_minutes_of_kickoff(self):
        row = pick()
        recorded = KICK - timedelta(hours=3)  # the line's price last changed then; a board 40 minutes out still held it

        def setup(root):
            write_snapshot(root, [lh_row(row, lh.AH, -1.0, recorded, home=2.20, away=1.72)], recorded)
        _, picks, _ = self.build({'master': [row]}, records=[board(recorded), board(KICK - timedelta(minutes=40))],
                                 setup=setup)
        self.assertEqual(picks[0]['close_source'], sb.LINE_HISTORY)
        self.assertEqual(float(picks[0]['close_minutes_before_kickoff']), 40.0)
        self.assertAlmostEqual(float(picks[0]['close_probability']), devig([2.20, 1.72], method='power')[1], places=12)

    def test_line_history_older_than_ninety_minutes_is_no_close(self):
        row = pick()
        recorded = KICK - timedelta(hours=2)

        def setup(root):
            write_snapshot(root, [lh_row(row, lh.AH, -1.0, recorded, home=2.20, away=1.72)], recorded)
        summary, picks, _ = self.build({'master': [row]}, records=[board(recorded)], setup=setup)
        self.assertEqual(picks[0]['clv'], '')
        self.assertIn('last snapshot 120 minutes before kickoff', picks[0]['no_close_reason'])
        # It still measures the move before kickoff.
        self.assertNotEqual(picks[0]['line_history_last_probability'], '')

    def test_archived_over_1_5_and_double_chance_12_take_their_own_market_close(self):
        over, twelve = pick('Over 1.5', 1.30, home='Lazio'), pick('Double Chance 12', 1.35, home='Celtic')
        no_price = pick(home='Ajax', offered_decimal_odds=None)
        other = pick('Both Teams to Score - Yes', 1.9, home='PSV')
        over_fair = devig([1.28, 3.80], method='power')
        recorded = KICK - timedelta(minutes=30)

        def setup(root):  # Double Chance 12 from the line history's 1X2
            write_snapshot(root, [lh_row(twelve, lh.ONE_X_TWO, None, recorded, home=1.65, draw=4.0, away=5.5)],
                           recorded)
        obs = observation(over, [('over_1_5', 1.28, over_fair[0]), ('under_1_5', 3.80, over_fair[1])])
        _, picks, _ = self.build({'research list': [over, twelve, no_price, other]}, [obs],
                                 records=[board(recorded)], setup=setup)
        by_home = {p['home_team']: p for p in picks}
        self.assertAlmostEqual(float(by_home['Lazio']['clv']), 1.30 * over_fair[0] - 1, places=12)
        fair = devig([1.65, 4.0, 5.5], method='power')
        self.assertEqual(by_home['Celtic']['close_source'], sb.LINE_HISTORY)
        self.assertAlmostEqual(float(by_home['Celtic']['clv']), 1.35 * (fair[0] + fair[2]) - 1, places=12)
        self.assertEqual(by_home['Ajax']['no_close_reason'], 'no price taken or capture time')
        self.assertEqual(by_home['PSV']['no_close_reason'], 'market has no Pinnacle closing line')

    def test_line_history_without_the_line_says_so(self):
        row = pick()
        recorded = KICK - timedelta(minutes=30)

        def setup(root):  # only the -0.75 line was recorded
            write_snapshot(root, [lh_row(row, lh.AH, -0.75, recorded, home=2.00, away=1.85)], recorded)
        _, picks, _ = self.build({'master': [row]}, records=[board(recorded)], setup=setup)
        self.assertIn('line history: line not quoted', picks[0]['no_close_reason'])

    def test_collector_comes_before_line_history(self):
        row = pick()
        recorded = KICK - timedelta(minutes=30)
        obs = observation(row, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])

        def setup(root):
            write_snapshot(root, [lh_row(row, lh.AH, -1.0, recorded, home=2.20, away=1.72)], recorded)
        _, picks, _ = self.build({'master': [row]}, [obs], records=[board(recorded)], setup=setup)
        self.assertEqual(picks[0]['close_source'], sb.COLLECTOR)


class MovementTests(ScoreboardCase):
    def test_probability_change_and_moved_against(self):
        row = pick()
        run = forecast(row, [('home', -1.0, 2.10, 1.80)])  # the run's quote: away +1 at 1.80 against 2.10
        entry = devig([2.10, 1.80], method='power')[1]
        meta = {'git_commit_sha': COMMIT}
        recorded = KICK - timedelta(minutes=20)

        def setup(root):  # drifted: away +1 at 1.90, its margin-free probability fell
            write_snapshot(root, [lh_row(row, lh.AH, -1.0, recorded, home=2.00, away=1.90)], recorded)
        summary, picks, _ = self.build({'master': [row]}, archive=[(meta, [run], [])], records=[board(recorded)],
                                       setup=setup)
        close = devig([2.00, 1.90], method='power')[1]
        self.assertAlmostEqual(float(picks[0]['entry_probability']), entry, places=12)
        self.assertAlmostEqual(float(picks[0]['probability_change_points']), 100 * (close - entry), places=9)
        self.assertEqual(picks[0]['line_history_move'], sb.AGAINST)
        master = summary['lists']['master']
        self.assertEqual((master['line_history_measurable'], master['moved_against']), (1, 1))

    def test_no_run_quote_no_probability_change(self):
        row = pick()
        obs = observation(row, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])
        _, picks, _ = self.build({'master': [row]}, [obs])
        self.assertEqual(picks[0]['probability_change_points'], '')
        self.assertNotEqual(picks[0]['clv'], '')


class AggregateTests(ScoreboardCase):
    def test_week_interval_needs_three_weeks_and_is_reproducible(self):
        self.assertEqual(sb.week_interval([0.1, 0.2], ['2026-W49', '2026-W50']), (None, None))
        values = [0.05, -0.02, 0.01, 0.03, -0.01, 0.0]
        weeks = ['2026-W48', '2026-W48', '2026-W49', '2026-W50', '2026-W50', '2026-W51']
        low, high = sb.week_interval(values, weeks)
        self.assertEqual((low, high), sb.week_interval(values, weeks))
        self.assertLessEqual(low, sum(values) / len(values))
        self.assertGreaterEqual(high, sum(values) / len(values))

    def test_lists_and_leagues_with_the_championship_always_shown(self):
        rows = [pick(home=f'Team {i}', status='LOST' if i % 2 else 'WON') for i in range(3)]
        summary, _, files = self.build({'master': rows, 'cagey tier': [], 'research list': rows[:1],
                                        'Lucky_Picks': []})
        self.assertEqual(list(summary['lists']), ['master', 'cagey tier', 'research list', 'Lucky_Picks'])
        for name in summary['leagues']:
            self.assertIn(sb.CHAMPIONSHIP, summary['leagues'][name])
        self.assertEqual(summary['leagues']['master']['UEFA Europa League']['graded_picks'], 3)
        self.assertEqual(summary['lists']['master']['fixtures'], 3)
        self.assertNotIn(b'\r\n', files['summary.json'] + files['report.md'] + files['picks.csv'])

    def test_ungraded_picks_are_left_out(self):
        summary, picks, _ = self.build({'master': [pick(status=None), pick(home='Ajax')]})
        self.assertEqual(summary['lists']['master']['graded_picks'], 1)
        self.assertEqual(len(picks), 1)

    def test_coverage_counts_real_closes_per_list_and_in_the_last_week(self):
        closed, open_ = pick(), pick(home='Ajax')
        obs = observation(closed, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])
        summary, _, _ = self.build({'master': [closed, open_]}, [obs])
        block = summary['coverage']
        self.assertEqual((block['all']['graded'], block['all']['with_close']), (2, 1))
        self.assertEqual(block['last_days']['lists']['master']['share'], 0.5)
        self.assertEqual(block['reviewed_at_utc'], self.clock.isoformat())


class HoldoutTests(ScoreboardCase):
    def test_locked_holdout_picks_are_counted_but_never_listed(self):
        rules = sb.holdout_rules()
        self.assertEqual(sb.locked_holdouts('Premier League', datetime(2026, 12, 5, 15, tzinfo=timezone.utc), rules),
                         ['forward holdout 2'])
        self.assertEqual(sb.locked_holdouts('Premier League', datetime(2026, 12, 12, 15, tzinfo=timezone.utc), rules),
                         ['forward holdout 2', 'cagey refit forward holdout'])
        self.assertEqual(sb.locked_holdouts('Premier League', datetime(2026, 11, 5, 15, tzinfo=timezone.utc), rules),
                         ['forward holdout'])
        self.assertEqual(sb.locked_holdouts('Championship', KICK, rules), [])
        self.assertEqual(sb.locked_holdouts('UEFA Europa League', KICK, rules), [])
        self.assertEqual(sb.locked_holdouts('UEFA Champions League', datetime(2025, 3, 5, tzinfo=timezone.utc), rules),
                         ['European holdout'])
        held = pick(league='Premier League', home='Arsenal', away='Chelsea')
        summary, picks, files = self.build({'master': [held, pick()]})
        self.assertEqual([p['home_team'] for p in picks], ['Roma'])
        self.assertEqual(summary['lists']['master']['graded_picks'], 2)
        self.assertEqual(summary['lists']['master']['in_locked_holdout'], 1)
        self.assertEqual(summary['locked_holdouts']['picks']['master']['forward holdout 2'], 1)
        self.assertNotIn(b'Arsenal', files['picks.csv'])


class WiringTests(ScoreboardCase):
    def test_price_edge_report_section_and_fail_soft(self):
        import price_edge_tracking as pet
        frozen = REPO / 'tests' / 'fixtures' / 'price_edge_summary_2026-12-13.json'
        old = json.loads(frozen.read_text(encoding='utf-8'))
        self.assertNotIn('Closing-line value scoreboard', pet.report(old))  # earlier summaries render as before
        summary, _, _ = self.build({'master': [pick()]})
        text = pet.report({**old, 'clv_scoreboard': summary})
        self.assertIn('## Closing-line value scoreboard (report only)', text)
        self.assertIn('| master | Championship | 0 |', text)
        broken = pet.clv_scoreboard_summary(Path('does-not-exist'), None, None, {'master': None}, None)
        self.assertIn('unavailable', broken)
        self.assertIn('Unavailable:', '\n'.join(sb.report_lines(broken)))

    def test_pipeline_health_reads_this_reviews_coverage_only(self):
        import pipeline_health
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(pipeline_health.clv_coverage(root, self.clock)['status'], 'NOT_COMPUTED')
            sb.build(root, [], [], {'master': pd.DataFrame([pick()])}, self.clock, records=[])
            block = pipeline_health.clv_coverage(root, self.clock)
            self.assertEqual((block['status'], block['all']['graded']), ('OK', 1))
            stale = pipeline_health.clv_coverage(root, self.clock + timedelta(days=1))
            self.assertEqual(stale['status'], 'NOT_COMPUTED')

    def test_nothing_that_decides_imports_the_scoreboard(self):
        """Reporting only: the weekly review and pipeline_health are its only importers."""
        importers = set()
        for path in REPO.glob('*.py'):
            tree = ast.parse(path.read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'clv_scoreboard' in names:
                    importers.add(path.name)
        self.assertEqual(importers, {'price_edge_tracking.py', 'pipeline_health.py'})


if __name__ == '__main__':
    unittest.main()
