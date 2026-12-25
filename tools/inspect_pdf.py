"""Machine-only PDF triage. Never assigns final quality grade or admission."""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import unicodedata


def run(*args):
    result = subprocess.run(args, capture_output=True, timeout=120)
    if result.returncode != 0:
        raise ValueError(f"{args[0]} failed: {result.stderr.decode('utf-8', 'replace')[:400]}")
    return result.stdout.decode("utf-8", "replace")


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
    chars = sum(len(p) for p in pages)
    replacement = extracted.count("\ufffd")
    private_use = sum(unicodedata.category(c) == "Co" for c in extracted)
    flags = []
    if len(pages) != page_count:
        flags.append("extracted_page_count_mismatch")
    if nontrivial < page_count * 0.8:
        flags.append("many_low_text_pages")
    if replacement or private_use:
        flags.append("replacement_or_private_use_glyphs")
    if re.search(r"^Encrypted:\s+yes", info, re.M):
        flags.append("encrypted")
    return {
        "sha256": hashlib.sha256(content).hexdigest(),
        "bytes": len(content), "pdf_pages": page_count, "extracted_pages": len(pages),
        "pages_with_80_or_more_alnum": nontrivial,
        "pages_below_80_alnum": [i + 1 for i, n in enumerate(counts) if n < 80],
        "text_characters": chars, "replacement_characters": replacement, "private_use_characters": private_use,
        "machine_flags": flags, "review_status": "machine_triage_only",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=pathlib.Path)
    args = parser.parse_args()
    print(json.dumps(assess(args.pdf), indent=2))


if __name__ == "__main__":
    main()
