"""Failure-path tests for the acquisition tools. No network; PDFs and images are generated on the fly."""
import copy
import datetime
import hashlib
import http.client
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_history
import check_preserved
import crosscheck_ocr
import extract_power_schedules as schedules
import inspect_pdf
import readiness
import release_manifest
import stage_private
import stage_candidates
import summarise
import validate_register
from validate_register import RegisterError, validate


def pdf_bytes(content=b"BT /F1 12 Tf 50 700 Td (Hello) Tj ET", extra=b"", resources=b"/Font << /F1 5 0 R >>"):
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] /Contents 4 0 R /Resources << " + resources + b" >> >>",
               b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"] + ([extra] if extra else [])
    out, offsets = b"%PDF-1.4\n", []
    for n, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % n + body + b"\nendobj\n"
    start = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, start)


def document(**changes):
    return {"id": "doc-a", "title": "T", "issuer": "I", "category": "c", "classification": "governing", "issue_date": "2026-01-02",
            "effective_date": "2026-01-05", "effective_basis": "stated_in_document", "effective_evidence": "PDF p 1", "currency_status": "latest_located", "status": "staged", "rights_status": "conditional_reuse_confirmed",
            "rights_evidence_url": "https://example.gov.in/policy",
            "candidates": [{"url": "https://example.gov.in/a.pdf", "source_type": "issuer"}],
            "applicability": "army_direct", "priority": 1, **changes}


TODAY = datetime.date(2026, 3, 1)


def registers(origin="digital", **admission):
    """A complete, acceptable admission: discovery, assessment, admitted, reviewers, rights review."""
    sha = "a" * 64
    d = {"schema_version": 2, "documents": [document(status="admitted")]}
    a = {"schema_version": 1, "candidates": [{"document_id": "doc-a", "candidate_url": "https://example.gov.in/a.pdf", "status": "staged",
         "source_type": "issuer", "retrieved_at_utc": "2026-01-20T10:00:00+00:00", "page_origin": origin, "bytes": 10,
         "review_status": "machine_triage_only", "sha256": sha, "pdf_pages": 3, "final_url": "https://example.gov.in/a.pdf"}]}
    m = {"schema_version": 1, "documents": [{"document_id": "doc-a", "sha256": sha, "publication_path": "originals/finance/doc-a.pdf",
         "quality_grade": "A", "pdf_pages": 3, "reviewer": "Priya Talbot", "proposed_by": "someone-else", "review_date": "2026-02-01",
         "rights_evidence_url": "https://example.gov.in/policy", "gates": dict.fromkeys(validate_register.GATES, "pass"),
         "effective_from": "2026-01-05", "amendment_check": {"checked_by": "Priya Talbot", "checked_on": "2026-02-01", "source": "https://example.gov.in/list",
         "amendments_found": []}, **admission}]}
    people = {"schema_version": 1, "reviewers": [{"name": "Priya Talbot", "role": "reviewer", "named_by": "Project Owner", "named_on": "2026-01-01"}]}
    rights = {"schema_version": 1, "documents": [{"document_id": "doc-a", "sha256": sha, "decision": "approved", "decided_by": "Priya Talbot",
              "decided_on": "2026-02-01", "acknowledgement": "Source: Example", "personal_details_decision": "publish as issued"}]}
    return d, a, m, people, rights, {"schema_version": 1, "files": {"doc-a": sha}, "conflicts": []}, {"schema_version": 1, "citations": []}, {"schema_version": 1, "questions": []}, \
        {"schema_version": 1, "checks": [{"document_id": "doc-a", "sha256": sha, "subject": s, "checked_by": "Priya Talbot", "checked_on": "2026-02-01",
                                          "scope": "read in full"} for s in validate_register.CHECK_SUBJECTS]}


def linked(d, kind="amended_by", **changes):
    """Add a second document that changes the first, with the link recorded at both ends."""
    first = d["documents"][0]
    first.setdefault("relations", []).append({"type": kind, "id": "doc-b"})
    d["documents"].append(document(id="doc-b", issue_date="2026-01-10", effective_date="2026-01-10",
                                   relations=[{"type": validate_register.INVERSE[kind], "id": "doc-a"}], **{"status": "discovered", **changes}))


class RegisterRules(unittest.TestCase):
    """Every defect is checked for the reason it is refused, so one rule cannot hide the absence of another."""

    def refused(self, reason, change, **kind):
        parts = registers(**kind)
        change(*parts)
        with self.assertRaisesRegex(RegisterError, reason):
            validate(*parts, today=TODAY)

    def test_complete_admission_is_accepted(self):
        validate(*registers(), today=TODAY)  # "Talbot" contains "bot": a person's name must not be taken for a tool

    def test_verified_scan_is_accepted_at_grade_b(self):
        validate(*registers("scanned", quality_grade="B", verified_text={"sha256": "c" * 64, "verified_by": "priya  talbot"}), today=TODAY)

    def test_each_defect_is_rejected(self):
        doc = lambda d: d["documents"][0]
        put = lambda **k: lambda d, a, m, p, r, *x: m["documents"][0].update(k)
        drop = lambda key: lambda d, a, m, p, r, *x: m["documents"][0].pop(key)
        record = lambda **k: lambda d, a, m, p, r, *x: doc(d).update(k)
        second = lambda p: p["reviewers"].append({**p["reviewers"][0], "name": "Asha Verma"})
        source = lambda url, kind="issuer": lambda d, a, m, p, r, *x: doc(d)["candidates"].append({"url": url, "source_type": kind})
        cases = {
            "malformed manifest": ("must be a list", lambda d, a, m, p, r, *x: d.update(documents={})),
            "unknown schema": ("schema_version", lambda d, a, m, p, r, *x: d.update(schema_version=9)),
            "http source": ("HTTPS", source("http://example.gov.in/b.pdf")),
            "credentials in URL": ("HTTPS", source("https://u:p@example.gov.in/b.pdf")),
            "unknown source type": ("source_type", source("https://example.gov.in/b.pdf", "sharing_site")),
            "impossible date": ("impossible date", record(issue_date="2026-02-30")),
            "unknown relation target": ("bad relation", record(relations=[{"type": "amends", "id": "nope"}])),
            "superseded but governing": ("classified as governing", record(currency_status="superseded")),
            "expired but governing": ("classified as governing", record(currency_status="expired")),
            "validity ended": ("validity ended", record(valid_until="2026-02-28")),
            "missing applicability": ("applicability", lambda d, a, m, p, r, *x: doc(d).pop("applicability")),
            "empty hold": ("hold needs a reason", record(hold=" ")),
            "on hold": ("on hold", record(hold="date unclear")),
            "assessed URL not registered": ("not registered", lambda d, a, m, p, r, *x: a["candidates"][0].update(candidate_url="https://example.gov.in/z.pdf")),
            "bad hash": ("valid sha256", lambda d, a, m, p, r, *x: a["candidates"][0].update(sha256="xyz")),
            "same hash, other page count": ("different page", lambda d, a, m, p, r, *x: a["candidates"].append({**a["candidates"][0], "pdf_pages": 4})),
            "failure without reason": ("without reason", lambda d, a, m, p, r, *x: a["candidates"].append({**a["candidates"][0], "status": "failed"})),
            "self-graded assessment": ("machine triage only", lambda d, a, m, p, r, *x: a["candidates"][0].update(review_status="approved")),
            "admitted hash never staged": ("byte-level", put(sha256="b" * 64)),
            "wrong page count": ("page count", put(pdf_pages=999)),
            "page count missing": ("page count", drop("pdf_pages")),
            "gate not passed": ("gates", lambda d, a, m, p, r, *x: m["documents"][0]["gates"].update(currency="fail")),
            "gate missing": ("gates", lambda d, a, m, p, r, *x: m["documents"][0]["gates"].pop("public_rights")),
            "no reviewer": ("reviewer missing", put(reviewer=" ")),
            "no proposer": ("proposed_by missing", drop("proposed_by")),
            "proposer reviews own work": ("is the proposer", put(proposed_by="Priya Talbot")),
            "proposer approves the rights": ("proposer approved the rights", lambda d, a, m, p, r, *x: (second(p), r["documents"][0].update(decided_by="Asha Verma"), m["documents"][0].update(proposed_by="Asha Verma"))),
            "proposer checks the amendments": ("proposer checked the amendments", lambda d, a, m, p, r, *x: (second(p), m["documents"][0]["amendment_check"].update(checked_by="Asha Verma"), m["documents"][0].update(proposed_by="Asha Verma"))),
            "same person, other case": ("is the proposer", put(proposed_by="priya  TALBOT")),
            "Claude": ("not in registry", put(reviewer="Claude")),
            "Gemini": ("not in registry", put(reviewer="Gemini")),
            "Copilot": ("not in registry", put(reviewer="Copilot")),
            "AI assistant": ("not in registry", put(reviewer="AI assistant")),
            "tool registered as a person": ("looks like a tool", lambda d, a, m, p, r, *x: p["reviewers"][0].update(name="Gemini Pro")),
            "no reviewer register": ("not a registered reviewer", lambda d, a, m, p, r, *x: p["reviewers"].clear()),
            "year only": ("full date", put(review_date="2001")),
            "review before retrieval": ("before retrieval", put(review_date="2026-01-19")),
            "review in the future": ("in the future", put(review_date="2099-01-01")),
            "unrelated rights page": ("rights evidence is not", put(rights_evidence_url="https://example.com/x")),
            "use only, no redistribution": ("rights unresolved", record(rights_status="use_only_no_redistribution_per_project_owner")),
            "permission needed": ("rights unresolved", record(rights_status="permission_required_from_publisher_source_link_only")),
            "rights unknown": ("unknown rights_status", record(rights_status="unknown")),
            "rights denied": ("unknown rights_status", record(rights_status="denied_by_publisher")),
            "rights review pending": ("per-file rights review", lambda d, a, m, p, r, *x: r["documents"][0].update(decision="pending")),
            "rights review of other bytes": ("per-file rights review", lambda d, a, m, p, r, *x: r["documents"][0].update(sha256="d" * 64)),
            "rights approved by a tool": ("not a registered reviewer", lambda d, a, m, p, r, *x: r["documents"][0].update(decided_by="Claude")),
            "no decision on personal details": ("personal-details", lambda d, a, m, p, r, *x: r["documents"][0].pop("personal_details_decision")),
            "currency unverified": ("currency unverified", record(currency_status="unverified")),
            "restriction marking": ("carries the marking", record(restriction_marking="For the use in DAD")),
            "no statement about the start date": ("effective_basis", lambda d, a, m, p, r, *x: doc(d).pop("effective_basis")),
            "start date without evidence": ("effective_evidence", lambda d, a, m, p, r, *x: doc(d).pop("effective_evidence")),
            "start date in 1800": ("not plausible", record(effective_date="1800-01-01")),
            "future rule shown as current": ("disagree", record(effective_date="2027-04-01")),
            "future rule admitted": ("not yet in force", record(effective_date="2027-04-01", currency_status="not_yet_in_force")),
            "admission without a start date": ("effective_from", drop("effective_from")),
            "admission with another start date": ("differs from the register", put(effective_from="2026-01-06")),
            "amendments never checked": ("amendment chain", drop("amendment_check")),
            "amendments checked by a tool": ("amendment chain", lambda d, a, m, p, r, *x: m["documents"][0]["amendment_check"].update(checked_by="Claude")),
            "path traversal": ("publication_path", put(publication_path="originals/../doc-a.pdf")),
            "repeated admission": ("repeated document", lambda d, a, m, p, r, *x: m["documents"].append(copy.deepcopy(m["documents"][0]))),
            "register admits, manifest does not": ("disagree", lambda d, a, m, p, r, *x: m["documents"].clear()),
            "manifest admits, register does not": ("does not say admitted", record(status="staged")),
        }
        for name, (reason, change) in cases.items():
            with self.subTest(name):
                self.refused(reason, change)

    def test_links_must_agree_from_both_ends_and_not_loop(self):
        docs = lambda d: d["documents"]
        def one_way(d, *x):
            linked(d)
            docs(d)[1].pop("relations")
        def loop(d, *x):
            linked(d, "supersedes")
            for i, j in ((0, 1), (1, 0)):
                docs(d)[i]["relations"] = [{"type": k, "id": docs(d)[j]["id"]} for k in ("supersedes", "superseded_by")]
                docs(d)[i].update(classification="historical", issue_date="2026-01-02")
        def older_amends_newer(d, *x):
            linked(d)
            docs(d)[1]["issue_date"] = "2025-12-31"
        def denied(d, *x):
            linked(d)
            docs(d)[0]["currency_status"] = "listed_no_later_amendment_found"
        for reason, change in (("no matching", one_way), ("loop", loop), ("amends the later document", older_amends_newer), ("no later amendment", denied),
                               ("no amendment is linked", lambda d, *x: docs(d)[0].update(currency_status="listed_amended_later")),
                               ("never obtained", lambda d, *x: docs(d).append(document(id="doc-c", status="not_located", candidates=[], currency_status="listed_no_later_amendment_found")))):
            with self.subTest(reason):
                self.refused(reason, change)

    def test_amended_rule_cannot_be_admitted_alone(self):
        def admitted_with(**k):
            parts = registers()
            linked(parts[0])
            parts[2]["documents"][0]["amendment_check"]["amendments_found"] = ["doc-b"]
            parts[2]["documents"][0].update(k)
            return parts
        with self.assertRaisesRegex(RegisterError, "neither admitted with it nor marked"):
            validate(*admitted_with(), today=TODAY)
        validate(*admitted_with(affected_paragraphs={"doc-b": ["para 4"]}), today=TODAY)
        for bad in ("para 4", [" "], ["x"], [None]):
            with self.assertRaisesRegex(RegisterError, "real paragraph references"):
                validate(*admitted_with(affected_paragraphs={"doc-b": bad}), today=TODAY)
        self.refused("differ from the register", lambda d, *x: linked(d))
        # deleting the links from the register does not help: the reviewer's own list then disagrees
        self.refused("differ from the register", lambda d, a, m, *x: m["documents"][0]["amendment_check"].update(amendments_found=["doc-b"]))

    def test_conflicts_and_missing_orders_block_until_dealt_with(self):
        conflict = {"id": "c-1", "question": "Which order applies?", "refer_to": "Ministry", "status": "open",
                    "positions": [{"document_id": "doc-a", "pdf_page": 3, "says": "the 2020 order"}]}
        add = lambda **k: lambda d, a, m, p, r, c, x, *y: c["conflicts"].append({**conflict, **k})
        cite = lambda **k: lambda d, a, m, p, r, c, x, *y: x["citations"].append({"document_id": "doc-a", "cited": "OM 1", "pdf_pages": [2], "status": "missing", "reason": "not found", **k})
        self.refused("open conflicts not acknowledged", add())
        self.refused("only a registered reviewer can resolve", add(status="resolved", resolved_by="Claude", resolution="x", resolved_on="2026-02-01"))
        self.refused("while_waiting", lambda d, a, m, p, r, c, *x: c.update(while_waiting={"document_id": "doc-a", "says": "go on"}))
        self.refused("still 'discovered'", lambda d, *x: d["documents"][0].update(status="discovered"))
        self.refused("registered document, a page", add(positions=[{"document_id": "doc-a", "says": "x"}]))
        self.refused("read them again", lambda d, a, m, p, r, c, *x: (add()(d, a, m, p, r, c, *x), c.update(files={"doc-a": "b" * 64})))
        self.refused("neither registered nor explained", cite())
        self.refused("unknown registered_id", cite(status="registered", registered_id="nope"))
        self.refused("reason required", cite(status="obsolete", reason=""))
        gap = {"accepted_by": "Priya Talbot", "accepted_on": "2026-02-01", "acceptance_reason": "never published", "reader_warning": "cites an order nobody here has seen"}
        self.refused("neither registered nor explained", cite(status="not_searched"))
        self.refused("looked for and not found", cite(status="not_searched", **gap))
        self.refused("registered reviewer, a reason", cite(**{**gap, "accepted_by": "Claude"}))
        self.refused("registered reviewer, a reason", cite(**{**gap, "reader_warning": ""}))
        parts = registers()
        cite(**gap)(*parts)
        validate(*parts, today=TODAY)
        parts = registers(conflicts_acknowledged=["c-1"])
        add()(*parts)
        cite(status="obsolete", reason="replaced in 2024")(*parts)
        validate(*parts, today=TODAY)

    def test_a_clarifying_order_must_be_marked_like_an_amendment(self):
        self.refused("differ from the register", lambda d, *x: linked(d, kind="clarified_by"))

    def test_unchecked_is_not_the_same_as_no_conflict(self):
        for subject in validate_register.CHECK_SUBJECTS:
            def without(*parts):
                parts[-1]["checks"] = [c for c in parts[-1]["checks"] if c["subject"] != subject]
            def by_tool(*parts):
                next(c for c in parts[-1]["checks"] if c["subject"] == subject)["checked_by"] = "automated"
            self.refused(f"{subject} not checked for this file", without)
            self.refused(f"{subject} not checked for this file", by_tool)
        self.refused("not a file held", lambda *parts: parts[-1]["checks"][0].update(sha256="b" * 64))
        self.refused("must be a registered reviewer", lambda *parts: parts[-1]["checks"][0].update(checked_by="Claude"))
        self.refused("say what was read", lambda *parts: parts[-1]["checks"][0].update(scope=""))

    def test_proposer_cannot_check_or_resolve_conflicts(self):
        def second(*parts):
            parts[2]["documents"][0]["proposed_by"] = "Asha Verma"
            parts[3]["reviewers"].append({"name": "Asha Verma", "role": "reviewer", "named_by": "Project Owner", "named_on": "2026-01-01"})
        self.refused("conflicts not checked", lambda *parts: (second(*parts), parts[-1]["checks"][0].update(checked_by="asha verma")))
        settled = {"id": "c-1", "question": "Which?", "refer_to": "Ministry", "status": "resolved", "resolution": "x", "resolved_on": "2026-02-01",
                   "positions": [{"document_id": "doc-a", "pdf_page": 3, "says": "x"}]}
        self.refused("proposer resolved a conflict or accepted", lambda *parts: (second(*parts), parts[5]["conflicts"].append({**settled, "resolved_by": "Asha Verma"})))
        parts = registers()
        second(*parts)
        parts[5]["conflicts"].append({**settled, "resolved_by": "Priya Talbot"})
        validate(*parts, today=TODAY)

    def test_amendment_check_must_use_an_official_page(self):
        source = lambda url: lambda d, a, m, *x: m["documents"][0]["amendment_check"].update(source=url)
        self.refused("issuer's site", source("https://example.com/"))
        self.refused("issuer's site", source("https://example.gov.in.evil.com/"))
        parts = registers()
        parts[0]["documents"][0]["listing_evidence_url"] = "https://www.list.gov.in/orders"
        source("https://list.gov.in/orders")(*parts)
        validate(*parts, today=TODAY)

    def test_ended_provision_must_be_marked(self):
        ended = lambda date: lambda d, *x: d["documents"][0].update(ended_provisions=[{"reference": "Para 4.2", "ended": date, "pdf_page": 2, "says": "x"}])
        self.refused("Para 4.2 ended on", ended("2026-01-31"))
        self.refused("has not ended yet", ended("2026-06-30"))
        parts = registers(ended_provisions_marked=["Para 4.2"])
        ended("2026-01-31")(*parts)
        validate(*parts, today=TODAY)

    def test_scans_and_mirrors_cannot_take_digital_grades(self):
        nothing = lambda *parts: None
        for grade in ("A+", "A"):
            self.refused("not available for a scanned", nothing, origin="scanned", quality_grade=grade)
        self.refused("needs text verified", nothing, origin="scanned", quality_grade="C")
        self.refused("needs text verified", nothing, origin="mixed", quality_grade="B",
                     verified_text={"sha256": "c" * 64, "verified_by": "Claude"})
        self.refused("proposer verified the text", nothing, origin="scanned", quality_grade="B", proposed_by="Asha Verma",
                     verified_text={"sha256": "c" * 64, "verified_by": "asha verma"})
        self.refused("issuer-hosted", lambda d, a, *rest: a["candidates"][0].update(source_type="government_mirror"), quality_grade="A+")
        self.refused("never assessed", lambda d, a, *rest: a["candidates"][0].pop("page_origin"))

    def test_nothing_can_be_admitted_without_the_new_registers(self):
        for n in range(3, 9):
            with self.subTest(registers_given=n), self.assertRaises(RegisterError):
                validate(*registers()[:n], today=TODAY)

    def test_checks_survive_python_optimised_mode(self):
        code = ("import sys;sys.path[:0]=['tools','tests'];from test_tools import registers;from validate_register import *\n"
                "r=registers();r[2]['documents'][0]['gates']={}\n"
                "try: validate(*r)\nexcept RegisterError as e: sys.exit(0 if 'gates' in str(e) else 2)\nsys.exit(1)")
        self.assertEqual(subprocess.run([sys.executable, "-O", "-c", code], cwd=ROOT).returncode, 0)

    def test_unreadable_or_duplicate_key_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "registry").mkdir()
            for text in ("{", '{"schema_version": 1, "schema_version": 2}'):
                (Path(d) / "registry/discovery.json").write_text(text)
                with self.assertRaises(RegisterError):
                    validate_register.load("discovery", d)


class PdfInspection(unittest.TestCase):
    def assess(self, data):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.pdf"
            p.write_bytes(data)
            return inspect_pdf.assess(p)

    def test_digital_page(self):
        r = self.assess(pdf_bytes())
        self.assertEqual((r["pdf_pages"], r["page_origin"], r["has_eof_marker"]), (1, "digital", True))

    def test_scan_stored_as_strips_is_still_a_scan(self):
        image = b"<< /Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 /Length 1 >>\nstream\n0\nendstream"
        strips = b" ".join(b"q 600 0 0 200 0 %d cm /I Do Q" % y for y in (0, 200, 400, 600))
        r = self.assess(pdf_bytes(strips, image, b"/XObject << /I 6 0 R >>"))
        self.assertEqual(r["page_origin"], "scanned")
        self.assertIn("scanned_pages_no_text", r["machine_flags"])

    def test_truncated_file_is_rejected_or_flagged(self):
        try:
            flags = self.assess(pdf_bytes()[:-60])["machine_flags"]
        except ValueError:
            return
        self.assertIn("missing_eof_marker", flags)


class Response(io.BytesIO):
    status = 200

    def __init__(self, data, url="https://example.gov.in/a.pdf", length=None):
        super().__init__(data)
        self.url = url
        self.headers = http.client.HTTPMessage()
        self.headers["Content-Length"] = str(len(data) if length is None else length)


class Staging(unittest.TestCase):
    candidate = {"url": "https://example.gov.in/a.pdf", "source_type": "issuer"}

    def stage(self, *outcomes, candidate=None):
        with tempfile.TemporaryDirectory() as d, mock.patch("urllib.request.urlopen", side_effect=outcomes) as opened:
            r = stage_candidates.stage({"id": "doc-a"}, candidate or self.candidate, Path(d), 1, sleep=lambda s: None)
            return r, sorted(p.name for p in Path(d).iterdir()), opened.call_count

    def error(self, code):
        return urllib.error.HTTPError(self.candidate["url"], code, "x", None, None)

    def test_retries_then_succeeds(self):
        r, files, calls = self.stage(self.error(503), ConnectionResetError("reset"), Response(pdf_bytes()))
        self.assertEqual((r["status"], files, calls), ("staged", ["doc-a-1.pdf"], 3))
        self.assertEqual(r["sha256"], hashlib.sha256(pdf_bytes()).hexdigest())

    def test_permanent_failures_leave_no_file_and_no_hash(self):
        cases = {"403 is not retried": ([self.error(403)], 1),
                 "html": ([Response(b"<html>Not found</html>")], 1),
                 "short transfer": ([Response(pdf_bytes(), length=10 ** 6) for _ in range(3)], 3),
                 "redirect to http": ([Response(pdf_bytes(), url="http://example.gov.in/a.pdf")], 1),
                 "bad certificate": ([urllib.error.URLError("CERTIFICATE_VERIFY_FAILED")], 1),
                 "over size limit": ([Response(b"", length=stage_candidates.LIMIT + 1)], 1)}
        for name, (outcomes, calls) in cases.items():
            with self.subTest(name):
                r, files, made = self.stage(*outcomes)
                self.assertEqual((r["status"], files, made), ("failed", [], calls))
                self.assertNotIn("sha256", r)

    def test_non_https_is_never_requested(self):
        r, _, calls = self.stage(candidate={"url": "http://example.gov.in/a.pdf", "source_type": "issuer"})
        self.assertEqual((r["status"], calls), ("failed", 0))

    def test_report_is_append_only(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"
            stage_candidates.append_report(p, [{"n": 1}])
            stage_candidates.append_report(p, [{"n": 2}])
            self.assertEqual(json.loads(p.read_text())["candidates"], [{"n": 1}, {"n": 2}])


class OcrComparison(unittest.TestCase):
    def differs(self, left, right):
        a, b = crosscheck_ocr.tokens(left), crosscheck_ocr.tokens(right)
        return [bool(crosscheck_ocr.difference(x, y)) for x, y in zip(a, b)]  # numbers, words

    def test_lost_negation_and_changed_percentage_are_reported(self):
        (an, aw), (bn, bw) = map(crosscheck_ocr.tokens, ("not more than 50% of Rs 5,00,000", "more than 30% of Rs 500000"))
        self.assertEqual(crosscheck_ocr.difference(an, bn), {"0": [["50%"], ["30%"]]})
        self.assertEqual(crosscheck_ocr.difference(aw, bw), {"0": [["not"], []]})

    def test_changes_that_leave_every_count_the_same(self):
        self.assertEqual(self.differs("Officer A 10 50\nOfficer B 2 5", "Officer A 2 5\nOfficer B 10 50"), [True, False])
        self.assertEqual(self.differs("shall not pay A; shall pay B", "shall pay A; shall not pay B"), [False, True])

    def test_changes_of_meaning_without_digits(self):
        for left, right in (("Rupees Sixty Lakhs", "Rupees Thirty Lakhs"), ("suppliers cannot bid", "suppliers can bid"), ("A or B", "A and B"),
                            ("neither debarred nor suspended", "either debarred or suspended"), ("may be paid", "must be paid"),
                            ("splitting is prohibited", "splitting is permitted"), ("GeM is mandatory", "GeM is optional")):
            with self.subTest(left):
                self.assertEqual(self.differs(left, right), [False, True])

    def test_same_meaning_is_not_reported(self):
        self.assertEqual(self.differs("Suppliers can\u2019t bid above Rs 5,00,000", "suppliers can not bid\nabove Rs 500000"), [False, False])

    def test_page_list(self):
        self.assertEqual(crosscheck_ocr.parse_pages("1-3,7"), [1, 2, 3, 7])


class PowerSchedules(unittest.TestCase):
    def parse(self, table, text="SCHEDULE \u2013 9 (in Lakhs)", state=None):
        state = state or {"schedule": None, "sub": None, "title": None, "unit": None}
        return schedules.parse_page([table], text, 20, state)[0], state

    def test_continuation_page_keeps_schedule_and_sub_schedule(self):
        _, state = self.parse([["9.1", "Repairs", None, None], ["", "GOC-in-C", "10", "50"]])
        rows, _ = self.parse([["", "Bde Cdr", "2", "10"]], text="", state=state)
        self.assertEqual((rows[0]["schedule"], rows[0]["sub_schedule"], rows[0]["units"]["with_ifa"]), (9, "9.1", "INR_lakh"))

    def test_repeated_heading_keeps_sub_schedule_and_new_schedule_resets_it(self):
        _, state = self.parse([["9.1", "Repairs", None, None], ["", "GOC-in-C", "10", "50"]])
        rows, _ = self.parse([["", "Bde Cdr", "2", "10"]], text="SCHEDULE \u2013 9 (Contd.)", state=state)
        self.assertEqual((rows[0]["sub_schedule"], rows[0]["units"]["with_ifa"]), ("9.1", "INR_lakh"))
        rows, _ = self.parse([["", "Bde Cdr", "2", "10"]], text="SCHEDULE \u2013 10", state=state)
        self.assertEqual((rows[0]["schedule"], rows[0]["sub_schedule"], rows[0]["units"]["with_ifa"]), (10, None, "undeclared"))
        self.assertIn("no_schedule_or_sub_schedule", rows[0]["anomalies"])
        self.assertIn("with_ifa_undeclared", rows[0]["anomalies"])

    FIRST = [["9.1", "Repairs", None, None], ["", "Officer A", "10", "50"]]
    MORE = [["", "Officer B", "2", "10"]]

    def test_changed_unit_is_used_and_flagged_never_silently_kept(self):
        _, state = self.parse(self.FIRST)
        for text in ("SCHEDULE \u2013 9 (Contd.) (Rs in Crores)", "(\u20b9 in crore)"):
            rows, _ = self.parse(self.MORE, text=text, state=dict(state))
            self.assertEqual(rows[0]["units"]["with_ifa"], "INR_crore")
            self.assertIn("unit_changed_within_schedule", rows[0]["anomalies"])

    def test_two_units_on_one_page_are_ambiguous(self):
        rows, _ = self.parse(self.FIRST, text="SCHEDULE \u2013 9 (in Lakhs)\nPart B (in Crores)")
        self.assertEqual(rows[0]["units"]["with_ifa"], "ambiguous")
        self.assertIn("several_units_on_page", rows[0]["anomalies"])

    def test_heading_styles(self):
        self.assertEqual(schedules.page_headings("SCHEDULE \u2013 9 (in Lakhs)\nAll figures in crores")[2], "ambiguous")
        self.assertEqual(schedules.page_headings("SCHEDULE \u2013 9 (in Lakhs)\nThe work must be completed in 5 years")[2], "INR_lakh")
        for text, schedule, unit in (("Schedule \u2013 9 (in lakhs)", 9, "INR_lakh"), ("ASP - 2026 SCHEDULE -9\n(\u20b9in Lakhs)", 9, "INR_lakh"),
                                     ("SCHEDULE \u2013 9 (Rs in Crores)", 9, "INR_crore")):
            rows, _ = self.parse(self.FIRST, text=text)
            self.assertEqual((rows[0]["schedule"], rows[0]["units"]["with_ifa"], rows[0]["anomalies"]), (schedule, unit, []))

    def test_schedule_with_a_letter_is_a_different_schedule(self):
        _, state = self.parse(self.FIRST)
        rows, _ = self.parse(self.MORE, text="SCHEDULE \u2013 9A", state=state)
        self.assertEqual((rows[0]["schedule"], rows[0]["sub_schedule"], rows[0]["units"]["with_ifa"]), ("9A", None, "undeclared"))
        rows, _ = self.parse([["9A.1", "Hire", None, None], ["", "Officer C", "1", "5"]], text="SCHEDULE \u2013 9A (in Lakhs)")
        self.assertEqual((rows[0]["sub_schedule"], rows[0]["anomalies"]), ("9A.1", []))

    def test_schedule_starting_part_way_down_a_page(self):
        _, state = self.parse(self.FIRST)
        rows, _ = self.parse(self.MORE + [["10.1", "Hire", None, None], ["", "Officer A", "1", "5"]],
                             text="end of schedule 9\nSCHEDULE \u2013 10 (in Lakhs)", state=state)
        self.assertEqual([(r["schedule"], r["sub_schedule"]) for r in rows], [(9, "9.1"), (10, "10.1")])
        self.assertTrue(all("schedule_starts_part_way_down_page" in r["anomalies"] for r in rows))

    def test_cross_reference_does_not_change_the_schedule(self):
        _, state = self.parse(self.FIRST)
        rows, _ = self.parse(self.MORE, text="Read with SCHEDULE \u2013 12", state=state)
        self.assertEqual((rows[0]["schedule"], rows[0]["sub_schedule"]), (9, "9.1"))
        self.assertIn("schedule_mentioned_but_not_as_heading", rows[0]["anomalies"])

    def test_missed_heading_is_caught_by_the_sub_schedule_number(self):
        _, state = self.parse(self.FIRST)
        rows, _ = self.parse([["10.1", "Hire", None, None], ["", "Officer A", "1", "5"]], text="", state=state)
        self.assertIn("sub_schedule_outside_schedule", rows[0]["anomalies"])

    def test_subject_is_never_reported_as_the_officer(self):
        table = [["Special Fin Powers of Officer A", None, None, None], ["9.1", "Major Head 1, stores", "-", "75"]]
        rows, _ = self.parse(table)
        self.assertEqual((rows[0]["authority"], rows[0]["sub_schedule_title"]), ("Officer A", "Major Head 1, stores"))
        self.assertIn("authority_from_group_heading", rows[0]["anomalies"])
        rows, _ = self.parse(table[1:])
        self.assertIsNone(rows[0]["authority"])
        self.assertIn("authority_not_printed_in_row", rows[0]["anomalies"])

    def test_rows_under_a_shared_heading_keep_it(self):
        rows, _ = self.parse([["9.1", "Losses", None, None], ["", "Heads of units headed by-", "", ""], ["", "Brig", "1", "2"]])
        self.assertEqual(rows[1]["authority_context"], "Heads of units headed by-")

    def test_notes_with_powers_reach_the_summary_without_their_text(self):
        state = {"schedule": None, "sub": None, "title": None, "unit": None}
        rows, notes = schedules.parse_page([self.FIRST + [["Annual ceiling \u20b9 800 crore applies", None, None, None]]], "SCHEDULE \u2013 9 (in Lakhs)", 20, state)
        more = schedules.parse_page([], "Powers without a table: Rs 5 crore", 21, state)[1]
        made = schedules.summary({"source_sha256": "x", "pdf_pages": [20, 21], "pages_without_ruled_table": [21], "rows": rows, "table_notes": notes + more})
        self.assertEqual([(n["pdf_page"], n["kind"], n["amounts_mentioned"] > 0) for n in made["notes_that_condition_the_rows"]],
                         [(20, "table_note", True), (21, "page_without_ruled_table", True)])
        self.assertNotIn("ceiling", json.dumps(made))

    def test_unchecked_schedules_are_refused(self):
        army = next(iter(schedules.CHECKED))
        schedules.refuse_unchecked(army, 20, 63)
        for job in ((army, 110, 110), (army, 60, 64), ("f" * 64, 20, 63)):
            with self.subTest(job), self.assertRaisesRegex(SystemExit, "REFUSED"):
                schedules.refuse_unchecked(*job)

    def test_years_and_percentages_are_not_read_as_lakh(self):
        rows, _ = self.parse([["", "VCOAS", "5 years", "10%"]])
        self.assertEqual(rows[0]["units"], {"without_ifa": "years", "with_ifa": "percent"})

    def test_merged_columns_are_flagged_and_not_assigned(self):
        rows, _ = self.parse([["", "DG", "Full Powers", None]])
        self.assertEqual((rows[0]["without_ifa"], rows[0]["with_ifa"], rows[0]["merged_value"]), (None, None, "Full Powers"))
        self.assertIn("ifa_columns_merged_in_source", rows[0]["anomalies"])

    def test_odd_value_is_unparsed_not_guessed(self):
        rows, _ = self.parse([["", "DG", "(35/15)/1.5", "20"]])
        self.assertEqual(rows[0]["units"]["without_ifa"], "unparsed")


class Questions(unittest.TestCase):
    def check(self, files=None, **change):
        parts = registers()
        linked(parts[0], kind="companion")
        side = lambda i, page=1: {"document_id": i, "pdf_page": page, "says": "x"}
        parts[5]["conflicts"].append({"id": "rate", "question": "Which?", "refer_to": "MoD", "status": "open", "positions": [side("doc-a"), side("doc-b")]})
        q = {"id": "q1", "question": "?", "draft_answer": "a", "must": ["b"], "sources": [side("doc-a", 2)], "status": "draft", **change}
        validate_register.validate_questions({"schema_version": 1, "files": {"doc-a": "a" * 64} if files is None else files, "questions": [q]}, {d["id"]: d for d in parts[0]["documents"]},
                                             parts[1]["candidates"], parts[5], validate_register.validate_reviewers(parts[3]))

    def test_draft_with_a_real_page_is_accepted(self):
        self.check()
        self.check(sources=[{"document_id": "doc-a", "pdf_page": 1}, {"document_id": "doc-b", "pdf_page": 1}], conflicts=["rate"])

    def test_page_numbers_belong_to_the_file_now_relied_on(self):
        for files in ({}, {"doc-a": "b" * 64}):
            with self.subTest(files), self.assertRaisesRegex(RegisterError, "read them again"):
                self.check(files=files)

    def test_only_a_refusal_question_may_leave_out_its_sources(self):
        self.check(sources=[], no_source_reason="tests that the system refuses")
        for change in ({"sources": []}, {"no_source_reason": "both given"}):
            with self.subTest(change), self.assertRaisesRegex(RegisterError, "no_source_reason"):
                self.check(**change)

    def test_unrelated_conflict_on_the_same_page_needs_a_reason(self):
        one = [{"document_id": "doc-a", "pdf_page": 1}]
        self.check(sources=one, unrelated_conflicts={"rate": "the answer uses para 2 only"})
        with self.assertRaisesRegex(RegisterError, "open conflict 'rate' without naming it"):
            self.check(sources=one, unrelated_conflicts={"rate": ""})

    def test_defects_are_refused(self):
        for reason, change in (("page 4 is not in", {"sources": [{"document_id": "doc-a", "pdf_page": 4}]}),
                               ("unregistered source", {"sources": [{"document_id": "nope", "pdf_page": 1}]}),
                               ("without naming it", {"sources": [{"document_id": "doc-a", "pdf_page": 1}, {"document_id": "doc-b", "pdf_page": 1}]}),
                               ("cites a page of open conflict", {"sources": [{"document_id": "doc-a", "pdf_page": 1}]}),
                               ("unknown conflict", {"conflicts": ["other"]}),
                               ("not a registered reviewer", {"status": "agreed", "agreed_by": "Claude", "agreed_on": "2026-02-01"}),
                               ("required", {"must": []})):
            with self.subTest(reason), self.assertRaisesRegex(RegisterError, reason):
                self.check(**change)

    def test_single_tender_rule_stays_beside_the_power_tables(self):
        evidence = json.loads((ROOT / "registry/evidence/dfpds-2026-army-extraction.json").read_text())
        self.assertIn("50 per cent", next(r["rule"] for r in evidence["general_rules"] if r["reference"] == "para 3.8"))
        self.assertIn("SINGLE TENDER", evidence["read_before_using_a_row"][0])


class Readiness(unittest.TestCase):
    def test_conflict_list_shows_every_conflict_once(self):
        c = lambda i: {"id": i, "question": f"Q {i}?", "positions": [{"document_id": "a", "pdf_page": 2, "says": "x"}], "effect": "e", "refer_to": "MoD", "status": "open"}
        docs = [{"id": "a", "title": "Manual"}]
        text = readiness.conflict_list({"rule_first": ["y"], "conflicts": [c("x"), c("y")]}, docs)
        self.assertLess(text.index("Q y?"), text.index("Q x?"))
        self.assertEqual((text.count("Q x?"), text.count("Q y?")), (1, 1))
        waiting = {"document_id": "a", "pdf_page": 27, "says": "You may go on."}
        text = readiness.conflict_list({"while_waiting": waiting, "conflicts": [c("x")]}, docs)
        self.assertLess(text.index("You may go on. Source: `a`, PDF p 27"), text.index("Q x?"))
        for first in (["nope"], ["x", "x"]):
            with self.assertRaisesRegex(RegisterError, "rule_first"):
                readiness.conflict_list({"rule_first": first, "conflicts": [c("x")]}, docs)

    def test_topic_map_cannot_hide_a_gap_a_rule_or_a_conflict(self):
        def check(change=lambda t, d, c: None, held=True):
            topic = {"id": "t", "priority": 0, "topic": "Who?", "main": ["a"], "other": ["b"], "conflicts": ["x"], "gap": None}
            d = [{"id": i, "classification": "governing", "currency_status": "latest_located"} for i in "ab"]
            c = [{"id": "x", "status": "open"}]
            change(topic, d, c)
            readiness.check_coverage({"topics": [topic]}, {"documents": d}, {"conflicts": c}, [{"document_id": "a", "sha256": "1" if held else None}])
        check()
        check(lambda t, d, c: t.update(gap="Not held"), held=False)
        with self.assertRaisesRegex(SystemExit, "gap must be stated"):
            check(held=False)
        for reason, change in (("not registered", lambda t, d, c: t["other"].append("zz")),
                               ("listed twice", lambda t, d, c: t["other"].append("a")),
                               ("replaced or has ended", lambda t, d, c: d[0].update(currency_status="superseded")),
                               ("empty gap", lambda t, d, c: t.update(gap=" ")),
                               ("priority from 0 to 2", lambda t, d, c: t.update(main=[])),
                               ("under no topic: b", lambda t, d, c: t.update(other=[])),
                               ("conflicts under no topic: x", lambda t, d, c: t.update(conflicts=[])),
                               ("not open", lambda t, d, c: c[0].update(status="resolved"))):
            with self.subTest(reason), self.assertRaisesRegex(SystemExit, reason):
                check(change)

    def test_issuer_copy_is_preferred_to_a_later_mirror(self):
        rows = [{"n": 1, "source_type": "issuer"}, {"n": 2, "source_type": "issuer"}, {"n": 3, "source_type": "government_mirror"}]
        self.assertEqual(validate_register.current_file(rows)["n"], 2)
        self.assertIsNone(validate_register.current_file([]))

    def blockers(self, change=lambda *parts: None):
        parts = registers()
        change(*parts)
        return readiness.inventory(parts)["documents"][0]["blockers"]

    def test_even_a_clean_record_is_never_ready_as_assured_text(self):
        b = self.blockers()
        self.assertEqual((b["R1_link"], b["R1_copy"], b["R2_search"], b["R3_assured"]), ([], [], [], ["no independent human review"]))

    def test_each_problem_blocks_the_right_level(self):
        record = lambda **k: lambda d, *rest: d["documents"][0].update(k)
        for level, words, change in (
                ("R1_copy", "use only", record(rights_status="use_only_no_redistribution_per_project_owner")),
                ("R2_search", "reuse not confirmed", record(rights_status="pending_document_specific_review")),
                ("R1_copy", "no approved rights", lambda d, a, m, p, r, *rest: r["documents"][0].update(decision="pending")),
                ("R1_copy", "restriction marking", record(restriction_marking="For the use in DAD")),
                ("R1_copy", "mirror", lambda d, a, *rest: a["candidates"][0].update(source_type="public_institution_mirror")),
                ("R1_link", "never opened", lambda d, a, *rest: a["candidates"].clear()),
                ("R3_assured", "on hold", record(hold="date unclear")),
                ("R3_assured", "start date", record(effective_basis="not_stated", effective_date=None)),
                ("R3_assured", "amendments not yet", lambda d, *rest: linked(d))):
            with self.subTest(words):
                self.assertTrue(any(words in b for b in self.blockers(change)[level]))

    def test_ocr_text_is_labelled_for_search_and_blocked_for_assurance(self):
        b = self.blockers(lambda d, a, *rest: a["candidates"][0].update(page_origin="scanned"))
        self.assertEqual(len(b["R2_search"]), 1)
        self.assertIn("text not verified by a person", b["R3_assured"])


class Counts(unittest.TestCase):
    def test_retries_and_shared_files_are_not_counted_twice(self):
        base = {k: "x" for k in ("status", "classification", "currency_status", "applicability", "category", "rights_status")}
        docs = [dict(base, id=i, candidates=[{"url": u, "source_type": "issuer"} for u in urls])
                for i, urls in (("a", ["https://x/1", "https://x/2"]), ("b", ["https://x/3"]))]
        row = lambda i, n, status, **extra: dict(document_id=i, candidate_url=f"https://x/{n}", status=status, **extra)
        attempts = [row("a", 1, "failed"), row("a", 1, "staged", sha256="s", pdf_pages=4), row("a", 2, "staged", sha256="s", pdf_pages=4), row("b", 3, "failed")]
        got = summarise.counts({"documents": docs}, {"candidates": attempts}, {"documents": []})
        self.assertEqual((got["unique_files_held"], got["unique_pages_held"], got["files_served_identically_at_more_than_one_url"]), (1, 4, 1))
        self.assertEqual((got["instruments_without_a_file"], got["candidate_urls_never_retrieved"], got["failed_attempts"]), (1, 1, 2))


class PrivateStaging(unittest.TestCase):
    def setUp(self):
        self.policy = {"name": "Office", "hosts": ["office.gov.in"], "issuers": ["Office"], "policy_url": "https://office.gov.in/policy", "checked_on": "2026-12-25", "terms": "free", "storage": "allowed"}
        self.storage = {"staging": {"folder": "staging", "repository": "a/b", "type": "dataset", "must_be_private": True}, "publishers": [self.policy], "exclusions": []}
        self.doc = {"id": "a", "title": "A", "issuer": "Office", "version": None, "issue_date": None, "classification": "governing", "currency_status": "unverified", "rights_status": "pending"}
        self.row = {"document_id": "a", "status": "staged", "sha256": "1" * 64, "final_url": "https://office.gov.in/a.pdf", "retrieved_at_utc": "2026-12-25"}
        self.entry = {"document_id": "a", "sha256": "1" * 64, "bytes": 5, "pages": 1, "file": "a.pdf", "rights_status": "pending"}

    def plan(self):
        return stage_private.plan({"documents": [self.doc]}, {"candidates": [self.row]}, {"entries": [self.entry]}, self.storage)

    def test_only_a_file_covered_by_an_open_policy_may_be_stored(self):
        allowed, kept_out = self.plan()
        self.assertEqual(([e["path"] for e in allowed], kept_out), (["staging/originals/a.pdf"], {}))
        for target, key, value in ((self.doc, "rights_status", "use_only_no_redistribution"), (self.entry, "rights_status", "permission_required_x"), (self.doc, "issuer", "Ministry of Defence"),
                                   (self.row, "final_url", "https://mirror.example/a.pdf"), (self.row, "final_url", "https://office.gov.in.evil.example/a.pdf"),
                                   (self.policy, "storage", "permission_needed"), (self.policy, "storage", "unclear"), (self.storage, "exclusions", [{"document_id": "a", "reason": "marked"}])):
            with self.subTest(key=key, value=value):
                saved, target[key] = target[key], value
                self.assertEqual(self.plan()[0], [])
                target[key] = saved

    def test_incomplete_policy_evidence_rejected(self):
        for key, value in (("terms", ""), ("checked_on", ""), ("policy_url", "http://x"), ("storage", "yes")):
            with self.subTest(key=key), self.assertRaises(RegisterError):
                self.storage["publishers"] = [{**self.policy, key: value}]
                self.plan()

    def test_file_without_a_download_record_rejected(self):
        self.row["sha256"] = "2" * 64
        with self.assertRaisesRegex(RegisterError, "download record"):
            self.plan()

    def test_missing_or_altered_remote_file_is_named(self):
        entries, _ = self.plan()
        path = entries[0]["path"]
        self.assertEqual(stage_private.compare(entries, {path: ("1" * 64, 5)}), [])
        for remote in ({}, {path: ("2" * 64, 5)}, {path: ("1" * 64, 6)}, {path: (None, 5)}):
            self.assertEqual(stage_private.compare(entries, remote), [path])

    def test_small_remote_file_is_downloaded_and_hashed(self):
        with tempfile.TemporaryDirectory() as d:
            small = Path(d, "small")
            small.write_bytes(b"abc")
            item = lambda path, lfs, size: type("File", (), {"path": path, "lfs": lfs, "size": size})()
            big = type("Lfs", (), {"sha256": "1" * 64, "size": 9})()
            api = type("Api", (), {"list_repo_tree": lambda self, *a, **k: [item("a.pdf", None, 3), item("b.pdf", big, 9), item("m.json", None, 2)],
                                   "hf_hub_download": lambda self, *a, **k: str(small)})()
            found = stage_private.listing(api, self.storage["staging"], "x")
        self.assertEqual(found, {"a.pdf": ("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", 3), "b.pdf": ("1" * 64, 9), "m.json": (None, 2)})

    def test_public_dataset_stops_the_tool(self):
        api = lambda private: type("Api", (), {"repo_info": lambda self, *a, **k: type("Info", (), {"private": private, "sha": "x"})()})()
        self.assertEqual(stage_private.private_info(api(True), self.storage["staging"]).sha, "x")
        for private in (False, None):
            with self.assertRaisesRegex(RegisterError, "not private"):
                stage_private.private_info(api(private), self.storage["staging"])

    def test_staging_dataset_cannot_be_the_release_destination(self):
        staging = json.loads((ROOT / "registry" / "storage.json").read_text())["staging"]["repository"]
        for bad in (f"https://huggingface.co/datasets/{staging}", f"https://huggingface.co/datasets/{staging.upper()}/tree/main", f"hf://datasets/{staging}", "somewhere", ""):
            with self.subTest(bad=bad), self.assertRaisesRegex(RegisterError, "destination"):
                release_manifest.check_destination(bad)
        release_manifest.check_destination(None)
        release_manifest.check_destination("https://huggingface.co/datasets/owner/clean-public-release")


class Releases(unittest.TestCase):
    def test_verify_detects_tampering_absence_and_stale_commit(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.json").write_bytes(b"{}")
            good = {"schema_version": 1, "source_commit": "c" * 40, "originals": [],
                    "files": [{"path": "a.json", "sha256": hashlib.sha256(b"{}").hexdigest()}]}
            self.assertEqual(release_manifest.verify(good, d, "c" * 40), 1)
            bad = lambda **k: {**good, "files": [{**good["files"][0], **k}]}
            for name, manifest, commit in (("hash", bad(sha256="0" * 64), None), ("absent", bad(path="b.json"), None), ("escape", bad(path="../x"), None),
                                           ("stale", good, "d" * 40), ("empty", {**good, "files": []}, None)):
                with self.subTest(name), self.assertRaises(RegisterError):
                    release_manifest.verify(manifest, d, commit)
            for name in ("dpm-2025-vol1.pdf", "notes/README.md", ".hidden", "a.json.bak"):
                extra = Path(d) / name
                extra.parent.mkdir(exist_ok=True)
                extra.write_bytes(b"x")
                with self.subTest(name), self.assertRaisesRegex(RegisterError, "not in the manifest"):
                    release_manifest.verify(good, d)
                extra.unlink()
            (Path(d) / "README.md").write_bytes(b"card")
            self.assertEqual(release_manifest.verify(good, d), 1)
            (Path(d) / "link.pdf").symlink_to(Path(d) / "a.json")
            with self.assertRaisesRegex(RegisterError, "not in the manifest"):
                release_manifest.verify(good, d)

    def test_history_cannot_be_rewritten(self):
        old = {"candidates": [{"n": 1}, {"n": 2}]}
        release_manifest.check_history(old, {"candidates": [{"n": 1}, {"n": 2}, {"n": 3}]})
        for rows in ([{"n": 1}], [{"n": 2}, {"n": 1}], [{"n": 1}, {"n": 9}]):
            with self.assertRaises(RegisterError):
                release_manifest.check_history(old, {"candidates": rows})

    def test_conflicts_and_cited_orders_cannot_vanish_silently(self):
        c = lambda i, *docs: {"id": i, "positions": [{"document_id": d} for d in docs]}
        old = {"conflicts": [c("x", "a", "b"), c("y", "a")]}
        check = lambda **new: release_manifest.check_open_points(old, new, "conflicts")
        check(conflicts=[c("y", "a"), c("x", "b", "a", "c")])
        check(conflicts=[c("x", "a", "b")], removed=[{"item": "y", "reason": "the page was misread"}])
        check(conflicts=[c("x", "a"), c("y", "a")], removed=[{"item": "x: b", "reason": "different subject"}])
        for new in ({"conflicts": [c("x", "a", "b")]}, {"conflicts": [c("x", "a"), c("y", "a")]}, {"conflicts": [c("x", "a", "b")], "removed": [{"item": "y"}]}):
            with self.subTest(new=new), self.assertRaisesRegex(RegisterError, "without a reason"):
                check(**new)
        old = {"citations": [{"document_id": "a", "cited": "OM 1"}]}
        release_manifest.check_open_points(old, old, "citations")
        with self.assertRaisesRegex(RegisterError, "without a reason"):
            release_manifest.check_open_points(old, {"citations": []}, "citations")

    def test_links_and_records_cannot_vanish_silently(self):
        old = {"documents": [{"id": "a", "relations": [{"type": "amends", "id": "b"}]}, {"id": "b"}]}
        check = lambda *documents: release_manifest.check_relations(old, {"documents": list(documents)})
        check(*old["documents"])
        check({"id": "a", "relation_corrections": [{"type": "amends", "id": "b", "reason": "wrong rule"}]}, {"id": "b"})
        for documents in ([{"id": "a"}, {"id": "b"}], [old["documents"][0]]):
            with self.assertRaises(RegisterError):
                check(*documents)

    def test_preserved_files_are_compared_by_hash_even_inside_a_bundle(self):
        with tempfile.TemporaryDirectory() as d:
            with zipfile.ZipFile(Path(d) / "b.zip", "w") as z:
                z.writestr("one.pdf", b"one")
                z.writestr("other.pdf", b"changed")
            manifest = {"entries": [{"file": n, "sha256": hashlib.sha256(n.encode()).hexdigest()} for n in ("one", "two")]}
            missing, unknown = check_preserved.compare(manifest, check_preserved.found(d))
        self.assertEqual((missing, len(unknown)), (["two"], 1))

    def test_a_held_file_missing_from_the_preservation_list_is_named(self):
        rows = [{"document_id": "a", "status": "staged", "sha256": "1"}, {"document_id": "b", "status": "staged", "sha256": "2"},
                {"document_id": "c", "status": "failed", "sha256": None}]
        self.assertEqual(check_preserved.unlisted({"entries": [{"sha256": "1"}]}, {"candidates": rows}), ["b"])

    def test_private_files_are_recognised(self):
        names = ["README.md", "registry/assessment.json", "staging/a.json", "x/a.PDF", "a.ocr.txt", ".env"]
        self.assertEqual(check_history.private_files(names), names[2:])

    def test_every_evidence_file_names_registered_bytes(self):
        known = {c.get("sha256") for c in validate_register.load("assessment")["candidates"]}
        for path in (ROOT / "registry/evidence").glob("*.json"):
            text = path.read_text()
            for sha in re.findall(r'"(?:source_)?sha256": "([0-9a-f]{64})"', text):
                self.assertTrue(sha in known, f"{path.name}: {sha}")


if __name__ == "__main__":
    unittest.main()
