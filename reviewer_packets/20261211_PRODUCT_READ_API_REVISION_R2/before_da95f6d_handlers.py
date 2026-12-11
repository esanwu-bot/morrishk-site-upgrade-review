"""FastAPI routes for product.read.

Scope: product.read only (frozen contract v3, review repo commit
`cd120ef`; freeze decision commit `f1626dc`). No evidence.read, batch,
list, or write routes exist here or should be added here.

Error handling (contract v3 §2.2, Owner decision "403 Response Body
Fixed Minimal Structure", 2026-12-03):
  All access/not-found/unauthorized cases in this handler return 403
  with the fixed minimal body {error: {code, message, correlation_id}}.
  This mirrors D-28 ("404/403 existence-disclosure policy = B, always
  return 403") whose decision text is scoped to exactly this situation
  (Morrishk calling product.read/evidence.read, see
  OWNER_DECISION_D28_20261201.md §1). The frozen contract v3 text itself
  does not cite D-28 by number — this module records that cross-reference
  here rather than assuming it silently.

  401 is NOT implemented or referenced anywhere in this module. The
  contract defines only 403; this handler does not introduce a 401
  pathway, and 401/403 semantics must not be conflated per the task
  instruction. If a future caller-authentication-failure case needs a
  distinct status code, that is an open question for Owner decision, not
  something this module decides.

  There is no DELIVERED answer, in contract v3 or D-28, for how a
  request missing/malformed at the HTTP framework level (e.g. failing
  FastAPI's own request validation) should be represented. FastAPI's
  default behavior for request validation errors (422) is left as
  FastAPI's own default and is NOT overridden here — overriding it would
  require deciding new HTTP/error semantics not present in the frozen
  contract. This is called out explicitly in the delivery report as an
  open question, not silently decided.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from icpdf.api.models import ErrorDetail, ErrorResponse
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository

router = APIRouter()


def _forbidden_response(message: str, correlation_id: str) -> JSONResponse:
    body = ErrorResponse(
        error=ErrorDetail(code="FORBIDDEN", message=message, correlation_id=correlation_id)
    )
    return JSONResponse(status_code=403, content=body.model_dump(mode="json"))


def get_product_read_repository(request: Request) -> ProductReadRepository:
    """Dependency hook. The app wires the real repository instance onto
    `app.state.product_read_repository` at startup; tests override this
    dependency directly. There is no default real implementation here —
    omitting the wiring is a configuration error, not something this
    function should silently paper over with a synthetic fallback.
    """

    repo = getattr(request.app.state, "product_read_repository", None)
    if repo is None:
        raise RuntimeError(
            "product_read_repository is not configured on app.state; "
            "this is a wiring error, not a contract-defined response"
        )
    return repo


@router.get("/product/read/{document_id}")
def read_product(document_id: str, request: Request) -> JSONResponse:
    correlation_id = str(uuid.uuid4())
    repository = get_product_read_repository(request)

    try:
        result = repository.get_by_document_id(document_id)
    except ProductNotFoundError:
        # Per D-28 (scoped to this exact caller/scope situation): do not
        # distinguish "does not exist" from "no permission" — always 403.
        return _forbidden_response(
            message="The caller is not authorized to access this resource.",
            correlation_id=correlation_id,
        )

    return JSONResponse(status_code=200, content=result.model_dump(mode="json"))
