"""Validate structural consistency and fail closed on unreviewed publication records."""
import json
from pathlib import Path
import re
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def validate(discovery, assessment, admitted):
    records = discovery["documents"]
    ids = [d["id"] for d in records]
    assert len(ids) == len(set(ids)), "Duplicate document IDs"
    by_id = {d["id"]: d for d in records}
    for d in records:
        assert re.fullmatch(r"[a-z0-9][a-z0-9-]+", d["id"])
        assert d["classification"] in {"governing", "advisory", "comparative", "historical", "operational"}
        assert d["status"] in {"discovered", "not_located", "staged", "source_link_only", "admitted", "quarantined"}
        assert d.get("title") and d.get("issuer") and d.get("category")
        for candidate in d["candidates"]:
            parsed = urlparse(candidate["url"])
            assert parsed.scheme == "https" and parsed.netloc
        if d["status"] == "not_located":
            assert not d["candidates"]
    for a in assessment["candidates"]:
        assert a["document_id"] in by_id
        assert a["candidate_url"] in [c["url"] for c in by_id[a["document_id"]]["candidates"]]
        if "sha256" in a:
            assert re.fullmatch(r"[0-9a-f]{64}", a["sha256"])
            assert a["review_status"] == "machine_triage_only"
    seen = set()
    for a in admitted["documents"]:
        assert a["document_id"] in by_id and a["document_id"] not in seen
        seen.add(a["document_id"])
        assert by_id[a["document_id"]]["status"] == "admitted"
        assert re.fullmatch(r"[0-9a-f]{64}", a["sha256"])
        assert a["publication_path"].startswith("originals/") and ".." not in a["publication_path"].split("/")
        assert a["quality_grade"] in {"A+", "A", "B", "C"}
        assert a["reviewer"] and a["review_date"] and a["rights_evidence_url"]
        assert all(a["gates"].get(g) == "pass" for g in ("public_rights", "authority", "completeness_quality", "currency", "provenance"))
        assert any(c.get("document_id") == a["document_id"] and c.get("sha256") == a["sha256"] for c in assessment["candidates"]), "Admission lacks matching byte-level assessment"
    assert seen == {d["id"] for d in records if d["status"] == "admitted"}


def main():
    discovery, assessment, admitted = (json.loads((ROOT / "registry" / f"{n}.json").read_text()) for n in ("discovery", "assessment", "admitted"))
    validate(discovery, assessment, admitted)
    print(f"PASS: {len(discovery['documents'])} discoveries; {len(assessment['candidates'])} candidate assessments; {len(admitted['documents'])} admissions")


if __name__ == "__main__":
    main()
