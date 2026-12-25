# WP-C: DoE manuals for goods, consultancy and other services

Automated review, not a human sign-off. Page numbers are PDF pages.

## Result: HOLD for answering questions; fit to stay in the unadmitted register

The three DoE manuals can mislead an Army user in three ways: later orders have changed them, DPM 2025 sets a different rule, or the manual contradicts itself. DPM 1.4.1 (Vol I p 26) says only that DoE manuals "may also be referred to".

G = Goods 2024, C = Consultancy 2025, N = Non-Consultancy 2025, DPM = DPM 2025 Vol I, GFR = consolidation to 31.01.2026.

## Changed by a later order

| # | Manual | Later order | Severity |
|---|---|---|---|
| M-1 | G p 196, N p 152: "not advisable to fix a normative percentage" for abnormally low bids | 09.11.2026: a bid more than 30% below estimate **must** be examined. It is not rejected automatically. Also applies to C 8.5.7 (p 154) | High |
| M-2 | Debarment: G pp 92-95, C pp 75-78, N pp 75-79 | Two orders of 08.05.2026: new grounds for labour law offences and unpaid wages; lists go to GeM | High |
| M-3 | Force majeure: G p 221, C p 187, N p 189 | 29.04.2026: West Asia situation treated as war; dates due from 28.02.2026 may move by 2 to 4 months, with conditions | High |
| M-4 | G pp 130 and 132: scientific departments Rs 1 lakh and Rs 10 lakh | 05.06.2025: Rs 2 lakh and Rs 25 lakh, research items only. DRDO is covered, the Army is not | Medium |

**The register links M-1 and the Rule 151 part of M-2 to all three manuals. It does not link two orders:**
- `doe-force-majeure-2026-04` has no relations at all, although it names paragraphs of all four DoE manuals.
- `doe-debarment-2026-05` is not linked to the manuals.

**Correction (High):** add both links.

## DPM or GFR sets a different rule

| # | Topic | DoE manual | DPM or GFR | Severity |
|---|---|---|---|---|
| M-5 | Only one valid offer after an open or limited tender | Single-tender powers (G p 199) | DPM 5.22.2 (p 116): the CFA's LTE/OTE powers, after set checks | High |
| M-6 | Price variation clause | Deliveries over 12 months, or shorter for volatile items (G p 172, N p 130, C p 124) | Only over 18 months: GFR 225(viii)(a) p 58, DPM 6.26.1 p 164 | High |
| M-7 | No performance security needed | Up to "Rupees 50 (twenty-five) lakh" (G p 160) | DPM 6.28.5 (p 169): may be waived up to Rs 5 lakh | High |
| M-8 | Ceiling on liquidated damages | Percentage of the **total contract value** (G p 222) | DPM 6.15.3 (p 154): percentage of the goods **supplied with delay** | High |
| M-9 | Service provider by nomination | Cites Rule 194, for consultants (N p 96) | Rule 204 (GFR p 51): consult the Financial Adviser. DPM p 267: IFA concurrence, three-month limit | High |
| M-10 | Firms invited to a limited tender for services | Three is enough (N p 164) | DPM p 267: more than three | High |
| M-11 | Option clause | Normally 25% (G p 193) | DPM 6.35 (p 177): up to 50% with repeat orders, only in exceptional cases | Medium |
| M-12 | Warranty guarantee | A fresh guarantee is allowed (G p 162) | DPM 6.28.2 (p 168): the performance guarantee continues | Medium |
| M-13 | Bid security when selling surplus goods | 5% (G p 265) | GFR 219 (p 55): ordinarily 10% | Medium |

## Errors inside the manuals

| # | Where | Problem | Severity |
|---|---|---|---|
| M-14 | N p 234, C p 238, sample tender form | Penalty of 0.5% of the total value **per day**. N p 188 and DPM p 153 say per **week**, on the delayed part | High |
| M-15 | N p 257, C p 259, sample award letter | Security of 10%. GFR 171 says 3 to 5% | High |
| M-16 | N p 217, C p 216 | Powers of Rs 100 crore and Rs 25 crore. The next page excludes MoD spending from Defence Services Estimates | High |
| M-17 | G p 140 | Sends purchases up to Rs 50,000 to para 4.11 (single tender). The right para is 4.12 | Medium |
| M-18 | N p 99 | "Rs 50 (Rupees Fifty-five) Lakhs" | Medium |
| M-19 | G p 27 | An example still uses the old Rs 25 lakh open-tender limit | Medium |
| M-20 | G p 372 | An example has arbitration for claims up to Rs 100 crore. G p 251 sets a norm of under Rs 10 crore | Medium |
| M-21 | N p 76, C p 75, footnotes | Cite a para 8.7.2-3-a, which is not the debarment para of these manuals | Medium |

## What to change

1. Add the two missing amendment links.
2. Record M-5 to M-10 in `conflicts.json`. They pass today because nothing records them.
3. Label sample forms and examples as samples. Never return M-14 to M-16 as rules.
4. For Army questions, search DPM and DFPDS first. Show a DoE manual only with its date, later orders and the DPM position.

## What was and was not checked

- Two sub-agents read the Goods and Non-Consultancy manuals in full as text, and the parts of the Consultancy manual that differ from Non-Consultancy (about 21%). They viewed both sides of their High findings as page images.
- I then checked the findings above myself. M-5, M-6 (Goods and GFR), M-7, M-13 and the Non-Consultancy forms in M-14 and M-15 were checked on page images; the rest in the text layer or OCR. I did not recheck the later pages of the debarment sections or the footnote on C p 75.
- **Dropped or lowered:** a sub-agent rated the 80:20 weighting for IT projects (N p 172) as High. The page treats such projects as consultancy, where 80% is allowed, so it is not listed.
- **Not checked:** price formulas, worked examples, and about 25 further Medium points that rest on one text reading. They are not reported as findings.
