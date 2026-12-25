# Review of WP-B batch 1

- Commit checked: `1e06866eb929f685c035037949e5bf8bca8d69c2` (PR #2)
- Compared with: `ce75783`
- Automated check, not a human sign-off

## Result: records ASSURED CANDIDATE; general rules file CHANGES REQUIRED

**Updated the same day.** The first version gave one result, before I had checked the rest of the general rules. That check found W-5, an error of High severity. The seven new records, their files and the three conflicts are not affected.

| Check | Result |
|---|---|
| Unit tests | 54 of 54 pass |
| Validator, history check, readiness inventory | All pass; 234 earlier rows kept, 8 added |
| Files | All 7 downloaded again; every SHA-256 matches |
| Works powers, p 5 | Every Army figure recorded matches the page image |
| Demolition powers, p 7 | Match the page image |
| ECHS ceilings (p 3) and powers (p 11) | Match the page images |
| Resettlement powers, all seven rows | Match the page image |
| ECHS hiring powers | Match the page image |
| Three new conflicts | Real; each side matches its page |

This closes a gap: DFPDS 2026 leaves Army works powers to another document, and the register now holds the current ones.

## Corrections

**W-5. An exception is attached to the wrong kind of purchase (High).** The rule for DPM Vol I p 47 says emergency procurement "is not by itself STE" and cites 2.7.2(b). There is no 2.7.2(b). The sentence is 2.7.1(b), carried over from p 46. It covers goods and services developed in India by technology transfer or indigenous design. Paragraph 2.8, on emergency procurement, does not say this. A user could wrongly believe that the 50% cut for single tenders does not apply in an emergency. The entry was read as text only and is marked so.
**Correction:** split it into two rules, one for 2.7.1 (pp 46-47) and one for 2.8.1 (p 47).

**W-6. Three rules are wider or narrower than the page (Medium).**
- DFPM p 23: the note on cases above Rs 100 crore sits under Schedule 24, for ECHS. The entry applies it to all rows above 100 crore.
- DFPDS p 21 note 4: the tripled transport power is only for formations responsible for operations in the listed States and UTs. The entry leaves this out.
- DFPDS p 28 note 1: ADG RVS may also use the power when no DG RVS is posted. The entry says only when officiating.

**W-1. The two DFPDS and DFPM conflicts leave out the text that may settle them (Medium).** DFPM p 8 para 2 says it takes effect on 21.12.2026 "in supersession of" DFPM 2015/18 and all other powers delegated by separate orders to MoD officers within its scope. The officers in both conflicts are MoD officers. This points to the DFPM figures, but does not name DFPDS 2026. Quote it in both entries. The question should still go to MoD (Finance).

**W-2. The mixed works rule is overstated (Medium).** The evidence says a project with authorised and special works goes to the CFA for special works. Note 5 (p 6) says this applies when the total of special items **exceeds the CFA's power for special items**.

**W-3. The conference order does state a start date (Medium).** `doe-conferences-2018-05` is marked `not_stated`. Para 9 (p 3) says "immediate effect", so the date is 30.05.2018. The evidence file already notes this.

**W-4. "Missing" mixes two things (Medium).** 26 cited orders are marked missing. For 22 of them the reason is "Not yet searched for", which is unfinished work and not a finding that no copy exists. Use separate values.

## For the owner

Any missing citation now blocks admission. DPM Volume I cannot be admitted while two orders it cites are missing, and some MoD letters may never be public. A named reviewer needs a way to accept a missing order, with a reason and a warning shown to the reader.

## Findings from batch 3

D-1 to D-6 are still open. DFPM paragraph 5 (D-5) is now in the general rules file, but not in the order of precedence or the test answer.

## Not checked

- I compared the general rules with the text of their pages, except DFPDS pp 42-43 notes other than 2 and 3, and DPM Vol I p 4. Apart from W-2, W-5 and W-6 I found no wrong rule.
- The Border Roads bundle and the ECHS instruction of 2022-23: hash only.
- I did not repeat the searches for documents reported as not obtained.
