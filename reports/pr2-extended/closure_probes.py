"""Closure probes: start from an admission that passes, change ONE thing, and show the reason for each refusal.
Usage: closure_probes.py PATH_TO_PR_CHECKOUT   (in memory only; names and approvals are invented)"""
import copy, datetime, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "tools"))
import validate_register as v
import extract_power_schedules as x
import crosscheck_ocr as c
D, A, M = (v.load(n, root) for n in ("discovery", "assessment", "admitted"))
TODAY = datetime.date(2026, 12, 25)

def case(i="doe-goods-2024", edit=None, origin=None):
    d, a, m = map(copy.deepcopy, (D, A, M)); r = {q["id"]: q for q in d["documents"]}
    s = [q for q in a["candidates"] if q["document_id"] == i and q["status"] == "staged"][-1]
    if origin: s["page_origin"] = origin
    r[i].update(status="admitted", rights_status="conditional_reuse_confirmed"); r[i].pop("hold", None)
    if r[i]["currency_status"] == "unverified": r[i]["currency_status"] = "listed_no_later_amendment_found"
    e = dict(document_id=i, sha256=s["sha256"], pdf_pages=s["pdf_pages"], publication_path=f"originals/x/{i}.pdf", quality_grade="B",
             reviewer="Priya Talbot", proposed_by="B Person", review_date="2026-12-25", rights_evidence_url=r[i].get("rights_evidence_url"),
             gates={g: "pass" for g in v.GATES}, verified_text={"sha256": "0" * 64, "verified_by": "Priya Talbot"})
    m["documents"].append(e)
    p = {"schema_version": 1, "reviewers": [dict(name=n, role="reviewer", named_by="owner", named_on="2026-12-25") for n in ("Priya Talbot", "B Person")]}
    w = {"schema_version": 1, "documents": [dict(document_id=i, sha256=s["sha256"], decision="approved", decided_by="Priya Talbot", decided_on="2026-12-25",
                                                 acknowledgement="x", personal_details_decision="publish as issued")]}
    if edit: edit(e, r[i], p, w, r, s)
    try: v.validate(d, a, m, p, w, TODAY); return "ACCEPTED"
    except v.RegisterError as err: return "refused: " + str(err)[:150]
U = lambda **k: lambda e, *_: e.update(k)
print("A. VALIDATOR\nbaseline, everything valid (must be ACCEPTED):", case())
for label, f in [
    ("reviewer Gemini", U(reviewer="Gemini")), ("reviewer unregistered person", U(reviewer="C Person")), ("no proposer", U(proposed_by=None)),
    ("self-review, other case", U(proposed_by="priya  TALBOT")), ("page count 999", U(pdf_pages=999)), ("review date 2001", U(review_date="2001-01-01")),
    ("review date 2099", U(review_date="2099-01-01")), ("unrelated rights URL", U(rights_evidence_url="https://example.com/")),
    ("rights unknown", lambda e, d, *_: d.update(rights_status="unknown")), ("on hold", lambda e, d, *_: d.update(hold="x")),
    ("no per-file rights approval", lambda e, d, p, w, *_: w["documents"].clear()), ("a gate missing", lambda e, *_: e["gates"].pop("currency")),
    ("tool registered as a person", lambda e, d, p, *_: p["reviewers"][0].update(name="Gemini Reviewer"))]:
    print(f"  {label}: {case(edit=f)}")
print("  A+ for a scan:", case(edit=U(quality_grade="A+"), origin="scanned"))
print("  scan with no verified text:", case(edit=lambda e, *_: e.pop("verified_text"), origin="scanned"))
print(" Still open if ACCEPTED:")
for label, f in [
    ("amended rulebook, its amendments not admitted", None), ("no effective date", lambda e, d, *_: d.update(effective_date=None)),
    ("effective date in 1800", lambda e, d, *_: d.update(effective_date="1800-01-01")), ("effective date in 2031, still governing", lambda e, d, *_: d.update(effective_date="2031-01-01")),
    ("month 13", lambda e, d, *_: d.update(effective_date="2026-13")), ("relations deleted", lambda e, d, *_: d.pop("relations", None)),
    ("two documents supersede each other", lambda e, d, p, w, r, s: (d.setdefault("relations", []).append({"type": "supersedes", "id": "doe-works-2025"}), r["doe-works-2025"].setdefault("relations", []).append({"type": "supersedes", "id": "doe-goods-2024"}))),
    ("rights approved by the proposer", lambda e, d, p, w, *_: w["documents"][0].update(decided_by="B Person"))]:
    print(f"  {label}: {case(edit=f)}")
print("  scan text verified by the proposer:", case(edit=lambda e, *_: e["verified_text"].update(verified_by="B Person"), origin="scanned"))

print("\nB. EXTRACTOR (invented pages; first page SCHEDULE - 9 in lakhs, second as shown)")
T1 = [[["9.1", "Item", None, None], ["", "Officer A", "50", "100"]]]; T2 = [[["", "Officer B", "10", "20"]]]
for head in ["SCHEDULE \u2013 9 (\u20b9 in Lakhs)", "SCHEDULE \u2013 9 (\u20b9 in Crores)", "SCHEDULE \u2013 9 (Contd.) (Rs in Crores)", "SCHEDULE \u2013 9 (\u20b9 Crores)", "SCHEDULE \u2013 9 (Rs. Crore)", "SCHEDULE \u2013 9 \u20b9 in Crores", "All figures in crores", "SCHEDULE \u2013 9 (in Rs crores)", "SCHEDULE \u2013 9 (in cr)"]:
    st = {"schedule": None, "sub": None, "title": None, "unit": None}
    x.parse_page(T1, "SCHEDULE \u2013 9\n(\u20b9 in Lakhs)", 1, st); rows, _ = x.parse_page(T2, head, 2, st)
    r = rows[0]; ok = "crore" in str(r["units"]["without_ifa"]) or r["anomalies"] or "Lakhs" in head
    print(f"  {'ok  ' if ok else 'MISS'} second page {head!r}: {r['units']['without_ifa']} {r['anomalies']}")

print("\nC. CROSS-CHECK ({} means no difference reported)")
for a, b in [("not exceeding sixty lakh", "exceeding sixty lakh"), ("goods other than spares", "goods and spares"), ("prohibited", "permitted"), ("Rule 147", "Rule 140"), ("Brigadier 50 Colonel 25", "Colonel 50 Brigadier 25"), ("mandatory", "optional"), ("Rs 5.0 crore", "Rs 50 crore")]:
    (n1, w1), (n2, w2) = c.tokens(a), c.tokens(b); d = {**c.difference(n1, n2), **{"w" + k: q for k, q in c.difference(w1, w2).items()}}
    print(f"  {a!r} -> {b!r}: {d}")
