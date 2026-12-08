# Task review: sqlglot (29 tasks)

**What this is.** Each section below is one test task for a coding agent, made from a real
fix in the repo's history. The agent sees only the text in the grey box (the "prompt"), then has to fix the
library so the hidden tests pass. A bad prompt makes a bad test, so each one needs a check.

**What Claude did.** It checked every prompt against the real tests and filled in a recommendation:
`Decision: keep` or `Decision: drop`, with the reason just above it. Any prompt it rewrote
says so in the reason.

**What you do.**
1. Skim the reasons. Change any `Decision:` you disagree with to `keep` or `drop`.
2. Optional: edit any prompt inside its box.
3. Put your name after `Reviewed by:` below. Until you do, the tasks can't be used.
4. Run `python -m bench.review apply review.md tasks.jsonl approved.jsonl` in this folder
   (or ask Claude to). It re-checks every prompt for leaks and writes the approved list.

**Drop a task if** the prompt gives away where or how to fix it, it's too vague to act on,
or the example looks wrong.

**Recommendations:** 1 drop, 28 keep.

Reviewed by: Al (approved in the project thread, Dec 8 2026)

---

## sqlglot-c8f86a3919

- Commit: `c8f86a3919` 2026-12-04: fix(lineage): resolve columns inside parenthesized queries (#9504)
- Size: M · 29 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Resolve columns inside parenthesized queries

Type: bug report. Area: lineage.

These checks fail on the current code:

Case: `(sql='(SELECT a FROM t)')`

```python
self.assertIsInstance(leaf.expression, sqlglot.exp.Table)
```

Result:

```
AssertionError: Placeholder() is not an instance of <class 'sqlglot.expressions.query.Table'>
```

Case: `(sql='((SELECT a FROM t)) ORDER BY (SELECT MAX(b) FROM u)')`

```python
self.assertEqual([leaf.name for leaf in leaves], expected)
```

Result:

```
AssertionError: Lists differ: ['u.b'] != ['t.a']
```

Case: `(sql='CREATE VIEW v AS (WITH c AS (SELECT a FROM t) SELECT a FROM c)')`

```python
self.assertEqual([leaf.name for leaf in leaves], expected)
```

Result:

```
AssertionError: Lists differ: ['c.a'] != ['t.a']
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
schema = {"t": {"a": "INT"}, "u": {"b": "INT"}}
for sql, expected in (
    ("(SELECT a FROM t)", ["t.a"]),
    ("((SELECT a FROM t)) ORDER BY (SELECT MAX(b) FROM u)", ["t.a"]),
    ("CREATE VIEW v AS (WITH c AS (SELECT a FROM t) SELECT a FROM c)", ["t.a"]),
    ("CREATE VIEW v AS ((SELECT a FROM t) UNION ALL (SELECT b FROM u))", ["t.a", "u.b"]),
):
    with self.subTest(sql=sql):
        node = lineage("a", sql, schema=schema)
        leaves = [n for n in node.walk() if not n.downstream]
        self.assertEqual([leaf.name for leaf in leaves], expected)
        for leaf in leaves:
            self.assertIsInstance(leaf.expression, sqlglot.exp.Table)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-3bf93e9181

- Commit: `3bf93e9181` 2026-12-04: fix(doris): generate CURRENT_CATALOG with parentheses
- Size: S · 9 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Generate CURRENT_CATALOG with parentheses

Type: bug report. Area: doris.

This check fails on the current code:

```python
self.validate_identity("SELECT CURRENT_CATALOG()")
```

Result:

```
Now:      SELECT CURRENT_CATALOG
Expected: SELECT CURRENT_CATALOG()
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("SELECT CURRENT_CATALOG()")
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-f33d7b6d88

- Commit: `f33d7b6d88` 2026-12-04: fix(doris): preserve TIMESTAMPTZ and its precision
- Size: S · 9 code lines in 1 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve TIMESTAMPTZ and its precision

Type: bug report. Area: doris.

These checks fail on the current code:

Case: `[CAST(a AS TIMESTAMPTZ) -> doris]`

```python
self.assertEqual(
    expression.sql(
        write_dialect,
        unsupported_level=ErrorLevel.IGNORE,
        pretty=pretty,
        identify=identify,
    ),
    write_sql,
)
```

Result:

```
Got one of these, the test wants the other:
  CAST(a AS DATETIME)
  CAST(a AS TIMESTAMPTZ)
```

Case: `[TIME_STR_TO_TIME('2020-01-01 12:13:14-08:00', 'America/Los_Angeles') -> doris]`

```python
self.assertEqual(
    expression.sql(
        write_dialect,
        unsupported_level=ErrorLevel.IGNORE,
        pretty=pretty,
        identify=identify,
    ),
    write_sql,
)
```

Result:

```
Now:      CAST('2020-01-01 12:13:14-08:00' AS DATETIME)
Expected: CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)
```

Case: `[TIME_STR_TO_TIME(col, 'America/Los_Angeles') -> doris]`

```python
self.assertEqual(
    expression.sql(
        write_dialect,
        unsupported_level=ErrorLevel.IGNORE,
        pretty=pretty,
        identify=identify,
    ),
    write_sql,
)
```

Result:

```
Now:      CAST(col AS DATETIME)
Expected: CAST(col AS TIMESTAMPTZ)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_all(
    "CAST(a AS TIMESTAMPTZ)",
    write={
        "starrocks": "TIMESTAMP(a)",
        "redshift": "CAST(a AS TIMESTAMP WITH TIME ZONE)",
        "doris": "CAST(a AS TIMESTAMPTZ)",
        "mysql": "TIMESTAMP(a)",
    },
)
self.validate_all(
    "TIME_STR_TO_TIME('2020-01-01 12:13:14-08:00', 'America/Los_Angeles')",
    write={
        "bigquery": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP)",
        "databricks": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP)",
        "duckdb": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)",
        "tsql": "CAST('2020-01-01 12:13:14-08:00' AS DATETIMEOFFSET) AT TIME ZONE 'UTC'",
        "mysql": "TIMESTAMP('2020-01-01 12:13:14-08:00')",
        "postgres": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)",
        "redshift": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP WITH TIME ZONE)",
        "snowflake": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)",
        "spark": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP)",
        "trino": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP WITH TIME ZONE)",
        "clickhouse": "CAST('2020-01-01 12:13:14' AS DateTime64(6, 'America/Los_Angeles'))",
        "drill": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP)",
        "hive": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP)",
        "presto": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMP WITH TIME ZONE)",
        "sqlite": "'2020-01-01 12:13:14-08:00'",
        "doris": "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)",
    },
)
self.validate_all(
    "TIME_STR_TO_TIME(col, 'America/Los_Angeles')",
    write={
        "bigquery": "CAST(col AS TIMESTAMP)",
        "databricks": "CAST(col AS TIMESTAMP)",
        "duckdb": "CAST(col AS TIMESTAMPTZ)",
        "tsql": "CAST(col AS DATETIMEOFFSET) AT TIME ZONE 'UTC'",
        "mysql": "TIMESTAMP(col)",
        "postgres": "CAST(col AS TIMESTAMPTZ)",
        "redshift": "CAST(col AS TIMESTAMP WITH TIME ZONE)",
        "snowflake": "CAST(col AS TIMESTAMPTZ)",
        "spark": "CAST(col AS TIMESTAMP)",
        "trino": "CAST(col AS TIMESTAMP WITH TIME ZONE)",
        "clickhouse": "CAST(col AS DateTime64(6, 'America/Los_Angeles'))",
        "drill": "CAST(col AS TIMESTAMP)",
        "hive": "CAST(col AS TIMESTAMP)",
        "presto": "CAST(col AS TIMESTAMP WITH TIME ZONE)",
        "sqlite": "col",
        "doris": "CAST(col AS TIMESTAMPTZ)",
    },
)
sql = "CREATE TABLE t (ts TIMESTAMPTZ, ts0 TIMESTAMPTZ(0), ts6 TIMESTAMPTZ(6))"
self.validate_all(
    sql,
    write={
        "doris": sql,
        "doris, version=4.0.3": sql,
        "doris, version=4.0.2": "CREATE TABLE t (ts DATETIME, ts0 DATETIME(0), ts6 DATETIME(6))",
        "doris, version=3.1": UnsupportedError,
    },
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-f517592352

- Commit: `f517592352` 2026-12-04: fix(exasol): recognize ^= as a not-equal operator
- Size: S · 1 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Trivial (1 line) but fully specified; a useful easy task.

Decision: keep

~~~~text
# Recognize ^= as a not-equal operator

Type: bug report. Area: exasol.

This check fails on the current code:

```python
self.validate_identity("SELECT 1 ^= 0, 1^=1", "SELECT 1 <> 0, 1 <> 1")
```

Result:

```
sqlglot.errors.ParseError: Required keyword: 'expression' missing for <class 'sqlglot.expressions.core.BitwiseXor'>. Line 1, Col: 11.
SELECT 1 ^= 0, 1^=1
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("SELECT 1 ^= 0, 1^=1", "SELECT 1 <> 0, 1 <> 1")
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-647920df8d

- Commit: `647920df8d` 2026-12-04: fix(bigquery): give a FROM-less SELECT a single-row source (#9501)
- Size: M · 22 code lines in 1 file(s)
- Held-back tests: 5 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: The checks used to be cut off; now shown in full. Sonnet notes the rule for adding FROM (SELECT 1) is fiddly but fully pinned.

Decision: keep

~~~~text
# Give a FROM-less SELECT a single-row source

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[SELECT ARRAY_AGG(x ORDER BY x) -> bigquery]`

Result:

```
Got one of these, the test wants the other:
  SELECT ARRAY_AGG(x ORDER BY x)
  SELECT ARRAY_AGG(x ORDER BY x) FROM (SELECT 1)
```

Case: `[SELECT ARRAY_AGG(DISTINCT x ORDER BY x) -> bigquery]`

Result:

```
Got one of these, the test wants the other:
  SELECT ARRAY_AGG(DISTINCT x ORDER BY x)
  SELECT ARRAY_AGG(DISTINCT x ORDER BY x) FROM (SELECT 1)
```

Case: `[SELECT ARRAY_AGG(x ORDER BY col1 ASC, col2 DESC) -> bigquery]`

Result:

```
Got one of these, the test wants the other:
  SELECT ARRAY_AGG(x ORDER BY col1 ASC, col2 DESC)
  SELECT ARRAY_AGG(x ORDER BY col1 ASC, col2 DESC) FROM (SELECT 1)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for distinct in ("", "DISTINCT "):
    self.validate_all(
        f"SELECT ARRAY_AGG({distinct}x ORDER BY x)",
        write={
            "bigquery": f"SELECT ARRAY_AGG({distinct}x ORDER BY x) FROM (SELECT 1)",
            "snowflake": f"SELECT ARRAY_AGG({distinct}x) WITHIN GROUP (ORDER BY x NULLS FIRST)",
        },
    )
for nulls in ("", " IGNORE NULLS", " RESPECT NULLS"):
    self.validate_all(
        f"SELECT ARRAY_AGG(x{nulls} ORDER BY col1 ASC, col2 DESC)",
        write={
            "bigquery": f"SELECT ARRAY_AGG(x{nulls} ORDER BY col1 ASC, col2 DESC) FROM (SELECT 1)",
            "snowflake": "SELECT ARRAY_AGG(x) WITHIN GROUP (ORDER BY col1 ASC NULLS FIRST, col2 DESC NULLS LAST)",
        },
    )
self.validate_identity(
    "SELECT x, 1 AS y GROUP BY 1 ORDER BY 1",
    "SELECT x, 1 AS y FROM (SELECT 1) GROUP BY 1 ORDER BY 1",
)
self.validate_identity(
    "SELECT DISTINCT AS STRUCT 1 AS a, 2 AS b",
    "SELECT DISTINCT AS STRUCT 1 AS a, 2 AS b FROM (SELECT 1)",
)
self.validate_identity(
    "SELECT COUNT(x RESPECT NULLS)", "SELECT COUNT(x RESPECT NULLS) FROM (SELECT 1)"
)
self.validate_identity(
    "SELECT LAST_VALUE(x IGNORE NULLS) OVER y AS x",
    "SELECT LAST_VALUE(x IGNORE NULLS) OVER y AS x FROM (SELECT 1)",
)
self.validate_all(
    "SELECT SUM(x IGNORE NULLS) AS x FROM (SELECT 1)",
    read={
        "bigquery": "SELECT SUM(x IGNORE NULLS) AS x",
        "duckdb": "SELECT SUM(x IGNORE NULLS) AS x",
        "spark": "SELECT SUM(x) IGNORE NULLS AS x",
        "snowflake": "SELECT SUM(x) IGNORE NULLS AS x",
    },
    write={
        "bigquery": "SELECT SUM(x IGNORE NULLS) AS x FROM (SELECT 1)",
        "duckdb": "SELECT SUM(x) AS x FROM (SELECT 1)",
        "postgres": UnsupportedError,
        "spark": "SELECT SUM(x) IGNORE NULLS AS x FROM (SELECT 1)",
        "snowflake": "SELECT SUM(x) IGNORE NULLS AS x FROM (SELECT 1)",
    },
)
self.validate_all(
    "SELECT SUM(x RESPECT NULLS) AS x FROM (SELECT 1)",
    read={
        "bigquery": "SELECT SUM(x RESPECT NULLS) AS x",
        "spark": "SELECT SUM(x) RESPECT NULLS AS x",
        "snowflake": "SELECT SUM(x) RESPECT NULLS AS x",
    },
    write={
        "bigquery": "SELECT SUM(x RESPECT NULLS) AS x FROM (SELECT 1)",
        "duckdb": "SELECT SUM(x) AS x FROM (SELECT 1)",
        "postgres": UnsupportedError,
        "spark": "SELECT SUM(x) RESPECT NULLS AS x FROM (SELECT 1)",
        "snowflake": "SELECT SUM(x) RESPECT NULLS AS x FROM (SELECT 1)",
    },
)
self.validate_all(
    "SELECT PERCENTILE_CONT(x, 0.5 RESPECT NULLS) OVER () FROM (SELECT 1)",
    write={
        "bigquery": "SELECT PERCENTILE_CONT(x, 0.5 RESPECT NULLS) OVER () FROM (SELECT 1)",
        "duckdb": "SELECT QUANTILE_CONT(x, 0.5) OVER () FROM (SELECT 1)",
        "spark": "SELECT PERCENTILE_CONT(x, 0.5) RESPECT NULLS OVER () FROM (SELECT 1)",
    },
)
self.validate_all(
    "SELECT ARRAY_AGG(DISTINCT x IGNORE NULLS ORDER BY x LIMIT 10) AS x FROM (SELECT 1)",
    write={
        "bigquery": "SELECT ARRAY_AGG(DISTINCT x IGNORE NULLS ORDER BY x LIMIT 10) AS x FROM (SELECT 1)",
        "duckdb": UnsupportedError,
        "spark": "SELECT COLLECT_LIST(DISTINCT x ORDER BY x LIMIT 10) IGNORE NULLS AS x FROM (SELECT 1)",
    },
)
self.validate_all(
    "SELECT ARRAY_AGG(x IGNORE NULLS) AS x FROM (SELECT 1)",
    write={
        "bigquery": "SELECT ARRAY_AGG(x IGNORE NULLS) AS x FROM (SELECT 1)",
        "duckdb": "SELECT ARRAY_AGG(x) FILTER(WHERE x IS NOT NULL) AS x FROM (SELECT 1)",
    },
)
self.validate_all(
    "SELECT ARRAY_AGG(DISTINCT x IGNORE NULLS ORDER BY x) AS x FROM (SELECT 1)",
    write={
        "bigquery": "SELECT ARRAY_AGG(DISTINCT x IGNORE NULLS ORDER BY x) AS x FROM (SELECT 1)",
        "duckdb": "SELECT ARRAY_AGG(DISTINCT x ORDER BY x NULLS FIRST) FILTER(WHERE x IS NOT NULL) AS x FROM (SELECT 1)",
        "spark": "SELECT COLLECT_LIST(DISTINCT x) IGNORE NULLS AS x FROM (SELECT 1)",
    },
)
self.validate_all(
    "SELECT COUNTIF(x) FROM (SELECT 1)",
    read={
        "clickhouse": "SELECT countIf(x)",
        "duckdb": "SELECT COUNT_IF(x)",
    },
    write={
        "bigquery": "SELECT COUNTIF(x) FROM (SELECT 1)",
        "clickhouse": "SELECT countIf(x) FROM (SELECT 1)",
        "duckdb": "SELECT COUNT_IF(x) FROM (SELECT 1)",
    },
)
jdbc_key_query = "SELECT CAST(NULL AS VARCHAR) AS TABLE_CAT WHERE FALSE"
self.validate_all(
    "SELECT CAST(NULL AS STRING) AS TABLE_CAT FROM (SELECT 1) WHERE FALSE",
    read={
        "postgres": jdbc_key_query,
        "trino": jdbc_key_query,
    },
)
self.validate_all(
    jdbc_key_query,
    write={
        "bigquery": "SELECT CAST(NULL AS STRING) AS TABLE_CAT FROM (SELECT 1) WHERE FALSE",
        "duckdb": "SELECT CAST(NULL AS TEXT) AS TABLE_CAT WHERE FALSE",
        "postgres": jdbc_key_query,
    },
)
for source, target in (
    ("SELECT 1 WHERE TRUE", "SELECT 1 FROM (SELECT 1) WHERE TRUE"),
    ("SELECT 1 GROUP BY 1", "SELECT 1 FROM (SELECT 1) GROUP BY 1"),
    (
        "SELECT COUNT(*) HAVING COUNT(*) > 0",
        "SELECT COUNT(*) FROM (SELECT 1) HAVING COUNT(*) > 0",
    ),
    (
        "SELECT 1 QUALIFY ROW_NUMBER() OVER () = 1",
        "SELECT 1 FROM (SELECT 1) QUALIFY ROW_NUMBER() OVER () = 1",
    ),
    ("SELECT 1 ORDER BY 1", "SELECT 1 FROM (SELECT 1) ORDER BY 1"),
    ("SELECT DISTINCT 1", "SELECT DISTINCT 1 FROM (SELECT 1)"),
    ("SELECT COUNT(*)", "SELECT COUNT(*) FROM (SELECT 1)"),
    ("SELECT ROW_NUMBER() OVER ()", "SELECT ROW_NUMBER() OVER () FROM (SELECT 1)"),
    ("SELECT 1 WINDOW w AS ()", "SELECT 1 FROM (SELECT 1) WINDOW w AS ()"),
    ("SELECT 1 AS x ORDER BY x", "SELECT 1 AS x FROM (SELECT 1) ORDER BY x"),
    ("SELECT 1 AS x ORDER BY X", "SELECT 1 AS x FROM (SELECT 1) ORDER BY X"),
    ("SELECT 1 AS x GROUP BY x", "SELECT 1 AS x FROM (SELECT 1) GROUP BY x"),
    (
        "SELECT COUNT(1) AS c ORDER BY c",
        "SELECT COUNT(1) AS c FROM (SELECT 1) ORDER BY c",
    ),
    (
        "SELECT ROW_NUMBER() OVER () AS rn QUALIFY rn = 1",
        "SELECT ROW_NUMBER() OVER () AS rn FROM (SELECT 1) QUALIFY rn = 1",
    ),
    (
        "SELECT 1 AS x GROUP BY x ORDER BY ARRAY_LENGTH(ARRAY_AGG(x ORDER BY x))",
        "SELECT 1 AS x FROM (SELECT 1) GROUP BY x ORDER BY ARRAY_LENGTH(ARRAY_AGG(x ORDER BY x))",
    ),
    (
        "WITH cte AS (SELECT COUNT(*) AS c) SELECT * FROM cte",
        "WITH cte AS (SELECT COUNT(*) AS c FROM (SELECT 1)) SELECT * FROM cte",
    ),
    (
        "SELECT COUNT(*) UNION ALL SELECT 1",
        "SELECT COUNT(*) FROM (SELECT 1) UNION ALL SELECT 1",
    ),
):
    with self.subTest(source=source):
        self.validate_all(target, read={"": source})
for sql in (
    "SELECT 1",
    "SELECT 1 LIMIT 1",
    "SELECT 1 FROM t WHERE TRUE",
):
    with self.subTest(sql=sql):
        self.validate_identity(sql)
self.validate_all(
    "SELECT 1 AS x FROM (SELECT 1) ORDER BY x NULLS LAST",
    read={"trino": "SELECT 1 AS x ORDER BY x"},
)
self.validate_all(
    "SELECT (SELECT t.x FROM (SELECT 1) WHERE t.x > 0) FROM t",
    read={"trino": "SELECT (SELECT t.x WHERE t.x > 0) FROM t"},
)
self.validate_all(
    "SELECT (SELECT SUM(t.x) FROM (SELECT 1)) FROM t",
    read={"trino": "SELECT (SELECT SUM(t.x)) FROM t"},
)
self.validate_all(
    "SELECT SUM(X) OVER (ORDER BY x)",
    write={
        "bigquery": "SELECT SUM(X) OVER (ORDER BY x) FROM (SELECT 1)",
        "duckdb": "SELECT SUM(X) OVER (ORDER BY x)",
        "mysql": "SELECT SUM(X) OVER (ORDER BY CASE WHEN x IS NULL THEN 1 ELSE 0 END, x)",
    },
)
self.validate_all(
    "SELECT SUM(X) OVER (ORDER BY x RANGE BETWEEN 1 PRECEDING AND CURRENT ROW)",
    write={
        "bigquery": "SELECT SUM(X) OVER (ORDER BY x RANGE BETWEEN 1 PRECEDING AND CURRENT ROW) FROM (SELECT 1)",
        "duckdb": "SELECT SUM(X) OVER (ORDER BY x RANGE BETWEEN 1 PRECEDING AND CURRENT ROW)",
        "mysql": "SELECT SUM(X) OVER (ORDER BY x RANGE BETWEEN 1 PRECEDING AND CURRENT ROW)",
    },
)
self.validate_all(
    "SELECT COUNT_IF(x)",
    write={
        "duckdb": "SELECT COUNT_IF(x)",
        "bigquery": "SELECT COUNTIF(x) FROM (SELECT 1)",
    },
)
# https://github.com/tobymao/sqlglot/issues/7438
for dialect in (None, "sqlite", "postgres", "mysql", "duckdb", "bigquery"):
    sql = "SELECT 1 WINDOW a AS (PARTITION BY x)"
    expected = (
        "SELECT 1 FROM (SELECT 1) WINDOW a AS (PARTITION BY x)"
        if dialect == "bigquery"
        else sql
    )
    self.assertEqual(parse_one(sql, dialect=dialect).sql(dialect=dialect), expected)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-8883188b8e

- Commit: `8883188b8e` 2026-12-04: fix(bigquery): diff TIMESTAMPs through DATETIME for WEEK and longer units (#9482)
- Size: L · 80 code lines in 1 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Large, but every cast and error message is now shown.

Decision: keep

~~~~text
# Diff TIMESTAMPs through DATETIME for WEEK and longer units

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[WEEK]`

```python
self.validate_identity(
    f"SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), {unit})",
    f"SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), {unit})",
)
```

Result:

```
Got one of these, the test wants the other:
  SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), WEEK)
  SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), WEEK)
```

Case: `[WEEK(MONDAY)]`

```python
self.validate_identity(
    f"SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), {unit})",
    f"SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), {unit})",
)
```

Result:

```
Got one of these, the test wants the other:
  SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), WEEK(MONDAY))
  SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), WEEK(MONDAY))
```

Case: `[ISOWEEK]`

```python
self.validate_identity(
    f"SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), {unit})",
    f"SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), {unit})",
)
```

Result:

```
Got one of these, the test wants the other:
  SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), ISOWEEK)
  SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), ISOWEEK)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
# DATE_DIFF only takes DATE or DATETIME operands for units longer than DAY
for unit in ("WEEK", "WEEK(MONDAY)", "ISOWEEK", "MONTH", "QUARTER", "YEAR", "ISOYEAR"):
    with self.subTest(unit):
        self.validate_identity(
            f"SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), {unit})",
            f"SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(TIMESTAMP_SECONDS(t) AS DATETIME), {unit})",
        )
# Both operands are cast, as BigQuery rejects a DATETIME and TIMESTAMP pair
self.validate_all(
    "SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(t AS DATETIME), MONTH)",
    read={"snowflake": "SELECT DATEDIFF(month, t, CURRENT_TIMESTAMP())"},
)
self.validate_all(
    "SELECT DATE_DIFF(CAST(CAST(s AS TIMESTAMP) AS DATETIME), CAST(CAST(t AS TIMESTAMP) AS DATETIME), MONTH)",
    read={
        "snowflake": "SELECT DATEDIFF(month, CAST(t AS TIMESTAMP_LTZ), CAST(s AS TIMESTAMP_LTZ))"
    },
)
self.validate_all(
    "SELECT DATE_DIFF(CAST((TIMESTAMP(DATETIME(CAST((TIMESTAMP_TRUNC(CAST(t AS DATETIME), MONTH)) AS TIMESTAMP), 'America/Los_Angeles'))) AS DATETIME), CAST((TIMESTAMP(DATETIME(CAST(CURRENT_TIMESTAMP() AS TIMESTAMP), 'America/Los_Angeles'))) AS DATETIME), MONTH)",
    read={
        "trino": "SELECT DATE_DIFF('month', (NOW() AT TIME ZONE 'America/Los_Angeles'), ((DATE_TRUNC('MONTH', CAST(t AS TIMESTAMP))) AT TIME ZONE 'America/Los_Angeles'))",
    },
)
# A DATE operand next to a TIMESTAMP is cast too, so both sides are DATETIME
self.validate_all(
    "SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAST(CAST(t AS DATE) AS DATETIME), MONTH)",
    read={"snowflake": "SELECT DATEDIFF(month, CAST(t AS DATE), CURRENT_TIMESTAMP())"},
)
# Without a TIMESTAMP operand, and for units up to DAY, DATE_DIFF is left as it is
self.validate_identity("SELECT DATE_DIFF(dt.MonthStart, dt.CohortMonth, MONTH)")
self.validate_identity("SELECT DATE_DIFF(CURRENT_DATE, dt.CohortMonth, MONTH)")
self.validate_all(
    "SELECT DATE_DIFF(CAST(s AS DATETIME), CAST(t AS DATETIME), MONTH)",
    read={
        "snowflake": "SELECT DATEDIFF(month, CAST(t AS TIMESTAMP_NTZ), CAST(s AS TIMESTAMP_NTZ))",
        "trino": "SELECT DATE_DIFF('month', CAST(t AS TIMESTAMP), CAST(s AS TIMESTAMP))",
        "tsql": "SELECT DATEDIFF(month, t, s)",
    },
)
self.validate_identity("SELECT DATE_DIFF(DATETIME(CURRENT_TIMESTAMP()), DATE(t), MONTH)")
self.validate_identity("SELECT DATE_DIFF(CURRENT_DATE, '2024-01-31', MONTH)")
self.validate_identity("SELECT DATE_DIFF(CURRENT_TIMESTAMP(), CAST(t AS TIMESTAMP), DAY)")
# A zoned value is read in UTC, and some dialects count whole weeks rather than Sundays
for sql, read, error in (
    (
        "SELECT DATEDIFF(month, '2024-01-31 23:30:00-08:00'::TIMESTAMP_TZ, '2024-02-01 00:30:00-08:00'::TIMESTAMP_TZ)",
        "snowflake",
        "in UTC",
    ),
    (
        "SELECT DATEDIFF(month, CAST(t AS TIMESTAMP_LTZ), CAST(s AS TIMESTAMP_LTZ))",
        "snowflake",
        "in UTC",
    ),
    (
        "SELECT DATEDIFF(month, ('2024-01-31 23:30:00-08:00'::TIMESTAMP_TZ), ('2024-02-01 00:30:00-08:00'::TIMESTAMP_TZ))",
        "snowflake",
        "in UTC",
    ),
    (
        "SELECT DATEDIFF(month, (CAST(t AS TIMESTAMP_LTZ)), (CAST(s AS TIMESTAMP_LTZ)))",
        "snowflake",
        "in UTC",
    ),
    ("SELECT DATE_DIFF('week', CAST(t AS DATE), CAST(s AS DATE))", "trino", "whole weeks"),
):
    with self.subTest(sql), self.assertRaisesRegex(UnsupportedError, error):
        parse_one(sql, read=read).sql("bigquery", unsupported_level=ErrorLevel.RAISE)
for unit in DATE_UNITS:
    with self.subTest(f"Testing ADD_{unit}S"):
        self.validate_all(
            f"SELECT ADD_{unit}S(DATE '2000-02-28', 1)",
            write={
                "exasol": f"SELECT ADD_{unit}S(CAST('2000-02-28' AS DATE), 1)",
                "bigquery": f"SELECT DATE_ADD(CAST('2000-02-28' AS DATE), INTERVAL 1 {unit})",
                "duckdb": f"SELECT CAST('2000-02-28' AS DATE) + INTERVAL 1 {unit}",
                "presto": f"SELECT DATE_ADD('{unit}', 1, CAST('2000-02-28' AS DATE))",
                "redshift": f"SELECT DATEADD({unit}, 1, CAST('2000-02-28' AS DATE))",
                "snowflake": f"SELECT DATEADD({unit}, 1, CAST('2000-02-28' AS DATE))",
                "tsql": f"SELECT DATEADD({unit}, 1, CAST('2000-02-28' AS DATE))",
            },
        )

        self.validate_all(
            f"SELECT ADD_{unit}S('2000-02-28', -'1')",
            read={
                "sqlite": f"SELECT DATE_SUB('2000-02-28', INTERVAL 1 {unit})",
                "bigquery": f"SELECT DATE_SUB('2000-02-28', INTERVAL 1 {unit})",
                "presto": f"SELECT DATE_SUB('2000-02-28', INTERVAL 1 {unit})",
                "redshift": f"SELECT DATE_SUB('2000-02-28', INTERVAL 1 {unit})",
                "snowflake": f"SELECT DATE_SUB('2000-02-28', INTERVAL 1 {unit})",
                "tsql": f"SELECT DATE_SUB('2000-02-28', INTERVAL 1 {unit})",
            },
        )

    with self.subTest(f"Testing {unit}S_BETWEEN"):
        # BigQuery diffs a TIMESTAMP as a DATETIME for units longer than DAY
        now = (
            "CAST(CURRENT_TIMESTAMP() AS DATETIME)"
            if unit in ("WEEK", "MONTH", "YEAR")
            else "CURRENT_TIMESTAMP()"
        )
        self.validate_all(
            f"SELECT {unit}S_BETWEEN(TIMESTAMP '2000-02-28 00:00:00', CURRENT_TIMESTAMP)",
            write={
                "exasol": f"SELECT {unit}S_BETWEEN(CAST('2000-02-28 00:00:00' AS TIMESTAMP), CURRENT_TIMESTAMP())",
                "bigquery": f"SELECT DATE_DIFF(CAST('2000-02-28 00:00:00' AS DATETIME), {now}, {unit})",
                "duckdb": f"SELECT DATE_DIFF('{unit}', CURRENT_TIMESTAMP, CAST('2000-02-28 00:00:00' AS TIMESTAMP))",
                "presto": f"SELECT DATE_DIFF('{unit}', CURRENT_TIMESTAMP, CAST('2000-02-28 00:00:00' AS TIMESTAMP))",
                "redshift": f"SELECT DATEDIFF({unit}, GETDATE(), CAST('2000-02-28 00:00:00' AS TIMESTAMP))",
                "snowflake": f"SELECT DATEDIFF({unit}, CURRENT_TIMESTAMP(), CAST('2000-02-28 00:00:00' AS TIMESTAMP))",
                "tsql": f"SELECT DATEDIFF({unit}, GETDATE(), CAST('2000-02-28 00:00:00' AS DATETIME2))",
            },
        )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-412e69ce2e

- Commit: `412e69ce2e` 2026-12-04: fix(duckdb): preserve slices with omitted start (#9491)
- Size: M · 26 code lines in 3 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve slices with omitted start

Type: bug report. Area: duckdb.

These checks fail on the current code:

Case: `(sql='SELECT [:n][:n] FROM t')`

```python
self.assertEqual(exp.replace_placeholders(expression, n=2).sql("duckdb"), expected)
```

Result:

```
Now:      SELECT [2][3] FROM t
Expected: SELECT [2][:n] FROM t
```

Case: `(sql='SELECT [arr[:n], [:n]] FROM t')`

```python
self.assertEqual(exp.replace_placeholders(expression, n=2).sql("duckdb"), expected)
```

Result:

```
Now:      SELECT [arr[3], [2]] FROM t
Expected: SELECT [arr[:n], [2]] FROM t
```

Case: `(sql='SELECT arr[:LENGTH([:n])] FROM t')`

```python
expression = self.parse_one(sql)
```

Result:

```
sqlglot.errors.ParseError: Expected ]. Line 1, Col: 19.
SELECT arr[:LENGTH([:n])] FROM t
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for sql, expected in (
    ("SELECT [:n]", "SELECT [2]"),
    ("SELECT [1, :n]", "SELECT [1, 2]"),
    ("SELECT ARRAY[:n]", "SELECT [2]"),
    ("SELECT ARRAY[1, :n]", "SELECT [1, 2]"),
    ("SELECT [[1, :n], [:n]]", "SELECT [[1, 2], [2]]"),
    ("SELECT [:n][:n] FROM t", "SELECT [2][:n] FROM t"),
    ("SELECT [arr[:n], [:n]] FROM t", "SELECT [arr[:n], [2]] FROM t"),
    ("SELECT arr[:LENGTH([:n])] FROM t", "SELECT arr[:LENGTH([2])] FROM t"),
):
    with self.subTest(sql=sql):
        expression = self.parse_one(sql)
        self.assertEqual(exp.replace_placeholders(expression, n=2).sql("duckdb"), expected)
expression = self.parse_one("SELECT * FROM READ_PARQUET([:path])")
self.assertEqual(
    exp.replace_placeholders(expression, path="f.parquet").sql("duckdb"),
    "SELECT * FROM READ_PARQUET(['f.parquet'])",
)
for sql in (
    "SELECT arr[:n] FROM t",
    "SELECT arr[:n - 1] FROM t",
    'SELECT arr[:"n"] FROM t',
    "SELECT arr[:t.n] FROM t",
    "SELECT arr[:n:2] FROM t",
    "SELECT arr[$n], arr[:$n] FROM t",
    "SELECT arr[$1], arr[:$1] FROM t",
    "SELECT arr[?], arr[:?] FROM t",
):
    with self.subTest(sql=sql):
        self.validate_identity(sql)
self.validate_identity(
    "SELECT arr[:len(arr) - 1] FROM t",
    "SELECT arr[:LENGTH(arr) - 1] FROM t",
)
self.validate_identity(
    "SELECT list_transform(arr, lambda v, i: arr[:i]) FROM t",
    "SELECT LIST_TRANSFORM(arr, LAMBDA v, i : arr[:i]) FROM t",
)
expression = self.validate_identity(
    "SELECT COALESCE(:n, 0), arr[:n] FROM t",
    "SELECT COALESCE($n, 0), arr[:n] FROM t",
)
self.assertEqual(
    exp.replace_placeholders(expression, n=2).sql("duckdb"),
    "SELECT COALESCE(2, 0), arr[:n] FROM t",
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-8acc3190d5

- Commit: `8acc3190d5` 2026-12-04: fix(bigquery): keep DIV operands grouped when transpiling (#9483)
- Size: M · 46 code lines in 4 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Keep DIV operands grouped when transpiling

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[SELECT DIV(7 - 1, 2) -> duckdb] (source='DIV(7 - 1, 2)')`

Result:

```
Got one of these, the test wants the other:
  SELECT 7 - 1 // 2
  SELECT (7 - 1) // 2
```

Case: `[SELECT DIV(7 - 1, 2) -> snowflake] (source='DIV(7 - 1, 2)')`

Result:

```
Got one of these, the test wants the other:
  SELECT CAST(TRUNC(7 - 1 / 2) AS BIGINT)
  SELECT CAST(TRUNC((7 - 1) / 2) AS BIGINT)
```

Case: `[SELECT DIV(a, b + 1) -> duckdb] (source='DIV(a, b + 1)')`

Result:

```
Got one of these, the test wants the other:
  SELECT a // b + 1
  SELECT a // (b + 1)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("SELECT DIV((7 - 1) /* keep */, 2)")
for source, duckdb, snowflake in (
    ("DIV(7 - 1, 2)", "(7 - 1) // 2", "CAST(TRUNC((7 - 1) / 2) AS BIGINT)"),
    ("DIV(a, b + 1)", "a // (b + 1)", "CAST(TRUNC(a / (b + 1)) AS BIGINT)"),
    ("12 * DIV(5, 2)", "12 * (5 // 2)", "12 * CAST(TRUNC(5 / 2) AS BIGINT)"),
    ("10 / DIV(4, 2)", "10 / (4 // 2)", "10 / CAST(TRUNC(4 / 2) AS BIGINT)"),
):
    with self.subTest(source=source):
        self.validate_all(
            f"SELECT {source}",
            write={
                "bigquery": f"SELECT {source}",
                "duckdb": f"SELECT {duckdb}",
                "snowflake": f"SELECT {snowflake}",
            },
        )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-e4bc3c45cc

- Commit: `e4bc3c45cc` 2026-12-03: fix(duckdb): preserve bare JSON keys (#9494)
- Size: M · 19 code lines in 1 file(s)
- Held-back tests: 4 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve bare JSON keys

Type: bug report. Area: duckdb.

These checks fail on the current code:

```python
self.validate_identity("SELECT a -> 'it''s' FROM t", """SELECT a -> '$."it''s"' FROM t""")
```

Result:

```
Got one of these, the test wants the other:
  SELECT a -> '$."it''s"' FROM t
  SELECT a -> 'it''s' FROM t
```

Case: `[SELECT j -> 'a.b' FROM t -> duckdb] (key='a.b', template="j -> '{key}'")`

Result:

```
Got one of these, the test wants the other:
  SELECT j -> '$.a.b' FROM t
  SELECT j -> '$."a.b"' FROM t
```

Case: `[SELECT j -> 'a.b' FROM t -> postgres] (key='a.b', template="j -> '{key}'")`

Result:

```
Got one of these, the test wants the other:
  SELECT JSON_EXTRACT_PATH(j, 'a', 'b') FROM t
  SELECT JSON_EXTRACT_PATH(j, 'a.b') FROM t
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("SELECT a -> 'it''s' FROM t", """SELECT a -> '$."it''s"' FROM t""")
self.validate_identity("SELECT a ->> 'it''s' FROM t", """SELECT a ->> '$."it''s"' FROM t""")
for key, path in (
    ("a.b", '$."a.b"'),
    ("[0]", '$."[0]"'),
    ("a[0]", '$."a[0]"'),
    ("a[#-1]", '$."a[#-1]"'),
    (".a", '$.".a"'),
    ('"a.b"', r'$."\"a.b\""'),
    ("*", '$."*"'),
):
    for template, operator in (
        ("j -> '{key}'", "->"),
        ("j ->> '{key}'", "->>"),
        ("JSON_EXTRACT(j, '{key}')", "->"),
        ("JSON_EXTRACT_PATH(j, '{key}')", "->"),
        ("JSON_EXTRACT_STRING(j, '{key}')", "->>"),
        ("JSON_EXTRACT_PATH_TEXT(j, '{key}')", "->>"),
    ):
        with self.subTest(key=key, template=template):
            postgres_func = (
                "JSON_EXTRACT_PATH_TEXT" if operator == "->>" else "JSON_EXTRACT_PATH"
            )
            self.validate_all(
                f"SELECT {template.format(key=key)} FROM t",
                write={
                    "duckdb": f"SELECT j {operator} '{path}' FROM t",
                    "postgres": f"SELECT {postgres_func}(j, '{key}') FROM t",
                },
            )

    self.validate_identity(
        f"SELECT JSON_KEYS(j, '{key}') FROM t",
        f"SELECT JSON_KEYS(j, '{path}') FROM t",
    )
for path in ("$.a.b", "$[0]", "/a.b", "/a/b", "$[#-1]", ""):
    self.validate_identity(
        f"SELECT j ->> '{path}' FROM t",
        f"SELECT j ->> '{path or '$'}' FROM t",
    )
for key in ("0", "-1", "01", "+0", " 0 "):
    for operator in ("->", "->>"):
        sql = f"SELECT j {operator} '{key}' FROM t"
        self.validate_all(sql, write={"duckdb": sql, "postgres": sql})
for operator in ("->", "->>"):
    self.validate_all(
        f"SELECT j {operator} '$.*' FROM t",
        read={"duckdb, version=2.0.0": f"SELECT j {operator} '*' FROM t"},
    )
    self.validate_all(
        f"SELECT j {operator} '$.\"*\"' FROM t",
        read={"duckdb, version=2.0.1": f"SELECT j {operator} '*' FROM t"},
    )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-dd9fd6c76e

- Commit: `dd9fd6c76e` 2026-12-03: feat(trino): support named EXECUTE statements (#9492)
- Size: M · 36 code lines in 2 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: The inputs list the checks use is now included, which both reviewers asked for.

Decision: keep

~~~~text
# Support named EXECUTE statements

Type: feature request. Area: trino.

These checks fail on the current code:

```python
statement = self.validate_identity("EXECUTE prepared_query").assert_is(exp.Execute)
```

Result:

```
AssertionError: EXECUTE prepared_query is not <class 'sqlglot.expressions.ddl.Execute'>.
```

```python
self.assertEqual(
    generated,
    [
        "EXECUTE stmt USING 7 /* job; 42 */",
        "EXECUTE stmt USING 8 /* job */",
        "SELECT 1",
        "EXECUTE stmt USING 9 /* before */ /* done */",
    ],
)
```

Result:

```
AssertionError: Lists differ: ['EXE[51 chars]NG 8 -- job\n', 'SELECT 1', 'EXECUTE stmt USIN[22 chars]one'] != ['EXE[51 chars]NG 8 /* job */', 'SELECT 1', 'EXECUTE stmt USI[25 chars] */']
```

```python
with self.assertRaisesRegex(UnsupportedError, "Argument 'return_status'"):
```

Result:

```
AssertionError: "Argument 'return_status'" does not match "Unsupported Execute syntax"
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
statement = self.validate_identity("EXECUTE prepared_query").assert_is(exp.Execute)
self.assertEqual(statement.this, exp.to_identifier("prepared_query"))
self.assertEqual(statement.name, "prepared_query")
self.assertEqual(statement.expressions, [])
self.validate_all(
    "EXECUTE prepared_query USING 1, 'a'",
    write={
        "presto": "EXECUTE prepared_query USING 1, 'a'",
        "trino": "EXECUTE prepared_query USING 1, 'a'",
    },
)
statement = self.validate_identity("EXECUTE _trino_go USING '', '', 101").assert_is(
    exp.Execute
)
self.assertEqual(
    statement.expressions,
    [exp.Literal.string(""), exp.Literal.string(""), exp.Literal.number(101)],
)
for sql, name in (
    ('EXECUTE "my stmt" USING 1', "my stmt"),
    ('EXECUTE " p " USING 1', " p "),
    ('EXECUTE "a""b" USING 1', 'a"b'),
    ('EXECUTE "IMMEDIATE" USING 1', "IMMEDIATE"),
    ("EXECUTE immediate USING 1", "immediate"),
    ("EXECUTE immediate", "immediate"),
):
    with self.subTest(sql=sql):
        statement = self.validate_identity(sql).assert_is(exp.Execute)
        self.assertEqual(statement.name, name)
statement = self.validate_identity(
    "EXECUTE p USING 1 + 2, 'O''Brien', CAST(NULL AS VARCHAR)"
)
self.assertEqual(
    statement.expressions,
    [
        self.parse_one("1 + 2"),
        exp.Literal.string("O'Brien"),
        exp.cast(exp.Null(), "VARCHAR"),
    ],
)
for sql in (
    "EXECUTE",
    "EXECUTE 123",
    "EXECUTE 'p'",
    "EXECUTE p USING",
    "EXECUTE p USING , 1",
    "EXECUTE p USING 1,",
    "EXECUTE p USING 1,, 2",
    "EXECUTE p USING 1 AS x",
    "EXECUTE p USING 1 x",
    "EXECUTE p USING 1 FROM t",
    "EXECUTE p USING 1 LIMIT 1",
    "EXECUTE p FOO BAR",
):
    with self.subTest(sql=sql), self.assertRaises(ParseError):
        self.parse_one(sql)
statements = [
    "EXECUTE stmt USING 7 /* job; 42 */",
    "EXECUTE stmt USING 8 -- job\n",
    "SELECT 1",
    "EXECUTE stmt USING\n/* before */ 9 -- done",
]
generated = transpile(";\n".join(statements), read="trino", write="trino")
self.assertEqual(
    generated,
    [
        "EXECUTE stmt USING 7 /* job; 42 */",
        "EXECUTE stmt USING 8 /* job */",
        "SELECT 1",
        "EXECUTE stmt USING 9 /* before */ /* done */",
    ],
)
statement = parse_one("EXECUTE @status = prepared_query", dialect="tsql")
with self.assertRaisesRegex(UnsupportedError, "Argument 'return_status'"):
    statement.sql("trino", unsupported_level=ErrorLevel.RAISE)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c4f748e0d5

- Commit: `c4f748e0d5` 2026-12-03: fix(expressions): preserve negative decimal literal precision (#9493)
- Size: S · 2 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve negative decimal literal precision

Type: bug report. Area: expressions.

These checks fail on the current code:

Case: `(precision=3, value='-1.123456789012345678901234567890')`

```python
self.assertEqual(literal, parse_one(number))
```

Result:

```
AssertionError: Neg(
this=Literal(this=1.12, is_string=False)) != Neg(
this=Literal(this=1.123456789012345678901234567890, is_string=False))
```

Case: `(precision=3, value=Decimal('-1.123456789012345678901234567890'))`

```python
self.assertEqual(literal, parse_one(number))
```

Result:

```
AssertionError: Neg(
this=Literal(this=1.12, is_string=False)) != Neg(
this=Literal(this=1.123456789012345678901234567890, is_string=False))
```

Case: `(precision=3, value='-1.123456789012345678901234567890E+100')`

```python
self.assertEqual(literal, parse_one(number))
```

Result:

```
AssertionError: Neg(
[13 chars]l(this=1.12E+100, is_string=False)) != Neg(
[13 chars]l(this=1.123456789012345678901234567890E+100, is_string=False))
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for precision in (3, 28):
    with localcontext() as ctx:
        ctx.prec = precision
        for number in (
            "1.123456789012345678901234567890",
            "-1.123456789012345678901234567890",
            "-1.123456789012345678901234567890E+100",
        ):
            for value in (number, Decimal(number)):
                with self.subTest(precision=precision, value=value):
                    literal = exp.Literal.number(value)
                    self.assertEqual(literal, parse_one(number))
                    self.assertEqual(literal.sql(), number)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-52df48f7eb

- Commit: `52df48f7eb` 2026-12-03: fix(snowflake): DIV0NULL returns NULL for NULL dividend (#9427)
- Size: S · 6 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# DIV0NULL returns NULL for NULL dividend

Type: bug report. Area: snowflake.

These checks fail on the current code:

Case: `[DIV0NULL(foo, bar) -> snowflake]`

Result:

```
Now:      IFF(bar = 0 OR bar IS NULL, 0, foo / bar)
Expected: IFF(bar = 0 OR bar IS NULL, IFF(foo IS NULL, NULL, 0), foo / bar)
```

Case: `[DIV0NULL(foo, bar) -> sqlite]`

Result:

```
Now:      IIF(bar = 0 OR bar IS NULL, 0, CAST(foo AS REAL) / bar)
Expected: IIF(bar = 0 OR bar IS NULL, IIF(foo IS NULL, NULL, 0), CAST(foo AS REAL) / bar)
```

Case: `[DIV0NULL(foo, bar) -> presto]`

Result:

```
Now:      IF(bar = 0 OR bar IS NULL, 0, CAST(foo AS DOUBLE) / bar)
Expected: IF(bar = 0 OR bar IS NULL, IF(foo IS NULL, NULL, 0), CAST(foo AS DOUBLE) / bar)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_all(
    "DIV0NULL(foo, bar)",
    write={
        "snowflake": "IFF(bar = 0 OR bar IS NULL, IFF(foo IS NULL, NULL, 0), foo / bar)",
        "sqlite": "IIF(bar = 0 OR bar IS NULL, IIF(foo IS NULL, NULL, 0), CAST(foo AS REAL) / bar)",
        "presto": "IF(bar = 0 OR bar IS NULL, IF(foo IS NULL, NULL, 0), CAST(foo AS DOUBLE) / bar)",
        "spark": "IF(bar = 0 OR bar IS NULL, IF(foo IS NULL, NULL, 0), foo / bar)",
        "hive": "IF(bar = 0 OR bar IS NULL, IF(foo IS NULL, NULL, 0), foo / bar)",
        "duckdb": (
            "CASE WHEN bar = 0 OR bar IS NULL THEN CASE WHEN foo IS NULL THEN NULL ELSE 0 END "
            "ELSE foo / bar END"
        ),
    },
)
self.validate_all(
    "DIV0NULL(a - b, c - d)",
    write={
        "snowflake": (
            "IFF((c - d) = 0 OR (c - d) IS NULL, IFF((a - b) IS NULL, NULL, 0), (a - b) / (c - d))"
        ),
        "sqlite": (
            "IIF((c - d) = 0 OR (c - d) IS NULL, IIF((a - b) IS NULL, NULL, 0), "
            "CAST((a - b) AS REAL) / (c - d))"
        ),
        "presto": (
            "IF((c - d) = 0 OR (c - d) IS NULL, IF((a - b) IS NULL, NULL, 0), "
            "CAST((a - b) AS DOUBLE) / (c - d))"
        ),
        "spark": (
            "IF((c - d) = 0 OR (c - d) IS NULL, IF((a - b) IS NULL, NULL, 0), (a - b) / (c - d))"
        ),
        "hive": (
            "IF((c - d) = 0 OR (c - d) IS NULL, IF((a - b) IS NULL, NULL, 0), (a - b) / (c - d))"
        ),
        "duckdb": (
            "CASE WHEN (c - d) = 0 OR (c - d) IS NULL "
            "THEN CASE WHEN (a - b) IS NULL THEN NULL ELSE 0 END ELSE (a - b) / (c - d) END"
        ),
    },
)
dividend = "CAST(NULL AS DECIMAL(10, 2))"
for divisor in ("0", "CAST(NULL AS DECIMAL(8, 3))", "2"):
    with self.subTest(divisor=divisor):
        self.validate_transpile(
            f"SELECT DIV0NULL({dividend}, {divisor})",
            f"SELECT CASE WHEN {divisor} = 0 OR {divisor} IS NULL "
            f"THEN CASE WHEN {dividend} IS NULL THEN NULL ELSE 0 END "
            f"ELSE {dividend} / {divisor} END",
            write_dialect="duckdb",
        )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-71afc41366

- Commit: `71afc41366` 2026-12-03: fix(optimizer): preserve time when folding date intervals (#9485)
- Size: L · 55 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve time when folding date intervals

Type: bug report. Area: optimizer.

These checks fail on the current code:

Case: `(dialect='duckdb', sql="DATE '2024-01-31' + INTERVAL 12 HOUR")`

```python
self.assertEqual(simplified.sql(dialect), expected)
```

Result:

```
Now:      CAST('2024-01-31 12:00:00' AS DATE)
Expected: CAST('2024-01-31 12:00:00' AS TIMESTAMP)
```

Case: `(dialect='duckdb', sql="INTERVAL 1 MINUTE + DATE '2024-01-31'")`

```python
self.assertEqual(simplified.sql(dialect), expected)
```

Result:

```
Now:      CAST('2024-01-31 00:01:00' AS DATE)
Expected: CAST('2024-01-31 00:01:00' AS TIMESTAMP)
```

Case: `(dialect='duckdb', sql="DATE '2024-01-31' - INTERVAL 24 HOUR")`

```python
self.assertEqual(simplified.sql(dialect), expected)
```

Result:

```
Now:      CAST('2024-01-30' AS DATE)
Expected: CAST('2024-01-30' AS TIMESTAMP)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for dialect, sql, expected in (
    (
        "duckdb",
        "DATE '2024-01-31' + INTERVAL 12 HOUR",
        "CAST('2024-01-31 12:00:00' AS TIMESTAMP)",
    ),
    (
        "duckdb",
        "INTERVAL 1 MINUTE + DATE '2024-01-31'",
        "CAST('2024-01-31 00:01:00' AS TIMESTAMP)",
    ),
    ("duckdb", "DATE '2024-01-31' - INTERVAL 24 HOUR", "CAST('2024-01-30' AS TIMESTAMP)"),
    (
        "mysql",
        "DATE_SUB(DATE '2024-01-31', INTERVAL 1 SECOND)",
        "CAST('2024-01-30 23:59:59' AS DATETIME)",
    ),
    (
        "mysql",
        "DATE_ADD(DATE '2024-01-31', INTERVAL 1 MICROSECOND)",
        "DATE_ADD(CAST('2024-01-31' AS DATE), INTERVAL '1' MICROSECOND)",
    ),
    (
        "snowflake",
        "DATEADD(HOUR, 12, TO_DATE('2024-01-31'))",
        "CAST('2024-01-31 12:00:00' AS TIMESTAMPNTZ)",
    ),
):
    with self.subTest(dialect=dialect, sql=sql):
        simplified = optimizer.simplify.simplify(
            parse_one(sql, read=dialect), dialect=dialect
        )
        self.assertEqual(simplified.sql(dialect), expected)
sql = (
    "SELECT ts FROM (VALUES (TIMESTAMP '2024-01-31 06:00:00'), "
    "(TIMESTAMP '2024-01-31 18:00:00')) AS t(ts) "
    "WHERE ts < DATE '2024-01-31' + INTERVAL 12 HOUR"
)
optimized = optimizer.optimize(sql, dialect="duckdb").sql("duckdb")
self.assertEqual(self.conn.execute(optimized).fetchall(), self.conn.execute(sql).fetchall())
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-976ddf9a80

- Commit: `976ddf9a80` 2026-12-03: fix(duckdb,postgres): parse 'ago' modifier in INTERVAL strings (#9436)
- Size: M · 42 code lines in 3 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Parse 'ago' modifier in INTERVAL strings

Type: bug report. Area: duckdb,postgres.

These checks fail on the current code:

Case: `[SELECT DATE '2024-01-10' + INTERVAL '- 1 day' -> mysql] (literal='- 1 day')`

Result:

```
Got one of these, the test wants the other:
  SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' DAY
  SELECT CAST('2024-01-10' AS DATE) + INTERVAL '-1' DAY
```

Case: `[SELECT DATE '2024-01-10' + INTERVAL 'P1M' AS delta -> mysql] (literal='P1M')`

Result:

```
Got one of these, the test wants the other:
  SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' MINUTE AS delta
  SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' MONTH AS delta
```

```python
self.validate_identity("SELECT INTERVAL 'PT1.S'", "SELECT INTERVAL '1 SECOND'")
```

Result:

```
Got one of these, the test wants the other:
  SELECT INTERVAL '1 SECOND'
  SELECT INTERVAL 'PT1.S'
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for literal, value in (("@ 1 day", "1"), ("+ 1 day", "1"), ("- 1 day", "-1")):
    with self.subTest(literal=literal):
        self.validate_all(
            f"SELECT DATE '2024-01-10' + INTERVAL '{literal}'",
            write={"mysql": f"SELECT CAST('2024-01-10' AS DATE) + INTERVAL '{value}' DAY"},
        )
for literal, unit in (
    ("P1Y", "YEAR"),
    ("P1M", "MONTH"),
    ("P1W", "WEEK"),
    ("P1D", "DAY"),
    ("PT1H", "HOUR"),
    ("PT1M", "MINUTE"),
    ("PT1S", "SECOND"),
):
    with self.subTest(literal=literal):
        self.validate_all(
            f"SELECT DATE '2024-01-10' + INTERVAL '{literal}' AS delta",
            write={
                "mysql": f"SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' {unit} AS delta"
            },
        )
self.validate_identity("SELECT INTERVAL 'PT1.S'", "SELECT INTERVAL '1 SECOND'")
self.validate_identity("SELECT INTERVAL 'PT-.5S'", "SELECT INTERVAL '-0.5 SECOND'")
self.validate_identity("SELECT INTERVAL 'PT1.S' DAY TO HOUR")
for dialect in ("duckdb", "postgres"):
    with self.subTest(dialect=dialect):
        self.assertEqual(
            parse_one("SELECT INTERVAL '1 day ago' delta", read=dialect).sql(dialect),
            "SELECT INTERVAL '1 day ago' AS delta",
        )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-21d0e1832f

- Commit: `21d0e1832f` 2026-12-03: fix(duckdb): preserve null values for Snowflake MAX_BY and MIN_BY (#9484)
- Size: L · 84 code lines in 5 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve null values for Snowflake MAX_BY and MIN_BY

Type: bug report. Area: duckdb.

These checks fail on the current code:

```python
self.validate_identity(f"ARG_{name}_NULL(DISTINCT v, ts)")
```

Result:

```
Got one of these, the test wants the other:
  ARG_MIN_NULL(DISTINCT v, ts)
  ARG_MIN_NULL(DISTINCT CASE WHEN v IS NULL THEN NULL WHEN ts IS NULL THEN NULL ELSE (v, ts) END)
```

Case: `[duckdb -> SELECT MAX_BY(v, ts), MIN_BY(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t]`

Result:

```
Got one of these, the test wants the other:
  SELECT ARG_MAX_NULL(v, ts), ARG_MIN_NULL(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t
  SELECT MAX_BY(v, ts), MIN_BY(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t
```

Case: `[SELECT MAX_BY(v, ts), MIN_BY(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t -> duckdb]`

Result:

```
Got one of these, the test wants the other:
  SELECT ARG_MAX(v, ts), ARG_MIN(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t
  SELECT ARG_MAX_NULL(v, ts), ARG_MIN_NULL(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for name in ("MIN", "MAX"):
    self.validate_identity(f"ARG_{name}_NULL(DISTINCT v, ts)")
    self.validate_identity(f"{name}_BY(v, ts)", f"ARG_{name}(v, ts)")
rows = " FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t"
scalar = "SELECT MAX_BY(v, ts), MIN_BY(v, -ts)" + rows
duckdb_scalar = "SELECT ARG_MAX_NULL(v, ts), ARG_MIN_NULL(v, -ts)" + rows
self.validate_all(
    scalar,
    read={"duckdb": duckdb_scalar},
    write={"snowflake": scalar, "duckdb": duckdb_scalar},
)
for over in ("", " OVER ()"):
    self.validate_all(
        f"SELECT MAX_BY(v, ts, 2){over}, MIN_BY(DISTINCT v, -ts, 2){over}" + rows,
        write={
            "duckdb": f"SELECT FLATTEN(ARG_MAX([v], ts, 2){over}), "
            f"FLATTEN(ARG_MIN(DISTINCT [v], -ts, 2){over})" + rows,
        },
    )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-9e0aaf1546

- Commit: `9e0aaf1546` 2026-12-03: fix(clickhouse): preserve dateDiff boundary counts
- Size: S · 4 code lines in 1 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve dateDiff boundary counts

Type: bug report. Area: clickhouse.

These checks fail on the current code:

Case: `[DATE_DIFF(DAY, a, b) -> presto]`

Result:

```
Got one of these, the test wants the other:
  DATE_DIFF('DAY', a, b)
  DATE_DIFF('DAY', DATE_TRUNC('DAY', a), DATE_TRUNC('DAY', b))
```

Case: `[SELECT dateDiff(m, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE)) -> doris]`

Result:

```
Got one of these, the test wants the other:
  SELECT TIMESTAMPDIFF(MONTH, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE))
  SELECT TIMESTAMPDIFF(MONTH, DATE_TRUNC(CAST('2021-12-29' AS DATE), 'MONTH'), DATE_TRUNC(CAST('2022-01-01' AS DATE), 'MONTH'))
```

Case: `[SELECT date_diff(m, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE)) -> doris]`

Result:

```
Got one of these, the test wants the other:
  SELECT TIMESTAMPDIFF(MONTH, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE))
  SELECT TIMESTAMPDIFF(MONTH, DATE_TRUNC(CAST('2021-12-29' AS DATE), 'MONTH'), DATE_TRUNC(CAST('2022-01-01' AS DATE), 'MONTH'))
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_all(
    "DATE_DIFF(DAY, a, b)",
    read={
        "clickhouse": "dateDiff(DAY, a, b)",
        "presto": "DATE_DIFF('DAY', a, b)",
    },
    write={
        "clickhouse": "DATE_DIFF(DAY, a, b)",
        "presto": "DATE_DIFF('DAY', DATE_TRUNC('DAY', a), DATE_TRUNC('DAY', b))",
        "": "DATEDIFF(b, a, DAY)",
    },
)
start = "CAST('2021-12-29' AS DATE)"
end = "CAST('2022-01-01' AS DATE)"
dates = f"{start}, {end}"
for name in ("dateDiff", "date_diff", "timestampDiff", "TIMESTAMP_DIFF"):
    self.validate_all(
        f"SELECT {name}(m, {dates})",
        write={
            "clickhouse": f"SELECT DATE_DIFF(MONTH, {dates})",
            "doris": f"SELECT TIMESTAMPDIFF(MONTH, DATE_TRUNC({start}, 'MONTH'), DATE_TRUNC({end}, 'MONTH'))",
            "duckdb": f"SELECT DATE_DIFF('MONTH', {dates})",
        },
    )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-6368089af0

- Commit: `6368089af0` 2026-12-03: fix(doris): preserve the separator in GROUP_CONCAT with DISTINCT
- Size: S · 10 code lines in 3 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Preserve the separator in GROUP_CONCAT with DISTINCT

Type: bug report. Area: doris.

This check fails on the current code:

```python
self.validate_identity("SELECT GROUP_CONCAT(DISTINCT x, '|') FROM t")
```

Result:

```
Now:      SELECT GROUP_CONCAT(DISTINCT x, '|', ',') FROM t
Expected: SELECT GROUP_CONCAT(DISTINCT x, '|') FROM t
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("SELECT GROUP_CONCAT(DISTINCT x, '|') FROM t")
self.validate_all(
    "SELECT GROUP_CONCAT(DISTINCT x, '|' ORDER BY x DESC) FROM t",
    write={
        "doris": "SELECT GROUP_CONCAT(DISTINCT x, '|' ORDER BY x DESC) FROM t",
        "mysql": "SELECT GROUP_CONCAT(DISTINCT x ORDER BY x DESC SEPARATOR '|') FROM t",
    },
)
self.validate_identity(
    "SELECT GROUP_CONCAT(DISTINCT x ORDER BY x) FROM t",
    "SELECT GROUP_CONCAT(DISTINCT x, ',' ORDER BY x) FROM t",
)
self.validate_identity("SELECT GROUP_CONCAT((SELECT 'x' ORDER BY 1 LIMIT 1), '|')")
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-0c6ca32315

- Commit: `0c6ca32315` 2026-12-03: fix(clickhouse): distinguish approximate and exact quantiles
- Size: M · 45 code lines in 3 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Note: the commit also adds type-inference fixture cases that aren't graded, so part of the fix goes untested.

Decision: keep

~~~~text
# Distinguish approximate and exact quantiles

Type: bug report. Area: clickhouse.

These checks fail on the current code:

Case: `(name='quantile')`

```python
self.assertIs(type(self.validate_identity(query).selects[0]), kind)
```

Result:

```
AssertionError: <class 'sqlglot.expressions.aggregate.Quantile'> is not <class 'sqlglot.expressions.aggregate.ApproxQuantile'>
```

Case: `(name='quantileExact')`

```python
self.assertIs(type(self.validate_identity(query).selects[0]), kind)
```

Result:

```
AssertionError: <class 'sqlglot.expressions.core.ParameterizedAgg'> is not <class 'sqlglot.expressions.aggregate.Quantile'>
```

Case: `[duckdb -> SELECT quantiles(0.5)(1)]`

Result:

```
Got one of these, the test wants the other:
  SELECT APPROX_QUANTILE(1, [0.5])
  SELECT quantiles(0.5)(1)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for name, median, kind, duckdb in (
    ("quantile", "median", exp.ApproxQuantile, "APPROX_QUANTILE"),
    ("quantileExact", "medianExact", exp.Quantile, "QUANTILE"),
):
    with self.subTest(name=name):
        query = f"SELECT {name}(0.9)(1)"
        self.assertIs(type(self.validate_identity(query).selects[0]), kind)
        self.validate_all(
            query,
            read={"duckdb": f"SELECT {duckdb}(1, 0.9)"},
            write={"duckdb": f"SELECT {duckdb}(1, 0.9)"},
        )
        for call in (f"{name}(1)", f"{name}()(1)", f"{median}(1)"):
            self.validate_identity(f"SELECT {call}", f"SELECT {name}(0.5)(1)")
for name, duckdb in (("quantiles", "APPROX_QUANTILE"), ("quantilesExact", "QUANTILE")):
    for levels in ("0.5", "0.5, 0.4"):
        query = f"SELECT {name}({levels})(1)"
        self.validate_all(
            query,
            read={"duckdb": f"SELECT {duckdb}(1, [{levels}])"},
            write={"clickhouse": query},
        )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c87f34221f

- Commit: `c87f34221f` 2026-12-03: fix(clickhouse): preserve DAY_OF_WEEK alias arguments
- Size: S · 3 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Easy (3 lines) and fully specified.

Decision: keep

~~~~text
# Preserve DAY_OF_WEEK alias arguments

Type: bug report. Area: clickhouse.

This check fails on the current code:

```python
self.validate_identity("DAY_OF_WEEK(x)", "toDayOfWeek(x)")
```

Result:

```
Got one of these, the test wants the other:
  toDayOfWeek(x)
  toDayOfWeek(x, 3)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("DAY_OF_WEEK(x)", "toDayOfWeek(x)")
self.validate_identity("DAY_OF_WEEK(x, 2)", "toDayOfWeek(x, 2)")
self.validate_identity("DAY_OF_WEEK(x, 1, 'UTC')", "toDayOfWeek(x, 1, 'UTC')")
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-96f87cf54a

- Commit: `96f87cf54a` 2026-12-03: fix(bigquery): cast the DATETIME side of a comparison with a TIMESTAMP (#9461)
- Size: M · 37 code lines in 2 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Cast the DATETIME side of a comparison with a TIMESTAMP

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[trino -> SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP) = CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)]`

Result:

```
Got one of these, the test wants the other:
  SELECT CAST('2026-11-14 05:00:00' AS DATETIME) = CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)
  SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP) = CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)
```

Case: `[trino -> SELECT CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP) = CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP)]`

Result:

```
Got one of these, the test wants the other:
  SELECT CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP) = CAST('2026-11-14 05:00:00' AS DATETIME)
  SELECT CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP) = CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP)
```

Case: `[trino -> SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP) <> CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)]`

Result:

```
Got one of these, the test wants the other:
  SELECT CAST('2026-11-14 05:00:00' AS DATETIME) <> CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)
  SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP) <> CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
zoned = "CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)"
zoneless = "CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP)"
for op in ("=", "<>", "<", "<=", ">", ">=", "IS DISTINCT FROM", "IS NOT DISTINCT FROM"):
    with self.subTest(op):
        self.validate_all(
            f"SELECT {zoneless} {op} {zoned}",
            read={
                "trino": f"SELECT TIMESTAMP '2026-11-14 05:00:00' {op} TIMESTAMP '2026-11-14 00:00:00 America/Los_Angeles'",
            },
        )
        self.validate_all(
            f"SELECT {zoned} {op} {zoneless}",
            read={
                "trino": f"SELECT TIMESTAMP '2026-11-14 00:00:00 America/Los_Angeles' {op} TIMESTAMP '2026-11-14 05:00:00'",
            },
        )
# Columns need annotate_types for their types, and two DATETIMEs compare as they are
expression = parse_one(
    "SELECT t.created_at < CURRENT_TIMESTAMP, t.created_at < t.updated_at FROM t",
    read="trino",
)
self.assertEqual(
    expression.sql("bigquery"),
    "SELECT t.created_at < CURRENT_TIMESTAMP(), t.created_at < t.updated_at FROM t",
)
schema = {"t": {"created_at": "TIMESTAMP", "updated_at": "TIMESTAMP"}}
self.assertEqual(
    annotate_types(expression, schema=schema, dialect="trino").sql("bigquery"),
    "SELECT CAST(t.created_at AS TIMESTAMP) < CURRENT_TIMESTAMP(), t.created_at < t.updated_at FROM t",
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-d560443938

- Commit: `d560443938` 2026-12-03: fix(oracle): preserve built-in names during qualification [CODEX] (#9472)
- Size: L · 118 code lines in 9 file(s)
- Held-back tests: 4 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Hard (9 files), but every assertion is shown. Good hard task.

Decision: keep

~~~~text
# Preserve built-in names during qualification

Type: bug report. Area: oracle.

These checks fail on the current code:

Case: `(sql='SELECT h.scn FROM x d CROSS JOIN (SELECT d.ORA_ROWSCN AS scn FROM y d) h')`

```python
self.assertEqual(
    optimize(sql, schema=schema, dialect="oracle").sql("oracle"), expected
)
```

Result:

```
sqlglot.errors.OptimizeError: Unknown column: ORA_ROWSCN
```

Case: `(sql='SELECT h.scn FROM x a CROSS JOIN (SELECT ORA_ROWSCN AS scn FROM y b) h')`

```python
self.assertEqual(
    optimize(sql, schema=schema, dialect="oracle").sql("oracle"), expected
)
```

Result:

```
sqlglot.errors.OptimizeError: Column 'ORA_ROWSCN' could not be resolved. Line: 1, Col: 51
```

```python
qualified = qualify(ast, schema=schema, dialect="oracle", isolate_tables=True)
```

Result:

```
sqlglot.errors.OptimizeError: Unknown column: ORA_ROWSCN
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
schema = {"x": {"k": "INT"}, "y": {"k": "INT"}}
for sql, expected in (
    (
        "SELECT h.scn FROM x d CROSS JOIN (SELECT d.ORA_ROWSCN AS scn FROM y d) h",
        'SELECT D_2.ORA_ROWSCN AS "SCN" FROM "X" "D" CROSS JOIN "Y" "D_2"',
    ),
    (
        "SELECT h.scn FROM x a CROSS JOIN (SELECT ORA_ROWSCN AS scn FROM y b) h",
        'SELECT B.ORA_ROWSCN AS "SCN" FROM "X" "A" CROSS JOIN "Y" "B"',
    ),
):
    with self.subTest(sql=sql):
        self.assertEqual(
            optimize(sql, schema=schema, dialect="oracle").sql("oracle"), expected
        )
schema = {"dual": {"dummy": "VARCHAR"}}
for sql in (
    'SELECT h."ORA_ROWSCN" FROM (SELECT 1 AS "ORA_ROWSCN" FROM dual) h',
    'WITH h("ORA_ROWSCN") AS (SELECT 1 FROM dual) SELECT "ORA_ROWSCN" FROM h',
):
    with self.subTest(sql=sql):
        self.assertEqual(
            optimize(sql, schema=schema, dialect="oracle").sql("oracle"),
            'SELECT 1 AS "ORA_ROWSCN" FROM "DUAL" "DUAL"',
        )
ast = self.validate_identity(
    'SELECT d."ORA_ROWSCN", h."ORA_ROWSCN" FROM dual d '
    'CROSS JOIN (SELECT 1 AS "ORA_ROWSCN" FROM dual) h'
)
qualified = qualify(ast, schema=schema, dialect="oracle", isolate_tables=True)
self.assertIsInstance(qualified.selects[0].this, exp.Pseudocolumn)
self.assertIs(type(qualified.selects[1].this), exp.Column)
ast = self.validate_identity(
    'SELECT (SELECT h."ORA_ROWSCN" FROM dual) AS scn '
    'FROM (SELECT 7 AS "ORA_ROWSCN" FROM dual) h'
)
self.assertEqual(
    optimize(ast, schema=schema, dialect="oracle").sql("oracle"),
    'SELECT (SELECT 7 AS "ORA_ROWSCN" FROM "DUAL" "DUAL") AS "SCN" FROM "DUAL" "DUAL_2"',
)
sql = "SELECT (SELECT ORA_ROWSCN FROM (SELECT dummy FROM dual) v) AS scn FROM dual h"
optimized = optimize(sql, schema=schema, dialect="oracle")
self.assertEqual(optimized.find(exp.Pseudocolumn).table, "H")
for sql in (
    "SELECT h.ORA_ROWSCN FROM (SELECT dummy FROM dual) h",
    "SELECT ORA_ROWSCN FROM (SELECT 1 AS ORA_ROWSCN FROM dual) a "
    "CROSS JOIN (SELECT 2 AS ORA_ROWSCN FROM dual) b CROSS JOIN dual d",
):
    with self.subTest(sql=sql), self.assertRaises(OptimizeError):
        optimize(sql, schema=schema, dialect="oracle")
ast = self.validate_identity(
    "WITH t AS (SELECT 1 AS COL) SELECT col, ROWID FROM t WHERE ROWNUM = 1"
)
ast = self.validate_identity("SELECT dummy, ORA_ROWSCN FROM dual WHERE ORA_ROWSCN > 0")
self.assertEqual(
    qualify(ast, schema=schema, dialect="oracle").sql("oracle"),
    'SELECT "DUAL"."DUMMY" AS "DUMMY", ORA_ROWSCN AS "ORA_ROWSCN" '
    'FROM "DUAL" "DUAL" WHERE ORA_ROWSCN > 0',
)
for connect in ("", " CONNECT BY LEVEL <= 1"):
    with self.subTest(connect=connect):
        ast = self.validate_identity(
            'SELECT h.CONNECT_BY_ISLEAF, "CONNECT_BY_ISCYCLE" FROM ('
            "SELECT CONNECT_BY_ISLEAF, CONNECT_BY_ISCYCLE FROM dual "
            f"CONNECT BY NOCYCLE PRIOR dummy = dummy) h{connect}"
        )
        self.assertEqual(
            qualify(ast, schema=schema, dialect="oracle").sql("oracle"),
            'SELECT "H"."CONNECT_BY_ISLEAF" AS "CONNECT_BY_ISLEAF", '
            '"H"."CONNECT_BY_ISCYCLE" AS "CONNECT_BY_ISCYCLE" FROM ('
            'SELECT CONNECT_BY_ISLEAF AS "CONNECT_BY_ISLEAF", '
            'CONNECT_BY_ISCYCLE AS "CONNECT_BY_ISCYCLE" FROM "DUAL" "DUAL" '
            f'CONNECT BY NOCYCLE PRIOR "DUAL"."DUMMY" = "DUAL"."DUMMY") "H"{connect}',
        )
self.validate_all(
    "SELECT USER, UID",
    read={"redshift": "SELECT CURRENT_USER, CURRENT_USER_ID"},
    write={"redshift": "SELECT CURRENT_USER, CURRENT_USER_ID"},
)
ast = self.validate_identity(
    'SELECT "USER", "UID", current_user FROM (SELECT USER, UID, 1 AS current_user FROM dual) t'
)
self.assertEqual(
    qualify(ast, dialect="oracle").sql("oracle"),
    'SELECT "T"."USER" AS "USER", "T"."UID" AS "UID", "T"."CURRENT_USER" AS "CURRENT_USER" '
    'FROM (SELECT USER AS "USER", UID AS "UID", 1 AS "CURRENT_USER" FROM "DUAL" "DUAL") "T"',
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-1ff6e96406

- Commit: `1ff6e96406` 2026-12-02: fix(mysql): infer integer literal types by value for MySQL, Doris, SingleStore, and StarRocks (#9422)
- Size: L · 176 code lines in 9 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **drop**: Both reviewers: the tests pin 12 per-dialect type results that the agent would have to fit point by point (176 lines across 9 files).

Decision: drop

~~~~text
# Infer integer literal types by value for MySQL, Doris, SingleStore, and StarRocks

Type: bug report. Area: mysql.

These checks fail on the current code:

```python
self.validate_identity("SELECT -+128, +-128")
```

Result:

```
Now:      SELECT -128, -128
Expected: SELECT -+128, +-128
```

```python
self.validate_identity("SELECT -+9223372036854775809, +-9223372036854775809")
```

Result:

```
Now:      SELECT -9223372036854775809, -9223372036854775809
Expected: SELECT -+9223372036854775809, +-9223372036854775809
```

Case: `(dialect='mysql', sql='18446744073709551616')`

```python
self.assertTrue(result.is_type(expected), result.type)
```

Result:

```
AssertionError: False is not true : INT
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("SELECT -+128, +-128")
self.validate_identity("SELECT -+9223372036854775809, +-9223372036854775809")
# Rejected literals have no result type. For DECIMAL results, only the base
# type is inferred until parameterized decimal coercion is supported.
for dialect, sql, expected in (
    ("mysql", str(2**64), exp.DType.DECIMAL),
    ("singlestore", str(2**64), exp.DType.DECIMAL),
    ("mysql", "-9223372036854775809", exp.DType.DECIMAL),
    ("singlestore", "-9223372036854775809", exp.DType.DECIMAL),
    ("mysql", "-(9223372036854775809)", exp.DType.DECIMAL),
    ("singlestore", "-(9223372036854775809)", exp.DType.BIGINT),
    ("mysql", "-(-2147483648)", exp.DType.DECIMAL),
    ("mysql", "-(-0)", exp.DType.BIGINT),
    ("doris", str(2**127), exp.DType.UNKNOWN),
    ("starrocks", str(2**127), exp.DType.UNKNOWN),
    ("starrocks", str(2**127 + 1), exp.DType.DECIMAL),
    ("starrocks", f"-(-{2**127})", exp.DType.UNKNOWN),
):
    with self.subTest(dialect=dialect, sql=sql):
        result = annotate_types(parse_one(sql, dialect=dialect), dialect=dialect)
        self.assertTrue(result.is_type(expected), result.type)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c321d9fd48

- Commit: `c321d9fd48` 2026-12-02: feat(presto): translate Joda zone offsets in FORMAT_DATETIME (#9470)
- Size: S · 6 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Translate Joda zone offsets in FORMAT_DATETIME

Type: feature request. Area: presto.

This check fails on the current code:

Case: `[FORMAT_DATETIME(t, 'y-MM-dd HH:mm:ss.SSS Z') -> bigquery]`

Result:

```
Got one of these, the test wants the other:
  FORMAT_DATETIME(t, 'y-MM-dd HH:mm:ss.SSS Z')
  FORMAT_DATE('%-Y-%m-%d %H:%M:%E3S %z', t)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_all(
    "FORMAT_DATETIME(t, 'y-MM-dd HH:mm:ss.SSS Z')",
    write={
        "bigquery": "FORMAT_DATE('%-Y-%m-%d %H:%M:%E3S %z', t)",
        "trino": "FORMAT_DATETIME(t, 'y-MM-dd HH:mm:ss.SSS Z')",
    },
)
# Empty formats, and formats with quoted text, a literal % or a field without a mapping,
# are left as is
for fmt in (
    "",
    "yyyy-MM-dd''T''HH",
    "%Y",
    "yyy",
    "DD",
    "yyyyy",
    "G",
    "d MMM yyyy",
    "SSS",
    "ss.SSSSSS",
    "HH:mm z",
    "HH:mm ZZ",
    "HH:mm ZZZ",
):
    with self.subTest(fmt=fmt):
        expression = self.validate_identity(f"FORMAT_DATETIME(t, '{fmt}')")
        self.assertIsInstance(expression, exp.Anonymous)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-471d31dd99

- Commit: `471d31dd99` 2026-12-02: fix: correct ISO weekday numbering in Spark and SingleStore (#9471)
- Size: S · 6 code lines in 2 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Correct ISO weekday numbering in Spark and SingleStore

Type: bug report.

These checks fail on the current code:

Case: `[DAY_OF_WEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) -> spark]`

Result:

```
Now:      ((DAYOFWEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) % 7) + 1)
Expected: ((DAYOFWEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) + 5) % 7 + 1)
```

Case: `[ -> SELECT ((DAYOFWEEK('2014-04-18') + 5) % 7 + 1)]`

Result:

```
Now:      SELECT ((DAYOFWEEK('2014-04-18') % 7) + 1)
Expected: SELECT ((DAYOFWEEK('2014-04-18') + 5) % 7 + 1)
```

Case: `[SELECT DAYOFWEEKISO('2024-01-15'::DATE) -> databricks]`

Result:

```
Now:      SELECT ((DAYOFWEEK(CAST('2024-01-15' AS DATE)) % 7) + 1)
Expected: SELECT ((DAYOFWEEK(CAST('2024-01-15' AS DATE)) + 5) % 7 + 1)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_all(
    "DAY_OF_WEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP))",
    read={
        "duckdb": "ISODOW(CAST('2012-08-08 01:00:00' AS TIMESTAMP))",
    },
    write={
        "spark": "((DAYOFWEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) + 5) % 7 + 1)",
        "presto": "DAY_OF_WEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP))",
        "duckdb": "ISODOW(CAST('2012-08-08 01:00:00' AS TIMESTAMP))",
    },
)
self.validate_all(
    "SELECT ((DAYOFWEEK('2014-04-18') + 5) % 7 + 1)",
    read={
        "singlestore": "SELECT ((DAYOFWEEK('2014-04-18') + 5) % 7 + 1)",
        "": "SELECT DAYOFWEEK_ISO('2014-04-18')",
    },
)
self.validate_all(
    "SELECT DAYOFWEEKISO('2024-01-15'::DATE)",
    write={
        "databricks": "SELECT ((DAYOFWEEK(CAST('2024-01-15' AS DATE)) + 5) % 7 + 1)",
        "snowflake": "SELECT DAYOFWEEKISO(CAST('2024-01-15' AS DATE))",
        "duckdb": "SELECT ISODOW(CAST('2024-01-15' AS DATE))",
    },
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-1f6b51a1b8

- Commit: `1f6b51a1b8` 2026-12-02: fix(postgres): generate STRUCT as ROW (#9469)
- Size: M · 17 code lines in 3 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Generate STRUCT as ROW

Type: bug report. Area: postgres.

These checks fail on the current code:

Case: `[bigquery -> SELECT ROW(1, 2)]`

Result:

```
Got one of these, the test wants the other:
  SELECT STRUCT(1 AS x, 2 AS y)
  SELECT ROW(1, 2)
```

Case: `[clickhouse -> SELECT ROW(1, 2)]`

Result:

```
Got one of these, the test wants the other:
  SELECT STRUCT(1 AS x, 2 AS y)
  SELECT ROW(1, 2)
```

Case: `[trino -> SELECT ROW(1, 2)]`

Result:

```
Now:      SELECT STRUCT(1, 2)
Expected: SELECT ROW(1, 2)
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_identity("WITH t AS (SELECT 7 AS struct) SELECT STRUCT(t) FROM t")
self.validate_all(
    "SELECT ROW(1, 2)",
    read={
        "bigquery": "SELECT STRUCT(1 AS x, 2 AS y)",
        "clickhouse": "SELECT tuple(1 AS x, 2 AS y)",
        "trino": "SELECT ROW(1, 2)",
    },
)
for read, sql in (
    ("bigquery", "SELECT STRUCT(1 AS x, 2 AS y)"),
    ("clickhouse", "SELECT tuple(1 AS x, 2 AS y)"),
):
    with self.subTest(read=read), self.assertRaises(UnsupportedError):
        parse_one(sql, read=read).sql(self.dialect, unsupported_level=ErrorLevel.RAISE)
self.assertEqual(
    parse_one("SELECT ROW(1, 2)", read="trino").sql(
        self.dialect, unsupported_level=ErrorLevel.RAISE
    ),
    "SELECT ROW(1, 2)",
)
with self.assertRaises(UnsupportedError):
    parse_one("SELECT STRUCT(1, 2)", read="bigquery").sql(
        self.dialect, unsupported_level=ErrorLevel.RAISE
    )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-a7124cf8e6

- Commit: `a7124cf8e6` 2026-12-02: fix(duckdb): handle dynamic time zones in BigQuery TIMESTAMP (#9448)
- Size: M · 46 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Handle dynamic time zones in BigQuery TIMESTAMP

Type: bug report. Area: duckdb.

These checks fail on the current code:

Case: `[SELECT TIMESTAMP(DATETIME '2024-01-15 12:00:00', tz) FROM (SELECT '+05:30' AS tz) -> duckdb]`

Result:

```
Got one of these, the test wants the other:
  SELECT TIMESTAMP(CAST('2024-01-15 12:00:00' AS TIMESTAMP), tz) FROM (SELECT '+05:30' AS tz)
  SELECT CAST('2024-01-15 12:00:00' AS TIMESTAMP) AT TIME ZONE REGEXP_REPLACE(tz, '^(?:UTC)?([+-])', 'GMT\1') FROM (SELECT '+05:30' AS tz)
```

Case: `[SELECT TIMESTAMP(dt, '-03:30') FROM t -> duckdb]`

Result:

```
Got one of these, the test wants the other:
  SELECT TIMESTAMP(dt, '-03:30') FROM t
  SELECT CAST(dt AS TIMESTAMP) AT TIME ZONE 'GMT-03:30' FROM t
```

Case: `[SELECT TIMESTAMP(dt, CONCAT('America/', city)) FROM t -> duckdb]`

Result:

```
Got one of these, the test wants the other:
  SELECT TIMESTAMP(dt, 'America/' || city) FROM t
  SELECT CAST(dt AS TIMESTAMP) AT TIME ZONE REGEXP_REPLACE('America/' || city, '^(?:UTC)?([+-])', 'GMT\1') FROM t
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
self.validate_all(
    "SELECT TIMESTAMP(DATETIME '2024-01-15 12:00:00', tz) FROM (SELECT '+05:30' AS tz)",
    write={
        "duckdb": "SELECT CAST('2024-01-15 12:00:00' AS TIMESTAMP) AT TIME ZONE "
        r"REGEXP_REPLACE(tz, '^(?:UTC)?([+-])', 'GMT\1') FROM (SELECT '+05:30' AS tz)"
    },
)
self.validate_all(
    "SELECT TIMESTAMP(dt, '-03:30') FROM t",
    write={"duckdb": "SELECT CAST(dt AS TIMESTAMP) AT TIME ZONE 'GMT-03:30' FROM t"},
)
self.validate_all(
    "SELECT TIMESTAMP(dt, CONCAT('America/', city)) FROM t",
    write={
        "duckdb": "SELECT CAST(dt AS TIMESTAMP) AT TIME ZONE "
        r"REGEXP_REPLACE('America/' || city, '^(?:UTC)?([+-])', 'GMT\1') FROM t"
    },
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-b930f0dc17

- Commit: `b930f0dc17` 2026-12-02: fix(duckdb): transpile BigQuery CURRENT_DATETIME [CODEX] (#9447)
- Size: M · 18 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Transpile BigQuery CURRENT_DATETIME

Type: bug report. Area: duckdb.

These checks fail on the current code:

Case: `[bigquery -> SELECT CURRENT_TIMESTAMP AT TIME ZONE 'UTC']`

Result:

```
Got one of these, the test wants the other:
  SELECT CURRENT_DATETIME()
  SELECT CURRENT_TIMESTAMP AT TIME ZONE 'UTC'
```

Case: `[bigquery -> SELECT CURRENT_TIMESTAMP AT TIME ZONE 'America/Chicago']`

Result:

```
Got one of these, the test wants the other:
  SELECT CURRENT_DATETIME('America/Chicago')
  SELECT CURRENT_TIMESTAMP AT TIME ZONE 'America/Chicago'
```

Case: `[bigquery -> SELECT CURRENT_TIMESTAMP AT TIME ZONE 'GMT+05:30']`

Result:

```
Now:      SELECT CURRENT_DATETIME('+05:30')
Expected: SELECT CURRENT_TIMESTAMP AT TIME ZONE 'GMT+05:30'
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
for source in ("SELECT CURRENT_DATETIME", "SELECT CURRENT_DATETIME()"):
    self.validate_all(
        "SELECT CURRENT_TIMESTAMP AT TIME ZONE 'UTC'", read={"bigquery": source}
    )
self.validate_all(
    "SELECT CURRENT_TIMESTAMP AT TIME ZONE 'America/Chicago'",
    read={"bigquery": "SELECT CURRENT_DATETIME('America/Chicago')"},
)
for zone in ("+05:30", "UTC+05:30"):
    self.validate_all(
        "SELECT CURRENT_TIMESTAMP AT TIME ZONE 'GMT+05:30'",
        read={"bigquery": f"SELECT CURRENT_DATETIME('{zone}')"},
    )
self.validate_all(
    r"SELECT CURRENT_TIMESTAMP AT TIME ZONE REGEXP_REPLACE(tz, '^(?:UTC)?([+-])', 'GMT\1') "
    "FROM (SELECT 'UTC-03:30' AS tz)",
    read={"bigquery": "SELECT CURRENT_DATETIME(tz) FROM (SELECT 'UTC-03:30' AS tz)"},
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-b98a218191

- Commit: `b98a218191` 2026-12-01: fix(clickhouse): normalize dateDiff unit aliases (#9463)
- Size: M · 46 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Both reviewers: fully specified, labels correct, nothing gives the fix away.

Decision: keep

~~~~text
# Normalize dateDiff unit aliases

Type: bug report. Area: clickhouse.

These checks fail on the current code:

Case: `(alias='ns')`

```python
self.validate_identity(
    f"SELECT dateDiff('{alias}', {dates})", f"SELECT DATE_DIFF({unit}, {dates})"
)
```

Result:

```
Got one of these, the test wants the other:
  SELECT DATE_DIFF(NANOSECOND, CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE))
  SELECT DATE_DIFF(NS, CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE))
```

Case: `(alias='u')`

```python
self.validate_identity(
    f"SELECT dateDiff('{alias}', {dates})", f"SELECT DATE_DIFF({unit}, {dates})"
)
```

Result:

```
Got one of these, the test wants the other:
  SELECT DATE_DIFF(MICROSECOND, CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE))
  SELECT DATE_DIFF(U, CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE))
```

Case: `(alias='ms')`

```python
self.validate_identity(
    f"SELECT dateDiff('{alias}', {dates})", f"SELECT DATE_DIFF({unit}, {dates})"
)
```

Result:

```
Got one of these, the test wants the other:
  SELECT DATE_DIFF(MILLISECOND, CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE))
  SELECT DATE_DIFF(MS, CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE))
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
dates = "CAST('2024-01-31' AS DATE), CAST('2024-02-29' AS DATE)"
for alias, unit in (
    ("ns", "NANOSECOND"),
    ("u", "MICROSECOND"),
    ("ms", "MILLISECOND"),
    ("ss", "SECOND"),
    ("n", "MINUTE"),
    ("hh", "HOUR"),
    ("dd", "DAY"),
    ("wk", "WEEK"),
    ("weeks", "WEEK"),
    ("m", "MONTH"),
    ("M", "MONTH"),
    ("mm", "MONTH"),
    ("q", "QUARTER"),
    ("yy", "YEAR"),
):
    with self.subTest(alias=alias):
        self.validate_identity(
            f"SELECT dateDiff('{alias}', {dates})", f"SELECT DATE_DIFF({unit}, {dates})"
        )
for name in ("date_diff", "timestampDiff", "TIMESTAMP_DIFF"):
    self.validate_all(
        f"SELECT {name}(m, {dates})",
        write={
            "clickhouse": f"SELECT DATE_DIFF(MONTH, {dates})",
            "duckdb": f"SELECT DATE_DIFF('MONTH', {dates})",
        },
    )
self.validate_identity(f"SELECT DATE_DIFF(CONCAT('m', 'm'), {dates}, 'UTC')")
for column in ('"m"', "t.m", "us", "u"):
    self.validate_identity(
        f"SELECT DATE_DIFF({column}, {dates}) FROM (SELECT 'day' AS m, 'day' AS us, 'day' AS u) AS t"
    )
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-b08c2e47d7

- Commit: `b08c2e47d7` 2026-12-01: fix(optimizer): scope subqueries in UNNEST expressions (#9462)
- Size: S · 4 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Note: one fixture case for DuckDB isn't graded; the graded part is clear.

Decision: keep

~~~~text
# Scope subqueries in UNNEST expressions

Type: bug report. Area: optimizer.

This check fails on the current code:

```python
self.assertEqual(
    [[table.name for table in scope.tables] for scope in traverse_scope(ast)],
    [["y"], ["x"]],
)
```

Result:

```
AssertionError: Lists differ: [['x']] != [['y'], ['x']]
```

All of these checks must pass after your change. Helper methods such as validate_identity compare the generated SQL with the expected text. Where an existing test disagrees with these checks, these checks win.

```python
ast = parse_one("SELECT IF(a IN UNNEST(b), 1, 0) AS c FROM t", dialect="bigquery")
ast = parse_one(
    "SELECT a FROM x WHERE a IN UNNEST((SELECT ARRAY_AGG(b) FROM y))", dialect="bigquery"
)
self.assertEqual(
    [[table.name for table in scope.tables] for scope in traverse_scope(ast)],
    [["y"], ["x"]],
)
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~
