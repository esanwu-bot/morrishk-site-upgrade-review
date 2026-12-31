-- WO-MORRISHK-DSBIT-WO03-S1-A / S1-SRC-26 / S1-DB-01
-- 0004B_s1_pbk_enforce.sql : PG16 contract phase (authorized drafting only; DO NOT RUN in S1-A)
-- Requires gate proof from S1-SRC-18 that 0004-A + DATA-01 completed with
-- NULL=0, duplicate=0, valid format, valid triggers/indexes.

BEGIN;

DO $$
DECLARE
    null_count bigint;
    dup_count bigint;
    invalid_count bigint;
BEGIN
    SELECT count(*) INTO null_count
      FROM dsbit_admin.products WHERE product_business_key IS NULL;
    IF null_count <> 0 THEN
        RAISE EXCEPTION 'S1_GATE_FAILED: products.product_business_key NULL count=%', null_count;
    END IF;

    SELECT count(*) INTO dup_count FROM (
        SELECT product_business_key
          FROM dsbit_admin.products
         GROUP BY product_business_key
        HAVING count(*) > 1
    ) d;
    IF dup_count <> 0 THEN
        RAISE EXCEPTION 'S1_GATE_FAILED: duplicate product_business_key groups=%', dup_count;
    END IF;

    SELECT count(*) INTO invalid_count
      FROM dsbit_admin.products
     WHERE product_business_key !~ '^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$';
    IF invalid_count <> 0 THEN
        RAISE EXCEPTION 'S1_GATE_FAILED: invalid product_business_key rows=%', invalid_count;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'products_pbk_immutable_trg' AND NOT tgisinternal
    ) OR NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'products_pbk_required_on_insert_trg' AND NOT tgisinternal
    ) THEN
        RAISE EXCEPTION 'S1_GATE_FAILED: PBK trigger missing';
    END IF;
END $$;

ALTER TABLE dsbit_admin.products ALTER COLUMN product_business_key SET NOT NULL;

COMMENT ON COLUMN dsbit_admin.products.product_business_key IS
    'WO-03 S1 canonical immutable product_business_key (NOT NULL after 0004-B; never reverted to nullable).';

COMMIT;
