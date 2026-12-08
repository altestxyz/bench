# Local development loop (no Kaggle, no model spend)

1. `tasks_sqlglot.json`: 29 tasks mined in ticket 4, with held-back tests and pass-to-pass tests.
2. `bench/runner.py`: prepare a history-cut copy, get a patch from a model, add the held-back tests, grade.
3. Two fake models check the pipeline itself:
   - Oracle (returns the human fix): 29 of 29 pass, about 9 s a task.
   - No-change (empty patch): 0 of 29 pass.
4. Kaggle is used only for runs that count (GPU models, frontier pilot), with the same code and config.
