--
-- PostgreSQL database dump
--

\restrict THgjmLL8hc0hgM1gxZ70uNk9Ynu4hok6mRPioOUpxzJJRJGOZGusjBfqlr5BkdX

-- Dumped from database version 16.10
-- Dumped by pg_dump version 16.10

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: dsbit_admin; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA dsbit_admin;


--
-- Name: SCHEMA dsbit_admin; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON SCHEMA dsbit_admin IS 'Ds Bit Admin local PostgreSQL 16 schema (draft; not created under T1)';


--
-- Name: product_documents_unlink_immutable_fn(); Type: FUNCTION; Schema: dsbit_admin; Owner: -
--

CREATE FUNCTION dsbit_admin.product_documents_unlink_immutable_fn() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    IF OLD.unlinked_at IS NOT NULL THEN
        -- Unlinked history is immutable; re-link must INSERT a new link_id.
        RAISE EXCEPTION 'PRODUCT_DOCUMENT_UNLINKED_HISTORY_IMMUTABLE: link_id=%', OLD.link_id
            USING ERRCODE = '23514';
    END IF;
    -- active -> unlinked is the only allowed transition; completeness is
    -- enforced by product_documents_unlink_fields_chk.
    RETURN NEW;
END;
$$;


--
-- Name: products_pbk_immutable_fn(); Type: FUNCTION; Schema: dsbit_admin; Owner: -
--

CREATE FUNCTION dsbit_admin.products_pbk_immutable_fn() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    IF OLD.product_business_key IS NOT NULL
       AND NEW.product_business_key IS DISTINCT FROM OLD.product_business_key THEN
        RAISE EXCEPTION 'PRODUCT_BUSINESS_KEY_IMMUTABLE: product_id=%', OLD.product_id
            USING ERRCODE = '23514';
    END IF;
    -- NEW format is validated by CHECK constraint on insert/update.
    RETURN NEW;
END;
$$;


--
-- Name: products_pbk_required_on_insert_fn(); Type: FUNCTION; Schema: dsbit_admin; Owner: -
--

CREATE FUNCTION dsbit_admin.products_pbk_required_on_insert_fn() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    IF NEW.product_business_key IS NULL THEN
        RAISE EXCEPTION 'PRODUCT_BUSINESS_KEY_REQUIRED_ON_INSERT: product_id=%', NEW.product_id
            USING ERRCODE = '23502';
    END IF;
    RETURN NEW;
END;
$$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: artifact_reviews; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.artifact_reviews (
    review_id text NOT NULL,
    document_id text NOT NULL,
    version_id text NOT NULL,
    parser_run_id text NOT NULL,
    target_type text NOT NULL,
    target_id text NOT NULL,
    target_snapshot jsonb NOT NULL,
    decision text NOT NULL,
    review_note text DEFAULT ''::text NOT NULL,
    reviewed_by text NOT NULL,
    reviewed_by_name text NOT NULL,
    reviewed_at timestamp with time zone NOT NULL,
    revision integer NOT NULL,
    supersedes_review_id text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT artifact_reviews_decision_check CHECK ((decision = ANY (ARRAY['CONFIRMED'::text, 'REJECTED'::text, 'DEFERRED'::text]))),
    CONSTRAINT artifact_reviews_id_nonempty CHECK ((length(btrim(review_id)) > 0)),
    CONSTRAINT artifact_reviews_reviewed_by_name_nonempty CHECK ((length(btrim(reviewed_by_name)) > 0)),
    CONSTRAINT artifact_reviews_reviewed_by_nonempty CHECK ((length(btrim(reviewed_by)) > 0)),
    CONSTRAINT artifact_reviews_revision_positive CHECK ((revision >= 1)),
    CONSTRAINT artifact_reviews_revision_sequence_check CHECK ((((revision = 1) AND (supersedes_review_id IS NULL)) OR ((revision > 1) AND (supersedes_review_id IS NOT NULL)))),
    CONSTRAINT artifact_reviews_snapshot_object CHECK ((jsonb_typeof(target_snapshot) = 'object'::text)),
    CONSTRAINT artifact_reviews_target_id_nonempty CHECK ((length(btrim(target_id)) > 0)),
    CONSTRAINT artifact_reviews_target_type_check CHECK ((target_type = ANY (ARRAY['CANDIDATE_PARAMETER'::text, 'EVIDENCE'::text])))
);


--
-- Name: TABLE artifact_reviews; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON TABLE dsbit_admin.artifact_reviews IS 'Append-only human review history (CONFIRMED/REJECTED/DEFERRED) for candidate parameters/evidence of a parser run; never overwrites original parse outputs and never auto-publishes formal parameters';


--
-- Name: audit_events; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.audit_events (
    audit_id text NOT NULL,
    event_code text NOT NULL,
    occurred_at timestamp with time zone DEFAULT now() NOT NULL,
    actor_id text NOT NULL,
    actor_name text NOT NULL,
    object_type text NOT NULL,
    object_id text NOT NULL,
    outcome text NOT NULL,
    reason text,
    request_id text NOT NULL,
    before_values jsonb DEFAULT '{}'::jsonb NOT NULL,
    after_values jsonb DEFAULT '{}'::jsonb NOT NULL,
    source_ip text,
    scope text DEFAULT 'default'::text NOT NULL,
    CONSTRAINT audit_events_jsonb_objects CHECK (((jsonb_typeof(before_values) = 'object'::text) AND (jsonb_typeof(after_values) = 'object'::text)))
);


--
-- Name: document_artifacts; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.document_artifacts (
    artifact_id text NOT NULL,
    file_id text,
    artifact_type text NOT NULL,
    artifact_status text NOT NULL,
    document_id text NOT NULL,
    version_id text NOT NULL,
    parser_run_id text,
    source_artifact_id text,
    original_filename text,
    source_relpath text,
    source_origin_path text,
    storage_relpath text,
    file_sha256 text,
    file_size_bytes bigint,
    media_type text,
    schema_version text,
    record_count integer,
    created_by text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT document_artifacts_derived_rules_check CHECK (((artifact_type <> 'DERIVED_PDF'::text) OR (source_artifact_id IS NOT NULL))),
    CONSTRAINT document_artifacts_file_id_format CHECK (((file_id IS NULL) OR (file_id ~ '^(SRC|DER|JSON|PARQ|QC|MAN)-[0-9a-f]{32}$'::text))),
    CONSTRAINT document_artifacts_id_nonempty CHECK ((length(btrim(artifact_id)) > 0)),
    CONSTRAINT document_artifacts_media_type_check CHECK (((media_type IS NULL) OR (media_type = ANY (ARRAY['application/pdf'::text, 'application/json'::text, 'application/vnd.apache.parquet'::text])))),
    CONSTRAINT document_artifacts_non_source_origin_absent CHECK (((artifact_type = 'SOURCE_PDF'::text) OR (source_origin_path IS NULL))),
    CONSTRAINT document_artifacts_not_produced_check CHECK (((artifact_status <> ALL (ARRAY['NOT_PRODUCED_BY_STAGE_B1'::text, 'NOT_PRODUCED'::text])) OR ((artifact_type = 'DERIVED_PDF'::text) AND (file_id IS NULL) AND (storage_relpath IS NULL) AND (file_sha256 IS NULL) AND (file_size_bytes IS NULL) AND (media_type IS NULL) AND (schema_version IS NULL) AND (record_count IS NULL) AND (parser_run_id IS NOT NULL) AND (source_artifact_id IS NOT NULL)))),
    CONSTRAINT document_artifacts_original_filename_nonempty CHECK (((original_filename IS NULL) OR (length(btrim(original_filename)) > 0))),
    CONSTRAINT document_artifacts_parquet_record_count_check CHECK ((((artifact_type <> 'PARSE_PARQUET'::text) OR (artifact_status <> 'REGISTERED'::text) OR (record_count IS NOT NULL)) AND ((artifact_type = 'PARSE_PARQUET'::text) OR (record_count IS NULL)))),
    CONSTRAINT document_artifacts_parser_run_required_check CHECK (((artifact_status <> 'REGISTERED'::text) OR (artifact_type = 'SOURCE_PDF'::text) OR (parser_run_id IS NOT NULL))),
    CONSTRAINT document_artifacts_record_count_nonneg CHECK (((record_count IS NULL) OR (record_count >= 0))),
    CONSTRAINT document_artifacts_registered_fields_check CHECK (((artifact_status <> 'REGISTERED'::text) OR ((file_id IS NOT NULL) AND (storage_relpath IS NOT NULL) AND (file_sha256 IS NOT NULL) AND (file_size_bytes IS NOT NULL) AND (media_type IS NOT NULL) AND (source_relpath IS NOT NULL)))),
    CONSTRAINT document_artifacts_schema_version_nonempty CHECK (((schema_version IS NULL) OR (length(btrim(schema_version)) > 0))),
    CONSTRAINT document_artifacts_sha_format CHECK (((file_sha256 IS NULL) OR (file_sha256 ~ '^[0-9a-f]{64}$'::text))),
    CONSTRAINT document_artifacts_size_nonneg CHECK (((file_size_bytes IS NULL) OR (file_size_bytes >= 0))),
    CONSTRAINT document_artifacts_source_origin_nonempty CHECK (((source_origin_path IS NULL) OR (length(btrim(source_origin_path)) > 0))),
    CONSTRAINT document_artifacts_source_relpath_relative CHECK (((source_relpath IS NULL) OR ((length(btrim(source_relpath)) > 0) AND (source_relpath !~~ '/%'::text) AND (source_relpath !~~ '%\\%'::text) AND (source_relpath !~~ '%..%'::text)))),
    CONSTRAINT document_artifacts_source_rules_check CHECK (((artifact_type <> 'SOURCE_PDF'::text) OR ((artifact_status = 'REGISTERED'::text) AND (parser_run_id IS NULL) AND (source_artifact_id IS NULL) AND (original_filename IS NOT NULL) AND (source_origin_path IS NOT NULL) AND (media_type = 'application/pdf'::text)))),
    CONSTRAINT document_artifacts_status_check CHECK ((artifact_status = ANY (ARRAY['REGISTERED'::text, 'NOT_PRODUCED_BY_STAGE_B1'::text, 'NOT_PRODUCED'::text]))),
    CONSTRAINT document_artifacts_storage_relpath_nonempty CHECK (((storage_relpath IS NULL) OR (length(btrim(storage_relpath)) > 0))),
    CONSTRAINT document_artifacts_storage_relpath_relative CHECK (((storage_relpath IS NULL) OR ((storage_relpath !~~ '/%'::text) AND (storage_relpath !~~ '%\\%'::text) AND (storage_relpath !~~ '%..%'::text)))),
    CONSTRAINT document_artifacts_type_check CHECK ((artifact_type = ANY (ARRAY['SOURCE_PDF'::text, 'DERIVED_PDF'::text, 'PARSE_JSON'::text, 'PARSE_PARQUET'::text, 'QC_REPORT'::text, 'RUN_MANIFEST'::text])))
);


--
-- Name: TABLE document_artifacts; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON TABLE dsbit_admin.document_artifacts IS 'R1 six-type PDF pipeline artifact registry (source PDF, derived PDF status, parse JSON/Parquet, QC report, run manifest)';


--
-- Name: COLUMN document_artifacts.artifact_status; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.document_artifacts.artifact_status IS 'REGISTERED / NOT_PRODUCED_BY_STAGE_B1 (R1 fixed baseline only) / NOT_PRODUCED (new parser run DERIVED_PDF not produced)';


--
-- Name: document_versions; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.document_versions (
    version_id text NOT NULL,
    document_id text NOT NULL,
    document_version text NOT NULL,
    file_sha256 text NOT NULL,
    version_state text DEFAULT 'REGISTERED'::text NOT NULL,
    note text,
    source_file text,
    source_file_size_bytes bigint,
    parse_status text DEFAULT 'NOT_RUN'::text NOT NULL,
    qc_status text,
    evidence_count integer,
    current_parser_run_id text,
    registered_at timestamp with time zone DEFAULT now() NOT NULL,
    changed_at timestamp with time zone DEFAULT now() NOT NULL,
    changed_by text,
    is_archived boolean DEFAULT false NOT NULL,
    CONSTRAINT document_versions_document_version_nonempty CHECK ((length(btrim(document_version)) > 0)),
    CONSTRAINT document_versions_evidence_count_nonneg CHECK (((evidence_count IS NULL) OR (evidence_count >= 0))),
    CONSTRAINT document_versions_parse_status_check CHECK ((parse_status = ANY (ARRAY['NOT_RUN'::text, 'COMPLETED'::text, 'FAILED'::text]))),
    CONSTRAINT document_versions_qc_status_check CHECK (((qc_status IS NULL) OR (qc_status = ANY (ARRAY['PASS'::text, 'PASS_WITH_WARNINGS'::text, 'FAIL'::text])))),
    CONSTRAINT document_versions_sha256_format CHECK ((file_sha256 ~ '^[0-9a-f]{64}$'::text)),
    CONSTRAINT document_versions_source_file_nonempty CHECK (((source_file IS NULL) OR (length(btrim(source_file)) > 0))),
    CONSTRAINT document_versions_source_size_nonneg CHECK (((source_file_size_bytes IS NULL) OR (source_file_size_bytes >= 0))),
    CONSTRAINT document_versions_version_state_check CHECK ((version_state = ANY (ARRAY['REGISTERED'::text, 'VALID'::text, 'SUPERSEDED'::text, 'WITHDRAWN'::text, 'INVALIDATED'::text])))
);


--
-- Name: TABLE document_versions; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON TABLE dsbit_admin.document_versions IS 'Document versions mirroring DocumentVersion; file_sha256 maps target source_sha256';


--
-- Name: COLUMN document_versions.source_file; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.document_versions.source_file IS 'Relative path to raw PDF under ingestion workspace source_pdfs/; DB stores metadata only';


--
-- Name: COLUMN document_versions.parse_status; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.document_versions.parse_status IS 'Denormalized current parse status: NOT_RUN / COMPLETED / FAILED';


--
-- Name: COLUMN document_versions.current_parser_run_id; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.document_versions.current_parser_run_id IS 'Maps target parser_run_id; must reference a parser_runs row for the same version_id';


--
-- Name: COLUMN document_versions.is_archived; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.document_versions.is_archived IS 'WO-03 S1 independent archival attribute; archival is never written into version_state.';


--
-- Name: documents; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.documents (
    document_id text NOT NULL,
    title text NOT NULL,
    source_type text DEFAULT 'DATASHEET_SYNTHETIC'::text NOT NULL,
    data_origin text DEFAULT 'SYNTHETIC_TEST_DATA'::text NOT NULL,
    synthetic_notice text,
    current_version_id text,
    created_by text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT documents_data_origin_check CHECK ((data_origin = ANY (ARRAY['SYNTHETIC_TEST_DATA'::text, 'REAL_BUSINESS_DATA'::text, 'TEST_FIXTURE_UNVERIFIED_PROVENANCE'::text]))),
    CONSTRAINT documents_document_id_nonempty CHECK ((length(btrim(document_id)) > 0)),
    CONSTRAINT documents_source_type_nonempty CHECK ((length(btrim(source_type)) > 0)),
    CONSTRAINT documents_title_nonempty CHECK ((length(btrim(title)) > 0))
);


--
-- Name: TABLE documents; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON TABLE dsbit_admin.documents IS 'Document metadata, mirroring DocumentRecord; title maps target document_name; source_type maps document_type';


--
-- Name: COLUMN documents.data_origin; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.documents.data_origin IS 'SYNTHETIC_TEST_DATA / REAL_BUSINESS_DATA / TEST_FIXTURE_UNVERIFIED_PROVENANCE (local restricted test fixture; upstream provenance not verified)';


--
-- Name: evidence_manifests; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.evidence_manifests (
    evidence_manifest_id text NOT NULL,
    parser_run_id text NOT NULL,
    manifest_relpath text NOT NULL,
    manifest_sha256 text NOT NULL,
    evidence_status text NOT NULL,
    evidence_count integer DEFAULT 0 NOT NULL,
    candidate_count integer DEFAULT 0 NOT NULL,
    missing_evidence_count integer DEFAULT 0 NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT evidence_manifests_counts_nonneg CHECK (((evidence_count >= 0) AND (candidate_count >= 0) AND (missing_evidence_count >= 0))),
    CONSTRAINT evidence_manifests_missing_le_candidates CHECK ((missing_evidence_count <= candidate_count)),
    CONSTRAINT evidence_manifests_path_nonempty CHECK ((length(btrim(manifest_relpath)) > 0)),
    CONSTRAINT evidence_manifests_sha_format CHECK ((manifest_sha256 ~ '^[0-9a-f]{64}$'::text)),
    CONSTRAINT evidence_manifests_status_check CHECK ((evidence_status = ANY (ARRAY['COMPLETE'::text, 'PARTIAL'::text])))
);


--
-- Name: TABLE evidence_manifests; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON TABLE dsbit_admin.evidence_manifests IS 'Evidence manifest metadata only; no Evidence text/blob and no /evidence endpoint';


--
-- Name: idempotency_keys; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.idempotency_keys (
    scope_key text NOT NULL,
    response_payload jsonb NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: integration_tasks; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.integration_tasks (
    task_id text NOT NULL,
    task_type text NOT NULL,
    product_id text NOT NULL,
    status text DEFAULT 'PENDING'::text NOT NULL,
    attempt_count integer DEFAULT 0 NOT NULL,
    last_error text,
    correlation_id text NOT NULL,
    resolution_note text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT integration_tasks_attempts_nonneg CHECK ((attempt_count >= 0)),
    CONSTRAINT integration_tasks_status_check CHECK ((status = ANY (ARRAY['PENDING'::text, 'RUNNING'::text, 'SUCCESS'::text, 'FAILED'::text, 'MANUAL_RESOLVED'::text])))
);


--
-- Name: parser_runs; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.parser_runs (
    parser_run_id text NOT NULL,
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
    run_manifest_relpath text,
    run_manifest_sha256 text,
    parse_result_relpath text,
    qc_report_relpath text,
    warnings jsonb DEFAULT '[]'::jsonb NOT NULL,
    error_code text,
    error_message text,
    started_at timestamp with time zone,
    finished_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    run_metadata jsonb DEFAULT '{}'::jsonb NOT NULL,
    CONSTRAINT parser_runs_commit_format CHECK (((parser_implementation_commit IS NULL) OR (parser_implementation_commit ~ '^[0-9a-f]{40}$'::text))),
    CONSTRAINT parser_runs_counts_nonneg CHECK ((((page_count IS NULL) OR (page_count >= 0)) AND ((table_count IS NULL) OR (table_count >= 0)) AND ((candidate_count IS NULL) OR (candidate_count >= 0)) AND ((evidence_count IS NULL) OR (evidence_count >= 0)) AND ((quarantined_parameter_count IS NULL) OR (quarantined_parameter_count >= 0)) AND ((formal_parameter_count IS NULL) OR (formal_parameter_count >= 0)))),
    CONSTRAINT parser_runs_failed_stage_check CHECK (((failed_stage IS NULL) OR (failed_stage = ANY (ARRAY['raw'::text, 'parse'::text, 'domain'::text, 'evidence'::text, 'eval'::text, 'parquet'::text, 'duckdb'::text])))),
    CONSTRAINT parser_runs_input_sha_format CHECK ((input_source_sha256 ~ '^[0-9a-f]{64}$'::text)),
    CONSTRAINT parser_runs_manifest_sha_format CHECK (((run_manifest_sha256 IS NULL) OR (run_manifest_sha256 ~ '^[0-9a-f]{64}$'::text))),
    CONSTRAINT parser_runs_qc_status_check CHECK (((qc_status IS NULL) OR (qc_status = ANY (ARRAY['PASS'::text, 'PASS_WITH_WARNINGS'::text, 'FAIL'::text])))),
    CONSTRAINT parser_runs_run_metadata_object CHECK ((jsonb_typeof(run_metadata) = 'object'::text)),
    CONSTRAINT parser_runs_status_check CHECK ((run_status = ANY (ARRAY['QUEUED'::text, 'RUNNING'::text, 'COMPLETED'::text, 'FAILED'::text]))),
    CONSTRAINT parser_runs_warnings_array CHECK ((jsonb_typeof(warnings) = 'array'::text))
);


--
-- Name: TABLE parser_runs; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON TABLE dsbit_admin.parser_runs IS 'Stage B-1 parser run trace; supports multiple runs per version with one current pointer';


--
-- Name: COLUMN parser_runs.input_source_sha256; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.parser_runs.input_source_sha256 IS 'Raw PDF SHA-256; composite FK enforces equality with document_versions.file_sha256';


--
-- Name: COLUMN parser_runs.run_manifest_relpath; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.parser_runs.run_manifest_relpath IS 'Relative path to root run_manifest.json; NULL while QUEUED/RUNNING or if a failed process produced no manifest';


--
-- Name: COLUMN parser_runs.run_metadata; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.parser_runs.run_metadata IS 'Structured execution metadata: stage_statuses, sanitized command args, exit code, timeout, preflight facts (no secrets)';


--
-- Name: product_documents; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.product_documents (
    link_id text NOT NULL,
    product_id text NOT NULL,
    document_id text NOT NULL,
    relation_role text DEFAULT 'SUPPORTING'::text NOT NULL,
    linked_by text NOT NULL,
    reason text,
    linked_at timestamp with time zone DEFAULT now() NOT NULL,
    unlinked_at timestamp with time zone,
    unlinked_by text,
    unlink_reason text,
    CONSTRAINT product_documents_primary_reason_check CHECK (((relation_role <> 'PRIMARY'::text) OR (length(btrim(COALESCE(reason, ''::text))) > 0))),
    CONSTRAINT product_documents_role_check CHECK ((relation_role = ANY (ARRAY['PRIMARY'::text, 'SUPPORTING'::text]))),
    CONSTRAINT product_documents_unlink_fields_chk CHECK ((((unlinked_at IS NULL) AND (unlinked_by IS NULL) AND (unlink_reason IS NULL)) OR ((unlinked_at IS NOT NULL) AND (unlinked_by IS NOT NULL) AND (btrim(unlinked_by) <> ''::text) AND (unlink_reason IS NOT NULL) AND (btrim(unlink_reason) <> ''::text))))
);


--
-- Name: COLUMN product_documents.unlinked_at; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.product_documents.unlinked_at IS 'WO-03 S1 soft unlink timestamp; active means unlinked_at IS NULL; unlinked history is immutable.';


--
-- Name: product_identities; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.product_identities (
    identity_id text NOT NULL,
    product_id text NOT NULL,
    mpn_raw text NOT NULL,
    brand_raw text,
    mpn_norm text,
    brand_norm text,
    normalizer_version text,
    identity_state text DEFAULT 'RAW'::text NOT NULL,
    active boolean DEFAULT true NOT NULL,
    product_business_key text,
    confirmed_by text,
    confirmed_at timestamp with time zone,
    change_reason text,
    conflict_note text,
    source_document_id text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT product_identities_mpn_nonempty CHECK ((length(btrim(mpn_raw)) > 0)),
    CONSTRAINT product_identities_state_check CHECK ((identity_state = ANY (ARRAY['RAW'::text, 'PENDING_BRAND'::text, 'PENDING_CONFLICT'::text, 'INVALID'::text, 'PENDING_REVIEW'::text, 'CONFIRMED'::text])))
);


--
-- Name: COLUMN product_identities.product_business_key; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.product_identities.product_business_key IS 'DEPRECATED (WO-03 S1 F-11): retained only for historical audit; never written/read as canonical. Canonical is dsbit_admin.products.product_business_key.';


--
-- Name: products; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.products (
    product_id text NOT NULL,
    lifecycle_stage text DEFAULT 'L1'::text NOT NULL,
    product_label text NOT NULL,
    description text,
    current_identity_id text,
    row_version integer DEFAULT 1 NOT NULL,
    withdrawal_kind text,
    allow_withdrawn_restore boolean DEFAULT false NOT NULL,
    last_publication_sync text DEFAULT 'NONE'::text NOT NULL,
    scope text DEFAULT 'default'::text NOT NULL,
    created_by text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    product_business_key text NOT NULL,
    data_version bigint DEFAULT 1 NOT NULL,
    CONSTRAINT products_data_version_positive_chk CHECK ((data_version >= 1)),
    CONSTRAINT products_label_nonempty CHECK ((length(btrim(product_label)) > 0)),
    CONSTRAINT products_pbk_format_chk CHECK (((product_business_key IS NULL) OR (product_business_key ~ '^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$'::text))),
    CONSTRAINT products_row_version_positive CHECK ((row_version >= 1)),
    CONSTRAINT products_stage_check CHECK ((lifecycle_stage = ANY (ARRAY['L1'::text, 'L2'::text, 'L3'::text, 'L4'::text, 'L5'::text, 'L6'::text, 'L7'::text, 'L8'::text, 'L9'::text]))),
    CONSTRAINT products_sync_check CHECK ((last_publication_sync = ANY (ARRAY['NONE'::text, 'SYNCED'::text, 'MISMATCH'::text, 'PENDING'::text]))),
    CONSTRAINT products_withdrawal_kind_check CHECK (((withdrawal_kind IS NULL) OR (withdrawal_kind = ANY (ARRAY['OPERATOR_HOLD'::text, 'PERMANENT_RECALL'::text]))))
);


--
-- Name: COLUMN products.product_business_key; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.products.product_business_key IS 'WO-03 S1 canonical immutable product_business_key (NOT NULL after 0004-B; never reverted to nullable).';


--
-- Name: COLUMN products.data_version; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON COLUMN dsbit_admin.products.data_version IS 'WO-03 S1 aggregate data version: starts 1; atomically incremented exactly once per affected product per transaction.';


--
-- Name: publications; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.publications (
    publication_id text NOT NULL,
    product_id text NOT NULL,
    action text NOT NULL,
    before_state text NOT NULL,
    after_state text NOT NULL,
    api_visibility_expectation boolean NOT NULL,
    integration_task_id text,
    reason text NOT NULL,
    actor_id text NOT NULL,
    occurred_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT publications_after_stage_check CHECK ((after_state = ANY (ARRAY['L1'::text, 'L2'::text, 'L3'::text, 'L4'::text, 'L5'::text, 'L6'::text, 'L7'::text, 'L8'::text, 'L9'::text]))),
    CONSTRAINT publications_before_stage_check CHECK ((before_state = ANY (ARRAY['L1'::text, 'L2'::text, 'L3'::text, 'L4'::text, 'L5'::text, 'L6'::text, 'L7'::text, 'L8'::text, 'L9'::text])))
);


--
-- Name: reviews; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.reviews (
    review_id text NOT NULL,
    product_id text NOT NULL,
    review_result text NOT NULL,
    reviewer_id text NOT NULL,
    reason text,
    reviewed_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT reviews_result_check CHECK ((review_result = ANY (ARRAY['APPROVED'::text, 'REJECTED'::text, 'SUBMITTED'::text])))
);


--
-- Name: schema_migrations; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.schema_migrations (
    version text NOT NULL,
    description text NOT NULL,
    applied_at timestamp with time zone DEFAULT now() NOT NULL,
    applied_by text DEFAULT CURRENT_USER NOT NULL
);


--
-- Name: state_transitions; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.state_transitions (
    transition_id text NOT NULL,
    product_id text NOT NULL,
    from_stage text NOT NULL,
    to_stage text NOT NULL,
    action text NOT NULL,
    actor_id text NOT NULL,
    reason text,
    occurred_at timestamp with time zone DEFAULT now() NOT NULL,
    correlation_id text NOT NULL,
    CONSTRAINT state_transitions_from_stage_check CHECK ((from_stage = ANY (ARRAY['L1'::text, 'L2'::text, 'L3'::text, 'L4'::text, 'L5'::text, 'L6'::text, 'L7'::text, 'L8'::text, 'L9'::text]))),
    CONSTRAINT state_transitions_to_stage_check CHECK ((to_stage = ANY (ARRAY['L1'::text, 'L2'::text, 'L3'::text, 'L4'::text, 'L5'::text, 'L6'::text, 'L7'::text, 'L8'::text, 'L9'::text])))
);


--
-- Name: users; Type: TABLE; Schema: dsbit_admin; Owner: -
--

CREATE TABLE dsbit_admin.users (
    user_id text NOT NULL,
    username text NOT NULL,
    display_name text NOT NULL,
    roles text[] NOT NULL,
    active boolean DEFAULT true NOT NULL,
    failed_login_count integer DEFAULT 0 NOT NULL,
    locked_until timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT users_display_name_nonempty CHECK ((length(btrim(display_name)) > 0)),
    CONSTRAINT users_failed_login_nonneg CHECK ((failed_login_count >= 0)),
    CONSTRAINT users_r3_r4_separation CHECK ((NOT (('R3'::text = ANY (roles)) AND ('R4'::text = ANY (roles))))),
    CONSTRAINT users_roles_valid CHECK (((cardinality(roles) >= 1) AND (roles <@ ARRAY['R1'::text, 'R2'::text, 'R3'::text, 'R4'::text, 'R5'::text]))),
    CONSTRAINT users_user_id_nonempty CHECK ((length(btrim(user_id)) > 0)),
    CONSTRAINT users_username_nonempty CHECK ((length(btrim(username)) > 0))
);


--
-- Name: v_artifact_trace; Type: VIEW; Schema: dsbit_admin; Owner: -
--

CREATE VIEW dsbit_admin.v_artifact_trace AS
 SELECT d.document_id,
    d.title AS document_title,
    d.source_type AS document_type,
    d.data_origin,
    (d.data_origin = 'SYNTHETIC_TEST_DATA'::text) AS is_synthetic_test_data,
    d.synthetic_notice,
    v.version_id,
    v.document_version AS version_label,
    v.version_state,
    a.parser_run_id,
    r.run_status AS parser_run_status,
    r.qc_status,
    r.parser_version,
    r.parser_implementation_commit,
    a.artifact_id,
    a.file_id,
    a.artifact_type,
    a.artifact_status,
    a.source_artifact_id,
    a.original_filename,
    a.source_relpath,
    a.file_sha256,
    a.file_size_bytes,
    a.media_type,
    a.schema_version,
    a.record_count,
    a.created_by,
    a.created_at,
    r.run_manifest_sha256,
    r.warnings
   FROM (((dsbit_admin.documents d
     JOIN dsbit_admin.document_versions v ON ((v.document_id = d.document_id)))
     JOIN dsbit_admin.document_artifacts a ON (((a.document_id = d.document_id) AND (a.version_id = v.version_id))))
     LEFT JOIN dsbit_admin.parser_runs r ON ((r.parser_run_id = a.parser_run_id)));


--
-- Name: VIEW v_artifact_trace; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON VIEW dsbit_admin.v_artifact_trace IS 'R1 artifact trace view joining document, version, parser run, and artifact metadata without absolute paths';


--
-- Name: v_document_version_trace; Type: VIEW; Schema: dsbit_admin; Owner: -
--

CREATE VIEW dsbit_admin.v_document_version_trace AS
 SELECT d.document_id,
    d.title AS document_name,
    d.source_type AS document_type,
    d.data_origin,
    (d.data_origin = 'SYNTHETIC_TEST_DATA'::text) AS is_synthetic_test_data,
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
   FROM (((dsbit_admin.documents d
     JOIN dsbit_admin.document_versions v ON ((v.document_id = d.document_id)))
     LEFT JOIN dsbit_admin.parser_runs r ON ((r.parser_run_id = v.current_parser_run_id)))
     LEFT JOIN dsbit_admin.evidence_manifests e ON ((e.parser_run_id = r.parser_run_id)));


--
-- Name: VIEW v_document_version_trace; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON VIEW dsbit_admin.v_document_version_trace IS 'Target T4/T5 fields: document_id, document_name, document_type, source_file, source_sha256, version_id, version_label, parser_run_id, parse_status, created_at, data_origin';


--
-- Name: v_parser_run_evidence; Type: VIEW; Schema: dsbit_admin; Owner: -
--

CREATE VIEW dsbit_admin.v_parser_run_evidence AS
 SELECT r.parser_run_id,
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
   FROM ((dsbit_admin.parser_runs r
     JOIN dsbit_admin.document_versions v ON ((v.version_id = r.version_id)))
     LEFT JOIN dsbit_admin.evidence_manifests e ON ((e.parser_run_id = r.parser_run_id)));


--
-- Name: VIEW v_parser_run_evidence; Type: COMMENT; Schema: dsbit_admin; Owner: -
--

COMMENT ON VIEW dsbit_admin.v_parser_run_evidence IS 'Parser Run to Evidence manifest reference view (metadata only)';


--
-- Data for Name: artifact_reviews; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.artifact_reviews (review_id, document_id, version_id, parser_run_id, target_type, target_id, target_snapshot, decision, review_note, reviewed_by, reviewed_by_name, reviewed_at, revision, supersedes_review_id, created_at) FROM stdin;
\.


--
-- Data for Name: audit_events; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.audit_events (audit_id, event_code, occurred_at, actor_id, actor_name, object_type, object_id, outcome, reason, request_id, before_values, after_values, source_ip, scope) FROM stdin;
AUD-S1B1-SYN-0001	PRODUCT_CHANGE	2026-12-31 08:18:32.134477+08	S1-B1-SYNTHETIC-FIXTURE	S1-B1 synthetic fixture	product	PRD-S1B1-SYN-001	SUCCESS	synthetic baseline row	WO03-S1-B1-FIXTURE	{}	{"synthetic": true}	\N	default
AUD-S1B1-SYN-ARCH-ID-1	AUD-ADM-004	2026-12-31 08:19:25.130968+08	S1-B1-SYNTHETIC-FIXTURE	S1-B1 synthetic fixture	document	DOC-S1B1-SYN-ARCH-ID	SUCCESS	synthetic archive event	WO03-S1-B1-FIXTURE	{"version_id": "VER-S1B1-SYN-ARCH-ID", "version_state": "WITHDRAWN", "document_version": "v1"}	{"version_id": "VER-S1B1-SYN-ARCH-ID", "version_state": "ARCHIVED", "document_version": "v1"}	\N	default
AUD-S1B1-SYN-ARCH-LEG-1	AUD-ADM-004	2026-12-31 08:19:25.130968+08	S1-B1-SYNTHETIC-FIXTURE	S1-B1 synthetic fixture	document	DOC-S1B1-SYN-ARCH-LEGACY	SUCCESS	synthetic legacy archive event without version_id	WO03-S1-B1-FIXTURE	{"version_state": "INVALIDATED", "document_version": "v1"}	{"version_state": "ARCHIVED", "document_version": "v1"}	\N	default
AUD-S1-B38FDA56A241A2C4	AUD-ADM-004	2026-12-31 08:19:32.559167+08	s1-migration-0005	WO-03 S1 0005 migration	document	DOC-S1B1-SYN-ARCH-ID	SUCCESS	S1_ARCHIVED_RESTORE	WO03-S1-0005	{"version_id": "VER-S1B1-SYN-ARCH-ID", "version_state": "ARCHIVED", "document_version": "v1"}	{"version_id": "VER-S1B1-SYN-ARCH-ID", "is_archived": true, "version_state": "WITHDRAWN", "document_version": "v1"}	\N	default
AUD-S1-81BFB2CC2EA548FE	AUD-ADM-004	2026-12-31 08:19:32.559167+08	s1-migration-0005	WO-03 S1 0005 migration	document	DOC-S1B1-SYN-ARCH-LEGACY	SUCCESS	S1_ARCHIVED_RESTORE	WO03-S1-0005	{"version_id": "VER-S1B1-SYN-ARCH-LEGACY", "version_state": "ARCHIVED", "document_version": "v1"}	{"version_id": "VER-S1B1-SYN-ARCH-LEGACY", "is_archived": true, "version_state": "INVALIDATED", "document_version": "v1"}	\N	default
AUD-S1B1-PBK-675293530D734AC1	PRODUCT_CHANGE	2026-12-31 08:19:55.153041+08	s1-b1-backfill	WO-03 S1-B1 PBK backfill	product	PRD-S1B1-SYN-001	SUCCESS	S1_PBK_BACKFILL	WO03-S1-B1	{"product_business_key": null}	{"product_business_key": "prd_70CR45WRW9809AKBNXXH94VNJW"}	\N	default
AUD-S1B1-PBK-3322A17A943A4F47	PRODUCT_CHANGE	2026-12-31 08:19:55.153041+08	s1-b1-backfill	WO-03 S1-B1 PBK backfill	product	PRD-S1B1-SYN-002	SUCCESS	S1_PBK_BACKFILL	WO03-S1-B1	{"product_business_key": null}	{"product_business_key": "prd_54KHP3MFPDEEC3QX68GZDWC8ZK"}	\N	default
AUD-S1B1-PBK-CBC1A72DD3C749E5	PRODUCT_CHANGE	2026-12-31 08:19:55.153041+08	s1-b1-backfill	WO-03 S1-B1 PBK backfill	product	PRD-S1B1-SYN-003	SUCCESS	S1_PBK_BACKFILL	WO03-S1-B1	{"product_business_key": null}	{"product_business_key": "prd_6MSW9G2H9TB124ZG65YRWJN3MB"}	\N	default
\.


--
-- Data for Name: document_artifacts; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.document_artifacts (artifact_id, file_id, artifact_type, artifact_status, document_id, version_id, parser_run_id, source_artifact_id, original_filename, source_relpath, source_origin_path, storage_relpath, file_sha256, file_size_bytes, media_type, schema_version, record_count, created_by, created_at) FROM stdin;
\.


--
-- Data for Name: document_versions; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.document_versions (version_id, document_id, document_version, file_sha256, version_state, note, source_file, source_file_size_bytes, parse_status, qc_status, evidence_count, current_parser_run_id, registered_at, changed_at, changed_by, is_archived) FROM stdin;
VER-S1B1-SYN-001-A	DOC-S1B1-SYN-001	v1	aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa	VALID	synthetic fixture	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	\N	f
VER-S1B1-SYN-001-B	DOC-S1B1-SYN-001	v2	bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb	WITHDRAWN	synthetic fixture	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	\N	f
VER-S1B1-SYN-002-A	DOC-S1B1-SYN-002	v1	cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc	WITHDRAWN	synthetic fixture	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	\N	f
VER-S1B1-SYN-002-B	DOC-S1B1-SYN-002	v2	dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd	VALID	synthetic fixture	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	\N	f
VER-S1B1-SYN-003-A	DOC-S1B1-SYN-003	v1	eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee	VALID	synthetic fixture	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	\N	f
VER-S1B1-SYN-ARCH-ID	DOC-S1B1-SYN-ARCH-ID	v1	6666666666666666666666666666666666666666666666666666666666666666	WITHDRAWN	synthetic ARCHIVED fixture restored by exact version_id	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:19:25.130968+08	2026-12-31 08:19:32.559167+08	s1-migration-0005	t
VER-S1B1-SYN-ARCH-LEGACY	DOC-S1B1-SYN-ARCH-LEGACY	v1	7777777777777777777777777777777777777777777777777777777777777777	INVALIDATED	synthetic ARCHIVED fixture restored by legacy unique proof	\N	\N	NOT_RUN	\N	\N	\N	2026-12-31 08:19:25.130968+08	2026-12-31 08:19:32.559167+08	s1-migration-0005	t
\.


--
-- Data for Name: documents; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.documents (document_id, title, source_type, data_origin, synthetic_notice, current_version_id, created_by, created_at, updated_at) FROM stdin;
DOC-S1B1-SYN-001	S1-B1 合成文档 001	DATASHEET_SYNTHETIC	SYNTHETIC_TEST_DATA	S1-B1 synthetic fixture	VER-S1B1-SYN-001-A	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08
DOC-S1B1-SYN-002	S1-B1 合成文档 002	DATASHEET_SYNTHETIC	SYNTHETIC_TEST_DATA	S1-B1 synthetic fixture	VER-S1B1-SYN-002-B	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08
DOC-S1B1-SYN-003	S1-B1 合成文档 003	DATASHEET_SYNTHETIC	SYNTHETIC_TEST_DATA	S1-B1 synthetic fixture	VER-S1B1-SYN-003-A	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08
DOC-S1B1-SYN-ARCH-ID	S1-B1 合成归档恢复-ID	DATASHEET_SYNTHETIC	SYNTHETIC_TEST_DATA	S1-B1 synthetic archived fixture	\N	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:19:25.130968+08	2026-12-31 08:19:25.130968+08
DOC-S1B1-SYN-ARCH-LEGACY	S1-B1 合成归档恢复-LEGACY	DATASHEET_SYNTHETIC	SYNTHETIC_TEST_DATA	S1-B1 synthetic archived fixture	\N	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:19:25.130968+08	2026-12-31 08:19:25.130968+08
\.


--
-- Data for Name: evidence_manifests; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.evidence_manifests (evidence_manifest_id, parser_run_id, manifest_relpath, manifest_sha256, evidence_status, evidence_count, candidate_count, missing_evidence_count, created_at) FROM stdin;
\.


--
-- Data for Name: idempotency_keys; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.idempotency_keys (scope_key, response_payload, created_at) FROM stdin;
\.


--
-- Data for Name: integration_tasks; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.integration_tasks (task_id, task_type, product_id, status, attempt_count, last_error, correlation_id, resolution_note, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: parser_runs; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.parser_runs (parser_run_id, version_id, input_source_sha256, run_status, failed_stage, qc_status, parser_callable, parser_version, parser_implementation_commit, parser_fingerprint, parser_fingerprint_lf_normalized, requested_mpn, page_count, table_count, candidate_count, evidence_count, quarantined_parameter_count, formal_parameter_count, run_dir, run_manifest_relpath, run_manifest_sha256, parse_result_relpath, qc_report_relpath, warnings, error_code, error_message, started_at, finished_at, created_at, run_metadata) FROM stdin;
\.


--
-- Data for Name: product_documents; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.product_documents (link_id, product_id, document_id, relation_role, linked_by, reason, linked_at, unlinked_at, unlinked_by, unlink_reason) FROM stdin;
LNK-S1B1-SYN-001	PRD-S1B1-SYN-001	DOC-S1B1-SYN-001	PRIMARY	S1-B1-SYNTHETIC-FIXTURE	synthetic primary link	2026-12-31 08:18:32.134477+08	\N	\N	\N
LNK-S1B1-SYN-002	PRD-S1B1-SYN-001	DOC-S1B1-SYN-002	SUPPORTING	S1-B1-SYNTHETIC-FIXTURE	\N	2026-12-31 08:18:32.134477+08	\N	\N	\N
LNK-S1B1-SYN-003	PRD-S1B1-SYN-002	DOC-S1B1-SYN-001	SUPPORTING	S1-B1-SYNTHETIC-FIXTURE	\N	2026-12-31 08:18:32.134477+08	\N	\N	\N
\.


--
-- Data for Name: product_identities; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.product_identities (identity_id, product_id, mpn_raw, brand_raw, mpn_norm, brand_norm, normalizer_version, identity_state, active, product_business_key, confirmed_by, confirmed_at, change_reason, conflict_note, source_document_id, created_at, updated_at) FROM stdin;
IDN-S1B1-SYN-001	PRD-S1B1-SYN-001	SYN-MPN-001	SYN-BRAND	\N	\N	\N	CONFIRMED	t	prd_00000000000000000000000001	\N	\N	synthetic legacy identity PBK must not be copied	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08
IDN-S1B1-SYN-002	PRD-S1B1-SYN-002	SYN-MPN-002	SYN-BRAND	\N	\N	\N	RAW	t	prd_00000000000000000000000002	\N	\N	synthetic legacy identity PBK must not be copied	\N	\N	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08
\.


--
-- Data for Name: products; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.products (product_id, lifecycle_stage, product_label, description, current_identity_id, row_version, withdrawal_kind, allow_withdrawn_restore, last_publication_sync, scope, created_by, created_at, updated_at, product_business_key, data_version) FROM stdin;
PRD-S1B1-SYN-001	L6	S1-B1 合成产品 001	synthetic fixture only	IDN-S1B1-SYN-001	1	\N	f	NONE	default	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	prd_70CR45WRW9809AKBNXXH94VNJW	1
PRD-S1B1-SYN-002	L1	S1-B1 合成产品 002	synthetic fixture only	IDN-S1B1-SYN-002	1	\N	f	NONE	default	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	prd_54KHP3MFPDEEC3QX68GZDWC8ZK	1
PRD-S1B1-SYN-003	L9	S1-B1 合成产品 003	synthetic fixture only	\N	1	\N	f	NONE	default	S1-B1-SYNTHETIC-FIXTURE	2026-12-31 08:18:32.134477+08	2026-12-31 08:18:32.134477+08	prd_6MSW9G2H9TB124ZG65YRWJN3MB	1
\.


--
-- Data for Name: publications; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.publications (publication_id, product_id, action, before_state, after_state, api_visibility_expectation, integration_task_id, reason, actor_id, occurred_at) FROM stdin;
\.


--
-- Data for Name: reviews; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.reviews (review_id, product_id, review_result, reviewer_id, reason, reviewed_at) FROM stdin;
\.


--
-- Data for Name: schema_migrations; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.schema_migrations (version, description, applied_at, applied_by) FROM stdin;
\.


--
-- Data for Name: state_transitions; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.state_transitions (transition_id, product_id, from_stage, to_stage, action, actor_id, reason, occurred_at, correlation_id) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: dsbit_admin; Owner: -
--

COPY dsbit_admin.users (user_id, username, display_name, roles, active, failed_login_count, locked_until, created_at) FROM stdin;
\.


--
-- Name: artifact_reviews artifact_reviews_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.artifact_reviews
    ADD CONSTRAINT artifact_reviews_pkey PRIMARY KEY (review_id);


--
-- Name: artifact_reviews artifact_reviews_run_target_revision_unique; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.artifact_reviews
    ADD CONSTRAINT artifact_reviews_run_target_revision_unique UNIQUE (parser_run_id, target_type, target_id, revision);


--
-- Name: audit_events audit_events_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.audit_events
    ADD CONSTRAINT audit_events_pkey PRIMARY KEY (audit_id);


--
-- Name: document_artifacts document_artifacts_id_version_unique; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_artifacts
    ADD CONSTRAINT document_artifacts_id_version_unique UNIQUE (artifact_id, version_id);


--
-- Name: document_artifacts document_artifacts_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_artifacts
    ADD CONSTRAINT document_artifacts_pkey PRIMARY KEY (artifact_id);


--
-- Name: document_versions document_versions_doc_version_id_unique; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_versions
    ADD CONSTRAINT document_versions_doc_version_id_unique UNIQUE (document_id, version_id);


--
-- Name: document_versions document_versions_doc_version_unique; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_versions
    ADD CONSTRAINT document_versions_doc_version_unique UNIQUE (document_id, document_version);


--
-- Name: document_versions document_versions_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_versions
    ADD CONSTRAINT document_versions_pkey PRIMARY KEY (version_id);


--
-- Name: document_versions document_versions_version_sha_unique; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_versions
    ADD CONSTRAINT document_versions_version_sha_unique UNIQUE (version_id, file_sha256);


--
-- Name: documents documents_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.documents
    ADD CONSTRAINT documents_pkey PRIMARY KEY (document_id);


--
-- Name: evidence_manifests evidence_manifests_parser_run_id_key; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.evidence_manifests
    ADD CONSTRAINT evidence_manifests_parser_run_id_key UNIQUE (parser_run_id);


--
-- Name: evidence_manifests evidence_manifests_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.evidence_manifests
    ADD CONSTRAINT evidence_manifests_pkey PRIMARY KEY (evidence_manifest_id);


--
-- Name: idempotency_keys idempotency_keys_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.idempotency_keys
    ADD CONSTRAINT idempotency_keys_pkey PRIMARY KEY (scope_key);


--
-- Name: integration_tasks integration_tasks_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.integration_tasks
    ADD CONSTRAINT integration_tasks_pkey PRIMARY KEY (task_id);


--
-- Name: parser_runs parser_runs_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.parser_runs
    ADD CONSTRAINT parser_runs_pkey PRIMARY KEY (parser_run_id);


--
-- Name: parser_runs parser_runs_version_run_unique; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.parser_runs
    ADD CONSTRAINT parser_runs_version_run_unique UNIQUE (version_id, parser_run_id);


--
-- Name: product_documents product_documents_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.product_documents
    ADD CONSTRAINT product_documents_pkey PRIMARY KEY (link_id);


--
-- Name: product_identities product_identities_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.product_identities
    ADD CONSTRAINT product_identities_pkey PRIMARY KEY (identity_id);


--
-- Name: products products_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.products
    ADD CONSTRAINT products_pkey PRIMARY KEY (product_id);


--
-- Name: publications publications_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.publications
    ADD CONSTRAINT publications_pkey PRIMARY KEY (publication_id);


--
-- Name: reviews reviews_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.reviews
    ADD CONSTRAINT reviews_pkey PRIMARY KEY (review_id);


--
-- Name: schema_migrations schema_migrations_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.schema_migrations
    ADD CONSTRAINT schema_migrations_pkey PRIMARY KEY (version);


--
-- Name: state_transitions state_transitions_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.state_transitions
    ADD CONSTRAINT state_transitions_pkey PRIMARY KEY (transition_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (user_id);


--
-- Name: users users_username_key; Type: CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.users
    ADD CONSTRAINT users_username_key UNIQUE (username);


--
-- Name: artifact_reviews_run_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX artifact_reviews_run_idx ON dsbit_admin.artifact_reviews USING btree (parser_run_id, reviewed_at DESC);


--
-- Name: artifact_reviews_target_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX artifact_reviews_target_idx ON dsbit_admin.artifact_reviews USING btree (parser_run_id, target_type, target_id, revision DESC);


--
-- Name: artifact_reviews_version_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX artifact_reviews_version_idx ON dsbit_admin.artifact_reviews USING btree (version_id, reviewed_at DESC);


--
-- Name: audit_events_object_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX audit_events_object_idx ON dsbit_admin.audit_events USING btree (object_type, object_id, occurred_at DESC);


--
-- Name: audit_events_occurred_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX audit_events_occurred_idx ON dsbit_admin.audit_events USING btree (occurred_at DESC);


--
-- Name: document_artifacts_document_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX document_artifacts_document_idx ON dsbit_admin.document_artifacts USING btree (document_id);


--
-- Name: document_artifacts_file_id_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX document_artifacts_file_id_uidx ON dsbit_admin.document_artifacts USING btree (file_id) WHERE (file_id IS NOT NULL);


--
-- Name: document_artifacts_one_not_produced_derived_new_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX document_artifacts_one_not_produced_derived_new_uidx ON dsbit_admin.document_artifacts USING btree (version_id, parser_run_id) WHERE ((artifact_type = 'DERIVED_PDF'::text) AND (artifact_status = 'NOT_PRODUCED'::text));


--
-- Name: document_artifacts_one_not_produced_derived_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX document_artifacts_one_not_produced_derived_uidx ON dsbit_admin.document_artifacts USING btree (version_id, parser_run_id) WHERE ((artifact_type = 'DERIVED_PDF'::text) AND (artifact_status = 'NOT_PRODUCED_BY_STAGE_B1'::text));


--
-- Name: document_artifacts_one_source_per_version_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX document_artifacts_one_source_per_version_uidx ON dsbit_admin.document_artifacts USING btree (version_id) WHERE (artifact_type = 'SOURCE_PDF'::text);


--
-- Name: document_artifacts_parser_run_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX document_artifacts_parser_run_idx ON dsbit_admin.document_artifacts USING btree (parser_run_id);


--
-- Name: document_artifacts_registered_run_origin_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX document_artifacts_registered_run_origin_uidx ON dsbit_admin.document_artifacts USING btree (version_id, parser_run_id, artifact_type, source_relpath) WHERE ((artifact_status = 'REGISTERED'::text) AND (parser_run_id IS NOT NULL) AND (source_relpath IS NOT NULL));


--
-- Name: document_artifacts_storage_relpath_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX document_artifacts_storage_relpath_uidx ON dsbit_admin.document_artifacts USING btree (storage_relpath) WHERE (storage_relpath IS NOT NULL);


--
-- Name: document_artifacts_version_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX document_artifacts_version_idx ON dsbit_admin.document_artifacts USING btree (version_id, artifact_type);


--
-- Name: document_versions_document_id_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX document_versions_document_id_idx ON dsbit_admin.document_versions USING btree (document_id);


--
-- Name: document_versions_file_sha256_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX document_versions_file_sha256_idx ON dsbit_admin.document_versions USING btree (file_sha256);


--
-- Name: document_versions_parse_status_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX document_versions_parse_status_idx ON dsbit_admin.document_versions USING btree (parse_status);


--
-- Name: documents_source_type_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX documents_source_type_idx ON dsbit_admin.documents USING btree (source_type);


--
-- Name: documents_updated_at_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX documents_updated_at_idx ON dsbit_admin.documents USING btree (updated_at DESC);


--
-- Name: evidence_manifests_parser_run_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX evidence_manifests_parser_run_idx ON dsbit_admin.evidence_manifests USING btree (parser_run_id);


--
-- Name: integration_tasks_product_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX integration_tasks_product_idx ON dsbit_admin.integration_tasks USING btree (product_id, updated_at DESC);


--
-- Name: parser_runs_one_active_per_version_uidx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX parser_runs_one_active_per_version_uidx ON dsbit_admin.parser_runs USING btree (version_id) WHERE (run_status = ANY (ARRAY['QUEUED'::text, 'RUNNING'::text]));


--
-- Name: parser_runs_status_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX parser_runs_status_idx ON dsbit_admin.parser_runs USING btree (run_status);


--
-- Name: parser_runs_version_finished_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX parser_runs_version_finished_idx ON dsbit_admin.parser_runs USING btree (version_id, finished_at DESC);


--
-- Name: product_documents_active_order_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX product_documents_active_order_idx ON dsbit_admin.product_documents USING btree (product_id, relation_role, linked_at DESC, document_id) WHERE (unlinked_at IS NULL);


--
-- Name: product_documents_active_primary_uq; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX product_documents_active_primary_uq ON dsbit_admin.product_documents USING btree (product_id) WHERE ((relation_role = 'PRIMARY'::text) AND (unlinked_at IS NULL));


--
-- Name: product_documents_active_triple_uq; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX product_documents_active_triple_uq ON dsbit_admin.product_documents USING btree (product_id, document_id, relation_role) WHERE (unlinked_at IS NULL);


--
-- Name: product_documents_document_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX product_documents_document_idx ON dsbit_admin.product_documents USING btree (document_id);


--
-- Name: product_documents_product_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX product_documents_product_idx ON dsbit_admin.product_documents USING btree (product_id);


--
-- Name: product_identities_business_key_uq; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX product_identities_business_key_uq ON dsbit_admin.product_identities USING btree (product_business_key) WHERE (product_business_key IS NOT NULL);


--
-- Name: product_identities_confirmed_brand_mpn_uq; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX product_identities_confirmed_brand_mpn_uq ON dsbit_admin.product_identities USING btree (COALESCE(brand_norm, ''::text), mpn_norm) WHERE ((identity_state = 'CONFIRMED'::text) AND (active = true));


--
-- Name: product_identities_product_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX product_identities_product_idx ON dsbit_admin.product_identities USING btree (product_id);


--
-- Name: products_product_business_key_uq; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE UNIQUE INDEX products_product_business_key_uq ON dsbit_admin.products USING btree (product_business_key) WHERE (product_business_key IS NOT NULL);


--
-- Name: publications_product_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX publications_product_idx ON dsbit_admin.publications USING btree (product_id, occurred_at DESC);


--
-- Name: reviews_product_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX reviews_product_idx ON dsbit_admin.reviews USING btree (product_id, reviewed_at DESC);


--
-- Name: state_transitions_product_idx; Type: INDEX; Schema: dsbit_admin; Owner: -
--

CREATE INDEX state_transitions_product_idx ON dsbit_admin.state_transitions USING btree (product_id, occurred_at DESC);


--
-- Name: product_documents product_documents_unlink_immutable_trg; Type: TRIGGER; Schema: dsbit_admin; Owner: -
--

CREATE TRIGGER product_documents_unlink_immutable_trg BEFORE UPDATE ON dsbit_admin.product_documents FOR EACH ROW EXECUTE FUNCTION dsbit_admin.product_documents_unlink_immutable_fn();


--
-- Name: products products_pbk_immutable_trg; Type: TRIGGER; Schema: dsbit_admin; Owner: -
--

CREATE TRIGGER products_pbk_immutable_trg BEFORE UPDATE ON dsbit_admin.products FOR EACH ROW EXECUTE FUNCTION dsbit_admin.products_pbk_immutable_fn();


--
-- Name: products products_pbk_required_on_insert_trg; Type: TRIGGER; Schema: dsbit_admin; Owner: -
--

CREATE TRIGGER products_pbk_required_on_insert_trg BEFORE INSERT ON dsbit_admin.products FOR EACH ROW EXECUTE FUNCTION dsbit_admin.products_pbk_required_on_insert_fn();


--
-- Name: artifact_reviews artifact_reviews_doc_version_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.artifact_reviews
    ADD CONSTRAINT artifact_reviews_doc_version_fk FOREIGN KEY (document_id, version_id) REFERENCES dsbit_admin.document_versions(document_id, version_id) ON DELETE RESTRICT;


--
-- Name: artifact_reviews artifact_reviews_supersedes_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.artifact_reviews
    ADD CONSTRAINT artifact_reviews_supersedes_fk FOREIGN KEY (supersedes_review_id) REFERENCES dsbit_admin.artifact_reviews(review_id) ON DELETE RESTRICT;


--
-- Name: artifact_reviews artifact_reviews_version_run_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.artifact_reviews
    ADD CONSTRAINT artifact_reviews_version_run_fk FOREIGN KEY (version_id, parser_run_id) REFERENCES dsbit_admin.parser_runs(version_id, parser_run_id) ON DELETE RESTRICT;


--
-- Name: document_artifacts document_artifacts_doc_version_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_artifacts
    ADD CONSTRAINT document_artifacts_doc_version_fk FOREIGN KEY (document_id, version_id) REFERENCES dsbit_admin.document_versions(document_id, version_id) ON DELETE RESTRICT;


--
-- Name: document_artifacts document_artifacts_source_artifact_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_artifacts
    ADD CONSTRAINT document_artifacts_source_artifact_fk FOREIGN KEY (source_artifact_id, version_id) REFERENCES dsbit_admin.document_artifacts(artifact_id, version_id) ON DELETE RESTRICT;


--
-- Name: document_artifacts document_artifacts_version_run_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_artifacts
    ADD CONSTRAINT document_artifacts_version_run_fk FOREIGN KEY (version_id, parser_run_id) REFERENCES dsbit_admin.parser_runs(version_id, parser_run_id) ON DELETE RESTRICT;


--
-- Name: document_versions document_versions_current_parser_run_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_versions
    ADD CONSTRAINT document_versions_current_parser_run_fk FOREIGN KEY (version_id, current_parser_run_id) REFERENCES dsbit_admin.parser_runs(version_id, parser_run_id) ON DELETE RESTRICT DEFERRABLE INITIALLY DEFERRED;


--
-- Name: document_versions document_versions_document_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.document_versions
    ADD CONSTRAINT document_versions_document_id_fkey FOREIGN KEY (document_id) REFERENCES dsbit_admin.documents(document_id) ON DELETE RESTRICT;


--
-- Name: documents documents_current_version_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.documents
    ADD CONSTRAINT documents_current_version_fk FOREIGN KEY (document_id, current_version_id) REFERENCES dsbit_admin.document_versions(document_id, version_id) ON DELETE RESTRICT DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evidence_manifests evidence_manifests_parser_run_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.evidence_manifests
    ADD CONSTRAINT evidence_manifests_parser_run_id_fkey FOREIGN KEY (parser_run_id) REFERENCES dsbit_admin.parser_runs(parser_run_id) ON DELETE RESTRICT;


--
-- Name: integration_tasks integration_tasks_product_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.integration_tasks
    ADD CONSTRAINT integration_tasks_product_id_fkey FOREIGN KEY (product_id) REFERENCES dsbit_admin.products(product_id) ON DELETE RESTRICT;


--
-- Name: parser_runs parser_runs_version_source_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.parser_runs
    ADD CONSTRAINT parser_runs_version_source_fk FOREIGN KEY (version_id, input_source_sha256) REFERENCES dsbit_admin.document_versions(version_id, file_sha256) ON DELETE RESTRICT;


--
-- Name: product_documents product_documents_document_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.product_documents
    ADD CONSTRAINT product_documents_document_id_fkey FOREIGN KEY (document_id) REFERENCES dsbit_admin.documents(document_id) ON DELETE RESTRICT;


--
-- Name: product_documents product_documents_product_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.product_documents
    ADD CONSTRAINT product_documents_product_id_fkey FOREIGN KEY (product_id) REFERENCES dsbit_admin.products(product_id) ON DELETE RESTRICT;


--
-- Name: product_identities product_identities_product_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.product_identities
    ADD CONSTRAINT product_identities_product_id_fkey FOREIGN KEY (product_id) REFERENCES dsbit_admin.products(product_id) ON DELETE RESTRICT;


--
-- Name: product_identities product_identities_source_document_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.product_identities
    ADD CONSTRAINT product_identities_source_document_id_fkey FOREIGN KEY (source_document_id) REFERENCES dsbit_admin.documents(document_id) ON DELETE RESTRICT;


--
-- Name: products products_current_identity_fk; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.products
    ADD CONSTRAINT products_current_identity_fk FOREIGN KEY (current_identity_id) REFERENCES dsbit_admin.product_identities(identity_id) ON DELETE RESTRICT DEFERRABLE INITIALLY DEFERRED;


--
-- Name: publications publications_product_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.publications
    ADD CONSTRAINT publications_product_id_fkey FOREIGN KEY (product_id) REFERENCES dsbit_admin.products(product_id) ON DELETE RESTRICT;


--
-- Name: reviews reviews_product_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.reviews
    ADD CONSTRAINT reviews_product_id_fkey FOREIGN KEY (product_id) REFERENCES dsbit_admin.products(product_id) ON DELETE RESTRICT;


--
-- Name: state_transitions state_transitions_product_id_fkey; Type: FK CONSTRAINT; Schema: dsbit_admin; Owner: -
--

ALTER TABLE ONLY dsbit_admin.state_transitions
    ADD CONSTRAINT state_transitions_product_id_fkey FOREIGN KEY (product_id) REFERENCES dsbit_admin.products(product_id) ON DELETE RESTRICT;


--
-- PostgreSQL database dump complete
--

\unrestrict THgjmLL8hc0hgM1gxZ70uNk9Ynu4hok6mRPioOUpxzJJRJGOZGusjBfqlr5BkdX

