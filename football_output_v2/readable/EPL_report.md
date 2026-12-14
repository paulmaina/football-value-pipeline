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

## 2026-12-14 — Hull City vs Tottenham Hotspur

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6S2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Hull City -0.50 | 4.50 | 45.6% | 20.8% |
| Hull City -0.25 | 3.92 | 45.6% | 20.8% |
| Hull City +0.00 | 3.35 | 70.6% | 48.1% |
| Hull City +0.25 | 2.43 | 70.3% | 48.1% |
| Hull City +0.50 | 2.04 | 70.3% | 48.1% |
| Hull City +0.75 | 1.78 | 70.3% | 48.1% |
| Hull City +1.00 | 1.54 | 86.6% | 73.4% |
| Hull City +1.25 | 1.43 | 86.6% | 73.4% |
| Hull City +1.50 | 1.35 | 86.6% | 73.4% |
| Tottenham Hotspur -1.50 | 3.43 | 17.7% | 26.6% |
| Tottenham Hotspur -1.25 | 3.03 | 17.7% | 26.6% |
| Tottenham Hotspur -1.00 | 2.64 | 37.0% | 51.9% |
| Tottenham Hotspur -0.75 | 2.14 | 37.0% | 51.9% |
| Tottenham Hotspur -0.50 | 1.89 | 37.0% | 51.9% |
| Tottenham Hotspur -0.25 | 1.62 | 37.0% | 51.9% |
| Tottenham Hotspur +0.00 | 1.37 | 62.7% | 79.2% |
| Tottenham Hotspur +0.25 | 1.29 | 62.4% | 79.2% |
| Tottenham Hotspur +0.50 | 1.24 | 62.4% | 79.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.50 @ 1.35
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.37 (safe, fair price)
- **Master shortlist:** yes: rank 3 (safe), Asian Handicap Away +0.00 @ 1.37

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.37 | 62.7% | 79.2% | -16.5 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.29 | 62.4% | 79.2% | -16.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.24 | 62.4% | 79.2% | -16.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.54 | 86.6% | 73.4% | +13.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.25 | 1.43 | 86.6% | 73.4% | +13.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.35 | 86.6% | 73.4% | +13.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.62 | 37.0% | 51.9% | -14.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.89 | 37.0% | 51.9% | -14.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.75 | 2.14 | 37.0% | 51.9% | -14.9 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 2.64 | 37.0% | 51.9% | -14.9 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.04 | 70.3% | 48.1% | +22.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 1.78 | 70.3% | 48.1% | +22.2 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 3.35 | 70.6% | 48.1% | +22.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.43 | 70.3% | 48.1% | +22.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.03 | 17.7% | 26.6% | -8.9 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 3.43 | 17.7% | 26.6% | -8.9 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 3.92 | 45.6% | 20.8% | +24.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 4.50 | 45.6% | 20.8% | +24.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
