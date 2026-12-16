# Kaggle launcher: fine-tuning ladder, base model. Qwen 7B told the place, at context rungs L1, L2, L3.
import glob, os, shutil, subprocess, sys
p = glob.glob("/kaggle/input/**/generate.py", recursive=True)
print("found:", p)
dst = "/kaggle/working/benchcode"
shutil.copytree(os.path.dirname(p[0]), dst, dirs_exist_ok=True)
env = dict(os.environ, BENCH_FULL="1", BENCH_GPU_MODEL="Qwen/Qwen2.5-Coder-7B-Instruct",
           BENCH_ARMS="place-L1,place-L2,place-L3", BENCH_GPU_ARGS="")
subprocess.run([sys.executable, f"{dst}/generate.py"], env=env, check=False)
shutil.rmtree(dst, ignore_errors=True)
