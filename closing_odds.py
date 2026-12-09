"""Pre-kickoff quote collection and evidence-only CLV reporting."""
import argparse
from datetime import datetime,timedelta,timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time

VERSION='local-closing-quotes-v4'
PREVIOUS_VERSION='local-closing-quotes-v3'
OLDER_VERSION='local-closing-quotes-v2'
LEGACY_VERSION='local-closing-quotes-v1'
PRE_KICKOFF_WINDOW_SECONDS=6*60
RESERVATION_DAY_ENDED='RESERVATION_DAY_ENDED'
LABELS={'home':'Home win','away':'Away win','over_1_5':'Over 1.5','under_3_5':'Under 3.5','btts_yes':'Both Teams to Score - Yes','home_draw':'Double Chance 1X','draw_away':'Double Chance X2','home_away':'Double Chance 12'}


from asian_handicap import LINES, label as handicap_label, parse_label as parse_handicap
LABELS.update({handicap_label(s,p):handicap_label(s,p) for s in ('home','away') for p in LINES})
LABELS['draw'] = 'Draw'
# Extra selections that only the bet365 vs Pinnacle list can hold.
LABELS.update({'over_2_5':'Over 2.5','under_2_5':'Under 2.5','under_1_5':'Under 1.5','over_3_5':'Over 3.5','btts_no':'Both Teams to Score - No'})
BET365_TARGET='bet365:'


def digest(data):return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def normalize(source,payload,observed,version=VERSION):
    """Complete same-book markets, timestamped before kickoff; no synthetic prices."""
    from performance_tracking import utc,number
    from football_value_pipeline_v2_standalone import canonical_team_key,devig
    from double_chance import parse_quotes
    if not isinstance(payload,dict) or not isinstance(payload.get('bookmakers',[]),list):raise ValueError('Malformed odds response')
    kick=utc(source.get('kickoff_utc'));pk=utc(payload.get('commence_time'))
    if not kick or not pk or abs((pk-kick).total_seconds())>1 or str(payload.get('id'))!=str(source.get('odds_event_id')) or not 0<(kick-observed).total_seconds()<=PRE_KICKOFF_WINDOW_SECONDS or any(canonical_team_key(str(payload.get(k,'')))!=canonical_team_key(str(source.get(k,''))) for k in ('home_team','away_team')):raise ValueError('Closing event/timing mismatch')
    quotes=[]
    for book in payload.get('bookmakers',[]):
        if not isinstance(book,dict) or not isinstance(book.get('markets',[]),list):continue
        key=str(book.get('key','')).lower()
        if version in (VERSION,PREVIOUS_VERSION) and key == 'onexbet':key = '1xbet'
        if key not in (('pinnacle','1xbet','bet365') if version==VERSION else ('pinnacle','1xbet')):continue
        for market in book.get('markets',[]):
            if not isinstance(market,dict) or not isinstance(market.get('outcomes',[]),list):continue
            updated=utc(market.get('last_update') or book.get('last_update'))
            if not updated or not 0<=(observed-updated).total_seconds()<=120 or updated>=kick:continue
            mk=market.get('key');outcomes=market.get('outcomes',[]);pairs=[]
            if mk=='h2h':
                names={canonical_team_key(source['home_team']):'home',canonical_team_key(source['away_team']):'away','draw':'draw'}
                values={};duplicate=False
                for o in outcomes:
                    if not isinstance(o,dict):continue
                    k=names.get(canonical_team_key(str(o.get('name',''))));v=number(o.get('price'),min_value=1.000001)
                    if k and v:
                        if k in values:duplicate=True
                        values[k]=v
                if not duplicate and set(values)=={'home','draw','away'} and .98<=sum(1/v for v in values.values())<=1.20:
                    probabilities=devig([values[k] for k in ('home','draw','away')],method='power')
                    pairs=[(k,values[k],float(probabilities[i]),'power_complete_1x2') for i,k in enumerate(('home','draw','away'))]
            elif mk in ('totals','alternate_totals','btts'):
                for point in ([None] if mk=='btts' else [1.5,2.5,3.5]):
                    values={};duplicate=False
                    for o in outcomes:
                        if not isinstance(o,dict):continue
                        if o.get('point')!=point:continue
                        k=str(o.get('name','')).lower();v=number(o.get('price'),min_value=1.000001)
                        allowed=('yes','no') if mk=='btts' else ('over','under')
                        if k in allowed and v:
                            if k in values:duplicate=True
                            values[k]=v
                    allowed=('yes','no') if mk=='btts' else ('over','under')
                    if duplicate or set(values)!=set(allowed) or not .98<=sum(1/v for v in values.values())<=1.20:continue
                    probs=devig([values[k] for k in allowed],method='power')
                    pairs.extend((('btts_'+k if mk=='btts' else k+'_'+str(point).replace('.','_')),values[k],float(probs[i]),'power_complete_binary') for i,k in enumerate(allowed))
            elif version==VERSION and mk in ('spreads','alternate_spreads','draw_no_bet'):
                from asian_handicap import parse_quotes as parse_handicap_quotes
                offers=parse_handicap_quotes({**payload,'bookmakers':[{**book,'markets':[market]}]},observed)
                pairs=[(handicap_label(q['side'],q['line']),q['price'],None,'split_settlement_fair_probability_unavailable') for q in offers]
            elif mk=='double_chance':
                dc=parse_quotes({**payload,'bookmakers':[{**book,'markets':[market]}]})
                pairs=[(k,dc['market_reference_dc_'+k+'_odds'],dc['market_p_'+k],'proportional_overlap_sum_two') for k in (('home_draw','draw_away') if version==LEGACY_VERSION else ('home_draw','draw_away','home_away')) if 'market_p_'+k in dc]
            for selection,price,p,method in pairs:
                quotes.append({'bookmaker':key,'selection':selection,'decimal_odds':price,'fair_probability':p,'devig_method':method,'updated_at_utc':updated.isoformat()})
    # At most one quote per bookmaker/selection; newest market wins deterministically.
    unique={}
    for q in sorted(quotes,key=lambda x:x['updated_at_utc']):unique[(q['bookmaker'],q['selection'])]=q
    return {'version':version,'observed_at_utc':observed.isoformat(),'fixture':{k:source.get(k) for k in ('league','home_team','away_team','kickoff_utc','odds_event_id')},'payload':payload,'quotes':list(unique.values()),'provenance':'local_clock_live_feed; content hash is not independent proof of capture time; last observed near kickoff, not guaranteed official closing price'}


def equivalent(a,b):
    # Moved verbatim from the archived totals-anchor trial, which this check used to import.
    if isinstance(a,bool) or isinstance(b,bool):return type(a)==type(b) and a==b
    if isinstance(a,dict) and isinstance(b,dict):return set(a)==set(b) and all(equivalent(a[k],b[k]) for k in a)
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    if isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):return math.isfinite(a) and math.isfinite(b) and abs(a-b)<1e-9
    return a==b


def load_observations(root,clock=None):
    rows=[];rejected=[]
    for path in sorted((root/'closing_odds/observations').glob('*.json')):
        try:
            d=json.loads(path.read_text(encoding='utf-8-sig'))
            if digest(d)!=path.stem or d.get('version') not in (VERSION,PREVIOUS_VERSION,OLDER_VERSION,LEGACY_VERSION):raise ValueError('Hash')
            from performance_tracking import utc
            observed=utc(d['observed_at_utc'])
            if not observed or (clock is not None and observed>clock):raise ValueError('Clock')
            expected=normalize(d['fixture'],d['payload'],observed,version=d['version'])
            if not equivalent(d,expected):raise ValueError('Quote calculation')
            rows.append(d)
        except (ValueError,TypeError,KeyError,OSError):rejected.append(path.name)
    return rows,rejected


def fetch(api,source,markets):
    from football_value_pipeline_v2_standalone import THE_ODDS_API_BASE,LEAGUES
    event=str(source.get('odds_event_id',''))
    if not re.fullmatch(r'[A-Za-z0-9_-]+',event):raise ValueError('Invalid odds event')
    league=next(l for l in LEAGUES.values() if l.name==source['league'])
    from odds_provider import event_request  # provider switch on: Pinnacle via the providers in order
    return api._get_json(f'{THE_ODDS_API_BASE}/sports/{league.odds_api_sport_key}/events/{event}/odds',f'closing_v1_{event}.json',ttl=timedelta(seconds=0),force_refresh=True,allow_stale=False,params={'bookmakers':('pinnacle' if any('spreads' in m for m in markets) else 'pinnacle,onexbet')+(',bet365' if source.get('_closing_bet365') else ''),'markets':','.join(sorted(markets)),'oddsFormat':'decimal','dateFormat':'iso'},**event_request(api,league,source,markets,max_age_seconds=30))


def collection_targets(root, predictions, picks):
    """Retain frozen selections even after a new forecast changes the shortlist."""
    from performance_tracking import snapshots, frozen_rows, fixture_key
    archive = snapshots(root)
    frozen_picks = frozen_rows(archive, 'shortlist') + frozen_rows(archive, 'shortlist', latest=True)
    sources = {fixture_key(row): row for row in frozen_rows(archive, 'predictions')}
    sources.update({fixture_key(row): row for row in predictions})
    selected = {}
    for pick in frozen_picks + picks:
        selected.setdefault(fixture_key(pick), set()).add(pick.get('market'))
    # bet365 vs Pinnacle entries: separate list, tracked for closing-line value.
    from bet365_pinnacle import frozen_entries, FILE as BET365_FILE
    from performance_tracking import read_csv
    from prediction_runs import resolve_raw
    for entry in frozen_entries(root, archive) + read_csv(resolve_raw(root/'raw')/BET365_FILE):
        selected.setdefault(fixture_key(entry), set()).add(BET365_TARGET+str(entry.get('market')))
    # Cagey-tier picks (a separate list): every archived and current pick's exact AH line.
    from price_edge_tracking import archived_tier_rows
    from price_edge_cagey_shortlist import TIER_FILE
    for pick in archived_tier_rows(root, archive) + read_csv(resolve_raw(root/'raw')/TIER_FILE):
        selected.setdefault(fixture_key(pick), set()).add(pick.get('market'))
    # Master-shortlist picks (graded too): a below-threshold fill may be a line no other list holds. Both masters:
    # the live one (since 14 Nov 2026 the new master, whose file lists every nominated offer: only its ranked picks
    # count) and the old master in shadow (master_shortlist_old.csv), graded beside it.
    from master_shortlist import FILE as MASTER_FILE, OLD_FILE as OLD_MASTER_FILE, is_pick
    for name in (MASTER_FILE, OLD_MASTER_FILE):
        for pick in archived_tier_rows(root, archive, name) + read_csv(resolve_raw(root/'raw')/name):
            if is_pick(pick):
                selected.setdefault(fixture_key(pick), set()).add(pick.get('market'))
    # Today's master in shadow (master_shortlist_new.csv) since the strong release: the rollback baseline is graded.
    import master_reconciliation as mr
    baseline_file = mr.load_config()['file']
    for pick in archived_tier_rows(root, archive, baseline_file) + read_csv(resolve_raw(root/'raw')/baseline_file):
        if pick.get('new_master_decision') == 'SHORTLISTED':
            selected.setdefault(fixture_key(pick), set()).add(pick.get('market'))
    # The strong-team master (shadow, Phase 4c) is graded too: only its ranked picks count.
    from master_strong import load_config as strong_config
    strong_file = strong_config()['file']
    for pick in archived_tier_rows(root, archive, strong_file) + read_csv(resolve_raw(root/'raw')/strong_file):
        if pick.get('strong_decision') == 'SHORTLISTED':
            selected.setdefault(fixture_key(pick), set()).add(pick.get('market'))
    # Archived predictions outside the frozen shortlist do not expand collection.
    current = {fixture_key(row) for row in predictions}
    keys = current | (set(selected) & set(sources))
    return [({**sources[key], '_closing_bet365': True} if any(str(m).startswith(BET365_TARGET) for m in selected.get(key, ()))
             else sources[key], selected.get(key, set())) for key in sorted(keys)]


def has_handicap(selected):
    """A handicap selection makes fetch() request Pinnacle (and bet365) only, never 1xBet."""
    return any(parse_handicap(str(m).removeprefix(BET365_TARGET)) for m in selected)


def same_fixture_observations(source, observations):
    from performance_tracking import fixture_key, utc
    return [obs for obs in observations
            if fixture_key(obs['fixture']) == fixture_key(source)
            and obs['fixture'].get('odds_event_id') == source.get('odds_event_id')
            and utc(obs['fixture'].get('kickoff_utc')) == utc(source.get('kickoff_utc'))]


# One retry per fixture covers a quote that was stale on the first request.
# From 17 Oct to 8 Nov 2026, 34 fixtures were requested 2-12 times each and no
# retry added a single quote: the missing ones were never offered (a Pinnacle
# 1.5 line absent from alternate totals) or never requested (1xBet when the
# request was Pinnacle-only), so further requests only spent credits.
MAX_REQUESTS_PER_FIXTURE = 2
# Failed requests count towards the same cap (9 Dec 2026). Before, only stored observations counted, so a fixture
# whose every answer failed (an event the provider no longer lists, or a response whose kickoff or teams differ from
# the frozen forecast) was requested again on every 45-second poll: on 5 Dec 2026 one such fixture spent 8 of its
# group's 12 reserved requests. Kept in closing_odds/failed_requests.json, keyed by event and kickoff.
FAILED_REQUESTS = 'closing_odds/failed_requests.json'
FAILED_REQUESTS_KEEP_DAYS = 3


def failure_key(source):
    from performance_tracking import utc
    kick = utc(source.get('kickoff_utc'))
    return f"{source.get('odds_event_id', '')}|{kick.isoformat() if kick else ''}"


def load_failures(root):
    from performance_tracking import load_json
    data = load_json(Path(root)/FAILED_REQUESTS, {})
    if not isinstance(data, dict):
        return {}
    return {str(k): v for k, v in data.items() if isinstance(v, int) and not isinstance(v, bool) and v > 0}


def merge_failures(*maps, clock=None):
    """Per-key maximum (sessions are serialised, so a later file only ever adds), dropping old kickoffs."""
    from performance_tracking import utc
    merged = {}
    for counts in maps:
        for key, value in counts.items():
            merged[key] = max(merged.get(key, 0), value)
    if clock is not None:
        floor = clock-timedelta(days=FAILED_REQUESTS_KEEP_DAYS)
        merged = {k: v for k, v in merged.items() if (kick := utc(k.rpartition('|')[2])) is None or kick >= floor}
    return dict(sorted(merged.items()))


def retries_exhausted(source, observations, failures=None):
    return (len(same_fixture_observations(source, observations))
            + (failures or {}).get(failure_key(source), 0)) >= MAX_REQUESTS_PER_FIXTURE


def event_not_found(exc):
    """The provider answered that it has no such event (HTTP 404 on the last attempt): one fixture's problem, not an
    outage. On 6 Dec 2026 one archived event the Odds API no longer listed ended two standby sessions."""
    from odds_provider_health import OddsProviderError
    if not isinstance(exc, OddsProviderError) or exc.category != 'HTTP_ERROR':
        return False
    statuses = [a.get('http_status') for a in exc.attempts or [] if isinstance(a, dict) and 'http_status' in a]
    return bool(statuses) and statuses[-1] == 404


def required_quotes(source, selected, observations):
    """Missing exact-market quotes stay retryable, up to the per-fixture cap, until the window closes.

    Only bookmakers the request asks for are expected: fetch() asks for Pinnacle
    alone when a handicap is selected, so 1xBet quotes cannot arrive then.
    """
    bet365 = {m[len(BET365_TARGET):] for m in selected if str(m).startswith(BET365_TARGET)}
    selections = {key for key, label in LABELS.items() if label in selected}
    selections.update(market for market in selected if parse_handicap(market))
    if not selections and not bet365:selections = {'home', 'draw', 'away'}
    books = ('pinnacle',) if has_handicap(selected) else ('1xbet','pinnacle')
    expected = {(book, selection) for selection in selections for book in (('pinnacle',) if parse_handicap(selection) else books)}
    expected |= {(book, key) for key, label in LABELS.items() if label in bet365 for book in ('bet365', 'pinnacle')}
    actual = {(q['bookmaker'], q['selection']) for obs in same_fixture_observations(source, observations)
              for q in obs['quotes']}
    return expected - actual


def low_credits(root, api=None):
    """Zero-credit guard: with no Odds API credits left on any key, collect picks only. With the provider switch
    on, the providers decide instead (the Odds API is only their final fallback)."""
    from odds_provider import active_router
    if active_router(api) is not None:
        return False
    from odds_api_usage import UsageLedger, seeded_ledger
    usage = getattr(api, 'usage', None)
    usage = usage if isinstance(usage, UsageLedger) else seeded_ledger(Path(root).parent)
    return not usage.allows_optional()


def collect_once(root,api,clock=None,limit=100,fetcher=None,reservation_id=None):
    from performance_tracking import read_csv,utc,now_utc,write_json,load_json
    start=clock or now_utc();budget_path=root/'closing_odds/request_budget.json';budget=load_json(budget_path,{})
    used=budget.get('requests',0) if budget.get('date')==start.date().isoformat() else 0
    cap=min(limit,max(0,100-used))
    reservation = None
    if reservation_id is not None:
        reservation = budget.get('reservations', {}).get(reservation_id)
        if not reservation or reservation.get('status') != 'reserved':
            raise ValueError('Missing or expired committed request reservation')
        if budget.get('date') != start.date().isoformat():
            # A reservation belongs to the UTC day it was made on, as does the provider's daily allowance. A session
            # still running at UTC midnight stops cleanly (no request) instead of failing; the standby then reserves
            # on the new day, from a budget that starts again at 0.
            status = {'checked_at_utc':start.isoformat(),'requests':0,'written':0,'errors':[],'request_limit':limit,
                      'daily_requests':0,'daily_request_cap':100,'eligible_fixtures':0,'already_complete_fixtures':0,
                      'reason':RESERVATION_DAY_ENDED,'coverage_checks':[],'reservation_id':reservation_id,
                      'reservation_used':reservation['used'],'reservation_allowance':reservation['allowance']}
            write_json(root/'closing_odds/collector_status.json',status);return status
        cap = min(limit, max(0, reservation['allowance']-reservation['used']))
    observations,_=load_observations(root,start)
    failures=load_failures(root)
    from prediction_runs import resolve_raw
    raw=resolve_raw(root/'raw')
    predictions=read_csv(raw/'all_leagues_predictions.csv')
    picks=read_csv(raw/'conservative_bet_shortlist.csv')
    targets=collection_targets(root,predictions,picks)
    targets.sort(key=lambda item:(not bool(item[1]),str(item[0].get('kickoff_utc',''))))
    count=0;written=0;errors=[];checks=[];eligible=0;complete=0;capped=0;skipped_low=0
    low=low_credits(root,api)
    for source,selected in targets:
        event=str(source.get('odds_event_id',''));kick=utc(source.get('kickoff_utc'))
        if not event or not kick or not 0<(kick-start).total_seconds()<=PRE_KICKOFF_WINDOW_SECONDS:continue
        eligible+=1
        if not required_quotes(source,selected,observations):complete+=1;continue
        if retries_exhausted(source,observations,failures):capped+=1;continue
        if low and not selected:skipped_low+=1;continue  # Fixtures without a pick are optional.
        if count>=cap:continue
        markets={'h2h','totals'}
        labels={str(m).removeprefix(BET365_TARGET) for m in selected}
        if any(m in ('Over 1.5','Under 3.5','Under 1.5','Over 3.5') for m in labels):markets.add('alternate_totals')
        if any(str(m).startswith('Both Teams to Score') for m in labels):markets.add('btts')
        if any(str(m).startswith('Double Chance') for m in labels):markets.add('double_chance')
        if any(parse_handicap(m) for m in labels):markets.update(('spreads','alternate_spreads','draw_no_bet'))
        count+=1
        if reservation is not None:
            reservation['used'] += 1
        else:
            budget = {**(budget if budget.get('date')==start.date().isoformat() else {}),
                      'date':start.date().isoformat(),'requests':used+count,'daily_request_cap':100}
        write_json(budget_path,budget)
        try:
            payload=(fetcher or fetch)(api,source,markets)
            observed=clock or now_utc()  # RESPONSE time, never request-start time.
            from odds_provider_health import checkpoint
            checkpoint(root, observed)
            d=normalize(source,payload,observed);directory=root/'closing_odds/observations';directory.mkdir(parents=True,exist_ok=True);path=directory/(digest(d)+'.json')
            if not path.exists():
                with path.open('x',encoding='utf-8') as f:json.dump(d,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
                written+=1
            observations.append(d)
            missing=required_quotes(source,selected,observations)
            checks.append({'event_id':event,'requested_markets':sorted(markets),
                'returned_bookmakers':sorted({str(b.get('key','')) for b in payload.get('bookmakers',[]) if isinstance(b,dict)}),
                'missing_required_quotes':[{'bookmaker':b,'selection':s} for b,s in sorted(missing)]})
        except Exception as exc:
            from odds_provider_health import checkpoint, OddsProviderError
            failed_at = clock or now_utc()
            if event_not_found(exc):
                checkpoint(root, failed_at)  # The provider answered: no outage is recorded and the session goes on.
                errors.append({'event_id':event,'at_utc':failed_at.isoformat(),'category':'EVENT_NOT_FOUND',
                               'error':type(exc).__name__,'attempts':exc.attempts})
            else:
                state = checkpoint(root, failed_at, exc)
                errors.append({'event_id':event, **state['last_failure']})
                if isinstance(exc, OddsProviderError):
                    break  # Stop this session; never spin on exhausted/throttled keys (not the fixture's fault).
            # The fixture's own failure (event not listed, mismatched response, network): it counts towards the cap.
            key=failure_key(source);failures[key]=failures.get(key,0)+1
            write_json(root/FAILED_REQUESTS,merge_failures(failures,clock=start))
    reason=('NO_FIXTURES_IN_PRE_KICKOFF_WINDOW' if not eligible else
            'ALL_REQUIRED_QUOTES_ALREADY_COLLECTED' if complete==eligible else
            'DAILY_REQUEST_CAP_REACHED' if used>=100 and reservation is None else
            'REQUEST_LIMIT_REACHED' if count>=cap and not count else 'CHECKED_ELIGIBLE_FIXTURES')
    status={'checked_at_utc':start.isoformat(),'requests':count,'written':written,'errors':errors,'request_limit':limit,'daily_requests':used if reservation is not None else used+count,'daily_request_cap':100,
            'eligible_fixtures':eligible,'already_complete_fixtures':complete,'reason':reason,'coverage_checks':checks}
    if capped:status['retry_cap_reached_fixtures']=capped
    if skipped_low:status['skipped_low_credit_fixtures']=skipped_low
    if reservation is not None:
        status.update(reservation_id=reservation_id,reservation_used=reservation['used'],
                      reservation_allowance=reservation['allowance'])
    write_json(root/'closing_odds/collector_status.json',status);return status


def evaluate(root,archive,clock, *, latest=False):
    from performance_tracking import frozen_rows,fixture_key,utc,number
    observations,rejected=load_observations(root,clock);picks=frozen_rows(archive,'shortlist',latest=latest);rows=[]
    books=('1xbet','pinnacle','bet365') if any(parse_handicap(p.get('market')) for p in picks) else ('1xbet','pinnacle')
    for pick in picks:
        key=fixture_key(pick)
        market=pick.get('market')
        selection=market if parse_handicap(market) else next((k for k,v in LABELS.items() if v==market),None)
        entry=number(pick.get('offered_decimal_odds'),min_value=1.000001)
        item={**pick,'entry_price_basis':'frozen offered quote; accepted execution unverified','closing':{}}
        if utc(pick['kickoff_utc'])>clock:
            item['closing']={book:{'status':'PENDING_KICKOFF'} for book in books}
            rows.append(item);continue
        for book in books:
            candidates=[]
            for obs in observations:
                if fixture_key(obs['fixture'])!=key or utc(obs['fixture']['kickoff_utc'])!=utc(pick['kickoff_utc']) or utc(obs['observed_at_utc'])<utc(pick['snapshot_captured_utc']):continue
                if pick.get('odds_event_id') and obs['fixture'].get('odds_event_id') != pick['odds_event_id']:
                    continue
                q=next((x for x in obs['quotes'] if x['bookmaker']==book and x['selection']==selection),None)
                # For Pinnacle double chance, coherent 1X2 sums provide FAIR probabilities only, never prices.
                if q is None and book=='pinnacle' and selection in ('home_draw','draw_away','home_away'):
                    hda={x['selection']:x for x in obs['quotes'] if x['bookmaker']==book and x['selection'] in ('home','draw','away')}
                    if set(hda)=={'home','draw','away'} and len({x['updated_at_utc'] for x in hda.values()})==1:
                        sides={'home_draw':('home','draw'),'draw_away':('draw','away'),'home_away':('home','away')}[selection];q={'decimal_odds':None,'fair_probability':sum(hda[s]['fair_probability'] for s in sides),'updated_at_utc':hda['draw']['updated_at_utc'],'devig_method':'power_1x2_sum_no_synthetic_price'}
                if q:candidates.append((utc(obs['observed_at_utc']),q,obs))
            if not candidates:
                item['closing'][book]={'status':'MISSING_VALID_PRE_KICKOFF_QUOTE'};continue
            observed,q,obs=max(candidates,key=lambda x:x[0]);price=q['decimal_odds'];cost=number(pick.get('per_stake_cost'),min_value=0) or 0
            item['closing'][book]={'status':'OBSERVED_NEAR_CLOSE','observed_at_utc':observed.isoformat(),'seconds_before_kickoff':(utc(pick['kickoff_utc'])-observed).total_seconds(),**q,'offered_price_clv':entry/price-1 if entry and price and ((book=='1xbet' and str(pick.get('bookmaker','')).lower() in ('1xbet','1xbet.com')) or (parse_handicap(pick.get('market')) and str(pick.get('bookmaker','')).lower()==book)) else None,'fair_close_ev':entry*q['fair_probability']-1-cost if entry and q['fair_probability'] is not None else None,'observation_sha256':digest(obs),'official_close_verified':False}
        rows.append(item)
    groups={}
    for book in books:
        valid=[x['closing'][book] for x in rows if x['closing'][book]['status']=='OBSERVED_NEAR_CLOSE'];values=[x['fair_close_ev'] for x in valid if x['fair_close_ev'] is not None];prices=[x['offered_price_clv'] for x in valid if x['offered_price_clv'] is not None]
        groups[book]={'covered_selections':len(valid),'missing_selections':sum(x['closing'][book]['status']=='MISSING_VALID_PRE_KICKOFF_QUOTE' for x in rows),'pending_selections':sum(x['closing'][book]['status']=='PENDING_KICKOFF' for x in rows),'mean_fair_close_ev':sum(values)/len(values) if values else None,'mean_same_book_offered_price_clv':sum(prices)/len(prices) if prices else None,'positive_fair_close_ev':sum(v>0 for v in values)}
    summary={'version':VERSION,'reviewed_at_utc':clock.isoformat(),'frozen_selections':len(rows),'observations':len(observations),'rejected_files':rejected,'by_bookmaker':groups,'automatic_production_change':False,'note':'Last observed live quote within 6 minutes of scheduled kickoff, market age <=120 seconds. Local timestamps are not independently attested and actual kickoff delays are unknown. Offered quote CLV is not realized execution CLV or guaranteed official closing odds. Missing quotes stay missing.'}
    if latest:
        summary['tracking_basis'] = 'LATEST_PREMATCH_PER_FIXTURE'
    return summary,rows


def evaluate_bet365(root,archive,clock):
    """Closing-line value for frozen bet365 vs Pinnacle entries; evidence only."""
    from bet365_pinnacle import frozen_entries,VERSION as LIST_VERSION
    from performance_tracking import fixture_key,utc,number
    observations,_=load_observations(root,clock);rows=[]
    for entry in frozen_entries(root,archive):
        item={**entry,'closing':{}}
        kick=utc(entry['kickoff_utc'])
        if kick>clock:
            item['closing']={'status':'PENDING_KICKOFF'};rows.append(item);continue
        selection=next((k for k,v in LABELS.items() if v==entry.get('market')),None)
        latest={}
        for obs in observations:
            if fixture_key(obs['fixture'])!=fixture_key(entry) or obs['fixture'].get('odds_event_id')!=entry.get('odds_event_id'):continue
            if utc(obs['observed_at_utc'])<utc(entry['snapshot_captured_utc']):continue
            for book in ('bet365','pinnacle'):
                q=next((x for x in obs['quotes'] if x['bookmaker']==book and x['selection']==selection),None)
                if q and (book not in latest or utc(obs['observed_at_utc'])>latest[book][0]):latest[book]=(utc(obs['observed_at_utc']),q)
        entry_price=number(entry.get('bet365_decimal_odds'),min_value=1.000001)
        close_price=latest.get('bet365',(None,{}))[1].get('decimal_odds')
        close_fair=latest.get('pinnacle',(None,{}))[1].get('fair_probability')
        item['closing']={'status':'OBSERVED_NEAR_CLOSE' if latest else 'MISSING_VALID_PRE_KICKOFF_QUOTE',
            'bet365_closing_odds':close_price,'pinnacle_closing_fair_probability':close_fair,
            'bet365_price_clv':entry_price/close_price-1 if entry_price and close_price else None,
            'ev_vs_pinnacle_closing_fair':entry_price*close_fair-1 if entry_price and close_fair is not None else None,
            'official_close_verified':False}
        rows.append(item)
    def mean(key):
        values=[r['closing'][key] for r in rows if r['closing'].get(key) is not None]
        return (sum(values)/len(values) if values else None),len(values)
    clv,n_clv=mean('bet365_price_clv');fair,n_fair=mean('ev_vs_pinnacle_closing_fair')
    return {'version':LIST_VERSION,'reviewed_at_utc':clock.isoformat(),'frozen_entries':len(rows),
        'pending_entries':sum(r['closing']['status']=='PENDING_KICKOFF' for r in rows),
        'missing_closing_quotes':sum(r['closing']['status']=='MISSING_VALID_PRE_KICKOFF_QUOTE' for r in rows),
        'mean_bet365_price_clv':clv,'bet365_price_clv_n':n_clv,
        'mean_ev_vs_pinnacle_closing_fair':fair,'ev_vs_pinnacle_closing_fair_n':n_fair,
        'note':'Separate from every shortlist. Near-kickoff feed quotes, not verified official closing prices or executed bets.'},rows


def review(root,archive,clock):
    from performance_tracking import write_json
    dest=root/'performance/closing_odds'
    summary,rows=evaluate(root,archive,clock,latest=True)
    first,first_rows=evaluate(root,archive,clock)
    first['tracking_basis']='FIRST_PREMATCH_PER_FIXTURE'
    write_json(dest/'summary.json',summary)
    write_json(dest/'selections.json',rows)
    write_json(dest/'first_prediction_summary.json',first)
    write_json(dest/'first_prediction_selections.json',first_rows)
    bet365,bet365_rows=evaluate_bet365(root,archive,clock)
    write_json(dest/'bet365_vs_pinnacle_summary.json',bet365)
    write_json(dest/'bet365_vs_pinnacle_entries.json',bet365_rows)
    (dest/'report.md').write_text(
        '# Closing quote evidence\n\n'
        'Primary comparison: latest eligible archived selection per match, matching headline ROI. '
        'First-entry reference is retained separately; older experiment baselines are unchanged.\n\n'
        +summary['note']+'\n\n## Latest selections — headline ROI cohort\n\n'
        +json.dumps(summary['by_bookmaker'],indent=2)
        +'\n\n## First-entry reference\n\n'+json.dumps(first['by_bookmaker'],indent=2)+'\n',encoding='utf-8')
    return summary


def validate_report(root):
    from performance_tracking import load_json,snapshots,utc
    dest=root/'performance/closing_odds'
    actual=load_json(dest/'summary.json',{})
    latest=actual.get('tracking_basis')=='LATEST_PREMATCH_PER_FIXTURE'
    archive=snapshots(root);clock=utc(actual['reviewed_at_utc'])
    summary,rows=evaluate(root,archive,clock,latest=latest)
    if summary!=actual or rows!=load_json(dest/'selections.json',[]):
        raise ValueError('Closing evidence reconciliation failed')
    if latest:
        first,first_rows=evaluate(root,archive,clock)
        first['tracking_basis']='FIRST_PREMATCH_PER_FIXTURE'
        if (first!=load_json(dest/'first_prediction_summary.json',{}) or
                first_rows!=load_json(dest/'first_prediction_selections.json',[])):
            raise ValueError('First-entry closing evidence reconciliation failed')
    return True



def pending_window(root, deadline, clock):
    """Do not keep a runner awake once its collection targets are complete."""
    from performance_tracking import read_csv, utc
    observations, _ = load_observations(root,clock)
    from prediction_runs import resolve_raw
    raw = resolve_raw(root/'raw')
    low = low_credits(root)
    failures = load_failures(root)
    return any((kick := utc(source.get('kickoff_utc'))) and clock < kick <= deadline
               and required_quotes(source,selected,observations)
               and not retries_exhausted(source,observations,failures) and not (low and not selected)
               for source,selected in collection_targets(root,
                   read_csv(raw/'all_leagues_predictions.csv'),
                   read_csv(raw/'conservative_bet_shortlist.csv')))


def session_coverage(root, start, end):
    """One collector session's coverage (9 Dec 2026): picks due in the session (kickoff after its start, at or before
    its end) against the Pinnacle quotes captured for them before kickoff. Counted per fixture: a fixture is a pick
    when any list holds a selection on it. Reporting only."""
    from performance_tracking import read_csv, utc
    from prediction_runs import resolve_raw
    observations, _ = load_observations(root, end)
    raw = resolve_raw(root/'raw')
    due = [(source, selected) for source, selected in collection_targets(root,
               read_csv(raw/'all_leagues_predictions.csv'), read_csv(raw/'conservative_bet_shortlist.csv'))
           if selected and (kick := utc(source.get('kickoff_utc'))) and start < kick <= end]
    quoted, complete, missing = 0, 0, []
    for source, selected in due:
        pinnacle = any(q.get('bookmaker') == 'pinnacle' for obs in same_fixture_observations(source, observations)
                       for q in obs['quotes'])
        quoted += pinnacle
        complete += not required_quotes(source, selected, observations)
        if not pinnacle:
            missing.append({k: source.get(k) for k in ('league', 'home_team', 'away_team', 'kickoff_utc',
                                                         'odds_event_id')})
    return {'window_start_utc': start.isoformat(), 'window_end_utc': end.isoformat(), 'picks_due': len(due),
            'picks_with_pinnacle_quote': quoted, 'picks_complete': complete,
            'missing': sorted(missing, key=lambda m: (str(m['kickoff_utc']), str(m['home_team'])))}


COVERAGE_ALARM = 'CLOSING COVERAGE LOW'
COVERAGE_FLOOR = 0.80
COVERAGE_DAYS = 7
GRADED_STATUSES = ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')


def close_coverage(lists, clock, days=COVERAGE_DAYS):
    """The weekly closing-coverage alarm (9 Dec 2026): of the graded picks of the lists given (master and cagey tier)
    kicking off in the `days` days to `clock`, the share with a Pinnacle close (`pinnacle_close_win_share`, as the
    price-edge review grades them). CLOSING COVERAGE LOW under 80%. A pick repeated across runs counts once per list;
    the two lists' counts are added. Reporting only: missing closes stay missing, never backfilled or estimated."""
    from performance_tracking import utc
    def present(value):
        return value not in (None, '') and not (isinstance(value, float) and math.isnan(value))
    result = {'window_days': days, 'floor': COVERAGE_FLOOR, 'window_end_utc': clock.isoformat(), 'lists': {}}
    total = closed = 0
    for name, rows in lists.items():
        seen = {}
        for row in rows:
            kick = utc(row.get('kickoff_utc'))
            if kick is None or not clock-timedelta(days=days) < kick <= clock or row.get('result_status') not in GRADED_STATUSES:
                continue
            key = (kick, row.get('home_team'), row.get('away_team'), row.get('market'))
            seen[key] = seen.get(key, False) or present(row.get('pinnacle_close_win_share'))
        n, c = len(seen), sum(seen.values())
        result['lists'][name] = {'graded': n, 'with_close': c, 'share': c/n if n else None}
        total += n; closed += c
    share = closed/total if total else None
    low = share is not None and share < COVERAGE_FLOOR
    result.update(graded=total, with_close=closed, share=share, low=low,
                  status=COVERAGE_ALARM if low else 'OK' if total else 'NO_GRADED_PICKS',
                  message=(f"{closed} of {total} graded master and cagey picks kicking off in the {days} days to "
                           f"{clock.date().isoformat()} have a Pinnacle close ({share:.0%}; floor "
                           f"{COVERAGE_FLOOR:.0%})." if total else
                           f"No graded master or cagey pick kicked off in the {days} days to {clock.date().isoformat()}."))
    return result


def main(argv=None):
    from api_key_config import load_api_keys
    from football_value_pipeline_v2_standalone import TheOddsAPI
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,default=Path('football_output_v2'));parser.add_argument('--watch',action='store_true');parser.add_argument('--max-requests',type=int,default=100);parser.add_argument('--hours',type=float,default=12)
    parser.add_argument('--api-key-source',choices=('dotenv','environment'),default='dotenv')
    parser.add_argument('--budget-reservation',help='Committed Actions reservation ID')
    parser.add_argument('--stop-when-idle',action='store_true')
    args=parser.parse_args(argv)
    if not 1<=args.max_requests<=1000 or not 0<args.hours<=24:parser.error('Requests must be 1..1000 and hours >0..24')
    load_api_keys(args.api_key_source);key=next((os.getenv(k,'').strip() for k in TheOddsAPI.KEY_ENV_NAMES if os.getenv(k,'').strip()),'')
    if not key:parser.error('Configure an Odds API key using the selected credential source')
    api=TheOddsAPI(key,cache_dir=Path('.football_cache'),force_refresh=True,regions='eu');remaining=args.max_requests;deadline=time.monotonic()+args.hours*3600
    from odds_api_usage import seeded_ledger
    api.usage=seeded_ledger(args.root.parent)  # Start from the committed balances.
    lock=args.root/'closing_odds/collector.lock';lock.parent.mkdir(parents=True,exist_ok=True)
    if lock.exists() and time.time()-lock.stat().st_mtime>1200:lock.unlink()
    try:
        with lock.open('x') as file:file.write(str(os.getpid()))
    except FileExistsError:
        print('Another closing collector is active; skipped.');return 0
    try:
        while True:
            os.utime(lock,None)
            kwargs = {'reservation_id':args.budget_reservation} if args.budget_reservation else {}
            result=collect_once(args.root,api,limit=remaining,**kwargs);remaining-=result['requests']
            if result['requests'] or not args.watch:print(json.dumps(result))
            from odds_provider_health import alert_summary
            if any(error.get('category') in ('CREDITS_EXHAUSTED', 'RATE_LIMITED', 'HTTP_ERROR')
                   for error in result.get('errors', [])) and (message := alert_summary(args.root)):
                print('::error::'+message, flush=True)
                return 1
            if (not args.watch or remaining<=0 or time.monotonic()>=deadline
                    or result['reason']==RESERVATION_DAY_ENDED):break
            if args.stop_when_idle:
                from performance_tracking import now_utc
                clock = now_utc()
                if (result['reason']=='DAILY_REQUEST_CAP_REACHED' or
                        not pending_window(args.root,clock+timedelta(seconds=max(0,deadline-time.monotonic())),clock)):
                    break
            time.sleep(30)
    finally:
        lock.unlink(missing_ok=True)
        record_usage(args.root, api)
    return 0


def record_usage(root, api):
    """One usage record per collector session that called the API; published with the evidence."""
    import odds_api_usage
    from odds_provider import active_router
    router = active_router(api)
    provider = router.summary() if router is not None else None  # provider switch on only
    routed = bool(provider) and any(p.get('requests') for p in provider['providers'].values())
    if not isinstance(getattr(api, 'usage', None), odds_api_usage.UsageLedger) or not (api.usage.calls or routed):
        return None
    record = odds_api_usage.run_record('closing-odds', api.usage, **({'odds_provider': provider} if provider else {}))
    import odds_provider
    projection = odds_provider.projection_for(record, Path(root).parent)  # routed only; reporting only
    if projection:
        record['odds_provider_projection'] = projection
    odds_api_usage.append_log(record, Path(root).parent)
    odds_api_usage.write_step_summary(odds_api_usage.summary_markdown(record)
                                      + ('\n' + odds_provider.summary_markdown(provider) if provider else '')
                                      + ('\n' + odds_provider.projection_markdown(projection) if projection else ''))
    return record


if __name__=='__main__':raise SystemExit(main())



