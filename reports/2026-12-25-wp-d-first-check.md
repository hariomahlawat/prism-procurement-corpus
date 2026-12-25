# First check of WP-D: release manifest and offline guide

- Commit checked: `1e06866eb929f685c035037949e5bf8bca8d69c2`
- Automated check, not a human sign-off. Nothing was uploaded.

## Result: CHANGES REQUIRED before any release

I built the manifest, made a local copy of the 13 files it lists, and then damaged the copy in several ways.

| Test | Expected | Result |
|---|---|---|
| Correct copy | Pass | Pass |
| Wrong commit | Fail | Fail |
| One byte added to a file | Fail | Fail |
| One file missing | Fail | Fail |
| Short commit ID | Fail | Fail |
| **An extra, unlisted PDF in the copy** | Fail | **Pass** |

A search of the 13 files found no email address, mobile number or private folder path.

## Findings

**R-1. The release check ignores extra files (High).** I put a file named `dpm-2025-vol1.pdf` in the copy and the check still said "PASS: 13 files match". A manual that must not be redistributed could be published this way. **Correction:** fail if the folder holds any file the manifest does not list, except the manifest itself.

**R-2. Fourteen held documents are not in the preservation list (High).** The register has 175 staged files; `registry/preservation.json` lists 161. The missing ones include the current Army works powers and all other documents added in batches 2 and WP-B 1. The offline guide calls the bundles complete when `check_preserved.py` passes, so it would pass without these files. **Correction:** add them, and make CI fail when a staged file is not listed.

**R-3. Extra files in the private bundle do not fail the check (Low).** `check_preserved.py` prints them but exits normally. That is reasonable for a private copy. Say so in the guide.

## The offline guide

The import conditions in section 4 are sound. Add one: the system must show the reader any open conflict and any later amendment beside the text. Carrying the fields over is not enough.

## Release levels

| Level | Verdict |
|---|---|
| Details and source links only | CONDITIONAL: fix R-1, then the owner must approve |
| Copies of originals | HOLD: no approved rights review |
| Search text | HOLD: no approved rights review |
| Assured text | HOLD: no named reviewer, and open High findings |

## Not checked

The bundles themselves, which I do not hold. I tested the hash comparison only with files that are not in the list.
