"""Work out, from the registers alone, what stops each document at each proposed release level.

R1 reference: R1 link = title, version and source link. R1 copy = the original file.
R2 search:    page-linked extracted text, for finding things only.
R3 assured:   wording a named person has verified, with its amendments and conflicts settled.

An empty blocker list means "no blocker known to the registers". It is never an approval: only the
project owner releases, and only entries in registry/admitted.json are released.

python3 tools/readiness.py --write     regenerate registry/readiness.json and registry/readiness.md
python3 tools/readiness.py --check     fail if they are out of date
"""
import argparse
import collections
import json
import sys

from validate_register import MUST_MARK, REGISTERS, RIGHTS_ADMISSIBLE, ROOT, current_file, load, need, validate

LEVELS = ("R1_link", "R1_copy", "R2_search", "R3_assured")
RULES = {"governing", "operational"}


def assess(d, files, rights, conflicts, missing, by_id, checked):
    staged = files.get(d["id"], [])
    latest = current_file(staged)
    link, copy, search, assured = [], [], [], []
    if not d["candidates"]:
        link.append("no source address")
    elif not latest:
        link.append("address never opened from here")
    if not latest:
        copy.append("no file held")
    if d["rights_status"] not in RIGHTS_ADMISSIBLE:
        copy.append("use only: never published" if d["rights_status"].startswith("use_only") else "reuse not confirmed")
    if latest and rights.get((d["id"], latest["sha256"])) != "approved":
        copy.append("no approved rights and personal-details review for this file")
    if d.get("restriction_marking"):
        copy.append("carries a restriction marking")
    if latest and latest.get("source_type") not in {"issuer", "issuer_related"}:
        copy.append("held from a mirror, not the issuer")
    search += copy
    if latest and latest.get("page_origin") != "digital":
        search.append(f"{latest.get('page_origin')} file: text is wholly or partly OCR and must be labelled so")
    assured += [b for b in search if not b.endswith("must be labelled so")]
    if latest and latest.get("page_origin") != "digital":
        assured.append("text not verified by a person")
    if "hold" in d:
        assured.append(f"on hold: {d['hold']}")
    if d["currency_status"] == "unverified":
        assured.append("currency unverified")
    if d["currency_status"] == "not_yet_in_force":
        assured.append(f"not in force until {d['effective_date']}")
    if d["classification"] in RULES and d.get("effective_basis") != "stated_in_document":
        assured.append("start date to be confirmed by a person")
    assured += [f"open conflict: {c}" for c in sorted(conflicts.get(d["id"], []))]
    assured += [f"cites an order not held or explained: {c}" for c in missing.get(d["id"], [])]
    for subject, label in (("conflicts", "never compared with other sources for conflicts"), ("citations", "never searched for cited orders")):
        if d["classification"] in RULES and latest and (d["id"], latest["sha256"], subject) not in checked:
            assured.append(label)
    assured += [f"contains a provision that has ended: {e['reference']} ({e['ended']})" for e in d.get("ended_provisions", [])]
    later = [r["id"] for r in d.get("relations", []) if r["type"] in MUST_MARK and by_id[r["id"]]["status"] != "admitted"]
    if later and d["classification"] in RULES:
        assured.append("amendments not yet admitted or marked: " + ", ".join(sorted(later)))
    assured.append("no independent human review")
    return dict(zip(LEVELS, (link, copy, search, assured)))


def inventory(registers):
    discovery, assessment, admitted, _, review, conflicts, citations, _, checks = registers
    by_id = {d["id"]: d for d in discovery["documents"]}
    files, open_conflicts, missing = collections.defaultdict(list), collections.defaultdict(set), collections.defaultdict(list)
    for c in assessment["candidates"]:
        if c["status"] == "staged":
            files[c["document_id"]].append(c)
    for c in conflicts["conflicts"]:
        if c["status"] == "open":
            for p in c["positions"]:
                open_conflicts[p["document_id"]].add(c["id"])
    for c in citations["citations"]:
        if c["status"] in {"missing", "not_searched"} and not c.get("accepted_by"):
            missing[c["document_id"]].append(c["cited"])
    rights = {(r["document_id"], r["sha256"]): r["decision"] for r in review["documents"]}
    checked = {(c["document_id"], c["sha256"], c["subject"]) for c in checks["checks"]}
    rows = []
    for d in sorted(by_id.values(), key=lambda d: (d["priority"], d["id"])):
        latest = current_file(files.get(d["id"])) or {}
        rows.append({"document_id": d["id"], "priority": d["priority"], "classification": d["classification"], "currency_status": d["currency_status"],
                     "applicability": d["applicability"], "category": d["category"], "sha256": latest.get("sha256"), "pages": latest.get("pdf_pages"),
                     "page_origin": latest.get("page_origin"), "blockers": assess(d, files, rights, open_conflicts, missing, by_id, checked)})
    return {"schema_version": 1, "note": "Generated by tools/readiness.py. Proposal only: nothing here is admitted or released.",
            "documents": rows}


def check_coverage(coverage, discovery, conflicts, rows):
    """Refuse a topic map that names unknown or replaced documents, hides a gap, or leaves out a current rule or an open conflict."""
    by_id, held, seen, ids = {d["id"]: d for d in discovery["documents"]}, {r["document_id"] for r in rows if r["sha256"]}, set(), set()
    listed, waiting = set(), {c["id"] for c in conflicts["conflicts"] if c["status"] == "open"}
    need = lambda ok, message: ok or sys.exit(f"FAIL: coverage: {message}")
    for t in coverage["topics"]:
        need(t["id"] not in ids, f"{t['id']}: listed twice")
        ids.add(t["id"])
        need(t["priority"] in {0, 1, 2} and t["topic"].strip() and t["main"], f"{t['id']}: needs a priority from 0 to 2, a topic and a main document")
        names = t["main"] + t["other"]
        need(len(names) == len(set(names)), f"{t['id']}: a document is listed twice")
        for i in names:
            need(i in by_id, f"{t['id']}: {i} is not registered")
            need(i not in t["main"] or by_id[i]["currency_status"] not in {"superseded", "expired"}, f"{t['id']}: {i} has been replaced or has ended")
        need(t["gap"] is None or t["gap"].strip(), f"{t['id']}: empty gap")
        need(t["gap"] or all(i in held for i in t["main"]), f"{t['id']}: a main document is not held, so the gap must be stated")
        need(set(t["conflicts"]) <= waiting, f"{t['id']}: names a conflict that is not open")
        seen, listed = seen | set(names), listed | set(t["conflicts"])
    left = [d["id"] for d in discovery["documents"] if d["classification"] in RULES and d["currency_status"] not in {"superseded", "expired"} and d["id"] not in seen]
    need(not left, "rules in force under no topic: " + ", ".join(sorted(left)))
    need(listed == waiting, "open conflicts under no topic: " + ", ".join(sorted(waiting - listed)))


def coverage_table(coverage, rows):
    by_id = {r["document_id"]: r for r in rows}
    out = ["## Coverage by buying question", "", "From `registry/coverage.json`. *Main* documents are the ones to read first. **Held is not verified**: no topic is ready to answer from until a named person has checked its main documents.", "",
           "| Priority | Question | Main documents held | Main documents compared for conflicts | Open conflicts | Known gap |", "|---:|---|---:|---:|---:|---|"]
    for t in sorted(coverage["topics"], key=lambda t: t["priority"]):
        compared = sum(bool(by_id[i]["sha256"]) and "never compared with other sources for conflicts" not in by_id[i]["blockers"]["R3_assured"] for i in t["main"] if by_id[i]["classification"] in RULES)
        rules = sum(by_id[i]["classification"] in RULES for i in t["main"])
        out.append(f"| {t['priority']} | {t['topic']} | {sum(bool(by_id[i]['sha256']) for i in t['main'])} of {len(t['main'])} | {f'{compared} of {rules}' if rules else 'not a rule'} | {len(t['conflicts']) or ('none recorded' if compared == rules else 'not known')} | {t['gap'] or '-'} |")
    return out + [""]


def table(data, coverage):
    rows, out = data["documents"], []
    clear = {level: sum(not r["blockers"][level] for r in rows) for level in LEVELS}
    out += ["# Readiness by release level", "", "Generated by `tools/readiness.py` from the registers. **A proposal, not an approval. Nothing is released.**", "",
            "| Level | Meaning | Documents with no known blocker |", "|---|---|---:|",
            f"| R1, link | Title, version and source link only | {clear['R1_link']} of {len(rows)} |",
            f"| R1, copy | The original file | {clear['R1_copy']} |",
            f"| R2, search | Page-linked text, for finding only | {clear['R2_search']} |",
            f"| R3, assured | Wording verified by a named person | {clear['R3_assured']} |", "", "## What blocks the higher levels", "",
            "| Blocker | R1 copy | R2 search | R3 assured |", "|---|---:|---:|---:|"]
    short = lambda b: b.split(":")[0] if b.startswith(("on hold", "open conflict", "cites an", "contains a", "amendments not", "use only")) else ("not in force yet" if b.startswith("not in force") else ("text is wholly or partly OCR (label needed)" if b.endswith("labelled so") else b))
    tally = {level: collections.Counter(k for r in rows for k in {short(b) for b in r["blockers"][level]}) for level in LEVELS}
    for name in sorted(set().union(*(tally[x] for x in LEVELS[1:])), key=lambda n: (-tally["R3_assured"][n], n)):
        out.append(f"| {name[0].upper() + name[1:]} | {tally['R1_copy'][name] or '-'} | {tally['R2_search'][name] or '-'} | {tally['R3_assured'][name] or '-'} |")
    out += [""] + coverage_table(coverage, rows)
    out += ["## Coverage by priority and subject", "", "| Priority | Subject | Registered | File held | Rules in force or claimed current | Link not openable from here |", "|---:|---|---:|---:|---:|---:|"]
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r["priority"], r["category"]].append(r)
    for (p, c), g in sorted(groups.items()):
        out.append(f"| {p} | {c} | {len(g)} | {sum(bool(r['sha256']) for r in g)} | {sum(r['classification'] in RULES for r in g)} | {sum(bool(r['blockers']['R1_link']) for r in g)} |")
    return "\n".join(out) + "\n"


def conflict_list(register, documents):
    """The conflicts in a form a person can read and rule on, the most pressing first."""
    titles = {d["id"]: d["title"] for d in documents}
    rows = {c["id"]: c for c in register["conflicts"]}
    first = register.get("rule_first", [])
    need(len(first) == len(set(first)) and set(first) <= set(rows), "conflicts: rule_first names an unknown or repeated conflict")
    still = [c for c in register["conflicts"] if c["status"] == "open"]
    out = ["# Conflicts for a ruling", "", "Generated by `tools/readiness.py` from `registry/conflicts.json`. "
           "**Machine findings, not legal advice. Nobody has ruled on any of them unless it says so.** The wording is a summary: read the page before deciding.", "",
           f"{len(still)} open, {len(rows) - len(still)} settled. The first {len(first)} are those most likely to change what a buyer does; that order is the automated assessor's opinion."]
    if register.get("while_waiting"):
        w = register["while_waiting"]
        out += ["", "## Until there is a ruling", "", f"{w['says']} Source: `{w['document_id']}`, PDF p {w['pdf_page']}."]
    for heading, ids in (("Rule on these first", first), ("The rest", [i for i in rows if i not in first])):
        out += ["", f"## {heading}"]
        for i in ids:
            c = rows[i]
            out += ["", f"### {c['question']}", "", f"`{i}`, {c['status']}" + (f". Ruling: {c['resolution']} ({c['resolved_by']}, {c['resolved_on']})" if c["status"] == "resolved" else ""), ""]
            out += [f"- **{titles[p['document_id']]}** (`{p['document_id']}`), PDF p {p['pdf_page']}: {p['says']}" for p in c["positions"]]
            out += ["", f"Why it matters: {c['effect']}", "", f"Ask: {c['refer_to']}"]
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    registers = [load(n) for n in REGISTERS]
    validate(*registers)
    data = inventory(registers)
    coverage = load("coverage")
    check_coverage(coverage, registers[0], registers[5], data["documents"])
    outputs = {"registry/readiness.json": json.dumps(data, indent=1, ensure_ascii=False) + "\n", "registry/readiness.md": table(data, coverage),
               "registry/conflicts.md": conflict_list(registers[5], registers[0]["documents"])}
    for name, text in outputs.items():
        if args.write:
            (ROOT / name).write_text(text)
        elif not (ROOT / name).is_file() or (ROOT / name).read_text() != text:
            sys.exit(f"FAIL: {name} is out of date; run python3 tools/readiness.py --write")
    print("PASS: readiness inventory " + ("written" if args.write else "is up to date"))


if __name__ == "__main__":
    main()
