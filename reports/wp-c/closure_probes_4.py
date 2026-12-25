"""Third round of validator probes, for registers with conflicts, citations and checks.
Start from an admission that passes, change ONE thing, show the reason for each refusal.
usage: closure_probes_3.py PATH_TO_PR_CHECKOUT   (in memory only; names and approvals are invented)"""
import copy, datetime, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "tools"))
import validate_register as v
REG = {n: v.load(n, root) for n in v.REGISTERS}
TODAY = datetime.date(2026, 12, 25); P, B = "Priya Talbot", "B Person"

def case(i, edit=None, origin=None):
    g = copy.deepcopy(REG); r = {q["id"]: q for q in g["discovery"]["documents"]}; d = r[i]
    s = [q for q in g["assessment"]["candidates"] if q["document_id"] == i and q["status"] == "staged"][-1]
    if origin: s["page_origin"] = origin
    d.update(status="admitted", rights_status="conditional_reuse_confirmed"); d.pop("hold", None)
    later = sorted(q["id"] for q in d.get("relations", []) if q["type"] in getattr(v, "MUST_MARK", {"amended_by"}))
    if d["currency_status"] == "unverified": d["currency_status"] = "listed_amended_later" if later else "listed_no_later_amendment_found"
    e = dict(document_id=i, sha256=s["sha256"], pdf_pages=s["pdf_pages"], publication_path=f"originals/x/{i}.pdf", quality_grade="B", reviewer=P,
             proposed_by=B, review_date="2026-12-25", rights_evidence_url=d.get("rights_evidence_url"), gates={k: "pass" for k in v.GATES},
             verified_text={"sha256": "0" * 64, "verified_by": P}, effective_from=d.get("effective_date") or "2024-07-01",
             amendment_check=dict(checked_by=P, checked_on="2026-12-25", source=next(c["url"] for c in d["candidates"] if c["source_type"].startswith("issuer")) if any(c["source_type"].startswith("issuer") for c in d["candidates"]) else "https://cvc.gov.in/", amendments_found=later),
             affected_paragraphs={q: ["Rule 151"] for q in later},
             ended_provisions_marked=[q["reference"] for q in d.get("ended_provisions", [])],
             conflicts_acknowledged=[c["id"] for c in g["conflicts"]["conflicts"] if i in {q["document_id"] for q in c["positions"]}])
    g["admitted"]["documents"].append(e)
    g["reviewers"]["reviewers"] = [dict(name=n, role="reviewer", named_by="owner", named_on="2026-12-25") for n in (P, B)]
    g["rights_review"]["documents"] = [dict(document_id=i, sha256=s["sha256"], decision="approved", decided_by=P, decided_on="2026-12-25",
                                            acknowledgement="x", personal_details_decision="publish as issued")]
    # Baseline: a registered reviewer has checked this file, and orders it cites that are still missing are treated as found.
    g["citations"]["citations"] = [c for c in g["citations"]["citations"] if not (c["document_id"] == i and c["status"] in {"missing", "not_searched"})]
    g["checks"]["checks"] += [dict(document_id=i, sha256=s["sha256"], subject=x, checked_by=P, checked_on="2026-12-25", scope="invented") for x in v.CHECK_SUBJECTS]
    if edit: edit(e, d, g, r)
    try: v.validate(*g.values(), today=TODAY); return "ACCEPTED"
    except v.RegisterError as err: return "refused: " + str(err)[:170]

def conflict(status="open", by=None):
    return dict(id="p-1", question="q", refer_to="MoD", status=status, positions=[dict(document_id="dpm-2025-vol1", pdf_page=10, says="a"), dict(document_id="dpm-2025-vol2", pdf_page=10, says="b")],
                **({"resolved_by": by, "resolved_on": "2026-12-25", "resolution": "x"} if by else {}))
G, DPM, GFR = "doe-goods-2024", "dpm-2025-vol1", "gfr-2017-consolidated-2026-01"
U = lambda **k: lambda e, *_: e.update(k)
def drop(subject): return lambda e, d, g, r: g["checks"].update(checks=[c for c in g["checks"]["checks"] if (c["document_id"], c["subject"]) != (e["document_id"], subject)])
def rel(a, kind, b): return lambda e, d, g, r: r[a].setdefault("relations", []).append({"type": kind, "id": b})
T = [
 ("must be ACCEPTED", [("Goods Manual, all valid", G, None), ("DPM Vol I, all valid", DPM, None), ("GFR consolidation, amendments marked", GFR, None)]),
 ("must be refused", [
  ("reviewer is a tool", G, U(reviewer="Gemini")), ("reviewer not registered", G, U(reviewer="C Person")), ("no proposer", G, U(proposed_by=None)),
  ("self-review, other case", G, U(proposed_by="priya  TALBOT")), ("page count 999", G, U(pdf_pages=999)), ("review date 2001", G, U(review_date="2001-01-01")),
  ("review date 2099", G, U(review_date="2099-01-01")), ("unrelated rights URL", G, U(rights_evidence_url="https://example.com/")),
  ("rights unknown", G, lambda e, d, *_: d.update(rights_status="unknown")), ("on hold", G, lambda e, d, *_: d.update(hold="x")),
  ("no rights approval", G, lambda e, d, g, r: g["rights_review"]["documents"].clear()), ("a gate missing", G, lambda e, *_: e["gates"].pop("currency")),
  ("rights approved by proposer", G, lambda e, d, g, r: g["rights_review"]["documents"][0].update(decided_by=B)),
  ("amendments checked by proposer", G, lambda e, *_: e["amendment_check"].update(checked_by=B)),
  ("no amendment check", G, lambda e, *_: e.pop("amendment_check")),
  ("amendments neither admitted nor marked", GFR, U(affected_paragraphs={})),
  ("reviewer found fewer amendments", GFR, lambda e, *_: e["amendment_check"].update(amendments_found=[])),
  ("no start date", G, U(effective_from=None)), ("start 1800", G, U(effective_from="1800-01-01")), ("start 2031", G, U(effective_from="2031-01-01")),
  ("month 13", G, U(effective_from="2026-13-01")), ("start differs from register", DPM, U(effective_from="2025-10-01")),
  ("one-way link", G, rel(G, "supersedes", "doe-works-2025")),
  ("two documents supersede each other", G, lambda e, d, g, r: [rel(a, k, b)(e, d, g, r) for a, b in ((G, "doe-works-2025"), ("doe-works-2025", G)) for k in ("supersedes", "superseded_by")]),
  ("registered conflict left out", DPM, U(conflicts_acknowledged=[])),
  ("open conflict not acknowledged", DPM, lambda e, d, g, r: g["conflicts"]["conflicts"].append(conflict())),
  ("conflict resolved by a tool", DPM, lambda e, d, g, r: g["conflicts"]["conflicts"].append(conflict("resolved", "Gemini"))),
  ("missing cited order", DPM, lambda e, d, g, r: g["citations"]["citations"].append(dict(document_id=DPM, cited="x", pdf_pages=[1], status="missing", reason="r"))),
  ("future Annexure I admitted", "dfpr-annexure1-2026-06", None), ("restricted book", "cvc-vigilance-manual-2026", lambda e, d, *_: (d.update(rights_evidence_url="https://cvc.gov.in/"), e.update(rights_evidence_url="https://cvc.gov.in/"))),
  ("conflicts never checked", DPM, drop("conflicts")), ("cited orders never checked", GFR, drop("citations")),
  ("conflicts checked only by a tool", DPM, lambda e, d, g, r: [c.update(checked_by="automated") for c in g["checks"]["checks"][-2:-1]] and g["checks"]["checks"].pop(0)),
  ("conflicts checked only by the proposer", DPM, lambda e, d, g, r: g["checks"]["checks"][-2].update(checked_by=B)),
  ("check made on another file", DPM, lambda e, d, g, r: g["checks"]["checks"][-2].update(sha256="0" * 64)),
  ("conflict resolved by the proposer", DPM, lambda e, d, g, r: g["conflicts"]["conflicts"].append(conflict("resolved", B))),
  ("affected paragraphs filled with a blank", GFR, lambda e, *_: e.update(affected_paragraphs={k: [" "] for k in e["affected_paragraphs"]})),
  ("amendment check source is not the issuer", G, lambda e, *_: e["amendment_check"].update(source="https://example.com/")),
  ("ended provision not marked", "doe-scientific-2024-05", U(ended_provisions_marked=[]))]),
 ("questionable if ACCEPTED", [
  ("amendment link removed on both sides", GFR, lambda e, d, g, r: ([q.update(relations=[z for z in q["relations"] if {q["id"], z["id"]} != {GFR, "doe-gfr151-2026-05"}]) for q in (d, r["doe-gfr151-2026-05"])], e["amendment_check"]["amendments_found"].remove("doe-gfr151-2026-05"))),
  ("affected paragraph is a bare number", GFR, lambda e, *_: e.update(affected_paragraphs={k: ["1"] for k in e["affected_paragraphs"]}))])]
for title, cases in T:
    print(title.upper())
    for label, i, f in cases: print(f"  {label}: {case(i, f)}")
print("  scan verified by proposer:", case(G, lambda e, *_: e["verified_text"].update(verified_by=B), "scanned"))
