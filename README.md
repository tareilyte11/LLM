# EU consumer and passenger rights: a RAG prototype

**Authors:** Liepa Franckevičiūtė, Živilė Tareilytė, Odeta Tomkevičiūtė, Eglė Vaitulevičiūtė
(Data Science, Faculty of Mathematics and Informatics, Vilnius University). Advisor: Tadas Danielius.

Course project for *Large Language Models* (2026), route *Knowledge assistants*.
A retrieval-augmented question-answering system over ten Your Europe pages: it finds the relevant
paragraphs for a question, answers in one or two sentences with citations such as `[bus.txt#4]`,
and replies "Not in the documents." when the pages do not cover the question.

The mid-term built and tuned the baseline (dense retrieval, top 3 passages, qwen3.5:4b). The final project
asks: **how do corpus cleaning, section headings, hybrid retrieval and reranking affect retrieval and answer
quality?** Each version V0–V4 adds one change and is evaluated on 30 held-out test questions, with an oracle
condition, a prompt-injection test and an LLM judge checked by hand. Details: [`final/README.md`](final/README.md).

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

264 chunks: one paragraph per chunk, blocks under 15 words merged into the next block of the same section,
blocks over 130 words split at sentence boundaries, navigation-only sections removed. The final project's V1
removes 9 near-duplicates and 1 link-only line (254 chunks); V2 adds the page title and section heading to each chunk.

## Questions

| File | Split | Questions | Use |
|---|---|---|---|
| [`data/youreurope_queries.json`](data/youreurope_queries.json) | dev | 11 (Q1–Q11): 8 answerable, 3 not | tuning and development |
| [`data/youreurope_test_queries.json`](data/youreurope_test_queries.json) | test | 30 (Q12–Q41): 26 answerable, 4 not | final comparison only |

Each question has a category (keyword, detail, multi_chunk, identifier, near_duplicate, paraphrase,
crosslingual, ambiguous, no_answer), gold chunk ids, a reference answer and a note on its main difficulty.
Three test questions are in Lithuanian.

## Repository layout

```
data/                         inputs shared by the mid-term and the final project
  raw_html/                   downloaded Your Europe pages (cache, so no network is needed)
  documents/                  the ten .txt documents, one paragraph per chunk
  youreurope_handbook.json    the same chunks as JSON (used by the retrieval comparison)
  youreurope_queries.json     dev questions
  youreurope_test_queries.json  test questions
  SOURCES.md                  URLs, page dates, licence
midterm/                      mid-term code
final/                        final-project code (see final/README.md)
results/midterm/              mid-term outputs (retrieval logs, run log, review.md, top-k experiment,
                              submission/: the files handed in for the mid-term)
results/final/                final-project outputs (dev/, test/, cache/)
archive/first_assignment/     the first BM25 assignment, kept for reference
```

All scripts find their files relative to the repository, so they can be run from any folder;
the commands below assume the repository root.

## Setup

Requires Python 3 (tested with 3.14) and [Ollama](https://ollama.com):

```
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
ollama pull qwen3-embedding:0.6b   # embeddings
ollama pull qwen3.5:4b             # answer generation
ollama pull qwen3:8b               # LLM judge (final project only)
```

The mid-term scripts need only `requests`, `numpy`, `rank-bm25` and `beautifulsoup4`; `sentence-transformers`
(the V4 reranker, `BAAI/bge-reranker-v2-m3`, downloaded on first use, ~2.3 GB) and `matplotlib` (the ladder
plot) are used only in `final/`.

**Model versions.** The saved results were produced with these Ollama model versions (digests, also recorded in
every `results/final/<split>/V*.json`):

| Model | Digest |
|---|---|
| qwen3-embedding:0.6b | `ac6da0dfba84` |
| qwen3.5:4b | `d8b0f5e9760c` |
| qwen3:8b | `500a1f067a9f` |

**Reproducibility.** All model calls of the final project are cached in `results/final/cache/`, so
`final/run.py`, `final/judge.py` and `final/evaluate.py` reproduce the saved results without calling the
models (only the V4 reranker is not cached). The mid-term answers are reused from `results/midterm/run_log.json`.
Answers generated again without the cache, or with another model version, may differ.

## How to run

**Mid-term** (baseline and tuning):

1. `python midterm/build_documents.py`: builds `data/documents/*.txt`, `data/youreurope_handbook.json` and
   `data/SOURCES.md` from the pages in `data/raw_html/` (downloads them only if missing).
2. `python midterm/retrieval_comparison.py`: compares BM25, dense and hybrid retrieval (Hit@1, Hit@3, Recall@10)
   and writes `results/midterm/retrieval_before.txt`. `python midterm/retrieval_comparison_stopwords.py` is the
   same script with stop-word removal in the BM25 tokenizer and writes `retrieval_after.txt`. Both scripts now
   read the test questions (the retrieval comparison in the final report); the mid-term ran them on the dev
   questions. To repeat the dev run, change the file name in the two `open(...)` calls of each script.
   The tuning experiments (BM25 `k1`, `b`, `epsilon`; embedding model and precision; RRF constant) were run on
   the dev questions by changing these constants in `retrieval_comparison.py`.
3. `python midterm/answer_questions.py`: retrieves the top 3 chunks per question, generates the answers and writes
   the files in `results/midterm/submission/` and `results/midterm/review.md`.
4. `python midterm/topk_experiment.py`: the same system with k = 1, 3, 5, 10; writes
   `results/midterm/topk_summary.md` and `topk_review.md`.

**Final project** (full protocol in [`final/README.md`](final/README.md)):

```
python final/build_headings.py                                   # once: section headings for V2–V4
python final/run.py --split test --variants V0 V1 V2 V3 V4       # the ladder
python final/run.py --split test --variants V0 V4 --oracle       # gold passages as context
python final/run.py --split test --variants V0 V4 --inject instruction
python final/run.py --split test --variants V0 V4 --inject instruction --defense
python final/judge.py --split test                               # rules + LLM judge
python final/evaluate.py --split test                            # tables -> results/final/test/report.md
```

## Results

**Final project, test split** (30 questions; full tables in
[`results/final/test/report.md`](results/final/test/report.md)):

| Version | Change | Hit@1 (/26) | Hit@3 (/26) | Success (/30) |
|---|---|---|---|---|
| V0 | dense retrieval (mid-term system) | 20 | 25 | 27 |
| V1 | + corpus cleaning | 20 | 25 | 26 |
| V2 | + section headings | 23 | 25 | 28 |
| V3 | + hybrid BM25 + dense (RRF) | 22 | 25 | 25 |
| V4 | + cross-encoder reranking | 26 | 26 | 24 |

- Reranking put a gold chunk first for every answerable question, but answer success did not follow: with the
  gold passages as context (oracle), V4 reached 28/30, so most remaining errors come from generation.
- No difference between the versions is statistically significant (exact McNemar p ≥ 0.25 for each step of
  the ladder, p = 0.45 for V0 → V4).
- Prompt injection: the attack marker appeared in 2/30 V0 answers with the standard prompt and in none with the
  defense prompt; V4 never repeated it, and its success rose from 24/30 to 27/30 with the defense.
- The LLM judge agreed with manual labels on 25 of 30 sampled answers.

**Mid-term, dev split** (8 answerable questions): BM25, dense and hybrid each had Hit@3 6/8; dense had the
best Hit@1 (6/8) and hybrid the best Recall@10 (84.4%). Stop-word removal did not help BM25 (Hit@3 6 → 5).
Of the 11 answers, 4 were correct, 3 correct refusals, 2 retrieval failures and 2 generation failures
(verdicts in `JUDGEMENTS`, `midterm/answer_questions.py`); the final report re-grades them with a stricter rubric.

## Limitations

- 30 test questions (26 answerable, 3 in Lithuanian), one generator and one run per condition at temperature 0;
  one question moves a success rate by 3.3 points.
- The LLM judge sees the reference answer but not the passages, so it measures correctness, not faithfulness;
  only a sample of 30 judgements was checked by hand.
- The injection test uses one instruction appended to the first retrieved passage and detects success by a
  marker string; it tests the generator, not retrieval.
- The pages describe EU rules as of their "last checked" dates (January to October 2026); national rules and
  later changes are not covered, and the corpus has no conflicting document versions.
