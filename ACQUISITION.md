# Acquisition and admission protocol

## 1. Discovery before acquisition

Assign a stable document ID to a particular instrument and edition, not a search result. Record the title, issuer, issue/effective dates (separately), authority class, authoritative source page, candidate URLs, amendments and supersession links where established. Do not guess unknown values. Search the issuer's publication list and verify the signed issue order against the copy, then seek alternate official mirrors if the issuer copy is unavailable. Do not treat an older edition as an alternate copy of the current edition. No access-control bypass, personal/internal material or logged-in buyer resources.

## 2. Candidate quality assessment

Inspect available source page or preview, then HEAD when supported: URL, publisher, response status, type, stated length and edition. Stage only plausible public candidates. Some servers reject HEAD; GET may be necessary. Temporary files are not published. Preserve the exact downloaded bytes; record retrieval UTC timestamp, final URL, byte length, SHA-256, page count, encryption status and extraction diagnostics. Reject HTML/error pages, truncated files, malformed PDFs or mismatched editions. A public institutional mirror is secondary evidence; if no primary copy can be verified, flag it, not silently upgrade it.

Compare candidate rendering and extraction. Prefer authenticated complete originals; then faithful digital mirrors; then readable scanned originals with high-quality verified OCR. Maintain a candidate comparison rationale, including failed URLs. Do not rely solely on density/character count: a PDF can be text-rich but have scrambled tables, missing glyphs, duplicated text or wrong column reading order.

### Quality grades (assigned by reviewer only)
- A+: issuer-hosted, authenticated, complete digital original with usable text.
- A: authenticated complete digital copy from a trusted institutional mirror.
- B: legible scan with verified usable OCR.
- C: legible scan requiring verified OCR.
- D: incomplete, unreliable, corrupted or illegible; quarantine.

## 3. Page-level assurance

Render cover, issue order, contents, first and final substantive pages, representative ordinary text and every critical financial schedule or table as applicable. Compare extracted text to the rendered original, including headings, clause numbering, footnotes, currencies, figures, units, row/column association, exceptions and continuation pages. Large documents need page-level completeness checks, not just a sample. For tables that cannot be faithfully extracted, retain original page and create a separately versioned, reviewer-checked representation; do not overwrite the original. Record inspection pages and results. Machine metrics are triage flags, not grades or admission.

## 4. Admission gates (all mandatory)

- **Public and rights:** publicly accessible, no restricted or personal/internal records; documented publisher reuse permission applying to that specific source and material; credit prominently; retain third-party exceptions. Otherwise publish only the source metadata/link, not the bytes or extracted full text.
- **Authority:** identity, signed order where applicable, publisher, edition, effective date and scope validated, with archive/transition status.
- **Completeness and quality:** all pages present, accurate text or separately verified OCR, critical tables independently checked.
- **Currency:** amendment chain checked against issuer repositories; "current" never inferred merely from date; historical versions kept distinguishable. Unresolved authority conflicts are explicit.
- **Provenance:** immutable source bytes + SHA-256, candidate selection rationale, retrieval timestamp, review record, and an approved public path that is separate from the private staging path.

No auto-promotion. A separate reviewer signs each decision. Unresolved records remain discovered, staged, quarantined or source-link-only. A documented manual exception cannot bypass public/rights/authenticity gates.

## 5. Releases

**Private staging** is not a release. The master dataset keeps files under `staging/originals/`, chosen by `tools/stage_private.py` from [`registry/storage.json`](registry/storage.json): a file goes in only if its publisher's own policy allows copying. It must stay private for good.

**A public release** needs its own clean repository, named by the owner. `tools/release_manifest.py` refuses the master dataset. Paths there: originals/<category>/<document_id>.pdf, derived/<document_id>/ (if independently verified), manifests/admitted.json. No staged candidate PDFs on GitHub. Source records and review evidence are kept under registry/. Every public release pins Git and HF commit IDs, checks manifest hashes against uploaded files and distinguishes active, transitional and historical versions. Archive superseded documents; never overwrite past revisions. No model training or generated advice is part of acquisition.

Re-run discovery periodically for amendments and changing GeM conditions. Store only public material eligible for redistribution. Do not apply any single licensing label to the source corpus; source-specific terms govern.

## 6. Register rules (schema version 2)

- **Army first.** `applicability` says how a document reaches an Army case: `army_direct`, `army_via_mod`, `all_central_ministries_including_mod`, or a comparative value. Navy, Air Force, DRDO and other material is comparative only.
- **History is kept.** `registry/assessment.json` is append-only. A retry adds a row; it never replaces an earlier success or failure.
- **Links between documents** go in `relations` (`amends`, `amended_by`, `supersedes`, `superseded_by`, `companion`, `consolidates`, `consolidated_in`, `index_of`, `indexed_by`, `references`, `referenced_by`). A target must be a registered ID. Each link is recorded on both documents, a chain may not loop, and a later document may not be older than the one it changes. A link that has been published can be removed only with a reason in `relation_corrections`.
- **Start and end dates.** `effective_basis` says whether the document prints a start date (`stated_in_document`, with the page in `effective_evidence`), prints none (`not_stated`) or has not been checked (`not_checked`). A rule that starts later is `not_yet_in_force`. `valid_until` is the last day of a time-limited order; after that day the validator refuses to call it a current rule.
- **Conflicts and missing orders.** `registry/conflicts.json` lists places where two current documents disagree, with pages. `registry/citations.json` lists orders that a document cites and where each one stands. An open conflict or a missing cited order blocks admission as current text.
- **Test questions.** `registry/questions.json` holds questions with draft answers and exact pages. An answer counts only when a registered reviewer has agreed it.
- **Currency** is stated as evidence, not as a promise. `listed_no_later_amendment_found` means only that the issuer's list, on the date checked, showed nothing later.
- **Rights.** `permission_required_from_publisher_source_link_only` and any status containing `pending` block admission. Publish the link only. `use_only_no_redistribution_per_project_owner` means the project may use the file but never publishes it: no PDF or full text on GitHub or Hugging Face, only its details and source link. The validator refuses to admit such a file to the public corpus.
- **Hold.** A record with a `hold` cannot be admitted until the point named there is settled. `valid_until` gives the last day of an expired instrument.
- **Reviewers.** `registry/reviewers.json` lists the people who may sign. Only the project owner adds a name. An empty list means nothing can be admitted.
- **Per-file rights review.** `registry/rights_review.json` holds one entry per file: hash, policy, third-party material, personal details, acknowledgement text and decision. A person changes `pending` to a decision.
- **Preservation.** `registry/preservation.json` lists every held file with its SHA-256. The PDFs themselves are kept outside public repositories.
- The validator refuses an admission when: the reviewer is not registered, is a tool, or is the proposer; the proposer approved the rights, checked the amendments or verified the scanned text; an amendment is neither admitted with the document nor marked against the paragraphs it changes; the hash or page count differs from the staged file; the rights status is not one of the two confirmed values, or no approved rights review exists for that file; the currency is open or the record is on hold; the grade does not fit the page origin; a scan has no verified text; or the review date is before retrieval or in the future.

## 7. Scans and OCR

- `tools/inspect_pdf.py` reports `page_origin`: digital, mixed or scanned. A scan that carries a text layer is still a scan, and that text is OCR.
- `tools/ocr_scan.py` reads each page twice and lists the differences. Its output is marked UNVERIFIED and stays out of Git.
- `tools/crosscheck_ocr.py` compares a digital text layer with a fresh OCR reading. It compares numbers, number words, negations, conditions and units in the order they appear, so a moved "not" or two amounts that change places show up. Two officers swapped between unchanged amounts do not show up here; `tools/check_rows_ocr.py` compares officers row by row. A difference means "look at the page", not "the document is wrong".
- Never correct a source silently. Record the page, what the image shows and what the text says. If a word cannot be read, say so.
- `tools/check_rows_ocr.py` reads every cell of an extracted table again from the page image.
- `tools/extract_power_schedules.py` never guesses a unit or an officer. It marks a row when the unit changes, when a schedule starts part way down a page, or when the officer is printed only in a heading. Notes that condition the rows are listed in the evidence file.
- For financial tables, check the unit (rupees, lakh, crore, per cent, years), merged cells, tables that continue without a header, and multipliers stated only in notes.

## 8. Release check

`tools/release_manifest.py build` pins every register file to a Git commit with its SHA-256. `verify` checks a downloaded copy against that manifest and fails on any change.

`tools/readiness.py --write` lists what still blocks each document at each proposed level: link, copy, search text and assured text. It is a proposal, never an approval. `tools/check_preserved.py FOLDER` checks a private copy of the preserved files against their recorded hashes.

## 9. Automated checks

`.github/workflows/checks.yml` runs on every pull request and on pushes to main: unit tests, the validator (also with Python's `-O` switch), and `tools/check_history.py`, which fails if an earlier assessment row changed, a link vanished without a reason, or a PDF, image or OCR text was committed. It compares with `main` and with the previous push of the pull request. The same run checks that the readiness inventory matches the registers. A green run shows the registers are consistent. It does not show that a document is authentic, current or reusable.
