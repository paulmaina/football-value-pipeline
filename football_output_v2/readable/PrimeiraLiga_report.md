# Primeira Liga — football model report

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

## 2026-12-14 — Benfica vs Braga

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6S2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Benfica -2.25 | 3.38 | 26.3% | 27.0% |
| Benfica -2.00 | 3.01 | 44.9% | 46.5% |
| Benfica -1.75 | 2.45 | 44.9% | 46.5% |
| Benfica -1.50 | 2.13 | 44.9% | 46.5% |
| Benfica -1.25 | 1.88 | 44.9% | 46.5% |
| Benfica -1.00 | 1.61 | 65.7% | 70.5% |
| Benfica -0.75 | 1.47 | 65.7% | 70.5% |
| Benfica -0.50 | 1.38 | 65.7% | 70.5% |
| Benfica -0.25 | 1.27 | 65.7% | 70.5% |
| Braga +0.25 | 4.08 | 42.0% | 29.5% |
| Braga +0.50 | 3.19 | 42.0% | 29.5% |
| Braga +0.75 | 2.83 | 42.0% | 29.5% |
| Braga +1.00 | 2.45 | 63.1% | 53.5% |
| Braga +1.25 | 2.03 | 63.1% | 53.5% |
| Braga +1.50 | 1.79 | 63.1% | 53.5% |
| Braga +1.75 | 1.61 | 63.1% | 53.5% |
| Braga +2.00 | 1.42 | 79.6% | 73.0% |
| Braga +2.25 | 1.35 | 79.6% | 73.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.42
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.42 (in between, below fair price)
- **Master shortlist:** yes: rank 6 (fill), Asian Handicap Away +2.00 @ 1.42

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +2.00 | 1.42 | 79.6% | 73.0% | +6.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.35 | 79.6% | 73.0% | +6.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 1.47 | 65.7% | 70.5% | -4.8 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.61 | 65.7% | 70.5% | -4.8 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.27 | 65.7% | 70.5% | -4.8 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.38 | 65.7% | 70.5% | -4.8 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.45 | 63.1% | 53.5% | +9.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.03 | 63.1% | 53.5% | +9.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.79 | 63.1% | 53.5% | +9.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.61 | 63.1% | 53.5% | +9.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.88 | 44.9% | 46.5% | -1.7 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Home -1.50 | 2.13 | 44.9% | 46.5% | -1.7 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.45 | 44.9% | 46.5% | -1.7 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.01 | 44.9% | 46.5% | -1.7 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 4.08 | 42.0% | 29.5% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.19 | 42.0% | 29.5% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.83 | 42.0% | 29.5% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.38 | 26.3% | 27.0% | -0.8 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, fill). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Benfica -2.00 at 3.01 (Pinnacle): cagey no-loss **46.5%**, research no-loss 44.9%, cagey expected value +0.9%.


---
