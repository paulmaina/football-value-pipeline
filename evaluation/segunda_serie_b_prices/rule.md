# Segunda and Serie B: the rule for the price check

Written 23 December 2026, before the line history recorded a single price of these two leagues. It changes nothing live.
Nobody opens the recorded prices until the check is due (section 2) and Paul asks for it.

**The question.** The [leagues study](../more_leagues/report.md) found that these two leagues would give fuller lists
without losing more bets. But most of its prices were estimates. Do Pinnacle's real prices match them, and does each league
still earn a place **on the cagey tier alone**?

"Lost" means a bet whose net settlement is below zero; a refund is not a loss. "Per 100" means per 100 picks or trebles.

## 1. What was known when this was written

- The study's results for both leagues, to 30 June 2025.
- Pinnacle's board on 23 December 2026, read once for the study: a margin of 3.9% on the main handicap line in both leagues.
- [margins.json](margins.json), made for this rule by [margin_table.py](margin_table.py): the study's own matches again, at
  fixed margins from 2.5% to 6.0%. Section 5 shows it.
- **Not known:** any recorded price, and any result of these leagues after 30 June 2025.

## 2. When the check is due

For each league by itself, on the first day that all three hold:

| Needed | Why |
| --- | --- |
| 42 days since its first recorded price | Six weeks. The next recording hour is on 26 December, so 6 February 2027 at the earliest if recording is on by then |
| 50 matches kicked off with usable prices (section 3) | That gives about 40 picks, the fewest I would judge a 1% price difference on. Both leagues pause around New Year, so it may take longer than six weeks |
| 80% of the hours expected for the two leagues recorded | The floor the line history already uses for its own alarm |

- `python line_history.py record-only` shows how far these counts are, and no price. Its match count is the most that can be
  usable, because it doesn't run the market fit.
- The check then covers every usable match from the first recorded price to that day. It is done **once per league**: no later
  match is added, and nothing is tried again with other limits.
- A league that isn't due by 31 May 2027 is **not judged**. Paul then decides whether to go on recording.

## 3. What is compared

- **When.** Pinnacle's price in force 3 hours before kickoff, from the last hourly board recorded 3 to 4½ hours before it.
  Master picks are priced a median 3.4 hours before kickoff (333 graded picks; the middle half 1.7 to 6.1 hours).
- **A usable match** has a 1X2, a goals and a main handicap price on that board, and today's market fit succeeds on them. The
  others are counted and left out.
- **The study's estimate** of a line is its fair price from the same board, with the study's margin for its distance from the
  main line. The margins:

| Distance from the main line | Today's leagues, live | Study (closing prices, 2024/25) | Study, second look (board of 23 December) | **Limit** |
| --- | ---: | ---: | ---: | ---: |
| 0 (main line) | 2.5% | 2.5% | 3.9% | **5.0%** |
| ¼ goal | 3.1% | 3.3% | 4.5% | **5.6%** |
| ½ goal | 3.4% | 3.6% | 4.8% | **5.9%** |
| ¾ goal | 3.8% | 4.0% | 5.2% | **6.3%** |
| 1 goal | 3.8% | 4.0% | 5.2% | **6.3%** |

The same figures are also shown at the last board before kickoff, with Pinnacle's stake limits. Those decide nothing.

## 4. Step 1: are the real prices close enough? No result is read

| # | Question | Passes when |
| --- | --- | --- |
| P1 | Are the margins low enough? | The median margin is at or below the limit at every distance in the table |
| P2 | Are the prices on the picks as good as the study assumed? | For the lines today's rules pick at the 23 December estimates, the average of real price ÷ estimated price − 1 is clearly above −1%: the lower end of its 95% interval (matches resampled, 2,000 samples, seed 136) is above −1% |
| P3 | Do the real prices still give the picks? | Today's rules on the real prices give at least 0.61 picks a match in Segunda and 0.68 in Serie B: 80% of the study's 0.77 and 0.86 |

- A picked line that Pinnacle doesn't quote is counted, left out of P2 and lost in P3.
- **Why these limits.** 5.0% is the highest margin tried at which each league passes every test of step 2 and returns no worse
  than the worst of today's leagues (−3.7 per 100 in the study). At 6.0% Serie B returns −4.2. Going from 3.9% to 5.0% shortens
  a price by 1%, which is P2's limit.
- **How to read the margins.** At 3.9% or less, prices are as the study assumed. Between 3.9% and 5.0%, bets cost more than it
  assumed, and step 2 decides. Above 5.0% the league fails.

## 5. Step 2: is it still worth it at the real prices? Results to 30 June 2025 only

The study is run again for that league with its measured median margin at each distance and, if P2's average is below zero, its
prices shortened by that much too. The league is added alone to today's leagues, cagey tier only.

| # | Question | Passes when |
| --- | --- | --- |
| W1 | Are its ratings honest? | The upper end of the 90% interval of lost minus predicted lost, on its own picks, is below +3 per 100 |
| W2 | Does the master stay as safe? | The upper end of the 95% interval of the change in lost per 100 is below +1 |
| W3 | Do the trebles stay as safe? | The change in lost per 100 is at most +2, and the upper end of its 95% interval is below +5 |
| W4 | Are the lists fuller? | At least 5 more days a season with nine or more picks |
| W5 | Is the cost small? | The master's return falls by at most 0.5 per 100 and the trebles' by at most 2, and neither 95% interval lies wholly below zero |

W1 to W4 are the study's own limits. W5 is new, because prices are real now. If both leagues pass, they must also pass W2, W3 and
W5 **together**; if they fail together, only the one with more extra nine-pick days in W4 goes on.

What the study's matches give at fixed margins (change against today's leagues alone, 95% intervals in margins.json):

| Main-line margin | League | Own return per 100 | Master lost | Master return | Trebles lost | Trebles return | More nine-pick days |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2.5% | Segunda | −0.3 | −0.3 | 0.0 | −0.5 | −0.3 | 9 |
| | Serie B | −1.3 | −0.5 | +0.4 | −0.5 | +0.4 | 8 |
| 3.9% | Segunda | −1.4 | −0.2 | −0.1 | −0.3 | −0.7 | 8 |
| | Serie B | −2.4 | −0.4 | +0.3 | −0.2 | −0.4 | 8 |
| 5.0% | Segunda | −2.4 | −0.1 | −0.2 | −0.1 | −1.2 | 8 |
| | Serie B | −3.3 | −0.4 | +0.2 | 0.0 | −0.7 | 6 |
| 6.0% | Segunda | −2.9 | −0.1 | −0.3 | not run | not run | 8 |
| | Serie B | −4.2 | −0.3 | +0.1 | not run | not run | 6 |

## 6. Step 3: one look at results, as a safety stop

Only for a league that passed steps 1 and 2, only after Paul says so, and only once.

- **Which results.** Those of the usable matches of section 2, and no others. The source's file holds the whole season, so the
  script keeps those matches before it computes or shows anything. Every other match from 1 July 2025 stays unread.
- **Only the goals and the date are read from that file, never its prices:** its Pinnacle prices are out of date from 23 July 2025.
- **Which bets.** Today's rules on the real prices, cagey tier alone, one pick a match.
- **Stop** if the lower end of the 90% interval of lost minus predicted lost is above zero. Otherwise results raise no objection.
- **It can only catch a very bad league.** Fifty matches give about 40 picks. A league that loses 18 more per 100 is caught
  about four times in five, one that loses 10 more less than half the time, and an honest one is stopped by mistake one time
  in twenty. The proof that the ratings are honest is the study's 2,000 picks per league, not this step.

**Names.** Every club gets a line in a table of names, checked by eye before any result is joined. "Real Sociedad II" and "Celta
Vigo II" are paired only with the source's own name for the reserve side, never with Real Sociedad or Celta. A match joins on
both clubs and a date at most one day apart. If more than 5% of the matches don't join, the step stops until the table is right.

**Where results would come from, free.** football-data.co.uk's `SP2.csv` and `I2.csv`, the same source as today's nine leagues. Both
exist for 2026/27 and were last updated on 21 December 2026; only their headers were read. FotMob's public match pages could stand
in when the file is late, as they do for the Süper Lig. The collector doesn't fetch these leagues yet, and its league numbers
weren't looked up, because those pages show results. football-data.org's free plan has neither league, and no plan is bought.

## 7. The verdict, per league

| Verdict | When | What follows |
| --- | --- | --- |
| **Adding it is justified** | Steps 1, 2 and 3 all pass | Paul decides. It takes its own PR, with a "cagey tier only" setting so the league never reaches the research list, and one review of its graded master picks at 200 picks and 12 weeks, as the Championship has |
| **Not justified** | Any step fails; the report says which test | It stays recorded only, or recording stops: Paul's choice |
| **Not judged** | Not due by 31 May 2027 | Paul decides whether to go on |

Nothing is added automatically, and no verdict changes a list, a rating or a rule by itself.

## 8. What this check can miss

- Six weeks of winter prices say little about May, when teams have nothing left to play for.
- Pinnacle can change its margins the week after.
- Neither league is expected to make money: every row of the table in section 5 returns less than its stakes. The check asks
  whether the fuller lists cost too much, not whether they pay.
