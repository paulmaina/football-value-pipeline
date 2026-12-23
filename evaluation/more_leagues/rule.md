# Would more leagues give fuller lists without losing more bets? The rule

Written 23 December 2026, before any file of the nine new leagues was downloaded and before any figure of this study was
computed. Report only: nothing live reads it, no league is added, no declaration is written, no ledger is touched.
Script: `evaluation/more_leagues/more_leagues.py`.

**A bet is lost when its net settlement is below zero.** A refund is not a loss, a half loss is one. "Per 100" means per
100 picks (or trebles).

## 1. What was known before this rule was written

- `evaluation/pipeline_tightening` and `evaluation/no_drift_no_fill`: today's master on past seasons of the nine leagues
  already covered. It lost 17.6 per 100 picks against 18.4 predicted (development), and 61% of its 721 days with picks had
  fewer than nine.
- That 61% comes from matches that start late in most leagues: the Championship from August 2022, the others only between
  October 2022 and 3 March 2023 (the harness's warm-up). So early days hold one to five leagues. This study fills the gap
  (section 3).
- Nothing about results, prices or coverage of the nine new leagues.

## 2. Data and locks

| Use | Leagues | Matches |
|---|---|---|
| New leagues, by league, and the test of the two December changes | League One (E2), League Two (E3), Scottish Premiership (SC0), 2. Bundesliga (D2), Serie B (I2), Segunda (SP2), Ligue 2 (F2), Belgium (B1), Greece (G1) | seasons 2019/20 to 2024/25: the seasons whose files hold Pinnacle's closing result, goals and handicap prices |
| Master and Lucky trebles, with and without | the nine leagues of today and the new ones | 1 August 2022 to 30 June 2025 (three complete seasons) |

- Source: football-data.co.uk's main files, Pinnacle's closing prices (and its earlier ones for the drift skip only).
- **Left unread as a future test:** every match of the nine new leagues from 1 July 2025. Their 2025/26 and 2026/27 files are
  not downloaded, and the script stops if a later match appears.
- **Never read:** the domestic holdout, the European holdout, both forward holdouts and the cagey refit forward holdout. All
  start after 30 June 2025 or are European; the saved build this study starts from never contained them, and its rows after
  30 June 2025 are dropped on reading.
- A match without usable closing prices (the correction's own filter, `market_implied_calibration.drop_reason`, or a failed
  grid) is left out and counted. A league and season with usable prices for under half its matches is left out whole.

## 3. Today's rules, rebuilt

The functions of `scripts/pipeline_tightening.py`, unchanged: closing prices, one list per kickoff day, Asian handicap only,
odds above 1.20 to 1.50, no minus quarter or half lines, the 1.15 price guard, home preference 0.02, one pick per match, at
most 15, no price-drift skip and no pick below 0.75 market no-loss. Lucky: `lucky-picks-v13`, up to nine picks dealt into
trebles, 100 random draws a day, the same seeds with and without the new leagues.

- **New leagues: the cagey tier alone.** The live research model (A2) needs FotMob goal data, and none is stored for these
  leagues; without it A2 falls back on a version whose calibration never saw them. That is not a fair build, so no research
  figure is made. Their picks can never be "both agree" in Lucky's draw.
- **Today's leagues: both lists** where the saved build holds a research rating. The matches of the three seasons it lacks (the
  warm-up) are added with the cagey tier alone, so both sides of every comparison hold complete seasons.
- **Prices.** Pinnacle's main handicap line keeps its real price. Other lines are priced from the margin-free grid at live
  Pinnacle margins, as in the audit, so **they are not real quotes**. For a new league each margin is raised by that league and
  season's median closing margin on the main line minus the same median over today's nine leagues (lowered if it is smaller),
  because a wider margin shortens odds and moves lines under the 1.20 floor.
- The market correction was fitted on eight of today's leagues through 2024/25. The new leagues are outside it, so their
  loss rates are a fair test of it; today's leagues are partly inside it.

## 4. How figures are judged

- Lost per 100, predicted lost per 100 (1 minus the no-loss the master ranks by), and flat-stake return.
- 95% intervals resample whole kickoff weeks (Monday to Sunday), 2,000 samples, seed 136, both sides of a comparison on the
  same weeks.
- **Days with nine or more picks** are counted per season, and as a share of a fixed set: the days on which today's master
  has at least one pick. A new league also creates small days of its own; counting those in the share would hide a gain.

## 5. What would justify adding a league

A league is **WORTH ADDING** only if all four hold.

| # | Question | Passes when |
|---|---|---|
| L1 | Are its ratings honest? | On its own picks (one per match, every season in section 2), the upper end of the 90% interval of lost minus predicted lost is below **+3 per 100**: a one-sided 95% test that rules out 3 extra losses per 100 |
| L2 | Does it fill lists? | It gives at least **5 more days a season** with nine or more picks, either added alone to today's leagues, or as the last one added to all leagues that pass L1, L3 and L4 |
| L3 | Does the master stay as safe? | Added alone, the upper end of the 95% interval of the change in the master's lost per 100 is below **+1** |
| L4 | Is there enough to judge? | At least 300 picks of its own |

Then the leagues that pass are added **together**, and the set must also pass:

| # | Question | Passes when |
|---|---|---|
| S1 | Master | the upper end of the 95% interval of the change in lost per 100 is below **+1** |
| S2 | Lucky trebles | the change in lost per 100 trebles is at most **+2**, and the upper end of its 95% interval is below **+5** |
| S3 | Fuller lists | days with nine or more picks rise by at least **10 points** of today's pick days |

- **NOT WORTH IT:** L2 fails. **RATINGS FAIL:** the 95% interval of L1's gap lies above zero and L1 fails. **NOT SHOWN:** any
  other failure. If the set fails S1, S2 or S3, no league is recommended, whatever its own row says.
- **Why these sizes.** +1 per 100 is the size the December audits used for "no effect". Three legs of about 18% make one extra
  lost pick per 100 about two extra lost trebles per 100. +3 on one league moves a master that takes a tenth of its picks from
  it by 0.3. Five days a season and ten points are what I would want in return for one more league to maintain.
- **What L1 can miss.** With 500, 1,000 and 1,500 picks a perfectly rated league passes about 54%, 80% and 92% of the time, so a
  failure is not proof of a bad league. A league that really loses 3 more per 100 passes 5% of the time, so among nine such
  leagues one could slip through. That is what the unread matches are for.
- **Return decides nothing here,** because most prices are not real quotes. If the set lowers the master's or the trebles'
  return by an amount clear of zero, the report says so beside the verdict.
- **Even a full pass is not a release.** It says the league earns its future test (the unread matches) and a decision by Paul.

Shown beside the test, deciding nothing: all nine leagues added whatever their row says; every league on the cagey tier alone;
only days from 3 March 2023, when all of today's leagues are in the saved build; no extra margin; the last three seasons alone.

## 6. The two rules changed on 22 December, tested afresh

First, a check that these leagues never helped choose a rule: the code, configs, fits and git history are searched for them. If
they did, this section is not run.

If not: the nine new leagues are pooled into their own master (cagey tier alone, every season in section 2, up to 15 picks a
day), under

- **old rules:** the price-drift skip at 0.5 point (earlier Pinnacle price to closing price) and the fill towards 15 below 0.75;
- **new rules:** neither.

One main test, new minus old in lost per 100: **CONFIRMED** if the 95% interval lies below zero, **CONTRADICTED** if it lies
above, **NOT SHOWN** otherwise. Each change alone is a second pair of tests, read at 97.5% intervals (two tests). A new league's
result changes nothing live by itself. Lucky trebles under `lucky-picks-v10` with the old master against `lucky-picks-v13` with the
new one are shown as description.

## 7. What going live would need

For each league worth adding, or each that comes closest if none is: whether Pinnacle quotes it now and with how many handicap
lines, provider requests a week, team names to map, where its results would come from, and the extra forecast run time. Prices only:
no result after 30 June 2025 is read for these leagues.
