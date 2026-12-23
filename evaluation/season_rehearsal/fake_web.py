"""The rehearsal's internet: every request the pipeline makes is answered here from the invented world.

Each source answers in its own published format from the world's state at the rehearsal's clock: a match has a result
once it has been played, a price until it kicks off, and a change (moved, postponed, abandoned, corrected) from the
moment the world says it was announced. `modes` breaks a source: down, timeout, http500, 401, 429, credits, empty,
html, new_format, stale, late (hours). A source nobody wrote an answer for fails like a dead host and is logged, so a
rehearsal can show that it asked for nothing unexpected.
"""
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import time
import urllib.error
from urllib.parse import parse_qs, urlencode, urlsplit
from zoneinfo import ZoneInfo

UTC = timezone.utc
_WORLD = None
PINNACLE = {'EPL': 'England - Premier League', 'Championship': 'England - Championship', 'LaLiga': 'Spain - La Liga',
            'Bundesliga': 'Germany - Bundesliga', 'SerieA': 'Italy - Serie A', 'Ligue1': 'France - Ligue 1',
            'Eredivisie': 'Netherlands - Eredivisie', 'PrimeiraLiga': 'Portugal - Primeira Liga',
            'SuperLig': 'Turkey - Super League', 'UCL': 'UEFA - Champions League', 'UEL': 'UEFA - Europa League'}
SPORT = {'soccer_epl': 'EPL', 'soccer_efl_champ': 'Championship', 'soccer_spain_la_liga': 'LaLiga',
         'soccer_germany_bundesliga': 'Bundesliga', 'soccer_italy_serie_a': 'SerieA', 'soccer_france_ligue_one': 'Ligue1',
         'soccer_netherlands_eredivisie': 'Eredivisie', 'soccer_portugal_primeira_liga': 'PrimeiraLiga',
         'soccer_turkey_super_league': 'SuperLig', 'soccer_uefa_champs_league': 'UCL', 'soccer_uefa_europa_league': 'UEL'}
ORG = {'PL': 'EPL', 'ELC': 'Championship', 'PD': 'LaLiga', 'BL1': 'Bundesliga', 'SA': 'SerieA', 'FL1': 'Ligue1',
       'DED': 'Eredivisie', 'PPL': 'PrimeiraLiga', 'CL': 'UCL'}
DIVISION = {'E0': 'EPL', 'E1': 'Championship', 'SP1': 'LaLiga', 'D1': 'Bundesliga', 'I1': 'SerieA', 'F1': 'Ligue1',
            'N1': 'Eredivisie', 'P1': 'PrimeiraLiga', 'T1': 'SuperLig'}
ESPN_SLUG = {'eng.1': 'EPL', 'eng.2': 'Championship', 'esp.1': 'LaLiga', 'ger.1': 'Bundesliga', 'ita.1': 'SerieA',
             'fra.1': 'Ligue1', 'ned.1': 'Eredivisie', 'por.1': 'PrimeiraLiga', 'tur.1': 'SuperLig',
             'uefa.champions': 'UCL', 'uefa.europa': 'UEL'}
SOURCES = {'pinnapi.com': 'pinnapi', 'pinnodds.com': 'pinnodds', 'api.the-odds-api.com': 'the-odds-api',
           'api.football-data.org': 'fdorg', 'www.football-data.co.uk': 'fdcouk', 'fixturedownload.com': 'fixturedownload',
           'cornerflick.com': 'cornerflick', 'raw.githubusercontent.com': 'openfootball', 'site.api.espn.com': 'espn',
           'www.bing.com': 'news', 'feeds.bbci.co.uk': 'news', 'www.theguardian.com': 'news',
           'api.open-meteo.com': 'weather', 'geocoding-api.open-meteo.com': 'weather',
           'www.thesportsdb.com': 'thesportsdb', 'www.fotmob.com': 'fotmob', 'api.bigballsdata.com': 'bbs',
           'api.github.com': 'github', 'v3.football.api-sports.io': 'api-football'}


def when(text):
    return datetime.fromisoformat(text.replace('Z', '+00:00'))


def iso(value):
    return value.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


def clock():
    return datetime.fromtimestamp(time.time(), UTC)


def world():
    global _WORLD
    if _WORLD is None:
        _WORLD = json.loads(Path(os.environ['REHEARSAL_WORLD']).read_text(encoding='utf-8'))
    return _WORLD


def mode(source):
    value = world().get('modes', {}).get(source, 'ok')
    if isinstance(value, dict):  # {"mode": "down", "from": iso, "to": iso}
        now = clock()
        if value.get('from') and now < when(value['from']) or value.get('to') and now >= when(value['to']):
            return 'ok'
        value = value['mode']
    return value


def matches(now, league=None, season=None):
    """The world's matches as known at `now`: announced changes applied."""
    out = []
    for m in world()['matches']:
        if league and m['league'] != league or season and m['season'] != season:
            continue
        for change in m.get('changes', ()):
            if when(change['at']) <= now:
                m = {**m, **change['set']}
        if not m.get('unlisted_until') or now >= when(m['unlisted_until']):
            out.append(m)
    return out


def finished(m, now, lag_hours=0.):
    return (m.get('status') not in ('POSTPONED', 'SUSPENDED', 'CANCELLED', 'ABANDONED')
            and when(m['kickoff']) + timedelta(hours=2 + (1 if m.get('duration') else 0) + lag_hours) <= now)


# --- prices ----------------------------------------------------------------------------------------------------------

def grid(lh, la, size=13):
    row = lambda x: [math.exp(-x) * x ** k / math.factorial(k) for k in range(size)]
    h, a = row(lh), row(la)
    return [[p * q for q in a] for p in h]


def priced(*shares, margin=.025):
    total = sum(shares)
    return [round(max(1.01, 1 / (s / total * (1 + margin))), 3) for s in shares]


def prices(m):
    """1X2, Asian handicap, totals and team totals from the match's goal rates, with a small Pinnacle-like margin."""
    if '_prices' in m:
        return m['_prices']
    g = grid(*m['rates'])
    cells = [(h, a, p) for h, r in enumerate(g) for a, p in enumerate(r)]
    share = lambda test: sum(p for h, a, p in cells if test(h, a))
    one = priced(share(lambda h, a: h > a), share(lambda h, a: h == a), share(lambda h, a: h < a), margin=.028)

    def two_way(value, line):
        """Fair-odds shares of a quarter-ball line: win and loss weights with refunds taken out."""
        win = loss = 0.
        for part in ({line} if (line * 2) % 1 == 0 else {line - .25, line + .25}):
            weight = 1. if (line * 2) % 1 == 0 else .5
            win += weight * share(lambda h, a: value(h, a) + part > 1e-9)
            loss += weight * share(lambda h, a: value(h, a) + part < -1e-9)
        return win, loss
    spreads, totals = {}, {}
    for quarter in range(-12, 13):
        line = quarter / 4
        w, l = two_way(lambda h, a: h - a, line)
        if min(w, l) / (w + l) > .12:
            spreads[line] = priced(w, l)
    for quarter in range(2, 25):
        line = quarter / 4
        o, u = two_way(lambda h, a: h + a, -line)
        if min(o, u) / (o + u) > .12:
            totals[line] = priced(o, u)
    main = lambda lines: min(lines, key=lambda x: abs(1 / lines[x][0] - 1 / lines[x][1]))
    keep = lambda lines, n: {k: v for k, v in lines.items() if abs(k - main(lines)) <= n}
    spreads, totals = keep(spreads, 1.0), keep(totals, 1.0)
    team = {}
    for side, x in (('home', 0), ('away', 1)):
        lines = {}
        for line in (.5, 1.5, 2.5):
            o = share(lambda h, a: (h, a)[x] > line)
            if .12 < o < .88:
                lines[line] = priced(o, 1 - o, margin=.04)
        team[side] = lines
    return {'one': one, 'spreads': spreads, 'totals': totals, 'team': team, 'main': (main(spreads), main(totals))}


# --- one answer per source --------------------------------------------------------------------------------------------

class Answer:
    def __init__(self, body, status=200, headers=None, kind='application/json'):
        self.body = body if isinstance(body, bytes) else (body if isinstance(body, str) else
                                                          json.dumps(body, ensure_ascii=False)).encode('utf-8')
        self.status, self.headers = status, {'Content-Type': kind, **(headers or {})}


def listed(now, days=8):
    return [m for m in matches(now) if now < when(m['kickoff']) <= now + timedelta(days=days)
            and m.get('status') not in ('POSTPONED', 'CANCELLED', 'ABANDONED') and not m.get('no_price')]


def kit(source, now, params):
    events = []
    for m in listed(now):
        p = prices(m)
        period = {'number': 0, 'money_line': dict(zip(('home', 'draw', 'away'), p['one'])),
                  'spreads': {str(k): {'hdp': k, 'home': v[0], 'away': v[1], 'is_alternate': k != p['main'][0], 'max': 5000}
                              for k, v in p['spreads'].items()},
                  'totals': {str(k): {'points': k, 'over': v[0], 'under': v[1], 'is_alternate': k != p['main'][1],
                                      'max': 4000} for k, v in p['totals'].items()},
                  'team_totals': {s: {str(k): {'points': k, 'over': v[0], 'under': v[1]} for k, v in lines.items()}
                                  for s, lines in p['team'].items()}}
        if m.get('board') == 'one_x_two_only':
            period = {'number': 0, 'money_line': period['money_line']}
        events.append({'event_id': m.get('board_id', 1700000000 + m['id']), 'sport_id': 1, 'parent_id': None,
                       'league_id': 1000 + list(PINNACLE).index(m['league']),
                       'league_name': m.get('board_league', PINNACLE[m['league']]),
                       'starts': iso(when(m.get('board_kickoff', m['kickoff'])))[:-1],
                       'home': m.get('board_home', m['home']), 'away': m.get('board_away', m['away']),
                       'event_type': 'prematch', 'periods': {'num_0': period}})
    last = iso(now - timedelta(seconds=20))
    stale = mode(source) == 'stale'
    return Answer({'sport_id': 1, 'last': int(now.timestamp()), 'stale': stale,
                   'last_change': iso(now - timedelta(hours=9)) if stale else last, 'events': events},
                  headers={'X-Data-Status': 'stale' if stale else 'fresh'})


def odds_api(path, now, params):
    credits = {'x-requests-remaining': '14000', 'x-requests-used': '6000',
               'x-requests-last': '0' if path.endswith('/events') else '3'}  # listing the matches is free
    found = re.fullmatch(r'/v4/sports/([a-z0-9_]+)/(events|odds)', path) or \
        re.fullmatch(r'/v4/sports/([a-z0-9_]+)/events/([0-9a-f]+)/odds', path)
    if not found or found[1] not in SPORT:
        return Answer({'message': 'Unknown sport'}, 404)
    rows, stamp = [], iso(now - timedelta(seconds=40))
    for m in listed(now, 30):
        if m['league'] != SPORT[found[1]]:
            continue
        p, ident = prices(m), hashlib.md5(str(m['id']).encode()).hexdigest()
        home, away = m['home'], m['away']
        pair = lambda key, lines, names, sign: {'key': key, 'last_update': stamp, 'outcomes': [
            o for k, v in lines.items() for o in ({'name': names[0], 'price': v[0], 'point': k},
                                                  {'name': names[1], 'price': v[1], 'point': sign * k})]}
        one = {'key': 'h2h', 'last_update': stamp, 'outcomes': [
            {'name': home, 'price': p['one'][0]}, {'name': away, 'price': p['one'][2]}, {'name': 'Draw', 'price': p['one'][1]}]}
        only = lambda lines, k: {k: lines[k]}
        every = [one, pair('spreads', only(p['spreads'], p['main'][0]), (home, away), -1),
                 pair('totals', only(p['totals'], p['main'][1]), ('Over', 'Under'), 1),
                 pair('alternate_spreads', p['spreads'], (home, away), -1),
                 pair('alternate_totals', p['totals'], ('Over', 'Under'), 1)]
        asked = str(params.get('markets', '')).split(',')
        row = {'id': ident, 'sport_key': found[1], 'sport_title': PINNACLE[m['league']], 'commence_time': m['kickoff'],
               'home_team': home, 'away_team': away}
        if not path.endswith('/events'):
            row['bookmakers'] = [{'key': 'pinnacle', 'title': 'Pinnacle', 'last_update': stamp,
                                  'markets': [k for k in every if k['key'] in asked]}]
        rows.append(row)
    if '/events/' in path:
        rows = [r for r in rows if r['id'] == found[2]]
        return Answer(rows[0], headers=credits) if rows else Answer({'message': 'Event not found'}, 404, credits)
    return Answer(rows, headers=credits)


def org_match(m, now, code):
    done, status = finished(m, now, .3), m.get('status')
    kick = when(m['kickoff'])
    if m.get('awarded') and kick + timedelta(hours=2) <= now:
        status, score = 'AWARDED', {'winner': None, 'duration': 'REGULAR', 'fullTime': dict(zip(('home', 'away'), m['awarded']))}
    elif done:
        ft, status = m['score'], 'FINISHED'
        both = lambda v: {'home': v[0], 'away': v[1]}
        extra, pens = m.get('extra', [0, 0]), m.get('penalties')
        total = [ft[i] + extra[i] + (pens[i] if pens else 0) for i in (0, 1)] if m.get('duration') else ft
        score = {'winner': 'HOME_TEAM' if total[0] > total[1] else 'AWAY_TEAM' if total[1] > total[0] else 'DRAW',
                 'duration': m.get('duration', 'REGULAR'), 'fullTime': both(total), 'halfTime': both([0, 0])}
        if m.get('duration'):
            score.update(regularTime=both(ft), extraTime=both(extra), **({'penalties': both(pens)} if pens else {}))
    else:
        minutes = (now - kick).total_seconds() / 60
        status = {'ABANDONED': 'SUSPENDED'}.get(status, status) or (
            'TIMED' if minutes < 0 else 'IN_PLAY' if not m.get('duration') or minutes < 112 else m['duration'])
        blank = {'home': None, 'away': None}
        score = {'winner': None, 'duration': 'REGULAR', 'fullTime': blank, 'halfTime': blank}
    team = lambda s: {'id': int(hashlib.md5((m[f'{s}_org'] or m[s]).encode()).hexdigest()[:6], 16),
                      'name': m[f'{s}_org'] or m[s], 'shortName': m[s], 'tla': m[s][:3].upper(), 'crest': None}
    return {'competition': {'id': 1, 'name': PINNACLE[m['league']], 'code': code},
            'season': {'id': m['season'], 'startDate': f"{m['season']}-0{'9-08' if code == 'CL' else '8-10'}",
                       'endDate': f"{m['season'] + 1}-05-31"},
            'id': m.get('org_id', m['id']), 'utcDate': iso(kick), 'status': status, 'matchday': m.get('matchday', 1),
            'stage': m['stage'], 'lastUpdated': iso(now), 'homeTeam': team('home'), 'awayTeam': team('away'), 'score': score}


def fdorg(path, now, params):
    found = re.fullmatch(r'/v4/competitions/([A-Z0-9]+)/matches', path)
    if not found or found[1] not in ORG:
        return Answer({'message': 'The resource you are looking for does not exist.', 'errorCode': 404}, 404)
    code, league = found[1], ORG[found[1]]
    year = int(params.get('season') or (now.year if now.month >= 7 else now.year - 1))
    rows = [org_match(m, now, code) for m in matches(now, league)
            if (m['season'] == year if params.get('season') or not params.get('dateFrom') else
                params['dateFrom'] <= m['kickoff'][:10] <= params['dateTo'])]
    if code == 'CL' and params.get('season') and year == 2026:  # the part of the season already played, as committed
        old = json.loads(Path(os.environ['REHEARSAL_UCL']).read_text(encoding='utf-8'))
        rows = [m for m in old.get('payload', old)['matches'] if m['status'] == 'FINISHED'] + rows
    if code == 'CL' and params.get('season') and not rows:
        return Answer({'message': 'The season you are looking for does not exist.', 'errorCode': 404}, 404)
    if params.get('status'):
        rows = [r for r in rows if r['status'] == params['status']]
    return Answer({'filters': dict(params), 'resultSet': {'count': len(rows)},
                   'competition': {'id': 1, 'name': PINNACLE[league], 'code': code}, 'matches': rows})


def csv_rows(league, season, now, lag):
    london = ZoneInfo('Europe/London')
    for m in matches(now, league, season):
        if m['stage'] != 'REGULAR_SEASON' or not (finished(m, now, lag) or m.get('awarded')):
            continue
        score = m.get('awarded') or m['score']
        local = when(m.get('csv_kickoff', m['kickoff'])).astimezone(london)
        p, (h, a) = prices(m), score
        shots = lambda g: (g * 3 + 8, g + 3)
        row = {'Div': next(d for d, k in DIVISION.items() if k == league), 'Date': local.strftime('%d/%m/%Y'),
               'Time': local.strftime('%H:%M'), 'HomeTeam': m['home_csv'], 'AwayTeam': m['away_csv'], 'FTHG': h, 'FTAG': a,
               'FTR': 'H' if h > a else 'A' if a > h else 'D', 'HTHG': 0, 'HTAG': 0, 'HTR': 'D', 'HS': shots(h)[0],
               'AS': shots(a)[0], 'HST': shots(h)[1], 'AST': shots(a)[1], 'HF': 11, 'AF': 12, 'HC': 5, 'AC': 4, 'HY': 2,
               'AY': 2, 'HR': 0, 'AR': 0, 'HxG': round(m['rates'][0], 2), 'AxG': round(m['rates'][1], 2)}
        for book in ('B365', 'Max', 'Avg'):
            for c in ('', 'C'):
                row.update(dict(zip((f'{book}{c}H', f'{book}{c}D', f'{book}{c}A'), p['one'])))
                over = p['totals'].get(2.5)
                if over:
                    row.update({f'{book}{c}>2.5': over[0], f'{book}{c}<2.5': over[1]})
                line = p['main'][0]
                row.update({f'{book}{c}AHH': p['spreads'][line][0], f'{book}{c}AHA': p['spreads'][line][1],
                            'AHh': line, 'AHCh': line})
        yield row


def fdcouk(path, now, params):
    if path == '/fixtures.csv':
        rows = [f"{next(d for d, k in DIVISION.items() if k == m['league'])},"
                f"{when(m['kickoff']).astimezone(ZoneInfo('Europe/London')):%d/%m/%Y,%H:%M},{m['home_csv']},{m['away_csv']}"
                for m in listed(now, 5) if m['league'] in DIVISION.values() and m['stage'] == 'REGULAR_SEASON']
        return Answer('Div,Date,Time,HomeTeam,AwayTeam\n' + '\n'.join(rows) + '\n', kind='text/csv')
    found = re.fullmatch(r'/mmz4281/(\d{4})/([A-Z0-9]+)\.csv', path)
    if not found or found[2] not in DIVISION:
        return Answer('<html>404</html>', 404, kind='text/html')
    season, div = 2000 + int(found[1][:2]), found[2]
    base = Path(os.environ['REHEARSAL_CSV']) / f'{found[1]}_{div}.csv'
    rows = list(csv_rows(DIVISION[div], season, now, float(world().get('csv_lag_hours', 14))))
    if not base.exists() and not rows:  # the site has no file for a season before its first results
        return Answer('<!DOCTYPE html><html><title>404 Not Found</title></html>', 404, kind='text/html')
    text = base.read_bytes().decode('utf-8-sig', errors='replace') if base.exists() else ','.join(rows[0]) + '\n'
    header = next(csv.reader([text.splitlines()[0]]))
    out = io.StringIO()
    writer = csv.DictWriter(out, header, extrasaction='ignore', lineterminator='\r\n')
    writer.writerows(rows)
    data = text.replace('\r\n', '\n').rstrip('\n').replace('\n', '\r\n') + '\r\n' + out.getvalue()
    for old, new in world().get('csv_edits', {}).get(f'{found[1]}_{div}', ()):
        data = data.replace(old, new)
    return Answer(data.encode('utf-8'), kind='text/csv')


def europa_name(m, side):
    return m[f'{side}_csv']


ROUNDS = {'PLAYOFFS': 'Play-off Game {}', 'LAST_16': 'R16 Game {}', 'QUARTER_FINALS': 'QF Game {}',
          'SEMI_FINALS': 'SF Game {}', 'FINAL': 'Final'}


def fixturedownload(path, now, params):
    found = re.fullmatch(r'/download/europa-league-(\d{4})-UTC\.csv', path)
    year = int(found[1]) if found else 0
    source = Path(os.environ['REHEARSAL_EUROPA']) / f'fixture-{year}.csv'
    rows = matches(now, 'UEL', year)
    if not source.exists() and not rows:
        return Answer('<html>Not found</html>', 404, kind='text/html')
    text = source.read_text(encoding='utf-8-sig') if source.exists() else \
        'Match Number,Round Number,Date,Location,Home Team,Away Team,Result\n'
    out, table = io.StringIO(), list(csv.DictReader(io.StringIO(text)))
    number = {(r['Home Team'], r['Away Team'], r['Round Number']): r for r in table}
    for m in rows:
        stage = str(m.get('fd_round') or ROUNDS.get(m['stage'], '1').format(m.get('leg', 1)))
        total = [m['score'][i] + m.get('extra', [0, 0])[i] for i in (0, 1)]
        result = f'{total[0]} - {total[1]}' if finished(m, now, 1) else ''
        row = number.get((m['home_csv'], m['away_csv'], stage))
        if row is None:
            row = {'Match Number': m.get('fd_number') or 200 + len(table), 'Round Number': stage, 'Location': 'Ground',
                   'Home Team': m['home_csv'], 'Away Team': m['away_csv']}
            table.append(row)
        row.update({'Date': when(m['kickoff']).strftime('%d/%m/%Y %H:%M'), 'Result': result})
    writer = csv.DictWriter(out, ['Match Number', 'Round Number', 'Date', 'Location', 'Home Team', 'Away Team', 'Result'])
    writer.writeheader(); writer.writerows(table)
    return Answer(out.getvalue(), kind='text/csv')


def cornerflick(path, now, params):
    season = now.year if now >= datetime(now.year, 7, 8, tzinfo=UTC) else now.year - 1
    data = json.loads((Path(os.environ['REHEARSAL_EUROPA']) / 'cornerflick.json').read_text(encoding='utf-8'))
    rows = data['matches'] if season == 2026 else []
    for m in matches(now, 'UEL', season):
        if finished(m, now, 1):
            total = [m['score'][i] + m.get('extra', [0, 0])[i] for i in (0, 1)]
            phase = m['stage'] == 'LEAGUE_STAGE'
            rows.append({'id': f"cf-{m['id']}", 'slug': str(m['id']), 'kickoff_at': when(m['kickoff']).isoformat(),
                         'round': f"League Stage - {m.get('fd_round', 1)}" if phase else m['stage'], 'status': 'finished',
                         'home_team': m['home_csv'], 'away_team': m['away_csv'], 'home_score': total[0], 'away_score': total[1]})
    data['matches'] = rows
    data['meta'].update(match_count=len(rows), generated_at=now.isoformat(), last_updated_at=now.isoformat())
    return Answer(data)


def team_id(name):
    return str(int(hashlib.md5(name.encode()).hexdigest()[:7], 16))


def espn_event(m, now):
    done = finished(m, now)
    total = [m['score'][i] + m.get('extra', [0, 0])[i] for i in (0, 1)]
    state = {'type': {'completed': done, 'name': 'STATUS_FULL_TIME' if done and not m.get('duration') else
                      'STATUS_FINAL_AET' if done else 'STATUS_POSTPONED' if m.get('status') == 'POSTPONED' else
                      'STATUS_SCHEDULED'}, 'period': 2 if done and not m.get('duration') else 4 if done else 0}
    side = lambda s, i: {'homeAway': s, 'team': {'id': team_id(m[s]), 'displayName': m[s], 'name': m[s],
                                                 'shortDisplayName': m[s]}, **({'score': str(total[i])} if done else {})}
    slug = next(k for k, v in ESPN_SLUG.items() if v == m['league'])
    return {'id': str(m['id']), 'date': iso(when(m.get('espn_kickoff', m['kickoff'])))[:-4] + 'Z', 'name': f"{m['away']} at {m['home']}",
            'league': {'slug': slug}, 'status': state,
            'competitions': [{'neutralSite': bool(m.get('neutral')), 'status': state,
                              'venue': {'fullName': 'Invented Park', 'address': {'city': 'Town', 'country': 'Land'}},
                              'competitors': [side('home', 0), side('away', 1)]}]}


def espn(path, now, params):
    found = re.search(r'/soccer/([a-z.0-9]+)/scoreboard$', path)
    if found:
        league = ESPN_SLUG.get(found[1])
        day = params.get('dates', now.strftime('%Y%m%d'))
        eastern = ZoneInfo('America/New_York')  # ESPN's pages group matches by the American calendar day
        rows = [espn_event(m, now) for m in matches(now, league) if day == when(m['kickoff']).strftime('%Y%m%d')
                or day == when(m['kickoff']).astimezone(eastern).strftime('%Y%m%d')]
        return Answer({'events': rows})
    found = re.search(r'/soccer/all/teams/(\d+)/schedule$', path)
    if found:
        rows = [m for m in matches(now) if found[1] in (team_id(m['home']), team_id(m['away']))]
        ahead = params.get('fixture') == 'true'
        rows = [m for m in rows if (when(m['kickoff']) > now) == ahead]
        return Answer({'events': [espn_event(m, now) for m in (rows[:12] if ahead else rows[-25:])]})
    if path.endswith('/summary'):
        m = next((m for m in matches(now) if str(m['id']) == params.get('event')), None)
        if m is None:
            return Answer({'message': 'not found'}, 404)
        event = espn_event(m, now)
        return Answer({'header': {'id': event['id'], 'competitions': [{**event['competitions'][0], 'date': event['date'],
                                                                       'id': event['id']}]}, 'gameInfo': {}})
    if path.endswith('/standings'):
        return Answer({'children': []})
    return Answer({'message': 'not found'}, 404)


def answer(url, params, headers):
    """The Answer to one request, or an exception for a dead connection."""
    parts = urlsplit(url)
    query = {k: v[-1] for k, v in parse_qs(parts.query, keep_blank_values=True).items()}
    query.update({k: str(v) for k, v in dict(params or {}).items()})
    source, now = SOURCES.get(parts.hostname, parts.hostname), clock()
    how = mode(source)
    if how in ('down', 'timeout'):
        raise TimeoutError(source) if how == 'timeout' else ConnectionError(source)
    if how == 'http500':
        return Answer('upstream error', 500, kind='text/plain')
    if how == '401':
        return Answer({'error': 'invalid_api_key', 'error_code': 'INVALID_KEY', 'message': 'API key is not valid'}, 401)
    if how == '403':
        return Answer({'message': 'Forbidden', 'errorCode': 403}, 403)
    if how == '429':
        return Answer({'error': 'rate_limited', 'window': 'day'}, 429, {'Retry-After': '3600'})
    if how == 'credits':
        return Answer({'message': 'Usage quota has been reached.', 'error_code': 'OUT_OF_USAGE_CREDITS'}, 401,
                      {'x-requests-remaining': '0', 'x-requests-used': '20000', 'x-requests-last': '0'})
    if how == 'html':
        return Answer('<!DOCTYPE html><html><body>Down for maintenance</body></html>', kind='text/html')
    if how == 'new_format':
        return Answer({'data': {'items': []}, 'version': 9})
    if isinstance(how, str) and how.startswith('late:'):
        now = now - timedelta(hours=float(how[5:]))
    if source in ('pinnapi', 'pinnodds'):
        if how == 'empty':
            return Answer({'sport_id': 1, 'stale': False, 'events': []})
        return kit(source, now, query) if parts.path.startswith('/kit/v1/markets') or 'fixtures' in parts.path or \
            'markets' in parts.path else Answer({'message': 'not found'}, 404)
    if source == 'the-odds-api':
        return Answer([], headers={'x-requests-remaining': '14000', 'x-requests-used': '6000', 'x-requests-last': '0'}) \
            if how == 'empty' else odds_api(parts.path, now, query)
    if source == 'fdorg':
        return Answer({'resultSet': {'count': 0}, 'competition': {'code': parts.path.split('/')[3]}, 'matches': []}) \
            if how == 'empty' else fdorg(parts.path, now, query)
    if source == 'news':
        return Answer('<?xml version="1.0"?><rss><channel></channel></rss>', kind='text/xml')
    if source == 'weather':
        return Answer({'results': []} if 'search' in parts.path else {'hourly': {}})
    if source == 'openfootball':
        return Answer('not found', 404, kind='text/plain')
    handler = {'fdcouk': fdcouk, 'fixturedownload': fixturedownload, 'cornerflick': cornerflick, 'espn': espn}.get(source)
    if handler is None:
        raise ConnectionError(source)
    if how == 'empty':
        return Answer({'events': []})
    return handler(parts.path, now, query)


def logged(url, params, headers):
    parts = urlsplit(url)
    source, result = SOURCES.get(parts.hostname, f'UNKNOWN {parts.hostname}'), ''
    try:
        got = answer(url, params, headers)
        result = str(got.status)
        return got
    except Exception as exc:
        result = type(exc).__name__
        raise
    finally:
        if os.environ.get('REHEARSAL_LOG'):
            with open(os.environ['REHEARSAL_LOG'], 'a', encoding='utf-8') as handle:
                handle.write(f'{iso(clock())} {source} {parts.path} {result}\n')


def session_request(self, method, url, params=None, headers=None, timeout=None, **kwargs):
    import requests
    from requests.structures import CaseInsensitiveDict
    try:
        got = logged(url, params, headers)
    except TimeoutError as exc:
        raise requests.exceptions.ReadTimeout(str(exc)) from None
    except ConnectionError as exc:
        raise requests.exceptions.ConnectionError(str(exc)) from None
    response = requests.Response()
    response.status_code, response._content, response.url = got.status, got.body, url
    response.headers, response.encoding = CaseInsensitiveDict(got.headers), 'utf-8'
    response.reason = {200: 'OK', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found', 429: 'Too Many Requests',
                       500: 'Server Error'}.get(got.status)
    return response


class _Opened(io.BytesIO):
    def __init__(self, got, url):
        super().__init__(got.body)
        self.status = self.code = got.status
        self.headers, self.url = got.headers, url

    def getcode(self):
        return self.status

    def geturl(self):
        return self.url

    def info(self):
        return self.headers


def urlopen(request, data=None, timeout=None, **kwargs):
    url = request if isinstance(request, str) else request.full_url
    try:
        got = logged(url, None, None)
    except (TimeoutError, ConnectionError) as exc:
        raise urllib.error.URLError(str(exc)) from None
    if got.status >= 400:
        raise urllib.error.HTTPError(url, got.status, 'rehearsal', got.headers, io.BytesIO(got.body))
    return _Opened(got, url)
