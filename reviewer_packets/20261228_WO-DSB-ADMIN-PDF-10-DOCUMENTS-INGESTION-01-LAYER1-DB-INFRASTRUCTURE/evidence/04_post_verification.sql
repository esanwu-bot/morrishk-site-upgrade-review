-- Post-execution read-only verification for layer 1 database infrastructure
SELECT current_setting('transaction_read_only') AS tx_read_only, current_user, version();

SELECT rolname, rolsuper, rolcanlogin, rolcreatedb, rolcreaterole, rolinherit
FROM pg_roles
WHERE rolname LIKE 'dsbit_admin_%'
ORDER BY rolname;

SELECT rolname, rolcanlogin, rolpassword IS NULL AS password_is_null
FROM pg_authid
WHERE rolname LIKE 'dsbit_admin_%'
ORDER BY rolname;

SELECT datname, pg_get_userbyid(datdba) AS owner, pg_encoding_to_char(encoding) AS encoding, datcollate, datctype
FROM pg_database
WHERE datname = 'dsbit_admin_local';

SELECT datname, pg_get_userbyid(datdba) AS owner
FROM pg_database
ORDER BY datname;

SELECT n.nspname AS schema_name, pg_get_userbyid(n.nspowner) AS owner
FROM pg_namespace n
WHERE n.nspname = 'dsbit_admin';

SELECT count(*) AS user_tables
FROM pg_tables
WHERE schemaname = 'dsbit_admin';

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'dsbit_admin'
ORDER BY table_name;

SELECT count(*) AS user_views
FROM information_schema.views
WHERE table_schema = 'dsbit_admin';

SELECT table_name
FROM information_schema.views
WHERE table_schema = 'dsbit_admin'
ORDER BY table_name;

SELECT c.relkind, count(*) AS object_count, min(pg_get_userbyid(c.relowner)) AS min_owner, max(pg_get_userbyid(c.relowner)) AS max_owner
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'dsbit_admin'
  AND c.relkind IN ('r','v','m','S','i')
GROUP BY c.relkind
ORDER BY c.relkind;

SELECT count(*) AS non_owner_objects
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'dsbit_admin'
  AND c.relkind IN ('r','v','m','S')
  AND pg_get_userbyid(c.relowner) <> 'dsbit_admin_owner';

SELECT
  has_schema_privilege('dsbit_admin_app','dsbit_admin','USAGE') AS app_schema_usage,
  has_schema_privilege('dsbit_admin_app','dsbit_admin','CREATE') AS app_schema_create,
  has_database_privilege('dsbit_admin_app','dsbit_admin_local','CREATE') AS app_db_create,
  has_table_privilege('dsbit_admin_app','dsbit_admin.documents','SELECT') AS app_documents_select,
  has_table_privilege('dsbit_admin_app','dsbit_admin.documents','INSERT') AS app_documents_insert,
  has_table_privilege('dsbit_admin_app','dsbit_admin.documents','UPDATE') AS app_documents_update,
  has_table_privilege('dsbit_admin_app','dsbit_admin.documents','DELETE') AS app_documents_delete;

SELECT
  has_table_privilege('dsbit_admin_app','dsbit_admin.audit_events','SELECT') AS app_audit_select,
  has_table_privilege('dsbit_admin_app','dsbit_admin.audit_events','INSERT') AS app_audit_insert,
  has_table_privilege('dsbit_admin_app','dsbit_admin.audit_events','UPDATE') AS app_audit_update,
  has_table_privilege('dsbit_admin_app','dsbit_admin.audit_events','DELETE') AS app_audit_delete;

SELECT
  has_table_privilege('dsbit_admin_app','dsbit_admin.schema_migrations','SELECT') AS app_migrations_select,
  has_table_privilege('dsbit_admin_app','dsbit_admin.schema_migrations','INSERT') AS app_migrations_insert,
  has_table_privilege('dsbit_admin_app','dsbit_admin.schema_migrations','UPDATE') AS app_migrations_update,
  has_table_privilege('dsbit_admin_app','dsbit_admin.schema_migrations','DELETE') AS app_migrations_delete;

SELECT
  has_schema_privilege('dsbit_admin_ro','dsbit_admin','USAGE') AS ro_schema_usage,
  has_schema_privilege('dsbit_admin_ro','dsbit_admin','CREATE') AS ro_schema_create,
  has_table_privilege('dsbit_admin_ro','dsbit_admin.documents','SELECT') AS ro_documents_select,
  has_table_privilege('dsbit_admin_ro','dsbit_admin.documents','INSERT') AS ro_documents_insert,
  has_table_privilege('dsbit_admin_ro','dsbit_admin.audit_events','SELECT') AS ro_audit_select,
  has_table_privilege('dsbit_admin_ro','dsbit_admin.audit_events','INSERT') AS ro_audit_insert;

SELECT pg_get_userbyid(d.defaclrole) AS default_acl_role,
       n.nspname AS schema_name,
       d.defaclobjtype AS object_type,
       d.defaclacl::text AS default_acl
FROM pg_default_acl d
JOIN pg_namespace n ON n.oid = d.defaclnamespace
WHERE n.nspname = 'dsbit_admin'
ORDER BY default_acl_role, object_type;

SELECT count(*) AS schema_migrations_rows FROM dsbit_admin.schema_migrations;
SELECT count(*) AS document_version_trace_rows FROM dsbit_admin.v_document_version_trace;
SELECT count(*) AS parser_run_evidence_rows FROM dsbit_admin.v_parser_run_evidence;