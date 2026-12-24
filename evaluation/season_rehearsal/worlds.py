"""The invented season the rehearsal runs in: the rest of 2026/27, the European knockouts and finals, and the start of
2027/28 with promoted, relegated and brand-new clubs.

    python evaluation/season_rehearsal/worlds.py --output world.json

Everything after 23 December 2026 is invented: pairings are the ones each league still has to play, dates and
kickoff times follow each league's habits in local time, scores and prices come from a seeded random draw on rough
team strengths. No odds, holdout score or private file is read: the inputs are this season's committed results files
and the club spellings in the committed forecasts and results.
"""
import argparse
import collections
import csv
from datetime import datetime, timedelta, timezone
import glob
import io
import json
import math
from pathlib import Path
import random
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[2]
UTC = timezone.utc
# league: division, football-data.org code, local time zone, usual slots (weekday, hour, minute), final weekend
LEAGUES = {
    'EPL': ('E0', 'PL', 'Europe/London', [(5, 12, 30), (5, 15, 0), (5, 15, 0), (5, 15, 0), (5, 15, 0), (5, 17, 30),
                                          (6, 14, 0), (6, 14, 0), (6, 16, 30), (0, 20, 0)], '2027-05-30'),
    'Championship': ('E1', 'ELC', 'Europe/London', [(4, 20, 0), (5, 12, 30)] + [(5, 15, 0)] * 10, '2027-05-08'),
    'LaLiga': ('SP1', 'PD', 'Europe/Madrid', [(4, 21, 0), (5, 14, 0), (5, 16, 15), (5, 18, 30), (5, 21, 0),
                                              (6, 14, 0), (6, 16, 15), (6, 18, 30), (6, 21, 0), (0, 21, 0)], '2027-05-30'),
    'Bundesliga': ('D1', 'BL1', 'Europe/Berlin', [(4, 20, 30)] + [(5, 15, 30)] * 5 + [(5, 18, 30), (6, 15, 30),
                                                                                    (6, 17, 30)], '2027-05-22'),
    'SerieA': ('I1', 'SA', 'Europe/Rome', [(4, 20, 45), (5, 15, 0), (5, 18, 0), (5, 20, 45), (6, 12, 30), (6, 15, 0),
                                           (6, 15, 0), (6, 18, 0), (6, 20, 45), (0, 20, 45)], '2027-05-30'),
    'Ligue1': ('F1', 'FL1', 'Europe/Paris', [(4, 20, 45), (5, 17, 0), (5, 19, 0), (5, 21, 5), (6, 15, 0), (6, 17, 15),
                                             (6, 17, 15), (6, 17, 15), (6, 20, 45)], '2027-05-22'),
    'Eredivisie': ('N1', 'DED', 'Europe/Amsterdam', [(4, 20, 0), (5, 18, 45), (5, 20, 0), (5, 21, 0), (6, 12, 15),
                                                     (6, 14, 30), (6, 14, 30), (6, 16, 45), (6, 20, 0)], '2027-05-23'),
    'PrimeiraLiga': ('P1', 'PPL', 'Europe/Lisbon', [(4, 20, 15), (5, 15, 30), (5, 18, 0), (5, 20, 30), (6, 15, 30),
                                                    (6, 18, 0), (6, 20, 30), (0, 20, 15), (0, 20, 15)], '2027-05-16'),
    'SuperLig': ('T1', '', 'Europe/Istanbul', [(4, 20, 0), (5, 14, 30), (5, 17, 0), (5, 20, 0), (6, 14, 30),
                                               (6, 17, 0), (6, 20, 0), (0, 20, 0), (0, 20, 0)], '2027-05-23'),
}
FULL = {'EPL': 'Premier League', 'Championship': 'Championship', 'LaLiga': 'La Liga', 'Bundesliga': 'Bundesliga',
        'SerieA': 'Serie A', 'Ligue1': 'Ligue 1', 'Eredivisie': 'Eredivisie', 'PrimeiraLiga': 'Primeira Liga',
        'SuperLig': 'Super Lig', 'UCL': 'UEFA Champions League', 'UEL': 'UEFA Europa League'}
CODES = {**{k: v[1] for k, v in LEAGUES.items()}, 'UCL': 'CL', 'UEL': 'EL'}
START = datetime(2026, 12, 24, tzinfo=UTC)
# First weekend of 2027/28 (a Saturday); the leagues do not start together, which is the point.
NEW_START = {'Championship': '2027-08-07', 'Eredivisie': '2027-08-07', 'PrimeiraLiga': '2027-08-07', 'EPL': '2027-08-14',
             'SuperLig': '2027-08-14', 'LaLiga': '2027-08-14', 'Ligue1': '2027-08-21', 'SerieA': '2027-08-21',
             'Bundesliga': '2027-08-28'}
# Clubs coming up in the summer of 2027 (invented promotions of real second-tier clubs): name in the results file,
# on Pinnacle's board, at football-data.org. The Premier League's three come from the Championship's own table.
PROMOTED = {
    'Championship': [('Stockport', 'Stockport County', 'Stockport County FC'), ('Bradford', 'Bradford City', 'Bradford City AFC'),
                     ('Huddersfield', 'Huddersfield Town', 'Huddersfield Town AFC')],
    'LaLiga': [('Las Palmas', 'Las Palmas', 'UD Las Palmas'), ('Almeria', 'Almeria', 'UD Almería'),
               ('Castellon', 'Castellon', 'CD Castellón')],
    'Bundesliga': [('Hannover', 'Hannover 96', 'Hannover 96'), ('Hertha', 'Hertha Berlin', 'Hertha BSC')],
    'SerieA': [('Palermo', 'Palermo', 'Palermo FC'), ('Bari', 'Bari', 'SSC Bari'), ('Empoli', 'Empoli', 'Empoli FC')],
    'Ligue1': [('St Etienne', 'Saint Etienne', 'AS Saint-Étienne'), ('Red Star', 'Red Star FC 93', 'Red Star FC')],
    'Eredivisie': [('De Graafschap', 'De Graafschap', 'De Graafschap'), ('Waalwijk', 'RKC Waalwijk', 'RKC Waalwijk')],
    'PrimeiraLiga': [('Leiria', 'Uniao Leiria', 'UD Leiria'), ('Chaves', 'Chaves', 'GD Chaves')],
    'SuperLig': [('Bodrumspor', 'Bodrum FK', ''), ('Sakaryaspor', 'Sakaryaspor', ''), ('Umraniyespor', 'Umraniyespor', '')],
}
RELEGATED = {'EPL': 3, 'Championship': 3, 'LaLiga': 3, 'Bundesliga': 2, 'SerieA': 3, 'Ligue1': 2, 'Eredivisie': 2,
             'PrimeiraLiga': 2, 'SuperLig': 3}


def poisson(rng, mean):
    limit, k, p = math.exp(-mean), 0, rng.random()
    while p > limit:
        k, p = k + 1, p * rng.random()
    return k


def read_csv(path):
    text = path.read_bytes().decode('utf-8-sig', errors='replace')
    return list(csv.DictReader(io.StringIO(text)))


def spellings():
    """{league key: {results-file name: board name}} from the committed forecasts, the commonest spelling."""
    import pandas as pd
    by_name = {v: k for k, v in FULL.items()}
    seen = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    paths = sorted(glob.glob(str(REPO / 'football_output_v2/performance/snapshots/*/predictions.csv')))
    for path in paths[::3]:
        d = pd.read_csv(path, low_memory=False, encoding='utf-8',
                        usecols=lambda c: c in ('league', 'home_team', 'away_team', 'model_home_team', 'model_away_team'))
        if 'model_home_team' not in d:
            continue
        for r in d.dropna().itertuples():
            for shown, model in ((r.home_team, r.model_home_team), (r.away_team, r.model_away_team)):
                if r.league in by_name:
                    seen[by_name[r.league]][model][shown] += 1
    return {k: {m: c.most_common(1)[0][0] for m, c in v.items()} for k, v in seen.items()}


def official(league, boards):
    """{board name: football-data.org name} from the committed verified results."""
    import sys
    sys.path.insert(0, str(REPO))
    from football_value_pipeline_v2_standalone import canonical_team_key as key
    results = json.loads((REPO / 'football_output_v2/performance/verified_results.json').read_text(encoding='utf-8'))
    names = {}
    for r in results.values():
        if r.get('league_code') == CODES[league]:
            for side in ('home', 'away'):
                names[r[f'{side}_team']] = r.get(f'{side}_short_name') or r[f'{side}_team']
    out = {}
    for board in boards:
        hit = [n for n, short in names.items() if key(board) in (key(n), key(short))]
        if not hit:
            hit = [n for n, short in names.items() if set(key(board).split()) & set(key(n).split())]
        out[board] = hit[0] if hit else board
    return out


class Table:
    """Rough strengths and a running table, enough for believable prices, scores and relegation."""

    def __init__(self, rows, mean=1.4):
        self.mean, self.points, self.goals = mean, collections.Counter(), collections.Counter()
        f, a, n = collections.Counter(), collections.Counter(), collections.Counter()
        for h, w, hg, ag in rows:
            f[h] += hg; a[h] += ag; f[w] += ag; a[w] += hg; n[h] += 1; n[w] += 1
            self.add(h, w, hg, ag)
        shrink = 8
        self.attack = {t: (f[t] + shrink * mean) / (n[t] + shrink) / mean for t in n}
        self.defence = {t: (a[t] + shrink * mean) / (n[t] + shrink) / mean for t in n}

    def add(self, h, w, hg, ag):
        self.points[h] += 3 if hg > ag else hg == ag
        self.points[w] += 3 if ag > hg else hg == ag
        self.goals[h] += hg - ag
        self.goals[w] += ag - hg

    def rates(self, h, a, neutral=False):
        edge = 1.0 if neutral else 1.13
        return (max(.3, self.mean * self.attack.get(h, .85) * self.defence.get(a, 1.2) * edge),
                max(.3, self.mean * self.attack.get(a, .85) * self.defence.get(h, 1.2) / edge))

    def order(self):
        return sorted(self.points, key=lambda t: (-self.points[t], -self.goals[t], t))


def rounds(pairs, rng, size):
    """Split pairings into rounds in which no club plays twice (greedy, a few tries per round)."""
    left, out = list(pairs), []
    while left:
        best = []
        for _ in range(60):
            rng.shuffle(left)
            count = collections.Counter(t for p in left for t in p)
            used, chosen = set(), []
            for p in sorted(left, key=lambda p: -(count[p[0]] + count[p[1]])):
                if not used & set(p):
                    chosen.append(p); used |= set(p)
            if len(chosen) > len(best):
                best = chosen
            if len(best) == min(size, len(left)):
                break
        out.append(best)
        left = [p for p in left if p not in best]
    return sorted(out, key=len)


def local(day, hour, minute, zone):
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=ZoneInfo(zone)).astimezone(UTC)


def stamp(value):
    return value.strftime('%Y-%m-%dT%H:%M:%SZ')


def build(seed=20261223):
    rng, matches, ident = random.Random(seed), [], 900000
    boards, tables, teams = spellings(), {}, {}
    fdorg = {k: official(k, list(boards.get(k, {}).values())) for k in FULL if CODES[k]}

    def add(league, season, kickoff, home, away, names, table, stage='REGULAR_SEASON', neutral=False, **extra):
        nonlocal ident
        ident += 1
        lh, la = table.rates(home, away, neutral)
        score = extra.pop('score', None) or [poisson(rng, lh), poisson(rng, la)]
        match = {'id': ident, 'league': league, 'season': season, 'stage': stage, 'kickoff': stamp(kickoff),
                 'home': names[home][0], 'away': names[away][0], 'home_csv': home, 'away_csv': away,
                 'home_org': names[home][1], 'away_org': names[away][1], 'neutral': neutral,
                 'rates': [round(lh * rng.uniform(.93, 1.07), 4), round(la * rng.uniform(.93, 1.07), 4)],
                 'score': score, **extra}
        matches.append(match)
        table.add(home, away, *score)
        return match

    def names_of(league, clubs, extra=()):
        out = {}
        for club in clubs:
            board = boards.get(league, {}).get(club, club)
            out[club] = (board, fdorg.get(league, {}).get(board, board))
        out.update({csv_name: (board, org or board) for csv_name, board, org in extra})
        return out

    for league, (div, _, zone, slots, last) in LEAGUES.items():
        rows = [r for r in read_csv(REPO / f'.football_cache/2627_{div}.csv') if r['FTHG'] not in ('', None)]
        played = [(r['HomeTeam'], r['AwayTeam'], int(float(r['FTHG'])), int(float(r['FTAG']))) for r in rows]
        clubs = sorted({t for r in played for t in r[:2]})
        teams[league], tables[league] = clubs, Table(played)
        names = names_of(league, clubs)
        done = {(h, a) for h, a, *_ in played}
        todo = [(h, a) for h in clubs for a in clubs if h != a and (h, a) not in done]
        split = rounds(todo, rng, len(clubs) // 2)
        end = datetime.fromisoformat(last)
        end_saturday = end - timedelta(days=(end.weekday() - 5) % 7)
        weekends = [end_saturday - timedelta(weeks=i) for i in range(1, 22)]
        weekends = sorted(w for w in weekends if w.replace(tzinfo=UTC) > START + timedelta(days=1))
        final, others = split[-1], split[:-1]
        days = weekends[-len(others):] if len(others) <= len(weekends) else weekends
        midweek = [w + timedelta(days=4) for w in weekends][::2]
        slot_days = sorted([(d, 'weekend') for d in days] + [(d, 'midweek') for d in midweek[:len(others) - len(days)]])
        rng.shuffle(others)
        for (day, kind), games in zip(slot_days, others):
            for i, (h, a) in enumerate(games):
                weekday, hour, minute = slots[i % len(slots)]
                if kind == 'midweek':  # Tuesday to Wednesday evening
                    when = local(day + timedelta(days=(-1 if i % 2 else 0)), 19, 45, zone)
                else:
                    when = local(day + timedelta(days={4: -1, 5: 0, 6: 1, 0: 2}[weekday]), hour, minute, zone)
                add(league, 2026, when, h, a, names, tables[league])
        for h, a in final:  # the last round kicks off together
            add(league, 2026, local(end, 16, 0, zone), h, a, names, tables[league], final_day=True)

    # Play-offs after the season: they share the league's name on the board (England) or not (elsewhere).
    e1 = tables['Championship'].order()
    names = names_of('Championship', teams['Championship'])
    third, fourth, fifth, sixth = e1[2:6]
    for h, a, day in ((sixth, third, '2027-05-14'), (fifth, fourth, '2027-05-15'), (third, sixth, '2027-05-18'),
                      (fourth, fifth, '2027-05-19')):
        add('Championship', 2026, local(datetime.fromisoformat(day), 20, 0, 'Europe/London'), h, a, names,
            tables['Championship'], stage='PLAYOFFS')
    add('Championship', 2026, local(datetime(2027, 5, 29), 16, 0, 'Europe/London'), third, fourth, names,
        tables['Championship'], stage='PLAYOFFS', neutral=True, score=[1, 1], duration='EXTRA_TIME', extra=[1, 0])

    europe(rng, matches, add, boards, fdorg, names_of)

    # 2027/28: who goes up and down.
    changes = {}
    for league, count in RELEGATED.items():
        order = tables[league].order()
        changes[league] = {'down': order[-count:], 'stay': order[:-count]}
    up = [e1[0], e1[1], third]
    for league, (div, _, zone, slots, _) in LEAGUES.items():
        extra, clubs = list(PROMOTED.get(league, ())), list(changes[league]['stay'])
        if league == 'EPL':
            clubs += up
            extra = [(t, boards['Championship'].get(t, t), fdorg['Championship'].get(boards['Championship'].get(t, t), t))
                     for t in up]
        elif league == 'Championship':
            clubs = [c for c in clubs if c not in up] + changes['EPL']['down'] + [e[0] for e in extra]
            extra += [(t, boards['EPL'].get(t, t), fdorg['EPL'].get(boards['EPL'].get(t, t), t))
                      for t in changes['EPL']['down']]
        else:
            clubs += [e[0] for e in extra]
        changes[league]['up'] = [e[0] for e in extra]
        names, table = names_of(league, clubs, extra), tables[league]
        if len(set(clubs)) != len(clubs):
            raise ValueError(f'{league}: a promoted club is already in the league')
        rng.shuffle(clubs)
        first = datetime.fromisoformat(NEW_START[league])
        n = len(clubs)
        for r in range(12):
            day = first + timedelta(weeks=r)
            ring = clubs[:1] + clubs[1:][r:] + clubs[1:][:r]
            games = [(ring[i], ring[n - 1 - i]) for i in range(n // 2)]
            for i, (h, a) in enumerate(games):
                if (r + i) % 2:
                    h, a = a, h
                weekday, hour, minute = slots[i % len(slots)]
                add(league, 2027, local(day + timedelta(days={4: -1, 5: 0, 6: 1, 0: 2}[weekday]), hour, minute, zone),
                    h, a, names, table)
    matches.sort(key=lambda m: (m['kickoff'], m['id']))
    return {'version': 1, 'made_from': 'committed results to 23 Dec 2026', 'seed': seed, 'changes': changes,
            'matches': matches, 'modes': {}}


def europe(rng, matches, add, boards, fdorg, names_of):
    """The rest of the UCL and UEL league phases, two-legged knockout rounds and one-match neutral finals."""
    payload = json.loads((REPO / '.football_cache/fdorg_history_UCL_2026.json').read_text(encoding='utf-8'))
    ucl = payload.get('payload', payload)['matches']
    short = {m[s]['name']: m[s]['shortName'] for m in ucl for s in ('homeTeam', 'awayTeam')}
    done = [(m['homeTeam']['name'], m['awayTeam']['name'], m['score']['fullTime']['home'], m['score']['fullTime']['away'])
            for m in ucl if m['status'] == 'FINISHED']
    table = Table(done, 1.45)
    names = {n: (boards.get('UCL', {}).get(n) or s, n) for n, s in short.items()}
    for m in ucl:
        if m['status'] != 'FINISHED':
            when = datetime.fromisoformat(m['utcDate'].replace('Z', '+00:00'))
            add('UCL', 2026, when, m['homeTeam']['name'], m['awayTeam']['name'], names, table, stage='LEAGUE_STAGE',
                org_id=m['id'], matchday=m['matchday'])
    knockouts('UCL', rng, add, names, table, '20', {
        'PLAYOFFS': ('2027-02-16', '2027-02-23'), 'LAST_16': ('2027-03-09', '2027-03-16'),
        'QUARTER_FINALS': ('2027-04-13', '2027-04-20'), 'SEMI_FINALS': ('2027-04-27', '2027-05-04')},
        ('2027-06-05', 'Europe/Madrid', 18))

    rows = list(csv.DictReader(io.StringIO((REPO / '.football_cache/europa/sources/fixture-2026.csv').read_text(encoding='utf-8-sig'))))
    done, later = [], []
    for r in rows:
        when = datetime.strptime(r['Date'], '%d/%m/%Y %H:%M').replace(tzinfo=UTC)
        if '-' in (r['Result'] or ''):
            h, a = (int(x) for x in r['Result'].split('-'))
            done.append((r['Home Team'], r['Away Team'], h, a))
        else:
            later.append((when, r))
    table = Table(done, 1.4)
    from europa_training import resolver  # official() already put the repository on the path
    resolve = resolver()
    names = {t: (boards.get('UEL', {}).get(resolve(t)) or t, t) for r in rows for t in (r['Home Team'], r['Away Team'])}
    for when, r in later:
        if r['Home Team'] in table.points and r['Away Team'] in table.points:
            add('UEL', 2026, when, r['Home Team'], r['Away Team'], names, table, stage='LEAGUE_STAGE',
                fd_number=int(r['Match Number']), fd_round=r['Round Number'], ground=r['Location'])
    knockouts('UEL', rng, add, names, table, '18', {
        'PLAYOFFS': ('2027-02-18', '2027-02-25'), 'LAST_16': ('2027-03-11', '2027-03-18'),
        'QUARTER_FINALS': ('2027-04-08', '2027-04-15'), 'SEMI_FINALS': ('2027-04-29', '2027-05-06')},
        ('2027-05-26', 'Europe/Berlin', 21))


def knockouts(league, rng, add, names, table, hour, dates, final):
    """Seeded pairs; the second legs hold a tie won in 90 minutes, one after extra time and one on penalties."""
    order = table.order()
    alive = order[:8]
    entrants = {'PLAYOFFS': order[8:24], 'LAST_16': None}
    survivors = []
    for stage, (first, second) in dates.items():
        clubs = entrants['PLAYOFFS'] if stage == 'PLAYOFFS' else (alive + survivors if stage == 'LAST_16' else survivors)
        ties = [(clubs[i], clubs[len(clubs) - 1 - i]) for i in range(len(clubs) // 2)]
        survivors = []
        for i, (high, low) in enumerate(ties):
            when = [datetime.fromisoformat(d) + timedelta(days=(i % 2 if league == 'UCL' else 0)) for d in (first, second)]
            slot = (18, 45) if i % 4 < 1 else (21, 0)
            leg1 = add(league, 2026, local(when[0], *slot, 'Europe/Paris'), low, high, names, table, stage=stage, leg=1,
                       score=[1, 1] if i in (0, 1) else None)
            if i == 0:    # level after 90 minutes: extra time decides
                leg2 = add(league, 2026, local(when[1], *slot, 'Europe/Paris'), high, low, names, table, stage=stage, leg=2,
                           score=[1, 1], duration='EXTRA_TIME', extra=[2, 0])
                winner = high
            elif i == 1:  # penalties
                leg2 = add(league, 2026, local(when[1], *slot, 'Europe/Paris'), high, low, names, table, stage=stage, leg=2,
                           score=[0, 0], duration='PENALTY_SHOOTOUT', extra=[1, 1], penalties=[3, 5])
                winner = low
            else:
                leg2 = add(league, 2026, local(when[1], *slot, 'Europe/Paris'), high, low, names, table, stage=stage, leg=2)
                gap = (leg2['score'][0] + leg1['score'][1]) - (leg2['score'][1] + leg1['score'][0])
                if gap == 0:
                    leg2.update(duration='EXTRA_TIME', extra=[1, 0])
                winner = high if gap >= 0 else low
            survivors.append(winner)
    day, zone, at = final
    add(league, 2026, local(datetime.fromisoformat(day), at, 0, zone), survivors[0], survivors[1], names, table,
        stage='FINAL', neutral=True, score=[1, 1], duration='PENALTY_SHOOTOUT', extra=[0, 0], penalties=[4, 2])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    world = build()
    args.output.write_text(json.dumps(world, ensure_ascii=False), encoding='utf-8')
    count = collections.Counter((m['league'], m['season']) for m in world['matches'])
    print({f'{k[0]} {k[1]}': v for k, v in sorted(count.items())})
    print({k: (v['up'], v['down']) for k, v in world['changes'].items()})
