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

## 2026-12-19 — Barcelona vs Real Sociedad

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Barcelona -3.50 | 2.68 | 32.1% | 34.9% |
| Barcelona -3.25 | 2.44 | 32.1% | 34.9% |
| Barcelona -3.00 | 2.21 | 46.8% | 52.8% |
| Barcelona -2.75 | 1.97 | 46.8% | 52.8% |
| Barcelona -2.50 | 1.82 | 46.8% | 52.8% |
| Barcelona -2.25 | 1.64 | 46.8% | 52.8% |
| Barcelona -2.00 | 1.46 | 62.4% | 73.2% |
| Barcelona -1.75 | 1.38 | 62.4% | 73.2% |
| Barcelona -1.50 | 1.33 | 62.4% | 73.2% |
| Real Sociedad +1.50 | 3.39 | 49.2% | 26.8% |
| Real Sociedad +1.75 | 3.08 | 49.2% | 26.8% |
| Real Sociedad +2.00 | 2.77 | 64.0% | 47.2% |
| Real Sociedad +2.25 | 2.34 | 64.0% | 47.2% |
| Real Sociedad +2.50 | 2.08 | 64.0% | 47.2% |
| Real Sociedad +2.75 | 1.88 | 64.0% | 47.2% |
| Real Sociedad +3.00 | 1.68 | 76.3% | 65.1% |
| Real Sociedad +3.25 | 1.56 | 76.3% | 65.1% |
| Real Sociedad +3.50 | 1.48 | 76.3% | 65.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.00 @ 1.68
- **Cagey tier:** yes: Asian Handicap Home -1.75 @ 1.38 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -1.50 | 1.33 | 62.4% | 73.2% | -10.9 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.75 | 1.38 | 62.4% | 73.2% | -10.9 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.00 | 1.46 | 62.4% | 73.2% | -10.9 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.00 | 1.68 | 76.3% | 65.1% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.25 | 1.56 | 76.3% | 65.1% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.50 | 1.48 | 76.3% | 65.1% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.25 | 1.64 | 46.8% | 52.8% | -6.0 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.50 | 1.82 | 46.8% | 52.8% | -6.0 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.75 | 1.97 | 46.8% | 52.8% | -6.0 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -3.00 | 2.21 | 46.8% | 52.8% | -6.0 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.00 | 2.77 | 64.0% | 47.2% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.25 | 2.34 | 64.0% | 47.2% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.50 | 2.08 | 64.0% | 47.2% | +16.8 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.75 | 1.88 | 64.0% | 47.2% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -3.25 | 2.44 | 32.1% | 34.9% | -2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.50 | 2.68 | 32.1% | 34.9% | -2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 3.39 | 49.2% | 26.8% | +22.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 3.08 | 49.2% | 26.8% | +22.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — CA Osasuna vs Villarreal

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| CA Osasuna -0.75 | 4.05 | 40.2% | 29.6% |
| CA Osasuna -0.50 | 3.20 | 40.2% | 29.6% |
| CA Osasuna -0.25 | 2.81 | 40.2% | 29.6% |
| CA Osasuna +0.00 | 2.41 | 61.2% | 56.0% |
| CA Osasuna +0.25 | 1.98 | 60.0% | 56.0% |
| CA Osasuna +0.50 | 1.74 | 60.0% | 56.0% |
| CA Osasuna +0.75 | 1.55 | 60.0% | 56.0% |
| CA Osasuna +1.00 | 1.36 | 76.0% | 77.7% |
| CA Osasuna +1.25 | 1.30 | 76.0% | 77.7% |
| Villarreal -1.25 | 3.73 | 32.5% | 22.3% |
| Villarreal -1.00 | 3.30 | 51.2% | 44.0% |
| Villarreal -0.75 | 2.58 | 51.2% | 44.0% |
| Villarreal -0.50 | 2.20 | 51.2% | 44.0% |
| Villarreal -0.25 | 1.92 | 51.2% | 44.0% |
| Villarreal +0.00 | 1.63 | 71.1% | 70.4% |
| Villarreal +0.25 | 1.48 | 69.7% | 70.4% |
| Villarreal +0.50 | 1.38 | 69.7% | 70.4% |
| Villarreal +0.75 | 1.27 | 69.7% | 70.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.36
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.36 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.36 | 76.0% | 77.7% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.30 | 76.0% | 77.7% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.63 | 71.1% | 70.4% | +0.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.48 | 69.7% | 70.4% | -0.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.38 | 69.7% | 70.4% | -0.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.27 | 69.7% | 70.4% | -0.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.41 | 61.2% | 56.0% | +5.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.98 | 60.0% | 56.0% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.74 | 60.0% | 56.0% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.55 | 60.0% | 56.0% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.92 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.20 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.58 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.30 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.81 | 40.2% | 29.6% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.20 | 40.2% | 29.6% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 4.05 | 40.2% | 29.6% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.73 | 32.5% | 22.3% | +10.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Sevilla vs Real Racing Club de Santander

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Sevilla -2.00 | 3.37 | 49.3% | 42.1% |
| Sevilla -1.75 | 2.67 | 49.3% | 42.1% |
| Sevilla -1.50 | 2.30 | 49.3% | 42.1% |
| Sevilla -1.25 | 2.04 | 49.3% | 42.1% |
| Sevilla -1.00 | 1.80 | 65.9% | 64.7% |
| Sevilla -0.75 | 1.62 | 65.9% | 64.7% |
| Sevilla -0.50 | 1.51 | 65.9% | 64.7% |
| Sevilla -0.25 | 1.36 | 65.9% | 64.7% |
| Sevilla +0.00 | 1.23 | 81.3% | 83.5% |
| Real Racing Club de Santander +0.00 | 4.55 | 46.2% | 35.3% |
| Real Racing Club de Santander +0.25 | 3.30 | 45.6% | 35.3% |
| Real Racing Club de Santander +0.50 | 2.71 | 45.6% | 35.3% |
| Real Racing Club de Santander +0.75 | 2.42 | 45.6% | 35.3% |
| Real Racing Club de Santander +1.00 | 2.13 | 61.8% | 57.9% |
| Real Racing Club de Santander +1.25 | 1.85 | 61.8% | 57.9% |
| Real Racing Club de Santander +1.50 | 1.68 | 61.8% | 57.9% |
| Real Racing Club de Santander +1.75 | 1.51 | 61.8% | 57.9% |
| Real Racing Club de Santander +2.00 | 1.35 | 75.4% | 75.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.23
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.23 (safe, fair price)
- **Master shortlist:** yes: rank 7 (safe), Asian Handicap Home +0.00 @ 1.23

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.23 | 81.3% | 83.5% | -2.2 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.35 | 75.4% | 75.5% | -0.1 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.62 | 65.9% | 64.7% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.80 | 65.9% | 64.7% | +1.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.36 | 65.9% | 64.7% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.51 | 65.9% | 64.7% | +1.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.13 | 61.8% | 57.9% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.85 | 61.8% | 57.9% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.68 | 61.8% | 57.9% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.51 | 61.8% | 57.9% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.25 | 2.04 | 49.3% | 42.1% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.30 | 49.3% | 42.1% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.67 | 49.3% | 42.1% | +7.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.37 | 49.3% | 42.1% | +7.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.55 | 46.2% | 35.3% | +10.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.30 | 45.6% | 35.3% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.71 | 45.6% | 35.3% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.42 | 45.6% | 35.3% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 7, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Sevilla -2.00 at 3.37 (Pinnacle): cagey no-loss **42.1%**, research no-loss 49.3%, cagey expected value +0.3%.


---

## 2026-12-19 — Valencia vs Espanyol

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Valencia -1.25 | 3.88 | 26.4% | 20.2% |
| Valencia -1.00 | 3.39 | 46.2% | 44.4% |
| Valencia -0.75 | 2.58 | 46.2% | 44.4% |
| Valencia -0.50 | 2.17 | 46.2% | 44.4% |
| Valencia -0.25 | 1.87 | 46.2% | 44.4% |
| Valencia +0.00 | 1.56 | 68.8% | 73.5% |
| Valencia +0.25 | 1.41 | 67.4% | 73.5% |
| Valencia +0.50 | 1.32 | 67.4% | 73.5% |
| Valencia +0.75 | 1.22 | 67.4% | 73.5% |
| Espanyol -0.75 | 4.66 | 42.9% | 26.5% |
| Espanyol -0.50 | 3.56 | 42.9% | 26.5% |
| Espanyol -0.25 | 3.08 | 42.9% | 26.5% |
| Espanyol +0.00 | 2.59 | 65.9% | 55.6% |
| Espanyol +0.25 | 2.04 | 64.5% | 55.6% |
| Espanyol +0.50 | 1.76 | 64.5% | 55.6% |
| Espanyol +0.75 | 1.55 | 64.5% | 55.6% |
| Espanyol +1.00 | 1.35 | 80.7% | 79.8% |
| Espanyol +1.25 | 1.29 | 80.7% | 79.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.35
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.35 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.35 | 80.7% | 79.8% | +0.9 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.29 | 80.7% | 79.8% | +0.9 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.32 | 67.4% | 73.5% | -6.0 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.22 | 67.4% | 73.5% | -6.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.56 | 68.8% | 73.5% | -4.7 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.41 | 67.4% | 73.5% | -6.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.59 | 65.9% | 55.6% | +10.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.04 | 64.5% | 55.6% | +9.0 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.76 | 64.5% | 55.6% | +9.0 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.55 | 64.5% | 55.6% | +9.0 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.87 | 46.2% | 44.4% | +1.8 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.17 | 46.2% | 44.4% | +1.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.58 | 46.2% | 44.4% | +1.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.39 | 46.2% | 44.4% | +1.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.08 | 42.9% | 26.5% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.56 | 42.9% | 26.5% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.66 | 42.9% | 26.5% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.88 | 26.4% | 20.2% | +6.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Alaves -0.75 | 2.00 | 52.9% | 55.1% |
| Elche +0.75 | 1.91 | 58.5% | 44.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -0.75 | 2.00 | 52.9% | 55.1% | -2.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.91 | 58.5% | 44.9% | +13.6 | research too optimistic | risky, fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Celta Vigo +0.50 | 1.85 | 55.6% | 52.7% |
| Atletico Madrid -0.50 | 2.06 | 55.9% | 47.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.50 | 1.85 | 55.6% | 52.7% | +3.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.50 | 2.06 | 55.9% | 47.3% | +8.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Deportivo La Coruna +2.00 | 1.97 | 75.9% | 61.2% |
| Real Madrid -2.00 | 1.92 | 50.0% | 61.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +2.00 | 1.97 | 75.9% | 61.2% | +14.7 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -2.00 | 1.92 | 50.0% | 61.1% | -11.1 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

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

## 2026-12-21 — Athletic Bilbao vs Real Betis

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Athletic Bilbao -0.50 | 1.96 | 53.8% | 49.6% |
| Real Betis +0.50 | 1.94 | 57.6% | 50.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.94 | 57.6% | 50.4% | +7.2 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 1.96 | 53.8% | 49.6% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
