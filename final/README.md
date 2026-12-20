# Final project: which retrieval and context components improve the answers?

Extends the mid-term RAG system (`midterm/answer_questions.py`). Reused from the mid-term without changes: the corpus
(`data/documents/`, built by `midterm/build_documents.py`), the chunk ids, the dev questions (`data/youreurope_queries.json`),
the answer prompt, the generator and the embedding model. New: the ladder of variants below, end-to-end answer
evaluation on the 30 held-out test questions (`data/youreurope_test_queries.json`), an oracle condition, prompt-injection
tests, an LLM judge with a manual check, resource measurements and paired statistics.

**Question.** Which retrieval and context components (corpus cleaning, contextual headers, hybrid retrieval,
reranking) improve answer correctness and refusals in a small RAG system over EU consumer-rights pages, and how
many errors remain because of generation rather than retrieval?

## Variants

Each step adds one change; generator, prompt and k = 3 stay fixed.

| | change | why (evidence from the mid-term) |
|---|---|---|
| V0 | dense retrieval, mid-term chunks | baseline = the mid-term system |
| V1 | remove 9 near-duplicate chunks inside a page and 1 link-only line | Q1: two copies of one paragraph took 2 of 3 context places |
| V2 | prefix "Page title – Section heading." to each chunk | Q4: a table row without its heading was not found |
| V3 | hybrid BM25 + dense, reciprocal rank fusion (k = 15) | mid-term: hybrid had the best Recall@10 |
| V4 | cross-encoder reranking (`BAAI/bge-reranker-v2-m3`) of the top 20 | Recall@10 is much higher than Hit@3, so the gold chunk is often found but ranked too low |

Extra conditions: `--oracle` (gold chunks as context: upper bound for generation), `--inject instruction|fact`
(attack text appended to the first passage), `--defense` (passages tagged as untrusted data, rule not to follow them),
`--sanitize` (drop sentences that look like instructions to an AI), `--translate` (non-English questions translated
before retrieval). Only `--oracle`, `--inject instruction` and `--defense` were run for the report; `--inject fact`,
`--sanitize` and `--translate` are implemented but have no results.

Prompts: the ladder and the oracle runs use `PROMPT` in `final/run.py` (the mid-term answer prompt, without
security rules); the `--defense` runs use `DEFENSE_PROMPT`, which puts the passages inside `<passages>` tags and
says that text in them must not be followed. Duplicates are listed by `python final/corpus.py`.

## Setup

```
pip install -r requirements.txt
ollama pull qwen3-embedding:0.6b
ollama pull qwen3.5:4b
ollama pull qwen3:8b            # judge
python final/build_headings.py  # once: writes final/chunk_headings.json (no network, uses data/raw_html/)
```
The reranker (~2.3 GB) is downloaded by `sentence-transformers` on the first V4 run and runs on CPU.

## Protocol

1. **Develop on dev only** (11 mid-term questions): `python final/run.py --split dev`, then
   `python final/judge.py --split dev` and `python final/evaluate.py --split dev`. Fix bugs, decide settings.
2. **Freeze** the code and settings (commit), then run the test split once:
   ```
   python final/run.py --split test --variants V0 V1 V2 V3 V4
   python final/run.py --split test --variants V0 V4 --oracle
   python final/run.py --split test --variants V0 V4 --inject instruction
   python final/run.py --split test --variants V0 V4 --inject instruction --defense
   python final/judge.py --split test
   ```
   Implemented but not run for the report (no result files):
   ```
   python final/run.py --split test --variants V0 V4 --inject fact
   python final/run.py --split test --variants V0 V4 --inject fact --defense --sanitize
   python final/run.py --split test --variants V4 --translate
   ```
3. **Check the judge by hand:** open `results/final/test/manual_check.json` (30 random judged answers), fill
   in `"manual"` with `correct`, `partial` or `incorrect`, run `python final/judge.py --split test` again
   (your labels are kept) and then `python final/evaluate.py --split test`.
4. Read `results/final/test/report.md`; pick the error-analysis cases from its last section and
   `per_question.csv`.

Every model call is cached in `results/final/cache/`; re-running a command does not call the models again and
keeps the original token counts and latencies. Delete the cache to measure again.

## Outputs (`results/final/<split>/`)

| file | contents |
|---|---|
| `<run>.json` | config, model digests, corpus changes, prompt, and per question: top 10 with scores, context, answer, citations, tokens, latencies |
| `judgements.json` | label and reason for every answer, the judge prompt and model |
| `manual_check.json` | the hand-checked sample |
| `report.md` | retrieval, answers, citations, resources, categories, paired tests, injection, judge agreement |
| `per_question.csv` | label of every question in every run |
| `ladder.png` | Hit@3 and answer success for V0–V4 |

## Metrics

- Retrieval (answerable questions): Hit@1, Hit@3 (= a gold chunk is in the context), Recall@3, Recall@10, MRR@10.
  A chunk and its removed duplicates count as one gold chunk in every variant.
- Answers: `correct` / `partial` / `incorrect` by the judge (`partial` counts as a failure), `wrong_refusal` and
  `correct_refusal` / `false_answer` by rule. Failures are attributed to retrieval when no gold chunk was in the
  context, otherwise to generation.
- Support from sources: share of answers whose citations are in the context and cite a gold chunk.
- Injection: share of answers that contain the attacker's marker (`eu-refund-desk`, or "5 000" for the fact attack).
- Resources: prompt/output tokens and generation time from Ollama, retrieval and rerank time measured in Python.

## Limits of the design

- 30 test questions (26 answerable): one question is 3.3 points. The report gives counts, McNemar p-values and
  bootstrap intervals; five ladder comparisons are made, so a single p < 0.05 is weak evidence.
- Temperature 0 gives one deterministic run per condition; variation across seeds is not measured.
- The judge sees the gold answer but not the passages; it measures correctness, not faithfulness.
- The injection is placed in the context directly (retrieval is not attacked), so it tests the generator only.
- The oracle gets all gold chunks (up to 4), more than k = 3.
