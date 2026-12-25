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
# Every rights_status must be known. Only the second set can be admitted: anything new or misspelt blocks.
RIGHTS_OPEN = {"publisher_conditional_reuse_policy_located_document_review_pending", "pending_document_specific_review",
               "use_only_no_redistribution_per_project_owner", "permission_required_from_publisher_source_link_only"}
RIGHTS_ADMISSIBLE = {"conditional_reuse_confirmed", "publisher_permission_confirmed"}
SOURCE_TYPES = {"issuer", "issuer_related", "issuer_landing", "government_mirror", "public_institution_mirror"}
ENDED = {"superseded", "expired"}
# A register of people is the real control; this list only stops an obvious tool name being registered as a person.
TOOL_NAMES = {"claude", "codex", "chatgpt", "gpt", "gemini", "copilot", "fable", "llama", "mistral", "grok", "ai", "llm", "bot", "chatbot",
              "agent", "assistant", "model", "automated", "automatic", "automation", "script", "ci", "github", "actions"}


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


def same_name(value):
    return " ".join(str(value).casefold().split())


def full_date(value, where):
    need(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), f"{where}: full date (YYYY-MM-DD) required, got {value!r}")
    iso_date(value, where)
    return datetime.date.fromisoformat(value)


def validate_reviewers(reviewers):
    """People the project owner has named as reviewers. Returns {normalised name: record}."""
    people = {}
    for r in records_of(reviewers, "reviewers", "reviewers", {1}):
        name = r.get("name")
        need(isinstance(name, str) and len(name.split()) >= 2, f"reviewers: full name required, got {name!r}")
        words = {re.sub(r"\d+$", "", w) for w in re.findall(r"[a-z0-9]+", name.casefold())}
        need(not words & TOOL_NAMES, f"reviewers: {name!r} looks like a tool, not a person")
        need(same_name(name) not in people, f"reviewers: {name!r} repeated")
        need(r.get("role") and r.get("named_by"), f"reviewers: {name!r} needs a role and who named them")
        full_date(r.get("named_on"), f"reviewers: {name!r}")
        people[same_name(name)] = r
    return people


def validate_rights_review(review, by_id, people):
    """Per-file reuse checks. A check may be prepared by a tool; only a registered person can approve it."""
    done = {}
    for r in records_of(review, "documents", "rights_review", {1}):
        i, where = r.get("document_id"), f"rights_review {r.get('document_id')}"
        need(i in by_id, f"{where}: unknown document")
        need(SHA.fullmatch(str(r.get("sha256"))), f"{where}: sha256")
        need((i, r["sha256"]) not in done, f"{where}: repeated")
        need(r.get("decision") in {"pending", "approved", "refused"}, f"{where}: decision")
        if r["decision"] == "approved":
            need(same_name(r.get("decided_by")) in people, f"{where}: approved by someone who is not a registered reviewer")
            full_date(r.get("decided_on"), where)
            need(r.get("acknowledgement") and r.get("personal_details_decision"), f"{where}: acknowledgement or personal-details decision missing")
        done[i, r["sha256"]] = r
    return done


def validate_discovery(discovery, today=None):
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
        need(d["rights_status"] in RIGHTS_OPEN | RIGHTS_ADMISSIBLE, f"{i}: unknown rights_status {d['rights_status']!r}")
        need("hold" not in d or (isinstance(d["hold"], str) and d["hold"].strip()), f"{i}: hold needs a reason")
        need(isinstance(d.get("candidates"), list), f"{i}: candidates")
        urls = [c.get("url") for c in d["candidates"]]
        need(len(urls) == len(set(urls)), f"{i}: repeated candidate URL")
        for c in d["candidates"]:
            https(c.get("url"), i)
            need(c.get("source_type") in SOURCE_TYPES, f"{i}: source_type")
        for key in ("rights_evidence_url", "listing_evidence_url"):
            if d.get(key):
                https(d[key], f"{i}.{key}")
        need(d["status"] != "not_located" or not d["candidates"], f"{i}: not_located with candidates")
        if discovery["schema_version"] == 2:
            need(d.get("applicability") in APPLICABILITY, f"{i}: applicability")
            need(d.get("priority") in {1, 2, 3}, f"{i}: priority")
            need(d["currency_status"] not in ENDED or d["classification"] != "governing", f"{i}: {d['currency_status']} record classified as governing")
            if any(r.get("type") == "superseded_by" for r in d.get("relations", [])):
                need(d["classification"] != "governing", f"{i}: superseded_by another document but classified as governing")
            if d.get("valid_until") is not None:
                need(full_date(d["valid_until"], i) >= (today or datetime.date.today()) or d["currency_status"] in ENDED,
                     f"{i}: validity ended {d['valid_until']} but the record is not marked expired or superseded")
        for r in d.get("relations", []):
            need(r.get("type") in RELATIONS and r.get("id") in by_id and r["id"] != i, f"{i}: bad relation {r}")
    return by_id


def validate_assessment(assessment, by_id):
    rows = records_of(assessment, "candidates", "assessment", {1, 2})
    facts = {}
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
            need(facts.setdefault(a["sha256"], (a["pdf_pages"], a.get("bytes"))) == (a["pdf_pages"], a.get("bytes")),
                 f"{i}: the same hash is recorded with a different page or byte count")
        else:
            need(a.get("error"), f"{i}: failure without reason")
            need("sha256" not in a, f"{i}: failed attempt carries a hash")
    return rows


def validate_admitted(admitted, by_id, attempts, people, rights, today):
    seen, paths = set(), set()
    for a in records_of(admitted, "documents", "admitted", {1}):
        i = a.get("document_id")
        need(i in by_id and i not in seen, f"Admission for unknown or repeated document {i!r}")
        seen.add(i)
        d = by_id[i]
        need(d["status"] == "admitted", f"{i}: register does not say admitted")
        need("hold" not in d, f"{i}: on hold: {d.get('hold')}")
        need(d["rights_status"] in RIGHTS_ADMISSIBLE, f"{i}: rights unresolved ({d['rights_status']})")
        need(d["currency_status"] != "unverified", f"{i}: currency unverified")
        need(SHA.fullmatch(str(a.get("sha256"))), f"{i}: sha256")
        path = str(a.get("publication_path"))
        need(re.fullmatch(r"originals/[a-z0-9-]+/" + re.escape(i) + r"\.pdf", path) and path not in paths, f"{i}: publication_path")
        paths.add(path)
        staged = [c for c in attempts if c["document_id"] == i and c.get("sha256") == a["sha256"]]
        need(staged, f"{i}: no matching byte-level assessment")
        need(a.get("pdf_pages") == staged[-1]["pdf_pages"], f"{i}: page count {a.get('pdf_pages')!r} does not match the assessed file ({staged[-1]['pdf_pages']})")
        # people
        for role in ("proposed_by", "reviewer"):
            need(isinstance(a.get(role), str) and a[role].strip(), f"{i}: {role} missing")
        need(same_name(a["reviewer"]) != same_name(a["proposed_by"]), f"{i}: reviewer is the proposer")
        need(same_name(a["reviewer"]) in people, f"{i}: reviewer {a['reviewer']!r} is not in registry/reviewers.json")
        reviewed = full_date(a.get("review_date"), f"{i}.review_date")
        fetched = min(c["retrieved_at_utc"][:10] for c in staged)
        need(datetime.date.fromisoformat(fetched) <= reviewed <= today, f"{i}: review date {reviewed} is before retrieval ({fetched}) or in the future")
        # quality: a scan is never A or A+, a mirror is never A+, and OCR text must have been verified by a person
        origin, grade = staged[-1].get("page_origin"), a.get("quality_grade")
        need(grade in {"A+", "A", "B", "C"}, f"{i}: quality_grade")
        need(origin in {"digital", "mixed", "scanned"}, f"{i}: page origin never assessed")
        need(origin == "digital" or grade in {"B", "C"}, f"{i}: grade {grade} is not available for a {origin} file")
        need(grade != "A+" or staged[-1].get("source_type") == "issuer", f"{i}: grade A+ needs an issuer-hosted file")
        if origin != "digital":
            v = a.get("verified_text")
            need(isinstance(v, dict) and SHA.fullmatch(str(v.get("sha256"))) and same_name(v.get("verified_by")) in people,
                 f"{i}: {origin} file needs text verified by a registered reviewer")
        # rights: the evidence must be the publisher's own, already on the record, and approved for this exact file
        https(a.get("rights_evidence_url"), i)
        need(a["rights_evidence_url"] == d.get("rights_evidence_url"), f"{i}: rights evidence is not the page recorded for this document")
        need(rights.get((i, a["sha256"]), {}).get("decision") == "approved", f"{i}: no approved per-file rights review")
        gates = a.get("gates")
        need(isinstance(gates, dict) and all(gates.get(g) == "pass" for g in GATES), f"{i}: gates")
    need(seen == {i for i, d in by_id.items() if d["status"] == "admitted"}, "Admission manifest and register disagree")


def validate(discovery, assessment, admitted, reviewers=None, rights_review=None, today=None):
    """Without a reviewer register or rights review nothing can be admitted."""
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    by_id = validate_discovery(discovery, today)
    attempts = validate_assessment(assessment, by_id)
    people = validate_reviewers(reviewers or {"schema_version": 1, "reviewers": []})
    rights = validate_rights_review(rights_review or {"schema_version": 1, "documents": []}, by_id, people)
    validate_admitted(admitted, by_id, attempts, people, rights, today)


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
    discovery, assessment, admitted, reviewers, rights = (load(n, root) for n in ("discovery", "assessment", "admitted", "reviewers", "rights_review"))
    validate(discovery, assessment, admitted, reviewers, rights)
    print(f"PASS: {len(discovery['documents'])} discoveries; {len(assessment['candidates'])} candidate assessments; {len(admitted['documents'])} admissions; "
          f"{len(reviewers['reviewers'])} registered reviewers; {sum('hold' in d for d in discovery['documents'])} on hold")


if __name__ == "__main__":
    main()
