# Out-of-date Pinnacle prices: rule

Written 23 December 2026 and committed before any match result was joined to the new prices. Report only: nothing live
reads it, no declaration is written, no ledger is touched, no holdout is opened.

## 1. Why

football-data.co.uk's data page (data.php, updated 21 December 2026) says that since 23/07/2025 Pinnacle's odds in its
files are "systematically out of date relative to odds for other bookmakers", "including both the pre-closing and closing
odds". Validation (1 July 2025 to 15 January 2026) is priced with them. Its first match is on 8 August 2025, so all of
validation falls after that date and none of development (to 30 June 2025) does.

## 2. What was known before this rule was written

Prices only, no result: the gaps between Pinnacle, Bet365 and Betfair Exchange by market, month and league. Closing prices
moved apart after 23 July 2025, mostly from August to October 2025. Early prices barely did. The 2-point size is the one in
Paul's request. The published results of the studies in section 5 were known too: they are what is being re-checked.

## 3. Definitions

- **Margin-free price:** 1/odds divided by their sum, per market (proportional).
- **Gap:** the largest difference between two bookmakers' margin-free prices over a market's outcomes, in points. The
  markets are 1X2, over/under 2.5 and the main Asian handicap line (one line per match in these files, shared by all books).
- **Early / closing:** the files' two sets of odds. Early ones are collected on Friday or Tuesday afternoon.
- **Doubtful match (the rule that decides):** Pinnacle's gap to Bet365 is more than 2.0 points in any of the three
  markets, at either quote time.
- **Doubtful, narrow (shown beside it, decides nothing):** in the same market and at the same quote time, Pinnacle is more
  than 2.0 points from Bet365 *and* from Betfair Exchange. This finds matches where Pinnacle is the odd one out.
- A match without all of Pinnacle's and Bet365's prices at both times can't be judged and is left out of every rerun.

## 4. The reruns

Same matches, same rules, same code as each study. Validation only; development keeps its published figures.

- **As published:** the study's own figures, recomputed first. A rerun counts only if this reproduces them.
- **Rerun 1, Bet365:** Bet365's closing prices in place of Pinnacle's. The margin is removed the way each rating removes it.
  Where a price for a bet is needed, it is Bet365's margin-free price at Pinnacle's own average margin, as
  `scripts/cagey_drift_check.py` does. The price-drift skip needs an earlier price too: it uses Bet365's early price, so
  that a move is never a difference between two bookmakers. Studies that read early prices are also shown with
  Bet365's early prices.
- **Rerun 2, doubtful out:** Pinnacle's prices as before, without the doubtful matches.

Beside them, as context that decides nothing:

- the narrow rule, and November to January only (the months in which the closing gaps were near normal);
- the same number of matches taken out at random (100 draws), because a shorter match day changes the lists by itself;
- Bet365's prices on development, where Pinnacle's are sound: what changing the bookmaker does when nothing is wrong;
- log loss of each bookmaker's own prices against the results, before and after 23 July 2025.

## 5. What is rerun

1. **Pipeline tightening audit** (closing prices): the two rules changed on 22 December 2026 (no price-drift skip; no fill
   below 0.75), alone and together; the other nine rules; the weight of the price move (D3); the rating's level; the cost of an
   early price (A5); the Lucky draw's lost picks and trebles.
2. **D_pow2 against D**, and against no correction (early prices): log loss on all handicap lines; lost bets on the safest line.
3. **The correction's drift check**, window 1 (closing prices).
4. **A2's release guard** and **A2 beyond the market** (early prices).
5. **The monthly refits** of the correction (trained on closing prices from July 2025 on, scored on early ones).
6. **Mismatch tightness** (closing prices).
7. **The lost-pick alarms' spread** and the past-season treble figure on the front page (closing prices).

Every other study and live setting that used the period is listed with the prices it read and a verdict by reasoning,
marked as not rerun.

## 6. Verdicts, fixed now

Intervals are 95%, whole weeks resampled, as in each study.

**A finding that says something makes a difference** (for example, "the drift skip costs lost bets"). In each rerun the estimate
either keeps its direction or not.

- **Stands:** the direction holds in both reruns and each estimate is at least half the published one. In rerun 1, if the
  published interval was clear of zero, it still is. (Rerun 2 has far fewer matches, so losing clearness there alone doesn't count.)
- **Weaker:** the direction holds in both but a condition above fails; or it holds in only one rerun and development, whose
  prices are sound, is clear of zero by itself.
- **Needs redoing:** the direction is lost in both reruns, or in one while development isn't clear by itself.

**A finding that says "no difference", "passes" or "no drift".** The study's own test is applied again in each rerun.

- **Stands:** same answer in both reruns. **Weaker:** same answer in one. **Needs redoing:** same answer in neither.

**Not rerun:** stands if the study didn't read these prices, if its decision doesn't rest on validation, or if it read early
prices only and the early-price reruns (2 and 4) stand; weaker or needs redoing otherwise, with the reason.

A verdict is about the evidence. It changes no rule: that is Paul's decision.
