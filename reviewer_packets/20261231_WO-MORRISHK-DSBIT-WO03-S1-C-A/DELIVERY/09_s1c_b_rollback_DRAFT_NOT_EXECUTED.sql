-- =============================================================================
-- DRAFT ONLY / NOT_EXECUTED
-- Work order: WO-MORRISHK-DSBIT-WO03-S1-C-READONLY-ROLE-ACL-01 (v1.0)
-- Purpose: rollback draft after a hypothetical future S1-C-B COMMIT.
-- STATUS: NOT_GRANTED; requires separate explicit Owner authorization.
-- Target database: dsbit_wo03_s1b1_test
-- Target role: dsbit_business_read
--
-- Scope:
--   1. Drop privileges/memberships/role settings associated with the role.
--   2. Drop the role itself.
--   3. Restore the pre-S1-C-B PUBLIC EXECUTE default on the 3 trigger
--      functions in dsbit_admin if S1-C-B executed the PUBLIC revoke.
-- Nothing else in dsbit_admin, public, or dsbit_admin_local is modified.
-- =============================================================================

BEGIN;

DO $$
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

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dsbit_business_read') THEN
        RAISE EXCEPTION 'S1-C-B rollback refused: role dsbit_business_read is absent';
    END IF;
END
$$;

-- Drop any objects owned by the role (none expected) and revoke all grants
-- and role-level settings associated with it.
DROP OWNED BY dsbit_business_read;

-- Remove the role. Any active sessions must be closed by an independently
-- authorized operational step if DROP ROLE reports active sessions.
DROP ROLE dsbit_business_read;

-- Restore pre-S1-C-B function ACL: all 3 dsbit_admin trigger functions had
-- owner EXECUTE + PUBLIC EXECUTE before S1-C-B.
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin TO PUBLIC;

COMMIT;

-- POST-ROLLBACK READ-ONLY CHECK (run separately):
--   - role dsbit_business_read absent from pg_roles
--   - no pg_auth_members rows involving it
--   - functions have PUBLIC EXECUTE + owner EXECUTE again
--   - schema/table/sequence ACLs match pre-S1-C-B snapshot
--   - schema_migrations still 3 rows; product_read absent; default ACLs empty
