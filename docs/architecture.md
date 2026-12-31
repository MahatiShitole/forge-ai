[Forge AI](../README.md) / Architecture

# How a job description becomes a comparison

![MiniLM encodes a short role and separate résumé passages. Cosine similarity and FAISS return different outputs.](../assets/pipeline.png)

## Read the implementation in three stops

1. **[The interface](../ats9.py)** collects a short job description and either one document or a batch. The guided example supplies [three fictional inputs](../examples.py). An edit to the job, workspace or uploads clears the displayed result.
2. **[The local pipeline](../forge.py)** parses the file, splits the text, encodes the role once, then compares each document independently. Each FAISS index contains only that document's passages. There is no shared candidate database.
3. **[The tests](../test_forge.py)** exercise input limits, cutoffs, retrieval, negation and ordering. The tests use a real local encoder for the comparison cases.

## The two outputs

For a résumé with passages p₁ through pₙ and a role q, each vector has 384 components. The encoder is [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41). The app splits extracted text every 500 characters, without overlap.

**Document signal.** Compute cosine similarity between the role vector and each passage vector, then take their arithmetic mean. Cosine can range from −1 to 1. A value of 0.726 does not imply a 72.6% chance of success. A short final passage gets as much weight as a full passage.

**Passage for review.** Call `IndexFlatL2.search(query, 1)` on normalised vectors. For unit vectors, squared distance equals twice one minus their cosine. The smallest distance therefore identifies a passage with the highest cosine. This example is only one piece of the mean. For short documents with one passage, the retrieved text is simply the whole extracted document.

A direct maximum would suffice at this scale. The explicit FAISS lookup makes retrieval easy to inspect and compare. It does not establish a performance advantage.

## From academic prototype to portfolio edition

| Area | Academic version · February 2025 | Portfolio edition |
| --- | --- | --- |
| Input | Text PDF, DOCX paragraphs and TXT. A missing desktop image and a cross-view variable could interrupt startup. | No external image path. Uploads are validated per view. No scanned-document OCR. |
| Comparison | Built a FAISS index, then averaged all passage cosines. The index was never queried. | Retains mean cosine. Adds a separate passage lookup for inspection. |
| Labels | “Best Fit” at 0.35 or higher. “Moderate Fit” from 0.20 up to but excluding 0.34. Remaining values, including 0.34 through just below 0.35, fell to “Not Fit.” | Higher ≥ 0.35, Middle ≥ 0.20 and < 0.35, Lower < 0.20. The labels describe text similarity only. |
| Recruiter flow | The app warned above 20 uploads and sorted by category, not exact score. | Enforces 20. Keeps input order within each band. Displays the mean, filename and a passage. |
| Candidate feedback | Prompted Gemini for résumé feedback and interview questions. Model-generated assessments were independent of the computed similarity. | Local comparison works alone. Each optional request names the data that will go to Gemini. No generated score is used. |
| Job search | Built an India search link from the first line. The separate profile field attempted a raw page fetch. | Keeps the search link. No arbitrary profile URL fetch, account access or personalised job feed. |

## What can go wrong

- **Negation:** words can overlap even when the claim is the opposite. [See the reproduced case](evaluation.md).
- **Missing context:** a fixed split can separate a verb from its object. A résumé with unrelated sections may score lower because every passage counts equally.
- **Input length:** the encoder's window is 256 tokens including special tokens. Longer role text is rejected. Long passages can be truncated; the app flags this and shows the original passage, not just the visible model window.
- **Formatting:** the extractor reads text, not page design. Tables in Word, scans, columns and mixed-language documents can lose meaning. The tool cannot certify ATS readability.
- **Decision risk:** the bands are inherited heuristics. They have not been calibrated against job performance or reviewed for disparate impact. Do not screen real applicants with them.

[Local setup and data flow](quickstart.md) · [Evaluation](evaluation.md)
