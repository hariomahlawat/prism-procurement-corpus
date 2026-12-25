# Extended independent assurance report: PR #2

- Reviewed: PR #2 at commit `597dda550d1238976112bb2cbc2b23cea04997b0` (unchanged when last checked on 25 December 2026)
- Reviewer: automated. This is **not** the independent human review that the admission gates require.
- Follows the [first review](2026-12-25-pr2-independent-assurance-review.md), whose 22 findings still stand. New findings here are numbered E1 to E20.

## Recommendation

| Decision | Recommendation |
|---|---|
| Merge PR #2 as a register of **unadmitted** candidates | **CONDITIONAL PASS**, as before |
| Admit any Part B document | **FAIL** |
| Rely on this corpus, with its present gates, to answer procurement questions | **FAIL** |
| Closure of the first review's findings | **NOT ASSESSED**: no corrections have been pushed |

The large files are good copies: the text layers tested are reliable. The risk lies in how the rules fit together. The core rulebooks depend on orders the register does not hold, contradict themselves in places, and take effect on dates the register does not record. The gates test each file alone, so they do not detect any of this.

Nothing was merged, approved or admitted, and the implementation branch was not changed.

### Most important points

1. **The DFPDS tables overstate power for single-tender cases unless a separate rule is applied.** The guidelines halve it. The register and its evidence file do not mention this (E1).
2. **DPM 2025 contradicts itself on Make in India.** Volume I points to the 2024 order; Volume II reprints the 2020 order (E2).
3. **A rule that starts in 2027-28 is recorded as governing, with no start date** (E3). Of 101 governing records, 97 have no effective date.
4. **31 of 34 selected orders cited by the core rulebooks are not registered** (E9).
5. **Four "missing" documents are on an official Defence Accounts site**, including DPM 2009 and the original GFR 2017 (E13).

## 1. The eight Part B documents, DPM and DFPDS

DPM, DFPDS and DFPM are in Part C of the dossier (use only, never published). They are included because the request named DPM and DFPDS.

### What was checked

| Document | Pages | Check made | Result |
|---|---|---|---|
| `gfr-2017-consolidated-2026-01` | 175 | Chapter 6 (procurement) compared word by word with the original 2017 GFR; key pages read as images | Changes match the footnoted orders, except E5 |
| `doe-gfr-rule310-2026-05` | 13 | Every page: text layer against fresh OCR | Agrees |
| `dfpr-annexure1-2026-06` | 9 | Every page: text against OCR, and read as images | Agrees; start date missing from the register (E3) |
| `doe-ncs-2025` | 284 | Every page: text against OCR | No content error found; page 5 has no text layer |
| `doe-consultancy-2025` | 286 | Every page: text against OCR | No content error found; page 4 has no text layer |
| `doe-works-2025` | 299 | Every page: text against OCR | No content error found |
| `doe-goods-2024` | 392 | Main thresholds and clauses compared with GFR and DPM; citations traced | Values consistent; E6 |
| `dfpr-2024` | 140 | Contents, commencement and Annexure I only | Start date 1 April 2024 not recorded |
| DPM 2025, two volumes | - | Main thresholds, cross-references and Appendices A to C | E2, E4, E7, E8 |
| DFPDS 2026 | - | Order, guidelines and list of authorities in the Army tables | E1 |
| DFPM 2026 | - | Implementation order | E1 |

The fresh OCR covered 891 pages. It compared numbers and words such as "not", "except", "shall" and "lakh". Most differences were contents-page dot leaders and footnote numbers. I checked the few that could change meaning against the source text, and the most significant against its page image (Consultancy Manual p 132, where the text correctly has 80% and the OCR misread 30%). This method cannot detect a moved word or a swapped table row.

The two pages without a text layer are forewords. Any text index will omit them.

### Findings

**E1. DFPDS table values cannot be used without the guidelines (High).** DFPDS PDF p 14, confirmed on the page image:

- Para 3.8: powers for single tendering are 50% of the values in the schedules. The listed values are for open, limited and proprietary (PAC) cases.
- Para 3.10: in combined procurement, the lead Service's powers are 1.5 times for two Services and double for more than two.
- Para 3.9: a maintenance or service contract extension is valued together with the original contract.

The dossier and the evidence file mention "multipliers in notes", but not these general rules. A system that looks up a row would give **twice** the correct limit for a single tender. The DFPM order (PDF pp 8 and 9) adds that Ministry powers are also halved, that a value exactly on a boundary belongs to the lower authority, and that standing directives of the Raksha Mantri prevail over DPM, DFPDS and DFPM on that approval procedure.

**E2. DPM 2025 volumes disagree on Make in India (High).** Volume I para 2.1.10 (PDF p 36) says the order of 19.07.2024 is at Appendix B. Volume II Appendix B (PDF pp 21 to 30) reprints the order of 16.09.2020. The 2024 order adds exclusions from local content, including resold imports and repackaged goods. Volume I p 38 reflects them; Appendix B does not. A search that returns Appendix B gives the older rule. The register does not record this.

**E3. A future rule is recorded as if it were in force (High).** The DFPR order of 09.06.2026 takes effect from financial year **2027-28** (PDF p 1). The register marks it `governing` with an empty effective date. Until then, the original Annexure I applies.

**E4. Performance security in DPM is ambiguous (Medium).** DPM para 6.28.1 (Vol I PDF p 167) sets 3 to 10%, to change "as and when" GFR Rule 171(i) is revised. The rule had already become 3 to 5% on 01.01.2024, before DPM was issued. The text does not settle which applies. This needs a Ministry of Defence ruling.

**E5. The consolidated GFR has unexplained changes (Medium).** Rule 158 (PDF p 37) now refers to powers in Rule 140, which concerns works. The original refers to Rule 147. There is no footnote, so this looks like an editing error by the issuer. Rule 206 (Rule 135 to 142) and Rule 151 (Indian Penal Code to Bharatiya Nyaya Sanhita) also changed without a footnote. The consolidation should not be treated as identical to the amending orders.

**E6. The Goods Manual mixes versions (Medium).** Its main text uses the 2024 Make in India order. Its annexed questions and answers (PDF pp 309 and 310) still quote the 2020 version.

**E7. DPM's debarment section predates the 2026 changes (High).** Vol I para 3.7.11 (PDF p 63) reproduces paragraphs of the 02.11.2021 guidelines and relies on Rule 151. Both were amended on 08.05.2026. The register links neither 2026 order to DPM.

**E8. DPM points to a replaced manual (Low).** Vol I para 1.4.1 (PDF p 26) names the 2017 Consultancy and Other Services manual, since replaced by two 2025 manuals. Volume II's appendices A and C are paraphrased, not certified copies, and should not be quoted as the orders themselves.

**Checked and consistent:** GeM limits, global tender limit of Rs 200 crore, advance payment limits of 30% and 40%, and the quality-weighting limits agree between DPM and the DoE rules. At exactly Rs 50 lakh, GFR Rules 161 and 162 overlap; that is in the source.

## 2. Completeness, amendments and supersession

**E9. Core rulebooks cite orders that are not registered (High).** I selected 34 procurement-related or GFR-amending citations and checked each by date and file number. Three are registered. The other 31 are not. The script and full list with page numbers are in [`pr2-extended/`](pr2-extended/closure-output.txt). It matches by date, so its 01.04.2022 hit is a different order.

| Group | Not registered | Why it matters |
|---|---|---|
| Global tender relaxations | 29.10.2020, 12.03.2021, 01.04.2022, 29.08.2022, 23.03.2023, 07.06.2024, 28.06.2024; Cabinet Secretariat 02.05.2022 | Exceptions to the Rs 200 crore rule |
| GFR amendments | 26.07.2017 (Rule 152), 31.07.2017, 19.01.2018 (GeM), 17.02.2020 (Rule 153), 09.10.2020, 03.09.2021, 06.05.2022, 20.07.2022, 18.01.2024, 12.07.2024 | The consolidated text rests on them |
| GeM push-button procurement | 06.09.2022, 11.01.2023 | Current buying method |
| Small enterprises | S.O. 2119(E) 26.06.2020; S.O. 4926(E) 18.10.2022 | Who qualifies, and for how long |
| Make in India | 20.06.2019, 04.03.2021 | Clarifications |
| Integrity Pact | CVC 03.06.2021, 14.06.2023 | Current procedure |
| Others | e-publishing 30.11.2011; ex-servicemen agencies 09.07.2012 and 13.05.2021; consultancy turnover 13.07.2020; prepaid meters 29.07.2021 | Specific cases |

This is a selection, so the real gap may be larger. Some may be obsolete; the register should say so instead of leaving them out.

**E10. The DoE list is only partly covered (Medium).** Of its 207 entries, 129 have no matching web address in the register. Of those, 77 fall on dates with no registered document and are not training notices or drafts. The gap register does not disclose this.

**E11. Relationship data is incomplete (Medium).**

- 48 of 101 governing records have no relation at all.
- 25 links are recorded in one direction only. For example, `dfpr-2024` does not show that it was amended.
- The GFR consolidation is not linked to the debarment OM of 02.11.2021, although its footnotes cite it (PDF pp 35 and 37).
- DFPDS 2026 is not linked to DFPDS 2021, nor DFPM 2026 to DFPM 2015 and 2018. The orders themselves name these predecessors.
- `dpiit-ppp-mii-2020-09` is still `governing`, although a complete revised order was issued on 19.07.2024.

**E12. Currency is claimed for documents never obtained (Medium).** `mse-order-amend-2021` and `mse-order-amend-2022` say no later amendment was found. The project has not obtained either file. DPM Appendix C mentions the 2021 amendment but not the 2022 notifications.

No amendment to DPM 2025, DFPDS 2026 or DFPM 2026 was found by web search. The Ministry of Defence listing could not be read, so this is weak evidence.

## 3. Alternative official sources

**E13. Four missing or unobtained documents were found and downloaded** from the Controller of Defence Accounts, Guwahati ([books page](https://www.cdaguwahati.gov.in/pages/books.html)):

| Document | Register ID | Pages | SHA-256 | Use |
|---|---|---|---|---|
| IFA Army Manual (file dated 2008) | `ifa-army-manual` | 248 | `90c3862165cd5df342271521aa45ef32214c30072bf7ad3025ea53730860ab1c` | Historical |
| DPM 2009 | `dpm-2009` | 413 | `0a97b44809c462493b83319d42c36f7e5e45de99ca574506e8167872b20f6f41` | Transitional: older cases |
| GFR 2017, original | `gfr-2017` | 208 | `5f41d83604a9222b8773e2d93acd2a1ffad12cc12c3309007e30b3e4c4e13a7d` | Base text for checking the consolidation |
| DFPDS 2016 | none | 183 | `e16d656b3a204d06dabf5d554ace13117f2c0d466029004ba968e6f3f5503b04` | Historical |

Cautions:

- This is an official site, but not the issuer of the MoD and Finance documents. Treat it as an institutional mirror.
- Its copyright policy excludes material owned by others. DPM 2009 and DFPDS 2016 stay link-only without MoD permission.
- The DPM 2009 file was created in April 2009, so it lacks the 2010 Supplement and Amendment 1/2015. Search results place both on the [MoD manual page](https://www.mod.gov.in/defence-procurement-manual), which I could not read.
- DFPDS 2016 is not the version replaced in 2026. That was DFPDS 2021, which was not found.

**E14. Defence Accounts Code: do not admit without permission (High).** The 2014 edition on the same site states that it is for the use of the Defence Accounts Department only. A search result shows similar wording for the 2025 edition. The README bars restricted material, but the register does not flag `defence-accounts-code-2025` for this.

**E15. Leads that a person should open.** The servers refused or did not answer automated access, so none is verified:

| Document | Where |
|---|---|
| Defence Works Procedure 2020, marked "not located" | [Military Engineer Services page](https://mes.gov.in/en/content/defence-works-procedure-2020-dwp-2020) and an [amendment to Appendix D](https://mes.gov.in/en/content/amendment-appx-d-defence-works-procedure-2020). Search describes it as a "secure document", so check access and restrictions first |
| Defence Audit Code 2022 | `cgda.nic.in/audit/Defence Audit Code 2022.pdf` |
| CGDA circulars for financial advisers | `cgda.gov.in`, pages `pifaCir` and `allcircular` |
| Air Force and Border Roads IFA manuals (comparative only) | `cgda.nic.in/ifa/manuals/airforce.pdf`, `cgda.gov.in/ifa/ifabr_manual.pdf` |

**E16. GeM.** The July 2018 GeM Handbook is on a [Mahanadi Coalfields page](https://www.mahanadicoal.in/MMmanual/pdf/GeM_handbook.pdf), a public-sector mirror. It is outdated and suitable only as history. For the current terms (v1.29), only the institute mirror already registered could be downloaded. GeM's own copy and the current incident policy could not be reached.

Not found from an acceptable source: a newer IFA manual (only copies on document-sharing sites) and the full CAG Report 28 of 2025.

## 4. Are the quality gates sufficient?

**No.** They suit a file archive. They do not make a reliable rule reference. I tested them with invented admissions, in memory only ([script](pr2-extended/gate_probes.py), [output](pr2-extended/gate-probes-output.txt)).

**E17. The validator accepts each of these (High):**

- the GFR or the Goods Manual admitted without its registered 2026 amendments
- a governing order with no effective date, including the 2027-28 rule in E3
- an effective date in the year 1800
- all relations deleted from an amended rulebook
- two documents that each supersede the other

**E18. Gates missing from the method (High):**

| Missing gate | Problem it would have caught |
|---|---|
| Effective date, end date and transition rule for every governing document | E3 |
| Amendments admitted together with the parent, or the affected paragraphs marked | E7, E17 |
| Every cited order registered, or recorded as obsolete or out of scope | E9 |
| Two-way relations with no loops | E11 |
| Consolidated or reprinted text compared with the original order | E2, E5, E6 |
| General conditions attached to every financial table row | E1 |
| A conflict register, with "refer to the Ministry" as a permitted answer | E2, E4 |
| A check for restriction markings inside the document | E14 |

**E19. Order of precedence is not recorded (High).** DFPDS guideline para 5 (PDF p 15) says government rules, DPM and MoD orders prevail over service procedures and IFA manuals. DPM paras 1.5 to 1.7 cover its relation to GFR and the referral of variations. The register should store this order. Otherwise an older IFA manual could be shown as equal to DPM.

**E20. Nothing tests the answers (High).** The tests cover the tools and the register's form. Before anyone relies on the system, it needs a set of questions with answers agreed by a named finance or procurement officer. Suggested first cases:

1. Single-tender power for a named Army authority (must be half the table value).
2. Performance security for a defence goods contract (must report the ambiguity).
3. Whether resold imported goods count as local content (must use the 2024 order).
4. Budget object head for a 2026-27 purchase (must use the original Annexure I).
5. Which DPM applies to a request for proposals issued in October 2025 (must use DPM 2009).
6. Buying outside GeM without a GeM availability report (must not return the withdrawn exceptions).

## 5. Closure of the first review

No commit has been pushed to PR #2 since the first review, so there is nothing to verify. I reran the PR's own checks on the same commit: 25 of 25 tests pass, and the validator reports 152 discoveries, 180 assessments and 0 admissions. All 22 findings remain open.

When corrections arrive, each finding will be checked against the files and by rerunning the [original probes](pr2-review/probes.py), the new probes and the PR's tests. A statement that a finding is closed will not be accepted as evidence.

## Recommended order of work

**Before merge** (in addition to the first review's conditions)

1. Record the start dates in E3 and for `dfpr-2024`.
2. Add the single-tender and combined-procurement rules to the DFPDS evidence file (E1).
3. Record the conflicts in E2, E4 and E5 as known issues.
4. State the coverage gaps in E9 and E10 in the gap register.

**Before any admission**

5. Add the gates in E18 and the refusals in E17.
6. Register the missing orders, starting with global tender relaxations and GFR amendments.
7. Register the Guwahati copies as institutional mirrors.

**Before anyone relies on the answers**

8. Build and pass the question set in E20, approved by a named officer.

**Decisions for the project owner**

- Ask the Ministry of Defence which performance security range applies (E4) and to correct Appendix B (E2).
- Decide whether Defence Accounts Department codes stay out of the corpus (E14). I recommend that they do unless CGDA gives written permission.
- Ask someone to open the E15 pages in a browser.

## Limits

- This reviewer comes from the same family of AI models as the tool that prepared the PR, so the two could share mistakes.
- DPM, DFPDS, DFPM, the Goods Manual and DFPR 2024 were **not** read in full. The Navy, Air Force, IDS and medical schedules of DFPDS were not checked.
- The GFR comparison covers Chapter 6 only.
- The CGDA, GeM, CVC and MES sites could not be reached, and the MoD listing could not be read. Statements about them rest on search results.
- Comments on conflicting provisions are observations for a competent officer, not legal rulings.
- No Ministry of Defence document or full text is stored in this repository.

## Repeat the checks

```
python3 reports/pr2-extended/gate_probes.py PATH_TO_PR_CHECKOUT
python3 reports/pr2-extended/closure.py PATH_TO_PR_CHECKOUT/registry/discovery.json GFR=gfr.txt Goods=goods.txt
```

Create the text files with `pdftotext -layout`.
