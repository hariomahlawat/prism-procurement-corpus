"""Read scanned pages twice with different settings and list where the two readings disagree.

Writes an UNVERIFIED sidecar text file with page markers. It never alters the source PDF. Agreement
between passes lowers risk but is not verification: both passes share one engine and one image.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from crosscheck_ocr import difference, tokens
from inspect_pdf import run

PASSES = (("300", "4"), ("200", "6"))


def read(pdf, page, dpi, psm):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", dpi, "-gray", "-png", "-singlefile", "-f", str(page), "-l", str(page), str(pdf), f"{d}/p"],
                       check=True, capture_output=True, timeout=120)
        done = subprocess.run(["tesseract", f"{d}/p.png", "-", "--psm", psm, "-l", "eng"], check=True, capture_output=True,
                              text=True, timeout=240, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
        return done.stdout


def page_reading(job):
    pdf, page = job
    first, second = (read(pdf, page, *p) for p in PASSES)
    (an, aw), (bn, bw) = tokens(first), tokens(second)
    return first, {"page": page, "alnum": sum(c.isalnum() for c in first),
                   "number_disagreements": difference(an, bn), "critical_word_disagreements": difference(aw, bw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdfs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    counts = {p: int(run("pdfinfo", str(p)).split("Pages:")[1].split()[0]) for p in args.pdfs}
    jobs = [(p, n) for p in args.pdfs for n in range(1, counts[p] + 1)]
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        done = dict(zip(jobs, pool.map(page_reading, jobs)))
    for pdf in args.pdfs:
        pages = [done[(pdf, n)] for n in range(1, counts[pdf] + 1)]
        text = "".join(f"[[UNVERIFIED OCR PDF PAGE {n}]]\n{t}\n" for n, (t, _) in enumerate(pages, 1))
        (args.out / f"{pdf.stem}.ocr.txt").write_text(text)
        (args.out / f"{pdf.stem}.ocr.json").write_text(json.dumps(
            {"source_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(), "status": "unverified_ocr",
             "passes": [{"dpi": d, "psm": p} for d, p in PASSES], "pages": [r for _, r in pages]}, indent=1) + "\n")
        flagged = [r["page"] for _, r in pages if r["number_disagreements"] or r["critical_word_disagreements"]]
        print(pdf.stem, "pages", counts[pdf], "with disagreements", flagged)


if __name__ == "__main__":
    main()
