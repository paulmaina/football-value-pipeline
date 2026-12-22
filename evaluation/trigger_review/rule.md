# Trigger and report review: rule

Written 22 December 2026, before any figure of this review was computed. Evaluation only: nothing live reads it, no
declaration is written, no ledger is touched and nothing is built from it. Script: `scripts/trigger_review.py`.

Aim (Paul): fewer lost bets. **A bet is lost when its net settlement is below zero.** A refund is not a loss, a half loss
is one.

## 1. What was known before this rule was written

- Every published report of 22 December 2026, 11:37 UTC (`football_output_v2/performance/`), and the code of each trigger.
- `evaluation/cagey_dpow2_trigger/` (method and results), `evaluation/pipeline_tightening/` (results on development and
  validation), `evaluation/no_drift_no_fill/`, and the studies listed as settled in the prompt.

So validation is not untouched data. It is out of sample for every threshold fixed below on development.

## 2. Data and locks

| Use | Matches |
|---|---|
| Development | domestic leagues, 1 Aug 2022 - 30 Jun 2025; for UCL/UEL, `evaluation_harness.py --mode european`'s development |
| Validation | domestic leagues, 1 Jul 2025 - 15 Jan 2026; for UCL/UEL, the same mode's validation (UEL only) |
| Live, every league | figures a published report or a committed evidence file already shows. No new cut, plot or score |
| Live UCL/UEL and Championship picks | may be counted per match. No holdout names these leagues from 13 Oct 2026 on, but the cagey refit forward holdout covers "domestic" matches, so Championship picks are only counted, never scored |

Never loaded, scored or plotted: the domestic holdout, the European holdout, both forward holdouts, the cagey refit forward
holdout. The harness runs are the locked ones (no `--declaration`); their retrospective rows (from 16 Jan 2026) are dropped
on reading, and the script stops if a row outside the two periods is left.

Inputs, all rebuilt from committed files with no request to any provider:

1. `evaluation_harness.py --no-loss-candidates C6S2 A2 --cagey-candidates D_pow2`: one log loss per match on AH all lines for
   C (research v4's grid), C6, C6S2, A2, M, D and D_pow2.
2. `evaluation_harness.py --mode european`: the same for CE and CE3n.
3. The tightening audit's tables (`scripts/pipeline_tightening.py build`): every offer with the market, cagey and research
   figures, and today's rules rebuilt from them (`chain`). Today's master is the audit's "both" chain: no drift skip, no
   fill below 0.75, closing quotes.

## 3. How a trigger's life is simulated

As in `evaluation/cagey_dpow2_trigger/`, extended to a trigger's whole life.

- Whole kickoff weeks of development and validation are drawn at random with replacement and put in a row. Weeks keep their
  match days, matches and picks, so matches of one week stay together.
- After every match day the trigger is computed as the code computes it: its own minimum counts, its own interval (2,000
  resamples of whole weeks, the lower or upper 2.5% end).
- **A life** is 40 match weeks (a season) for a trigger with no end. Six and 12 weeks are shown beside it. For European
  matches a life is the matches left this season, in the real calendar (section 6, B3). For a single review it is one look.
- **False alarm:** the share of lives in which it fires at any check when there is no real difference (each value minus the
  overall mean, or results drawn from the ratings themselves). At least 5,000 lives; the standard error is under 0.7 points.
- **Smallest detectable difference:** the real difference at which it fires in 80% of lives, or for a single comparison
  2.80 standard errors, with whole weeks as the unit.
- **Expected date:** the count needed at the average pace since the rule's first run, in days with matches. The domestic leagues
  that stop over Christmas and New Year make early January slower; said where it matters.

## 4. Part A: the questions and the verdicts

Every trigger, review and alarm in the code is listed (24 rows from Part 1's scan of the code). For each: live or not; can it
fire, can it finish; false alarm over its life; smallest detectable difference at its planned size; expected date; the switch,
and whether what it goes back to is better on development and validation.

**Sound** means all four: it judges something live, it can finish, it raises a false alarm at most 5% of the time over its
whole life, and it points to a switch that helps (the thing it returns to would really be better if the trigger is right).

- **KEEP**: sound, or an operating alarm (a fault in the data or the machinery, not a statistical claim) that can fire and
  names an action.
- **REPAIR**: it judges something live and is not sound, and a stated rule makes it sound.
- **RETIRE**: it judges nothing live, or cannot finish, and no repair would tell Paul something another trigger does not.
- **WAIT**: the rule is right, the sample is not there yet and nothing needs changing before it is.

## 5. Part B1: the missing alarm

**Measure.** Lost picks minus predicted lost picks, summed over the graded picks since the alarm started. Predicted is 1 minus
the market no-loss the master ranked by (Lucky_Picks: scored by). One alarm for the master, one for Lucky_Picks.

**Designs, fixed now.** Each compares z = (lost - predicted) / sqrt(f x sum of p(1 - p)) with one boundary, where p is a pick's
predicted chance to lose and f is the week-to-week variance factor measured on development (at least 1).

- D1: all picks since the start, checked at every 100 graded picks.
- D2: the last 200 graded picks, checked at every 100 from 200.
- D3: all picks since the start, checked at 150, 300, 600 and 1,200 only.

Lucky_Picks has fewer picks: its checks are at half these numbers (every 50; last 100 every 50; 75, 150, 300, 600).

**Boundary.** The smallest z that fires in at most 5% of simulated development seasons (40 weeks) when the ratings are exactly
right, taking the larger of two simulations: results drawn independently from the ratings, and real weeks with the mean gap
removed. Rounded up to 0.05.

**Choice.** The design with the fewest median picks to notice losses 5 points above the rating, averaged over a fault present from
the start and a fault that begins after 500 master picks (250 Lucky picks). Within 10% of each other: D3, then D1, then D2,
because fewer checks are easier to follow.

**Shown.** The share of seasons that notice 5 and 10 points, and the median picks and weeks to notice. A fault is added by turning
not-lost picks into lost ones at random until the rate rises by that much.

**Pass.** With the real results the chosen alarm stays quiet in each of the three development seasons and in validation. If it
does not, it is not proposed as it stands.

**Lucky_Picks' history.** The real draw needs research and FotMob facts, so the simulation takes the master's picks of each kickoff
day, plus lines first, at most nine. Its lost and predicted rates are shown beside the audit's rebuilt draw to check that
this stand-in is close.

## 6. Parts B2 to B6

**B2, A2's review.** Three research no-loss ratings (A2, C6S2, C6) on the same matches, development and validation, closing quotes:

1. log loss of the no-loss rating on eligible offers (AH, odds above 1.20 to 1.50, no minus quarter or half line), one mean per
   match;
2. the research list alone and the full master with each rating in its place: lost per 100, predicted lost per 100.

*Replacement.* The one with the lower log loss on development if validation has the same sign. If the difference between them
is not clear of zero on development, the one whose research list's predicted losses are nearer its actual losses on
validation. *Is A2 itself worth keeping:* the same comparison against that replacement.

*Review rule.* Two measures are compared: (i) A2 minus the replacement in that log loss, (ii) lost minus predicted lost on the
research list's own picks. The known bad case is a rating as overconfident as C6S2 was. The review uses the measure that
notices that case with the fewer matches; its size is the smallest of 300, 450, 600, 900, 1,200 (matches, or graded picks) that
notices it at least 80% of the time with at most 5% false alarms at one look, and at least 6 weeks. If none does, the largest
is shown with what it can do and the figure is reported without a trigger.

**B3, CE3n.** CE3n minus CE per match, development and validation of the European mode. False alarm of the current trigger (rechecked
after every match day from 150 matches and 3 weeks) over the matches left this season; false alarm and detectable difference of
one look at 150, 200 and all matches this season. The calendar is UEFA's published one, matches per round as in the format
(18 per competition in a league round). One look is proposed if its false alarm is at most 5% and the current one's is not, or if
it is simply lower at equal power; the size is the largest reached by the end of May 2027 that leaves a decision before next
season's matches.

**B4, STOP REVIEW.** The rule must fire when Pinnacle's own price for the same line moves against the picks after they are taken, and
not because of the margin. Measure: raw closing-line value (price taken / raw closing price - 1). Simulated on the pre-match
and closing quotes of development and validation (audit chain P: picks taken at pre-match quotes, closed at the same line).
Checks at set sizes (300, 600, 1,200 graded picks with a close). Fires when the mean is below zero by z standard errors
(whole weeks) with a z that gives at most 5% false alarms over a season, **and** the mean is at or below -0.5%. Smallest drift
noticed in 80% of seasons is shown. It covers the master and Lucky if their picks are not simply a subset already covered: a
list gets its own banner only if less than 80% of its picks are on another covered list.

**B5, the two cagey reviews.** One review for the cagey tier: every graded pick of the current rule, lost against predicted lost,
with B1's machinery. It is proposed only if it would notice a 5-point fault in at least 20% fewer weeks than the master's alarm, or
if fewer than 80% of the master's picks come from the cagey tier. Otherwise both reviews are retired and B1 covers them.

**B6, reviews that will come due without an answer** (Lucky tier, plus-line, Championship, totals-line stand-in, A2 calibration).
For each: the smallest difference in no-loss it can show at its planned size, with whole weeks as the unit; how often it would
give the wrong answer; the size needed to show 5 and 8 points and when that would be reached at today's pace. A size reached
within 12 months is suggested if it shows 8 points or less. Otherwise: show the figures, no "review due" banner. Lucky's tiers and
plus lines first are Paul's choice, so their reviews can only inform.

## 7. Part C

- C1, C2, C3, C5, C6 are reading and design. Each gap: where it is, what it hides, the fix and its size (small: under a day; medium;
  large). Ranked by what it can cost Paul: a wrong bet or a missed fault first, a misleading figure second, clutter last. C2 runs
  the live checks' own code on committed files only. C3 uses the committed usage log only.
- **C4.** Development and validation, eight leagues, D_pow2 and the uncorrected grid at Pinnacle's pre-match quotes. For every
  window of 507 consecutive matches: (a) wins by three or more below the corrected forecast in all five groups; (b) wins by two or
  more in the most open group at least 9.5 points below the forecast; (c) both. The same in 10,000 seasons where the forecast is
  exactly right, with the live group sizes (25, 64, 108, 172, 138). Normal variation if at least 5% of windows and of the simulated
  runs show (c) or worse; unusual between 1% and 5%; a fault to look for below 1%. Also the forecast against the results over
  all development and all validation matches, by group. Nothing is refitted.

## 8. Part D

At most three ideas, only if a report shows something that is not settled. Each is added to this section with its reason, and
committed, before it is tested. A test compares lost bets per 100 picks with today's master on development (whole weeks resampled,
95% interval with Bonferroni for the number of ideas) and validation. **Pass:** development clear of zero, the same direction on
validation, and at least nine picks on the median normal match day (15 or more matches), as in the audit.

Ideas: none yet.

## 9. How everything is judged

- 95% intervals resample whole kickoff weeks, 2,000 samples, seed 136. Simulations use seed 20261222.
- "No effect" is written only when the interval excludes anything Paul would act on (one lost bet per 100, or five points for a
  review). Otherwise "not shown", always with the smallest difference the data could have shown.
- No new trigger is proposed unless one is retired or repaired, apart from B1 and B2.
- Before the PR, every headline figure is recomputed from the saved results by a second reading (`check`).

## 10. Added after Paul's decisions, before its figures were computed (22 December 2026)

Paul: the count of rules 1 to 3 restarts only when the no-loss rating changes, on 1 August, or after an alarm is dealt with. A
change to a list's selection rules does not restart it, because each pick is judged against its own frozen rating. The
question: does the false-alarm rate still hold when the count runs across such changes?

- **Same seasons as section 5:** 5,000 of 40 development weeks, nothing wrong, by both simulations (results drawn from the
  ratings; real weeks with each version's mean gap removed). The lines and factors stay as chosen.
- **Two kinds of season:** one change at a random week from 5 to 35; and a change every five weeks, as between 28 November and
  22 December 2026, to a version drawn at random.
- **Versions:** the real earlier rules, rebuilt on the same offers and closing quotes by the tightening audit's code (saved in
  `rules.csv.gz`). Master: today's; until 22 December (price-drift skip, places filled below 0.75); until 20 December (odds to
  2.00, minus quarter and half lines too); until 15 December (no 0.75 floor for research fills); until 14 December (other markets
  too). Cagey list: today's; until 20 December; until 14 December. Lucky_Picks: today's rebuilt draws, the audit's draws of the
  rule until 22 December, and section 5's stand-in drawn from the master until 20 December.
- **It holds** if every rate stays at or below 5%. If one does not, that line is raised to the smallest that does.
- **Shown as well:** the four real seasons with the change made at every possible week, in both directions; and how often and how
  fast 5 extra losses per 100 are noticed when the count carries on, against restarting it at each change.
- **Corrected before the full run:** the first text of this section named lists already saved here as the earlier rules. They
  are today's rules at earlier quotes. A trial on 200 seasons had been run with them, and its result is not used.
