"""Health alerts that fail the forward review after it publishes (Paul, 20 Dec 2026; docs/plan.md Decisions, "Health
alerts by email"): line-history coverage under 80%, and the backup odds feed (The Odds API) under one forecast run of
credits or used in the last 24 hours. BACKUP ODDS CREDITS LOW under two runs is a report line only.

Fixtures only: no test reads the latest live run."""
from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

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

    def test_low_is_a_report_line_until_one_run_is_left(self):
        got = self.backup({'recorded_at_utc': '2026-12-20T10:00:00Z', 'remaining_total': 457},
                          {'recorded_at_utc': '2026-12-20T11:00:00Z', 'remaining_total': None})
        self.assertEqual((got['status'], got['remaining_credits'], got['alert']), (ph.BACKUP_LOW, 457, False))
        got = self.backup({'recorded_at_utc': '2026-12-20T10:00:00Z', 'remaining_total': 250})
        self.assertTrue(got['alert'])

    def test_credits_spent_in_the_last_day_mean_both_free_feeds_failed(self):
        got = self.backup({'recorded_at_utc': '2026-12-19T10:00:00Z', 'remaining_total': 900, 'credits_spent': 41},
                          {'recorded_at_utc': '2026-12-20T12:00:00Z', 'remaining_total': 880, 'credits_spent': 20})
        self.assertEqual((got['status'], got['spent_last_24h'], got['alert']), (ph.BACKUP_USED, 20, True))
        self.assertIn('both free Pinnacle feeds failed', got['message'])

    def test_no_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            got = ph.odds_backup(Path(tmp)/'football_output_v2', CLOCK)
        self.assertEqual((got['remaining_credits'], got['alert']), (None, False))
        self.assertIn('unknown', got['message'])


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
