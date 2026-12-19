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
| Barcelona -3.50 | 3.22 | 32.1% | 30.7% |
| Barcelona -3.25 | 2.93 | 32.1% | 30.7% |
| Barcelona -3.00 | 2.64 | 46.8% | 48.6% |
| Barcelona -2.75 | 2.26 | 46.8% | 48.6% |
| Barcelona -2.50 | 2.03 | 46.8% | 48.6% |
| Barcelona -2.25 | 1.81 | 46.8% | 48.6% |
| Barcelona -2.00 | 1.60 | 62.4% | 68.9% |
| Barcelona -1.75 | 1.49 | 62.4% | 68.9% |
| Barcelona -1.50 | 1.41 | 62.4% | 68.9% |
| Real Sociedad +1.50 | 2.97 | 49.2% | 31.1% |
| Real Sociedad +1.75 | 2.68 | 49.2% | 31.1% |
| Real Sociedad +2.00 | 2.39 | 64.0% | 51.4% |
| Real Sociedad +2.25 | 2.07 | 64.0% | 51.4% |
| Real Sociedad +2.50 | 1.88 | 64.0% | 51.4% |
| Real Sociedad +2.75 | 1.69 | 64.0% | 51.4% |
| Real Sociedad +3.00 | 1.51 | 76.3% | 69.3% |
| Real Sociedad +3.25 | 1.42 | 76.3% | 69.3% |
| Real Sociedad +3.50 | 1.37 | 76.3% | 69.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.00 @ 1.51
- **Cagey tier:** yes: Asian Handicap Away +3.00 @ 1.51 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +3.00 | 1.51 | 76.3% | 69.3% | +7.0 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.25 | 1.42 | 76.3% | 69.3% | +7.0 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +3.50 | 1.37 | 76.3% | 69.3% | +7.0 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.50 | 1.41 | 62.4% | 68.9% | -6.6 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.75 | 1.49 | 62.4% | 68.9% | -6.6 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.00 | 1.60 | 62.4% | 68.9% | -6.6 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +2.00 | 2.39 | 64.0% | 51.4% | +12.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.25 | 2.07 | 64.0% | 51.4% | +12.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.50 | 1.88 | 64.0% | 51.4% | +12.6 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +2.75 | 1.69 | 64.0% | 51.4% | +12.6 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.75 | 2.26 | 46.8% | 48.6% | -1.8 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 2.64 | 46.8% | 48.6% | -1.8 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 1.81 | 46.8% | 48.6% | -1.8 | both agree (gap within ±4 points) | risky, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.50 | 2.03 | 46.8% | 48.6% | -1.8 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.97 | 49.2% | 31.1% | +18.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 2.68 | 49.2% | 31.1% | +18.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.25 | 2.93 | 32.1% | 30.7% | +1.4 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.50 | 3.22 | 32.1% | 30.7% | +1.4 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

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
| CA Osasuna -0.75 | 4.33 | 40.2% | 28.0% |
| CA Osasuna -0.50 | 3.40 | 40.2% | 28.0% |
| CA Osasuna -0.25 | 2.98 | 40.2% | 28.0% |
| CA Osasuna +0.00 | 2.54 | 61.2% | 54.9% |
| CA Osasuna +0.25 | 2.05 | 60.0% | 54.9% |
| CA Osasuna +0.50 | 1.79 | 60.0% | 54.9% |
| CA Osasuna +0.75 | 1.59 | 60.0% | 54.9% |
| CA Osasuna +1.00 | 1.40 | 76.0% | 75.9% |
| CA Osasuna +1.25 | 1.33 | 76.0% | 75.9% |
| Villarreal -1.25 | 3.57 | 32.5% | 24.1% |
| Villarreal -1.00 | 3.16 | 51.2% | 45.1% |
| Villarreal -0.75 | 2.50 | 51.2% | 45.1% |
| Villarreal -0.50 | 2.15 | 51.2% | 45.1% |
| Villarreal -0.25 | 1.88 | 51.2% | 45.1% |
| Villarreal +0.00 | 1.58 | 71.1% | 72.0% |
| Villarreal +0.25 | 1.45 | 69.7% | 72.0% |
| Villarreal +0.50 | 1.36 | 69.7% | 72.0% |
| Villarreal +0.75 | 1.25 | 69.7% | 72.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.40
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.40 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.40 | 76.0% | 75.9% | +0.1 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.33 | 76.0% | 75.9% | +0.1 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.58 | 71.1% | 72.0% | -0.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.45 | 69.7% | 72.0% | -2.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.36 | 69.7% | 72.0% | -2.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.25 | 69.7% | 72.0% | -2.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.54 | 61.2% | 54.9% | +6.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.05 | 60.0% | 54.9% | +5.1 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 1.79 | 60.0% | 54.9% | +5.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.59 | 60.0% | 54.9% | +5.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.88 | 51.2% | 45.1% | +6.1 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.15 | 51.2% | 45.1% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.50 | 51.2% | 45.1% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.16 | 51.2% | 45.1% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 4.33 | 40.2% | 28.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.98 | 40.2% | 28.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.40 | 40.2% | 28.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.57 | 32.5% | 24.1% | +8.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Sevilla -2.25 | 3.43 | 33.3% | 26.5% |
| Sevilla -2.00 | 3.06 | 49.3% | 45.1% |
| Sevilla -1.75 | 2.49 | 49.3% | 45.1% |
| Sevilla -1.50 | 2.16 | 49.3% | 45.1% |
| Sevilla -1.25 | 1.93 | 49.3% | 45.1% |
| Sevilla -1.00 | 1.68 | 65.9% | 67.7% |
| Sevilla -0.75 | 1.54 | 65.9% | 67.7% |
| Sevilla -0.50 | 1.44 | 65.9% | 67.7% |
| Sevilla -0.25 | 1.31 | 65.9% | 67.7% |
| Real Racing Club de Santander +0.25 | 3.74 | 45.6% | 32.3% |
| Real Racing Club de Santander +0.50 | 2.96 | 45.6% | 32.3% |
| Real Racing Club de Santander +0.75 | 2.65 | 45.6% | 32.3% |
| Real Racing Club de Santander +1.00 | 2.32 | 61.8% | 54.9% |
| Real Racing Club de Santander +1.25 | 1.99 | 61.8% | 54.9% |
| Real Racing Club de Santander +1.50 | 1.78 | 61.8% | 54.9% |
| Real Racing Club de Santander +1.75 | 1.60 | 61.8% | 54.9% |
| Real Racing Club de Santander +2.00 | 1.42 | 75.4% | 73.5% |
| Real Racing Club de Santander +2.25 | 1.35 | 75.4% | 73.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.42
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.42 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.00 | 1.42 | 75.4% | 73.5% | +1.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| **best** Asian Handicap Away +2.25 | 1.35 | 75.4% | 73.5% | +1.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.31 | 65.9% | 67.7% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.44 | 65.9% | 67.7% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.54 | 65.9% | 67.7% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.68 | 65.9% | 67.7% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.32 | 61.8% | 54.9% | +6.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.99 | 61.8% | 54.9% | +6.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.78 | 61.8% | 54.9% | +6.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.60 | 61.8% | 54.9% | +6.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.93 | 49.3% | 45.1% | +4.2 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.50 | 2.16 | 49.3% | 45.1% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.49 | 49.3% | 45.1% | +4.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.06 | 49.3% | 45.1% | +4.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.74 | 45.6% | 32.3% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.96 | 45.6% | 32.3% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.65 | 45.6% | 32.3% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.43 | 33.3% | 26.5% | +6.8 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Sevilla -2.25 at 3.43 (Pinnacle): cagey no-loss **26.5%**, research no-loss 33.3%, cagey expected value +0.1%.


---

## 2026-12-19 — Valencia vs Espanyol

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Valencia -1.25 | 4.03 | 26.4% | 19.6% |
| Valencia -1.00 | 3.53 | 46.2% | 43.4% |
| Valencia -0.75 | 2.67 | 46.2% | 43.4% |
| Valencia -0.50 | 2.24 | 46.2% | 43.4% |
| Valencia -0.25 | 1.93 | 46.2% | 43.4% |
| Valencia +0.00 | 1.59 | 68.8% | 72.9% |
| Valencia +0.25 | 1.43 | 67.4% | 72.9% |
| Valencia +0.50 | 1.34 | 67.4% | 72.9% |
| Valencia +0.75 | 1.23 | 67.4% | 72.9% |
| Espanyol -0.75 | 4.59 | 42.9% | 27.1% |
| Espanyol -0.50 | 3.51 | 42.9% | 27.1% |
| Espanyol -0.25 | 3.03 | 42.9% | 27.1% |
| Espanyol +0.00 | 2.53 | 65.9% | 56.6% |
| Espanyol +0.25 | 2.00 | 64.5% | 56.6% |
| Espanyol +0.50 | 1.73 | 64.5% | 56.6% |
| Espanyol +0.75 | 1.53 | 64.5% | 56.6% |
| Espanyol +1.00 | 1.34 | 80.7% | 80.4% |
| Espanyol +1.25 | 1.28 | 80.7% | 80.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.34 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.34 | 80.7% | 80.4% | +0.4 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.28 | 80.7% | 80.4% | +0.4 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.59 | 68.8% | 72.9% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.43 | 67.4% | 72.9% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.34 | 67.4% | 72.9% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.23 | 67.4% | 72.9% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.53 | 65.9% | 56.6% | +9.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.00 | 64.5% | 56.6% | +7.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.50 | 1.73 | 64.5% | 56.6% | +7.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.53 | 64.5% | 56.6% | +7.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.93 | 46.2% | 43.4% | +2.8 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.24 | 46.2% | 43.4% | +2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.67 | 46.2% | 43.4% | +2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.53 | 46.2% | 43.4% | +2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.03 | 42.9% | 27.1% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.51 | 42.9% | 27.1% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.59 | 42.9% | 27.1% | +15.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.03 | 26.4% | 19.6% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Alaves -0.75 | 2.02 | 52.9% | 54.5% |
| Elche +0.75 | 1.89 | 58.5% | 45.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 2.02 | 52.9% | 54.5% | -1.6 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| **best** Asian Handicap Away +0.75 | 1.89 | 58.5% | 45.5% | +13.0 | research too optimistic | risky, fair price | research too optimistic | eligible |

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
