"""One OpenAI-style client for every model (P0-6): the Kaggle proxy or a local vLLM / llama.cpp server.

Handles provider quirks seen on the Kaggle proxy (from blogs 1 and 2): some models want
max_completion_tokens instead of max_tokens, some reject temperature. A reply cut off by the
length limit is retried once with a larger limit (thinking tokens count against it).
Every call is appended to TRANSCRIPT (private, never published) so failures can be read.
"""
from __future__ import annotations
import json, os, time, urllib.error, urllib.request

_QUIRKS: dict[str, set] = {}
TRANSCRIPT = os.environ.get("BENCH_TRANSCRIPT")


def _post(url, body, api_key, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def chat(base_url: str, model: str, messages: list[dict], api_key: str = "none",
         max_tokens: int = 8192, temperature: float | None = 0.0, timeout: int = 600) -> dict:
    url = base_url.rstrip("/") + "/chat/completions"
    q = _QUIRKS.setdefault(model, set())
    t = time.time()
    for _ in range(4):
        body = {"model": model, "messages": messages}
        body["max_completion_tokens" if "mct" in q else "max_tokens"] = max_tokens
        if temperature is not None and "no_temp" not in q:
            body["temperature"] = temperature
        try:
            d = _post(url, body, api_key, timeout)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:800]
            if e.code == 400 and "max_completion_tokens" in msg and "mct" not in q:
                q.add("mct"); continue
            if e.code == 400 and "temperature" in msg and "no_temp" not in q:
                q.add("no_temp"); continue
            if e.code == 400 and "mct" not in q and "no_temp" not in q:
                q.update({"mct", "no_temp"}); continue  # unknown 400: try the reasoning-model settings once
            raise RuntimeError(f"HTTP {e.code} from proxy for {model}: {msg}") from None
        ch = d["choices"][0]
        if ch.get("finish_reason") == "length" and max_tokens < 32000 and "localhost" not in url:  # local context is too small
            max_tokens = 32000; continue
        break
    u = d.get("usage") or {}
    text = ch["message"].get("content") or ""
    out = {"text": text,
           "input_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0),
           "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0),
           "finish_reason": ch.get("finish_reason"), "seconds": round(time.time() - t, 2)}
    if TRANSCRIPT:
        with open(TRANSCRIPT, "a") as f:
            f.write(json.dumps({"model": model, "messages": messages[-2:], "reply": text[:6000],
                                "finish_reason": out["finish_reason"]}) + "\n")
    return out
