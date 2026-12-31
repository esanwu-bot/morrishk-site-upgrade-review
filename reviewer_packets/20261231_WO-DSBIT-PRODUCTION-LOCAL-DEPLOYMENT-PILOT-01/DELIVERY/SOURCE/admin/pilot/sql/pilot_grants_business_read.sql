-- Local pilot least-privilege read-only grants for Business API v1.
-- Scope: ONLY database dsbit_production_pilot_local, schema dsbit_admin.
-- Applied by the pilot bootstrap migration owner; never executed against any
-- other database. Column lists exactly match the explicit SELECT projections
-- in business_read/postgres_reader.py and pilot_postgres.py.

REVOKE ALL ON DATABASE dsbit_production_pilot_local FROM PUBLIC;
GRANT CONNECT ON DATABASE dsbit_production_pilot_local
    TO dsbit_business_read, dsbit_parser_local, dsbit_admin_app;
GRANT USAGE ON SCHEMA dsbit_admin
    TO dsbit_business_read, dsbit_parser_local, dsbit_admin_app;

GRANT SELECT (
    product_id, lifecycle_stage, product_label, description,
    current_identity_id, product_business_key, data_version, row_version,
    withdrawal_kind, allow_withdrawn_restore, last_publication_sync, scope,
    created_by, created_at, updated_at
) ON TABLE dsbit_admin.products TO dsbit_business_read;

GRANT SELECT (
    identity_id, product_id, mpn_raw, brand_raw, mpn_norm, brand_norm,
    normalizer_version, identity_state, active, confirmed_by, confirmed_at,
    change_reason, conflict_note, source_document_id, created_at, updated_at
) ON TABLE dsbit_admin.product_identities TO dsbit_business_read;

GRANT SELECT (
    link_id, product_id, document_id, relation_role, linked_by, reason,
    linked_at, unlinked_at, unlinked_by, unlink_reason
) ON TABLE dsbit_admin.product_documents TO dsbit_business_read;

GRANT SELECT (
    document_id, title, source_type, data_origin, synthetic_notice,
    current_version_id, created_by, created_at, updated_at
) ON TABLE dsbit_admin.documents TO dsbit_business_read;

GRANT SELECT (
    version_id, document_id, document_version, file_sha256, version_state,
    is_archived, note, source_file, source_file_size_bytes, parse_status,
    qc_status, evidence_count, current_parser_run_id, registered_at,
    changed_at, changed_by
) ON TABLE dsbit_admin.document_versions TO dsbit_business_read;

GRANT SELECT (
    parser_run_id, version_id, input_source_sha256, run_status, qc_status,
    parser_version, run_dir, started_at, finished_at, created_at
) ON TABLE dsbit_admin.parser_runs TO dsbit_business_read;

GRANT SELECT (
    artifact_id, artifact_type, artifact_status, document_id, version_id,
    parser_run_id, file_size_bytes, media_type, schema_version, record_count,
    created_by, created_at
) ON TABLE dsbit_admin.document_artifacts TO dsbit_business_read;
