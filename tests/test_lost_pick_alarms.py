"""The three lost-pick alarms (lost_pick_alarms.py; Paul, 22 Dec 2026; report only): the four past seasons through the live
code, what restarts a count and what does not, an alarm that fires, stays on and is cleared, and what the weekly report,
the Dashboard, the trigger table and the workflow show."""
from __future__ import annotations

import ast
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock
import warnings

import pandas as pd

import lost_pick_alarms as lpa
import pinned_runs

REPO = Path(__file__).resolve().parents[1]
STUDY = REPO / 'evaluation' / 'trigger_review'
DAY = timedelta(days=1)
T0 = datetime(2026, 12, 22, 9, tzinfo=timezone.utc)
RATING = {'cagey_correction_enabled': True, 'cagey_correction_live': {'domestic': 'D_pow2', 'european': 'D'},
          'cagey_corrections': {'D_pow2': {'model_version': 'pow2-1', 'devig': 'power'},
                                'D': {'model_version': 'd-1', 'devig': 'proportional'}},
          'totals_line_fallback': True}
# Archived runs just before and after the one rating change so far and three changes of the lists' rules (pinned_runs.py).
STAND_IN_ON = '6532fbc930e92ea6'                      # 30 Nov 2026: the goals line stand-in was switched on
REAL_RUNS = ('e4ba4c240bb7905a', STAND_IN_ON,
             'a4f83a638b2d3f77', '1cae94bc4999b384',  # 14 Dec: the master on Asian handicap lines only
             'b06b576ddc20e224', '154b06dd38887b71',  # 20 Dec: the cagey list's price rule, Lucky_Picks v10
             'aba37527434544d2', 'fe80d3936d43cde5')  # 22 Dec: Lucky_Picks v13, no fill and no price-drift skip


def utc(*parts) -> datetime:
    return datetime(*parts, tzinfo=timezone.utc)


def pick(n: int, lost: bool = False, no_loss: float = .8, generated: datetime = T0, **more) -> dict:
    """A graded row as the graded pick files hold it; the n-th match in kickoff order."""
    return {'snapshot_generated_utc': generated.isoformat(), 'kickoff_utc': (generated + timedelta(hours=n + 1)).isoformat(),
            'league': 'Serie A', 'home_team': f'Home {n}', 'away_team': f'Away {n}', 'market': 'Asian Handicap Home -0.50',
            'handicap_side': 'home', 'handicap_line': -0.5, 'snapshot_commit': 'a' * 40, 'fixture_id': f'f{n}',
            'unit_profit': -1.0 if lost else .45, 'ranking_no_loss_probability': no_loss,
            'cagey_no_loss_probability': no_loss, 'fit_totals_line': 2.5, **more}


def picks(count: int, lost: int, start: int = 0, **more) -> list:
    """`count` picks, the first `lost` of them lost."""
    return [pick(start + i, i < lost, **more) for i in range(count)]


class Desk:
    """One output root, reviewed again and again as the weekly report does, with the saved state carried over."""

    def __init__(self, case: unittest.TestCase, runs=((T0, RATING),)):
        folder = tempfile.TemporaryDirectory()
        case.addCleanup(folder.cleanup)
        self.root, self.runs, self.earlier = Path(folder.name), list(runs), {}

    def review(self, clock: datetime, clear: str | None = None, **lists) -> dict:
        info, state = lpa.review(self.root, {a.key: lists.get(a.key, []) for a in lpa.ALARMS}, self.runs, clock, clear,
                                 lambda: self.earlier)
        path = self.root / lpa.STATE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state, sort_keys=True), encoding='utf-8')
        self.info = json.loads(json.dumps(info, sort_keys=True))  # as the reports read it back from summary.json
        return self.info['alarms']

    def saved(self) -> dict:
        return json.loads((self.root / lpa.STATE).read_text(encoding='utf-8'))


class PastSeasons(unittest.TestCase):
    """The four past seasons, reviewed every Monday by the live code with its saved state."""
    # evaluation/trigger_review/report.md, "On real seasons both alarms stayed quiet", and rule 3's "at most 2.19"
    REPORT = {'master': (1.09, 0.05, 0.88, 0.42), 'lucky': (1.92, 0.52, 1.28, 1.67), 'cagey': (2.19, 1.29, 0.97, 1.41)}
    SEASONS = ('2022/23', '2023/24', '2024/25', '2025/26')

    @classmethod
    def setUpClass(cls):
        matches = pd.read_csv(STUDY / 'matches.csv.gz', usecols=['match', 'date'])
        cls.lists = {}
        for name in ('picks', 'lucky'):
            frame = pd.read_csv(STUDY / f'{name}.csv.gz').merge(matches, on='match', validate='many_to_one')
            frame = frame.sort_values([c for c in ('list', 'seed') if c in frame] + ['date', 'match'], kind='stable')
            start = frame.date.str[:4].astype(int) - (frame.date.str[5:7].astype(int) < 8)
            cls.lists[name] = frame.assign(season=start.astype(str) + '/' + ((start + 1) % 100).astype(str))

    def parts(self, key: str) -> list:
        """The list's picks; Lucky_Picks has ten seeded draws, and the report gives the highest of them."""
        if key == 'lucky':
            return [part for _, part in self.lists['lucky'].groupby('seed')]
        return [self.lists['picks'].loc[self.lists['picks'].list.eq(key)]]

    def season(self, alarm: lpa.Alarm, rows: pd.DataFrame, season: str) -> dict:
        """The alarm's saved state after a season of weekly reviews."""
        opening = utc(int(season[:4]), 8, 1)
        graded = [(utc(*map(int, day.split('-'))),
                   {'snapshot_generated_utc': opening.isoformat(), 'kickoff_utc': f'{day}T12:00:00+00:00',
                    'league': 'any', 'home_team': f'{n:06d}', 'away_team': 'x', 'market': '',
                    'unit_profit': -1.0 if lost else 0.0,  # not lost: here a refund
                    **{column: 1 - p for column in lpa.RATINGS[alarm.key][:1]}})
                  for n, (day, lost, p) in enumerate(zip(rows.date, rows.lost, rows.p_market))]
        saved, clock, seen = {}, opening, 0
        while seen < len(graded):
            clock += 7 * DAY
            known = [row for day, row in graded if day < clock]
            if len(known) // alarm.every > seen // alarm.every:  # a review between two checks judges nothing
                _, saved = lpa.update(alarm, saved, known, [(opening, RATING)], clock, start=opening)
            seen = len(known)
        return saved

    def test_they_stay_quiet_with_the_highest_values_of_the_report(self):
        study = json.loads((STUDY / 'results_carry.json').read_text(encoding='utf-8'))
        for alarm in lpa.ALARMS:
            for season, shown in zip(self.SEASONS, self.REPORT[alarm.key]):
                with self.subTest(alarm=alarm.key, season=season):
                    states = [self.season(alarm, part.loc[part.season.eq(season)], season) for part in self.parts(alarm.key)]
                    checks = [c for state in states for c in state['checks']]
                    highest = max(c['value'] for c in checks)
                    self.assertFalse(any(c['fired'] for c in checks))
                    self.assertEqual(f'{highest:.2f}', f'{shown:.2f}')
                    self.assertAlmostEqual(highest, study[alarm.key]['today_quiet'][season]['highest_z'], places=3)

    def test_the_numbers_are_the_study_s(self):
        study = json.loads((STUDY / 'results_carry.json').read_text(encoding='utf-8'))
        for alarm, (line, factor) in zip(lpa.ALARMS, ((2.40, '1.11'), (2.50, '1.06'), (3.05, '1.14'))):
            self.assertEqual((alarm.line, f'{alarm.factor:.2f}'), (line, factor))
            self.assertIn(alarm.key, study)

    def test_the_number_that_fires_is_the_report_s(self):
        for alarm, at in ((lpa.ALARMS[0], {100: 29, 200: 51, 300: 73}), (lpa.ALARMS[1], {50: 17, 100: 29, 200: 52}),
                          (lpa.ALARMS[2], {500: 146})):
            for count, lost in at.items():
                fires = lpa.fires_at(alarm, count * alarm.p, count * alarm.variance)
                self.assertEqual(fires, lost, (alarm.key, count))
                z = [lpa.value(alarm, n, count * alarm.p, count * alarm.variance) > alarm.line for n in (lost - 1, lost)]
                self.assertEqual(z, [False, True])


class Restarts(unittest.TestCase):
    CLOCK = T0 + 20 * DAY

    def start(self, *later, clock=CLOCK, cleared=()):
        """The count's start and reason with `later` summaries, one run a day after the first."""
        runs = [(T0, RATING), *((T0 + (i + 1) * DAY, s) for i, s in enumerate(later))]
        return lpa.count_start(runs, clock, cleared)

    def test_a_selection_rule_change_does_not_restart_the_count(self):
        changed = {**RATING, 'selection_policy_version': 'a-new-rule', 'cagey_tier_rule': 'another',
                   'master_shortlist': {'version': 'new', 'rule': {'min_no_loss': .9}},
                   'lucky_picks': {'rule_version': 'lucky-picks-v99'}, 'value_rule': 'another',
                   'research_model': {'domestic': 'a newer research model'}}
        self.assertEqual(self.start(RATING, changed), (lpa.START, 'the alarms began'))

    def test_a_rating_change_restarts_it(self):
        refit = {**RATING, 'cagey_corrections': {**RATING['cagey_corrections'],
                                                 'D_pow2': {'model_version': 'pow2-2', 'devig': 'power'}}}
        for changed, why in (
                ({**RATING, 'cagey_correction_live': {'domestic': 'D', 'european': 'D'}}, 'the goal-margin correction changed'),
                (refit, 'the goal-margin correction changed'),
                ({**RATING, 'cagey_correction_enabled': False}, 'the goal-margin correction changed'),
                ({**RATING, 'totals_line_fallback': False}, 'the goals line stand-in was switched off')):
            with self.subTest(why=why):
                self.assertEqual(self.start(RATING, changed, changed), (T0 + 2 * DAY, why))
        # Back again is another change, and a run that recorded no rating is not one.
        self.assertEqual(self.start(refit, {}, RATING)[0], T0 + 3 * DAY)
        self.assertEqual(self.start({}, RATING)[0], lpa.START)

    def test_a_new_season_restarts_it(self):
        self.assertEqual(self.start(clock=utc(2027, 7, 31, 23))[0], lpa.START)
        self.assertEqual(self.start(clock=utc(2027, 8, 1)), (utc(2027, 8, 1), 'a new season began'))
        self.assertEqual(self.start(clock=utc(2028, 1, 10))[0], utc(2027, 8, 1))

    def test_real_runs_restart_only_for_the_stand_in(self):
        """Pinned archived runs: the switch of 30 Nov 2026 is a restart; the rule changes of 14, 20 and 22 Dec are not."""
        runs, rules = {}, set()
        for name in REAL_RUNS:
            folder = pinned_runs.snapshot(name)
            meta = json.loads((folder / 'metadata.json').read_text(encoding='utf-8'))
            summary = json.loads((folder / 'selection_summary.json').read_text(encoding='utf-8'))
            runs[name] = (lpa.parse_utc(meta['generated_at_utc']), summary)
            rules.add((summary.get('cagey_tier_rule'), summary['master_shortlist']['version'],
                       (summary.get('lucky_picks') or {}).get('version')))
        self.assertGreaterEqual(len(rules), 5)  # the lists' rules did change
        self.assertEqual(lpa.rating_changes(runs.values()),
                         [(runs[STAND_IN_ON][0], 'the goals line stand-in was switched on')])

    def test_only_picks_from_runs_since_the_start_count(self):
        old = picks(3, 3, generated=lpa.START - DAY)
        graded, _ = lpa.graded_picks('master', [*old, *picks(2, 1)], lpa.START)
        self.assertEqual((len(graded), sum(x['lost'] for x in graded)), (2, 1))


class Counting(unittest.TestCase):
    def test_refunds_missing_results_and_ratings(self):
        rows = [pick(0, True), pick(1, unit_profit=0.0), pick(2, unit_profit=-.5), pick(3, unit_profit=float('nan')),
                pick(4, unit_profit=None), pick(5, True, no_loss=float('nan'))]
        graded, unrated = lpa.graded_picks('master', rows, lpa.START)
        self.assertEqual(([x['lost'] for x in graded], unrated), ([1, 0, 1], 1))

    def test_the_cagey_list_reads_its_own_rating(self):
        rows = [pick(0, cagey_no_loss_probability=.7), pick(1, cagey_no_loss_probability=None, corrected_no_loss_probability=.6)]
        graded, _ = lpa.graded_picks('cagey', rows, lpa.START)
        self.assertEqual([round(x['p'], 6) for x in graded], [.3, .4])

    def test_a_check_uses_exactly_the_first_picks_and_is_never_judged_again(self):
        desk = Desk(self)
        rows = picks(130, 10)                 # 10 of the first 100 lost, none after them
        info = desk.review(T0 + 30 * DAY, master=rows)
        check = info['master']['last_check']
        self.assertEqual((check['at'], check['picks'], check['lost'], check['predicted_lost']), (100, 100, 10, 20.0))
        self.assertEqual((info['master']['counted'], info['master']['next_check']), (130, 200))
        late = [{**r, 'unit_profit': -1.0} for r in rows]  # every result corrected to a loss afterwards
        self.assertEqual(desk.review(T0 + 37 * DAY, master=late)['master']['last_check'], check)
        self.assertIsNone(desk.info['alarms']['master']['on'])

    def test_the_cagey_check_uses_the_last_500(self):
        desk = Desk(self)
        rows = [*picks(250, 70, no_loss=.77), *picks(500, 60, start=250, no_loss=.77)]
        info = desk.review(T0 + 60 * DAY, cagey=rows[:749])['cagey']
        self.assertEqual((info['last_check']['at'], info['next_check'], info['counted']), (500, 750, 499))
        info = desk.review(T0 + 61 * DAY, cagey=rows)['cagey']
        self.assertEqual((info['last_check']['at'], info['last_check']['picks'], info['last_check']['lost']), (750, 500, 60))
        self.assertEqual(info['counted'], 250)  # what the check at 1,000 already has

    def test_the_first_season_check_waits_for_its_size(self):
        desk = Desk(self)
        info = desk.review(T0 + 5 * DAY, master=picks(99, 60), lucky=picks(49, 40), cagey=picks(499, 300))
        self.assertEqual([info[a.key]['last_check'] for a in lpa.ALARMS], [None] * 3)
        self.assertEqual([info[a.key]['next_check'] for a in lpa.ALARMS], [100, 50, 500])


class FiresAndClears(unittest.TestCase):
    def fired(self):
        desk = Desk(self)
        desk.earlier = {lpa.offer_key(r): .75 for r in picks(100, 0)[:90]}
        rows = picks(100, 45, fit_totals_line=2.5)
        for row in rows[:12]:
            row['fit_totals_line'] = 2.25
        self.rows = rows
        desk.review(T0 + 30 * DAY, master=rows, lucky=picks(60, 9))
        return desk

    def test_a_fault_fires_and_stays_on_until_cleared(self):
        desk = self.fired()
        on = desk.info['alarms']['master']['on']
        self.assertEqual((on['at'], on['lost'], on['predicted_lost'], on['fires_at']), (100, 45, 20.0, 31))
        self.assertEqual(on['step_two'], {'compared': 90, 'compared_lost': 45, 'today_predicted': 18.0,
                                          'earlier_predicted': 22.5, 'stand_in_picks': 12, 'stand_in_lost': 12,
                                          'stand_in_predicted': 2.4})
        quiet = [*self.rows, *picks(300, 0, start=100)]
        for clock in (T0 + 37 * DAY, T0 + 60 * DAY):
            info = desk.review(clock, master=quiet, lucky=picks(60, 9))
            self.assertEqual(info['master']['on'], on)
        self.assertEqual(len(desk.saved()['master']['checks']), 1)  # nothing is judged while it is on
        desk.runs.append((T0 + 61 * DAY, {**RATING, 'totals_line_fallback': False}))
        self.assertEqual(desk.review(utc(2027, 9, 1), master=quiet)['master']['on'], on)  # nor does a restart clear it

    def test_clearing_restarts_only_that_alarm(self):
        desk = self.fired()
        cleared, before = T0 + 38 * DAY, desk.info['alarms']['lucky']
        info = desk.review(cleared, 'master', master=self.rows, lucky=picks(60, 9))
        self.assertEqual((info['master']['on'], info['master']['graded_picks']), (None, 0))
        self.assertEqual((info['master']['count_from_utc'], info['master']['why']),
                         (cleared.isoformat(), 'you cleared this alarm'))
        self.assertEqual(info['lucky'], before)
        self.assertEqual(desk.saved()['lucky']['cleared_utc'], [])
        after = picks(5, 1, start=2000, generated=cleared + timedelta(hours=1))
        info = desk.review(cleared + 7 * DAY, master=[*self.rows, *after], lucky=picks(60, 9))
        self.assertEqual((info['master']['graded_picks'], info['master']['lost'], info['master']['next_check']), (5, 1, 100))
        self.assertIsNone(info['master']['on'])
        self.assertIn('Master: counting again since 29 Jan 2027, when you cleared this alarm.', lpa.notes(desk.info))
        fault = picks(100, 60, start=2000, generated=cleared + timedelta(hours=1))
        self.assertEqual(desk.review(cleared + 60 * DAY, master=fault)['master']['on']['lost'], 60)  # it can fire again

    def test_clearing_an_alarm_that_is_not_on_changes_nothing(self):
        desk = self.fired()
        before = desk.saved()
        info = desk.review(T0 + 31 * DAY, 'lucky', master=self.rows, lucky=picks(60, 9))
        self.assertEqual(desk.saved(), before)
        self.assertEqual((info['lucky']['nothing_to_clear'], info['lucky']['graded_picks']), (True, 60))
        self.assertIn('Lucky_Picks: you asked to clear this alarm, but it was not on, so its count carries on.',
                      lpa.notes(desk.info))

    def test_the_report_says_what_to_do(self):
        desk = self.fired()
        text = '\n'.join(lpa.lines(desk.info))
        self.assertIn('**Alarm on: Master. What to do is below.**', text)
        self.assertIn('> **LOST PICKS ALARM: Master**: 45 of 100 picks lost, where the ratings predicted 20.0. The alarm '
                      'fires at 31.', text)
        self.assertIn("> 1. Stop betting the master's picks, or halve your stakes.", text)
        self.assertIn("On the 90 picks that have both ratings, 45 lost: today's rating predicted 18.0, the earlier "
                      'goal-margin correction 22.5. Priced with the goals line stand-in: 12, with 12 lost and 2.4 '
                      'predicted.', text)
        self.assertIn('cagey_correction_live.domestic "D"', text)
        self.assertIn('totals_line_fallback false', text)
        self.assertIn('choose "master" under "Clear a lost-pick alarm"', text)
        self.assertIn('| Master | 100 | 45 | 20.0 | 31 lost | none until you clear it | **ALARM ON since 21 Jan 2027** |', text)
        self.assertIn('| Lucky_Picks | 60 of 100 | 9 | 12.0 | about 30 lost | at 100 picks, 40 to go | quiet at 50 picks: '
                      '9 lost, 10.0 predicted |', text)
        names = [line.split(' | ')[0][2:] for line in text.split('\n') if line.startswith('| ')][1:]
        self.assertEqual(names, [alarm.name for alarm in lpa.ALARMS])  # the same order everywhere
        self.assertIn('| Cagey list | 0 of 500 | 0 | 0.0 | about 146 lost | at 500 picks, 500 to go | quiet, no check yet |',
                      text)
        plain = ' '.join(lpa.steps('master', desk.info['alarms']['master']['on'], exact=False))
        self.assertNotRegex(plain, r'_config|"D"')

    def test_picks_already_on_the_earlier_correction_are_not_told_to_go_back(self):
        on = {'picks': 50, 'step_two': {'compared': 50, 'compared_lost': 20, 'today_predicted': 9.0,
                                        'earlier_predicted': 9.0, 'stand_in_picks': 0}}
        steps = ' '.join(lpa.steps('lucky', on))
        self.assertIn('nothing to go back to', steps)
        self.assertNotIn('"D"', steps)

    def test_totals_only(self):
        """The saved file, the figures and the text never name a match, a league or a line."""
        desk = self.fired()
        for shown in (json.dumps(desk.saved()), json.dumps(desk.info), '\n'.join(lpa.lines(desk.info))):
            self.assertNotRegex(shown, r'Home \d|Away \d|Serie A|Asian Handicap|fixture|\bf\d')


class EarlierRatings(unittest.TestCase):
    def test_from_the_archived_cagey_rows(self):
        domestic = pick(1, shadow_corrected_no_loss_probability=.74, cagey_correction='D_pow2')
        european = pick(2, cagey_correction='D', cagey_no_loss_probability=.81)
        found = lpa.earlier_ratings([domestic, european, pick(3, cagey_correction='D_pow2')])
        self.assertEqual(found, {lpa.offer_key(domestic): .74, lpa.offer_key(european): .81})


class InTheReview(unittest.TestCase):
    """price_edge_tracking.review, the reports and the command line."""

    def graded(self, **lists):
        import price_edge_tracking as pet
        frames = {k: pd.DataFrame(lists.get(k, [])) for k in ('master', 'lucky', 'cagey')}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / lpa.STATE
            path.parent.mkdir(parents=True)
            if 'state' in lists:
                path.write_text(lists['state'], encoding='utf-8')
            info = pet.lost_picks(root, [], frames, T0 + 30 * DAY)
            return info, path.read_text(encoding='utf-8') if path.exists() else None

    def test_the_review_saves_the_checks(self):
        info, saved = self.graded(master=picks(100, 45))
        self.assertTrue(info['alarms']['master']['on'])
        self.assertEqual(json.loads(saved)['master']['checks'][0]['lost'], 45)

    def test_an_error_is_shown_and_never_overwrites_the_saved_checks(self):
        info, saved = self.graded(master=picks(100, 45), state='{broken')
        self.assertIn('unavailable', info)
        self.assertEqual(saved, '{broken')
        self.assertIn('could not be worked out in this review', '\n'.join(lpa.lines(info)))

    def test_the_section_leads_the_weekly_report_above_the_other_alerts(self):
        import price_edge_tracking as pet
        with tempfile.TemporaryDirectory() as tmp, mock.patch('closing_odds.load_observations', return_value=([], [])):
            summary = pet.review(Path(tmp), [], [], T0 + DAY)
        text = pet.report(summary).split('\n')
        self.assertEqual(text[2], lpa.HEADING)
        for retired in ('CAGEY REVIEW', 'CAGEY TIER REVIEW'):
            self.assertNotIn(retired, '\n'.join(text))
        price = {'price_alarm': {'reviewed_at_utc': '2027-01-01T00:00:00+00:00', 'lists': {'value': {
            'name': 'Value list', 'picks': 300, 'weeks': 9, 'mean': -.02, 'next_check': 600, 'last_check': {
                'at': 300, 'picks': 300, 'weeks': 9, 'mean': -.02, 'standard_error': .001, 'fired': True}}}}}
        text = pet.report({**summary, **price})
        self.assertLess(text.index(lpa.HEADING), text.index('## Other alerts\n\n> **PRICE ALARM: Value list**'))

    def test_the_newest_weekly_file_opens_with_the_front_pages_blocks_once(self):
        import front_page as fp
        import trigger_table as tt
        desk = Desk(self)
        desk.review(T0 + 30 * DAY, cagey=picks(500, 200))      # the cagey alarm is on
        folder = desk.root / 'performance'
        (folder / 'weekly').mkdir()
        (folder / 'price_edge_v27').mkdir()
        (folder / 'price_edge_v27' / 'summary.json').write_text(json.dumps({lpa.KEY: desk.info}), encoding='utf-8')
        for name in ('full_report.md', 'weekly/2026-W51.md', 'weekly/2026-W52.md'):
            (folder / name).write_text('# Title\n\nintro\n\n## First\n\ntext\n', encoding='utf-8')
        tt.add_to_reports(desk.root)
        once = (folder / 'weekly/2026-W52.md').read_text(encoding='utf-8')
        tt.add_to_reports(desk.root)
        self.assertEqual((folder / 'weekly/2026-W52.md').read_text(encoding='utf-8'), once)
        self.assertEqual(re.findall('^## .*', once, re.M), [f'## {fp.TITLE}', tt.HEADING, '## First'])
        self.assertEqual(re.findall('^### .*', once, re.M), [f'### {h}' for h in fp.HEADINGS])
        self.assertNotIn(fp.TITLE, (folder / 'weekly/2026-W51.md').read_text(encoding='utf-8'))
        front, full = ((folder / name).read_text(encoding='utf-8') for name in ('README.md', 'full_report.md'))
        self.assertIn('Lost picks, master', full)
        # The steps in full are in the weekly file; the front page links it.
        steps = '\n'.join(f'> {i}. {step}' for i, step in enumerate(lpa.steps('cagey', desk.info['alarms']['cagey']['on']), 1))
        self.assertIn(steps, once)
        self.assertNotIn(steps, front)
        self.assertIn('- **Lost picks, cagey list: FIRING.** 200 of 500 picks lost', front)
        self.assertIn('The steps: [this week](weekly/2026-W52.md).', front)

    def test_the_clear_choice_reaches_the_review(self):
        import performance_tracking as pt
        for argv, passed in (([], None), (['--clear-lost-pick-alarm', 'none'], None),
                             (['--clear-lost-pick-alarm', 'lucky'], 'lucky')):
            with mock.patch.object(pt, 'review') as review, mock.patch('api_key_config.load_api_keys'):
                pt.main(['review', *argv])
            self.assertEqual(review.call_args.kwargs['clear_alarm'], passed)

    def test_the_workflow_offers_every_alarm_and_passes_the_choice_on(self):
        text = (REPO / '.github' / 'workflows' / 'forward-performance.yml').read_text(encoding='utf-8')
        self.assertIn(f"options: [{', '.join(lpa.CLEAR_CHOICES)}]", text)
        self.assertIn("CLEAR_ALARM: ${{ inputs.clear_lost_pick_alarm || 'none' }}", text)
        self.assertIn('--clear-lost-pick-alarm "$CLEAR_ALARM"', text)
        self.assertIn('Clear a lost-pick alarm', text)       # the words step 4 tells Paul to look for
        self.assertIn('name: Forward performance review', text)
        self.assertEqual(lpa.CLEAR_CHOICES, ('none', *lpa.BY_KEY))
        self.assertIn('"--clear-lost-pick-alarm", args.clear_lost_pick_alarm',
                      (REPO / 'publish_performance.py').read_text(encoding='utf-8'))

    def test_no_list_or_forecast_code_reads_the_alarms(self):
        """Report only: just the reporting modules import it."""
        readers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'lost_pick_alarms' in names:
                    readers.add(path.stem)
        self.assertEqual(readers, {'front_page', 'lost_pick_email', 'performance_report_layout', 'performance_tracking',
                                   'price_alarm', 'price_edge_tracking', 'publish_performance', 'trigger_table'})


class OnTheDashboard(unittest.TestCase):
    def book(self, info):
        import excel_book as xb
        import excel_fixtures as fx
        import performance_report_layout as layout
        with tempfile.TemporaryDirectory() as tmp:
            root = fx.post_release_root(Path(tmp) / 'out')
            path = root / 'performance' / 'price_edge_v27' / 'summary.json'
            path.write_text(json.dumps({**json.loads(path.read_text(encoding='utf-8')), lpa.KEY: info}), encoding='utf-8')
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                return xb, xb.read_workbook(layout.write(root, Path(tmp) / 'report.xlsx', {}))

    def test_the_two_lists_you_bet_are_at_the_top(self):
        import front_page as fp
        desk = Desk(self)
        desk.review(T0 + DAY, master=picks(30, 7))
        xb, book = self.book(desk.info)
        cells = book['cells']['Dashboard']
        self.assertEqual(cells['A5'], fp.LOST)
        self.assertEqual([cells[f'{c}6'] for c in 'ABCDFGH'], list(fp.LOST_COLUMNS))
        z = lpa.value(lpa.BY_KEY['master'], 7, 6.0, 30 * .16)
        self.assertEqual([cells[f'{c}7'] for c in 'ABCDFG'], ['Master', 30, 7, '6.0', f'{z:+.2f}', '2.40'])
        self.assertTrue(cells['H7'].startswith('at 100 picks, about '))
        self.assertEqual(cells['H8'], 'at 50 picks, too early to say when')           # Lucky_Picks has no pick at all here
        self.assertEqual(cells['A8'], 'Lucky_Picks')
        self.assertTrue(cells['A9'].startswith('Counting since 22 Dec 2026.'))
        self.assertNotIn('Cagey list', [cells.get(f'A{r}') for r in range(5, 12)])     # on the Reviews sheet
        self.assertIsNotNone(xb.named_value(book, 'master_graded'))

    def test_a_firing_alarm_brings_its_steps(self):
        desk = Desk(self)
        desk.review(T0 + 30 * DAY, lucky=picks(50, 30))
        xb, book = self.book(desk.info)
        cells = book['cells']['Dashboard']
        on = desk.info['alarms']['lucky']['on']
        self.assertEqual([cells[f'{c}8'] for c in 'ABCDFGH'], ['Lucky_Picks', 50, 30, '10.0', f"{on['value']:+.2f}", '2.50',
                                                              'none until you clear the alarm'])
        self.assertTrue(xb.named_value(book, 'firing').startswith(
            'Lost picks, Lucky_Picks: FIRING. 30 of 50 picks lost, where the ratings predicted 10.0.'))
        at = int(re.search(r'(\d+)$', book['names']['firing']).group(1))
        self.assertEqual([cells[f'A{r}'][:2] for r in range(at + 1, at + 5)], ['1.', '2.', '3.', '4.'])

    def test_an_unavailable_section_says_so(self):
        xb, book = self.book({'unavailable': 'ValueError: x'})
        self.assertIn('nothing is watching the lost picks', xb.named_value(book, 'lost_picks'))


if __name__ == '__main__':
    unittest.main()
