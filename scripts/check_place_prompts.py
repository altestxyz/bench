"""Build the told-the-place prompts for every task and rung without calling a model, and report
token counts (Qwen2.5 tokenizer) and whether every fix location is in the shown context.

    python scripts/check_place_prompts.py SQLGLOT_CHECKOUT [OUT.jsonl]
"""
import json, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bench.runner import PlaceModel, prepare

src = sys.argv[1]
tasks = [json.loads(l) for l in open(Path(__file__).resolve().parents[1] / "tasks/sqlglot/approved.jsonl")]
try:
    from tokenizers import Tokenizer
    tok = Tokenizer.from_pretrained("Qwen/Qwen2.5-Coder-7B-Instruct")
    count = lambda s: len(tok.encode(s).ids)
except Exception as e:
    print("no tokenizer, using chars/3.3:", e); count = lambda s: int(len(s) / 3.3)
models = {r: PlaceModel(f"place-{r}", "http://unused", "unused", rung=r) for r in ("L1", "L2", "L3")}
rows, root = [], tempfile.mkdtemp()
for t in tasks:
    t["issue"] = t["prompt"]
    wd = f"{root}/{t['task_id']}"
    prepare(src, t["sha"], wd)
    row = {"task_id": t["task_id"]}
    for r, m in models.items():
        p = m.build_prompt(t, wd)
        row[r] = count(p)
        if r == "L1":
            row["all_locs_shown"] = all(f"--- {path} (lines " in p for path, _ in m.locs.get(t["task_id"], []))
    rows.append(row); shutil.rmtree(wd, ignore_errors=True)
    print(row, flush=True)
for r in ("L1", "L2", "L3"):
    v = sorted(x[r] for x in rows)
    print(f"{r}: median {v[len(v)//2]} tokens, max {v[-1]}")
print("tasks with every fix file shown:", sum(x["all_locs_shown"] for x in rows), "of", len(rows))
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text("".join(json.dumps(x) + "\n" for x in rows))
