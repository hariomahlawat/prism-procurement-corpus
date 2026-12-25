"""Failure-path tests for the acquisition tools. No network; PDFs and images are generated on the fly."""
import copy
import hashlib
import http.client
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import crosscheck_ocr
import extract_power_schedules as schedules
import inspect_pdf
import release_manifest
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
            "effective_date": None, "currency_status": "latest_located", "status": "staged", "rights_status": "conditional_reuse_located",
            "candidates": [{"url": "https://example.gov.in/a.pdf", "source_type": "issuer"}],
            "applicability": "army_direct", "priority": 1, **changes}


def registers():
    sha = "a" * 64
    d = {"schema_version": 2, "documents": [document(status="admitted")]}
    a = {"schema_version": 1, "candidates": [{"document_id": "doc-a", "candidate_url": "https://example.gov.in/a.pdf", "status": "staged",
         "review_status": "machine_triage_only", "sha256": sha, "pdf_pages": 3, "final_url": "https://example.gov.in/a.pdf"}]}
    m = {"schema_version": 1, "documents": [{"document_id": "doc-a", "sha256": sha, "publication_path": "originals/finance/doc-a.pdf",
         "quality_grade": "A", "reviewer": "A. Human", "proposed_by": "someone-else", "review_date": "2026-02-01",
         "rights_evidence_url": "https://example.gov.in/policy", "gates": dict.fromkeys(validate_register.GATES, "pass")}]}
    return d, a, m


class RegisterRules(unittest.TestCase):
    def rejects(self, change):
        d, a, m = registers()
        change(d, a, m)
        with self.assertRaises(RegisterError):
            validate(d, a, m)

    def test_complete_admission_is_accepted(self):
        validate(*registers())

    def test_each_defect_is_rejected(self):
        doc = lambda d: d["documents"][0]
        cases = {
            "malformed manifest": lambda d, a, m: d.update(documents={}),
            "unknown schema": lambda d, a, m: d.update(schema_version=9),
            "http source": lambda d, a, m: doc(d)["candidates"].append({"url": "http://example.gov.in/b.pdf", "source_type": "issuer"}),
            "credentials in URL": lambda d, a, m: doc(d)["candidates"].append({"url": "https://u:p@example.gov.in/b.pdf", "source_type": "issuer"}),
            "impossible date": lambda d, a, m: doc(d).update(issue_date="2026-02-30"),
            "unknown relation target": lambda d, a, m: doc(d).update(relations=[{"type": "amends", "id": "nope"}]),
            "superseded but governing": lambda d, a, m: doc(d).update(currency_status="superseded"),
            "missing applicability": lambda d, a, m: doc(d).pop("applicability"),
            "assessed URL not registered": lambda d, a, m: a["candidates"][0].update(candidate_url="https://example.gov.in/z.pdf"),
            "bad hash": lambda d, a, m: a["candidates"][0].update(sha256="xyz"),
            "failure without reason": lambda d, a, m: a["candidates"].append({**a["candidates"][0], "status": "failed"}),
            "self-graded assessment": lambda d, a, m: a["candidates"][0].update(review_status="approved"),
            "admitted hash never staged": lambda d, a, m: m["documents"][0].update(sha256="b" * 64),
            "gate not passed": lambda d, a, m: m["documents"][0]["gates"].update(currency="fail"),
            "gate missing": lambda d, a, m: m["documents"][0]["gates"].pop("public_rights"),
            "no reviewer": lambda d, a, m: m["documents"][0].update(reviewer=" "),
            "proposer reviews own work": lambda d, a, m: m["documents"][0].update(reviewer="someone-else"),
            "automated reviewer": lambda d, a, m: m["documents"][0].update(reviewer="Claude"),
            "use only, no redistribution": lambda d, a, m: doc(d).update(rights_status="use_only_no_redistribution_per_project_owner"),
            "rights unresolved": lambda d, a, m: doc(d).update(rights_status="permission_required_from_publisher_source_link_only"),
            "currency unverified": lambda d, a, m: doc(d).update(currency_status="unverified"),
            "path traversal": lambda d, a, m: m["documents"][0].update(publication_path="originals/../doc-a.pdf"),
            "repeated admission": lambda d, a, m: m["documents"].append(copy.deepcopy(m["documents"][0])),
            "register admits, manifest does not": lambda d, a, m: m["documents"].clear(),
            "manifest admits, register does not": lambda d, a, m: doc(d).update(status="staged"),
        }
        for name, change in cases.items():
            with self.subTest(name):
                self.rejects(change)

    def test_checks_survive_python_optimised_mode(self):
        code = ("import sys;sys.path[:0]=['tools','tests'];from test_tools import registers;from validate_register import *\n"
                "d,a,m=registers();m['documents'][0]['gates']={}\n"
                "try: validate(d,a,m)\nexcept RegisterError: sys.exit(0)\nsys.exit(1)")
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
    def test_lost_negation_and_changed_percentage_are_reported(self):
        (an, aw), (bn, bw) = map(crosscheck_ocr.tokens, ("not more than 50% of Rs 5,00,000", "more than 30% of Rs 500000"))
        self.assertEqual(crosscheck_ocr.difference(an, bn), {"30%": [0, 1], "50%": [1, 0]})
        self.assertEqual(crosscheck_ocr.difference(aw, bw), {"not": [1, 0]})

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
        self.assertEqual((rows[0]["schedule"], rows[0]["sub_schedule"], rows[0]["units"]["with_ifa"]), (10, None, None))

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

    def test_history_cannot_be_rewritten(self):
        old = {"candidates": [{"n": 1}, {"n": 2}]}
        release_manifest.check_history(old, {"candidates": [{"n": 1}, {"n": 2}, {"n": 3}]})
        for rows in ([{"n": 1}], [{"n": 2}, {"n": 1}], [{"n": 1}, {"n": 9}]):
            with self.assertRaises(RegisterError):
                release_manifest.check_history(old, {"candidates": rows})


if __name__ == "__main__":
    unittest.main()
