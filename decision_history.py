"""Each forecast run's timestamped decision rows (raw/shortlist_history), plain CSV or gzip-compressed.

The pipeline writes one file per run, never changed afterwards. Until 3 Dec 2026 it was
``conservative_decisions_<stamp>.csv``; since the cache clean-up it is ``conservative_decisions_<stamp>.csv.gz``,
compressed deterministically (fixed gzip header: no file name, mtime 0), and the earlier files were converted from
their committed bytes. Readers (``clv_report``, ``scripts/previous_master_replay.py``) take both through ``files``
and get identical rows: the decompressed content is byte for byte the CSV the run wrote.

Run manifests (each bundle's and each archived snapshot's ``run_manifest.json``) record a run's decision file by
the name and SHA-256 it was written with. A manifest written before the conversion names ``<stamp>.csv`` with the
hash of the plain CSV; ``verify`` checks a converted file by the hash of its decompressed content, so every recorded
hash stays as written. A manifest naming ``<stamp>.csv.gz`` is checked by the file's own bytes.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
from pathlib import Path
import struct
import zlib

FOLDER = 'shortlist_history'
PREFIX = 'conservative_decisions_'
PLAIN, GZ = '.csv', '.csv.gz'
# A fixed gzip header (RFC 1952): magic, deflate, no flags, mtime 0, XFL 2 (best compression), OS 255 (unknown).
GZIP_HEADER = b'\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff'


def gzip_bytes(data: bytes) -> bytes:
    """Gzip ``data`` with the fixed header at the best compression level: the same bytes for the same content and
    the same zlib (Python on Windows bundles zlib-ng, which may compress differently; content is what is verified)."""
    compressor = zlib.compressobj(9, zlib.DEFLATED, -zlib.MAX_WBITS)
    body = compressor.compress(data) + compressor.flush()
    return GZIP_HEADER + body + struct.pack('<II', zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF)


def logical_name(path) -> str | None:
    """``conservative_decisions_<stamp>.csv`` for a decision file, plain or compressed; None for any other name."""
    name = Path(path).name
    if not name.startswith(PREFIX):
        return None
    if name.endswith(GZ):
        return name[:-len('.gz')]
    return name if name.endswith(PLAIN) else None


def stamp(path) -> str | None:
    name = logical_name(path)
    return None if name is None else name[len(PREFIX):-len(PLAIN)]


def read_bytes(path) -> bytes:
    """The CSV the run wrote: a ``.csv.gz`` decompressed, a ``.csv`` as it is."""
    data = Path(path).read_bytes()
    return gzip.decompress(data) if str(path).endswith('.gz') else data


def content_sha256(path) -> str:
    return hashlib.sha256(read_bytes(path)).hexdigest()


def files(folder) -> list[Path]:
    """Every decision file in ``folder``, one per run, in the order of their plain names (the run stamp).

    Both forms of one run should never exist together; if they do and hold the same CSV, the ``.csv.gz`` is used,
    and different contents are refused.
    """
    chosen: dict[str, Path] = {}
    folder = Path(folder)
    if not folder.is_dir():
        return []
    for path in folder.iterdir():
        name = logical_name(path)
        if name is None or not path.is_file():
            continue
        other = chosen.get(name)
        if other is not None:
            if read_bytes(other) != read_bytes(path):
                raise ValueError(f'{folder}: {other.name} and {path.name} hold different decision rows')
            path = path if path.name.endswith(GZ) else other
        chosen[name] = path
    return [chosen[name] for name in sorted(chosen)]


def write(frame, folder, run_stamp: str) -> Path:
    """Write a run's decision rows as ``conservative_decisions_<stamp>.csv.gz`` (the CSV ``to_csv`` writes,
    compressed with the fixed header) and return its path."""
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)
    path = Path(folder) / f'{PREFIX}{run_stamp}{GZ}'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip_bytes(buffer.getvalue()))
    return path


def recorded_for_run(history, manifest=None, generated_utc=None) -> Path | None:
    """A run's own decision rows in ``history`` (raw/shortlist_history), or None.

    The file the run's manifest (``run_manifest.json``) records, in either form; failing that, the first file stamped
    at or after the run's generation clock and within 30 minutes of it (as the pipeline writes it right after its
    lists and master; ``scripts/previous_master_replay.recorded_decisions``)."""
    import pandas as pd
    kept = {logical_name(path): path for path in files(history)}
    if manifest is not None and Path(manifest).exists():
        for name in json.loads(Path(manifest).read_bytes()).get('sha256', {}):
            if name.startswith(FOLDER + '/') and logical_name(name) in kept:
                return kept[logical_name(name)]
    if generated_utc is None:
        return None
    generated = pd.Timestamp(generated_utc)
    generated = generated.tz_localize('UTC') if generated.tzinfo is None else generated.tz_convert('UTC')
    for name in sorted(kept):
        when = pd.to_datetime(stamp(name), format='%Y%m%dT%H%M%S%fZ', utc=True)
        if generated <= when <= generated + pd.Timedelta(minutes=30):
            return kept[name]
    return None


def manifest_entries(root) -> list[tuple[Path, str, str]]:
    """(manifest, recorded name, recorded sha256) for every decision file a run manifest under ``root``
    (football_output_v2) records: each archived snapshot and each run bundle."""
    root = Path(root)
    manifests = sorted((root / 'performance' / 'snapshots').glob('*/run_manifest.json'))
    manifests += sorted((root / 'raw' / 'prediction_runs').glob('*/run_manifest.json'))
    out = []
    for manifest in manifests:
        for name, digest in json.loads(manifest.read_bytes()).get('sha256', {}).items():
            if name.startswith(FOLDER + '/') and logical_name(name) is not None:
                out.append((manifest, name, digest))
    return out


def verify(root) -> dict:
    """Check every recorded decision file against raw/shortlist_history (football_output_v2 is ``root``).

    A recorded ``.csv`` is compared with the decompressed content of the file now kept for that run (the hash stays
    as written); a recorded ``.csv.gz`` with the file's own bytes. Runs whose decision file was never recorded in a
    manifest (before run bundles) are counted, not failed.
    """
    root = Path(root)
    kept = {logical_name(p): p for p in files(root / 'raw' / FOLDER)}
    hashes: dict[Path, tuple[str, str]] = {}
    checked, problems, recorded = 0, [], set()
    for manifest, name, digest in manifest_entries(root):
        logical = logical_name(name)
        path = kept.get(logical)
        if path is None:
            continue  # a run bundle's own copy only (e.g. the current run, whose history file is in its bundle)
        if path not in hashes:
            data = path.read_bytes()
            content = gzip.decompress(data) if path.name.endswith('.gz') else data
            hashes[path] = hashlib.sha256(data).hexdigest(), hashlib.sha256(content).hexdigest()
        own, content = hashes[path]
        actual = own if name.endswith('.gz') else content
        checked += 1
        recorded.add(logical)
        if actual != digest:
            problems.append({'manifest': manifest.relative_to(root).as_posix(), 'name': name,
                             'recorded_sha256': digest, 'actual_sha256': actual})
    return {'files': len(kept), 'compressed': sum(p.name.endswith('.gz') for p in kept.values()),
            'manifest_entries_checked': checked, 'files_with_a_recorded_hash': len(recorded),
            'files_without_a_recorded_hash': len(set(kept) - recorded), 'problems': problems}
