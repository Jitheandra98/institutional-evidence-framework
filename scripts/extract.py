#!/usr/bin/env python3
"""
Phase 1a — Corpus extraction.

Reads every source in the library folder and writes:
  corpus/<slug>.txt      page-delimited plain text  (\f<<<PAGE n>>>\f markers)
  kb/manifest.json       per-file metadata: pages, words, chars/page, scanned?, hash

Design notes:
  - Page markers are preserved so every later citation can carry a real page number.
  - "scanned" = median chars/page below threshold -> text layer is absent/poor.
    Those files are flagged, NOT silently treated as empty.
  - Exact-duplicate detection via sha256 of raw bytes AND of normalised text,
    so re-encoded copies of the same book still collapse.
"""
import hashlib
import json
import re
import statistics
import sys
import zipfile
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "library"  # put your own book files here (not included)
OUT = Path(__file__).resolve().parent.parent  # repository root
CORPUS = OUT / "corpus"
KB = OUT / "kb"

SCANNED_CHARS_PER_PAGE = 200  # below this median -> no usable text layer


def slug(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", Path(name).stem).strip("_")
    return s[:90] or "untitled"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def extract_pdf(path: Path):
    import pymupdf
    pages = []
    with pymupdf.open(path) as doc:
        for i, page in enumerate(doc, 1):
            try:
                pages.append(page.get_text("text"))
            except Exception as e:  # a corrupt page must not kill the book
                pages.append("")
                print(f"    ! page {i} failed: {e}", file=sys.stderr)
    return pages


def extract_epub(path: Path):
    """Minimal EPUB reader: pull text from the XHTML spine items, in archive order."""
    pages = []
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith((".xhtml", ".html", ".htm"))]
        for n in sorted(names):
            raw = z.read(n).decode("utf-8", "ignore")
            raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
            txt = re.sub(r"(?s)<[^>]+>", " ", raw)
            txt = re.sub(r"&nbsp;?", " ", txt)
            txt = re.sub(r"&amp;", "&", txt)
            txt = re.sub(r"[ \t]+", " ", txt)
            if txt.strip():
                pages.append(txt)
    return pages


def extract_docx(path: Path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = xml.replace("</w:p>", "\n")
    txt = re.sub(r"(?s)<[^>]+>", "", xml)
    # docx has no pages in the file; chunk at ~3000 chars so citations stay locatable
    return [txt[i:i + 3000] for i in range(0, len(txt), 3000)] or [""]


def extract_txt(path: Path):
    txt = path.read_text("utf-8", "ignore")
    return [txt[i:i + 3000] for i in range(0, len(txt), 3000)] or [""]


HANDLERS = {
    ".pdf": extract_pdf,
    ".epub": extract_epub,
    ".docx": extract_docx,
    ".txt": extract_txt,
}


def main():
    CORPUS.mkdir(parents=True, exist_ok=True)
    KB.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in SRC.iterdir() if p.is_file() and p.suffix.lower() in HANDLERS)
    manifest = []

    for idx, path in enumerate(files, 1):
        print(f"[{idx}/{len(files)}] {path.name}")
        rec = {
            "file": path.name,
            "slug": slug(path.name),
            "ext": path.suffix.lower(),
            "bytes": path.stat().st_size,
            "byte_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        try:
            pages = HANDLERS[path.suffix.lower()](path)
        except Exception as e:
            rec.update(status="FAILED", error=str(e), pages=0, words=0)
            manifest.append(rec)
            print(f"    !! extraction failed: {e}", file=sys.stderr)
            continue

        body = "".join(f"\f<<<PAGE {i}>>>\f\n{p}\n" for i, p in enumerate(pages, 1))
        (CORPUS / f"{rec['slug']}.txt").write_text(body, "utf-8")

        lens = [len(p) for p in pages] or [0]
        text_only = "".join(pages)
        rec.update(
            status="OK",
            pages=len(pages),
            words=len(text_only.split()),
            chars=len(text_only),
            median_chars_per_page=int(statistics.median(lens)),
            empty_pages=sum(1 for L in lens if L < 50),
            text_sha256=hashlib.sha256(norm(text_only).encode()).hexdigest(),
            scanned=bool(statistics.median(lens) < SCANNED_CHARS_PER_PAGE),
        )
        manifest.append(rec)
        flag = "  [SCANNED/NO TEXT LAYER]" if rec["scanned"] else ""
        print(f"    {rec['pages']} pages, {rec['words']:,} words{flag}")

    (KB / "manifest.json").write_text(json.dumps(manifest, indent=2), "utf-8")

    ok = [m for m in manifest if m.get("status") == "OK"]
    print("\n=== SUMMARY ===")
    print(f"files processed : {len(manifest)}")
    print(f"extracted OK    : {len(ok)}")
    failed = sum(1 for m in manifest if m.get("status") == "FAILED")
    print(f"failed          : {failed}")
    print(f"total pages     : {sum(m['pages'] for m in ok):,}")
    print(f"total words     : {sum(m['words'] for m in ok):,}")
    print(f"scanned (no text): {sum(1 for m in ok if m['scanned'])}")


if __name__ == "__main__":
    main()
