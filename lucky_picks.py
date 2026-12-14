"""Lucky_Picks (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 3): display only, released directly.

Six picks drawn at random from a run's master shortlist only: 4 of its Asian handicap picks and 2 of its home win,
away win, 1X and X2 picks (master_reconciliation.ratio_group); if a group has too few, the other group fills its
places; a master with fewer than six picks gives them all. The master itself is unchanged and nothing reads Lucky_Picks
to decide anything.

The draw is seeded from the run's own identity: sha256 of the version, the run's generation clock (canonical UTC) and
the master's version, so a workbook rebuilt for the same run always shows the same six and a different run draws again.
Each pick's draw key is sha256(seed, its fixture and market) read as a number u in (0, 1); with weight w the key is
u ** (1 / w) (weighted sampling without replacement, Efraimidis-Spirakis). No random-number generator is involved,
so the draw is the same on every platform and Python.

Weights (Paul, 8 Dec 2026; docs/plan.md Phase 10 step 6 decision): runs generated from the config's weights.from_utc
are `lucky-picks-v2`: a master pick weighs 1 plus 1 for each approved Heads-up fact that favours it (xi_value and
referee, read from the pick's heads_up_for, the fact keys the Heads-up recorded for the pick), so 2 if either favours
it, 3 if both, otherwise 1. Earlier runs are `lucky-picks-v1`, equal weights, and replay exactly as they were drawn.
The seed keeps its `lucky-picks-v1` prefix for every run, so the seeding is unchanged.

Asian handicap only (Paul, 14 Dec 2026; docs/plan.md Decisions, "Asian-handicap-only pipeline"): a run whose master
is the Asian-handicap-only master (its master file's version is the config's asian_handicap_only.master_version) is
`lucky-picks-v3`: six of the master's Asian handicap picks (all of them if it has fewer), highest key first, with the
same seed and the same weights; no group places and no filling from another market. The group rules below are kept
for the earlier runs only (lucky-picks-v1 and v2), which the weekly review still grades.

Draw order (v1, v2): the group draws first (Asian handicap places, then the other group's, each by key), then any places filled
from the other group (by key). The run writes raw/lucky_picks.csv (the master's columns plus the draw columns) and
raw/lucky_picks_summary.json; both are frozen in the run bundle, and the reports check draws again from the run's
master file and requires the same six.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import pandas as pd

CONFIG = Path(__file__).with_name('lucky_picks_config.json')
VERSION = 'lucky-picks-v1'  # the equal-weights rule; also the seed's prefix for every run
FILE, SUMMARY_FILE = 'lucky_picks.csv', 'lucky_picks_summary.json'
DRAW_COLUMNS = ['lucky_draw_order', 'lucky_group', 'lucky_place', 'lucky_filled_from_other_group', 'lucky_draw_key',
                'lucky_seed', 'lucky_version']
GROUPS = ('asian_handicap', 'other')


def load_config(path: Optional[Path] = None) -> dict:
    config = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if config.get('version') != VERSION:
        raise ValueError('Unknown Lucky_Picks version')
    counts = {g: int(config['picks'][g]) for g in GROUPS}
    if any(n < 0 for n in counts.values()):
        raise ValueError('Lucky_Picks counts must not be negative')
    weights = config.get('weights') or {}
    if weights.get('facts_for'):
        import master_heads_up as hu
        unknown = sorted(set(weights['facts_for']) - set(hu.ORDER))
        if unknown:
            raise ValueError(f'Unknown Heads-up facts for Lucky_Picks weights: {unknown}')
        if float(weights['per_fact']) <= 0:
            raise ValueError('Lucky_Picks weights must be positive')
        if not weights.get('version') or weights['version'] == VERSION:
            raise ValueError('Weighted Lucky_Picks need their own version')
        canonical_clock(weights['from_utc'])  # must be a clock
    ah_only = config.get('asian_handicap_only')
    if ah_only is not None:
        if ah_only.get('version') in (VERSION, weights.get('version')) or not ah_only.get('master_version'):
            raise ValueError('The Asian-handicap-only Lucky_Picks need their own version and master version')
        if int(ah_only['picks']) < 0:
            raise ValueError('Lucky_Picks counts must not be negative')
    return config


def ah_only(master_version_: Optional[str], config: Mapping) -> bool:
    """Whether a run's draw is the Asian-handicap-only rule: its master is the Asian-handicap-only master."""
    rule = config.get('asian_handicap_only') or {}
    return master_version_ is not None and master_version_ == rule.get('master_version')


def weighted(generated_at_utc, config: Mapping) -> bool:
    """Whether a run's draw uses the approved weights: runs generated from weights.from_utc (earlier runs: equal)."""
    weights = config.get('weights') or {}
    if not weights.get('facts_for') or generated_at_utc is None:
        return False
    return pd.Timestamp(canonical_clock(generated_at_utc)) >= pd.Timestamp(canonical_clock(weights['from_utc']))


def run_version(generated_at_utc, config: Mapping, master_version_: Optional[str] = None) -> str:
    """The rule a run's draw follows: Asian handicap only for an Asian-handicap-only master, else the weighted version
    from weights.from_utc, else lucky-picks-v1."""
    if ah_only(master_version_, config):
        return config['asian_handicap_only']['version']
    return config['weights']['version'] if weighted(generated_at_utc, config) else VERSION


def canonical_clock(value) -> str:
    """The run's generation clock as one canonical UTC string (the run summary writes +00:00, snapshot metadata Z)."""
    stamp = pd.Timestamp(value)
    stamp = stamp.tz_localize('UTC') if stamp.tzinfo is None else stamp.tz_convert('UTC')
    return stamp.strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def seed(generated_at_utc, master_version: str) -> str:
    """The run's seed: sha256 of lucky-picks-v1, the canonical generation clock and the master version (the prefix
    stays lucky-picks-v1 under the weighted rule too)."""
    text = '|'.join((VERSION, canonical_clock(generated_at_utc), str(master_version)))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _identity(row: Mapping) -> str:
    kickoff = row.get('kickoff_utc')
    kickoff = canonical_clock(kickoff) if kickoff is not None and str(kickoff).strip() else ''
    return '|'.join((kickoff, *(str(row.get(k) or '') for k in ('league', 'home_team', 'away_team', 'market'))))


def facts_for(row: Mapping, config: Mapping) -> List[str]:
    """The approved Heads-up facts that favour the pick (in the config's order), from its recorded heads_up_for."""
    value = row.get('heads_up_for')
    recorded = set() if value is None or (isinstance(value, float) and value != value) else {
        part.strip() for part in str(value).split(';')}
    return [fact for fact in (config.get('weights') or {}).get('facts_for') or [] if fact in recorded]


def weight(row: Mapping, config: Mapping) -> float:
    """A weighted run's pick weight: 1 plus per_fact for each approved fact that favours it (2 for one, 3 for both)."""
    weights = config.get('weights') or {}
    return 1.0 + float(weights.get('per_fact') or 0) * len(facts_for(row, config))


def draw_key(run_seed: str, row: Mapping, w: float = 1.0) -> float:
    digest = hashlib.sha256(f'{run_seed}|{_identity(row)}'.encode('utf-8')).hexdigest()
    u = (int(digest[:15], 16) + 0.5) / 16 ** 15  # in (0, 1)
    return u ** (1.0 / w)


def master_picks(master: Optional[pd.DataFrame]) -> List[dict]:
    """The master's ranked picks (SHORTLISTED rows of a new-schema master file), in rank order."""
    if master is None or master.empty or 'new_master_decision' not in master.columns:
        return []
    picks = master.loc[master.new_master_decision.eq('SHORTLISTED')].copy()
    picks['_rank'] = pd.to_numeric(picks.new_master_rank, errors='coerce')
    picks = picks.sort_values('_rank', kind='stable').drop(columns='_rank')
    return picks.astype(object).where(picks.notna(), None).to_dict('records')


def master_version(master: Optional[pd.DataFrame]) -> Optional[str]:
    if master is None or 'new_master_version' not in getattr(master, 'columns', []):
        return None
    versions = master.new_master_version.dropna().astype(str).unique()
    return versions[0] if len(versions) == 1 else None


def draw(master: Optional[pd.DataFrame], generated_at_utc, config: Optional[Mapping] = None,
         version: Optional[str] = None) -> pd.DataFrame:
    """The run's Lucky_Picks: the drawn master rows (every master column) with DRAW_COLUMNS, in draw order."""
    import master_reconciliation as mr
    config = config or load_config()
    picks = master_picks(master)
    columns = [*(list(master.columns) if master is not None else []), *DRAW_COLUMNS]
    version = version or master_version(master)
    if not picks or generated_at_utc is None or version is None:
        return pd.DataFrame(columns=columns)
    run_seed = seed(generated_at_utc, version)
    rule = run_version(generated_at_utc, config, version)
    weigh = weighted(generated_at_utc, config)
    if ah_only(version, config):  # lucky-picks-v3: six of the master's Asian handicap picks, nothing else
        keyed = sorted(((-draw_key(run_seed, row, weight(row, config) if weigh else 1.0), _identity(row), row)
                        for row in picks if mr.asian_handicap(row)), key=lambda item: (item[0], item[1]))
        out = [{**row, 'lucky_draw_order': order, 'lucky_group': GROUPS[0], 'lucky_place': GROUPS[0],
                'lucky_filled_from_other_group': False, 'lucky_draw_key': -key, 'lucky_seed': run_seed,
                'lucky_version': rule}
               for order, (key, _, row) in enumerate(keyed[:int(config['asian_handicap_only']['picks'])], start=1)]
        return pd.DataFrame(out, columns=columns)
    counts = {g: int(config['picks'][g]) for g in GROUPS}
    by_group: Dict[str, List[tuple]] = {g: [] for g in GROUPS}
    for row in picks:
        group = mr.ratio_group(row)
        if group is None:
            continue  # never happens live: the master's markets are all in one of the two groups
        by_group[group].append((-draw_key(run_seed, row, weight(row, config) if weigh else 1.0), _identity(row), row))
    for group in GROUPS:
        by_group[group].sort(key=lambda item: (item[0], item[1]))
    chosen = []
    for group in GROUPS:
        for key, _, row in by_group[group][:counts[group]]:
            chosen.append((row, group, group, False, -key))
    for group in GROUPS:  # places a short group leaves, filled from the other group's remaining picks
        other = GROUPS[1 - GROUPS.index(group)]
        short = counts[group] - min(counts[group], len(by_group[group]))
        for key, _, row in by_group[other][counts[other]:counts[other] + short]:
            chosen.append((row, other, group, True, -key))
    out = []
    for order, (row, group, place, filled, key) in enumerate(chosen, start=1):
        out.append({**row, 'lucky_draw_order': order, 'lucky_group': group, 'lucky_place': place,
                    'lucky_filled_from_other_group': filled, 'lucky_draw_key': key, 'lucky_seed': run_seed,
                    'lucky_version': rule})
    return pd.DataFrame(out, columns=columns)


def summary(lucky: pd.DataFrame, master: Optional[pd.DataFrame], generated_at_utc, config: Mapping) -> dict:
    import master_reconciliation as mr
    version = master_version(master)
    picks = master_picks(master)
    weigh = weighted(generated_at_utc, config)
    only = ah_only(version, config)
    wanted = ({GROUPS[0]: int(config['asian_handicap_only']['picks'])} if only
              else {g: int(config['picks'][g]) for g in GROUPS})
    return {'version': run_version(generated_at_utc, config, version), 'status': config['status'],
            'generated_at_utc': generated_at_utc,
            'master_version': version,
            'seed': seed(generated_at_utc, version) if version and generated_at_utc else None,
            'seed_source': 'sha256 of "lucky-picks-v1|<generation clock, canonical UTC>|<master version>"',
            'picks_wanted': wanted, 'master_picks': len(picks),
            'master_picks_by_group': {g: sum(mr.ratio_group(r) == g for r in picks) for g in GROUPS},
            'drawn': int(len(lucky)),
            'filled_from_other_group': int(lucky.lucky_filled_from_other_group.eq(True).sum()) if len(lucky) else 0,
            'weights': {'facts_for': list(config['weights']['facts_for']),
                        'per_fact': config['weights']['per_fact']} if weigh else 'equal',
            'picks': [{'draw_order': int(r['lucky_draw_order']), 'group': r['lucky_group'], 'place': r['lucky_place'],
                       'filled_from_other_group': bool(r['lucky_filled_from_other_group']),
                       'master_rank': r.get('new_master_rank'), 'kickoff_utc': r.get('kickoff_utc'),
                       'league': r.get('league'), 'home_team': r.get('home_team'), 'away_team': r.get('away_team'),
                       'market': r.get('market'), 'offered_decimal_odds': r.get('offered_decimal_odds'),
                       **({'weight': weight(r, config), 'facts_for': facts_for(r, config)} if weigh else {})}
                      for r in lucky.astype(object).where(lucky.notna(), None).to_dict('records')]}


def write(master: Optional[pd.DataFrame], out_dir, generated_at_utc) -> pd.DataFrame:
    """Write raw/lucky_picks.csv and its summary from the run's master frame (display only)."""
    config = load_config()
    lucky = draw(master, generated_at_utc, config)
    out = Path(out_dir)
    lucky.to_csv(out / FILE, index=False)
    (out / SUMMARY_FILE).write_text(json.dumps(json.loads(json.dumps(summary(lucky, master, generated_at_utc, config),
                                                                      default=str)), indent=2) + '\n',
                                    encoding='utf-8')
    return lucky


def remove(out_dir) -> None:
    for name in (FILE, SUMMARY_FILE):
        (Path(out_dir) / name).unlink(missing_ok=True)
