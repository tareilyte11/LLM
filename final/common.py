"""Shared settings and helpers for the final-project experiments.

Every model call goes through this file. Calls are cached in results/final/cache/, so a run can be
repeated (e.g. after fixing the evaluation code) without calling the models again, and the token
counts and latencies of the original call are kept.
"""
import hashlib
import json
import re
import time
from pathlib import Path

import numpy as np
import requests

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"
DOCS = DATA / "documents"
SPLITS = {"dev": DATA / "youreurope_queries.json", "test": DATA / "youreurope_test_queries.json"}
RESULTS = REPO / "results" / "final"
CACHE = RESULTS / "cache"

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "qwen3-embedding:0.6b"
GEN_MODEL = "qwen3.5:4b"
JUDGE_MODEL = "qwen3:8b"          # a different, larger model than the generator
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"

TOP_K = 3                 # passages given to the generator (same as the mid-term)
RRF_K = 15                # chosen on the dev questions in the mid-term
RERANK_CANDIDATES = 20    # the reranker re-orders this many first-stage candidates
GEN_OPTIONS = {"temperature": 0, "num_predict": 200}

REFUSAL = "Not in the documents."


# ------------------------------------------------------------------ questions
def load_questions(split):
    data = json.loads(SPLITS[split].read_text(encoding="utf-8"))["queries"]
    return [{"id": q["id"], "query": q["query"], "lang": q["lang"], "category": q["category"],
             "gold": list(q["gold_chunks"]), "gold_answer": q.get("gold_answer", "")}
            for q in data]


# ------------------------------------------------------------------ answer parsing
CITE_RE = re.compile(r"[a-z]+\.txt#\d+")


def citations(answer):
    """Every chunk id in the answer, whatever brackets or separators the model used."""
    return sorted(set(CITE_RE.findall(answer)))


def is_refusal(answer):
    """Relaxed: the refusal line appears anywhere (the model sometimes explains first)."""
    return REFUSAL.lower().rstrip(".") in answer.lower()


def is_exact_refusal(answer):
    return answer.strip().rstrip(".").lower() == REFUSAL.lower().rstrip(".")


# ------------------------------------------------------------------ cache
def _key(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class GenCache:
    """Append-only JSONL cache of generation calls."""

    def __init__(self, name="generations.jsonl"):
        CACHE.mkdir(parents=True, exist_ok=True)
        self.path = CACHE / name
        self.data = {}
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    rec = json.loads(line)
                    self.data[rec["key"]] = rec

    def get(self, key):
        return self.data.get(key)

    def put(self, rec):
        self.data[rec["key"]] = rec
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


class EmbedCache:
    """Vectors keyed by sha1(model + text), with the time the embedding took."""

    def __init__(self, model):
        CACHE.mkdir(parents=True, exist_ok=True)
        self.path = CACHE / f"embeddings_{re.sub(r'[^a-zA-Z0-9]+', '_', model)}.npz"
        self.vecs, self.ms = {}, {}
        if self.path.exists():
            z = np.load(self.path)
            for k, v, ms in zip(z["keys"], z["vecs"], z["ms"]):
                self.vecs[str(k)], self.ms[str(k)] = v, float(ms)

    def save(self):
        keys = list(self.vecs)
        np.savez(self.path, keys=np.array(keys), vecs=np.stack([self.vecs[k] for k in keys]),
                 ms=np.array([self.ms[k] for k in keys]))


# ------------------------------------------------------------------ Ollama
_gen_cache = None
_embed_caches = {}


def _post(path, payload):
    r = requests.post(f"{OLLAMA}{path}", json=payload, timeout=900)
    r.raise_for_status()
    return r.json()


def embed(texts, model=EMBED_MODEL):
    """Normalised embeddings; returns (matrix, list of milliseconds per text)."""
    cache = _embed_caches.setdefault(model, EmbedCache(model))
    keys = [_key([model, t]) for t in texts]
    todo = [(k, t) for k, t in zip(keys, texts) if k not in cache.vecs]
    for start in range(0, len(todo), 32):
        batch = todo[start:start + 32]
        t0 = time.perf_counter()
        out = _post("/api/embed", {"model": model, "input": [t for _, t in batch], "truncate": False})
        ms = (time.perf_counter() - t0) * 1000 / len(batch)
        for (k, _), v in zip(batch, out["embeddings"]):
            v = np.asarray(v, dtype=np.float32)
            cache.vecs[k], cache.ms[k] = v / np.linalg.norm(v), ms
    if todo:
        cache.save()
    return np.stack([cache.vecs[k] for k in keys]), [cache.ms[k] for k in keys]


def generate(prompt, model=GEN_MODEL, options=None, fmt=None):
    """One Ollama /api/generate call (thinking off), cached. Returns a dict with the answer,
    token counts and durations in milliseconds, and whether it came from the cache."""
    global _gen_cache
    if _gen_cache is None:
        _gen_cache = GenCache()
    options = dict(GEN_OPTIONS if options is None else options)
    key = _key([model, prompt, options, fmt])
    rec = _gen_cache.get(key)
    if rec is not None:
        return dict(rec, cached=True)
    payload = {"model": model, "prompt": prompt, "stream": False, "think": False, "options": options}
    if fmt:
        payload["format"] = fmt
    t0 = time.perf_counter()
    out = _post("/api/generate", payload)
    wall = (time.perf_counter() - t0) * 1000
    text = re.sub(r"<think>.*?</think>", "", out.get("response", ""), flags=re.S).strip()
    rec = {"key": key, "model": model, "answer": text,
           "prompt_tokens": out.get("prompt_eval_count"), "output_tokens": out.get("eval_count"),
           "total_ms": round(out["total_duration"] / 1e6, 1) if out.get("total_duration") else round(wall, 1),
           "load_ms": round(out.get("load_duration", 0) / 1e6, 1), "wall_ms": round(wall, 1)}
    _gen_cache.put(rec)
    return dict(rec, cached=False)


def model_digests():
    """Exact versions of the local Ollama models, for the report."""
    try:
        tags = requests.get(f"{OLLAMA}/api/tags", timeout=30).json().get("models", [])
        return {m["name"]: m.get("digest", "")[:12] for m in tags}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)}


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
