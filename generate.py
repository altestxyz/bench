"""Patch-only run on Kaggle: ask each model for a fix, save it, grade nothing.

Two sources of models, whichever the session has:
  - a GPU   -> serves BENCH_GPU_MODEL (default Qwen2.5-Coder-7B-Instruct) with vLLM, free
  - BENCH_PROXY=1 plus proxy credentials -> frontier models through Kaggle's model proxy (paid credit)

Kaggle's benchmark notebook does not run sqlglot's tests reliably (Dec 9 canary failure), so the
notebook only collects patches. `python -m bench.grade_patches` grades them anywhere the tests run.

Inputs:  tasks/sqlglot/approved.jsonl (the 28 reviewed tasks; their `prompt` is the issue text)
Output:  $PILOT_OUT/patches.jsonl, one line per (task, model), skipped on restart
Env:     BENCH_ARMS=patch,told,place-L1,place-L2,place-L3 (told = shown the files the human fix changed;
         place-Lx = shown the code chunks the fix changes, at context rung L1/L2/L3), BENCH_MAX_TOKENS (default 4096)
         BENCH_LABEL names the model in the output (e.g. qwen2.5-coder-7b-lora)
         BENCH_GPU_MODEL, BENCH_GPU_ARGS (extra vLLM flags, e.g. "--quantization awq")
         BENCH_VLLM (pip spec, default vllm==0.35.0)
         BENCH_PROXY=1 with MODEL_PROXY_URL, MODEL_PROXY_API_KEY  (only in notebooks started from kaggle.com/benchmarks/tasks/new)
         BENCH_FULL=1 for all 28 tasks (default: 3-task dry run, $3 cap)
         BENCH_MODELS=comma list of substrings to pick from the proxy (default: claude-opus,gemini,gpt)
"""
import json, os, shutil, subprocess, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = Path(os.environ.get("PILOT_OUT", "/kaggle/working"))
SRC = str(OUT / "sqlglot_src")
FULL = os.environ.get("BENCH_FULL") == "1"
SEED = 20261211
N_TASKS = 28 if FULL else 3
DAILY_CAP = 40.0 if FULL else 3.0  # only paid proxy calls count; GPU runs cost $0
WANT = os.environ.get("BENCH_MODELS", "claude-opus").split(",")
FALLBACK_IDS = ["anthropic/claude-opus-5-5@default", "google/gemini-4-argon", "openai/gpt-5.6-terra"]
# Dated list-price ESTIMATES (USD per million tokens, input/output), used only by the budget guard.
# Token counts are the source of truth; dollars are recomputed from the provider's price on the day.
PRICE_EST = {"claude": (15.0, 75.0), "gemini": (2.5, 15.0), "gpt": (2.5, 15.0)}


def load_tasks(path: Path) -> list[dict]:
    tasks = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    for t in tasks:
        t["issue"] = t["prompt"]  # the reviewed issue-style prompt, not the commit subject
    return tasks


def price(model_id: str, r: dict) -> float:
    for k, (pi, po) in PRICE_EST.items():
        if k in model_id.lower():
            return (r["input_tokens"] * pi + r["output_tokens"] * po) / 1e6
    return 0.0


def make_run_fn(models: dict, src: str, root: str):
    """run_fn(task, name) -> one patches.jsonl record. The copy is history-cut and has no held-back tests."""
    from bench.runner import prepare, apply_patch, sh
    import bench.client as client

    def run_fn(task: dict, name: str) -> dict:
        m = models[name]
        wd = os.path.join(root, f"{task['task_id']}-{name}")
        shutil.rmtree(wd, ignore_errors=True)
        prepare(src, task["sha"], wd)
        out = m.patch(task, wd)
        rec = {"patch": out["patch"], "first_patch": out["patch"], "picked_file": out.get("picked_file"),
               "retried": False, "applies": False}
        if out["patch"] and apply_patch(wd, out["patch"]):
            rec["applies"] = True
        elif hasattr(m, "retry"):
            # one retry with only the apply error, as in runner.run_task. Never test output.
            Path(wd, ".c.patch").write_text(out["patch"])
            err = sh("git apply --check .c.patch 2>&1 || true", wd).stdout[-1500:]
            Path(wd, ".c.patch").unlink(missing_ok=True)
            r2 = m.retry(task, wd, out, err)
            for k in ("input_tokens", "output_tokens", "calls"):
                out[k] += r2[k]
            rec.update(patch=r2["patch"], retried=True)
            sh("git checkout -q -- . && git clean -qfd", wd)
            rec["applies"] = bool(r2["patch"]) and apply_patch(wd, r2["patch"])
        shutil.rmtree(wd, ignore_errors=True)
        rec.update(model_id=m.model, input_tokens=out["input_tokens"], output_tokens=out["output_tokens"],
                   calls=out["calls"])
        rec["usd"] = round(price(m.model, rec), 4)
        return rec
    return run_fn


def proxy_models(purl: str, pkey: str) -> dict:
    from bench.runner import ApiModel
    try:
        req = urllib.request.Request(purl.rstrip("/") + "/models", headers={"Authorization": "Bearer " + pkey})
        ids = sorted(m["id"] for m in json.load(urllib.request.urlopen(req, timeout=60))["data"])
    except Exception as e:  # the proxy does not always list models
        print("proxy did not list models:", e)
        ids = FALLBACK_IDS
    print("proxy models:", ids)
    out = {}
    for want in WANT:
        pick = next((i for i in ids if want.strip() in i.lower()), None)
        if pick:
            out[f"{want.strip()}-patch"] = ApiModel(f"{want.strip()}-patch", purl, pick, pkey)
    return out


def gpu_models() -> dict:
    """Serve one open model on the session's GPUs with vLLM (about 10 minutes to install and load)."""
    import time
    from bench.runner import ApiModel
    m = os.environ.get("BENCH_GPU_MODEL", "Qwen/Qwen2.5-Coder-7B-Instruct")
    # Pinned to the release current at the Dec 2026 runs (the exact version was not logged then).
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", os.environ.get("BENCH_VLLM", "vllm==0.35.0")])
    ngpu = len(subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout.splitlines())
    subprocess.Popen(f"{sys.executable} -m vllm.entrypoints.openai.api_server --model {m} --dtype half "
                     f"--max-model-len 32768 --tensor-parallel-size {ngpu} --port 8000 "
                     f"{os.environ.get('BENCH_GPU_ARGS', '')}",
                     shell=True, stdout=open(OUT / "vllm.log", "w"), stderr=subprocess.STDOUT)
    for _ in range(180):
        try:
            urllib.request.urlopen("http://localhost:8000/v1/models", timeout=5); break
        except Exception:
            time.sleep(10)
    else:
        raise SystemExit("vLLM did not come up; see vllm.log")
    from bench.runner import ToldFileModel, PlaceModel
    short = os.environ.get("BENCH_LABEL") or m.split("/")[-1].lower().replace("-instruct", "")
    mt = int(os.environ.get("BENCH_MAX_TOKENS", "4096"))  # 8192 let Qwen 7B ramble past the 10-minute timeout
    arms = os.environ.get("BENCH_ARMS", "patch").split(",")
    out = {}
    if "patch" in arms:
        out[f"{short}-patch"] = ApiModel(f"{short}-patch", "http://localhost:8000/v1", m, max_tokens=mt)
    if "told" in arms:
        out[f"{short}-told-file"] = ToldFileModel(f"{short}-told-file", "http://localhost:8000/v1", m, max_tokens=mt)
    for rung in ("L1", "L2", "L3"):  # fine-tuning ladder: told the place, at each context rung
        if f"place-{rung}" in arms:
            out[f"{short}-place-{rung}"] = PlaceModel(f"{short}-place-{rung}", "http://localhost:8000/v1", m,
                                                    max_tokens=mt, rung=rung)
    return out


def main():
    os.environ.setdefault("BENCH_TRANSCRIPT", str(OUT / "transcripts.jsonl"))
    import bench.client as client
    client.TRANSCRIPT = os.environ["BENCH_TRANSCRIPT"]
    from bench.scheduler import task_order, Budget, run_rounds
    models = {}
    if subprocess.run("nvidia-smi", shell=True, capture_output=True).returncode == 0:
        models.update(gpu_models())
    if os.environ.get("BENCH_PROXY") == "1":
        purl, pkey = os.environ.get("MODEL_PROXY_URL"), os.environ.get("MODEL_PROXY_API_KEY")
        if not (purl and pkey):
            raise SystemExit("BENCH_PROXY=1 but no proxy credentials: start the notebook from Kaggle Benchmarks.")
        models.update(proxy_models(purl, pkey))
    print("models this session:", list(models))
    if not models:
        raise SystemExit("No GPU and no proxy: nothing to run.")
    if not Path(SRC).exists():
        subprocess.run(f"git clone -q https://github.com/tobymao/sqlglot {SRC}", shell=True, check=True)
    tasks = task_order(load_tasks(HERE / "tasks/sqlglot/approved.jsonl"), SEED)[:N_TASKS]
    s = run_rounds(tasks, list(models), make_run_fn(models, SRC, str(OUT / "wd")), OUT / "patches.jsonl",
                   Budget(daily=DAILY_CAP, monthly=150.0), SEED, N_TASKS, default_cost=0.5)
    print("summary:", s)
    shutil.rmtree(OUT / "wd", ignore_errors=True)


if __name__ == "__main__":
    main()
