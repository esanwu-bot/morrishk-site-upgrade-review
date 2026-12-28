# Revision and Static Check Notes — Layer 1 Read-Only ACL Follow-up (v3)

- Work order: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- Follow-up task: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- Date: 2026-12-28
- Status: offline draft revision only; no PostgreSQL connection, no SQL execution, no database/config change.
- Governance status unchanged: follow-up task `PROPOSED_NOT_APPROVED`; database connection/SQL execution, ACL change, Layer 2 all `NOT_GRANTED`.
- Baseline reviewed v2 packet commit: `55714558b5db8774249fc0d55214665455c57a5a`.

## Files and hashes

| File | Size | SHA-256 |
|---|---:|---|
| `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v3.sql` | 17,719 bytes / 466 lines | `4c9ce8b3ea8eecd2bc5ec29766ed3c8645c63044e81c52ad5b30622c5c4e87f5` |
| `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v3.txt` | 121 bytes | `7b26d2c0584f0061d86fabba14685da644603caf212e2017a8c5a03ef5b763f0` |

Checksum list verification: listed SQL SHA-256 equals independently computed SQL SHA-256 (match = true).

Preserved unchanged versions:
- v2 SQL SHA-256: `a5e6eafc6a30109decf36c66ac2f6366b7b60eb3248a2e6882e0d2c7ad1c7c24` (v2 file not modified)
- v1 SQL SHA-256: `36151252b7983632b3ea0816b21133d1ef7f8576d72f7c6049a814b8fbff5301`

## Changes in v3 (only F-02 and F-03)

### F-02 — recursive role membership paths

- Retained section `3a` direct membership query with `grantor_role`, `admin_option`, `inherit_option`, `set_option`.
- Added section `3b` recursive membership path query for the three target roles:
  - Direction 1 (`target_role_is_member_of_others`): target role -> granted role(s), direct and indirect.
  - Direction 2 (`other_roles_are_members_of_target`): member role(s) -> target role, direct and indirect.
  - Uses `path_oids` cycle guard and outputs `target_role`, `direction`, `depth`, and `membership_path`.
- This replaces the previous direct-edge-only limitation; direct-edge options remain available in `3a`.

### F-03 — partitioned index coverage

- Section `5a` now includes both `relkind = 'i'` (regular index) and `relkind = 'I'` (partitioned index) in the `dsbit_admin` object summary.
- `CASE` labels `'I'` as `partitioned index`; both types are included in `object_count` and `non_expected_owner_count`.
- No other object-detail or privilege query semantics were changed.

### Disclosure clarifications (comments/echo only)

- Header notes that `acl_source = 'stored_acl'` only means the catalog ACL column is non-NULL; it does not prove whether grants originated from manual `GRANT` or default ACLs applied at creation.
- Section 8 heading/comment now states the default-privilege query covers only the three target roles, not all cluster roles.
- Section `2b` remains DBA-only and returns only `password_is_null` boolean from `pg_authid`; requires read access to `pg_authid`.
- `pg_hba.conf`, `postgresql.conf`, SSL setting, and local backup files remain outside SQL scope and are separate local read-only checks.

## Static read-only scan (offline)

Method: read the SQL file as text, remove `--` comments and single-quoted string literals, then scan statement keywords and delimiter balance. No database connection was made and no SQL was executed.

- Forbidden write/DDL/DML/privilege/config keywords (`INSERT`, `UPDATE`, `DELETE`, `MERGE`, `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `GRANT`, `REVOKE`, `COPY`, `VACUUM`, `ANALYZE`, `CLUSTER`, `LOCK`, `REINDEX`, `REFRESH`, `CALL`, `LOAD`, `DISCARD`, `SECURITY`, `IMPORT`, `REASSIGN`, `COMMENT`, `SET ROLE`, `SET SESSION`): **0 hits** after comment/string stripping.
- Parentheses balanced: open = 132, close = 132.
- `BEGIN TRANSACTION READ ONLY` present; `ROLLBACK` present; `ON_ERROR_STOP` present; database-name guard `DO $guard$` unchanged and only checks `current_database()`.
- One `WITH RECURSIVE` statement containing two self-referential CTEs (`out_paths`, `in_paths`); no data modification.
- Only one `\gexec` path remains; it generates only `SELECT 'schema_migrations: NOT FOUND' AS ledger_status` or `SELECT %L AS ledger_table, COUNT(*) AS row_count FROM %I.%I` with `%L`/`%I` quoting, inside the read-only transaction.

## Still pending

- Independent Reviewer recheck of v3 fixed commit, hash, read-only property, and F-02/F-03 closure.
- Owner decision on whether to authorize execution of this read-only follow-up.
- No execution authorization is implied by this offline revision.
- v2 remains `REVIEWED_WITH_DISCLOSURE` offline preparation version; v3 is a new offline revision, not an execution-ready freeze.