"""Validate the registers and fail closed. Explicit raises, so `python -O` cannot disable a check."""
import argparse
import datetime
import json
from pathlib import Path
import re
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SHA = re.compile(r"[0-9a-f]{64}")
GATES = ("public_rights", "authority", "completeness_quality", "currency", "provenance")
CLASSIFICATIONS = {"governing", "advisory", "comparative", "historical", "operational"}
STATUSES = {"discovered", "not_located", "staged", "source_link_only", "admitted", "quarantined"}
CURRENCY = {"unverified", "listed_no_later_amendment_found", "listed_amended_later", "latest_located", "superseded", "expired", "historical_report"}
APPLICABILITY = {"army_direct", "army_via_mod", "all_central_ministries_including_mod", "mod_secretariat_level",
                 "other_service_comparative", "other_organisation_comparative", "capital_acquisition_reference"}
RELATIONS = {"amends", "amended_by", "supersedes", "superseded_by", "companion", "consolidates", "consolidated_in", "index_of", "referenced_by"}
RIGHTS_BLOCKING = ("permission_required", "pending", "no_redistribution")
PROPOSER = re.compile(r"claude|codex|gpt|bot|agent|automat", re.I)


class RegisterError(AssertionError):
    """Raised for any register defect (an AssertionError so earlier callers keep working)."""


def need(condition, message):
    if not condition:
        raise RegisterError(message)


def records_of(manifest, key, name, versions):
    need(isinstance(manifest, dict), f"{name}: manifest is not an object")
    need(manifest.get("schema_version") in versions, f"{name}: unsupported schema_version")
    rows = manifest.get(key)
    need(isinstance(rows, list) and all(isinstance(r, dict) for r in rows), f"{name}: '{key}' must be a list of objects")
    return rows


def https(url, where):
    need(isinstance(url, str), f"{where}: URL missing")
    p = urlparse(url)
    need(p.scheme == "https" and p.hostname and not p.username and not p.password, f"{where}: public HTTPS URL required")


def iso_date(value, where):
    if value is None:
        return
    need(isinstance(value, str) and re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", value), f"{where}: bad date {value!r}")
    if len(value) == 10:
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            raise RegisterError(f"{where}: impossible date {value}") from None


def validate_discovery(discovery):
    records = records_of(discovery, "documents", "discovery", {1, 2})
    by_id = {}
    for d in records:
        i = d.get("id")
        need(isinstance(i, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]+", i), f"Bad document ID {i!r}")
        need(i not in by_id, f"Duplicate document ID {i}")
        by_id[i] = d
    for i, d in by_id.items():
        need(d.get("classification") in CLASSIFICATIONS, f"{i}: classification")
        need(d.get("status") in STATUSES, f"{i}: status")
        need(d.get("title") and d.get("issuer") and d.get("category") and d.get("rights_status"), f"{i}: required field empty")
        need(d.get("currency_status") in CURRENCY, f"{i}: currency_status")
        iso_date(d.get("issue_date"), i)
        iso_date(d.get("effective_date"), i)
        need(isinstance(d.get("candidates"), list), f"{i}: candidates")
        urls = [c.get("url") for c in d["candidates"]]
        need(len(urls) == len(set(urls)), f"{i}: repeated candidate URL")
        for c in d["candidates"]:
            https(c.get("url"), i)
            need(c.get("source_type"), f"{i}: source_type")
        for key in ("rights_evidence_url", "listing_evidence_url"):
            if d.get(key):
                https(d[key], f"{i}.{key}")
        need(d["status"] != "not_located" or not d["candidates"], f"{i}: not_located with candidates")
        if discovery["schema_version"] == 2:
            need(d.get("applicability") in APPLICABILITY, f"{i}: applicability")
            need(d.get("priority") in {1, 2, 3}, f"{i}: priority")
            need(d["currency_status"] not in {"superseded", "expired"} or d["classification"] != "governing", f"{i}: {d['currency_status']} record classified as governing")
        for r in d.get("relations", []):
            need(r.get("type") in RELATIONS and r.get("id") in by_id and r["id"] != i, f"{i}: bad relation {r}")
    return by_id


def validate_assessment(assessment, by_id):
    rows = records_of(assessment, "candidates", "assessment", {1, 2})
    for a in rows:
        i = a.get("document_id")
        need(i in by_id, f"Assessment for unknown document {i!r}")
        need(a.get("candidate_url") in [c["url"] for c in by_id[i]["candidates"]], f"{i}: assessed URL not registered")
        need(a.get("status") in {"staged", "failed"}, f"{i}: assessment status")
        need(a.get("review_status") == "machine_triage_only", f"{i}: assessments are machine triage only")
        if a["status"] == "staged":
            need(SHA.fullmatch(str(a.get("sha256"))), f"{i}: staged without valid sha256")
            need(isinstance(a.get("pdf_pages"), int) and a["pdf_pages"] > 0, f"{i}: staged without page count")
            https(a.get("final_url"), i)
        else:
            need(a.get("error"), f"{i}: failure without reason")
            need("sha256" not in a, f"{i}: failed attempt carries a hash")
    return rows


def validate_admitted(admitted, by_id, attempts):
    seen, paths = set(), set()
    for a in records_of(admitted, "documents", "admitted", {1}):
        i = a.get("document_id")
        need(i in by_id and i not in seen, f"Admission for unknown or repeated document {i!r}")
        seen.add(i)
        d = by_id[i]
        need(d["status"] == "admitted", f"{i}: register does not say admitted")
        need(not any(w in d["rights_status"] for w in RIGHTS_BLOCKING), f"{i}: rights unresolved")
        need(d["currency_status"] != "unverified", f"{i}: currency unverified")
        need(SHA.fullmatch(str(a.get("sha256"))), f"{i}: sha256")
        path = str(a.get("publication_path"))
        need(re.fullmatch(r"originals/[a-z0-9-]+/" + re.escape(i) + r"\.pdf", path) and path not in paths, f"{i}: publication_path")
        paths.add(path)
        need(a.get("quality_grade") in {"A+", "A", "B", "C"}, f"{i}: quality_grade")
        reviewer = a.get("reviewer")
        need(isinstance(reviewer, str) and reviewer.strip(), f"{i}: reviewer")
        need(not PROPOSER.search(reviewer) and reviewer != a.get("proposed_by"), f"{i}: reviewer is not independent of the proposer")
        need(a.get("review_date"), f"{i}: review_date")
        iso_date(a["review_date"], i)
        https(a.get("rights_evidence_url"), i)
        gates = a.get("gates")
        need(isinstance(gates, dict) and all(gates.get(g) == "pass" for g in GATES), f"{i}: gates")
        need(any(c["document_id"] == i and c.get("sha256") == a["sha256"] for c in attempts), f"{i}: no matching byte-level assessment")
    need(seen == {i for i, d in by_id.items() if d["status"] == "admitted"}, "Admission manifest and register disagree")


def validate(discovery, assessment, admitted):
    by_id = validate_discovery(discovery)
    validate_admitted(admitted, by_id, validate_assessment(assessment, by_id))


def load(name, root=ROOT):
    def unique(pairs):
        keys = [k for k, _ in pairs]
        need(len(keys) == len(set(keys)), f"{name}: duplicate JSON key")
        return dict(pairs)
    try:
        return json.loads((Path(root) / "registry" / f"{name}.json").read_text(), object_pairs_hook=unique)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise RegisterError(f"{name}: unreadable manifest ({e})") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args().root
    discovery, assessment, admitted = (load(n, root) for n in ("discovery", "assessment", "admitted"))
    validate(discovery, assessment, admitted)
    print(f"PASS: {len(discovery['documents'])} discoveries; {len(assessment['candidates'])} candidate assessments; {len(admitted['documents'])} admissions")


if __name__ == "__main__":
    main()
