"""Do the PR's gates catch problems that matter to a reader of the rules?
Usage: gate_probes.py PATH_TO_PR_CHECKOUT   (in memory only; writes nothing)"""
import copy, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "tools"))
import validate_register as v
D, A, M = (v.load(n, root) for n in ("discovery", "assessment", "admitted"))
by = {d["id"]: d for d in D["documents"]}
OK = "publisher_reuse_policy_confirmed"

def admit(ids, edit=None):
    d, a, m = map(copy.deepcopy, (D, A, M)); r = {x["id"]: x for x in d["documents"]}
    for i in ids:
        s = [c for c in a["candidates"] if c["document_id"] == i and c["status"] == "staged"][0]
        r[i].update(status="admitted", rights_status=OK)
        m["documents"].append(dict(document_id=i, sha256=s["sha256"], publication_path=f"originals/x/{i}.pdf", quality_grade="A",
            reviewer="A Person", proposed_by="B Person", review_date="2026-12-25", rights_evidence_url="https://doe.gov.in/website-policies",
            gates={g: "pass" for g in v.GATES}))
    if edit: edit(r)
    try: v.validate(d, a, m); return "ACCEPTED"
    except v.RegisterError as e: return f"refused: {e}"

print("1 amended rulebook admitted without its amendments:", admit(["gfr-2017-consolidated-2026-01"]))
print("2 Goods Manual admitted without the 2026 amendments:", admit(["doe-goods-2024"]))
print("3 governing order admitted with no effective date:", admit(["dfpr-annexure1-2026-06"]), "| effective_date =", by["dfpr-annexure1-2026-06"].get("effective_date"))
print("4 effective date earlier than 1900:", admit(["doe-goods-2024"], lambda r: r["doe-goods-2024"].update(effective_date="1800-01-01")))
print("5 all relations deleted from an amended rulebook:", admit(["doe-goods-2024"], lambda r: r["doe-goods-2024"].pop("relations")))
print("6 document marked amended by itself through a two-step loop:", admit([], lambda r: (r["doe-goods-2024"].setdefault("relations", []).append({"type": "supersedes", "id": "doe-works-2025"}), r["doe-works-2025"].setdefault("relations", []).append({"type": "supersedes", "id": "doe-goods-2024"}))))
INV = {"amends": "amended_by", "amended_by": "amends", "supersedes": "superseded_by", "superseded_by": "supersedes", "consolidates": "consolidated_in", "consolidated_in": "consolidates"}
one = [(d["id"], r["type"], r["id"]) for d in by.values() for r in d.get("relations") or [] if r["type"] in INV and not any(q["id"] == d["id"] and q["type"] == INV[r["type"]] for q in by[r["id"]].get("relations") or [])]
g = [d for d in by.values() if d["classification"] == "governing"]
print("register: one-way links", len(one)); [print("   ", *x) for x in one]
print("register: governing", len(g), "| no effective date", sum(not d.get("effective_date") for d in g), "| no relation at all", sum(not d.get("relations") for d in g))
print("register: 'amended later' but no amending document linked:", [d["id"] for d in by.values() if d["currency_status"] == "listed_amended_later" and not any(r["type"] in ("amended_by", "superseded_by", "consolidated_in") for r in d.get("relations") or [])])
print("register: amended_by link but currency says no later amendment:", [d["id"] for d in by.values() if d["currency_status"] == "listed_no_later_amendment_found" and any(r["type"] in ("amended_by", "superseded_by") for r in d.get("relations") or [])])
print("register: currency claimed for documents never obtained:", [d["id"] for d in by.values() if d["status"] == "not_located" and d["currency_status"].startswith("listed_")])
