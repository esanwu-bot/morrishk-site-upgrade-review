-- Local pilot least-privilege parser-worker grants.
-- Scope: ONLY database dsbit_production_pilot_local, schema dsbit_admin.
-- The parser identity writes parser pipeline rows and updates linked products'
-- data_version through the accepted Admin domain service. It is NOT a
-- superuser and has no privileges on any other database.

GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE dsbit_admin.documents TO dsbit_parser_local;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE dsbit_admin.document_versions TO dsbit_parser_local;
GRANT SELECT, INSERT, UPDATE ON TABLE dsbit_admin.parser_runs TO dsbit_parser_local;
GRANT SELECT, INSERT, UPDATE ON TABLE dsbit_admin.document_artifacts TO dsbit_parser_local;
GRANT SELECT, INSERT ON TABLE dsbit_admin.evidence_manifests TO dsbit_parser_local;
GRANT SELECT, INSERT ON TABLE dsbit_admin.artifact_reviews TO dsbit_parser_local;
GRANT SELECT, INSERT ON TABLE dsbit_admin.audit_events TO dsbit_parser_local;

-- Needed by the accepted ParcelRun/Admin domain service when a parser run
-- updates a document version linked to active products (data_version bump)
-- and when local test identities are looked up; no unrelated write access.
GRANT SELECT, UPDATE ON TABLE dsbit_admin.products TO dsbit_parser_local;
GRANT SELECT ON TABLE dsbit_admin.product_documents TO dsbit_parser_local;
GRANT SELECT ON TABLE dsbit_admin.product_identities TO dsbit_parser_local;
GRANT SELECT ON TABLE dsbit_admin.users TO dsbit_parser_local;

-- Local-pilot-only: accepted local test login calls PostgresAdminStore.save_user(),
-- which rewrites the caller's own user row (same values except login counters).
-- Column-level UPDATE only; no INSERT/DELETE and no other user tables.
GRANT UPDATE (username, display_name, roles, active, failed_login_count, locked_until, created_at)
    ON TABLE dsbit_admin.users TO dsbit_parser_local;
