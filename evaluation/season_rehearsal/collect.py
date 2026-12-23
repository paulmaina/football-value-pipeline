"""Join what every scenario showed (<runs>/<name>/found.json) into results.json, the report's figures.

    python evaluation/season_rehearsal/collect.py --runs <folder>/runs
"""
import argparse
import json
from pathlib import Path

from scenarios import NAMES

HERE = Path(__file__).resolve().parent
LEFT_OUT = ('summary', 'last', 'seconds')  # run-page text and timings: long, and different on every computer


def short(value):
    if isinstance(value, dict):
        if {'home_team', 'away_team', 'market'} <= value.keys():
            return f"{str(value.get('kickoff_utc'))[:16]} {value['home_team']} v {value['away_team']} | {value['market']}" + \
                (f" | {value['result_status']} {value['final_score']} ({value['unit_profit']})" if 'result_status' in value else '')
        return {k: short(v) for k, v in value.items() if k not in LEFT_OUT}
    return [short(v) for v in value] if isinstance(value, list) else value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=Path, required=True)
    args = parser.parse_args()
    found = {name: short(json.loads((args.runs / name / 'found.json').read_text(encoding='utf-8')))
             for name in NAMES if (args.runs / name / 'found.json').exists()}
    out = HERE / 'results.json'
    out.write_text(json.dumps(found, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(found)} of {len(NAMES)} scenarios, {out.stat().st_size:,} bytes; missing: '
          f'{[n for n in NAMES if n not in found]}')


if __name__ == '__main__':
    main()
