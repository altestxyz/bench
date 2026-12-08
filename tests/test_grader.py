import subprocess, sys, textwrap
from bench.grader import grade, parse, run_tests

def test_pass_rules():
    assert grade({"a": "PASSED"}, {"x": "PASSED"}, {"x": "PASSED"}).passed
    g = grade({"a": "PASSED", "b": "FAILED"}, {}, {})
    assert not g.passed and (g.heldback_passed, g.heldback_total) == (1, 2)
    g = grade({"a": "PASSED"}, {"x": "PASSED"}, {"x": "FAILED"})
    assert not g.passed and g.broke == ["x"]
    # already failing before the fix is excluded, not breakage
    assert grade({"a": "PASSED"}, {"env": "FAILED"}, {"env": "FAILED"}).passed
    # no held-back tests can never pass
    assert not grade({}, {}, {}).passed

def test_real_pytest_run(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_x.py").write_text(textwrap.dedent("""
        def test_ok(): assert 1
        def test_bad(): assert 0
    """))
    r = run_tests(str(tmp_path))
    assert r["tests/test_x.py::test_ok"] == "PASSED"
    assert r["tests/test_x.py::test_bad"] == "FAILED"


def test_failing_subtests_fail_the_test():
    out = """PASSED tests/t.py::T::test_a
SUBFAILED(sql='x') tests/t.py::T::test_a - AssertionError: 'a' != 'b'
SUBFAILED[SELECT DIV(7 - 1, 2) -> duckdb] (source='x') tests/t.py::T::test_a
PASSED tests/t.py::T::test_b
"""
    assert parse(out) == {"tests/t.py::T::test_a": "FAILED", "tests/t.py::T::test_b": "PASSED"}
