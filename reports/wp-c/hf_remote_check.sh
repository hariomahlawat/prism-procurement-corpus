#!/bin/bash
# Independent read-only check of the private staging dataset.
# usage: hf_remote_check.sh WORKDIR   (the login is held outside this script)
# Writes info.json, tree.json and listing.txt ("sha256 path" per PDF). Files with no published SHA-256 are downloaded and hashed.
set -euo pipefail
N=hariomahlawat/prism-procurement-corpus; B=https://huggingface.co; W=$1; mkdir -p "$W/dl"
curl -fsS "$B/api/datasets/$N" -o "$W/info.json"
REV=$(python3 -Ic 'import json,sys;d=json.load(open(sys.argv[1]));assert d["private"] is True,"NOT PRIVATE";print(d["sha"])' "$W/info.json")
echo "private: yes; revision $REV"
U="$B/api/datasets/$N/tree/$REV?recursive=true&limit=1000"; : > "$W/pages.jsonl"
while [ -n "$U" ]; do curl -fsS -D "$W/h" "$U" >> "$W/pages.jsonl"; echo >> "$W/pages.jsonl"; U=$(tr -d '\r' < "$W/h" | sed -n 's/^[Ll]ink: <\([^>]*\)>; rel="next".*/\1/p'); done
python3 -I - "$W" <<'P' > "$W/small.txt"
import json,sys
w=sys.argv[1]; t=[x for l in open(w+'/pages.jsonl') if l.strip() for x in json.loads(l) if x['type']=='file']; json.dump(t,open(w+'/tree.json','w'))
with open(w+'/listing.txt','w') as o:
    for x in t:
        if x['path'].endswith('.pdf'):
            if x.get('lfs'): o.write(f"{x['lfs']['oid']} {x['path']}\n")
            else: print(x['path'])
P
while read -r p; do curl -fsSL "$B/datasets/$N/resolve/$REV/$p" -o "$W/dl/f"; echo "$(sha256sum < "$W/dl/f" | cut -d' ' -f1) $p" >> "$W/listing.txt"; done < "$W/small.txt"
python3 -I - "$W" <<'P'
import json,sys
t=json.load(open(sys.argv[1]+'/tree.json')); p=[x for x in t if x['path'].endswith('.pdf')]
print(len(t),'files;',len(p),'PDFs,',sum(x['size'] for x in p),'bytes; other files:',[x['path'] for x in t if not x['path'].endswith('.pdf')])
P
