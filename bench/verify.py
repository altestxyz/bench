"""make verify: rebuild the summary from the runs table and compare with the committed one.
Needs no API key. Exits non-zero on any mismatch."""
from __future__ import annotations
import json, sys
from pathlib import Path
from .report import summarize
from .schema import read_runs, validate_row


def main(argv=None):
    a = argv or sys.argv[1:]
    runs, committed = Path(a[0]), Path(a[1])
    rows = read_runs(runs)
    bad = [(i + 2, e) for i, r in enumerate(rows) if (e := validate_row(r))]
    if bad:
        print(f"FAIL: invalid rows {bad[:5]}"); sys.exit(1)
    if summarize(rows) != json.loads(committed.read_text()):
        print("FAIL: summary does not match the runs table"); sys.exit(1)
    print(f"OK: {len(rows)} runs, summary matches")

if __name__ == "__main__":
    main()
