"""Fine-tuning pipeline tests. No model download: the LoRA test builds a tiny random DistilBERT."""
import json

import pytest

from finetune import data
from finetune.data import LABELS


def kb(tmp_path):
    rows = []
    for b in range(10):
        rows += [{"book": f"b{b}", "page": 1, "kind": "RULE", "text": f"Never risk more than {b} units on trade {b}."},
                 {"book": f"b{b}", "page": 2, "kind": "DEFINITION", "text": f"A thing{b} is defined as a pattern {b}."},
                 {"book": f"b{b}", "page": 3, "kind": "QUANTIFIED", "text": f"It worked {b}0% of the time in sample {b}."}]
    rows.append({"book": "b0", "page": 9, "kind": "RULE", "text": "Shared sentence in two classes."})
    rows.append({"book": "b1", "page": 9, "kind": "DEFINITION", "text": "Shared sentence in two classes."})
    rows.append({"book": "copy", "page": 1, "kind": "RULE", "text": "Never risk more than 1 units on trade 1."})
    p = tmp_path / "kb.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return str(p)


def test_examples_drop_ambiguous_and_duplicates(tmp_path):
    ex = data.load_examples(kb(tmp_path))
    texts = [e["text"] for e in ex]
    assert "Shared sentence in two classes." not in texts and len(texts) == len(set(texts)) == 30


def test_split_has_no_book_or_text_overlap(tmp_path):
    tr, te = data.split_by_book(data.load_examples(kb(tmp_path)))
    assert tr and te
    assert not ({e["book"] for e in tr} & {e["book"] for e in te})
    assert not ({e["text"] for e in tr} & {e["text"] for e in te})


def test_regex_labels_match_the_extractor_and_miss_the_paraphrases():
    assert data.regex_label("Never risk more than two percent of your account on a single trade") == "RULE"
    assert data.regex_label("A breakaway gap is defined as a gap that starts a new trend.") == "DEFINITION"
    para = data.load_paraphrases()
    assert len(para) == 30 and {p["label"] for p in para} == set(LABELS)
    assert all(data.regex_label(p["text"]) == "NONE" for p in para)


def test_baseline_learns_a_toy_task(tmp_path):
    from finetune.models import Baseline

    ex = data.load_examples(kb(tmp_path))
    m = Baseline().fit([e["text"] for e in ex], [e["label"] for e in ex])
    assert m.predict(["Never risk more than 7 units on trade 7."]) == ["RULE"]


def test_lora_trains_only_adapters_and_loss_falls(tmp_path):
    torch = pytest.importorskip("torch")
    pytest.importorskip("peft")
    from transformers import BertTokenizerFast, DistilBertConfig, DistilBertForSequenceClassification

    from finetune.models import LoRAClassifier

    words = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "never", "risk", "a", "is", "defined", "it", "worked",
             "%", "of", "the", "time", "more", "than", "units", "on", "trade", "thing", "as", "pattern", "in", "sample"]
    words += [str(i) for i in range(10)] + [f"{i}0" for i in range(10)]
    (tmp_path / "vocab.txt").write_text("\n".join(words))
    tok = BertTokenizerFast(vocab_file=str(tmp_path / "vocab.txt"))
    cfg = DistilBertConfig(vocab_size=len(words), dim=32, hidden_dim=64, n_layers=2, n_heads=2,
                           max_position_embeddings=64, num_labels=3)
    model = DistilBertForSequenceClassification(cfg)
    clf = LoRAClassifier(model=model, tokenizer=tok, max_len=32)
    clf.dev = "cpu"
    clf.model.to("cpu")
    assert clf.trainable_share() < 0.5
    ex = data.load_examples(kb(tmp_path))
    X, y = [e["text"] for e in ex], [e["label"] for e in ex]
    clf.fit(X, y, epochs=12, batch_size=8, lr=5e-3)
    assert clf.history[-1]["loss"] < clf.history[0]["loss"]
    assert set(clf.predict(X[:5])) <= set(LABELS)
