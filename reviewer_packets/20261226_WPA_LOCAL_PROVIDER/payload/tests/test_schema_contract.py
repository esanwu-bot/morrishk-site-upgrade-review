"""Contract tests validating wire payloads against the REAL candidate OpenAPI schema."""

import copy

import pytest

from schema_validator import SchemaValidationError, validate_schema
from wp_a_provider.fixtures import (
    make_detail_envelope,
    make_error_body,
    make_list_envelope,
    make_product_wire,
    synthetic_doc_id,
    synthetic_pbk,
)
from wp_a_provider.mapping import DOC_ID_PATTERN


def _sample_product() -> dict:
    return make_product_wire(
        key=synthetic_pbk(1),
        mpn_raw="TPS5430DDAR",
        brand_raw="Texas Instruments",
        doc_ids=(synthetic_doc_id(1), synthetic_doc_id(2)),
    )


def test_real_openapi_declares_candidate_not_frozen(openapi_spec):
    assert openapi_spec["info"]["version"] == "1.0.0-candidate"
    assert "NOT A FROZEN CONTRACT" in openapi_spec["info"]["summary"]
    blockers = {b["id"]: b["status"] for b in openapi_spec["x-open-blockers"]}
    assert blockers["IQ-09"] == "OPEN"
    assert blockers["MPN-NORM-v1"] == "PROPOSED"
    assert blockers["VISIBLE-STATE-RECONCILIATION"] == "OPEN"


def test_search_and_detail_wire_fixtures_pass_strict_schema(check_schema):
    item = _sample_product()
    page1 = make_list_envelope(
        [item], limit=1, has_more=True, next_cursor="opaque-cursor-xyz", req_seq=1
    )
    page2 = make_list_envelope([item], limit=1, has_more=False, next_cursor=None, req_seq=2)
    check_schema(page1, "ProductListEnvelope")
    check_schema(page2, "ProductListEnvelope")
    check_schema(make_detail_envelope(item), "ProductEnvelope")


def test_error_wire_fixtures_pass_candidate_error_envelope(check_schema):
    check_schema(
        make_error_body(40401, "PRODUCT_NOT_FOUND", "Product not found"), "ErrorEnvelope"
    )
    check_schema(
        make_error_body(40302, "PRODUCT_NOT_RELEASED", "not released"), "ErrorEnvelope"
    )
    check_schema(
        make_error_body(41001, "PRODUCT_RELEASE_REVOKED", "revoked"), "ErrorEnvelope"
    )


def test_validator_is_strict_and_not_relaxed(openapi_spec):
    item = _sample_product()
    base = make_list_envelope([item], limit=20, has_more=False, next_cursor=None)

    # 1. Top-level `items` is invalid (list lives under data.items).
    bad_top_items = copy.deepcopy(base)
    bad_top_items["items"] = bad_top_items["data"]["items"]
    assert validate_schema(bad_top_items, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)

    # 2. EnvelopeBase additionalProperties:false forbids extra top-level key.
    bad_extra = copy.deepcopy(base)
    bad_extra["total"] = 1
    assert validate_schema(bad_extra, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)

    # 3. Missing required EnvelopeBase fields message / request_id / meta.
    for missing in ("message", "request_id", "meta"):
        bad = copy.deepcopy(base)
        del bad[missing]
        assert validate_schema(bad, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)

    # 4. code must be const 0 (and bool is not int).
    bad_code = copy.deepcopy(base)
    bad_code["code"] = 1
    assert validate_schema(bad_code, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)
    bad_bool = copy.deepcopy(base)
    bad_bool["code"] = True
    assert validate_schema(bad_bool, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)

    # 5. Bad business key pattern rejected.
    bad_pbk = copy.deepcopy(base)
    bad_pbk["data"]["items"][0]["product_business_key"] = "uid-12345"
    assert validate_schema(bad_pbk, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)

    # 6. PageMeta.has_more must be boolean.
    bad_has_more = copy.deepcopy(base)
    bad_has_more["meta"]["has_more"] = 1
    assert validate_schema(bad_has_more, openapi_spec["components"]["schemas"]["ProductListEnvelope"], openapi_spec)


def test_candidate_schema_explicitly_rejects_v4_free_text_document_id(openapi_spec):
    schema = openapi_spec["components"]["schemas"]["DocumentRef"]
    assert validate_schema({"document_id": synthetic_doc_id(9)}, schema, openapi_spec) == []
    # v4 free-text IDs fail the real candidate DocumentRef pattern without relaxing.
    for v4_doc in ("doc-001", "123456", "550e8400-e29b-41d4-a716-446655440000"):
        errs = validate_schema({"document_id": v4_doc}, schema, openapi_spec)
        assert errs, f"v4 document_id {v4_doc} unexpectedly passed candidate schema"


def test_multi_document_search_items_can_be_validated_before_merge(check_schema):
    # Upstream may represent two docs of same business key as two Product items or
    # one Product with 2 DocumentRefs; both are schema-valid on the wire.
    same_key = synthetic_pbk(77)
    p_a = make_product_wire(
        key=same_key, mpn_raw="TPS5430DDAR", doc_ids=(synthetic_doc_id(101),)
    )
    p_b = make_product_wire(
        key=same_key, mpn_raw="TPS5430DDAR", doc_ids=(synthetic_doc_id(102),)
    )
    check_schema(make_list_envelope([p_a, p_b]), "ProductListEnvelope")
    p_one = make_product_wire(
        key=same_key,
        mpn_raw="TPS5430DDAR",
        doc_ids=(synthetic_doc_id(101), synthetic_doc_id(102)),
    )
    check_schema(make_detail_envelope(p_one), "ProductEnvelope")
