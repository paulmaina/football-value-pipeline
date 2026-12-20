# La Liga — football model report

Fixtures in this report: **6**.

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

## 2026-12-20 — Alaves vs Elche

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Alaves -1.75 | 4.10 | 33.4% | 28.2% |
| Alaves -1.50 | 3.25 | 33.4% | 28.2% |
| Alaves -1.25 | 2.89 | 33.4% | 28.2% |
| Alaves -1.00 | 2.51 | 52.9% | 53.1% |
| Alaves -0.75 | 2.08 | 52.9% | 53.1% |
| Alaves -0.50 | 1.82 | 52.9% | 53.1% |
| Alaves -0.25 | 1.58 | 52.9% | 53.1% |
| Alaves +0.00 | 1.34 | 73.3% | 79.7% |
| Alaves +0.25 | 1.27 | 71.8% | 79.7% |
| Elche -0.25 | 4.02 | 37.7% | 20.3% |
| Elche +0.00 | 3.43 | 59.6% | 46.9% |
| Elche +0.25 | 2.50 | 58.5% | 46.9% |
| Elche +0.50 | 2.07 | 58.5% | 46.9% |
| Elche +0.75 | 1.84 | 58.5% | 46.9% |
| Elche +1.00 | 1.58 | 75.3% | 71.8% |
| Elche +1.25 | 1.46 | 75.3% | 71.8% |
| Elche +1.50 | 1.37 | 75.3% | 71.8% |
| Elche +1.75 | 1.26 | 75.3% | 71.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.58
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.34 (safe, below fair price)
- **Master shortlist:** yes: rank 9 (safe), Asian Handicap Home +0.00 @ 1.34

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.34 | 73.3% | 79.7% | -6.5 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.27 | 71.8% | 79.7% | -7.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.58 | 75.3% | 71.8% | +3.4 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.46 | 75.3% | 71.8% | +3.4 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.37 | 75.3% | 71.8% | +3.4 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.75 | 1.26 | 75.3% | 71.8% | +3.4 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 1.58 | 52.9% | 53.1% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.82 | 52.9% | 53.1% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.08 | 52.9% | 53.1% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.51 | 52.9% | 53.1% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.43 | 59.6% | 46.9% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.50 | 58.5% | 46.9% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.07 | 58.5% | 46.9% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.84 | 58.5% | 46.9% | +11.6 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.89 | 33.4% | 28.2% | +5.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.25 | 33.4% | 28.2% | +5.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 4.10 | 33.4% | 28.2% | +5.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.02 | 37.7% | 20.3% | +17.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 9, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Celta Vigo vs Atletico Madrid

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Celta Vigo -0.75 | 5.23 | 35.1% | 24.0% |
| Celta Vigo -0.50 | 3.90 | 35.1% | 24.0% |
| Celta Vigo -0.25 | 3.37 | 35.1% | 24.0% |
| Celta Vigo +0.00 | 2.82 | 56.6% | 53.4% |
| Celta Vigo +0.25 | 2.15 | 55.6% | 53.4% |
| Celta Vigo +0.50 | 1.83 | 55.6% | 53.4% |
| Celta Vigo +0.75 | 1.60 | 55.6% | 53.4% |
| Celta Vigo +1.00 | 1.38 | 72.5% | 79.2% |
| Celta Vigo +1.25 | 1.31 | 72.5% | 79.2% |
| Atletico Madrid -1.25 | 3.68 | 36.8% | 20.8% |
| Atletico Madrid -1.00 | 3.20 | 55.9% | 46.6% |
| Atletico Madrid -0.75 | 2.45 | 55.9% | 46.6% |
| Atletico Madrid -0.50 | 2.08 | 55.9% | 46.6% |
| Atletico Madrid -0.25 | 1.79 | 55.9% | 46.6% |
| Atletico Madrid +0.00 | 1.48 | 75.4% | 76.0% |
| Atletico Madrid +0.25 | 1.36 | 73.9% | 76.0% |
| Atletico Madrid +0.50 | 1.28 | 73.9% | 76.0% |
| Atletico Madrid +0.75 | 1.19 | 73.9% | 76.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.48
- **Cagey tier:** yes: Asian Handicap Home +1.25 @ 1.31 (safe, fair price)
- **Master shortlist:** yes: rank 10 (safe), Asian Handicap Home +1.25 @ 1.31

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.00 | 1.38 | 72.5% | 79.2% | -6.7 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Home +1.25 | 1.31 | 72.5% | 79.2% | -6.7 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.48 | 75.4% | 76.0% | -0.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.36 | 73.9% | 76.0% | -2.0 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.28 | 73.9% | 76.0% | -2.0 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.19 | 73.9% | 76.0% | -2.0 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.82 | 56.6% | 53.4% | +3.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.15 | 55.6% | 53.4% | +2.2 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 1.83 | 55.6% | 53.4% | +2.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.60 | 55.6% | 53.4% | +2.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.79 | 55.9% | 46.6% | +9.4 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.08 | 55.9% | 46.6% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.45 | 55.9% | 46.6% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.20 | 55.9% | 46.6% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 5.23 | 35.1% | 24.0% | +11.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 3.37 | 35.1% | 24.0% | +11.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.90 | 35.1% | 24.0% | +11.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.68 | 36.8% | 20.8% | +16.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 10, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Deportivo La Coruna vs Real Madrid

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Deportivo La Coruna +1.00 | 4.16 | 61.0% | 37.4% |
| Deportivo La Coruna +1.25 | 3.10 | 61.0% | 37.4% |
| Deportivo La Coruna +1.50 | 2.57 | 61.0% | 37.4% |
| Deportivo La Coruna +1.75 | 2.30 | 61.0% | 37.4% |
| Deportivo La Coruna +2.00 | 2.04 | 75.7% | 59.7% |
| Deportivo La Coruna +2.25 | 1.79 | 75.7% | 59.7% |
| Deportivo La Coruna +2.50 | 1.64 | 75.7% | 59.7% |
| Deportivo La Coruna +2.75 | 1.49 | 75.7% | 59.7% |
| Deportivo La Coruna +3.00 | 1.34 | 86.4% | 76.8% |
| Real Madrid -3.00 | 3.39 | 32.8% | 40.3% |
| Real Madrid -2.75 | 2.72 | 32.8% | 40.3% |
| Real Madrid -2.50 | 2.35 | 32.8% | 40.3% |
| Real Madrid -2.25 | 2.10 | 32.8% | 40.3% |
| Real Madrid -2.00 | 1.85 | 50.2% | 62.6% |
| Real Madrid -1.75 | 1.66 | 50.2% | 62.6% |
| Real Madrid -1.50 | 1.54 | 50.2% | 62.6% |
| Real Madrid -1.25 | 1.39 | 50.2% | 62.6% |
| Real Madrid -1.00 | 1.25 | 68.2% | 82.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +3.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Away -1.00 @ 1.25 (safe, fair price)
- **Master shortlist:** yes: rank 7 (safe), Asian Handicap Away -1.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away -1.00 | 1.25 | 68.2% | 82.5% | -14.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +3.00 | 1.34 | 86.4% | 76.8% | +9.6 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 1.39 | 50.2% | 62.6% | -12.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -1.50 | 1.54 | 50.2% | 62.6% | -12.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -1.75 | 1.66 | 50.2% | 62.6% | -12.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -2.00 | 1.85 | 50.2% | 62.6% | -12.4 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +2.00 | 2.04 | 75.7% | 59.7% | +16.0 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +2.25 | 1.79 | 75.7% | 59.7% | +16.0 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +2.50 | 1.64 | 75.7% | 59.7% | +16.0 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +2.75 | 1.49 | 75.7% | 59.7% | +16.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -2.25 | 2.10 | 32.8% | 40.3% | -7.4 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.50 | 2.35 | 32.8% | 40.3% | -7.4 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.75 | 2.72 | 32.8% | 40.3% | -7.4 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -3.00 | 3.39 | 32.8% | 40.3% | -7.4 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.00 | 4.16 | 61.0% | 37.4% | +23.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 3.10 | 61.0% | 37.4% | +23.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.50 | 2.57 | 61.0% | 37.4% | +23.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.75 | 2.30 | 61.0% | 37.4% | +23.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 7, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Getafe vs Levante

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Getafe -1.25 | 4.73 | 27.1% | 17.1% |
| Getafe -1.00 | 4.20 | 47.2% | 38.4% |
| Getafe -0.75 | 3.05 | 47.2% | 38.4% |
| Getafe -0.50 | 2.50 | 47.2% | 38.4% |
| Getafe -0.25 | 2.14 | 47.2% | 38.4% |
| Getafe +0.00 | 1.75 | 69.8% | 69.5% |
| Getafe +0.25 | 1.53 | 68.4% | 69.5% |
| Getafe +0.50 | 1.40 | 68.4% | 69.5% |
| Getafe +0.75 | 1.28 | 68.4% | 69.5% |
| Levante -0.75 | 3.96 | 41.7% | 30.5% |
| Levante -0.50 | 3.10 | 41.7% | 30.5% |
| Levante -0.25 | 2.65 | 41.7% | 30.5% |
| Levante +0.00 | 2.19 | 65.0% | 61.6% |
| Levante +0.25 | 1.80 | 63.7% | 61.6% |
| Levante +0.50 | 1.59 | 63.7% | 61.6% |
| Levante +0.75 | 1.42 | 63.7% | 61.6% |
| Levante +1.00 | 1.25 | 80.2% | 82.9% |
| Levante +1.25 | 1.21 | 80.2% | 82.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.25 (safe, fair price)
- **Master shortlist:** yes: rank 5 (safe), Asian Handicap Away +1.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.25 | 80.2% | 82.9% | -2.7 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.21 | 80.2% | 82.9% | -2.7 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.75 | 69.8% | 69.5% | +0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.53 | 68.4% | 69.5% | -1.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.40 | 68.4% | 69.5% | -1.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.28 | 68.4% | 69.5% | -1.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.19 | 65.0% | 61.6% | +3.4 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.80 | 63.7% | 61.6% | +2.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.59 | 63.7% | 61.6% | +2.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.42 | 63.7% | 61.6% | +2.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.14 | 47.2% | 38.4% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.50 | 47.2% | 38.4% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.05 | 47.2% | 38.4% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.20 | 47.2% | 38.4% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.65 | 41.7% | 30.5% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.10 | 41.7% | 30.5% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.96 | 41.7% | 30.5% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.73 | 27.1% | 17.1% | +10.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 5, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Rayo Vallecano vs Malaga

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Rayo Vallecano -2.00 | 3.69 | 44.9% | 39.2% |
| Rayo Vallecano -1.75 | 2.84 | 44.9% | 39.2% |
| Rayo Vallecano -1.50 | 2.40 | 44.9% | 39.2% |
| Rayo Vallecano -1.25 | 2.12 | 44.9% | 39.2% |
| Rayo Vallecano -1.00 | 1.85 | 63.7% | 64.3% |
| Rayo Vallecano -0.75 | 1.64 | 63.7% | 64.3% |
| Rayo Vallecano -0.50 | 1.52 | 63.7% | 64.3% |
| Rayo Vallecano -0.25 | 1.36 | 63.7% | 64.3% |
| Rayo Vallecano +0.00 | 1.20 | 81.6% | 85.2% |
| Malaga +0.00 | 4.91 | 48.6% | 35.7% |
| Malaga +0.25 | 3.35 | 47.9% | 35.7% |
| Malaga +0.50 | 2.68 | 47.9% | 35.7% |
| Malaga +0.75 | 2.37 | 47.9% | 35.7% |
| Malaga +1.00 | 2.07 | 65.7% | 60.8% |
| Malaga +1.25 | 1.79 | 65.7% | 60.8% |
| Malaga +1.50 | 1.62 | 65.7% | 60.8% |
| Malaga +1.75 | 1.46 | 65.7% | 60.8% |
| Malaga +2.00 | 1.31 | 79.8% | 79.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.20
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.20 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home +0.00 @ 1.20

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.20 | 81.6% | 85.2% | -3.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.31 | 79.8% | 79.3% | +0.5 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home -0.75 | 1.64 | 63.7% | 64.3% | -0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.85 | 63.7% | 64.3% | -0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.36 | 63.7% | 64.3% | -0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.52 | 63.7% | 64.3% | -0.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.07 | 65.7% | 60.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.79 | 65.7% | 60.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.62 | 65.7% | 60.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.46 | 65.7% | 60.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.12 | 44.9% | 39.2% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.40 | 44.9% | 39.2% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.84 | 44.9% | 39.2% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.69 | 44.9% | 39.2% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.91 | 48.6% | 35.7% | +12.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.35 | 47.9% | 35.7% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.68 | 47.9% | 35.7% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.37 | 47.9% | 35.7% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-21 — Athletic Bilbao vs Real Betis

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Athletic Bilbao -0.50 | 1.93 | 53.9% | 50.7% |
| Real Betis +0.50 | 1.98 | 57.6% | 49.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.93 | 53.9% | 50.7% | +3.1 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.50 | 1.98 | 57.6% | 49.3% | +8.3 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
