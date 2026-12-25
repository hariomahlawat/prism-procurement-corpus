"""Machine-only PDF triage. Never assigns final quality grade or admission.

Schema note: every field emitted by the first version is still emitted with the same meaning;
page_origin, duplicate_text_pages, producer metadata and has_eof_marker were added later.
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import unicodedata

PAGE_IMAGE_COVERAGE = 0.7  # share of page area images must cover to treat the page as a scan


def run(*args):
    result = subprocess.run(args, capture_output=True, timeout=300)
    if result.returncode != 0:
        raise ValueError(f"{args[0]} failed: {result.stderr.decode('utf-8', 'replace')[:400]}")
    return result.stdout.decode("utf-8", "replace")


def scanned_pages(path, page_count):
    """Pages mostly covered by images (a scan, with or without an OCR layer); scanners may store one page as strips."""
    sizes = {}
    for m in re.finditer(r"^Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+)", run("pdfinfo", "-l", str(page_count), str(path)), re.M):
        sizes[int(m[1])] = float(m[2]) * float(m[3]) / 72 ** 2
    covered = {}
    for line in run("pdfimages", "-list", str(path)).splitlines()[2:]:
        f = line.split()
        try:
            page, w, h, xppi, yppi = int(f[0]), int(f[3]), int(f[4]), float(f[12]), float(f[13])
        except (IndexError, ValueError):
            continue
        if xppi and yppi and f[2] == "image":
            covered[page] = covered.get(page, 0) + (w / xppi) * (h / yppi)
    return sorted(p for p, area in covered.items() if sizes.get(p) and area >= PAGE_IMAGE_COVERAGE * sizes[p])


def assess(path):
    path = pathlib.Path(path)
    content = path.read_bytes()
    if not content.startswith(b"%PDF-"):
        raise ValueError("Not a PDF signature")
    info = run("pdfinfo", str(path))
    count = re.search(r"^Pages:\s*(\d+)", info, re.M)
    if not count:
        raise ValueError("Page count unavailable")
    page_count = int(count.group(1))
    extracted = run("pdftotext", "-layout", "-enc", "UTF-8", str(path), "-")
    pages = extracted.split("\f")
    if pages and pages[-1] == "":
        pages.pop()
    counts = [sum(c.isalnum() for c in page) for page in pages]
    nontrivial = sum(c >= 80 for c in counts)
    replacement = extracted.count("\ufffd")
    glyph_pages = {}
    private_use = 0
    for i, page in enumerate(pages, 1):
        n = sum(unicodedata.category(c) == "Co" for c in page)
        private_use += n
        if n or "\ufffd" in page:
            glyph_pages[str(i)] = n + page.count("\ufffd")
    scans = scanned_pages(path, page_count)
    seen, duplicates = {}, []
    for i, page in enumerate(pages, 1):
        text = re.sub(r"\s+", " ", page).strip()
        if counts[i - 1] >= 200:
            if text in seen:
                duplicates.append([seen[text], i])
            seen.setdefault(text, i)
    has_eof = b"%%EOF" in content[-2048:]
    flags = []
    if len(pages) != page_count:
        flags.append("extracted_page_count_mismatch")
    if nontrivial < page_count * 0.8:
        flags.append("many_low_text_pages")
    if replacement or private_use:
        flags.append("replacement_or_private_use_glyphs")
    if re.search(r"^Encrypted:\s+yes", info, re.M):
        flags.append("encrypted")
    if scans:
        flags.append("scanned_pages_text_layer_is_ocr" if nontrivial else "scanned_pages_no_text")
    if duplicates:
        flags.append("duplicate_text_pages")
    if not has_eof:
        flags.append("missing_eof_marker")
    meta = {k.lower(): v.strip() for k, v in re.findall(r"^(Creator|Producer|CreationDate|ModDate):\s*(.+)$", info, re.M)}
    return {
        "sha256": hashlib.sha256(content).hexdigest(),
        "bytes": len(content), "pdf_pages": page_count, "extracted_pages": len(pages),
        "pages_with_80_or_more_alnum": nontrivial,
        "pages_below_80_alnum": [i + 1 for i, n in enumerate(counts) if n < 80],
        "text_characters": sum(len(p) for p in pages), "replacement_characters": replacement,
        "private_use_characters": private_use, "glyph_defect_pages": glyph_pages,
        "page_origin": "digital" if not scans else "scanned" if len(scans) == page_count else "mixed",
        "scanned_page_count": len(scans),
        "scanned_pages": scans if len(scans) < page_count else "all",
        "duplicate_text_pages": duplicates, "has_eof_marker": has_eof, "pdf_metadata": meta,
        "machine_flags": flags, "review_status": "machine_triage_only",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=pathlib.Path)
    args = parser.parse_args()
    print(json.dumps(assess(args.pdf), indent=2))


if __name__ == "__main__":
    main()
