"""Convert raw/shortlist_history's plain decision files to deterministic .csv.gz (cache clean-up, 3 Dec 2026).

Offline; no network. Each plain ``conservative_decisions_<stamp>.csv`` that git tracks becomes
``conservative_decisions_<stamp>.csv.gz`` (decision_history.gzip_bytes: fixed header, mtime 0), and the plain file
is removed. The content compressed is the CSV the run wrote:

- where a run manifest (a snapshot's or bundle's run_manifest.json) records the file's SHA-256, the bytes with that
  hash. That is the committed blob, or, for runs made on Windows, the blob with CRLF line ends: the run wrote CRLF
  and hashed it, and git normalised only the committed copy to LF. Either way the decompressed content matches the
  recorded hash, so every recorded hash stays as written;
- otherwise (runs before run bundles) the committed blob.

A file is left plain, and listed, when its manifests disagree or neither form matches the recorded hash. Every
converted file is checked before the plain one goes: gzip round trip, and the same pandas frame as the committed
blob. The record goes to evaluation/cache_audit/shortlist_history_compression.json.

    python scripts/compress_shortlist_history.py            # convert (run once, from a clean checkout)
    python scripts/compress_shortlist_history.py --check    # verify every recorded hash against the kept files
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import decision_history as dh  # noqa: E402

ROOT = REPO / 'football_output_v2'
HISTORY = ROOT / 'raw' / dh.FOLDER
RECORD = REPO / 'evaluation' / 'cache_audit' / 'shortlist_history_compression.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob(path: Path) -> bytes:
    relative = path.relative_to(REPO).as_posix()
    return subprocess.run(['git', '-C', str(REPO), 'cat-file', 'blob', f'HEAD:{relative}'],
                          capture_output=True, check=True).stdout


def frame(data: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(data), low_memory=False)


def convert() -> dict:
    tracked = subprocess.run(['git', '-C', str(REPO), 'ls-files', '--', HISTORY.relative_to(REPO).as_posix()],
                             capture_output=True, text=True, check=True).stdout.split()
    recorded: dict[str, set[str]] = {}
    for _, name, digest in dh.manifest_entries(ROOT):
        recorded.setdefault(dh.logical_name(name), set()).add(digest)
    rows, kept_plain = [], []
    for relative in sorted(tracked):
        path = REPO / relative
        if not path.name.endswith(dh.PLAIN) or dh.logical_name(path) is None:
            continue
        committed = blob(path)
        crlf = committed.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        hashes = recorded.get(path.name, set())
        if len(hashes) > 1:
            kept_plain.append({'file': path.name, 'reason': 'manifests record different hashes'})
            continue
        if not hashes or sha(committed) in hashes:
            content, source = committed, 'committed blob'
        elif sha(crlf) in hashes:
            content, source = crlf, 'recorded run bytes (CRLF; the committed copy was normalised to LF)'
        else:
            kept_plain.append({'file': path.name, 'reason': 'neither the blob nor its CRLF form has the recorded hash'})
            continue
        compressed = dh.gzip_bytes(content)
        target = path.with_name(path.name + '.gz')
        if gzip.decompress(compressed) != content:
            raise SystemExit(f'{path.name}: gzip round trip failed')
        target.write_bytes(compressed)
        if dh.read_bytes(target) != content:
            raise SystemExit(f'{target.name}: written file does not decompress to the content')
        # The readers' path: pandas on the .csv.gz gives the frame of the committed plain file.
        pd.testing.assert_frame_equal(pd.read_csv(target, low_memory=False), frame(committed), check_exact=True)
        path.unlink()
        rows.append({'file': target.name, 'plain_bytes': len(committed), 'compressed_bytes': len(compressed),
                     'committed_sha256': sha(committed), 'content_sha256': sha(content), 'content': source,
                     'recorded_in_a_manifest': bool(hashes)})
    record = {'converted_on': '2026-12-03', 'files': len(rows),
              'plain_bytes': sum(r['plain_bytes'] for r in rows),
              'compressed_bytes': sum(r['compressed_bytes'] for r in rows),
              'recorded_in_a_manifest': sum(r['recorded_in_a_manifest'] for r in rows),
              'content_from_recorded_crlf_bytes': sum(r['content'].startswith('recorded') for r in rows),
              'left_plain': kept_plain, 'rows': rows}
    RECORD.write_text(json.dumps(record, indent=1) + '\n', encoding='utf-8', newline='\n')
    return record


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='verify only; change nothing')
    args = parser.parse_args(argv)
    if args.check:
        result = dh.verify(ROOT)
        print(json.dumps(result, indent=1))
        return 1 if result['problems'] else 0
    record = convert()
    print(json.dumps({k: v for k, v in record.items() if k != 'rows'}, indent=1))
    result = dh.verify(ROOT)
    print(json.dumps(result, indent=1))
    return 1 if result['problems'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
