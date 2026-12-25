"""Extract delegated-power rows from DFPDS-style schedules into reviewable JSON.

Carries the schedule and sub-schedule across page breaks, and refuses to guess: anything that is
not a plain (authority, without-IFA, with-IFA) row is emitted with an explicit anomaly, never coerced.
The values column keeps the printed string. The unit comes from the printed "in Lakhs" header unless
the value itself shows another unit, because some rows under that header are years or percentages.
Output reproduces publisher text: keep it in staging unless reuse permission covers the source.
"""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re

import pdfplumber

SCHEDULE = re.compile(r"SCHEDULE\s*[\u2013-]\s*(\d+)")
SUB = re.compile(r"^\d{1,2}\.\d{1,2}$")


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
    return header_unit if re.fullmatch(r"\d+(\.\d+)?", v) else "unparsed"


def parse_page(tables, text, page, state):
    found = SCHEDULE.search(text)
    if found:
        number, unit = int(found[1]), "INR_lakh" if re.search(r"in Lakhs", text) else None
        if number == state["schedule"]:  # heading repeated on a continuation page
            state["unit"] = unit or state["unit"]
        else:
            state.update(schedule=number, sub=None, title=None, unit=unit)
    rows, notes = [], []
    for table in tables:
        for raw in table:
            cells = [clean(c) for c in raw]
            first = cells[0] or ""
            if first.replace(" ", "").lower().startswith("sub-"):
                continue
            if SUB.match(first):
                state.update(sub=first, title=cells[1])
                # Schedule 20 style: the sub-schedule row itself carries the values.
                if len(cells) < 4 or not any(cells[2:]):
                    continue
            elif len(cells) > 1 and all(c is None for c in cells[1:]):
                notes.append({"pdf_page": page, "schedule": state["schedule"], "after_sub_schedule": state["sub"], "text": first})
                continue
            row = {"schedule": state["schedule"], "sub_schedule": state["sub"], "sub_schedule_title": state["title"],
                   "authority": cells[1] if len(cells) > 1 else None, "pdf_page": page, "anomalies": []}
            if len(cells) == 4 and None not in cells[2:]:
                row["without_ifa"], row["with_ifa"] = cells[2], cells[3]
                if not cells[2] and not cells[3]:
                    row["anomalies"].append("heading_row_without_values")
            else:
                row["without_ifa"] = row["with_ifa"] = None
                row["merged_value"] = next((c for c in cells[2:] if c), None)
                row["anomalies"].append("ifa_columns_merged_in_source")
            row["units"] = {k: unit_of(row[k], state["unit"]) for k in ("without_ifa", "with_ifa")}
            row["anomalies"] += [f"{k}_{u}" for k, u in row["units"].items() if u in {"years", "percent", "unparsed"}]
            rows.append(row)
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


def summary(result):
    rows = result["rows"]
    canonical = json.dumps([[r["schedule"], r["sub_schedule"], r["authority"], r["without_ifa"], r["with_ifa"], r.get("merged_value")]
                            for r in rows], ensure_ascii=False, separators=(",", ":"))
    return {"source_sha256": result["source_sha256"], "pdf_pages": result["pdf_pages"], "row_count": len(rows),
            "schedules": sorted({r["schedule"] for r in rows}), "sub_schedule_count": len({r["sub_schedule"] for r in rows if r["sub_schedule"]}),
            "pages_without_ruled_table": result["pages_without_ruled_table"], "rows_sha256": hashlib.sha256(canonical.encode()).hexdigest(),
            "anomalies": [{"pdf_page": r["pdf_page"], "sub_schedule": r["sub_schedule"], "kinds": r["anomalies"]} for r in rows if r["anomalies"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--first", type=int, required=True)
    parser.add_argument("--last", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True, help="full rows; use a staging path")
    parser.add_argument("--summary", type=Path, help="counts, digest and anomalies only; safe to commit")
    args = parser.parse_args()
    result = extract(args.pdf, args.first, args.last)
    args.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    text = json.dumps(summary(result), indent=1) + "\n"
    if args.summary:
        args.summary.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
