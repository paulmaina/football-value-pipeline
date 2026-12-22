"""Land a forecast run's commits on main while other workflows keep committing (Paul, 15 Dec 2026).

A forecast run takes about 10 minutes between reading main and pushing, and the closing collector alone commits about
every 15 minutes on a match day, so a lost race is normal. Until 15 Dec 2026 each lost race regenerated the whole
forecast (new provider requests, another 10 minutes, another race); three in a row failed the run on 13 and 14 Dec.

`land` pushes, and on a lost race rebases the run's own commits onto the latest main and pushes again, with a backoff,
for up to `LIMIT_SECONDS` (10 minutes). A rebase takes seconds and makes no provider request. It never merges text:

- a path main did not change takes the run's version (added, changed or deleted), as a plain rebase does;
- the append-only logs (`APPEND_ONLY`) keep every line of main's and add the run's new lines;
- the regenerated reports (`REPORTS`) keep the run's whole file, and the summary says so: each is rebuilt from the
  archive by the next review, and half of one merged into half of another would match neither;
- anything else both changed (the forecasts, an archived snapshot, training data the forecast was fitted on) raises
  `Overlap`: the forecast no longer matches main, and the publisher generates it again, as before.

Code, settings or a live fit that reached main during the run count as landing after this forecast: the run records the
rules and fits it used, exactly as if it had been pushed a moment before them.

The rebased forecast commit has a new SHA, so the snapshot this run archived (not yet published) names the new one.
The race is reported in the run summary: how many pushes it took and which workflow's commits it raced with.
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import tempfile
import time
from pathlib import Path

import model_activity
import odds_api_usage

LIMIT_SECONDS = 600
BACKOFF_SECONDS = (1, 2, 5, 10, 20, 40, 60)
BOT = {'NAME': 'github-actions[bot]', 'EMAIL': '41898282+github-actions[bot]@users.noreply.github.com'}

APPEND_ONLY = (odds_api_usage.LOG.as_posix(), model_activity.LOG.as_posix())
SNAPSHOTS = 'football_output_v2/performance/snapshots/'
REPORTS = ('football_output_v2/performance/', 'football_output_v2/readable/')

# How each workflow's commits on main start, so a race is named by its workflow (tests check them against the sources).
WORKFLOW_COMMITS = (
    ('Publish pre-kickoff closing quote evidence', 'closing-odds.yml'),
    ('Reserve closing quote request allowance', 'closing-odds.yml'),
    ('Log closing quote coverage', 'closing-odds.yml'),
    ('Record Pinnacle line history', 'line-history.yml'),
    ('Update forward-only gameweek performance reports', 'forward-performance.yml'),
    ('Record model activity (performance reports unchanged)', 'forward-performance.yml'),
    ('Record the lost-pick alarm email', 'forward-performance.yml, scheduled-forecasts.yml'),
    ('Refresh validated BBS training data', 'collect-bbs-data.yml'),
    ('Collect supplementary API-Football observations', 'collect-api-football-data.yml'),
    ('Collect FotMob research data (forecast look-ahead refresh)', 'scheduled-forecasts.yml, FotMob job'),
    ('Collect FotMob research data', 'collect-fotmob.yml'),
    ('Refresh validated domestic training data', 'refresh-training-data.yml'),
    ('Refresh validated Europa training data', 'refresh-training-data.yml'),
    ('Refresh validated UCL training results', 'refresh-ucl-training.yml'),
    ('Refresh live C6 research fits', 'research-c6-fits.yml'),
    ('Refresh live CE3n research fits', 'research-c6-fits.yml'),
    ('Log the C6 refit', 'research-c6-fits.yml'),
    ('Log the CE3n refit', 'research-c6-fits.yml'),
)


class Overlap(RuntimeError):
    """Main changed something this run's forecast rests on: it must be generated again, not rebased."""


class PushTimeout(RuntimeError):
    """The push did not land within the limit."""


def _git(work, *args, data=None, env=None, check=True):
    """Git in bytes: file contents pass through unchanged (no newline or encoding translation)."""
    return subprocess.run(['git', '-C', str(work), *args], input=data, check=check, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env={**os.environ, **env} if env else None)


def _text(work, *args, **kwargs):
    return _git(work, *args, **kwargs).stdout.decode('utf-8', 'replace').strip()


def _blob(work, revision, path):
    result = _git(work, 'cat-file', 'blob', f'{revision}:{path}', check=False)
    return result.stdout if result.returncode == 0 else b''


def changes(work, before, after):
    """{path: (mode, blob SHA)} of every path `after` changed; mode 0 is a deletion."""
    fields = _git(work, 'diff-tree', '-r', '-z', '--no-renames', before, after).stdout.decode('utf-8').split('\0')
    out = {}
    for head, path in zip(fields[::2], fields[1::2]):
        _, mode, _, sha, _ = head.lstrip(':').split(' ')
        out[path] = (mode, sha)
    return out


def workflow_of(subject):
    return next((name for start, name in WORKFLOW_COMMITS if subject.startswith(start)), None)


def commits_between(work, old, new):
    """Main's commits from `old` to `new`, oldest first, each with the workflow that made it (None: not a workflow)."""
    out = []
    for line in _text(work, 'log', '--first-parent', '--reverse', '--format=%h%x09%an%x09%s', f'{old}..{new}').splitlines():
        sha, author, subject = line.split('\t', 2)
        out.append({'sha': sha, 'author': author, 'subject': subject, 'workflow': workflow_of(subject)})
    return out


def appended(path, before, after, main):
    """Main's append-only log with the lines this run added, byte for byte; a line main already holds (the same line,
    or the same activity id) is not added twice."""
    if not after.startswith(before):
        raise Overlap(f'{path}: not an append to the log this run read')
    def event(line):
        try:
            return json.loads(line).get('id')
        except (ValueError, AttributeError):
            return None
    present = set(main.splitlines())
    ids = {event(line) for line in present} - {None}
    new = [line for line in after[len(before):].splitlines() if line and line not in present and event(line) not in ids]
    if not new:
        return main
    return main + (b'\n' if main and not main.endswith(b'\n') else b'') + b'\n'.join(new) + b'\n'


def rebase(work, base, head, onto):
    """The run's commits `base`..`head` on top of `onto`: (the new head, the report files both sides rewrote). Built in
    a scratch index, so the checkout is never touched; raises Overlap as the module docstring says."""
    if _git(work, 'merge-base', '--is-ancestor', base, onto, check=False).returncode:
        raise Overlap('main was rewritten since this run read it')
    theirs = changes(work, base, onto)
    renamed, kept, tip = {}, set(), onto
    with tempfile.TemporaryDirectory(prefix='forecast-rebase-') as directory:
        env = {'GIT_INDEX_FILE': str(Path(directory) / 'index'),
               **{f'GIT_{who}_{key}': value for who in ('AUTHOR', 'COMMITTER') for key, value in BOT.items()}}
        _git(work, 'read-tree', onto, env=env)
        for commit in _text(work, 'rev-list', '--reverse', f'{base}..{head}').splitlines():
            entries = []
            for path, (mode, sha) in changes(work, f'{commit}^', commit).items():
                content = None
                if path in APPEND_ONLY:
                    if path in theirs:
                        content = appended(path, _blob(work, f'{commit}^', path), _blob(work, commit, path),
                                           _blob(work, tip, path))
                elif path in theirs and theirs[path] != (mode, sha):
                    if path.startswith(SNAPSHOTS) or not path.startswith(REPORTS):
                        raise Overlap(f'main changed {path} too')
                    kept.add(path)
                if path.startswith(SNAPSHOTS) and path.endswith('/metadata.json') and int(mode, 8):
                    # This run's own snapshot names the forecast commit it was captured from.
                    original = content = _blob(work, commit, path)
                    for old, new in renamed.items():
                        content = content.replace(old.encode(), new.encode())
                    if content != original and 'archive_id' not in json.loads(content):
                        raise Overlap(f'{path}: its folder is named by the commit')
                if content is not None:
                    sha = _text(work, 'hash-object', '-w', '--stdin', data=content)
                entries.append(f'{mode} {sha}\t{path}'.encode())
            _git(work, 'update-index', '-z', '--index-info', data=b'\0'.join(entries) + b'\0', env=env)
            tree = _text(work, 'write-tree', env=env)
            message = _git(work, 'log', '-1', '--format=%B', commit).stdout
            tip = _text(work, 'commit-tree', tree, '-p', tip, data=message.rstrip() + b'\n', env=env)
            renamed[commit] = tip
    return tip, sorted(kept)


def race_lines(races, kept, pushes, seconds, outcome, title='Forecast push'):
    """The run summary's block: which workflow's commits this push raced with, and how it ended."""
    lines = [f'### {title}: raced with other commits on main', '', f'{outcome} ({pushes} pushes, {seconds:.0f} s).', '']
    groups = {}
    for commit in races:
        source = f"`{commit['workflow']}`" if commit['workflow'] else f"not a workflow ({commit['author']})"
        groups.setdefault(source, []).append(commit)
    for source, commits in groups.items():
        lines.append(f'- {source}: ' + '; '.join(f"{c['sha']} {c['subject']}" for c in commits))
    if kept:
        lines += ['', f"Both rewrote {len(kept)} report file(s); this run's were kept and the next review rebuilds them: "
                  + ', '.join(kept[:10]) + (', ...' if len(kept) > 10 else '') + '.']
    return lines


def land(work, base, *, remote='origin', branch='main', limit=None, monotonic=None, sleep=None,
         title='Forecast push', subject='the forecast'):
    """Push the checkout's commits since `base` to main, rebasing them onto the latest main while the push is refused.
    Returns the commit that landed. Raises Overlap (generate again) or PushTimeout after `limit` seconds. `title` and
    `subject` name what is landing in the run summary (the performance review lands this way too, 20 Dec 2026)."""
    limit, monotonic, sleep = limit or LIMIT_SECONDS, monotonic or time.monotonic, sleep or time.sleep
    start, original = monotonic(), _text(work, 'rev-parse', 'HEAD')
    head, onto, races, kept, pushes = original, base, [], [], 0
    def report(outcome):
        lines = race_lines(races, kept, pushes, monotonic() - start, outcome, title)
        print('\n'.join(lines), flush=True)
        odds_api_usage.write_step_summary('\n'.join(lines) + '\n\n')
    while True:
        result = _git(work, 'push', remote, f'{head}:refs/heads/{branch}', check=False)
        pushes += 1
        if result.returncode == 0:
            if pushes > 1:
                report('Landed')
            return head
        error = result.stderr.decode('utf-8', 'replace').strip()
        left = limit - (monotonic() - start)
        if left <= 0:
            report(f'Did not land within {limit / 60:g} minutes')
            raise PushTimeout(f'{title} did not succeed within {limit / 60:g} minutes: {error}')
        wait = BACKOFF_SECONDS[min(pushes, len(BACKOFF_SECONDS)) - 1]
        sleep(min(left, wait * random.uniform(0.5, 1.5)))
        # Fetched after the wait, so as little as possible can land between this and the next push. A fetch that fails
        # (a network or service fault, like a refused push without a race) is retried the same way.
        if _git(work, 'fetch', remote, branch, check=False).returncode:
            continue
        latest = _text(work, 'rev-parse', 'FETCH_HEAD')
        if latest != onto:
            races += commits_between(work, onto, latest)
            onto = latest
            try:
                head, kept = rebase(work, base, original, latest)
            except Overlap as overlap:
                report(f'Not rebased: {overlap}; {subject} is generated again on the latest main')
                raise
