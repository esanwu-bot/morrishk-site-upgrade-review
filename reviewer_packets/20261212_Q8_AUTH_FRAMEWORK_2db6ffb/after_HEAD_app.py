"""FastAPI application factory for the product.read local API.

This module only wires routing and dependency instances; it does not
configure authentication implementations, gateways, deployment, or
production infrastructure. There is no `__main__`/uvicorn launcher here by
design — launching as a deployed service is out of scope (see task
instruction §4.1 "no deployment facilities"). It must not be exposed by
listening externally through uvicorn or any other server: no token
verification exists and the D-15 audit is not implemented — see
`__init__.py`.

Callers (tests, local manual verification) construct the app via
`create_app(repository, token_verifier=...)` and must pass in a
`ProductReadRepository` implementation explicitly. There is no default
production repository to fall back to.

`token_verifier` is keyword-only and defaults to `None` — deliberately
fail-closed (Owner decision D2, contract v4 Q8 = A). Omitting it does NOT
produce an app that accepts requests: every request gets an empty-body 500
(see `handlers._verifier_not_configured_response`). There is no permissive
default, no lazy construction, and no `src/`-side `TokenVerifier`
implementation to fall back to; conforming implementations live only in
`tests/`.
"""

from __future__ import annotations

from fastapi import FastAPI

from icpdf.api.auth import TokenVerifier
from icpdf.api.handlers import router
from icpdf.api.repository import ProductReadRepository


def create_app(
    repository: ProductReadRepository,
    *,
    token_verifier: TokenVerifier | None = None,
) -> FastAPI:
    app = FastAPI(title="icpdf product.read (local, minimal)")
    app.state.product_read_repository = repository
    # Stored as-is, including `None`: the None case is the fail-closed wiring
    # error the handler detects. Do not replace this with a default.
    app.state.product_read_token_verifier = token_verifier
    app.include_router(router)
    return app
