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
- Dec 8 review round 1: Claude Opus kept all 29 and hand-rewrote 7 prompts. An independent
  Sonnet review found that too lenient: many prompts showed only 3 failing cases or runner-shortened
  strings, so hidden checks were unspecified, and one hand rewrite had "now" and "expected" swapped.
- Fix (generator, not hand edits): each prompt now has a "checks that must pass" section with every
  test statement the commit added or changed (plus the setup variables and comments they rely on),
  full strings instead of `[85 chars]`, and "Now / Expected" labels where the test source shows which
  is which. Median prompt is now 2,175 characters, longest 9,580. Leak check: 0 hits.
- Review round 2 (Sonnet and Opus, independently): no factual errors, all held-back tests fail at
  the parent and pass at the fix. Both drop `1ff6e96406` (12 per-dialect type values to fit).
  Recommendation in `recommendations.json`: keep 28, drop 1.
- Signed off by Al on Dec 8: `approved.jsonl` has the 28 kept tasks.
- Proof re-run in a clean container (`verify.json`): for all 29 tasks, every held-back test fails
  at the parent commit and passes with the real fix, and the leak check finds nothing in any prompt.
- Grader fix found while proving it: pytest 9 reports a unittest test with failing subtests as
  PASSED plus `SUBFAILED[...]` lines. `parse()` ignored those, so a partial fix could have been
  graded as a pass on 12 of these tasks. It now fails the test when any subtest fails.
- Known gaps: fixture-driven tests (`tests/fixtures/*.sql`) are not held back or shown (affects
  `0c6ca32315` and `b08c2e47d7`, where part of the fix goes ungraded). 15 failing examples still say
  "Got one of these, the test wants the other" when the string appears in the test as both input and
  output; the checks section pins the answer anyway.
