# Results, 2026-12-23

**Main claim: published as "partly supported"; "inconclusive" under the rule in PLAN.md.** 2-3 platforms vs none: +5.0 positions (95% range -1.1 to +11.0) with authority and page controls. The range includes zero and the study's +3.3. Full output: `results.txt`.

The published verdict was changed after the results were seen, at the founder's request to judge the article on its main claim. Basis: same direction as the study, +3.3 inside our range, and the smallest third of sites excludes zero (+0.2 to +18.6). It is not "supported", because the all-sites range includes zero.

## Where we departed from, or had to interpret, PLAN.md

- The plan did not say which control set decides the verdict. We use authority plus page features, matching the study's "full authority and HTML controls". With authority alone the range is +0.2 to +11.8, which would read as "supported".
- After the first run, a check of 24 homepages with no social links found 4 whose links load through JavaScript. We re-read all 259 in Chrome: 219 rendered, 21 corrected. Sites where we had already found some links were not re-read, so their counts may be low.
- Before that correction, active YouTube channels beat dormant ones by +5.9 (+0.2 to +11.7). After it: +4.4 (-1.4 to +10.2).

## Settling it

The standard error is about 3.1 positions. Detecting +3.3 with 80% power needs about 1.2, so roughly 480 searches in this design: about 1,900 Serper credits, or 1,640 on top of these 70 searches.

## Rerun

    python3 1_sample.py <acme-growth path> <data dir>
    bash 2_authority.sh <data dir>; python3 2_crawl.py <data dir>
    python3 3_analyze.py <data dir> <data dir>/rows.csv
    python3 4_render_check.py <data dir> <data dir>/rows.csv
    python3 3_analyze.py <data dir> <data dir>/rows.csv
