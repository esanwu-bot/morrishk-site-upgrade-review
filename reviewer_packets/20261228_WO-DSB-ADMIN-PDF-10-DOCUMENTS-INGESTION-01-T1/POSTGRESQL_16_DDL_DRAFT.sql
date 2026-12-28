-- ============================================================================
-- WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01
-- PostgreSQL 16 DDL DRAFT — DESIGN ONLY, DO NOT EXECUTE UNDER T1 AUTHORIZATION
-- ============================================================================
-- Authorization status at T1:
--   * PostgreSQL 16 technical selection: OWNER_DECIDED
--   * T1 read-only audit and database design: AUTHORIZED
--   * Database creation / DDL execution / migration: NOT_AUTHORIZED
--   * Admin code modification / local Admin data write: NOT_AUTHORIZED
--
-- This file is a reviewable design draft only. It HAS NOT BEEN EXECUTED.
--
-- Future execution preconditions (all require separate explicit Owner authorization):
--   1. A dedicated local database `dsbit_admin_local` exists, owned by
--      NOLOGIN role `dsbit_admin_owner`, encoding UTF8, locale C/C.
--   2. Dedicated roles exist:
--        dsbit_admin_owner  NOLOGIN, NOSUPERUSER, NOCREATEDB, NOCREATEROLE
--        dsbit_admin_app    LOGIN,   NOSUPERUSER, NOCREATEDB, NOCREATEROLE
--        dsbit_admin_ro     LOGIN,   NOSUPERUSER, NOCREATEDB, NOCREATEROLE
--      Passwords are set out-of-band (e.g. psql \password); never committed.
--   3. The DDL is applied in one transaction with ON_ERROR_STOP=1 under an
--      authorized local DBA LOGIN account (current local dev: `postgres`).
--      `dsbit_admin_owner` is NOLOGIN and MUST NOT be used as a psql -U login.
--      Before running this file, the DBA session must execute
--      `SET ROLE dsbit_admin_owner;` and verify:
--        session_user = <authorized DBA login>,
--        current_user = dsbit_admin_owner.
--      This ensures all created objects are owned by dsbit_admin_owner.
--      The Admin application runtime always uses `dsbit_admin_app`, never the
--      DBA login or `dsbit_admin_owner`.
--      CREATE DATABASE / CREATE ROLE are NOT included here because they are
--      cluster-level operations and are not authorized at T1.
--   4. The existing databases on this shared local cluster (including
--      icpdf_wp02_test, inquiry_agent, post163, tradeprocure, ytt, postgres)
--      must not be altered by this migration.
--   5. Default table privileges grant SELECT only to dsbit_admin_app/ro;
--      INSERT/UPDATE/DELETE for ordinary future tables must be granted
--      explicitly in each forward migration. Future audit/ledger tables must
--      not inherit UPDATE/DELETE.
--
-- Scope of this draft:
--   * Compatible persistence model for the current Ds Bit Admin local
--     application (users, products, identities, documents/versions,
--     product-document links, workflow records, integration tasks, audit,
--     idempotency keys).
--   * Additive traceability for B1 document ingestion: raw PDF metadata,
--     Parser Run references, QC status, and Evidence manifest metadata.
--   * No Evidence content/blob is stored; Admin does not expose /evidence.
-- ============================================================================

BEGIN;

SET LOCAL TIME ZONE 'UTC';
SET LOCAL search_path = dsbit_admin, pg_catalog;

CREATE SCHEMA IF NOT EXISTS dsbit_admin AUTHORIZATION dsbit_admin_owner;

-- ----------------------------------------------------------------------------
-- 0. Migration ledger (managed by owner/migration runner only)
-- ----------------------------------------------------------------------------
CREATE TABLE schema_migrations (
    version text PRIMARY KEY,
    description text NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now(),
    applied_by text NOT NULL DEFAULT current_user
);

-- ----------------------------------------------------------------------------
-- 1. Admin users (mirrors AdminUser Pydantic model)
-- ----------------------------------------------------------------------------
CREATE TABLE users (
    user_id text PRIMARY KEY,
    username text NOT NULL UNIQUE,
    display_name text NOT NULL,
    roles text[] NOT NULL,
    active boolean NOT NULL DEFAULT true,
    failed_login_count integer NOT NULL DEFAULT 0,
    locked_until timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT users_user_id_nonempty CHECK (length(btrim(user_id)) > 0),
    CONSTRAINT users_username_nonempty CHECK (length(btrim(username)) > 0),
    CONSTRAINT users_display_name_nonempty CHECK (length(btrim(display_name)) > 0),
    CONSTRAINT users_roles_valid CHECK (
        cardinality(roles) >= 1
        AND roles <@ ARRAY['R1','R2','R3','R4','R5']::text[]
    ),
    CONSTRAINT users_r3_r4_separation CHECK (
        NOT ('R3' = ANY(roles) AND 'R4' = ANY(roles))
    ),
    CONSTRAINT users_failed_login_nonneg CHECK (failed_login_count >= 0)
);

-- ----------------------------------------------------------------------------
-- 2. Documents (mirrors DocumentRecord + additive synthetic-origin metadata)
-- ----------------------------------------------------------------------------
CREATE TABLE documents (
    document_id text PRIMARY KEY,
    title text NOT NULL,
    source_type text NOT NULL DEFAULT 'DATASHEET_SYNTHETIC',
    data_origin text NOT NULL DEFAULT 'SYNTHETIC_TEST_DATA',
    synthetic_notice text,
    current_version_id text,
    created_by text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT documents_document_id_nonempty CHECK (length(btrim(document_id)) > 0),
    CONSTRAINT documents_title_nonempty CHECK (length(btrim(title)) > 0),
    CONSTRAINT documents_source_type_nonempty CHECK (length(btrim(source_type)) > 0),
    CONSTRAINT documents_data_origin_check CHECK (
        data_origin IN ('SYNTHETIC_TEST_DATA', 'REAL_BUSINESS_DATA')
    )
);

-- ----------------------------------------------------------------------------
-- 3. Document versions (mirrors DocumentVersion + additive traceability)
--    file_sha256 is the existing API field and maps to target source_sha256.
-- ----------------------------------------------------------------------------
CREATE TABLE document_versions (
    version_id text PRIMARY KEY,
    document_id text NOT NULL REFERENCES documents(document_id) ON DELETE RESTRICT,
    document_version text NOT NULL,
    file_sha256 text NOT NULL,
    version_state text NOT NULL DEFAULT 'REGISTERED',
    note text,
    -- Additive local document-ingestion trace fields (nullable for old records)
    source_file text,
    source_file_size_bytes bigint,
    parse_status text NOT NULL DEFAULT 'NOT_RUN',
    qc_status text,
    evidence_count integer,
    current_parser_run_id text,
    registered_at timestamptz NOT NULL DEFAULT now(),
    changed_at timestamptz NOT NULL DEFAULT now(),
    changed_by text,
    CONSTRAINT document_versions_document_version_nonempty CHECK (length(btrim(document_version)) > 0),
    CONSTRAINT document_versions_sha256_format CHECK (file_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT document_versions_version_state_check CHECK (
        version_state IN ('REGISTERED', 'VALID', 'SUPERSEDED', 'INVALIDATED', 'WITHDRAWN', 'ARCHIVED')
    ),
    CONSTRAINT document_versions_parse_status_check CHECK (
        parse_status IN ('NOT_RUN', 'COMPLETED', 'FAILED')
    ),
    CONSTRAINT document_versions_qc_status_check CHECK (
        qc_status IS NULL OR qc_status IN ('PASS', 'PASS_WITH_WARNINGS', 'FAIL')
    ),
    CONSTRAINT document_versions_evidence_count_nonneg CHECK (evidence_count IS NULL OR evidence_count >= 0),
    CONSTRAINT document_versions_source_file_nonempty CHECK (
        source_file IS NULL OR length(btrim(source_file)) > 0
    ),
    CONSTRAINT document_versions_source_size_nonneg CHECK (
        source_file_size_bytes IS NULL OR source_file_size_bytes >= 0
    ),
    CONSTRAINT document_versions_doc_version_unique UNIQUE (document_id, document_version),
    CONSTRAINT document_versions_doc_version_id_unique UNIQUE (document_id, version_id),
    CONSTRAINT document_versions_version_sha_unique UNIQUE (version_id, file_sha256)
);

ALTER TABLE documents
    ADD CONSTRAINT documents_current_version_fk
    FOREIGN KEY (document_id, current_version_id)
    REFERENCES document_versions (document_id, version_id)
    ON DELETE RESTRICT
    DEFERRABLE INITIALLY DEFERRED;

-- ----------------------------------------------------------------------------
-- 4. Parser runs (one version may have multiple retry runs; one is current)
--    Stage B-1 run fields are retained as trace metadata only.
-- ----------------------------------------------------------------------------
CREATE TABLE parser_runs (
    parser_run_id text PRIMARY KEY,
    version_id text NOT NULL,
    input_source_sha256 text NOT NULL,
    run_status text NOT NULL,
    failed_stage text,
    qc_status text,
    parser_callable text,
    parser_version text,
    parser_implementation_commit text,
    parser_fingerprint text,
    parser_fingerprint_lf_normalized text,
    requested_mpn text,
    page_count integer,
    table_count integer,
    candidate_count integer,
    evidence_count integer,
    quarantined_parameter_count integer,
    formal_parameter_count integer,
    run_dir text NOT NULL,
    run_manifest_relpath text NOT NULL,
    run_manifest_sha256 text,
    parse_result_relpath text,
    qc_report_relpath text,
    warnings jsonb NOT NULL DEFAULT '[]'::jsonb,
    error_code text,
    error_message text,
    started_at timestamptz,
    finished_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT parser_runs_status_check CHECK (run_status IN ('COMPLETED', 'FAILED')),
    CONSTRAINT parser_runs_failed_stage_check CHECK (
        failed_stage IS NULL OR failed_stage IN ('raw', 'parse', 'domain', 'evidence', 'eval', 'parquet', 'duckdb')
    ),
    CONSTRAINT parser_runs_qc_status_check CHECK (
        qc_status IS NULL OR qc_status IN ('PASS', 'PASS_WITH_WARNINGS', 'FAIL')
    ),
    CONSTRAINT parser_runs_input_sha_format CHECK (input_source_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT parser_runs_manifest_sha_format CHECK (
        run_manifest_sha256 IS NULL OR run_manifest_sha256 ~ '^[0-9a-f]{64}$'
    ),
    CONSTRAINT parser_runs_commit_format CHECK (
        parser_implementation_commit IS NULL OR parser_implementation_commit ~ '^[0-9a-f]{40}$'
    ),
    CONSTRAINT parser_runs_counts_nonneg CHECK (
        (page_count IS NULL OR page_count >= 0)
        AND (table_count IS NULL OR table_count >= 0)
        AND (candidate_count IS NULL OR candidate_count >= 0)
        AND (evidence_count IS NULL OR evidence_count >= 0)
        AND (quarantined_parameter_count IS NULL OR quarantined_parameter_count >= 0)
        AND (formal_parameter_count IS NULL OR formal_parameter_count >= 0)
    ),
    CONSTRAINT parser_runs_warnings_array CHECK (jsonb_typeof(warnings) = 'array'),
    CONSTRAINT parser_runs_version_run_unique UNIQUE (version_id, parser_run_id),
    CONSTRAINT parser_runs_version_source_fk
        FOREIGN KEY (version_id, input_source_sha256)
        REFERENCES document_versions (version_id, file_sha256)
        ON DELETE RESTRICT
);

ALTER TABLE document_versions
    ADD CONSTRAINT document_versions_current_parser_run_fk
    FOREIGN KEY (version_id, current_parser_run_id)
    REFERENCES parser_runs (version_id, parser_run_id)
    ON DELETE RESTRICT
    DEFERRABLE INITIALLY DEFERRED;

-- ----------------------------------------------------------------------------
-- 5. Evidence manifest metadata (reference only; never evidence content/blob)
--    Exactly one manifest summary row per Parser Run when evidence exists.
-- ----------------------------------------------------------------------------
CREATE TABLE evidence_manifests (
    evidence_manifest_id text PRIMARY KEY,
    parser_run_id text NOT NULL UNIQUE REFERENCES parser_runs(parser_run_id) ON DELETE RESTRICT,
    manifest_relpath text NOT NULL,
    manifest_sha256 text NOT NULL,
    evidence_status text NOT NULL,
    evidence_count integer NOT NULL DEFAULT 0,
    candidate_count integer NOT NULL DEFAULT 0,
    missing_evidence_count integer NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT evidence_manifests_path_nonempty CHECK (length(btrim(manifest_relpath)) > 0),
    CONSTRAINT evidence_manifests_sha_format CHECK (manifest_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT evidence_manifests_status_check CHECK (evidence_status IN ('COMPLETE', 'PARTIAL')),
    CONSTRAINT evidence_manifests_counts_nonneg CHECK (
        evidence_count >= 0 AND candidate_count >= 0 AND missing_evidence_count >= 0
    ),
    CONSTRAINT evidence_manifests_missing_le_candidates CHECK (missing_evidence_count <= candidate_count)
);

-- ----------------------------------------------------------------------------
-- 6. Products and product identities (mirror existing in-memory models)
-- ----------------------------------------------------------------------------
CREATE TABLE products (
    product_id text PRIMARY KEY,
    lifecycle_stage text NOT NULL DEFAULT 'L1',
    product_label text NOT NULL,
    description text,
    current_identity_id text,
    row_version integer NOT NULL DEFAULT 1,
    withdrawal_kind text,
    allow_withdrawn_restore boolean NOT NULL DEFAULT false,
    last_publication_sync text NOT NULL DEFAULT 'NONE',
    scope text NOT NULL DEFAULT 'default',
    created_by text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT products_stage_check CHECK (
        lifecycle_stage IN ('L1','L2','L3','L4','L5','L6','L7','L8','L9')
    ),
    CONSTRAINT products_row_version_positive CHECK (row_version >= 1),
    CONSTRAINT products_withdrawal_kind_check CHECK (
        withdrawal_kind IS NULL OR withdrawal_kind IN ('OPERATOR_HOLD', 'PERMANENT_RECALL')
    ),
    CONSTRAINT products_sync_check CHECK (
        last_publication_sync IN ('NONE', 'SYNCED', 'MISMATCH', 'PENDING')
    ),
    CONSTRAINT products_label_nonempty CHECK (length(btrim(product_label)) > 0)
);

CREATE TABLE product_identities (
    identity_id text PRIMARY KEY,
    product_id text NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    mpn_raw text NOT NULL,
    brand_raw text,
    mpn_norm text,
    brand_norm text,
    normalizer_version text,
    identity_state text NOT NULL DEFAULT 'RAW',
    active boolean NOT NULL DEFAULT true,
    product_business_key text,
    confirmed_by text,
    confirmed_at timestamptz,
    change_reason text,
    conflict_note text,
    source_document_id text REFERENCES documents(document_id) ON DELETE RESTRICT,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT product_identities_state_check CHECK (
        identity_state IN ('RAW', 'PENDING_BRAND', 'PENDING_CONFLICT', 'INVALID', 'PENDING_REVIEW', 'CONFIRMED')
    ),
    CONSTRAINT product_identities_mpn_nonempty CHECK (length(btrim(mpn_raw)) > 0)
);

ALTER TABLE products
    ADD CONSTRAINT products_current_identity_fk
    FOREIGN KEY (current_identity_id)
    REFERENCES product_identities (identity_id)
    ON DELETE RESTRICT
    DEFERRABLE INITIALLY DEFERRED;

CREATE UNIQUE INDEX product_identities_confirmed_brand_mpn_uq
    ON product_identities (COALESCE(brand_norm, ''), mpn_norm)
    WHERE identity_state = 'CONFIRMED' AND active = true;

CREATE UNIQUE INDEX product_identities_business_key_uq
    ON product_identities (product_business_key)
    WHERE product_business_key IS NOT NULL;

-- ----------------------------------------------------------------------------
-- 7. Product ⇄ document association (never auto-PRIMARY; PRIMARY needs reason)
-- ----------------------------------------------------------------------------
CREATE TABLE product_documents (
    link_id text PRIMARY KEY,
    product_id text NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    document_id text NOT NULL REFERENCES documents(document_id) ON DELETE RESTRICT,
    relation_role text NOT NULL DEFAULT 'SUPPORTING',
    linked_by text NOT NULL,
    reason text,
    linked_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT product_documents_role_check CHECK (relation_role IN ('PRIMARY', 'SUPPORTING')),
    CONSTRAINT product_documents_primary_reason_check CHECK (
        relation_role <> 'PRIMARY' OR length(btrim(COALESCE(reason, ''))) > 0
    ),
    CONSTRAINT product_documents_unique UNIQUE (product_id, document_id, relation_role)
);

-- ----------------------------------------------------------------------------
-- 8. Workflow, review, publication, integration tasks (store parity)
-- ----------------------------------------------------------------------------
CREATE TABLE state_transitions (
    transition_id text PRIMARY KEY,
    product_id text NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    from_stage text NOT NULL,
    to_stage text NOT NULL,
    action text NOT NULL,
    actor_id text NOT NULL,
    reason text,
    occurred_at timestamptz NOT NULL DEFAULT now(),
    correlation_id text NOT NULL,
    CONSTRAINT state_transitions_from_stage_check CHECK (from_stage IN ('L1','L2','L3','L4','L5','L6','L7','L8','L9')),
    CONSTRAINT state_transitions_to_stage_check CHECK (to_stage IN ('L1','L2','L3','L4','L5','L6','L7','L8','L9'))
);

CREATE TABLE reviews (
    review_id text PRIMARY KEY,
    product_id text NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    review_result text NOT NULL,
    reviewer_id text NOT NULL,
    reason text,
    reviewed_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT reviews_result_check CHECK (review_result IN ('APPROVED', 'REJECTED', 'SUBMITTED'))
);

CREATE TABLE publications (
    publication_id text PRIMARY KEY,
    product_id text NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    action text NOT NULL,
    before_state text NOT NULL,
    after_state text NOT NULL,
    api_visibility_expectation boolean NOT NULL,
    integration_task_id text,
    reason text NOT NULL,
    actor_id text NOT NULL,
    occurred_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT publications_before_stage_check CHECK (before_state IN ('L1','L2','L3','L4','L5','L6','L7','L8','L9')),
    CONSTRAINT publications_after_stage_check CHECK (after_state IN ('L1','L2','L3','L4','L5','L6','L7','L8','L9'))
);

CREATE TABLE integration_tasks (
    task_id text PRIMARY KEY,
    task_type text NOT NULL,
    product_id text NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    status text NOT NULL DEFAULT 'PENDING',
    attempt_count integer NOT NULL DEFAULT 0,
    last_error text,
    correlation_id text NOT NULL,
    resolution_note text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT integration_tasks_status_check CHECK (
        status IN ('PENDING', 'RUNNING', 'SUCCESS', 'FAILED', 'MANUAL_RESOLVED')
    ),
    CONSTRAINT integration_tasks_attempts_nonneg CHECK (attempt_count >= 0)
);

-- ----------------------------------------------------------------------------
-- 9. Audit and idempotency (audit sink persistence target; append-only app role)
-- ----------------------------------------------------------------------------
CREATE TABLE audit_events (
    audit_id text PRIMARY KEY,
    event_code text NOT NULL,
    occurred_at timestamptz NOT NULL DEFAULT now(),
    actor_id text NOT NULL,
    actor_name text NOT NULL,
    object_type text NOT NULL,
    object_id text NOT NULL,
    outcome text NOT NULL,
    reason text,
    request_id text NOT NULL,
    before_values jsonb NOT NULL DEFAULT '{}'::jsonb,
    after_values jsonb NOT NULL DEFAULT '{}'::jsonb,
    source_ip text,
    scope text NOT NULL DEFAULT 'default',
    CONSTRAINT audit_events_jsonb_objects CHECK (
        jsonb_typeof(before_values) = 'object' AND jsonb_typeof(after_values) = 'object'
    )
);

CREATE TABLE idempotency_keys (
    scope_key text PRIMARY KEY,
    response_payload jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- ----------------------------------------------------------------------------
-- 10. Indexes for existing query paths and traceability
-- ----------------------------------------------------------------------------
CREATE INDEX documents_updated_at_idx ON documents (updated_at DESC);
CREATE INDEX documents_source_type_idx ON documents (source_type);
CREATE INDEX document_versions_document_id_idx ON document_versions (document_id);
CREATE INDEX document_versions_file_sha256_idx ON document_versions (file_sha256);
CREATE INDEX document_versions_parse_status_idx ON document_versions (parse_status);
CREATE INDEX parser_runs_version_finished_idx ON parser_runs (version_id, finished_at DESC);
CREATE INDEX parser_runs_status_idx ON parser_runs (run_status);
CREATE INDEX evidence_manifests_parser_run_idx ON evidence_manifests (parser_run_id);
CREATE INDEX product_identities_product_idx ON product_identities (product_id);
CREATE INDEX product_documents_product_idx ON product_documents (product_id);
CREATE INDEX product_documents_document_idx ON product_documents (document_id);
CREATE INDEX state_transitions_product_idx ON state_transitions (product_id, occurred_at DESC);
CREATE INDEX reviews_product_idx ON reviews (product_id, reviewed_at DESC);
CREATE INDEX publications_product_idx ON publications (product_id, occurred_at DESC);
CREATE INDEX integration_tasks_product_idx ON integration_tasks (product_id, updated_at DESC);
CREATE INDEX audit_events_occurred_idx ON audit_events (occurred_at DESC);
CREATE INDEX audit_events_object_idx ON audit_events (object_type, object_id, occurred_at DESC);

-- ----------------------------------------------------------------------------
-- 11. Read views for target T4 fields and traceability (no evidence content)
-- ----------------------------------------------------------------------------
CREATE VIEW v_document_version_trace AS
SELECT
    d.document_id,
    d.title AS document_name,
    d.source_type AS document_type,
    d.data_origin,
    (d.data_origin = 'SYNTHETIC_TEST_DATA') AS is_synthetic_test_data,
    d.synthetic_notice,
    v.source_file,
    v.file_sha256 AS source_sha256,
    v.source_file_size_bytes,
    v.version_id,
    v.document_version AS version_label,
    v.version_state,
    v.current_parser_run_id AS parser_run_id,
    v.parse_status,
    v.qc_status,
    r.parser_version,
    r.parser_implementation_commit,
    r.requested_mpn,
    r.page_count,
    r.table_count,
    r.candidate_count,
    r.evidence_count,
    r.quarantined_parameter_count,
    r.formal_parameter_count,
    r.run_status AS parser_run_status,
    r.failed_stage,
    r.run_dir,
    r.run_manifest_relpath,
    r.run_manifest_sha256,
    e.evidence_manifest_id,
    e.manifest_relpath AS evidence_manifest_path,
    e.manifest_sha256 AS evidence_manifest_sha256,
    e.evidence_status,
    e.evidence_count AS evidence_manifest_count,
    e.candidate_count AS evidence_candidate_count,
    e.missing_evidence_count,
    v.registered_at AS version_created_at,
    v.changed_at AS version_updated_at,
    d.created_at AS document_created_at,
    d.updated_at AS document_updated_at
FROM documents d
JOIN document_versions v ON v.document_id = d.document_id
LEFT JOIN parser_runs r ON r.parser_run_id = v.current_parser_run_id
LEFT JOIN evidence_manifests e ON e.parser_run_id = r.parser_run_id;

CREATE VIEW v_parser_run_evidence AS
SELECT
    r.parser_run_id,
    v.document_id,
    v.version_id,
    v.file_sha256 AS source_sha256,
    r.run_status,
    r.failed_stage,
    r.qc_status,
    r.parser_version,
    r.parser_implementation_commit,
    e.evidence_manifest_id,
    e.evidence_status,
    e.evidence_count,
    e.candidate_count,
    e.missing_evidence_count,
    e.manifest_relpath AS evidence_manifest_path,
    e.manifest_sha256 AS evidence_manifest_sha256
FROM parser_runs r
JOIN document_versions v ON v.version_id = r.version_id
LEFT JOIN evidence_manifests e ON e.parser_run_id = r.parser_run_id;

-- ----------------------------------------------------------------------------
-- 12. Minimum privileges (roles are pre-provisioned outside this draft)
--     The DBA session must already run `SET ROLE dsbit_admin_owner;` before
--     this script (see header precondition 3). `dsbit_admin_owner` is NOLOGIN.
-- ----------------------------------------------------------------------------
REVOKE ALL ON SCHEMA dsbit_admin FROM PUBLIC;
GRANT USAGE ON SCHEMA dsbit_admin TO dsbit_admin_app, dsbit_admin_ro;

-- Read access for app/ro on tables and views.
GRANT SELECT ON ALL TABLES IN SCHEMA dsbit_admin TO dsbit_admin_app, dsbit_admin_ro;

-- Explicit DML grants for normal business tables only (not views, audit_events
-- or schema_migrations). This avoids granting write privileges on audit/ledger
-- objects or making views updateable through blanket table grants.
GRANT INSERT, UPDATE, DELETE ON
    dsbit_admin.users,
    dsbit_admin.documents,
    dsbit_admin.document_versions,
    dsbit_admin.parser_runs,
    dsbit_admin.evidence_manifests,
    dsbit_admin.products,
    dsbit_admin.product_identities,
    dsbit_admin.product_documents,
    dsbit_admin.state_transitions,
    dsbit_admin.reviews,
    dsbit_admin.publications,
    dsbit_admin.integration_tasks,
    dsbit_admin.idempotency_keys
TO dsbit_admin_app;

-- Append-only audit sink: app may SELECT/INSERT only, never UPDATE/DELETE.
REVOKE ALL ON dsbit_admin.audit_events FROM dsbit_admin_app;
GRANT SELECT, INSERT ON dsbit_admin.audit_events TO dsbit_admin_app;

-- Migration ledger: app may SELECT only; owner/migration runner writes it.
REVOKE ALL ON dsbit_admin.schema_migrations FROM dsbit_admin_app;
GRANT SELECT ON dsbit_admin.schema_migrations TO dsbit_admin_app;

-- Default privileges intentionally grant SELECT only. Future migrations must
-- explicitly GRANT DML to dsbit_admin_app for ordinary business tables, and
-- must keep future audit tables at SELECT/INSERT and ledger tables at SELECT.
ALTER DEFAULT PRIVILEGES FOR ROLE dsbit_admin_owner IN SCHEMA dsbit_admin
    GRANT SELECT ON TABLES TO dsbit_admin_app;
ALTER DEFAULT PRIVILEGES FOR ROLE dsbit_admin_owner IN SCHEMA dsbit_admin
    GRANT SELECT ON TABLES TO dsbit_admin_ro;

-- ----------------------------------------------------------------------------
-- 13. Documentation comments (selection)
-- ----------------------------------------------------------------------------
COMMENT ON SCHEMA dsbit_admin IS 'Ds Bit Admin local PostgreSQL 16 schema (draft; not created under T1)';
COMMENT ON TABLE documents IS 'Document metadata, mirroring DocumentRecord; title maps target document_name; source_type maps document_type';
COMMENT ON COLUMN documents.data_origin IS 'Additive marker: SYNTHETIC_TEST_DATA for this work order';
COMMENT ON TABLE document_versions IS 'Document versions mirroring DocumentVersion; file_sha256 maps target source_sha256';
COMMENT ON COLUMN document_versions.source_file IS 'Relative path to raw PDF under ingestion workspace source_pdfs/; DB stores metadata only';
COMMENT ON COLUMN document_versions.parse_status IS 'Denormalized current parse status: NOT_RUN / COMPLETED / FAILED';
COMMENT ON COLUMN document_versions.current_parser_run_id IS 'Maps target parser_run_id; must reference a parser_runs row for the same version_id';
COMMENT ON TABLE parser_runs IS 'Stage B-1 parser run trace; supports multiple runs per version with one current pointer';
COMMENT ON COLUMN parser_runs.input_source_sha256 IS 'Raw PDF SHA-256; composite FK enforces equality with document_versions.file_sha256';
COMMENT ON TABLE evidence_manifests IS 'Evidence manifest metadata only; no Evidence text/blob and no /evidence endpoint';
COMMENT ON VIEW v_document_version_trace IS 'Target T4/T5 fields: document_id, document_name, document_type, source_file, source_sha256, version_id, version_label, parser_run_id, parse_status, created_at, data_origin';
COMMENT ON VIEW v_parser_run_evidence IS 'Parser Run to Evidence manifest reference view (metadata only)';

COMMIT;

-- ============================================================================
-- END OF DDL DRAFT — NOT EXECUTED
-- ============================================================================