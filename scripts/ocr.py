#!/usr/bin/env python3
"""
Phase 0b — OCR recovery of image-only sources using the macOS Vision framework.

Why Vision and not Tesseract: no Homebrew on this machine, and Vision's
VNRecognizeTextRequest with accurate-level recognition outperforms Tesseract on
scanned book pages, especially the mixed text/chart layouts throughout this library.

Renders each page at 300 DPI, OCRs it, writes page-delimited text into corpus/
using the same \f<<<PAGE n>>>\f convention as extract.py so citations stay uniform.

Resumable: a page already present in the sidecar .jsonl is not redone.
"""
import json
import sys
import tempfile
from pathlib import Path

import pymupdf
import Vision
from Foundation import NSURL
from Quartz import CGImageSourceCreateWithURL, CGImageSourceCreateImageAtIndex

OUT = Path(__file__).resolve().parent.parent  # repository root
SRC = OUT / "library"  # put your own book files here (not included)
CORPUS = OUT / "corpus"
KB = OUT / "kb"
CACHE = KB / "ocr_cache"
CACHE.mkdir(parents=True, exist_ok=True)

DPI = 300


def ocr_image(png_path: Path) -> str:
    """Run Vision accurate-level OCR on one image file, return recognised text."""
    url = NSURL.fileURLWithPath_(str(png_path))
    src = CGImageSourceCreateWithURL(url, None)
    if src is None:
        return ""
    cg = CGImageSourceCreateImageAtIndex(src, 0, None)
    if cg is None:
        return ""

    lines = []

    def handler(request, error):
        if error:
            return
        for obs in request.results() or []:
            cand = obs.topCandidates_(1)
            if cand and len(cand):
                lines.append(cand[0].string())

    req = Vision.VNRecognizeTextRequest.alloc().initWithCompletionHandler_(handler)
    req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    req.setUsesLanguageCorrection_(True)
    req.setRecognitionLanguages_(["en-US"])

    Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(cg, None) \
        .performRequests_error_([req], None)
    return "\n".join(lines)


def ocr_pdf(path: Path, slug: str) -> dict:
    cache_file = CACHE / f"{slug}.jsonl"
    done = {}
    if cache_file.exists():
        for line in cache_file.read_text("utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["page"]] = r["text"]

    try:
        doc = pymupdf.open(path)
    except Exception as e:
        return {"slug": slug, "status": "FAILED", "error": str(e)}

    if doc.is_encrypted and not doc.authenticate(""):
        doc.close()
        return {"slug": slug, "status": "ENCRYPTED"}

    n = doc.page_count
    mat = pymupdf.Matrix(DPI / 72, DPI / 72)
    total_new = 0

    with cache_file.open("a", encoding="utf-8") as cf, \
         tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "p.png"
        for i in range(1, n + 1):
            if i in done:
                continue
            try:
                pix = doc[i - 1].get_pixmap(matrix=mat, alpha=False)
                pix.save(tmp)
                text = ocr_image(tmp)
            except Exception as e:
                text = ""
                print(f"    ! page {i}: {e}", file=sys.stderr)
            done[i] = text
            cf.write(json.dumps({"page": i, "text": text}) + "\n")
            cf.flush()
            total_new += 1
            if i % 25 == 0 or i == n:
                print(f"    page {i}/{n}", flush=True)

    doc.close()

    body = "".join(f"\f<<<PAGE {i}>>>\f\n{done.get(i,'')}\n" for i in range(1, n + 1))
    (CORPUS / f"{slug}.txt").write_text(body, "utf-8")
    words = sum(len(t.split()) for t in done.values())
    return {"slug": slug, "status": "OK", "pages": n, "words": words, "new_pages": total_new}


def main():
    targets = json.loads((KB / "ocr_targets.json").read_text())
    results = []
    for i, t in enumerate(targets, 1):
        path = SRC / t["file"]
        print(f"[{i}/{len(targets)}] OCR {t['file']}  ({t.get('pages','?')}p)", flush=True)
        r = ocr_pdf(path, t["slug"])
        r["file"] = t["file"]
        results.append(r)
        print(f"    -> {r.get('status')} {r.get('words',0):,} words", flush=True)
        (KB / "ocr_results.json").write_text(json.dumps(results, indent=2), "utf-8")

    print("\n=== OCR SUMMARY ===")
    for r in results:
        print(f"  {r.get('words',0):>8,}w  {r.get('status'):<10} {r['file'][:60]}")


if __name__ == "__main__":
    main()
