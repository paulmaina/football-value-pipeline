"""The faults the season rehearsal found (evaluation/season_rehearsal/report.md), one test each.

Every test says what should happen. A fault not fixed yet is marked as an expected failure. `strict` makes the suite fail
when a fix lands and its mark is still here: the fix removes the mark in the same pull request. Every club, price, result
and date is invented; nothing reads a real run, a holdout or the network.
"""
from datetime import datetime, timedelta, timezone
import json

import pandas as pd
import pytest

import performance_tracking as pt
import price_edge_tracking as pet

UTC = timezone.utc


def fault(number, what):
    # Only these errors are the faults themselves; anything else (a missing file, a renamed function) is a broken test.
    return pytest.mark.xfail(strict=True, raises=(AssertionError, ValueError, RuntimeError),
                             reason=f'season rehearsal, fault {number}: {what}')


def pick(kickoff, made, home='Northtown', away='Southport', league='Premier League', **extra):
    """A graded list's row: Asian Handicap Home +0.5 at 1.40."""
    return {'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff,
            'market': 'Asian Handicap Home +0.50', 'handicap_side': 'home', 'handicap_line': 0.5,
            'offered_decimal_odds': 1.40, 'fair_odds': 1.30, 'bookmaker': 'Pinnacle', 'per_stake_cost': 0,
            'snapshot_generated_utc': made, 'snapshot_captured_utc': made, 'snapshot_commit': 'a' * 40,
            'ranking_no_loss_probability': .77, **extra}


def result(kickoff, home='Northtown', away='Southport', goals=(1, 0), code='PL', number=1):
    return {'match_id': number, 'league_code': code, 'kickoff_utc': kickoff, 'home_team': home, 'away_team': away,
            'home_short_name': home, 'away_short_name': away, 'home_goals': goals[0], 'away_goals': goals[1],
            'source': 'football-data.org/v4', 'source_status': 'FINISHED', 'source_duration': 'REGULAR'}


def settled(rows, results, clock):
    graded = pet.grade(rows, [], results, clock)
    return graded.loc[graded.unit_profit.notna()]


def test_a_pick_made_after_the_match_started_is_not_graded():
    """Brought forward three hours; the run still listed the old kickoff and priced it after the real one."""
    row = pick('2027-01-16T17:30:00+00:00', '2027-01-16T15:00:00+00:00')
    played = result('2027-01-16T14:30:00+00:00')
    assert pt.graded_match(row, [played]) == (None, pt.LATE_FORECAST)  # the forecast report already refuses it
    assert len(settled([row], [played], datetime(2027, 1, 17, tzinfo=UTC))) == 0


def test_a_match_moved_to_the_next_day_counts_once():
    """Friday's run listed Saturday; Saturday's run listed Sunday, when it was played."""
    rows = [pick('2027-01-16T15:00:00+00:00', '2027-01-15T06:00:00+00:00'),
            pick('2027-01-17T15:00:00+00:00', '2027-01-16T06:00:00+00:00', snapshot_commit='b' * 40)]
    graded = settled(pet.latest_per_fixture(rows), [result('2027-01-17T15:00:00+00:00', goals=(0, 1))],
                     datetime(2027, 1, 18, tzinfo=UTC))
    assert len(graded) == 1


def test_an_abandoned_turkish_match_is_not_graded_on_its_awarded_score():
    """The Turkish results file lists an abandoned match with its awarded score, as if played: only the half-time score
    and the statistics are blank. Pinnacle gives the stake back."""
    from turkey_results import parse_results
    content = ('Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HTHG,HTAG,HTR,HS,AS\n'
               'T1,16/01/2027,17:00,Northtown,Southport,2,1,H,1,0,H,14,9\n'
               'T1,17/01/2027,16:00,Eastham,Westbury,3,0,H,,,,,\n').encode()
    records = parse_results(content, 2026, datetime(2027, 1, 19, tzinfo=UTC))
    assert [r['home_team'] for r in records] == ['Northtown']


def ucl_match(number, kickoff, status, home='Alpha FC', away='Beta FC', score=None):
    return {'id': number, 'utcDate': kickoff, 'status': status, 'homeTeam': {'name': home}, 'awayTeam': {'name': away},
            'season': {'startDate': '2026-09-08'},
            'score': score or {'duration': 'REGULAR', 'fullTime': {'home': None, 'away': None}}}


def ucl_payload(*matches):
    return {'competition': {'code': 'CL'}, 'matches': list(matches), 'resultSet': {'count': len(matches)}}


FINISHED = {'duration': 'REGULAR', 'fullTime': {'home': 2, 'away': 1}}


@pytest.mark.parametrize('status', ['EXTRA_TIME', 'PENALTY_SHOOTOUT'])
def test_the_ucl_refresh_accepts_a_match_in_extra_time(status):
    """football-data.org's live status while a knockout match is past 90 minutes."""
    from ucl_training import inspect_payload
    payload = ucl_payload(ucl_match(1, '2027-03-09T20:00:00Z', 'FINISHED', score=FINISHED),
                          ucl_match(2, '2027-03-16T20:00:00Z', status, 'Beta FC', 'Alpha FC'))
    assert inspect_payload(payload, 2026, datetime(2027, 3, 16, 22, 5, tzinfo=UTC))['completed_matches'] == 1


def test_the_ucl_refresh_accepts_a_corrected_kickoff(tmp_path):
    """The provider corrects a finished match's kickoff by a few minutes; the season's later results must still land."""
    from ucl_training import apply_payload
    first = ucl_match(1, '2027-03-09T20:00:00Z', 'FINISHED', score=FINISHED)
    apply_payload(tmp_path, ucl_payload(first), 2026, datetime(2027, 3, 10, tzinfo=UTC))
    later = ucl_match(2, '2027-03-16T20:00:00Z', 'FINISHED', 'Beta FC', 'Alpha FC', score=FINISHED)
    status = apply_payload(tmp_path, ucl_payload({**first, 'utcDate': '2027-03-09T20:15:00Z'}, later), 2026,
                           datetime(2027, 3, 17, tzinfo=UTC))
    assert status['completed_matches'] == 2


def test_a_final_is_on_no_list():
    """A final is played on a neutral ground, but the club listed first gets a home advantage. Paul (24 Dec 2026): leave the
    three finals out of every list (finals.py)."""
    import finals
    rows = pd.DataFrame([{'league': league, 'home_team': home, 'away_team': 'Southport', 'kickoff_utc': kickoff}
                         for league, home, kickoff in (('UEFA Champions League', 'Northtown', '2027-06-05T16:00:00+00:00'),
                                                       ('UEFA Europa League', 'Eastham', '2027-05-26T19:00:00+00:00'),
                                                       ('Championship', 'Westbury', '2027-05-29T14:00:00+00:00'),
                                                       ('Premier League', 'Playa', '2027-05-23T15:00:00+00:00'))])
    kept = finals.apply(rows, {finals.SETTING: finals.found(rows, root=finals.ROOT / 'tests')})  # no stored list there
    assert kept.league.tolist() == ['Premier League']


def results_csv(division, *rows):
    lines = ['Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR']
    for day, home, away, hg, ag in rows:
        lines.append(f"{division},{day},15:00,{home},{away},{hg},{ag},{'H' if hg > ag else 'A' if ag > hg else 'D'}")
    return ('\n'.join(lines) + '\n').encode()


def test_one_league_without_a_results_file_does_not_stop_the_others():
    """From 1 July until the last league has a result (31 August 2027), one 404 stops all nine leagues."""
    from refresh_training_data import fetch_batch

    def download(url):
        if '/2728/D1.csv' in url:
            raise RuntimeError('HTTP Error 404')
        return results_csv(url.rsplit('/', 1)[1][:-4], ('14/08/2027', 'Northtown', 'Southport', 2, 1))
    batch = fetch_batch(datetime(2027, 8, 17, tzinfo=UTC), downloader=download)
    assert {item['league'] for item in batch} == {'EPL', 'Championship', 'LaLiga', 'SerieA', 'Ligue1', 'Eredivisie',
                                                  'PrimeiraLiga', 'SuperLig'}


def test_a_corrected_match_date_does_not_stop_the_other_leagues(tmp_path):
    """One league's file moves a finished match by a day; the other leagues' new results must still land."""
    from refresh_training_data import apply_batch, inspect_csv
    clock = datetime(2027, 1, 21, tzinfo=UTC)

    def item(league, division, content):
        return {'league': league, 'division': division, 'year': 2026, 'path': f'.football_cache/2627_{division}.csv',
                'source_url': 'invented', 'content': content, 'matches': inspect_csv(content, division, 2026, clock)}
    (tmp_path / 'docs').mkdir()
    apply_batch(tmp_path, [item('EPL', 'E0', results_csv('E0', ('16/01/2027', 'Northtown', 'Southport', 1, 0))),
                           item('LaLiga', 'SP1', results_csv('SP1', ('16/01/2027', 'Playa', 'Sierra', 1, 0)))], clock)
    batch = [item('EPL', 'E0', results_csv('E0', ('17/01/2027', 'Northtown', 'Southport', 1, 0))),
             item('LaLiga', 'SP1', results_csv('SP1', ('16/01/2027', 'Playa', 'Sierra', 1, 0),
                                               ('20/01/2027', 'Sierra', 'Playa', 0, 0)))]
    try:
        apply_batch(tmp_path, batch, clock)
    except ValueError:
        pass  # saying so is right; losing LaLiga's result is not
    assert b'20/01/2027' in (tmp_path / '.football_cache/2627_SP1.csv').read_bytes()


def test_the_europa_league_loader_reads_next_season(tmp_path, monkeypatch):
    """Once the season's address at Fixture Download has been added (here an invented one)."""
    import shutil
    import europa_training
    sources = europa_training.ROOT / '.football_cache' / 'europa' / 'sources'
    copy = tmp_path / '.football_cache' / 'europa' / 'sources'
    shutil.copytree(sources, copy)
    shutil.copyfile(sources.parent / 'training.json', copy.parent / 'training.json')
    monkeypatch.setitem(europa_training.FIXTURE_DOWNLOAD, 2027, 'https://fixtures.test/europa-2027.csv')
    asked = []

    class Session:
        def get(self, url, timeout=None):
            asked.append(url)
            if 'cornerflick' in url:
                match = {'round': 'League Stage - 1', 'kickoff_at': '2027-09-15T19:00:00+00:00', 'status': 'finished',
                         'home_team': 'Leverkusen', 'away_team': 'Celje', 'home_score': 2, 'away_score': 0}
                body = json.dumps({'competition': {'slug': 'europa-league'}, 'meta': {'match_count': 1}, 'matches': [match]})
            elif url == 'https://fixtures.test/europa-2027.csv':
                body = ('Match Number,Round Number,Date,Location,Home Team,Away Team,Result\n'
                        '1,1,15/09/2027 19:00,BayArena,Leverkusen,Celje,2 - 0\n')
            else:
                body = (sources / f"fixture-{url.split('europa-league-')[1][:4]}.csv").read_text(encoding='utf-8-sig')

            class Response:
                content = body.encode()

                def raise_for_status(self):
                    return None
            return Response()
    payload = europa_training.refresh(tmp_path / '.football_cache', datetime(2027, 9, 17, tzinfo=UTC), session=Session())
    assert any(row['season'] == 2027 for row in payload['matches'])
    earlier = [[r for r in json.loads((folder / 'training.json').read_text(encoding='utf-8'))['matches'] if r['season'] < 2027]
               for folder in (copy.parent, sources.parent)]
    assert earlier[0] == earlier[1]  # and nothing before it is lost


def test_the_research_refit_does_not_wait_for_the_last_league(tmp_path):
    """24 August 2027: seven leagues have a new file, Germany starts on 27 August. Every result so far is known."""
    import evaluation_harness as eh
    import historical_benchmark as hb
    from scripts import build_research_c6_fits as fits
    config = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    checked, files = '2027-08-24T04:17:00+00:00', []
    cache, lists = tmp_path / '.football_cache', tmp_path / 'fotmob_collector' / 'data' / 'checkpoints'
    cache.mkdir()
    lists.mkdir(parents=True)
    (lists / 'league_Bundesliga_2027-2028.json').write_text(json.dumps(
        {'fixture_list': [{'kickoff_utc': '2027-08-27T18:30:00Z', 'postponed': False, 'cancelled': False}]}))
    for league in config['leagues']:
        season = '2627' if league == 'Bundesliga' else '2728'
        for name in {'2627', season}:
            (cache / f'{name}_{hb.CODES[league]}.csv').write_text('')
        files.append({'path': f'.football_cache/2627_{hb.CODES[league]}.csv', 'checked_at_utc': '2027-06-30T20:17:00+00:00'})
        if season != '2627':
            files.append({'path': f'.football_cache/2728_{hb.CODES[league]}.csv', 'checked_at_utc': checked})
    status = tmp_path / 'status.json'
    status.write_text(json.dumps({'files': files}))
    clock = datetime(2027, 8, 24, 17, 5, tzinfo=UTC)
    assert set(fits.set_seasons(cache, config, clock)) == {'Bundesliga'}
    assert config['seasons'][-1] == '2728'
    known = fits.results_known_through(config, status, clock)
    fits.require_settled(pd.Timestamp('2027-08-23'), known, 'C6', 'training cache for every league')


def test_the_last_resort_fixture_list_has_kickoff_times(tmp_path):
    """With the odds feeds and football-data.org down, fixtures come from football-data.co.uk, whose file has the time in UK
    time. One forecast without a kickoff would stop the whole run."""
    import football_value_pipeline_v2_standalone as fv
    source = fv.FootballDataUK(tmp_path)
    source.http.get_bytes = lambda *args, **kwargs: (b'Div,Date,Time,HomeTeam,AwayTeam\n'
                                                     b'E0,17/04/2027,15:00,Northtown,Southport\n')
    found = source.fixtures(fv.LEAGUES['EPL'], 3, datetime(2027, 4, 16, 5, 45, tzinfo=UTC))
    assert len(found) == 1
    assert pd.Timestamp(found.iloc[0].kickoff_utc) == pd.Timestamp('2027-04-17T14:00:00Z')


def outcome_of(tmp_path, rows):
    from football_value_pipeline_v2_standalone import run_outcome
    if rows:
        pd.DataFrame(rows).to_csv(tmp_path / 'all_leagues_predictions.csv', index=False)
    (tmp_path / 'conservative_bet_summary.json').write_text('{}')
    return run_outcome(tmp_path, 7)


def warned(outcome):
    """A key that opens the run summary with a warning, or a status other than the two quiet ones."""
    from odds_api_usage import FORECASTS_PRODUCED, NO_FIXTURES
    return any(k.endswith('_warning') and v for k, v in outcome.items()) or \
        outcome['status'] not in (FORECASTS_PRODUCED, NO_FIXTURES)


def test_a_run_without_a_single_price_warns(tmp_path):
    """Every odds feed down: forecasts for every match, no price on any, so no pick on any list."""
    row = {'league': 'Premier League', 'home_team': 'Northtown', 'away_team': 'Southport',
           'kickoff_utc': '2027-01-16T15:00:00+00:00', 'odds_source': None}
    assert warned(outcome_of(tmp_path, [row, {**row, 'home_team': 'Eastham', 'away_team': 'Westbury'}]))


def test_a_run_on_the_older_research_model_warns(tmp_path):
    """FotMob's data unreadable: every match is priced by the older research model, which only a column says."""
    row = {'league': 'Premier League', 'home_team': 'Northtown', 'away_team': 'Southport', 'research_model': 'C6 fallback',
           'kickoff_utc': '2027-01-16T15:00:00+00:00', 'odds_source': 'The Odds API'}
    assert warned(outcome_of(tmp_path, [row, {**row, 'home_team': 'Eastham', 'away_team': 'Westbury'}]))


def test_promoted_clubs_are_not_reported_as_misspelt(tmp_path):
    """A club with no match yet in the league's files needs its first result, not an entry in the alias file."""
    from football_value_pipeline_v2_standalone import missing_matches
    lists = tmp_path / 'fotmob_collector' / 'data' / 'checkpoints'
    lists.mkdir(parents=True)
    for season, kickoff, home in (('2026-2027', '2026-08-15', 'Wrexham'), ('2027-2028', '2027-08-07', 'Stockport County')):
        (lists / f'league_Championship_{season}.json').write_text(json.dumps({'fixture_list': [
            {'kickoff_utc': f'{kickoff}T14:00:00Z', 'home_team': home, 'away_team': 'Watford'}]}))
    said = missing_matches(
        [{'home_team': 'Stockport County', 'away_team': 'Watford', 'league': 'Championship',
          'kickoff_utc': '2027-08-07T14:00:00+00:00', 'unresolved': ['home'], 'home_best_score': 45.0, 'away_best_score': 100.0}],
        tmp_path, datetime(2027, 8, 6, 5, 45, tzinfo=UTC))
    assert 'missing_match_warning' not in said and 'nothing to do' in said['no_result_note']


def test_a_day_without_a_forecast_run_warns(tmp_path):
    """The run of 16 January never came. Saturday's matches were forecast on Friday, inside its three-day look-ahead, but
    the lists only take matches within 24 hours of a run, so none of them could be picked."""
    import csv
    import line_history
    import pipeline_health as ph
    root, review = tmp_path / 'football_output_v2', datetime(2027, 1, 17, 7, 30, tzinfo=UTC)
    made, saturday = datetime(2027, 1, 15, 5, 50, tzinfo=UTC), datetime(2027, 1, 16, 15, tzinfo=UTC)
    key = line_history.fixture_key('Premier League', 'Northtown', 'Southport', line_history.iso(saturday))
    seen = saturday - timedelta(hours=2)
    board = {'fixture_key': key, 'league_key': 'EPL', 'kickoff_utc': line_history.iso(saturday), 'provider_event_id': '1',
             'home_team': 'Northtown', 'away_team': 'Southport', 'market': '1X2', 'status': line_history.QUOTED,
             'home': 2.0, 'draw': 3.4, 'away': 3.9, 'fetched_at_utc': line_history.iso(seen)}
    path = line_history.snapshot_path(root / 'line_history', seen)
    path.parent.mkdir(parents=True)
    path.write_bytes(line_history.gzip_csv([board], line_history.COLUMNS))
    (root / 'raw').mkdir()
    (root / 'raw/conservative_bet_summary.json').write_text(json.dumps({'generated_at_utc': made.isoformat()}))
    (root / 'performance').mkdir()
    for name, header, row in (
            ('performance/prediction_grades.csv', ['fixture_key', 'kickoff_utc'], [key, saturday.isoformat()]),
            ('raw/all_leagues_predictions.csv', ['league', 'home_team', 'away_team', 'kickoff_utc'],
             ['Premier League', 'Eastham', 'Westbury', '2027-01-17T16:00:00+00:00'])):
        with (root / name).open('w', encoding='utf-8', newline='') as handle:
            csv.writer(handle).writerows([header, row])
    data = ph.current_health(root, review, raw_dir=root / 'raw')
    assert data['forecast_freshness']['status'] == 'OLDER_THAN_24_HOURS'  # known, and only in a file
    said = ph.alerts({**data, 'missed_matches': ph.missed_matches(root, review),
                      'days_without_run': ph.days_without_run(root, review)})
    assert len(said) == 1 and 'No forecast run on 16 Jan 2027' in said[0] and 'Northtown v Southport' in said[0]


def test_a_warning_does_not_fall_between_two_reviews(tmp_path):
    """The backup feed priced a run at 12:40, after that day's review; the next review comes 26 hours later. Its look-back
    is a fixed 24 hours, so no review ever says so (the real reviews were up to 47 hours apart in December 2026)."""
    import pipeline_health as ph
    root, run = tmp_path / 'football_output_v2', datetime(2027, 1, 16, 12, 40, tzinfo=UTC)
    log = root / 'odds_api_usage/usage_log.jsonl'
    log.parent.mkdir(parents=True)
    log.write_text(json.dumps({'recorded_at_utc': run.isoformat(), 'credits_spent': 42, 'remaining_total': 14001}) + '\n')
    (root / 'performance').mkdir()
    (root / 'performance/pipeline_health.json').write_text(json.dumps(
        {'reviewed_at_utc': (run + timedelta(minutes=5)).isoformat()}))  # the run's own review, which sends no email
    assert ph.odds_backup(root, run + timedelta(hours=26))['alert']


def test_a_missing_key_fails_the_forecast_run():
    """Without a key the forecast workflow writes "SETUP REQUIRED" on its page, makes no forecast and ends green."""
    from pathlib import Path
    import yaml
    flow = yaml.safe_load((Path(pt.__file__).parent / '.github/workflows/scheduled-forecasts.yml').read_text(encoding='utf-8'))
    steps = flow['jobs']['collect']['steps']
    assert any("outputs.ready != 'true'" in str(step.get('if')) or "outputs.ready == 'false'" in str(step.get('if'))
               for step in steps) or 'exit' in next(s['run'] for s in steps if s.get('id') == 'credentials')


def test_the_narrow_margin_report_knows_the_totals_line_fallback(tmp_path):
    """A match without an over/under 2.5 price is priced from Pinnacle's main goals line, and the report shows it."""
    import narrow_margin as nm
    import narrow_margin_report as report
    import price_edge_cagey_shortlist as cagey
    import price_edge_shortlist as edge
    run, quoted = '2027-01-15T18:00:00+00:00', '2027-01-15T17:59:00Z'
    version = nm.versions()['production']['version']

    def quote(market, key, prices, **extra):
        return {'bookmaker': 'Pinnacle', 'market': market, 'market_key': key, 'prices': prices,
                'last_update_utc': quoted, **extra}
    row = {'league': 'Serie A', 'home_team': 'Northtown', 'away_team': 'Southport', 'fixture_id': '7',
           'kickoff_utc': '2027-01-16T15:00:00+00:00', 'price_edge_quotes': json.dumps([
               quote('h2h', 'h2h', {'home': 1.93, 'draw': 3.89, 'away': 3.88}),
               quote('totals', 'totals', {'over': 1.95, 'under': 1.95}, point=3.0)]),
           'asian_handicap_offers': json.dumps([{'bookmaker': 'Pinnacle', 'side': 'home', 'line': -0.5, 'price': 2.0,
                                                 'opposite_price': 1.9, 'market_key': 'spreads', 'last_update_utc': quoted}])}
    pin, model = edge.pinnacle_quotes(row), nm.load(version)
    with edge.totals_fallback_scope(True):
        fit, info = edge.market_fit(pin, pd.Timestamp(run), method=nm.model_method(model))
        context = cagey.corrected_context(pin, fit, info, model, nm.model_method(model))
    monitored = {**{k: row[k] for k in ('league', 'home_team', 'away_team', 'fixture_id', 'kickoff_utc')},
                 'generated_at_utc': run, 'model_version': version, 'status': 'USABLE', 'exclusion_reason': '',
                 'fit': context['fit'], 'latest_input_quote_utc': quoted, 'corrected_p2': context['score'],
                 'corrected_cagey_quintile': 'Q3'}
    pd.DataFrame([row]).to_csv(tmp_path / report.PREDICTIONS, index=False)
    pd.DataFrame([monitored]).to_csv(tmp_path / report.MONITORING, index=False)
    (tmp_path / 'conservative_bet_summary.json').write_text(json.dumps({edge.TOTALS_FALLBACK_SETTING: True}))
    assert report.build(tmp_path).status.tolist() == ['USABLE']


def test_a_treble_with_a_lost_leg_and_an_abandoned_match_is_settled():
    """One leg lost, one was abandoned after its kickoff, so no result ever comes. The treble is lost whatever becomes of
    that match, but it stays "waiting for results" and never counts as lost."""
    import lucky_multibet

    def leg(home, status, unit_profit):
        return {'lucky_set_start_utc': '2027-01-15T18:00:00+00:00', 'lucky_bet': 1, 'lucky_bet_legs': 3, 'home_team': home,
                'away_team': 'Southport', 'kickoff_utc': '2027-01-16T15:00:00+00:00', 'offered_decimal_odds': 1.30,
                'result_status': status, 'unit_profit': unit_profit, 'lucky_void': False}
    legs = [leg('Northtown', 'WON', 0.30), leg('Eastham', 'LOST', -1.0), leg('Westbury', None, None)]
    bet, = lucky_multibet.bets(legs, datetime(2027, 3, 1, tzinfo=UTC))
    assert (bet['state'], bet['return']) == (lucky_multibet.SETTLED, -1.0)
