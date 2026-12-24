"""Date-precision Süper Lig settlement from keyless Football-Data.co.uk T1 CSVs.

Never invent a UTC kickoff from the CSV's unzoned Time column. Results match
reviewed team aliases and the exact UTC match date of the frozen forecast.
Missing/shifted dates remain unverified. Retain downloaded bytes for replay.

FotMob fallback (Paul, 20 Dec 2026; docs/plan.md Decisions, "Süper Lig results from FotMob when the CSV is late"):
Football-Data.co.uk publishes the T1 CSV days late, so a match it does not list yet is taken from the FotMob
collector's stored match (fotmob_collector/data/normalized/fotmob/SuperLig/<season>/<id>.json.gz) when that match
is finished, not cancelled and full time, its kickoff's UTC date is the archived kickoff's, and both FotMob team IDs
map to pipeline names in fotmob_collector/fotmob_team_aliases.json (no name matching, no guessing). The fields used
are retained as their own evidence bytes (performance/result_sources/T1-fotmob/<season>/<sha256>.json) and replayed
like the CSV's. The record has the CSV's identity (match_id), so once the CSV lists the match its record replaces
the FotMob one, and a FotMob record never replaces a CSV one (performance_tracking.collect_results).

Awarded results (Paul, 24 Dec 2026; docs/plan.md Decisions, "Awarded Turkish matches stay ungraded"): the CSV lists a match
that was abandoned or never played with its awarded score, as if it had finished. Pinnacle refunds such a bet and never uses
the awarded score, so no pick is graded on it. Only its half-time score and statistics are blank (played). FotMob calls it
"Awarded win", not "Full-Time", so the fallback refuses it too. Grading only: the training files keep the row.
"""
from __future__ import annotations

from datetime import date
from functools import lru_cache
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re

import requests

from match_scores import valid_goals
from refresh_training_data import inspect_csv, season_code, URL

SOURCE = 'football-data.co.uk/T1'
FOTMOB_SOURCE = 'fotmob/SuperLig'
CODE = 'T1'
FOTMOB_DATA = Path('fotmob_collector')/'data'/'normalized'/'fotmob'/'SuperLig'
FOTMOB_ALIASES = Path(__file__).with_name('fotmob_collector')/'fotmob_team_aliases.json'
FOTMOB_URL = 'https://www.fotmob.com/match/{}'
HALF_TIME = ('HTHG', 'HTAG')
STATISTICS = ('HS', 'AS', 'HST', 'AST', 'HF', 'AF', 'HC', 'AC', 'HY', 'AY', 'HR', 'AR')


@lru_cache(maxsize=1)
def _aliases():
    from football_value_pipeline_v2_standalone import canonical_team_key
    aliases = json.loads(Path(__file__).with_name('bbs_team_aliases.json').read_text(encoding='utf-8'))['SuperLig']
    mapped = {canonical_team_key(k): v for k, v in aliases.items()}
    return mapped


def team_key(name):
    from football_value_pipeline_v2_standalone import canonical_team_key
    key = canonical_team_key(name)
    return canonical_team_key(_aliases().get(key, name))


def match_id(day, home, away):
    identity = '|'.join((CODE, day, team_key(home), team_key(away)))
    return 't1-' + hashlib.sha256(identity.encode()).hexdigest()[:24]


def source_url(year):
    return URL.format(season=season_code(year), division=CODE)


def evidence_path(root, year, digest):
    return Path(root)/'performance'/'result_sources'/'T1'/str(year)/(digest+'.csv')


def played(row):
    """False for an awarded result: a full-time score without a half-time score and without a single statistic. In the
    six seasons to 2026/27 a row has both or neither, and the 31 with neither are all awarded results."""
    return any((row.get(column) or '').strip() for column in HALF_TIME + STATISTICS)


def parse_results(content, year, clock):
    # Shared training validator rejects partial/invalid scores, wrong divisions,
    # future/wrong-season dates, duplicate fixtures and contradictory FTRs.
    reader = csv.DictReader(io.StringIO(content.decode('utf-8-sig', errors='replace')))
    if not {'Div', 'FTR'}.issubset(reader.fieldnames or []):
        raise ValueError('Missing T1 division/result columns')
    if not {*HALF_TIME, 'HS', 'AS'}.issubset(reader.fieldnames):
        raise ValueError('Missing T1 half-time or statistics columns: awarded results cannot be told apart')
    matches = inspect_csv(content, CODE, year, clock)
    # inspect_csv keeps the scored rows, in the file's order.
    was_played = [played(row) for row in reader if row['FTHG'] or row['FTAG']]
    digest = hashlib.sha256(content).hexdigest()
    records, identities = [], set()
    for ((day, home, away), (hg, ag)), counts in zip(matches.items(), was_played, strict=True):
        identity = match_id(day, home, away)
        if identity in identities or not team_key(home) or team_key(home) == team_key(away):
            raise ValueError('Ambiguous canonical T1 team identity')
        identities.add(identity)
        if not counts:
            continue
        records.append({'match_id': identity, 'league_code': CODE,
            'match_date': day, 'date_precision': 'UTC_DATE_ONLY',
            'home_team': home, 'away_team': away,
            'home_goals': hg, 'away_goals': ag,
            'source': SOURCE, 'source_status': 'FINISHED', 'source_duration': 'REGULAR',
            'source_url': source_url(year), 'source_season_start': year,
            'source_sha256': digest})
    return records


def verified(record):
    """Strict, source-scoped cache contract; full evidence replay is below."""
    try:
        year = record['source_season_start']
        day = date.fromisoformat(record['match_date'])
        goals = valid_goals({'home': record['home_goals'], 'away': record['away_goals']})
        return (type(year) is int and 2000 <= year <= 2100
            and date(year, 7, 1) <= day < date(year+1, 7, 1)
            and record.get('league_code') == CODE
            and record.get('source_status') == 'FINISHED' and record.get('source_duration') == 'REGULAR'
            and record.get('date_precision') == 'UTC_DATE_ONLY' and goals is not None
            and ((record.get('source') == SOURCE and record.get('source_url') == source_url(year))
                 or (record.get('source') == FOTMOB_SOURCE
                     and bool(re.fullmatch(r'https://www\.fotmob\.com/match/[0-9]+', record.get('source_url', '')))))
            and bool(re.fullmatch('[0-9a-f]{64}', record.get('source_sha256', '')))
            and isinstance(record['home_team'], str) and isinstance(record['away_team'], str)
            and bool(team_key(record['home_team']))
            and team_key(record['home_team']) != team_key(record['away_team'])
            and record.get('match_id') == match_id(record['match_date'], record['home_team'], record['away_team']))
    except (KeyError, TypeError, ValueError):
        return False


def validate_evidence(root, record, clock, *, evidence_cache=None):
    if not verified(record):
        raise ValueError('T1 result is not verified finished')
    if record['source'] == FOTMOB_SOURCE:
        path = fotmob_evidence_path(root, record['source_season_start'], record['source_sha256'])
        if not path.is_file() or path.is_symlink():
            raise ValueError('Missing T1 FotMob result evidence')
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != record['source_sha256']:
            raise ValueError('T1 FotMob result evidence checksum differs')
        expected = fotmob_record(json.loads(content.decode('utf-8')), record['source_season_start'])
        if any(record.get(k) != v for k, v in expected.items()):
            raise ValueError('T1 result differs from source evidence')
        return
    path = evidence_path(root, record['source_season_start'], record['source_sha256'])
    cache = {} if evidence_cache is None else evidence_cache
    if path not in cache:
        if not path.is_file() or path.is_symlink():
            raise ValueError('Missing T1 result-source evidence')
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != record['source_sha256']:
            raise ValueError('T1 result-source checksum differs')
        cache[path] = {r['match_id']: r for r in parse_results(content, record['source_season_start'], clock)}
    expected = cache[path].get(record['match_id'])
    if expected is None or any(record.get(k) != v for k, v in expected.items()):
        raise ValueError('T1 result differs from source evidence')


def fetch_results(root, dates, clock, *, session=None):
    """One bounded keyless request per needed season; never trust checkout mtime."""
    get = session.get if session is not None else requests.get
    years = sorted({d.year if d.month >= 7 else d.year-1 for d in dates})
    records = []
    for year in years:
        response = get(source_url(year), headers={'Cache-Control': 'no-cache',
            'User-Agent': 'football-value-pipeline/results'}, timeout=30)
        response.raise_for_status()
        content = response.content
        if len(content) > 10_000_000:
            raise ValueError('T1 results exceed size limit')
        parsed = parse_results(content, year, clock)
        digest = hashlib.sha256(content).hexdigest()
        path = evidence_path(root, year, digest)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.read_bytes() != content:
            raise ValueError('T1 result-source evidence conflict')
        if not path.exists():
            path.write_bytes(content)
        records.extend(parsed)
    return records


def fixture_match(row, records):
    from performance_tracking import utc
    when = utc(row.get('kickoff_utc'))
    if when is None:
        return None, 'INVALID_FIXTURE'
    candidates = [r for r in records if verified(r)
        and r['match_date'] == when.date().isoformat()
        and team_key(row.get('home_team', '')) == team_key(r['home_team'])
        and team_key(row.get('away_team', '')) == team_key(r['away_team'])]
    if len(candidates) > 1:
        return None, 'AMBIGUOUS_FIXTURE'
    return (candidates[0], 'VERIFIED_FINISHED') if candidates else (None, 'UNVERIFIED_FIXTURE_OR_RESULT')


def fotmob_evidence_path(root, year, digest):
    return Path(root)/'performance'/'result_sources'/'T1-fotmob'/str(year)/(digest+'.json')


def evidence_bytes(evidence):
    return (json.dumps(evidence, sort_keys=True, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')


def fotmob_record(evidence, year):
    """The T1 result record the retained FotMob evidence stands for."""
    day = evidence['kickoff_utc'][:10]
    return {'match_id': match_id(day, evidence['home_team'], evidence['away_team']), 'league_code': CODE,
            'match_date': day, 'date_precision': 'UTC_DATE_ONLY',
            'home_team': evidence['home_team'], 'away_team': evidence['away_team'],
            'home_goals': evidence['home_goals'], 'away_goals': evidence['away_goals'],
            'source': FOTMOB_SOURCE, 'source_status': 'FINISHED', 'source_duration': 'REGULAR',
            'source_url': FOTMOB_URL.format(evidence['fotmob_match_id']), 'source_season_start': year,
            'source_sha256': hashlib.sha256(evidence_bytes(evidence)).hexdigest()}


@lru_cache(maxsize=4)
def _fotmob_names(path=FOTMOB_ALIASES):
    leagues = json.loads(Path(path).read_text(encoding='utf-8'))['leagues']
    return {str(k): v['pipeline_name'] for k, v in leagues.get('SuperLig', {}).items() if v.get('pipeline_name')}


def fotmob_evidence(match, names):
    """The fields a finished, full-time FotMob match is graded by, or None when it cannot be used."""
    status, teams = match.get('kickoff_and_status') or {}, match.get('teams') or {}
    score = re.fullmatch(r'\s*([0-9]+)\s*-\s*([0-9]+)\s*', str(status.get('score_str') or ''))
    home = names.get(str((teams.get('home') or {}).get('team_id')))
    away = names.get(str((teams.get('away') or {}).get('team_id')))
    kickoff = str(status.get('kickoff_utc') or '')
    if (status.get('finished') is not True or status.get('cancelled') is not False
            or status.get('status_text') != 'Full-Time' or not score or not home or not away
            or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T.*', kickoff) or team_key(home) == team_key(away)):
        return None
    return {'fotmob_match_id': str(match.get('fixture_id')), 'kickoff_utc': kickoff,
            'home_team': home, 'away_team': away,
            'home_goals': int(score.group(1)), 'away_goals': int(score.group(2)),
            'status_text': 'Full-Time'}


def fotmob_results(root, dates, clock, *, known=(), data_dir=None, aliases=FOTMOB_ALIASES):
    """FotMob records for the archived kickoff dates the CSV does not have yet (match_id not in `known`).

    Reads only stored matches (no request); retains each used match's evidence bytes."""
    from datetime import timedelta
    from performance_tracking import utc
    data = Path(data_dir) if data_dir is not None else Path(root).parent/FOTMOB_DATA
    wanted = {d.date().isoformat() for d in dates}
    seasons = sorted({d.year if d.month >= 7 else d.year-1 for d in dates})
    names, known, records = _fotmob_names(aliases), set(known), []
    for year in seasons:
        folder = data/f'{year}-{year+1}'
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob('*.json.gz')):
            try:
                match = json.loads(gzip.decompress(path.read_bytes()).decode('utf-8'))
            except (OSError, ValueError):
                continue
            evidence = fotmob_evidence(match, names)
            kick = utc(evidence['kickoff_utc']) if evidence else None
            if kick is None or kick.date().isoformat() not in wanted or kick > clock - timedelta(hours=2):
                continue
            content = evidence_bytes(evidence)
            record = fotmob_record(evidence, year)
            if record['match_id'] in known:
                continue
            target = fotmob_evidence_path(root, year, record['source_sha256'])
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(content)
            known.add(record['match_id'])
            records.append(record)
    return records
