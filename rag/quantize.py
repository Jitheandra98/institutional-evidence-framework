"""Int8 dynamic quantization of the embedding model, and a benchmark of what it costs and saves.

    python -m rag.quantize        # speed, model size and retrieval quality: float32 vs int8
"""
from __future__ import annotations

import io
import time

import numpy as np

from .embed import STEmbedder


class QuantizedSTEmbedder(STEmbedder):
    """Same model with every Linear layer converted to int8 weights (activations quantized on the fly)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        import torch
        from torch.ao.quantization import quantize_dynamic

        if "qnnpack" in torch.backends.quantized.supported_engines and \
                "fbgemm" not in torch.backends.quantized.supported_engines:
            torch.backends.quantized.engine = "qnnpack"      # Apple silicon / ARM
        self.model = quantize_dynamic(self.model.to("cpu"), {torch.nn.Linear}, dtype=torch.qint8)
        self.model.to("cpu")
        self.name = self.name + "+int8"


def model_bytes(embedder) -> int:
    import torch

    buf = io.BytesIO()
    torch.save(embedder.model.state_dict(), buf)
    return buf.tell()


def main() -> None:
    from . import corpus, evalset, metrics
    from .retrieve import DenseRetriever

    ps = corpus.load()
    items = evalset.expand_duplicates(evalset.load("eval/definitions.jsonl"), ps)
    sample = [p.text for p in ps[:2000]]
    rows = []
    for label, emb in (("float32", STEmbedder()), ("int8", QuantizedSTEmbedder())):
        emb.model.to("cpu")
        t0 = time.perf_counter()
        emb.encode(sample)
        speed = len(sample) / (time.perf_counter() - t0)
        vec = emb.encode([p.text for p in ps])
        m = metrics.evaluate(DenseRetriever(ps, emb, vec), items)
        rows.append((label, model_bytes(emb) / 1e6, speed, m["recall@1"], m["recall@10"], m["mrr"]))
    print(f"{'model':8} {'size MB':>8} {'passages/s':>11} {'recall@1':>9} {'recall@10':>10} {'MRR':>6}")
    for r in rows:
        print(f"{r[0]:8} {r[1]:8.1f} {r[2]:11.0f} {r[3]:9.3f} {r[4]:10.3f} {r[5]:6.3f}")


if __name__ == "__main__":
    main()
