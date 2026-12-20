# Eredivisie — football model report

Fixtures in this report: **5**.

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

## 2026-12-20 — Feyenoord vs FC Twente Enschede

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Feyenoord -1.50 | 3.44 | 31.3% | 28.9% |
| Feyenoord -1.25 | 3.12 | 31.3% | 28.9% |
| Feyenoord -1.00 | 2.80 | 48.5% | 47.4% |
| Feyenoord -0.75 | 2.33 | 48.5% | 47.4% |
| Feyenoord -0.50 | 2.06 | 48.5% | 47.4% |
| Feyenoord -0.25 | 1.81 | 48.5% | 47.4% |
| Feyenoord +0.00 | 1.56 | 67.2% | 71.4% |
| Feyenoord +0.25 | 1.44 | 65.8% | 71.4% |
| Feyenoord +0.50 | 1.36 | 65.8% | 71.4% |
| FC Twente Enschede -0.50 | 3.30 | 44.8% | 28.6% |
| FC Twente Enschede -0.25 | 2.92 | 44.8% | 28.6% |
| FC Twente Enschede +0.00 | 2.55 | 63.8% | 52.6% |
| FC Twente Enschede +0.25 | 2.10 | 62.5% | 52.6% |
| FC Twente Enschede +0.50 | 1.85 | 62.5% | 52.6% |
| FC Twente Enschede +0.75 | 1.67 | 62.5% | 52.6% |
| FC Twente Enschede +1.00 | 1.48 | 77.0% | 71.1% |
| FC Twente Enschede +1.25 | 1.40 | 77.0% | 71.1% |
| FC Twente Enschede +1.50 | 1.34 | 77.0% | 71.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.48
- **Cagey tier:** yes: Asian Handicap Home +0.25 @ 1.44 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.56 | 67.2% | 71.4% | -4.2 | research too pessimistic | in between, fair price | none | eligible |
| **best** Asian Handicap Home +0.25 | 1.44 | 65.8% | 71.4% | -5.6 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.36 | 65.8% | 71.4% | -5.6 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.48 | 77.0% | 71.1% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.40 | 77.0% | 71.1% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.34 | 77.0% | 71.1% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 2.55 | 63.8% | 52.6% | +11.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.10 | 62.5% | 52.6% | +9.9 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.85 | 62.5% | 52.6% | +9.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.67 | 62.5% | 52.6% | +9.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.81 | 48.5% | 47.4% | +1.1 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.06 | 48.5% | 47.4% | +1.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.33 | 48.5% | 47.4% | +1.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.80 | 48.5% | 47.4% | +1.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.12 | 31.3% | 28.9% | +2.4 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.44 | 31.3% | 28.9% | +2.4 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.92 | 44.8% | 28.6% | +16.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.30 | 44.8% | 28.6% | +16.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Go Ahead Eagles vs Ajax

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Go Ahead Eagles +0.00 | 4.38 | 59.9% | 36.6% |
| Go Ahead Eagles +0.25 | 3.19 | 58.8% | 36.6% |
| Go Ahead Eagles +0.50 | 2.62 | 58.8% | 36.6% |
| Go Ahead Eagles +0.75 | 2.35 | 58.8% | 36.6% |
| Go Ahead Eagles +1.00 | 2.08 | 74.0% | 57.1% |
| Go Ahead Eagles +1.25 | 1.82 | 74.0% | 57.1% |
| Go Ahead Eagles +1.50 | 1.66 | 74.0% | 57.1% |
| Go Ahead Eagles +1.75 | 1.50 | 74.0% | 57.1% |
| Go Ahead Eagles +2.00 | 1.35 | 85.4% | 74.0% |
| Ajax -2.00 | 3.36 | 35.0% | 42.9% |
| Ajax -1.75 | 2.69 | 35.0% | 42.9% |
| Ajax -1.50 | 2.33 | 35.0% | 42.9% |
| Ajax -1.25 | 2.08 | 35.0% | 42.9% |
| Ajax -1.00 | 1.84 | 52.6% | 63.4% |
| Ajax -0.75 | 1.66 | 52.6% | 63.4% |
| Ajax -0.50 | 1.54 | 52.6% | 63.4% |
| Ajax -0.25 | 1.38 | 52.6% | 63.4% |
| Ajax +0.00 | 1.24 | 70.8% | 83.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.00 @ 1.35
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Away +0.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.24 | 70.8% | 83.0% | -12.2 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +2.00 | 1.35 | 85.4% | 74.0% | +11.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.38 | 52.6% | 63.4% | -10.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.54 | 52.6% | 63.4% | -10.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.66 | 52.6% | 63.4% | -10.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -1.00 | 1.84 | 52.6% | 63.4% | -10.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +1.00 | 2.08 | 74.0% | 57.1% | +16.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 1.82 | 74.0% | 57.1% | +16.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.66 | 74.0% | 57.1% | +16.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.50 | 74.0% | 57.1% | +16.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 2.08 | 35.0% | 42.9% | -7.8 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.33 | 35.0% | 42.9% | -7.8 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 2.69 | 35.0% | 42.9% | -7.8 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 3.36 | 35.0% | 42.9% | -7.8 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 4.38 | 59.9% | 36.6% | +23.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.19 | 58.8% | 36.6% | +22.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.62 | 58.8% | 36.6% | +22.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.35 | 58.8% | 36.6% | +22.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Ajax -2.00 at 3.36 (Pinnacle): cagey no-loss **42.9%**, research no-loss 35.0%, cagey expected value +4.2%.


---

## 2026-12-20 — NEC Nijmegen vs ADO Den Haag

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| NEC Nijmegen -1.00 | 1.85 | 66.8% | 63.7% |
| ADO Den Haag +1.00 | 2.06 | 61.8% | 58.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -1.00 | 1.85 | 66.8% | 63.7% | +3.1 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.00 | 2.06 | 61.8% | 58.0% | +3.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — PSV vs FC Zwolle

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| PSV -3.75 | 3.30 | 32.0% | 34.7% |
| PSV -3.50 | 2.80 | 32.0% | 34.7% |
| PSV -3.25 | 2.56 | 32.0% | 34.7% |
| PSV -3.00 | 2.30 | 47.0% | 53.0% |
| PSV -2.75 | 2.03 | 47.0% | 53.0% |
| PSV -2.50 | 1.83 | 47.0% | 53.0% |
| PSV -2.25 | 1.65 | 47.0% | 53.0% |
| PSV -2.00 | 1.45 | 62.9% | 74.0% |
| PSV -1.75 | 1.38 | 62.9% | 74.0% |
| FC Zwolle +1.75 | 3.15 | 48.7% | 26.0% |
| FC Zwolle +2.00 | 2.81 | 63.9% | 47.0% |
| FC Zwolle +2.25 | 2.32 | 63.9% | 47.0% |
| FC Zwolle +2.50 | 2.03 | 63.9% | 47.0% |
| FC Zwolle +2.75 | 1.86 | 63.9% | 47.0% |
| FC Zwolle +3.00 | 1.66 | 76.4% | 65.3% |
| FC Zwolle +3.25 | 1.54 | 76.4% | 65.3% |
| FC Zwolle +3.50 | 1.46 | 76.4% | 65.3% |
| FC Zwolle +3.75 | 1.35 | 76.4% | 65.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.50 @ 1.46
- **Cagey tier:** yes: Asian Handicap Home -2.00 @ 1.45 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -1.75 | 1.38 | 62.9% | 74.0% | -11.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -2.00 | 1.45 | 62.9% | 74.0% | -11.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +3.00 | 1.66 | 76.4% | 65.3% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +3.25 | 1.54 | 76.4% | 65.3% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +3.50 | 1.46 | 76.4% | 65.3% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +3.75 | 1.35 | 76.4% | 65.3% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.25 | 1.65 | 47.0% | 53.0% | -6.0 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -2.50 | 1.83 | 47.0% | 53.0% | -6.0 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -2.75 | 2.03 | 47.0% | 53.0% | -6.0 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 2.30 | 47.0% | 53.0% | -6.0 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.00 | 2.81 | 63.9% | 47.0% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.25 | 2.32 | 63.9% | 47.0% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.50 | 2.03 | 63.9% | 47.0% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.75 | 1.86 | 63.9% | 47.0% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -3.75 | 3.30 | 32.0% | 34.7% | -2.8 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.25 | 2.56 | 32.0% | 34.7% | -2.8 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.50 | 2.80 | 32.0% | 34.7% | -2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 3.15 | 48.7% | 26.0% | +22.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — SC Cambuur vs Groningen

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| SC Cambuur -1.00 | 4.22 | 45.1% | 35.8% |
| SC Cambuur -0.75 | 3.20 | 45.1% | 35.8% |
| SC Cambuur -0.50 | 2.68 | 45.1% | 35.8% |
| SC Cambuur -0.25 | 2.36 | 45.1% | 35.8% |
| SC Cambuur +0.00 | 2.04 | 62.3% | 60.7% |
| SC Cambuur +0.25 | 1.77 | 61.1% | 60.7% |
| SC Cambuur +0.50 | 1.60 | 61.1% | 60.7% |
| SC Cambuur +0.75 | 1.45 | 61.1% | 60.7% |
| SC Cambuur +1.00 | 1.31 | 74.7% | 77.5% |
| Groningen -1.00 | 3.68 | 50.1% | 39.3% |
| Groningen -0.75 | 2.87 | 50.1% | 39.3% |
| Groningen -0.50 | 2.45 | 50.1% | 39.3% |
| Groningen -0.25 | 2.16 | 50.1% | 39.3% |
| Groningen +0.00 | 1.87 | 66.9% | 64.2% |
| Groningen +0.25 | 1.65 | 65.5% | 64.2% |
| Groningen +0.50 | 1.52 | 65.5% | 64.2% |
| Groningen +0.75 | 1.38 | 65.5% | 64.2% |
| Groningen +1.00 | 1.25 | 78.3% | 80.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.25 (safe, below fair price)
- **Master shortlist:** yes: rank 9 (safe), Asian Handicap Away +1.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.25 | 78.3% | 80.1% | -1.8 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.31 | 74.7% | 77.5% | -2.8 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.87 | 66.9% | 64.2% | +2.7 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.25 | 1.65 | 65.5% | 64.2% | +1.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.52 | 65.5% | 64.2% | +1.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.38 | 65.5% | 64.2% | +1.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.60 | 61.1% | 60.7% | +0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.45 | 61.1% | 60.7% | +0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.04 | 62.3% | 60.7% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.77 | 61.1% | 60.7% | +0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.16 | 50.1% | 39.3% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.45 | 50.1% | 39.3% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.87 | 50.1% | 39.3% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.68 | 50.1% | 39.3% | +10.8 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.20 | 45.1% | 35.8% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.22 | 45.1% | 35.8% | +9.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.36 | 45.1% | 35.8% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.68 | 45.1% | 35.8% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 9, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---
