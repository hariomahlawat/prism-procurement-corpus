"""Independent check of what may be staged in the private Hugging Face dataset.
usage: hf_staging_check.py CHECKOUT            print the groups
       hf_staging_check.py CHECKOUT LISTING    also check a listing: one "sha256 path" per line for each remote PDF
Written by independent assurance; it does not use the project's own tools."""
import collections, json, pathlib, sys
R = pathlib.Path(sys.argv[1]) / "registry"
docs = {d["id"]: d for d in json.load(open(R / "discovery.json"))["documents"]}
held = {}
for a in json.load(open(R / "assessment.json"))["candidates"]:
    if a["status"] == "staged":
        held.setdefault(a["sha256"], (a["document_id"], a["bytes"]))
PERSONAL = {"cvc-ip-sop-2021-06": "prints home and personal e-mail addresses (p 1)"}

def group(d):
    if d["rights_status"].startswith("use_only"): return "KEEP OUT", "use only"
    if d["rights_status"].startswith("permission_required"): return "KEEP OUT", "publisher permission required"
    if d.get("restriction_marking"): return "KEEP OUT", "restriction marking"
    if d["id"] in PERSONAL: return "KEEP OUT", PERSONAL[d["id"]]
    if "Do not redistribute without permission" in (d.get("notes") or ""): return "KEEP OUT", "note says not without permission"
    if d["rights_status"].startswith("publisher_conditional"): return "ELIGIBLE", "publisher's reuse policy located"
    return "DECIDE FIRST", "no reuse policy recorded"

out = collections.defaultdict(list)
for sha, (i, size) in held.items(): out[group(docs[i])].append((i, sha, size))
for (g, why), rows in sorted(out.items()):
    print(f"{g}: {why}: {len(rows)} files, {sum(r[2] for r in rows)/1e6:.0f} MB")
    if g == "KEEP OUT": print("   " + ", ".join(sorted({r[0] for r in rows})))
print("on hold but eligible:", ", ".join(sorted({r[0] for k, v in out.items() if k[0] == "ELIGIBLE" for r in v if docs[r[0]].get("hold")})))
if len(sys.argv) > 2:
    ok = {r[1] for k, v in out.items() if k[0] == "ELIGIBLE" for r in v}; bad = 0; seen = collections.Counter()
    for line in open(sys.argv[2]):
        if not line.strip(): continue
        sha, path = line.split(None, 1); seen[sha] += 1
        if sha not in held: bad += 1; print("UNKNOWN FILE", path.strip())
        elif sha not in ok: bad += 1; print("NOT ELIGIBLE", held[sha][0], group(docs[held[sha][0]]), path.strip())
    print(f"remote {sum(seen.values())}, eligible files not yet there {len(ok - set(seen))}, problems {bad}")
    sys.exit(bool(bad))
