# Ticket 3 result (Kaggle CPU, Dec 7, 2026)

On the first 5 recent sqlglot fix commits that change both code and tests, all 5 behaved as a task should:
the held-back tests failed at the parent commit and passed with the human fix, with nothing else broken.

| Commit | Held-back tests | Seconds to grade (before and after) |
|---|---|---|
| c8f86a3919 | 1 | 5.9 |
| 3bf93e9181 | 1 | 4.1 |
| f33d7b6d88 | 3 | 7.5 |
| f517592352 | 1 | 6.1 |
| 647920df8d | 5 | 76.2 |

Grading only the touched test files takes seconds, not the 3 minutes of the full suite.
