# LoRA training set: leakage report

Source: ../sqlglot commits from 2025-12-01 to before 2026-12-01; tasks start 2026-12-01.
Candidates touching sqlglot/ or tests/: 2156. Kept: 1058.

| Dropped because | Commits |
| --- | --- |
| does not change both library code and tests | 430 |
| AI-tagged or AI co-authored | 365 |
| code diff over 200 lines or more than 3 files | 191 |
| adds a code line identical to one a task adds | 89 |
| near-duplicate of a task diff | 12 |
| revert, backport or cherry-pick | 10 |
| deletes or renames files | 1 |

Latest kept commit date: 2026-11-30.
Highest similarity of a kept example to any task diff: 0.481 (median 0.216; drop threshold 0.5).

## Dropped as near-duplicates of a task

| Commit | Subject | Nearest task | Similarity |
| --- | --- | --- | --- |
| cea02237a7 | chore(exasol): implementing the last day function in exasol sql dialect (#6483) | sqlglot-21d0e1832f | same line |
| bd676c6b26 | Feat(duckdb): Add transpilation support for the negative integer args for BITNOT | sqlglot-8883188b8e | same line |
| 2e70311350 | Fix!: wrap connectives generated due to transpiling LIKE ANY closes #6493 | sqlglot-8acc3190d5 | same line |
| 9ac1709dba | fix(optimizer)!: query schema directly when type annotation fails for processing | sqlglot-d560443938 | same line |
| 8fda8673b4 | feat(snowflake)!: normalize FLOAT to DOUBLE (#6501) | sqlglot-8acc3190d5 | same line |
| 2525ef1a14 | feat(duckdb)!: support transpilation of BITMAP_BIT_POSITION from snowflake to du | sqlglot-8883188b8e | same line |
| 5b627a0aba | Feat(snowflake): transpile FLOOR with scale arg to DuckDB (#6549) | sqlglot-8883188b8e | same line |
| 722706405f | feat(snowflake)!: remove transpilation support of APPROX_TOP_K to duckdb (#6560) | sqlglot-21d0e1832f | same line |
| e60f71ae07 | feat(bigquery)!: support SAFE.TIMESTAMP annotation (#6550) | sqlglot-a7124cf8e6 | same line |
| a6a21af18e | feat(duckdb): Add tranwspilation support for CEIL function (#6589) | sqlglot-8883188b8e | same line |
| fdc1d4d820 | feat(duckdb): Add transpilation support for float/decimal numbers and preserve e | sqlglot-8883188b8e | same line |
| a1f416348a | fix(duckdb)!: Fix BQ's exp.Date transpilation (#6595) | sqlglot-8883188b8e | same line |
| 6529c39c17 | feat(duckdb)!: Add transpilation support for DATE_DIFF function (#6609) | sqlglot-9e0aaf1546 | 0.61 |
| e71e0ff146 | feat(snowflake)!: support transpilation of LAST_DAY from Snowflake to Duckdb (#6 | sqlglot-8883188b8e | same line |
| 631e8cb3c2 | fix(oracle)!: USING keyword in chr (#6637) | sqlglot-976ddf9a80 | same line |
| 91f607181d | feat(snowflake): transpile CORR with NaN-->NULL (#6619) | sqlglot-8883188b8e | same line |
| 95b8fb643c | Fix(oracle): properly parse xmlelement | sqlglot-976ddf9a80 | same line |
| 1ec2e2ed11 | feat(snowflake)!: Support transpilation of TO_TIME and TRY_TO_TIME from snowflak | sqlglot-8883188b8e | same line |
| 5a50d05b36 | feat(duckdb): Add transpilation support for NEXT_DAY function (#6728) | sqlglot-21d0e1832f | same line |
| 8634a8a737 | feat(snowflake)!: Added Snowflake to DuckDB transpilation for EXTRACT (#6706) | sqlglot-8883188b8e | same line |
| 39db28e282 | feat(duckdb): Add transpilation support for TIMESTAMP_FROM_PARTS function (#6801 | sqlglot-a7124cf8e6 | same line |
| 88412cb431 | feat(starrocks): add support for ROLLUP index property (#6814) | sqlglot-976ddf9a80 | same line |
| b3b36baf86 | fix(parser)!: robust representation of negative numbers (#6833) | sqlglot-8883188b8e | same line |
| 4a7e5a1050 | feat(snowflake)!: Transpilation for Snowflake EDITDISTANCE to Duckdb (#6846) | sqlglot-8883188b8e | same line |
| 7abc6b5645 | fix: Fix LATERAL VIEW POSEXPLODE transpilation (#6844) | sqlglot-8883188b8e | same line |
| 6fc77ce335 | chore: refactor mysql, doris, starrocks partition by syntax (#6858) | sqlglot-976ddf9a80 | same line |
| acec48e0e1 | Fix: allow check to appear as an identifier in a ddl column def fixes #6872 | sqlglot-976ddf9a80 | same line |
| 973d25dac4 | feat(duckdb)!: support transpilation of ARRAY_REMOVE_AT (#6930) | sqlglot-8883188b8e | same line |
| 04002aedb4 | feat(snowflake)!: transpile NTH_VALUE from Snowflake to DuckDB (#6882) | sqlglot-21d0e1832f | same line |
| cbdad3762d | feat(mysql)!: support CURTIME() for MySQL/SingleStore (#7005) | sqlglot-3bf93e9181 | 0.55 |
| 6381c4825c | feat(exasol)!: support NOW() for exasol (#7006) | sqlglot-3bf93e9181 | 0.55 |
| 86a5509bfc | feat(exasol)!: support user for exasol (#7001) | sqlglot-3bf93e9181 | 0.6 |
| b27c163fcc | feat(optimizer)!: support `CURDATE` for Exasol (#6999) | sqlglot-3bf93e9181 | 0.55 |
| 643a6c7d97 | feat(snowflake)!: Transpilation support for Snowflake REGEXP_LIKE to DuckDB (#70 | sqlglot-8883188b8e | same line |
| c5939c12c6 | feat(spark)!: Map curdate to current_date for Spark/DBX (#7048) | sqlglot-3bf93e9181 | 0.55 |
| 3c67ec0007 | feat(duckdb): Add traspilation support for NULL values in ARRAY_CONTAINS functio | sqlglot-8883188b8e | same line |
| 4f8a49cd42 | feat(snowflake)!: Transpilation support for Snowflake REGEXP_COUNT to DuckDB (#7 | sqlglot-8883188b8e | same line |
| dd2cf85013 | feat(clickhouse)!: support `UTCTimestamp` (#7082) | sqlglot-3bf93e9181 | 0.5 |
| 1074d66231 | feat(snowflake)!: transpilation of Snowflake REGEXP_INSTR to DuckDB (#7097) | sqlglot-8883188b8e | same line |
| fdfdfb1703 | feat(duckdb)!: support GET_CURRENT_TIME() for DuckDB (#7126) | sqlglot-3bf93e9181 | 0.5 |
| b2e736cd4a | Feat: postgres -> sqlite transpilation improvements | sqlglot-21d0e1832f | same line |
| 280e24726b | feat(duckdb)!: Add transpilation support for NULLs and mutiset semantics in ARRA | sqlglot-21d0e1832f | same line |
| 90e8cab0a5 | feat(clickhouse): support robust ASSUME/CHECK constraints (#7170) | sqlglot-976ddf9a80 | same line |
| e0947adcae | feat(Snowflake)!: set default window frame for certain Snowflake ranking functio | sqlglot-8883188b8e | same line |
| 3ef5db9ca1 | feat(clickhouse)!: support DETACH (#7215) | sqlglot-976ddf9a80 | same line |
| 17c2fc774f | fix(snowflake)!: JSON path with brackets containing non literals (#7251) | sqlglot-976ddf9a80 | same line |
| 5a9a52212f | feat(Snowflake)!: support transpilation of SPLIT_PART from snowflake to duckdb ( | sqlglot-21d0e1832f | same line |
| 3f94428507 | test(snowflake)!: Transpilation support for HASH_AGG | sqlglot-8883188b8e | same line |
| 4b648985a1 | fix(hive, spark)!: robust support for IGNORE NULLS (#7288) | sqlglot-8883188b8e | same line |
| 877e1842ba | feat(duckdb): Add transpilation support for ILIKE ANY, LIKE ANY/ALL functions fo | sqlglot-8883188b8e | same line |
| 2fc0c257d7 | fix(bigquery): parse MODEL-first AI/ML GENERATE signatures (#7463) | sqlglot-976ddf9a80 | same line |
| 53088a69a5 | Cleanup | sqlglot-8883188b8e | same line |
| b985092f81 | feat(duckdb): Add transpilation support for SUBSTR-SUBSTRING functions (#7471) | sqlglot-21d0e1832f | same line |
| 1a55f07cc0 | feat(duckdb): transpile snowflake's JAROWINKLER_SIMILARITY properly (#7501) | sqlglot-8883188b8e | same line |
| 92aea6bb80 | feat(duckdb): Add UUID v5 unsupported error for Snowflake UUID_STRING transpilat | sqlglot-21d0e1832f | same line |
| 9f169ab17a | Fix(redshift): support `APPROXIMATE PERCENTILE_DISC` round-trip (#7585) | sqlglot-976ddf9a80 | same line |
| f8b184e3e6 | Feat(mysql): transpile `MAKE_INTERVAL` closes #7646 | sqlglot-8acc3190d5 | same line |
| 0e9e0a483b | fix(mysql)!: qualify column reference in NULLS LAST CASE simulation (#7641) | sqlglot-8883188b8e | same line |
| 6084d34095 | Feat(oracle): add support for `^=` not-equals operator closes #7662 | sqlglot-f517592352 | same line |
| cbc9206e06 | Feat(optimizer)!: annotate `to_json` for hive-like dialects (#7814) | sqlglot-3bf93e9181 | same line |
| 52b8f4a93f | fix(hive): PARSE_JSON and TO_JSON roundtrip (#7818) | sqlglot-8883188b8e | same line |
| a5ab08bbbb | Fix(presto)!: preserve SHA256/SHA512 digest semantics, render SHA2 as hex string | sqlglot-8883188b8e | same line |
| 94e82ffa11 | Fix(bigquery)!: map native SHA512 to SHA2Digest, mirroring SHA256 (#7832) | sqlglot-8883188b8e | same line |
| ce1aab9f5f | Feat(duckdb): transpile snowflake count_if all-null semantics closes #7833 | sqlglot-8883188b8e | same line |
| 7099d896d1 | fix(optimizer): incorrect merge with literal alias collision (#7847) | sqlglot-d560443938 | same line |
| 755e95e48f | Refactor(druid)!: preserve `ILIKE` roundtrip | sqlglot-8883188b8e | same line |
| 187746cdcc | fix!: do not treat `CHARACTER SET` as a single token (#8007) | sqlglot-976ddf9a80 | same line |
| 760acbbdb6 | feat(optimizer)!: annotate compress for mysql (#8018) | sqlglot-8883188b8e | same line |
| 32d44c50d0 | feat(optimizer)!: annotate bit_and for mysql (#8038) | sqlglot-8883188b8e | same line |
| b4776a4099 | fix(generator): avoid materializing huge integers when capping numeric type para | sqlglot-976ddf9a80 | same line |
| 2f914c54aa | fix(sqlite)!: parse ||, -> and ->> as a single tier that binds tighter than arit | sqlglot-976ddf9a80 | same line |
| 353d0ffca9 | fix(sqlite): emit STORED for generated columns instead of PERSISTED (#8123) | sqlglot-8883188b8e | same line |
| 20f2f7035d | Feat(bigquery): support digit-prefixed field names closes #8175 (#8196) | sqlglot-412e69ce2e | same line |
| 8b374bd525 | fix(mysql): support`UNIQUE` with options (#8330) | sqlglot-976ddf9a80 | same line |
| 9ec72cf883 | fix(mysql)!: parse MySQL index prefixes (#8335) | sqlglot-976ddf9a80 | same line |
| fa73693547 | fix(parser): support OPERATOR as implicit alias (#8365) | sqlglot-976ddf9a80 | same line |
| d2fbb215ff | fix(duckdb)!: preserve TIMESTAMP_FROM_PARTS time zones (#8422) (#8434) | sqlglot-8883188b8e | same line |
| c4090855c9 | fix(singlestore): make Collate generation idempotent (#8454) | sqlglot-8883188b8e | same line |
| 6aeb6a0ab7 | fixups re: division | sqlglot-8acc3190d5 | same line |
| 862fd55467 | fix(trino): preserve precision for all temporal literals (#8564) | sqlglot-f33d7b6d88 | same line |
| 1d8e1c9963 | fix(optimizer)!: annotate sha2 for redshift properly (#8577) | sqlglot-0c6ca32315 | same line |
| d17c7680b7 | fix(bigquery): transpile Trino date parts, FROM_BASE, APPROX_PERCENTILE, ARRAY_S | sqlglot-976ddf9a80 | same line |
| f536a8233b | fix(bigquery): correct percentile and distinct-array transpilation (#8674) | sqlglot-8acc3190d5 | same line |
| 8955d752ac | fix(mysql): preserve exclamation mark operator precedence (#8687) | sqlglot-976ddf9a80 | same line |
| 3cca3ea475 | fix: preserve timestamp arithmetic semantics (#8815) | sqlglot-8883188b8e | same line |
| b0842a1ee0 | feat(parser): support PER (...) on aggregates (#8835) | sqlglot-976ddf9a80 | same line |
| 3457400b5d | fix(redshift): preserve star exclusion in strict transpilation modes | sqlglot-1f6b51a1b8 | 0.57 |
| 5a8f4686b5 | fix: preserve safe division guards for typed integers (#8950) | sqlglot-8acc3190d5 | 0.51 |
| c111d0e88d | fix(databricks): preserve UNNEST join semantics (#9025) | sqlglot-976ddf9a80 | same line |
| 91c120c0ba | fix(postgres): preserve date and interval arithmetic result types (#9070) | sqlglot-71afc41366 | same line |
| 5b64475fc1 | fix(bigquery): type DATETIME_ADD/TIMESTAMP_ADD by their argument (#9117) | sqlglot-8883188b8e | same line |
| 8802c5a7c9 | fix(generator): keep the lambda of Spark's EXISTS(array, lambda) (#9140) | sqlglot-21d0e1832f | same line |
| 7962de2e18 | fix: preserve SQLite integer literal division (#9180) | sqlglot-8acc3190d5 | 0.52 |
| dc4afaf5c9 | fix(parser): distinguish TOP identifiers from row limits (#9295) | sqlglot-412e69ce2e | same line |
| 17fd48f5a2 | fix(bigquery): preserve null ordering in value windows (#9323) | sqlglot-f33d7b6d88 | same line |
| 8c054a7a83 | fix(bigquery): add and subtract WEEK and longer units on a TIMESTAMP through DAT | sqlglot-8883188b8e | same line |
| b39bf8268f | fix(snowflake): keep ALTER SESSION parameters unquoted (#9337) | sqlglot-412e69ce2e | same line |
| 0c79658d34 | fix(doris): support array value constructors (#9379) | sqlglot-1f6b51a1b8 | 0.54 |
| f0c46bb219 | fix(clickhouse): parse ARRAY JOIN operands as expressions (#9397) | sqlglot-412e69ce2e | same line |
| 70a5027e86 | fix(doris): rewrite filters on ordinary aggregates (#9400) | sqlglot-f33d7b6d88 | same line |
| a4c3e5e5b9 | fix(sqlite): compare dates with interval arithmetic results as datetimes (#9419) | sqlglot-96f87cf54a | same line |
