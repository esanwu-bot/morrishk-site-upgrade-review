-- WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP
-- Revision v5 (2026-12-28): read-only supplementary inspection draft.
-- v5 changes only the v4 execution fix: set explicit COLLATE "C" on the three
-- target role-name VALUES in section 3b so recursive CTE role-name columns
-- match catalog "C" collation.
-- PostgreSQL 16.x / psql
-- READ-ONLY DRAFT. No GRANT, REVOKE, DDL, DML, role creation, or configuration changes.
--
-- Scope note:
--   This SQL covers database/role/schema/object/default-privilege/migration-ledger
--   catalog inspection only.
--   pg_hba.conf, postgresql.conf, SSL configuration, and local backup files are
--   separate local read-only checks and are NOT proven by this SQL.
--   PUBLIC is a pseudo-role: inspect it through aclexplode() grantee OID 0;
--   do not pass 'public' to has_database_privilege() as if it were a normal role.
--   acl_source = 'stored_acl' only means the catalog ACL column is non-NULL; it
--   does not prove whether privileges came from manual GRANT or default ACLs.
--
-- Review and freeze this file before any separately authorized execution.

\set ON_ERROR_STOP on
\pset pager off
\pset null '(null)'

\echo '=== Target and transaction guard ==='
BEGIN TRANSACTION READ ONLY;

DO $guard$
BEGIN
    IF current_database() <> 'dsbit_admin_local' THEN
        RAISE EXCEPTION
            'Wrong database: expected dsbit_admin_local, got %',
            current_database();
    END IF;
END
$guard$;

SELECT current_database() AS database_name,
       current_user AS current_user_name,
       session_user AS session_user_name,
       current_setting('server_version') AS server_version,
       current_setting('transaction_read_only') AS transaction_read_only;

\echo '=== 1. Database identity, owner, and database ACL ==='
SELECT d.datname,
       pg_get_userbyid(d.datdba) AS database_owner,
       d.encoding,
       pg_encoding_to_char(d.encoding) AS encoding_name,
       d.datcollate,
       d.datctype,
       d.datacl AS stored_datacl,
       CASE WHEN d.datacl IS NULL
            THEN 'NULL: PostgreSQL default ACL applies'
            ELSE 'Explicit ACL stored'
       END AS datacl_interpretation
FROM pg_database AS d
WHERE d.datname = current_database();

-- Expand explicit ACL, or PostgreSQL's default database ACL when datacl is NULL.
-- grantee_oid = 0 represents the PUBLIC pseudo-role.
SELECT d.datname,
       CASE WHEN d.datacl IS NULL
            THEN 'implicit_default_acl'
            ELSE 'stored_acl'
       END AS acl_source,
       x.grantor,
       x.grantee AS grantee_oid,
       (x.grantee = 0) AS is_public,
       CASE WHEN x.grantee = 0 THEN 'PUBLIC'
            ELSE pg_get_userbyid(x.grantee)
       END AS grantee_name,
       x.privilege_type,
       x.is_grantable
FROM pg_database AS d
CROSS JOIN LATERAL aclexplode(
    COALESCE(d.datacl, acldefault('d', d.datdba))
) AS x
WHERE d.datname = current_database()
ORDER BY x.grantee, x.privilege_type;

-- Effective database privileges for the named login/owner roles.
-- PUBLIC database privileges are shown by the aclexplode() query above.
SELECT r.role_name,
       has_database_privilege(r.role_name, current_database(), 'CONNECT') AS can_connect,
       has_database_privilege(r.role_name, current_database(), 'CREATE') AS can_create_schema,
       has_database_privilege(r.role_name, current_database(), 'TEMP') AS can_create_temp
FROM (VALUES ('dsbit_admin_owner'),
             ('dsbit_admin_app'),
             ('dsbit_admin_ro')) AS r(role_name)
ORDER BY r.role_name;

\echo '=== 2. Relevant role attributes ==='
SELECT rolname,
       rolsuper,
       rolinherit,
       rolcreaterole,
       rolcreatedb,
       rolcanlogin,
       rolreplication,
       rolbypassrls,
       rolconnlimit,
       rolvaliduntil
FROM pg_roles
WHERE rolname IN ('dsbit_admin_owner', 'dsbit_admin_app', 'dsbit_admin_ro')
ORDER BY rolname;

-- DBA-only read: returns only a boolean nullness flag, never the password value/hash.
-- Requires read access to pg_authid (executed by the DBA/superuser).
\echo '=== 2b. Role password state (boolean only; no password material returned) ==='
SELECT a.rolname,
       (a.rolpassword IS NULL) AS password_is_null
FROM pg_authid AS a
WHERE a.rolname IN ('dsbit_admin_owner', 'dsbit_admin_app', 'dsbit_admin_ro')
ORDER BY a.rolname;

\echo '=== 3a. Direct role memberships and membership options ==='
SELECT member_role.rolname AS member_role,
       granted_role.rolname AS granted_role,
       grantor_role.rolname AS grantor_role,
       m.admin_option,
       m.inherit_option,
       m.set_option
FROM pg_auth_members AS m
JOIN pg_roles AS member_role ON member_role.oid = m.member
JOIN pg_roles AS granted_role ON granted_role.oid = m.roleid
JOIN pg_roles AS grantor_role ON grantor_role.oid = m.grantor
WHERE member_role.rolname IN
          ('dsbit_admin_owner', 'dsbit_admin_app', 'dsbit_admin_ro')
   OR granted_role.rolname IN
          ('dsbit_admin_owner', 'dsbit_admin_app', 'dsbit_admin_ro')
ORDER BY member_role.rolname, granted_role.rolname;

-- Recursive membership paths involving the three target roles (F-02).
-- Direction 1: target role is a member of other role(s): target -> ... -> granted role.
-- Direction 2: other roles are members of target role: member role -> ... -> target.
\echo '=== 3b. Recursive membership paths involving the three target roles ==='
WITH RECURSIVE target_roles(role_name) AS (
    VALUES ('dsbit_admin_owner'::text COLLATE "C"),
           ('dsbit_admin_app'::text COLLATE "C"),
           ('dsbit_admin_ro'::text COLLATE "C")
),
target_oids AS (
    SELECT tr.role_name, r.oid
    FROM target_roles AS tr
    JOIN pg_roles AS r ON r.rolname = tr.role_name
),
edges AS (
    SELECT m.member, m.roleid
    FROM pg_auth_members AS m
),
out_paths(root_role, current_role_name, current_oid, path_oids, path_names, depth) AS (
    SELECT t.role_name::text,
           t.role_name::text,
           t.oid,
           ARRAY[t.oid],
           ARRAY[t.role_name]::text[],
           0
    FROM target_oids AS t
    UNION ALL
    SELECT p.root_role,
           granted_role.rolname::text,
           e.roleid,
           p.path_oids || e.roleid,
           p.path_names || granted_role.rolname::text,
           p.depth + 1
    FROM out_paths AS p
    JOIN edges AS e ON e.member = p.current_oid
    JOIN pg_roles AS granted_role ON granted_role.oid = e.roleid
    WHERE NOT (e.roleid = ANY (p.path_oids))
),
in_paths(root_role, current_role_name, current_oid, path_oids, path_names, depth) AS (
    SELECT t.role_name::text,
           member_role.rolname::text,
           member_role.oid,
           ARRAY[member_role.oid, t.oid],
           ARRAY[member_role.rolname::text, t.role_name::text],
           1
    FROM target_oids AS t
    JOIN pg_auth_members AS m ON m.roleid = t.oid
    JOIN pg_roles AS member_role ON member_role.oid = m.member
    UNION ALL
    SELECT p.root_role,
           member_role.rolname::text,
           e.member,
           ARRAY[e.member] || p.path_oids,
           ARRAY[member_role.rolname::text] || p.path_names,
           p.depth + 1
    FROM in_paths AS p
    JOIN edges AS e ON e.roleid = p.current_oid
    JOIN pg_roles AS member_role ON member_role.oid = e.member
    WHERE NOT (e.member = ANY (p.path_oids))
)
SELECT q.target_role,
       q.direction,
       q.depth,
       array_to_string(q.path_names, ' -> ') AS membership_path
FROM (
    SELECT p.root_role AS target_role,
           'target_role_is_member_of_others' AS direction,
           p.depth,
           p.path_names
    FROM out_paths AS p
    WHERE p.depth > 0
    UNION ALL
    SELECT p.root_role AS target_role,
           'other_roles_are_members_of_target' AS direction,
           p.depth,
           p.path_names
    FROM in_paths AS p
    WHERE p.depth > 0
) AS q
ORDER BY q.target_role, q.direction, q.depth, membership_path;

\echo '=== 4. Schema ownership, ACL source, and ACLs ==='
SELECT n.nspname AS schema_name,
       pg_get_userbyid(n.nspowner) AS schema_owner,
       n.nspacl AS stored_schema_acl,
       CASE WHEN n.nspacl IS NULL
            THEN 'implicit_default_acl'
            ELSE 'stored_acl'
       END AS acl_source,
       x.grantee AS grantee_oid,
       (x.grantee = 0) AS is_public,
       CASE WHEN x.grantee = 0 THEN 'PUBLIC'
            ELSE pg_get_userbyid(x.grantee)
       END AS grantee_name,
       x.privilege_type,
       x.is_grantable
FROM pg_namespace AS n
CROSS JOIN LATERAL aclexplode(
    COALESCE(n.nspacl, acldefault('n', n.nspowner))
) AS x
WHERE n.nspname NOT LIKE 'pg_temp_%'
  AND n.nspname NOT LIKE 'pg_toast_temp_%'
ORDER BY n.nspname, acl_source, grantee_name, x.privilege_type;

-- Effective schema privileges for app and ro on the target schema and public schema.
SELECT s.schema_name,
       r.role_name,
       CASE WHEN n.oid IS NULL THEN NULL
            ELSE has_schema_privilege(r.role_name, n.oid, 'USAGE')
       END AS can_usage,
       CASE WHEN n.oid IS NULL THEN NULL
            ELSE has_schema_privilege(r.role_name, n.oid, 'CREATE')
       END AS can_create
FROM (VALUES ('dsbit_admin'), ('public')) AS s(schema_name)
LEFT JOIN pg_namespace AS n ON n.nspname = s.schema_name
CROSS JOIN (VALUES ('dsbit_admin_app'), ('dsbit_admin_ro')) AS r(role_name)
ORDER BY s.schema_name, r.role_name;

\echo '=== 5a. dsbit_admin schema object summary (including regular and partitioned indexes) ==='
SELECT n.nspname AS schema_name,
       CASE c.relkind
           WHEN 'r' THEN 'table'
           WHEN 'p' THEN 'partitioned table'
           WHEN 'v' THEN 'view'
           WHEN 'm' THEN 'materialized view'
           WHEN 'f' THEN 'foreign table'
           WHEN 'S' THEN 'sequence'
           WHEN 'i' THEN 'index'
           WHEN 'I' THEN 'partitioned index'
           ELSE c.relkind::text
       END AS object_type,
       c.relkind,
       pg_get_userbyid(c.relowner) AS object_owner,
       COUNT(*) AS object_count,
       COUNT(*) FILTER (
           WHERE pg_get_userbyid(c.relowner) <> 'dsbit_admin_owner'
       ) AS non_expected_owner_count
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'dsbit_admin'
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S', 'i', 'I')
GROUP BY n.nspname, c.relkind, c.relowner
ORDER BY object_type, object_owner;

\echo '=== 5b. dsbit_admin schema tables, views, materialized views, foreign tables, sequences: owners and ACLs ==='
SELECT n.nspname AS schema_name,
       c.relname AS object_name,
       c.relkind,
       CASE c.relkind
           WHEN 'r' THEN 'table'
           WHEN 'p' THEN 'partitioned table'
           WHEN 'v' THEN 'view'
           WHEN 'm' THEN 'materialized view'
           WHEN 'f' THEN 'foreign table'
           WHEN 'S' THEN 'sequence'
           ELSE c.relkind::text
       END AS object_type,
       pg_get_userbyid(c.relowner) AS object_owner,
       c.relacl AS stored_object_acl,
       CASE WHEN c.relacl IS NULL
            THEN 'implicit_default_acl'
            ELSE 'stored_acl'
       END AS acl_source,
       x.grantee AS grantee_oid,
       (x.grantee = 0) AS is_public,
       CASE WHEN x.grantee = 0 THEN 'PUBLIC'
            ELSE pg_get_userbyid(x.grantee)
       END AS grantee_name,
       x.privilege_type,
       x.is_grantable
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
CROSS JOIN LATERAL aclexplode(
    COALESCE(
        c.relacl,
        CASE WHEN c.relkind = 'S'
             THEN acldefault('S', c.relowner)
             ELSE acldefault('r', c.relowner)
        END
    )
) AS x
WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S')
  AND n.nspname = 'dsbit_admin'
ORDER BY c.relname, acl_source, grantee_name, x.privilege_type;

\echo '=== 6. Effective table/view privileges for app and ro in dsbit_admin ==='
SELECT n.nspname AS schema_name,
       c.relname AS object_name,
       c.relkind,
       r.role_name,
       has_table_privilege(r.role_name, c.oid, 'SELECT') AS can_select,
       has_table_privilege(r.role_name, c.oid, 'INSERT') AS can_insert,
       has_table_privilege(r.role_name, c.oid, 'UPDATE') AS can_update,
       has_table_privilege(r.role_name, c.oid, 'DELETE') AS can_delete,
       has_table_privilege(r.role_name, c.oid, 'TRUNCATE') AS can_truncate,
       has_table_privilege(r.role_name, c.oid, 'REFERENCES') AS can_references,
       has_table_privilege(r.role_name, c.oid, 'TRIGGER') AS can_trigger
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
CROSS JOIN (VALUES ('dsbit_admin_app'), ('dsbit_admin_ro')) AS r(role_name)
WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f')
  AND n.nspname = 'dsbit_admin'
ORDER BY c.relname, r.role_name;

\echo '=== 7. Effective sequence privileges for app and ro in dsbit_admin ==='
SELECT n.nspname AS schema_name,
       c.relname AS sequence_name,
       r.role_name,
       has_sequence_privilege(r.role_name, c.oid, 'USAGE') AS can_usage,
       has_sequence_privilege(r.role_name, c.oid, 'SELECT') AS can_select,
       has_sequence_privilege(r.role_name, c.oid, 'UPDATE') AS can_update,
       pg_get_userbyid(c.relowner) AS sequence_owner
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
CROSS JOIN (VALUES ('dsbit_admin_app'), ('dsbit_admin_ro')) AS r(role_name)
WHERE c.relkind = 'S'
  AND n.nspname = 'dsbit_admin'
ORDER BY c.relname, r.role_name;

-- Scope note: this query covers only the three target roles, not all cluster roles.
\echo '=== 8. Default privileges for the three target roles only (not cluster-wide) ==='
SELECT pg_get_userbyid(d.defaclrole) AS grantor_role,
       COALESCE(n.nspname, '(all schemas)') AS schema_scope,
       d.defaclobjtype AS object_type_code,
       'pg_default_acl' AS acl_source,
       x.grantee AS grantee_oid,
       (x.grantee = 0) AS is_public,
       CASE WHEN x.grantee = 0 THEN 'PUBLIC'
            ELSE pg_get_userbyid(x.grantee)
       END AS grantee_name,
       x.privilege_type,
       x.is_grantable
FROM pg_default_acl AS d
LEFT JOIN pg_namespace AS n ON n.oid = d.defaclnamespace
CROSS JOIN LATERAL aclexplode(d.defaclacl) AS x
WHERE pg_get_userbyid(d.defaclrole) IN
      ('dsbit_admin_owner', 'dsbit_admin_app', 'dsbit_admin_ro')
ORDER BY grantor_role, schema_scope, object_type_code,
         grantee_name, x.privilege_type;

\echo '=== 9. Special permission boundaries: audit_events and schema_migrations (dsbit_admin) ==='
SELECT n.nspname AS schema_name,
       c.relname AS object_name,
       c.relkind,
       pg_get_userbyid(c.relowner) AS object_owner,
       c.relacl AS stored_acl,
       CASE WHEN c.relacl IS NULL
            THEN 'implicit_default_acl'
            ELSE 'stored_acl'
       END AS acl_source
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'dsbit_admin'
  AND c.relname IN ('audit_events', 'schema_migrations')
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S')
ORDER BY c.relname;

SELECT n.nspname AS schema_name,
       c.relname AS object_name,
       CASE WHEN c.relacl IS NULL
            THEN 'implicit_default_acl'
            ELSE 'stored_acl'
       END AS acl_source,
       x.grantee AS grantee_oid,
       (x.grantee = 0) AS is_public,
       CASE WHEN x.grantee = 0 THEN 'PUBLIC'
            ELSE pg_get_userbyid(x.grantee)
       END AS grantee_name,
       x.privilege_type,
       x.is_grantable
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
CROSS JOIN LATERAL aclexplode(
    COALESCE(c.relacl, acldefault('r', c.relowner))
) AS x
WHERE n.nspname = 'dsbit_admin'
  AND c.relname IN ('audit_events', 'schema_migrations')
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
ORDER BY c.relname, grantee_name, x.privilege_type;

-- Effective privileges for the two special objects, if present.
SELECT n.nspname AS schema_name,
       c.relname AS object_name,
       r.role_name,
       has_table_privilege(r.role_name, c.oid, 'SELECT') AS can_select,
       has_table_privilege(r.role_name, c.oid, 'INSERT') AS can_insert,
       has_table_privilege(r.role_name, c.oid, 'UPDATE') AS can_update,
       has_table_privilege(r.role_name, c.oid, 'DELETE') AS can_delete
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
CROSS JOIN (VALUES ('dsbit_admin_app'), ('dsbit_admin_ro')) AS r(role_name)
WHERE n.nspname = 'dsbit_admin'
  AND c.relname IN ('audit_events', 'schema_migrations')
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
ORDER BY c.relname, r.role_name;

\echo '=== 10. Migration ledger discovery and row count (read-only dynamic SELECT only) ==='
SELECT n.nspname AS schema_name,
       c.relname AS table_name,
       a.attnum AS ordinal_position,
       a.attname AS column_name,
       pg_catalog.format_type(a.atttypid, a.atttypmod) AS data_type,
       a.attnotnull AS not_null
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
JOIN pg_attribute AS a ON a.attrelid = c.oid
WHERE c.relname = 'schema_migrations'
  AND c.relkind IN ('r', 'p')
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY n.nspname, c.relname, a.attnum;

-- psql executes only the SELECT COUNT(*) statements generated below.
-- If multiple schema_migrations tables exist, each is reported separately.
SELECT CASE
         WHEN COUNT(*) = 0 THEN
           'SELECT ''schema_migrations: NOT FOUND'' AS ledger_status'
         ELSE
           string_agg(
             format(
               'SELECT %L AS ledger_table, COUNT(*) AS row_count FROM %I.%I',
               n.nspname || '.' || c.relname, n.nspname, c.relname
             ),
             E'\nUNION ALL\n'
           )
       END
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE c.relname = 'schema_migrations'
  AND c.relkind IN ('r', 'p')
\gexec

\echo '=== 11. End of read-only inspection ==='
SELECT current_database() AS database_name,
       current_setting('transaction_read_only') AS transaction_read_only;

ROLLBACK;
\echo 'Read-only inspection completed; transaction rolled back.'