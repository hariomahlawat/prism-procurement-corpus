# WP-C batches C1 to C4: conflicts and errors inside the main documents

- Date: 25 December 2026
- Register commit used: `a8ef6c4`
- Page numbers are PDF pages, counted from 1. V1 and V2 are the two volumes of DPM 2025.
- Automated reading, not a human sign-off. Nothing here is legal advice on which provision prevails.

## Result

| Document | Text safe to search? | Safe to answer from alone? |
|---|---|---|
| DPM 2025, Vol I and II | Yes | **No.** The two volumes disagree on at least eight points that change a decision |
| DFPDS 2026, Army schedules | Yes. All 435 rows agree with a second extraction, and every rate table was viewed | **No.** Notes multiply, cap or add powers |
| DFPDS 2026, other services | Not with the current tool | **No** |
| DFPM 2026 | Yes | **No.** "Next Higher CFA" is easily misread |
| GFR 2017 consolidation | Yes. All 104 amounts match a separate reading of the page images | **No.** It has expired and superseded text |
| DFPR 2024 | Yes. Amounts match, including the nine sideways pages | Not for Defence Services Estimates |
| Goods Manual 2024 | Yes. 527 amounts checked; none wrong | **No.** Annexures 2 and 3 quote repealed limits |

## How it was checked

Four sub-agents read separate documents. I then viewed both sides of every High finding below on the page images, except where marked. Findings the sub-agents made with an older version of the extraction tool were rerun on `a8ef6c4`; three had already been fixed and are not listed.

## C1. DPM 2025: provisions that conflict

| ID | Severity | One place says | Another says | Effect |
|---|---|---|---|---|
| P-1 | High | V1 p151, 6.13.1: Raksha Mantri approves a deviation from the standard conditions when the seller insists, after legal opinion | V2 p36, App E 4: the Secretary or Vice Chief approves; legal opinion if necessary | Wrong approving authority |
| P-2 | High | V1 p102, 5.13.10: Integrity Pact above ₹5 crore; bids without it are rejected | V2 p36, App E 4: only above ₹20 crore | Pact missing from RFPs of ₹5 to 20 crore |
| P-3 | High | V1 p125, 5.30.3: exchange rate on the day price bids are opened | V1 p190, 7.14.1 and V2 p135, 1(d): last date for submitting bids | The lowest bidder can change |
| P-4 | High | V1 p177, 6.35: option and repeat orders together up to 50%, in exceptional cases | V2 p113: two separate 50% clauses | Suggests 100% extra |
| P-5 | High | V2 p109, 9(c): force majeure termination after 90 days | V2 p119, 12(e): after 6 months | One form, two triggers |
| P-6 | High | V1 p161, 6.20.2: 14 days to give force majeure notice (sub-agent viewed) | V2 p119, 12(c): 10 days | A valid claim refused as late |
| P-7 | High | V2 p112: the Denial Clause is paragraph 16 of the standard conditions | V2 p139: the contract form imports paragraphs 1 to 15 only | Clause left out of the contract |
| P-8 | Medium (was High) | V1 p153, 6.15.2: liquidated damages on a price that includes GST | V2 p199, 9.1: excludes taxes, yet cites 6.15.2 | Different amount. **Corrected 25 Dec:** this is DPMF 40, the contract form for ship and submarine refits, so it rarely affects an Army case |
| P-9 | High | V1 p88, 5.4.1: open tender above ₹50 lakh for goods and services | V1 p266, 12.13.2: advertise non-consultancy services above ₹10 lakh | Two thresholds. GFR 201 now says ₹50 lakh |
| P-10 | High | V1 p261, 12.5.9(d): the CFA approves single-source consultancy | Same page, (g): prior approval of the Secretary and Vice Chief | Wrong authority if (d) is quoted alone |
| P-11 | Medium | V1 p128, 5.31.6(b): quality-and-cost selection only for ICT, consultancy and refit | V1 p271, 12.14.5: also allowed for non-consultancy services | Reader wrongly told it is barred |
| P-12 | Medium | V1 p91, 5.5.1: limited tender up to ₹50 lakh | V2 p78, DPMF 5: reasons needed above ₹25 lakh | Old limit left in the form |

**DPM against wider rules**

- **Consultancy (High):** DPM asks for an advertised expression of interest above ₹25 lakh (V1 p256). GFR 183 now says ₹50 lakh. DPM is the stricter one.
- **Arbitration (High):** 6.19.1 (V1 p159) sets no value limit. The DoE order of 03.06.2024 normally limits arbitration to disputes under ₹10 crore. **Added 25 Dec:** 6.19.4(d) (V1 p160) refers dispute resolution to the DoE Goods Manual, which has the same ₹10 crore norm (Goods p251). So the DPM may already carry it in.
- **Debarment (High, sub-agent viewed):** DPM sets at least five years for some grounds (V1 p60). GFR 151 sets lower maximums.
- **Which prevails:** DPM 1.7.1 (V1 p27, text only) lets a CFA continue under DPM while a variance is clarified. Do not assume GFR wins.

**Printing errors that must not be quoted as rules**

- V2 p133: the price-variation clause prints the supplier's certificate where the formula should be introduced. On p134 the declaration itself is missing.
- V1 p290: Direct Bank Transfer is defined as a transferable credit.
- V1 p248: a change limit is printed as "-15%".
- V1 p238: development agreements are sent to form DPMF 31; the right form is DPMF 35.

The last three were viewed by the sub-agent only.

## C2. DFPDS 2026 and DFPM 2026

| ID | Severity | Finding | Pages |
|---|---|---|---|
| F-1 | High | **Notes change the Army limits.** Ambulance hire is three times the table; arms and ammunition movement is twice. Some officers have powers only in a note. The register now stores a hash for these notes, but not what they do | DFPDS 21, 42 |
| F-2 | High | **"As Next Higher CFA" is not an approval route.** Paragraph 10 says this authority gives no fresh sanction and only regularises concluded cases | DFPM 9 |
| F-3 | High | **Probable misprint.** DFPM 22.2 says losses of stores "Not Due to" theft; DFPDS 22.2 says "Due to". As printed, DFPM names nobody for theft of stores. Ask MoD; do not correct silently | DFPM 22, DFPDS 56 |
| F-4 | High | **Different powers for the same officers.** For miscellaneous spending in bodies directly under MoD, a Joint Secretary has ₹2 lakh without and ₹300 lakh with finance consultation in DFPDS, but ₹5 lakh and ₹1000 lakh in DFPM. DFPM applies from 21.12.2026 and supersedes "separate orders" without naming DFPDS | DFPDS 42, DFPM 19 |
| F-5 | High | **The tool misreads other services.** Medical 7.3 has two columns, both *with* IFA. The output shows ₹50 lakh *without* IFA. In Medical 7.4 and Navy 27.3 to 27.5 the second value is lost | DFPDS 110, 223, 224 |
| F-6 | Medium | **The tool stops with an error** in `summary()` on the Navy, Air Force, IDS and Medical page ranges, because no schedule number is found. Every row does carry a warning flag | - |
| F-7 | Medium | **DFPM names no higher authority** for some Army items that DFPDS limits: 2.4, 2.5, 4.4, 4.7, 6.4, 7.4, 13.4, 13.7, 22.12, 22.13 and 22.15 (sub-agent finding). Say "not stated" | DFPM 12 to 23 |

Where both documents give numbers for an Army item, the DFPDS maximum equals the DFPM starting point, with no gap. Match by title: numbering differs in Schedules 2, 4 and 13.

## C3. GFR 2017 consolidation, DFPR 2024 and Goods Manual 2024

| ID | Severity | Finding | Pages |
|---|---|---|---|
| G-1 | High | **Goods Manual Annexure 2 quotes the repealed DFPR 1978:** ₹20 crore and ₹5 crore for a Secretary. DFPR 2024 Rule 11 says ₹100 crore and ₹25 crore. Annexure 3 has the same problem | Manual 276, 277; DFPR 18 |
| G-2 | High | **Goods Manual 7.6.10 relies on that repealed rule** to treat a single offer as a single tender. DFPR 2024 Rule 11 has no such text | Manual 199 |
| G-3 | High | **Expired power still printed.** The ₹5 crore nomination of repair works for scientific departments, including DRDO, applied up to 31.03.2025. No extension is shown | GFR 30 |
| G-4 | High | **Rule 225(iv)(a) keeps ₹2.5 lakh** for simple purchase orders, although Rule 155 rose to ₹5 lakh. The amending order does not mention Rule 225 | GFR 57 |
| G-5 | High | **Rule 162 footnote 28 contradicts itself:** limited tender "up to" one crore "and above" for scientific departments. Quote the source order (05.06.2025) instead | GFR 39 |
| G-6 | Medium | **Rule 310 and Appendix 7** were replaced on 05.05.2026, after the consolidation's cut-off | GFR 93, 109 to 111 |
| G-7 | Medium | **Unexplained change in Rule 238(2):** the words "on provisional basis" were added, with no order cited for them | GFR 69 |
| G-8 | Medium | **DFPR 2024 does not cover Defence Services Estimates** (Rule 21(2)(b)). It must not be offered as the delegation for Army revenue procurement | DFPR 29 |

The consolidation also cites seven DoE orders that are not in the register: 31.07.2017, 09.10.2020, 03.09.2021, 06.05.2022, 20.07.2022, 18.01.2024 and 12.07.2024 (No. 14(37)/2015-E.II.A). **Correction:** the first version of this report also listed the orders of 20.05.2024 and 05.06.2025. That was wrong. They were already registered as `doe-scientific-2024-05` and `doe-scientific-2025-06`.

## C4. Text against page images

| Document | Pages | Amounts in text | Not found by separate OCR | After checking |
|---|---|---|---|---|
| GFR consolidation | 175 | 104 | 0 | None wrong |
| DFPR 2024 | 140 | 178 | 66 | 58 are on nine sideways pages; after rotating them, all limits matched. The other 8 are column, page or paragraph numbers |
| Goods Manual 2024 | 392 | 527 | 15 | Footnote or paragraph numbers, and zero values in a form |

"Amounts" means figures next to a currency sign or a unit such as lakh, per cent or days. A match means that the figure appears on the same page. It does not prove that it sits against the right item.

## Required corrections

1. **WP-A and WP-D:** a machine-readable list of known conflicts, holding at least P-1 to P-10, F-1 to F-5 and G-1 to G-5. An answer that uses a listed provision must show the other one.
2. **WP-A:** record the effect of each DFPDS note, not only its hash. Limit the extraction tool to the Army pages, or fix F-5 and F-6.
3. **WP-B:** locate the seven orders listed under C3.
4. **Owner:** consider asking MoD (Finance) about F-3 and F-4, and MoD about P-1 to P-8.

## Not checked

- **DPM Vol I:** all 295 pages read as text, about 40 viewed. **Vol II:** 219 of 222 pages read as text, 46 viewed.
- **DFPDS other services:** 36 table pages viewed; the rest were compared automatically.
- **GFR:** Appendix 9 and Forms 1 to 26 were not reliably compared with the 2017 original.
- **Goods Manual:** amounts checked; not read in full for this batch.
- **DPM against the DoE manuals:** keyword searches only, so no finding is not proof of agreement.

## Files

- [Amounts check](wp-c/amounts_vs_ocr.py), used for C4
- [Second extraction of the DFPDS tables](wp-c/dfpds_independent.py), used for C2
- [Draft test questions](wp-c/test-questions-draft.json), batch C5
