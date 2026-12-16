# Kaggle launcher: fine-tuning ladder, tuned model. One session:
#   1. rebuild the training set from sqlglot history (CPU, ~2 min; same script and filters as the repo)
#   2. QLoRA-train Qwen 7B on one T4 (scripts/train_lora.py; set LORA_MAX_STEPS=10 for a smoke test)
#   3. serve the merged model with vLLM and collect patches: told the place at L1 and L3
# Outputs in /kaggle/working: lora/adapter, lora/train_log.json, lora-data/leakage.md, patches.jsonl.
# The merged fp16 weights (~15 GB) are deleted at the end to stay under the output limit.
import glob, os, shutil, subprocess, sys
W = "/kaggle/working"
p = glob.glob("/kaggle/input/**/generate.py", recursive=True)
print("found:", p)
dst = f"{W}/benchcode"
shutil.copytree(os.path.dirname(p[0]), dst, dirs_exist_ok=True)
run = lambda c: (print("+", c, flush=True), subprocess.run(c, shell=True, check=True))
run(f"git clone -q https://github.com/tobymao/sqlglot {W}/sqlglot_src")
run(f"{sys.executable} {dst}/scripts/build_lora_data.py {W}/sqlglot_src {dst}/tasks/sqlglot/approved.jsonl {W}/lora-data")
run(f"{sys.executable} -m pip -q install {os.environ.get('BENCH_UNSLOTH', 'unsloth==2026.12.7')}")  # release current at the Dec 11 run
steps = os.environ.get("LORA_MAX_STEPS", "-1")
run(f"CUDA_VISIBLE_DEVICES=0 {sys.executable} {dst}/scripts/train_lora.py {W}/lora-data/train.jsonl {W}/lora --max-steps {steps}")
env = dict(os.environ, BENCH_FULL="1", BENCH_GPU_MODEL=f"{W}/lora/merged", BENCH_LABEL="qwen2.5-coder-7b-lora",
           BENCH_ARMS="place-L1,place-L3", BENCH_GPU_ARGS="", PILOT_OUT=W)
subprocess.run([sys.executable, f"{dst}/generate.py"], env=env, check=False)
for d in (dst, f"{W}/lora/merged", f"{W}/lora/ckpt", f"{W}/sqlglot_src", f"{W}/lora-data/train.jsonl"):
    shutil.rmtree(d, ignore_errors=True) if os.path.isdir(d) else (os.path.exists(d) and os.remove(d))
