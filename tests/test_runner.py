from bench.runner import extract_diff

def test_extract_diff():
    t = "Here:\n```diff\n--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n```\nDone"
    assert extract_diff(t).startswith("--- a/x.py")
    assert extract_diff("no diff here") == ""


def test_empty_patch_never_counts_as_applied(tmp_path):
    from bench.runner import apply_patch, sh
    sh("git init -q && echo a > x.py && git add -A && git -c user.name=b -c user.email=b@b commit -qm base", str(tmp_path))
    assert apply_patch(str(tmp_path), "") is False
    assert apply_patch(str(tmp_path), "Sorry, I cannot help.\n") is False
    good = "--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n"
    assert apply_patch(str(tmp_path), good) is True
    assert (tmp_path / "x.py").read_text() == "b\n"


def test_told_file_model_shows_fix_files_in_one_call(tmp_path, monkeypatch):
    import bench.runner as R
    R.sh("mkdir -p sqlglot && echo 'X = 1' > sqlglot/a.py && echo 'Y = 2' > sqlglot/b.py && git init -q && git add -A", str(tmp_path))
    seen = {}
    def fake_chat(url, model, messages, key, max_tokens):
        seen["prompt"] = messages[0]["content"]
        return {"text": "```diff\n--- a/sqlglot/a.py\n+++ b/sqlglot/a.py\n@@ -1 +1 @@\n-X = 1\n+X = 3\n```", "input_tokens": 9, "output_tokens": 4}
    monkeypatch.setattr(R, "chat", fake_chat)
    out = R.ToldFileModel("t", "http://x", "m").patch({"issue": "bug", "code_files": ["sqlglot/a.py"]}, str(tmp_path))
    assert out["calls"] == 1 and "--- sqlglot/a.py ---\nX = 1" in seen["prompt"] and "Y = 2" not in seen["prompt"]
    assert out["patch"].startswith("--- a/sqlglot/a.py")
