"""Standard ports for candidate-v1 experimental Provider.

Separated from both domain types (`domain.py`) and wire mapping (`mapping.py`).
All dependencies are injected callables/objects; nothing here opens sockets,
database connections or Keycloak clients.
"""

from typing import Any, Mapping, Protocol

from .domain import ProductSnapshot, SearchPage, SearchRequest


class TransportResponse:
    """Minimal local transport response container (never touches sockets itself)."""

    __slots__ = ("status_code", "body", "headers")

    def __init__(
        self,
        status_code: int,
        body: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        self.status_code = status_code
        self.body = body
        self.headers = dict(headers or {})


class TransportError(Exception):
    """Transport-level failure (no HTTP status available)."""


class TransportTimeoutError(TransportError):
    """Transport-level timeout."""


class TransportConnectionError(TransportError):
    """Transport-level connection failure."""


class Transport(Protocol):
    """Injected upstream transport callable (local stub in this deliverable)."""

    def __call__(
        self, method: str, path: str, params: Mapping[str, Any]
    ) -> TransportResponse: ...


class BrandCandidateSource(Protocol):
    """Reliable brand candidate data source port (EC-DSB-01 Owner constraint 2).

    Implementations must only return brands backed by a real, trusted candidate
    source. Returning `None` or `()` means no known candidates; adapter then
    prompts the user to supply a brand and NEVER fabricates candidates.
    """

    def list_brands_for_mpn(self, raw_mpn: str) -> tuple[str, ...] | None: ...


class ProductProvider(Protocol):
    """Standard business-facing Provider port."""

    contract_status: str

    def search_products(self, request: SearchRequest) -> SearchPage: ...

    def get_product_detail(self, product_key: str) -> ProductSnapshot: ...
