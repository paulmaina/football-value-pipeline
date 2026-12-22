# Primeira Liga — football model report

Fixtures in this report: **2**.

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

## 2026-12-22 — Braga vs Academico de Viseu

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Braga -2.25 | 3.92 | 30.7% | 22.8% |
| Braga -2.00 | 3.50 | 47.8% | 42.1% |
| Braga -1.75 | 2.73 | 47.8% | 42.1% |
| Braga -1.50 | 2.32 | 47.8% | 42.1% |
| Braga -1.25 | 2.04 | 47.8% | 42.1% |
| Braga -1.00 | 1.74 | 65.8% | 67.5% |
| Braga -0.75 | 1.56 | 65.8% | 67.5% |
| Braga -0.50 | 1.44 | 65.8% | 67.5% |
| Braga -0.25 | 1.30 | 65.8% | 67.5% |
| Academico de Viseu +0.25 | 3.75 | 45.7% | 32.5% |
| Academico de Viseu +0.50 | 2.93 | 45.7% | 32.5% |
| Academico de Viseu +0.75 | 2.57 | 45.7% | 32.5% |
| Academico de Viseu +1.00 | 2.21 | 63.2% | 57.9% |
| Academico de Viseu +1.25 | 1.87 | 63.2% | 57.9% |
| Academico de Viseu +1.50 | 1.67 | 63.2% | 57.9% |
| Academico de Viseu +1.75 | 1.50 | 63.2% | 57.9% |
| Academico de Viseu +2.00 | 1.33 | 77.4% | 77.2% |
| Academico de Viseu +2.25 | 1.28 | 77.4% | 77.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.33
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.33 (safe, below fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Away +2.00 @ 1.33

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +2.00 | 1.33 | 77.4% | 77.2% | +0.2 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +2.25 | 1.28 | 77.4% | 77.2% | +0.2 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.30 | 65.8% | 67.5% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.44 | 65.8% | 67.5% | -1.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.56 | 65.8% | 67.5% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.74 | 65.8% | 67.5% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.21 | 63.2% | 57.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.87 | 63.2% | 57.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.67 | 63.2% | 57.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.50 | 63.2% | 57.9% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.04 | 47.8% | 42.1% | +5.7 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.32 | 47.8% | 42.1% | +5.7 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.73 | 47.8% | 42.1% | +5.7 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.50 | 47.8% | 42.1% | +5.7 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.75 | 45.7% | 32.5% | +13.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.93 | 45.7% | 32.5% | +13.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.57 | 45.7% | 32.5% | +13.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.92 | 30.7% | 22.8% | +7.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-22 — Sporting Lisbon vs Estoril

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Sporting Lisbon -3.00 | 3.55 | 51.9% | 38.8% |
| Sporting Lisbon -2.75 | 2.80 | 51.9% | 38.8% |
| Sporting Lisbon -2.50 | 2.39 | 51.9% | 38.8% |
| Sporting Lisbon -2.25 | 2.14 | 51.9% | 38.8% |
| Sporting Lisbon -2.00 | 1.90 | 67.1% | 61.7% |
| Sporting Lisbon -1.75 | 1.68 | 67.1% | 61.7% |
| Sporting Lisbon -1.50 | 1.56 | 67.1% | 61.7% |
| Sporting Lisbon -1.25 | 1.40 | 67.1% | 61.7% |
| Sporting Lisbon -1.00 | 1.25 | 80.9% | 83.0% |
| Estoril +1.00 | 4.19 | 44.2% | 38.3% |
| Estoril +1.25 | 3.04 | 44.2% | 38.3% |
| Estoril +1.50 | 2.51 | 44.2% | 38.3% |
| Estoril +1.75 | 2.24 | 44.2% | 38.3% |
| Estoril +2.00 | 1.99 | 59.4% | 61.2% |
| Estoril +2.25 | 1.75 | 59.4% | 61.2% |
| Estoril +2.50 | 1.61 | 59.4% | 61.2% |
| Estoril +2.75 | 1.46 | 59.4% | 61.2% |
| Estoril +3.00 | 1.31 | 72.4% | 78.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home -1.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.25 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home -1.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -1.00 | 1.25 | 80.9% | 83.0% | -2.1 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +3.00 | 1.31 | 72.4% | 78.1% | -5.6 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home -1.25 | 1.40 | 67.1% | 61.7% | +5.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.50 | 1.56 | 67.1% | 61.7% | +5.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 1.68 | 67.1% | 61.7% | +5.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.00 | 1.90 | 67.1% | 61.7% | +5.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.00 | 1.99 | 59.4% | 61.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +2.25 | 1.75 | 59.4% | 61.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +2.50 | 1.61 | 59.4% | 61.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +2.75 | 1.46 | 59.4% | 61.2% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -2.25 | 2.14 | 51.9% | 38.8% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 2.39 | 51.9% | 38.8% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.75 | 2.80 | 51.9% | 38.8% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 3.55 | 51.9% | 38.8% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.00 | 4.19 | 44.2% | 38.3% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 3.04 | 44.2% | 38.3% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.51 | 44.2% | 38.3% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 2.24 | 44.2% | 38.3% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
