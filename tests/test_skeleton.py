import json, subprocess, sys
from pathlib import Path
import pytest
from bench.schema import append_run, read_runs, validate_row, load_config
from bench.report import main as report
from tests.fake_run import FAKE

ROOT = Path(__file__).resolve().parents[1]

def test_fake_row_valid():
    assert validate_row(FAKE) == []

def test_bad_row_rejected():
    assert validate_row({**FAKE, "split": "test"})
    assert validate_row({**FAKE, "heldback_passed": "1"})  # pass needs all held-back tests

def test_append_and_verify(tmp_path):
    runs, summ = tmp_path / "runs.csv", tmp_path / "summary.json"
    append_run(runs, FAKE)
    with pytest.raises(ValueError): append_run(runs, {**FAKE, "passed": "yes"})
    assert len(read_runs(runs)) == 1
    report([str(runs), str(summ)])
    ok = subprocess.run([sys.executable, "-m", "bench.verify", str(runs), str(summ)], cwd=ROOT)
    assert ok.returncode == 0
    d = json.loads(summ.read_text()); k = next(iter(d)); d[k]["passes"] = 99
    summ.write_text(json.dumps(d))
    bad = subprocess.run([sys.executable, "-m", "bench.verify", str(runs), str(summ)], cwd=ROOT)
    assert bad.returncode == 1

def test_config_loads():
    assert load_config(ROOT / "configs/example.json")["turn_cap"] == 2
