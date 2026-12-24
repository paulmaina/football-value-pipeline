# Rehearsal of the rest of 2026/27 and the start of 2027/28

23 December 2026. Report and tests only: nothing live changed, no provider was asked for anything, and no locked
holdout was opened. The real programs ran in a copy, with a moved clock and invented matches, prices and results
([how](method.md)). Every fault has a test marked as an expected failure
([tests](../../tests/test_season_rehearsal.py)); the test carries the fault's number.

## The short answer

**Nineteen faults. Of the nine that matter most, seven would have given no warning at all and two only a partial one.**

| Kind | Faults | Would you have been warned? |
|---|---:|---|
| Wrong pick or grade | 5 | No |
| Missing picks | 4 | No, or only in part |
| Picks at risk because results or refits stop | 7 | Yes, by email |
| Wrong report | 3 | No, or with the wrong advice |

- **Postponements come first.** A match moved to the next day is graded twice in the lists and counts twice in the
  lost-pick alarm. That can happen any winter weekend.
- **The new season is the biggest one.** From 1 July one missing file stops the results of all nine leagues until the end
  of August. You would get up to six emails a day, and they would hide everything else.
- **The clock changes are safe**, and European knockouts settle on 90 minutes, as your bets do.
- **No real pick has been hit yet:** none was graded twice, made too late or priced by the older model.

What I would do: fixes 1 to 4 from the list at the end now, 5 and 6 before the Champions League play-offs on 16 February,
and the rest by the dates in that list.

## The faults, ranked

A wrong pick or grade first, then missing picks without a warning, then picks at risk with a warning, then wrong
reports. "Warned" means an email (a red run on GitHub).

| # | Fault | What it does | Warned? | Needed by |
|---:|---|---|---|---|
| | **Wrong pick or grade** | | | |
| 1 | A match moved to the next day is graded twice | Friday's list has it on Saturday, Saturday's list has it on Sunday. Both picks are graded on the one result, in the master, cagey and value lists and in the lost-pick alarm. The forecast report already counts such a match once; the lists do not. | No | Now: winter postponements |
| 2 | A pick made after the real kickoff is graded | If a match is brought forward and the run still has the old time, a pick priced after the real kickoff counts. The forecast report already refuses it; the lists do not. | No | Now |
| 3 | An abandoned Turkish match is graded on its awarded score | The Turkish results file lists it as an ordinary 3-0. The bet is normally refunded. The file did this for two abandoned matches in the last three seasons (19 Dec 2023, 9 Feb 2025), and for 28 matches of two clubs that withdrew in 2023. | No | Now |
| 4 | The older research model prices the matches and nobody is told | Without FotMob's figures the forecast falls back to an older model. Home-win chances then move by 2.6 points on average and up to 8.6. Only a column in the file says so. | No | Now |
| 5 | The club listed first in a final gets a home advantage | Finals are on neutral ground. In the rehearsed Champions League final the first club got a 54% chance; on neutral ground it is about 44%. That put it on the value list. | No | 26 May 2027 |
| | **Missing picks without a warning** | | | |
| 6 | A day without a forecast run is silent | The lists only take matches that start within 24 hours of a run. One or two lost days cost those days' picks, and no email comes until about the third day. | No | Now |
| 7 | A run without a single price is silent | With every odds feed down or empty, the run ends green: forecasts, but no prices and no picks on any list. | Partly: the hourly line-history run fails, but it does not say that the lists are empty | Now |
| 8 | A missing key ends the forecast run green | Without a key the run writes "SETUP REQUIRED" on its page, makes no forecast and ends green. | Only for the football-data.org key, by the next daily review | Now |
| 9 | A warning can fall between two reviews | The daily review looks back 24 hours for some warnings, such as the paid odds feed having to step in. Since 24 November 15 of the 27 gaps between scheduled reviews were longer than that, and 7 of 103 even with all other runs counted; the longest was 47 hours. What falls in between is never emailed. | No | Now |
| | **Picks at risk, with a warning** | | | |
| 10 | One missing season file stops all nine leagues | From 1 July the refresh asks for every new season file and stops at the first one that is missing. The last league starts three weeks after the first. Until then no league's new results are saved. | Yes, too often: up to six emails a day for about two months, enough to hide any other failure | 1 July 2027 |
| 11 | The research refit waits for the last league to start | The refits of August need every league's new file, so all domestic forecasts run on an old fit until the end of the month. | Yes, every forecast run is red | 7 Aug 2027 |
| 12 | The Europa League loader only knows 2026/27 | Its links and file names hold the year. From September no Europa League result is read, and the European refit waits for them. | Yes, six times a day | Mid-September 2027 |
| 13 | One corrected kickoff stops the Champions League results | If football-data.org corrects the time of a finished match, no later result is saved until the code is changed. | Yes, six times a day | 16 Feb 2027 |
| 14 | One corrected date stops all nine leagues | The same at football-data.co.uk: one finished match with a new date stops the results of all nine leagues. | Yes, six times a day | Now |
| 15 | A match in extra time stops the Champions League refresh | The loader does not know the provider's words for extra time and penalties. A refresh at that moment fails; the next one works. | Yes, once | 23 Feb 2027 |
| 16 | The last-resort fixture list stops the whole run | When neither an odds feed nor football-data.org lists a league's matches, they come from football-data.co.uk. That file has the kickoff times, but the loader drops them, and one forecast without a time stops the run for every league. | Yes, but it only says "Incomplete forecast identity" | Any time |
| | **Wrong reports** | | | |
| 17 | A lost treble with an abandoned match never counts as lost | The abandoned match never gets a result, so the treble stays "waiting for results" even when another leg has lost. The rehearsed front page said 3 trebles won and none lost; one had lost. | No | Now |
| 18 | A promoted club is reported as a misspelt name | A club without a match yet in its new league needs its first result. The email asks for an entry in the alias file instead. | Yes, with the wrong advice | 7 Aug 2027 |
| 19 | The narrow-margin report drops matches without a 2.5 goals price | Since 30 November these matches are priced from Pinnacle's main goals line. The report never learned that and calls them a mismatch. One of the three matches in today's real report is dropped this way. | No | Any time |

**No real pick has been hit yet.** I checked the times and names of every graded master, cagey and value pick, not their
results: none is graded twice, none was made after the real kickoff, no Turkish match this season was awarded, and every
forecast since the current research model went live used that model.

## 1. Clock changes

**No fault.** No live program uses local time; Nairobi is always UTC+3 in the code.

| Checked | What happened | What should happen | Warned? |
|---|---|---|---|
| 28 March 2027, Europe goes forward | 32 forecasts on Saturday evening and 26 on Sunday morning in England, Spain and Turkey: every kickoff right. One Lucky set ran over the change: drawn on Saturday, locked 20 minutes before its first kickoff, unchanged on Sunday. All picks graded. | The same | Not needed |
| 31 October 2027, Europe goes back | 10 forecasts on Saturday evening and 10 on Sunday morning in England, Germany and Turkey: every kickoff right, 5 master and 5 Lucky picks, all graded. | The same | Not needed |
| The workflows' own times | GitHub runs on UTC, so in Nairobi every run keeps its hour. In summer time the European matches start one hour sooner after each run than in winter. | The same | Not needed |

## 2. European knockouts

| Checked | What happened | What should happen | Warned? |
|---|---|---|---|
| Extra time and penalties | Champions League second legs were graded on the score after 90 minutes (2-2, 1-1, 4-1), never on extra time. | The same | Not needed |
| Europa League second legs | Eight matches stayed ungraded. FotMob must confirm their 90-minute score, and the copy has no FotMob matches after 23 December. | Right: no grade is better than one that includes extra time. If FotMob is late in March, these picks wait. | Front page and weekly report, no email |
| Two legs, same clubs | Each leg has its own forecast, pick and grade. | The same | Not needed |
| A refresh during extra time | It stops with "Unknown match status"; the next one works. | Skip that match and save the rest (fault 15) | Yes |
| Champions League final, 1-1, then penalties | Graded on 1-1: Home +0.25 half won, Home +0.50 won. | The same | Not needed |
| Neutral ground | The club listed first got about ten points too much (fault 5). The same happens in the Europa League final (26 May) and the Championship play-off final (29 May). | No home advantage | No |

## 3. End of season

| Checked | What happened | What should happen | Warned? |
|---|---|---|---|
| Championship play-off final | Priced, one master pick, graded on 90 minutes. Its home advantage is fault 5. | Graded right, priced without home advantage | No |
| Thirty matches within an hour | Three leagues finished together: 30 forecasts, 15 master picks, 9 Lucky picks. The closing collector got all 20 closing prices due at that moment. All picks graded. | The same | Not needed |
| Weeks without matches | The run ends green with "No fixtures in the next 3 days". The hourly price recording stays off, and no false alarm came. The lists of 30 May stay on the page until the next match day. | The same; look at the date before betting in June | Not needed |
| The alarms' next check | With few picks the front page guesses dates years ahead ("about 30 Jul 2029"). The guess only assumes today's pace. | Harmless | Not needed |

## 4. New season

| Checked | What happened | What should happen | Warned? |
|---|---|---|---|
| Missing season files | The refresh was red on 2 and 15 July and on 9, 17 and 24 August, each time at the first missing file. On 31 August all nine leagues were saved. Until then forecasts used last season's results only: on 14 August 10 of 54 matches had no forecast. In five of those ten the new club had already played a match, but its result was not saved. | Save the leagues that have started (fault 10) | Yes, up to six times a day |
| Europa League | From 31 August it is red again: the loader looks for the 2026/27 files (fault 12). | Read the new season | Yes, six times a day |
| Champions League | Red from 1 July until football-data.org lists the new season. | One warning, not six a day | Yes, six times a day |
| Research refit | Its rule refuses the refits due from 12 July to 23 August, because not every league has a new file. All domestic forecasts of August ran on an old fit. | Use the results that exist (fault 11) | Yes |
| Promoted clubs | A club with no result yet in its new league gets no forecast: 5 of 27 matches on 7 August. That is right, but the email calls the name unknown and asks for an entry in the alias file. | "No result yet", and nothing to do (fault 18) | Yes, with the wrong advice |
| New names | Checked against Pinnacle's usual spelling, these would not match even after their first result, so each needs an entry in the alias file: Queens Park Rangers (in the Premier League), Peterborough and MK Dons (in the Championship), Sporting Gijón, Saint-Étienne, Bodrum FK and Adana Demirspor. Bodrum FK v Kocaelispor was lost this way in October. | An entry before August, once the promoted clubs are known | Yes, with the right advice |
| Between the Premier League and the Championship | A club's results in the other league do not count. Sunderland and Coventry, relegated in the rehearsal, were priced from their own older Championship seasons; Manchester United had none and got no forecast. Promoted West Bromwich, Middlesbrough and Birmingham got none in their first Premier League round. No club was mixed up. | The same, as built | Yes, as a club without a forecast |
| Little history | One result in the new league is enough for a forecast. There is no minimum, by design. | Your choice; the first weeks are the least certain | No |
| Alarm counts on 1 August | The master and Lucky counts restarted: "counting again since 1 Aug 2027, when a new season began". | The same | Not needed |

## 5. Changed matches

The lists picked these seven matches on Friday 15 January. Each was then changed; new runs followed on Saturday, reviews
on 19 and 21 January.

| Changed | What happened | What should happen | Warned? |
|---|---|---|---|
| Moved a day later | The Lucky set said "POSTPONED: now listed for 17 Jan". The master, cagey and value lists graded both the Saturday pick and the Sunday pick (fault 1). | One pick, one grade | Lucky flag only |
| Moved two hours earlier | Saturday's run had the new time. Lucky showed "Kickoff moved to 16 Jan 13:00 UTC". One grade. A run that missed the change would grade a late pick (fault 2, shown by its test). | The same, and never a late pick | Lucky flag only |
| Postponed to March | Lucky showed "NO LONGER IN THE FIXTURE LIST". No grade; the treble counts the leg as refunded a day later. The March match would get its own pick. | The same | Lucky flag; listed on the front page after 48 hours |
| Abandoned, then awarded 0-3 | England: never graded, listed as "without a result". Its treble never settles (fault 17). Turkey: graded on the awarded score (fault 3, shown by its test). | No grade, leg refunded | England: front page. Turkey: no |
| Switched to the other ground | The next run priced it the right way round and picked it again. The old pick stays ungraded. | The same | Lucky flag; front page after 48 hours |
| Result corrected from 1-0 to 0-1 | The next review changed the score and the grade in every list. | The same | Not needed |
| Kickoff corrected by five minutes after the match | Graded once, in all lists. In the Champions League the same correction stops all later results (fault 13); a corrected date does so in the nine leagues (fault 14). | The same everywhere | Not needed; faults 13 and 14 email |

One thing for you to check, not a fault in the code: a match moved by up to 36 hours keeps its bet here and is graded on
the later result. The Lucky flag already says "postponed" after 12 hours. I did not look up what Pinnacle does.

## 6. Failures

| Failure | What happened | What should happen | Warned? |
|---|---|---|---|
| One free Pinnacle feed down | The other one takes over (existing tests; not rehearsed again). | The same | Not needed |
| Both free feeds down | The Odds API priced all 18 matches for 42 credits; 8 master picks, 8 Lucky picks. | The same | Yes: the hourly recording fails. The "backup feed used" email comes only if a review follows within 24 hours (fault 9) |
| All three odds feeds down | 18 forecasts, no price, no pick on any list, run green (fault 7). | A red run that says the lists are empty | Only by the hourly recording |
| All three empty | The same. | The same | The same |
| All three in a new format | The same. | The same | The same |
| Out of credits, free feeds down | The run stopped with "Odds API credits exhausted" and kept the last lists. The review warned too: "BACKUP ODDS CREDITS LOW". | The same | Yes, twice |
| All four keys expired | The forecast run stopped with "Incomplete forecast identity" (fault 16) and kept the last lists. The hourly recording and the Champions League refresh failed too. No message says that a key has expired. | A red run that names the key | Yes, without the reason |
| One key expired | A free Pinnacle feed: the other takes over. The Odds API: nothing changes until both free feeds fail. football-data.org: the Champions League refresh fails and results wait. | The same | Only for football-data.org, or when both free feeds fail |
| A key missing | The forecast run says "SETUP REQUIRED" and ends green (fault 8). | A red run | Only for football-data.org |
| ESPN and the news in a new format, weather down | Forecast, prices and lists as usual. The Heads-up has less to say. | The same | Not needed |
| football-data.org and football-data.co.uk down | Both refreshes failed and the old files stayed. The review still ran: nine matches listed as "without a result", nothing graded wrong. | The same | Yes: the refreshes fail, up to 12 emails a day |
| football-data.org refuses the key, football-data.co.uk sends a web page | The same. The web page was refused and never stored. | The same | Yes |
| Both in a new format | The same: "Missing required CSV columns", "Expected Champions League competition payload". | The same | Yes |
| Sources back after three days | The next refresh worked and the review graded all nine matches. | The same | Not needed |
| FotMob late or in a new format | The FotMob step always ends green. The forecast falls back to the older model (fault 4) and Europa League knockout picks wait for a grade. | A warning on the forecast run | No |
| GitHub runs late | Real scheduled forecast runs started 0.6 to 23.8 hours late, half of them more than 10 hours. With your own extra runs, 3 of 448 matches since 24 November had no run in their last 24 hours; with the scheduled runs alone it would have been 42. | A warning when a day is missed (fault 6) | No |
| GitHub runs cancelled or overlapping | Runs of one kind wait for each other. A late push is joined to the newer main, and an older forecast never replaces a newer one (code and existing tests). A cancelled run sends no email (fault 6). | A warning when no run follows | No |

## Fixes, in order

One PR each. Wrong grades come first; after that, the date each one is needed.

| Order | PR | Faults | Needed by |
|---:|---|---|---|
| 1 | **List grading uses the forecast report's two checks:** each match counts once, and never a pick made after the real kickoff. It must not regrade anything already graded; none of today's picks would change. | 1, 2 | Now |
| 2 | **Awarded Turkish matches stay ungraded.** A row without a half-time score and statistics is not a played match. Grading only: the same rows also train the models, and changing that needs the release gate. | 3 | Now |
| 3 | **The forecast run warns** when the older research model priced a match, when no match has a price, and when a key is missing. | 4, 7, 8 | Now |
| 4 | **The daily review warns** about a day without a forecast run, and looks back to the last review that could send an email instead of 24 hours. | 6, 9 | Now |
| 5 | **Each of the nine leagues is saved on its own,** so one missing file or one corrected date no longer stops the others. | 10, 14 | Now for the corrected date, 1 July 2027 for the new files |
| 6 | **The Champions League loader** accepts a match in extra time and a corrected kickoff. | 13, 15 | 16 February 2027 |
| 7 | **Trebles with an abandoned match settle:** a lost leg makes the treble lost at once, and an abandoned leg counts as refunded. | 17 | Before spring |
| 8 | **Finals.** Your decision first. I would leave the three finals out of the lists: they are too few to test a new probability, and a new probability must pass the release gate. | 5 | 26 May 2027 |
| 9 | **The research refit uses the results that exist** and does not wait for leagues that have not started. This changes a written release rule, so it needs your yes. | 11 | 7 August 2027 |
| 10 | **The Europa League loader works for any season.** Its two sources' addresses for 2027/28 can only be checked when they exist. | 12 | Mid-September 2027 |
| 11 | **Small repairs:** kickoff times for the last-resort fixture list, the right advice for promoted clubs, and the main goals line in the narrow-margin report. | 16, 18, 19 | 7 August 2027 for the promoted clubs |

Not a PR yet: when the promoted clubs are known in May and June, add their Pinnacle names to the alias file before
7 August.

## What the rehearsal did not cover

- **GitHub itself.** Late, cancelled and overlapping runs were judged from the code, the existing tests and the real start
  times.
- **The two research refits.** They take over an hour each. Only their rules for starting were tested, so every rehearsed
  forecast carried an old-fit warning, which I ignored.
- **FotMob's own pages.** The copy's FotMob matches stop on 23 December.
- **How the providers will really behave next summer.** I assumed that football-data.co.uk has no file for a season until
  its first results, as the start dates of the last three seasons suggest, and that football-data.org has no new
  Champions League season on 1 July.
- **Play-offs outside England.** I assumed that Pinnacle lists them under another name than the league. The runs would then
  skip them.
- **The real promoted clubs, draws and dates.** All are invented.
