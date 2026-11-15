# EU consumer and passenger rights: a RAG prototype

Mid-term project for *Large Language Models*.
A retrieval-augmented question-answering system over ten Your Europe pages: it finds the relevant
paragraphs for a question, answers in one or two sentences with citations such as `[bus.txt#4]`,
and replies "Not in the documents." when the pages do not cover the question.

## Documents
 
Ten pages from the European Commission's [Your Europe](https://europa.eu/youreurope/) portal, reused
under CC BY 4.0 (Commission Decision 2011/833/EU). URLs, page dates and the changes made are in
[`SOURCES.md`](SOURCES.md).
 
| File | Topic |
|---|---|
| `air.txt`, `rail.txt`, `bus.txt` | passenger rights: delays, cancellations, compensation, complaints |
| `package.txt` | package travel and linked travel arrangements |
| `guarantees.txt`, `returns.txt`, `delivery.txt` | shopping: legal guarantee, 14-day withdrawal, delivery and customs duty |
| `roaming.txt` | using a mobile phone in another EU country |
| `healthcare.txt` | the European Health Insurance Card on temporary stays |
| `disputes.txt` | resolving consumer disputes out of court |
 
264 chunks: one paragraph per chunk, no page title or section heading prepended, blocks under 15 words
merged into the next block of the same section, blocks over 130 words split at sentence boundaries,
navigation-only sections and duplicate fragments removed.
 
## How to run
 
Requires Python 3 and [Ollama](https://ollama.com) with two models:
 
```
pip install requests numpy rank-bm25 beautifulsoup4
ollama pull qwen3-embedding:0.6b
ollama pull qwen3.5:4b
```
 
1. `python build_documents.py`: downloads the ten pages and writes `my_documents/*.txt`,
   `youreurope_handbook.json` and `SOURCES.md`.
2. `python BM_25_new_europe-rights.py`: compares BM25, dense and hybrid retrieval on the questions
   in `youreurope_queries.json` (Hit@1, Hit@3, Recall@10). This is the "before" run.
   `python BM_25_new_europe-rights_with_controlled_change.py` is the same script with one change,
   stop-word removal in the BM25 tokenizer; this is the "after" run.
3. `python rag_midterm.py`: retrieves the top 3 chunks per question, generates the answers and writes
   the files in `submission/`. Run it a second time after filling in the verdicts; it reuses
   `results/run_log.json` instead of calling the model again (a copy of the logged run is in `results/`).
## Setup
 
| Parameter | Value |
|---|---|
| Embedding model | qwen3-embedding:0.6b (1024 dimensions, vectors normalised to length 1) |
| Prefixes | none |
| Chunk unit | paragraph, at most 130 words, no overlap |
| Retrieval | dense, cosine similarity, top k = 3 |
| Generator | qwen3.5:4b, temperature 0, thinking off, at most 200 tokens |
| Prompt | [`submission/code/prompts.md`](submission/code/prompts.md) |
 
## Results
 
**Retrieval** (8 answerable questions, before the stop-word change):
 
| Method | Hit@1 | Hit@3 | Recall@10 |
|---|---|---|---|
| BM25 | 25.0% | 75.0% | 75.0% |
| Dense | 75.0% | 75.0% | 65.6% |
| Hybrid (RRF, k = 15) | 62.5% | 75.0% | 84.4% |
 
**Controlled change**: removing stop words in BM25. BM25 Recall@10 stayed at 75.0%, but Hit@3 fell
to 62.5%: Q6 gained (the gold chunk moved from rank 5 to 3), but Q2 (rank 3 to 4) and Q7 (rank 2 to 6)
were lost; in Q7 "long" now matches "long-distance", and "complain" does not match "complaint" without
stemming. Hybrid Hit@1 fell from 62.5% to 50.0%. Dense retrieval was unchanged, as expected.
 
**Answers** (11 questions, judged by hand): 4 correct, 3 correct refusals, 2 retrieval failures,
2 generation failures.
 
- *Retrieval failure (Q1):* the delay-compensation chunk was not retrieved; two near-identical chunks
  about alternative travel arrangements took two of the three places. The answer correctly said the
  passages give no share of the fare.
- *Retrieval failure (Q4):* the chunk with EUR 250 for flights of 1 500 km or less was not retrieved;
  the answer correctly said the amount was not given.
- *Generation failure (Q6):* the chunk listing concert tickets as an exception to the 14-day
  withdrawal right was ranked first, but the answer said yes from the general rule.
- *Generation failure (Q8, ambiguous):* the answer tied the refund for a cancelled flight to
  "exceptional circumstances", which apply only to package travel, and did not mention that trains
  and buses have different rules.
- *Refusals:* all three were refused with nothing cited, but only Q11 gave the exact refusal line;
  on Q9 and Q10 the model added an explanation before it.
## Limitations
 
- Eleven questions and one generator; differences of one question move a metric by 9 to 12.5 points.
- The stop-word change was chosen after seeing the first retrieval results.
- Two near-duplicate chunks (`rail.txt#23`, `#35`) and one navigation line (`delivery.txt#8`) remain
  in the corpus.
- The pages describe EU rules as of their "last checked" dates (January to October 2026);
  national rules and later changes are not covered.
