# sqlglot runs, Dec 8 to 11, 2026

Every patch and every grade behind the blog post. 28 tasks (`tasks/sqlglot/approved.jsonl`), one attempt each.
`*_patches.jsonl` is what the model returned (from `generate.py`, or the Claude Code agent for Opus);
`*_graded.jsonl` is `python -m bench.grade_patches` on those patches with sqlglot's own tests.

| Arm | File | Fixed | Patch applied |
|---|---|---|---|
| Claude Opus 5.5, agent (Claude Code) | `opus_graded.jsonl` | 28 of 28 on the held-back tests; 27 of 28 on the whole suite (`opus_fullsuite_check.jsonl`) | 28 |
| Oracle control (the human fix) | `opus_graded.jsonl` | 28 | 28 |
| No-change control (empty patch) | `opus_graded.jsonl` | 0 | 0 |
| Qwen2.5-Coder 7B, finds the file itself | `qwen7b_graded.jsonl` | 0 of 23 graded (5 timed out, see `error` in the patches file) | 7 |
| Qwen2.5-Coder 7B, told the files | `qwen7b_told_graded.jsonl` | 0 | 12 |
| Qwen2.5-Coder 14B AWQ, finds the file itself | `qwen14b_graded.jsonl` | 0 | 9 |
| 7B base, told the place, L1 / L2 / L3 | `ladder/qwen7b_place_base_graded.jsonl` | 0 / 0 / 0 | 5 / 7 / 11 |
| 7B LoRA, told the place, L1 / L3 | `ladder/qwen7b_place_lora_graded.jsonl` | 1 / 0 | 20 / 13 |

- L1 = the bug report plus the code chunks the fix changes; L2 adds sqlglot's AGENTS.md; L3 adds 3 similar past fixes.
- `ladder/lora_train_log.json` is the training log; `ladder/adapter_config.json` the LoRA settings.
  The adapter weights (154 MB) are not in the repository.
- Training-set leakage report: `finetune/leakage.md`. The training set itself (25 MB) is rebuilt by
  `scripts/build_lora_data.py` from sqlglot's history.
- Content derived from sqlglot is under sqlglot's MIT licence; see `THIRD_PARTY_NOTICES.md`.
