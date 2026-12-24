"""Offline Europa data reconciliation and predeclared experimental validation.

No production league registration, quote requests, shortlist entries or model
cache writes. Source files and row-level outputs stay outside the repository.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def key(text):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', text.casefold())
                           if not unicodedata.combining(c)).split())


def team_resolver(aliases):
    table = {}
    for source, target in aliases.items():
        if key(source) in table and table[key(source)] != key(target):
            raise ValueError('Conflicting aliases')
        table[key(source)] = key(target)
    if any(v in table and table[v] != v for v in table.values()):
        raise ValueError('Alias chains are not allowed')
    return lambda name: table.get(key(name), key(name))


def pair_score(value):
    if not re.fullmatch(r'\d+\s*-\s*\d+', value):
        raise ValueError('Invalid score')
    result = tuple(int(x.strip()) for x in value.split('-'))
    if max(result) > 30:
        raise ValueError('Implausible score')
    return result


def parse_openfootball(text, year, resolve):
    """Interpret the explicit AET (regulation, half-time) notation only."""
    if not text.startswith(f'= UEFA Europa League {year}/{str(year+1)[-2:]}'):
        raise ValueError('Wrong competition/season header')
    expected = re.search(r'^# Matches\s+(\d+)', text, re.M)
    stage = date = None
    rows = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.startswith('▪ '):
            stage = line[2:].strip()
        d = re.fullmatch(r'\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) ([A-Z][a-z]{2}) (\d{1,2})(?: (\d{4}))?\s*', line)
        if d:
            month = datetime.strptime(d[1], '%b').month
            actual_year = year if month >= 7 else year + 1
            if d[3] and int(d[3]) != actual_year:
                raise ValueError('Date contradicts declared season')
            date = datetime(actual_year, month, int(d[2])).date().isoformat()
        m = re.fullmatch(r'\s*(?:\d{2}:\d{2}\s+)?(.+?)\s+\([A-Z]{3}\)\s+v\s+(.+?)\s+\([A-Z]{3}\)\s+(.+?)\s*', line)
        if not m:
            if ' v ' in line:
                raise ValueError(f'Unparsed match at line {line_no}')
            continue
        if not date or not stage:
            raise ValueError('Match lacks date/stage')
        score_text = m[3]
        if 'a.e.t.' in score_text:
            s = re.fullmatch(r'(?:(\d+-\d+) pen\. )?(\d+-\d+) a\.e\.t\. \((\d+-\d+), (\d+-\d+)\)', score_text)
            if not s:
                raise ValueError('Ambiguous extra-time notation')
            reported, regulation, halftime = (pair_score(s[i]) for i in (2, 3, 4))
            if any(h > r or r > f for h, r, f in zip(halftime, regulation, reported)):
                raise ValueError('Inconsistent period scores')
            duration = 'AET_PEN' if s[1] else 'AET'
        else:
            s = re.fullmatch(r'(\d+-\d+)(?: \((\d+-\d+)\))?', score_text)
            if not s:
                raise ValueError('Ambiguous regular score')
            regulation = reported = pair_score(s[1])
            duration = 'REGULAR'
        rows.append({'date': date, 'home': resolve(m[1]), 'away': resolve(m[2]),
                     'regulation': regulation, 'reported': reported, 'duration': duration,
                     'stage': stage, 'source_line': line_no})
    if not expected or len(rows) != int(expected[1]):
        raise ValueError('Parsed count does not match header')
    require_unique(rows)
    return rows


def identity(row):
    return row['date'], row['home'], row['away']


def require_unique(rows):
    ids = [identity(x) for x in rows]
    if len(ids) != len(set(ids)) or any(x['home'] == x['away'] for x in rows):
        raise ValueError('Duplicate or self fixture')


def fixture_rows(path, year, resolve):
    import csv
    result = []
    for row in csv.DictReader(Path(path).read_text(encoding='utf-8-sig').splitlines()):
        if not row['Result'].strip():
            continue
        date = datetime.strptime(row['Date'], '%d/%m/%Y %H:%M').date()
        if not datetime(year, 7, 1).date() <= date < datetime(year+1, 7, 1).date():
            raise ValueError('Fixture outside season')
        result.append({'date': date.isoformat(), 'home': resolve(row['Home Team']),
                       'away': resolve(row['Away Team']), 'reported': pair_score(row['Result']),
                       'stage': row['Round Number']})
    require_unique(result)
    return result


class MatchLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.current = [dict(attrs).get('href', ''), '']

    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data

    def handle_endtag(self, tag):
        if tag == 'a' and self.current is not None:
            self.links.append(self.current)
            self.current = None


def uefa_scores(html, resolve):
    parser = MatchLinks()
    parser.feed(html)
    rows = []
    seen = set()
    for url, label in parser.links:
        match = re.search(r'/uefaeuropaleague/match/(\d+)', url)
        s = re.fullmatch(r'(.+?) (\d+)-(\d+) (.+?)(?: \((.*)\))?', label.strip().replace('\ufeff', ''))
        if not match or not s or match[1] in seen:
            continue
        seen.add(match[1])
        rows.append({'home': resolve(s[1]), 'away': resolve(s[4]),
                     'reported': (int(s[2]), int(s[3])), 'aet': 'aet' in (s[5] or '').lower(),
                     'match_id': match[1], 'url': url})
    return rows


def reconcile(source_dir, aliases, reviews, *, official_rows=None):
    resolve = team_resolver(aliases)
    source_dir = Path(source_dir)
    history, evidence, corrections, identity_corrections = [], {}, [], []
    for year in (2022, 2023, 2024):
        of = parse_openfootball((source_dir/f'openfootball-{year}.txt').read_text(encoding='utf-8'), year, resolve)
        fd = fixture_rows(source_dir/f'fixture-{year}.csv', year, resolve)
        for row in fd:
            for review in reviews.get('_identity_reviews', []):
                if identity(row) == (review['date'], resolve(review['home']), resolve(review['wrong_away'])):
                    if list(row['reported']) != review['reported']:
                        raise ValueError('Identity correction no longer matches source score')
                    row['away'] = resolve(review['correct_away'])
                    identity_corrections.append(review)
        require_unique(fd)
        lookup = {identity(x): x for x in of}
        if set(lookup) != {identity(x) for x in fd}:
            raise ValueError(f'Unmatched historical identities in {year}')
        for row in fd:
            other = lookup[identity(row)]
            if row['reported'] != other['reported']:
                raise ValueError(f'Unresolved reported-score conflict in {year}')
            if row['reported'] != other['regulation']:
                corrections.append({'season': year, 'date': row['date'], 'home': row['home'],
                                    'away': row['away'], 'reported': row['reported'],
                                    'regulation': other['regulation'], 'evidence': 'OpenFootball explicit periods'})
            history.append({**other, 'season': year, 'source': 'OpenFootball, reconciled to Fixture Download'})
        evidence[str(year)] = {'rows': len(of), 'cross_source_agreements': len(fd),
                               'aet_matches': sum(x['duration'] != 'REGULAR' for x in of)}
    # UEFA article identifies AET matches; all such rows require a separately
    # reviewed official report. Pair matches are admitted only when unique.
    fd = fixture_rows(source_dir/'fixture-2025.csv', 2025, resolve)
    official = official_rows if official_rows is not None else uefa_scores((source_dir/'uefa-2025.html').read_text(encoding='utf-8'), resolve)
    if len(fd) != 189 or len(official) != 189:
        raise ValueError('Incomplete 2025/26 season')
    if {x['match_id'] for x in official if x['aet']} != {k for k in reviews if k.isdigit()}:
        raise ValueError('UEFA extra-time flags differ from the reviewed match set')
    official = [{**row, 'reported': tuple(row['reported'])} for row in official]
    by_pair = defaultdict(list)
    for row in official:
        by_pair[(row['home'], row['away'])].append(row)
    for row in fd:
        matches = [x for x in by_pair[(row['home'], row['away'])] if x['reported'] == row['reported']]
        if len(matches) != 1:
            raise ValueError('Ambiguous or conflicting UEFA match identity')
        match = matches[0]
        review = reviews.get(match['match_id'])
        if match['aet']:
            if not review or tuple(review['reported']) != row['reported'] or review['date'] != row['date']:
                raise ValueError('Extra-time match lacks reviewed regulation score')
            regulation = tuple(review['regulation'])
            if any(r > f or r < 0 for r, f in zip(regulation, row['reported'])):
                raise ValueError('Invalid reviewed regulation score')
        else:
            regulation = row['reported']
        if regulation != row['reported']:
            corrections.append({'season': 2025, 'date': row['date'], 'home': row['home'],
                                'away': row['away'], 'reported': row['reported'],
                                'regulation': regulation, 'evidence': review['url']})
        history.append({**row, 'regulation': regulation, 'duration': 'AET_REVIEWED' if match['aet'] else 'REGULAR',
                        'season': 2025, 'source': match['url']})
    evidence['2025'] = {'rows': len(fd), 'uefa_reported_score_agreements': len(fd),
                         'aet_matches': sum(x['aet'] for x in official),
                         'identity_limit': 'UEFA date not parsed; unique home/away/reported-score links use Fixture Download dates'}
    require_unique(history)
    return sorted(history, key=identity), {'seasons': evidence, 'regulation_corrections': corrections,
                                          'identity_corrections': identity_corrections}


def league_phase(stage):
    """Fixture Download numbers the league-phase rounds; the knockout rounds have names."""
    return str(stage or '').strip().isdigit()


def current_fixtures(path, year, resolve):
    """The season's first match date, its finished matches and the ones left out, from Fixture Download.

    fixture_rows stops on any bad row, which suits the completed seasons. In the season being played a bad row
    leaves out its own match only."""
    import csv
    reader = csv.DictReader(Path(path).read_text(encoding='utf-8-sig').splitlines())
    if not {'Date', 'Home Team', 'Away Team', 'Result', 'Round Number'} <= set(reader.fieldnames or ()):
        raise ValueError('Fixture Download columns changed')
    first, finished, left_out = None, [], []
    for row in reader:
        date, played = None, (row['Result'] or '').strip()
        home, away = resolve(row['Home Team'] or ''), resolve(row['Away Team'] or '')
        try:
            date = datetime.strptime(row['Date'] or '', '%d/%m/%Y %H:%M').date()
            if not datetime(year, 7, 1).date() <= date < datetime(year+1, 7, 1).date():
                raise ValueError('date outside the season')
            first = min(first or date, date)
            if not played:
                continue
            if not home or not away or home == away:
                raise ValueError('team names missing')
            finished.append({'date': date.isoformat(), 'home': home, 'away': away,
                             'reported': pair_score(played), 'stage': (row['Round Number'] or '').strip()})
        except ValueError as exc:
            if played:
                left_out.append({'date': date and date.isoformat(), 'home': home, 'away': away,
                                 'reason': f'Fixture Download row cannot be used: {exc}'})
    return first and first.isoformat(), finished, left_out


def fotmob_matches(folder, resolve):
    """identity -> the stored, finished FotMob matches of one season (stored files only; no request)."""
    import gzip
    names = json.loads((ROOT/'fotmob_collector/fotmob_team_aliases.json').read_text(encoding='utf-8'))['leagues']['UEL']
    names = {str(k): resolve(v['pipeline_name']) for k, v in names.items() if v.get('pipeline_name')}
    out = defaultdict(list)
    for path in sorted(Path(folder).glob('*.json.gz')):
        try:
            match = json.loads(gzip.decompress(path.read_bytes()).decode('utf-8'))
            status = match['kickoff_and_status']
            home, away = (names.get(str(match['teams'][side]['team_id'])) for side in ('home', 'away'))
        except (OSError, EOFError, ValueError, KeyError, TypeError):
            continue
        if status.get('finished') is True and not status.get('cancelled') and home and away:
            out[(str(status.get('kickoff_utc'))[:10], home, away)].append(match)
    return out


def ninety_minutes(row, matches, first_leg):
    """(score after 90 minutes, how the match ended) of a knockout match that could have gone to extra time.

    Both result sources give the final score, extra time included. FotMob's stored record of the same match says
    how it ended, and lists the goals: those up to minute 90 (added time is kept apart as 90+n) are the score after
    90 minutes. It must add up to the final score, and a match that went to extra time must have been level then,
    over the two legs or on the day of the final. Raises ValueError with the reason when it cannot be confirmed."""
    if len(matches) != 1:
        raise ValueError('no stored FotMob match' if not matches else 'more than one stored FotMob match')
    status = matches[0]['kickoff_and_status']
    ended = str(status.get('status_text') or '')
    try:
        final = pair_score(str(status.get('score_str') or '').strip())
    except ValueError:
        raise ValueError('FotMob has no final score') from None
    if final != row['reported']:
        raise ValueError('FotMob has another final score')
    if ended == 'Full-Time':
        return final, 'REGULAR'
    duration = 'AET' if ended == 'After extra time' else 'AET_PEN' if ended.startswith('Pen') else None
    if duration is None:
        raise ValueError(f'FotMob does not say how the match ended ({ended or "nothing recorded"})')
    events = ((matches[0].get('additional_match_data') or {}).get('events') or {}).get('events') or []
    goals = [e for e in events if e.get('type') == 'Goal' and not e.get('isPenaltyShootoutEvent')]
    if any(type(e.get('time')) is not int or type(e.get('isHome')) is not bool for e in goals):
        raise ValueError('a FotMob goal has no minute or team')
    total = tuple(sum(e['isHome'] is side for e in goals) for side in (True, False))
    score = tuple(sum(e['isHome'] is side and e['time'] <= 90 for e in goals) for side in (True, False))
    if total != final:
        raise ValueError('the FotMob goals do not add up to the final score')
    before = first_leg['regulation'] if first_leg else (0, 0)  # the first leg had the two sides the other way round
    if (first_leg or row['stage'] == 'Final') and score[0]+before[1] != score[1]+before[0]:
        raise ValueError('not level after 90 minutes, yet extra time was played')
    return score, duration


def audit_cornerflick(source_dir, resolve, now, fotmob_dir=None, year=None):
    """The season being played: the matches Cornerflick and Fixture Download agree on, with 90-minute scores.

    `year` is the one the season starts in, by default from `now` (a season begins on 1 July). Fixture Download has a file
    for each season. Cornerflick has one address that moves on to the new season at some point in the summer: its matches
    before 1 July are the old season's and are passed over.

    Both sources must have the match finished with the same final score. That is the 90-minute score in the league
    phase and in first legs, which have no extra time; second legs, the final and any round whose name is not
    recognised need FotMob's stored record too (ninety_minutes). A match that fails is left out on its own, with
    the reason (`left_out`); the rest still count. Only a fault of a whole source stops the refresh: the wrong
    competition, a count that does not reconcile, or more disagreements than a few late results explain."""
    source_dir = Path(source_dir)
    year = year or (now.year if now.month >= 7 else now.year-1)
    payload = json.loads((source_dir/'cornerflick.json').read_text(encoding='utf-8'))
    if payload.get('competition', {}).get('slug') != 'europa-league':
        raise ValueError('Wrong Cornerflick competition')
    if payload.get('meta', {}).get('match_count') != len(payload['matches']):
        raise ValueError('Cornerflick count does not reconcile')
    first, expected, left_out = current_fixtures(source_dir/f'fixture-{year}.csv', year, resolve)

    def leave_out(row, reason):
        left_out.append({'date': row.get('date'), 'home': row.get('home'), 'away': row.get('away'), 'reason': reason})

    def once(rows, source):
        """Each match once, and the ones a source lists with more than one score."""
        scores = defaultdict(set)
        for r in rows:
            scores[identity(r)].add(r['reported'])
        twice = {i for i, found in scores.items() if len(found) > 1}
        for ident in sorted(twice):
            leave_out(dict(zip(('date', 'home', 'away'), ident)), f'listed with more than one score at {source}')
        return {identity(r): r for r in rows if identity(r) not in twice}, twice

    fd, repeated = once(expected, 'Fixture Download')
    rows, qualifying = [], 0
    for x in payload['matches']:
        row = {'home': resolve(str(x.get('home_team') or '')), 'away': resolve(str(x.get('away_team') or ''))}
        labelled = bool(re.fullmatch(r'League Stage - \d+', str(x.get('round') or '')))
        try:
            stamp = datetime.fromisoformat(x['kickoff_at'])
            if stamp.tzinfo is None:
                raise ValueError
            stamp = stamp.astimezone(timezone.utc)
            if stamp < datetime(year, 7, 1, tzinfo=timezone.utc):
                continue  # last season's
        except (KeyError, TypeError, ValueError):
            if labelled:
                leave_out(row, 'Cornerflick has no usable kick-off time')
            else:
                qualifying += 1  # undated and unlabelled: if it was a knockout match, Fixture Download still lists it
            continue
        row['date'] = stamp.date().isoformat()
        # Cornerflick may leave a knockout round unlabelled, as it does the qualifying rounds, which Fixture Download
        # never lists. They are over before the league phase starts, so the date tells the two apart.
        if not labelled and identity(row) not in fd and (first is None or row['date'] < first):
            qualifying += 1
            continue
        if x.get('status') != 'finished' and identity(row) not in fd:
            continue  # finished at neither source
        score = (x.get('home_score'), x.get('away_score'))
        if x.get('status') != 'finished' or stamp >= now:
            leave_out(row, 'Cornerflick does not have it finished, or dates it in the future')
        elif any(type(g) is not int or not 0 <= g <= 30 for g in score):
            leave_out(row, 'Cornerflick has no usable score')
        elif not row['home'] or not row['away'] or row['home'] == row['away']:
            leave_out(row, 'Cornerflick has no team names')
        else:
            rows.append({**{k: row[k] for k in ('date', 'home', 'away')}, 'reported': score, 'labelled': labelled})
    listed, twice = once(rows, 'Cornerflick')
    conflicts, unverified, agreed = [], [], []
    for ident, row in listed.items():
        if ident not in fd:
            if ident not in repeated:
                unverified.append(ident)
                leave_out(row, 'finished at Cornerflick only')
        elif row['reported'] != fd[ident]['reported']:
            conflicts.append(ident)
            leave_out(row, 'the two sources have different scores: Cornerflick %d-%d, Fixture Download %d-%d'
                      % (*row['reported'], *fd[ident]['reported']))
        else:
            agreed.append({**fd[ident]})
    seen = {(x['date'], x['home'], x['away']) for x in left_out}
    missing = set(fd) - set(listed) - twice
    for ident in sorted(missing - seen):
        leave_out(fd[ident], 'finished at Fixture Download only')
    disagreements = len(left_out)
    allowed = max(3, len(set(fd) | set(listed)) // 10)

    verified, unconfirmed, stored, knockouts = [], 0, None, {}
    for row in sorted(agreed, key=identity):
        stage, regulation, duration, source = row['stage'], row['reported'], 'REGULAR', 'Cornerflick + Fixture Download'
        if not league_phase(stage) and not re.search(r'\bGame 1$', stage):
            if stored is None:
                stored = fotmob_matches(fotmob_dir, resolve) if fotmob_dir else {}
            try:
                regulation, duration = ninety_minutes(row, stored.get(identity(row), []),
                                                      knockouts.get((row['away'], row['home'])))
            except ValueError as exc:
                unconfirmed += 1
                leave_out(row, f'score after 90 minutes not confirmed: {exc}')
                continue
            source += ' + FotMob'
        verified.append({**{k: row[k] for k in ('date', 'home', 'away', 'reported')}, 'regulation': regulation,
                         'season': year, 'duration': duration,
                         'stage': 'League phase' if league_phase(stage) else stage, 'source': source})
        if not league_phase(stage):
            knockouts[row['home'], row['away']] = verified[-1]
    phase = sum(row['labelled'] or i in fd and league_phase(fd[i]['stage']) for i, row in listed.items())
    # Before the first match, and in the first days while the results come in, no match at all is no fault.
    beginning = first is not None and now.date() < datetime.fromisoformat(first).date() + timedelta(days=3)
    return {'season': year, 'total_rows': len(payload['matches']), 'declared_rows': payload['meta'].get('match_count'),
            'league_phase_rows': phase, 'knockout_rows': len(listed)-phase,
            'unclassified_rows_quarantined': qualifying,
            'score_conflicts': conflicts, 'unverified_identities': unverified,
            'fixture_download_completed_rows': len(expected),
            'verification_sources': ['Cornerflick', 'Fixture Download'],
            'missing_against_fixture_download': len(missing),
            'left_out': sorted(left_out, key=lambda x: tuple(str(x[k]) for k in ('date', 'home', 'away'))),
            'unconfirmed_90_minute_scores': unconfirmed,
            'latest_result': max((x['date'] for x in listed.values()), default=None),
            'last_updated_at': payload['meta'].get('last_updated_at'),
            'upstream': payload['meta'].get('source'),
            'verified_for_research': (bool(verified) or beginning) and disagreements <= allowed,
            'production_eligible': False,
            'eligibility': 'BOTH_SOURCES_AGREE; knockout scores are after 90 minutes; refresh SLA unverified'}, verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--train', action='store_true')
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to(ROOT) or args.source_dir.resolve() == args.output_dir.resolve():
        parser.error('Output must be outside the repository and separate from source inputs')
    aliases = json.loads((ROOT/'docs/audits/europa-team-aliases.json').read_text(encoding='utf-8'))
    reviews = json.loads((ROOT/'docs/audits/europa-regulation-reviews.json').read_text(encoding='utf-8'))
    history, report = reconcile(args.source_dir, aliases, reviews)
    report['cornerflick'], current = audit_cornerflick(args.source_dir, team_resolver(aliases), datetime.now(timezone.utc))
    report['inputs'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in sorted(args.source_dir.iterdir()) if p.is_file()}
    report['production_enabled'] = False
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir/'history.json').write_text(json.dumps(history, indent=2)+'\n')
    if args.train:
        from scripts.europa_validation import validate
        verified_current = current if report['cornerflick']['verified_for_research'] else []
        report['experiment'] = validate(history, verified_current, args.output_dir)
    (args.output_dir/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'inputs'}, indent=2))


if __name__ == '__main__':
    main()
