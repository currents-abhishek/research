"""Draw queries from autocomplete, pull result pages 1/3/6/10. ~4 Serper credits a query.
Usage: 1_sample.py <acme-growth path> <out dir>"""
import sys, json, random, time, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]) / "scripts"))
import serp
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
SEEDS = {
 "local": ["plumber", "dentist", "roof repair", "movers", "hvac repair", "house cleaning"],
 "finance": ["personal loan", "credit card", "life insurance", "mortgage", "tax software", "savings account"],
 "saas": ["crm software", "project management software", "email marketing tool", "help desk software", "payroll software", "scheduling software"],
 "ecommerce": ["running shoes", "office chair", "coffee maker", "dog bed", "skincare set", "wool socks"],
 "health": ["back pain", "vitamin d", "sleep apnea", "physical therapy", "migraine", "acid reflux"],
 "free_tools": ["pdf converter", "invoice generator", "word counter", "image compressor", "qr code generator", "grammar checker"],
 "roundup": ["best mattress", "best vpn", "best laptop", "best meal kit", "best web hosting", "best protein powder"],
}
rng = random.Random(20261223)
fq = out / "queries.json"
if not fq.exists():
    frame = {}
    for v, seeds in SEEDS.items():
        s = set()
        for seed in seeds:
            for suf in ["", " a", " f", " s"]:
                r = serp.http("https://suggestqueries.google.com/complete/search?" + serp.urllib.parse.urlencode(
                    {"client": "firefox", "hl": "en", "gl": "us", "q": seed + suf}))
                try: s.update(x.strip().lower() for x in json.loads(r[1])[1])
                except Exception as e: print("autocomplete failed", seed, r[0])
                time.sleep(.15)
        frame[v] = sorted(s)
    print({k: len(v) for k, v in frame.items()})
    fq.write_text(json.dumps({"frame": frame, "sample": {v: rng.sample(q, 10) for v, q in frame.items()}}, indent=1))
sample = json.loads(fq.read_text())["sample"]
todo = [(v, q, p) for v, qs in sample.items() for q in qs for p in (1, 3, 6, 10)
        if not (out / "serp" / f"{serp.slugify(q)}-p{p}.json").exists()][: int(os.environ.get("LIMIT", "999"))]
(out / "serp").mkdir(exist_ok=True)

def pull(job):
    v, q, page = job
    st, txt, _ = serp.http("https://google.serper.dev/search",
        data=json.dumps({"q": q, "gl": "us", "hl": "en", "num": 10, "page": page}).encode(),
        headers={"X-API-KEY": os.environ["SERPER_API_KEY"], "Content-Type": "application/json"})
    if st != 200:
        return f"ERR {st} {q} p{page} {txt[:100]}"
    (out / "serp" / f"{serp.slugify(q)}-p{page}.json").write_text(
        json.dumps({"q": q, "vertical": v, "page": page, "organic": json.loads(txt).get("organic", [])}))

with ThreadPoolExecutor(8) as ex:
    errs = [e for e in ex.map(pull, todo) if e]
print("calls", len(todo), "errors", errs[:5], len(errs), "balance", serp.serper_balance())
