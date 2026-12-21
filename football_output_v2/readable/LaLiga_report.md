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

## 2026-12-21 — Athletic Bilbao vs Real Betis

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Athletic Bilbao -1.50 | 3.39 | 34.8% | 28.8% |
| Athletic Bilbao -1.25 | 3.04 | 34.8% | 28.8% |
| Athletic Bilbao -1.00 | 2.69 | 53.9% | 49.5% |
| Athletic Bilbao -0.75 | 2.23 | 53.9% | 49.5% |
| Athletic Bilbao -0.50 | 1.97 | 53.9% | 49.5% |
| Athletic Bilbao -0.25 | 1.71 | 53.9% | 49.5% |
| Athletic Bilbao +0.00 | 1.48 | 73.6% | 74.7% |
| Athletic Bilbao +0.25 | 1.37 | 72.1% | 74.7% |
| Athletic Bilbao +0.50 | 1.31 | 72.1% | 74.7% |
| Real Betis -0.50 | 3.75 | 37.3% | 25.3% |
| Real Betis -0.25 | 3.30 | 37.3% | 25.3% |
| Real Betis +0.00 | 2.86 | 58.7% | 50.5% |
| Real Betis +0.25 | 2.25 | 57.6% | 50.5% |
| Real Betis +0.50 | 1.95 | 57.6% | 50.5% |
| Real Betis +0.75 | 1.73 | 57.6% | 50.5% |
| Real Betis +1.00 | 1.53 | 74.1% | 71.2% |
| Real Betis +1.25 | 1.42 | 74.1% | 71.2% |
| Real Betis +1.50 | 1.36 | 74.1% | 71.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.25 @ 1.42
- **Cagey tier:** yes: Asian Handicap Home +0.50 @ 1.31 (in between, fair price)
- **Master shortlist:** yes: rank 2 (fill), Asian Handicap Home +0.50 @ 1.31

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.50 | 1.31 | 72.1% | 74.7% | -2.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.48 | 73.6% | 74.7% | -1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.37 | 72.1% | 74.7% | -2.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.53 | 74.1% | 71.2% | +2.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.42 | 74.1% | 71.2% | +2.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.36 | 74.1% | 71.2% | +2.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.86 | 58.7% | 50.5% | +8.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.25 | 57.6% | 50.5% | +7.1 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.95 | 57.6% | 50.5% | +7.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.73 | 57.6% | 50.5% | +7.1 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.71 | 53.9% | 49.5% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.97 | 53.9% | 49.5% | +4.3 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 2.23 | 53.9% | 49.5% | +4.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.69 | 53.9% | 49.5% | +4.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.04 | 34.8% | 28.8% | +6.0 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.39 | 34.8% | 28.8% | +6.0 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.30 | 37.3% | 25.3% | +12.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.75 | 37.3% | 25.3% | +12.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, fill). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
