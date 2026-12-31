SELECT 'final_target', current_database(), current_user;
SELECT 'pbk_column', is_nullable, data_type, col_description('dsbit_admin.products'::regclass, ordinal_position)
FROM information_schema.columns WHERE table_schema='dsbit_admin' AND table_name='products' AND column_name='product_business_key';
SELECT 'pbk_stats', count(*) AS products, count(*) FILTER (WHERE product_business_key IS NULL) AS null_count, count(DISTINCT product_business_key) AS distinct_count FROM dsbit_admin.products;
SELECT 'schema_migrations_count', count(*) FROM dsbit_admin.schema_migrations;
SELECT 'business_read_role_present', count(*) FROM pg_roles WHERE rolname='dsbit_business_read';
