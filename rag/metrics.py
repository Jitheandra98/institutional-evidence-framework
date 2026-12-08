"""Retrieval metrics: recall@k and mean reciprocal rank."""
from __future__ import annotations


def recall_at_k(ranked: list[int], relevant: set[int], k: int) -> float:
    return 1.0 if relevant & set(ranked[:k]) else 0.0


def reciprocal_rank(ranked: list[int], relevant: set[int]) -> float:
    for i, pid in enumerate(ranked, start=1):
        if pid in relevant:
            return 1.0 / i
    return 0.0


def evaluate(retriever, items: list[dict], ks=(1, 5, 10)) -> dict:
    import time

    rec = {k: 0.0 for k in ks}
    mrr = 0.0
    t0 = time.perf_counter()
    for it in items:
        ranked = [h.passage.pid for h in retriever.search(it["query"], max(ks))]
        rel = set(it["relevant"])
        for k in ks:
            rec[k] += recall_at_k(ranked, rel, k)
        mrr += reciprocal_rank(ranked, rel)
    n = max(len(items), 1)
    ms = (time.perf_counter() - t0) * 1000 / n
    return {**{f"recall@{k}": rec[k] / n for k in ks}, "mrr": mrr / n, "ms_per_query": ms, "n": len(items)}
