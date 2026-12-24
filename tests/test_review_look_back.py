"""The daily review's warnings (Paul, 24 Dec 2026; docs/plan.md Decisions, "Daily review warnings"): they look back to the
last review that could send an email, so nothing falls between two reviews and nothing is said twice, and a day without a
forecast run is said when matches the lists could have used kicked off that day.

Every club, run and date is invented: no test reads the latest live run."""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from unittest import mock

import pytest
import yaml

import line_history
import performance_tracking
import pipeline_health as ph

REPO = Path(__file__).resolve().parents[1]
UTC = timezone.utc
FRIDAY, SATURDAY, SUNDAY = (datetime(2027, 1, day, 7, 30, tzinfo=UTC) for day in (15, 16, 17))
THREE_PM = SATURDAY.replace(hour=15, minute=0)


@pytest.fixture
def root(tmp_path):
    (tmp_path / 'football_output_v2/performance').mkdir(parents=True)
    return tmp_path / 'football_output_v2'


def key(home, away, kickoff, league='Premier League'):
    return line_history.fixture_key(league, home, away, line_history.iso(kickoff))


def on_board(root, home, away, kickoff, seen=None, event=None, league='Premier League'):
    seen = seen or kickoff - timedelta(hours=2)
    path = line_history.snapshot_path(root / 'line_history', seen)
    rows = line_history.read_gzip_csv(path) if path.exists() else []
    rows.append({'fixture_key': key(home, away, kickoff, league), 'league_key': 'EPL', 'home_team': home, 'away_team': away,
                 'kickoff_utc': line_history.iso(kickoff), 'provider_event_id': event or f'{home}-{away}', 'market': '1X2',
                 'status': line_history.QUOTED, 'home': 2.0, 'draw': 3.4, 'away': 3.9,
                 'fetched_at_utc': line_history.iso(seen)})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(line_history.gzip_csv(rows, line_history.COLUMNS))


def forecast(root, *matches):
    with (root / 'performance/prediction_grades.csv').open('w', encoding='utf-8', newline='') as handle:
        csv.writer(handle).writerows([['fixture_key', 'home_team', 'away_team', 'kickoff_utc'],
                                      *[[key(h, a, k), h, a, k.isoformat()] for h, a, k in matches]])


def run_made(root, *times):
    for when in times:
        folder = root / 'performance/snapshots' / f'{when:%Y%m%d%H%M}'
        folder.mkdir(parents=True)
        (folder / 'metadata.json').write_text(json.dumps({'generated_at_utc': when.isoformat()}))


def used(root, *entries):
    path = root / 'odds_api_usage/usage_log.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(e) + '\n' for e in entries))


def spend(when, credits=42):
    return {'recorded_at_utc': when.isoformat(), 'credits_spent': credits, 'remaining_total': 14001}


def review(root, clock, sends_email=True):
    """One review's warnings about something that happened, as write_report records them."""
    data = {'odds_backup': ph.odds_backup(root, clock), 'missed_matches': ph.missed_matches(root, clock),
            'days_without_run': ph.days_without_run(root, clock)}
    if sends_email:
        ph.record_email(root, clock, data)
    return ph.alerts(data)


# --- the look-back ---------------------------------------------------------------------------------------------------

def test_reviews_47_hours_apart_say_everything_once(root):
    """The longest gap of December 2026. A match without a forecast and a spend early in it are both older than the fixed
    36 and 24 hours by the second review."""
    run_made(root, FRIDAY, SATURDAY, SUNDAY)
    forecast(root, ('Eastham', 'Westbury', THREE_PM))
    assert review(root, FRIDAY) == []
    used(root, spend(FRIDAY + timedelta(hours=1)))
    on_board(root, 'Northtown', 'Southport', FRIDAY + timedelta(hours=5))
    second = FRIDAY + timedelta(hours=47)
    said = review(root, second)
    assert [s.split(':')[0] for s in said] == [ph.BACKUP_USED, ph.MISSED]
    assert '42 spent since 15 Jan 04:30 UTC' in said[0]
    assert review(root, second + timedelta(minutes=30)) == []  # another review the same morning


def test_the_forecast_runs_own_review_does_not_move_the_look_back(root):
    """It writes the same reports, but its run does not email these warnings."""
    run_made(root, FRIDAY, SATURDAY, SUNDAY)
    review(root, FRIDAY)
    before = (root / ph.EMAILS).read_bytes()
    used(root, spend(FRIDAY + timedelta(hours=5)))
    assert review(root, FRIDAY + timedelta(hours=5, minutes=5), sends_email=False)
    assert (root / ph.EMAILS).read_bytes() == before
    assert review(root, FRIDAY + timedelta(hours=30))


def test_a_record_that_landed_after_the_review_is_said_by_the_next(root):
    """The run ended at 07:20, but its record reached main only after the 07:30 review had started."""
    run_made(root, FRIDAY, SATURDAY)
    assert review(root, FRIDAY) == []
    used(root, spend(FRIDAY - timedelta(minutes=10)))
    assert len(review(root, SATURDAY)) == 1
    assert review(root, SATURDAY + timedelta(hours=1)) == []


def test_a_spend_already_told_stays_in_the_report_for_a_day(root):
    run_made(root, FRIDAY, SATURDAY, SUNDAY)
    used(root, spend(FRIDAY - timedelta(hours=1)))
    assert review(root, FRIDAY)
    later = ph.odds_backup(root, FRIDAY + timedelta(hours=6))
    assert (later['status'], later['spent'], later['alert']) == (ph.BACKUP_USED, 42, False)
    used(root, spend(FRIDAY - timedelta(hours=1)), spend(FRIDAY + timedelta(hours=2), 7))
    again = ph.odds_backup(root, FRIDAY + timedelta(hours=6))
    assert (again['spent'], again['alert']) == (49, True)  # a new spend is news
    assert review(root, SATURDAY)
    assert ph.odds_backup(root, SUNDAY)['status'] == 'OK'


def test_low_credits_are_said_by_every_review(root):
    """A state, not something that happened: as before, until it is put right."""
    used(root, {'recorded_at_utc': FRIDAY.isoformat(), 'credits_spent': 0, 'remaining_total': 12})
    run_made(root, FRIDAY, SATURDAY)
    assert [review(root, SATURDAY + timedelta(hours=h))[0].split(':')[0] for h in (0, 1)] == [ph.BACKUP_LOW] * 2


@pytest.mark.parametrize('stored', [None, '{}', '{"reviewed_at_utc": "2027-02-01T00:00:00+00:00", "told": ["x"]}'])
def test_without_a_usable_record_it_looks_back_48_hours(root, stored):
    if stored:
        (root / ph.EMAILS).write_text(stored)
    assert ph.last_email(root, SUNDAY) == (SUNDAY - timedelta(hours=48), set())


# --- a day without a forecast run ------------------------------------------------------------------------------------

def test_a_day_without_a_run_is_said_once_with_its_matches(root):
    run_made(root, FRIDAY, SUNDAY)
    clubs = [(f'Club {n}', f'Visitors {n}', THREE_PM + timedelta(minutes=n)) for n in range(7)]
    for match in clubs:
        on_board(root, *match, seen=THREE_PM - timedelta(hours=1))
    forecast(root, *clubs)
    assert review(root, SATURDAY.replace(hour=23)) == []  # the day is not over
    said = review(root, SUNDAY)
    assert len(said) == 1
    assert said[0].startswith(f'{ph.NO_RUN}: No forecast run on 16 Jan 2027, when 7 matches the lists could have used '
                              'kicked off: Club 0 v Visitors 0 (Premier League, 15:00 UTC); ')
    assert said[0].endswith('Club 4 v Visitors 4 (Premier League, 15:04 UTC); and 2 more.')
    assert review(root, SUNDAY + timedelta(days=1)) == []
    listed = ph.days_without_run(root, SUNDAY + timedelta(days=1))
    assert (listed['status'], listed['days']) == (ph.NO_RUN, [{'day': '2027-01-16', 'matches': 7}])  # the report keeps it


def test_a_day_without_a_run_and_without_matches_is_silent(root):
    """15 December 2026 was such a day."""
    run_made(root, FRIDAY, SUNDAY)
    on_board(root, 'Northtown', 'Southport', SUNDAY.replace(hour=16))
    forecast(root, ('Northtown', 'Southport', SUNDAY.replace(hour=16)))
    got = ph.days_without_run(root, SUNDAY)
    assert (got['status'], got['alert'], got['days']) == ('OK', False, [])
    assert review(root, SUNDAY) == []


def test_a_match_in_a_league_kept_out_of_the_lists_does_not_count(root):
    import league_shortlists
    run_made(root, FRIDAY, SUNDAY)
    on_board(root, 'Northtown', 'Southport', THREE_PM, league='Championship')
    forecast(root)
    assert ph.days_without_run(root, SUNDAY)['alert']
    with mock.patch.object(league_shortlists, 'configured', return_value=['Championship']):
        assert not ph.days_without_run(root, SUNDAY)['alert']


def test_matches_known_only_from_an_earlier_run_count(root):
    """All of GitHub's runs failed that day, so the board was never recorded either."""
    run_made(root, FRIDAY, SUNDAY)
    forecast(root, ('Northtown', 'Southport', THREE_PM), ('Eastham', 'Westbury', THREE_PM))
    on_board(root, 'Eastham', 'Westbury', THREE_PM + timedelta(days=30), seen=FRIDAY)  # moved before the day
    got = ph.days_without_run(root, SUNDAY)
    assert got['days'] == [{'day': '2027-01-16', 'matches': 1}]
    assert 'Northtown v Southport' in got['message']


def test_a_match_forecast_under_two_spellings_counts_once(root):
    run_made(root, FRIDAY, SUNDAY)
    (root / 'performance/prediction_grades.csv').write_text(
        'fixture_key,home_team,away_team,kickoff_utc,status\n'
        + ''.join(f'{key(home, "Brest", THREE_PM)},{home},Brest,{THREE_PM.isoformat()},{status}\n' for home, status in
                  (('FC Lorient', 'DUPLICATE_RESULT_IDENTITY'), ('Lorient Club', 'GRADED'))))
    assert ph.days_without_run(root, SUNDAY)['days'] == [{'day': '2027-01-16', 'matches': 1}]


def test_a_run_that_found_no_match_is_a_run(root):
    run_made(root, FRIDAY, SUNDAY)
    on_board(root, 'Northtown', 'Southport', THREE_PM)
    record = {'recorded_at_utc': SATURDAY.isoformat(), 'workflow': 'scheduled-forecasts', 'outcome': 'NO_FIXTURES'}
    used(root, {**record, 'workflow': 'line-history'}, {**record, 'outcome': 'CREDITS_EXHAUSTED'})
    assert ph.days_without_run(root, SUNDAY)['days']
    used(root, record)
    assert not ph.days_without_run(root, SUNDAY)['days']


def test_no_day_before_the_first_run_and_none_without_any(root):
    on_board(root, 'Northtown', 'Southport', THREE_PM)
    assert ph.days_without_run(root, SUNDAY)['status'] == 'NOT_COMPUTED'
    run_made(root, SUNDAY)
    assert ph.days_without_run(root, SUNDAY)['days'] == []


# --- only the run that emails moves the look-back --------------------------------------------------------------------

def test_only_the_forward_workflow_says_it_sends_the_email():
    folder = REPO / '.github/workflows'
    assert [p.name for p in sorted(folder.glob('*.yml')) if '--sends-email' in p.read_text(encoding='utf-8')] == \
        ['forward-performance.yml']
    assert '--sends-email' not in (REPO / 'publish_scheduled_forecasts.py').read_text(encoding='utf-8')
    for argv, passed in (([], False), (['--sends-email'], True)):
        with mock.patch.object(performance_tracking, 'review') as called, mock.patch('api_key_config.load_api_keys'):
            performance_tracking.main(['review', *argv])
        assert called.call_args.kwargs['sends_email'] is passed


def test_the_email_reads_this_runs_own_review():
    """A forecast run's review may land on main before the step reads it, and looks back only to this one."""
    flow = yaml.safe_load((REPO / '.github/workflows/forward-performance.yml').read_text(encoding='utf-8'))
    step = next(s for s in flow['jobs']['evaluate']['steps'] if s.get('name') == 'Fail the run on a pipeline health alert')
    assert step['env']['REVIEW_COMMIT'] == '${{ steps.publish.outputs.review_commit }}'
    assert '"${REVIEW_COMMIT:-FETCH_HEAD}:football_output_v2/performance/pipeline_health.json"' in step['run']
    assert 'if' not in step  # never after a failed publish: then the look-back did not move either


def test_the_publisher_passes_it_on():
    out = subprocess.run([sys.executable, str(REPO / 'publish_performance.py'), '--help'], capture_output=True, text=True)
    assert '--sends-email' in out.stdout
    assert '*(["--sends-email"] if args.sends_email else [])' in (REPO / 'publish_performance.py').read_text(encoding='utf-8')
