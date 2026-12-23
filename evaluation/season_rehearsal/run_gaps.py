"""How often a real match fell between two forecast runs: kicked off more than 24 hours after the last run before it.
The lists only take matches within 24 hours of a run, so such a match never had a chance to be picked. Reads run times
and kickoffs only (no price, probability or result)."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

SNAPSHOTS = Path('football_output_v2/performance/snapshots')
csv.field_size_limit(10 ** 9)


def utc(text):
    return datetime.fromisoformat(str(text).replace('Z', '+00:00'))


def read(root=SNAPSHOTS):
    """(run times, {(league, home, away): [(run time, kickoff), ...]}) of every archived run."""
    runs, seen = [], {}
    for folder in sorted(Path(root).iterdir()):
        meta = folder / 'metadata.json'
        if not meta.exists():
            continue
        data = json.loads(meta.read_text(encoding='utf-8'))
        when = data.get('generated_at_utc') or data.get('captured_at_utc')
        table = folder / 'predictions.csv'
        if not when or not table.exists():
            continue
        runs.append(utc(when))
        with table.open(encoding='utf-8-sig', newline='') as handle:
            for row in csv.DictReader(handle):
                if row.get('kickoff_utc'):
                    seen.setdefault((row['league'], row['home_team'], row['away_team']), []).append(
                        (utc(when), utc(row['kickoff_utc'])))
    return sorted(runs), seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--since', default='2026-11-24')
    parser.add_argument('--starts', type=Path, help='instead of the archived runs: a text file with one run start (UTC) a '
                        'line, such as the scheduled runs alone; each forecast is dated 45 minutes after its start')
    args = parser.parse_args()
    runs, seen = read()
    last = runs[-1]
    if args.starts:
        runs = sorted(utc(line) + timedelta(minutes=45) for line in args.starts.read_text().split())
    since = datetime.fromisoformat(args.since).replace(tzinfo=timezone.utc)
    missed, total = Counter(), 0
    for entries in seen.values():
        kick = max(entries)[1]
        before = [run for run in runs if run < kick]
        if since <= kick <= last and before:
            total += 1
            if kick - before[-1] > timedelta(hours=24):
                missed[f'{kick:%a %d %b}, last run {before[-1]:%a %d %b %H:%M} UTC'] += 1
    print(f'{len(runs)} runs; {total} matches forecast at least once since {args.since}; '
          f'{sum(missed.values())} had no run in the 24 hours before kickoff')
    for name, count in missed.items():
        print(f'  {name}: {count}')


if __name__ == '__main__':
    main()
