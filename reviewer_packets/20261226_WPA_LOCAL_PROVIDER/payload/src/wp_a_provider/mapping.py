"""Pure wire <-> domain mapping and guards (candidate-v1 experimental).

Rules enforced here:
- Client never pre-normalizes MPN (`mpn` receives raw `query_text` verbatim).
- `mpn_match=exact` always carries resolved upstream `brand`; otherwise no call.
- `product_business_key` is opaque: validated by regex for shape safety only and
  passed through verbatim. NO hashlib, NO local key derivation, NO recomputation.
- `cursor` / `next_cursor` are opaque tokens, never parsed or constructed.
- Only `data.items` and `meta.next_cursor` / `meta.has_more` are used for lists.
- Same-key multi-document items merge associations and never drop document IDs;
  primary document is never chosen by `document_id` lexicographic order or by
  interpreting free-string `DocumentRef.role` (B6/master semantics unfrozen).
- Errors follow OD-WPA-10 E1 (404/40401 vs 503/50301), with IQ-09 explicitly OPEN:
  error bodies are inspected defensively (`code` / `meta.error_key`) and unknown
  or malformed shapes always fail closed to 503/50301 rather than guessing 404.
"""

from dataclasses import dataclass
import re
from typing import Any, Mapping
from urllib.parse import quote

from .domain import ProductSnapshot
from .errors import (
    AdapterCompatibilityError,
    InvalidBusinessKeyError,
    PublicApiError,
    UpstreamContractViolationError,
)
from .ports import TransportResponse

PBK_PATTERN = re.compile(r"^pbk1_[0-9a-f]{64}$")
DOC_ID_PATTERN = re.compile(r"^doc_[0-9A-HJKMNP-TV-Z]{26}$")

SCOPE_PRODUCT_READ = "product.read"
DEFAULT_PAGE_LIMIT = 20
MAX_PAGE_LIMIT = 50
MAX_CURSOR_LENGTH = 1024
MAX_MPN_LENGTH = 200


def _has_control_chars(value: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in value)


def _is_plain_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass(frozen=True)
class SearchPlan:
    action: str  # "BRAND_GUIDANCE" or "UPSTREAM_EXACT_SEARCH"
    params: Mapping[str, Any]
    scope: str = SCOPE_PRODUCT_READ


def build_search_plan(
    query_text: str,
    *,
    brand_key: str | None = None,
    brand_key_map: Mapping[str, str] | None = None,
    page_size: int = DEFAULT_PAGE_LIMIT,
    page_token: str | None = None,
) -> SearchPlan:
    """Build upstream exact-search query params, or local brand-guidance plan.

    `query_text` is passed raw as `mpn`; never stripped/uppercased for the wire.
    """
    if not isinstance(query_text, str) or not query_text.strip():
        raise ValueError("query_text must be a non-empty string")
    if len(query_text) < 1 or len(query_text) > MAX_MPN_LENGTH:
        raise ValueError("query_text length must be within 1..200")
    if _has_control_chars(query_text):
        raise ValueError("query_text must not contain control characters")

    if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size <= 0:
        raise ValueError("page_size must be a positive integer")
    limit = min(page_size, MAX_PAGE_LIMIT)

    if page_token is not None:
        if (
            not isinstance(page_token, str)
            or not page_token
            or len(page_token) > MAX_CURSOR_LENGTH
            or _has_control_chars(page_token)
        ):
            raise ValueError("page_token must be a non-empty control-free string <= 1024 chars")

    if brand_key is None or (isinstance(brand_key, str) and not brand_key.strip()):
        # Never call upstream exact endpoint without brand (EC-DSB-01 Owner rule 1).
        return SearchPlan(action="BRAND_GUIDANCE", params={})

    mapping = brand_key_map or {}
    raw_brand = mapping.get(brand_key)
    # brand_key must map to a known upstream raw brand; never blind-pass slugs.
    if not isinstance(raw_brand, str) or not raw_brand.strip() or len(raw_brand) > 200:
        raise AdapterCompatibilityError(
            "BRAND_MAPPING_UNKNOWN",
            "brand_key is not mapped to a known upstream raw brand; refusing blind pass-through",
        )

    params: dict[str, Any] = {
        "mpn": query_text,
        "mpn_match": "exact",
        "brand": raw_brand,
        "limit": limit,
    }
    if page_token is not None:
        params["cursor"] = page_token
    # Do NOT send `q` / `sort` (absent from candidate contract) and do NOT send
    # `release_state` filter overrides while B6 enum reconciliation is OPEN;
    # upstream default RELEASED / CONFIRMED filters apply.
    return SearchPlan(action="UPSTREAM_EXACT_SEARCH", params=params)


def build_detail_path(product_key: str) -> str:
    """Return `/products/{key}` preserving opaque key verbatim.

    Regex is input defence only (rejects internal uid or garbage). No derivation.
    """
    if not isinstance(product_key, str) or not PBK_PATTERN.fullmatch(product_key):
        raise InvalidBusinessKeyError("product_key is not a candidate pbk1_ key shape")
    return "/products/" + quote(product_key, safe="")


def _validate_product_shape(item: Any) -> tuple[str, str, str | None, list[str]]:
    """Extract validated parts from a candidate `Product` wire object."""
    if not isinstance(item, Mapping):
        raise UpstreamContractViolationError("Product item must be an object")
    key = item.get("product_business_key")
    if not isinstance(key, str) or not PBK_PATTERN.fullmatch(key):
        raise UpstreamContractViolationError("Product product_business_key malformed")

    identity = item.get("identity")
    if not isinstance(identity, Mapping):
        raise UpstreamContractViolationError("Product.identity missing or not object")
    mpn_label = identity.get("mpn_raw")
    brand_label = identity.get("brand_raw")
    if not isinstance(mpn_label, str):
        raise UpstreamContractViolationError("Product.identity.mpn_raw must be string")
    if brand_label is not None and not isinstance(brand_label, str):
        raise UpstreamContractViolationError("Product.identity.brand_raw must be string|null")

    raw_docs = item.get("documents")
    if not isinstance(raw_docs, list):
        raise UpstreamContractViolationError("Product.documents must be array")

    doc_ids: list[str] = []
    for ref in raw_docs:
        if not isinstance(ref, Mapping):
            raise UpstreamContractViolationError("DocumentRef must be object")
        doc_id = ref.get("document_id")
        if not isinstance(doc_id, str):
            raise UpstreamContractViolationError("DocumentRef.document_id must be string")
        if not DOC_ID_PATTERN.fullmatch(doc_id):
            # Explicit cross-version blocker: never convert v4 text id to doc_*.
            from .errors import AdapterCompatibilityError

            raise AdapterCompatibilityError(
                "DOCUMENT_ID_FORMAT_UNMAPPED",
                "Upstream returned document_id that does not match candidate v1 "
                "^doc_[0-9A-HJKMNP-TV-Z]{26}$; no local conversion rule exists",
            )
        if doc_id not in doc_ids:
            doc_ids.append(doc_id)

    return key, mpn_label, brand_label, doc_ids


def parse_search_items(
    body: Any,
) -> tuple[tuple[ProductSnapshot, ...], bool, str | None]:
    """Parse `data.items` and `meta.next_cursor` / `meta.has_more` strictly."""
    if not isinstance(body, Mapping):
        raise UpstreamContractViolationError("Envelope must be object")
    code = body.get("code")
    if not _is_plain_int(code) or code != 0:
        raise UpstreamContractViolationError("Expected integer code == 0 for 200 envelope")

    data = body.get("data")
    if not isinstance(data, Mapping) or not isinstance(data.get("items"), list):
        raise UpstreamContractViolationError("Expected data.items array")

    meta = body.get("meta")
    if not isinstance(meta, Mapping):
        raise UpstreamContractViolationError("Expected meta object")
    has_more_raw = meta.get("has_more")
    if not isinstance(has_more_raw, bool):
        raise UpstreamContractViolationError("meta.has_more must be boolean")
    next_cursor = meta.get("next_cursor")
    if next_cursor is not None and not isinstance(next_cursor, str):
        raise UpstreamContractViolationError("meta.next_cursor must be string|null")
    limit = meta.get("limit")
    if not _is_plain_int(limit):
        raise UpstreamContractViolationError("meta.limit must be integer")

    snapshots = tuple(
        _snapshot_from_wire(item) for item in data["items"]
    )
    merged = merge_same_key_snapshots(snapshots)

    # Load-more only when has_more AND a non-null cursor exists; never rely on total.
    can_load_more = has_more_raw and next_cursor is not None
    effective_cursor = next_cursor if can_load_more else None
    return merged, can_load_more, effective_cursor


def parse_detail_item(body: Any) -> ProductSnapshot:
    if not isinstance(body, Mapping):
        raise UpstreamContractViolationError("Envelope must be object")
    code = body.get("code")
    if not _is_plain_int(code) or code != 0:
        raise UpstreamContractViolationError("Expected integer code == 0 for 200 envelope")
    data = body.get("data")
    if not isinstance(data, Mapping):
        raise UpstreamContractViolationError("Expected data object for Product detail")
    return _snapshot_from_wire(data)


def _snapshot_from_wire(item: Mapping[str, Any]) -> ProductSnapshot:
    key, mpn_label, brand_label, doc_ids = _validate_product_shape(item)
    # Candidate `DocumentRef.role` is an unconstrained string and there is no
    # cross-document authoritative ordering field in Product; per OD-WPA-07
    # and Owner constraint we NEVER auto-select primary_document_id here.
    return ProductSnapshot(
        key=key,
        mpn_label=mpn_label,
        brand_label=brand_label,
        document_ids=tuple(doc_ids),
        primary_document_id=None,
    )


def merge_same_key_snapshots(
    snapshots: tuple[ProductSnapshot, ...],
) -> tuple[ProductSnapshot, ...]:
    """Merge repeated occurrences of the same business key without losing docs.

    Distinct business keys (including same MPN with different brands) remain
    separate items; brand is never randomly chosen.
    """
    order: list[str] = []
    grouped: dict[str, ProductSnapshot] = {}
    for snap in snapshots:
        if snap.key not in grouped:
            order.append(snap.key)
            grouped[snap.key] = snap
            continue
        prev = grouped[snap.key]
        if prev.mpn_label != snap.mpn_label or prev.brand_label != snap.brand_label:
            # Same business key but conflicting identity labels -> fail closed.
            raise UpstreamContractViolationError(
                "Same product_business_key returned with conflicting identity fields"
            )
        docs: list[str] = list(prev.document_ids)
        for doc_id in snap.document_ids:
            if doc_id not in docs:
                docs.append(doc_id)
        grouped[snap.key] = ProductSnapshot(
            key=prev.key,
            mpn_label=prev.mpn_label,
            brand_label=prev.brand_label,
            document_ids=tuple(docs),
            primary_document_id=None,
        )
    return tuple(grouped[k] for k in order)


def map_upstream_error(
    resp: TransportResponse | None = None,
    *,
    timed_out: bool = False,
) -> PublicApiError:
    """Map upstream failure to public 404/40401 or 503/50301 (OD-WPA-10 E1).

    Explicitly isolated uncertainty: IQ-09 final error envelope is OPEN.
    We read numeric `code` and `meta.error_key` if present without requiring
    `data` to be null or trusting upstream message/headers. Ambiguous or unknown
    cases always map to 503/50301 (never 404, never retry token here).
    """
    if timed_out or resp is None or not isinstance(resp.status_code, int):
        return PublicApiError(503, 50301, "Upstream service temporarily unavailable")

    status = resp.status_code
    body = resp.body if isinstance(resp.body, Mapping) else {}
    code = body.get("code")
    code_int = code if _is_plain_int(code) else None
    meta = body.get("meta") if isinstance(body.get("meta"), Mapping) else {}
    error_key = meta.get("error_key") if isinstance(meta.get("error_key"), str) else None

    if status == 404:
        return PublicApiError(404, 40401, "Product not found")

    if status == 403:
        is_not_released = (code_int == 40302 or error_key == "PRODUCT_NOT_RELEASED")
        if is_not_released:
            # Anti-enumeration per OD-WPA-10 E1: upstream 40302 not-released -> 404/40401.
            return PublicApiError(404, 40401, "Product not found")
        # 403(a) (e.g. INSUFFICIENT_SCOPE) or unknown 403 must NOT become 404.
        return PublicApiError(503, 50301, "Upstream service temporarily unavailable")

    if status == 410:
        is_revoked = (code_int == 41001 or error_key == "PRODUCT_RELEASE_REVOKED")
        if is_revoked:
            return PublicApiError(404, 40401, "Product not found")
        return PublicApiError(503, 50301, "Upstream service temporarily unavailable")

    # 401 (after retry still failed), 429, all 5xx, and all other statuses fail closed.
    return PublicApiError(503, 50301, "Upstream service temporarily unavailable")
