"""Phase 10 step 5: the thresholds of the master Heads-up's FotMob facts, from feature distributions only.

Every threshold is a percentile of a feature's own distribution over the development period's domestic matches
(eight leagues, kickoff 1 Aug 2023 to 30 Jun 2025, the FotMob store's first season to the development end), each
match's features taken at the start of its match day exactly as step 4 and step 6 take them. No result, price or
graded pick is read: the thresholds are fixed here, before step 6 reads any outcome (docs/plan.md, Phase 10 step 5).

Side facts (both sides of every match pooled): the 10th and 90th percentiles; a weakened XI uses the 10th only.
Match facts: the squad value gap uses the 90th percentile of |log XI value ratio|, the referee the 10th and 90th of
his shrunk home-win share minus the competition's. Weather (context only, no direction): the 2.5th and 97.5th
percentiles of temperature, the 97.5th of wind speed and precipitation, any snow, from the stored weather blocks
(conditions at the match; plan step 2) of the eight leagues' matches before 16 Jan 2026 (the development period has
none).

Writes evaluation/fotmob_phase10/heads_up/thresholds.json; master_heads_up_config.json's `fotmob_facts` carries the
same values (tests/test_master_heads_up_fotmob.py checks they agree).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import evaluation_harness as eh  # noqa: E402
import fotmob_features as ff  # noqa: E402
import research_xg as rx  # noqa: E402

OUT = REPO / 'evaluation' / 'fotmob_phase10' / 'heads_up'
START, STOP = pd.Timestamp('2023-08-01', tz='UTC'), pd.Timestamp('2025-07-01', tz='UTC')
RUN_END = pd.Timestamp('2026-01-16')  # step 4's run end (the first holdout day): nothing later is in the store
WEATHER_STOP = pd.Timestamp('2026-01-16', tz='UTC')  # the store has no weather block before 2025/26, so weather reads
# every stored block before the run end (context only, never tested in step 6: conditions at the match, plan step 2)
FAMILIES = ('squad', 'rest', 'team', 'dominance', 'context')
SIDE_FEATURES = ('xi_value_vs_usual', 'travel_km', 'xpts_minus_points', 'late_swing', 'dominance')
DIGITS = 4


def _value(entry):
    return entry.get('value') if isinstance(entry, dict) else None


def side_features(team: dict) -> dict:
    """The side values the Heads-up facts read from one FotmobFeaturesV2.team result (None when stale)."""
    if team.get('stale'):
        return {}
    return {'xi_value_vs_usual': _value((team.get('squad') or {}).get('xi_value_vs_usual')),
            'travel_km': (team.get('rest') or {}).get('travel_km'),
            'european_away': (team.get('rest') or {}).get('european_away_within_days'),
            'xpts_minus_points': _value((team.get('dominance') or {}).get('xpts_minus_points')),
            'late_swing': _value((team.get('team') or {}).get('late_swing')),
            'dominance': _value((team.get('dominance') or {}).get('dominance'))}


def referee_lean(match_block: dict):
    entry = (((match_block or {}).get('context') or {}).get('referee') or {}).get('home_win_share') or {}
    value, prior = entry.get('value'), entry.get('competition_rate')
    return None if value is None or prior is None else value - prior


def builder():
    cfg = {**json.loads(eh.CONFIG.read_text(encoding='utf-8')), 'end_exclusive': RUN_END.date().isoformat()}
    base = eh.fotmob_feature_builder(cfg, REPO / '.football_cache', RUN_END, False)
    e = cfg['european']
    locked = lambda m: not (m.league_key in e['holdout_competitions']  # noqa: E731
                            and pd.Timestamp(e['holdout_start']).date() <= m.kickoff.date()
                            < pd.Timestamp(e['holdout_end_exclusive']).date())
    store = rx.feature_store(base.store, locked)
    return ff.FotmobFeaturesV2(ff.FotmobFeatures(store, base._histories, base.config, [], base.aliases))


def weather_rows(export_dir: Path):
    rows = []
    for league in rx.LEAGUES:
        for path in sorted((export_dir / league).glob('*.jsonl')):
            for line in path.read_text(encoding='utf-8').splitlines():
                data = json.loads(line)
                kickoff = pd.Timestamp(data['kickoff_utc'])
                if kickoff < WEATHER_STOP and isinstance(data.get('weather'), dict):
                    rows.append(data['weather'])
    return rows


def pct(values, q):
    present = [float(v) for v in values if v is not None]
    return round(float(np.percentile(present, q)), DIGITS) if present else None


def run(limit: int | None = None) -> dict:
    v2 = builder()
    matches = [m for m in v2.store.matches if m.league_key in rx.LEAGUES and START <= m.kickoff < STOP]
    matches.sort(key=lambda m: (m.kickoff, m.match_id))
    if limit:
        matches = matches[:limit]
    sides = {name: [] for name in SIDE_FEATURES}
    trips, gaps, leans, fresh = [], [], [], 0
    for m in matches:
        out = v2.match(m.home_team, m.away_team, m.league_key, rx.cutoff(m.kickoff.date()),
                       referee=v2.referee_of(m.match_id), families=FAMILIES)
        values = [side_features(out[s]) for s in ('home', 'away')]
        if all(values):
            fresh += 1
        for v in values:
            for name in SIDE_FEATURES:
                sides[name].append(v.get(name))
            trips.append(v.get('european_away'))
        ratio = _value(out['match'].get('squad_log_value_ratio'))
        gaps.append(None if ratio is None else abs(ratio))
        leans.append(referee_lean(out['match']))
    weather = weather_rows(REPO / '.football_cache' / 'fotmob')
    count = lambda xs: sum(x is not None for x in xs)  # noqa: E731
    thresholds = {
        'xi_value': {'weakened_at_most': pct(sides['xi_value_vs_usual'], 10)},
        'squad_gap': {'abs_log_ratio_at_least': pct(gaps, 90)},
        'travel': {'km_at_least': pct(sides['travel_km'], 90)},
        'xg_form': {'low_at_most': pct(sides['xpts_minus_points'], 10),
                    'high_at_least': pct(sides['xpts_minus_points'], 90)},
        'second_half': {'low_at_most': pct(sides['late_swing'], 10), 'high_at_least': pct(sides['late_swing'], 90)},
        'dominance': {'low_at_most': pct(sides['dominance'], 10), 'high_at_least': pct(sides['dominance'], 90)},
        'referee': {'low_at_most': pct(leans, 10), 'high_at_least': pct(leans, 90)},
        'weather': {'temperature_at_most': pct([w.get('temperature') for w in weather], 2.5),
                    'temperature_at_least': pct([w.get('temperature') for w in weather], 97.5),
                    'wind_speed_at_least': pct([w.get('wind_speed') for w in weather], 97.5),
                    'precipitation_at_least': pct([w.get('precipitation') for w in weather], 97.5),
                    'snow_above': 0.0},
    }
    counts = {'matches': len(matches), 'both_sides_fresh': fresh,
              **{f'side_{name}': count(sides[name]) for name in SIDE_FEATURES},
              'side_european_away_true': sum(bool(t) for t in trips), 'abs_log_ratio': count(gaps),
              'referee_lean': count(leans), 'weather_blocks': len(weather)}
    def share(values, test):
        present = [float(x) for x in values if x is not None]
        return round(sum(test(x) for x in present) / len(present), DIGITS) if present else None
    fires = {}
    for fact, values in (('xg_form', sides['xpts_minus_points']), ('second_half', sides['late_swing']),
                         ('dominance', sides['dominance']), ('referee', leans)):
        low, high = thresholds[fact]['low_at_most'], thresholds[fact]['high_at_least']
        fires[fact] = {'low': share(values, lambda x: x <= low), 'high': share(values, lambda x: x >= high)}
    fires['xi_value'] = {'low': share(sides['xi_value_vs_usual'],
                                      lambda x: x <= thresholds['xi_value']['weakened_at_most'])}
    fires['squad_gap'] = {'high': share(gaps, lambda x: x >= thresholds['squad_gap']['abs_log_ratio_at_least'])}
    fires['travel'] = {'high': share(sides['travel_km'], lambda x: x >= thresholds['travel']['km_at_least'])}
    return {'script': 'scripts/heads_up_fotmob_thresholds.py', 'period': [START.date().isoformat(),
                                                                        STOP.date().isoformat()],
            'weather_before': WEATHER_STOP.date().isoformat(),
            'leagues': list(rx.LEAGUES), 'cutoff': 'start of the match day (research_xg.cutoff)',
            'families': list(FAMILIES), 'features_version': v2.config['version'],
            'reads_outcomes': False, 'counts': counts, 'thresholds': thresholds,
            'share_at_or_beyond': fires}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--limit', type=int, help='first N matches only (a quick check; never written)')
    args = parser.parse_args()
    result = run(args.limit)
    text = json.dumps(result, indent=2, sort_keys=False) + '\n'
    if args.limit:
        print(text)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'thresholds.json').write_text(text, encoding='utf-8', newline='\n')
    print(text)


if __name__ == '__main__':
    main()
