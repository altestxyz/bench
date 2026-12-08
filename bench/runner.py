"""Patch-format runner (P0-4, P0-6, P0-8): one task, one model, one row in runs_table.csv.

Held-back tests are never in the model's copy: they are applied only when grading.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from .grader import grade, run_tests


def sh(cmd: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)


def prepare(src: str, sha: str, dest: str) -> None:
    """History-cut copy of the repo at the fix's parent commit, without the held-back tests."""
    os.makedirs(dest, exist_ok=True)
    sh(f"git -C {src} archive {sha}^ | tar -x -C {dest}")
    sh("git init -q && git add -A && git -c user.name=b -c user.email=b@b commit -qm base", dest)


TEST_DEPS = "duckdb pandas python-dateutil pytz typing_extensions pytest"


def install(dest: str) -> bool:
    r = sh(f"SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 {sys.executable} -m pip -q install -e {dest}")
    return r.returncode == 0


class OracleModel:
    """Fake model that returns the human fix. Tests the pipeline at zero cost."""
    name = "oracle"
    def __init__(self, src: str): self.src = src
    def patch(self, task: dict, workdir: str) -> dict:
        diff = sh(f"git -C {self.src} show {task['sha']} -- {' '.join(task['code_files'])}").stdout
        return {"patch": diff, "said_done": True, "input_tokens": 0, "output_tokens": 0, "calls": 1}


def apply_patch(workdir: str, patch: str) -> bool:
    p = Path(workdir) / ".candidate.patch"; p.write_text(patch)
    r = sh("git apply --whitespace=nowarn .candidate.patch", workdir); p.unlink()
    return r.returncode == 0


def run_task(task: dict, model, src: str, root: str) -> dict:
    t0 = time.time()
    wd = os.path.join(root, f"{task['task_id']}-{model.name}")
    shutil.rmtree(wd, ignore_errors=True)
    prepare(src, task["sha"], wd)
    if not install(wd):
        return {"error": "install_failed"}
    regress = task.get("pass_to_pass", [])
    before = {t: "PASSED" for t in regress}
    out = model.patch(task, wd)
    applied = apply_patch(wd, out["patch"])
    # now, and only now, add the held-back tests, then run the touched test files once
    apply_patch(wd, sh(f"git -C {src} show {task['sha']} -- {' '.join(task['test_files'])}").stdout)
    res = run_tests(wd, task["test_files"]) if applied else {}
    held = {t: res.get(t, "FAILED") for t in task["heldback"]}
    after = {t: res.get(t, "FAILED") for t in regress}
    g = grade(held, before, after)
    sh(f"{sys.executable} -m pip -q uninstall -y sqlglot")
    shutil.rmtree(wd, ignore_errors=True)
    return {"passed": g.passed, "heldback_passed": g.heldback_passed, "heldback_total": g.heldback_total,
            "broke_passing": g.broke_passing, "applied": applied, "said_done": out["said_done"],
            "seconds": round(time.time() - t0, 1), **{k: out[k] for k in ("input_tokens", "output_tokens", "calls")}}


def mine_pass_to_pass(task: dict, src: str, root: str) -> list[str]:
    """Tests in the touched files that pass with the gold fix and its tests, excluding held-back ones."""
    wd = os.path.join(root, f"p2p-{task['task_id']}")
    shutil.rmtree(wd, ignore_errors=True); prepare(src, task["sha"], wd); install(wd)
    apply_patch(wd, sh(f"git -C {src} show {task['sha']} -- {' '.join(task['code_files'] + task['test_files'])}").stdout)
    res = run_tests(wd, task["test_files"])
    sh(f"{sys.executable} -m pip -q uninstall -y sqlglot"); shutil.rmtree(wd, ignore_errors=True)
    return sorted(t for t, s in res.items() if s == "PASSED" and t not in task["heldback"])


class NoChangeModel:
    """Floor control: returns an empty patch. Every task must fail."""
    name = "no-change"
    def patch(self, task: dict, workdir: str) -> dict:
        return {"patch": "", "said_done": True, "input_tokens": 0, "output_tokens": 0, "calls": 1}
