-- =============================================================================
-- DRAFT ONLY / NOT_EXECUTED
-- Work order: WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01 (v1.0)
-- Phase: S1-C-B (CURRENT STATUS: NOT_GRANTED; do NOT execute without a new
--        explicit Owner authorization that names the execution identity)
-- Target database: dsbit_wo03_s1b1_test
-- Target role (to be created): dsbit_business_read
-- Evidence proposal: 07_dsbit_business_read_role_acl_proposal.md
--
-- Execution identity requirement:
--   The role executing this file needs CREATEROLE or SUPERUSER because of
--   CREATE ROLE / ALTER ROLE. In the observed instance dsbit_wo03_s1b1_owner
--   lacks both; only postgres was observed with SUPERUSER+CREATEROLE.
--   The Owner must explicitly authorize the execution identity before use.
--
-- Credential note:
--   This draft never contains a password. PASSWORD NULL creates the role
--   without a usable password until a separately authorized credential step
--   provisions SCRAM-SHA-256 credentials out-of-band.
-- =============================================================================

BEGIN;

DO $$
DECLARE
    owner_oid oid;
    relation_count integer;
    table_count integer;
    view_count integer;
    function_count integer;
    migration_count integer;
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

    SELECT count(*) INTO table_count
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'dsbit_admin' AND c.relkind IN ('r', 'p');
    SELECT count(*) INTO view_count
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'dsbit_admin' AND c.relkind IN ('v', 'm');
    SELECT count(*) INTO function_count
    FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
    WHERE n.nspname = 'dsbit_admin';
    SELECT count(*) INTO relation_count
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'dsbit_admin' AND c.relkind IN ('r', 'p', 'v', 'm', 'S');

    IF table_count <> 17 OR view_count <> 3 OR function_count <> 3 OR relation_count <> 20 THEN
        RAISE EXCEPTION 'S1-C-B refused: unexpected dsbit_admin object counts (tables=%, views=%, functions=%, relations=%)',
            table_count, view_count, function_count, relation_count;
    END IF;

    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'dsbit_admin' AND c.relkind IN ('r', 'p', 'v', 'm', 'S')
          AND c.relowner <> owner_oid
    ) THEN
        RAISE EXCEPTION 'S1-C-B refused: an object in dsbit_admin is not owned by dsbit_wo03_s1b1_owner';
    END IF;

    IF EXISTS (
        SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
        WHERE n.nspname = 'dsbit_admin' AND p.proowner <> owner_oid
    ) THEN
        RAISE EXCEPTION 'S1-C-B refused: a function in dsbit_admin is not owned by dsbit_wo03_s1b1_owner';
    END IF;

    SELECT count(*) INTO migration_count FROM dsbit_admin.schema_migrations;
    IF migration_count <> 3 THEN
        RAISE EXCEPTION 'S1-C-B refused: schema_migrations expected 3 rows, found %', migration_count;
    END IF;

    IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'product_read') THEN
        RAISE EXCEPTION 'S1-C-B refused: unexpected product_read schema exists';
    END IF;

    IF (SELECT count(*) FROM pg_default_acl) <> 0 THEN
        RAISE EXCEPTION 'S1-C-B refused: pg_default_acl is not empty';
    END IF;
END
$$;

-- 1. Create the dedicated role. No password is embedded in this draft.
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

-- 2. Database-local role settings: default read-only, safe search_path, timeouts.
ALTER ROLE dsbit_business_read IN DATABASE dsbit_wo03_s1b1_test
    SET default_transaction_read_only = on;
ALTER ROLE dsbit_business_read IN DATABASE dsbit_wo03_s1b1_test
    SET search_path = pg_catalog;
ALTER ROLE dsbit_business_read IN DATABASE dsbit_wo03_s1b1_test
    SET statement_timeout = '3s';
ALTER ROLE dsbit_business_read IN DATABASE dsbit_wo03_s1b1_test
    SET lock_timeout = '1s';
ALTER ROLE dsbit_business_read IN DATABASE dsbit_wo03_s1b1_test
    SET idle_in_transaction_session_timeout = '5s';

-- 3. Database-level privileges: explicit CONNECT only; CREATE revoked.
GRANT CONNECT ON DATABASE dsbit_wo03_s1b1_test TO dsbit_business_read;
REVOKE CREATE ON DATABASE dsbit_wo03_s1b1_test FROM dsbit_business_read;

-- 4. Schema-level privileges: USAGE only on dsbit_admin; all other explicit
--    schema privileges revoked.
REVOKE ALL PRIVILEGES ON SCHEMA dsbit_admin FROM dsbit_business_read;
GRANT USAGE ON SCHEMA dsbit_admin TO dsbit_business_read;
REVOKE CREATE ON SCHEMA dsbit_admin FROM dsbit_business_read;

-- 5. Remove any pre-existing explicit object grants from the new role
--    (expected no-op on a clean new role; fail-closed baseline).
REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA dsbit_admin FROM dsbit_business_read;
REVOKE ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA dsbit_admin FROM dsbit_business_read;
REVOKE ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM dsbit_business_read;

-- 6. Function hardening: the 3 trigger functions in dsbit_admin currently
--    inherit PUBLIC EXECUTE. Revoke that PUBLIC grant so the new read role
--    cannot execute them directly. Owner review of this PUBLIC ACL change is
--    required before execution (see proposal section 5.1).
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC;

-- 7. Grant only the five authorized table SELECT privileges.
GRANT SELECT ON TABLE
    dsbit_admin.products,
    dsbit_admin.product_identities,
    dsbit_admin.documents,
    dsbit_admin.document_versions,
    dsbit_admin.product_documents
TO dsbit_business_read;

-- 8. Explicitly revoke every write/DDL table privilege on the five tables
--    (CREATE is a schema/database privilege, revoked above).
REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE
    dsbit_admin.products,
    dsbit_admin.product_identities,
    dsbit_admin.documents,
    dsbit_admin.document_versions,
    dsbit_admin.product_documents
FROM dsbit_business_read;

COMMIT;

-- =============================================================================
-- POST-CHECK (to be run separately in read-only mode after COMMIT; NOT part
-- of this transaction):
--   - pg_roles attrs: LOGIN=true, SUPERUSER/CREATEDB/CREATEROLE/INHERIT/
--     REPLICATION/BYPASSRLS=false, CONNECTION LIMIT=5
--   - pg_auth_members: no rows involving dsbit_business_read
--   - has_schema_privilege(dsbit_admin, USAGE)=true, CREATE=false
--   - five tables: SELECT=true; INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/
--     TRIGGER=false; all other 12 tables and 3 views: SELECT=false
--   - functions: has_function_privilege(..., EXECUTE)=false; PUBLIC has no
--     EXECUTE on the 3 trigger functions
--   - pg_default_acl still 0; product_read absent; object owners unchanged
--   - actual login test only after separately authorized credential setup
-- =============================================================================
