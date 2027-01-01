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

## 2027-01-02 — Espanyol vs Barcelona

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Espanyol +2.25 | 1.91 | 69.8% | 57.0% |
| Barcelona -2.25 | 1.98 | 40.0% | 43.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +2.25 | 1.91 | 69.8% | 57.0% | +12.9 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -2.25 | 1.98 | 40.0% | 43.0% | -3.0 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-02 — Levante vs Valencia

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Levante +0.00 | 1.93 | 61.7% | 65.7% |
| Valencia +0.00 | 1.98 | 70.4% | 64.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.93 | 61.7% | 65.7% | -4.0 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.00 | 1.98 | 70.4% | 64.6% | +5.7 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-02 — Rayo Vallecano vs Atletico Madrid

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Rayo Vallecano -0.25 | 4.36 | 29.6% | 18.9% |
| Rayo Vallecano +0.00 | 3.80 | 51.2% | 42.5% |
| Rayo Vallecano +0.25 | 2.76 | 50.4% | 42.5% |
| Rayo Vallecano +0.50 | 2.27 | 50.4% | 42.5% |
| Rayo Vallecano +0.75 | 2.01 | 50.4% | 42.5% |
| Rayo Vallecano +1.00 | 1.71 | 68.1% | 67.9% |
| Rayo Vallecano +1.25 | 1.55 | 68.1% | 67.9% |
| Rayo Vallecano +1.50 | 1.44 | 68.1% | 67.9% |
| Rayo Vallecano +1.75 | 1.31 | 68.1% | 67.9% |
| Atletico Madrid -1.75 | 3.64 | 42.1% | 32.1% |
| Atletico Madrid -1.50 | 2.94 | 42.1% | 32.1% |
| Atletico Madrid -1.25 | 2.60 | 42.1% | 32.1% |
| Atletico Madrid -1.00 | 2.23 | 61.2% | 57.5% |
| Atletico Madrid -0.75 | 1.90 | 61.2% | 57.5% |
| Atletico Madrid -0.50 | 1.69 | 61.2% | 57.5% |
| Atletico Madrid -0.25 | 1.49 | 61.2% | 57.5% |
| Atletico Madrid +0.00 | 1.29 | 79.7% | 81.1% |
| Atletico Madrid +0.25 | 1.24 | 78.3% | 81.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.29
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.29 (safe, fair price)
- **Master shortlist:** yes: rank 8 (safe), Asian Handicap Away +0.00 @ 1.29

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.29 | 79.7% | 81.1% | -1.4 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.24 | 78.3% | 81.1% | -2.9 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.50 | 1.44 | 68.1% | 67.9% | +0.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.75 | 1.31 | 68.1% | 67.9% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.71 | 68.1% | 67.9% | +0.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.55 | 68.1% | 67.9% | +0.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.49 | 61.2% | 57.5% | +3.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.69 | 61.2% | 57.5% | +3.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.90 | 61.2% | 57.5% | +3.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -1.00 | 2.23 | 61.2% | 57.5% | +3.7 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.27 | 50.4% | 42.5% | +7.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.01 | 50.4% | 42.5% | +7.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 3.80 | 51.2% | 42.5% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.76 | 50.4% | 42.5% | +7.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.60 | 42.1% | 32.1% | +10.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.94 | 42.1% | 32.1% | +10.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.64 | 42.1% | 32.1% | +10.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 4.36 | 29.6% | 18.9% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 8, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Real Sociedad -0.75 | 1.87 | 58.1% | 58.1% |
| CA Osasuna +0.75 | 2.04 | 53.5% | 41.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 1.87 | 58.1% | 58.1% | +0.0 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.75 | 2.04 | 53.5% | 41.9% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Celta Vigo vs Deportivo La Coruna

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Celta Vigo -0.50 | 1.97 | 62.0% | 49.5% |
| Deportivo La Coruna +0.50 | 1.93 | 49.6% | 50.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.93 | 49.6% | 50.5% | -0.9 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 1.97 | 62.0% | 49.5% | +12.5 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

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
| Malaga +0.00 | 1.86 | 50.7% | 65.3% |
| Elche +0.00 | 2.05 | 79.1% | 61.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.86 | 50.7% | 65.3% | -14.6 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.00 | 2.05 | 79.1% | 61.9% | +17.2 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Asian Handicap Home -2.50 | 1.87 | 39.2% | 46.3% | -7.1 | research too pessimistic | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Getafe +2.50 at 2.02 (Pinnacle): cagey no-loss **53.7%**, research no-loss 70.6%, cagey expected value +8.5%.


---

## 2027-01-03 — Real Racing Club de Santander vs Athletic Bilbao

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Real Racing Club de Santander +0.75 | 1.98 | 47.9% | 43.6% |
| Athletic Bilbao -0.75 | 1.93 | 63.6% | 56.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.75 | 1.93 | 63.6% | 56.4% | +7.2 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.75 | 1.98 | 47.9% | 43.6% | +4.4 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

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
| Villarreal -0.50 | 1.90 | 52.5% | 51.2% |
| Sevilla +0.50 | 2.00 | 58.8% | 48.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.90 | 52.5% | 51.2% | +1.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.50 | 2.00 | 58.8% | 48.8% | +10.0 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
