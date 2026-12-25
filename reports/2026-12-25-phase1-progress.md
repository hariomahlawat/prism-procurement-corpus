# Phase 1 progress report, 25 December 2026

For independent review. Updated the same day after [independent assurance](https://github.com/hariomahlawat/prism-procurement-corpus/blob/claude/youthful-hopper-4ti4i1/reports/2026-12-25-pr2-independent-assurance-review.md); each finding is answered in the [closure matrix](2026-12-25-pr2-closure-matrix.md). Scope: [Issue 1](https://github.com/hariomahlawat/prism-procurement-corpus/issues/1). Priority: revenue procurement for the **Indian Army**.

## Result

- The register has grown from 35 to **199 documents**. A PDF is held and checked by machine for **159** of them.
- **19 documents are proposed for human review**, and 6 more are on hold until a named point is settled. Another 8 large ones need a fuller review. See the [dossier](../registry/dossier.md). None is ready to admit: each still needs verified text, a rights decision and a registered human reviewer.
- **Nothing is admitted.**
- **The core Army manuals are held and checked, but not uploaded.** The project owner states that government agencies may use DPM 2025, DFPDS 2026 and DFPM 2026. They are for use only and will not be redistributed.
- **New from the Defence Accounts Department:** DPM 2009, DFPDS 2016, the Defence Account Code 2014 and an old Army IFA manual, from the CDA Guwahati site. All are historical.
- **The largest gap is still CGDA**: the current audit and accounts codes, the financial advice circulars, and whatever replaced the IFA Manual 2020, which CGDA lists as withdrawn. cgda.nic.in refused every connection from here.

## Findings that affect meaning

1. **Abnormally Low Bids OM, 09.11.2026.** The text inside DoE's own PDF drops the word "not" from "not more than 30 per cent below". Anyone searching or copying that text gets the opposite rule.
2. **GFR consolidation to 31.01.2026.** It still prints the old Rule 151 on debarment. Rule 151 was replaced on 08.05.2026 and Rule 310 was amended on 05.05.2026.
3. **DPM 2025 transition.** The signed issue order is an image that text search cannot see. It keeps RFPs issued up to 31 October 2025 under DPM 2009, so DPM 2009 is still needed.
4. **DPM 2025 QCBS formulas** (Vol. I, p 130). The 70:30 formula, with its 0.7 and 0.3 weights, is missing from the PDF text.
5. **Performance security.** DoE set 3 to 5 per cent on 01.01.2024. DPM 2025 says 3 to 10 per cent. This is a question for a reviewer, not an extraction error.
6. **MSE and Make in India OM, 18.05.2023.** OCR read "50%" as "30%" in one of two passes.
7. **DFPDS 2026, Army schedules.** All 44 schedule pages were compared by eye with the extracted tables, 435 rows, and the values agree. Every cell was then read again by OCR. Some rows still mislead if read alone: in Schedule 20 the officer is printed only in a heading, and the powers of the VCOAS and the annual ceilings are only in notes; a few values are years or percentages, not lakh; some ceilings are in crore while the table is in lakh; and some multipliers appear only in notes.
8. **Goods Manual 2024.** Footnote numbers run into years in the PDF text ("2012" and note 142 become "2012142").
9. **Buying outside GeM.** Exceptions given in 2020 (screenshots, urgency, no internet) ended on 11.06.2021. The 2020 OMs still read as if they applied.
10. **Higher limits for scientific ministries.** Three OMs raise GFR and GeM limits for named bodies, including DRDO. GeM direct purchase is Rs 1,00,000 for them and Rs 50,000 for the Army. The higher figure must not be quoted for an Army case.

## Counts

All figures are actual, produced by `python3 tools/summarise.py` from the registers, unless marked otherwise.

| Measure | Count |
|---|---:|
| Documents registered | 199 (35 before) |
| Documents with a PDF held | 159 |
| Documents without a PDF | 40 |
| Candidate addresses registered, all tried | 208 |
| Download attempts, including retries | 227 |
| Successful / failed attempts | 183 / 44 |
| Addresses that never worked | 39 |
| Different files held | 161 (8,764 pages) |
| Files found identical at more than one address | 8 |
| Proposed for review | 27 (19 page-checked, 8 large) |
| On hold | 11 |
| Independently verified admissions | **0** |

### Coverage

| Subject | Registered | PDF held |
|---|---:|---:|
| Defence manuals and orders | 12 | 4 |
| Financial powers | 5 | 3 |
| Finance Ministry rules, manuals and OMs | 121 | 119 |
| Purchase preference (Make in India, MSE) | 16 | 12 |
| Audit, accounts, IFA, CVC, CAG | 32 | 16 |
| GeM | 7 | 1 |
| ICT | 3 | 3 |
| Comparative and reference | 3 | 1 |

By reach: 32 documents apply directly to the Army (18 held), 10 reach it through MoD or CGDA (none held), and 149 bind all central ministries, including MoD (135 held).

There is no estimate of how many relevant documents exist in total. MoD's lists could not be read in full, so completeness is unknown.

## Checks run

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests` | `Ran 43 tests ... OK` |
| `python3 tools/validate_register.py` | `PASS: 199 discoveries; 227 candidate assessments; 0 admissions; 0 registered reviewers; 11 on hold` |
| Earlier assessment rows unchanged | Yes, checked against `main` (13 rows) and commit `597dda5` (180 rows) |
| Original files downloaded again | Every file that could be fetched has the same SHA-256 as before |

Numbers and meaning-bearing words (not, except, shall, lakh and similar) in the PDF text were compared, in order, with a separate OCR reading. This is stricter than the first run, which ignored order. An unconfirmed item means "look", not "wrong".

| Document | Pages | Numbers confirmed | Words confirmed |
|---|---:|---:|---:|
| DPM 2025 Vol. I | 295 | 3,492 of 3,643 | 8,888 of 8,905 |
| DPM 2025 Vol. II | 222 | 2,740 of 3,039 | 6,738 of 6,952 |
| GFR consolidation | 175 | 2,571 of 2,754 | 7,499 of 7,699 |
| Goods Manual 2024 | 392 | 7,229 of 7,737 | 17,193 of 17,362 |
| DFPDS 2026, whole file | 238 | 5,887 of 5,960 | 3,619 of 3,634 |
| DFPM 2026 | 94 | 2,346 of 2,375 | 984 of 985 |
| DFPR 2024 | 140 | 1,602 of 2,053 | 3,004 of 3,240 |
| Make in India order 2024 (a scan) | 10 | 148 of 155 | 442 of 442 |

DFPR is low mainly because 12 pages are printed sideways and boxed page numbers were missed. In the first run, after rotating those 12 pages, every rupee and percentage limit was confirmed. Two-column pages in the GFR also score lower, because the two readings take the columns in a different order. Details: [`registry/evidence/`](../registry/evidence/).

**Not checked by eye:** most pages of the large manuals. In DPM Vol. I, all six pages with a word difference were opened; the only real omission is page 4, the signed order, which is an image. In DPM Vol. II, the GFR, the Goods Manual, DFPR and the rest of DFPDS, only the pages listed in the evidence file were opened. The Consultancy, Non-Consultancy and Works manuals had machine checks only.

## Addresses that failed

- **CGDA** (13): connection reset. About 36 other Defence Accounts sites did not answer either. DRDO, Indian Air Force and Indian Railways behaved the same way.
- **MoD** (8): 404 on old addresses, mostly DPM 2009 and DFPDS 2021.
- **MSME** (5): incomplete security certificate. Certificate checks were left on.
- **GeM** file host (4): its server says it blocks access from this country. This was not worked around.
- The remaining addresses are single failures; see `registry/assessment.json`.

## Decisions taken

- MoD manuals are for use only and stay out of public repositories. The validator enforces this. No PDF or full text has been uploaded anywhere.
- Copies on document-sharing sites were not used, even where nothing else exists.
- MoD's website blocks automated browsers. No attempt was made to get round that.
- Failed and repeated downloads stay in the record.
- OCR text is marked unverified and kept out of Git.

## Remaining risks

- An amendment to DPM 2025 or DFPDS 2026 may exist and not have been found.
- 92 records have no confirmed currency.
- All page checks here were made by an automated assessor and may share its mistakes.
- The two OCR readings use one engine, so they can agree and both be wrong.

## Next steps

1. **Project owner:** choose a private place to keep the held files. They were handed over as bundles in the working session and are listed in [`registry/preservation.json`](../registry/preservation.json). This session's storage is temporary.
2. **Project owner or a colleague in India:** download the CGDA and GeM documents in a browser. The [gap register](../registry/gaps.md) lists them.
3. **Project owner:** name a human reviewer, and decide on reuse and on officials' personal details. The reviewer then starts with part A of the dossier.
4. Finish page-by-page review of the GFR, Goods Manual and DFPR tables.
5. Get a finance ruling on performance security, abnormally low bids, and MSE with Make in India for defence cases.
6. **After this PR is merged:** build the release manifest from the merged commit with `python3 tools/release_manifest.py build --commit <commit>` and update the Hugging Face registers to match. They still show the 35-document version. They were left alone because these records have not been reviewed, and the register files were too large for the connector available in this session.

No application work was started.
