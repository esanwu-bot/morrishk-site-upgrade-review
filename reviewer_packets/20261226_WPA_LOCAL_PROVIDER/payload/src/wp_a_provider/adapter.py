"""CandidateV1ExperimentalProvider (candidate-v1 experimental).

Implements `ports.ProductProvider` using an injected `Transport` callable and an
optional `BrandCandidateSource`. No sockets, DB or Keycloak are created here.
Business layer interacts only with domain objects from `domain.py`.
"""

from typing import Mapping

from .domain import CONTRACT_STATUS, ProductSnapshot, SearchPage, SearchRequest
from .errors import (
    AdapterCompatibilityError,
    InvalidBusinessKeyError,
    PublicApiError,
    UpstreamContractViolationError,
)
from .mapping import (
    build_detail_path,
    build_search_plan,
    map_upstream_error,
    parse_detail_item,
    parse_search_items,
)
from .ports import (
    BrandCandidateSource,
    ProductProvider,
    Transport,
    TransportError,
    TransportResponse,
    TransportTimeoutError,
)


class CandidateV1ExperimentalProvider(ProductProvider):
    """Local reference Provider adapter. Explicitly experimental, NOT production-ready."""

    contract_status = CONTRACT_STATUS

    def __init__(
        self,
        transport: Transport,
        *,
        brand_key_map: Mapping[str, str] | None = None,
        brand_candidate_source: BrandCandidateSource | None = None,
    ) -> None:
        self._transport = transport
        self._brand_key_map = dict(brand_key_map or {})
        self._brand_candidate_source = brand_candidate_source

    def _call_transport(
        self, method: str, path: str, params: Mapping[str, object]
    ) -> TransportResponse:
        try:
            resp = self._transport(method, path, params)
        except TransportTimeoutError:
            raise PublicApiError(503, 50301, "Upstream service temporarily unavailable") from None
        except TransportError:
            raise PublicApiError(503, 50301, "Upstream service temporarily unavailable") from None
        if resp.status_code != 200:
            raise map_upstream_error(resp)
        return resp

    def search_products(self, request: SearchRequest) -> SearchPage:
        if not isinstance(request, SearchRequest):
            raise ValueError("request must be a domain SearchRequest")

        plan = build_search_plan(
            request.query_text,
            brand_key=request.brand_key,
            brand_key_map=self._brand_key_map,
            page_size=request.page_size,
            page_token=request.page_token,
        )

        if plan.action == "BRAND_GUIDANCE":
            # EC-DSB-01 Owner rules:
            # 1. No upstream exact call without brand (transport never invoked here).
            # 2/3. Real candidates ONLY from a reliable candidate source; otherwise
            #      prompt user to supply brand with empty brand_options (no fakes).
            # 4. Never randomly pick a brand.
            candidates: tuple[str, ...] = ()
            if self._brand_candidate_source is not None:
                supplied = self._brand_candidate_source.list_brands_for_mpn(request.query_text)
                if supplied:
                    seen: list[str] = []
                    for item in supplied:
                        if isinstance(item, str) and item.strip() and item not in seen:
                            seen.append(item)
                    candidates = tuple(seen)
            return SearchPage(
                results=(),
                has_next=False,
                next_page_token=None,
                requires_brand_input=True,
                brand_options=candidates,
            )

        resp = self._call_transport("GET", "/products/search", plan.params)
        try:
            items, has_next, next_token = parse_search_items(resp.body)
        except UpstreamContractViolationError:
            # Malformed 200 body (wrong envelope/items/pagination) -> fail closed 50301.
            raise PublicApiError(503, 50301, "Upstream service temporarily unavailable") from None
        # AdapterCompatibilityError intentionally propagates explicitly (no fabricated IDs).

        return SearchPage(
            results=items,
            has_next=has_next,
            next_page_token=next_token,
            requires_brand_input=False,
            brand_options=(),
        )

    def get_product_detail(self, product_key: str) -> ProductSnapshot:
        try:
            path = build_detail_path(product_key)
        except InvalidBusinessKeyError:
            # Malformed / non-candidate key (e.g. internal uid): local anti-enumeration 404,
            # zero upstream calls, never transform or derive a pbk locally.
            raise PublicApiError(404, 40401, "Product not found") from None

        resp = self._call_transport("GET", path, {})
        try:
            return parse_detail_item(resp.body)
        except UpstreamContractViolationError:
            raise PublicApiError(503, 50301, "Upstream service temporarily unavailable") from None
