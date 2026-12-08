"""The same hybrid retrieval built with LangChain and with LlamaIndex, so the three can be compared on one test set.

Both reuse this repo's embedder and the cached passage vectors, so differences come from the framework's
retrieval logic (BM25 implementation, fusion method), not from a different embedding model.
"""
from __future__ import annotations

import numpy as np

from .corpus import Passage
from .retrieve import Hit


# ---------------------------------------------------------------- LangChain
def _lc_embeddings(embedder):
    from langchain_core.embeddings import Embeddings

    class Adapter(Embeddings):
        def embed_documents(self, texts):
            return embedder.encode(list(texts)).tolist()

        def embed_query(self, text):
            return embedder.encode([text])[0].tolist()

    return Adapter()


class LangChainHybrid:
    """LangChain FAISS vector store + LangChain BM25Retriever, fused by EnsembleRetriever (weighted RRF)."""

    name = "langchain"

    def __init__(self, passages: list[Passage], embedder, vectors: np.ndarray, depth: int = 50):
        from langchain_classic.retrievers import EnsembleRetriever
        from langchain_community.retrievers import BM25Retriever
        from langchain_community.vectorstores import FAISS
        from langchain_core.documents import Document

        self.by_pid = {p.pid: p for p in passages}
        metas = [{"pid": p.pid, "book": p.book, "page": p.page, "kind": p.kind} for p in passages]
        store = FAISS.from_embeddings(list(zip([p.text for p in passages], vectors.tolist())),
                                      _lc_embeddings(embedder), metadatas=metas)
        self.vector = store.as_retriever(search_kwargs={"k": depth})
        from .retrieve import tokenize

        # Same tokenizer as our BM25: LangChain's default only splits on spaces (no lowercasing or punctuation).
        self.bm25 = BM25Retriever.from_documents([Document(page_content=p.text, metadata=m)
                                                  for p, m in zip(passages, metas)], k=depth,
                                                 preprocess_func=tokenize)
        # id_key: fuse by passage id. The default fuses by text, so a passage copied into several books
        # (this library has duplicates) collects one RRF score per copy and jumps above the right answer.
        self.ensemble = EnsembleRetriever(retrievers=[self.bm25, self.vector], weights=[0.5, 0.5], id_key="pid")

    def search(self, query: str, k: int = 10) -> list[Hit]:
        docs = self.ensemble.invoke(query)[:k]
        return [Hit(self.by_pid[d.metadata["pid"]], 1.0 / (i + 1), self.name) for i, d in enumerate(docs)]


# ---------------------------------------------------------------- LlamaIndex
def _li_embedding(embedder):
    from llama_index.core.embeddings import BaseEmbedding

    class Adapter(BaseEmbedding):
        def _get_query_embedding(self, query: str):
            return embedder.encode([query])[0].tolist()

        def _get_text_embedding(self, text: str):
            return embedder.encode([text])[0].tolist()

        def _get_text_embeddings(self, texts):
            return embedder.encode(list(texts)).tolist()

        async def _aget_query_embedding(self, query: str):
            return self._get_query_embedding(query)

    return Adapter(model_name=getattr(embedder, "name", "custom"))


class LlamaIndexHybrid:
    """LlamaIndex VectorStoreIndex + BM25Retriever, fused by QueryFusionRetriever (reciprocal rerank, no LLM rewrites)."""

    name = "llamaindex"

    def __init__(self, passages: list[Passage], embedder, vectors: np.ndarray, depth: int = 50):
        from llama_index.core import Settings, VectorStoreIndex
        from llama_index.core.llms import MockLLM
        from llama_index.core.retrievers import QueryFusionRetriever
        from llama_index.core.schema import TextNode
        from llama_index.retrievers.bm25 import BM25Retriever

        Settings.llm = MockLLM()                      # never call a paid model implicitly
        self.by_pid = {p.pid: p for p in passages}
        nodes = [TextNode(id_=str(p.pid), text=p.text, embedding=v.tolist(),
                          metadata={"pid": p.pid, "book": p.book, "page": p.page})
                 for p, v in zip(passages, vectors)]
        emb = _li_embedding(embedder)
        index = VectorStoreIndex(nodes, embed_model=emb)
        self.fusion = QueryFusionRetriever(
            [index.as_retriever(similarity_top_k=depth), BM25Retriever.from_defaults(nodes=nodes, similarity_top_k=depth)],
            mode="reciprocal_rerank", num_queries=1, similarity_top_k=depth, use_async=False)

    def search(self, query: str, k: int = 10) -> list[Hit]:
        res = self.fusion.retrieve(query)[:k]
        return [Hit(self.by_pid[int(r.node.metadata["pid"])], float(r.score or 0.0), self.name) for r in res]
