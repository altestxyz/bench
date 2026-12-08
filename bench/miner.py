"""Task miner (P0-1) and validity checks (P0-2) for a Python repo's first-parent history."""
from __future__ import annotations
import re

def size_of(code_lines: int) -> str:
    return "S" if code_lines <= 10 else "M" if code_lines <= 50 else "L"

def candidate(files_numstat: list[tuple[int, int, str]]) -> dict | None:
    """files_numstat: (added, deleted, path). A candidate changes code under the package and tests."""
    tests = [p for a, d, p in files_numstat if p.startswith("tests/") and p.endswith(".py")]
    code = [(a + d, p) for a, d, p in files_numstat if p.endswith(".py") and not p.startswith("tests/")]
    if not tests or not code:
        return None
    n = sum(x for x, _ in code)
    return {"test_files": tests, "code_files": [p for _, p in code], "code_lines": n, "size": size_of(n)}

_LEAK = re.compile(r"(^|\s)(tests?/|[\w/]+\.py\b|def |::|^[+-]{1}\s)", re.M)

def prompt_leaks(prompt: str, fix_paths: list[str], test_names: list[str]) -> list[str]:
    """P0-2: the prompt must not reveal fix file paths, test names or diff lines."""
    hits = [p for p in fix_paths if p in prompt]
    hits += [t.split("::")[-1] for t in test_names if t.split("::")[-1] in prompt]
    hits += [l for l in prompt.splitlines() if l.startswith(("+ ", "- ", "@@"))]
    return hits

def valid(before_runs: list[dict], after_runs: list[dict]) -> list[str]:
    """Held-back tests = fail before and pass after on EVERY repeat (flake check)."""
    if not before_runs or not after_runs: return []
    ids = set.intersection(*(set(r) for r in after_runs))
    return sorted(t for t in ids
                  if all(r.get(t) == "PASSED" for r in after_runs)
                  and all(r.get(t) not in (None, "PASSED") for r in before_runs))
