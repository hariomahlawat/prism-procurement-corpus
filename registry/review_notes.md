# Initial candidate inspection — 25 December 2026

**Disposition:** no admissions. Inspections are preliminary, not independent assurance. The candidate report records byte-level identity and machine extraction diagnostics. Its low-text threshold is intentionally heuristic: divider, cover and blank pages may be valid.

## Source-version comparison
- DPM 2025 Volume I: the original MoD URL returned 404; an IIT Ropar institutional copy was accessible (295 PDF pages). Its cover rendered clearly and identified the expected edition. Do not call it an authenticated primary copy; locate the current issuer original or obtain a matching checksum/provenance.
- DPM 2025 Volume II: issuer candidate retrieved; private-use glyphs require page-level investigation, especially where symbols appear.
- DFPDS 2026: issuer candidate retrieved. A rendered table on PDF page 34 compared favourably to its layout extraction in this sample. This does not validate the remaining financial schedules or exceptions.
- DFPM 2026: issuer candidate retrieved. PDF page 9 rendered legibly; the machine found numerous low-text pages. They may be valid blank/divider pages, but each needs classification rather than automatic rejection.
- DoE GFR consolidation: issuer candidate retrieved; high text coverage, no flagged replacement/private-use glyphs. This is a promising digital candidate, not yet a currency or completeness decision.
- DoE Non-Consultancy Services Manual 2025: one official endpoint failed; alternate official endpoint yielded 284 pages, with replacement characters requiring review.
- GeM GTC v1.29: public institutional mirror only; four private-use glyphs identified. Confirm authoritative copy, current version and redistribution permission.
- DoE ALB OM dated 09 Nov 2026: all three pages contain a text layer and the machine found no replacement/private-use glyphs. A visual comparison of PDF page 2 exposed a material OCR error: the amended column states "not more than 30 per cent below", while the corresponding extracted line has lost "not". Do not use the uncorrected text layer for legal retrieval. Preserve source bytes and obtain a better digital copy, or create independently verified table-aware text. This is a quality defect, not a finding of a policy defect.

## Rights
DoE website policy: https://doe.gov.in/website-policies permits accurate, attributed reproduction of site material subject to non-misleading use and excluding third-party copyrighted material. This is a source-specific policy, not a blanket licence for the corpus. The policy and applicable source terms still need individual review. Do not mirror PDFs from other issuers merely because they are publicly visible.

GeM training materials may contain copying restrictions; no logged-in training files or third-party material have been acquired. No full PDFs or extracted text have been uploaded.

## Next checks
Retry plausible official endpoints, verify the currently published versions and the amendment chains, inspect low-text and flagged pages, systematically validate tables and add reviewer sign-off before admission. Source-link-only records remain available even when rights do not permit mirroring.

# Phase 1 acquisition run - 25 December 2026

**Disposition:** still no admissions. An automated assessor did this work, so none of it counts as independent review. The section above is kept as first written; where this run found something different, the correction is stated here.

## Changes to the earlier findings
- DPM 2025 Volume I: the MoD original has been found at a new address (295 pages). It replaces the IIT Ropar copy as the best candidate.
- GeM GTC v1.29 remains a mirror copy only.
- DoE ALB OM: the page image was read again in full. The issuer's text layer does lose "not" on page 2. All three pages are scans, so the text layer is OCR.

## Pages seen as images
The full list, with what to look for on each page, is in `registry/dossier.md`. Other pages seen in this run:
- DPM 2025 Vol. I pp 4, 106, 130, 226, 256, 271, 279. Pages 106, 226, 271 and 279 showed OCR misses, not faults in the text layer. Pages 4 and 130 have real omissions.
- DPM 2025 Vol. II pp 40, 52, 133, 134, 165.
- DFPDS 2026, all 44 Army schedule pages (PDF pp 20-63).
- GFR consolidation pp 35, 43, 50, 125, 126, 139, 143. The text layer agrees with the image; on p 35 the rule itself is out of date.

## Corrections to document identity
- `doe-rule170-2017-07` is dated 25.07.2017; the DoE list says 26.07.2017.
- `doe-rule144xi-exempt-2023-09` is a letter to State Governments. It grants no exemption, and has been retitled.
- `cag-army-19-2015` is a one-page notice, not the report.
- `doe-gem-automobiles-2021-08` and the Rule 171 OM are listed by DoE under other titles.

## How OCR was used
Scans were read twice with different settings. Where the two readings differ, the page is flagged. The combined text stays outside Git, is marked UNVERIFIED on every page, and has not been silently corrected. Two readings by one engine can agree and both be wrong, so agreement is not proof.

# Corrections after independent assurance - 25 December 2026

The text above is kept as first written. [Independent assurance](https://github.com/hariomahlawat/prism-procurement-corpus/blob/claude/youthful-hopper-4ti4i1/reports/2026-12-25-pr2-independent-assurance-review.md) found errors in it and in the dossier. See the [closure matrix](../reports/2026-12-25-pr2-closure-matrix.md).
- The dossier said every Part A page had been compared with the OCR. For 13 pages in six documents that was not so. They have now been compared, and every page has a result in `evidence/part-a-pages-2026-12-25.json`. For most first-pass pages no separate note was kept at the time, and the file says so.
- The first number cross-check ignored order. It has been run again with a stricter comparison.
- DPM 2025 Vol. I pp 22, 28, 122 and 186, GFR p 43 and DFPDS p 206 were opened. The PDF text agrees with the image on each; the OCR had missed closely set words.
- Every reading here is still by an automated assessor.
