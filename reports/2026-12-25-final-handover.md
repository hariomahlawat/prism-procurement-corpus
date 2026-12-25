# Final assurance handover, 25 December 2026

- PR #2 checked at `6dc171fc10414f7c9286f60ee0fbaa29c6013b12`
- Private dataset checked at `bc539564f73d9045825ff5f83bd820dfe34f37ef`
- Automated check with page reading. **No person has verified any document or signed anything off.**

## Verdicts

| Item | Verdict |
|---|---|
| PR #2 as an **unadmitted** register | **ASSURED CANDIDATE.** I recommend merging it. No High or Medium finding is open |
| Private storage | **PASS** |
| Draft release list, details and links only (R1) | **CONDITIONAL**: build it again after the merge. A release needs the owner's approval and a separate, clean repository |
| Release of original files or search text (R2, R3) | **HOLD**: no reviewer, no admitted document, no rights decision |
| Use of the register as current rules | **HOLD**: 86 conflicts are open, and none of the 28 test answers is agreed |

## Second recheck: G-1 to G-18

All 18 points are **closed**. I read every changed entry and compared it with the pages.

- **G-9:** WP-C had suggested 09.10.2023 by counting days. That was wrong. S.O. 2332(E), now held, sets the start of the protective textiles order at **07.10.2023** (p 2). I downloaded the file again and its hash matches.
- **G-6:** closed as a record. The steel amendment of 07.08.2026 itself has not been found.
- **H-1 (Low, new, and my error):** the note on `doe-works-2025` places the reprinted debarment guidelines on PDF pp 231-232, as my report said. They run on to at least p 235. "From PDF p 231" would be right. This need not delay the merge.

**Checks run at this commit:** 76 of 76 tests, validator (`-O`), history against `e3592dd` (354 rows kept, 1 added), readiness, preservation list (280 files) and CI pass. My bad-entry probes give the same result as before. The dataset is private and holds the same 152 PDFs. Its manifest matches them, and its 30 register copies are identical to commit `682e9ca`; the later commit changes only totals in two reports. I rebuilt the draft release list and got the same SHA-256 (`5b1335d4…`).

## Where the register stands

314 documents registered, 274 with a file, 280 files held, 0 admitted. 25 records are on hold, 86 conflicts are open and 70 cited orders were not found.

## Decisions for the owner

1. **Merge PR #2** as an unadmitted register. Recommended.
2. **Name the human reviewers.** Nothing can be admitted without one. One person should not both propose and verify a document.
3. **Say who rules on the conflicts.** Start with the first 20 in `registry/conflicts.md`.
4. **Allow a reviewer to accept that a cited order cannot be found**, with a written reason each time. Recommended. The rule is built and unused.
5. **Decide whether officials' names, phone numbers and e-mail addresses** are shown or removed in any later release.
6. **Keep two copies of the private bundles.** 128 of the 280 files, including DPM 2025, DFPDS 2026 and DFPM 2026, are in no other store.

**Questions for others**
- MoD (Finance): the apparent misprint at DFPM para 22.2, the different powers in DFPM and DFPDS, and the contradictions inside the DPM.
- A person in India with a browser: the GeM, IFA and CGDA documents in `registry/gaps.md`, and the steel amendment of 07.08.2026.

## What this assurance does not cover

- Long manuals were read at the cited paragraphs, not from cover to cover. Many scans were read by OCR, with page images only for key passages.
- 15 rules in force were never compared for conflicts, and 15 were never searched for cited orders. The validator says so.
- Whether an order is still in force was judged from public sources on 25 December 2026. Some official sites could not be opened.
- The searches for the 70 missing orders were not repeated.
- Nothing here is legal advice.

## To resume

Branch `claude/youthful-hopper-4ti4i1`. Scripts are in `reports/wp-c/`: `closure_probes_4.py CHECKOUT`, `hf_remote_check.sh WORKDIR` and `hf_staging_check.py CHECKOUT WORKDIR/listing.txt`. After the merge: run the validator on the merge commit, build the release list again and compare its hash, then check that the dataset is still private.

## After the merge

PR #2 was merged on 25 December 2026 at 15:04 UTC as `914ab8cfcdebbb74510c8caf3143fc0c7d1338b4`. **Verified: PASS.**

- The merged files are identical to the version checked above (`6dc171f`), and the full commit history is kept.
- All 76 tests, the validator, history, readiness, preservation list and CI pass on the merge commit. The bad-entry probes give the same result as before.
- The release list built from the merge commit has 15 files, all matching their hashes. Its SHA-256 is `b63953b7d39fd07de903352e564c8f4bcdb08b6314976e7c7a90a607c992771c`, the same as WP-D's. It covers details and source links only, and has no destination.
- The private dataset is still private, with the same 152 PDFs. Its registers match the merged ones.

The draft release list moves from CONDITIONAL to **ASSURED CANDIDATE**. A release still needs the owner's approval and a separate, clean repository. Every HOLD above still stands. H-1 (Low) is open.
