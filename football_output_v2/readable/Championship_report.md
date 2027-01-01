# Championship — football model report

Fixtures in this report: **11**.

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

## 2027-01-01 — Birmingham City vs Portsmouth

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Birmingham City -1.75 | 3.66 | 34.0% | 31.7% |
| Birmingham City -1.50 | 2.95 | 34.0% | 31.7% |
| Birmingham City -1.25 | 2.59 | 34.0% | 31.7% |
| Birmingham City -1.00 | 2.22 | 53.0% | 58.4% |
| Birmingham City -0.75 | 1.88 | 53.0% | 58.4% |
| Birmingham City -0.50 | 1.67 | 53.0% | 58.4% |
| Birmingham City -0.25 | 1.47 | 53.0% | 58.4% |
| Birmingham City +0.00 | 1.26 | 72.9% | 82.8% |
| Birmingham City +0.25 | 1.21 | 71.5% | 82.8% |
| Portsmouth -0.25 | 4.74 | 38.1% | 17.2% |
| Portsmouth +0.00 | 4.11 | 59.5% | 41.6% |
| Portsmouth +0.25 | 2.87 | 58.3% | 41.6% |
| Portsmouth +0.50 | 2.33 | 58.3% | 41.6% |
| Portsmouth +0.75 | 2.04 | 58.3% | 41.6% |
| Portsmouth +1.00 | 1.73 | 74.8% | 68.3% |
| Portsmouth +1.25 | 1.55 | 74.8% | 68.3% |
| Portsmouth +1.50 | 1.43 | 74.8% | 68.3% |
| Portsmouth +1.75 | 1.31 | 74.8% | 68.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.50 @ 1.43
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.26 (safe, fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Home +0.00 @ 1.26

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.26 | 72.9% | 82.8% | -9.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.21 | 71.5% | 82.8% | -11.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.73 | 74.8% | 68.3% | +6.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.55 | 74.8% | 68.3% | +6.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.43 | 74.8% | 68.3% | +6.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.31 | 74.8% | 68.3% | +6.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.47 | 53.0% | 58.4% | -5.4 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.67 | 53.0% | 58.4% | -5.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.88 | 53.0% | 58.4% | -5.4 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.22 | 53.0% | 58.4% | -5.4 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.11 | 59.5% | 41.6% | +17.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.87 | 58.3% | 41.6% | +16.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.33 | 58.3% | 41.6% | +16.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.04 | 58.3% | 41.6% | +16.7 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.59 | 34.0% | 31.7% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.95 | 34.0% | 31.7% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.66 | 34.0% | 31.7% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.74 | 38.1% | 17.2% | +20.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Bristol City vs West Ham United

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Bristol City +0.00 | 4.32 | 47.2% | 39.3% |
| Bristol City +0.25 | 3.02 | 46.6% | 39.3% |
| Bristol City +0.50 | 2.45 | 46.6% | 39.3% |
| Bristol City +0.75 | 2.14 | 46.6% | 39.3% |
| Bristol City +1.00 | 1.83 | 64.1% | 67.4% |
| Bristol City +1.25 | 1.61 | 64.1% | 67.4% |
| Bristol City +1.50 | 1.48 | 64.1% | 67.4% |
| Bristol City +1.75 | 1.34 | 64.1% | 67.4% |
| Bristol City +2.00 | 1.20 | 78.3% | 84.8% |
| West Ham United -2.00 | 4.95 | 46.7% | 32.6% |
| West Ham United -1.75 | 3.46 | 46.7% | 32.6% |
| West Ham United -1.50 | 2.80 | 46.7% | 32.6% |
| West Ham United -1.25 | 2.44 | 46.7% | 32.6% |
| West Ham United -1.00 | 2.09 | 65.0% | 60.7% |
| West Ham United -0.75 | 1.78 | 65.0% | 60.7% |
| West Ham United -0.50 | 1.60 | 65.0% | 60.7% |
| West Ham United -0.25 | 1.42 | 65.0% | 60.7% |
| West Ham United +0.00 | 1.24 | 82.2% | 83.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.24
- **Cagey tier:** yes: Asian Handicap Home +2.00 @ 1.20 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home +2.00 @ 1.20

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +2.00 | 1.20 | 78.3% | 84.8% | -6.5 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.24 | 82.2% | 83.3% | -1.2 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.83 | 64.1% | 67.4% | -3.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.61 | 64.1% | 67.4% | -3.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.50 | 1.48 | 64.1% | 67.4% | -3.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.75 | 1.34 | 64.1% | 67.4% | -3.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.42 | 65.0% | 60.7% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 1.60 | 65.0% | 60.7% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.75 | 1.78 | 65.0% | 60.7% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.00 | 2.09 | 65.0% | 60.7% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 4.32 | 47.2% | 39.3% | +7.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.02 | 46.6% | 39.3% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.45 | 46.6% | 39.3% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.14 | 46.6% | 39.3% | +7.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.44 | 46.7% | 32.6% | +14.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.80 | 46.7% | 32.6% | +14.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.46 | 46.7% | 32.6% | +14.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 4.95 | 46.7% | 32.6% | +14.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Bristol City +1.00 at 1.83 (Pinnacle): cagey no-loss **67.4%**, research no-loss 64.1%, cagey expected value +0.1%.


---

## 2027-01-01 — Burnley vs Sheffield United

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Burnley -0.75 | 3.91 | 46.7% | 30.5% |
| Burnley -0.50 | 3.10 | 46.7% | 30.5% |
| Burnley -0.25 | 2.67 | 46.7% | 30.5% |
| Burnley +0.00 | 2.22 | 67.5% | 60.5% |
| Burnley +0.25 | 1.83 | 66.1% | 60.5% |
| Burnley +0.50 | 1.62 | 66.1% | 60.5% |
| Burnley +0.75 | 1.45 | 66.1% | 60.5% |
| Burnley +1.00 | 1.28 | 81.0% | 80.7% |
| Burnley +1.25 | 1.24 | 81.0% | 80.7% |
| Sheffield United -1.25 | 4.38 | 26.1% | 19.3% |
| Sheffield United -1.00 | 3.90 | 44.4% | 39.5% |
| Sheffield United -0.75 | 2.93 | 44.4% | 39.5% |
| Sheffield United -0.50 | 2.44 | 44.4% | 39.5% |
| Sheffield United -0.25 | 2.09 | 44.4% | 39.5% |
| Sheffield United +0.00 | 1.72 | 65.4% | 69.5% |
| Sheffield United +0.25 | 1.52 | 64.1% | 69.5% |
| Sheffield United +0.50 | 1.40 | 64.1% | 69.5% |
| Sheffield United +0.75 | 1.28 | 64.1% | 69.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.28
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.28 (safe, below fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Home +1.00 @ 1.28

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.28 | 81.0% | 80.7% | +0.2 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.24 | 81.0% | 80.7% | +0.2 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.72 | 65.4% | 69.5% | -4.1 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.52 | 64.1% | 69.5% | -5.4 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.40 | 64.1% | 69.5% | -5.4 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.28 | 64.1% | 69.5% | -5.4 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.22 | 67.5% | 60.5% | +7.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.83 | 66.1% | 60.5% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.62 | 66.1% | 60.5% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.45 | 66.1% | 60.5% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 2.09 | 44.4% | 39.5% | +4.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.44 | 44.4% | 39.5% | +4.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.93 | 44.4% | 39.5% | +4.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.90 | 44.4% | 39.5% | +4.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.91 | 46.7% | 30.5% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.67 | 46.7% | 30.5% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.10 | 46.7% | 30.5% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 4.38 | 26.1% | 19.3% | +6.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Derby County vs Blackburn Rovers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Derby County -1.25 | 4.57 | 31.1% | 17.1% |
| Derby County -1.00 | 4.06 | 49.9% | 39.2% |
| Derby County -0.75 | 2.98 | 49.9% | 39.2% |
| Derby County -0.50 | 2.45 | 49.9% | 39.2% |
| Derby County -0.25 | 2.11 | 49.9% | 39.2% |
| Derby County +0.00 | 1.74 | 70.2% | 69.3% |
| Derby County +0.25 | 1.53 | 68.7% | 69.3% |
| Derby County +0.50 | 1.40 | 68.7% | 69.3% |
| Derby County +0.75 | 1.28 | 68.7% | 69.3% |
| Blackburn Rovers -0.75 | 3.94 | 41.3% | 30.7% |
| Blackburn Rovers -0.50 | 3.09 | 41.3% | 30.7% |
| Blackburn Rovers -0.25 | 2.66 | 41.3% | 30.7% |
| Blackburn Rovers +0.00 | 2.21 | 62.5% | 60.8% |
| Blackburn Rovers +0.25 | 1.82 | 61.3% | 60.8% |
| Blackburn Rovers +0.50 | 1.61 | 61.3% | 60.8% |
| Blackburn Rovers +0.75 | 1.44 | 61.3% | 60.8% |
| Blackburn Rovers +1.00 | 1.27 | 77.1% | 82.9% |
| Blackburn Rovers +1.25 | 1.23 | 77.1% | 82.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.27
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.27 (safe, fair price)
- **Master shortlist:** yes: rank 5 (safe), Asian Handicap Away +1.00 @ 1.27

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.27 | 77.1% | 82.9% | -5.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.23 | 77.1% | 82.9% | -5.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.40 | 68.7% | 69.3% | -0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.28 | 68.7% | 69.3% | -0.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.74 | 70.2% | 69.3% | +0.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.53 | 68.7% | 69.3% | -0.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.21 | 62.5% | 60.8% | +1.7 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.82 | 61.3% | 60.8% | +0.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.61 | 61.3% | 60.8% | +0.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.44 | 61.3% | 60.8% | +0.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.98 | 49.9% | 39.2% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.06 | 49.9% | 39.2% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.11 | 49.9% | 39.2% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.45 | 49.9% | 39.2% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.66 | 41.3% | 30.7% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.09 | 41.3% | 30.7% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.94 | 41.3% | 30.7% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.57 | 31.1% | 17.1% | +14.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 5, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Middlesbrough vs Preston North End

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Middlesbrough -2.50 | 3.28 | 30.9% | 28.1% |
| Middlesbrough -2.25 | 2.95 | 30.9% | 28.1% |
| Middlesbrough -2.00 | 2.63 | 48.2% | 48.7% |
| Middlesbrough -1.75 | 2.21 | 48.2% | 48.7% |
| Middlesbrough -1.50 | 1.97 | 48.2% | 48.7% |
| Middlesbrough -1.25 | 1.74 | 48.2% | 48.7% |
| Middlesbrough -1.00 | 1.51 | 66.5% | 72.9% |
| Middlesbrough -0.75 | 1.41 | 66.5% | 72.9% |
| Middlesbrough -0.50 | 1.34 | 66.5% | 72.9% |
| Preston North End +0.50 | 3.46 | 45.0% | 27.1% |
| Preston North End +0.75 | 3.08 | 45.0% | 27.1% |
| Preston North End +1.00 | 2.70 | 62.8% | 51.3% |
| Preston North End +1.25 | 2.21 | 62.8% | 51.3% |
| Preston North End +1.50 | 1.93 | 62.8% | 51.3% |
| Preston North End +1.75 | 1.73 | 62.8% | 51.3% |
| Preston North End +2.00 | 1.53 | 77.3% | 71.9% |
| Preston North End +2.25 | 1.43 | 77.3% | 71.9% |
| Preston North End +2.50 | 1.37 | 77.3% | 71.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.25 @ 1.43
- **Cagey tier:** yes: Asian Handicap Away +2.25 @ 1.43 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.34 | 66.5% | 72.9% | -6.4 | research too pessimistic | in between, fair price | none | eligible |
| **best** Asian Handicap Home -0.75 | 1.41 | 66.5% | 72.9% | -6.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.51 | 66.5% | 72.9% | -6.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.53 | 77.3% | 71.9% | +5.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.43 | 77.3% | 71.9% | +5.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.37 | 77.3% | 71.9% | +5.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.00 | 2.70 | 62.8% | 51.3% | +11.5 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.21 | 62.8% | 51.3% | +11.5 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.93 | 62.8% | 51.3% | +11.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.73 | 62.8% | 51.3% | +11.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 2.21 | 48.2% | 48.7% | -0.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.63 | 48.2% | 48.7% | -0.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 1.74 | 48.2% | 48.7% | -0.5 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.97 | 48.2% | 48.7% | -0.5 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -2.25 | 2.95 | 30.9% | 28.1% | +2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.28 | 30.9% | 28.1% | +2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.46 | 45.0% | 27.1% | +17.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 3.08 | 45.0% | 27.1% | +17.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Norwich City vs Lincoln City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Norwich City -1.75 | 3.51 | 42.4% | 32.2% |
| Norwich City -1.50 | 2.84 | 42.4% | 32.2% |
| Norwich City -1.25 | 2.51 | 42.4% | 32.2% |
| Norwich City -1.00 | 2.17 | 61.3% | 58.4% |
| Norwich City -0.75 | 1.86 | 61.3% | 58.4% |
| Norwich City -0.50 | 1.67 | 61.3% | 58.4% |
| Norwich City -0.25 | 1.48 | 61.3% | 58.4% |
| Norwich City +0.00 | 1.29 | 79.6% | 81.3% |
| Norwich City +0.25 | 1.24 | 78.1% | 81.3% |
| Lincoln City -0.25 | 4.42 | 29.9% | 18.7% |
| Lincoln City +0.00 | 3.88 | 51.2% | 41.6% |
| Lincoln City +0.25 | 2.83 | 50.3% | 41.6% |
| Lincoln City +0.50 | 2.33 | 50.3% | 41.6% |
| Lincoln City +0.75 | 2.06 | 50.3% | 41.6% |
| Lincoln City +1.00 | 1.76 | 67.8% | 67.8% |
| Lincoln City +1.25 | 1.58 | 67.8% | 67.8% |
| Lincoln City +1.50 | 1.46 | 67.8% | 67.8% |
| Lincoln City +1.75 | 1.33 | 67.8% | 67.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.29
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.29 (safe, fair price)
- **Master shortlist:** yes: rank 3 (safe), Asian Handicap Home +0.00 @ 1.29

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.29 | 79.6% | 81.3% | -1.8 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.24 | 78.1% | 81.3% | -3.2 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.76 | 67.8% | 67.8% | -0.0 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.58 | 67.8% | 67.8% | -0.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.46 | 67.8% | 67.8% | -0.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.33 | 67.8% | 67.8% | -0.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.48 | 61.3% | 58.4% | +2.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.67 | 61.3% | 58.4% | +2.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.86 | 61.3% | 58.4% | +2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.17 | 61.3% | 58.4% | +2.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.88 | 51.2% | 41.6% | +9.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.83 | 50.3% | 41.6% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.33 | 50.3% | 41.6% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.06 | 50.3% | 41.6% | +8.8 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.51 | 42.4% | 32.2% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.84 | 42.4% | 32.2% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.51 | 42.4% | 32.2% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.42 | 29.9% | 18.7% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Southampton vs Cardiff City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Southampton -1.50 | 3.05 | 42.4% | 32.8% |
| Southampton -1.25 | 2.75 | 42.4% | 32.8% |
| Southampton -1.00 | 2.46 | 58.9% | 51.5% |
| Southampton -0.75 | 2.11 | 58.9% | 51.5% |
| Southampton -0.50 | 1.89 | 58.9% | 51.5% |
| Southampton -0.25 | 1.68 | 58.9% | 51.5% |
| Southampton +0.00 | 1.47 | 75.0% | 73.6% |
| Southampton +0.25 | 1.38 | 73.5% | 73.6% |
| Southampton +0.50 | 1.32 | 73.5% | 73.6% |
| Cardiff City -0.50 | 3.57 | 35.6% | 26.4% |
| Cardiff City -0.25 | 3.20 | 35.6% | 26.4% |
| Cardiff City +0.00 | 2.83 | 53.6% | 48.5% |
| Cardiff City +0.25 | 2.30 | 52.7% | 48.5% |
| Cardiff City +0.50 | 2.01 | 52.7% | 48.5% |
| Cardiff City +0.75 | 1.81 | 52.7% | 48.5% |
| Cardiff City +1.00 | 1.60 | 67.8% | 67.2% |
| Cardiff City +1.25 | 1.49 | 67.8% | 67.2% |
| Cardiff City +1.50 | 1.41 | 67.8% | 67.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.47
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.47 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.47 | 75.0% | 73.6% | +1.4 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| **best** Asian Handicap Home +0.25 | 1.38 | 73.5% | 73.6% | -0.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.32 | 73.5% | 73.6% | -0.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.60 | 67.8% | 67.2% | +0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.49 | 67.8% | 67.2% | +0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.41 | 67.8% | 67.2% | +0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.68 | 58.9% | 51.5% | +7.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.89 | 58.9% | 51.5% | +7.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 2.11 | 58.9% | 51.5% | +7.4 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.46 | 58.9% | 51.5% | +7.4 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 2.83 | 53.6% | 48.5% | +5.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.30 | 52.7% | 48.5% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.01 | 52.7% | 48.5% | +4.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.81 | 52.7% | 48.5% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.75 | 42.4% | 32.8% | +9.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.05 | 42.4% | 32.8% | +9.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.20 | 35.6% | 26.4% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.57 | 35.6% | 26.4% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Southampton -1.50 at 3.05 (Pinnacle): cagey no-loss **32.8%**, research no-loss 42.4%, cagey expected value +0.0%.


---

## 2027-01-01 — Swansea City vs Charlton Athletic

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Swansea City -1.75 | 3.59 | 39.8% | 31.2% |
| Swansea City -1.50 | 2.93 | 39.8% | 31.2% |
| Swansea City -1.25 | 2.60 | 39.8% | 31.2% |
| Swansea City -1.00 | 2.26 | 58.9% | 56.4% |
| Swansea City -0.75 | 1.93 | 58.9% | 56.4% |
| Swansea City -0.50 | 1.72 | 58.9% | 56.4% |
| Swansea City -0.25 | 1.51 | 58.9% | 56.4% |
| Swansea City +0.00 | 1.30 | 77.9% | 81.0% |
| Swansea City +0.25 | 1.25 | 76.4% | 81.0% |
| Charlton Athletic -0.25 | 4.31 | 32.0% | 19.0% |
| Charlton Athletic +0.00 | 3.73 | 53.6% | 43.6% |
| Charlton Athletic +0.25 | 2.70 | 52.7% | 43.6% |
| Charlton Athletic +0.50 | 2.22 | 52.7% | 43.6% |
| Charlton Athletic +0.75 | 1.97 | 52.7% | 43.6% |
| Charlton Athletic +1.00 | 1.70 | 70.1% | 68.8% |
| Charlton Athletic +1.25 | 1.54 | 70.1% | 68.8% |
| Charlton Athletic +1.50 | 1.44 | 70.1% | 68.8% |
| Charlton Athletic +1.75 | 1.32 | 70.1% | 68.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.30
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.30 (safe, fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Home +0.00 @ 1.30

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.30 | 77.9% | 81.0% | -3.1 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.25 | 76.4% | 81.0% | -4.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.70 | 70.1% | 68.8% | +1.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.54 | 70.1% | 68.8% | +1.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.44 | 70.1% | 68.8% | +1.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.75 | 1.32 | 70.1% | 68.8% | +1.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 1.51 | 58.9% | 56.4% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.72 | 58.9% | 56.4% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.93 | 58.9% | 56.4% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.26 | 58.9% | 56.4% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.73 | 53.6% | 43.6% | +10.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.70 | 52.7% | 43.6% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.22 | 52.7% | 43.6% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.97 | 52.7% | 43.6% | +9.1 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.60 | 39.8% | 31.2% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.93 | 39.8% | 31.2% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.59 | 39.8% | 31.2% | +8.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.31 | 32.0% | 19.0% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 4, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Watford vs Queens Park Rangers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Watford -0.75 | 4.19 | 50.0% | 28.8% |
| Watford -0.50 | 3.29 | 50.0% | 28.8% |
| Watford -0.25 | 2.87 | 50.0% | 28.8% |
| Watford +0.00 | 2.43 | 70.3% | 56.4% |
| Watford +0.25 | 1.98 | 68.9% | 56.4% |
| Watford +0.50 | 1.73 | 68.9% | 56.4% |
| Watford +0.75 | 1.55 | 68.9% | 56.4% |
| Watford +1.00 | 1.36 | 82.9% | 78.4% |
| Watford +1.25 | 1.30 | 82.9% | 78.4% |
| Queens Park Rangers -1.25 | 3.74 | 23.6% | 21.6% |
| Queens Park Rangers -1.00 | 3.31 | 41.2% | 43.6% |
| Queens Park Rangers -0.75 | 2.59 | 41.2% | 43.6% |
| Queens Park Rangers -0.50 | 2.21 | 41.2% | 43.6% |
| Queens Park Rangers -0.25 | 1.93 | 41.2% | 43.6% |
| Queens Park Rangers +0.00 | 1.62 | 62.3% | 71.2% |
| Queens Park Rangers +0.25 | 1.46 | 61.1% | 71.2% |
| Queens Park Rangers +0.50 | 1.37 | 61.1% | 71.2% |
| Queens Park Rangers +0.75 | 1.26 | 61.1% | 71.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.36
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.36 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.36 | 82.9% | 78.4% | +4.6 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.25 | 1.30 | 82.9% | 78.4% | +4.6 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 1.62 | 62.3% | 71.2% | -8.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.46 | 61.1% | 71.2% | -10.0 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.37 | 61.1% | 71.2% | -10.0 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.26 | 61.1% | 71.2% | -10.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.73 | 68.9% | 56.4% | +12.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.55 | 68.9% | 56.4% | +12.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 2.43 | 70.3% | 56.4% | +14.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.98 | 68.9% | 56.4% | +12.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.93 | 41.2% | 43.6% | -2.5 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Away -0.50 | 2.21 | 41.2% | 43.6% | -2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.59 | 41.2% | 43.6% | -2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.31 | 41.2% | 43.6% | -2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.87 | 50.0% | 28.8% | +21.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.29 | 50.0% | 28.8% | +21.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 4.19 | 50.0% | 28.8% | +21.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.74 | 23.6% | 21.6% | +1.9 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — West Bromwich Albion vs Stoke City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| West Bromwich Albion -1.25 | 3.77 | 35.1% | 19.9% |
| West Bromwich Albion -1.00 | 3.31 | 55.2% | 44.8% |
| West Bromwich Albion -0.75 | 2.55 | 55.2% | 44.8% |
| West Bromwich Albion -0.50 | 2.16 | 55.2% | 44.8% |
| West Bromwich Albion -0.25 | 1.85 | 55.2% | 44.8% |
| West Bromwich Albion +0.00 | 1.54 | 76.0% | 74.0% |
| West Bromwich Albion +0.25 | 1.40 | 74.6% | 74.0% |
| West Bromwich Albion +0.50 | 1.32 | 74.6% | 74.0% |
| West Bromwich Albion +0.75 | 1.21 | 74.6% | 74.0% |
| Stoke City -0.75 | 4.83 | 34.3% | 26.0% |
| Stoke City -0.50 | 3.62 | 34.3% | 26.0% |
| Stoke City -0.25 | 3.14 | 34.3% | 26.0% |
| Stoke City +0.00 | 2.63 | 57.4% | 55.2% |
| Stoke City +0.25 | 2.06 | 56.3% | 55.2% |
| Stoke City +0.50 | 1.77 | 56.3% | 55.2% |
| Stoke City +0.75 | 1.56 | 56.3% | 55.2% |
| Stoke City +1.00 | 1.36 | 73.9% | 80.1% |
| Stoke City +1.25 | 1.30 | 73.9% | 80.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.50 @ 1.32
- **Cagey tier:** yes: Asian Handicap Away +1.25 @ 1.30 (safe, fair price)
- **Master shortlist:** yes: rank 10 (safe), Asian Handicap Away +1.25 @ 1.30

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.36 | 73.9% | 80.1% | -6.1 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Away +1.25 | 1.30 | 73.9% | 80.1% | -6.1 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.54 | 76.0% | 74.0% | +2.0 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.40 | 74.6% | 74.0% | +0.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.32 | 74.6% | 74.0% | +0.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.75 | 1.21 | 74.6% | 74.0% | +0.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.63 | 57.4% | 55.2% | +2.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.06 | 56.3% | 55.2% | +1.1 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.77 | 56.3% | 55.2% | +1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.56 | 56.3% | 55.2% | +1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.85 | 55.2% | 44.8% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.16 | 55.2% | 44.8% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.55 | 55.2% | 44.8% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.31 | 55.2% | 44.8% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.14 | 34.3% | 26.0% | +8.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.62 | 34.3% | 26.0% | +8.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.83 | 34.3% | 26.0% | +8.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.77 | 35.1% | 19.9% | +15.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 10, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Stoke City +1.25 at 1.30 (Pinnacle): cagey no-loss **80.1%**, research no-loss 73.9%, cagey expected value +0.2%.


---

## 2027-01-01 — Wrexham vs Bolton Wanderers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Wrexham -1.25 | 4.05 | 38.7% | 19.6% |
| Wrexham -1.00 | 3.57 | 56.7% | 42.4% |
| Wrexham -0.75 | 2.71 | 56.7% | 42.4% |
| Wrexham -0.50 | 2.27 | 56.7% | 42.4% |
| Wrexham -0.25 | 1.95 | 56.7% | 42.4% |
| Wrexham +0.00 | 1.61 | 74.9% | 72.4% |
| Wrexham +0.25 | 1.44 | 73.4% | 72.4% |
| Wrexham +0.50 | 1.34 | 73.4% | 72.4% |
| Wrexham +0.75 | 1.23 | 73.4% | 72.4% |
| Bolton Wanderers -0.75 | 4.45 | 35.7% | 27.6% |
| Bolton Wanderers -0.50 | 3.42 | 35.7% | 27.6% |
| Bolton Wanderers -0.25 | 2.95 | 35.7% | 27.6% |
| Bolton Wanderers +0.00 | 2.46 | 55.8% | 57.6% |
| Bolton Wanderers +0.25 | 1.95 | 54.8% | 57.6% |
| Bolton Wanderers +0.50 | 1.70 | 54.8% | 57.6% |
| Bolton Wanderers +0.75 | 1.51 | 54.8% | 57.6% |
| Bolton Wanderers +1.00 | 1.32 | 71.0% | 80.4% |
| Bolton Wanderers +1.25 | 1.27 | 71.0% | 80.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.25 @ 1.44
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.32 (safe, fair price)
- **Master shortlist:** yes: rank 9 (safe), Asian Handicap Away +1.00 @ 1.32

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.32 | 71.0% | 80.4% | -9.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.27 | 71.0% | 80.4% | -9.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.61 | 74.9% | 72.4% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.44 | 73.4% | 72.4% | +1.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.34 | 73.4% | 72.4% | +1.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.23 | 73.4% | 72.4% | +1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.46 | 55.8% | 57.6% | -1.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.95 | 54.8% | 57.6% | -2.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.70 | 54.8% | 57.6% | -2.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.51 | 54.8% | 57.6% | -2.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.95 | 56.7% | 42.4% | +14.3 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.27 | 56.7% | 42.4% | +14.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.71 | 56.7% | 42.4% | +14.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.57 | 56.7% | 42.4% | +14.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.95 | 35.7% | 27.6% | +8.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.42 | 35.7% | 27.6% | +8.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.45 | 35.7% | 27.6% | +8.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.05 | 38.7% | 19.6% | +19.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 9, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
