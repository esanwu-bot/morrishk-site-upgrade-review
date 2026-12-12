"""FastAPI routes for product.read.

Scope: product.read only (frozen contract v3, review repo commit
`cd120ef`; freeze decision commit `f1626dc`). No evidence.read, batch,
list, or write routes exist here or should be added here.

Error handling (contract v3 §2.2, Owner decision "403 Response Body
Fixed Minimal Structure", 2026-12-03):
  The current D-28 existence-hiding case (`ProductNotFoundError`) returns
  the fixed 403 response. Caller authentication and access-authorization
  checks are not implemented in this handler.
  This mirrors D-28 ("404/403 existence-disclosure policy = B, always
  return 403") whose decision text is scoped to exactly this situation
  (Morrishk calling product.read/evidence.read, see
  OWNER_DECISION_D28_20261201.md §1). The frozen contract v3 text itself
  does not cite D-28 by number — this module records that cross-reference
  here rather than assuming it silently.
  This 403 is only D-28's existence-disclosure hiding; it does not mean
  caller authentication or access authorization has been implemented.
  `correlation_id` is only a response field — its presence does not mean
  the D-15 audit has been implemented. Caller authentication (P1-2) and
  the D-15 audit (P1-3) both remain unimplemented deployment prerequisites
  (see `__init__.py`).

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

Internal errors (NOT contract-defined — read this before touching it):
  Output-boundary failures and repository exceptions other than
  `ProductNotFoundError` are handled explicitly inside `read_product` and
  return HTTP 500 with an EMPTY body. This is a minimal safety measure for
  a situation the frozen contract does not define; it is explicitly not a
  contract response shape. Specifically:
    - no JSON, no `error.code`, no `message`, no `correlation_id`;
    - the 403 structure is not reused for it;
    - no business error code is introduced for it;
    - the exact body/format for internal errors still needs a separate
      Owner decision. Treating the empty body as settled contract behavior
      would be a misreading of this module.

  Why it is handled in the route function rather than via a registered
  `Exception` handler: Starlette's `ServerErrorMiddleware` returns a
  traceback response when `app.debug` is True and only consults a
  registered handler when debug is off (see
  `ServerErrorMiddleware.__call__`). A global handler therefore does NOT
  make the empty-body property hold, and the safety of this path would
  depend on the framework's debug default. Catching inside
  `read_product` stops the exception before it reaches that layer at all.
  `tests/integration/test_product_read_internal_error_path.py::test_e5*`
  pins this under `app.debug = True`.

  Wiring errors are internal errors too: `get_product_read_repository` is
  now called INSIDE that try, so a repository missing from `app.state`
  returns the same empty-body 500 instead of reaching the framework's
  default path. Earlier revisions left that call outside the try and
  documented it as a known residual boundary; that residual is CLOSED.
  Regression: `tests/integration/test_product_read_r2_followup.py::test_f7*`
  (asserted in both debug modes).

  Known residual boundary, still open and NOT handled here: the 403 body is
  assembled by `_forbidden_response` -> `ErrorResponse` / `ErrorDetail`
  inside the `except ProductNotFoundError` branch. If that construction
  itself raised, the exception would surface while another is being
  handled, so it is not caught by the sibling `except` clauses below and
  would reach the framework's default path. It cannot fire today (`code` is
  a fixed literal; `message` and `correlation_id` are literals/uuid4
  produced in this module), but the empty-body guarantee does not cover it.
  Reviewer classified this as non-blocking; it is recorded here as a real
  gap rather than assumed safe.
"""

from __future__ import annotations

import uuid
from enum import Enum

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ValidationError

from icpdf.api.models import ErrorDetail, ErrorResponse, ProductReadResponse
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository

router = APIRouter()

# Maximum nesting depth accepted by `_plainify`. A cyclical or absurdly deep
# repository payload must terminate as a boundary failure, not as a
# RecursionError (which would surface outside the contract's error handling).
_MAX_PLAINIFY_DEPTH = 32


class _ProductReadOutputBoundaryError(RuntimeError):
    """Internal-only signal: the repository result cannot be revalidated
    into a contract-shaped 200 body.

    This is deliberately not an HTTPException and not a contract error
    code. It never reaches the framework's error layer: `read_product`
    catches it and returns an empty-body 500 (see module docstring
    "Internal errors"). The exception message is internal only and is not
    serialized anywhere.
    """


def _plainify(value: object, depth: int) -> object:
    """Recursively convert one value into plain data.

    Allowed, and passed through unchanged: `str`, `int`, `float`, `bool`,
    `None`, and `Enum` instances (including `str`-subclassed enums such as
    `BrandStatus` — an enum member is a legal field value, not opaque data).

    Recursed into: `BaseModel` (via `model_dump(mode="python")`, then the
    dumped result is processed again), `dict` (string keys only), `list`,
    `tuple` (emitted as a list).

    Everything else — and any dict whose keys are not strings — is a boundary
    failure. Nothing is coerced, stringified or partially read: a type this
    function does not understand must not be able to reach the wire, and a
    nested model must be dumped to plain data so that the caller's
    `model_validate` revalidates it instead of trusting it.

    `depth` guards self-referencing or absurdly deep payloads; exceeding
    `_MAX_PLAINIFY_DEPTH` is a boundary failure rather than a RecursionError.
    """

    if depth > _MAX_PLAINIFY_DEPTH:
        raise _ProductReadOutputBoundaryError(
            "repository payload exceeds the supported nesting depth"
        )

    if isinstance(value, Enum):
        return value
    if isinstance(value, BaseModel):
        return _plainify(value.model_dump(mode="python"), depth + 1)
    if isinstance(value, dict):
        plain: dict[str, object] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise _ProductReadOutputBoundaryError(
                    "repository payload contains a dict key that is not a string"
                )
            plain[key] = _plainify(item, depth + 1)
        return plain
    if isinstance(value, (list, tuple)):
        return [_plainify(item, depth + 1) for item in value]
    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    raise _ProductReadOutputBoundaryError(
        "repository payload contains a value of an unsupported type"
    )


def _to_plain_payload(value: object) -> object:
    """Convert a repository return value into plain Python data.

    Only two TOP-LEVEL shapes are accepted, unchanged from before:
      - BaseModel  -> dumped, then recursed into
      - dict       -> recursed into, so every nested value is plainified

    The recursion is the point of R2-R1, not an optimisation: pydantic's
    `revalidate_instances` defaults to "never", so a nested `BaseModel`
    object left inside a dict is NOT re-validated by the caller's
    `ProductReadResponse.model_validate(payload)`. A nested
    `IdentityStatus.model_construct(brand_status="ALIEN", ...)` would then
    have reached a 200 response. Rebuilding every nested model into plain
    data forces the full revalidation to actually happen.

    Anything else at the top level is treated as a boundary failure instead
    of being coerced, partially read, or trusted. Note that a dict is still
    fully revalidated by the caller; being a dict grants no exemption from
    the contract rules, and neither does being nested inside one.
    """

    if not isinstance(value, (BaseModel, dict)):
        raise _ProductReadOutputBoundaryError(
            "repository returned a value that is neither a pydantic model nor a dict"
        )
    return _plainify(value, 0)


def _forbidden_response(message: str, correlation_id: str) -> JSONResponse:
    body = ErrorResponse(
        error=ErrorDetail(code="FORBIDDEN", message=message, correlation_id=correlation_id)
    )
    return JSONResponse(status_code=403, content=body.model_dump(mode="json"))


def _internal_error_response() -> Response:
    """HTTP 500 with an empty body, for internal errors only.

    NOT a contract response, and deliberately not a `JSONResponse`: there is
    no error object, no code, no message and no correlation_id on this path.
    An empty body is the whole payload — nothing about the failure (exception
    message, class name, traceback, object content, uid, pbk1) can be
    inferred from it. The wire format for internal errors still needs a
    separate Owner decision; this is the minimal safe stopgap.

    No logging is emitted here on purpose: persisting or printing failure
    detail is out of scope for this task and would need its own review for
    what may be recorded.
    """

    return Response(status_code=500)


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
def read_product(document_id: str, request: Request) -> Response:
    correlation_id = str(uuid.uuid4())

    # Everything from the repository lookup to the construction of the 200
    # response is inside one try, so no exception can escape this function
    # and reach Starlette's ServerErrorMiddleware (which would return a
    # traceback body when app.debug is True). That now includes the wiring
    # lookup itself: a repository missing from `app.state` is an internal
    # error and gets the same empty body as any other (R2-R2).
    try:
        repository = get_product_read_repository(request)
        result = repository.get_by_document_id(document_id)

        # --- HTTP output boundary (primary defense) -----------------------
        # The 200 body is rebuilt from plain data and fully revalidated
        # here, immediately before serialization. This is what prevents
        # post-construction mutation, nested mutation, model_construct() and
        # object.__setattr__() bypasses from reaching the wire. An
        # isinstance(result, ProductReadResponse) check would NOT be enough:
        # a mutated or construct()-built instance still satisfies isinstance.
        #
        # On failure this does not return 200 and does not map to 403 — it
        # becomes the empty-body 500 below.
        #
        # The frozen=True models (models.py) are defense-in-depth only; they
        # do not replace this revalidation.
        payload = _to_plain_payload(result)
        try:
            validated = ProductReadResponse.model_validate(payload)
        except ValidationError:
            raise _ProductReadOutputBoundaryError(
                "repository result failed contract revalidation at the HTTP output boundary"
            ) from None

        return JSONResponse(status_code=200, content=validated.model_dump(mode="json"))

    except ProductNotFoundError:
        # Must stay BEFORE `except Exception`, or the wide clause would turn
        # a not-found into a 500. Per D-28 (scoped to this exact
        # caller/scope situation): do not distinguish "does not exist" from
        # "no permission" — always 403. This holds in debug mode too.
        return _forbidden_response(
            message="The caller is not authorized to access this resource.",
            correlation_id=correlation_id,
        )

    except _ProductReadOutputBoundaryError:
        # Internal error, not a contract response. Empty body.
        return _internal_error_response()

    except Exception:
        # Catch-all for any other repository failure. Broad on purpose: this
        # is the boundary that must not depend on which exception type a
        # (future, real) repository happens to raise. Internal error, empty
        # body — never 403, never the contract error structure.
        return _internal_error_response()
