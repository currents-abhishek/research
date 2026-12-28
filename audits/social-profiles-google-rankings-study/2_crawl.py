"""Fetch each ranking domain's homepage once; record the social platforms it links to,
and check every linked YouTube channel. Usage: 2_crawl.py <out dir>"""
import sys, json, re, gzip, urllib.request, urllib.error, urllib.parse as up
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from datetime import datetime, timezone
out = Path(sys.argv[1])
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0 Safari/537.36"
PLAT = {"facebook.com": "facebook", "fb.com": "facebook", "instagram.com": "instagram", "x.com": "x", "twitter.com": "x",
        "youtube.com": "youtube", "linkedin.com": "linkedin", "tiktok.com": "tiktok", "pinterest.com": "pinterest",
        "github.com": "github", "g2.com": "g2", "yelp.com": "yelp", "trustpilot.com": "trustpilot", "reddit.com": "reddit"}
SHARE = re.compile(r"/(sharer|share|intent|shareArticle|submit|pin/create|dialog|embed|watch|hashtag|search|plugins|tr\b|p/|reel/|status/|policy|policies|legal|privacy|t/terms)", re.I)

def platform(url):
    try:
        p = up.urlparse(url if "//" in url else "https://" + url)
        h = (p.hostname or "").lower()
    except ValueError: return None  # malformed href
    h = ".".join(h.split(".")[-2:])
    if h not in PLAT or len(p.path.strip("/")) == 0 or SHARE.search(p.path): return None
    return PLAT[h]

def fetch(url, cap=3_000_000, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip", "Accept-Language": "en-US,en", "Cookie": "SOCS=CAI"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            b = r.read(cap)
            if b[:2] == b"\x1f\x8b":
                import zlib; b = zlib.decompressobj(31).decompress(b, 6_000_000)
            return r.status, b.decode("utf-8", "replace"), r.geturl()
    except urllib.error.HTTPError as e: return e.code, "", url
    except Exception as e: return None, type(e).__name__, url

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.ld = []; s.words = 0; s.skip = 0; s.inld = False
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == "a" and a.get("href"): s.links.append(a["href"].strip())
        if t in ("script", "style", "noscript"):
            s.skip += 1; s.inld = t == "script" and "ld+json" in (a.get("type") or "")
    def handle_endtag(s, t):
        if t in ("script", "style", "noscript"): s.skip = max(0, s.skip - 1); s.inld = False
    def handle_data(s, d):
        if s.inld: s.ld.append(d)
        elif not s.skip: s.words += len(d.split())

def home(dom):
    for u in (f"https://{dom}/", f"https://www.{dom}/"):
        st, t, final = fetch(u)
        if st == 200 and len(t) > 500: break
    if st != 200 or len(t) <= 500: return {"domain": dom, "status": st, "ok": False}
    p = P()
    try: p.feed(t)
    except Exception: pass
    same = []
    for block in p.ld:
        for m in re.findall(r'"sameAs"\s*:\s*(\[[^\]]*\]|"[^"]*")', block): same += re.findall(r'"([^"]+)"', m)
    same = [x.replace("\\/", "/") for x in same]
    vis = sorted({x for x in map(platform, p.links) if x}); sa = sorted({x for x in map(platform, same) if x})
    yt = next((l for l in p.links + same if platform(l) == "youtube"), None)
    return {"domain": dom, "status": st, "ok": True, "visible": vis, "same_as": sa, "words": p.words, "n_links": len(p.links), "youtube": yt}

def channel(rec):
    st, t, _ = fetch(up.urljoin("https://www.youtube.com/", rec["youtube"]))
    m = re.search(r'"externalId":"(UC[\w-]{22})"|channel_id=(UC[\w-]{22})', t or "")
    r = {"yt_status": st, "yt_last": None}
    if m:
        st2, x, _ = fetch("https://www.youtube.com/feeds/videos.xml?channel_id=" + (m[1] or m[2]))
        d = re.findall(r"<published>([^<]+)</published>", x)[1:]  # first is the channel's own date
        r.update(yt_channel=True, rss_status=st2, yt_last=max(d) if d else None)
    return {**rec, **r}

def homes(chunk):  # one process per chunk: parsing is CPU-bound
    with ThreadPoolExecutor(20) as ex: return list(ex.map(home, chunk))

if __name__ == "__main__":
    doms = sorted({re.sub(r"^www\.", "", up.urlparse(o["link"]).hostname or "") for f in (out / "serp").glob("*.json") for o in json.loads(f.read_text())["organic"]})
    with ProcessPoolExecutor(4) as ex: recs = [r for c in ex.map(homes, [doms[i::4] for i in range(4)]) for r in c]
    with ThreadPoolExecutor(12) as ex: yt = list(ex.map(channel, [r for r in recs if r.get("youtube")]))
    by = {r["domain"]: r for r in recs}; by.update({r["domain"]: r for r in yt})
    (out / "homes.json").write_text(json.dumps(list(by.values())))
    import collections
    print("hosts", len(doms), "ok", sum(r["ok"] for r in recs), "yt", len(yt), collections.Counter(r["yt_status"] for r in yt),
          "dated", sum(bool(r["yt_last"]) for r in yt))
