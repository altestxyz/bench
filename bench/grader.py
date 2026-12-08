"""Deterministic grader (P0-8). No model decides pass or fail.

Pass = every held-back test passes AND no test that passed before the fix now fails.
Tests already failing at the parent commit (e.g. environment mismatches) are excluded.
"""
from __future__ import annotations
import re, subprocess, sys
from dataclasses import dataclass, field

_LINE = re.compile(r"^(?P<id>\S+::\S+)\s+(?P<st>PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)")


def run_tests(workdir: str, test_ids: list[str] | None = None, timeout: int = 900) -> dict[str, str]:
    """Run pytest and return {test_id: status}. test_ids None = the whole suite."""
    return run_tests_full(workdir, test_ids, timeout)[0]


def run_tests_full(workdir: str, test_ids: list[str] | None = None,
                   timeout: int = 900) -> tuple[dict[str, str], str]:
    """Like run_tests, but also return pytest's stdout (short tracebacks) for P0-3 symptoms."""
    cmd = [sys.executable, "-m", "pytest", "-rA", "-q", "-p", "no:cacheprovider",
           "--tb=short"] + (test_ids or ["tests"])
    try:
        p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {t: "TIMEOUT" for t in (test_ids or [])}, ""
    return parse(p.stdout), p.stdout


_SUB = re.compile(r"^SUB(?P<st>FAILED|ERROR)\b.*?(?:^|\s)(?P<id>\S+\.py::\S+)")


def parse(out: str) -> dict[str, str]:
    """{test_id: status} from `pytest -rA` output.

    pytest 9 reports a unittest test whose subtests fail as PASSED plus one
    "SUBFAILED(...) id" line per failing subtest; any failing subtest fails the test."""
    res, sub = {}, {}
    for line in out.splitlines():
        m = _SUB.match(line)
        if m:
            sub[m["id"]] = "FAILED" if m["st"] == "FAILED" else "ERROR"
            continue
        # -rA summary lines look like "PASSED tests/x.py::T::t"
        parts = line.split(" ", 1)
        if len(parts) == 2 and parts[0] in {"PASSED", "FAILED", "ERROR", "SKIPPED", "XFAIL", "XPASS"}:
            res[parts[1].split(" - ")[0].strip()] = parts[0]
            continue
        m = _LINE.match(line)
        if m: res[m["id"]] = m["st"]
    for t, st in sub.items():
        if res.get(t) in (None, "PASSED", "XPASS"):
            res[t] = st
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
