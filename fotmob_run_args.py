"""Turn the manual FotMob workflow's inputs into one validated collector command line.

The workflow passes its inputs as environment variables (never pasted into the shell), and this module checks
them before anything reaches the collector: a known command, fixture references that are FotMob match IDs or
match-page URLs that name the match ID, at most MAX_FIXTURES fixtures for collect-fixture (MAX_LIMIT for collect-sitemap and
update-fixtures, MAX_LEAGUE_LIMIT matches for collect-league, 1 to MAX_PER_SEASON matches per season for probe) so a
manual run stays small, league keys from league_registry.py (leagues with a confirmed FotMob page) and seasons like
2024/2025, a probe small enough for the request budget, a 1-2 second randomised gap between requests, a request
budget, and a cool-down after the last published collection. Collection commands get the forecast's 24-hour
look-ahead (LOOKAHEAD_FILE) so fixtures that kick off within it are fetched first.

collect-upcoming fetches every match of our competitions kicking off within the next 1 to MAX_HOURS hours (the
limit input) and writes its absence and lineup lists to the prematch captures, within the same budget. While a local
backfill holds ``fotmob_collector/data/backfill.lock`` on main (FotMob step 5), every command is refused and the
reason given. The backfill itself is never a workflow command.

``--coverage`` prints the coverage step's settings instead: the profile (the input, or "backfill" for collect-league
and probe and "current" for every other command) and whether the run fails when it is not met (not after a probe,
whose purpose is to find what is missing).
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import sys

import league_registry

COMMANDS = ('collect-fixture', 'collect-sitemap', 'update-fixtures', 'collect-league', 'probe', 'collect-upcoming',
            'report')
MAX_FIXTURES = 100
MAX_LIMIT = 50
DELAY_SECONDS = '1.0'
JITTER_SECONDS = '1.0'
# Fixtures plus robots.txt, sitemap pages and the collector's own retries.
MAX_REQUESTS = str(MAX_FIXTURES + 50)
# collect-league: matches a run may fetch, leaving room in the budget for robots.txt, the league page (two
# requests when the first season format is not honoured) and retries.
MAX_LEAGUE_LIMIT = int(MAX_REQUESTS) - 10
MAX_PER_SEASON = 5
MAX_HOURS = 48  # collect-upcoming's window
MAX_SEASONS = 6
FIRST_SEASON = 2015  # FotMob's league pages list seasons from 2015/2016
REQUIREMENTS = Path(__file__).resolve().parent/'fotmob_collector'/'football_research'/'coverage_requirements.json'
LEAGUE_PROFILE = 'backfill'   # collect-league and probe
DEFAULT_PROFILE = 'current'   # every other command
LOOKAHEAD_FILE = '../football_output_v2/raw/all_leagues_predictions.csv'
LOOKAHEAD_HOURS = '24'
COOL_DOWN_MINUTES = 10
INDEX = Path(__file__).resolve().parent/'fotmob_collector'/'data'/'index.json'
LOCK = INDEX.parent/'backfill.lock'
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


def probe_requests(n_leagues, n_seasons, per_season):
    """Worst case for a probe run: robots.txt, then per league-season two page requests and the sampled matches."""
    return 1 + n_leagues * n_seasons * (2 + per_season)


def profiles():
    return list(json.loads(REQUIREMENTS.read_text(encoding='utf-8'))['profiles'])


def coverage(env):
    """The coverage step's profile and whether unmet requirements fail the run."""
    command = (env.get('FOTMOB_COMMAND') or '').strip()
    if command not in COMMANDS:
        raise ValueError(f'Unknown command {command!r}; expected one of {", ".join(COMMANDS)}')
    chosen = (env.get('FOTMOB_PROFILE') or '').strip()
    if chosen in ('', 'auto'):
        chosen = LEAGUE_PROFILE if command in ('collect-league', 'probe') else DEFAULT_PROFILE
    if chosen not in profiles():
        raise ValueError(f'Coverage profile must be auto or one of {", ".join(profiles())}; got {chosen[:20]!r}')
    return {'profile': chosen, 'check': command != 'probe'}


def whole(text, name, low, high):
    if not re.fullmatch(r'\d+', str(text or '').strip()):
        raise ValueError(f'{name} must be a whole number')
    value = int(text)
    if not low <= value <= high:
        raise ValueError(f'{name} must be between {low} and {high}')
    return value


def cool_down(index=INDEX, now=None, minutes=COOL_DOWN_MINUTES):
    """Refuse a collection within `minutes` of the last one published (the index's update time)."""
    try:
        stamp = json.loads(Path(index).read_text(encoding='utf-8')).get('updated_at_utc')
        last = datetime.fromisoformat(str(stamp).replace('Z', '+00:00'))
    except (OSError, ValueError, TypeError, AttributeError):
        return
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    wait = last + timedelta(minutes=minutes) - (now or datetime.now(timezone.utc))
    if wait > timedelta(0):
        raise ValueError(f'last FotMob collection was under {minutes} minutes ago; try again in '
                         f'{int(wait.total_seconds() // 60) + 1} minute(s)')


class BackfillLocked(ValueError):
    """A local backfill holds the lock on main: the workflow must not run."""


def backfill_lock(lock=LOCK):
    """Refuse every workflow command while a local backfill's lock file is on main (FotMob step 5)."""
    path = Path(lock)
    if not path.exists():
        return
    try:
        held = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        held = {}
    held = held if isinstance(held, dict) else {}
    raise BackfillLocked(
        f'a local FotMob backfill holds fotmob_collector/data/backfill.lock (started {held.get("started_at_utc")}, '
        f'seasons {", ".join(held.get("seasons") or []) or "?"}); the workflow cannot run until the backfill '
        'finishes and its last publication removes the lock, or the lock is released '
        '(python -m football_research.fotmob_research backfill --release-lock)')


def build(env, index=INDEX, now=None, lock=None):
    """The collector argv (after the module name) for the workflow inputs in `env`."""
    command = (env.get('FOTMOB_COMMAND') or '').strip()
    if command not in COMMANDS:
        raise ValueError(f'Unknown command {command!r}; expected one of {", ".join(COMMANDS)}')
    backfill_lock(Path(index).parent/'backfill.lock' if lock is None else lock)
    force = (env.get('FOTMOB_FORCE') or '').strip().lower() == 'true'
    argv = [command]
    if command != 'report':
        cool_down(index, now)
    if command == 'report':
        argv += ['--profile', coverage(env)['profile']]
    if command == 'collect-fixture':
        refs = fixture_refs(env.get('FOTMOB_FIXTURES'))
        if not refs:
            raise ValueError('collect-fixture needs at least one fixture ID or match URL')
        argv += ['--fixture', *refs]
    elif command == 'collect-sitemap':
        argv += ['--limit', str(whole(env.get('FOTMOB_LIMIT'), 'limit', 1, MAX_LIMIT)),
                 '--sitemap-index', str(whole(env.get('FOTMOB_SITEMAP_INDEX'), 'sitemap index', 1, 10000))]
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
    elif command == 'probe':
        keys = league_keys(env.get('FOTMOB_LEAGUES'), allow_all=True)
        chosen = seasons(env.get('FOTMOB_SEASONS'))
        per_season = whole(env.get('FOTMOB_LIMIT'), 'matches per season', 1, MAX_PER_SEASON)
        needed = probe_requests(len(keys), len(chosen), per_season)
        if needed > int(MAX_REQUESTS):
            raise ValueError(f'This probe could need {needed} requests, over the budget of {MAX_REQUESTS}; '
                             'split it by league (fewer leagues or seasons per run)')
        argv += ['--leagues', ','.join(keys), '--seasons', ','.join(chosen), '--per-season', str(per_season)]
    if force and command in ('collect-fixture', 'collect-sitemap', 'collect-league'):
        argv.append('--force')
    argv += ['--data-dir', 'data', '--delay', DELAY_SECONDS, '--jitter', JITTER_SECONDS, '--max-requests', MAX_REQUESTS,
             '--lookahead-file', LOOKAHEAD_FILE, '--lookahead-hours', LOOKAHEAD_HOURS]
    return argv


def main(argv=None, env=None):
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog='Reads FOTMOB_COMMAND, FOTMOB_FIXTURES, FOTMOB_LIMIT, FOTMOB_SITEMAP_INDEX, FOTMOB_FORCE, FOTMOB_LEAGUES, '
               'FOTMOB_SEASONS, FOTMOB_FINISHED_ONLY and FOTMOB_PROFILE from the environment and prints the collector '
               'arguments as JSON.')
    parser.add_argument('--coverage', action='store_true',
                        help="Print the coverage step's profile and whether it fails the run, as JSON.")
    args = parser.parse_args([] if argv is None and env is not None else argv)
    source = os.environ if env is None else env
    try:
        print(json.dumps(coverage(source) if args.coverage else build(source)))
    except BackfillLocked as error:
        print(f'FotMob workflow refused: {error}', file=sys.stderr)
        return 2
    except ValueError as error:
        print(f'Invalid FotMob workflow input: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
