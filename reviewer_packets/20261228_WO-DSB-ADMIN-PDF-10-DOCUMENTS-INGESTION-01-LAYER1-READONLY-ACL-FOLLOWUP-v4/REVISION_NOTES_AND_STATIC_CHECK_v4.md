# Revision and Static Check Notes — Layer 1 Read-Only ACL Follow-up (v4)

- Work order: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- Follow-up task: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- Date: 2026-12-28
- Status: offline draft revision only; no PostgreSQL connection, no SQL execution, no database/config change.
- v3 execution status: `FAILED_STOPPED` (exit code 3, syntax error at or near `current_role`, section 3b line 208).
- Governance status unchanged: follow-up task `PROPOSED_NOT_APPROVED`; v4 execution `NOT_GRANTED`; ACL change and Layer 2 `NOT_GRANTED`.

## Files and hashes

| File | Size | SHA-256 |
|---|---:|---|
| `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v4.sql` | 17,844 bytes / 467 lines | `a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46` |
| `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v4.txt` | 121 bytes | `7264441508e7a78900a0a229d3879adae8a6508e40feaf74504c1863f7381174` |

Checksum list verification: listed SQL SHA-256 equals independently computed SQL SHA-256 (match = true).

Preserved unchanged versions:
- v3 SQL SHA-256: `4c9ce8b3ea8eecd2bc5ec29766ed3c8645c63044e81c52ad5b30622c5c4e87f5` (fixed v3 unchanged)
- v2 SQL SHA-256: `a5e6eafc6a30109decf36c66ac2f6366b7b60eb3248a2e6882e0d2c7ad1c7c24` (v2 unchanged)
- v1 SQL SHA-256: `36151252b7983632b3ea0816b21133d1ef7f8576d72f7c6049a814b8fbff5301`

## Changes in v4 (minimal F-02 v3 execution fix only)

1. Renamed the reserved CTE column `current_role` to `current_role_name` in both:
   - `out_paths(root_role, current_role_name, ...)`
   - `in_paths(root_role, current_role_name, ...)`
2. Added explicit `::text` casts for role name columns in the recursive membership CTEs:
   - `out_paths` anchor `t.role_name::text`; recursive `granted_role.rolname::text`.
   - `in_paths` anchor `t.role_name::text`, `member_role.rolname::text`; recursive `member_role.rolname::text`.
3. Updated only the version header comment.
4. No changes to any other query, permission logic, execution guards, transaction controls, or inspection scope.

## Static read-only scan (offline)

Method: read the SQL file as text, remove `--` comments and single-quoted string literals, then scan statement keywords and delimiter balance. No database connection was made and no SQL was executed.

- Forbidden write/DDL/DML/privilege/config keywords: **0 hits** after comment/string stripping.
- Parentheses balanced: open = 132, close = 132.
- `BEGIN TRANSACTION READ ONLY` present; final `ROLLBACK` present; `ON_ERROR_STOP` present; `dsbit_admin_local` guard unchanged.
- Non-comment occurrences of reserved identifier `current_role`: **0**.
- `current_role_name` occurrences: 2 (both CTE column lists).
- Only one `\gexec` path remains, unchanged, generating only read-only `SELECT` / `SELECT COUNT(*)` statements.

## Still pending

- Independent Reviewer recheck of the v4 fixed commit, hash, minimal diff, read-only property, and reserved-identifier fix.
- Owner separate authorization before any execution of v4 (`v4 执行授权: NOT_GRANTED`).
- v3 execution authorization does not carry over to v4; v4 has not been executed and no database connection was made in this revision.