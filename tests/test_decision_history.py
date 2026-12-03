"""raw/shortlist_history as deterministic .csv.gz (cache clean-up, 3 Dec 2026): writer, readers and verification."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pandas as pd

import decision_history as dh

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
import previous_master_replay  # noqa: E402


def frame(rows=3):
    return pd.DataFrame({'league': ['EPL'] * rows, 'market': ['Home win'] * rows,
                         'offered_decimal_odds': [1.5 + i / 10 for i in range(rows)], 'note': ['a,"b"'] * rows})


def csv_bytes(data):
    buffer = io.BytesIO(); data.to_csv(buffer, index=False); return buffer.getvalue()


class DecisionHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / 'raw' / 'shortlist_history'

    def test_writer_is_deterministic_and_holds_the_csv(self):
        first = dh.write(frame(), self.folder, '20261203T053641748057Z')
        data = first.read_bytes()
        self.assertEqual(first.name, 'conservative_decisions_20261203T053641748057Z.csv.gz')
        self.assertEqual(data[:10], dh.GZIP_HEADER)  # no file name, mtime 0
        self.assertEqual(gzip.decompress(data), csv_bytes(frame()))
        again = dh.write(frame(), self.folder / 'again', '20261203T053641748057Z')
        self.assertEqual(again.read_bytes(), data)
        pd.testing.assert_frame_equal(pd.read_csv(first), frame())

    def test_files_reads_plain_and_gzip_alike_in_stamp_order(self):
        self.folder.mkdir(parents=True)
        stamps = ['20261009T071344487935Z', '20261102T000000000000Z', '20261203T053641748057Z']
        (self.folder / f'conservative_decisions_{stamps[0]}.csv').write_bytes(csv_bytes(frame(1)))
        dh.write(frame(2), self.folder, stamps[1])
        (self.folder / f'conservative_decisions_{stamps[2]}.csv').write_bytes(csv_bytes(frame(3)))
        (self.folder / 'notes.txt').write_text('ignored')
        found = dh.files(self.folder)
        self.assertEqual([dh.stamp(p) for p in found], stamps)
        self.assertEqual([len(pd.read_csv(p)) for p in found], [1, 2, 3])
        self.assertEqual([dh.logical_name(p) for p in found], [f'conservative_decisions_{s}.csv' for s in stamps])
        # Both forms of one run: the same rows use the .csv.gz; different rows are refused.
        dh.write(frame(3), self.folder, stamps[2])
        self.assertTrue(dh.files(self.folder)[-1].name.endswith('.csv.gz'))
        dh.write(frame(4), self.folder, stamps[2])
        with self.assertRaises(ValueError):
            dh.files(self.folder)
        self.assertEqual(dh.files(self.folder / 'missing'), [])

    def test_replay_finds_a_runs_decisions_in_either_form(self):
        self.folder.mkdir(parents=True)
        dh.write(frame(), self.folder, '20261125T060500000000Z')
        summary = {'generated_at_utc': '2026-11-25T06:00:00+00:00'}
        path = previous_master_replay.recorded_decisions(summary, self.folder)
        self.assertEqual(path.name, 'conservative_decisions_20261125T060500000000Z.csv.gz')
        self.assertIsNone(previous_master_replay.recorded_decisions({'generated_at_utc': '2026-11-25T07:00:00+00:00'},
                                                                     self.folder))

    def test_verify_checks_recorded_plain_hashes_by_content_and_gzip_hashes_by_bytes(self):
        root = Path(self.temp.name)
        plain = csv_bytes(frame())
        old = dh.write(frame(), self.folder, '20261101T000000000000Z')  # converted: the manifest names the .csv
        new = dh.write(frame(2), self.folder, '20261204T000000000000Z')  # written as .csv.gz by its run
        snapshot = root / 'performance' / 'snapshots' / 'abc'; snapshot.mkdir(parents=True)
        bundle = root / 'raw' / 'prediction_runs' / ('0' * 64); bundle.mkdir(parents=True)
        manifest = {'sha256': {'predictions.csv': 'x',
                               'shortlist_history/conservative_decisions_20261101T000000000000Z.csv':
                                   hashlib.sha256(plain).hexdigest()}}
        (snapshot / 'run_manifest.json').write_text(json.dumps(manifest))
        (bundle / 'run_manifest.json').write_text(json.dumps({'sha256': {
            f'shortlist_history/{new.name}': hashlib.sha256(new.read_bytes()).hexdigest(),
            'shortlist_history/conservative_decisions_20261203T000000000000Z.csv': 'only in its bundle'}}))
        result = dh.verify(root)
        self.assertEqual((result['files'], result['compressed'], result['manifest_entries_checked'],
                          result['files_without_a_recorded_hash'], result['problems']), (2, 2, 2, 0, []))
        old.write_bytes(dh.gzip_bytes(plain.replace(b'Home', b'Away')))
        problems = dh.verify(root)['problems']
        self.assertEqual([p['name'] for p in problems],
                         ['shortlist_history/conservative_decisions_20261101T000000000000Z.csv'])

    def test_committed_history_is_compressed_and_matches_every_recorded_hash(self):
        root = REPO / 'football_output_v2'
        result = dh.verify(root)
        self.assertEqual(result['problems'], [])
        self.assertEqual(result['compressed'], result['files'])  # no plain file has come back
        self.assertGreaterEqual(result['manifest_entries_checked'], 82)
        record = json.loads((REPO / 'evaluation/cache_audit/shortlist_history_compression.json').read_text())
        self.assertEqual((record['files'], record['left_plain']), (140, []))
        kept = {p.name: p for p in dh.files(root / 'raw' / dh.FOLDER)}
        for row in record['rows']:  # every converted file still holds the content it was converted with
            self.assertEqual(hashlib.sha256(dh.read_bytes(kept[row['file']])).hexdigest(), row['content_sha256'])

    def test_gzip_files_are_never_normalised_by_git(self):
        out = subprocess.run(['git', '-C', str(REPO), 'check-attr', 'text', '--',
                              'football_output_v2/raw/shortlist_history/conservative_decisions_1.csv.gz'],
                             capture_output=True, text=True, check=True).stdout
        self.assertTrue(out.strip().endswith(': text: unset'), out)


if __name__ == '__main__':
    unittest.main()
