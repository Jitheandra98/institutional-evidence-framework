import os

os.environ["IEF_SKIP_STARTUP"] = "1"

import pytest
from fastapi.testclient import TestClient

from rag import answer as ans
from rag import api, evalset, metrics, pipeline
from rag.corpus import Passage
from rag.embed import HashEmbedder
from rag.retrieve import Hit, rrf

DOCS = [
    ("Bulkowski", 10, "DEFINITION", "A throwback is a return of price to the breakout level after an upward breakout."),
    ("Bulkowski", 11, "QUANTIFIED", "Throwbacks occur in 59 percent of upward breakouts from rectangles."),
    ("Brooks", 50, "DEFINITION", "A failed breakout is a breakout that reverses before it reaches a measured move."),
    ("Brooks", 51, "RULE", "After a failed breakout, look for a trade in the opposite direction."),
    ("Elder", 7, "RULE", "Never risk more than two percent of your account on a single trade."),
    ("Murphy", 3, "DEFINITION", "A trendline is a straight line connecting successive lows in an uptrend."),
]
P = [Passage(i, b, pg, k, t) for i, (b, pg, k, t) in enumerate(DOCS)]


@pytest.fixture(scope="module")
def rs(tmp_path_factory):
    os.chdir(tmp_path_factory.mktemp("cache"))
    return pipeline.build(P, HashEmbedder(), rerank=True, chroma=True,
                          scorer=lambda q, texts: [len(set(q.lower().split()) & set(t.lower().split())) for t in texts])


@pytest.mark.parametrize("name", ["bm25", "dense", "chroma", "hybrid", "hybrid+rerank"])
def test_every_retriever_finds_the_definition(rs, name):
    hits = rs[name].search("what is a throwback after a breakout", 3)
    assert 0 in [h.passage.pid for h in hits]


def test_rrf_rewards_agreement():
    a, b, c = P[0], P[1], P[2]
    fused = rrf([[Hit(a, 1, "x"), Hit(b, 1, "x")], [Hit(a, 1, "y"), Hit(c, 1, "y")]], k=3)
    assert fused[0].passage.pid == a.pid


def test_extractive_answer_cites_book_and_page(rs):
    r = ans.answer("risk per trade", rs["hybrid"].search("risk per trade", 3))
    assert r.citations and r.citations[0]["book"] == "Elder" and r.citations[0]["page"] == 7


def test_refuses_below_threshold(rs):
    r = ans.answer("x", rs["dense"].search("quantum chromodynamics", 3), min_score=0.99)
    assert r.refused and r.answer == "NOT IN LIBRARY"


def test_llm_citation_outside_retrieved_set_is_rejected(rs):
    hits = rs["hybrid"].search("failed breakout", 2)
    bad = lambda backend, prompt: {"answer": "Something [9]", "citations": [9]}
    with pytest.raises(ans.CitationError):
        ans.answer("failed breakout", hits, backend="openai", llm=bad)


def test_llm_answer_without_citations_is_rejected(rs):
    hits = rs["hybrid"].search("failed breakout", 2)
    with pytest.raises(ans.CitationError):
        ans.answer("q", hits, backend="openai", llm=lambda b, p: {"answer": "trust me", "citations": []})


def test_llm_valid_answer_maps_citations(rs):
    hits = rs["hybrid"].search("failed breakout", 2)
    r = ans.answer("q", hits, backend="openai", llm=lambda b, p: {"answer": "It reverses [1]", "citations": [1]})
    assert r.citations[0]["pid"] == hits[0].passage.pid and not r.refused


def test_evalset_builds_definition_questions():
    items = evalset.build(P)
    assert {"what is throwback?", "what is failed breakout?", "what is trendline?"} <= {i["query"].lower() for i in items}


def test_metrics():
    assert metrics.recall_at_k([3, 1, 2], {1}, 1) == 0 and metrics.recall_at_k([3, 1, 2], {1}, 2) == 1
    assert metrics.reciprocal_rank([3, 1, 2], {2}) == pytest.approx(1 / 3)


def test_api(rs):
    api.init(passages=P, embedder=HashEmbedder(), rerank=False)
    c = TestClient(api.app)
    assert c.get("/health").json() == {"ok": True}
    s = c.get("/search", params={"q": "trendline uptrend", "k": 2}).json()
    assert s[0]["book"] == "Murphy"
    a = c.get("/ask", params={"q": "two percent risk"}).json()
    assert a["citations"][0]["book"] == "Elder"
    assert c.get("/search", params={"q": "x y", "retriever": "nope"}).status_code == 400


def test_duplicate_passages_from_copied_books_are_merged():
    dup = [Hit(P[2], 1.0, "x"), Hit(Passage(99, "Copy", 1, "DEFINITION", P[2].text.upper()), 0.9, "x"), Hit(P[3], 0.8, "x")]
    r = ans.answer("q", dup)
    assert [c["pid"] for c in r.citations] == [2, 3]
