"""W8 Business API coordination boundary (`product.read` adapter + query guard).

Reuse: the frozen v4 8-field payload model `icpdf.api.models.ProductReadResponse`
and repository interface `icpdf.api.repository.ProductReadRepository` from the
existing Ds Bit repository are reused directly (read-only, no DB connection made
by this module).

Fail-closed invariants (OD-WPA-02 Mode R, WO-DSB-ADMIN-03 W8):
- Never fall back to Mock data.
- Never fabricate an empty list as success on upstream failure.
- Never serve expired/unverified cache entries when upstream fails.
- Only strictly validated 200 payloads enter the short-term cache, and every hit
  is re-validated before being returned.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import re
import threading
import time
from typing import Any, Callable, Mapping, Protocol

from icpdf.api.models import ProductReadResponse
from icpdf.api.repository import ProductNotFoundError as RsProductNotFoundError
from icpdf.api.repository import ProductReadRepository

from .enums import IdentityState, LifecycleStage
from .errors import AdminError, UpstreamUnavailableError, ValidationRejectedError
from .models import Product, ProductIdentity


class UpstreamNotFoundError(AdminError):
    def __init__(self) -> None:
        super().__init__(404, "UPSTREAM_PRODUCT_NOT_FOUND", "上游无此产品记录", category="system")


class ProductReadTransport(Protocol):
    """Minimal read-only transport for v4 `product.read` (no write/batch/evidence)."""

    def fetch_by_document_id(self, document_id: str) -> Any:
        """Return raw mapping or ProductReadResponse. Raise on timeout/HTTP/parse errors."""
        ...


class RepositoryProductReadTransport:
    """Adapter reusing the existing `ProductReadRepository` interface."""

    def __init__(self, repository: ProductReadRepository) -> None:
        self._repository = repository

    def fetch_by_document_id(self, document_id: str) -> Any:
        try:
            return self._repository.get_by_document_id(document_id)
        except RsProductNotFoundError as exc:
            raise _UpstreamNotFoundSignal() from exc


class CallableProductReadTransport:
    """Test/local transport wrapping a callable `fn(document_id) -> Any`."""

    def __init__(self, fn: Callable[[str], Any]) -> None:
        self._fn = fn

    def fetch_by_document_id(self, document_id: str) -> Any:
        return self._fn(document_id)


class _UpstreamNotFoundSignal(Exception):
    pass


class ShortTermCache(Protocol):
    def get(self, key: str) -> ProductReadResponse | None: ...

    def put(self, key: str, value: ProductReadResponse, ttl_seconds: float) -> None: ...

    def invalidate(self, key: str) -> None: ...

    def clear(self) -> None: ...


class InMemoryVerifiedCache:
    """Short-term cache that ONLY stores Pydantic-validated ProductReadResponse objects."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._items: dict[str, tuple[float, float, ProductReadResponse]] = {}  # (ts, ttl, value)
        self._lock = threading.RLock()

    def get(self, key: str) -> ProductReadResponse | None:
        now = self._clock()
        with self._lock:
            item = self._items.get(key)
            if item is None:
                return None
            ts, ttl, val = item
            if ttl <= 0 or now - ts >= ttl:
                del self._items[key]
                return None
            # Re-validate on every read (defense against model_construct bypasses)
            return ProductReadResponse.model_validate(val.model_dump())

    def put(self, key: str, value: ProductReadResponse, ttl_seconds: float) -> None:
        if ttl_seconds <= 0:
            return
        validated = ProductReadResponse.model_validate(value.model_dump())
        with self._lock:
            self._items[key] = (self._clock(), ttl_seconds, validated)

    def invalidate(self, key: str) -> None:
        with self._lock:
            self._items.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()


@dataclass(frozen=True)
class AdapterReadResult:
    data: ProductReadResponse
    from_cache: bool
    degraded: bool  # always False — degraded/stale serving is disallowed


class ProductReadAdapter:
    """Fail-closed adapter for `product.read` with extension interfaces for cache."""

    def __init__(
        self,
        transport: ProductReadTransport,
        *,
        cache: ShortTermCache | None = None,
        cache_ttl_seconds: float = 0.0,
    ) -> None:
        self._transport = transport
        self._cache = cache
        self._cache_ttl_seconds = max(0.0, cache_ttl_seconds)

    def get_by_document_id(self, document_id: str, *, allow_cache: bool = True) -> AdapterReadResult:
        if not isinstance(document_id, str) or not document_id.strip() or len(document_id) > 128:
            raise ValidationRejectedError("document_id 参数非法")
        key = f"product.read:v4:{document_id}"

        if allow_cache and self._cache is not None and self._cache_ttl_seconds > 0:
            hit = self._cache.get(key)
            if hit is not None:
                return AdapterReadResult(data=hit, from_cache=True, degraded=False)

        try:
            raw = self._transport.fetch_by_document_id(document_id)
        except _UpstreamNotFoundSignal as exc:
            raise UpstreamNotFoundError() from exc
        except RsProductNotFoundError as exc:
            raise UpstreamNotFoundError() from exc
        except Exception as exc:
            # Timeout, connection error, 401/403/429/5xx, empty body 500, parse errors:
            # all fail closed. Never serve stale cache here.
            raise UpstreamUnavailableError() from exc

        try:
            if isinstance(raw, ProductReadResponse):
                validated = ProductReadResponse.model_validate(raw.model_dump())
            elif isinstance(raw, dict):
                validated = ProductReadResponse.model_validate(raw)
            else:
                raise ValueError("unexpected payload type")
        except Exception as exc:
            # Schema mismatch (including extra fields or fabricated uid on unconfirmed) fails closed.
            raise UpstreamUnavailableError("上游响应契约校验失败，已 fail-closed") from exc

        if self._cache is not None and self._cache_ttl_seconds > 0:
            self._cache.put(key, validated, self._cache_ttl_seconds)
        return AdapterReadResult(data=validated, from_cache=False, degraded=False)


# ---------------------------------------------------------------------------
# OD-WPA-04 search parameter guard (Business API coordination side)
# ---------------------------------------------------------------------------

FORBIDDEN_FILTER_KEYS = {
    "category",
    "category_id",
    "category_ids",
    "taxonomy_id",
    "taxonomy_ids",
    "package",
    "stock",
    "stock_status",
    "price",
    "price_min",
    "price_max",
    "sort",
    "order",
    "sort_by",
    "sort_by_price",
    "sort_by_stock",
    "facets",
    "facet",
}

ALLOWED_SEARCH_KEYS = {"q", "brand", "limit", "cursor"}


@dataclass(frozen=True)
class ValidatedSearchParams:
    mpn: str  # exact match parameter sent upstream (OD-WPA-04 item 1)
    brand: str | None  # single brand only
    limit: int  # 1..50
    cursor: str | None  # opaque pass-through; never parsed as document id


def _has_control(s: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in s)


def _param_values(params: Mapping[str, Any] | Any, name: str) -> list[Any]:
    """Return all values for a query parameter (supports Starlette MultiDict getlist and plain dicts)."""
    if hasattr(params, "getlist"):
        return list(params.getlist(name))
    try:
        if name not in params:
            return []
    except Exception:
        return []
    v = params.get(name)
    if isinstance(v, (list, tuple)):
        return list(v)
    return [] if v is None else [v]


def validate_public_search_params(params: Mapping[str, Any] | Any) -> ValidatedSearchParams:
    """Validate search input per OD-WPA-04 scheme B.

    Accepts a dict or Starlette MultiDict (getlist supported). Any category,
    package, stock, price or facet parameter is rejected explicitly (400).
    """
    keys = list(params.keys())
    for k in keys:
        kl = k.lower()
        if kl in FORBIDDEN_FILTER_KEYS:
            raise AdminError(400, "UNSUPPORTED_FILTER", f"首期不支持筛选/分面参数：{k}")
        if kl not in ALLOWED_SEARCH_KEYS:
            raise AdminError(400, "UNKNOWN_PARAMETER", f"不支持的查询参数：{k}")

    # F-05: reject duplicate q / brand / limit / cursor parameters explicitly (no silent last-value collapse).
    q_list = _param_values(params, "q")
    if not q_list:
        raise ValidationRejectedError("缺少精确 MPN 查询参数 q")
    if len(q_list) > 1:
        raise ValidationRejectedError("q 仅支持单个精确 MPN，不接受重复 q 参数")
    raw_q = q_list[0]
    if isinstance(raw_q, (list, tuple)):
        raise ValidationRejectedError("q 仅支持单个 MPN")
    q = str(raw_q)
    if not q or not q.strip() or len(q) > 128 or _has_control(q):
        raise ValidationRejectedError("MPN 精确查询值非法或超长")
    if "*" in q or "%" in q:
        raise ValidationRejectedError("MPN 仅支持 exact 精确匹配，不支持通配符")

    brand: str | None = None
    brand_list = _param_values(params, "brand")
    if len(brand_list) > 1:
        raise ValidationRejectedError("Brand 仅支持单选查询，不支持多值")
    if brand_list:
        b_val = str(brand_list[0])
        if not b_val.strip() or len(b_val) > 128 or _has_control(b_val) or "," in b_val:
            raise ValidationRejectedError("Brand 参数非法（仅支持单个非空值）")
        brand = b_val.strip()

    limit_list = _param_values(params, "limit")
    if len(limit_list) > 1:
        raise ValidationRejectedError("limit 仅支持单个值，不接受重复 limit 参数")
    raw_limit = limit_list[0] if limit_list else 20
    if isinstance(raw_limit, bool):
        raise ValidationRejectedError("limit 必须为整数")
    if isinstance(raw_limit, int):
        limit = raw_limit
    elif isinstance(raw_limit, str) and re.fullmatch(r"\d{1,3}", raw_limit):
        limit = int(raw_limit)
    else:
        raise ValidationRejectedError("limit 必须为整数")
    if limit < 1 or limit > 50:
        raise ValidationRejectedError("对外 limit 取值范围为 1..50")

    cursor_list = _param_values(params, "cursor")
    if len(cursor_list) > 1:
        raise ValidationRejectedError("cursor 仅支持单个值，不接受重复 cursor 参数")
    raw_cursor = cursor_list[0] if cursor_list else None
    cursor: str | None = None
    if raw_cursor is not None:
        if isinstance(raw_cursor, (list, tuple)) or not isinstance(raw_cursor, str):
            raise ValidationRejectedError("cursor 格式非法")
        # Opaque cursor whitelist: visible ASCII (0x21..0x7E), length 1..256, no spaces/control chars.
        # Explicitly does NOT restrict to /^synth:\d+$/ — arbitrary opaque tokens pass through.
        if not (1 <= len(raw_cursor) <= 256) or any(ord(c) < 0x21 or ord(c) > 0x7E for c in raw_cursor):
            raise ValidationRejectedError("cursor 含非法字符或长度超出 1..256")
        cursor = raw_cursor

    return ValidatedSearchParams(mpn=q.strip(), brand=brand, limit=limit, cursor=cursor)


# ---------------------------------------------------------------------------
# Publication effect port & local public projection (for integration & reconciliation)
# ---------------------------------------------------------------------------


class PublishEffectPort(ABC):
    """Boundary through which lifecycle publish/pause/revoke affects public availability."""

    @abstractmethod
    def apply_effect(self, action: str, product: Product, public_item: dict[str, Any] | None, correlation_id: str) -> None:
        """Apply effect. Raise an exception if upstream/projection effect failed."""
        ...

    @abstractmethod
    def contains_public(self, product_id: str) -> bool: ...

    @abstractmethod
    def search_public(self, mpn_norm: str | None, brand_norm: str | None) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_public(self, product_id: str) -> dict[str, Any] | None: ...

    def set_read_guard(self, read_guard: Callable[[str], bool] | None) -> None:
        """Register a live visibility guard for public search/get reads.

        Physical presence (`contains_public`) stays unguarded so diagnostics never
        pretend an unconfirmed removal succeeded.
        """
        self._read_guard = read_guard


def passes_triple_gate(stage: LifecycleStage, identity: ProductIdentity | None) -> bool:
    """P1 triple gate: L6 published whitelist + CONFIRMED identity + active/non-withdrawn."""
    return (
        stage == LifecycleStage.L6
        and identity is not None
        and identity.identity_state == IdentityState.CONFIRMED
        and identity.active is True
    )


class LocalPublicProjection(PublishEffectPort):
    """Local in-memory public projection used ONLY as a synthetic Business API sink.

    It never fabricates external confirmation and is labelled local-only.
    Injected failures simulate API effect failure for reconciliation testing.
    """

    def __init__(self, read_guard: Callable[[str], bool] | None = None) -> None:
        self._items: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()
        self.fail_actions: set[str] = set()  # test-only fault injection by action name
        self._read_guard = read_guard

    def apply_effect(self, action: str, product: Product, public_item: dict[str, Any] | None, correlation_id: str) -> None:
        if action in self.fail_actions:
            raise UpstreamUnavailableError("模拟公开生效写入失败（测试注入）")
        with self._lock:
            if action in ("publish", "resume_publish"):
                if public_item is None:
                    raise ValueError("publish effect requires public_item")
                self._items[product.product_id] = dict(public_item)
            elif action in ("pause", "revoke", "request_change_review", "archive", "reconfirm_identity"):
                self._items.pop(product.product_id, None)
            elif action in ("doc_visibility_reevaluation",):
                # If item currently exists and item marked not eligible, remove
                if public_item is None:
                    self._items.pop(product.product_id, None)

    def contains_public(self, product_id: str) -> bool:
        with self._lock:
            return product_id in self._items

    def _is_publicly_readable(self, product_id: str) -> bool:
        """F-03 read-path guard: non-L6 or non-SYNCED items are never served publicly."""
        guard = self._read_guard
        if guard is None:
            return False
        try:
            return bool(guard(product_id))
        except Exception:
            # Fail-closed: never serve public reads when current eligibility cannot be confirmed.
            return False

    def search_public(self, mpn_norm: str | None, brand_norm: str | None) -> list[dict[str, Any]]:
        with self._lock:
            rows = list(self._items.values())
        # Filter outside lock: public gate marker + live stage/sync/identity guard.
        rows = [
            r for r in rows
            if r.get("public_gate") == "CONFIRMED_PUBLISHED"
            and self._is_publicly_readable(str(r.get("product_id", "")))
        ]
        if mpn_norm is not None:
            rows = [r for r in rows if r.get("mpn_norm") == mpn_norm]
        if brand_norm is not None:
            rows = [r for r in rows if r.get("brand_norm") == brand_norm]
        return rows

    def get_public(self, product_id: str) -> dict[str, Any] | None:
        with self._lock:
            item = self._items.get(product_id)
        if item is None or item.get("public_gate") != "CONFIRMED_PUBLISHED":
            return None
        if not self._is_publicly_readable(product_id):
            return None
        return dict(item)
