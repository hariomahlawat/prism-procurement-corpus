# Recheck of WP-B lanes B2 and B4: GFR history, Make in India, MSE, IT, labour and product orders

- Commit checked: `96f6ba160ac96311f8e5536e9fc414f575c23257` on PR #2, compared with `5453cbb`
- Automated check with page reading, not a human sign-off

## Result

| Part | Verdict |
|---|---|
| The 88 new files, as unadmitted records | **ASSURED CANDIDATE** |
| Register and validator at this commit | **ASSURED CANDIDATE** for merging as an unadmitted register |
| GFR comparison and amendment chain | **ASSURED CANDIDATE**, with two small corrections (W-17) |
| List of cited orders | **ASSURED CANDIDATE** for the GFR part, the only part I compared with its document |
| Notes describing the new documents | **CHANGES REQUIRED**: W-7 to W-16 |

## What was checked

- **Files:** all 88 downloaded again; every hash matches.
- **Tools:** 61 of 61 tests, validator, history check, readiness check and CI pass. The closure probe results are the same as at `5453cbb`.
- **GFR 2017:** the original and the 31.01.2026 edition compared again with a separate script ([`gfr_compare.py`](wp-c/gfr_compare.py)), for the works, goods, services and stores rules. No further unexplained change of substance found. The 08.03.2017 start date is right.
- **Amendment chain:** every dated footnote in the purchase chapters is in the chain.
- **Notes:** sub-agents checked all 83 new or re-fetched documents against their pages. I confirmed each High finding below, and most of the Medium ones, on the page myself.
- **Not checked:** Hindi text, DGR wage tables, long product annexes, and orders the notes say were not opened. Large files were read only where the notes rely on them.

## High

**W-7. `msme-udyam-nic-2020-12` relies on a passage that was withdrawn.** The note says vehicle repair (codes 45200 and 45403) may be registered as an MSME activity. The order of 02.07.2021 (`msme-traders-2021-07`, p 1 para 6) omits that paragraph and table. Code 45, which includes repair, now comes under that order, which limits retail and wholesale trade to priority sector lending. Whether a repair firm gets purchase preference is therefore unsettled. Link the two orders and say so.

**W-8. `cabsec-gte-portal-2022-05` has the wrong person filing.** The note says the Ministry submits. The manual (p 6, paras 4.1 to 4.3) says the agency that needs the tender files online from a government email address; its Ministry then approves. `doe-gte-recommendations-2023` repeats the error, and leaves out that each proposal needs its own earlier domestic tender (p 19).

**W-9. `dgr-security-guidelines-2021-05` says "no earnest money".** Page 7, para 11(d) goes on to allow EMD, performance guarantee or bank guarantee up to 10% of one month's wage bill.

**W-10. "At any value" is wrong for small purchases.** `dpiit-mii-paper-2021-02` and `mhi-mii-automobile-2020` say only Class-I suppliers may bid at any value. The parent order of 19.07.2024 (p 5) exempts purchases below Rs 5 lakh (para 4). It also exempts spares for closed systems and maintenance contracts with the original maker (para 4A). Both matter for stationery and vehicle spares.

**W-11. `ddp-mii-notification-2020-08` is described wrongly.** It is not "mostly shipbuilding". Page 4 lists 8 shipbuilding items and 16 other defence items, including steel plate, cable assemblies and sealing rings. Remove "Little of it touches Army stores directly".

**W-12. `certin-audit-policy-2025-07` is not just advisory.** Page 5 calls it binding on empanelled auditors and the audited bodies it covers. Page 26 says secure design **must** be a mandatory requirement in software tenders.

## Medium

**W-13. A later MeitY notification is missing.** DPIIT's list (p 1, item 3) shows one MeitY item notified on 27.03.2025. The register and the Make in India chain do not mention it. It may replace the mobile phone order of 2021, now shown as in force. I searched and did not find it, so mark the 2021 order as needing a check.

**W-14. Start dates.** In 18 documents the start is printed but recorded as not stated.

| Document | Printed start |
|---|---|
| `ddp-mii-notification-2020-08`, `dpiit-mii-paper-2021-02`, `dot-mii-2024-10`, `textiles-mii-technical-textiles-2019-10`, `pharma-mii-guidelines-2021-02` | Date of the order |
| `startup-definition-2026-02`, `ewaste-amend-2024-03`, `osh-central-rules-2026`, `wages-central-rules-2026`, `qco-protective-textiles-2024-09`, `qco-footwear-rubber-2024-08`, `qco-footwear-leather-2026-06` | Date of publication in the Gazette |
| `certin-directions-2022-04` | 60 days after issue |
| `qco-protective-textiles-2022` | 180 days after publication |
| `qco-helmet-police-2023-10` | 6 months after publication; 9 for small and 12 for micro makers |
| `dgr-security-guidelines-2021-05` and its corrigendum | 13.05.2021 |
| `msmed-act-2006` | 02.10.2006 (p 3 footnote) |

The reverse error is in `osh-code-2020`, `msmed-amendment-act-2026` and `india-uk-ceta-annex-15a`: the start is marked as stated in the document, but it is not there. Cite the real source.

**W-15. Conditions left out.**

| Document | Add |
|---|---|
| `make-in-india-chain` | Older ministry lists were to be reviewed within two months (parent order p 10 para 19). Compulsory Class-I sourcing inside turnkey and service contracts applies only to items notified with HSN codes (p 3) |
| `msmed-act-2006` | Without a written agreement, payment falls due after 15 days |
| `startup-definition-2026-02` | The innovation test, and the bar on firms formed by splitting a business |
| `meity-cctv-circular-2026-02` | The security test report is valid for three years |
| `stqc-cctv-supply-chain-guidance` | The main test: chip and firmware not from land border countries |
| `meity-cctv-components-2026-12` | Some memory changes are allowed, so inspectors should use the latest test report |
| `osh-code-2020`, `osh-central-rules-2026` | Exclusions for the contractor's regular staff and casual work; Rule 98 on unpaid wages |
| `dgr-security-corrigendum-2021-06` | Pages 4 onward were not read. Contracts signed before 13.05.2021 keep the 2012 terms |
| `qco-protective-textiles-2022` | Five more compulsory items, including high visibility and welding clothing |
| `qco-footwear-leather-2026-06` | Old stock means made or imported before the main order began |
| `qco-footwear-rubber-2024-08` | The main order has other exemptions that nobody has read |

**W-16. Wrong descriptions.** `dpiit-mii-services-value-2021-03` says the 2024 order repeats its rule on transport, installation and training costs in the notes to para 2; those notes do not mention them. `dpiit-mii-grievance-2021-09` only announces a new web address. `meity-model-specs-2021-08` is not vendor-neutral: pp 3 and 4 name processor brands. `cabsec-gte-portal-2022-05` also prints a mobile number (p 3), which the hold does not mention.

## Low

**W-17. GFR evidence files.**
- The new portal name first appears in the edition of 31.07.2024 (Rules 161 and 183), not 31.01.2025.
- The closure matrix says the "full amendment chain" is recorded. It covers the purchase chapters; six orders on accounts, grants and guarantees are only in `citations.json`. Say so.

## Orders recorded as missing

I also read DoE's two archive lists of procurement orders.

- **Found:** the CVC circular 04/06/23 on the Integrity Pact is on [SEBI's site](https://www.sebi.gov.in/pdf/Imp.%20Pol.%20Cir.%20Man/(iii)%20Integrity%20Pact/Integrity%20Pact%2014%20June%202023.pdf) (10 scanned pages, SHA-256 `d1266021d3bce199286831f7454765070e56619b67d578acceffc7807ff316ce`). It replaces the circular of 25.01.2022. All four DoE manuals cite it.
- **Confirmed absent from DoE's lists:** the orders of 29.08.2022 (global tenders for IT) and 13.01.2023 (goods handled as works).
- **Lead:** a Railway Board circular of 17.11.2022 appears to forward the first of these. The site dropped my connection.
- **Unregistered, history only:** four relaxations for medical global tenders (06.01, 21.06, 10.11 and 25.11.2022). The last three ran to 31.03.2023, and the first was replaced by the second.

## Still open from earlier batches

W-1 to W-6, E-1, E-2, R-1 to R-3 and the DoE manual findings. This commit does not change those files or was made before they could be answered.
