"""Lucky_Picks (Paul, 7 Dec 2026; docs/plan.md Phase 11 step 3): display only, released directly.

Six picks drawn at random from a run's master shortlist only: 4 of its Asian handicap picks and 2 of its home win,
away win, 1X and X2 picks (master_reconciliation.ratio_group); if a group has too few, the other group fills its
places; a master with fewer than six picks gives them all. The master itself is unchanged and nothing reads Lucky_Picks
to decide anything.

The draw is seeded from the run's own identity: sha256 of the version, the run's generation clock (canonical UTC) and
the master's version, so a workbook rebuilt for the same run always shows the same six and a different run draws again.
Each pick's draw key is sha256(seed, its fixture and market) read as a number u in (0, 1); with weight w the key is
u ** (1 / w) (weighted sampling without replacement, Efraimidis-Spirakis), so with equal weights (the default: the
config's weights section is empty until a Heads-up fact passes Phase 10 step 6 and Paul approves it) the draw is a
uniform random order. No random-number generator is involved, so the draw is the same on every platform and Python.

Draw order: the group draws first (Asian handicap places, then the other group's, each by key), then any places filled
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
VERSION = 'lucky-picks-v1'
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
    if any(float(w) <= 0 for w in (config.get('weights') or {}).get('by_fact', {}).values()):
        raise ValueError('Lucky_Picks weights must be positive')
    return config


def canonical_clock(value) -> str:
    """The run's generation clock as one canonical UTC string (the run summary writes +00:00, snapshot metadata Z)."""
    stamp = pd.Timestamp(value)
    stamp = stamp.tz_localize('UTC') if stamp.tzinfo is None else stamp.tz_convert('UTC')
    return stamp.strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def seed(generated_at_utc, master_version: str) -> str:
    """The run's seed: sha256 of the rule version, the canonical generation clock and the master version."""
    text = '|'.join((VERSION, canonical_clock(generated_at_utc), str(master_version)))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _identity(row: Mapping) -> str:
    kickoff = row.get('kickoff_utc')
    kickoff = canonical_clock(kickoff) if kickoff is not None and str(kickoff).strip() else ''
    return '|'.join((kickoff, *(str(row.get(k) or '') for k in ('league', 'home_team', 'away_team', 'market'))))


def weight(row: Mapping, config: Mapping) -> float:
    """Equal weights unless Paul approved a Heads-up fact as a weight (config weights.by_fact, empty by default)."""
    by_fact = (config.get('weights') or {}).get('by_fact') or {}
    w = 1.0
    for fact, value in by_fact.items():
        if fact and fact in str(row.get('heads_up') or ''):
            w *= float(value)
    return w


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
    counts = {g: int(config['picks'][g]) for g in GROUPS}
    by_group: Dict[str, List[tuple]] = {g: [] for g in GROUPS}
    for row in picks:
        group = mr.ratio_group(row)
        if group is None:
            continue  # never happens live: the master's markets are all in one of the two groups
        by_group[group].append((-draw_key(run_seed, row, weight(row, config)), _identity(row), row))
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
                    'lucky_version': VERSION})
    return pd.DataFrame(out, columns=columns)


def summary(lucky: pd.DataFrame, master: Optional[pd.DataFrame], generated_at_utc, config: Mapping) -> dict:
    import master_reconciliation as mr
    version = master_version(master)
    picks = master_picks(master)
    return {'version': VERSION, 'status': config['status'], 'generated_at_utc': generated_at_utc,
            'master_version': version,
            'seed': seed(generated_at_utc, version) if version and generated_at_utc else None,
            'seed_source': 'sha256 of "lucky-picks-v1|<generation clock, canonical UTC>|<master version>"',
            'picks_wanted': {g: int(config['picks'][g]) for g in GROUPS}, 'master_picks': len(picks),
            'master_picks_by_group': {g: sum(mr.ratio_group(r) == g for r in picks) for g in GROUPS},
            'drawn': int(len(lucky)),
            'filled_from_other_group': int(lucky.lucky_filled_from_other_group.eq(True).sum()) if len(lucky) else 0,
            'weights': 'equal' if not ((config.get('weights') or {}).get('by_fact')) else config['weights']['by_fact'],
            'picks': [{'draw_order': int(r['lucky_draw_order']), 'group': r['lucky_group'], 'place': r['lucky_place'],
                       'filled_from_other_group': bool(r['lucky_filled_from_other_group']),
                       'master_rank': r.get('new_master_rank'), 'kickoff_utc': r.get('kickoff_utc'),
                       'league': r.get('league'), 'home_team': r.get('home_team'), 'away_team': r.get('away_team'),
                       'market': r.get('market'), 'offered_decimal_odds': r.get('offered_decimal_odds')}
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
