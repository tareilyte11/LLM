# Prompts

Generator: qwen3.5:4b, temperature 0, thinking off, at most 200 tokens. Retrieval: qwen3-embedding:0.6b, top 3, no prefixes.

## Final prompt

```
Answer the question using only the passages below. Cite the passage ids you used in square brackets, like [bus.txt#4].
If the passages do not answer the question, reply exactly: Not in the documents.
Answer in one or two sentences.

Passages:
{passages}

Question: {question}
Answer:
```

Four testable rules: only the passages; citations in the fixed `[file.txt#n]` form, with an example id in exactly the format of the ids in the context; an exact refusal line (checked by equality); a length limit.

## Discarded variant

```
Answer the question using only the passages below. Cite the passage ids you used in square brackets, like [bus.txt#4].
If you are not sure, say so.
Answer in one or two sentences.

Passages:
{passages}

Question: {question}
Answer:
```

Tested on the 3 no-answer questions with the same retrieved passages. Exact refusals: final prompt 1/3, discarded variant 0/3.

| question | final prompt | discarded variant |
|---|---|---|
| Q9: What are my rights if my ferry is cancelled? | The provided documents do not contain information about the rights of passengers when their ferry is cancelled. Not in the documents. | The provided passages do not contain information about ferry cancellations, only rights regarding flights and trains. [air.txt#4], [air.txt#8], [rail.txt#5] |
| Q10: Do I get compensation if my taxi to the airport is late? | The provided passages do not mention compensation for delays caused by a taxi to the airport; they only address delays at security checks, missed boarding times due to passenger behavior, or delays on the first flight. Not in the documents. | The provided passages do not contain information regarding compensation for a late taxi to the airport, as they only address delays caused by airlines or security checks. [air.txt#27], [air.txt#19], [air.txt#17] |
| Q11: How much alcohol can I bring back tax-free from another EU country? | Not in the documents. | The provided passages do not contain information about how much alcohol can be brought back tax-free from another EU country. [healthcare.txt#1], [delivery.txt#8], and [roaming.txt#14] discuss medical treatment rights, customs duty, and mobile data allowances, respectively, but none address alcohol limits. |

**Reason for discarding:** neither prompt gave a false answer, but the variant never used the refusal line (0/3) and in all three cases cited every retrieved passage, e.g. [air.txt#27], [air.txt#19], [air.txt#17] on Q10, although none of them answers the question; a reader or a citation check would take these refusals for grounded answers. The final prompt never cited anything on these questions and always ended with the refusal line, but only on Q11 was it the whole answer (1/3 exact); on Q9 and Q10 qwen3.5:4b added an explanation first, so the equality check in is_refusal misses them.
