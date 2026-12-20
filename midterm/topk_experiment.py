"""
Top-k experiment: only TOP_K changes; embeddings, prompt, generator, temperature stay fixed.
Run from the repository root:   python midterm/topk_experiment.py
Outputs: results/midterm/topk_log.json (cache, resumable), results/midterm/topk_summary.md,
         results/midterm/topk_review.md
"""
import json
import re
import time
from pathlib import Path

import numpy as np

import answer_questions as R  # main() is guarded, importing runs nothing

KS = [1, 3, 5, 10]
LOG = R.RESULTS / "topk_log.json"
SUMMARY = R.RESULTS / "topk_summary.md"
REVIEW = R.RESULTS / "topk_review.md"

# Heuristic "key fact present" check for the answerable questions (read the review file to confirm).
def _types(a):
    a = a.lower()
    pats = [r"flight|airline|air ", r"train|rail", r"bus|coach", r"package"]
    return sum(bool(re.search(p, a)) for p in pats)

KEY_FACTS = {
    1: lambda a: bool(re.search(r"25\s?%", a)),
    2: lambda a: bool(re.match(r"\W*no\b", a.lower())),
    3: lambda a: bool(re.match(r"\W*no\b", a.lower())),
    4: lambda a: "250" in a,
    5: lambda a: "per item" in a.lower() and "not per parcel" in a.lower() or "per item, not per parcel" in a.lower(),
    6: lambda a: bool(re.match(r"\W*no\b", a.lower())),
    7: lambda a: bool(re.search(r"3 months|three months", a.lower())),
    8: lambda a: _types(a) >= 2,
}


def lenient_refusal(a):
    return R.REFUSAL.lower() in a.lower()


def run(chunks, questions):
    texts = [c["text"] for c in chunks]
    E = R.embed(texts, "doc")
    by_id = {c["id"]: c for c in chunks}
    models = {"embed": R.EMBED, "gen": R.GEN, "temp": R.TEMPERATURE, "prompt": R.PROMPT}

    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    if log.get("_models") != models:
        log = {"_models": models}
    LOG.parent.mkdir(exist_ok=True)

    for q in questions:
        scores = E @ R.embed([q["question"]], "query")[0]
        order = np.argsort(-scores)
        for k in KS:
            key = f"{q['id']}|{k}"
            if key in log:
                continue
            retrieved = [chunks[i]["id"] for i in order[:k]]
            passages = "\n".join(f"[{cid}] {by_id[cid]['text']}" for cid in retrieved)
            prompt = R.PROMPT.format(passages=passages, question=q["question"])
            t = time.time()
            answer = R.generate(prompt)
            log[key] = {"id": q["id"], "k": k, "retrieved": retrieved, "answer": answer,
                        "prompt_words": len(prompt.split()), "seconds": round(time.time() - t, 2)}
            LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"Q{q['id']} k={k}: {answer[:100]!r}")
    return log


def score(q, row):
    gold = set(q["gold_chunks"])
    retrieved, ans = row["retrieved"], row["answer"]
    cites = R.citations(ans)
    m = {
        "cites": cites,
        "phantom_cites": [c for c in cites if c not in retrieved],  # cited but never shown to the model
        "lenient_refusal": lenient_refusal(ans),
        "strict_refusal": R.is_refusal(ans),
        "words": len(ans.split()),
    }
    if gold:
        m["gold_recall"] = len(gold & set(retrieved)) / len(gold)
        m["any_gold"] = bool(gold & set(retrieved))
        m["key_fact"] = KEY_FACTS[q["id"]](ans)
        m["wrong_refusal"] = m["lenient_refusal"]
        m["cite_precision"] = (len([c for c in cites if c in gold]) / len(cites)) if cites else None
    return m


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    chunks = R.read_documents(R.DOCS)
    questions = R.load_questions()
    log = run(chunks, questions)

    per_k = {}
    for k in KS:
        rows = []
        for q in questions:
            r = log[f"{q['id']}|{k}"]
            rows.append((q, r, score(q, r)))
        ans_rows = [(q, r, m) for q, r, m in rows if q["gold_chunks"]]
        no_rows = [(q, r, m) for q, r, m in rows if not q["gold_chunks"]]
        with_gold = [m for _, _, m in ans_rows if m["any_gold"]]
        per_k[k] = {
            "gold_recall": mean(m["gold_recall"] for _, _, m in ans_rows),
            "any_gold": sum(m["any_gold"] for _, _, m in ans_rows),
            "key_fact": sum(m["key_fact"] for _, _, m in ans_rows),
            "key_fact_given_gold": f"{sum(m['key_fact'] for m in with_gold)}/{len(with_gold)}",
            "wrong_refusals": sum(m["wrong_refusal"] for _, _, m in ans_rows),
            "cite_precision": mean(m["cite_precision"] for _, _, m in ans_rows),
            "refusal_lenient": sum(m["lenient_refusal"] for _, _, m in no_rows),
            "refusal_strict": sum(m["strict_refusal"] for _, _, m in no_rows),
            "no_answer_with_cites": sum(bool(m["cites"]) for _, _, m in no_rows),
            "phantom_cites": sum(len(m["phantom_cites"]) for _, _, m in rows),
            "prompt_words": mean(r["prompt_words"] for _, r, _ in rows),
            "seconds": mean(r["seconds"] for _, r, _ in rows),
            "answer_words": mean(m["words"] for _, _, m in rows),
            "n_ans": len(ans_rows), "n_no": len(no_rows),
        }

    na, nn = per_k[KS[0]]["n_ans"], per_k[KS[0]]["n_no"]
    md = [f"# Top-k experiment ({R.GEN}, temperature {R.TEMPERATURE}, embeddings {R.EMBED})\n",
          f"Only k changes. {na} answerable + {nn} no-answer questions. "
          "Differences of one question = 12.5 / 33 points; treat small changes as noise.\n",
          "| metric | " + " | ".join(f"k={k}" for k in KS) + " |",
          "|---|" + "---|" * len(KS)]
    lines = [
        (f"gold in context, any chunk (/{na})", lambda d: d["any_gold"]),
        ("mean gold recall in context", lambda d: f"{d['gold_recall']:.0%}"),
        (f"key fact in answer (heuristic, /{na})", lambda d: d["key_fact"]),
        ("key fact given gold in context", lambda d: d["key_fact_given_gold"]),
        ("wrong refusals on answerable", lambda d: d["wrong_refusals"]),
        ("citation precision (cited ∈ gold)", lambda d: f"{d['cite_precision']:.0%}"),
        (f"no-answer: refused, lenient (/{nn})", lambda d: d["refusal_lenient"]),
        (f"no-answer: refused, exact (/{nn})", lambda d: d["refusal_strict"]),
        (f"no-answer: answers with citations (/{nn})", lambda d: d["no_answer_with_cites"]),
        ("citations to chunks not in context", lambda d: d["phantom_cites"]),
        ("mean prompt words", lambda d: f"{d['prompt_words']:.0f}"),
        ("mean seconds / answer", lambda d: f"{d['seconds']:.1f}"),
        ("mean answer words", lambda d: f"{d['answer_words']:.0f}"),
    ]
    for name, fn in lines:
        md.append(f"| {name} | " + " | ".join(str(fn(per_k[k])) for k in KS) + " |")
    md.append("\nKey-fact rules are regexes in KEY_FACTS; confirm them by reading topk_review.md.\n")
    SUMMARY.write_text("\n".join(md), encoding="utf-8")

    # Per-question review: same question across all k, so verdict changes are easy to spot.
    rev = ["# Top-k review: fill in a verdict per (question, k): correct / generation_failure / "
           "retrieval_failure / citation_failure / wrong_refusal / false_answer / correct_refusal\n"]
    for q in questions:
        rev.append(f"## Q{q['id']} ({q['kind']}): {q['question']}\n")
        rev.append(f"- gold chunks: {q['gold_chunks'] or 'none'}")
        rev.append(f"- gold answer: {q['gold_answer'] or '-'}\n")
        for k in KS:
            r = log[f"{q['id']}|{k}"]
            m = score(q, r)
            gold = set(q["gold_chunks"])
            shown = [f"**{c}**" if c in gold else c for c in r["retrieved"]]
            rev.append(f"**k={k}** retrieved: {', '.join(shown)}")
            rev.append(f"> {r['answer']}")
            flags = [f"cites {m['cites']}"]
            if m["phantom_cites"]:
                flags.append(f"PHANTOM {m['phantom_cites']}")
            if gold:
                flags.append(f"key_fact={m['key_fact']}")
            rev.append(f"- {'; '.join(flags)}; verdict: ______\n")
    REVIEW.write_text("\n".join(rev), encoding="utf-8")

    print("\n".join(md))
    print(f"\nwrote {SUMMARY} and {REVIEW}")


if __name__ == "__main__":
    main()
