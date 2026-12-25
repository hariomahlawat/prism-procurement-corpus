# Closure of the assurance findings on PR 2, 25 December 2026

Answers the [independent assurance review](https://github.com/hariomahlawat/prism-procurement-corpus/blob/claude/youthful-hopper-4ti4i1/reports/2026-12-25-pr2-independent-assurance-review.md). Written by the automated assessor that did the corrective work, so **"done" here means ready for re-assurance, not accepted**. Nothing has been merged or admitted.

- **18 of 22 findings:** corrective work done.
- **4 findings (4, 12, 20, 21):** prepared as far as an automated assessor can. Each needs a decision or work by a person.

## Conditions before merge

| Condition | Findings | State |
|---|---|---|
| 1. Refuse or flag a changed unit, with a test | 1 | Done |
| 2. Schedule 20 authority | 2 | Done |
| 3. Part A heading | 3 | Done |
| 4. Expired clarification; withdrawn GeM exceptions | 6, 7 | Done |
| 5. Rule 149; dossier notes | 5, 10 to 18 | Done. The debarment date still needs DoE (12) |
| 6. Page-count statement or check | 8 | Done: the validator now refuses a mismatch |

## High severity

| # | What was wrong | What changed | Evidence | State |
|---|---|---|---|---|
| 1 | A new unit on a repeated heading was ignored | The new unit is used and the row marked `unit_changed_within_schedule`. Several units on one page give `ambiguous`. Also handled: a schedule starting part way down a page, "9A", title-case headings, cross-references in body text | `tools/extract_power_schedules.py`; tests in `tests/test_tools.py` | Done |
| 2 | Schedule 20 named an accounting head as the officer | 20.1 to 20.3 now name the GOC-in-C, taken from the heading row and marked `authority_from_group_heading`. Every cell of all 435 rows was read again by OCR; the 11 rows it did not confirm were checked on the image. The evidence file now lists 50 notes and table-less pages, and states the VCOAS power and the ceilings | `registry/evidence/dfpds-2026-army-extraction.json`; `tools/check_rows_ocr.py` | Done |
| 3 | "Every page was compared" was untrue for 13 pages | The 13 pages were compared. The heading now says who compared them. All 77 pages have a recorded result. Where no page note was kept in the first pass, the file says so | `registry/evidence/part-a-pages-2026-12-25.json` | Done |
| 4 | The reviewer was not told that verified text is missing | The dossier now opens with it: no Part A file can be admitted, and why. **No verified text has been produced**, because a person must do it | `registry/dossier.md` | **Needs a person** |
| 5 | Rule 149 missing from the GFR checklist | Added, with pages. All ten pages were read again and every changed amount listed. Rule 201 rises five times, not twice | `registry/dossier.md`; `changed_amounts` in the Part A evidence | Done |
| 6 | Expired document classed as governing | Now historical and expired, with `valid_until` 2021-10-31 | `doe-rule144xi-clar-2021-06` | Done |
| 7 | Withdrawn GeM exceptions offered as current | The 2020 OMs are historical and on hold, with a warning. The missing OM of 27.08.2020 was found and registered | `doe-gem-outside-*` | Done |
| 8 | Validator accepted entries it should refuse | Rights and source types must be on a list. Reviewers must be registered people. Also checked: proposer, page count, grade, dates, rights address, per-file rights review, verified text for scans, holds | `tools/validate_register.py`; `tests/test_validation.py` | Done |
| 9 | Cross-check ignored order and meaning | It now compares numbers, number words, negations, conditions and units in order. The large documents were run again | `tools/crosscheck_ocr.py`; `registry/evidence/number-crosscheck-2026-12-25.json` | Done |

## Medium severity

| # | Subject | What changed | State |
|---|---|---|---|
| 10 | Abnormally low bids | Notes the lost "30", the clipped words and that DPM 2025 has no matching provision | Done. How it applies to defence is for a finance ruling |
| 11 | QCBS | "Weights" removed; Rs 10 crore line and QOP procedure stated; links added; on hold for currency | Done |
| 12 | Debarment | Handwritten date and the reprinted old paragraphs are recorded; on hold | **Needs DoE to confirm the date** |
| 13 | Performance security 2024 | Scope and the works figure added; OM of 29.12.2023 registered as not located; the inferred link is called an inference | Done |
| 14 | Global tenders | Missing words added; ten later instructions linked; on hold | Done |
| 15 | MSE and Make in India | The 12 against 19 difficulty and the amended parent orders recorded; on hold | Done. Needs a finance ruling before use |
| 16 | Project management | 31.03.2027 end date and deleted para 15.2.3(vi) added | Done |
| 17 | Wages, arbitration, force majeure | Missing points added and the wrong wording corrected | Done |
| 18 | Wrong reference number | Now F.18/37/2020-PPD, with the list's error noted | Done |
| 19 | DoE list coverage | All 207 entries now have a result and reason. The 129 unmatched were downloaded and triaged; 77 entries stay unregistered | Done. `registry/evidence/doe-circulars-list-2026-12-25.json` |
| 20 | Redistribution | A pending entry for each of the 25 files, with hash, policy and acknowledgement text. README wording corrected | **Needs a person to decide each file** |
| 21 | Personal details | README corrected. Each rights entry counts the telephone and email details | **Needs the owner: publish as issued, or redact** |
| 22 | Reproducibility | `requirements.txt` added. GitHub Actions runs tests, validator and history check on each pull request | Done |

## The review's own probes, run again

`probes.py` from the review branch, against this version:

- **Extractor:** the crore heading now gives `INR_crore` with a warning. The other cases are either right or marked.
- **Cross-check:** all six altered passages are reported.
- **Validator:** all twelve bad entries are refused. Nine of them stop at the first check, because the probe entries carry no page count; the tests in this repository check each reason separately.
- **"Priya Talbot" is still refused by the probe**, now because nobody is registered. A test shows the same name is accepted once registered.

## Also asked for by the owner

- **More documents:** 47 records added, and a file obtained for 42 documents (39 new records and 3 older ones). New from the Defence Accounts Department: DPM 2009, DFPDS 2016, Defence Account Code 2014, an accounting handbook, an office manual (on hold) and an old Army IFA manual. The current CGDA codes, IFA circulars and GeM policies could **not** be obtained: those sites refuse connections from here. See the [gap register](../registry/gaps.md).
- **Keeping the PDFs:** all 161 files are packed in nine bundles and listed with their hashes in [`registry/preservation.json`](../registry/preservation.json). They were handed to the owner privately. **No permanent storage has been named yet.** Nothing was uploaded publicly.

## Decisions waiting for the owner

1. Who will be the human reviewer (`registry/reviewers.json`).
2. Whether officials' names and contact details are published as issued or redacted.
3. Where the PDFs are to be kept.
4. Who will ask DoE about the debarment date, and Defence Finance about abnormally low bids, performance security and MSE with Make in India.

# Second check (C-1 to C-8), batch 2

Answers the [recheck of batch 1](https://github.com/hariomahlawat/prism-procurement-corpus/blob/4fc9de1d1e5edb9d62273ffa893221a62f4da39e/reports/2026-12-25-recheck-wpa-a8ef6c4.md). "Done" again means ready for re-assurance.

| # | What was wrong | What changed | State |
|---|---|---|---|
| C-1 | Five DoE orders left out for a wrong reason | **The finding is right, and the cause was worse than reported.** The evidence file said every entry had been read; most had been sorted by title. The opening text of all 77 was then read and each has its own reason. Seven orders are now registered: the five named, plus entries 139 and 203. The 2024 and 2025 relaxations are linked and end on 31.03.2027 | Done |
| (own) | Found while reading for C-1 | `doe-gte-2023-04` was listed as a current rule, but its first page ends it on 31.03.2024. Now historical and expired | Done |
| C-2 | Start dates missing | `dfpr-annexure1-2026-06` starts 01.04.2027 and is `not_yet_in_force`; `dfpr-2024` starts 01.04.2024. Every rule now says whether its start date is printed, not printed or not yet checked | Done; unchecked ones are listed in the readiness inventory |
| C-3 | A proposer could approve their own evidence | Refused for the rights decision, the scanned text and the amendment check. Each has a test | Done |
| C-4 | Schedule 20 warning left out a limit | The warning names each Command's ceiling and the 7.5 per cent limit on 20.3 (note 3, PDF p 52) | Done |
| C-5 | Departmental marking treated unevenly | All 161 held files were searched for such wording. Both Defence Accounts books are on hold, link only. The CVC Vigilance Manual 2026 also needs written permission (PDF p 7) | Done: `registry/evidence/restriction-markings-2026-12-25.json` |
| C-6 | Limits of the tools | A unit stated in words is now flagged. "Prohibited" against "permitted" and "mandatory" against "optional" are now reported. Officers swapped between unchanged amounts are still missed by that tool, and `ACQUISITION.md` says so. The DFPDS rows come out the same. The committed cross-check was run again with these words: two pages gained a difference, and in both the word is there but read in another order | Done, with that limit |
| C-7 | GFR 2017 as first issued | Being acquired in lane B2 | Open |
| C-8 | History check compared only with `main` | CI also compares with the previous push of the pull request | Done |

From the extended report: E3, E10, E11 and E12 are done, and the gates asked for in E17 and E18 are in the validator with a test for each. The rest follow below or as their evidence is checked.

# Extended report (E1 to E20), batch 3

| # | What changed | State |
|---|---|---|
| E1 | `general_rules` in the DFPDS evidence file holds nine rules from PDF pp 14-16, with the single-tender halving first in the warnings. A test fails if either is removed. `general-rules-2026-12-25.json` adds 75 rules from DFPDS, DFPM and DPM; five of them were read as text only | Done |
| E2, E4, E6, E7 | Recorded in `registry/conflicts.json` with pages and who decides. Each blocks admission of the documents it names | Recorded; **needs a ruling** |
| (own) | **New conflict.** DPM 2025 para 5.2.1(f) (PDF p 85) still allows a tender outside GeM without the availability report when the need is urgent and GeM is down. DoE ended that exception on 11.06.2021 | Recorded; **needs a ruling** |
| (own) | **Three more conflicts:** the AMC period (DPM p 213, DFPDS p 14), limits for organisations directly under MoD, and limits for public relations (DFPDS pp 42-43, DFPM p 19) | Recorded; **needs a ruling** |
| E8 | The old reference is in the gap register and `precedence-2026-12-25.json` gives the referral route | Done, except the annexes of Volume II |
| E19 | Order of precedence recorded from DFPDS para 5 and DPM paras 1.5 to 1.7: `registry/evidence/precedence-2026-12-25.json` | Done |
| E20 | Eight test questions with draft answers, pages and pass conditions in `registry/questions.json`. The validator checks each page and refuses a question that uses both sides of a conflict without naming it | Drafted; **a named officer must agree the answers** |
| E3, E10, E11, E12, E17, E18 | See batch 2 | Done |
| E9 | `registry/citations.json` started with 37 orders cited by DPM, DFPDS, DFPM and the works amendment. 26 are still missing and are listed as such | Partly done; GFR and Goods Manual citations are with lane B2 |
| E5, E13 to E16 | In lanes B2 and B3 | Open |

## Third check (D-1 to D-6) and conflicts P-1 to P-12, batch 5

| Finding | Correction | Status |
|---|---|---|
| D-1 | New register `checks.json`: which file was compared, for what, by whom. An `automated` entry never satisfies admission. A registered reviewer other than the proposer must have checked conflicts and cited orders for that exact file. The validator now prints how many rules were **never checked**, instead of leaving "0" to mislead | Closed, for recheck |
| D-2 | Affected paragraphs must be a list of real references. The amendment check must use the issuer's site or the recorded listing page | Closed, for recheck |
| D-3 | Admission is refused if the proposer resolved a conflict that involves the document | Closed, for recheck |
| D-4 | Raksha Mantri's approval on variations (DPM 1.7.1) added to the precedence record and the test question. Wording checked on PDF pp 26-27 | Closed, for recheck |
| D-5 | DFPM para 5 (p 8) added to the precedence record | Closed, for recheck |
| D-6 | A question citing any **page** of an open conflict must name it, or give a written reason why it is unrelated | Closed, for recheck |
| Ended powers | New field `ended_provisions`, on the two global tender instructions, `doe-scientific-2024-05` and the GFR consolidation. Admission needs them marked | Closed, for recheck |
| Start dates | Recorded for `mse-order-amend-2018`; phases noted for the two CPPP orders. The GFR date is being settled from the original | Partly done |
| P-1 to P-12, DPM against wider rules, F-3, G-1, G-2, G-4 | Each side read again on its page before recording: 17 more conflicts, 26 in all. P-5 is wider than reported: Vol I para 6.20.5 also says 90 days | Recorded; **each needs a ruling** |
| F-1, F-2 | Effects of the notes, and the Next Higher CFA rule, are in `general-rules-2026-12-25.json` | Closed as records |
| F-5, F-6 | The extraction tool now refuses any file or page range other than the checked Army schedules (DFPDS PDF pp 20-63) | Closed, for recheck |

## Research lanes B2 and B4, batch 6

| Finding | Correction | Status |
|---|---|---|
| C-7, E13 | The original GFR 2017 **is** on the DoE list; our record said it was not. Both the DoE scan and a text copy are now held (208 pages). It took effect on 08.03.2017, not on the preface date of 11.02.2017 (`doe-gfr-2017-om-2017-03`) | Closed, for recheck |
| E5 | Compared with the original. 17 unexplained differences are in `gfr-2017-unmarked-changes-2026-12-25.json`. Rule 158 now points to Rule 140, probably a printing error. The amendment chain for the purchase chapters is in `gfr-amendment-chain-2026-12-25.json`; six orders on accounts, grants and guarantees are only in `citations.json` | Closed as a record; appendices and forms were not compared |
| E9 | The whole text of 12 core documents was searched for dated orders. Every hit is registered, explained or listed as missing in `citations.json` | Closed as a record; undated citations are not captured |
| E2 | The full Make in India chain, with ministry lists, is in `make-in-india-chain-2026-12-25.json` | Closed as a record |
| (own) | `doe-gem-automobiles-2021-08` was shown as current. The order of 18.01.2022 removed its Rs 30 lakh limit, so it is now marked replaced | Corrected |
| (own) | When several files are held, the inventory now relies on the issuer's copy before a later mirror | Corrected |

## Rechecks of batches 4 and 5, first WP-D check, DoE manuals review, and lane B3, batch 7

| Finding | Correction | Status |
|---|---|---|
| W-1 | Both DFPDS and DFPM conflicts now quote DFPM para 2 (p 8) | Closed, for recheck |
| W-2, W-3 | Mixed works rule limited to cases above the power for special items. `doe-conferences-2018-05` took effect on 30.05.2018 | Closed, for recheck |
| W-4 | New status `not_searched`: 26 orders. 36 were looked for and not found. A registered reviewer other than the proposer may accept a missing order, with a reason and a warning for readers | Closed, for recheck |
| **W-5** | Split into two rules, 2.7.1 and 2.8.1. The entry no longer says that an emergency purchase escapes the 50 per cent cut | Closed, for recheck |
| W-6 | Three rules corrected from the page text: ECHS note, areas for the tripled transport power, ADG RVS | Closed, for recheck |
| **R-1** | `verify` refuses any file, hidden file or symbolic link that the manifest does not list. Five negative tests | Closed, for recheck |
| **R-2** | All held files are in new bundles and in `preservation.json`. CI fails when one is not listed | Closed, for recheck |
| R-3 | Explained in `OFFLINE.md`, which now also requires conflicts and later orders to be shown beside the text | Closed |
| E-1, E-2 | DPM 6.19.4(d) and the Goods Manual norm added. DPMF 40 named as the form for ships and marine assets | Closed, for recheck |
| M-2, M-3 links | New relation `clarifies`. The force majeure and debarment orders are linked to all four manuals. Admission treats the link like an amendment: the affected paragraphs must be marked | Closed, for recheck |
| M-5 to M-10 | Six new conflicts, 32 in all. Each side read again on its page | Recorded; **each needs a ruling** |
| M-1, M-4, M-14 to M-21, G-3, G-5, G-8, F-2 | `misleading-passages-2026-12-25.json`: 22 passages with what to use instead. M-11 to M-13 are not recorded separately | Recorded |
| DoE list entries 83, 187, 200 | Settled as advised: repeat, left out, registered as background and on hold | Closed |
| E20 | 18 of the independent checker's draft questions added, 28 in all. Two test that the system refuses to answer | Drafted; **a named officer must agree the answers** |
| E14 | The two Defence Accounts files marked for departmental use are on hold, with the exact marking. The Office Manual also says it should not be quoted outside the Department | Closed; permission is for CGDA |
| E15, E16 | No current IFA instruction, other Defence Accounts site or GeM page could be reached. Listed in the gap register | Open; **needs a person in India** |

## Recheck of lanes B2 and B4, and cited orders, batch 8

Each finding was checked on its page before anything was changed. All were right.

| Finding | Correction | Status |
|---|---|---|
| **W-7** | `msme-udyam-nic-2020-12` now says the vehicle repair passage was withdrawn, and is linked to `msme-traders-2021-07` | Closed, for recheck |
| **W-8** | The agency that needs the tender files; its Ministry examines and approves. Both notes corrected; one domestic tender per proposal added | Closed, for recheck |
| **W-9** | Deposit or guarantee of up to 10 per cent of one month's wage bill added | Closed, for recheck |
| **W-10** | "At any value" removed from both notes; the exemptions in paras 4 and 4A added | Closed, for recheck |
| **W-11** | 8 shipbuilding items and 16 others. The line on Army stores is removed | Closed, for recheck |
| **W-12** | `certin-audit-policy-2025-07` is now governing, with its scope | Closed, for recheck |
| W-13 | The MeitY notification of 27.03.2025 is recorded as missing. The mobile phone order of 2021 now needs checking | Closed as a record; order not found |
| W-14 | 17 start dates added and three wrong bases corrected. A search of the other rules in force for printed start dates found one more: `doe-cppp-2011-11` | Closed, for recheck. `pharma-mii-guidelines-2021-02` prints a supersession, but no start date is printed on its three pages |
| W-15, W-16 | Conditions added and descriptions corrected in 13 documents | Closed, for recheck |
| W-17 | Portal name dated to the edition of 31.07.2024; scope of the amendment chain stated | Closed, for recheck |
| CVC circular 04/06/23 | Already registered in batch 7 as `cvc-ip-sop-2023-06`, with the same hash | Closed |
| W-4 | The 26 orders not yet searched for have been searched: one found and registered, `doe-appraisal-2016-08`. A search of 125 short orders in force added the rest | 73 orders not found; each has its reason |
| (own) | 45 records had no note. Each opening was read and a note written | Corrected |
| (own) | `doe-nil-bid-2016` was treated as an order on nil bids. It is a letter saying that an OM of 14.09.2014 was **not** issued by DoE. Title, date and note corrected | Corrected |

## Notes and coverage, batch 9

| Finding | Correction | Status |
|---|---|---|
| (own) | Three sub-agents read the 137 notes that the independent check had not covered against their pages. 99 needed a change: 8 of high, 59 of medium and 85 of low severity. All eight high ones were confirmed on the page and corrected | Closed, for recheck |
| (own), high | `dfpr-2024` does not apply to spending from Defence Services Estimates (Rule 21(2)(b)). It was recorded as applying to MoD | Corrected in three records |
| (own), high | The higher limits for scientific bodies also cover institutes under any Ministry with post-graduate courses or research, so "not for the Army" was too wide | Corrected in three records |
| (own), high | `doe-alb-2026-11` now states the rule: more than 30 per cent below the estimate must be examined, and is not in itself a ground for rejection | Corrected |
| (own), high | Global tenders: the exception in the rule, the deciding authority and the limits of the 2021 clarification added | Corrected in three records |
| (own), high | `dpm-2025-vol1` states which manual governs a running case; `doe-force-majeure-2026-04` states the cause test | Corrected |
| (own) | The debarment order of 08.05.2026 says the four DoE manuals are deemed amended. The link is now `amends`, not `clarifies` | Corrected |
| **E-3**, high | The emergency rule says again that only Indian goods may be bought this way unless Raksha Mantri approves (DPM Vol. I, p 47, para 2.8.1) | Corrected |
| E-4 | The CVC Master Circulars file was fetched in batch 8. The validator now refuses `staged` when no file is held, with a negative test | Corrected |
| E-5 | `release_manifest.py verify` prints what it does not check, and `OFFLINE.md` tells the owner to read `README.md` first | Corrected |
| WP-D | `coverage.json` maps 32 buying questions to their sources, conflicts and gaps. The check fails if a current rule or an open conflict is left out, or a gap is hidden | New |

## Conflicts and citations, batch 10

| Finding | Correction | Status |
|---|---|---|
| (own) | All 156 current rules with a file held were compared with others on the same subject. 54 new conflicts were found, making 86 open. The same automated assessor then compared the deciding statements with the page text and found none wrong. No person has checked them. Large manuals were compared on the topic pages only | New, for check |
| (own) | [`registry/conflicts.md`](../registry/conflicts.md) lists them for a person to rule on, with 20 to settle first | New |
| (own) | The same 156 rules have now been searched for dated orders that they cite. 76 cited orders are still not found | New, for check |
| (own) | A page number could point into an older copy of a document. `conflicts.json` and `questions.json` now name the file by SHA-256, and the validator refuses them if a different file is relied on. Two negative tests | New |
| (own) | `dpiit-ppp-mii-2024-07` said that no DPIIT copy was found, though one is held and relied on | Corrected |
| (own) | Passages that mislead when quoted alone: 22 before, 87 now. The new ones were read by sub-agents, and a sample was checked | New, for check |

## New files, batch 11

| Finding | Correction | Status |
|---|---|---|
| (own) | `mod-echs-2019-07`, cited by DFPDS 2026, was recorded as not public. It is on the DESW website, and its file is now held | Corrected |
| (own) | New: `mod-echs-na-medicines-2022-03`, limits for repaying patients who buy medicines themselves | New, for check |
| (own) | CAG's list of defence reports shows nothing later than 2017, so `cag-army-28-2025` stays without a file | Open |

## Private storage and corrections, batch 12

Answers the recheck at `f0a307a`. Each correction was compared with its page by a sub-agent. The assessor read all the new text and compared the high-severity items with their pages. No person has checked them.

| Finding | Correction | Status |
|---|---|---|
| F-1, high | `conflicts.md` and each DPM referral say what a buyer may do once a conflict is referred (DPM Vol. I, p 27) | Closed by the independent check |
| F-2 to F-7, high | Allied firms, land border exemptions, scope of QCBS, global tender route, imported goods and the 50-worker limit corrected in notes, conflicts and passages | Closed, for recheck |
| F-8 | Three missing orders are held and now linked. The fourth was a misread date and is corrected, with a reason. A full search also found two CVC circulars held, cited in eight places. 69 cited orders are still not found. The startup order "of 29.09.2016" stays missing until a person confirms the misprint | Closed, for recheck |
| F-9 | `single-seller-on-gem` leaves the point open | Closed, for recheck |
| F-10 | Both corrupted notes rewritten. All 313 notes were searched for the same fault; two had a doubled full stop | Closed, for recheck |
| F-11, F-12 | The history check refuses a conflict, a conflict's source or a cited order that vanishes without a reason. The validator refuses `discovered` for a held file | Closed by the independent check |
| Annex | 42 notes, 40 conflicts and 26 passages corrected. None was rejected | Closed, for recheck |
| S-1, high | The dataset is the private master store. The release tool refuses it as a destination, with a test | Closed by the independent check |
| (own) | 152 files stored privately and read back. `storage.json` records each publisher's policy | Closed by the independent check |
| (own) | The working page reader mixed up scans when agents ran in parallel, and opened a mirror copy of three orders. Fixed. Scanned pages were read again, and three new page numbers for the 2024 Make in India order were put right before publication | New, for check |

## Second recheck, batch 13

Answers the 18 points found at `e3592dd`. The assessor compared each one with its page. All 18 were right. No person has checked them.

| Finding | Correction | Status |
|---|---|---|
| G-1, G-2 | The Works and Consultancy notes name the reprinted debarment guidelines, which still have the old text | Closed, for recheck |
| G-3, G-4 | Land border: control by other means, and citizens of such a country. OSH Code: security, cleaning and similar services are not core activities | Closed, for recheck |
| G-5 | The bid security passage no longer decides the open point | Closed, for recheck |
| G-6 | The steel amendment of 07.08.2026 is recorded as not found, after a web search and a look at the Ministry's policy page | Closed as a record; order not found |
| G-7, G-8, G-10, G-11 | Three conflicts corrected: heads of research bodies, the DPSU rule on its own, the link to `integrity-pact-threshold`, and the words on a declared crisis | Closed, for recheck |
| G-9 | S.O. 2332(E) was found on the BIS website and is held as `qco-protective-textiles-2023-05`. It sets the start at 07.10.2023, so the count of 180 days was wrong and is removed | Closed, for recheck |
| G-12 to G-17 | Six passages corrected | Closed, for recheck |
| G-18 | Five citation rows now give page 1 | Closed, for recheck |
| H-1 (raised at `6dc171f`) | The Works note now gives PDF pp 231-236 for the reprinted debarment guidelines. Para 8.7.2 ends on p 236, just before para 8.8 | Closed, for recheck |
