"""Synthetic business-data fixtures for WP-04 product.read mapping tests.

All identifiers and values are explicitly synthetic and exist only in the
isolated local PostgreSQL test database `icpdf_wp02_test`.
"""

from __future__ import annotations

import json

import psycopg

from tests.wp02_pg_fixtures import reset_and_migrate, resolve_test_db_url

WP04_DOC_CONFIRMED_A = "doc-wp04-confirmed-001"
WP04_DOC_CONFIRMED_B = "doc-wp04-confirmed-002"
WP04_DOC_CONFIRMED_NULL_VERSION = "doc-wp04-confirmed-nullver-001"
WP04_DOC_PENDING_BRAND = "doc-wp04-pending-brand-001"
WP04_DOC_PENDING_MPN_LOW_CONF = "doc-wp04-pending-mpn-lowconf-001"
WP04_DOC_PENDING_BOTH = "doc-wp04-pending-both-001"
WP04_DOC_AMBIGUOUS = "doc-wp04-conflict-001"
WP04_DOC_MISSING = "doc-wp04-does-not-exist-synthetic"

WP04_UID_CONFIRMED = "uid-wp04-confirmed-0001"
WP04_PBK1_CONFIRMED = "pbk1_wp04confirmed0000000000000000000000000000000000000000000000"
WP04_UID_NULL_VERSION = "uid-wp04-nullver-0001"
WP04_PBK1_NULL_VERSION = "pbk1_wp04nullver0000000000000000000000000000000000000000000000"
WP04_UID_AMBIGUOUS = "uid-wp04-ambig-confirmed-0001"
WP04_PBK1_AMBIGUOUS = "pbk1_wp04ambigconf000000000000000000000000000000000000000000000"


def seed_wp04_synthetic_data(db_url: str | None = None) -> str:
    """Insert the WP-04 synthetic dataset after reset_and_migrate()."""

    url = db_url or resolve_test_db_url()
    identities = [
        (
            WP04_UID_CONFIRMED,
            WP04_PBK1_CONFIRMED,
            "texas instruments",
            "lm358dr",
            "soic-8",
            "wp04-normalizer-v1",
        ),
        (
            WP04_UID_NULL_VERSION,
            WP04_PBK1_NULL_VERSION,
            "analog devices",
            "ad8226armz",
            "msop-8",
            "wp04-normalizer-v1",
        ),
        (
            WP04_UID_AMBIGUOUS,
            WP04_PBK1_AMBIGUOUS,
            "stmicroelectronics",
            "lm317t",
            "to-220",
            "wp04-normalizer-v1",
        ),
    ]
    documents = [
        (WP04_DOC_CONFIRMED_A, WP04_UID_CONFIRMED, "rev-wp04-a", "wp04-normalizer-v1"),
        (WP04_DOC_CONFIRMED_B, WP04_UID_CONFIRMED, "rev-wp04-b", "wp04-normalizer-v2"),
        (
            WP04_DOC_CONFIRMED_NULL_VERSION,
            WP04_UID_NULL_VERSION,
            None,
            "wp04-normalizer-v1",
        ),
        (
            WP04_DOC_AMBIGUOUS,
            WP04_UID_AMBIGUOUS,
            "rev-wp04-conflict-confirmed",
            "wp04-normalizer-v1",
        ),
    ]
    pending = [
        (
            "pending-wp04-brand-001",
            "run-wp04-synthetic-001",
            WP04_DOC_PENDING_BRAND,
            "acme-synthetic",
            "ne555dr",
            "PENDING_BRAND",
            "CONFIRMED",
            "NE555DR",
            "ne555dr",
            "ACME-SYNTHETIC",
            "candidate-wp04-brand-001",
            "soic-8",
            ["BRAND_PENDING"],
            {"synthetic": True, "page": 1},
            "rev-wp04-pending-brand",
            "wp04-normalizer-v1",
        ),
        (
            "pending-wp04-mpn-lowconf-001",
            "run-wp04-synthetic-002",
            WP04_DOC_PENDING_MPN_LOW_CONF,
            "microchip",
            "mcp23017-sp",
            "CONFIRMED",
            "PENDING",
            "MCP23017-SP-LOW-CONF",
            "mcp23017-sp",
            "MICROCHIP",
            "candidate-wp04-mpn-001",
            "spdip-28",
            ["MPN_LOW_CONFIDENCE", "MANUAL_REVIEW_REQUIRED"],
            {"synthetic": True, "confidence": 0.42, "manual_review": True},
            None,
            "wp04-normalizer-v2",
        ),
        (
            "pending-wp04-both-001",
            "run-wp04-synthetic-003",
            WP04_DOC_PENDING_BOTH,
            "unknown-brand-synthetic",
            "unknown-mpn-synthetic",
            "PENDING_BRAND",
            "PENDING",
            None,
            None,
            None,
            None,
            None,
            ["BRAND_PENDING", "MPN_PENDING"],
            None,
            None,
            "wp04-normalizer-v1",
        ),
        (
            "pending-wp04-conflict-001",
            "run-wp04-synthetic-004",
            WP04_DOC_AMBIGUOUS,
            "conflicting-brand-synthetic",
            "conflicting-mpn-synthetic",
            "PENDING_BRAND",
            "PENDING",
            "CONFLICTING-MPN-RAW",
            "conflicting-mpn-synthetic",
            "CONFLICTING-BRAND-RAW",
            None,
            None,
            ["SYNTHETIC_AMBIGUITY_FIXTURE"],
            {"synthetic": True},
            None,
            "wp04-normalizer-v1",
        ),
    ]

    with psycopg.connect(url) as conn:
        with conn.transaction():
            for uid, pbk1, brand, mpn, variant, _norm in identities:
                conn.execute(
                    """
                    INSERT INTO product_read.product_identities (
                        product_uid, pbk1, brand_norm, mpn_norm, variant_key,
                        brand_status, mpn_status, identity_created_at,
                        identity_updated_at, normalizer_version_at_creation
                    ) VALUES (
                        %s, %s, %s, %s, %s, 'CONFIRMED', 'CONFIRMED',
                        '2026-12-24T00:00:00+00:00',
                        '2026-12-24T00:00:00+00:00', %s
                    )
                    """,
                    (uid, pbk1, brand, mpn, variant, _norm),
                )
            for document_id, uid, version, normalizer in documents:
                conn.execute(
                    """
                    INSERT INTO product_read.product_documents (
                        document_id, product_uid, document_version,
                        normalizer_version
                    ) VALUES (%s, %s, %s, %s)
                    """,
                    (document_id, uid, version, normalizer),
                )
            for row in pending:
                (
                    pending_id,
                    run_id,
                    document_id,
                    brand,
                    mpn,
                    brand_status,
                    mpn_status,
                    requested_raw,
                    normalized_mpn,
                    brand_raw,
                    brand_candidate_ref,
                    variant_key_candidate,
                    reasons,
                    evidence_ref,
                    version,
                    normalizer,
                ) = row
                conn.execute(
                    """
                    INSERT INTO product_read.pending_product_records (
                        pending_id, source_run_id, source_document_id,
                        brand, mpn, brand_status, mpn_status,
                        requested_mpn_raw, normalized_mpn, brand_raw,
                        brand_candidate_ref, variant_key_candidate,
                        pending_reasons, evidence_ref, document_version,
                        normalizer_version
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, %s
                    )
                    """,
                    (
                        pending_id,
                        run_id,
                        document_id,
                        brand,
                        mpn,
                        brand_status,
                        mpn_status,
                        requested_raw,
                        normalized_mpn,
                        brand_raw,
                        brand_candidate_ref,
                        variant_key_candidate,
                        json.dumps(reasons),
                        None if evidence_ref is None else json.dumps(evidence_ref),
                        version,
                        normalizer,
                    ),
                )
    return url


def reset_and_seed_wp04(db_url: str | None = None) -> str:
    url = db_url or resolve_test_db_url()
    reset_and_migrate(url)
    return seed_wp04_synthetic_data(url)