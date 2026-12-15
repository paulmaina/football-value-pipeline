"""Do the master Heads-up's flags predict no-loss beyond the cagey probability? (Paul, 15 Dec 2026; evaluation only)

Rule, fixed first: evaluation/heads_up_predictive/rule.md. Rebuilds each graded master pick's flags (kickoff before
2 Dec 2026) with the live Heads-up code at the pick's own run clock, checks the rebuild against the flags recorded
live, and fits no-loss on the cagey logit plus the flag. Offline; nothing live reads it.

    python scripts/heads_up_predictive.py            # writes results.json and picks.csv beside the rule
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import tempfile

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import decision_history  # noqa: E402
import master_heads_up as heads_up  # noqa: E402
import master_reconciliation as mr  # noqa: E402
import weak_links  # noqa: E402
from master_selection import identity  # noqa: E402
from performance_tracking import fixture_key  # noqa: E402

PERFORMANCE = ROOT / 'football_output_v2' / 'performance'
GRADED = PERFORMANCE / 'price_edge_v27'
SNAPSHOTS = PERFORMANCE / 'snapshots'
HISTORY = ROOT / 'football_output_v2' / 'raw' / 'shortlist_history'
OUT = ROOT / 'evaluation' / 'heads_up_predictive'
END = pd.Timestamp('2026-12-02', tz='UTC')  # forward holdout 2 starts here: no result from then on is read
OUTCOMES = ('result_status', 'final_score', 'unit_profit', 'return_at_capture_fair', 'clv', 'pinnacle_close_win_share',
            'heads_up_close_move_points')
NO_LOSS, STATUSES = ('WON', 'HALF_WON', 'REFUNDED'), ('WON', 'HALF_WON', 'REFUNDED', 'HALF_LOST', 'LOST')
PICK = ['kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'handicap_side', 'handicap_line', 'gap_points',
        'cagey_no_loss_probability', 'pinnacle_no_loss_probability', 'snapshot_commit', 'snapshot_generated_utc']
COMPONENTS = {'price movement': ('price',), 'rest / congestion': ('rest', 'congestion'), 'table stakes': ('stakes',),
              'absences': ('absences',), 'research gap': ('research',)}
DIVISIONS = {'Premier League': 'E0', 'La Liga': 'SP1', 'Bundesliga': 'D1', 'Serie A': 'I1', 'Ligue 1': 'F1',
             'Eredivisie': 'N1', 'Primeira Liga': 'P1', 'Super Lig': 'T1', 'Championship': 'E1'}
MIN_FLAGGED, EFFECTS = 10, (5, 8, 10)


# ---------------------------------------------------------------------------
# Picks and flags
# ---------------------------------------------------------------------------

def graded(name: str, before: bool) -> pd.DataFrame:
    """Graded picks before END with their result, or (before False) every pick without any result column."""
    frame = pd.read_csv(GRADED / name, low_memory=False, usecols=lambda c: before or c not in OUTCOMES)
    if before:
        frame = frame.loc[pd.to_datetime(frame.kickoff_utc, utc=True) < END]
        frame = frame.loc[frame.result_status.isin(STATUSES)]
    return frame.reset_index(drop=True)


class Archive:
    """Archived runs: forecasts by fixture, and each ESPN team's match dates (dates and competitions only)."""

    def __init__(self):
        self.runs, self.dates, self.reach = [], {}, {}
        for path in sorted(SNAPSHOTS.glob('*/metadata.json')):
            meta = json.loads(path.read_text(encoding='utf-8'))
            predictions = path.parent / 'predictions.csv'
            if not meta.get('generated_at_utc') or not predictions.exists():
                continue
            rows = pd.read_csv(predictions, dtype=str, keep_default_na=False).to_dict('records')
            generated = pd.Timestamp(meta['generated_at_utc'])
            self.runs.append((generated, pd.Timestamp(meta['captured_at_utc']), path.parent, rows))
            for row in rows:
                evidence = heads_up.research_evidence(row)
                for side in heads_up.SIDES:
                    team = heads_up.team_id(evidence, side)
                    if team is None:
                        continue
                    self.reach[team] = max(self.reach.get(team, generated), generated)
                    known = self.dates.setdefault(team, set())
                    known.update((m['kickoff_utc'], m['competition']) for m in heads_up.past_matches(evidence, side))
        self.runs.sort(key=lambda r: r[0])

    def earlier(self, fixtures, clock, snapshots=None, lookback_days=30):
        """weak_links.earlier_forecasts from memory: generated and captured before the clock, oldest first."""
        wanted, clock, out = set(fixtures), weak_links._utc_clock(clock), {}
        for generated, captured, _, rows in self.runs:
            if generated < clock and captured < clock and clock - generated <= pd.Timedelta(days=lookback_days):
                for row in rows:
                    key = fixture_key(row)
                    if key in wanted:
                        out.setdefault(key, []).append((generated, row))
        return out


class Later:
    """ESPN's fixture list as later archived evidence shows it: matches after the clock, dates and competition only. A
    team whose later evidence stops before 4 days past its kickoff fails, as a failed live fetch."""

    def __init__(self, archive, clock, kickoffs):
        self.archive, self._clock, self.kickoffs = archive, clock, kickoffs

    def clock(self):
        return self._clock

    def get(self, url):
        team = heads_up._TEAM_ID.search(url).group(1)
        kick = self.kickoffs.get(team)
        if kick is None or self.archive.reach.get(team, self._clock) < kick + pd.Timedelta(days=4):
            return {'url': url, 'status': heads_up.FAILED, 'reason': 'no later archived evidence'}
        events = [{'date': when.isoformat(), 'league': {'slug': slug}}
                  for when, slug in sorted(self.archive.dates[team]) if when > self._clock]
        events.append({'date': kick.isoformat(), 'league': {'slug': 'eng.1'}})  # the fixture itself (ignored as live)
        return {'url': url, 'status': heads_up.FETCHED, 'data': {'events': events}}


def histories() -> dict:
    out = {}
    for league, code in DIVISIONS.items():
        path = ROOT / '.football_cache' / f'2627_{code}.csv'
        if path.exists():
            frame = pd.read_csv(path, encoding='utf-8-sig', usecols=['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG'])
            frame['Date'] = pd.to_datetime(frame.Date, dayfirst=True, format='mixed', errors='coerce')
            out[league] = frame
    return out


def rebuild(picks: pd.DataFrame, archive: Archive) -> pd.DataFrame:
    """The live Heads-up columns for each pick, from inputs known at its run clock."""
    config = {k: v for k, v in heads_up.load_config().items() if k != 'fotmob_facts'}
    tables, blocks = histories(), []
    live, weak_links.earlier_forecasts = weak_links.earlier_forecasts, archive.earlier
    try:
        with tempfile.TemporaryDirectory() as empty:
            for (commit, stamp), part in picks.groupby(['snapshot_commit', 'snapshot_generated_utc'], sort=True):
                clock = pd.Timestamp(stamp)
                predictions = pd.read_csv(SNAPSHOTS / commit[:16] / 'predictions.csv', low_memory=False)
                by_fixture = mr.forecasts(predictions)
                kickoffs = {}
                for row in part.to_dict('records'):
                    evidence = heads_up.research_evidence(by_fixture.get(identity(row)))
                    for side in heads_up.SIDES:
                        team = heads_up.team_id(evidence, side)
                        if team:
                            kickoffs[team] = pd.Timestamp(row['kickoff_utc'])
                rows = part[[c for c in PICK if c in part]].assign(decision='SHORTLISTED')
                inputs = heads_up.record(rows, predictions, {'generated_at_utc': stamp}, tables, config=config,
                                         client=Later(archive, clock, kickoffs), prematch_dir=Path(empty))
                found = pd.DataFrame([heads_up.assess(row, inputs) for row in rows.to_dict('records')], index=part.index)
                blocks.append(found)
    finally:
        weak_links.earlier_forecasts = live
    return pd.concat(blocks).reindex(picks.index)


def directions(flags: pd.DataFrame, picks: pd.DataFrame) -> pd.DataFrame:
    """Per pick and component: 1 for, 0 neither (or both), -1 against, NaN where the input is missing."""
    split = lambda c: flags[c].fillna('').astype(str).str.split('; ')
    against, for_ = split('heads_up_against'), split('heads_up_for')
    has = lambda lists, facts: lists.map(lambda xs: any(f in xs for f in facts))
    missing = flags.heads_up_unavailable.fillna('').astype(str)
    out = pd.DataFrame(index=flags.index)
    for name, facts in COMPONENTS.items():
        out[name] = has(for_, facts).astype(float) - has(against, facts).astype(float)
    out['rest'], out['congestion'] = (has(for_, (f,)).astype(float) - has(against, (f,)).astype(float)
                                      for f in ('rest', 'congestion'))
    schedule = missing.str.contains('fixtures:', regex=False)
    tables = flags.heads_up_home_position.isna() | flags.heads_up_away_position.isna()
    direction = flags.get('heads_up_absences_direction', pd.Series(index=flags.index, dtype=object))
    for name, mask in {'rest / congestion': schedule, 'rest': schedule, 'congestion': schedule, 'table stakes': tables,
                       'price movement': pd.to_numeric(flags.heads_up_price_move_points, errors='coerce').isna(),
                       'research gap': pd.to_numeric(picks.gap_points, errors='coerce').isna(),
                       'absences': ~direction.isin(['against', 'for', 'none'])}.items():
        out.loc[mask, name] = np.nan
    out['verdict'] = flags.heads_up.map(heads_up.verdict).map(
        {'GREEN': 1., 'RED FLAG': -1., 'MIXED': 0., 'No flags': 0.})
    return out


def old_views(picks: pd.DataFrame) -> pd.DataFrame:
    """Both views' no-loss and the gap for old-master picks, from the run's recorded decision rows (offer_row)."""
    config = mr.load_config()
    line = lambda v: None if pd.isna(v) else round(float(v), 4)
    key = lambda r: (fixture_key(r), str(r.get('market')), line(r.get('handicap_line')),
                     round(float(r.get('offered_decimal_odds')), 4))
    for column in ('cagey_no_loss_probability', 'pinnacle_no_loss_probability', 'gap_points'):
        picks[column] = np.nan
    for (commit, stamp), part in picks.groupby(['snapshot_commit', 'snapshot_generated_utc'], sort=True):
        folder = SNAPSHOTS / commit[:16]
        path = decision_history.recorded_for_run(HISTORY, folder / 'run_manifest.json', stamp)
        if path is None:
            continue
        rows = pd.read_csv(path, low_memory=False)
        rows = mr._records(rows.loc[pd.to_numeric(rows.offered_decimal_odds, errors='coerce').gt(1)])
        by_fixture, fits = mr.forecasts(pd.read_csv(folder / 'predictions.csv', low_memory=False)), {}
        offers = {}
        for row in rows:
            offers.setdefault(key(row), row)
        for i, pick in part.iterrows():
            row = offers.get(key(pick))
            if row is not None:
                seen = mr.offer_row(row, config, mr.run_clock(rows, stamp), by_fixture, fits)
                for column in ('cagey_no_loss_probability', 'pinnacle_no_loss_probability', 'gap_points'):
                    picks.at[i, column] = seen.get(column)
    return picks


# ---------------------------------------------------------------------------
# Firth logistic regression
# ---------------------------------------------------------------------------

def _penalised(beta, X, y, offset):
    p = expit(X @ beta + offset)
    info = (X * (p * (1 - p))[:, None]).T @ X
    sign, logdet = np.linalg.slogdet(info)
    eta = X @ beta + offset
    return float(y @ eta - np.logaddexp(0, eta).sum() + .5 * logdet), p, info


def firth(X, y, offset=None, fixed=None):
    """Firth-penalised fit. `fixed` (column, value) holds one coefficient there, the penalty still the full model's, so
    the profile likelihood is the penalised one. Returns (beta, penalised log likelihood, information)."""
    offset = np.zeros(len(y)) if offset is None else offset
    beta = np.zeros(X.shape[1])
    free = np.ones(X.shape[1], bool)
    if fixed is not None:
        beta[fixed[0]], free[fixed[0]] = fixed[1], False
    value, p, info = _penalised(beta, X, y, offset)
    for _ in range(200):
        w = p * (1 - p)
        inverse = np.linalg.inv(info)
        hat = w * np.einsum('ij,jk,ik->i', X, inverse, X)
        score = X.T @ (y - p + hat * (.5 - p))
        step = np.zeros_like(beta)
        step[free] = np.linalg.solve(info[np.ix_(free, free)], score[free])
        step *= min(1, 3 / max(1e-12, np.abs(step).max()))
        for _ in range(30):
            new = _penalised(beta + step, X, y, offset)
            if new[0] >= value - 1e-12:
                break
            step /= 2
        beta, (value, p, info) = beta + step, new
        if np.abs(step).max() < 1e-9:
            break
    return beta, value, info


def interval(X, y, j, offset=None, level=.95):
    """Profile penalised-likelihood interval for coefficient j, and its likelihood-ratio p-value against zero."""
    beta, best, _ = firth(X, y, offset)
    cut = norm.ppf(.5 + level / 2) ** 2
    drop = lambda b: 2 * (best - firth(X, y, offset, (j, b))[1])
    ends = []
    for sign in (-1, 1):
        far = beta[j] + sign
        while drop(far) < cut and abs(far - beta[j]) < 40:
            far += sign
        ends.append(float(brentq(lambda b: drop(b) - cut, *sorted((beta[j], far)), xtol=1e-5)) if drop(far) >= cut
                    else sign * math.inf)
    return beta, ends[0], ends[1], float(2 * norm.sf(math.sqrt(max(0, drop(0.)))))


def points(beta, j, value, p) -> float:
    """A coefficient's effect in points of no-loss at the sample's own baseline probabilities."""
    return float(100 * (expit(logit(p) + value) - p).mean()) if math.isfinite(value) else 100 * math.copysign(1, value)


def effect(y, p, flag, tests=1, offset_only=False) -> dict:
    """no-loss ~ 1 + cagey logit + flag (or the logit as offset). Effect per unit of flag, log-odds and points."""
    y, p, flag = (np.asarray(v, float) for v in (y, p, flag))
    z = logit(p)
    X = np.column_stack([np.ones(len(y)), flag] if offset_only else [np.ones(len(y)), flag, z - z.mean()])
    offset = z if offset_only else None
    beta, low, high, pvalue = interval(X, y, 1, offset)
    out = {'picks': len(y), 'log_odds': float(beta[1]), 'low95': low, 'high95': high, 'p_value': pvalue,
           'points': points(beta, 1, beta[1], p), 'points_low95': points(beta, 1, low, p),
           'points_high95': points(beta, 1, high, p)}
    if not offset_only:
        out['cagey_logit_slope'] = float(beta[2])
    if tests > 1:
        _, low, high, _ = interval(X, y, 1, offset, 1 - .05 / tests)
        out.update(low_bonferroni=low, high_bonferroni=high, points_low_bonferroni=points(beta, 1, low, p),
                   points_high_bonferroni=points(beta, 1, high, p))
    return out


def group(y, p, seed=20261215, draws=200_000) -> dict:
    """Delivered against predicted no-loss, with the 95% range if the predicted probabilities were right."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    if not len(y):
        return {'picks': 0}
    sums = np.zeros(draws)
    rng = np.random.default_rng(seed)
    for q in p:
        sums += rng.random(draws) < q
    low, high = np.quantile(sums / len(y) - p.mean(), [.025, .975])
    return {'picks': len(y), 'no_loss': float(y.mean()), 'predicted': float(p.mean()),
            'difference_points': float(100 * (y.mean() - p.mean())),
            'expected_low95': float(100 * low), 'expected_high95': float(100 * high)}


def power(p, flag) -> dict:
    """From the information in this design with the predicted probabilities true: the smallest effect found with 80%
    power and the picks needed for each effect size (points of no-loss per unit of flag, two-sided 5%)."""
    p, flag = np.asarray(p, float), np.asarray(flag, float)
    z = logit(p)
    X = np.column_stack([np.ones(len(p)), flag, z - z.mean()])
    se = math.sqrt(np.linalg.inv((X * (p * (1 - p))[:, None]).T @ X)[1, 1])
    reach = norm.ppf(.975) + norm.ppf(.8)
    shift = lambda b: 100 * (p - expit(logit(p) - b)).mean()  # the loss side: a flag against takes points off
    need = {str(e): math.ceil(len(p) * (reach * se / brentq(lambda b: shift(b) - e, 0, 20)) ** 2) for e in EFFECTS}
    return {'se_log_odds': se, 'detectable_points': float(shift(reach * se)), 'picks_needed': need,
            'detectable_points_at_300': float(shift(reach * se * math.sqrt(len(p) / 300)))}


# ---------------------------------------------------------------------------
# Study
# ---------------------------------------------------------------------------

def analyse(frame: pd.DataFrame, names, tests: int, detail: bool) -> dict:
    out = {}
    for name in names:
        part = frame.loc[frame[name].notna()]
        s, y, p = part[name], part.no_loss, part.p
        entry = {'assessable': len(part), 'against': int(s.eq(-1).sum()), 'for': int(s.eq(1).sum())}
        out[name] = entry
        if entry['against'] + entry['for'] < MIN_FLAGGED:
            entry['status'] = 'untestable'
        else:
            entry['signed'] = effect(y, p, s, tests)
            entry['power'] = power(p, s)
            e = entry['signed']
            clear = lambda a, b: a > 0 or b < 0
            # Only the primary sample (which carries the Bonferroni interval) can be 'predictive'.
            entry['status'] = ('predictive' if 'low_bonferroni' in e and clear(e['low_bonferroni'], e['high_bonferroni'])
                               else 'suggestive' if clear(e['low95'], e['high95']) else 'not distinguishable from zero')
        if detail:
            entry['groups'] = {k: group(y[s.eq(v)], p[s.eq(v)]) for k, v in (('against', -1), ('neither', 0), ('for', 1))}
            if 'signed' in entry:
                entry['signed_offset'] = effect(y, p, s, offset_only=True)
                for k, v in (('against', -1), ('for', 1)):
                    if s.eq(v).sum() >= 5:
                        entry[f'{k}_vs_rest'] = {**effect(y, p, s.eq(v)), 'power': power(p, s.eq(v))}
                        entry[f'{k}_vs_rest_offset'] = effect(y, p, s.eq(v), offset_only=True)
    return out


def finish(picks, flags, sample) -> pd.DataFrame:
    frame = pd.concat([picks[[c for c in PICK if c in picks]], directions(flags, picks)], axis=1)
    cagey, pinnacle = (pd.to_numeric(picks[f'{v}_no_loss_probability'], errors='coerce') for v in ('cagey', 'pinnacle'))
    frame['p'] = cagey.fillna(pinnacle)
    frame['cagey_view'] = cagey.notna()
    frame['price_move_points'] = pd.to_numeric(flags.heads_up_price_move_points, errors='coerce')
    frame['sample'] = sample
    if 'result_status' in picks:
        frame['result_status'] = picks.result_status
        frame['no_loss'] = picks.result_status.isin(NO_LOSS).astype(float)
    frame['heads_up_against'], frame['heads_up_for'] = flags.heads_up_against, flags.heads_up_for
    return frame


def check(recorded: pd.DataFrame, flags: pd.DataFrame) -> dict:
    """The rebuild against the flags recorded live, per fact, on picks where both know the input. No result read."""
    live, mine = directions(recorded, recorded), directions(flags, recorded)
    out = {}
    for name in ('price movement', 'rest', 'congestion', 'table stakes', 'research gap'):
        both = live[name].notna() & mine[name].notna()
        out[name] = {'compared': int(both.sum()), 'same': int((live[name] == mine[name])[both].sum()),
                     'flagged_live': int(live.loc[both, name].ne(0).sum()),
                     'flagged_rebuilt': int(mine.loc[both, name].ne(0).sum())}
    return out


def planning(recorded: pd.DataFrame, ah_only: bool) -> dict:
    """Flag rates recorded live and the picks they imply (flags only). `picks_needed` counts picks whose input is
    known; `graded_needed` also counts the picks the input is missing for. Absences: runs that recorded them only."""
    frame = recorded
    if ah_only:
        frame = frame.loc[frame.market.astype(str).str.startswith('Asian Handicap')]
    score = directions(frame, frame)
    p = pd.to_numeric(frame.cagey_no_loss_probability, errors='coerce').fillna(
        pd.to_numeric(frame.pinnacle_no_loss_probability, errors='coerce'))
    out = {}
    for name in [*COMPONENTS, 'verdict']:
        keep = score[name].notna() & p.notna()
        s = score.loc[keep, name]
        seen = int(frame.heads_up_absences_version.notna().sum()) if name == 'absences' else len(frame)
        entry = {'picks': seen, 'assessable': int(keep.sum()), 'against': int(s.eq(-1).sum()), 'for': int(s.eq(1).sum()),
                 'signed': power(p[keep], s) if s.ne(0).sum() >= 5 else None,
                 'against_vs_rest': power(p[keep], s.eq(-1)) if s.eq(-1).sum() >= 5 else None}
        for fit in ('signed', 'against_vs_rest'):
            if entry[fit]:
                entry[fit]['graded_needed'] = {k: math.ceil(v * seen / entry['assessable'])
                                               for k, v in entry[fit]['picks_needed'].items()}
        out[name] = entry
    # Table stakes can't fire in the first half of the season, so its rate is assumed: 10% against and 10% for, spread
    # evenly over the picks' own probabilities.
    ordered = p.dropna().sort_values()
    assumed = np.resize([-1., 0., 0., 0., 0., 1., 0., 0., 0., 0.], len(ordered))
    out['table stakes']['assumed_10_percent_each_way'] = power(ordered, assumed)
    return out


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, float):
        return round(value, 6) if math.isfinite(value) else None
    return value


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUT)
    parser.add_argument('--flags-only', action='store_true', help='rebuild and check the flags; read no result')
    args = parser.parse_args(argv)
    archive = Archive()
    recorded = graded('master_shortlist_picks.csv', before=False)
    recorded = recorded.loc[recorded.heads_up.notna()].reset_index(drop=True)
    results = {'version': 'heads-up-predictive-v1', 'rebuild_check': check(recorded, rebuild(recorded, archive)),
               'recorded_picks': len(recorded),
               'planning_all': planning(recorded, False), 'planning_ah': planning(recorded, True)}
    day = pd.to_datetime(recorded.kickoff_utc, utc=True)
    weeks = day.loc[(day >= '2026-11-30') & (day < '2026-12-14')]
    results['picks_per_week'] = len(weeks) / 2
    results['ah_picks_per_week'] = int(recorded.market[weeks.index].str.startswith('Asian Handicap').sum()) / 2
    if args.flags_only:
        print(json.dumps(clean(results), indent=1))
        return 0
    new, old = graded('master_shortlist_picks.csv', True), graded('master_shortlist_old_picks.csv', True)
    keys = set(new.apply(fixture_key, axis=1))
    old = old.loc[~old.apply(fixture_key, axis=1).isin(keys)]
    results['old_picks_without_a_side'] = int(old.apply(heads_up.backed_side, axis=1).isna().sum())
    old = old_views(old.loc[old.apply(heads_up.backed_side, axis=1).notna()].reset_index(drop=True))
    results['old_picks_without_probability'] = int(
        (old.cagey_no_loss_probability.isna() & old.pinnacle_no_loss_probability.isna()).sum())
    old = old.loc[old.cagey_no_loss_probability.notna() | old.pinnacle_no_loss_probability.notna()].reset_index(drop=True)
    frame = finish(new, rebuild(new, archive), 'primary')
    pooled = pd.concat([frame, finish(old, rebuild(old, archive), 'old master')], ignore_index=True)
    names = [*COMPONENTS, 'verdict']
    testable = [n for n in names if frame[n].fillna(0).ne(0).sum() >= MIN_FLAGGED]
    tests = len(testable)
    ah = frame.market.astype(str).str.startswith('Asian Handicap')
    z = logit(frame.p)
    base, low, high, _ = interval(np.column_stack([np.ones(len(z)), z - z.mean()]), frame.no_loss.to_numpy(), 1)
    results.update(
        bonferroni_tests=tests, primary=analyse(frame, names, tests, True),
        all_picks=group(frame.no_loss, frame.p), cagey_slope=[float(base[1]), low, high],
        cagey_view_picks=int(frame.cagey_view.sum()),
        split_facts=analyse(frame, ['rest', 'congestion'], 1, True),
        sensitivity={'asian handicap only': analyse(frame.loc[ah], names, 1, False),
                     'cagey view only': analyse(frame.loc[frame.cagey_view], names, 1, False),
                     'pooled with old master': analyse(pooled, names, 1, False)},
        sensitivity_all={'asian handicap only': group(frame.no_loss[ah], frame.p[ah]),
                         'cagey view only': group(frame.no_loss[frame.cagey_view], frame.p[frame.cagey_view]),
                         'pooled with old master': group(pooled.no_loss, pooled.p)})
    continuous = {}
    for name, column, unit in (('price movement, per 2 points', 'price_move_points', 2.),
                               ('research gap, per 8 points', 'gap_points', 8.)):
        values = pd.to_numeric(frame[column], errors='coerce') / unit
        keep = values.notna()
        continuous[name] = effect(frame.no_loss[keep], frame.p[keep], values[keep])
    results['continuous'] = continuous
    # Not in the rule: does the one clear one-sided group (price moved towards the pick) hold on the old master's picks?
    later = {}
    for label, part in (('old master picks only', pooled.loc[pooled['sample'].eq('old master')]), ('pooled', pooled)):
        part = part.loc[part['price movement'].notna()]
        flag = part['price movement'].eq(1)
        later[label] = {'for': group(part.no_loss[flag], part.p[flag]), 'neither or against': group(
            part.no_loss[~flag], part.p[~flag]), 'for_vs_rest': effect(part.no_loss, part.p, flag)}
    results['after_the_fact_price_for'] = later
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(clean(results), indent=1) + '\n', encoding='utf-8', newline='\n')
    pooled.drop(columns=['snapshot_commit']).round(6).to_csv(args.output / 'picks.csv', index=False, lineterminator='\n')
    print(json.dumps(clean(results), indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
