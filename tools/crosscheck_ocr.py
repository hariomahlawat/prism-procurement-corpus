"""Compare a PDF's text layer with an independent Tesseract reading of the rendered pages.

Reports, per page, where the two readings differ in the ORDER of their numbers and of their meaning-bearing
words (negations, exceptions, and/or, modal verbs, amounts in words). Order matters: two officers' limits
swapped, or a "not" moved to another clause, leave every count unchanged. A difference is a pointer to a page
a person must look at, not a finding about which reading is right. Agreement is not proof: names (so two
officers changing places between unchanged amounts), ordinary words and table layout are not compared (tools/check_rows_ocr.py checks table rows).
"""
import argparse
import concurrent.futures
import difflib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

CRITICAL = set("""not no nil non never neither nor cannot can either or and except excluding including unless without within only
 above below upto up exceed exceeding exceeds less more least most minimum maximum before after until lakh lakhs crore crores thousand
 thousands hundred full shall may must should will if provided one two three four five six seven eight nine ten eleven twelve
 thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety half quarter
 per percent annum permitted prohibited allowed barred mandatory optional compulsory required exempt exempted applicable inapplicable
""".split())
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?%?")
NOT = re.compile(r"\b(ca|wo|sha|do|does|is|are|should|must|would|could)n't\b")


def tokens(text):
    """Return the ordered numbers and the ordered meaning-bearing words of a text."""
    text = NOT.sub(lambda m: {"ca": "can", "wo": "will", "sha": "shall"}.get(m[1], m[1]) + " not", text.lower().replace("\u2019", "'"))
    numbers = [t.replace(",", "") for t in NUMBER.findall(text)]
    return numbers, [w for w in re.findall(r"[a-z]+", text) if w in CRITICAL]


def difference(layer, ocr):
    """Order-aware edits between two token lists: {position in layer: [layer tokens, OCR tokens]}; {} when identical."""
    layer, ocr = list(layer), list(ocr)
    return {str(a): [layer[a:b], ocr[c:d]] for op, a, b, c, d in
            difflib.SequenceMatcher(None, layer, ocr, autojunk=False).get_opcodes() if op != "equal"}


def agreement(layer, ocr):
    """Tokens of the text layer that the OCR reading confirms in the same order."""
    return sum(m.size for m in difflib.SequenceMatcher(None, layer, ocr, autojunk=False).get_matching_blocks())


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
    return {"page": page, "text_layer": bool(layer.strip()), "layer_numbers": len(ln), "numbers_confirmed_in_order": agreement(ln, on),
            "layer_words": len(lw), "words_confirmed_in_order": agreement(lw, ow),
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
