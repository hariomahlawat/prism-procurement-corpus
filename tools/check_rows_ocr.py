"""Check extracted table rows against an independent OCR reading of each row's own picture.

extract_power_schedules.py reads the PDF text layer. This tool renders each ruled table row, reads the amount
cells and the officer cell separately with Tesseract, and reports the rows where a cell differs. Because each
cell is read from its own place on the page, agreement supports the row/column association as well as the digits.
Small isolated digits are often misread, so a mismatch is a pointer for a person, not an error finding.
"""
import argparse
import concurrent.futures
import difflib
import io
import json
import os
from pathlib import Path
import re
import subprocess

import pdfplumber
from PIL import ImageOps

SCALE = 300 / 72


def norm(text):
    return re.sub(r"[^a-z0-9.%]", "", (text or "").lower().replace("\u2013", "-")).strip(".")


def read(image, psm):
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    out = subprocess.run(["tesseract", "-", "-", "--psm", str(psm), "-l", "eng"], input=buffer.getvalue(), capture_output=True,
                         check=True, timeout=60, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
    return out.stdout.decode(errors="replace")


def similar(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b), autojunk=False).ratio()


def page_rows(job):
    path, number = job
    results = []
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[number - 1]
        picture = page.to_image(resolution=300).original.convert("L")
        for table in page.find_tables():
            for row, texts in zip(table.rows, table.extract()):
                if len(row.cells) != 4 or None in row.cells[1:]:
                    continue
                if (texts[0] or "").replace(" ", "").replace("\n", "").lower().startswith("sub-"):
                    continue
                cells = []
                for box in row.cells[1:]:
                    x0, y0, x1, y1 = (v * SCALE for v in box)
                    crop = picture.crop((int(x0) + 6, int(y0) + 5, int(x1) - 5, int(y1) - 4))
                    cells.append(ImageOps.expand(crop, 30, 255))
                officer = read(cells[0], 6)
                amounts = []
                for cell, text in zip(cells[1:], texts[2:]):
                    readings = [read(cell, psm) for psm in (7, 6, 10)] if norm(text) else [""]
                    amounts.append(any(norm(r) == norm(text) for r in readings))
                results.append({"pdf_page": number, "row_top": round(row.bbox[1]), "without_ifa_confirmed": amounts[0],
                                "with_ifa_confirmed": amounts[1], "officer_similarity": round(similar(officer, texts[1]), 3)})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--first", type=int, required=True)
    parser.add_argument("--last", type=int, required=True)
    parser.add_argument("--officer-threshold", type=float, default=0.95)
    args = parser.parse_args()
    with concurrent.futures.ProcessPoolExecutor() as pool:
        rows = [r for page in pool.map(page_rows, [(str(args.pdf), p) for p in range(args.first, args.last + 1)]) for r in page]
    to_check = [r for r in rows if not (r["without_ifa_confirmed"] and r["with_ifa_confirmed"] and r["officer_similarity"] >= args.officer_threshold)]
    print(json.dumps({"rows_checked": len(rows), "without_ifa_confirmed": sum(r["without_ifa_confirmed"] for r in rows),
                      "with_ifa_confirmed": sum(r["with_ifa_confirmed"] for r in rows),
                      "officer_confirmed": sum(r["officer_similarity"] >= args.officer_threshold for r in rows),
                      "rows_for_a_person_to_check": to_check}, indent=1))


if __name__ == "__main__":
    main()
