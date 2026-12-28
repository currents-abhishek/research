# Audit plan: The Social & SEO Study (Ilias Ism)

Written 2026-12-23, before any data was collected.

## Claims tested

1. **Main claim.** Within the same Google search, sites linking to 2-3 social platforms rank about 3.3 positions better than sites linking to none, after controlling for authority.
2. Most of the raw gap (about 92%) disappears once authority is controlled.
3. The edge is larger for small sites and near zero for the largest.
4. YouTube channels idle for 90+ days go with the same rankings as active ones.
5. Sites linking to a dead YouTube URL rank about 10 positions worse.

## Sample

- Frame: US Google autocomplete suggestions for seed terms in seven verticals the study names (local service, finance, SaaS, e-commerce, health, free tools, roundups). Ten queries per vertical drawn at random, seed 20261223.
- For each query, results pages 1, 3, 6 and 10: up to 40 rows spanning positions 1-100.
- Social platforms, marketplaces' own social pages and duplicates of a domain within a query are dropped (best position kept).

## Measures

- Social platforms: distinct platforms linked from the homepage, visible links or JSON-LD `sameAs`, from one live fetch. Share and intent links do not count.
- Authority: Common Crawl domain graph (Oct-Dec 2026), log harmonic-centrality rank and log PageRank rank.
- Page: homepage or inner page, URL depth, homepage word count.

## Test

Position regressed on platform bucket (0, 1, 2-3, 4+), with a fixed effect per query. Standard errors clustered by domain. Positive = better ranking.

## How we read claim 1

- **Supported:** the 95% interval for 2-3 vs 0 excludes zero and includes +3.3.
- **Contradicted:** the interval excludes +3.3.
- **Inconclusive:** the interval includes both zero and +3.3.

## Not testable here

Causation. The study's own rows, because the raw data is not published. Backlink counts and Chrome traffic, which it controls for and we replace with Common Crawl centrality.
