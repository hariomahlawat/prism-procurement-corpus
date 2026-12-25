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
CURRENCY = {"unverified", "listed_no_later_amendment_found", "listed_amended_later", "latest_located", "not_yet_in_force", "superseded", "expired", "historical_report"}
APPLICABILITY = {"army_direct", "army_via_mod", "all_central_ministries_including_mod", "mod_secretariat_level",
                 "other_service_comparative", "other_organisation_comparative", "capital_acquisition_reference"}
INVERSE = {"amends": "amended_by", "supersedes": "superseded_by", "consolidates": "consolidated_in", "index_of": "indexed_by",
           "clarifies": "clarified_by", "references": "referenced_by", "companion": "companion"}
INVERSE.update({v: k for k, v in INVERSE.items()})
RELATIONS = set(INVERSE)
LATER = {"amended_by", "superseded_by"}  # a relation of this kind means something later exists
MUST_MARK = {"amended_by", "clarified_by"}  # admission needs these admitted too, or marked against the paragraphs they touch
EFFECTIVE_BASIS = {"stated_in_document", "not_stated", "not_checked"}
CITATION_STATUS = {"registered", "obsolete", "out_of_scope", "missing", "not_searched"}  # missing: looked for and not found; not_searched: unfinished work
EARLIEST = datetime.date(1947, 8, 15)
# Every rights_status must be known. Only the second set can be admitted: anything new or misspelt blocks.
RIGHTS_OPEN = {"publisher_conditional_reuse_policy_located_document_review_pending", "pending_document_specific_review",
               "use_only_no_redistribution_per_project_owner", "permission_required_from_publisher_source_link_only"}
RIGHTS_ADMISSIBLE = {"conditional_reuse_confirmed", "publisher_permission_confirmed"}
SOURCE_TYPES = {"issuer", "issuer_related", "issuer_landing", "government_mirror", "public_institution_mirror"}
ENDED = {"superseded", "expired"}
CHECK_SUBJECTS = ("conflicts", "citations")
PARAGRAPH = re.compile(r"\d|\bwhole\b", re.I)  # "Rule 151", "para 4", "Appendix 7", or "whole document"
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


def validate_effective(d, i, today):
    """A rule in force needs a start date, or a plain statement that the document gives none."""
    basis, start = d.get("effective_basis"), d.get("effective_date")
    need(basis in EFFECTIVE_BASIS, f"{i}: effective_basis must say whether the document states a start date")
    need((basis == "stated_in_document") == bool(start), f"{i}: effective_date and effective_basis disagree")
    if not start:
        need(d["currency_status"] != "not_yet_in_force", f"{i}: not_yet_in_force without an effective_date")
        return
    start = full_date(start, f"{i}.effective_date")
    need(start >= EARLIEST, f"{i}: effective_date {start} is not plausible")
    need(d.get("effective_evidence"), f"{i}: effective_date without effective_evidence (page and wording)")
    need((start > today) == (d["currency_status"] == "not_yet_in_force"), f"{i}: effective_date {start} and currency_status {d['currency_status']!r} disagree")


def validate_relations(by_id):
    """Links must read the same from both ends, must not form a loop, and must agree with the currency status."""
    links = {i: [(r["type"], r["id"]) for r in d.get("relations", [])] for i, d in by_id.items()}
    for i, own in links.items():
        need(len(own) == len(set(own)), f"{i}: repeated relation")
        for kind, other in own:
            need((INVERSE[kind], i) in links[other], f"{i}: '{kind} {other}' has no matching '{INVERSE[kind]}' on {other}")
            if kind in {"amends", "supersedes"}:
                new, old = by_id[i].get("issue_date"), by_id[other].get("issue_date")
                need(not new or not old or new[:min(len(new), len(old))] >= old[:min(len(new), len(old))], f"{i}: {kind} the later document {other}")
        status, later = by_id[i]["currency_status"], {k for k, _ in own} & LATER
        need(status != "listed_no_later_amendment_found" or not later, f"{i}: marked as having no later amendment, but one is linked")
        need(status != "listed_amended_later" or later or "consolidated_in" in {k for k, _ in own}, f"{i}: marked as amended later, but no amendment is linked")
        need(not status.startswith("listed_") or by_id[i]["status"] != "not_located", f"{i}: currency claimed for a document that was never obtained")
    state = {}

    def walk(i, trail):
        need(state.get(i) != "open", f"relations form a loop: {' > '.join(trail + [i])}")
        if i in state:
            return
        state[i] = "open"
        for kind, other in links[i]:
            if kind in {"amends", "supersedes"}:
                walk(other, trail + [i])
        state[i] = "done"
    for i in links:
        walk(i, [])


def validate_conflicts(conflicts, by_id, people):
    """Known contradictions between sources. Returns {document_id: open conflict ids}."""
    seen, blocking = set(), {}
    waiting = conflicts.get("while_waiting") if isinstance(conflicts, dict) else None
    need(waiting is None or (waiting.get("document_id") in by_id and waiting.get("pdf_page") and waiting.get("says")), "conflicts: while_waiting needs a registered document, a page and what it says")
    for c in records_of(conflicts, "conflicts", "conflicts", {1}):
        where = f"conflict {c.get('id')!r}"
        need(isinstance(c.get("id"), str) and c["id"] not in seen, f"{where}: missing or repeated id")
        seen.add(c["id"])
        need(c.get("question") and c.get("refer_to"), f"{where}: question and refer_to required")
        need(isinstance(c.get("positions"), list) and c["positions"], f"{where}: positions")
        for p in c["positions"]:
            need(p.get("document_id") in by_id and p.get("pdf_page") and p.get("says"), f"{where}: each position needs a registered document, a page and what it says")
        need(c.get("status") in {"open", "resolved"}, f"{where}: status")
        if c["status"] == "resolved":
            need(same_name(c.get("resolved_by")) in people and c.get("resolution"), f"{where}: only a registered reviewer can resolve a conflict")
            full_date(c.get("resolved_on"), where)
        else:
            for p in c["positions"]:
                blocking.setdefault(p["document_id"], set()).add(c["id"])
    return blocking


def validate_citations(citations, by_id, people):
    """Orders that core documents cite. Returns {document_id: cited orders that still block admission}."""
    seen, missing = set(), {}
    for c in records_of(citations, "citations", "citations", {1}):
        where = f"citation {c.get('cited')!r} in {c.get('document_id')!r}"
        need(c.get("document_id") in by_id and c.get("cited") and c.get("pdf_pages"), f"{where}: document, cited order and pages required")
        need((c["document_id"], c["cited"]) not in seen, f"{where}: repeated")
        seen.add((c["document_id"], c["cited"]))
        need(c.get("status") in CITATION_STATUS, f"{where}: status")
        need((c["status"] == "registered") == bool(c.get("registered_id")), f"{where}: registered_id")
        need(not c.get("registered_id") or c["registered_id"] in by_id, f"{where}: unknown registered_id")
        need(c["status"] == "registered" or c.get("reason"), f"{where}: reason required")
        accepted = c.get("accepted_by") is not None
        if accepted:  # some orders may never be public: a reviewer may accept the gap, with a warning readers will see
            need(c["status"] == "missing", f"{where}: only an order that was looked for and not found can be accepted as a gap")
            need(same_name(c["accepted_by"]) in people and c.get("acceptance_reason") and c.get("reader_warning"),
                 f"{where}: a gap needs a registered reviewer, a reason and a warning for the reader")
            full_date(c.get("accepted_on"), where)
        if c["status"] in {"missing", "not_searched"} and not accepted:
            missing.setdefault(c["document_id"], []).append(c["cited"])
    return missing


def validate_checks(checks, by_id, attempts, people):
    """Which files were compared for conflicts and for cited orders. Returns {(document_id, sha256, subject): registered people who checked}."""
    held = {(a["document_id"], a["sha256"]) for a in attempts if a["status"] == "staged"}
    done, seen = {}, set()
    for c in records_of(checks, "checks", "checks", {1}):
        key = (c.get("document_id"), c.get("sha256"), c.get("subject"))
        where = f"check {key[2]!r} of {key[0]!r}"
        need(key[0] in by_id and key[:2] in held, f"{where}: not a file held for a registered document")
        need(key[2] in CHECK_SUBJECTS, f"{where}: subject")
        need(c.get("scope"), f"{where}: say what was read and compared")
        full_date(c.get("checked_on"), where)
        who = same_name(c.get("checked_by"))
        need(who == "automated" or who in people, f"{where}: checked_by must be a registered reviewer or 'automated'")
        need((key, who) not in seen, f"{where}: repeated")
        seen.add((key, who))
        done.setdefault(key, set())
        if who != "automated":
            done[key].add(who)
    return done


def validate_questions(questions, by_id, attempts, conflicts, people):
    """Test questions with cited answers. An answer counts as agreed only when a registered reviewer has agreed it."""
    files = {}
    for a in attempts:
        if a["status"] == "staged":
            files.setdefault(a["document_id"], []).append(a)
    held = {i: current_file(rows) for i, rows in files.items()}
    pages = {i: a["pdf_pages"] for i, a in held.items()}
    cited = [(f"conflict {c['id']}", p) for c in (conflicts or {}).get("conflicts", []) for p in c["positions"]]
    rows, seen = records_of(questions, "questions", "questions", {1}), set()
    for q in rows:
        where = f"question {q.get('id')!r}"
        need(isinstance(q.get("id"), str) and q["id"] not in seen, f"{where}: missing or repeated id")
        seen.add(q["id"])
        need(q.get("question") and q.get("draft_answer") and q.get("must"), f"{where}: question, answer and 'must' points required")
        # some questions test that the system refuses to answer; they say why no page can be cited
        need(bool(q.get("sources")) != bool(q.get("no_source_reason")), f"{where}: give sources, or no_source_reason if the right answer is to refuse")
        need(all(p.get("document_id") in by_id for p in q["sources"]), f"{where}: unregistered source")
        cited += [(where, p) for p in q["sources"]]
        exact = {(p["document_id"], p.get("pdf_page")) for p in q["sources"]}
        for c in (conflicts or {}).get("conflicts", []):
            one = bool(exact & {(p["document_id"], p["pdf_page"]) for p in c["positions"]})
            unrelated = (q.get("unrelated_conflicts") or {}).get(c["id"])  # same page, different paragraph: the reason must be written down
            need(c["status"] != "open" or not one or c["id"] in q.get("conflicts", []) or unrelated,
                 f"{where}: cites a page of open conflict {c['id']!r} without naming it")
        need(set(q.get("conflicts", [])) <= {c["id"] for c in (conflicts or {}).get("conflicts", [])}, f"{where}: unknown conflict")
        need(q.get("status") in {"draft", "agreed"}, f"{where}: status")
        if q["status"] == "agreed":
            need(same_name(q.get("agreed_by")) in people, f"{where}: agreed by someone who is not a registered reviewer")
            full_date(q.get("agreed_on"), where)
    for name, register in (("conflicts", conflicts or {}), ("questions", questions)):
        used = {p["document_id"] for row in register.get(name, []) for p in row.get("positions", row.get("sources", []))} & set(held)
        for i in sorted(used):  # a page number means nothing without the file it was read in
            need((register.get("files") or {}).get(i) == held[i]["sha256"], f"{name}: pages of {i} were not read in the file now relied on; read them again")
    for where, p in cited:
        n, last = p.get("pdf_page"), pages.get(p["document_id"])
        need(type(n) is int and n > 0 and (last is None or n <= last), f"{where}: page {n!r} is not in {p['document_id']}")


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
        need("restriction_marking" not in d or (isinstance(d["restriction_marking"], str) and d["restriction_marking"].strip()), f"{i}: restriction_marking")
        if discovery["schema_version"] == 2:
            if d["classification"] in {"governing", "operational"} or d.get("effective_basis") or d["currency_status"] == "not_yet_in_force":
                validate_effective(d, i, today or datetime.date.today())
            need(d.get("applicability") in APPLICABILITY, f"{i}: applicability")
            need(d.get("priority") in {1, 2, 3}, f"{i}: priority")
            need(d["currency_status"] not in ENDED or d["classification"] != "governing", f"{i}: {d['currency_status']} record classified as governing")
            if any(r.get("type") == "superseded_by" for r in d.get("relations", [])):
                need(d["classification"] != "governing", f"{i}: superseded_by another document but classified as governing")
            for e in d.get("ended_provisions", []):
                need(e.get("reference") and e.get("says") and type(e.get("pdf_page")) is int, f"{i}: ended provision needs a reference, a page and what it said")
                need(full_date(e.get("ended"), f"{i}.ended_provisions") < (today or datetime.date.today()), f"{i}: provision {e['reference']} has not ended yet")
            if d.get("valid_until") is not None:
                need(full_date(d["valid_until"], i) >= (today or datetime.date.today()) or d["currency_status"] in ENDED,
                     f"{i}: validity ended {d['valid_until']} but the record is not marked expired or superseded")
        for r in d.get("relations", []):
            need(r.get("type") in RELATIONS and r.get("id") in by_id and r["id"] != i, f"{i}: bad relation {r}")
    if discovery["schema_version"] == 2:
        validate_relations(by_id)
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
    held = {a["document_id"] for a in rows if a["status"] == "staged"}
    for i, d in by_id.items():
        need(d["status"] != "staged" or i in held, f"{i}: status is staged but no file is held")
    return rows


def official_hosts(d):
    """Where an amendment check may look: the issuer's own site, or a page already recorded for the document."""
    urls = [c["url"] for c in d["candidates"] if c["source_type"].startswith("issuer")] + [d.get("listing_evidence_url")]
    return {urlparse(u).hostname.removeprefix("www.") for u in urls if u}


def validate_context(a, d, i, by_id, admitted_ids, people, conflicts, missing, today, checks):
    """A document can be sound on its own and still mislead: check what it depends on."""
    need(conflicts is not None and missing is not None, f"{i}: nothing can be admitted without the conflicts and citations registers")
    need(not d.get("restriction_marking") or d["rights_status"] == "publisher_permission_confirmed",
         f"{i}: carries the marking {d.get('restriction_marking')!r} and has no publisher permission")
    need(d["currency_status"] != "not_yet_in_force", f"{i}: not yet in force")
    known = set(a.get("conflicts_acknowledged") or [])
    need(conflicts.get(i, set()) <= known, f"{i}: open conflicts not acknowledged: {sorted(conflicts.get(i, set()) - known)}")
    need(checks is not None, f"{i}: nothing can be admitted without the checks register")
    rule = d["classification"] in {"governing", "operational"}
    for subject in CHECK_SUBJECTS if rule else CHECK_SUBJECTS[:1]:
        need(checks.get((i, a["sha256"], subject), set()) - {same_name(a["proposed_by"])}, f"{i}: {subject} not checked for this file by a registered reviewer other than the proposer")
    if not rule:
        return
    for e in d.get("ended_provisions", []):
        need(e["reference"] in (a.get("ended_provisions_marked") or []), f"{i}: {e['reference']} ended on {e['ended']} and is not marked")
    need(not missing.get(i), f"{i}: cites orders that are neither registered nor explained: {missing.get(i)}")
    start = full_date(a.get("effective_from"), f"{i}.effective_from")
    need(EARLIEST <= start <= today and (not d.get("effective_date") or a["effective_from"] == d["effective_date"]), f"{i}: effective_from is implausible or differs from the register")
    chain = a.get("amendment_check")
    need(isinstance(chain, dict) and same_name(chain.get("checked_by")) in people, f"{i}: amendment chain not checked by a registered reviewer")
    need(full_date(chain.get("checked_on"), f"{i}.amendment_check") <= today, f"{i}: amendment check in the future")
    https(chain.get("source"), f"{i}.amendment_check")
    need(urlparse(chain["source"]).hostname.removeprefix("www.") in official_hosts(d), f"{i}: amendment check did not use the issuer's site or the listing page on record")
    linked = sorted(r["id"] for r in d.get("relations", []) if r["type"] in MUST_MARK)
    need(sorted(chain.get("amendments_found") or []) == linked, f"{i}: amendments found by the reviewer differ from the register ({linked})")
    marked = a.get("affected_paragraphs") or {}
    for other in linked:
        paragraphs = marked.get(other) or []
        need(isinstance(paragraphs, list) and all(isinstance(x, str) and PARAGRAPH.search(x) for x in paragraphs), f"{i}: affected paragraphs for {other} must be a list of real paragraph references")
        need(other in admitted_ids or paragraphs, f"{i}: amended by {other}, which is neither admitted with it nor marked against the affected paragraphs")


def validate_admitted(admitted, by_id, attempts, people, rights, today, conflicts=None, missing=None, checks=None, resolvers=None):
    seen, paths = set(), set()
    admitted_ids = {a.get("document_id") for a in records_of(admitted, "documents", "admitted", {1})}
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
            need(not isinstance(v, dict) or same_name(v.get("verified_by")) != same_name(a["proposed_by"]), f"{i}: the proposer verified the text")
            need(isinstance(v, dict) and SHA.fullmatch(str(v.get("sha256"))) and same_name(v.get("verified_by")) in people,
                 f"{i}: {origin} file needs text verified by a registered reviewer")
        # rights: the evidence must be the publisher's own, already on the record, and approved for this exact file
        https(a.get("rights_evidence_url"), i)
        need(a["rights_evidence_url"] == d.get("rights_evidence_url"), f"{i}: rights evidence is not the page recorded for this document")
        need(rights.get((i, a["sha256"]), {}).get("decision") == "approved", f"{i}: no approved per-file rights review")
        need(same_name(rights[i, a["sha256"]]["decided_by"]) != same_name(a["proposed_by"]), f"{i}: the proposer approved the rights review")
        need(same_name((a.get("amendment_check") or {}).get("checked_by")) != same_name(a["proposed_by"]), f"{i}: the proposer checked the amendments")
        validate_context(a, d, i, by_id, admitted_ids, people, conflicts, missing, today, checks)
        need(same_name(a["proposed_by"]) not in (resolvers or {}).get(i, set()), f"{i}: the proposer resolved a conflict or accepted a missing order that involves it")
        gates = a.get("gates")
        need(isinstance(gates, dict) and all(gates.get(g) == "pass" for g in GATES), f"{i}: gates")
    need(seen == {i for i, d in by_id.items() if d["status"] == "admitted"}, "Admission manifest and register disagree")


def validate(discovery, assessment, admitted, reviewers=None, rights_review=None, conflicts=None, citations=None, questions=None, checks=None, today=None):
    """Any register left out blocks admission; it never relaxes a check."""
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    by_id = validate_discovery(discovery, today)
    attempts = validate_assessment(assessment, by_id)
    people = validate_reviewers(reviewers or {"schema_version": 1, "reviewers": []})
    rights = validate_rights_review(rights_review or {"schema_version": 1, "documents": []}, by_id, people)
    open_conflicts = validate_conflicts(conflicts, by_id, people) if conflicts is not None else None
    missing = validate_citations(citations, by_id, people) if citations is not None else None
    resolvers = {}
    for c in (conflicts or {}).get("conflicts", []):
        if c["status"] == "resolved":
            for p in c["positions"]:
                resolvers.setdefault(p["document_id"], set()).add(same_name(c["resolved_by"]))
    for c in (citations or {}).get("citations", []):
        if c.get("accepted_by"):
            resolvers.setdefault(c["document_id"], set()).add(same_name(c["accepted_by"]))
    if questions is not None:
        validate_questions(questions, by_id, attempts, conflicts, people)
    held = {a["document_id"] for a in attempts if a["status"] == "staged"}
    stale = sorted(i for i in held if by_id[i]["status"] == "discovered")
    need(not stale, f"files are held but the status is still 'discovered': {stale}")
    validate_admitted(admitted, by_id, attempts, people, rights, today, open_conflicts, missing,
                      validate_checks(checks, by_id, attempts, people) if checks is not None else None, resolvers)


def current_file(rows):
    """The file to rely on when several were fetched: the issuer's own copy before a mirror, then the latest."""
    return max(enumerate(rows), key=lambda n: (n[1].get("source_type") in {"issuer", "issuer_related"}, n[0]))[1] if rows else None


def load(name, root=ROOT):
    def unique(pairs):
        keys = [k for k, _ in pairs]
        need(len(keys) == len(set(keys)), f"{name}: duplicate JSON key")
        return dict(pairs)
    try:
        return json.loads((Path(root) / "registry" / f"{name}.json").read_text(), object_pairs_hook=unique)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise RegisterError(f"{name}: unreadable manifest ({e})") from None


REGISTERS = ("discovery", "assessment", "admitted", "reviewers", "rights_review", "conflicts", "citations", "questions", "checks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args().root
    r = {n: load(n, root) for n in REGISTERS}
    validate(*r.values())
    documents = r["discovery"]["documents"]
    files = {}
    for a in r["assessment"]["candidates"]:
        if a["status"] == "staged":
            files.setdefault(a["document_id"], []).append(a)
    held = {i: current_file(rows)["sha256"] for i, rows in files.items()}
    rules = [d["id"] for d in documents if d["classification"] in {"governing", "operational"}]
    compared = {s: {c["document_id"] for c in r["checks"]["checks"] if c["subject"] == s and held.get(c["document_id"]) == c["sha256"]} for s in CHECK_SUBJECTS}
    print(f"PASS: {len(documents)} discoveries; {len(r['assessment']['candidates'])} candidate assessments; {len(r['admitted']['documents'])} admissions; "
          f"{len(r['reviewers']['reviewers'])} registered reviewers; {sum('hold' in d for d in documents)} on hold; "
          f"{sum(c['status'] == 'open' for c in r['conflicts']['conflicts'])} open conflicts; "
          f"{sum(c['status'] == 'missing' for c in r['citations']['citations'])} cited orders not found, "
          f"{sum(c['status'] == 'not_searched' for c in r['citations']['citations'])} not yet searched for; "
          f"{sum(q['status'] == 'agreed' for q in r['questions']['questions'])} of {len(r['questions']['questions'])} test questions agreed")
    print(f"NOT CHECKED: {sum(i not in compared['conflicts'] for i in rules)} of {len(rules)} rules in force never compared for conflicts; "
          f"{sum(i not in compared['citations'] for i in rules)} never searched for cited orders. For these, no recorded conflict does not mean no conflict.")


if __name__ == "__main__":
    main()
