"""Compare a PDF's text layer with an independent Tesseract reading of the rendered pages.

Reports, per page, number tokens and meaning-bearing words (not, no, nil, except, unless ...) whose
counts differ. A difference is a pointer to a page a person must look at, not a finding about which
reading is right; agreement does not validate table row/column association.
"""
import argparse
import collections
import concurrent.futures
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

CRITICAL = {"not", "no", "nil", "non", "never", "except", "excluding", "unless", "without", "only", "above", "below",
            "upto", "exceeding", "less", "more", "lakh", "lakhs", "crore", "crores", "full", "shall", "may"}
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?%?")


def tokens(text):
    text = text.lower().replace("\u2019", "'")
    numbers = collections.Counter(t.replace(",", "") for t in NUMBER.findall(text))
    words = collections.Counter(w for w in re.findall(r"[a-z]+", text) if w in CRITICAL)
    return numbers, words


def difference(layer, ocr):
    keys = sorted(set(layer) | set(ocr))
    return {k: [layer[k], ocr[k]] for k in keys if layer[k] != ocr[k]}


def page_check(pdf, page, dpi):
    layer = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(pdf), "-"],
                           capture_output=True, text=True, check=True, timeout=60).stdout
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-png", "-singlefile", "-f", str(page), "-l", str(page),
                        str(pdf), f"{d}/p"], check=True, timeout=120, capture_output=True)
        env = dict(os.environ, OMP_THREAD_LIMIT="1")
        read = subprocess.run(["tesseract", f"{d}/p.png", "-", "--psm", "4", "-l", "eng"],
                              capture_output=True, text=True, check=True, timeout=180, env=env).stdout
    (ln, lw), (on, ow) = tokens(layer), tokens(read)
    total = sum(ln.values())
    common = sum((ln & on).values())
    return {"page": page, "layer_numbers": total, "numbers_confirmed": common,
            "number_differences": difference(ln, on), "critical_word_differences": difference(lw, ow)}


def parse_pages(spec):
    pages = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        pages += range(int(a), int(b or a) + 1)
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--pages", required=True, help="e.g. 1-3,7")
    parser.add_argument("--dpi", type=int, default=200)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        rows = list(pool.map(lambda p: page_check(args.pdf, p, args.dpi), parse_pages(args.pages)))
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
