"""The forecast run's FotMob look-ahead refresh, and the forecast job's bounded wait for it (FotMob automated, 3 Dec 2026).

``refresh`` runs in its own job of scheduled-forecasts.yml, in the ``fotmob-collection`` concurrency group shared with
the weekly top-up and manual FotMob runs (one FotMob writer at a time). It decides from what is stored, with no
request, whether the next 48 hours' pre-kickoff captures are fresh and the last 7 days' finished matches stored
(``refresh-lookahead``; rules in fotmob_automation_config.json). When something is stale or missing it collects
within the run budget (150 requests) and the wall-clock cap (10 minutes), seeds the team aliases, rewrites the
compact export (no request; the coverage report is left to the top-up and manual runs, to save time) and publishes through publish_fotmob_data.py, so the captures
are on main before the forecast job reads main. It never fails and never raises: every outcome is one line,
"FotMob: refreshed (...)", "FotMob: fresh (...)" or "FotMob: not refreshed (<reason>)", printed and written to the
job summary. It publishes nothing once the forecast's wait has run out, so a late FotMob push never lands while the
forecast job is running and forces it to start again.

``wait`` runs in the forecast job, before the forecast is generated: it polls this workflow run's FotMob job until
it has finished or ``forecast_wait_minutes`` (15) have passed, then lets the forecast go ahead either way. The
forecast job does not ``needs:`` the FotMob job, so a FotMob failure, block, timeout or queue never stops it, and
nothing the forecast writes reads anything this module returns.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

import fotmob_run_args
import publish_fotmob_data

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT/'fotmob_automation_config.json'
COLLECTOR = 'fotmob_collector'
FORECAST_FILE = '../football_output_v2/raw/all_leagues_predictions.csv'
JOB_NAME = 'FotMob look-ahead refresh'
# Room after the collector's own wall-clock cap for a request already in flight to finish (timeout 20 s, retries).
COLLECTOR_GRACE_SECONDS = 120
STEP_TIMEOUT_SECONDS = 240  # seeding and the export read the whole store (no request)
POLL_SECONDS = 15


def load_settings(path=CONFIG):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    return data['lookahead_refresh']


def _tail(text, limit=200):
    lines = [line.strip() for line in str(text or '').splitlines() if line.strip()]
    return (lines[-1] if lines else 'no output')[:limit]


def _json_out(text):
    start = (text or '').find('{')
    if start < 0:
        raise ValueError('the collector printed no result')
    return json.loads(text[start:])


def not_refreshed(reason):
    return f'FotMob: not refreshed ({reason})'


def refresh(repo=ROOT, settings=None, runner=subprocess.run, publisher=publish_fotmob_data.publish, deadline=None,
            now=None):
    """Run the look-ahead refresh; returns the one summary line. Never raises."""
    try:
        return _refresh(Path(repo), settings or load_settings(Path(repo)/CONFIG.name), runner, publisher, deadline,
                        now)
    except Exception as error:  # fail soft: a FotMob problem never reaches the forecast
        return not_refreshed(f'error: {type(error).__name__}: {_tail(error)}')


def _run(runner, argv, repo, timeout):
    return runner([sys.executable, '-m', 'football_research.fotmob_research', *argv], cwd=repo/COLLECTOR,
                  capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)


def _refresh(repo, settings, runner, publisher, deadline, now):
    wait = fotmob_run_args.cool_down_left(repo/publish_fotmob_data.INDEX, now)
    if wait:
        return not_refreshed(f'cool-down: the last FotMob publication was under {fotmob_run_args.COOL_DOWN_MINUTES} '
                             f'minutes ago, {int(wait.total_seconds() // 60) + 1} minute(s) left')
    minutes = float(settings['wall_clock_minutes'])
    hours = str(settings['hours'])
    argv = ['refresh-lookahead', '--data-dir', 'data', '--delay', fotmob_run_args.DELAY_SECONDS,
            '--jitter', fotmob_run_args.JITTER_SECONDS, '--max-requests', str(int(settings['budget'])),
            '--wall-clock-minutes', f'{minutes:g}', '--lookahead-file', FORECAST_FILE, '--lookahead-hours', hours]
    try:
        collected = _run(runner, argv, repo, minutes * 60 + COLLECTOR_GRACE_SECONDS)
    except subprocess.TimeoutExpired:
        return not_refreshed(f'timeout: the collector ran past its {minutes:g}-minute cap; nothing published')
    if collected.returncode not in (0, 2):
        return not_refreshed(f'collector error (exit {collected.returncode}): {_tail(collected.stderr)}')
    result = _json_out(collected.stdout)
    refreshed = result.get('refresh') or {}
    plan = refreshed.get('plan') or {}
    counts = plan.get('counts') or {}
    if refreshed.get('status') == 'fresh':
        return (f'FotMob: fresh ({counts.get("fresh", 0)} matches in the next {hours} h captured recently; '
                f'finished matches of the last {settings["finished_days"]} days stored; no request)')
    captured = len((refreshed.get('upcoming') or {}).get('prematch_captures') or [])
    finished = len(refreshed.get('finished_fetched') or [])
    for step in (['seed-team-aliases', '--data-dir', 'data'], ['export-features', '--data-dir', 'data']):
        done = _run(runner, step, repo, STEP_TIMEOUT_SECONDS)
        if done.returncode != 0:
            return not_refreshed(f'{step[0]} failed: {_tail(done.stderr)}; nothing published')
    if deadline is not None and datetime.now(timezone.utc) > deadline:
        return not_refreshed('finished after the forecast stopped waiting; nothing published, so the forecast\'s '
                             'push is not disturbed')
    pushed = publisher(repo, run_kind='refresh')
    published = 'published' if pushed else 'nothing new to publish'
    what = f'{captured} pre-kickoff captures, {finished} finished matches; {published}'
    status = refreshed.get('status')
    if status == 'refreshed':
        return f'FotMob: refreshed ({what})'
    if status == 'partial':
        deferred = len(refreshed.get('deferred') or [])
        errors = len(result.get('errors') or [])
        reason = []
        if deferred:
            reason.append(f'request budget: {deferred} matches left for the next run')
        if errors:
            reason.append(f'{errors} fetches failed')
        return not_refreshed(f'{"; ".join(reason) or "partial"}; {what}')
    return not_refreshed(f'{_tail(result.get("aborted_reason") or status)}; {what}')


# ----- GitHub Actions glue ---------------------------------------------------------------------------------------


def _api(path, token, api=None):
    url = f'{(api or os.environ.get("GITHUB_API_URL") or "https://api.github.com").rstrip("/")}/{path.lstrip("/")}'
    request = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json',
                                                   'Authorization': f'Bearer {token}',
                                                   'X-GitHub-Api-Version': '2022-11-28'})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode('utf-8'))


def _run_path():
    return f'repos/{os.environ["GITHUB_REPOSITORY"]}/actions/runs/{os.environ["GITHUB_RUN_ID"]}'


def _token():
    return os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN') or ''


def publish_deadline(settings, fetch=None, started=None):
    """When the forecast job stops waiting: this run's start plus forecast_wait_minutes, less a minute's margin.

    The run's start comes from the GitHub API; without it, the time this step started (later than the run's start,
    so a later deadline: the forecast job's own wait still bounds the forecast).
    """
    minutes = float(settings['forecast_wait_minutes']) - 1
    try:
        data = (fetch or (lambda: _api(_run_path(), _token())))()
        begun = datetime.fromisoformat(str(data['run_started_at']).replace('Z', '+00:00'))
    except Exception:
        begun = started or datetime.now(timezone.utc)
    return begun + timedelta(minutes=minutes)


def job_state(fetch=None, name=JOB_NAME):
    """(status, conclusion) of this run's FotMob job, or None when the run has no such job."""
    data = (fetch or (lambda: _api(f'{_run_path()}/jobs?per_page=100', _token())))()
    for job in data.get('jobs') or []:
        if job.get('name') == name:
            return job.get('status'), job.get('conclusion')
    return None


def wait(settings, fetch=None, clock=time.monotonic, sleep=time.sleep, poll=POLL_SECONDS):
    """Wait for this run's FotMob job at most forecast_wait_minutes; returns one line. Never raises."""
    cap = float(settings['forecast_wait_minutes']) * 60
    start = clock()
    last_error = None
    while True:
        try:
            state = job_state(fetch)
            if state is None:
                return f'FotMob refresh: no "{JOB_NAME}" job in this run; the forecast goes ahead'
            if state[0] == 'completed':
                return f'FotMob refresh: job finished ({state[1]}) after {int(clock() - start)} s; the forecast goes ahead'
        except urllib.error.HTTPError as error:
            if error.code in (401, 403, 404):  # no permission or no such run: waiting cannot help
                return f'FotMob refresh: job state unreadable (HTTP {error.code}); the forecast goes ahead'
            last_error, state = error, ('unknown', None)
        except Exception as error:  # a network hiccup: try again until the cap
            last_error, state = error, ('unknown', None)
        if clock() - start >= cap:
            detail = f'job still {state[0]}' if last_error is None else f'job state unreadable: {_tail(last_error)}'
            return (f'FotMob: not refreshed ({detail} after {settings["forecast_wait_minutes"]} minutes); the forecast '
                    'goes ahead without waiting longer')
        sleep(poll)


def _summary(line):
    print(line, flush=True)
    path = os.environ.get('GITHUB_STEP_SUMMARY')
    if path:
        try:
            with open(path, 'a', encoding='utf-8') as handle:
                handle.write(f'{line}\n')
        except OSError:
            pass


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('command', choices=('refresh', 'wait'))
    parser.add_argument('--repo', type=Path, default=ROOT)
    args = parser.parse_args(argv)
    try:
        settings = load_settings(args.repo/CONFIG.name)
        if args.command == 'refresh':
            line = refresh(args.repo, settings, deadline=publish_deadline(settings))
        else:
            line = wait(settings)
    except Exception as error:  # never fail the job: the forecast must not depend on FotMob
        line = not_refreshed(f'error: {type(error).__name__}: {_tail(error)}')
    _summary(line)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
