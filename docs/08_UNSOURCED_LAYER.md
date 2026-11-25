# Deliverable 8 — The Unsourced Layer (SMC / ICT)
### Order Blocks · Fair Value Gaps · Liquidity · Sessions

> ## ⚠ PROVENANCE WARNING — READ THIS FIRST
>
> **Nothing in this document comes from your library.** These terms appear **zero times** in all
> 4.8M words of it:
>
> `order block` · `fair value gap` · `volume profile` · `point of control` · `killzone` ·
> `composite operator` · `inner circle trader` (as a method)
>
> You asked me to supply this material from my own knowledge, so I have. But it carries **no
> citations**, because there are none to give. It is therefore held to a different and lower
> evidential standard than Deliverables 1–4, and it is quarantined here and in a separate script
> so it can never be mistaken for the cited base.
>
> **What this material actually is:** a widely-taught retail framework, popularised largely through
> online education rather than published research. I am not aware of any peer-reviewed or
> large-sample published study establishing that order blocks or fair value gaps have predictive
> power beyond the classical support/resistance and gap effects they overlap with. Treat every
> claim below as *unvalidated convention*, not fact.

---

## 1. The important structural finding

**The mechanisms these concepts describe are already in your library, under older names, and those
versions *are* citable.** This is the single most useful thing to understand about the gap.

| SMC / ICT term | Equivalent in your library | Cited in |
|---|---|---|
| Order block | Supply/demand zone, base, accumulation area, trading range | KB **M-1** — 31 books |
| Liquidity sweep / stop hunt | Failed breakout, bull/bear trap, shakeout, premature breakout | KB **M-3** — 15 books |
| Displacement | Strong trend bar, breakaway gap, impulse, markup | KB **M-2** — strong consensus |
| Mitigation / return to OB | Throwback, pullback, retest of breakout | KB **M-5** — **MEASURED** (Bulkowski) |
| Break of structure (BOS) | Breakout of prior swing high/low | Brooks p32 |
| Change of character | Trend sequence break | Edwards & Magee p60 |
| Premium / discount | Retracement depth within a leg | Fibonacci/Elliott sources |
| Inducement | Trapped traders providing the fuel | Brooks p249 |

**The practical consequence:** the IEF core (Deliverable 5) already implements M-1, M-3 and M-5
with full citations. If you want SMC behaviour, you largely already have it — described more
precisely, by more authors, with the only measured data attached. What follows adds the *specific
geometric definitions* SMC uses, which the classical literature does not.

---

## 2. Definitions (my knowledge, not your books)

### 2.1 Order Block
The last opposing candle before an impulsive move that breaks structure.
- **Bullish OB:** the last down-close candle before an up-move that takes out a prior swing high.
- **Bearish OB:** the last up-close candle before a down-move that takes out a prior swing low.
- Zone = that candle's high→low (or open→close in the "body only" variant — practitioners disagree,
  and there is no evidence to settle it).

**Rationale usually given:** it marks where the initiating participants entered.
**Honest assessment:** this is unverifiable from price data alone. It is a *shape*, and the causal
story attached to it is untestable. The shape itself is testable — see H-11 below.

### 2.2 Fair Value Gap (FVG) / Imbalance
A three-candle formation where candle 1's high and candle 3's low do not overlap (bullish), leaving
an unfilled range in candle 2.
- **Bullish FVG:** `low[0] > high[2]` — the gap is `high[2] → low[0]`
- **Bearish FVG:** `high[0] < low[2]` — the gap is `high[0] → low[2]`

**Rationale usually given:** rapid one-sided delivery leaves an inefficiency price returns to fill.
**Honest assessment:** this is a precise, fully mechanical definition — its main virtue. Note it is
close to a within-bar-sequence restatement of the classical gap literature, and **Dahlquist & Bauer
in your library did measure gaps** (C-13). Their key finding — that gap classification is only
certain in hindsight — applies here too.

### 2.3 Liquidity pools
Clusters of resting stop orders above swing highs / below swing lows.
**This one is genuinely well-supported in your library** (KB Q2) — the *location* argument is
complete and citable via Bulkowski p442, Brooks p59/p145, Edwards & Magee p500. What SMC adds is
vocabulary, not evidence. The *quantity* of liquidity remains unmeasurable from a chart, in both
traditions.

### 2.4 Killzones / sessions
Fixed intraday windows (typically London 02:00–05:00 and New York 07:00–10:00 US Eastern) claimed
to contain disproportionate opportunity.
**Honest assessment:** the weakest item here. Session effects are real in the sense that volatility
has an intraday profile, but any *specific* window is a strong candidate for curve-fitting by clock.
Your library covers session analysis in only 12 of 50 books, all equity-open specific, none on gold.

---

## 3. Additional hypotheses, added to the research agenda

These extend Deliverable 3. They exist so this material can be *tested rather than believed*.

**H-11 · Order blocks outperform ordinary support/resistance.**
Test: define OB zones mechanically; define S/R zones from confirmed swings (KB C-03); compare
reaction rate and expectancy on first revisit. Null: no difference.
**This is the decisive test.** If OBs do not beat plain swing-based S/R, the concept adds
vocabulary and nothing else, and should be deleted. My prior: genuinely uncertain, leaning null.

**H-12 · FVGs fill more often than chance.**
Test: measure fill rate within N bars against a matched-volatility baseline of random equivalent
ranges. Null: fill rate matches baseline.
Caution: gaps fill trivially often in mean-reverting intraday data. The baseline is everything —
without it, a high fill rate proves nothing.

**H-13 · Sweep-then-reverse beats plain S/R reaction.**
This is H-3 in different vocabulary. **Test H-3 instead** — it is the cited version and the two are
the same hypothesis.

---

## 4. Implementation

Implemented in **`pine/IEF_SMC_v1.0.pine`** — a **separate script**, not part of the core.

Design decisions, and why:
- **Separate file.** Physical separation is the only reliable guard. Merged into the core, a user
  would inevitably lose track of which signals were cited and which were not.
- **All modules default OFF.** You must consciously enable unsourced logic.
- **Zones are drawn, signals are not fired.** It marks OB/FVG/liquidity levels as context. It does
  not generate entries, because there is no evidence base to justify an entry rule.
- **No confidence-score contribution.** These cannot feed the core score; an unvalidated input
  would silently corrupt a score that is already `[CONSTRUCTED]`.

---

## 5. My recommendation

Run **H-11** before you build anything on this layer.

You already have a measured, cited mechanism for the same market behaviour — the failed-breakout /
trap complex (M-3, 15 books), with Bulkowski's measured throwback data (M-5) for the retest. If
order blocks cannot beat plain swing-based support/resistance on your own data, then adopting the
SMC vocabulary buys you nothing but complexity — and complexity that *feels* like precision is
exactly what produced v19's 417 inputs.

If H-11 passes, the layer has earned promotion into the core, and you will have something better
than a belief: your own measurement. That is the only route by which anything in this document
should ever become part of your trading.

---

*Provenance: this entire document is `[UNSOURCED]`. Deliverables 1–4 are not.*
