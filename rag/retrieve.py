"""Retrievers: BM25 (keywords), dense (FAISS), Chroma (same vectors, different store), hybrid fusion and reranking."""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

from .corpus import Passage

TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


@dataclass
class Hit:
    passage: Passage
    score: float
    source: str


class BM25Retriever:
    name = "bm25"

    def __init__(self, passages: list[Passage]):
        from rank_bm25 import BM25Okapi

        self.passages = passages
        self.bm25 = BM25Okapi([tokenize(p.text) for p in passages])

    def search(self, query: str, k: int = 10) -> list[Hit]:
        s = self.bm25.get_scores(tokenize(query))
        top = np.argsort(-s)[:k]
        return [Hit(self.passages[i], float(s[i]), self.name) for i in top if s[i] > 0]


class DenseRetriever:
    """Exact inner-product search in FAISS over normalized embeddings (cosine similarity)."""

    name = "dense"

    def __init__(self, passages: list[Passage], embedder, vectors: np.ndarray | None = None):
        import faiss

        self.passages = passages
        self.embedder = embedder
        self.vectors = vectors if vectors is not None else embedder.encode([p.text for p in passages])
        self.index = faiss.IndexFlatIP(self.vectors.shape[1])
        self.index.add(self.vectors)

    def search(self, query: str, k: int = 10) -> list[Hit]:
        q = self.embedder.encode([query])
        scores, ids = self.index.search(q, k)
        return [Hit(self.passages[i], float(s), self.name) for s, i in zip(scores[0], ids[0]) if i >= 0]


class ChromaRetriever:
    """The same embeddings stored in an in-memory ChromaDB collection, to compare vector stores."""

    name = "chroma"

    def __init__(self, passages: list[Passage], embedder, vectors: np.ndarray):
        import chromadb

        self.passages = {p.pid: p for p in passages}
        self.embedder = embedder
        client = chromadb.EphemeralClient()
        self.col = client.get_or_create_collection("ief", metadata={"hnsw:space": "cosine"})
        step = 4000
        for a in range(0, len(passages), step):
            chunk = passages[a:a + step]
            self.col.add(ids=[str(p.pid) for p in chunk], embeddings=vectors[a:a + step].tolist(),
                         metadatas=[{"book": p.book, "page": p.page, "kind": p.kind} for p in chunk])

    def search(self, query: str, k: int = 10, where: dict | None = None) -> list[Hit]:
        q = self.embedder.encode([query])[0].tolist()
        r = self.col.query(query_embeddings=[q], n_results=k, where=where)
        return [Hit(self.passages[int(i)], 1.0 - float(d), self.name)
                for i, d in zip(r["ids"][0], r["distances"][0])]


def rrf(result_lists: list[list[Hit]], k: int = 10, c: int = 60) -> list[Hit]:
    """Reciprocal rank fusion: score = sum of 1 / (c + rank) over the lists a passage appears in."""
    score: dict[int, float] = {}
    keep: dict[int, Passage] = {}
    for hits in result_lists:
        for rank, h in enumerate(hits, start=1):
            score[h.passage.pid] = score.get(h.passage.pid, 0.0) + 1.0 / (c + rank)
            keep[h.passage.pid] = h.passage
    order = sorted(score, key=lambda pid: -score[pid])[:k]
    return [Hit(keep[pid], score[pid], "hybrid") for pid in order]


class HybridRetriever:
    name = "hybrid"

    def __init__(self, bm25: BM25Retriever, dense: DenseRetriever, depth: int = 50):
        self.bm25, self.dense, self.depth = bm25, dense, depth

    def search(self, query: str, k: int = 10) -> list[Hit]:
        return rrf([self.bm25.search(query, self.depth), self.dense.search(query, self.depth)], k=k)


class Reranker:
    """Cross-encoder that reads query and passage together; slower but more precise than vector similarity."""

    name = "rerank"
    DEFAULT = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    def __init__(self, base, model: str = DEFAULT, depth: int = 30, scorer=None):
        self.base, self.depth = base, depth
        if scorer is None:
            from sentence_transformers import CrossEncoder

            ce = CrossEncoder(model)
            scorer = lambda q, texts: ce.predict([(q, t) for t in texts])
        self.scorer = scorer

    def search(self, query: str, k: int = 10) -> list[Hit]:
        cand = self.base.search(query, self.depth)
        if not cand:
            return []
        s = np.asarray(self.scorer(query, [h.passage.text for h in cand]), dtype=float)
        order = np.argsort(-s)[:k]
        return [Hit(cand[i].passage, float(s[i]), self.name) for i in order]
