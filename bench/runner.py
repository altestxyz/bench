"""Patch-format runner (P0-4, P0-6, P0-8): one task, one model, one row in runs_table.csv.

Held-back tests are never in the model's copy: they are applied only when grading.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from .grader import grade, run_tests


def sh(cmd: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    """Fixed command strings only. Anything built from task data, file names or model output goes
    through run(), which passes an argument list and never starts a shell."""
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)


def run(args: list[str], cwd: str | None = None, env: dict | None = None, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, **kw)


def git_show(src: str, sha: str, paths: list[str]) -> str:
    """The commit's diff limited to paths. '--' stops a path that starts with '-' being read as an option."""
    return run(["git", "-C", src, "show", sha, "--", *paths]).stdout


def prepare(src: str, sha: str, dest: str) -> None:
    """History-cut copy of the repo at the fix's parent commit, without the held-back tests."""
    os.makedirs(dest, exist_ok=True)
    archive = subprocess.run(["git", "-C", src, "archive", f"{sha}^"], capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", dest], input=archive, capture_output=True)
    sh("git init -q && git add -A && git -c user.name=b -c user.email=b@b commit -qm base", dest)


TEST_DEPS = "duckdb pandas python-dateutil pytz typing_extensions pytest"


def install(dest: str) -> bool:
    env = {**os.environ, "SETUPTOOLS_SCM_PRETEND_VERSION": "0.0.0"}
    return run([sys.executable, "-m", "pip", "-q", "install", "-e", dest], env=env).returncode == 0


class OracleModel:
    """Fake model that returns the human fix. Tests the pipeline at zero cost."""
    name = "oracle"
    def __init__(self, src: str): self.src = src
    def patch(self, task: dict, workdir: str) -> dict:
        diff = git_show(self.src, task["sha"], task["code_files"])
        return {"patch": diff, "said_done": True, "input_tokens": 0, "output_tokens": 0, "calls": 1}


def apply_patch(workdir: str, patch: str) -> bool:
    if "+++ " not in patch:
        return False  # empty or non-diff reply: `patch` would accept it as a no-op
    p = Path(workdir) / ".candidate.patch"; p.write_text(patch)
    ok = False  # model-written diffs often have wrong hunk counts or drifted context: dry-run, then apply
    for check, cmd in (("git apply --check --recount .candidate.patch", "git apply --recount --whitespace=nowarn .candidate.patch"),
                       ("patch -p1 --fuzz=3 --dry-run -s -i .candidate.patch", "patch -p1 --fuzz=3 --no-backup-if-mismatch -s -i .candidate.patch")):
        if sh(check, workdir).returncode == 0 and sh(cmd, workdir).returncode == 0:
            ok = True; break
    p.unlink()
    return ok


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
    if not applied and hasattr(model, "retry"):
        # one retry, with only what real use would see: the apply error. Never held-back test output.
        err = sh("git apply --check .c.patch 2>&1 || true", wd) if Path(wd, ".c.patch").write_text(out["patch"]) else None
        Path(wd, ".c.patch").unlink(missing_ok=True)
        r2 = model.retry(task, wd, out, (err.stdout if err else "")[-1500:])
        applied = apply_patch(wd, r2["patch"])
        for k in ("input_tokens", "output_tokens", "calls"): out[k] += r2[k]
        out["retried"] = True
    # now, and only now, add the held-back tests, then run the touched test files once
    apply_patch(wd, git_show(src, task["sha"], task["test_files"]))
    res = run_tests(wd, task["test_files"]) if applied else {}
    held = {t: res.get(t, "FAILED") for t in task["heldback"]}
    # an unapplied patch changed nothing, so it cannot have broken anything
    after = {t: res.get(t, "FAILED") for t in regress} if applied else dict(before)
    g = grade(held, before, after)
    if out.get("network_flag"):
        g.passed = False  # P0-5: a run that tried to reach the network counts as a fail
    run([sys.executable, "-m", "pip", "-q", "uninstall", "-y", "sqlglot"])
    shutil.rmtree(wd, ignore_errors=True)
    return {"passed": g.passed, "heldback_passed": g.heldback_passed, "heldback_total": g.heldback_total,
            "broke_passing": g.broke_passing, "applied": applied, "said_done": out["said_done"],
            "retried": out.get("retried", False), "network_flag": out.get("network_flag", False),
            "turns": out.get("turns", 1),
            "seconds": round(time.time() - t0, 1), **{k: out[k] for k in ("input_tokens", "output_tokens", "calls")}}


def mine_pass_to_pass(task: dict, src: str, root: str) -> list[str]:
    """Tests in the touched files that pass with the gold fix and its tests, excluding held-back ones."""
    wd = os.path.join(root, f"p2p-{task['task_id']}")
    shutil.rmtree(wd, ignore_errors=True); prepare(src, task["sha"], wd); install(wd)
    apply_patch(wd, git_show(src, task["sha"], task["code_files"] + task["test_files"]))
    res = run_tests(wd, task["test_files"])
    run([sys.executable, "-m", "pip", "-q", "uninstall", "-y", "sqlglot"]); shutil.rmtree(wd, ignore_errors=True)
    return sorted(t for t, s in res.items() if s == "PASSED" and t not in task["heldback"])


class NoChangeModel:
    """Floor control: returns an empty patch. Every task must fail."""
    name = "no-change"
    def patch(self, task: dict, workdir: str) -> dict:
        return {"patch": "", "said_done": True, "input_tokens": 0, "output_tokens": 0, "calls": 1}


import re as _re
from .client import chat

PATCH_PROMPT = """You are fixing a bug in the Python repository below.

Issue:
{issue}

Repository files (paths only):
{file_map}

Relevant file contents:
{context}

Reply with ONE unified diff (git format, paths starting a/ and b/) that fixes the issue.
Put it in a ```diff code block. Do not change tests."""


def extract_diff(text: str) -> str:
    m = _re.search(r"```(?:diff|patch)?\n(.*?)```", text, _re.S)
    d = (m.group(1) if m else text).strip("\n") + "\n"
    return d if "--- " in d and "+++ " in d else ""


class ApiModel:
    """Any OpenAI-style endpoint: local llama.cpp, Kaggle vLLM or the Kaggle proxy. Patch format, L1 context."""
    def __init__(self, name: str, base_url: str, model: str, api_key: str = "none", max_tokens: int = 8192):
        self.name, self.base_url, self.model, self.api_key, self.max_tokens = name, base_url, model, api_key, max_tokens

    def patch(self, task: dict, workdir: str) -> dict:
        files = sh("git ls-files sqlglot", workdir).stdout.split()
        # L1 gives the file map only; the model names a file, we show it, then it writes the diff.
        pick = chat(self.base_url, self.model, [{"role": "user", "content":
                    f"Issue: {task['issue']}\nFiles:\n" + "\n".join(files) +
                    "\nWhich ONE file most likely needs the fix? Reply with the path only."}],
                    self.api_key, max_tokens=40)
        path = next((f for f in files if f in pick["text"]), None)
        ctx = f"--- {path} ---\n" + Path(workdir, path).read_text()[:24000] if path else "(none)"
        r = chat(self.base_url, self.model, [{"role": "user", "content": PATCH_PROMPT.format(
                 issue=task["issue"], file_map="\n".join(files), context=ctx)}], self.api_key, max_tokens=self.max_tokens)
        return {"patch": extract_diff(r["text"]), "said_done": True, "calls": 2, "picked_file": path,
                "input_tokens": pick["input_tokens"] + r["input_tokens"],
                "output_tokens": pick["output_tokens"] + r["output_tokens"]}


class ToldFileModel(ApiModel):
    """Control arm: skip the file-picking call and show the files the human fix changed.
    Separates finding the bug from writing the fix. Never shows the fix or the held-back tests."""
    def patch(self, task: dict, workdir: str) -> dict:
        files = sh("git ls-files sqlglot", workdir).stdout.split()
        budget, parts = 60000, []
        for f in task["code_files"]:
            text = Path(workdir, f).read_text() if Path(workdir, f).exists() else ""
            parts.append(f"--- {f} ---\n" + text[:max(budget // len(task["code_files"]), 4000)])
        r = chat(self.base_url, self.model, [{"role": "user", "content": PATCH_PROMPT.format(
                 issue=task["issue"], file_map="\n".join(files), context="\n\n".join(parts))}],
                 self.api_key, max_tokens=self.max_tokens)
        return {"patch": extract_diff(r["text"]), "said_done": True, "calls": 1, "picked_file": "told",
                "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"]}


def _retry(self, task: dict, workdir: str, first: dict, error: str) -> dict:
    r = chat(self.base_url, self.model, [{"role": "user", "content":
             f"Issue: {task['issue']}\nYour diff did not apply:\n{error}\n\nYour diff:\n{first['patch']}\n\n"
             "Reply with ONE corrected unified diff in a ```diff block."}], self.api_key, max_tokens=self.max_tokens)
    return {"patch": extract_diff(r["text"]), "calls": 1,
            "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"]}

ApiModel.retry = _retry  # ToldFileModel inherits it


# --- Fine-tuning ladder arms ("told the place") -------------------------------------------------
# The model is shown the code chunks the human fix changes, filled out with BM25-retrieved chunks
# up to a fixed budget. This is the same context format as the LoRA training set
# (scripts/build_lora_data.py), so base and tuned models see identical prompts.
#   L1: that context only.   L2: plus the repo's own AGENTS.md (as of the task's parent commit).
#   L3: L2 plus the 3 most similar past human fixes from tasks/sqlglot/fix_pool.jsonl, which holds
#       only commits merged before the test window and passed the same leakage filter as training.
PLACE_BUDGET = 16000
AGENTS_CHARS = 18000
ROOT = Path(__file__).resolve().parents[1]


def _load_json(name: str):
    p = ROOT / "tasks" / "sqlglot" / name
    if p.suffix == ".jsonl":
        return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
    return json.loads(p.read_text()) if p.exists() else {}


def similar_fixes(query: str, pool: list[dict], k: int = 3, max_chars: int = 2500) -> str:
    from collections import Counter
    from .retrieve import tokens, rank
    if not pool:
        return ""
    cs = [{"tf": Counter(tokens(p["subject"] + "\n" + p.get("checks", "")))} for p in pool]
    parts = []
    for i in rank(cs, query)[:k]:
        p = pool[i]
        parts.append(f"### {p['title']}\n```diff\n{p['diff'][:max_chars]}\n```")
    return "\n\n".join(parts)


class PlaceModel(ApiModel):
    """Told-the-place arm at context rung L1, L2 or L3 (see the note above). One call."""
    def __init__(self, *a, rung: str = "L1", **kw):
        super().__init__(*a, **kw)
        self.rung = rung
        self.locs = _load_json("fix_locs.json")
        self.pool = _load_json("fix_pool.jsonl") if rung == "L3" else []

    def build_prompt(self, task: dict, workdir: str) -> str:
        from .retrieve import context
        files = sh("git ls-files sqlglot", workdir).stdout.split()
        must = [tuple(x) for x in self.locs.get(task["task_id"], [])]
        ctx = context(workdir, task["issue"], PLACE_BUDGET, must=must)
        issue = task["issue"]
        if self.rung in ("L2", "L3"):
            agents = Path(workdir, "AGENTS.md")
            if agents.exists():
                issue = ("Project guide (AGENTS.md):\n" + agents.read_text()[:AGENTS_CHARS] + "\n\n" + issue)
        if self.rung == "L3":
            ex = similar_fixes(task["issue"], self.pool)
            if ex:
                issue += "\n\nSimilar past fixes in this repository, for reference:\n\n" + ex
        return PATCH_PROMPT.format(issue=issue, file_map="\n".join(files), context=ctx)

    def patch(self, task: dict, workdir: str) -> dict:
        r = chat(self.base_url, self.model, [{"role": "user", "content": self.build_prompt(task, workdir)}],
                 self.api_key, max_tokens=self.max_tokens)
        return {"patch": extract_diff(r["text"]), "said_done": True, "calls": 1, "picked_file": f"place-{self.rung}",
                "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"]}
