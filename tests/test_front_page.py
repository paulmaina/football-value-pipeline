"""The front page for the two lists Paul bets (front_page.py; Paul, 23 Dec 2026; report only): four blocks on one screen, from
what the review saved, totals only, and nothing private. Every bet here is invented."""
from __future__ import annotations

import ast
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import front_page as fp
import lost_pick_alarms as lpa
import lucky_multibet as lm
import schedule
import trigger_table as tt

REPO = Path(__file__).resolve().parents[1]
CLOCK = datetime(2027, 1, 20, 7, 30, tzinfo=timezone.utc)
TEAMS = ('Rovers', 'Wanderers')
# The four statuses a leg can settle at, at odds 1.40, with what one unit on it returns.
BACK = {'WON': 1.4, 'HALF_WON': 1.2, 'REFUNDED': 1.0, 'HALF_LOST': .5, 'LOST': 0.0}


def alarm(name: str, counted: int, lost: int, need: int, **more) -> dict:
    key = 'master' if name == 'Master' else 'lucky'
    predicted = .18 * counted
    return {'name': name, 'count_from_utc': lpa.START.isoformat(), 'graded_picks': counted, 'counted': counted, 'lost': lost,
            'predicted_lost': predicted, 'value': lpa.value(lpa.BY_KEY[key], lost, predicted, .148 * counted or 1),
            'line': lpa.BY_KEY[key].line, 'recent_picks': 150, 'next_check': need, 'next_check_picks': need, 'fires_at': 29,
            'last_check': None, 'on': None, 'why': 'the alarms began', 'without_a_rating': 0, 'nothing_to_clear': False, **more}


def leg(status: str, n: int, bet: int, legs: int = 3, start: str = '2027-01-02T08:00:00+00:00') -> dict:
    kickoff = datetime.fromisoformat(start) + timedelta(hours=6 + n)
    return {'lucky_set_start_utc': start, 'lucky_bet': bet, 'lucky_bet_legs': legs, 'lucky_set_picks': 9,
            'snapshot_generated_utc': start, 'kickoff_utc': kickoff.isoformat(), 'league': 'Serie A', 'home_team': TEAMS[0],
            'away_team': TEAMS[1], 'market': 'Asian Handicap Home +0.25', 'offered_decimal_odds': 1.4, 'result_status': status,
            'unit_profit': BACK[status] - 1 if status in BACK else None}


def bets(*trebles, clock=CLOCK) -> list:
    return lm.bets([leg(status, n, number, len(statuses)) for number, statuses in enumerate(trebles, start=1)
                    for n, status in enumerate(statuses)], clock)


class FrontPageCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'football_output_v2'
        (self.root / 'performance' / 'price_edge_v27').mkdir(parents=True)
        (self.root / 'performance' / 'weekly').mkdir()
        (self.root / 'performance' / 'weekly' / '2027-W03.md').write_text('# Week\n\n## First\n', encoding='utf-8')
        self.edge = {'reviewed_at_utc': CLOCK.isoformat(), 'live_master_list': 'previous',
                     lpa.KEY: {'reviewed_at_utc': CLOCK.isoformat(), 'alarms': {
                         'master': alarm('Master', 88, 19, 100), 'lucky': alarm('Lucky_Picks', 41, 6, 50)}},
                     lm.KEY: {'bets': bets(['WON'] * 3, ['WON', 'LOST', 'WON'])}}
        self.health = {'reviewed_at_utc': CLOCK.isoformat()}
        self.plan([])  # never the repository's own dates: they change with every "mark done"
        patcher = mock.patch.object(schedule, 'FILE', self.root.parent / 'schedule.json')
        patcher.start()
        self.addCleanup(patcher.stop)

    def plan(self, entries: list) -> None:
        (self.root.parent / 'schedule.json').write_text(json.dumps({'entries': entries}), encoding='utf-8')

    def save(self) -> None:
        for path, data in (('price_edge_v27/summary.json', self.edge), ('pipeline_health.json', self.health)):
            (self.root / 'performance' / path).write_text(json.dumps(data, sort_keys=True), encoding='utf-8')

    def page(self) -> str:
        self.save()
        fp.write(self.root)
        return (self.root / 'performance' / 'README.md').read_text(encoding='utf-8')

    def block(self, heading: str) -> list:
        text = self.page().split(f'## {heading}\n', 1)[1].split('\n## ', 1)[0]
        return [line for line in text.split('\n') if line]


class ThePage(FrontPageCase):
    def test_the_four_blocks_in_order_on_one_screen(self):
        page = self.page()
        self.assertEqual([line[3:] for line in page.split('\n') if line.startswith('## ')], list(fp.HEADINGS))
        self.assertLess(len(page.split('\n')), 45)
        self.assertIn('Updated Wed 20 Jan 2027 10:30 EAT.', page)
        for target in ('full_report.md', 'weekly/2027-W03.md', 'full_report.md#every-trigger-and-review'):
            self.assertIn(f']({target})', page)

    def test_lost_against_predicted_has_one_row_for_each_list(self):
        head, _, master, lucky, note = self.block(fp.LOST)
        self.assertEqual(head, '| List | Graded picks | Lost | Predicted lost | Alarm value | Fires above | Next check |')
        z = lpa.value(lpa.BY_KEY['master'], 19, .18 * 88, .148 * 88)
        self.assertTrue(master.startswith(f'| Master | 88 | 19 | 15.8 | {z:+.2f} | 2.40 | at 100 picks, about 24 Jan 2027'), master)
        self.assertTrue(lucky.startswith('| Lucky_Picks | 41 | 6 | 7.4 | -0.54 | 2.50 | at 50 picks, about 26 Jan'), lucky)
        self.assertTrue(note.startswith('Counting since 22 Dec 2026. A lost pick ended below zero'))

    def test_a_cleared_alarm_says_when_its_own_count_began(self):
        found = self.edge[lpa.KEY]['alarms']
        found['lucky'].update(count_from_utc='2027-01-15T07:30:00+00:00', why='you cleared this alarm')
        block = self.block(fp.LOST)
        self.assertTrue(block[4].startswith('Counting since 22 Dec 2026 (the master) and 15 Jan 2027 (Lucky_Picks).'), block[4])
        self.assertEqual(block[5], '- Lucky_Picks: counting again since 15 Jan 2027, when you cleared this alarm.')

    def test_the_trebles_beside_past_seasons(self):
        head, _, row, note = self.block(fp.TREBLES)
        self.assertEqual(head, '| Settled | Won | Lost | Units | Lost per 100 | Past seasons, lost per 100 |')
        self.assertEqual(row, f'| 2 | 1 | 1 | {1.4 ** 3 - 2:+.2f} | 50 | 40 to 41 |')
        self.assertTrue(note.startswith('Since 2 Jan 2027, 1 unit per bet at the listed prices'))

    def test_nothing_settled_and_no_date_are_said_plainly(self):
        del self.edge[lm.KEY], self.edge[lpa.KEY]
        done = self.root.parent / 'evaluation' / 'january_ladder_check' / 'results.json'  # the one date known in advance is past
        done.parent.mkdir(parents=True)
        done.write_text(json.dumps({'run_at_utc': '2027-01-19T09:00:00+00:00'}), encoding='utf-8')
        self.assertEqual(self.block(fp.TREBLES)[2], '| 0 | 0 | 0 | — | — | 40 to 41 |')
        self.assertEqual(self.block(fp.LOST), ['No figures in this review.'])
        self.assertEqual(self.block(fp.DUE), ['No date yet: too early to say.'])

    def test_the_next_three_dates_soonest_first(self):
        self.edge['price_alarm'] = {'lists': {
            key: {'name': name, 'count_from_utc': '2026-08-01T00:00:00+00:00', 'picks': n, 'weeks': 9, 'mean': 0.0,
                  'next_check': 600, 'last_check': None, 'recent_picks': 200}
            for key, name, n in (('value', 'Value list', 590), ('cagey', 'Cagey list', 300))}}
        block = self.block(fp.DUE)
        self.assertEqual([line.split(' | ')[2].split(' (')[0] for line in block[2:]],
                         ['Prices taken, value list: next check', 'Lost picks, master: next check',
                          'Lost picks, Lucky_Picks: next check'])
        self.assertEqual(block[:3:2], [
            '| When (Nairobi time) | Kind | What | What you do | Status |',
            '| about 21 Jan 2027 | Look out for | Prices taken, value list: next check (590 of 600 picks with a closing price) | '
            'Nothing: the reports judge it. If it fires: check how old the quotes are and how long before kickoff you bet; '
            'nothing to switch. | This week |'])

    def test_due_next_is_the_schedules_own_first_rows(self):
        """Paul, 25 Dec 2026: the same list as the workbook's Schedule tab. A date that has passed with nothing to do is still
        on the tab for its week, and never "next"."""
        entry = lambda day, kind, what, **more: {'date': day, 'kind': kind, 'what': what, 'do': 'Read it.', **more}
        self.plan([entry('2027-01-10', 'Do', 'Late'), entry('2027-01-19', 'Look out for', 'Passed'),
                   entry('2027-01-20', 'Look out for', 'Now', time='07:00'), entry('2027-01-21', 'Do', 'Finished', done='2027-01-19')])
        block = self.block(fp.DUE)
        self.assertEqual(block[2:4], ['| 10 Jan 2027 | Do | Late | Read it. | Overdue |',
                                      '| 20 Jan 2027, 07:00 | Look out for | Now | Read it. | Today |'])
        self.assertIn('Lost picks, master: next check', block[4])
        tab = schedule.figures(self.root)['rows']
        self.assertEqual([r['What'] for r in tab][:3], ['Late', 'Passed', 'Now'])
        rows = ['| ' + ' | '.join(r[c] for c in schedule.COLUMNS) + ' |' for r in tab if r['What'] != 'Passed']
        self.assertEqual(block[2:], rows[:3])

    def test_a_schedule_that_cannot_be_read_is_said_and_the_rest_stays(self):
        (self.root.parent / 'schedule.json').write_text('{"entries": [{}]}', encoding='utf-8')
        block = self.block(fp.DUE)
        self.assertTrue(block[0].startswith("**schedule.json can't be read, so its dates are missing: entry 1: needs"), block[0])
        self.assertIn('Lost picks, master: next check', '\n'.join(block))
        self.assertTrue(self.block(fp.LOST)[2].startswith('| Master | 88 |'))


class WhatFires(FrontPageCase):
    def fire(self) -> dict:
        on = {'at': 100, 'picks': 100, 'lost': 33, 'predicted_lost': 18.2, 'fires_at': 29, 'value': 3.61, 'line': 2.4,
              'fired': True, 'judged_at_utc': CLOCK.isoformat(), 'count_from_utc': lpa.START.isoformat(), 'step_two': {}}
        self.edge[lpa.KEY]['alarms']['master'].update(on=on, last_check=on, graded_picks=104, counted=4, lost=1, next_check=200)
        return on

    def test_nothing(self):
        found = self.block(fp.FIRING)
        self.assertEqual(found[0], 'Nothing.')

    def test_an_alarm_that_is_on_shows_the_check_that_fired_and_what_to_do(self):
        on = self.fire()
        self.assertEqual(self.block(fp.LOST)[2],
                         '| Master | 100 | 33 | 18.2 | **+3.61** | 2.40 | none until you clear the alarm |')
        first = self.block(fp.FIRING)[0]
        self.assertTrue(first.startswith('- **Lost picks, master: FIRING.** 33 of 100 picks lost, where the ratings predicted 18.2.'))
        self.assertIn('**What to do:** stop betting or halve your stakes, then follow the steps at the top of the weekly '
                      'report. The steps: [this week](weekly/2027-W03.md).', first)
        self.assertNotIn('Lost picks, master', '\n'.join(self.block(fp.DUE)))
        self.assertLess(len(self.page().split('\n')), 45)      # still one screen: the four steps are in the weekly file
        week = '\n'.join(fp.weekly_lines(self.root))
        for i, step in enumerate(lpa.steps('master', on), start=1):
            self.assertIn(f'> {i}. {step}', week)
        self.assertNotIn('[this week]', week)

    def test_any_other_trigger_names_what_to_switch(self):
        self.health['missed_matches'] = {'missed': [{}], 'message': '1 of 9 matches had no forecast.'}
        self.assertEqual(self.block(fp.FIRING)[0],
                         '- **Matches without a forecast: FIRING.** 1 of 9 matches had no forecast. **What to do:** add the '
                         'missing team name or check the forecast runs (odds_provider_team_aliases.json).')

    def test_what_nothing_is_watching_is_named(self):
        del self.edge[lpa.KEY]['alarms']['lucky']
        line = self.block(fp.FIRING)[1]
        self.assertTrue(line.startswith('**Not worked out in this review, so nothing is watching: Lost picks, Lucky_Picks, '))

    def test_alarms_that_could_not_be_worked_out(self):
        self.edge[lpa.KEY] = {'unavailable': 'ValueError: a|b'}
        self.assertIn('nothing is watching the lost picks until this is fixed: ValueError: a|b', self.block(fp.LOST)[0])

    def test_figures_from_an_earlier_review_are_never_shown_as_todays(self):
        self.edge['reviewed_at_utc'] = (CLOCK - timedelta(days=1)).isoformat()
        self.assertIn('**The figures below are from the review of Tue 19 Jan 2027 10:30 EAT: this review could not work them '
                      'out.**', self.page())
        self.edge['reviewed_at_utc'] = CLOCK.isoformat()
        self.assertNotIn('The figures below are from', self.page())

    def test_a_page_that_failed_says_so(self):
        fp.write_unavailable(self.root, CLOCK, KeyError('x'))
        text = (self.root / 'performance' / 'README.md').read_text(encoding='utf-8')
        self.assertIn(f"{fp.UNAVAILABLE} (Wed 20 Jan 2027 10:30 EAT): KeyError: 'x'.", text)
        self.assertIn('](full_report.md)', text)


class TheTrebles(unittest.TestCase):
    def test_lost_means_less_than_the_stake_came_back(self):
        """As the past seasons' figure counts it: a half-lost leg loses the bet only when the other two do not make up for it,
        and a bet that is all refunds is neither won nor lost."""
        found = bets(['WON'] * 3, ['REFUNDED'] * 3, ['WON', 'WON', 'HALF_LOST'], ['LOST', 'WON', 'WON'], ['WON', ''])
        t = fp.treble_totals(found)
        self.assertEqual((t['settled'], t['won'], t['lost'], t['even'], t['waiting']), (4, 1, 2, 1, 1))
        self.assertAlmostEqual(t['units'], (1.4 ** 3 - 1) + 0 + (1.4 * 1.4 * .5 - 1) - 1)
        self.assertIn('1 came back at the stake', fp.treble_note(t))
        self.assertIn('1 waiting for results', fp.treble_note(t))
        ahead = [{**leg('WON', 0, 1), 'offered_decimal_odds': 1.6}, {**leg('WON', 1, 1), 'offered_decimal_odds': 1.6},
                 leg('HALF_LOST', 2, 1)]
        self.assertEqual(fp.treble_totals(lm.bets(ahead, CLOCK))['won'], 1)     # 1.6 x 1.6 x 0.5 = 1.28

    def test_a_bet_that_never_settles_is_not_counted(self):
        replaced = [{**leg('WON', n, 1), 'lucky_set_replaced': 'True'} for n in range(3)]
        self.assertEqual(fp.treble_totals(lm.bets(replaced, CLOCK))['settled'], 0)

    def test_the_past_season_figure_is_the_live_rules_own(self):
        """The study's bets under today's Lucky rule: no price-drift skip, no fill below 0.75, no drift check, today's draw."""
        found = json.loads((REPO / 'evaluation' / 'pipeline_tightening' / 'results_e.json').read_text(encoding='utf-8'))
        for key in fp.PAST_KEY:
            found = found[key]
        lost = sorted(round(found[phase]['bet_lost']['value']) for phase in ('development', 'validation'))
        self.assertEqual(tuple(lost), fp.PAST_LOST)
        live = json.loads((REPO / 'lucky_picks_config.json').read_text(encoding='utf-8'))
        master = json.loads((REPO / 'master_shortlist_config.json').read_text(encoding='utf-8'))
        self.assertEqual((live['live'], master['price_drift']['max_points_against'], master['fill_floor']['min_market_no_loss']),
                         ('lucky-picks-v13', None, .75), 'the live rule changed: PAST_LOST and PAST_KEY need its own figure')


class TheJanuaryLadderCheck(FrontPageCase):
    """Paul, 24 Dec 2026: a check he runs himself, listed with its one command."""
    COMMAND = 'python scripts/january_ladder_check.py'

    def test_due_next_shows_the_day_the_command_and_the_count(self):
        self.edge['january_ladder_check'] = {'matches': 73}
        row = next(line for line in self.block(fp.DUE) if 'ladder' in line)
        self.assertTrue(row.startswith(f'| from 29 Jan 2027 | Do | Handicap ladder, January check (73 of 100 matches) | Run {self.COMMAND} '
                                       'once; whatever it shows, nothing changes.'), row)
        self.assertTrue(row.endswith('| Coming |'), row)

    def test_on_the_day_it_moves_to_the_block_above(self):
        self.edge.update(january_ladder_check={'matches': 131}, reviewed_at_utc='2027-01-29T07:30:00+00:00')
        self.assertEqual(self.block(fp.FIRING)[0], f'- **Handicap ladder, January check: DUE.** 131 matches (100 needed). **What to '
                                                   f'do:** run {self.COMMAND} once; whatever it shows, nothing changes.')
        self.assertFalse([line for line in self.block(fp.DUE) if 'ladder' in line])


class NothingPrivateAndTotalsOnly(FrontPageCase):
    def test_no_match_league_or_line_is_named(self):
        self.save()
        for text in ('\n'.join(fp.lines(self.root)), '\n'.join(fp.weekly_lines(self.root))):
            for name in (*TEAMS, 'Serie A', 'Asian Handicap', '+0.25'):
                self.assertNotIn(name, text)

    def test_placed_bets_change_nothing(self):
        before = self.page()
        folder = self.root / '.football_bets'
        folder.mkdir()
        for name in ('placed_trebles.json', 'graded_trebles.json', 'placed_bets.json', 'graded_bets.csv'):
            (folder / name).write_text('[{"stake": 987654, "odds": 1.9}]', encoding='utf-8')
        self.assertEqual(self.page(), before)

    def test_it_never_imports_what_reads_them(self):
        for name in ('front_page.py', 'schedule.py', 'trigger_table.py'):
            tree = ast.parse((REPO / name).read_text(encoding='utf-8'))
            names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {
                n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
            self.assertFalse(names & {'bet_ledger', 'treble_ledger'}, name)

    def test_only_reporting_code_reads_it(self):
        readers = set()
        for path in REPO.glob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom) else [])
                if 'front_page' in names:
                    readers.add(path.stem)
        self.assertEqual(readers, {'performance_report_layout', 'performance_tracking', 'pipeline_health', 'trigger_table',
                                   'workflow_checks'})


class TheRecount(FrontPageCase):
    """workflow_checks.front_page_check counts the lists again from the graded files."""

    def setUp(self):
        super().setUp()
        rows = ['snapshot_generated_utc,unit_profit', '2026-12-21T12:00:00+00:00,-1.0']      # before the count began
        rows += [f"2026-12-23T12:00:00+00:00,{-1.0 if i < 19 else .4}" for i in range(88)] + ['2026-12-23T12:00:00+00:00,']
        self.path = self.root / 'performance' / 'price_edge_v27' / 'master_shortlist_picks.csv'
        self.path.write_text('\n'.join(rows) + '\n', encoding='utf-8')
        (self.root / 'performance' / fp.REPORT).write_text('# Full\n\n## First\n', encoding='utf-8')
        self.rows = rows

    def check(self):
        from workflow_checks import front_page_check
        self.page()
        return front_page_check(self.root)

    def test_it_agrees(self):
        self.assertEqual(self.check(), [])

    def test_a_different_number_of_lost_picks_is_refused(self):
        self.path.write_text('\n'.join([*self.rows, '2026-12-23T12:00:00+00:00,-1.0']) + '\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Master lost picks differ'):
            self.check()

    def test_a_schedule_that_cannot_be_read_is_a_warning(self):
        (self.root.parent / 'schedule.json').write_text('{', encoding='utf-8')
        warning, = self.check()
        self.assertTrue(warning.startswith("schedule.json can't be read"), warning)

    def test_a_bet_whose_legs_say_otherwise_is_refused(self):
        self.edge[lm.KEY]['bets'][0]['picks'][0]['result_status'] = 'LOST'
        with self.assertRaisesRegex(ValueError, 'Lucky bets differ from their legs'):
            self.check()


if __name__ == '__main__':
    unittest.main()
