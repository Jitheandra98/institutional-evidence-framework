#!/usr/bin/env python3
"""Evidence query tool: q.py '<regex>' [kind] [max] — returns cited passages."""
import json
import re
import sys
from pathlib import Path

KB = Path(__file__).resolve().parent.parent / "kb"  # built by the scripts; not included
E = [json.loads(l) for l in (KB / "evidence.jsonl").open(encoding="utf-8")]

pat = re.compile(sys.argv[1], re.I)
kind = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 25

hits = [e for e in E if pat.search(e["text"]) and (not kind or e["kind"] == kind)]
books = sorted({h["book"] for h in hits})
print(f"### {len(hits)} hits across {len(books)} books\n")

seen = set()
shown = 0
for h in hits:
    k = h["text"][:70]
    if k in seen:
        continue
    seen.add(k)
    print(f"[{h['book'][:34]} p{h['page']}] {h['text'][:300]}")
    shown += 1
    if shown >= cap:
        break
