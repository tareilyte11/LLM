"""Writes final/chunk_headings.json: for every chunk id, "Page title – Section heading".

Re-runs the mid-term chunker (build_documents.py) on the cached pages in raw_html/ twice, without
and with HEADING_PATH, so the chunks are exactly the ones in my_documents/ and only the label is new.
Writes nothing else and needs no network (raw_html/ is in the repository).

    python final/build_headings.py
"""
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
os.chdir(REPO)                       # build_documents reads raw_html/ relative to the working dir

import build_documents as bd         # noqa: E402

from corpus import HEADINGS_FILE, read_chunks  # noqa: E402


def main():
    existing = {c["id"]: c["text"] for c in read_chunks()}
    labels = {}
    for name, (title, path) in bd.PAGES.items():
        html = bd.fetch(name, path)
        _, blocks, _ = bd.extract_blocks(html)
        bd.HEADING_PATH = False
        plain = bd.to_chunks(title, blocks)
        bd.HEADING_PATH = True
        headed = bd.to_chunks(title, blocks)
        bd.HEADING_PATH = False
        assert len(plain) == len(headed), name
        for i, (p, h) in enumerate(zip(plain, headed), start=1):
            cid = f"{name}.txt#{i}"
            if existing.get(cid) != p:
                raise SystemExit(f"{cid} differs from my_documents/: rebuild my_documents first")
            assert h.endswith(p)
            labels[cid] = h[: len(h) - len(p)].strip().rstrip(".").strip()
    missing = set(existing) - set(labels)
    if missing:
        raise SystemExit(f"no heading for {sorted(missing)[:5]} ...")
    HEADINGS_FILE.write_text(json.dumps(labels, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {HEADINGS_FILE.relative_to(REPO)} ({len(labels)} chunks), e.g.")
    for cid in ("air.txt#35", "rail.txt#26", "delivery.txt#7"):
        print(f"  {cid}: {labels[cid]}")


if __name__ == "__main__":
    main()
