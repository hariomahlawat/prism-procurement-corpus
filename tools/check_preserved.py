"""Check a private folder of preserved files against registry/preservation.json. Reads only; sends nothing.

python3 tools/check_preserved.py FOLDER    FOLDER holds the bundles (.zip) or the PDFs unpacked from them
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from validate_register import ROOT


def found(folder):
    """Yield (name, sha256) for every PDF in the folder, including inside zip files."""
    for path in sorted(Path(folder).rglob("*")):
        if path.suffix.lower() == ".pdf" and path.is_file():
            yield str(path), hashlib.sha256(path.read_bytes()).hexdigest()
        elif path.suffix.lower() == ".zip" and path.is_file():
            with zipfile.ZipFile(path) as z:
                for name in z.namelist():
                    if name.lower().endswith(".pdf"):
                        yield f"{path}!{name}", hashlib.sha256(z.read(name)).hexdigest()


def compare(manifest, files):
    wanted = {e["sha256"]: e for e in manifest["entries"]}
    held = {sha: name for name, sha in files}
    return [e["file"] for sha, e in wanted.items() if sha not in held], [name for sha, name in held.items() if sha not in wanted]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    manifest = json.loads((ROOT / "registry/preservation.json").read_text())
    missing, unknown = compare(manifest, found(parser.parse_args().folder))
    print(f"{len(manifest['entries']) - len(missing)} of {len(manifest['entries'])} files present with the recorded SHA-256")
    for name in missing:
        print(f"missing or altered: {name}")
    for name in unknown:
        print(f"not in the list: {name}")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
