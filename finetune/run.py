"""Train both models and report macro-F1 on (1) held-out books and (2) hand-written paraphrases.

    python -m finetune.run --kb kb/evidence.jsonl
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from sklearn.metrics import classification_report, f1_score

from .data import LABELS, load_examples, load_paraphrases, regex_label, split_by_book
from .models import Baseline, LoRAClassifier


def score(y, p) -> dict:
    return {"macro_f1": round(f1_score(y, p, labels=LABELS, average="macro", zero_division=0), 3),
            "per_class": {k: round(v["f1-score"], 3) for k, v in
                          classification_report(y, p, labels=LABELS, output_dict=True, zero_division=0).items()
                          if k in LABELS}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kb", default="kb/evidence.jsonl")
    ap.add_argument("--model", default="distilbert-base-uncased")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--out", default="eval/finetune_results.json")
    ap.add_argument("--save", default=".cache/lora_kind_classifier")
    a = ap.parse_args()

    train, test = split_by_book(load_examples(a.kb))
    para = load_paraphrases()
    Xtr, ytr = [e["text"] for e in train], [e["label"] for e in train]
    Xte, yte = [e["text"] for e in test], [e["label"] for e in test]
    Xp, yp = [e["text"] for e in para], [e["label"] for e in para]
    res = {"n_train": len(train), "n_test": len(test), "n_paraphrases": len(para),
           "test_books": len({e["book"] for e in test})}

    res["regex_on_paraphrases"] = score(yp, [regex_label(t) for t in Xp])

    t0 = time.perf_counter()
    base = Baseline().fit(Xtr, ytr)
    res["baseline"] = {"test": score(yte, base.predict(Xte)), "paraphrases": score(yp, base.predict(Xp)),
                       "train_seconds": round(time.perf_counter() - t0, 1)}

    t0 = time.perf_counter()
    lora = LoRAClassifier(a.model)
    res["lora_trainable_share"] = round(lora.trainable_share(), 4)
    lora.fit(Xtr, ytr, epochs=a.epochs)
    res["lora"] = {"test": score(yte, lora.predict(Xte)), "paraphrases": score(yp, lora.predict(Xp)),
                   "train_seconds": round(time.perf_counter() - t0, 1), "history": lora.history,
                   "device": lora.dev, "model": a.model}
    lora.save(a.save)
    Path(a.out).write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "lora" or True}, indent=2)[:3000])


if __name__ == "__main__":
    main()
