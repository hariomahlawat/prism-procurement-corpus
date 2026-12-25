# Keeping and importing the documents offline

For the project owner, or a person the owner authorises. Nothing here publishes a file or grants permission to share one.

## 1. What is where

| Item | Place |
|---|---|
| Details, links, hashes, checks | This repository |
| Permanent storage | The private Hugging Face dataset `hariomahlawat/prism-procurement-corpus`, folder `staging/`. It holds the files whose publishers allow copying |
| All other held PDFs | Only in the private bundles given to the owner. No cloud copy, because the publisher's terms are missing, unclear or ask for permission |
| List of every held PDF | [`registry/preservation.json`](registry/preservation.json) |
| Admitted documents | None |

[`registry/readiness.md`](registry/readiness.md) shows which records have a file and what blocks each one.

## 2. Check your copy of the bundles

Needs Python 3.11 or later. No network is used.

```sh
python3 tools/check_preserved.py /path/to/private/folder
```

The folder may hold the zip bundles or the PDFs from them. Every file is compared by SHA-256. A missing or altered file is named, and the command fails. It also fails if the register holds a file that the list leaves out. Extra files are named, but do not fail the check, because a private folder may hold more. Do this after every copy to new storage, and keep two copies in different places.

To check the private dataset itself, with a login that can read it:

```sh
python3 -m pip install huggingface_hub
python3 tools/stage_private.py verify --read-back all
```

It stops if the dataset is not private, if a file is missing, extra or altered, or if a downloaded file differs from its SHA-256. `plan` instead of `verify` lists what may be stored and why the rest may not. **Never make this dataset public:** its history keeps every file.

## 3. Get a document again, or get a missing one

```sh
python3 -m pip install -r requirements.txt
python3 tools/stage_candidates.py DOCUMENT_ID --out staging --report registry/assessment.json
```

- Run it on a machine that is allowed to use the public internet. It opens only registered HTTPS addresses.
- `staging/` is ignored by Git. Never commit a PDF.
- Each attempt is added to the assessment history. Compare the new hash with the old one: a different hash means the publisher changed the file, and it must be reviewed as a new version.
- Some sites refuse automated tools or connections from abroad. **Do not work around a block.** Open the source link in a normal browser, save the file into the private folder, and record who fetched it, when, and from which address.
- Do not collect restricted papers, account-only downloads or live tender files.

## 4. Before an offline system may import anything

All of these must be true. None can be skipped by a tool.

1. The bundles are complete: section 2 passes.
2. `python3 tools/validate_register.py` passes on the exact Git commit being used.
3. The release manifest matches the copy: `python3 tools/release_manifest.py verify release.json --dir COPY --expect-commit COMMIT`.
4. The owner has decided on officials' contact details.
5. A named reviewer is in `registry/reviewers.json` and has admitted each document used as current text.
6. The test questions in `registry/questions.json` have answers agreed by that reviewer.

The system must show the reader every open conflict, later amendment, clarification and accepted gap **beside the text**; storing them is not enough. It must carry over, for every document: `classification`, `currency_status`, `effective_date`, `valid_until`, `hold`, `applicability`, `relations`, and open conflicts. Without them an old or withdrawn rule looks the same as a current one.

- **MoD manuals** (DPM 2025, DFPDS 2026, DFPM 2026): use only. Never copy them into a public repository, release or shared folder.
- **Search text** must be labelled "for finding only", with its page number and, for scans, "OCR, not verified".

## 5. Build a proposed release

A public release needs its own clean repository, named by the owner. Add it with `--destination`. The tool refuses the private master dataset.

```sh
python3 tools/release_manifest.py build --commit FULL_40_CHARACTER_COMMIT > release.json
```

`verify` fails if the copy holds any file that the manifest does not list, apart from `release.json`, `README.md` and `.gitattributes`. Those and the `.git` folder are **not checked**, so the owner must read `README.md` before approving. It reads only committed files, pins the Git revision and lists the SHA-256 of each file and the planned destination. While nothing is admitted, a release can hold **details and source links only**. Building the manifest is not approval. The owner approves the upload, and only after PR 2 is merged.
