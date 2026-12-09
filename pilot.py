"""Pilot (Run order, step 1): 10 dev tasks, both formats, open model on GPU and frontier models via the proxy.

Same file runs anywhere. It uses what it finds:
  - a GPU  -> serves Qwen2.5-Coder-7B with vLLM and runs it
  - MODEL_PROXY_URL / MODEL_PROXY_API_KEY (only in notebooks started from kaggle.com/benchmarks/tasks/new)
            -> runs the frontier models through the proxy
Every run is appended to pilot_runs.jsonl and skipped on restart.
"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = Path(os.environ.get("PILOT_OUT", "/kaggle/working"))
SRC = str(OUT / "sqlglot_src")
# SMOKE (the default): 3 tasks, both formats, $8 cap. Set BENCH_FULL=1 for the 10-task pilot.
FULL = os.environ.get("BENCH_FULL") == "1"
SEED, N_TASKS = 20261208, (10 if FULL else 3)
DAILY_CAP = 45.0 if FULL else 8.0
FRONTIER_WANT = ["claude-opus", "gemini", "gpt"]  # matched against the proxy's live list; printed before any run
# List prices per million tokens (input, output), DATED ESTIMATES used only by the budget guard.
# Token counts are the source of truth; dollars are recomputed from the provider's price on the day.
FALLBACK_IDS = ["anthropic/claude-opus-5-5@default", "google/gemini-4-argon", "openai/gpt-5.6-terra"]
PRICE_EST = {"claude": (15.0, 75.0), "gemini": (2.5, 15.0), "gpt": (2.5, 15.0)}

def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True)

def main():
    os.environ.setdefault("BENCH_TRANSCRIPT", str(OUT / "transcripts.jsonl"))
    import bench.client as _c; _c.TRANSCRIPT = os.environ["BENCH_TRANSCRIPT"]
    from bench.scheduler import task_order, Budget, run_rounds
    from bench.runner import run_task, ApiModel
    from bench.agent import AgentModel
    # install into the interpreter that runs the tests (Kaggle benchmark notebooks use their own venv)
    sh(f"{sys.executable} -m pip -q install duckdb pandas python-dateutil pytz typing_extensions pytest")
    if not Path(SRC).exists():
        sh(f"git clone -q https://github.com/tobymao/sqlglot {SRC}")
    # canary: the gold patch must pass before any model is spent on. Stops a broken grader early.
    from bench.runner import OracleModel
    canary = json.load(open(HERE / "tasks_sqlglot.json"))[0]
    cr = run_task(canary, OracleModel(SRC), SRC, "/kaggle/temp/canary")
    print("canary (gold patch):", cr)
    if not cr.get("passed"):
        raise SystemExit("Grader canary failed: the gold patch does not pass here. No model calls made.")
    tasks = task_order(json.load(open(HERE / "tasks_sqlglot.json")), SEED)[:N_TASKS]
    models = {}
    if sh("nvidia-smi").returncode == 0:
        sh("pip -q install vllm")
        M = "Qwen/Qwen2.5-Coder-7B-Instruct"
        subprocess.Popen(f"{sys.executable} -m vllm.entrypoints.openai.api_server --model {M} --dtype half "
                         f"--max-model-len 32768 --tensor-parallel-size 2 --port 8000",
                         shell=True, stdout=open(OUT / "vllm.log", "w"), stderr=subprocess.STDOUT)
        for _ in range(180):
            try: urllib.request.urlopen("http://localhost:8000/v1/models", timeout=5); break
            except Exception: time.sleep(10)
        url = "http://localhost:8000/v1"
        models["qwen7b-patch"] = ApiModel("qwen7b-patch", url, M)
        models["qwen7b-agent"] = AgentModel("qwen7b-agent", url, M)
    purl, pkey = os.environ.get("MODEL_PROXY_URL"), os.environ.get("MODEL_PROXY_API_KEY")
    if purl and pkey:
        try:
            req = urllib.request.Request(purl.rstrip("/") + "/models", headers={"Authorization": "Bearer " + pkey})
            ids = sorted(m["id"] for m in json.load(urllib.request.urlopen(req, timeout=60))["data"])
        except Exception as e:  # the proxy does not always list models; use the ids from blogs 1 and 2
            print("proxy did not list models:", e)
            ids = FALLBACK_IDS
        print("proxy models:", ids)
        for want in FRONTIER_WANT:
            pick = next((i for i in ids if want in i.lower()), None)
            if pick:
                models[f"{want}-patch"] = ApiModel(f"{want}-patch", purl, pick, pkey)
                models[f"{want}-agent"] = AgentModel(f"{want}-agent", purl, pick, pkey)
    print("models this session:", list(models))
    if not models:
        print("No GPU and no proxy credential: nothing to run."); return

    def price(name, r):
        for k, (pi, po) in PRICE_EST.items():
            if k in name: return (r["input_tokens"] * pi + r["output_tokens"] * po) / 1e6
        return 0.0

    def run_fn(task, name):
        r = run_task(task, models[name], SRC, str(OUT / "wd"))
        r["usd_est"] = round(price(name, r), 4); r["usd"] = r["usd_est"]
        return r

    s = run_rounds(tasks, list(models), run_fn, OUT / os.environ.get("PILOT_LOG", "pilot_runs_v3.jsonl"),
                   Budget(daily=DAILY_CAP, monthly=150.0), SEED, N_TASKS, default_cost=1.0)
    print("summary:", s)
    sh(f"rm -rf {SRC} {OUT / 'wd'}")

if __name__ == "__main__":
    main()
