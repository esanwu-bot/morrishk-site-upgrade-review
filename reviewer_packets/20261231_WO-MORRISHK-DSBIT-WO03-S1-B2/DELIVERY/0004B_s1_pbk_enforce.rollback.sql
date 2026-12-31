-- WO-MORRISHK-DSBIT-WO03-S1-A / S1-SRC-26
-- 0004B_s1_pbk_enforce.rollback.sql : IRREVERSIBLE BOUNDARY.
-- PBK NOT NULL is never reverted to nullable.  No data/constraint change is
-- performed; this script fails closed so the operator preserves the scene and
-- records FAILED_STOPPED.

BEGIN;
DO $$
BEGIN
    RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: 0004-B NOT NULL / PBK immutability must not be reverted to nullable; preserve scene and record FAILED_STOPPED';
END $$;
COMMIT;
