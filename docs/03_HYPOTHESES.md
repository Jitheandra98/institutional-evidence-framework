# Deliverable 3 — Testable Hypotheses
### Phase 6

Each hypothesis states its source, an exact measurable form, a null, a test, and the result that
would kill it. **None has been tested.** They are the research agenda, not findings — this
distinction is the whole point of writing them before writing the indicator.

Notation: `ATR(n)` average true range; `H_k`/`L_k` the k-th most recent confirmed swing high/low
(n-bar fractal, n=3 default); `R` = risk unit = |entry − stop|; `MFE`/`MAE` = maximum favourable /
adverse excursion.

---

## H-1 · Continuation setups outperform reversal setups

**Source:** Bulkowski, MEASURED — flags 4% / pennants 2% break-even failure vs. reversal patterns
5–11%; Brooks p99 on pullback reward:risk. Knowledge Base C-04, Q9.

**Measurable form.** On instrument X, timeframe T: trades taken on a pullback within an
established trend (H-4 definition) have a higher expectancy in R than trades taken on a
counter-trend reversal signal, over the same period.

**Null:** expectancy difference ≤ 0.
**Test:** classify every signal as continuation or reversal; compare mean R with a bootstrap CI on
the difference; require n ≥ 100 per class.
**Kills it:** reversal expectancy ≥ continuation expectancy, or the CI spans zero at n ≥ 100.
**Prior confidence:** high — it is the corpus's best-evidenced asymmetry, with measurement and
consensus agreeing.
**Risk:** Bulkowski's data is daily US equities. Intraday gold may not preserve the ordering.

---

## H-2 · Breakout volume expansion does *not* improve outcomes

**Source:** Bulkowski p262, MEASURED null — directly contradicting O'Neil p58, Weinstein, Schabacker,
Edwards & Magee. Knowledge Base §4.1.

**Measurable form.** Partition breakout signals by breakout-bar volume ≥ 1.5 × SMA(volume, 20).
Expectancy in R does not differ between partitions.

**Null (note the inversion):** here the *consensus* view is the alternative hypothesis; Bulkowski's
null is what we expect to fail to reject.
**Test:** two-sample comparison of mean R, bootstrap CI, n ≥ 100 per partition.
**Kills Bulkowski's null:** high-volume partition shows materially higher expectancy with a CI
excluding zero.
**Special caution:** on XAUUSD spot, "volume" is broker tick count, not traded contracts. A
positive result here may be a broker-feed artefact rather than a market fact. Prefer testing on
futures (GC/MGC) where volume is real. **No book in this library addresses this distinction.**

---

## H-3 · Failed breakouts are tradeable in the reverse direction

**Source:** Brooks (p128, p138, p170, p249, p320); Edwards & Magee p228; Schabacker. CONSENSUS,
15 books. Knowledge Base M-3, Q7.

**Measurable form.** Given a range `[RL, RH]` held for ≥ `k` bars, if price closes beyond `RH`
and then closes back below `RH` within `m` bars, a short entered at that re-entry close with stop
above the penetration extreme has positive expectancy.

**Constructed parameters requiring calibration:** `k ∈ {10, 20, 30}`, `m ∈ {1, 2, 3, 5}`,
minimum penetration `∈ {0.1, 0.25, 0.5} × ATR(14)`. **No book supplies any of these.**
**Null:** expectancy ≤ 0 after costs.
**Test:** grid over (k, m, penetration) with walk-forward; report the full surface, not the best
cell.
**Kills it:** no contiguous region of the parameter surface is positive out-of-sample. Isolated
positive cells surrounded by negative ones are overfitting, not edge.
**Prior confidence:** medium-high on mechanism, low on any specific parameterisation.

---

## H-4 · Structural trend state conditions signal quality

**Source:** C-01, C-02, C-12; the §4.2 resolution that O'Neil and Brooks disagree only because
they operate in different regimes.

**Measurable form.** Define `trend_up` ⟺ `H_1 > H_2` and `L_1 > L_2`. Long continuation signals
taken while `trend_up` have higher expectancy than identical signals taken while `¬trend_up`.

**Null:** no expectancy difference by trend state.
**Test:** stratify all long signals by trend state at signal time; compare.
**Kills it:** trend state does not separate outcomes — which would invalidate the framework's
central gating mechanism and require rebuilding around something else.
**Prior confidence:** high on the concept; the fractal length `n` is `[CONSTRUCTED]`.

---

## H-5 · Volatility contraction precedes expansion

**Source:** M-4 — O'Neil, Minervini, Weinstein (p115, volume contracted >75%), Brooks (tight
trading range), Bulkowski (flags/pennants measured). STRONG.

**Measurable form.** When `ATR(5) / ATR(20) < c` for at least `j` consecutive bars, the
distribution of `|close[t+p] − close[t]| / ATR(20)` is stochastically larger than unconditional.

**Constructed:** `c ∈ {0.6, 0.7, 0.8}`, `j ∈ {3, 5, 10}`, `p ∈ {5, 10, 20}`.
**Null:** conditional and unconditional distributions are identical.
**Test:** Kolmogorov–Smirnov on the two distributions, plus effect size. **Direction-free** — this
hypothesis predicts *magnitude*, not direction, and must not be tested as a directional signal.
**Kills it:** no separation at any (c, j, p).
**Prior confidence:** high — this is volatility clustering, independently supported by Natenberg.

---

## H-6 · Retest entries improve reward:risk but select worse outcomes

**Source:** the §4.5 contradiction — Edwards & Magee p506 and Brooks favour the retest;
Bulkowski measured that *"throwbacks hurt performance"* (p34, ~50% occurrence, ~10 days, p61).

**Measurable form.** Two entry modes on the same signals: (A) enter at breakout close;
(B) enter on retest of the breakout level within `q` bars. Then **B has smaller mean R-distance to
stop, and lower mean MFE in ATR units, than A.**

**Null:** the two modes do not differ on either dimension.
**Test:** paired comparison on signals where both modes triggered; report the two dimensions
*separately*. Collapsing them into net expectancy hides the trade-off and is the mistake to avoid.
**Kills it:** B is better or worse on both dimensions simultaneously — which would resolve the
contradiction outright rather than confirm it as a trade-off.
**Prior confidence:** medium. This is the most interesting open question the library produced,
because two credible sources genuinely disagree and both may be right.

---

## H-7 · Volatility-normalised stops outperform fixed stops

**Source:** the §4.3 resolution — Brooks' fixed Emini ticks vs Edwards & Magee's instrument-scaled
stops (p480, p509); Natenberg on volatility clustering. **This is a synthesis; no single book
states it.**

**Measurable form.** Stops at `s × ATR(14)` produce higher expectancy than stops at a fixed point
distance, across a volatility-varied sample.

**Constructed:** `s ∈ {1.0, 1.5, 2.0, 2.5, 3.0}`.
**Null:** no difference.
**Test:** hold entry logic constant, vary only the stop rule; stratify results by volatility
regime — the effect should appear specifically in the high- and low-volatility strata.
**Kills it:** fixed stops match or beat ATR stops within each volatility stratum.
**Prior confidence:** medium-high on mechanism, but note this is *derived*, not sourced.

---

## H-8 · A composite confidence score orders outcomes monotonically

**Source:** **none.** The brief requires a 0–100 score. No book in this library proposes one,
supplies weights, or validates a composite. This hypothesis is entirely `[CONSTRUCTED]` and is the
framework's most fragile element.

**Measurable form.** Bucketing signals by score decile, mean R is monotonically non-decreasing
across deciles.

**Null:** score deciles do not order outcomes — i.e. the score is noise.
**Test:** decile analysis with ≥ 30 trades per decile (so ≥ 300 trades minimum); Spearman
correlation between score and realised R with a permutation p-value.
**Kills it:** non-monotonic ordering, or Spearman CI spanning zero.
**Prior confidence:** **low, and deliberately so.** Every component weight is chosen by me, not
derived. A weighted sum of correlated inputs can easily produce a number that looks discriminating
and orders nothing. Treat a passing result with suspicion until it survives out-of-sample.

**Additional constraint carried from C-11 (Brooks p178):** probability and reward:risk are
negatively coupled. A score that adds "good R:R" and "high probability" as independent positive
terms is double-counting and will be systematically wrong at the extremes. The scoring design in
Deliverable 4 must not do this — and must be checked that it doesn't.

---

## H-9 · Multi-timeframe alignment improves expectancy

**Source:** Elder's Triple Screen (*Trading for a Living*, OCR-recovered); Weinstein's
weekly-then-daily workflow. CONSENSUS but **unmeasured anywhere**.

**Measurable form.** Signals where the higher-timeframe trend state (H-4 on timeframe `T_high`)
agrees with the signal direction have higher expectancy than those where it disagrees.

**Constructed:** the ratio `T_high / T`. Elder asserts roughly 5:1; he does not derive it.
**Null:** no expectancy difference by HTF agreement.
**Test:** stratify by HTF agreement; also test the ratio itself over {3, 4, 5, 6, 8}.
**Kills it:** no separation — which would mean the MTF cascade adds complexity for nothing.
**Prior confidence:** medium. Widely believed, never measured in this library, and a plausible
candidate for a belief that survives on intuition. Worth testing precisely because it is
load-bearing in most retail systems.

---

## H-10 · Signal density is inversely related to signal quality

**Source:** **none directly.** Inferred from the corpus's repeated selectivity theme (Minervini,
O'Neil, Elder) and from Bulkowski's finding that stricter pattern criteria improve outcomes.

**Measurable form.** Ranking configurations by signals-per-month, expectancy in R is negatively
correlated with signal frequency across configurations.

**Null:** no relationship.
**Test:** run the parameter grid; scatter expectancy against frequency; report the correlation.
**Kills it:** flat or positive relationship.
**Why it matters to you specifically:** this is the hypothesis that most directly addresses the
v19 failure mode — 417 inputs producing many signals of low individual quality. If H-10 holds on
your data, it is a quantitative argument for the lean design, and the argument would be *yours*,
measured, rather than borrowed.

---

## Testing discipline

These apply to all ten and are **not** derived from the library — no source in it describes
walk-forward analysis, out-of-sample discipline, or multiple-comparison correction (§6.4). They
are supplied by me:

1. **Split before looking.** Hold out the final 30% of data untouched until the parameter set is frozen.
2. **Walk-forward, not single-split.** Rolling in-sample optimise → out-of-sample evaluate.
3. **Report the surface, not the peak.** A robust edge is a broad plateau. A sharp peak is overfitting.
4. **Correct for multiplicity.** Testing 10 hypotheses × a parameter grid guarantees false
   positives at α = 0.05. Apply a correction or pre-register the primary hypothesis (recommend: H-1).
5. **Cost first.** Model spread, commission and slippage before evaluating any result. On intraday
   gold this frequently decides the sign of the outcome — as your NinjaTrader Phase 0 work already
   established.
6. **Minimum n.** No conclusion below 100 trades per cell; 300+ for the H-8 decile analysis.

**Recommended order:** H-4 first (it gates everything else), then H-1, then H-5, then H-3.
Test H-8 last — a confidence score built on untested components is meaningless, and testing it
early risks tuning the score to noise and then believing it.

---

*Phase 6 complete. Ten hypotheses, zero tested. That is the correct state at this stage.*
