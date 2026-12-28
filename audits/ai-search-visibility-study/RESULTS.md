# Results, 2026-12-28

**Main claim: "supported" ("confirmed" under PLAN.md).** Three of the four changes are a real change; waiting a day is not. Full output: `results.txt`.

| Change | AirOps | Our overlap (95% range) | Drop against asking again | By our rule |
|:--|--:|--:|--:|:--|
| Persona | 22.2% | 45.2% (40.9 to 49.5) | 23.0 points (19.0 to 27.3) | real change |
| Country (US to UK) | 32.5% | 49.4% (43.5 to 55.5) | 18.8 points (12.9 to 25.1) | real change |
| Engine | 22.7% | 52.3% (47.1 to 57.8) | 15.8 points (12.6 to 19.2) | real change |
| Next day | 37.0% | 67.2% (63.7 to 70.6) | 1.0 point (-2.6 to 4.6) | no meaningful change |
| None, asked again | not given | 68.2% (63.2 to 73.1) | | baseline |

- None of AirOps' four figures is within 10 points of ours. Their questions, personas and name rules are not published, so a different level does not show they are wrong.
- An immediate repeat already shows 97% of the next-day change.
- Three or more brands are in all five lists in 46 of 120 question-engine pairs (38%). The plan calls a core common at two thirds, so this does not count against "no simple playbook".
- Persona answers name fewer brands (4.9 on average, against 6.5), which explains part of that drop.

## Read this with the verdict

- The match between our outcome words and the site's was set after the first four runs had been seen, when three real changes were already showing. The rule itself was fixed before any data.
- Only the brand part of the claim is tested, not where engines look or what counts as evidence. AirOps' "four weeks later" figure (26.9%) is not tested.
- A model read the brand names. In 30 answers from the first day, about 10 of some 185 names looked wrong, mostly tools an option connects to.
- The ranges above come from the study's own random draws; `score.py` draws again, so its range ends can differ by about 0.2.

## Rerun

    python3 score.py ../../public/data-2026-12-28-ai-search-visibility.csv

The collection scripts are not included, because they depend on private tools.
