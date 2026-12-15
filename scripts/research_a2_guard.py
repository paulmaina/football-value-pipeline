"""The guard on releasing A2 as the domestic research model (Paul, 15 Dec 2026; docs/plan.md, Decisions).

A2 against C6S2 on VALIDATION only (1 Jul 2025 - 15 Jan 2026), on release-gate-v2.1's no-loss events and picks (one
pick a match: the bettable AH event with the highest no-loss probability, odds in (1.20, 2.00]). No holdout is read:
the input is PR #325's locked build (scripts/research_calibration_fix.py --stage build), which never holds one.

Stop rule, fixed before the nine-league figures were computed, judged on every domestic league pooled (the scope of
the release; the eight leagues of PR #333 are judged too, and either failing stops the release):
  - A2's calibration slope outside 0.90-1.10, or
  - A2's picks overconfident by more than 3 points (delivered minus predicted no-loss below -0.03).
Statistically clear bands, C6S2 beside A2 and the Championship alone are reported and do not stop it.

    python scripts/research_a2_guard.py --cache BUILD.pkl --output evaluation/research_a2_release
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / 'scripts'):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import evaluation_harness as eh  # noqa: E402
import release_gate as rg  # noqa: E402
import research_calibration_fix as rcf  # noqa: E402
import research_no_loss_calibration as nlc  # noqa: E402

PHASE = 'validation'
SLOPE = (0.90, 1.10)
MAX_OVERCONFIDENCE = 0.03
SCOPES = ('nine_leagues', 'eight_leagues', 'championship')
JUDGED = ('nine_leagues', 'eight_leagues')


def models() -> dict:
    """{name: (margin distribution of an input, {group: {family: (a, b)}})} for C6S2 and A2, frozen."""
    params = eh.no_loss_parameters()
    live, a2 = params['c6s2']['C6S2'], params['a2']
    w = float(live['w'])
    groups = ('blend', 'c6_fallback')
    return {
        'C6S2': (lambda inp, league: rcf.lever_distribution(inp, w, 'none', 1.0),
                 {g: {f: (live['groups'][g][f]['a'], live['groups'][g][f]['b']) for f in eh.NO_LOSS_AH_FAMILIES}
                  for g in groups}),
        'A2': (lambda inp, league: rcf.lever_distribution(inp, w, 'S', float(a2['scales']['leagues'][league]['k'])),
               {g: {f: (a2['steps'][f'{g}|{f}']['a'], a2['steps'][f'{g}|{f}']['b']) for f in eh.NO_LOSS_AH_FAMILIES}
                for g in groups})}


def event_set(fixtures: list, inputs: dict, cfg: dict) -> tuple:
    """({model: EventSet}, result margins): the gate's events on `fixtures` (evaluation_harness.release_gate_inputs)."""
    gate = rg.gate(rg.gates(cfg)['current'], cfg)
    rule = eh.gate_bet_rule(cfg, gate)
    named = models()
    match, sign, line, price, kept = [], [], [], [], []
    p = {name: [] for name in named}
    for f in sorted(fixtures, key=lambda x: x['fixture_key']):
        quote = {'margins': f['M'][0], 'margin_probs': f['M'][1], 'main_ah': f['ah'], 'book': f['market_book']}
        bettable = eh.cagey_bettable(quote, quote, rule)
        events = [(side, float(ln), float(pr)) for side, lines in sorted(bettable.items()) for ln, pr, _ in lines]
        if not events:
            continue
        inp = inputs[f['fixture_key']]
        group = 'blend' if inp['fresh'] else 'c6_fallback'
        dists = {name: fn(inp, f['league']) for name, (fn, _) in named.items()}
        for side, ln, pr in events:
            s, k = 1 if side == 'home' else -1, eh.no_loss_family(ln)
            match.append(len(kept)), sign.append(s), line.append(ln), price.append(pr)
            family = nlc.family('Asian Handicap ', ln)
            for name, (_, steps) in named.items():
                raw = float(dists[name][s * rcf.SUPPORT >= -k].sum())
                p[name].append(float(nlc.apply(raw, steps[group][family])))
        kept.append(f)
    names = sorted({f['week'] for f in kept})
    weeks = np.array([names.index(f['week']) for f in kept])
    params = {k: gate['calibration'][k] for k in rg.PR326}
    sets = {name: rg.EventSet(match, sign, line, price, values, len(kept), weeks, len(names), params=params)
            for name, values in p.items()}
    return sets, np.array([int(f['margin']) for f in kept])


def measure(events, margins) -> dict:
    out = events.rules(margins[None], rg.week_counts(events.n_weeks))
    detail = out['band_detail']
    clear = [{'line_band': int(b), 'band_lower': t / 10, 'matches': int(m),
              'predicted': float(detail['mean'][0, g]), 'delivered': float(detail['observed'][0, g])}
             for g, ((b, t), m) in enumerate(zip(events.g_label, events.g_matches)) if detail['clear'][0, g]]
    return {'matches': int(events.n_matches), 'events': int(len(events.p)), 'slope': float(out['slope'][0]),
            'slope_interval_width': float(rg.interval_width(out['slope_se'])[0]),
            'bands_checked': int(out['bands_checked']), 'clear_bands': clear, 'picks': int(out['picks']),
            'picks_delivered_minus_predicted': float(out['pick_gap'][0]),
            'picks_interval_95': [float(v) for v in out['pick_gap_interval'][0]]}


def verdict(a2: dict) -> dict:
    slope = SLOPE[0] <= a2['slope'] <= SLOPE[1]
    picks = a2['picks_delivered_minus_predicted'] >= -MAX_OVERCONFIDENCE
    return {'slope_inside': bool(slope), 'picks_within_3_points': bool(picks), 'passes': bool(slope and picks)}


def guard(build: dict, cfg: dict) -> dict:
    rows = [f for f in build['fixtures'] if f['phase'] == PHASE and f['fixture_key'] in build['inputs']]
    scopes = {'nine_leagues': rows, 'eight_leagues': [f for f in rows if f['league'] != 'Championship'],
              'championship': [f for f in rows if f['league'] == 'Championship']}
    out = {}
    for name in SCOPES:
        sets, margins = event_set(scopes[name], build['inputs'], cfg)
        out[name] = {model: measure(events, margins) for model, events in sets.items()}
        out[name]['verdict'] = verdict(out[name]['A2'])
        out[name]['judged'] = name in JUDGED
    return {'phase': PHASE, 'rule': {'slope': SLOPE, 'max_overconfidence': MAX_OVERCONFIDENCE, 'judged': JUDGED},
            'holdout_fixtures_read': sum(f['phase'] == 'holdout' for f in build['fixtures']),
            'build_commit': build['source_commit'], 'scopes': out,
            'passes': all(out[n]['verdict']['passes'] for n in JUDGED)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    with open(args.cache, 'rb') as handle:
        build = pickle.load(handle)
    result = guard(build, json.loads(eh.CONFIG.read_text(encoding='utf-8')))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'guard.json').write_text(json.dumps(result, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
