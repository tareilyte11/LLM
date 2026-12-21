# EU consumer and passenger rights: a RAG prototype

Mid-term project for *Large Language Models*.
A retrieval-augmented question-answering system over ten Your Europe pages: it finds the relevant
paragraphs for a question, answers in one or two sentences with citations such as `[bus.txt#4]`,
and replies "Not in the documents." when the pages do not cover the question.

## Documents
 
Ten pages from the European Commission's [Your Europe](https://europa.eu/youreurope/) portal, reused
under CC BY 4.0 (Commission Decision 2011/833/EU). URLs, page dates and the changes made are in
[`data/SOURCES.md`](data/SOURCES.md).
 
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
 
## Repository layout

```
data/                         inputs shared by the mid-term and the final project
  raw_html/                   downloaded Your Europe pages (cache, so no network is needed)
  documents/                  the ten .txt documents, one paragraph per chunk
  youreurope_handbook.json    the same chunks as JSON (used by the retrieval comparison)
  youreurope_queries.json     11 dev questions with gold chunks and answers
  youreurope_test_queries.json  30 held-out test questions (final project)
  SOURCES.md                  URLs, page dates, licence
midterm/                      mid-term code
final/                        final-project code (see final/README.md)
results/midterm/              mid-term outputs (retrieval logs, run log, review.md, top-k experiment)
results/final/                final-project outputs (dev/, test/, cache/)
submission/                   files handed in for the mid-term (snapshot, not edited)
archive/first_assignment/     the first BM25 assignment, kept for reference
```

All scripts find their files relative to the repository, so they can be run from any folder;
the commands below assume the repository root.

## How to run
 
Requires Python 3 (tested with 3.14) and [Ollama](https://ollama.com). Create a virtual environment and
install the dependencies from [`requirements.txt`](requirements.txt):

```
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
ollama pull qwen3-embedding:0.6b   # embeddings
ollama pull qwen3.5:4b             # answer generation
ollama pull qwen3:8b               # LLM judge (final project only)
```

The mid-term scripts need only `requests`, `numpy`, `rank-bm25` and `beautifulsoup4`; `sentence-transformers`
(the V4 reranker) and `matplotlib` (the ladder plot) are used only in `final/`.

**Model versions.** The saved results were produced with these Ollama model versions (digests, also recorded in
every `results/final/<split>/V*.json`):

| Model | Digest |
|---|---|
| qwen3-embedding:0.6b | `ac6da0dfba84` |
| qwen3.5:4b | `d8b0f5e9760c` |
| qwen3:8b | `500a1f067a9f` |

Ollama tags can point to newer versions later; check yours with `ollama list`. All model calls of the final
project are cached in `results/final/cache/`, so `final/run.py`, `final/judge.py` and `final/evaluate.py`
reproduce the saved results without calling the models. Answers generated again without the cache, or with
another model version, may differ.
 
1. `python midterm/build_documents.py`: downloads the ten pages and writes `data/documents/*.txt`,
   `data/youreurope_handbook.json` and `data/SOURCES.md`.
2. `python midterm/retrieval_comparison.py`: compares BM25, dense and hybrid retrieval
   (Hit@1, Hit@3, Recall@10) and writes `results/midterm/retrieval_before.txt`. This is the "before" run.
   `python midterm/retrieval_comparison_stopwords.py` is the same script with one change,
   stop-word removal in the BM25 tokenizer; it writes `results/midterm/retrieval_after.txt` (the "after" run).
   Both scripts now read the 30 test questions (`data/youreurope_test_queries.json`); the saved outputs are
   the numbers in Tables 10 and 11 of the final report. The mid-term ran them on the 11 dev questions
   (`data/youreurope_queries.json`); those results are the Results section below. To repeat the dev run,
   change the file name in the two `open(...)` calls of each script.
   The tuning experiments in Tables 2 to 4 of the report (BM25 `k1`, `b`, `epsilon`; embedding model and
   precision; RRF constant) have no separate script: they were run by changing these constants in
   `retrieval_comparison.py` (`BM25Okapi(...)`, `MODEL`, `dtype`, `rrf_k`) on the dev questions.
3. `python midterm/answer_questions.py`: retrieves the top 3 chunks per question, generates the answers and writes
   the files in `submission/`. Run it a second time after filling in the verdicts; it reuses
   `results/midterm/run_log.json` instead of calling the model again. The answers to judge are listed in
   `results/midterm/review.md`.
4. `python midterm/topk_experiment.py` (optional): the same system with k = 1, 3, 5, 10; writes
   `results/midterm/topk_summary.md` and `results/midterm/topk_review.md`.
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
 
These are the mid-term results on the 11 dev questions. The final-project results are in
[`results/final/test/report.md`](results/final/test/report.md) and in the final report.
 
**Retrieval** (8 answerable dev questions, before the stop-word change):
 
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
2 generation failures. These are the verdicts in `JUDGEMENTS` (`midterm/answer_questions.py`) and
`submission/answers.json`. Table 8 of the final report re-grades the same answers with a stricter rubric
(a correct answer cites only gold chunks; a correct refusal is exactly the refusal line with no citations):
2 correct, 1 correct refusal, 2 citation failures (Q2, Q3), 2 retrieval failures, 2 generation failures,
2 false answers (Q9, Q10).
 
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
