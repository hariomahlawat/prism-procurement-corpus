# Gap register, 25 December 2026

Each gap states what is missing, why it matters to an Army buyer or IFA, and what would close it. Status values refer to `registry/discovery.json`.

## 1. Documents known to exist but not obtained

| Gap | IDs | Cause seen on 25 Dec 2026 | To close |
|---|---|---|---|
| Current Defence Audit Code and Defence Accounts Code, financial advice circulars and compendia, CGDA letters | `defence-audit-code-2022`, `defence-accounts-code-2022`, `defence-accounts-code-2025`, `ifa-financial-advice-*`, `ifa-fac-*`, `ifa-saransh-2017-01`, `cgda-*` | cgda.nic.in resets the connection, and about 36 other Defence Accounts addresses do not answer | Download from an Indian network, or ask CGDA. **Largest Army gap.** |
| **The current IFA procedure** | `ifa-manual-2020`, `cgda-ifa-manual-withdrawal-2022` | CGDA lists the 2020 manual as withdrawn in 2022. What replaced it is unknown. The Army IFA manual now held dates from the DPM 2006 period and is history only | Ask CGDA which manual or instructions apply today |
| DPM 2009: the 2010 Supplement and Amendment 1/2015 | `dpm-2009-supplement-2010`, `dpm-2009-amendment-1-2015` | DPM 2009 itself is now held, from the CDA Guwahati site. The two later changes return 404 or reset | Ask MoD (Finance). Still needed: the DPM 2025 issue order, para 6, keeps RFPs issued up to 31 Oct 2025 under DPM 2009 |
| Defence Works Procedure | `defence-works-procedure-2020` | Only document-sharing uploads found; not used | MoD copy. DFPDS 2026 Army Schedule 12 has no table and defers to it |
| MoD letters cited in DFPDS 2026 | `mod-dma-gsii-2022-10`, `mod-qs-2018-07`, `mod-echs-*`, `adb-ird-sop-2023` | No public copy | May be internal. Do not add unless MoD publishes them |
| CAG Army reports 13 of 2018, 16 of 2019, 11 of 2024 and 28 of 2025, full reports | `cag-army-13-2018-press`, `cag-army-16-2019-press`, `cag-army-11-2024-press`, `cag-army-28-2025` | Only press briefs are held. The CAG defence listing seen stops at 2017 | CAG website or printed reports |
| CAG Reports 19 of 2015 (Army) and 5 of 2017 (performance audit) | `cag-army-19-2015` | Each file is one page that refers to the printed version | Printed report |
| MSE order amendments of 2021 and 2022 | `mse-order-amend-2021`, `mse-order-amend-2022` | dcmsme.gov.in has an incomplete certificate chain; TLS checks were not switched off | Gazette copies |
| GeM: overview, GTC v1.28, and the current rules on service terms, reverse auction, PAC, MSE and Make in India filters, L1 and forward auction | `gem-*` | gem.gov.in is unreachable and its file host blocks access from outside India. No current public copy found. The 2018 handbook and incident manual are history only | A person in India opens the addresses |
| GeM Incident Management Policy, from 09.06.2026, and two earlier versions | `gem-incident-management-*` | gem.gov.in is unreachable. GeM's file host says it is "configured to block access from your country". This was not worked around | A person in India opens the registered addresses |
| CVC circulars, including 05/01/22 and 09/09/23 on the Integrity Pact | `cvc-cte-common-irregularities-2002`, `cvc-manuals-updation-2026-03` | cvc.gov.in and the mirrors unreachable or 404. The CVC papers now held come from other public bodies, so their current status is unverified. All earlier CVC procurement guidelines were withdrawn in July 2022, but old copies are still posted elsewhere | CVC website |
| DRDO procurement manual and ToT policy | `drdo-*` | drdo.gov.in resets | Comparative only; low priority |
| DFPDS 2021 and its amendments | `dfpds-2021`, `dfpds-2021-amend-04` | MoD addresses return 404; only a document-sharing copy was found, not used | Needed for sanctions given between 2021 and June 2026 |
| Performance security OM of 29.12.2023 | `doe-perf-security-2023-12` | Named and replaced by the OM of 01.01.2024; not on the DoE list | History only |

Also cited in DFPDS 2026, with no public copy found and not registered as separate documents: MoD letters 75681 ADG Mov(Budget)/1277/D(QS)/2006 (27.03.2006); 7109/18/DPR/SP-MoD (09.10.2018); 25(01)/2014/US(WE)/D(Res)-Part-I (04.08.2014); 15(14)Misc/2017-D(GS.II) (04.05.2018); 278038/Doc/R&D Proj/SOP/1933-C (29.12.2003); and a letter of 15.10.2003 on security systems. Two others named here earlier have since been found: `mod-desw-dgr-powers-2018-05` and `doe-conferences-2018-05`. The powers in the letter of 04.08.2014 are reproduced in `mod-echs-alc-drugs-2025-04` (p 11). Every cited order checked so far, with its position, is in [`citations.json`](citations.json).

**Army works powers.** DFPDS Schedule 12 has no table. The current powers are in `defence-works-procedure-2020-amend-2026-06` (p 5, a poor scan: read the image). The Defence Works Procedure 2020 itself is still missing because mes.gov.in does not connect.

DoE orders seen only as citations: F.7/10/2021-PPD of 08.06.2021 (replaced by Order No. 4 of 23.02.2023); F.4/1/2022-PPD of 29.08.2022 (global tenders for IT hardware and software); F.6/2/2023-PPD of 13.01.2023 (when goods are handled as works); 14(37)/2015-E.II.A of 12.07.2024 (who may sign contracts).

**Make in India, MSE, IT and product orders.** Not obtained: MeitY orders of 06.12.2019 (cyber security), 07.09.2020 (electronics), 06.03.2024 (CCTV) and 20.11.2026 (IT products, starting about May 2027); the MeitY circular W-43/11/2021-IPHW of 26.11.2025 on CCTV software; the second DDP list of 05.10.2020; the Power order of 16.11.2021; the steel amendment of 07.08.2026; the DPIIT clarification of 20.06.2019; MeitY's model tender documents; three e-waste amendments; and the KVIC, handloom and TRIFED circulars. Certificate errors on eGazette, dcmsme, CPCB and one DPIIT site caused most of these. TLS checks were not switched off.

### Coverage of the DoE circulars list

The [DoE list](https://doe.gov.in/orders-circulars/459) had 207 entries on 25 December 2026. 118 entries are registered, 10 have the same bytes as a registered document, 10 repeat another entry, and **69 are not registered**: training notices, closed consultations and settlement schemes, ended medical exemptions, replaced manuals and matters outside Army revenue procurement. Until the second check (finding C-1), most of these had been sorted by title alone, although this page said otherwise, and five orders were wrongly left out. The opening text of every unregistered entry has now been read. Three were left open and are now settled on the advice of the independent check: entry 83 repeats entry 84, 187 is left out, and 200 is registered as background. Every entry, with its result and reason, is in [`doe-circulars-list-2026-12-25.json`](evidence/doe-circulars-list-2026-12-25.json). The decisions are automated and can be reversed.

The list is itself incomplete. Three OMs for scientific ministries (F.20/42/2021-PPD of 20.05.2024, July 2024 and 05.06.2025) are not on it and came from other public bodies' sites. **Their higher limits apply to DRDO and the bodies they name, and to institutes under any Ministry that run post-graduate courses or research. They do not apply to Army headquarters, formations and ordinary units.**

## 2. Latest version not certain

- **MoD manuals.** The MoD sites load their lists by script and refuse automated browsers. DPM, DFPDS and DFPM were found, but no complete MoD list of amendments could be checked. A search found no amendment to DPM 2025; that is not proof there is none.
- **DFPDS 2026.** Two uploads, June and October 2026, are byte-identical.
- **GFR consolidation to 31.01.2026.** Page 35 still prints the old Rule 151. It must be read with the OMs of 05.05.2026 (Rule 310) and 08.05.2026 (Rule 151).
- **DPM 2025 Vol. I, para 1.4.1** refers to the Goods Manual 2024 and to the earlier Consultancy and Other Services manual. DoE issued new Consultancy and Non-Consultancy manuals in 2025. Whether the DPM reference moves to them is a decision for MoD.
- **Performance security.** DoE set 3 to 5 per cent on 01.01.2024; DPM 2025 para 6.28.1 says 3 to 10 per cent and ties the band to Rule 171(i) "as and when" it is revised. A reviewer should decide which applies to an Army case.
- **Buying outside GeM.** The OM of 11.06.2021 ended the earlier exceptions. `doe-gem-outside-2020-01` (para 6), `-2020-08` and `-2020-10` must not be quoted as current rules.
- **Documents on hold.** Some records carry a `hold` with the point to settle. The validator refuses to admit them.
- **GeM GTC.** Version 1.29 of 25.03.2026 is the newest found, from a mirror only.
- **DoE list errors.** The DoE circulars page has wrongly titled entries (serials 54, 85, 113 and 201) and duplicates. Records here follow the document itself, not the list title.
- Many records have currency `unverified`. The current count is in [`readiness.md`](readiness.md).
- **Never compared.** Most rules in force have not been compared with other sources for conflicts. `tools/validate_register.py` prints the count.
- **GFR 2017 changes without a footnote.** 17 places where the consolidation differs from the original without explanation are in [this list](evidence/gfr-2017-unmarked-changes-2026-12-25.json). Rules 158 and 206 matter most.
- **BIS product orders** for bullet resistant jackets, pouches and tactical boots contain no defence exemption. Whether Army purchases are exempt by another order was not established.
- **Files left out for a marking.** Two files found on public sites hold a page headed "Confidential": an old collection of CVC circulars, and a Standing Committee report whose minutes carry the word. They were not kept or registered. The owner can reverse this for the report, which Parliament published.
- **Misleading passages.** 22 passages in the manuals and rules would give a wrong answer if quoted alone: replaced text, sample forms, printing errors and powers that exclude the Army. See [`misleading-passages-2026-12-25.json`](evidence/misleading-passages-2026-12-25.json).
- **Labour codes.** In force from 21.11.2025. A works form in DPM Volume II (PDF p 200) still names the Payment of Wages Act, which they replaced.

## 3. Reuse rights not settled

| Publisher | Position | Effect |
|---|---|---|
| Ministry of Defence | [Policy](https://mod.gov.in/website-policy) requires prior permission by mail. The project owner states that government agencies may use DPM 2025, DFPDS 2026 and DFPM 2026, and that the project will not redistribute them | Settled: held privately for use, never published. DPM 2009, DFPDS 2016 and other MoD items: links only |
| Defence Accounts Department (CDA Guwahati site) | [Policy](https://cdaguwahati.gov.in/pages/copyrightpolicy.html) allows accurate, acknowledged reproduction, except third-party material | Can be proposed, file by file. It does not cover MoD manuals hosted there |
| Department of Expenditure | [Policy](https://doe.gov.in/website-policies) allows accurate, acknowledged reproduction, except third-party material | Can be proposed, file by file |
| CAG | [Policy](https://cag.gov.in/en/page-copyright), similar terms | Can be proposed, file by file |
| DPIIT, MeitY, MSME, GeM, CVC, cgda.nic.in, CCI, CERT-In, DRDO | Not established for each file | Held |
| Copies on other organisations' sites (BHEL, ICAR, Cochin Shipyard, Jal Shakti, NEIGRIHMS and others) | A host's copy gives no right to redistribute | Held; an issuer copy is also needed |

## 4. Text that cannot be trusted without the page image

| Document | Problem |
|---|---|
| `doe-alb-2026-11` | Issuer text layer drops "not" from "not more than 30 per cent below", reversing the rule, and loses the "30" elsewhere in the column |
| `doe-mse-mii-concurrent-2023-05` | One OCR pass read "50%" as "30%" (p 2) |
| `doe-debarment-2026-05` | OCR dropped a whole line (p 3) |
| `dpm-2025-vol1` | Issue order (p 4) and QCBS formulas (p 130) are absent from the text layer; page numbers fuse with the header year |
| `dpm-2025-vol2` | Formula characters doubled (pp 133-134), chart is an image (p 52), 164 private-use glyphs, defective numbering in DPMF 25 as published (p 165) |
| `dfpds-2026` | Cover and back page are images; see the extraction evidence for table traps |
| `gfr-2017-consolidated-2026-01` | Two columns; footnote markers fuse with words |
| `cag-army-15-2017`, `cag-army-19-2016`, `cag-compliance-auditing`, `cci-diagnostic-toolkit`, `certin-sbom-v2`, `dap-2026`, `ddp-mii-notification-2018-06`, `dpiit-ppp-mii-*`, `meity-oss-policy`, `dgads-manual-vol1a`, `dgads-manual-vol1b`, `mse-faq-2022` | Glyph defects or doubled bold text; pages listed in `registry/assessment.json` |
