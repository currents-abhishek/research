"""Score the audit from the published CSV: python3 score.py <data-2026-12-28-ai-search-visibility.csv>"""
import csv, itertools, random, sys

RUNS = {"nothing (first ask)": "A1", "nothing (asked again)": "A2", "persona added": "P", "country: United Kingdom": "C", "next day": "D"}
B = {(r["question_id"], r["engine"], RUNS[r["what_changed"]]): set(r["brands"].split("|")) for r in csv.DictReader(open(sys.argv[1]))}
QS, ENGINES = sorted({k[0] for k in B}), sorted({k[1] for k in B})
mean = lambda v: sum(v) / len(v)
overlap = lambda a, b: len(B[a] & B[b]) / len(B[a] | B[b])

def question(q):
    o = {"repeat": mean([overlap((q, e, "A1"), (q, e, "A2")) for e in ENGINES])}
    for name, run in (("persona", "P"), ("country", "C"), ("day", "D")):
        o[name] = mean([overlap((q, e, a), (q, e, run)) for e in ENGINES for a in ("A1", "A2")])
    o["engine"] = mean([overlap((q, e, a), (q, f, a)) for e, f in itertools.combinations(ENGINES, 2) for a in ("A1", "A2")])
    return o

P, rng = {q: question(q) for q in QS}, random.Random(1)
samples = [[rng.choice(QS) for _ in QS] for _ in range(10000)]
def ranged(f):
    s = sorted(mean([f(P[q]) for q in x]) for x in samples)
    return 100 * mean([f(P[q]) for q in QS]), 100 * s[250], 100 * s[9749]

verdicts = []
print("same question asked again: overlap %.1f (%.1f to %.1f)" % ranged(lambda o: o["repeat"]))
for name in ("persona", "country", "engine", "day"):
    d, lo, hi = ranged(lambda o: o["repeat"] - o[name])
    v = "real change" if lo > 0 and d >= 5 else "no meaningful change" if hi < 10 else "unclear"
    verdicts.append(v)
    print("%s: overlap %.1f (%.1f to %.1f)" % (name, *ranged(lambda o: o[name])), "| drop %.1f (%.1f to %.1f) -> %s" % (d, lo, hi, v))
real, none = verdicts.count("real change"), verdicts.count("no meaningful change")
print("verdict:", "confirmed" if real >= 3 else "refuted" if none >= 3 else "inconclusive / mixed")
core = [len(set.intersection(*[B[q, e, r] for r in RUNS.values()])) >= 3 for q in QS for e in ENGINES]
print("three or more brands in all five lists: %d of %d" % (sum(core), len(core)))
