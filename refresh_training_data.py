"""Refresh keyless league training data independently of prediction generation.

Covers every registry league refreshed from football-data.co.uk CSVs or the
reconciled Europa snapshot. No API keys, odds calls, model fitting, or forecast
edits. Publishing retries from latest main, never rebases generated data or
force-pushes.

Each league's file is saved on its own (Paul, 24 Dec 2026; docs/plan.md
Decisions, "Each league's results file is saved on its own"): a file that is
missing, malformed or refused keeps its old copy and never holds back the others.
The run ends red for it after saving them, so GitHub emails it, but for one case:
until three days after the league's first kickoff a new season's file may be
missing (the site needs up to two days), and only the run page says so. A finished
match that comes back with another date is taken and counted (moved).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import league_registry
from league_registry import EUROPA_RECONCILED, FOOTBALL_DATA_UK

DIVISIONS = league_registry.divisions()
METHODS = (FOOTBALL_DATA_UK, EUROPA_RECONCILED)
CACHE = Path('.football_cache')
STATUS = Path('docs/training_refresh_status.json')
URL = 'https://www.football-data.co.uk/mmz4281/{season}/{division}.csv'
FOTMOB_LISTS = Path('fotmob_collector')/'data'/'checkpoints'
MISSING_CODES = (300, 404, 410)     # what the site answers for a file it does not have
FILE_DUE = timedelta(days=3)        # after a league's first kickoff: from then on a missing file is a fault (Paul, 24 Dec 2026)
A_YEAR = timedelta(days=364)        # the same weekday next year
STORED_LIST = "FotMob's stored fixture list"            # where first_match() knows a first match from
LAST_SEASON = "last season's first match, a year on"


class NotPublished(RuntimeError):
    """The site has no such file yet."""


class NoResults(ValueError):
    """The file has no finished match yet."""


def season_start(clock):
    return clock.year if clock.month >= 7 else clock.year - 1


def season_code(year):
    return f'{year % 100:02d}{(year + 1) % 100:02d}'


def inspect_csv(content, division, year, clock):
    """Reject malformed/truncated datasets instead of refreshing a bad cache."""
    try:
        text = content.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = content.decode('latin-1')
    reader = csv.DictReader(io.StringIO(text))
    required = {'Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG'}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError('Missing required CSV columns')
    matches = {}
    for row in reader:
        if not any(str(v or '').strip() for v in row.values()):
            continue
        if None in row:
            raise ValueError('Malformed CSV row with extra fields')
        if row.get('Div', division) != division:
            raise ValueError('Unexpected division')
        hg, ag = row.get('FTHG'), row.get('FTAG')
        if not hg and not ag:  # Scheduled fixture, not a training result.
            continue
        if not hg or not ag or not hg.isdigit() or not ag.isdigit():
            raise ValueError('Missing, negative or non-integer final score')
        if int(hg) > 30 or int(ag) > 30:
            raise ValueError('Implausible final score')
        date = None
        for fmt in ('%d/%m/%Y', '%d/%m/%y'):
            try:
                date = datetime.strptime(row['Date'], fmt).date()
                break
            except (ValueError, TypeError):
                pass
        if date is None or date > clock.date() or not (datetime(year, 7, 1).date() <= date < datetime(year + 1, 7, 1).date()):
            raise ValueError('Invalid, future or wrong-season match date')
        expected_result = 'H' if int(hg) > int(ag) else 'A' if int(ag) > int(hg) else 'D'
        if row.get('FTR') and row['FTR'] != expected_result:
            raise ValueError('Final result contradicts final score')
        home, away = [(row.get(k) or '').strip() for k in ('HomeTeam', 'AwayTeam')]
        if not home or not away or home == away:
            raise ValueError('Invalid team identities')
        key = (date.isoformat(), home, away)
        if key in matches:
            raise ValueError('Duplicate completed fixture')
        matches[key] = (int(hg), int(ag))
    if not matches:
        raise NoResults('No completed matches in source')
    return matches


def download(url):
    last = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={
                'User-Agent': 'football-value-pipeline/training-refresh',
                'Cache-Control': 'no-cache'})
            with urllib.request.urlopen(request, timeout=30) as response:
                data = response.read(10_000_001)
            if len(data) > 10_000_000:
                raise ValueError('Source response exceeds size limit')
            return data
        except Exception as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code in MISSING_CODES:
                raise NotPublished(f'No such file yet (HTTP {exc.code}): {url}') from exc
            last = exc
            if attempt < 2:
                time.sleep(1 + attempt)
    raise RuntimeError(f'Download failed for {url}: {last}')


def problem(league, division, year, exc):
    """One file that was not saved, and why. `missing`: there is no such file, or no result in it."""
    missing = isinstance(exc, (NotPublished, NoResults))
    return {'league': league, 'division': division, 'year': year, 'missing': missing,
            'error': str(exc) if missing else f'{type(exc).__name__}: {exc}'}


def fetch_batch(clock, seasons_back=1, downloader=download, *, full_history=False, failures=None):
    """Current seasons, or each league's registry history window when full_history. A file that can't be used is left out
    and added to `failures` (problem()). Without that list, only a batch with no file at all raises."""
    if not 1 <= seasons_back <= 10:
        raise ValueError('seasons_back must be between 1 and 10')
    tasks = [(league, div, year) for league, div in DIVISIONS.items()
             for back in [league_registry.get(league).history_seasons if full_history else seasons_back]
             for year in range(season_start(clock)-back+1, season_start(clock)+1)]

    def fetch(task):
        league, division, year = task
        season = season_code(year)
        url = URL.format(season=season, division=division)
        data = downloader(url)
        matches = inspect_csv(data, division, year, clock)
        return {'league': league, 'division': division, 'year': year,
                'path': str(CACHE / f'{season}_{division}.csv'), 'source_url': url,
                'content': data, 'matches': matches}

    def attempt(task):
        try:
            return fetch(task), None
        except Exception as exc:
            return None, problem(*task, exc)

    # Small bounded pool; independent public CSVs only, no paid API requests.
    with ThreadPoolExecutor(max_workers=3) as pool:
        found = list(pool.map(attempt, tasks))
    batch, failed = [item for item, _ in found if item], [why for _, why in found if why]
    if failures is not None:
        failures += failed
    elif not batch:
        raise RuntimeError('No file could be downloaded: '+failed[0]['error'])
    return batch


def moved(old, new):
    """{the stored match: the same match with its corrected date}. A finished match that is gone counts as moved when the
    file has exactly one match, not stored yet, of the same home and away clubs with the same score. A match that was
    stored already is another one (a play-off repeats a pairing), and two that fit leave open which one it is."""
    def same(match, matches, others):
        """The matches that are not in `others`, between the same clubs with the same score."""
        return [m for m, score in matches.items() if m not in others and m[1:] == match[1:] and score == old[match]]
    found = {match: same(match, new, old) for match in old if match not in new and len(same(match, old, new)) == 1}
    return {match: now[0] for match, now in found.items() if len(now) == 1}


def apply_batch(repo, batch, clock, refused=None):
    """Validate each file against the current one, then write the good ones and the status. A finished match with a
    corrected date is taken (moved()). A file that drops one, or gives one another club, is refused: the old one stays, and
    it is added to `refused` (problem()), or raised after the others are written when there is no such list. Returns the
    entries of the files that were good."""
    changes, entries, bad = [], [], []
    for item in batch:
        path = repo / item['path']
        previous = path.read_bytes() if path.exists() else None
        new_matches = item['matches']
        old_matches, redated = {}, {}
        if previous is not None:
            try:
                old_matches = inspect_csv(previous, item['division'], item['year'], clock)
                redated = moved(old_matches, new_matches)
                gone = sorted(set(old_matches)-set(new_matches)-set(redated))
                if gone:
                    raise ValueError(f"Finished matches of {item['path']} are gone or have other clubs: "
                                     + '; '.join(f'{day} {home} v {away} {old_matches[day, home, away][0]}-'
                                                 f'{old_matches[day, home, away][1]}' for day, home, away in gone[:3])
                                     + (f' and {len(gone)-3} more' if len(gone) > 3 else '')
                                     + ". This league's file was not saved. If the site is right, delete that file on main "
                                       'and refresh again')
            except ValueError as exc:
                bad.append({**problem(item['league'], item['division'], item['year'], exc), 'missing': False, 'error': str(exc)})
                continue
        latest = max(key[0] for key in new_matches)
        try:
            source_text = item['content'].decode('utf-8-sig')
        except UnicodeDecodeError:
            source_text = item['content'].decode('latin-1')
        source_rows = list(csv.DictReader(io.StringIO(source_text)))
        statistic_coverage = {field: sum(bool((row.get(field) or '').strip())
            for row in source_rows if row.get('FTHG') and row.get('FTAG'))
            for field in ('HS','AS','HST','AST','HC','AC','HF','AF','HY','AY','HR','AR')}
        entries.append({k: item[k] for k in ('league','division','year','path','source_url')} | {
            'checked_at_utc': clock.isoformat(),
            'sha256': hashlib.sha256(item['content']).hexdigest(),
            'completed_matches': len(new_matches), 'latest_completed_date': latest,
            'statistic_nonempty_rows': statistic_coverage,
            'added_matches': len(set(new_matches)-set(old_matches)-set(redated.values())),
            'corrected_scores': sum(new_matches[redated.get(k, k)] != v for k,v in old_matches.items()),
            'corrected_dates': len(redated),
            'download_status': 'unchanged' if previous == item['content'] else 'updated',
            'days_since_latest_match': (clock.date()-datetime.fromisoformat(latest).date()).days,
            'note': 'A successful download does not establish source completeness.'})
        if previous != item['content']:
            changes.append((path,item['content']))
    if refused is not None:
        refused += bad
    if entries:
        write_batch(repo, changes, entries, clock)
    if bad and refused is None:
        raise ValueError('; '.join(x['error'] for x in bad))
    return entries


def write_batch(repo, changes, entries, clock):
    status_path = repo / STATUS
    previous_status = json.loads(status_path.read_text()) if status_path.exists() else {}
    indexed = {x['path']:x for x in previous_status.get('files',[])}
    indexed.update({x['path']:x for x in entries})
    status = {'provider':'football-data.co.uk', 'checked_at_utc':clock.isoformat(),
              'scope':f"{len(DIVISIONS)} domestic leagues only ({', '.join(DIVISIONS)}); "
                      'UCL and UEL are not supplied by this provider.',
              'files':sorted(indexed.values(),key=lambda x:x['path'])}
    # Atomic replacement per file. In CI the whole batch is then one Git commit.
    for path, content in changes + [(status_path,(json.dumps(status,indent=2)+'\n').encode())]:
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
        try:
            os.replace(temporary,path)
        finally:
            temporary.unlink(missing_ok=True)
    for entry in entries:
        print(f"{entry['league']} {entry['year']}: {entry['download_status']}; "
              f"{entry['completed_matches']} matches; latest {entry['latest_completed_date']}; "
              f"added {entry['added_matches']}; corrected dates {entry['corrected_dates']}")


def first_match(repo, league, year):
    """(when the league's first match of the season kicks off, where that is known from), without a request: the FotMob
    collector's stored fixture list; before it has one, last season's list and a year. UCL and UEL too (league phase)."""
    for season, later, source in ((year, timedelta(0), STORED_LIST), (year-1, A_YEAR, LAST_SEASON)):
        path = Path(repo)/FOTMOB_LISTS/f'league_{league}_{season}-{season+1}.json'
        try:
            fixtures = json.loads(path.read_text(encoding='utf-8'))
            kickoffs = [datetime.fromisoformat(f['kickoff_utc'].replace('Z','+00:00')) for f in fixtures['fixture_list']
                        if not f.get('postponed') and not f.get('cancelled')]
            return min(kickoffs)+later, source
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    return None, 'nothing stored'


def explained(repo, failure, clock):
    """(whether it is normal that the file is missing, the line for it). Normal until three days after the first kickoff of
    the league's new season. Not normal when nothing stored says when the season starts."""
    name = f"{failure['league']} {failure['year']}"
    start, source = (first_match(repo, failure['league'], failure['year'])
                     if failure['missing'] and failure['year'] == season_start(clock) else (None, None))
    if start is None:
        return False, f"{name}: {failure['error']}"
    first = f"its first match {'is' if clock < start else 'was'} on {start:%d %b %Y} ({source})"
    if clock < start+FILE_DUE:
        return True, f'{name}: {first}. A file still missing on {start+FILE_DUE:%d %b %Y at %H:%M} UTC is reported'
    return False, f"{name}: {failure['error']}, and {first}"


def league_report(repo, entries, failed, clock):
    """(the run page's text, a line for each file to report)."""
    lines = ['## Domestic training refresh','','Successful download is not proof of current results.','']
    if entries:
        lines += ['| League | Season start | Matches | Latest result | Download |','|---|---:|---:|---|---|']
        lines += [f"| {x['league']} | {x['year']} | {x['completed_matches']} | {x['latest_completed_date']} | {x['download_status']} |"
                  for x in entries]+['']
    found = [explained(repo, failure, clock) for failure in failed]
    normal, wrong = ([line for early, line in found if early is which] for which in (True, False))
    if normal:
        lines += ['No results file yet, which is normal until three days after the first match (nothing to do):','',*(f'- {line}' for line in normal),'']
    if wrong:
        lines += ['**Not saved. The last saved file, if there is one, stays, and the other leagues are saved:**','',
                  *(f'- {line}' for line in wrong),'']
    return '\n'.join(lines), wrong


def europa_waiting(repo, exc, clock):
    """(whether it is normal that the new Europa League season is not read yet, the line for it). Normal until three days
    after its first match (Paul, 24 Dec 2026). Not normal when nothing stored says when that is."""
    start, source = first_match(repo, 'UEL', exc.year)
    if start is None:
        return False, f'{exc}. Nothing stored says when the season starts'
    line = f"{exc}. Its first match {'is' if clock < start else 'was'} on {start:%d %b %Y} ({source})"
    if clock < start+FILE_DUE:
        return True, f'{line}. Until {start+FILE_DUE:%d %b %Y at %H:%M} UTC this is normal; from then on this run is red'
    return False, line


def git(repo, *args, check=True):
    return subprocess.run(['git','-C',str(repo),*args],check=check,text=True,stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE)


def publish(repo, batch, clock, attempts=3, refused=None):
    """Reapply validated downloads on latest main; no force-push or rebase. Files refused there (apply_batch) are added to
    `refused`, or raised once the others are on main when there is no such list."""
    repo = repo.resolve()
    def done(entries, bad):
        if refused is not None:
            refused.extend(bad)
        elif bad:
            raise ValueError('; '.join(x['error'] for x in bad))
        return entries
    with tempfile.TemporaryDirectory(prefix='training-publish-') as temporary:
        for attempt in range(attempts):
            git(repo,'fetch','origin','main')
            base = git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
            work = Path(temporary)/f'work-{attempt}'
            git(repo,'worktree','add','--detach',str(work),base)
            try:
                bad = []
                entries = apply_batch(work,batch,clock,bad)
                if not entries:
                    return done(entries,bad)
                git(work,'add','--',str(STATUS),*[x['path'] for x in entries])
                if git(work,'diff','--cached','--quiet',check=False).returncode == 0:
                    return done(entries,bad)
                git(work,'-c','user.name=github-actions[bot]','-c',
                    'user.email=41898282+github-actions[bot]@users.noreply.github.com',
                    'commit','-m','Refresh validated domestic training data [skip ci]')
                result = git(work,'push','origin','HEAD:refs/heads/main',check=False)
                if result.returncode == 0:
                    print('Published training refresh to main.')
                    return done(entries,bad)
                git(repo,'fetch','origin','main')
                if git(repo,'rev-parse','FETCH_HEAD').stdout.strip() == base:
                    raise RuntimeError('Training refresh push failed: '+result.stderr)
                print('Main advanced; retrying on latest state.')
            finally:
                git(repo,'worktree','remove','--force',str(work))
    raise RuntimeError('Main kept advancing; no training refresh published')


def europa_globs():
    return [g for l in league_registry.REGISTRY if l.refresh_method == EUROPA_RECONCILED for g in l.cache_globs()]


def apply_europa(repo, clock, refresher=None):
    """A match the sources do not settle is left out with a warning; a whole-source fault keeps the prior snapshot
    and raises (europa_training)."""
    from europa_training import left_out
    if refresher is None:
        from europa_training import refresh as refresher
    payload = refresher(Path(repo)/CACHE, clock)
    latest = max((str(r['date'])[:10] for r in payload['matches']), default=None)
    entry = {'league': 'UEL', 'verified_at_utc': payload['verified_at_utc'],
             'completed_matches': len(payload['matches']), 'latest_completed_date': latest,
             'official_source_health': payload.get('official_source_health', {}), 'left_out': left_out(payload)}
    print(f"UEL: verified {entry['completed_matches']} matches; latest {latest}")
    for line in entry['left_out']:
        print(('::warning title=Europa match left out::' if os.getenv('GITHUB_ACTIONS') else 'Left out: ')+line)
    return entry


def publish_europa(repo, clock, attempts=3, refresher=None):
    """Re-run the Europa reconciliation on latest main; commit snapshot and sources."""
    repo = repo.resolve()
    with tempfile.TemporaryDirectory(prefix='europa-publish-') as temporary:
        for attempt in range(attempts):
            git(repo,'fetch','origin','main')
            base = git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
            work = Path(temporary)/f'work-{attempt}'
            git(repo,'worktree','add','--detach',str(work),base)
            try:
                entry = apply_europa(work,clock,refresher)
                paths = [str(p.relative_to(work)) for g in europa_globs()
                         for p in sorted((work/CACHE).glob(g)) if p.is_file()]
                git(work,'add','--',*paths)
                if git(work,'diff','--cached','--quiet',check=False).returncode == 0:
                    return entry
                git(work,'-c','user.name=github-actions[bot]','-c',
                    'user.email=41898282+github-actions[bot]@users.noreply.github.com',
                    'commit','-m','Refresh validated Europa training data [skip ci]')
                result = git(work,'push','origin','HEAD:refs/heads/main',check=False)
                if result.returncode == 0:
                    print('Published Europa training refresh to main.')
                    return entry
                git(repo,'fetch','origin','main')
                if git(repo,'rev-parse','FETCH_HEAD').stdout.strip() == base:
                    raise RuntimeError('Europa training refresh push failed: '+result.stderr)
                print('Main advanced; retrying on latest state.')
            finally:
                git(repo,'worktree','remove','--force',str(work))
    raise RuntimeError('Main kept advancing; no Europa training refresh published')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--seasons-back',type=int,default=1)
    parser.add_argument('--full-history',action='store_true',
                        help="Refresh each league's registry history window instead of --seasons-back")
    parser.add_argument('--method',choices=METHODS,action='append',
                        help='Refresh only this registry refresh method (repeatable; default: every keyless method)')
    parser.add_argument('--publish',action='store_true',help='Publish validated cache files to origin/main')
    args = parser.parse_args(argv)
    clock = datetime.now(timezone.utc)
    methods = [m for m in METHODS if m in (args.method or METHODS) and league_registry.keys(m)]
    summary = os.getenv('GITHUB_STEP_SUMMARY')
    failures = []
    # Methods publish independently, and so does each league's file: a failure never
    # blocks the rest, and the job still fails visibly afterwards.
    if FOOTBALL_DATA_UK in methods:
        try:
            failed = []
            batch = fetch_batch(clock,args.seasons_back,full_history=args.full_history,failures=failed)
            entries = (publish(args.repo,batch,clock,refused=failed) if args.publish else
                       apply_batch(args.repo,batch,clock,failed))
            text, wrong = league_report(args.repo,entries,failed,clock)
            if summary:
                with open(summary,'a',encoding='utf-8') as handle:
                    handle.write(text+'\n')
            else:
                print(text)
            for line in wrong:
                print(('::error title=League results file not saved::' if os.getenv('GITHUB_ACTIONS') else 'Not saved: ')+line)
            if wrong:
                failures.append((FOOTBALL_DATA_UK, RuntimeError('results file not saved for '+', '.join(
                    line.split(':')[0] for line in wrong))))
        except Exception as exc:
            failures.append((FOOTBALL_DATA_UK, exc))
    if EUROPA_RECONCILED in methods:
        from europa_training import AddressMissing
        try:
            entry = publish_europa(args.repo,clock) if args.publish else apply_europa(args.repo,clock)
            if summary:
                with open(summary,'a',encoding='utf-8') as handle:
                    handle.write(f"\n## Europa training refresh\n\nVerified {entry['completed_matches']} matches at "
                                 f"{entry['verified_at_utc']}; latest result {entry['latest_completed_date']}.\n")
                    if entry['left_out']:
                        handle.write('\nLeft out until both sources and the 90-minute score are confirmed:\n\n'
                                     + ''.join(f'- {line}\n' for line in entry['left_out']))
        except AddressMissing as exc:
            usual, line = europa_waiting(args.repo, exc, clock)
            if summary:
                with open(summary,'a',encoding='utf-8') as handle:
                    handle.write(f'\n## Europa training refresh\n\n{line}. The snapshot of the seasons before it stays.\n')
            print(('' if usual else '::error title=Europa League season not read::' if os.getenv('GITHUB_ACTIONS') else 'Not read: ')+line)
            if not usual:
                failures.append((EUROPA_RECONCILED, exc))
        except Exception as exc:
            failures.append((EUROPA_RECONCILED, exc))
    for method, exc in failures:
        print(f'{method} refresh failed: {type(exc).__name__}: {exc}')
    if failures:
        raise failures[0][1]


if __name__ == '__main__':
    main()
