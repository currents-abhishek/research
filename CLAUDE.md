# CLAUDE.md

Rules for writing on this site. Setup and components are in `README.md`; page shape and worked edits are in `VOICE.md`. Read both before drafting. Where they disagree with this file, this file wins.

Examples come from `social-profiles-google-rankings-study.mdx` (2026-12-23).

## Third-party research

- **Keep it separate from our own.** Set `source:` in the frontmatter. The listing section, label, credit box and byline follow from it.
- **It is an audit, not a summary or a quote.** Test the main claim on our own random sample before the post goes live. The build fails without `source.audit`.
- **Write the test plan before collecting data**, including what would count as supported, inconclusive or contradicted. Plan, scripts and results go in `audits/<slug>/`.
- **Credit the author and link to the original**, in the credit box and again at the end.
- **If the author hasn't published the raw data, say so as a caveat.** Publish ours as a CSV.
- **Keep it short:** about 300 words.

## Lead with the main claim

- The main claim is the article. It gets the title, the graph, the first section and the verdict.
- Other claims are side notes. Put them in a short section lower down. An inconclusive side claim never decides the verdict.
- The verdict says only what the main claim's data supports. If the range includes zero, the most it can be is "partly supported", and the post says why.
- If a verdict changes after the results are in, `RESULTS.md` says so.

## Top of the page: directionally correct. Details: caveats.

- **Above the first section, say which way the finding points and stop.** That covers the title, subtext, meta description, "What this means for us", the graph and its caption. No caveats there: no "small sample", "not certain" or "could be chance".
- **Caveats go in the main section and below**, where we get into the details: ranges, chance, controls, missing data, what the author didn't publish. Always include them there.
- **Directionally correct still means true.** "Tend to", "we see an edge" and "about five positions" are fine. "Proves", "confirms" and "causes" are not, unless the data shows it. If the direction itself is in doubt, it isn't the headline.
  - Bad subtext: "And we see an edge, about five positions. But we had a small sample size, so we're not certain (it is, however, clearest for small sites)."
  - Good subtext: "And we see an edge, about five positions."

## Titles

- State the finding in one short, plain sentence, about the subject and not about our test. Use numerals: "2-3", not "two or three".
- One soft verb at most ("tend to"). Never stack hedges.
  - Bad: "In our test, sites with two or three social profiles seem to rank higher on Google"
  - Good: "Sites with 2-3 social profiles tend to rank higher on Google"
- If a founder words a title, use it as given.

## Subtext

- Three short beats: what the study found, what we tested and on how much data, what we saw. Then stop.

## Graphs

- Every post gets one simple, catchy graph, directly under the "What this means for us" line.
- Few bars, big numbers, readable at a glance. Match the existing look: `#2f3237` background, blue `#3987e5`, orange `#d95926`, JetBrains Mono.
- Keep it small: text-column width and short. Use `wide` only when the data needs the room, like the freshness histogram.
- No confidence ranges on the graph. They go in the table in the main section.
- The caption says what each bar and colour is and which way it points. No caveats.

## Humanizing

- Run every article through the humanizer (`/humanize`) before it goes live. The skill is local and not in git.
- Use the main humanizer. If only the older fallback answers, say so, and rerun when the main one is back.
- Pick the most reworded version that keeps the meaning and sounds least like AI.
- Leave minor spelling and grammar mistakes in. Don't tidy the result.
- Fix factual errors with the smallest edit that makes the line true. Don't go back to the original sentence.
- It invents things. Check every number, comparison and claim of certainty against the version before humanizing. "Our test proves it" and made-up ranges both came out of it.

## Before it goes live

- Build, then show the post in the local preview.
- Pushing to `main` publishes. Commit or push only when asked.
- This repo is public. Keep internal server addresses, credentials and private conversations out of it.
