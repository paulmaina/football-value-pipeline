"""The rehearsal's scenarios. Each runs in its own throwaway copy and writes what happened to <runs>/<name>/found.json.

    python evaluation/season_rehearsal/scenarios.py changes --base base.git --world world.json --runs runs

Names: see NAMES (dashes or underscores).
"""
import argparse
from datetime import timedelta
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import worlds
from fake_web import iso, when
from rehearse import Rehearsal


def keep(world, leagues, after='2026-12-24', others_until=None):
    """Only these leagues have matches to forecast after `after` (faster runs); the rest keep their past."""
    world['matches'] = [m for m in world['matches'] if m['league'] in leagues or m['kickoff'] < (others_until or after)]
    return world


def lines(step, *words, most=12):
    found = [l.strip() for l in step.out.splitlines() if any(w.lower() in l.lower() for w in words)]
    return found[:most]


def picks(r):
    out = {}
    for name, file in (('master', 'master_shortlist.csv'), ('cagey', 'cagey_tier_shortlist.csv'),
                       ('value', 'conservative_bet_shortlist.csv'), ('lucky', 'lucky_picks.csv')):
        d = r.raw(file)
        if 'new_master_decision' in d:  # the file also records the offers it did not choose
            d = d[d['new_master_decision'] == 'SHORTLISTED']
        out[name] = [] if d.empty else [
            {k: str(x.get(k)) for k in ('kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'lucky_set_status',
                                        'lucky_flag') if k in d} for x in d.to_dict('records')]
    return out


def tell(found, key, value):
    found[key] = value
    print(f'  {key}: {json.dumps(value, ensure_ascii=False, default=str)[:1500]}', flush=True)


def forecast_facts(r, step):
    d = r.raw()
    p = picks(r)
    return {'exit': step.code, 'red': step.red, 'seconds': round(step.seconds),
            'forecasts': {} if d.empty else d.groupby('league').size().to_dict(),
            'with a price': 0 if d.empty or 'odds_source' not in d else int(d.odds_source.notna().sum()),
            'research model': {} if 'research_model' not in d else d.research_model.value_counts().to_dict(),
            'picks': {k: len(v) for k, v in p.items()}, 'summary': step.summary[:900],
            'last': '' if not step.code else ' | '.join(step.out.strip().splitlines()[-4:])[:900]}


def control(r, found):
    r.at('2027-01-08T04:17:00Z').refresh()
    r.at('2027-01-08T05:27:00Z').refresh_ucl()
    tell(found, 'forecast', forecast_facts(r, r.at('2027-01-08T05:45:00Z').forecast(full=True)))
    r.at('2027-01-12T04:17:00Z').refresh()
    step = r.at('2027-01-12T07:30:00Z').review()
    tell(found, 'review', {'exit': step.code, 'red': step.red, 'text': step.outputs.get('alert_text', '')[:900]})


def changes(r, found):
    """Matches the master already picked are moved, postponed, abandoned, switched, corrected."""
    keep(r.world, ('EPL', 'LaLiga', 'Championship', 'SerieA'))
    r.at('2027-01-15T16:17:00Z').refresh()
    tell(found, 'first forecast', forecast_facts(r, r.at('2027-01-15T18:00:00Z').forecast()))
    first = picks(r)
    byname = {(m['home'], m['away'], m['kickoff'][:10]): m for m in r.world['matches']}
    chosen = []
    for p in first['lucky'] + first['master'] + first['cagey']:  # the matches the lists hold, Lucky's first
        m = byname.get((p['home_team'], p['away_team'], p['kickoff_utc'][:10]))
        if m and m not in chosen and m['kickoff'] > '2027-01-16T12:00':
            chosen.append(m)
    tell(found, 'first picks', first)
    announced, plan = '2027-01-16T07:00:00Z', {}
    moved = lambda m, **by: iso(when(m['kickoff']) + timedelta(**by))
    def change(kind, m, at, **values):
        m.setdefault('changes', []).append({'at': at, 'set': values})
        plan[kind] = {'match': f"{m['home']} v {m['away']}", 'league': m['league'], 'was': m['kickoff'], **values}
    change('moved a day later', chosen[0], announced, kickoff=moved(chosen[0], days=1))
    change('moved two hours earlier', chosen[1], announced, kickoff=moved(chosen[1], hours=-2))
    change('postponed, new date in March', chosen[2], announced, status='POSTPONED')
    change('postponed, new date in March', chosen[2], '2027-01-25T09:00:00Z', status=None, kickoff='2027-03-03T19:45:00Z')
    change('abandoned, awarded 0-3', chosen[3], iso(when(chosen[3]['kickoff']) + timedelta(hours=1)), status='ABANDONED')
    change('abandoned, awarded 0-3', chosen[3], '2027-01-19T12:00:00Z', status=None, awarded=[0, 3])
    m = chosen[4]
    change('played at the other ground', m, announced, home=m['away'], away=m['home'], home_csv=m['away_csv'],
           away_csv=m['home_csv'], home_org=m['away_org'], away_org=m['home_org'], rates=m['rates'][::-1])
    m = chosen[5]
    m['score'] = [1, 0]
    change('result corrected from 1-0 to 0-1', m, '2027-01-20T12:00:00Z', score=[0, 1])
    m = chosen[6]
    change('kickoff time corrected in the results after the match', m, '2027-01-19T12:00:00Z', kickoff=moved(m, minutes=5))
    tell(found, 'plan', plan)
    tell(found, 'second forecast', forecast_facts(r, r.at('2027-01-16T08:00:00Z').forecast()))
    tell(found, 'second picks', picks(r))
    tell(found, 'lucky', lucky_set(r))
    tell(found, 'third forecast', forecast_facts(r, r.at('2027-01-16T18:00:00Z').forecast()))
    tell(found, 'third picks', picks(r))
    tell(found, 'lucky after the lock', lucky_set(r))
    for day in ('2027-01-19T07:30:00Z', '2027-01-21T07:30:00Z'):
        r.at(day.replace('07:30', '04:17')).refresh()
        step = r.at(day).review()
        rows = {}
        for name in ('master_shortlist_picks.csv', 'cagey_tier_picks.csv', 'lucky_picks_picks.csv'):
            path = r.repo / 'football_output_v2/performance/price_edge_v27' / name
            if path.exists():
                d = r.performance(f'price_edge_v27/{name}')
                names = {t for p in plan.values() for t in p['match'].split(' v ')}
                d = d[d.home_team.isin(names) | d.away_team.isin(names)]
                rows[name] = [{k: str(x.get(k)) for k in ('kickoff_utc', 'home_team', 'away_team', 'market', 'result_status',
                                                          'final_score', 'unit_profit')} for x in d.to_dict('records')
                              if x['kickoff_utc'] >= '2027-01-15']
        tell(found, f'review {day[:10]}', {'exit': step.code, 'red': step.red, 'rows': rows,
                                           'text': step.outputs.get('alert_text', '')[:700]})


def shift_round(world, leagues, start, end, days):
    """Play these leagues' matches of one weekend `days` later at the same local time (the invented calendar leaves the
    clock-change weekend free for the national teams; the clubs of other seasons play on it)."""
    zones = {k: ZoneInfo(v[2]) for k, v in worlds.LEAGUES.items()}
    for m in world['matches']:
        if m['league'] in leagues and start <= m['kickoff'][:10] <= end:
            there = when(m['kickoff']).astimezone(zones[m['league']]) + timedelta(days=days)
            m['kickoff'] = iso(there)


def kickoffs(r):
    """Forecast kickoffs that differ from the world's, and what the lists hold."""
    d = r.raw()
    truth = {(m['home'], m['away'], m['kickoff'][:10]): m['kickoff'] for m in r.world['matches']}
    wrong = [] if d.empty else [f"{x.home_team} v {x.away_team}: {x.kickoff_utc}" for x in d.itertuples()
                                if truth.get((x.home_team, x.away_team, str(x.kickoff_utc)[:10])) is None
                                or when(truth[x.home_team, x.away_team, str(x.kickoff_utc)[:10]]) != when(str(x.kickoff_utc))]
    return {'forecasts': len(d), 'kickoff differs from the world': wrong}


def lucky_set(r):
    """The set the last run shows: its betting round, whether it is locked, and each pick with its flag."""
    path = r.repo / 'football_output_v2/raw/lucky_picks_summary.json'
    data = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    rows, state = r.raw('lucky_picks.csv'), data.get('lucky_set') or {}
    return {'status': state.get('status'), **{k: v for k, v in (state.get('set') or {}).items() if k.endswith('_utc')},
            'picks': [] if rows.empty else [
                f"{str(x['kickoff_utc'])[:16]} {x['home_team']} v {x['away_team']} | {x['market']} | "
                f"{x.get('lucky_flag') if x.get('lucky_flag') == x.get('lucky_flag') else ''}" for x in rows.to_dict('records')]}


def graded(r, since):
    """Every list's graded picks from `since` on: match, market, result, score."""
    out = {}
    for name in ('master_shortlist_picks.csv', 'cagey_tier_picks.csv', 'lucky_picks_picks.csv', 'picks.csv'):
        d = r.performance(f'price_edge_v27/{name}')
        d = d[d.kickoff_utc.astype(str).str[:10] >= since]
        out[name] = [f"{str(x['kickoff_utc'])[:16]} {x['home_team']} v {x['away_team']} | {x.get('market')} | "
                     f"{x.get('result_status')} | {x.get('final_score')}" for x in d.to_dict('records')]
    return out


def review_facts(r, step):
    health = r.performance('pipeline_health.json') if not step.code else {}
    return {'exit': step.code, 'red': step.red, 'alerts': step.outputs.get('alert_text', '')[:900],
            'errors': lines(step, 'needs attention', 'failed ('),
            'freshness': (health.get('forecast_freshness') or {}).get('status'),
            'ungraded': (r.performance('price_edge_v27/summary.json').get('ungraded_review') or {})
            if not step.code else {}}


def step_facts(step):
    return {'exit': step.code, 'red': step.red, 'alert': step.outputs.get('alert_text', '')[:500],
            'last': step.out.strip()[-500:]}


def refresh_facts(step):
    return {'exit': step.code, 'red': step.red, 'last': step.out.strip().splitlines()[-1][:300] if step.out.strip() else '',
            'warnings': lines(step, '::warning', most=6)}


def clock_march(r, found):
    """28 March 2027: Europe's clocks go forward on the Sunday; Turkey's and Kenya's do not."""
    leagues = ('EPL', 'LaLiga', 'SuperLig')
    keep(r.world, leagues, others_until='2027-03-26')
    shift_round(r.world, leagues, '2027-04-02', '2027-04-06', -7)
    tell(found, 'refresh', refresh_facts(r.at('2027-03-26T04:17:00Z').refresh()))
    tell(found, 'forecast the day before', forecast_facts(r, r.at('2027-03-27T17:00:00Z').forecast()))
    tell(found, 'kickoffs the day before', kickoffs(r))
    tell(found, 'lucky the day before', lucky_set(r))
    tell(found, 'forecast', forecast_facts(r, r.at('2027-03-28T05:45:00Z').forecast()))
    tell(found, 'kickoffs', kickoffs(r))
    tell(found, 'lucky', lucky_set(r))
    tell(found, 'picks', picks(r))
    r.at('2027-03-30T04:17:00Z').refresh()
    tell(found, 'review', review_facts(r, r.at('2027-03-30T07:30:00Z').review()))
    tell(found, 'graded', graded(r, '2027-03-26'))


def clock_october(r, found):
    """31 October 2027: the clocks go back on a Sunday with a full round, twelve weeks into the new season."""
    leagues = ('EPL', 'Bundesliga', 'SuperLig')
    keep(r.world, leagues, others_until='2027-10-29')
    tell(found, 'refresh', refresh_facts(r.at('2027-10-29T04:17:00Z').refresh()))
    tell(found, 'forecast the day before', forecast_facts(r, r.at('2027-10-30T17:00:00Z').forecast()))
    tell(found, 'kickoffs the day before', kickoffs(r))
    tell(found, 'lucky the day before', lucky_set(r))
    tell(found, 'forecast', forecast_facts(r, r.at('2027-10-31T05:45:00Z').forecast()))
    tell(found, 'kickoffs', kickoffs(r))
    tell(found, 'lucky', lucky_set(r))
    tell(found, 'picks', picks(r))
    r.at('2027-11-02T04:17:00Z').refresh()
    tell(found, 'review', review_facts(r, r.at('2027-11-02T07:30:00Z').review()))
    tell(found, 'graded', graded(r, '2027-10-29'))


def knockouts(r, found):
    """Second legs of the last 16: one tie needs extra time, one goes to penalties; bets settle on 90 minutes."""
    keep(r.world, ('UCL', 'UEL'), others_until='2027-03-15')
    r.at('2027-03-15T04:17:00Z').refresh()
    tell(found, 'UCL refresh', refresh_facts(r.at('2027-03-15T04:27:00Z').refresh_ucl()))
    tell(found, 'forecast', forecast_facts(r, r.at('2027-03-16T05:45:00Z').forecast()))
    tell(found, 'first picks', picks(r))
    tell(found, 'second forecast', forecast_facts(r, r.at('2027-03-18T05:45:00Z').forecast()))
    tell(found, 'picks', picks(r))
    late = [m for m in r.world['matches'] if m.get('duration') and '2027-03-15' < m['kickoff'] < '2027-03-20']
    tell(found, 'past 90 minutes', [{k: m.get(k) for k in ('league', 'home', 'away', 'score', 'extra', 'penalties')} for m in late])
    tell(found, 'UCL refresh after', refresh_facts(r.at('2027-03-19T04:27:00Z').refresh_ucl()))
    tell(found, 'refresh after', refresh_facts(r.at('2027-03-19T04:17:00Z').refresh()))
    tell(found, 'review', review_facts(r, r.at('2027-03-21T07:30:00Z').review()))
    tell(found, 'graded', graded(r, '2027-03-15'))


def finals(r, found):
    """The Champions League final, 5 June 2027: a neutral ground, 1-1 after 90 minutes, penalties."""
    keep(r.world, ('UCL', 'UEL'), others_until='2027-06-01')
    r.at('2027-06-03T04:17:00Z').refresh()
    r.at('2027-06-03T04:27:00Z').refresh_ucl()
    tell(found, 'forecast', forecast_facts(r, r.at('2027-06-05T05:45:00Z').forecast()))
    d = r.raw()
    tell(found, 'final', d[[c for c in ('home_team', 'away_team', 'kickoff_utc', 'p_home', 'p_draw', 'p_away', 'research_p_home',
                                        'research_p_away', 'market_p_home', 'market_p_away') if c in d]].to_dict('records'))
    tell(found, 'picks', picks(r))
    r.at('2027-06-06T04:27:00Z').refresh_ucl()
    tell(found, 'review', review_facts(r, r.at('2027-06-08T07:30:00Z').review()))
    tell(found, 'one-time reviews', r.performance('one_time_reviews.json'))
    tell(found, 'graded', graded(r, '2027-06-01'))


def season_end(r, found):
    """The last day (thirty matches at one hour), the Championship play-off final, then weeks without a match."""
    keep(r.world, ('EPL', 'LaLiga', 'SerieA', 'Championship'), others_until='2027-05-29')
    r.world['matches'] = [m for m in r.world['matches'] if m['season'] == 2026 and not (m['league'] == 'UCL' and m['stage'] == 'FINAL')]
    r.at('2027-05-28T04:17:00Z').refresh()
    tell(found, 'forecast 29 May', forecast_facts(r, r.at('2027-05-29T05:45:00Z').forecast()))
    tell(found, 'picks 29 May', picks(r))
    tell(found, 'forecast 30 May', forecast_facts(r, r.at('2027-05-30T05:45:00Z').forecast()))
    tell(found, 'picks 30 May', picks(r))
    tell(found, 'lucky', lucky_set(r))
    tell(found, 'closing quotes', step_facts(r.at('2027-05-30T13:55:00Z').closing()))
    tell(found, 'refresh', refresh_facts(r.at('2027-06-01T04:17:00Z').refresh()))
    tell(found, 'review', review_facts(r, r.at('2027-06-01T07:30:00Z').review()))
    tell(found, 'graded', graded(r, '2027-05-28'))
    tell(found, 'no matches', forecast_facts(r, r.at('2027-06-10T05:45:00Z').forecast()))
    tell(found, 'review without matches', review_facts(r, r.at('2027-06-11T07:30:00Z').review()))
    front = r.repo / 'football_output_v2/performance/README.md'
    tell(found, 'front page', front.read_text(encoding='utf-8')[:1500] if front.exists() else 'none')


def new_season(r, found):
    """August 2027: the Championship starts a week before the Premier League, two before Serie A, three before Germany."""
    leagues = ('EPL', 'Championship', 'Eredivisie', 'SuperLig')
    keep(r.world, leagues, others_until='2027-08-31')
    r.at('2027-06-10T04:17:00Z').refresh()
    r.at('2027-06-10T04:27:00Z').refresh_ucl()
    new = {k: v['up'] for k, v in r.world['changes'].items()}
    tell(found, 'new clubs', {k: new[k] for k in leagues})
    tell(found, 'forecast 7 Aug', forecast_facts(r, r.at('2027-08-07T05:45:00Z').forecast()))
    tell(found, 'picks 7 Aug', picks(r))
    tell(found, 'refresh 10 Aug', refresh_facts(r.at('2027-08-10T04:17:00Z').refresh()))
    tell(found, 'review 10 Aug', review_facts(r, r.at('2027-08-10T07:30:00Z').review()))
    tell(found, 'graded 10 Aug', graded(r, '2027-08-05'))
    tell(found, 'forecast 14 Aug', forecast_facts(r, r.at('2027-08-14T05:45:00Z').forecast()))
    tell(found, 'picks 14 Aug', picks(r))
    alarms = r.performance('lost_pick_alarms.json')
    tell(found, 'alarms', alarms)


def summer(r, found):
    """Only the refreshes, from the last results of one season to the first of the next (new files appear league by
    league, the last on 30 August)."""
    for day in ('2027-06-10', '2027-07-02', '2027-07-15', '2027-08-09', '2027-08-17', '2027-08-24', '2027-08-31', '2027-09-20'):
        tell(found, f'refresh {day}', refresh_facts(r.at(f'{day}T04:17:00Z').refresh()))
    for day in ('2027-07-02', '2027-09-20'):
        tell(found, f'UCL refresh {day}', refresh_facts(r.at(f'{day}T04:27:00Z').refresh_ucl()))


def one_forecast(r, found, at='2027-01-16T05:45:00Z', leagues=('EPL', 'Bundesliga'), review=True, **modes):
    keep(r.world, leagues, others_until='2027-01-14')
    r.at('2027-01-14T04:17:00Z').refresh()
    r.modes(**modes)
    tell(found, 'modes', r.world['modes'])
    step = r.at(at).forecast()
    tell(found, 'forecast', forecast_facts(r, step))
    d = r.raw()
    if len(d):
        tell(found, 'sources', {c: d[c].value_counts(dropna=False).to_dict() for c in ('fixture_source', 'odds_source',
                                'odds_schedule_provider') if c in d})
    tell(found, 'line history', step_facts(r.at('2027-01-16T09:05:00Z').line_history()))
    first = min(m['kickoff'] for m in r.world['matches'] if m['kickoff'] > '2027-01-16T10')
    tell(found, 'closing quotes', step_facts(r.at(iso(when(first) - timedelta(minutes=5))).closing()))
    if review:
        tell(found, 'review', review_facts(r, r.at('2027-01-17T07:30:00Z').review()))


def free_feeds_down(r, found):
    one_forecast(r, found, pinnapi='down', pinnodds='down')


def all_odds_down(r, found):
    one_forecast(r, found, pinnapi='down', pinnodds='down', the_odds_api='down')


def odds_empty(r, found):
    one_forecast(r, found, pinnapi='empty', pinnodds='empty', the_odds_api='empty')


def out_of_credits(r, found):
    one_forecast(r, found, pinnapi='down', pinnodds='down', the_odds_api='credits')


def keys_expired(r, found):
    one_forecast(r, found, pinnapi='401', pinnodds='401', the_odds_api='401', fdorg='401')


def odds_new_format(r, found):
    one_forecast(r, found, pinnapi='new_format', pinnodds='new_format', the_odds_api='new_format')


def results_late(r, found):
    """A normal forecast, then the results sources fail in turn before each day's review."""
    keep(r.world, ('EPL', 'SuperLig'), others_until='2027-01-14')
    r.at('2027-01-14T04:17:00Z').refresh()
    r.modes(espn='new_format', news='html', weather='down')
    tell(found, 'forecast, ESPN and news in a new format', forecast_facts(r, r.at('2027-01-16T05:45:00Z').forecast()))
    tell(found, 'picks', picks(r))
    for day, modes in (('19', {'fdorg': 'down', 'fdcouk': 'down'}), ('20', {'fdorg': '401', 'fdcouk': 'html'}),
                       ('21', {'fdorg': 'new_format', 'fdcouk': 'new_format'}), ('22', {})):
        r.modes(**modes)
        step = r.at(f'2027-01-{day}T04:17:00Z').refresh()
        tell(found, f'refresh {day} Jan {modes}', refresh_facts(step))
        step = r.at(f'2027-01-{day}T04:27:00Z').refresh_ucl()
        tell(found, f'UCL refresh {day} Jan {modes}', refresh_facts(step))
        tell(found, f'review {day} Jan {modes}', review_facts(r, r.at(f'2027-01-{day}T07:30:00Z').review()))
    tell(found, 'graded', graded(r, '2027-01-15'))


NAMES = ('control', 'changes', 'clock_march', 'clock_october', 'knockouts', 'finals', 'season_end', 'summer', 'new_season',
         'free_feeds_down', 'all_odds_down', 'odds_empty', 'out_of_credits', 'keys_expired', 'odds_new_format', 'results_late')
SCENARIOS = {name: globals()[name] for name in NAMES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names', nargs='+')
    for name in ('base', 'world', 'runs'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    args = parser.parse_args()
    for name in args.names:
        r = Rehearsal(name, args.base, json.loads(args.world.read_text(encoding='utf-8')), args.runs)
        found = {}
        try:
            SCENARIOS[name.replace('-', '_')](r, found)
        finally:
            (r.folder / 'found.json').write_text(json.dumps(found, indent=1, ensure_ascii=False, default=str), encoding='utf-8')


if __name__ == '__main__':
    main()
