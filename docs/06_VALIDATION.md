# Deliverable 6 — Rule Validation, Mathematics, Risk Model
### Phase 11 (+ Deliverables 8, 9, 10)

Per the brief: for every rule — why it exists, which books support it, which disagree, expected
edge, failure conditions, risk, and when *not* to trade it.

---

## 1. Rule-by-rule validation

### R-1 · Trend = higher highs **and** higher lows

- **Why:** the corpus's structural definition of trend (C-01).
- **Supporting:** Edwards & Magee p60; Brooks (all volumes); Schabacker; Weinstein; Pring — 36 books.
- **Disagreeing:** none on the definition. Silent on how many swings confirm it.
- **Expected edge:** none standalone. It is a **filter**, and its value is entirely in conditioning
  other rules (H-4).
- **Failure conditions:** choppy markets flip `trendUp`/`trendDown` on noise pivots; `pivotLen` too
  small ⇒ whipsaw, too large ⇒ trend identified after it is over.
- **Risk:** the `pivotLen`-bar confirmation lag is genuine, unavoidable, and means the trend state
  is always slightly stale.
- **Do not trade when:** `trendNone`, or when `pivotLen` has not been calibrated on the instrument.

### R-2 · Regime gate (breakouts only in trend, fades only in range)

- **Why:** resolves the §4.2 O'Neil-vs-Brooks contradiction by conditioning on regime.
- **Supporting:** Weinstein (stages), Edwards & Magee (Dow phases), Brooks (range behaviour).
- **Disagreeing:** no book supplies a numeric regime boundary. **The thresholds are mine.**
- **Expected edge:** potentially the largest single contributor, since it decides *which* strategy
  is allowed to fire.
- **Failure conditions:** transitions. The regime detector is lagging by construction, so the bars
  around a genuine regime change are precisely where it is wrong — and precisely where the largest
  losses occur.
- **Risk:** **highest-risk module in the framework.** A miscalibrated regime detector doesn't
  degrade signals gracefully; it inverts them, systematically firing fades into trends.
- **Do not trade when:** `regime == TRANSITION`, or before calibrating on the instrument.

### R-3 · Failed-breakout entry (S-2)

- **Why:** the corpus's best-supported mechanism (M-3, Q7).
- **Supporting:** Brooks p128/p138/p170/p249/p320; Edwards & Magee p228; Schabacker — 15 books.
- **Disagreeing:** O'Neil, Weinstein, Minervini trade breakouts rather than their failures — but
  on different timeframes and instruments (§4.2), so the conflict is conditional, not absolute.
- **Expected edge:** medium-high on mechanism; **unknown** on any specific parameterisation
  (H-3).
- **Failure conditions:** in a strong trend, what looks like a failed breakout is a pullback, and
  fading it means trading against the dominant force. The regime gate exists precisely to prevent
  this — and if the regime gate is wrong, this rule is where the damage lands.
- **Risk:** counter-trend by construction, so stops are hit fast when wrong.
- **Do not trade when:** regime is not `RANGE`; near high-impact news (unfilterable in Pine).

### R-4 · Pullback continuation (S-1)

- **Why:** best-evidenced setup in the library — measured *and* consensus (C-07, Q9).
- **Supporting:** Brooks p99 (best reward:risk); Bulkowski measured (flags 4%, pennants 2%
  break-even failure); Elder; Weinstein; Minervini; Teo; Velez & Capra.
- **Disagreeing:** none.
- **Expected edge:** **highest prior confidence in the framework** (H-1).
- **Failure conditions:** a pullback that becomes a reversal; the 50% depth threshold is
  `[CONSTRUCTED]` and may be wrong for gold.
- **Risk:** moderate — trades with the trend, so failures are usually orderly.
- **Do not trade when:** regime is `RANGE` or `TRANSITION`; HTF disagrees.

### R-5 · Volatility-normalised stops

- **Why:** §4.3 synthesis of Brooks (fixed ticks) and Edwards & Magee (instrument-scaled),
  supported by Natenberg's volatility clustering.
- **Supporting:** Edwards & Magee p480/p509; Natenberg (theory).
- **Disagreeing:** Brooks uses fixed tick counts — but for a single instrument he knows intimately.
- **Expected edge:** medium; mainly *variance reduction* across volatility regimes, not return
  improvement (H-7).
- **Failure conditions:** volatility spikes widen stops just as risk rises — ATR is backward-looking.
- **Do not trade when:** ATR is at an extreme percentile without regime confirmation.

### R-6 · Risk-derived position sizing

- **Why:** C-10. **The best-sourced rule in the framework** — mechanism *and* numbers.
- **Supporting:** Gorman & Kennedy p35; Elder (2%/6%); Brooks p129; Minervini.
- **Disagreeing:** 1% vs 2% is asserted by all, derived by none.
- **Expected edge:** does not create edge; it **prevents ruin**, which is strictly more important.
- **Failure conditions:** gap risk and slippage can exceed the modelled stop, so realised risk
  exceeds nominal risk. Gold gaps over weekends.
- **Do not trade when:** never disable this.

### R-7 · Confidence score threshold

- **Why:** the brief requires it.
- **Supporting:** **nothing.** No book proposes, weights, or validates a composite score.
- **Disagreeing:** Brooks p178 actively warns that probability and reward:risk are negatively
  coupled — which is why R:R is excluded from the score.
- **Expected edge:** **unknown, plausibly zero.**
- **Failure conditions:** correlated components (regime, HTF and structure all measure trend
  agreement) inflate scores for a single underlying fact — the score's most likely defect.
- **Do not trade on score alone.** Until H-8's decile test passes on 300+ out-of-sample trades,
  treat it as decoration. If deciles don't order, **delete the module rather than retune it.**

---

## 2. Mathematical logic (Deliverable 8)

**Expectancy**, in units of risk `R`:
```
E[R] = p · w − (1 − p) · l          where l = 1 by construction (stop = 1R)
E[R] = p · w − (1 − p)
```
Break-even requires `p > 1 / (1 + w)`. At `w = 2` (target 2R): `p > 0.333`.
Gorman & Kennedy p35 state the same thing in words: right 40% of the time suffices at good R:R.

**The coupling constraint (C-11, Brooks p178).** `p` is a *decreasing* function of `w`:
```
E[R](w) = p(w) · w − (1 − p(w))
```
Maximising over `w` requires knowing `p(w)` empirically. **This is why the framework fixes targets
at 1R/2R and measures, rather than optimising `w` against a `p` assumed constant** — that
assumption is the standard error in retail system design.

**Position size:**
```
size = (equity × risk_fraction) / (|entry − stop| × point_value)
```

**ATR normalisation:** every distance is `k × ATR(14)`, making thresholds dimensionless and
transferable across instruments and volatility regimes.

**Regime slope:** `slope = (EMA[0] − EMA[10]) / ATR` — dimensionless price-change-per-10-bars in
volatility units.

**Confidence score:** `score = Σ wᵢ · cᵢ`, `Σ wᵢ = 100`. **Weights chosen, not derived.** A weighted
sum of correlated indicators is not a probability, and must not be read as one.

---

## 3. Statistical assumptions, and which are false (Deliverable 9)

| Assumption | Status | Consequence if violated |
|---|---|---|
| Returns are i.i.d. | **FALSE** — Natenberg documents volatility clustering | Naive significance tests overstate confidence; use block bootstrap |
| Returns are normal/lognormal | **FALSE** — Natenberg: fat tails | Tail losses exceed model; position sizing understates worst case |
| Bulkowski's rates apply to gold intraday | **FALSE** — daily US stocks | **Rankings only.** Never use as expected win rates |
| Pattern outcomes are independent | Doubtful — patterns cluster in regimes | Effective sample « nominal sample |
| Parameters are stationary | Doubtful | Requires walk-forward, not a single split |
| Score components are independent | **FALSE** — regime/HTF/structure all measure trend | Score inflation; the most likely defect in R-7 |
| The library is a random sample of trading knowledge | **FALSE** | ~25% of it is one author (Brooks); survivorship-biased toward published, successful-sounding methods |

**Bulkowski's own three caveats travel with every number he supplies:** perfect trades measured to
the ultimate extreme, not tradeable rules; variable and sometimes tiny sample sizes; US stocks on
daily bars.

---

## 4. Risk model (Deliverable 10)

| Layer | Rule | Source |
|---|---|---|
| Per trade | 1% of equity (2% max) | Elder; Gorman & Kennedy p35 `[SOURCED]` |
| Stop | structural extreme ± 0.5 ATR | Bulkowski p442; Brooks p145 `[SOURCED]` mechanism |
| Sizing | risk ÷ stop distance | C-10 `[SOURCED]` |
| Concurrent | max 2 positions (2% total) | `[CONSTRUCTED]` |
| Daily | stop after −3% | `[CONSTRUCTED]` (Elder's 6% is monthly) |
| Invalidation | stop hit, or regime flips against | `[MECHANISM]` |
| Time stop | 20 bars | `[CONSTRUCTED]` |

**Risks the model does not cover, stated plainly:**
- **Gap risk.** Gold gaps over weekends and on news. Realised loss can exceed 1R. No book in this
  library models it.
- **Slippage and spread.** Not modelled anywhere in this framework. On intraday gold these
  frequently decide the sign of the result — as your own NinjaTrader Phase 0 work established.
- **Correlation.** Two "independent" positions in gold are one position.
- **Regime-change clustering.** Losses arrive in runs, not independently. Risk of ruin is
  materially higher than an i.i.d. calculation suggests.

**Ruin arithmetic**, straight from Gorman & Kennedy p35: at 25% per trade, four consecutive losses
ends the account. At 1%, a 20-loss run costs ~18% — survivable. That asymmetry is the entire
argument for small fractional risk, and it is the one piece of this framework that needs no testing.

---

*Phase 11 complete. Deliverables 8, 9, 10 included above.*
