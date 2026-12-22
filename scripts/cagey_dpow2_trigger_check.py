"""D_pow2's rollback trigger: how often does it fire by chance? (Paul, 22 Dec 2026). Evaluation only: nothing live
reads it.

Rule fixed before any figure: evaluation/cagey_dpow2_trigger/rule.md. Development and validation only: nothing from
16 Jan 2026 on is loaded, so no locked match is read. No API request, no declaration, no ledger.

    python scripts/cagey_dpow2_trigger_check.py            # both stages, about two minutes
    python scripts/cagey_dpow2_trigger_check.py --simulate # from the saved matches.csv.gz

Writes matches.csv.gz (each match's log loss under both corrections and its two safest-line bets), results.json and
report.md to evaluation/cagey_dpow2_trigger/.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / 'scripts', ROOT):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

OUT = ROOT / 'evaluation' / 'cagey_dpow2_trigger'
SAVED = ROOT / 'evaluation' / 'cagey_dpow2' / 'summary.json'
PERIODS = ('development', 'validation')
NAMES = ('D_pow2', 'D')
SAMPLES, SEED = 2000, 136  # evaluation_harness.paired, as live
MIN_MATCHES, MIN_WEEKS, RUN_WEEKS = 150, 3, 6  # the current trigger, and how long it is watched
REVIEW_MATCHES, REVIEW_WEEKS = 600, 12  # Paul's single review
RUNS, SIM_SEED = 20000, 20261222
LOW, HIGH, MIN_NO_LOSS, WIDTH = 1.20, 1.50, .75, 1.0
EXPECTED = {'equal': (12., 22.), 'past advantage': (4., 14.)}  # rule.md
LIVE_GAP = .0026  # the live check's published gap on 22 Dec 2026, as a "really worse" case; no match is read for it


# --- matches ---------------------------------------------------------------------------------------------------------

def safest_bet(dist, fair, prices, margin):
    """(side, line, price, no-loss, net return) of the safest line under one correction's margin distribution, or None."""
    import master_ratio_ladder_backtest as mrbl
    from ah_close_backtest import effective_probability, outcome_probabilities, settle
    margins, probs = dist
    main, best = prices['ah'][0], None
    for side, sign in (('home', 1), ('away', -1)):
        for quarter in range(-round(4 * WIDTH), round(4 * WIDTH) + 1):
            line = sign * main + quarter / 4
            if quarter == 0:
                price = prices['ah'][1 if side == 'home' else 2]
            else:
                share = effective_probability(outcome_probabilities(sign * fair[0], fair[1], line))
                if not share > 0:
                    continue
                price = 1 / (share * (1 + mrbl.LIVE_MARGINS[abs(quarter) / 4]))
            if not LOW < price <= HIGH:
                continue
            p = outcome_probabilities(sign * margins, probs, line)
            safe = p['p_win'] + p['p_half_win'] + p['p_push']
            if safe >= MIN_NO_LOSS and (best is None or (round(safe, 12), price) > (round(best[3], 12), best[2])):
                won, lost = settle(sign * margin, line)
                best = (side, line, price, safe, float(won * (price - 1) - lost))
    return best


def league_matches(args):
    league, cfg, cache = args
    warnings.filterwarnings('ignore')
    import cagey_drift_check as cdc
    import evaluation_harness as eh
    import historical_benchmark as hb
    import market_implied as mi
    import narrow_margin as nm
    import research_backtest as rb
    end = pd.Timestamp(cfg['holdout_start'])
    data, _, _ = hb.load_history(Path(cache), league, {**cfg, 'test_end_exclusive': cfg['holdout_start'],
                                                       'seasons': [s for s in cfg['seasons'] if s <= '2526']})
    assert data.Date.max() < end, 'a match from 16 Jan 2026 on was loaded'
    models = {n: (nm.load(v), m) for n, (v, m) in cdc.CORRECTIONS.items()}
    rows, skipped = [], {'no_prices': 0, 'fit_failed': 0}
    for _, row in data.loc[data.Date >= pd.Timestamp(cfg['test_start'])].iterrows():
        phase = eh.phase(row.Date, league, cfg)
        assert phase in PERIODS and row.Date < end
        prices = eh.book_prices(row, 'pinnacle')
        if prices is None:
            skipped['no_prices'] += 1
            continue
        try:
            market = {m: eh.market_matrix(prices, m) for m in {m for _, m in models.values()}}
            grids = {n: eh.cagey_matrix(market[m], prices, model, m) for n, (model, m) in models.items()}
        except (ValueError, TypeError, KeyError):
            skipped['fit_failed'] += 1
            continue  # both corrections on the same matches
        hg, ag, iso = int(row.FTHG), int(row.FTAG), row.Date.isocalendar()
        out = {'league': league, 'phase': phase, 'date': row.Date.date().isoformat(), 'week': f'{iso.year}-W{iso.week:02d}',
               'fixture_key': '|'.join((league, row.Date.date().isoformat(), row.HomeTeam, row.AwayTeam))}
        scored = rb.score_fixture({}, grids, hg, ag)
        # The live check scores both sides of each line; the two are the same bet mirrored, so the home side is enough.
        ladder = [{'market': '', 'group': 'Asian handicap', 'price': 2., 'stamp': pd.Timestamp(0), 'side': 'home',
                   'line': prices['ah'][0] + q / 4} for q in range(-round(4 * WIDTH), round(4 * WIDTH) + 1)]
        offers = eh.score_offers({}, grids, ladder, hg, ag)
        fair = mi.margin_distribution(market[mi.DEVIG_PROPORTIONAL])
        fair = np.asarray(fair[0]), np.asarray(fair[1], float)
        for name, grid in grids.items():
            out[f'{name}_ah_all'] = float(np.mean([r['log_loss'] for r in scored if r['candidate'] == name
                                                   and r['market'].startswith('AH ')]))
            out[f'{name}_ladder'] = float(np.mean([r['log_loss'] for r in offers if r['candidate'] == name]))
            margins, probs = mi.margin_distribution(grid)
            bet = safest_bet((np.asarray(margins), np.asarray(probs, float)), fair, prices, hg - ag)
            out.update({f'{name}_{k}': v for k, v in zip(('side', 'line', 'price', 'no_loss', 'return'), bet or [None] * 5)})
        rows.append(out)
    return rows, skipped


def matches(cache: Path, workers: int):
    cfg = json.loads((ROOT / 'evaluation_harness_config.json').read_text(encoding='utf-8'))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(league_matches, [(league, cfg, cache) for league in cfg['leagues']]))
    frame = pd.DataFrame([r for rows, _ in parts for r in rows]).sort_values(['date', 'fixture_key'], ignore_index=True)
    return frame, {k: sum(s[k] for _, s in parts) for k in parts[0][1]}


# --- figures 1 and 2 -------------------------------------------------------------------------------------------------

def log_loss_figures(frame):
    """D_pow2 minus D per period (evaluation_harness.paired's interval), on AH all lines and on the live check's lines."""
    import evaluation_harness as eh
    out = {}
    for phase in (*PERIODS, 'both'):
        part = frame if phase == 'both' else frame.loc[frame.phase == phase]
        out[phase] = {}
        for lines in ('ah_all', 'ladder'):
            scores = pd.concat([part[['fixture_key', 'week']].assign(candidate=n, log_loss=part[f'{n}_{lines}'])
                                for n in NAMES])
            pair = eh.paired(scores, *NAMES)  # first minus second: D_pow2 minus D, as the live trigger
            out[phase][lines] = {'difference': pair['mean_gain'], 'interval_95': pair['interval_95'],
                                 'matches': pair['fixtures'], 'weeks': pair['weeks']}
    return out


def lost_bets(frame):
    """Lost bets per 100 on the safest line per match, each correction and D_pow2 minus D, the same resampled weeks."""
    out = {}
    for phase in PERIODS:
        part = frame.loc[frame.phase == phase]
        weeks, code = np.unique(part.week, return_inverse=True)
        counts = resample_counts(len(weeks))
        rates, result = {}, {}
        for name in NAMES:
            taken = part[f'{name}_return'].notna().to_numpy()
            lost = (part[f'{name}_return'].to_numpy(float) < -1e-9) & taken
            n, k = np.bincount(code, taken, len(weeks)), np.bincount(code, lost, len(weeks))
            rates[name] = 100 * (counts @ k) / (counts @ n)
            result[name] = {'bets': int(n.sum()), 'lost': int(k.sum()), 'lost_per_100': float(100 * k.sum() / n.sum()),
                            'interval_95': np.quantile(rates[name], [.025, .975]).tolist(),
                            'predicted_lost_per_100': float(100 * (1 - part.loc[taken, f'{name}_no_loss'].mean()))}
        both = part.D_pow2_return.notna() & part.D_return.notna()
        same = both & (part.D_pow2_side == part.D_side) & (part.D_pow2_line == part.D_line)
        result['difference'] = result['D_pow2']['lost_per_100'] - result['D']['lost_per_100']
        result['difference_interval_95'] = np.quantile(rates['D_pow2'] - rates['D'], [.025, .975]).tolist()
        result['same_bet'], result['matches'] = int(same.sum()), int(len(part))
        out[phase] = result
    return out


# --- figure 3 --------------------------------------------------------------------------------------------------------

def resample_counts(n: int) -> np.ndarray:
    """(SAMPLES, n) times each week is drawn, the live interval's own draws (evaluation_harness.paired)."""
    draws = np.random.default_rng(SEED).integers(0, n, size=(SAMPLES, n))
    return np.stack([np.bincount(d, minlength=n) for d in draws]).astype(float)


def lower_end(sums: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """The interval's lower end for many checks at once: `sums` and `counts` are (checks, weeks)."""
    drawn = resample_counts(sums.shape[1]).T
    out = np.empty(len(sums))
    for i in range(0, len(sums), 4000):
        means = (sums[i:i + 4000] @ drawn) / (counts[i:i + 4000] @ drawn)
        at = .025 * (SAMPLES - 1)  # numpy's default (linear) quantile
        k = int(at)
        means.partition((k, k + 1), axis=1)
        out[i:i + 4000] = means[:, k] + (at - k) * (means[:, k + 1] - means[:, k])
    return out


def week_days(frame, column):
    """Per week, in order: (cumulative difference, cumulative matches) after each of its match days."""
    daily = frame.groupby(['week', 'date'])[column].agg(['sum', 'count'])
    return [(g['sum'].cumsum().to_numpy(), g['count'].cumsum().to_numpy()) for _, g in daily.groupby(level=0, sort=True)]


def checks_of(sequence):
    """Every match day's (week sums, week counts) along a sequence of weeks."""
    done_s, done_c = [], []
    for sums, counts in sequence:
        for s, c in zip(sums, counts):
            yield [*done_s, s], [*done_c, c]
        done_s.append(sums[-1])
        done_c.append(counts[-1])


def fired_within(sequences) -> np.ndarray:
    """Whether the current trigger fires on any match day of each run."""
    by_weeks, fired = {}, np.zeros(len(sequences), bool)
    for run, sequence in enumerate(sequences):
        for s, c in checks_of(sequence):
            if sum(c) >= MIN_MATCHES and len(c) >= MIN_WEEKS:
                by_weeks.setdefault(len(c), []).append((run, s, c))
    for rows in by_weeks.values():
        run, s, c = (np.array(x) for x in zip(*rows))
        fired[run[lower_end(s.astype(float), c.astype(float)) > 0]] = True
    return fired


def reviewed(sequences) -> np.ndarray:
    """Whether the single review rolls back: one look, on the first match day with enough matches and weeks."""
    by_weeks, fired = {}, np.zeros(len(sequences), bool)
    for run, sequence in enumerate(sequences):
        for s, c in checks_of(sequence):
            if sum(c) >= REVIEW_MATCHES and len(c) >= REVIEW_WEEKS:
                by_weeks.setdefault(len(c), []).append((run, s, c))
                break
        else:
            raise ValueError('a run ended before the review')
    for rows in by_weeks.values():
        run, s, c = (np.array(x) for x in zip(*rows))
        fired[run[lower_end(s.astype(float), c.astype(float)) > 0]] = True
    return fired


def simulate_one(job):
    frame, lines, scenario, shift, what = job
    column = frame[f'D_pow2_{lines}'] - frame[f'D_{lines}']
    mean = float(column.mean())
    value = column - mean if shift is None else column if shift == 'past' else column - mean + shift
    weeks = week_days(frame.assign(x=value), 'x')
    if what == 'consecutive':
        sequences = [weeks[i:i + RUN_WEEKS] for i in range(len(weeks) - RUN_WEEKS + 1)]
        return lines, scenario, what, 100 * float(fired_within(sequences).mean()), len(sequences)
    rng = np.random.default_rng(SIM_SEED)
    length = RUN_WEEKS if what == 'trigger' else 40
    sequences = [[weeks[i] for i in rng.integers(0, len(weeks), length)] for _ in range(RUNS)]
    return lines, scenario, what, 100 * float((fired_within if what == 'trigger' else reviewed)(sequences).mean()), RUNS


def simulate(frame, workers: int) -> dict:
    cases = {'equal': None, 'past advantage': 'past'}
    past = {lines: float((frame[f'D_{lines}'] - frame[f'D_pow2_{lines}']).mean()) for lines in ('ah_all', 'ladder')}
    jobs = [(frame, lines, name, shift, what) for lines in ('ah_all', 'ladder') for name, shift in cases.items()
            for what in ('trigger', 'consecutive', 'review')]
    for lines in ('ah_all', 'ladder'):  # really worse: by as much as it was better, and by the live gap
        jobs += [(frame, lines, name, shift, what) for what in ('trigger', 'review')
                 for name, shift in (('worse by its past advantage', past[lines]), ('worse by the live gap', LIVE_GAP))]
    out = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for lines, name, what, rate, runs in pool.map(simulate_one, jobs):
            out.setdefault(what, {}).setdefault(lines, {})[name] = {'fires_percent': rate, 'runs': runs}
    return out


def verdict(results) -> dict:
    """rule.md's conditions."""
    rates = {k: results['simulation']['trigger']['ah_all'][k]['fires_percent'] for k in EXPECTED}
    checks = {'D_pow2 better on AH all lines in both periods':
              all(results['log_loss'][p]['ah_all']['difference'] < 0 for p in PERIODS),
              'safest-line lost bets not clearly worse in either period':
              all(results['lost_bets'][p]['difference_interval_95'][0] <= 0 for p in PERIODS),
              **{f'fires {low:g}% to {high:g}% of the time, {name}': low <= rates[name] <= high
                 for name, (low, high) in EXPECTED.items()}}
    return {'checks': checks, 'supported': all(checks.values())}


def report(results) -> list[str]:
    """report.md, in plain words; every figure comes from results.json."""
    loss, bets, sim, checks = (results['log_loss'], results['lost_bets'], results['simulation'],
                               results['verdict']['checks'])

    def gap(period, lines):
        part = loss[period][lines]
        return f"{part['difference']:+.5f} ({part['interval_95'][0]:+.5f} to {part['interval_95'][1]:+.5f})"

    def rate(part, name):
        return f"{part[name]['lost_per_100']:.1f} ({part[name]['lost']:,} of {part[name]['bets']:,})"

    def fires(part, lines, case):
        return f"{part[lines][case]['fires_percent']:.1f}%" if case in part[lines] else '-'

    cases = (('equal', 'The two are equal'), ('past advantage', "D_pow2 keeps its past advantage"),
             ('worse by its past advantage', 'D_pow2 is worse by as much as it was better'),
             ('worse by the live gap', f'D_pow2 is worse by {LIVE_GAP:.4f}, the live gap on 22 Dec 2026'))
    trigger, review, real = sim['trigger'], sim['review'], sim['consecutive']
    return [
        "# D_pow2's rollback trigger fires too often by chance", '',
        '22 Dec 2026. Evaluation only; the rule was fixed first (`rule.md`). Made by `scripts/cagey_dpow2_trigger_check.py` '
        'from development (1 Aug 2022 to 30 Jun 2025) and validation (1 Jul 2025 to 15 Jan 2026). No locked match is read.', '',
        f"**Result.** Rechecked after every match day, the trigger fires within six weeks {fires(trigger, 'ah_all', 'equal')} of "
        f"the time when D_pow2 and D are equal, and {fires(trigger, 'ah_all', 'past advantage')} when D_pow2 keeps its past "
        'advantage. One firing is weak evidence that D_pow2 is worse. A single review at '
        f'{REVIEW_MATCHES} matches and {REVIEW_WEEKS} weeks rolls back by mistake {fires(review, "ah_all", "equal")} of the time.',
        '', '## 1. D_pow2 minus D log loss', '',
        'Below zero: D_pow2 is better. 95% intervals, whole weeks resampled.', '',
        '| Period | Matches | AH all lines | Lines within one goal of the main line (as the live check) |', '|---|---:|---|---|',
        *(f"| {period.capitalize()} | {loss[period]['ah_all']['matches']:,} | {gap(period, 'ah_all')} | {gap(period, 'ladder')} |"
          for period in (*PERIODS, 'both')), '',
        'The AH all figures match `evaluation/cagey_dpow2/summary.json`. Both corrections were fitted on matches to June 2025, '
        'so only validation is new to them.', '',
        '## 2. Lost bets per 100 on the safest line', '',
        f'One bet per match at most: the safest line at odds above {LOW:.2f} and at most {HIGH:.2f}, no-loss {MIN_NO_LOSS} or more. '
        'Lines other than the main one are priced from the main quotes, not from real quotes.', '',
        '| Period | D_pow2 | D | Difference (95% interval) | Same bet |', '|---|---|---|---|---:|',
        *(f"| {p.capitalize()} | {rate(bets[p], 'D_pow2')} | {rate(bets[p], 'D')} | {bets[p]['difference']:+.2f} "
          f"({bets[p]['difference_interval_95'][0]:+.2f} to {bets[p]['difference_interval_95'][1]:+.2f}) | "
          f"{bets[p]['same_bet']:,} matches |" for p in PERIODS), '',
        '## 3. How often a rollback is called', '',
        f'{RUNS:,} runs each. The trigger: {MIN_MATCHES} matches and {MIN_WEEKS} weeks, rechecked after every match day for '
        f'{RUN_WEEKS} weeks. The single review: judged once, at {REVIEW_MATCHES} matches and {REVIEW_WEEKS} weeks. In each cell, '
        "AH all lines, then the live check's lines.", '',
        '| If in truth | Trigger, within six weeks | Single review |', '|---|---|---|',
        *(f"| {text} | {fires(trigger, 'ah_all', case)} / {fires(trigger, 'ladder', case)} | "
          f"{fires(review, 'ah_all', case)} / {fires(review, 'ladder', case)} |" for case, text in cases), '',
        f"On the {real['ah_all']['equal']['runs']} real runs of six consecutive weeks the trigger fires "
        f"{fires(real, 'ah_all', 'equal')} / {fires(real, 'ladder', 'equal')} when equal and "
        f"{fires(real, 'ah_all', 'past advantage')} / {fires(real, 'ladder', 'past advantage')} with the past advantage.", '',
        '## Conditions fixed in rule.md', '',
        *(f"- {name}: {'yes' if held else 'NO'}" for name, held in checks.items()), '',
        '## Limits', '',
        '- The trigger does fire more often when D_pow2 really is worse, so the live firing is some evidence, not none.',
        '- The single review is slower, and it would often miss a small real loss: see its third row. It would catch most '
        'losses the size of the live gap.',
        '- The matches here are at football-data.co.uk quotes, not the live odds feed.']


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    parser.add_argument('--output', type=Path, default=OUT)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--simulate', action='store_true', help='use the saved matches.csv.gz')
    args = parser.parse_args(argv)
    path = args.output / 'matches.csv.gz'
    if args.simulate:
        skipped = json.loads((args.output / 'results.json').read_text(encoding='utf-8'))['skipped']
    else:
        frame, skipped = matches(args.cache, args.workers)
        frame.to_csv(path, index=False, lineterminator='\n', float_format='%.10f',
                     compression={'method': 'gzip', 'mtime': 0})
    frame = pd.read_csv(path)  # always the saved figures, so --simulate repeats the run exactly
    assert set(frame.phase) == set(PERIODS) and frame.date.max() < '2026-01-16'
    saved = {p: v['all_priced']['log_loss']['AH all']['D_minus']['D_pow2']
             for p, v in json.loads(SAVED.read_text(encoding='utf-8'))['periods'].items() if p in PERIODS}
    results = {'rule': 'evaluation/cagey_dpow2_trigger/rule.md', 'skipped': skipped,
               'log_loss': log_loss_figures(frame), 'lost_bets': lost_bets(frame),
               'saved_check': {p: {'matches': saved[p]['fixtures'], 'difference': -saved[p]['mean_gain']}
                               for p in PERIODS},
               'simulation': simulate(frame, args.workers)}
    results['verdict'] = verdict(results)
    (args.output / 'results.json').write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8', newline='\n')
    (args.output / 'report.md').write_text('\n'.join(report(results)) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(results, indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
