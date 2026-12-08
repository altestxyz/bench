"""The review file (P0-3): a person reads every task prompt and keeps or drops it.

    python -m bench.review build tasks.jsonl review.md
    python -m bench.review apply review.md tasks.jsonl approved.jsonl

In review.md, set each task's `Decision:` line to keep or drop, and edit the prompt inside
its ~~~~ block if needed. `apply` leak-checks edited prompts again and writes only kept
tasks. It fails if any task is still pending or an edited prompt leaks.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
from .miner import prompt_leaks

DECISIONS = {"pending", "keep", "drop"}
FENCE = "~~~~"
_TASK = re.compile(r"^## (?P<id>\S+)")
_DEC = re.compile(r"^Decision:\s*(?P<d>\w+)", re.I)


def read_jsonl(path) -> list[dict]:
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


def write_jsonl(path, rows) -> None:
    Path(path).write_text("".join(json.dumps(r) + "\n" for r in rows))


def render(tasks: list[dict], title: str = "Task review") -> str:
    out = [f"# {title} ({len(tasks)} tasks)", "",
           "For each task, read the prompt the agent will get, then set `Decision:` to "
           "`keep` or `drop`. You may edit the prompt inside its ~~~~ block; edits are "
           "leak-checked again on apply. Drop a task if the prompt gives away the fix, "
           "is too vague to act on, or the reproduction looks wrong.", ""]
    for t in tasks:
        sizes = f"{t.get('size', '?')} · {t.get('code_lines', '?')} code lines in {len(t.get('code_files', []))} file(s)"
        leaks = ", ".join(t.get("leaks") or []) or "clean"
        out += [f"## {t['task_id']}", "",
                f"- Commit: `{t['sha']}` {t.get('date', '')}: {t['subject']}",
                f"- Size: {sizes}",
                f"- Held-back tests: {len(t['heldback'])} (hidden from the agent)",
                f"- Leak check: {leaks}",
                f"- Held-back tests with a captured failure: {len(t.get('symptoms') or {})}"
                f" of {len(t['heldback'])}", "",
                f"Decision: {t.get('decision', 'pending')}", "",
                FENCE + "text", t["prompt"], FENCE, ""]
    return "\n".join(out)


def parse(text: str) -> dict[str, dict]:
    """{task_id: {"decision": str, "prompt": str}} from a review file."""
    res, cur, buf, in_block = {}, None, [], False
    for line in text.splitlines():
        if in_block:
            if line.strip() == FENCE:
                res[cur]["prompt"] = "\n".join(buf); in_block = False
            else:
                buf.append(line)
            continue
        m = _TASK.match(line)
        if m:
            cur = m["id"]; res[cur] = {"decision": "pending", "prompt": None}
        elif cur and (d := _DEC.match(line)):
            res[cur]["decision"] = d["d"].lower()
        elif cur and line.startswith(FENCE):
            in_block, buf = True, []
    return res


def apply(text: str, tasks: list[dict]) -> tuple[list[dict], list[str]]:
    """Return (kept tasks with reviewed prompts, errors)."""
    marks, kept, errs = parse(text), [], []
    for t in tasks:
        m = marks.get(t["task_id"])
        if m is None:
            errs.append(f"{t['task_id']}: missing from review file"); continue
        d = m["decision"]
        if d not in DECISIONS:
            errs.append(f"{t['task_id']}: decision {d!r} not in {sorted(DECISIONS)}"); continue
        if d == "pending":
            errs.append(f"{t['task_id']}: still pending"); continue
        if d == "drop":
            continue
        prompt = (m["prompt"] or "").strip()
        if not prompt:
            errs.append(f"{t['task_id']}: empty prompt"); continue
        leaks = prompt_leaks(prompt, t["code_files"], t["heldback"])
        if leaks:
            errs.append(f"{t['task_id']}: prompt leaks {leaks}"); continue
        kept.append({**t, "prompt": prompt, "leaks": [], "reviewed": True,
                     "prompt_edited": prompt != t["prompt"].strip()})
    return kept, errs


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) == 3 and a[0] == "build":
        tasks = read_jsonl(a[1])
        Path(a[2]).write_text(render(tasks))
        print(f"wrote {a[2]} with {len(tasks)} tasks")
    elif len(a) == 4 and a[0] == "apply":
        kept, errs = apply(Path(a[1]).read_text(), read_jsonl(a[2]))
        if errs:
            raise SystemExit("review not applied:\n" + "\n".join(errs))
        write_jsonl(a[3], kept)
        print(f"wrote {a[3]}: {len(kept)} kept")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
