"""Health alerts that fail the forward review after it publishes (Paul, 20 Dec 2026; docs/plan.md Decisions, "Health
alerts by email"): line-history coverage under 80%, and the backup odds feed (The Odds API) under one forecast run of
credits or used since the last review that could send an email (tests/test_review_look_back.py). A lost-pick alarm's email has its own step (tests/test_lost_pick_email.py).

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import yaml

import pipeline_health as ph

REPO = Path(__file__).resolve().parents[1]
CLOCK = datetime(2026, 12, 20, 19, tzinfo=timezone.utc)


def usage(root: Path, *records):
    folder = root/'odds_api_usage'
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'usage_log.jsonl').write_text('\n'.join(json.dumps(r) for r in records) + '\ntorn{', encoding='utf-8')


class OddsBackupTest(unittest.TestCase):
    def backup(self, *records):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'football_output_v2'
            usage(root, *records)
            return ph.odds_backup(root, CLOCK)

    def test_plenty_left_and_unused(self):
        got = self.backup({'recorded_at_utc': '2026-12-20T10:00:00Z', 'remaining_total': 900, 'credits_spent': 0})
        self.assertEqual((got['status'], got['low'], got['alert']), ('OK', False, False))

    def test_the_credits_are_a_plain_figure_until_less_than_one_run_is_left(self):
        """No banner for low credits alone since 22 Dec 2026: nothing to do while both free feeds work."""
        for left, status, alert in ((457, 'OK', False), (300, 'OK', False), (299, ph.BACKUP_LOW, True)):
            with self.subTest(left):
                got = self.backup({'recorded_at_utc': '2026-12-20T10:00:00Z', 'remaining_total': left},
                                  {'recorded_at_utc': '2026-12-20T11:00:00Z', 'remaining_total': None})
                self.assertEqual((got['status'], got['remaining_credits'], got['low'], got['alert']),
                                 (status, left, alert, alert))
                self.assertIn(f'{left} Odds API credits left', got['message'])

    def test_credits_spent_mean_both_free_feeds_failed(self):
        got = self.backup({'recorded_at_utc': '2026-12-18T10:00:00Z', 'remaining_total': 900, 'credits_spent': 41},
                          {'recorded_at_utc': '2026-12-20T12:00:00Z', 'remaining_total': 880, 'credits_spent': 20})
        self.assertEqual((got['status'], got['spent'], got['alert']), (ph.BACKUP_USED, 20, True))
        self.assertIn('both free Pinnacle feeds failed', got['message'])

    def test_no_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            got = ph.odds_backup(Path(tmp)/'football_output_v2', CLOCK)
        self.assertEqual((got['remaining_credits'], got['alert']), (None, False))
        self.assertIn('unknown', got['message'])


class PublishedFilesTest(unittest.TestCase):
    """Sizes are read from the folders; the limits are lowered so the test writes bytes, not megabytes."""

    def files(self, sizes, history=None):
        with tempfile.TemporaryDirectory() as tmp, patch.object(ph, 'FILE_WARN_BYTES', 75), \
                patch.object(ph, 'FILE_LIMIT_BYTES', 100):
            for name, size in sizes.items():
                path = Path(tmp)/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'x' * size)
            return ph.published_files(Path(tmp)/'football_output_v2', CLOCK, history)

    def test_a_file_over_the_warning_size_is_an_alert_wherever_it_is_published(self):
        for name in ('football_output_v2/performance/big.csv', 'football_output_v2/performance/snapshots/a/big.csv',
                     'fotmob_collector/data/big.json'):
            with self.subTest(name):
                got = self.files({name: 76, 'football_output_v2/performance/small.csv': 75})
                self.assertEqual((got['status'], got['large'], got['alert']), (ph.FILE_TOO_LARGE, [name], True))
                self.assertEqual(ph.alerts({'published_files': got}), [f"{ph.FILE_TOO_LARGE}: {got['message']}"])
                self.assertIn(f'**{ph.FILE_TOO_LARGE}**', '\n'.join(ph.published_files_lines(got)))
        got = self.files({'football_output_v2/performance/small.csv': 75})
        self.assertEqual((got['status'], got['alert'], ph.alerts({'published_files': got})), ('OK', False, []))

    def test_the_five_fastest_growing_files_against_the_sizes_of_a_week_ago(self):
        folder = 'football_output_v2/performance/'
        week_ago = {f'{folder}{n}.csv': 10 for n in 'abcdefg'}
        history = {'days': {'2026-12-01': {'published_files': {'sizes': {f'{folder}a.csv': 1}}},
                            '2026-12-13': {'published_files': {'sizes': week_ago}},
                            '2026-12-19': {'published_files': {'sizes': {n: 30 for n in week_ago}}},
                            '2026-12-20': {'published_files': {'sizes': {n: 39 for n in week_ago}}}}}
        now = {f'{folder}{n}.csv': size for n, size in zip('abcdefg', (24, 40, 10, 12, 13, 14, 15))}
        got = self.files({**now, f'{folder}new.csv': 50, f'{folder}snapshots/x/a.csv': 60}, history)
        self.assertEqual(got['growth_days'], 7)
        self.assertEqual([(Path(f['file']).stem, f['grown_bytes']) for f in got['fastest_growing']],
                         [('b', 30), ('a', 14), ('g', 5), ('f', 4), ('e', 3)])
        self.assertEqual(got['fastest_growing'][0]['days_to_limit'], 14)  # 60 left at 30 a week
        self.assertIn('| +0.0 | 14 |', '\n'.join(ph.published_files_lines(got)))
        first = self.files(now, {'days': {'2026-12-13': {}}})
        self.assertIn('once a second day', '\n'.join(ph.published_files_lines(first)))


class AlertsTest(unittest.TestCase):
    def test_alerts_and_command(self):
        data = {'line_history_coverage': {'low': True, 'status': 'LINE HISTORY COVERAGE LOW', 'message': '31 of 61.'},
                'odds_backup': {'alert': True, 'status': ph.BACKUP_USED, 'message': '20 spent.'}}
        self.assertEqual(ph.alerts(data), ['LINE HISTORY COVERAGE LOW: 31 of 61.', f'{ph.BACKUP_USED}: 20 spent.'])
        self.assertEqual(ph.alerts({'line_history_coverage': {'low': False}, 'odds_backup': {'alert': False}}), [])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'health.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(ph.main(['alerts', '--health', str(path)]), 1)
            self.assertIn('::error title=Pipeline health alert::LINE HISTORY COVERAGE LOW', out.getvalue())
            path.write_text('{}', encoding='utf-8')
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ph.main(['alerts', '--health', str(path)]), 0)

    def test_review_fails_on_an_alert_only_after_publishing(self):
        flow = yaml.load((REPO/'.github/workflows/forward-performance.yml').read_text(encoding='utf-8'),
                         Loader=yaml.BaseLoader)
        names = [s.get('name') for s in flow['jobs']['evaluate']['steps']]
        publish = names.index('Regenerate, validate and publish from latest main')
        alert = names.index('Fail the run on a pipeline health alert')
        self.assertEqual(alert, publish + 1)
        self.assertIn('pipeline_health.py alerts', flow['jobs']['evaluate']['steps'][alert]['run'])


if __name__ == '__main__':
    unittest.main()
