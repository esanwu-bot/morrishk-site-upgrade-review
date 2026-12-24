"""FastAPI application factory for the product.read local API.

This module wires routing and dependency instances; deployment and public
exposure are still out of scope. WP-02 (2026-12-24) added a local-only
entrypoint in `server.py` (`python -m icpdf.api.server`) that injects the
real Q10d verifier, isolated PostgreSQL repository and JSONL audit sink and
binds only to `127.0.0.1`. This factory itself has no default verifier and
no default repository.

Callers construct the app via `create_app(repository, token_verifier=...,
audit_sink=..., audit_store=...)`. `token_verifier` defaults to `None` and
remains fail-closed (Owner decision D2); omitting it makes every request
return 500 without reaching the repository. `audit_sink` defaults to `None`
for existing tests; the WP-06-01 ACC-backed `audit_store` is optional and
mutually exclusive with `audit_sink`. The real local server injects either
the ACC store (when both store paths are configured) or `JsonLineAuditSink`.
"""

from __future__ import annotations

from fastapi import FastAPI

from icpdf.api.audit import AuditSink
from icpdf.api.audit_store import AuditCommitCoordinator
from icpdf.api.auth import TokenVerifier
from icpdf.api.handlers import router
from icpdf.api.repository import ProductReadRepository


def create_app(
    repository: ProductReadRepository,
    *,
    token_verifier: TokenVerifier | None = None,
    audit_sink: AuditSink | None = None,
    audit_store: AuditCommitCoordinator | None = None,
) -> FastAPI:
    if audit_sink is not None and audit_store is not None:
        raise ValueError(
            "audit_sink and audit_store are mutually exclusive; configure one audit backend"
        )
    app = FastAPI(title="icpdf product.read (local, minimal)")
    app.state.product_read_repository = repository
    # Stored as-is, including `None`: the None case is the fail-closed wiring
    # error the handler detects. Do not replace this with a default.
    app.state.product_read_token_verifier = token_verifier
    # Optional in unit/contract tests; the real local server injects either
    # the WP-06-01 ACC-backed audit store or the legacy JSON-lines sink. A
    # configured store takes the pre/terminal path; no backend means no audit
    # records are emitted.
    app.state.product_read_audit_sink = audit_sink
    app.state.product_read_audit_store = audit_store
    app.include_router(router)
    return app
