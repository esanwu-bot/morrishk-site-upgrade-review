"""Repository abstraction for product.read.

History: stage A (2026-12-03) authorized only an engine-independent storage
design. WP-02 (Owner authorized 2026-12-24) permits a minimal PostgreSQL
schema and read-only repository for an **isolated, synthetic-only local test
database**. That implementation lives in `postgres_repository.py` with the
schema in `migrations/001_product_read_schema.sql`; it is not a production
storage deployment and does not connect to production or Morrishk data.

Do not treat the existing `Product` domain object (`domain/product.py`)
or `RunStore` (`storage/run_store.py`) as a stand-in for the formal
identity registry:
- `Product` is a single-document, single-run object. It has no `brand`
  normalization/confirmation, no `uid`/`pbk1`, no cross-document
  identity.
- `RunStore` is an immutable per-run filesystem archive, not a queryable
  cross-run identity store.
Both are real, but neither is the persistence layer this API needs —
see stage A design v3 §6.1/§6.3 (review repo, commit `120349c`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from icpdf.api.models import ProductReadResponse


class ProductNotFoundError(Exception):
    """Raised when the repository has no record for the given identifier.

    Translating this into an HTTP status is the handler's responsibility,
    not the repository's — see handlers.py for the current contract-bound
    behavior (403 per D-28, see module docstring there) and the open
    question this leaves for 404 semantics.
    """


class ProductReadAmbiguityError(RuntimeError):
    """Raised when more than one storage record matches one document_id.

    WP-04 business-mapping validation: the confirmed and pending storage
    paths are independent tables, so the same document_id could exist in
    both. Returning an arbitrary row would make the API response
    plan-dependent and potentially expose the wrong product identity.
    Fail closed instead; the handler's existing generic internal-error
    path turns this into an empty-body 500 without leaking record data.
    The message is fixed and must never include the document_id or row data.
    """


class ProductReadRepository(ABC):
    """Abstract read-only access point for product.read.

    Only the read operation needed by this contract is defined. This is
    intentionally minimal: evidence.read, batch/list, and write operations
    are out of scope for this task and must not be added here.
    """

    @abstractmethod
    def get_by_document_id(self, document_id: str) -> ProductReadResponse:
        """Return the product.read view for one document_id.

        Raises ProductNotFoundError if no record exists for document_id.
        Implementations cannot fabricate uid/pbk1 for unconfirmed
        identities even by mistake: ProductReadResponse's own validator
        (models.py) rejects a non-null uid/pbk1 unless both brand_status
        and mpn_status are CONFIRMED (contract v3 §3). Construction-time
        validation is only the first line of defense, not the final
        guarantee — model_construct() and object.__setattr__() can bypass
        it. The final guarantee is the revalidation performed at the HTTP
        output boundary in handlers.read_product().
        """
        raise NotImplementedError


class SyntheticProductReadRepository(ProductReadRepository):
    """Test-only in-memory repository using explicitly labeled synthetic data.

    This class exists solely to let the HTTP layer and contract shape be
    tested without a real persistence layer (which is not authorized).
    Every record it can return is constructed in test/demo code and
    labeled `synthetic_` in variable/fixture names wherever this class is
    used, so it is never mistaken for a real data source. See the
    `tests/` usage for the labeling convention.

    Do not use this class outside of tests or local manual verification.
    """

    def __init__(self, records: dict[str, ProductReadResponse] | None = None) -> None:
        self._records: dict[str, ProductReadResponse] = dict(records or {})

    def get_by_document_id(self, document_id: str) -> ProductReadResponse:
        try:
            return self._records[document_id]
        except KeyError as exc:
            raise ProductNotFoundError(document_id) from exc
