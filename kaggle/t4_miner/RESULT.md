# Ticket 4 result: task yield on the last 50 sqlglot commits (Kaggle CPU, Dec 7, 2026)

| Outcome | Count |
|---|---|
| Usable task: held-back tests fail before the fix and pass after, on all 3 repeats, nothing broken | 29 |
| Not a candidate: no test change or no code change | 20 |
| Fix broke a previously passing test | 1 |

- Yield: 29 of 50 commits (58%). Sizes: 11 S, 13 M, 5 L.
- No usable task's commit subject leaks a fix path or test name.
- The 50 commits span Dec 1 to Dec 4, 2026. At this pace, 180 tasks need about 310 commits, a few weeks of history, all after the frontier models' training cutoffs. One repo is enough; fsspec is not needed.
- Run time: 35 minutes for 50 commits with 3 repeats each.
- Not yet done: prompts are commit subjects only; the issue-style prompt and the review file (P0-3) come next.
