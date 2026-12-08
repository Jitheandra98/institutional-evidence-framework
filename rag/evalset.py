"""Build a weakly-labelled retrieval test set from the library's own definitions.

Each DEFINITION passage of the form "<Term> is/are/refers to ..." becomes the question "What is <term>?".
Every definition passage of the same term counts as relevant. This is automatic labelling, not human
judgement: it measures whether retrieval finds the definition, which is a narrow but honest yardstick.
"""
from __future__ import annotations

import json
import random
import re
from collections import defaultdict

from .corpus import Passage

PAT = re.compile(r"^(?:An?|The)\s+([A-Za-z][A-Za-z\- ]{2,40}?)\s+(?:is|are|refers to|occurs when)\s", re.I)
STOP = {"market", "trader", "stock", "price", "trend", "chart", "result", "reason", "first", "second", "point"}


def build(passages: list[Passage], n: int = 200, seed: int = 7) -> list[dict]:
    by_term: dict[str, list[int]] = defaultdict(list)
    for p in passages:
        if p.kind != "DEFINITION":
            continue
        m = PAT.match(p.text.strip())
        if not m:
            continue
        term = re.sub(r"\s+", " ", m.group(1).strip().lower())
        if len(term.split()) > 5 or term in STOP:
            continue
        by_term[term].append(p.pid)
    terms = sorted(by_term)
    random.Random(seed).shuffle(terms)
    return [{"query": f"What is {t}?", "term": t, "relevant": by_term[t]} for t in terms[:n]]


def save(items: list[dict], path: str) -> None:
    with open(path, "w") as fh:
        for it in items:
            fh.write(json.dumps(it) + "\n")


def load(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path) if l.strip()]
