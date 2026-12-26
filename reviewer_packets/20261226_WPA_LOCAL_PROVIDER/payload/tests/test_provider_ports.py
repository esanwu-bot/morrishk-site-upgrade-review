"""Business-layer tests using ONLY domain types and ProductProvider port.

The simulated business layer (`SiteCatalogService`) deliberately imports nothing
from `mapping`, `fixtures` wire schemas or candidate OpenAPI fields; it interacts
with a `ProductProvider` through `search_products()` / `get_product_detail()` only.
"""

import dataclasses

import pytest

from wp_a_provider.domain import (
    CONTRACT_STATUS,
    ProductSnapshot,
    SearchPage,
    SearchRequest,
)
from wp_a_provider.errors import PublicApiError
from wp_a_provider.ports import ProductProvider
from wp_a_provider.adapter import CandidateV1ExperimentalProvider
from wp_a_provider.fixtures import (
    InMemoryBrandSource,
    SyntheticTransport,
    make_product_wire,
    synthetic_doc_id,
    synthetic_pbk,
)


class SiteCatalogService:
    """Simulated business layer consumer of `ports.ProductProvider` only."""

    def __init__(self, provider: ProductProvider) -> None:
        self._provider = provider

    def search(
        self, mpn_text: str, brand_key: str | None = None, page_size: int = 20, page_token: str | None = None
    ) -> SearchPage:
        return self._provider.search_products(
            SearchRequest(
                query_text=mpn_text,
                brand_key=brand_key,
                page_size=page_size,
                page_token=page_token,
            )
        )

    def detail(self, business_key: str) -> ProductSnapshot:
        return self._provider.get_product_detail(business_key)


def _brand_map() -> dict[str, str]:
    return {"ti": "Texas Instruments", "adi": "Analog Devices"}


def _fixture_products() -> list[dict]:
    return [
        make_product_wire(
            key=synthetic_pbk(10),
            mpn_raw="TPS5430DDAR",
            brand_raw="Texas Instruments",
            doc_ids=(synthetic_doc_id(1001),),
        ),
        make_product_wire(
            key=synthetic_pbk(11),
            mpn_raw="TPS5430DDAR",
            brand_raw="Analog Devices",
            doc_ids=(synthetic_doc_id(1002),),
        ),
        make_product_wire(
            key=synthetic_pbk(12),
            mpn_raw="LM358N",
            brand_raw="Texas Instruments",
            doc_ids=(synthetic_doc_id(1003), synthetic_doc_id(1004)),
        ),
    ]


def _service(transport=None, brand_source=None):
    transport = transport or SyntheticTransport(_fixture_products())
    provider = CandidateV1ExperimentalProvider(
        transport,
        brand_key_map=_brand_map(),
        brand_candidate_source=brand_source,
    )
    return SiteCatalogService(provider), transport, provider


def test_provider_and_domain_explicitly_marked_experimental():
    _, _, provider = _service()
    assert provider.contract_status == "candidate-v1 experimental"
    assert CONTRACT_STATUS == "candidate-v1 experimental"


def test_domain_types_do_not_expose_candidate_openapi_field_names(openapi_spec):
    product_wire_fields = set(openapi_spec["components"]["schemas"]["Product"]["properties"].keys())
    envelope_fields = set(openapi_spec["components"]["schemas"]["EnvelopeBase"]["properties"].keys())
    meta_fields = set(openapi_spec["components"]["schemas"]["PageMeta"]["properties"].keys())
    forbidden = product_wire_fields | envelope_fields | meta_fields | {"items"}

    for domain_cls in (SearchRequest, SearchPage, ProductSnapshot):
        field_names = {f.name for f in dataclasses.fields(domain_cls)}
        assert field_names.isdisjoint(forbidden), (
            f"{domain_cls.__name__} leaks candidate wire field names: {field_names & forbidden}"
        )


def test_business_layer_normal_search_and_opaque_key_passthrough():
    svc, transport, _ = _service()
    # Raw MPN with lowercase/spaces: client must NOT pre-normalize on the wire.
    page = svc.search("  tps5430ddar  ", brand_key="ti", page_size=20)
    assert isinstance(page, SearchPage)
    assert page.requires_brand_input is False
    assert page.brand_options == ()
    assert page.has_next is False
    assert page.next_page_token is None
    assert len(page.results) == 1
    snap = page.results[0]
    # Business key came straight from upstream; opaque pass-through, not uid.
    assert snap.key == synthetic_pbk(10)
    # Transport received verbatim raw mpn, mapped raw brand, exact mode, no `q`/`sort`.
    call = transport.calls[-1]
    assert call["method"] == "GET"
    assert call["path"] == "/products/search"
    assert call["params"]["mpn"] == "  tps5430ddar  "
    assert call["params"]["brand"] == "Texas Instruments"
    assert call["params"]["mpn_match"] == "exact"
    assert "q" not in call["params"]
    assert "sort" not in call["params"]
    assert "loose" not in str(call["params"])


def test_search_items_and_meta_next_cursor_has_more_pagination():
    products = [
        make_product_wire(
            key=synthetic_pbk(200 + i),
            mpn_raw="PAGEMPN",
            brand_raw="Texas Instruments",
            doc_ids=(synthetic_doc_id(2000 + i),),
        )
        for i in range(3)
    ]
    transport = SyntheticTransport(products, cursors={"opaque-page-token-1": 1})
    svc, _, _ = _service(transport=transport)

    page1 = svc.search("PAGEMPN", brand_key="ti", page_size=1)
    assert page1.has_next is True
    assert page1.next_page_token == "opaque-page-token-1"
    assert [i.key for i in page1.results] == [synthetic_pbk(200)]

    # Business layer passes opaque token back unmodified; adapter sends it as `cursor`.
    page2 = svc.search("PAGEMPN", brand_key="ti", page_size=1, page_token=page1.next_page_token)
    assert transport.calls[-1]["params"]["cursor"] == "opaque-page-token-1"
    assert [i.key for i in page2.results] == [synthetic_pbk(201)]


def test_pagination_never_relies_on_total_and_handles_has_more_without_cursor():
    from wp_a_provider.fixtures import make_list_envelope
    from wp_a_provider.ports import TransportResponse

    item = make_product_wire(
        key=synthetic_pbk(300), mpn_raw="X", brand_raw="Texas Instruments", doc_ids=(synthetic_doc_id(9),)
    )
    # has_more=True but next_cursor=None -> cannot load more, next_page_token=None.
    body = make_list_envelope([item], limit=1, has_more=True, next_cursor=None)
    body["meta"]["total"] = 999  # extra allowed by PageMeta additionalProperties:true; ignored.
    transport = SyntheticTransport(search_overrides={0: TransportResponse(200, body)})
    svc, _, _ = _service(transport=transport)
    page = svc.search("X", brand_key="ti")
    assert page.has_next is False
    assert page.next_page_token is None


def test_no_brand_with_reliable_candidate_source_returns_real_candidates_only():
    source = InMemoryBrandSource(
        {"TPS5430DDAR": ("Texas Instruments", "Analog Devices", "Texas Instruments")}
    )
    svc, transport, _ = _service(brand_source=source)
    page = svc.search("TPS5430DDAR")
    assert page.results == ()
    assert page.requires_brand_input is True
    assert page.brand_options == ("Texas Instruments", "Analog Devices")  # deduped source order
    assert source.calls == ["TPS5430DDAR"]
    assert transport.calls == []  # ZERO upstream exact search calls without brand


def test_no_brand_without_reliable_source_prompts_brand_without_fabricating_candidates():
    # Case A: provider has NO brand source configured at all.
    svc_a, transport_a, _ = _service(brand_source=None)
    page_a = svc_a.search("TPS5430DDAR")
    assert page_a.requires_brand_input is True
    assert page_a.brand_options == ()  # NEVER a hardcoded brand list
    assert page_a.results == ()
    assert transport_a.calls == []

    # Case B: source configured but returns None / empty for this MPN.
    for mapping in ({"OTHER": ("TI",)}, {"TPS5430DDAR": ()}):
        svc_b, transport_b, _ = _service(brand_source=InMemoryBrandSource(mapping))
        page_b = svc_b.search("TPS5430DDAR")
        assert page_b.requires_brand_input is True
        assert page_b.brand_options == ()
        assert transport_b.calls == []


def test_different_brands_same_mpn_remain_separate_and_never_randomly_selected():
    # Upstream loose/candidate rows with same MPN and two distinct business keys.
    # Even if two keys share labels except brand, business layer receives both choices.
    svc, _, _ = _service()
    page = svc.search("TPS5430DDAR", brand_key="adi")
    assert len(page.results) == 1
    assert page.results[0].brand_label == "Analog Devices"
    assert page.results[0].key == synthetic_pbk(11)


def test_same_business_key_multi_document_keeps_all_associations_and_no_auto_primary():
    # Two Product rows share one business key, each carrying one different document.
    same_key = synthetic_pbk(55)
    rows = [
        make_product_wire(
            key=same_key,
            mpn_raw="MULTIDOC",
            brand_raw="Texas Instruments",
            doc_ids=(synthetic_doc_id(501),),
        ),
        make_product_wire(
            key=same_key,
            mpn_raw="MULTIDOC",
            brand_raw="Texas Instruments",
            doc_ids=(synthetic_doc_id(502),),
            doc_roles=("PRIMARY",),  # free-string role: NOT authoritative master flag.
        ),
        make_product_wire(
            key=same_key,
            mpn_raw="MULTIDOC",
            brand_raw="Texas Instruments",
            doc_ids=(synthetic_doc_id(501),),  # duplicate association deduped, not dropped
        ),
    ]
    svc, _, _ = _service(transport=SyntheticTransport(rows))
    page = svc.search("MULTIDOC", brand_key="ti")
    assert len(page.results) == 1
    snap = page.results[0]
    assert snap.key == same_key
    assert set(snap.document_ids) == {synthetic_doc_id(501), synthetic_doc_id(502)}
    assert snap.document_ids[0] == synthetic_doc_id(501)  # upstream order preserved, NOT sorted
    assert snap.primary_document_id is None

    # Detail with multiple documents in `documents` also keeps all and no auto master.
    multi_doc_item = make_product_wire(
        key=same_key,
        mpn_raw="MULTIDOC",
        brand_raw="Texas Instruments",
        doc_ids=(synthetic_doc_id(502), synthetic_doc_id(501)),
    )
    svc2, _, _ = _service(transport=SyntheticTransport([multi_doc_item]))
    detail2 = svc2.detail(same_key)
    assert detail2.document_ids == (synthetic_doc_id(502), synthetic_doc_id(501))
    assert detail2.primary_document_id is None


def test_detail_not_found_maps_to_public_404_40401():
    svc, transport, _ = _service()
    missing_key = synthetic_pbk(9999)
    with pytest.raises(PublicApiError) as exc_info:
        svc.detail(missing_key)
    err = exc_info.value
    assert (err.http_status, err.public_code) == (404, 40401)
    assert transport.calls[-1]["path"] == f"/products/{missing_key}"
