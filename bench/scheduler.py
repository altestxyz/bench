"""Paired-round scheduler and budget guard (P0-10, P0-14).

A round = one task run on every model. A quota stop never leaves one model with more tasks than another.
Every finished run is saved by run_id, so a restart skips it and finishes the open round first.
"""
from __future__ import annotations
import json, random, statistics
from pathlib import Path


def task_order(tasks: list[dict], seed: int) -> list[dict]:
    """Seeded order with S, M and L interleaved, so any prefix keeps the size mix."""
    rng = random.Random(seed)
    by = {s: [t for t in tasks if t["size"] == s] for s in ("S", "M", "L")}
    for v in by.values(): rng.shuffle(v)
    n = len(tasks); out = []; used = {s: 0 for s in by}
    for i in range(n):  # pick the size furthest behind its target share
        s = min((s for s in by if used[s] < len(by[s])),
                key=lambda s: (used[s] + 1) / len(by[s]))
        out.append(by[s][used[s]]); used[s] += 1
    return out


class Budget:
    """Daily and monthly caps in list-price dollars (Kaggle proxy quota)."""
    def __init__(self, daily: float, monthly: float, margin: float = 1.5):
        self.daily, self.monthly, self.margin = daily, monthly, margin

    def estimate(self, history: dict[str, list[float]], models: list[str], default: float) -> float:
        return sum(statistics.median(history[m]) if history.get(m) else default for m in models) * self.margin

    def allows(self, est: float, spent_today: float, spent_month: float) -> bool:
        return spent_today + est <= self.daily and spent_month + est <= self.monthly


def run_rounds(tasks, models, run_fn, log: Path, budget: Budget, seed: int, max_rounds: int,
               spent_today=0.0, spent_month=0.0, default_cost=0.5, retries=3) -> dict:
    """run_fn(task, model) -> {"usd": float, ...}. Returns a summary; log holds one JSON line per run."""
    done = {}
    if log.exists():
        for line in log.read_text().splitlines():
            r = json.loads(line); done[r["run_id"]] = r
    hist: dict[str, list[float]] = {}
    for r in done.values(): hist.setdefault(r["model"], []).append(r.get("usd", 0.0))
    complete, stopped = 0, None
    for i, t in enumerate(task_order(tasks, seed)[:max_rounds]):
        todo = [m for m in models if f"{t['task_id']}|{m}" not in done]
        if not todo:
            complete += 1; continue
        est = budget.estimate(hist, todo, default_cost)
        if not budget.allows(est, spent_today, spent_month):
            stopped = f"budget: round {i + 1} needs about ${est:.2f}"; break
        for m in todo:
            for attempt in range(retries):
                try:
                    r = run_fn(t, m); break
                except Exception as e:  # infrastructure error: retry, then log as an error
                    r = {"usd": 0.0, "error": f"{type(e).__name__}: {e}"}
            r.update(run_id=f"{t['task_id']}|{m}", task_id=t["task_id"], model=m, round=i + 1)
            with open(log, "a") as f: f.write(json.dumps(r) + "\n")
            done[r["run_id"]] = r; hist.setdefault(m, []).append(r["usd"])
            spent_today += r["usd"]; spent_month += r["usd"]
        complete += 1
    return {"complete_rounds": complete, "stopped": stopped, "spent_today": round(spent_today, 4)}


def complete_rounds_only(rows: list[dict], models: list[str]) -> list[dict]:
    """Analysis keeps only rounds where every model has a row."""
    by: dict[str, set] = {}
    for r in rows: by.setdefault(r["task_id"], set()).add(r["model"])
    keep = {t for t, ms in by.items() if set(models) <= ms}
    return [r for r in rows if r["task_id"] in keep]
