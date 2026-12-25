"""Print the counts used in the progress report, derived only from the registers."""
import collections

from validate_register import load, validate


def counts(discovery, assessment, admitted):
    docs, attempts = discovery["documents"], assessment["candidates"]
    staged = [a for a in attempts if a["status"] == "staged"]
    urls_by_hash = collections.defaultdict(set)
    for a in staged:
        urls_by_hash[a["sha256"]].add(a["candidate_url"])
    held = {a["document_id"] for a in staged}
    pages = {a["sha256"]: a for a in staged}
    registered = {(d["id"], c["url"]) for d in docs for c in d["candidates"] if c["source_type"] != "issuer_landing"}
    tried = {(a["document_id"], a["candidate_url"]) for a in attempts}
    failed_urls = {(a["document_id"], a["candidate_url"]) for a in attempts if a["status"] == "failed"} - {(a["document_id"], a["candidate_url"]) for a in staged}
    tally = lambda key: dict(sorted(collections.Counter(d[key] for d in docs).items()))
    return {
        "registered_instruments": len(docs), "register_status": tally("status"), "classification": tally("classification"),
        "currency_status": tally("currency_status"), "applicability": tally("applicability"), "category": tally("category"),
        "rights_status": tally("rights_status"), "candidate_urls_registered": len(registered), "candidate_urls_never_attempted": len(registered - tried),
        "download_attempts": len(attempts), "successful_downloads": len(staged), "failed_attempts": len(attempts) - len(staged),
        "candidate_urls_never_retrieved": len(failed_urls), "unique_files_held": len(urls_by_hash),
        "files_served_identically_at_more_than_one_url": sum(len(u) > 1 for u in urls_by_hash.values()),
        "instruments_with_a_file": len(held), "instruments_without_a_file": len(docs) - len(held),
        "unique_pages_held": sum(p["pdf_pages"] for p in pages.values()), "admitted": len(admitted["documents"]),
    }


def main():
    registers = [load(n) for n in ("discovery", "assessment", "admitted")]
    validate(*registers)
    for key, value in counts(*registers).items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
