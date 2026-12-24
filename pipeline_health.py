"""Visible evidence of data/quote/capture health; no automatic model promotion."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
from importlib.metadata import version, PackageNotFoundError
import json
import math
from pathlib import Path
import platform

# Experiments still generated and captured; retired ones live in archive/. None remain live.
LIVE_EXPERIMENTS = ()


def read(path, default=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else default


def utc(value):
    try:
        date = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        return date.astimezone(timezone.utc) if date.tzinfo else None
    except (ValueError, TypeError):
        return None


def quote_age_hours(row):
    """A shortlisted pick's quote age in hours when it was evaluated: offered_quote_age_minutes (the live lists), or
    odds_age_hours (the lists before v27). ValueError when neither is recorded."""
    minutes, hours = row.get('offered_quote_age_minutes'), row.get('odds_age_hours')
    return float(minutes)/60 if minutes not in ('', None) else float(hours)


def current_health(root, clock, *, raw_dir=None):
    from performance_tracking import read_csv
    from quote_policy import is_exchange, load_policy
    from ucl_training import health
    from prediction_runs import resolve_raw
    raw = Path(raw_dir) if raw_dir is not None else resolve_raw(root/'raw'); training = {}
    for path in sorted(raw.glob('*_diagnostics.json')):
        data = read(path, {})
        end = data.get('training_end')
        training[path.stem.replace('_diagnostics', '')] = {
            'training_end': end, 'training_matches': data.get('training_matches'),
            'days_since_latest_result': (clock.date()-datetime.fromisoformat(end).date()).days if end else None,
            'forecast_training_health': data.get('training_data_health', {'status': 'LEGACY_NOT_RECORDED'}),
            'api_football': data.get('training_data_provenance', {}).get('api_football', {'status': 'NOT_COLLECTED'}),
            'diagnostics_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'odds_provider_health': data.get('odds_provider_health', {'state': 'NOT_RECORDED'})}
    import league_registry
    for key in league_registry.keys(league_registry.FOOTBALL_DATA_ORG):
        if key in training:
            training[key]['current_source_health'] = health(root.parent, training[key]['training_end'], clock)
    for key in league_registry.keys(league_registry.EUROPA_RECONCILED):
        if key not in training:
            continue
        from europa_training import complete_until, fresh, left_out
        payload = read(root.parent/'.football_cache/europa/training.json', {})
        try:
            state = 'VERIFIED_WITHIN_24_HOURS' if fresh(payload, clock) else 'STALE'
            start = complete_until(root.parent/'.football_cache', datetime.fromisoformat(payload['verified_at_utc']), clock)
            if state == 'STALE' and start is not None and clock < start:
                state = 'COMPLETE_UNTIL_THE_NEW_SEASON'
        except (KeyError, TypeError, ValueError):
            state = 'DOWNLOAD_NOT_VERIFIED'
        training[key]['current_source_health'] = {'status': state, 'verified_at_utc': payload.get('verified_at_utc'),
            'official_source_health': payload.get('official_source_health', {})}
        if left_out(payload):
            training[key]['current_source_health']['left_out_matches'] = left_out(payload)
    picks = read_csv(raw/'conservative_bet_shortlist.csv')
    quote = {'selected_quotes': len(picks), 'exchange_quotes': 0, 'missing_quote_age': 0,
             'quote_age_over_24h': 0, 'costs_recorded': 0, 'bookmakers': dict(Counter(r.get('bookmaker', '') for r in picks)),
             'account_availability': 'NOT_VERIFIED_WITH_BOOKMAKER_ACCOUNTS',
             'past_kickoff_count': 0, 'upcoming_kickoff_count': 0, 'unknown_kickoff_count': 0}
    for row in picks:
        kickoff = utc(row.get('kickoff_utc'))
        quote['unknown_kickoff_count' if kickoff is None else
              'past_kickoff_count' if kickoff <= clock else 'upcoming_kickoff_count'] += 1
        quote['exchange_quotes'] += int(is_exchange(row.get('bookmaker')))
        try:
            age = quote_age_hours(row)
            evaluated = utc(row.get('evaluated_at_utc'))
            if not math.isfinite(age) or evaluated is None:
                raise ValueError('Missing quote timing')
            age += (clock-evaluated).total_seconds()/3600
            quote['quote_age_over_24h'] += int(age > 24 or age < -5/60)
        except (ValueError, TypeError):
            quote['missing_quote_age'] += 1
        quote['costs_recorded'] += int(row.get('per_stake_cost') not in ('', None))
    dependencies = {'python': platform.python_version()}
    for package in ('numpy', 'pandas', 'scipy', 'requests', 'rapidfuzz', 'python-dotenv', 'coverage', 'PyYAML'):
        try:
            dependencies[package] = version(package)
        except PackageNotFoundError:
            dependencies[package] = 'NOT_INSTALLED'
    generated = utc(read(raw/'conservative_bet_summary.json', {}).get('generated_at_utc'))
    upcoming = sum(1 for row in read_csv(raw/'all_leagues_predictions.csv')
                   if (kickoff := utc(row.get('kickoff_utc'))) is not None and kickoff > clock)
    forecast = {'generated_at_utc': generated.isoformat() if generated else None,
        'upcoming_fixture_count': upcoming,
        'age_hours': (clock-generated).total_seconds()/3600 if generated else None,
        'status': ('NOT_RECORDED' if generated is None else
                   'INVALID_FUTURE_TIME' if generated > clock else
                   'OLDER_THAN_24_HOURS' if (clock-generated).total_seconds() > 86400 else 'WITHIN_24_HOURS')}
    return {'training': training, 'quote_audit': quote, 'forecast_freshness': forecast, 'execution_policy': load_policy(),
            'dependencies': dependencies}


def capture_health(root, clock, files, *, raw_dir=None):
    from performance_tracking import read_csv
    data = current_health(root, clock, raw_dir=raw_dir)
    data['experiments'] = {}
    from prediction_runs import resolve_raw
    raw = Path(raw_dir) if raw_dir is not None else resolve_raw(root/'raw')
    for name in LIVE_EXPERIMENTS:
        data['experiments'][name] = ('CAPTURED' if name+'.json' in files else
            'PRESENT_BUT_REJECTED' if (raw/(name+'.json')).exists() else 'NOT_GENERATED')
    data['captured_at_utc'] = clock.isoformat()
    data['forecast_generated_at_utc'] = read(raw/'conservative_bet_summary.json', {}).get('generated_at_utc')
    provenance = read(raw/'pipeline_run_metadata.json', {})
    from forecast_integrity import forecast_digest_variants
    source_time = utc(provenance.get('generated_at_utc'))
    expected_time = utc(data['forecast_generated_at_utc'])
    valid = (source_time is not None and source_time == expected_time
             and provenance.get('predictions_sha256') in forecast_digest_variants(raw/'all_leagues_predictions.csv'))
    data['forecast_runtime'] = provenance if valid else {'status': 'NOT_RECORDED_OR_UNBOUND'}
    data['pre_kickoff_forecasts'] = sum(1 for row in read_csv(raw/'all_leagues_predictions.csv')
        if (kick := utc(row.get('kickoff_utc'))) and (kick-clock).total_seconds() >= 1200)
    return data


def model_component_hashes():
    """Cross-platform provenance for probability, identity and selection helpers."""
    repo = Path(__file__).resolve().parent
    names = ('football_value_pipeline_v2_standalone.py', 'score_probability.py',
        'double_chance.py', 'asian_handicap.py', 'win_first_shortlist.py', 'per_market_shortlist.py', 'corners_cards_shortlist.py', 'no_loss_corners_shortlist.py', 'count_markets.py', 'quote_freshness.py', 'quote_policy.py',
        'conservative_bet_filter.py', 'goal_market_validation.py',
        'dc_decay_validation.py', 'market_blend_validation.py',
        'bbs_integration.py', 'bbs_data.py',
        'shot_features.py', 'historical_benchmark.py', 'bet365_pinnacle.py',
        'api_football_data.py', 'api_football_integration.py',
        'match_scores.py', 'ucl_training.py', 'api_key_config.py', 'refresh_training_data.py',
        'league_registry.py',
        'odds_provider_health.py', 'prediction_runs.py',
        'elo_ratings.py', 'staking.py',
        'market_implied.py', 'price_edge_shortlist.py', 'price_edge_cagey_shortlist.py', 'narrow_margin.py',
        'bbs_team_aliases.json', 'shortlist_quote_policy.json', 'cagey_correction_config.json',
        'narrow_margin_models/index.json', 'narrow_margin_models/cagey-correction-through-2425-v1.json',
        'narrow_margin_models/cagey-correction-through-2425-v1.quintiles.json')
    return {name: hashlib.sha256((repo/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for name in names}


def write_generation_metadata(raw, summary):
    clock = utc(summary['generated_at_utc'])
    data = {'generated_at_utc': summary['generated_at_utc'],
        'predictions_sha256': hashlib.sha256((raw/'all_leagues_predictions.csv').read_bytes()).hexdigest(),
        'dependencies': current_health(raw.parent, clock)['dependencies'],
        'selection_policy_version': summary['selection_policy_version'],
        'model_component_sha256': model_component_hashes(),
        'model_code_sha256': hashlib.sha256(Path(__file__).with_name('football_value_pipeline_v2_standalone.py').read_bytes()).hexdigest()}
    from performance_tracking import write_json
    write_json(raw/'pipeline_run_metadata.json', data)


def closing_coverage(root, clock):
    """CLOSING COVERAGE LOW (9 Dec 2026): the graded master and cagey picks written by this review's price-edge step,
    read back from their files, through the weekly report's own definition (closing_odds.close_coverage)."""
    from closing_odds import close_coverage
    from performance_tracking import read_csv
    from price_edge_tracking import GRADED_FILES, OUTPUT_DIR
    folder = root/OUTPUT_DIR
    return close_coverage({'master': read_csv(folder/GRADED_FILES['new']),
                           'cagey tier': read_csv(folder/'cagey_tier_picks.csv')}, clock)


def line_history_coverage(root, clock):
    """LINE HISTORY COVERAGE LOW (14 Dec 2026): under 80% of the hourly line-history snapshots expected in the windows
    closed in the last 7 days were recorded (line_history.coverage; report only). Nothing expected, no alert."""
    import line_history
    folder = root/'line_history'
    return line_history.coverage(folder, line_history.usage_records(folder), clock)


# --- the look-back of the emailed warnings ---------------------------------------------------------------------------

EMAILS = Path('performance/health_alert_emails.json')  # written only by a review whose run can email the warnings
LOOK_BACK_UNKNOWN = timedelta(hours=48)  # no such review recorded yet; the longest gap in December 2026 was 47 hours
LANDING = timedelta(hours=3)  # a run's record can reach main after the review that should have read it


def last_email(root, clock):
    """(since, told): the warnings about something that happened look back to the last review that could send an email
    (Paul, 24 Dec 2026), not a fixed number of hours, so nothing falls between two reviews. LANDING goes a little further
    back, and `told` names what that review already said, so nothing is said twice."""
    sent = read(root/EMAILS, {}) or {}
    last = utc(sent.get('reviewed_at_utc'))
    if last is None or last > clock:
        return clock - LOOK_BACK_UNKNOWN, set()
    return last - LANDING, set(sent.get('told') or [])


def record_email(root, clock, data):
    """This review's run can email the warnings (the forward review, --sends-email): the next one looks back to it."""
    from performance_tracking import write_json
    told = sorted({event for block in ('odds_backup', 'missed_matches', 'days_without_run')
                   for event in (data.get(block) or {}).get('events') or []})
    write_json(root/EMAILS, {'reviewed_at_utc': clock.isoformat(), 'told': told})


BACKUP_ALERT_CREDITS = 300  # about one forecast run priced by The Odds API alone (docs/odds-api-credits.md)
BACKUP_LOW = 'BACKUP ODDS CREDITS LOW'
BACKUP_USED = 'BACKUP ODDS FEED USED'


def odds_backup(root, clock):
    """The Odds API, the final fallback behind the two free Pinnacle feeds (odds_provider_config.json; 20 Dec 2026):
    the latest known credits left on all keys, and the credits it spent since the last review that could send an email,
    at least the last 24 hours (it is called only when both free feeds failed for a request). A plain figure, except under
    BACKUP_ALERT_CREDITS or when it had to price matches: then a banner, and `alert` (the review run fails after
    publishing, so GitHub emails it) while credits are low or for a spend no email has told yet."""
    import line_history
    records = line_history.usage_records(root/'line_history')
    known = [r for r in records if isinstance(r.get('remaining_total'), int)]
    remaining = known[-1]['remaining_total'] if known else None
    since, told = last_email(root, clock)
    shown = min(since, clock - timedelta(hours=24))
    used = [(when, f"backup:{r['recorded_at_utc']}", int(r['credits_spent'])) for r in records if r.get('credits_spent')
            and (when := utc(r.get('recorded_at_utc'))) is not None and shown < when <= clock]
    spent = sum(credits for _, _, credits in used)
    events = [event for when, event, _ in used if when > since]
    low = remaining is not None and remaining < BACKUP_ALERT_CREDITS
    status = BACKUP_USED if spent > 0 else BACKUP_LOW if low else 'OK'
    left = 'unknown' if remaining is None else str(remaining)
    message = (f'{left} Odds API credits left on all keys (warning under {BACKUP_ALERT_CREDITS}); {spent} spent since '
               f'{shown:%d %b %H:%M} UTC'
               + (', so both free Pinnacle feeds failed for some requests' if spent else '') + '.')
    return {'status': status, 'remaining_credits': remaining, 'spent': spent, 'spent_since_utc': shown.isoformat(),
            'low': bool(low), 'alert': bool(low or set(events) - told), 'events': events, 'message': message}


MISSED_DAYS = 7  # listed in the report; emailed once (last_email)
MISSED = 'MATCH WITHOUT A FORECAST'


def recorded_board(root, clock):
    """[(kickoff, row)] of the matches on Pinnacle's board (the line history's, every configured league) that kicked off in
    the last MISSED_DAYS + 1 days, each as last recorded before its kickoff (a moved match keeps only its new date)."""
    import line_history
    since = clock - timedelta(days=MISSED_DAYS + 1)
    board = {}
    for row in line_history.history(root/'line_history', since=since - timedelta(days=MISSED_DAYS), until=clock):
        kick, seen = utc(row.get('kickoff_utc')), utc(row.get('fetched_at_utc'))
        if kick is not None and seen is not None and seen < kick:
            board[row.get('provider_event_id') or row['fixture_key']] = (kick, row)
    return [(kick, row) for kick, row in board.values() if kick > since]


def new_clubs_only(row, kick, runs):
    """The clubs when a match had no forecast only because they were new to their league and had no result there yet at its
    kickoff, otherwise none (Paul, 24 Dec 2026). Judged by what the runs before that kickoff recorded, never by today's
    results file, which has the result by now. The last run that listed the match must have dropped it for that alone, and it
    must still have been so at kickoff: the club's first match there was not over, or that run was the last one before
    kickoff and less than a day old. Anything else (no such record, a name not recognised, no run in time) is a missed match."""
    from odds_provider import team_key
    league, home, away = row['fixture_key'].split('|')[:3]
    before = sorted(((when, run) for when, run in runs if when < kick), key=lambda x: x[0], reverse=True)
    for when, run in before:
        for x in run.get('matches_without_forecast') or []:
            at = utc(x.get('kickoff_utc'))  # a feed can give another time, and spell one of the two clubs differently
            if x.get('league') != league or at is None or abs(at - kick) > timedelta(hours=36) or not (
                    team_key(x.get('home_team') or '') == home or team_key(x.get('away_team') or '') == away):
                continue
            clubs = x.get('new_clubs') or {}
            firsts = [utc(first) for first in clubs.values()]
            still = all(first is not None and first + timedelta(hours=2) > kick for first in firsts) or (
                when == before[0][0] and kick - when < timedelta(days=1))
            return list(clubs) if x.get('only_new_clubs') and still else []
    return []


def missed_matches(root, clock):
    """MATCH WITHOUT A FORECAST (22 Dec 2026): matches on Pinnacle's board (the line history's recorded board, every
    configured league) that kicked off in the last MISSED_DAYS days with no forecast archived before kickoff
    (performance/prediction_grades.csv, this review's), whatever the cause; `alert` (the review run fails after
    publishing, so GitHub emails it) for one that kicked off since the last review that could send an email. The forecast
    run already fails on a match it drops for an unknown team name, before kickoff; this catches the rest, such as no run
    in time. A match that only waited for a new club's first result (new_clubs_only) is a line, never an alert."""
    import line_history
    from odds_api_usage import FORECASTS_PRODUCED, NO_FIXTURES
    from performance_tracking import read_csv
    first = clock - timedelta(days=MISSED_DAYS)
    board = {row['fixture_key']: (kick, row) for kick, row in recorded_board(root, clock) if first < kick <= clock}
    grades = root/'performance/prediction_grades.csv'
    forecast = {row.get('fixture_key') for row in read_csv(grades)} if grades.exists() else set()
    if not board or not forecast:
        return {'status': 'NOT_COMPUTED', 'alert': False, 'board_matches': len(board), 'missed': [], 'events': [],
                'message': f'Matches without a forecast: nothing to compare in the last {MISSED_DAYS} days.'}
    missed = [(kick, row) for key, (kick, row) in sorted(board.items(), key=lambda x: (x[1][0], x[0]))
              if key not in forecast]
    runs = [(when, r) for r in line_history.usage_records(root/'line_history') if r.get('workflow') == 'scheduled-forecasts'
            and r.get('outcome') in (FORECASTS_PRODUCED, NO_FIXTURES) and (when := utc(r.get('recorded_at_utc'))) is not None]
    waited = [(kick, row, clubs) for kick, row in missed if (clubs := new_clubs_only(row, kick, runs))]
    missed = [(kick, row) for kick, row in missed if all(row is not other for _, other, _ in waited)]
    since, told = last_email(root, clock)
    events = [row['fixture_key'] for kick, row in missed if kick > since]
    named = lambda kick, row: (f"{row['home_team']} v {row['away_team']} ({row['fixture_key'].split('|')[0]}, "
                               f"{kick:%d %b %H:%M} UTC")
    listed = '; '.join(f'{named(kick, row)})' for kick, row in missed)
    waiting = '; '.join(f"{named(kick, row)}; new: {' and '.join(clubs)})" for kick, row, clubs in waited)
    return {'status': MISSED if missed else 'OK', 'board_matches': len(board),
            'alert': bool(set(events) - told), 'events': events,
            'missed': [{'fixture_key': row['fixture_key'], 'kickoff_utc': kick.isoformat()} for kick, row in missed],
            **({'no_result_yet': [{'fixture_key': row['fixture_key'], 'kickoff_utc': kick.isoformat(), 'new_clubs': clubs}
                                  for kick, row, clubs in waited]} if waited else {}),
            'message': (f"{len(missed)} of {len(board)} matches on Pinnacle's board that kicked off in the last "
                        f"{MISSED_DAYS} days had no forecast before kickoff" + (f': {listed}' if missed else '') + '.'
                        + (f' Not counted, nothing to do: a club was new to its league, with no result there yet at kickoff: '
                           f'{waiting}.' if waited else ''))}


NO_RUN = 'DAY WITHOUT A FORECAST RUN'
DAY_NAMES = 5  # matches named for each day; the rest are counted


def forecast_run_times(root):
    """When each forecast run was made: the archived runs, the latest one, and the runs the usage log knows, which also
    holds a run that found no match to forecast."""
    import line_history
    from odds_api_usage import FORECASTS_PRODUCED, NO_FIXTURES
    from prediction_runs import resolve_raw
    found = [(read(path, {}) or {}).get('generated_at_utc') for path in (root/'performance/snapshots').glob('*/metadata.json')]
    found.append((read(resolve_raw(root/'raw')/'conservative_bet_summary.json', {}) or {}).get('generated_at_utc'))
    found += [r.get('recorded_at_utc') for r in line_history.usage_records(root/'line_history')
              if r.get('workflow') == 'scheduled-forecasts' and r.get('outcome') in (FORECASTS_PRODUCED, NO_FIXTURES)]
    return [when for value in found if (when := utc(value)) is not None]


def days_without_run(root, clock):
    """DAY WITHOUT A FORECAST RUN (Paul, 24 Dec 2026): the finished UTC days of the last MISSED_DAYS without a forecast
    run, only when matches the lists could have used kicked off that day: a match on Pinnacle's board, or one an earlier run
    forecast (the board is empty too when all of GitHub's runs fail), in a league the lists take and no final. The lists only take
    matches within 24 hours of a run, so a forecast made days before does not help them. `alert` (the review run fails
    after publishing, so GitHub emails it) for a day that ended since the last review that could send an email."""
    import finals
    import league_shortlists
    from performance_tracking import read_csv
    today = clock.replace(hour=0, minute=0, second=0, microsecond=0)
    runs = {when.date() for when in forecast_run_times(root) if when <= clock}
    if not runs:
        return {'status': 'NOT_COMPUTED', 'alert': False, 'days': [], 'events': [],
                'message': 'Days without a forecast run: no run recorded.'}
    kept_out = set(league_shortlists.configured())
    grades = root/'performance/prediction_grades.csv'
    forecast = [(kick, row) for row in (read_csv(grades) if grades.exists() else [])
                if (kick := utc(row.get('kickoff_utc'))) is not None and kick >= today - timedelta(days=MISSED_DAYS)
                and row.get('status') != 'DUPLICATE_RESULT_IDENTITY']  # the same match under another spelling
    # One date per pairing: the board knows a moved match's new date, the forecast made before the move does not.
    matches = {row['fixture_key'].rpartition('|')[0]: (kick, row) for found in (forecast, recorded_board(root, clock))
               for kick, row in sorted(found, key=lambda item: item[0])}
    days = []
    for ago in range(MISSED_DAYS, 0, -1):
        start = today - timedelta(days=ago)
        if start.date() in runs or start.date() < min(runs):
            continue
        played = sorted((kick, f"{row['home_team']} v {row['away_team']} ({key.split('|')[0]}, {kick:%H:%M} UTC)")
                        for key, (kick, row) in matches.items()
                        if start <= kick < start + timedelta(days=1) and key.split('|')[0] not in kept_out
                        and not finals.known_from({**row, 'league': key.split('|')[0], 'kickoff_utc': kick.isoformat()},
                                                  Path(root).parent))
        if played:
            days.append((start, [text for _, text in played]))
    since, told = last_email(root, clock)
    events = [f'no-run:{start.date()}' for start, _ in days if start + timedelta(days=1) > since]
    said = '. '.join(f"No forecast run on {start:%d %b %Y}, when {len(names)} match{'es' if len(names) != 1 else ''} the lists "
                     f"could have used kicked off: {'; '.join(names[:DAY_NAMES])}"
                     + (f'; and {len(names) - DAY_NAMES} more' if len(names) > DAY_NAMES else '') for start, names in days)
    return {'status': NO_RUN if days else 'OK', 'alert': bool(set(events) - told), 'events': events,
            'days': [{'day': start.date().isoformat(), 'matches': len(names)} for start, names in days],
            'message': (said or 'Days without a forecast run: none in the last '
                                f'{MISSED_DAYS} days with matches the lists could have used') + '.'}


FILE_LIMIT_BYTES = 100 * 1024 ** 2  # GitHub refuses a push holding a larger file, and the reports go out as one commit
FILE_WARN_BYTES = 75_000_000
FILE_TOO_LARGE = 'PUBLISHED FILE NEAR THE SIZE LIMIT'
FILES_RECORDED = 20   # the largest report files' sizes, kept per day in health_history.json to measure growth
FILES_SHOWN = 5
GROWTH_DAYS = 7


def published_files(root, clock, history):
    """PUBLISHED FILE NEAR THE SIZE LIMIT (22 Dec 2026): every published file over FILE_WARN_BYTES (`alert`: the review
    run fails after publishing, so GitHub emails it), and the fastest-growing files since the sizes recorded about
    GROWTH_DAYS days ago. Snapshots are written once, so they count for the size and not for the growth."""
    base = root.resolve().parent
    sizes = {path.relative_to(base).as_posix(): path.stat().st_size
             for folder in (root.resolve(), base/'fotmob_collector/data', base/'.football_cache')
             for path in folder.rglob('*') if path.is_file()}
    order = sorted(sizes, key=lambda name: (-sizes[name], name))
    large = [name for name in order if sizes[name] > FILE_WARN_BYTES]
    recorded = {name: sizes[name] for name in [n for n in order if '/snapshots/' not in n][:FILES_RECORDED]}
    today = clock.date()
    past = {day: old for day, item in ((history or {}).get('days') or {}).items()
            if (old := (item.get('published_files') or {}).get('sizes'))
            and (today - datetime.fromisoformat(day).date()).days > 0}
    growth, days = [], None
    if past:
        since = min(past, key=lambda day: (abs((today - datetime.fromisoformat(day).date()).days - GROWTH_DAYS), day))
        days = (today - datetime.fromisoformat(since).date()).days
        for name, size in recorded.items():
            grown = size - past[since].get(name, size)
            if grown > 0:
                growth.append({'file': name, 'bytes': size, 'grown_bytes': grown,
                               'days_to_limit': round((FILE_LIMIT_BYTES - size) / (grown / days))})
        growth.sort(key=lambda item: (-item['grown_bytes'], item['file']))
    named = ', '.join(f'{name} ({sizes[name] / 1e6:.1f} MB)' for name in large)
    return {'status': FILE_TOO_LARGE if large else 'OK', 'alert': bool(large), 'large': large, 'sizes': recorded,
            'growth_days': days, 'fastest_growing': growth[:FILES_SHOWN],
            'message': (f'{named}: over {FILE_WARN_BYTES / 1e6:.0f} MB. GitHub refuses files over 100 MiB, and one such '
                        'file stops every report from updating.' if large else
                        f'largest published file {sizes[order[0]] / 1e6:.1f} MB ({order[0]}); GitHub refuses files over '
                        '100 MiB.' if order else 'no published files found.')}


def published_files_lines(data):
    lines = ['', (f"**{data['status']}**: " if data['alert'] else 'Published file sizes: ') + data['message']]
    if data['growth_days'] is None:
        return lines + ['', 'Fastest-growing files: shown once a second day of sizes is recorded.']
    if not data['fastest_growing']:
        return lines + ['', f"Fastest-growing files: none of the {FILES_RECORDED} largest grew in {data['growth_days']} days."]
    return lines + ['', f"Fastest-growing files over the last {data['growth_days']} day(s):", '',
                    '| File | Size (MB) | Growth (MB) | Days to the limit at this pace |', '|---|---:|---:|---:|',
                    *(f"| {f['file']} | {f['bytes'] / 1e6:.1f} | +{f['grown_bytes'] / 1e6:.1f} | {f['days_to_limit']} |"
                      for f in data['fastest_growing'])]


def alerts(data):
    """The health problems that fail the review run after it has published (GitHub then emails it)."""
    out = []
    line = data.get('line_history_coverage') or {}
    if line.get('low'):
        out.append(f"{line.get('status', 'LINE HISTORY COVERAGE LOW')}: {line.get('message', '')}")
    backup = data.get('odds_backup') or {}
    if backup.get('alert'):
        out.append(f"{backup['status']}: {backup['message']}")
    missed = data.get('missed_matches') or {}
    if missed.get('alert'):
        out.append(f"{missed['status']}: {missed['message']}")
    days = data.get('days_without_run') or {}
    if days.get('alert'):
        out.append(f"{days['status']}: {days['message']}")
    files = data.get('published_files') or {}
    if files.get('alert'):
        out.append(f"{files['status']}: {files['message']}")
    return out


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description='Fail when the published health file holds an alert.')
    sub = parser.add_subparsers(dest='command', required=True)
    a = sub.add_parser('alerts', help='print each alert as a GitHub error and exit 1 when there is any')
    a.add_argument('--health', type=Path, required=True)
    args = parser.parse_args(argv)
    found = alerts(read(args.health, {}) or {})
    for message in found:
        print(f'::error title=Pipeline health alert::{message}')
    return 1 if found else 0


def clv_coverage(root, clock):
    """CLV coverage (15 Dec 2026; report only): the share of graded master, cagey, research and Lucky picks with a real
    Pinnacle close, as this review's closing-line value scoreboard wrote it (clv_scoreboard.coverage). NOT_COMPUTED when
    the scoreboard holds no figures from this review."""
    from clv_scoreboard import OUTPUT_DIR
    data = read(root/OUTPUT_DIR/'summary.json', {}) or {}
    block = data.get('coverage')
    if not block or block.get('reviewed_at_utc') != clock.isoformat():
        return {'status': 'NOT_COMPUTED', 'message': 'CLV coverage: not computed in this review.'}
    return {'status': 'OK', **block}


def write_report(root, metrics, clock, *, sends_email=False):
    """Keep one reviewed observation per UTC day; never reinterpret old snapshots. `sends_email`: this review's run
    emails the warnings (alerts), so the next one looks back to it."""
    from performance_tracking import write_json, snapshots
    output = root/'performance'; data = current_health(root, clock)
    data.update(reviewed_at_utc=clock.isoformat(), selection_policy_groups=metrics.get('groups', {}).get('policy', {}),
        weekly_performance=metrics.get('groups', {}).get('week', {}),
        evidence={'graded_selections': metrics['shortlist']['graded'],
                  'prediction_fixtures_graded': metrics['prediction_fixtures_graded'],
                  'model_improvement_established': False,
                  'assessment': 'Forward evidence collection; improvements are not assumed from software or data changes.'})
    capture_rows = []; capture_counts = Counter()
    for meta, _, _ in snapshots(root):
        directory = output/'snapshots'/meta['git_commit_sha'][:16]
        path = directory/'pipeline_health.json'
        digest = meta.get('sha256', {}).get(path.name)
        valid = digest is not None and path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest
        frozen = read(path, {}) if valid else {}
        row = {'commit': meta['git_commit_sha'], 'captured_at_utc': meta['captured_at_utc'],
               'policy': meta.get('selection_policy_version'), 'health': frozen or None, 'experiments': {}}
        for name in LIVE_EXPERIMENTS:
            sidecar = directory/(name+'.json'); expected = meta.get('sha256', {}).get(sidecar.name)
            state = 'CAPTURED' if expected and sidecar.exists() and hashlib.sha256(sidecar.read_bytes()).hexdigest() == expected else (
                'MISSING_OR_TAMPERED' if expected else frozen.get('experiments', {}).get(name, 'LEGACY_NOT_RECORDED'))
            row['experiments'][name] = state; capture_counts[name+':'+state] += 1
        capture_rows.append(row)
    data['snapshot_capture_history'] = capture_rows
    data['experiment_capture_counts'] = dict(capture_counts)
    data['experimental_reports'] = {name:read(output/name/'summary.json', {}) for name in LIVE_EXPERIMENTS}
    data['closing_odds']=read(output/'closing_odds/summary.json',{})
    data['closing_coverage'] = closing_coverage(root, clock)
    data['line_history_coverage'] = line_history_coverage(root, clock)
    data['odds_backup'] = odds_backup(root, clock)
    data['missed_matches'] = missed_matches(root, clock)
    data['days_without_run'] = days_without_run(root, clock)
    data['clv_coverage'] = clv_coverage(root, clock)
    history = read(output/'health_history.json', {'schema_version': 1, 'days': {}})
    data['published_files'] = published_files(root, clock, history)
    # Full experiment summaries stay in pipeline_health.json; repeating them daily dominated the history size.
    observation = {k:v for k,v in data.items() if k not in ('snapshot_capture_history', 'experimental_reports')}
    observation['shortlist_performance'] = metrics['shortlist']
    history['days'][clock.date().isoformat()] = observation
    write_json(output/'health_history.json', history)
    write_json(output/'pipeline_health.json', data)
    if sends_email:
        record_email(root, clock, data)
    lines = ['## Data, execution and experiment health', '',
             '| League | Model training end | Matches | Days since result | Source check |',
             '|---|---|---:|---:|---|']
    for league, info in data['training'].items():
        status = info.get('current_source_health', info['forecast_training_health']).get('status', 'NOT_RECORDED')
        lines.append(f"| {league} | {info['training_end']} | {info['training_matches']} | {info['days_since_latest_result']} | {status} |")
    quote = data['quote_audit']
    lines += ['', 'Latest shortlist audit: '+json.dumps(quote, ensure_ascii=False)+'.', '',
        'Source refresh does not retrain stored forecasts. Days since the last match do not by themselves establish missing data.', '',
        'No forward model trials are generated or captured. The retired trials, their code and their reports were '
        'removed on 25 Nov 2026; they are in git history.']
    coverage = data['closing_coverage']
    lines += ['', (f"**{coverage['status']}**: " if coverage['low'] else 'Closing coverage: ')+coverage['message']]
    from line_history import coverage_line
    lines += ['', coverage_line(data['line_history_coverage'])]
    backup = data['odds_backup']
    lines += ['', (f"**{backup['status']}**: " if backup['status'] != 'OK' else 'Backup odds feed: ')+backup['message']]
    missed = data['missed_matches']
    lines += ['', (f"**{missed['status']}**: " if missed['status'] == MISSED else '')+missed['message']]
    days = data['days_without_run']
    lines += ['', (f"**{days['status']}**: " if days['status'] == NO_RUN else '')+days['message']]
    lines += ['', 'CLV coverage (real Pinnacle closes): ' + data['clv_coverage']['message']]
    lines += published_files_lines(data['published_files'])
    lines += ['', 'Dependency versions at review: '+json.dumps(data['dependencies'])+'. Forecast-generation versions are recorded in new frozen snapshot health; legacy generation environments are unknown.', '',
        'Closing odds: [report](closing_odds/report.md). Latest-selection comparison aligned with headline ROI, with a separate first-entry reference; official close and accepted execution are unverified.', '',
        'Daily observations: [health_history.json](health_history.json). Frozen forecast health: [pipeline_health.json](pipeline_health.json).', '',
        'Policy and gameweek results above show sample counts, ROI and calibration. Compare experiments on paired settled forecasts; small samples and changing cohorts cannot establish improvement. Historical missing experimental data is not backfilled.', '']
    from front_page import REPORT
    path = output/REPORT
    if path.exists():
        path.write_text(path.read_text(encoding='utf-8')+'\n'+'\n'.join(lines), encoding='utf-8')
    from performance_excel import add_health_sheet
    add_health_sheet(root, data, history)
    return data


if __name__ == '__main__':
    raise SystemExit(main())
