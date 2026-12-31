-- =============================================================================
-- DRAFT ONLY / NOT_EXECUTED
-- Work order: WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01 (v1.1 revision)
-- Phase: S1-C-B (CURRENT STATUS: NOT_GRANTED; do NOT execute without a new
--        explicit Owner authorization naming the execution identity)
-- Target database: dsbit_wo03_s1b1_test
-- Target role (to be created): dsbit_business_read
--
-- Scope of this revision (Owner-confirmed simplified scope):
--   * Column-level SELECT only on the five Business Read tables (66 columns);
--     legacy product_identities.product_business_key is EXCLUDED.
--   * No table-level SELECT grant; no write/DDL privileges.
--   * NO function ACL changes (no function-public execute revocation).
--   * NO global PUBLIC ACL cleanup; NO other-database ACL changes.
--   * NO default ACL changes.
--   * Credentials, pg_hba, connection config are OUT OF SCOPE.
--   * default_transaction_read_only=on is retained as defense-in-depth; the
--     security verification basis is actual ACL denial of writes.
--   * Rollback is separately scoped in 07_..._NOT_EXECUTED.sql and uses only
--     precisely scoped revokes and DROP ROLE (no broad ownership cleanup and
--     no function-wide GRANT).
--
-- Execution identity requirement:
--   CREATE ROLE / ALTER ROLE requires CREATEROLE or SUPERUSER. S1-C-A found
--   dsbit_wo03_s1b1_owner lacks both; only postgres was observed as
--   SUPERUSER+CREATEROLE. Owner must explicitly authorize the executor.
--
-- Credential note:
--   This draft contains no password (PASSWORD NULL). Authentication/credential
--   setup is not part of this supplement.
-- =============================================================================

BEGIN;

DO $$
DECLARE
    owner_oid oid;
    target_table_count integer;
BEGIN
    IF current_database() <> 'dsbit_wo03_s1b1_test' THEN
        RAISE EXCEPTION 'S1-C-B refused: current_database()=%', current_database();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname = current_user AND (rolsuper OR rolcreaterole)
    ) THEN
        RAISE EXCEPTION 'S1-C-B refused: current_user % needs CREATEROLE or SUPERUSER', current_user;
    END IF;

    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dsbit_business_read') THEN
        RAISE EXCEPTION 'S1-C-B refused: role dsbit_business_read already exists';
    END IF;

    SELECT oid INTO owner_oid FROM pg_roles WHERE rolname = 'dsbit_wo03_s1b1_owner';
    IF owner_oid IS NULL THEN
        RAISE EXCEPTION 'S1-C-B refused: expected owner role dsbit_wo03_s1b1_owner is absent';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'dsbit_admin') THEN
        RAISE EXCEPTION 'S1-C-B refused: schema dsbit_admin is absent';
    END IF;

    IF (SELECT nspowner FROM pg_namespace WHERE nspname = 'dsbit_admin') <> owner_oid THEN
        RAISE EXCEPTION 'S1-C-B refused: dsbit_admin owner changed';
    END IF;

    SELECT count(*) INTO target_table_count
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'dsbit_admin'
      AND c.relkind IN ('r', 'p')
      AND c.relname IN ('products', 'product_identities', 'documents', 'document_versions', 'product_documents');
    IF target_table_count <> 5 THEN
        RAISE EXCEPTION 'S1-C-B refused: expected 5 target tables, found %', target_table_count;
    END IF;

    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'dsbit_admin'
          AND c.relname IN ('products', 'product_identities', 'documents', 'document_versions', 'product_documents')
          AND c.relowner <> owner_oid
    ) THEN
        RAISE EXCEPTION 'S1-C-B refused: a target table is not owned by dsbit_wo03_s1b1_owner';
    END IF;

    IF (SELECT count(*) FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='products') <> 15
       OR (SELECT count(*) FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='product_identities') <> 17
       OR (SELECT count(*) FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='documents') <> 9
       OR (SELECT count(*) FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='document_versions') <> 16
       OR (SELECT count(*) FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='product_documents') <> 10 THEN
        RAISE EXCEPTION 'S1-C-B refused: target table column counts do not match the reviewed schema';
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema='dsbit_admin' AND table_name='product_identities'
          AND column_name='product_business_key'
    ) THEN
        RAISE EXCEPTION 'S1-C-B refused: expected excluded legacy column product_identities.product_business_key is absent';
    END IF;

    IF (SELECT count(*) FROM dsbit_admin.schema_migrations) <> 3 THEN
        RAISE EXCEPTION 'S1-C-B refused: schema_migrations expected 3 rows';
    END IF;
END
$$;

-- 1. Create dedicated role; no credential embedded.
CREATE ROLE dsbit_business_read
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT
    NOREPLICATION
    NOBYPASSRLS
    CONNECTION LIMIT 5
    PASSWORD NULL;

-- 2. Role-scoped settings (cluster-wide for this new role only; no other role
--    and no database default is changed). Default read-only is defense in depth;
--    actual ACL denial of writes remains the verification basis.
ALTER ROLE dsbit_business_read SET default_transaction_read_only = on;
ALTER ROLE dsbit_business_read SET search_path = pg_catalog;
ALTER ROLE dsbit_business_read SET statement_timeout = '3s';
ALTER ROLE dsbit_business_read SET lock_timeout = '1s';
ALTER ROLE dsbit_business_read SET idle_in_transaction_session_timeout = '5s';

-- 3. Database connection: target database only; do NOT alter any other database
--    or any PUBLIC database ACL.
GRANT CONNECT ON DATABASE dsbit_wo03_s1b1_test TO dsbit_business_read;

-- 4. Schema: only dsbit_admin USAGE; no CREATE and no other schema grants.
GRANT USAGE ON SCHEMA dsbit_admin TO dsbit_business_read;

-- 5. Explicit table-level write/DDL denial on the five target tables (role is
--    newly created and has no table-level privileges; this is fail-closed).
REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE
    dsbit_admin.products,
    dsbit_admin.product_identities,
    dsbit_admin.documents,
    dsbit_admin.document_versions,
    dsbit_admin.product_documents
FROM dsbit_business_read;

-- 6. Column-level SELECT grants (66 columns). No table-level SELECT is granted.
--    product_identities.product_business_key is intentionally omitted.

GRANT SELECT (
    product_id,
    lifecycle_stage,
    product_label,
    description,
    current_identity_id,
    product_business_key,
    data_version,
    row_version,
    withdrawal_kind,
    allow_withdrawn_restore,
    last_publication_sync,
    scope,
    created_by,
    created_at,
    updated_at
) ON TABLE dsbit_admin.products TO dsbit_business_read;

GRANT SELECT (
    identity_id,
    product_id,
    mpn_raw,
    brand_raw,
    mpn_norm,
    brand_norm,
    normalizer_version,
    identity_state,
    active,
    confirmed_by,
    confirmed_at,
    change_reason,
    conflict_note,
    source_document_id,
    created_at,
    updated_at
) ON TABLE dsbit_admin.product_identities TO dsbit_business_read;

GRANT SELECT (
    document_id,
    title,
    source_type,
    data_origin,
    synthetic_notice,
    current_version_id,
    created_by,
    created_at,
    updated_at
) ON TABLE dsbit_admin.documents TO dsbit_business_read;

GRANT SELECT (
    version_id,
    document_id,
    document_version,
    file_sha256,
    version_state,
    is_archived,
    note,
    source_file,
    source_file_size_bytes,
    parse_status,
    qc_status,
    evidence_count,
    current_parser_run_id,
    registered_at,
    changed_at,
    changed_by
) ON TABLE dsbit_admin.document_versions TO dsbit_business_read;

GRANT SELECT (
    link_id,
    product_id,
    document_id,
    relation_role,
    linked_by,
    reason,
    linked_at,
    unlinked_at,
    unlinked_by,
    unlink_reason
) ON TABLE dsbit_admin.product_documents TO dsbit_business_read;

-- Intentionally NO statements touching:
--   * function ACLs (no function-public execute revocation)
--   * PUBLIC database/schema ACLs
--   * other databases, other schemas, other tables/views/sequences
--   * pg_default_acl / default privilege changes
--   * credentials, pg_hba, connection configuration, DSBIT_V1_READ_DATABASE_URL

COMMIT;

-- =============================================================================
-- POST-EXECUTION VERIFICATION is defined in
-- 08_s1c_b_verification_checklist_v1.1.md (read-only; run separately).
-- =============================================================================
