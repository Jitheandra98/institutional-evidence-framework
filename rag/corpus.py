"""Load the evidence base: one JSON object per line with book, page, kind and text."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_KB = Path(os.environ.get("IEF_KB", "kb/evidence.jsonl"))


@dataclass(frozen=True)
class Passage:
    pid: int
    book: str
    page: int
    kind: str
    text: str

    def cite(self) -> str:
        return f"{self.book}, p. {self.page}"


def load(path: str | Path = DEFAULT_KB) -> list[Passage]:
    rows = []
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            if line.strip():
                d = json.loads(line)
                rows.append(Passage(i, d["book"], int(d["page"]), d.get("kind", ""), d["text"]))
    return rows
