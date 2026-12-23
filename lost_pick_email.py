"""One email for each lost-pick alarm that fires, whichever workflow's review fires it (Paul, 22 Dec 2026; report only).

Two workflows run the performance review and save a fired alarm (lost_pick_alarms.py): the forward review and the
forecast run. Both end with this step. It ends the run red for an alarm nobody has been told about, so GitHub emails it,
as the other health alerts do.

Which alarms were emailed is a file on main (SENT), one entry per alarm. An alarm is known by its list, when its count
began and the check that fired, never by a review's clock: both workflows give the same alarm the same name, and one
that is cleared and fires again gets a new one, because clearing starts its count again.

The run that emails an alarm first adds its entry with an ordinary push to main. GitHub accepts that push only when
nothing else landed in between; otherwise the file is read again. So when both workflows see the same alarm, one of them
adds the entry and the other finds it there. A push that landed although git reported a fault is recognised by the run's
own id in the entry.

The alarms are read from main and from the commit this run's own review landed as (`review_commit`, which the
publishers pass on): the other workflow may have replaced the saved checks on main before this step reads them.

If main cannot be reached or written for 10 minutes the run still ends red and names the alarm: a second email from a
later review is better than none.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import random
import tempfile
import time
from typing import Dict, List, Mapping, Optional

import forecast_push
import lost_pick_alarms
import odds_api_usage

STATE = f'football_output_v2/{lost_pick_alarms.STATE.as_posix()}'
SENT = 'football_output_v2/performance/lost_pick_alarm_emails.json'
MESSAGE = 'Record the lost-pick alarm email [skip ci]'
OUTPUT = 'review_commit'


def reviewed(commit: str) -> None:
    """Tell the workflow's last step which commit on main holds this run's own review."""
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as handle:
            handle.write(f'{OUTPUT}={commit}\n')


def read(repo: Path, commit: str, path: str, default):
    content = forecast_push._blob(repo, commit, path)
    return json.loads(content) if content else default


def alarms_on(state: Mapping) -> Dict[tuple, dict]:
    """{(alarm, when its count began, the check): the check that fired} of every alarm that is on."""
    found = {alarm.key: lost_pick_alarms.alarm_on(state.get(alarm.key) or {}) for alarm in lost_pick_alarms.ALARMS}
    return {(key, on['count_from_utc'], on['at']): on for key, on in found.items() if on}


def recorded(repo: Path, main: str, sent: List[dict]) -> str:
    """A commit on top of `main` that holds the new SENT file; built in a scratch index, so no checkout is touched."""
    content = (json.dumps(sent, indent=2, sort_keys=True) + '\n').encode()
    with tempfile.TemporaryDirectory(prefix='lost-pick-email-') as directory:
        env = {'GIT_INDEX_FILE': str(Path(directory) / 'index'),
               **{f'GIT_{who}_{key}': value for who in ('AUTHOR', 'COMMITTER') for key, value in forecast_push.BOT.items()}}
        forecast_push._git(repo, 'read-tree', main, env=env)
        blob = forecast_push._text(repo, 'hash-object', '-w', '--stdin', data=content)
        forecast_push._git(repo, 'update-index', '--add', '--cacheinfo', f'100644,{blob},{SENT}', env=env)
        tree = forecast_push._text(repo, 'write-tree', env=env)
        return forecast_push._text(repo, 'commit-tree', tree, '-p', main, data=MESSAGE.encode() + b'\n', env=env)


def messages(alarms: Mapping[tuple, dict]) -> List[str]:
    return [f'{lost_pick_alarms.BANNER}: {alarm.name}: {lost_pick_alarms.fired_line(on)} What to do is at the top of the '
            'weekly report.' for alarm in lost_pick_alarms.ALARMS for (key, *_), on in alarms.items() if key == alarm.key]


def claim(repo: Path, run: str, review_commit: Optional[str] = None, *, remote: str = 'origin', branch: str = 'main',
          limit: Optional[float] = None) -> List[str]:
    """The alarms this run must email, each recorded on main as emailed by `run`. Raises PushTimeout, naming any alarm it
    knows of, when main cannot be reached or written within `limit` seconds."""
    limit, start, tries = limit or forecast_push.LIMIT_SECONDS, time.monotonic(), 0
    fired = alarms_on(read(repo, review_commit, STATE, {})) if review_commit else {}
    while True:
        if forecast_push._git(repo, 'fetch', remote, branch, check=False).returncode == 0:
            main = forecast_push._text(repo, 'rev-parse', 'FETCH_HEAD')
            fired.update(alarms_on(read(repo, main, STATE, {})))
            sent = read(repo, main, SENT, [])
            by = {(e['alarm'], e['count_from_utc'], e['at']): e['run'] for e in sent}
            mine = {name: on for name, on in fired.items() if by.get(name, run) == run}
            new = [name for name in mine if name not in by]
            if not new:
                return messages(mine)
            now = datetime.now(timezone.utc).isoformat(timespec='seconds')
            entries = [{'alarm': key, 'count_from_utc': since, 'at': at, 'emailed_at_utc': now, 'run': run}
                       for key, since, at in new]
            commit = recorded(repo, main, sent + entries)
            if forecast_push._git(repo, 'push', remote, f'{commit}:refs/heads/{branch}', check=False).returncode == 0:
                return messages(mine)
        tries += 1
        left = limit - (time.monotonic() - start)
        if left <= 0:
            raise forecast_push.PushTimeout(' '.join([
                *messages(fired), f'Which lost-pick alarms were emailed could not be read or saved within {limit / 60:g} '
                'minutes, so a later review may email again.']))
        wait = forecast_push.BACKOFF_SECONDS[min(tries, len(forecast_push.BACKOFF_SECONDS)) - 1]
        time.sleep(min(left, wait * random.uniform(.5, 1.5)))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Email each lost-pick alarm once: exit 1 when this run must email one.')
    parser.add_argument('--repo', type=Path, default=Path('.'))
    parser.add_argument('--review-commit', default='', help="the commit on main that holds this run's own review")
    args = parser.parse_args(argv)
    if not os.environ.get('GITHUB_RUN_ID'):
        parser.error('only a GitHub Actions run can email an alarm: run anywhere else, this would only mark it as emailed')
    run = f"{os.environ['GITHUB_RUN_ID']}-{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}"
    try:
        found = claim(args.repo, run, args.review_commit or None)
    except forecast_push.PushTimeout as fault:
        found = [str(fault)]
    for message in found:
        print(f'::error title=Lost picks alarm::{message}', flush=True)
        odds_api_usage.write_step_summary('### Lost picks alarm: run marked failed (the review was published)\n\n'
                                          f'{message}\n\n')
    return 1 if found else 0


if __name__ == '__main__':
    raise SystemExit(main())
