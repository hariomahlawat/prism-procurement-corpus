# Reviewer dossier: proposed admissions, 25 December 2026

**Nothing here is admitted.** `registry/admitted.json` is empty. These are proposals from an automated assessor, which cannot approve its own work. An independent human reviewer has to open each file, check the locations below and record the decision.

Every document below comes from doe.gov.in. Its [website policy](https://doe.gov.in/website-policies) allows free reproduction if it is accurate, not misleading and prominently acknowledged, and excludes third-party material. The reviewer must confirm that this covers each file.

**None of these can be admitted yet.** Each still needs: (1) text verified by a person, because every Part A file is a scan and OCR is not evidence of wording; (2) a decision for that file in `registry/rights_review.json`, including what to do about officials' names, signatures, telephone numbers and email addresses; (3) a named person in `registry/reviewers.json`, which only the project owner can add. Per-page results are in `registry/evidence/part-a-pages-2026-12-25.json`.

"Pages" are PDF pages. "Compared" means the automated assessor looked at the rendered page beside the OCR output. That is not verification.

## How to review one document

1. Download it from the address in `registry/assessment.json` and confirm the SHA-256.
2. Check the title, number, date and signature on the page image.
3. Check every location listed here, then all numbers, tables, provisos and footnotes.
4. Recheck the DoE circulars list for a later amendment.
5. Correct and sign the verified text, and record its SHA-256.
6. Decide the reuse and personal-details questions in `registry/rights_review.json`.
7. Add the admission entry, naming yourself as reviewer, and run `python3 tools/validate_register.py`. It refuses an incomplete entry.

## A. Proposed for human review: every page image was compared with the OCR by the automated assessor

### Amendment relating to Abnormally Low Bids in procurement manuals

- ID: `doe-alb-2026-11`; dated 2026-11-09; 3 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM2222026_09112026.pdf>
- SHA-256: `45fb0167d5a3d7a3c78b987ef7987c634a75c33b9c429308bfec0949422d08ee`
- Checked: All 3 pages
- Look at: p 2, table, amended column: page image reads "not more than 30 per cent below". The issuer's own text layer drops "not", loses the "30" elsewhere in the column and clips words. Use the page image. p 2 also has the source typo "forautomatic". **Defence use:** the OM amends the four DoE manuals; DPM 2025 has no matching provision, so its use in a DPM case needs a finance ruling.
- Linked: amends `doe-goods-2024`; amends `doe-consultancy-2025`; amends `doe-ncs-2025`; amends `doe-works-2025`

### Amendment in GFR Rule 151 regarding debarment

- ID: `doe-gfr151-2026-05`; dated 2026-05-08; 4 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM_262026i_08052026.pdf>
- SHA-256: `0d47250b36432be4a3982159bf852e7f1c44f85b4abd7c36cabbb2099396fa4b`
- Checked: pp 1-3 (p 4 blank)
- Look at: Replaces Rule 151. The GFR consolidation still prints the old rule.
- Linked: amends `gfr-2017`; amends `gfr-2017-consolidated-2026-01`; amends `doe-goods-2024`; amends `doe-consultancy-2025`; amends `doe-ncs-2025`; amends `doe-works-2025`

### Force Majeure Clause

- ID: `doe-force-majeure-2026-04`; dated 2026-04-29; 2 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM132026_29042026.pdf>
- SHA-256: `fb5c8a3df9ded4cb70534f9b543f421dd20c9b290ce89f4344c3cc7a6f2b60d9`
- Checked: Both pages
- Look at: Extension of not less than 2 and not more than 4 months; obligations due on or after 28 Feb 2026; valid only if "the parties to the contract" were not in default on 27 Feb 2026 (not the contractor alone).

### Amendment in General Financial Rules, 2017 (procurement thresholds)

- ID: `doe-gfr-amend-2024-07`; dated 2024-07-10; 10 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM_1_3_2024_PPD_dated_10_07_2024.pdf>
- SHA-256: `e567a567c856530b35334b35eab05b0c48c6c2edccee55309e03fceab37a5836`
- Checked: All 10 pages, read twice
- Look at: All 13 entries change an amount: Rules 133(1), 133(2), 133(3), 139, **149 (GeM)**, 154, 155, 161, 162, 173(xxii), 183, 201, 218. Rule 149, pp 3-4: direct purchase Rs 25,000 to 50,000; comparison of three sellers up to Rs 5,00,000 becomes 10,00,000; bidding above that. Many amounts are in words. Rule 201 rises five times (10 to 50 lakh); the others double. All pairs are listed in `registry/evidence/part-a-pages-2026-12-25.json`. Rules 161, 162, 183 and 201 also change where tenders are published. p 10 para 2: separate relaxation for scientific ministries continues.
- Linked: amends `gfr-2017`; consolidated_in `gfr-2017-consolidated-2026-01`; companion `doe-scientific-2024-05`

### Amendment in GFR 2017 Rule 171(i) - Performance Security

- ID: `doe-perf-security-2024-01`; dated 2024-01-01; 2 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Amendment_in_General_Financial_Rules_2017_Rule_171_i_Performance_Security_Regarding.pdf>
- SHA-256: `288f87c9d25f8e2f9ddee849826debd7369d010a52dec3bc335990a14f0aa0a1`
- Checked: Both pages
- Look at: Rule 171: 3 to 5 per cent, **only** for goods, consultancy and non-consultancy services. Para 4: for works, performance security plus security deposit or retention stays at 3 to 10 per cent. Expressly supersedes an OM of 29.12.2023, not found. DPM 2025 Vol. I para 6.28.1 uses 3 to 10 per cent for defence, so the two must not be merged.
- Linked: amends `gfr-2017`; supersedes `doe-perf-security-2023-04`; consolidated_in `gfr-2017-consolidated-2026-01`; supersedes `doe-perf-security-2023-12`

### Proportionality in Performance Security for multiyear service contracts

- ID: `doe-perf-security-multiyear-2023-05`; dated 2023-05-24; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Proportionality_in_Performance_Security_for_multiyear_service_contracts.pdf>
- SHA-256: `2f59bf9e7bb36d8bdb5541d2d3ab5a2f1a2ca5f4b003ac5c0df03a9471db6675`
- Checked: 1 page, compared with the OCR on 25 December
- Look at: Paras 4 and 5: performance security may be reduced in proportion to the remaining service period.

### Restrictions under Rule 144(xi) of GFR 2017 - Order (Public Procurement No. 4)

- ID: `doe-rule144xi-order4`; dated 2023-02-23; 14 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Order_Public_Procurement_No_4_Restrictions_under_Rule_144_xi_of_the_General_Financial_Rules_GFRs_2017_0.pdf>
- SHA-256: `813f7f1a972ae3da4c6060e55001b0f69af88d0bfbb83403e8912c20a458b668`
- Checked: All 14 pages
- Look at: Supersession paragraph and the definition of "beneficial owner"; Defence is listed as a Category-I sensitive sector.
- Linked: supersedes `doe-rule144xi-2020-07`; supersedes `doe-rule144xi-2021-02`; supersedes `doe-rule144xi-2021-03`; supersedes `doe-rule144xi-order2-2020-07`; supersedes `doe-rule144xi-order3-2020-07`

### Amendment to Rule 144(xi) of the GFRs 2017

- ID: `doe-rule144xi-amend-2023-02`; dated 2023-02-23; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Amendment_to_Rule_144_xi_of_the_General_Financial_Rules_GFRs_2017_0.pdf>
- SHA-256: `cc99640f6d68bc9b29eee0bfbc3776436f4b773f66479ef3448cfe232baea0a5`
- Checked: 1 page
- Look at: Amended Rule 144(xi) text.
- Linked: amends `gfr-2017`; companion `doe-rule144xi-order4`; consolidated_in `gfr-2017-consolidated-2026-01`

### Guidelines for Arbitration and Mediation in Contracts of Domestic Public Procurement

- ID: `doe-arbitration-mediation-2024-06`; dated 2024-06-03; 6 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Guidelines_for_Arbitration_and_Mediation_in_Contracts_of_Domestic_Public_Procurement.pdf>
- SHA-256: `1dae9954abf1226451eab8be5c41374ccc341c28db8b4fb63b35b8aef2aaecdb`
- Checked: All 6 pages, compared with the OCR on 25 December
- Look at: p 3 para 7(ii): the Rs. 10 crore limit is the value of the dispute, not of the contract. Para 7(iii), pp 3-4: a wider clause needs recorded reasons and approval by the Secretary, or an officer not below Joint Secretary with delegated authority. p 5 para 8: the same level may authorise general or case-specific changes. OCR misnumbers paras 3 and 5.

### Insertion of Rule 227A in GFR 2017 - Arbitration Awards

- ID: `doe-rule227a-2021`; dated 2021-10-29; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Insertion_of_Rule_227A_in_General_Financial_Rules_2017-Arbitration_Awards.pdf>
- SHA-256: `09759d0d352b70790ee524651a62300a2943e37c9782aa895cf494156b52fe27`
- Checked: 1 page
- Look at: 75 per cent of the award against a bank guarantee; the guarantee does not cover later interest.
- Linked: amends `gfr-2017`; consolidated_in `gfr-2017-consolidated-2026-01`

### Amendment in GFR 2017 - Acceptance of electronic Bank Guarantee

- ID: `doe-epbg-2022-08`; dated 2022-08-05; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Amendment_in_General_Financial_Rules_2017_Acceptance_of_electronic_Bank_Guarantee.pdf>
- SHA-256: `baff2b932e8fb49012040725646739f3b148645c6426b193649f9b826fb63425`
- Checked: 1 page
- Look at: Rules 170(i) and 171(i).
- Linked: amends `gfr-2017`; consolidated_in `gfr-2017-consolidated-2026-01`

### Amendment to GFR 2017 - stagewise return of Bid Security/EMD

- ID: `doe-bid-security-return-2022-04`; dated 2022-04-01; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Amendment_to_General_Financial_Rules_2017_to_include_stagewise_return_of_Bid_SecuritY.pdf>
- SHA-256: `2595ef011266bc03adb05c20292253c0c5437eb8e134696a10886d5c08c8192c`
- Checked: 1 page
- Look at: Rule 170(ii); 30 days after the first-stage result.
- Linked: amends `gfr-2017`; consolidated_in `gfr-2017-consolidated-2026-01`

### Amendment to GFR 2017 - Insurance Surety Bonds as Security Instrument

- ID: `doe-surety-bonds-2022-02`; dated 2022-02-02; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Amendment_to_General_Financial_Rules_2017_0.pdf>
- SHA-256: `683ca936f66ada0f4727912238236ab5623388d8206361acb3a90622a75a6254`
- Checked: 1 page
- Look at: Rules 170(i) and 171(i).
- Linked: amends `gfr-2017`; consolidated_in `gfr-2017-consolidated-2026-01`

### Uploading/Sharing of Contract Award details on electronic Portals

- ID: `doe-award-details-2023-10`; dated 2023-10-23; 2 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Uploading_Sharing_of_Contract_Award_details_on_electronic_Portals_0.pdf>
- SHA-256: `78d032f725292ebdfcb88e7b303a3e5d93613577008554b66bdff5025019ff5f`
- Checked: Both pages, compared with the OCR on 25 December
- Look at: Six-month delay applies to declared commercial re-sale cases only.

### Adoption of Producer Price Indices in place of WPI in price escalation clauses

- ID: `doe-ppi-2026-07`; dated 2026-07-13; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM152026_13072026.pdf>
- SHA-256: `54f3a4a430cc0f5b167da66695c7727b61206d23589c98758fa5da4482bf08d1`
- Checked: 1 page, compared with the OCR on 25 December
- Look at: Encourages PPI in place of WPI "once PPI becomes available". Paragraph number 3 appears twice in the source.

### Amendment to the Manual for Procurement of Works (Second Edition, 2025)

- ID: `doe-works-amend-2026-06`; dated 2026-06-18; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM392026_18062026.pdf>
- SHA-256: `8ea11b2d2f01d0ced508b81a85bca3df573cee080df9ddd4526ec79c6aba0c27`
- Checked: 1 page, compared with the OCR on 25 December
- Look at: Corrects two cross-references: 4.16.2 to 4.5 and 2.9-1 to 2.9-2.
- Linked: amends `doe-works-2025`

### Instructions regarding timely payment of wages/salary to manpower engaged as per Code on Wages, 2019

- ID: `doe-wages-2026-05`; dated 2026-05-08; 3 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM_262026_08052026.pdf>
- SHA-256: `efb2c01304edeff6809d7fd15a59cd20032266c59ec99a770aaec41c54a810db`
- Checked: All 3 pages
- Look at: p 2 table of wage payment time limits. p 3: contractor's bills by the 10th, payment by the 15th of the month; direct payment to workers by the principal employer if payment is badly delayed; blacklisting under Rule 151.

### Amendment in General Instructions on Procurement and Project Management

- ID: `doe-project-management-amendment-2024`; dated 2024-03-08; 2 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Amendment_in_General_Instructions_on_Procurement_and_Project_Management.pdf>
- SHA-256: `9f0aeed56cffdf0625251b040ca8345346da1ed3cfb12e7c74ebe224b5a44fdd`
- Checked: Both pages
- Look at: IIT and IISc directors may declare Quality Oriented Procurement only on or before **31.03.2027**, then review. Para 15.2.3(vi), on who may sit on the Special Technical Committee, is **deleted**. p 1 "Para 5(vi)" was read by OCR as "(vi)".
- Linked: amends `doe-project-management-2021`

### Procurement of Goods and Services through GeM

- ID: `doe-gem-outside-2021-06`; dated 2021-06-11; 1 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Procurement_of_Goods_and_Services_through_Government_e-Marketplace.pdf>
- SHA-256: `3a828d3bb75834859e597fee8e24cdaddb36d640e4b80cc492a92e7407abaaff`
- Checked: 1 page
- Look at: The rule in force: a GeMAR&PTS ID "in all cases of procurement outside GeM". It ends every earlier exception.
- Linked: amends `doe-gem-outside-2020-01`; supersedes `doe-gem-outside-2020-10`; supersedes `doe-gem-outside-2020-08`

## A (on hold). Not proposed until the point named is settled

### Guidelines on Debarment of Firms from Bidding - amendment

**On hold:** The date written beside the signature on p 2 appears to read 08/6/26, while the OM is typed 08.05.2026. Confirm the issue date with DoE.

- ID: `doe-debarment-2026-05`; dated 2026-05-08; 9 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/OM_262026ii_08052026.pdf>
- SHA-256: `8e9436aa643e93322fd4043ed87e179b0530a9098f8ef1a925010efdade24b88`
- Checked: All 9 pages
- Look at: **Date:** typed 08.05.2026, but the date written beside the signature on p 2 appears to read 08/6/26. **Old text inside:** pp 3-9 reprint the 2021 guidelines without the changes; for paras 5b, 5h and 11 use pp 1-2 only. OCR lost one full line on p 3, quoted Rule 151(ii). Paragraph numbers 14-16 repeat in the source on p 8.
- Linked: amends `doe-debarment-2021`; amends `doe-goods-2024`; amends `doe-consultancy-2025`; amends `doe-ncs-2025`; amends `doe-works-2025`

### QCBS Method in Procurement of Works and Non-Consultancy Services

**On hold:** Currency: confirm whether the OM still adds anything to the 2025 manuals.

- ID: `doe-qcbs-2023-11`; dated 2023-11-01; 2 pages, scanned; currency: `unverified`
- Source: <https://doe.gov.in/files/circulars_document/Quality_cum_Cost_Based_Selection_QCBS_Method_in_Procurement_of_Works_and_Non_Consultancy_Services_NCS.pdf>
- SHA-256: `47d5d85ff4a5c5a1b0d6fdf8aa240ca7bfb6212c71dcd7ee6dc93454dbc25ddd`
- Checked: Both pages
- Look at: No weights are given. Para 3: works of any value may use QCBS under the Quality Oriented Procurement (QOP) procedure; non-consultancy services above Rs 10 crore follow the QOP procedure, up to Rs 10 crore the 2021 general instructions. Compare para 4.3.2 of the 2025 Non-Consultancy Manual.
- Linked: companion `doe-project-management-2021`; companion `doe-ncs-2025`

### Concurrent application of PPP-MSE Order 2012 and PPP-MII Order 2017

**On hold:** Body and worked example can lead to different quantities, and both parent orders have since been amended. Needs a finance ruling.

- ID: `doe-mse-mii-concurrent-2023-05`; dated 2023-05-18; 4 pages, scanned; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Concurrent_application_of_Public_Procurement_Policy_for_Micro_and_Small_Enterprises_Order_2012_and_Public_Procurement_Preference_to_Make_in_India_Order_2017_0.pdf>
- SHA-256: `e7a10eb205d00beb0bd91ea0d92d2253a51a1ee603ed46470de20e8dcc1dc742`
- Checked: All 4 pages
- Look at: p 2 para 4c(a)(iv) reads "50%". **Main difficulty:** the body can be read as giving 12 where the worked example on p 4 gives 19. The MSE Order 2012 and the Make in India Order it cites were amended later.
- Linked: companion `mse-order-2012`; companion `dpiit-ppp-mii-2020-09`

### Amendment in GFR 2017 - Global Tender Enquiry (Rule 161(iv))

**On hold:** Read the later exemptions and consolidated instructions with it; which of them still apply has not been settled.

- ID: `doe-gte-rule-2020-05`; dated 2020-05-15; 2 pages, scanned; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/circulars_document/Global_Tender_Enquiry.pdf>
- SHA-256: `e67968a09d9dc82bb5857e17543015f7ab0a317528a84286b00069cfdbd1acfe`
- Checked: Both pages
- Look at: Rule 161(iv)(b): no global tender up to Rs 200 crore "or such limit as may be prescribed" by DoE. The proviso on p 2 continues a table cell from p 1. Read with the later exemptions and consolidated instructions linked below.
- Linked: amends `gfr-2017`; consolidated_in `gfr-2017-consolidated-2026-01`; companion `doe-gte`; companion `doe-gte-clar-2020-08`; companion `doe-gte-clar-2021-03`; companion `doe-gte-clar-2021-04`; companion `doe-gte-consolidated-2021-06`; companion `doe-gte-consolidated-2021-08`; companion `doe-gte-2021-09`; companion `doe-gte-2023-04`; companion `doe-gte-drugs-2025-01`; companion `doe-gte-medical-devices-2025-02`

### Procurement of Goods/Services through GeM - GeM availability report (GeMAR&PTS)

**On hold:** Para 6 has been withdrawn. Must not be offered as a current rule unless para 6 is marked as withdrawn beside it.

- ID: `doe-gem-outside-2020-01`; dated 2020-01-23; 2 pages, scanned; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/circulars_document/Procurement_of_Goods_Services_through_Government_e-Marketplace.pdf>
- SHA-256: `419e2dbc10fc495c4c7fb68309087a47fb52574041c8197d6c6659c5fa2e5a0a`
- Checked: Both pages, compared with the OCR on 25 December
- Look at: **Para 6 is withdrawn.** It allowed screenshots instead of the GeMAR&PTS ID. Paras 4-5 introduce the report from 01.07.2020.
- Linked: amended_by `doe-gem-outside-2020-10`; amended_by `doe-gem-outside-2021-06`; amended_by `doe-gem-outside-2020-08`

### Procurement of Goods & Services through GeM and outside GeM

**On hold:** Its only operative exception has been withdrawn. Admit, if at all, as history.

- ID: `doe-gem-outside-2020-10`; dated 2020-10-23; 1 pages, scanned; currency: `superseded`
- Source: <https://doe.gov.in/files/circulars_document/Procurement_Goods_Services_through_GeM_outside_GeM.pdf>
- SHA-256: `a6b8aff5e745bfd504795c6e40963b9c1fe158661368a0d96d1aa68c96d80456`
- Checked: 1 page
- Look at: **Withdrawn.** Its urgency exception ended on 11.06.2021.
- Linked: amended_by `doe-gem-outside-2021-06`; superseded_by `doe-gem-outside-2021-06`

## B. Large documents: sample checked, full review still needed

### General Financial Rules 2017, updated through 31 January 2026

- ID: `gfr-2017-consolidated-2026-01`; dated 2026-04-09; 175 pages, digital; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/circulars_document/GFRupdatedupto31012026.pdf>
- SHA-256: `7f9fb511b47360ecd3c08280c885bdfe5113cb9b583b5b74a38ec419f1cccfb6`
- Checked: All 175 pages compared with OCR for numbers and critical words; 6 flagged pages plus Rule 151 seen
- Look at: Two-column pages: read column by column. p 35 prints the OLD Rule 151. Rule 310 also changed on 05.05.2026. Check procurement pages 30-52 and their footnotes.
- Linked: consolidates `gfr-2017`; amended_by `doe-gfr151-2026-05`; amended_by `doe-gfr-rule310-2026-05`; consolidates `doe-gfr-amend-2024-07`; consolidates `doe-perf-security-2024-01`; consolidates `doe-rule170-2017-07`; consolidates `doe-rule144xi-amend-2023-02`; consolidates `doe-gte-rule-2020-05`; consolidates `doe-surety-bonds-2022-02`; consolidates `doe-epbg-2022-08`; consolidates `doe-bid-security-return-2022-04`; consolidates `doe-rule227a-2021`; consolidates `doe-gfr-amend-2019-04`

### Amendment in Rule 310 of GFRs regarding transfer of land and buildings

- ID: `doe-gfr-rule310-2026-05`; dated 2026-05-05; 13 pages, mixed; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/GFRAmendmentOrder05052026.pdf>
- SHA-256: `f151cf79af7161c91d63e6e314535be738ea6c7cf90ec0670e9225bcc5732704`
- Checked: Machine checks only
- Look at: pp 2-5 are scanned; other pages have glyph defects.
- Linked: amends `gfr-2017`; amends `gfr-2017-consolidated-2026-01`

### Manual for Procurement of Goods, Second Edition 2024

- ID: `doe-goods-2024`; dated 2024-08-16; 392 pages, mixed; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/manuals_documents/Goods.pdf>
- SHA-256: `351b1f6f4cde096e5be83a9e331ca0fa25c0ceda91596c2b4db6a028aaef3b4c`
- Checked: See the number cross-check
- Look at: Superseded in part by the later amendments linked in the register, including the ALB and debarment OMs.
- Linked: amended_by `doe-alb-2026-11`; amended_by `doe-gfr151-2026-05`

### Delegation of Financial Powers Rules 2024

- ID: `dfpr-2024`; dated not stated; 140 pages, mixed; currency: `unverified`
- Source: <https://doe.gov.in/files/circulars_document/Delegation_of_Financial_Powers_Rules_2024_Booklet.pdf>
- SHA-256: `7fcbe7283f66175422d79cf005e49e6007ad6ae156bbf217d66a36f3d47c0fad`
- Checked: See the number cross-check
- Look at: Read with the 09.06.2026 Annexure I replacement.

### Revised Annexure-I below Rule 8 of DFPRs, 2024

- ID: `dfpr-annexure1-2026-06`; dated 2026-06-09; 9 pages, digital; currency: `listed_no_later_amendment_found`
- Source: <https://doe.gov.in/files/circulars_document/Rule8Orderdated090626.pdf>
- SHA-256: `26e230fc316804d88282e4f70e8ce180214fe29c84c2d5ef94c9ea071be5a4e4`
- Checked: Machine checks only
- Look at: Every row of the delegation table.
- Linked: amends `dfpr-2024`

### Manual for Procurement of Consultancy Services, Second Edition 2025

- ID: `doe-consultancy-2025`; dated 2025-08-18; 286 pages, digital; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/manuals_documents/CS2025.pdf>
- SHA-256: `31caec8d7ae51762a61a408f4393d717ebe55a98140214d0e42fcf04f30b0bf0`
- Checked: Machine checks only
- Look at: Read with the 22.07.2026 and 10.09.2026 OMs.
- Linked: amended_by `doe-alb-2026-11`; amended_by `doe-gfr151-2026-05`

### Manual for Procurement of Non-Consultancy Services 2025

- ID: `doe-ncs-2025`; dated 2025-08-18; 284 pages, digital; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/manuals_documents/MfPoNCS2025.pdf>
- SHA-256: `0fa8bf9d0c1e8511df565e6c5f5958b62b842c700f4bc7bac18c43bc5011ecad`
- Checked: Machine checks only
- Look at: Pages with replacement characters listed in the assessment register.
- Linked: amended_by `doe-alb-2026-11`; amended_by `doe-gfr151-2026-05`

### Manual for Procurement of Works, Second Edition 2025

- ID: `doe-works-2025`; dated 2026-01-05; 299 pages, mixed; currency: `listed_amended_later`
- Source: <https://doe.gov.in/files/circulars_document/Works_Manual_SE_2025.pdf>
- SHA-256: `bfa6a7b80e253594b638119868cea34a3c7ee1135c5744588cb9655dd5955c87`
- Checked: Machine checks only
- Look at: Low Army priority; read with the 18.06.2026 correction.
- Linked: amended_by `doe-works-amend-2026-06`; amended_by `doe-alb-2026-11`; amended_by `doe-gfr151-2026-05`

## C. Most important for the Army: for use only, never published

The [MoD website policy](https://mod.gov.in/website-policy) requires prior permission for reproduction. The project owner states that government agencies may use these documents and that the project will not redistribute them. They are therefore not proposed for the public corpus. Their content still needs independent review before use. The files match the live MoD copies, downloaded again on 25 December 2026.

| Document | Checked | Look at |
|---|---|---|
| DPM 2025 Vol. I | 295 pages compared with OCR; 6 differing pages seen | p 4: the signed issue order is an image with no text layer. RFPs issued up to 31 Oct 2025 stay under DPM 2009. p 130: the QCBS formulas, including the 0.7 and 0.3 weights, are missing from the text layer. Odd pages: the header year runs into the page number ("20256"). |
| DPM 2025 Vol. II | 222 pages compared with OCR; 5 differing pages seen | p 40 discounted cash flow example; p 52 Incoterms chart, an image; pp 133-134 price variation formulas, doubled characters. p 165 (DPMF 25): the published form itself prints "1.62345", "67" and "89" where a range or sum was evidently intended. |
| DFPDS 2026, Army part | All 44 schedule pages; 435 rows, each cell read a second time by OCR | See `registry/evidence/dfpds-2026-army-extraction.json`. **Rows are not the whole rule:** it lists 50 notes and table-less pages that carry conditions, ceilings and further powers, 11 of them with amounts. Schedule 20 (p 52): the officer is in a heading row, and VCOAS powers and annual ceilings are only in notes. |
| DFPM 2026 | 94 pages compared with OCR; 6 seen | Part A is the Army part. Amounts are in crore, while DFPDS uses lakh. p 9 para 9: a value exactly on a limit falls to the lower CFA. p 13, 4.3(ii): the AS, DMA range prints as 60-500, against 250-500 in 4.3(i); check it against DFPDS. |
