# Phase 1 progress report, 25 December 2026

For independent review. Scope: [Issue 1](https://github.com/hariomahlawat/prism-procurement-corpus/issues/1). Priority: revenue procurement for the **Indian Army**.

## Result

- The register has grown from 35 to **152 documents**. A PDF is held and checked by machine for **117** of them.
- **25 documents are ready for an independent reviewer**, after a check of every page. Another 8 large ones are proposed but need a fuller review. See the [dossier](../registry/dossier.md).
- **Nothing is admitted.** That needs a human reviewer who did not do this work.
- **The core Army manuals are held and checked, but not uploaded.** The project owner states that they have permission to use DPM 2025, DFPDS 2026 and DFPM 2026. The written permission is needed before any public upload.
- **The largest gap is CGDA**: the Defence Audit and Accounts Codes, the Army IFA manual and the financial advice circulars. Its website refused every connection from here.

## Findings that affect meaning

1. **Abnormally Low Bids OM, 09.11.2026.** The text inside DoE's own PDF drops the word "not" from "not more than 30 per cent below". Anyone searching or copying that text gets the opposite rule.
2. **GFR consolidation to 31.01.2026.** It still prints the old Rule 151 on debarment. Rule 151 was replaced on 08.05.2026 and Rule 310 was amended on 05.05.2026.
3. **DPM 2025 transition.** The signed issue order is an image that text search cannot see. It keeps RFPs issued up to 31 October 2025 under DPM 2009, so DPM 2009 is still needed.
4. **DPM 2025 QCBS formulas** (Vol. I, p 130). The 70:30 formula, with its 0.7 and 0.3 weights, is missing from the PDF text.
5. **Performance security.** DoE set 3 to 5 per cent on 01.01.2024. DPM 2025 says 3 to 10 per cent. This is a question for a reviewer, not an extraction error.
6. **MSE and Make in India OM, 18.05.2023.** OCR read "50%" as "30%" in one of two passes.
7. **DFPDS 2026, Army schedules.** All 44 schedule pages were compared by eye with the extracted tables, 435 rows, and the values agree. Some rows still mislead if read alone: a few values are years or percentages, not lakh; some ceilings are in crore while the table is in lakh; and some multipliers appear only in notes.
8. **Goods Manual 2024.** Footnote numbers run into years in the PDF text ("2012" and note 142 become "2012142").

## Counts

All figures are actual, produced by `python3 tools/summarise.py` from the registers, unless marked otherwise.

| Measure | Count |
|---|---:|
| Documents registered | 152 (35 before) |
| Documents with a PDF held | 117 |
| Documents without a PDF | 35 |
| Candidate addresses registered, all tried | 161 |
| Download attempts, including retries | 180 |
| Successful / failed attempts | 140 / 40 |
| Addresses that never worked | 35 |
| Different files held | 119 (6,841 pages) |
| Files found identical at more than one address | 7 |
| Proposed for review | 33 (25 page-checked, 8 large) |
| Held because reuse rights are unsettled, with a PDF | 25, including 4 MoD manuals |
| Independently verified admissions | **0** |

Of the 117 documents, the latest copy is a scan for 77, mixed for 19 and digital for 21.

### Coverage

| Subject | Registered | PDF held |
|---|---:|---:|
| Defence manuals and orders | 12 | 3 |
| Financial powers | 2 | 2 |
| Finance Ministry rules, manuals and OMs | 85 | 83 |
| Purchase preference (Make in India, MSE) | 16 | 12 |
| Audit, accounts, IFA, CVC, CAG | 26 | 12 |
| GeM | 5 | 1 |
| ICT | 3 | 3 |
| Comparative and reference | 3 | 1 |

By reach: 23 documents apply directly to the Army (12 held), 10 reach it through MoD or CGDA (none held), and 114 bind all central ministries, including MoD (102 held).

There is no estimate of how many relevant documents exist in total. MoD's lists could not be read in full, so completeness is unknown.

## Checks run

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests` | `Ran 24 tests ... OK` |
| `python3 tools/validate_register.py` | `PASS: 152 discoveries; 180 candidate assessments; 0 admissions` |
| Earlier assessment rows unchanged | Yes, checked against commit `407f4d1` |
| Original files downloaded again | Every file that could be fetched has the same SHA-256 as before |

Numbers in the PDF text were compared with a separate OCR reading. An unconfirmed number means "look", not "wrong".

| Document | Pages | Numbers | Confirmed |
|---|---:|---:|---:|
| DPM 2025 Vol. I | 295 | 3,643 | 3,493 |
| DPM 2025 Vol. II | 222 | 3,039 | 2,806 |
| GFR consolidation | 175 | 2,754 | 2,604 |
| Goods Manual 2024 | 392 | 7,737 | 7,247 |
| DFPDS 2026, Army part (pp 12-63) | 52 | 1,290 | 1,272 |
| DFPDS 2026, remaining pages | 186 | 4,670 | 4,621 |
| DFPM 2026 | 94 | 2,375 | 2,347 |
| DFPR 2024 | 140 | 2,053 | 1,620 |
| Make in India order 2024 (a scan) | 10 | 155 | 151 |

DFPR is low mainly because 12 pages are printed sideways and boxed page numbers were missed. After rotating those 12 pages, every rupee and percentage limit was confirmed. Details: [`registry/evidence/`](../registry/evidence/).

**Not checked by eye:** most pages of the large manuals. In DPM Vol. I, flagged pages 22, 28, 122 and 186 were not opened. In DPM Vol. II, the Goods Manual, DFPR and the rest of DFPDS, only the pages listed in the evidence file were opened. The Consultancy, Non-Consultancy and Works manuals had machine checks only.

## Addresses that failed

- **CGDA** (12): connection reset. DRDO, Indian Air Force and Indian Railways behaved the same way.
- **MoD** (7): 404 on old addresses, mostly DPM 2009.
- **MSME** (5): incomplete security certificate. Certificate checks were left on.
- **GeM** file host (2): access refused.
- The remaining addresses are single failures; see `registry/assessment.json`.

## Decisions taken

- MoD manuals stay out of public repositories until the written permission is on record. No PDF or full text has been uploaded anywhere.
- Copies on document-sharing sites were not used, even where nothing else exists.
- MoD's website blocks automated browsers. No attempt was made to get round that.
- Failed and repeated downloads stay in the record.
- OCR text is marked unverified and kept out of Git.

## Remaining risks

- An amendment to DPM 2025 or DFPDS 2026 may exist and not have been found.
- 68 records have no confirmed currency.
- All page checks here were made by an automated assessor and may share its mistakes.
- The two OCR readings use one engine, so they can agree and both be wrong.

## Next steps

1. **Project owner:** supply the date, reference and scope of the MoD permission for DPM 2025, DFPDS 2026 and DFPM 2026. It must cover public redistribution before the files can go on Hugging Face.
2. **Project owner or a colleague in India:** download the CGDA files, DPM 2009 and the GeM documents in a browser. The [gap register](../registry/gaps.md) lists them.
3. **Independent reviewer:** start with part A of the dossier, ALB OM first.
4. Finish page-by-page review of the GFR, Goods Manual and DFPR tables.
5. Decide the performance security question and the status of the Rule 144(xi) clarification of 09.06.2021.
6. **After this PR is merged:** build the release manifest from the merged commit with `python3 tools/release_manifest.py build --commit <commit>` and update the Hugging Face registers to match. They still show the 35-document version. They were left alone because these records have not been reviewed, and the register files were too large for the connector available in this session.

No application work was started.
