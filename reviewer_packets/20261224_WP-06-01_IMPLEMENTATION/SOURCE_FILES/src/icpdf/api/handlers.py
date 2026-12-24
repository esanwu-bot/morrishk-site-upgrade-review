"""FastAPI routes for product.read.

Scope: product.read only (frozen contract v3, review repo commit
`cd120ef`; freeze decision commit `f1626dc`; extended by frozen contract v4,
`CONTRACT_FROZEN` by Owner 2026-12-12 11:11). No evidence.read, batch,
list, or write routes exist here or should be added here.

Authentication (contract v4; Owner decision P1-2 Q8 = A, 2026-12-12):
  The RS-side authentication framework is implemented here: the §2.6 request
  shape classification, the L1 authentication step against an abstract
  `TokenVerifier`, the L2 `product.read` scope check, and the fixed
  challenge headers of §2.4 / §2.5, with the 400 / 401 / 403 mappings of
  §2.2, §2.3 and §2.7.
  WP-02 (2026-12-24) added the concrete Q10d verifier in `jwt_verifier.py`.
  This module still accepts any `TokenVerifier`; `create_app` remains
  fail-closed when none is injected (empty-body 500, Owner decision D2).
  This module is not a deployment mechanism and the local-only `server.py`
  entrypoint binds only to 127.0.0.1; public deployment is not authorized.

Error handling (contract v3 §2.2, Owner decision "403 Response Body
Fixed Minimal Structure", 2026-12-03):
  The D-28 existence-hiding case (`ProductNotFoundError`) returns
  the fixed 403 response body `{error: {code, message, correlation_id}}`
  (code is always `FORBIDDEN`) and NO `WWW-Authenticate` header — this is
  403(b), the resource-layer rejection reached only after L1 and L2 have
  passed (contract v4 §2.3). The 403(a) scope-insufficiency case returns the
  same body plus the fixed `insufficient_scope` challenge.
  This mirrors D-28 ("404/403 existence-disclosure policy = B, always
  return 403") whose decision text is scoped to exactly this situation
  (Morrishk calling product.read/evidence.read, see
  OWNER_DECISION_D28_20261201.md §1). The frozen contract v3 text itself
  does not cite D-28 by number — this module records that cross-reference
  here rather than assuming it silently. D-28's "always 403" covers the
  authorization and resource layers only; it does NOT cover authentication
  failure (contract v4 §2.3, Q1 = B).
  `correlation_id` is a response field, not an audit record by itself.
  WP-02 (2026-12-24) added minimal D-15 structured audit emission: when an
  audit sink is configured on `app.state`, authentication failures, scope
  failures, resource-not-found and successful reads are recorded with only
  correlation id, outcome/reason, status, timestamp, client IP, fixed
  allow-listed request parameter names (`["document_id"]`), and verified
  client id. Tokens, secrets, request headers, query strings, parameter
  values (including document ids) and response bodies are never recorded.
  Success is fail-closed: a configured audit sink must
  successfully persist the success event before the 200 product payload is
  returned; an audit write failure returns the empty-body 500 and emits a
  sanitized operational error log instead. Deployment and external exposure
  remain prohibited.

Internal errors (NOT contract-defined — read this before touching it):
  Output-boundary failures and repository exceptions other than
  `ProductNotFoundError` are handled explicitly inside `read_product` and
  return HTTP 500 with an EMPTY body. This is a minimal safety measure for
  a situation the frozen contract does not define; it is explicitly not a
  contract response shape. Specifically:
    - no JSON, no `error.code`, no `message`, no `correlation_id`;
    - the 400/401/403 structure is not reused for it;
    - no business error code is introduced for it;
    - the exact body/format for internal errors still needs a separate
      Owner decision. Treating the empty body as settled contract behavior
      would be a misreading of this module.

  Two producer-side failures also land here, by Owner decision, and neither
  may ever be downgraded to "authenticated":
    - no `TokenVerifier` injected (D2) — via `_verifier_not_configured_response`;
    - ANY exception raised by `TokenVerifier.verify` other than
      `TokenInvalidError`, and ANY exception raised by the §2.6 classifier
      itself. Requirement of the phase-2 authorization; covered by
      `tests/integration/test_product_read_auth_contract.py`.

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
  called INSIDE that try, so a repository missing from `app.state`
  returns the same empty-body 500 instead of reaching the framework's
  default path. Earlier revisions left that call outside the try and
  documented it as a known residual boundary; that residual is CLOSED.
  Regression: `tests/integration/test_product_read_r2_followup.py::test_f7*`
  (asserted in both debug modes).

  Contract-error construction failures (formerly a residual boundary; now
  CLOSED by Owner decision G2). The contract error bodies are assembled by
  `_contract_error_response` -> `ErrorResponse` / `ErrorDetail`. If that
  construction itself raised, the exception would surface while another is
  being handled, so it would not be caught by the sibling `except` clauses
  below and would reach the framework's default path. Two different
  protections now cover both situations:
    - 400 and 401 are constructed inside the main `try`, so a construction
      failure falls through to `except Exception` and yields the
      empty-body 500;
    - 403(a) and 403(b) are constructed inside an `except` clause, where
      that catch-all cannot help, so they go through
      `_contract_error_or_internal`, which builds the response and falls
      back to the empty-body 500 if construction raises.
  The guarantee therefore holds uniformly: a failure to build ANY contract
  error body — 400, 401 or 403 — ends up as the empty-body 500, and none of
  them can leak a traceback or an exception message. It cannot fire today
  (all `code`/`message`/challenge values are fixed literals;
  `correlation_id` is a uuid4 produced in this module), but the empty-body
  guarantee no longer depends on that being true. Regression:
  `tests/integration/test_product_read_auth_contract.py::test_g2*`
  (both 403 branches, in both debug modes).
"""

from __future__ import annotations

import logging
import uuid
from enum import Enum

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ValidationError
from starlette.concurrency import run_in_threadpool

from icpdf.api.audit import make_event
from icpdf.api.auth import (
    CHALLENGE_INSUFFICIENT_SCOPE,
    CHALLENGE_INVALID_REQUEST,
    CHALLENGE_INVALID_TOKEN,
    CHALLENGE_MISSING_CREDENTIALS,
    MESSAGE_FORBIDDEN,
    MESSAGE_INVALID_REQUEST,
    MESSAGE_INVALID_TOKEN,
    MESSAGE_MISSING_CREDENTIALS,
    PRODUCT_READ_SCOPE,
    AuthRequestClassification,
    AuthRequestForm,
    TokenInvalidError,
    TokenVerifier,
    VerifiedCaller,
    classify_auth_request,
)
from icpdf.api.models import ErrorDetail, ErrorResponse, ProductReadResponse
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository

router = APIRouter()
_audit_logger = logging.getLogger("icpdf.api.audit")
# Fixed, code-owned metadata for D-15 "request parameters (minimal fields)".
# Only names are recorded; request parameter values never enter audit.
_AUDIT_REQUEST_PARAMETER_NAMES = ("document_id",)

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


def _contract_error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    correlation_id: str,
    challenge: str | None,
) -> JSONResponse:
    """Build a 400 / 401 / 403 response with the v4 minimal structure.

    One construction path for every contract error, so that the different
    causes of the same status code cannot drift apart: AC-2 in particular
    requires all invalid-token reasons to be produced here identically.

    Every input is a fixed server-side constant except `correlation_id`,
    which is generated per request and carries no input data (§2.5, §3-1).
    `challenge` is `None` exactly for 403(b), the resource-layer rejection
    that must not carry `WWW-Authenticate` (§2.3, CC-4 = B).
    """

    body = ErrorResponse(
        error=ErrorDetail(code=code, message=message, correlation_id=correlation_id)  # type: ignore[arg-type]
    )
    headers = {"WWW-Authenticate": challenge} if challenge is not None else None
    return JSONResponse(
        status_code=status_code,
        content=body.model_dump(mode="json"),
        headers=headers,
    )


def _contract_error_or_internal(**kwargs: object) -> Response:
    """Build a contract error response, falling back to the empty-body 500.

    Owner decision G2. Only needed by the 403(a) and 403(b) branches: they
    run INSIDE an `except` block, where an exception raised while handling
    another exception is not caught by the sibling `except` clauses and would
    reach Starlette's error layer (a traceback body under `app.debug = True`).

    The 400 and 401 branches do not need this wrapper: they run inside the
    main `try`, so a construction failure there already lands in
    `except Exception` below and yields the same empty-body 500.

    With this wrapper, a failure to build ANY contract error body (400, 401,
    403) ends up as an empty-body 500, and none of them can leak a traceback.
    """

    try:
        return _contract_error_response(**kwargs)  # type: ignore[arg-type]
    except Exception:
        return _internal_error_response()


def _internal_error_response() -> Response:
    """HTTP 500 with an empty body, for internal errors only.

    NOT a contract response, and deliberately not a `JSONResponse`: there is
    no error object, no code, no message and no correlation_id on this path.
    An empty body is the whole payload — nothing about the failure (exception
    message, class name, traceback, object content, uid, pbk1) can be
    inferred from it. The wire format for internal errors still needs a
    separate Owner decision; this is the minimal safe stopgap.

    No logging is emitted by this function itself. Rejected/non-success audit
    failures log a fixed-field operational error, and successful reads fail
    closed here when their required audit write fails, so product data is
    never returned without a persisted success event when a sink is wired.
    """

    return Response(status_code=500)


def _verifier_not_configured_response() -> Response:
    """Fail-closed response when no `TokenVerifier` was injected (Owner D2).

    THIS IS THE ONLY PLACE that decides the shape of the "no verifier
    wired" outcome, so the decision can be changed in one function. Owner
    chose the empty-body 500 (`_internal_error_response`), not a 401:

      - it is the same class of failure as a repository missing from
        `app.state`, which already yields an empty-body 500 (see
        `test_f7*`), so wiring gaps behave consistently;
      - a 401 would tell a caller "supply credentials and retry" when no
        credential can ever succeed, i.e. it would report a server
        misconfiguration as a client problem;
      - an empty-body 500 is visible as a service fault, whereas a stream of
        401s would blend into normal unauthenticated traffic;
      - contract v4 keeps 500 outside its scope, so this does not invent a
        contract response; a 401 would instead claim a contract-defined
        meaning that does not hold here.

    It denies every request (fail-closed): the repository is not called and
    no default or permissive verifier is substituted.
    """

    return _internal_error_response()


class _VerifierNotConfiguredError(Exception):
    """Internal signal: `app.state.product_read_token_verifier` is None.

    Its own type (rather than a bare RuntimeError) so the fail-closed
    response of Owner decision D2 is selected by a dedicated `except` branch
    instead of by inspecting application state from inside a catch-all.
    """


def get_product_read_token_verifier(request: Request) -> TokenVerifier:
    """Dependency hook for the authentication port.

    `create_app` stores the injected verifier on
    `app.state.product_read_token_verifier` — including `None` when the
    caller injected nothing. There is deliberately no default, no lazy
    construction and no permissive fallback: an unconfigured verifier is a
    wiring error, and `read_product` turns it into the fail-closed response
    above. `tests/` supplies the only conforming implementations; `src/`
    has none.
    """

    verifier = getattr(request.app.state, "product_read_token_verifier", None)
    if verifier is None:
        raise _VerifierNotConfiguredError(
            "product_read_token_verifier is not configured on app.state; "
            "this is a fail-closed wiring error, not a contract-defined response"
        )
    return verifier


def _audit_reason(exc: TokenInvalidError) -> str:
    """Return a bounded, non-secret reason string for internal audit only."""

    if exc.args and isinstance(exc.args[0], str) and exc.args[0]:
        return exc.args[0][:200]
    return "invalid_token"


def _write_audit(
    request: Request,
    *,
    correlation_id: str,
    outcome: str,
    reason: str,
    status_code: int,
    caller_client_id: str | None = None,
    pre_seq: int | None = None,
) -> bool:
    """Attempt one audit write; return False instead of raising.

    Two mutually exclusive backends are supported:

    - ``product_read_audit_store`` (WP-06-01): pre/terminal records written to
      the ACC-backed audit store; ``pre_seq`` links the terminal record to the
      pre record reserved before the repository read.
    - ``product_read_audit_sink`` (WP-02 D-15): the legacy single-event JSONL
      sink, retained for existing contract tests and local verification.

    When neither is configured (``create_app``'s test-oriented default) this
    is a no-op returning True. The real local server always injects one
    backend. The helper never receives tokens, secrets, headers, query
    strings, document id values or response bodies; it records only the fixed
    parameter-name metadata.
    """

    client_ip = request.client.host if request.client is not None else None
    store = getattr(request.app.state, "product_read_audit_store", None)
    if store is not None:
        try:
            store.append_terminal(
                original_pre_seq=pre_seq,
                idempotency_key=f"product.read:{correlation_id}:terminal",
                operation="product.read",
                correlation_id=correlation_id,
                outcome=outcome,
                reason=reason,
                status_code=status_code,
                caller_client_id=caller_client_id,
                client_ip=client_ip,
                request_parameter_names=_AUDIT_REQUEST_PARAMETER_NAMES,
            )
        except Exception:
            return False
        return True

    sink = getattr(request.app.state, "product_read_audit_sink", None)
    if sink is None:
        return True
    try:
        sink.record(
            make_event(
                correlation_id=correlation_id,
                outcome=outcome,
                reason=reason,
                status_code=status_code,
                caller_client_id=caller_client_id,
                client_ip=client_ip,
                request_parameter_names=_AUDIT_REQUEST_PARAMETER_NAMES,
            )
        )
    except Exception:
        return False
    return True


def _emit_pre_audit(
    request: Request,
    correlation_id: str,
    caller_client_id: str | None,
) -> tuple[bool, int | None]:
    """Reserve a PRE audit record before the repository read.

    Returns ``(True, None)`` when no audit store is configured (legacy JSONL
    sink path or no-audit test wiring). With an audit store configured, the
    PRE record must be committed before any product data is read; failure is
    fail-closed and reported by the caller as an empty-body 500.
    """

    store = getattr(request.app.state, "product_read_audit_store", None)
    if store is None:
        return True, None
    client_ip = request.client.host if request.client is not None else None
    try:
        result = store.append_pre(
            idempotency_key=f"product.read:{correlation_id}:pre",
            operation="product.read",
            correlation_id=correlation_id,
            caller_client_id=caller_client_id,
            client_ip=client_ip,
            request_parameter_names=_AUDIT_REQUEST_PARAMETER_NAMES,
        )
    except Exception:
        return False, None
    return True, int(result.seq)


def _log_audit_failure(
    *,
    correlation_id: str,
    attempted_outcome: str,
    attempted_reason: str,
    attempted_status_code: int,
) -> None:
    """Emit a fixed-field operational error without secrets or payload data."""

    _audit_logger.error(
        "product.read audit_write_failed correlation_id=%s "
        "attempted_outcome=%s attempted_reason=%s attempted_status_code=%d",
        correlation_id,
        attempted_outcome,
        attempted_reason,
        attempted_status_code,
    )


def _emit_audit(
    request: Request,
    *,
    correlation_id: str,
    outcome: str,
    reason: str,
    status_code: int,
    caller_client_id: str | None = None,
    pre_seq: int | None = None,
) -> None:
    """Emit one terminal D-15 event (paired with ``pre_seq`` if present).

    Rejected-response paths preserve their contract response if the audit
    backend fails, but record a sanitized operational error. Successful reads
    use `_emit_required_audit` instead, which fails closed.
    """

    if not _write_audit(
        request,
        correlation_id=correlation_id,
        outcome=outcome,
        reason=reason,
        status_code=status_code,
        caller_client_id=caller_client_id,
        pre_seq=pre_seq,
    ):
        _log_audit_failure(
            correlation_id=correlation_id,
            attempted_outcome=outcome,
            attempted_reason=reason,
            attempted_status_code=status_code,
        )


def _emit_required_audit(
    request: Request,
    *,
    correlation_id: str,
    outcome: str,
    reason: str,
    status_code: int,
    caller_client_id: str | None = None,
    pre_seq: int | None = None,
) -> bool:
    """Write an audit event that must succeed before a success response.

    Returns False after logging a sanitized operational error; the caller
    must then return the existing internal-error path and never the product
    payload.
    """

    if _write_audit(
        request,
        correlation_id=correlation_id,
        outcome=outcome,
        reason=reason,
        status_code=status_code,
        caller_client_id=caller_client_id,
        pre_seq=pre_seq,
    ):
        return True
    _log_audit_failure(
        correlation_id=correlation_id,
        attempted_outcome=outcome,
        attempted_reason=reason,
        attempted_status_code=status_code,
    )
    return False


def _authenticate(
    verifier: TokenVerifier, classification: AuthRequestClassification
) -> VerifiedCaller:
    """L1: hand the well-formed Bearer token to the verifier.

    `TokenInvalidError` is the only expected failure and maps to 401
    `INVALID_TOKEN`. Anything else the verifier raises propagates on
    purpose: `read_product` maps it to the empty-body 500, so an
    implementation error can never be downgraded to "authenticated".

    The caller's identity is *only* what the verifier returns here
    (contract v4 §3-3); nothing from the request is treated as identity.
    """

    return verifier.verify(classification.token)  # type: ignore[arg-type]


class _ScopeInsufficientError(Exception):
    """Internal signal for 403(a). Never serialized; carries no detail."""


def _require_product_read_scope(caller: VerifiedCaller) -> None:
    """L2: the caller must hold the route's scope (contract v4 §2.3 (a)).

    Raises `_ScopeInsufficientError` so the response construction stays in
    the single `except` ladder of `read_product`. This check runs BEFORE the
    repository is fetched, so 403(a) cannot depend on whether the target
    resource exists (AC-5).
    """

    if PRODUCT_READ_SCOPE not in caller.scopes:
        raise _ScopeInsufficientError(
            "the authenticated caller does not hold the product.read scope"
        )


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
async def read_product(document_id: str, request: Request) -> Response:
    correlation_id = str(uuid.uuid4())
    caller: VerifiedCaller | None = None
    pre_seq: int | None = None

    # Everything from the verifier wiring to the construction of the 200
    # response is inside one try, so no exception can escape this function
    # and reach Starlette's ServerErrorMiddleware (which would return a
    # traceback body when app.debug is True). That includes the wiring
    # lookups themselves (repository and verifier), the §2.6 classifier and
    # anything a `TokenVerifier` implementation raises.
    #
    # Processing order (contract v4 §3-2 and the phase-2 authorization):
    #   verifier wiring -> §2.6 request shape -> L1 authentication ->
    #   L2 scope -> repository wiring -> L3 resource.
    # L1 and L2 complete before the repository is even obtained, so neither
    # 401 nor 403(a) can vary with whether the target resource exists
    # (AC-5(i)): on either failure the repository is never called.
    try:
        verifier = get_product_read_token_verifier(request)
        classification = await classify_auth_request(request)

        if classification.form is AuthRequestForm.MALFORMED:
            # §2.6 / §2.7: request-shape error, not an authentication result.
            _emit_audit(
                request,
                correlation_id=correlation_id,
                outcome="rejected",
                reason="invalid_request",
                status_code=400,
            )
            return _contract_error_response(
                status_code=400,
                code="INVALID_REQUEST",
                message=MESSAGE_INVALID_REQUEST,
                correlation_id=correlation_id,
                challenge=CHALLENGE_INVALID_REQUEST,
            )

        if classification.form is AuthRequestForm.NO_CREDENTIALS:
            # §2.2: no usable Bearer credential. Challenge carries no `error`
            # (§2.4, RFC 6750 §3.1).
            _emit_audit(
                request,
                correlation_id=correlation_id,
                outcome="rejected",
                reason="missing_credentials",
                status_code=401,
            )
            return _contract_error_response(
                status_code=401,
                code="MISSING_CREDENTIALS",
                message=MESSAGE_MISSING_CREDENTIALS,
                correlation_id=correlation_id,
                challenge=CHALLENGE_MISSING_CREDENTIALS,
            )

        # --- L1 authentication ------------------------------------------
        # Only `TokenInvalidError` is mapped to 401. Any other exception is
        # an implementation failure and falls through to the empty-body 500
        # below — it must never be treated as a successful authentication.
        try:
            caller = await run_in_threadpool(_authenticate, verifier, classification)
        except TokenInvalidError as exc:
            _emit_audit(
                request,
                correlation_id=correlation_id,
                outcome="rejected",
                reason=_audit_reason(exc),
                status_code=401,
            )
            return _contract_error_response(
                status_code=401,
                code="INVALID_TOKEN",
                message=MESSAGE_INVALID_TOKEN,
                correlation_id=correlation_id,
                challenge=CHALLENGE_INVALID_TOKEN,
            )

        # --- L2 scope ---------------------------------------------------
        _require_product_read_scope(caller)

        # --- WP-06-01 PRE audit before any product data access ----------
        # With the ACC-backed audit store configured, a durable PRE record
        # must commit before the repository is read. Failure is fail-closed:
        # no product data is accessed or returned.
        pre_ok, pre_seq = await run_in_threadpool(
            _emit_pre_audit,
            request,
            correlation_id,
            caller.client_id,
        )
        if not pre_ok:
            _log_audit_failure(
                correlation_id=correlation_id,
                attempted_outcome="started",
                attempted_reason="request_started",
                attempted_status_code=0,
            )
            return _internal_error_response()

        # --- L3 resource ------------------------------------------------
        repository = get_product_read_repository(request)
        # The repository port is synchronous; running it in a thread pool
        # keeps the event loop free (D3). The output-boundary work below is
        # pure CPU on data already in memory, so it stays on the loop.
        result = await run_in_threadpool(repository.get_by_document_id, document_id)

        # --- HTTP output boundary (primary defense) -----------------------
        # The 200 body is rebuilt from plain data and fully revalidated
        # here, immediately before serialization. This is what prevents
        # post-construction mutation, nested mutation, model_construct() and
        # object.__setattr__() bypasses from reaching the wire. An
        # isinstance(result, ProductReadResponse) check would NOT be enough:
        # a mutated or construct()-built instance still satisfies isinstance.
        #
        # On failure this does not return 200 and does not map to 400/401/403
        # — it becomes the empty-body 500 below.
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

        if not _emit_required_audit(
            request,
            correlation_id=correlation_id,
            outcome="success",
            reason="read_succeeded",
            status_code=200,
            caller_client_id=caller.client_id,
            pre_seq=pre_seq,
        ):
            # Do not return product data unless the configured audit sink
            # successfully persisted the success event.
            return _internal_error_response()
        return JSONResponse(status_code=200, content=validated.model_dump(mode="json"))

    except _ScopeInsufficientError:
        # 403(a): same body as 403(b), plus the fixed insufficient_scope
        # challenge (§2.3, CC-4 = B).
        #
        # Constructed through `_contract_error_or_internal`, not directly:
        # this runs inside an `except` clause, so a construction failure here
        # would not be caught by the sibling clauses and would reach
        # Starlette's error layer (Owner decision G2).
        _emit_audit(
            request,
            correlation_id=correlation_id,
            outcome="rejected",
            reason="insufficient_scope",
            status_code=403,
            caller_client_id=caller.client_id if caller is not None else None,
        )
        return _contract_error_or_internal(
            status_code=403,
            code="FORBIDDEN",
            message=MESSAGE_FORBIDDEN,
            correlation_id=correlation_id,
            challenge=CHALLENGE_INSUFFICIENT_SCOPE,
        )

    except ProductNotFoundError:
        # 403(b). Must stay BEFORE `except Exception`, or the wide clause
        # would turn a not-found into a 500. Per D-28 (scoped to this exact
        # caller/scope situation): do not distinguish "does not exist" from
        # "no permission" — always 403, and no challenge header. This holds
        # in debug mode too.
        #
        # Same G2 wrapper as 403(a): construction happens inside an `except`
        # clause, so it needs its own protection against leaking upward.
        _emit_audit(
            request,
            correlation_id=correlation_id,
            outcome="rejected",
            reason="resource_not_found",
            status_code=403,
            caller_client_id=caller.client_id if caller is not None else None,
            pre_seq=pre_seq,
        )
        return _contract_error_or_internal(
            status_code=403,
            code="FORBIDDEN",
            message=MESSAGE_FORBIDDEN,
            correlation_id=correlation_id,
            challenge=None,
        )

    except _VerifierNotConfiguredError:
        # Owner decision D2. The shape is decided in
        # `_verifier_not_configured_response` alone.
        _emit_audit(
            request,
            correlation_id=correlation_id,
            outcome="server_error",
            reason="verifier_not_configured",
            status_code=500,
        )
        return _verifier_not_configured_response()

    except _ProductReadOutputBoundaryError:
        # Internal error, not a contract response. Empty body.
        _emit_audit(
            request,
            correlation_id=correlation_id,
            outcome="server_error",
            reason="output_boundary_failure",
            status_code=500,
            caller_client_id=caller.client_id if caller is not None else None,
            pre_seq=pre_seq,
        )
        return _internal_error_response()

    except Exception:
        # Catch-all for any other failure: a repository exception, a missing
        # repository on `app.state`, a classifier failure, or a
        # `TokenVerifier` implementation error. Broad on purpose: this is the
        # boundary that must not depend on which exception type a (future,
        # real) verifier or repository happens to raise. Internal error,
        # empty body — never 400/401/403, never the contract error structure,
        # and never a pass.
        _emit_audit(
            request,
            correlation_id=correlation_id,
            outcome="server_error",
            reason="internal_error",
            status_code=500,
            caller_client_id=caller.client_id if caller is not None else None,
            pre_seq=pre_seq,
        )
        return _internal_error_response()
