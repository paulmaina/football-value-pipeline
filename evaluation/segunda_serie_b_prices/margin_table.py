"""Segunda and Serie B in the leagues study at a few fixed margins: the table behind rule.md's limits.

Results to 30 June 2025 only, the matches of `evaluation/more_leagues/matches.csv.gz`; no recorded price is read. The cache
is the study's own build (`more_leagues.py build`: study.pkl). A margin of 3.9 means 3.9% on the main handicap line and the
same rise over today's leagues' live margin on every other line, as in the study's section 5.

    python evaluation/segunda_serie_b_prices/margin_table.py --cache FOLDER
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
sys.path[:0] = [str(OUT.parent / 'more_leagues')]

import pandas as pd  # noqa: E402

import more_leagues as ml  # noqa: E402

PAIR = ['Segunda', 'Serie B']
MARGINS = (2.5, 3.9, 4.5, 5.0, 6.0)
TREBLES_AT = (2.5, 3.9, 5.0)  # a hundred draws a day: the slow part


def figures(item: dict) -> list:
    return [item['value'], item['low'], item['high']]


def one_margin(main: float, data: dict, frame: pd.DataFrame, fits: list, folder: Path, workers: int, trebles: bool) -> dict:
    parts = []
    for league in PAIR:
        at = [i for i in frame.index[frame.league.eq(league)] if 'prices' in fits[i]]
        fixtures = ml.fixture_table(frame.loc[at])
        priced = [{**fits[i], 'prices': ml.at_margin(fits[i]['prices'], main)} for i in at]
        parts.append((fixtures, ml.market_offers(fixtures, priced, main - ml.LIVE_MAIN)))
    both = ml.listed(ml.joined([(data['today']['fixtures'], data['today']['offers']), *parts]))
    fx, offers = both['fixtures'], both['offers']
    rows, saved = ml.nominations(offers, ml.TODAYS_RULES), folder / f'{main:.2f}.pkl'
    pickle.dump({'now': (rows, fx)}, open(saved, 'wb'), protocol=5)
    sets = {'today': list(ml.TODAY), 'pair': [*ml.TODAY, *PAIR], **{f'with {league}': [*ml.TODAY, league] for league in PAIR}}
    jobs = [(k, 'now', v, ml.START, ml.TODAYS_RULES) for k, v in sets.items()]
    jobs += [(league, 'now', [league], pd.Timestamp('2019-07-01'), {**ml.TODAYS_RULES, 'target': ml.NO_LIMIT}) for league in PAIR]
    picks = ml.arms(saved, jobs, min(workers, len(jobs)))
    sums, span = {k: ml.day_sums(v, k) for k, v in picks.items()}, ml.pt.Weeks(fx.loc[fx.date >= ml.START, 'week'])
    fixed, today = set(picks['today'].day), sums['today']
    if int(today.picks.sum()) != json.loads((ml.OUT / 'results.json').read_text(encoding='utf-8'))['masters']['today']['picks']:
        raise ValueError("today's master differs from the study's")
    base, out = ml.level(today, span, 3, fixed), {'own': {}, 'master': {}}
    for league in PAIR:
        own = ml.own_level(sums[league], ml.pt.Weeks(fx.loc[fx.league.eq(league), 'week']), len(ml.SEASONS))
        out['own'][league] = {'picks': own['picks'], 'picks_a_match': own['picks'] / int(fx.league.eq(league).sum()),
                              'lost': own['lost']['value'], 'predicted': own['predicted_lost'], 'gap': own['gap']['value'],
                              'gap_high90': own['gap']['high90'], 'return': own['return']['value'],
                              'return_95': [own['return']['low'], own['return']['high']]}
    for name in (*[f'with {league}' for league in PAIR], 'pair'):
        level = ml.level(sums[name], span, 3, fixed)
        out['master'][name] = {'nine_more': level['nine_a_season'] - base['nine_a_season'],
                               'lost_change': figures(ml.change(sums[name], today, span)),
                               'return_change': figures(ml.change(sums[name], today, span, 'ret')), 'share_nine': level['share_nine']}
    if trebles:
        late = (fx.date >= ml.START).to_numpy()
        lucky = ml.lucky_days([(k, rows.loc[(late & fx.league.isin(v).to_numpy())[rows.fi]], fx, picks[k], offers, 'lucky-picks-v13')
                               for k, v in sets.items()], workers)
        arm = {k: lucky.loc[lucky.arm.eq(k)] for k in sets}
        out['trebles'] = {k: {'lost_change': figures(ml.change(arm[k], arm['today'], span, 'trebles_lost', 'trebles')),
                              'return_change': figures(ml.change(arm[k], arm['today'], span, 'trebles_ret', 'trebles'))}
                          for k in list(sets)[1:]}
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--margins', type=float, nargs='+', default=MARGINS)
    parser.add_argument('--output', type=Path, default=OUT / 'margins.json')
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args(argv)
    data = pickle.load(open(args.cache / 'study.pkl', 'rb'))
    frame = pd.read_csv(ml.OUT / 'matches.csv.gz', dtype={'Season': str}, low_memory=False).assign(early=False)
    frame = frame.loc[frame.league.isin(PAIR)].reset_index(drop=True)
    if pd.to_datetime(frame.Date).max() >= ml.END:
        raise ValueError('a match from 1 July 2025 on reached the table')
    fits = ml.fit_all(frame, args.workers)
    with tempfile.TemporaryDirectory() as folder:
        result = {f'{m:.2f}': one_margin(m, data, frame, fits, Path(folder), args.workers, m in TREBLES_AT) for m in args.margins}
    ml.write_json(args.output, result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
