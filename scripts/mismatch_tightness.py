"""Do mismatched matches end tighter than Pinnacle prices? (Paul, 14 Dec 2026.) Evaluation only.

Rule fixed before any figure: evaluation/mismatch_tightness/rule.md. Pinnacle's closing main AH line (football-data.co.uk,
the eight harness leagues, development and validation only) grouped by mismatch band (margin-free closing home win
probability) and line: priced cover against actual, the return of the side the miss favours at Pinnacle's offered odds
in (1.20, 2.00], and how much of it the cagey tier (D_pow2) already backs.

    python scripts/mismatch_tightness.py --build BUILD.pkl [--workers N]

BUILD.pkl is scripts/master_reliability.py --stage build (development, validation and retrospective; the holdouts are
never built). Writes evaluation/mismatch_tightness/results.json and report.md. Nothing live reads them.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import csv
import json
import math
import pickle
import sys
from pathlib import Path
from typing import Mapping, Optional

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(1, str(REPO / 'scripts'))

import evaluation_harness as eh  # noqa: E402
import historical_benchmark as hb  # noqa: E402
import master_reconciliation as mr  # noqa: E402
from ah_close_backtest import settle  # noqa: E402

OUT = REPO / 'evaluation' / 'mismatch_tightness'
RULE = 'evaluation/mismatch_tightness/rule.md'
START, END = pd.Timestamp('2022-08-01'), pd.Timestamp('2026-01-16')  # Pinnacle's prices end 15 Jan 2026
PHASES = ('development', 'validation')
BANDS = (('lt35', 0.0, 0.35), ('35-50', 0.35, 0.50), ('50-65', 0.50, 0.65), ('65-80', 0.65, 0.80), ('ge80', 0.80, 1.01))
BAND_LABELS = {'lt35': '< 35%', '35-50': '35-50%', '50-65': '50-65%', '65-80': '65-80%', 'ge80': '>= 80%'}
QUOTES = {'closing': {'ah': ('AHCh', 'PCAHH', 'PCAHA'), 'hda': ('PSCH', 'PSCD', 'PSCA')},
          'pre_closing': {'ah': ('AHh', 'PAHH', 'PAHA'), 'hda': ('PSH', 'PSD', 'PSA')}}
LOW, HIGH, GUARD = 1.20, 2.00, 1.15
MIN_GROUP = 30
MIN_DEV_BETS, MIN_VAL_BETS = 100, 30
SAMPLES, SEED = 2000, 136
LINE_HISTORY = REPO / 'football_output_v2' / 'line_history'
FORWARD_2, CAGEY_REFIT = pd.Timestamp('2026-12-02'), pd.Timestamp('2026-12-10')


# ---------------------------------------------------------------------------
# Matches
# ---------------------------------------------------------------------------

def mismatch_band(p_home: float) -> str:
    for name, low, high in BANDS:
        if low <= p_home < high:
            return name
    raise ValueError(p_home)


def quote(row, cols) -> Optional[dict]:
    """A valid Pinnacle main AH pair and 1X2 (evaluation_harness.book_prices' checks), or None."""
    try:
        line, ph, pa = (float(row[k]) for k in cols['ah'])
        hda = tuple(float(row[k]) for k in cols['hda'])
    except (KeyError, TypeError, ValueError):
        return None
    if not np.isfinite([line, ph, pa, *hda]).all() or min(ph, pa, *hda) <= 1:
        return None
    if abs(line * 4 - round(line * 4)) > 1e-8 or not .98 <= 1 / ph + 1 / pa <= 1.2 or not .98 <= sum(1 / p for p in hda) <= 1.2:
        return None
    inv = np.array([1 / p for p in hda])
    p = inv / inv.sum()
    return {'line': line, 'ph': ph, 'pa': pa, 'q': (1 / ph) / (1 / ph + 1 / pa), 'pH': p[0], 'pD': p[1], 'pA': p[2]}


def is_half(line: float) -> bool:
    return abs(abs(line * 2) % 2 - 1) < 1e-9


def implied_no_loss(line: float, q: float, pH: float, pD: float) -> Optional[float]:
    """Pinnacle's margin-free no-loss probability for the home side, where its own prices fix it (rule.md)."""
    if is_half(line):
        return q
    if any(abs(line - x) < 1e-9 for x in (0.0, 0.25, 0.75)):
        return pH + pD
    if any(abs(line - x) < 1e-9 for x in (-0.25, -0.75, -1.0)):
        return pH
    return None


def side_settlement(margin: int, line: float):
    w, l = settle(margin, line)
    return float(w), float(l)


def matches(kind: str) -> pd.DataFrame:
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    load_cfg = {**cfg, 'test_end_exclusive': END.date().isoformat()}
    rows = []
    for league in cfg['leagues']:
        data, _, _ = hb.load_history(REPO / '.football_cache', league, load_cfg)
        data = data.loc[(data.Date >= START) & (data.Date < END)]
        for r in data.to_dict('records'):
            date = pd.Timestamp(r['Date'])
            ph_ = eh.phase(date.date(), league, cfg)
            if ph_ not in PHASES:
                raise ValueError(f'{league} {date.date()} is labelled {ph_}: only development and validation are read')
            q = quote(r, QUOTES[kind])
            if q is None:
                rows.append({'league': league, 'date': date, 'phase': ph_, 'valid': False})
                continue
            margin = int(r['FTHG']) - int(r['FTAG'])
            line = q['line']
            wh, lh = side_settlement(margin, line)
            wa, la = side_settlement(-margin, -line)
            fav_home = line < 0 or (line == 0 and q['pH'] >= q['pA'])
            iso = date.isocalendar()
            rows.append({
                'league': league, 'date': date, 'phase': ph_, 'valid': True, 'week': f'{iso.year}-W{iso.week:02d}',
                'fixture_key': f"{league}|{date.date()}|{r['HomeTeam']}|{r['AwayTeam']}",
                'margin': margin, 'line': line, 'band': mismatch_band(q['pH']), 'p_home_win': q['pH'],
                'ph': q['ph'], 'pa': q['pa'], 'q': q['q'], 'w_home': wh, 'l_home': lh, 'w_away': wa, 'l_away': la,
                'no_loss_home': float(lh == 0), 'implied_no_loss_home': implied_no_loss(line, q['q'], q['pH'], q['pD']),
                'fav_home': fav_home})
    frame = pd.DataFrame(rows)
    return frame


# ---------------------------------------------------------------------------
# Measures
# ---------------------------------------------------------------------------

def _draws(n_weeks: int) -> np.ndarray:
    return np.random.default_rng(SEED).integers(0, n_weeks, size=(SAMPLES, n_weeks))


def ratio_ci(weeks: pd.Series, num: pd.Series, den: pd.Series, alpha: float = 0.05) -> Optional[dict]:
    t = pd.DataFrame({'w': weeks.to_numpy(), 'n': num.to_numpy(float), 'd': den.to_numpy(float)}).groupby('w').sum()
    if len(t) < 2:
        return None
    d = _draws(len(t))
    vals = t['n'].to_numpy()[d].sum(1) / np.maximum(t['d'].to_numpy()[d].sum(1), 1e-12)
    return {'low': float(np.quantile(vals, alpha / 2)), 'high': float(np.quantile(vals, 1 - alpha / 2))}


def mean_ci(weeks: pd.Series, values: pd.Series, alpha: float = 0.05) -> Optional[dict]:
    return ratio_ci(weeks, values, pd.Series(np.ones(len(values))), alpha)


def clear(i: Optional[dict]) -> str:
    if not i:
        return 'too few weeks'
    return 'above zero' if i['low'] > 0 else 'below zero' if i['high'] < 0 else 'spans zero'


def oriented(g: pd.DataFrame, home: pd.Series):
    """w, l, q for the side `home` marks (True: home, False: away) of each match."""
    w = np.where(home, g.w_home, g.w_away)
    l = np.where(home, g.l_home, g.l_away)
    q = np.where(home, g.q, 1 - g.q)
    return pd.Series(w, index=g.index), pd.Series(l, index=g.index), pd.Series(q, index=g.index)


def priced_vs_actual(g: pd.DataFrame) -> dict:
    """Step 2 for one group: home cover gap and fair return, favourite cover gap (direction), no-loss."""
    out = {'matches': int(len(g)), 'weeks': int(g.week.nunique()), 'mean_line': float(g.line.mean()),
           'mean_p_home_win': float(g.p_home_win.mean())}
    for name, home in (('home', pd.Series(True, index=g.index)), ('favourite', g.fav_home)):
        w, l, q = oriented(g, home)
        den = w + l
        gap = w - q * den
        fair = w * (1 / q - 1) - l
        out[name] = {'priced_cover': float((q * den).sum() / den.sum()) if den.sum() else None,
                     'observed_cover': float(w.sum() / den.sum()) if den.sum() else None,
                     'cover_gap': float(gap.sum() / den.sum()) if den.sum() else None,
                     'cover_gap_interval': ratio_ci(g.week, gap, den),
                     'fair_return': float(fair.mean()), 'fair_return_interval': mean_ci(g.week, fair),
                     'pushes': int((den == 0).sum())}
    out['favourite']['direction'] = ('more' if out['favourite']['cover_gap'] > 0 else 'less')
    out['favourite']['clear'] = clear(out['favourite']['cover_gap_interval'])
    out['favourite_home_share'] = float(g.fav_home.mean())
    out['no_loss_home_observed'] = float(g.no_loss_home.mean())
    known = g.loc[g.implied_no_loss_home.notna()]
    if len(known):
        diff = known.no_loss_home - known.implied_no_loss_home.astype(float)
        out['no_loss_home_derivable'] = {'matches': int(len(known)), 'implied': float(known.implied_no_loss_home.mean()),
                                         'observed': float(known.no_loss_home.mean()), 'gap': float(diff.mean()),
                                         'gap_interval': mean_ci(known.week, diff)}
    return out


def groups(frame: pd.DataFrame):
    """(family, key, rows) for families A (band), B (line) and C (band x line); small groups pooled as 'other'."""
    yield from (('A', b, frame.loc[frame.band.eq(b)]) for b, _, _ in BANDS)
    counts = frame.line.value_counts()
    big = sorted(float(x) for x in counts[counts >= MIN_GROUP].index)
    for line in big:
        yield 'B', f'{line:+.2f}', frame.loc[frame.line.eq(line)]
    rest = frame.loc[~frame.line.isin(big)]
    if len(rest):
        yield 'B', 'other lines', rest
    for b, _, _ in BANDS:
        part = frame.loc[frame.band.eq(b)]
        counts = part.line.value_counts()
        big = sorted(float(x) for x in counts[counts >= MIN_GROUP].index)
        for line in big:
            yield 'C', f'{b} {line:+.2f}', part.loc[part.line.eq(line)]
        rest = part.loc[~part.line.isin(big)]
        if len(rest):
            yield 'C', f'{b} other lines', rest


def group_masks(frame: pd.DataFrame, family: str, key: str, dev_frame: pd.DataFrame) -> pd.Series:
    """The same group definition on another frame (validation): band and line as in development's group."""
    if family == 'A':
        return frame.band.eq(key)
    if family == 'B':
        if key == 'other lines':
            counts = dev_frame.line.value_counts()
            return ~frame.line.isin([float(x) for x in counts[counts >= MIN_GROUP].index])
        return frame.line.eq(float(key))
    b, rest = key.split(' ', 1)
    if rest == 'other lines':
        part = dev_frame.loc[dev_frame.band.eq(b)]
        counts = part.line.value_counts()
        return frame.band.eq(b) & ~frame.line.isin([float(x) for x in counts[counts >= MIN_GROUP].index])
    return frame.band.eq(b) & frame.line.eq(float(rest))


def bets(g: pd.DataFrame, side: str, window: bool = True) -> pd.DataFrame:
    home = side == 'home'
    price = g.ph if home else g.pa
    w = g.w_home if home else g.w_away
    l = g.l_home if home else g.l_away
    out = g.assign(price=price, ret=w * (price - 1) - l, won=w, lost=l)
    return out.loc[(out.price > LOW) & (out.price <= HIGH)] if window else out


def roi(b: pd.DataFrame, alpha: float = 0.05) -> dict:
    if b.empty:
        return {'bets': 0}
    return {'bets': int(len(b)), 'weeks': int(b.week.nunique()), 'roi': float(b.ret.mean()),
            'interval': mean_ci(b.week, b.ret, alpha), 'mean_odds': float(b.price.mean()),
            'no_loss_rate': float((b.lost == 0).mean()), 'units': float(b.ret.sum())}


# ---------------------------------------------------------------------------
# Cagey tier
# ---------------------------------------------------------------------------

def cagey_views(build: Mapping, workers=None) -> dict:
    """Per build fixture (development and validation): its cagey distribution and the cagey tier's AH pick (side,
    line), from scripts/ah_reliability.py's events and pick rule."""
    import ah_reliability as ahr
    fixtures = [f for f in build['fixtures'] if f['phase'] in PHASES]
    data = {**build, 'fixtures': fixtures}
    events = ahr.events(data, workers)
    window = events.loc[events.in_window]
    chosen = ahr.picks(window, 'cagey', 'cagey')
    picks = {r.fixture_key: (r.side, float(r.line)) for r in chosen.itertuples()}
    out = {}
    for f in fixtures:
        out[f['fixture_key']] = {'margins': f.get(ahr.CAGEY) or f['D'], 'pick': picks.get(f['fixture_key'])}
    return out


def cagey_overlap(b: pd.DataFrame, side: str, views: Mapping) -> dict:
    if b.empty:
        return {'bets': 0}
    rates, same_team, same_line, matched = [], [], [], []
    for r in b.itertuples():
        v = views.get(r.fixture_key)
        matched.append(v is not None)
        if v is None:
            rates.append(None), same_team.append(None), same_line.append(None)
            continue
        point = r.line if side == 'home' else -r.line
        er = mr.scored(eh._mass(v['margins'], side, point), float(r.price), 0.)['expected_return']
        rates.append(er > 0)
        pick = v['pick']
        same_team.append(pick is not None and pick[0] == side)
        same_line.append(pick is not None and pick[0] == side and abs(pick[1] - point) < 1e-9)
    x = b.assign(matched=matched, rates=rates, same_team=same_team, same_line=same_line)
    m = x.loc[x.matched]
    out = {'bets': int(len(b)), 'matched': int(len(m)), 'not_in_build': int((~x.matched).sum())}
    if m.empty:
        return out
    rated, backed = m.loc[m.rates.astype(bool)], m.loc[m.same_team.astype(bool)]
    other = m.loc[~m.same_team.astype(bool)]
    total = float(m.ret.sum())
    out.update({'rates_share': float(m.rates.astype(bool).mean()), 'picks_same_team_share': float(m.same_team.astype(bool).mean()),
                'picks_same_line_share': float(m.same_line.astype(bool).mean()), 'units_total': total,
                'units_backed_by_tier': float(backed.ret.sum()),
                'picked_up_share': float(backed.ret.sum() / total) if abs(total) > 1e-9 else None,
                'roi_rated': roi(rated), 'roi_backed_by_tier': roi(backed), 'roi_not_backed': roi(other)})
    return out


# ---------------------------------------------------------------------------
# Line history (identity only)
# ---------------------------------------------------------------------------

def line_history_check() -> dict:
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    eight = set(cfg['leagues'])
    seen = {}
    for path in sorted(glob.glob(str(LINE_HISTORY / '*' / 'lines_*.csv.gz'))):
        with gzip.open(path, 'rt', encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh):
                seen.setdefault(r['fixture_key'], (r['league_key'], r['kickoff_utc']))
    counts = {}
    usable = 0
    for league, kickoff in seen.values():
        k = pd.Timestamp(kickoff).tz_localize(None) if pd.Timestamp(kickoff).tzinfo else pd.Timestamp(kickoff)
        if k < END:
            usable += 1
            where = 'development or validation'
        elif league in eight and k >= CAGEY_REFIT:
            where = 'forward holdout 2 and cagey refit forward holdout'
        elif league in eight and k >= FORWARD_2:
            where = 'forward holdout 2'
        else:
            where = 'outside development and validation (not one of the eight leagues before 2 Dec 2026)'
        c = counts.setdefault(league, {'fixtures': 0, 'first_kickoff': kickoff, 'last_kickoff': kickoff, 'periods': {}})
        c['fixtures'] += 1
        c['first_kickoff'], c['last_kickoff'] = min(c['first_kickoff'], kickoff), max(c['last_kickoff'], kickoff)
        c['periods'][where] = c['periods'].get(where, 0) + 1
    return {'snapshot_files': len(glob.glob(str(LINE_HISTORY / '*' / 'lines_*.csv.gz'))), 'fixtures': len(seen),
            'usable_fixtures': usable, 'by_league': counts}


# ---------------------------------------------------------------------------
# Study
# ---------------------------------------------------------------------------

def step2(frame: pd.DataFrame) -> dict:
    out = {}
    for phase_ in PHASES:
        part = frame.loc[frame.phase.eq(phase_)]
        out[phase_] = [{'family': fam, 'group': key, **priced_vs_actual(g)} for fam, key, g in groups(part)]
    return out


def study(closing: pd.DataFrame, pre: pd.DataFrame, views: Optional[Mapping]) -> dict:
    dev, val = (closing.loc[closing.phase.eq(p)] for p in PHASES)
    pre_dev, pre_val = (pre.loc[pre.phase.eq(p)] for p in PHASES)
    rows = []
    for fam, key, g in groups(dev):
        gap = priced_vs_actual(g)['home']['cover_gap']
        side = 'home' if gap > 0 else 'away'
        vg = val.loc[group_masks(val, fam, key, dev)]
        # Sensitivity: the same group (closing band and line) at the pre-closing quote of the same side.
        pre_by_key = pre.set_index('fixture_key')
        row = {'family': fam, 'group': key, 'side': side, 'dev_home_cover_gap': gap,
               'development': {'window': roi(bets(g, side)), 'any_odds': roi(bets(g, side, False))},
               'validation': {'window': roi(bets(vg, side)), 'any_odds': roi(bets(vg, side, False))}}
        for p, part in (('development', g), ('validation', vg)):
            keys = [k for k in part.fixture_key if k in pre_by_key.index]
            sub = pre.loc[pre.fixture_key.isin(keys)]
            row[p]['pre_closing_window'] = roi(bets(sub, side))
            if views is not None:
                row[p]['cagey'] = cagey_overlap(bets(part, side), side, views)
        rows.append(row)
    judged = [r for r in rows if r['development']['window'].get('bets', 0) >= MIN_DEV_BETS]
    alpha = 0.05 / max(len(judged), 1)
    for r in rows:
        d = r['development']['window']
        r['judged'] = d.get('bets', 0) >= MIN_DEV_BETS
        if r['judged']:
            b = bets(dev.loc[group_masks(dev, r['family'], r['group'], dev)], r['side'])
            d['interval_bonferroni'] = mean_ci(b.week, b.ret, alpha)
        r['development_qualifies'] = bool(r['judged'] and d['interval'] and d['interval']['low'] > 0)
        v = r['validation']['window']
        r['validation_holds'] = bool(r['development_qualifies'] and v.get('bets', 0) >= MIN_VAL_BETS and v['roi'] > 0)
    both = [r for r in rows if r['validation_holds']]
    proposal = None
    if both:
        best = max(both, key=lambda r: (r['development']['window']['interval']['low'], r['development']['window']['bets']))
        proposal = {'family': best['family'], 'group': best['group'], 'side': best['side']}
    return {'groups_judged': len(judged), 'bonferroni_alpha': alpha, 'roi': rows,
            'qualify_development': [f"{r['family']} {r['group']}" for r in rows if r['development_qualifies']],
            'hold_validation': [f"{r['family']} {r['group']}" for r in rows if r['validation_holds']],
            'proposal': proposal}


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def _clean(x):
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not math.isfinite(float(x)) else round(float(x), 6)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return x.isoformat()
    return x


def pct(x, d=1, signed=False):
    if x is None:
        return '-'
    return f'{100 * x:+.{d}f}' if signed else f'{100 * x:.{d}f}'


def ci(i, d=1):
    return '' if not i else f' ({pct(i["low"], d, True)} to {pct(i["high"], d, True)})'


def group_label(fam, key):
    if fam == 'A':
        return f'home win {BAND_LABELS[key]}, all lines'
    if fam == 'B':
        return f'line {key}, all bands' if key != 'other lines' else 'other lines, all bands'
    b, rest = key.split(' ', 1)
    return f'home win {BAND_LABELS[b]}, line {rest}'


def step2_table(rows, families) -> list:
    out = ['| Group | Matches | Fav. home | Priced cover (home) | Observed | Home cover gap, pts | Fair return (home) | '
           'Favourites covered | No-loss: Pinnacle / observed (n), gap pts |', '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r['family'] not in families:
            continue
        h, f = r['home'], r['favourite']
        nl = r.get('no_loss_home_derivable')
        nl_cell = '-' if not nl else (f"{pct(nl['implied'])}% / {pct(nl['observed'])}% ({nl['matches']:,}), "
                                      f"{pct(nl['gap'], 1, True)}{ci(nl['gap_interval'])}")
        out.append(f"| {group_label(r['family'], r['group'])} | {r['matches']:,} | {pct(r['favourite_home_share'], 0)}% | "
                   f"{pct(h['priced_cover'])}% | {pct(h['observed_cover'])}% | {pct(h['cover_gap'], 1, True)}"
                   f"{ci(h['cover_gap_interval'])} | {pct(h['fair_return'], 1, True)}%{ci(h['fair_return_interval'])} | "
                   f"{f['direction']} than priced, {pct(f['cover_gap'], 1, True)} pts{ci(f['cover_gap_interval'])}, "
                   f"{f['clear']} | {nl_cell} |")
    return out


def roi_cell(x, key='interval'):
    if not x or not x.get('bets'):
        return '0'
    return f"{x['bets']:,}: {pct(x['roi'], 1, True)}%{ci(x.get(key))}"


def roi_table(rows, families) -> list:
    out = ['| Group | Side | Dev. bets: ROI (95%) | Dev. ROI interval, Bonferroni | Dev. any odds | Dev. pre-closing | '
           'Val. bets: ROI (95%) | Val. pre-closing | Qualifies (dev / val) |', '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r['family'] not in families:
            continue
        d, v = r['development'], r['validation']
        bonf = ci(d['window'].get('interval_bonferroni')).strip(' ()') if r['judged'] else 'not judged (< 100 bets)'
        verdict = ('yes / ' + ('yes' if r['validation_holds'] else 'no')) if r['development_qualifies'] else 'no'
        out.append(f"| {group_label(r['family'], r['group'])} | {r['side']} | {roi_cell(d['window'])} | {bonf} | "
                   f"{roi_cell(d['any_odds'])} | {roi_cell(d['pre_closing_window'])} | {roi_cell(v['window'])} | "
                   f"{roi_cell(v['pre_closing_window'])} | {verdict} |")
    return out


def cagey_table(rows, families, phase_) -> list:
    out = ['| Group | Side | Bets in build | Cagey rates +EV | Tier backs same team (same line) | Units: all / backed by tier | '
           'ROI backed by tier | ROI not backed |', '|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r['family'] not in families:
            continue
        c = r[phase_].get('cagey') or {}
        if not c.get('matched'):
            continue
        out.append(f"| {group_label(r['family'], r['group'])} | {r['side']} | {c['matched']:,} of {c['bets']:,} | "
                   f"{pct(c['rates_share'], 0)}% | {pct(c['picks_same_team_share'], 0)}% ({pct(c['picks_same_line_share'], 0)}%) | "
                   f"{c['units_total']:+.1f} / {c['units_backed_by_tier']:+.1f} | {roi_cell(c['roi_backed_by_tier'])} | "
                   f"{roi_cell(c['roi_not_backed'])} |")
    return out


def report(res: Mapping) -> str:
    s = res['study']
    lh = res['line_history']
    n = res['matches']
    lines = ['# Do mismatched matches end tighter than Pinnacle prices?', '',
             f"Rule: `{RULE}` (committed and pushed before any figure, {res['rule_commit'][:9]}). Generated by "
             f"`scripts/mismatch_tightness.py` at {res['source_commit'][:9]}; cagey view from the build at "
             f"{res['build_commit'][:9]}. Evaluation only: nothing live reads it, and no live file changed.", '',
             '## Result', '']
    lines += res['summary'] + ['']
    lines += ['## Data', '',
              f"- Pinnacle closing main AH line and closing 1X2, eight leagues: development {n['development']['valid']:,} "
              f"matches ({n['development']['invalid']} without a valid closing quote), validation "
              f"{n['validation']['valid']:,} ({n['validation']['invalid']}). Pre-closing sensitivity: "
              f"{n['pre_closing']['development']:,} and {n['pre_closing']['validation']:,}.",
              f"- Line history: {lh['fixtures']} fixtures in {lh['snapshot_files']} snapshots, "
              f"{lh['usable_fixtures']} usable. " + '; '.join(
                  f"{k} {v['fixtures']} ({', '.join(f'{p}: {c}' for p, c in v['periods'].items())})"
                  for k, v in sorted(lh['by_league'].items())) + '.',
              '- Cover gap: observed minus priced share of the stake won, pushes carrying no weight (rule.md); '
              'fair return: return at Pinnacle\'s margin-free price. Intervals: 95%, whole ISO kickoff weeks '
              'resampled (2,000, seed 136).', '']
    for p in PHASES:
        title = 'Development (1 Aug 2022 - 30 Jun 2025)' if p == 'development' else 'Validation (1 Jul 2025 - 15 Jan 2026)'
        lines += [f'## Step 2, {title}: priced cover against actual', '',
                  '### By mismatch band', '', *step2_table(res['step2_closing'][p], {'A'}), '',
                  '### By AH line (home side)', '', *step2_table(res['step2_closing'][p], {'B'}), '',
                  '### Band x line', '', *step2_table(res['step2_closing'][p], {'C'}), '']
    lines += ['## Step 2, pre-closing quotes (sensitivity, development / validation, by band)', '',
              '### Development', '', *step2_table(res['step2_pre_closing']['development'], {'A'}), '',
              '### Validation', '', *step2_table(res['step2_pre_closing']['validation'], {'A'}), '']
    lines += ['## Step 3: return for the side the miss favours (closing odds in (1.20, 2.00])', '',
              f"Side chosen on development from the home cover gap's sign; {s['groups_judged']} groups judged "
              f"(>= {MIN_DEV_BETS} development bets), Bonferroni alpha {s['bonferroni_alpha']:.5f}. The development "
              'interval is optimistic: the side was chosen on the same matches.', '',
              *roi_table(s['roi'], {'A', 'B', 'C'}), '',
              '### What the cagey tier already backs (development)', '',
              *cagey_table(s['roi'], {'A', 'B', 'C'}, 'development'), '',
              '### What the cagey tier already backs (validation)', '',
              *cagey_table(s['roi'], {'A', 'B', 'C'}, 'validation'), '']
    lines += ['## Notes', '',
              '- Football-data.co.uk\'s closing prices are untimestamped; closing odds are only approximately what '
              'could have been taken. The live lists bet earlier, at the forecast-run price; the pre-closing columns '
              'are closer to that.',
              '- The cagey view is fitted on the pre-closing quotes (as live forecasts are made before the close) and '
              'judged here against closing prices.',
              '- The holdout (Eredivisie, Primeira Liga and Super Lig, 16 Jan - 10 Oct 2026), both forward holdouts '
              'and the cagey refit forward holdout were not read.', '']
    return '\n'.join(lines)


def summary(res: Mapping) -> list:
    s = res['study']
    dev = {(r['family'], r['group']): r for r in res['step2_closing']['development']}
    val = {(r['family'], r['group']): r for r in res['step2_closing']['validation']}
    out = ['| Mismatch band | Dev. matches | Favourites covered (dev), pts | Val. matches | Favourites covered (val), pts |',
           '|---|---|---|---|---|']
    for b, _, _ in BANDS:
        d, v = dev.get(('A', b)), val.get(('A', b))
        cell = lambda x: '-' if not x else (f"{x['favourite']['direction']}: {pct(x['favourite']['cover_gap'], 1, True)}"
                                            f"{ci(x['favourite']['cover_gap_interval'])}")
        out.append(f"| {BAND_LABELS[b]} | {d['matches'] if d else 0:,} | {cell(d)} | {v['matches'] if v else 0:,} | {cell(v)} |")
    out += ['', f"Groups qualifying on development (ROI interval above zero, >= {MIN_DEV_BETS} bets): "
            f"{', '.join(s['qualify_development']) or 'none'}. Holding on validation: "
            f"{', '.join(s['hold_validation']) or 'none'}."]
    if s['proposal']:
        p = s['proposal']
        out.append(f"Proposed candidate rule: back the {p['side']} side of Pinnacle's main AH line in "
                   f"{group_label(p['family'], p['group'])}, odds in (1.20, 2.00]; declaration in "
                   '`evaluation/mismatch_tightness/forward_declaration.json`.')
    else:
        out.append('No group qualifies on both, so no candidate rule is proposed and no declaration is written (rule.md).')
    return out


def counts(frame: pd.DataFrame, pre: pd.DataFrame) -> dict:
    out = {p: {'valid': int(frame.loc[frame.phase.eq(p)].valid.sum()),
               'invalid': int((~frame.loc[frame.phase.eq(p)].valid.astype(bool)).sum())} for p in PHASES}
    out['pre_closing'] = {p: int(pre.loc[pre.phase.eq(p)].valid.sum()) for p in PHASES}
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--build', type=Path, help='scripts/master_reliability.py --stage build pickle (cagey view)')
    parser.add_argument('--workers', type=int, default=None)
    parser.add_argument('--output', type=Path, default=OUT)
    parser.add_argument('--rule-commit', required=True, help='the commit that pushed rule.md')
    args = parser.parse_args(argv)
    closing_all, pre_all = matches('closing'), matches('pre_closing')
    closing = closing_all.loc[closing_all.valid.astype(bool)].copy()
    pre = pre_all.loc[pre_all.valid.astype(bool)].copy()
    views, build_commit = None, '-'
    if args.build:
        build = pickle.loads(args.build.read_bytes())
        if any(f['phase'] == 'holdout' for f in build['fixtures']) or any(build['leakage'].values()):
            raise ValueError(f"the build failed a leakage check: {build['leakage']}")
        views, build_commit = cagey_views(build, args.workers), build['source_commit']
    res = {'rule': RULE, 'rule_commit': args.rule_commit, 'source_commit': eh.git_commit(), 'build_commit': build_commit,
           'matches': counts(closing_all, pre_all), 'line_history': line_history_check(),
           'step2_closing': step2(closing), 'step2_pre_closing': step2(pre), 'study': study(closing, pre, views),
           'bootstrap': {'samples': SAMPLES, 'seed': SEED, 'unit': 'whole ISO kickoff weeks'}}
    res['summary'] = summary(res)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(_clean(res), indent=1) + '\n', encoding='utf-8', newline='\n')
    (args.output / 'report.md').write_text(report(res), encoding='utf-8', newline='\n')
    print('\n'.join(res['summary']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
