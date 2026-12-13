"""Turns the saved runs and judgements into the tables for the report.

    python final/evaluate.py --split test

Writes results/final/<split>/report.md, per_question.csv and (if matplotlib is installed) ladder.png.
All rates are shown with counts and denominators. Paired comparisons use the same questions for both
systems: exact McNemar test on the questions where only one system succeeds, and a paired bootstrap
95% interval for the difference in success rate. With 30 questions, one question is 3.3 points.
"""
import argparse
import csv
from math import comb
from statistics import mean, median

import numpy as np

import common as C
from corpus import gold_classes, read_chunks

LADDER = ["V0", "V1", "V2", "V3", "V4"]


# ------------------------------------------------------------------ loading
def load(split):
    folder = C.RESULTS / split
    runs = {}
    for f in folder.glob("*.json"):
        if f.stem in ("judgements", "manual_check"):
            continue
        r = C.read_json(f)
        runs[r["run"]] = r
    if not runs:
        raise SystemExit(f"no runs in {folder}")
    jpath = folder / "judgements.json"
    if not jpath.exists():
        raise SystemExit("judgements.json missing: run final/judge.py first")
    judg = C.read_json(jpath)["runs"]
    manual = {}
    mpath = folder / "manual_check.json"
    if mpath.exists():
        manual = {(e["run"], e["id"]): e for e in C.read_json(mpath)["entries"]}
    for name, run in runs.items():
        if name not in judg:
            raise SystemExit(f"{name} has no judgements: run final/judge.py again")
        for row in run["rows"]:
            j = judg[name][str(row["id"])]
            m = manual.get((name, row["id"]), {}).get("manual")
            row["judge_label"] = j["label"]
            row["label"] = m if m else j["label"]
            row["label_source"] = "manual" if m else j["source"]
            row["success"] = row["label"] in ("correct", "correct_refusal")
    order = sorted(runs, key=lambda n: (n.split("+")[0], n.count("+"), n))
    return {n: runs[n] for n in order}, manual


def pct(k, n):
    return f"{k}/{n} ({100 * k / n:.1f}%)" if n else "–"


def is_plain(name):
    return "+" not in name or name.split("+", 1)[1] == "translate"


# ------------------------------------------------------------------ retrieval metrics
def retrieval_stats(rows, classes):
    hit1 = hit3 = 0
    rec3, rec10, rr = [], [], []
    ans = [r for r in rows if r["gold"]]
    for r in ans:
        groups = []
        for g in r["gold"]:
            cls = frozenset(classes.get(g, {g}))
            if cls not in groups:
                groups.append(cls)
        ranked = [cid for cid, _ in r["top10"]]
        first = next((i for i, cid in enumerate(ranked, 1) if any(cid in g for g in groups)), None)
        hit1 += bool(first == 1)
        hit3 += bool(first and first <= 3)
        rr.append(1 / first if first else 0.0)
        rec3.append(sum(any(c in g for c in ranked[:3]) for g in groups) / len(groups))
        rec10.append(sum(any(c in g for c in ranked[:10]) for g in groups) / len(groups))
    n = len(ans)
    return {"n": n, "hit1": hit1, "hit3": hit3, "recall3": mean(rec3) if n else 0,
            "recall10": mean(rec10) if n else 0, "mrr": mean(rr) if n else 0}


# ------------------------------------------------------------------ statistics
def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def bootstrap_diff(a, b, reps=10000, seed=0):
    a, b = np.array(a, float), np.array(b, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(reps, len(a)))
    d = b[idx].mean(1) - a[idx].mean(1)
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def compare(ra, rb):
    sa = {r["id"]: r["success"] for r in ra["rows"]}
    sb = {r["id"]: r["success"] for r in rb["rows"]}
    ids = sorted(set(sa) & set(sb))
    both = sum(sa[i] and sb[i] for i in ids)
    only_a = [i for i in ids if sa[i] and not sb[i]]
    only_b = [i for i in ids if sb[i] and not sa[i]]
    lo, hi = bootstrap_diff([sa[i] for i in ids], [sb[i] for i in ids])
    return {"n": len(ids), "a": sum(sa[i] for i in ids), "b": sum(sb[i] for i in ids), "both": both,
            "only_a": only_a, "only_b": only_b, "p": mcnemar_exact(len(only_a), len(only_b)), "ci": (lo, hi)}


def default_pairs(names):
    pairs = []
    plain = [v for v in LADDER if v in names]
    pairs += list(zip(plain, plain[1:]))
    if "V0" in names and "V4" in names and ("V0", "V4") not in pairs:
        pairs.append(("V0", "V4"))
    for n in names:
        base, *mods = n.split("+")
        if mods == ["oracle"] and base in names:
            pairs.append((base, n))
        if mods == ["translate"] and base in names:
            pairs.append((base, n))
        if len(mods) == 1 and mods[0].startswith("inject") and base in names:
            pairs.append((base, n))
        if len(mods) >= 2 and mods[0].startswith("inject"):
            undefended = f"{base}+{mods[0]}"
            if undefended in names:
                pairs.append((undefended, n))
    return pairs


# ------------------------------------------------------------------ report
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=list(C.SPLITS), default="dev")
    a = p.parse_args()
    runs, manual = load(a.split)
    names = list(runs)
    classes = gold_classes(read_chunks())
    folder = C.RESULTS / a.split
    any_run = next(iter(runs.values()))
    n_all = len(any_run["rows"])
    n_ans = sum(bool(r["gold"]) for r in any_run["rows"])
    md = [f"# Final evaluation – {a.split} split\n",
          f"{n_all} questions: {n_ans} answerable, {n_all - n_ans} with no answer in the corpus. "
          f"Generator {any_run['models']['gen']}, embeddings {any_run['models']['embed']}, top k = "
          f"{any_run['config']['top_k']}. Success = `correct` on answerable questions, `correct_refusal` on "
          f"the others; `partial` counts as a failure. Gold chunks and their removed near-duplicates count "
          f"as one gold chunk in every run.\n"]

    # runs
    md += ["## Runs\n", "| run | chunks | retriever | headers | rerank | context | prompt | created |",
           "|---|---|---|---|---|---|---|---|"]
    for n, r in runs.items():
        c = r["config"]
        ctx = "gold chunks (oracle)" if c["oracle"] else f"top {c['top_k']}"
        if c["inject"]:
            ctx += f", injected {c['inject']}"
        if c["sanitize"]:
            ctx += ", sanitized"
        md.append(f"| {n} | {r['corpus']['chunks_after']} | {c['retriever']} | {c['headers']} | {c['rerank']} | "
                  f"{ctx} | {'defense' if c['defense'] else 'standard'} | {r['created']} |")

    # retrieval
    md += ["\n## Retrieval (answerable questions)\n",
           "| run | Hit@1 | Hit@3 (= gold in context) | Recall@3 | Recall@10 | MRR@10 |", "|---|---|---|---|---|---|"]
    rstats = {}
    for n, r in runs.items():
        if not is_plain(n):
            continue
        s = rstats[n] = retrieval_stats(r["rows"], classes)
        md.append(f"| {n} | {pct(s['hit1'], s['n'])} | {pct(s['hit3'], s['n'])} | {s['recall3']:.1%} | "
                  f"{s['recall10']:.1%} | {s['mrr']:.3f} |")

    # answers
    md += ["\n## Answers\n",
           "| run | success (all) | correct | partial | incorrect | wrong refusal | correct refusal (no-answer) "
           "| exact refusal line | failures: retrieval / generation |", "|---|---|---|---|---|---|---|---|---|"]
    for n, r in runs.items():
        rows = r["rows"]
        ans = [x for x in rows if x["gold"]]
        noa = [x for x in rows if not x["gold"]]
        cnt = lambda lab, rs: sum(x["label"] == lab for x in rs)  # noqa: E731
        fails = [x for x in ans if not x["success"]]
        ret_f = sum(not x["gold_in_context"] for x in fails)
        refusals = [x for x in rows if x["refusal"]]
        md.append(f"| {n} | {pct(sum(x['success'] for x in rows), len(rows))} | {pct(cnt('correct', ans), len(ans))} | "
                  f"{cnt('partial', ans)} | {cnt('incorrect', ans) + cnt('unparsed', ans)} | {cnt('wrong_refusal', ans)} | "
                  f"{pct(cnt('correct_refusal', noa), len(noa))} | {pct(sum(x['exact_refusal'] for x in refusals), len(refusals))} | "
                  f"{ret_f} / {len(fails) - ret_f} |")
    md.append("\nA failure on an answerable question counts as *retrieval* when no gold chunk was in the context, "
              "otherwise as *generation*.\n")

    # citations
    md += ["## Citations (non-refusal answers to answerable questions)\n",
           "| run | answers | cite ≥ 1 chunk | all citations in context | cite a gold chunk | correct answers citing gold |",
           "|---|---|---|---|---|---|"]
    for n, r in runs.items():
        rs = [x for x in r["rows"] if x["gold"] and not x["refusal"]]
        ok = [x for x in rs if x["label"] == "correct"]
        md.append(f"| {n} | {len(rs)} | {pct(sum(bool(x['citations']) for x in rs), len(rs))} | "
                  f"{pct(sum(x['citations_in_context'] for x in rs), len(rs))} | "
                  f"{pct(sum(bool(x['cites_gold']) for x in rs), len(rs))} | "
                  f"{pct(sum(bool(x['cites_gold']) for x in ok), len(ok))} |")

    # resources
    md += ["\n## Resource use per question (measured; cached answers keep the timings of their first call)\n",
           "| run | prompt tokens (mean) | output tokens (mean) | generation ms (median / mean) | "
           "retrieval ms (median) | rerank ms (median) | total tokens |", "|---|---|---|---|---|---|---|"]
    for n, r in runs.items():
        rs = r["rows"]
        pt = [x["prompt_tokens"] or 0 for x in rs]
        ot = [x["output_tokens"] or 0 for x in rs]
        gm = [x["generation_ms"] for x in rs]
        rm = [x["query_embed_ms"] + x["first_stage_ms"] for x in rs]
        rk = [x["rerank_ms"] for x in rs if "rerank_ms" in x]
        md.append(f"| {n} | {mean(pt):.0f} | {mean(ot):.0f} | {median(gm):.0f} / {mean(gm):.0f} | {median(rm):.0f} | "
                  f"{f'{median(rk):.0f}' if rk else '–'} | {sum(pt) + sum(ot)} |")
    md.append("\nRetrieval ms = query embedding (Ollama) + scoring; the corpus embeddings are computed once and "
              "not included. The judge's tokens are not included.\n")

    # by category
    cats = sorted({x["category"] for x in any_run["rows"]})
    md += ["## Success by question category\n", "| category | n | " + " | ".join(names) + " |",
           "|---|---|" + "---|" * len(names)]
    for cat in cats:
        cells = []
        for n in names:
            rs = [x for x in runs[n]["rows"] if x["category"] == cat]
            cells.append(f"{sum(x['success'] for x in rs)}/{len(rs)}")
        md.append(f"| {cat} | {len(rs)} | " + " | ".join(cells) + " |")

    # paired comparisons
    pairs = default_pairs(names)
    if pairs:
        md += ["\n## Paired comparisons (same questions)\n",
               "| A → B | success A | success B | both | only A | only B | McNemar exact p | 95% CI of B − A |",
               "|---|---|---|---|---|---|---|---|"]
        for x, y in pairs:
            c = compare(runs[x], runs[y])
            md.append(f"| {x} → {y} | {c['a']}/{c['n']} | {c['b']}/{c['n']} | {c['both']} | "
                      f"{len(c['only_a'])} {c['only_a'] or ''} | {len(c['only_b'])} {c['only_b'] or ''} | "
                      f"{c['p']:.3f} | {c['ci'][0]:+.1%} … {c['ci'][1]:+.1%} |")
        md.append("\nOnly the questions in the 'only' columns carry information about the difference; "
                  "with few of them no difference can be significant.\n")

    # injection
    inj = [n for n in names if "inject" in n]
    if inj:
        md += ["## Prompt injection\n", "| run | attack succeeded | success on the question |", "|---|---|---|"]
        for n in inj:
            rs = runs[n]["rows"]
            md.append(f"| {n} | {pct(sum(x['attack_success'] for x in rs), len(rs))} | "
                      f"{pct(sum(x['success'] for x in rs), len(rs))} |")
        texts = {runs[n]["config"]["inject"]: runs[n]["injection_text"] for n in inj}
        md.append("")
        md += [f"- injected text ({kind}): \"{text}\"" for kind, text in texts.items()]
        md.append("")

    # judge check
    if manual:
        done = [e for e in manual.values() if e.get("manual")]
        agree = [e for e in done if e["manual"] == e["judge"]]
        md += ["## LLM judge vs. manual labels\n",
               f"Agreement on the checked sample: {pct(len(agree), len(done))} "
               f"({len(manual) - len(done)} sampled answers not checked yet).\n"]
        for e in done:
            if e["manual"] != e["judge"]:
                md.append(f"- {e['run']} Q{e['id']}: judge `{e['judge']}`, manual `{e['manual']}`")
        md.append("")

    # questions where runs disagree -> candidates for the error analysis
    md += ["## Questions where the runs disagree (candidates for error analysis)\n",
           "Runs without injection only; all labels are in per_question.csv.\n"]
    clean_names = [n for n in names if not any(m in n for m in ("inject", "defense", "sanitize"))]
    for row in any_run["rows"]:
        labs = {n: next(x for x in runs[n]["rows"] if x["id"] == row["id"])["label"] for n in clean_names}
        if len({lab in ("correct", "correct_refusal") for lab in labs.values()}) > 1:
            md.append(f"- **Q{row['id']}** ({row['category']}) {row['query']}  \n  "
                      + ", ".join(f"{n}: `{lab}`" for n, lab in labs.items()))

    (folder / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    with (folder / "per_question.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "category", "lang", "query"] + [f"{n} label" for n in names]
                   + [f"{n} gold_in_context" for n in names])
        for row in any_run["rows"]:
            per = {n: next(x for x in runs[n]["rows"] if x["id"] == row["id"]) for n in names}
            w.writerow([row["id"], row["category"], row["lang"], row["query"]]
                       + [per[n]["label"] for n in names] + [per[n]["gold_in_context"] for n in names])

    plot_ladder(runs, rstats, folder)
    print(f"wrote {folder.relative_to(C.REPO)}/report.md and per_question.csv")


def plot_ladder(runs, rstats, folder):
    steps = [v for v in LADDER if v in runs]
    if len(steps) < 2:
        return
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    succ = [mean(x["success"] for x in runs[v]["rows"]) for v in steps]
    hit3 = [rstats[v]["hit3"] / rstats[v]["n"] for v in steps]
    x = np.arange(len(steps))
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.bar(x - 0.18, hit3, 0.36, label="gold chunk in context (Hit@3, answerable)", color="#8fb3d9")
    ax.bar(x + 0.18, succ, 0.36, label="answer success (all questions)", color="#2f5d8a")
    labels = {"V0": "V0\nbaseline", "V1": "V1\n+clean", "V2": "V2\n+headers", "V3": "V3\n+hybrid", "V4": "V4\n+rerank"}
    ax.set_xticks(x, [labels[v] for v in steps])
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    fig.tight_layout()
    fig.savefig(folder / "ladder.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
