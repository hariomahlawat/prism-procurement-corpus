# PRISM Procurement Corpus

A public-source reference corpus for Indian government revenue procurement, with a focus on defence-specific procurement rules, financial delegation, GeM, R&D, ICT and audit/financial advice. This is a private initiative. Its owner states that government agencies may use the Ministry of Defence manuals it refers to; that is the owner's statement, not a permission from the Ministry, and the manuals are not published here. The project is not a Government of India publication, an official interpretation, or a substitute for competent authority.

## Repositories

- GitHub: source discovery, provenance, quality controls, scripts, and audit trail.
- Hugging Face: `hariomahlawat/prism-procurement-corpus` is the **private master store** for acquired files whose publishers allow copying. A stored file is staged, not admitted or released. It must never be made public, because its history keeps every file. Any public release goes to a separate, clean repository.

## Start here

- [Acquisition and admission protocol](ACQUISITION.md)
- [Discovery register](registry/discovery.json)
- [Candidate assessment](registry/assessment.json) (machine triage; not admission)
- [Admission manifest](registry/admitted.json)
- [Progress report, 25 December 2026](reports/2026-12-25-phase1-progress.md)
- [Closure of the independent assurance findings](reports/2026-12-25-pr2-closure-matrix.md)
- [Reviewer dossier](registry/dossier.md): documents proposed for human review. None is ready to admit
- [Gap register](registry/gaps.md): what is missing, uncertain or held
- [Review notes](registry/review_notes.md)
- [Rights review](registry/rights_review.json) and [registered reviewers](registry/reviewers.json) (both still await people)
- [Preservation list](registry/preservation.json): every held file and its SHA-256. [Storage policy](registry/storage.json): which publishers allow a stored copy
- [Readiness by release level](registry/readiness.md): what blocks each document
- [Known conflicts between sources](registry/conflicts.json) and [test questions](registry/questions.json)
- [Keeping and importing the documents offline](OFFLINE.md)
- [Inspection tool](tools/inspect_pdf.py)

Public accessibility is a necessary but insufficient condition for redistribution. No restricted/internal documents, account-only downloads or live procurement files are admitted. **Personal details:** official memoranda carry the names, signatures, office telephone numbers and email addresses of the officials who issued them. The project owner has not yet decided whether to publish them as issued or redact them, and no such file can be admitted until that is recorded. Source permissions are checked per document. No procurement advice is released by this repository.

## Status

Phase 1 acquisition, 25 December 2026. Documents are registered and checked for Army revenue procurement first. **None has been admitted yet.** A discovery record or a successful text-extraction test does not certify legal currency, authenticity, layout fidelity or redistribution rights. Only entries explicitly listed in the admission manifest belong to the released corpus.

## Running checks

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 tools/validate_register.py
python3 tools/summarise.py
python3 tools/inspect_pdf.py path/to/candidate.pdf
```

GitHub Actions runs the tests, the validator and an append-only history check on every pull request ([workflow](.github/workflows/checks.yml)). The tools need Poppler (`pdfinfo`, `pdftotext`, `pdfimages`, `pdftoppm`), and the OCR tools also need Tesseract with English data. Keep the original immutable; do not put candidate downloads into Git. The machine triage report is a starting point for a human review.
