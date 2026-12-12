"""Minimal HTTP API surface for product.read.

Scope: product.read only, per frozen contract v3 (review repo commit
`cd120ef`, freeze decision commit `f1626dc`) and frozen contract v4
(`CONTRACT_FROZEN`, 2026-12-12 11:11). Does not implement evidence.read,
batch, list, or write operations. Does not connect to any real database —
see `repository.py` for the abstract interface and the synthetic test
implementation.

Implementation status / deployment prohibition:
  - The RS-side authentication FRAMEWORK is implemented per Owner decision
    P1-2 Q8 = A: the contract v4 400 / 401 / 403 mappings and the
    `WWW-Authenticate` challenge header. This is a framework around a port,
    not a working authentication system.
  - Token verification is NOT implemented. There is NO real `TokenVerifier`
    anywhere in this repository, and none can exist before Q10c (issuer)
    and Q10d (verification method) are decided: no JWT parsing, signature
    algorithm, key material or JWKS code exists here. Only `tests/` supplies
    conforming verifiers (fixed synthetic token literals).
  - With no verifier injected, the app is fail-closed: every request gets an
    empty-body 500 (Owner decision D2). `create_app` has no default verifier
    and `src/` contains no permissive implementation.
  - The D-15 audit (P1-3) is NOT implemented. Generating a
    `correlation_id` is not an audit record, and no authentication or
    authorization failure reason is logged or persisted anywhere. The audit
    is a required dependency that must be completed before any deployment.
  - No formal isolated test environment has been designated yet; current
    verification is local pytest with synthetic data and repository/verifier
    test doubles only.
  - Deployment and external exposure are PROHIBITED. Morrishk must not call
    this API. Do not serve it over a network (e.g. uvicorn) — see `app.py`.
"""
