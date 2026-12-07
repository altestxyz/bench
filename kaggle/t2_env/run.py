# Ticket 2 (P0-4): run sqlglot's tests at 3 parent commits in one Kaggle session, log runtime.
import json, subprocess, time, sys, os
def sh(c, cwd=None):
    t=time.time(); p=subprocess.run(c, shell=True, cwd=cwd, capture_output=True, text=True)
    return p.returncode, round(time.time()-t,1), (p.stdout+p.stderr)[-1500:]
out={"python":sys.version.split()[0],"runs":[]}
rc,t,_=sh("git clone -q https://github.com/tobymao/sqlglot /kaggle/working/sqlglot_src"); out["clone_s"]=t
shas=sh("git log --first-parent --format=%H -n 40", "/kaggle/working/sqlglot_src")[2].split()
for i in (1,15,35):
    sha=shas[i]; d=f"/kaggle/working/w{i}"
    sh(f"git clone -q --no-local /kaggle/working/sqlglot_src {d} && git -C {d} checkout -q {sha}")
    sh(f"cd {d} && git branch -D main 2>/dev/null; git reflog expire --expire=now --all; git gc -q --prune=now")
    later=sh(f"git -C {d} log --all --format=%H | wc -l")[2].strip()
    rc_i,ti,lo=sh(f"python -m venv {d}/.v && {d}/.v/bin/pip -q install -e '{d}[dev]' || {d}/.v/bin/pip -q install -e {d} pytest")
    rc_t,tt,lt=sh(f"{d}/.v/bin/python -m pytest -q -x -p no:cacheprovider tests", d)
    out["runs"].append({"sha":sha,"commits_visible":later,"install_rc":rc_i,"install_s":ti,"tests_rc":rc_t,"tests_s":tt,"tail":lt[-400:]})
    print(json.dumps(out["runs"][-1])[:600], flush=True)
json.dump(out, open("/kaggle/working/t2_result.json","w"), indent=1)
