"""Fixture-aware Actions collection with committed quota reservations.

The plan command uses only the standard library. Collection never replays API
calls when publication races with another main-branch update.
"""
import argparse
from csv_utils import dict_reader
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

from publish_performance import git, merge_snapshots

ROOT = Path('football_output_v2')
DATA = ROOT/'closing_odds'
BUDGET = DATA/'request_budget.json'
# Per-session coverage lines (9 Dec 2026): picks due in each standby session against the quotes captured.
COVERAGE_LOG = DATA/'coverage_log.jsonl'
DAILY_CAP = 100
# GitHub started 2 to 6 of the 65 scheduled runs a day from 28 Nov to 9 Dec 2026 (other scheduled workflows in the
# repository lost runs too), so a run no longer waits for a cron start near kickoff: it stands by while any fixture
# kicks off within this look-ahead and, when its session ends, starts the next run itself (closing-odds.yml).
LOOKAHEAD_HOURS = 24


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else {}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def utc(value):
    value = datetime.fromisoformat(str(value).replace('Z','+00:00'))
    if value.tzinfo is None:
        raise ValueError('Expected timezone-aware kickoff')
    return value.astimezone(timezone.utc)


def plan(repo, clock=None, minutes=18, *, horizon_hours=None):
    """Cheap scheduling gate; the collector revalidates archived identities."""
    clock = clock or datetime.now(timezone.utc)
    if not 1 <= minutes <= 20:
        raise ValueError('Collection horizon must be 1..20 minutes')
    if horizon_hours is not None and not 0 < horizon_hours <= LOOKAHEAD_HOURS:
        raise ValueError(f'Standby horizon must be >0..{LOOKAHEAD_HOURS} hours')
    horizon_seconds = horizon_hours*3600 if horizon_hours is not None else minutes*60
    root = Path(repo)/ROOT
    from prediction_runs import resolve_raw
    files = [resolve_raw(root/'raw')/'all_leagues_predictions.csv']
    # Include archived fixtures so a newer forecast cannot hide a frozen pick.
    files += sorted((root/'performance/snapshots').glob('*/predictions.csv'))
    upcoming = set()
    for file in files:
        if not file.exists():
            continue
        with file.open(encoding='utf-8-sig',newline='') as handle:
            for row in dict_reader(handle):
                try:
                    kick = utc(row.get('kickoff_utc'))
                    event = str(row.get('odds_event_id',''))
                    if re.fullmatch(r'[A-Za-z0-9_-]+',event) and 0 < (kick-clock).total_seconds() <= horizon_seconds:
                        upcoming.add((kick,event))
                except (ValueError, TypeError):
                    continue
    state = read(Path(repo)/BUDGET)
    used = state.get('requests',0) if state.get('date')==clock.date().isoformat() else 0
    if isinstance(used,bool) or not isinstance(used,int) or not 0 <= used <= DAILY_CAP:
        raise ValueError('Invalid persisted closing request budget')
    ready = bool(upcoming) and used < DAILY_CAP
    return {'checked_at_utc':clock.isoformat(), 'ready':ready,
        'reason':'UPCOMING_FIXTURES' if ready else 'DAILY_REQUEST_CAP_REACHED' if used>=DAILY_CAP else 'NO_UPCOMING_FIXTURES',
        'upcoming_fixtures':len(upcoming), 'daily_allowance_remaining':DAILY_CAP-used,
        'watch_until_utc':max(k for k,_ in upcoming).isoformat() if upcoming else None}


def reserve(state, reservation_id, clock, allowance):
    """Reserve before any provider call. Unknown/interrupted usage stays charged."""
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',reservation_id):
        raise ValueError('Invalid reservation ID')
    if not 1 <= allowance <= DAILY_CAP:
        raise ValueError('Allowance must be 1..100')
    day = clock.date().isoformat()
    state = json.loads(json.dumps(state)) if state.get('date')==day else {'date':day,'requests':0}
    used = state.get('requests',0)
    if isinstance(used,bool) or not isinstance(used,int) or not 0 <= used <= DAILY_CAP:
        raise ValueError('Invalid persisted closing request budget')
    reservations = state.setdefault('reservations',{})
    if reservation_id in reservations:
        raise ValueError('Reservation already exists; no collection replay allowed')
    amount = min(allowance, DAILY_CAP-used)
    if not amount:
        return state,0
    state.update(requests=used+amount,daily_request_cap=DAILY_CAP)
    reservations[reservation_id] = {'allowance':amount,'used':0,'status':'reserved',
                                   'reserved_at_utc':clock.isoformat()}
    return state,amount


def settle(remote, local, reservation_id):
    """Release unused allocation only with a known final checkpoint."""
    if not remote.get('date') or not local.get('date') or not local.get('reservations',{}).get(reservation_id):
        raise ValueError('Missing quota checkpoint; keep committed reservation charged')
    if remote.get('date') != local.get('date'):
        return remote  # Never subtract yesterday's reservation from today's cap.
    remote = json.loads(json.dumps(remote))
    held = remote.get('reservations',{}).get(reservation_id)
    done = local.get('reservations',{}).get(reservation_id)
    if not held or not done or held['allowance']!=done['allowance']:
        raise ValueError('Committed quota reservation changed')
    if held['status']=='complete':
        if held['used']!=done['used']:
            raise ValueError('Completed reservation usage changed')
        return remote
    used = done['used']
    if isinstance(used,bool) or not isinstance(used,int) or not 0<=used<=held['allowance']:
        raise ValueError('Invalid final request count')
    remote['requests'] -= held['allowance']-used
    if not 0 <= remote['requests'] <= DAILY_CAP:
        raise ValueError('Invalid remaining request allowance')
    held.update(status='complete',used=used)
    return remote


def commit_push(work, paths, message, remote, branch):
    git(work,'add','--',*[str(p) for p in paths])
    if git(work,'diff','--cached','--quiet',check=False).returncode==0:
        return True
    git(work,'-c','user.name=github-actions[bot]','-c',
        'user.email=41898282+github-actions[bot]@users.noreply.github.com',
        'commit','-m',message+' [skip ci]')
    return git(work,'push',remote,f'HEAD:refs/heads/{branch}',check=False).returncode==0


def merge_usage_log(source, work):
    """Append the session's new Odds API usage records to main's log; returns paths to commit."""
    from odds_api_usage import LOG
    new, old = source/LOG, work/LOG
    if not new.exists():
        return []
    present = set(old.read_text(encoding='utf-8').splitlines()) if old.exists() else set()
    lines = [line for line in new.read_text(encoding='utf-8').splitlines() if line and line not in present]
    if lines:
        old.parent.mkdir(parents=True, exist_ok=True)
        with old.open('a', encoding='utf-8', newline='\n') as handle:
            handle.write('\n'.join(lines)+'\n')
    return [LOG]


def publish_results(repo, source, reservation_id, temp, remote, branch, attempts, clock=None):
    from closing_odds import load_observations, review
    from performance_tracking import snapshots
    _, rejected = load_observations(source/ROOT)
    if rejected:
        raise ValueError('Invalid closing observations; recover artifact before publication')
    local = read(source/BUDGET)
    for attempt in range(attempts):
        git(repo,'fetch',remote,branch)
        base = git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
        work = temp/f'publish-{attempt}'
        git(repo,'worktree','add','--detach',str(work),base)
        try:
            merge_snapshots(source/DATA/'observations',work/DATA/'observations')
            write(work/BUDGET,settle(read(work/BUDGET),local,reservation_id))
            status = read(source/DATA/'collector_status.json')
            previous = read(work/DATA/'collector_status.json')
            if status and (not previous or status['checked_at_utc']>=previous['checked_at_utc']):
                write(work/DATA/'collector_status.json',status)
            # Failed requests per fixture count towards its retry cap across sessions (closing_odds.FAILED_REQUESTS).
            from closing_odds import FAILED_REQUESTS, load_failures, merge_failures
            failures = merge_failures(load_failures(work/ROOT), load_failures(source/ROOT),
                                      clock=clock() if clock else datetime.now(timezone.utc))
            if failures or (work/ROOT/FAILED_REQUESTS).exists():
                write(work/ROOT/FAILED_REQUESTS, failures)
            health = read(source/DATA/'provider_status.json')
            previous_health = read(work/DATA/'provider_status.json')
            if health and (not previous_health or health['checked_at_utc'] >= previous_health['checked_at_utc']):
                write(work/DATA/'provider_status.json', health)
            review(work/ROOT,snapshots(work/ROOT),datetime.now(timezone.utc))
            usage = merge_usage_log(source, work)
            if commit_push(work,[DATA,ROOT/'performance/closing_odds',*usage],
                           'Publish pre-kickoff closing quote evidence',remote,branch):
                return
        finally:
            git(repo,'worktree','remove','--force',str(work))
    raise RuntimeError('Closing quote publication failed; recover the workflow artifact. Reserved quota remains charged.')


def collect(repo, reservation_id, *, allowance=100, minutes=18, attempts=3,
            remote='origin', branch='main', runner=None, clock=None):
    repo = Path(repo).resolve()
    runner = runner or subprocess.run
    clock = clock or (lambda:datetime.now(timezone.utc))
    recovery = repo/'workflow_artifacts/closing-odds-recovery'
    with tempfile.TemporaryDirectory(prefix='closing-actions-') as directory:
        temp = Path(directory)
        for attempt in range(attempts):
            git(repo,'fetch',remote,branch)
            base = git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
            work = temp/f'collect-{attempt}'
            git(repo,'worktree','add','--detach',str(work),base)
            try:
                now = clock()
                assessment = plan(work,now,minutes)
                if not assessment['ready']:
                    print(json.dumps(assessment));return assessment
                # Size the reservation to this kickoff group, retaining room
                # for retries without tying up the entire day unnecessarily.
                state,amount = reserve(read(work/BUDGET),reservation_id,now,
                    min(allowance,max(10,assessment['upcoming_fixtures']*3)))
                if not amount:
                    return assessment
                write(work/BUDGET,state)
                if not commit_push(work,[BUDGET],'Reserve closing quote request allowance',remote,branch):
                    continue  # No API request happened. Retry reservation on fresh main.
                try:
                    # Setup can finish late; absolute wall-clock bound comes from
                    # the fixture plan, not a fresh full watch interval.
                    seconds = (utc(assessment['watch_until_utc'])-clock()).total_seconds()
                    if seconds>0:
                        runner([sys.executable,'closing_odds.py','--api-key-source','environment',
                            '--watch','--stop-when-idle','--max-requests',str(amount),
                            '--hours',str(min(minutes*60,seconds)/3600),
                            '--budget-reservation',reservation_id],cwd=work,check=True)
                finally:
                    recovery.mkdir(parents=True,exist_ok=True)
                    shutil.copytree(work/DATA,recovery,dirs_exist_ok=True,
                                    ignore=shutil.ignore_patterns('collector.lock'))
                    publish_results(repo,work,reservation_id,temp,remote,branch,attempts,clock)
                return assessment
            finally:
                git(repo,'worktree','remove','--force',str(work))
    raise RuntimeError('Could not reserve closing quota on latest main; no API calls made')


def standby(repo, reservation_id, *, hours=5, poll_seconds=30, clock=None,
            monotonic=None, sleep=None, collector=None, lookahead_hours=None, publisher=None):
    """Stay warm between kickoff groups instead of depending on on-time cron.

    Standby only reads Git/main. The existing collector alone can call the odds
    provider, inside its unchanged acceptance window and committed allowance.
    A failure aborts this session so an uncertain reservation is never retried
    (the workflow retries the run once, with new reservation IDs).

    With `lookahead_hours` the session keeps standing by while any fixture kicks
    off within that look-ahead, and a session that reaches its deadline reports
    `relay` when one still does, so the workflow starts the next run. Without it
    the session ends once no fixture kicks off before its deadline, as before.
    Every session logs its coverage (picks due in it against quotes captured).
    """
    from closing_odds import pending_window
    if not 0 < hours <= 5 or not 1 <= poll_seconds <= 60:
        raise ValueError('Standby requires >0..5 hours and 1..60 second polling')
    if lookahead_hours is not None and not hours <= lookahead_hours <= LOOKAHEAD_HOURS:
        raise ValueError(f'Look-ahead must cover the session and be at most {LOOKAHEAD_HOURS} hours')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}',reservation_id):
        raise ValueError('Invalid standby reservation prefix')
    repo = Path(repo).resolve()
    clock = clock or (lambda: datetime.now(timezone.utc))
    monotonic = monotonic or time.monotonic
    sleep = sleep or time.sleep
    collector = collector or collect
    publisher = publisher or publish_coverage
    deadline = monotonic()+hours*3600
    sequence = 0
    started = clock()
    result = None
    with tempfile.TemporaryDirectory(prefix='closing-standby-') as directory:
        work = Path(directory)/'latest'
        git(repo,'fetch','origin','main')
        git(repo,'worktree','add','--detach',str(work),'FETCH_HEAD')
        try:
            while monotonic() < deadline:
                # This is our disposable read-only checkout, never the user's tree.
                refresh(repo, work)
                now = clock()
                remaining = max(0,deadline-monotonic())
                horizon = lookahead_hours or min(5,max(remaining,1)/3600)
                assessment = plan(work,now,horizon_hours=horizon)
                print(json.dumps({'standby':True,**assessment}),flush=True)
                if not assessment['ready']:
                    result = assessment
                    return result
                # Include only incomplete targets. A completed group must not
                # reserve/release repeatedly while waiting for its kickoff.
                if pending_window(work/ROOT,now+timedelta(minutes=18),now):
                    sequence += 1
                    collector(repo,f'{reservation_id}-{sequence}',clock=clock)
                delay = min(poll_seconds,max(0,deadline-monotonic()))
                if delay:
                    sleep(delay)
            result = {'reason':'STANDBY_SESSION_COMPLETE','collection_groups':sequence}
            if lookahead_hours:
                refresh(repo, work)
                result['relay'] = plan(work,clock(),horizon_hours=lookahead_hours)['ready']
            return result
        finally:
            log_coverage(repo, work, started, clock(), sequence, result, publisher)
            git(repo,'worktree','remove','--force',str(work))


def refresh(repo, work):
    git(repo,'fetch','origin','main')
    latest = git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
    git(work,'checkout','--detach',latest)


def log_coverage(repo, work, start, end, groups, result, publisher):
    """Report the session's coverage on stdout, in the job summary and the recovery artifact, and publish it to
    closing_odds/coverage_log.jsonl when a pick was due or a group was collected. Never raises: a failure here must
    not hide the session's own outcome."""
    from closing_odds import session_coverage
    try:
        refresh(repo, work)
        record = {'run_id': os.getenv('GITHUB_RUN_ID') or None, 'run_attempt': os.getenv('GITHUB_RUN_ATTEMPT') or None,
                  'collection_groups': groups,
                  'session_end': (result or {}).get('reason', 'SESSION_FAILED'),
                  **session_coverage(work/ROOT, start, end)}
        print(json.dumps({'closing_coverage': record}), flush=True)
        recovery = Path(repo)/'workflow_artifacts/closing-odds-recovery'
        recovery.mkdir(parents=True, exist_ok=True)
        write(recovery/'session_coverage.json', record)
        if path := os.getenv('GITHUB_STEP_SUMMARY'):
            with open(path, 'a', encoding='utf-8') as handle:
                handle.write(coverage_markdown(record))
        if record['picks_due'] or groups:
            if not publisher(repo, record):
                print('::warning::Closing coverage line not published; it is in the recovery artifact.', flush=True)
        return record
    except Exception as exc:  # reporting only
        print(f'::warning::Closing coverage not logged ({type(exc).__name__}: {exc})', flush=True)
        return None


def coverage_markdown(record):
    lines = ["### Closing quote coverage", '',
             f"Session {record['window_start_utc']} to {record['window_end_utc']} ({record['session_end']}): "
             f"{record['picks_with_pinnacle_quote']} of {record['picks_due']} pick fixtures due have a Pinnacle quote "
             f"before kickoff ({record['picks_complete']} with every required quote); "
             f"{record['collection_groups']} collection groups.", '']
    lines += [f"- missing: {m['league']} {m['home_team']} v {m['away_team']}, {m['kickoff_utc']}" for m in record['missing']]
    return '\n'.join(lines)+'\n'


def publish_coverage(repo, record, *, attempts=3, remote='origin', branch='main'):
    """Append one coverage line to main's log; True once pushed."""
    line = json.dumps(record, sort_keys=True, allow_nan=False)
    with tempfile.TemporaryDirectory(prefix='closing-coverage-') as directory:
        for attempt in range(attempts):
            git(repo,'fetch',remote,branch)
            base = git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
            work = Path(directory)/f'coverage-{attempt}'
            git(repo,'worktree','add','--detach',str(work),base)
            try:
                path = work/COVERAGE_LOG
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open('a', encoding='utf-8', newline='\n') as handle:
                    handle.write(line+'\n')
                if commit_push(work,[COVERAGE_LOG],'Log closing quote coverage',remote,branch):
                    return True
            finally:
                git(repo,'worktree','remove','--force',str(work))
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('plan','collect','standby'))
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--minutes',type=int,default=18)
    parser.add_argument('--allowance',type=int,default=100)
    parser.add_argument('--reservation-id')
    parser.add_argument('--standby-hours',type=float,default=None)
    parser.add_argument('--lookahead-hours',type=float,default=None)
    args = parser.parse_args(argv)
    if args.command=='plan':
        result = plan(args.repo,minutes=args.minutes,horizon_hours=args.lookahead_hours or args.standby_hours)
        configured = any(os.getenv(name,'').strip() for name in
            ('THE_ODDS_API_KEY','THE_ODDS_API_KEY_FALLBACK_1','THE_ODDS_API_KEY_FALLBACK_2'))
        result['configured'] = configured
        if path := os.getenv('GITHUB_OUTPUT'):
            with open(path,'a') as handle:
                handle.write('ready='+str(result['ready'] and configured).lower()+'\n')
        if path := os.getenv('GITHUB_STEP_SUMMARY'):
            with open(path,'a') as handle:
                handle.write('Closing collection: '+result['reason']+'. '+
                    ('Credentials configured.' if configured else 'SETUP REQUIRED: add an Odds API repository secret.')+'\n')
        print(json.dumps(result))
    else:
        if not args.reservation_id:
            parser.error('--reservation-id is required for collection')
        if args.command=='standby':
            result = standby(args.repo,args.reservation_id,hours=5 if args.standby_hours is None else args.standby_hours,
                             lookahead_hours=args.lookahead_hours)
            if path := os.getenv('GITHUB_OUTPUT'):
                with open(path,'a') as handle:
                    handle.write('relay='+str(bool(result.get('relay'))).lower()+'\n')
        else:
            collect(args.repo,args.reservation_id,allowance=args.allowance,minutes=args.minutes)
    return 0


if __name__=='__main__':
    raise SystemExit(main())

