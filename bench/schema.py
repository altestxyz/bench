"""Schemas for configs and the results table (P0-7, P0-12)."""
from __future__ import annotations
import csv, json
from pathlib import Path

RUN_COLUMNS = [
    # identity
    "run_id", "task_id", "pr_date", "task_size", "split", "round", "design_hash",
    # setup
    "model", "model_version", "context_level", "adapter", "format",
    # outcome
    "passed", "heldback_passed", "heldback_total", "broke_passing", "said_done",
    "error", "network_flag",
    # behaviour
    "files_edited", "lines_changed", "touched_fix_file",
    # cost
    "calls", "turns", "input_tokens", "cached_tokens", "output_tokens",
    "list_usd", "price_date", "gpu_seconds", "wall_seconds",
]
ENUMS = {
    "task_size": {"S", "M", "L"},
    "split": {"pilot", "dev", "heldout"},
    "context_level": {"L1", "L2", "L3"},
    "adapter": {"base", "lora"},
    "format": {"patch", "agent"},
}
BOOLS = {"passed", "broke_passing", "said_done", "network_flag", "touched_fix_file"}
INTS = {"round", "heldback_passed", "heldback_total", "files_edited", "lines_changed",
        "calls", "turns", "input_tokens", "cached_tokens", "output_tokens"}
FLOATS = {"list_usd", "gpu_seconds", "wall_seconds"}

CONFIG_KEYS = {"name": str, "model": str, "endpoint": str, "context_level": str,
               "adapter": str, "format": str, "turn_cap": int}


def validate_row(row: dict) -> list[str]:
    errs = []
    missing = [c for c in RUN_COLUMNS if c not in row]
    if missing:
        return [f"missing columns: {missing}"]
    for c, allowed in ENUMS.items():
        if row[c] not in allowed:
            errs.append(f"{c}={row[c]!r} not in {sorted(allowed)}")
    for c in BOOLS:
        if str(row[c]) not in {"0", "1"}:
            errs.append(f"{c} must be 0 or 1")
    for c in INTS:
        try: int(row[c])
        except (TypeError, ValueError): errs.append(f"{c} must be an integer")
    for c in FLOATS:
        try: float(row[c])
        except (TypeError, ValueError): errs.append(f"{c} must be a number")
    if not errs and str(row["passed"]) == "1" and (
            int(row["heldback_passed"]) != int(row["heldback_total"]) or str(row["broke_passing"]) == "1"):
        errs.append("passed=1 needs all held-back tests passing and nothing broken")
    return errs


def read_runs(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        if r.fieldnames != RUN_COLUMNS:
            raise ValueError(f"header mismatch in {path}")
        return list(r)


def append_run(path: Path, row: dict) -> None:
    errs = validate_row(row)
    if errs:
        raise ValueError("; ".join(errs))
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RUN_COLUMNS)
        if new: w.writeheader()
        w.writerow({c: row[c] for c in RUN_COLUMNS})


def load_config(path: Path) -> dict:
    cfg = json.loads(Path(path).read_text())
    for k, t in CONFIG_KEYS.items():
        if not isinstance(cfg.get(k), t):
            raise ValueError(f"config {path}: {k} must be {t.__name__}")
    for k in ("context_level", "adapter", "format"):
        if cfg[k] not in ENUMS[k]:
            raise ValueError(f"config {path}: {k}={cfg[k]!r} invalid")
    return cfg
