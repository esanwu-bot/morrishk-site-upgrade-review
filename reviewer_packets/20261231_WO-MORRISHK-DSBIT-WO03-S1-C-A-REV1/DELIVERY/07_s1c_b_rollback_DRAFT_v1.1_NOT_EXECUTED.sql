-- =============================================================================
-- DRAFT ONLY / NOT_EXECUTED
-- Work order: WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01 (v1.1 revision)
-- Purpose: precisely scoped rollback draft after a hypothetical future S1-C-B
--          COMMIT. NOT authorized; requires separate explicit Owner approval.
-- Target database: dsbit_wo03_s1b1_test
-- Target role: dsbit_business_read
--
-- Explicitly NOT used:
--   * broad ownership-cleanup commands (unqualified cleanup is forbidden here)
--   * function-wide GRANT to PUBLIC (S1-C-B does not change any function ACL)
--   * any global PUBLIC database/schema cleanup, default ACL change, or
--     other-database ACL change
--
-- Rollback only:
--   1. Asserts role owns no database objects (fail-closed otherwise).
--   2. Revokes exactly the target-database CONNECT, dsbit_admin schema USAGE,
--      and the 66 column-level SELECT grants on the five tables.
--   3. Drops the role; role-level settings disappear with DROP ROLE.
-- =============================================================================

BEGIN;

DO $$
DECLARE
    role_oid oid;
BEGIN
    IF current_database() <> 'dsbit_wo03_s1b1_test' THEN
        RAISE EXCEPTION 'S1-C-B rollback refused: current_database()=%', current_database();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname = current_user AND (rolsuper OR rolcreaterole)
    ) THEN
        RAISE EXCEPTION 'S1-C-B rollback refused: current_user % needs CREATEROLE or SUPERUSER', current_user;
    END IF;

    SELECT oid INTO role_oid FROM pg_roles WHERE rolname = 'dsbit_business_read';
    IF role_oid IS NULL THEN
        RAISE EXCEPTION 'S1-C-B rollback refused: role dsbit_business_read is absent';
    END IF;

    -- Fail-closed ownership checks in this database: never silently drop objects.
    IF EXISTS (SELECT 1 FROM pg_class WHERE relowner = role_oid)
       OR EXISTS (SELECT 1 FROM pg_namespace WHERE nspowner = role_oid)
       OR EXISTS (SELECT 1 FROM pg_proc WHERE proowner = role_oid)
       OR EXISTS (SELECT 1 FROM pg_type WHERE typowner = role_oid) THEN
        RAISE EXCEPTION 'S1-C-B rollback refused: role owns objects; manual review required';
    END IF;
END
$$;

-- 1. Revoke the exact column-level SELECT grants on the five target tables.
REVOKE SELECT (
    product_id, lifecycle_stage, product_label, description, current_identity_id,
    product_business_key, data_version, row_version, withdrawal_kind,
    allow_withdrawn_restore, last_publication_sync, scope, created_by, created_at, updated_at
) ON TABLE dsbit_admin.products FROM dsbit_business_read;

REVOKE SELECT (
    identity_id, product_id, mpn_raw, brand_raw, mpn_norm, brand_norm,
    normalizer_version, identity_state, active, confirmed_by, confirmed_at,
    change_reason, conflict_note, source_document_id, created_at, updated_at
) ON TABLE dsbit_admin.product_identities FROM dsbit_business_read;

REVOKE SELECT (
    document_id, title, source_type, data_origin, synthetic_notice,
    current_version_id, created_by, created_at, updated_at
) ON TABLE dsbit_admin.documents FROM dsbit_business_read;

REVOKE SELECT (
    version_id, document_id, document_version, file_sha256, version_state,
    is_archived, note, source_file, source_file_size_bytes, parse_status,
    qc_status, evidence_count, current_parser_run_id, registered_at,
    changed_at, changed_by
) ON TABLE dsbit_admin.document_versions FROM dsbit_business_read;

REVOKE SELECT (
    link_id, product_id, document_id, relation_role, linked_by, reason,
    linked_at, unlinked_at, unlinked_by, unlink_reason
) ON TABLE dsbit_admin.product_documents FROM dsbit_business_read;

-- 2. Revoke any table-level privileges on the same five tables (fail-closed;
--    expected no-op because S1-C-B granted no table-level privileges).
REVOKE ALL PRIVILEGES ON TABLE
    dsbit_admin.products,
    dsbit_admin.product_identities,
    dsbit_admin.documents,
    dsbit_admin.document_versions,
    dsbit_admin.product_documents
FROM dsbit_business_read;

-- 3. Revoke schema USAGE and target-database CONNECT granted by S1-C-B.
REVOKE USAGE ON SCHEMA dsbit_admin FROM dsbit_business_read;
REVOKE CONNECT ON DATABASE dsbit_wo03_s1b1_test FROM dsbit_business_read;

-- 4. Drop the role; role-level SET entries are removed with the role.
--    No broad ownership cleanup. No function ACL restore.
DROP ROLE dsbit_business_read;

COMMIT;

-- =============================================================================
-- POST-ROLLBACK READ-ONLY VERIFICATION (separate; see
-- 08_s1c_b_verification_checklist_v1.1.md):
--   * role absent
--   * no SELECT privileges/ACL entries attributable to the role on the 5 tables
--   * schema dsbit_admin and database target have no target-role entries
--   * other databases' ACLs, function ACLs, PUBLIC ACLs and pg_default_acl
--     remain unchanged from the pre-S1-C-B snapshot
--   * note: PostgreSQL may retain materialized ACL array representation rather
--     than NULL after GRANT/REVOKE; semantic privilege set must match pre-state
-- =============================================================================
