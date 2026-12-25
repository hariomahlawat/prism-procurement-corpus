"""Build a release manifest pinned to a Git commit, and verify files against one.

build:  python tools/release_manifest.py build --commit <40-hex> --previous <old.json> [--destination <https URL named by the owner>] > release.json
verify: python tools/release_manifest.py verify release.json --dir <downloaded copy> [--expect-commit <40-hex>]

The manifest covers registry metadata and approved originals only. Reads committed bytes with
`git show`, so uncommitted edits can never enter a release.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from validate_register import REGISTERS, ROOT, RegisterError, need, validate

FILES = {**{f"registry/{n}.json": f"manifests/{n}.json" for n in REGISTERS}, "registry/review_notes.md": "registry/review_notes.md",
         **{f"registry/{n}": f"registry/{n}" for n in ("gaps.md", "conflicts.md", "readiness.md", "readiness.json", "preservation.json")}}
LEVELS = {False: "R1 link: details and source links only; no document file or text", True: "admitted originals, with details and source links"}
ALLOWED_EXTRA = {"release.json", "README.md", ".gitattributes"}  # the manifest, and the page and settings of the dataset site
COMMIT = re.compile(r"[0-9a-f]{40}")


def committed(commit, path, root=ROOT):
    done = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{path}"], capture_output=True)
    need(done.returncode == 0, f"{path} is not in commit {commit}")
    return done.stdout


def check_destination(destination):
    """The private master dataset keeps every staged file in its history, so it can never be the public release."""
    master = json.loads((ROOT / "registry" / "storage.json").read_text())["staging"]["repository"]
    need(destination is None or (destination.startswith("https://") and master.lower() not in destination.lower()),
         "a release needs its own https:// destination, never the private master dataset")


def build(commit, previous=None, root=ROOT, destination=None):
    need(COMMIT.fullmatch(commit or ""), "full 40-character commit ID required")
    blobs = {path: committed(commit, path, root) for path in FILES}
    registers = [json.loads(blobs[f"registry/{n}.json"]) for n in REGISTERS]
    validate(*registers)
    d, a, m = registers[:3]
    check_destination(destination)
    if previous:
        check_history(previous, a)
    return {"schema_version": 1, "source_commit": commit, "status": "proposed; the project owner must approve before upload",
            "destination": destination or "not chosen by the owner", "release_level": LEVELS[bool(m["documents"])],
            "files": [{"path": FILES[p], "source_path": p, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for p, b in blobs.items()],
            "originals": [{"path": x["publication_path"], "sha256": x["sha256"]} for x in m["documents"]],
            "counts": {"discoveries": len(d["documents"]), "assessments": len(a["candidates"]), "admissions": len(m["documents"])}}


def check_history(old_assessment, new_assessment):
    """Every earlier attempt must still be present, unchanged and in order."""
    old, new = old_assessment["candidates"], new_assessment["candidates"]
    need(new[:len(old)] == old, "earlier assessment rows were removed, changed or reordered")


def check_relations(old_discovery, new_discovery):
    """A link between documents may be removed only with a recorded reason."""
    new = {d["id"]: d for d in new_discovery["documents"]}
    for d in old_discovery["documents"]:
        need(d["id"] in new, f"{d['id']}: record removed from the register")
        now = new[d["id"]]
        kept = {(r["type"], r["id"]) for r in now.get("relations", [])}
        explained = {(r.get("type"), r.get("id")) for r in now.get("relation_corrections", []) if r.get("reason")}
        for r in d.get("relations", []):
            need((r["type"], r["id"]) in kept | explained, f"{d['id']}: link '{r['type']} {r['id']}' was removed without a relation_corrections entry")


def check_open_points(old, new, name):
    """A conflict, one of its sources, or a cited order may leave its register only with a reason in `removed`."""
    def points(register):
        if name == "conflicts":
            return {c["id"] for c in register[name]} | {f"{c['id']}: {p['document_id']}" for c in register[name] for p in c["positions"]}
        return {f"{c['document_id']}: {c['cited']}" for c in register[name]}
    explained = {r.get("item") for r in new.get("removed", []) if r.get("reason")}
    explained |= {p for p in points(old) if p.split(": ")[0] in explained}
    lost = sorted(points(old) - points(new) - explained)
    need(not lost, f"{name}: removed without a reason: {lost[:5]}")


def verify(manifest, folder, expect_commit=None):
    need(isinstance(manifest, dict) and manifest.get("schema_version") == 1, "unsupported release manifest")
    need(COMMIT.fullmatch(str(manifest.get("source_commit"))), "source_commit missing")
    need(expect_commit is None or manifest["source_commit"] == expect_commit, "stale release: source_commit is not the expected commit")
    entries = manifest.get("files", []) + manifest.get("originals", [])
    need(manifest.get("files") and len({e["path"] for e in entries}) == len(entries), "file list empty or repeated")
    base = Path(folder).resolve()
    for e in entries:
        target = (base / e["path"]).resolve()
        need(target.is_relative_to(base), f"{e['path']}: path leaves the release folder")
        need(target.is_file(), f"{e['path']}: missing")
        need(hashlib.sha256(target.read_bytes()).hexdigest() == e["sha256"], f"{e['path']}: sha256 mismatch")
    listed = {(base / e["path"]).resolve() for e in entries}
    for path in sorted(base.rglob("*")):
        inside = path.relative_to(base)
        if path.is_dir() and not path.is_symlink() or inside.parts[0] == ".git" or str(inside) in ALLOWED_EXTRA:
            continue
        need(path.resolve() in listed and not path.is_symlink(), f"{inside}: in the folder but not in the manifest")
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("--commit", required=True)
    b.add_argument("--destination", help="where the owner has decided to publish; the private master dataset is refused")
    b.add_argument("--previous", type=Path, help="previously released assessment.json")
    v = sub.add_parser("verify")
    v.add_argument("manifest", type=Path)
    v.add_argument("--dir", type=Path, required=True)
    v.add_argument("--expect-commit")
    args = parser.parse_args()
    try:
        if args.command == "build":
            print(json.dumps(build(args.commit, json.loads(args.previous.read_text()) if args.previous else None, destination=args.destination), indent=2))
        else:
            print(f"PASS: {verify(json.loads(args.manifest.read_text()), args.dir, args.expect_commit)} files match")
            print("NOT CHECKED: README.md, .gitattributes and the .git folder. The owner must read README.md before approving a release.")
    except RegisterError as e:
        sys.exit(f"FAIL: {e}")


if __name__ == "__main__":
    main()
