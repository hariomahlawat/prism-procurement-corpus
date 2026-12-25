import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_register import validate
from inspect_pdf import assess
import tempfile

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.d, self.a, self.m = [json.loads((ROOT / "registry" / f"{n}.json").read_text()) for n in ("discovery","assessment","admitted")]
        self.extra = [json.loads((ROOT / "registry" / f"{n}.json").read_text()) for n in ("reviewers","rights_review","conflicts","citations","questions","checks")]

    def test_current_register(self):
        validate(self.d,self.a,self.m,*self.extra)

    def test_staged_without_a_held_file_rejected(self):
        i = next(d["id"] for d in self.d["documents"] if d["status"] == "staged")
        self.a["candidates"] = [c for c in self.a["candidates"] if c["document_id"] != i]
        with self.assertRaisesRegex(AssertionError, "no file is held"):
            validate(self.d,self.a,self.m)

    def test_duplicate_documents_rejected(self):
        self.d["documents"].append(copy.deepcopy(self.d["documents"][0]))
        with self.assertRaises(AssertionError):
            validate(self.d,self.a,self.m)

    def test_admission_without_evidence_rejected(self):
        self.d["documents"][0]["status"]="admitted"
        with self.assertRaises(AssertionError):
            validate(self.d,self.a,self.m)

    def test_html_is_not_pdf(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fake.pdf"
            p.write_text("<html>Error</html>")
            with self.assertRaises(ValueError):
                assess(p)

if __name__ == "__main__":
    unittest.main()
