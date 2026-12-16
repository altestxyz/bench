"""Turn the miner's usable rows into tasks with issue-style prompts (P0-3).

    python -m bench.build_tasks MINER_RESULT.json REPO_CHECKOUT OUT_DIR [--repo NAME] [--work DIR]

For each usable row: check out the parent commit, add the commit's test changes, install it,
run the held-back tests once to capture how they fail, and build the prompt from that.
Writes OUT_DIR/tasks.jsonl and OUT_DIR/review.md. Installs each task into the current
Python environment, so run it in a throwaway venv or container.
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from .grader import run_tests_full
from .prompts import build
from .review import render, write_jsonl


def run(args: list[str], cwd=None, env=None) -> subprocess.CompletedProcess:
    """Argument list, no shell: shas and file names come from the mined data."""
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env)


def prepare(src: str, sha: str, test_files: list[str], d: str) -> str | None:
    """Parent commit + the commit's test changes, installed editable. Returns an error or None."""
    os.makedirs(d, exist_ok=True)
    a = subprocess.run(["git", "-C", src, "archive", f"{sha}^"], capture_output=True)
    if a.returncode:
        return f"git archive {sha}^: {a.stderr.decode(errors='ignore').strip()[:200]}"
    x = subprocess.run(["tar", "-x", "-C", d], input=a.stdout, capture_output=True)
    if x.returncode:
        return f"tar: {x.stderr.decode(errors='ignore').strip()[:200]}"
    t = run(["git", "-C", src, "show", sha, "--", *test_files])
    if t.returncode:
        return f"git show {sha}: {t.stderr.strip()[:200]}"
    Path(d, "t.patch").write_text(t.stdout)
    for c in (["git", "init", "-q"], ["git", "apply", "t.patch"]):
        r = run(c, cwd=d)
        if r.returncode:
            return f"{' '.join(c)}: {r.stderr.strip()[:200]}"
    env = {**os.environ, "SETUPTOOLS_SCM_PRETEND_VERSION": "0.0.0"}
    r = run([sys.executable, "-m", "pip", "-q", "install", "-e", d], env=env)
    return f"install failed: {r.stderr.strip()[-200:]}" if r.returncode else None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("result"); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--repo", default="repo"); ap.add_argument("--work", default=None)
    a = ap.parse_args(argv)
    rows = [r for r in json.loads(Path(a.result).read_text())["rows"] if r.get("status") == "usable"]
    full = run(["git", "-C", a.src, "rev-parse", "--verify", "-q", "HEAD"]).stdout.strip()
    work = a.work or tempfile.mkdtemp(prefix="bench-tasks-")
    tasks = []
    for k, r in enumerate(rows):
        sha = run(["git", "-C", a.src, "rev-parse", "--verify", "-q", f"{r['sha']}^{{commit}}"]).stdout.strip() or r["sha"]
        d = os.path.join(work, f"t{k}")
        err = prepare(a.src, sha, r["test_files"], d)
        out, diff = "", ""
        if err is None:
            _, out = run_tests_full(d, r["heldback"], timeout=300)
            diff = Path(d, "t.patch").read_text()
        t = build({"task_id": f"{a.repo}-{r['sha'][:10]}", "repo": a.repo, "sha": r["sha"],
                   "date": r.get("date", ""), "subject": r["subject"], "size": r["size"],
                   "code_lines": r["code_lines"], "code_files": r["code_files"],
                   "test_files": r["test_files"], "heldback": r["heldback"]}, out, d, diff)
        if err:
            t["build_error"] = err
        tasks.append(t)
        shutil.rmtree(d, ignore_errors=True)
        print(f"[{k + 1}/{len(rows)}] {t['task_id']} symptoms={len(t['symptoms'])} leaks={t['leaks']}"
              + (f" error={err}" if err else ""), flush=True)
    out_dir = Path(a.out); out_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(out_dir / "tasks.jsonl", tasks)
    (out_dir / "review.md").write_text(render(tasks, f"Task review: {a.repo}"))
    print(f"wrote {out_dir}/tasks.jsonl and review.md ({len(tasks)} tasks; source HEAD {full[:10]})")


if __name__ == "__main__":
    main()
