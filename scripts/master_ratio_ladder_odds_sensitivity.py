"""Odds check of the ladder backtest (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 2b): each setup's average odds
and line mix for today's master and the ratio master. No outcome is read or printed.

Setups: the ladder (`full`: cagey-events-v1's 25 lines at its flat margin; `live`: the main line +/-1 goal at live
Pinnacle's margins by distance) by the selection pool (`gameweek` or kickoff `day`). Method (a), chosen by Paul, is
live / day.

    python scripts/master_ratio_ladder_odds_sensitivity.py --fixtures FIXTURES.pkl [--output FILE.json]
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / 'scripts'))

import master_ratio_backtest as mrb  # noqa: E402
import master_ratio_ladder_backtest as lb  # noqa: E402

SETUPS = (('full', 'gameweek'), ('live', 'gameweek'), ('full', 'day'), ('live', 'day'))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--fixtures', type=Path, required=True)
    parser.add_argument('--output', type=Path, help="JSON of every setup's odds stage")
    args = parser.parse_args(argv)
    cfg = json.loads((ROOT / 'evaluation_harness_config.json').read_text(encoding='utf-8'))
    fixtures = pickle.loads(args.fixtures.read_bytes())
    out = {}
    for ladder, pool in SETUPS:
        lb.METHOD.update(ladder=ladder, pool=pool)
        stage = lb.odds_stage(lb.select_lists(lb.ladder_frame(fixtures, lb.events_rule(cfg)), mrb.rule()))
        out[f'{ladder}/{pool}'] = stage
        print(ladder, pool, {n: (round(stage['all'][n]['mean_odds'], 3), round(stage['all'][n]['median_odds'], 3))
                             for n in mrb.LISTS}, flush=True)
    if args.output:
        args.output.write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
