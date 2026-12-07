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
    # history cut: export the tree at the parent commit into a fresh repo with one commit
    sh(f"mkdir -p {d} && git -C /kaggle/working/sqlglot_src archive {sha} | tar -x -C {d} && cd {d} && git init -q && git add -A && git -c user.name=b -c user.email=b@b commit -qm base")
    later=sh(f"git -C {d} rev-list --all --count")[2].strip()
    rc_i,ti,lo=sh(f"SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 pip -q install -e {d} pytest")
    rc_t,tt,lt=sh(f"python -m pytest -q -p no:cacheprovider tests", d)
    sh(f"pip -q uninstall -y sqlglot")
    out["runs"].append({"sha":sha,"commits_visible":later,"install_rc":rc_i,"install_s":ti,"tests_rc":rc_t,"tests_s":tt,"tail":lt[-400:]})
    print(json.dumps(out["runs"][-1])[:600], flush=True)
sh("rm -rf /kaggle/working/sqlglot_src /kaggle/working/w*")
json.dump(out, open("/kaggle/working/t2_result.json","w"), indent=1)
