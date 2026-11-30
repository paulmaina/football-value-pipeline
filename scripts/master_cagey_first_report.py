"""Cagey-first master (master-cagey-first-v1) against today's master (master-new-fill-rule-v4), offline replay.

docs/plan.md, Phase 4e. Offline evaluation only: the live master, both shortlists and every pick are unchanged.
No holdout row is read: the matches come from a locked harness pass (scripts/ah_blend_report.build_dataset, which
skips every holdout match before its prices or result are read), and the script refuses any holdout row; Pinnacle
closing prices are read only for those matches.

Per match: the cagey tier is D_pow2 (D where its power fit failed, as live), research is C6 (live research v5),
Pinnacle's margin-free reference is M. Each gameweek is selected on its own matches.
  * Today's master: evaluation_harness.master_fixture / master_select_week ('fill_current', the live rule), research
    C6, the odds floor 1.20 that both live lists use, on the real quoted offers (Home win, Away win, main AH line).
  * Candidate (a) 'real offers': the same four offers, selected by master_cagey_first.select.
  * Candidate (b) 'all lines': (a) plus every AH line -3.00..+3.00 both sides (1X/X2 at +0.5), priced synthetically
    as rule cagey-events-v1 does (M's fair price over Pinnacle's average AH margin), as live sees every alternate.
Prices in the Bet365 period (from 16 Jan 2026, retrospective) are synthetic Pinnacle-like, as in the master backtest.

Hit rate (full win, no loss), flat-stake ROI per bet and closing-line value (Pinnacle closing, power de-vig; real
Pinnacle-period prices only) with 95% intervals, whole weeks resampled. Development decides, validation checks,
retrospective is a diagnostic.

    python scripts/master_cagey_first_report.py --dataset <path.jsonl.gz> --output evaluation/master_cagey_first
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))

import ah_blend as ab  # noqa: E402
import evaluation_harness as eh  # noqa: E402
import historical_benchmark as hb  # noqa: E402
import market_implied as mi  # noqa: E402
import market_screens  # noqa: E402
import master_cagey_first as cf  # noqa: E402
import master_reconciliation as mr  # noqa: E402
from ah_close_backtest import effective_probability, outcome_probabilities, settle  # noqa: E402

VERSION = 'master-cagey-first-report-v1'
PERIODS = ('development', 'validation', 'retrospective')
SUPPORT = [int(v) for v in ab.SUPPORT]
CLOSING = {'hda': ('PSCH', 'PSCD', 'PSCA'), 'ah': ('AHCh', 'PCAHH', 'PCAHA')}
VARIANTS = ('real_offers', 'all_lines')
PICK_COLUMNS = ['list', 'phase', 'week', 'league', 'fixture_key', 'market_book', 'market', 'handicap_side',
                'handicap_line', 'offered_decimal_odds', 'real_price', 'tier', 'rank', 'cagey_no_loss_probability',
                'cagey_profit_probability', 'cagey_expected_return', 'cagey_price_label',
                'research_no_loss_probability', 'research_check', 'research_warning', 'screen_tags', 'return',
                'full_win', 'no_loss', 'clv']


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------

def load(dataset: Path, cache: Path, cfg) -> list:
    if not dataset.exists():
        import ah_blend_report
        ah_blend_report.save_dataset(ah_blend_report.build_dataset(cache, cfg), dataset)
    rows = __import__('ah_blend_report').load_dataset(dataset)
    if any(r['phase'] not in PERIODS for r in rows):
        raise ValueError('The cagey-first replay scored a period outside development, validation, retrospective')
    return rows


def closing_prices(rows, cache: Path, cfg) -> dict:
    """Pinnacle closing 1X2 and AH (line, home, away) by fixture key, for the dataset's (never holdout) matches."""
    keys = {r['fixture_key'] for r in rows}
    out = {}
    for league in cfg['leagues']:
        data, _, _ = hb.load_history(cache, league, {**cfg, 'test_end_exclusive': cfg['end_exclusive']})
        data = data.loc[[eh.fixture_key(league, row) in keys for row in data.itertuples()]]
        for _, row in data.iterrows():
            values = {k: [pd.to_numeric(row.get(c), errors='coerce') for c in cols] for k, cols in CLOSING.items()}
            out[eh.fixture_key(league, row)] = {k: [float(v) for v in vals] if all(np.isfinite(vals)) else None
                                                for k, vals in values.items()}
    return out


def fixture(row) -> dict:
    """A dataset row as the harness master functions read it: D is the live cagey grid (D_pow2, else D)."""
    dist = row['dist']
    cagey = dist['D_pow2'] if dist['D_pow2'] is not None else dist['D']
    _, _, home, away = row['fixture_key'].split('|')
    return {**{k: row[k] for k in ('phase', 'week', 'league', 'fixture_key', 'market_book', 'hda', 'ah', 'margin')},
            'date': row['date'], 'home_team': home, 'away_team': away,
            'D': None if cagey is None else [SUPPORT, cagey], 'M': [SUPPORT, dist['M']],
            'C6': None if dist['C6'] is None else [SUPPORT, dist['C6']]}


def synthetic_margins(rows) -> dict:
    pre = [r for r in rows if r['market_book'] == 'pinnacle']
    return {'hda': float(np.mean([sum(1 / p for p in r['hda']) - 1 for r in pre])),
            'ah': float(np.mean([sum(1 / p for p in r['ah'][1:]) - 1 for r in pre]))}


def clv(closing, f, market, side, line, price, real) -> float | None:
    """Offered price x Pinnacle's margin-free closing probability - 1 (power de-vig), real Pinnacle prices only. For
    an AH line the closing line must be the same line; its probability is the margin-free two-way share."""
    if not real or closing is None:
        return None
    if market in ('Home win', 'Away win') and closing['hda'] is not None:
        h, _, a = mi.devig_three_way(*closing['hda'], method=mi.DEVIG_POWER)
        return price * (h if side == 'home' else a) - 1
    if market.startswith('Asian Handicap') and closing['ah'] is not None:
        close_line, ph, pa = closing['ah']
        if abs((close_line if side == 'home' else -close_line) - line) > 1e-9:
            return None
        qh, qa = mi.devig_two_way(ph, pa, method=mi.DEVIG_POWER)
        return price * (qh if side == 'home' else qa) - 1
    return None


# ---------------------------------------------------------------------------
# Today's master
# ---------------------------------------------------------------------------

def baseline_config():
    rcfg = copy.deepcopy(mr.load_config())
    rcfg['execution']['min_odds_exclusive'] = 1.2  # both live lists take odds above 1.20 since 24 Nov 2026
    return rcfg


def baseline(fixtures, synthetic, closings) -> pd.DataFrame:
    rcfg = baseline_config()
    weeks = {}
    for f in fixtures:
        rows = eh.master_fixture(f, rcfg, synthetic if f['market_book'] == 'bet365' else None, 'C6', None,
                                 'fill_current')
        weeks.setdefault((f['phase'], f['week']), []).extend(rows)
    by_key = {f['fixture_key']: f for f in fixtures}
    picks = []
    for key in sorted(weeks):
        for row in eh.master_select_week(weeks[key], rcfg, 'fill_current'):
            if row.get('new_master_decision') != 'SHORTLISTED':
                continue
            f = by_key[row['fixture_key']]
            real = f['market_book'] == 'pinnacle'
            side, line = row['handicap_side'], row['handicap_line']
            won, lost = settle(f['margin'] if side == 'home' else -f['margin'], line)
            picks.append({'list': 'today', **{k: row[k] for k in ('phase', 'week', 'league', 'fixture_key',
                                                                   'market_book', 'market', 'handicap_side',
                                                                   'handicap_line', 'offered_decimal_odds')},
                          'real_price': real, 'tier': row['new_master_tier'], 'rank': row['new_master_rank'],
                          'cagey_no_loss_probability': row.get('cagey_no_loss_probability'),
                          'cagey_profit_probability': row.get('cagey_profit_probability'),
                          'cagey_expected_return': row.get('cagey_expected_return'),
                          'research_no_loss_probability': row.get('research_no_loss_probability'),
                          'return': row['return'], 'full_win': float(won == 1), 'no_loss': float(lost == 0),
                          'clv': clv(closings.get(f['fixture_key']), f, row['market'], side, line,
                                     row['offered_decimal_odds'], real)})
    return pd.DataFrame(picks, columns=PICK_COLUMNS)


# ---------------------------------------------------------------------------
# Candidate
# ---------------------------------------------------------------------------

def synthetic_price(f, side, line, margin) -> float | None:
    margins = np.asarray(f['M'][0], int)
    fair = outcome_probabilities(margins if side == 'home' else -margins, np.asarray(f['M'][1], float), line)
    q = effective_probability(fair)
    if fair['p_win'] + fair['p_half_win'] + fair['p_loss'] + fair['p_half_loss'] <= 0 or q <= 0:
        return None
    return 1 / (q * (1 + margin))


def label(side, line) -> str:
    if abs(line - .5) < 1e-9:
        return 'Double Chance 1X' if side == 'home' else 'Double Chance X2'
    return f'Asian Handicap {side.title()} {line:+.2f}'


def offers(f, synthetic, variant, lines, ah_margin) -> list:
    """(a) the harness's real offers (eh.master_offers); (b) plus every other line, synthetically priced."""
    out = [{**o, 'real': f['market_book'] == 'pinnacle'} for o in
           eh.master_offers(f, synthetic if f['market_book'] == 'bet365' else None)]
    if variant == 'all_lines':
        present = {(o['side'], round(o['line'] * 4)) for o in out}
        h, d, a = mi.devig_three_way(*f['hda'])
        binary = {('home', .5): h + d, ('away', .5): d + a}
        for side in ('home', 'away'):
            for line in lines:
                if (side, round(line * 4)) in present:
                    continue
                price = synthetic_price(f, side, line, ah_margin)
                if price is not None:
                    out.append({'group': 'asian_handicap', 'market': label(side, line), 'side': side, 'line': line,
                                'price': price, 'binary': binary.get((side, line)), 'real': False})
    return out


def candidate_rows(f, synthetic, variant, lines, ah_margin, closings, ccfg) -> list:
    lo, hi = ccfg['execution']['min_odds_exclusive'], ccfg['execution']['max_odds_inclusive']
    prices = {'home': f['hda'][0], 'away': f['hda'][2], 'home_draw': synthetic_price(f, 'home', .5, ah_margin)}
    rows = []
    for o in offers(f, synthetic, variant, lines, ah_margin):
        cagey = eh._mass(f['D'], o['side'], o['line']) if f['D'] is not None else None
        research = eh._mass(f['C6'], o['side'], o['line']) if f['C6'] is not None else None
        row = {'phase': f['phase'], 'week': f['week'], 'league': f['league'], 'fixture_key': f['fixture_key'],
               'market_book': f['market_book'], 'kickoff_utc': f['date'], 'home_team': f['home_team'],
               'away_team': f['away_team'], 'market': o['market'], 'handicap_side': o['side'],
               'handicap_line': o['line'], 'offered_decimal_odds': o['price'], 'real_price': o['real']}
        row.update(cf.assess(research, cagey, o['price'], 0., ccfg))
        # The cagey tier's price guard (cagey_market_basis.annotate), as the harness applies it to the cagey list.
        guard = 1 / o['binary'] if o['binary'] else row['cagey_fair_odds']
        row[f'{cf.PREFIX}_executable'] = bool(lo < o['price'] <= hi and (guard is None or o['price'] <= 1.15 * guard))
        row['screen_tags'] = ';'.join(market_screens.screen_tags(
            {'market': o['market'], 'handicap_side': o['side'], 'handicap_line': o['line']}, prices, ccfg['screens']))
        won, lost = settle(f['margin'] if o['side'] == 'home' else -f['margin'], o['line'])
        row.update({'return': float(won * (o['price'] - 1) - lost), 'full_win': float(won == 1),
                    'no_loss': float(lost == 0),
                    'clv': clv(closings.get(f['fixture_key']), f, o['market'], o['side'], o['line'], o['price'],
                               o['real'])})
        rows.append(row)
    return rows


def candidate(fixtures, synthetic, variant, lines, ah_margin, closings, ccfg) -> pd.DataFrame:
    weeks = {}
    for f in fixtures:
        weeks.setdefault((f['phase'], f['week']), []).extend(
            candidate_rows(f, synthetic, variant, lines, ah_margin, closings, ccfg))
    picks = []
    for key in sorted(weeks):
        rows = cf.select(weeks[key], ccfg, match_key='fixture_key')
        picks += [{**r, 'list': variant, 'tier': r[f'{cf.PREFIX}_tier'], 'rank': r[f'{cf.PREFIX}_rank']}
                  for r in rows if r[f'{cf.PREFIX}_decision'] == 'SHORTLISTED']
    return pd.DataFrame(picks).reindex(columns=PICK_COLUMNS)


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def stats(frame: pd.DataFrame, weeks: int | None = None) -> dict:
    if frame.empty:
        return {'picks': 0}
    with_clv = frame.loc[frame.clv.notna()]
    out = {'picks': int(len(frame)), 'fixtures': int(frame.fixture_key.nunique()),
           'mean_odds': float(frame.offered_decimal_odds.mean()),
           'full_win_rate': float(frame.full_win.mean()), 'no_loss_rate': float(frame.no_loss.mean()),
           'mean_cagey_no_loss': float(pd.to_numeric(frame.cagey_no_loss_probability, errors='coerce').mean()),
           'mean_cagey_expected_return': float(pd.to_numeric(frame.cagey_expected_return, errors='coerce').mean()),
           'roi': eh._week_ratio(frame), 'clv_picks': int(len(with_clv)),
           'clv': eh._week_ratio(with_clv, 'clv') if len(with_clv) else None}
    if weeks:
        out.update(weeks=weeks, picks_per_week=float(len(frame) / weeks))
    return out


def difference(a, b, value='return'):
    """mean(a) - mean(b) per bet, the same whole weeks resampled for both (None when either list is empty)."""
    if a.empty or b.empty:
        return None
    return eh._difference(a.assign(**{value: a[value].astype(float)}), b.assign(**{value: b[value].astype(float)}),
                          value)


def summary(lists: dict, fixtures) -> dict:
    out = {}
    for period in PERIODS:
        weeks = len({f['week'] for f in fixtures if f['phase'] == period})
        part = {name: frame.loc[frame.phase.eq(period)] for name, frame in lists.items()}
        section = {'weeks': weeks, 'fixtures': sum(f['phase'] == period for f in fixtures)}
        for name, frame in part.items():
            per_week = frame.groupby('week').size().reindex(sorted({f['week'] for f in fixtures
                                                                    if f['phase'] == period}), fill_value=0)
            entry = stats(frame, weeks)
            entry['short_weeks'] = int((per_week < 15).sum())
            entry['by_tier'] = {str(t): stats(g) for t, g in frame.groupby('tier')}
            entry['by_real_price'] = {('real' if k else 'synthetic'): stats(g) for k, g in frame.groupby('real_price')}
            if name != 'today':
                tags = frame.assign(tag=frame.screen_tags.fillna('').str.split(';')).explode('tag')
                entry['by_screen'] = {t: stats(g) for t, g in tags.groupby('tag') if t}
                entry['untagged'] = stats(frame.loc[frame.screen_tags.fillna('').eq('')])
                entry['by_research_check'] = {str(k): stats(g) for k, g in frame.groupby('research_check')}
                entry['research_warning'] = stats(frame.loc[frame.research_warning.astype(bool)])
                entry['minus_today'] = {'roi': difference(frame, part['today']),
                                        'clv': difference(frame.loc[frame.clv.notna()],
                                                          part['today'].loc[part['today'].clv.notna()], 'clv')}
            section[name] = entry
        out[period] = section
    return out


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def pct(v, digits=1, sign=False):
    return '–' if v is None else f'{100 * v:{"+" if sign else ""}.{digits}f}%'


def ci(entry, sign=True):
    if not entry or entry.get('value') is None:
        return '–'
    text = pct(entry['value'], 1, sign)
    if entry.get('interval_95'):
        lo, hi = entry['interval_95']
        text += f' ({pct(lo, 1, sign)} to {pct(hi, 1, sign)})'
    return text


def row_line(name, s):
    if not s or not s.get('picks'):
        return f'| {name} | 0 | | | | | | |'
    return (f"| {name} | {s['picks']} | {s['mean_odds']:.2f} | {pct(s['full_win_rate'])} | {pct(s['no_loss_rate'])} "
            f"| {pct(s['mean_cagey_no_loss'])} | {ci(s['roi'])} | {ci(s.get('clv'))} ({s['clv_picks']}) |")


HEADER = ['| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) '
          '| CLV (95%) (picks with a close) |', '|---|---|---|---|---|---|---|---|']
NAMES = {'today': "Today's master (v4)", 'real_offers': 'Cagey-first, real offers', 'all_lines': 'Cagey-first, all lines'}


def report(result) -> str:
    s = result['periods']
    lines = ['# Cagey-first master against today\'s master (offline replay)', '',
             f"{VERSION}; rule {cf.VERSION} (`master_cagey_first_config.json`). Offline only: the live master, both "
             'shortlists and every pick are unchanged. No holdout row was read (locked harness pass; dataset sha256 '
             f"`{result['dataset']['sha256']}`, {result['dataset']['fixtures']:,} matches).", '',
             '- Cagey tier D_pow2 (D where its power fit failed, as live), research C6, Pinnacle reference M; one '
             'pick per match, 15 per gameweek, odds above 1.20 and up to 2.00, flat stakes, no cost.',
             "- Today's master: the live rule (master-new-fill-rule-v4) as the master backtest replays it, on the real "
             'quoted offers (Home win, Away win, main AH line both sides).',
             '- Cagey-first, real offers: the same offers. Cagey-first, all lines: plus every AH line -3.00..+3.00 '
             '(1X/X2 at +0.5) priced synthetically (M\'s fair price over Pinnacle\'s average AH margin), as live sees '
             'every alternate line. Synthetic-price returns are model returns, not market returns.',
             '- The cagey correction (D and D_pow2) was fitted on matches to 30 Jun 2025, so on development it is '
             'in-sample and favours any rule that follows it more closely: validation (1 Jul 2025 - 15 Jan 2026) is '
             'the first clean period.',
             '- Retrospective (from 16 Jan 2026) is priced Bet365-to-Pinnacle synthetically: diagnostic only.',
             '- CLV: offered price x Pinnacle\'s margin-free closing probability (power) - 1; real Pinnacle-period '
             'prices only, AH only when the closing main line is the same line.',
             f"- Research fill: {result['research_fill_note']}", '']
    for period in PERIODS:
        sec = s[period]
        lines += [f'## {period.title()} ({sec["fixtures"]:,} matches, {sec["weeks"]} weeks)', '', *HEADER]
        for name in ('today', *VARIANTS):
            lines.append(row_line(NAMES[name], sec[name]))
        lines += ['', '| List | Picks per week | Weeks short of 15 | Candidate minus today: ROI (95%) | CLV (95%) |',
                  '|---|---|---|---|---|']
        for name in ('today', *VARIANTS):
            e = sec[name]
            diff = e.get('minus_today', {})
            lines.append(f"| {NAMES[name]} | {e.get('picks_per_week', 0):.1f} | {e.get('short_weeks', 0)} | "
                         f"{ci(diff.get('roi')) if diff else '–'} | {ci(diff.get('clv')) if diff else '–'} |")
        for name in ('today', *VARIANTS):
            e = sec[name]
            lines += ['', f'### {NAMES[name]}: by tier and price source', '', *HEADER]
            for t, st in e.get('by_tier', {}).items():
                lines.append(row_line(f'tier: {t}', st))
            for t, st in e.get('by_real_price', {}).items():
                lines.append(row_line(f'{t} price', st))
            if name != 'today':
                for t, st in e.get('by_screen', {}).items():
                    lines.append(row_line(f'screen: {t}', st))
                lines.append(row_line('no screen tag', e.get('untagged')))
                for t, st in e.get('by_research_check', {}).items():
                    lines.append(row_line(f'research {t}', st))
                lines.append(row_line('research warning (8+ points below)', e.get('research_warning')))
        lines.append('')
    return '\n'.join(lines) + '\n'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation' / 'master_cagey_first')
    parser.add_argument('--cache', type=Path, default=ROOT / '.football_cache')
    args = parser.parse_args(argv)
    cfg = json.loads((ROOT / 'evaluation_harness_config.json').read_text(encoding='utf-8'))
    rule = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']
    rows = load(args.dataset, args.cache, cfg)
    fixtures = [fixture(r) for r in rows]
    no_cagey = sum(f['D'] is None for f in fixtures)
    closings = closing_prices(rows, args.cache, cfg)
    synthetic, ccfg = synthetic_margins(rows), cf.load_config()
    ah_margin = rule['synthetic_ah_margin']['pinnacle']['margin']
    lists = {'today': baseline(fixtures, synthetic, closings)}
    for variant in VARIANTS:
        lists[variant] = candidate(fixtures, synthetic, variant, rule['lines'], ah_margin, closings, ccfg)
    result = {'version': VERSION, 'rule': cf.VERSION,
              'dataset': {'fixtures': len(rows), 'sha256': hashlib.sha256(args.dataset.read_bytes()).hexdigest(),
                          'no_cagey_view': no_cagey, 'with_pinnacle_close': sum(v['hda'] is not None
                                                                                for v in closings.values())},
              'synthetic_margins': synthetic, 'synthetic_ah_margin': ah_margin,
              'research_fill_note': (f'{no_cagey} replayed matches have no cagey view, so research fill '
                                     + ('cannot be measured here; live it applies only where the cagey fit fails.'
                                        if no_cagey == 0 else 'is measured on them.')),
              'periods': summary(lists, fixtures)}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'summary.json').write_text(json.dumps(result, indent=1, sort_keys=True, default=float) + '\n',
                                              encoding='utf-8')
    (args.output / 'report.md').write_text(report(result), encoding='utf-8')
    pd.concat(lists.values(), ignore_index=True).to_csv(args.output / 'picks.csv', index=False)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
