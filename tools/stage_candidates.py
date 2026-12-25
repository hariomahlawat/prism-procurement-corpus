"""Stage explicitly selected public candidates; never admit or publish them.

Attempts are only ever appended to the report: failures and re-downloads stay on record.
Files are written to a temporary name and moved into place after the PDF checks pass.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
from pathlib import Path
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from inspect_pdf import assess

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 40 * 1024 * 1024
UA = "PRISM-Public-Document-Research/0.2"
RETRY_STATUS = {429, 500, 502, 503, 504}
PER_HOST = 3
_hosts, _hosts_lock = {}, threading.Lock()


def public_https(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only public HTTPS candidate URLs permitted")


def host_slot(url):
    with _hosts_lock:
        return _hosts.setdefault(urllib.parse.urlparse(url).hostname, threading.Semaphore(PER_HOST))


def download(url, path, result, timeout):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as h:
        public_https(h.url)
        result.update(final_url=h.url, http_status=h.status, declared_type=h.headers.get("Content-Type"),
                      declared_length=h.headers.get("Content-Length"), last_modified=h.headers.get("Last-Modified"))
        if result["declared_length"] and int(result["declared_length"]) > LIMIT:
            raise ValueError("Candidate exceeds staging byte limit")
        total = 0
        with path.open("wb") as f:
            while block := h.read(65536):
                total += len(block)
                if total > LIMIT:
                    raise ValueError("Candidate exceeds staging byte limit")
                f.write(block)
        if result["declared_length"] and total != int(result["declared_length"]):
            raise OSError("Transfer length mismatch")


def stage(doc, candidate, out, index, attempts=3, timeout=40, sleep=time.sleep):
    url = candidate["url"]
    result = {"document_id": doc["id"], "candidate_url": url, "source_type": candidate["source_type"],
              "retrieved_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "review_status": "machine_triage_only"}
    final = out / f"{doc['id']}-{index}.pdf"
    part = final.with_suffix(".part")
    try:
        public_https(url)
        for attempt in range(1, attempts + 1):
            result["attempts"] = attempt
            try:
                with host_slot(url):
                    download(url, part, result, timeout)
                break
            except urllib.error.HTTPError as e:
                if e.code not in RETRY_STATUS or attempt == attempts:
                    raise
            except OSError as e:
                if "CERTIFICATE_VERIFY_FAILED" in str(e) or attempt == attempts:
                    raise
            sleep(2 ** attempt)
        result.update(assess(part))
        os.replace(part, final)
        result["status"] = "staged"
        result["staged_name"] = final.name
    except Exception as e:
        result["status"] = "failed"
        result["error"] = f"{type(e).__name__}: {str(e)[:250]}"
        part.unlink(missing_ok=True)
    return result


def append_report(path, rows):
    data = json.loads(path.read_text()) if path.exists() else {"schema_version": 1, "candidates": []}
    data["candidates"] += rows
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", help="document IDs; omit with --unattempted")
    parser.add_argument("--unattempted", action="store_true", help="every candidate URL with no attempt in the report")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    docs = {d["id"]: d for d in json.loads((ROOT / "registry/discovery.json").read_text())["documents"]}
    tried = set()
    if args.unattempted and args.report.exists():
        tried = {(c["document_id"], c["candidate_url"]) for c in json.loads(args.report.read_text())["candidates"]}
    ids = list(docs) if args.unattempted and not args.ids else args.ids
    args.out.mkdir(parents=True, exist_ok=True)
    jobs = [(docs[i], c, args.out, n) for i in ids for n, c in enumerate(docs[i]["candidates"], 1)
            if c["source_type"] != "issuer_landing" and (i, c["url"]) not in tried]
    # Each attempt is recorded as it finishes, so an interrupted run loses nothing.
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for f in concurrent.futures.as_completed([pool.submit(stage, *j) for j in jobs]):
            v = f.result()
            append_report(args.report, [v])
            print(v["document_id"], v["status"], v.get("pdf_pages"), v.get("page_origin"), v.get("machine_flags"), v.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
