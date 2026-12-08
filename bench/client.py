"""One OpenAI-style client for every model (P0-6): the Kaggle proxy or a local vLLM server."""
from __future__ import annotations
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
