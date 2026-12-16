"""Build the LoRA training set from a repo's own history, with a leakage report.

    python scripts/build_lora_data.py REPO_CHECKOUT TASKS.jsonl OUT_DIR [--since 2025-12-01] [--until 2026-12-01]

Each example is one human commit merged before --until (the test window starts there) that changes
library code and tests. The user turn is built like an evaluation prompt: an issue-style text
(title from the commit subject, plus the test lines the commit added) and the same retrieved code
context the evaluation harness shows. The training builder also forces in the chunks the human diff
changes, so the model learns to write diffs against code it can see. The assistant turn is the
human code diff in a ```diff block (test changes are never in the target).

Also writes fix_pool.jsonl (the kept commits as title + diff, for the L3 rung's retrieved past
fixes) and fix_locs.json (where each task's human fix lands, for the told-the-place arm).

Exclusions, all counted in OUT_DIR/leakage.md:
  - any commit dated on or after --until, and the task commits themselves
  - reverts, backports and cherry-picks
  - commits tagged or co-authored by an AI tool
  - code diffs over --max-lines changed lines or more than 3 code files
  - near-duplicates of a task: same normalised subject; an added code line (20+ characters)
    identical to one the task adds; or Jaccard >= 0.5 between the sets of changed-line tokens
    of the code diffs, or of the test diffs (only when both sets have 8+ tokens)
"""
from __future__ import annotations
import argparse, json, re, subprocess, sys, textwrap
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bench.prompts import parse_subject
from bench.retrieve import context, tokens
from bench.runner import PATCH_PROMPT

AI = re.compile(r"co-authored-by:[^\n]*(claude|codex|copilot|cursor|devin|gpt|gemini)|\[(codex|claude|copilot|gemini|grok|glm|workbuddy|cursor|devin|ai|bot)\b[^\]]*\]|generated with", re.I)
TAIL_TAG = re.compile(r"\[[A-Z][A-Za-z0-9 _:.\-]*\]\s*(\(#\d+\))?\s*$")  # sqlglot marks AI PRs like "... [CLAUDE] (#123)"
SKIP = re.compile(r"\b(revert|backport|cherry[- ]?pick)", re.I)


def git(src, *args) -> str:
    return subprocess.run(["git", "-C", str(src), *args], capture_output=True, text=True).stdout


def changed(diff: str) -> set[str]:
    out = set()
    for line in diff.splitlines():
        if line[:1] in "+-" and not line.startswith(("+++", "---")):
            out |= set(tokens(line[1:]))
    return out


def jaccard(a: set, b: set, min_size: int = 8) -> float:
    """Token-set overlap. Sets under min_size tokens are too small to compare this way;
    the exact-line check in added_lines() covers them."""
    if len(a) < min_size or len(b) < min_size:
        return 0.0
    return len(a & b) / len(a | b)


def added_lines(diff: str, min_chars: int = 20) -> set[str]:
    return {l[1:].strip() for l in diff.splitlines()
            if l.startswith("+") and not l.startswith("+++") and len(l[1:].strip()) >= min_chars}


def norm_subject(s: str) -> str:
    return re.sub(r"\W+", " ", parse_subject(s)["title"].lower()).strip()


def issue(subject: str, test_diff: str, max_chars: int = 3000) -> str:
    s = parse_subject(subject)
    added = [l[1:] for l in test_diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    checks = textwrap.dedent("\n".join(added)).strip()[:max_chars]
    parts = [f"# {s['title']}", "", f"Type: {s['kind']}" + (f". Area: {s['area']}" if s["area"] else "") + ".", ""]
    if checks:
        parts += ["All of these checks must pass after your change. Helper methods such as "
                  "validate_identity compare the generated SQL with the expected text. "
                  "Where an existing test disagrees with these checks, these checks win.", "",
                  "```python", checks, "```", ""]
    parts.append("Change the library so this works, without breaking existing behaviour. Do not edit the tests.")
    return "\n".join(parts)


def hunk_starts(diff: str) -> list[tuple[str, int]]:
    out, path = [], None
    for line in diff.splitlines():
        if line.startswith("--- "):
            path = line[6:] if line.startswith("--- a/") else None
        m = re.match(r"^@@ -(\d+)(?:,(\d+))?", line)
        if m and path:
            a, n = int(m.group(1)), int(m.group(2) or 1)
            out += [(path, max(a, 1)), (path, max(a + n - 1, 1))]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("tasks"); ap.add_argument("out")
    ap.add_argument("--since", default="2025-12-01"); ap.add_argument("--until", default="2026-12-01")
    ap.add_argument("--max-lines", type=int, default=200); ap.add_argument("--budget", type=int, default=16000)
    ap.add_argument("--worktree", default="/tmp/lora-wt"); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    src, out = Path(a.src), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    tasks = [json.loads(l) for l in open(a.tasks)]
    task_shas = {t["sha"][:10] for t in tasks}
    tsub = {norm_subject(t["subject"]) for t in tasks}
    tcode = {t["task_id"]: changed(git(src, "show", "--format=", t["sha"], "--", *t["code_files"])) for t in tasks}
    ttest = {t["task_id"]: changed(git(src, "show", "--format=", t["sha"], "--", *t["test_files"])) for t in tasks}
    tlines = {t["task_id"]: added_lines(git(src, "show", "--format=", t["sha"], "--", *t["code_files"])) for t in tasks}
    first_task = min(t["date"] for t in tasks)
    assert a.until <= first_task, f"--until {a.until} must not be after the first task date {first_task}"

    log = git(src, "log", "--no-merges", "--reverse", f"--since={a.since}", f"--until={a.until}T00:00:00",
              "--format=%H%x1f%cI%x1f%s%x1f%B%x1e", "--", "sqlglot", "tests")
    rows = [r.strip("\n").split("\x1f") for r in log.split("\x1e") if r.strip()]
    if not Path(a.worktree).exists():
        git(src, "worktree", "add", "--detach", a.worktree, "HEAD")
    counts, dups, kept, pool = {}, [], [], []
    def drop(reason):
        counts[reason] = counts.get(reason, 0) + 1
    for sha, date, subject, body in rows:
        if a.limit and len(kept) >= a.limit:
            break
        if date[:10] >= a.until or sha[:10] in task_shas:
            drop("on or after the test window / a task commit"); continue
        if SKIP.search(subject) or SKIP.search(body.split("\n")[0]):
            drop("revert, backport or cherry-pick"); continue
        if AI.search(subject + "\n" + body) or TAIL_TAG.search(subject):
            drop("AI-tagged or AI co-authored"); continue
        files = git(src, "show", "--format=", "--name-status", sha).split("\n")
        code = [l.split("\t")[-1] for l in files if l and l.split("\t")[-1].startswith("sqlglot/") and l.endswith(".py")]
        test = [l.split("\t")[-1] for l in files if l and l.split("\t")[-1].startswith("tests/")]
        if not code or not test:
            drop("does not change both library code and tests"); continue
        if any(l.startswith(("D", "R")) for l in files if l):
            drop("deletes or renames files"); continue
        cdiff = git(src, "show", "--format=", sha, "--", *code)
        tdiff = git(src, "show", "--format=", sha, "--", *test)
        n = sum(1 for l in cdiff.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---")))
        if n > a.max_lines or len(code) > 3 or n == 0:
            drop(f"code diff over {a.max_lines} lines or more than 3 files"); continue
        if norm_subject(subject) in tsub:
            drop("same subject as a task"); dups.append((sha[:10], subject, "subject", 1.0)); continue
        cset, tset = changed(cdiff), changed(tdiff)
        hit = max(((tid, max(jaccard(cset, tcode[tid]), jaccard(tset, ttest[tid]))) for tid in tcode), key=lambda x: x[1])
        same = next((tid for tid, ls in tlines.items() if ls & added_lines(cdiff)), None)
        if same:
            drop("adds a code line identical to one a task adds"); dups.append((sha[:10], subject, same, "same line")); continue
        if hit[1] >= 0.5:
            drop("near-duplicate of a task diff"); dups.append((sha[:10], subject, hit[0], round(hit[1], 2))); continue
        subprocess.run(["git", "-C", a.worktree, "checkout", "-q", "-f", "--detach", f"{sha}^"], check=True)
        text = issue(subject, tdiff)
        ctx = context(a.worktree, text, a.budget, must=hunk_starts(cdiff))
        fmap = git(a.worktree, "ls-files", "sqlglot")
        prompt = PATCH_PROMPT.format(issue=text, file_map=fmap.strip(), context=ctx)
        pool.append({"sha": sha[:10], "date": date[:10], "subject": subject,
                     "title": parse_subject(subject)["title"], "checks": text, "diff": cdiff.strip()})
        kept.append({"messages": [{"role": "user", "content": prompt},
                                  {"role": "assistant", "content": f"```diff\n{cdiff.strip()}\n```"}],
                     "sha": sha[:10], "date": date[:10], "subject": subject,
                     "max_task_similarity": round(hit[1], 3), "nearest_task": hit[0],
                     "code_lines": n, "prompt_chars": len(prompt)})
        print(f"[{len(kept)}] {sha[:10]} {date[:10]} {subject[:60]}", flush=True)
    with open(out / "train.jsonl", "w") as f:
        for k in kept:
            f.write(json.dumps(k) + "\n")
    with open(out / "fix_pool.jsonl", "w") as f:  # for the L3 rung; same commits as training
        for p in pool:
            f.write(json.dumps(p) + "\n")
    # Where each task's human fix lands, for the told-the-place arm (evaluation only).
    locs = {t["task_id"]: hunk_starts(git(src, "show", "--format=", t["sha"], "--", *t["code_files"])) for t in tasks}
    (out / "fix_locs.json").write_text(json.dumps(locs, indent=1))
    sims = sorted(k["max_task_similarity"] for k in kept)
    lines = [f"# LoRA training set: leakage report", "",
             f"Source: {src} commits from {a.since} to before {a.until}; tasks start {first_task}.",
             f"Candidates touching sqlglot/ or tests/: {len(rows)}. Kept: {len(kept)}.", "",
             "| Dropped because | Commits |", "| --- | --- |"] + \
            [f"| {k} | {v} |" for k, v in sorted(counts.items(), key=lambda x: -x[1])] + \
            ["", f"Latest kept commit date: {max((k['date'] for k in kept), default='-')}.",
             f"Highest similarity of a kept example to any task diff: {sims[-1] if sims else '-'} "
             f"(median {sims[len(sims)//2] if sims else '-'}; drop threshold 0.5).", "",
             "## Dropped as near-duplicates of a task", "", "| Commit | Subject | Nearest task | Similarity |", "| --- | --- | --- | --- |"] + \
            [f"| {s} | {subj[:80]} | {tid} | {j} |" for s, subj, tid, j in dups]
    (out / "leakage.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {len(kept)} examples to {out}/train.jsonl")


if __name__ == "__main__":
    main()
