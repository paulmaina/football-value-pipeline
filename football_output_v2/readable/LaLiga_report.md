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
| Alaves -1.75 | 4.17 | 33.4% | 27.9% |
| Alaves -1.50 | 3.30 | 33.4% | 27.9% |
| Alaves -1.25 | 2.93 | 33.4% | 27.9% |
| Alaves -1.00 | 2.54 | 52.9% | 52.9% |
| Alaves -0.75 | 2.10 | 52.9% | 52.9% |
| Alaves -0.50 | 1.84 | 52.9% | 52.9% |
| Alaves -0.25 | 1.60 | 52.9% | 52.9% |
| Alaves +0.00 | 1.35 | 73.3% | 79.7% |
| Alaves +0.25 | 1.28 | 71.8% | 79.7% |
| Elche -0.25 | 4.03 | 37.7% | 20.3% |
| Elche +0.00 | 3.43 | 59.6% | 47.1% |
| Elche +0.25 | 2.50 | 58.5% | 47.1% |
| Elche +0.50 | 2.07 | 58.5% | 47.1% |
| Elche +0.75 | 1.83 | 58.5% | 47.1% |
| Elche +1.00 | 1.58 | 75.3% | 72.1% |
| Elche +1.25 | 1.46 | 75.3% | 72.1% |
| Elche +1.50 | 1.37 | 75.3% | 72.1% |
| Elche +1.75 | 1.26 | 75.3% | 72.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.25 @ 1.46
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.35 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.35 | 73.3% | 79.7% | -6.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.28 | 71.8% | 79.7% | -7.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.58 | 75.3% | 72.1% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.46 | 75.3% | 72.1% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.37 | 75.3% | 72.1% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.75 | 1.26 | 75.3% | 72.1% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 1.60 | 52.9% | 52.9% | +0.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.84 | 52.9% | 52.9% | +0.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.10 | 52.9% | 52.9% | +0.0 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.54 | 52.9% | 52.9% | +0.0 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.43 | 59.6% | 47.1% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.50 | 58.5% | 47.1% | +11.4 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.07 | 58.5% | 47.1% | +11.4 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.83 | 58.5% | 47.1% | +11.4 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 4.17 | 33.4% | 27.9% | +5.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.93 | 33.4% | 27.9% | +5.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.30 | 33.4% | 27.9% | +5.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.03 | 37.7% | 20.3% | +17.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Celta Vigo -0.75 | 5.16 | 35.1% | 24.5% |
| Celta Vigo -0.50 | 3.86 | 35.1% | 24.5% |
| Celta Vigo -0.25 | 3.34 | 35.1% | 24.5% |
| Celta Vigo +0.00 | 2.80 | 56.6% | 53.7% |
| Celta Vigo +0.25 | 2.15 | 55.6% | 53.7% |
| Celta Vigo +0.50 | 1.83 | 55.6% | 53.7% |
| Celta Vigo +0.75 | 1.61 | 55.6% | 53.7% |
| Celta Vigo +1.00 | 1.38 | 72.5% | 79.0% |
| Celta Vigo +1.25 | 1.31 | 72.5% | 79.0% |
| Atletico Madrid -1.25 | 3.73 | 36.8% | 21.0% |
| Atletico Madrid -1.00 | 3.24 | 55.9% | 46.3% |
| Atletico Madrid -0.75 | 2.48 | 55.9% | 46.3% |
| Atletico Madrid -0.50 | 2.09 | 55.9% | 46.3% |
| Atletico Madrid -0.25 | 1.81 | 55.9% | 46.3% |
| Atletico Madrid +0.00 | 1.50 | 75.4% | 75.5% |
| Atletico Madrid +0.25 | 1.37 | 73.9% | 75.5% |
| Atletico Madrid +0.50 | 1.30 | 73.9% | 75.5% |
| Atletico Madrid +0.75 | 1.20 | 73.9% | 75.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.50
- **Cagey tier:** yes: Asian Handicap Home +1.25 @ 1.31 (safe, fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Home +1.25 @ 1.31

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.00 | 1.38 | 72.5% | 79.0% | -6.5 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Home +1.25 | 1.31 | 72.5% | 79.0% | -6.5 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.50 | 75.4% | 75.5% | -0.1 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +0.25 | 1.37 | 73.9% | 75.5% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.30 | 73.9% | 75.5% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.20 | 73.9% | 75.5% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.80 | 56.6% | 53.7% | +3.0 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.15 | 55.6% | 53.7% | +1.9 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 1.83 | 55.6% | 53.7% | +1.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.61 | 55.6% | 53.7% | +1.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.81 | 55.9% | 46.3% | +9.6 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.09 | 55.9% | 46.3% | +9.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.48 | 55.9% | 46.3% | +9.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.24 | 55.9% | 46.3% | +9.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 3.34 | 35.1% | 24.5% | +10.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.86 | 35.1% | 24.5% | +10.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 5.16 | 35.1% | 24.5% | +10.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.73 | 36.8% | 21.0% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Deportivo La Coruna +1.00 | 4.18 | 61.0% | 37.7% |
| Deportivo La Coruna +1.25 | 3.11 | 61.0% | 37.7% |
| Deportivo La Coruna +1.50 | 2.58 | 61.0% | 37.7% |
| Deportivo La Coruna +1.75 | 2.31 | 61.0% | 37.7% |
| Deportivo La Coruna +2.00 | 2.04 | 75.7% | 60.0% |
| Deportivo La Coruna +2.25 | 1.79 | 75.7% | 60.0% |
| Deportivo La Coruna +2.50 | 1.64 | 75.7% | 60.0% |
| Deportivo La Coruna +2.75 | 1.49 | 75.7% | 60.0% |
| Deportivo La Coruna +3.00 | 1.34 | 86.4% | 77.0% |
| Real Madrid -3.00 | 3.43 | 32.8% | 40.0% |
| Real Madrid -2.75 | 2.74 | 32.8% | 40.0% |
| Real Madrid -2.50 | 2.36 | 32.8% | 40.0% |
| Real Madrid -2.25 | 2.11 | 32.8% | 40.0% |
| Real Madrid -2.00 | 1.87 | 50.2% | 62.3% |
| Real Madrid -1.75 | 1.67 | 50.2% | 62.3% |
| Real Madrid -1.50 | 1.55 | 50.2% | 62.3% |
| Real Madrid -1.25 | 1.40 | 50.2% | 62.3% |
| Real Madrid -1.00 | 1.26 | 68.2% | 82.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +3.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Away -1.00 @ 1.26 (safe, fair price)
- **Master shortlist:** yes: rank 3 (safe), Asian Handicap Away -1.00 @ 1.26

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away -1.00 | 1.26 | 68.2% | 82.3% | -14.1 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +3.00 | 1.34 | 86.4% | 77.0% | +9.4 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 1.40 | 50.2% | 62.3% | -12.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -1.50 | 1.55 | 50.2% | 62.3% | -12.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -1.75 | 1.67 | 50.2% | 62.3% | -12.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -2.00 | 1.87 | 50.2% | 62.3% | -12.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +2.00 | 2.04 | 75.7% | 60.0% | +15.8 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +2.25 | 1.79 | 75.7% | 60.0% | +15.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +2.50 | 1.64 | 75.7% | 60.0% | +15.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +2.75 | 1.49 | 75.7% | 60.0% | +15.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -2.25 | 2.11 | 32.8% | 40.0% | -7.2 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.50 | 2.36 | 32.8% | 40.0% | -7.2 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.75 | 2.74 | 32.8% | 40.0% | -7.2 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -3.00 | 3.43 | 32.8% | 40.0% | -7.2 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.00 | 4.18 | 61.0% | 37.7% | +23.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 3.11 | 61.0% | 37.7% | +23.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.50 | 2.58 | 61.0% | 37.7% | +23.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.75 | 2.31 | 61.0% | 37.7% | +23.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Getafe -1.25 | 4.56 | 27.1% | 18.0% |
| Getafe -1.00 | 4.04 | 47.1% | 39.5% |
| Getafe -0.75 | 2.97 | 47.1% | 39.5% |
| Getafe -0.50 | 2.45 | 47.1% | 39.5% |
| Getafe -0.25 | 2.09 | 47.1% | 39.5% |
| Getafe +0.00 | 1.71 | 69.8% | 70.2% |
| Getafe +0.25 | 1.51 | 68.4% | 70.2% |
| Getafe +0.50 | 1.39 | 68.4% | 70.2% |
| Getafe +0.75 | 1.27 | 68.4% | 70.2% |
| Levante -0.75 | 4.09 | 41.7% | 29.8% |
| Levante -0.50 | 3.19 | 41.7% | 29.8% |
| Levante -0.25 | 2.74 | 41.7% | 29.8% |
| Levante +0.00 | 2.26 | 65.0% | 60.5% |
| Levante +0.25 | 1.85 | 63.7% | 60.5% |
| Levante +0.50 | 1.62 | 63.7% | 60.5% |
| Levante +0.75 | 1.45 | 63.7% | 60.5% |
| Levante +1.00 | 1.28 | 80.2% | 82.0% |
| Levante +1.25 | 1.23 | 80.2% | 82.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.28
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.28 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.28 | 80.2% | 82.0% | -1.8 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.23 | 80.2% | 82.0% | -1.8 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.71 | 69.8% | 70.2% | -0.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.51 | 68.4% | 70.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.39 | 68.4% | 70.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.27 | 68.4% | 70.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.26 | 65.0% | 60.5% | +4.5 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.85 | 63.7% | 60.5% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.50 | 1.62 | 63.7% | 60.5% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.75 | 1.45 | 63.7% | 60.5% | +3.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.75 | 2.97 | 47.1% | 39.5% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.04 | 47.1% | 39.5% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.09 | 47.1% | 39.5% | +7.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.45 | 47.1% | 39.5% | +7.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.74 | 41.7% | 29.8% | +11.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.19 | 41.7% | 29.8% | +11.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.09 | 41.7% | 29.8% | +11.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.56 | 27.1% | 18.0% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Rayo Vallecano -1.00 | 1.85 | 63.7% | 63.8% |
| Malaga +1.00 | 2.08 | 65.7% | 60.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -1.00 | 1.85 | 63.7% | 63.8% | -0.1 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.00 | 2.08 | 65.7% | 60.9% | +4.8 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Malaga +1.00 at 2.08 (Pinnacle): cagey no-loss **60.9%**, research no-loss 65.7%, cagey expected value +0.0%.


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
