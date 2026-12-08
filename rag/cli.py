"""Command line: python -m rag.cli ask "what is a failed breakout?"  |  python -m rag.cli eval"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import answer as ans
from . import corpus, evalset, metrics, pipeline
from .embed import STEmbedder


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ask", "eval"])
    ap.add_argument("question", nargs="?")
    ap.add_argument("--kb", default=str(corpus.DEFAULT_KB))
    ap.add_argument("--retriever", default="hybrid+rerank")
    ap.add_argument("--backend", default="extractive", choices=["extractive", "openai", "anthropic"])
    ap.add_argument("--evalset", default="eval/definitions.jsonl")
    ap.add_argument("--out", default="eval/results.json")
    a = ap.parse_args()

    passages = corpus.load(a.kb)
    rs = pipeline.build(passages, STEmbedder(), frameworks=(a.cmd == "eval"))
    if a.cmd == "ask":
        hits = rs[a.retriever].search(a.question, 10)
        r = ans.answer(a.question, hits, backend=a.backend)
        print(r.answer)
        for c in r.citations:
            print(f"  [{c['n']}] {c['book']}, p. {c['page']}")
        return
    path = Path(a.evalset)
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        evalset.save(evalset.build(passages), str(path))
    items = evalset.expand_duplicates(evalset.load(str(path)), passages)
    res = {name: metrics.evaluate(r, items) for name, r in rs.items()}
    Path(a.out).write_text(json.dumps(res, indent=2))
    print(f"{'retriever':16} recall@1 recall@5 recall@10   MRR   ms/query")
    for name, m in res.items():
        print(f"{name:16} {m['recall@1']:8.3f} {m['recall@5']:8.3f} {m['recall@10']:9.3f} {m['mrr']:6.3f} {m['ms_per_query']:9.1f}")


if __name__ == "__main__":
    main()
