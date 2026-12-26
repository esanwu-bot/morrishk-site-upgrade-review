"""Business-layer domain types (candidate-v1 experimental).

Business layer depends ONLY on these types and `ports.py`. It never sees candidate
OpenAPI wire field names such as `product_business_key`, `identity`, `documents`,
`data`, `items`, `meta` or `next_cursor`.

Candidate business keys are carried in `ProductSnapshot.key` as opaque strings.
Lifecycle/release state is deliberately NOT represented here because candidate
`release_state` vs `visible_state` reconciliation (B6 / VISIBLE-STATE-RECONCILIATION)
is still OPEN; this layer refuses to guess a business lifecycle meaning.
"""

from dataclasses import dataclass

CONTRACT_STATUS = "candidate-v1 experimental"
EXPERIMENTAL = True


@dataclass(frozen=True)
class SearchRequest:
    """Business search input.

    query_text: raw MPN text typed by user (client must NOT pre-normalize it).
    brand_key: optional site-side brand key resolved via provider brand_key_map.
    page_size: requested page size (validated and bounded by the adapter).
    page_token: opaque pagination token from a prior SearchPage.next_page_token.
    """

    query_text: str
    brand_key: str | None = None
    page_size: int = 20
    page_token: str | None = None


@dataclass(frozen=True)
class ProductSnapshot:
    """Business view of a product.

    key: opaque upstream-issued business key passed through verbatim.
    document_ids: all associated document identifiers (never silently dropped).
    primary_document_id: None unless upstream contract provides an authoritative
        master marker or reliable version ordering. Candidate v1 currently has
        neither (`DocumentRef.role` is a free string, not a frozen master flag),
        so this reference adapter never auto-selects a primary document.
    """

    key: str
    mpn_label: str
    brand_label: str | None
    document_ids: tuple[str, ...]
    primary_document_id: str | None


@dataclass(frozen=True)
class SearchPage:
    """Business search outcome covering normal hits and brand-guidance states.

    - Normal search: results populated, requires_brand_input=False.
    - No brand + reliable candidate source: results=(), requires_brand_input=True,
      brand_options=(real candidates from source,).
    - No brand + no reliable candidate source: results=(), requires_brand_input=True,
      brand_options=() (prompt user to supply brand; NEVER fabricate candidates).
    """

    results: tuple[ProductSnapshot, ...]
    has_next: bool
    next_page_token: str | None
    requires_brand_input: bool
    brand_options: tuple[str, ...]
