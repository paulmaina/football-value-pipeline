"""Recording a real Lucky treble (treble_ledger.py): read from main, saved only when confirmed, settled as the reports
settle a Lucky treble at the odds typed, and never published. Every bet here is invented, in a temporary folder."""
import contextlib
from datetime import datetime, timedelta, timezone
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import bet_ledger
import excel_book as xb
import excel_fixtures as fx
import lucky_multibet as lm
import lucky_sets as ls
from offline_test_case import OfflineQuotePolicyTestCase
import performance_excel
import performance_report_data as data
import performance_report_layout as layout
import treble_ledger as tl

REPO = Path(__file__).resolve().parent.parent
RUN, LOCKS = '2026-12-26T08:00:00+00:00', '2026-12-26T14:40:00+00:00'
NOW = datetime(2026, 12, 26, 9, tzinfo=timezone.utc)
LATER = datetime(2026, 12, 29, tzinfo=timezone.utc)
LEAGUE = 'Premier League'


def pick(home, away, side, line, price, hour, bet=1, legs=3, **extra):
    return {'kickoff_utc': f'2026-12-26T{hour}:00:00+00:00', 'league': LEAGUE, 'home_team': home, 'away_team': away,
            'market': f'Asian Handicap {side.title()} {line:+.2f}', 'handicap_side': side, 'handicap_line': line,
            'offered_decimal_odds': price, 'lucky_bet': bet, 'lucky_bet_legs': legs, 'lucky_flag': None,
            'lucky_score': 0.8, **extra}


FIRST = [pick('Arsenal', 'Chelsea', 'home', 0.25, 1.25, 15), pick('Everton', 'Fulham', 'home', -0.75, 1.40, 17),
         pick('Leeds United', 'Burnley', 'away', 1.0, 1.30, 20)]
SECOND = [pick('Brentford', 'Sunderland', 'away', 1.0, 1.35, 20, bet=2),
          pick('Liverpool', 'Aston Villa', 'home', 0.0, 1.45, 18, bet=2),
          pick('Newcastle United', 'Tottenham Hotspur', 'home', 0.5, 1.28, 19, bet=2)]
LISTED = 1.25 * 1.40 * 1.30


def run(picks, made=RUN, flags=None, status='open', start=RUN):
    """A forecast run's Lucky record, as its run summary holds it."""
    return {'version': 'lucky-picks-v13', 'generated_at_utc': made, 'status': status, 'flags': flags or {},
            'picks': picks, 'set': {'start_utc': start, 'locks_utc': LOCKS} if picks else None}


def result(home, away, goals, kickoff='2026-12-26T15:00:00+00:00'):
    return dict(league_code='PL', kickoff_utc=kickoff, home_team=home, away_team=away, home_goals=goals[0],
                away_goals=goals[1], source='football-data.org/v4', source_status='FINISHED',
                source_duration='REGULAR', match_id=home)


def results(*goals):
    return [result(leg['home_team'], leg['away_team'], g, leg['kickoff_utc']) for leg, g in zip(FIRST, goals) if g]


class TrebleCase(OfflineQuotePolicyTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'out'

    def record(self, found=None, stake=100.0, odds=1.90, bet=1, answer='yes', now=NOW, **kwargs):
        """Runs the command on a set given here instead of main's."""
        said, clock = [], (now if callable(now) else lambda: now)
        with mock.patch.object(tl, 'current_set', return_value={**(found or run(FIRST + SECOND)), 'commit': 'c' * 40}):
            try:
                tl.record(self.root, stake, odds, bet, ask=lambda q: answer, show=said.append, now=clock, **kwargs)
            finally:
                self.said = '\n'.join(said)
        return tl.read(self.root)[-1]

    def refused(self, why, **kwargs):
        before = tl.read(self.root)
        with self.assertRaisesRegex(tl.Stop, why):
            self.record(**kwargs)
        self.assertEqual(tl.read(self.root), before)


class RecordTest(TrebleCase):
    def test_it_shows_the_treble_and_saves_its_legs(self):
        saved = self.record()
        for text in ('Treble 1 of the current Lucky set (forecast run of Sat 26 Dec 2026 11:00 EAT)',
                     '1. Arsenal +0.25 @ 1.25', 'Arsenal v Chelsea, Premier League', 'Kickoff Sat 26 Dec 2026 18:00 EAT',
                     '2. Everton -0.75 @ 1.40', '3. Burnley +1.00 @ 1.30', 'Kickoff Sat 26 Dec 2026 23:00 EAT',
                     'Stake: 100.00 KES', f'Your odds: 1.90 (listed: {LISTED:.2f})',
                     'This set can still change until Sat 26 Dec 2026 17:40 EAT'):
            self.assertIn(text, self.said)
        self.assertNotIn('Liverpool', self.said)
        self.assertNotIn('WARNING', self.said)
        self.assertEqual((saved['stake'], saved['odds'], saved['currency'], saved['bet']), (100, 1.90, 'KES', 1))
        self.assertEqual([leg['home_team'] for leg in saved['legs']], ['Arsenal', 'Everton', 'Leeds United'])
        self.assertEqual(saved['recorded_at_utc'], NOW.isoformat())

    def test_the_other_trebles_and_a_short_sets_double(self):
        self.assertEqual([leg['home_team'] for leg in self.record(bet=2)['legs']],
                         ['Liverpool', 'Newcastle United', 'Brentford'])
        self.record(run([{**p, 'lucky_bet_legs': 2} for p in FIRST[:2]]))
        self.assertIn('Double 1 of the current Lucky set', self.said)
        self.refused('no bet 3. It holds bet 1 and 2', bet=3)
        self.refused('no Lucky trebles', found=run([]))
        self.refused('no Lucky trebles', found={'version': 'lucky-picks-v3'})  # a run without sets
        self.refused('incomplete', found=run(FIRST[:2]))

    def test_it_reads_the_record_a_forecast_run_writes(self):
        from test_lucky_sets import advance, offers
        found = advance([{**row, 'handicap_side': 'home', 'handicap_line': 0.25} for row in offers(9)])
        clock = xb.parse_utc(found['set']['locks_utc'])
        for bet in (1, 2, 3):
            saved = self.record(json.loads(json.dumps(found)), bet=bet, now=clock)
            self.assertEqual({leg['home_team'] for leg in saved['legs']},
                             {p['home_team'] for p in found['picks'] if p['lucky_bet'] == bet})
            self.assertEqual((saved['set_start_utc'], len(saved['legs'])), (found['set']['start_utc'], 3))

    def test_nothing_is_saved_without_a_yes(self):
        for answer in ('', 'no', 'n', 'maybe'):
            self.refused('did not confirm', answer=answer)
        with mock.patch.object(tl, 'current_set', return_value={**run(FIRST), 'commit': 'c'}):
            for stopped in (EOFError, KeyboardInterrupt):  # no keyboard, Ctrl+C
                with self.assertRaisesRegex(tl.Stop, 'did not confirm'):
                    tl.record(self.root, 100.0, 1.9, ask=mock.Mock(side_effect=stopped), show=lambda _: None,
                              now=lambda: NOW)
        self.assertFalse(self.root.exists())

    def test_it_refuses_once_the_first_leg_has_kicked_off(self):
        kickoff = datetime(2026, 12, 26, 15, tzinfo=timezone.utc)
        self.refused(r'Too late: the first leg \(Arsenal v Chelsea\) kicked off Sat 26 Dec 2026 18:00 EAT', now=kickoff)
        clock = mock.Mock(side_effect=[kickoff - timedelta(seconds=30), kickoff])  # it kicked off before the answer
        self.refused('Too late', now=clock)
        self.record(now=kickoff - timedelta(seconds=1))
        self.record(bet=2, now=kickoff)  # the second treble's first leg starts later

    def test_a_kickoff_the_set_recorded_as_moved_counts(self):
        name = ls._flag_key(FIRST[0])
        early = {name: {'kind': ls.MOVED, 'kickoff_utc': '2026-12-26T14:45:00+00:00', 'text': 'Kickoff moved'}}
        self.refused('kicked off Sat 26 Dec 2026 17:45 EAT', found=run(FIRST, flags=early, status='locked'),
                     now=datetime(2026, 12, 26, 14, 50, tzinfo=timezone.utc))
        self.record(run([{**FIRST[0], 'lucky_flag': 'Kickoff moved to 26 Dec 14:45 UTC'}, *FIRST[1:]], flags=early,
                        status='locked'))
        self.assertIn('Kickoff Sat 26 Dec 2026 17:45 EAT\n     Note: Kickoff moved to 26 Dec 14:45 UTC', self.said)
        self.assertNotIn('can still change', self.said)

    def test_it_warns_about_a_treble_already_recorded(self):
        self.record()
        self.record(bet=2)
        self.assertNotIn('WARNING', self.said)
        self.record(stake=50.0, odds=1.8)
        self.assertIn('WARNING: you already recorded this treble on Sat 26 Dec 2026 12:00 EAT (100.00 KES at 1.90).',
                      self.said)
        moved = [pick('Everton', 'Fulham', 'home', -0.5, 1.33, 17), FIRST[0], FIRST[2]]
        self.record(run(moved))
        self.assertIn('with other legs: the set has changed since.', self.said)
        self.record(run(FIRST, start='2026-12-26T07:00:00+00:00'), bet=1)  # the same legs in another set
        self.assertEqual(self.said.count('WARNING'), 2)
        self.assertEqual(len(tl.read(self.root)), 5)  # a warning, not a refusal

    def test_a_later_set_never_changes_the_record(self):
        saved = self.record()
        text = (self.root / tl.FILE).read_text(encoding='utf-8')
        self.record(run([{**p, 'offered_decimal_odds': 1.21} for p in FIRST], made='2026-12-26T10:00:00+00:00'))
        self.assertEqual(tl.read(self.root)[0], saved)
        self.assertTrue((self.root / tl.FILE).read_text(encoding='utf-8').startswith(text.rstrip()[:-1].rstrip()))

    def test_a_treble_saved_while_the_question_waits_is_kept(self):
        def answer(question):
            self.record(bet=2)  # in another window
            return 'yes'
        with mock.patch.object(tl, 'current_set', return_value={**run(FIRST), 'commit': 'c'}):
            tl.record(self.root, 100.0, 1.9, ask=answer, show=lambda _: None, now=lambda: NOW)
        self.assertEqual([b['bet'] for b in tl.read(self.root)], [2, 1])

    def test_bad_input_and_a_damaged_file_save_nothing(self):
        for typed in ({'stake': 0.0}, {'stake': -5.0}, {'stake': float('nan')}, {'odds': 1.0}, {'odds': float('inf')},
                      {'money': 'shillings'}):
            self.refused('Check what you typed', **typed)
        self.refused("can't be used", found=run([{**FIRST[0], 'offered_decimal_odds': None}, *FIRST[1:]]))
        self.record()
        path = self.root / tl.FILE
        for damage in (lambda t: t.replace('100.0', '-100.0'), lambda t: t.replace('"legs"', '"gone"'), lambda t: t[:-5]):
            good = path.read_text(encoding='utf-8')
            path.write_text(damage(good), encoding='utf-8')
            broken = path.read_bytes()
            with self.assertRaisesRegex(tl.Stop, "saved trebles can't be read"):
                tl.record(self.root, 100.0, 1.9)
            self.assertEqual(path.read_bytes(), broken)  # never written over
            path.write_text(good, encoding='utf-8')


class MainTest(TrebleCase):
    """The set comes from main as it is now, through git."""

    def setUp(self):
        super().setUp()
        self.github, self.copy = self.root.parent / 'github', self.root.parent / 'copy'
        self.git(self.root.parent, 'init', '-q', '-b', 'main', str(self.github))
        self.publish(run(SECOND))
        self.git(self.root.parent, 'clone', '-q', str(self.github), str(self.copy))
        patch = mock.patch.object(tl, 'REPO', self.copy)
        patch.start()
        self.addCleanup(patch.stop)

    def git(self, where, *args):
        done = subprocess.run(['git', '-C', str(where), '-c', 'user.name=t', '-c', 'user.email=t@example.com', *args],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def publish(self, record):
        raw, name = self.github / tl.RAW, ('a' if record['picks'] is SECOND else 'b') * 64
        folder = raw / 'prediction_runs' / name
        folder.mkdir(parents=True)
        (folder / 'conservative_bet_summary.json').write_text(json.dumps({'lucky_picks': record}), encoding='utf-8')
        (raw / 'current_run.json').write_text(json.dumps({'version': 1, 'run_id': name}), encoding='utf-8')
        self.git(self.github, 'add', '-A')
        self.git(self.github, 'commit', '-q', '-m', 'run')

    def test_the_newest_set_on_main_is_read_not_the_copy_here(self):
        self.publish(run(FIRST))
        head = self.git(self.copy, 'rev-parse', 'HEAD')
        path = tl.record(self.root, 100.0, 1.9, ask=lambda q: 'YES', show=lambda _: None, now=lambda: NOW)
        saved = json.loads(path.read_text(encoding='utf-8'))[0]
        self.assertEqual([leg['home_team'] for leg in saved['legs']], ['Arsenal', 'Everton', 'Leeds United'])
        self.assertEqual(saved['main_commit'], self.git(self.github, 'rev-parse', 'HEAD'))
        self.assertEqual((self.git(self.copy, 'rev-parse', 'HEAD'), self.git(self.copy, 'status', '--porcelain')), (head, ''))

    def test_it_stops_when_main_cannot_be_reached(self):
        self.git(self.copy, 'remote', 'set-url', 'origin', str(self.root.parent / 'nowhere'))
        with self.assertRaisesRegex(tl.Stop, "Can't reach main on GitHub"):
            tl.record(self.root, 100.0, 1.9, ask=self.fail, show=lambda _: None, now=lambda: NOW)
        with mock.patch.object(tl.subprocess, 'run', side_effect=subprocess.TimeoutExpired('git', 300)), \
                self.assertRaisesRegex(tl.Stop, "Can't reach main on GitHub"):
            tl.current_set()
        self.assertFalse(self.root.exists())

    def test_a_main_without_a_readable_run_says_so(self):
        self.git(self.github, 'rm', '-q', '-r', tl.RAW + '/prediction_runs')
        self.git(self.github, 'commit', '-q', '-m', 'gone')
        with self.assertRaisesRegex(tl.Stop, "Can't read the newest forecast run on main"):
            tl.current_set()

    def test_it_needs_only_the_standard_library(self):
        """Paul's own `python` has none of the pipeline's packages."""
        code = ('import sys\n'
                "for name in ('numpy', 'pandas', 'requests'): sys.modules[name] = None\n"
                'from datetime import datetime, timezone\n'
                'from pathlib import Path\n'
                'import bet_ledger, treble_ledger as tl\n'
                f'tl.REPO = Path({str(self.copy)!r})\n'
                f"tl.record(Path({str(self.root)!r}), 100.0, 1.9, bet=2, ask=lambda q: 'y', "
                'now=lambda: datetime(2026, 12, 26, 9, tzinfo=timezone.utc))\n')
        done = subprocess.run([sys.executable, '-c', code], cwd=REPO, stdin=subprocess.DEVNULL, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr.decode('utf-8', 'replace'))
        self.assertEqual(len(tl.read(self.root)), 1)


class SettleTest(TrebleCase):
    def graded(self, *goals, clock=LATER, odds=1.90):
        if not (self.root / tl.FILE).exists():
            self.record(odds=odds)
        bet_ledger.review_private(self.root, [], results(*goals), clock)
        return tl.shown(self.root)['bets'][0]

    def test_a_won_treble_pays_the_odds_typed(self):
        bet = self.graded((2, 0), (2, 0), (0, 0))
        self.assertAlmostEqual(bet['returned'], 190.0)
        self.assertAlmostEqual(bet['profit'], 90.0)
        self.assertAlmostEqual(bet['listed_odds'], LISTED)
        self.assertEqual([leg['result_status'] for leg in bet['picks']], ['WON'] * 3)

    def test_the_scaled_prices_multiply_to_the_odds_typed(self):
        legs = [{'offered_decimal_odds': p} for p in (1.21, 1.50, 1.35)]
        for odds in (1.02, 1.9, tl.listed_odds({'legs': legs}), 4.0):
            prices = tl.scaled_prices({'odds': odds, 'legs': legs})
            self.assertAlmostEqual(math.prod(prices), odds)
            self.assertTrue(all(p > 1 for p in prices))
        self.assertAlmostEqual(tl.scaled_prices({'odds': tl.listed_odds({'legs': legs}), 'legs': legs})[0], 1.21)

    def test_refunded_half_won_half_lost_and_lost_legs(self):
        a, b, c = tl.scaled_prices({'odds': 1.90, 'legs': FIRST})
        refund = self.graded((2, 0), (2, 0), (1, 0))  # Burnley +1.00 lose by one
        self.assertAlmostEqual(refund['returned'], 100 * a * b)
        half_won = self.graded((2, 0), (1, 0), (0, 0))  # Everton -0.75 win by one
        self.assertAlmostEqual(half_won['returned'], 100 * a * (1 + b) / 2 * c)
        quarter = self.graded((0, 0), (2, 0), (0, 0))  # Arsenal +0.25 draw
        self.assertAlmostEqual(quarter['returned'], 100 * (1 + a) / 2 * b * c)
        lost = self.graded((0, 1), (2, 0), (0, 0))
        self.assertEqual((lost['returned'], lost['profit']), (0, -100))

    def test_it_settles_as_the_reports_do_at_the_listed_odds(self):
        from price_edge_tracking import grade
        for goals in (((2, 0), (1, 0), (1, 0)), ((0, 0), (2, 0), (0, 0)), ((2, 0), (1, 1), (0, 0))):
            (self.root / tl.FILE).unlink(missing_ok=True)
            rows = [{**p, 'lucky_set_start_utc': RUN, 'snapshot_generated_utc': RUN, 'snapshot_captured_utc': RUN}
                    for p in FIRST]
            published = lm.bets(grade(rows, [], results(*goals), LATER).to_dict('records'), LATER)[0]
            self.assertAlmostEqual(self.graded(*goals, odds=LISTED)['profit'], 100 * published['return'])

    def test_it_waits_for_every_leg(self):
        bet = self.graded((2, 0), (2, 0), None, clock=datetime(2026, 12, 27, 1, tzinfo=timezone.utc))
        self.assertEqual((bet['state'], bet['returned'], bet['profit']), (lm.WAITING, None, None))

    def test_two_records_of_one_treble_settle_apart(self):
        self.record()
        self.record(stake=40.0, odds=2.0)
        bet_ledger.review_private(self.root, [], results((2, 0), (2, 0), (0, 0)), LATER)
        self.assertEqual([round(b['returned'], 6) for b in tl.shown(self.root)['bets']], [190.0, 80.0])

    def archive(self, name, made, rows, record):
        folder = self.root / 'performance' / 'snapshots' / name
        folder.mkdir(parents=True)
        (folder / 'metadata.json').write_text(json.dumps({'generated_at_utc': made}), encoding='utf-8')
        (folder / 'selection_summary.json').write_text(json.dumps({'lucky_picks': record}), encoding='utf-8')
        self.runs[folder] = ({'generated_at_utc': made}, rows, [])

    def test_a_postponed_leg_counts_as_refunded_after_a_day(self):
        burnley, day = FIRST[2], timedelta(days=1)
        due = xb.parse_utc(burnley['kickoff_utc']) + day
        flag = {ls._flag_key(burnley): {'kind': ls.POSTPONED, 'kickoff_utc': None, 'text': 'gone'}}
        a, b, _ = tl.scaled_prices({'odds': 1.90, 'legs': FIRST})
        again = [{**burnley, 'kickoff_utc': '2027-01-20T20:00:00+00:00'}]
        nothing = run([], made='2026-12-27T12:00:00+00:00', status='empty')
        for case, rows, record in (
                ('flagged while locked', [], run(FIRST, made='2026-12-26T16:00:00+00:00', status='locked', flags=flag)),
                ('flagged by the next run', [], {**nothing, 'previous': {'start_utc': RUN, 'flags': flag}}),
                ('listed again weeks later', again, nothing)):
            with self.subTest(case), tempfile.TemporaryDirectory() as folder:
                self.root, self.runs = Path(folder), {}
                self.record()
                self.archive('before', '2026-12-26T07:00:00+00:00', again, nothing)  # older than the set: not read
                self.archive('after', record['generated_at_utc'], rows, record)
                with mock.patch('performance_tracking.load_snapshot', side_effect=lambda p: self.runs[p]) as loaded:
                    early = self.graded((2, 0), (2, 0), None, clock=due - timedelta(minutes=1))
                    self.assertEqual((early['state'], loaded.call_count), (lm.WAITING, 0))
                    bet = self.graded((2, 0), (2, 0), None, clock=due)
                    self.assertAlmostEqual(bet['returned'], 100 * a * b)
                    self.assertEqual(bet['picks'][2]['result_status'], 'REFUNDED')
                    self.assertEqual(loaded.call_count, 1)
                    played = self.graded((2, 0), (2, 0), (2, 0), clock=due)  # a verified result always wins
                    self.assertEqual(played['returned'], 0)

    def test_a_late_result_without_a_postponement_keeps_waiting(self):
        self.runs = {}
        self.record()
        self.archive('after', '2026-12-27T12:00:00+00:00', [], run([], made='2026-12-27T12:00:00+00:00', status='empty'))
        with mock.patch('performance_tracking.load_snapshot', side_effect=lambda p: self.runs[p]):
            self.assertEqual(self.graded((2, 0), (2, 0), None)['state'], lm.WAITING)


class WorkbookTest(TrebleCase):
    def setUp(self):
        super().setUp()
        fx.post_release_root(self.root)
        self.path = layout.write(self.root, self.root / 'readable' / layout.REPORT_NAME, {'reviewed_at_utc': fx.CLOCK})
        self.published = self.path.read_bytes()

    def sheet(self, path=None):
        return xb.read_workbook(path or data.private_copy(self.root, layout.REPORT_NAME))['cells']['My Bets']

    def under(self, title):
        cells = self.sheet()
        top = min(int(a[1:]) for a, v in cells.items() if a[0] == 'A' and a[1:].isdigit() and str(v).startswith(title))
        top += 1 if (cells.get(f'B{top + 1}') is not None) else 2  # a note may stand between
        columns = [xb.address(top, c)[:-len(str(top))] for c in range(1, 12) if cells.get(xb.address(top, c))]
        rows, r = [], top + 1
        while cells.get(f'A{r}') is not None and cells.get(f'B{r}') is not None:
            rows.append({cells[f'{c}{top}']: cells.get(f'{c}{r}') for c in columns})
            r += 1
        return rows

    def test_the_command_shows_the_trebles_only_in_the_private_copy(self):
        self.record()
        self.record(run([{**p, 'lucky_bet': 1} for p in SECOND]), stake=60.0, odds=2.5)
        self.record(bet=2, stake=5.0, odds=2.4, money='USD')
        won = results((2, 0), (2, 0), (0, 0))
        fx._json(self.root / 'performance' / 'verified_results.json', {r['match_id']: r for r in won})
        with mock.patch('performance_tracking.now_utc', return_value=LATER), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(performance_excel.main(['--root', str(self.root), '--my-bets']), 0)
        self.assertEqual(self.under('Lucky trebles: totals'), [
            {'Currency': 'KES', 'Trebles': 2, 'Settled': 1, 'Staked (settled)': 100, 'Returned': 190, 'Profit or loss': 90},
            {'Currency': 'USD', 'Trebles': 1, 'Settled': 0, 'Staked (settled)': 0, 'Returned': 'none settled',
             'Profit or loss': 'none settled'}])
        rows = self.under('Lucky trebles you placed')
        self.assertEqual(len(rows), 3)
        self.assertEqual({k: v for k, v in rows[2].items() if k not in ('First kickoff (EAT)', 'Listed odds')}, {
            'Bet': 'Treble 1', 'Stake': 100, 'Currency': 'KES', 'Your odds': 1.9, 'Result': 'Won', 'Returned': 190,
            'Profit or loss': 90, 'Picks, at the listed prices': 'Arsenal +0.25 @ 1.25 (Arsenal v Chelsea): Won\n'
            'Everton -0.75 @ 1.40 (Everton v Fulham): Won\nBurnley +1.00 @ 1.30 (Leeds United v Burnley): Won'})
        self.assertAlmostEqual(rows[2]['Listed odds'], LISTED)
        self.assertEqual((rows[0]['Result'], rows[0]['Returned']), (lm.WAITING, 'not settled'))
        self.assertNotIn('Single bets: totals', self.sheet().values())  # no single-bet list was ever started
        self.assertEqual(self.path.read_bytes(), self.published)

    def test_a_review_publishes_nothing_of_it_and_the_check_refuses_the_private_copy(self):
        import workflow_checks
        self.record()
        layout.write(self.root, self.path, {'reviewed_at_utc': fx.CLOCK})
        self.assertEqual(self.sheet(self.path), xb.read_workbook(io.BytesIO(self.published))['cells']['My Bets'])
        with self.assertRaisesRegex(ValueError, 'must not hold placed bets'):
            workflow_checks.report_workbook_check(self.root, data.private_copy(self.root, layout.REPORT_NAME))

    def test_single_bets_and_trebles_stand_together(self):
        self.record()
        bet_ledger.write(self.root / bet_ledger.INPUT, [])
        layout.write_private(self.root, {})
        self.assertEqual(self.under('Lucky trebles you placed')[0]['Result'], 'not graded yet')
        self.assertIn('Single bets: totals', self.sheet().values())

    def test_a_file_that_cannot_be_read_says_so(self):
        self.record()
        file = self.root / tl.FILE
        file.write_text(file.read_text(encoding='utf-8').replace('1.9,', '0.9,'), encoding='utf-8')
        bet_ledger.review_private(self.root, [], [], LATER)
        layout.write_private(self.root, {})
        self.assertIn("Your Lucky trebles can't be read", self.sheet()['A4'])

    def test_results_of_the_whole_bet(self):
        word = lambda returned: layout.treble_result({'stake': 100, 'returned': returned, 'profit': returned - 100})
        self.assertEqual([word(r) for r in (0, 70.5, 100, 190)], ['Lost', 'Part lost', 'Refund', 'Won'])


class PrivacyTest(TrebleCase):
    def test_the_published_report_is_the_same_with_and_without_bets(self):
        import price_edge_tracking as tracking
        files = []
        for private in (False, True):
            with tempfile.TemporaryDirectory() as folder:
                self.root = Path(folder)
                if private:
                    self.record(stake=98765.0, odds=7.77)
                    (self.root / bet_ledger.INPUT).write_text('bet_id,placed_at_utc\nsecret,not-a-date\n', encoding='utf-8')
                summary = tracking.review(self.root, [], results((2, 0), (2, 0), (0, 0)), LATER)
                self.assertEqual(summary['actual_bets'], {'note': bet_ledger.PUBLISHED})
                self.assertIn('Placed bets are private: see your own copy of the workbook\n', tracking.report(summary))
                self.assertNotIn('NOT_RECORDED', tracking.report(summary))
                files.append({p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*')
                              if p.is_file() and '.football_bets' not in p.parts})
        self.assertEqual(files[0], files[1])

    def test_git_ignores_everything_it_writes(self):
        for name in (tl.FILE, tl.GRADED, tl.FILE.with_suffix('.tmp'), bet_ledger.INPUT):
            path = f'football_output_v2/{Path(name).as_posix()}'
            done = subprocess.run(['git', '-C', str(REPO), 'check-ignore', '-q', '--no-index', path],
                                  stdin=subprocess.DEVNULL, capture_output=True)
            self.assertEqual(done.returncode, 0, path)


class CommandTest(TrebleCase):
    def run_command(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                bet_ledger.main([*args, '--root', str(self.root)])
            except SystemExit as exc:
                return f'{out.getvalue()}{exc}'
        return out.getvalue()

    def test_the_treble_command(self):
        self.assertIn('--stake and --odds are required', self.run_command('lucky', '--stake', '100'))
        self.assertIn('invalid float value', self.run_command('lucky', '--stake', '1,000', '--odds', '1.9'))
        self.assertIn('Check what you typed: the odds must be a number above 1. Nothing was saved.',
                      self.run_command('lucky', '--stake', '100', '--odds', '1.0'))
        with mock.patch.object(tl, 'record', return_value=Path('x')) as record:
            self.assertIn('performance_excel.py --my-bets', self.run_command('lucky', '--stake', '100', '--odds', '1.90'))
            self.run_command('lucky', '--stake', '5', '--odds', '2', '--bet', '3', '--currency', 'usd')
        self.assertEqual([call.args[1:] for call in record.call_args_list], [(100, 1.9, 1, 'KES'), (5, 2, 3, 'usd')])

    def test_the_single_bet_commands_still_work(self):
        self.assertIn('placed_bets.csv', self.run_command('init'))
        self.assertIn('Ledger already exists', self.run_command('init'))
        self.assertIn('--file is required for add', self.run_command('add'))
        bet = {'bet_id': 'b1', 'placed_at_utc': '2026-12-26T09:00:00+00:00', 'league': LEAGUE, 'home_team': 'Arsenal',
               'away_team': 'Chelsea', 'kickoff_utc': '2026-12-26T15:00:00+00:00', 'market': 'Over 1.5',
               'bookmaker': 'x', 'offered_decimal_odds': 1.5, 'stake': 10, 'currency': 'KES', 'per_stake_cost': 0}
        file = self.root / 'bet.json'
        file.write_text(json.dumps(bet), encoding='utf-8')
        self.run_command('add', '--file', str(file))
        self.assertEqual([r['bet_id'] for r in bet_ledger.read(self.root / bet_ledger.INPUT)], ['b1'])
        self.assertFalse((self.root / tl.FILE).exists())


if __name__ == '__main__':
    unittest.main()
