"""Refuse to commit anything that looks like a key. Used by CI and the pre-commit hook."""
import re, subprocess, sys
PATTERNS = [r"KAGGLE_KEY\s*=\s*\S{8,}", r"\"key\"\s*:\s*\"[0-9a-f]{20,}\"",
            r"sk-[A-Za-z0-9_-]{20,}", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}"]
files = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split()
hits = []
for f in files:
    if f == "scripts/check_secrets.py": continue
    try: text = open(f, errors="ignore").read()
    except (IsADirectoryError, FileNotFoundError): continue
    for p in PATTERNS:
        if re.search(p, text): hits.append((f, p))
if hits:
    print("Possible secret found:", hits); sys.exit(1)
print("no secrets found")
