# Deliverable 2 — Market Model
### Phase 4

A single coherent account of market behaviour, assembled only from what the 50 sources support.
Each answer states its evidence grade. Where the library cannot answer, that is said plainly
rather than filled in.

---

## The one-paragraph model

Price moves because the resting supply and demand at a level is exhausted and the remaining
participants must transact at worse prices. Markets alternate between **balance** (two-sided
trade in a bounded area, where breakout attempts mostly fail) and **imbalance** (one-sided trade
that travels until it meets opposing interest). Balance areas accumulate the decision points —
prior turning points and the stops of everyone positioned against them — and it is the triggering
of those clustered orders that converts balance into imbalance. Trend is a repeating sequence of
imbalances separated by shallow balances; it ends when an imbalance fails to exceed the prior one
and the subsequent balance breaks the wrong way. Most participants lose because they act at the
boundary of a balance area, where they are the fuel for the move that follows.

That paragraph is the synthesis of M-1 to M-5 in the Knowledge Base. Everything below expands it.

---

## Q1 · Why does price move?

**Evidence grade: CONSENSUS (mechanism), UNMEASURED (magnitude)**

Price moves when one side's willingness to transact exhausts the resting orders at the current
level. The corpus expresses this as the buyers/sellers framing — *"buyers and sellers"* appears in
28 of 50 books, *"selling pressure"* in 29.

Brooks gives the mechanism its most operational form: price is a continuous auction in which every
level has a bull case and a bear case, and the market moves toward whichever side has to act more
urgently. His central and repeated device is **trapped traders** — participants who entered at a
level and are now forced to exit against their position, supplying the very orders that extend the
move (*Reading Price Charts* p249).

**What the library does not supply:** any measurement of order-book depth, participant
classification, or actual institutional positioning. Every "why" here is inferred from price and
volume alone. No source in this library observed an order book.

---

## Q2 · Where does liquidity accumulate?

**Evidence grade: CONSENSUS (location), UNSOURCED (quantity)**

At the boundaries of prior balance areas, and immediately beyond obvious structural extremes.

The reasoning chain, fully sourced:
1. Prior turning points become reference levels (C-03, 31 books).
2. Stops are placed beyond the structure that invalidates a position (C-09, 22 books —
   Bulkowski p442, Brooks p145, Edwards & Magee p500).
3. Therefore stops concentrate just beyond swing highs/lows and pattern boundaries.
4. Brooks p59 makes this explicit — bears *"place stop orders to go short below the high 2 buy
   signal bar, because that is where the bulls who bought the high 2 will have their protective
   stops."*

That is a complete account of stop-cluster location derived entirely from your books, without
using the term "liquidity pool" — which does not appear in them.

**Honest limit.** The library establishes *where* orders cluster. It never establishes *how much*
rests there, and gives no way to measure it. Claims about "sweeping liquidity" are therefore
directional-mechanism claims, not quantity claims, no matter which vocabulary is used.

---

## Q3 · How is trend created?

**Evidence grade: STRONG CONSENSUS**

A trend is created when successive imbalances fail to be fully retraced — each advance exceeds the
prior advance and each retreat holds above the prior retreat (C-01; Edwards & Magee p60).

The self-reinforcing part, per Brooks and Weinstein: once the sequence establishes, participants
who missed the move buy retracements rather than waiting, which shortens and shallows each
successive retracement; and participants positioned against it are stopped out into the move.
Weinstein's Stage 2 is the same phenomenon on weekly equity charts, identified by a rising 30-week
moving average with price above it (C-12).

**Structural definition adopted (deterministic, codeable):** an uptrend exists when the most
recent confirmed swing high exceeds the prior confirmed swing high **and** the most recent
confirmed swing low exceeds the prior confirmed swing low. Confirmation requires an n-bar
fractal, which introduces an n-bar lag — this lag is unavoidable and is the price of a
non-repainting definition.

---

## Q4 · How do institutions enter?

**Evidence grade: ASSERTED — this is the model's weakest link**

Weinstein and O'Neil describe accumulation as an extended basing period (Stage 1) during which a
large buyer absorbs supply without moving price, followed by a breakout on expanded volume once
available supply is exhausted. Minervini's consolidation and O'Neil's base are the same idea.

**This must be labelled honestly.** No source in this library observed institutional order flow.
The accumulation account is *inferred from chart shape and volume*, by authors who did not have
access to participant data. Bulkowski's measured result (§4.1) that breakout volume does **not**
improve pattern performance is direct evidence against the strong version of this story.

The framework therefore uses the *observable* part — a contraction in range and volume followed by
expansion (M-4) — and does **not** claim to detect institutional activity. The observable pattern
is real and measured; the attribution to institutions is not.

---

## Q5 · How do they exit?

**Evidence grade: ASSERTED, weakest in the corpus**

Weinstein's Stage 3 topping: price stops making progress, the long moving average flattens,
volatility persists but net travel stops — described as distribution into strength. Edwards & Magee
describe the same via Dow theory's distribution phase.

No measurement anywhere in the library supports this attribution. Treat it as a description of
*what a top looks like*, which is useful, and not as knowledge of *who is selling*, which is not
established.

---

## Q6 · How is volatility created?

**Evidence grade: CONSENSUS (behavioural), AUTHORITATIVE (statistical, Natenberg)**

Two accounts, and they agree:

- **Behavioural (Brooks, Weinstein, O'Neil, Minervini):** volatility expands when a bounded area
  breaks and participants must reprice quickly; it contracts when both sides are satisfied near
  fair value. This produces the contraction→expansion alternation of M-4.
- **Statistical (Natenberg):** volatility is the standard deviation of returns; critically, he
  documents that it **clusters** and that real distributions have **fatter tails** than the
  lognormal assumption used to price options.

Volatility clustering is the single most important statistical property in this entire library for
system design: it means recent volatility predicts near-term volatility, which is what makes
ATR-normalised stops (§4.3 resolution) defensible rather than arbitrary.

**Limit:** Natenberg is writing about options on stocks and indices. The clustering property is
general and well-established; the specific parameters are not given for gold.

---

## Q7 · How are fake breakouts formed?

**Evidence grade: CONSENSUS (15 books) — the best-supported mechanism in the model**

Sequence, fully sourced (M-3):
1. A bounded area forms; its boundary is visible to everyone.
2. Stops of range-faders and entry orders of breakout-buyers both sit just beyond it (Q2).
3. Price penetrates, triggering both — producing a burst of volume and range that *looks* like
   genuine expansion.
4. No continuation interest exists beyond that burst, because the move was mechanical rather than
   informational.
5. Price closes back inside. The breakout entrants are now trapped and must exit, supplying the
   fuel for the reverse move (Brooks p249).

Brooks treats this as a *primary setup* — his "Failed Final Flag", "Barb Wire" entries
(p128, p138, p170, p320). Edwards & Magee call it a bull trap (p228). Schabacker calls it a
premature breakout.

**This is the mechanism the SMC literature calls a liquidity sweep.** It is fully present and
fully citable in your library under classical names. No unsourced material is needed for it.

**Unsourced element:** how deep and how long a penetration may persist before it stops counting as
a trap. No book states it. `[CONSTRUCTED]`.

---

## Q8 · How are reversals formed?

**Evidence grade: CONSENSUS**

A reversal requires the trend sequence to break (C-01): an advance fails to exceed the prior
advance, then a retreat breaks below the prior retreat. Brooks' *Reversals* volume is the detailed
treatment; Bulkowski supplies **measured** reliability for the pattern forms (head-and-shoulders
tops 4% break-even failure, double bottoms 4–5%, triple bottoms 4%).

Key measured caveat (Bulkowski p731): *"Always use stops in case you are wrong because calling a
trend change in a downtrend is a risky move."* Counter-trend reversal calls are the highest-risk
class in the library, from the author with the data.

---

## Q9 · How are continuations formed?

**Evidence grade: STRONG CONSENSUS + MEASURED**

A shallow balance inside an existing trend that resolves in the trend's direction — flags,
pennants, and the pullback entry of C-07.

This is the best-evidenced trade family in the entire library:
- Flags: **4%** bull break-even failure, 23% average rise, 64% meet target
- Pennants: **2%** failure, 25% average rise
- High-and-tight flags: **0%** failure, 69% average rise, 90% meet target
- Brooks p99: pullback entries give the best reward:risk

Both the measured evidence and the practitioner consensus point the same way, with no contradiction
in the corpus. **The framework weights continuation setups above reversal setups for this reason,
and that weighting is evidence-derived rather than chosen.**

---

## Q10 · What causes trend exhaustion?

**Evidence grade: CONSENSUS (signs), UNMEASURED (timing)**

Signs the corpus agrees on: retracements deepen; successive advances shorten; momentum diverges
from price (Elder); range expands without net progress (Weinstein Stage 3); the long moving average
flattens.

Bulkowski contributes a measured and under-appreciated figure — **"change after trend ends"**,
carried on all 58 pattern records. For most bullish patterns this is around **−30% to −35%**,
meaning the give-back after the move ends is large. Exiting on exhaustion signs rather than holding
is therefore supported by measurement, not just prudence.

**Not answerable from this library:** when exhaustion will occur. Every listed sign is
coincident or lagging. No source offers a leading exhaustion indicator with a measured hit rate.

---

## Q11 · How does market regime change?

**Evidence grade: CONSENSUS (model), CONSTRUCTED (boundary)**

Weinstein's four-stage cycle is the library's answer (C-12): basing → advancing → topping →
declining, classified by a long moving average, its slope, and price's position relative to it.
Edwards & Magee's Dow phases and Pring's cycle work agree in substance.

**The critical gap.** Not one of the 50 books gives a numeric rule for *when* regime has changed.
Weinstein's 30-week MA is stated for weekly equity charts and is not derived — it is asserted.
Applying it to intraday gold is an unvalidated transfer (§6.3).

Consequently the regime detector in Deliverable 3 is `[CONSTRUCTED]`: it uses the *sourced
structure* (MA slope + price position + swing sequence + volatility state) with *unsourced
thresholds*. It must be calibrated on your instrument before it means anything, and it is the
first thing to attack in the self-critique.

---

## Model summary — what may be built on, and how firmly

| Model element | Grade | Safe to code? |
|---|---|---|
| Balance / imbalance alternation | CONSENSUS | yes |
| Trend as swing sequence | STRONG | yes — with n-bar confirmation lag |
| Stop clustering beyond structure | CONSENSUS | yes, as location only |
| Failed breakout / trap mechanism | CONSENSUS (15 books) | yes — thresholds constructed |
| Contraction → expansion | STRONG + MEASURED | yes |
| Continuation > reversal in reliability | **MEASURED** | yes — this is the strongest result |
| Retest occurs ~50% of the time | **MEASURED** | yes, daily stocks only |
| Throwbacks hurt performance | **MEASURED** | yes — counter-intuitive, respect it |
| Volatility clusters | AUTHORITATIVE | yes |
| Regime = 4-stage cycle | CONSENSUS | structure yes, thresholds no |
| Institutional accumulation/distribution | ASSERTED | **no** — describe shape, don't claim attribution |
| Elliott wave counting | CONTESTED | **no** — not falsifiable (§4.4) |
| Exhaustion timing | absent | **no** |
| Liquidity *quantity* | absent | **no** |

---

*Phase 4 complete. Every claim above traces to Deliverable 1, which traces to `kb/evidence.jsonl`.*
