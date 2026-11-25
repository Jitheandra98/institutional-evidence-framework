#!/usr/bin/env python3
"""
Phase 1 — Concept mining over the whole corpus.

The brief demands rules, formulas, probabilities and measurable concepts, and
forbids anything untraceable. So this does NOT summarise. It locates and pulls
verbatim passages, each stamped with (book, page), into three evidence classes:

  QUANTIFIED  a claim carrying a number: percentages, ratios, counts, averages.
              This is the only class that can support a probability statement.
  RULE        a conditional/imperative that can be turned into code:
              "if X then Y", "never Z", "only enter when...", thresholds.
  DEFINITION  "X is ...", "X occurs when ...", "we call this X".

Everything is written to kb/evidence.jsonl for later reading and grouping.
No interpretation happens here — interpretation is a separate, human-reviewed step.
"""
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # repository root
CORPUS = OUT / "corpus"
KB = OUT / "kb"

manifest = {m["slug"]: m for m in json.loads((KB / "manifest.json").read_text())}

# Sources that are not trading-method books; excluded from the evidence base.
# The list named files in a private library, so it is left out of the public copy.
EXCLUDE: set[str] = set()

# Exact-duplicate files to skip so consensus counts are not inflated.
# Library-specific too; left out of the public copy.
DUP_SKIP: set[str] = set()

# ---------------------------------------------------------------- patterns

NUM = r"(?:\d+(?:\.\d+)?\s?%|\d+(?:\.\d+)?\s*(?:to|-|–)\s*\d+(?:\.\d+)?\s?%|" \
      r"\b\d+(?:\.\d+)?\s*(?:times|percent|bars?|days?|weeks?|points?|ticks?|cents?)\b)"

OUTCOME = (r"probabilit|percent|average|median|failure rate|success|win|loss|"
           r"odds|expectanc|frequen|occurr|typical|on average|of the time|"
           r"break.?even|throwback|pullback rate|reliab|accura|sample")

QUANT_RX = re.compile(rf"[^.!?]*{NUM}[^.!?]*[.!?]", re.I)

RULE_RX = re.compile(
    r"[^.!?]*\b(?:"
    r"if\s+.{5,120}?\s+then|"
    r"whenever\s|only\s+(?:enter|buy|sell|trade|take)|"
    r"never\s+(?:enter|buy|sell|trade|add|average|risk|move)|"
    r"always\s+(?:enter|buy|sell|place|use|wait)|"
    r"do\s+not\s+(?:enter|buy|sell|trade|take|hold)|"
    r"the\s+rule\s+is|as\s+a\s+rule|要|"
    r"place\s+(?:your\s+)?(?:stop|protective stop)|"
    r"enter\s+(?:on|when|at)|exit\s+(?:on|when|at)|"
    r"wait\s+for\s+(?:a|the|confirmation)"
    r")\b[^.!?]*[.!?]", re.I)

DEF_RX = re.compile(
    r"[^.!?]*\b(?:"
    r"is\s+defined\s+as|is\s+called\s+a|we\s+call\s+(?:this|it)|"
    r"occurs\s+when|is\s+formed\s+when|forms\s+when|"
    r"refers\s+to|means\s+that|consists\s+of|is\s+characteri[sz]ed\s+by|"
    r"by\s+definition"
    r")\b[^.!?]*[.!?]", re.I)

OUTCOME_RX = re.compile(OUTCOME, re.I)

PAGE_RX = re.compile(r"\f<<<PAGE (\d+)>>>\f")


def clean(s: str) -> str:
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def pages_of(text: str):
    """Yield (page_number, page_text)."""
    parts = PAGE_RX.split(text)
    # parts = ['', '1', body1, '2', body2, ...]
    for i in range(1, len(parts) - 1, 2):
        yield int(parts[i]), parts[i + 1]


def main():
    out = (KB / "evidence.jsonl").open("w", encoding="utf-8")
    stats = {}
    total = 0

    slugs = sorted(p.stem for p in CORPUS.glob("*.txt"))
    for slug in slugs:
        if slug in EXCLUDE or slug in DUP_SKIP:
            continue
        text = (CORPUS / f"{slug}.txt").read_text("utf-8", "ignore")
        n = {"QUANTIFIED": 0, "RULE": 0, "DEFINITION": 0}

        for page, body in pages_of(text):
            if len(body) < 100:
                continue

            for m in QUANT_RX.finditer(body):
                s = clean(m.group())
                if 40 < len(s) < 420 and OUTCOME_RX.search(s):
                    out.write(json.dumps({"book": slug, "page": page,
                                          "kind": "QUANTIFIED", "text": s}) + "\n")
                    n["QUANTIFIED"] += 1

            for m in RULE_RX.finditer(body):
                s = clean(m.group())
                if 40 < len(s) < 420:
                    out.write(json.dumps({"book": slug, "page": page,
                                          "kind": "RULE", "text": s}) + "\n")
                    n["RULE"] += 1

            for m in DEF_RX.finditer(body):
                s = clean(m.group())
                if 40 < len(s) < 420:
                    out.write(json.dumps({"book": slug, "page": page,
                                          "kind": "DEFINITION", "text": s}) + "\n")
                    n["DEFINITION"] += 1

        stats[slug] = n
        total += sum(n.values())
        if sum(n.values()):
            print(f"{sum(n.values()):>6}  Q{n['QUANTIFIED']:<5} R{n['RULE']:<5} "
                  f"D{n['DEFINITION']:<5} {slug[:58]}")

    out.close()
    (KB / "mine_stats.json").write_text(json.dumps(stats, indent=2), "utf-8")
    print(f"\nTOTAL EVIDENCE ITEMS: {total:,}")
    print(f"  quantified : {sum(v['QUANTIFIED'] for v in stats.values()):,}")
    print(f"  rules      : {sum(v['RULE'] for v in stats.values()):,}")
    print(f"  definitions: {sum(v['DEFINITION'] for v in stats.values()):,}")


if __name__ == "__main__":
    main()
