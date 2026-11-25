# Deliverable 4 — Institutional Trading Framework
### Phases 7 and 8

Every rule below is deterministic: same bar history ⇒ same output, no discretion. Each carries a
provenance tag.

| Tag | Meaning |
|---|---|
| `[SOURCED]` | mechanism **and** specification come from the library |
| `[MECHANISM]` | mechanism sourced, **numbers constructed by me** |
| `[CONSTRUCTED]` | no library support; my construction, must be calibrated |
| `[UNSOURCED]` | from outside the library entirely (see Deliverable 8) |

**Count them: 4 `[SOURCED]`, 11 `[MECHANISM]`, 6 `[CONSTRUCTED]`.** Most of this framework's
*numbers* are not in your books. That ratio is the honest headline, and it is why Deliverable 6
matters more than this document does.

---

## 0. Design constraints, adopted before any rule

1. **No repainting.** Every value uses only closed-bar data. Swing points carry an explicit
   confirmation lag; nothing is back-dated.
2. **No subjective decisions.** Excludes Elliott wave counting (§4.4) and gap classification (C-13),
   both of which require hindsight.
3. **Volume is optional, never a veto.** Forced by the §4.1 contradiction and by the spot-gold
   volume problem.
4. **Lean by construction.** ~30 inputs, not 417. Every input must trace to a rule below; an input
   that tunes nothing gets deleted. This is a direct response to the v19 outcome.
5. **Continuation weighted above reversal.** The one weighting the evidence actually dictates (C-04, Q9).

---

## 1. Data Layer `[SOURCED]`

Inputs: `open, high, low, close, volume` on the chart timeframe, plus one higher timeframe `T_high`.

- HTF data via non-repainting request only: `lookahead_off`, and only `[1]`-indexed (last *closed*
  HTF bar). An HTF series read at index `[0]` repaints intrabar — the single most common defect in
  published MTF indicators, and present in earlier versions of your own QUANTUM_FLOW line.
- `T_high` default = 4 × chart timeframe. Elder asserts ~5:1; the exact ratio is H-9's subject.

---

## 2. Volatility Engine `[MECHANISM]`

> Source: Natenberg (volatility clusters, fat tails); §4.3 resolution. Numbers constructed.

```
atr        = ATR(14)
atr_fast   = ATR(5)
vol_ratio  = atr_fast / atr                          // contraction when < 1
vol_pctile = percentrank(atr, 100)                   // 0..100, regime-relative
squeeze    = vol_ratio < 0.75 for >= 3 consecutive bars      [CONSTRUCTED thresholds]
expansion  = range(bar) > 1.5 * atr                          [CONSTRUCTED threshold]
```

`atr` is the framework's universal unit. Every distance — stops, targets, zone widths, penetration
depths — is expressed in ATR multiples so the logic transfers across instruments and volatility
regimes (§4.3). This is the framework's most important single design decision.

---

## 3. Structure Engine `[SOURCED]` mechanism / `[MECHANISM]` parameters

> Source: C-01, Edwards & Magee p60, Brooks.

```
swing_high[i] = high[i] > high[i±1..n]     // n-bar fractal, n = 3 default
swing_low[i]  = low[i]  < low[i±1..n]
```

Confirmed only `n` bars after the fact. **This lag is real and is not a bug** — it is the cost of
not repainting. Every downstream consumer sees swings `n` bars late.

```
trend_up   = H1 > H2 and L1 > L2
trend_down = H1 < H2 and L1 < L2
trend_none = otherwise
BOS_up     = close > H1        // break of structure
BOS_down   = close < L1
```

`BOS` is the library's "breakout of a prior swing" (Brooks p32: *"They place stop orders to buy
above the high of the prior bar and on a breakout above any prior swing high."*) — not the SMC term
of art, though it denotes the same event.

---

## 4. Regime Engine `[MECHANISM]` structure / `[CONSTRUCTED]` boundary

> Source: Weinstein's four stages (C-12), Edwards & Magee Dow phases. **No book gives a numeric
> boundary** (Q11). This is the framework's weakest module and must be calibrated first.

```
ma_slow    = EMA(50)                                   [CONSTRUCTED length]
ma_slope   = (ma_slow - ma_slow[10]) / atr             normalised slope
above      = close > ma_slow

regime = TREND_UP   if trend_up   and ma_slope >  0.10 and above       [CONSTRUCTED]
       = TREND_DOWN if trend_down and ma_slope < -0.10 and not above
       = RANGE      if |ma_slope| < 0.05 and trend_none
       = TRANSITION otherwise
```

Weinstein's 30-week MA is for weekly equities; 50 EMA on intraday gold is an unvalidated transfer,
stated openly. Slope thresholds have **no source whatsoever**.

**Gating rule** (resolves §4.2): breakout-continuation signals fire only in `TREND_*`;
failed-breakout signals fire only in `RANGE`. This is what makes O'Neil and Brooks compatible
rather than contradictory.

---

## 5. Level Engine `[MECHANISM]`

> Source: C-03 support/resistance, M-1. 31 books on the mechanism; **none** on width, touch count,
> or decay — all constructed.

```
level      = confirmed swing high/low
zone_width = 0.25 * atr                      [CONSTRUCTED]
touches    = count of bars whose range intersects the zone
active     = touches >= 1 and age <= 200 bars      [CONSTRUCTED]
role       = resistance above price, support below; inverts on close-through (C-03)
```

Levels are **context**, never a standalone signal — no source supports a bare level as an entry.

---

## 6. Trap Engine `[MECHANISM]` — the framework's core edge candidate

> Source: M-3 / Q7 — the corpus's best-supported mechanism (15 books). Depth and duration
> constructed (H-3).

```
range_hi/range_lo = extremes over lookback 20, held >= 10 bars    [CONSTRUCTED]

bull_trap = close[1] > range_hi                       // broke up
        and close   < range_hi                        // closed back in
        and (high[1] - range_hi) >= 0.10 * atr        // meaningful penetration [CONSTRUCTED]
        and bars_since_breakout <= 3                  [CONSTRUCTED]

bear_trap = mirror
```

Fires only in `RANGE` regime. Direction is *against* the failed breakout.

---

## 7. Momentum Engine `[MECHANISM]`

> Source: Elder (divergence), momentum in 48 books. Lengths conventional, not derived.

```
rsi        = RSI(14)
mom_up     = close > close[10]
divergence = price makes higher high while rsi makes lower high (on confirmed swings only)
```

Divergence uses **confirmed** swings only — the standard divergence implementation repaints, and
this is the second most common defect in published indicators.

---

## 8. Volume Engine `[MECHANISM]`, **off by default**

> Forced by §4.1: five books assert volume confirmation; the only measurement finds no effect.

```
rvol      = volume / SMA(volume, 20)
vol_expand = rvol > 1.5                        [CONSTRUCTED]
```

Contributes **at most 5 of 100** confidence points and can never gate a signal. Disabled by
default on spot instruments where volume is broker tick count (H-2).

---

## 9. Entry Logic `[SOURCED]` patterns / `[MECHANISM]` triggers

Three setups only. Each maps to a specific, well-evidenced concept. **No setup exists in this
framework without a cited mechanism.**

### S-1 · Trend Pullback Continuation `[SOURCED]`
> C-07, Q9, Brooks p99; measured support: flags 4% / pennants 2% failure.
> **The best-evidenced setup in the library.**

```
regime == TREND_UP
and pullback: low <= H1 - 0.5 * (H1 - L1)              [CONSTRUCTED depth]
and reclaim:  close > high[1]                          // trigger bar
entry = close of trigger bar
stop  = min(low over pullback) - 0.5 * atr             [CONSTRUCTED buffer]
```

### S-2 · Failed Breakout Reversal `[MECHANISM]`
> M-3, Q7, Brooks p138/p170/p249. Consensus mechanism, constructed parameters.

```
regime == RANGE and bull_trap (§6)
entry = close of the re-entry bar
stop  = high of the penetration + 0.5 * atr
```

### S-3 · Squeeze Expansion Breakout `[MECHANISM]`
> M-4, H-5; measured support from flag/pennant statistics.

```
squeeze (§2) and regime != RANGE
and BOS in trend direction
and expansion bar
entry = close of breakout bar
stop  = opposite side of the squeeze range - 0.5 * atr
```

**Excluded deliberately:** any setup requiring wave counts (§4.4), gap classification (C-13), or
institutional-activity attribution (Q4/Q5). All three fail the determinism constraint.

---

## 10. Exit, Targets, Invalidation `[MECHANISM]`

```
initial_stop = per setup above
R            = |entry - initial_stop|
target_1     = entry + 1.0R      // exit 50%          [CONSTRUCTED]
target_2     = entry + 2.0R      // exit remainder    [CONSTRUCTED]
breakeven    = move stop to entry when +1.0R reached  // Brooks p32, stop-advance principle
invalidation = close beyond initial_stop, OR regime flips against the position
time_stop    = exit if neither target hit within 20 bars   [CONSTRUCTED]
```

Scaling at 1R is `[CONSTRUCTED]`. It reduces variance and is standard practice; **no book in this
library measures whether it improves expectancy**, and mechanically it caps MFE capture. Test it
before trusting it.

Target selection uses **R multiples, not pattern-derived price targets.** Bulkowski's "percentage
meeting price target" figures are measured for *daily-bar chart-pattern targets on stocks* and do
not transfer to intraday R-based exits (§6.3).

---

## 11. Risk Engine `[SOURCED]` — the most solid module here

> C-10; Gorman & Kennedy p35, Elder's 2%/6%, Brooks *Reversals* p129. This is the one module where
> the library gives both mechanism *and* numbers.

```
risk_fraction    = 0.01                     // 1% default; Elder allows 2%
size             = (equity * risk_fraction) / (R * point_value)
max_daily_loss   = 3 * risk_fraction        // stop trading for the day
max_open_risk    = 2 * risk_fraction
```

Direct quote carried into the code comments — Gorman & Kennedy p35: *"if you risk 25 percent of
your portfolio on each trade, after four consecutive losers, you're out of business."*

Wider stop ⇒ smaller size, **never** wider risk (Brooks p129).

---

## 12. Confidence Score `[CONSTRUCTED]` — read the warning first

> **No book in this library proposes a confidence score, supplies weights, or validates one.**
> This entire module is my construction. It is H-8, it is untested, and it is the most likely
> component to be silently worthless.

**Design constraint honoured (C-11, Brooks p178):** probability and reward:risk are *negatively
coupled* — pushing the target out raises R:R and lowers hit rate. Scoring them as two independent
positive terms double-counts. **Therefore reward:risk is deliberately excluded from the score.**
The score estimates *probability only*; R:R is handled separately in position sizing. This is the
single most important thing distinguishing it from the naive design.

| Component | Max | Basis | Grade |
|---|---:|---|---|
| Setup base rate | 30 | S-1 30, S-3 22, S-2 18 — ordered by Bulkowski's measured failure rates | MEASURED-derived |
| Regime alignment | 20 | H-4; regime is the primary gate | MECHANISM |
| HTF agreement | 15 | Elder Triple Screen, H-9 | MECHANISM |
| Structure quality | 15 | clean swing sequence, level confluence | MECHANISM |
| Volatility state | 10 | squeeze before expansion (H-5) | MECHANISM |
| Momentum agreement | 5 | no opposing divergence | MECHANISM |
| Volume expansion | 5 | capped low by §4.1; 0 when disabled | CONTESTED |

`threshold = 60` `[CONSTRUCTED]` — an arbitrary starting point, not a finding.

**How to treat this score.** Until H-8 passes a decile test on ≥ 300 out-of-sample trades, the
score is **decoration**. If deciles do not order monotonically, delete the module rather than
retune it — retuning a non-predictive score on the same data is exactly how v19 acquired 417
inputs. A flat decile curve is a *result*, and the correct response is deletion.

---

## 13. Session and News Filters

**Session `[CONSTRUCTED]`.** Session analysis appears in only 12 of 50 books, all equity-open
specific; none covers gold. Provided as configurable time windows, **default off**. Turning them on
without testing is curve-fitting by clock.

**News filter — NOT IMPLEMENTED.** No source in this library discusses news filtering, and Pine
Script cannot access an economic calendar. Stating this as a gap is more honest than shipping a
placeholder. Handle it manually or externally.

---

## 14. Module dependency order

```
Data → Volatility ─┬→ Structure → Regime ─┬→ Trap ──┐
                   │                      ├→ Level ─┤
                   ├→ Momentum ───────────┤         ├→ Setups → Score → Risk → Trade
                   └→ Volume (optional) ──┘         │
                                          Session ──┘
```

Strictly acyclic: no module reads a downstream module's output. This is what makes the whole
system evaluable in one pass per bar and keeps it cheap enough for TradingView's limits.

---

*Phases 7 and 8 complete. Provenance: 4 `[SOURCED]`, 11 `[MECHANISM]`, 6 `[CONSTRUCTED]`.*
