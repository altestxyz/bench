import glob, os, shutil, subprocess, sys
p = glob.glob("/kaggle/input/**/pilot.py", recursive=True)
print("found:", p)
src = os.path.dirname(p[0]); dst = "/kaggle/working/benchcode"
shutil.copytree(src, dst, dirs_exist_ok=True)
subprocess.run([sys.executable, f"{dst}/pilot.py"], check=False)
