"""Fail if a change rewrites the assessment history or tracks a file that must stay out of Git.

Compares the working tree with a base commit: every assessment row present there must still be present,
unchanged and in the same order, and no document, link, recorded conflict or cited order may vanish without a reason. Also fails on tracked PDFs, page images, OCR sidecars or staging files.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from release_manifest import check_history, check_open_points, check_relations
from validate_register import RegisterError

ROOT = Path(__file__).resolve().parents[1]
ASSESSMENT, DISCOVERY = "registry/assessment.json", "registry/discovery.json"
PRIVATE = re.compile(r"(^|/)(staging|tmp)/|\.(pdf|png|jpe?g|tiff?|zip|docx?|xlsx?)$|\.ocr\.(txt|json)$|(^|/)\.env", re.I)


def git(*args, root=ROOT):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout


def private_files(names):
    return [n for n in names if PRIVATE.search(n)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="commit to compare with")
    base = parser.parse_args().base
    problems = [f"must not be tracked: {n}" for n in private_files(git("ls-files", "-z").split("\0"))]
    if set(base) <= {"0"}:
        print("first push of a branch: no base to compare with")
    else:
        old, new = json.loads(git("show", f"{base}:{ASSESSMENT}")), json.loads((ROOT / ASSESSMENT).read_text())
        try:
            check_history(old, new)
            check_relations(json.loads(git("show", f"{base}:{DISCOVERY}")), json.loads((ROOT / DISCOVERY).read_text()))
            for name in ("conflicts", "citations"):
                path = f"registry/{name}.json"
                if git("ls-tree", "--name-only", base, path):  # the oldest commits had no such register
                    check_open_points(json.loads(git("show", f"{base}:{path}")), json.loads((ROOT / path).read_text()), name)
            print(f"assessment history kept: {len(old['candidates'])} earlier rows, {len(new['candidates']) - len(old['candidates'])} added")
        except RegisterError as error:
            problems.append(str(error))
    if problems:
        sys.exit("FAIL\n" + "\n".join(problems))
    print("PASS")


if __name__ == "__main__":
    main()
