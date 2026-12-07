import json, pickle, sys
from pathlib import Path
ROOT = Path(sys.argv[1]); sys.path.insert(0, str(ROOT)); sys.path.insert(1, str(ROOT / 'scripts'))
import pandas as pd
import master_ratio_ladder_backtest as lb, master_ratio_backtest as mrb
cfg = json.loads((ROOT / 'evaluation_harness_config.json').read_text(encoding='utf-8'))
fixtures = pickle.loads(Path(sys.argv[2]).read_bytes())
if len(sys.argv) > 3:
    lb.SENSITIVITY.update(json.loads(Path(sys.argv[3]).read_text()))
for f in fixtures:
    f['week'] = str(pd.Timestamp(f['date']).date())  # one selection per kickoff day (a live run's window), odds only
table = mrb.offline_select(lb.ladder_frame(fixtures, lb.events_rule(cfg)), mrb.rule())
stage = lb.odds_stage(table)
for p, e in stage.items():
    for n in mrb.LISTS:
        s = e[n]
        print(p, n, s['picks'], round(s['mean_odds'], 3), round(s['median_odds'], 3), s['by_odds_band'])
print({n: stage['all'][n]['line_mix'] for n in mrb.LISTS})
