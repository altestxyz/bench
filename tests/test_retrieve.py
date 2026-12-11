import tempfile, unittest
from pathlib import Path
from bench.retrieve import context, tokens


class RetrieveTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        Path(self.d, "sqlglot").mkdir()
        Path(self.d, "sqlglot/a.py").write_text("".join(f"x{i} = {i}\n" for i in range(200)))
        Path(self.d, "sqlglot/b.py").write_text("def parse_quantile_tdigest():\n    return 1\n")

    def test_tokens_split_snake_and_camel(self):
        self.assertIn("quantile", tokens("parse_quantileTDigest"))
        self.assertIn("parse", tokens("parse_quantileTDigest"))

    def test_ranks_matching_chunk_first_within_budget(self):
        out = context(self.d, "quantile tdigest is not parsed", budget=200)
        self.assertIn("sqlglot/b.py (lines 1-2)", out)
        self.assertNotIn("sqlglot/a.py", out)

    def test_must_include_wins_over_ranking(self):
        out = context(self.d, "quantile tdigest", budget=200, must=[("sqlglot/a.py", 130)])
        self.assertIn("sqlglot/a.py (lines 121-180)", out)


if __name__ == "__main__":
    unittest.main()


class SimilarFixesTest(unittest.TestCase):
    def test_picks_the_closest_past_fix(self):
        from bench.runner import similar_fixes
        pool = [{"subject": "fix(duckdb): parse STRUCT_PACK", "title": "Parse STRUCT_PACK", "checks": "", "diff": "+a"},
                {"subject": "fix(clickhouse): quantileTDigest", "title": "QuantileTDigest", "checks": "", "diff": "+b"}]
        out = similar_fixes("clickhouse quantile tdigest is wrong", pool, k=1)
        self.assertIn("QuantileTDigest", out)
        self.assertNotIn("STRUCT_PACK", out)
