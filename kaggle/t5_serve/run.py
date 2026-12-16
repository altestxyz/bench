"""One OpenAI-style client for every model (P0-6): the Kaggle proxy or a local vLLM server."""
import json, time, urllib.request

def chat(base_url: str, model: str, messages: list[dict], api_key: str = "none",
         max_tokens: int = 1024, temperature: float = 0.0, timeout: int = 300) -> dict:
    body = json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens,
                       "temperature": temperature}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {api_key}"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    u = d.get("usage") or {}
    return {"text": d["choices"][0]["message"]["content"],
            "input_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0),
            "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0),
            "seconds": round(time.time() - t, 2)}
import json, subprocess, time, urllib.request, os
W="/kaggle/working"; out={}
t=time.time(); subprocess.run("pip -q install vllm==0.35.0", shell=True); out["install_s"]=round(time.time()-t)
out["gpu"]=subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader",shell=True,capture_output=True,text=True).stdout.strip()
M="Qwen/Qwen2.5-Coder-7B-Instruct"
srv=subprocess.Popen(f"python -m vllm.entrypoints.openai.api_server --model {M} --dtype half --max-model-len 16384 --tensor-parallel-size 2 --port 8000", shell=True, stdout=open(f"{W}/vllm.log","w"), stderr=subprocess.STDOUT)
t=time.time(); up=False
while time.time()-t<1500:
    try: urllib.request.urlopen("http://localhost:8000/v1/models",timeout=5); up=True; break
    except Exception: time.sleep(10)
out["load_s"]=round(time.time()-t); out["up"]=up
if up:
    r=chat("http://localhost:8000/v1", M, [{"role":"user","content":"Write a Python function that reverses a string. Reply with code only."}], max_tokens=200)
    out["reply"]=r["text"][:300]; out["usage"]={k:r[k] for k in ("input_tokens","output_tokens","seconds")}
    rs=[chat("http://localhost:8000/v1", M, [{"role":"user","content":"Explain SQL GROUP BY in 300 words."}], max_tokens=400) for _ in range(3)]
    out["tok_per_s"]=round(sum(x["output_tokens"] for x in rs)/sum(x["seconds"] for x in rs),1)
else:
    out["log_tail"]=open(f"{W}/vllm.log").read()[-2000:]
srv.terminate(); json.dump(out, open(f"{W}/t5_result.json","w"), indent=1); print(out)
