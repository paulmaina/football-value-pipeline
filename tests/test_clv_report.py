import json
import math
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pandas as pd

import clv_report

KICK = '2026-10-18T16:30:00+00:00'
FIXTURE = {'league': 'La Liga', 'home_team': 'Levante', 'away_team': 'Athletic Bilbao',
           'kickoff_utc': KICK, 'odds_event_id': 'e1'}


def quote(book, selection, odds, fair=None):
    return {'bookmaker': book, 'selection': selection, 'decimal_odds': odds, 'fair_probability': fair}


def observation(observed, quotes, fixture=FIXTURE):
    """Build real collector evidence, including payload, timestamps and devig."""
    from closing_odds import normalize
    from performance_tracking import utc
    books = {}
    for q in quotes:
        books.setdefault(q['bookmaker'], []).append(q)
    payload = {'id': fixture['odds_event_id'], 'commence_time': fixture['kickoff_utc'],
               'home_team': fixture['home_team'], 'away_team': fixture['away_team'], 'bookmakers': []}
    updated = (utc(observed) - timedelta(seconds=1)).isoformat()
    for book, rows in books.items():
        markets = []
        sides = {q['selection']: q for q in rows if q['selection'] in ('home', 'draw', 'away')}
        if sides:
            probabilities = {k: 1 / q['decimal_odds'] for k, q in sides.items()}
            if book == 'pinnacle' and len(sides) == 1:
                probabilities = {k: q['fair_probability'] or 1 / q['decimal_odds'] for k, q in sides.items()}
            for side in ('home', 'draw', 'away'):
                if side not in probabilities:
                    probabilities[side] = (1 - sum(probabilities.values())) / (3 - len(probabilities))
            markets.append({'key': 'h2h', 'last_update': updated, 'outcomes': [
                {'name': fixture['home_team'] if k == 'home' else fixture['away_team'] if k == 'away' else 'Draw',
                 'price': 1 / p} for k, p in probabilities.items()]})
        for q in rows:
            if q['selection'].startswith('over_'):
                line = float(q['selection'][5:].replace('_', '.'))
                markets.append({'key': 'totals', 'last_update': updated, 'outcomes': [
                    {'name': 'Over', 'point': line, 'price': q['decimal_odds']},
                    {'name': 'Under', 'point': line, 'price': 1 / (1 - 1 / q['decimal_odds'])}]})
        handicaps = [q for q in rows if q['selection'].startswith('Asian Handicap')]
        if handicaps:
            markets.append({'key': 'spreads', 'last_update': updated, 'outcomes': [
                {'name': fixture['home_team'] if 'Home' in q['selection'] else fixture['away_team'],
                 'point': float(q['selection'].split()[-1]), 'price': q['decimal_odds']} for q in handicaps]})
        payload['bookmakers'].append({'key': book, 'last_update': updated, 'markets': markets})
    return normalize(fixture, payload, utc(observed))


def decision(market, odds, bookmaker, evaluated='2026-10-17T10:00:00+00:00', **extra):
    return {'league': 'La Liga', 'home_team': 'Levante', 'away_team': 'Athletic Bilbao',
            'kickoff_utc': KICK, 'evaluated_at_utc': evaluated, 'market': market,
            'bookmaker': bookmaker, 'offered_decimal_odds': odds, 'decision': 'REJECTED', **extra}


def write_root(root, observations, decisions_by_file):
    (root / 'closing_odds' / 'observations').mkdir(parents=True)
    for i, obs in enumerate(observations):
        (root / 'closing_odds' / 'observations' / f"{__import__('closing_odds').digest(obs)}.json").write_text(json.dumps(obs))
    (root / 'raw' / 'shortlist_history').mkdir(parents=True)
    for i, rows in enumerate(decisions_by_file):
        pd.DataFrame(rows).to_csv(root / 'raw' / 'shortlist_history' / f'conservative_decisions_{i}.csv', index=False)


CLOSE = [quote('pinnacle', 'home', 2.5, 0.38), quote('pinnacle', 'draw', 3.4, 0.28),
         quote('pinnacle', 'away', 2.9, 0.34), quote('1xbet', 'home', 2.45, 0.37),
         quote('pinnacle', 'over_2_5', 1.9, 0.5), quote('pinnacle', 'Asian Handicap Home -0.50', 2.5),
         quote('pinnacle', 'Asian Handicap Away +0.50', 1.6)]


class LabelTests(unittest.TestCase):
    def test_market_labels_and_families(self):
        cases = {'Home win': ('home', '1X2'), 'Draw': ('draw', '1X2'), 'Double Chance X2': ('draw_away', 'Double chance'),
                 'Over 1.5': ('over_1_5', 'Goal totals'), 'Under 3.5': ('under_3_5', 'Goal totals'),
                 'Both Teams to Score - Yes': ('btts_yes', 'BTTS'),
                 'Asian Handicap Away +2.00': ('Asian Handicap Away +2.00', 'Asian handicap')}
        for market, (key, family) in cases.items():
            self.assertEqual((clv_report.selection_key(market), clv_report.market_family(market)), (key, family))
        self.assertIsNone(clv_report.selection_key('Correct Score 1-0'))
        self.assertEqual(clv_report.market_family('Correct Score 1-0'), 'Other')

    def test_fair_closing_prices(self):
        fair = clv_report.fair_closing_prices(CLOSE)
        self.assertAlmostEqual(fair['draw_away'], 0.62)
        self.assertAlmostEqual(fair['home_draw'], 0.66)
        self.assertNotIn('Asian Handicap Away +1.00', fair)
        self.assertAlmostEqual(fair['Asian Handicap Home -0.50'] + fair['Asian Handicap Away +0.50'], 1.0)
        self.assertLess(fair['Asian Handicap Home -0.50'], 1 / 2.5 / (1 / 2.5 + 1 / 1.6))  # power shades the longshot
        self.assertEqual(fair['home'], 0.38)  # 1xBet never sets the fair reference


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def test_clv_measures_latest_entry_and_close(self):
        early = observation('2026-10-18T16:24:30+00:00', [quote('pinnacle', 'home', 2.2, 0.45)])
        late = observation('2026-10-18T16:26:00+00:00', CLOSE)
        write_root(self.root, [late, early], [
            [decision('Home win', 2.6, '1xBet', evaluated='2026-10-16T10:00:00+00:00')],
            [decision('Home win', 2.7, '1xBet', market_probability=0.36, raw_dc_probability=0.42),
             decision('Asian Handicap Home -0.50', 2.6, 'Pinnacle'),
             decision('Over 2.5', 2.0, 'Pinnacle', decision='SHORTLISTED'),
             decision('Draw', None, 'Pinnacle'),
             decision('Away win', 3.0, 'Pinnacle', evaluated='2026-10-18T17:00:00+00:00'),  # after kickoff
             decision('Correct Score 1-0', 7.0, 'Pinnacle')]])
        frame = clv_report.candidate_clv(self.root).set_index('market')
        self.assertEqual(sorted(frame.index), ['Asian Handicap Home -0.50', 'Home win', 'Over 2.5'])
        home = frame.loc['Home win']
        self.assertEqual(home['offered_decimal_odds'], 2.7)  # latest pre-kickoff evaluation
        fair_home = clv_report.fair_closing_prices(late['quotes'])['home']
        self.assertAlmostEqual(home['clv_vs_pinnacle_fair'], 2.7 * fair_home - 1)  # latest observation wins
        self.assertAlmostEqual(home['same_book_price_clv'], 2.7 / 2.45 - 1)
        self.assertAlmostEqual(home['model_gap'], 0.06)
        self.assertAlmostEqual(home['market_move'], fair_home - 0.36)
        self.assertEqual(home['hours_bucket'], '24-48h')  # 30.5 hours before kickoff
        handicap = frame.loc['Asian Handicap Home -0.50']
        self.assertTrue(math.isnan(handicap['model_gap']))
        self.assertAlmostEqual(handicap['same_book_price_clv'], 2.6 / 2.5 - 1)
        self.assertEqual(frame.loc['Over 2.5', 'decision_group'], 'shortlisted')

    def test_report_files_summary_and_movement(self):
        moves = [(0.05, 0.02), (-0.04, -0.01), (0.03, 0.01), (-0.02, 0.01)]
        rows, observations = [], []
        for i, (gap, move) in enumerate(moves):
            fixture = {**FIXTURE, 'home_team': f'Home{i}', 'kickoff_utc': f'2026-10-1{i}T16:30:00+00:00'}
            observations.append(observation(f'2026-10-1{i}T16:26:00+00:00', [quote('pinnacle', 'home', 2.0, 0.5 + move)], fixture))
            rows.append({**decision('Home win', 2.1, 'Pinnacle', evaluated=f'2026-10-1{i}T10:00:00+00:00',
                                    market_probability=0.5, raw_dc_probability=0.5 + gap),
                         'home_team': f'Home{i}', 'kickoff_utc': fixture['kickoff_utc']})
        write_root(self.root, observations, [rows])
        clock = datetime(2026, 10, 23, tzinfo=timezone.utc)
        summary = clv_report.build_report(self.root, clock=clock)
        out = self.root / clv_report.OUTPUT_DIR
        self.assertEqual((summary['candidates'], summary['fixtures'], summary['generated_at_utc']),
                         (4, 4, clock.isoformat()))
        self.assertEqual(summary['market_move_towards_model']['sign_agreement'], 0.75)
        self.assertEqual(summary['positive_cells'][0]['entry_bookmaker'], 'Pinnacle')
        self.assertFalse(summary['automatic_production_change'])
        for name in ('candidates.csv', 'by_market_bookmaker.csv', 'by_hours_before_kickoff.csv', 'summary.json', 'report.md'):
            self.assertTrue((out / name).is_file(), name)
        json.loads((out / 'summary.json').read_text())
        report = (out / 'report.md').read_text(encoding='utf-8')
        self.assertIn('1X2 @ Pinnacle', report)
        self.assertIn('sign agreement 75%', report)

    def test_plain_and_gzip_decision_files_give_the_same_report(self):
        import decision_history
        late = observation('2026-10-18T16:26:00+00:00', CLOSE)
        files = [[decision('Home win', 2.6, '1xBet', evaluated='2026-10-16T10:00:00+00:00')],
                 [decision('Home win', 2.7, '1xBet', market_probability=0.36, raw_dc_probability=0.42),
                  decision('Asian Handicap Home -0.50', 2.6, 'Pinnacle'),
                  decision('Over 2.5', 2.0, 'Pinnacle', decision='SHORTLISTED')],
                 [decision('Home win', 2.65, 'Pinnacle', evaluated='2026-10-17T10:00:00+00:00')]]
        clock = datetime(2026, 10, 19, tzinfo=timezone.utc)
        outputs = {}
        for form in ('plain', 'gzip', 'mixed'):
            root = self.root / form
            write_root(root, [late], files)
            history = root / 'raw' / 'shortlist_history'
            for i, path in enumerate(sorted(history.glob('*.csv'))):
                if form == 'gzip' or (form == 'mixed' and i % 2):
                    path.with_name(path.name + '.gz').write_bytes(decision_history.gzip_bytes(path.read_bytes()))
                    path.unlink()
            summary = clv_report.build_report(root, root / 'out', clock=clock)
            outputs[form] = summary, {p.name: p.read_bytes() for p in sorted((root / 'out').iterdir())}
        self.assertEqual(outputs['plain'][0]['entry_files'], 3)
        self.assertGreater(outputs['plain'][0]['candidates'], 0)
        self.assertEqual(outputs['gzip'], outputs['plain'])
        self.assertEqual(outputs['mixed'], outputs['plain'])

    def test_empty_inputs_and_statistics_helpers(self):
        summary = clv_report.build_report(self.root, self.root / 'out')
        self.assertEqual(summary['status'], 'NO_CANDIDATES_WITH_PINNACLE_CLOSE')
        self.assertIn('No priced candidate', (self.root / 'out' / 'report.md').read_text(encoding='utf-8'))
        self.assertEqual(clv_report.summarize(pd.Series([], dtype=float))['n'], 0)
        single = clv_report.summarize(pd.Series([0.02]))
        self.assertEqual((single['n'], single['t_stat']), (1, None))
        stats = clv_report.summarize(pd.Series([0.01, 0.03]))
        self.assertAlmostEqual(stats['t_stat'], 0.02 / (0.01414213562 / math.sqrt(2)), places=5)
        self.assertEqual(clv_report.movement(pd.DataFrame())['correlation'], None)
        self.assertIsNone(clv_report._finite(float('nan')))
        self.assertEqual((clv_report._pct(None), clv_report._num(float('nan'))), ('—', '—'))

    def test_cli(self):
        write_root(self.root, [observation('2026-10-18T16:26:00+00:00', CLOSE)],
                   [[decision('Home win', 2.7, '1xBet')]])
        self.assertEqual(clv_report.main(['--root-dir', str(self.root), '--output-dir', str(self.root / 'cli')]), 0)
        self.assertEqual(json.loads((self.root / 'cli' / 'summary.json').read_text())['candidates'], 1)


class PickViewTests(unittest.TestCase):
    """CLV of frozen picks at their own price, and the one-row-per-fixture view beside the per-pick figures."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    @staticmethod
    def pick(market, odds, captured='2026-10-17T10:00:00+00:00', **extra):
        return {'league': 'La Liga', 'home_team': 'Levante', 'away_team': 'Athletic Bilbao', 'kickoff_utc': KICK,
                'market': market, 'offered_decimal_odds': odds, 'snapshot_captured_utc': captured, **extra}

    def test_pick_clv_is_the_frozen_price_against_the_pinnacle_fair_close(self):
        late = observation('2026-10-18T16:26:00+00:00', CLOSE)
        write_root(self.root, [late], [])
        closes = clv_report.load_closes(self.root)
        fair = clv_report.fair_closing_prices(late['quotes'])
        picks = [self.pick('Home win', '2.7'), self.pick('Asian Handicap Home -0.50', 2.6),
                 self.pick('Double Chance X2', 1.7),
                 self.pick('Corners Over 9.5', 1.9),  # no closing selection for the market
                 self.pick('Home win', ''),  # no usable price
                 self.pick('Home win', 2.7, captured='2026-10-18T16:27:00+00:00'),  # captured after the quote
                 self.pick('Home win', 2.7, captured=None),
                 self.pick('Home win', 2.7, home_team='Somebody Else'),  # no observation for the fixture
                 self.pick('Home win', 2.7, kickoff_utc='not a time')]
        values = clv_report.pick_clv(picks, closes)
        self.assertAlmostEqual(values[0], 2.7 * fair['home'] - 1)
        self.assertAlmostEqual(values[1], 2.6 * fair['Asian Handicap Home -0.50'] - 1)
        self.assertAlmostEqual(values[2], 1.7 * (fair['draw'] + fair['away']) - 1)
        self.assertEqual(values[3:], [None] * 6)
        self.assertEqual(clv_report.pick_clv([], closes), [])

    def test_a_match_with_several_picks_counts_once_in_the_fixture_view(self):
        first = dict(league='La Liga', home_team='Levante', away_team='Athletic Bilbao', kickoff_utc=KICK, week='2026-W42')
        second = {**first, 'home_team': 'Getafe'}
        rows = [{**first, 'unit_profit': 0.5}, {**first, 'unit_profit': -1.0}, {**first, 'unit_profit': ''},
                {**second, 'unit_profit': '0.2'}]
        view = clv_report.fixture_view(rows, [0.02, None, -0.04, 0.01])
        self.assertEqual((view['picks'], view['fixtures_with_picks']), (4, 2))
        self.assertEqual((view['per_pick']['clv']['n'], view['per_pick']['clv']['independent_fixtures']), (3, 2))
        self.assertAlmostEqual(view['per_pick']['clv']['mean'], (0.02 - 0.04 + 0.01) / 3)
        self.assertAlmostEqual(view['per_pick']['return']['mean'], (0.5 - 1.0 + 0.2) / 3)
        self.assertEqual(view['per_fixture']['clv']['n'], 2)
        self.assertAlmostEqual(view['per_fixture']['clv']['mean'], ((0.02 - 0.04) / 2 + 0.01) / 2)
        self.assertAlmostEqual(view['per_fixture']['return']['mean'], ((0.5 - 1.0) / 2 + 0.2) / 2)
        by_key = {f['home_team']: f for f in view['fixtures']}
        self.assertEqual({k: by_key['Levante'][k] for k in ('picks', 'picks_with_close', 'settled_picks', 'week')},
                         {'picks': 3, 'picks_with_close': 2, 'settled_picks': 2, 'week': '2026-W42'})
        self.assertAlmostEqual(by_key['Levante']['mean_clv'], -0.01)
        self.assertAlmostEqual(by_key['Levante']['mean_unit_profit'], -0.25)
        self.assertEqual(set(view['fixtures'][0]), set(clv_report.FIXTURE_VIEW_COLUMNS))
        json.dumps(view, allow_nan=False)
        # No close at all: the view still holds returns, and an empty list is an empty view.
        returns_only = clv_report.fixture_view(rows, [None] * 4)
        self.assertEqual((returns_only['per_pick']['clv']['n'], returns_only['per_fixture']['return']['n']), (0, 2))
        self.assertIsNone(returns_only['fixtures'][0]['mean_clv'])
        empty = clv_report.fixture_view([], [])
        self.assertEqual((empty['picks'], empty['fixtures'], empty['per_fixture']['clv']['mean']), (0, [], None))

    def test_the_headline_table_leads_with_clv(self):
        first = dict(league='La Liga', home_team='Levante', away_team='Athletic Bilbao', kickoff_utc=KICK)
        rows = [{**first, 'unit_profit': 0.5}, {**first, 'unit_profit': -1.0},
                {**first, 'home_team': 'Getafe', 'unit_profit': 0.2}, {**first, 'home_team': 'Elche', 'unit_profit': 0.3}]
        view = clv_report.fixture_view(rows, [0.02, -0.04, 0.01, 0.03], raw=[0.04, -0.02, 0.03, None])
        table = clv_report.headline_table({'': view})
        header = table[0].split(' | ')
        self.assertLess(header.index('Raw closing value'), header.index('After the margin (n)'))
        self.assertLess(header.index('After the margin (n)'), header.index('Return per unit'))
        self.assertEqual(len(table), 4)
        # raw first, with its own count and beaten closes; the same after the margin; one kickoff week, so no interval
        self.assertEqual(table[2], '| per pick | 3 | +1.7% | — | 67% | +0.5% (4) | — | 4 | +0.0% | — |')
        self.assertEqual(table[3], "| per fixture (a match's picks averaged) | 2 | +2.0% | — | 100% | +1.0% (3) | — | 3 | +8.3% | — |")
        labelled = clv_report.headline_table({'value': view, 'cagey': clv_report.fixture_view([], [])})
        self.assertTrue(labelled[0].startswith('| List | View |'))
        self.assertIn('| cagey | per pick | 0 | — | — | — | — | — | 0 | — | — |', labelled)
        self.assertEqual(len(labelled), 6)
        self.assertIn('less noisy', clv_report.HEADLINE_NOTE)
        # A view saved before the raw figure (23 Dec 2026) still prints, its margin-free figures in place.
        for part in ('per_pick', 'per_fixture'):
            view[part].pop('raw_clv')
        self.assertIn('| per pick | 0 | — | — | — | +0.5% (4) |', clv_report.headline_table({'': view})[2])

    def test_the_headline_intervals_resample_whole_kickoff_weeks_from_six(self):
        def view(weeks):
            rows = [dict(league='La Liga', home_team=f'Home {w} {i}', away_team='Athletic Bilbao', unit_profit=0.1 * w,
                         kickoff_utc=(pd.Timestamp(KICK) + pd.Timedelta(weeks=w)).isoformat())
                    for w in range(weeks) for i in range(3)]
            closes = [0.01 * int(r['home_team'].split()[1]) for r in rows]  # the same within a week
            return clv_report.fixture_view(rows, closes, raw=[c + 0.02 for c in closes])
        five, six = view(5), view(6)
        for scope in ('per_pick', 'per_fixture'):
            for measure in ('raw_clv', 'clv', 'return'):
                self.assertEqual((five[scope][measure]['weeks'], five[scope][measure]['low']), (5, None))
                self.assertEqual(six[scope][measure]['weeks'], 6)
                self.assertLess(six[scope][measure]['low'], six[scope][measure]['mean'])
                self.assertGreater(six[scope][measure]['high'], six[scope][measure]['mean'])
        raw, free = six['per_pick']['raw_clv'], six['per_pick']['clv']
        self.assertAlmostEqual(raw['low'] - free['low'], 0.02)  # the same weeks are drawn for both
        # three equal picks a week carry no more information than one: far wider than 18 separate picks would give
        self.assertGreater(free['high'] - free['low'], 0.02)
        text = '\n'.join(clv_report.headline_table({'': six}))
        self.assertIn(f"{raw['low']:+.1%} to {raw['high']:+.1%}", text)

    def test_the_raw_closing_value_is_the_price_against_pinnacles_own_close(self):
        write_root(self.root, [observation('2026-10-18T16:26:00+00:00', CLOSE)], [])
        closes = clv_report.load_closes(self.root)
        fair = next(iter(closes.values()))['fair']
        found = clv_report.pick_closes([self.pick('Asian Handicap Away +0.50', 1.68), self.pick('Asian Handicap Away +0.50', 1.52),
                                        self.pick('Double Chance X2', 1.7), self.pick('Asian Handicap Away +0.50', 1.68, captured=None)],
                                       closes)
        self.assertAlmostEqual(found[0][0], 1.68 / 1.6 - 1)
        self.assertAlmostEqual(found[1][0], 1.52 / 1.6 - 1)
        self.assertAlmostEqual(found[0][1], 1.68 * fair['Asian Handicap Away +0.50'] - 1)
        self.assertLess(found[0][1], found[0][0])  # the margin counts against the pick
        self.assertIsNone(found[2][0])  # Pinnacle's feed holds no raw double-chance price
        self.assertIsNotNone(found[2][1])
        self.assertEqual(found[3], (None, None))


if __name__ == '__main__':
    unittest.main()


class WorkbookSheetTests(unittest.TestCase):
    def clv_sheet_text(self, root):
        import excel_book as xb
        import performance_report_layout as layout
        path = layout.write(root, root / 'readable' / layout.REPORT_NAME, {})
        return ' | '.join(str(v) for v in xb.read_workbook(path)['cells']['Technical'].values())

    def test_sheet_from_report_and_placeholder(self):
        from performance_report_technical import clv_reading
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertIn('No candidate CLV report yet', self.clv_sheet_text(root))
            rows = [{**decision('Asian Handicap Home -0.50', 2.1, 'Pinnacle', evaluated=f'2026-10-1{i}T10:00:00+00:00',
                                market_probability=0.5, raw_dc_probability=0.55),
                     'home_team': f'Home{i}', 'kickoff_utc': f'2026-10-1{i}T16:30:00+00:00'} for i in range(3)]
            observations = [observation(f'2026-10-1{i}T16:26:00+00:00', [quote('pinnacle', 'Asian Handicap Home -0.50', 2.0),
                                                                                quote('pinnacle', 'Asian Handicap Away +0.50', 1.9)],
                                        {**FIXTURE, 'home_team': f'Home{i}', 'kickoff_utc': f'2026-10-1{i}T16:30:00+00:00'})
                            for i in range(3)]
            write_root(root, observations, [rows])
            clv_report.build_report(root)
            text = self.clv_sheet_text(root)
            self.assertNotIn('No candidate CLV report yet', text)
            for expected in ('Every priced Asian handicap candidate, by entry bookmaker', 'Pinnacle', 'Small sample',
                             'Master, since start', 'Lucky_Picks, last 7 days'):
                self.assertIn(expected, text)
        self.assertEqual([clv_reading(n, t) for n, t in ((10, 5), (40, 2.5), (40, -3), (40, 0.5), (40, None))],
                         ['Small sample', 'Positive (t >= 2)', 'Negative (t <= -2)',
                          'Not distinguishable from zero', 'Not distinguishable from zero'])


class EvidenceRegressionTests(unittest.TestCase):
    def test_invalid_closing_evidence_is_rejected_and_reported(self):
        import copy
        from closing_odds import digest
        from performance_tracking import utc
        valid = observation('2026-10-18T16:26:00+00:00', CLOSE)
        bad = []
        for timestamp in ('2026-10-18T16:31:00+00:00', '2026-10-18T15:00:00+00:00'):
            obs = copy.deepcopy(valid)
            obs['observed_at_utc'] = timestamp
            bad.append(obs)
        tampered = copy.deepcopy(valid)
        tampered['quotes'][0]['fair_probability'] = 0.99
        bad.append(tampered)
        stale = copy.deepcopy(valid)
        for book in stale['payload']['bookmakers']:
            for market in book['markets']:
                market['last_update'] = '2026-10-18T16:00:00+00:00'
        bad.append(stale)
        for obs in bad:
            with self.subTest(obs=obs['observed_at_utc']), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_root(root, [obs], [[decision('Home win', 2.7, 'Pinnacle')]])
                summary = clv_report.build_report(root, clock=utc('2026-10-18T18:00:00+00:00'))
                self.assertEqual(summary['candidates'], 0)
                self.assertEqual(summary['rejected_observation_files'], [digest(obs)+'.json'])

    def test_close_must_follow_entry_match_exact_kickoff_and_not_exceed_clock(self):
        from performance_tracking import utc
        valid = observation('2026-10-18T16:26:00+00:00', CLOSE)
        for entry, clock in ((decision('Home win', 2.7, 'Pinnacle', evaluated='2026-10-18T16:28:00+00:00'), None),
                             ({**decision('Home win', 2.7, 'Pinnacle'), 'kickoff_utc': '2026-10-18T16:40:00+00:00'}, None),
                             (decision('Home win', 2.7, 'Pinnacle'), utc('2026-10-18T16:25:00+00:00'))):
            with self.subTest(entry=entry, clock=clock), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_root(root, [valid], [[entry]])
                self.assertTrue(clv_report.candidate_clv(root, clock=clock).empty)

    def test_repeated_markets_do_not_increase_independent_fixture_confidence(self):
        values = pd.Series([.01, .01, .01, .01, .01, -.02])
        fixtures = pd.Series(list('abcdef'))
        original = clv_report.summarize(values, fixtures)
        repeated = clv_report.summarize(pd.concat([values]*20, ignore_index=True),
                                        pd.concat([fixtures]*20, ignore_index=True))
        self.assertEqual(repeated['n'], 120)
        self.assertEqual(repeated['independent_fixtures'], 6)
        self.assertAlmostEqual(original['standard_error'], repeated['standard_error'])
        self.assertAlmostEqual(original['t_stat'], repeated['t_stat'])
        from performance_report_technical import clv_reading
        self.assertEqual(clv_reading(repeated['independent_fixtures'], repeated['t_stat']), 'Small sample')
