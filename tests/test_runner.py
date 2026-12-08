from bench.runner import extract_diff

def test_extract_diff():
    t = "Here:\n```diff\n--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n```\nDone"
    assert extract_diff(t).startswith("--- a/x.py")
    assert extract_diff("no diff here") == ""
