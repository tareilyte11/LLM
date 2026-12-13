"""Corpus loading and the two corpus-level changes of the ladder.

V1  cleaning: drop near-duplicate chunks inside the same document and link-only lines.
V2  contextual headers: prefix every chunk with "Page title – Section heading."
    (headings come from final/chunk_headings.json, written by final/build_headings.py).

Chunk ids stay the mid-term ids (file.txt#n) in every variant, so gold labels never change.
A removed duplicate is mapped to the chunk that was kept (ALIAS); evaluation treats a chunk
and its duplicates as the same gold chunk in *every* variant, so V0 is not penalised for
retrieving the "other" copy and V1 is not rewarded for it.
"""
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from common import DOCS, read_json

HEADINGS_FILE = Path(__file__).resolve().parent / "chunk_headings.json"

# Two chunks of the same page count as duplicates when they are nearly identical and every
# word that differs is one of these (e.g. "by the airline" / "from the airline", "1 500" / "1 500 km").
MINOR_WORDS = {"by", "from", "would", "km", "etc", "i", "e", "1", "the", "a", "an", "of"}
MAX_DIFF_WORDS = 3
MIN_RATIO = 0.9

# Link text left over from the web page ("Find out more about the EUR 3 customs duty.")
LINK_ONLY = re.compile(r"^(find out more|read more|more information)\b", re.I)


def read_chunks():
    chunks = []
    for f in sorted(DOCS.glob("*.txt")):
        paras = [p.strip() for p in re.split(r"\n\s*\n", f.read_text(encoding="utf-8")) if p.strip()]
        chunks += [{"id": f"{f.name}#{i}", "document": f.name, "text": p}
                   for i, p in enumerate(paras, start=1)]
    return chunks


def _tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def is_duplicate(a, b):
    x, y = _tokens(a), _tokens(b)
    if min(len(x), len(y)) / max(len(x), len(y)) < MIN_RATIO:
        return False
    if SequenceMatcher(None, x, y, autojunk=False).ratio() < MIN_RATIO:
        return False
    diff = (Counter(x) - Counter(y)) + (Counter(y) - Counter(x))
    return sum(diff.values()) <= MAX_DIFF_WORDS and set(diff) <= MINOR_WORDS


def find_aliases(chunks):
    """{removed duplicate id: kept id}. Only within one document: the same sentence on the
    rail and bus pages is still evidence about two different modes of transport."""
    alias = {}
    for i, a in enumerate(chunks):
        if a["id"] in alias:
            continue
        for b in chunks[i + 1:]:
            if b["document"] == a["document"] and b["id"] not in alias and is_duplicate(a["text"], b["text"]):
                alias[b["id"]] = a["id"]
    return alias


def link_only_ids(chunks):
    return {c["id"] for c in chunks if len(c["text"].split()) < 12 and LINK_ONLY.match(c["text"])}


def gold_classes(chunks):
    """id -> set of ids that hold the same text (the chunk and its duplicates)."""
    alias = find_aliases(chunks)
    groups = {}
    for c in chunks:
        root = alias.get(c["id"], c["id"])
        groups.setdefault(root, set()).add(c["id"])
    return {cid: groups[alias.get(cid, cid)] for cid in (c["id"] for c in chunks)}


def expand_gold(gold, classes):
    out = set()
    for g in gold:
        out |= classes.get(g, {g})
    return out


def build_corpus(clean=False, headers=False):
    """Returns (chunks, info). Each chunk has 'id', 'document', 'text' (what is indexed and shown
    to the generator) and 'raw' (the original paragraph)."""
    chunks = read_chunks()
    info = {"chunks_before": len(chunks), "removed_duplicates": {}, "removed_links": []}
    labels = {c["id"]: [] for c in chunks}
    if headers:
        if not HEADINGS_FILE.exists():
            raise SystemExit(f"{HEADINGS_FILE.name} is missing: run  python final/build_headings.py")
        heads = read_json(HEADINGS_FILE)
        for c in chunks:
            labels[c["id"]].append(heads[c["id"]])
    if clean:
        alias = find_aliases(chunks)
        links = link_only_ids(chunks)
        for dup, kept in alias.items():
            if labels[dup] and labels[dup][0] not in labels[kept]:
                labels[kept].append(labels[dup][0])      # keep the section names of the removed copies
        chunks = [c for c in chunks if c["id"] not in alias and c["id"] not in links]
        info["removed_duplicates"], info["removed_links"] = alias, sorted(links)
    out = []
    for c in chunks:
        text = c["text"]
        if headers and labels[c["id"]]:
            text = "; ".join(labels[c["id"]]) + ". " + text
        out.append({"id": c["id"], "document": c["document"], "text": text, "raw": c["text"]})
    info["chunks_after"] = len(out)
    return out, info


if __name__ == "__main__":
    chunks = read_chunks()
    for dup, kept in find_aliases(chunks).items():
        print(f"duplicate  {dup:16} -> kept {kept}")
    for cid in sorted(link_only_ids(chunks)):
        print(f"link only  {cid}")
    print(f"{len(chunks)} chunks")
