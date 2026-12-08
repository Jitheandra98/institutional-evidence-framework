"""FastAPI service: /search and /ask, with a small in-memory cache for repeated questions."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from pydantic import BaseModel

from . import answer as ans
from . import corpus, grounding, pipeline, security

STATE: dict = {}
LIMITER = security.RateLimiter(limit=int(os.environ.get("IEF_RATE_LIMIT", "30")), window=60)


def guard(request: Request, x_api_key: str | None = Header(default=None)) -> None:
    try:
        security.check_api_key(x_api_key)
    except PermissionError as e:
        raise HTTPException(401, str(e))
    client = x_api_key or (request.client.host if request.client else "unknown")
    if not LIMITER.allow(client):
        raise HTTPException(429, "rate limit exceeded")


@asynccontextmanager
async def lifespan(_app):
    if os.environ.get("IEF_SKIP_STARTUP") != "1" and "r" not in STATE:
        init()
    yield


app = FastAPI(title="IEF evidence search", version="1.0", lifespan=lifespan)


def init(passages=None, embedder=None, rerank: bool = True) -> None:
    if embedder is None:
        from .embed import STEmbedder

        embedder = STEmbedder()
    passages = passages if passages is not None else corpus.load(os.environ.get("IEF_KB", corpus.DEFAULT_KB))
    STATE["r"] = pipeline.build(passages, embedder, rerank=rerank, chroma=False)
    STATE["default"] = "hybrid+rerank" if rerank else "hybrid"
    _ask.cache_clear()


class Citation(BaseModel):
    n: int
    book: str
    page: int
    pid: int


class AskOut(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    refused: bool
    backend: str
    faithfulness: float


@app.get("/health")
def health() -> dict:
    return {"ok": "r" in STATE}


@app.get("/search", dependencies=[Depends(guard)])
def search(q: str = Query(min_length=2), k: int = Query(10, ge=1, le=50), retriever: str | None = None) -> list[dict]:
    try:
        q = security.check_question(q)
    except security.SecurityError as e:
        raise HTTPException(400, str(e))
    if "r" not in STATE:
        raise HTTPException(503, "index not loaded")
    name = retriever or STATE["default"]
    if name not in STATE["r"]:
        raise HTTPException(400, f"unknown retriever {name}")
    return [{"pid": h.passage.pid, "book": h.passage.book, "page": h.passage.page, "kind": h.passage.kind,
             "score": h.score, "text": h.passage.text} for h in STATE["r"][name].search(q, k)]


@lru_cache(maxsize=512)
def _ask(q: str, backend: str) -> AskOut:
    hits = STATE["r"][STATE["default"]].search(q, 10)
    r = ans.answer(q, hits, backend=backend)
    used = ans.dedupe(hits)[:5]
    faith = 0.0 if r.refused else grounding.grounding_report(r.answer, used)["faithfulness"]
    return AskOut(question=r.question, answer=r.answer, citations=r.citations, refused=r.refused, backend=r.backend,
                  faithfulness=faith)


@app.get("/ask", response_model=AskOut, dependencies=[Depends(guard)])
def ask(q: str = Query(min_length=2), backend: str = "extractive") -> AskOut:
    try:
        q = security.check_question(q)
    except security.SecurityError as e:
        raise HTTPException(400, str(e))
    if "r" not in STATE:
        raise HTTPException(503, "index not loaded")
    try:
        return _ask(q.strip().lower(), backend)
    except ans.CitationError as e:
        raise HTTPException(502, f"model answer rejected: {e}")
