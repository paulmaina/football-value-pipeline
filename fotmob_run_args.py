"""Turn the FotMob workflow's inputs into one validated collector command line.

The workflow (collect-fotmob.yml: the weekly scheduled top-up, or a manual run) passes its inputs as environment
variables (never pasted into the shell), and this module checks them before anything reaches the collector: a known
command, fixture references that are FotMob match IDs or match-page URLs that name the match ID, at most
MAX_FIXTURES fixtures for collect-fixture (MAX_LIMIT for update-fixtures, MAX_LEAGUE_LIMIT matches for
collect-league) so a manual run stays small, league keys from league_registry.py (leagues with a confirmed FotMob
page) and seasons like 2024/2025, a 1-2 second randomised gap between requests, a request budget, and a cool-down
after the last published collection. Collection commands get the forecast's 48-hour look-ahead (LOOKAHEAD_FILE) so
fixtures that kick off within it are fetched first.

collect-upcoming fetches every match of our competitions kicking off within the next 1 to MAX_HOURS hours (the
limit input) and writes its absence and lineup lists to the prematch captures, within the same budget. top-up (the
weekly schedule's command, FotMob automated, 3 Dec 2026) collects every finished match of the current season of the
competitions in league_registry.py not stored yet; it sets its own request budget from fotmob_automation_config.json (the default,
raised to what the backlog needs under the hard cap), so no --max-requests is passed to it. A scheduled run that
meets the cool-down waits it out (FOTMOB_WAIT_COOL_DOWN=true) instead of failing.

``--coverage`` prints the coverage step's settings instead: the profile (the input, or "backfill" for collect-league
and top-up and "current" for every other command) and whether the run fails when it is not met.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import sys
import time

import league_registry

COMMANDS = ('top-up', 'collect-fixture', 'update-fixtures', 'collect-league', 'collect-upcoming', 'report')
# Retired 3 Dec 2026 (FotMob automated; docs/plan.md, Decisions): one-off jobs that are done. Named so the refusal
# can say so.
RETIRED = ('probe', 'collect-sitemap', 'collect-date', 'migrate-store', 'backfill')
MAX_FIXTURES = 100
MAX_LIMIT = 50
DELAY_SECONDS = '1.0'
JITTER_SECONDS = '1.0'
# Fixtures plus robots.txt, fixture pages and the collector's own retries.
MAX_REQUESTS = str(MAX_FIXTURES + 50)
# collect-league: matches a run may fetch, leaving room in the budget for robots.txt, the league page (two
# requests when the first season format is not honoured) and retries.
MAX_LEAGUE_LIMIT = int(MAX_REQUESTS) - 10
MAX_HOURS = 48  # collect-upcoming's window
MAX_SEASONS = 6
FIRST_SEASON = 2015  # FotMob's league pages list seasons from 2015/2016
REQUIREMENTS = Path(__file__).resolve().parent/'fotmob_collector'/'football_research'/'coverage_requirements.json'
LEAGUE_PROFILE = 'backfill'   # collect-league and top-up
DEFAULT_PROFILE = 'current'   # every other command
LOOKAHEAD_FILE = '../football_output_v2/raw/all_leagues_predictions.csv'
LOOKAHEAD_HOURS = '48'
COOL_DOWN_MINUTES = 10
INDEX = Path(__file__).resolve().parent/'fotmob_collector'/'data'/'index.json'
_ID = re.compile(r'^\d{4,12}$')
_SEASON = re.compile(r'^(\d{4})/(\d{4})$')
# A match URL must name the match ID: /match/<id> (the form the collector fetches, FotMob step 2b) or
# /matches/<slug>/<code>#<id>. A /matches/<slug>/<code> URL without #<id> names a team pair, not a match.
_URL = re.compile(
    r'^https://www\.fotmob\.com/(?:[a-z]{2}(?:-[A-Za-z]{2})?/)?'
    r'(?:match/\d{4,12}(?:/[A-Za-z0-9-]+)*|matches/[A-Za-z0-9-]+/(?:[A-Za-z0-9-]+#\d{4,12}|\d{4,12}))$'
)


def fixture_refs(text):
    refs = [token for token in re.split(r'[\s,]+', text or '') if token]
    bad = [ref for ref in refs if not (_ID.match(ref) or _URL.match(ref))]
    if bad:
        raise ValueError(f'Not a FotMob match ID or match URL: {", ".join(bad[:5])}')
    if len(refs) > MAX_FIXTURES:
        raise ValueError(f'{len(refs)} fixtures given; at most {MAX_FIXTURES} per run')
    return list(dict.fromkeys(refs))


def league_keys(text, allow_all=False):
    """Registry keys of leagues with a confirmed FotMob page (``all`` for every one when allowed), de-duplicated."""
    known = list(league_registry.fotmob_leagues())
    keys = [token for token in re.split(r'[\s,]+', text or '') if token]
    if allow_all and keys == ['all']:
        return known
    bad = [key for key in keys if key not in known]
    if bad or not keys:
        raise ValueError(f'League must be one of {", ".join(known)}{" or all" if allow_all else ""}; '
                         f'got {", ".join(bad[:5]) or "nothing"}')
    return list(dict.fromkeys(keys))


def seasons(text):
    """Seasons like 2024/2025 (consecutive years, from 2015/2016), de-duplicated, at most MAX_SEASONS."""
    found = [token for token in re.split(r'[\s,]+', text or '') if token]
    if not found:
        raise ValueError('At least one season is needed, e.g. 2024/2025')
    for season in found:
        match = _SEASON.match(season)
        if not match or int(match.group(2)) != int(match.group(1)) + 1 or int(match.group(1)) < FIRST_SEASON \
                or int(match.group(1)) > datetime.now(timezone.utc).year:
            raise ValueError(f'Season must look like 2024/2025 (from {FIRST_SEASON}/{FIRST_SEASON + 1}); got {season[:20]!r}')
    found = list(dict.fromkeys(found))
    if len(found) > MAX_SEASONS:
        raise ValueError(f'{len(found)} seasons given; at most {MAX_SEASONS} per run')
    return found


def profiles():
    return list(json.loads(REQUIREMENTS.read_text(encoding='utf-8'))['profiles'])


def coverage(env):
    """The coverage step's profile and whether unmet requirements fail the run."""
    command = known_command(env)
    chosen = (env.get('FOTMOB_PROFILE') or '').strip()
    if chosen in ('', 'auto'):
        chosen = LEAGUE_PROFILE if command in ('collect-league', 'top-up') else DEFAULT_PROFILE
    if chosen not in profiles():
        raise ValueError(f'Coverage profile must be auto or one of {", ".join(profiles())}; got {chosen[:20]!r}')
    return {'profile': chosen, 'check': True}


def known_command(env):
    command = (env.get('FOTMOB_COMMAND') or '').strip()
    if command in RETIRED:
        raise ValueError(f'{command} was retired on 3 Dec 2026 (FotMob automated); the weekly top-up keeps the '
                         f'current season complete. Commands: {", ".join(COMMANDS)}')
    if command not in COMMANDS:
        raise ValueError(f'Unknown command {command!r}; expected one of {", ".join(COMMANDS)}')
    return command


def whole(text, name, low, high):
    if not re.fullmatch(r'\d+', str(text or '').strip()):
        raise ValueError(f'{name} must be a whole number')
    value = int(text)
    if not low <= value <= high:
        raise ValueError(f'{name} must be between {low} and {high}')
    return value


def cool_down_left(index=INDEX, now=None, minutes=COOL_DOWN_MINUTES):
    """How long until `minutes` have passed since the last published collection (the index's update time)."""
    try:
        stamp = json.loads(Path(index).read_text(encoding='utf-8')).get('updated_at_utc')
        last = datetime.fromisoformat(str(stamp).replace('Z', '+00:00'))
    except (OSError, ValueError, TypeError, AttributeError):
        return
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    return max(timedelta(0), last + timedelta(minutes=minutes) - (now or datetime.now(timezone.utc)))


def cool_down(index=INDEX, now=None, minutes=COOL_DOWN_MINUTES):
    """Refuse a collection within `minutes` of the last one published (the index's update time)."""
    wait = cool_down_left(index, now, minutes)
    if wait:
        raise ValueError(f'last FotMob collection was under {minutes} minutes ago; try again in '
                         f'{int(wait.total_seconds() // 60) + 1} minute(s)')


def build(env, index=INDEX, now=None, sleep=time.sleep):
    """The collector argv (after the module name) for the workflow inputs in `env`."""
    command = known_command(env)
    force = (env.get('FOTMOB_FORCE') or '').strip().lower() == 'true'
    argv = [command]
    if command != 'report':
        wait = cool_down_left(index, now)
        if wait and (env.get('FOTMOB_WAIT_COOL_DOWN') or '').strip().lower() == 'true':
            # The scheduled top-up waits out the cool-down (at most COOL_DOWN_MINUTES) rather than skipping a week.
            print(f'FotMob cool-down: waiting {int(wait.total_seconds()) + 1} s after the last publication',
                  file=sys.stderr)
            sleep(wait.total_seconds() + 1)
        else:
            cool_down(index, now)
    if command == 'report':
        argv += ['--profile', coverage(env)['profile']]
    if command == 'collect-fixture':
        refs = fixture_refs(env.get('FOTMOB_FIXTURES'))
        if not refs:
            raise ValueError('collect-fixture needs at least one fixture ID or match URL')
        argv += ['--fixture', *refs]
    elif command == 'top-up':
        leagues = (env.get('FOTMOB_LEAGUES') or '').strip()  # empty (the schedule) or all: every competition
        keys = league_keys(leagues, allow_all=True) if leagues else []
        if keys and keys != list(league_registry.fotmob_leagues()):
            argv += ['--leagues', ','.join(keys)]
    elif command == 'update-fixtures':
        argv += ['--max-fixtures', str(whole(env.get('FOTMOB_LIMIT'), 'limit', 1, MAX_LIMIT))]
    elif command == 'collect-league':
        keys = league_keys(env.get('FOTMOB_LEAGUES'))
        chosen = seasons(env.get('FOTMOB_SEASONS'))
        if len(keys) != 1 or len(chosen) != 1:
            raise ValueError('collect-league takes exactly one league and one season')
        argv += ['--league', keys[0], '--season', chosen[0],
                 '--limit', str(whole(env.get('FOTMOB_LIMIT'), 'limit', 1, MAX_LEAGUE_LIMIT)),
                 '--profile', coverage(env)['profile']]
        if (env.get('FOTMOB_FINISHED_ONLY') or '').strip().lower() == 'true':
            argv.append('--finished-only')
    elif command == 'collect-upcoming':
        argv += ['--hours', str(whole(env.get('FOTMOB_LIMIT'), 'hours', 1, MAX_HOURS))]
    if force and command in ('collect-fixture', 'collect-league'):
        argv.append('--force')
    argv += ['--data-dir', 'data', '--delay', DELAY_SECONDS, '--jitter', JITTER_SECONDS]
    if command != 'top-up':  # the top-up's budget comes from its plan (fotmob_automation_config.json)
        argv += ['--max-requests', MAX_REQUESTS]
    argv += ['--lookahead-file', LOOKAHEAD_FILE, '--lookahead-hours', LOOKAHEAD_HOURS]
    return argv


def main(argv=None, env=None):
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog='Reads FOTMOB_COMMAND, FOTMOB_FIXTURES, FOTMOB_LIMIT, FOTMOB_FORCE, FOTMOB_LEAGUES, FOTMOB_SEASONS, '
               'FOTMOB_FINISHED_ONLY, FOTMOB_PROFILE and FOTMOB_WAIT_COOL_DOWN from the environment and prints the '
               'collector arguments as JSON.')
    parser.add_argument('--coverage', action='store_true',
                        help="Print the coverage step's profile and whether it fails the run, as JSON.")
    args = parser.parse_args([] if argv is None and env is not None else argv)
    source = os.environ if env is None else env
    try:
        print(json.dumps(coverage(source) if args.coverage else build(source)))
    except ValueError as error:
        print(f'Invalid FotMob workflow input: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
