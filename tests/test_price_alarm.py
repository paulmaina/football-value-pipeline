"""The price alarm (price_alarm.py; Paul, 22 Dec 2026; report only): rule 4 of evaluation/trigger_review/report.md. The
study's past closing prices through the live code, the checks and when they are judged, and what the reports show.

Fixtures and the study's committed files only: no test reads the latest live run."""
from __future__ import annotations

import ast
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

import one_time_reviews as otr
import price_alarm as pa

REPO = Path(__file__).resolve().parents[1]
STUDY = REPO / 'evaluation' / 'trigger_review'
DAY = timedelta(days=1)
T0 = datetime(2026, 11, 3, 12, tzinfo=timezone.utc)


def item(n: int, raw_clv: float | None, watched: str = 'value', per_week: int = 60, start: datetime = T0) -> dict:
    """The n-th graded pick, as the CLV scoreboard's per-pick rows hold it (clv_scoreboard.pick_rows)."""
    kickoff = start + timedelta(days=7 * (n // per_week), minutes=n)
    name = next(w.scoreboard for w in pa.LISTS if w.key == watched)
    return {'list': name, 'raw_clv': raw_clv, 'kickoff_utc': kickoff.isoformat(), 'week': otr.week_of(kickoff),
            'fixture_key': f'secret{n}', 'market': 'Asian Handicap Home +0.25', 'home_team': 'Homers', 'away_team': 'Awayers'}


def items(count: int, mean: float, spread: float = .02, **more) -> list:
    """`count` prices around `mean`, alternating up and down so every week has the same mean."""
    return [item(i, mean + (spread if i % 2 else -spread), **more) for i in range(count)]


class Desk:
    """One output root, reviewed again and again as the weekly report does, with the saved checks carried over."""

    def __init__(self, case: unittest.TestCase):
        folder = tempfile.TemporaryDirectory()
        case.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def review(self, clock: datetime, rows) -> dict:
        info, state = pa.review(self.root, rows, clock)
        path = self.root / pa.STATE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state, sort_keys=True), encoding='utf-8')
        self.info = json.loads(json.dumps(info, sort_keys=True))  # as the reports read it back from summary.json
        return self.info['lists']

    def saved(self) -> dict:
        return json.loads((self.root / pa.STATE).read_text(encoding='utf-8'))

    def text(self) -> str:
        return '\n'.join(pa.alert(self.info) + pa.lines(self.info))


class PastSeasons(unittest.TestCase):
    """The study's lists at their real prices: today's lists have none, so it used the lists under the rules before."""
    LISTS = {'value': 'research before', 'cagey': 'cagey before'}

    @classmethod
    def setUpClass(cls):
        matches = pd.read_csv(STUDY / 'matches.csv.gz', usecols=['match', 'date', 'week'])
        frame = pd.read_csv(STUDY / 'picks.csv.gz', usecols=['list', 'match', 'side', 'line', 'clv_raw'])
        frame = frame.loc[frame.list.isin(cls.LISTS.values())].dropna(subset=['clv_raw'])
        cls.frame = frame.merge(matches, on='match', validate='many_to_one')

    def rows(self, key: str, frame: pd.DataFrame) -> list:
        name = next(w.scoreboard for w in pa.LISTS if w.key == key)
        return [{'list': name, 'raw_clv': r.clv_raw, 'week': r.week, 'kickoff_utc': f'{r.date}T15:00:00+00:00',
                 'fixture_key': str(r.match), 'market': f'{r.side} {r.line}'} for r in frame.itertuples()]

    def test_the_prices_of_the_report(self):
        study = json.loads((STUDY / 'results_b.json').read_text(encoding='utf-8'))['b4']
        for key, name in self.LISTS.items():
            with self.subTest(name):
                part = self.frame.loc[self.frame.list.eq(name)]
                picks = pa.priced(self.rows(key, part), next(w.scoreboard for w in pa.LISTS if w.key == key),
                                  datetime(2022, 7, 1, tzinfo=timezone.utc))
                found, known = pa.check(picks), study[name]['raw_clv']
                self.assertEqual((found['picks'], found['weeks']), (known['n'], known['weeks']))
                self.assertAlmostEqual(100 * found['mean'], known['value'], places=3)
                # The study's error is the spread of its resampled means; this one is the same thing by formula.
                self.assertAlmostEqual(100 * found['standard_error'], known['se'], delta=.03 * known['se'])
                self.assertFalse(found['fired'])

    def test_no_past_season_fires_and_each_check_is_judged_once(self):
        """A report each week through the four seasons, the count starting again each 1 August."""
        start = self.frame.date.str[:4].astype(int) - (self.frame.date.str[5:7].astype(int) < 8)
        for key, name in self.LISTS.items():
            desk, seen = Desk(self), 0
            for season in sorted(start.unique()):
                rows = sorted(self.rows(key, self.frame.loc[self.frame.list.eq(name) & start.eq(season)]),
                              key=lambda r: r['kickoff_utc'])
                clock, before = datetime(int(season), 8, 1, tzinfo=timezone.utc), None
                while len(desk.saved()[key]['checks']) - seen < len(pa.SIZES) if before is not None else True:
                    clock += 7 * DAY
                    if clock >= datetime(int(season) + 1, 8, 1, tzinfo=timezone.utc):
                        break
                    desk.review(clock, [r for r in rows if r['kickoff_utc'] < clock.isoformat()])
                    now = desk.saved()[key]['checks']
                    self.assertEqual(now[:len(before or [])], before or [])  # an earlier check never changes
                    before = now
                checks = before[seen:]
                self.assertEqual([c['at'] for c in checks], list(pa.SIZES), (name, season))
                self.assertFalse(any(c['fired'] for c in checks), (name, season))
                seen = len(before)

    def test_the_line_is_the_report_s(self):
        study = json.loads((STUDY / 'results_b.json').read_text(encoding='utf-8'))['b4']
        self.assertEqual((pa.SIZES, pa.MIN_WEEKS, pa.MEAN), ((300, 600, 1200), 3, -.005))
        self.assertEqual(pa.ERRORS, max(study[name]['boundary'] for name in study))


class ChecksTest(unittest.TestCase):
    def test_quiet_before_its_size_and_three_weeks_whatever_the_prices(self):
        desk, bad = Desk(self), -.02
        value = desk.review(T0 + 60 * DAY, items(299, bad))['value']
        self.assertEqual((value['picks'], value['next_check'], value['last_check']), (299, 300, None))
        value = desk.review(T0 + 60 * DAY, items(600, bad, per_week=300))['value']  # two weeks only
        self.assertEqual((value['weeks'], value['last_check']), (2, None))
        self.assertNotIn(pa.BANNER, desk.text())
        self.assertNotIn('ALARM ON', desk.text())
        self.assertEqual(desk.saved(), {'value': {'checks': []}, 'cagey': {'checks': []}})

    def test_a_check_uses_exactly_its_first_picks_and_is_never_judged_again(self):
        desk, clock = Desk(self), T0 + 60 * DAY
        last = desk.review(clock, items(330, -.02))['value']['last_check']
        self.assertEqual((last['at'], last['picks'], last['weeks'], last['fired']), (300, 300, 5, True))
        saved = desk.saved()['value']['checks']
        rosy = [{**r, 'raw_clv': .05} for r in items(500, 0)]  # the same picks with other closes, and more of them
        for later in (1, 8, 30):
            value = desk.review(clock + later * DAY, rosy)['value']
            self.assertEqual(desk.saved()['value']['checks'], saved)
            self.assertEqual(value['last_check'], saved[0])
            self.assertIn(f'{pa.BANNER}: Value list', desk.text())  # on until the next check says otherwise
        value = desk.review(clock + 40 * DAY, [{**r, 'raw_clv': .05} for r in items(600, 0)])['value']
        self.assertEqual((value['last_check']['at'], value['last_check']['fired'], value['next_check']), (600, False, 1200))
        self.assertNotIn(pa.BANNER, desk.text())
        value = desk.review(clock + 200 * DAY, items(1300, 0))['value']
        self.assertEqual((value['last_check']['at'], value['next_check']), (1200, None))
        self.assertIn('from 1 August', desk.text())

    def test_it_needs_both_half_a_point_and_the_errors(self):
        flat = lambda mean: pa.check(items(600, mean, .001))
        self.assertFalse(flat(-.0049)['fired'])  # far beyond the errors, but under half a point
        self.assertTrue(flat(-.0051)['fired'])
        noisy = [item(i, -.01 + (.2 if (i // 60) % 2 else -.2)) for i in range(600)]  # half a point, but weeks swing
        self.assertFalse(pa.check(noisy)['fired'])
        self.assertLess(pa.check(noisy)['mean'], pa.MEAN)

    def test_the_count_starts_again_on_1_august(self):
        desk = Desk(self)
        desk.review(T0 + 60 * DAY, items(330, -.02))
        self.assertIn(pa.BANNER, desk.text())
        new = datetime(2027, 8, 14, 12, tzinfo=timezone.utc)
        value = desk.review(new + 7 * DAY, items(330, -.02) + [item(i, 0., start=new) for i in range(40)])['value']
        self.assertEqual((value['picks'], value['next_check'], value['last_check']), (40, 300, None))
        self.assertNotIn(pa.BANNER, desk.text())
        self.assertEqual(len(desk.saved()['value']['checks']), 1)  # last season's check stays on file

    def test_each_list_has_its_own_count_and_other_lists_none(self):
        desk = Desk(self)
        other = [{**r, 'list': 'master'} for r in items(700, -.05)]
        none = [item(i, None, 'cagey') for i in range(900, 1000)]  # no closing price: does not count
        found = desk.review(T0 + 60 * DAY, items(320, .0) + items(310, -.02, watched='cagey') + other + none)
        self.assertEqual({k: (v['picks'], v['last_check']['fired']) for k, v in found.items()},
                         {'value': (320, False), 'cagey': (310, True)})
        self.assertIn(f'{pa.BANNER}: Cagey list', desk.text())
        self.assertNotIn(f'{pa.BANNER}: Value list', desk.text())


class ReportsTest(unittest.TestCase):
    def test_totals_only_and_what_to_do(self):
        desk = Desk(self)
        desk.review(T0 + 60 * DAY, items(330, -.02))
        text = desk.text()
        self.assertIn('the prices taken were -2.00% over 300 picks and 5 weeks', text)
        self.assertIn(pa.WHAT_TO_DO, text)
        self.assertIn('No setting fixes this', text)
        for shown in (text, json.dumps(desk.saved()), json.dumps(desk.info)):
            for secret in ('Homers', 'Awayers', 'secret', 'Asian Handicap', '+0.25'):
                self.assertNotIn(secret, shown)

    def test_an_error_is_reported_and_keeps_the_saved_checks(self):
        import price_edge_tracking as pet
        with tempfile.TemporaryDirectory() as tmp:
            root, clock = Path(tmp), T0 + 60 * DAY
            found = pet.closing_prices(root, items(330, -.02), {}, clock)
            self.assertTrue(found['lists']['value']['last_check']['fired'])
            saved = (root / pa.STATE).read_bytes()
            for rows, scoreboard in (([{'list': 'research list'}], {}), ([], {'unavailable': 'KeyError: x'})):
                broken = pet.closing_prices(root, rows, scoreboard, clock + DAY)
                self.assertIn('could not be worked out in this review', '\n'.join(pa.lines(broken)))
                self.assertEqual(pa.alert(broken), [])
                self.assertEqual((root / pa.STATE).read_bytes(), saved)
        self.assertEqual((pa.lines(None), pa.alert(None)), ([], []))

    def test_nothing_that_decides_reads_it(self):
        """Report only: just the reporting modules import it."""
        readers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'price_alarm' in names:
                    readers.add(path.stem)
        self.assertEqual(readers, {'price_edge_tracking', 'trigger_table'})


if __name__ == '__main__':
    unittest.main()
