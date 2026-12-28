# Audit plan: does changing one thing change which brands AI names?

Fixed 2026-12-27, before any answer was collected. Later changes go under "Amendments", dated.

## Claim under test
AirOps, "What the hell happened in AI search in 2026?" (Jason Saltzman, 8 Dec 2026):
> "There is no simple playbook. Change one dimension and you can change where the engine looks, what counts as evidence, and which brands make the cut."

Testable form, same report: "The quickest way to scramble a brand list is to touch practically anything."
Chart 6, brands in both answers as a share of brands in either: next day 37.0%, different country 32.5%, 4 weeks later 26.9%, different engine 22.7%, persona added 22.2%.

What the report does not give: an immediate repeat of the same question. Without it, change caused by the day, persona or country cannot be told from plain randomness.
It also shows 72-77% next-day "mention similarity" in chart 71, which does not sit easily with 37%.

We test the brand part ("which brands make the cut"). "Four weeks later" is out of reach now and is not tested.

## Design
- 40 US buyer questions that call for a list of brands (20 business, 20 consumer), no brand named, no country named. `questions.json`.
- 3 engines, the same three as chart 6: ChatGPT, Gemini, Google AI Mode, read signed out through DataForSEO's scrapers of the public products. The model label each returns is recorded.
- 5 runs per question and engine, 600 answers:
  - A1: the question, United States.
  - A2: the identical question again, same hour (the randomness baseline).
  - P: one persona sentence in front, United States. AirOps does not publish its persona wording; ours is in `questions.json`.
  - C: the identical question, United Kingdom.
  - D: the identical question, United States, about 24 hours after A1.
- Order: all A1 first, shuffled. Then A2, P and C shuffled together, so all three sit the same distance in time from A1.
- Different engine: compared across engines within the same run.

## Measure
- Brands named as an option the buyer could choose. Not counted: sources, reviewers, marketplaces named only as a place to look, and tools named only as an integration.
- Products collapse to their brand. Spelling, legal suffixes and sub-products collapse to one name.
- A model extracts names from each answer; a name not present in the answer text is dropped by code. A second pass groups variants per question, over all runs at once, without being told which run or engine a name came from.
- Overlap = brands in both / brands in either (AirOps' measure). Both lists empty: pair excluded. One empty: 0, counted and reported.
- Also reported: repeat rate = share of the first list's brands named again.
- Accuracy check: 30 random answers compared by hand with the extracted list; the same 30 are left in a file for a person.

## Rules
Drop = baseline overlap (A1 vs A2) minus overlap when one thing changes. For P, C and D, the changed run is compared with both A1 and A2 and averaged. For engine, the baseline is the average of the two engines' own baselines.
Average over the three engines equally; 95% ranges by resampling questions (10,000 times).

Each dimension (day, persona, country, engine):
- **Real change**: whole range above 0 and drop of at least 5 points.
- **No meaningful change**: whole range below 10 points, and not a real change.
- **Unclear**: anything else.

Claim overall:
- **Confirmed**: at least 3 of the 4 dimensions are a real change.
- **Refuted**: at least 3 of the 4 are no meaningful change.
- **Inconclusive / mixed**: anything else, reported dimension by dimension.

Reported beside the verdict, whatever it is:
- Share of the next-day change that an immediate repeat already shows: (1 - baseline overlap) / (1 - next-day overlap).
- Whether each AirOps number is within 10 points of ours.
- **Stable core**: brands named in all five runs on one engine. We call a core common if at least two thirds of question-engine pairs keep 3 or more brands. A common core counts against "no simple playbook", without refuting the claim that lists change.

No overall verdict before the next-day run is in.

## Amendments

**2026-12-27, after the first four runs had been scored once.** Rules, questions and thresholds unchanged; both changes make the data follow the plan above.
1. Google AI Mode's product cards had lost their brand names in the text we first saved. We downloaded the original responses again and rebuilt the text.
2. The first name pass let in names the plan excludes (review sites, shops, connected tools) and split some brands. The grouping step now marks each name as an option or not. It sees names per question only, never the run or engine.

**2026-12-27, evening, after the partial results had been seen.**
3. We added two more identical next-day asks for a separate look at how steady lists are. They are not in the verdict, the article or the CSV.

**2026-12-28, after the first four runs had been seen and before any next-day data existed.** This site uses four verdict words, so our outcomes map to them: confirmed is "supported", refuted is "contradicted", mixed with at least one real change is "partly supported", mixed with none is "inconclusive".
