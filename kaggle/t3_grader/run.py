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
# Ticket 3 check: on recent sqlglot fix commits, held-back tests fail at the parent and pass with the human fix.
import json, os, subprocess, time
W="/kaggle/working"
def sh(c, cwd=None):
    return subprocess.run(c, shell=True, cwd=cwd, capture_output=True, text=True).stdout
src=f"{W}/src"; sh(f"git clone -q https://github.com/tobymao/sqlglot {src}")
shas=sh("git log --first-parent --format=%H -n 80", src).split()
found=[]; tried=0
for sha in shas:
    files=sh(f"git show --name-only --format= {sha}", src).split()
    tests=[f for f in files if f.startswith("tests/") and f.endswith(".py")]
    code=[f for f in files if f.startswith("sqlglot/")]
    if not tests or not code or len(found)>=5: continue
    tried+=1; d=f"{W}/t{tried}"
    sh(f"mkdir -p {d} && git -C {src} archive {sha}^ | tar -x -C {d}")
    sh(f"git -C {src} show {sha} -- {' '.join(tests)} > {d}/tests.patch && git -C {d} init -q && git -C {d} apply {d}/tests.patch", d)
    sh(f"SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 pip -q install -e {d}")
    t=time.time()
    before=run_tests(d, tests); 
    sh(f"git -C {src} show {sha} -- {' '.join(code)} > {d}/fix.patch && git -C {d} apply {d}/fix.patch", d)
    after=run_tests(d, tests)
    held=sorted(k for k,v in before.items() if v!="PASSED" and after.get(k)=="PASSED")
    g=grade({k:after[k] for k in held}, before, after)
    rec={"sha":sha[:10],"test_files":tests,"heldback":held,"passed_with_fix":g.passed,"broke":g.broke,"seconds":round(time.time()-t,1)}
    print(json.dumps(rec), flush=True)
    sh("pip -q uninstall -y sqlglot"); sh(f"rm -rf {d}")
    if held and g.passed: found.append(rec)
    if tried>=15: break
json.dump({"tried":tried,"found":found}, open(f"{W}/t3_result.json","w"), indent=1)
sh(f"rm -rf {src}")
