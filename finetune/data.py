"""Training data from the evidence base, split by BOOK so no book appears in both train and test.

Labels come from the regex extractor in scripts/mine.py (weak supervision). Sentences the extractor put in
more than one class are dropped, and identical sentences (the library holds copied books) are kept once.
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

LABELS = ["RULE", "DEFINITION", "QUANTIFIED"]


def norm(t: str) -> str:
    return " ".join(t.lower().split())


def load_examples(path: str) -> list[dict]:
    kinds: dict[str, set] = defaultdict(set)
    first: dict[str, dict] = {}
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        k = norm(d["text"])
        kinds[k].add(d["kind"])
        first.setdefault(k, d)
    return [{"text": first[k]["text"], "label": next(iter(v)), "book": first[k]["book"]}
            for k, v in kinds.items() if len(v) == 1]


def split_by_book(ex: list[dict], test_share: float = 0.2, seed: int = 13) -> tuple[list[dict], list[dict]]:
    books = sorted({e["book"] for e in ex})
    random.Random(seed).shuffle(books)
    target, test_books, n = test_share * len(ex), set(), 0
    count = defaultdict(int)
    for e in ex:
        count[e["book"]] += 1
    for b in books:
        if n >= target:
            break
        test_books.add(b)
        n += count[b]
    return [e for e in ex if e["book"] not in test_books], [e for e in ex if e["book"] in test_books]


def regex_label(text: str) -> str:
    """The original extractor's rules applied to one sentence ('NONE' when no rule fires)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    src = (Path(__file__).resolve().parent.parent / "scripts" / "mine.py").read_text()
    ns: dict = {"re": re}
    head = src[src.index("NUM = "): src.index("PAGE_RX")]
    exec(head, ns)                               # the pattern definitions only, nothing else from the script
    s = text if text.rstrip()[-1:] in ".!?" else text + "."
    if ns["QUANT_RX"].search(s) and ns["OUTCOME_RX"].search(s):
        return "QUANTIFIED"
    if ns["RULE_RX"].search(s):
        return "RULE"
    if ns["DEF_RX"].search(s):
        return "DEFINITION"
    return "NONE"


def load_paraphrases() -> list[dict]:
    p = Path(__file__).resolve().parent / "paraphrases.jsonl"
    return [json.loads(l) for l in p.open() if l.strip()]
