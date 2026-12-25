# Premier League — football model report

Fixtures in this report: **10**.

> Asian handicap lines only, as the lists and the master take them. Each match shows the two models the shortlists use, side by side, on Pinnacle's quoted Asian handicap lines, and the master's verdict: **Research** (the value shortlist's model, independent of bookmaker odds) and **Cagey** (the cagey tier's market view, built from Pinnacle's prices). Probabilities are model estimates, not guarantees. No probability here is blended or averaged.

## Quick reference

- **Research:** The value shortlist's model: team form, goal rates and xG, never bookmaker odds. Live research v5 (C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly as the forecast carries it.
- **Cagey:** The cagey tier's market view: Pinnacle's 1X2, O/U 2.5 and main AH line with the margin removed, plus the narrow-margin correction (D_pow2 for domestic leagues, D for UCL/UEL, D where D_pow2's power fit fails). Blank without Pinnacle 1X2 and O/U 2.5.
- **No-loss:** The chance a bet does not lose: a win, a half win or a refund (push) on that exact line.
- **Gap:** Research minus cagey no-loss on the same Pinnacle offer, in percentage points (the master's g). +4 or more: research too optimistic; -4 or less: research too pessimistic; -8 or less with cagey no-loss of 85% or more: flagged for inspection.
- **Cagey tier:** The master's market classes from the cagey no-loss: safe (75% or more), risky (below 50%), in between otherwise; fair price when the Pinnacle price is within its 2.70% margin of the cagey fair odds.
- **Best offer:** The fixture's master pick, or else the Pinnacle offer the master's own rule would choose for it (safe first, then chance of profit), shown with both views and the master's labels.
- **Fixture source:** Football-Data may include bookmaker prices. A schedule fallback may supply fixtures without betting prices, so EV fields can legitimately be blank.

---

## 2026-12-26 — Aston Villa vs Leeds United

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Aston Villa -1.25 | 3.75 | 32.0% | 22.0% |
| Aston Villa -1.00 | 3.30 | 51.1% | 44.4% |
| Aston Villa -0.75 | 2.56 | 51.1% | 44.4% |
| Aston Villa -0.50 | 2.18 | 51.1% | 44.4% |
| Aston Villa -0.25 | 1.89 | 51.1% | 44.4% |
| Aston Villa +0.00 | 1.60 | 71.4% | 71.6% |
| Aston Villa +0.25 | 1.45 | 70.0% | 71.6% |
| Aston Villa +0.50 | 1.36 | 70.0% | 71.6% |
| Aston Villa +0.75 | 1.25 | 70.0% | 71.6% |
| Leeds United -0.75 | 4.26 | 39.9% | 28.4% |
| Leeds United -0.50 | 3.33 | 39.9% | 28.4% |
| Leeds United -0.25 | 2.91 | 39.9% | 28.4% |
| Leeds United +0.00 | 2.48 | 61.4% | 55.6% |
| Leeds United +0.25 | 2.01 | 60.2% | 55.6% |
| Leeds United +0.50 | 1.75 | 60.2% | 55.6% |
| Leeds United +0.75 | 1.56 | 60.2% | 55.6% |
| Leeds United +1.00 | 1.36 | 76.4% | 78.0% |
| Leeds United +1.25 | 1.30 | 76.4% | 78.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.36
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.36 (safe, fair price)
- **Master shortlist:** yes: rank 15 (safe), Asian Handicap Away +1.00 @ 1.36

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.36 | 76.4% | 78.0% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.30 | 76.4% | 78.0% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.60 | 71.4% | 71.6% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.45 | 70.0% | 71.6% | -1.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.36 | 70.0% | 71.6% | -1.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.25 | 70.0% | 71.6% | -1.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.48 | 61.4% | 55.6% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.01 | 60.2% | 55.6% | +4.6 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.75 | 60.2% | 55.6% | +4.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.56 | 60.2% | 55.6% | +4.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.89 | 51.1% | 44.4% | +6.6 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.18 | 51.1% | 44.4% | +6.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.56 | 51.1% | 44.4% | +6.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.30 | 51.1% | 44.4% | +6.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.91 | 39.9% | 28.4% | +11.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.33 | 39.9% | 28.4% | +11.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.26 | 39.9% | 28.4% | +11.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.75 | 32.0% | 22.0% | +10.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 15, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-26 — Everton vs Sunderland

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Everton -1.50 | 3.75 | 32.2% | 23.7% |
| Everton -1.25 | 3.30 | 32.2% | 23.7% |
| Everton -1.00 | 2.86 | 53.3% | 50.2% |
| Everton -0.75 | 2.25 | 53.3% | 50.2% |
| Everton -0.50 | 1.94 | 53.3% | 50.2% |
| Everton -0.25 | 1.66 | 53.3% | 50.2% |
| Everton +0.00 | 1.39 | 75.8% | 78.6% |
| Everton +0.25 | 1.30 | 74.3% | 78.6% |
| Everton +0.50 | 1.24 | 74.3% | 78.6% |
| Sunderland -0.50 | 4.34 | 34.6% | 21.4% |
| Sunderland -0.25 | 3.76 | 34.6% | 21.4% |
| Sunderland +0.00 | 3.19 | 59.2% | 49.8% |
| Sunderland +0.25 | 2.33 | 58.1% | 49.8% |
| Sunderland +0.50 | 1.96 | 58.1% | 49.8% |
| Sunderland +0.75 | 1.71 | 58.1% | 49.8% |
| Sunderland +1.00 | 1.47 | 76.2% | 76.3% |
| Sunderland +1.25 | 1.36 | 76.2% | 76.3% |
| Sunderland +1.50 | 1.30 | 76.2% | 76.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.47
- **Cagey tier:** yes: Asian Handicap Home +0.50 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 7 (safe), Asian Handicap Home +0.50 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.50 | 1.24 | 74.3% | 78.6% | -4.2 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.39 | 75.8% | 78.6% | -2.8 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.30 | 74.3% | 78.6% | -4.2 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.47 | 76.2% | 76.3% | -0.1 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.36 | 76.2% | 76.3% | -0.1 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.30 | 76.2% | 76.3% | -0.1 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 1.66 | 53.3% | 50.2% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.94 | 53.3% | 50.2% | +3.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.25 | 53.3% | 50.2% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.86 | 53.3% | 50.2% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.19 | 59.2% | 49.8% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.33 | 58.1% | 49.8% | +8.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.96 | 58.1% | 49.8% | +8.3 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.71 | 58.1% | 49.8% | +8.3 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 3.30 | 32.2% | 23.7% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.75 | 32.2% | 23.7% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.76 | 34.6% | 21.4% | +13.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 4.34 | 34.6% | 21.4% | +13.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 7, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-26 — Fulham vs Brighton

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Fulham -0.50 | 4.26 | 36.1% | 21.9% |
| Fulham -0.25 | 3.75 | 36.1% | 21.9% |
| Fulham +0.00 | 3.24 | 58.7% | 47.5% |
| Fulham +0.25 | 2.43 | 57.6% | 47.5% |
| Fulham +0.50 | 2.05 | 57.6% | 47.5% |
| Fulham +0.75 | 1.80 | 57.6% | 47.5% |
| Fulham +1.00 | 1.55 | 74.9% | 72.2% |
| Fulham +1.25 | 1.43 | 74.9% | 72.2% |
| Fulham +1.50 | 1.35 | 74.9% | 72.2% |
| Brighton -1.50 | 3.35 | 33.9% | 27.8% |
| Brighton -1.25 | 2.96 | 33.9% | 27.8% |
| Brighton -1.00 | 2.58 | 53.8% | 52.5% |
| Brighton -0.75 | 2.11 | 53.8% | 52.5% |
| Brighton -0.50 | 1.86 | 53.8% | 52.5% |
| Brighton -0.25 | 1.62 | 53.8% | 52.5% |
| Brighton +0.00 | 1.38 | 74.6% | 78.1% |
| Brighton +0.25 | 1.30 | 73.1% | 78.1% |
| Brighton +0.50 | 1.25 | 73.1% | 78.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.25 @ 1.43
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.38 (safe, fair price)
- **Master shortlist:** yes: rank 14 (safe), Asian Handicap Away +0.00 @ 1.38

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.38 | 74.6% | 78.1% | -3.5 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.30 | 73.1% | 78.1% | -4.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.25 | 73.1% | 78.1% | -4.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +1.50 | 1.35 | 74.9% | 72.2% | +2.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +1.00 | 1.55 | 74.9% | 72.2% | +2.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.43 | 74.9% | 72.2% | +2.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away -0.25 | 1.62 | 53.8% | 52.5% | +1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.86 | 53.8% | 52.5% | +1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.75 | 2.11 | 53.8% | 52.5% | +1.4 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 2.58 | 53.8% | 52.5% | +1.4 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 3.24 | 58.7% | 47.5% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.43 | 57.6% | 47.5% | +10.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.05 | 57.6% | 47.5% | +10.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 1.80 | 57.6% | 47.5% | +10.1 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 2.96 | 33.9% | 27.8% | +6.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 3.35 | 33.9% | 27.8% | +6.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 3.75 | 36.1% | 21.9% | +14.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 4.26 | 36.1% | 21.9% | +14.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 14, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-26 — Hull City vs Liverpool

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Hull City +0.00 | 5.10 | 64.1% | 34.3% |
| Hull City +0.25 | 3.48 | 62.9% | 34.3% |
| Hull City +0.50 | 2.79 | 62.9% | 34.3% |
| Hull City +0.75 | 2.46 | 62.9% | 34.3% |
| Hull City +1.00 | 2.14 | 78.9% | 58.5% |
| Hull City +1.25 | 1.83 | 78.9% | 58.5% |
| Hull City +1.50 | 1.65 | 78.9% | 58.5% |
| Hull City +1.75 | 1.49 | 78.9% | 58.5% |
| Hull City +2.00 | 1.33 | 89.7% | 76.9% |
| Liverpool -2.00 | 3.50 | 28.9% | 41.5% |
| Liverpool -1.75 | 2.74 | 28.9% | 41.5% |
| Liverpool -1.50 | 2.34 | 28.9% | 41.5% |
| Liverpool -1.25 | 2.06 | 28.9% | 41.5% |
| Liverpool -1.00 | 1.79 | 48.1% | 65.7% |
| Liverpool -0.75 | 1.60 | 48.1% | 65.7% |
| Liverpool -0.50 | 1.49 | 48.1% | 65.7% |
| Liverpool -0.25 | 1.34 | 48.1% | 65.7% |
| Liverpool +0.00 | 1.19 | 69.4% | 85.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.00 @ 1.33
- **Cagey tier:** yes: Asian Handicap Home +2.00 @ 1.33 (safe, below fair price)
- **Master shortlist:** yes: rank 11 (safe), Asian Handicap Home +2.00 @ 1.33

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.19 | 69.4% | 85.6% | -16.2 | research too pessimistic; flagged for inspection (research strongly disagrees) | safe, fair price | research strongly disagrees | eligible |
| **best** Asian Handicap Home +2.00 | 1.33 | 89.7% | 76.9% | +12.8 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.34 | 48.1% | 65.7% | -17.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.49 | 48.1% | 65.7% | -17.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.60 | 48.1% | 65.7% | -17.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -1.00 | 1.79 | 48.1% | 65.7% | -17.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +1.00 | 2.14 | 78.9% | 58.5% | +20.4 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 1.83 | 78.9% | 58.5% | +20.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.65 | 78.9% | 58.5% | +20.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.49 | 78.9% | 58.5% | +20.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 2.06 | 28.9% | 41.5% | -12.6 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.34 | 28.9% | 41.5% | -12.6 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 2.74 | 28.9% | 41.5% | -12.6 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 3.50 | 28.9% | 41.5% | -12.6 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.79 | 62.9% | 34.3% | +28.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.46 | 62.9% | 34.3% | +28.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 5.10 | 64.1% | 34.3% | +29.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.48 | 62.9% | 34.3% | +28.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 11, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-26 — Ipswich Town vs Brentford

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Ipswich Town -0.25 | 4.28 | 26.2% | 19.3% |
| Ipswich Town +0.00 | 3.78 | 46.1% | 41.4% |
| Ipswich Town +0.25 | 2.81 | 45.5% | 41.4% |
| Ipswich Town +0.50 | 2.33 | 45.5% | 41.4% |
| Ipswich Town +0.75 | 2.07 | 45.5% | 41.4% |
| Ipswich Town +1.00 | 1.79 | 62.7% | 65.2% |
| Ipswich Town +1.25 | 1.61 | 62.7% | 65.2% |
| Ipswich Town +1.50 | 1.49 | 62.7% | 65.2% |
| Ipswich Town +1.75 | 1.36 | 62.7% | 65.2% |
| Brentford -1.75 | 3.32 | 48.3% | 34.8% |
| Brentford -1.50 | 2.74 | 48.3% | 34.8% |
| Brentford -1.25 | 2.44 | 48.3% | 34.8% |
| Brentford -1.00 | 2.12 | 65.9% | 58.6% |
| Brentford -0.75 | 1.85 | 65.9% | 58.6% |
| Brentford -0.50 | 1.66 | 65.9% | 58.6% |
| Brentford -0.25 | 1.48 | 65.9% | 58.6% |
| Brentford +0.00 | 1.30 | 82.3% | 80.7% |
| Brentford +0.25 | 1.25 | 80.9% | 80.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.30
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.30 (safe, fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Away +0.00 @ 1.30

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.30 | 82.3% | 80.7% | +1.7 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +0.25 | 1.25 | 80.9% | 80.7% | +0.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +1.00 | 1.79 | 62.7% | 65.2% | -2.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.61 | 62.7% | 65.2% | -2.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.50 | 1.49 | 62.7% | 65.2% | -2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +1.75 | 1.36 | 62.7% | 65.2% | -2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.48 | 65.9% | 58.6% | +7.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 1.66 | 65.9% | 58.6% | +7.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.75 | 1.85 | 65.9% | 58.6% | +7.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -1.00 | 2.12 | 65.9% | 58.6% | +7.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 3.78 | 46.1% | 41.4% | +4.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.81 | 45.5% | 41.4% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.33 | 45.5% | 41.4% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.07 | 45.5% | 41.4% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.44 | 48.3% | 34.8% | +13.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.74 | 48.3% | 34.8% | +13.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.32 | 48.3% | 34.8% | +13.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 4.28 | 26.2% | 19.3% | +6.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-26 — Newcastle United vs Manchester City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Newcastle United +0.50 | 2.02 | 54.9% | 48.3% |
| Manchester City -0.50 | 1.89 | 56.6% | 51.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.50 | 1.89 | 56.6% | 51.7% | +5.0 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.50 | 2.02 | 54.9% | 48.3% | +6.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-26 — Tottenham Hotspur vs Bournemouth

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Tottenham Hotspur -1.25 | 3.85 | 38.1% | 21.9% |
| Tottenham Hotspur -1.00 | 3.41 | 55.6% | 43.0% |
| Tottenham Hotspur -0.75 | 2.64 | 55.6% | 43.0% |
| Tottenham Hotspur -0.50 | 2.24 | 55.6% | 43.0% |
| Tottenham Hotspur -0.25 | 1.95 | 55.6% | 43.0% |
| Tottenham Hotspur +0.00 | 1.65 | 73.2% | 70.4% |
| Tottenham Hotspur +0.25 | 1.48 | 71.8% | 70.4% |
| Tottenham Hotspur +0.50 | 1.38 | 71.8% | 70.4% |
| Tottenham Hotspur +0.75 | 1.27 | 71.8% | 70.4% |
| Bournemouth -0.75 | 4.05 | 37.7% | 29.6% |
| Bournemouth -0.50 | 3.20 | 37.7% | 29.6% |
| Bournemouth -0.25 | 2.80 | 37.7% | 29.6% |
| Bournemouth +0.00 | 2.38 | 57.0% | 57.0% |
| Bournemouth +0.25 | 1.95 | 55.9% | 57.0% |
| Bournemouth +0.50 | 1.71 | 55.9% | 57.0% |
| Bournemouth +0.75 | 1.53 | 55.9% | 57.0% |
| Bournemouth +1.00 | 1.35 | 71.5% | 78.1% |
| Bournemouth +1.25 | 1.29 | 71.5% | 78.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.25 @ 1.48
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.35 (safe, below fair price)
- **Master shortlist:** yes: rank 13 (safe), Asian Handicap Away +1.00 @ 1.35

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.35 | 71.5% | 78.1% | -6.7 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.29 | 71.5% | 78.1% | -6.7 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.65 | 73.2% | 70.4% | +2.8 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.48 | 71.8% | 70.4% | +1.4 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.38 | 71.8% | 70.4% | +1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.27 | 71.8% | 70.4% | +1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.38 | 57.0% | 57.0% | +0.0 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.95 | 55.9% | 57.0% | -1.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.71 | 55.9% | 57.0% | -1.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.53 | 55.9% | 57.0% | -1.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.64 | 55.6% | 43.0% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.41 | 55.6% | 43.0% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.95 | 55.6% | 43.0% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.24 | 55.6% | 43.0% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.80 | 37.7% | 29.6% | +8.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.20 | 37.7% | 29.6% | +8.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.05 | 37.7% | 29.6% | +8.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.85 | 38.1% | 21.9% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 13, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-27 — Coventry City vs Chelsea

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Coventry City +0.75 | 2.05 | 50.1% | 41.9% |
| Chelsea -0.75 | 1.86 | 61.6% | 58.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.75 | 1.86 | 61.6% | 58.1% | +3.4 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.75 | 2.05 | 50.1% | 41.9% | +8.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-27 — Crystal Palace vs Arsenal

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Crystal Palace +1.25 | 2.02 | 65.7% | 55.5% |
| Arsenal -1.25 | 1.89 | 44.8% | 44.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.25 | 2.02 | 65.7% | 55.5% | +10.3 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 1.89 | 44.8% | 44.5% | +0.3 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-27 — Manchester United vs Nottingham Forest

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Manchester United -0.50 | 2.06 | 53.1% | 47.3% |
| Nottingham Forest +0.50 | 1.85 | 58.3% | 52.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.85 | 58.3% | 52.7% | +5.6 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 2.06 | 53.1% | 47.3% | +5.8 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
