# Private storage check, 25 December 2026

**Result: PASS** for dataset revision `3b816a12dbc5058b933b5314c26949dbf9238d79`, written from commit `0c934ade7b54e06569a0f8218ea4e2390122f3e2`. This covers storage only. It admits and releases nothing, and no person has verified the documents.

| Check | Result |
|---|---|
| Dataset is private | Yes, by the site's own record |
| PDFs stored | 152 files, 272,659,504 bytes |
| Bytes downloaded and compared with the register's SHA-256 | 152 of 152 match, at revision `e644e54f`. The PDF list and hashes are the same at `3b816a12` |
| Staging manifest | Lists the same 152 files, with no duplicates. It shows 8 holds |
| Register copies in the dataset | Identical to commit `4e397fe` when compared at `e644e54f`. The later copies were not compared again |
| Use-only, permission-required, marked or home-address files | None present |
| Files ever stored and later removed | None in any revision up to `e644e54f`; one later commit, which changed no PDF |
| Restriction markings and personal contact details | A pattern search of the text and OCR found none. A search can miss some, especially in poor scans |
| Publishers' policies | Read again on the Department of Expenditure, CAG and CDA Guwahati sites. All three allow copying without asking first |
| Release tool | Refuses the private dataset as a public destination, with tests |
| Project tests, validator, history, readiness, preservation list, CI | Pass at `0c934ad` |

**S-1 is closed.** The documents now name the private master and keep it apart from any public release.

**Selection.** The project's rule is stricter than my first list, and better: it keeps out six files that came from another organisation's website, whose policy may not cover them. It adds `cag-compliance-auditing`, which CAG's policy covers.

**Remaining risk.** 127 of the 279 held files are not in the dataset, because permission to store a copy is missing or unclear. They include DPM 2025, DFPDS 2026 and DFPM 2026. They exist only in the owner's private bundles, so the owner should keep two copies in different places.

To repeat: `bash reports/wp-c/hf_remote_check.sh WORKDIR`, then `python3 reports/wp-c/hf_staging_check.py CHECKOUT WORKDIR/listing.txt`. The second script reports the six stricter exclusions as "not yet there". Before commit `0c934ad` it also reports `cag-compliance-auditing`.
