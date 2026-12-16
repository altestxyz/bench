"""Trimmed agent format (P0-6, P0-15) with the network guard (P0-5).

The model replies with ONE command per turn, as plain text (no tool-calling needed):
  SEARCH <regex>            grep the package, at most 20 hits
  READ <path> <start> <end> a window of at most 120 lines
  TEST <test file>          run that file's existing tests: failing names and first error only
  PATCH                     followed by a ```diff block, applied to the working copy
  DONE                      finish
Output is trimmed to about 400 tokens; after turn 6 older turns are replaced by a one-line summary.
"""
from __future__ import annotations
import re, subprocess, sys
from pathlib import Path
from .client import chat
from .runner import extract_diff, sh

BLOCKED = re.compile(r"\b(git\s+(fetch|pull|clone)|curl|wget|pip\s+install|https?://|github\.com)\b", re.I)
MAX_CHARS = 1600  # about 400 tokens

SYSTEM = """You fix a bug in a Python repo. Each reply is exactly ONE command:
SEARCH <regex> | READ <path> <start> <end> | TEST <test file> | PATCH (then a ```diff block) | DONE
You cannot use the internet. Do not edit tests."""


def trim(s: str) -> str:
    return s if len(s) <= MAX_CHARS else s[:MAX_CHARS // 2] + "\n...[trimmed]...\n" + s[-MAX_CHARS // 2:]


def inside(wd: str, rel: str) -> Path | None:
    """The path under the working copy that rel names, or None if it is absolute or escapes it
    (via .. or a symlink). Keeps the model from reading or running files outside its copy."""
    if not rel or Path(rel).is_absolute() or rel.startswith("~"):
        return None
    root = Path(wd).resolve()
    p = (root / rel).resolve()
    return p if p == root or root in p.parents else None


def execute(cmd: str, wd: str) -> tuple[str, bool]:
    """Returns (observation, network_flag)."""
    if BLOCKED.search(cmd):
        return "Refused: no network access.", True
    head = cmd.strip().split("\n", 1)[0].split()
    if not head:
        return "Empty command.", False
    op = head[0].upper()
    if op == "SEARCH" and len(head) > 1:
        r = sh(f"grep -rnE -e {shquote(' '.join(head[1:]))} sqlglot | head -20", wd)
        return trim(r.stdout or "no matches"), False
    if op == "READ" and len(head) >= 2:
        p = inside(wd, head[1])
        if p is None or not p.is_file():
            return "No such file.", False
        a = int(head[2]) if len(head) > 2 and head[2].isdigit() else 1
        b = min(int(head[3]) if len(head) > 3 and head[3].isdigit() else a + 119, a + 119)
        lines = p.read_text(errors="ignore").splitlines()[a - 1:b]
        return trim("\n".join(f"{a + i}: {l}" for i, l in enumerate(lines))), False
    if op == "TEST" and len(head) > 1:
        t = inside(wd, head[1])
        if t is None or not t.is_file() or head[1].startswith("-"):
            return "No such test file.", False
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", str(t)],
                           cwd=wd, capture_output=True, text=True, timeout=300)
        fails = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR", "E "))][:12]
        return trim("\n".join(fails) or r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "no output"), False
    if op == "PATCH":
        d = extract_diff(cmd)
        from bench.runner import apply_patch
        if d and apply_patch(wd, d):
            return "Patch applied.", False
        Path(wd, ".a.patch").write_text(d)
        r = sh("git apply --recount .a.patch", wd); Path(wd, ".a.patch").unlink()
        return "Patch failed: " + trim(r.stderr or "no diff found; send a ```diff block"), False
    return f"Unknown command {op}.", False


def shquote(s: str) -> str:
    return "'" + s.replace("'", "'\\''") + "'"


class AgentModel:
    def __init__(self, name, base_url, model, api_key="none", turn_cap=25, max_tokens=8192):
        self.name, self.base_url, self.model, self.api_key = name, base_url, model, api_key
        self.turn_cap, self.max_tokens = turn_cap, max_tokens

    def patch(self, task: dict, wd: str) -> dict:
        hist, said_done, net, tin, tout, turns = [], False, False, 0, 0, 0
        for turns in range(1, self.turn_cap + 1):
            shown = hist if len(hist) <= 12 else [{"role": "user", "content":
                    f"(Turns 1 to {len(hist) // 2 - 3} summarised: earlier searches and reads.)"}] + hist[-6:]
            r = chat(self.base_url, self.model, [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": f"Issue: {task['issue']}"}] + shown,
                     self.api_key, max_tokens=self.max_tokens)
            tin += r["input_tokens"]; tout += r["output_tokens"]
            cmd = r["text"].strip()
            if cmd.upper().startswith("DONE"):
                said_done = True; break
            obs, flag = execute(cmd, wd); net |= flag
            hist += [{"role": "assistant", "content": cmd}, {"role": "user", "content": obs}]
        diff = sh("git diff", wd).stdout
        sh("git checkout -q -- . && git clean -fdq", wd)  # runner re-applies the diff, so grading sees one patch
        return {"patch": diff, "said_done": said_done, "calls": turns, "turns": turns,
                "network_flag": net, "input_tokens": tin, "output_tokens": tout}
