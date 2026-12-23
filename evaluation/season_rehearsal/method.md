# How the rehearsal works

Report and tests only. Nothing live changes, no provider is asked for anything, and every match, price and result in it
is invented.

1. **A copy.** `sandbox.py` makes a small copy of the repository on this computer with its own "main" beside it. The
   copy can only publish to that second copy, never to GitHub. Only committed files are copied, so nothing private can
   be in it.
2. **A moved clock.** Every program in the copy starts with `boot/sitecustomize.py`, which sets the date the scenario
   needs (15 January 2027, 7 August 2027 and so on).
3. **An invented internet.** The same file replaces the network. `fake_web.py` answers in the providers' own formats:
   the two free Pinnacle feeds, The Odds API, football-data.org, football-data.co.uk, the two Europa League sources,
   ESPN, the news and the weather. Any other address fails. Each source can be switched to: down, slow, refusing the
   key, out of credits, empty, late, or answering in a new format.
4. **An invented season.** `worlds.py` builds the rest of 2026/27 and the start of 2027/28 for all 11 competitions:
   real club names and real calendar dates, invented scores and prices, two-legged knockout ties, finals, play-offs,
   promoted and relegated clubs.
5. **The real programs.** `rehearse.py` runs the commands the GitHub workflows run: the training and Champions League
   refresh, the forecast with its lists, Lucky and publishing step, the line history, the closing prices, the daily
   review with grading and alarms, and the reports. It also reads which step would have turned the run red, because a
   red run is what sends the email.
6. **The scenarios.** `scenarios.py` holds the 16 stories. What each one showed is in `results.json`.

Run it again:

```bash
python evaluation/season_rehearsal/sandbox.py --base <folder>/base.git
python evaluation/season_rehearsal/worlds.py --output <folder>/world.json
python evaluation/season_rehearsal/scenarios.py changes finals --base <folder>/base.git --world <folder>/world.json --runs <folder>/runs
```

`run_gaps.py` is the only part that reads real data: the times of the archived forecast runs and the kickoffs they
listed (no price, chance or result).

## What the rehearsal cannot show

- GitHub itself: late, dropped and cancelled runs were checked in the code, in the tests and in the real run times.
- The two research refits (over an hour each) were not run. Their rules for starting were tested directly. So every
  rehearsed forecast carries the "stale research fit" warning; it is ignored in the results unless it is the point.
- FotMob's stored matches stop on 23 December 2026, so rehearsed matches have no FotMob figures.
- How each provider really behaves next summer. Where the report relies on a guess, it says so.
