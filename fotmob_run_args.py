"""Turn the manual FotMob workflow's inputs into one validated collector command line.

The workflow passes its inputs as environment variables (never pasted into the shell), and this module checks
them before anything reaches the collector: a known command, fixture references that are FotMob match IDs or
match-page URLs, at most MAX_FIXTURES fixtures for collect-fixture (MAX_LIMIT for the other commands) so a manual
run stays small, a 1-2 second randomised gap between requests, a request budget, and a cool-down after the last
published collection. Collection commands get the forecast's 24-hour look-ahead (LOOKAHEAD_FILE) so fixtures that
kick off within it are fetched first.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import sys

COMMANDS = ('collect-fixture', 'collect-sitemap', 'update-fixtures', 'report')
MAX_FIXTURES = 100
MAX_LIMIT = 50
DELAY_SECONDS = '1.0'
JITTER_SECONDS = '1.0'
# Fixtures plus robots.txt, sitemap pages and the collector's own retries.
MAX_REQUESTS = str(MAX_FIXTURES + 50)
LOOKAHEAD_FILE = '../football_output_v2/raw/all_leagues_predictions.csv'
LOOKAHEAD_HOURS = '24'
COOL_DOWN_MINUTES = 10
INDEX = Path(__file__).resolve().parent/'fobmob collector'/'data'/'index.json'
_ID = re.compile(r'^\d{4,12}$')
_URL = re.compile(r'^https://www\.fotmob\.com/(?:[a-z]{2}(?:-[A-Za-z]{2})?/)?matches/[A-Za-z0-9-]+/[A-Za-z0-9#-]+$')


def fixture_refs(text):
    refs = [token for token in re.split(r'[\s,]+', text or '') if token]
    bad = [ref for ref in refs if not (_ID.match(ref) or _URL.match(ref))]
    if bad:
        raise ValueError(f'Not a FotMob match ID or match URL: {", ".join(bad[:5])}')
    if len(refs) > MAX_FIXTURES:
        raise ValueError(f'{len(refs)} fixtures given; at most {MAX_FIXTURES} per run')
    return list(dict.fromkeys(refs))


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


def build(env, index=INDEX, now=None):
    """The collector argv (after the module name) for the workflow inputs in `env`."""
    command = (env.get('FOTMOB_COMMAND') or '').strip()
    if command not in COMMANDS:
        raise ValueError(f'Unknown command {command!r}; expected one of {", ".join(COMMANDS)}')
    force = (env.get('FOTMOB_FORCE') or '').strip().lower() == 'true'
    argv = [command]
    if command != 'report':
        cool_down(index, now)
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
    if force and command in ('collect-fixture', 'collect-sitemap'):
        argv.append('--force')
    argv += ['--data-dir', 'data', '--delay', DELAY_SECONDS, '--jitter', JITTER_SECONDS, '--max-requests', MAX_REQUESTS,
             '--lookahead-file', LOOKAHEAD_FILE, '--lookahead-hours', LOOKAHEAD_HOURS]
    return argv


def main(argv=None, env=None):
    argparse.ArgumentParser(description=__doc__.splitlines()[0],
                            epilog='Reads FOTMOB_COMMAND, FOTMOB_FIXTURES, FOTMOB_LIMIT, FOTMOB_SITEMAP_INDEX and '
                                   'FOTMOB_FORCE from the environment and prints the collector arguments as JSON.'
                            ).parse_args([] if argv is None and env is not None else argv)
    try:
        print(json.dumps(build(os.environ if env is None else env)))
    except ValueError as error:
        print(f'Invalid FotMob workflow input: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
