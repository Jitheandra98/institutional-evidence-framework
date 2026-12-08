"""Build every retriever once, caching the passage embeddings on disk so restarts are fast."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

from .corpus import Passage
from .retrieve import BM25Retriever, ChromaRetriever, DenseRetriever, HybridRetriever, Reranker

CACHE = Path(".cache")


def cached_vectors(passages: list[Passage], embedder) -> np.ndarray:
    key = hashlib.sha1((embedder.name + "|" + "\n".join(p.text for p in passages)).encode()).hexdigest()[:16]
    f = CACHE / f"vectors_{key}.npy"
    if f.exists():
        return np.load(f)
    CACHE.mkdir(exist_ok=True)
    v = embedder.encode([p.text for p in passages])
    np.save(f, v)
    return v


def build(passages: list[Passage], embedder, rerank: bool = True, chroma: bool = True, scorer=None,
          frameworks: bool = False) -> dict:
    vec = cached_vectors(passages, embedder)
    bm25 = BM25Retriever(passages)
    dense = DenseRetriever(passages, embedder, vec)
    hybrid = HybridRetriever(bm25, dense)
    out = {"bm25": bm25, "dense": dense, "hybrid": hybrid}
    if chroma:
        out["chroma"] = ChromaRetriever(passages, embedder, vec)
    if rerank:
        out["hybrid+rerank"] = Reranker(hybrid, scorer=scorer)
    if frameworks:
        from .frameworks import LangChainHybrid, LlamaIndexHybrid

        out["langchain"] = LangChainHybrid(passages, embedder, vec)
        out["llamaindex"] = LlamaIndexHybrid(passages, embedder, vec)
    return out
