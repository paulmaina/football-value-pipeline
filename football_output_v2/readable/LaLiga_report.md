# La Liga — football model report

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

## 2027-01-02 — Espanyol vs Barcelona

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Espanyol +1.25 | 3.10 | 54.2% | 36.4% |
| Espanyol +1.50 | 2.54 | 54.2% | 36.4% |
| Espanyol +1.75 | 2.28 | 54.2% | 36.4% |
| Espanyol +2.00 | 2.02 | 69.8% | 57.7% |
| Espanyol +2.25 | 1.80 | 69.8% | 57.7% |
| Espanyol +2.50 | 1.64 | 69.8% | 57.7% |
| Espanyol +2.75 | 1.48 | 69.8% | 57.7% |
| Espanyol +3.00 | 1.34 | 81.9% | 75.2% |
| Espanyol +3.25 | 1.29 | 81.9% | 75.2% |
| Barcelona -3.25 | 3.68 | 24.9% | 24.8% |
| Barcelona -3.00 | 3.34 | 40.0% | 42.3% |
| Barcelona -2.75 | 2.69 | 40.0% | 42.3% |
| Barcelona -2.50 | 2.34 | 40.0% | 42.3% |
| Barcelona -2.25 | 2.11 | 40.0% | 42.3% |
| Barcelona -2.00 | 1.84 | 57.4% | 63.6% |
| Barcelona -1.75 | 1.65 | 57.4% | 63.6% |
| Barcelona -1.50 | 1.53 | 57.4% | 63.6% |
| Barcelona -1.25 | 1.38 | 57.4% | 63.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +3.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Home +3.00 @ 1.34 (safe, below fair price)
- **Master shortlist:** yes: rank 15 (safe), Asian Handicap Home +3.00 @ 1.34

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +3.00 | 1.34 | 81.9% | 75.2% | +6.7 | research too optimistic | safe, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +3.25 | 1.29 | 81.9% | 75.2% | +6.7 | research too optimistic | safe, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -1.25 | 1.38 | 57.4% | 63.6% | -6.2 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -1.50 | 1.53 | 57.4% | 63.6% | -6.2 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -1.75 | 1.65 | 57.4% | 63.6% | -6.2 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -2.00 | 1.84 | 57.4% | 63.6% | -6.2 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +2.00 | 2.02 | 69.8% | 57.7% | +12.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +2.25 | 1.80 | 69.8% | 57.7% | +12.1 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +2.50 | 1.64 | 69.8% | 57.7% | +12.1 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +2.75 | 1.48 | 69.8% | 57.7% | +12.1 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -2.25 | 2.11 | 40.0% | 42.3% | -2.2 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.50 | 2.34 | 40.0% | 42.3% | -2.2 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.75 | 2.69 | 40.0% | 42.3% | -2.2 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -3.00 | 3.34 | 40.0% | 42.3% | -2.2 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 3.10 | 54.2% | 36.4% | +17.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.50 | 2.54 | 54.2% | 36.4% | +17.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.75 | 2.28 | 54.2% | 36.4% | +17.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -3.25 | 3.68 | 24.9% | 24.8% | +0.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 15, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Barcelona -3.00 at 3.34 (Pinnacle): cagey no-loss **42.3%**, research no-loss 40.0%, cagey expected value +0.3%.


---

## 2027-01-02 — Levante vs Valencia

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Levante -1.00 | 5.01 | 41.1% | 34.3% |
| Levante -0.75 | 3.47 | 41.1% | 34.3% |
| Levante -0.50 | 2.79 | 41.1% | 34.3% |
| Levante -0.25 | 2.38 | 41.1% | 34.3% |
| Levante +0.00 | 1.97 | 61.7% | 65.1% |
| Levante +0.25 | 1.66 | 60.5% | 65.1% |
| Levante +0.50 | 1.50 | 60.5% | 65.1% |
| Levante +0.75 | 1.35 | 60.5% | 65.1% |
| Levante +1.00 | 1.21 | 76.1% | 85.3% |
| Valencia -1.00 | 4.87 | 50.7% | 34.9% |
| Valencia -0.75 | 3.39 | 50.7% | 34.9% |
| Valencia -0.50 | 2.74 | 50.7% | 34.9% |
| Valencia -0.25 | 2.34 | 50.7% | 34.9% |
| Valencia +0.00 | 1.93 | 70.4% | 65.7% |
| Valencia +0.25 | 1.64 | 69.0% | 65.7% |
| Valencia +0.50 | 1.49 | 69.0% | 65.7% |
| Valencia +0.75 | 1.34 | 69.0% | 65.7% |
| Valencia +1.00 | 1.20 | 82.7% | 85.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.21
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.21 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home +1.00 @ 1.21

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.20 | 82.7% | 85.7% | -3.0 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| **best** Asian Handicap Home +1.00 | 1.21 | 76.1% | 85.3% | -9.1 | research too pessimistic; flagged for inspection (research strongly disagrees) | safe, fair price | research strongly disagrees | eligible |
| Asian Handicap Away +0.00 | 1.93 | 70.4% | 65.7% | +4.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.25 | 1.64 | 69.0% | 65.7% | +3.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.50 | 1.49 | 69.0% | 65.7% | +3.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.75 | 1.34 | 69.0% | 65.7% | +3.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.50 | 60.5% | 65.1% | -4.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.35 | 60.5% | 65.1% | -4.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.97 | 61.7% | 65.1% | -3.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.66 | 60.5% | 65.1% | -4.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.34 | 50.7% | 34.9% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.74 | 50.7% | 34.9% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.39 | 50.7% | 34.9% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 4.87 | 50.7% | 34.9% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.47 | 41.1% | 34.3% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 5.01 | 41.1% | 34.3% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.38 | 41.1% | 34.3% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.79 | 41.1% | 34.3% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-02 — Rayo Vallecano vs Atletico Madrid

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Rayo Vallecano -0.25 | 4.49 | 29.6% | 18.3% |
| Rayo Vallecano +0.00 | 3.92 | 51.2% | 41.9% |
| Rayo Vallecano +0.25 | 2.81 | 50.4% | 41.9% |
| Rayo Vallecano +0.50 | 2.30 | 50.4% | 41.9% |
| Rayo Vallecano +0.75 | 2.04 | 50.4% | 41.9% |
| Rayo Vallecano +1.00 | 1.75 | 68.1% | 67.2% |
| Rayo Vallecano +1.25 | 1.58 | 68.1% | 67.2% |
| Rayo Vallecano +1.50 | 1.47 | 68.1% | 67.2% |
| Rayo Vallecano +1.75 | 1.34 | 68.1% | 67.2% |
| Atletico Madrid -1.75 | 3.47 | 42.1% | 32.8% |
| Atletico Madrid -1.50 | 2.83 | 42.1% | 32.8% |
| Atletico Madrid -1.25 | 2.51 | 42.1% | 32.8% |
| Atletico Madrid -1.00 | 2.17 | 61.2% | 58.1% |
| Atletico Madrid -0.75 | 1.87 | 61.2% | 58.1% |
| Atletico Madrid -0.50 | 1.68 | 61.2% | 58.1% |
| Atletico Madrid -0.25 | 1.48 | 61.2% | 58.1% |
| Atletico Madrid +0.00 | 1.28 | 79.7% | 81.7% |
| Atletico Madrid +0.25 | 1.23 | 78.3% | 81.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.28
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.28 (safe, fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Away +0.00 @ 1.28

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.28 | 79.7% | 81.7% | -2.0 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.23 | 78.3% | 81.7% | -3.5 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.75 | 68.1% | 67.2% | +0.9 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.58 | 68.1% | 67.2% | +0.9 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +1.50 | 1.47 | 68.1% | 67.2% | +0.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.75 | 1.34 | 68.1% | 67.2% | +0.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.48 | 61.2% | 58.1% | +3.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.68 | 61.2% | 58.1% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.87 | 61.2% | 58.1% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -1.00 | 2.17 | 61.2% | 58.1% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 3.92 | 51.2% | 41.9% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.81 | 50.4% | 41.9% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.30 | 50.4% | 41.9% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.04 | 50.4% | 41.9% | +8.5 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.51 | 42.1% | 32.8% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.83 | 42.1% | 32.8% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.47 | 42.1% | 32.8% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 4.49 | 29.6% | 18.3% | +11.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-02 — Real Sociedad vs CA Osasuna

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Real Sociedad -1.75 | 3.32 | 39.2% | 34.8% |
| Real Sociedad -1.50 | 2.73 | 39.2% | 34.8% |
| Real Sociedad -1.25 | 2.43 | 39.2% | 34.8% |
| Real Sociedad -1.00 | 2.11 | 58.1% | 58.6% |
| Real Sociedad -0.75 | 1.84 | 58.1% | 58.6% |
| Real Sociedad -0.50 | 1.66 | 58.1% | 58.6% |
| Real Sociedad -0.25 | 1.47 | 58.1% | 58.6% |
| Real Sociedad +0.00 | 1.28 | 76.9% | 81.4% |
| Real Sociedad +0.25 | 1.24 | 75.5% | 81.4% |
| CA Osasuna -0.25 | 4.43 | 33.2% | 18.6% |
| CA Osasuna +0.00 | 3.89 | 54.4% | 41.4% |
| CA Osasuna +0.25 | 2.83 | 53.5% | 41.4% |
| CA Osasuna +0.50 | 2.33 | 53.5% | 41.4% |
| CA Osasuna +0.75 | 2.08 | 53.5% | 41.4% |
| CA Osasuna +1.00 | 1.79 | 70.5% | 65.2% |
| CA Osasuna +1.25 | 1.61 | 70.5% | 65.2% |
| CA Osasuna +1.50 | 1.49 | 70.5% | 65.2% |
| CA Osasuna +1.75 | 1.36 | 70.5% | 65.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.28
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.28 (safe, fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Home +0.00 @ 1.28

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.28 | 76.9% | 81.4% | -4.5 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.24 | 75.5% | 81.4% | -6.0 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.79 | 70.5% | 65.2% | +5.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.61 | 70.5% | 65.2% | +5.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.49 | 70.5% | 65.2% | +5.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.36 | 70.5% | 65.2% | +5.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.47 | 58.1% | 58.6% | -0.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.66 | 58.1% | 58.6% | -0.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.84 | 58.1% | 58.6% | -0.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.11 | 58.1% | 58.6% | -0.5 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.89 | 54.4% | 41.4% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.83 | 53.5% | 41.4% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.33 | 53.5% | 41.4% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.08 | 53.5% | 41.4% | +12.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.43 | 39.2% | 34.8% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.73 | 39.2% | 34.8% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.32 | 39.2% | 34.8% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.43 | 33.2% | 18.6% | +14.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 4, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-03 — Celta Vigo vs Deportivo La Coruna

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Celta Vigo -0.50 | 1.91 | 62.0% | 50.9% |
| Deportivo La Coruna +0.50 | 1.99 | 49.6% | 49.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.91 | 62.0% | 50.9% | +11.1 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.50 | 1.99 | 49.6% | 49.1% | +0.5 | both agree (gap within ±4 points) | risky, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Malaga vs Elche

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Malaga +0.00 | 1.85 | 50.7% | 65.4% |
| Elche +0.00 | 2.06 | 79.1% | 61.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.85 | 50.7% | 65.4% | -14.7 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.00 | 2.06 | 79.1% | 61.7% | +17.3 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Real Madrid vs Getafe

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Real Madrid -2.50 | 1.87 | 39.2% | 46.3% |
| Getafe +2.50 | 2.02 | 70.6% | 53.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.50 | 2.02 | 70.6% | 53.7% | +16.9 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 1.87 | 39.2% | 46.3% | -7.2 | research too pessimistic | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Getafe +2.50 at 2.02 (Pinnacle): cagey no-loss **53.7%**, research no-loss 70.6%, cagey expected value +8.4%.


---

## 2027-01-03 — Real Racing Club de Santander vs Athletic Bilbao

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Real Racing Club de Santander +0.75 | 1.99 | 47.9% | 43.4% |
| Athletic Bilbao -0.75 | 1.92 | 63.6% | 56.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.75 | 1.92 | 63.6% | 56.6% | +7.0 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.75 | 1.99 | 47.9% | 43.4% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Villarreal vs Sevilla

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Villarreal -0.50 | 1.92 | 52.5% | 51.0% |
| Sevilla +0.50 | 1.99 | 58.8% | 49.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.92 | 52.5% | 51.0% | +1.6 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.50 | 1.99 | 58.8% | 49.0% | +9.8 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-04 — Real Betis vs Alaves

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Real Betis -0.75 | 1.89 | 51.5% | 57.3% |
| Alaves +0.75 | 2.02 | 59.8% | 42.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 1.89 | 51.5% | 57.3% | -5.8 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.75 | 2.02 | 59.8% | 42.7% | +17.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
