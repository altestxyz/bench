"""How often the context shown to the open model contains the lines the human fix changes.

    python scripts/check_context_coverage.py   (needs ../sqlglot and a worktree at /tmp/lora-wt)
"""
import json,subprocess,sys
sys.path.insert(0,'.'); sys.path.insert(0,'scripts')
import bench.retrieve as R
from build_lora_data import hunk_starts, git
t=[json.loads(l) for l in open('tasks/sqlglot/approved.jsonl')]
wt='/tmp/lora-wt'; res={}
data=[]
for x in t:
    subprocess.run(['git','-C',wt,'checkout','-q','-f','--detach',x['sha']+'^'],check=True)
    d=git('../sqlglot','show','--format=',x['sha'],'--',*x['code_files'])
    cs=R.chunks(wt)
    data.append((x,hunk_starts(d),cs,R.rank(cs,x['prompt'])))
for budget in (16000,24000,40000,60000):
    a=n=0
    for x,locs,cs,order in data:
        used=0;sel=set()
        for i in order:
            sz=len(cs[i]['text'])+60
            if used+sz>budget: continue
            sel.add(i);used+=sz
        hit=[any(i in sel for i,c in enumerate(cs) if c['path']==p and c['start']<=ln<=c['end']) for p,ln in locs]
        a+=all(hit);n+=any(hit)
    print(budget,'all',a,'any',n)
