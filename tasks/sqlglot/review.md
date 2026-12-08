# Task review: sqlglot (29 tasks)

**What this is.** Each section below is one test task for a coding agent, made from a real
fix in the repo's history. The agent sees only the text in the grey box (the "prompt"), then has to fix the
library so the hidden tests pass. A bad prompt makes a bad test, so each one needs a check.

**What Claude did.** It read every prompt and filled in a recommendation: `Decision: keep` or `Decision: drop`,
with the reason just above it. Where a prompt was unclear or gave the answer away, it rewrote it
and says so in the reason.

**What you do.**
1. Skim the reasons. Change any `Decision:` you disagree with to `keep` or `drop`.
2. Optional: edit any prompt inside its box.
3. Put your name after `Reviewed by:` below. Until you do, the tasks can't be used.
4. Run `python -m bench.review apply review.md tasks.jsonl approved.jsonl` in this folder
   (or ask Claude to). It re-checks every prompt for leaks and writes the approved list.

**Drop a task if** the prompt gives away where or how to fix it, it's too vague to act on,
or the example looks wrong.

**Recommendations:** 22 keep, 7 keep (prompt rewritten).

Reviewed by: 

---

## sqlglot-c8f86a3919

- Commit: `c8f86a3919` 2026-12-04: fix(lineage): resolve columns inside parenthesized queries (#9504)
- Size: M · 29 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Prompt rewritten: the example used variables the agent never sees, so Claude wrote the setup in.

Decision: keep

~~~~text
# Resolve columns inside parenthesized queries

Type: bug report. Area: lineage.

Column lineage gives wrong or incomplete results when the query is wrapped in parentheses:

```python
schema = {"t": {"a": "INT"}, "u": {"b": "INT"}}
node = lineage("a", sql, schema=schema)
leaves = [n for n in node.walk() if not n.downstream]
```

| sql | leaf names now | expected |
|---|---|---|
| `(SELECT a FROM t)` | leaf is a Placeholder, not a Table | `['t.a']`, each leaf a Table |
| `((SELECT a FROM t)) ORDER BY (SELECT MAX(b) FROM u)` | `['u.b']` | `['t.a']` |
| `CREATE VIEW v AS (WITH c AS (SELECT a FROM t) SELECT a FROM c)` | `['c.a']` | `['t.a']` |
| `CREATE VIEW v AS ((SELECT a FROM t) UNION ALL (SELECT b FROM u))` | `['t.a']` | `['t.a', 'u.b']` |

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-3bf93e9181

- Commit: `3bf93e9181` 2026-12-04: fix(doris): generate CURRENT_CATALOG with parentheses
- Size: S · 9 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear, small fix. The example shows the wanted output, which is normal for this repo.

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
AssertionError: 'SELECT CURRENT_CATALOG()' != 'SELECT CURRENT_CATALOG'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-f33d7b6d88

- Commit: `f33d7b6d88` 2026-12-04: fix(doris): preserve TIMESTAMPTZ and its precision
- Size: S · 9 code lines in 1 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Prompt rewritten: removed a block of shared test-helper code that said nothing about the bug.

Decision: keep

~~~~text
# Preserve TIMESTAMPTZ and its precision

Type: bug report. Area: doris.

Generating Doris SQL turns TIMESTAMPTZ into DATETIME:

| Input | Doris output now | Expected |
|---|---|---|
| `CAST(a AS TIMESTAMPTZ)` | `CAST(a AS DATETIME)` | `CAST(a AS TIMESTAMPTZ)` |
| `TIME_STR_TO_TIME('2020-01-01 12:13:14-08:00', 'America/Los_Angeles')` | `CAST('2020-01-01 12:13:14-08:00' AS DATETIME)` | `CAST('2020-01-01 12:13:14-08:00' AS TIMESTAMPTZ)` |

The precision, as in `TIMESTAMPTZ(6)`, should be kept too.

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-f517592352

- Commit: `f517592352` 2026-12-04: fix(exasol): recognize ^= as a not-equal operator
- Size: S · 1 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear and tiny (1 line). A good easy task.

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-647920df8d

- Commit: `647920df8d` 2026-12-04: fix(bigquery): give a FROM-less SELECT a single-row source (#9501)
- Size: M · 22 code lines in 1 file(s)
- Held-back tests: 5 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear: the examples show the missing FROM (SELECT 1).

Decision: keep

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

Claude recommends **keep**: Clear, larger fix (80 lines). Good hard task.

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

Claude recommends **keep**: Clear: wrong output and a parse error, both easy to reproduce.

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

Claude recommends **keep**: Clear: missing parentheses around DIV operands in DuckDB and Snowflake.

Decision: keep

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

Claude recommends **keep**: Clear, with examples for DuckDB and Postgres.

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

Claude recommends **keep**: New-feature task with 3 clear checks. Good medium task.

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c4f748e0d5

- Commit: `c4f748e0d5` 2026-12-03: fix(expressions): preserve negative decimal literal precision (#9493)
- Size: S · 2 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Prompt rewritten: the example hid which function is called, so Claude wrote it in.

Decision: keep

~~~~text
# Preserve negative decimal literal precision

Type: bug report. Area: expressions.

`exp.Literal.number(value)` loses digits for negative decimals when the decimal context precision is low:

```python
from decimal import Decimal, localcontext
with localcontext() as ctx:
    ctx.prec = 3
    exp.Literal.number("-1.123456789012345678901234567890")
```

This gives `Neg(this=Literal(this=1.12))` instead of the full `1.123456789012345678901234567890`.
The same happens for a `Decimal` value and for `"-1.123456789012345678901234567890E+100"`.
The result should equal `parse_one(number)` and generate back to the same text.

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-52df48f7eb

- Commit: `52df48f7eb` 2026-12-03: fix(snowflake): DIV0NULL returns NULL for NULL dividend (#9427)
- Size: S · 6 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Prompt rewritten: the example spelled out the exact fix, so Claude described the behaviour in words instead.

Decision: keep

~~~~text
# DIV0NULL returns NULL for a NULL dividend

Type: bug report. Area: snowflake.

In Snowflake, `DIV0NULL(foo, bar)` returns 0 when the divisor is 0 or NULL, but it should return NULL when the dividend `foo` is NULL.
sqlglot ignores this case. Parsing `DIV0NULL(foo, bar)` and generating it for Snowflake gives:

```
IFF(bar = 0 OR bar IS NULL, 0, foo / bar)
```

which returns 0 instead of NULL when `foo` is NULL. The same is wrong for SQLite and Presto output.

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-71afc41366

- Commit: `71afc41366` 2026-12-03: fix(optimizer): preserve time when folding date intervals (#9485)
- Size: L · 55 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear: the result type should be TIMESTAMP, not DATE.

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

Claude recommends **keep**: Clear, with three different interval strings.

Decision: keep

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

Claude recommends **keep**: Clear, larger fix (84 lines). Some outputs are shortened by the test runner, but each case is still readable.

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

Claude recommends **keep**: Clear and small (4 lines).

Decision: keep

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

Claude recommends **keep**: Clear and small.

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
AssertionError: "SELECT GROUP_CONCAT(DISTINCT x, '|') FROM t" != "SELECT GROUP_CONCAT(DISTINCT x, '|', ',') FROM t"
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-0c6ca32315

- Commit: `0c6ca32315` 2026-12-03: fix(clickhouse): distinguish approximate and exact quantiles
- Size: M · 45 code lines in 3 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear: the wrong quantile types are named.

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
AssertionError: 'SELECT APPROX_QUANTILE(1, [0.5])' != 'SELECT quantiles(0.5)(1)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c87f34221f

- Commit: `c87f34221f` 2026-12-03: fix(clickhouse): preserve DAY_OF_WEEK alias arguments
- Size: S · 3 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear and tiny (3 lines). The example shows the wanted output.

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
AssertionError: 'toDayOfWeek(x)' != 'toDayOfWeek(x, 3)'
```

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-96f87cf54a

- Commit: `96f87cf54a` 2026-12-03: fix(bigquery): cast the DATETIME side of a comparison with a TIMESTAMP (#9461)
- Size: M · 37 code lines in 2 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear: the Trino output is missing a CAST to TIMESTAMP.

Decision: keep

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

Claude recommends **keep**: Clear errors, larger fix (118 lines). Good hard task.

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

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-1ff6e96406

- Commit: `1ff6e96406` 2026-12-02: fix(mysql): infer integer literal types by value for MySQL, Doris, SingleStore, and StarRocks (#9422)
- Size: L · 176 code lines in 9 file(s)
- Held-back tests: 3 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Prompt rewritten: the third example only said 'False is not true', so Claude described it in words.

Decision: keep

~~~~text
# Infer integer literal types by value for MySQL, Doris, SingleStore, and StarRocks

Type: bug report. Area: mysql.

1. Doris: `SELECT -+128, +-128` should generate `SELECT -128, -128`, but stays as `SELECT -+128, +-128`.
2. SingleStore: `SELECT -+9223372036854775809, +-9223372036854775809` should generate `SELECT -9223372036854775809, -9223372036854775809`.
3. Type inference: in the MySQL family, an integer literal's type should depend on its value.

```python
annotate_types(parse_one("18446744073709551616", dialect="mysql"), dialect="mysql")
```

The result is typed INT, but a value above the BIGINT UNSIGNED range should be DECIMAL.
Other cases: `-9223372036854775809` in MySQL and SingleStore should be DECIMAL.
In Doris and StarRocks, `170141183460469231731687303715884105728` (2**127, past LARGEINT) should get no type (UNKNOWN).

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-c321d9fd48

- Commit: `c321d9fd48` 2026-12-02: feat(presto): translate Joda zone offsets in FORMAT_DATETIME (#9470)
- Size: S · 6 code lines in 1 file(s)
- Held-back tests: 1 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear: one translation example from Presto to BigQuery.

Decision: keep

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

Claude recommends **keep**: Prompt rewritten: the example spelled out the exact formula, so Claude described the behaviour in words instead.

Decision: keep

~~~~text
# Correct ISO weekday numbering in Spark and SingleStore

Type: bug report.

`DAYOFWEEKISO` / ISO `DAY_OF_WEEK` should return 1 for Monday through 7 for Sunday.
When it is transpiled to Spark, Databricks or SingleStore, the generated expression uses the wrong numbering:

```
DAY_OF_WEEK(CAST('2012-08-08 01:00:00' AS TIMESTAMP))  -> spark
SELECT DAYOFWEEKISO('2024-01-15'::DATE)                -> databricks
```

Both currently generate `((DAYOFWEEK(...) % 7) + 1)`. For 2024-01-15 (a Monday) that gives 3, but it should give 1.
Spark's DAYOFWEEK returns 1 for Sunday through 7 for Saturday.

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~

## sqlglot-1f6b51a1b8

- Commit: `1f6b51a1b8` 2026-12-02: fix(postgres): generate STRUCT as ROW (#9469)
- Size: M · 17 code lines in 3 file(s)
- Held-back tests: 2 (hidden from the agent)
- Leak check: clean

Claude recommends **keep**: Clear: STRUCT should become ROW.

Decision: keep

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

Claude recommends **keep**: Clear enough, though two outputs are shortened by the test runner.

Decision: keep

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

Claude recommends **keep**: Clear, with three time-zone examples.

Decision: keep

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

Claude recommends **keep**: Clear, one example per unit alias.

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

Claude recommends **keep**: Prompt rewritten: the example used a variable the agent never sees, so Claude wrote in the query.

Decision: keep

~~~~text
# Scope subqueries in UNNEST expressions

Type: bug report. Area: optimizer.

```python
ast = parse_one("SELECT a FROM x WHERE a IN UNNEST((SELECT ARRAY_AGG(b) FROM y))", dialect="bigquery")
[[t.name for t in scope.tables] for scope in traverse_scope(ast)]
```

This returns `[['x']]`: the subquery inside UNNEST gets no scope of its own. It should return `[['y'], ['x']]`.
Column qualification has the same gap, so columns of `y` inside the UNNEST subquery are not qualified.

Change the library so this works, without breaking existing behaviour. Do not edit the tests.
~~~~
