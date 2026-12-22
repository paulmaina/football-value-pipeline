# Pipeline tightening audit: rule

Written 22 December 2026, before any outcome figure of this audit was computed. Evaluation only: nothing live reads
it, no declaration is written, no ledger is touched. Script: `scripts/pipeline_tightening.py`.

Aim (Paul): fewer lost bets. **A bet is lost when its net settlement is below zero.** A refund is not a loss, a half
loss is one.

## 1. What was known before this rule was written

- The published weekly price-edge report of 21 December 2026 and the evidence notes behind the December rules
  (`docs/plan.md`, Decisions; `evaluation/odds_cap`, `minus_lines_confirmed`, `safety_changes`, `research_gap`,
  `home_preference`), all on live picks of 3 November to 20 December 2026.
- The results of the settled studies (section 11). Several of them read development and validation, so validation is
  not untouched data. It is out of sample for every fitted number and every December threshold tested here, because
  those thresholds were chosen on live picks of November and December 2026.

**In sample.** The cagey correction was fitted on closing quotes through season 2024/25, and A2's scale and per-family
step on development. So development flatters the *level* of both ratings. It does not flatter a comparison between two
versions of the chain that use the same ratings, except where a rule reads the gap between them.

## 2. Data and locks

| Use | Matches |
|---|---|
| Development | nine domestic leagues, 1 Aug 2022 - 30 Jun 2025 |
| Validation | nine domestic leagues, 1 Jul 2025 - 15 Jan 2026 |
| Live, domestic | graded picks (the committed pick files) with kickoff before 2 Dec 2026 |
| Live, domestic, from 2 Dec 2026 | only figures the weekly report or a committed evidence file already shows |
| UCL/UEL | European development and validation as `evaluation_harness.py --mode european` defines them; live captures and graded picks since 3 Nov 2026 |

Never built, scored or plotted: the domestic holdout (Eredivisie, Primeira Liga, Süper Lig, 16 Jan - 10 Oct 2026), the
European holdout (UCL, 21 Jan 2025 - 12 Oct 2026), both forward holdouts as model scores (domestic from 11 Oct 2026 and
from 2 Dec 2026) and the cagey refit forward holdout (domestic from 10 Dec 2026). The first forward holdout covers
domestic kickoffs of 11 Oct - 1 Dec 2026, and Paul's prompt allows graded picks before 2 Dec. The cautious reading, and
the one earlier studies used (`heads_up_predictive`, `research_fill_policy`): read the committed pick files only,
never score a model on that period's matches. The quote comparison A1 uses archived runs before 2 Dec and reads no result.
The configs show no lock on UCL/UEL matches from 13 Oct 2026: `forward_holdout` and `forward_holdout_2` list the eight
domestic leagues, and the European holdout ends 12 Oct 2026.

Inputs: PR #325's locked build (goal rates, freshness, pre-match quotes, grids; every leakage counter must be 0; its
retrospective rows are dropped on reading) and the closing Pinnacle quotes in `.football_cache`. No API request. The
research model sees no odds.

## 3. The two historical chains

Today's chain, rebuilt with the live functions (`master_reconciliation.classify`, `research_fill`, `research_gap`,
`select`) on every kickoff day, nine leagues pooled:

1. Offers: Asian handicap lines on the ladder within one goal of the main line. The quoted main line keeps its real
   price; **every other line is priced from the margin-free market grid at Pinnacle's live margins, so it is not a real
   quote** (`master_ratio_ladder_backtest.ladder_offers`).
2. Lists: odds above 1.20 and at most 1.50; no minus quarter or half line. The research list nominates its safest line
   by A2's no-loss; the cagey tier its safest per market group by the corrected market no-loss, with its 1.15 price
   guard.
3. Master: research-only nominations need market no-loss 0.75; price-drift skip 0.5 point; research-gap skip 4 points
   with cagey above Pinnacle; step 1 (market no-loss 0.75 or more) with home preference 0.02; then fill (0.50 or more,
   by chance of profit), then risky fill; one pick per match, at most 15.

- **Chain C (primary): selection at closing quotes.** Drift is the line's margin-free win share at the close minus the
  same line's share at the pre-match quote, both from the market grid. It is the only chain where the drift skip can
  run, the correction was fitted on closing quotes, and most live picks are taken within four hours of kickoff.
- **Chain P (repeat): selection at pre-match quotes** (collected on Friday or Tuesday afternoon), without the drift skip.

Differences from live, both chains: one selection per kickoff day instead of several runs a day; no UCL/UEL; no quote
timing checks; no real quotes on lines away from the main line; live drift runs from the opening price to hours before
kickoff on each line's own quotes.

**Real quotes.** At odds up to 1.50 no historical handicap line is a real quote, because the only quoted line sits near
1.90. Results (lost or not) are real; the price decides only which lines qualify and the return. So "real quotes only"
repeats are made on (a) graded live picks before 2 Dec 2026, where possible, and (b) the quoted main line, for questions
about ratings and price moves.

**Normal match day:** a kickoff day with at least 15 matches with usable quotes in the nine leagues.

## 4. How everything is judged

- Main measure: lost bets per 100. Then predicted against actual no-loss, then flat-stake return.
- 95% intervals resample whole kickoff weeks (Monday to Sunday), 2,000 samples, seed 136, both sides of a comparison
  on the same weeks. Corrected intervals use the bootstrap standard error and the Bonferroni normal quantile for the
  number of tests in the part.
- Smallest detectable effect: (corrected quantile + 0.842) x standard error, 80% power. **"Not shown" is written when
  the detectable effect is larger than one lost bet per 100; "no effect" only when the corrected interval lies within
  one lost bet per 100 of zero.**
- **TIGHTEN** needs all of: development improvement in lost bets clear of zero after the correction; same direction on
  validation; median picks on normal match days at least 9 on both periods; and the share of normal match days with
  nine picks not more than 10 percentage points below the full chain's.
- **REMOVE** (a live rule) needs either: it hurts (D1), or its removal keeps lost bets within half a bet per 100 of the
  full chain (upper end of the uncorrected 95% interval) on development, is no worse than that point estimate on
  validation, and does not cut picks.
- WAIT FOR JANUARY: a stated question the new data can answer, with a date. Otherwise LEAVE ALONE.

| Part | Tests counted | Bonferroni quantile |
|---|---:|---:|
| A | 7 (A2: 3 contrasts; A3: 1; A4: 1; A5: 2) | 2.69 |
| B | 10 (B1: 1; B2: 5; B3: 3; B5: 1) | 2.81 |
| C | 3 (C1: 2; C2: 1) | 2.39 |
| D | 19 (D1: 10; D3: 1; D5: 4; D6: 4) | 3.01 |
| E | 12 (E2: 5; E3: 1; E4: 3; E5: 3) | 2.87 |

Every other table is description and decides nothing.

## 5. Part A: how the market no-loss is made

- **Trace.** One archived match with kickoff before 2 Dec 2026, from quotes to the master's ranking figure, function by
  function, recomputed and compared with the stored values.
- **A1, no outcome read.** For each match in archived runs with kickoff before 2 Dec, its last run before kickoff. For
  every AH line where Pinnacle quotes both sides: the grid's win share (win + half of a half win, over win + loss
  shares, pushes out) minus Pinnacle's own margin-free share for that line (the same margin removal as the grid's).
  Mean, mean absolute and 95th percentile difference by line, league and odds; for nominated lines apart; uncorrected
  and corrected grid. **A difference matters** if the mean on nominated lines is 1 point or more with a match-clustered
  95% interval clear of zero.
- **A2.** Events: every ladder line at odds (1.20, 1.50] that today's lists may take. Gap = actual minus predicted
  no-loss. Three contrasts: favourite against underdog (the side with the higher margin-free win chance), home against
  away, plus lines against zero and whole minus lines. Biased if the contrast is clear of zero on development after the
  correction, has the same sign on validation and is at least 1 point. Repeated at (1.20, 2.00] and on the quoted main
  line.
- **A3.** Gap by season and by league, for the chain's master picks. The test: slide a window of 268 consecutive master
  picks (the live graded sample) over development and validation and count how often the gap is at least the live +4.3
  points. "A good month" if at least 2.5% of windows (either sign: 5%) reach it; "a real bias" otherwise.
- **A4.** AUC of the ranking no-loss on master picks against 2,000 simulated seasons where the same ratings are exactly
  right. A model weakness if the actual AUC is below the 2.5% point of the simulations on development and on
  validation. The same simulation at the live sample's size gives the range a perfect model would show there.
- **A5.** On the same lines (chain P's master picks, and every eligible line): log loss of the no-loss rating from
  pre-match quotes against closing quotes (test 1), and lost bets per 100 of chain P against chain C, both without the
  drift skip (test 2).

## 6. Part D: the filters

- **D1, ten rules.** Full chain C against chain C without the rule. Without means: 1. Asian handicap only: home win,
  away win, 1X and X2 also nominated; 2. odds floor: 1.15 (the value it replaced); 3. odds cap: 2.00 (likewise);
  4. minus quarter and half lines allowed; 5. no research-fill floor; 6. no home preference; 7. no drift skip; 8. no
  research-gap skip; 9. no 15-match limit; 10. every nominated offer may be picked, several per match. Each: lost bets
  per 100, return, picks per day, share of all kickoff days and of normal match days with nine picks. **Helps / hurts:**
  the difference is clear of zero on development after the correction with the same sign on validation. **Can't be
  tested on history:** fewer than 30 picks change on development. **No measurable effect** otherwise, with the smallest
  detectable effect.
- **D2.** The chain at nearby values: floor 1.10 to 1.30, cap 1.40 to 2.00, research-fill floor none to 0.80, home
  margin 0 to 0.05 and unlimited, drift 0.25 to 2 points and none, gap 2 to 8 points and none, limit 9 to 20 and none.
  Beside it, nominated offers by band of the rule's own figure. Description only: **no new value is chosen from it.**
- **D3.** Nominated offers before the drift skip: logit(no loss) = a + b logit(closing cagey no-loss) + c x move in
  points. The drift skip has something to work with if c is clear of zero and positive on development after the
  correction and positive on validation. Repeated with Pinnacle's margin-free figure, on every eligible line, and on
  the quoted main line where it did not change (real quotes both times).
- **D4.** Nominations each rule alone would withdraw; how much the sets overlap; picks that change when one rule is
  dropped; one joint test that drops together every rule that meets the REMOVE test singly (reported, not counted).
- **D5.** Lost bets per 100 for step 1 picks and fill picks. Four tests: no fill and a floor of 0.75, 0.78, 0.80, 0.82
  against the full chain.
- **D6, four new criteria,** each with its reason, fixed now:
  - N1 *Lower of two ratings.* Safe and ranked by the lower of the cagey no-loss and Pinnacle's margin-free no-loss.
    Reason: where the correction lifts a line above Pinnacle's own figure, the extra is a model's opinion, so doubt
    should count against the pick. It would also make the research-gap rule's second condition unnecessary.
  - N2 *Quotes that disagree.* Skip a match where the fitted grid misses Pinnacle's own margin-free main handicap share
    by at least 1 point. Reason: every other line is read off that grid, so a poor fit means a less reliable rating.
  - N3 *Thin start of season.* Skip a match where either team has played fewer than five league matches this season.
    Reason: the market and the models have least information about a team then.
  - N4 *Unsure market.* Skip a match whose main handicap overround is above the development 90th percentile of all
    matches. Reason: Pinnacle widens its margin and lowers its limits when it is unsure.
- **D7.** For every normal match day, the best market no-loss available per match at odds above 1.20, the average of
  the best 9 and best 15, and what they lost, beside the master's. Also the arithmetic: at odds 1.20 and Pinnacle's
  margin, the loss chance with no refund and with a typical refund chance.

## 7. Part E: Lucky picks

`lucky_picks.tiered_draw` and `lucky_picks.bets` under `lucky-picks-v10` on chain C's masters, 200 seeds per day (100 for
variants). Each kickoff day is one set (live: one set per betting round). `xi_value` and `referee` come from the FotMob
builder at noon UTC on the match day, from 1 Aug 2023; earlier matches have no facts. Bets settle by
`lucky_multibet.multiplier`; a treble is lost when it returns less than its stake.

- **E1.** Lost per 100 picks and trebles against the no-loss figures' own prediction.
- **E2, five tests,** on days with more than nine master picks (only there does the draw choose): without both-agree
  first, without plus lines first, without the home preference, without the fact weights (2023/24 on), without the
  drift check. Lost bets per 100 picks, v10 minus the variant.
- **E3, one test.** v10 against the nine highest scores. Beside it the cheapest ways to keep randomness: extra pool
  picks of 0, 1, 2 and 4, and top nine with only the grouping random.
- **E4, three tests.** Six picks against nine; doubles against trebles; the safest picks grouped together against random
  groups. Share of bets lost, return per unit, longest losing run (median over seeds).
- **E5, three tests.** Pairs of master picks on one day: the average product of (lost minus its predicted chance,
  level-corrected), for pairs in the same league, kicking off at the same time, and on the same line type, each against
  other pairs. Together more often than chance if clear above zero on development after the correction and positive on
  validation.

## 8. Part C: UCL and UEL

- **C1.** Every live UCL/UEL match since 3 Nov 2026 with a usable last capture before kickoff and a result: no-loss log
  loss over the ladder at odds (1.20, 2.00] for D, D_pow2 and no correction. Two tests, D against each. Every figure with
  its number of matches. Fewer than 300 matches cannot support a change.
- **C2.** A separate step per line family on CE3n (`no-loss-calibration-shrunk-v1`: slope 1 + k(b - 1), level free,
  bounds 0.85 to 1.25), families AH plus and AH zero and minus, walk-forward on European development, then once on
  validation. `evaluation/research_no_loss_model/european_rule.md` chose one pooled slope and no per-family step was
  scored for Europe. Shrinkage k is n / (n + 300) with n the matches behind the fit: chosen now, not tuned. Passes if the
  log-loss gain is clear of zero on development after the correction, positive on validation, and both families' slopes
  are nearer 1 on both.
- **C3.** List what the domestic structure needs in Europe and what is missing.
- **C4.** European graded picks against their predicted no-loss; whether a stricter bar is supported or prudent.

## 9. Part B: domestic research model

- **B1.** Trace; share of matches on the fallback by league and season; test: extra log loss of A2 over the cagey tier on
  fallback matches minus the same on fresh matches, within the same league and season.
- **B2, five tests.** Extra log loss of A2 over the cagey tier in each group against the rest: promoted teams, first five
  matches of a season, a team with three or fewer days since its last stored match, plus lines, Championship. By league
  and line band as description. Manager changes only if the stored data names managers.
- **B3, three tests.** logit(no loss) = a + b logit(cagey) + c z, z signed towards the backed team: squad value gap;
  extreme fatigue (three or fewer days' rest and at least three matches in 14 days, against a rested opponent);
  weakened expected line-up (`xi_value`). An idea adds information if c is clear of zero in the expected direction on
  development after the correction and the same sign on validation. FotMob data start 1 Aug 2023.
- **B4.** For each idea: can the stored history answer it; if not, matches needed and the date.
- **B5, one test.** Chain C with the cagey tier's nominations only against the full chain. With E2's both-agree test, D1's
  gap and fill tests and the settled studies this gives the verdict: rater, warning flag or tie-breaker.

## 10. January section

Candidates, frozen specifications, measures, the holdout each would use up, approvals, commands and earliest dates
(300 matches and 6 weeks; six weeks of line history from 14 Dec 2026 for the full ladder).

## 11. Settled, not run again

`a2_beyond_market`, `ah_blend`, `ah_reliability` (K1, L1, R1), `cagey_margin_sharpen` (S1), `cagey_refit`, `cagey_drift`,
`master_reliability`, `heads_up_predictive`, `fotmob_phase10`, `mismatch_tightness`, `line_ceiling`, `master_strong`,
cagey-first master, C7, C8, C9, C6R, C6F-xG, CE3n-xg and CE3n-NL. One line each in the report; reopened only for an
actual error.
