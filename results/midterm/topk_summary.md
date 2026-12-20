# Top-k experiment (qwen3.5:4b, temperature 0, embeddings qwen3-embedding:0.6b)

Only k changes. 8 answerable + 3 no-answer questions. Differences of one question = 12.5 / 33 points; treat small changes as noise.

| metric | k=1 | k=3 | k=5 | k=10 |
|---|---|---|---|---|
| gold in context, any chunk (/8) | 6 | 6 | 6 | 6 |
| mean gold recall in context | 53% | 59% | 66% | 66% |
| key fact in answer (heuristic, /8) | 5 | 6 | 6 | 6 |
| key fact given gold in context | 5/6 | 6/6 | 6/6 | 6/6 |
| wrong refusals on answerable | 2 | 2 | 1 | 1 |
| citation precision (cited ∈ gold) | 100% | 83% | 71% | 62% |
| no-answer: refused, lenient (/3) | 3 | 3 | 3 | 3 |
| no-answer: refused, exact (/3) | 3 | 3 | 3 | 3 |
| no-answer: answers with citations (/3) | 0 | 0 | 0 | 0 |
| citations to chunks not in context | 0 | 0 | 0 | 0 |
| mean prompt words | 127 | 230 | 371 | 670 |
| mean seconds / answer | 1.5 | 1.7 | 2.1 | 3.0 |
| mean answer words | 14 | 19 | 21 | 26 |

Key-fact rules are regexes in KEY_FACTS; confirm them by reading topk_review.md.
