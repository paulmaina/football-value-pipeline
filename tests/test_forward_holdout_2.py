"""The second forward holdout (Paul, 1 Dec 2026): every priced match of the eight leagues from 2 Dec 2026.

Nothing here reads a result of a match played after 10 Oct 2026: the period is exercised on made-up files, and on
real EPL history with its start moved into 2024. Nothing is scored and no ledger in the repo is written.
"""
from slow import slow

# A harness run on the real cached history, shared with other files (tests/conftest.py): CI's slow job.
pytestmark = slow

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import evaluation_harness as eh
from tests import epl_research_rows as epl

REPO = Path(__file__).resolve().parents[1]
CFG = json.loads((REPO / 'evaluation_harness_config.json').read_text(encoding='utf-8'))
SECOND = CFG['forward_holdout_2']
V3 = 'slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3'


class Stop(Exception):
    """Raised in place of the harness pass, so main()'s routing is read without scoring anything."""


def write_dates(folder, cfg, last):
    """Made-up football-data.co.uk files with dates only: one early match and one on `last` per league."""
    for league in cfg['leagues']:
        (Path(folder) / f"2627_{eh.hb.CODES[league]}.csv").write_text(
            f'Date,HomeTeam,AwayTeam\n01/10/2026,A,B\n{last},C,D\n', encoding='utf-8')


def declaration(period=None, candidate='C9'):
    data = {'candidate': candidate, 'baseline': 'C6', 'primary_metric': 'AH all',
            'draw_sensitive_lines': [-.5, 0., .5], 'calibration_tolerance': V3,
            'declared_by': 'test', 'declared_at': '2026-12-01T00:00:00Z'}
    return {**data, 'holdout_period': period} if period else data


class ConfigTest(unittest.TestCase):
    def test_the_registered_terms(self):
        self.assertEqual(SECOND['name'], 'eight-leagues-from-2026-12-02-v1')
        self.assertEqual(SECOND['start'], '2026-12-02')
        self.assertEqual(SECOND['start_utc'], '2026-12-02T00:00:00Z')
        self.assertEqual(sorted(SECOND['leagues']), sorted(CFG['leagues']))
        self.assertEqual(len(SECOND['leagues']), 8)
        self.assertEqual(SECOND['book'], 'bet365')
        self.assertTrue(SECOND['locked_in_plain_runs'])
        self.assertEqual(SECOND['ledger'], 'evaluation/forward_holdout_2_ledger.json')
        self.assertEqual([p['name'] for p in eh.forward_periods(CFG)],
                         [CFG['forward_holdout']['name'], SECOND['name']])

    def test_the_first_forward_holdout_is_unchanged(self):
        first = CFG['forward_holdout']
        self.assertEqual((first['name'], first['start'], first['ledger']),
                         ('eight-leagues-from-2026-10-11-v1', '2026-10-11', 'evaluation/forward_holdout_ledger.json'))
        self.assertNotIn('locked_in_plain_runs', first)
        self.assertEqual(eh.forward_ledger(CFG), REPO / first['ledger'])
        self.assertEqual(eh.forward_ledger(CFG, first['name']), REPO / first['ledger'])

    def test_the_ledger_starts_empty_and_is_its_own(self):
        ledger = eh.forward_ledger(CFG, SECOND['name'])
        self.assertEqual(ledger, REPO / 'evaluation' / 'forward_holdout_2_ledger.json')
        self.assertEqual(json.loads(ledger.read_text(encoding='utf-8')), [])
        self.assertEqual(len({ledger, eh.forward_ledger(CFG), eh.LEDGER}), 3)

    def test_an_unknown_period_is_refused(self):
        with self.assertRaisesRegex(ValueError, 'not a configured forward holdout'):
            eh.forward_period(CFG, 'something-else')

    def test_forward_periods_must_follow_each_other(self):
        cfg = {**CFG, 'forward_holdout_2': {**SECOND, 'start': '2026-10-01'}}
        with self.assertRaisesRegex(ValueError, 'starts after the one before'):
            eh.forward_periods(cfg)


class PhaseTest(unittest.TestCase):
    def second_run(self, end='2027-01-01'):
        return {**CFG, eh.FORWARD_RUN: SECOND, 'end_exclusive': end}

    def test_matches_before_the_start_are_not_in_it(self):
        cfg = self.second_run()
        for league in CFG['leagues']:
            self.assertEqual(eh.phase('2026-12-02', league, cfg), 'holdout')
            self.assertEqual(eh.phase('2026-12-01', league, cfg), 'retrospective')
            self.assertEqual(eh.phase('2026-10-20', league, cfg), 'retrospective')  # the first forward holdout
        self.assertEqual(eh.phase('2026-05-01', 'Eredivisie', cfg), 'retrospective')  # the spent holdout
        self.assertEqual(eh.phase('2025-09-01', 'EPL', cfg), 'validation')
        self.assertEqual(eh.phase('2024-09-01', 'EPL', cfg), 'development')

    def test_a_plain_run_locks_it_and_labels_everything_earlier_as_before(self):
        self.assertNotIn(eh.FORWARD_RUN, CFG)
        for league in CFG['leagues']:
            self.assertEqual(eh.phase('2026-12-02', league, CFG), 'holdout')
            self.assertEqual(eh.phase('2027-03-14', league, CFG), 'holdout')
            self.assertEqual(eh.phase('2026-12-01', league, CFG), 'retrospective')
        cases = {('2026-10-20', 'EPL'): 'retrospective', ('2026-10-20', 'Eredivisie'): 'retrospective',
                 ('2026-05-01', 'Eredivisie'): 'holdout', ('2026-05-01', 'EPL'): 'retrospective',
                 ('2025-09-01', 'EPL'): 'validation', ('2024-09-01', 'EPL'): 'development'}
        for (date, league), expected in cases.items():
            self.assertEqual(eh.phase(date, league, CFG), expected, (date, league))

    def test_a_run_on_the_first_forward_holdout_labels_as_before(self):
        cfg = {**CFG, eh.FORWARD_RUN: CFG['forward_holdout'], 'end_exclusive': '2026-11-24'}
        for league in CFG['leagues']:
            self.assertEqual(eh.phase('2026-10-11', league, cfg), 'holdout')
            self.assertEqual(eh.phase('2026-10-10', league, cfg), 'retrospective')

    def test_fold_windows_of_a_plain_run_are_unchanged(self):
        without = {k: v for k, v in CFG.items() if k != 'forward_holdout_2'}
        self.assertEqual(eh.fold_windows(CFG, pd.Timestamp('2027-01-15')),
                         eh.fold_windows(without, pd.Timestamp('2027-01-15')))
        self.assertIn(pd.Timestamp('2026-12-02'),
                      {a for a, _ in eh.fold_windows(self.second_run(), pd.Timestamp('2027-01-15'))})


class EndTest(unittest.TestCase):
    def test_the_first_forward_holdout_ends_where_the_second_starts(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {**CFG, 'seasons': ['2627']}
            write_dates(tmp, cfg, '2026-12-20')
            self.assertEqual(eh.forward_end(cfg, tmp), pd.Timestamp('2026-12-02'))
            self.assertEqual(eh.forward_run_config(cfg, tmp)['end_exclusive'], '2026-12-02')
            self.assertEqual(eh.forward_end(cfg, tmp, SECOND['name']), pd.Timestamp('2026-12-21'))
            run = eh.forward_run_config(cfg, tmp, SECOND['name'])
        self.assertEqual(run[eh.FORWARD_RUN], SECOND)
        self.assertEqual(run['end_exclusive'], '2026-12-21')
        self.assertEqual(run['holdout_end_exclusive'], CFG['holdout_end_exclusive'])

    def test_the_first_forward_holdouts_end_is_unchanged_before_the_second_starts(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {**CFG, 'seasons': ['2627']}
            write_dates(tmp, cfg, '2026-11-23')
            self.assertEqual(eh.forward_end(cfg, tmp), pd.Timestamp('2026-11-24'))

    def test_no_run_before_its_first_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {**CFG, 'seasons': ['2627']}
            write_dates(tmp, cfg, '2026-11-29')
            with self.assertRaisesRegex(ValueError, 'No cached match in the forward holdout yet'):
                eh.forward_run_config(cfg, tmp, SECOND['name'])


class LockedRunTest(unittest.TestCase):
    """A locked (development) run on real EPL history with the second forward holdout moved to 1 Mar 2024: no
    match from the start is forecast, scored or trained on."""

    def test_development_runs_never_include_its_matches(self):
        data = epl.data()
        start, end = pd.Timestamp('2024-03-01'), pd.Timestamp('2024-03-29')
        cfg = {**CFG, 'seasons': ['2122', '2223', '2324'], 'test_start': '2024-02-02',
               'end_exclusive': end.date().isoformat(),
               'forward_holdout': {**CFG['forward_holdout'], 'start': '2024-02-16'},
               'forward_holdout_2': {**SECOND, 'start': start.date().isoformat()}}
        self.assertTrue(((data.Date >= start) & (data.Date < end)).any())
        history = eh.training_rows(data, 'EPL', cfg, False)
        self.assertFalse((history.Date >= start).any())
        self.assertTrue((eh.training_rows(data, 'EPL', cfg, True).Date >= start).any())
        with patch.object(eh.hb, 'load_history', return_value=(data, [], {})):
            records, folds, _, _, _, calib, research = eh.evaluate_league('EPL', 'unused', cfg, False, {'C6', 'M'})
        dates = lambda keys: {pd.Timestamp(k.split('|')[1]) for k in keys}
        self.assertTrue(records)
        self.assertFalse(any(r['phase'] == 'holdout' for r in records))
        self.assertTrue(max(dates(r['fixture_key'] for r in records)) < start)
        self.assertTrue(max(dates(r['fixture_key'] for r in calib if 'fixture_key' in r)) < start)
        self.assertTrue(all(pd.Timestamp(r['date']) < start for r in research))
        self.assertTrue(all(pd.Timestamp(f['training_end']) < start for f in folds))


class ScoringTest(unittest.TestCase):
    """Only a declaration naming the period scores it, into its own ledger. main() is stopped before the harness
    pass, so nothing is scored and no ledger is written."""

    def run_main(self, tmp, extra=()):
        seen = {}

        def stop(cache, cfg, **kwargs):
            seen.update(cfg=cfg, **kwargs)
            raise Stop

        with patch.object(eh, 'historical', side_effect=stop), self.assertRaises(Stop):
            eh.main(['--output', str(Path(tmp) / 'out'), *extra])
        return seen

    def test_a_plain_run_cannot_score_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            seen = self.run_main(tmp)
        self.assertFalse(seen['include_holdout'])
        self.assertNotIn(eh.FORWARD_RUN, seen['cfg'])
        self.assertEqual(eh.phase(SECOND['start'], 'EPL', seen['cfg']), 'holdout')  # skipped by a locked run

    def test_a_declaration_naming_it_routes_to_its_period_and_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / 'cache'
            cache.mkdir()
            for season in CFG['seasons']:
                for league in CFG['leagues']:
                    (cache / f"{season}_{eh.hb.CODES[league]}.csv").write_text(
                        'Date,HomeTeam,AwayTeam\n01/10/2026,A,B\n2026-12-06,C,D\n', encoding='utf-8')
            path = Path(tmp) / 'd.json'
            path.write_text(json.dumps(declaration(SECOND['name'])), encoding='utf-8')
            calls = []
            real = eh.validate_declaration

            def validate(p, cfg, setup, ledger=eh.LEDGER, candidates=None):
                calls.append(ledger)
                return real(p, cfg, setup, ledger, candidates)

            with patch.object(eh, 'validate_declaration', side_effect=validate):
                seen = self.run_main(tmp, ['--cache', str(cache), '--declaration', str(path)])
        self.assertEqual(calls, [eh.forward_ledger(CFG, SECOND['name'])])
        self.assertTrue(seen['include_holdout'])
        self.assertEqual(seen['cfg'][eh.FORWARD_RUN], SECOND)
        self.assertEqual(seen['cfg']['end_exclusive'], '2026-12-07')
        self.assertEqual(seen['keep'], {'C9', 'C6', 'M'})
        self.assertEqual(json.loads(eh.forward_ledger(CFG, SECOND['name']).read_text(encoding='utf-8')), [])

    def test_a_declaration_goes_to_its_own_ledger_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, ledger = Path(tmp) / 'd.json', Path(tmp) / 'second.json'
            path.write_text(json.dumps(declaration(SECOND['name'])), encoding='utf-8')
            self.assertEqual(eh.declared_period(path), SECOND['name'])
            declared = eh.validate_declaration(path, CFG, {'sha256': 'a' * 64}, ledger)
            eh.record_holdout(declared, {'sha256': 'a' * 64}, 'abc', 300, {'passes_holdout_gate': False}, ledger)
            entry = json.loads(ledger.read_text(encoding='utf-8'))[0]
            self.assertEqual((entry['candidate'], entry['holdout_period']), ('C9', SECOND['name']))
            with self.assertRaisesRegex(ValueError, "already scored for candidate 'C9'"):
                eh.validate_declaration(path, CFG, {'sha256': 'b' * 64}, ledger)
            # C9 is spent on the first forward holdout, not on this one: the real ledger here is empty.
            eh.validate_declaration(path, CFG, {'sha256': 'a' * 64}, eh.forward_ledger(CFG, SECOND['name']))
            path.write_text(json.dumps(declaration(SECOND['name'])), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'not a configured forward holdout'):
                eh.validate_declaration(path, {k: v for k, v in CFG.items() if k != 'forward_holdout_2'},
                                        {'sha256': 'a' * 64}, Path(tmp) / 'other.json')
        for ledger in (eh.LEDGER, eh.forward_ledger(CFG)):
            entries = json.loads(ledger.read_text(encoding='utf-8'))
            self.assertFalse(any(e.get('holdout_period') == SECOND['name'] for e in entries))


if __name__ == '__main__':
    unittest.main()
