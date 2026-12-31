SELECT 'target', current_database(), current_user, coalesce(inet_server_addr()::text,'local'), inet_server_port(), current_setting('server_version');
SELECT 'guard', (current_database() = 'dsbit_wo03_s1b1_test' AND current_user = 'dsbit_wo03_s1b1_owner');
SELECT 'column_before', column_name, data_type, is_nullable, coalesce(column_default,'<none>')
FROM information_schema.columns
WHERE table_schema='dsbit_admin' AND table_name='products' AND column_name='product_business_key';
SELECT 'products', count(*) AS total,
       count(*) FILTER (WHERE product_business_key IS NULL) AS null_count,
       count(DISTINCT product_business_key) AS distinct_nonnull
FROM dsbit_admin.products;
SELECT 'schema_migrations', count(*) FROM dsbit_admin.schema_migrations;
SELECT 'roles', string_agg(rolname, ',' ORDER BY rolname) FROM pg_roles WHERE rolname IN ('dsbit_wo03_s1b1_owner','dsbit_business_read');
