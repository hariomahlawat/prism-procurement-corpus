"""Keep acquired files in the owner's private staging dataset, and check what is there.

plan:    python tools/stage_private.py plan                     which files may be stored, and why the others may not
upload:  python tools/stage_private.py upload --files FOLDER [--limit N]
verify:  python tools/stage_private.py verify [--read-back N | --read-back all]

`plan` needs no network. `upload` and `verify` need `pip install huggingface_hub` and a login held outside
this repository. Both stop unless the dataset is private. Nothing here admits, releases or publishes a file.
"""
import argparse
import collections
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlparse

from validate_register import ROOT, RegisterError, load, need

BLOCKED_RIGHTS = ("use_only", "permission_required")
PAGE = """---
pretty_name: PRISM Procurement Corpus (private master)
viewer: false
---
# PRISM Procurement Corpus: private master

**Private. Do not make this dataset public.** Its history keeps every file ever stored, and most reuse rights are not settled file by file.

- `staging/originals/`: {files} unaltered PDFs from official websites whose own policies allow copying
- `staging/manifest.json`: source, edition, date fetched, SHA-256, rights and holds for each file
- `staging/registry/`: the registers at GitHub commit `{commit}`
- `manifests/`: the first snapshot, kept unchanged

Nothing here is admitted, released or verified by a person. No single licence applies: each publisher's terms do. This is not a government publication or legal or financial advice.
"""
EVIDENCE = ("*.json", "*.md", "evidence/*.json")


def plan(discovery, assessment, preservation, storage):
    """Return (entries that may be stored, {reason: [entries kept out]}). Anything not clearly allowed is kept out."""
    documents = {d["id"]: d for d in discovery["documents"]}
    hosts = {}
    for p in storage["publishers"]:
        need(p["storage"] in {"allowed", "permission_needed", "unclear"}, f"{p['name']}: unknown storage value")
        need(p.get("policy_url", "").startswith("https://") and p.get("checked_on") and p.get("terms"), f"{p['name']}: policy evidence missing")
        for host in p["hosts"]:
            need(host not in hosts, f"{host}: listed twice")
            hosts[host] = p
    excluded = {}
    for x in storage["exclusions"]:
        need(x["document_id"] in documents and x.get("reason"), f"{x['document_id']}: unknown exclusion or no reason")
        excluded[x["document_id"]] = x["reason"]
    fetched = {}
    for row in assessment["candidates"]:
        if row["status"] == "staged":
            fetched.setdefault((row["document_id"], row["sha256"]), row)
    allowed, kept_out = [], collections.defaultdict(list)
    for e in preservation["entries"]:
        d, row = documents.get(e["document_id"]), fetched.get((e["document_id"], e["sha256"]))
        need(d and row, f"{e['file']}: no register or download record")
        host = urlparse(row["final_url"]).hostname
        publisher = hosts.get(host)
        if d["rights_status"].startswith(BLOCKED_RIGHTS) or e["rights_status"].startswith(BLOCKED_RIGHTS):
            reason = "use only, or the publisher's permission is needed"
        elif d["id"] in excluded:
            reason = excluded[d["id"]]
        elif publisher is None:
            reason = "no policy that allows copying was found for this website"
        elif publisher["storage"] != "allowed":
            reason = f"{publisher['name']}: " + ("its policy asks for permission first" if publisher["storage"] == "permission_needed" else "its policy is unclear")
        elif d["issuer"] not in publisher["issuers"]:
            reason = "issued by someone other than the website's owner, so its policy may not cover it"
        else:
            allowed.append({"path": f"{storage['staging']['folder']}/originals/{e['file']}", "document_id": d["id"], "sha256": e["sha256"], "bytes": e["bytes"], "pages": e["pages"],
                            "title": d["title"], "issuer": d["issuer"], "version": d["version"], "issue_date": d["issue_date"], "classification": d["classification"],
                            "currency_status": d["currency_status"], "hold": d.get("hold"), "source_url": row["final_url"], "retrieved_at_utc": row["retrieved_at_utc"],
                            "rights_status": d["rights_status"], "storage_basis": {"policy_url": publisher["policy_url"], "checked_on": publisher["checked_on"], "terms": publisher["terms"]}})
            continue
        kept_out[reason].append(e)
    return allowed, dict(kept_out)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def compare(entries, remote):
    """Names of entries that the remote listing lacks or holds with another size or hash. remote: {path: (sha256, bytes)}."""
    return [e["path"] for e in entries if remote.get(e["path"]) != (e["sha256"], e["bytes"])]


def private_info(api, staging):
    """Stop unless the dataset is private right now."""
    info = api.repo_info(staging["repository"], repo_type=staging["type"])
    need(staging.get("must_be_private") is True and info.private is True, "STOP: the staging dataset is not private")
    return info


def listing(api, staging, revision):
    """{path: (sha256, bytes)}. The site gives no SHA-256 for small files, so those PDFs are downloaded and hashed."""
    name, kind, found = staging["repository"], staging["type"], {}
    with tempfile.TemporaryDirectory() as d:
        for i in api.list_repo_tree(name, repo_type=kind, recursive=True, revision=revision):
            if not hasattr(i, "size"):
                continue
            if i.lfs:
                found[i.path] = (i.lfs.sha256, i.lfs.size)
            elif i.path.endswith(".pdf"):
                f = api.hf_hub_download(name, i.path, repo_type=kind, revision=revision, local_dir=d)
                found[i.path] = (digest(f), Path(f).stat().st_size)
            else:
                found[i.path] = (None, i.size)
    return found


def upload(entries, storage, folder, limit):
    from huggingface_hub import CommitOperationAdd, HfApi
    api, staging = HfApi(), storage["staging"]
    repo = {"repo_id": staging["repository"], "repo_type": staging["type"]}
    local = {digest(f): f for f in sorted(Path(folder).rglob("*.pdf"))}
    absent = [e["path"] for e in entries if e["sha256"] not in local]
    need(not absent, f"not in {folder}: {absent[:5]}")
    wrong = set(compare(entries, listing(api, staging, private_info(api, staging).sha)))
    todo = [e for e in entries if e["path"] in wrong][:limit]
    batch, size = [], 0
    for n, e in enumerate(todo, 1):
        batch.append(e)
        size += e["bytes"]
        if size > 60_000_000 or len(batch) == 25 or n == len(todo):
            private_info(api, staging)
            done = api.create_commit(operations=[CommitOperationAdd(x["path"], str(local[x["sha256"]])) for x in batch],
                                     commit_message=f"Stage {len(batch)} acquired files privately", **repo)
            bad = compare(batch, listing(api, staging, done.oid))
            need(not bad, f"uploaded files do not match: {bad[:5]}")
            print(f"batch of {len(batch)} files, {size} bytes: hashes match at {done.oid}", flush=True)
            batch, size = [], 0
    remote = listing(api, staging, private_info(api, staging).sha)
    missing = compare(entries, remote)
    if missing:
        print(f"{len(missing)} files still to upload")
        return
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "registry"], capture_output=True, text=True, check=True).stdout
    need(not dirty, "commit the registers before writing the staging manifest")
    prefix = staging["folder"] + "/"
    operations = [CommitOperationAdd(prefix + str(f.relative_to(ROOT)), f.read_bytes()) for g in EVIDENCE for f in sorted((ROOT / "registry").glob(g))]
    manifest = {"schema_version": 1, "status": "private staging; not admitted, not released", "github_commit": head, "originals_revision": private_info(api, staging).sha,
                "written_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "files": len(entries), "total_bytes": sum(e["bytes"] for e in entries), "entries": entries}
    operations.append(CommitOperationAdd(prefix + "manifest.json", (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode()))
    operations.append(CommitOperationAdd("README.md", PAGE.format(files=len(entries), commit=head).encode()))
    done = api.create_commit(operations=operations, commit_message=f"Record {len(entries)} staged files and the registers at {head[:12]}", **repo)
    print(f"manifest and registers written at {done.oid}")


def verify(entries, storage, read_back):
    from huggingface_hub import HfApi
    api, staging = HfApi(), storage["staging"]
    info = private_info(api, staging)
    remote = listing(api, staging, info.sha)
    bad = compare(entries, remote)
    need(not bad, f"missing or different: {bad[:5]}")
    prefix = staging["folder"] + "/originals/"
    extra = sorted({p for p in remote if p.startswith(prefix) or p.endswith(".pdf")} - {e["path"] for e in entries})
    need(not extra, f"files that should not be there: {extra[:5]}")
    sample = entries if read_back == "all" else sorted(entries, key=lambda e: e["sha256"])[:int(read_back)]
    with tempfile.TemporaryDirectory() as d:
        for e in sample:
            f = Path(api.hf_hub_download(staging["repository"], e["path"], repo_type=staging["type"], revision=info.sha, local_dir=d))
            need(digest(f) == e["sha256"], f"{e['path']}: downloaded bytes differ")
            f.unlink()
    print(f"PASS: private; {len(entries)} files, {sum(e['bytes'] for e in entries)} bytes, hashes match at {info.sha}; {len(sample)} read back and compared")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("plan")
    up = sub.add_parser("upload")
    up.add_argument("--files", required=True)
    up.add_argument("--limit", type=int)
    sub.add_parser("verify").add_argument("--read-back", default="5")
    args = parser.parse_args()
    storage = load("storage")
    entries, kept_out = plan(load("discovery"), load("assessment"), load("preservation"), storage)
    if args.action == "upload":
        upload(entries, storage, args.files, args.limit)
    elif args.action == "verify":
        verify(entries, storage, args.read_back)
    else:
        print(f"may be stored: {len(entries)} files, {len({e['document_id'] for e in entries})} documents, {sum(e['bytes'] for e in entries)} bytes")
        for reason, rows in sorted(kept_out.items(), key=lambda x: -len(x[1])):
            print(f"kept out, {len(rows)}: {reason}")


if __name__ == "__main__":
    try:
        main()
    except RegisterError as e:
        sys.exit(f"FAIL: {e}")
