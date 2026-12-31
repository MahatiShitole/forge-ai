![Forge AI: Career intelligence and recruitment. AI product case study by Mahati Shitole.](assets/forge-ai.png)

# Forge AI

**What should a recruiter see when a résumé says “I have never used SQL”?**

Forge AI compares a job description with résumé text. Job seekers can check how they describe their work. Recruiters can open the passages behind a match. The interesting part is what happens when the words line up but the meaning doesn't.

**[Product case study (PDF)](docs/forge-ai-case-study.pdf) · [Try the example](docs/quickstart.md) · [Explore the code](forge.py) · [See the tests](docs/evaluation.md)**

### KSCST · Best Project of the Year

Our four-person team received this recognition under the **48th Student Project Programme, 2024–25**. KSCST lists the project under its academic title, *AI-Driven Talent Acquisition Engine and Career Fit Assessment Platform*. [Official record, entry 25, page 5](https://www.kscst.org.in/spp/48_series/48S_SPP_best_performing_college_and_best_projects_of_the_year_awards.pdf#page=5)

## My role in the project

I'm [Mahati Shitole](https://github.com/MahatiShitole). I interviewed job seekers and a recruiter, compared LinkedIn and Naukri, and helped define and build both sides of the prototype. We refined it between competition rounds using evaluator feedback.

Here’s the problem in one example. A recruiter searches for “A/B testing.” A candidate writes “split traffic between two payment pages.” How can we help the recruiter spot the connection without assuming the candidate has every skill the role requires?

## One role, three answers

The role asks a product analyst to use SQL, design checkout experiments and explain conversion trends. In a follow-up test, three fictional excerpts went through the original scoring logic.

![Cosine similarity: direct claim 0.789, denial 0.726, related work described in different words 0.356.](assets/comparison.png)

The original rules put **all three in the same “Best Fit” group**. The denial shared a lot of language with the role. The third example described a relevant experiment but never named SQL. A useful follow-up would be: *What did you use to query the checkout events?*

The portfolio edition shows the closest passage beside the score. A reader can inspect the claim, challenge it or ask for more detail. **Similarity measures text, not competence.** These three examples illustrate a failure mode, not an accuracy estimate.

[Read the exact inputs and results](docs/evaluation.md) · [View the running example](assets/guided.png)

## Two ways to use it

| Job seeker | Recruiter |
| --- | --- |
| Upload one fictional résumé. Review the closest passage and decide what evidence needs clarifying. Optional Gemini feedback covers gaps, wording and interview practice. | Compare up to 20 fictional documents with one role. Open each result to inspect the text, including lower-scoring examples. Nothing is automatically rejected. |
| [![Job seeker view showing the closest passage for a product analyst role.](assets/job-seeker.png)](assets/job-seeker.png) | [![Recruiter view showing three fictional documents grouped for review.](assets/recruiter.png)](assets/recruiter.png) |

## What runs under the hood

![Job description and 500-character résumé passages are encoded by MiniLM. Mean cosine and a nearest-passage search feed separate parts of the interface.](assets/pipeline.png)

The original Streamlit prototype built a FAISS index but computed similarity separately. In this edition, **FAISS retrieves a passage** and **mean cosine summarises the document**. Gemini is optional and cannot change either result. LinkedIn opens a job search, not a connected account.

[Architecture and changes since the academic version](docs/architecture.md) · [Testing and limitations](docs/evaluation.md)

## Run locally

Use Python 3.12 in a fresh virtual environment. From the repository root:

```bash
python -m pip install -r requirements.txt
python -m streamlit run ats9.py --server.address 127.0.0.1
```

Choose **Guided example → Compare examples**. The first run downloads the model. No API key is required. Run `python -m unittest -v` to check the local comparison. [Setup for Windows, macOS and Linux](docs/quickstart.md)

Use fictional documents only. This research prototype has not been validated for hiring decisions.

## Team

**Mahati Shitole · Udaykiran Bawage · Shaheema Maliha Feroz · Gufran Ahmed Khan**  
Guru Nanak Dev Engineering College, Bidar · Guide: Dr. Dayanand Jamkhandikar · KSCST 48S_BE_6462

The award recognises the academic team project. The guided example, follow-up evaluation and interface revisions are later portfolio work.

[Mahati's portfolio](https://www.mahatishitole.in/) · [LinkedIn](https://www.linkedin.com/in/mahatishitole/)
