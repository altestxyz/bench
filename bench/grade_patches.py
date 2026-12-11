"""Grade saved patches (from generate.py) with the repo's own tests, anywhere the tests run.

    python -m bench.grade_patches PATCHES.jsonl SQLGLOT_CHECKOUT OUT.jsonl [--controls]

Each saved patch is replayed through runner.run_task, so grading is exactly the grader used for the
oracle and no-change checks. --controls also grades the human fix and an empty patch on every task.
Pass-to-pass tests come from tasks_sqlglot.json (mined in ticket 4), matched by task_id.
"""
from __future__ import annotations
import argparse, json, tempfile
from pathlib import Path
from .runner import run_task, OracleModel, NoChangeModel

ROOT = Path(__file__).resolve().parent.parent


class ReplayModel:
    """Returns a patch saved earlier. No retry: the retry already happened when the patch was made."""
    def __init__(self, name: str, patches: dict[str, dict]):
        self.name, self.patches = name, patches

    def patch(self, task: dict, workdir: str) -> dict:
        r = self.patches[task["task_id"]]
        return {"patch": r.get("patch", ""), "said_done": True, "input_tokens": r.get("input_tokens", 0),
                "output_tokens": r.get("output_tokens", 0), "calls": r.get("calls", 0)}


def load_tasks() -> dict[str, dict]:
    tasks = {json.loads(l)["task_id"]: json.loads(l)
             for l in (ROOT / "tasks/sqlglot/approved.jsonl").read_text().splitlines() if l.strip()}
    p2p = {t["task_id"]: t.get("pass_to_pass", []) for t in json.load(open(ROOT / "tasks_sqlglot.json"))}
    for tid, t in tasks.items():
        t["pass_to_pass"] = p2p.get(tid, [])
    return tasks


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("patches"); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--controls", action="store_true")
    a = ap.parse_args(argv)
    tasks = load_tasks()
    rows = [json.loads(l) for l in Path(a.patches).read_text().splitlines() if l.strip()]
    by_model: dict[str, dict[str, dict]] = {}
    for r in rows:
        if r.get("error"):
            continue  # infrastructure errors stay in patches.jsonl and are reported, not graded
        by_model.setdefault(r["model"], {})[r["task_id"]] = r
    done = set()
    out = Path(a.out)
    if out.exists():
        done = {(json.loads(l)["task_id"], json.loads(l)["model"]) for l in out.read_text().splitlines() if l.strip()}
    jobs = [(ReplayModel(m, p), tid) for m, p in by_model.items() for tid in p]
    if a.controls:
        ids = sorted({tid for p in by_model.values() for tid in p} or tasks)
        jobs += [(OracleModel(a.src), tid) for tid in ids] + [(NoChangeModel(), tid) for tid in ids]
    with tempfile.TemporaryDirectory() as root:
        for model, tid in jobs:
            if (tid, model.name) in done:
                continue
            r = run_task(tasks[tid], model, a.src, root)
            r.update(task_id=tid, model=model.name, size=tasks[tid]["size"])
            with open(out, "a") as f:
                f.write(json.dumps(r) + "\n")
            print(tid, model.name, "PASS" if r.get("passed") else "fail")
    graded = [json.loads(l) for l in out.read_text().splitlines() if l.strip()]
    summary = {}
    for r in graded:
        s = summary.setdefault(r["model"], {"tasks": 0, "passed": 0, "broke_passing": 0, "not_applied": 0})
        s["tasks"] += 1; s["passed"] += bool(r.get("passed"))
        s["broke_passing"] += bool(r.get("broke_passing")); s["not_applied"] += not r.get("applied", False)
    print(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    main()
