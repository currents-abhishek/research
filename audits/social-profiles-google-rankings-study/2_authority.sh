#!/bin/bash
# Stream Common Crawl's domain ranks (2.4 GB, nothing saved) and keep our domains. Usage: 2_authority.sh <out dir>
python3 - "$1" <<'PY'
import json,re,sys,urllib.parse as up
from pathlib import Path
out=Path(sys.argv[1]);s=set()
for f in (out/"serp").glob("*.json"):
    for o in json.loads(f.read_text())["organic"]:
        p=(up.urlparse(o["link"]).hostname or "").split(".")
        for n in (2,3):
            if len(p)>=n: s.add(".".join(reversed(p[-n:])))
(out/"revdoms.txt").write_text("\n".join(sorted(s)))
PY
curl -s --retry 5 https://data.commoncrawl.org/projects/hyperlinkgraph/cc-main-2026-oct-nov-dec/domain/cc-main-2026-oct-nov-dec-domain-ranks.txt.gz \
 | zcat | awk -F'\t' 'NR==FNR{d[$1];next} ($5 in d)' "$1/revdoms.txt" - > "$1/ccranks.tsv"
echo "matched $(wc -l < "$1/ccranks.tsv") pipe ${PIPESTATUS[*]}"
