"""WP-04 product.read business mapping, ambiguity and read-only tests."""

from __future__ import annotations

import pytest

from icpdf.api.postgres_repository import PostgresProductReadRepository
from icpdf.api.repository import (
    ProductNotFoundError,
    ProductReadAmbiguityError,
)
from tests.wp02_pg_fixtures import reset_and_migrate, resolve_test_db_url
from tests.wp04_product_read_fixtures import (
    WP04_DOC_AMBIGUOUS,
    WP04_DOC_CONFIRMED_A,
    WP04_DOC_CONFIRMED_B,
    WP04_DOC_CONFIRMED_NULL_VERSION,
    WP04_DOC_MISSING,
    WP04_DOC_PENDING_BOTH,
    WP04_DOC_PENDING_BRAND,
    WP04_DOC_PENDING_MPN_LOW_CONF,
    WP04_PBK1_CONFIRMED,
    WP04_PBK1_NULL_VERSION,
    WP04_UID_CONFIRMED,
    WP04_UID_NULL_VERSION,
    reset_and_seed_wp04,
)
from tools.wp04_business_integration import _readonly_write_probe, _snapshot_database

INTERNAL_FIELDS = {
    "pending_reasons",
    "evidence_ref",
    "source_run_id",
    "requested_mpn_raw",
    "brand_candidate_ref",
    "variant_key_candidate",
    "pending_id",
    "normalized_mpn",
    "brand_raw",
    "lifecycle_status",
}


@pytest.fixture()
def db_url() -> str:
    url = resolve_test_db_url()
    reset_and_migrate(url)
    reset_and_seed_wp04(url)
    return url


def _get(repo: PostgresProductReadRepository, document_id: str) -> dict:
    return repo.get_by_document_id(document_id).model_dump(mode="json")


def test_wp04_confirmed_products_map_exactly_and_keep_document_version_null(
    db_url: str,
) -> None:
    repo = PostgresProductReadRepository(db_url)
    expected_a = {
        "uid": WP04_UID_CONFIRMED,
        "pbk1": WP04_PBK1_CONFIRMED,
        "brand": "texas instruments",
        "mpn": "lm358dr",
        "identity_status": {
            "brand_status": "CONFIRMED",
            "mpn_status": "CONFIRMED",
        },
        "document_id": WP04_DOC_CONFIRMED_A,
        "document_version": "rev-wp04-a",
        "normalizer_version": "wp04-normalizer-v1",
    }
    expected_b = {
        **expected_a,
        "document_id": WP04_DOC_CONFIRMED_B,
        "document_version": "rev-wp04-b",
        "normalizer_version": "wp04-normalizer-v2",
    }
    expected_null_version = {
        "uid": WP04_UID_NULL_VERSION,
        "pbk1": WP04_PBK1_NULL_VERSION,
        "brand": "analog devices",
        "mpn": "ad8226armz",
        "identity_status": {
            "brand_status": "CONFIRMED",
            "mpn_status": "CONFIRMED",
        },
        "document_id": WP04_DOC_CONFIRMED_NULL_VERSION,
        "document_version": None,
        "normalizer_version": "wp04-normalizer-v1",
    }

    actual_a = _get(repo, WP04_DOC_CONFIRMED_A)
    actual_b = _get(repo, WP04_DOC_CONFIRMED_B)
    actual_null = _get(repo, WP04_DOC_CONFIRMED_NULL_VERSION)

    assert actual_a == expected_a
    assert actual_b == expected_b
    assert actual_null == expected_null_version
    assert "document_version" in actual_null
    assert actual_null["document_version"] is None
    for actual in (actual_a, actual_b, actual_null):
        assert not (set(actual) & INTERNAL_FIELDS)


def test_wp04_pending_products_never_expose_uid_pbk1_or_internal_fields(
    db_url: str,
) -> None:
    repo = PostgresProductReadRepository(db_url)
    expected = {
        WP04_DOC_PENDING_BRAND: {
            "uid": None,
            "pbk1": None,
            "brand": "acme-synthetic",
            "mpn": "ne555dr",
            "identity_status": {
                "brand_status": "PENDING_BRAND",
                "mpn_status": "CONFIRMED",
            },
            "document_id": WP04_DOC_PENDING_BRAND,
            "document_version": "rev-wp04-pending-brand",
            "normalizer_version": "wp04-normalizer-v1",
        },
        WP04_DOC_PENDING_MPN_LOW_CONF: {
            "uid": None,
            "pbk1": None,
            "brand": "microchip",
            "mpn": "mcp23017-sp",
            "identity_status": {
                "brand_status": "CONFIRMED",
                "mpn_status": "PENDING",
            },
            "document_id": WP04_DOC_PENDING_MPN_LOW_CONF,
            "document_version": None,
            "normalizer_version": "wp04-normalizer-v2",
        },
        WP04_DOC_PENDING_BOTH: {
            "uid": None,
            "pbk1": None,
            "brand": "unknown-brand-synthetic",
            "mpn": "unknown-mpn-synthetic",
            "identity_status": {
                "brand_status": "PENDING_BRAND",
                "mpn_status": "PENDING",
            },
            "document_id": WP04_DOC_PENDING_BOTH,
            "document_version": None,
            "normalizer_version": "wp04-normalizer-v1",
        },
    }
    for doc_id, expected_body in expected.items():
        actual = _get(repo, doc_id)
        assert actual == expected_body
        assert actual["uid"] is None
        assert actual["pbk1"] is None
        assert not (set(actual) & INTERNAL_FIELDS)


def test_wp04_missing_product_raises_not_found_without_product_data(
    db_url: str,
) -> None:
    repo = PostgresProductReadRepository(db_url)
    with pytest.raises(ProductNotFoundError) as excinfo:
        repo.get_by_document_id(WP04_DOC_MISSING)
    message = str(excinfo.value)
    assert WP04_PBK1_CONFIRMED not in message
    assert WP04_UID_CONFIRMED not in message


def test_wp04_cross_table_document_id_conflict_fails_closed_as_ambiguity(
    db_url: str,
) -> None:
    repo = PostgresProductReadRepository(db_url)
    with pytest.raises(ProductReadAmbiguityError) as excinfo:
        repo.get_by_document_id(WP04_DOC_AMBIGUOUS)
    assert WP04_DOC_AMBIGUOUS not in str(excinfo.value)


def test_wp04_reads_do_not_modify_data_and_read_only_transaction_blocks_write(
    db_url: str,
) -> None:
    before = _snapshot_database(db_url)
    repo = PostgresProductReadRepository(db_url)
    for doc_id in (
        WP04_DOC_CONFIRMED_A,
        WP04_DOC_CONFIRMED_B,
        WP04_DOC_CONFIRMED_NULL_VERSION,
        WP04_DOC_PENDING_BRAND,
        WP04_DOC_PENDING_MPN_LOW_CONF,
        WP04_DOC_PENDING_BOTH,
    ):
        _get(repo, doc_id)
    with pytest.raises(ProductNotFoundError):
        _get(repo, WP04_DOC_MISSING)
    with pytest.raises(ProductReadAmbiguityError):
        _get(repo, WP04_DOC_AMBIGUOUS)
    after = _snapshot_database(db_url)

    assert before["combined_sha256"] == after["combined_sha256"]
    for table in (
        "product_identities",
        "product_documents",
        "pending_product_records",
    ):
        assert before[table]["count"] == after[table]["count"]
        assert before[table]["sha256"] == after[table]["sha256"]

    probe = _readonly_write_probe(db_url)
    assert probe["transaction_read_only"] == "on"
    assert probe["write_blocked"] is True
    assert probe["sqlstate"] == "25006"
    assert probe["pending_rows_before"] == probe["pending_rows_after"]