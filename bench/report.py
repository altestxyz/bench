"""make report: rebuild every number from runs_table.csv into results/summary.json."""
from __future__ import annotations
import json, sys
from collections import defaultdict
from pathlib import Path
from .schema import read_runs, validate_row


def summarize(rows):
    g = defaultdict(lambda: {"runs": 0, "passes": 0, "list_usd": 0.0, "gpu_seconds": 0.0})
    for r in rows:
        k = f"{r['model']}|{r['context_level']}|{r['adapter']}|{r['format']}"
        s = g[k]; s["runs"] += 1; s["passes"] += int(r["passed"])
        s["list_usd"] += float(r["list_usd"]); s["gpu_seconds"] += float(r["gpu_seconds"])
    for s in g.values():
        s["pass_rate"] = round(s["passes"] / s["runs"], 4)
        s["list_usd"] = round(s["list_usd"], 4); s["gpu_seconds"] = round(s["gpu_seconds"], 1)
    return dict(sorted(g.items()))


def main(argv=None):
    a = argv or sys.argv[1:]
    runs, out = Path(a[0]), Path(a[1])
    rows = read_runs(runs)
    for i, r in enumerate(rows):
        e = validate_row(r)
        if e: raise SystemExit(f"row {i + 2}: {'; '.join(e)}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summarize(rows), indent=2) + "\n")
    print(f"wrote {out} from {len(rows)} runs")

if __name__ == "__main__":
    main()
