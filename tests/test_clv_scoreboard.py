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
            items = sb.items_for(root, list(archive), list(observations), frames, self.clock, records=list(records))
            summary = sb.build(root, items, list(frames), self.clock)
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
    def test_week_interval_needs_six_weeks_and_is_reproducible(self):
        """Paul, 23 Dec 2026: no interval under six kickoff weeks in any report table (week_intervals)."""
        self.assertEqual(sb.MIN_INTERVAL_WEEKS, 6)
        five = [f'2026-W{w}' for w in range(47, 52)]
        self.assertEqual(sb.week_interval([0.1, 0.2, 0.3, 0.2, 0.1], five), (None, None))
        self.assertIsNone(sb.week_difference([0.1, 0.2] * 5, [w for w in five for _ in 'ab'], ['a', 'b'] * 5, 'a', 'b')['low'])
        self.assertIsNotNone(sb.week_interval([0.1, 0.2, 0.3, 0.2, 0.1, 0.2], ['2026-W46', *five])[0])
        values = [0.05, -0.02, 0.01, 0.03, -0.01, 0.0, 0.02, -0.03]
        weeks = ['2026-W46', '2026-W47', '2026-W48', '2026-W48', '2026-W49', '2026-W50', '2026-W50', '2026-W51']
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


class MissingCloseTests(ScoreboardCase):
    def test_the_report_says_how_many_missing_closes_are_from_before_the_hourly_record(self):
        """evaluation/trigger_review/report.md, gap 11: the figure stands beside the missing closes, counted and never assumed."""
        began = KICK + timedelta(hours=1)
        later = (KICK + timedelta(days=1)).isoformat()

        def setup(root):
            write_snapshot(root, [lh_row(pick(home='Lazio'), lh.AH, -1.0, began, home=2.20, away=1.72)], began)
        rows = [pick(), pick(home='Ajax'), pick(home='PSV', kickoff_utc=later)]
        summary, _, files = self.build({'master': rows, 'Lucky_Picks': []}, setup=setup)
        block = summary['missing_closes']
        self.assertEqual(block['record_start_utc'], began.isoformat())
        self.assertEqual(block['lists'], {'master': {'graded': 3, 'missing': 3, 'before_record': 2},
                                          'Lucky_Picks': {'graded': 0, 'missing': 0, 'before_record': 0}})
        line = f'Picks with no closing price: master 3 of 3 graded picks (2 before it began). The hourly price record began on {began.day} '
        report = files['report.md'].decode('utf-8')
        self.assertIn(line, report)
        self.assertLess(report.index('### By list'), report.index(line))
        self.assertLess(report.index(line), report.index('### By lead time'))
        without, _, _ = self.build({'master': rows})  # no price record: nothing to say
        self.assertEqual(sb.missing_closes_text(without['missing_closes']), '')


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
        broken, rows = pet.clv_scoreboard_summary(Path('does-not-exist'), None, None, {'master': None}, None)
        self.assertEqual(rows, [])
        self.assertIn('unavailable', broken)
        self.assertIn('Unavailable:', '\n'.join(sb.report_lines(broken)))

    def test_pipeline_health_reads_this_reviews_coverage_only(self):
        import pipeline_health
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(pipeline_health.clv_coverage(root, self.clock)['status'], 'NOT_COMPUTED')
            items = sb.items_for(root, [], [], {'master': pd.DataFrame([pick()])}, self.clock, records=[])
            sb.build(root, items, ['master'], self.clock)
            block = pipeline_health.clv_coverage(root, self.clock)
            self.assertEqual((block['status'], block['all']['graded']), ('OK', 1))
            stale = pipeline_health.clv_coverage(root, self.clock + timedelta(days=1))
            self.assertEqual(stale['status'], 'NOT_COMPUTED')

    def test_nothing_that_decides_imports_the_scoreboard(self):
        """Reporting only: the weekly review, its A2, Lucky tier and home-against-away sections (research_a2_review,
        lucky_review, home_away_review, which only it may import; home_away_review and price_drift_review, two of its
        sections, also read lucky_review's graded figures), the one-time reviews (its week-resampled difference) and
        pipeline_health are its only importers."""
        importers = {'clv_scoreboard': set(), 'research_a2_review': set(), 'lucky_review': set(),
                     'home_away_review': set()}
        for path in REPO.glob('*.py'):
            tree = ast.parse(path.read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                for module in importers:
                    if module in names:
                        importers[module].add(path.name)
        self.assertEqual(importers['clv_scoreboard'],
                         {'price_edge_tracking.py', 'pipeline_health.py', 'research_a2_review.py',
                          'lucky_review.py', 'home_away_review.py', 'one_time_reviews.py'})
        self.assertEqual(importers['research_a2_review'], {'price_edge_tracking.py'})
        self.assertEqual(importers['lucky_review'],
                         {'price_edge_tracking.py', 'home_away_review.py', 'price_drift_review.py'})
        self.assertEqual(importers['home_away_review'], {'price_edge_tracking.py'})


def item(raw_clv, week, band, clv=None):
    """A per-pick row as pick_rows writes it (only the fields the aggregates read)."""
    return {'list': 'master', 'league': 'UEFA Europa League', 'fixture_key': f'{week}-{band}-{raw_clv}', 'week': week,
            'lead_band': band, 'line_side': sb.PLUS, 'raw_clv': raw_clv, 'clv': raw_clv if clv is None else clv,
            'close_ah_overround': 0.03, 'close_source': sb.COLLECTOR, 'probability_change_points': None,
            'line_history_move': None, 'locked_holdouts': [], 'kickoff_utc': None, 'no_close_reason': None}


class BasesTests(ScoreboardCase):
    """Follow-up (15 Dec 2026): the raw basis beside the margin-free one, and the AH overround at close."""

    def test_collector_ah_close_on_both_bases_with_the_pairs_overround(self):
        row = pick()  # Away +1.00 taken at 1.80; closes at 1.70 against Home -1.00 at 2.25
        obs = observation(row, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])
        summary, picks, _ = self.build({'master': [row]}, [obs])
        self.assertEqual(float(picks[0]['raw_close_price']), 1.70)
        self.assertAlmostEqual(float(picks[0]['raw_clv']), 1.80 / 1.70 - 1, places=12)
        self.assertAlmostEqual(float(picks[0]['clv']), 1.80 * devig([1.70, 2.25], method='power')[0] - 1, places=12)
        self.assertAlmostEqual(float(picks[0]['close_ah_overround']), 1 / 1.70 + 1 / 2.25 - 1, places=12)
        master = summary['lists']['master']
        self.assertAlmostEqual(master['raw_clv']['mean'], 1.80 / 1.70 - 1, places=12)
        self.assertAlmostEqual(master['ah_overround']['mean'], 1 / 1.70 + 1 / 2.25 - 1, places=12)

    def test_line_history_close_on_both_bases(self):
        row = pick()
        recorded = KICK - timedelta(minutes=30)

        def setup(root):
            write_snapshot(root, [lh_row(row, lh.AH, -1.0, recorded, home=2.20, away=1.72)], recorded)
        _, picks, _ = self.build({'master': [row]}, records=[board(recorded)], setup=setup)
        self.assertEqual(picks[0]['close_source'], sb.LINE_HISTORY)
        self.assertAlmostEqual(float(picks[0]['raw_clv']), 1.80 / 1.72 - 1, places=12)
        self.assertAlmostEqual(float(picks[0]['close_ah_overround']), 1 / 2.20 + 1 / 1.72 - 1, places=12)

    def test_same_settlement_closes_raw_only_where_one_selection_settles_as_the_pick(self):
        win = pick('Home win', 1.60, home='Lazio')  # AH -0.5: the 1X2 home price is its raw close
        plus = pick('Asian Handicap Away +0.50', 1.50, home='Celtic')  # +0.5: no single 1X2 selection
        quotes = one_x_two(1.65, 4.0, 5.5)
        summary, picks, _ = self.build({'master': [win, plus]}, [observation(win, quotes), observation(plus, quotes)])
        by_market = {p['market']: p for p in picks}
        self.assertAlmostEqual(float(by_market['Home win']['raw_clv']), 1.60 / 1.65 - 1, places=12)
        self.assertEqual(by_market['Asian Handicap Away +0.50']['raw_clv'], '')
        self.assertNotEqual(by_market['Asian Handicap Away +0.50']['clv'], '')
        self.assertEqual(by_market['Home win']['close_ah_overround'], '')  # a 1X2 close is not an AH pair
        master = summary['lists']['master']
        self.assertEqual((master['raw_clv']['n'], master['clv']['n'], master['ah_overround']['n']), (1, 2, 0))

    def test_archived_over_1_5_raw_and_double_chance_12_margin_free_only(self):
        over, twelve = pick('Over 1.5', 1.30, home='Lazio'), pick('Double Chance 12', 1.35, home='Celtic')
        over_fair = devig([1.28, 3.80], method='power')
        recorded = KICK - timedelta(minutes=30)

        def setup(root):
            write_snapshot(root, [lh_row(twelve, lh.ONE_X_TWO, None, recorded, home=1.65, draw=4.0, away=5.5)],
                           recorded)
        obs = observation(over, [('over_1_5', 1.28, over_fair[0]), ('under_1_5', 3.80, over_fair[1])])
        _, picks, _ = self.build({'research list': [over, twelve]}, [obs], records=[board(recorded)], setup=setup)
        by_home = {p['home_team']: p for p in picks}
        self.assertAlmostEqual(float(by_home['Lazio']['raw_clv']), 1.30 / 1.28 - 1, places=12)
        self.assertEqual(by_home['Celtic']['raw_clv'], '')
        self.assertEqual({p['line_side'] for p in picks}, {sb.OTHER})


class SplitTests(ScoreboardCase):
    def test_lead_bands_and_line_sides(self):
        self.assertEqual([sb.lead_band(h) for h in (0, 1.99, 2, 3.5, 4, 7.99, 8, 30)],
                         ['<2h', '<2h', '2-4h', '2-4h', '4-8h', '4-8h', '8h+', '8h+'])
        self.assertIsNone(sb.lead_band(-0.5))
        self.assertIsNone(sb.lead_band(None))
        self.assertEqual([sb.line_side('AH', x) for x in (1.0, 0.25, 0.0, -0.25, -1.5)],
                         [sb.PLUS, sb.PLUS, sb.ZERO, sb.MINUS, sb.MINUS])
        self.assertEqual(sb.line_side('OVER_1_5', 1.5), sb.OTHER)

    def test_picks_carry_their_lead_time_and_line_side(self):
        rows = [pick(home='Lazio', snapshot_captured_utc=(KICK - timedelta(minutes=90)).isoformat()),
                pick('Asian Handicap Home -0.25', home='Ajax'),  # captured 6h before kickoff
                pick('Asian Handicap Away +0.00', home='PSV', snapshot_captured_utc=(KICK - timedelta(hours=9))
                     .isoformat())]
        summary, picks, _ = self.build({'master': rows})
        by_home = {p['home_team']: p for p in picks}
        self.assertEqual((by_home['Lazio']['lead_band'], float(by_home['Lazio']['lead_hours'])), ('<2h', 1.5))
        self.assertEqual((by_home['Ajax']['lead_band'], by_home['Ajax']['line_side']), ('4-8h', sb.MINUS))
        self.assertEqual((by_home['PSV']['lead_band'], by_home['PSV']['line_side']), ('8h+', sb.ZERO))
        self.assertEqual(list(summary['lead_time']['master']), ['<2h', '2-4h', '4-8h', '8h+'])
        self.assertEqual([f['graded_picks'] for f in summary['lead_time']['master'].values()], [1, 0, 1, 1])
        self.assertEqual([f['graded_picks'] for f in summary['line_side']['master'].values()], [1, 1, 1, 0])

    def test_holdout_picks_count_in_the_splits_but_are_never_listed(self):
        held = pick(league='Premier League', home='Arsenal', away='Chelsea')
        summary, picks, _ = self.build({'master': [held, pick()]})
        self.assertEqual(summary['lead_time']['master']['4-8h']['graded_picks'], 2)
        self.assertEqual(summary['lead_time']['master']['4-8h']['in_locked_holdout'], 1)
        self.assertEqual(len(picks), 1)


class FindingTests(unittest.TestCase):
    weeks = [f'2026-W{w}' for w in range(45, 51)]

    def test_prices_moving_against_the_picks_and_growing_with_lead_time(self):
        items = [item(-0.002 + 0.001 * k, w, '<2h') for w in self.weeks for k in range(3)]
        items += [item(-0.030 + 0.002 * k, w, '8h+') for w in self.weeks for k in range(3)]
        found = sb.findings(items)
        self.assertEqual((found['moves_against'], found['grows_with_lead_time']), ('against', 'grows'))
        self.assertTrue(found['moves_against_text'].startswith('Yes: prices moved against the picks'))
        self.assertTrue(found['grows_with_lead_time_text'].startswith('Yes: it grows with lead time'))
        gap = found['lead_time_difference']
        self.assertAlmostEqual(gap['difference'], -0.027, places=12)
        self.assertLess(gap['high'], 0)
        self.assertEqual((gap['n_first'], gap['n_second']), (18, 18))

    def test_no_clear_move_and_no_change_with_lead_time(self):
        items = [item(v, w, band) for w in self.weeks for band in ('<2h', '8h+') for v in (-0.01, 0.01)]
        found = sb.findings(items)
        self.assertEqual((found['moves_against'], found['grows_with_lead_time']), ('unclear', 'unclear'))
        self.assertIn('spans zero', found['moves_against_text'])

    def test_too_few_weeks_or_a_missing_band_is_not_answerable(self):
        few = sb.findings([item(-0.02, '2026-W50', '<2h'), item(-0.03, '2026-W51', '8h+')])
        self.assertEqual((few['moves_against'], few['grows_with_lead_time']), ('not answerable', 'not answerable'))
        self.assertIn('fewer than 6', few['moves_against_text'])
        short_only = sb.findings([item(-0.02, w, '<2h') for w in self.weeks])
        self.assertEqual(short_only['moves_against'], 'against')
        self.assertEqual(short_only['grows_with_lead_time'], 'not answerable')
        self.assertIsNone(short_only['lead_time_difference']['difference'])
        self.assertEqual(sb.findings([])['moves_against'], 'not answerable')

    def test_week_difference_is_reproducible(self):
        values = [0.01, -0.02, 0.0, -0.03, 0.02, -0.01, 0.0, -0.02, 0.01, -0.01, 0.0, -0.03]
        weeks = [w for w in self.weeks for _ in range(2)]
        bands = ['<2h', '8h+'] * 6
        self.assertEqual(sb.week_difference(values, weeks, bands, '<2h', '8h+'),
                         sb.week_difference(values, weeks, bands, '<2h', '8h+'))


class ReportTests(ScoreboardCase):
    def test_weekly_report_has_both_bases_and_the_lead_time_split_and_report_md_adds_line_sides(self):
        import price_edge_tracking as pet
        row = pick()
        obs = observation(row, [('Asian Handicap Away +1.00', 1.70, None), ('Asian Handicap Home -1.00', 2.25, None)])
        summary, _, files = self.build({'master': [row]}, [obs])
        frozen = json.loads((REPO / 'tests' / 'fixtures' / 'price_edge_summary_2026-12-13.json')
                            .read_text(encoding='utf-8'))
        weekly = pet.report({**frozen, 'clv_scoreboard': summary})
        for text in ('### Do prices move against the picks after the forecast?', 'Raw CLV (n)', 'Margin-free CLV (n)',
                     'Pinnacle AH overround at close (n)', '### By lead time (hours from the forecast run to kickoff)',
                     '| master | 4-8h | 1 | 1 | 1 (100%) | +5.9% (1) |'):
            self.assertIn(text, weekly)
        self.assertNotIn('### By line side', weekly)
        report = files['report.md'].decode('utf-8')
        self.assertIn('### By line side (the line the pick settles as)', report)
        self.assertIn('| master | plus lines | 1 |', report)

    def test_an_earlier_v1_summary_renders_on_the_margin_free_basis_only(self):
        summary, _, _ = self.build({'master': [pick()]})
        v1 = {k: v for k, v in summary.items() if k not in ('findings', 'lead_time', 'line_side')}
        v1['lists'] = {n: {k: v for k, v in f.items() if k not in ('raw_clv', 'ah_overround')}
                       for n, f in summary['lists'].items()}
        v1['leagues'] = {n: {league: {k: v for k, v in f.items() if k not in ('raw_clv', 'ah_overround')}
                             for league, f in leagues.items()} for n, leagues in summary['leagues'].items()}
        text = '\n'.join(sb.report_lines(v1))
        self.assertIn('| Mean CLV | 95% interval |', text)
        self.assertNotIn('Raw CLV (n)', text)
        self.assertNotIn('both bases', text)
        self.assertNotIn('By lead time', text)


if __name__ == '__main__':
    unittest.main()
