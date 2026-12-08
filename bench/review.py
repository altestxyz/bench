"""The review file (P0-3): a person reads every task prompt and keeps or drops it.

    python -m bench.review build tasks.jsonl review.md [recommendations.json]
    python -m bench.review apply review.md tasks.jsonl approved.jsonl

recommendations.json (optional) maps task_id to {"recommendation": keep|drop, "reason": str,
"prompt": str (optional rewrite)}; build pre-fills each Decision and prompt from it.
In review.md a person confirms or changes each `Decision:` line, may edit prompts, and
writes their name on `Reviewed by:`. `apply` leak-checks prompts again and writes only kept
tasks. It fails if Reviewed by is blank, any task is pending, or a prompt leaks.
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
from .miner import prompt_leaks

DECISIONS = {"pending", "keep", "drop"}
FENCE = "~~~~"
_TASK = re.compile(r"^## (?P<id>\S+)")
_DEC = re.compile(r"^Decision:\s*(?P<d>\w+)", re.I)
_BY = re.compile(r"^Reviewed by:[ \t]*(?P<who>.*)$", re.I)
HELP = """\
**What this is.** Each section below is one test task for a coding agent, made from a real
fix in the repo's history. The agent sees only the text in the grey box (the "prompt"), then has to fix the
library so the hidden tests pass. A bad prompt makes a bad test, so each one needs a check.

{did}
**What you do.**
1. {step1}
2. Optional: edit any prompt inside its box.
3. Put your name after `Reviewed by:` below. Until you do, the tasks can't be used.
4. Run `python -m bench.review apply review.md tasks.jsonl approved.jsonl` in this folder
   (or ask Claude to). It re-checks every prompt for leaks and writes the approved list.

**Drop a task if** the prompt gives away where or how to fix it, it's too vague to act on,
or the example looks wrong.
"""


def read_jsonl(path) -> list[dict]:
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


def write_jsonl(path, rows) -> None:
    Path(path).write_text("".join(json.dumps(r) + "\n" for r in rows))


def render(tasks: list[dict], title: str = "Task review", recs: dict | None = None) -> str:
    recs = recs or {}
    counts = {}
    for t in tasks:
        r = recs.get(t["task_id"], {})
        k = r.get("recommendation", "pending") + (" (prompt rewritten)" if r.get("prompt") else "")
        counts[k] = counts.get(k, 0) + 1
    summary = ", ".join(f"{n} {k}" for k, n in sorted(counts.items()))
    if recs:
        did = ("**What Claude did.** It read every prompt and filled in a recommendation: "
               "`Decision: keep` or `Decision: drop`,\nwith the reason just above it. Where a prompt "
               "was unclear or gave the answer away, it rewrote it\nand says so in the reason.\n")
        step1 = "Skim the reasons. Change any `Decision:` you disagree with to `keep` or `drop`."
    else:
        did, step1 = "", "Set every `Decision:` to `keep` or `drop`."
    out = [f"# {title} ({len(tasks)} tasks)", "", HELP.format(did=did, step1=step1)]
    if recs:
        out += [f"**Recommendations:** {summary}.", ""]
    out += ["Reviewed by: ", "", "---", ""]
    for t in tasks:
        r = recs.get(t["task_id"], {})
        sizes = f"{t.get('size', '?')} · {t.get('code_lines', '?')} code lines in {len(t.get('code_files', []))} file(s)"
        leaks = ", ".join(t.get("leaks") or []) or "clean"
        out += [f"## {t['task_id']}", "",
                f"- Commit: `{t['sha']}` {t.get('date', '')}: {t['subject']}",
                f"- Size: {sizes}",
                f"- Held-back tests: {len(t['heldback'])} (hidden from the agent)",
                f"- Leak check: {leaks}", ""]
        if r.get("reason"):
            out += [f"Claude recommends **{r['recommendation']}**: {r['reason']}", ""]
        out += [f"Decision: {r.get('recommendation') or t.get('decision', 'pending')}", "",
                FENCE + "text", r.get("prompt") or t["prompt"], FENCE, ""]
    return "\n".join(out)


def parse(text: str) -> dict[str, dict]:
    """{task_id: {"decision": str, "prompt": str}} from a review file, plus "__reviewed_by__"."""
    res, cur, buf, in_block = {}, None, [], False
    for line in text.splitlines():
        if cur is None and (b := _BY.match(line)):
            res["__reviewed_by__"] = b["who"].strip()
            continue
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
    reviewer = marks.pop("__reviewed_by__", "")
    if not reviewer:
        errs.append("Reviewed by: is blank; a person must confirm the decisions")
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
        kept.append({**t, "prompt": prompt, "leaks": [], "reviewed_by": reviewer,
                     "prompt_edited": prompt != t["prompt"].strip()})
    return kept, errs


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) in (3, 4) and a[0] == "build":
        tasks = read_jsonl(a[1])
        recs = json.loads(Path(a[3]).read_text()) if len(a) == 4 else None
        repo = tasks[0].get("repo", "") if tasks else ""
        Path(a[2]).write_text(render(tasks, f"Task review: {repo}", recs))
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
