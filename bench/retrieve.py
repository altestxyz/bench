"""Code retrieval for the open-model harness.

The old L1 harness showed the first 24,000 characters of one file. In sqlglot the fix is often
far below that (parser.py is about 440,000 characters), so the model could not see the code it
had to change. This module splits the library into chunks of whole lines and ranks them by BM25
against the issue text, so the model sees the parts of the code that look relevant.

Pure Python and deterministic: the same repo and issue always give the same context.
"""
from __future__ import annotations
import math, re
from collections import Counter
from pathlib import Path

CHUNK_LINES = 60
_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def tokens(text: str) -> list[str]:
    out = []
    for w in _TOKEN.findall(text):
        out.append(w.lower())
        parts = [p for p in re.split(r"_+", _CAMEL.sub("_", w)) if p]
        if len(parts) > 1:
            out += [p.lower() for p in parts]
    return out


_CACHE: dict = {}


def chunks(workdir: str | Path, root: str = "sqlglot") -> list[dict]:
    """Every .py file under root, cut into CHUNK_LINES-line pieces (path, start, end are 1-based).
    Each chunk carries its token counts; files are cached by content so repeated calls are cheap."""
    out = []
    for p in sorted(Path(workdir, root).rglob("*.py")):
        raw = p.read_text(errors="replace")
        rel = str(p.relative_to(workdir))
        key = (rel, hash(raw))
        if key not in _CACHE:
            lines, cs = raw.splitlines(True), []
            for s in range(0, len(lines), CHUNK_LINES):
                body = "".join(lines[s:s + CHUNK_LINES])
                cs.append({"path": rel, "start": s + 1, "end": min(s + CHUNK_LINES, len(lines)),
                           "text": body, "tf": Counter(tokens(body))})
            _CACHE[key] = cs
        out += _CACHE[key]
    return out


def rank(cs: list[dict], query: str, k1: float = 1.2, b: float = 0.75) -> list[int]:
    docs = [c["tf"] for c in cs]
    n = len(docs)
    avg = sum(sum(d.values()) for d in docs) / max(n, 1)
    df = Counter(t for d in docs for t in d)
    q = set(tokens(query))
    scores = []
    for i, d in enumerate(docs):
        L = sum(d.values())
        s = 0.0
        for t in q:
            if t in d:
                idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * d[t] * (k1 + 1) / (d[t] + k1 * (1 - b + b * L / avg))
        scores.append(s)
    return sorted(range(n), key=lambda i: (-scores[i], i))


def render(selected: list[dict]) -> str:
    """Group chunks by file, in file order, with line numbers in the header."""
    by = {}
    for c in selected:
        by.setdefault(c["path"], []).append(c)
    parts = []
    for path in sorted(by):
        for c in sorted(by[path], key=lambda c: c["start"]):
            parts.append(f"--- {path} (lines {c['start']}-{c['end']}) ---\n{c['text']}")
    return "\n".join(parts)


def context(workdir: str | Path, query: str, budget: int = 16000,
            must: list[tuple[str, int]] | None = None) -> str:
    """Top BM25 chunks up to `budget` characters.

    `must` lists (path, line) locations whose chunks always go in, even past the budget. Only the training-set builder
    uses it, so training examples always show the code the human diff changes. Evaluation never
    passes it."""
    cs = chunks(workdir)
    order = rank(cs, query)
    picked, used = [], 0
    if must:
        # The chunks the fix changes always go in, even past the budget; retrieved chunks fill the rest.
        want = list(dict.fromkeys(i for i, c in enumerate(cs) for p, ln in must
                                  if c["path"] == p and c["start"] <= ln <= c["end"]))
        picked = [cs[i] for i in want]
        used = sum(len(c["text"]) + 60 for c in picked)
        taken = set(want)
        order = [i for i in order if i not in taken]
    for i in order:
        size = len(cs[i]["text"]) + 60
        if used + size > budget:
            if picked:
                continue
        picked.append(cs[i]); used += size
        if used >= budget:
            break
    return render(picked)
