# Bench Your Repo

Turns a repo's merged pull requests into a private coding-agent benchmark, graded by the repo's own tests.
Status: pre-build. See the PRD for scope.

## Task prompts and review (P0-3)

1. `python -m bench.build_tasks MINER_RESULT.json REPO_CHECKOUT OUT_DIR --repo NAME` writes `tasks.jsonl` and `review.md`.
   Each prompt reads like an issue: title from the commit subject, plus the failing reproduction and error, with fix paths and test names removed.
2. Optional: `python -m bench.review build OUT_DIR/tasks.jsonl OUT_DIR/review.md OUT_DIR/recommendations.json` pre-fills each decision with a recommendation, a reason and any rewritten prompt.
3. A person confirms or changes every `Decision:` (`keep` or `drop`), edits prompts if needed, and writes their name on `Reviewed by:`.
4. `python -m bench.review apply OUT_DIR/review.md OUT_DIR/tasks.jsonl OUT_DIR/approved.jsonl` leak-checks the prompts and writes only the kept tasks. It refuses while `Reviewed by:` is blank.

The sqlglot run is in `tasks/sqlglot/` (see its `RESULT.md`).
