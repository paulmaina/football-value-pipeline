"""The reviews that are judged once (one_time_reviews.py; Paul, 22 Dec 2026; report only): rules 5 to 10 of
evaluation/trigger_review/report.md. The past seasons through the live code give the report's figures; each review stays
quiet before its size, weeks and date, is judged once and never again, and shows totals only.

Fixtures and the study's committed files only: no test reads the latest live run."""
from __future__ import annotations

import ast
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import numpy as np
import pandas as pd

import one_time_reviews as otr
from research_no_loss_live import A2_VERSION

REPO = Path(__file__).resolve().parents[1]
STUDY = REPO / 'evaluation' / 'trigger_review'
SETTINGS = sorted({r.live[0] for r in otr.REVIEWS})
DAY = timedelta(days=1)
T0 = datetime(2026, 12, 23, 12, tzinfo=timezone.utc)
PICK_REVIEWS = {'research': 'research list', 'stand_in': 'stand-in', 'championship': 'master'}
JUDGED = {'judged_at_utc': '2027-02-02T12:00:00+00:00', 'roll_back': False}  # the live correction's own review


def pick(n: int, lost: bool = False, no_loss: float = .8, day: int | None = None, **more) -> dict:
    """The n-th graded pick in kickoff order, ten a day unless `day` is given."""
    kickoff = T0 + DAY * (n // 10 if day is None else day) + timedelta(minutes=n)
    return {'league': 'Championship', 'home_team': f'Home{n}', 'away_team': f'Away{n}', 'kickoff_utc': kickoff.isoformat(),
            'market': 'Asian Handicap Home +0.25', 'market_to_bet': 'Asian Handicap Home +0.25', 'bookmaker': 'Pinnacle',
            'snapshot_generated_utc': (kickoff - DAY / 2).isoformat(), 'unit_profit': -1.0 if lost else .4,
            'result_status': 'LOST' if lost else 'WON',
            'research_no_loss_model': A2_VERSION, 'research_no_loss_probability': no_loss,
            'ranking_no_loss_probability': no_loss, 'cagey_no_loss_probability': no_loss, 'fit_totals_line': 2.75, **more}


def picks(count: int, every: int, per_day: int = 10, **more) -> list:
    """`count` picks, one in `every` lost, `per_day` a day."""
    return [pick(i, i % every == 0, day=i // per_day, **more) for i in range(count)]


def match(n: int, worse: float, per_day: int = 10) -> dict:
    """The n-th correction-monitoring match: the corrected log loss is `worse` above the uncorrected one."""
    kickoff = T0 + DAY * (n // per_day) + timedelta(minutes=n)
    return {'state': 'GRADED', 'fixture_key': f'secret{n}', 'kickoff_utc': kickoff.isoformat(),
            'gameweek': otr.week_of(kickoff), 'log_loss_gain_2plus': -(worse + .001 * (n % 5 - 2))}


def europe(matches: int, mean: float, error: float | None = .01) -> dict:
    return {'matches': matches, 'weeks': 14, 'ce3n_minus_ce_log_loss': mean, 'standard_error': error}


class Desk:
    """One output root, reviewed again and again as the weekly report does, with the saved verdicts carried over."""

    def __init__(self, case: unittest.TestCase):
        folder = tempfile.TemporaryDirectory()
        case.addCleanup(folder.cleanup)
        self.root, self.settings = Path(folder.name) / 'out', Path(folder.name) / 'settings'
        self.settings.mkdir()
        for name in SETTINGS:
            shutil.copy(REPO / name, self.settings / name)

    def switch(self, key: str, value) -> None:
        file, path, _ = otr.BY_KEY[key].live
        data = json.loads((self.settings / file).read_text(encoding='utf-8'))
        inner = data
        for part in path[:-1]:
            inner = inner[part]
        inner[path[-1]] = value
        (self.settings / file).write_text(json.dumps(data), encoding='utf-8')

    def review(self, clock: datetime, ce3n=None, judged=None, **rows) -> dict:
        lists = {'research list': [], 'master': [], 'stand-in': [], 'monitoring': [], **{k.replace('_', ' '): v for k, v in rows.items()}}
        lists['stand-in'] = lists.pop('stand in', lists['stand-in'])
        lists['research list'] = lists.pop('research', lists['research list'])
        info, state = otr.review(self.root, lists, {'ce3n': ce3n, 'cagey': {'review': judged}}, clock, self.settings)
        path = self.root / otr.STATE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state, sort_keys=True), encoding='utf-8')
        self.info = json.loads(json.dumps(info, sort_keys=True))  # as the reports read it back from summary.json
        return self.info['reviews']

    def saved(self) -> dict:
        return json.loads((self.root / otr.STATE).read_text(encoding='utf-8'))

    def text(self) -> str:
        return '\n'.join(otr.alert(self.info) + otr.lines(self.info))


def study_picks(names) -> pd.DataFrame:
    matches = pd.read_csv(STUDY / 'matches.csv.gz', usecols=['match', 'league', 'phase', 'week', 'date'])
    frame = pd.read_csv(STUDY / 'picks.csv.gz')
    frame = frame.loc[frame.list.isin(names)].merge(matches, on='match', validate='many_to_one')
    start = frame.date.str[:4].astype(int) - (frame.date.str[5:7].astype(int) < 8)
    return frame.assign(season=start).sort_values(['list', 'date', 'match'], kind='stable')


def graded(frame: pd.DataFrame) -> list:
    """A past list's picks as the graded pick file holds them."""
    return [{'league': r.league, 'home_team': f'H{r.match}', 'away_team': 'x', 'market': f'{r.side} {r.line}',
             'kickoff_utc': f'{r.date}T15:00:00+00:00', 'unit_profit': r.ret, 'research_no_loss_model': A2_VERSION,
             'research_no_loss_probability': 1 - r.p_research, 'ranking_no_loss_probability': 1 - r.p_market}
            for r in frame.itertuples()]


class PastSeasons(unittest.TestCase):
    """Rules 5, 6 and 7 of the report on its own past seasons, through the live code."""

    def test_the_value_list_predicted_and_actual(self):
        # report.md, rule 5's table: lost per 100, predicted / actual, on development and on validation
        shown = {'research': ((22.5, 21.2), (21.7, 21.4)), 'research C6S2': ((19.9, 21.0), (20.0, 21.4)),
                 'research C6': ((19.0, 21.6), (19.1, 21.6))}
        frame = study_picks(shown)
        study = json.loads((STUDY / 'results_b.json').read_text(encoding='utf-8'))['b2']['lists']
        for name, phases in shown.items():
            model = name.removeprefix('research').strip() or 'A2'
            for phase, (predicted, actual) in zip(('development', 'validation'), phases):
                with self.subTest(model=model, phase=phase):
                    items = otr.research_items(graded(frame.loc[frame.list.eq(name) & frame.phase.eq(phase)]))
                    found = otr.figures(items)
                    self.assertEqual(round(100 * found['predicted_lost'] / found['counted'], 1), predicted)
                    self.assertEqual(round(100 * found['lost'] / found['counted'], 1), actual)
                    known = study[f'research with {model}'][phase]['gap']
                    mean, low, high = otr.interval([i['x'] for i in items], [i['week'] for i in items])
                    self.assertAlmostEqual(100 * mean, known['value'], places=4)
                    # Another seed than the study's, so its ends agree to a tenth of the interval's width.
                    for end, there in ((low, known['low']), (high, known['high'])):
                        self.assertAlmostEqual(100 * end, there, delta=.1 * (known['high'] - known['low']))

    def test_each_past_season_judges_the_value_list_once_and_keeps_the_model(self):
        """Weekly reports through four seasons: nothing before 600 picks and 12 weeks, then one verdict that later picks
        never change. No season would have switched the model."""
        frame = study_picks(['research'])
        for season, part in frame.groupby('season'):
            rows = graded(part)
            days = [datetime.fromisoformat(r['kickoff_utc']) for r in rows]
            desk, verdicts, clock = Desk(self), [], days[0]
            while clock < days[-1] + 7 * DAY and len(verdicts) < 4:
                clock += 7 * DAY
                known = [r for r, day in zip(rows, days) if day < clock]
                items = otr.research_items(known)
                enough = otr.first_enough([i['week'] for i in items], 600, 12)
                if enough is None and len(items) < 450:
                    continue  # nothing can be judged: only every report near the size and after it is replayed
                found = desk.review(clock, research=known)['research']
                self.assertEqual(found['verdict'] is not None, enough is not None, (season, clock))
                if found['verdict']:
                    verdicts.append(found['verdict'])
            with self.subTest(season=season):
                self.assertGreaterEqual(len(verdicts), 1)
                self.assertTrue(all(v == verdicts[0] for v in verdicts))
                self.assertGreaterEqual(verdicts[0]['counted'], 600)
                self.assertGreaterEqual(verdicts[0]['weeks'], 12)
                self.assertFalse(verdicts[0]['fired'])

    def test_the_european_model(self):
        # report.md, section 2: CE3n against the model before it
        frame = pd.read_csv(STUDY / 'european.csv.gz')
        for phase, value, low, high in (('development', -.0100, -.0202, -.0005), ('validation', -.0436, -.0779, -.0106)):
            part = frame.loc[frame.phase.eq(phase)]
            x = part.ll_CE3n - part.ll_CE
            self.assertEqual(round(float(x.mean()), 4), value)
            mean, a, b = otr.interval(x, part.week)
            self.assertAlmostEqual(a, low, delta=.1 * (high - low))
            self.assertAlmostEqual(b, high, delta=.1 * (high - low))
            error = otr.standard_error(x, part.week)
            self.assertAlmostEqual(error, (high - low) / 3.92, delta=.15 * (high - low) / 3.92)  # few weeks: a little wider
            clock = otr.EUROPE_FROM
            judged = otr.judge_european({'matches': len(part), 'weeks': part.week.nunique(), 'standard_error': error,
                                         'ce3n_minus_ce_log_loss': float(x.mean())}, clock)
            self.assertFalse(judged['fired'])

    def test_the_correction_against_none(self):
        # report.md, section 2: log loss on a win by two or more goals, corrected minus uncorrected
        frame = pd.read_csv(STUDY / 'matches.csv.gz')
        won = frame.margin.abs().ge(2)
        loss = lambda p: -np.log(np.where(won, p, 1 - p))
        frame['x'] = loss(frame.p2) - loss(frame.u2)
        for phase, value, low, high in (('development', -.0020, -.0032, -.0008), ('validation', -.0035, -.0060, -.0011)):
            rows = [{'state': 'GRADED', 'kickoff_utc': f'{r.date}T15:00:00+00:00', 'gameweek': r.week, 'fixture_key': r.fixture_key,
                     'log_loss_gain_2plus': -r.x} for r in frame.loc[frame.phase.eq(phase)].itertuples()]
            items = otr.correction_items(rows)
            mean, a, b = otr.interval([i['x'] for i in items], [i['week'] for i in items])
            self.assertEqual(round(mean, 4), value)
            self.assertAlmostEqual(a, low, delta=.0002)
            self.assertAlmostEqual(b, high, delta=.0002)
            judged = otr.judge(otr.BY_KEY['correction_none'], items)
            self.assertFalse(judged['fired'])
            self.assertGreaterEqual(judged['weeks'], 12)

    def test_the_sizes_and_lines_are_the_report_s(self):
        self.assertEqual({r.key: (r.need, r.weeks) for r in otr.REVIEWS},
                         {'research': (600, 12), 'european': (189, 1), 'correction_none': (600, 12), 'stand_in': (200, 12),
                          'championship': (200, 12), 'lucky_lines': (400, 1)})
        self.assertEqual(otr.EUROPE_LINES, ((234, 2.60), (189, 2.75)))
        study = json.loads((STUDY / 'results_a.json').read_text(encoding='utf-8'))['european']
        for matches, line in otr.EUROPE_LINES:
            self.assertEqual(study[f'one look at {matches}']['with a boundary set by simulation']['standard_errors'], line)


class QuietThenOnce(unittest.TestCase):
    def test_nothing_before_the_picks_and_the_weeks_then_one_verdict(self):
        for key, name in PICK_REVIEWS.items():
            item = otr.BY_KEY[key]
            slow, fast = 2 if item.need == 200 else 7, 40  # picks a day: size reached after the weeks, or well before
            with self.subTest(key):
                desk = Desk(self)
                rows = picks(item.need, 3, slow)
                show = lambda given, clock=T0 + 120 * DAY: desk.review(clock, **{name.replace(' ', '_').replace('-', '_'): given})[key]
                self.assertIsNone(show(rows[:-1])['verdict'])
                self.assertNotIn(otr.BANNER, desk.text())
                found = show(rows)
                self.assertEqual((found['verdict']['counted'], found['verdict']['weeks'] >= 12), (item.need, True))
                self.assertTrue(found['verdict']['fired'])  # one in three lost, one in five predicted
                self.assertIn(f'{otr.BANNER}: {item.name}', desk.text())
                self.assertIn(item.setting, desk.text())
                # Enough picks in under 12 weeks: still nothing; then on the first picks that reach the 12th week.
                quick = Desk(self)
                early = picks(item.need * 2, 3, fast)
                quick.review(T0 + 60 * DAY, **{name.replace(' ', '_').replace('-', '_'): early})
                self.assertEqual(quick.saved(), {})
                later = early + [pick(10_000 + i, day=7 * w) for i, w in enumerate(range(2, 16))]
                found = quick.review(T0 + 120 * DAY, **{name.replace(' ', '_').replace('-', '_'): later})[key]
                self.assertEqual(found['verdict']['weeks'], 12)
                self.assertGreater(found['verdict']['counted'], item.need)
                self.assertLess(found['verdict']['counted'], len(later))

    def test_a_verdict_is_never_worked_out_again(self):
        desk = Desk(self)
        first = desk.review(T0 + 100 * DAY, research=picks(600, 5, 7))['research']
        self.assertFalse(first['verdict']['fired'])  # one in five lost, as predicted
        saved = (desk.root / otr.STATE).read_bytes()
        # Later results are far worse, and an early one is corrected: the figures move, the verdict and its file do not.
        worse = picks(600, 5, 7) + [pick(600 + i, True, day=90 + i // 7) for i in range(600)]
        worse[1]['unit_profit'] = -1.0
        for clock in (T0 + 101 * DAY, T0 + 300 * DAY, T0 + 700 * DAY):
            found = desk.review(clock, research=worse)['research']
            self.assertEqual((found['counted'], found['verdict']), (1200, first['verdict']))
            self.assertEqual((desk.root / otr.STATE).read_bytes(), saved)
            self.assertNotIn(otr.BANNER, desk.text())
        self.assertIn('did not fire, kept', desk.text())

    def test_exactly_the_first_picks_in_kickoff_order(self):
        rows = picks(600, 5, 7)
        after = [pick(600 + i, True, day=90) for i in range(50)]  # in the same report, but past the size
        desk = Desk(self)
        found = desk.review(T0 + 120 * DAY, research=[*after, *reversed(rows)])['research']
        self.assertEqual((found['verdict']['counted'], found['verdict']['lost']), (600, 120))
        self.assertEqual((found['counted'], found['lost']), (650, 170))

    def test_one_pick_a_match_and_no_postponed_match(self):
        old = pick(1, True, .5, snapshot_captured_utc='2026-12-20T00:00:00Z')
        new = pick(1, False, .9, snapshot_captured_utc='2026-12-21T00:00:00Z', market='Asian Handicap Home +0.50')
        waiting = [pick(2, unit_profit=None), pick(3, unit_profit=''), pick(4, unit_profit=float('nan'))]
        items = otr.research_items([new, old, *waiting, pick(5, no_loss=None), pick(6, research_no_loss_model='c6s2-v1')])
        self.assertEqual([(i['lost'], round(i['p'], 6)) for i in items], [(0, .1)])
        # The stand-in counts every graded pick the review's own table counts (two lines on one match are two bets).
        self.assertEqual(len(otr.lost_items([new, old], ('cagey_no_loss_probability',), once=False)), 2)
        self.assertEqual(len(otr.championship_items([pick(1), pick(2, league='Serie A')])), 1)

    def test_the_european_review_waits_for_the_last_final(self):
        desk = Desk(self)
        clearly_worse = europe(250, .05)  # five standard errors
        for clock in (T0, otr.EUROPE_FROM - DAY):
            self.assertIsNone(desk.review(clock, clearly_worse)['european']['verdict'])
            self.assertNotIn(otr.BANNER, desk.text())
        self.assertIsNone(desk.review(otr.EUROPE_FROM, europe(188, .05))['european']['verdict'])  # too few: it carries on
        self.assertIsNone(desk.review(otr.EUROPE_FROM, europe(240, .05, None))['european']['verdict'])
        self.assertIsNone(desk.review(otr.EUROPE_FROM, None)['european']['verdict'])  # its figures failed in this report
        found = desk.review(otr.EUROPE_FROM, clearly_worse)['european']['verdict']
        self.assertEqual((found['fired'], found['line'], found['counted']), (True, 2.60, 250))
        self.assertIn('live.european "v4"', desk.text())
        self.assertEqual(desk.review(otr.EUROPE_FROM + 7 * DAY, europe(251, -.05))['european']['verdict'], found)

    def test_the_european_lines(self):
        for matches, line in ((234, 2.60), (260, 2.60), (212, 2.60), (211, 2.75), (189, 2.75)):
            for errors, fired in ((line + .01, True), (line - .01, False)):
                got = otr.judge_european(europe(matches, errors * .01), otr.EUROPE_FROM)
                self.assertEqual((got['line'], got['fired']), (line, fired), (matches, errors))

    def test_the_correction_waits_for_the_live_correction_s_own_review(self):
        desk, rows = Desk(self), [match(i, .02, 7) for i in range(650)]
        found = desk.review(T0 + 120 * DAY, monitoring=rows)['correction_none']
        self.assertEqual((found['verdict'], found['waits'], found['counted']), (None, True, 650))
        found = desk.review(T0 + 127 * DAY, monitoring=rows, judged=JUDGED)['correction_none']
        self.assertEqual((found['verdict']['counted'], found['verdict']['fired']), (600, True))
        self.assertIn('cagey_correction_enabled false', desk.text())
        better = Desk(self)
        found = better.review(T0 + 120 * DAY, monitoring=[match(i, -.02, 7) for i in range(650)], judged=JUDGED)
        self.assertFalse(found['correction_none']['verdict']['fired'])
        few = Desk(self).review(T0 + 120 * DAY, monitoring=[match(i, .02, 7) for i in range(599)], judged=JUDGED)
        self.assertIsNone(few['correction_none']['verdict'])

    def lines_(self, plus: int, other: int, before: int = 0) -> list:
        rows = []
        for count, start, line, every in ((plus, 0, '+0.25', 10), (other, 5000, '+0.00', 5)):
            for i in range(count):
                row = pick(start + i, i % every == 0, day=i // 10, market=f'Asian Handicap Home {line}',
                           market_to_bet=f'Asian Handicap Home {line}')
                if i < before:
                    row['snapshot_generated_utc'] = '2026-12-15T23:59:59Z'  # before plus lines were drawn first
                rows.append(row)
        return rows

    def test_the_plus_line_review_is_due_for_four_weeks_and_then_finished(self):
        desk, clock = Desk(self), T0 + 100 * DAY
        for plus, other, before in ((399, 500, 0), (500, 399, 0), (420, 420, 30)):
            self.assertIsNone(desk.review(clock, master=self.lines_(plus, other, before))['lucky_lines']['verdict'])
            self.assertNotIn('DUE', desk.text())
        verdict = desk.review(clock, master=self.lines_(450, 430))['lucky_lines']['verdict']
        self.assertEqual({g: (v['counted'], v['lost']) for g, v in verdict['groups'].items()},
                         {'plus': (400, 40), 'other': (400, 80)})
        self.assertAlmostEqual(verdict['mean'], -.1)
        self.assertLessEqual(verdict['interval_95'][0], verdict['mean'])
        self.assertFalse(verdict['fired'])  # it has no firing outcome: Paul reads it
        for days, due in ((0, True), (27, True), (28, False), (90, False)):
            found = desk.review(clock + days * DAY, master=self.lines_(600, 600))['lucky_lines']
            self.assertEqual(found['verdict'], verdict)
            self.assertEqual(otr.LUCKY_BANNER in desk.text(), due, days)
        self.assertIn('for you to read: plus lines lost 10.0 per 100 and other lines 20.0', desk.text())


class SettingsTest(unittest.TestCase):
    """Each review names a setting that exists and that the pipeline accepts; a switched setting ends its review."""

    def test_every_review_watches_what_is_live(self):
        for item in otr.REVIEWS:
            self.assertTrue(otr.is_live(item), item.key)
            self.assertIn(item.live[0], item.setting)

    def test_the_settings_a_rule_goes_back_to_still_work(self):
        from unittest.mock import patch
        import price_edge_cagey_shortlist as cagey
        import research_no_loss_live as nll
        import team_research as tr
        desk = Desk(self)
        for key, value in (('research', 'C6S2'), ('european', 'v4'), ('correction_none', False), ('stand_in', False),
                           ('championship', 'excluded')):
            desk.switch(key, value)
            self.assertFalse(otr.is_live(otr.BY_KEY[key], desk.settings), key)
        with patch.object(tr, 'RESEARCH_CONFIG', desk.settings / 'research_config.json'):
            self.assertEqual(tr.configured_live()['european'], tr.V4_VERSION)
        self.assertIn('D', json.loads((REPO / 'cagey_correction_config.json').read_text(encoding='utf-8'))['cagey_corrections'])
        self.assertTrue(cagey.CORRECTION_D and nll.VERSION and nll.A2_VERSION)

    def test_a_switched_setting_stops_the_count_or_ends_the_banner(self):
        rows = picks(600, 3, 7)
        stopped = Desk(self)
        stopped.switch('research', 'C6S2')
        self.assertIsNone(stopped.review(T0 + 120 * DAY, research=rows)['research']['verdict'])
        self.assertIn('stopped: its setting is already switched', stopped.text())
        desk = Desk(self)
        desk.review(T0 + 120 * DAY, research=rows)
        self.assertIn(otr.BANNER, desk.text())
        desk.switch('research', 'C6S2')
        desk.review(T0 + 121 * DAY, research=rows)
        self.assertNotIn(otr.BANNER, desk.text())
        self.assertIn('fired, and the setting has been switched since', desk.text())


class ReportsTest(unittest.TestCase):
    def test_progress_only_before_a_review_is_judged(self):
        desk = Desk(self)
        desk.review(T0 + 30 * DAY, europe(56, .002), research=picks(500, 2, 40), master=picks(90, 2, 4),
                    stand_in=picks(66, 2, 4), monitoring=[match(i, .05) for i in range(300)])
        text = desk.text()
        for word in (otr.BANNER, 'FIRED', 'firing', 'due', 'DUE', 'recommended', 'TRIGGERED'):
            self.assertNotIn(word, text)
        for shown in ('500 of 600 graded value picks, 3 of 12 weeks; 250 lost, 100.0 predicted',
                      '56 graded matches, 14 weeks; log loss +0.0020 against the older model, where below zero is better',
                      '300 of 600 graded matches, 5 of 12 weeks', '66 of 200 graded picks', '90 of 200 graded master picks'):
            self.assertIn(shown, text)
        self.assertEqual(desk.saved(), {})

    def test_totals_only(self):
        """Most of these matches are in locked holdouts: no team, league, line or match key is saved or shown."""
        desk = Desk(self)
        desk.review(otr.EUROPE_FROM, europe(240, .05), JUDGED, research=picks(600, 3, 7), master=picks(1000, 3, 7),
                    stand_in=picks(300, 3, 3), monitoring=[match(i, .05, 7) for i in range(700)])
        self.assertEqual(set(desk.saved()), {'research', 'european', 'correction_none', 'stand_in', 'championship'})
        for text in (desk.text(), json.dumps(desk.saved()), json.dumps(desk.info)):
            for secret in ('Home', 'Away', 'secret', 'Asian Handicap Home', '+0.25', '2026-12-2'):
                self.assertNotIn(secret, text)

    def test_the_weekly_review_saves_the_verdicts_and_an_error_keeps_them(self):
        import price_edge_tracking as pet
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = {'research list': pd.DataFrame(picks(600, 3, 7)), 'master': pd.DataFrame(), 'cagey tier': pd.DataFrame(),
                      'monitoring': pd.DataFrame()}
            clock = T0 + 120 * DAY
            found = pet.judged_once(root, frames, None, clock)
            self.assertTrue(found['reviews']['research']['verdict']['fired'])
            saved = (root / otr.STATE).read_bytes()
            self.assertEqual(json.loads(saved)['research'], found['reviews']['research']['verdict'])
            broken = pet.judged_once(root, frames, {'ce3n': {'matches': 1}}, clock + DAY)
            self.assertIn('unavailable', broken)
            self.assertEqual((root / otr.STATE).read_bytes(), saved)
            text = '\n'.join(otr.lines(broken) + otr.alert(broken))
            self.assertIn('Nothing was judged, and the saved results are unchanged', text)
            (root / otr.STATE).write_text('{torn', encoding='utf-8')  # an unreadable file is never overwritten
            self.assertIn('unavailable', pet.judged_once(root, frames, None, clock))
            self.assertEqual((root / otr.STATE).read_text(encoding='utf-8'), '{torn')

    def test_the_stand_in_counts_a_pick_on_both_lists_once(self):
        import price_edge_tracking as pet
        rows = picks(40, 4, 4)
        with tempfile.TemporaryDirectory() as tmp:
            found = pet.judged_once(Path(tmp), {'research list': pd.DataFrame(), 'master': pd.DataFrame(rows[:15]),
                                                'cagey tier': pd.DataFrame(rows + [pick(900 + i, fit_totals_line=2.5) for i in range(9)]),
                                                'monitoring': pd.DataFrame()}, None, T0)
        self.assertEqual((found['reviews']['stand_in']['counted'], found['reviews']['stand_in']['lost']), (40, 10))

    def test_an_earlier_summary_has_no_section(self):
        self.assertEqual((otr.lines(None), otr.alert(None), otr.alert({})), ([], [], []))

    def test_nothing_that_decides_reads_it(self):
        """Report only: just the reporting modules import it."""
        readers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'one_time_reviews' in names:
                    readers.add(path.stem)
        self.assertEqual(readers, {'model_activity', 'performance_report_data', 'price_alarm', 'price_edge_tracking',
                                   'research_monitoring', 'trigger_table'})


if __name__ == '__main__':
    unittest.main()
