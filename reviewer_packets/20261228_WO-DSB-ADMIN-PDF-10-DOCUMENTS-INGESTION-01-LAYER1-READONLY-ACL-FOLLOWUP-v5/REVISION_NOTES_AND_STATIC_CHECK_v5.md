# Revision and Static Check Notes — Layer 1 Read-Only ACL Follow-up (v5)

- Work order: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- Follow-up task: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- Date: 2026-12-28
- Status: v5 minimal revision executed once under Owner direct instruction; execution exit code 0; no ACL/role/config/data change.
- Prior versions preserved unchanged: v3 fixed commit `003ef74500d3e0f69b910522719475224640d49b`; v4 fixed commit `c2d4d83d1800363b83b3a4bc05e12eb9bdb6c27a`.

## Why v5

v4 execution ended `FAILED_STOPPED` with exit code 3 at SQL line 209 (section 3b). Error:

```text
ERROR: recursive query "out_paths" column 2 has collation "default" in non-recursive term but collation "C" overall
HINT: Use the COLLATE clause to set the collation of the non-recursive term.
```

Root cause: `target_roles` VALUES literals used the database default collation while `pg_roles.rolname::text` carried catalog collation `"C"` in the recursive term.

## v5 changes relative to v4

Only the section 3b `target_roles` VALUES expressions and the file header comment changed:

```sql
target_roles(role_name) AS (
    VALUES ('dsbit_admin_owner'::text COLLATE "C"),
           ('dsbit_admin_app'::text COLLATE "C"),
           ('dsbit_admin_ro'::text COLLATE "C")
),
```

No other query, permission logic, transaction guard, comparison logic, or inspection scope was modified. v3 F-02 (`current_role_name`, recursive membership paths) and F-03 (partitioned index `I`) changes are retained unchanged from v4.

## Files and hashes

| File | Size | SHA-256 |
|---|---:|---|
| `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v5.sql` | 17,941 bytes / 470 lines | `0641ecb848a764cec16729480105a7045a7ac10bdd91f54cb694eb9189b1d2fd` |
| `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v5.txt` | 121 bytes | `9b8ca82004694729b934afada34e286422b765b4fe66c660df516b9c582015c8` |

Preserved v4 SQL SHA-256: `a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46`.
Preserved v3 SQL SHA-256: `4c9ce8b3ea8eecd2bc5ec29766ed3c8645c63044e81c52ad5b30622c5c4e87f5`.

## Offline static check

- Forbidden write/DDL/DML/privilege/config keywords after comment/string stripping: 0 hits.
- Parentheses balanced: 132 open / 132 close.
- `BEGIN TRANSACTION READ ONLY`: present; final `ROLLBACK`: present; `ON_ERROR_STOP` and `dsbit_admin_local` guard unchanged.
- `\gexec`: exactly 1 occurrence, unchanged dynamic SELECT / SELECT COUNT(*) path with `%L` / `%I`.
- Unquoted reserved identifier `current_role`: 0 non-comment occurrences.
- Non-comment `current_role_name` occurrences: 2 CTE column lists (unchanged from v4).

## Execution result summary

- Executed once on 2026-12-28T10:50:04.6227806+08:00 to 2026-12-28T10:50:04.8873303+08:00 against `127.0.0.1:5432/dsbit_admin_local` as `postgres`.
- SQL SHA-256 verified before and after execution; unchanged.
- Exit code: 0; stderr: 0 bytes; stdout: 77,048 bytes / 405 lines.
- All sections completed, including `3b`–`11`; final output: `ROLLBACK` and `Read-only inspection completed; transaction rolled back.`
- Full raw output and metadata are in `execution_20261228_v5/` within this packet.

## Disclosures

- v5 was executed at the Owner's direct instruction before independent Reviewer re-review of v5; no pre-execution Reviewer PASS for v5 is claimed.
- No ACL repair, GRANT/REVOKE, DDL/DML, role/config change, auth/SSL/backup inspection, or Layer 2 action was executed.
- `PUBLIC CONNECT`/`TEMPORARY` on the database and `PUBLIC USAGE` on the `public` schema remain observed exposures; `dsbit_admin` schema and its 15 tables / 2 views show no PUBLIC privileges in this run.