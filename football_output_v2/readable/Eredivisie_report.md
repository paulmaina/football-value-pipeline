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
| Feyenoord -1.25 | 3.20 | 31.3% | 28.1% |
| Feyenoord -1.00 | 2.86 | 48.5% | 46.4% |
| Feyenoord -0.75 | 2.38 | 48.5% | 46.4% |
| Feyenoord -0.50 | 2.09 | 48.5% | 46.4% |
| Feyenoord -0.25 | 1.85 | 48.5% | 46.4% |
| Feyenoord +0.00 | 1.59 | 67.2% | 70.6% |
| Feyenoord +0.25 | 1.47 | 65.8% | 70.6% |
| Feyenoord +0.50 | 1.38 | 65.8% | 70.6% |
| Feyenoord +0.75 | 1.27 | 65.8% | 70.6% |
| FC Twente Enschede -0.75 | 4.02 | 44.8% | 29.4% |
| FC Twente Enschede -0.50 | 3.22 | 44.8% | 29.4% |
| FC Twente Enschede -0.25 | 2.87 | 44.8% | 29.4% |
| FC Twente Enschede +0.00 | 2.49 | 63.8% | 53.6% |
| FC Twente Enschede +0.25 | 2.07 | 62.5% | 53.6% |
| FC Twente Enschede +0.50 | 1.82 | 62.5% | 53.6% |
| FC Twente Enschede +0.75 | 1.64 | 62.5% | 53.6% |
| FC Twente Enschede +1.00 | 1.46 | 77.0% | 71.9% |
| FC Twente Enschede +1.25 | 1.38 | 77.0% | 71.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.46
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.46 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.46 | 77.0% | 71.9% | +5.1 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| **best** Asian Handicap Away +1.25 | 1.38 | 77.0% | 71.9% | +5.1 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 1.59 | 67.2% | 70.6% | -3.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.47 | 65.8% | 70.6% | -4.8 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.38 | 65.8% | 70.6% | -4.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.27 | 65.8% | 70.6% | -4.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.49 | 63.8% | 53.6% | +10.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.07 | 62.5% | 53.6% | +8.9 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.82 | 62.5% | 53.6% | +8.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.64 | 62.5% | 53.6% | +8.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.85 | 48.5% | 46.4% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Home -0.50 | 2.09 | 48.5% | 46.4% | +2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.38 | 48.5% | 46.4% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.86 | 48.5% | 46.4% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.87 | 44.8% | 29.4% | +15.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.22 | 44.8% | 29.4% | +15.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.02 | 44.8% | 29.4% | +15.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.20 | 31.3% | 28.1% | +3.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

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
| Go Ahead Eagles +0.25 | 3.26 | 58.8% | 35.9% |
| Go Ahead Eagles +0.50 | 2.66 | 58.8% | 35.9% |
| Go Ahead Eagles +0.75 | 2.39 | 58.8% | 35.9% |
| Go Ahead Eagles +1.00 | 2.11 | 74.0% | 56.7% |
| Go Ahead Eagles +1.25 | 1.85 | 74.0% | 56.7% |
| Go Ahead Eagles +1.50 | 1.68 | 74.0% | 56.7% |
| Go Ahead Eagles +1.75 | 1.53 | 74.0% | 56.7% |
| Go Ahead Eagles +2.00 | 1.37 | 85.4% | 73.6% |
| Go Ahead Eagles +2.25 | 1.31 | 85.4% | 73.6% |
| Ajax -2.25 | 3.64 | 20.2% | 26.4% |
| Ajax -2.00 | 3.28 | 35.0% | 43.3% |
| Ajax -1.75 | 2.66 | 35.0% | 43.3% |
| Ajax -1.50 | 2.30 | 35.0% | 43.3% |
| Ajax -1.25 | 2.06 | 35.0% | 43.3% |
| Ajax -1.00 | 1.81 | 52.6% | 64.1% |
| Ajax -0.75 | 1.63 | 52.6% | 64.1% |
| Ajax -0.50 | 1.52 | 52.6% | 64.1% |
| Ajax -0.25 | 1.37 | 52.6% | 64.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.00 @ 1.37
- **Cagey tier:** yes: Asian Handicap Home +2.00 @ 1.37 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +2.00 | 1.37 | 85.4% | 73.6% | +11.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| **best** Asian Handicap Home +2.25 | 1.31 | 85.4% | 73.6% | +11.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.37 | 52.6% | 64.1% | -11.5 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.52 | 52.6% | 64.1% | -11.5 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.63 | 52.6% | 64.1% | -11.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -1.00 | 1.81 | 52.6% | 64.1% | -11.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +1.00 | 2.11 | 74.0% | 56.7% | +17.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 1.85 | 74.0% | 56.7% | +17.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.68 | 74.0% | 56.7% | +17.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.53 | 74.0% | 56.7% | +17.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 2.06 | 35.0% | 43.3% | -8.3 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.30 | 35.0% | 43.3% | -8.3 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 2.66 | 35.0% | 43.3% | -8.3 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 3.28 | 35.0% | 43.3% | -8.3 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.26 | 58.8% | 35.9% | +22.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.66 | 58.8% | 35.9% | +22.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.39 | 58.8% | 35.9% | +22.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.25 | 3.64 | 20.2% | 26.4% | -6.2 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Ajax -2.00 at 3.28 (Pinnacle): cagey no-loss **43.3%**, research no-loss 35.0%, cagey expected value +3.4%.


---

## 2026-12-20 — NEC Nijmegen vs ADO Den Haag

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| NEC Nijmegen -2.25 | 3.68 | 32.5% | 25.6% |
| NEC Nijmegen -2.00 | 3.30 | 49.3% | 43.3% |
| NEC Nijmegen -1.75 | 2.65 | 49.3% | 43.3% |
| NEC Nijmegen -1.50 | 2.28 | 49.3% | 43.3% |
| NEC Nijmegen -1.25 | 2.04 | 49.3% | 43.3% |
| NEC Nijmegen -1.00 | 1.77 | 66.8% | 65.2% |
| NEC Nijmegen -0.75 | 1.60 | 66.8% | 65.2% |
| NEC Nijmegen -0.50 | 1.49 | 66.8% | 65.2% |
| NEC Nijmegen -0.25 | 1.35 | 66.8% | 65.2% |
| ADO Den Haag +0.25 | 3.40 | 44.6% | 34.8% |
| ADO Den Haag +0.50 | 2.74 | 44.6% | 34.8% |
| ADO Den Haag +0.75 | 2.45 | 44.6% | 34.8% |
| ADO Den Haag +1.00 | 2.15 | 61.8% | 56.7% |
| ADO Den Haag +1.25 | 1.88 | 61.8% | 56.7% |
| ADO Den Haag +1.50 | 1.69 | 61.8% | 56.7% |
| ADO Den Haag +1.75 | 1.53 | 61.8% | 56.7% |
| ADO Den Haag +2.00 | 1.36 | 76.0% | 74.4% |
| ADO Den Haag +2.25 | 1.31 | 76.0% | 74.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.36
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.36 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.00 | 1.36 | 76.0% | 74.4% | +1.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| **best** Asian Handicap Away +2.25 | 1.31 | 76.0% | 74.4% | +1.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.60 | 66.8% | 65.2% | +1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.77 | 66.8% | 65.2% | +1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.35 | 66.8% | 65.2% | +1.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.49 | 66.8% | 65.2% | +1.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.15 | 61.8% | 56.7% | +5.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.88 | 61.8% | 56.7% | +5.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.69 | 61.8% | 56.7% | +5.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.53 | 61.8% | 56.7% | +5.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.04 | 49.3% | 43.3% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.28 | 49.3% | 43.3% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.65 | 49.3% | 43.3% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.30 | 49.3% | 43.3% | +6.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.40 | 44.6% | 34.8% | +9.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.74 | 44.6% | 34.8% | +9.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.45 | 44.6% | 34.8% | +9.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.68 | 32.5% | 25.6% | +6.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

NEC Nijmegen -2.00 at 3.30 (Pinnacle): cagey no-loss **43.3%**, research no-loss 49.3%, cagey expected value +2.1%.


---

## 2026-12-20 — PSV vs FC Zwolle

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| PSV -3.75 | 3.23 | 32.0% | 35.6% |
| PSV -3.50 | 2.75 | 32.0% | 35.6% |
| PSV -3.25 | 2.51 | 32.0% | 35.6% |
| PSV -3.00 | 2.25 | 47.0% | 53.9% |
| PSV -2.75 | 2.00 | 47.0% | 53.9% |
| PSV -2.50 | 1.80 | 47.0% | 53.9% |
| PSV -2.25 | 1.62 | 47.0% | 53.9% |
| PSV -2.00 | 1.43 | 62.9% | 74.8% |
| PSV -1.75 | 1.36 | 62.9% | 74.8% |
| FC Zwolle +1.75 | 3.27 | 48.7% | 25.2% |
| FC Zwolle +2.00 | 2.91 | 63.9% | 46.1% |
| FC Zwolle +2.25 | 2.38 | 63.9% | 46.1% |
| FC Zwolle +2.50 | 2.07 | 63.9% | 46.1% |
| FC Zwolle +2.75 | 1.89 | 63.9% | 46.1% |
| FC Zwolle +3.00 | 1.68 | 76.4% | 64.4% |
| FC Zwolle +3.25 | 1.56 | 76.4% | 64.4% |
| FC Zwolle +3.50 | 1.47 | 76.4% | 64.4% |
| FC Zwolle +3.75 | 1.36 | 76.4% | 64.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.00 @ 1.68
- **Cagey tier:** yes: Asian Handicap Home -2.00 @ 1.43 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -1.75 | 1.36 | 62.9% | 74.8% | -11.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -2.00 | 1.43 | 62.9% | 74.8% | -11.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +3.00 | 1.68 | 76.4% | 64.4% | +12.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +3.25 | 1.56 | 76.4% | 64.4% | +12.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +3.50 | 1.47 | 76.4% | 64.4% | +12.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +3.75 | 1.36 | 76.4% | 64.4% | +12.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.75 | 2.00 | 47.0% | 53.9% | -6.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -3.00 | 2.25 | 47.0% | 53.9% | -6.9 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 1.62 | 47.0% | 53.9% | -6.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -2.50 | 1.80 | 47.0% | 53.9% | -6.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +2.00 | 2.91 | 63.9% | 46.1% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.25 | 2.38 | 63.9% | 46.1% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.50 | 2.07 | 63.9% | 46.1% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +2.75 | 1.89 | 63.9% | 46.1% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -3.25 | 2.51 | 32.0% | 35.6% | -3.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.50 | 2.75 | 32.0% | 35.6% | -3.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.75 | 3.23 | 32.0% | 35.6% | -3.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 3.27 | 48.7% | 25.2% | +23.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| SC Cambuur -1.00 | 4.29 | 45.1% | 35.7% |
| SC Cambuur -0.75 | 3.22 | 45.1% | 35.7% |
| SC Cambuur -0.50 | 2.68 | 45.1% | 35.7% |
| SC Cambuur -0.25 | 2.36 | 45.1% | 35.7% |
| SC Cambuur +0.00 | 2.03 | 62.3% | 61.2% |
| SC Cambuur +0.25 | 1.75 | 61.1% | 61.2% |
| SC Cambuur +0.50 | 1.59 | 61.1% | 61.2% |
| SC Cambuur +0.75 | 1.44 | 61.1% | 61.2% |
| SC Cambuur +1.00 | 1.30 | 74.7% | 78.0% |
| Groningen -1.00 | 3.73 | 50.1% | 38.8% |
| Groningen -0.75 | 2.91 | 50.1% | 38.8% |
| Groningen -0.50 | 2.48 | 50.1% | 38.8% |
| Groningen -0.25 | 2.18 | 50.1% | 38.8% |
| Groningen +0.00 | 1.88 | 66.9% | 64.3% |
| Groningen +0.25 | 1.65 | 65.5% | 64.3% |
| Groningen +0.50 | 1.52 | 65.5% | 64.3% |
| Groningen +0.75 | 1.38 | 65.5% | 64.3% |
| Groningen +1.00 | 1.25 | 78.3% | 80.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.25 (safe, below fair price)
- **Master shortlist:** yes: rank 12 (safe), Asian Handicap Away +1.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.25 | 78.3% | 80.3% | -2.0 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.30 | 74.7% | 78.0% | -3.3 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.88 | 66.9% | 64.3% | +2.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.25 | 1.65 | 65.5% | 64.3% | +1.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.52 | 65.5% | 64.3% | +1.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.38 | 65.5% | 64.3% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.03 | 62.3% | 61.2% | +1.1 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.75 | 61.1% | 61.2% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.59 | 61.1% | 61.2% | -0.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.44 | 61.1% | 61.2% | -0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.18 | 50.1% | 38.8% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.48 | 50.1% | 38.8% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.91 | 50.1% | 38.8% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.73 | 50.1% | 38.8% | +11.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.36 | 45.1% | 35.7% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.68 | 45.1% | 35.7% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.22 | 45.1% | 35.7% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.29 | 45.1% | 35.7% | +9.4 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 12, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

SC Cambuur -1.00 at 4.29 (Pinnacle): cagey no-loss **35.7%**, research no-loss 45.1%, cagey expected value +0.4%.


---
