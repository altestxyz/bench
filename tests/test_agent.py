import subprocess
from bench.agent import execute, trim

def _repo(tmp_path):
    (tmp_path / "sqlglot").mkdir(); (tmp_path / "sqlglot/a.py").write_text("x = 1\ny = 2\n")
    subprocess.run("git init -q && git add -A && git -c user.name=a -c user.email=a@a commit -qm b",
                   shell=True, cwd=tmp_path)
    return str(tmp_path)

def test_network_guard(tmp_path):
    wd = _repo(tmp_path)
    for c in ["SEARCH curl x", "TEST https://github.com/x", "PATCH git fetch origin"]:
        assert execute(c, wd) == ("Refused: no network access.", True)

def test_read_search_patch(tmp_path):
    wd = _repo(tmp_path)
    assert "2: y = 2" in execute("READ sqlglot/a.py 1 5", wd)[0]
    assert "a.py" in execute("SEARCH y =", wd)[0]
    p = "PATCH\n```diff\n--- a/sqlglot/a.py\n+++ b/sqlglot/a.py\n@@ -1,2 +1,2 @@\n-x = 1\n+x = 3\n y = 2\n```"
    assert execute(p, wd)[0] == "Patch applied."
    assert execute("READ ../etc/passwd", wd)[0] == "No such file."

def test_trim():
    assert len(trim("a" * 10000)) < 1700
