"""Error mapping (404/40401 vs 503/50301) and cross-version compatibility blockers."""

import copy

import pytest

from wp_a_provider.adapter import CandidateV1ExperimentalProvider
from wp_a_provider.domain import SearchRequest
from wp_a_provider.errors import AdapterCompatibilityError, PublicApiError
from wp_a_provider.fixtures import (
    SyntheticTransport,
    make_error_body,
    make_list_envelope,
    make_product_wire,
    synthetic_doc_id,
    synthetic_pbk,
)
from wp_a_provider.mapping import map_upstream_error
from wp_a_provider.ports import (
    TransportConnectionError,
    TransportResponse,
    TransportTimeoutError,
)
from wp_a_provider.v4_compat import adapt_v4_product_record


PBK = synthetic_pbk(777)


def _provider(transport, brand_source=None) -> CandidateV1ExperimentalProvider:
    return CandidateV1ExperimentalProvider(
        transport,
        brand_key_map={"ti": "Texas Instruments"},
        brand_candidate_source=brand_source,
    )


@pytest.mark.parametrize(
    "resp, expected",
    [
        (TransportResponse(404, make_error_body(40401, "PRODUCT_NOT_FOUND")), (404, 40401)),
        (
            TransportResponse(403, make_error_body(40302, "PRODUCT_NOT_RELEASED"), {"WWW-Authenticate": "Basic realm=x"}),
            (404, 40401),
        ),
        (
            TransportResponse(403, {"code": 40302, "meta": {"error_key": "PRODUCT_NOT_RELEASED"}}),
            (404, 40401),
        ),
        (TransportResponse(410, make_error_body(41001, "PRODUCT_RELEASE_REVOKED")), (404, 40401)),
        # 403(a) scope / forbidden other than 40302 -> NEVER 404.
        (TransportResponse(403, make_error_body(40301, "INSUFFICIENT_SCOPE")), (503, 50301)),
        (TransportResponse(403, None), (503, 50301)),
        (TransportResponse(403, {"code": 40300, "meta": {"error_key": "UNKNOWN"}}), (503, 50301)),
        # 410 without revocation signal -> fail closed.
        (TransportResponse(410, {"code": 41099}), (503, 50301)),
        # 401 / 429 / 5xx / other 4xx -> 503/50301.
        (TransportResponse(401, {"code": 40101}), (503, 50301)),
        (TransportResponse(429, make_error_body(42901, "RATE_LIMITED")), (503, 50301)),
        (TransportResponse(500, None), (503, 50301)),
        (TransportResponse(502, {"foo": "bar"}), (503, 50301)),
        (TransportResponse(503, {"code": 50301}), (503, 50301)),
        # 422 (e.g. missing brand / malformed input sent upstream) -> 503 fail-closed, NOT 404/empty 200.
        (TransportResponse(422, {"code": 42201, "meta": {"error_key": "PRODUCT_IDENTITY_INCOMPLETE"}}), (503, 50301)),
        (TransportResponse(400, None), (503, 50301)),
        # IQ-09 OPEN: malformed error body / dict `data` in error example -> still fail closed safely.
        (TransportResponse(503, "not-json"), (503, 50301)),
        (TransportResponse(403, {"data": {"note": "unreleased"}, "meta": {"error_key": "PRODUCT_NOT_RELEASED"}}), (404, 40401)),
    ],
)
def test_od_wpa_10_error_mapping_matrix(resp, expected):
    err = map_upstream_error(resp)
    assert (err.http_status, err.public_code) == expected


def test_timeout_and_transport_failures_map_to_503_50301_without_leaks():
    for exc in (TransportTimeoutError("timed out"), TransportConnectionError("conn refused")):
        transport = SyntheticTransport(detail_overrides={PBK: exc})
        provider = _provider(transport)
        with pytest.raises(PublicApiError) as info:
            provider.get_product_detail(PBK)
        assert (info.value.http_status, info.value.public_code) == (503, 50301)
    assert (map_upstream_error(timed_out=True).http_status, map_upstream_error(timed_out=True).public_code) == (503, 50301)


def test_public_errors_never_leak_www_authenticate_or_internal_ids():
    secret_headers = {
        "WWW-Authenticate": 'Bearer realm="secret-upstream", error="invalid_token"',
        "X-Correlation-Id": "internal-correlation-98765",
        "X-Internal-Request-Id": "req_internal_SECRET_123",
    }
    secret_body = make_error_body(50001, "INTERNAL_ERROR", "stack trace at /srv/internal/db.py:99 secret correlation")
    transport = SyntheticTransport(
        detail_overrides={PBK: TransportResponse(500, secret_body, secret_headers)}
    )
    provider = _provider(transport)
    with pytest.raises(PublicApiError) as info:
        provider.get_product_detail(PBK)
    err = info.value
    assert (err.http_status, err.public_code) == (503, 50301)
    rendered = f"{err} | {err.public_message} | {err.args!r}"
    assert "WWW-Authenticate" not in rendered and "Basic" not in rendered and "Bearer" not in rendered
    assert "internal-correlation" not in rendered
    assert "INTERNAL" not in rendered and "srv/internal" not in rendered
    assert not hasattr(err, "headers")


def test_detail_error_end_to_end_404_and_403_and_410_via_provider():
    cases = [
        (TransportResponse(404, make_error_body(40401, "PRODUCT_NOT_FOUND")), (404, 40401)),
        (TransportResponse(403, make_error_body(40302, "PRODUCT_NOT_RELEASED")), (404, 40401)),
        (TransportResponse(410, make_error_body(41001, "PRODUCT_RELEASE_REVOKED")), (404, 40401)),
        (TransportResponse(403, make_error_body(40301, "INSUFFICIENT_SCOPE")), (503, 50301)),
        (TransportResponse(500, None), (503, 50301)),
    ]
    for resp, expected in cases:
        transport = SyntheticTransport(detail_overrides={PBK: resp})
        provider = _provider(transport)
        with pytest.raises(PublicApiError) as info:
            provider.get_product_detail(PBK)
        assert (info.value.http_status, info.value.public_code) == expected


def test_business_key_is_opaque_and_never_locally_derived_from_mpn():
    # Same arbitrary upstream-issued pbk associated with two completely different MPN strings:
    # adapter must pass the key through byte-for-byte rather than hashing mpn+brand.
    arbitrary_pbk = "pbk1_" + ("0123456789abcdef" * 4)
    item = make_product_wire(
        key=arbitrary_pbk,
        mpn_raw="SOME-OTHER-MPN-999",
        brand_raw="Texas Instruments",
        doc_ids=(synthetic_doc_id(1),),
    )
    transport = SyntheticTransport([item])
    provider = _provider(transport)
    detail = provider.get_product_detail(arbitrary_pbk)
    assert detail.key == arbitrary_pbk
    # Path contains exact verbatim key, no URL-mangling or re-encoding.
    assert transport.calls[-1]["path"] == f"/products/{arbitrary_pbk}"

    # Malformed keys or internal uid are rejected locally with 404/40401 and ZERO upstream call.
    for bad_key in ("12345678", "uid_abc", "pbk1_short", "", synthetic_doc_id(1)):
        before = len(transport.calls)
        with pytest.raises(PublicApiError) as info:
            provider.get_product_detail(bad_key)
        assert (info.value.http_status, info.value.public_code) == (404, 40401)
        assert len(transport.calls) == before


def test_unknown_brand_slug_is_explicit_adapter_error_and_zero_upstream_call():
    transport = SyntheticTransport()
    provider = _provider(transport)
    with pytest.raises(AdapterCompatibilityError) as info:
        provider.search_products(SearchRequest(query_text="TPS5430", brand_key="unknown-slug"))
    assert info.value.code == "BRAND_MAPPING_UNKNOWN"
    assert transport.calls == []


def test_v4_free_text_document_id_in_upstream_payload_blocks_without_fabrication():
    item = make_product_wire(
        key=PBK, mpn_raw="TPS5430", brand_raw="Texas Instruments", doc_ids=("doc-v4-001",)
    )
    body = make_list_envelope([item])
    transport = SyntheticTransport(search_overrides={0: TransportResponse(200, body)})
    provider = _provider(transport)
    with pytest.raises(AdapterCompatibilityError) as info:
        provider.search_products(SearchRequest(query_text="TPS5430", brand_key="ti"))
    assert info.value.code == "DOCUMENT_ID_FORMAT_UNMAPPED"
    # Adapter never invented or emitted a replacement `doc_` id anywhere.
    assert not hasattr(info.value, "fallback_document_id")


def test_v4_record_adapter_blocks_v4_document_ids_and_null_pbk_explicitly():
    valid_v4_base = {
        "uid": "internal-uid-1",
        "pbk1": PBK,
        "brand": "Texas Instruments",
        "mpn": "TPS5430DDAR",
        "identity_status": "CONFIRMED",
        "document_id": "doc-v4-raw-text-1",
        "document_version": None,
        "normalizer_version": "v4-norm",
    }
    # 1. v4 free-text document_id must block (no conversion invented).
    with pytest.raises(AdapterCompatibilityError) as info1:
        adapt_v4_product_record(valid_v4_base)
    assert info1.value.code == "V4_DOCUMENT_ID_UNMAPPED"

    # UUID / numeric string / UUID-hex also blocked.
    for v4_id in ("550e8400-e29b-41d4-a716-446655440000", "100023", "a" * 64):
        with pytest.raises(AdapterCompatibilityError) as info2:
            adapt_v4_product_record({**valid_v4_base, "document_id": v4_id})
        assert info2.value.code == "V4_DOCUMENT_ID_UNMAPPED"

    # 2. Null pbk1 must block and never derive or use uid.
    with pytest.raises(AdapterCompatibilityError) as info3:
        adapt_v4_product_record({**valid_v4_base, "document_id": synthetic_doc_id(88), "pbk1": None})
    assert info3.value.code == "V4_BUSINESS_KEY_UNAVAILABLE"

    # 3. If a record ALREADY carries candidate-format IDs, pass them through verbatim with no auto-master.
    snap = adapt_v4_product_record({**valid_v4_base, "document_id": synthetic_doc_id(88)})
    assert snap.key == PBK
    assert snap.document_ids == (synthetic_doc_id(88),)
    assert snap.primary_document_id is None


def test_upstream_malformed_200_envelope_fails_closed_50301_not_crash_or_fake_200():
    # Missing meta / missing data.items / code != 0 -> public 503/50301.
    bad_bodies = [
        {"code": 0, "data": [], "meta": {}},
        {"code": 0, "data": {"items": []}},  # no meta
        {"code": 50001, "data": {"items": []}, "meta": {"limit": 20, "has_more": False}},
        {"code": True, "data": {"items": []}, "meta": {"limit": 20, "has_more": False}},
        {"code": 0, "data": {"items": []}, "meta": {"limit": 20, "has_more": "false", "next_cursor": None}},
    ]
    for body in bad_bodies:
        transport = SyntheticTransport(search_overrides={0: TransportResponse(200, body)})
        provider = _provider(transport)
        with pytest.raises(PublicApiError) as info:
            provider.search_products(SearchRequest(query_text="TPS5430", brand_key="ti"))
        assert (info.value.http_status, info.value.public_code) == (503, 50301)


def test_unknown_error_key_does_not_get_treated_as_not_found():
    body = make_error_body(40399, "SOMETHING_NEW_UNFROZEN")
    body["meta"]["error_key"] = "SOMETHING_NEW_UNFROZEN"
    err = map_upstream_error(TransportResponse(403, body))
    assert (err.http_status, err.public_code) == (503, 50301)
