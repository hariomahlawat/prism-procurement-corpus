# Recheck of WP-A batch 1

- Commit checked: `a8ef6c46a03056e0f2dd6c8a5b490a10d2a55023` (PR #2)
- Compared with: `597dda5`, the first review's 22 findings
- Automated check, not a human sign-off

## Result: CONDITIONAL PASS to merge as an unadmitted register

The corrections are real and mostly complete. 17 of the 22 findings are closed, 2 are partly closed (14 and 19), and 3 need a person (4, 20 and 21). Finding 12 is closed as a record, but its date question still needs DoE. Nothing is admitted.

Two corrections should be made before merge: C-1 and C-2 below.

## What was rerun

| Check | Result |
|---|---|
| Unit tests, clean checkout | 43 of 43 pass |
| Validator, normal and with `-O` | PASS: 199 discoveries, 227 assessments, 0 admissions |
| GitHub Actions on this commit | Passed |
| History check against `597dda5` | All 180 earlier rows kept, 47 added |
| DFPDS Army extraction, run again | Matches the committed evidence, including the row digest |
| Old and new DFPDS rows | Only the officer in 20.1, 20.2 and 20.3 changed, and all three now agree with the page image |
| First-review probes | Every altered passage and changed unit is now reported |
| New single-change probes ([script](pr2-extended/closure_probes.py), [output](pr2-extended/closure-probes-output-a8ef6c4.txt)) | A valid entry is accepted; all 15 bad entries are refused, each for the right reason |

The first review's validator probes no longer test each rule, because every entry now stops at the page-count check. The closure matrix says this openly. The new probes fill that gap.

## Finding by finding

| # | Verdict | Basis |
|---|---|---|
| 1 | **Closed** | Crore heading gives crore and a flag. See C-6 for a remaining layout |
| 2 | **Closed** | Officer correct on the image; ceilings now stated. See C-4 |
| 3 | **Closed** | All 77 pages have a result; 50 openly say that no page note was kept |
| 4 | **Needs a person** | Disclosed correctly; verified text does not exist |
| 5 | **Closed** | Rule 149 and all changed amounts listed, including the fivefold rise in Rule 201 |
| 6, 7 | **Closed** | Expired and withdrawn items are historical; the 2020 GeM exceptions are on hold |
| 8 | **Closed** | Each refusal tested alone. See C-3 |
| 9 | **Closed** for the cases reported | See C-6 |
| 10, 11, 13, 15 to 18 | **Closed** | Dossier and register entries read |
| 12 | **Closed as a record** | On hold; DoE must confirm the date |
| 14 | **Partly closed** | Missing words and links added, but C-1 leaves out orders the rule needs |
| 19 | **Partly closed** | Coverage now disclosed; some triage reasons are wrong (C-1) |
| 20, 21 | **Needs a person** | Prepared; no decision recorded |
| 22 | **Closed** | Requirements declared; checks run on each pull request |

## New findings

**C-1. Five live or relevant orders were left out for a wrong reason (High).** I downloaded and read each. The entry numbers are from `doe-circulars-list-2026-12-25.json`.

| Entry | Recorded reason | What the order says |
|---|---|---|
| 149, 28.05.2020 | "relaxation for listed medical items" | Names the Secretary (Coordination) as the authority who approves global tenders under Rule 161(iv). It has nothing to do with medical items |
| 25, 09.08.2024 | "noted only" | Exempts 127 drugs until 31.03.2027. The registered order of 15.01.2025 only adds one drug to this list |
| 28, 28.06.2024 | "noted only" | Exempts medical devices until 31.03.2027. The registered order of 17.02.2025 replaces its list but relies on it for the exemption |
| 29, 07.06.2024 | "noted only" | Exempts 120 drugs until 31.03.2027; extended by entry 25 |
| 116, 29.07.2021 | "closed, or not Army revenue procurement" | Lets departments prepay electricity meters without a bank guarantee. The 2025 Non-Consultancy Manual still cites it (p 130) |

Medical items are within scope: DFPDS 2026 has its own medical schedules. Entry 139 (08.10.2020) is also mislabelled as a consultation; it sets the format for global tender proposals and appears to be replaced by the 2021 instructions.

**Correction:** register the five, link entries 25, 28 and 29 to the 2025 orders, record 31.03.2027 as the end date, and recheck every entry with the reason "closed, or not Army revenue procurement".

**C-2. Known start dates are still missing (High; E3 in the extended report).** `dfpr-annexure1-2026-06` is still `governing` with no effective date, although page 1 says it applies from financial year 2027-28. `dfpr-2024` should show 1 April 2024. 113 of 117 governing records have no effective date.

**C-3. The proposer can approve their own evidence (Medium).** The reviewer must differ from the proposer, but the validator accepts the proposer as the person who approves the rights and verifies the scanned text. Apply the same rule to both, or record that the owner accepts this.

**C-4. The Schedule 20 warning omits a cap (Medium).** Note 3 on DFPDS PDF p 52 limits 20.3 to 7.5% of the annual ceiling. The evidence file gives the ceilings without saying which Command each applies to, and does not mention note 3.

**C-5. Departmental-use marking is handled unevenly (Medium).** `dad-office-manual-part2-2014` is on hold because it is marked for departmental use. `defence-accounts-code-2014` carries a similar marking on its page "For use of Defence Accounts Department only", but has no hold.

**C-6. Remaining limits of the tools (Low).** A unit change stated only in words ("All figures in crores") gives no flag; no such page is known in the Army schedules. The cross-check does not report officers swapped between unchanged amounts, "prohibited" changed to "permitted", or "mandatory" changed to "optional". `ACQUISITION.md` says swapped rows "show up", which is true only when the numbers change order.

**C-7. The original GFR 2017 is still "not located" (Low).** It is on the same Guwahati site used for DPM 2009: 208 pages, SHA-256 `5f41d83604a9222b8773e2d93acd2a1ffad12cc12c3309007e30b3e4c4e13a7d`.

**C-8. The history check in CI compares only with `main` (Low).** A row added and later rewritten inside this pull request would not be noticed. I checked this commit against `597dda5` by hand and found no rewriting.

## Still open from the extended report

E1 to E20 are not answered in this batch, and the closure matrix says they will be. The probes confirm that the validator still accepts an amended rulebook without its amendments, deleted relations, two documents that supersede each other, and impossible dates such as the year 1800 or month 13.
