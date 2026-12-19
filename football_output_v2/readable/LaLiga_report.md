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
| Barcelona -3.50 | 3.10 | 32.1% | 31.2% |
| Barcelona -3.25 | 2.82 | 32.1% | 31.2% |
| Barcelona -3.00 | 2.54 | 46.8% | 49.0% |
| Barcelona -2.75 | 2.20 | 46.8% | 49.0% |
| Barcelona -2.50 | 1.98 | 46.8% | 49.0% |
| Barcelona -2.25 | 1.77 | 46.8% | 49.0% |
| Barcelona -2.00 | 1.56 | 62.4% | 69.5% |
| Barcelona -1.75 | 1.47 | 62.4% | 69.5% |
| Barcelona -1.50 | 1.39 | 62.4% | 69.5% |
| Real Sociedad +1.50 | 3.03 | 49.2% | 30.5% |
| Real Sociedad +1.75 | 2.74 | 49.2% | 30.5% |
| Real Sociedad +2.00 | 2.45 | 64.0% | 51.0% |
| Real Sociedad +2.25 | 2.11 | 64.0% | 51.0% |
| Real Sociedad +2.50 | 1.91 | 64.0% | 51.0% |
| Real Sociedad +2.75 | 1.71 | 64.0% | 51.0% |
| Real Sociedad +3.00 | 1.53 | 76.3% | 68.8% |
| Real Sociedad +3.25 | 1.44 | 76.3% | 68.8% |
| Real Sociedad +3.50 | 1.38 | 76.3% | 68.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.00 @ 1.53
- **Cagey tier:** yes: Asian Handicap Home -1.50 @ 1.39 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -1.50 | 1.39 | 62.4% | 69.5% | -7.2 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.75 | 1.47 | 62.4% | 69.5% | -7.2 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.00 | 1.56 | 62.4% | 69.5% | -7.2 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.00 | 1.53 | 76.3% | 68.8% | +7.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.25 | 1.44 | 76.3% | 68.8% | +7.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.50 | 1.38 | 76.3% | 68.8% | +7.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +2.00 | 2.45 | 64.0% | 51.0% | +13.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.25 | 2.11 | 64.0% | 51.0% | +13.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.50 | 1.91 | 64.0% | 51.0% | +13.0 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +2.75 | 1.71 | 64.0% | 51.0% | +13.0 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.25 | 1.77 | 46.8% | 49.0% | -2.2 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.50 | 1.98 | 46.8% | 49.0% | -2.2 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.75 | 2.20 | 46.8% | 49.0% | -2.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 2.54 | 46.8% | 49.0% | -2.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.25 | 2.82 | 32.1% | 31.2% | +1.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.50 | 3.10 | 32.1% | 31.2% | +1.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 3.03 | 49.2% | 30.5% | +18.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 2.74 | 49.2% | 30.5% | +18.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| CA Osasuna -0.75 | 4.14 | 40.2% | 28.9% |
| CA Osasuna -0.50 | 3.27 | 40.2% | 28.9% |
| CA Osasuna -0.25 | 2.86 | 40.2% | 28.9% |
| CA Osasuna +0.00 | 2.43 | 61.2% | 56.0% |
| CA Osasuna +0.25 | 1.99 | 60.0% | 56.0% |
| CA Osasuna +0.50 | 1.74 | 60.0% | 56.0% |
| CA Osasuna +0.75 | 1.56 | 60.0% | 56.0% |
| CA Osasuna +1.00 | 1.37 | 76.0% | 76.8% |
| CA Osasuna +1.25 | 1.31 | 76.0% | 76.8% |
| Villarreal -1.25 | 3.69 | 32.5% | 23.2% |
| Villarreal -1.00 | 3.27 | 51.2% | 44.0% |
| Villarreal -0.75 | 2.57 | 51.2% | 44.0% |
| Villarreal -0.50 | 2.20 | 51.2% | 44.0% |
| Villarreal -0.25 | 1.92 | 51.2% | 44.0% |
| Villarreal +0.00 | 1.62 | 71.1% | 71.1% |
| Villarreal +0.25 | 1.47 | 69.7% | 71.1% |
| Villarreal +0.50 | 1.37 | 69.7% | 71.1% |
| Villarreal +0.75 | 1.26 | 69.7% | 71.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.37
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.37 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.37 | 76.0% | 76.8% | -0.8 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.31 | 76.0% | 76.8% | -0.8 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.62 | 71.1% | 71.1% | +0.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.47 | 69.7% | 71.1% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.37 | 69.7% | 71.1% | -1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.26 | 69.7% | 71.1% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.43 | 61.2% | 56.0% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.99 | 60.0% | 56.0% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.74 | 60.0% | 56.0% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.56 | 60.0% | 56.0% | +4.1 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.92 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.20 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.57 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.27 | 51.2% | 44.0% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.86 | 40.2% | 28.9% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.27 | 40.2% | 28.9% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 4.14 | 40.2% | 28.9% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.69 | 32.5% | 23.2% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Sevilla -2.25 | 3.36 | 33.3% | 27.3% |
| Sevilla -2.00 | 3.00 | 49.3% | 45.7% |
| Sevilla -1.75 | 2.46 | 49.3% | 45.7% |
| Sevilla -1.50 | 2.13 | 49.3% | 45.7% |
| Sevilla -1.25 | 1.92 | 49.3% | 45.7% |
| Sevilla -1.00 | 1.67 | 65.9% | 67.7% |
| Sevilla -0.75 | 1.53 | 65.9% | 67.7% |
| Sevilla -0.50 | 1.44 | 65.9% | 67.7% |
| Sevilla -0.25 | 1.31 | 65.9% | 67.7% |
| Real Racing Club de Santander +0.25 | 3.70 | 45.6% | 32.3% |
| Real Racing Club de Santander +0.50 | 2.94 | 45.6% | 32.3% |
| Real Racing Club de Santander +0.75 | 2.64 | 45.6% | 32.3% |
| Real Racing Club de Santander +1.00 | 2.32 | 61.8% | 54.3% |
| Real Racing Club de Santander +1.25 | 1.99 | 61.8% | 54.3% |
| Real Racing Club de Santander +1.50 | 1.78 | 61.8% | 54.3% |
| Real Racing Club de Santander +1.75 | 1.60 | 61.8% | 54.3% |
| Real Racing Club de Santander +2.00 | 1.42 | 75.4% | 72.7% |
| Real Racing Club de Santander +2.25 | 1.35 | 75.4% | 72.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.42
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.42 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.00 | 1.42 | 75.4% | 72.7% | +2.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| **best** Asian Handicap Away +2.25 | 1.35 | 75.4% | 72.7% | +2.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.53 | 65.9% | 67.7% | -1.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.67 | 65.9% | 67.7% | -1.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.31 | 65.9% | 67.7% | -1.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.44 | 65.9% | 67.7% | -1.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.32 | 61.8% | 54.3% | +7.4 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.99 | 61.8% | 54.3% | +7.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.78 | 61.8% | 54.3% | +7.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.60 | 61.8% | 54.3% | +7.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.92 | 49.3% | 45.7% | +3.6 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Home -1.50 | 2.13 | 49.3% | 45.7% | +3.6 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.46 | 49.3% | 45.7% | +3.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.00 | 49.3% | 45.7% | +3.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.70 | 45.6% | 32.3% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.94 | 45.6% | 32.3% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.64 | 45.6% | 32.3% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.36 | 33.3% | 27.3% | +6.0 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Sevilla -2.00 at 3.00 (Pinnacle): cagey no-loss **45.7%**, research no-loss 49.3%, cagey expected value +0.3%.


---

## 2026-12-19 — Valencia vs Espanyol

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Valencia -1.25 | 3.94 | 26.4% | 20.0% |
| Valencia -1.00 | 3.46 | 46.2% | 43.8% |
| Valencia -0.75 | 2.62 | 46.2% | 43.8% |
| Valencia -0.50 | 2.20 | 46.2% | 43.8% |
| Valencia -0.25 | 1.89 | 46.2% | 43.8% |
| Valencia +0.00 | 1.57 | 68.8% | 73.3% |
| Valencia +0.25 | 1.42 | 67.4% | 73.3% |
| Valencia +0.50 | 1.33 | 67.4% | 73.3% |
| Valencia +0.75 | 1.22 | 67.4% | 73.3% |
| Espanyol -0.75 | 4.63 | 42.9% | 26.7% |
| Espanyol -0.50 | 3.53 | 42.9% | 26.7% |
| Espanyol -0.25 | 3.05 | 42.9% | 26.7% |
| Espanyol +0.00 | 2.55 | 65.9% | 56.2% |
| Espanyol +0.25 | 2.01 | 64.5% | 56.2% |
| Espanyol +0.50 | 1.74 | 64.5% | 56.2% |
| Espanyol +0.75 | 1.54 | 64.5% | 56.2% |
| Espanyol +1.00 | 1.34 | 80.7% | 80.0% |
| Espanyol +1.25 | 1.28 | 80.7% | 80.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.34 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.34 | 80.7% | 80.0% | +0.7 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.28 | 80.7% | 80.0% | +0.7 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.57 | 68.8% | 73.3% | -4.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.42 | 67.4% | 73.3% | -5.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.33 | 67.4% | 73.3% | -5.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.22 | 67.4% | 73.3% | -5.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.55 | 65.9% | 56.2% | +9.7 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.01 | 64.5% | 56.2% | +8.4 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.74 | 64.5% | 56.2% | +8.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.54 | 64.5% | 56.2% | +8.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.89 | 46.2% | 43.8% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.20 | 46.2% | 43.8% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.62 | 46.2% | 43.8% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.46 | 46.2% | 43.8% | +2.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.05 | 42.9% | 26.7% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.53 | 42.9% | 26.7% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.63 | 42.9% | 26.7% | +16.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.94 | 26.4% | 20.0% | +6.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Alaves -0.75 | 2.01 | 52.9% | 54.7% |
| Elche +0.75 | 1.90 | 58.5% | 45.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 2.01 | 52.9% | 54.7% | -1.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| **best** Asian Handicap Away +0.75 | 1.90 | 58.5% | 45.3% | +13.2 | research too optimistic | risky, fair price | research too optimistic | eligible |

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
| Celta Vigo +0.25 | 2.09 | 55.6% | 54.3% |
| Atletico Madrid -0.25 | 1.82 | 55.9% | 45.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.25 | 2.09 | 55.6% | 54.3% | +1.4 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| **best** Asian Handicap Away -0.25 | 1.82 | 55.9% | 45.7% | +10.1 | research too optimistic | risky, below fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (risky fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Deportivo La Coruna +2.00 | 1.96 | 75.9% | 60.9% |
| Real Madrid -2.00 | 1.93 | 50.0% | 61.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -2.00 | 1.93 | 50.0% | 61.0% | -11.0 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +2.00 | 1.96 | 75.9% | 60.9% | +15.0 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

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
| Getafe -0.25 | 2.13 | 47.1% | 38.3% |
| Levante +0.25 | 1.80 | 63.7% | 61.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.80 | 63.7% | 61.7% | +2.0 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 2.13 | 47.1% | 38.3% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Rayo Vallecano -1.00 | 2.00 | 63.6% | 61.6% |
| Malaga +1.00 | 1.91 | 65.8% | 63.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.91 | 65.8% | 63.6% | +2.1 | both agree (gap within ±4 points) | in between, fair price | both agree | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.00 | 2.00 | 63.6% | 61.6% | +2.1 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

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
