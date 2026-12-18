# La Liga — football model report

Fixtures in this report: **9**.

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

## 2026-12-19 — Barcelona vs Real Sociedad

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Barcelona -2.75 | 2.01 | 46.8% | 52.2% |
| Real Sociedad +2.75 | 1.85 | 64.0% | 47.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -2.75 | 2.01 | 46.8% | 52.2% | -5.4 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.75 | 1.85 | 64.0% | 47.8% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-19 — CA Osasuna vs Villarreal

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| CA Osasuna +0.25 | 1.98 | 60.0% | 56.1% |
| Villarreal -0.25 | 1.93 | 51.2% | 43.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.25 | 1.98 | 60.0% | 56.1% | +3.9 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -0.25 | 1.93 | 51.2% | 43.9% | +7.3 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-19 — Sevilla vs Real Racing Club de Santander

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Sevilla -2.00 | 3.56 | 49.3% | 40.5% |
| Sevilla -1.75 | 2.78 | 49.3% | 40.5% |
| Sevilla -1.50 | 2.38 | 49.3% | 40.5% |
| Sevilla -1.25 | 2.11 | 49.3% | 40.5% |
| Sevilla -1.00 | 1.86 | 65.9% | 63.5% |
| Sevilla -0.75 | 1.66 | 65.9% | 63.5% |
| Sevilla -0.50 | 1.54 | 65.9% | 63.5% |
| Sevilla -0.25 | 1.38 | 65.9% | 63.5% |
| Sevilla +0.00 | 1.24 | 81.3% | 82.9% |
| Real Racing Club de Santander +0.00 | 4.36 | 46.2% | 36.5% |
| Real Racing Club de Santander +0.25 | 3.19 | 45.6% | 36.5% |
| Real Racing Club de Santander +0.50 | 2.63 | 45.6% | 36.5% |
| Real Racing Club de Santander +0.75 | 2.33 | 45.6% | 36.5% |
| Real Racing Club de Santander +1.00 | 2.06 | 61.8% | 59.5% |
| Real Racing Club de Santander +1.25 | 1.79 | 61.8% | 59.5% |
| Real Racing Club de Santander +1.50 | 1.64 | 61.8% | 59.5% |
| Real Racing Club de Santander +1.75 | 1.48 | 61.8% | 59.5% |
| Real Racing Club de Santander +2.00 | 1.32 | 75.4% | 77.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.24
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 8 (safe), Asian Handicap Home +0.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.24 | 81.3% | 82.9% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.32 | 75.4% | 77.0% | -1.6 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.66 | 65.9% | 63.5% | +2.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.86 | 65.9% | 63.5% | +2.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.38 | 65.9% | 63.5% | +2.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.54 | 65.9% | 63.5% | +2.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.06 | 61.8% | 59.5% | +2.3 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.79 | 61.8% | 59.5% | +2.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.64 | 61.8% | 59.5% | +2.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.48 | 61.8% | 59.5% | +2.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.25 | 2.11 | 49.3% | 40.5% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.38 | 49.3% | 40.5% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.78 | 49.3% | 40.5% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.56 | 49.3% | 40.5% | +8.8 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.36 | 46.2% | 36.5% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.19 | 45.6% | 36.5% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.63 | 45.6% | 36.5% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.33 | 45.6% | 36.5% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 8, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Valencia vs Espanyol

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Valencia -1.25 | 3.95 | 26.4% | 19.8% |
| Valencia -1.00 | 3.46 | 46.2% | 44.0% |
| Valencia -0.75 | 2.62 | 46.2% | 44.0% |
| Valencia -0.50 | 2.20 | 46.2% | 44.0% |
| Valencia -0.25 | 1.89 | 46.2% | 44.0% |
| Valencia +0.00 | 1.57 | 68.8% | 73.0% |
| Valencia +0.25 | 1.43 | 67.4% | 73.0% |
| Valencia +0.50 | 1.33 | 67.4% | 73.0% |
| Valencia +0.75 | 1.23 | 67.4% | 73.0% |
| Espanyol -0.75 | 4.56 | 42.9% | 27.0% |
| Espanyol -0.50 | 3.49 | 42.9% | 27.0% |
| Espanyol -0.25 | 3.02 | 42.9% | 27.0% |
| Espanyol +0.00 | 2.54 | 65.9% | 56.0% |
| Espanyol +0.25 | 2.01 | 64.5% | 56.0% |
| Espanyol +0.50 | 1.74 | 64.5% | 56.0% |
| Espanyol +0.75 | 1.54 | 64.5% | 56.0% |
| Espanyol +1.00 | 1.34 | 80.7% | 80.2% |
| Espanyol +1.25 | 1.28 | 80.7% | 80.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.34 (safe, fair price)
- **Master shortlist:** yes: rank 14 (safe), Asian Handicap Away +1.00 @ 1.34

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.34 | 80.7% | 80.2% | +0.6 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.28 | 80.7% | 80.2% | +0.6 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.57 | 68.8% | 73.0% | -4.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.43 | 67.4% | 73.0% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.33 | 67.4% | 73.0% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.23 | 67.4% | 73.0% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.54 | 65.9% | 56.0% | +9.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.01 | 64.5% | 56.0% | +8.5 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.74 | 64.5% | 56.0% | +8.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.54 | 64.5% | 56.0% | +8.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.89 | 46.2% | 44.0% | +2.2 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.20 | 46.2% | 44.0% | +2.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.62 | 46.2% | 44.0% | +2.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.46 | 46.2% | 44.0% | +2.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.02 | 42.9% | 27.0% | +15.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.49 | 42.9% | 27.0% | +15.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.56 | 42.9% | 27.0% | +15.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.95 | 26.4% | 19.8% | +6.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 14, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Alaves vs Elche

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Alaves -0.75 | 2.04 | 52.9% | 54.1% |
| Elche +0.75 | 1.88 | 58.5% | 45.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 2.04 | 52.9% | 54.1% | -1.3 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| **best** Asian Handicap Away +0.75 | 1.88 | 58.5% | 45.9% | +12.6 | research too optimistic | risky, fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (risky fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Celta Vigo vs Atletico Madrid

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Celta Vigo +0.50 | 1.93 | 55.6% | 50.5% |
| Atletico Madrid -0.50 | 1.97 | 55.9% | 49.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.50 | 1.93 | 55.6% | 50.5% | +5.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 1.97 | 55.9% | 49.5% | +6.4 | research too optimistic | risky, fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Deportivo La Coruna vs Real Madrid

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Deportivo La Coruna +2.00 | 1.92 | 75.9% | 61.7% |
| Real Madrid -2.00 | 1.97 | 50.0% | 60.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +2.00 | 1.92 | 75.9% | 61.7% | +14.1 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -2.00 | 1.97 | 50.0% | 60.2% | -10.2 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Getafe vs Levante

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Getafe -0.25 | 2.12 | 47.1% | 38.6% |
| Levante +0.25 | 1.81 | 63.7% | 61.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.81 | 63.7% | 61.4% | +2.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 2.12 | 47.1% | 38.6% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Rayo Vallecano vs Malaga

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Rayo Vallecano -1.00 | 2.02 | 63.6% | 61.3% |
| Malaga +1.00 | 1.89 | 65.8% | 64.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.89 | 65.8% | 64.3% | +1.5 | both agree (gap within ±4 points) | in between, fair price | both agree | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.00 | 2.02 | 63.6% | 61.3% | +2.3 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
