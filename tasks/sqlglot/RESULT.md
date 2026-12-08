# P0-3 result: issue-style prompts for the 29 usable sqlglot tasks (cloud container, Dec 8, 2026)

Built with `python -m bench.build_tasks kaggle/t4_miner/t4_result.json <sqlglot checkout> tasks/sqlglot --repo sqlglot`
(Python 3.13 venv with pytest, pytz, duckdb, python-dateutil and pandas; about 3 minutes).

| Check | Count |
|---|---|
| Tasks | 29 |
| Prompts with a reproduction and error from the failing held-back tests | 29 |
| Held-back tests with a captured failure | every one, in all 29 tasks |
| Prompts flagged by the leak check (fix paths, test names, diff lines) | 0 |

- Prompt length: median 874 characters, longest 1,530.
- Each prompt has a title and area from the commit subject, up to 3 failing cases (the test
  statement, or the subtest label when the failure is inside a shared helper), and the error.
  Unittest's +/- diff lines are left out.
- The reproductions show the expected output, as a good bug report would. That is a hint, not the
  fix location; the review step is where a person drops any task where it gives too much away.
- Not yet done: no one has reviewed `review.md`. Every task is `Decision: pending`, so
  `python -m bench.review apply` refuses to write `approved.jsonl` until each one is keep or drop.
