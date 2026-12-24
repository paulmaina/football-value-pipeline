"""Run the pipeline's own workflow commands in the throwaway copy, at an invented date, on the invented internet.

    from rehearse import Rehearsal
    r = Rehearsal('clock-march', base, world, folder)
    r.at('2027-03-27T05:45:00Z').forecast()        # what scheduled-forecasts.yml runs
    r.at('2027-03-29T07:30:00Z').review()          # forward-performance.yml
    r.at('2027-03-29T04:17:00Z').refresh()         # refresh-training-data.yml

Each step returns its exit code and output, as GitHub would see them. A step that would end a workflow red (the only
thing that emails Paul) is marked `red`, with the reason.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sandbox  # noqa: E402

UTC = timezone.utc
KEYS = ('PINNAPI_API_KEY', 'PINNODDS_API_KEY', 'THE_ODDS_API_KEY', 'FOOTBALL_DATA_API_KEY')


class Step:
    def __init__(self, name, at, code, out, seconds, outputs=None, summary=''):
        self.name, self.at, self.code, self.out, self.seconds = name, at, code, out, seconds
        self.outputs, self.summary = outputs or {}, summary
        self.red = 'failed' if code else ', '.join(k for k in ('missing_match', 'stale_fit', 'alert', 'lost_picks')
                                                   if self.outputs.get(k) == 'true')

    def __repr__(self):
        return f"<{self.name} at {self.at}: exit {self.code}{', RED: ' + self.red if self.red else ''}, {self.seconds:.0f} s>"


class Rehearsal:
    def __init__(self, name, base, world, folder):
        self.name, self.folder = name, Path(folder) / name
        self.repo = self.folder / 'w'
        if not self.repo.exists():
            sandbox.clone(base, self.folder)
        self.world_path, self.world = self.folder / 'world.json', world
        self.now, self.steps = None, []
        self.keys = {k: 'rehearsal-key-' + k.lower() for k in KEYS}

    def at(self, moment):
        self.now = datetime.fromisoformat(moment.replace('Z', '+00:00')).astimezone(UTC)
        return self

    def modes(self, **modes):
        self.world['modes'] = {k.replace('_', '-') if k == 'the_odds_api' else k: v for k, v in modes.items()}
        return self

    def match(self, league, home=None, away=None, **where):
        """The one match of the world that fits (names as on the board)."""
        found = [m for m in self.world['matches'] if m['league'] == league and (home is None or m['home'] == home)
                 and (away is None or m['away'] == away) and all(m.get(k) == v for k, v in where.items())]
        if len(found) != 1:
            raise LookupError(f'{len(found)} matches fit {league} {home} v {away} {where}')
        return found[0]

    def env(self):
        self.world_path.write_text(json.dumps(self.world, ensure_ascii=False), encoding='utf-8')
        passed = {k: v for k, v in os.environ.items() if k.upper() in
                  ('PATH', 'SYSTEMROOT', 'TEMP', 'TMP', 'COMSPEC', 'PATHEXT', 'WINDIR', 'HOME', 'USERPROFILE',
                   'APPDATA', 'LOCALAPPDATA', 'PROGRAMFILES', 'PROGRAMDATA', 'NUMBER_OF_PROCESSORS')}
        cache = self.folder / 'sources'
        if not cache.exists():  # the committed files the invented sources start from
            cache.mkdir()
            for path in list((self.repo / '.football_cache').glob('26*_*.csv')) + \
                    list((self.repo / '.football_cache/europa/sources').glob('*')) + \
                    [self.repo / '.football_cache/fdorg_history_UCL_2026.json']:
                if path.is_file():
                    (cache / path.name).write_bytes(path.read_bytes())
        outputs, summary = self.folder / 'github_output', self.folder / 'github_summary'
        outputs.write_text(''), summary.write_text('')
        return {**passed, **sandbox.settings_env(), **{k: v for k, v in self.keys.items() if v}, 'PYTHONPATH': str(HERE / 'boot'),
                'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1', 'TZ': 'UTC',
                'REHEARSAL_SHIFT': str(self.now.timestamp() - time.time()), 'REHEARSAL_WORLD': str(self.world_path),
                'REHEARSAL_LOG': str(self.folder / 'web.log'), 'REHEARSAL_CSV': str(cache), 'REHEARSAL_EUROPA': str(cache),
                'REHEARSAL_UCL': str(cache / 'fdorg_history_UCL_2026.json'), 'GITHUB_ACTIONS': 'true',
                'GITHUB_REPOSITORY': 'rehearsal/copy', 'GITHUB_OUTPUT': str(outputs), 'GITHUB_STEP_SUMMARY': str(summary),
                'GITHUB_EVENT_NAME': 'schedule', 'GITHUB_SHA': sandbox.git(self.repo, 'rev-parse', 'HEAD').strip(),
                'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}

    def run(self, name, *command, timeout=1500, cwd=None, extra=None, keep=False):
        env, begin = {**self.env(), **(extra or {})}, time.time()
        done = subprocess.run([sys.executable, *command], cwd=cwd or self.repo, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        out = done.stdout.decode('utf-8', errors='replace')
        got = dict(line.split('=', 1) for line in Path(env['GITHUB_OUTPUT']).read_text(encoding='utf-8').splitlines()
                   if '=' in line)
        step = Step(name, self.now.strftime('%Y-%m-%d %H:%M'), done.returncode, out, time.time() - begin, got,
                    Path(env['GITHUB_STEP_SUMMARY']).read_text(encoding='utf-8'))
        self.steps.append(step)
        print(f'[{self.name}] {step}', flush=True)
        log = self.folder / f'{len(self.steps):02d}-{re.sub("[^a-z0-9]+", "-", name.lower())}.log'
        log.write_text(f'{step}\n{got}\n--- summary\n{step.summary}\n--- output\n{out}', encoding='utf-8')
        if not keep:  # the next step starts from main, as a fresh runner does
            self.pull()
        return step

    def pull(self):
        sandbox.git(self.repo, 'fetch', '-q', 'origin', 'main')
        sandbox.git(self.repo, 'reset', '-q', '--hard', 'origin/main')

    # The workflows' own commands (see .github/workflows/).
    def forecast(self, full=False):
        """The daily forecast run; without `full` it leaves out the review it ends with (boot/quick_forecast.py)."""
        return self.run('forecast', 'publish_scheduled_forecasts.py' if full else str(HERE / 'boot' / 'quick_forecast.py'))

    def capture_sha(self):
        return sandbox.git(self.repo, 'rev-parse', 'HEAD').strip()

    def refresh(self):
        return self.run('training refresh', 'refresh_training_data.py', '--publish')

    def refresh_ucl(self):
        return self.run('UCL refresh', 'refresh_ucl_training.py', '--api-key-source', 'environment', '--publish')

    def line_history(self):
        """line-history.yml's hourly recording; no board from either free feed ends it red."""
        return self.run('line history', 'line_history.py', 'record', '--publish')

    def closing(self):
        """One look by the closing collector, then closing-odds.yml's step that fails on a provider outage."""
        step = self.run('closing quotes', 'closing_odds.py', '--api-key-source', 'environment', keep=True)
        check = self.run('closing alert', '-c', "from odds_provider_health import alert_summary as a; import sys; m = a("
                         "'football_output_v2'); print(m); sys.exit(1 if m else 0)")
        if check.code and not step.red:
            step.red, step.outputs['alert_text'] = 'closing odds provider alert', check.out.strip()
        return step

    def review(self):
        """The daily review and its two alert steps; an alert marks the review red, as on GitHub."""
        step = self.run('review', 'publish_performance.py', '--api-key-source', 'environment', '--validate-reports',
                        '--artifact-dir', 'workflow_artifacts', '--clear-lost-pick-alarm', 'none')
        if not step.code:
            health = self.folder / 'pipeline_health.json'
            health.write_bytes((self.repo / 'football_output_v2/performance/pipeline_health.json').read_bytes())
            alert = self.run('review alerts', 'pipeline_health.py', 'alerts', '--health', str(health))
            if alert.code:
                step.red, step.outputs['alert_text'] = 'pipeline health alert', alert.out.strip()
        return step

    def raw(self, name='all_leagues_predictions.csv'):
        """A file of the current forecast run, as a DataFrame."""
        import pandas as pd
        root = self.repo / 'football_output_v2/raw'
        run = json.loads((root / 'current_run.json').read_text(encoding='utf-8')) if (root / 'current_run.json').exists() else {}
        folder = root / 'prediction_runs' / str(run.get('run_id', ''))
        path = folder / name if (folder / name).exists() else root / name
        try:
            return pd.read_csv(path, low_memory=False)
        except (FileNotFoundError, pd.errors.EmptyDataError):
            return pd.DataFrame()

    def performance(self, name):
        path = self.repo / 'football_output_v2/performance' / name
        if name.endswith('.json'):
            return json.loads(path.read_text(encoding='utf-8'))
        import pandas as pd
        return pd.read_csv(path, low_memory=False)
