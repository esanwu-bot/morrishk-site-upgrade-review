"""Deterministic synthetic fixtures and in-memory transport (candidate-v1 experimental).

All `pbk1_<64hex>` and `doc_<26 Crockford base32>` values below are SYNTHETIC string
constants produced by integer formatting (`f"{n:064x}"` / `f"{n:026d}"`) for tests
only. They are NOT computed from MPN or brand and must NOT be treated as a frozen
production encoding contract. No hashlib is used anywhere in this package.
"""

from typing import Any, Mapping

from .ports import (
    BrandCandidateSource,
    TransportConnectionError,
    TransportResponse,
    TransportTimeoutError,
)


def synthetic_pbk(n: int) -> str:
    return f"pbk1_{n:064x}"


def synthetic_doc_id(n: int) -> str:
    # Digits 0-9 are all inside Crockford base32 alphabet; width is exactly 26.
    return f"doc_{n:026d}"


def synthetic_request_id(n: int) -> str:
    return f"req_{n:026d}"


def make_product_wire(
    *,
    key: str,
    mpn_raw: str,
    mpn_norm: str | None = None,
    brand_raw: str | None = "Texas Instruments",
    doc_ids: tuple[str, ...] = (),
    doc_roles: tuple[str | None, ...] | None = None,
) -> dict[str, Any]:
    docs: list[dict[str, Any]] = []
    for idx, doc_id in enumerate(doc_ids):
        ref: dict[str, Any] = {"document_id": doc_id}
        if doc_roles is not None and idx < len(doc_roles) and doc_roles[idx] is not None:
            ref["role"] = doc_roles[idx]
        docs.append(ref)
    return {
        "product_business_key": key,
        "identity_state": "CONFIRMED",
        "identity": {
            "mpn_raw": mpn_raw,
            "mpn_norm": mpn_norm if mpn_norm is not None else mpn_raw.strip().upper(),
            "brand_raw": brand_raw,
            "brand_norm": brand_raw.upper() if brand_raw else None,
            "normalizer_version": "SYNTHETIC-FIXTURE-NOT-MPN-NORM-V1",
        },
        "technical": {"parameter_set_version": 1, "parameters": []},
        "categories": {"refs": []},
        "documents": docs,
        "release": {"content_version": 1},
        "updated_at": "2026-12-26T08:00:00Z",
        "data_version": 1,
    }


def make_list_envelope(
    items: list[Mapping[str, Any]],
    *,
    limit: int = 20,
    has_more: bool = False,
    next_cursor: str | None = None,
    req_seq: int = 1,
    omit_next_cursor: bool = False,
) -> dict[str, Any]:
    meta: dict[str, Any] = {"limit": limit, "has_more": has_more}
    if not omit_next_cursor:
        meta["next_cursor"] = next_cursor
    return {
        "code": 0,
        "message": "ok",
        "data": {"items": list(items)},
        "request_id": synthetic_request_id(req_seq),
        "meta": meta,
    }


def make_detail_envelope(
    item: Mapping[str, Any], *, req_seq: int = 100
) -> dict[str, Any]:
    return {
        "code": 0,
        "message": "ok",
        "data": dict(item),
        "request_id": synthetic_request_id(req_seq),
        "meta": {},
    }


def make_error_body(
    code: int,
    error_key: str,
    message: str = "upstream error",
    *,
    data: Any = None,
) -> dict[str, Any]:
    retryable = code in (42901, 50001, 50301)
    return {
        "code": code,
        "message": message,
        "data": data,
        "request_id": synthetic_request_id(999),
        "meta": {
            "error_key": error_key,
            "retryable": retryable,
            "degraded_allowed": False,
        },
    }


class InMemoryBrandSource(BrandCandidateSource):
    """Simulated reliable brand source backed by explicit test mapping."""

    def __init__(self, mapping: Mapping[str, tuple[str, ...]] | None = None) -> None:
        self._mapping = dict(mapping or {})
        self.calls: list[str] = []

    def list_brands_for_mpn(self, raw_mpn: str) -> tuple[str, ...] | None:
        self.calls.append(raw_mpn)
        return self._mapping.get(raw_mpn)


class SyntheticTransport:
    """Pure in-memory upstream simulator. Records every call; never opens sockets.

    Simulates candidate server-side MPN normalization ONLY for matching fixture
    rows against the `mpn` query param it received (the adapter itself never
    normalizes `mpn` before sending it).
    """

    def __init__(
        self,
        products: list[Mapping[str, Any]] | None = None,
        *,
        cursors: Mapping[str, int] | None = None,
        search_overrides: Mapping[int, TransportResponse | Exception] | None = None,
        detail_overrides: Mapping[str, TransportResponse | Exception] | None = None,
    ) -> None:
        self._products = list(products or [])
        self._cursors = dict(cursors or {})
        self._search_overrides = dict(search_overrides or {})
        self._detail_overrides = dict(detail_overrides or {})
        self.calls: list[dict[str, Any]] = []

    def __call__(self, method: str, path: str, params: Mapping[str, Any]) -> TransportResponse:
        self.calls.append({"method": method, "path": path, "params": dict(params)})

        if method == "GET" and path == "/products/search":
            page_index = 0
            cursor = params.get("cursor")
            if cursor is not None:
                # Resolve opaque cursor via explicit lookup table (never parse format).
                if cursor not in self._cursors:
                    return TransportResponse(
                        422,
                        make_error_body(42201, "INVALID_TOKEN", "invalid cursor"),
                    )
                page_index = self._cursors[cursor]

            if page_index in self._search_overrides:
                ov = self._search_overrides[page_index]
                if isinstance(ov, Exception):
                    raise ov
                return ov

            limit = int(params.get("limit", 20))
            # Simulate server-side MpnNormalizer + exact brand matching.
            raw_mpn = params.get("mpn", "")
            norm = raw_mpn.strip().upper()
            brand = params.get("brand")
            matched = [
                p
                for p in self._products
                if p["identity"]["mpn_norm"] == norm
                and p["identity"]["brand_raw"] == brand
            ]
            # Emit one wire item per associated document for multi-document rows
            # if caller provided flat multi-doc items; otherwise pass rows as given.
            start = page_index * limit
            page_items = matched[start : start + limit]
            has_more = (start + limit) < len(matched)
            next_cursor = f"opaque-page-token-{page_index + 1}" if has_more else None
            return TransportResponse(
                200,
                make_list_envelope(
                    page_items, limit=limit, has_more=has_more, next_cursor=next_cursor, req_seq=page_index + 1
                ),
                headers={"ETag": '"synthetic-etag"'},
            )

        if method == "GET" and path.startswith("/products/"):
            key = path[len("/products/") :]
            if key in self._detail_overrides:
                ov = self._detail_overrides[key]
                if isinstance(ov, Exception):
                    raise ov
                return ov
            found = next(
                (p for p in self._products if p["product_business_key"] == key), None
            )
            if found is None:
                return TransportResponse(
                    404,
                    make_error_body(40401, "PRODUCT_NOT_FOUND", "Product not found"),
                    headers={"X-Internal-Request-Id": "internal-trace-xyz"},
                )
            return TransportResponse(200, make_detail_envelope(found), headers={})

        return TransportResponse(405, None)


__all__ = [
    "InMemoryBrandSource",
    "SyntheticTransport",
    "TransportTimeoutError",
    "TransportConnectionError",
    "make_detail_envelope",
    "make_error_body",
    "make_list_envelope",
    "make_product_wire",
    "synthetic_doc_id",
    "synthetic_pbk",
    "synthetic_request_id",
]
