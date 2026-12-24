# January check of Pinnacle's handicap ladder: the rule

Written 24 December 2026, before any code for it and before any figure. Asked for by Paul (`docs/plan.md`, open item 20; J0 in
the [audit](../pipeline_tightening/report.md), section 9). It reads prices only, never a result. It changes no pick, rating,
rule or holdout, whatever it shows.

**The question.** Does our rating still agree with Pinnacle's own price on each handicap line, on matches the audit never saw?

## 1. What was known when this was written

Part A1 of the audit, on matches of 3 November to 10 December 2026 in Europe and before 2 December in the domestic leagues. The
gap is our rating minus Pinnacle's own margin-free price, in points:

| A1's figure | Matches | Lines | Gap (95% interval) |
| --- | ---: | ---: | ---: |
| Domestic, lines the lists nominated | 149 | 232 | −0.6 (−0.7 to −0.5) |
| Domestic, lines the lists can take | 161 | 671 | −0.6 (−0.7 to −0.5) |
| Europe, lines the lists nominated | 76 | 109 | +0.2 (−0.1 to +0.5) |
| Europe, lines the lists can take | 96 | 355 | +0.2 (0.0 to +0.4) |

- A1's figure for nominated lines in Europe has no upper limit on the odds. This check uses today's limit of 1.50 everywhere, so
  the same figure is worked out again on A1's own matches, at that limit, to compare with.
- A1 had no Championship match: the lists take the Championship since 14 December.
- Also seen: how many matches of the three competitions the archived runs hold, and their dates and club names. No price of a
  match from 18 December on.

## 2. Matches

- Championship, Champions League and Europa League. No holdout covers them on these dates.
- Kickoff from 18 December 2026, 00:00 UTC, until the day of the run: up to 00:00 UTC that day, so a match still to come that day
  is left out.
- Run from 29 January 2027, not before. That is six weeks after 18 December.
- **At least 100 matches** with a price on one or more lines the lists can take, the three competitions together. With fewer, the
  check says how many there are, shows no gap, saves nothing and waits.
- A match counts once, on its last usable run. If it was archived twice, under a second spelling or a new date, the later one counts.
- The other eight domestic leagues are never read from 2 December on, nor the recorded prices of Segunda and Serie B at all.
- It is done once. Later matches are not added.

## 3. Method: A1's, unchanged

- For each match, the last archived run before kickoff whose Pinnacle prices give a score grid; an earlier run if the last one doesn't.
- Every handicap line from −3 to +3 that Pinnacle quotes on both sides, each side counted, when the two prices add up to a margin
  between 0% and 12%.
- **Our rating** is the chance the market rating gives the line, refunds left out: today's goal-margin correction for domestic
  matches (`D_pow2`), the older one for Europe (`D`), as in A1. If a live rating changes before the run, this check still measures
  these two.
- **Pinnacle's own price** is that line's two prices with the margin taken out by the method our rating uses: the power method for
  domestic matches, the simple one for Europe.
- **Lines the lists can take:** odds above 1.20 and at most 1.50, no minus quarter or half line.
- **Lines they nominated:** those among them that the research list or the cagey list nominated in that run.
- Intervals are 95% and resample whole matches: 2,000 samples, seed 136.

## 4. What is shown

Each figure with its matches, its lines and its interval, beside A1's:

1. The gap by competition, on the lines the lists can take and on the lines they nominated: Championship, Champions League, Europa
   League, and the two European ones together.
2. The gap by line, on the lines the lists can take: Championship, and Europe together. A line needs at least 10 matches, as in A1.
3. How many of those lines would cross the 0.75 safe bar on Pinnacle's own price.
4. The Championship again with the simple method on Pinnacle's side: in A1 that turned the sign round (−0.6 became +0.6).

The Championship is compared with A1's domestic figure, Europe with A1's European one. A1's own figures are never changed.

## 5. The size that matters

As in A1: **1 point or more, either way, on the lines the lists nominated, with the interval clear of zero.** This is asked twice, for
the Championship and for Europe together. Everything else is description.

- Below that size, our rating still agrees with Pinnacle's ladder.
- At or above it, the report says so, and by how much. Nothing is changed, and no new rating is tried: that would need its own rule
  and Paul's approval.

## 6. Before the run

The code is tested only on the matches A1 used, and must give A1's figures again. It is not run on any match from 18 December on
until the day.
