# Task review: sqlglot (29 tasks)

For each task, read the prompt the agent will get, then set `Decision:` to `keep` or `drop`. You may edit the prompt inside its ~~~~ block; edits are leak-checked again on apply. Drop a task if the prompt gives away the fix, is too vague to act on, or the reproduction looks wrong.

## sqlglot-c8f86a3919

- Commit: `c8f86a3919` 2026-12-04: fix(lineage): resolve columns inside parenthesized queries (#9504)
- Size: M · 29 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-3bf93e9181

- Commit: `3bf93e9181` 2026-12-04: fix(doris): generate CURRENT_CATALOG with parentheses
- Size: S · 9 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Generate CURRENT_CATALOG with parentheses

Type: bug report. Area: doris.

This check fails on the current code:

```python
self.validate_identity("SELECT CURRENT_CATALOG()")
```

Result:

```
AssertionError: 'SELECT CURRENT_CATALOG()' != 'SELECT CURRENT_CATALOG'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-f33d7b6d88

- Commit: `f33d7b6d88` 2026-12-04: fix(doris): preserve TIMESTAMPTZ and its precision
- Size: S · 9 code lines in 1 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 3 of 3

Decision: pending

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
AssertionError: 'CAST(a AS DATETIME)' != 'CAST(a AS TIMESTAMPTZ)'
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
AssertionError: "CAST('2020-01-01 12:13:14-08:00' AS DATETIME)" != "CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)"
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
AssertionError: 'CAST(col AS DATETIME)' != 'CAST(col AS TIMESTAMPTZ)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-f517592352

- Commit: `f517592352` 2026-12-04: fix(exasol): recognize ^= as a not-equal operator
- Size: S · 1 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-647920df8d

- Commit: `647920df8d` 2026-12-04: fix(bigquery): give a FROM-less SELECT a single-row source (#9501)
- Size: M · 22 code lines in 1 file(s)
- Held-back tests: 5 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 5 of 5

Decision: pending

~~~~text
# Give a FROM-less SELECT a single-row source

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[SELECT ARRAY_AGG(x ORDER BY x) -> bigquery]`

Result:

```
AssertionError: 'SELECT ARRAY_AGG(x ORDER BY x)' != 'SELECT ARRAY_AGG(x ORDER BY x) FROM (SELECT 1)'
```

Case: `[SELECT ARRAY_AGG(DISTINCT x ORDER BY x) -> bigquery]`

Result:

```
AssertionError: 'SELECT ARRAY_AGG(DISTINCT x ORDER BY x)' != 'SELECT ARRAY_AGG(DISTINCT x ORDER BY x) FROM (SELECT 1)'
```

Case: `[SELECT ARRAY_AGG(x ORDER BY col1 ASC, col2 DESC) -> bigquery]`

Result:

```
AssertionError: 'SELECT ARRAY_AGG(x ORDER BY col1 ASC, col2 DESC)' != 'SELECT ARRAY_AGG(x ORDER BY col1 ASC, col2 DESC) FROM (SELECT 1)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-8883188b8e

- Commit: `8883188b8e` 2026-12-04: fix(bigquery): diff TIMESTAMPs through DATETIME for WEEK and longer units (#9482)
- Size: L · 80 code lines in 1 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 2 of 2

Decision: pending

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
AssertionError: 'SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAS[38 chars]EEK)' != 'SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), WEEK)'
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
AssertionError: 'SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAS[46 chars]AY))' != 'SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), WEEK(MONDAY))'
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
AssertionError: 'SELECT DATE_DIFF(CAST(CURRENT_TIMESTAMP() AS DATETIME), CAS[41 chars]EEK)' != 'SELECT DATE_DIFF(CURRENT_TIMESTAMP(), TIMESTAMP_SECONDS(t), ISOWEEK)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-412e69ce2e

- Commit: `412e69ce2e` 2026-12-04: fix(duckdb): preserve slices with omitted start (#9491)
- Size: M · 26 code lines in 3 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 3 of 3

Decision: pending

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
AssertionError: 'SELECT [2][3] FROM t' != 'SELECT [2][:n] FROM t'
```

Case: `(sql='SELECT [arr[:n], [:n]] FROM t')`

```python
self.assertEqual(exp.replace_placeholders(expression, n=2).sql("duckdb"), expected)
```

Result:

```
AssertionError: 'SELECT [arr[3], [2]] FROM t' != 'SELECT [arr[:n], [2]] FROM t'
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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-8acc3190d5

- Commit: `8acc3190d5` 2026-12-04: fix(bigquery): keep DIV operands grouped when transpiling (#9483)
- Size: M · 46 code lines in 4 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Keep DIV operands grouped when transpiling

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[SELECT DIV(7 - 1, 2) -> duckdb] (source='DIV(7 - 1, 2)')`

Result:

```
AssertionError: 'SELECT 7 - 1 // 2' != 'SELECT (7 - 1) // 2'
```

Case: `[SELECT DIV(7 - 1, 2) -> snowflake] (source='DIV(7 - 1, 2)')`

Result:

```
AssertionError: 'SELECT CAST(TRUNC(7 - 1 / 2) AS BIGINT)' != 'SELECT CAST(TRUNC((7 - 1) / 2) AS BIGINT)'
```

Case: `[SELECT DIV(a, b + 1) -> duckdb] (source='DIV(a, b + 1)')`

Result:

```
AssertionError: 'SELECT a // b + 1' != 'SELECT a // (b + 1)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-e4bc3c45cc

- Commit: `e4bc3c45cc` 2026-12-03: fix(duckdb): preserve bare JSON keys (#9494)
- Size: M · 19 code lines in 1 file(s)
- Held-back tests: 4 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 4 of 4

Decision: pending

~~~~text
# Preserve bare JSON keys

Type: bug report. Area: duckdb.

These checks fail on the current code:

```python
self.validate_identity("SELECT a -> 'it''s' FROM t", """SELECT a -> '$."it''s"' FROM t""")
```

Result:

```
AssertionError: 'SELECT a -> \'$."it\'\'s"\' FROM t' != "SELECT a -> 'it''s' FROM t"
```

Case: `[SELECT j -> 'a.b' FROM t -> duckdb] (key='a.b', template="j -> '{key}'")`

Result:

```
AssertionError: "SELECT j -> '$.a.b' FROM t" != 'SELECT j -> \'$."a.b"\' FROM t'
```

Case: `[SELECT j -> 'a.b' FROM t -> postgres] (key='a.b', template="j -> '{key}'")`

Result:

```
AssertionError: "SELECT JSON_EXTRACT_PATH(j, 'a', 'b') FROM t" != "SELECT JSON_EXTRACT_PATH(j, 'a.b') FROM t"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-dd9fd6c76e

- Commit: `dd9fd6c76e` 2026-12-03: feat(trino): support named EXECUTE statements (#9492)
- Size: M · 36 code lines in 2 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 3 of 3

Decision: pending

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c4f748e0d5

- Commit: `c4f748e0d5` 2026-12-03: fix(expressions): preserve negative decimal literal precision (#9493)
- Size: S · 2 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-52df48f7eb

- Commit: `52df48f7eb` 2026-12-03: fix(snowflake): DIV0NULL returns NULL for NULL dividend (#9427)
- Size: S · 6 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# DIV0NULL returns NULL for NULL dividend

Type: bug report. Area: snowflake.

These checks fail on the current code:

Case: `[DIV0NULL(foo, bar) -> snowflake]`

Result:

```
AssertionError: 'IFF(bar = 0 OR bar IS NULL, 0, foo / bar)' != 'IFF(bar = 0 OR bar IS NULL, IFF(foo IS NULL, NULL, 0), foo / bar)'
```

Case: `[DIV0NULL(foo, bar) -> sqlite]`

Result:

```
AssertionError: 'IIF([13 chars]r IS NULL, 0, CAST(foo AS REAL) / bar)' != 'IIF([13 chars]r IS NULL, IIF(foo IS NULL, NULL, 0), CAST(foo AS REAL) / bar)'
```

Case: `[DIV0NULL(foo, bar) -> presto]`

Result:

```
AssertionError: 'IF(b[13 chars] IS NULL, 0, CAST(foo AS DOUBLE) / bar)' != 'IF(b[13 chars] IS NULL, IF(foo IS NULL, NULL, 0), CAST(foo AS DOUBLE) / bar)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-71afc41366

- Commit: `71afc41366` 2026-12-03: fix(optimizer): preserve time when folding date intervals (#9485)
- Size: L · 55 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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
AssertionError: "CAST('2024-01-31 12:00:00' AS DATE)" != "CAST('2024-01-31 12:00:00' AS TIMESTAMP)"
```

Case: `(dialect='duckdb', sql="INTERVAL 1 MINUTE + DATE '2024-01-31'")`

```python
self.assertEqual(simplified.sql(dialect), expected)
```

Result:

```
AssertionError: "CAST('2024-01-31 00:01:00' AS DATE)" != "CAST('2024-01-31 00:01:00' AS TIMESTAMP)"
```

Case: `(dialect='duckdb', sql="DATE '2024-01-31' - INTERVAL 24 HOUR")`

```python
self.assertEqual(simplified.sql(dialect), expected)
```

Result:

```
AssertionError: "CAST('2024-01-30' AS DATE)" != "CAST('2024-01-30' AS TIMESTAMP)"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-976ddf9a80

- Commit: `976ddf9a80` 2026-12-03: fix(duckdb,postgres): parse 'ago' modifier in INTERVAL strings (#9436)
- Size: M · 42 code lines in 3 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 3 of 3

Decision: pending

~~~~text
# Parse 'ago' modifier in INTERVAL strings

Type: bug report. Area: duckdb,postgres.

These checks fail on the current code:

Case: `[SELECT DATE '2024-01-10' + INTERVAL '- 1 day' -> mysql] (literal='- 1 day')`

Result:

```
AssertionError: "SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' DAY" != "SELECT CAST('2024-01-10' AS DATE) + INTERVAL '-1' DAY"
```

Case: `[SELECT DATE '2024-01-10' + INTERVAL 'P1M' AS delta -> mysql] (literal='P1M')`

Result:

```
AssertionError: "SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' MINUTE AS delta" != "SELECT CAST('2024-01-10' AS DATE) + INTERVAL '1' MONTH AS delta"
```

```python
self.validate_identity("SELECT INTERVAL 'PT1.S'", "SELECT INTERVAL '1 SECOND'")
```

Result:

```
AssertionError: "SELECT INTERVAL '1 SECOND'" != "SELECT INTERVAL 'PT1.S'"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-21d0e1832f

- Commit: `21d0e1832f` 2026-12-03: fix(duckdb): preserve null values for Snowflake MAX_BY and MIN_BY (#9484)
- Size: L · 84 code lines in 5 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 2 of 2

Decision: pending

~~~~text
# Preserve null values for Snowflake MAX_BY and MIN_BY

Type: bug report. Area: duckdb.

These checks fail on the current code:

```python
self.validate_identity(f"ARG_{name}_NULL(DISTINCT v, ts)")
```

Result:

```
AssertionError: 'ARG_[13 chars]INCT v, ts)' != 'ARG_[13 chars]INCT CASE WHEN v IS NULL THEN NULL WHEN ts IS [28 chars]END)'
```

Case: `[duckdb -> SELECT MAX_BY(v, ts), MIN_BY(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t]`

Result:

```
AssertionError: "SELECT ARG_MAX_NULL(v, ts), ARG_MIN_NULL(v, -ts)[60 chars]AS t" != "SELECT MAX_BY(v, ts), MIN_BY(v, -ts) FROM (SELEC[48 chars]AS t"
```

Case: `[SELECT MAX_BY(v, ts), MIN_BY(v, -ts) FROM (SELECT NULL AS v, 2 AS ts UNION ALL SELECT 'old', 1) AS t -> duckdb]`

Result:

```
AssertionError: "SELECT ARG_MAX(v, ts), ARG_MIN(v, -ts) FROM (SELECT NUL[43 chars]AS t" != "SELECT ARG_MAX_NULL(v, ts), ARG_MIN_NULL(v, -ts) FROM ([53 chars]AS t"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-9e0aaf1546

- Commit: `9e0aaf1546` 2026-12-03: fix(clickhouse): preserve dateDiff boundary counts
- Size: S · 4 code lines in 1 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 2 of 2

Decision: pending

~~~~text
# Preserve dateDiff boundary counts

Type: bug report. Area: clickhouse.

These checks fail on the current code:

Case: `[DATE_DIFF(DAY, a, b) -> presto]`

Result:

```
AssertionError: "DATE_DIFF('DAY', a, b)" != "DATE_DIFF('DAY', DATE_TRUNC('DAY', a), DATE_TRUNC('DAY', b))"
```

Case: `[SELECT dateDiff(m, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE)) -> doris]`

Result:

```
AssertionError: "SELE[19 chars]NTH, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE))" != "SELE[19 chars]NTH, DATE_TRUNC(CAST('2021-12-29' AS DATE), 'M[52 chars]H'))"
```

Case: `[SELECT date_diff(m, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE)) -> doris]`

Result:

```
AssertionError: "SELE[19 chars]NTH, CAST('2021-12-29' AS DATE), CAST('2022-01-01' AS DATE))" != "SELE[19 chars]NTH, DATE_TRUNC(CAST('2021-12-29' AS DATE), 'M[52 chars]H'))"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-6368089af0

- Commit: `6368089af0` 2026-12-03: fix(doris): preserve the separator in GROUP_CONCAT with DISTINCT
- Size: S · 10 code lines in 3 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Preserve the separator in GROUP_CONCAT with DISTINCT

Type: bug report. Area: doris.

This check fails on the current code:

```python
self.validate_identity("SELECT GROUP_CONCAT(DISTINCT x, '|') FROM t")
```

Result:

```
AssertionError: "SELECT GROUP_CONCAT(DISTINCT x, '|') FROM t" != "SELECT GROUP_CONCAT(DISTINCT x, '|', ',') FROM t"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-0c6ca32315

- Commit: `0c6ca32315` 2026-12-03: fix(clickhouse): distinguish approximate and exact quantiles
- Size: M · 45 code lines in 3 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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
AssertionError: 'SELECT APPROX_QUANTILE(1, [0.5])' != 'SELECT quantiles(0.5)(1)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c87f34221f

- Commit: `c87f34221f` 2026-12-03: fix(clickhouse): preserve DAY_OF_WEEK alias arguments
- Size: S · 3 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Preserve DAY_OF_WEEK alias arguments

Type: bug report. Area: clickhouse.

This check fails on the current code:

```python
self.validate_identity("DAY_OF_WEEK(x)", "toDayOfWeek(x)")
```

Result:

```
AssertionError: 'toDayOfWeek(x)' != 'toDayOfWeek(x, 3)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-96f87cf54a

- Commit: `96f87cf54a` 2026-12-03: fix(bigquery): cast the DATETIME side of a comparison with a TIMESTAMP (#9461)
- Size: M · 37 code lines in 2 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Cast the DATETIME side of a comparison with a TIMESTAMP

Type: bug report. Area: bigquery.

These checks fail on the current code:

Case: `[trino -> SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP) = CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)]`

Result:

```
AssertionError: "SELECT CAST('2026-11-14 05:00:00' AS DATETIME) = CAST[52 chars]AMP)" != "SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) A[71 chars]AMP)"
```

Case: `[trino -> SELECT CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP) = CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP)]`

Result:

```
AssertionError: "SELE[62 chars]) = CAST('2026-11-14 05:00:00' AS DATETIME)" != "SELE[62 chars]) = CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP)"
```

Case: `[trino -> SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) AS TIMESTAMP) <> CAST('2026-11-14 00:00:00 America/Los_Angeles' AS TIMESTAMP)]`

Result:

```
AssertionError: "SELECT CAST('2026-11-14 05:00:00' AS DATETIME) <> CAS[53 chars]AMP)" != "SELECT CAST(CAST('2026-11-14 05:00:00' AS DATETIME) A[72 chars]AMP)"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-d560443938

- Commit: `d560443938` 2026-12-03: fix(oracle): preserve built-in names during qualification [CODEX] (#9472)
- Size: L · 118 code lines in 9 file(s)
- Held-back tests: 4 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 4 of 4

Decision: pending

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-1ff6e96406

- Commit: `1ff6e96406` 2026-12-02: fix(mysql): infer integer literal types by value for MySQL, Doris, SingleStore, and StarRocks (#9422)
- Size: L · 176 code lines in 9 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 3 of 3

Decision: pending

~~~~text
# Infer integer literal types by value for MySQL, Doris, SingleStore, and StarRocks

Type: bug report. Area: mysql.

These checks fail on the current code:

```python
self.validate_identity("SELECT -+128, +-128")
```

Result:

```
AssertionError: 'SELECT -+128, +-128' != 'SELECT -128, -128'
```

```python
self.validate_identity("SELECT -+9223372036854775809, +-9223372036854775809")
```

Result:

```
AssertionError: 'SELECT -+9223372036854775809, +-9223372036854775809' != 'SELECT -9223372036854775809, -9223372036854775809'
```

Case: `(dialect='mysql', sql='18446744073709551616')`

```python
self.assertTrue(result.is_type(expected), result.type)
```

Result:

```
AssertionError: False is not true : INT
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c321d9fd48

- Commit: `c321d9fd48` 2026-12-02: feat(presto): translate Joda zone offsets in FORMAT_DATETIME (#9470)
- Size: S · 6 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Translate Joda zone offsets in FORMAT_DATETIME

Type: feature request. Area: presto.

This check fails on the current code:

Case: `[FORMAT_DATETIME(t, 'y-MM-dd HH:mm:ss.SSS Z') -> bigquery]`

Result:

```
AssertionError: "FORMAT_DATETIME(t, 'y-MM-dd HH:mm:ss.SSS Z')" != "FORMAT_DATE('%-Y-%m-%d %H:%M:%E3S %z', t)"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-471d31dd99

- Commit: `471d31dd99` 2026-12-02: fix: correct ISO weekday numbering in Spark and SingleStore (#9471)
- Size: S · 6 code lines in 2 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 3 of 3

Decision: pending

~~~~text
# Correct ISO weekday numbering in Spark and SingleStore

Type: bug report.

These checks fail on the current code:

Case: `[DAY_OF_WEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) -> spark]`

Result:

```
AssertionError: "((DAYOFWEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) % 7) + 1)" != "((DAYOFWEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP)) + 5) % 7 + 1)"
```

Case: `[ -> SELECT ((DAYOFWEEK('2014-04-18') + 5) % 7 + 1)]`

Result:

```
AssertionError: "SELECT ((DAYOFWEEK('2014-04-18') % 7) + 1)" != "SELECT ((DAYOFWEEK('2014-04-18') + 5) % 7 + 1)"
```

Case: `[SELECT DAYOFWEEKISO('2024-01-15'::DATE) -> databricks]`

Result:

```
AssertionError: "SELECT ((DAYOFWEEK(CAST('2024-01-15' AS DATE)) % 7) + 1)" != "SELECT ((DAYOFWEEK(CAST('2024-01-15' AS DATE)) + 5) % 7 + 1)"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-1f6b51a1b8

- Commit: `1f6b51a1b8` 2026-12-02: fix(postgres): generate STRUCT as ROW (#9469)
- Size: M · 17 code lines in 3 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 2 of 2

Decision: pending

~~~~text
# Generate STRUCT as ROW

Type: bug report. Area: postgres.

These checks fail on the current code:

Case: `[bigquery -> SELECT ROW(1, 2)]`

Result:

```
AssertionError: 'SELECT STRUCT(1 AS x, 2 AS y)' != 'SELECT ROW(1, 2)'
```

Case: `[clickhouse -> SELECT ROW(1, 2)]`

Result:

```
AssertionError: 'SELECT STRUCT(1 AS x, 2 AS y)' != 'SELECT ROW(1, 2)'
```

Case: `[trino -> SELECT ROW(1, 2)]`

Result:

```
AssertionError: 'SELECT STRUCT(1, 2)' != 'SELECT ROW(1, 2)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-a7124cf8e6

- Commit: `a7124cf8e6` 2026-12-02: fix(duckdb): handle dynamic time zones in BigQuery TIMESTAMP (#9448)
- Size: M · 46 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Handle dynamic time zones in BigQuery TIMESTAMP

Type: bug report. Area: duckdb.

These checks fail on the current code:

Case: `[SELECT TIMESTAMP(DATETIME '2024-01-15 12:00:00', tz) FROM (SELECT '+05:30' AS tz) -> duckdb]`

Result:

```
AssertionError: "SELECT TIMESTAMP(CAST('2024-01-15 12:00:00' AS T[39 chars] tz)" != "SELECT CAST('2024-01-15 12:00:00' AS TIMESTAMP) [85 chars] tz)"
```

Case: `[SELECT TIMESTAMP(dt, '-03:30') FROM t -> duckdb]`

Result:

```
AssertionError: "SELECT TIMESTAMP(dt, '-03:30') FROM t" != "SELECT CAST(dt AS TIMESTAMP) AT TIME ZONE 'GMT-03:30' FROM t"
```

Case: `[SELECT TIMESTAMP(dt, CONCAT('America/', city)) FROM t -> duckdb]`

Result:

```
AssertionError: "SELECT TIMESTAMP(dt, 'America/' || city) FROM t" != "SELECT CAST(dt AS TIMESTAMP) AT TIME ZONE REGEXP[60 chars]OM t"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-b930f0dc17

- Commit: `b930f0dc17` 2026-12-02: fix(duckdb): transpile BigQuery CURRENT_DATETIME [CODEX] (#9447)
- Size: M · 18 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

~~~~text
# Transpile BigQuery CURRENT_DATETIME

Type: bug report. Area: duckdb.

These checks fail on the current code:

Case: `[bigquery -> SELECT CURRENT_TIMESTAMP AT TIME ZONE 'UTC']`

Result:

```
AssertionError: 'SELECT CURRENT_DATETIME()' != "SELECT CURRENT_TIMESTAMP AT TIME ZONE 'UTC'"
```

Case: `[bigquery -> SELECT CURRENT_TIMESTAMP AT TIME ZONE 'America/Chicago']`

Result:

```
AssertionError: "SELECT CURRENT_DATETIME('America/Chicago')" != "SELECT CURRENT_TIMESTAMP AT TIME ZONE 'America/Chicago'"
```

Case: `[bigquery -> SELECT CURRENT_TIMESTAMP AT TIME ZONE 'GMT+05:30']`

Result:

```
AssertionError: "SELECT CURRENT_DATETIME('+05:30')" != "SELECT CURRENT_TIMESTAMP AT TIME ZONE 'GMT+05:30'"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-b98a218191

- Commit: `b98a218191` 2026-12-01: fix(clickhouse): normalize dateDiff unit aliases (#9463)
- Size: M · 46 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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
AssertionError: "SELECT DATE_DIFF(NANOSECOND, CAST('2024-01-31' AS DATE), CA[21 chars]TE))" != "SELECT DATE_DIFF(NS, CAST('2024-01-31' AS DATE), CAST('2024[13 chars]TE))"
```

Case: `(alias='u')`

```python
self.validate_identity(
    f"SELECT dateDiff('{alias}', {dates})", f"SELECT DATE_DIFF({unit}, {dates})"
)
```

Result:

```
AssertionError: "SELECT DATE_DIFF(MICROSECOND, CAST('2024-01-31' AS DATE), [23 chars]TE))" != "SELECT DATE_DIFF(U, CAST('2024-01-31' AS DATE), CAST('2024[13 chars]TE))"
```

Case: `(alias='ms')`

```python
self.validate_identity(
    f"SELECT dateDiff('{alias}', {dates})", f"SELECT DATE_DIFF({unit}, {dates})"
)
```

Result:

```
AssertionError: "SELECT DATE_DIFF(MILLISECOND, CAST('2024-01-31' AS DATE), C[22 chars]TE))" != "SELECT DATE_DIFF(MS, CAST('2024-01-31' AS DATE), CAST('2024[13 chars]TE))"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-b08c2e47d7

- Commit: `b08c2e47d7` 2026-12-01: fix(optimizer): scope subqueries in UNNEST expressions (#9462)
- Size: S · 4 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean
- Held-back tests with a captured failure: 1 of 1

Decision: pending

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~
