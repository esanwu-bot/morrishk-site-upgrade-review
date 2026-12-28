# v5 Read-Only ACL Follow-up Execution Result — COMPLETED

- Work order: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- Follow-up task: `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP`
- Date/time (UTC+8): 2026-12-28T10:50:04.6227806+08:00 to 2026-12-28T10:50:04.8873303+08:00
- Execution basis: Owner direct instruction on 2026-12-28: “直接修正COLLATE 问题，重新执行”
- Version: v5 (local minimal revision of fixed v4; v4 and v3 files preserved unchanged)
- v5 SQL: `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v5.sql`
- v5 SQL SHA-256 before execution: `0641ecb848a764cec16729480105a7045a7ac10bdd91f54cb694eb9189b1d2fd`
- v5 SQL SHA-256 after execution: `0641ecb848a764cec16729480105a7045a7ac10bdd91f54cb694eb9189b1d2fd`
- Hash match before and after: true; SQL file was not modified during execution.
- v4 SQL SHA-256 unchanged: `a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46`
- Target: `127.0.0.1:5432/dsbit_admin_local`
- DBA login: `postgres`
- psql: `D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe` — PostgreSQL 16.10

## Fix applied in v5

Relative to v4, only the section `3b` `target_roles` VALUES expressions and the version header comment changed:

```sql
target_roles(role_name) AS (
    VALUES ('dsbit_admin_owner'::text COLLATE "C"),
           ('dsbit_admin_app'::text COLLATE "C"),
           ('dsbit_admin_ro'::text COLLATE "C")
),
```

This sets the target role-name literals to explicit `"C"` collation so the recursive CTE role-name columns match the `"C"` collation derived from PostgreSQL catalog `rolname` values. No other query, permission logic, inspection scope, or transaction protection was changed.

## Execution outcome

- Exit code: **0**
- psql stderr: empty (0 bytes)
- psql stdout: 77,048 bytes / 405 lines; all sections `3b` through `11` completed
- Final transaction state: `transaction_read_only=on`, followed by `ROLLBACK` and `Read-only inspection completed; transaction rolled back.`
- Command run:

```powershell
& 'D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe' -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5432 -U postgres -d dsbit_admin_local -f 'C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\admin_pdf10_validation\layer1_readonly_acl_followup_20261228\WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v5.sql'
```

## Complete read-only findings from the v5 run

1. **Database and transaction guard**: connected to `dsbit_admin_local` as `postgres`, server 16.10, `transaction_read_only=on`; database owner `dsbit_admin_owner`; encoding UTF8, datcollate C, datctype C.
2. **Database ACL (F-01)**: stored ACL explicitly contains `PUBLIC CONNECT` and `PUBLIC TEMPORARY` (both non-grantable), plus owner `CONNECT/CREATE/TEMPORARY`, app `CONNECT`, ro `CONNECT`. Effective: app/ro `CONNECT=t`, `CREATE_SCHEMA=f`, `TEMP=t`; owner all true.
3. **Roles**: `dsbit_admin_owner` NOLOGIN; `dsbit_admin_app` and `dsbit_admin_ro` LOGIN; all three non-superuser, NOINHERIT, no role creation/DB creation/replication/BYPASSRLS. `password_is_null=t` for all three.
4. **Role memberships**: section `3a` direct memberships = 0 rows; section `3b` recursive outbound/inbound membership paths = 0 rows.
5. **Schema ACLs**: `dsbit_admin` schema owner `dsbit_admin_owner`; stored ACL grants owner USAGE/CREATE, app USAGE, ro USAGE; **no PUBLIC grant on `dsbit_admin`**. `public` schema has stored ACL `pg_database_owner=UC` and `PUBLIC=USAGE`; effective app/ro on `public` = USAGE true, CREATE false. `pg_catalog` / `information_schema` retain normal PUBLIC USAGE.
6. **Object inventory and owner**: `dsbit_admin` contains 15 tables (`r`), 2 views (`v`), 41 indexes (`i`); all objects owned by `dsbit_admin_owner`; `non_expected_owner_count=0` for all object types.
7. **Stored object ACLs**: 193 ACL rows in section `5b`; all rows have `is_public=f`; distinct grantees are only `dsbit_admin_owner`, `dsbit_admin_app`, `dsbit_admin_ro`. No PUBLIC object privilege observed in `dsbit_admin`. No grantable privileges (`is_grantable=f` for all rows).
8. **Effective table/view privileges**:
   - 13 ordinary business tables: `dsbit_admin_app` SELECT/INSERT/UPDATE/DELETE; no TRUNCATE/REFERENCES/TRIGGER; `dsbit_admin_ro` SELECT only; no write privileges.
   - `audit_events`: app SELECT/INSERT only; ro SELECT only; app has no UPDATE/DELETE/TRUNCATE.
   - `schema_migrations`: app SELECT only; ro SELECT only.
   - Both views: app SELECT only; ro SELECT only.
9. **Sequences**: 0 rows in `dsbit_admin` (no sequence privileges to report).
10. **Default privileges**: section 8 returned 2 rows, both from grantor `dsbit_admin_owner`, schema `dsbit_admin`, object type `r`: SELECT for `dsbit_admin_app` and SELECT for `dsbit_admin_ro`. No PUBLIC default ACL row observed in this scoped query.
11. **Special boundaries**: `audit_events` stored ACL is `owner=arwdDxt`, `app=ar`, `ro=r`; `schema_migrations` stored ACL is `owner=arwdDxt`, `app=r`, `ro=r`. Effective matrix as in item 8.
12. **Migration ledger**: `dsbit_admin.schema_migrations` has 4 columns (`version text NOT NULL`, `description text NOT NULL`, `applied_at timestamptz NOT NULL`, `applied_by text NOT NULL`) and `row_count=0`.

## Disclosures / limits

- v5 is a local minimal revision executed under the Owner's direct instruction in this turn; it was not separately pushed to the review repository and was not independently re-reviewed by the Reviewer before execution.
- The SQL checks database/schema/object/default ACLs and role attributes. It does not separately inspect `postgresql.conf`, SSL, authentication configuration, or backups; those remain outside this script's scope.
- The `public` schema still carries PostgreSQL default `PUBLIC USAGE`; the query did not enumerate non-`dsbit_admin` schema objects. Any `PUBLIC CONNECT`/`TEMPORARY` at database level and `PUBLIC USAGE` on `public` remain database-level/schema-level exposure items for Owner/Reviewer assessment.
- No ACL repair, GRANT/REVOKE, DDL/DML, role/config change, or Layer 2 action was performed.

## Evidence files

- `evidence/03_v5_execution_meta.txt` — command, timestamps, exit code, hashes, sizes.
- `evidence/03_v5_psql_stdout.txt` — complete psql stdout (77,048 bytes / 405 lines).
- `evidence/03_v5_psql_stderr.txt` — complete psql stderr (0 bytes).