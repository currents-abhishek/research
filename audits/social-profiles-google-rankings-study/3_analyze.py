"""Within-query regressions, errors clustered by domain. Positive = better ranking.
Usage: 3_analyze.py <data dir> <rows.csv>"""
import sys, json, re, csv, math, urllib.parse as up
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
D = Path(sys.argv[1]); NOW = datetime(2026, 12, 23, tzinfo=timezone.utc)
PLATFORM = re.compile(r"(^|\.)(youtube|facebook|instagram|x|twitter|tiktok|linkedin|pinterest|reddit|github|yelp|trustpilot|g2|quora|threads)\.com$")
homes = {h["domain"]: h for h in json.loads((D / "homes.json").read_text())}
cc = {}
for l in (D / "ccranks.tsv").read_text().splitlines():
    h, _, pr, _, rev, n = l.split("\t"); cc[rev] = (int(h), int(pr))
def auth(host):
    p = host.split(".")
    for n in (3, 2):
        k = ".".join(reversed(p[-n:]))
        if len(p) >= n and k in cc: return cc[k]
best = {}; raw = plat = 0
for f in (D / "serp").glob("*.json"):
    j = json.loads(f.read_text())
    for i, o in enumerate(j["organic"], 1):
        raw += 1; u = up.urlparse(o["link"]); host = re.sub(r"^www\.", "", u.hostname or "")
        if PLATFORM.search(host): plat += 1; continue
        pos = (j["page"] - 1) * 10 + i; k = (j["q"], host)
        if k not in best or pos < best[k]["position"]:
            best[k] = dict(query=j["q"], vertical=j["vertical"], domain=host, position=pos, url=o["link"], depth=len([s for s in u.path.split("/") if s]))
rows = []; noh = noa = 0
for r in best.values():
    h, a = homes.get(r["domain"]), auth(r["domain"])
    if not h or not h["ok"]: noh += 1; continue
    if not a: noa += 1; continue
    last = h.get("yt_last")
    s = set(h["visible"]) | set(h["same_as"])
    yt = "none" if not h.get("youtube") else "dead" if h.get("yt_status") == 404 else "unknown" if not last else \
        "active" if (NOW - datetime.fromisoformat(last)).days <= 90 else "dormant"
    rows.append({**r, "platforms": len(s), "platform_list": "|".join(sorted(s)), "visible": len(h["visible"]), "same_as": len(h["same_as"]),
                 "words": h["words"], "cc_harmonic_rank": a[0], "cc_pagerank_rank": a[1], "youtube": yt})
rows.sort(key=lambda r: (r["query"], r["position"]))
print(f"raw rows {raw}, social-platform rows {plat}, unique query-site rows {len(best)}, no homepage {noh}, no authority {noa}, analysed {len(rows)}, sites {len({r['domain'] for r in rows})}, queries {len({r['query'] for r in rows})}")
with open(sys.argv[2], "w", newline="") as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)

def ols(rs, xs, controls):
    y = -np.array([r["position"] for r in rs], float)
    X = [[fn(r) for fn in xs.values()] for r in rs]
    if controls:
        for x, r in zip(X, rs):
            a, b = math.log(r["cc_harmonic_rank"]), math.log(r["cc_pagerank_rank"])
            x += [a, b, a * a / 10]
            if controls > 1: x += [r["depth"] == 0, r["depth"], math.log1p(r["words"])]
    X = np.array(X, float); q = np.unique([r["query"] for r in rs], return_inverse=True)[1]; g = np.unique([r["domain"] for r in rs], return_inverse=True)[1]
    for a in [y] + list(X.T): a -= (np.bincount(q, a) / np.bincount(q))[q]
    B = np.linalg.pinv(X.T @ X); b = B @ X.T @ y; e = y - X @ b
    S = np.zeros((g.max() + 1, X.shape[1])); np.add.at(S, g, X * e[:, None]); G = len(S)
    V = B @ S.T @ S @ B * G / (G - 1); se = np.sqrt(np.diag(V))
    return {k: (b[i], b[i] - 1.96 * se[i], b[i] + 1.96 * se[i], sum(bool(fn(r)) for r in rs)) for i, (k, fn) in enumerate(xs.items())}
def show(name, rs, xs, levels=(0, 1, 2)):
    print(f"\n{name} (n={len(rs)})")
    for c in levels:
        print("  ", ["raw", "authority", "authority+page"][c].ljust(15), "  ".join(f"{k} {v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}] n={v[3]}" for k, v in ols(rs, xs, c).items()))
B = {"1": lambda r: r["platforms"] == 1, "2-3": lambda r: r["platforms"] in (2, 3), "4+": lambda r: r["platforms"] >= 4}
show("CLAIM 1: platforms vs none", rows, B)
show("CLAIM 2: per extra platform", rows, {"per platform": lambda r: r["platforms"]})
cut = np.quantile([r["cc_harmonic_rank"] for r in rows], [1 / 3, 2 / 3])
for n, t in (("largest third", lambda r: r["cc_harmonic_rank"] <= cut[0]), ("middle third", lambda r: cut[0] < r["cc_harmonic_rank"] <= cut[1]), ("smallest third", lambda r: r["cc_harmonic_rank"] > cut[1])):
    show("CLAIM 3: " + n, [r for r in rows if t(r)], B, (1, 2))
Y = {k: (lambda r, k=k: r["youtube"] == k) for k in ("active", "dormant", "dead", "unknown")}
show("CLAIMS 4-5: YouTube vs no channel", rows, Y)
lv = [r for r in rows if r["youtube"] in ("active", "dormant")]
show("CLAIM 4 direct: active minus dormant", lv, {"active": Y["active"]})
print("dead-link sites", len({r["domain"] for r in rows if r["youtube"] == "dead"}))
print("\nEXTRA, not in the plan")
show("visible links only", rows, {"1": lambda r: r["visible"] == 1, "2-3": lambda r: r["visible"] in (2, 3), "4+": lambda r: r["visible"] >= 4}, (2,))
show("drop zero-link homepages under 100 words (likely JS-only)", [r for r in rows if r["platforms"] or r["words"] >= 100], B, (2,))
show("top 30 only", [r for r in rows if r["position"] <= 30], B, (2,))
has = [r for r in rows if r["platforms"] >= 2]
show("4+ minus 2-3", has, {"4+": B["4+"]}, (2,))
show("study's taper: 5-6 vs none", [r for r in rows if r["platforms"] in (0, 5, 6)], {"5-6": lambda r: r["platforms"] >= 5}, (2,))
