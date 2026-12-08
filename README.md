# Bench Your Repo

Turns a repo's merged pull requests into a private coding-agent benchmark, graded by the repo's own tests.
Status: pre-build. See the PRD for scope.

## Task prompts and review (P0-3)

1. `python -m bench.build_tasks MINER_RESULT.json REPO_CHECKOUT OUT_DIR --repo NAME` writes `tasks.jsonl` and `review.md`.
   Each prompt reads like an issue: title from the commit subject, plus the failing reproduction and error, with fix paths and test names removed.
2. In `review.md`, set every task's `Decision:` to `keep` or `drop`, editing a prompt if needed.
3. `python -m bench.review apply OUT_DIR/review.md OUT_DIR/tasks.jsonl OUT_DIR/approved.jsonl` leak-checks the edits and writes only the kept tasks.

The sqlglot run is in `tasks/sqlglot/` (see its `RESULT.md`).
