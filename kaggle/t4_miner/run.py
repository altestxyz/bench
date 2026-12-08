"""Deterministic grader (P0-8). No model decides pass or fail.

Pass = every held-back test passes AND no test that passed before the fix now fails.
Tests already failing at the parent commit (e.g. environment mismatches) are excluded.
"""
import re, subprocess, sys
from dataclasses import dataclass, field

_LINE = re.compile(r"^(?P<id>\S+::\S+)\s+(?P<st>PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)")


def run_tests(workdir: str, test_ids: list[str] | None = None, timeout: int = 900) -> dict[str, str]:
    """Run pytest and return {test_id: status}. test_ids None = the whole suite."""
    cmd = [sys.executable, "-m", "pytest", "-rA", "-q", "-p", "no:cacheprovider"] + (test_ids or ["tests"])
    try:
        p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {t: "TIMEOUT" for t in (test_ids or [])}
    return parse(p.stdout)


def parse(out: str) -> dict[str, str]:
    res = {}
    for line in out.splitlines():
        # -rA summary lines look like "PASSED tests/x.py::T::t"
        parts = line.split(" ", 1)
        if len(parts) == 2 and parts[0] in {"PASSED", "FAILED", "ERROR", "SKIPPED", "XFAIL", "XPASS"}:
            res[parts[1].split(" - ")[0].strip()] = parts[0]
            continue
        m = _LINE.match(line)
        if m: res[m["id"]] = m["st"]
    return res


@dataclass
class Grade:
    passed: bool
    heldback_passed: int
    heldback_total: int
    broke: list[str] = field(default_factory=list)

    @property
    def broke_passing(self) -> bool:
        return bool(self.broke)


def grade(heldback: dict[str, str], before: dict[str, str], after: dict[str, str]) -> Grade:
    """heldback: statuses of held-back tests after the candidate fix.
    before: statuses of the regression subset at the parent commit (no fix).
    after:  statuses of the same subset with the candidate fix."""
    ok = sum(1 for s in heldback.values() if s == "PASSED")
    broke = sorted(t for t, s in before.items() if s == "PASSED" and after.get(t) != "PASSED")
    return Grade(passed=bool(heldback) and ok == len(heldback) and not broke,
                 heldback_passed=ok, heldback_total=len(heldback), broke=broke)
"""Task miner (P0-1) and validity checks (P0-2) for a Python repo's first-parent history."""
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
import json, subprocess, time
W="/kaggle/working"
def sh(c, cwd=None): return subprocess.run(c, shell=True, cwd=cwd, capture_output=True, text=True).stdout
src=f"{W}/src"; sh(f"git clone -q https://github.com/tobymao/sqlglot {src}")
shas=sh("git log --first-parent --format=%H -n 50", src).split()
rows=[]; t0=time.time()
for k,sha in enumerate(shas):
    ns=[l.split("\t") for l in sh(f"git show --numstat --format= {sha}", src).splitlines() if l.count("\t")==2]
    ns=[(int(a) if a.isdigit() else 0, int(d) if d.isdigit() else 0, p) for a,d,p in ns]
    c=candidate(ns); date=sh(f"git show -s --format=%cs {sha}",src).strip(); subj=sh(f"git show -s --format=%s {sha}",src).strip()
    rec={"sha":sha[:10],"date":date,"subject":subj,"status":"no_tests_or_code"}
    if c:
        rec.update(c); d=f"{W}/t{k}"
        sh(f"mkdir -p {d} && git -C {src} archive {sha}^ | tar -x -C {d} && git -C {d} init -q")
        sh(f"git -C {src} show {sha} -- {' '.join(c['test_files'])} > {d}/t.patch && git -C {d} apply t.patch", d)
        rc=subprocess.run(f"SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 pip -q install -e {d}",shell=True).returncode
        if rc: rec["status"]="install_failed"
        else:
            before=[run_tests(d,c["test_files"],300) for _ in range(3)]
            sh(f"git -C {src} show {sha} -- {' '.join(c['code_files'])} > {d}/f.patch && git -C {d} apply f.patch", d)
            after=[run_tests(d,c["test_files"],300) for _ in range(3)]
            held=valid(before,after)
            broke=sorted(t for t,s in before[0].items() if s=="PASSED" and any(a.get(t)!="PASSED" for a in after))
            leaks=prompt_leaks(subj,c["code_files"],held)
            rec.update(heldback=held, broke=broke, leaks=leaks,
                       status="usable" if held and not broke else ("no_failing_test" if not held else "broke_tests"))
        sh("pip -q uninstall -y sqlglot"); sh(f"rm -rf {d}")
    rows.append(rec); print(json.dumps(rec)[:300], flush=True)
json.dump({"minutes":round((time.time()-t0)/60,1),"rows":rows}, open(f"{W}/t4_result.json","w"), indent=1)
sh(f"rm -rf {src}")
