# Institutional Evidence Framework (IEF)

A trading framework synthesised from a 50-source library — **16,167 pages, 4.8M words, plus 1,797
pages recovered by OCR** — under one binding rule: nothing is asserted that cannot be traced to a
book and page, and anything that cannot be traced says so.

---

## Read this first

Three findings matter more than the indicator:

1. **Your library is a classical technical-analysis and price-action library.** It is not a Smart
   Money / ICT / order-flow library. `order block`, `fair value gap`, `volume profile`,
   `point of control` and `killzone` appear **zero times** in 4.8M words.
2. **The mechanisms you want are already in it, under older names** — and better documented.
   Liquidity sweep = failed breakout (15 books). Order block = supply/demand zone (31 books).
   Mitigation = throwback, the one thing in the whole library that is actually **measured**.
3. **Exactly one source measures anything.** Bulkowski's *Encyclopedia of Chart Patterns* reports
   sampled base rates. The other 49 assert. That asymmetry shaped every design decision here.

**Nothing in this framework has been tested.** The indicator is a research instrument for
generating falsifiable results. Its most valuable output is the ten hypotheses in Deliverable 3.

---

## Deliverables

| # | Document | Phase |
|---|---|---|
| 0 | Corpus Audit — what's really in the folder (kept private: it lists the library's files) | pre-work |
| 1 | Master Knowledge Base — concepts, merges, contradictions, consensus (kept private: it quotes the books at length) | 1, 2, 3, 5 |
| 2 | [Market Model](docs/02_MARKET_MODEL.md) — the eleven questions | 4 |
| 3 | [Hypotheses](docs/03_HYPOTHESES.md) — **the real deliverable** | 6 |
| 4 | [Trading Framework](docs/04_FRAMEWORK.md) — deterministic rules + confidence score | 7, 8 |
| 5 | [Pine Architecture](docs/05_ARCHITECTURE.md) | 9 |
| 6 | [Validation, Mathematics, Risk Model](docs/06_VALIDATION.md) | 11 |
| 7 | [Adversarial Self-Critique](docs/07_SELF_CRITIQUE.md) | 12 |
| 8 | [Unsourced SMC/ICT Layer](docs/08_UNSOURCED_LAYER.md) — ⚠ no citations | on request |
| — | [`pine/IEF_v1.0.pine`](pine/IEF_v1.0.pine) — core indicator | 10 |
| — | [`pine/IEF_SMC_v1.0.pine`](pine/IEF_SMC_v1.0.pine) — quarantined context layer | 10 |

**Research data (not included):** the knowledge base (9,363 cited passages, 58 measured pattern records,
2,135 ranked terms) quotes copyrighted books, so it stays private. The scripts in `scripts/` rebuild it
from your own copies of the books.

**Reproduce any claim:**
```bash
python3 scripts/q.py 'failed breakout' RULE 20
```

---

## User manual

### Install
1. TradingView → Pine Editor → paste `pine/IEF_v1.0.pine` → Add to chart.
2. **Expect compile errors on first paste.** The script has never been compiled (self-critique F-9).
3. Optional: add `pine/IEF_SMC_v1.0.pine` as a *second* indicator. Never merge the two.

### Reading the chart
- **MA line** — teal in uptrend regime, red in downtrend, grey in range/transition
- **Grey background** — RANGE regime; only failed-breakout signals may fire here
- **Triangles** — confirmed signals (closed bar only)
- **Label** — setup, score, position size, stop, T1, T2
- **Dashboard** (top right) — regime, trend, ATR, volatility percentile, squeeze, HTF, score, raw stats
- **Debug table** (bottom right) — swing values, range boundaries, trap flags, score components

### The three setups
| | Setup | Fires in | Evidence |
|---|---|---|---|
| **S-1** | Trend pullback continuation | TREND_UP / TREND_DOWN | strongest — measured + consensus |
| **S-2** | Failed breakout reversal | RANGE only | best mechanism (15 books), constructed parameters |
| **S-3** | Squeeze expansion breakout | not RANGE | medium |

### First-session checklist
1. Set **equity** and **point value** correctly — sizing is wrong otherwise.
2. Leave **volume off** on spot XAUUSD (see Knowledge Base §4.1).
3. Turn **debug on** and watch for a bar or two.
4. **If S-2 never fires, suspect a bug before assuming selectivity** (F-8).
5. Do not trade it. Collect data.

---

## Optimisation guide (Deliverable 11)

**Order matters.** Calibrate in this sequence, because each stage gates the next:

1. **`pivotLen`** — everything structural depends on it. Sweep 2–10; pick the *middle of a stable
   plateau*, not the peak.
2. **Regime thresholds** (`maLen`, `slopeTrend`, `slopeFlat`) — the highest-risk module (F-12).
   Validate by eye against periods you already know were trends or ranges.
3. **S-1 parameters** (`pullbackPct`, `stopBuf`) — test H-1 first; it has the highest prior.
4. **S-2 parameters** (`rangeLen`, `pokeMin`, `trapWindow`) — test H-3; report the whole surface.
5. **Score weights** — last, and only if H-8's decile test passes. Otherwise delete the module.

**Rules that make this optimisation rather than curve-fitting:**
- Hold out the last 30% of data before you look at anything.
- Walk forward; never a single split.
- A robust parameter is a **broad plateau**. A sharp peak is noise, and adjacent-cell instability
  is the tell.
- Model spread, commission and slippage **before** evaluating anything (F-10).
- 100+ trades per cell minimum; 300+ for the score deciles.
- Every added input must earn its place by improving out-of-sample results. This is the constraint
  v19 lacked.

---

## Future improvements (Deliverable 12)

**Do these first**
1. Compile and debug the script (F-9).
2. Export signals to CSV and analyse offline — Pine cannot do real validation (F-11).
3. Add a cost model (F-10).
4. Calibrate the regime engine (F-12).

**Then**
5. Test H-1, then H-4, H-5, H-3 in that order.
6. Test H-11 — do order blocks actually beat plain swing S/R? Decide the SMC layer's fate on data.
7. Replace `scSetup` weights with base rates measured on *your* instrument, retiring Bulkowski's
   stock-derived ordering.

**Later**
8. OCR-recovered sources (Elder, Douglas, Frost & Prechter, Neely, Velez) are now searchable —
   re-mine and extend the psychology and wave-rule concepts.
9. Multi-instrument validation: if an edge exists only on XAUUSD, it is probably fitted.
10. Consider a NinjaTrader port only *after* an edge is demonstrated — not before.

---

## Research journal (Deliverable 13)

| Step | Finding |
|---|---|
| Located library | A private collection of 96 files outside the project folder (not included) |
| Extracted | 88 text-bearing files → 16,167 pages, 4,788,884 words |
| Audited | Only ~53 distinct readable trading sources; 8 duplicate groups; 12 image-only scans; 2 unopenable |
| **Key negative finding** | ICT/SMC/volume-profile vocabulary: **zero occurrences**. Brief's premise was wrong |
| Corrected myself | First audit scored "Order Blocks" 5 books — that was *supply/demand zone* synonyms only. Literal term: zero |
| OCR | macOS Vision (no Homebrew present); recovered Elder 91,617w, Frost & Prechter 68,620w, Douglas 78,087w, Velez 66,366w, + more |
| Mined | 9,363 cited passages: 4,895 quantified / 3,124 rules / 1,344 definitions |
| Structured | Bulkowski's RESULTS SNAPSHOT tables → 58 measured pattern records |
| Consensus | Derived bottom-up (2,135 terms) rather than from the brief's list, ranked by book count |
| Found a real contradiction | Bulkowski p262 **measured** that breakout volume doesn't help — contradicting O'Neil, Weinstein, Schabacker, Edwards & Magee |
| Built | Framework: 4 `[SOURCED]`, 11 `[MECHANISM]`, 6 `[CONSTRUCTED]` rules |
| Found bugs in my own code | Trap engine could never fire (window included its own breakout bar); `trapWindow` input unused. Both fixed |
| Self-critique | 13 findings: 3 killed, 4 quarantined, 3 open, 2 fixed, 1 unfixable |

---

## Remaining unknowns (Deliverable 14)

**Unknowable from this library**
- Any base rate for intraday XAUUSD — every measured figure is US stocks, daily bars
- The quantity of resting liquidity at any level (location is knowable; size is not)
- When a trend will exhaust (all listed signs are coincident or lagging)
- Whether order blocks or FVGs add anything beyond classical S/R and gaps
- Whether volume expansion helps on *any* instrument other than the double bottoms Bulkowski tested
- Correct regime boundaries — no book supplies one

**Unknown until tested**
- Every hypothesis H-1 … H-13
- Whether the confidence score orders outcomes at all
- Whether the framework is profitable after costs
- Whether continuation really beats reversal on gold as it does on stocks

**Known to be missing**
- News filtering (impossible in Pine)
- Order-flow, footprint, DOM, volume profile (absent from the library)
- Machine learning (2 passing mentions in 50 books)
- Walk-forward methodology (**zero** mentions — the discipline in Deliverable 3 is mine, not theirs)

---

## Honest bottom line

You asked for an institutional-grade framework built from your library. What your library actually
supports is a **classical price-action and chart-pattern framework with one genuine statistical
spine (Bulkowski) and a large number of unmeasured practitioner assertions.** That is what was
built, and every gap between that and the brief is labelled rather than papered over.

The indicator is the least valuable artefact here. The valuable ones are: the audit that told you
what you actually own, the 9,363 cited passages, the measured pattern database, the contradictions
worth knowing about, and ten hypotheses that can be tested and killed.

**Do not trade this. Test it.**

---

*Built 2026-08-06/07 · Pine Script v6 · sources: 50 books, 16,167 pages, 4.8M words*

## About

Built by Jitheandra Subramaniam with AI coding agents (Claude Code), directed and reviewed by me. Part of my portfolio: [github.com/Jitheandra98](https://github.com/Jitheandra98).

© 2026 Jitheandra Subramaniam. All rights reserved. This code is shared for viewing; no license to copy, modify or redistribute it is granted.
