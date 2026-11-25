#!/usr/bin/env python3
"""
Phase 5 — Concept frequency and consensus, derived from the corpus itself.

The brief supplies a concept list up front. That biases the result: you find what
you went looking for. This instead discovers candidate concepts bottom-up as
recurring 2- and 3-word domain phrases, then ranks them by BOOK COUNT (how many
distinct books use the phrase), which is the honest measure of consensus.

Book count, not mention count, is the ranking key: Al Brooks alone contributes
~1.2M words to this library and would otherwise dominate every ranking.
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # repository root
CORPUS = OUT / "corpus"
KB = OUT / "kb"

from mine import EXCLUDE, DUP_SKIP  # reuse the same source filtering

STOP = set("""a an the and or but if then than that this these those there here of in on at to for
with without from by as is are was were be been being it its it's he she they them their his her
you your we our i me my not no nor so such very more most much many few some any all both each
other another same own too also just only can will would could should may might must shall do does
did done have has had having when where which who whom whose what why how while during before after
above below up down out off over under again further once because about against between into through
one two three four five six seven eight nine ten first second next last new old good bad big small
long short high low see figure chapter page table example note also us am were what's don't""".split())

# a candidate term must look like domain vocabulary, not prose
DOMAIN_HINT = re.compile(
    r"trend|price|market|volume|trade|trading|breakout|break|pattern|bar|candle|gap|support|"
    r"resistance|moving average|stop|entry|exit|risk|reward|target|swing|reversal|continuation|"
    r"pullback|retrace|momentum|volatil|range|channel|line|high|low|close|open|signal|setup|"
    r"buy|sell|long|short|position|profit|loss|level|zone|wave|cycle|divergence|consolidat|"
    r"accumulat|distribut|liquid|order|supply|demand|average|indicator|oscillat|strength|"
    r"resist|neckline|shoulder|triangle|wedge|flag|pennant|double|head", re.I)

TOKEN = re.compile(r"[a-z][a-z'\-]+")
PAGE_RX = re.compile(r"\f<<<PAGE \d+>>>\f")


def main():
    book_terms = {}          # slug -> set of terms in that book
    term_counts = Counter()  # global mention counts

    slugs = sorted(p.stem for p in CORPUS.glob("*.txt"))
    slugs = [s for s in slugs if s not in EXCLUDE and s not in DUP_SKIP]

    for slug in slugs:
        raw = (CORPUS / f"{slug}.txt").read_text("utf-8", "ignore")
        raw = PAGE_RX.sub(" ", raw).lower()
        words = TOKEN.findall(raw)
        if len(words) < 2000:
            continue

        seen = set()
        for n in (2, 3):
            for i in range(len(words) - n + 1):
                gram = words[i:i + n]
                if gram[0] in STOP or gram[-1] in STOP:
                    continue
                if any(len(w) < 3 for w in gram):
                    continue
                phrase = " ".join(gram)
                if not DOMAIN_HINT.search(phrase):
                    continue
                seen.add(phrase)
                term_counts[phrase] += 1
        book_terms[slug] = seen
        print(f"  scanned {slug[:60]:<62} {len(seen):>7,} candidate terms", flush=True)

    books_with = Counter()
    for s in book_terms.values():
        for t in s:
            books_with[t] += 1

    n_books = len(book_terms)
    rows = [
        {"term": t, "books": b, "mentions": term_counts[t],
         "book_pct": round(100 * b / n_books, 1)}
        for t, b in books_with.items()
        if b >= 5 and term_counts[t] >= 20
    ]
    rows.sort(key=lambda r: (-r["books"], -r["mentions"]))

    (KB / "concept_frequency.json").write_text(
        json.dumps({"books_analysed": n_books, "terms": rows[:800]}, indent=2), "utf-8")

    print(f"\nbooks analysed: {n_books}")
    print(f"terms surviving (>=5 books, >=20 mentions): {len(rows):,}\n")
    print(f"{'rank':<6}{'term':<38}{'books':>6}{'%':>7}{'mentions':>10}")
    for i, r in enumerate(rows[:70], 1):
        print(f"{i:<6}{r['term'][:37]:<38}{r['books']:>6}{r['book_pct']:>6}%{r['mentions']:>10,}")


if __name__ == "__main__":
    main()
