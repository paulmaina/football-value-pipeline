"""Generate, capture and review scheduled forecasts on fresh main; a lost push race is rebased (forecast_push.py)."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import forecast_push
import league_registry
import lost_pick_email
import model_activity
import odds_api_usage
from prediction_runs import prune_captured_runs
from publish_performance import git

BOT=('-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com')


# What a published run must say out loud (football_value_pipeline_v2_standalone.run_faults); the last one opens the summary.
RUN_FAULTS=(('missing_key_warning','Key missing'),('older_model_warning','Older research model'),('no_price_warning','No prices'))


class ForecastStopped(RuntimeError):
    """A clear, expected stop (not a code failure): reported as one line, no traceback."""


def training_files(work):
    """Every registry league's refreshed training files."""
    cache = work/'.football_cache'
    training = [p for league in league_registry.REGISTRY for pattern in league.cache_globs()
                for p in sorted(cache.glob(pattern)) if p.is_file()]
    status = work/'docs/ucl_training_refresh_status.json'
    if status.exists(): training.append(status)
    return training


def read_outcome(path):
    """The pipeline's run outcome, or None when it wrote none (older or mocked runners)."""
    try:
        data=json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError,ValueError):
        return None
    return data if isinstance(data,dict) else None


def usage_record(outcome,attempt,repo=None):
    usage=outcome.get('odds_api') or {}
    record={'recorded_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'workflow':'scheduled-forecasts','outcome':outcome.get('status',''),'attempt':attempt,
            'calls':usage.get('calls',0),'credits_spent':usage.get('credits_spent',0),
            'by_endpoint':usage.get('by_endpoint',{}),'slots':usage.get('slots',{}),
            'remaining_total':usage.get('remaining_total'),'all_keys_exhausted':usage.get('all_keys_exhausted',False)}
    if outcome.get('message'):record['message']=outcome['message']
    if outcome.get('forecast_rows') is not None:record['forecast_rows']=outcome['forecast_rows']
    if outcome.get('odds_provider'):record['odds_provider']=outcome['odds_provider']  # provider switch on only
    if outcome.get('european_alternates_48h'):record['european_alternates_48h']=outcome['european_alternates_48h']
    if outcome.get('matches_without_forecast'):record['matches_without_forecast']=outcome['matches_without_forecast']  # pipeline_health.missed_matches
    if repo is not None and record.get('odds_provider'):
        import odds_provider  # reporting only: projected kit requests per day against the daily allowance
        record['odds_provider_projection']=odds_provider.projection_for(record,repo)
    return record


def report(outcome,record):
    """One readable block in the run summary: the outcome line first, then credits (and providers, switch on)."""
    import odds_provider
    lines=[str(outcome.get('message') or ''),*[str(n) for n in outcome.get('notes') or []],
           *[str(outcome.get(key) or '') for key in ('no_result_note','new_club_note','finals_note')]]
    if outcome.get('stale_fit_warning'):
        # First in the run summary, and a warning annotation on the run page (no other notification is set up).
        lines.insert(0,f"## \u26a0\ufe0f {outcome['stale_fit_warning']}")  # warning sign; this file stays ASCII
        print(f"::warning title=Stale research fit::{outcome['stale_fit_warning']}",flush=True)
    if outcome.get('european_check_warning'):  # a warning only: this one never ends the run red
        lines.insert(0,f"## \u26a0\ufe0f {outcome['european_check_warning']}")
        print(f"::warning title=European live check::{outcome['european_check_warning']}",flush=True)
    for key,title in RUN_FAULTS:
        if outcome.get(key):
            lines.insert(0,f"## \u26a0\ufe0f {outcome[key]}")
            print(f"::warning title={title}::{outcome[key]}",flush=True)
    if outcome.get('missing_match_warning'):
        lines.insert(0,f"## \u26a0\ufe0f {outcome['missing_match_warning']}")
        print(f"::warning title=Match without a forecast::{outcome['missing_match_warning']}",flush=True)
    providers=('\n'+odds_provider.summary_markdown(record['odds_provider'])) if record.get('odds_provider') else ''
    if record.get('odds_provider_projection'):providers+='\n'+odds_provider.projection_markdown(record['odds_provider_projection'])
    odds_api_usage.write_step_summary('\n\n'.join(line for line in lines if line)+'\n\n'+odds_api_usage.summary_markdown(record)+providers)


def append_records(work,records):
    for record in records:odds_api_usage.append_log(record,work)
    return str(odds_api_usage.LOG)


def commit_usage_only(work,base,records,message):
    """Commit and push just the usage log on a run that publishes nothing else."""
    git(work,'add','--',append_records(work,records))
    if git(work,'diff','--cached','--quiet',check=False).returncode==0:return
    git(work,*BOT,'commit','-m',message)
    forecast_push.land(work,base)


def commit_activity_only(work,base):
    """Commit and push just the model activity log when it is the run's only change."""
    if not (work/model_activity.LOG).exists():return
    git(work,'add','--',model_activity.LOG.as_posix())
    if git(work,'diff','--cached','--quiet',check=False).returncode==0:return
    git(work,*BOT,'commit','-m','Record model activity (forecasts unchanged) [skip ci]')
    forecast_push.land(work,base)


def publish(repo,attempts=3,runner=None):
    """Generate and publish one forecast run. A push that loses a race to another workflow is rebased onto the latest
    main and retried (forecast_push.land, up to 10 minutes); only when main changed something the forecast rests on is
    the forecast generated again, at most `attempts` times in all."""
    runner=runner or subprocess.run;repo=repo.resolve()
    # Every attempt spends credits, so every attempt's usage is logged once a push lands.
    records=[]
    with tempfile.TemporaryDirectory(prefix='forecast-publish-') as directory:
        for attempt in range(attempts):
            git(repo,'fetch','origin','main');base=git(repo,'rev-parse','FETCH_HEAD').stdout.strip()
            work=Path(directory)/str(attempt);git(repo,'worktree','add','--detach',str(work),base)
            outcome_path=Path(directory)/f'outcome-{attempt}.json'
            try:
                # No legacy companion: its only readers were the archived forward trials.
                try:
                    runner([sys.executable,'football_value_pipeline_v2_standalone.py','--leagues',*league_registry.keys(),
                        '--additional-odds-coverage','all','--api-key-source','environment',
                        '--no-legacy-comparison','--research-free-sources',
                        '--run-outcome-out',str(outcome_path)],cwd=work,check=True)
                except subprocess.CalledProcessError:
                    outcome=read_outcome(outcome_path)
                    if outcome is not None:
                        records.append(usage_record(outcome,attempt,work));report(outcome,records[-1])
                    if outcome is not None and outcome.get('status')==odds_api_usage.CREDITS_EXHAUSTED:
                        # Keep the balances visible on main, then stop with one line.
                        try:commit_usage_only(work,base,records,'Record Odds API usage (credits exhausted)')
                        except RuntimeError as error:print(f'::warning::Usage log not published: {error}',flush=True)
                        raise ForecastStopped(odds_api_usage.EXHAUSTED_MESSAGE) from None
                    raise
                outcome=read_outcome(outcome_path)
                if outcome is not None:
                    records.append(usage_record(outcome,attempt,work));report(outcome,records[-1])
                    if outcome.get('status')==odds_api_usage.NO_FIXTURES:
                        # Not an error: nothing to forecast, nothing to capture.
                        commit_usage_only(work,base,records,'Record Odds API usage (no fixtures)');return outcome
                runner([sys.executable,'workflow_checks.py','raw'],cwd=work,check=True)
                runner([sys.executable,'format_football_output.py'],cwd=work,check=True)
                # Narrow-margin report: read-only over raw/, written to readable/ (committed with the review).
                runner([sys.executable,'narrow_margin_report.py'],cwd=work,check=True)
                # Model activity (reporting only; never fails the run): stale fits, switch changes, master fallback, UCL and UEL checks.
                model_activity.record_forecast(work,work/'football_output_v2/raw')
                git(work,'add','football_output_v2/raw')
                # Preserve the exact validated source revision used by this
                # forecast, including downloads newer than the refresh job.
                # Odds response caches and collection checkpoints are separate.
                # Europa's reconciled snapshot and sources are committed like the others.
                training = training_files(work)
                if training:
                    git(work,'add','--',*[str(p.relative_to(work)) for p in training])
                if git(work,'diff','--cached','--quiet',check=False).returncode==0:
                    # Forecasts unchanged: an activity-only change (switch, stale fit, ...) is still published alone.
                    commit_activity_only(work,base);return outcome
                git(work,*BOT,'commit','-m','Generate automated pre-match forecasts')
                # Capture forecast commit before review output is committed. Token pushes do not trigger other workflows.
                sha=git(work,'rev-parse','HEAD').stdout.strip()
                runner([sys.executable,'performance_tracking.py','capture','--commit-sha',sha],cwd=work,check=True)
                # Captured, non-current bundles leave in the commit that adds their snapshots.
                pruned=prune_captured_runs(work/'football_output_v2')
                runner([sys.executable,'performance_tracking.py','review','--api-key-source','environment'],cwd=work,check=True)
                runner([sys.executable,'workflow_checks.py','reports','--output',
                    'football_output_v2/performance/workflow_health.json'],cwd=work,check=True)
                git(work,'add','football_output_v2/performance','football_output_v2/readable')
                if (work/model_activity.LOG).exists():git(work,'add','--',model_activity.LOG.as_posix())
                if records:git(work,'add','--',append_records(work,records))
                if pruned:
                    git(work,'add','--all','--',*[f'football_output_v2/raw/prediction_runs/{run}' for run in pruned])
                if git(work,'diff','--cached','--quiet',check=False).returncode:
                    git(work,*BOT,'commit','-m','Capture and grade automated forecasts')
                lost_pick_email.reviewed(forecast_push.land(work,base))
                return outcome
            except forecast_push.Overlap as overlap:
                print(f'{overlap}; generate the forecasts again on latest main. No force push.',flush=True)
            finally:git(repo,'worktree','remove','--force',str(work),check=False)
    raise RuntimeError('Scheduled forecast push did not succeed after retries')


def workflow_alert(outcome,flag,key,output=None):
    """Tell the workflow (GITHUB_OUTPUT `flag`, and `key` with the text) whether the outcome carries this warning."""
    text=(outcome or {}).get(key) if isinstance(outcome,dict) else None
    output=output or os.environ.get('GITHUB_OUTPUT')
    if output:
        with open(output,'a',encoding='utf-8') as handle:
            handle.write(f"{flag}={'true' if text else 'false'}\n")
            if text:handle.write(f'{key}='+' '.join(str(text).split())+'\n')
    return bool(text)


def stale_alert(outcome,output=None):
    """After everything is published: tell the workflow (GITHUB_OUTPUT stale_fit) whether a live forecast used a
    stale research fit, so its last step can fail the job and GitHub emails the failure. Never fails itself."""
    return workflow_alert(outcome,'stale_fit','stale_fit_warning',output)


def missing_match_alert(outcome,output=None):
    """The same for a listed match the run dropped because it does not know a team name (22 Dec 2026). A match dropped only for
    a club with no result in its league yet is a line in the summary (no_result_note), never a red run (24 Dec 2026)."""
    return workflow_alert(outcome,'missing_match','missing_match_warning',output)


def run_fault_alert(outcome,output=None):
    """The same for a run without a price, with matches rated by the older research model, or without a feed's key
    (24 Dec 2026)."""
    said=[outcome[key] for key,_ in reversed(RUN_FAULTS) if outcome.get(key)] if isinstance(outcome,dict) else []
    return workflow_alert({'run_fault_warning':' '.join(said)},'run_fault','run_fault_warning',output)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',type=Path,default=Path('.'));args=parser.parse_args(argv)
    try:
        outcome=publish(args.repo)
    except ForecastStopped as stop:
        print(f'::error::{stop}',flush=True)
        return 1
    # The forecast is published; the workflow's last steps turn a fault, a dropped match or a stale fit into a red job.
    run_fault_alert(outcome)
    missing_match_alert(outcome)
    stale_alert(outcome)
    return 0


if __name__=='__main__':raise SystemExit(main())
