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
