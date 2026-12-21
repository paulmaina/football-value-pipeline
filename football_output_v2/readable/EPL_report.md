# Premier League — football model report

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

## 2026-12-21 — Chelsea vs Aston Villa

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Chelsea -1.50 | 3.73 | 34.8% | 25.9% |
| Chelsea -1.25 | 3.34 | 34.8% | 25.9% |
| Chelsea -1.00 | 2.98 | 51.8% | 46.6% |
| Chelsea -0.75 | 2.40 | 51.8% | 46.6% |
| Chelsea -0.50 | 2.09 | 51.8% | 46.6% |
| Chelsea -0.25 | 1.81 | 51.8% | 46.6% |
| Chelsea +0.00 | 1.55 | 69.6% | 72.5% |
| Chelsea +0.25 | 1.43 | 68.2% | 72.5% |
| Chelsea +0.50 | 1.35 | 68.2% | 72.5% |
| Aston Villa -0.50 | 3.46 | 42.0% | 27.5% |
| Aston Villa -0.25 | 3.03 | 42.0% | 27.5% |
| Aston Villa +0.00 | 2.61 | 60.7% | 53.4% |
| Aston Villa +0.25 | 2.10 | 59.5% | 53.4% |
| Aston Villa +0.50 | 1.85 | 59.5% | 53.4% |
| Aston Villa +0.75 | 1.64 | 59.5% | 53.4% |
| Aston Villa +1.00 | 1.45 | 74.2% | 74.1% |
| Aston Villa +1.25 | 1.36 | 74.2% | 74.1% |
| Aston Villa +1.50 | 1.31 | 74.2% | 74.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.45
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.45 (in between, fair price)
- **Master shortlist:** yes: rank 3 (fill), Asian Handicap Away +1.00 @ 1.45

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.45 | 74.2% | 74.1% | +0.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.36 | 74.2% | 74.1% | +0.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.31 | 74.2% | 74.1% | +0.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.55 | 69.6% | 72.5% | -2.9 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.43 | 68.2% | 72.5% | -4.3 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.35 | 68.2% | 72.5% | -4.3 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.61 | 60.7% | 53.4% | +7.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.10 | 59.5% | 53.4% | +6.1 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.85 | 59.5% | 53.4% | +6.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.64 | 59.5% | 53.4% | +6.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 2.40 | 51.8% | 46.6% | +5.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.98 | 51.8% | 46.6% | +5.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.81 | 51.8% | 46.6% | +5.2 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.09 | 51.8% | 46.6% | +5.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.03 | 42.0% | 27.5% | +14.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.46 | 42.0% | 27.5% | +14.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.34 | 34.8% | 25.9% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.73 | 34.8% | 25.9% | +8.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, fill). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
