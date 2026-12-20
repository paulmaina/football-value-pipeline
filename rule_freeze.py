"""Rule freeze and rule scorecard in the weekly price-edge report (Paul, 20 Dec 2026; docs/plan.md Decisions, "Rule
freeze and rule scorecard"), report only.

The pipeline audit of 20 Dec 2026 found the picks lose about 2% a bet to Pinnacle's margin-free close (the report's own
STOP REVIEW rule is on for the value list) and that the selection rules changed many times in the week before, each
chosen and judged on the same picks of 20 Nov to 20 Dec 2026. So the rules stay as they are from rule_freeze.json
frozen_from_utc until a review, and each live rule is scored on the picks made since it went live only.

Freeze: the settings that pick bets (FROZEN_SETTINGS, read from the live config files by current_settings) are recorded
in rule_freeze.json `frozen_settings`. The section counts the graded Lucky_Picks of the frozen Lucky version from runs
since the freeze and says RULE REVIEW DUE at the top of the report once they reach `review_graded_lucky_picks` (150)
or the date reaches `review_by`, whichever comes first. A setting that differs from its frozen value is listed as
RULES CHANGED DURING THE FREEZE, so a later reader knows the new picks no longer test the frozen rules alone. Nothing
blocks a change: a change is Paul's decision.

Scorecard: for each rule, its two groups since it went live, each with picks, graded, lost bets (lost or half lost),
the lost share, the flat-stake return per bet at the recorded Pinnacle price, and margin-free closing-line value (the
`clv` column every graded file carries: offered odds x Pinnacle's margin-free close - 1) with the share that beat the
close:
  * price-drift skip (19 Dec 2026) and research-gap skip (20 Dec 2026): the matches each skip withdrew against the
    master's picks of runs made under it, one observation per fixture in both (price_drift_review.matches);
  * home preference (19 Dec 2026): the master's picks it put ahead of an away pick against its other picks of runs made
    under it;
  * Lucky_Picks draw groups under the frozen version: one row per draw group.
The odds cap and the minus-line exclusion are not scored: the offers they leave out are no longer recorded anywhere, so
there is nothing to grade them by; the section says so. Nothing reads any of this to decide.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import numpy as np
import pandas as pd

KEY = 'rule_freeze'
CONFIG = Path(__file__).resolve().with_name('rule_freeze.json')
REVIEW_DUE = 'RULE REVIEW DUE'
CHANGED = 'RULES CHANGED DURING THE FREEZE'
LOST_STATUSES = ('LOST', 'HALF_LOST')
GRADED_STATUSES = ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')
NOT_SCORED = ('odds cap (1.50)', 'minus quarter and half lines left out')


def load(path: Path = CONFIG) -> dict:
    return json.loads(Path(path).read_text(encoding='utf-8'))


def current_settings(repo: Path) -> Dict[str, object]:
    """The settings that pick bets, as the live config files hold them now."""
    read = lambda name: json.loads((Path(repo) / name).read_text(encoding='utf-8'))
    master, cagey, lucky = (read('master_shortlist_config.json'), read('cagey_correction_config.json'),
                            read('lucky_picks_config.json'))
    window = master.get('odds_window') or {}
    value = lambda name, key: (master.get(name) or {}).get(key)
    return {'lucky_live': lucky.get('live'),
            'master_live': master.get('live'),
            'odds_window': [window.get('min_odds_exclusive'), window.get('max_odds_inclusive')],
            'research_fill_min_market_no_loss': value('research_fill', 'min_market_no_loss'),
            'home_preference_max_no_loss_behind': value('home_preference', 'max_no_loss_behind'),
            'price_drift_max_points_against': value('price_drift', 'max_points_against'),
            'research_gap_min_points_above_cagey': value('research_gap', 'min_points_above_cagey'),
            'value_rule': cagey.get('value_rule'),
            'cagey_tier_rule': cagey.get('cagey_tier_rule'),
            'excluded_markets': sorted(cagey.get('excluded_markets') or [])}


def changes(frozen: Mapping, current: Mapping) -> List[str]:
    """The settings whose current value differs from the frozen one, by name."""
    return [name for name in sorted(set(frozen) | set(current)) if frozen.get(name) != current.get(name)]


def _utc(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, utc=True, errors='coerce')


def group(frame: pd.DataFrame) -> dict:
    """Picks, graded, lost, lost share, return per bet and margin-free CLV of one group of picks."""
    if frame is None or not len(frame):
        return {'picks': 0, 'graded': 0, 'lost': 0, 'lost_share': None, 'return_per_bet': None,
                'clv': None, 'clv_picks': 0, 'beat_close': None}
    status = frame['result_status'] if 'result_status' in frame else pd.Series(index=frame.index, dtype=object)
    graded = status.isin(GRADED_STATUSES)
    lost = int(status.isin(LOST_STATUSES).sum())
    profit = pd.to_numeric(frame.get('unit_profit', pd.Series(index=frame.index, dtype=float)), errors='coerce')[graded]
    clv = pd.to_numeric(frame.get('clv', pd.Series(index=frame.index, dtype=float)), errors='coerce').dropna()
    n = int(graded.sum())
    return {'picks': int(len(frame)), 'graded': n, 'lost': lost, 'lost_share': lost / n if n else None,
            'return_per_bet': float(profit.mean()) if profit.notna().any() else None,
            'clv': float(clv.mean()) if len(clv) else None, 'clv_picks': int(len(clv)),
            'beat_close': float((clv > 0).mean()) if len(clv) else None}


def _under(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    if frame is None or not len(frame) or column not in frame:
        return frame.iloc[0:0] if frame is not None else pd.DataFrame()
    return frame.loc[pd.to_numeric(frame[column], errors='coerce').notna()]


def _preferred(frame: pd.DataFrame, column: str) -> pd.Series:
    values = frame[column] if column in frame else pd.Series(False, index=frame.index)
    return values.map(lambda v: str(v).strip().lower() in ('true', '1', '1.0', 'yes'))


def scorecard(lucky: pd.DataFrame, master: pd.DataFrame, drift_skipped: pd.DataFrame, gap_skipped: pd.DataFrame,
              lucky_version: str) -> List[dict]:
    """One row per rule and group, since each rule went live (see the module docstring)."""
    import master_reconciliation as mr
    import price_drift_review as pdr
    rows = []
    for rule, since, skipped, column in (('price-drift skip', '2026-12-19', drift_skipped, mr.PRICE_DRIFT_COLUMN),
                                         ('research-gap skip', '2026-12-20', gap_skipped, mr.RESEARCH_GAP_COLUMN)):
        dropped, kept = pdr.matches(skipped, master, column) if len(master) else (skipped.iloc[0:0], master)
        rows += [{'rule': rule, 'since': since, 'group': 'master picks (kept)', **group(kept)},
                 {'rule': rule, 'since': since, 'group': 'matches it skipped', **group(dropped)}]
    under = _under(master, mr.HOME_PREFERENCE_COLUMN)
    preferred = _preferred(under, mr.HOME_PREFERRED_COLUMN) if len(under) else pd.Series(dtype=bool)
    rows += [{'rule': 'home preference', 'since': '2026-12-19', 'group': 'home picks it put first',
              **group(under.loc[preferred] if len(under) else under)},
             {'rule': 'home preference', 'since': '2026-12-19', 'group': 'other master picks',
              **group(under.loc[~preferred] if len(under) else under)}]
    mine = lucky.loc[lucky['lucky_version'].eq(lucky_version)] if len(lucky) and 'lucky_version' in lucky \
        else lucky.iloc[0:0]
    if len(mine) and 'lucky_draw_group' in mine:
        for name, picks in mine.groupby(mine['lucky_draw_group'].fillna('no group'), sort=True):
            rows.append({'rule': f'Lucky draw groups ({lucky_version})', 'since': '2026-12-20', 'group': name,
                         **group(picks)})
    return rows


def review(lucky: pd.DataFrame, master: pd.DataFrame, drift_skipped: pd.DataFrame, gap_skipped: pd.DataFrame,
           clock, repo: Optional[Path] = None, config: Optional[Mapping] = None) -> dict:
    config = dict(config if config is not None else load())
    repo = Path(repo) if repo is not None else CONFIG.parent
    frozen_from = pd.Timestamp(config['frozen_from_utc'])
    version = config['lucky_version']
    since = lucky.iloc[0:0] if not len(lucky) or 'lucky_version' not in lucky else lucky.loc[
        lucky['lucky_version'].eq(version) & (_utc(lucky.get('snapshot_captured_utc', pd.Series(index=lucky.index,
                                                                                                 dtype=object)))
                                               >= frozen_from)]
    graded = int(since['result_status'].isin(GRADED_STATUSES).sum()) if len(since) and 'result_status' in since else 0
    target = int(config['review_graded_lucky_picks'])
    review_by = date.fromisoformat(config['review_by'])
    today = pd.Timestamp(clock).tz_convert('UTC').date() if pd.Timestamp(clock).tzinfo else pd.Timestamp(clock).date()
    due = graded >= target or today >= review_by
    changed = changes(config.get('frozen_settings') or {}, current_settings(repo))
    message = (f"{graded} graded {version} picks since the freeze on {frozen_from:%d %b %Y} "
               f"(review at {target} or on {review_by:%d %b %Y}, whichever comes first).")
    return {'frozen_from_utc': config['frozen_from_utc'], 'lucky_version': version,
            'graded_lucky_picks': graded, 'review_graded_lucky_picks': target, 'review_by': config['review_by'],
            'due': bool(due), 'message': message, 'changed_settings': changed,
            'scorecard': scorecard(lucky, master, drift_skipped, gap_skipped, version),
            'not_scored': list(NOT_SCORED), 'automatic_production_change': False}


def alert(summary: Mapping) -> List[str]:
    info = summary.get(KEY) or {}
    out = []
    if info.get('due'):
        out += [f"> **{REVIEW_DUE}**: {info['message']} Judge each rule in the rule scorecard below.", '']
    if info.get('changed_settings'):
        out += [f"> **{CHANGED}**: {', '.join(info['changed_settings'])} differ from rule_freeze.json.", '']
    return out


def _pct(v) -> str:
    return '—' if v is None or (isinstance(v, float) and np.isnan(v)) else f'{100 * v:.1f}%'


def _signed(v) -> str:
    return '—' if v is None else f'{100 * v:+.1f}%'


def lines(summary: Mapping) -> List[str]:
    info = summary.get(KEY)
    if not info:
        return []
    out = ['## Rule freeze and rule scorecard (since 20 Dec 2026; report only)', '',
           f"Rules frozen: {info['message']}"
           + (f" Changed since the freeze: {', '.join(info['changed_settings'])}." if info['changed_settings'] else
              ' No rule setting has changed since the freeze.'), '',
           'Each live rule on the picks made since it went live only. Skips: one observation per fixture in both '
           'groups. Lost: lost or half lost. Return: flat stake at the recorded Pinnacle price. CLV: offered odds x '
           "Pinnacle's margin-free close - 1 (the bookmaker's margin counts against the pick); beat close: the share "
           'above zero. Samples stay small for weeks, so read the counts first. Nothing switches automatically.', '',
           '| rule | live since | group | picks | graded | lost | lost share | return per bet | CLV (n) | beat close |',
           '|---|---|---|---|---|---|---|---|---|---|']
    for r in info['scorecard']:
        out.append(f"| {r['rule']} | {r['since']} | {r['group']} | {r['picks']} | {r['graded']} | {r['lost']} | "
                   f"{_pct(r['lost_share'])} | {_signed(r['return_per_bet'])} | {_signed(r['clv'])} ({r['clv_picks']}) | "
                   f"{_pct(r['beat_close'])} |")
    out += ['', f"Not scored: {', '.join(info['not_scored'])}: the offers they leave out are no longer recorded.", '']
    return out
