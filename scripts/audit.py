#!/usr/bin/env python3
"""
Phase 1b — Corpus audit BEFORE any concept extraction.

Answers three questions that decide whether the mission as briefed is possible:
  1. How many of the 96 files are actually distinct trading books?
  2. Which are unreadable (scanned / failed) and therefore CANNOT be cited?
  3. Which of the briefed topics are genuinely covered, and by how many books?

Topic coverage counts BOOKS CONTAINING the term, not raw term frequency, so a
single author repeating a word 400 times cannot fake consensus.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # repository root
CORPUS = OUT / "corpus"
KB = OUT / "kb"

manifest = json.loads((KB / "manifest.json").read_text())

# Topics named in the mission brief. Each is a list of surface forms; a book
# counts as covering the topic if ANY form appears (word-boundary, case-insens).
TOPICS = {
    "Market Structure":        [r"market structure", r"higher high", r"lower low", r"break of structure"],
    "Smart Money Concepts":    [r"smart money", r"\bSMC\b", r"smart-money"],
    "ICT":                     [r"\bICT\b", r"inner circle trader", r"killzone", r"kill zone", r"judas swing", r"optimal trade entry"],
    "Wyckoff":                 [r"wyckoff", r"accumulation phase", r"\bspring\b.{0,40}\btest\b", r"composite operator"],
    "Order Flow":              [r"order flow", r"orderflow", r"\bDOM\b", r"footprint chart", r"cumulative delta"],
    "Auction Market Theory":   [r"auction market", r"auction theory", r"value area", r"\bTPO\b"],
    "Volume Profile":          [r"volume profile", r"point of control", r"\bVPOC\b", r"\bPOC\b"],
    "Volume Spread Analysis":  [r"volume spread analysis", r"\bVSA\b", r"no demand bar", r"stopping volume"],
    "Price Action":            [r"price action", r"pin bar", r"inside bar", r"engulfing"],
    "Technical Analysis":      [r"technical analysis", r"moving average", r"\bRSI\b", r"\bMACD\b"],
    "Quantitative Trading":    [r"quantitative trading", r"quant strateg", r"alpha model", r"factor model"],
    "Statistics":              [r"standard deviation", r"statistical significance", r"\bp-value\b", r"regression", r"confidence interval"],
    "Probability":             [r"probability", r"expectancy", r"expected value", r"law of large numbers"],
    "Risk Management":         [r"risk management", r"position siz", r"risk of ruin", r"drawdown", r"kelly criterion"],
    "Institutional Trading":   [r"institutional", r"market maker", r"\bbuy side\b", r"\bsell side\b"],
    "Algorithmic Trading":     [r"algorithmic trading", r"\bbacktest", r"automated trading", r"execution algorithm"],
    "Behavioral Finance":      [r"behavioral finance", r"cognitive bias", r"prospect theory", r"herding"],
    "Trading Psychology":      [r"trading psychology", r"discipline", r"fear and greed", r"emotional control"],
    "Market Cycles":           [r"market cycle", r"bull market", r"bear market", r"stage analysis"],
    "Momentum":                [r"momentum", r"relative strength", r"rate of change"],
    "Trend Following":         [r"trend follow", r"trend-follow", r"riding the trend", r"let profits run"],
    "Mean Reversion":          [r"mean reversion", r"revert to the mean", r"overbought", r"oversold"],
    "Liquidity":               [r"liquidity", r"liquidity pool", r"stop hunt", r"stop run"],
    "Order Blocks":            [r"order block", r"orderblock", r"supply zone", r"demand zone"],
    "Fair Value Gaps":         [r"fair value gap", r"\bFVG\b", r"imbalance", r"price gap"],
    "Market Profile":          [r"market profile", r"initial balance", r"single print"],
    "Session Analysis":        [r"london session", r"new york session", r"asian session", r"\bopening range\b"],
    "Volatility":              [r"volatility", r"\bATR\b", r"average true range", r"bollinger"],
    "Options Concepts":        [r"implied volatility", r"\bdelta hedg", r"\bgamma\b", r"option premium", r"\bstraddle\b"],
    "Machine Learning":        [r"machine learning", r"neural network", r"random forest", r"training set", r"overfitting"],
}

texts = {}
for m in manifest:
    if m.get("status") != "OK":
        continue
    p = CORPUS / f"{m['slug']}.txt"
    if p.exists():
        texts[m["slug"]] = p.read_text("utf-8", "ignore").lower()

# ---------- 1. duplicates ----------
by_text = defaultdict(list)
by_bytes = defaultdict(list)
for m in manifest:
    if m.get("status") == "OK" and m.get("words", 0) > 0:
        by_text[m["text_sha256"]].append(m["file"])
    by_bytes[m["byte_sha256"]].append(m["file"])

dup_groups = [v for v in by_text.values() if len(v) > 1]
byte_dups = [v for v in by_bytes.values() if len(v) > 1]

# ---------- 2. unusable ----------
failed = [m["file"] for m in manifest if m.get("status") == "FAILED"]
scanned = [(m["file"], m["pages"], m["words"]) for m in manifest
           if m.get("status") == "OK" and m.get("scanned")]

# ---------- 3. topic coverage ----------
coverage = {}
for topic, pats in TOPICS.items():
    rx = [re.compile(p, re.I) for p in pats]
    books, hits = [], 0
    for slug_, txt in texts.items():
        n = sum(len(r.findall(txt)) for r in rx)
        if n:
            books.append((slug_, n))
            hits += n
    books.sort(key=lambda x: -x[1])
    coverage[topic] = {"books": len(books), "total_hits": hits, "top": books[:5]}

report = {
    "files_in_folder": 96,
    "extractable_sources": len(manifest),
    "extracted_ok": len(texts),
    "failed": failed,
    "scanned_no_text_layer": scanned,
    "exact_duplicate_groups": dup_groups,
    "byte_identical_groups": byte_dups,
    "topic_coverage": coverage,
}
(KB / "audit.json").write_text(json.dumps(report, indent=2), "utf-8")

# ---------- print ----------
print("=" * 72)
print("CORPUS AUDIT")
print("=" * 72)
print(f"Files in folder ............ 96")
print(f"Text-bearing formats ....... {len(manifest)}")
print(f"Extracted with real text ... {len(texts) - len(scanned)}")
print(f"Failed to open ............. {len(failed)}")
print(f"Scanned, no text layer ..... {len(scanned)}")

print("\n--- FAILED ---")
for f in failed:
    print(f"  {f}")

print("\n--- SCANNED (cannot be cited without OCR) ---")
for f, p, w in sorted(scanned, key=lambda x: -x[1]):
    print(f"  {p:>4}p {w:>7,}w  {f}")

print("\n--- DUPLICATE CONTENT GROUPS ---")
for g in dup_groups:
    print("  * " + "\n    ".join(g))

print("\n--- TOPIC COVERAGE (books containing / total mentions) ---")
for t, d in sorted(coverage.items(), key=lambda x: -x[1]["books"]):
    bar = "#" * min(40, d["books"])
    print(f"  {t:<24} {d['books']:>3} books {d['total_hits']:>7,} hits  {bar}")
