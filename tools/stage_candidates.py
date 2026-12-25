"""Stage explicitly selected public candidates; never admit or publish them."""
import argparse
import concurrent.futures
import datetime
import json
from pathlib import Path
import urllib.request
import urllib.parse
from inspect_pdf import assess

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 40 * 1024 * 1024
UA = "PRISM-Public-Document-Research/0.1"

def public_https(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only public HTTPS candidate URLs permitted")

def stage(doc, candidate, out, index):
    url = candidate["url"]
    result = {"document_id": doc["id"], "candidate_url": url, "source_type": candidate["source_type"],
              "retrieved_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "review_status": "machine_triage_only"}
    path = out / (doc["id"] + f"-{index}.pdf")
    try:
        public_https(url)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent":UA}), timeout=10) as h:
                public_https(h.url)
                result["head_status"] = h.status
                result["declared_type"] = h.headers.get("Content-Type")
                result["declared_length"] = h.headers.get("Content-Length")
                if result["declared_length"] and int(result["declared_length"]) > LIMIT:
                    raise ValueError("Candidate exceeds staging byte limit")
        except (OSError, TimeoutError) as e:
            result["head_note"] = type(e).__name__
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":UA}),timeout=25) as h:
            public_https(h.url)
            result["final_url"] = h.url
            result["http_status"] = h.status
            with path.open("wb") as f:
                total = 0
                while True:
                    block = h.read(65536)
                    if not block: break
                    total += len(block)
                    if total > LIMIT: raise ValueError("Candidate exceeds staging byte limit")
                    f.write(block)
            if h.headers.get("Content-Length") and total != int(h.headers["Content-Length"]):
                raise ValueError("Transfer length mismatch")
        result.update(assess(path))
        result["status"]="staged"
    except Exception as e:
        result["status"]="failed"
        result["error"]=f"{type(e).__name__}: {str(e)[:250]}"
        path.unlink(missing_ok=True)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    registry=json.loads((ROOT/"registry/discovery.json").read_text())
    docs={d["id"]:d for d in registry["documents"]}
    args.out.mkdir(parents=True,exist_ok=True)
    jobs=[(docs[id],c,args.out,i) for id in args.ids for i,c in enumerate(docs[id]["candidates"],1) if c["source_type"]!="issuer_landing"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futures=[pool.submit(stage,*j) for j in jobs]
        rows=[]
        for f in concurrent.futures.as_completed(futures):
            v=f.result()
            rows.append(v)
            print(v["document_id"],v["status"],v.get("pdf_pages"),v.get("machine_flags"),flush=True)
    rows.sort(key=lambda x:(x["document_id"],x["candidate_url"]))
    previous = json.loads(args.report.read_text())["candidates"] if args.report.exists() else []
    args.report.write_text(json.dumps({"schema_version":1,"candidates":previous + rows},indent=2)+"\n")
if __name__=="__main__":
    main()
