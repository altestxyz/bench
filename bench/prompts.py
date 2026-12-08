"""Issue-style task prompts (P0-3).

A prompt reads like a bug report or feature request: a title from the commit subject,
plus a reproduction and the error, taken from the held-back tests failing at the parent
commit. It never names fix files, test names or diff lines (checked with P0-2's
prompt_leaks), so the agent has to find the fix itself.
"""
from __future__ import annotations
import ast, re, textwrap
from pathlib import Path
from .miner import prompt_leaks

_PREFIX = re.compile(r"^(?P<kind>\w+)(?:\((?P<scope>[^)]*)\))?!?:\s*", re.I)
_TAIL = re.compile(r"\s*(\[[A-Z]+\]\s*)*(\(#\d+\))?\s*$")
_HEADER = re.compile(r"^_+ (?P<name>[^\s\[(]+)(?: (?P<case>.+?))? _+$")
_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_FRAME = re.compile(r"^(?P<path>\S+\.py):(?P<line>\d+): in \S+")
MAX_REPRO_LINES, MAX_ERROR_CHARS, MAX_TESTS = 30, 500, 3


def parse_subject(subject: str) -> dict:
    """'fix(doris): generate X (#9504)' -> kind, area, title. Tags like [CODEX] are dropped."""
    s = _TAIL.sub("", subject.strip())
    s = re.sub(r"\s*\[[A-Z]+\]", "", s)
    m = _PREFIX.match(s)
    kind = (m["kind"].lower() if m else "")
    area = (m["scope"] or "").strip() if m else ""
    title = s[m.end():] if m else s
    title = title[:1].upper() + title[1:]
    return {"kind": "feature request" if kind == "feat" else "bug report", "area": area, "title": title}


def _statement(workdir: str | Path, path: str, line: int) -> str | None:
    """Full source of the innermost statement at path:line (multi-line calls included)."""
    try:
        src = (Path(workdir) / path).read_text()
        tree = ast.parse(src)
    except (OSError, SyntaxError, ValueError):
        return None
    best = None
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt) and not isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.With, ast.For, ast.If, ast.Try)):
            if node.lineno <= line <= (node.end_lineno or node.lineno):
                if best is None or node.lineno >= best.lineno:
                    best = node
    return textwrap.dedent(ast.get_source_segment(src, best, padded=True)) if best else None


def failure_symptoms(pytest_out: str, test_ids: list[str],
                     workdir: str | Path | None = None) -> dict[str, list[dict]]:
    """From `pytest --tb=short` output, {test_id: [{"case", "repro", "error"}, ...]}.

    One entry per failure block (a test with failing subtests has several). repro is the
    statement in the test that failed (read whole from the file when workdir is given),
    case is the subtest label if any, and error is the exception message without
    unittest's +/- diff lines."""
    blocks, cur = [], None
    for line in _ANSI.sub("", pytest_out).splitlines():
        if line.startswith("="):
            cur = None
            continue
        m = _HEADER.match(line)
        if m:
            cur = {"name": m["name"], "case": (m["case"] or "").strip(), "lines": []}
            blocks.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    out = {}
    for tid in test_ids:
        key, own_file = ".".join(tid.split("::")[1:]), tid.split("::")[0]
        for b in (b for b in blocks if b["name"] == key):
            lines, repro = b["lines"], None
            for i, l in enumerate(lines):
                f = _FRAME.match(l)
                if f and f["path"] == own_file:  # helper frames say nothing about the case
                    if workdir is not None:
                        repro = _statement(workdir, f["path"], int(f["line"]))
                    if repro is None and i + 1 < len(lines):
                        repro = lines[i + 1].strip()
                    break
            err = []
            for l in lines:
                if not l.startswith("E"):
                    continue
                body = l[1:].strip()
                if err and (not body or body[:2] in {"- ", "+ ", "? "} or body in {"-", "+", "?"}):
                    break
                if body:
                    err.append(body)
            error = "\n".join(err).strip()
            if len(error) > MAX_ERROR_CHARS:
                error = error[:MAX_ERROR_CHARS] + " ..."
            if repro and repro.count("\n") >= MAX_REPRO_LINES:
                repro = "\n".join(repro.splitlines()[:MAX_REPRO_LINES]) + "\n# ... (cut)"
            if repro or error:
                out.setdefault(tid, []).append({"case": b["case"], "repro": repro or "", "error": error})
    return out


def scrub(text: str, fix_paths: list[str], test_ids: list[str]) -> str:
    """Remove fix paths, test file paths and test names that would leak into the prompt."""
    for p in sorted(fix_paths, key=len, reverse=True):
        text = text.replace(p, "<file>")
    for t in test_ids:
        parts = t.split("::")
        text = text.replace(parts[0], "<file>")
        for name in parts[1:]:
            text = re.sub(rf"\b{re.escape(name)}\b", "<test>", text)
    return text


def issue_prompt(subject: str, symptoms: dict[str, list[dict]], fix_paths: list[str],
                 test_ids: list[str]) -> str:
    """Compose the issue-style prompt. With no symptoms it falls back to the title alone."""
    s = parse_subject(subject)
    parts = [f"# {s['title']}", "",
             f"Type: {s['kind']}" + (f". Area: {s['area']}" if s["area"] else "") + ".", ""]
    examples, seen = [], set()
    for v in (v for vs in symptoms.values() for v in vs):
        sig = (v.get("repro"), v.get("case"), v.get("error"))
        if (v.get("repro") or v.get("error")) and sig not in seen:
            seen.add(sig); examples.append(v)
    examples = examples[:MAX_TESTS]
    if examples:
        parts.append("This check fails on the current code:" if len(examples) == 1
                     else "These checks fail on the current code:")
        for v in examples:
            if v.get("case"):
                parts += ["", f"Case: `{v['case']}`"]
            if v.get("repro"):
                parts += ["", "```python", v["repro"], "```"]
            if v.get("error"):
                parts += ["", "Result:", "", "```", v["error"], "```"]
        parts.append("")
    parts.append("Change the library so this works, without breaking existing behaviour. "
                 "Do not edit the tests.")
    return scrub("\n".join(parts), fix_paths, test_ids)


def build(task: dict, pytest_out: str = "", workdir: str | Path | None = None) -> dict:
    """Add prompt, symptoms and leaks to a miner row (keys: subject, code_files, heldback)."""
    sym = failure_symptoms(pytest_out, task["heldback"], workdir) if pytest_out else {}
    prompt = issue_prompt(task["subject"], sym, task["code_files"], task["heldback"])
    return {**task, "symptoms": sym, "prompt": prompt,
            "leaks": prompt_leaks(prompt, task["code_files"], task["heldback"])}
