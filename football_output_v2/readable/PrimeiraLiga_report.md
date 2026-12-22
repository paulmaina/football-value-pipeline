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
| Braga -2.25 | 3.99 | 30.8% | 22.5% |
| Braga -2.00 | 3.57 | 47.8% | 41.7% |
| Braga -1.75 | 2.78 | 47.8% | 41.7% |
| Braga -1.50 | 2.35 | 47.8% | 41.7% |
| Braga -1.25 | 2.06 | 47.8% | 41.7% |
| Braga -1.00 | 1.75 | 65.8% | 67.2% |
| Braga -0.75 | 1.56 | 65.8% | 67.2% |
| Braga -0.50 | 1.45 | 65.8% | 67.2% |
| Braga -0.25 | 1.30 | 65.8% | 67.2% |
| Academico de Viseu +0.25 | 3.71 | 45.7% | 32.8% |
| Academico de Viseu +0.50 | 2.90 | 45.7% | 32.8% |
| Academico de Viseu +0.75 | 2.55 | 45.7% | 32.8% |
| Academico de Viseu +1.00 | 2.18 | 63.2% | 58.3% |
| Academico de Viseu +1.25 | 1.85 | 63.2% | 58.3% |
| Academico de Viseu +1.50 | 1.66 | 63.2% | 58.3% |
| Academico de Viseu +1.75 | 1.49 | 63.2% | 58.3% |
| Academico de Viseu +2.00 | 1.32 | 77.4% | 77.5% |
| Academico de Viseu +2.25 | 1.27 | 77.4% | 77.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.32
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.32 (safe, below fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Away +2.00 @ 1.32

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +2.00 | 1.32 | 77.4% | 77.5% | -0.1 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +2.25 | 1.27 | 77.4% | 77.5% | -0.1 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.30 | 65.8% | 67.2% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.45 | 65.8% | 67.2% | -1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.56 | 65.8% | 67.2% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.75 | 65.8% | 67.2% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.18 | 63.2% | 58.3% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.85 | 63.2% | 58.3% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.66 | 63.2% | 58.3% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.49 | 63.2% | 58.3% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 2.78 | 47.8% | 41.7% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.57 | 47.8% | 41.7% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.06 | 47.8% | 41.7% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.35 | 47.8% | 41.7% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.71 | 45.7% | 32.8% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.90 | 45.7% | 32.8% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.55 | 45.7% | 32.8% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.99 | 30.8% | 22.5% | +8.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Sporting Lisbon -3.00 | 3.50 | 51.9% | 40.3% |
| Sporting Lisbon -2.75 | 2.75 | 51.9% | 40.3% |
| Sporting Lisbon -2.50 | 2.35 | 51.9% | 40.3% |
| Sporting Lisbon -2.25 | 2.09 | 51.9% | 40.3% |
| Sporting Lisbon -2.00 | 1.85 | 67.1% | 62.9% |
| Sporting Lisbon -1.75 | 1.65 | 67.1% | 62.9% |
| Sporting Lisbon -1.50 | 1.54 | 67.1% | 62.9% |
| Sporting Lisbon -1.25 | 1.38 | 67.1% | 62.9% |
| Sporting Lisbon -1.00 | 1.23 | 80.9% | 83.4% |
| Estoril +1.00 | 4.32 | 44.2% | 37.1% |
| Estoril +1.25 | 3.13 | 44.2% | 37.1% |
| Estoril +1.50 | 2.58 | 44.2% | 37.1% |
| Estoril +1.75 | 2.30 | 44.2% | 37.1% |
| Estoril +2.00 | 2.04 | 59.4% | 59.7% |
| Estoril +2.25 | 1.78 | 59.4% | 59.7% |
| Estoril +2.50 | 1.63 | 59.4% | 59.7% |
| Estoril +2.75 | 1.47 | 59.4% | 59.7% |
| Estoril +3.00 | 1.32 | 72.4% | 76.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home -1.00 @ 1.23
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.23 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home -1.00 @ 1.23

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -1.00 | 1.23 | 80.9% | 83.4% | -2.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +3.00 | 1.32 | 72.4% | 76.8% | -4.4 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home -1.25 | 1.38 | 67.1% | 62.9% | +4.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.50 | 1.54 | 67.1% | 62.9% | +4.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 1.65 | 67.1% | 62.9% | +4.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.00 | 1.85 | 67.1% | 62.9% | +4.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.00 | 2.04 | 59.4% | 59.7% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.25 | 1.78 | 59.4% | 59.7% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +2.50 | 1.63 | 59.4% | 59.7% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +2.75 | 1.47 | 59.4% | 59.7% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -2.25 | 2.09 | 51.9% | 40.3% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 2.35 | 51.9% | 40.3% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.75 | 2.75 | 51.9% | 40.3% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 3.50 | 51.9% | 40.3% | +11.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.00 | 4.32 | 44.2% | 37.1% | +7.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 3.13 | 44.2% | 37.1% | +7.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.58 | 44.2% | 37.1% | +7.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 2.30 | 44.2% | 37.1% | +7.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
