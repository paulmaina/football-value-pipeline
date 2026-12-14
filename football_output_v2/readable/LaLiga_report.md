# La Liga — football model report

Fixtures in this report: **1**.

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

## 2026-12-14 — Espanyol vs Celta Vigo

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6S2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Espanyol -1.00 | 4.83 | 39.5% | 35.4% |
| Espanyol -0.75 | 3.36 | 39.5% | 35.4% |
| Espanyol -0.50 | 2.71 | 39.5% | 35.4% |
| Espanyol -0.25 | 2.31 | 39.5% | 35.4% |
| Espanyol +0.00 | 1.90 | 64.8% | 67.0% |
| Espanyol +0.25 | 1.61 | 64.5% | 67.0% |
| Espanyol +0.50 | 1.47 | 64.5% | 67.0% |
| Espanyol +0.75 | 1.32 | 64.5% | 67.0% |
| Espanyol +1.00 | 1.19 | 82.6% | 86.4% |
| Celta Vigo -1.00 | 5.38 | 43.3% | 33.0% |
| Celta Vigo -0.75 | 3.64 | 43.3% | 33.0% |
| Celta Vigo -0.50 | 2.90 | 43.3% | 33.0% |
| Celta Vigo -0.25 | 2.47 | 43.3% | 33.0% |
| Celta Vigo +0.00 | 2.03 | 68.3% | 64.6% |
| Celta Vigo +0.25 | 1.69 | 68.1% | 64.6% |
| Celta Vigo +0.50 | 1.52 | 68.1% | 64.6% |
| Celta Vigo +0.75 | 1.36 | 68.1% | 64.6% |
| Celta Vigo +1.00 | 1.22 | 85.0% | 85.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.22
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.22 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Away +1.00 @ 1.22

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.00 | 1.19 | 82.6% | 86.4% | -3.8 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| **best** Asian Handicap Away +1.00 | 1.22 | 85.0% | 85.0% | -0.0 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 1.90 | 64.8% | 67.0% | -2.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.61 | 64.5% | 67.0% | -2.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.47 | 64.5% | 67.0% | -2.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.32 | 64.5% | 67.0% | -2.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.03 | 68.3% | 64.6% | +3.7 | both agree (gap within ±4 points) | in between, fair price | both agree | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.69 | 68.1% | 64.6% | +3.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.50 | 1.52 | 68.1% | 64.6% | +3.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.75 | 1.36 | 68.1% | 64.6% | +3.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home -0.25 | 2.31 | 39.5% | 35.4% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.71 | 39.5% | 35.4% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.36 | 39.5% | 35.4% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.83 | 39.5% | 35.4% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.47 | 43.3% | 33.0% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.90 | 43.3% | 33.0% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.64 | 43.3% | 33.0% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 5.38 | 43.3% | 33.0% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
