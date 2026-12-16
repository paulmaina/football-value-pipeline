"""Postponed matches dated by their original day, verified by the stored FotMob kickoff (result_dates): in the live
history of a league BBS does not cover, and in the results the evaluation harness reads. Synthetic fixtures only."""
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import bbs_integration
import evaluation_harness as eh
import historical_benchmark as hb
import result_dates as rd

NOW = datetime(2026, 12, 15, 9, tzinfo=timezone.utc)
ORIGINAL, PLAYED = '2026-10-04', '2026-12-09'
CFG = json.loads((Path(eh.__file__).parent / 'evaluation_harness_config.json').read_text(encoding='utf-8'))


def stored(day=PLAYED, score=(0, 5), home='Alpha', away='Beta', mid='1'):
    return {'match_id': mid, 'kickoff_utc': f'{day}T19:00:00.000Z', 'home_team': home, 'away_team': away,
            'post_match': {'home_goals': score[0], 'away_goals': score[1]}}


def results(day=ORIGINAL):
    """One results file: the postponed match and a later match of the home side."""
    return pd.DataFrame([
        {'Date': day, 'HomeTeam': 'Alpha', 'AwayTeam': 'Beta', 'FTHG': 0, 'FTAG': 5, 'B365H': 2.7},
        {'Date': '2026-11-21', 'HomeTeam': 'Alpha', 'AwayTeam': 'Gamma', 'FTHG': 2, 'FTAG': 1, 'B365H': 1.9}])


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name)

    def export(self, league, *matches, season='2026-2027'):
        path = self.cache / 'fotmob' / league / f'{season}.jsonl'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(''.join(json.dumps(m) + '\n' for m in matches), encoding='utf-8')

    def frame(self, day=ORIGINAL):
        frame = results(day)
        frame['Date'] = pd.to_datetime(frame['Date'])
        return frame.assign(Season='2627')


class LiveHistoryTests(Base):
    def history(self, *matches, league='Championship', season='2026-2027', frame=None, now=NOW):
        if matches:
            self.export(league, *matches, season=season)
        return bbs_integration.combined_training_history(self.frame() if frame is None else frame, self.cache, league,
                                                         now, 3)

    def test_the_row_moves_to_the_day_it_was_played(self):
        for league in ('Championship', 'Eredivisie', 'PrimeiraLiga', 'SuperLig'):
            with self.subTest(league):
                history = self.history(stored(), league=league)
                self.assertEqual([(str(d.date()), a) for d, a in zip(history.Date, history.AwayTeam)],
                                 [('2026-11-21', 'Gamma'), (PLAYED, 'Beta')])
                row = history.iloc[1]
                self.assertEqual((row.FTHG, row.FTAG, row.B365H, row.primary_date), (0, 5, 2.7, ORIGINAL))
                self.assertEqual(bbs_integration.training_provenance(history)['fotmob_dates_corrected'], 1)

    def test_nothing_moves_without_full_agreement(self):
        cases = {
            'no export': (),
            'same day': (stored(ORIGINAL),),
            'another score': (stored(score=(1, 5)),),
            'reversed pairing': (stored(home='Beta', away='Alpha', score=(5, 0)),),
            'unresolved name': (stored(home=None),),
            'not played yet at the run': (stored('2026-12-20'),),
            'one day apart (abandoned, finished the next day)': (stored('2026-10-05'),),
            'a play-off of a match on its own date': (stored(ORIGINAL), stored('2027-05-09', mid='2')),
            'two matches fit': (stored(), stored('2026-11-30', mid='2')),
        }
        for name, matches in cases.items():
            with self.subTest(name):
                frame = self.frame()
                history = self.history(*matches, frame=frame)
                pd.testing.assert_frame_equal(history, self.frame())
                self.assertNotIn('fotmob_dates_corrected', bbs_integration.training_provenance(history))

    def test_another_season_never_matches(self):
        pd.testing.assert_frame_equal(self.history(stored(), season='2025-2026'), self.frame())

    def test_a_later_play_off_with_another_score_does_not_undo_the_correction(self):
        history = self.history(stored(), stored('2027-05-09', score=(1, 1), mid='2'),
                               now=datetime(2027, 6, 1, tzinfo=timezone.utc))
        self.assertIn(PLAYED, history.Date.astype(str).tolist())

    def test_a_results_file_holding_both_dates_is_left_alone(self):
        both = pd.concat([self.frame(), self.frame(PLAYED).iloc[:1]], ignore_index=True)
        self.export('Championship', stored('2026-12-01'))
        self.assertIs(rd.played_dates(both, 'Championship', self.cache), both)

    def test_a_bbs_league_is_not_checked_against_fotmob(self):
        pd.testing.assert_frame_equal(self.history(stored(), league='EPL'), self.frame())

    def test_an_unreadable_export_keeps_the_published_dates(self):
        self.export('Championship')
        (self.cache / 'fotmob/Championship/2026-2027.jsonl').write_text('{broken', encoding='utf-8')
        with self.assertWarnsRegex(UserWarning, 'not checked against FotMob'):
            pd.testing.assert_frame_equal(self.history(), self.frame())


class HarnessResultsTests(Base):
    def load(self, league='LaLiga', day=ORIGINAL, end='2027-01-01'):
        results(day).to_csv(self.cache / f'2627_{hb.CODES[league]}.csv', index=False)
        return hb.load_history(self.cache, league, {'seasons': ['2627'], 'test_end_exclusive': end})[0]

    def phase(self, data, league, cfg=CFG):
        return eh.phase(data.loc[data.AwayTeam == 'Beta', 'Date'].iloc[0], league, cfg)

    def test_the_lock_follows_the_day_the_match_was_played(self):
        for league, published in (('LaLiga', 'retrospective'), ('Eredivisie', 'holdout')):
            with self.subTest(league):
                before = self.load(league)
                self.assertEqual(self.phase(before, league), published)
                self.export(league, stored())
                after = self.load(league)
                self.assertEqual(self.phase(after, league), 'holdout')  # forward holdout 2, locked in plain runs
                self.assertEqual(len(eh.training_rows(before, league, CFG, False)) - (published == 'retrospective'),
                                 len(eh.training_rows(after, league, CFG, False)))
                forward = {**CFG, eh.FORWARD_RUN: eh.forward_period(CFG, 'eight-leagues-from-2026-12-02-v1')}
                self.assertEqual((self.phase(before, league, forward), self.phase(after, league, forward)),
                                 ('retrospective', 'holdout'))

    def test_a_match_played_after_the_run_end_is_outside_the_run(self):
        self.assertEqual(len(self.load(end=CFG['end_exclusive'])), 1)
        self.export('LaLiga', stored())
        self.assertEqual(len(self.load(end=CFG['end_exclusive'])), 0)

    def test_files_without_a_postponed_match_load_as_before(self):
        before = self.load()
        self.export('LaLiga', stored(ORIGINAL))
        pd.testing.assert_frame_equal(self.load(), before)

    def test_an_unreadable_export_stops_an_offline_run(self):
        self.export('LaLiga')
        (self.cache / 'fotmob/LaLiga/2026-2027.jsonl').write_text('{broken', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.load()

    def test_every_harness_result_goes_through_the_corrected_loader(self):
        """The harness has one results loader; the fingerprints cover the correction."""
        source = Path(eh.__file__).read_text(encoding='utf-8')
        self.assertNotIn('published_dates', source)
        self.assertEqual(source.count("pd.read_csv(io.StringIO(content), usecols=['Date']"), 1)  # file_dates only
        self.assertIn('result_dates.py', eh.SETUP_FILES)
        self.assertIn('result_dates.py', eh.EUROPEAN_SETUP_FILES)

    def test_the_report_reads_the_published_dates(self):
        self.load()
        self.export('LaLiga', stored())
        with patch('builtins.print') as out:
            rd.main(self.cache)
        self.assertIn(f'LaLiga 2627 Alpha v Beta: {ORIGINAL} -> {PLAYED} (FotMob 1): moved', out.call_args[0][0])


if __name__ == '__main__':
    unittest.main()
