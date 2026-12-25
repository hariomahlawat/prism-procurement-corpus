# PRISM Procurement Corpus

A public-source reference corpus for Indian government revenue procurement, with a focus on defence-specific procurement rules, financial delegation, GeM, R&D, ICT and audit/financial advice. This independent research project is not a Government of India publication, an official interpretation, or a substitute for competent authority.

## Repositories

- GitHub: source discovery, provenance, quality controls, scripts, and audit trail.
- Hugging Face: https://huggingface.co/datasets/hariomahlawat/prism-procurement-corpus — approved source files and release manifests only.

## Start here

- [Acquisition and admission protocol](ACQUISITION.md)
- [Discovery register](registry/discovery.json)
- [Candidate assessment](registry/assessment.json) (machine triage; not admission)
- [Admission manifest](registry/admitted.json)
- [Inspection tool](tools/inspect_pdf.py)

Public accessibility is a necessary but insufficient condition for redistribution. No restricted/internal documents, account-only downloads, live procurement files or personal data are admitted. Source permissions are checked per document. No procurement advice is released by this repository.

## Status

Bootstrap, 25 December 2026. A discovery record or a successful text-extraction test does not certify legal currency, authenticity, layout fidelity or redistribution rights. Only entries explicitly listed in the admission manifest belong to the released corpus.

## Running checks

```sh
python3 -m unittest discover -s tests -v
python3 tools/validate_register.py
python3 tools/inspect_pdf.py path/to/candidate.pdf
```

The inspection tool requires Poppler (`pdfinfo`, `pdftotext`). Keep the original immutable; do not put candidate downloads into Git. The machine triage report is a starting point for a human review.
