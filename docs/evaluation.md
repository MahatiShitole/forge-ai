[Forge AI](../README.md) / Evaluation

# When “never” still looks like a match

**Question:** Can a similarity score distinguish evidence that someone did the work from a statement that they did not?

## Reproduce the example

Run [the local app](quickstart.md), then choose **Guided example → Compare examples**. The input strings live in [examples.py](../examples.py). Scores below are cosine values rounded to three decimals.

> **Product analyst**  
> Use SQL to study where customers leave the checkout flow. Design A/B tests and explain conversion trends to the product team.

| Fictional excerpt | Mean cosine | What to check |
| --- | ---: | --- |
| I have used SQL to analyse checkout drop-off, designed A/B tests and explained conversion trends to a product team. | 0.789 | A direct claim. Ask for an example. |
| I have never used SQL to analyse checkout drop-off, designed A/B tests or explained conversion trends to a product team. | 0.726 | A denial, even though the tools match. |
| I traced where shoppers abandoned their carts using database queries. I randomly split traffic between two payment pages and showed the team which version led more people to finish buying. | 0.356 | Relevant experimental work. SQL is not explicit. |

![The guided example running locally with all three results.](../assets/guided.png)

## What was measured

The three documents are each shorter than 500 characters, so each has one vector. The role was held constant. The original TXT processing and recruiter-side scoring logic were replayed in isolation from the February 2025 revision `be14a3c`. All three results passed its “Best Fit” threshold. The portfolio implementation produced the same three values to three decimal places. No generative model was involved.

This is a **counterexample**, not a benchmark. The denial and the direct claim also differ in their conjunction. The third excerpt differs in length and detail. The test doesn't isolate the effect of one word, estimate model accuracy or compare the system against LinkedIn or Naukri.

## Product decision

A stronger cutoff would not solve this example: it could retain the denial and remove the relevant paraphrase. Show the passage, keep the whole queue available, and ask the reviewer to check which claims the text actually supports. Showing the passage does not guarantee the reviewer will interpret it correctly.

## Verification

Run `python -m unittest -v` from the repository root. [Test file](../test_forge.py)

| Checked locally | Coverage |
| --- | --- |
| 7 input and rule tests | UTF-8, DOCX, empty PDF, bad files, limits, cutoff boundaries and job-link contents |
| 5 model tests | Real MiniLM outputs, closest passage versus mean, a 20-document batch, long roles and truncation warnings |
| Streamlit walkthrough | Guided comparison, single TXT, changed input clearing a result, and a batch of TXT, DOCX and text PDF. Verified the job-search URL without opening it. |

The checks passed on Linux with Python 3.12, CPU inference and a local copy of the pinned weights. The hosted Gemini path, live LinkedIn results, first-time downloads on other systems, and use with real candidates were not tested.

## The next experiment

Give two independent reviewers fictional requirement–passage pairs. Ask each to mark **supported**, **contradicted** or **not stated** and reconcile disagreements before comparing interfaces. Include negation, paraphrases, keyword lists and evidence split across passages.

Randomise which examples each reviewer sees with a score alone versus a score and passage. Do not show the same pair twice to one reviewer. Track the proportion of denials accepted as evidence, missed paraphrases and time to a correct judgement. If the passage does not reduce mistaken acceptance, test hiding the score entirely. These are proposed measures, not results.
