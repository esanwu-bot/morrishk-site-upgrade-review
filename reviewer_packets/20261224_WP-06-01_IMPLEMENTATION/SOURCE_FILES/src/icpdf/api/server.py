"""Standalone local-only product.read server entrypoint (WP-02).

Run with:

    python -m icpdf.api.server

Required environment variables are documented in `.env.example`. Missing or
unsafe configuration fails closed at startup. The server always binds to
`127.0.0.1` only; this entrypoint is for isolated local verification and is
not a production deployment.
"""

from __future__ import annotations

import uvicorn

from icpdf.api.app import create_app
from icpdf.api.audit import JsonLineAuditSink
from icpdf.api.audit_store import (
    AuditCommitCoordinator,
    LocalImmutableObjectStore,
    RetentionPolicy,
)
from icpdf.api.config import (
    ProductReadServerConfig,
    ServerConfigError,
    load_config_from_env,
)
from icpdf.api.jwt_verifier import HttpJwksFetcher, JwtTokenVerifier
from icpdf.api.postgres_repository import PostgresProductReadRepository


def build_app_from_config(config: ProductReadServerConfig):
    repository = PostgresProductReadRepository(config.database_url)
    verifier = JwtTokenVerifier(issuer=config.issuer, fetcher=HttpJwksFetcher())
    if config.audit_acc_db_path and config.audit_object_dir:
        object_store = LocalImmutableObjectStore(config.audit_object_dir)
        audit_store = AuditCommitCoordinator(
            config.audit_acc_db_path,
            object_store,
            retention_policy=RetentionPolicy(config.audit_retention_days),
        )
        return create_app(
            repository,
            token_verifier=verifier,
            audit_store=audit_store,
        )
    audit_sink = JsonLineAuditSink(config.audit_log_path)
    return create_app(
        repository,
        token_verifier=verifier,
        audit_sink=audit_sink,
    )


def main() -> None:
    try:
        config = load_config_from_env()
        app = build_app_from_config(config)
    except (ServerConfigError, ValueError) as exc:
        raise SystemExit(f"product.read server configuration error: {exc}") from None
    uvicorn.run(
        app,
        host=config.host,
        port=config.port,
        access_log=False,
        log_level="warning",
    )


if __name__ == "__main__":
    main()