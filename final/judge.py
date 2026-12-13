"""Labels every answer of every run in results/final/<split>/.

Rule-based (no model):
  question with no gold chunk  -> correct_refusal (refusal line, nothing cited) or false_answer
  question with gold, refused  -> wrong_refusal
LLM judge (JUDGE_MODEL, temperature 0, JSON output) for every other answer:
  correct / partial / incorrect, compared with the hand-written gold answer.

The judge only sees the question, the gold answer and the system answer (not the passages), so it
measures correctness, not faithfulness; support by the sources is measured separately from citations.

Manual check: a random sample of LLM-judged answers (30 by default) is written to manual_check.json. Fill in
"manual" (correct / partial / incorrect) for each entry; evaluate.py reports the agreement and
uses your label wherever you gave one.

    python final/judge.py --split test
"""
import argparse
import json
import random

import common as C

JUDGE_PROMPT = """You grade answers of a question-answering system about EU consumer and passenger rights.
Compare the SYSTEM ANSWER with the REFERENCE ANSWER written by a human expert.

Labels:
- correct: gives the key facts of the reference (numbers, yes/no, conditions that change the answer) and nothing that contradicts it.
- partial: the main point is right, but an essential number or condition is missing, or there is a minor error.
- incorrect: wrong, contradicts the reference, says the information is not available, or does not answer the question.

The answer may be in another language than the reference; that is fine. Ignore citation brackets such as [air.txt#4].
Extra correct details are fine. For questions whose reference says "it depends", the answer must name the cases or ask which case applies.

QUESTION: {question}
REFERENCE ANSWER: {gold}
SYSTEM ANSWER: {answer}

Reply with JSON only: {{"label": "correct" | "partial" | "incorrect", "reason": "<one short sentence>"}}"""

LABELS = {"correct", "partial", "incorrect"}
JUDGE_OPTIONS = {"temperature": 0, "num_predict": 150}


def rule_label(row):
    if not row["gold"]:
        ok = row["refusal"] and not row["citations"]
        return ("correct_refusal" if ok else "false_answer"), "rule: no answer in the corpus"
    if row["refusal"]:
        return "wrong_refusal", "rule: refused although the corpus answers it"
    return None, None


def llm_label(row):
    prompt = JUDGE_PROMPT.format(question=row["query"], gold=row["gold_answer"], answer=row["answer"])
    out = C.generate(prompt, model=C.JUDGE_MODEL, options=JUDGE_OPTIONS, fmt="json")
    try:
        parsed = json.loads(out["answer"])
        label = str(parsed.get("label", "")).strip().lower()
        reason = str(parsed.get("reason", ""))
    except json.JSONDecodeError:
        label, reason = "unparsed", out["answer"][:200]
    if label not in LABELS:
        label = "unparsed"
    return label, reason


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=list(C.SPLITS), default="dev")
    p.add_argument("--sample", type=int, default=30, help="number of LLM-judged answers to check by hand")
    a = p.parse_args()
    folder = C.RESULTS / a.split
    runs = sorted(f for f in folder.glob("*.json") if f.stem not in ("judgements", "manual_check"))
    if not runs:
        raise SystemExit(f"no runs in {folder}: run final/run.py first")

    judgements, llm_judged = {}, []
    for f in runs:
        run = C.read_json(f)
        judgements[run["run"]] = {}
        for row in run["rows"]:
            label, reason = rule_label(row)
            source = "rule"
            if label is None:
                label, reason = llm_label(row)
                source = "llm"
                llm_judged.append((run["run"], row))
            judgements[run["run"]][str(row["id"])] = {"label": label, "reason": reason, "source": source}
        counts = {}
        for j in judgements[run["run"]].values():
            counts[j["label"]] = counts.get(j["label"], 0) + 1
        print(f"{run['run']:<40} {counts}")
    C.write_json(folder / "judgements.json",
                 {"judge_model": C.JUDGE_MODEL, "judge_options": JUDGE_OPTIONS, "prompt": JUDGE_PROMPT,
                  "runs": judgements})

    # manual check sample: same (run, question) pairs every time (seed 0); filled-in labels are kept
    manual_path = folder / "manual_check.json"
    old = {}
    if manual_path.exists():
        old = {(e["run"], e["id"]): e.get("manual") for e in C.read_json(manual_path)["entries"]}
    rng = random.Random(0)
    n = min(len(llm_judged), a.sample)
    sample = sorted(rng.sample(llm_judged, n), key=lambda p: (p[0], p[1]["id"]))
    entries = [{"run": r, "id": row["id"], "query": row["query"], "gold_answer": row["gold_answer"],
                "answer": row["answer"], "judge": judgements[r][str(row["id"])]["label"],
                "judge_reason": judgements[r][str(row["id"])]["reason"],
                "manual": old.get((r, row["id"]))} for r, row in sample]
    C.write_json(manual_path, {"instructions": "Set 'manual' to correct, partial or incorrect for each entry, "
                                               "using the same rubric as the judge prompt in judgements.json.",
                               "entries": entries})
    todo = sum(e["manual"] is None for e in entries)
    print(f"\nwrote {folder.relative_to(C.REPO)}/judgements.json and manual_check.json "
          f"({len(entries)} answers to check by hand, {todo} not filled in yet)")


if __name__ == "__main__":
    main()
