# Independent assurance review of PR #2

- Reviewed: PR #2 at commit `597dda550d1238976112bb2cbc2b23cea04997b0`
- Date: 25 December 2026
- Reviewer: automated. This is **not** the independent human review that the admission gates require.

## Recommendation: CONDITIONAL PASS

| Decision | Recommendation |
|---|---|
| Merge PR #2 as a register of **unadmitted** candidates | **CONDITIONAL PASS**: after conditions 1 to 6 below |
| Admit any of the 25 Part A documents now | **FAIL**: none meets the project's own gates |

The files are authentic copies of what the issuers publish, and the page images are legible. The register admits nothing. The weaknesses are in the assurance around the files: a unit error that the latest extractor fix makes possible, review claims stronger than the evidence, some wrong classifications, and a validator that accepts entries it should refuse.

Nothing was merged, approved or admitted by this review.

### Conditions before merge

1. Make the extractor refuse or flag a unit that changes on a repeated heading, and add a test (finding 1).
2. Correct the Schedule 20 authority problem, or list it as a known trap in the evidence file (finding 2).
3. Correct the Part A heading, which says every page was compared with the OCR (finding 3).
4. Reclassify the expired 2021 clarification, and warn about the withdrawn GeM exceptions (findings 6 and 7).
5. Add Rule 149 to the GFR amendment checklist, and correct the dossier notes in findings 10 to 18.
6. Correct the statement that a page-count mismatch is rejected, or make the validator reject it (finding 8).

### Conditions before any admission

7. Strengthen the validator (finding 8) and run the tests automatically on every pull request.
8. Produce a verified text for each scanned document, with a recorded result for every page (findings 3 and 4).
9. Record the reuse decision for each file (finding 20) and the owner's decision on officials' personal details (finding 21).
10. Resolve the held documents in the table below.
11. A named human reviewer completes the review, and the owner approves.

## What was checked

| Check | Result |
|---|---|
| PR test suite | 25 of 25 pass |
| Register validator | PASS: 152 discoveries, 180 assessments, 0 admissions |
| 37 files downloaded again from the issuers (all 25 Part A, 8 Part B, 4 MoD) | All match the recorded SHA-256 |
| Part A page images | All 77 pages read as images and compared with OCR output; the PR's own OCR tool was also rerun on all 77 |
| Extractor regression test | Reproduced: it fails with the previous extractor and passes with the fix |
| DFPDS 2026 Army schedules, old and new extractor | Identical output: 435 rows, same digest as the committed evidence |
| DFPDS value pairs, separate `pdftotext` parse | Agree for every row the parse could read; the 10 it could not were checked on the page images and agree |
| DoE circulars list, all 207 entries | No later amendment to a Part A document found, except the global tender points in finding 14 |
| Adverse probes | [Script](pr2-review/probes.py) and [output](pr2-review/probes-output.txt) |

## The latest extractor correction

The correction does what it claims. When a schedule heading repeats on a continuation page, the sub-schedule now carries over. With only the extractor put back to commit `02520ee`, exactly one test fails, `test_repeated_heading_keeps_sub_schedule_and_new_schedule_resets_it`, with `(None, None) != ('9.1', 'INR_lakh')`.

Two limits apply:

- The current DFPDS file never exercises the fix. No schedule heading repeats there, so only the invented test covers it.
- The fix creates a new failure, described next.

## High-severity findings

**1. The fix can mislabel crore as lakh, a hundredfold error, with no warning.** If a continuation page repeats the heading with a new unit, such as "SCHEDULE – 9 (Contd.) (Rs in Crores)", the new code keeps `INR_lakh`. The old code returned no unit. This contradicts the tool's promise not to guess. No crore heading of this kind was found in the current DFPDS, so today's 435 rows are unaffected. The probes also show other silent errors: a second schedule starting halfway down a page takes the rows above it, and heading "9A" is read as 9.

**2. Schedule 20 has the wrong authority.** On DFPDS PDF page 52, the officer is named in the heading row. The extractor instead puts the accounting head ("Major Head…, Minor Head…") in the `authority` field for 20.1, 20.2 and 20.3, with no anomaly. Further powers and ceilings on that page exist only in the notes. The committed evidence file leaves out the extracted notes, although the dossier says it shows the "multipliers in notes" trap. The report's claim that the values agree is true, but it does not cover who holds each power.

**3. "Every page was compared with the OCR" is not true for 6 of the 25 documents (13 of 77 pages).** The dossier's own entries say "read from the image only" for multiyear performance security, arbitration, award details, PPI, the Works amendment and GeM 2020-01. No Part A document has a per-page result in `registry/evidence`, although `ACQUISITION.md` section 3 requires recorded results.

**4. No Part A document can pass the gates now.** All 25 have a pending rights status, so the validator refuses all 25. With rights confirmed, 24 pass and QCBS still fails on currency. In addition, 21 have no text layer, and the other 4 carry unverified issuer OCR. The dossier calls them "ready for independent review" without telling the reviewer that a verified text is still needed.

**5. Rule 149 is missing from the GFR amendment checklist.** The 10.07.2024 OM changes the GeM thresholds at S.No. 5, pages 3 and 4: Rs 25,000 becomes Rs 50,000, and Rs 5,00,000 becomes Rs 10,00,000. This is probably the most used change for GeM buying. A reviewer who follows the checklist would not be directed to it.

**6. An expired document is classed as governing.** `doe-rule144xi-clar-2021-06` is `governing` / `unverified`, and its status is left as an open question. Its page only extends a Covid medical-supplies exemption to 31.10.2021. It should be historical and expired.

**7. Withdrawn GeM exceptions are proposed as governing.** The January 2020 OM (para 6) allows a screenshot route, and the October 2020 OM allows an urgency exception. The 11.06.2021 OM requires the GeMAR&PTS ID "in all cases of procurement outside GeM". The dossier says only "As above" for it. A search tool could therefore return an exception that no longer applies. The 27.08.2020 OM in the same series is still missing.

**8. The validator accepts entries it should refuse.** All of these were accepted:

- reviewer named "Gemini", "Copilot" or "AI assistant"
- no proposer, or the same person as proposer and reviewer in different letter case
- page count of 999, although `ACQUISITION.md` section 6 says a mismatch is rejected
- grade A+ for a scan
- review dates in 2001 and 2099
- an unrelated rights link
- rights status "unknown" or "denied_by_publisher"

It also wrongly rejects a human called "Priya Talbot", because the name contains "bot". Rights should be checked against a list of allowed values. Reviewers should be checked against a list of named people.

**9. The cross-check tool misses changes of meaning.** It counts tokens and ignores their position. It reported no difference for swapped table rows, "Sixty Lakhs" changed to "Thirty Lakhs", "cannot" changed to "can", a moved "not", "neither/nor" changed to "either/or", and "or" changed to "and". The GFR amendment writes amounts in words, so this matters here. A "confirmed" result means the numerals and selected words match, not that the tables or conditions do.

## Medium-severity findings

**10. Abnormally Low Bids.** The dossier reports only the lost "not" on page 2. The issuer's text layer also loses the "30" in "more than 30 per cent below" and clips words in the same column. The DPM 2025 volumes contain no matching provision, so the dossier should say how the OM applies to defence cases.

**11. QCBS.** The dossier says to check "Weights and value limits". The OM contains no weights: it sets the Rs 10 crore boundary and the Quality Oriented Procurement procedure. It is not linked to `doe-project-management-2021`, which it clarifies. Para 4.3.2 of the 2025 Non-Consultancy Manual now covers the same ground, which helps settle its currency.

**12. Debarment.** The handwritten signature date appears to read 08/6/26, while the typed date is 08.05.2026. The companion OMs appear to read 08/5/26. This is not recorded and needs confirmation. Pages 3 to 9 also reprint paragraphs that pages 1 and 2 replace, and the dossier does not warn about that.

**13. Performance security, 2024.** The dossier gives 3 to 5 per cent without its scope. That range covers goods, consultancy and non-consultancy. Para 4 keeps combined security and retention for works at 3 to 10 per cent. The OM expressly supersedes one dated 29.12.2023, which has no register entry. The recorded link to `doe-perf-security-2023-04` is an inference.

**14. Global tenders.** The dossier omits the words "or such limit as may be prescribed". It has no links to later instructions, including the consolidated instructions of 03.08.2021 and later relaxations.

**15. MSE and Make in India.** The dossier flags the 50 per cent reading but not the real difficulty. The body wording can be read as giving 12, while the annexure's worked example gives 19. The OM also cites versions of both parent orders that have since been amended, with no links recorded.

**16. Project management amendment.** The dossier mentions only an OCR quibble. It omits the 31.03.2027 end date for the IIT/IISc provision and the deletion of para 15.2.3(vi).

**17. Incomplete or inaccurate notes.**

- Wages: omits the page 3 deadlines, direct payment and blacklisting.
- Arbitration: omits the approval exception in para 7(iii), and para 8.
- Force majeure: says "contractor not in default"; the page says "the parties to the contract".

**18. Wrong reference number.** `doe-rule144xi-2021-02` is registered as F.12/1/2021-PPD(pt.), copied from the DoE list. The document itself reads F.18/37/2020-PPD.

**19. Coverage of the DoE list is not disclosed.** By web address, 129 of its 207 entries have no register match. Many are duplicates, training notices or obsolete items, but the gap register should say so. Entries to consider include emergency purchases (07.05.2021), bid security (12.11.2020), Push Button Procurement (06.09.2022 and 11.01.2023) and the Rule 152 and 153 amendments.

**20. Redistribution.** The DoE position is sound: its live policy allows free reproduction that is accurate, not misleading and prominently acknowledged, and it excludes third-party material. The per-file check and the acknowledgement text are not recorded. For MoD documents, permission to use rests only on the owner's statement about government agencies, while the README describes an independent research project. I could not read the MoD policy page from here. Keeping MoD files out of the public corpus is right.

**21. Personal details.** The README says no personal data is admitted. The Part A OMs contain officials' names, signatures, telephone numbers and email addresses. The owner needs to decide on publication or redaction.

**22. Reproducibility.** `pdfplumber` is required but not declared. Without it, the tool tests fail to import. There is no automated test run on pull requests, so nothing enforces the checks.

## The 25 Part A documents

All 25 match their recorded SHA-256 and are legible. "Review" means suitable for human review once verified text and the reuse decision exist. "Correct" means the dossier note needs correcting first. "Hold" means do not propose for admission until the point is resolved.

| # | Document | Pages | Disposition | Reason |
|---|---|---|---|---|
| 1 | `doe-alb-2026-11` | 3 | Correct | Further text-layer losses; state how it applies to defence (10) |
| 2 | `doe-gfr151-2026-05` | 4 | Review | The consolidated GFR page 35 still prints the old rule, as the dossier says |
| 3 | `doe-debarment-2026-05` | 9 | **Hold** | Signature date; replaced paragraphs reprinted (12) |
| 4 | `doe-force-majeure-2026-04` | 2 | Correct | "Parties", not "contractor" (17) |
| 5 | `doe-gfr-amend-2024-07` | 10 | Correct | Rule 149 missing; amounts in words need checking by eye (5, 9) |
| 6 | `doe-perf-security-2024-01` | 2 | Correct | Scope and works exception missing (13) |
| 7 | `doe-perf-security-multiyear-2023-05` | 1 | Review | OCR comparison was not done in the PR (3) |
| 8 | `doe-rule144xi-order4` | 14 | Review | No error found in the dossier note |
| 9 | `doe-rule144xi-amend-2023-02` | 1 | Review | No error found |
| 10 | `doe-qcbs-2023-11` | 2 | **Hold** | Currency unverified; dossier note wrong (11) |
| 11 | `doe-mse-mii-concurrent-2023-05` | 4 | **Hold** | Body and example can differ; parent orders since amended (15) |
| 12 | `doe-arbitration-mediation-2024-06` | 6 | Correct | Exceptions missing; OCR comparison not done in the PR (3, 17) |
| 13 | `doe-rule227a-2021` | 1 | Review | No error found |
| 14 | `doe-gte-rule-2020-05` | 2 | **Hold** | Later instructions not linked (14) |
| 15 | `doe-epbg-2022-08` | 1 | Review | No error found |
| 16 | `doe-bid-security-return-2022-04` | 1 | Review | No error found |
| 17 | `doe-surety-bonds-2022-02` | 1 | Review | No error found |
| 18 | `doe-award-details-2023-10` | 2 | Review | OCR comparison was not done in the PR (3) |
| 19 | `doe-ppi-2026-07` | 1 | Review | OCR comparison was not done in the PR (3) |
| 20 | `doe-works-amend-2026-06` | 1 | Review | OCR comparison was not done in the PR (3) |
| 21 | `doe-wages-2026-05` | 3 | Correct | Page 3 obligations missing (17) |
| 22 | `doe-project-management-amendment-2024` | 2 | Correct | End date and deletion missing (16) |
| 23 | `doe-gem-outside-2020-01` | 2 | **Hold** | Withdrawn exception shown as governing (7) |
| 24 | `doe-gem-outside-2020-10` | 1 | **Hold** | Withdrawn exception shown as governing (7) |
| 25 | `doe-gem-outside-2021-06` | 1 | Correct | Say that it ends the earlier exceptions (7) |

Totals: 11 review, 8 correct, 6 hold.

## Limits of this review

- The PR was prepared by an AI tool from the same model family as this reviewer. The two could share the same mistakes. This review does not replace the human reviewer.
- Beyond Part A, reading was selective. The GFR, the DoE manuals, DPM, DFPM and the rest of DFPDS were not read in full.
- The DFPDS check covers values on each page. The authority for all 435 rows was not checked, and finding 2 shows that this matters.
- "No later amendment" means none was found on the DoE list. It does not prove that none exists.
- Extractor failures in finding 1 use invented input, not text from the current DFPDS.
- Reading a handwritten date from a scan is uncertain, so finding 12 is a question, not a conclusion.

## Repeat the checks

From a checkout of the PR, with `pdfplumber` installed:

```
python3 -m unittest discover -s tests
python3 tools/validate_register.py
```

From this branch: `python3 reports/pr2-review/probes.py PATH_TO_PR_CHECKOUT`
