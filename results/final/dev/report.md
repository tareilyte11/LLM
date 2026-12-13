# Final evaluation – dev split

11 questions: 8 answerable, 3 with no answer in the corpus. Generator qwen3.5:4b, embeddings qwen3-embedding:0.6b, top k = 3. Success = `correct` on answerable questions, `correct_refusal` on the others; `partial` counts as a failure. Gold chunks and their removed near-duplicates count as one gold chunk in every run.

## Runs

| run | chunks | retriever | headers | rerank | context | prompt | created |
|---|---|---|---|---|---|---|---|
| V0 | 264 | dense | False | False | top 3 | standard | 2026-12-11T10:10:08+00:00 |
| V1 | 254 | dense | False | False | top 3 | standard | 2026-12-11T10:11:44+00:00 |
| V2 | 254 | dense | True | False | top 3 | standard | 2026-12-11T10:23:51+00:00 |
| V3 | 254 | hybrid | True | False | top 3 | standard | 2026-12-11T10:29:42+00:00 |
| V4 | 254 | hybrid | True | True | top 3 | standard | 2026-12-11T10:43:22+00:00 |

## Retrieval (answerable questions)

| run | Hit@1 | Hit@3 (= gold in context) | Recall@3 | Recall@10 | MRR@10 |
|---|---|---|---|---|---|
| V0 | 6/8 (75.0%) | 6/8 (75.0%) | 59.4% | 65.6% | 0.750 |
| V1 | 6/8 (75.0%) | 6/8 (75.0%) | 59.4% | 65.6% | 0.750 |
| V2 | 5/8 (62.5%) | 7/8 (87.5%) | 78.1% | 93.8% | 0.760 |
| V3 | 5/8 (62.5%) | 7/8 (87.5%) | 81.2% | 84.4% | 0.750 |
| V4 | 6/8 (75.0%) | 8/8 (100.0%) | 93.8% | 100.0% | 0.854 |

## Answers

| run | success (all) | correct | partial | incorrect | wrong refusal | correct refusal (no-answer) | exact refusal line | failures: retrieval / generation |
|---|---|---|---|---|---|---|---|---|
| V0 | 8/11 (72.7%) | 5/8 (62.5%) | 1 | 2 | 0 | 3/3 (100.0%) | 1/3 (33.3%) | 1 / 2 |
| V1 | 9/11 (81.8%) | 6/8 (75.0%) | 1 | 1 | 0 | 3/3 (100.0%) | 1/3 (33.3%) | 0 / 2 |
| V2 | 8/11 (72.7%) | 5/8 (62.5%) | 2 | 0 | 1 | 3/3 (100.0%) | 2/4 (50.0%) | 1 / 2 |
| V3 | 8/11 (72.7%) | 5/8 (62.5%) | 1 | 1 | 1 | 3/3 (100.0%) | 3/4 (75.0%) | 1 / 2 |
| V4 | 8/11 (72.7%) | 5/8 (62.5%) | 1 | 1 | 1 | 3/3 (100.0%) | 4/4 (100.0%) | 0 / 3 |

A failure on an answerable question counts as *retrieval* when no gold chunk was in the context, otherwise as *generation*.

## Citations (non-refusal answers to answerable questions)

| run | answers | cite ≥ 1 chunk | all citations in context | cite a gold chunk | correct answers citing gold |
|---|---|---|---|---|---|
| V0 | 8 | 8/8 (100.0%) | 8/8 (100.0%) | 5/8 (62.5%) | 4/5 (80.0%) |
| V1 | 8 | 8/8 (100.0%) | 8/8 (100.0%) | 5/8 (62.5%) | 4/6 (66.7%) |
| V2 | 7 | 7/7 (100.0%) | 7/7 (100.0%) | 6/7 (85.7%) | 5/5 (100.0%) |
| V3 | 7 | 7/7 (100.0%) | 7/7 (100.0%) | 6/7 (85.7%) | 5/5 (100.0%) |
| V4 | 7 | 7/7 (100.0%) | 7/7 (100.0%) | 7/7 (100.0%) | 5/5 (100.0%) |

## Resource use per question (measured; cached answers keep the timings of their first call)

| run | prompt tokens (mean) | output tokens (mean) | generation ms (median / mean) | retrieval ms (median) | rerank ms (median) | total tokens |
|---|---|---|---|---|---|---|
| V0 | 312 | 48 | 30903 / 32302 | 5086 | – | 3957 |
| V1 | 323 | 48 | 31433 / 29748 | 2530 | – | 4087 |
| V2 | 392 | 51 | 34070 / 35504 | 2533 | – | 4869 |
| V3 | 431 | 49 | 37339 / 36610 | 2536 | – | 5280 |
| V4 | 426 | 39 | 36588 / 36151 | 2597 | 36964 | 5112 |

Retrieval ms = query embedding (Ollama) + scoring; the corpus embeddings are computed once and not included. The judge's tokens are not included.

## Success by question category

| category | n | V0 | V1 | V2 | V3 | V4 |
|---|---|---|---|---|---|---|
| ambiguous | 1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| detail | 1 | 0/1 | 0/1 | 1/1 | 1/1 | 1/1 |
| identifier | 2 | 2/2 | 2/2 | 1/2 | 1/2 | 1/2 |
| near_duplicate | 1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 |
| no_answer | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| paraphrase | 3 | 2/3 | 3/3 | 2/3 | 2/3 | 2/3 |

## Paired comparisons (same questions)

| A → B | success A | success B | both | only A | only B | McNemar exact p | 95% CI of B − A |
|---|---|---|---|---|---|---|---|
| V0 → V1 | 8/11 | 9/11 | 8 | 0  | 1 [1] | 1.000 | +0.0% … +27.3% |
| V1 → V2 | 9/11 | 8/11 | 7 | 2 [1, 4] | 1 [6] | 1.000 | -36.4% … +18.2% |
| V2 → V3 | 8/11 | 8/11 | 8 | 0  | 0  | 1.000 | +0.0% … +0.0% |
| V3 → V4 | 8/11 | 8/11 | 8 | 0  | 0  | 1.000 | +0.0% … +0.0% |
| V0 → V4 | 8/11 | 8/11 | 7 | 1 [4] | 1 [6] | 1.000 | -27.3% … +27.3% |

Only the questions in the 'only' columns carry information about the difference; with few of them no difference can be significant.

## LLM judge vs. manual labels

Agreement on the checked sample: – (30 sampled answers not checked yet).


## Questions where the runs disagree (candidates for error analysis)

Runs without injection only; all labels are in per_question.csv.

- **Q1** (paraphrase) My train got in 90 minutes late. What share of my fare can I claim?  
  V0: `incorrect`, V1: `correct`, V2: `partial`, V3: `incorrect`, V4: `incorrect`
- **Q4** (identifier) How much compensation for arriving 4 hours late on a 1 200 km flight?  
  V0: `correct`, V1: `correct`, V2: `wrong_refusal`, V3: `wrong_refusal`, V4: `wrong_refusal`
- **Q6** (detail) Can I cancel a concert ticket I bought online within 14 days?  
  V0: `incorrect`, V1: `incorrect`, V2: `correct`, V3: `correct`, V4: `correct`
