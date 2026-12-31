SELECT 'baseline_db', current_database(), current_user;
SELECT 's1_columns_present', count(*) FROM information_schema.columns WHERE table_schema='dsbit_admin' AND ((table_name='products' AND column_name IN ('product_business_key','data_version')) OR (table_name='document_versions' AND column_name='is_archived') OR (table_name='product_documents' AND column_name IN ('unlinked_at','unlinked_by','unlink_reason')));
SELECT 'schema_migrations_baseline_rows', count(*) FROM dsbit_admin.schema_migrations;
