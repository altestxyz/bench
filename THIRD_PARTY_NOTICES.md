# Third-party content

## sqlglot

The benchmark tasks and run results are built from the history of
[sqlglot](https://github.com/tobymao/sqlglot), which is MIT-licensed. Files that contain
sqlglot content (commit subjects, test names, error output, code excerpts and diffs):

- `tasks_sqlglot.json` and `tasks/sqlglot/` (task prompts, review file, `fix_pool.jsonl`, `fix_locs.json`)
- `results/sqlglot-2026-12-11/` (model patches against sqlglot code)
- `kaggle/*/t*_result.json`
- `finetune/leakage.md`

That content stays under sqlglot's licence, reproduced here:

```
MIT License

Copyright (c) 2026 Toby Mao

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Models

No model weights are in this repository. The runs used
[Qwen2.5-Coder-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct) and
[Qwen2.5-Coder-14B-Instruct-AWQ](https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct-AWQ)
(Apache 2.0), downloaded at run time, and Claude Opus 5.5 through an API.
The LoRA adapter trained on Qwen2.5-Coder-7B-Instruct is not committed; if it is published,
it goes out as a release asset under the base model's Apache 2.0 licence.
