import json
from bench.scheduler import task_order, Budget, run_rounds, complete_rounds_only

TASKS = [{"task_id": f"t{i}", "size": s} for i, s in enumerate("SSSSMMMMLL")]
MODELS = ["a", "b", "c"]

def test_order_seeded_and_mixed():
    o1, o2 = task_order(TASKS, 7), task_order(TASKS, 7)
    assert [t["task_id"] for t in o1] == [t["task_id"] for t in o2]
    assert {t["size"] for t in o1[:5]} == {"S", "M", "L"}

def test_budget_stop_leaves_only_complete_rounds(tmp_path):
    log = tmp_path / "runs.jsonl"
    s = run_rounds(TASKS, MODELS, lambda t, m: {"usd": 1.0}, log, Budget(10, 100, 1.0), 1, 10)
    rows = [json.loads(l) for l in log.read_text().splitlines()]
    assert s["stopped"] and s["complete_rounds"] == 3 and len(rows) == 9

def test_resume_skips_saved_runs(tmp_path):
    log = tmp_path / "runs.jsonl"; calls = []
    f = lambda t, m: calls.append(1) or {"usd": 0.1}
    run_rounds(TASKS, MODELS, f, log, Budget(1, 100, 1.0), 1, 10)
    n = len(calls)
    run_rounds(TASKS, MODELS, f, log, Budget(100, 100, 1.0), 1, 10)
    assert len(calls) == 30 and n < 30
    assert len({json.loads(l)["run_id"] for l in log.read_text().splitlines()}) == 30

def test_errors_logged_after_retries(tmp_path):
    def boom(t, m): raise TimeoutError("proxy")
    log = tmp_path / "r.jsonl"
    run_rounds(TASKS[:1], MODELS, boom, log, Budget(10, 10, 1.0), 1, 1)
    assert all("error" in json.loads(l) for l in log.read_text().splitlines())

def test_complete_rounds_only():
    rows = [{"task_id": "t1", "model": m} for m in MODELS] + [{"task_id": "t2", "model": "a"}]
    assert {r["task_id"] for r in complete_rounds_only(rows, MODELS)} == {"t1"}
