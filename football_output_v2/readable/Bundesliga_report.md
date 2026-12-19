# Bundesliga — football model report

Fixtures in this report: **8**.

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

## 2026-12-19 — Augsburg vs Paderborn

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Augsburg -2.00 | 3.48 | 42.3% | 41.7% |
| Augsburg -1.75 | 2.76 | 42.3% | 41.7% |
| Augsburg -1.50 | 2.38 | 42.3% | 41.7% |
| Augsburg -1.25 | 2.12 | 42.3% | 41.7% |
| Augsburg -1.00 | 1.88 | 61.2% | 62.5% |
| Augsburg -0.75 | 1.68 | 61.2% | 62.5% |
| Augsburg -0.50 | 1.56 | 61.2% | 62.5% |
| Augsburg -0.25 | 1.40 | 61.2% | 62.5% |
| Augsburg +0.00 | 1.25 | 79.5% | 82.3% |
| Paderborn +0.00 | 4.21 | 51.2% | 37.5% |
| Paderborn +0.25 | 3.10 | 50.4% | 37.5% |
| Paderborn +0.50 | 2.56 | 50.4% | 37.5% |
| Paderborn +0.75 | 2.29 | 50.4% | 37.5% |
| Paderborn +1.00 | 2.03 | 67.9% | 58.3% |
| Paderborn +1.25 | 1.78 | 67.9% | 58.3% |
| Paderborn +1.50 | 1.64 | 67.9% | 58.3% |
| Paderborn +1.75 | 1.48 | 67.9% | 58.3% |
| Paderborn +2.00 | 1.34 | 81.5% | 75.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.25 (safe, fair price)
- **Master shortlist:** yes: rank 12 (safe), Asian Handicap Home +0.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.25 | 79.5% | 82.3% | -2.8 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.34 | 81.5% | 75.0% | +6.5 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.40 | 61.2% | 62.5% | -1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.56 | 61.2% | 62.5% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.68 | 61.2% | 62.5% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.88 | 61.2% | 62.5% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.03 | 67.9% | 58.3% | +9.7 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.78 | 67.9% | 58.3% | +9.7 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.64 | 67.9% | 58.3% | +9.7 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.48 | 67.9% | 58.3% | +9.7 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.12 | 42.3% | 41.7% | +0.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.38 | 42.3% | 41.7% | +0.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.76 | 42.3% | 41.7% | +0.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.48 | 42.3% | 41.7% | +0.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.21 | 51.2% | 37.5% | +13.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.10 | 50.4% | 37.5% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.56 | 50.4% | 37.5% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.29 | 50.4% | 37.5% | +13.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 12, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Augsburg -2.00 at 3.48 (Pinnacle): cagey no-loss **41.7%**, research no-loss 42.3%, cagey expected value +3.7%.


---

## 2026-12-19 — Bayer Leverkusen vs Eintracht Frankfurt

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Bayer Leverkusen -2.25 | 3.02 | 35.6% | 32.3% |
| Bayer Leverkusen -2.00 | 2.71 | 51.1% | 49.0% |
| Bayer Leverkusen -1.75 | 2.29 | 51.1% | 49.0% |
| Bayer Leverkusen -1.50 | 2.03 | 51.1% | 49.0% |
| Bayer Leverkusen -1.25 | 1.84 | 51.1% | 49.0% |
| Bayer Leverkusen -1.00 | 1.62 | 66.8% | 68.2% |
| Bayer Leverkusen -0.75 | 1.51 | 66.8% | 68.2% |
| Bayer Leverkusen -0.50 | 1.43 | 66.8% | 68.2% |
| Bayer Leverkusen -0.25 | 1.31 | 66.8% | 68.2% |
| Eintracht Frankfurt +0.25 | 3.65 | 44.6% | 31.8% |
| Eintracht Frankfurt +0.50 | 2.97 | 44.6% | 31.8% |
| Eintracht Frankfurt +0.75 | 2.69 | 44.6% | 31.8% |
| Eintracht Frankfurt +1.00 | 2.40 | 60.1% | 51.0% |
| Eintracht Frankfurt +1.25 | 2.08 | 60.1% | 51.0% |
| Eintracht Frankfurt +1.50 | 1.85 | 60.1% | 51.0% |
| Eintracht Frankfurt +1.75 | 1.68 | 60.1% | 51.0% |
| Eintracht Frankfurt +2.00 | 1.50 | 73.5% | 67.7% |
| Eintracht Frankfurt +2.25 | 1.42 | 73.5% | 67.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.50
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.62 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 1.51 | 66.8% | 68.2% | -1.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.00 | 1.62 | 66.8% | 68.2% | -1.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.31 | 66.8% | 68.2% | -1.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 1.43 | 66.8% | 68.2% | -1.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +2.00 | 1.50 | 73.5% | 67.7% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +2.25 | 1.42 | 73.5% | 67.7% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.00 | 2.40 | 60.1% | 51.0% | +9.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.08 | 60.1% | 51.0% | +9.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.85 | 60.1% | 51.0% | +9.1 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.75 | 1.68 | 60.1% | 51.0% | +9.1 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.25 | 1.84 | 51.1% | 49.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.50 | 2.03 | 51.1% | 49.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.29 | 51.1% | 49.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.71 | 51.1% | 49.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.02 | 35.6% | 32.3% | +3.3 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.65 | 44.6% | 31.8% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.97 | 44.6% | 31.8% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.69 | 44.6% | 31.8% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Bayer Leverkusen -2.00 at 2.71 (Pinnacle): cagey no-loss **49.0%**, research no-loss 51.1%, cagey expected value +4.3%.


---

## 2026-12-19 — Elversberg vs Hamburger SV

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Elversberg -1.75 | 3.50 | 50.8% | 33.4% |
| Elversberg -1.50 | 2.87 | 50.8% | 33.4% |
| Elversberg -1.25 | 2.57 | 50.8% | 33.4% |
| Elversberg -1.00 | 2.25 | 66.7% | 55.9% |
| Elversberg -0.75 | 1.94 | 66.7% | 55.9% |
| Elversberg -0.50 | 1.74 | 66.7% | 55.9% |
| Elversberg -0.25 | 1.54 | 66.7% | 55.9% |
| Elversberg +0.00 | 1.34 | 81.4% | 78.8% |
| Elversberg +0.25 | 1.28 | 79.9% | 78.8% |
| Hamburger SV -0.25 | 3.92 | 27.5% | 21.2% |
| Hamburger SV +0.00 | 3.44 | 45.3% | 44.1% |
| Hamburger SV +0.25 | 2.61 | 44.7% | 44.1% |
| Hamburger SV +0.50 | 2.19 | 44.7% | 44.1% |
| Hamburger SV +0.75 | 1.96 | 44.7% | 44.1% |
| Hamburger SV +1.00 | 1.70 | 60.4% | 66.6% |
| Hamburger SV +1.25 | 1.56 | 60.4% | 66.6% |
| Hamburger SV +1.50 | 1.45 | 60.4% | 66.6% |
| Hamburger SV +1.75 | 1.33 | 60.4% | 66.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.34
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.34 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.34 | 81.4% | 78.8% | +2.5 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.28 | 79.9% | 78.8% | +1.1 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.00 | 1.70 | 60.4% | 66.6% | -6.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.56 | 60.4% | 66.6% | -6.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.45 | 60.4% | 66.6% | -6.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.33 | 60.4% | 66.6% | -6.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.54 | 66.7% | 55.9% | +10.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.74 | 66.7% | 55.9% | +10.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 1.94 | 66.7% | 55.9% | +10.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.00 | 2.25 | 66.7% | 55.9% | +10.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.44 | 45.3% | 44.1% | +1.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.61 | 44.7% | 44.1% | +0.6 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.19 | 44.7% | 44.1% | +0.6 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.96 | 44.7% | 44.1% | +0.6 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Home -1.25 | 2.57 | 50.8% | 33.4% | +17.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.87 | 50.8% | 33.4% | +17.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.50 | 50.8% | 33.4% | +17.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.92 | 27.5% | 21.2% | +6.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — FSV Mainz 05 vs 1. FC Köln

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| FSV Mainz 05 -1.50 | 3.59 | 32.8% | 27.0% |
| FSV Mainz 05 -1.25 | 3.23 | 32.8% | 27.0% |
| FSV Mainz 05 -1.00 | 2.88 | 50.6% | 47.1% |
| FSV Mainz 05 -0.75 | 2.35 | 50.6% | 47.1% |
| FSV Mainz 05 -0.50 | 2.07 | 50.6% | 47.1% |
| FSV Mainz 05 -0.25 | 1.80 | 50.6% | 47.1% |
| FSV Mainz 05 +0.00 | 1.55 | 69.5% | 72.3% |
| FSV Mainz 05 +0.25 | 1.42 | 68.1% | 72.3% |
| FSV Mainz 05 +0.50 | 1.35 | 68.1% | 72.3% |
| 1. FC Köln -0.50 | 3.41 | 42.1% | 27.7% |
| 1. FC Köln -0.25 | 3.00 | 42.1% | 27.7% |
| 1. FC Köln +0.00 | 2.59 | 61.8% | 52.9% |
| 1. FC Köln +0.25 | 2.10 | 60.6% | 52.9% |
| 1. FC Köln +0.50 | 1.85 | 60.6% | 52.9% |
| 1. FC Köln +0.75 | 1.65 | 60.6% | 52.9% |
| 1. FC Köln +1.00 | 1.46 | 75.8% | 73.0% |
| 1. FC Köln +1.25 | 1.38 | 75.8% | 73.0% |
| 1. FC Köln +1.50 | 1.32 | 75.8% | 73.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.46
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.46 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.46 | 75.8% | 73.0% | +2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| **best** Asian Handicap Away +1.25 | 1.38 | 75.8% | 73.0% | +2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.32 | 75.8% | 73.0% | +2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.55 | 69.5% | 72.3% | -2.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.42 | 68.1% | 72.3% | -4.2 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.35 | 68.1% | 72.3% | -4.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.59 | 61.8% | 52.9% | +8.9 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.10 | 60.6% | 52.9% | +7.7 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.85 | 60.6% | 52.9% | +7.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.65 | 60.6% | 52.9% | +7.7 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.80 | 50.6% | 47.1% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.07 | 50.6% | 47.1% | +3.5 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.35 | 50.6% | 47.1% | +3.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.88 | 50.6% | 47.1% | +3.5 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.00 | 42.1% | 27.7% | +14.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.41 | 42.1% | 27.7% | +14.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.23 | 32.8% | 27.0% | +5.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.59 | 32.8% | 27.0% | +5.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — RB Leipzig vs Borussia Dortmund

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| RB Leipzig -1.75 | 3.33 | 37.6% | 36.6% |
| RB Leipzig -1.50 | 2.79 | 37.6% | 36.6% |
| RB Leipzig -1.25 | 2.53 | 37.6% | 36.6% |
| RB Leipzig -1.00 | 2.25 | 54.3% | 54.5% |
| RB Leipzig -0.75 | 1.98 | 54.3% | 54.5% |
| RB Leipzig -0.50 | 1.78 | 54.3% | 54.5% |
| RB Leipzig -0.25 | 1.60 | 54.3% | 54.5% |
| RB Leipzig +0.00 | 1.40 | 71.4% | 75.9% |
| RB Leipzig +0.25 | 1.33 | 70.0% | 75.9% |
| Borussia Dortmund -0.25 | 3.49 | 39.9% | 24.1% |
| Borussia Dortmund +0.00 | 3.09 | 58.2% | 45.5% |
| Borussia Dortmund +0.25 | 2.47 | 57.1% | 45.5% |
| Borussia Dortmund +0.50 | 2.13 | 57.1% | 45.5% |
| Borussia Dortmund +0.75 | 1.93 | 57.1% | 45.5% |
| Borussia Dortmund +1.00 | 1.70 | 71.9% | 63.4% |
| Borussia Dortmund +1.25 | 1.57 | 71.9% | 63.4% |
| Borussia Dortmund +1.50 | 1.48 | 71.9% | 63.4% |
| Borussia Dortmund +1.75 | 1.36 | 71.9% | 63.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.70
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.40 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.40 | 71.4% | 75.9% | -4.5 | research too pessimistic | safe, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.25 | 1.33 | 70.0% | 75.9% | -5.9 | research too pessimistic | safe, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.00 | 1.70 | 71.9% | 63.4% | +8.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.25 | 1.57 | 71.9% | 63.4% | +8.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.50 | 1.48 | 71.9% | 63.4% | +8.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.75 | 1.36 | 71.9% | 63.4% | +8.5 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.60 | 54.3% | 54.5% | -0.2 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 1.78 | 54.3% | 54.5% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.75 | 1.98 | 54.3% | 54.5% | -0.2 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.00 | 2.25 | 54.3% | 54.5% | -0.2 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.09 | 58.2% | 45.5% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.47 | 57.1% | 45.5% | +11.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.13 | 57.1% | 45.5% | +11.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.93 | 57.1% | 45.5% | +11.7 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.25 | 2.53 | 37.6% | 36.6% | +1.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.79 | 37.6% | 36.6% | +1.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.33 | 37.6% | 36.6% | +1.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.49 | 39.9% | 24.1% | +15.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

RB Leipzig -1.00 at 2.25 (Pinnacle): cagey no-loss **54.5%**, research no-loss 54.3%, cagey expected value +0.3%.


---

## 2026-12-20 — Freiburg vs VfB Stuttgart

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Freiburg -0.50 | 2.06 | 53.6% | 47.1% |
| VfB Stuttgart +0.50 | 1.85 | 57.8% | 52.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.85 | 57.8% | 52.9% | +4.9 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 2.06 | 53.6% | 47.1% | +6.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Schalke 04 vs Borussia Monchengladbach

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Schalke 04 -0.25 | 1.93 | 40.4% | 44.2% |
| Borussia Monchengladbach +0.25 | 1.98 | 69.5% | 55.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.98 | 69.5% | 55.8% | +13.8 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.93 | 40.4% | 44.2% | -3.8 | both agree (gap within ±4 points) | risky, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Union Berlin vs TSG Hoffenheim

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Union Berlin +0.75 | 1.86 | 52.2% | 46.4% |
| TSG Hoffenheim -0.75 | 2.02 | 59.4% | 53.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.75 | 2.02 | 59.4% | 53.6% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 1.86 | 52.2% | 46.4% | +5.8 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
