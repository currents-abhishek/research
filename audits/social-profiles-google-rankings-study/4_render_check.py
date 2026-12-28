"""Re-read every 'no social links' homepage in Chrome with JavaScript on and correct homes.json.
A random 24 checked first: 4 had links the plain fetch missed. Then rerun 3_analyze.py.
Usage: 4_render_check.py <data dir> <rows.csv from the first 3_analyze.py run>"""
import csv, sys, json, subprocess, tempfile, importlib
from concurrent.futures import ThreadPoolExecutor
c = importlib.import_module("2_crawl")
zero = sorted({r["domain"] for r in csv.DictReader(open(sys.argv[2])) if r["platforms"] == "0"})
def render(d):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        try: h = subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={t}", "--virtual-time-budget=8000", f"--user-agent={c.UA}", "--dump-dom", f"https://{d}/"], capture_output=True, text=True, timeout=30).stdout
        except subprocess.TimeoutExpired: return d, None
    p = c.P(); p.feed(h)
    if p.words <= 50: return d, None
    return d, {"visible": sorted({x for x in map(c.platform, p.links) if x}), "words": p.words,
               "youtube": next((l for l in p.links if c.platform(l) == "youtube"), None)}
with ThreadPoolExecutor(6) as ex: res = list(ex.map(render, zero))
f = sys.argv[1] + "/homes.json"; homes = {h["domain"]: h for h in json.load(open(f))}
fixed = 0
for d, r in res:
    if r and r["visible"]:
        fixed += 1; h = {**homes[d], **r, "rendered": True}
        homes[d] = c.channel(h) if r["youtube"] else h
json.dump(list(homes.values()), open(f, "w"))
print("zero-link sites", len(zero), "rendered", sum(r is not None for _, r in res), "corrected", fixed)
