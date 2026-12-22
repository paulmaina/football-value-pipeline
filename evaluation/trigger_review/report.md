# Trigger and report review

22 December 2026. Report only: nothing live was changed, no locked match was scored, no declaration was written, and nothing here is built until Paul chooses. The questions and pass rules were committed before any figure was computed ([rule.md](rule.md)); what changed after that is listed in section 7.

- **Lost** means a bet whose net settlement is below zero. A refund is not a loss.
- **Per 100** means per 100 picks. Ranges in brackets are 95% intervals from resampling whole weeks.
- **Development** is August 2022 to June 2025. **Validation** is July 2025 to 15 January 2026.
- Live figures come from the reports published on 22 December 2026.

## 1. One page

**Nothing firing today needs action. But nothing would warn you if your picks started losing too often, and most of the reviews you do have can't be trusted.**

### What is firing

| Banner | Act? | Why |
|---|---|---|
| STOP REVIEW, on the value list | No | It counts Pinnacle's margin of about 3% against the picks, so it fires for any list. On past seasons it fired every time. Without the margin, its prices are about level with the closing price (+0.2%). |
| Backup odds credits low | No | 457 credits are left and none are being spent. They cover only about two busy days if both free price feeds fail (section 4, gap 4). |

The banner telling you to roll back the goal-margin correction disappeared in the 16:01 report. That correction now gets one review, in early February.

### Are your picks losing too often?

**No.** Since 16 December the master has lost 7 of 50 graded picks, where its ratings expected about 10. Lucky picks have lost 1 of 23, where about 4 were expected.

Don't plan on that lasting. Over past seasons the master lost 17.6 per 100 against 18.4 predicted (development), and 17.5 against 18.2 (validation). About 18 lost picks in every 100 is normal.

### What can't be trusted

- **Reviews that are checked again at every report.** Each extra look is another chance to fire by luck. With nothing wrong, the domestic research review would call for a rollback in 40% of seasons.
- **Reviews of 50 or 150 picks.** They only see gaps of 10 to 16 per 100, which is far bigger than any fault you are likely to have.
- **"Go back to the older version".** Five of the reviews would send you back to a version that did worse on past seasons.

### What to change first

1. **Add an alarm for lost picks**, one for the master and one for Lucky (section 3, rules 1 and 2). In the simulated seasons it noticed 5 extra losses per 100 after about 9 to 11 weeks, and 10 extra after about 4. It would have stayed quiet in all four past seasons.
2. **Fix the Europa League results loader before 18 February.** From the first knockout match its own check fails. About ten days later Europa League forecasts stop.

### The verdicts

| Verdict | Reviews of picks and models | Operating alarms |
|---|---:|---:|
| KEEP | 1 | 6 |
| WAIT | 1 | 0 |
| REPAIR | 8 | 1 |
| RETIRE | 7 | 0 |

## 2. The trigger table

All 24 triggers found in the code, numbered in the order of the new table in PR #380.

- **False alarm:** how often it fires in a 40-week season when nothing is wrong, given how often it is checked. "Once" means it is judged a single time.
- **Smallest difference:** the real difference it would notice in 80% of cases. "Points" are per 100 picks. Small decimals are log loss, the error of the forecast probabilities.

### Reviews of picks and models

| # | Trigger | Judges something live? | Can it fire and finish? | False alarm | Smallest difference | Due | What you would switch, and would it help? | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | Value list closing prices (STOP REVIEW) | Yes | Fires always, never ends | 100% | – | firing | Nothing to switch | **REPAIR**, rule 4 |
| 2 | Goal-margin correction, one review (D_pow2 against D) | Yes | Yes: 317 of 600 matches, 6 of 12 weeks | 3.3%, once | .0026 is noticed in 96% of cases | 2–8 Feb | Back to the earlier correction. Right if the review says so | **KEEP** |
| 3 | Goal-margin correction, against none | Yes | Fires, never ends (507 matches) | 28% | .0021 over a season | no end | Correction off. It was better than none in both periods | **REPAIR**, rule 7 |
| 4 | Value picks from the correction alone | No: no pick can enter | No: 0 of 50 | – | – | never | – | **RETIRE** |
| 5 | Cagey list returns | Partly: only picks priced above fair, about 3 a week | Slowly: 0 of 50 | 9%, or 13% with a normal margin loss | 11 points of return | late April at the earliest | Cagey list off. 97% of the master's picks are also on it | **REPAIR**, rule 3 |
| 6 | Goals line stand-in | Yes | Yes: 27 of 50 | 18% | 13 points at 50 picks | about 10 Jan | Stand-in off | **REPAIR**, rule 8 |
| 7 | Domestic research model against the older one (v5 against v4) | Mixes three models under one name | Fires, never ends (370 matches) | 40% | .0021 over a season, .0126 at the first check | no end | Back to the older model, which was worse in both periods | **RETIRE**; rule 5 replaces it |
| 8 | Domestic research no-loss ratings (A2 calibration) | Yes | Fills at 116 of 150, but no rule says what follows | – | 10 points | about 24 Dec | None is named | **REPAIR**, rule 5 |
| 9 | The research model before today's (C6S2 against C6) | No: replaced on 16 Dec | Stopped at 147 of 150 | 60% | 3.6 points at the first check | never | Back to an older rating that was worse | **RETIRE** |
| 10 | Value list rule (no-loss rule against v3) | No: rule replaced on 20 Dec | Stopped at 170 matches, 2 of 3 weeks | 33% | 5.5 points at the first check | never | Back to a rule that lost 3.6 more per 100 | **RETIRE** |
| 11 | European research model (CE3n against CE) | Yes | Yes: 72 of 150 matches, 2 of 3 weeks | 23% this season | .044 at the first check | 16–18 Feb | Back to the older model, which was worse in both periods | **REPAIR**, rule 6 |
| 12 | European research model, one competition | Yes | Fires as soon as it likes | 71% | – | – | Nothing to switch | **RETIRE** |
| 13 | Lucky plus lines first | Yes | Yes: 29 and 21 of 150 | once | 13 points | about 31 Jan | Your choice, so it can only inform | **REPAIR**, rule 10 |
| 14 | Lucky groups | Yes | Yes, slowly: 17 and 6 of 150 | once | 13 points | about 20 Jun 2027 | Your choice, so it can only inform | **RETIRE** the banner, keep the figures |
| 15 | Championship | Yes | Yes: 9 of 50 | once | 16 points | about 30 Jan | Take the league out | **REPAIR**, rule 9 |
| 16 | Heads-up facts | Yes, display only | Yes: 175 of 685 | not simulated again: planned in its own study | as planned there | about 26 Feb | Nothing; a fact that passes may be proposed as a rule | **WAIT** |
| 17 | Two master lists side by side | No: one master runs | No | – | – | never | – | **RETIRE** the row while one master runs |

### Operating alarms

These watch the machinery, not the picks, so false-alarm rates don't apply.

| # | Alarm | Status | Verdict |
|---|---|---|---|
| 18 | Closing prices collected | Quiet: 116 of 126 (92%, floor 80%) | **KEEP** |
| 19 | Line history collected | Quiet: 61 of 61 | **KEEP** |
| 20 | Backup odds credits | On since 18 November without a break. It warns under 600, and the balance has never passed 501 | **REPAIR**, rule 11 |
| 21 | Matches without a forecast | Quiet | **KEEP** |
| 22 | Picks without a result | Quiet | **KEEP** |
| 23 | Published file sizes (new in PR #380) | Quiet | **KEEP** |
| 24 | Old model fits | Quiet | **KEEP** |

**Is the older version better?** Below zero means today's version is better.

| Today's version minus the older one | Development | Validation |
|---|---|---|
| Domestic research model, log loss | −0.0046 (−0.0059 to −0.0033) | −0.0033 (−0.0055 to −0.0012) |
| European research model, log loss | −0.0100 (−0.0202 to −0.0005) | −0.0436 (−0.0779 to −0.0106) |
| No-loss rule for the value list, lost per 100 (stand-in, section 7) | −3.6 (−4.2 to −3.0) | −3.6 (−4.8 to −2.1) |
| Goal-margin correction against none, log loss | −0.0020 (−0.0032 to −0.0008) | −0.0035 (−0.0060 to −0.0011) |

## 3. The new and repaired rules

### For every rule below

- Use the graded pick files the reports already build. The latest prediction before kickoff counts, once per match.
- Put picks in kickoff order. A check at N picks uses exactly the first N, even if the report has more by then.
- Postponed and void matches don't count.
- "Judged once" means at the first weekly report where the number of picks or matches **and** the number of weeks are both reached. The outcome is saved and never recomputed, as #379 does.
- Nothing switches by itself. Each rule shows its result and names the setting.

### Rules 1 and 2: the alarm for lost picks (new)

Count lost picks, and compare them with the number the ratings predicted.

- **Predicted chance to lose:** `p = 1 − ranking_no_loss_probability`, which both `master_shortlist_picks.csv` and `lucky_picks_picks.csv` hold.
- **Lost:** `unit_profit` below zero.
- **Fires when** (lost − sum of p) / √(f × sum of p(1 − p)) is above the line.
- **Starts** with the first run under today's master rule (#376, 22 December 2026). It starts again each 1 August, and whenever the master rule or the market rating changes.
- **Stays on** until you clear it.

| | Master | Lucky |
|---|---|---|
| Checked at | every 100 graded picks (recommended), or only at 150, 300, 600 and 1,200 | every 50 graded picks |
| f | 1.11 | 1.06 |
| Line | 2.40 (or 2.15 for the four checks) | 2.45 |
| About how many lost picks fire it | 29 of 100, 51 of 200, 73 of 300 | 17 of 50, 29 of 100, 51 of 200 |
| Predicted at that point | 18, 37, 55 | 9, 18, 37 |

How fast it notices a fault, from 5,000 simulated seasons:

| | False alarm per season | 5 extra losses per 100, from the start | 5 extra, starting mid-season | 10 extra, from the start | 10 extra, starting mid-season |
|---|---:|---|---|---|---|
| Master, every 100 | 4.5% | 99% of seasons; 400 picks, 10 weeks | 83%; 700 picks, 17 weeks | 100%; 100 picks, 4 weeks | 100%; 300 picks, 8 weeks |
| Master, four checks | 4.6% | 98%; 300 picks, 9 weeks | 62%; 700 picks, 18 weeks | 100%; 150 picks, 4 weeks | 99%; 700 picks, 16 weeks |
| Lucky, every 50 | 4.9% | 98%; 350 picks, 11 weeks | 86%; 550 picks, 18 weeks | 100%; 100 picks, 4 weeks | 100%; 250 picks, 8 weeks |

Picks and weeks are the median, counted from the start of the fault. "Mid-season" means after 500 master picks or 250 Lucky picks.

**The choice for the master is yours.** My pre-written tie-break picks the four checks. I recommend checking every 100, because it finds more of the faults that begin mid-season at the same false-alarm rate. I made that recommendation after seeing the results.

**On real seasons both alarms stayed quiet.** The highest value reached at a check:

| | 2022/23 | 2023/24 | 2024/25 | 2025/26 to 15 Jan | Line |
|---|---:|---:|---:|---:|---:|
| Master, every 100 | 1.09 | 0.05 | 0.88 | 0.42 | 2.40 |
| Master, four checks | 1.09 | 0.05 | 0.90 | 0.17 | 2.15 |
| Lucky, every 50 | 1.92 | 0.52 | 1.28 | 1.67 | 2.45 |

With both alarms, one or the other fires by mistake in about 7% of seasons.

**If it fires:**

1. Stop betting that list, or halve your stakes.
2. On the same picks, compare the lost picks with what the earlier goal-margin correction predicted. Then look at the picks priced with the goals line stand-in, by league and by line type.
3. Switch only if the earlier rating is closer to the results: `cagey_correction_config.json`, `cagey_correction_live.domestic` to `"D"`. If the stand-in picks explain it, set `totals_line_fallback` to `false`.
4. Restart the count after any change.

### Rule 3: one cagey list alarm, in place of triggers 4 and 5

- The same formula on every graded pick of the current cagey rule, not only the picks priced above fair.
- Uses the last 500 picks. Checked every 250, from 500 on. f is 1.14, and the line is 2.75.
- Fires at about 143 lost of 500, where 115 are predicted.
- False alarm 4.4% a season. It notices 5 extra losses per 100 in about 8 weeks from the start and 7 weeks mid-season. The master's own alarm takes 9 to 10 and 17 to 18.
- It works as the early warning for the master, because 97% of the master's picks are also cagey picks and the cagey list has about 2.7 times as many.
- Quiet in all four past seasons: at most 2.19, against a line of 2.75.
- If it fires, do the same as for rules 1 and 2.
- With all three alarms, at least one fires by mistake in about 11% of seasons.

### Rule 4: price alarm, in place of STOP REVIEW

- **Measure:** price taken divided by Pinnacle's closing price for the same line, minus 1 (`raw_clv` in the CLV scoreboard). It ignores the margin.
- **Lists:** the cagey list and the value list. The master needs none of its own because the cagey list covers it, and Lucky is drawn from the master.
- **Checked** at 300, 600 and 1,200 graded picks with a close, and never before three weeks with picks. The count restarts each 1 August.
- **Fires when** the mean is −0.5% or lower **and** more than 2.85 standard errors below zero, with whole weeks as the unit.
- **False alarm:** at most 0.9% a season. It notices a real drift of about 0.6% in 80% of seasons, and 1% almost always.
- **Today it would be quiet:** value list +0.2%, cagey list 0.0%, master −0.2%, Lucky +0.2%.
- **If it fires:** check the age of the quotes and how long before kickoff you bet. No setting fixes this, so treat it as an operating alarm.

### Rule 5: one review for today's domestic research model (A2)

- **Measure:** lost minus predicted lost on the value list's own graded picks, using the no-loss each was ranked by.
- **Judged once**, at 600 graded picks and 12 weeks: about 8 March 2027.
- **Fires when** the 95% interval is entirely above zero. False alarm 4.3%.
- **Switch:** `research_config.json`, `research_model.domestic` to `"C6S2"`.
- **Its limit:** it notices 3.7 extra losses per 100. The model before it was too confident by about 1.4, and this review would catch a fault that small only 13% of the time (22% at 1,200 picks). By my own rule, no size up to 1,200 is good enough. I still recommend it, because you asked for one and it would catch a large fault.
- **Why that is acceptable:** your master barely depends on this model. It lost 17.6 per 100 on development with any of the three models in place.

**C6S2 or C6?** C6S2, clearly.

| On past seasons | A2 | C6S2 | C6 |
|---|---|---|---|
| Value list, lost per 100: predicted / actual, development | 22.5 / 21.2 | 19.9 / 21.0 | 19.0 / 21.6 |
| The same, validation | 21.7 / 21.4 | 20.0 / 21.4 | 19.1 / 21.6 |
| No-loss log loss against C6, development | −0.0093 (−0.0116 to −0.0072) | −0.0073 (−0.0087 to −0.0058) | – |
| The same, validation | −0.0056 (−0.0084 to −0.0025) | −0.0044 (−0.0069 to −0.0020) | – |

A2 is also better than C6S2: −0.0021 (−0.0034 to −0.0008) on development. On validation the difference is not shown: −0.0012 (−0.0033 to +0.0006).

The live report says C6S2 was worse than C6 on log loss. That rests on 147 picks over two weeks, and past seasons say the opposite with far more data. One caution: C6S2's settings were fitted on matches that include validation, so its validation figures flatter it.

### Rule 6: one review for the European research model (CE3n)

- **Judged once**, after the last final in June 2027: 234 matches if Europa League knockouts can be graded, 189 if they can't.
- **Fires when** the mean difference is more than 2.60 standard errors above zero (2.75 at 189), with whole weeks as the unit.
- **False alarm** 4.7% (4.9%), against 23% for today's trigger. The usual interval would give about 10%, because one season holds few European weeks.
- **It notices** .046 (.053). If the model had truly become worse by as much as it was better in the past, it would fire 25% (23%) of the time. If it is as good as in the past, it fires 0.1% of the time.
- **Switch:** `research_config.json`, `live.european` to `"v4"`.
- **Why not in February:** 150 matches is too few. A single look there, with a line that keeps false alarms at 5%, notices only .063.
- Until June, show the figures without a status.

### Rule 7: goal-margin correction against none

- Judged once, at 600 matches and 12 weeks, in the same weekly report as trigger 2. Same measure and interval as today.
- False alarm 4.8%, instead of 28% a season. It notices .0052.
- Switch: `cagey_correction_enabled` to `false`.

### Rule 8: goals line stand-in

- Judged once, at 200 graded picks (27 now) and 12 weeks: about early May 2027. Same measure as today.
- False alarm 3.2%. It notices 7 fewer picks without a loss per 100; at 50 picks it notices only 13.
- Switch: `totals_line_fallback` to `false`.

### Rule 9: Championship

- Judged once, at 200 graded master picks (9 now) and 12 weeks: about the start of May 2027. If the season ends first, the count carries on in August.
- **Fires when** lost minus predicted lost has a 95% interval entirely above zero. False alarm 2.8%. It notices 7.5 per 100.
- Switch: `championship_config.json`, `shortlists` to `"excluded"`.

### Rule 10: the two Lucky reviews

- **Plus lines first:** 400 picks in each line group instead of 150, reached about the end of May 2027. At 400 it shows a gap of 8 per 100. At 150 it only shows 13, and if the true gap were 5, the figures would point the wrong way 14% of the time.
- **Lucky groups:** show the figures, without a "review due" banner. The smaller group grows by about 8 picks a week, so a useful size is more than a year away.

### Rule 11: backup credits

- Show the credits as a plain figure. Raise the banner only under 300, or on any day when the backup provider had to price matches.

### To remove

Triggers 4, 7, 9, 10 and 12, the banner of 14, and the row of 17 while only one master runs. By the repo's retirement rule, their code, outputs and references go in the same PR. The archived runs keep replaying.

## 4. Gaps in the reports

Ranked by what they can cost you. Size: **small** is one module and its test, **medium** is several modules.

| # | Gap and where | What it hides or breaks | Fix | Size |
|---|---|---|---|---|
| 1 | **Europa League knockouts.** `scripts/europa_research.py` (lines 238 and 263) accepts only "League Stage" rounds, but the second results source includes the knockouts | From 18 February the loader's own check fails. The saved copy is allowed for 10 days (`europa_training.py`, line 23), so Europa League forecasts stop around 28 February. Knockout picks could never be graded. Confirmed by running the check on invented rows | Accept knockout rounds from both sources, and take the 90-minute score when a match goes to extra time | medium |
| 2 | **Lost against predicted is on no front page**, and no alarm exists | The one figure you care about most | Rules 1 to 3 and the new front page (C5 below) | medium |
| 3 | **Your real bets aren't recorded.** `bet_ledger.py` holds single bets only and wants a hand-written JSON file for each | Your real returns, and whether you get the listed prices | One command (C1 below) | medium |
| 4 | **Thin backup odds.** Usage log | If both free feeds fail, matches go without prices and picks, as on 8 and 9 November (C3 below) | Rule 11, plus a decision about the paid plan | small |
| 5 | **The front page leads with lists you don't bet** | Its headline is the value list and retired rules: "67.3% win rate, −0.4%" | C5 below | medium |
| 6 | **European live check covers the Champions League only** | A missing Europa League team or model shows no warning | Run the same check on Europa League matches | small |
| 7 | **Closing value is shown after the margin.** Front page and weekly files | "−1.7%" reads as bad prices. It is Pinnacle's margin | Lead with the raw figure, and label the other "after the margin" | small |
| 8 | **Refunds count as not won.** Weekly files | Week 51 shows 64.6% for 53 won and 16 lost of 82. The 13 refunds aren't mentioned | Show won, refunded and lost, and lead with the share that didn't lose | small |
| 9 | **Two weeks of data shown with a 95% interval.** Research comparisons and the lead-time tables | Such intervals are far too narrow. With three weeks of data, a review fires in 10 to 24% of cases when nothing is wrong | Print no interval under 6 weeks | small |
| 10 | **Master and Lucky disagree in the workbook.** Three Lucky picks are marked "not in the master", and Watford v Bolton appears on opposite sides | The master's later run changed after the Lucky set locked. It looks like an error | Compare each Lucky pick with the master of the run it was drawn from | small |
| 11 | **Missing closes aren't explained.** 86 of 330 master picks have no closing price | Most are from before the hourly price record began | Say so beside the figure | small |
| 12 | **Headline intervals treat each match as independent**, unlike every other table | They look more certain than they are | Resample whole weeks | small |
| 13 | **Out-of-date wording:** "live UEFA denied access" (`workflow_checks.py`, line 974; the code no longer asks UEFA), "each run's six Lucky_Picks" (`price_edge_tracking.py`, line 371), and workbook labels such as "Current run: 17 wins" | Confusion only | Reword or drop | small |

### C1. Recording a real treble

One command:

```
python bet_ledger.py lucky --stake 100 --odds 1.90
```

- It reads the current Lucky set, takes the treble and its legs, shows what it is about to save, and asks you to confirm. Add `--bet 2` when the set holds more than one treble.
- It refuses after the first leg has kicked off.
- It writes to a new private file in `.football_bets/`, which git already ignores.
- It settles with the multibet report's own rules: a refunded leg counts as 1, and half wins and half losses count in part. The leg prices are scaled so that they multiply to the odds you typed.
- It appears only in the private copy of the workbook, on My Bets.

The published report will always say NOT_RECORDED, because it is built on GitHub, where the private file doesn't exist. Replace that line with "Placed bets are private: see your own copy of the workbook". No betting record was opened for this review.

### C2. Ready for the first European matches on 19 January

**What would fail today:** nothing for the league rounds of 19 to 28 January. The knockouts fail (gap 1).

Check before 19 January:

- [ ] The model fits for the windows starting 11 and 25 January exist. The live fits stop at 27 December. Each build takes about an hour and runs daily at 17:05 UTC when one is missing.
- [ ] The first run with Champions League matches passes the live check.
- [ ] Every Europa League match in that run has research figures. Check this by eye, because no automatic check does it (gap 6).
- [ ] No match is reported without a forecast. The 72 clubs are the same as in November, so all names are mapped.
- [ ] The free price feed stays under its 100 requests a day. The busiest day so far used 49.

Current Europa League results no longer rest on UEFA. They count when two sources agree. Only the 2025 season uses the reviewed facts.

### C3. Backup odds

- 457 credits are left. Only 44 have been spent since 25 November, and none since 12 December. Most fallback calls are fixture lists, which are free.
- At that pace they last about ten months.
- The real risk is a day when both free feeds fail. On 20 to 22 November, pricing a day cost 169 to 264 credits, so 457 covers about two busy days. After that, matches have no prices and there are no picks.
- The second free feed is not a proven backup. It has served 3 requests so far, and 412 came back empty.

### C4. Fewer big wins than predicted

**The live run is rare, but past seasons show no lasting fault. Don't change anything.**

| How often it happens | Past runs of 507 matches | If the forecast were exactly right |
|---|---:|---:|
| Wins by three or more below the forecast in all five groups | 7.2% | 4.5% |
| Wins by two or more at least 9.5 points short in the most open group | 0.5% | 1.2% |
| Both together | 0.07% | 0.12% |

- By my pre-written rule, under 1% means "a fault to look for". I looked: over 8,180 past matches the forecast was right. Wins by two or more were 0.3 points below it (−1.4 to +0.7), and wins by three or more 0.6 below (−1.4 to +0.2).
- In the most open group, wins by two or more were 0.6 points below on development and 3.6 above on validation.
- The 9.5-point gap was picked out because it was the worst of ten figures. The worst of ten is this bad in 7% of runs even when the forecast is exactly right. I added this check after seeing the result.
- Taken together, the live results had about 186 wins by two or more, where about 209 were forecast. A shortfall that large happens in 3.7% of past runs, and in 1.5% when the forecast is exactly right. That is unusual, not impossible.
- The shortfall has helped you: fewer big wins means fewer lost plus lines. Expect that help to fade.
- Rule 7 judges this same figure at 600 matches.

### C5. A front page for the lists you use

In this order, on one screen:

1. **Lost against predicted.** One row each for the master and Lucky: picks, lost, predicted lost, the alarm's value and its line, and the next check.
2. **Trebles.** Settled, won, lost, units, and lost per 100 beside the past-season figure of 39 to 42. Today: 4 of 4 settled trebles had no losing leg, +3.99 units.
3. **Anything firing.** Only what is firing, with what to do. "Nothing" if nothing is.
4. **Due next.** The next three dates from the trigger table.

Everything on today's front page moves to a second file. The weekly files get the same first block; today they hardly mention the master or Lucky.

### C6. What could go

No rule or review reads these outputs. Some of the modules behind them are still used elsewhere, and `workflow_checks.py` checks some of the tables, so it needs the matching edits.

- The retired rules' tables, the "first prediction" table and the STRICT/PROVISIONAL split. Nothing has been PROVISIONAL since week 44.
- `clv_report/`: lists candidate bets at bookmakers you don't use, on 1 to 12 matches each. Only the workbook's Technical sheet reads it. The module itself stays, because other reports use its closing-price functions.
- The empty Bet365 against Pinnacle files in `closing_odds/`.
- The printed tables of about 90 rows, one per run. The CSV files keep them.
- The price-drift skip tables, since the skip is off, and the comparison lines for Lucky rules that no longer run.
- `closing_odds/report.md` prints raw JSON. Keep the data, and replace the page with five plain lines.

`cagey_correction/report.md` is the result of a one-off test, but the live settings name it as evidence. Keep it, and move it to `evaluation/` one day.

**Keep** the ledgers, `correction_monitoring.csv`, the closing-price files, the graded pick files and the activity log. The rules above and the locked holdouts rest on them. The ledgers agree with the plan, and the two open holdouts are still unread.

## 5. Dates

Expected dates assume today's pace. Several leagues stop over Christmas, so early January runs slower.

| When | What | What to do |
|---|---|---|
| about 24 Dec | A2 calibration reaches 150 | Nothing: it has no rule. Rule 5 replaces it |
| early January | Lucky alarm, first check (50 picks), if built | Read it |
| about 10 Jan | Goals line stand-in reaches 50 | Ignore it if rule 8 is adopted |
| 11 Jan | A new European fit window starts | Check that the fit exists |
| mid to late January | Master alarm, first check (100 or 150 picks), if built | Read it |
| 19 Jan | European matches resume; 72 matches in January | Checklist in C2 |
| from 29 Jan | The price-only check of Pinnacle's handicap ladder (plan item 20) | Run it |
| about 30–31 Jan | Championship reaches 50; plus lines reach 150 | Ignore both if rules 9 and 10 are adopted |
| 2–8 Feb | The goal-margin correction's one review, and rule 7 with it | Follow the result |
| 16–18 Feb | Today's European trigger reaches 150 | Ignore it if rule 6 is adopted |
| **18 Feb** | **First Europa League knockout: the loader breaks** | **Fix it before this date** |
| about 26 Feb | Heads-up review (685 picks) | Read it; nothing switches |
| about 28 Feb | Europa League forecasts stop, if not fixed | – |
| about 8 Mar | Rule 5's review of the research model, if built | Follow the result |

## 6. Decisions for you

| # | Question | My recommendation |
|---|---|---|
| 1 | Fix the Europa League loader before 18 February? | **Yes, first.** It is the only item with a hard deadline |
| 2 | Build the lost-pick alarms for the master and Lucky? | **Yes** |
| 3 | Check the master's alarm every 100 picks, or only at 150, 300, 600 and 1,200? | **Every 100.** It finds more mid-season faults, with the same false alarms |
| 4 | Replace the two cagey reviews with one alarm on every pick? | **Yes.** It is the faster warning for the master |
| 5 | Replace STOP REVIEW with the price alarm that ignores the margin? | **Yes** |
| 6 | One review for A2 at 600 picks, going back to C6S2? | **Yes**, knowing it only sees a large fault |
| 7 | One European review in June instead of repeated checks from February? | **Yes** |
| 8 | Judge the correction against none once, with the February review? | **Yes** |
| 9 | Move the Championship and stand-in reviews from 50 to 200 picks? | **Yes** |
| 10 | Plus lines at 400 each, and no banner for Lucky groups? | **Yes** |
| 11 | Remove the seven triggers marked RETIRE? | **Yes** |
| 12 | Build the treble command and the new front page? | **Yes**, after 1 and 2 |
| 13 | Pay for backup odds (20,000 credits, $30 a month in the repo's November notes)? | **Not now.** Decide again if a free feed fails for a whole day |

## 7. Method, limits and what changed after the rule

**Part D, ideas for better picks: none tested.** No report showed anything that isn't already settled, so section 8 of the rule stays empty. One figure stood out: master picks taken more than 8 hours before kickoff lost 1.1% against the closing price (−1.8% to −0.4%, 35 picks). Early against late prices is on your settled list, so I left it alone.

**Changes after the rule was written:**

- Saved builds from the same locked harness functions were used instead of a fresh harness run. They agree with the committed studies: the correction's log losses to 0.00000005 on 8,180 matches, the European gains exactly, and today's master with the audit's 5,878 picks.
- European validation includes 101 Champions League matches from autumn 2024, all before that holdout begins. The rule said Europa League only.
- Lucky uses the tightening audit's rebuilt draws of today's rule, not the simpler stand-in in the rule.
- The European review's line is set by simulation, because the usual interval gave about 10% false alarms.
- Added later: single looks for the correction, the stand-in and the Championship; the chance that any of several alarms fires; the worst-of-ten and total-shortfall checks in C4; and the real-season test for both master designs.
- Rule 4 uses one line, 2.85, for both lists. The simulation gave 2.85 for the value list and 2.55 for the cagey list, so the cagey alarm is slightly stricter than it needs to be.

**Limits:**

- Past figures use football-data.co.uk prices, not the live feed. Lines other than the main one are priced from the main quotes.
- Development was used to fit part of today's correction and research models. Only validation is new to them, and it has been inspected before.
- "No-loss rule against v3" was tested with a stand-in: the same list ordered by chance of profit.
- The simulated faults are even across all picks. A fault in one league or line type would take longer to notice.
- The workbook's Technical sheet after about row 90 and `health_history.json` were only skimmed.

**Reproduce:** `python scripts/trigger_review.py a`, then `b`, `c4` and `check`. `check` recomputes 57 headline figures from the saved inputs in this folder; all 57 agree. `build` needs the saved harness builds, which are not committed.
