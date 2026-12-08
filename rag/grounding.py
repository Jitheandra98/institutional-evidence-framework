"""Answer-quality checks: is every sentence of an answer supported by the passages it cites?

Offline check (no model): a sentence is "supported" when enough of its content words appear in the
passages it cites. It is a cheap, conservative proxy; `llm_judge` is the stronger optional check.
"""
from __future__ import annotations

import json
import re

from .retrieve import Hit, tokenize

STOP = set("a an the of to in on for and or is are was were be been it its this that with as by at from "
           "if then than so not no but can will would should may might your you they their there".split())
CITE = re.compile(r"\[(\d+)\]")


def content(text: str) -> set[str]:
    return {w for w in tokenize(text) if w not in STOP and len(w) > 2}


def sentences(answer: str) -> list[str]:
    return [s for s, _ in _units(answer)]


def _units(answer: str) -> list[tuple[str, list[int]]]:
    """Split into sentences; a citation at the end of a line also covers the earlier sentences on that line."""
    out = []
    for line in answer.splitlines():
        parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", line) if p.strip()]
        line_cites = [int(n) for n in CITE.findall(line)]
        real = [p for p in parts if content(CITE.sub("", p))]
        # inherit the line's citation only when no sentence on the line carries its own (e.g. "text. [3]")
        inherit = not any(CITE.search(p) for p in real)
        for p in real:
            own = [int(n) for n in CITE.findall(p)]
            out.append((p, own or (line_cites if inherit else [])))
    return out


def grounding_report(answer: str, hits: list[Hit], threshold: float = 0.6) -> dict:
    rows = []
    for s, cites in _units(answer):
        cited = [n for n in cites if 1 <= n <= len(hits)]
        words = content(CITE.sub("", s))
        if not words:
            continue
        support = 0.0
        for n in cited:
            support = max(support, len(words & content(hits[n - 1].passage.text)) / len(words))
        rows.append({"sentence": s, "cited": cited, "support": round(support, 2),
                     "status": "SUPPORTED" if support >= threshold else ("UNCITED" if not cited else "UNSUPPORTED")})
    n = len(rows) or 1
    return {"faithfulness": sum(r["status"] == "SUPPORTED" for r in rows) / n,
            "citation_coverage": sum(bool(r["cited"]) for r in rows) / n, "sentences": rows}


JUDGE = ("You are grading whether an answer is supported by its sources. For each sentence, reply SUPPORTED, "
         "PARTIAL or UNSUPPORTED using only the numbered passages. Return JSON: {\"grades\": [str, ...]}")


def llm_judge(answer: str, hits: list[Hit], chat) -> dict:
    """Optional: `chat(system, user) -> str` is any LLM call. Returns the share of sentences graded SUPPORTED."""
    passages = "\n".join(f"[{i}] {h.passage.text}" for i, h in enumerate(hits, 1))
    sents = sentences(answer)
    raw = chat(JUDGE, f"Passages:\n{passages}\n\nAnswer sentences:\n" + "\n".join(f"- {s}" for s in sents))
    grades = json.loads(raw[raw.find("{"): raw.rfind("}") + 1])["grades"]
    return {"faithfulness": sum(g == "SUPPORTED" for g in grades) / max(len(grades), 1), "grades": grades}
