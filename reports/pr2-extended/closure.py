"""Citation closure: are the orders that the core rulebooks rely on in the register?
Usage: closure.py DISCOVERY.json NAME=TEXTFILE ...   (text from: pdftotext -layout FILE.pdf)
Prints dates/file numbers and page numbers only, never source text."""
import json, re, sys
MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
TARGETS = [  # (label, issue date)
 ("GFR Rule 152 amendment", "2017-07-26"), ("F.6/1/2018-PPD (GeM)", "2018-01-19"),
 ("F.10/2/2019-PPD(Pt.) (Rule 153)", "2020-02-17"), ("14(37)/2015-E.IIA", "2024-07-12"),
 ("1(10)/E.IIA/2015", "2017-07-31"), ("8(5)/2020-E.IIA", "2020-10-09"),
 ("8(1)/2021-E.IIA", "2021-09-03"), ("8(18)/2021/E.II.A", "2022-05-06"), ("8(18)/2021/E.II.A (2nd)", "2022-07-20"),
 ("TA-2-03001", "2024-01-18"), ("GTE clarification", "2020-10-29"), ("GTE", "2021-03-12"), ("GTE", "2021-07-27"),
 ("GTE", "2022-04-01"), ("GTE", "2022-08-29"), ("GTE", "2023-03-23"), ("GTE", "2024-06-07"), ("GTE", "2024-06-28"),
 ("Cabinet Secretariat GTE", "2022-05-02"), ("GeM push-button", "2022-09-06"), ("GeM push-button", "2023-01-11"),
 ("F.6/15/2018-PPD", "2020-02-05"), ("MSE classification S.O. 4926(E)", "2022-10-18"), ("Udyam S.O. 2119(E)", "2020-06-26"),
 ("DPIIT MII OM", "2021-03-04"), ("DPIIT MII OM", "2019-06-20"), ("CVC Integrity Pact SOP", "2021-06-03"), ("CVC Integrity Pact SOP", "2023-06-14"),
 ("Startup relaxations", "2016-09-20"), ("Prepaid meters advance", "2021-07-29"), ("Consultancy turnover", "2020-07-13"),
 ("e-publishing", "2011-11-30"), ("ESM / DGR", "2012-07-09"), ("ESM / DGR", "2021-05-13")]
def dates(t):
    for m in re.finditer(r"(?<![\d/])(\d{1,2})[./-](\d{1,2})[./-](\d{4})", t):
        if 1 <= int(m[2]) <= 12 and 1 <= int(m[1]) <= 31: yield f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    for m in re.finditer(r"(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:day of\s*)?([A-Z][a-z]{2})[a-z]*\.?,?\s*(\d{4})", t):
        if m[2].lower() in MON: yield f"{m[3]}-{MON[m[2].lower()]:02d}-{int(m[1]):02d}"
    for m in re.finditer(r"([A-Z][a-z]{2})[a-z]*\.?\s*(\d{1,2})\s*(?:st|nd|rd|th)?,?\s*(\d{4})", t):
        if m[1].lower() in MON and 1 <= int(m[2]) <= 31: yield f"{m[3]}-{MON[m[1].lower()]:02d}-{int(m[2]):02d}"
docs = json.load(open(sys.argv[1]))["documents"]
reg = {}
for d in docs: reg.setdefault(d.get("issue_date"), []).append(d["id"])
seen = {}
for a in sys.argv[2:]:
    n, f = a.split("=", 1)
    for i, p in enumerate(open(f, errors="replace").read().split("\f"), 1):
        for x in set(dates(p)): seen.setdefault(x, {}).setdefault(n, []).append(i)
for l, d in TARGETS:
    print(f"{d} | {l} | register: {', '.join(reg.get(d, [])) or 'NONE'} | cited: " + ("; ".join(f"{n} p{','.join(map(str, q[:5]))}" for n, q in seen.get(d, {}).items()) or "not found by date"))
