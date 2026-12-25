"""Adverse probes used in the independent review of PR #2.

Usage: python3 reports/pr2-review/probes.py PATH_TO_CHECKOUT_OF_THE_PR
Needs pdfplumber (imported by the PR's extractor). Reads only; writes nothing.
All schedule inputs are invented. No Ministry of Defence text is included.
"""
import collections
import copy
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "tools"))
import crosscheck_ocr as cross  # noqa: E402
import extract_power_schedules as extractor  # noqa: E402
import validate_register as validator  # noqa: E402

DISCOVERY, ASSESSMENT = (json.loads((root / "registry" / f"{n}.json").read_text()) for n in ("discovery", "assessment"))
PART_A = re.findall(r"^- ID: `([^`]+)`", (root / "registry/dossier.md").read_text().split("\n## B.")[0], re.M)


def entry(doc_id, **changes):
    sha = [c["sha256"] for c in ASSESSMENT["candidates"] if c["document_id"] == doc_id and c["status"] == "staged"][-1]
    made = {"document_id": doc_id, "sha256": sha, "publication_path": f"originals/finance/{doc_id}.pdf",
            "quality_grade": "C", "reviewer": "A. Human", "proposed_by": "x", "review_date": "2026-12-26",
            "rights_evidence_url": "https://doe.gov.in/website-policies",
            "gates": dict.fromkeys(validator.GATES, "pass"), **changes}
    return {k: v for k, v in made.items() if v is not None}


def attempt(doc_id, rights=None, **changes):
    """Try to admit one document in memory; return ACCEPTED or the validator's refusal."""
    discovery = copy.deepcopy(DISCOVERY)
    record = next(d for d in discovery["documents"] if d["id"] == doc_id)
    record["status"] = "admitted"
    if rights:
        record["rights_status"] = rights
    try:
        validator.validate(discovery, ASSESSMENT, {"schema_version": 1, "documents": [entry(doc_id, **changes)]})
        return "ACCEPTED"
    except validator.RegisterError as error:
        return f"rejected: {error}"


print(f"1. PART A GATES ({len(PART_A)} documents, in-memory admission with every gate marked pass)")
for label, rights in (("as registered", None), ("after rights are confirmed", "conditional_reuse_confirmed")):
    results = [attempt(i, rights) for i in PART_A]
    print(f"   {label}:", dict(collections.Counter(r.split(": ")[-1] for r in results)))

print("\n2. VALIDATOR: entries that should be refused, then one that should be accepted")
ALB, OK = "doe-alb-2026-11", "conditional_reuse_confirmed"
for name in ("Gemini", "Copilot", "AI assistant"):
    print(f"   reviewer {name!r}:", attempt(ALB, OK, reviewer=name))
print("   no proposed_by:", attempt(ALB, OK, proposed_by=None))
print("   self-review, different case:", attempt(ALB, OK, reviewer="A Reviewer", proposed_by="a reviewer"))
print("   wrong page count (999):", attempt(ALB, OK, pdf_pages=999))
print("   grade A+ for a scan:", attempt(ALB, OK, quality_grade="A+"))
print("   review date 2001 / 2099:", attempt(ALB, OK, review_date="2001"), "/", attempt(ALB, OK, review_date="2099-01-01"))
print("   unrelated rights URL:", attempt(ALB, OK, rights_evidence_url="https://example.com/x"))
for rights in ("unknown", "denied_by_publisher"):
    print(f"   rights_status {rights!r}:", attempt(ALB, rights))
print("   SHOULD BE ACCEPTED, human 'Priya Talbot':", attempt(ALB, OK, reviewer="Priya Talbot"))

print("\n3. CROSS-CHECK: altered meaning; {} means no difference was reported")
for name, left, right in (
    ("rows swapped", "Officer A 10 50\nOfficer B 2 5", "Officer A 2 5\nOfficer B 10 50"),
    ("amount in words", "Rupees Sixty Lakhs", "Rupees Thirty Lakhs"),
    ("cannot -> can", "suppliers cannot bid", "suppliers can bid"),
    ("neither/nor -> either/or", "neither debarred nor suspended", "either debarred or suspended"),
    ("'not' moved", "shall not pay A; shall pay B", "shall pay A; shall not pay B"),
    ("or -> and", "A or B", "A and B"),
):
    (n1, w1), (n2, w2) = cross.tokens(left), cross.tokens(right)
    print(f"   {name}: numbers {cross.difference(n1, n2)}, words {cross.difference(w1, w2)}")

print("\n4. EXTRACTOR: (schedule, sub-schedule, value, unit, anomalies) per row; invented tables")
A = [["9.1", "Repairs", None, None], ["", "Officer A", "10", "50"]]
B = [["", "Officer B", "2", "10"]]
C = B + [["10.1", "Hire", None, None], ["", "Officer A", "1", "5"]]


def pages(name, *items):
    state, rows = {"schedule": None, "sub": None, "title": None, "unit": None}, []
    for number, (text, table) in enumerate(items, 1):
        rows += extractor.parse_page([table], text, number, state)[0]
    print(f"   {name}:")
    for r in rows:
        print("      ", (r["schedule"], r["sub_schedule"], r["with_ifa"], r["units"]["with_ifa"], r["anomalies"]))


H = "SCHEDULE \u2013 9 (in Lakhs)"
pages("fix under review: heading repeated, same unit", (H, A), (H, B))
pages("heading repeated, unit now CRORE", (H, A), ("SCHEDULE \u2013 9 (Contd.) (Rs in Crores)", B))
pages("first page headed crore", ("SCHEDULE \u2013 9 (Rs in Crores)", A))
pages("next schedule starts halfway down a page", (H, A), ("end of schedule 9\nSCHEDULE \u2013 10 (in Lakhs)", C))
pages("cross-reference in capitals in body text", (H, A), ("Read with SCHEDULE \u2013 12", B))
pages("heading 9A after 9", (H, A), ("SCHEDULE \u2013 9A", B))
pages("title-case heading", ("Schedule \u2013 9 (in Lakhs)", A))
pages("lower-case 'in lakhs'", ("SCHEDULE \u2013 9 (in lakhs)", A))
