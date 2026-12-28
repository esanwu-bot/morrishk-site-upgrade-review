# v4 Read-Only ACL Follow-up Execution Result — FAILED_STOPPED

- Work order: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- Follow-up task: `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP`
- Original task ID: `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- Date/time (UTC+8): 2026-12-28T10:47:22.5044357+08:00 to 2026-12-28T10:47:22.8069961+08:00
- Fixed version: v4
- Fixed commit: `c2d4d83d1800363b83b3a4bc05e12eb9bdb6c27a`
- SQL file: `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v4.sql`
- SQL SHA-256 before execution: `a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46`
- SQL SHA-256 after execution: `a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46`
- Hash verification: matched before and after; SQL file was not modified.
- Target: `127.0.0.1:5432/dsbit_admin_local`
- DBA login: `postgres`
- psql: `D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe` — PostgreSQL 16.10

## Command

```powershell
& 'D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe' -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5432 -U postgres -d dsbit_admin_local -f 'C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\admin_pdf10_validation\layer1_readonly_acl_followup_20261228\WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v4.sql'
```

## Execution result

- Exit code: **3**
- Classification: **FAILED_STOPPED** — not a complete ACL verification.
- Error: `ERROR: recursive query "out_paths" column 2 has collation "default" in non-recursive term but collation "C" overall` at SQL line 209 (`LINE 15: t.role_name::text,`), with hint `Use the COLLATE clause to set the collation of the non-recursive term.`
- The script executed through section `3a`; section `3b` failed during query planning. Sections `3b`–`11` produced no output.
- `BEGIN TRANSACTION READ ONLY` succeeded and `transaction_read_only=on` was observed in the pre-check row.
- `ON_ERROR_STOP=1` stopped execution at the error; no rerun and no self-repair were performed. The psql session terminated and no database write was issued by the script.

## Partial read-only observations produced before failure (not a complete ACL report)

- Connected to `dsbit_admin_local` as `postgres`; server version 16.10; `transaction_read_only=on`.
- Database owner `dsbit_admin_owner`; encoding UTF8 / collation C / ctype C.
- Stored database ACL contains PUBLIC `CONNECT` and `TEMPORARY`; explicit grants to owner, app and ro as shown in raw output.
- Effective database privileges: app/ro `CONNECT=t`, `CREATE_SCHEMA=f`, `TEMP=t`; owner all `t`.
- Role attributes: owner `NOLOGIN`; app/ro `LOGIN`; all three non-superuser, `NOINHERIT`.
- `pg_authid` password state boolean: all three `password_is_null=t` (no password material output).
- Section `3a` direct role memberships: 0 rows.
- Caveat: PUBLIC database `CONNECT`/`TEMPORARY` does not by itself establish access to business schemas or objects; schema/object/default ACL portions were not reached in this run.

## Evidence files

- `evidence/02_v4_execution_meta.txt` — command, timestamps, exit code, hashes, file sizes.
- `evidence/02_v4_psql_stdout.txt` — complete psql stdout (3,927 bytes).
- `evidence/02_v4_psql_stderr.txt` — complete psql stderr (443 bytes).