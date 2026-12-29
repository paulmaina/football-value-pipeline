# Championship — football model report

Fixtures in this report: **12**.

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

## 2026-12-29 — Birmingham City vs Cardiff City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Birmingham City -1.50 | 3.10 | 36.1% | 32.1% |
| Birmingham City -1.25 | 2.78 | 36.1% | 32.1% |
| Birmingham City -1.00 | 2.47 | 53.4% | 51.9% |
| Birmingham City -0.75 | 2.09 | 53.4% | 51.9% |
| Birmingham City -0.50 | 1.87 | 53.4% | 51.9% |
| Birmingham City -0.25 | 1.66 | 53.4% | 51.9% |
| Birmingham City +0.00 | 1.45 | 71.2% | 74.6% |
| Birmingham City +0.25 | 1.36 | 69.8% | 74.6% |
| Birmingham City +0.50 | 1.30 | 69.8% | 74.6% |
| Cardiff City -0.50 | 3.68 | 40.1% | 25.4% |
| Cardiff City -0.25 | 3.28 | 40.1% | 25.4% |
| Cardiff City +0.00 | 2.90 | 59.1% | 48.1% |
| Cardiff City +0.25 | 2.33 | 58.0% | 48.1% |
| Cardiff City +0.50 | 2.02 | 58.0% | 48.1% |
| Cardiff City +0.75 | 1.80 | 58.0% | 48.1% |
| Cardiff City +1.00 | 1.58 | 73.1% | 67.9% |
| Cardiff City +1.25 | 1.47 | 73.1% | 67.9% |
| Cardiff City +1.50 | 1.39 | 73.1% | 67.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.25 @ 1.47
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.45 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.45 | 71.2% | 74.6% | -3.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| **best** Asian Handicap Home +0.25 | 1.36 | 69.8% | 74.6% | -4.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.30 | 69.8% | 74.6% | -4.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.58 | 73.1% | 67.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.47 | 73.1% | 67.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.39 | 73.1% | 67.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.66 | 53.4% | 51.9% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.87 | 53.4% | 51.9% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.09 | 53.4% | 51.9% | +1.5 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.47 | 53.4% | 51.9% | +1.5 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 2.90 | 59.1% | 48.1% | +11.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.33 | 58.0% | 48.1% | +9.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.02 | 58.0% | 48.1% | +9.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.80 | 58.0% | 48.1% | +9.9 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.78 | 36.1% | 32.1% | +4.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.10 | 36.1% | 32.1% | +4.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.28 | 40.1% | 25.4% | +14.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.68 | 40.1% | 25.4% | +14.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Bristol City vs Stoke City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Bristol City -0.75 | 3.94 | 41.5% | 30.5% |
| Bristol City -0.50 | 3.09 | 41.5% | 30.5% |
| Bristol City -0.25 | 2.69 | 41.5% | 30.5% |
| Bristol City +0.00 | 2.26 | 63.8% | 58.9% |
| Bristol City +0.25 | 1.87 | 62.6% | 58.9% |
| Bristol City +0.50 | 1.65 | 62.6% | 58.9% |
| Bristol City +0.75 | 1.47 | 62.6% | 58.9% |
| Bristol City +1.00 | 1.29 | 78.8% | 82.0% |
| Bristol City +1.25 | 1.24 | 78.8% | 82.0% |
| Stoke City -1.25 | 4.31 | 29.0% | 18.0% |
| Stoke City -1.00 | 3.80 | 48.4% | 41.1% |
| Stoke City -0.75 | 2.82 | 48.4% | 41.1% |
| Stoke City -0.50 | 2.34 | 48.4% | 41.1% |
| Stoke City -0.25 | 2.02 | 48.4% | 41.1% |
| Stoke City +0.00 | 1.69 | 70.0% | 69.5% |
| Stoke City +0.25 | 1.51 | 68.6% | 69.5% |
| Stoke City +0.50 | 1.39 | 68.6% | 69.5% |
| Stoke City +0.75 | 1.27 | 68.6% | 69.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.29
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.29 (safe, fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Home +1.00 @ 1.29

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.29 | 78.8% | 82.0% | -3.3 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.24 | 78.8% | 82.0% | -3.3 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.69 | 70.0% | 69.5% | +0.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.51 | 68.6% | 69.5% | -0.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.39 | 68.6% | 69.5% | -0.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.27 | 68.6% | 69.5% | -0.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.26 | 63.8% | 58.9% | +5.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.87 | 62.6% | 58.9% | +3.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.65 | 62.6% | 58.9% | +3.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.47 | 62.6% | 58.9% | +3.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.02 | 48.4% | 41.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.34 | 48.4% | 41.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.82 | 48.4% | 41.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.80 | 48.4% | 41.1% | +7.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.69 | 41.5% | 30.5% | +11.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.09 | 41.5% | 30.5% | +11.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.94 | 41.5% | 30.5% | +11.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 4.31 | 29.0% | 18.0% | +11.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 4, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Burnley vs Lincoln City

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Burnley -1.25 | 4.02 | 41.5% | 20.0% |
| Burnley -1.00 | 3.56 | 60.3% | 42.1% |
| Burnley -0.75 | 2.71 | 60.3% | 42.1% |
| Burnley -0.50 | 2.28 | 60.3% | 42.1% |
| Burnley -0.25 | 1.96 | 60.3% | 42.1% |
| Burnley +0.00 | 1.63 | 78.7% | 71.4% |
| Burnley +0.25 | 1.46 | 77.2% | 71.4% |
| Burnley +0.50 | 1.36 | 77.2% | 71.4% |
| Burnley +0.75 | 1.25 | 77.2% | 71.4% |
| Lincoln City -0.75 | 4.21 | 31.0% | 28.6% |
| Lincoln City -0.50 | 3.29 | 31.0% | 28.6% |
| Lincoln City -0.25 | 2.85 | 31.0% | 28.6% |
| Lincoln City +0.00 | 2.38 | 52.2% | 57.9% |
| Lincoln City +0.25 | 1.93 | 51.3% | 57.9% |
| Lincoln City +0.50 | 1.68 | 51.3% | 57.9% |
| Lincoln City +0.75 | 1.50 | 51.3% | 57.9% |
| Lincoln City +1.00 | 1.32 | 68.6% | 80.0% |
| Lincoln City +1.25 | 1.26 | 68.6% | 80.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.25 @ 1.46
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.32 (safe, fair price)
- **Master shortlist:** yes: rank 12 (safe), Asian Handicap Away +1.00 @ 1.32

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.32 | 68.6% | 80.0% | -11.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.26 | 68.6% | 80.0% | -11.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.63 | 78.7% | 71.4% | +7.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.25 | 1.46 | 77.2% | 71.4% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.36 | 77.2% | 71.4% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.25 | 77.2% | 71.4% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 2.38 | 52.2% | 57.9% | -5.8 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.93 | 51.3% | 57.9% | -6.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.68 | 51.3% | 57.9% | -6.6 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.50 | 51.3% | 57.9% | -6.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.96 | 60.3% | 42.1% | +18.2 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.28 | 60.3% | 42.1% | +18.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.71 | 60.3% | 42.1% | +18.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.56 | 60.3% | 42.1% | +18.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.85 | 31.0% | 28.6% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.29 | 31.0% | 28.6% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.21 | 31.0% | 28.6% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.02 | 41.5% | 20.0% | +21.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 12, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Derby County vs Sheffield United

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Derby County -0.75 | 4.41 | 40.9% | 27.6% |
| Derby County -0.50 | 3.40 | 40.9% | 27.6% |
| Derby County -0.25 | 2.94 | 40.9% | 27.6% |
| Derby County +0.00 | 2.45 | 62.8% | 57.2% |
| Derby County +0.25 | 1.95 | 61.6% | 57.2% |
| Derby County +0.50 | 1.69 | 61.6% | 57.2% |
| Derby County +0.75 | 1.51 | 61.6% | 57.2% |
| Derby County +1.00 | 1.32 | 77.8% | 80.3% |
| Derby County +1.25 | 1.26 | 77.8% | 80.3% |
| Sheffield United -1.25 | 4.02 | 30.2% | 19.7% |
| Sheffield United -1.00 | 3.54 | 49.5% | 42.8% |
| Sheffield United -0.75 | 2.68 | 49.5% | 42.8% |
| Sheffield United -0.50 | 2.25 | 49.5% | 42.8% |
| Sheffield United -0.25 | 1.93 | 49.5% | 42.8% |
| Sheffield United +0.00 | 1.60 | 70.6% | 72.4% |
| Sheffield United +0.25 | 1.44 | 69.1% | 72.4% |
| Sheffield United +0.50 | 1.34 | 69.1% | 72.4% |
| Sheffield United +0.75 | 1.23 | 69.1% | 72.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.32
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.32 (safe, fair price)
- **Master shortlist:** yes: rank 9 (safe), Asian Handicap Home +1.00 @ 1.32

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.32 | 77.8% | 80.3% | -2.5 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.26 | 77.8% | 80.3% | -2.5 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.60 | 70.6% | 72.4% | -1.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.44 | 69.1% | 72.4% | -3.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.34 | 69.1% | 72.4% | -3.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.23 | 69.1% | 72.4% | -3.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.45 | 62.8% | 57.2% | +5.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.95 | 61.6% | 57.2% | +4.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.69 | 61.6% | 57.2% | +4.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.51 | 61.6% | 57.2% | +4.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.93 | 49.5% | 42.8% | +6.7 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.25 | 49.5% | 42.8% | +6.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.68 | 49.5% | 42.8% | +6.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.54 | 49.5% | 42.8% | +6.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.94 | 40.9% | 27.6% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.40 | 40.9% | 27.6% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 4.41 | 40.9% | 27.6% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 4.02 | 30.2% | 19.7% | +10.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 9, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Middlesbrough vs Bolton Wanderers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Middlesbrough -2.50 | 3.51 | 29.8% | 27.3% |
| Middlesbrough -2.25 | 3.16 | 29.8% | 27.3% |
| Middlesbrough -2.00 | 2.83 | 46.2% | 46.9% |
| Middlesbrough -1.75 | 2.33 | 46.2% | 46.9% |
| Middlesbrough -1.50 | 2.05 | 46.2% | 46.9% |
| Middlesbrough -1.25 | 1.81 | 46.2% | 46.9% |
| Middlesbrough -1.00 | 1.57 | 63.6% | 70.9% |
| Middlesbrough -0.75 | 1.45 | 63.6% | 70.9% |
| Middlesbrough -0.50 | 1.37 | 63.6% | 70.9% |
| Bolton Wanderers +0.50 | 3.21 | 47.9% | 29.1% |
| Bolton Wanderers +0.75 | 2.85 | 47.9% | 29.1% |
| Bolton Wanderers +1.00 | 2.50 | 64.5% | 53.1% |
| Bolton Wanderers +1.25 | 2.09 | 64.5% | 53.1% |
| Bolton Wanderers +1.50 | 1.85 | 64.5% | 53.1% |
| Bolton Wanderers +1.75 | 1.65 | 64.5% | 53.1% |
| Bolton Wanderers +2.00 | 1.47 | 78.1% | 72.7% |
| Bolton Wanderers +2.25 | 1.38 | 78.1% | 72.7% |
| Bolton Wanderers +2.50 | 1.32 | 78.1% | 72.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.47
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.47 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.00 | 1.47 | 78.1% | 72.7% | +5.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| **best** Asian Handicap Away +2.25 | 1.38 | 78.1% | 72.7% | +5.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.32 | 78.1% | 72.7% | +5.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 1.45 | 63.6% | 70.9% | -7.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.57 | 63.6% | 70.9% | -7.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.37 | 63.6% | 70.9% | -7.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.50 | 64.5% | 53.1% | +11.5 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.09 | 64.5% | 53.1% | +11.5 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.85 | 64.5% | 53.1% | +11.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.65 | 64.5% | 53.1% | +11.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.81 | 46.2% | 46.9% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 2.05 | 46.2% | 46.9% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.33 | 46.2% | 46.9% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.83 | 46.2% | 46.9% | -0.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.21 | 47.9% | 29.1% | +18.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.85 | 47.9% | 29.1% | +18.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.16 | 29.8% | 27.3% | +2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.51 | 29.8% | 27.3% | +2.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Millwall vs Portsmouth

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Millwall -1.50 | 3.84 | 31.0% | 23.0% |
| Millwall -1.25 | 3.40 | 31.0% | 23.0% |
| Millwall -1.00 | 2.96 | 52.0% | 48.6% |
| Millwall -0.75 | 2.32 | 52.0% | 48.6% |
| Millwall -0.50 | 2.00 | 52.0% | 48.6% |
| Millwall -0.25 | 1.71 | 52.0% | 48.6% |
| Millwall +0.00 | 1.44 | 74.8% | 76.6% |
| Millwall +0.25 | 1.33 | 73.3% | 76.6% |
| Millwall +0.50 | 1.27 | 73.3% | 76.6% |
| Portsmouth -0.50 | 3.97 | 35.8% | 23.4% |
| Portsmouth -0.25 | 3.45 | 35.8% | 23.4% |
| Portsmouth +0.00 | 2.93 | 60.4% | 51.4% |
| Portsmouth +0.25 | 2.22 | 59.3% | 51.4% |
| Portsmouth +0.50 | 1.89 | 59.3% | 51.4% |
| Portsmouth +0.75 | 1.66 | 59.3% | 51.4% |
| Portsmouth +1.00 | 1.43 | 77.2% | 77.0% |
| Portsmouth +1.25 | 1.34 | 77.2% | 77.0% |
| Portsmouth +1.50 | 1.28 | 77.2% | 77.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.43
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.43 (safe, fair price)
- **Master shortlist:** yes: rank 14 (safe), Asian Handicap Away +1.00 @ 1.43

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.43 | 77.2% | 77.0% | +0.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.34 | 77.2% | 77.0% | +0.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.28 | 77.2% | 77.0% | +0.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.44 | 74.8% | 76.6% | -1.8 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.33 | 73.3% | 76.6% | -3.2 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.27 | 73.3% | 76.6% | -3.2 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.93 | 60.4% | 51.4% | +9.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.22 | 59.3% | 51.4% | +7.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.89 | 59.3% | 51.4% | +7.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.66 | 59.3% | 51.4% | +7.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.71 | 52.0% | 48.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.00 | 52.0% | 48.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.32 | 52.0% | 48.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.96 | 52.0% | 48.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.45 | 35.8% | 23.4% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.97 | 35.8% | 23.4% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.40 | 31.0% | 23.0% | +8.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.84 | 31.0% | 23.0% | +8.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 14, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Norwich City vs Charlton Athletic

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Norwich City -2.00 | 3.99 | 42.0% | 37.1% |
| Norwich City -1.75 | 3.02 | 42.0% | 37.1% |
| Norwich City -1.50 | 2.53 | 42.0% | 37.1% |
| Norwich City -1.25 | 2.23 | 42.0% | 37.1% |
| Norwich City -1.00 | 1.94 | 61.8% | 62.3% |
| Norwich City -0.75 | 1.70 | 61.8% | 62.3% |
| Norwich City -0.50 | 1.56 | 61.8% | 62.3% |
| Norwich City -0.25 | 1.39 | 61.8% | 62.3% |
| Norwich City +0.00 | 1.23 | 81.0% | 83.5% |
| Charlton Athletic +0.00 | 4.39 | 50.6% | 37.7% |
| Charlton Athletic +0.25 | 3.11 | 49.8% | 37.7% |
| Charlton Athletic +0.50 | 2.54 | 49.8% | 37.7% |
| Charlton Athletic +0.75 | 2.24 | 49.8% | 37.7% |
| Charlton Athletic +1.00 | 1.94 | 68.2% | 62.9% |
| Charlton Athletic +1.25 | 1.70 | 68.2% | 62.9% |
| Charlton Athletic +1.50 | 1.56 | 68.2% | 62.9% |
| Charlton Athletic +1.75 | 1.41 | 68.2% | 62.9% |
| Charlton Athletic +2.00 | 1.27 | 82.1% | 80.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.27
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.23 (safe, fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Home +0.00 @ 1.23

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.23 | 81.0% | 83.5% | -2.4 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.27 | 82.1% | 80.7% | +1.4 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +1.00 | 1.94 | 68.2% | 62.9% | +5.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.70 | 68.2% | 62.9% | +5.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.56 | 68.2% | 62.9% | +5.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.41 | 68.2% | 62.9% | +5.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.39 | 61.8% | 62.3% | -0.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.56 | 61.8% | 62.3% | -0.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.70 | 61.8% | 62.3% | -0.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.94 | 61.8% | 62.3% | -0.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 4.39 | 50.6% | 37.7% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.11 | 49.8% | 37.7% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.54 | 49.8% | 37.7% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.24 | 49.8% | 37.7% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.23 | 42.0% | 37.1% | +4.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.53 | 42.0% | 37.1% | +4.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.02 | 42.0% | 37.1% | +4.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.99 | 42.0% | 37.1% | +4.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Southampton vs West Ham United

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Southampton -1.00 | 4.08 | 47.5% | 37.3% |
| Southampton -0.75 | 3.06 | 47.5% | 37.3% |
| Southampton -0.50 | 2.56 | 47.5% | 37.3% |
| Southampton -0.25 | 2.25 | 47.5% | 37.3% |
| Southampton +0.00 | 1.94 | 65.2% | 62.8% |
| Southampton +0.25 | 1.69 | 63.9% | 62.8% |
| Southampton +0.50 | 1.55 | 63.9% | 62.8% |
| Southampton +0.75 | 1.41 | 63.9% | 62.8% |
| Southampton +1.00 | 1.27 | 77.5% | 81.1% |
| West Ham United -1.00 | 3.91 | 46.9% | 37.2% |
| West Ham United -0.75 | 3.03 | 46.9% | 37.2% |
| West Ham United -0.50 | 2.57 | 46.9% | 37.2% |
| West Ham United -0.25 | 2.26 | 46.9% | 37.2% |
| West Ham United +0.00 | 1.94 | 64.7% | 62.7% |
| West Ham United +0.25 | 1.69 | 63.4% | 62.7% |
| West Ham United +0.50 | 1.55 | 63.4% | 62.7% |
| West Ham United +0.75 | 1.40 | 63.4% | 62.7% |
| West Ham United +1.00 | 1.26 | 77.1% | 81.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.27
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.27 (safe, fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Home +1.00 @ 1.27

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.27 | 77.5% | 81.1% | -3.7 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.26 | 77.1% | 81.1% | -4.0 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.94 | 65.2% | 62.8% | +2.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.69 | 63.9% | 62.8% | +1.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.55 | 63.9% | 62.8% | +1.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.41 | 63.9% | 62.8% | +1.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.94 | 64.7% | 62.7% | +2.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.69 | 63.4% | 62.7% | +0.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.55 | 63.4% | 62.7% | +0.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.40 | 63.4% | 62.7% | +0.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.25 | 47.5% | 37.3% | +10.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.56 | 47.5% | 37.3% | +10.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.06 | 47.5% | 37.3% | +10.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.08 | 47.5% | 37.3% | +10.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.26 | 46.9% | 37.2% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.57 | 46.9% | 37.2% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.03 | 46.9% | 37.2% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.91 | 46.9% | 37.2% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Swansea City vs Queens Park Rangers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Swansea City -1.25 | 3.53 | 31.0% | 23.8% |
| Swansea City -1.00 | 3.12 | 50.1% | 45.5% |
| Swansea City -0.75 | 2.47 | 50.1% | 45.5% |
| Swansea City -0.50 | 2.12 | 50.1% | 45.5% |
| Swansea City -0.25 | 1.85 | 50.1% | 45.5% |
| Swansea City +0.00 | 1.56 | 70.7% | 72.1% |
| Swansea City +0.25 | 1.43 | 69.3% | 72.1% |
| Swansea City +0.50 | 1.34 | 69.3% | 72.1% |
| Swansea City +0.75 | 1.24 | 69.3% | 72.1% |
| Queens Park Rangers -0.75 | 4.29 | 40.7% | 27.9% |
| Queens Park Rangers -0.50 | 3.36 | 40.7% | 27.9% |
| Queens Park Rangers -0.25 | 2.96 | 40.7% | 27.9% |
| Queens Park Rangers +0.00 | 2.53 | 62.3% | 54.5% |
| Queens Park Rangers +0.25 | 2.05 | 61.1% | 54.5% |
| Queens Park Rangers +0.50 | 1.78 | 61.1% | 54.5% |
| Queens Park Rangers +0.75 | 1.58 | 61.1% | 54.5% |
| Queens Park Rangers +1.00 | 1.39 | 77.2% | 76.2% |
| Queens Park Rangers +1.25 | 1.32 | 77.2% | 76.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.39
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.39 (safe, below fair price)
- **Master shortlist:** yes: rank 15 (safe), Asian Handicap Away +1.00 @ 1.39

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.39 | 77.2% | 76.2% | +1.0 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.32 | 77.2% | 76.2% | +1.0 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.56 | 70.7% | 72.1% | -1.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.43 | 69.3% | 72.1% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.34 | 69.3% | 72.1% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.24 | 69.3% | 72.1% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.53 | 62.3% | 54.5% | +7.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.05 | 61.1% | 54.5% | +6.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.78 | 61.1% | 54.5% | +6.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.58 | 61.1% | 54.5% | +6.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.85 | 50.1% | 45.5% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.12 | 50.1% | 45.5% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.47 | 50.1% | 45.5% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.12 | 50.1% | 45.5% | +4.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.96 | 40.7% | 27.9% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.36 | 40.7% | 27.9% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.29 | 40.7% | 27.9% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.53 | 31.0% | 23.8% | +7.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 15, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Watford vs Wolverhampton Wanderers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Watford +0.00 | 4.24 | 54.7% | 38.9% |
| Watford +0.25 | 3.01 | 53.7% | 38.9% |
| Watford +0.50 | 2.46 | 53.7% | 38.9% |
| Watford +0.75 | 2.17 | 53.7% | 38.9% |
| Watford +1.00 | 1.89 | 70.6% | 64.4% |
| Watford +1.25 | 1.66 | 70.6% | 64.4% |
| Watford +1.50 | 1.53 | 70.6% | 64.4% |
| Watford +1.75 | 1.38 | 70.6% | 64.4% |
| Watford +2.00 | 1.25 | 83.5% | 82.0% |
| Wolverhampton Wanderers -2.00 | 4.19 | 39.1% | 35.6% |
| Wolverhampton Wanderers -1.75 | 3.14 | 39.1% | 35.6% |
| Wolverhampton Wanderers -1.50 | 2.61 | 39.1% | 35.6% |
| Wolverhampton Wanderers -1.25 | 2.31 | 39.1% | 35.6% |
| Wolverhampton Wanderers -1.00 | 2.00 | 57.9% | 61.1% |
| Wolverhampton Wanderers -0.75 | 1.74 | 57.9% | 61.1% |
| Wolverhampton Wanderers -0.50 | 1.59 | 57.9% | 61.1% |
| Wolverhampton Wanderers -0.25 | 1.41 | 57.9% | 61.1% |
| Wolverhampton Wanderers +0.00 | 1.24 | 76.6% | 83.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.24 (safe, below fair price)
- **Master shortlist:** yes: rank 5 (safe), Asian Handicap Home +2.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.24 | 76.6% | 83.0% | -6.4 | research too pessimistic | safe, below fair price | none | eligible |
| **best** Asian Handicap Home +2.00 | 1.25 | 83.5% | 82.0% | +1.5 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +1.50 | 1.53 | 70.6% | 64.4% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.38 | 70.6% | 64.4% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.00 | 1.89 | 70.6% | 64.4% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.25 | 1.66 | 70.6% | 64.4% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.41 | 57.9% | 61.1% | -3.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.59 | 57.9% | 61.1% | -3.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.74 | 57.9% | 61.1% | -3.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -1.00 | 2.00 | 57.9% | 61.1% | -3.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 4.24 | 54.7% | 38.9% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.01 | 53.7% | 38.9% | +14.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.46 | 53.7% | 38.9% | +14.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.17 | 53.7% | 38.9% | +14.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.31 | 39.1% | 35.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.61 | 39.1% | 35.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.14 | 39.1% | 35.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 4.19 | 39.1% | 35.6% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 5, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — West Bromwich Albion vs Preston North End

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| West Bromwich Albion -2.25 | 3.91 | 26.2% | 19.7% |
| West Bromwich Albion -2.00 | 3.48 | 43.9% | 39.7% |
| West Bromwich Albion -1.75 | 2.71 | 43.9% | 39.7% |
| West Bromwich Albion -1.50 | 2.30 | 43.9% | 39.7% |
| West Bromwich Albion -1.25 | 2.02 | 43.9% | 39.7% |
| West Bromwich Albion -1.00 | 1.72 | 63.8% | 67.6% |
| West Bromwich Albion -0.75 | 1.55 | 63.8% | 67.6% |
| West Bromwich Albion -0.50 | 1.43 | 63.8% | 67.6% |
| West Bromwich Albion -0.25 | 1.29 | 63.8% | 67.6% |
| Preston North End +0.25 | 3.74 | 47.8% | 32.4% |
| Preston North End +0.50 | 2.91 | 47.8% | 32.4% |
| Preston North End +0.75 | 2.56 | 47.8% | 32.4% |
| Preston North End +1.00 | 2.21 | 66.5% | 60.3% |
| Preston North End +1.25 | 1.87 | 66.5% | 60.3% |
| Preston North End +1.50 | 1.67 | 66.5% | 60.3% |
| Preston North End +1.75 | 1.50 | 66.5% | 60.3% |
| Preston North End +2.00 | 1.33 | 80.9% | 80.3% |
| Preston North End +2.25 | 1.28 | 80.9% | 80.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.33
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.33 (safe, fair price)
- **Master shortlist:** yes: rank 11 (safe), Asian Handicap Away +2.00 @ 1.33

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +2.00 | 1.33 | 80.9% | 80.3% | +0.6 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +2.25 | 1.28 | 80.9% | 80.3% | +0.6 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 1.29 | 63.8% | 67.6% | -3.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.43 | 63.8% | 67.6% | -3.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.55 | 63.8% | 67.6% | -3.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.72 | 63.8% | 67.6% | -3.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.21 | 66.5% | 60.3% | +6.2 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.87 | 66.5% | 60.3% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.67 | 66.5% | 60.3% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.50 | 66.5% | 60.3% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 2.71 | 43.9% | 39.7% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.48 | 43.9% | 39.7% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.02 | 43.9% | 39.7% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.30 | 43.9% | 39.7% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.74 | 47.8% | 32.4% | +15.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.91 | 47.8% | 32.4% | +15.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.56 | 47.8% | 32.4% | +15.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.91 | 26.2% | 19.7% | +6.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 11, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Preston North End +2.00 at 1.33 (Pinnacle): cagey no-loss **80.3%**, research no-loss 80.9%, cagey expected value +0.0%.


---

## 2026-12-29 — Wrexham vs Blackburn Rovers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Wrexham -1.75 | 4.23 | 35.8% | 26.5% |
| Wrexham -1.50 | 3.32 | 35.8% | 26.5% |
| Wrexham -1.25 | 2.94 | 35.8% | 26.5% |
| Wrexham -1.00 | 2.53 | 55.3% | 53.5% |
| Wrexham -0.75 | 2.07 | 55.3% | 53.5% |
| Wrexham -0.50 | 1.81 | 55.3% | 53.5% |
| Wrexham -0.25 | 1.56 | 55.3% | 53.5% |
| Wrexham +0.00 | 1.33 | 75.3% | 80.3% |
| Wrexham +0.25 | 1.26 | 73.8% | 80.3% |
| Blackburn Rovers -0.25 | 4.09 | 35.2% | 19.7% |
| Blackburn Rovers +0.00 | 3.49 | 57.3% | 46.5% |
| Blackburn Rovers +0.25 | 2.51 | 56.2% | 46.5% |
| Blackburn Rovers +0.50 | 2.08 | 56.2% | 46.5% |
| Blackburn Rovers +0.75 | 1.83 | 56.2% | 46.5% |
| Blackburn Rovers +1.00 | 1.56 | 73.4% | 73.5% |
| Blackburn Rovers +1.25 | 1.44 | 73.4% | 73.5% |
| Blackburn Rovers +1.50 | 1.35 | 73.4% | 73.5% |
| Blackburn Rovers +1.75 | 1.25 | 73.4% | 73.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.33
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.33 (safe, below fair price)
- **Master shortlist:** yes: rank 8 (safe), Asian Handicap Home +0.00 @ 1.33

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.33 | 75.3% | 80.3% | -5.0 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.26 | 73.8% | 80.3% | -6.5 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.56 | 73.4% | 73.5% | -0.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.44 | 73.4% | 73.5% | -0.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.35 | 73.4% | 73.5% | -0.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.75 | 1.25 | 73.4% | 73.5% | -0.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.75 | 2.07 | 55.3% | 53.5% | +1.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.53 | 55.3% | 53.5% | +1.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.56 | 55.3% | 53.5% | +1.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.81 | 55.3% | 53.5% | +1.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 3.49 | 57.3% | 46.5% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.51 | 56.2% | 46.5% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.08 | 56.2% | 46.5% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.83 | 56.2% | 46.5% | +9.7 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.94 | 35.8% | 26.5% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.32 | 35.8% | 26.5% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 4.23 | 35.8% | 26.5% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.09 | 35.2% | 19.7% | +15.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 8, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
