# Deliverable 5 — Pine Script Architecture
### Phase 9

Design fixed before code was written. Implementation: `pine/IEF_v1.0.pine` (452 lines, ~30 inputs)
and the quarantined `pine/IEF_SMC_v1.0.pine`.

---

## 1. Layering

```
§1  Data Layer          OHLCV + one HTF series (lookahead_off, [1]-indexed)
§2  Volatility Engine   ATR, fast ATR, ratio, percentile, squeeze, expansion
§3  Structure Engine    pivots → h1/h2/l1/l2 → trend state → BOS
§4  Regime Engine       EMA + normalised slope + structure → 4 regimes
§5  HTF Filter          closed-bar HTF trend agreement
§6  Trap Engine         range boundary → poke → close back inside
§7  Momentum Engine     RSI, 10-bar momentum, confirmed-pivot divergence
§8  Volume Engine       relative volume (OPTIONAL, off by default)
§9  Setups              S-1 pullback · S-2 failed breakout · S-3 squeeze breakout
§10 Stops/Targets/Size  ATR-buffered structural stops, R multiples, risk-derived size
§11 Confidence Score    7 weighted components, 0–100
§12 Performance Track   forward-walk bookkeeping
§13–16 Visuals · Dashboard · Debug · Alerts
```

**Strictly acyclic.** No module reads a downstream module's output. One evaluation pass per bar.

---

## 2. The non-repainting contract

The four defects this design exists to avoid — three of which appear in widely-published scripts,
and two of which appeared in earlier versions of your own QUANTUM_FLOW line:

| Defect | How it's avoided here |
|---|---|
| HTF series read intrabar | `request.security(..., expr[1], lookahead_off)` — last **closed** HTF bar only |
| Swing points back-dated | `ta.pivothigh/low(n, n)` — confirms n bars late, and the lag is documented, not hidden |
| Divergence on unconfirmed pivots | RSI sampled at `[pivotLen]`, only when a pivot confirms |
| Signals evaluated intrabar | `barstate.isconfirmed` gates every signal and alert |

**The lag is the honest cost.** A swing high is known `pivotLen` bars after it happens. Any
indicator that shows swings with no lag is reading the future, and its backtest is fiction.

---

## 3. State

| Kind | Variables | Why |
|---|---|---|
| Structural | `h1,h2,l1,l2,h1bar,l1bar` | trend sequence |
| Momentum | `rsiAtH1/H2/L1/L2` | non-repainting divergence |
| Volatility | `squeezeCount` | consecutive-bar squeeze |
| Trade | `inTrade,tradeLong,tEntry,tStop,tT2,tBar` | forward-walk tracking |
| Stats | `nLong,nShort,nWin,nLoss,sumR` | dashboard |

All `var`-scoped, all scalars. **No unbounded arrays in the core** — the SMC layer uses bounded
arrays with explicit `box.delete` eviction. This is what keeps CPU low and avoids the
`max_boxes_count` exhaustion that degrades large scripts.

---

## 4. Computational budget

- ~12 `ta.*` calls, all top-level and unconditional (required: conditional `ta.*` calls give wrong
  history).
- 2 `request.security` calls — the expensive operation; capped at 2 by design.
- No loops in the core. The SMC layer has two bounded 10-iteration loops.
- Drawing objects capped by input and evicted FIFO.

Compare: v19 with 417 inputs. Every input here maps to a named rule in Deliverable 4; an input that
tunes nothing is deleted rather than kept.

---

## 5. Extension points

Add a setup by: defining `sNLong/sNShort` in §9 → adding its base rate to `scSetup` in §11 →
adding an alert in §16. Three edits, no cross-module changes — that is the point of the acyclic
layering.

**Deliberately not implemented:** news filter (Pine cannot reach an economic calendar), volume
profile (no source), wave counting (not deterministic — §4.4), gap classification (retrospective —
C-13).

---

*Phase 9 complete.*
