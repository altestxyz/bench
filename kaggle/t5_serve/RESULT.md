# Ticket 5 result: Qwen2.5-Coder 7B served on Kaggle (Dec 8, 2026)

- Hardware: 2 x Tesla T4 (15 GB each), tensor-parallel 2, fp16, 16K context.
- Setup cost per session: about 5 minutes to install vLLM, 5 minutes to load the model. Batch runs so this is paid once per session.
- Speed: about 28 output tokens a second on one request at a time.
- Answers through the same OpenAI-style client (`bench/client.py`) as the Kaggle proxy.
