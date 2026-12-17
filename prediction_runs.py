"""Complete immutable prediction generations and an atomic current-run pointer.

Local save times are not independent forward-capture evidence. Cloud capture
still uses its actual receipt time, including for runs uploaded together.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
import hashlib
import errno
import json
import logging
import os
from pathlib import Path
import re
import shutil
import socket
import tempfile
import time
import uuid
import warnings

RUNS = 'prediction_runs'
POINTER = 'current_run.json'
MANIFEST = 'run_manifest.json'
LOCK = '.prediction-run.lock'
LOCK_OWNER = 'owner.json'
LOCK_GUARD = '.prediction-run.guard'
# Experiment files capture() copies verbatim from a bundle into its archive.
# Retired experiments (archive/) are no longer captured, so they never block pruning.
SIDECARS = frozenset({'bet365_vs_pinnacle.csv', 'price_edge_tagged_candidates.csv', 'cagey_tier_shortlist.csv',
                      'corners_shadow.csv',  # retired 24 Nov 2026; still copied from older bundles
                      'master_shortlist.csv', 'master_shortlist_new.csv', 'master_shortlist_old.csv',
                      'master_shortlist_strong.csv',
                      'cagey_correction_monitoring.csv'})
# An ownerless lock younger than this may belong to a writer that has created
# the directory but not yet recorded itself; older ones are abandoned.
OWNERLESS_LOCK_GRACE_SECONDS = 120


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive_identity(metadata, directory_name):
    run_id = metadata.get('prediction_run_id', '')
    source = metadata.get('git_commit_sha', '')
    archive_id = metadata.get('archive_id', '')
    if (not re.fullmatch('[0-9a-f]{64}', run_id) or not re.fullmatch('[0-9a-fA-F]{40}', source)
            or archive_id != digest(('prediction-run:'+run_id).encode())[:40]
            or directory_name != archive_id[:16]):
        raise ValueError('Invalid prediction-run archive identity')
    return archive_id


def validate_archive_binding(directory, metadata):
    """Bind renamed snapshot core files to their complete original generation."""
    manifest = json.loads((directory/MANIFEST).read_bytes())
    identity = {k: manifest[k] for k in ('version', 'generated_at_utc', 'sha256')}
    if (digest(encoded(identity)) != metadata['prediction_run_id']
            or manifest['run_id'] != metadata['prediction_run_id']):
        raise ValueError('Archived prediction-run identity mismatch')
    for original, archived in [('all_leagues_predictions.csv','predictions.csv'),
            ('conservative_bet_shortlist.csv','shortlist.csv'),
            ('conservative_bet_summary.json','selection_summary.json')]:
        if digest((directory/archived).read_bytes()) != manifest['sha256'].get(original):
            raise ValueError('Archived prediction-run content mismatch')


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.run-write-', delete=False) as file:
        temporary = Path(file.name)
        file.write(data)
        file.flush()
        os.fsync(file.fileno())
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def validate_bundle(directory):
    directory = Path(directory)
    manifest = json.loads((directory/MANIFEST).read_bytes())
    identity = {k: manifest[k] for k in ('version', 'generated_at_utc', 'sha256')}
    if manifest['version'] != 1 or digest(encoded(identity)) != manifest['run_id']:
        raise ValueError('Invalid prediction-run identity')
    required = {'all_leagues_predictions.csv', 'conservative_bet_shortlist.csv',
                'conservative_bet_summary.json', 'pipeline_run_metadata.json'}
    if not required.issubset(manifest['sha256']):
        raise ValueError('Incomplete prediction-run manifest')
    for name, expected in manifest['sha256'].items():
        relative = Path(name)
        if (relative.is_absolute() or '..' in relative.parts or '\\' in name
                or not relative.parts or name == MANIFEST):
            raise ValueError('Unsafe prediction-run path')
        file = directory/relative
        if any(p.is_symlink() for p in (file, *file.parents)) or digest(file.read_bytes()) != expected:
            raise ValueError('Prediction-run checksum mismatch: '+name)
    summary = json.loads((directory/'conservative_bet_summary.json').read_bytes())
    if summary['generated_at_utc'] != manifest['generated_at_utc']:
        raise ValueError('Prediction-run generation mismatch')
    return manifest


def resolve_raw(raw):
    """Resolve once per operation; never fall back from a corrupt pointer."""
    raw = Path(raw)
    pointer = raw/POINTER
    if not pointer.exists():
        return raw  # Existing historical checkouts and explicit bundle paths.
    data = json.loads(pointer.read_bytes())
    run_id = data.get('run_id', '')
    if data.get('version') != 1 or not re.fullmatch('[0-9a-f]{64}', run_id):
        raise ValueError('Invalid current prediction-run pointer')
    directory = raw/RUNS/run_id
    manifest = validate_bundle(directory)
    if manifest['run_id'] != run_id or digest((directory/MANIFEST).read_bytes()) != data.get('manifest_sha256'):
        raise ValueError('Current prediction-run binding mismatch')
    return directory


def process_start_token(pid):
    """Opaque start-time token for a running process; None if it is not running.

    Comparing tokens detects a recycled PID. 'running' means the process
    exists but its start time cannot be read (for example another user's).
    """
    if os.name == 'nt':
        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        handle = kernel32.OpenProcess(0x1000, False, int(pid))  # QUERY_LIMITED_INFORMATION
        if not handle:
            return 'running' if ctypes.get_last_error() == 5 else None  # 5 = access denied
        try:
            code = wintypes.DWORD()
            if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)) and code.value != 259:
                return None  # 259 = STILL_ACTIVE
            created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
            if not kernel32.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                            ctypes.byref(kernel), ctypes.byref(user)):
                return 'running'
            return str(created.dwHighDateTime << 32 | created.dwLowDateTime)
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return None
    except PermissionError:
        pass
    try:  # Linux: field 22 (starttime) of /proc/<pid>/stat.
        return Path(f'/proc/{int(pid)}/stat').read_text().rsplit(')', 1)[1].split()[19]
    except (OSError, IndexError):
        return 'running'


def lock_owner():
    return {'pid': os.getpid(), 'host': socket.gethostname(),
            'process_started': process_start_token(os.getpid()),
            'acquired_at_utc': datetime.now(timezone.utc).isoformat()}


def stale_lock_reason(lock, owner_bytes):
    """Why an existing lock is abandoned, or None while it may be in use."""
    try:
        owner = json.loads(owner_bytes) if owner_bytes is not None else None
        pid = int(owner['pid'])
        host = str(owner['host'])
    except (ValueError, TypeError, KeyError):
        owner = None
    if owner is None:
        try:
            age = time.time() - lock.stat().st_mtime
        except FileNotFoundError:
            return 'lock already removed'
        return (f'ownerless lock is {age:.0f}s old' if age > OWNERLESS_LOCK_GRACE_SECONDS else None)
    if host != socket.gethostname():
        return None  # Another machine's process cannot be checked from here.
    current = process_start_token(pid)
    if current is None:
        return f'owner process {pid} is no longer running'
    recorded = owner.get('process_started')
    if recorded not in (None, 'running') and current != 'running' and current != recorded:
        return f'owner process {pid} exited and its PID was reused'
    return None


def _read_owner(lock):
    try:
        return (lock/LOCK_OWNER).read_bytes()
    except OSError:
        return None


@contextmanager
def lock_guard(raw):
    """Serialize lock-directory changes with a crash-released OS file lock.

    Keep the guard file permanently: unlinking it would let contenders lock
    different inodes. The lease covers only metadata changes, not model fitting.
    """
    with (Path(raw)/LOCK_GUARD).open('a+b') as guard:
        if guard.seek(0, os.SEEK_END) == 0:
            guard.write(b'\0')
            guard.flush()
        guard.seek(0)
        if os.name == 'nt':
            import msvcrt
            take = lambda: msvcrt.locking(guard.fileno(), msvcrt.LK_NBLCK, 1)
            drop = lambda: msvcrt.locking(guard.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            take = lambda: fcntl.flock(guard.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            drop = lambda: fcntl.flock(guard.fileno(), fcntl.LOCK_UN)
        deadline = time.monotonic() + 10
        while True:
            try:
                take()
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN):
                    raise
                if time.monotonic() >= deadline:
                    raise RuntimeError('Prediction lock metadata is busy; retry the run') from exc
                time.sleep(0.05)
        try:
            yield
        finally:
            guard.seek(0)
            drop()


def _discard_stale_lock(lock, owner_bytes):
    """Remove only the still-stale directory, with lock_guard already held."""
    if not lock.exists():
        return True
    # Check before renaming; no other cooperating writer can change the lock
    # until the metadata guard is released. Recheck age for ownerless locks.
    if _read_owner(lock) != owner_bytes or not stale_lock_reason(lock, owner_bytes):
        return False
    tombstone = lock.with_name(f'{LOCK}.stale-{uuid.uuid4().hex}')
    try:
        os.rename(lock, tombstone)
    except FileNotFoundError:
        return True
    except OSError:
        return False
    shutil.rmtree(tombstone, ignore_errors=True)
    return True


def acquire_lock(raw):
    with lock_guard(raw):
        return _acquire_lock(raw)


def _acquire_lock(raw):
    """Create the writer lock, reclaiming one left by a process that died.

    The lock directory records its owner (PID, host, process start time).
    A lock is reclaimed only if that process is provably gone on this host,
    or if it has no owner record after the grace period. A live writer or an
    unverifiable owner on another host still blocks the run.
    """
    lock = Path(raw)/LOCK
    for attempt in range(3):
        try:
            lock.mkdir()
        except FileExistsError as exc:
            owner_bytes = _read_owner(lock)
            reason = stale_lock_reason(lock, owner_bytes)
            if reason and attempt < 2 and _discard_stale_lock(lock, owner_bytes):
                logging.getLogger(__name__).warning(
                    'Reclaimed stale prediction-run lock %s (%s).', lock, reason)
                continue
            try:
                owner = json.loads(owner_bytes) if owner_bytes else {}
            except ValueError:
                owner = {}
            detail = (f" (pid {owner.get('pid')} on {owner.get('host')} since {owner.get('acquired_at_utc')})"
                      if owner else '')
            raise RuntimeError('Another prediction writer is active'+detail+'. If interrupted, verify it '
                               'stopped before removing '+str(lock)) from exc
        try:
            atomic_write(lock/LOCK_OWNER, encoded(lock_owner()))
        except BaseException:
            _release_lock(lock)
            raise
        return lock
    raise RuntimeError('Could not acquire prediction-run lock '+str(lock))


def release_lock(lock):
    try:
        with lock_guard(lock.parent):
            _release_lock(lock)
    except (OSError, RuntimeError) as exc:
        logging.getLogger(__name__).warning('Could not release prediction-run lock %s (%s)', lock, exc)


def _release_lock(lock):
    """Retry Windows sharing/access denials without masking the run's outcome.

    A persistent failure leaves an ownerless lock in place; the next writer
    reclaims it once the grace period shows no writer is initialising it.
    """
    try:
        (lock/LOCK_OWNER).unlink(missing_ok=True)
    except OSError:
        pass
    for attempt in range(6):
        try:
            lock.rmdir()
            return
        except FileNotFoundError:
            return
        except OSError as exc:
            if isinstance(exc, PermissionError) and attempt < 5:
                time.sleep(0.1 * 2**attempt)
                continue
            logging.getLogger(__name__).warning(
                'Prediction writer stopped, but its lock could not be removed: %s (%s). '
                'Before the next run, verify no prediction writer is running and remove '
                'this lock directory. Published outputs are unchanged by this cleanup failure.',
                lock, type(exc).__name__)
            return


# While a run is staged: (the run it follows, the output folder that holds raw/ and performance/).
_PREVIOUS = ContextVar('previous_prediction_run', default=None)


def previous_run():
    """The staged run's predecessor, for what one run carries over from the last (the Lucky set, lucky_sets.py); None
    outside stage_run."""
    return _PREVIOUS.get()


@contextmanager
def stage_run(raw, *, seed=False, validation_cache=True):
    """Serialize writers; failed fits never modify the published generation.

    validation_cache=False: the run's policy does not use goal-market validation,
    so its cached reports are not carried into the new bundle. Earlier bundles
    keep theirs.
    """
    raw = Path(raw)
    raw.mkdir(parents=True, exist_ok=True)
    lock = acquire_lock(raw)
    try:
        with tempfile.TemporaryDirectory(prefix='.prediction-stage-', dir=raw.parent) as temporary:
            staging = Path(temporary)/'raw'
            staging.mkdir()
            previous = resolve_raw(raw)
            # Mutable validation-cache projections keep their existing invalidation
            # behavior; forecast readers still use the verified immutable bundle.
            sources = previous if seed else raw
            for source in sources.iterdir():
                validation = source.name.endswith('_goal_market_validation.json')
                if source.is_file() and (seed or validation) and (validation_cache or not validation):
                    if source.name not in (POINTER, MANIFEST, LOCK_GUARD):
                        shutil.copyfile(source, staging/source.name)
            token = _PREVIOUS.set((previous, raw.parent))
            try:
                yield staging
            finally:
                _PREVIOUS.reset(token)
    finally:
        release_lock(lock)


def publish_run(staging, raw):
    """Freeze all run files, update compatibility views, then switch one pointer.

    Readers follow the immutable bundle, not the compatibility copies. Exception
    rollback restores those copies too; a killed writer leaves the old pointer.
    """
    staging, raw = Path(staging), Path(raw)
    summary = json.loads((staging/'conservative_bet_summary.json').read_bytes())
    files = {p.relative_to(staging).as_posix(): digest(p.read_bytes())
             for p in sorted(staging.rglob('*')) if p.is_file() and p.name != MANIFEST}
    identity = {'version': 1, 'generated_at_utc': summary['generated_at_utc'], 'sha256': files}
    manifest = {**identity, 'run_id': digest(encoded(identity)),
                'saved_at_utc': datetime.now(timezone.utc).isoformat()}
    atomic_write(staging/MANIFEST, encoded(manifest))
    validate_bundle(staging)
    target = raw/RUNS/manifest['run_id']
    target.parent.mkdir(exist_ok=True)
    if target.exists():
        existing = validate_bundle(target)
        if any(existing[k] != manifest[k] for k in identity):
            raise ValueError('Immutable prediction-run conflict')
    else:
        # Same filesystem: incomplete bundle directories never become visible.
        staging.rename(target)
    with tempfile.TemporaryDirectory(prefix='.prediction-backup-', dir=raw.parent) as temporary:
        backup = Path(temporary)
        old_files = [p for p in raw.iterdir() if p.is_file() and p.name not in (POINTER, LOCK_GUARD)]
        overwritten = {raw/name for name in files if (raw/name).is_file()}
        for file in set(old_files) | overwritten:
            saved = backup/file.relative_to(raw)
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, saved)
        written = []
        try:
            for name in files:
                # Timestamped decision history is retained separately too.
                written.append(raw/name)
                atomic_write(raw/name, (target/name).read_bytes())
            for file in old_files:
                managed = (file.name.endswith(('_predictions.csv', '_diagnostics.json',
                           '_scorelines.json', '_goal_market_validation.json', '_decay_tuning.json',
                           '_market_weight_validation.json', '_experiment.json'))
                           and '_backtest_' not in file.name)
                if managed and file.name not in files:
                    file.unlink()
            atomic_write(raw/POINTER, encoded({'version': 1, 'run_id': manifest['run_id'],
                         'manifest_sha256': digest((target/MANIFEST).read_bytes())}))
        except BaseException:
            for file in written:
                if file.is_file():
                    file.unlink()
            for file in backup.rglob('*'):
                if file.is_file():
                    shutil.copyfile(file, raw/file.relative_to(backup))
            raise
    return target


def capture_runs(root, source_commit, *, captured_at=None):
    """Capture every uploaded generation at actual receipt time, never saved time."""
    from performance_tracking import MIN_LEAD_MINUTES, capture, now_utc, read_csv, utc
    from workflow_checks import raw_check
    root = Path(root)
    clock = captured_at or now_utc()
    if clock.tzinfo is None:
        raise ValueError('captured_at must have timezone information')
    current = resolve_raw(root/'raw')
    snapshots = root/'performance'/'snapshots'
    count = 0
    for directory in sorted((root/'raw'/RUNS).glob('*')):
        if not directory.is_dir() or not re.fullmatch('[0-9a-f]{64}', directory.name):
            raise ValueError('Invalid prediction-run directory')
        manifest = validate_bundle(directory)
        if manifest['run_id'] != directory.name:
            raise ValueError('Prediction-run directory identity mismatch')
        # An existing verified archive is immutable. Replaying it against today's
        # code cannot improve it and can block capture of a new generation.
        if _captured(snapshots, directory):
            continue
        generated = utc(manifest['generated_at_utc'])
        if generated is None or generated > clock + timedelta(minutes=5):
            raise ValueError(f"Prediction run {directory.name}: invalid generation time for capture")
        cutoff = max(clock, generated) + timedelta(minutes=MIN_LEAD_MINUTES)
        forecasts = read_csv(directory/'all_leagues_predictions.csv')
        if not forecasts:
            raise ValueError(f"Prediction run {directory.name}: cannot capture an empty forecast")
        if not any((kickoff := utc(row.get('kickoff_utc'))) and kickoff >= cutoff for row in forecasts):
            print(f"Prediction run {directory.name}: no verifiable pre-kickoff fixtures; snapshot skipped.")
            continue
        try:
            raw_check(root, raw_dir=directory)
        except ValueError as exc:
            message = f"Prediction run {directory.name}: {exc}"
            if directory == current:
                raise ValueError(message) from exc
            # Keep the rejected historical bundle for investigation, but never
            # let its replay failure block a verified new forecast.
            warnings.warn(f"{message}; historical snapshot skipped", RuntimeWarning)
            continue
        count += bool(capture(source_commit, root=root, captured_at=clock,
                              raw_dir=directory, prediction_run_id=manifest['run_id']))
    return count


def _captured(snapshots, bundle):
    """True only if reporting accepts this run's archive and it holds all the run's sidecars.

    Snapshot loading leaves sidecar checksums to each experiment, so every
    sidecar in the bundle must be archived byte-identical to the bundle copy.
    """
    from performance_tracking import load_snapshot
    run_id = bundle.name
    directory = snapshots/digest(('prediction-run:'+run_id).encode())[:16]
    if not directory.exists():
        return False  # A new run has no archive to validate yet.
    try:
        snapshot = load_snapshot(directory)
        # Legacy commit snapshots skip run binding, so require a prediction-run archive.
        if (snapshot is None or 'archive_id' not in snapshot[0]
                or snapshot[0]['prediction_run_id'] != run_id):
            return False
        manifest = validate_bundle(bundle)
        archived = snapshot[0]['sha256']
        return manifest['run_id'] == run_id and all(
            archived.get(name) == expected and digest((directory/name).read_bytes()) == expected
            for name, expected in manifest['sha256'].items() if name in SIDECARS)
    except Exception:
        return False


def prune_captured_runs(root):
    """Delete non-current run bundles whose graded content is already archived.

    Keeps the current run and every run without a verified snapshot. Call after
    capture and commit the deletions with the snapshots they rely on. A missing
    or unreadable pointer, run folder or snapshot folder deletes nothing.
    """
    root = Path(root)
    raw, snapshots = root/'raw', root/'performance'/'snapshots'
    try:
        current = json.loads((raw/POINTER).read_bytes())['run_id']
        if not snapshots.is_dir() or not re.fullmatch('[0-9a-f]{64}', current):
            return []
        directories = sorted(p for p in (raw/RUNS).iterdir() if p.is_dir())
    except (OSError, ValueError, KeyError, TypeError):
        return []
    pruned = [d for d in directories if d.name != current
              and re.fullmatch('[0-9a-f]{64}', d.name) and _captured(snapshots, d)]
    if not pruned:
        return []
    # Move out of the run folder first: capture_runs rejects a half-deleted bundle.
    with tempfile.TemporaryDirectory(prefix='.prediction-prune-', dir=root,
                                     ignore_cleanup_errors=True) as temporary:
        for directory in pruned:
            directory.rename(Path(temporary)/directory.name)
    return [d.name for d in pruned]
