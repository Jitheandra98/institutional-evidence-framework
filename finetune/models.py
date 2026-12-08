"""Baseline (TF-IDF + logistic regression) and a LoRA fine-tuned transformer with a plain PyTorch training loop."""
from __future__ import annotations

import time

import numpy as np

from .data import LABELS


class Baseline:
    name = "tfidf+logreg"

    def fit(self, texts, labels):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline

        self.pipe = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                                  LogisticRegression(max_iter=2000, class_weight="balanced"))
        self.pipe.fit(texts, labels)
        return self

    def predict(self, texts):
        return list(self.pipe.predict(texts))


def device():
    import torch

    return "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"


class LoRAClassifier:
    """A pretrained encoder with low-rank adapters on the attention projections; only ~1 % of weights train."""

    name = "lora"

    def __init__(self, model_name: str = "distilbert-base-uncased", r: int = 8, alpha: int = 16,
                 target_modules=("q_lin", "v_lin"), max_len: int = 96, model=None, tokenizer=None):
        from peft import LoraConfig, get_peft_model
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.tok = tokenizer or AutoTokenizer.from_pretrained(model_name)
        base = model or AutoModelForSequenceClassification.from_pretrained(
            model_name, num_labels=len(LABELS), id2label=dict(enumerate(LABELS)),
            label2id={l: i for i, l in enumerate(LABELS)})
        cfg = LoraConfig(r=r, lora_alpha=alpha, lora_dropout=0.1, target_modules=list(target_modules),
                         task_type="SEQ_CLS")
        self.model = get_peft_model(base, cfg)
        self.max_len = max_len
        self.dev = device()
        self.model.to(self.dev)
        self.history: list[dict] = []

    def trainable_share(self) -> float:
        t = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
        a = sum(p.numel() for p in self.model.parameters())
        return t / a

    def _batch(self, texts):
        enc = self.tok(list(texts), truncation=True, max_length=self.max_len, padding=True, return_tensors="pt")
        return {k: v.to(self.dev) for k, v in enc.items()}

    def fit(self, texts, labels, epochs: int = 2, batch_size: int = 32, lr: float = 5e-4, seed: int = 0):
        import torch

        torch.manual_seed(seed)
        y = torch.tensor([LABELS.index(l) for l in labels])
        counts = torch.bincount(y, minlength=len(LABELS)).float()
        weights = (counts.sum() / (len(LABELS) * counts.clamp(min=1))).to(self.dev)   # balance the classes
        loss_fn = torch.nn.CrossEntropyLoss(weight=weights)
        opt = torch.optim.AdamW([p for p in self.model.parameters() if p.requires_grad], lr=lr)
        steps = epochs * ((len(texts) + batch_size - 1) // batch_size)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.1)
        rng = np.random.default_rng(seed)
        self.model.train()
        for ep in range(epochs):
            order = rng.permutation(len(texts))
            total, t0 = 0.0, time.perf_counter()
            for a in range(0, len(order), batch_size):
                idx = order[a:a + batch_size]
                out = self.model(**self._batch([texts[i] for i in idx]))
                loss = loss_fn(out.logits, y[idx].to(self.dev))
                opt.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                opt.step()
                sched.step()
                total += loss.item() * len(idx)
            self.history.append({"epoch": ep + 1, "loss": total / len(texts), "seconds": time.perf_counter() - t0})
        return self

    def predict(self, texts, batch_size: int = 64):
        import torch

        self.model.eval()
        out = []
        with torch.no_grad():
            for a in range(0, len(texts), batch_size):
                logits = self.model(**self._batch(texts[a:a + batch_size])).logits
                out += [LABELS[i] for i in logits.argmax(-1).tolist()]
        return out

    def save(self, path: str) -> None:
        self.model.save_pretrained(path)
        self.tok.save_pretrained(path)
