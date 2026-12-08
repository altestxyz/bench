from bench.miner import candidate, prompt_leaks, valid, size_of

def test_candidate_and_size():
    assert candidate([(3, 1, "sqlglot/x.py")]) is None
    c = candidate([(30, 5, "sqlglot/x.py"), (10, 0, "tests/test_x.py")])
    assert c["size"] == "M" and c["test_files"] == ["tests/test_x.py"]
    assert size_of(4) == "S" and size_of(51) == "L"

def test_leaks():
    assert prompt_leaks("Fix parse of x in sqlglot/x.py", ["sqlglot/x.py"], [])
    assert prompt_leaks("see test_cast", [], ["tests/t.py::T::test_cast"])
    assert not prompt_leaks("CAST to DATE drops precision in Doris", ["sqlglot/x.py"], ["tests/t.py::T::test_cast"])

def test_valid_needs_every_repeat():
    before = [{"a": "FAILED", "b": "FAILED"}] * 3
    after = [{"a": "PASSED", "b": "PASSED"}, {"a": "PASSED", "b": "FAILED"}, {"a": "PASSED", "b": "PASSED"}]
    assert valid(before, after) == ["a"]
