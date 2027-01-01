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
| Birmingham City -1.75 | 3.59 | 34.0% | 32.3% |
| Birmingham City -1.50 | 2.91 | 34.0% | 32.3% |
| Birmingham City -1.25 | 2.56 | 34.0% | 32.3% |
| Birmingham City -1.00 | 2.20 | 53.0% | 58.3% |
| Birmingham City -0.75 | 1.87 | 53.0% | 58.3% |
| Birmingham City -0.50 | 1.67 | 53.0% | 58.3% |
| Birmingham City -0.25 | 1.47 | 53.0% | 58.3% |
| Birmingham City +0.00 | 1.27 | 72.9% | 82.3% |
| Birmingham City +0.25 | 1.22 | 71.5% | 82.3% |
| Portsmouth -0.25 | 4.61 | 38.1% | 17.7% |
| Portsmouth +0.00 | 4.02 | 59.5% | 41.7% |
| Portsmouth +0.25 | 2.85 | 58.3% | 41.7% |
| Portsmouth +0.50 | 2.32 | 58.3% | 41.7% |
| Portsmouth +0.75 | 2.04 | 58.3% | 41.7% |
| Portsmouth +1.00 | 1.74 | 74.8% | 67.7% |
| Portsmouth +1.25 | 1.56 | 74.8% | 67.7% |
| Portsmouth +1.50 | 1.44 | 74.8% | 67.7% |
| Portsmouth +1.75 | 1.32 | 74.8% | 67.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.50 @ 1.44
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.27 (safe, fair price)
- **Master shortlist:** yes: rank 3 (safe), Asian Handicap Home +0.00 @ 1.27

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.27 | 72.9% | 82.3% | -9.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.22 | 71.5% | 82.3% | -10.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.74 | 74.8% | 67.7% | +7.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.56 | 74.8% | 67.7% | +7.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.44 | 74.8% | 67.7% | +7.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.32 | 74.8% | 67.7% | +7.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.47 | 53.0% | 58.3% | -5.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.67 | 53.0% | 58.3% | -5.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.87 | 53.0% | 58.3% | -5.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.20 | 53.0% | 58.3% | -5.2 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.02 | 59.5% | 41.7% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.85 | 58.3% | 41.7% | +16.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.32 | 58.3% | 41.7% | +16.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.04 | 58.3% | 41.7% | +16.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.59 | 34.0% | 32.3% | +1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.56 | 34.0% | 32.3% | +1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.91 | 34.0% | 32.3% | +1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.61 | 38.1% | 17.7% | +20.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Bristol City +0.00 | 4.35 | 47.2% | 39.0% |
| Bristol City +0.25 | 3.04 | 46.6% | 39.0% |
| Bristol City +0.50 | 2.47 | 46.6% | 39.0% |
| Bristol City +0.75 | 2.15 | 46.6% | 39.0% |
| Bristol City +1.00 | 1.84 | 64.1% | 67.1% |
| Bristol City +1.25 | 1.62 | 64.1% | 67.1% |
| Bristol City +1.50 | 1.49 | 64.1% | 67.1% |
| Bristol City +1.75 | 1.34 | 64.1% | 67.1% |
| Bristol City +2.00 | 1.20 | 78.3% | 84.6% |
| West Ham United -2.00 | 4.95 | 46.7% | 32.9% |
| West Ham United -1.75 | 3.46 | 46.7% | 32.9% |
| West Ham United -1.50 | 2.79 | 46.7% | 32.9% |
| West Ham United -1.25 | 2.44 | 46.7% | 32.9% |
| West Ham United -1.00 | 2.08 | 65.0% | 61.0% |
| West Ham United -0.75 | 1.77 | 65.0% | 61.0% |
| West Ham United -0.50 | 1.60 | 65.0% | 61.0% |
| West Ham United -0.25 | 1.41 | 65.0% | 61.0% |
| West Ham United +0.00 | 1.24 | 82.2% | 83.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.24
- **Cagey tier:** yes: Asian Handicap Home +2.00 @ 1.20 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home +2.00 @ 1.20

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +2.00 | 1.20 | 78.3% | 84.6% | -6.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.24 | 82.2% | 83.4% | -1.2 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.84 | 64.1% | 67.1% | -3.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.62 | 64.1% | 67.1% | -3.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.50 | 1.49 | 64.1% | 67.1% | -3.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.75 | 1.34 | 64.1% | 67.1% | -3.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.41 | 65.0% | 61.0% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.60 | 65.0% | 61.0% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.77 | 65.0% | 61.0% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -1.00 | 2.08 | 65.0% | 61.0% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 4.35 | 47.2% | 39.0% | +8.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.04 | 46.6% | 39.0% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.47 | 46.6% | 39.0% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.15 | 46.6% | 39.0% | +7.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.44 | 46.7% | 32.9% | +13.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.79 | 46.7% | 32.9% | +13.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.46 | 46.7% | 32.9% | +13.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 4.95 | 46.7% | 32.9% | +13.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-01 — Burnley vs Sheffield United

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Burnley -0.75 | 3.94 | 46.7% | 30.3% |
| Burnley -0.50 | 3.12 | 46.7% | 30.3% |
| Burnley -0.25 | 2.69 | 46.7% | 30.3% |
| Burnley +0.00 | 2.24 | 67.5% | 60.3% |
| Burnley +0.25 | 1.84 | 66.1% | 60.3% |
| Burnley +0.50 | 1.62 | 66.1% | 60.3% |
| Burnley +0.75 | 1.45 | 66.1% | 60.3% |
| Burnley +1.00 | 1.29 | 81.0% | 80.7% |
| Burnley +1.25 | 1.24 | 81.0% | 80.7% |
| Sheffield United -1.25 | 4.35 | 26.1% | 19.3% |
| Sheffield United -1.00 | 3.88 | 44.4% | 39.7% |
| Sheffield United -0.75 | 2.91 | 44.4% | 39.7% |
| Sheffield United -0.50 | 2.43 | 44.4% | 39.7% |
| Sheffield United -0.25 | 2.08 | 44.4% | 39.7% |
| Sheffield United +0.00 | 1.72 | 65.4% | 69.7% |
| Sheffield United +0.25 | 1.52 | 64.1% | 69.7% |
| Sheffield United +0.50 | 1.40 | 64.1% | 69.7% |
| Sheffield United +0.75 | 1.28 | 64.1% | 69.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.29
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.29 (safe, below fair price)
- **Master shortlist:** yes: rank 5 (safe), Asian Handicap Home +1.00 @ 1.29

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.29 | 81.0% | 80.7% | +0.3 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.24 | 81.0% | 80.7% | +0.3 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.72 | 65.4% | 69.7% | -4.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.52 | 64.1% | 69.7% | -5.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.40 | 64.1% | 69.7% | -5.6 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.28 | 64.1% | 69.7% | -5.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.24 | 67.5% | 60.3% | +7.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.84 | 66.1% | 60.3% | +5.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.62 | 66.1% | 60.3% | +5.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.45 | 66.1% | 60.3% | +5.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 2.08 | 44.4% | 39.7% | +4.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.43 | 44.4% | 39.7% | +4.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.91 | 44.4% | 39.7% | +4.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.88 | 44.4% | 39.7% | +4.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.69 | 46.7% | 30.3% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.12 | 46.7% | 30.3% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.94 | 46.7% | 30.3% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 4.35 | 26.1% | 19.3% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 5, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Derby County -1.25 | 4.21 | 31.1% | 18.6% |
| Derby County -1.00 | 3.72 | 49.9% | 41.3% |
| Derby County -0.75 | 2.79 | 49.9% | 41.3% |
| Derby County -0.50 | 2.33 | 49.9% | 41.3% |
| Derby County -0.25 | 2.01 | 49.9% | 41.3% |
| Derby County +0.00 | 1.67 | 70.2% | 70.5% |
| Derby County +0.25 | 1.49 | 68.7% | 70.5% |
| Derby County +0.50 | 1.38 | 68.7% | 70.5% |
| Derby County +0.75 | 1.26 | 68.7% | 70.5% |
| Blackburn Rovers -0.75 | 4.12 | 41.3% | 29.5% |
| Blackburn Rovers -0.50 | 3.21 | 41.3% | 29.5% |
| Blackburn Rovers -0.25 | 2.78 | 41.3% | 29.5% |
| Blackburn Rovers +0.00 | 2.33 | 62.5% | 58.7% |
| Blackburn Rovers +0.25 | 1.90 | 61.3% | 58.7% |
| Blackburn Rovers +0.50 | 1.67 | 61.3% | 58.7% |
| Blackburn Rovers +0.75 | 1.49 | 61.3% | 58.7% |
| Blackburn Rovers +1.00 | 1.30 | 77.1% | 81.4% |
| Blackburn Rovers +1.25 | 1.25 | 77.1% | 81.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.30
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.30 (safe, fair price)
- **Master shortlist:** yes: rank 7 (safe), Asian Handicap Away +1.00 @ 1.30

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.30 | 77.1% | 81.4% | -4.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.25 | 77.1% | 81.4% | -4.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.67 | 70.2% | 70.5% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.49 | 68.7% | 70.5% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.38 | 68.7% | 70.5% | -1.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.26 | 68.7% | 70.5% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.33 | 62.5% | 58.7% | +3.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.90 | 61.3% | 58.7% | +2.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.67 | 61.3% | 58.7% | +2.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.49 | 61.3% | 58.7% | +2.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.01 | 49.9% | 41.3% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.33 | 49.9% | 41.3% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.79 | 49.9% | 41.3% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.72 | 49.9% | 41.3% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.78 | 41.3% | 29.5% | +11.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.21 | 41.3% | 29.5% | +11.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.12 | 41.3% | 29.5% | +11.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.21 | 31.1% | 18.6% | +12.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 7, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Middlesbrough -2.50 | 3.27 | 30.9% | 28.4% |
| Middlesbrough -2.25 | 2.95 | 30.9% | 28.4% |
| Middlesbrough -2.00 | 2.64 | 48.2% | 48.8% |
| Middlesbrough -1.75 | 2.22 | 48.2% | 48.8% |
| Middlesbrough -1.50 | 1.97 | 48.2% | 48.8% |
| Middlesbrough -1.25 | 1.74 | 48.2% | 48.8% |
| Middlesbrough -1.00 | 1.52 | 66.5% | 72.8% |
| Middlesbrough -0.75 | 1.41 | 66.5% | 72.8% |
| Middlesbrough -0.50 | 1.34 | 66.5% | 72.8% |
| Preston North End +0.50 | 3.45 | 45.0% | 27.2% |
| Preston North End +0.75 | 3.06 | 45.0% | 27.2% |
| Preston North End +1.00 | 2.69 | 62.8% | 51.2% |
| Preston North End +1.25 | 2.20 | 62.8% | 51.2% |
| Preston North End +1.50 | 1.93 | 62.8% | 51.2% |
| Preston North End +1.75 | 1.73 | 62.8% | 51.2% |
| Preston North End +2.00 | 1.53 | 77.3% | 71.6% |
| Preston North End +2.25 | 1.43 | 77.3% | 71.6% |
| Preston North End +2.50 | 1.37 | 77.3% | 71.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.25 @ 1.43
- **Cagey tier:** yes: Asian Handicap Away +2.25 @ 1.43 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -0.75 | 1.41 | 66.5% | 72.8% | -6.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.52 | 66.5% | 72.8% | -6.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.34 | 66.5% | 72.8% | -6.3 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.53 | 77.3% | 71.6% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.43 | 77.3% | 71.6% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.37 | 77.3% | 71.6% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.00 | 2.69 | 62.8% | 51.2% | +11.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.20 | 62.8% | 51.2% | +11.6 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.93 | 62.8% | 51.2% | +11.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.73 | 62.8% | 51.2% | +11.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.74 | 48.2% | 48.8% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.97 | 48.2% | 48.8% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.75 | 2.22 | 48.2% | 48.8% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.64 | 48.2% | 48.8% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 2.95 | 30.9% | 28.4% | +2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.27 | 30.9% | 28.4% | +2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.45 | 45.0% | 27.2% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 3.06 | 45.0% | 27.2% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Norwich City -2.00 | 4.53 | 42.4% | 34.2% |
| Norwich City -1.75 | 3.29 | 42.4% | 34.2% |
| Norwich City -1.50 | 2.70 | 42.4% | 34.2% |
| Norwich City -1.25 | 2.37 | 42.4% | 34.2% |
| Norwich City -1.00 | 2.05 | 61.3% | 61.0% |
| Norwich City -0.75 | 1.76 | 61.3% | 61.0% |
| Norwich City -0.50 | 1.60 | 61.3% | 61.0% |
| Norwich City -0.25 | 1.41 | 61.3% | 61.0% |
| Norwich City +0.00 | 1.24 | 79.6% | 83.5% |
| Lincoln City +0.00 | 4.37 | 51.2% | 39.0% |
| Lincoln City +0.25 | 3.05 | 50.3% | 39.0% |
| Lincoln City +0.50 | 2.47 | 50.3% | 39.0% |
| Lincoln City +0.75 | 2.17 | 50.3% | 39.0% |
| Lincoln City +1.00 | 1.87 | 67.8% | 65.8% |
| Lincoln City +1.25 | 1.65 | 67.8% | 65.8% |
| Lincoln City +1.50 | 1.51 | 67.8% | 65.8% |
| Lincoln City +1.75 | 1.36 | 67.8% | 65.8% |
| Lincoln City +2.00 | 1.23 | 81.4% | 83.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.23
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Home +0.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.24 | 79.6% | 83.5% | -3.9 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.23 | 81.4% | 83.4% | -1.9 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.00 | 1.87 | 67.8% | 65.8% | +2.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.65 | 67.8% | 65.8% | +2.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.51 | 67.8% | 65.8% | +2.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.75 | 1.36 | 67.8% | 65.8% | +2.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.75 | 1.76 | 61.3% | 61.0% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.05 | 61.3% | 61.0% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.41 | 61.3% | 61.0% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.60 | 61.3% | 61.0% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 4.37 | 51.2% | 39.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.05 | 50.3% | 39.0% | +11.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.47 | 50.3% | 39.0% | +11.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.17 | 50.3% | 39.0% | +11.4 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.37 | 42.4% | 34.2% | +8.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.70 | 42.4% | 34.2% | +8.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.29 | 42.4% | 34.2% | +8.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 4.53 | 42.4% | 34.2% | +8.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Southampton -1.75 | 3.55 | 42.4% | 34.3% |
| Southampton -1.50 | 2.93 | 42.4% | 34.3% |
| Southampton -1.25 | 2.66 | 42.4% | 34.3% |
| Southampton -1.00 | 2.37 | 58.9% | 53.0% |
| Southampton -0.75 | 2.05 | 58.9% | 53.0% |
| Southampton -0.50 | 1.83 | 58.9% | 53.0% |
| Southampton -0.25 | 1.63 | 58.9% | 53.0% |
| Southampton +0.00 | 1.43 | 75.0% | 75.2% |
| Southampton +0.25 | 1.35 | 73.5% | 75.2% |
| Cardiff City -0.25 | 3.39 | 35.6% | 24.8% |
| Cardiff City +0.00 | 2.98 | 53.6% | 47.0% |
| Cardiff City +0.25 | 2.39 | 52.7% | 47.0% |
| Cardiff City +0.50 | 2.06 | 52.7% | 47.0% |
| Cardiff City +0.75 | 1.86 | 52.7% | 47.0% |
| Cardiff City +1.00 | 1.65 | 67.8% | 65.7% |
| Cardiff City +1.25 | 1.53 | 67.8% | 65.7% |
| Cardiff City +1.50 | 1.44 | 67.8% | 65.7% |
| Cardiff City +1.75 | 1.33 | 67.8% | 65.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.43
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.43 (safe, below fair price)
- **Master shortlist:** yes: rank 12 (safe), Asian Handicap Home +0.00 @ 1.43

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.43 | 75.0% | 75.2% | -0.2 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.35 | 73.5% | 75.2% | -1.7 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.65 | 67.8% | 65.7% | +2.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.53 | 67.8% | 65.7% | +2.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.44 | 67.8% | 65.7% | +2.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.33 | 67.8% | 65.7% | +2.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.05 | 58.9% | 53.0% | +5.9 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.37 | 58.9% | 53.0% | +5.9 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.63 | 58.9% | 53.0% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.83 | 58.9% | 53.0% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 2.98 | 53.6% | 47.0% | +6.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.39 | 52.7% | 47.0% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.06 | 52.7% | 47.0% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.86 | 52.7% | 47.0% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.66 | 42.4% | 34.3% | +8.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.93 | 42.4% | 34.3% | +8.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.55 | 42.4% | 34.3% | +8.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.39 | 35.6% | 24.8% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 12, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Southampton -1.75 at 3.55 (Pinnacle): cagey no-loss **34.3%**, research no-loss 42.4%, cagey expected value +2.8%.


---

## 2027-01-01 — Swansea City vs Charlton Athletic

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Swansea City -1.75 | 3.49 | 39.8% | 32.2% |
| Swansea City -1.50 | 2.85 | 39.8% | 32.2% |
| Swansea City -1.25 | 2.53 | 39.8% | 32.2% |
| Swansea City -1.00 | 2.20 | 58.9% | 57.6% |
| Swansea City -0.75 | 1.89 | 58.9% | 57.6% |
| Swansea City -0.50 | 1.69 | 58.9% | 57.6% |
| Swansea City -0.25 | 1.49 | 58.9% | 57.6% |
| Swansea City +0.00 | 1.28 | 77.9% | 81.8% |
| Swansea City +0.25 | 1.23 | 76.4% | 81.8% |
| Charlton Athletic -0.25 | 4.49 | 32.0% | 18.2% |
| Charlton Athletic +0.00 | 3.90 | 53.6% | 42.4% |
| Charlton Athletic +0.25 | 2.79 | 52.7% | 42.4% |
| Charlton Athletic +0.50 | 2.28 | 52.7% | 42.4% |
| Charlton Athletic +0.75 | 2.02 | 52.7% | 42.4% |
| Charlton Athletic +1.00 | 1.74 | 70.1% | 67.8% |
| Charlton Athletic +1.25 | 1.57 | 70.1% | 67.8% |
| Charlton Athletic +1.50 | 1.46 | 70.1% | 67.8% |
| Charlton Athletic +1.75 | 1.33 | 70.1% | 67.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.28
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.28 (safe, fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Home +0.00 @ 1.28

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.28 | 77.9% | 81.8% | -3.9 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.23 | 76.4% | 81.8% | -5.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.74 | 70.1% | 67.8% | +2.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.57 | 70.1% | 67.8% | +2.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.46 | 70.1% | 67.8% | +2.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.75 | 1.33 | 70.1% | 67.8% | +2.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 1.49 | 58.9% | 57.6% | +1.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.69 | 58.9% | 57.6% | +1.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.89 | 58.9% | 57.6% | +1.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.20 | 58.9% | 57.6% | +1.3 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.90 | 53.6% | 42.4% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.79 | 52.7% | 42.4% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.28 | 52.7% | 42.4% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.02 | 52.7% | 42.4% | +10.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.49 | 39.8% | 32.2% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.53 | 39.8% | 32.2% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.85 | 39.8% | 32.2% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.49 | 32.0% | 18.2% | +13.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Watford -0.75 | 4.04 | 50.0% | 29.8% |
| Watford -0.50 | 3.19 | 50.0% | 29.8% |
| Watford -0.25 | 2.79 | 50.0% | 29.8% |
| Watford +0.00 | 2.38 | 70.3% | 56.8% |
| Watford +0.25 | 1.96 | 68.9% | 56.8% |
| Watford +0.50 | 1.72 | 68.9% | 56.8% |
| Watford +0.75 | 1.54 | 68.9% | 56.8% |
| Watford +1.00 | 1.36 | 82.9% | 78.7% |
| Watford +1.25 | 1.30 | 82.9% | 78.7% |
| Queens Park Rangers -1.25 | 3.77 | 23.6% | 21.3% |
| Queens Park Rangers -1.00 | 3.34 | 41.2% | 43.2% |
| Queens Park Rangers -0.75 | 2.62 | 41.2% | 43.2% |
| Queens Park Rangers -0.50 | 2.23 | 41.2% | 43.2% |
| Queens Park Rangers -0.25 | 1.94 | 41.2% | 43.2% |
| Queens Park Rangers +0.00 | 1.64 | 62.3% | 70.2% |
| Queens Park Rangers +0.25 | 1.49 | 61.1% | 70.2% |
| Queens Park Rangers +0.50 | 1.38 | 61.1% | 70.2% |
| Queens Park Rangers +0.75 | 1.27 | 61.1% | 70.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.36
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.36 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.36 | 82.9% | 78.7% | +4.3 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.25 | 1.30 | 82.9% | 78.7% | +4.3 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 1.64 | 62.3% | 70.2% | -7.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.49 | 61.1% | 70.2% | -9.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.38 | 61.1% | 70.2% | -9.1 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.27 | 61.1% | 70.2% | -9.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.72 | 68.9% | 56.8% | +12.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.54 | 68.9% | 56.8% | +12.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 2.38 | 70.3% | 56.8% | +13.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.96 | 68.9% | 56.8% | +12.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.94 | 41.2% | 43.2% | -2.1 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 2.23 | 41.2% | 43.2% | -2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.62 | 41.2% | 43.2% | -2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.34 | 41.2% | 43.2% | -2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 4.04 | 50.0% | 29.8% | +20.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.79 | 50.0% | 29.8% | +20.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.19 | 50.0% | 29.8% | +20.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.77 | 23.6% | 21.3% | +2.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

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
| West Bromwich Albion -1.25 | 3.90 | 35.1% | 19.3% |
| West Bromwich Albion -1.00 | 3.43 | 55.2% | 43.6% |
| West Bromwich Albion -0.75 | 2.62 | 55.2% | 43.6% |
| West Bromwich Albion -0.50 | 2.21 | 55.2% | 43.6% |
| West Bromwich Albion -0.25 | 1.90 | 55.2% | 43.6% |
| West Bromwich Albion +0.00 | 1.58 | 76.0% | 72.9% |
| West Bromwich Albion +0.25 | 1.43 | 74.6% | 72.9% |
| West Bromwich Albion +0.50 | 1.33 | 74.6% | 72.9% |
| West Bromwich Albion +0.75 | 1.22 | 74.6% | 72.9% |
| Stoke City -0.75 | 4.63 | 34.3% | 27.1% |
| Stoke City -0.50 | 3.49 | 34.3% | 27.1% |
| Stoke City -0.25 | 3.02 | 34.3% | 27.1% |
| Stoke City +0.00 | 2.53 | 57.4% | 56.4% |
| Stoke City +0.25 | 2.00 | 56.3% | 56.4% |
| Stoke City +0.50 | 1.73 | 56.3% | 56.4% |
| Stoke City +0.75 | 1.54 | 56.3% | 56.4% |
| Stoke City +1.00 | 1.34 | 73.9% | 80.7% |
| Stoke City +1.25 | 1.28 | 73.9% | 80.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.50 @ 1.33
- **Cagey tier:** yes: Asian Handicap Away +1.25 @ 1.28 (safe, fair price)
- **Master shortlist:** yes: rank 9 (safe), Asian Handicap Away +1.25 @ 1.28

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.34 | 73.9% | 80.7% | -6.8 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Away +1.25 | 1.28 | 73.9% | 80.7% | -6.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.58 | 76.0% | 72.9% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.43 | 74.6% | 72.9% | +1.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.33 | 74.6% | 72.9% | +1.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.22 | 74.6% | 72.9% | +1.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 2.53 | 57.4% | 56.4% | +1.0 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.00 | 56.3% | 56.4% | -0.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.73 | 56.3% | 56.4% | -0.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.54 | 56.3% | 56.4% | -0.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.90 | 55.2% | 43.6% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.21 | 55.2% | 43.6% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.62 | 55.2% | 43.6% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.43 | 55.2% | 43.6% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.02 | 34.3% | 27.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.49 | 34.3% | 27.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.63 | 34.3% | 27.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.90 | 35.1% | 19.3% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 9, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Stoke City +1.25 at 1.28 (Pinnacle): cagey no-loss **80.7%**, research no-loss 73.9%, cagey expected value +0.2%.


---

## 2027-01-01 — Wrexham vs Bolton Wanderers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Wrexham -1.25 | 3.89 | 38.7% | 20.3% |
| Wrexham -1.00 | 3.42 | 56.7% | 44.0% |
| Wrexham -0.75 | 2.61 | 56.7% | 44.0% |
| Wrexham -0.50 | 2.20 | 56.7% | 44.0% |
| Wrexham -0.25 | 1.89 | 56.7% | 44.0% |
| Wrexham +0.00 | 1.56 | 74.9% | 73.7% |
| Wrexham +0.25 | 1.41 | 73.4% | 73.7% |
| Wrexham +0.50 | 1.32 | 73.4% | 73.7% |
| Wrexham +0.75 | 1.22 | 73.4% | 73.7% |
| Bolton Wanderers -0.75 | 4.68 | 35.7% | 26.3% |
| Bolton Wanderers -0.50 | 3.57 | 35.7% | 26.3% |
| Bolton Wanderers -0.25 | 3.08 | 35.7% | 26.3% |
| Bolton Wanderers +0.00 | 2.57 | 55.8% | 56.0% |
| Bolton Wanderers +0.25 | 2.02 | 54.8% | 56.0% |
| Bolton Wanderers +0.50 | 1.74 | 54.8% | 56.0% |
| Bolton Wanderers +0.75 | 1.54 | 54.8% | 56.0% |
| Bolton Wanderers +1.00 | 1.34 | 71.0% | 79.7% |
| Bolton Wanderers +1.25 | 1.28 | 71.0% | 79.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.25 @ 1.41
- **Cagey tier:** yes: Asian Handicap Away +1.25 @ 1.28 (safe, fair price)
- **Master shortlist:** yes: rank 11 (safe), Asian Handicap Away +1.25 @ 1.28

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.34 | 71.0% | 79.7% | -8.7 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Away +1.25 | 1.28 | 71.0% | 79.7% | -8.7 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.56 | 74.9% | 73.7% | +1.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.41 | 73.4% | 73.7% | -0.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.32 | 73.4% | 73.7% | -0.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.22 | 73.4% | 73.7% | -0.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.57 | 55.8% | 56.0% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.02 | 54.8% | 56.0% | -1.2 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.74 | 54.8% | 56.0% | -1.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.54 | 54.8% | 56.0% | -1.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.89 | 56.7% | 44.0% | +12.8 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.20 | 56.7% | 44.0% | +12.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.61 | 56.7% | 44.0% | +12.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.42 | 56.7% | 44.0% | +12.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.08 | 35.7% | 26.3% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.57 | 35.7% | 26.3% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.68 | 35.7% | 26.3% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.89 | 38.7% | 20.3% | +18.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 11, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
