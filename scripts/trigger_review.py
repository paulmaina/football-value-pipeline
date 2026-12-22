"""Every rollback and review trigger judged, and the alarm that is missing (Paul, 22 Dec 2026). Evaluation only:
nothing live reads it, nothing is built from it.

Rule fixed before any figure: evaluation/trigger_review/rule.md. Development and validation only (the domestic leagues to
15 Jan 2026, the locked European mode's two periods): the script stops if any other match reaches it. No API request, no
declaration, no ledger. Live figures are quoted from the committed reports and never recomputed.

    python scripts/trigger_review.py build --cache DIR   # once: matches, picks, Lucky draws and European matches
    python scripts/trigger_review.py rules --cache DIR   # once: the lists under the rules live before 22 Dec 2026
    python scripts/trigger_review.py a                   # each trigger's life (results_a.json), about two minutes
    python scripts/trigger_review.py b                   # the designs B1 to B6 (results_b.json), about two minutes
    python scripts/trigger_review.py carry               # rules 1 to 3 across rule changes (results_carry.json), a minute
    python scripts/trigger_review.py c4                  # the big-win check (results_c4.json), under a minute
    python scripts/trigger_review.py check               # every figure the report quotes, recomputed from the saved files

`build` reads the tightening audit's saved build (scripts/pipeline_tightening.py: tables.pkl, lucky_draws.pkl), the
calibration study's (calfix_build.pkl) and the locked European harness run's grids; the other stages read only the
committed files of evaluation/trigger_review/.
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path
from typing import Mapping, Optional, Sequence

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / 'scripts', ROOT):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

OUT = ROOT / 'evaluation' / 'trigger_review'
PHASES = ('development', 'validation')
VALIDATION_END = pd.Timestamp('2026-01-16')     # domestic: the retrospective period and the holdout start here
EUROPEAN_END = {'UCL': pd.Timestamp('2025-01-21'), 'UEL': pd.Timestamp('2026-01-16')}  # exclusive
CHAMPIONSHIP = 'Championship'                    # not one of the harness's eight leagues
SAMPLES, SEED, SIM_SEED = 2000, 136, 20261222
LIVES, SEASON = 5000, 40
MODELS = ('C', 'C6', 'C6S2', 'A2', 'M', 'D', 'D_pow2')
LUCKY_SEEDS = 10
TOL = 1e-9
RATINGS = ('A2', 'C6S2', 'C6')


# ---------------------------------------------------------------------------------------------------------------------
# build: the compact inputs every other stage reads
# ---------------------------------------------------------------------------------------------------------------------

def refuse_locked(frame: pd.DataFrame, end) -> pd.DataFrame:
    """The frame itself, or an error when a match outside development and validation is in it."""
    dates = pd.to_datetime(frame['date'])
    limit = pd.to_datetime(frame['league'].map(end)) if isinstance(end, Mapping) else end
    if not frame['phase'].isin(PHASES).all() or not (dates < limit).all():
        raise ValueError('a match outside development and validation reached the review')
    return frame


def settlement_losses(dist: np.ndarray, margin: np.ndarray, lines: np.ndarray) -> np.ndarray:
    """(matches, lines) log loss of the home side's five-way settlement, as research_backtest.score_fixture. `lines` is one
    row of lines per match."""
    from ah_close_backtest import settle
    support = np.arange(dist.shape[1]) - dist.shape[1] // 2
    known = np.arange(-16, 17) / 4
    table = np.stack([np.add(*(np.array(x) * w for x, w in zip(settle(support, float(line)), (3, -5)))) for line in known])
    row = np.round((lines + 4) * 4).astype(int)
    if (row < 0).any() or (row >= len(known)).any():
        raise ValueError('a line outside -4 to +4')
    code = table[row]                                                     # (matches, lines, margins)
    actual = np.take_along_axis(code, (np.clip(margin, support[0], support[-1]) - support[0])[:, None, None]
                                .repeat(lines.shape[1], 1), axis=2)
    mass = ((code == actual) * dist[:, None, :]).sum(axis=2)
    return -np.log(np.maximum(mass, 1e-15))


def rating_figures(dist: np.ndarray, table: Mapping, name: str) -> pd.DataFrame:
    """The offers with another research model's no-loss, profit chance and expected return in the A2 columns."""
    import pipeline_tightening as pt
    import research_no_loss_live as nll
    offers, fixtures = table['offers'], table['fixtures']
    side = np.where(offers.side > 0, 0, 1)
    line = np.round((offers.line + 3) * 4).astype(int)
    view = pt.figures({k: v[offers.fi, side, line] for k, v in pt.ladder_mass(dist).items()}, offers.price.to_numpy())
    p = view['nl']
    if name == 'C6S2':
        fresh = fixtures.fresh.to_numpy(bool)[offers.fi]
        family = np.select([offers.mkt.eq('WIN'), offers.mkt.eq('DC'), offers.line > 0], ['win', 'dc', 'ah_plus'],
                           'ah_zero_minus')
        groups, out = nll.parameters()[nll.LIVE]['groups'], np.empty(len(p))
        for group, members in (('blend', fresh), ('c6_fallback', ~fresh)):
            for name_ in np.unique(family):
                at = members & (family == name_)
                step = groups[group][name_]
                out[at] = 1 / (1 + np.exp(-(step['a'] + step['b'] * pt.logit(p[at]))))
        p = out
    return offers.assign(r_nl=p, r_pp=view['pp'], r_er=view['er'])


def pick_rows(picks: pd.DataFrame, fixtures: pd.DataFrame, name: str) -> pd.DataFrame:
    out = pd.DataFrame({'list': name, 'match': fixtures['match'].to_numpy()[picks.fi], 'side': picks.side.to_numpy(),
                        'line': picks.line.to_numpy(), 'price': picks.price.round(4).to_numpy(),
                        'p_market': (1 - picks.c_nl).round(6).to_numpy(),
                        'p_research': (1 - picks.r_nl).round(6).to_numpy(), 'lost': picks.lost.to_numpy(),
                        'ret': picks.ret.round(4).to_numpy(), 'in_cagey': picks.in_cagey.astype(int).to_numpy(),
                        'in_value': picks.in_value.astype(int).to_numpy()})
    if 'close_share' in picks:   # the same line's price move, margin unchanged; and the price against the fair close
        out['clv_raw'] = (picks.close_share / picks.m_share - 1).round(6).to_numpy()
        out['clv_fair'] = (picks.price * picks.close_share - 1).round(6).to_numpy()
    return out


def build(cache: Path, workers: int) -> None:
    import a2_beyond_market as abm
    import narrow_margin as nm
    import pipeline_tightening as pt
    import research_backtest as rb
    import research_calibration_fix as rcf
    cache = Path(cache)
    data = abm.locked(pickle.load(open(cache / 'calfix_build.pkl', 'rb')))
    tables = pickle.load(open(cache / 'tables.pkl', 'rb'))
    fixtures = rcf.fixture_frame(data).sort_values(['date', 'fixture_key'], ignore_index=True)
    fixtures['match'] = np.arange(len(fixtures))
    number = dict(zip(fixtures.fixture_key, fixtures.match))
    dists = {n: rcf.fixture_distributions(data, fixtures, 'cagey' if n == 'D_pow2' else n)
             for n in ('C', 'M', 'D', 'D_pow2')}
    saved = {f['fixture_key']: f.get('C6') for f in data['fixtures']}     # none saved for the Championship: same rates and fit
    dists['C6'] = np.vstack([rcf.on_support(*saved[k]) if saved[k] else rcf.matrix_margins(
        rcf.c6_grid(data['inputs'][k]['rates'], data['inputs'][k]['low'], data['inputs'][k]['slope']))
        for k in fixtures.fixture_key])
    dists['C6S2'] = rcf.research_distributions(data, fixtures, workers=workers)
    dists['A2'] = abm.a2_distributions(data, fixtures, workers)
    margin = fixtures.margin.to_numpy(int)
    main = tables['P']['fixtures'].set_index('fixture_key').ah_line.reindex(fixtures.fixture_key).to_numpy(float)
    every = np.tile(np.array(rb.AH_LINES), (len(fixtures), 1))
    near = main[:, None] + np.arange(-4, 5) / 4
    out = fixtures[['match', 'fixture_key', 'league', 'phase', 'week', 'date', 'margin', 'fresh']].copy()
    for name in MODELS:
        out[f'll_{name}'] = settlement_losses(dists[name], margin, every).mean(axis=1).round(7)
        out[f'near_{name}'] = settlement_losses(dists[name], margin, np.clip(near, -4, 4)).mean(axis=1).round(7)
    # the correction monitor's figures: chance of a win by two or more, by three or more, and the group it falls in
    tail = {g: dists['D_pow2'] @ (np.abs(rcf.SUPPORT) >= g) for g in (2, 3)}
    out['p2'], out['p3'] = tail[2].round(6), tail[3].round(6)
    out['u2'] = (dists['M'] @ (np.abs(rcf.SUPPORT) >= 2)).round(6)
    bounds = nm.load_quintiles(nm.load(nm.ONE_X_TWO_VERSION))['boundaries']
    out['group'] = [nm.QUINTILE_LABELS.index(nm.quintile_label(x, bounds)) + 1 for x in tail[2]]

    picks, same = [], {}
    for quotes in 'CP':   # C: closing quotes, as the audit judged; P: quotes before the match, with the later close
        table = tables[quotes]
        table['fixtures']['match'] = table['fixtures'].fixture_key.map(number)
        at = table['fixtures'].match.to_numpy()
        ratings = {'A2': table['offers']}
        if quotes == 'C':
            ratings |= {n: rating_figures(dists[n][at], table, n) for n in ('C6S2', 'C6')}
            again = rating_figures(dists['A2'][at], table, 'A2')     # the same rows from the same grid
            same['A2 raw no-loss, largest gap'] = float(np.abs(again.r_nl - table['offers'].r_raw)[table['offers'].mkt.eq('AH')].max())
            today = table['offers'].loc[pt.today_lines(table['offers']) & table['offers'].mkt.eq('AH')]
            for name, offers in ratings.items():
                p, y = offers.r_nl.loc[today.index].clip(1e-6, 1 - 1e-6), 1 - today.lost
                loss = -(y * np.log(p) + (1 - y) * np.log(1 - p))
                out[f'nl_{name}'] = out.match.map(loss.groupby(at[today.fi]).mean()).round(7)
            loss = -((1 - today.lost) * np.log(today.c_nl) + today.lost * np.log(1 - today.c_nl))
            out['nl_market'] = out.match.map(loss.groupby(at[today.fi]).mean()).round(7)
        cfg = {'drift': None, 'fill': False}
        for name, offers in ratings.items():
            t = {**table, 'offers': offers}
            suffix = {'C': '', 'P': ' before'}[quotes] + ('' if name == 'A2' else f' {name}')
            picks.append(pick_rows(pt.chain(t, **cfg), table['fixtures'], 'master' + suffix))
            nominated = pt.nominate(offers, pt.FULL)
            picks.append(pick_rows(nominated.loc[nominated.in_value], table['fixtures'], 'research' + suffix))
            if name == 'A2':
                picks.append(pick_rows(nominated.loc[nominated.in_cagey], table['fixtures'], 'cagey' + suffix))
            if name == 'A2' and quotes == 'C':      # the older value rule's order: best chance of profit first
                nominated = pt.nominate(offers.assign(r_nl=offers.r_pp), pt.FULL)
                picks.append(pick_rows(nominated.loc[nominated.in_value], table['fixtures'], 'research by profit chance'))
    picks = pd.concat(picks, ignore_index=True)
    draws = pickle.load(open(cache / 'lucky_draws.pkl', 'rb'))[0]['master neither, no drift check']
    draws = draws.loc[draws.seed < LUCKY_SEEDS]
    offers, fx = tables['C']['offers'].loc[draws.pick], tables['C']['fixtures']
    lucky = pd.DataFrame({'seed': draws.seed.to_numpy(), 'match': fx.match.to_numpy()[offers.fi],
                          'line': offers.line.to_numpy(), 'price': offers.price.round(4).to_numpy(),
                          'p_market': (1 - offers.c_nl).round(6).to_numpy(), 'lost': offers.lost.to_numpy(),
                          'bet': draws.bet.to_numpy()})
    rows, _, _ = pickle.load(open(cache / 'europe_a2845b50e2880709.pkl', 'rb'))
    european = []
    for r in rows.values():
        ident = r['row']['identity']
        h = int(r['row']['home_goals']) - int(r['row']['away_goals'])
        one = {k: ident[k] for k in ('fixture_key', 'league', 'phase', 'week', 'date')}
        for name in ('CE3n', 'CE'):
            d = rcf.matrix_margins(r['grids'][name])
            one[f'll_{name}'] = round(float(settlement_losses(d[None], np.array([h]), every[:1]).mean()), 7)
        european.append(one)
    european = pd.DataFrame(european).sort_values(['date', 'fixture_key'], ignore_index=True)
    refuse_locked(out, VALIDATION_END)
    refuse_locked(european, EUROPEAN_END)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, frame in (('matches', out), ('picks', picks), ('lucky', lucky), ('european', european)):
        frame.to_csv(OUT / f'{name}.csv.gz', index=False, lineterminator='\n',
                     compression={'method': 'gzip', 'mtime': 0, 'compresslevel': 9})
    write('build.json', {'source_commit': tables['source_commit'], 'checks': same,
                         'matches': out.groupby('phase').size().to_dict(), 'european':
                         {f'{p} {c}': int(n) for (p, c), n in european.groupby(['phase', 'league']).size().items()},
                         'picks': picks.groupby('list').size().to_dict(), 'lucky_seeds': LUCKY_SEEDS})


EARLIER = {                                      # the audit's settings of each earlier rule (rule.md section 10)
    'until 22 Dec': {}, 'until 20 Dec': {'high': 2., 'minus_split': True},
    'until 15 Dec': {'high': 2., 'minus_split': True, 'fill_floor': None},
    'until 14 Dec': {'high': 2., 'minus_split': True, 'fill_floor': None, 'ah_only': False}}


def lucky_stand_in(master: pd.DataFrame) -> pd.DataFrame:
    """rule.md section 5's stand-in for a Lucky_Picks draw: each kickoff day's plus lines first, at most nine."""
    rows = master.assign(_plus=master.line <= 0).sort_values(['date', '_plus', 'p_market'], kind='stable')
    return rows.groupby('date', sort=False).head(9).drop(columns='_plus').reset_index(drop=True)


def earlier_rules(cache: Path) -> None:
    """The lists under the selection rules live between 28 November and 22 December 2026, on the closing quotes."""
    import pipeline_tightening as pt
    table = pickle.load(open(Path(cache) / 'tables.pkl', 'rb'))['C']
    matches = load('matches').set_index('fixture_key').match
    at = table['fixtures'].fixture_key.map(matches)
    rows = lambda name, x: pd.DataFrame({
        'list': name, 'match': at.to_numpy()[x.fi], 'line': x.line.to_numpy(), 'p_market': (1 - x.c_nl).round(6).to_numpy(),
        'lost': x.lost.to_numpy()})
    out = [rows(f'master {name}', chain) for name, cfg in EARLIER.items() for chain in [pt.chain(table, **cfg)]]
    for name in ('until 20 Dec', 'until 14 Dec'):
        nominated = pt.nominate(table['offers'], {**pt.FULL, **EARLIER[name]})
        out.append(rows(f'cagey {name}', nominated.loc[nominated.in_cagey]))
    draws = pickle.load(open(Path(cache) / 'lucky_draws.pkl', 'rb'))[0]['v10']
    out.append(rows('lucky until 22 Dec', table['offers'].loc[draws.loc[draws.seed.eq(0)].pick]))
    pd.concat(out, ignore_index=True).to_csv(OUT / 'rules.csv.gz', index=False, lineterminator='\n', compression={
        'method': 'gzip', 'mtime': 0, 'compresslevel': 9})


# ---------------------------------------------------------------------------------------------------------------------
# reading, and whole weeks resampled
# ---------------------------------------------------------------------------------------------------------------------

def load(name: str) -> pd.DataFrame:
    frame = pd.read_csv(OUT / f'{name}.csv.gz')
    if name in ('matches', 'european'):
        return refuse_locked(frame, EUROPEAN_END if name == 'european' else VALIDATION_END)
    matches = load('matches')[['match', 'league', 'phase', 'week', 'date']]
    return frame.merge(matches, on='match', validate='many_to_one').sort_values(
        [c for c in ('list', 'seed') if c in frame] + ['date', 'match'], kind='stable', ignore_index=True)


def interval(values, weeks) -> dict:
    """Mean of `values` with its week-resampled 95% interval and standard error."""
    values, weeks = np.asarray(values, float), np.asarray(weeks)
    keep = np.isfinite(values)
    _, code = np.unique(weeks[keep], return_inverse=True)
    n = code.max() + 1
    counts = np.random.default_rng(SEED).multinomial(n, np.full(n, 1 / n), size=SAMPLES).astype(float)
    top, size = np.bincount(code, values[keep], n), np.bincount(code, minlength=n).astype(float)
    means = (counts @ top) / (counts @ size)
    return {'value': values[keep].mean(), 'low': np.quantile(means, .025), 'high': np.quantile(means, .975),
            'se': means.std(ddof=1), 'n': int(keep.sum()), 'weeks': int(n)}


def by_phase(frame: pd.DataFrame, values) -> dict:
    values = np.asarray(values, float)
    out = {p: interval(values[frame.phase == p], frame.week[frame.phase == p]) for p in PHASES}
    return out | {'both': interval(values, frame.week)}


def variance_factor(gap, expected, weeks) -> float:
    """How much more the weekly lost-minus-predicted totals vary than independent picks would (at least 1)."""
    gap = np.asarray(gap, float)
    _, code = np.unique(np.asarray(weeks), return_inverse=True)
    total = np.bincount(code, gap - gap.mean())
    return max(1., float((total ** 2).sum() / np.sum(expected) * len(total) / (len(total) - 1)))


# ---------------------------------------------------------------------------------------------------------------------
# a: a trigger's whole life
# ---------------------------------------------------------------------------------------------------------------------

def low_path(blocks, draws, need: int, weeks: int) -> tuple:
    """(per life and week, the highest lower end of the live interval at that week's checks; per life, the first check's).
    One check after every match day once `need` matches or picks over `weeks` weeks are in."""
    import cagey_dpow2_trigger_check as cdt
    days = np.array([len(s) for s, _ in blocks])
    day_s, day_c = (np.array([np.pad(b[i].astype(float), (0, days.max() - len(b[i])), 'edge') for b in blocks])
                    for i in (0, 1))
    sums, counts = day_s[draws][:, :, -1], day_c[draws][:, :, -1]
    path, first = np.full(draws.shape, -np.inf), np.full(len(draws), np.nan)
    before = np.zeros(len(draws))
    for k in range(draws.shape[1]):
        week = draws[:, k]
        if k + 1 >= weeks:
            lives, day = np.nonzero((np.arange(days.max()) < days[week][:, None]) & (before[:, None] + day_c[week] >= need))
            if len(lives):
                s, c = sums[lives, :k + 1].copy(), counts[lives, :k + 1].copy()
                s[:, -1], c[:, -1] = day_s[week[lives], day], day_c[week[lives], day]
                low = cdt.lower_end(s, c)
                np.maximum.at(path[:, k], lives, low)
                new, at = np.unique(lives, return_index=True)
                unset = np.isnan(first[new])
                first[new[unset]] = low[at[unset]]
        before += counts[:, k]
    return path, first


def life_figures(path: np.ndarray, first: np.ndarray, scale: float, horizons=(6, 12, SEASON)) -> dict:
    """Share of lives that fire with no real difference, and the difference noticed in 80% of lives."""
    best = np.maximum.accumulate(path, axis=1)
    out = {'false_alarm_percent': {f'{h} weeks': 100 * float((best[:, h - 1] > 0).mean()) for h in horizons if h <= best.shape[1]},
           'false_alarm_first_check_percent': 100 * float((first[np.isfinite(first)] > 0).mean()),
           'detectable_over_life': -scale * float(np.quantile(best[:, -1], .2)),
           'detectable_first_check': -scale * float(np.quantile(first[np.isfinite(first)], .2))}
    return out


def thinned(frame: pd.DataFrame, per_week: int, copies: int = 30) -> list:
    """Week blocks of a rare kind of pick: `per_week` random picks of each week, many times over."""
    import cagey_dpow2_trigger_check as cdt
    rng, blocks = np.random.default_rng(SIM_SEED), []
    for _ in range(copies):
        keep = frame.assign(u=rng.random(len(frame))).sort_values('u').groupby('week').head(per_week)
        blocks += cdt.week_days(keep, 'x')
    return blocks


def life_job(job) -> tuple:
    name, frame, need, weeks, options = job
    import cagey_dpow2_trigger_check as cdt
    mean = float(frame.x.mean())
    frame = frame.assign(x=frame.x - mean)
    blocks = thinned(frame, options['per_week']) if 'per_week' in options else cdt.week_days(frame, 'x')
    draws = np.random.default_rng(SIM_SEED).integers(0, len(blocks), (LIVES, SEASON))
    path, first = low_path(blocks, draws, need, weeks)
    scale = options.get('scale', 1.)
    out = {**life_figures(path, first, scale), 'real_difference': scale * mean}
    # the trigger with the difference development and validation really show (positive: the live thing is worse)
    out['fires_with_real_difference_percent'] = 100 * float((path.max(axis=1) + mean > 0).mean())
    return name, out, path.max(axis=1), first


def european_blocks(e: pd.DataFrame, weeks: Sequence[Sequence[int]]) -> tuple:
    """(blocks, draws) for low_path: every life plays this season's calendar, `weeks` giving each week's matches per match
    day. The matches are whole past weeks drawn at random, put in a row and cut to the calendar."""
    rng = np.random.default_rng(SIM_SEED)
    groups = [g.to_numpy() for _, g in e.groupby('week').x]
    days = [n for week in weeks for n in week]
    cuts, ends = np.cumsum(days), np.cumsum([len(week) for week in weeks])
    blocks = []
    for _ in range(LIVES):
        values, chosen = 0, []
        while values < cuts[-1]:
            chosen.append(groups[rng.integers(len(groups))])
            values += len(chosen[-1])
        total = np.pad(np.cumsum(np.concatenate(chosen)), (1, 0))
        for i, end in enumerate(ends):
            start = ends[i - 1] if i else 0
            base = cuts[start - 1] if start else 0
            blocks.append((total[cuts[start:end]] - total[base], cuts[start:end] - base))
    return blocks, np.arange(len(blocks)).reshape(LIVES, len(weeks))


# UCL and UEL, first live week 24-26 Nov 2026: four league rounds (18 matches each), play-offs and round of 16 (16 a week),
# quarter-finals (8), semi-finals (4) and the two finals
CALENDAR = ((9, 9, 18),) * 3 + ((18, 18),) + ((4, 4, 8),) * 4 + ((2, 2, 4),) * 2 + ((1, 1, 2),) * 2 + ((1,), (1,))
NO_UEL_KNOCKOUTS = CALENDAR[:4] + ((4, 4),) * 4 + ((2, 2),) * 2 + ((1, 1),) * 2 + ((1,),)      # today's results source
LEAGUE_ROUNDS = ((9, 9),) * 4       # one competition alone, until the pooled check starts


def european_lives(e: pd.DataFrame) -> dict:
    """CE3n's checks on this season's calendar: today's trigger, one look at three sizes, and the warning per competition."""
    out = {}
    pooled = e.assign(x=e.x - e.x.mean())
    blocks, draws = european_blocks(pooled, CALENDAR)
    path, first = low_path(blocks, draws, 150, 3)
    out['today, checked after every match day from 150'] = life_figures(path, first, 1., (6, 12, len(CALENDAR)))
    past = abs(float(e.x.mean()))
    for need, calendar in ((150, CALENDAR), (200, CALENDAR), (234, CALENDAR), (189, NO_UEL_KNOCKOUTS)):
        blocks, draws = european_blocks(pooled, calendar)
        total, count = (np.array([b[i][-1] for b in blocks], float)[draws] for i in (0, 1))
        _, first = low_path(blocks, draws, need, 3)
        k = int((np.cumsum(count[0]) >= need).argmax()) + 1       # the same week in every life: one calendar
        mean = total[:, :k].sum(axis=1) / count[:, :k].sum(axis=1)
        error = np.sqrt(((total[:, :k] - mean[:, None] * count[:, :k]) ** 2).sum(axis=1) * k / (k - 1)) / count[:, :k].sum(axis=1)
        line = float(np.ceil(20 * np.quantile(mean / error, .95) - 1e-9) / 20)
        out[f'one look at {need}'] = {
            'weeks': k, 'false_alarm_percent': 100 * float((first > 0).mean()), 'detectable': -float(np.quantile(first, .2)),
            'fires_if_really_worse_by_its_past_gain_percent': 100 * float((first + past > 0).mean()),
            'with a boundary set by simulation': {
                'standard_errors': line, 'false_alarm_percent': 100 * float((mean / error > line).mean()),
                'detectable': float(np.quantile(line * error - mean, .8)),
                'fires_if_really_worse_by_its_past_gain_percent': 100 * float(((mean + past) / error > line).mean()),
                'fires_if_as_good_as_in_the_past_percent': 100 * float(((mean - past) / error > line).mean())}}
    one = e.loc[e.league.eq('UEL')]
    path, first = low_path(*european_blocks(one.assign(x=one.x - one.x.mean()), LEAGUE_ROUNDS), 1, 1)
    out['warning, one competition alone'] = {'false_alarm_percent': 100 * float((path.max(axis=1) > 0).mean())}
    return out


def trigger_frames() -> dict:
    """Per trigger: match or pick values (live thing minus what it would return to; above zero = live is worse)."""
    m, p = load('matches'), load('picks')
    base = ['week', 'date', 'phase', 'match']
    lists = {k: g.set_index('match') for k, g in p.groupby('list')}
    research, by_profit = lists['research'], lists['research by profit chance']
    loss2 = {k: np.where(m.margin.abs() >= 2, -np.log(m[k]), -np.log(1 - m[k])) for k in ('p2', 'u2')}
    master, cagey = lists['master'].reset_index(), lists['cagey'].reset_index()
    c6 = m.dropna(subset=['nl_C6S2', 'nl_C6'])
    swap = lambda a, b: a.reset_index()[base].assign(x=(a.lost - b.lost.reindex(a.index)).to_numpy())
    return {
        'v5 against v4': (m[base].assign(x=m.ll_A2 - m.ll_C), 150, 3, {}),
        'v5 against v4 (lines near the main line)': (m[base].assign(x=m.near_A2 - m.near_C), 150, 3, {}),
        'C6S2 against C6 (a) list no-loss': (swap(lists['research C6S2'], lists['research C6']), 150, 3, {'scale': 100.}),
        'C6S2 against C6 (b) log loss': (c6[base].assign(x=c6.nl_C6S2 - c6.nl_C6), 150, 3, {}),
        'No-loss rule against v3': (swap(research, by_profit), 150, 3, {'scale': 100.}),
        'Correction review': (m[base].assign(x=loss2['p2'] - loss2['u2']), 200, 1, {}),
        'Cagey tier review': (cagey[base].assign(x=-cagey.ret), 50, 1, {'per_week': 3, 'scale': 100.}),
        'Totals-line fallback': (master[base].assign(x=master.lost - master.p_market), 50, 1, {'per_week': 9, 'scale': 100.}),
    }


def stage_a(workers: int) -> dict:
    frames = trigger_frames()
    out, runs = {'lives': LIVES, 'season_weeks': SEASON, 'triggers': {}, 'evidence': {}}, {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for name, figures, best, first in pool.map(life_job, [(k, *v) for k, v in frames.items()]):
            out['triggers'][name], runs[name] = figures, (best, first)
    a, b = (runs[f'C6S2 against C6 ({x}'] for x in ('a) list no-loss', 'b) log loss'))
    out['triggers']['C6S2 against C6 (either)'] = {'false_alarm_percent': {f'{SEASON} weeks': 100 * float(
        ((a[0] > 0) | (b[0] > 0)).mean())}, 'false_alarm_first_check_percent': 100 * float(((a[1] > 0) | (b[1] > 0)).mean())}
    for name, (frame, _, _, options) in frames.items():
        scale = options.get('scale', 1.)
        out['evidence'][name] = {k: {x: (scale * y if x in ('value', 'low', 'high', 'se') else y) for x, y in v.items()}
                                 for k, v in by_phase(frame, frame.x).items()}
    e = load('european')
    out['european'] = european_lives(e.assign(x=e.ll_CE3n - e.ll_CE))
    p = load('picks')
    out['stop_review'] = {}
    for name in ('research before', 'cagey before', 'master before'):
        part = p.loc[p.list.eq(name)].dropna(subset=['clv_fair'])
        out['stop_review'][name] = {**{k: {x: 100 * y if x not in ('n', 'weeks') else y for x, y in
                                           interval(part[k], part.week).items()} for k in ('clv_fair', 'clv_raw')},
                                    'fires_at_100_picks_percent': first_mean_below(part, 'clv_fair', 100)}
    write('results_a.json', out)
    return out


def first_mean_below(part: pd.DataFrame, column: str, need: int) -> float:
    """Share of simulated lives whose mean is below zero at the first check with `need` picks."""
    groups = [g.to_numpy() for _, g in part.groupby('week')[column]]
    rng, below = np.random.default_rng(SIM_SEED), 0
    for _ in range(LIVES):
        values = np.concatenate([groups[i] for i in rng.integers(0, len(groups), 12)])
        below += values[:need].mean() < 0
    return 100 * below / LIVES


# ---------------------------------------------------------------------------------------------------------------------
# b1: lost picks against predicted lost picks
# ---------------------------------------------------------------------------------------------------------------------

def designs(unit: float) -> dict:
    """{design: (check sizes, picks looked back on, or None for all)}; `unit` 1 for the master, 0.5 for Lucky_Picks."""
    step = int(100 * unit)
    return {'D1': (step * np.arange(1, 41), None), 'D2': (step * np.arange(2, 41), 2 * step),
            'D3': ((np.array([150, 300, 600, 1200]) * unit).astype(int), None)}


def z_at(gap: np.ndarray, var: np.ndarray, sizes, back: Optional[int], factor: float) -> np.ndarray:
    """z at each check size along each row (cumulative sums with a leading zero); -inf where the row is too short."""
    out = np.full((len(gap), len(sizes)), -np.inf)
    for j, n in enumerate(sizes):
        if n < gap.shape[1]:
            start = 0 if back is None else n - back
            out[:, j] = (gap[:, n] - gap[:, start]) / np.sqrt(factor * (var[:, n] - var[:, start]))
    return out


class Seasons:
    """Simulated seasons of whole weeks, one row of picks each. `parts`: one or more versions of the same weeks (draws)."""

    def __init__(self, parts: Sequence[pd.DataFrame], runs: int = LIVES, length: int = SEASON):
        rng = np.random.default_rng(SIM_SEED)
        self.rng, blocks = rng, []
        for part in parts:
            lost, p = part.lost.to_numpy(float), part.p_market.to_numpy(float)
            blocks.append([(lost[i], p[i]) for i in part.reset_index(drop=True).groupby('week').indices.values()])
        frame = pd.concat(parts)
        self.gap = float((frame.lost - frame.p_market).mean())
        self.lost_rate, self.predicted = float(frame.lost.mean()), float(frame.p_market.mean())
        rows, sizes = [], np.zeros((runs, length), int)
        for r in range(runs):
            weeks = blocks[rng.integers(len(blocks))]
            chosen = [weeks[i] for i in rng.integers(0, len(weeks), length)]
            sizes[r] = [len(x) for x, _ in chosen]
            rows.append((np.concatenate([x for x, _ in chosen]), np.concatenate([x for _, x in chosen])))
        width = max(len(x) for x, _ in rows)
        self.lost = np.array([np.pad(x, (0, width - len(x)), constant_values=np.nan) for x, _ in rows])
        self.p = np.array([np.pad(x, (0, width - len(x)), constant_values=np.nan) for _, x in rows])
        self.weeks = np.cumsum(sizes, axis=1)
        self.var = self._cumulative(self.p * (1 - self.p))
        self.draw = rng.random(self.p.shape)

    @staticmethod
    def _cumulative(x: np.ndarray) -> np.ndarray:
        """Running totals with a leading zero; missing past the season's last pick."""
        return np.pad(np.cumsum(x, axis=1), ((0, 0), (1, 0)))

    def null(self, kind: str) -> np.ndarray:
        if kind == 'ratings':      # results drawn from the ratings, every pick on its own
            return self._cumulative(np.where(np.isnan(self.p), np.nan, self.draw < self.p) - self.p)
        return self._cumulative(self.lost - self.p - self.gap)   # real weeks, mean gap removed

    def fault(self, points: float, after: int = 0) -> np.ndarray:
        """Real weeks; from pick `after` on, not-lost picks turned into lost ones until the rate is `points` over the rating."""
        turn = (self.predicted + points - self.lost_rate) / (1 - self.lost_rate)
        lost = np.where((self.lost == 0) & (self.draw < turn), 1., self.lost)
        gap = np.where(np.arange(self.p.shape[1]) < after, self.lost - self.p - self.gap, lost - self.p)
        return self._cumulative(gap)

    def noticed(self, cumulative: np.ndarray, design: tuple, factor: float, boundary: float, after: int = 0) -> dict:
        """Share of seasons that notice the fault, with the median picks and weeks from its start (None: under half do)."""
        sizes, back = design
        z = np.nan_to_num(z_at(cumulative, self.var, sizes, back, factor), nan=-np.inf)
        hit = z > boundary
        early = (hit & (sizes <= after)).any(axis=1)
        hit = hit[~early] & (sizes > after)
        found = hit.any(axis=1)
        picks = np.where(found, sizes[hit.argmax(axis=1)], 10 ** 9) - after
        week = lambda n: (self.weeks[~early] < n[:, None]).sum(axis=1) + 1
        middle = float(np.median(picks))
        weeks = week(np.where(found, picks + after, 0)) - (week(np.full(len(picks), after)) if after else 0)
        return {'share_percent': 100 * float(found.mean()), 'median_picks': None if middle > 10 ** 8 else middle,
                'median_weeks': None if middle > 10 ** 8 else float(np.median(np.where(found, weeks, 10 ** 6)))}


def alarm(parts: Sequence[pd.DataFrame], unit: float, late: int) -> dict:
    """Every design's boundary (5% of development seasons) and how fast it notices a fault; the choice by rule.md."""
    dev = [x.loc[x.phase.eq('development')] for x in parts]
    seasons = Seasons(dev)
    factor = float(np.mean([variance_factor(x.lost - x.p_market, x.p_market * (1 - x.p_market), x.week) for x in dev]))
    out = {'variance_factor': factor, 'picks_a_season': float(np.mean(seasons.weeks[:, -1])),
           'lost_per_100': 100 * seasons.lost_rate, 'predicted_per_100': 100 * seasons.predicted, 'designs': {}}
    nulls = {k: seasons.null(k) for k in ('ratings', 'real weeks')}
    faults = {(points, after): seasons.fault(points / 100, after) for points in (5, 10) for after in (0, late)}
    for name, design in designs(unit).items():
        best = {k: np.nan_to_num(z_at(c, seasons.var, *design, factor), nan=-np.inf).max(axis=1) for k, c in nulls.items()}
        exact = max(float(np.quantile(b, .95)) for b in best.values())
        boundary = float(np.ceil(exact * 20 - 1e-9) / 20)
        found = {f'{points} points, {"from the start" if not after else f"after {after} picks"}':
                 seasons.noticed(c, design, factor, boundary, after) for (points, after), c in faults.items()}
        medians = [found[k]['median_picks'] for k in found if k.startswith('5 points')]
        out['designs'][name] = {'boundary': boundary, 'boundary_before_rounding': exact,
                                'false_alarm_percent': {k: 100 * float((b > boundary).mean()) for k, b in best.items()},
                                'noticed': found, 'mean_median_picks': None if None in medians else float(np.mean(medians)),
                                'history': history(parts, design, factor, boundary)}
    able = {k: v['mean_median_picks'] for k, v in out['designs'].items() if v['mean_median_picks'] is not None}
    quickest = min(able.values()) if able else None
    out['chosen'] = next((k for k in ('D3', 'D1', 'D2') if k in able and able[k] <= 1.1 * quickest), None)
    if out['chosen']:
        out['history'] = out['designs'][out['chosen']]['history']
    return out


def season_of(dates) -> np.ndarray:
    dates = pd.to_datetime(pd.Series(np.asarray(dates)))
    start = dates.dt.year - (dates.dt.month < 8)
    return (start.astype(str) + '/' + ((start + 1) % 100).astype(str).str.zfill(2)).to_numpy()


def history(parts, design, factor, boundary) -> dict:
    """One design on the real results, one season at a time."""
    sizes, back = design
    out = {}
    for season in np.unique(season_of(parts[0].date)):
        highest, count, lost, predicted = [], [], [], []
        for part in parts:
            x = part.loc[season_of(part.date) == season]
            gap = np.pad(np.cumsum(x.lost - x.p_market), (1, 0))[None]
            var = np.pad(np.cumsum(x.p_market * (1 - x.p_market)), (1, 0))[None]
            highest.append(float(z_at(gap, var, sizes, back, factor).max()))
            count.append(len(x)), lost.append(100 * x.lost.mean()), predicted.append(100 * x.p_market.mean())
        out[season] = {'picks': float(np.mean(count)), 'lost_per_100': float(np.mean(lost)),
                       'predicted_per_100': float(np.mean(predicted)), 'highest_z': float(np.max(highest)),
                       'fires': bool(np.max(highest) > boundary)}
    return out


# ---------------------------------------------------------------------------------------------------------------------
# b2 to b6
# ---------------------------------------------------------------------------------------------------------------------

POWER = 1.959964 + .841621      # a two-sided 5% test that finds the difference 80% of the time


def a2_review(m: pd.DataFrame, p: pd.DataFrame) -> dict:
    out = {'log_loss': {}, 'lists': {}, 'review': {}}
    m = m.dropna(subset=['nl_A2'])
    for a, b in (('A2', 'C6S2'), ('A2', 'C6'), ('C6S2', 'C6')):
        out['log_loss'][f'{a} minus {b}'] = by_phase(m, m[f'nl_{a}'] - m[f'nl_{b}'])
    for name in ('research', 'master'):
        for model in RATINGS:
            part = p.loc[p.list.eq(name + ('' if model == 'A2' else f' {model}'))]
            rated = part.p_research if name == 'research' else part.p_market
            out['lists'][f'{name} with {model}'] = {
                phase: {'picks': int(len(x)), 'lost_per_100': 100 * x.lost.mean(),
                        'predicted_by_its_own_rating_per_100': 100 * rated[x.index].mean(),
                        'gap': {k: 100 * v if k in ('value', 'low', 'high', 'se') else v for k, v in
                                interval(x.lost - rated[x.index], x.week).items()}}
                for phase, x in part.groupby('phase')}
    part = p.loc[p.list.eq('research')]
    gap = part.lost - part.p_research
    dev = part.phase.eq('development')
    factor = variance_factor(gap[dev], (part.p_research * (1 - part.p_research))[dev], part.week[dev])
    spread = float(np.sqrt(factor * (part.p_research * (1 - part.p_research)).mean()))
    bad = max(out['lists']['research with C6S2'][x]['gap']['value'] for x in PHASES)
    ll = by_phase(m, m.nl_A2 - m.nl_C6S2)['both']
    out['review'] = {'variance_factor': factor, 'bad_case_points': bad, 'sizes': {
        n: {'detectable_points': 100 * POWER * spread / n ** .5,
            'notices_bad_case_percent': 100 * float(norm_sf(1.959964 - bad / (100 * spread / n ** .5))),
            'notices_5_points_percent': 100 * float(norm_sf(1.959964 - 5 / (100 * spread / n ** .5))),
            'detectable_log_loss_on_as_many_matches': POWER * ll['se'] * (ll['n'] / n) ** .5}
        for n in (300, 450, 600, 900, 1200)}}
    for weeks in (6, 12):
        out['review'][f'one look, at least {weeks} weeks'] = one_look(part.assign(x=gap), (300, 450, 600, 900, 1200), weeks)
    return out


def norm_sf(x: float) -> float:
    from statistics import NormalDist
    return 1 - NormalDist().cdf(x)


def one_look(frame: pd.DataFrame, sizes: Sequence[int], weeks: int, per_week: Optional[int] = None) -> dict:
    """False alarm of a single look at each size: the week-resampled interval entirely above zero, no real difference."""
    import cagey_dpow2_trigger_check as cdt
    frame = frame.assign(x=frame.x - frame.x.mean())
    blocks = thinned(frame, per_week) if per_week else cdt.week_days(frame, 'x')
    draws = np.random.default_rng(SIM_SEED).integers(0, len(blocks), (4 * LIVES, SEASON))
    total = np.array([[s[-1], c[-1]] for s, c in blocks], float)
    out = {}
    for need in sizes:
        done = np.cumsum(total[draws][:, :, 1], axis=1) >= need
        last = np.maximum(done.argmax(axis=1), weeks - 1)
        lows = []
        for k in np.unique(last):
            rows = draws[last == k][:, :k + 1]
            lows.append(cdt.lower_end(total[rows][:, :, 0], total[rows][:, :, 1]))
        lows = np.concatenate(lows)
        out[need] = {'false_alarm_percent': 100 * float((lows > 0).mean()), 'detectable': -float(np.quantile(lows, .2)),
                     'median_weeks': float(np.median(last + 1))}
    return out


def stop_review(p: pd.DataFrame) -> dict:
    """Raw closing-line value against zero at 300, 600 and 1,200 picks with a close."""
    sizes, out = (300, 600, 1200), {}
    for name in ('research before', 'cagey before', 'master before'):
        part = p.loc[p.list.eq(name)].dropna(subset=['clv_raw'])
        groups = [g.to_numpy() for _, g in part.groupby('week').clv_raw]
        total, count = np.array([g.sum() for g in groups]), np.array([len(g) for g in groups], float)
        mean = float(part.clv_raw.mean())
        rng = np.random.default_rng(SIM_SEED)
        draws = rng.integers(0, len(groups), (2 * LIVES, SEASON))
        s, c = np.cumsum(total[draws] - mean * count[draws], axis=1), np.cumsum(count[draws], axis=1)
        z, means = np.full((len(draws), 3), np.inf), np.full((len(draws), 3), np.inf)
        errors = np.full((len(draws), 3), np.nan)
        for j, n in enumerate(sizes):
            last = np.where(c[:, -1] >= n, (c >= n).argmax(axis=1), -1)
            for k in np.unique(last[last >= 2]):
                at = np.flatnonzero(last == k)
                m = s[at, k] / c[at, k]
                values = total[draws[at, :k + 1]] - mean * count[draws[at, :k + 1]] - m[:, None] * count[draws[at, :k + 1]]
                se = np.sqrt((values ** 2).sum(axis=1) * (k + 1) / k) / c[at, k]
                z[at, j], means[at, j], errors[at, j] = m / se, m, se
        boundary = float(np.ceil(-20 * np.quantile(z.min(axis=1), .05) - 1e-9) / 20)

        def fires(shift):
            return float((((means + shift) / errors < -boundary) & (means + shift <= -.005)).any(axis=1).mean())
        grid = np.arange(0, 301) / 1e4
        power = np.array([fires(-x) for x in grid])
        out[name] = {'boundary': boundary, 'false_alarm_percent': 100 * fires(0.),
                     'drift_noticed_in_80_percent_of_seasons': 100 * float(grid[(power >= .8).argmax()]) if (power >= .8).any() else None,
                     'notices_1_percent_drift': 100 * fires(-.01), 'fires_with_real_drift_percent': 100 * fires(mean),
                     'raw_clv': {k: 100 * v if k in ('value', 'low', 'high', 'se') else v
                                 for k, v in interval(part.clv_raw, part.week).items()},
                     'picks_a_week': float(count.mean())}
    return out


def overlaps(p: pd.DataFrame) -> dict:
    """The share of each list's picks that another list holds too."""
    keys = {k: set(zip(g.match, g.side, g.line)) for k, g in p.groupby('list')}
    lists = ('master', 'cagey', 'research')
    return {a: {b: 100 * len(keys[a] & keys[b]) / len(keys[a]) for b in lists if b != a} for a in lists}


def comparisons(master_factor: float, lucky_factor: float, base: Mapping) -> dict:
    """What a review of no-loss rates can show: standard error, smallest difference (80%), and the sizes needed."""
    out = {}
    for name, (rate, factor, first, second) in {
            'Lucky tier (150 and 150)': (base['lucky'], lucky_factor, 150, 150),
            'Lucky plus-line (150 and 150)': (base['lucky'], lucky_factor, 150, 150),
            'Championship (50 against its rating)': (base['master'], master_factor, 50, None),
            'Totals-line fallback (50 against its rating)': (base['master'], master_factor, 50, None),
            'A2 calibration (150 against its rating)': (base['research'], master_factor, 150, None)}.items():
        variance = factor * rate * (1 - rate)
        se = np.sqrt(variance * (1 / first + (1 / second if second else 0)))
        groups = 2 if second else 1
        out[name] = {'lost_rate': rate, 'se_points': 100 * se, 'smallest_difference_points': 100 * POWER * se,
                     'wrong_way_round_percent_if_5_points': 100 * norm_sf(.05 / se),
                     'looks_5_points_apart_by_chance_percent': 200 * norm_sf(.05 / se),
                     'size_for_5_points': int(np.ceil(groups * variance * (POWER / .05) ** 2)),
                     'size_for_8_points': int(np.ceil(groups * variance * (POWER / .08) ** 2)),
                     'groups': groups}
    return out


def together(lists: Mapping[str, list], alarms: Mapping, units: Mapping) -> dict:
    """False alarms of the chosen alarms on the same simulated seasons (real development weeks, mean gaps removed)."""
    names = sorted({w for parts in lists.values() for w in parts[0].loc[parts[0].phase.eq('development'), 'week']})
    rng = np.random.default_rng(SIM_SEED)
    draws, version = rng.integers(0, len(names), (LIVES, SEASON)), rng.integers(0, 1 << 30, LIVES)
    fired = {}
    for name, parts in lists.items():
        chosen, factor = alarms[name]['chosen'], alarms[name]['variance_factor']
        design, boundary = designs(units[name])[chosen], alarms[name]['designs'][chosen]['boundary']
        weeks = []
        for part in parts:
            part = part.loc[part.phase.eq('development')]
            shift = (part.lost - part.p_market).mean()
            by_week = {k: (g.lost.to_numpy() - g.p_market.to_numpy() - shift, (g.p_market * (1 - g.p_market)).to_numpy())
                       for k, g in part.groupby('week')}
            weeks.append([by_week.get(w, (np.zeros(0), np.zeros(0))) for w in names])
        hit = np.zeros(LIVES, bool)
        for life in range(LIVES):
            rows = [weeks[version[life] % len(weeks)][i] for i in draws[life]]
            gap, var = (np.pad(np.cumsum(np.concatenate([r[j] for r in rows])), (1, 0))[None] for j in (0, 1))
            hit[life] = z_at(gap, var, *design, factor).max() > boundary
        fired[name] = hit
    out = {name: 100 * float(hit.mean()) for name, hit in fired.items()}
    return out | {'master or lucky': 100 * float((fired['master'] | fired['lucky']).mean()),
                  'any': 100 * float(np.any(list(fired.values()), axis=0).mean())}


def carried(versions: Sequence[pd.DataFrame], today: Sequence[pd.DataFrame], unit: float, chosen: str, factor: float,
            boundary: float, late: int) -> dict:
    """One alarm whose count runs on while the list's selection rule changes (rule.md section 10). `versions`: the
    list under each rule, on the same weeks, today's first; `today`: every draw of today's list. The line is raised
    when a false-alarm rate is above 5%, and the speed is given with the line that results."""
    design = designs(unit)[chosen]
    dev = [x.loc[x.phase.eq('development')] for x in versions]
    names = sorted(set.intersection(*(set(x.week) for x in dev)))
    rng = np.random.default_rng(SIM_SEED)
    gaps, blocks = [float((x.lost - x.p_market).mean()) for x in dev], []
    for x in dev:
        groups = x.reset_index(drop=True).groupby('week').indices
        lost, p = x.lost.to_numpy(float), x.p_market.to_numpy(float)
        blocks.append([(lost[groups[w]], p[groups[w]]) for w in names])
    drawn = rng.integers(0, len(names), (LIVES, SEASON))
    week = np.arange(SEASON)
    change = rng.integers(5, 36, LIVES)
    order = np.array([rng.permutation(len(dev))[:2] for _ in range(LIVES)])
    plans = {'no change': np.zeros((LIVES, SEASON), int),
             'one change': np.where(week < change[:, None], order[:, :1], order[:, 1:]),
             'a change every five weeks': np.repeat(rng.integers(0, len(dev), (LIVES, SEASON // 5)), 5, axis=1)}
    turn = [(float(x.p_market.mean()) + .05 - float(x.lost.mean())) / (1 - float(x.lost.mean())) for x in dev]

    def checks(gap, var):
        return z_at(np.pad(np.cumsum(gap), (1, 0))[None], np.pad(np.cumsum(var), (1, 0))[None], *design, factor)[0]

    def first(z, weeks, line):
        """The week of the first check above the line, or nothing."""
        hit = np.flatnonzero(z > line)
        return None if not len(hit) else int(weeks[design[0][hit[0]] - 1]) + 1
    highest = {(name, kind): np.empty(LIVES) for name in plans for kind in ('ratings', 'real weeks')}
    faulty = {}
    for name, plan in plans.items():
        for life in range(LIVES):
            picked = [blocks[v][i] for v, i in zip(plan[life], drawn[life])]
            lost, p = (np.concatenate([c[j] for c in picked]) for j in (0, 1))
            sizes = [len(c[0]) for c in picked]
            version, weeks, draw = np.repeat(plan[life], sizes), np.repeat(week, sizes), rng.random(len(p))
            var = p * (1 - p)
            highest[name, 'ratings'][life] = checks((draw < p) - p, var).max()
            highest[name, 'real weeks'][life] = checks(lost - p - np.take(gaps, version), var).max()
            if name == 'no change':
                continue
            worse = np.where((lost == 0) & (draw < np.take(turn, version)), 1., lost) - p     # 5 extra lost per 100
            parts = np.searchsorted(np.flatnonzero(np.diff(plan[life])) + 1, weeks, side='right')
            faulty.setdefault(name, []).append((
                [(checks(worse, var), weeks)],
                [(checks(worse[parts == k], var[parts == k]), weeks[parts == k]) for k in range(parts.max() + 1)]))
    needed = max(float(np.quantile(z, .95)) for z in highest.values())
    line = max(boundary, float(np.ceil(needed * 20 - 1e-9) / 20))
    out = {name: {'false_alarm_percent': {kind: {'line %.2f' % x: 100 * float((highest[name, kind] > x).mean())
                                                 for x in sorted({boundary, line})} for kind in ('ratings', 'real weeks')}}
           for name in plans}
    for name, lives in faulty.items():
        out[name]['notices_5_points'] = {}
        for k, how in enumerate(('carried on', 'restarted')):
            found = [next((w for z, weeks in life[k] for w in [first(z, weeks, line)] if w is not None), 999) for life in lives]
            out[name]['notices_5_points'][how] = {'share_percent': 100 * float(np.mean(np.array(found) < 999)),
                                                  'median_weeks': float(np.median(found))}
    seasons = Seasons([x.loc[x.phase.eq('development')] for x in today])
    speed = {f'{points} points, {"from the start" if not after else f"after {after} picks"}':
             seasons.noticed(seasons.fault(points / 100, after), design, factor, line, after)
             for points in (5, 10) for after in (0, late)}
    # the real seasons: today's rule, each earlier one alone, and a change made at every week, either way round
    alone = [{season: x['highest_z'] for season, x in history([v], design, factor, line).items()} for v in versions]
    real = {}
    for season in np.unique(season_of(versions[0].date)):
        of, best = [], []
        for x in versions:
            x = x.loc[season_of(x.date) == season].sort_values(['date', 'match'], kind='stable')
            of.append((x.week.to_numpy(str), (x.lost - x.p_market).to_numpy(), (x.p_market * (1 - x.p_market)).to_numpy()))
        for a, b in permutations(of, 2):
            for cut in np.unique(np.concatenate([a[0], b[0]]))[1:]:
                i, j = np.searchsorted(a[0], cut), np.searchsorted(b[0], cut)
                best.append(float(checks(*(np.concatenate([a[k][:i], b[k][j:]]) for k in (1, 2))).max()))
        real[season] = {'each_rule_alone': [x.get(season) for x in alone], 'changes_tried': len(best), 'highest_z': max(best),
                        'fires_percent': 100 * float(np.mean(np.array(best) > line))}
    return {'line_before': boundary, 'line': line, 'line_needed': needed, 'factor': factor, 'seasons': out, 'speed': speed,
            'factor_of_each_rule': [variance_factor(x.lost - x.p_market, x.p_market * (1 - x.p_market), x.week) for x in dev],
            'today_quiet': history(today, design, factor, line), 'real_seasons': real}


def carry_job(job):
    return job[0], carried(*job[1:])


CHOSEN = {'master': ('D1', 1.), 'lucky': ('D1', .5), 'cagey': ('D2', 2.5)}      # rules 1 to 3 as Paul chose them


def rule_versions() -> dict:
    """{list: its picks under today's rule, then under each earlier one}."""
    p, lucky = load('picks'), load('lucky')
    old = {k: g.reset_index(drop=True) for k, g in load('rules').groupby('list')}
    return {'master': [p.loc[p.list.eq('master')], *(old[f'master {k}'] for k in EARLIER)],
            'lucky': [lucky.loc[lucky.seed.eq(0)], old['lucky until 22 Dec'], lucky_stand_in(old['master until 20 Dec'])],
            'cagey': [p.loc[p.list.eq('cagey')], old['cagey until 20 Dec'], old['cagey until 14 Dec']]}


def lost_that_fire(rows: pd.DataFrame, picks: int, factor: float, line: float) -> dict:
    """The predicted lost picks among `picks` average ones, and the smallest number lost that is above the line."""
    predicted, var = picks * rows.p_market.mean(), picks * (rows.p_market * (1 - rows.p_market)).mean()
    return {'predicted': float(predicted), 'lost': int(np.floor(predicted + line * np.sqrt(factor * var))) + 1}


def stage_carry(workers: int) -> dict:
    """The false alarms of rules 1 to 3 when a change of selection rule does not restart the count (rule.md section 10)."""
    versions, lucky = rule_versions(), load('lucky')
    today = {k: [g for _, g in lucky.groupby('seed')] if k == 'lucky' else v[:1] for k, v in versions.items()}
    saved = json.loads((OUT / 'results_b.json').read_text(encoding='utf-8'))['b1']
    jobs = [(name, versions[name], today[name], unit, chosen, saved[name]['variance_factor'],
             saved[name]['designs'][chosen]['boundary'], int(500 * unit)) for name, (chosen, unit) in CHOSEN.items()]
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
        out = dict(pool.map(carry_job, jobs))
    final = {name: {'chosen': chosen, 'variance_factor': out[name]['factor'], 'designs': {chosen: {'boundary': out[name]['line']}}}
             for name, (chosen, _) in CHOSEN.items()}
    for name, sizes in (('master', (100, 200, 300)), ('lucky', (50, 100, 200)), ('cagey', (500,))):
        dev = pd.concat(x.loc[x.phase.eq('development')] for x in today[name])
        out[name]['lost_that_fire_it'] = {n: lost_that_fire(dev, n, out[name]['factor'], out[name]['line']) for n in sizes}
    out['together_percent'] = together(today, final, {k: unit for k, (_, unit) in CHOSEN.items()})
    for name, parts in versions.items():
        out[name]['lost_and_predicted_per_100'] = [[100 * x.lost.mean(), 100 * x.p_market.mean()] for x in (
            v.loc[v.phase.eq('development')] for v in parts)]
    write('results_carry.json', out)
    return out


def single_reviews(m: pd.DataFrame, p: pd.DataFrame) -> dict:
    """One look, judged once, for the reviews that are rechecked at every report today or come due with no answer."""
    frames = trigger_frames()
    master = p.loc[p.list.eq('master')].assign(x=lambda f: f.lost - f.p_market)
    championship = master.loc[master.league.eq(CHAMPIONSHIP)]
    points = lambda found: {n: {**v, 'detectable': 100 * v['detectable']} for n, v in found.items()}
    return {'correction against none, 600 matches and 12 weeks': one_look(frames['Correction review'][0], (600,), 12),
            'research against v4, 600 matches and 12 weeks': one_look(frames['v5 against v4'][0], (600,), 12),
            'goals line stand-in, 200 picks at 9 a week, 12 weeks (points)': points(one_look(master, (200,), 12, 9)),
            'Championship, 200 master picks, 12 weeks (points)': points(one_look(championship, (200,), 12)),
            'Championship master picks a week': len(championship) / championship.week.nunique(),
            'master plus-line share_percent': 100 * float((master.line > 0).mean())}


def alarm_job(job):
    return job[0], alarm(*job[1:])


def stage_b(workers: int) -> dict:
    m, p, lucky, e = load('matches'), load('picks'), load('lucky'), load('european')
    lists = {k: g.reset_index(drop=True) for k, g in p.groupby('list')}
    draws = [g.reset_index(drop=True) for _, g in lucky.groupby('seed')]
    ratio = len(lists['cagey']) / len(lists['master'])
    units = {'master': 1., 'lucky': .5, 'cagey': round(ratio * 2) / 2}      # the cagey tier's checks fall at the same times
    parts = {'master': [lists['master']], 'lucky': draws, 'cagey': [lists['cagey']]}
    jobs = [(name, parts[name], unit, int(500 * unit)) for name, unit in units.items()]
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
        alarms = dict(pool.map(alarm_job, jobs))
    ce = e.assign(x=e.ll_CE3n - e.ll_CE)
    rate = {k: float(x.lost.mean()) for k, x in (('master', lists['master']), ('lucky', lucky), ('research', lists['research']))}
    out = {'b1': alarms, 'b1_together_percent': together(parts, alarms, units),
           'b1_together_percent_master_every_100':
               together(parts, {**alarms, 'master': {**alarms['master'], 'chosen': 'D1'}}, units), 'b2': a2_review(m, p),
           'b3': {'evidence': by_phase(ce, ce.x),
               'by_competition': {c: by_phase(x, x.x) for c, x in ce.groupby('league')}},
           'single_reviews': single_reviews(m, p), 'b4': stop_review(p), 'overlap_percent': overlaps(p), 'b5_picks_ratio': ratio,
           'b6': comparisons(alarms['master']['variance_factor'], alarms['lucky']['variance_factor'], rate)}
    write('results_b.json', out)
    return out


# ---------------------------------------------------------------------------------------------------------------------
# c4: fewer big wins than predicted
# ---------------------------------------------------------------------------------------------------------------------

LIVE_GROUPS, LIVE_WINDOW, LIVE_SHORTFALL = (25, 64, 108, 172, 138), 507, .095     # correction monitoring, 22 Dec 2026


def stage_c4() -> dict:
    m = load('matches')
    m = m.loc[m.league != CHAMPIONSHIP].sort_values(['date', 'match'], ignore_index=True)
    wins = {2: (m.margin.abs() >= 2).to_numpy(float), 3: (m.margin.abs() >= 3).to_numpy(float)}
    one = np.eye(5)[m.group - 1]
    total = lambda x: np.pad(np.cumsum(x[:, None] * one, axis=0), ((1, 0), (0, 0)))
    window = lambda x: total(x)[LIVE_WINDOW:] - total(x)[:-LIVE_WINDOW]
    size = window(np.ones(len(m)))
    three = window(wins[3] - m.p3.to_numpy())
    open_two = window(wins[2] - m.p2.to_numpy())[:, 4] / size[:, 4]
    a, b = (three < 0).all(axis=1), open_two <= -LIVE_SHORTFALL
    out = {'windows': int(len(a)), 'windows_percent': {'a': 100 * a.mean(), 'b': 100 * b.mean(), 'c': 100 * (a & b).mean()},
           'apart_windows': int(len(m) // LIVE_WINDOW), 'by_group': {}}
    rng, runs = np.random.default_rng(SIM_SEED), 10000
    a, b, short, worst = np.ones(runs, bool), None, np.zeros(runs), np.full(runs, np.inf)
    for g, n in enumerate(LIVE_GROUPS, 1):
        part = m.loc[m.group == g, ['p2', 'p3']].to_numpy()
        p2, p3 = part[rng.integers(0, len(part), (runs, n))].transpose(2, 0, 1)
        u = rng.random((runs, n))
        a &= ((u < p3) - p3).sum(axis=1) < 0
        if g == 5:
            b = ((u < p2) - p2).mean(axis=1) <= -LIVE_SHORTFALL
        short += ((u < p2) - p2).sum(axis=1)
        for p in (p2, p3):
            worst = np.minimum(worst, ((u < p) - p).sum(axis=1) / np.sqrt((p * (1 - p)).sum(axis=1)))
        for goals in (2, 3):
            x = m.loc[m.group == g]
            out['by_group'][f'group {g}, wins by {goals}+'] = {
                phase: {'matches': int(len(y)), 'actual': 100 * wins[goals][y.index].mean(), 'forecast': 100 * y[f'p{goals}'].mean(),
                        'gap': {k: 100 * v if k in ('value', 'low', 'high', 'se') else v for k, v in
                                interval(wins[goals][y.index] - y[f'p{goals}'], y.week).items()}}
                for phase, y in x.groupby('phase')}
    out['perfect_forecast_percent'] = {'a': 100 * a.mean(), 'b': 100 * b.mean(), 'c': 100 * (a & b).mean()}
    # Added after the result above was seen: (b) was picked because it was the worst of ten figures, so how often is the worst
    # of the ten this bad, and how often is the shortfall of wins by two or more over all 507 matches this large?
    spread = np.sqrt(.544 * .456 / LIVE_GROUPS[4])
    live_short = sum(n * (x - y) for n, x, y in zip(LIVE_GROUPS, (.280, .281, .315, .378, .449), (.275, .314, .349, .405, .544)))
    every = np.pad(np.cumsum(wins[2] - m.p2.to_numpy()), (1, 0))
    rolling = every[LIVE_WINDOW:] - every[:-LIVE_WINDOW]
    out['added_later'] = {'worst_of_ten_this_bad_percent': 100 * float((worst <= -LIVE_SHORTFALL / spread).mean()),
                          'live_shortfall_wins_by_2': -live_short,
                          'perfect_forecast_shortfall_as_large_percent': 100 * float((short <= live_short).mean()),
                          'windows_shortfall_as_large_percent': 100 * float((rolling <= live_short).mean())}
    out['all_matches'] = {f'wins by {g}+': {k: {x: 100 * y if x in ('value', 'low', 'high', 'se') else y for x, y in v.items()}
                                            for k, v in by_phase(m, wins[g] - m[f'p{g}']).items()} for g in (2, 3)}
    write('results_c4.json', out)
    return out


# ---------------------------------------------------------------------------------------------------------------------
# check: every headline figure again, by other code
# ---------------------------------------------------------------------------------------------------------------------

def recompute() -> list:
    """(figure, saved, recomputed, tolerance): plain sums over the saved files, and small simulations with another seed."""
    import cagey_dpow2_trigger_check as cdt
    a, b, c = (json.loads((OUT / f'results_{x}.json').read_text(encoding='utf-8')) for x in ('a', 'b', 'c4'))
    m, p, lucky, e = load('matches'), load('picks'), load('lucky'), load('european')
    rows = []

    def add(name, saved, again, tolerance=1e-5):
        rows.append((name, float(saved), float(again), tolerance))
    for phase in PHASES:
        for name in ('master with A2', 'research with A2', 'research with C6S2', 'research with C6', 'master with C6S2',
                     'master with C6'):
            kind, model = name.split(' with ')
            x = p[(p.list == kind + ('' if model == 'A2' else f' {model}')) & (p.phase == phase)]
            saved, rating = b['b2']['lists'][name][phase], x.p_market if kind == 'master' else x.p_research
            add(f'{name}, {phase}: lost per 100', saved['lost_per_100'], 100 * x.lost.sum() / len(x))
            add(f'{name}, {phase}: predicted per 100', saved['predicted_by_its_own_rating_per_100'], 100 * rating.sum() / len(x))
        x = m[m.phase == phase].dropna(subset=['nl_A2'])
        for pair in ('A2 minus C6S2', 'C6S2 minus C6'):
            one, two = pair.split(' minus ')
            add(f'{pair} no-loss log loss, {phase}', b['b2']['log_loss'][pair][phase]['value'],
                (x[f'nl_{one}'].sum() - x[f'nl_{two}'].sum()) / len(x))
        x = m[m.phase == phase]
        add(f'A2 minus C log loss, {phase}', a['evidence']['v5 against v4'][phase]['value'], (x.ll_A2.sum() - x.ll_C.sum()) / len(x))
        x = e[e.phase == phase]
        add(f'CE3n minus CE log loss, {phase}', b['b3']['evidence'][phase]['value'], (x.ll_CE3n.sum() - x.ll_CE.sum()) / len(x))
    for name in ('research before', 'cagey before', 'master before'):
        x = p[p.list == name].clv_raw.dropna()
        add(f'{name}: raw closing-line value', b['b4'][name]['raw_clv']['value'], 100 * x.sum() / len(x))
    x = p[p.list == 'master']
    add('master picks also in the cagey tier', b['overlap_percent']['master']['cagey'], 100 * x.merge(
        p.loc[p.list == 'cagey', ['match', 'side', 'line']], on=['match', 'side', 'line']).shape[0] / len(x))
    # the alarms on the real seasons, pick by pick
    for name, design, unit in (('master', 'D3', 1.), ('master', 'D1', 1.), ('lucky', 'D1', .5), ('cagey', 'D2', 2.5)):
        found, factor = b['b1'][name]['designs'][design], b['b1'][name]['variance_factor']
        sizes, back = designs(unit)[design]
        for season, saved in found['history'].items():
            best = -np.inf
            for seed in (range(LUCKY_SEEDS) if name == 'lucky' else [0]):
                x = lucky[lucky.seed == seed] if name == 'lucky' else p[p.list == name]
                x = x[season_of(x.date) == season]
                for n in sizes:
                    if n <= len(x):
                        y = x.iloc[0 if back is None else n - back:n]
                        best = max(best, (y.lost.sum() - y.p_market.sum()) / np.sqrt(factor * (y.p_market * (1 - y.p_market)).sum()))
            add(f'{name} alarm {design}, highest z in {season}', saved['highest_z'], best)
    # rules 1 to 3 across rule changes: each earlier rule alone, then other seasons with a change every five weeks
    carry, versions = json.loads((OUT / 'results_carry.json').read_text(encoding='utf-8')), rule_versions()
    other = np.random.default_rng(11)
    for name, (design, unit) in CHOSEN.items():
        found, (sizes, back) = carry[name], designs(unit)[design]

        def highest(gap, var):
            return max((sum(gap[0 if back is None else n - back:n]) / np.sqrt(
                found['factor'] * sum(var[0 if back is None else n - back:n])) for n in sizes if n <= len(gap)), default=-np.inf)
        for k, x in enumerate(versions[name]):
            x = x[season_of(x.date) == '2022/23']
            add(f'{name} under rule {k}, highest z in 2022/23', found['real_seasons']['2022/23']['each_rule_alone'][k],
                highest((x.lost - x.p_market).to_numpy(), (x.p_market * (1 - x.p_market)).to_numpy()))
        dev, by_week = [x[x.phase == 'development'] for x in versions[name]], []
        for x in dev:
            by_week.append({w: (g.lost.to_numpy() - g.p_market.to_numpy() - (x.lost - x.p_market).mean(),
                                (g.p_market * (1 - g.p_market)).to_numpy()) for w, g in x.groupby('week')})
        names, fires = sorted(set.intersection(*(set(x) for x in by_week))), 0
        for _ in range(4000):
            rule = np.repeat(other.integers(0, len(dev), SEASON // 5), 5)
            drawn = [by_week[r][names[i]] for r, i in zip(rule, other.integers(0, len(names), SEASON))]
            gap, var = (np.concatenate([d[j] for d in drawn]) for j in (0, 1))
            gap, var = np.pad(np.cumsum(gap), (1, 0)), np.pad(np.cumsum(var), (1, 0))
            at = sizes[sizes < len(gap)]
            start = np.zeros(len(at), int) if back is None else at - back
            fires += ((gap[at] - gap[start]) > found['line'] * np.sqrt(found['factor'] * (var[at] - var[start]))).any()
        add(f'{name} alarm, a rule change every five weeks: false alarms per 100 seasons', found['seasons'][
            'a change every five weeks']['false_alarm_percent']['real weeks'][f"line {found['line']:.2f}"], fires / 40, 1.3)
    # the master alarm's false alarms: weeks in another order, results drawn from the ratings
    rng, fired = np.random.default_rng(7), 0
    weeks = [g.p_market.to_numpy() for _, g in p[(p.list == 'master') & (p.phase == 'development')].groupby('week')]
    found = b['b1']['master']
    sizes, back = designs(1.)[found['chosen']]
    for _ in range(4000):
        q = np.concatenate([weeks[i] for i in rng.integers(0, len(weeks), SEASON)])
        lost = rng.random(len(q)) < q
        fired += any((lost[0 if back is None else n - back:n] - q[0 if back is None else n - back:n]).sum() > found['designs'][
            found['chosen']]['boundary'] * np.sqrt(found['variance_factor'] * (q * (1 - q))[0 if back is None else n - back:n].sum())
            for n in sizes if n <= len(q))
    add('master alarm: false alarms per 100 seasons', found['designs'][found['chosen']]['false_alarm_percent']['ratings'], fired / 40, 1.3)
    # today's research trigger over 12 weeks, by the D_pow2 study's own code
    x = m.assign(x=m.ll_A2 - m.ll_C)
    blocks = cdt.week_days(x.assign(x=x.x - x.x.mean()), 'x')
    runs = [[blocks[i] for i in rng.integers(0, len(blocks), 12)] for _ in range(3000)]
    add('research v5 trigger: false alarms per 100 spells of 12 weeks',
        a['triggers']['v5 against v4']['false_alarm_percent']['12 weeks'], 100 * cdt.fired_within(runs).mean(), 2.8)
    # the big-win windows, one by one
    x = m[m.league != CHAMPIONSHIP].sort_values(['date', 'match'], ignore_index=True)
    x = x.assign(g3=(x.margin.abs() >= 3) - x.p3, g2=(x.margin.abs() >= 2) - x.p2)
    hits = {'a': 0, 'b': 0, 'c': 0}
    three, two, group = x.g3.to_numpy(), x.g2.to_numpy(), x.group.to_numpy()
    for i in range(len(x) - LIVE_WINDOW + 1):
        g, w = group[i:i + LIVE_WINDOW], three[i:i + LIVE_WINDOW]
        low, wide = all(w[g == k].sum() < 0 for k in range(1, 6)), two[i:i + LIVE_WINDOW][g == 5].mean() <= -LIVE_SHORTFALL
        hits['a'] += low
        hits['b'] += wide
        hits['c'] += low and wide
    for k, v in hits.items():
        add(f'big wins: share of windows, {k}', c['windows_percent'][k], 100 * v / (len(x) - LIVE_WINDOW + 1))
    return rows


def check() -> int:
    rows = recompute()
    wrong = [r for r in rows if not abs(r[1] - r[2]) <= r[3]]
    for name, saved, again, tolerance in rows:
        print(f"{'ok ' if abs(saved - again) <= tolerance else 'BAD'} {name}: saved {saved:.4f}, again {again:.4f}")
    write('check.json', {'figures': len(rows), 'wrong': len(wrong), 'rows': [
        {'figure': n, 'saved': s, 'recomputed': r, 'tolerance': t} for n, s, r, t in rows]})
    print(f'{len(rows)} figures, {len(wrong)} wrong')
    return int(bool(wrong))


def write(name: str, payload) -> None:
    def plain(x):
        if isinstance(x, Mapping):
            return {str(k): plain(v) for k, v in x.items()}
        if isinstance(x, (list, tuple, np.ndarray)):
            return [plain(v) for v in x]
        if isinstance(x, (np.bool_, bool)):
            return bool(x)
        if isinstance(x, (np.integer, int)):
            return int(x)
        if isinstance(x, (np.floating, float)):
            return None if not np.isfinite(x) else round(float(x), 7)
        return x
    (OUT / name).write_text(json.dumps(plain(payload), indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('stage', choices=('build', 'rules', 'a', 'b', 'carry', 'c4', 'check'))
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args(argv)
    if args.stage in ('build', 'rules'):
        if args.cache is None:
            parser.error(f'{args.stage} needs --cache')
        build(args.cache, args.workers) if args.stage == 'build' else earlier_rules(args.cache)
    elif args.stage == 'a':
        stage_a(args.workers)
    elif args.stage == 'b':
        stage_b(args.workers)
    elif args.stage == 'carry':
        stage_carry(args.workers)
    elif args.stage == 'c4':
        stage_c4()
    elif args.stage == 'check':
        return check()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
