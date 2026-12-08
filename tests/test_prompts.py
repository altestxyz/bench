import json, textwrap
import pytest
from bench.prompts import build, failure_symptoms, issue_prompt, parse_subject, scrub
from bench.review import apply, main as review_main, parse, render

OUT = textwrap.dedent("""\
    F.                                                                       [100%]
    =================================== FAILURES ===================================
    ___________________________ TestDoris.test_identity ____________________________
    tests/dialects/test_doris.py:3: in test_identity
        self.validate_identity(
    tests/dialects/test_dialect.py:64: in validate_identity
        self.assertEqual(
    E   AssertionError: 'SELECT CURRENT_CATALOG()' != 'SELECT CURRENT_CATALOG'
    E   - SELECT CURRENT_CATALOG()
    E   ?                       --
    E   + SELECT CURRENT_CATALOG
    _ TestBQ.test_div [SELECT DIV(a, b + 1) -> duckdb] (source='DIV(a, b + 1)') _
    tests/dialects/test_dialect.py:108: in validate_all
        self.assertEqual(
    E   AssertionError: 'SELECT a // b + 1' != 'SELECT a // (b + 1)'
    E
    E   - SELECT a // b + 1
    =========================== short test summary info ============================
    FAILED tests/dialects/test_doris.py::TestDoris::test_identity - AssertionErro...
    """)
IDS = ["tests/dialects/test_doris.py::TestDoris::test_identity", "tests/dialects/test_bq.py::TestBQ::test_div"]


def test_parse_subject():
    assert parse_subject("fix(doris): generate X with parentheses (#9504)") == {
        "kind": "bug report", "area": "doris", "title": "Generate X with parentheses"}
    s = parse_subject("feat(presto): translate offsets [CODEX] (#9470)")
    assert s["kind"] == "feature request" and s["title"] == "Translate offsets"
    assert parse_subject("Plain subject")["title"] == "Plain subject"


def test_symptoms_read_full_statement_and_skip_diff(tmp_path):
    f = tmp_path / "tests/dialects/test_doris.py"; f.parent.mkdir(parents=True)
    f.write_text("class TestDoris:\n    def test_identity(self):\n"
                 "        self.validate_identity(\n            \"SELECT CURRENT_CATALOG()\"\n        )\n")
    sym = failure_symptoms(OUT, IDS, tmp_path)
    doris = sym[IDS[0]][0]
    assert doris["repro"] == 'self.validate_identity(\n    "SELECT CURRENT_CATALOG()"\n)'
    assert doris["error"] == "Now:      SELECT CURRENT_CATALOG\nExpected: SELECT CURRENT_CATALOG()"
    div = sym[IDS[1]][0]  # subtest: helper frame is not used as the repro, the case label is
    assert div["repro"] == "" and div["case"].startswith("[SELECT DIV(a, b + 1) -> duckdb]")
    assert div["error"] == ("Got one of these, the test wants the other:\n"
                            "  SELECT a // b + 1\n  SELECT a // (b + 1)")  # no test source to tell


def test_prompt_has_no_leaks():
    t = build({"subject": "fix(doris): generate CURRENT_CATALOG with parentheses",
               "code_files": ["sqlglot/dialects/doris.py"], "heldback": IDS}, OUT)
    p = t["prompt"]
    assert t["leaks"] == []
    assert p.startswith("# Generate CURRENT_CATALOG with parentheses")
    assert "Case: `[SELECT DIV(a, b + 1) -> duckdb]" in p and "test_identity" not in p
    assert "tests/" not in p and "\n- " not in p


def test_fallback_and_scrub():
    p = issue_prompt("fix: x", {}, [], [])
    assert "fails" not in p and p.startswith("# X")
    assert scrub("see tests/t.py and test_cast in pkg/a.py", ["pkg/a.py"], ["tests/t.py::T::test_cast"]) \
        == "see <file> and <test> in <file>"


def _tasks():
    return [{"task_id": f"r-{i}", "sha": f"{i}" * 10, "subject": "fix: y", "size": "S", "code_lines": 3,
             "code_files": ["pkg/a.py"], "test_files": ["tests/t.py"], "heldback": ["tests/t.py::T::test_y"],
             "symptoms": {}, "leaks": [], "prompt": f"# Prompt {i}\n\n```python\nx = 1\n```"} for i in range(3)]


def test_review_round_trip():
    tasks = _tasks()
    md = render(tasks)
    assert set(parse(md)) == {"__reviewed_by__", "r-0", "r-1", "r-2"}
    _, errs = apply(md, tasks)
    assert len(errs) == 4 and "Reviewed by" in errs[0] and all("pending" in e for e in errs[1:])
    md = md.replace("Decision: pending", "Decision: keep", 2).replace("Decision: pending", "Decision: drop")
    _, errs = apply(md, tasks)
    assert errs == ["Reviewed by: is blank; a person must confirm the decisions"]
    md = md.replace("Reviewed by: ", "Reviewed by: Al")
    md = md.replace("# Prompt 1", "# Prompt 1, edited")
    kept, errs = apply(md, tasks)
    assert errs == [] and [t["task_id"] for t in kept] == ["r-0", "r-1"]
    assert kept[0]["prompt"] == tasks[0]["prompt"] and not kept[0]["prompt_edited"]
    assert kept[1]["prompt"].startswith("# Prompt 1, edited") and kept[1]["prompt_edited"]
    assert kept[0]["reviewed_by"] == "Al"


def test_recommendations_prefill_but_need_a_reviewer():
    tasks = _tasks()[:2]
    recs = {"r-0": {"recommendation": "keep", "reason": "clear"},
            "r-1": {"recommendation": "keep", "reason": "rewritten", "prompt": "# Better prompt"}}
    md = render(tasks, recs=recs)
    assert "Claude recommends **keep**: clear" in md and "1 keep, 1 keep (prompt rewritten)" in md
    _, errs = apply(md, tasks)
    assert errs == ["Reviewed by: is blank; a person must confirm the decisions"]
    kept, errs = apply(md.replace("Reviewed by: ", "Reviewed by: Al"), tasks)
    assert errs == [] and kept[1]["prompt"] == "# Better prompt" and kept[1]["prompt_edited"]


def test_review_rejects_leaky_edit(tmp_path):
    tasks = _tasks()[:1]
    md = render(tasks).replace("Decision: pending", "Decision: keep").replace("# Prompt 0", "# Fix pkg/a.py")
    md = md.replace("Reviewed by: ", "Reviewed by: Al")
    (tmp_path / "t.jsonl").write_text(json.dumps(tasks[0]) + "\n")
    (tmp_path / "r.md").write_text(md)
    with pytest.raises(SystemExit, match="leaks"):
        review_main(["apply", str(tmp_path / "r.md"), str(tmp_path / "t.jsonl"), str(tmp_path / "a.jsonl")])
    assert not (tmp_path / "a.jsonl").exists()


def test_full_strings_and_labels(tmp_path):
    from bench.prompts import _label
    src = 'self.validate_identity("SELECT -+128, +-128")'
    assert _label("AssertionError: 'SELECT -128, -128' != 'SELECT -+128, +-128'", [], src) == \
        "Now:      SELECT -128, -128\nExpected: SELECT -+128, +-128"
    cut = "AssertionError: 'SELECT DATE_DIFF(CAST(x AS D[20 chars]EEK)' != 'SELECT DATE_DIFF(x, y, WEEK)'"
    diff = ["- SELECT DATE_DIFF(CAST(x AS DATETIME), CAST(y AS DATETIME), WEEK)", "?  +++",
            "+ SELECT DATE_DIFF(x, y, WEEK)"]
    out = _label(cut, diff, '"SELECT DATE_DIFF(CAST(x AS DATETIME), CAST(y AS DATETIME), WEEK)"')
    assert out == ("Now:      SELECT DATE_DIFF(x, y, WEEK)\n"
                   "Expected: SELECT DATE_DIFF(CAST(x AS DATETIME), CAST(y AS DATETIME), WEEK)")
    assert _label("AssertionError: 'a' != 'b'", [], "").startswith("Got one of these")


def test_added_checks_include_hidden_assertions(tmp_path):
    from bench.prompts import added_checks
    f = tmp_path / "tests/test_x.py"; f.parent.mkdir(parents=True)
    f.write_text("class T:\n    def test_y(self):\n        self.old()\n"
                 "        self.first_fails()\n        for a in (1, 2):\n            self.hidden(a)\n")
    diff = ("+++ b/tests/test_x.py\n@@ -1,4 +1,6 @@\n class T:\n     def test_y(self):\n"
            "         self.old()\n+        self.first_fails()\n         for a in (1, 2):\n"
            "+            self.hidden(a)\n")
    checks = added_checks(diff, ["tests/test_x.py::T::test_y"], tmp_path)
    assert checks == "self.first_fails()\nfor a in (1, 2):\n    self.hidden(a)"
    t = build({"subject": "fix: y", "code_files": ["pkg/a.py"], "heldback": ["tests/test_x.py::T::test_y"]},
              "", tmp_path, diff)
    assert "All of these checks must pass" in t["prompt"] and "self.hidden(a)" in t["prompt"]
    assert t["leaks"] == [] and "test_y" not in t["prompt"]
