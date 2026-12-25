"""Extract delegated-power rows from DFPDS-style schedules into reviewable JSON.

Refuses to guess. Anything that is not a plain (authority, without-IFA, with-IFA) row under a clearly
printed schedule number and unit is emitted with an explicit anomaly, never silently coerced:
- a schedule number is taken only from a line that is a heading and nothing else; other mentions are cross-references;
- a heading that starts part-way down a page takes effect only at the first sub-schedule carrying its number;
- the unit is the printed "(in Lakhs)" / "(in Crores)" declaration; a change inside a schedule, two
  declarations on a page, or a number with no declaration is flagged on every row it touches;
- where a sub-schedule row carries the amounts itself, its text is the subject, not the officer: the officer
  is read from the group heading above it, or left empty.
Full-width table notes and pages without a ruled table can hold powers and ceilings. They are returned as
notes and listed (page, position, digest; no publisher text) in the committed summary, because rows alone are not the rule.
Output reproduces publisher text: keep it in staging unless reuse permission covers the source.
"""
import argparse
import collections
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re

import pdfplumber

UNIT = r"\([^()]{0,12}?\bin\s+(lakh|crore|thousand)s?\s*\)"
HEADING = re.compile(r"\s*(?:ASP\s*-\s*\d{4}\s+)?SCHEDULE\s*[\u2013\u2014-]\s*(\d{1,2}[A-Z]?)\s*(?:\(\s*contd\.?\s*\)\s*)?(?:"
                     + UNIT + r"\s*)?", re.I)
MENTION = re.compile(r"\bSCHEDULE\s*[\u2013\u2014-]\s*\d")  # capitals only: may be a heading in an unknown layout
DECLARED = re.compile(UNIT, re.I)
STATED = re.compile(r"\b(?:figures|amounts?|values?|powers)\s+(?:are\s+|is\s+)?(?:given\s+|shown\s+)?in\s+(?:\u20b9\s*|rs\.?\s*|rupees\s+)?(?:in\s+)?(lakh|crore|thousand)s?\b", re.I)
SUB = re.compile(r"^(\d{1,2}[A-Z]?)\.\d{1,2}[A-Z]?$")
GROUP = re.compile(r"special fin(?:ancial)? powers of (.{3,90})", re.I)
AMOUNT = re.compile(r"\d[\d,.]*\s*(?:lakh|crore|%)|\u20b9\s*\d", re.I)
FLAGGED = {"years", "percent", "unparsed", "undeclared", "ambiguous"}


def clean(cell):
    return None if cell is None else re.sub(r"\s+", " ", cell).strip()


def unit_of(value, header_unit):
    v = (value or "").lower()
    if v in {"", "-"}:
        return None
    if "full power" in v:
        return "full_powers"
    if "year" in v:
        return "years"
    if "%" in v:
        return "percent"
    return (header_unit or "undeclared") if re.fullmatch(r"\d+(\.\d+)?", v) else "unparsed"


def page_headings(text):
    """Return (schedule or None, whether it opens the page, unit or None, page-level anomalies)."""
    lines = [line for line in text.splitlines() if line.strip()]
    found = [(n, m[1].upper()) for n, line in enumerate(lines) if (m := HEADING.fullmatch(line))]
    units = {f"INR_{u.lower()}" for u in DECLARED.findall(text) + STATED.findall(text)}
    flags = []
    if len(found) > 1:
        flags.append("several_schedule_headings_on_page")
    if any(MENTION.search(line) and not HEADING.fullmatch(line) for line in lines):
        flags.append("schedule_mentioned_but_not_as_heading")
    if len(units) > 1:
        flags.append("several_units_on_page")
    unit = "ambiguous" if len(units) > 1 else next(iter(units), None)
    number = found[0][1] if found else None
    return (int(number) if number and number.isdigit() else number), bool(found) and found[0][0] == 0, unit, flags


def parse_page(tables, text, page, state):
    number, opens_page, unit, page_flags = page_headings(text)
    pending = None

    def start(new):
        state.update(schedule=new, sub=None, title=None, unit=unit, unit_flag=None, group=None, context=None)

    if number is not None and number != state["schedule"]:
        if opens_page or state["schedule"] is None:
            start(number)
        else:  # part-way down: earlier rows on this page still belong to the previous schedule
            pending = number
            page_flags = page_flags + ["schedule_starts_part_way_down_page"]
    elif unit and unit != state["unit"]:
        state.update(unit=unit, unit_flag="unit_changed_within_schedule" if state["unit"] else None)
    rows, notes = [], []
    for table in tables:
        for raw in table:
            cells = [clean(c) for c in raw]
            first = cells[0] or ""
            if first.replace(" ", "").lower().startswith("sub-"):
                continue
            is_sub = SUB.match(first)
            if is_sub:
                if pending is not None and is_sub[1] == str(pending):
                    start(pending)
                    pending = None
                state.update(sub=first, title=cells[1], context=None)
                if len(cells) < 4 or not any(cells[2:]):
                    continue
            elif len(cells) > 1 and all(c is None for c in cells[1:]):
                notes.append({"pdf_page": page, "schedule": state["schedule"], "after_sub_schedule": state["sub"],
                              "kind": "table_note", "text": first})
                heading = GROUP.fullmatch(first)
                state["group"] = heading[1] if heading and not re.search(r"\d", first) else None
                continue
            flags = list(page_flags)
            row = {"schedule": state["schedule"], "sub_schedule": state["sub"], "sub_schedule_title": state["title"],
                   "authority": cells[1] if len(cells) > 1 else None, "pdf_page": page, "anomalies": flags}
            if is_sub:
                row["authority"] = state.get("group")
                flags.append("authority_from_group_heading" if row["authority"] else "authority_not_printed_in_row")
            elif state.get("context"):
                row["authority_context"] = state["context"]
                flags.append("authority_depends_on_heading_row")
            if state["schedule"] is None or state["sub"] is None:
                flags.append("no_schedule_or_sub_schedule")
            elif SUB.match(state["sub"])[1] != str(state["schedule"]):
                flags.append("sub_schedule_outside_schedule")
            if len(cells) == 4 and None not in cells[2:]:
                row["without_ifa"], row["with_ifa"] = cells[2], cells[3]
                if not cells[2] and not cells[3]:
                    flags.append("heading_row_without_values")
                    if (cells[1] or "").endswith(("-", ":", "\u2013")):
                        state["context"] = cells[1]
            else:
                row["without_ifa"] = row["with_ifa"] = None
                row["merged_value"] = next((c for c in cells[2:] if c), None)
                flags.append("ifa_columns_merged_in_source")
            row["units"] = {k: unit_of(row[k], state["unit"]) for k in ("without_ifa", "with_ifa")}
            if state.get("unit_flag") and any(str(u).startswith("INR_") for u in row["units"].values()):
                flags.append(state["unit_flag"])
            flags += [f"{k}_{u}" for k, u in row["units"].items() if u in FLAGGED]
            rows.append(row)
    if pending is not None:  # heading seen, but no sub-schedule of that number on this page
        start(pending)
    if not tables:
        notes.append({"pdf_page": page, "schedule": state["schedule"], "after_sub_schedule": state["sub"],
                      "kind": "page_without_ruled_table", "text": text})
    return rows, notes


def read_page(job):
    path, page = job
    with pdfplumber.open(path) as pdf:
        p = pdf.pages[page - 1]
        return p.extract_tables(), p.extract_text() or ""


def extract(path, first, last):
    with concurrent.futures.ProcessPoolExecutor() as pool:
        pages = list(pool.map(read_page, [(str(path), p) for p in range(first, last + 1)]))
    state = {"schedule": None, "sub": None, "title": None, "unit": None}
    rows, notes, empty = [], [], []
    for page, (tables, text) in enumerate(pages, first):
        if not tables:
            empty.append(page)
        r, n = parse_page(tables, text, page, state)
        rows += r
        notes += n
    return {"source_sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(), "pdf_pages": [first, last],
            "pages_without_ruled_table": empty, "rows": rows, "table_notes": notes}


# Pages whose columns were checked row by row. Elsewhere the same layout means other things: in the Medical
# schedules both columns can be "with IFA", and some Navy rows hold two values, so the output would be wrong.
CHECKED = {"4a3dc86f0c06b66c462dde2e3a64c1367e5e5ee09ab2d352608e191508dfeaa6": (20, 63)}  # DFPDS 2026, Army schedules


def refuse_unchecked(sha256, first, last):
    pages = CHECKED.get(sha256)
    if not pages or first < pages[0] or last > pages[1]:
        raise SystemExit(f"REFUSED: this tool is checked only for {CHECKED}. Its columns are wrong on other schedules.")


def summary(result):
    rows = result["rows"]
    canonical = json.dumps([[r["schedule"], r["sub_schedule"], r["authority"], r["without_ifa"], r["with_ifa"], r.get("merged_value")]
                            for r in rows], ensure_ascii=False, separators=(",", ":"))
    digest = lambda text: hashlib.sha256(re.sub(r"\s+", " ", text).strip().encode()).hexdigest()  # noqa: E731
    return {"source_sha256": result["source_sha256"], "pdf_pages": result["pdf_pages"], "row_count": len(rows),
            "schedules": sorted({r["schedule"] for r in rows}, key=lambda s: (int(re.match(r"\d+", str(s))[0]), str(s))), "sub_schedule_count": len({r["sub_schedule"] for r in rows if r["sub_schedule"]}),
            "pages_without_ruled_table": result["pages_without_ruled_table"], "rows_sha256": hashlib.sha256(canonical.encode()).hexdigest(),
            "anomaly_counts": dict(sorted(collections.Counter(k for r in rows for k in r["anomalies"]).items())),
            "notes_that_condition_the_rows": [
                {"pdf_page": n["pdf_page"], "schedule": n["schedule"], "after_sub_schedule": n["after_sub_schedule"], "kind": n["kind"],
                 "amounts_mentioned": len(AMOUNT.findall(n["text"])), "text_sha256": digest(n["text"])} for n in result["table_notes"]],
            "anomalies": [{"pdf_page": r["pdf_page"], "sub_schedule": r["sub_schedule"], "kinds": r["anomalies"]} for r in rows if r["anomalies"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--first", type=int, required=True)
    parser.add_argument("--last", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True, help="full rows; use a staging path")
    parser.add_argument("--summary", type=Path, help="counts, digest and anomalies only; safe to commit")
    args = parser.parse_args()
    refuse_unchecked(hashlib.sha256(args.pdf.read_bytes()).hexdigest(), args.first, args.last)
    result = extract(args.pdf, args.first, args.last)
    args.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    text = json.dumps(summary(result), indent=1) + "\n"
    if args.summary:
        args.summary.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
