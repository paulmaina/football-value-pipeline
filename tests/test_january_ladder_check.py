"""The January check of Pinnacle's handicap ladder (scripts/january_ladder_check.py; prices only): the locked leagues stay
closed, the check refuses to run too early, on too little or twice, and its figures are part A1's of the audit."""
from __future__ import annotations

import json
import pickle
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import january_ladder_check as jlc  # noqa: E402
import league_registry  # noqa: E402
import pinned_runs  # noqa: E402
import pipeline_tightening as study  # noqa: E402

SAVED = ROOT / 'evaluation' / 'january_ladder_check'
DOMESTIC = [league_registry.get(k).name for k in league_registry.keys() if league_registry.get(k).domestic]
LOCKED = [name for name in DOMESTIC if name != 'Championship']
OTHERS = ['Segunda', 'Segunda Division', 'La Liga 2', 'Serie B', 'EFL Championship', 'championship', 'A league added later']
FROM_2_DECEMBER = [pd.Timestamp(x, tz='UTC') for x in ('2026-12-02 00:00', '2026-12-10', '2026-12-20', '2027-01-20', '2027-03-01')]
DAY = datetime(2027, 1, 29, 9, 30, tzinfo=timezone.utc)
MIDNIGHT = DAY.replace(hour=0, minute=0)


class TheLock(unittest.TestCase):
    """From 2 December on the option opens the Championship and nothing else."""

    def test_the_other_eight_domestic_leagues_are_refused_with_and_without_the_option(self):
        self.assertEqual(len(LOCKED), 8)
        for name in LOCKED + OTHERS:
            for at in FROM_2_DECEMBER:
                for option in (False, True):
                    self.assertFalse(study.capture_allowed(name, at, championship=option), (name, at, option))

    def test_the_championship_needs_the_option(self):
        for at in FROM_2_DECEMBER:
            self.assertTrue(study.capture_allowed('Championship', at, championship=True))
            self.assertFalse(study.capture_allowed('Championship', at))

    def test_before_2_december_nothing_changed(self):
        at = pd.Timestamp('2026-12-01 23:59', tz='UTC')
        for name in DOMESTIC:
            for option in (False, True):
                self.assertTrue(study.capture_allowed(name, at, championship=option), name)
        for option in (False, True):
            self.assertFalse(study.capture_allowed('UEFA Champions League', pd.Timestamp('2026-10-20', tz='UTC'), championship=option))
            self.assertFalse(study.capture_allowed('Championship', pd.NaT, championship=option))

    def keys(self, **options):
        """The matches the stage would read from one archived run that holds every league, before and after 2 December."""
        rows = [{'league': name, 'home_team': f'{name} home', 'away_team': f'{name} away', 'kickoff_utc': f'{day}T15:00:00+00:00'}
                for name in (*DOMESTIC, *OTHERS, jlc.UCL, jlc.UEL) for day in ('2026-12-01', '2026-12-19', '2027-01-20', '2027-01-29')]
        with patch('performance_tracking.load_snapshot', return_value=({'generated_at_utc': '2026-11-30T12:00:00Z'}, rows, [])):
            return {tuple(key.split('|')[i] for i in (0, 3)) for key, *_ in study._keys_of('a run', **options)}

    def test_a_run_with_every_league_gives_no_locked_match(self):
        for championship in (False, True):
            late = {league for league, day in self.keys(championship=championship) if day >= '2026-12-02'}
            self.assertEqual(late, {jlc.UCL, jlc.UEL} | ({'Championship'} if championship else set()))
        self.assertTrue(set(LOCKED) <= {league for league, _ in self.keys(championship=True)})  # their November stays open

    def test_the_check_reads_its_three_competitions_and_its_dates_only(self):
        window = (jlc.LEAGUES, pd.Timestamp(jlc.START), pd.Timestamp(MIDNIGHT))
        self.assertEqual(self.keys(championship=True, window=window),
                         {(league, day) for league in jlc.LEAGUES for day in ('2026-12-19', '2027-01-20')})

    def test_no_holdout_covers_a_match_of_the_check(self):
        import clv_scoreboard
        rules = clv_scoreboard.holdout_rules()
        for at in (jlc.START, jlc.RUN_FROM, datetime(2027, 6, 1, tzinfo=timezone.utc)):
            for league in jlc.LEAGUES:
                self.assertEqual(clv_scoreboard.locked_holdouts(league, at, rules), [], league)
            for league in LOCKED:
                self.assertTrue(clv_scoreboard.locked_holdouts(league, at, rules), league)

    def test_a_match_that_slipped_through_stops_the_check(self):
        for league, kickoff in (('Premier League', '2027-01-20 15:00:00+00:00'), ('Championship', '2027-01-29 19:45:00+00:00')):
            with patch.object(study, 'captures', captured([match(0, league=league, kickoff=kickoff)])):
                with self.assertRaisesRegex(ValueError, 'may not read'):
                    jlc.read(jlc.LEAGUES, jlc.START, MIDNIGHT, 1)

    def test_its_code_names_no_result(self):
        # That no script names the Segunda and Serie B price folder has its own test over every file (NothingElseKnowsThemTest).
        text = Path(jlc.__file__).read_text(encoding='utf-8')
        for name in ('prediction_grades', 'fixture_grades', 'verified_results', 'result_sources', 'final_score', 'football_cache',
                     '_picks.csv'):
            self.assertNotIn(name, text)


def match(i: int, league: str = 'Championship', kickoff: str = '2027-01-20 15:00:00+00:00', gap: float = 0., clubs=None,
          generated: str = '2027-01-20T10:00:00Z') -> dict:
    """An invented match. On the likelier side of every line our rating sits `gap` points above Pinnacle's own price (a margin
    near zero, so either way of removing it gives the same price); one line the lists can take is nominated."""
    x = (1 + .3 * np.random.default_rng(i).random(len(study.SUPPORT))) * np.exp(-np.abs(study.SUPPORT - .5) / 1.4)
    dist = x / x.sum()
    share = study.figures(study.ladder_mass(dist[None]), 1.)['share'][0, 0]
    offers, listed = [], False
    for j, line in enumerate(study.LINES):
        own = share[j] - (gap if share[j] > .5 else -gap) / 100  # the side the lists can take is the likelier one
        if abs(line) > 1.5 or not .02 < own < .98:
            continue
        for side, at, p in (('home', line, own), ('away', -line, 1 - own)):
            price = 1 / (p * (1 + 1e-9))
            who = [] if listed or not (1.2 < price <= 1.5 and at >= 0) else ['cagey']
            listed = listed or bool(who)
            offers.append((side, float(at), float(price), f'AH {side} {at}', who))
    home, away = clubs or (f'h{i}', f'a{i}')
    domestic = league not in study.EUROPE
    views = {name: (dist, dist) for name in (('D_pow2', 'D') if domestic else ('D',))}
    return {'fixture_key': f'{league}|{home}|{away}|{kickoff[:10]}', 'league': league, 'scope': 'domestic' if domestic else 'european',
            'kickoff': kickoff, 'generated': generated, 'views': views, 'offers': offers}


def captured(fixtures, calls=None):
    """Stands in for pipeline_tightening.captures."""
    def stage(cache, workers, championship=False, window=None):
        if calls is not None:
            calls.append({'championship': championship, 'window': window})
        with open(cache, 'wb') as f:
            pickle.dump({'fixtures': list(fixtures), 'matches': len(fixtures) + 3, 'from_last_run': len(fixtures)}, f)
    return stage


class TheCheck(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder, self.calls = Path(folder.name), []

    def run_check(self, fixtures=(), clock=DAY, newest=DAY - timedelta(hours=5)):
        with patch.object(study, 'captures', captured(fixtures, self.calls)), patch.object(jlc, 'newest_run', return_value=newest):
            return jlc.check(clock, 1, self.folder)

    def saved(self):
        return sorted(p.name for p in self.folder.iterdir())

    def matches(self, home=60, europe=50, home_gap=0., europe_gap=0.):
        return ([match(i, gap=home_gap) for i in range(home)]
                + [match(100 + i, league=jlc.UCL if i % 2 else jlc.UEL, gap=europe_gap) for i in range(europe)])

    def test_it_does_not_read_anything_before_29_january(self):
        for clock in (datetime(2026, 12, 24, tzinfo=timezone.utc), jlc.RUN_FROM - timedelta(seconds=1)):
            self.assertIn('Too early: the rule says from 29 January 2027', self.run_check(self.matches(), clock, clock))
        self.assertEqual((self.calls, self.saved()), ([], []))

    def test_an_old_copy_of_the_archive_is_refused(self):
        for newest in (None, DAY - timedelta(hours=49)):
            self.assertIn('Run git pull', self.run_check(self.matches(), newest=newest))
        self.assertEqual((self.calls, self.saved()), ([], []))

    def test_with_fewer_than_100_matches_it_says_so_and_waits(self):
        said = self.run_check(self.matches(home=60, europe=39, home_gap=5))
        self.assertTrue(said.startswith('99 of the 100 matches needed'), said)
        self.assertNotIn('points', said)
        self.assertEqual(self.saved(), [])
        self.assertTrue(self.run_check([]).startswith('0 of the 100 matches needed'))
        self.assertEqual(self.saved(), [])

    def test_it_runs_once_until_the_day_of_the_run(self):
        self.run_check(self.matches())
        self.assertEqual(self.calls, [{'championship': True, 'window': (jlc.LEAGUES, pd.Timestamp(jlc.START), pd.Timestamp(MIDNIGHT))}])
        before = {name: (self.folder / name).read_bytes() for name in self.saved()}
        self.assertEqual(sorted(before), ['report.md', 'results.json'])
        self.assertIn('already run', self.run_check(self.matches(home_gap=3), DAY + timedelta(days=7), DAY + timedelta(days=7)))
        self.assertEqual({name: (self.folder / name).read_bytes() for name in self.saved()}, before)

    def test_the_gap_is_our_rating_minus_pinnacles_own_price(self):
        said = self.run_check(self.matches(home_gap=-1.4, europe_gap=.3))
        found = json.loads((self.folder / 'results.json').read_text(encoding='utf-8'))
        self.assertEqual(found['matches']['used'], 110)
        for name, expected in (('Championship', -1.4), ('Europe', .3), ('Champions League', .3), ('Europa League', .3)):
            for which in ('nominated', 'can_take'):
                self.assertAlmostEqual(found['figures'][name][which]['mean'], expected, places=5)
        for line in found['figures']['Championship']['by_line'].values():
            self.assertAlmostEqual(line['mean'], -1.4, places=5)
            self.assertGreaterEqual(line['matches'], 10)
        self.assertIn("**Championship:** our rating no longer agrees with Pinnacle: it is below Pinnacle's own price by 1 point or more", said)
        self.assertIn('**Europe:** our rating still agrees with Pinnacle. The gap is +0.3 (+0.3 to +0.3) points', said)
        report = (self.folder / 'report.md').read_text(encoding='utf-8')
        self.assertIn('nothing changes', report)
        self.assertIn('| Championship | nominated | 60 | 60 | −1.4 (−1.4 to −1.4) | −0.6 (−0.7 to −0.5) |', report)

    def test_a_large_gap_whose_interval_includes_zero_is_not_shown(self):
        g = {'matches': 40, 'lines': 50, 'mean': 1.2, 'low': -.1, 'high': 2.5}
        none = {'matches': 0, 'lines': 0}
        first, second = jlc.answers({'Championship': {'nominated': g}, 'Europe': {'nominated': none}})
        self.assertIn('not shown either way', first)
        self.assertIn('nothing to say', second)

    def test_a_match_counts_once_on_its_later_run(self):
        moved = [match(1, clubs=('hull', 'stoke'), kickoff='2026-12-26 15:00:00+00:00', generated='2026-12-26T10:00:00Z'),
                 match(2, clubs=('hull', 'stoke'), kickoff='2027-01-19 19:45:00+00:00', generated='2027-01-19T10:00:00Z')]
        spelled = [match(3, league=jlc.UEL, clubs=('celtic', 'besiktas'), generated='2027-01-20T08:00:00Z'),
                   match(4, league=jlc.UEL, clubs=('celtic', 'besiktas jk'), generated='2027-01-20T09:00:00Z')]
        apart = [match(5, clubs=('hull', 'derby'), kickoff='2026-12-28 15:00:00+00:00', generated='2026-12-28T10:00:00Z'),
                 match(6, league=jlc.UCL, clubs=('celtic', 'porto'), generated='2027-01-20T08:00:00Z')]
        kept = jlc.one_per_match(moved + spelled + apart)
        self.assertEqual(sorted(f['generated'] for f in kept), sorted([moved[1]['generated'], spelled[1]['generated'],
                                                                       *(f['generated'] for f in apart)]))

    def test_a_windows_console_can_print_it(self):
        with patch('builtins.print') as shown:
            jlc.say(f'**Europe:** {jlc.gap({"matches": 3, "mean": -1.26, "low": -2, "high": -.01})} and {jlc.gap(None)}')
        self.assertEqual(shown.call_args.args[0], 'Europe: -1.3 (-2.0 to 0.0) and -')
        shown.call_args.args[0].encode('ascii')


class TheCount(unittest.TestCase):
    """What the daily review saves for the trigger table."""

    def test_matches_of_the_three_competitions_with_prices_before_kickoff(self):
        def row(league, home, kickoff, offers='[{"line": 0.5}]'):
            return {'league': league, 'home_team': home, 'away_team': 'Away', 'kickoff_utc': kickoff, 'asian_handicap_offers': offers}
        made = {'generated_at_utc': '2026-12-19T10:00:00Z'}
        rows = [row('Championship', 'Hull', '2026-12-19T15:00:00+00:00'), row('Championship', 'Hull', '2026-12-20T15:00:00+00:00'),
                row('UEFA Europa League', 'Celtic', '2026-12-19T20:00:00+00:00'),
                row('Championship', 'No prices', '2026-12-19T15:00:00+00:00', '[]'),
                row('Championship', 'Blank', '2026-12-19T15:00:00+00:00', None),
                row('Championship', 'Before the start', '2026-12-17T15:00:00+00:00'),
                row('Championship', 'Kicked off before the run', '2026-12-19T09:00:00+00:00'),
                row('Championship', 'Still to come', '2026-12-26T15:00:00+00:00'),
                row('Premier League', 'Locked', '2026-12-19T15:00:00+00:00'), row('Championship', 'No date', None)]
        clock = datetime(2026, 12, 21, tzinfo=timezone.utc)
        self.assertEqual(jlc.count([(made, rows, []), (made, rows[:1], [])], clock), {'matches': 2})
        self.assertEqual(jlc.count([], clock), {'matches': 0})


class TheAuditsFigures(unittest.TestCase):
    """The check's code on A1's own matches gives A1's figures (python scripts/january_ladder_check.py a1)."""

    def test_the_saved_comparison_is_the_audits(self):
        ours = json.loads((SAVED / 'a1.json').read_text(encoding='utf-8'))
        a1 = json.loads((ROOT / 'evaluation' / 'pipeline_tightening' / 'results_a.json').read_text(encoding='utf-8'))['a1']
        for mine, theirs in ((ours['figures']['Domestic']['nominated'], a1['nominated_today_window']),
                             (ours['figures']['Domestic']['can_take'], a1['eligible_today']),
                             (ours['figures']['Europe']['can_take'], a1['european_eligible_today'])):
            self.assertEqual({k: mine[k] for k in theirs['corrected']}, theirs['corrected'])
        self.assertEqual(set(ours['figures']['Domestic']['by_line']), set(a1['by_line']))
        self.assertLess(ours['largest_difference'], 1e-9)
        self.assertLess(ours['last_kickoff_utc'], '2026-12-18')

    def test_two_of_its_archived_runs_still_give_the_same_prices_and_ratings(self):
        """27 November (domestic) and 10 December (Europa League): keeps the captures code working until the day."""
        expected = {
            '787586d4478e05a3': ('Domestic', {'can_take': (23, 95, -0.5118977697), 'nominated': (21, 39, -0.5670456776)}),
            'c3fb2df8fa072ff0': ('Europe', {'can_take': (18, 64, 0.3629920983), 'nominated': (16, 17, 0.1519948228)})}
        for run, (name, figures) in expected.items():
            path = str(pinned_runs.snapshot(run))
            keys = {key for key, *_ in study._keys_of(path, championship=True)}
            got = jlc.figures(study.ladder_compare({'fixtures': study._capture((path, keys))}), 'Domestic')[name]
            for which, (matches, lines, mean) in figures.items():
                self.assertEqual((got[which]['matches'], got[which]['lines']), (matches, lines), (run, which))
                self.assertAlmostEqual(got[which]['mean'], mean, places=6)


if __name__ == '__main__':
    unittest.main()
