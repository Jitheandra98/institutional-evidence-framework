# Deliverable 7 — Adversarial Self-Critique
### Phase 12

Written as an institutional reviewer trying to reject this framework. Findings are ordered by
severity. Each ends with a verdict: **KILL**, **QUARANTINE**, or **KEEP**.

---

## F-1 · The library does not support the thing it was asked to build — **KILL (already applied)**

**Charge.** The brief specifies a Liquidity Engine, Order Blocks, Fair Value Gaps, Institutional
Bias and Session Logic, and forbids invention. Those concepts appear **zero times** in 4.8M words.
A framework claiming those modules on this evidence base would be fabricated.

**Verdict: KILL** — those modules do not exist in the sourced core. The user then explicitly asked
for the material anyway; it was supplied, uncited, in a physically separate script, defaulted off,
firing no entries. That is the most honest available resolution, but note it remains **unvalidated
material in the user's hands**, and the mitigation is procedural rather than evidential.

---

## F-2 · Most numbers are mine, not the library's — **KEEP, with the ratio disclosed**

**Charge.** 4 rules `[SOURCED]`, 11 `[MECHANISM]`, 6 `[CONSTRUCTED]`. The library supplies
mechanisms; nearly every *threshold* — squeeze ratio, slope bounds, penetration depth, pullback
depth, zone width, score weights — was chosen by me. A reader skimming the citations could easily
conclude the framework is book-derived. It is book-*inspired* and author-*parameterised*.

**Aggravating:** the citations are real, which makes the unsourced numbers look more authoritative
by adjacency. This is the document's most dangerous property.

**Verdict: KEEP** only because every such number carries a `[CONSTRUCTED]` tag at its point of use
and the ratio is stated in Deliverable 4's header. If those tags are ever stripped, the framework
becomes misleading.

---

## F-3 · The confidence score is probably worthless — **QUARANTINE**

**Charge.** No source proposes it. Weights are invented. Worse, the components are **strongly
correlated**: `scRegime`, `scHTF` and `scStruct` (50 of 100 points) all measure "is the trend
aligned?". A single underlying fact is counted three times, so scores cluster high on trending bars
regardless of setup quality — and the score will *appear* to work in a trending sample purely
because trends trend.

**Partial defence:** reward:risk was deliberately excluded to avoid the Brooks p178 double-count.
That removes one known error but not this one.

**Verdict: QUARANTINE.** Threshold defaults to 60 but the score must be treated as decoration until
H-8's decile test passes on 300+ out-of-sample trades. **If deciles do not order monotonically,
delete the module.** Retuning a non-predictive score on the same data is precisely how v19 reached
417 inputs.

---

## F-4 · Bulkowski's statistics are being used outside their domain — **KEEP, narrowly**

**Charge.** The one measured source is US stocks, daily bars, breakout-to-ultimate-extreme
*perfect trades* (his p31: the 69% figure is "253 perfect trades"). The target is intraday XAUUSD.
Using flags-4%/pennants-2% to set score weights is a cross-domain transfer with no validation.

**Verdict: KEEP**, but strictly as **ordinal ranking** — continuation ranked above reversal — never
as expected performance. Stated in C-04, Q9 and R-4. If H-1 fails on gold, the ordering is wrong
and `scSetup` must be rebuilt from your own data.

---

## F-5 · Al Brooks is ~25% of the corpus — **KEEP, with the bias disclosed**

**Charge.** Roughly 1.2M of 4.8M words are one author. "Consensus" partly measures how much Brooks
wrote. Two of three setups (S-1, S-2) are essentially his, and his instrument is 5-minute Eminis.

**Mitigation applied:** all consensus counted in *books*, not mentions, specifically for this reason.
**Residual risk:** book-counting reduces but does not remove it — Brooks contributes 4 of 50 books,
so he is still overweight at the book level too.

**Verdict: KEEP** with disclosure. A genuinely independent corpus would test this properly.

---

## F-6 · Survivorship and publication bias in the corpus itself — **UNFIXABLE, disclosed**

**Charge.** Fifty published trading books are not a random sample of trading knowledge. Methods
that failed are not written up; authors profit from books regardless of whether the method works.
Bulkowski is the only author who reports failure rates prominently — and his are the least
flattering numbers in the library. That correlation is itself evidence of the bias.

**Verdict: UNFIXABLE from within the library.** It is the strongest general argument for treating
every hypothesis in Deliverable 3 as genuinely open.

---

## F-7 · Repainting risks — **KEEP, with two residual admissions**

**Charge.** Reviewed against the four standard defects. HTF uses `lookahead_off` + `[1]`; swings
use `ta.pivothigh/low` (lagging, not back-dated); divergence uses confirmed pivots; signals gated
by `barstate.isconfirmed`.

**Residual, admitted:**
1. `rangeHi/rangeLo` are rolling extremes, so a range boundary *changes as the window rolls*. The
   trap detector's reference level is therefore not fixed the way a human-drawn range would be.
   Not repainting — history doesn't change — but it is not what a book means by "a range".
2. The `pivotLen`-bar lag means trend state is always stale. Real, unavoidable, documented.

**Verdict: KEEP.** No lookahead. But (1) is a genuine semantic weakness in the core edge candidate.

---

## F-8 · A logic bug was found in the trap engine — **FIXED, and it is instructive**

**Charge.** The first implementation set `rangeHi = ta.highest(high, rangeLen)[1]`, then tested
`high[1] > rangeHi`. Since that window *includes* `high[1]`, the condition was unsatisfiable —
**S-2 could never fire.** A second defect: `trapWindow` was declared as an input and never used, so
the documented multi-bar window was actually a single-bar check.

Both fixed (`[2]` indexing; `ta.barssince`-based window).

**Why this matters beyond the bug:** on a chart, a never-firing setup looks identical to a highly
selective one. Neither the dashboard nor visual inspection would have caught it. **Any signal count
of zero must be treated as a suspected bug until proven to be selectivity.**

**Verdict: FIXED.** But it is direct evidence that the script is unverified — see F-9.

---

## F-9 · The script has never been compiled or run — **OPEN, the largest practical risk**

**Charge.** `IEF_v1.0.pine` was written and statically reviewed, not compiled. I have no Pine
compiler here. Static checking caught brackets, comma-joined statements and unused identifiers; it
cannot catch type errors, `na`-handling faults, series/simple mismatches, or the runtime behaviour
of `timeframe.from_seconds` and `ta.barssince` in this context. F-8 shows that real logic bugs were
present and that only close reading found them.

**Verdict: OPEN.** Compile on TradingView before drawing any conclusion. Expect errors.

---

## F-10 · No transaction costs anywhere — **OPEN**

**Charge.** No spread, commission or slippage in the framework or the built-in tracker. The
tracker's "Exp R" is therefore an upper bound that will never be realised. On intraday gold, costs
routinely flip the sign — your own NinjaTrader Phase 0 finding.

**Aggravating:** S-2 enters on a reversal close, exactly where spreads widen.

**Verdict: OPEN.** The dashboard's Exp R must be read as gross, and gross is not a result.

---

## F-11 · The performance tracker is not a backtest — **KEEP, relabelled**

**Charge.** §12 forward-walks one position at a time with no costs, no fills modelling, and an
`if hitStop or hitT2` check that cannot resolve which came first *within* a bar — on a bar that
spans both, it books the stop, biasing results downward (mildly conservative, but wrong).

**Verdict: KEEP** as bookkeeping, explicitly labelled "raw" in the dashboard. Real validation
requires exported data and offline analysis, not a Pine table.

---

## F-12 · Regime thresholds are unvalidated and failure is not graceful — **QUARANTINE**

**Charge.** `slopeTrend = 0.10`, `slopeFlat = 0.05`, `maLen = 50` have no source. Weinstein's 30-week
MA is for weekly equities. The regime gate decides *which strategy fires* — so a miscalibrated
detector does not degrade signals, it **inverts** them, firing range-fades into trends.

**Verdict: QUARANTINE.** Calibrate first (H-4), before anything else in the research agenda.

---

## F-13 · Data-mining risk in the plan itself — **KEEP, with discipline imposed**

**Charge.** Ten hypotheses × parameter grids over one instrument will produce false positives at
α = 0.05 by construction.

**Verdict: KEEP** only because Deliverable 3 pre-commits to holdout, walk-forward, surface-not-peak
reporting, multiplicity correction, and a pre-registered primary hypothesis (H-1). **If that
discipline is abandoned, the framework becomes a curve-fitting engine with citations.**

---

## What survives

| Component | Verdict | Confidence |
|---|---|---|
| Risk engine / position sizing | **KEEP** | high — sourced, and doesn't need to predict |
| Structural trend definition | **KEEP** | high — strong consensus |
| Failed-breakout mechanism | **KEEP** | medium-high mechanism, low parameterisation |
| Pullback continuation (S-1) | **KEEP** | highest of the three setups |
| ATR normalisation | **KEEP** | medium-high |
| Bulkowski ordinal ranking | **KEEP** | medium, domain-limited |
| Squeeze → expansion | **KEEP** | medium |
| Regime engine | **QUARANTINE** | low until calibrated |
| Confidence score | **QUARANTINE** | very low |
| SMC / unsourced layer | **QUARANTINE** | none — untested by construction |
| Elliott wave counting | **KILLED** | not falsifiable (§4.4) |
| Gap classification | **KILLED** | retrospective |
| Institutional attribution | **KILLED** | unobservable from price |
| News filter | **NOT BUILT** | impossible in Pine |

---

## The one-sentence honest summary

**This is a well-sourced research instrument with an untested core, an unvalidated score, an
uncompiled script, and no cost model — and its main value to you is the ten falsifiable hypotheses
in Deliverable 3, not the indicator.**

The strongest single finding in the whole exercise is not a rule. It is that **the library you own
does not contain the method you have been building toward** — and that the mechanisms you actually
need (traps, retests, zones) are in it already, better documented, under older names, with the only
measured data attached.

---

*Phase 12 complete. 13 findings: 3 killed, 4 quarantined, 3 open, 2 fixed, 1 unfixable.*
