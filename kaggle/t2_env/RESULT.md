# Ticket 2 result (Kaggle CPU session, Dec 7, 2026)

| Parent commit | Commits visible after cut | Install | Full test suite | Result |
|---|---|---|---|---|
| f5175923 | 1 | 13 s | 180 s | 1,754 passed, 5 failed, 2 skipped |
| c4f748e0 | 1 | 7 s | 169 s | 1,738 passed, 5 failed, 2 skipped |
| 1f6b51a1 | 1 | 7 s | 170 s | 1,726 passed, 5 failed, 2 skipped |

- History cut works: each copy holds one commit, so later fixes are not visible.
- The same 5 optimizer tests fail at every commit (a duckdb version mismatch in Kaggle's image). The grader treats tests that already fail before the fix as excluded, not as breakage.
- The full suite takes about 3 minutes. The grader will run the held-back tests plus a fast subset per run, and the full suite once per task during validity checks.
