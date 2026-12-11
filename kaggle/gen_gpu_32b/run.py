# Kaggle launcher: copy the bench code from the attached dataset and collect patches from a free GPU model.
import glob, os, shutil, subprocess, sys
p = glob.glob("/kaggle/input/**/generate.py", recursive=True)
print("found:", p)
dst = "/kaggle/working/benchcode"
shutil.copytree(os.path.dirname(p[0]), dst, dirs_exist_ok=True)
env = dict(os.environ, BENCH_FULL="1", BENCH_GPU_MODEL="Qwen/Qwen2.5-Coder-32B-Instruct-AWQ", BENCH_ARMS="patch", BENCH_GPU_ARGS="--quantization awq --max-model-len 20480")
subprocess.run([sys.executable, f"{dst}/generate.py"], env=env, check=False)
shutil.rmtree(dst, ignore_errors=True)
