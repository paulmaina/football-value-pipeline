"""Turn the manual FotMob workflow's inputs into one validated collector command line.

The workflow passes its inputs as environment variables (never pasted into the shell), and this module checks
them before anything reaches the collector: a known command, fixture references that are FotMob match IDs or
match-page URLs, and at most MAX_FIXTURES fixtures a run so a manual run stays small.
"""
import argparse
import json
import os
import re
import sys

COMMANDS = ('collect-fixture', 'collect-sitemap', 'update-fixtures', 'report')
MAX_FIXTURES = 50
DELAY_SECONDS = '2.0'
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


def build(env):
    """The collector argv (after the module name) for the workflow inputs in `env`."""
    command = (env.get('FOTMOB_COMMAND') or '').strip()
    if command not in COMMANDS:
        raise ValueError(f'Unknown command {command!r}; expected one of {", ".join(COMMANDS)}')
    force = (env.get('FOTMOB_FORCE') or '').strip().lower() == 'true'
    argv = [command]
    if command == 'collect-fixture':
        refs = fixture_refs(env.get('FOTMOB_FIXTURES'))
        if not refs:
            raise ValueError('collect-fixture needs at least one fixture ID or match URL')
        argv += ['--fixture', *refs]
    elif command == 'collect-sitemap':
        argv += ['--limit', str(whole(env.get('FOTMOB_LIMIT'), 'limit', 1, MAX_FIXTURES)),
                 '--sitemap-index', str(whole(env.get('FOTMOB_SITEMAP_INDEX'), 'sitemap index', 1, 10000))]
    elif command == 'update-fixtures':
        argv += ['--max-fixtures', str(whole(env.get('FOTMOB_LIMIT'), 'limit', 1, MAX_FIXTURES))]
    if force and command in ('collect-fixture', 'collect-sitemap'):
        argv.append('--force')
    argv += ['--data-dir', 'data', '--delay', DELAY_SECONDS]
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
