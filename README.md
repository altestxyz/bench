# Bench Your Repo

Turns a repo's merged pull requests into a private coding-agent benchmark, graded by the repo's own tests.
Each task is a past bug fix: the model gets an issue-style bug report and the code as it was before the fix,
and a task counts as fixed only if the tests the human added with the fix (held back from the model) pass
and no test that passed before breaks.

The first run is on [sqlglot](https://github.com/tobymao/sqlglot): 28 bugs from December 2026, tried by
Qwen2.5-Coder 7B and 14B (base and LoRA-tuned) and by Claude Opus 5.5 as an agent.
Every patch and grade is in [`results/sqlglot-2026-12-11/`](results/sqlglot-2026-12-11/README.md).

## Safety: run it in a container or a throwaway VM

The runner applies patches **written by a model**, installs each copy of the target repo with
`pip install -e` into the **active Python environment**, and runs the repo's tests. That executes
model-written code with your user's permissions and network access. There is no sandbox:
the agent's "no network" guard only checks the agent's commands, not the code it writes.

Use a disposable container or VM with no credentials in it, and a fresh virtual environment.
Never run it on a machine that holds keys, tokens or data you care about.

## Requirements

- Python 3.11 or later (CI uses 3.11), git, GNU `patch`, `tar`.
- `pip install -r requirements-dev.txt` for the repo's own tests (the `bench` package uses only the standard library).
- `pip install -r requirements-grade.txt` to grade sqlglot tasks (sqlglot's test dependencies).
- Model runs: an OpenAI-style endpoint. `generate.py` serves open models with vLLM on a GPU
  (it was run on Kaggle, 2 x T4); fine-tuning needs `unsloth`, `trl` and `datasets` (see `kaggle/lora_train_eval/run.py`).

## Quick check

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
make secrets   # refuses anything that looks like a key
make test      # unit tests, no network, no model
```

`make report` and `make verify` rebuild and check a summary from a runs table
(`RUNS=path/to/runs_table.csv SUMMARY=path/to/summary.json`); with no table they say so and stop.

## The pipeline

1. **Mine tasks.** `kaggle/t4_miner/run.py` walks the last commits on main and keeps those that change
   library code and add tests that fail before the fix and pass after. Output: `kaggle/t4_miner/t4_result.json`,
   then `tasks_sqlglot.json` with pass-to-pass tests.
2. **Write the bug reports.**
   `python -m bench.build_tasks MINER_RESULT.json REPO_CHECKOUT OUT_DIR --repo NAME` writes `tasks.jsonl` and `review.md`.
   Each prompt reads like an issue: title from the commit subject, plus the failing reproduction and error,
   with fix paths and test names removed.
3. **Review them.** Optionally `python -m bench.review build OUT_DIR/tasks.jsonl OUT_DIR/review.md OUT_DIR/recommendations.json`
   pre-fills a recommendation per task. A person confirms each `Decision:` (`keep` or `drop`) and signs `Reviewed by:`.
   `python -m bench.review apply OUT_DIR/review.md OUT_DIR/tasks.jsonl OUT_DIR/approved.jsonl` leak-checks the prompts
   and writes the kept tasks; it refuses while `Reviewed by:` is blank. The sqlglot run is in `tasks/sqlglot/`.
4. **Collect patches.** `generate.py` asks each model for a patch and saves it to `$PILOT_OUT/patches.jsonl`
   without grading (Kaggle's notebook could not run sqlglot's tests reliably). Arms are set with `BENCH_ARMS`
   (`patch`, `told`, `place-L1`, `place-L2`, `place-L3`); see the docstring for every variable.
   The Kaggle launchers are in `kaggle/gen_*` and `kaggle/lora_train_eval`.
5. **Grade.** `python -m bench.grade_patches PATCHES.jsonl REPO_CHECKOUT OUT.jsonl [--controls]` replays each patch
   on a history-cut copy, adds the held-back tests, and runs them. `--controls` also grades the human fix
   (must pass) and an empty patch (must fail).

**Agent format.** `bench/agent.py` has a trimmed agent loop (SEARCH, READ, TEST, PATCH, DONE) for any
OpenAI-style endpoint. The Opus 5.5 results were produced differently: by Claude Code working on the same
history-cut copies, with its patches saved and graded by step 5.

**Fine-tuning.** `scripts/build_lora_data.py` builds the training set from the repo's history before the test window,
dropping AI-tagged commits and anything near a test task, and writes a leakage report
([`finetune/leakage.md`](finetune/leakage.md) for the sqlglot run). `scripts/train_lora.py` is the QLoRA trainer
(settings fixed in advance). The adapter weights are not in the repository.

`LOCAL_DEV.md` describes the zero-cost loop with an oracle model and a no-change model.

## Known limits (TODO)

The method is general, but this code is still wired to sqlglot:

- `generate.py` clones `tobymao/sqlglot` and reads `tasks/sqlglot/approved.jsonl`.
- `bench/grade_patches.py` reads `tasks/sqlglot/approved.jsonl` and `tasks_sqlglot.json`.
- `bench/runner.py` lists files under `sqlglot/`, uninstalls the `sqlglot` package after each task,
  and reads `tasks/sqlglot/fix_locs.json` and `fix_pool.jsonl` for the L1 to L3 arms.
- `bench/agent.py` searches only `sqlglot/`; `bench/retrieve.py` defaults to it.
- `scripts/build_lora_data.py` treats `sqlglot/` as the library and `tests/` as the tests;
  `scripts/check_context_coverage.py` expects `../sqlglot` and `/tmp/lora-wt`.
- The Kaggle notebooks in `kaggle/t2_env` to `kaggle/t5_serve` are the one-off runs behind each ticket's
  `RESULT.md`, kept as a record; they clone sqlglot's current main.

To use another repo today, replace those names (a package directory, a task folder and a clone URL).

## Licence

MIT, see [`LICENSE`](LICENSE). Task files and results contain content from sqlglot (MIT);
see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
